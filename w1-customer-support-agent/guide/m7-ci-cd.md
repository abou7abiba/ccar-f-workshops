# M7 — CI/CD with Claude Code

| ⏱ 20 min | Exercise 1: — | Task statements **3.6**, **4.1**, **4.3**, **4.6** | Scenario **S5** Claude Code for CI/CD | Domains **D3**, **D4** |
|---|---|---|---|---|

### 🎯 Objective

Put Claude Code into the pipeline of your repository on GitHub:

- **M7a (15 min):** a pull-request review that runs Claude Code **non-interactively** (`claude -p`),
  with explicit review criteria and **structured JSON output** that a script turns into a PR comment
- **M7b (5 min):** `@claude` in PR and issue comments, with the official GitHub Action

### 💡 Why this matters

In CI nobody can answer a prompt, so Claude Code runs with `-p` (print mode): one prompt in, one result
out. `--output-format json` wraps the result in a machine-readable envelope, and `--json-schema` makes
the result itself follow your schema, so a script can post findings without parsing prose. Review
quality depends on **explicit criteria**: "report only these five categories, never style" produces far
fewer false positives than "review this carefully". And a reviewer that **didn't write the code** (a
fresh Claude instance) catches more than the author reviewing itself.

### 📚 Learn first (≈ 3 min)

| Resource | Read this part | Why |
|---|---|---|
| [R11 · Run Claude Code programmatically (headless)](https://code.claude.com/docs/en/headless) | `-p`, `--output-format json`, structured output with `--json-schema` | M7a's command |
| [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions) | Setup, and the `@claude` workflow | M7b |

### 🧰 Files

| File | Status | You will |
|---|---|---|
| `ci/review_prompt.md` | `TODO(M7)` criteria | Write the review criteria |
| `../.github/workflows/w1-claude-review.yml` | The `claude -p` step is a `TODO(M7)` | Write the command |
| `ci/review_schema.json` | Provided | The findings schema your prompt must match |
| `ci/post_review.py` | Provided | Turns the JSON into a PR comment; fails the check on `request_changes` |
| `ci/claude-mention.yml.example` | Provided | Copy it to enable `@claude` (M7b) |
| `../.github/workflows/w1-ci.yml` | Provided | Unit tests + a 3-case golden smoke eval on your branches and PRs |
| `tests/test_m7_ci.py` | Provided (the spec) | Make it green |

### 🛠 Steps

**M7a — a structured PR review**

**1. Write the review criteria (5 min).** In `ci/review_prompt.md`, list the **only** five categories to
report, the same as the schema's enum: `bug`, `policy_enforcement_gap`, `security`, `error_handling`,
`test_gap`, each with one concrete example from this project. Then what **not** to report, how to pick
a severity and a verdict, and that an empty list is a valid answer.

<details><summary>Hint: a good policy_enforcement_gap example</summary>

"A new tool that acts on an order without calling `_require_verified_for_order()`, or a money tool
missing from `MONEY_TOOLS` and the hook matcher."
</details>

**2. Write the review command (5 min).** In `w1-claude-review.yml`, replace the `TODO(M7)` step body.
The diff arrives on stdin; the output goes to `/tmp/review.json`.

<details><summary>Hint: the command</summary>

```bash
git diff "origin/${{ github.base_ref }}...HEAD" -- . > /tmp/pr.diff
claude -p "$(cat ci/review_prompt.md)" \
  --output-format json \
  --json-schema "$(cat ci/review_schema.json)" \
  --allowedTools "Read,Grep,Glob" \
  --max-turns 10 \
  --model "$CLAUDE_MODEL" \
  < /tmp/pr.diff > /tmp/review.json
```

Read-only tools only: a reviewer never edits code.
</details>

```powershell
uv run python -m pytest -m m7 -k "review" -q
```

**3. Try the review locally (3 min).** Claude Code uses the same `.env` names, so this works with your
endpoint too. In Git Bash or WSL, from this folder:

```bash
git diff main -- . | claude -p "$(cat ci/review_prompt.md)" --output-format json \
  --json-schema "$(cat ci/review_schema.json)" --allowedTools "Read,Grep,Glob" --max-turns 10 > review.json
uv run python ci/post_review.py review.json        # prints the comment instead of posting it
```

**4. Run it on GitHub (5 min, needs your repo on GitHub).**

1. Push your branch to your GitHub repository.
2. Add the repository **secret** `ANTHROPIC_API_KEY` (or `ANTHROPIC_AUTH_TOKEN`). If you use your own
   endpoint, also add the repository **variables** `ANTHROPIC_BASE_URL` and `CLAUDE_MODEL`. GitHub's
   hosted runners can only reach endpoints on the public internet.
3. Make a branch that adds a tool which touches an order **without** the identity gate, and open a PR
   into your `my-work` branch.
4. Expect two checks: `w1 · tests and smoke eval` and `w1 · Claude PR review`. The review should post a
   `policy_enforcement_gap` finding and fail the check with `request_changes`.

**M7b — `@claude` on GitHub**

**5. Enable mentions (5 min).** In Claude Code, run `/install-github-app` (it installs the Claude GitHub
App and can add the secret), then:

```powershell
copy ci\claude-mention.yml.example ..\.github\workflows\w1-claude-mention.yml
```

Commit, push, and comment `@claude explain what check_money_action does` on your PR.

### ✅ Check

**1. Unit tests**

```powershell
uv run python -m pytest -m m7 -q        # expect: 4 passed
uv run python -m pytest -q              # the whole workshop: everything green
```

**2. Golden conversations:** in CI, the smoke eval runs G1, G3 and G4 on each push to your branches.

**3. On GitHub:** a PR with a structured Claude review comment, and a reply to an `@claude` mention.

### 🔍 Compare with the solution

```powershell
git diff solution -- ci/review_prompt.md ../.github/workflows/w1-claude-review.yml
```

### 🧠 Exam lens

**The traps:** running `claude` without `-p` in CI (it waits for input); parsing free text instead of
using `--json-schema`; vague criteria that flood PRs with style comments; having the same session that
wrote the code review it; giving a reviewer write tools.

**Practise now** in the CCAR-F Exam Simulator (`docs/CCAR-F_Exam_Simulator.html`, Scenario S5):

| Question | Topic |
|---|---|
| T1-S5-01 | Non-interactive mode |
| T3-S5-02 | Correct CLI flags |
| T2-S5-02 | json envelope vs schema-conformant output |
| T1-S5-05 | Explicit criteria vs vague instructions |
| T3-S5-05 | Protecting trust from noisy categories |
| T1-S5-04 | Independent review instance |
| T2-S5-04 | Why self-review underperforms |

### 🆘 Troubleshooting

| Symptom | Fix |
|---|---|
| `No structured_output in review.json` | The run failed or hit `--max-turns`; read the `result` field in the file |
| The review job can't reach your endpoint | Hosted runners need a public endpoint; use a self-hosted runner otherwise |
| The smoke eval is skipped | No `ANTHROPIC_API_KEY` or `ANTHROPIC_AUTH_TOKEN` secret is set |
| CI doesn't run on `main` | On purpose: `main` holds the unfinished starter. CI runs on your branches and PRs |

**Checkpoint:** stuck? `git switch -c catch-up-m7 w1-m7`.
**Next:** [Wrap-up](wrap-up.md)
