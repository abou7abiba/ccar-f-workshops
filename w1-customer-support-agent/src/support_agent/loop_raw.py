"""The agentic loop, by hand, on the Messages API (M3a). Exercise 1, step 2 · Task statement 1.1.

The Agent SDK runs this loop for you. Building it once shows what the SDK does:
  - call the model with the tool definitions and the FULL message history
  - stop_reason == "tool_use"  → run every tool_use block, append the results, call again
  - stop_reason == "end_turn"  → the agent has finished its turn: return the text
The loop ends on stop_reason, never on "the reply sounds finished" and never on an
iteration counter (the counter here is only a safety net against runaway cost).
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any

from . import state
from .config import DEFAULT_MODEL, anthropic_client, load_config
from .hooks import check_money_action, short_name
from .prompts import SYSTEM_PROMPT, build_case_facts
from .tools import TOOLS, run_tool

SAFETY_LIMIT = 12  # a guard against runaway loops, NOT the way the loop normally ends


@dataclass
class TurnResult:
    reply: str
    tool_calls: list[str] = field(default_factory=list)
    stop_reason: str | None = None
    messages: list[dict[str, Any]] = field(default_factory=list)


def anthropic_tools() -> list[dict[str, Any]]:
    """The same specs the SDK server uses, in Messages API format."""
    return [{"name": s.name, "description": s.description, "input_schema": s.input_schema} for s in TOOLS.values()]


def _text_of(content: list[Any]) -> str:
    return "".join(getattr(b, "text", "") for b in content if getattr(b, "type", None) == "text").strip()


def execute_tool_calls(content: list[Any], tool_calls: list[str]) -> list[dict[str, Any]]:
    """Run every tool_use block of one assistant turn and build the matching tool_result blocks."""
    results = []
    for block in content:
        if getattr(block, "type", None) != "tool_use":
            continue
        tool_calls.append(short_name(block.name))
        # Same rule as the SDK PreToolUse hook (M4): deny money actions that break P3/P4.
        reason = check_money_action(block.name, block.input, state.current())
        if reason:
            payload, is_error = {"errorCategory": "business", "isRetryable": False, "message": reason}, True
        else:
            payload, is_error = run_tool(block.name, block.input)
        # TODO(M3): append a tool_result block for this tool_use:
        #   type "tool_result", the SAME tool_use_id as the block, content = the payload as a JSON
        #   string, and is_error. (R13 → "Implement tool use")
    return results


def run_conversation(user_text: str, *, client: Any = None, model: str | None = None,
                     history: list[dict[str, Any]] | None = None) -> TurnResult:
    """Handle one customer message (plus any earlier history) until the agent ends its turn."""
    if client is None:                      # real API: endpoint, credential and model from .env
        cfg = load_config()
        client, model = anthropic_client(cfg), model or cfg.model
    model = model or os.getenv("CLAUDE_MODEL") or DEFAULT_MODEL
    messages = list(history or [])
    messages.append({"role": "user", "content": f"{build_case_facts(state.current())}\n\n{user_text}"})
    tool_calls: list[str] = []

    for _ in range(SAFETY_LIMIT):
        response = client.messages.create(model=model, max_tokens=2000, system=SYSTEM_PROMPT,
                                          tools=anthropic_tools(), messages=messages)
        messages.append({"role": "assistant", "content": response.content})

        # TODO(M3): decide what happens next from response.stop_reason:
        #   "tool_use"                  → run the tools (execute_tool_calls), append ONE user message
        #                                 holding all the tool_result blocks, and loop again
        #   "end_turn" / "stop_sequence"→ return TurnResult(_text_of(response.content), tool_calls,
        #                                 response.stop_reason, messages)
        #   "max_tokens"                → return the text + " [reply cut off: max_tokens]"
        #   anything else               → raise RuntimeError
        return TurnResult(_text_of(response.content), tool_calls, response.stop_reason, messages)

    raise RuntimeError(f"Safety limit of {SAFETY_LIMIT} model calls reached. Check for a tool error loop.")
