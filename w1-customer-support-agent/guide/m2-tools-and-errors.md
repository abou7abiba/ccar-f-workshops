# M2 — Tools and structured errors

| ⏱ 45 min core · 73 min full (📚 13 min reading) | Exercise 1 · steps **1** and **3** | Task statements **2.1**, **2.2**, **1.4**, **5.1** | Scenario **S1** | Domains **D2** (18%), D1, D5 |
|---|---|---|---|---|

### 🎯 Objective

Build four of Pine's tools so that the model **picks the right one**, **recovers well when one
fails**, and **can't pay the same thing twice**:

- descriptions that say what each tool does, when to use it and when **not** to (with the deliberately
  confusable pair `process_refund` / `issue_store_credit`)
- errors that tell the model what kind of failure happened (`errorCategory`) and whether trying again
  could help (`isRetryable`)
- money rules checked against the backend **ledger**: each entitlement (a missed promo, a price drop, a
  duplicate charge, a late-delivery credit) is paid once
- output trimmed to what the agent needs, and a handoff a human can act on without the chat

### 💡 Why this matters

The model chooses tools **only** from their names, descriptions and schemas. Two tools with vague,
overlapping descriptions get mixed up, and no amount of prompting fixes that as well as a better
description does. Errors work the same way: "Operation failed" leaves the model guessing; a
`business` error with a clear message lets it explain the policy to the customer, and a `transient`
one lets it retry once. Telling a timeout apart from "no such customer" matters too: the first is a
failure, the second is a valid answer. And if breaking a rule costs money, the rule goes in code: a
tool that refunds the same missed promo three times because the model asked three times is a bug.

### 📚 Learn first (13 min)

Read these before the steps. Articles and docs are timed at 200 words a minute; a refresher is a quick skim of something an earlier module read.

| Resource | Read this part | Why | | Min |
|---|---|---|---|---|
| [R1 · Exam Guide](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716) | Task statements 2.1, 2.2 and sample question 2 | What the exam asks about tool design and errors | First read | 3 |
| [R9 · Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) | Choosing the right tools; Namespacing; Returning meaningful context; Optimizing tool responses for token efficiency; Prompt-engineering your tool descriptions | Descriptions, boundaries and trimmed output | First read | 6 |
| [R14 · MCP specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) | Tools: Error handling (isError) | How tool errors reach the model | First read | 1 |
| [R13 · Claude API docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/implement-tool-use) | Implement tool use: Specifying client tools; Best practices for tool definitions | What makes a tool definition good | First read | 3 |

**Courses, if you haven't done them** (+39 min at the Academy's times; not part of the module time):

