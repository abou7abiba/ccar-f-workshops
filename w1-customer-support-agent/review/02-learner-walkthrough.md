# How easy is it to follow and apply? A learner's walkthrough

I went through the workshop as the intended learner would: README → M0 → M7 → wrap-up. I ran every
command that doesn't need a model, at the starter (`main`), at each checkpoint tag and on `solution`, and
compared what I saw with what each guide says I should see. Model-backed steps (golden evals, CLI chats) I
read and traced through the code, because I had no API key in this environment.

**Overall: 3.5 / 5 for followability.** An experienced developer can get through every module without outside help.
The commands are copy-pasteable, the TODOs say exactly where to work, and the reference is one
`git diff solution -- <file>` away. What costs time is **trust**: practice links that lead nowhere, counts that
don't match, tests that are green before you start, and a final module whose CI goes red for an unrelated reason.

---

## Verified numbers vs what the guides say

All counts from `uv run python -m pytest -m <marker> -q` on Linux, Python 3.12, `uv.lock` as committed.

| Module | Guide says at start | Actual at start (`main`) | Guide says when done | Actual at tag | Verdict |
|---|---|---|---|---|---|
| provided | 17 passed | 17 passed | — | 17 | ✅ |
| M1 | 3 failed, 1 passed | 3 failed, 1 passed | 4 passed | 4 | ✅ |
| M2 | not stated | 12 failed, **3 passed** | 15 passed | 15 | ⚠️ 3 green before any work (2 by accident, [P0-3](01-action-plan.md#p0-3-make-the-spec-trustworthy-no-false-greens)) |
| M3 | not stated | 6 failed | 6 passed | 6 | ✅ |
| M4 | 7 failed, 1 passed | 7/1 on `main`, but **6 failed, 2 passed** after your own M3 | 8 passed | 8 | ⚠️ [P1-6](01-action-plan.md#p1-6-align-the-guides-with-what-learners-actually-see) |
| M5 | not stated | 4 failed, **2 passed** | 6 passed | 6 | ⚠️ both pass from the TODO text → [P0-3](01-action-plan.md#p0-3-make-the-spec-trustworthy-no-false-greens) |
| M6 | not stated | 4 failed, 1 passed | 9 passed (5 + 4) | 9 | ⚠️ "4" depends on what your skill generates → [P1-6](01-action-plan.md#p1-6-align-the-guides-with-what-learners-actually-see) |
| M7 | not stated | 3 failed, 1 passed | 4 passed | 4 | ✅ |
| Whole suite on `solution` | all green | **69 passed** | | | ✅ |
| Checkpoints `w1-m1…m6` | each tag: modules ≤ N pass, later fail | exactly so at every tag | | | ✅ `retag.py --check` logic holds |

---

## Friction log, module by module

Severity: 🔴 blocks or misleads · 🟠 costs real time · 🟡 small papercut.

### Setup (README, `doctor.py`)
- ✅ The endpoint table and `.env.example` comments are excellent, as are `--ping` / `--ping-sdk` and masked secrets.
- 🟠 "Fork it, or clone it": only a fork (or a repo you create and push) works for M7. Decide here, not in M7 ([P0-4](01-action-plan.md#p0-4-fix-the-m7-github-flow)).
- 🟡 `doctor.py --ping --ping-sdk` is the first step of M0, before most people have a key. Say "skip `--ping*` until you have a key; unit tests don't need one". → [P1-6](01-action-plan.md#p1-6-align-the-guides-with-what-learners-actually-see)

### M0 Orientation
- ✅ The "code or judgment?" exercise over `policies.md` and `golden.yaml` is the best 5 minutes in the workshop. It sets up the exam's core question.
- 🟠 Step 5 ("talk to the starter"): with the loop missing, the reply is often an empty `Pine:` line. That looks like a crash. → [P1-6](01-action-plan.md#p1-6-align-the-guides-with-what-learners-actually-see)
- 🟡 The "Guide vs current docs" bullets appear here without context. They make sense next to M3 (`tool_choice`) and M6 (`allowed-tools`), where they're used. → [P2-9](01-action-plan.md#p2-9-put-each-guide-vs-current-docs-delta-where-it-applies)

### M1 Claude Code setup
- ✅ Clear, short, verifiable with `/memory`. The tests check structure, not prose.
- 🟠 The plan-mode step teaches 3.4, but the Explore subagent (also 3.4, and marked primary) is never used. → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice)
- 🟡 The hierarchy wording ("up to the repository root") is narrower than what the exam asks ([P2-7](01-action-plan.md#p2-7-make-m1s-hierarchy-statement-exam-exact)).

### M2 Tools and errors
- ✅ Writing the confusable pair *by hand* is the right call. The error-category table is a great reference.
- 🔴 `test_unknown_order_is_a_validation_error` and `test_refund_above_balance_is_a_validation_error` pass on the stub. A learner who implements nothing sees them green, and one with a handler bug can see them stay green. → [P0-3](01-action-plan.md#p0-3-make-the-spec-trustworthy-no-false-greens)
- 🟠 30 minutes for four descriptions, four handlers with about 12 branches, and the timeout mapping is tight. I'd plan 45–60. → [P2-2](01-action-plan.md#p2-2-recalibrate-the-time-boxes-after-a-pilot)
- 🟠 The TODOs don't ask for "already refunded/credited for this reason" checks, so the learner (like the reference) builds repeatable payouts ([P0-2](01-action-plan.md#p0-2-close-the-money-leaks-in-the-reference-solution)).

### M3 The agentic loop
- ✅ `FakeClient` is a great teaching device: free, deterministic, and it shows exactly what the loop sends.
- ✅ The option table for `build_options()` gives a reason per option. That's model guidance.
- 🟠 Claims 2.3, but `tool_choice` never appears. This is the natural place for it ([P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice)).
- 🟡 The `refusal` and `pause_turn` stop reasons fall into "anything else → raise". One line on why (or a graceful reply for `refusal`) would help. → [P3](01-action-plan.md#p3-polish-and-maintainability)

### M4 Enforcement in code
- ✅ The strongest module. "Rule of the day", the deny reason that redirects, three levels of checks, and an exam lens that names the exact distractor ("required boolean parameter").
- 🟠 Expected start counts don't match a learner's own M3 (6/2, not 7/1). → [P1-6](01-action-plan.md#p1-6-align-the-guides-with-what-learners-actually-see)
- 🟠 "Look for `hook denied` in the transcript" can't be done with the runner's output. → [P1-6](01-action-plan.md#p1-6-align-the-guides-with-what-learners-actually-see), [P1-2](01-action-plan.md#p1-2-make-the-golden-evals-measure-generalization)
- 🟡 PostToolUse (the other half of 1.5) is only a stretch. → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice)

### M5 Judgment and context
- ✅ Teaches *when not to escalate*, which most material skips.
- 🟠 "Iterate: rerun G5–G8" with single-sample runs and "results change between runs" in troubleshooting: the learner can't tell signal from noise without `--repeat` ([P1-2](01-action-plan.md#p1-2-make-the-golden-evals-measure-generalization)).
- 🟠 The suggested examples (and the reference's) mirror G3/G6/G10, so a green G10 says little. → [P1-2](01-action-plan.md#p1-2-make-the-golden-evals-measure-generalization)
- 🟡 Two of the six tests pass before you start. → [P0-3](01-action-plan.md#p0-3-make-the-spec-trustworthy-no-false-greens)

### M6 Productivity skill
- ✅ "Write the recipe once, then use it to build tool #6" is a satisfying loop, and it shows `context: fork` in action.
- 🟠 The "9 passed" expectation depends on the generated tests. → [P1-6](01-action-plan.md#p1-6-align-the-guides-with-what-learners-actually-see)
- 🟡 Missing the exam's `.claude/commands/` answer (see the docs delta in `preparation-resources.md` §2). → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice), [P2-9](01-action-plan.md#p2-9-put-each-guide-vs-current-docs-delta-where-it-applies)

### M7 CI/CD
- ✅ Explicit criteria plus an enum schema plus "what NOT to report" is exactly the 4.1/3.6 lesson. `post_review.py` refusing to post an empty "approve" is a nice touch.
- 🔴 Step order makes the unit-test check fail on the M7a PR (the mention workflow is added only in M7b). → [P0-4](01-action-plan.md#p0-4-fix-the-m7-github-flow)
- 🟠 Forks have Actions disabled by default; cloners have no GitHub repo. Neither is covered. → [P0-4](01-action-plan.md#p0-4-fix-the-m7-github-flow)
- 🟠 Step 3 is Bash-only in a Windows-first repo. → [P1-6](01-action-plan.md#p1-6-align-the-guides-with-what-learners-actually-see)
- 🟡 Each push adds another review comment. → [P1-7](01-action-plan.md#p1-7-harden-the-ci-review)

### Wrap-up
- ✅ Good coverage of M1–M7 in 10 questions.
- 🟠 Open questions with fold-out answers are easier than the exam's MCQs with plausible distractors ([P2-3](01-action-plan.md#p2-3-turn-the-wrap-up-into-exam-format-practice)).

### Every module: "Practise now"
- 🔴 The simulator doesn't show question IDs and shuffles the order, so none of the 42 references can be followed ([P0-1](01-action-plan.md#p0-1-make-the-practise-now-simulator-links-usable)).

---

## Realistic time

Estimate for an experienced Python developer who knows Claude Code, on a first run, with a working key.
These are my estimates from tracing the work, to be confirmed by a pilot ([P2-2](01-action-plan.md#p2-2-recalibrate-the-time-boxes-after-a-pilot)).

| Module | Guide | Realistic | Where the extra time goes |
|---|---|---|---|
| Setup | 15 min | 20–40 min | Key, spend limit, gateway quirks |
| M0 | 15 | 20 | Reading `golden.yaml` properly |
| M1 | 20 | 20–25 | — |
| M2 | 30 | 45–60 | Four handlers, about 12 business branches, descriptions written twice |
| M3 | 25 | 30–35 | First real SDK run, comparing the two loops |
| M4 | 20 | 25–30 | Reading eval output for the hook |
| M5 | 20 | 30–45 | Prompt iterations × non-deterministic evals |
| M6 | 15 | 20–30 | Restarting Claude Code, reviewing generated code |
| M7 | 20 | 45–60 | GitHub repo, secrets, GitHub App, two PRs, CI wait |
| Wrap-up | 10 | 10–15 | — |
| **Total hands-on** | **≈ 3 h** | **≈ 4.5–6 h** | |

---

## What made it easy (keep these)

1. **One place to work per step.** `TODO(Mx)` markers plus a "Files" table with a "You will" column.
2. **Three levels of checks** (unit → golden → CLI), from cheap to realistic.
3. **Escape hatches** that work: `git restore --source=solution -- <file>` and the `catch-up-mN` branches.
4. **The architecture page** with the sequence diagram for G3, which makes the hook's place in the loop obvious.
5. **A test-data cheat sheet** that maps each order to the behaviour it exercises.
