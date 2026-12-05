# Wrap-up — definition of done and self-check

| ⏱ 10 min | All Exercise 1 steps | Task statements from M1–M7 | Scenarios S1, S2, S4, S5 |
|---|---|---|---|

### ✅ Definition of done

```powershell
uv run --no-project python ..\tools\progress.py w1      # 7/7 modules complete
uv run python -m pytest -q                              # all green
uv run python evals/run_evals.py                        # at least 6/10
```

- [ ] All unit tests pass
- [ ] At least 6 of the 10 golden conversations pass
- [ ] `get_return_label` was generated with your `/new-tool` skill
- [ ] A pull request received a structured review from Claude, and `@claude` answered a comment
- [ ] At least 7/10 on the self-check below

### 🧠 Self-check (10 questions)

Answer each before opening its answer. Each question is tagged with the module and task statement it
tests.

**1. (M3 · 1.1)** Your loop stops when the assistant's text contains "Is there anything else?". What's wrong, and what should it check instead?

<details><summary>Answer</summary>Reply wording isn't a reliable stop signal. Continue while <code>stop_reason</code> is <code>tool_use</code>; stop on <code>end_turn</code>. An iteration cap is only a safety net.</details>

**2. (M4 · 1.4, 1.5)** Finance requires that no refund above $500 ever happens without a human. A teammate proposes adding "NEVER refund more than $500" in capitals to the system prompt. Better option?

<details><summary>Answer</summary>A PreToolUse hook (or a check in the tool) that denies the call and tells the model to escalate. A prompt makes compliance likely; code makes it certain.</details>

**3. (M2 · 2.1)** The model keeps calling <code>process_refund</code> for late-delivery compensation. What's the first fix?

<details><summary>Answer</summary>Rewrite both tool descriptions: say what each is for, when not to use it, and name the other tool as the alternative. That's more effective than adding prompt rules or merging the tools.</details>

**4. (M2 · 2.2)** <code>get_customer</code> finds no match for an email. Should the tool return an error?

<details><summary>Answer</summary>No. "No such customer" is a valid empty result. Errors are for failures such as timeouts (transient, retryable) or bad input (validation).</details>

**5. (M2 · 2.2)** Which fields let the model decide what to do after a tool failure?

<details><summary>Answer</summary>An error category (transient, validation, business, permission), whether it's retryable, and a human-readable message that says what to do next. "Operation failed" gives it nothing to act on.</details>

**6. (M5 · 5.2)** A customer asks to match a competitor's lower price; policy only covers our own price drops. Refuse, approve, or escalate?

<details><summary>Answer</summary>Escalate: it's a policy gap, not a clear "no". Don't invent an exception, and don't refuse something policy doesn't address.</details>

**7. (M5 · 5.1)** In a 30-turn conversation the agent starts misquoting the refund amount. What's the targeted fix?

<details><summary>Answer</summary>A case-facts block with the verified amounts and actions, included in every request, plus trimmed tool outputs. Not a bigger context window or a summary written by the model.</details>

**8. (M1 · 3.3)** Testing conventions should apply only when Claude edits test files spread across the repo. Where do they go?

<details><summary>Answer</summary>A rule in <code>.claude/rules/</code> with a <code>paths:</code> glob such as <code>tests/**/*.py</code>, so it loads only for matching files.</details>

**9. (M6 · 3.2)** A skill reads many files and prints long test output, filling the main session. Which frontmatter field helps?

<details><summary>Answer</summary><code>context: fork</code>: the skill runs in its own sub-context and returns only its result.</details>

**10. (M7 · 3.6, 4.6)** In CI, how do you get review findings a script can post, and who should do the reviewing?

<details><summary>Answer</summary><code>claude -p</code> with <code>--output-format json</code> and <code>--json-schema</code>, and explicit criteria in the prompt. Use a fresh instance that didn't write the code, with read-only tools.</details>

### ⏭ Where next

- More practice: the CCAR-F Exam Simulator (`docs/CCAR-F_Exam_Simulator.html`), Scenarios S1, S2, S4 and S5.
- Fill the gaps: the [Preparation Resources](../../docs/preparation-resources.md) map every resource to the domains and task statements.
- Workshop 2 (multi-agent research, Scenario S3) and Workshop 3 (structured data extraction, Scenario S6) cover the task statements this one doesn't.
