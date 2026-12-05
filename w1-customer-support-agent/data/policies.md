# Harbor & Pine — Support Policies (v2, workshop edition)

"Today" in the mock backend is **2026-12-01** (override with `SUPPORT_TODAY`).
Policy IDs are `POL-1` … `POL-9`. The system prompt's `<policies>` section is generated from this table,
and the limits live once in `src/support_agent/policy.py`.

| ID | Policy | Enforcement |
|---|---|---|
| POL-1 | Verify identity before revealing account data or acting: **email + (order number or last 4 digits of phone)**. After **3 failed checks** in a case, stop asking and offer a human. One case serves one customer. | Code: tool-layer gate in `get_customer` and the tools |
| POL-2 | Refund window: **30 days** from delivery; **60 days** for items reported damaged. Undelivered orders can't be returned. | Code: `process_refund` business error |
| POL-3 | The agent may refund at most **$500 per case** (cumulative). Above that, a human approves. | Code: PreToolUse hook, plus a backstop in the tool |
| POL-4 | Accounts on fraud hold get no refunds or credits. Escalate, and don't tell the customer why. | Code: PreToolUse hook, plus a backstop in the tool |
| POL-5 | **Store credit** (not money back) of up to **$50 per order**, once per order, when a delivery is **more than 5 days late**. There is no other store credit. | Code: `issue_store_credit` |
| POL-6 | Price adjustment: if **our own** price for the item drops and the customer asks **within 14 days of the order date**, refund the difference once (single-item orders; the price that counts is the one on the day they ask). Competitor price matching isn't covered by policy, so escalate. | Code: `process_refund` (eligibility) + prompt (competitor gap) |
| POL-7 | If the customer asks for a human, escalate immediately. Don't verify or try to resolve first. | Prompt |
| POL-8 | If several customers match, ask for another identifier. Never guess, never reveal other customers' data. | Prompt + `get_customer` |
| POL-9 | A duplicate charge is refunded for the duplicated amount, once. A missed promo code is refunded as the promo discount, once. | Code: `process_refund` |

Escalation handoff must include: customer ID (if verified), issue summary, root cause, the amount involved when money is
part of it, actions already taken, and a recommended action. `escalate_to_human` adds the actions logged in the case.
