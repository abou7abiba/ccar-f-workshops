# Harbor & Pine support agent ("Pine") — Workshop 1

## Project
An AI customer support agent for Harbor & Pine Home Goods (fictional), built with the Claude Agent SDK.
It resolves returns, refunds, billing and delivery questions with five MCP tools over a mock backend
(`data/*.json`), and escalates to humans with a structured handoff. Policies POL-1…POL-9: `data/policies.md`;
their limits live once in `src/support_agent/policy.py`.

## Commands
- Install: `uv sync`
- All unit tests (no API key needed): `uv run python -m pytest -q`
- One module's tests: `uv run python -m pytest -m m4 -q`
- Golden evals (calls the model): `uv run python evals/run_evals.py --only G1,G3 -v`
- Chat with the agent: `uv run python -m support_agent.cli` (add `--raw` for the Messages API loop)

## Conventions
- Every tool is registered once in `src/support_agent/tools.py` with `@register(name, description, schema)`.
  Both loops (raw and SDK) are generated from that registry.
- Tool handlers return a dict, or raise `ToolError(ErrorCategory.X, message)`. Never return an error as
  a normal result, and never report a valid empty result as an error.
- Error messages tell the agent what to do next ("Call get_customer first…").
- Tests are the spec: each module has `tests/test_mN_*.py` marked `@pytest.mark.mN`.

## Enforced in code
- POL-1 identity: `_require_verified_for_order()` in tools.py gates every tool that reads or acts on an order.
- POL-3 $500 cumulative refund cap and POL-4 fraud hold: `check_money_action()` in hooks.py, wired as a
  PreToolUse hook (SDK) and called by the raw loop, with `_money_backstop()` in the tools as a second line.
- POL-5, POL-6, POL-9 (credit and refund limits, one payout per entitlement): checked in the tools against
  the backend ledger. Rules about money or identity never live only in a prompt.

## Never
- Never put customer data from one case into another case or into logs.
- Never print or commit `ANTHROPIC_API_KEY`; it lives in `.env` (gitignored).
- Never weaken a test to make it pass: fix the code.
