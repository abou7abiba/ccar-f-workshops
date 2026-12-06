# Just-in-time reading for Workshop 1 (change request CR-1)

**Status:** approved (D9–D15) and **applied on 2026-12-06**. The reading plan in §4 was the proposal; the
applied plan is `guide/reading-plan.yaml` (it adds R18–R20, see §8), and §5 shows the final times it generates.
**Date:** 2026-12-06. **Asked by:** the owner, after approving R4 in M2.

## 1. The change

Today the workshop assumes a **2-hour pre-read** done before M0, and each module's "Learn first" is a
3-minute refresher. You'd rather study **module by module**: read what a module needs, then practise it.
That means:

1. The README's pre-read becomes a **preparation list** (accounts, tools, decisions), not reading.
2. Each module's **"Learn first" is the real reading**, timed by measurement, and counted in the module's time.
3. A resource read in an earlier module is only a **refresher** later (for example R9 in M2, then M3).
4. The modules are done **in order**: each one builds on the code *and* the reading before it.

## 2. Third validation of the resources: what was still missing

**Method.** For every module, I listed the task statements it practises (its header, plus what its steps and
exam lens actually cover). For each one, I took the **primary and secondary** resources from
`preparation-resources.md` §6, and checked whether the module (or an earlier one) links them. I also read the
current course pages (R2, R3, R4, R5) and checked that every lesson the guides name exists.

**Why the earlier passes missed these.** Both the review's coverage check (P2-6) and my rerun of it counted a
resource as covered if it was linked from the README pre-read **or** any guide, and they checked primary
resources only. With a pre-read that was true. With just-in-time reading, coverage must be checked **per
module**, for **primary and secondary** resources, and lesson names must match the live course pages.

| # | Gap | Where it belongs |
|---|---|---|
| G1 | R4 *Introduction to MCP* isn't in M2 (approved) | M2 first read: "Introducing MCP", "Defining tools with MCP" |
| G2 | **R7 *Building effective agents* is linked in no module** (it was only in the pre-read) | M3 (1.1: the augmented LLM, agents), M5 (1.6: chaining, routing, parallelization), M7 (4.6: evaluator-optimizer) |
| G3 | The Exam Guide's own task statements aren't linked in M1, M2, M3, M6; M7 links only sample questions | Each module reads its task statements (sizes measured from your PDF) |
| G4 | Sample questions Q2 (tool misrouting), Q4 (custom command) and Q6 (path rules) aren't cited | Q6 in M1, Q2 in M2, Q4 in M6 |
| G5 | R13 "Specifying client tools" / "Best practices for tool definitions" (2.1, secondary) missing | M2 |
| G6 | R13 structured outputs (4.3, primary) missing | M7 |
| G7 | R2 tool-definition lessons (2.1, secondary) missing | M2 ("Tool functions", "Tool schemas") |
| G8 | M5 practises decomposition of multi-issue messages (1.6) but doesn't name 1.6 or its primary R7 | M5 header + R7 workflows |
| G9 | **R3 lesson names don't match the current course** (9 lessons on the Academy page). M1 "CLAUDE.md and adding context", M4 "hooks", M6 "custom commands", M7 "GitHub integration" | M1 "Steering long sessions" (plan mode), "Writing a CLAUDE.md that Claude actually follows", "Permission modes"; M4 "Hooks"; M6 "Verification skills" (the course has no lesson on custom commands; kept for skills, as you decided); M7 "Scheduled tasks and headless", "GitHub Actions and Code Review" |
| G10 | R2 and R4 lessons named only loosely ("the tool use lessons", "lessons on defining tools") | Named lesson by lesson below |
| G11 | R5 (primary for 3.2) is marked *optional* in M6 | M6, as a course *if you haven't done it* |
| G12 | M3's sessions stretch (1.7) has no reading | M3 ⏩ Extended: R12 sessions |

R15 (secondary for 4.2) stays optional, as `preparation-resources.md` marks it.

## 3. How the times are calculated

- **Web pages and the Exam Guide:** the words in the sections a module needs, excluding code samples, at
  **200 words per minute** (technical reading), rounded up to a whole minute. Exam Guide sections were counted
  from your `Exam_Guide.pdf`; Claude Code docs pages were counted from their text (hooks, memory, best
  practices); the other pages' section sizes are estimates from reading them (about ±20%).