- [R4 · Introduction to Model Context Protocol](https://anthropic.skilljar.com/introduction-to-model-context-protocol): “Introducing MCP”, “Defining tools with MCP”. What an MCP tool is. 12 min
- [R2 · Building with the Claude API](https://anthropic.skilljar.com/claude-with-the-anthropic-api): “Tool functions”, “Tool schemas”. Writing a tool and its schema. 17 min
- [R18 · Tool use with the Messages API](https://academy.claude.com/courses/tool-use-with-the-messages-api): “Creating tools that Claude picks”. Fixing tool misrouting. 10 min

**⏩ Extended** (full path, +3 min):

- [R8 · How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system): Production reliability and engineering challenges. Errors as context for the next step (5.3). 3 min

### 🧰 Files

| File | Status | You will |
|---|---|---|
| `src/support_agent/tools.py` → `lookup_order`, `process_refund`, `issue_store_credit`, `escalate_to_human` | `TODO(M2)` descriptions and handlers (they raise `NotImplementedError`); schemas provided | Write them |
| `src/support_agent/tools.py` → `get_customer`, `run_tool()`, `_money_backstop()` | Done | Use `get_customer` as the model; read `run_tool()` |
| `src/support_agent/policy.py` | Provided | The limits: `RETURN_WINDOW_DAYS`, `STORE_CREDIT_MAX_PER_ORDER`… |
| `src/support_agent/backend.py` | Provided | The ledger: `refunded_amount(order_id, reason=…)`, `credited_amount(order_id)`, `record_refund()`… |
| `src/support_agent/errors.py` | Provided | `ToolError(ErrorCategory.X, message, details=...)` |
| `tests/test_m2_tools.py` | Provided (the spec) | Make it green |

### 🛠 Steps

**1. Read the spec (2 min).**

```powershell
uv run python -m pytest -m m2 -q        # expect: 23 failed (0 passed)
```

Read the test names: they are the requirements, for example `test_promo_refund_only_once`. The stubs
raise `NotImplementedError("TODO(M2): …")`, so every failure points at the function to write.

**2. Read what's already handled (2 min).** Open `run_tool()` at the bottom of `tools.py`. Before your
handler runs, it checks the input against the tool's JSON schema (bad input → `validation`, with the
problems listed). After, it maps a backend timeout to `transient` (retryable) and any other unexpected
exception to `internal` (not retryable, "escalate"). **Predict:** if your handler has a typo like
`o["totl"]`, which category does the model see in a live run? (`internal`. In the unit tests you'll see
the traceback instead, because `conftest.py` sets `SUPPORT_RAISE_TOOL_BUGS=1`.)

**3. Write `lookup_order` with Claude Code (7 min).** Let Claude Code write it from the spec, then review:

```text
Implement lookup_order in src/support_agent/tools.py, following the get_customer example and the
TODO(M2) docstring. Write its description too, replacing the TODO comment above it. Then run:
uv run python -m pytest -m m2 -k "lookup or unknown or timeout" -q
```

Review the diff before you accept it. Check that the output is **trimmed** (no SKUs, no `customer_id`)
and that it includes what was already paid (`refunded_so_far`, `store_credit_so_far`).

**4. Write the confusable pair yourself (15 min).** Write the descriptions of `process_refund` and
`issue_store_credit` **by hand**: this is the core skill of the module. Each must say when to use it,
when not to, and name the other tool as the alternative. Then implement both handlers (by hand or with
Claude Code) from their `TODO(M2)` docstrings. Every limit comes from `policy.py`, and every "once"
rule reads the ledger.

<details><summary>💡 Nudge</summary>

Read `data/policies.md` POL-2, POL-5, POL-6 and POL-9, and the tests `test_promo_refund_only_once`,
`test_duplicate_charge_keeps_the_return_balance` and `test_late_delivery_credit_once_per_order`.
`backend.refunded_amount("1051", reason="promo_not_applied")` tells you what was already refunded for
that reason.
</details>
<details><summary>🧩 Shape: a description template that works</summary>

```text
<What it does, in one line, with the key noun in capitals: MONEY back / STORE CREDIT>.
Use it ONLY when: <the cases, with their policy limits>.
Do NOT use it for <the cases that belong to the other tool>. Use <other_tool> instead.
<Prerequisites: look up the order first; limits that are enforced elsewhere; paid once>.
<What errors mean: business errors aren't retryable, explain the policy to the customer>.
```

And the error category for each failure:

| Failure | Category | Retryable |
|---|---|---|
| Backend timeout | transient | yes |
| Amount above the refundable balance, credit above $50, unknown order | validation | no |
| Outside the 30/60-day window, no duplicate charge, not delivered, cancelled, not late enough, **already paid** | business | no |
| Not verified, someone else's order (M4) | permission / validation | no |

`ToolError` sets `isRetryable` from the category for you.
</details>
<details><summary>✅ Answer</summary>

`git diff solution -- src/support_agent/tools.py`, and look at `process_refund` and
`issue_store_credit`. The key lines: a duplicate charge is refunded against `payment.duplicate_amount`
(it's extra money, so it doesn't use up the order's balance), and the promo and price-drop branches
subtract `backend.refunded_amount(oid, reason=...)` before comparing.
</details>

**5. Write `escalate_to_human` (5 min).** The handoff must stand on its own: the human never sees the
chat. Reject an empty `issue_summary`, `root_cause` or `recommended_action`; require `amount_involved`
when the handoff is about a money limit; file the ticket under the **verified** customer (never the
model's argument); and add any actions from `state.current().actions` the model left out.

<details><summary>💡 Nudge</summary>

The four `test_handoff_*` and `test_escalation_*` tests say exactly what's checked.
</details>
<details><summary>✅ Answer</summary>

`git diff solution -- src/support_agent/tools.py`, function `escalate_to_human`.
</details>

**6. Run the whole module (3 min).**

```powershell
uv run python -m pytest -m m2 -q
```

### ✅ Check

**1. Unit tests**

```powershell
uv run python -m pytest -m m2 -q        # expect: 23 passed
```

**2. Golden conversations:** not yet. Pine has tools now but no loop to drive them; that's M3.

**3. Try the tools directly** (no model involved):

```powershell
uv run python -c "from support_agent import state; from support_agent.tools import run_tool as r; state.reset(); print(r('get_customer', {'email':'daniel.reyes@example.com','order_id':'1050'})); print(r('process_refund', {'order_id':'1051','amount':46.5,'reason':'promo_not_applied'})); print(r('process_refund', {'order_id':'1051','amount':46.5,'reason':'promo_not_applied'}))"
```

Expect `verified: True`, a refund of 46.5, then a `business` error: the missed promo is refunded once.

### 🔍 Compare with the solution

```powershell
git diff solution -- src/support_agent/tools.py
```

The reference's diff will also show the identity gate and normalization (M4) and `get_return_label`
(M6); focus on the four descriptions, the error categories and the ledger checks.

### 🧠 Exam lens

**The traps:** fixing tool confusion by adding prompt instructions instead of better descriptions;
returning `"Operation failed"` (no category, no retry guidance); treating "no results" as an error, or a
timeout as "no results"; giving an agent many overlapping tools.

- **Structured output through a tool (4.3):** `escalate_to_human`'s input schema *is* the shape of the
  handoff, with nullable fields (`customer_id`, `amount_involved`) for what may be unknown. The model
  can't hand off without filling it in.
- **Errors as context for the next step (5.3):** a structured error is what lets the agent (or, in W2, a
  coordinator) decide what to do next instead of failing silently. The same idea at multi-agent scale is
  in [R8 · How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
  (the parts on errors compounding and how the agents recover).

**Practise now**: ▶ [Open the M2 practice set (8 questions)](https://abou7abiba.github.io/ccar-f-workshops/CCAR-F_Exam_Simulator.html#set=w1-m2) · offline: `uv run --no-project python ..\tools\practice.py w1-m2`, or open your [local copy](../../docs/CCAR-F_Exam_Simulator.html#set=w1-m2) and pick **W1-M2** under Workshop sets

### 🆘 Troubleshooting

| Symptom | Fix |
|---|---|
| `NotImplementedError: TODO(M2): …` | That function is still the stub: write it |
| `test_descriptions_are_written` fails | Replace the `"TODO(M2)"` string and its comment; aim for 4–8 lines (at least 200 characters) |
| `test_confusable_pair_points_at_each_other` fails | Each description must name the other tool and say "not" somewhere |
| A test fails with `Invalid input: …` | `run_tool()` rejected the input against the schema before your handler ran: read the listed problems |
| A refund test fails with `permission` | You verified the wrong customer: check `verify(...)` in the test against [test-data.md](test-data.md) |

### ➕ Stretch

⏩ Extended: open `src/support_agent/sdk_server.py`: it turns your registry into MCP tools with `is_error`
set on failures. Find where `readOnlyHint` comes from and decide which of your tools should be read-only.

**Checkpoint:** stuck? `git switch -c catch-up-m2 w1-m2` (your work stays on your own branch).
**Next:** [M3 The agentic loop](m3-agentic-loop.md)
