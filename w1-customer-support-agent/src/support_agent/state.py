"""Per-case state shared by tools, hooks and prompts (PROVIDED).

One conversation = one case. The workshop runs one case per process at a time,
so a module-level object is enough. In production you'd key this by session_id.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from . import backend


@dataclass
class CaseState:
    verified_customer_id: str | None = None
    fraud_hold: bool = False
    refunded_total: float = 0.0
    credited_total: float = 0.0
    actions: list[str] = field(default_factory=list)   # human-readable log of actions taken
    facts: dict[str, str] = field(default_factory=dict)  # durable facts for the case-facts block


_current = CaseState()


def current() -> CaseState:
    return _current


def reset() -> CaseState:
    """Start a new case: fresh state and a fresh backend ledger."""
    global _current
    _current = CaseState()
    backend.reset()
    return _current
