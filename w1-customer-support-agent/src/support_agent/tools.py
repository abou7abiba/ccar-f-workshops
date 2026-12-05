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
    """POL-1 prerequisite gate (M4). Return the order if the verified customer owns it.

    TODO(M4): raise ToolError(ErrorCategory.PERMISSION, ...) when no customer is verified yet
    (state.current().verified_customer_id is None), with a message that tells the agent to call
    get_customer first. If the order belongs to another customer, raise the SAME error as for an
    unknown order (_not_on_account), so nobody can probe which order numbers exist.
    """
    order = backend.get_order(order_id)
    if order is None:
        raise _not_on_account(order_id)
    return order  # ⚠ no identity check yet: any order can be read and refunded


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
    # TODO(M2): describe lookup_order (4-8 lines). Say what it returns (status, dates, payment flags,
    # refunds and store credit so far), when to use it (order status questions; checking facts BEFORE
    # any refund or credit), that it needs a verified customer, that it never changes anything, and
    # what to do on a transient error.
    "TODO(M2)",
    {
        "type": "object",
        "properties": {"order_id": {"type": "string", "pattern": "^[0-9]{4}$", "description": "4-digit order number, e.g. '1042'."}},
        "required": ["order_id"],
        "additionalProperties": False,
    },
    read_only=True,
)
def lookup_order(args: dict[str, Any]) -> dict[str, Any]:
    """Return one order's decision-relevant facts.

    TODO(M2):
      - get the order with _require_verified_for_order(args["order_id"])
      - return a TRIMMED dict: order_id, status, items (name, price only), total, order_date,
        delivered_on, expected_delivery, days_since_delivery, days_late, current_price,
        payment (duplicate_charge, duplicate_amount, promo_code, promo_applied, promo_discount),
        refunded_so_far, store_credit_so_far
      - leave out SKUs and customer_id (task statement 5.1: trim tool output)
      Helpers: _days_between(), _days_late(), backend.today(), backend.refunded_amount(order_id),
      backend.credited_amount(order_id)
    """
    raise NotImplementedError("TODO(M2): lookup_order")


# ── 3. process_refund (confusable with issue_store_credit) ─────────────────
REFUND_REASONS = ["return", "damaged", "duplicate_charge", "promo_not_applied", "price_adjustment"]


@register(
    "process_refund",
    # TODO(M2): describe process_refund. It sends MONEY back to the original payment method. List the
    # reasons it may be used for and their policy limits (data/policies.md POL-2, POL-6, POL-9), and
    # that each entitlement is paid once. Say clearly when NOT to use it and name the tool to use
    # instead (issue_store_credit). Mention the $500 per-case limit.
    "TODO(M2)",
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
    """Refund money for one order. run_tool() has already checked the input against the schema.

    TODO(M2): after o = _require_verified_for_order(args["order_id"]), raise ToolError for each failure:
      - BUSINESS: the order was cancelled (nothing to refund)
      - call _money_backstop("process_refund", amount) (provided: the $500 cap and fraud hold, as a backstop)
      - duplicate_charge: BUSINESS unless payment.duplicate_charge; refund at most payment.duplicate_amount
        minus what was already refunded for that reason. It doesn't use up the order's balance.
      - any other reason: VALIDATION when amount > the refundable balance
        (total - backend.refunded_amount(order_id, exclude=("duplicate_charge",)), details: refundable_balance)
      - return/damaged: BUSINESS if not delivered, or outside RETURN_WINDOW_DAYS / DAMAGED_WINDOW_DAYS
        of delivery (details: days_since_delivery, window_days)
      - promo_not_applied: BUSINESS unless a promo code was entered and not applied; at most
        promo_discount minus what was already refunded for this reason (once, POL-9)
      - price_adjustment: BUSINESS unless a single-item order with current_price < total and at most
        PRICE_DROP_WINDOW_DAYS since the order date; at most the difference minus what was already
        refunded for this reason (once, POL-6)
      On success: backend.record_refund(), append a line to state.current().actions, and return the
      refund (refund_id, amount, ...) plus case_refunded_total = backend.refunded_amount().
    """
    raise NotImplementedError("TODO(M2): process_refund")


# ── 4. issue_store_credit ──────────────────────────────────────────────────
@register(
    "issue_store_credit",
    # TODO(M2): describe issue_store_credit. It gives STORE CREDIT (not money back) to spend on a future
    # order: at most $50 per order, once per order, only for deliveries more than 5 days late (POL-5).
    # Say when NOT to use it and name the tool to use instead (process_refund), and that there is no
    # goodwill credit: compensation policy doesn't cover goes to escalate_to_human.
    "TODO(M2)",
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
    """Store credit for one late order.

    TODO(M2): after o = _require_verified_for_order(args["order_id"]) and
    _money_backstop("issue_store_credit", amount):
      - BUSINESS: the order is LATE_DAYS_FOR_CREDIT days late or less (use _days_late(o); details: days_late)
      - BUSINESS: the order already has store credit (backend.credited_amount(order_id) > 0): once per order
      - VALIDATION: amount above STORE_CREDIT_MAX_PER_ORDER (the schema also caps it)
      On success: backend.record_credit(state.current().verified_customer_id, ...), log the action,
      and return the credit (credit_id, amount, ...) plus expires_in_days: 365.
    """
    raise NotImplementedError("TODO(M2): issue_store_credit")


# ── 5. escalate_to_human ───────────────────────────────────────────────────
# Its input schema is also the shape of the handoff: structured output through a tool's schema
# (task statement 4.3), with nullable fields for what may be unknown.
@register(
    "escalate_to_human",
    # TODO(M2): describe escalate_to_human. List the escalation triggers as categorical rules (POL-3,
    # POL-4, POL-6, POL-7, and a transient error that persists after one retry), say when NOT to
    # escalate, and that the handoff must stand alone because the human won't see the chat. Your
    # M5 prompt must use the same triggers: a test checks that they agree.
    "TODO(M2)",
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
    """Create a handoff ticket.

    TODO(M2):
      - VALIDATION if issue_summary, root_cause or recommended_action is empty
      - VALIDATION if the handoff is about a money limit (a denial in state.current().denials, or
        root_cause mentions a limit or cap) and amount_involved is missing
      - the ticket's customer_id is the VERIFIED customer from state, never the model's argument
        (when nobody is verified, store the model's value as claimed_customer_id and identity "not verified")
      - actions_taken = the model's list plus any state.current().actions it left out
      - backend.create_ticket(...), log the action, return ticket_id, queue and expected_response
    """
    raise NotImplementedError("TODO(M2): escalate_to_human")


# ── normalization of tool output (M4 · task statement 1.5) ─────────────────
MONEY_KEYS = {"amount", "total", "price", "current_price", "promo_discount", "duplicate_amount", "refunded_so_far",
              "store_credit_so_far", "refundable", "refundable_balance", "case_refunded_total", "amount_involved"}


def normalize_tool_output(payload: Any, key: str | None = None) -> Any:
    """Make every tool result consistent before the model reasons over it (M4 · task statement 1.5).

    TODO(M4): a pure function. Walk dicts and lists; for a number (not a bool) under a key that
      - ends in "_at" (Unix epoch seconds) → an ISO 8601 UTC string, e.g. "2026-12-01T12:00:00Z"
      - is in MONEY_KEYS → round(float(value), 2)
    Return everything else unchanged. run_tool() already calls it on every successful result.
    """
    return payload  # ⚠ pass-through until M4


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
