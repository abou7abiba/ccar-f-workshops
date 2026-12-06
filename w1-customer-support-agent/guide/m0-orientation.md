# M0 — Orientation: the problem, the repo, and how you'll check your work

| ⏱ 13 min core · 23 min full (📚 6 min reading) | Exercise 1: overview | Task statements: none yet | Scenario **S1** | Domains D1, D2, D5 |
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

### 📚 Learn first (6 min)

Read these before the steps. Articles and docs are timed at 200 words a minute; a refresher is a quick skim of something an earlier module read.

| Resource | Read this part | Why | | Min |
|---|---|---|---|---|
| [R1 · Exam Guide](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716) | Scenario 1 and Exercise 1 | The spec for this workshop | First read | 2 |
| [Architecture page](architecture.md) | Sections 1–2: the runtime and the sequence diagram | How the pieces fit at runtime | First read | 4 |

### 🧰 Files

| File | What to look at |
|---|---|
| [data/policies.md](../data/policies.md) | The 9 policies, POL-1 to POL-9, and where each one is enforced |
| `src/support_agent/policy.py` | Every limit (the $500 cap, the $50 credit, the windows) in one place |
| [guide/test-data.md](test-data.md) | Every customer and order you can use, and what each one tests |
| [evals/golden.yaml](../evals/golden.yaml) | 18 golden conversations: 10 `dev` cases to iterate on, 8 `holdout` cases for the end of M5 |
| `src/support_agent/tools.py` | `get_customer`: the fully worked example every other tool follows |
| `tests/` | One spec file per module |

### 🛠 Steps

**1. Run the setup check (2 min).** If you haven't done the setup in the [README](../README.md#before-you-start), do it now. Then:

```powershell
uv run --no-project python ..\tools\doctor.py                       # no key needed
uv run --no-project python ..\tools\doctor.py --ping --ping-sdk     # once .env has a key
```

Every line should be ✅. Without a key yet, the endpoint lines fail: that's fine, because unit tests
never call the model. A ⚠️ for the GitHub CLI is fine until M7.

<a id="get-your-repo-onto-github"></a>
> **Get your repo onto GitHub (needed in M7, set it up now).** M7 runs a review on a pull request in a
> repository **you own**, with all branches and tags.
>
> - **You forked it:** in your fork's **Actions** tab, click *"I understand my workflows, go ahead and
>   enable them"*. GitHub disables workflows on a new fork until you do. When you forked, you needed to
>   untick *"Copy the main branch only"*; if you didn't, fork again or use the clone path.
> - **You cloned it:** make your own repository and push everything to it:
>
>   ```powershell
>   git remote rename origin upstream
>   gh repo create ccar-f-workshops --private --source . --remote origin --push
>   git push origin --all
>   git push origin --tags
>   ```
>
> Either way, open pull requests **inside your own repository** (branch → your `main`), never into the
> original: secrets aren't passed to pull requests that come from a fork.

**2. Read the problem (5 min).** Read `data/policies.md` and skim `evals/golden.yaml`. For each golden
conversation, **predict** whether the right outcome comes from **code** (a rule that must never break)
or **judgment** (a decision the model makes). Check your answers against the "Enforcement" column of
the policies table, and against each case's `kind:` (`enforced` or `judgment`).

**3. Read the worked example (3 min).** Open `src/support_agent/tools.py` and read `get_customer` from
top to bottom: the `@register` decorator, the description, the JSON schema, and the handler that returns
a dict or raises `ToolError`. Every tool you write in M2 has the same shape. Then skim `run_tool()` at
the bottom: it checks every input against the schema before your handler runs.

**4. See where you start (2 min).**

```powershell
uv run --no-project python ..\tools\progress.py w1
```

Expected: every module ⬜ to do with **0 tests passed**, `0/7 modules complete`. No test is green before
you've done the work, so a green module means you finished it.

**5. ⏩ Extended: talk to the starter (3 min, needs a key).**

```powershell
uv run python -m support_agent.cli --raw
```

Type `omar.haddad@example.com, order 1042. Where is my order?`. The model answers once, and then you
see `(not built yet: TODO(M3): handle response.stop_reason)`: the loop that would run its tool call is
what you write in M3. Type `/quit` to leave.

**6. Find the practice sets (1 min).** Every module ends with **Practise now**, a link to that module's
set of exam-style questions in the CCAR-F Exam Simulator, published on
[GitHub Pages](https://abou7abiba.github.io/ccar-f-workshops/CCAR-F_Exam_Simulator.html). A set runs in
practice mode: the answer and every option's explanation show right after you answer. **Offline**,
use your copy instead:

```powershell
uv run --no-project python ..\tools\practice.py w1-m2   # opens the M2 set from docs/ in your browser
```

Or open `docs/CCAR-F_Exam_Simulator.html` and pick the set under **Workshop sets**.

### ✅ Check

| Check | Expected |
|---|---|
| `uv run python -m pytest -m provided -q` | `34 passed` |
| `uv run python -m support_agent.config` | One line: provider, base URL, credential type (masked) and model |
| You can say, for POL-3 and POL-6, why one lives in code and the other in the prompt | POL-3 moves money and must never break; POL-6's competitor case is a judgment call about a policy gap |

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

Where the Exam Guide and today's product docs differ, **answer as the Exam Guide says**. The full list
is in [Preparation Resources §2](../../docs/preparation-resources.md#deltas);
each difference is explained in the module where you meet it (M3, M6, M7).

### 🆘 Troubleshooting

| Symptom | Fix |
|---|---|
| `doctor.py` says the `solution` branch is missing | `git fetch origin solution:solution`, or re-clone with all branches |
| `Config problem: …` | Follow the message; `.env.example` explains each setting |
| `--ping` works, `--ping-sdk` fails with extra or unknown request fields | Set `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1` in `.env` |
| `uv` isn't found after installing it | Open a new terminal |
| A practice link opens the simulator's home page instead of the set | Your system dropped the `#set=…` part. Use `practice.py`, or pick the set under **Workshop sets** |

**Next:** [M1 Claude Code setup](m1-claude-code-setup.md)
