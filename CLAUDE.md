# CCAR-F hands-on workshops (shared instructions)

This monorepo holds self-paced workshops for the Claude Certified Architect – Foundations exam.
Each `w*-*/` folder is a self-contained Python project with its own CLAUDE.md, `.claude/` folder,
`pyproject.toml` and `uv.lock`. Open one workshop folder at a time.

- Python 3.12, managed with `uv`. Run everything through `uv run` (never pip install into the system).
- Windows-first: commands in docs are PowerShell; keep scripts cross-platform (no bash-only syntax).
- Learners are working on the `main` branch's TODOs. When asked to help, explain and guide; don't
  paste the reference solution from the `solution` branch unless the learner asks for it.
- Never print, log or commit API keys. Secrets live in `.env` (gitignored) or GitHub secrets.
