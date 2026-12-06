---
paths:
  - "src/support_agent/tools*.py"
---
# Writing support tools

- Description template: what it does → when to use it → when NOT to use it (name the tool to use
  instead) → what it returns. Aim for 4–8 lines. The model chooses tools from these words.
- Inputs: JSON Schema with `required`, `enum` for closed sets, `pattern` for IDs, and
  `"additionalProperties": false`.
- Any tool that reads or acts on an order calls `_require_verified_for_order(order_id)` first.
- Errors: raise `ToolError` with the right category. transient = retry may work (timeouts);
  validation = fix the input; business = a policy says no; permission = not allowed (identity).
  Don't catch your own bugs: `run_tool()` reports them as `internal` errors.
- Limits come from `policy.py` (e.g. `REFUND_CAP_USD`), never a number typed into a tool.
- Each entitlement is paid once: check the ledger (`backend.refunded_amount(order_id, reason=…)`).
- Return only the fields the agent needs to decide. Leave out SKUs and internal IDs.
- A tool that moves money goes in `MONEY_TOOLS` in hooks.py (the hook matcher is built from it) and
  calls `_money_backstop()` before recording anything.
