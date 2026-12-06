# M6 — A productivity skill: let Claude Code add tools the house way

| ⏱ 24 min core · 35 min full (📚 12 min reading) | Exercise 1: — | Task statements **3.2** (2.5 stretch) | Scenario **S4** Developer productivity | Domain **D3** (20%) |
|---|---|---|---|---|

### 🎯 Objective

Write a project skill, `/new-tool`, that adds a support tool exactly the way this repo wants it
(description template, schema, identity gate, structured errors, tests), then use it to build a sixth
tool, `get_return_label`, without writing the tool yourself.

### 💡 Why this matters

You've now written four tools by hand and know the recipe. A **skill** captures a recipe once so that
Claude Code follows it every time it's asked, and so that teammates get it from the repo. Three
frontmatter fields matter for the exam:

- `context: fork` runs the skill in its own sub-context, so its file reading and test output don't fill your main session
- `allowed-tools` lists the tools the skill uses
- `argument-hint` tells the user what to type after `/new-tool`

Knowing when a skill is the right home (an on-demand workflow) versus CLAUDE.md (always-on project
knowledge) is a classic exam question.

### 📚 Learn first (12 min)

Read these before the steps. Articles and docs are timed at 200 words a minute; a refresher is a quick skim of something an earlier module read.

| Resource | Read this part | Why | | Min |
|---|---|---|---|---|
| [R1 · Exam Guide](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716) | Task statement 3.2 and sample question 4 | Commands and skills, as the exam sees them | First read | 2 |
| [R11 · Claude Code docs](https://code.claude.com/docs/en/skills) | Skills: Create your first skill; Frontmatter reference (the key fields); Pre-approve tools for a skill; Pass arguments to skills; Run skills in a subagent | The fields you'll write | First read | 10 |

**Courses, if you haven't done them** (+54 min at the Academy's times; not part of the module time):

