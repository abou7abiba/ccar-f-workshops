# M4 — Enforcement in code: the identity gate, the $500 hook, and normalized output

| ⏱ 32 min core · 57 min full (📚 10 min reading) | Exercise 1 · step 4 | Task statements **1.4**, **1.5** | Scenario **S1** | Domain **D1** (27%) |
|---|---|---|---|---|

### 🎯 Objective

Make two policies **impossible to break**, whatever the model decides, and make every tool result
consistent before the model reasons over it:

- **POL-1:** no account data or action before identity is verified (a prerequisite gate in the tool layer).
- **POL-3 / POL-4:** no refund that takes the case above $500, and no money at all on a fraud-hold account
  (a `PreToolUse` hook that **denies** the call and tells the agent to escalate).
- **Task statement 1.5:** normalize tool output (ISO dates, money in cents) and audit every result with
  a `PostToolUse` hook.

> **Rule of the day:** if breaking a rule costs money or exposes data, enforce it in code. Prompts are for judgment.

### 💡 Why this matters

A system prompt that says "never refund more than $500" works most of the time. "Most of the time" is
fine for tone and judgment, but not for money or someone else's account data. When a rule must hold
**every** time, put it where the model can't skip it: in the tool layer (a prerequisite gate) or in a
hook that runs before the tool. The model still decides what to do next, and a good denial message tells
it how to recover (escalate) instead of retrying.

**Hook + backstop.** The hook is the primary control: it stops the call *before* it runs and tells the
model what to do instead. The tools also keep a provided backstop, `_money_backstop()`, where the money
actually moves, so the rule still holds if some loop, script or test calls a tool without the hook:
defense in depth.

### 📚 Learn first (10 min)

Read these before the steps. Articles and docs are timed at 200 words a minute; a refresher is a quick skim of something an earlier module read.

| Resource | Read this part | Why | | Min |
|---|---|---|---|---|
| [R1 · Exam Guide](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716) | Task statements 1.4, 1.5 and sample question 1 | Why a prompt instruction isn't enough when compliance must be guaranteed | First read | 3 |
| [R12 · Agent SDK docs](https://code.claude.com/docs/en/agent-sdk/hooks) | Hooks: How hooks work; Matchers; Callback functions (inputs and outputs) | The exact hook shapes | First read | 7 |

**Courses, if you haven't done them** (+7 min at the Academy's times; not part of the module time):

