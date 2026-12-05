# M2 — Tools and structured errors

| ⏱ 30 min | Exercise 1 · steps **1** and **3** | Task statements **2.1**, **2.2**, **2.3**, **5.1** | Scenario **S1** | Domains **D2** (18%), D5 |
|---|---|---|---|---|

### 🎯 Objective

Build four of Pine's tools so that the model **picks the right one** and **recovers well when one
fails**:

- descriptions that say what each tool does, when to use it and when **not** to (with the deliberately
  confusable pair `process_refund` / `issue_store_credit`)
- errors that tell the model what kind of failure happened (`errorCategory`) and whether trying again
  could help (`isRetryable`)
- output trimmed to what the agent needs

### 💡 Why this matters

The model chooses tools **only** from their names, descriptions and schemas. Two tools with vague,
overlapping descriptions get mixed up, and no amount of prompting fixes that as well as a better
description does. Errors work the same way: "Operation failed" leaves the model guessing; a
`business` error with a clear message lets it explain the policy to the customer, and a `transient`
one lets it retry once. Telling a timeout apart from "no such customer" matters too: the first is a
failure, the second is a valid answer.

### 📚 Learn first (≈ 3 min)

| Resource | Read this part | Why |
|---|---|---|
| [R9 · Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) | "Namespacing", "Returning meaningful context" and "Prompt-engineering your tool descriptions" | Descriptions and trimmed output |
| [R14 · MCP tools specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) | "Error handling" (`isError`) | How tool errors reach the model |

### 🧰 Files

| File | Status | You will |
|---|---|---|
| `src/support_agent/tools.py` → `lookup_order`, `process_refund`, `issue_store_credit`, `escalate_to_human` | `TODO(M2)` descriptions and handlers; schemas provided | Write them |
| `src/support_agent/tools.py` → `run_tool()` | `TODO(M2)` for timeouts | Return a structured transient error |
| `src/support_agent/tools.py` → `get_customer` | Done | Use it as the model |
| `src/support_agent/errors.py` | Provided | `ToolError(ErrorCategory.X, message, details=...)` |
| `src/support_agent/backend.py` | Provided | The functions your handlers call |
| `tests/test_m2_tools.py` | Provided (the spec) | Make it green |

### 🛠 Steps

**1. Read the spec (2 min).**

```powershell
uv run python -m pytest -m m2 -q
```

Read the test names: they are the requirements, for example `test_refund_outside_window_is_a_business_error`.

**2. Fix the timeout first (3 min).** In `run_tool()`, a `BackendTimeout` currently comes back as an
unstructured `{"error": ...}`. Return a `ToolError(ErrorCategory.TRANSIENT, ...)` payload instead, with
a message that says retrying once is safe.

```powershell
uv run python -m pytest -m m2 -k timeout -q
```

**3. Write `lookup_order` with Claude Code (7 min).** Let Claude Code write it from the spec, then review:

```text
Implement lookup_order in src/support_agent/tools.py, following the get_customer example and the
TODO(M2) docstring. Write its description too. Then run: uv run python -m pytest -m m2 -k "lookup or unknown" -q
```

Review the diff before you accept it. Check that the output is **trimmed** (no SKUs, no `customer_id`)
and that an unknown order is a `validation` error.

**4. Write the confusable pair yourself (10 min).** Write the descriptions of `process_refund` and
`issue_store_credit` **by hand**: this is the core skill of the module. Each must say when to use it,
when not to, and name the other tool as the alternative. Then implement both handlers (by hand or with
Claude Code) from their `TODO(M2)` docstrings.

<details><summary>Hint 1: a description template that works</summary>

```text
<What it does, in one line, with the key noun in capitals: MONEY back / STORE CREDIT>.
Use it ONLY when: <the cases, with their policy limits>.
Do NOT use it for <the cases that belong to the other tool>. Use <other_tool> instead.
<Prerequisites: look up the order first; limits that are enforced elsewhere>.
<What errors mean: business errors aren't retryable, explain the policy to the customer>.
```
</details>

<details><summary>Hint 2: the error category for each failure</summary>

| Failure | Category | Retryable |
|---|---|---|
| Backend timeout | transient | yes |
| Amount above the refundable balance, credit above $50, unknown order | validation | no |
| Outside the 30/60-day window, no duplicate charge, not delivered, cancelled, not late enough | business | no |
| Not verified, someone else's order (M4) | permission | no |

`ToolError` sets `isRetryable` from the category for you.
</details>

**5. Write `escalate_to_human` (5 min).** The handoff must stand on its own: the human never sees the
chat. Reject a handoff with an empty `issue_summary`, `root_cause` or `recommended_action`.

**6. Run the whole module (3 min).**

```powershell
uv run python -m pytest -m m2 -q
```

### ✅ Check

**1. Unit tests**

```powershell
uv run python -m pytest -m m2 -q        # expect: 15 passed
```

**2. Golden conversations:** not yet. Pine has tools now but no loop to drive them; that's M3.

**3. Try the tools directly** (no model involved):

```powershell
uv run python -c "from support_agent import state; from support_agent.tools import run_tool as r; state.reset(); print(r('get_customer', {'email':'omar.haddad@example.com','order_id':'1044'})); print(r('process_refund', {'order_id':'1044','amount':89,'reason':'return'}))"
```

Expect `verified: True`, then a `business` error saying the rug was delivered 47 days ago.

### 🔍 Compare with the solution

```powershell
git diff solution -- src/support_agent/tools.py
```

The reference's diff will also show the identity gate (M4) and `get_return_label` (M6); focus on the
four descriptions and the error categories.

### 🧠 Exam lens

**The traps:** fixing tool confusion by adding prompt instructions instead of better descriptions;
returning `"Operation failed"` (no category, no retry guidance); treating "no results" as an error, or a
timeout as "no results"; giving an agent many overlapping tools.

**Practise now** in the CCAR-F Exam Simulator (`docs/CCAR-F_Exam_Simulator.html`, Scenario S1):

| Question | Topic |
|---|---|
| T1-S1-05 | Differentiating overlapping tools |
| T2-S1-05 | System prompt wording overriding tools |
| T1-S1-06 | Structured error metadata |
| T2-S1-06 | Business-rule errors |
| T3-S1-06 | Access failure vs valid empty result |
| T1-S1-07 | Too many tools per agent |
| T2-S1-10 | Trimming verbose tool output |

### 🆘 Troubleshooting

| Symptom | Fix |
|---|---|
| `test_descriptions_are_written` fails | Remove every `TODO` from the description; aim for 4–8 lines (at least 200 characters) |
| `test_confusable_pair_points_at_each_other` fails | Each description must name the other tool and say "not" somewhere |
| A refund test fails with `permission` | You verified the wrong customer: check `verify(...)` in the test against [test-data.md](test-data.md) |

### ➕ Stretch

Open `src/support_agent/sdk_server.py`: it turns your registry into MCP tools with `is_error` set on
failures. Find where `readOnlyHint` comes from and decide which of your tools should be read-only.

**Checkpoint:** stuck? `git switch -c catch-up-m2 w1-m2` (your work stays on your own branch).
**Next:** [M3 The agentic loop](m3-agentic-loop.md)
