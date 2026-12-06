# M1 — Set up Claude Code for this project

| ⏱ 41 min core · 54 min full (📚 24 min reading) | Exercise 1: — | Task statements **3.1**, **3.3**, **3.4**, **3.5** | Scenario **S2** Code generation with Claude Code | Domain **D3** (20%) |
|---|---|---|---|---|

### 🎯 Objective

Give Claude Code the project knowledge it needs to help you well for the rest of the workshop: a
project `CLAUDE.md`, two path-scoped rules, and a first look at the code with the Explore subagent
and plan mode.

### 💡 Why this matters

Claude Code combines instructions from several levels, and the exam asks which level each kind of
instruction belongs in:

| Level | File | Who gets it | When it loads |
|---|---|---|---|
| User | `~/.claude/CLAUDE.md` | Only you, in every project | At launch |
| Project | `CLAUDE.md` (or `.claude/CLAUDE.md`) in the folder you start in **and every parent folder above it** | Everyone, through git | At launch |
| Local | `CLAUDE.local.md` | Only you, in this project (gitignored) | At launch |
| Subfolder | `CLAUDE.md` in a folder below where you started | Everyone | **On demand**, when Claude reads files in that folder |
| Imports | `@path/to/file` inside any of these | Same as the file that imports it | With that file |
| Path rule | `.claude/rules/*.md` with a `paths:` list | Everyone | Only when Claude works on matching files |

This repo already has a short shared `CLAUDE.md` at the root, and you'll write the workshop's own. Path
rules keep tool-writing guidance out of the context when you're editing tests, and the reverse.

### 📚 Learn first (24 min)

Read these before the steps. Articles and docs are timed at 200 words a minute; a refresher is a quick skim of something an earlier module read.

