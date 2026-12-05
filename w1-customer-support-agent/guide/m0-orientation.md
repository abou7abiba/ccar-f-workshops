# M0 — Orientation: the problem, the repo, and how you'll check your work

| ⏱ 15 min | Exercise 1: overview | Task statements: none yet | Scenario **S1** | Domains D1, D2, D5 |
|---|---|---|---|---|

### 🎯 Objective

Understand what you're building and why, find your way around the repo, and run every kind of
check once, so the rest of the workshop is about the skills, not the tooling.

### 💡 Why this matters

The exam's Scenario 1 describes exactly this agent: a support agent built on the Agent SDK with
`get_customer`, `lookup_order`, `process_refund` and `escalate_to_human`, aiming for 80%+
first-contact resolution while knowing when to hand off. Every module of this workshop practises one
part of that scenario, and Exam Guide **Exercise 1** gives the order: tools, loop, errors, hooks,
multi-concern requests.

### 📚 Learn first (≈ 3 min)

| Resource | Read this part | Why |
|---|---|---|
| [R1 · Exam Guide](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716) | "Scenario 1: Customer Support Resolution Agent" and "Exercise 1" | The spec for this workshop |
| [Architecture page](architecture.md) | Section 1 (the runtime) and the sequence diagram | How the pieces fit at runtime |

### 🧰 Files

| File | What to look at |
|---|---|
| [data/policies.md](../data/policies.md) | The 9 policies. P1–P4 are enforced in code; P5–P8 need judgment |
| [guide/test-data.md](test-data.md) | Every customer and order you can use, and what each one tests |
| [evals/golden.yaml](../evals/golden.yaml) | The 10 golden conversations and what "correct" means for each |
| `src/support_agent/tools.py` | `get_customer`: the fully worked example every other tool follows |
| `tests/` | One spec file per module |

### 🛠 Steps

**1. Run the setup check (2 min).** If you haven't done the setup in the [README](../README.md#before-you-start), do it now. Then:

```powershell
uv run --no-project python ..\tools\doctor.py --ping --ping-sdk
```

Every line should be ✅. A ⚠️ for the GitHub CLI is fine until M7.

**2. Read the problem (5 min).** Read `data/policies.md` and skim `evals/golden.yaml`. For each golden
conversation, decide whether the right outcome comes from **code** (a rule that must never break) or
**judgment** (a decision the model makes). Check your answers against the "Enforcement" column of the
policies table.

**3. Read the worked example (3 min).** Open `src/support_agent/tools.py` and read `get_customer` from
top to bottom: the `@register` decorator, the description, the JSON schema, and the handler that returns
a dict or raises `ToolError`. Every tool you write in M2 has the same shape.

**4. See where you start (2 min).**

```powershell
uv run --no-project python ..\tools\progress.py w1
```

Expected: every module ⬜ to do, `0/7 modules complete`. A few tests already pass on the starter
(for example the shared CLAUDE.md check in M1); a module is done only when all of its tests pass.

**5. Talk to the starter (3 min).** The starter can already verify a customer, but nothing else works yet:

```powershell
uv run python -m support_agent.cli --raw
```

Type `omar.haddad@example.com, order 1042. Where is my order?`. The raw loop isn't written yet, so
expect a reply that stops after the first step: you'll build that loop in M3. Type `/quit` to leave.

### ✅ Check

| Check | Expected |
|---|---|
| `uv run python -m pytest -m provided -q` | `17 passed` |
| `uv run python -m support_agent.config` | One line: provider, base URL, credential type (masked) and model |
| You can say, for P3 and P6, why one lives in code and the other in the prompt | P3 moves money and must never break; P6 is a judgment call about a policy gap |

### 🔍 Compare with the solution

Nothing to compare yet. Remember these commands for later (run them in this folder):

```powershell
git diff solution -- src/support_agent/hooks.py              # compare one file with the reference
git restore --source=solution -- src/support_agent/hooks.py  # take the reference for one file
git switch -c catch-up-m4 w1-m4                              # jump to the end of module 4
```

### 🧠 Exam lens

The exam's scenarios are written from the architect's point of view: what to build, where a rule
belongs, which fix is the most effective. Keep asking that question in every module.
**Guide vs current docs** (answer as the Exam Guide says):

- The Agent SDK runs the agentic loop for you; you'll still build the `stop_reason` loop by hand in M3a.
- Current docs describe skill `allowed-tools` as pre-approving tools.
- Forced `tool_choice` isn't supported on some of the newest models.

### 🆘 Troubleshooting

| Symptom | Fix |
|---|---|
| `doctor.py` says the `solution` branch is missing | `git fetch origin solution:solution`, or re-clone with all branches |
| `Config problem: …` | Follow the message; `.env.example` explains each setting |
| `--ping` works, `--ping-sdk` fails with extra or unknown request fields | Set `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1` in `.env` |
| `uv` isn't found after installing it | Open a new terminal |

**Next:** [M1 Claude Code setup](m1-claude-code-setup.md)
