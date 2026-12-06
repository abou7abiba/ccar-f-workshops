---
name: new-tool
description: Scaffold a new Harbor & Pine support tool in src/support_agent/tools.py with a house-style description, JSON schema, identity gate, structured errors and a pytest file. Use when adding a tool to the support agent.
argument-hint: "[tool_name] [one-line purpose]"
context: fork
allowed-tools: Read, Grep, Glob, Edit, Write, Bash(uv run python -m pytest *)
---
# Add a support tool: $ARGUMENTS

1. Read `src/support_agent/tools.py` (follow the `get_customer` worked example), `data/policies.md`
   and `.claude/rules/tools.md`. If the tool needs backend data, look in `src/support_agent/backend.py`;
   don't invent backend functions.
2. Add a new section before `# ── normalization of tool output` with `@register(name, description, schema)`:
   - Description: what it does, when to use it, when NOT to use it (name the alternative tool), what it returns.
   - Schema: `required`, `enum`/`pattern` where they fit, `"additionalProperties": false`.
3. In the handler:
   - Call `_require_verified_for_order(order_id)` first if the tool touches an order.
   - Raise `ToolError(ErrorCategory.…)` for every failure (business for policy, validation for bad input).
   - Append a short line to `state.current().actions` when the tool changes something.
   - Return only the fields the agent needs.
4. If the tool moves money, add it to `MONEY_TOOLS` in `hooks.py` (the hook matcher is built from it),
   call `_money_backstop()` before recording, and take limits from `policy.py`.
5. Write `tests/test_tool_<name>.py` with `pytestmark = pytest.mark.m6`: one success case, the
   identity gate, and each business or validation error. Use `call()` and `verify()` from conftest.
6. Run `uv run python -m pytest tests/test_tool_<name>.py -q` and fix until green.
7. Reply with: the tool's description, the tests you added, and anything you weren't sure about.
