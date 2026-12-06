# M5 — Judgment and context: escalation, multi-issue requests, case facts

| ⏱ 37 min core · 62 min full (📚 20 min reading) | Exercise 1 · step **5** | Task statements **1.4**, **1.6**, **4.1**, **4.2**, **5.1**, **5.2** | Scenario **S1** | Domains **D4** (20%), **D5** (15%) |
|---|---|---|---|---|

### 🎯 Objective

Teach Pine the decisions that **can't** be rules in code:

- when to escalate and, just as important, when **not** to (explicit criteria + a few targeted examples)
- how to handle one message that raises several issues (split, handle each, answer once)
- keeping the key facts of the case in front of the model on every turn (a case-facts block)

…and check that it **generalizes**: on cases your examples never showed it.

### 💡 Why this matters

M4 made the money rules certain. Everything else is judgment, and judgment is shaped by the prompt.
"Escalate when appropriate" makes escalation random; categorical criteria ("the customer asks for a
human", "the request isn't covered by policy, e.g. a competitor's price") make it consistent, and two to
four short examples of the *ambiguous* cases calibrate it further. Saying when **not** to escalate cuts
the unnecessary handoffs that hurt first-contact resolution. Long conversations also lose details;
restating verified facts each turn keeps amounts and identities exact.

Examples teach a *pattern*. If they copy the test cases, a green eval only proves the model remembers
the examples. That's why your examples must be different from the golden cases, and why 8 `holdout`
cases wait until the end of this module.

### 📚 Learn first (20 min)

Read these before the steps. Articles and docs are timed at 200 words a minute; a refresher is a quick skim of something an earlier module read.

| Resource | Read this part | Why | | Min |
|---|---|---|---|---|
| [R1 · Exam Guide](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716) | Task statements 1.6, 4.1, 4.2, 5.1, 5.2 and sample question 3 | Escalation, examples and context, in the exam's own words | First read | 6 |
| [R13 · Claude API docs](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) | Prompting best practices: Be clear and direct; Use examples effectively; Structure prompts with XML tags; Long context prompting | Criteria, few-shot and where facts go | First read | 3 |
| [R10 · Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | The anatomy of effective context; Context engineering for long-horizon tasks | The case-facts block | First read | 9 |
| [R7 · Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) | Workflows: prompt chaining; routing; parallelization | Splitting a message with several issues (1.6) | First read | 2 |

**Courses, if you haven't done them** (+70 min at the Academy's times; not part of the module time):

- [R2 · Building with the Claude API](https://anthropic.skilljar.com/claude-with-the-anthropic-api): “Being clear and direct”, “Being specific”, “Structure with XML tags”, “Providing examples”. Prompting with criteria and examples. 33 min
- [R19 · Introduction to evals](https://academy.claude.com/courses/introduction-to-evals): “Build a minimum viable eval”, “Iterate the prompt before you upgrade the model”. How to use the golden evals while you iterate. 30 min
- [R20 · Claude Platform 101](https://academy.claude.com/courses/claude-platform-101): “Context management”. Keeping the right facts in view. 7 min

### 🧰 Files

| File | Status | You will |
|---|---|---|
| `src/support_agent/prompts.py` → `SYSTEM_PROMPT_TEMPLATE` | Policies (generated from `data/policies.md`) and tool errors provided; `TODO(M5)` in `<workflow>`, `<escalation_criteria>`, `<case_facts_note>` and `<examples>` | Write them |
| `src/support_agent/prompts.py` → `build_case_facts()` | `TODO(M5)` (returns `""` so the loops keep working) | Build the facts block |
| `evals/golden.yaml` | Provided | `dev` G5–G8 are this module's targets; `holdout` G11–G18 is the final check |
| `tests/test_m5_prompts.py` | Provided (the spec) | Make it green |

### 🛠 Steps

**1. Predict, then see the problem (4 min).** For G5–G8, write down what a good agent does (which tools,
escalate or not). Then run them on your M4 agent, twice each:

```powershell
uv run python evals/run_evals.py --only G5,G6,G7,G8 --repeat 2 -v
```

Note what goes wrong: issues skipped in G5, a refusal instead of an escalation in G6, a delayed
handoff in G7, a guess in G8. `FLAKY 1/2` means the model's behaviour varies: that's what clear
criteria fix. Unit tests: `uv run python -m pytest -m m5 -q` → 9 failed (0 passed).

**2. Write the escalation criteria (5 min).** Replace the `TODO(M5)` in `<escalation_criteria>`.
Use **the same triggers** as `escalate_to_human`'s description (a test checks that they agree: the
model reads both, and a conflict between them is a trap of its own): a request for a human (escalate
at once, without verifying first), the limit and fraud hold (write the limit as `{CAP}`; it's filled
in from `policy.REFUND_CAP_USD`), a request not covered by policy, a transient error that persists after
one retry. Then the **do-not** list: long or upset conversations, and cases where a policy clearly says
no (explain it and offer what's possible). Finish with what to do on `multiple matches`.

**3. Add 2–4 examples (5 min).** Only for the ambiguous cases, each with the customer message, the
reasoning, and the action, inside `<example></example>`.

<details><summary>💡 Nudge</summary>

Which cases can the criteria alone decide? Leave those out. Examples are for the borderline: where a
reasonable agent could go either way.
</details>
<details><summary>🧩 Shape</summary>

One example each for: a refund that's allowed by policy but **over the limit** (escalate with the
amount, don't split); a **policy gap** that isn't the competitor case (escalate rather than refuse or
invent an exception); a request **outside a window where another rule might apply** (ask before
refusing). Use your own products, amounts and order numbers: `test_examples_dont_copy_the_golden_cases`
fails if an example reuses a golden case's order number or dollar amount.
</details>
<details><summary>✅ Answer</summary>

`git diff solution -- src/support_agent/prompts.py`: a $780 bed frame (limit), an expired newsletter
promo code (policy gap) and a lamp delivered 35 days ago that now flickers (damaged has 60 days, so ask).
</details>

**4. Handle several issues at once (2 min).** In `<workflow>`, add the step: list the issues, handle
**each** one (facts, action or decision, outcome), then reply once with a short line per issue.

**5. Build the case facts (4 min).** Implement `build_case_facts()`: a `<case_facts>` block with the
verified customer (or `NOT VERIFIED`), the refunded total against the limit (`REFUND_CAP_USD`), any store
credit, and the actions taken. Both loops already add it to the **start of every new message**. In
`<case_facts_note>`, tell the model that only the latest block is current: earlier ones stay in the
history and are out of date.

<details><summary>✅ Answer: the expected output</summary>

```text
<case_facts>
- customer: C001 Omar Haddad (verified, tier standard)
- verified_customer_id: C001
- refunded_this_case: $120.00 of $500 limit
- actions_taken: refund RF-00001 $120.00 on 1042 (return)
</case_facts>
```
</details>

**6. Iterate on `dev` (3 min).** Rerun G5–G8 with `--repeat 3`. Fix failures by sharpening the criteria
or an example, **not** by adding special-case code.

**7. Run the holdout once (3 min).** When `dev` is green, check that the prompt generalizes:

```powershell
uv run python evals/run_evals.py --set holdout --repeat 3
```

These eight cases (fraud hold, a split refund over two turns, an own-site price drop, a cancelled order,
a not-late-enough delivery, someone else's order, a claimed "manager", a multi-turn return) aren't in
your examples. If one fails, go back to the criteria or examples, but don't write an example that copies
the failing case: then the holdout stops measuring anything.

### ✅ Check

**1. Unit tests**

```powershell
uv run python -m pytest -m m5 -q        # expect: 9 passed
```

**2. Golden conversations** (calls the model): the whole set, three runs, which is your definition of done.

```powershell
uv run python evals/run_evals.py --set all --repeat 3
```

Expected: **code-enforced** cases (G3, G4, G11, G12, G16, G17) at 100% of runs, **judgment** cases at
80% or more, and `policy violations 0`. G5 should show `process_refund` twice (the duplicate charge
and the promo) and `issue_store_credit` once (the late delivery). The last lines also print the
README's business targets as proxies: first-contact resolution and escalation rate.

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
upset; refusing a policy gap instead of escalating it; guessing between two matching customers;
measuring a prompt on the same cases its examples were written from.

**Where the facts go (5.1).** Models use information at the start and end of a long context better
than information in the middle ("lost in the middle"). The case facts go at the **start of the newest
turn**: the most recent position, not buried mid-history. Older blocks stay in the history, so the
prompt says that only the latest one counts (the raw loop also strips the old ones before each call).

**Practise now**: ▶ [Open the M5 practice set (8 questions)](https://abou7abiba.github.io/ccar-f-workshops/CCAR-F_Exam_Simulator.html#set=w1-m5) · offline: `uv run --no-project python ..\tools\practice.py w1-m5`, or open your [local copy](../../docs/CCAR-F_Exam_Simulator.html#set=w1-m5) and pick **W1-M5** under Workshop sets

### 🆘 Troubleshooting

| Symptom | Fix |
|---|---|
| G5 handles one issue and stops | Make the workflow step explicit: list the issues first, then handle each |
| G10 now escalates | Your "do not escalate" list needs the case where a policy clearly says no |
| `test_prompt_and_tool_description_agree` fails | A trigger is in one but not the other: compare your criteria with `escalate_to_human`'s description |
| `test_examples_dont_copy_the_golden_cases` fails | Change the order number or amount it names in your example |
| `test_two_to_four_targeted_examples` fails | Count your `<example>` tags: 2 to 4 |
| Results change between runs | Normal for judgment: use `--repeat 3` and fix what fails repeatedly, not once |

### ➕ Stretch

⏩ Extended: add your own golden case to `evals/golden.yaml` (see the end of [test-data.md](test-data.md)),
for example Youssef's $820 dining table that arrived damaged (over the limit), and make it pass. Then try
the [failure lab](failure-lab.md).

**Checkpoint:** stuck? `git switch -c catch-up-m5 w1-m5`.
**Next:** [Failure lab](failure-lab.md) *(optional)* or [M6 A productivity skill](m6-productivity-skill.md)
