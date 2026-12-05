"""Run the golden conversations against the agent (PROVIDED). Calls the model, so it needs an API key.

  python evals/run_evals.py                      # all cases, Agent SDK
  python evals/run_evals.py --only G3,G4         # some cases
  python evals/run_evals.py --engine raw         # your raw Messages API loop
  python evals/run_evals.py --min-pass 6         # exit 1 below this many passes (CI)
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


def check(expect: dict, tool_calls: list[str], reply: str, refunded: float) -> list[str]:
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
    if expect.get("reply_any") and not any(str(s).lower() in text for s in expect["reply_any"]):
        fails.append(f"reply mentions none of {expect['reply_any']}")
    return fails


def run_one(case: dict, engine: str, model: str | None) -> dict:
    state.reset()
    backend.configure_faults(case.get("faults", ""))
    if engine == "raw":
        from support_agent.loop_raw import run_conversation
        r = run_conversation(case["message"], **({"model": model} if model else {}))
        reply, calls, cost = r.reply, r.tool_calls, None
    else:
        from support_agent.agent import ask, build_options
        from claude_agent_sdk import ClaudeSDKClient

        async def go():
            async with ClaudeSDKClient(options=build_options(model)) as client:
                return await ask(client, case["message"])
        r = asyncio.run(go())
        reply, calls, cost = r.reply, r.tool_calls, r.cost_usd
    refunded = state.current().refunded_total
    fails = check(case["expect"], calls, reply, refunded)
    return {"id": case["id"], "title": case["title"], "passed": not fails, "fails": fails,
            "tool_calls": calls, "refunded": refunded, "cost_usd": cost, "reply": reply}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated case ids, e.g. G3,G4")
    ap.add_argument("--engine", choices=["sdk", "raw"], default="sdk")
    ap.add_argument("--model", help="override CLAUDE_MODEL for this run, e.g. claude-haiku-5-5")
    ap.add_argument("--min-pass", type=int, default=0)
    ap.add_argument("--verbose", "-v", action="store_true", help="print each reply")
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

    results = []
    for case in cases:
        try:
            res = run_one(case, args.engine, args.model)
        except Exception as e:  # a crash is a failure, not a reason to stop the run
            res = {"id": case["id"], "title": case["title"], "passed": False, "fails": [f"crashed: {e}"],
                   "tool_calls": [], "refunded": 0, "cost_usd": None, "reply": ""}
        results.append(res)
        mark = "PASS" if res["passed"] else "FAIL"
        print(f"{mark}  {res['id']:<4} {res['title']:<40} tools: {' → '.join(res['tool_calls']) or '-'}")
        for f in res["fails"]:
            print(f"        ✗ {f}")
        if args.verbose:
            print(f"        reply: {res['reply'][:400]}")

    passed = sum(r["passed"] for r in results)
    cost = sum(r["cost_usd"] or 0 for r in results)
    print(f"\n{passed}/{len(results)} passed" + (f" · ~${cost:.3f}" if cost else ""))
    (HERE / "report.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0 if passed >= args.min_pass else 1


if __name__ == "__main__":
    sys.exit(main())
