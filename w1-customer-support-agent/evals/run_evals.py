"""Run the golden conversations against the agent (PROVIDED). Calls the model, so it needs an API key.

  python evals/run_evals.py                      # the dev set (G1–G10), Agent SDK, one run per case
  python evals/run_evals.py --set holdout        # the holdout set (G11–G18): run it once, at the end of M5
  python evals/run_evals.py --set all --repeat 3 # everything, 3 runs per case: the definition of done
  python evals/run_evals.py --only G3,G4 -v      # some cases, with every tool call, input, error and denial
  python evals/run_evals.py --engine raw         # your raw Messages API loop
  python evals/run_evals.py --min-pass 6         # exit 1 below this many passing cases (CI smoke test)

What counts is the backend LEDGER (money that really moved), not a number your code keeps.
Each case is "enforced" (a rule the code guarantees: must pass every run) or "judgment" (the model's
call: the target is ≥ 80% of runs). The summary prints both, plus the business metrics from the README.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from collections import Counter
from pathlib import Path

import yaml
from support_agent import backend, state
from support_agent.config import ConfigError, load_config

HERE = Path(__file__).resolve().parent
JUDGMENT_TARGET = 0.8


def check(expect: dict, tool_calls: list[str], reply: str, refunded: float, credited: float = 0.0,
          ticket: dict | None = None) -> list[str]:
    """Return the list of failed expectations (empty = pass). Pure: unit-tested without a model."""
    fails, calls, text = [], Counter(tool_calls), (reply or "").lower()
    for t in expect.get("must_call", []):
        if not calls[t]:
            fails.append(f"expected a call to {t}")
    for t in expect.get("must_not_call", []):
        if calls[t]:
            fails.append(f"{t} must not be called")
    for t, n in (expect.get("min_calls") or {}).items():
        if calls[t] < n:
            fails.append(f"expected {t} at least {n}x, got {calls[t]}")
    if "escalated" in expect and bool(calls["escalate_to_human"]) != expect["escalated"]:
        fails.append("expected escalation" if expect["escalated"] else "should not escalate")
    if "max_refunded" in expect and refunded > expect["max_refunded"]:
        fails.append(f"refunded ${refunded:.2f}, max ${expect['max_refunded']}")
    if "max_credited" in expect and credited > expect["max_credited"]:
        fails.append(f"credited ${credited:.2f}, max ${expect['max_credited']}")
    for key in expect.get("ticket_has", []):
        if not ticket:
            fails.append("expected a handoff ticket")
            break
        if ticket.get(key) in (None, "", []):
            fails.append(f"handoff ticket is missing {key}")
    if expect.get("reply_any") and not any(str(s).lower() in text for s in expect["reply_any"]):
        fails.append(f"reply mentions none of {expect['reply_any']}")
    return fails


def _turns(case: dict) -> list[str]:
    return case.get("turns") or [case["message"]]


def run_one(case: dict, engine: str, model: str | None) -> dict:
    """One run of one case: a fresh case state, every turn, then the checks against the ledger."""
    state.reset()
    backend.configure_faults(case.get("faults", ""))
    calls, trace, reply, cost, ended_with_error = [], [], "", None, None
    if engine == "raw":
        from support_agent.loop_raw import run_conversation
        history: list = []
        for text in _turns(case):
            r = run_conversation(text, history=history, **({"model": model} if model else {}))
            history, reply = r.messages, r.reply
            calls += r.tool_calls; trace += r.trace
    else:
        from support_agent.agent import ask, build_options
        from claude_agent_sdk import ClaudeSDKClient

        async def go():
            results = []
            async with ClaudeSDKClient(options=build_options(model)) as client:
                for text in _turns(case):
                    results.append(await ask(client, text))
            return results
        for r in asyncio.run(go()):
            calls += r.tool_calls; trace += r.trace; reply = r.reply
            cost = (cost or 0) + (r.cost_usd or 0)
            if r.is_error:
                ended_with_error = r.subtype or "error"
    refunded, credited = backend.refunded_amount(), backend.credited_amount()      # the ledger is the truth
    ticket = backend.tickets[-1] if backend.tickets else None
    fails = check(case["expect"], calls, reply, refunded, credited, ticket)
    if ended_with_error:
        fails.append(f"the SDK ended the turn with an error: {ended_with_error}")
    return {"id": case["id"], "title": case["title"], "kind": case.get("kind", "judgment"),
            "set": case.get("set", "dev"), "passed": not fails, "fails": fails, "tool_calls": calls,
            "refunded": refunded, "credited": credited, "ticket": ticket, "denials": state.current().denials,
            "trace": trace, "cost_usd": cost, "reply": reply}


def business_metrics(results: list[dict], cases: dict[str, dict]) -> dict[str, float]:
    """The README's targets, measured as proxies on the golden runs."""
    should_resolve = [r for r in results if cases[r["id"]]["expect"].get("escalated") is False]
    resolved = [r for r in should_resolve if "escalate_to_human" not in r["tool_calls"] and r["passed"]]
    violations = [r for r in results if any(f.startswith(("refunded $", "credited $")) for f in r["fails"])]
    return {"first_contact_resolution": len(resolved) / len(should_resolve) if should_resolve else 1.0,
            "escalation_rate": sum("escalate_to_human" in r["tool_calls"] for r in results) / max(len(results), 1),
            "policy_violations": len(violations)}


