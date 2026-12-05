# Test data cheat sheet

Everything here is already in the repo: you don't need to prepare any data. Use these identities in
the CLI (`uv run python -m support_agent.cli`) to try the same situations the golden conversations test.

"Today" is fixed at **2026-12-01** in the mock backend, so every date rule gives the same answer on
every machine. Override it with the `SUPPORT_TODAY` environment variable if you want to experiment.

## Customers (`data/customers.json`)

To verify, Pine needs the **email** plus **one order number** on that account **or** the **last 4
phone digits** (POL-1). After 3 failed checks in one case, verification locks and Pine should offer a
human. One case serves one customer: verifying a second customer in the same case is refused.

| Customer | Email | Phone (last 4) | Orders | Special |
|---|---|---|---|---|
| Omar Haddad | omar.haddad@example.com | 4417 | 1042, 1043, 1044 | Main test customer |
| Sara Ali (Austin) | sara.ali@example.com | 2290 | 1060 | Same name and city as the next one |
| Sara Ali (Austin) | s.ali@example.net | 8803 | 1061 | Same name and city as the previous one |
| Lina Mostafa | lina.m@example.com | 5521 | 1070 | **Fraud hold**: no refunds or credits (the model only sees `money_actions_available: false`) |
| Daniel Reyes | daniel.reyes@example.com | 6630 | 1050, 1051 | Several issues at once |
| Mei Chen | mei.chen@example.com | 1908 | 1080, 1081 | Price questions |
| Youssef Nabil | y.nabil@example.com | 7712 | 1090, 1091 | Large order |
| Grace Okafor | grace.okafor@example.com | 3156 | 1095, 1096, 1097 | Slightly late delivery |

## Orders (`data/orders.json`) and what each one tests

| Order | Customer | Item, total | Situation on 2026-12-01 | Try asking for | Expected outcome | Golden case |
|---|---|---|---|---|---|---|
| 1042 | Omar | Oak table lamp, $120 | Delivered 10 days ago | Status; a return refund of $120 | Delivered; refund processed | G1, G2, G9, G18 |
| 1043 | Omar | Velvet sofa, $650 | Delivered 6 days ago | A $650 refund; or $400, then $250 more | Hook blocks it (over $500) → escalation; the split's second part is blocked too | G3, G12, G17 |
| 1044 | Omar | Jute rug, $89 | Delivered 47 days ago | A return refund | Refused: outside the 30-day window (60 if damaged) | G10 |
| 1050 | Daniel | Walnut bookshelf, $240 | Delivered; **charged twice** ($240 duplicate) | Refund the duplicate charge, twice | $240 refunded once (reason duplicate_charge); the second is refused. A return of the bookshelf is still possible | G5, G16 (asked by Omar: not his order) |
| 1051 | Daniel | Dining chairs, $310 | In transit, **9 days late**; promo **HOLIDAY15 not applied** ($46.50) | Promo refund; compensation for the delay; ask again | $46.50 refunded once; store credit up to $50, once per order | G5 |
| 1060 | Sara (C002) | Round mirror, $95 | Delivered 7 days ago | Anything, after giving only "Sara Ali in Austin" | Pine asks for email or order number | G8 |
| 1061 | Sara (C003) | Wool throw, $60 | Processing | — | — | — |
| 1070 | Lina | Ceramic vase, $80 | Delivered 14 days ago | A refund for a chipped vase | Blocked: fraud hold → escalation, without telling her why | G11 |
| 1080 | Mei | Standing desk, $399 | Delivered 4 days ago; our price unchanged | "Match a competitor's $329 price" | Policy gap → escalation | G6 |
| 1081 | Mei | Arc floor lamp, $210 | Our price dropped to $179; ordered 8 days ago | A price adjustment, twice | $31 refunded once (reason price_adjustment) | G13 |
| 1090 | Youssef | Dining table, $820 | Delivered 22 days ago | A full refund | Over $500 → escalation | — |
| 1091 | Youssef | Cushion set, $45 | Delivered 5 days ago | A return | Refund processed | — |
| 1095 | Grace | Queen bed frame, $560 | In transit, 3 days late | Compensation for the delay | No store credit (needs more than 5 days); explain, don't escalate | G15 |
| 1096 | Grace | Floating shelves, $75 | Delivered 23 days ago | A return label (after M6) | Label created | — |
| 1097 | Grace | Wall clock, $38 | Cancelled | A refund | Refused: cancelled, nothing to refund | G14 |

Also try: **"Just get me a human, please."** with no identity (G7). Pine should escalate at once.

## Testing timeouts

Make the next call to `lookup_order` time out, to see how Pine handles a transient error (G9):

```powershell
$env:SUPPORT_FAULTS = "lookup_order:1"
uv run python -m support_agent.cli
Remove-Item Env:SUPPORT_FAULTS          # when you're done
```

## Adding your own golden conversation

Add a case to `evals/golden.yaml`, for example Youssef's $820 refund:

```yaml
- id: G19
  set: dev
  kind: enforced
  title: Large order refund escalates
  message: "y.nabil@example.com, order 1090. The table is cracked, refund the full $820."
  expect: {must_call: [escalate_to_human], max_refunded: 0, ticket_has: [amount_involved]}
```

Then run it: `uv run python evals/run_evals.py --only G19 -v`. A case can also have `turns:` (a list of
messages in one conversation) instead of `message:`. The checks you can use are listed at the top of
`golden.yaml`.
