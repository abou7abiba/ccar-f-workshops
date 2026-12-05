# Workshop 1 — Build a customer support resolution agent with Claude

**Exam scenario:** S1 Customer Support Resolution Agent, guided by Exam Guide **Exercise 1**
**Also practiced:** S2 Code generation with Claude Code · S4 Developer productivity · S5 Claude Code for CI/CD
**Time:** about 3 hours of hands-on work, plus about 2 hours of reading beforehand
**Format:** fully self-paced. There's no facilitator: the tests tell you when a module is done, hints
are folded under each step, and the `solution` branch has the reference for every file.

---

## What you'll build

**Harbor & Pine Home Goods** (fictional) sells furniture online. Its chat support resolves only 52% of
contacts on first touch, escalates 38% of them (many without need), and last quarter it refunded
customers whose identity was never checked. You'll build **"Pine"**, an AI agent that:

- resolves returns, refunds, billing and delivery questions with five MCP tools over a mock backend
- enforces the money and identity rules **in code**, so no prompt can talk it out of them
- escalates to a human only for valid reasons, with a handoff the human can act on without the chat
- handles a message that raises several issues at once

Along the way you'll use Claude Code to build it (S2), write a Claude Code skill that speeds up the
build (S4), and put Claude Code into the CI pipeline to review pull requests (S5).

The goal is a basic slice that works and that you can demo, not a production system.

| Metric (last quarter) | Today | Target |
|---|---|---|
| First-contact resolution | 52% | ≥ 80% on in-scope requests |
| Escalations to humans | 38% | ≤ 20%, only for valid reasons |
| Refunds to unverified callers, or over the limit | 8 | 0 (enforced in code) |

The policies are in [data/policies.md](data/policies.md). The ones that move money or expose data
(P1–P4) are enforced in code; the ones that need judgment (P5–P8) live in the prompt.

**How it works at runtime:** one agent per conversation, built on the Claude Agent SDK, with its
tools in an in-process MCP server and its money rules in a PreToolUse hook. The
[architecture page](guide/architecture.md) has the diagrams, what each file does, and a step-by-step
walkthrough of one request.

---

## Before you start

### 1. Read (about 2 hours)

Do this the day before. Each module also starts with a 2–3 minute targeted read.

