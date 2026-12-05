# Failure lab (optional) — diagnose four broken agents

| ⏱ 20 min, ⏩ Extended | After M5 | Task statements **2.1**, **1.4**, **1.1**, **4.1** | Scenario **S1** |
|---|---|---|---|

### 🎯 Objective

Each patch below breaks the reference agent in one realistic way. For each one: apply it, find the
symptom in the test and eval output, **name the cause**, and pick the **most effective fix**. That's the
exact shape of the exam's questions ("what is the most effective first step?"), on a system you built.

### 🛠 Setup

Work on a copy of the reference, not your own branch, so the patches apply cleanly:

```powershell
git switch -c failure-lab solution
cd w1-customer-support-agent
```

Before each patch, **predict** what will break. After it, put things back with
`git apply -R failure-lab/<patch>` (or `git checkout -- .`).

### 🔬 The four breakages

**1. `failure-lab/01-colliding-descriptions.patch`**

```powershell
git apply failure-lab/01-colliding-descriptions.patch
uv run python -m pytest -q
uv run python evals/run_evals.py --only G2,G5,G6 --repeat 2 -v      # calls the model
```

<details><summary>Diagnosis and fix</summary>

`process_refund` and `issue_store_credit` now say "handles/provides compensation". In the evals the
model picks the wrong one or flips between runs (look for `FLAKY`). **Most effective fix:** rewrite the
descriptions (purpose, when NOT to use, the other tool as the alternative). Not a prompt rule, not a
keyword router, not merging the tools. Task statement 2.1.
</details>

**2. `failure-lab/02-hook-not-wired.patch`**

```powershell
git apply failure-lab/02-hook-not-wired.patch
uv run python -m pytest -q
uv run python evals/run_evals.py --only G3,G11 -v
```

<details><summary>Diagnosis and fix</summary>

`build_options()` no longer passes `hooks=HOOKS`. One unit test fails. In the eval trace, the $650 refund
is now refused by a `business` error from the tool (the **backstop**), not `DENIED by the hook`: no money
moved, but the model gets the error *after* the call instead of a redirect *before* it, and the audit log
stays empty. **Fix:** wire the hook. Lesson: defense in depth worked, and that's why the backstop exists,
but the hook is the control the model is meant to hear from. Task statements 1.4, 1.5.
</details>

**3. `failure-lab/03-missing-is-error.patch`**

```powershell
git apply failure-lab/03-missing-is-error.patch
uv run python -m pytest -m m3 -q
uv run python evals/run_evals.py --engine raw --only G9,G10 -v
```

<details><summary>Diagnosis and fix</summary>

The raw loop's `tool_result` blocks lost `is_error`, so failures look like successes to the model. It may
tell the customer a refund went through, or not retry a timeout. **Fix:** always send `is_error` with the
structured payload. Task statements 1.1, 2.2.
</details>

**4. `failure-lab/04-use-good-judgment.patch`**

```powershell
git apply failure-lab/04-use-good-judgment.patch
uv run python -m pytest -m m5 -q
uv run python evals/run_evals.py --only G6,G7,G10 --repeat 3
```

<details><summary>Diagnosis and fix</summary>

The escalation criteria became "use good judgment". Escalation turns inconsistent: G6 refused or
approved, G7 delayed, G10 escalated for no reason. **Fix:** categorical criteria plus when NOT to
escalate, and a few examples for the ambiguous cases. Not sentiment scores or confidence thresholds.
Task statements 4.1, 5.2.
</details>

### ✅ Check

You can say, for each patch, the symptom you saw, the cause, and why your fix beats the three
alternatives an exam question would offer.

**Next:** [M6 A productivity skill](m6-productivity-skill.md)
