# CCAR-F Developer Workshops — Series Overview

**Goal:** three hands-on workshops that, taken together, give a developer practical experience with **every task statement** in the Claude Certified Architect – Foundations exam. Each workshop builds a basic but working slice of a realistic system, using the same tools you'd use at work: Claude Agent SDK, Claude Code in VS Code, Claude Platform and GitHub.

---

## 1. The three workshops

All three are set in the same fictional company, **Harbor & Pine Home Goods**, so the business context carries over and developers spend their time on new skills rather than new domains.

| | Workshop 1 | Workshop 2 | Workshop 3 |
|---|---|---|---|
| **Folder** | [`w1-customer-support-agent/`](../w1-customer-support-agent/README.md) | `w2-multi-agent-research/` (planned) | `w3-structured-data-extraction/` (planned) |
| **Primary scenario** | S1 Customer Support Resolution Agent | S3 Multi-Agent Research System | S6 Structured Data Extraction |
| **Exam Guide exercise** | Exercise 1 (tools, loop, errors, hooks, multi-concern) | Exercise 4 (coordinator, subagents, context passing, error propagation, provenance) | Exercise 3 (schemas, validation/retry, batch, human review) |
| **Business problem (draft)** | Support chat resolves only 52% of contacts on first touch; refunds break policy | The merchandising team needs sourced market and supplier briefs in hours, not weeks | Supplier invoices and product spec sheets are keyed in by hand; errors reach the catalog |
| **What gets built** | Support agent "Pine": 5 MCP tools, PreToolUse hook, escalation handoff | Coordinator + search / analysis / synthesis subagents producing a cited brief | Extraction pipeline: tool_use + JSON schema, validation-retry loop, Message Batches run, review queue |
| **S2 track: Claude Code builds it** | CLAUDE.md, path rules, plan mode | Explore subagent, `/compact`, resume and fork sessions | TDD iteration and input/output examples to refine extraction prompts |
| **S4 track: productivity tool** | `/new-tool` skill (`context: fork`) | Research skill + custom subagent definitions | Schema-and-fixture generator skill |
| **S5 track: CI/CD** | `claude -p --json-schema` PR review + `@claude` Action | Scheduled research job with structured output in Actions | Extraction accuracy eval + independent reviewer pass in CI |
| **Duration** | 3 h + 2 h pre-work | 3 h + pre-work (TBC) | 3 h + pre-work (TBC) |

---

## 2. The shared approach (template for every workshop)

Each workshop is planned and built the same way:

1. **Business problem.** Company context, metrics today vs target, and requirements or policies, each marked **code-enforced** or **judgment**.
2. **Golden set.** 8–10 acceptance cases that define "done" and are checked on behavior, not wording.
3. **Modules.** Each module ties to an Exam Guide exercise step and specific task statements.
4. **Guide modules in one template:** 🎯 Objective · 📚 Learn first (linked to [Preparation Resources](preparation-resources.md)) · 🧰 Files · 🛠 Steps (with Claude Code prompts) · ✅ Check · 🔍 Compare with the solution · 🧠 Exam lens (linked simulator questions) · 🆘 Troubleshooting · ➕ Stretch. see Workshop 1.
5. **Starter and solution on Git branches.** `main` holds the starter (plumbing, `TODO(Mx)` stubs, tests as the spec); `solution` holds the reference, one commit per module, with checkpoint tags `wN-m1` … `wN-mK`.
6. **Extension tracks.** S2 (Claude Code builds it), S4 (a productivity tool that speeds up this build), S5 (CI/CD with Claude Code).
7. **Wrap-up.** A definition-of-done checklist plus a 10-question quiz drawn from the [CCAR-F Exam Simulator](CCAR-F_Exam_Simulator.html) bank for that scenario.

**Shared conventions:**

