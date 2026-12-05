# CCAR-F hands-on workshops

Self-paced developer workshops for the **Claude Certified Architect – Foundations** exam. Each workshop
builds a small, working slice of a realistic system with the Claude Agent SDK, Claude Code and GitHub,
and practises the exam's task statements along the way. Together, the three workshops cover all five
exam domains and all 30 task statements.

| Workshop | Exam scenario | You build | Status |
|---|---|---|---|
| [W1 · Customer support agent](w1-customer-support-agent/README.md) | S1 (+ S2, S4, S5) | "Pine", a support agent with MCP tools, a refund-limit hook, escalation and a Claude Code CI review | Available |
| W2 · Multi-agent research | S3 | A coordinator with research subagents producing a cited brief | Planned |
| W3 · Structured data extraction | S6 | An extraction pipeline with schemas, validation and batch processing | Planned |

The [series overview](docs/series-overview.md) maps every task statement to the workshop that practises it.

---

## Getting started

**1. Get the repository with all its branches.** Fork it, or clone it:

```powershell
git clone <this repository's URL> ccar-f-workshops
cd ccar-f-workshops
git fetch origin solution:solution        # only needed if your copy shows no solution branch
git fetch --tags
```

If you use GitHub's **Use this template** button, tick **Include all branches**: the reference solution
lives on its own branch.

**2. Install the tools.** VS Code with the Claude Code extension, Claude Code, Git, the GitHub CLI and
[uv](https://docs.astral.sh/uv/getting-started/installation/) (which installs Python for you):

```powershell
winget install --id=astral-sh.uv -e
```

**3. Start a workshop.** Open its folder (not the repository root) in VS Code and follow its README:
[Workshop 1](w1-customer-support-agent/README.md).

**4. Check your setup** at any time:

```powershell
uv run --no-project python tools/doctor.py --ping --ping-sdk
```

---

## How the repository works

| Branch or tag | Holds |
|---|---|
| `main` | The starter for every workshop: working plumbing, `TODO(Mx)` sections for you to complete, tests that define each module, and the guides |
| `solution` | The complete reference implementation |
| `w1-m1` … `w1-m7` | Checkpoints: the reference state at the end of each Workshop 1 module |

Work on your own branch (`git switch -c my-work`), compare a file with the reference
(`git diff solution -- <file>`), take the reference for one file (`git restore --source=solution -- <file>`),
or jump ahead (`git switch -c catch-up-m4 w1-m4`). Each workshop's README explains these in context.

```text
ccar-f-workshops/
├── README.md                   this page
├── CLAUDE.md                   shared instructions Claude Code loads in every workshop
├── docs/
│   ├── series-overview.md      the three workshops and the task-statement coverage
│   ├── preparation-resources.md   the study resources the guides refer to (R1…R17, P1…P7)
│   ├── CCAR-F_Exam_Simulator.html practice tests in the exam's format; open it in a browser
│   └── maintainers.md          how the branches and checkpoints are maintained
├── tools/
│   ├── doctor.py               setup checker (tools, branches, environments, model endpoint)
│   ├── progress.py             which modules you've finished
│   └── retag.py                maintainers only
├── .github/workflows/          CI for each workshop (w1-*.yml), filtered to its own folder
└── w1-customer-support-agent/  Workshop 1: its own src/, tests/, guide/, pyproject.toml and .claude/
```

## Model access

Every workshop reads its model settings from a `.env` file in the workshop folder (never committed).
Use either an Anthropic API key, or your own endpoint that speaks the Anthropic Messages API and serves
Claude models (`ANTHROPIC_BASE_URL` plus a credential). Unit tests never call a model, so you can do
most of the work before you have a key. Each workshop's README has the details.

## Exam Guide

Download the current Exam Guide from the
[certification page](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716).
It isn't included here, so you always get the latest version.
