"""Per-case state shared by tools, hooks and prompts (PROVIDED).

One conversation = one case. The workshop runs one case per process at a time,
so a module-level object is enough. In production you'd key this by session_id.
TODO(W2): Workshop 2 runs parallel subagents, so it needs per-session state, not this singleton.

Money totals are NOT stored here: refunded_total and credited_total read the backend ledger,
which is the source of truth (a running sum you have to remember to update is a bug waiting to happen).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from . import backend


@dataclass
class CaseState:
    verified_customer_id: str | None = None
    fraud_hold: bool = False             # kept here, not shown to the model (it sees money_actions_available)
    verify_failures: int = 0             # failed second-factor attempts in this case (POL-1 limit)
    actions: list[str] = field(default_factory=list)       # human-readable log of actions taken
    facts: dict[str, str] = field(default_factory=dict)    # durable facts for the case-facts block
    denials: list[dict[str, Any]] = field(default_factory=list)  # money actions blocked by the hook (M4)
    audit: list[dict[str, Any]] = field(default_factory=list)    # PostToolUse audit log (M4)

    @property
    def refunded_total(self) -> float:
        return backend.refunded_amount()

    @property
    def credited_total(self) -> float:
        return backend.credited_amount()


_current = CaseState()


def current() -> CaseState:
    return _current


def reset() -> CaseState:
    """Start a new case: fresh state and a fresh backend ledger."""
    global _current
    _current = CaseState()
    backend.reset()
    return _current