- **Refresher:** 1 minute (skim the headings and your notes).
- **Academy courses:** the time the Academy states for each course (academy.claude.com/courses), not the
  200-words rate. The Academy gives a time per course, not per lesson, so a module that uses some lessons gets
  that share of the course time: R2 *Building with the Claude API* 9 h / 67 lessons ≈ 8 min a lesson,
  R3 *Claude Code in action* 1 h / 9 ≈ 7, R4 *Introduction to MCP* 1 h / 10 = 6, R5 *Introduction to agent
  skills* 1 h / 6 = 10. Shown separately, as *if you haven't done this course*, and not counted in the
  module time.
- **⏩ Extended reading** counts in the full path only.
- **Hands-on time** is the current time box minus the old 3-minute "Learn first".

The calculation is a small script; the numbers below are its output, not hand-written.

## 4. The reading plan, module by module

**M0**

| Resource | Part | Type | Size | Min |
|---|---|---|---|---|
| R1 | Scenario 1 + Exercise 1 | First read | 276 words | 2 |
| Arch | Architecture page §1–2 (runtime + sequence) | First read | 740 words | 4 |

**M1**

| Resource | Part | Type | Size | Min |
|---|---|---|---|---|
| R1 | Task statements 3.1, 3.3, 3.4, 3.5 + sample Q6 | First read | 911 words | 5 |
| R11 | Memory: where CLAUDE.md goes, how it loads, rules, /memory | First read | 1741 words | 9 |
| R11 | Best practices: Keep CLAUDE.md short; Scope rules | First read | 406 words | 3 |
| R11 | Permission modes: plan mode (2 sections) | First read | 610 words | 4 |
| R11 | Subagents: built-in subagents (Explore) | First read | 600 words | 3 |
| R3 | Steering long sessions (plan mode); Writing a CLAUDE.md that Claude actually follows; Permission modes | Course, if you haven't done it | 3 lessons | 20 |
| R11 | Memory: Import additional files (stretch) | ⏩ Extended | 448 words | 3 |

**M2**

| Resource | Part | Type | Size | Min |
|---|---|---|---|---|
| R1 | Task statements 2.1, 2.2 + sample Q2 | First read | 560 words | 3 |
| R9 | Choosing tools; Namespacing; Meaningful context; Token efficiency; Descriptions | First read | 1170 words | 6 |
| R14 | MCP tools spec: Error handling | First read | 180 words | 1 |
| R13 | Implement tool use: Specifying client tools; Best practices for tool definitions | First read | 550 words | 3 |
| R4 | Introducing MCP; Defining tools with MCP | Course, if you haven't done it | 2 lessons | 12 |
| R2 | Tool functions; Tool schemas | Course, if you haven't done it | 2 lessons | 17 |
| R8 | Production reliability and engineering challenges (5.3) | ⏩ Extended | 445 words | 3 |

**M3**

| Resource | Part | Type | Size | Min |
|---|---|---|---|---|
| R1 | Task statements 1.1, 2.3 | First read | 347 words | 2 |
| R13 | Implement tool use: Forcing tool use; Model responses with tools | First read | 610 words | 4 |
| R13 | Handle tool calls: client tool results; errors with is_error | First read | 805 words | 5 |
| R12 | Agent SDK overview | First read | 600 words | 3 |
| R12 | Custom tools: create, call, configure allowed tools, handle errors | First read | 950 words | 5 |
| R7 | What are agents; The augmented LLM; Agents | First read | 640 words | 4 |
| R9 | Choosing the right tools (refresher) | Refresher | 320 words | 1 |
| R4 | MCP clients | Course, if you haven't done it | 1 lesson | 6 |
| R2 | Introducing tool use … Using multiple tools (6 lessons) | Course, if you haven't done it | 6 lessons | 49 |
| R12 | Sessions (stretch 1.7) | ⏩ Extended | 600 words | 3 |

**M4**

| Resource | Part | Type | Size | Min |
|---|---|---|---|---|
| R1 | Task statements 1.4, 1.5 + sample Q1 | First read | 454 words | 3 |
| R12 | Hooks: How hooks work; Matchers; Callback functions | First read | 1264 words | 7 |
| R3 | Hooks | Course, if you haven't done it | 1 lesson | 7 |

**M5**

