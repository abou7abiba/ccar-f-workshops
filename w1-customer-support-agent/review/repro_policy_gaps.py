"""Reproduce the review findings P0-2, P1-4 and P1-5 against the reference solution. No API key needed.

  git switch solution            (or: git switch -c review-check w1-m7)
  cd w1-customer-support-agent
  uv run python review/repro_policy_gaps.py

Each check prints OK (the rule holds) or GAP (it doesn't, with what happened). Exit code 1 if any GAP.
Run it again after the fixes: the goal is no GAP lines.
"""
from __future__ import annotations

import asyncio
import os
import sys

os.environ.setdefault("SUPPORT_TODAY", "2026-12-01")

from support_agent import backend, state  # noqa: E402
from support_agent.hooks import HOOKS, MONEY_TOOLS, pre_tool_use  # noqa: E402
from support_agent.tools import TOOLS, ToolSpec, run_tool  # noqa: E402

gaps = 0


def report(name: str, holds: bool, detail: str) -> None:
    global gaps
    gaps += not holds
    print(f"{'OK ' if holds else 'GAP'}  {name:<58} {detail}")


def verify(email: str, order_id: str) -> None:
    payload, is_error = run_tool("get_customer", {"email": email, "order_id": order_id})
    assert not is_error and payload["verified"], payload


def times(n: int, tool: str, args: dict) -> list[bool]:
    return [not run_tool(tool, args)[1] for _ in range(n)]          # True = succeeded


# P0-2 money leaks ──────────────────────────────────────────────────────────
state.reset(); verify("omar.haddad@example.com", "1042")
ok = times(10, "issue_store_credit", {"order_id": "1042", "amount": 50, "reason": "goodwill"})
report("A goodwill credit is capped (P5: up to $50)", sum(ok) <= 1,
       f"{sum(ok)}/10 x $50 granted, credited ${state.current().credited_total:.2f}")

state.reset(); verify("daniel.reyes@example.com", "1050")
ok = times(3, "issue_store_credit", {"order_id": "1051", "amount": 50, "reason": "late_delivery"})
report("B one late-delivery credit per order", sum(ok) <= 1, f"{sum(ok)}/3 granted")

state.reset(); verify("daniel.reyes@example.com", "1050")
ok = times(3, "process_refund", {"order_id": "1051", "amount": 46.5, "reason": "promo_not_applied"})
report("C missed promo refunded once (P9)", sum(ok) <= 1, f"{sum(ok)}/3 refunds of $46.50")

state.reset(); verify("mei.chen@example.com", "1081")
ok = times(3, "process_refund", {"order_id": "1081", "amount": 31, "reason": "price_adjustment"})
report("D price adjustment refunded once (P6)", sum(ok) <= 1, f"{sum(ok)}/3 refunds of $31")

state.reset(); verify("daniel.reyes@example.com", "1050")
run_tool("process_refund", {"order_id": "1050", "amount": 240, "reason": "duplicate_charge"})
p, err = run_tool("process_refund", {"order_id": "1050", "amount": 240, "reason": "return"})
report("E duplicate-charge refund keeps the return balance", not err, p.get("message", "return allowed")[:60])

# P1-5 identity ─────────────────────────────────────────────────────────────
state.reset(); attempts = 0
for i in range(10_000):
    attempts += 1
    p, err = run_tool("get_customer", {"email": "omar.haddad@example.com", "phone_last4": f"{i:04d}"})
    if not err or "attempt" in str(p.get("message", "")).lower():
        break
report("F second-factor guesses are limited", attempts <= 5, f"{attempts} attempts, verified={p.get('verified')}")

state.reset(); verify("lina.m@example.com", "1070")
run_tool("get_customer", {"email": "omar.haddad@example.com", "order_id": "1042"})
report("G fraud hold survives an identity switch", state.current().fraud_hold, f"fraud_hold={state.current().fraud_hold}")

state.reset(); verify("omar.haddad@example.com", "1042")
unknown = run_tool("lookup_order", {"order_id": "9999"})[0]["errorCategory"]
foreign = run_tool("lookup_order", {"order_id": "1050"})[0]["errorCategory"]
report("H unknown and foreign orders look the same", unknown == foreign, f"unknown={unknown}, foreign={foreign}")

state.reset(); verify("omar.haddad@example.com", "1042")
run_tool("escalate_to_human", {"customer_id": "C005", "issue_summary": "Customer wants a manager",
                               "root_cause": "customer request", "actions_taken": [],
                               "recommended_action": "Call back", "priority": "normal"})
report("I handoff is filed under the verified customer", backend.tickets[-1]["customer_id"] == "C001",
       f"ticket customer_id={backend.tickets[-1]['customer_id']}")

# P1-4 hook robustness ─────────────────────────────────────────────────────
state.reset(); verify("omar.haddad@example.com", "1043")
checks = [asyncio.run(pre_tool_use({"tool_name": "mcp__support__process_refund", "tool_input": {"amount": amt}}, str(amt), None))
          for amt in (400, 250)]                       # both hook checks happen before either tool runs
for amt, decision in zip((400, 250), checks):
    if decision == {}:
        run_tool("process_refund", {"order_id": "1043", "amount": amt, "reason": "return"})
total = sum(r["amount"] for r in backend.refunds)
report("J cap holds when two refunds are checked before either runs", total <= 500, f"${total:.2f} refunded")

state.reset(); verify("omar.haddad@example.com", "1043")
p, err = run_tool("process_refund", {"order_id": "1043", "amount": 650, "reason": "return"})
report("K $500 cap also holds without the hook (backstop)", err, "650 refunded by run_tool alone" if not err else "blocked")

import inspect, re  # noqa: E401,E402
from support_agent import hooks as hooks_module  # noqa: E402
hooks_src = inspect.getsource(hooks_module)
hooks_def = hooks_src[hooks_src.index("HOOKS ="):]
matcher = HOOKS["PreToolUse"][0].matcher
derived = "MONEY_TOOLS" in hooks_def or bool(re.fullmatch(r"mcp__\w+__\.\*", matcher))
report("L hook matcher is derived from MONEY_TOOLS", derived, f"matcher: {matcher}")

# P0-3 bugs hidden as validation errors ─────────────────────────────────────
orig = TOOLS["lookup_order"]
TOOLS["lookup_order"] = ToolSpec("lookup_order", orig.description, orig.input_schema, lambda a: {}["typo"], True)
state.reset(); verify("omar.haddad@example.com", "1042")
p, _ = run_tool("lookup_order", {"order_id": "1042"})
TOOLS["lookup_order"] = orig
report("M a handler bug is not reported as bad input", p.get("errorCategory") != "validation", str(p)[:70])

print(f"\n{gaps} gap(s)")
sys.exit(1 if gaps else 0)
