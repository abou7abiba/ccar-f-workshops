> Copy of the Preparation Resources used by these workshops. The guides refer to resources by their R- and P-numbers.

# Claude Certified Architect – Foundations (CCAR-F / CCA-F) — Preparation Resources & Traceability Matrix

> **Goal:** the *minimum* set of **free**, community-validated resources that covers all 5 domains, all 30 task statements and all 6 scenarios in [Exam Guide (v0.2, 30 Jun 2026)](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716).
> **Compiled:** 2 Dec 2026. Check resource dates before you use them, because exam content and Claude products change quickly.
> **Practice:** open the [CCAR-F Exam Simulator](CCAR-F_Exam_Simulator.html) in a browser (three 60-question tests, per-option explanations, a practice set per workshop module). The hands-on workshops in this repository cover the 4 preparation exercises.
> **Progress tracker:** open the [CCAR-F Progress Tracker](CCAR-F_Progress_Tracker.html) in a browser to tick off resources and workshop modules, and see coverage by domain, scenario and exercise.

**Resource IDs used throughout this document:**
Tier 1 core (mandatory): [R1](#r1) · [R2](#r2) · [R3](#r3) · [R4](#r4) · [R5](#r5) · [R6](#r6) · [R7](#r7) · [R8](#r8) · [R9](#r9) · [R10](#r10) · [R18](#r18) · [R19](#r19) · [R20](#r20)
Tier 2 docs: [R11](#r11) · [R12](#r12) · [R13](#r13) · [R14](#r14) — Optional: [R15](#r15) · [R16](#r16) · [R17](#r17)
Practice: [P1](#p1) · [P2](#p2) · [P3](#p3) · [P4](#p4) · [P5](#p5) · [P6](#p6) · [P7](#p7)

---

## 1. Exam at a glance (from the Exam Guide)

| Item | Value |
|---|---|
| Questions / time | 60 MCQ (1 correct + 3 distractors) / 120 min |
| Structure | 4 scenarios drawn at random from a bank of 6 |
| Passing score | 720 on a 100–1,000 scale |
| Fee / validity | $125 USD / 12 months |

| Domain | Weight | ≈ Questions (of 60) |
|---|---|---|
| D1 Agentic Architecture & Orchestration | 27% | ~16 |
| D2 Tool Design & MCP Integration | 18% | ~11 |
| D3 Claude Code Configuration & Workflows | 20% | ~12 |
| D4 Prompt Engineering & Structured Output | 20% | ~12 |
| D5 Context Management & Reliability | 15% | ~9 |

| Scenario | Primary domains |
|---|---|
| S1 Customer Support Resolution Agent | D1, D2, D5 |
| S2 Code Generation with Claude Code | D3, D5 |
| S3 Multi-Agent Research System | D1, D2, D5 |
| S4 Developer Productivity with Claude | D2, D3, D1 |
| S5 Claude Code for CI/CD | D3, D4 |
| S6 Structured Data Extraction | D4, D5 |

---

<a id="deltas"></a>

## 2. ⚠️ Read first: where the Exam Guide and current docs disagree

The Exam Guide was written against mid-2026 product behavior, and the docs have changed since. **On the exam, answer the way the Exam Guide states it.** Use the current docs for hands-on work.

| Exam Guide says | Current docs (Dec 2026) say | What to do |
|---|---|---|
| Subagents are spawned via the **`Task`** tool; `allowedTools` must include `"Task"` | The [Agent SDK subagents page](https://code.claude.com/docs/en/agent-sdk/subagents) says Claude invokes subagents through the **`Agent`** tool | Answer "Task" on the exam |
| Skill `allowed-tools` **restricts** tool access | Current [skill docs](https://code.claude.com/docs/en/skills) describe `allowed-tools` as tools usable **without permission prompts**. Restriction is done with `disallowed-tools` or permission deny rules | Answer per the guide ("restrict") |
| `tool_choice: "any"` and forced `{"type":"tool"}` guarantee structured output | [Forced/any tool choice](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools) is not supported with manual extended thinking and on some of the newest models (400 error). Those models use strict tool use or structured outputs instead | Answer per the guide. Know that `strict: true` and structured outputs exist |
| `.claude/commands/` holds custom slash commands | Commands are merged into skills. `.claude/commands/*.md` still works and is equivalent to `.claude/skills/<name>/SKILL.md` | Answer `.claude/commands/` for "team-shared slash command" |
| Claude Code docs at `docs.anthropic.com/.../claude-code` | Moved to [code.claude.com/docs](https://code.claude.com/docs). API docs moved to [platform.claude.com/docs](https://platform.claude.com/docs) | Use the new URLs below |

---

## 3. The minimum resource set (all free)

**How the list was chosen:** each item is on Anthropic's official CCAR-F prep list or is an Anthropic primary source, and it is cited by people who passed (910/1000 dev.to write-up, Udacity write-up, AWS Builders guide, 5.1k-star GitHub study repo). Paid courses are listed separately in §9 and are **not needed**.

**Domain codes:** D1 Agentic Architecture · D2 Tools/MCP · D3 Claude Code · D4 Prompt/Structured Output · D5 Context/Reliability. **Bold** = primary coverage, plain = reinforcing.

### Tier 1 — Core learning (mandatory: do all 13)

Course times are the ones the Academy states for each course ([academy.claude.com/courses](https://academy.claude.com/courses)). The course links go to the partner academy (Skilljar), where your progress is tracked.

| ID | Resource | Type | Domains covered | Time | Why it's on the minimum list | Link |
|---|---|---|---|---|---|---|
| <a id="r1"></a>**R1** | **Official Exam Guide** (incl. 12 sample Qs + 4 prep exercises) | Official PDF | **D1 D2 D3 D4 D5** | 1.5 h (read it 3×) | The blueprint. Every task statement in the matrix traces here. A 910/1000 scorer read it at least three times | [Exam Guide (certification page)](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716) |
| <a id="r2"></a>**R2** | **Building with the Claude API** | Anthropic Academy course (free) | **D1 D2 D4**, D3 D5 | 9 h nominal → **~6 h** if you skip RAG/embeddings, vision, streaming and caching (out of scope) | On the official prep list. Community calls it "non-negotiable". Covers tool use, structured output, prompt evals, prompting with XML/examples, agents/workflows | [Course: Building with the Claude API](https://anthropic.skilljar.com/claude-with-the-anthropic-api) |
| <a id="r3"></a>**R3** | **Claude Code in Action** | Academy course | **D3**, D1 D2 D5 | 1 h | On the official prep list. 9 lessons: steering long sessions (plan mode), a CLAUDE.md that Claude follows, verification skills, permission modes, hooks, routines and headless, GitHub Actions and code review, verifying unsupervised runs, plugins | [Course: Claude Code in Action](https://anthropic.skilljar.com/claude-code-in-action) |
| <a id="r4"></a>**R4** | **Introduction to Model Context Protocol** | Academy course | **D2**, D3 | 1 h | On the official prep list. 10 lessons: tools vs resources vs prompts, defining tools, clients, the server inspector | [Course: Introduction to Model Context Protocol](https://anthropic.skilljar.com/introduction-to-model-context-protocol) |
| <a id="r5"></a>**R5** | **Introduction to Agent Skills** | Academy course | **D3** | 1 h | Covers SKILL.md frontmatter (`context: fork`, `allowed-tools`, `argument-hint`). Recommended by the 910 scorer and the AWS Builders guide | [Course: Introduction to Agent Skills](https://anthropic.skilljar.com/introduction-to-agent-skills) |
| <a id="r6"></a>**R6** | **Introduction to subagents** | Academy course | **D1 D5**, D3 | 45 min | Covers subagent context isolation and delegation | [Course: Introduction to subagents](https://academy.claude.com/courses/introduction-to-subagents) |
| <a id="r7"></a>**R7** | **Building effective agents** | Anthropic Engineering blog | **D1**, D2 D4 | 15 min | Workflows vs agents, prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer | [Article: Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) |
| <a id="r8"></a>**R8** | **How we built our multi-agent research system** | Anthropic Engineering blog | **D1 D5**, D2 | 20 min | **Scenario 3 in real life**: coordinator/subagents, delegation prompts, parallel subagents, error compounding, citations | [Article: How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) |
| <a id="r9"></a>**R9** | **Writing effective tools for agents — with agents** | Anthropic Engineering blog | **D2**, D5 | 20 min | Tool descriptions, namespacing, choosing tools, token-efficient and meaningful tool responses, error messages | [Article: Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) |
| <a id="r10"></a>**R10** | **Effective context engineering for AI agents** | Anthropic Engineering blog | **D5**, D1 | 15 min | Compaction, structured note-taking (scratchpads), sub-agent architectures, just-in-time context | [Article: Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) |
| <a id="r18"></a>**R18** | **Tool use with the Messages API** | Academy course | **D2 D4**, D1 | 1.5 h | 9 lessons on the tool-use problems the exam tests: tools Claude picks correctly, strict tool use, parallel tool calls, cost of tool-heavy workflows | [Course: Tool use with the Messages API](https://academy.claude.com/courses/tool-use-with-the-messages-api) |
| <a id="r19"></a>**R19** | **Introduction to evals** | Academy course | **D4 D5** | 1 h | 4 lessons: a minimum viable eval, iterating the prompt before changing the model, evals in CI and production. The method behind the workshops' golden evals | [Course: Introduction to evals](https://academy.claude.com/courses/introduction-to-evals) |
| <a id="r20"></a>**R20** | **Claude Platform 101** | Academy course | **D1**, D2 D3 D5 | 1.5 h | 13 lessons from a first API call to production agents: the agent loop, tool use, skills, MCP, context management | [Course: Claude Platform 101](https://academy.claude.com/courses/claude-platform-101) |

### Tier 2 — Targeted official docs (read only the listed pages)

These fill the precise "knowledge of" bullets that the courses skim. Many exam distractors are invented flags or files, so you need to know the exact names.

| ID | Doc pack | Domains covered | Pages to read (only these) | Time |
|---|---|---|---|---|
| <a id="r11"></a>**R11** | **Claude Code docs** | **D2 D3 D5**, D1 D4 | • [Memory / CLAUDE.md: hierarchy, `@import`, `.claude/rules/` with `paths:`, `/memory`](https://code.claude.com/docs/en/memory)<br>• [Skills: SKILL.md frontmatter, commands merged into skills](https://code.claude.com/docs/en/skills)<br>• [Subagents: built-in Explore, custom subagents](https://code.claude.com/docs/en/sub-agents)<br>• [MCP: scopes, `.mcp.json`, `${VAR}` expansion](https://code.claude.com/docs/en/mcp)<br>• [How Claude Code works: agentic loop, built-in tools](https://code.claude.com/docs/en/how-claude-code-works)<br>• [Headless / CLI: `-p`, `--output-format json`, `--json-schema`](https://code.claude.com/docs/en/headless)<br>• [Best practices: plan mode, verification by a fresh context, `/compact`](https://code.claude.com/docs/en/best-practices)<br>• [Common workflows: `--resume`, plan mode](https://code.claude.com/docs/en/common-workflows)<br>• [Permission modes: plan mode](https://code.claude.com/docs/en/permission-modes)<br>• [GitHub Actions: `@claude`, `claude-code-action`](https://code.claude.com/docs/en/github-actions) | ~3.5 h |
| <a id="r12"></a>**R12** | **Claude Agent SDK docs** | **D1**, D2 D5 | • [Overview: agent loop, built-in tools](https://code.claude.com/docs/en/agent-sdk/overview)<br>• [Custom tools: in-process MCP server, `allowed_tools`, `tools`](https://code.claude.com/docs/en/agent-sdk/custom-tools)<br>• [Subagents: AgentDefinition, tool restriction, parallel spawns](https://code.claude.com/docs/en/agent-sdk/subagents)<br>• [Hooks: PreToolUse / PostToolUse](https://code.claude.com/docs/en/agent-sdk/hooks)<br>• [Sessions: resume, `fork_session`](https://code.claude.com/docs/en/agent-sdk/sessions) | ~2.5 h |
| <a id="r13"></a>**R13** | **Claude API docs** | **D1 D2 D4**, D5 | • [Implement tool use: agentic loop, `tool_choice` auto/any/tool/none](https://platform.claude.com/docs/en/agents-and-tools/tool-use/implement-tool-use)<br>• [Handle tool calls: `tool_result`, `is_error`](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls)<br>• [Structured outputs and strict tool use](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)<br>• [Batch processing: 50% cost, 24 h window, `custom_id`](https://platform.claude.com/docs/en/build-with-claude/batch-processing)<br>• [Prompting best practices: clarity, examples, XML, chaining, long-context ordering](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) | ~3 h |
| <a id="r14"></a>**R14** | **MCP specification** | **D2**, D5 | • [Tools: `isError`, tool result errors vs protocol errors](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)<br>• [Resources](https://modelcontextprotocol.io/specification/2025-11-25/server/resources) | 30 min |

### Optional (only if a domain diagnostic shows a gap)

| ID | Resource | Domains | Time | Use when |
|---|---|---|---|---|
| <a id="r15"></a>**R15** | [GitHub: anthropics/courses (~23k ★) — Prompt engineering interactive tutorial, Real world prompting, Tool use](https://github.com/anthropics/courses) | **D4**, D2 | ~4 h | You score below 70% on D4 |
| <a id="r16"></a>**R16** | [Course: Claude Code 101](https://academy.claude.com/courses/claude-code-101) | **D3** | 1.5 h | You've never used Claude Code day to day |
| <a id="r17"></a>**R17** | [GitHub: Claude cookbooks (agent patterns, context-engineering notebook)](https://github.com/anthropics/claude-cookbooks) | D1 D2 D4 D5 | ~2 h | You want runnable code for the 4 exercises |

### Skip (saves ~20 h)

| Resource | Why skip |
|---|---|
| Claude with Amazon Bedrock / Claude on Google Cloud (8–8.5 h each) | They're on the official prep list but repeat [R2](#r2) on a cloud provider. Cloud-specific configuration is **out of scope** |
| AI Fluency: Framework & Foundations (~4 h) | It's on the official list but is conceptual. Skim the summary only if you have time |
| Claude 101 | It covers the end-user app and assumes no experience. You already have the experience the exam expects |
| MCP: Advanced topics | Transports, sampling and hosting. Deploying or hosting MCP servers is out of scope |

### If you came through the partner learning path

The Claude Architect learning path on the partner academy lists its own courses. Some of them are the
resources above under another name, so you can skip what you've done. (Based on the path page as read
on 2026-12-05, which showed only partly. Courses whose content wasn't visible are marked as such.)

| Path course | Same as, or closest to | Where it helps in the workshops |
|---|---|---|
| Claude Code 101 | [R16](#r16) (optional) | W1 M1, M6, M7 |
| Introduction to Model Context Protocol | [R4](#r4) (Tier 1) | W1 M2, M3b (the in-process MCP server) |
| Introduction to subagents | [R6](#r6) (Tier 1) | W1 M6 (`context: fork`); mainly W2 |
| Claude Platform 101 | [R20](#r20) (Tier 1) | W1 M3a (the agent loop, tool use), M5 (context management), M6 (skills) |
| Claude Platform & Model Foundations | Not listed here; [R20](#r20) and [R2](#r2) are the closest | W1 M3a |
| AI Fluency for Builders | Not listed here (the "AI Fluency" course under *Skip* is a different one) | — |
| Product Foundations · Deployment Architecture · Delivery Methodology | Not listed here; content not visible | Likely closer to the Architect – Professional level |

If you've done the path's MCP and subagents courses, you've covered R4 and R6: go straight to R2, R3 and
the Tier-2 docs. The workshops assume R13 and R12 more than any path course, so read their listed pages
either way.

---

## 4. Question bank and practice resources (free)

| ID | Resource | What you get | Validation | Link |
|---|---|---|---|---|
| <a id="p1"></a>**P1** | Exam Guide sample questions + 4 exercises | 12 official Qs with explanations and 4 hands-on builds | Official | [Exam Guide (certification page)](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716) |
| <a id="p2"></a>**P2** | **Official practice exam** (Skilljar, after access request) | Official practice test with explanations after each answer | Official | [Official practice exam access request](https://anthropic.skilljar.com/claude-certified-architect-foundations-access-request) · [Sample exam (certification page)](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716) |
| <a id="p3"></a>**P3** | **paullarionov/claude-certified-architect** | Study guide (EN/AR and 13 more languages, MD/PDF/EPUB), practical test HTML, Anki decks | **5.1k ★, 1.2k forks**, the most-starred community repo | [GitHub: paullarionov/claude-certified-architect](https://github.com/paullarionov/claude-certified-architect) |
| <a id="p4"></a>**P4** | **ahmdhsn-dev/ccaf-study-guide** | Concept map, **mock-exam trap guide**, **anti-patterns catalog**, API/product FAQ, links to more mocks | Author scored **910/1000** (Jul 2026) | [GitHub: ahmdhsn-dev/ccaf-study-guide](https://github.com/ahmdhsn-dev/ccaf-study-guide) |
| <a id="p5"></a>**P5** | **CyberSkill CCAF practice** | Untimed practice plus a free weekly timed mock (guest quota). Independent, not affiliated with Anthropic | The 910 scorer called it "closest to the real exam". He went from 850 to 950+ before booking | [CyberSkill CCAF practice](https://practice.cyberskill.world/practice/ccaf) |
| <a id="p6"></a>**P6** | **sarveshtalele/claude-architect-exam-guide** | Prompt pack and Claude skill that turn Claude into a practice-question coach, plus a free 10-Q domain diagnostic (third party) | 194 ★ | [GitHub: sarveshtalele/claude-architect-exam-guide](https://github.com/sarveshtalele/claude-architect-exam-guide) |
| <a id="p7"></a>**P7** | **CCAR-F Exam Simulator** (this repo) | Three 60-question tests in the exam's blueprint, a mixed test, practice and exam modes, per-option explanations, and a short practice set per workshop module (`#set=w1-m2` and so on) | Built for this series | [CCAR-F Exam Simulator (online)](https://abou7abiba.github.io/ccar-f-workshops/CCAR-F_Exam_Simulator.html) · [local copy](CCAR-F_Exam_Simulator.html) |

**Avoid:** "real exam questions" or "dumps" sites promoted in comment sections (Certifiedumps, itexamspro and similar). They're unverified and against the exam policy.

---

## 5. Traceability matrix A — Domain × Resource (coverage at a glance)

● = primary coverage · ○ = reinforcing coverage · blank = not relevant

**Tier:** 🟥 **Mandatory core** · 🟦 Tier 2 docs · ⬜ Optional · 🟩 Practice

| Resource | D1 Agentic (27%) | D2 Tools/MCP (18%) | D3 Claude Code (20%) | D4 Prompt/Struct. (20%) | D5 Context/Rel. (15%) |
|---|:-:|:-:|:-:|:-:|:-:|
| 🟥 **[R1 Exam Guide](#r1)** | ● | ● | ● | ● | ● |
| 🟥 **[R2 Building with the Claude API](#r2)** | ● | ● | ○ | ● | ○ |
| 🟥 **[R3 Claude Code in Action](#r3)** | ○ | ○ | ● | | ○ |
| 🟥 **[R4 Intro to MCP](#r4)** | | ● | ○ | | |
| 🟥 **[R5 Intro to Agent Skills](#r5)** | | | ● | | |
| 🟥 **[R6 Intro to subagents](#r6)** | ● | | ○ | | ● |
| 🟥 **[R7 Building effective agents](#r7)** | ● | ○ | | ○ | |
| 🟥 **[R8 Multi-agent research system](#r8)** | ● | ○ | | | ● |
| 🟥 **[R9 Writing tools for agents](#r9)** | | ● | | | ○ |
| 🟥 **[R10 Context engineering](#r10)** | ○ | | | | ● |
| 🟥 **[R18 Tool use with the Messages API](#r18)** | ○ | ● | | ● | |
| 🟥 **[R19 Introduction to evals](#r19)** | | | | ● | ● |
| 🟥 **[R20 Claude Platform 101](#r20)** | ● | ○ | ○ | | ○ |
| *Mandatory core alone ([R1](#r1)–[R10](#r10), [R18](#r18)–[R20](#r20)) covers the domain?* | ✅ | ✅ | ✅ | ✅ | ✅ |
| 🟦 [R11 Claude Code docs pack](#r11) | ○ | ● | ● | ○ | ● |
| 🟦 [R12 Agent SDK docs pack](#r12) | ● | ○ | | | ○ |
| 🟦 [R13 Claude API docs pack](#r13) | ● | ● | | ● | ○ |
| 🟦 [R14 MCP spec (tools/resources)](#r14) | | ● | | | ○ |
| ⬜ [R15 anthropics/courses](#r15) | | ○ | | ● | |
| ⬜ [R16 Claude Code 101](#r16) | | | ● | | |
| ⬜ [R17 Claude cookbooks](#r17) | ○ | ○ | | ○ | ○ |
| 🟩 [P1](#p1)–[P7](#p7) Practice | ● | ● | ● | ● | ● |
| **Domain covered by ≥2 primary sources?** | ✅ | ✅ | ✅ | ✅ | ✅ |

---

## 6. Traceability matrix B — Task statement × Resource

P = primary resource to study · S = secondary/reinforcement · Ex = Exam Guide exercise that drills it. ⚠️ = thin official coverage outside the Exam Guide, so rely on [R1](#r1) + practice ([P2](#p2)–[P5](#p5)).

### Domain 1 — Agentic Architecture & Orchestration (27%)

| Task statement | Primary (P) | Secondary (S) | Drill |
|---|---|---|---|
| 1.1 Agentic loop (`stop_reason` tool_use vs end_turn; no NL/iteration-cap termination) | [R13](#r13) (implement tool use), [R2](#r2) (tool use section) | [R7](#r7), [R12](#r12) overview, [R20](#r20) (the agent loop explained), [R18](#r18) (parallel tool calls) | Ex1 |
| 1.2 Coordinator–subagent (hub-and-spoke, narrow decomposition risk, iterative refinement) | [R8](#r8), [R6](#r6) | [R7](#r7) (orchestrator-workers) | Ex4 |
| 1.3 Subagent invocation (Task tool, explicit context passing, AgentDefinition, parallel spawns) | [R12](#r12) (subagents), [R6](#r6) | [R8](#r8) | Ex4 |
| 1.4 Enforcement & handoff (programmatic gates vs prompts, structured escalation handoff) | [R1](#r1) (Q1 + task bullets), [R12](#r12) (hooks) | [P4](#p4) anti-patterns | Ex1 ⚠️ |
| 1.5 Hooks (PostToolUse normalization, PreToolUse blocking >$500 refunds) | [R12](#r12) (hooks) | [R3](#r3) (hooks) | Ex1 |
| 1.6 Task decomposition (prompt chaining vs dynamic; per-file + cross-file passes) | [R7](#r7), [R13](#r13) (prompt chaining) | [R8](#r8) | Ex4 |
| 1.7 Sessions (`--resume <name>`, `fork_session`, fresh session + summary when stale) | [R12](#r12) (sessions), [R11](#r11) (common workflows) | — | Ex2 |

### Domain 2 — Tool Design & MCP Integration (18%)

| Task statement | Primary (P) | Secondary (S) | Drill |
|---|---|---|---|
| 2.1 Tool descriptions & boundaries (rename/split overlapping tools; keyword-sensitive system prompts) | [R9](#r9) | [R13](#r13) (define tools), [R2](#r2), [R18](#r18) (tools Claude picks) | Ex1 |
| 2.2 Structured MCP errors (`isError`, errorCategory, isRetryable, empty ≠ failure) | [R14](#r14) (tools: isError), [R9](#r9) | [R8](#r8) | Ex1 |
| 2.3 Tool distribution & `tool_choice` (4–5 tools per agent, scoped cross-role tools, auto/any/forced) | [R13](#r13) (tool_choice), [R9](#r9) | [R12](#r12) (subagent tool restrictions) | Ex1, Ex3 |
| 2.4 MCP in Claude Code (`.mcp.json` project vs `~/.claude.json` user, `${VAR}` expansion, resources as catalogs) | [R11](#r11) (MCP), [R4](#r4) | [R3](#r3), [R14](#r14) (resources), [R20](#r20) (MCP) | Ex2 |
| 2.5 Built-in tools (Grep vs Glob, Read/Write fallback when Edit isn't unique, incremental exploration) | [R11](#r11) (how Claude Code works), [R3](#r3) | [R12](#r12) | Ex2 |

### Domain 3 — Claude Code Configuration & Workflows (20%)

| Task statement | Primary (P) | Secondary (S) | Drill |
|---|---|---|---|
| 3.1 CLAUDE.md hierarchy (user/project/directory, `@import`, `.claude/rules/`, `/memory`) | [R11](#r11) (memory) | [R3](#r3) | Ex2 |
| 3.2 Slash commands & skills (`.claude/commands` vs `~/.claude/commands`, `context: fork`, `allowed-tools`, `argument-hint`) | [R11](#r11) (skills), [R5](#r5) | [R3](#r3), [R20](#r20) (skills) | Ex2 |
| 3.3 Path-specific rules (`paths:` globs like `**/*.test.tsx`) | [R11](#r11) (memory → rules) | — | Ex2 |
| 3.4 Plan mode vs direct execution; Explore subagent | [R11](#r11) (best practices, common workflows, sub-agents) | [R3](#r3) | Ex2 |
| 3.5 Iterative refinement (I/O examples, TDD iteration, interview pattern, batch vs sequential fixes) | [R11](#r11) (best practices) | [R13](#r13) (prompting: examples), [R19](#r19) (iterate the prompt) | Ex2 ⚠️ |
| 3.6 CI/CD (`-p`, `--output-format json` + `--json-schema`, independent reviewer instance, CLAUDE.md for CI context) | [R11](#r11) (headless) | [R3](#r3) (GitHub integration) | Ex2 |

### Domain 4 — Prompt Engineering & Structured Output (20%)

| Task statement | Primary (P) | Secondary (S) | Drill |
|---|---|---|---|
| 4.1 Explicit criteria to cut false positives (categorical criteria > "be conservative") | [R13](#r13) (prompting best practices), [R1](#r1) | [R2](#r2) (prompt engineering) | Ex3 ⚠️ |
| 4.2 Few-shot prompting (2–4 targeted examples for ambiguous cases and format) | [R13](#r13) (examples/multishot), [R2](#r2) | [R15](#r15) | Ex3 |
| 4.3 Structured output via tool_use + JSON schema (nullable fields, enum + "other", forced tool) | [R13](#r13) (tool use, structured outputs), [R2](#r2) | [R18](#r18) (strict tool use) | Ex3 |
| 4.4 Validation/retry loops (retry with error feedback; no retry when data is absent; `detected_pattern`) | [R1](#r1), [R2](#r2) (prompt evaluation) | [P4](#p4), [R19](#r19) (minimum viable eval) | Ex3 ⚠️ |
| 4.5 Batch processing (50%, ≤24 h, no SLA, no multi-turn tools, `custom_id`, resubmit failures) | [R13](#r13) (batch processing) | [R1](#r1) (Q11) | Ex3 |
| 4.6 Multi-instance / multi-pass review (independent reviewer > self-review; per-file + integration pass) | [R11](#r11) (best practices: second opinion/fresh context), [R7](#r7) (evaluator-optimizer) | [R1](#r1) (Q12) | Ex3 |

### Domain 5 — Context Management & Reliability (15%)

| Task statement | Primary (P) | Secondary (S) | Drill |
|---|---|---|---|
| 5.1 Preserve critical info (case-facts block, trim tool output, lost-in-the-middle ordering) | [R10](#r10), [R13](#r13) (long-context tips) | [R9](#r9) (token-efficient responses), [R20](#r20) (context management) | Ex1 |
| 5.2 Escalation & ambiguity (explicit criteria + few-shot; honor human requests; policy gaps; ask for IDs on multiple matches) | [R1](#r1) (Q3 + task bullets) | [P4](#p4) trap guide, [R7](#r7) | Ex1 ⚠️ |
| 5.3 Error propagation across agents (structured context, partial results, no silent suppression) | [R8](#r8), [R9](#r9) | [R14](#r14) | Ex4 |
| 5.4 Large-codebase context (scratchpads, subagent delegation, manifests for crash recovery, `/compact`) | [R10](#r10), [R11](#r11) (best practices, sub-agents) | [R6](#r6) | Ex2, Ex4 |
| 5.5 Human review & confidence calibration (stratified sampling, per-type/field accuracy, calibrated thresholds) | [R1](#r1) (Ex3 step 15 + task bullets) | [R2](#r2) (prompt evaluations), [R19](#r19) (evals in production) | Ex3 ⚠️ |
| 5.6 Provenance & uncertainty (claim–source mappings, conflict annotation, dates, content-type rendering) | [R8](#r8) (citations), [R1](#r1) | [R13](#r13) (XML-structured documents) | Ex4 |

**Coverage check:** 30/30 task statements have at least one primary resource. R18–R20 (added 2026-12-06) reinforce 1.1, 2.1, 2.4, 3.2, 3.5, 4.3, 4.4, 5.1 and 5.5. Six (1.4, 3.5, 4.1, 4.4, 5.2, 5.5) are mainly judgment and are defined best by the Exam Guide itself. Drill them with [P2](#p2)–[P5](#p5) and the [P4](#p4) anti-patterns catalog.

---

## 7. Traceability matrix C — Scenario × Resource

| Scenario | Must-read resources | Best practice set | Hands-on |
|---|---|---|---|
| S1 Customer Support Agent | [R1](#r1) (Q1–Q3), [R12](#r12) (hooks), [R9](#r9), [R14](#r14), [R10](#r10), [R18](#r18) | [P2](#p2), [P5](#p5) | Ex1 (Workshop 1) |
| S2 Code Generation with Claude Code | [R11](#r11) (memory, skills, best practices), [R3](#r3), [R5](#r5) | [P2](#p2), [P3](#p3) | Ex2 |
| S3 Multi-Agent Research | **[R8](#r8)**, [R6](#r6), [R12](#r12) (subagents), [R7](#r7) | [P2](#p2), [P5](#p5) | Ex4 |
| S4 Developer Productivity | [R11](#r11) (how Claude Code works, sub-agents, MCP), [R12](#r12), [R4](#r4) | [P3](#p3), [P5](#p5) | Ex2 |
| S5 Claude Code for CI/CD | [R11](#r11) (headless), [R13](#r13) (batch), [R1](#r1) (Q10–Q12), [R19](#r19) (evals in CI) | [P2](#p2), [P4](#p4) | Ex2 + Ex3 |
| S6 Structured Data Extraction | [R13](#r13) (tool use, structured outputs, batch), [R2](#r2) | [P2](#p2), [P3](#p3) | Ex3 |

---

## 8. Minimum study plan (~44 h, 2–3 weeks part-time)

| Step | Activity | Resources | Hours |
|---|---|---|---|
| 0 | **Baseline:** take one mock cold and record the score per domain | [P2](#p2) or [P5](#p5) | 2 |
| 1 | Read the Exam Guide end to end and highlight every task-statement keyword | [R1](#r1) | 1.5 |
| 2 | Core API + agents (D1, D2, D4) | [R2](#r2) (focused), [R20](#r20), [R18](#r18), [R7](#r7), [R8](#r8), [R9](#r9) | 10.5 |
| 3 | Claude Code (D3, D2.4–2.5) | [R3](#r3), [R5](#r5), [R11](#r11) | 5 |
| 4 | Agent SDK + MCP (D1, D2) | [R4](#r4), [R6](#r6), [R12](#r12), [R14](#r14) | 4.5 |
| 5 | Context and reliability (D5) + API specifics (D4) + evals | [R10](#r10), [R13](#r13), [R19](#r19) | 4 |
| 6 | **Build** Exam Guide Ex1–Ex4. Small versions are fine. The hands-on workshops build them, and each workshop module reads its own resources just before you need them, so if you follow the workshops, much of steps 1–5 happens inside them | [R1](#r1), [R17](#r17), workshops | 8–10 |
| 7 | Practice → map each miss to a task statement (Matrix B) → reread the P resource | [P2](#p2)–[P5](#p5), [P7](#p7) | 6–8 |
| 8 | Final pass: reread [R1](#r1) and the [P4](#p4) trap guide and anti-patterns catalog. Book when you score ≥ 85% on mocks | [R1](#r1), [P4](#p4) | 1.5 |

**Recurring "right answer" patterns, from the guide's sample questions:**

- Deterministic rule → **hooks or programmatic gates**, not prompts
- Tool misrouting → **better tool descriptions** first
- Escalation calibration → **explicit criteria + few-shot**, not sentiment or self-confidence scores
- Subagent failure → **structured error context**, not empty success or abort
- Attention dilution → **split into per-file + integration passes**, not a bigger context window
- Blocking workflow → **sync API**. Overnight workflow → **Batches**
- Team-shared config → **project scope** (`.claude/`, `.mcp.json`). Personal → **user scope** (`~/.claude/`)

---

## 9. Paid options (not required, listed for awareness)

Udemy practice-test bundles (for example Jacob Bushong's CCA-F prep, 6.7k+ students), Tutorials Dojo CCAR-F practice exams, Leanpub study guides, Pluralsight and CBT Nuggets paths. The free set above covers every task statement. Buy one only if you want more question volume after you've exhausted [P2](#p2)–[P5](#p5).

---

## Sources

- [Anthropic CCAR-F prep courses page](https://anthropic-partners.skilljar.com/page/claude-certified-architect-foundations-prep-courses). Official list: AI Fluency F&F, Building with the Claude API, Claude on Google Cloud, Claude Code in Action, Claude 101, Claude with Amazon Bedrock, Intro to MCP. The list is as reported in [Claude Certified Architect guide 2026 (pasqualepillitteri.it)](https://pasqualepillitteri.it/en/news/3297/claude-certified-architect-guide-2026-en)
- [Anthropic Academy catalog](https://academy.claude.com/courses)
- [How I scored 910/1000 on CCAF (dev.to)](https://dev.to/ahmdhsn-dev/how-i-scored-9101000-on-ccaf-claude-certification-and-open-sourced-my-last-cheat-sheet-5ae1)
- [The Claude Certified Architect Exam: 5 domains, 6 scenarios (AWS Builders, dev.to)](https://dev.to/aws-builders/the-claude-certified-architect-exam-5-domains-6-scenarios-and-everything-you-need-to-know-4le3)
- [The Claude Certified Architect exam explained by someone who passed it (Udacity)](https://www.udacity.com/blog/the-claude-certified-architect-exam-explained-by-someone-who-passed-it/)
- [Build as Anthropic — CCA-F (Medium, course time estimates)](https://loginov-rocks.medium.com/build-as-anthropic-claude-certified-architect-foundations-cca-f-04fcd371b8c3)
- GitHub: [paullarionov/claude-certified-architect](https://github.com/paullarionov/claude-certified-architect) · [ahmdhsn-dev/ccaf-study-guide](https://github.com/ahmdhsn-dev/ccaf-study-guide) · [sarveshtalele/claude-architect-exam-guide](https://github.com/sarveshtalele/claude-architect-exam-guide) · [anthropics/courses](https://github.com/anthropics/courses)
- Docs: [Claude Code docs](https://code.claude.com/docs) (memory, skills, sub-agents, MCP, headless, best practices, Agent SDK) · [Claude Platform docs](https://platform.claude.com/docs) (tool use, structured outputs, batch processing, prompting) · [MCP specification](https://modelcontextprotocol.io/specification/2025-11-25) (tools, resources)
