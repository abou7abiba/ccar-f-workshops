"""The same agent on the Claude Agent SDK (M3b). Task statements 1.1, 2.3.

The SDK runs the agentic loop. You configure it: system prompt, tools (an
in-process MCP server), which tools are allowed, hooks, and isolation from the
developer's own Claude Code settings.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ClaudeSDKClient, ResultMessage,
                              ToolResultBlock, ToolUseBlock, UserMessage)

from . import state
from .config import ModelConfig, load_config, sdk_env
from .hooks import HOOKS, _payload_of, short_name
from .prompts import SYSTEM_PROMPT, build_case_facts
from .sdk_server import SERVER_NAME, build_server


def build_options(model: str | None = None, cfg: ModelConfig | None = None) -> ClaudeAgentOptions:
    """TODO(M3): configure the agent. Add to ClaudeAgentOptions (R12 → Agent SDK overview, custom tools):
      - mcp_servers: {SERVER_NAME: build_server()}
      - allowed_tools: pre-approve only the support tools (one wildcard, mcp__<server>__*)
      - tools: remove Claude Code's built-in tools (Bash, Read, Edit...)
      - hooks: HOOKS (wired now, implemented in M4)
      - setting_sources: load none, so your own CLAUDE.md and settings don't leak into the agent
      - max_turns: a safety cap, e.g. 12
    The endpoint settings from .env (env=sdk_env(cfg)) are already passed for you.
    """
    cfg = cfg or load_config()                       # endpoint, credential and model from .env
    return ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        model=model or cfg.model,
        env=sdk_env(cfg),                            # base URL + credential for the Claude Code runtime
    )


@dataclass
class TurnResult:
    reply: str
    tool_calls: list[str] = field(default_factory=list)
    cost_usd: float | None = None
    session_id: str | None = None
    is_error: bool = False             # the SDK reports a failed turn here (e.g. subtype error_max_turns)
    subtype: str | None = None
    trace: list[dict[str, Any]] = field(default_factory=list)   # each tool call: input, result, errors, denials


async def ask(client: ClaudeSDKClient, text: str) -> TurnResult:
    """Send one customer message on an open client and collect the agent's turn (PROVIDED)."""
    await client.query(f"{build_case_facts(state.current())}\n\n{text}")
    result, pending = TurnResult(reply=""), {}
    async for message in client.receive_response():
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, ToolUseBlock):
                    result.tool_calls.append(short_name(block.name))
                    pending[block.id] = {"tool": short_name(block.name), "input": block.input}
                    result.trace.append(pending[block.id])
        elif isinstance(message, UserMessage) and isinstance(message.content, list):
            for block in message.content:
                if isinstance(block, ToolResultBlock) and block.tool_use_id in pending:
                    payload, is_error = _payload_of({"content": block.content, "is_error": block.is_error})
                    entry = pending[block.tool_use_id]
                    entry.update(result=payload, is_error=bool(is_error),
                                 denied_by_hook="BLOCKED by policy" in str(payload))
                    if isinstance(payload, dict) and payload.get("errorCategory"):
                        entry["errorCategory"] = payload["errorCategory"]
        elif isinstance(message, ResultMessage):
            result.reply = message.result or ""
            result.cost_usd, result.session_id = message.total_cost_usd, message.session_id
            result.is_error, result.subtype = message.is_error, message.subtype
    return result


async def run_case(text: str, model: str | None = None) -> TurnResult:
    """A fresh case: new state, new client, one customer message."""
    state.reset()
    async with ClaudeSDKClient(options=build_options(model)) as client:
        return await ask(client, text)