| Resource | Part | Type | Size | Min |
|---|---|---|---|---|
| R1 | Task statements 1.6, 4.1, 4.2, 5.1, 5.2 + sample Q3 | First read | 1133 words | 6 |
| R13 | Prompting best practices: clear and direct; examples; XML; long context | First read | 410 words | 3 |
| R10 | Anatomy of effective context; long-horizon tasks | First read | 1630 words | 9 |
| R7 | Workflows: prompt chaining, routing, parallelization | First read | 335 words | 2 |
| R13 | Implement tool use (refresher) | Refresher | skim | 1 |
| R2 | Being clear and direct; Being specific; Structure with XML tags; Providing examples | Course, if you haven't done it | 4 lessons | 33 |

**M6**

| Resource | Part | Type | Size | Min |
|---|---|---|---|---|
| R1 | Task statement 3.2 + sample Q4 | First read | 328 words | 2 |
| R11 | Skills: create; frontmatter (key fields); pre-approve tools; arguments; run in a subagent | First read | 1970 words | 10 |
| R5 | What are skills?; Creating your first skill; Configuration and multi-file skills; Skills vs. other Claude Code features | Course, if you haven't done it | 4 lessons | 40 |
| R3 | Verification skills | Course, if you haven't done it | 1 lesson | 7 |
| R1 | Task statement 2.5 (stretch) | ⏩ Extended | 194 words | 1 |

**M7**

| Resource | Part | Type | Size | Min |
|---|---|---|---|---|
| R1 | Task statements 3.6, 4.3, 4.6 + sample Q10, Q12 | First read | 991 words | 5 |
| R11 | Headless: basic usage; structured output; auto-approve tools | First read | 1000 words | 5 |
| R11 | GitHub Actions: setup; modes and who can trigger; @claude mentions | First read | 1400 words | 7 |
| R13 | Structured outputs: why; strict tool use | First read | 150 words | 1 |
| R7 | Evaluator-optimizer (4.6) | First read | 130 words | 1 |
| R11 | Memory (refresher: CLAUDE.md for CI context) | Refresher | skim | 1 |
| R3 | Scheduled tasks and headless; GitHub Actions and Code Review | Course, if you haven't done it | 2 lessons | 14 |
| R2 | Structured data | Course, if you haven't done it | 1 lesson | 9 |
| R1 | Sample Q11 (batch, W3 topic) | ⏩ Extended | 217 words | 2 |
## 5. New module times (as applied)

| Module | Read | Hands-on core / full | **Core** | **Full** | Courses, if not done |
|---|---|---|---|---|---|
| M0 Orientation | 6 | 7 / 17 | **13** | **23** | — |
| M1 Claude Code setup | 24 | 17 / 27 | **41** | **54** | +20 |
| M2 Tools and errors | 13 | 32 / 57 | **45** | **73** | +39 |
| M3 The agentic loop | 24 | 22 / 37 | **46** | **64** | +79 |
| M4 Enforcement in code | 10 | 22 / 37 | **32** | **57** | +7 |
| M5 Judgment and context | 20 | 17 / 42 | **37** | **62** | +70 |
| Failure lab (optional) | — | — / 20 | **—** | **20** | — |
| M6 Productivity skill | 12 | 12 / 22 | **24** | **35** | +54 |
| M7 CI/CD | 20 | 22 / 52 | **42** | **74** | +48 |
| Wrap-up | — | 10 / 20 | **10** | **20** | — |
| **Total** | **129 min** | | **≈ 4 h 50** | **≈ 8 h 02** | **+≈ 5 h 17** |

The courses column grew from the proposal's +3 h 35 because R18–R20 were added (§8); they sit outside the
module time (D10). Core times match the proposal within a minute. M4's full time is 10 minutes longer: the
anti-patterns catalog (P4, "prompt-only enforcement") was added as extended reading.
For someone who did the old pre-read, the workshop doesn't get longer: the reading just moves to where it's used.

## 6. Everything this touches

