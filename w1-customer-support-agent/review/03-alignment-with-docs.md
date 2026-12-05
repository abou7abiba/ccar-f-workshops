# Do the labs follow the preparation material in `docs/`?

**Compared:** the W1 README and guides against `docs/series-overview.md` (the plan and coverage claims),
`docs/preparation-resources.md` (resources, task-statement matrix, guide-vs-docs deltas) and
`docs/CCAR-F_Exam_Simulator.html` (the question bank the guides cite). The Exam Guide itself is behind a
Skilljar login, so task-statement wording comes from the repo's transcription in `preparation-resources.md` §6.

**Short answer:** mostly yes. The labs follow the series template closely, use the R/P resource IDs consistently,
surface the guide-vs-docs deltas, and cite simulator questions that really exist and match. The gaps are:
(1) three "primary" task statements aren't practised; (2) two deltas are mentioned but not applied;
(3) resources: two S1 must-reads are missing from the pre-read, and three resources that §6 assigns to W1's
task statements (R2 and R3, both Tier-1 courses, and R8) are never linked;
(4) the wrap-up isn't drawn from the simulator, as the overview promises.

---

## A. Task-statement coverage: claimed vs practised

Claims from `series-overview.md` §3 (W1 column). "Practised" means a module step that has the learner do it, with a test or eval that checks it.