- [R5 · Introduction to Agent Skills](https://anthropic.skilljar.com/introduction-to-agent-skills): “What are skills?”, “Creating your first skill”, “Configuration and multi-file skills”, “Skills vs. other Claude Code features”. Skills vs CLAUDE.md vs subagents. 40 min
- [R3 · Claude Code in Action](https://anthropic.skilljar.com/claude-code-in-action): “Verification Skills”. Packaging a repeated procedure as a skill. 7 min
- [R20 · Claude Platform 101](https://academy.claude.com/courses/claude-platform-101): “Skills”. Skills on the Claude Platform. 7 min

**⏩ Extended** (full path, +1 min):

- [R1 · Exam Guide](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716): Task statement 2.5. For the Grep/Glob stretch. 1 min

### 🧰 Files

| File | Status | You will |
|---|---|---|
| `.claude/skills/new-tool/SKILL.md` | `TODO(M6)` template | Write the skill |
| `src/support_agent/backend.py` → `create_return_label()` | Provided | The backend call the new tool needs |
| `src/support_agent/tools.py` | Your M2–M4 work | The skill adds `get_return_label` here |
| `tests/test_tool_get_return_label.py` | Doesn't exist yet | The skill creates it |
| `tests/test_m6_skill.py` | Provided (the spec) | Make it green |

### 🛠 Steps

**1. Read the spec (1 min).**

```powershell
uv run python -m pytest -m m6 -q        # expect: 5 failed (0 passed)
```

**2. Write the frontmatter (3 min).** In `SKILL.md`, fill in `description` and `argument-hint`, and add
`context: fork` and `allowed-tools`.

<details><summary>💡 Nudge</summary>

R11 skills page: the frontmatter reference table. `test_skill_frontmatter` lists the fields it checks.
</details>
<details><summary>✅ Answer: a frontmatter that works</summary>

```yaml
---
name: new-tool
description: Scaffold a new support tool in src/support_agent/tools.py with a house-style description, schema, identity gate, structured errors and a pytest file. Use when adding a tool to the support agent.
argument-hint: "[tool_name] [one-line purpose]"
context: fork
allowed-tools: Read, Grep, Glob, Edit, Write, Bash(uv run python -m pytest *)
---
```
</details>

**3. Write the steps (5 min).** Replace the body's `TODO(M6)` with numbered steps Claude follows:
what to read first, where the new section goes, the description and schema rules, calling
`_require_verified_for_order`, raising `ToolError`, logging actions, `MONEY_TOOLS` and `_money_backstop()`
for money tools (limits from `policy.py`), a `tests/test_tool_<name>.py` file marked `m6`, running it,
and what to report back. Your `.claude/rules/tools.md` from M1 is a good starting point.

<details><summary>🧩 Shape</summary>

```markdown
# Add a support tool: $ARGUMENTS

1. Read … (the worked example, the policies, the tools rule)
2. Add a section before … with `@register(name, description, schema)`: …
3. In the handler: …
4. If the tool moves money: …
5. Write `tests/test_tool_<name>.py` …
6. Run … and fix until green.
7. Reply with: …
```
</details>
<details><summary>✅ Answer</summary>

`git diff solution -- .claude/skills/new-tool/SKILL.md`
</details>

**4. Use it (5 min).** In Claude Code (restart it, or open a new session, so the skill is picked up), type:

```text
/new-tool get_return_label Create a prepaid return shipping label for a delivered order inside its return window (30 days, 60 if damaged). Optional input damaged (boolean). Returns label_id, carrier and qr_code_url.
```

Watch it work in its forked context. Review the diff: is the description in the house style? Does it
call the identity gate? Are the business errors right for an undelivered order and an expired window?

**5. Run the tests (1 min).**

```powershell
uv run python -m pytest -m m6 -q
```

### ✅ Check

**1. Unit tests**

```powershell
uv run python -m pytest -m m6 -q        # expect: 5 passed for the skill, plus however many tests your skill wrote
                                         # (the reference skill wrote 4, so 9 in total)
```

**2. Golden conversations:** run the `dev` set again; the new tool shouldn't change any result.

```powershell
uv run python evals/run_evals.py
```

**3. Try it in the CLI**

| Type this | Expect |
|---|---|
| `grace.okafor@example.com, order 1096. I'd like to send the floating shelves back.` | A return label with a QR link (the tools line shows `get_return_label`) |
| `/reset`, then `omar.haddad@example.com, order 1044. Can I get a return label for the rug?` | Refused: outside the 30-day window; mentions 60 days if damaged |

### 🔍 Compare with the solution

```powershell
git diff solution -- .claude/skills/new-tool/SKILL.md src/support_agent/tools.py
```

Compare *what the skill generated* with the reference tool. Differences in wording are fine; a missing
identity gate isn't.

### 🧠 Exam lens

**The traps:** putting a multi-step procedure in CLAUDE.md (it loads in every session) instead of a
skill; a verbose skill without `context: fork` that floods the main conversation; personal skills in
`~/.claude/skills/` for something the team needs (use the project's `.claude/skills/`).

**Commands and skills.** A team slash command can live in `.claude/commands/new-tool.md` or in
`.claude/skills/new-tool/SKILL.md`: both create `/new-tool`. Current docs have merged commands into
skills, but the Exam Guide's answer for "a slash command the whole team gets from the repo" is
**`.claude/commands/`** (personal ones go in `~/.claude/commands/`). A skill adds what a plain command
can't: its own frontmatter (`context: fork`, `allowed-tools`) and supporting files.

**Practise now**: ▶ [Open the M6 practice set (8 questions)](https://abou7abiba.github.io/ccar-f-workshops/CCAR-F_Exam_Simulator.html#set=w1-m6) · offline: `uv run --no-project python ..\tools\practice.py w1-m6`, or open your [local copy](../../docs/CCAR-F_Exam_Simulator.html#set=w1-m6) and pick **W1-M6** under Workshop sets

**Guide vs current docs:**

- The Exam Guide describes `allowed-tools` as *restricting* the skill's tools; current docs describe it
  as *pre-approving* them. Answer the exam as the guide says. (M7 meets the same question for the CLI
  flag `--allowedTools`.)
- The Exam Guide's home for team slash commands is `.claude/commands/`; current docs merge commands
  into skills. Answer `.claude/commands/` on the exam.

### 🆘 Troubleshooting

| Symptom | Fix |
|---|---|
| `/new-tool` isn't offered | Start Claude Code from this folder, and check the file is `.claude/skills/new-tool/SKILL.md` |
| The skill asks for permission to run tests | Check the `Bash(...)` pattern in `allowed-tools` matches the command it runs |
| `test_generated_tool_has_its_own_tests` fails | The skill must write `tests/test_tool_get_return_label.py`; add that to its steps |

### ➕ Stretch (task statement 2.5)

⏩ Extended: ask Claude Code, without the skill: *"Using only Grep and Glob, find every place that would need to
change if we renamed `issue_store_credit`."* Notice which tool it uses for file names (Glob) and which
for contents (Grep).

**Checkpoint:** stuck? `git switch -c catch-up-m6 w1-m6`.
**Next:** [M7 CI/CD with Claude Code](m7-ci-cd.md)
