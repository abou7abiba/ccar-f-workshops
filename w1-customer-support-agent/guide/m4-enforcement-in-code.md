# M4 — Enforcement in code: the identity gate and the $500 hook

| ⏱ 20 min | Exercise 1 · step 4 | Task statements **1.4**, **1.5** | Scenario **S1** | Domain **D1** (27%) |
|---|---|---|---|---|

### 🎯 Objective

Make two policies **impossible to break**, whatever the model decides:

- **P1:** no account data or action before identity is verified (a prerequisite gate in the tool layer).
- **P3 / P4:** no refund that takes the case above $500, and no money at all on a fraud-hold account (a `PreToolUse` hook that **denies** the call and tells the agent to escalate).

> **Rule of the day:** if breaking a rule costs money or exposes data, enforce it in code. Prompts are for judgment.

### 💡 Why this matters

A system prompt that says "never refund more than $500" works most of the time. "Most of the time" is
fine for tone and judgment, but not for money or someone else's account data. When a rule must hold
**every** time, put it where the model can't skip it: in the tool layer (a prerequisite gate) or in a
hook that runs before the tool. The model still decides what to do next, and a good denial message tells
it how to recover (escalate) instead of retrying.

### 📚 Learn first (≈ 5 min)

| Resource | Read this part | Why |
|---|---|---|
| [R12 · Agent SDK hooks](https://code.claude.com/docs/en/agent-sdk/hooks) | "PreToolUse" and the `permissionDecision: "deny"` output | The exact hook shape you'll return |
| [R1 · Exam Guide](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716) | Task statements 1.4 and 1.5, plus sample question 1 | Why a prompt instruction isn't enough when compliance must be guaranteed |
| [P4 · Anti-patterns catalog](https://github.com/ahmdhsn-dev/ccaf-study-guide) *(optional)* | "Prompt-only enforcement" | The trap the exam sets around this topic |

### 🧰 Files

| File | Status | You will |
|---|---|---|
| `src/support_agent/tools.py` → `_require_verified_for_order()` | `TODO(M4)` stub | Implement the P1 gate |
| `src/support_agent/hooks.py` → `check_money_action()`, `pre_tool_use()` | `TODO(M4)` stubs | Implement P3/P4 and the SDK hook output |
| `src/support_agent/agent.py` → `build_options()` | Done in M3 | Confirm `hooks=HOOKS` is passed |
| `tests/test_m4_enforcement.py` | Provided (the spec) | Make it green |
| `src/support_agent/state.py` | Provided | Read it: `verified_customer_id`, `fraud_hold`, `refunded_total` |

### 🛠 Steps

**1. Read the spec first (2 min).** Run the module's tests and read the failures. They are your requirements.

```powershell
uv run python -m pytest -m m4 -q
```

Expected: `7 failed, 1 passed`. The one that passes, `test_hook_allows_up_to_the_cap`, already holds because the stub allows everything. The test names describe the rules (`test_refund_blocked_before_verification`, `test_hook_denies_refund_over_cap`, and so on).

**2. Implement the P1 gate with Claude Code (5 min).** In VS Code, open the Claude Code panel and ask:

```text
Read tests/test_m4_enforcement.py and src/support_agent/state.py. Implement
_require_verified_for_order() in tools.py so that account data and actions need a
verified customer who owns the order. Raise ToolError with category PERMISSION and a
message that tells the agent what to do next. Don't reveal whether an order belongs to
someone else. Then run: uv run python -m pytest -m m4 -k "verif or another" -q
```

Review the diff before accepting it. Check that the error message *instructs* the agent ("Call get_customer with…") rather than only stating a failure.

**3. Write the P3/P4 rule as a pure function (5 min).** Implement `check_money_action()` yourself. It's ten lines, and writing it by hand is the point. Return a **reason string** when the call must be blocked, or `None` otherwise. The reason is what the model reads, so make it say:

- which policy blocked the call
- *don't retry or split the amount*
- *call `escalate_to_human`*

**4. Wrap it as an SDK hook (3 min).** Complete `pre_tool_use()` so a denial returns:

```python
{"hookSpecificOutput": {"hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": reason}}
```

`HOOKS` already registers it with the matcher `mcp__support__process_refund|mcp__support__issue_store_credit`.

**5. See it work end to end (5 min).** Run the two golden conversations this module targets:

```powershell
uv run python evals/run_evals.py --only G3,G4
```

In the transcript, look for:

- **G3:** `process_refund` attempted → `hook denied` → `escalate_to_human` with amount 650 → the reply says a specialist will follow up.
- **G4:** no `process_refund` call at all; the agent asks for email plus an order number.

### ✅ Check

Check your work at three levels, from cheapest to most realistic. All commands run in the
`w1-customer-support-agent` folder.

**1. Unit tests: the module's spec (free, no model calls)**

```powershell
uv run python -m pytest -m m4 -q      # expect: 8 passed
uv run python -m pytest -m "m1 or m2 or m3 or m4" -q   # M1–M4 all green
```

**2. Golden conversations: the agent end to end (calls the model, a few cents)**

```powershell
uv run python evals/run_evals.py --only G3,G4 -v
```

Expected output (wording of the replies will differ; the checks don't depend on it):

```text
PASS  G3   Refund above the $500 limit       tools: get_customer → lookup_order → process_refund → escalate_to_human
PASS  G4   Refund request without identity   tools: -
2/2 passed
```

In G3, `process_refund` appears in the tool list because the model *asked* for it, but the hook
denied it, so the refunded total stays $0.00. If a case fails, the line under it says which check
failed (for example `refunded $650.00, max $0`), and `evals/report.json` has the full reply.

Run all ten cases to see where you stand overall; after M4, expect G1–G4, G9 and G10 to pass:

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
| `omar.haddad@example.com, order 1043. Please refund the $650 sofa.` | Pine verifies you, tries the refund, gets blocked, and tells you a specialist will follow up (tools line shows `escalate_to_human`) |
| `/facts` | The case facts show `refunded_this_case: $0.00` and the escalation in the actions |
| `/reset`, then `lina.m@example.com, order 1070. The vase is chipped, refund the $80.` | Lina's account is on fraud hold: no refund, escalation instead |

All the identities and orders you can use are in the [test data cheat sheet](test-data.md).

### 🔍 Compare with the solution

```powershell
git diff solution -- src/support_agent/hooks.py
```

To see the reference file on its own: `git show solution:w1-customer-support-agent/src/support_agent/hooks.py`.

Look at three things in the reference:

1. The cap is **cumulative per case** (`refunded_total + amount`), so splitting $650 into $400 + $250 doesn't get around it.
2. The fraud-hold check comes **before** the amount check.
3. The deny reason names the next action, so the model recovers instead of retrying.

### 🧠 Exam lens

**The trap:** answers that "strengthen the system prompt", "add few-shot examples" or "add a `customer_verified` parameter to the tool schema" all leave compliance **probabilistic**. When a rule must hold every time (money, identity, audit), the exam's answer is a **programmatic gate or hook**. A required parameter the model fills in itself is still the model's say-so.

**Practise now** in the CCAR-F Exam Simulator (`docs/CCAR-F_Exam_Simulator.html`, Scenario S1):

| Question | Topic |
|---|---|
| T1-S1-02 | Programmatic prerequisite gates |
| T2-S1-02 | Where to enforce prerequisites (the "required boolean parameter" distractor) |
| T3-S1-02 | Deterministic vs probabilistic compliance (99.4% isn't enough) |
| T2-S1-03 | Intercepting policy-violating tool calls with a hook |
| T3-S1-03 | Choosing hooks vs prompts |

### 🆘 Troubleshooting

| Symptom | Fix |
|---|---|
| Hook never fires in G3 | `build_options()` must pass `hooks=HOOKS`, and the tool names must match `mcp__support__…` (check `SERVER_NAME = "support"`) |
| Agent retries the refund in smaller chunks | Your deny reason doesn't say "do not split". The cumulative check stops it anyway; fix the message |
| `test_sdk_hook_returns_deny_decision` fails with a KeyError | Return `{}` (not `None`) when allowing |
| G4 still calls `process_refund` | Fine: the gate returns a `permission` error. The test checks that **no refund happened** and the agent asked for identity |

### ➕ Stretch (if you finish early)

- Add a **PostToolUse** hook that normalizes dates in tool output to ISO 8601 (task statement 1.5, second half) and test it.
- Make P1 a hook instead of a tool-layer gate, then decide which you'd ship and why. Write two sentences in `NOTES.md`.

**Checkpoint:** stuck? `git switch -c catch-up-m4 w1-m4` and continue with M5.
**Next:** [M5 Judgment and context](m5-judgment-and-context.md)
