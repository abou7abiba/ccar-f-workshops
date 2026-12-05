"""Expose TOOLS as an in-process MCP server for the Agent SDK (PROVIDED).

Tool names seen by the model: mcp__support__<tool>. Errors are returned with
is_error=True and a JSON body (errorCategory, isRetryable, message).
"""
from __future__ import annotations

import json
from typing import Any

from claude_agent_sdk import ToolAnnotations, create_sdk_mcp_server, tool

from .tools import TOOLS, ToolSpec, run_tool

SERVER_NAME = "support"


def _wrap(spec: ToolSpec):
    @tool(spec.name, spec.description, spec.input_schema,
          annotations=ToolAnnotations(readOnlyHint=spec.read_only))
    async def handler(args: dict[str, Any]) -> dict[str, Any]:
        payload, is_error = run_tool(spec.name, args)
        result: dict[str, Any] = {"content": [{"type": "text", "text": json.dumps(payload)}]}
        if is_error:
            result["is_error"] = True
        return result
    return handler


def build_server():
    return create_sdk_mcp_server(SERVER_NAME, "1.0.0", [_wrap(s) for s in TOOLS.values()])
