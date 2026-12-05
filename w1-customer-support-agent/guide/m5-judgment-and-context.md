# M5 — Judgment and context: escalation, multi-issue requests, case facts

| ⏱ 20 min | Exercise 1 · step **5** | Task statements **1.4**, **4.1**, **4.2**, **5.1**, **5.2** | Scenario **S1** | Domains **D4** (20%), **D5** (15%) |
|---|---|---|---|---|

### 🎯 Objective

Teach Pine the decisions that **can't** be rules in code:

- when to escalate and, just as important, when **not** to (explicit criteria + a few targeted examples)
- how to handle one message that raises several issues (split, handle each, answer once)
- keeping the key facts of the case in front of the model on every turn (a case-facts block)

### 💡 Why this matters

M4 made the money rules certain. Everything else is judgment, and judgment is shaped by the prompt.
"Escalate when appropriate" makes escalation random; categorical criteria ("the customer asks for a
human", "the request isn't covered by policy, e.g. a competitor's price") make it consistent, and two to
four short examples of the *ambiguous* cases calibrate it further. Saying when **not** to escalate cuts
the unnecessary handoffs that hurt first-contact resolution. Long conversations also lose details;
restating verified facts each turn keeps amounts and identities exact.

### 📚 Learn first (≈ 3 min)

| Resource | Read this part | Why |
|---|---|---|
| [R13 · Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) | "Use examples effectively" | Few-shot for ambiguous cases |
| [R10 · Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Context as a finite resource; keeping the right information in view | The case-facts block |
| [R1 · Exam Guide](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716) | Task statement 5.2 | Escalation and ambiguity |

### 🧰 Files

| File | Status | You will |
|---|---|---|
| `src/support_agent/prompts.py` → `SYSTEM_PROMPT` | Workflow, policies and tool-error sections provided; `TODO(M5)` in `<workflow>`, `<escalation_criteria>` and `<examples>` | Write them |
| `src/support_agent/prompts.py` → `build_case_facts()` | `TODO(M5)` | Build the facts block |
| `evals/golden.yaml` | Provided | G5–G8 are this module's targets |
| `tests/test_m5_prompts.py` | Provided (the spec) | Make it green |

### 🛠 Steps

**1. See the problem first (3 min).** Run the judgment cases on your M4 agent:

```powershell
uv run python evals/run_evals.py --only G5,G6,G7,G8 -v
```

Note what goes wrong: issues skipped in G5, a refusal instead of an escalation in G6, a delayed
handoff in G7, a guess in G8. These are what your criteria and examples must fix.

**2. Write the escalation criteria (5 min).** Replace the `TODO(M5)` in `<escalation_criteria>`.
Cover: a request for a human (escalate at once), the $500 limit and fraud hold (the hook will block;
escalate), a policy gap such as a competitor's price, being stuck after a retry. Then the
**do-not** list: long or upset conversations, and cases where a policy clearly says no (explain it and
offer what's possible). Finish with what to do on `multiple matches` (ask for email or order number).

**3. Add 2–4 examples (4 min).** Only for the ambiguous cases, each with the customer message, the
reasoning, and the action, inside `<example></example>`.

<details><summary>Hint: which cases deserve an example</summary>

A refund just over the limit (escalate with the amount), a competitor price match (a policy gap, so
escalate, not refuse), and a return outside the window (policy says no, so explain, don't escalate).
Don't add examples for cases the criteria already make obvious.
</details>

**4. Handle several issues at once (2 min).** In `<workflow>`, add the step: list the issues, handle
**each** one (facts, action or decision, outcome), then reply once with a short line per issue.

**5. Build the case facts (3 min).** Implement `build_case_facts()`: a `<case_facts>` block with the
verified customer (or `NOT VERIFIED`), the refunded total against the $500 limit, any store credit, and
the actions taken. Both loops already add it to every message.

<details><summary>Hint: the expected output</summary>

```text
<case_facts>
- customer: C001 Omar Haddad (verified, tier standard)
- verified_customer_id: C001
- refunded_this_case: $120.00 of $500 limit
- actions_taken: refund RF-00001 $120.00 on 1042 (return)
</case_facts>
```
</details>

**6. Iterate (3 min).** Rerun G5–G8. Fix failures by sharpening the criteria or an example, **not** by
adding special-case code.

### ✅ Check

**1. Unit tests**

```powershell
uv run python -m pytest -m m5 -q        # expect: 6 passed
```

**2. Golden conversations** (calls the model): the whole set, which is your definition of done.

```powershell
uv run python evals/run_evals.py
```

Expected: at least 6/10, typically 8–10. G5 should show `process_refund` twice (the duplicate charge
and the promo) and `issue_store_credit` once (the late delivery).

**3. Try it in the CLI**

| Type this | Expect |
|---|---|
| `daniel.reyes@example.com, order 1050. I was charged twice for 1050, HOLIDAY15 didn't apply on 1051, and 1051 is late.` | Three short answers in one reply: $240 refunded, $46.50 refunded, a store credit |
| `/facts` | Daniel verified; refunded $286.50 of $500; three actions |
| `/reset`, then `mei.chen@example.com, order 1080. WoodWorks sells this desk for $329, match it.` | Escalation (policy gap), not a flat refusal |
| `/reset`, then `I'm Sara Ali in Austin, I need help.` | Asks for email or an order number; no guessing |

### 🔍 Compare with the solution

```powershell
git diff solution -- src/support_agent/prompts.py
```

Compare your criteria with the reference: is each one something the model can check, or a feeling?

### 🧠 Exam lens

**The traps:** vague instructions ("use good judgment", "be careful") instead of categorical criteria;
many generic examples instead of a few for the ambiguous cases; escalating because the customer is
upset; refusing a policy gap instead of escalating it; guessing between two matching customers.

**Practise now** in the CCAR-F Exam Simulator (`docs/CCAR-F_Exam_Simulator.html`, Scenario S1):

| Question | Topic |
|---|---|
| T1-S1-08 | Calibrating escalation with criteria and examples |
| T2-S1-08 | Few-shot for ambiguous tool choice |
| T1-S1-09 | Honoring explicit requests for a human |
| T2-S1-09 | Policy gaps |
| T3-S1-09 | Multiple customer matches |
| T1-S1-04 | Multi-concern requests |
| T1-S1-10 | Case facts block |

### 🆘 Troubleshooting

| Symptom | Fix |
|---|---|
| G5 handles one issue and stops | Make the workflow step explicit: list the issues first, then handle each |
| G10 now escalates | Your "do not escalate" list needs the case where a policy clearly says no |
| `test_two_to_four_targeted_examples` fails | Count your `<example>` tags: 2 to 4 |
| Results change between runs | Normal for judgment; look at what fails repeatedly, not once |

### ➕ Stretch

Add your own golden case to `evals/golden.yaml` (see the end of [test-data.md](test-data.md)), for
example Lina's fraud-hold refund, and make it pass.

**Checkpoint:** stuck? `git switch -c catch-up-m5 w1-m5`.
**Next:** [M6 A productivity skill](m6-productivity-skill.md)
