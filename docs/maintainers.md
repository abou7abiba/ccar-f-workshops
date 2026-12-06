# Maintainers: updating the starter, the solution and the checkpoints

The repository keeps the starter and the reference solution on two branches:

| Ref | Holds |
|---|---|
| `main` | The starter for every workshop (plumbing, `TODO(Mx)` stubs, tests as the spec) and all guides |
| `solution` | `main` plus one commit per module with the reference code, in module order |
| `w1-m1` … `w1-m7` | Tags on `solution`, one after each Workshop 1 module (students catch up from these) |

## The reference is the source of truth

Change the **reference** (the `solution` tree) first. The starter and every checkpoint are then
**derived** from it by `tools/build_variants.py`, using `tools/variants/w1/spec.py`: for a checkpoint
after module N, it replaces everything that belongs to a later module with that module's stub. So the
starter can't drift from the reference, and every module starts at 0 passed.

| To change | Edit |
|---|---|
| Reference code, tests, data, guides | The `solution` tree |
| A stub (what the learner sees before a module) | Its entry in `tools/variants/w1/spec.py` |
| A whole-file template (CLAUDE.md, rules, skill, review prompt, review workflow) | `tools/variants/w1/files/<same path>` |
| Which module a file appears in | `REMOVED_UNTIL` in `spec.py` |

Rules for stubs (from the review, P0-3): a handler stub raises `NotImplementedError`; guidance lives in
comments and docstrings, never inside strings the tests read; a function that earlier modules call on
their way (the gate, normalization, case facts) is a pass-through instead.

## Publishing updates now that the repository is public (since 2026-12-06)

People have cloned `main` and `solution`, so their history must not be rewritten. For a change that doesn't
touch the starter or the module code (guides, docs, tools, CI, the site):

```bash
git switch main          # commit the change here, then:
git switch solution && git merge --no-ff main -m "Merge main: <what changed>"
uv run --no-project python tools/retag.py w1 --check   # the tags don't move; they keep their own docs
git push origin main solution                           # no force
```