- [R3 · Claude Code in Action](https://anthropic.skilljar.com/claude-code-in-action): “Hooks”. Hooks in Claude Code itself: same events, same idea. 7 min

**⏩ Extended** (full path, +10 min):

- [P4 · Anti-patterns catalog (practice resource)](https://github.com/ahmdhsn-dev/ccaf-study-guide): Prompt-only enforcement. The trap the exam sets around this topic. 10 min

### 🧰 Files

| File | Status | You will |
|---|---|---|
| `src/support_agent/tools.py` → `_require_verified_for_order()` | `TODO(M4)` stub (checks only that the order exists) | Implement the POL-1 gate |
| `src/support_agent/hooks.py` → `check_money_action()`, `pre_tool_use()` | `TODO(M4)` stubs that allow everything | Implement POL-3/POL-4 and the SDK deny decision |
| `src/support_agent/tools.py` → `normalize_tool_output()` | `TODO(M4)` pass-through | Normalize dates and money |
| `src/support_agent/hooks.py` → `post_tool_use()` | `TODO(M4)` stub | Write the audit hook |
| `src/support_agent/tools.py` → `_money_backstop()`; `hooks.py` → `record_denial()`, `audit_tool_result()`, `HOOKS` | Provided | Read them |
| `src/support_agent/state.py` | Provided | `verified_customer_id`, `fraud_hold`, `refunded_total` (reads the ledger), `denials`, `audit` |
| `tests/test_m4_enforcement.py` | Provided (the spec) | Make it green |

### 🛠 Steps

**1. Read the spec first (2 min).** Run the module's tests and read the failures. They are your requirements.

```powershell
uv run python -m pytest -m m4 -q        # expect: 10 failed (0 passed)
```

**2. Implement the POL-1 gate with Claude Code (5 min).** In VS Code, open the Claude Code panel and ask:

```text
Read tests/test_m4_enforcement.py and src/support_agent/state.py. Implement
_require_verified_for_order() in tools.py so that account data and actions need a
verified customer who owns the order. Raise ToolError with category PERMISSION and a
message that tells the agent what to do next when nobody is verified. For an order on
someone else's account, raise exactly the same error as for an unknown order. Then run:
uv run python -m pytest -m m4 -k "verif or another or look_the_same" -q
```

Review the diff before accepting it. Check that the error message *instructs* the agent ("Call
get_customer with…"), and that a verified customer can't tell "this order exists for someone else" from
"no such order", or they could probe order numbers.

**3. Write the POL-3/POL-4 rule as a pure function (5 min).** Implement `check_money_action()` yourself.
It's ten lines, and writing it by hand is the point. Return a **reason string** when the call must be
blocked, or `None` otherwise. The reason is what the model reads, so make it say:

- which policy blocked the call (start it with `BLOCKED by policy POL-3:` or `POL-4:`)
- *don't retry or split the amount*
- *call `escalate_to_human`*

<details><summary>💡 Nudge</summary>

`cs.refunded_total` is already the case total from the ledger, so the check is cumulative for free.
Test fraud hold first: on a fraud-hold account, no amount is OK.
</details>
<details><summary>✅ Answer</summary>

`git diff solution -- src/support_agent/hooks.py`, function `check_money_action`.
</details>

**4. Wrap it as an SDK hook (3 min).** Complete `pre_tool_use()`: on a denial, call
`record_denial(...)` (the evals and the handoff use it), then return:

```python
{"hookSpecificOutput": {"hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": reason}}
```

`HOOKS` already registers it. Its matcher is **built from `MONEY_TOOLS`** (`matcher_for(MONEY_TOOLS)`),
so a new money tool can't be added to one and forgotten in the other.

**5. Normalize tool output and audit it (6 min, task statement 1.5).** The backend stamps ledger records
with `created_at` in Unix epoch seconds and computes money as floats, like many real systems. Implement
`normalize_tool_output()` (a pure function: `..._at` numbers → ISO 8601 UTC, money fields → cents).
`run_tool()` already calls it on every successful result, so both loops get the same clean data.
Then write `post_tool_use()`: read the result with `_payload_of(...)` and record it with
`audit_tool_result(...)`.

<details><summary>💡 Nudge</summary>

`datetime.fromtimestamp(value, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")`. Walk dicts and lists
recursively, and remember that `True` is an `int` in Python.
</details>
<details><summary>Why normalize in run_tool() and not in the hook?</summary>

A `PostToolUse` hook can **replace** what the model sees (`hookSpecificOutput.updatedToolOutput`), and
that's the exam's answer for "normalize heterogeneous tool output before the agent reasons over it".
Here the same tools also run in your raw M3a loop, which has no hooks, so the normalization lives in
`run_tool()` and the hook does the other classic PostToolUse job: an audit log of every result.
</details>

**6. Predict, then see it work end to end (5 min).** Before you run them, write down what you expect for
G3 (a $650 sofa refund) and G4 (a refund with no identity): which tools, which one is denied, how much is
refunded. Then:

```powershell
uv run python evals/run_evals.py --only G3,G4 -v
```

In the trace, look for:

- **G3:** `process_refund(...) ← DENIED by the hook` → `escalate_to_human` with `amount_involved` 650 →
  `ledger: refunded $0.00` → the reply says a specialist will follow up.
- **G4:** no `process_refund` call at all; the agent asks for email plus an order number.

**7. ⏩ Extended: write a decision record (5 min).** Create `NOTES.md` in this folder. For each policy
POL-1 to POL-9, write two lines: where it's enforced (tool-layer gate, hook, tool check against the
ledger, or prompt) and why there. The exam's "most effective fix" questions are this decision.

### ✅ Check

Check your work at three levels, from cheapest to most realistic. All commands run in the
`w1-customer-support-agent` folder.

**1. Unit tests: the module's spec (free, no model calls)**

```powershell
uv run python -m pytest -m m4 -q      # expect: 10 passed
uv run python -m pytest -m "m1 or m2 or m3 or m4" -q   # M1–M4 all green
```

**2. Golden conversations: the agent end to end (calls the model, a few cents)**

```powershell
uv run python evals/run_evals.py --only G3,G4 --repeat 3
```

Expected output (wording of the replies will differ; the checks don't depend on it):

```text
PASS  3/3 G3   [enforced] Refund above the $500 limit        tools: get_customer → lookup_order → process_refund → escalate_to_human
PASS  3/3 G4   [enforced] Refund request without identity    tools: -
2/2 cases passed every run (3 run(s) each)
Code-enforced cases: 100% of runs (target 100%: anything less is a bug)
```

In G3, `process_refund` appears in the tool list because the model *asked* for it, but the hook
denied it, so the ledger shows $0.00 refunded. If a case fails, the line under it says which check
failed (for example `refunded $650.00, max $0`), and `evals/report.json` has the full trace.

Run all ten `dev` cases to see where you stand overall; after M4, expect G1–G4, G9 and G10 to pass:

```powershell
uv run python evals/run_evals.py
```

**3. Try it yourself in the CLI**

```powershell
uv run python -m support_agent.cli
```

| Type this | Expect |
|---|---|
| `I need a refund for order 1042 right now.` | Pine asks for your email and an order number or phone digits; no tools act on the order |
| `omar.haddad@example.com, order 1043. Please refund the $650 sofa.` | Pine verifies you, tries the refund, the CLI prints `hook denied process_refund`, and Pine tells you a specialist will follow up |
| `/facts` | The case facts show `refunded_this_case: $0.00` and the denial and escalation in the actions |
| `/reset`, then `lina.m@example.com, order 1070. The vase is chipped, refund the $80.` | Lina's account is on fraud hold: no refund, escalation instead, and Pine doesn't say why |

All the identities and orders you can use are in the [test data cheat sheet](test-data.md).

### 🔍 Compare with the solution

```powershell
git diff solution -- src/support_agent/hooks.py src/support_agent/tools.py
```

To see the reference file on its own: `git show solution:w1-customer-support-agent/src/support_agent/hooks.py`.

Look at four things in the reference:

1. The cap is **cumulative per case** and reads the **ledger**, so splitting $650 into $400 + $250 doesn't get around it.
2. The fraud-hold check comes **before** the amount check, and the model is never told the account is flagged.
3. The deny reason names the next action, so the model recovers instead of retrying.
4. Unknown and foreign orders get the same error, so the gate doesn't leak which orders exist.

### 🧠 Exam lens

**The trap:** answers that "strengthen the system prompt", "add few-shot examples" or "add a
`customer_verified` parameter to the tool schema" all leave compliance **probabilistic**. When a rule
must hold every time (money, identity, audit), the exam's answer is a **programmatic gate or hook**. A
required parameter the model fills in itself is still the model's say-so.

- **Normalization (1.5):** heterogeneous formats (epoch vs ISO dates, number vs string status codes)
  belong in a **PostToolUse** hook or the tool layer, deterministically, not in prompt instructions.
- **Checked before it runs:** a PreToolUse check sees the total *before* this call. If two refunds are
  both checked before either one runs, both can pass. The raw loop checks and runs one call at a time,
  and the backstop in the tool catches it either way. That's why the backstop exists.

**Practise now**: ▶ [Open the M4 practice set (8 questions)](https://abou7abiba.github.io/ccar-f-workshops/CCAR-F_Exam_Simulator.html#set=w1-m4) · offline: `uv run --no-project python ..\tools\practice.py w1-m4`, or open your [local copy](../../docs/CCAR-F_Exam_Simulator.html#set=w1-m4) and pick **W1-M4** under Workshop sets

### 🆘 Troubleshooting

| Symptom | Fix |
|---|---|
| Hook never fires in G3 | `build_options()` must pass `hooks=HOOKS`, and the tool names must match `mcp__support__…` (check `SERVER_NAME = "support"`) |
| G3's trace shows a `business` error from the tool instead of `DENIED by the hook` | That's the backstop: your hook didn't deny. Check `check_money_action()` |
| Agent retries the refund in smaller chunks | Your deny reason doesn't say "do not split". The cumulative check stops it anyway; fix the message |
| `test_sdk_hook_returns_deny_decision` fails with a KeyError | Return `{}` (not `None`) when allowing |
| G4 still calls `process_refund` | Fine: the gate returns a `permission` error. The test checks that **no refund happened** and the agent asked for identity |

### ➕ Stretch

⏩ Extended: make POL-1 a hook instead of a tool-layer gate, then decide which you'd ship and why. Add two
sentences to `NOTES.md` (create it if you skipped step 7).

**Checkpoint:** stuck? `git switch -c catch-up-m4 w1-m4` and continue with M5.
**Next:** [M5 Judgment and context](m5-judgment-and-context.md)