- **Monorepo.** One repository, one self-contained folder per workshop with its own `src/`, tests, `pyproject.toml`, `CLAUDE.md` and `.claude/`. Students open one workshop folder at a time in VS Code. A short root `CLAUDE.md` holds the shared rules.
- **Python 3.12 with uv.** `uv sync` once per workshop, then `uv run …`. Each workshop commits its `uv.lock`.
- **Fully self-paced.** No facilitator: each module has a "Why this matters" section, layered hints, a time box and a test-based self-check. `tools/doctor.py` checks the setup and `tools/progress.py` shows module status.
- **Git workflow.** Students work on their own branch from `main`, compare with `solution`, and jump ahead with the checkpoint tags.
- **CI.** GitHub reads workflows only from the root `.github/workflows/`, so each workshop's workflow files are prefixed (`w1-ci.yml`) and filtered to that workshop's folder.
- **Diagrams.** Architecture and component views as SVG (arch-diagram-svg skill); sequence diagrams in Mermaid; folder structures as plain-text trees. 
- **Links.** Guides link straight to each web page, labeled with its R-number; a copy of the Preparation Resources lives in the repo's `docs/`.
- Windows-friendly commands. No API key needed for unit tests; secrets only in `.env` (gitignored) and GitHub repository secrets.

---

## 3. Coverage of the 30 task statements

**P** = primary practice (a module is built around it) · **R** = reinforced. Every task statement has at least one **P**.

| Task statement | W1 S1 | W2 S3 | W3 S6 |
|---|---|---|---|
| 1.1 Agentic loop (`stop_reason`) | **P** | R | |
| 1.2 Coordinator–subagent pattern | | **P** | |
| 1.3 Subagent invocation and context passing | | **P** | |
| 1.4 Enforcement and handoff | **P** | | |
| 1.5 Hooks | **P** | | R |
| 1.6 Task decomposition | R | **P** | R |
| 1.7 Sessions (resume, fork) | R | **P** | |
| 2.1 Tool descriptions and boundaries | **P** | R | |
| 2.2 Structured MCP errors | **P** | R | |
| 2.3 Tool distribution and `tool_choice` | **P** | R | **P** |
| 2.4 MCP in Claude Code (`.mcp.json`, `${VAR}`) | | **P** | |
| 2.5 Built-in tools (Grep, Glob, Read/Edit) | R | **P** | |
| 3.1 CLAUDE.md hierarchy | **P** | R | R |
| 3.2 Skills and commands | **P** | R | R |
| 3.3 Path-specific rules | **P** | | R |
| 3.4 Plan mode and Explore subagent | **P** | R | |
| 3.5 Iterative refinement (TDD, I/O examples) | R | | **P** |
| 3.6 CI/CD (`-p`, `--output-format json`, `--json-schema`) | **P** | R | R |
| 4.1 Explicit criteria | R | | **P** |
| 4.2 Few-shot prompting | R | | **P** |
| 4.3 Structured output via tool_use + schema | R | | **P** |
| 4.4 Validation and retry loops | | | **P** |
| 4.5 Batch processing | | | **P** |
| 4.6 Multi-instance and multi-pass review | R | | **P** |
| 5.1 Preserving critical information | **P** | R | |
| 5.2 Escalation and ambiguity | **P** | | |
| 5.3 Error propagation across agents | R | **P** | |
| 5.4 Large-context management | | **P** | |
| 5.5 Human review and confidence calibration | | | **P** |
| 5.6 Provenance and uncertainty | | **P** | R |

**By domain:**

| Domain | Weight | Task statements | Primary in W1 / W2 / W3 |
|---|---|---|---|
| D1 Agentic architecture | 27% | 7 | 3 / 4 / 0 |
| D2 Tools and MCP | 18% | 5 | 3 / 2 / 1 |
| D3 Claude Code | 20% | 6 | 5 / 0 / 1 |
| D4 Prompts and structured output | 20% | 6 | 0 / 0 / 6 |
| D5 Context and reliability | 15% | 6 | 2 / 3 / 1 |

All 4 Exam Guide exercises are covered: Exercise 1 in W1, Exercise 4 in W2 and Exercise 3 in W3. Exercise 2 (Claude Code configuration) runs through the S2/S4/S5 tracks of all three, led by W1.

---

## 4. Status

Workshop 1 is available. Workshops 2 and 3 are planned and will follow the same structure.