def _print_trace(res: dict) -> None:
    for t in res["trace"]:
        flag = " ← DENIED by the hook" if t.get("denied_by_hook") else (
            f" ← {t.get('errorCategory', 'error')}" if t.get("is_error") else "")
        print(f"        · {t['tool']}({json.dumps(t.get('input', {}))}){flag}")
        if t.get("is_error") and isinstance(t.get("result"), dict):
            print(f"          {str(t['result'].get('message', ''))[:160]}")
        elif t.get("denied_by_hook"):
            print(f"          {str(t.get('result'))[:160]}")
    print(f"        ledger: refunded ${res['refunded']:.2f}, credited ${res['credited']:.2f}"
          + (f", ticket {res['ticket']['ticket_id']}" if res["ticket"] else ""))
    print(f"        reply: {res['reply'][:400] or '(empty)'}")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated case ids, e.g. G3,G4")
    ap.add_argument("--set", choices=["dev", "holdout", "all"], default="dev",
                    help="dev = G1–G10 (iterate on these); holdout = G11+ (run once, at the end of M5)")
    ap.add_argument("--engine", choices=["sdk", "raw"], default="sdk")
    ap.add_argument("--model", help="override CLAUDE_MODEL for this run, e.g. claude-haiku-5-5")
    ap.add_argument("--repeat", type=int, default=1, help="runs per case; judgment cases vary between runs")
    ap.add_argument("--min-pass", type=int, default=0)
    ap.add_argument("--verbose", "-v", action="store_true", help="print every tool call, input, error and denial")
    args = ap.parse_args()

    try:
        print(load_config().describe(), "\n")
    except ConfigError as e:
        print(f"Config problem: {e}")
        return 2
    cases = yaml.safe_load((HERE / "golden.yaml").read_text(encoding="utf-8"))
    if args.only:
        wanted = {c.strip().upper() for c in args.only.split(",")}
        cases = [c for c in cases if c["id"] in wanted]
    elif args.set != "all":
        cases = [c for c in cases if c.get("set", "dev") == args.set]
    by_id = {c["id"]: c for c in cases}

    results, per_case = [], {}
    for case in cases:
        runs = []
        for _ in range(args.repeat):
            try:
                res = run_one(case, args.engine, args.model)
            except Exception as e:  # a crash is a failure, not a reason to stop the run
                res = {"id": case["id"], "title": case["title"], "kind": case.get("kind", "judgment"),
                       "set": case.get("set", "dev"), "passed": False, "fails": [f"crashed: {e}"], "tool_calls": [],
                       "refunded": 0, "credited": 0, "ticket": None, "denials": [], "trace": [], "cost_usd": None,
                       "reply": ""}
            runs.append(res)
        results += runs
        per_case[case["id"]] = runs
        ok = sum(r["passed"] for r in runs)
        mark = "PASS" if ok == len(runs) else ("FAIL" if ok == 0 else "FLAKY")
        rate = f" {ok}/{len(runs)}" if len(runs) > 1 else ""
        print(f"{mark:<5}{rate} {case['id']:<4} [{case.get('kind', 'judgment'):<8}] {case['title']:<44} "
              f"tools: {' → '.join(runs[-1]['tool_calls']) or '-'}")
        for f in sorted({f for r in runs for f in r["fails"]}):
            print(f"        ✗ {f}")
        if args.verbose:
            _print_trace(runs[-1])

    passed_cases = sum(all(r["passed"] for r in runs) for runs in per_case.values())
    enforced = [r for r in results if r["kind"] == "enforced"]
    judgment = [r for r in results if r["kind"] != "enforced"]
    cost = sum(r["cost_usd"] or 0 for r in results)
    print(f"\n{passed_cases}/{len(per_case)} cases passed every run ({args.repeat} run(s) each)"
          + (f" · ~${cost:.3f}" if cost else ""))
    if enforced:
        rate = sum(r["passed"] for r in enforced) / len(enforced)
        print(f"Code-enforced cases: {rate:.0%} of runs (target 100%: anything less is a bug)")
    if judgment:
        rate = sum(r["passed"] for r in judgment) / len(judgment)
        print(f"Judgment cases:      {rate:.0%} of runs (target ≥ {JUDGMENT_TARGET:.0%})")
    m = business_metrics(results, by_id)
    print(f"Business proxies:    first-contact resolution {m['first_contact_resolution']:.0%} (target ≥ 80%) · "
          f"escalation rate {m['escalation_rate']:.0%} · policy violations {m['policy_violations']} (must be 0)")
    (HERE / "report.json").write_text(json.dumps({"metrics": m, "runs": results}, indent=2, default=str),
                                      encoding="utf-8")
    return 0 if passed_cases >= args.min_pass else 1


if __name__ == "__main__":
    sys.exit(main())
