# Implementation plan for the review's action plan

**Source:** [01-action-plan.md](01-action-plan.md) (every P0–P3 item) and the findings it maps ([05-traceability.md](05-traceability.md)).
**Status of each item** is recorded in two places: the **Status** column below, and a **Status / How addressed**
line added under each item in `01-action-plan.md` (the P3 rows have a status column there).

## Decisions

| # | Question | Decision | Decided by |
|---|---|---|---|
| D1 | Policy P5 (store credit): $50 per order or per case; keep or drop `goodwill` | **Per order, `goodwill` dropped** (option 1): at most $50 store credit per order, one late-delivery credit per order; `goodwill` removed from the tool, schema, policy and guides | you (approved 2026-12-05) |
| D2 | P1-1: add the missing exercises or downgrade the coverage claims | **Add the exercises** | you, 2026-12-05 |
| D3 | P2-2: how to present time | **Core + extended paths**: each step marked core or extended; core ≈ 3 h, full path stated as ≈ 5–6 h | you, 2026-12-05 |
| D4 | P3: ID collision between policies and practice resources | **Rename policies to POL-1 … POL-9**; practice-resource IDs stay | you, 2026-12-05 |
| D5 | P1-2: definition of done | As the review proposes: 100 % on the code-enforced cases over 3 runs; ≥ 80 % on the judgment cases (replaces "6/10") | review plan |
| D6 | P2-3: wrap-up | Both options: a W1 practice set in the simulator, and the 10 questions rewritten as scenario MCQs with distractors | review plan |
| D7 | P2-5: failure lab | An optional page after M5 with 4 broken variants shipped as small patch files the learner applies and diagnoses | me (no preference stated in the review) |
| D8 | P0-1: where the simulator links open, and what the guides show | **GitHub Pages** for the public repo `abou7abiba/ccar-f-workshops` (Settings → Pages → branch `main`, folder `/docs`), so links work from GitHub; the cloned copy works offline too (`tools/practice.py` and the simulator's "Workshop sets" picker). Each module's "Practise now" shows **one link to the module's set only**; question IDs aren't listed in the guides, so the set isn't predictable | you, 2026-12-05 |

| D9 | CR-1: how reading time is counted | Articles and docs at 200 words a minute; **Academy courses at the Academy's stated time** | you, 2026-12-06 |
| D10 | CR-1: courses in the modules | Shown as *if you haven't done this course*, outside the module time | you, 2026-12-06 |
| D11 | CR-1: keeping it in step | A reading-plan file per workshop and `tools/check_reading.py` (also in CI), with course times per D9 | you, 2026-12-06 |
| D12 | CR-1: R3 in M6 | Kept, for its "Verification skills" lesson | you, 2026-12-06 |
| D13 | CR-1: W2 and W3 | Same model; the Drive plan and series README updated | you, 2026-12-06 |
| D14 | CR-1: new Academy courses | R18 Tool use with the Messages API, R19 Introduction to evals, R20 Claude Platform 101 added to Tier 1; R2–R5 keep their Skilljar links | you, 2026-12-06 |
| D15 | CR-1: progress tracker | Tracker v2 covers the workshops and the workshop → scenario → domain, exercise → scenario → domain and workshop → exercise mappings; built from the reading plan, in `docs/` and in your Drive folder | you, 2026-12-06 |

## Change request CR-1: reading as you go (2026-12-06)

Asked after the action plan was applied: no pre-read, each module reads what it needs (a resource read once is
only a refresher later), module times that include the reading, modules done in order, and the same model for
W2 and W3. The proposal, the third validation of the resources (gaps G1–G12), the reading plan and the final
times are in [07-just-in-time-reading.md](07-just-in-time-reading.md). What changed:

| Where | Change |
|---|---|
| `guide/reading-plan.yaml`, `tools/check_reading.py` | New. The plan lists each module's reading; the tool generates every "📚 Learn first", the header times, the README's reading index and time table, and checks coverage against `preparation-resources.md` §6 |
| Guides M0–M7, failure lab, wrap-up | Generated Learn first sections; times = reading + build; M5 adds task statement 1.6; every "Practise now" also gives the offline routes |
| W1 README | **Prepare** checklist instead of a pre-read; "do the modules in order"; reading index; time table |
| `docs/` | R18–R20 in the Preparation Resources; series template item 6 "Reading as you go"; progress tracker v2 (`tools/tracker/`) |
| CI (`w1-ci.yml`) | Runs `check_reading.py` and `build_tracker.py --check`; also triggers on `tools/` and `docs/` |

## How the work is done

1. All changes are made in the reference (`solution` end state) first, with the tests the review supplies.
2. The starter (`main`) and the per-module intermediate files are then **re-derived by a script** (`tools/build_variants.py`, maintainers only) instead of by hand, so the starter can't drift from the reference again.
3. `main` gets one new commit ("Apply the review action plan"); `solution` is rebuilt as `main` + one commit per module and the tags are moved, as `docs/maintainers.md` describes. `main`'s history isn't rewritten.
4. Verification before delivery: the full suite on `solution`; `retag.py --check`, extended so every module starts at **0 passed** on `main`; `repro_policy_gaps.py` with no `GAP` line; `check_traceability.py --resources` with no gaps; all links, tables and Mermaid blocks; a simulator check in a browser.
5. Delivery to `my-space\ccar-f-workshops` the same way as before (bundle → fetch), after which `main` fast-forwards and `solution` and the tags move. This `review/` folder is committed on `main`.

## Items

| Item | What I'll do | Main files | Verified by | Status |
|---|---|---|---|---|
| **P0-1** Simulator links | Show each question's ID on its card; deep links `#set=<set>` (and `#q=<ID>`, `#set=<ID,ID,…>`) open practice mode with no timer, questions in set order, per-option explanations after each answer, a short score at the end; a "Workshop sets" picker on the start screen (`w1-m1` … `w1-m7`, `w1-all`); each module's "Practise now" becomes **one line linking its set** on GitHub Pages (D8), with no question list; offline: `tools/practice.py w1-mN` serves `docs/` locally and opens the set; `docs/.nojekyll` for Pages. Made in the question-bank template too, so a rebuild keeps it | `docs/CCAR-F_Exam_Simulator.html`, `docs/.nojekyll`, `tools/practice.py`, `guide/m1…m7`, `wrap-up`, README, M0 (+ `sim_template.html` and `build.py` in your Drive `questions-bank\tools`) | Headless-browser check of `#set=` and `#q=` | ✅ Done (2026-12-05) |
| **P0-2** Money leaks | Ledger-aware checks: promo and price-adjustment refunds once per entitlement, one late-delivery credit per order, duplicate charge as its own amount (`payment.duplicate_amount`), store-credit cap of $50 per order and `goodwill` removed (D1); TODO docstrings ask for these checks; the review's tests added; M7's "bad PR" seeded with a removed repeat-promo check | `tools.py`, `backend.py`, `hooks.py`, `data/orders.json`, `data/policies.md`, tests, `guide/m2`, `m7`, `test-data.md` | `repro_policy_gaps.py`: no GAP | ✅ Done (2026-12-05) |
| **P0-3** False greens | Stubs raise `NotImplementedError`, which `run_tool()` doesn't catch; TODO guidance moves out of strings the tests scan; `run_tool()` validates input against the schema (`jsonschema`) → `validation`, anything else → `internal` (not retryable, "tool bug, escalate"); the three legitimately green tests move to `provided`; `retag.py --check` requires 0 passed per module on `main` | `tools.py`, `prompts.py`, `SKILL.md`, `errors.py`, tests, `tools/retag.py`, `pyproject.toml` | `retag.py --check` | ✅ Done (2026-12-05) |
| **P0-4** M7 GitHub flow | Reorder M7 (criteria → command → local dry run → mention workflow → push → PR); "Get your repo onto GitHub" box in M0 for fork and clone paths (Actions on forks, `gh repo create`, pushing all branches and tags); fork-secret note in troubleshooting | `guide/m0`, `m7`, root `README.md` | Read-through against the test order | ✅ Done (2026-12-05) |
| **P1-1** Primary claims | `tool_choice` forced handoff after a hook denial (M3a, FakeClient test, auto/any/tool/none contrast, docs delta); `normalize_tool_output()` + PostToolUse audit hook as a core M4 step; Explore subagent in M1; `.claude/commands/` note in M6; 4.3 named via `escalate_to_human`; handoff completeness enforced (actions merged, amount required for limit escalations); latest-`case_facts`-only rule in prompt and raw loop, ordering note in M5 | `loop_raw.py`, `hooks.py`, `tools.py`, `prompts.py`, tests, `guide/m1,m3,m4,m5,m6,m7`, `docs/series-overview.md` | New unit tests; coverage table | ✅ Done (2026-12-05) |
| **P1-2** Golden evals | Rewrite the few-shot examples (bed frame over the cap, expired newsletter promo, flickering lamp at 35 days); `dev` (G1–G10) / `holdout` (G11–G18) sets; `turns:`, `max_credited`, `ticket_has`; ledger as ground truth; `--repeat N`; full traces in `-v` and `report.json` (inputs, errors, hook denials); `is_error`/`subtype` from the SDK; business-metric proxies; new definition of done (D5) | `evals/*`, `agent.py`, `loop_raw.py`, `prompts.py`, `guide/m4,m5`, README | Runner unit tests; live run is yours (P1-8) | ✅ Done (2026-12-05) |
| **P1-3** Contradictions | Same escalation criteria in tool descriptions and prompt; `get_customer` wording fixed for POL-7; `<policies>` generated from `policies.md`; cap formatted from `REFUND_CAP_USD`; a consistency test | `tools.py`, `prompts.py`, tests | Consistency test | ✅ Done (2026-12-05) |
| **P1-4** Hook robustness | Matcher derived from `MONEY_TOOLS`; backstop cap where money moves; integration test through hook + tool; M4 explains hook + backstop | `hooks.py`, `tools.py`, tests, `guide/m4`, rule, skill | Review tests | ✅ Done (2026-12-05) |
| **P1-5** Identity gate | 3-attempt limit; identity switch refused (fraud hold sticky); same error for unknown and foreign orders; ticket filed under the verified customer; `money_actions_available: false` instead of `fraud_hold` | `tools.py`, `state.py`, tests | Review tests, G16 | ✅ Done (2026-12-05) |
| **P1-6** Expected outputs | Every stated count re-measured after the changes; M0 key-less doctor run; empty-reply note; M4 "hook denied" via the new trace; M6 count wording; PowerShell form for M7 | `guide/*` | Counts measured at each tag | ✅ Done (2026-12-05) |
| **P1-7** CI review | Sticky comment with a marker; table escaping; `--disallowedTools`; separate API key and bearer token in the mention workflow; pinned Claude Code version; prompt-injection line in M7 | `ci/post_review.py`, workflows, `guide/m7` | Unit tests for the formatter | ✅ Done (2026-12-05) |
| **P1-8** Verify what couldn't run | A dated checklist in `docs/maintainers.md`; I fill in what I can run, and the model-backed rows wait for your run | `docs/maintainers.md` | — | 🟡 Partly done (2026-12-05): the rows that need a model key, Windows or the Skilljar login are yours |
| **P2-1** Layered hints | Nudge → Shape → Answer folds for every hint | `guide/m1…m7` | Read-through | ✅ Done (2026-12-05) |
| **P2-2** Time | Core/extended marking per step; realistic totals (D3) | `guide/*`, README | — | ✅ Done (2026-12-05) |
| **P2-3** Wrap-up | W1 simulator set + 10 MCQs with distractors, 2 "where does this rule belong?" questions | `guide/wrap-up.md` | — | ✅ Done (2026-12-05) |
| **P2-4** Predict, then verify | Prediction prompts before eval runs; decision-record stretch after M4 | `guide/m3,m4,m5` | — | ✅ Done (2026-12-05) |
| **P2-5** Failure lab | Optional page with 4 patch files (colliding descriptions, unwired hook, missing `is_error`, "use good judgment" prompt) | `guide/failure-lab.md`, `failure-lab/*.patch` | Each patch applies on `solution` and makes its target fail | ✅ Done (2026-12-05) |
| **P2-6** Resources | R2, R3, R4, R8 linked by lesson; R14 + R10 in the pre-read; sample Q3 (M5) and Q10–Q12 (M7); one R13 URL; time-budget note; learning-path section | README, `guide/*`, `docs/preparation-resources.md` | `check_traceability.py --resources` | ✅ Done (2026-12-05) |
| **P2-7** CLAUDE.md hierarchy | Exam-exact wording; a subfolder CLAUDE.md exercise with `/memory` | `guide/m1` | — | ✅ Done (2026-12-05) |
| **P2-8** Simulator citations | All 30 S1 questions and the listed S2/S4/S5 ones put in the module sets (per D8 the guides link the set, not the IDs) | simulator set map | Count script over the set map | ✅ Done (2026-12-05) |
| **P2-9** Docs deltas | Each delta in the module that uses it; one pointer line in M0 | `guide/m0,m3,m6,m7` | — | ✅ Done (2026-12-05) |
| **P3** Polish | All 10 rows (pyproject bounds, CI job on `solution`, POL-6 wording, unused function, "five (six after M6)", W2 state note, UTF-8 output, `NOTES.md`, `refusal`/`pause_turn`, POL renaming per D4) | various | Suite + retag | ✅ Done (2026-12-05) |

## Result (2026-12-05)

| Check | Result |
|---|---|
| Unit tests on `solution` | **100 passed** (provided 34, M1 3, M2 23, M3 9, M4 10, M5 9, M6 9, M7 3) |
| `tools/retag.py w1 --check` | `main`: **0 passed in every module**; each tag `w1-mN` green up to module N, red after; tags on their commits |
| `tools/build_variants.py w1 --check` | Every stage parses; the last stage is identical to the reference |
| `review/repro_policy_gaps.py` on `solution` | **0 gaps** (A–M all OK) |
| `review/check_traceability.py --resources` | 100 findings mapped, 0 problems; **0 resource gaps** |
| Links, anchors and tables in every Markdown file, at every stage | 0 problems |
| Simulator (headless Chrome) | `#set=w1-m2`, `#q=…`, ad-hoc lists, a bad link, the picker and a full test all behave; no console errors |
| Failure-lab patches | Each applies on `solution` and turns its target red (3, 1, 3, 3 failures) |
| Live model runs | Not run here (no model access from this environment): see P1-8 |

**Delivered as:** `main` = the earlier starter commit + one commit "w1: apply the review action plan (P0-P3)";
`solution` rebuilt as `main` + one commit per module, tags `w1-m1` … `w1-m7` moved. This `review/` folder is
committed on `main`. The question bank in the Drive folder has the same simulator change (`sets.json`,
`tools/sim_template.html`, `tools/build.py`, README) and a rebuilt local simulator.
