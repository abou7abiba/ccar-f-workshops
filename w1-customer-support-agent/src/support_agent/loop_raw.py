"""The agentic loop, by hand, on the Messages API (M3a). Exercise 1, step 2 · Task statements 1.1, 2.3.

The Agent SDK runs this loop for you. Building it once shows what the SDK does:
  - call the model with the tool definitions and the FULL message history
  - stop_reason == "tool_use"   → run every tool_use block, append the results, call again
  - stop_reason == "end_turn"   → the agent has finished its turn: return the text
  - stop_reason == "pause_turn" → the API paused a long turn: send the history back to continue
  - stop_reason == "refusal"    → the model declined: return a polite reply, don't loop
The loop ends on stop_reason, never on "the reply sounds finished" and never on an
iteration counter (the counter here is only a safety net against runaway cost).

tool_choice: after a money action is blocked by policy, the next request FORCES
escalate_to_human ({"type": "tool", "name": ...}), so the handoff happens in code, not by hope.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from typing import Any

from . import state
from .config import DEFAULT_MODEL, anthropic_client, load_config
from .hooks import audit_tool_result, check_money_action, record_denial, short_name
from .prompts import SYSTEM_PROMPT, build_case_facts
from .tools import TOOLS, run_tool

SAFETY_LIMIT = 12  # a guard against runaway loops, NOT the way the loop normally ends
FORCE_HANDOFF = {"type": "tool", "name": "escalate_to_human"}
REFUSAL_REPLY = ("I'm sorry, I can't help with that request. I can help with orders, returns, refunds "
                 "and store credit, or connect you with a member of our team.")


@dataclass
class TurnResult:
    reply: str
    tool_calls: list[str] = field(default_factory=list)
    stop_reason: str | None = None
    messages: list[dict[str, Any]] = field(default_factory=list)
    trace: list[dict[str, Any]] = field(default_factory=list)   # each tool call: input, result, errors, denials


def anthropic_tools() -> list[dict[str, Any]]:
    """The same specs the SDK server uses, in Messages API format."""
    return [{"name": s.name, "description": s.description, "input_schema": s.input_schema} for s in TOOLS.values()]


def _text_of(content: list[Any]) -> str:
    return "".join(getattr(b, "text", "") for b in content if getattr(b, "type", None) == "text").strip()


_FACTS = re.compile(r"<case_facts>.*?</case_facts>\s*", re.S)


def drop_stale_case_facts(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Remove <case_facts> blocks from earlier user turns (PROVIDED): only the newest one is current (5.1)."""
    return [{**m, "content": _FACTS.sub("", m["content"])} if m["role"] == "user" and isinstance(m["content"], str)
            else m for m in messages]


def execute_tool_calls(content: list[Any], tool_calls: list[str],
                       trace: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Run every tool_use block of one assistant turn and build the matching tool_result blocks."""
    results = []
    for block in content:
        if getattr(block, "type", None) != "tool_use":
            continue
        tool_calls.append(short_name(block.name))
        # Same rule as the SDK PreToolUse hook (M4): deny money actions that break POL-3/POL-4.
        reason = check_money_action(block.name, block.input, state.current())
        if reason:
            record_denial(block.name, block.input, reason)
            payload, is_error = {"errorCategory": "business", "isRetryable": False, "message": reason}, True
        else:
            payload, is_error = run_tool(block.name, block.input)
        entry = audit_tool_result(block.name, block.input, payload, is_error)   # same audit as PostToolUse
        if trace is not None:
            trace.append({**entry, "denied_by_hook": bool(reason)})
        results.append({"type": "tool_result", "tool_use_id": block.id,
                        "content": json.dumps(payload), "is_error": is_error})
    return results


def run_conversation(user_text: str, *, client: Any = None, model: str | None = None,
                     history: list[dict[str, Any]] | None = None) -> TurnResult:
    """Handle one customer message (plus any earlier history) until the agent ends its turn."""
    if client is None:                      # real API: endpoint, credential and model from .env
        cfg = load_config()
        client, model = anthropic_client(cfg), model or cfg.model
    model = model or os.getenv("CLAUDE_MODEL") or DEFAULT_MODEL
    messages = drop_stale_case_facts(list(history or []))
    messages.append({"role": "user", "content": f"{build_case_facts(state.current())}\n\n{user_text}"})
    tool_calls: list[str] = []
    trace: list[dict[str, Any]] = []
    tool_choice: dict[str, Any] | None = None

    for _ in range(SAFETY_LIMIT):
        kwargs: dict[str, Any] = {"tool_choice": tool_choice} if tool_choice else {}
        response = client.messages.create(model=model, max_tokens=2000, system=SYSTEM_PROMPT,
                                          tools=anthropic_tools(), messages=messages, **kwargs)
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "tool_use":
            denials_before = len(state.current().denials)
            messages.append({"role": "user", "content": execute_tool_calls(response.content, tool_calls, trace)})
            # A blocked money action → force the handoff on the next request; otherwise let the model choose.
            tool_choice = FORCE_HANDOFF if len(state.current().denials) > denials_before else None
            continue
        if response.stop_reason == "pause_turn":
            tool_choice = None
            continue                        # send the paused turn back as is; the API resumes it
        if response.stop_reason in ("end_turn", "stop_sequence"):
            return TurnResult(_text_of(response.content), tool_calls, response.stop_reason, messages, trace)
        if response.stop_reason == "max_tokens":
            return TurnResult(_text_of(response.content) + " [reply cut off: max_tokens]",
                              tool_calls, response.stop_reason, messages, trace)
        if response.stop_reason == "refusal":
            return TurnResult(REFUSAL_REPLY, tool_calls, response.stop_reason, messages, trace)
        raise RuntimeError(f"Unexpected stop_reason: {response.stop_reason}")

    raise RuntimeError(f"Safety limit of {SAFETY_LIMIT} model calls reached. Check for a tool error loop.")
