# M1 — Set up Claude Code for this project

| ⏱ 20 min | Exercise 1: — | Task statements **3.1**, **3.3**, **3.4**, **3.5** | Scenario **S2** Code generation with Claude Code | Domain **D3** (20%) |
|---|---|---|---|---|

### 🎯 Objective

Give Claude Code the project knowledge it needs to help you well for the rest of the workshop: a
project `CLAUDE.md`, two path-scoped rules, and a first look at the code in plan mode.

### 💡 Why this matters

Claude Code reads `CLAUDE.md` files from your working folder up to the repository root, so this repo
already has a short shared `CLAUDE.md` at the root, and you'll write the workshop's own. Rules in
`.claude/rules/` with a `paths:` list load **only** when Claude works on matching files, which keeps
tool-writing guidance out of the context when you're editing tests, and the reverse. The exam asks
where each kind of instruction belongs (user, project, directory, path rule, skill) and why.

### 📚 Learn first (≈ 3 min)

| Resource | Read this part | Why |
|---|---|---|
| [R11 · Claude Code memory](https://code.claude.com/docs/en/memory) | The memory locations, and path-specific rules | Which file loads when |
| [R11 · Best practices](https://code.claude.com/docs/en/best-practices) | "Keep CLAUDE.md short" and "Scope rules to one part of the codebase" | What goes in CLAUDE.md and what goes in a rule |
| [R11 · Plan mode](https://code.claude.com/docs/en/permission-modes) | "Analyze before you edit with plan mode" | When to plan first and when to just do it |

### 🧰 Files

| File | Status | You will |
|---|---|---|
| `CLAUDE.md` (this folder) | `TODO(M1)` headings | Write it |
| `.claude/rules/tools.md` | `TODO(M1)` | Scope it to the tool files and write the rules |
| `.claude/rules/tests.md` | `TODO(M1)` | Scope it to the test files and write the rules |
| `../CLAUDE.md` (repo root) | Provided | Read it: it loads in every workshop |
| `tests/test_m1_claude_code.py` | Provided (the spec) | Make it green |

### 🛠 Steps

**1. Read the spec (1 min).**

```powershell
uv run python -m pytest -m m1 -q        # expect: 3 failed, 1 passed (the shared root CLAUDE.md is already fine)
```

**2. Explore in plan mode (5 min).** In VS Code, open the Claude Code panel and switch to **plan mode**
(Shift+Tab until it shows plan mode). Plan mode reads and reasons but changes nothing. Ask:

```text
Explore this project and explain how a customer message flows through it: which files are
provided, which ones have TODO(Mx) stubs, and which tests define each module. Don't change anything.
```

Compare its answer with the [architecture page](architecture.md). This is the task-shape the exam calls
"explore before you change": read-only, open-ended, many files.

**3. Write the project CLAUDE.md (6 min).** Fill in the five sections of `CLAUDE.md`. Ask Claude Code
to draft it, then edit the draft yourself: keep only what Claude would otherwise get wrong.

```text
Fill in the TODO(M1) sections of CLAUDE.md for this project. Use data/policies.md, pyproject.toml,
src/support_agent/tools.py and hooks.py as sources. Keep it short. The Commands section must use
"uv run python -m pytest". Don't touch any other file.
```

<details><summary>Hint: what belongs in each section</summary>

- **Project:** 2–3 sentences. What Pine does, the tools, where the policies live.
- **Commands:** install, all unit tests, one module's tests (`-m m4`), the golden evals, the CLI.
- **Conventions:** how tools are registered (`@register`), how errors are returned (`ToolError` with a category), tests as the spec.
- **Enforced in code:** P1 in `_require_verified_for_order()` (tools.py), P3/P4 in `check_money_action()` (hooks.py).
- **Never:** secrets, customer data across cases, weakening a test to make it pass.
</details>

**4. Write two path-scoped rules (5 min).** Edit `.claude/rules/tools.md` and `.claude/rules/tests.md`.
Each starts with YAML frontmatter whose `paths:` list says which files it applies to.

<details><summary>Hint: the frontmatter shape</summary>

```yaml
---
paths:
  - "src/support_agent/tools*.py"
---
```
</details>

**5. Check what loaded (2 min).** In Claude Code, run `/memory`. You should see both CLAUDE.md files
(root and workshop). Then open `src/support_agent/tools.py` and ask *"Which rules apply to this file?"*;
the tools rule should be mentioned, and the tests rule shouldn't.

### ✅ Check

**1. Unit tests**

```powershell
uv run python -m pytest -m m1 -q        # expect: 4 passed
```

**2. Golden conversations:** none yet. M1 changes how Claude Code helps *you*, not how Pine behaves.

**3. Try it in Claude Code:** ask *"How do I run only the M4 tests?"*. The answer should come straight
from your Commands section (`uv run python -m pytest -m m4 -q`).

### 🔍 Compare with the solution

```powershell
git diff solution -- CLAUDE.md .claude/rules/
```

Notice how short the reference is. Instructions Claude would follow anyway are left out.

### 🧠 Exam lens

**The traps:** putting team rules in your personal `~/.claude/CLAUDE.md` (teammates never get them);
one huge CLAUDE.md for rules that only matter for some files (use path rules); using plan mode for a
one-line fix, or skipping it for a large, unclear change.

**Practise now** in the CCAR-F Exam Simulator (`docs/CCAR-F_Exam_Simulator.html`, Scenario S2):

| Question | Topic |
|---|---|
| T1-S2-01 | Project vs user CLAUDE.md |
| T3-S2-01 | Diagnosing inconsistent instructions |
| T2-S2-03 | Path rules to reduce irrelevant context |
| T3-S2-03 | Path rule syntax |
| T1-S2-04 | Plan mode for large migrations |
| T2-S2-04 | Direct execution for scoped fixes |

### 🆘 Troubleshooting

| Symptom | Fix |
|---|---|
| `/memory` doesn't show the workshop CLAUDE.md | Open this folder (not the repo root) in VS Code, or start `claude` from this folder |
| The test says "scope the rule" | `paths:` must be a YAML list of glob strings in quotes |
| The tests rule loads while editing tools | Its glob is too wide: use `tests/**/*.py` |

### ➕ Stretch

Add `@data/policies.md` to your CLAUDE.md as an import instead of summarizing the policies, then decide
which is better for this project and why (context size vs always-current).

**Checkpoint:** stuck? `git restore --source=solution -- CLAUDE.md .claude/rules/` and continue.
**Next:** [M2 Tools and structured errors](m2-tools-and-errors.md)