| TS | Claim | Practised where | Verdict | Note / fix |
|---|---|---|---|---|
| 1.1 Agentic loop | **P** | M3a loop, M3b SDK, `test_m3_loop.py` (incl. several `tool_use` blocks, `max_tokens`) | ✅ | Could also cite T2-S4-09, T3-S4-09 → [P2-8](01-action-plan.md#p2-8-cite-every-simulator-question-the-labs-already-practise) |
| 1.4 Enforcement & handoff | **P** | M4 gate, M2/M5 handoff | ✅ (handoff partly) | Handoff completeness relies on the model ([P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice)); T2-S1-04 and T3-S1-04 not cited → [P2-8](01-action-plan.md#p2-8-cite-every-simulator-question-the-labs-already-practise) |
| 1.5 Hooks | **P** | M4 PreToolUse | ⚠️ half | PostToolUse normalization is only a stretch; the prep matrix lists it explicitly. T1-S1-03 not cited → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice) |
| 2.1 Tool descriptions | **P** | M2 confusable pair | ✅ | Description vs prompt conflicts remain ([P1-3](01-action-plan.md#p1-3-remove-contradictions-in-model-facing-text)) |
| 2.2 Structured errors | **P** | M2 categories, empty ≠ error | ✅ | |
| 2.3 Distribution & `tool_choice` | **P** | M3b `allowed_tools`, `tools=[]` | ⚠️ half | `tool_choice` (auto/any/forced) never used; M2's header lists 2.3 but practises none of it. T2-S1-07 not cited → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice) |
| 3.1 CLAUDE.md hierarchy | **P** | M1 project + root files | ✅ (narrow) | User and directory levels, `@import` (stretch) – see [P2-7](01-action-plan.md#p2-7-make-m1s-hierarchy-statement-exam-exact) |
| 3.2 Skills & commands | **P** | M6 | ✅ | Exam answer `.claude/commands/` missing → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice) |
| 3.3 Path rules | **P** | M1 | ✅ | |
| 3.4 Plan mode & Explore | **P** | M1 plan mode | ⚠️ half | Explore subagent not used → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice) |
| 3.6 CI/CD | **P** | M7 | ✅ | |
| 5.1 Preserve critical info | **P** | M5 case facts, M2 trimmed output | ✅ | "Lost in the middle" ordering not discussed; old `<case_facts>` blocks pile up in the history (see [04](04-code-and-design-review.md#context-and-prompts)) → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice) |
| 5.2 Escalation & ambiguity | **P** | M5, G6–G8 | ✅ | Eval leakage weakens the check ([P1-2](01-action-plan.md#p1-2-make-the-golden-evals-measure-generalization)) |
| 1.6 Decomposition | R | M5 multi-issue | ✅ | |
| 1.7 Sessions | R | M3 stretch | ✅ as R | |
| 2.5 Built-in tools | R | M6 stretch | ✅ as R | |
| 3.5 Iterative refinement | R | Tests as spec (M1 header lists it) | ✅ as R | |
| 4.1 Explicit criteria | R | M5 criteria, M7 review criteria | ✅ | |
| 4.2 Few-shot | R | M5 | ✅ | Examples mirror eval cases → [P1-2](01-action-plan.md#p1-2-make-the-golden-evals-measure-generalization) |
| 4.3 Structured output (tool_use + schema) | R | M7 header | ⚠️ | M7 uses CLI `--json-schema`; the tool-schema form is implicit in `escalate_to_human`. Say so → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice) |
| 4.6 Multi-instance review | R | M7 independent reviewer | ✅ | |
| 5.3 Error propagation | R | Structured errors to the model | ✅ as R | |

**Domain tallies** in §3 ("D1 3 / D2 3 / D3 5 / D5 2 primary in W1") add up correctly, but D2 counts 2.3 and
D3 counts 3.4, which are only half practised. → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice)

## B. "Guide vs current docs" deltas (`preparation-resources.md` §2)

| Delta | Where W1 handles it | Verdict |
|---|---|---|
| `Task` vs `Agent` tool for subagents | Not relevant to W1 (no subagents) | — (W2) |
| Skill `allowed-tools`: restricts (guide) vs pre-approves (docs) | M0 bullet, M6 exam lens | ✅. M7 uses the CLI flag `--allowedTools`; say whether the same reading applies → [P2-9](01-action-plan.md#p2-9-put-each-guide-vs-current-docs-delta-where-it-applies) |
| Forced / `any` `tool_choice` | M0 bullet only | ⚠️ mentioned, never practised → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice), [P2-9](01-action-plan.md#p2-9-put-each-guide-vs-current-docs-delta-where-it-applies) |
| `.claude/commands/` for team slash commands | — | ❌ add to M6 → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice), [P2-9](01-action-plan.md#p2-9-put-each-guide-vs-current-docs-delta-where-it-applies) |
| New doc URLs (`code.claude.com`, `platform.claude.com`) | All guide links | ✅ |

Suggestion: keep the full table in the resources doc, and put **each delta in the module where it bites**,
in the same "answer as the guide says" format M6 already uses. → [P2-9](01-action-plan.md#p2-9-put-each-guide-vs-current-docs-delta-where-it-applies)

## C. Resources and reading

| Check | Finding |
|---|---|
| R/P IDs used in guides match `preparation-resources.md` | ✅ R1, R5, R7, R9–R14 and resource P4 (anti-patterns) are labelled the same way as in the resources file |
| README pre-read vs S1 must-read (§7: R1 Q1–Q3, R12 hooks, R9, R14, R10) | ⚠️ R14 and R10 are missing from the pre-read (they appear in the M2/M5 "Learn first") → [P2-6](01-action-plan.md#p2-6-use-the-full-resource-set-from-docs-in-the-guides) |
| Exam Guide sample questions | M4 cites sample Q1. §6/§7 also tie **Q3** to 5.2 (cite it in M5) and **Q10–Q12** to S5 (cite them in M7) → [P2-6](01-action-plan.md#p2-6-use-the-full-resource-set-from-docs-in-the-guides) |
| Resources §6 assigns to W1's task statements | ❌ Checked for all 22 task statements W1 claims, against every R-number and URL in the guides and README. Never linked: **R2** *Building with the Claude API* (Tier 1, "non-negotiable"; **primary** for 1.1, 4.2, 4.3), **R3** *Claude Code in Action* (Tier 1; primary for 2.5, secondary for 1.5, 3.1, 3.2, 3.4, 3.6), **R8** (primary for 5.3). **R4** *Intro to MCP* (Tier 1) isn't assigned to a W1 task statement but explains M3b's in-process MCP server → [P2-6](01-action-plan.md#p2-6-use-the-full-resource-set-from-docs-in-the-guides) |
| Resource and policy IDs | ⚠️ Policies are P1–P9 and practice resources are P1–P7: M4 links "P4 · Anti-patterns catalog" right next to policy P4 (fraud hold) → [P3](01-action-plan.md#p3-polish-and-maintainability) |
| R13 link in M5 | Goes to `…/claude-prompting-best-practices`; the R13 entry lists `…/multishot-prompting`. Pick one → [P2-6](01-action-plan.md#p2-6-use-the-full-resource-set-from-docs-in-the-guides) |
| Time budget | README: "≈ 2 h reading". Resources §8: ~40 h total study. Say how W1's reading fits into the 40 h plan, so learners don't double-count → [P2-6](01-action-plan.md#p2-6-use-the-full-resource-set-from-docs-in-the-guides) |

## D. Simulator linkage

- ✅ All **42** question IDs cited in `guide/*.md` exist, and each one's task statement and topic match the module.
- 🔴 The IDs aren't visible or linkable in the simulator ([P0-1](01-action-plan.md#p0-1-make-the-practise-now-simulator-links-usable)).
- S1 has 30 questions; W1 cites 24. The six S1 questions not cited all belong in W1:

| ID | Topic | Cite in |
|---|---|---|
| T1-S1-03 | PostToolUse normalization | M4 (after [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice)) |
| T2-S1-04 | Structured escalation handoff | M2 / M5 → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice) |
| T3-S1-04 | Handoff after partial actions | M5 (G5-style) → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice) |
| T2-S1-07 | Forced tool selection | M3 (after adding `tool_choice`) → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice) |
| T3-S1-05 | Splitting generic tools | M2 → [P2-8](01-action-plan.md#p2-8-cite-every-simulator-question-the-labs-already-practise) |
| T3-S1-08 | Few-shot for output format consistency | M5 → [P2-8](01-action-plan.md#p2-8-cite-every-simulator-question-the-labs-already-practise) |

- Questions from other scenarios whose skill W1 **already practises** (cheap extra practice): → [P2-8](01-action-plan.md#p2-8-cite-every-simulator-question-the-labs-already-practise)
  M1 → T1-S2-03 (glob rules), T2-S2-01 (`@import`), T1-S4-06 / T3-S4-06 (hierarchy), T1-S4-05 (Explore);
  M3 → T2-S4-09 (`max_tokens`), T3-S4-09 (several tool calls per response), T1-S4-09 (model-driven sequences);
  M6 → T1-S2-02 (personal vs project commands), T1-S2-07 / T1-S4-01 (Grep vs Glob, the stretch);
  M7 → T1-S5-02, T2-S5-01, T2-S5-03, T2-S5-05, T2-S5-10, T3-S5-01, T3-S5-04, T1-S5-03. → [P2-8](01-action-plan.md#p2-8-cite-every-simulator-question-the-labs-already-practise)

## E. Conformance to the series template (`series-overview.md` §2)

| Template element | W1 | Note |
|---|---|---|
| 1. Business problem with metrics and policies marked code/judgment | ✅ | Nothing *measures* the metrics. Have `run_evals.py` print a proxy: resolved without escalation where expected (FCR), escalation rate, policy violations = 0. Link the README's targets to eval output (add to [P1-2](01-action-plan.md#p1-2-make-the-golden-evals-measure-generalization)) |
| 2. Golden set of 8–10 behaviour checks | ✅ 10 | See P1-2 for leakage and gaps → [P1-2](01-action-plan.md#p1-2-make-the-golden-evals-measure-generalization) |
| 3. Modules tied to Exercise steps and task statements | ✅ | Headers list task statements; see § A for over-claims → [P1-1](01-action-plan.md#p1-1-back-every-primary-claim-with-practice) |
| 4. Module template (🎯 📚 🧰 🛠 ✅ 🔍 🧠 🆘 ➕) | ✅ | ➕ missing in M0 and M7 (fine); 💡 "Why this matters" in all |
| "Layered hints" | ⚠️ | Mostly a single hint that gives the answer ([P2-1](01-action-plan.md#p2-1-layered-hints-as-the-series-overview-promises)) |
| "Time box" | ✅ / ⚠️ | Present, but optimistic ([02](02-learner-walkthrough.md#realistic-time)) → [P2-2](01-action-plan.md#p2-2-recalibrate-the-time-boxes-after-a-pilot) |
| 5. Starter/solution branches and `wN-mK` tags | ✅ | Verified at every tag |
| 6. S2 / S4 / S5 tracks | ✅ | M1 / M6 / M7 |
| 7. Wrap-up: DoD plus a 10-question quiz **drawn from the simulator** | ⚠️ | DoD ✅; the quiz is hand-written open Q&A ([P2-3](01-action-plan.md#p2-3-turn-the-wrap-up-into-exam-format-practice)) |
| Conventions: monorepo, uv, Windows-first, prefixed workflows, SVG/Mermaid | ✅ | One Bash-only step in M7 → [P1-6](01-action-plan.md#p1-6-align-the-guides-with-what-learners-actually-see) |

## F. Crosswalk to the Claude Architect learning path

The partner learning path page (read 2026-12-05, partly; it showed a rate-limit notice) listed these courses:
AI Fluency for Builders · Claude Platform & Model Foundations · Claude Platform 101 · Claude Code 101 ·
Introduction to Model Context Protocol · Introduction to subagents · Product Foundations · Deployment
Architecture · Delivery Methodology. `preparation-resources.md` doesn't mention most of them.

| Path course | In `preparation-resources.md` | Where it helps in W1 |
|---|---|---|
| Claude Code 101 | R16 (optional) | M1, M6, M7 |
| Introduction to Model Context Protocol | R4 (Tier 1) | M2, M3b (in-process MCP server) |
| Introduction to subagents | R6 (Tier 1) | M6 (`context: fork`); mainly W2 |
| Claude Platform 101 / Claude Platform & Model Foundations | not listed (R2 is the API course) | M3a (Messages API, `stop_reason`) |
| AI Fluency for Builders | not listed (§3 "skip" names a different AI Fluency course) | — |
| Product Foundations · Deployment Architecture · Delivery Methodology | not listed | Content not visible to me; likely closer to Architect – Professional |

**Suggestion.** Add a short "If you came through the partner learning path" section to `preparation-resources.md`:
which path courses already cover which R-items, and which W1 modules assume them. Candidates on this path
(like me) can then skip what they've done and see what the workshops add on top. → [P2-6](01-action-plan.md#p2-6-use-the-full-resource-set-from-docs-in-the-guides)
