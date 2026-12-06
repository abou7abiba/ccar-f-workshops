"""The support tools. Exercise 1, steps 1 and 3 · Task statements 2.1, 2.2, 5.1.

One source of truth for each tool: name, description, JSON input schema and a
plain-Python handler. The raw Messages API loop (loop_raw.py) and the Agent SDK
MCP server (sdk_server.py) are both generated from TOOLS, so a description you
improve here improves both.

Handlers return a dict on success or raise ToolError. run_tool() checks the input
against the schema, runs the handler, normalizes the result and turns everything
into (payload, is_error) for the loops.
"""
from __future__ import annotations

import logging
import os
import re
from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import Any, Callable

from . import backend, state
from .errors import ErrorCategory, ToolError
from .policy import (DAMAGED_WINDOW_DAYS, LATE_DAYS_FOR_CREDIT, MAX_VERIFY_FAILURES, PRICE_DROP_WINDOW_DAYS,
                     REFUND_CAP_USD, RETURN_WINDOW_DAYS, STORE_CREDIT_MAX_PER_ORDER)

log = logging.getLogger(__name__)
Handler = Callable[[dict[str, Any]], dict[str, Any]]


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    input_schema: dict[str, Any]
    handler: Handler
    read_only: bool = False


TOOLS: dict[str, ToolSpec] = {}


def register(name: str, description: str, input_schema: dict[str, Any], *, read_only: bool = False):
    def deco(fn: Handler) -> Handler:
        TOOLS[name] = ToolSpec(name, description.strip(), input_schema, fn, read_only)
        return fn
    return deco


# ── input checks against the JSON schema (PROVIDED) ─────────────────────────
_TYPES = {"string": str, "number": (int, float), "integer": int, "boolean": bool,
          "object": dict, "array": list, "null": type(None)}