| Where | Change |
|---|---|
| W1 README | "Before you start → Read (2 h)" becomes **Prepare** (accounts, key, tools, fork/clone decision, which Academy courses you've done). A **reading index**: each resource, the module that reads it first, and the ones that refresh it. The modules table shows read + hands-on per module. "Do the modules in order" stated up front |
| Every module (M0–M7) | Header time = read + build. "📚 Learn first" becomes a timed table (part, first read or refresher, minutes), with the courses on their own line. Gaps G1–G12 fixed. M5 header adds 1.6 |
| Catch-up tags | Kept, with one line: if you jump ahead, do the skipped modules' "Learn first" too |
| `docs/series-overview.md` | Duration row and template: just-in-time reading per module; W2 and W3 follow the same model |
| `docs/preparation-resources.md` | §8 study plan: a note that the workshops' module reading covers parts of steps 1–5 |
| A check, so it can't drift again | `tools/check_reading.py` + a reading plan file per workshop: verifies every module links the primary **and** secondary resources of the task statements it practises (or an earlier module does), recomputes the minutes, and fails if a guide's numbers differ |
| Review files | `06-implementation-plan.md` gets change request CR-1 and its decisions; P2-2 and P2-6 in `01-action-plan.md` get an update note |
| Your Drive folder | `workshop-plan.md` (§2, §7 and the build plan) and the developer-workshops README updated to the new model |
| Branches and tags | Same rebuild as before: `main` gets one commit, `solution` and the tags move |

## 7. Decisions (2026-12-06)

| # | Decision |
|---|---|
| D9 | Articles and docs at 200 words a minute; **Academy courses at the Academy's stated time** |
| D10 | Courses shown as *if you haven't done this course*, outside the module time (recommendation, not objected to) |
| D11 | A reading-plan file per workshop and `tools/check_reading.py`, approved on condition that the course times follow D9 |
| D12 | **R3 kept in M6**, for its "Verification skills" lesson (it has no lesson on custom commands) |
| D13 | Same model for W2 and W3; the Drive workshop plan and series README updated to match |
| D14 | Add **Tool use with the Messages API (R18)**, **Introduction to evals (R19)** and **Claude Platform 101 (R20)** to Tier 1 (core is now 13). R2–R5 keep their partner-academy (Skilljar) links, where your course progress is tracked |
| D15 | Revisit the **CCAR-F Progress Tracker** so it covers the workshops (workshop → scenario → domains, exercise → scenarios → domains, workshop → exercises), in the repo's `docs/` and in your Drive folder |

## 8. Resolved: the three Academy courses (D14) and the tracker (D15)

| Course | ID | Academy time | Placed in |
|---|---|---|---|
| Tool use with the Messages API (9 lessons) | R18 | 1.5 h | M2 "Creating tools that Claude picks" (2.1); M3 "Parallel tool calling"; M7 "Strict tool use" (4.3) |
| Introduction to evals (4 lessons) | R19 | 1 h | M5 (iterate the prompt on the golden evals, 5.5/4.4); M7 "Evals in production: CI, batch, and drift" |
| Claude Platform 101 (13 lessons) | R20 | 1.5 h | M3 "The agent loop explained", "What is tool use?"; M5 "Context management"; M6 "Skills" |

`preparation-resources.md` lists them in Tier 1, adds them to the coverage matrices (secondary for 1.1, 2.1,
2.4, 3.2, 3.5, 4.3, 4.4, 5.1, 5.5; S1 adds R18, S5 adds R19) and to the study plan (§8, now about 44 h).

The progress tracker (v2) is built by `tools/tracker/build_tracker.py` from a template and the reading plan:
a Workshops group (W1's modules as checkboxes, build time only, since the reading is counted in the
resources; W2 and W3 shown as planned), a Workshops map panel (workshop → scenario → tracks → exercises →
domains; exercise → scenarios → domains and where it's built; each W1 module → scenario, exercise step, task
statements, domains), Exercise 1 ticking itself when M2–M5 are done, and a task statement counting as
*drilled* when a module that practises it is done. The R11–R13 page lists gained the new docs pages, and the
R13 prompting link was fixed. CI checks that the tracker is in step with the reading plan.

**Fix (2026-12-06, after your check):** ticking W1 moved only D1, D2 and D5 in the Domain × Scenario grid,
because workshop modules weren't study items of any scenario (only Exercise 1, which ticks itself, was). Now
each module counts in the scenario it practises (M2–M5 → S1, M1 → S2, M6 → S4, M7 → S5), for the domains of
its task statements only, and the Domains panel has a third bar, **Practised** (a finished module practises
the task statement, as primary or reinforced), next to Learned and Drilled. With W1 alone done, D3 shows
11% in S2, 13% in S4 and 17% in S5; S1 × D3 stays empty because S1 doesn't test D3.
