---
name: new-tool
description: TODO(M6) one sentence saying what the skill does and when Claude should use it
argument-hint: TODO(M6) e.g. "[tool_name] [one-line purpose]"
# TODO(M6): add `context: fork` (run in a sub-context) and `allowed-tools` (the tools the skill needs)
---
# Add a support tool: $ARGUMENTS

TODO(M6): numbered steps Claude follows to add a tool the house way. Cover: what to read first,
where the new section goes in src/support_agent/tools.py, the description and schema template,
_require_verified_for_order, ToolError categories, logging actions, MONEY_TOOLS and _money_backstop
for money tools (limits come from policy.py),
a tests/test_tool_<name>.py file with pytestmark = pytest.mark.m6, running the tests, and what to
report back.
