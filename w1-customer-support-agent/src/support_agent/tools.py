"""The five support tools. Exercise 1, steps 1 and 3 · Task statements 2.1, 2.2, 5.1.

One source of truth for each tool: name, description, JSON input schema and a
plain-Python handler. The raw Messages API loop (loop_raw.py) and the Agent SDK
MCP server (sdk_server.py) are both generated from TOOLS, so a description you
improve here improves both.

Handlers return a dict on success or raise ToolError. run_tool() turns both
into (payload, is_error) for the loops.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any, Callable

from . import backend, state
from .errors import ErrorCategory, ToolError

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


# ── helpers ────────────────────────────────────────────────────────────────
def _days_between(a: str | None, b: date) -> int | None:
    return None if not a else (b - date.fromisoformat(a)).days


def _require_verified_for_order(order_id: str) -> dict:
    """P1 prerequisite gate (M4). Return the order if the verified customer owns it.

    TODO(M4): raise ToolError(ErrorCategory.PERMISSION, ...) when
      - no customer is verified yet (state.current().verified_customer_id is None), or
      - the order belongs to a different customer (don't reveal that it exists).
    Messages should tell the agent what to do next.
    """
    order = backend.get_order(order_id)
    if order is None:
        raise ToolError(ErrorCategory.VALIDATION,
                        f"No order {order_id} exists. Confirm the order number with the customer.")
    return order  # ⚠ no identity check yet: any order can be read and refunded


# ── 1. get_customer (worked example: read this one first) ─────────────────────
@register(
    "get_customer",
    """
Find and verify a Harbor & Pine customer. ALWAYS call this first in a conversation, before any
other tool, and before discussing account or order details.

Verification needs the customer's email PLUS either an order number on their account or the last
4 digits of their phone. With email alone, the tool confirms a match but returns no account data.
If only a name (and city) is given, the tool returns how many customers match. When it reports
multiple_matches, ask for the email or an order number. Never guess between customers.

Returns: verified (bool), and when verified: customer_id, name, tier, fraud_hold, order_ids.
A result with matches: 0 is a valid answer (no such customer), not an error.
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
    if email:
        matches = backend.find_customers(email=email)
        if not matches:
            return {"matches": 0, "verified": False,
                    "note": "No customer with that email. Ask the customer to double-check it."}
        c = matches[0]
        if not (order_id or last4):
            return {"matches": 1, "verified": False,
                    "needs": "order_id or phone_last4 to verify identity before sharing anything"}
        ok = (bool(order_id) and str(order_id) in backend.orders_for(c["customer_id"])) or \
             (bool(last4) and last4 == c["phone_last4"])
        if not ok:
            raise ToolError(ErrorCategory.PERMISSION,
                            "Identity check failed: the second factor doesn't match this email. Ask the customer "
                            "to re-check it. Don't reveal which part was wrong.")
        cs = state.current()
        cs.verified_customer_id, cs.fraud_hold = c["customer_id"], c["fraud_hold"]
        cs.facts["customer"] = f'{c["customer_id"]} {c["name"]} (verified, tier {c["tier"]})'
        if c["fraud_hold"]:
            cs.facts["fraud_hold"] = "yes: no refunds or credits, escalate money requests"
        return {"verified": True, "customer_id": c["customer_id"], "name": c["name"], "tier": c["tier"],
                "fraud_hold": c["fraud_hold"], "order_ids": backend.orders_for(c["customer_id"])}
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
TODO(M2): describe lookup_order. Say what it returns (status, dates, payment flags, refunds so far),
when to use it (order status questions; checking facts BEFORE any refund or credit), that it needs a
verified customer, that it never changes anything, and what to do on a transient error.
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
    """Return one order's decision-relevant facts.

    TODO(M2):
      - get the order with _require_verified_for_order(order_id)
      - return a TRIMMED dict: order_id, status, items (name, price only), total, order_date,
        delivered_on, expected_delivery, days_since_delivery, days_late, current_price,
        payment (duplicate_charge, promo_code, promo_applied, promo_discount), refunded_so_far
      - leave out SKUs and customer_id (task statement 5.1: trim tool output)
      Helpers: _days_between(), backend.today(), backend.refunded_amount()
    """
    raise ToolError(ErrorCategory.VALIDATION, "lookup_order is not implemented yet (TODO M2).")


# ── 3. process_refund (confusable with issue_store_credit) ─────────────────
REFUND_REASONS = ["return", "damaged", "duplicate_charge", "promo_not_applied", "price_adjustment"]


@register(
    "process_refund",
    """
TODO(M2): describe process_refund. It sends MONEY back to the original payment method. List the
reasons it may be used for and their policy limits (data/policies.md P2, P6, P9). Say clearly when NOT
to use it and name the tool to use instead (issue_store_credit). Mention the $500 per-case limit.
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
    """Refund money for one order.

    TODO(M2): after _require_verified_for_order(), raise ToolError for each failure:
      - BUSINESS: the order was cancelled (nothing to refund)
      - VALIDATION: amount above the refundable balance (total - backend.refunded_amount())
      - BUSINESS: return/damaged outside 30/60 days of delivery (details: days_since_delivery,
        window_days) or not delivered yet; duplicate_charge without payment.duplicate_charge;
        promo_not_applied without an unapplied promo (amount <= promo_discount);
        price_adjustment without an own-site price drop within 14 days of the order
      On success: backend.record_refund(), add the amount to state.current().refunded_total,
      append a line to state.current().actions, and return the refund (refund_id, amount, ...).
    """
    raise ToolError(ErrorCategory.VALIDATION, "process_refund is not implemented yet (TODO M2).")


# ── 4. issue_store_credit ──────────────────────────────────────────────────
@register(
    "issue_store_credit",
    """
TODO(M2): describe issue_store_credit. It gives STORE CREDIT (not money back), at most $50, for
deliveries more than 5 days late or approved goodwill. Say when NOT to use it and name the tool to use
instead (process_refund).
""",
    {
        "type": "object",
        "properties": {
            "order_id": {"type": "string", "pattern": "^[0-9]{4}$"},
            "amount": {"type": "number", "exclusiveMinimum": 0, "maximum": 50},
            "reason": {"type": "string", "enum": ["late_delivery", "goodwill"]},
        },
        "required": ["order_id", "amount", "reason"],
        "additionalProperties": False,
    },
)
def issue_store_credit(args: dict[str, Any]) -> dict[str, Any]:
    """Give goodwill store credit (max $50).

    TODO(M2): after _require_verified_for_order(), raise ToolError for each failure:
      - VALIDATION: amount above 50
      - BUSINESS: reason late_delivery but the order is 5 days late or less (use lookup_order's days_late)
      On success: backend.record_credit(), add to state.current().credited_total, log an action,
      and return the credit with expires_in_days.
    """
    raise ToolError(ErrorCategory.VALIDATION, "issue_store_credit is not implemented yet (TODO M2).")


# ── 5. escalate_to_human ───────────────────────────────────────────────────
@register(
    "escalate_to_human",
    """
TODO(M2): describe escalate_to_human. List WHEN to escalate (asks for a human, over the $500 limit
or fraud hold, policy gap such as competitor price matching, stuck after a retry) and when NOT to.
Say that the human won't see the chat, so the handoff must stand alone.
""",
    {
        "type": "object",
        "properties": {
            "customer_id": {"type": ["string", "null"], "description": "Verified customer ID, or null if not verified."},
            "issue_summary": {"type": "string", "minLength": 10},
            "root_cause": {"type": "string", "description": "Why the agent can't resolve it (policy, limit, request)."},
            "amount_involved": {"type": ["number", "null"]},
            "actions_taken": {"type": "array", "items": {"type": "string"}},
            "recommended_action": {"type": "string"},
            "priority": {"type": "string", "enum": ["low", "normal", "high"]},
        },
        "required": ["issue_summary", "root_cause", "actions_taken", "recommended_action", "priority"],
        "additionalProperties": False,
    },
)
def escalate_to_human(args: dict[str, Any]) -> dict[str, Any]:
    """Create a structured handoff ticket.

    TODO(M2):
      - raise ToolError(VALIDATION, ...) naming any empty field among issue_summary, root_cause,
        recommended_action (the handoff must stand alone)
      - backend.create_ticket({...args, customer_id: args customer_id or the verified one})
      - log an action and return ticket_id, queue and expected_response
    """
    raise ToolError(ErrorCategory.VALIDATION, "escalate_to_human is not implemented yet (TODO M2).")


# ── dispatcher used by both loops ───────────────────────────────────────────
def run_tool(name: str, args: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    """Run a tool by its short name. Returns (payload, is_error). Never raises."""
    spec = TOOLS.get(name)
    if spec is None:
        return ToolError(ErrorCategory.VALIDATION, f"Unknown tool '{name}'.").to_payload(), True
    try:
        return spec.handler(dict(args or {})), False
    except ToolError as e:
        return e.to_payload(), True
    except backend.BackendTimeout as e:
        # TODO(M2): return a structured TRANSIENT error (ToolError(...).to_payload(), True) that tells
        # the agent it may retry once. Right now the agent gets an unstructured message.
        return {"error": str(e)}, True
    except (KeyError, TypeError, ValueError) as e:
        return ToolError(ErrorCategory.VALIDATION, f"Invalid input: {e}").to_payload(), True