Learners read the guides and docs from `main`, so it doesn't matter that a checkpoint tag keeps older docs.
Keep the reference tree used by `build_variants.py` in step (it's the tip of `solution` after the merge), so
`build_variants.py --check` still passes. Rebuild the branches and move the tags (next section) only when a
module's code changes, and announce it, because it needs a force-push.

## Rebuild the branches and tags (only when module code changes)

```bash
git worktree add ../ref solution                       # the reference tree
uv run --no-project python tools/build_variants.py w1 --from ../ref --check
# main: stage 0 (the starter). Commit it on main:
uv run --no-project python tools/build_variants.py w1 --from ../ref --stage 0 --to ../stage0
#   copy ../stage0 over a checkout of main (keep .git), commit "w1: <what changed>"
# solution: main + one commit per module, each one the next stage:
#   for N in 1..7: build --stage N, copy it over, commit "w1-mN: <title>"
uv run --no-project python tools/retag.py w1          # moves w1-m1 … w1-m7 to the matching commits
uv run --no-project python tools/retag.py w1 --check  # verifies tests at every checkpoint (see below)
git push origin main
git push origin solution --force-with-lease
git push origin --tags --force
```

`--check` of `build_variants.py` builds every stage, checks that every Python file parses, and that the
last stage is byte-for-byte the reference.

## What `retag.py --check` verifies

- On `main`: every module's tests at **0 passed** (no test is green before the learner does the work).
- At each `w1-mN` commit: the tests of modules 1…N pass, and later modules don't.
- Each `w1-mN` tag points at its `w1-mN:` commit.

It runs the unit tests only, so it needs no API key. The `checkpoints` job in `w1-ci.yml` runs it on
every push to `solution`.

## Reading plans ("Learn first")

Each module's "📚 Learn first" section, the time in its header row, and the W1 README's time table and
reading index are generated from `w1-customer-support-agent/guide/reading-plan.yaml`:

```bash
uv run --project w1-customer-support-agent python tools/check_reading.py w1 --write   # regenerate
uv run --project w1-customer-support-agent python tools/check_reading.py w1           # check (also in CI)
```

The check fails if a task statement a module practises doesn't have its resources from
`preparation-resources.md` §6 read by then, or if a generated part is out of date. Times: articles and docs
by word count at 200 words a minute; Academy courses at the Academy's stated time divided by its lessons
(academy.claude.com/courses), shown apart from the module time. Re-measure the word counts when a page
changes a lot, and update `courses:` when the Academy changes a course.

## The progress tracker

`docs/CCAR-F_Progress_Tracker.html` is built from `tools/tracker/template.html` (resources, task statements,
scenarios) plus each live workshop's `reading-plan.yaml` and the simulator's workshop sets (modules, their
scenario, exercise steps, task statements, build and reading minutes, set sizes). Change the template or the
plan, then rebuild:

```bash
uv run --project w1-customer-support-agent python tools/tracker/build_tracker.py            # docs/ copy
uv run --project w1-customer-support-agent python tools/tracker/build_tracker.py --check    # also in CI
uv run --project w1-customer-support-agent python tools/tracker/build_tracker.py --variant drive --out <folder>/CCAR-F_Progress_Tracker.html
```

The `drive` variant links the Exam Guide PDF, the sample exam and the Preparation Resources as local files next
to the page; the `docs/` copy links them on the web. When W2 or W3 goes live, move it from the planned list in
`build_tracker.py` to a live entry with its `folder`. Progress is kept in the browser (`localStorage` key
`ccarf-tracker-v1`), so new items don't reset anyone's ticks.

## The exam simulator

`docs/CCAR-F_Exam_Simulator.html` is built from the question bank (kept outside this repository, in the
course's Drive folder `questions-bank/`), which holds the questions, `refs.json`, `sets.json` (the
workshop practice sets) and `tools/sim_template.html`. Rebuild the published copy with:

```bash
python tools/build.py <repo>/docs/CCAR-F_Exam_Simulator.html \
  --guide-url "https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716"
```

`--guide-url` points the Exam Guide reference at the certification page, because the PDF isn't
published with the page. To add a set for a new module, add it to `sets.json`, rebuild, and link it as
`…/CCAR-F_Exam_Simulator.html#set=<name>`. Links: `#set=<name>`, `#set=<ID>,<ID>,…`, `#q=<ID>`.

## Publishing

- **GitHub Pages** (https://abou7abiba.github.io/ccar-f-workshops/) is built by
  `.github/workflows/pages.yml` on every push to `main` that touches the docs, a README, the guides or
  `tools/site/`; Settings → Pages → Source is **GitHub Actions**. The workflow runs
  `tools/site/build_site.py`, which renders the root README, each workshop's README and `guide/*.md`, and the
  Markdown docs in `docs/` as pages (a link to code goes to the file on GitHub), copies `docs/` (start page,
  simulator, tracker) next to them, and fails on a broken link or `#anchor`. The Markdown stays the only
  source: don't commit `_site/`. Try it locally:

  ```bash
  uv run tools/site/build_site.py
  uv run --no-project python -m http.server -d _site 8000    # then open http://127.0.0.1:8000
  ```

- The start page is `docs/index.html`, built by `tools/site/build_index.py` from the reading plans and the
  simulator's sets (CI runs it with `--check`). In the repo it links the guides on GitHub; the site build
  points those links at the rendered pages. The guides link the simulator as
  `https://abou7abiba.github.io/ccar-f-workshops/CCAR-F_Exam_Simulator.html#set=…`, which the site build
  makes relative.
- Keep `.env` out of every commit (it's in `.gitignore`); credentials live only in local `.env` files
  and in repository secrets.
- When students copy the repository with "Use this template", they must tick **Include all branches**.
  Forks and clones get everything.

## Verification checklist (review item P1-8)

Things the unit tests can't check. Each row gets a date and a result when it's run.

| # | Check | How | Result |
|---|---|---|---|
| 1 | Golden evals on the reference, 3 runs: `dev` and `holdout` | `uv run python evals/run_evals.py --set all --repeat 3` on `solution` with a real key; record the enforced and judgment rates | ⬜ not run yet (needs a model key) |
| 2 | Golden evals on the raw loop | Same, with `--engine raw` | ⬜ not run yet (needs a model key) |
| 3 | How the SDK orders PreToolUse hooks and tool execution when one response has several `tool_use` blocks | Ask for two refunds in one message ($400 + $250 on order 1043) and read `-v`'s trace. The backstop holds either way | ⬜ not run yet (needs a model key) |
| 4 | M7's local review in PowerShell 7.3+ on Windows, with output redirected to a file | Follow M7 step 3 in PowerShell | ⬜ not run yet (needs Windows and a key) |
| 5 | Emoji and arrows in `doctor.py`, `progress.py` and `run_evals.py` output redirected to a file on Windows | `... > out.txt`, then open it | ✅ 2026-12-06: all three set UTF-8 output themselves; checked redirected on Linux, Windows still to confirm |
| 6 | Exercise 1 step wording and the task statements against the current Exam Guide | Download the guide from the certification page and compare with `preparation-resources.md` §6 | ⬜ needs the Skilljar login |
| 7 | The full partner learning-path page | Read it and complete the crosswalk in `preparation-resources.md` | ⬜ needs the Skilljar login |
| 8 | Unit tests and checkpoints | `retag.py w1 --check` | ✅ 2026-12-06: main 0 passed in every module; each tag green up to its module |
| 9 | The review's policy probes | `uv run python review/repro_policy_gaps.py` on `solution` | ✅ 2026-12-06: 0 gaps |
| 10 | Simulator deep links and sets | Open `#set=w1-m2`, `#q=T1-S1-05`, a bad link, and the picker, in a browser | ✅ 2026-12-06: headless Chrome, no console errors |
