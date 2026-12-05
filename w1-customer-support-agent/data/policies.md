# Harbor & Pine — Support Policies (v1, workshop edition)

"Today" in the mock backend is **2026-12-01** (override with `SUPPORT_TODAY`).

| ID | Policy | Enforcement |
|---|---|---|
| P1 | Verify identity before revealing account data or acting: **email + (order number or last 4 digits of phone)**. | Code: tool-layer gate |
| P2 | Refund window: **30 days** from delivery; **60 days** for items reported damaged. Undelivered orders can't be returned. | Code: `process_refund` business error |
| P3 | The agent may refund at most **$500 per case** (cumulative). Above that, a human approves. | Code: PreToolUse hook |
| P4 | Accounts with `fraud_hold` get no refunds or credits. Escalate. | Code: PreToolUse hook |
| P5 | Goodwill **store credit** up to **$50** when delivery is **more than 5 days late**. | Tool validation + prompt judgment |
| P6 | Price adjustment only for **our own** price drops within **14 days** of the order. Competitor price matching isn't covered by policy, so escalate. | Prompt (policy gap) |
| P7 | If the customer asks for a human, escalate immediately. Don't try to resolve first. | Prompt |
| P8 | If several customers match, ask for another identifier. Never guess, never reveal other customers' data. | Prompt + `get_customer` |
| P9 | Duplicate charges are refunded in full for the duplicated amount. A missed promo code is refunded as the promo discount. | `process_refund` reasons |

Escalation handoff must include: customer ID (if known), issue summary, root cause, amounts involved, actions already taken, and a recommended action.