| Resource | Read this part | Why | | Min |
|---|---|---|---|---|
| [R1 · Exam Guide](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716) | Task statements 3.1, 3.3, 3.4, 3.5 and sample question 6 | What the exam asks about CLAUDE.md, rules and plan mode | First read | 5 |
| [R11 · Claude Code docs](https://code.claude.com/docs/en/memory) | Memory: where CLAUDE.md files go, how they load, rules in .claude/rules/, /memory | Which file loads when | First read | 9 |
| [R11 · Claude Code docs](https://code.claude.com/docs/en/best-practices) | Best practices: Keep CLAUDE.md short; Scope rules to one part of the codebase | What goes in CLAUDE.md and what goes in a rule | First read | 3 |
| [R11 · Claude Code docs](https://code.claude.com/docs/en/permission-modes) | Permission modes: Analyze before you edit with plan mode; Review and approve a plan | When to plan first and when to just do it | First read | 4 |
| [R11 · Claude Code docs](https://code.claude.com/docs/en/sub-agents) | Subagents: Built-in subagents (Explore) | Exploring without filling your main context | First read | 3 |

**Courses, if you haven't done them** (+20 min at the Academy's times; not part of the module time):

- [R3 · Claude Code in Action](https://anthropic.skilljar.com/claude-code-in-action): “Steering Long Sessions”, “A CLAUDE.md That Follows”, “Permission Modes”. The same ideas, as short lessons. 20 min

**⏩ Extended** (full path, +3 min):

- [R11 · Claude Code docs](https://code.claude.com/docs/en/memory): Memory: Import additional files. For the @import stretch. 3 min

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
uv run python -m pytest -m m1 -q        # expect: 3 failed (0 passed)
```

**2. Explore two ways: the Explore subagent, then plan mode (7 min).** In VS Code, open the Claude Code
panel. First ask for the **Explore** subagent by name:

```text
Use the Explore subagent to find every TODO(Mx) stub in this project and the test file that checks
each one. Give me a table: module, file, function, test. Don't change anything.
```

Explore runs in **its own context window** and hands back only its summary. Run `/context` and note how
little of your main context it used. Then switch to **plan mode** (Shift+Tab until it shows plan mode),
which reads and reasons in your **main** conversation but changes nothing, and ask:

```text
Explain how a customer message flows through this agent, from the CLI to a tool and back.
Don't change anything.
```

Compare both answers with the [architecture page](architecture.md). **Which one kept your main context
clean?** Explore did: use it for broad searches whose details you don't need afterwards, and plan mode
when you want the reasoning in front of you before a change. Both are the task-shape the exam calls
"explore before you change": read-only, open-ended, many files.

**3. Write the project CLAUDE.md (6 min).** Fill in the five sections of `CLAUDE.md`. Ask Claude Code
to draft it, then edit the draft yourself: keep only what Claude would otherwise get wrong.

```text
Fill in the TODO(M1) sections of CLAUDE.md for this project. Use data/policies.md, pyproject.toml,
src/support_agent/tools.py and hooks.py as sources. Keep it short. The Commands section must use
"uv run python -m pytest". Don't touch any other file.
```

<details><summary>💡 Nudge</summary>

Read `tests/test_m1_claude_code.py`: it names the five headings and one command it expects.
</details>
<details><summary>🧩 Shape</summary>

- **Project:** 2–3 sentences. What Pine does, the tools, where the policies live.
- **Commands:** install, all unit tests, one module's tests (`-m m4`), the golden evals, the CLI.
- **Conventions:** how tools are registered, how errors are returned, tests as the spec.
- **Enforced in code:** which policy, which function, which file.
- **Never:** two or three hard rules.
</details>
<details><summary>✅ Answer</summary>

- **Enforced in code:** POL-1 in `_require_verified_for_order()` (tools.py); POL-3/POL-4 in
  `check_money_action()` (hooks.py), with `_money_backstop()` in the tools; POL-5/6/9 limits in the tools,
  checked against the ledger.
- **Never:** secrets in code or logs, customer data across cases, weakening a test to make it pass.
- The rest: `git diff solution -- CLAUDE.md`.
</details>

**4. Write two path-scoped rules (5 min).** Edit `.claude/rules/tools.md` and `.claude/rules/tests.md`.
Each starts with YAML frontmatter whose `paths:` list says which files it applies to.

<details><summary>💡 Nudge</summary>

R11 memory page, "path-specific rules": the frontmatter key is `paths`, a list of globs.
</details>
<details><summary>🧩 Shape</summary>

```yaml
---
paths:
  - "<a glob for the tool files>"
---
# Writing support tools
- <rule>
```
</details>
<details><summary>✅ Answer</summary>

```yaml
---
paths:
  - "src/support_agent/tools*.py"
---
```

and `tests/**/*.py` for the tests rule. The bullets: `git diff solution -- .claude/rules/`.
</details>

**5. Check what loaded (2 min).** In Claude Code, run `/memory`. You should see both CLAUDE.md files
(root and workshop). Then open `src/support_agent/tools.py` and ask *"Which rules apply to this file?"*;
the tools rule should be mentioned, and the tests rule shouldn't.

**6. Watch a subfolder CLAUDE.md load on demand (3 min).** Create `src/support_agent/CLAUDE.md` with one
line: `Code in this package never prints customer data.` Run `/memory`: it isn't loaded yet. Ask Claude
*"Read src/support_agent/state.py and summarize it"*, then run `/memory` (or `/context`) again: now it
is, because Claude worked in that folder. Delete the file afterwards, or keep it if you like the rule.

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
expecting a subfolder `CLAUDE.md` to be there at launch (it loads when Claude works in that folder);
one huge CLAUDE.md for rules that only matter for some files (use path rules or `@imports`); using plan
mode for a one-line fix, or skipping it for a large, unclear change; exploring a big codebase in the main
conversation when the Explore subagent would keep your context clean.

**Practise now**: ▶ [Open the M1 practice set (12 questions)](https://abou7abiba.github.io/ccar-f-workshops/CCAR-F_Exam_Simulator.html#set=w1-m1) · offline: `uv run --no-project python ..\tools\practice.py w1-m1`, or open your [local copy](../../docs/CCAR-F_Exam_Simulator.html#set=w1-m1) and pick **W1-M1** under Workshop sets

### 🆘 Troubleshooting

| Symptom | Fix |
|---|---|
| `/memory` doesn't show the workshop CLAUDE.md | Open this folder (not the repo root) in VS Code, or start `claude` from this folder |
| The test says "scope the rule" | `paths:` must be a YAML list of glob strings in quotes |
| The tests rule loads while editing tools | Its glob is too wide: use `tests/**/*.py` |

### ➕ Stretch

⏩ Extended: add `@data/policies.md` to your CLAUDE.md as an import instead of summarizing the policies, then decide
which is better for this project and why (context size vs always-current).

**Checkpoint:** stuck? `git restore --source=solution -- CLAUDE.md .claude/rules/` and continue.
**Next:** [M2 Tools and structured errors](m2-tools-and-errors.md)
