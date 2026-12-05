"""Mock Harbor & Pine backend (PROVIDED — you don't need to change this file).

Reads data/*.json, keeps an in-memory ledger of refunds, credits and tickets,
and can inject timeouts so you can practice transient errors.

Like many real payment systems, the ledger stamps records with `created_at` in Unix epoch
seconds. The tools normalize that (and money amounts) before the model sees it (M4).
The ledger is the source of truth for money moved in this case: refunded_amount(),
credited_amount() and the totals below read it, so nothing else has to keep a running sum.

  SUPPORT_TODAY   fixed "today" for deterministic date maths (default 2026-12-01)
  SUPPORT_FAULTS  e.g. "lookup_order:1" → the next 1 call to lookup_order times out
"""
from __future__ import annotations

import itertools
import json
import os
from datetime import date, datetime, time, timezone
from functools import lru_cache
from pathlib import Path

DATA_DIR = Path(os.getenv("SUPPORT_DATA_DIR", Path(__file__).resolve().parents[2] / "data"))


class BackendTimeout(Exception):
    """The backend did not answer in time (a transient failure)."""


def today() -> date:
    return date.fromisoformat(os.getenv("SUPPORT_TODAY", "2026-12-01"))


@lru_cache(maxsize=None)
def _load(name: str) -> tuple[dict, ...]:
    with open(DATA_DIR / f"{name}.json", encoding="utf-8") as f:
        return tuple(json.load(f))


# ── fault injection ─────────────────────────────────────────────────────────
_faults: dict[str, int] = {}


def configure_faults(spec: str | None = None) -> None:
    """spec like "lookup_order:1,get_customer:2"; None reads SUPPORT_FAULTS."""
    _faults.clear()
    spec = os.getenv("SUPPORT_FAULTS", "") if spec is None else spec
    for part in filter(None, (p.strip() for p in spec.split(","))):
        op, _, n = part.partition(":")
        _faults[op] = int(n or 1)


def _maybe_fail(op: str) -> None:
    if _faults.get(op, 0) > 0:
        _faults[op] -= 1
        raise BackendTimeout(f"{op} timed out after 5s (backend did not respond)")


# ── read operations ─────────────────────────────────────────────────────────
def find_customers(*, email: str | None = None, name: str | None = None, city: str | None = None) -> list[dict]:
    _maybe_fail("get_customer")
    out = []
    for c in _load("customers"):
        if email and c["email"].lower() != email.strip().lower():
            continue
        if name and c["name"].lower() != name.strip().lower():
            continue
        if city and c["city"].lower() != city.strip().lower():
            continue
        out.append(dict(c))
    return out if (email or name) else []


def get_order(order_id: str) -> dict | None:
    _maybe_fail("lookup_order")
    return next((json.loads(json.dumps(o)) for o in _load("orders") if o["order_id"] == str(order_id)), None)


def orders_for(customer_id: str) -> list[str]:
    return [o["order_id"] for o in _load("orders") if o["customer_id"] == customer_id]


# ── write operations (in-memory ledger) ─────────────────────────────────────
_ids = itertools.count(1)
refunds: list[dict] = []
credits: list[dict] = []
tickets: list[dict] = []


def _stamp() -> int:
    """created_at for a ledger record: Unix epoch seconds on the fixed "today" (deterministic)."""
    noon = datetime.combine(today(), time(12, 0), tzinfo=timezone.utc)
    return int(noon.timestamp()) + len(refunds) + len(credits) + len(tickets) + len(labels)


def _sum(rows: list[dict], order_id: str | None, reasons: tuple[str, ...] | None, exclude: tuple[str, ...]) -> float:
    return round(sum(r["amount"] for r in rows
                     if (order_id is None or r["order_id"] == str(order_id))
                     and (reasons is None or r["reason"] in reasons) and r["reason"] not in exclude), 2)


def refunded_amount(order_id: str | None = None, *, reason: str | tuple[str, ...] | None = None,
                    exclude: tuple[str, ...] = ()) -> float:
    """Refunded so far: for one order (or the whole case if order_id is None), optionally for some reasons."""
    return _sum(refunds, order_id, (reason,) if isinstance(reason, str) else reason, exclude)


def credited_amount(order_id: str | None = None, *, reason: str | tuple[str, ...] | None = None) -> float:
    """Store credit issued so far: for one order (or the whole case), optionally for one reason."""
    return _sum(credits, order_id, (reason,) if isinstance(reason, str) else reason, ())


def record_refund(order_id: str, amount: float, reason: str) -> dict:
    r = {"refund_id": f"RF-{next(_ids):05d}", "order_id": str(order_id), "amount": amount, "reason": reason,
         "created_at": _stamp()}
    refunds.append(r)
    return r


def record_credit(customer_id: str, order_id: str, amount: float, reason: str) -> dict:
    c = {"credit_id": f"SC-{next(_ids):05d}", "customer_id": customer_id, "order_id": str(order_id),
         "amount": amount, "reason": reason, "created_at": _stamp()}
    credits.append(c)
    return c


def create_ticket(payload: dict) -> dict:
    t = {"ticket_id": f"ESC-{next(_ids):05d}", **payload, "created_at": _stamp()}
    tickets.append(t)
    return t


labels: list[dict] = []


def create_return_label(order_id: str) -> dict:
    """Used by the get_return_label tool you add in M6."""
    lb = {"label_id": f"RL-{next(_ids):05d}", "order_id": str(order_id), "carrier": "ParcelPine",
          "qr_code_url": f"https://returns.harborandpine.example/qr/{order_id}", "created_at": _stamp()}
    labels.append(lb)
    return lb


def reset() -> None:
    """Clear the ledger and re-read SUPPORT_FAULTS. Called at the start of each case."""
    refunds.clear(); credits.clear(); tickets.clear(); labels.clear()
    configure_faults()