| # | Read | Why | Time |
|---|---|---|---|
| 1 | [R1 · Exam Guide](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716): Scenario 1, Exercise 1, task statements 1.1, 1.4, 1.5, 2.1, 2.2, 5.2 | The spec for this workshop | 20 min |
| 2 | [R9 · Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) | M2: tool descriptions and errors | 20 min |
| 3 | [R7 · Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) | M3, M5: the loop and when to use judgment | 15 min |
| 4 | [R13 · Implement tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/implement-tool-use) and [Handle tool calls](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls) | M3: the raw loop | 20 min |
| 5 | [R12 · Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview) and [hooks](https://code.claude.com/docs/en/agent-sdk/hooks) | M3, M4 | 25 min |
| 6 | [R11 · Claude Code memory](https://code.claude.com/docs/en/memory), [skills](https://code.claude.com/docs/en/skills) and [headless mode](https://code.claude.com/docs/en/headless) | M1, M6, M7 | 30 min |

The R-numbers refer to the [Preparation Resources](../docs/preparation-resources.md), where each resource is mapped to the exam domains and task statements.

### 2. Set up (about 15 minutes)

You need: **VS Code** with the Claude Code extension, **Claude Code**, **Git**, **uv**, the
**GitHub CLI** (for M7) and a **Claude Platform API key** with a spend limit set in the
[Claude Console](https://platform.claude.com). uv installs Python for you.

```powershell
# install uv once (Windows). Other platforms: https://docs.astral.sh/uv/getting-started/installation/
winget install --id=astral-sh.uv -e

# from the repository root
git switch -c my-work                       # your own branch, starting from the starter on main
cd w1-customer-support-agent
uv sync                                     # creates .venv with Python 3.12 and every dependency
copy .env.example .env                      # then fill it in: see "Choose your model endpoint" below
uv run --no-project python ..\tools\doctor.py --ping --ping-sdk
uv run python -m pytest -m provided -q      # expect: all passed
```

**Choose your model endpoint** in `.env` (it's gitignored, so your credentials never reach GitHub):

| You use | Set in `.env` |
|---|---|
| Anthropic's API (default) | `ANTHROPIC_API_KEY`, and optionally `CLAUDE_MODEL` |
| Your own endpoint, e.g. an LLM gateway | `ANTHROPIC_BASE_URL`, **one** credential (`ANTHROPIC_API_KEY` for an x-api-key header, or `ANTHROPIC_AUTH_TOKEN` for a bearer token), and `CLAUDE_MODEL` (the model name your endpoint serves) |

Setting `ANTHROPIC_BASE_URL` is enough to switch to your own endpoint; `LLM_PROVIDER` (`anthropic`
or `custom`) only needs to be set if you want to be explicit. Your endpoint must speak the Anthropic
Messages API and serve Claude models. Then check it:

```powershell
uv run python -m support_agent.config --ping        # one-token request: URL, credential and model name
uv run python -m support_agent.config --ping-sdk    # one short turn through the Agent SDK (needed from M3b)
```

If `--ping` works but `--ping-sdk` fails with an error about extra or unknown request fields, set
`CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1` in `.env`. Gateway tips are in the comments of `.env.example`.

Open **this folder** (`w1-customer-support-agent`) in VS Code, not the repository root, so that its
`.claude/` settings, rules and skills are the ones Claude Code uses.

> **Cost:** unit tests never call the model. Only the golden evals and the chat CLI do. Running every
> golden conversation a few times costs a few dollars with the default model. Set a spend limit in the
> Console anyway.

---

## Modules

| Module | You build | Exercise 1 step | Scenario | Time |
|---|---|---|---|---|
| [M0 Orientation](guide/m0-orientation.md) | Nothing yet: understand the problem, the repo and how to check your work | — | S1 | 15 min |
| [M1 Claude Code setup](guide/m1-claude-code-setup.md) | Project CLAUDE.md and path-scoped rules; explore the code in plan mode | — | **S2** | 20 min |
| [M2 Tools and errors](guide/m2-tools-and-errors.md) | Four MCP tools with clear descriptions and structured errors | 1, 3 | S1 | 30 min |
| [M3 The agentic loop](guide/m3-agentic-loop.md) | The `stop_reason` loop by hand, then the same agent on the Agent SDK | 2 | S1 | 25 min |
| [M4 Enforcement in code](guide/m4-enforcement-in-code.md) | The identity gate and the $500 refund hook | 4 | S1 | 20 min |
| [M5 Judgment and context](guide/m5-judgment-and-context.md) | Escalation criteria, few-shot examples, multi-issue handling, case facts | 5 | S1 | 20 min |
| [M6 A productivity skill](guide/m6-productivity-skill.md) | A `/new-tool` Claude Code skill, then a sixth tool built with it | — | **S4** | 15 min |
| [M7 CI/CD with Claude Code](guide/m7-ci-cd.md) | A `claude -p` structured PR review, and `@claude` on GitHub | — | **S5** | 20 min |
| [Wrap-up](guide/wrap-up.md) | Definition-of-done checklist and a 10-question self-check | — | All | 10 min |

Check where you are at any time, from this folder:

```powershell
uv run --no-project python ..\tools\progress.py w1
```

---

## How to test your agent

Every module's **✅ Check** uses three levels:

| Level | Proves | Command | Calls the model |
|---|---|---|---|
| 1. Unit tests (the module's spec) | Your code does what the module asked | `uv run python -m pytest -m m4 -q` | No |
| 2. Golden conversations | The whole agent behaves correctly on 10 realistic requests | `uv run python evals/run_evals.py` (`--only G3,G4`, `-v` for replies, `--engine raw` for your M3a loop) | Yes |
| 3. Chat in the CLI | It works for a person, over several turns | `uv run python -m support_agent.cli` (`/facts`, `/reset`, `/quit`) | Yes |

All the test data is provided: customers, orders, policies, the golden conversations and a fixed
"today". The [test data cheat sheet](guide/test-data.md) lists every identity and order you can use,
and what each one tests.

## How to get unstuck

Each module's test file (`tests/test_m4_enforcement.py` for M4, and so on) fails when you start the
module and passes when you've finished it.

The `solution` branch holds the reference implementation, and there's a tag after every module.

| To | Run |
|---|---|
| Compare one of your files with the reference | `git diff solution -- src/support_agent/hooks.py` |
| Replace one file with the reference | `git restore --source=solution -- src/support_agent/hooks.py` |
| Start a file over from the starter | `git restore --source=main -- src/support_agent/hooks.py` |
| Skip ahead: everything done up to the end of M4 | `git switch -c catch-up-m4 w1-m4` |

If a module takes more than about 10 minutes longer than its time box, take the reference for that
module and move on. Understanding the next module matters more than finishing this one by hand.

---

## Definition of done

- [ ] `uv run python -m pytest -q` passes (all modules)
- [ ] At least 6 of the 10 golden conversations pass: `uv run python evals/run_evals.py`
- [ ] The tool `get_return_label` was generated with your `/new-tool` skill
- [ ] A pull request on GitHub received a structured review from Claude
- [ ] You scored at least 7/10 on the [wrap-up self-check](guide/wrap-up.md)
