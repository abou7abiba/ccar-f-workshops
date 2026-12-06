# Workshop 1 review: feedback and improvement plan

**Reviewed:** `w1-customer-support-agent` (starter on `main`, reference on `solution`, tags `w1-m1` … `w1-m7`),
the shared root files, and `docs/` (series overview, preparation resources, exam simulator).
**Reviewer profile:** Python/AI developer who uses Claude products daily, holds the Claude Certified Associate
(Foundations), and is preparing for Architect – Foundations and Architect – Professional.
**Date:** 2026-12-05. **Basis:** only the material in the repository and the public pages it links to. No
questions were sent to the author, so assumptions are listed in [01-action-plan.md § Assumptions](01-action-plan.md#assumptions-i-made-instead-of-asking).

> **Implementation (2026-12-05):** the action plan has been applied. Each item in
> [01-action-plan.md](01-action-plan.md) starts with its status and how it was addressed; the decisions,
> the method and the verification results are in [06-implementation-plan.md](06-implementation-plan.md).
> The repro script now reports 0 gaps on `solution`. The findings below describe the state *before* the fixes.
>
> **Change request CR-1 (2026-12-06):** reading as you go (no pre-read), three Academy courses added to the core,
> and the progress tracker extended to the workshops. See [07-just-in-time-reading.md](07-just-in-time-reading.md).

---

## Verdict in one paragraph

This is a well-built first draft. The structure is the strongest part: one module template, tests as the spec,
a reference branch with checkpoint tags that behave exactly as documented, a deterministic mock backend with
fault injection, and a clear split between rules enforced in code and rules left to judgment. All of that
teaches the way the exam thinks. The weak spots are where a learner's trust gets tested. The
"Practise now" links point at simulator IDs that the simulator never shows. Six tests already pass on the
unfinished starter. The reference solution still lets money through in four ways, in the workshop whose
lesson is "money rules belong in code". The golden evals partly test the same cases the prompt's few-shot
examples teach. And three task statements the series marks as **primary** for W1 (2.3 `tool_choice`,
the PostToolUse half of 1.5, and the Explore subagent in 3.4) aren't actually practised. None of this needs
a redesign. It's about 4–5 focused days of work, in the order given in the plan.

## Scorecard (my judgment, 1–5)

| Dimension | Score | One-line reason |
|---|---|---|
| Structure and module design | **4.5** | Consistent template, tests as spec, checkpoints verified at every tag |
| Exam alignment (task statements, traps) | **3.5** | Strong on 1.1, 1.4, 2.1, 2.2, 5.1, 5.2, 3.x; claims more "primary" coverage than it delivers |
| Technical correctness of the reference | **3** | Clean code, but repeatable refunds/credits and a hand-synced hook matcher |
| Evaluation rigor (tests + golden set) | **2.5** | False greens on the starter, few-shot leakage into evals, single-sample runs, no fraud/split/multi-turn cases |
| Ease of following, self-paced | **3.5** | Clear steps and commands; friction in simulator links, expected counts, the M7 GitHub flow, time boxes |
| Maintainability | **4** | One tool registry, `retag.py --check`, small modules; a few duplicated sources of truth |

## What already works well (keep it)

- **Tests as the spec, checkpoints that hold.** I extracted `main`, `solution` and every tag. Each tag passes
  exactly its own and earlier modules (`provided` 17/17, full suite 69/69 on `solution`).
- **One registry drives both loops** (`tools.py` → `loop_raw.py` and `sdk_server.py`). That makes "better
  descriptions fix tool confusion" (2.1) visible in both paths.
- **Code vs judgment is taught in so many words** (policies table, M4 "rule of the day", architecture §5).
  That is the center of Scenario 1.
- **Deterministic test data:** fixed "today", `SUPPORT_FAULTS`, a cheat sheet that maps each order to a behaviour.
- **Exam lens per module** with simulator questions: all 42 referenced IDs exist and match their task statements.
- **Gateway-friendly config** (`config.py`): validates settings, masks secrets, offers `--ping` and `--ping-sdk`.
  This removes a whole class of setup support questions.
- **"Guide vs current docs" deltas** (Task vs Agent, `allowed-tools`, forced `tool_choice`) come straight from
  `docs/preparation-resources.md` §2. Exam candidates need exactly this.

## The ten things to do first

| # | Item | Why first |
|---|---|---|
| 1 | [P0-1](01-action-plan.md#p0-1-make-the-practise-now-simulator-links-usable) Make the simulator question IDs findable (show the ID, deep links, a W1 practice set) | Every module's "Practise now" is unusable today |
| 2 | [P0-2](01-action-plan.md#p0-2-close-the-money-leaks-in-the-reference-solution) Close the money leaks in the reference (repeat promo/price refunds, repeat or unlimited credits) | The reference contradicts the workshop's own lesson, and learners copy it |
| 3 | [P0-3](01-action-plan.md#p0-3-make-the-spec-trustworthy-no-false-greens) Remove the false greens: stubs must not satisfy tests; `run_tool` must not hide bugs | "Tests are the spec" only works if a failing module shows red |
| 4 | [P0-4](01-action-plan.md#p0-4-fix-the-m7-github-flow) Fix the M7 GitHub flow (test order, forks, clones) | The last module currently ends on a red CI for the wrong reason |
| 5 | [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice) Practise `tool_choice`, PostToolUse and the Explore subagent, or downgrade the coverage claims | Coverage claims are what a candidate relies on |
| 6 | [P1-2](01-action-plan.md#p1-2-make-the-golden-evals-measure-generalization) Golden set: remove the few-shot leakage, add fraud, split-cap, multi-turn and injection cases, use the ledger as ground truth | Today the evals can pass without generalizing |
| 7 | [P1-4](01-action-plan.md#p1-4-make-the-money-hook-robust) Derive the hook matcher from `MONEY_TOOLS`; add a cumulative cap test through hook and tool | Prevents silent drift when M6 adds a tool |
| 8 | [P1-3](01-action-plan.md#p1-3-remove-contradictions-in-model-facing-text) Remove contradictions between tool descriptions and the prompt | This is exactly what simulator T2-S1-05 tests |
| 9 | [P1-6](01-action-plan.md#p1-6-align-the-guides-with-what-learners-actually-see) Align the guides' expected numbers and outputs with what learners see | Wrong expected outputs cost self-paced learners the most time |
| 10 | [P2-3](01-action-plan.md#p2-3-turn-the-wrap-up-into-exam-format-practice) Turn the wrap-up into exam-format MCQs from the simulator bank | The series overview promises it, and it's the last thing before the exam |

## Files in this folder

| File | What it holds |
|---|---|
| [01-action-plan.md](01-action-plan.md) | **The plan.** Every finding as an actionable item, priority P0–P3, with evidence, fix, acceptance criteria and effort |
| [02-learner-walkthrough.md](02-learner-walkthrough.md) | How easy the labs were to follow, module by module: the friction log, verified test counts, realistic time |
| [03-alignment-with-docs.md](03-alignment-with-docs.md) | Whether the labs follow `docs/`: task-statement coverage claimed vs practised, resources, simulator, template, learning path |
| [04-code-and-design-review.md](04-code-and-design-review.md) | Code-level findings with file and function references, plus ready-to-paste tests |
| [05-traceability.md](05-traceability.md) | Every finding in 02–04 mapped to its plan item, and how that was checked |
| [check_traceability.py](check_traceability.py) | Re-runs that check (and, with `--resources`, the resource-coverage check behind P2-6) |
| [repro_policy_gaps.py](repro_policy_gaps.py) | Runnable proof of the P0-2/P1-4/P1-5 findings against the `solution` branch (no API key needed) |

## Limits of this review

Each limit below is an action in the plan: [P1-8](01-action-plan.md#p1-8-verify-what-this-review-couldnt-run).

- **No model calls.** I had no API key in the review environment, so the golden evals and the SDK path were not
  run live. Everything else (unit tests, checkpoints, tool behaviour, hooks as pure functions) was run.
- **Exam Guide not readable here.** The certification page needs a Skilljar login. Exercise 1's step wording and
  the task-statement text were checked against the repo's own transcription in `docs/preparation-resources.md`.
- **Learning-path page** was read only partly (it showed a rate-limit notice). The course list I could see is used
  in [03 § F](03-alignment-with-docs.md#f-crosswalk-to-the-claude-architect-learning-path).
