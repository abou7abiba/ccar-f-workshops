# Wrap-up — definition of done and exam-style practice

| ⏱ 10 min core · 20 min full | All Exercise 1 steps | Task statements from M1–M7 | Scenarios S1, S2, S4, S5 |
|---|---|---|---|

### ✅ Definition of done

```powershell
uv run --no-project python ..\tools\progress.py w1          # 7/7 modules complete
uv run python -m pytest -q                                  # all green
uv run python evals/run_evals.py --set all --repeat 3       # see the targets below
```

- [ ] All unit tests pass
- [ ] Golden evals over 3 runs: **code-enforced** cases (G3, G4, G11, G12, G16, G17) pass **every** run;
      **judgment** cases pass in **at least 80%** of runs; `policy violations 0`
- [ ] `get_return_label` was generated with your `/new-tool` skill
- [ ] A pull request received a structured review from Claude
- [ ] At least 80% on the W1 practice set, or 10/12 on the questions below

### 🎯 Practise in exam format

▶ [Open the W1 practice set (69 questions)](https://abou7abiba.github.io/ccar-f-workshops/CCAR-F_Exam_Simulator.html#set=w1-all):
every simulator question this workshop practises, in practice mode. Offline:
`uv run --no-project python ..\tools\practice.py w1-all`, or open your [local copy](../../docs/CCAR-F_Exam_Simulator.html#set=w1-all) and pick **W1 · All modules** under Workshop sets.

### 🧠 Self-check (12 questions, exam format)

Each question has one best answer and three plausible distractors, like the exam. Pick one before you
open the answer. Each is tagged with the module and task statement it tests; the last two ask *where a
rule belongs*.

**1. (M3 · 1.1)** Pine often replies "Let me check that order for you" and then stops, without an
answer. The same responses contain a `lookup_order` tool_use block. What's the right fix to the loop?

- A. Stop only when the text contains a closing phrase such as "anything else?"
- B. Continue while `stop_reason` is `tool_use` (run the tools, send the results back); stop on `end_turn`
- C. Cap the loop at five model calls and return whatever text exists then
- D. Remove text blocks from responses that also contain a tool_use block

<details><summary>Answer</summary>

**B.** `stop_reason` is the API's loop signal. A: wording is unreliable. C: an iteration cap is only a
safety net, not the stop condition. D: still infers completion from block types and throws away text.
</details>

**2. (M4 · 1.4, 1.5)** Finance requires that no refund above $500 ever happens without a human. Which
change guarantees it?

- A. "NEVER refund more than $500" in capitals at the top of the system prompt
- B. Few-shot examples of refunds above $500 being escalated
- C. A required `human_approved` boolean parameter on `process_refund`
- D. A PreToolUse hook that denies the call and tells the model to escalate, with a backstop in the tool

<details><summary>Answer</summary>

**D.** Code makes compliance certain. A and B make it likely, not certain. C is still the model's
say-so: it fills in the parameter itself.
</details>

**3. (M2 · 2.1)** The model keeps calling `process_refund` to compensate late deliveries. What's the
first fix?

- A. A keyword router that picks the tool before the model sees the message
- B. Rewrite both descriptions: what each is for, when not to use it, and the other tool as the alternative
- C. Merge both tools into one `compensate` tool with a `method` parameter
- D. Add "use store credit for late deliveries" to the system prompt

<details><summary>Answer</summary>

**B.** Descriptions are how the model chooses tools. A is brittle and bypasses the model. C moves the
same decision into a parameter. D can conflict with the descriptions instead of fixing them.
</details>

**4. (M2 · 2.2)** `get_customer` finds no customer with the email the caller gave. What should it return?

- A. A `validation` error, so the agent asks again
- B. A `transient` error, so the agent retries
- C. A normal result with `matches: 0`: a valid empty answer
- D. A `permission` error, so nothing is revealed

<details><summary>Answer</summary>

**C.** "No such customer" is an answer, not a failure. A and D make the agent treat a fact as an error;
B makes it retry something that will never change.
</details>

**5. (M2 · 2.2)** The agent retries refunds that policy forbids, and gives up at once on short gateway
timeouts. What gives it what it needs?

- A. A prompt rule: "retry failed tools exactly twice, then escalate"
- B. Errors with `errorCategory`, `isRetryable` and a message that says what to do next
- C. The full stack trace in each error, for maximum detail
- D. Retry timeouts inside the tool, and return "Operation failed" if they still fail

<details><summary>Answer</summary>

**B.** The category and retry flag let the agent tell a policy block from an outage. A applies one
strategy to different failures. C is noise. D still hides the category from the agent.
</details>

**6. (M5 · 5.2)** A customer asks Pine to match a competitor's lower price. Policy covers only our own
price drops. What should Pine do?

- A. Refuse: the policy doesn't allow it
- B. Approve the difference to keep the customer happy
- C. Escalate: it's a policy gap, not a clear "no"
- D. Ask for proof of the price, then refund the difference

<details><summary>Answer</summary>

**C.** Where policy is silent, a human decides. A treats silence as "no"; B and D invent an exception.
</details>

**7. (M5 · 5.1)** In a 30-turn conversation, Pine starts misquoting the amount already refunded. What's
the targeted fix?

- A. A model with a larger context window
- B. A case-facts block (verified customer, money moved, actions) at the start of each new turn
- C. Summarize older turns more aggressively to free space
- D. Ask the customer to restate the amounts every few turns

<details><summary>Answer</summary>

**B.** Exact facts, restated where the model attends best. A doesn't fix attention; C blurs exact
numbers further; D pushes the system's problem onto the customer.
</details>

**8. (M1 · 3.3)** Testing conventions should apply only when Claude Code edits test files spread across
the repo. Where do they go?

- A. The root `CLAUDE.md`
- B. Your personal `~/.claude/CLAUDE.md`
- C. A rule in `.claude/rules/` with `paths: ["tests/**/*.py"]`
- D. A skill the developer runs by hand

<details><summary>Answer</summary>

**C.** A path rule loads only for matching files. A loads everywhere; B reaches only you; D depends on
someone remembering to run it.
</details>

**9. (M6 · 3.2)** A project skill reads many files and prints long test output, filling the main
session. Which frontmatter field helps most?

- A. `allowed-tools`
- B. `argument-hint`
- C. `context: fork`
- D. Moving the steps into `CLAUDE.md` instead

<details><summary>Answer</summary>

**C.** The skill runs in its own context and returns only its result. A controls tools, B the usage
hint; D would load the whole procedure into every session.
</details>

**10. (M7 · 3.6, 4.6)** You want CI review findings that a script can post. What's the right setup?

- A. `claude` without `-p`, with the diff pasted into the session
- B. `claude -p` with `--output-format json` and `--json-schema`, explicit criteria, and a fresh instance with read-only tools
- C. Ask the session that wrote the code to review its own diff
- D. `claude -p` with plain text output, parsed with regular expressions

<details><summary>Answer</summary>

**B.** Non-interactive, schema-conformant, independent and read-only. A waits for input; C reviews
its own reasoning; D is brittle parsing of prose.
</details>

**11. (Where does the rule belong?)** "A missed promo code is refunded once per order, never twice."

- A. Pine's system prompt
- B. `process_refund`'s description
- C. A check in `process_refund` against the backend ledger
- D. The project `CLAUDE.md`

<details><summary>Answer</summary>

**C.** It moves money, so it's enforced in code where the money moves. A and B tell the model, but
can't stop a repeat. D guides the developer, not the agent.
</details>

**12. (Where does the rule belong?)** "When Claude Code edits the tool files, every description follows
the house template."

- A. Pine's system prompt
- B. A rule in `.claude/rules/tools.md` scoped to `src/support_agent/tools*.py` (and the `/new-tool` skill for new tools)
- C. A PreToolUse hook in `hooks.py`
- D. Your personal `~/.claude/CLAUDE.md`

<details><summary>Answer</summary>

**B.** It guides the *developer's* assistant, only for those files, and the team gets it from git. A is
for Pine, not Claude Code; C controls Pine's tool calls; D doesn't reach teammates.
</details>

### ⏭ Where next

- Fill the gaps: the [Preparation Resources](../../docs/preparation-resources.md) map every resource to the domains and task statements.
- More practice: the full tests in the [CCAR-F Exam Simulator](https://abou7abiba.github.io/ccar-f-workshops/CCAR-F_Exam_Simulator.html).
- Workshop 2 (multi-agent research, Scenario S3) and Workshop 3 (structured data extraction, Scenario S6) cover the task statements this one doesn't.