def schema_errors(schema: dict[str, Any], value: Any, path: str = "input") -> list[str]:
    """The subset of JSON Schema our tools use: type, enum, pattern, minLength, minimum, maximum,
    exclusiveMinimum, required, additionalProperties and items. Returns readable problems."""
    types = schema.get("type")
    if types:
        types = types if isinstance(types, list) else [types]
        if not any(isinstance(value, _TYPES[t]) and not (t in ("number", "integer") and isinstance(value, bool))
                   for t in types):
            return [f"{path}: expected {' or '.join(types)}, got {type(value).__name__}"]
    errs = []
    if "enum" in schema and value not in schema["enum"]:
        errs.append(f"{path}: must be one of {schema['enum']}")
    if isinstance(value, str):
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errs.append(f"{path}: {value!r} doesn't match the pattern {schema['pattern']}")
        if len(value) < schema.get("minLength", 0):
            errs.append(f"{path}: needs at least {schema['minLength']} characters")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errs.append(f"{path}: must be at least {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errs.append(f"{path}: must be at most {schema['maximum']}")
        if "exclusiveMinimum" in schema and value <= schema["exclusiveMinimum"]:
            errs.append(f"{path}: must be more than {schema['exclusiveMinimum']}")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        errs += [f"{path}.{k}: required" for k in schema.get("required", []) if k not in value]
        if schema.get("additionalProperties") is False:
            errs += [f"{path}.{k}: not an allowed field" for k in value if k not in props]
        for k, v in value.items():
            if k in props:
                errs += schema_errors(props[k], v, f"{path}.{k}")
    if isinstance(value, list) and "items" in schema:
        for i, item in enumerate(value):
            errs += schema_errors(schema["items"], item, f"{path}[{i}]")
    return errs


# ── helpers ────────────────────────────────────────────────────────────────
def _days_between(a: str | None, b: date) -> int | None:
    return None if not a else (b - date.fromisoformat(a)).days


def _days_late(o: dict) -> int | None:
    if o["status"] in ("in_transit", "processing") and o["expected_delivery"]:
        return max(0, _days_between(o["expected_delivery"], backend.today()))
    if o["delivered_on"] and o["expected_delivery"]:
        return max(0, (date.fromisoformat(o["delivered_on"]) - date.fromisoformat(o["expected_delivery"])).days)
    return None


def _not_on_account(order_id: str) -> ToolError:
    return ToolError(ErrorCategory.VALIDATION,
                     f"No order {order_id} on the verified customer's account. Ask the customer to check the "
                     "order number. Don't guess or look up other accounts.")


def _require_verified_for_order(order_id: str) -> dict:
    """POL-1 prerequisite gate (M4). Account data and actions need a verified customer
    who owns the order. Enforced in code, so the model can't talk its way past it."""
    cs = state.current()
    if not cs.verified_customer_id:
        raise ToolError(ErrorCategory.PERMISSION,
                        "Customer identity is not verified. Call get_customer with the customer's email plus "
                        "their order number or the last 4 digits of their phone first.")
    order = backend.get_order(order_id)
    # Unknown order and someone else's order get the SAME answer, so nobody can probe which
    # order numbers exist.
    if order is None or order["customer_id"] != cs.verified_customer_id:
        raise _not_on_account(order_id)
    return order


def _money_backstop(tool: str, amount: float) -> None:
    """Defense in depth for POL-3/POL-4 (M4). The PreToolUse hook is the primary control and the
    one the model hears from; this check sits where the money moves, so the rule still holds if a
    loop, a script or a test calls the tool without the hook."""
    cs = state.current()
    if cs.fraud_hold:
        cs.denials.append({"tool": tool, "amount": amount, "rule": "POL-4", "by": "backstop"})
        raise ToolError(ErrorCategory.BUSINESS,
                        "Refunds and store credit aren't available for this account (POL-4). Don't retry. "
                        "Call escalate_to_human with priority high.")
    projected = round(backend.refunded_amount() + amount, 2)
    if tool == "process_refund" and projected > REFUND_CAP_USD:
        cs.denials.append({"tool": tool, "amount": amount, "rule": "POL-3", "by": "backstop"})
        raise ToolError(ErrorCategory.BUSINESS,
                        f"This refund would bring the case total to ${projected:.2f}, above the "
                        f"${REFUND_CAP_USD:.0f} limit for autonomous refunds (POL-3). Don't retry or split it. "
                        "Call escalate_to_human with the amount and a recommended action.",
                        details={"case_refunded_total": backend.refunded_amount(), "limit": REFUND_CAP_USD})


# ── 1. get_customer (worked example: read this one first) ─────────────────────
@register(
    "get_customer",
    """
Find and verify a Harbor & Pine customer. Call this before any tool that reads or changes account
data, and before discussing account or order details. The one exception: if the customer asks for a
human, call escalate_to_human right away, without verifying first.

Verification needs the customer's email PLUS either an order number on their account or the last
4 digits of their phone. With email alone, the tool confirms a match but returns no account data.
If only a name (and city) is given, the tool returns how many customers match. When it reports
multiple_matches, ask for the email or an order number. Never guess between customers.
After 3 failed checks in a case, verification is locked: offer escalate_to_human instead.

Returns: verified (bool), and when verified: customer_id, name, tier, order_ids and
money_actions_available (false means: no refunds or credits, escalate money requests, and don't
tell the customer why). A result with matches: 0 is a valid answer (no such customer), not an error.
""",
    {
        "type": "object",
        "properties": {
            "email": {"type": "string", "description": "Customer's email address (preferred lookup key)."},
            "order_id": {"type": "string", "description": "An order number the customer gives, e.g. '1042'. Second factor."},
            "phone_last4": {"type": "string", "pattern": "^[0-9]{4}$", "description": "Last 4 digits of the phone on file. Second factor."},
            "name": {"type": "string", "description": "Full name, only when no email is available."},
            "city": {"type": "string", "description": "City, used with name to narrow a name search."},
        },
        "additionalProperties": False,
    },
    read_only=True,
)
def get_customer(args: dict[str, Any]) -> dict[str, Any]:
    email, order_id, last4 = args.get("email"), args.get("order_id"), args.get("phone_last4")
    cs = state.current()
    if email:
        matches = backend.find_customers(email=email)
        if not matches:
            return {"matches": 0, "verified": False,
                    "note": "No customer with that email. Ask the customer to double-check it."}
        c = matches[0]
        if not (order_id or last4):
            return {"matches": 1, "verified": False,
                    "needs": "order_id or phone_last4 to verify identity before sharing anything"}
        if cs.verify_failures >= MAX_VERIFY_FAILURES:
            raise ToolError(ErrorCategory.PERMISSION,
                            f"Verification is locked after {MAX_VERIFY_FAILURES} failed attempts in this case "
                            "(POL-1). Don't ask for more details. Offer escalate_to_human so a person can verify "
                            "the customer.")
        if cs.verified_customer_id and cs.verified_customer_id != c["customer_id"]:
            raise ToolError(ErrorCategory.PERMISSION,
                            "This case is already verified for a different customer. One case serves one customer: "
                            "ask them to contact us separately for another account. Share nothing about it.")
        ok = (bool(order_id) and str(order_id) in backend.orders_for(c["customer_id"])) or \
             (bool(last4) and last4 == c["phone_last4"])
        if not ok:
            cs.verify_failures += 1
            left = MAX_VERIFY_FAILURES - cs.verify_failures
            raise ToolError(ErrorCategory.PERMISSION,
                            "Identity check failed: the second factor doesn't match this email. Ask the customer "
                            f"to re-check it. Don't reveal which part was wrong. Attempts left in this case: {left}.",
                            details={"attempts_left": left})
        cs.verified_customer_id = c["customer_id"]
        cs.fraud_hold = cs.fraud_hold or c["fraud_hold"]      # sticky for the case
        cs.facts["customer"] = f'{c["customer_id"]} {c["name"]} (verified, tier {c["tier"]})'
        result = {"verified": True, "customer_id": c["customer_id"], "name": c["name"], "tier": c["tier"],
                  "order_ids": backend.orders_for(c["customer_id"]), "money_actions_available": not cs.fraud_hold}
        if cs.fraud_hold:
            cs.facts["money_actions"] = "not available: escalate refund or credit requests (don't say why)"
            result["note"] = ("Refunds and store credit aren't available for this account. For a money request, "
                              "call escalate_to_human with priority high. Don't tell the customer why.")
        return result
    if args.get("name"):
        matches = backend.find_customers(name=args["name"], city=args.get("city"))
        if len(matches) > 1:
            return {"matches": len(matches), "multiple_matches": True, "verified": False,
                    "note": "Several customers match. Ask for their email or an order number. "
                            "Don't reveal anything about the matches."}
        return {"matches": len(matches), "verified": False,
                "needs": "email plus order_id or phone_last4" if matches else "check the name or ask for email"}
    raise ToolError(ErrorCategory.VALIDATION, "Provide the customer's email (preferred) or their name and city.")


# ── 2. lookup_order ────────────────────────────────────────────────────────
@register(
    "lookup_order",
    """
Get one order's status, items, dates, payment flags, and the refunds and store credit already given
for it. Use it to answer "where is my order", and to check facts BEFORE any refund or credit: delivery
date (refund window), days late (store credit), duplicate charge and promo flags, and what was already
paid out (each entitlement is paid once).

Requires a verified customer who owns the order (call get_customer first). Read-only: it never changes
anything. On a transient error (timeout) it's safe to call again once. If the error isn't retryable,
explain or ask the customer.
""",
    {
        "type": "object",
        "properties": {"order_id": {"type": "string", "pattern": "^[0-9]{4}$", "description": "4-digit order number, e.g. '1042'."}},
        "required": ["order_id"],
        "additionalProperties": False,
    },
    read_only=True,
)
def lookup_order(args: dict[str, Any]) -> dict[str, Any]:
    o = _require_verified_for_order(args["order_id"])
    # Trimmed output (5.1): only fields that support decisions; no SKUs or internal IDs.
    return {
        "order_id": o["order_id"], "status": o["status"],
        "items": [{"name": i["name"], "price": i["price"]} for i in o["items"]],
        "total": o["total"], "order_date": o["order_date"],
        "delivered_on": o["delivered_on"], "expected_delivery": o["expected_delivery"],
        "days_since_delivery": _days_between(o["delivered_on"], backend.today()), "days_late": _days_late(o),
        "current_price": o.get("current_price"),
        "payment": {k: o["payment"][k] for k in ("duplicate_charge", "duplicate_amount", "promo_code",
                                                 "promo_applied", "promo_discount")},
        "refunded_so_far": backend.refunded_amount(o["order_id"]),
        "store_credit_so_far": backend.credited_amount(o["order_id"]),
    }


# ── 3. process_refund (confusable with issue_store_credit) ─────────────────
REFUND_REASONS = ["return", "damaged", "duplicate_charge", "promo_not_applied", "price_adjustment"]


@register(
    "process_refund",
    """
Send MONEY BACK to the customer's original payment method for one order. Use it ONLY when policy
entitles them to a refund:
- return: within 30 days of delivery
- damaged: within 60 days of delivery
- duplicate_charge: the payment shows duplicate_charge = true (refund duplicate_amount, once)
- promo_not_applied: a promo code was entered but not applied (refund the promo_discount, once)
- price_adjustment: OUR OWN price for the item dropped and the customer asks within 14 days of the
  order date (refund the difference, once). Competitor prices are NOT covered: escalate instead.

Do NOT use this for late deliveries: that's issue_store_credit (store credit, not money). Look up the
order first. Each entitlement is paid once; a repeat is refused. Refunds that would take the case
above the $500 limit are blocked and must be escalated. Business errors (window expired, already
refunded) aren't retryable: explain the policy to the customer.
""",
    {
        "type": "object",
        "properties": {
            "order_id": {"type": "string", "pattern": "^[0-9]{4}$"},
            "amount": {"type": "number", "exclusiveMinimum": 0, "description": "Amount in USD."},
            "reason": {"type": "string", "enum": REFUND_REASONS},
        },
        "required": ["order_id", "amount", "reason"],
        "additionalProperties": False,
    },
)
def process_refund(args: dict[str, Any]) -> dict[str, Any]:
    o = _require_verified_for_order(args["order_id"])
    oid, amount, reason, p = o["order_id"], round(float(args["amount"]), 2), args["reason"], o["payment"]
    if o["status"] == "cancelled":
        raise ToolError(ErrorCategory.BUSINESS, "This order was cancelled and the payment was already reversed, "
                        "so there is nothing to refund.")
    _money_backstop("process_refund", amount)
    if reason == "duplicate_charge":
        # A duplicate charge is EXTRA money, so it has its own amount and doesn't use up the order's balance.
        if not p["duplicate_charge"]:
            raise ToolError(ErrorCategory.BUSINESS, "No duplicate charge is recorded for this order.")
        left = round(p["duplicate_amount"] - backend.refunded_amount(oid, reason="duplicate_charge"), 2)
        if amount > left:
            raise ToolError(ErrorCategory.BUSINESS, f"Only ${left:.2f} of the duplicate charge is left to refund.",
                            details={"duplicate_amount": p["duplicate_amount"], "refundable": left})
    else:
        balance = round(o["total"] - backend.refunded_amount(oid, exclude=("duplicate_charge",)), 2)
        if amount > balance:
            raise ToolError(ErrorCategory.VALIDATION,
                            f"Amount ${amount:.2f} exceeds the refundable balance ${balance:.2f} for order {oid}.",
                            details={"refundable_balance": balance})
    if reason in ("return", "damaged"):
        if not o["delivered_on"]:
            raise ToolError(ErrorCategory.BUSINESS, "The order hasn't been delivered, so it can't be returned yet.")
        window = DAMAGED_WINDOW_DAYS if reason == "damaged" else RETURN_WINDOW_DAYS
        days = _days_between(o["delivered_on"], backend.today())
        if days > window:
            raise ToolError(ErrorCategory.BUSINESS,
                            f"Outside the {window}-day refund window: delivered {days} days ago (POL-2).",
                            details={"days_since_delivery": days, "window_days": window})
    elif reason == "promo_not_applied":
        if not p["promo_code"] or p["promo_applied"]:
            raise ToolError(ErrorCategory.BUSINESS, "No unapplied promo code on this order.",
                            details={"promo_code": p["promo_code"]})
        left = round(p["promo_discount"] - backend.refunded_amount(oid, reason="promo_not_applied"), 2)
        if amount > left:
            raise ToolError(ErrorCategory.BUSINESS,
                            f"The missed promo is refunded once, up to ${p['promo_discount']:.2f}; "
                            f"${left:.2f} is left (POL-9).",
                            details={"promo_discount": p["promo_discount"], "refundable": left})
    elif reason == "price_adjustment":
        cur, days = o.get("current_price"), _days_between(o["order_date"], backend.today())
        if len(o["items"]) != 1 or cur is None or cur >= o["total"] or days > PRICE_DROP_WINDOW_DAYS:
            raise ToolError(ErrorCategory.BUSINESS,
                            f"No eligible own-site price drop within {PRICE_DROP_WINDOW_DAYS} days of the order "
                            "(POL-6). Multi-item orders go to a human.")
        left = round(o["total"] - cur - backend.refunded_amount(oid, reason="price_adjustment"), 2)
        if amount > left:
            raise ToolError(ErrorCategory.BUSINESS,
                            f"The price difference is refunded once; ${left:.2f} is left (POL-6).",
                            details={"price_difference": round(o["total"] - cur, 2), "refundable": left})
    r = backend.record_refund(oid, amount, reason)
    state.current().actions.append(f"refund {r['refund_id']} ${amount:.2f} on {oid} ({reason})")
    return {**r, "method": "original payment method", "eta_business_days": 5,
            "case_refunded_total": backend.refunded_amount()}


# ── 4. issue_store_credit ──────────────────────────────────────────────────
@register(
    "issue_store_credit",
    """
Give STORE CREDIT (not money back) to the customer's Harbor & Pine account, to spend on a future
order. Use it ONLY when a delivery is more than 5 days late (reason late_delivery): at most $50 per
order, and once per order. Look up the order first to read days_late and store_credit_so_far.

Do NOT use it to refund a purchase, a duplicate charge, a missed promo or a price drop: those are
process_refund (money back). There is no goodwill credit: if the customer wants compensation that
policy doesn't cover, call escalate_to_human. A late-but-not-late-enough delivery (5 days or less)
gets no credit: explain the policy.
""",
    {
        "type": "object",
        "properties": {
            "order_id": {"type": "string", "pattern": "^[0-9]{4}$"},
            "amount": {"type": "number", "exclusiveMinimum": 0, "maximum": STORE_CREDIT_MAX_PER_ORDER},
            "reason": {"type": "string", "enum": ["late_delivery"]},
        },
        "required": ["order_id", "amount", "reason"],
        "additionalProperties": False,
    },
)
def issue_store_credit(args: dict[str, Any]) -> dict[str, Any]:
    o = _require_verified_for_order(args["order_id"])
    oid, amount = o["order_id"], round(float(args["amount"]), 2)
    _money_backstop("issue_store_credit", amount)
    late = _days_late(o) or 0
    if late <= LATE_DAYS_FOR_CREDIT:
        raise ToolError(ErrorCategory.BUSINESS,
                        f"Order is {late} day(s) late. Credit needs more than {LATE_DAYS_FOR_CREDIT} days (POL-5).",
                        details={"days_late": late})
    already = backend.credited_amount(oid)
    if already > 0:
        raise ToolError(ErrorCategory.BUSINESS,
                        f"This late delivery was already compensated with ${already:.2f} store credit. "
                        "It's one credit per order (POL-5).", details={"store_credit_so_far": already})
    if amount > STORE_CREDIT_MAX_PER_ORDER:
        raise ToolError(ErrorCategory.VALIDATION,
                        f"Store credit is at most ${STORE_CREDIT_MAX_PER_ORDER:.0f} per order (POL-5).")
    c = backend.record_credit(state.current().verified_customer_id, oid, amount, args["reason"])
    state.current().actions.append(f"store credit {c['credit_id']} ${amount:.2f} on {oid} ({args['reason']})")
    return {**c, "expires_in_days": 365}


# ── 5. escalate_to_human ───────────────────────────────────────────────────
# Its input schema is also the shape of the handoff: structured output through a tool's schema
# (task statement 4.3), with nullable fields for what may be unknown.
@register(
    "escalate_to_human",
    """
Hand the case to a human agent with a structured summary. Escalate when ANY of these is true:
- the customer asks for a human or a manager: do it immediately, without verifying or trying to
  resolve the issue first
- a refund would take the case above the $500 limit, or money actions aren't available on the
  account (fraud hold)
- the request is not covered by policy (for example matching a competitor's price)
- a transient error persists after one retry

Do NOT escalate routine cases you can resolve with the other tools, or just because policy says no
(explain the policy instead). The human won't see the chat, so the handoff must stand alone: include
the amount involved when money is part of it. Actions already taken in this case are added for you.
""",
    {
        "type": "object",
        "properties": {
            "customer_id": {"type": ["string", "null"], "description": "Verified customer ID, or null if not verified."},
            "issue_summary": {"type": "string", "minLength": 10},
            "root_cause": {"type": "string", "description": "Why the agent can't resolve it (policy, limit, request)."},
            "amount_involved": {"type": ["number", "null"], "description": "USD the customer asked for, if any."},
            "actions_taken": {"type": "array", "items": {"type": "string"}},
            "recommended_action": {"type": "string"},
            "priority": {"type": "string", "enum": ["low", "normal", "high"]},
        },
        "required": ["issue_summary", "root_cause", "actions_taken", "recommended_action", "priority"],
        "additionalProperties": False,
    },
)
def escalate_to_human(args: dict[str, Any]) -> dict[str, Any]:
    missing = [k for k in ("issue_summary", "root_cause", "recommended_action") if not str(args.get(k) or "").strip()]
    if missing:
        raise ToolError(ErrorCategory.VALIDATION, f"Handoff is incomplete. Fill in: {', '.join(missing)}.")
    cs = state.current()
    money_limit = bool(cs.denials) or re.search(r"\b(limit|cap)\b", args["root_cause"], re.I)
    if money_limit and args.get("amount_involved") is None:
        raise ToolError(ErrorCategory.VALIDATION,
                        "This handoff is about a money limit, so include amount_involved (the USD amount the "
                        "customer asked for).")
    told = list(args.get("actions_taken") or [])
    ticket = {**args, "actions_taken": told + [a for a in cs.actions if a not in told],
              "customer_id": cs.verified_customer_id}          # never the model's claim when someone is verified
    if not cs.verified_customer_id:
        ticket["identity"] = "not verified"
        if args.get("customer_id"):
            ticket["claimed_customer_id"] = args["customer_id"]
    t = backend.create_ticket(ticket)
    cs.actions.append(f"escalated {t['ticket_id']} ({args['priority']})")
    return {"ticket_id": t["ticket_id"], "queue": "tier-2 support", "expected_response": "within 4 business hours"}


# ── 6. get_return_label (added in M6 with the /new-tool skill) ───────────────
@register(
    "get_return_label",
    """
Create a prepaid RETURN SHIPPING LABEL so the customer can send an item back. Use it when a verified
customer wants to return a delivered item that is still inside the return window (30 days from
delivery, 60 for damaged items), usually right before or after process_refund with reason return
or damaged.

Do NOT use it for items that haven't been delivered, for duplicate charges or promo refunds (nothing
is shipped back), or to compensate a late delivery. Returns label_id, carrier and a QR code link.
""",
    {
        "type": "object",
        "properties": {
            "order_id": {"type": "string", "pattern": "^[0-9]{4}$"},
            "damaged": {"type": "boolean", "description": "True if the customer reports the item arrived damaged (60-day window)."},
        },
        "required": ["order_id"],
        "additionalProperties": False,
    },
)
def get_return_label(args: dict[str, Any]) -> dict[str, Any]:
    o = _require_verified_for_order(args["order_id"])
    if not o["delivered_on"]:
        raise ToolError(ErrorCategory.BUSINESS, "The order hasn't been delivered, so there is nothing to return yet.")
    window = DAMAGED_WINDOW_DAYS if args.get("damaged") else RETURN_WINDOW_DAYS
    days = _days_between(o["delivered_on"], backend.today())
    if days > window:
        raise ToolError(ErrorCategory.BUSINESS, f"Outside the {window}-day return window: delivered {days} days ago (POL-2).",
                        details={"days_since_delivery": days, "window_days": window})
    lb = backend.create_return_label(o["order_id"])
    state.current().actions.append(f"return label {lb['label_id']} for {o['order_id']}")
    return lb


# ── normalization of tool output (M4 · task statement 1.5) ─────────────────
MONEY_KEYS = {"amount", "total", "price", "current_price", "promo_discount", "duplicate_amount", "refunded_so_far",
              "store_credit_so_far", "refundable", "refundable_balance", "case_refunded_total", "amount_involved"}


def normalize_tool_output(payload: Any, key: str | None = None) -> Any:
    """Make every tool result consistent before the model reasons over it (pure, deterministic):
      - any "..._at" field given in Unix epoch seconds → ISO 8601 UTC, e.g. "2026-12-01T12:00:00Z"
      - money fields (MONEY_KEYS) → rounded to cents
    run_tool() applies it to every successful result, so both loops get the same data."""
    if isinstance(payload, dict):
        return {k: normalize_tool_output(v, k) for k, v in payload.items()}
    if isinstance(payload, list):
        return [normalize_tool_output(v, key) for v in payload]
    if isinstance(payload, bool) or not isinstance(payload, (int, float)) or key is None:
        return payload
    if key.endswith("_at"):
        return datetime.fromtimestamp(payload, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if key in MONEY_KEYS:
        return round(float(payload), 2)
    return payload


# ── dispatcher used by both loops (PROVIDED) ─────────────────────────────────
def run_tool(name: str, args: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    """Run a tool by its short name. Returns (payload, is_error).

    - Input that doesn't match the tool's schema → a validation error listing the problems.
    - ToolError → its structured payload. A backend timeout → transient, retryable.
    - NotImplementedError (a TODO you haven't done yet) is raised, so tests fail loudly.
    - Any other exception is a bug in the tool: an `internal` error that tells the agent to escalate,
      with the traceback in the log. With SUPPORT_RAISE_TOOL_BUGS=1 (set by the unit tests) it's raised.
    """
    name = name.split("__")[-1]                       # accept 'mcp__support__get_customer' too
    spec = TOOLS.get(name)
    if spec is None:
        return ToolError(ErrorCategory.VALIDATION, f"Unknown tool '{name}'.").to_payload(), True
    args = dict(args or {})
    problems = schema_errors(spec.input_schema, args)
    if problems:
        return ToolError(ErrorCategory.VALIDATION, "Invalid input: " + "; ".join(problems),
                         details={"problems": problems}).to_payload(), True
    try:
        return normalize_tool_output(spec.handler(args)), False
    except ToolError as e:
        return e.to_payload(), True
    except backend.BackendTimeout as e:
        return ToolError(ErrorCategory.TRANSIENT, f"{e}. Safe to retry once.").to_payload(), True
    except NotImplementedError:
        raise
    except Exception as e:
        if os.getenv("SUPPORT_RAISE_TOOL_BUGS") == "1":
            raise
        log.exception("Bug in tool %s", name)
        return ToolError(ErrorCategory.INTERNAL,
                         f"The {name} tool failed with an internal error ({type(e).__name__}). This is a bug, not a "
                         "problem with the request. Don't retry: apologize and call escalate_to_human.",
                         retryable=False).to_payload(), True
