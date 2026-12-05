# Traceability: every finding has an action

**Rule.** Every finding in [02](02-learner-walkthrough.md), [03](03-alignment-with-docs.md) and
[04](04-code-and-design-review.md), and every limit in the [README](README.md#limits-of-this-review), maps to at least one item in
[01-action-plan.md](01-action-plan.md). This file shows the mapping and how it was checked, so you can re-check it
after editing any of the review files.

## How the mapping was checked

[`check_traceability.py`](check_traceability.py) (standard library only) runs four checks:

1. Every line in 02 and 03 with a severity mark (🔴 🟠 🟡 ⚠️ ❌) links to a plan item. Lines that link to the plan
   without a mark are collected as findings too.
2. Every row of the findings table in 04 names a plan item that exists.
3. Every link to `01-action-plan.md#…` in any review file points at a real heading.
4. With `--resources`: for each task statement W1 claims in `docs/series-overview.md` §3, every resource that
   `docs/preparation-resources.md` §6 lists as **primary** is linked from the W1 README or a guide.

```powershell
cd w1-customer-support-agent
uv run --no-project python review/check_traceability.py               # checks 1–3
uv run --no-project python review/check_traceability.py --resources   # also check 4 (open until P2-6 is done)
uv run --no-project python review/check_traceability.py --table       # print the table below
```

Checks 1–3 also needed a reading pass: a link proves a finding *has* an action, not that the action fits. I read all
100 pairs below and corrected the ones that didn't fit (listed under "What changed").

**Result (2026-12-05):** 100 findings mapped, 0 problems. Check 4 reports 5 gaps, all now covered by P2-6:

| Task statement (W1 claim) | Primary resource in §6 not linked in W1 |
|---|---|
| 1.1 Agentic loop (primary) | R2 *Building with the Claude API* |
| 2.5 Built-in tools (reinforced) | R3 *Claude Code in Action* |
| 4.2 Few-shot (reinforced) | R2 |
| 4.3 Structured output (reinforced) | R2 |
| 5.3 Error propagation (reinforced) | R8 *How we built our multi-agent research system* |

R3 is also the secondary resource for 1.5, 3.1, 3.2, 3.4 and 3.6, and R4 isn't assigned to any W1 task statement but
explains M3b's in-process MCP server. P2-6 handles both.

## What changed in this revision

Your question was about the Tier-1 courses (R2, R3, R4) in 03 § C, which had no action. Checking every finding the
same way turned up more findings without an action, and three pointers to the wrong item:

| Finding (where) | Before | Now |
|---|---|---|
| Tier-1 courses R2, R3, R4 never linked (03 § C) | No action | **P2-6a**, with the full §6 check behind it; it also found **R8** (P2-6b) |
| Exam Guide sample Q3 (M5) and Q10–Q12 (M7) not cited (03 § C) | No action | **P2-6d** |
| How W1's reading fits the ~40 h plan (03 § C) | No action | **P2-6f** |
| T3-S1-05, T3-S1-08 and the other-scenario questions W1 already practises (03 § A, § D) | No action | **P2-8** (new) |
| Deltas listed in M0 without context; `--allowedTools` reading in M7 (02 M0, 03 § B) | No action | **P2-9** (new) |
| 5.1: stacked `<case_facts>` blocks, "lost in the middle" ordering (03 § A, 04 #22) | 04 pointed at P1-1, which didn't cover it | Row added to **P1-1** |
| `agent.ask()` ignores `ResultMessage` errors (04 #19) | Pointed at P1-2, which didn't cover it | Bullet added to **P1-2** |
| `refusal` / `pause_turn` raise (02 M3, 04 #17) | Pointed at P1-6, which didn't cover it | Row added to **P3**; 04 now points there |
| `doctor.py --ping` before a key (02 Setup) | No action | Row added to **P1-6** |
| Policy IDs P1–P9 collide with resource IDs P1–P7 (found during this check) | — | New finding in 03 § C, row in **P3**; the plan now writes "policy P4" |
| README limits (no live evals, no Exam Guide access, …) | No action | **P1-8** (new) |

Plan items that come from a proposal rather than a finding, so nothing maps to them: **P2-4** (predict, then verify)
and **P2-5** (failure lab). P1-8 is mapped from the README limits and 04's PowerShell note, which the table's
collection doesn't scan.

## The mapping

`02 l.N` / `03 l.N` = line in that file; `04 #N` = row in its findings table.

| Source | Finding | Plan item(s) |
|---|---|---|
| 02 l.23 | M2 · not stated · 12 failed, 3 passed · 15 passed · 15 ·  3 green before any work (2 by accident, P0-3) | P0-3 |
| 02 l.25 | M4 · 7 failed, 1 passed · 7/1 on main, but 6 failed, 2 passed after your own M3 · 8 passed · 8 ·  P1-6 | P1-6 |
| 02 l.26 | M5 · not stated · 4 failed, 2 passed · 6 passed · 6 ·  both pass from the TODO text | P0-3 |
| 02 l.27 | M6 · not stated · 4 failed, 1 passed · 9 passed (5 + 4) · 9 ·  "4" depends on what your skill generates | P1-6 |
| 02 l.40 | "Fork it, or clone it": only a fork (or a repo you create and push) works for M7. Decide here, not in M7 (P0-… | P0-4 |
| 02 l.41 | doctor.py --ping --ping-sdk is the first step of M0, before most people have a key. Say "skip --ping until yo… | P1-6 |
| 02 l.45 | Step 5 ("talk to the starter"): with the loop missing, the reply is often an empty Pine: line. That looks lik… | P1-6 |
| 02 l.46 | The "Guide vs current docs" bullets appear here without context. They make sense next to M3 (tool_choice) and… | P2-9 |
| 02 l.50 | The plan-mode step teaches 3.4, but the Explore subagent (also 3.4, and marked primary) is never used. | P1-1 |
| 02 l.51 | The hierarchy wording ("up to the repository root") is narrower than what the exam asks (P2-7). | P2-7 |
| 02 l.55 | test_unknown_order_is_a_validation_error and test_refund_above_balance_is_a_validation_error pass on the stub… | P0-3 |
| 02 l.56 | 30 minutes for four descriptions, four handlers with about 12 branches, and the timeout mapping is tight. I'd… | P2-2 |
| 02 l.57 | The TODOs don't ask for "already refunded/credited for this reason" checks, so the learner (like the referenc… | P0-2 |
| 02 l.62 | Claims 2.3, but tool_choice never appears. This is the natural place for it (P1-1). | P1-1 |
| 02 l.63 | The refusal and pause_turn stop reasons fall into "anything else → raise". One line on why (or a graceful rep… | P3 |
| 02 l.67 | Expected start counts don't match a learner's own M3 (6/2, not 7/1). | P1-6 |
| 02 l.68 | "Look for hook denied in the transcript" can't be done with the runner's output. | P1-6, P1-2 |
| 02 l.69 | PostToolUse (the other half of 1.5) is only a stretch. | P1-1 |
| 02 l.73 | "Iterate: rerun G5–G8" with single-sample runs and "results change between runs" in troubleshooting: the lear… | P1-2 |
| 02 l.74 | The suggested examples (and the reference's) mirror G3/G6/G10, so a green G10 says little. | P1-2 |
| 02 l.75 | Two of the six tests pass before you start. | P0-3 |
| 02 l.79 | The "9 passed" expectation depends on the generated tests. | P1-6 |
| 02 l.80 | Missing the exam's .claude/commands/ answer (see the docs delta in preparation-resources.md §2). | P1-1, P2-9 |
| 02 l.84 | Step order makes the unit-test check fail on the M7a PR (the mention workflow is added only in M7b). | P0-4 |
| 02 l.85 | Forks have Actions disabled by default; cloners have no GitHub repo. Neither is covered. | P0-4 |
| 02 l.86 | Step 3 is Bash-only in a Windows-first repo. | P1-6 |
| 02 l.87 | Each push adds another review comment. | P1-7 |
| 02 l.91 | Open questions with fold-out answers are easier than the exam's MCQs with plausible distractors (P2-3). | P2-3 |
| 02 l.94 | The simulator doesn't show question IDs and shuffles the order, so none of the 42 references can be followed … | P0-1 |
| 02 l.101 | These are my estimates from tracing the work, to be confirmed by a pilot (P2-2). | P2-2 |
| 03 l.23 | 1.1 Agentic loop · P · M3a loop, M3b SDK, test_m3_loop.py (incl. several tool_use blocks, max_tokens) · ✅ · C… | P2-8 |
| 03 l.24 | 1.4 Enforcement & handoff · P · M4 gate, M2/M5 handoff · ✅ (handoff partly) · Handoff completeness relies on … | P1-1, P2-8 |
| 03 l.25 | 1.5 Hooks · P · M4 PreToolUse ·  half · PostToolUse normalization is only a stretch; the prep matrix lists it… | P1-1 |
| 03 l.26 | 2.1 Tool descriptions · P · M2 confusable pair · ✅ · Description vs prompt conflicts remain (P1-3) | P1-3 |
| 03 l.28 | 2.3 Distribution & tool_choice · P · M3b allowed_tools, tools=[] ·  half · tool_choice (auto/any/forced) neve… | P1-1 |
| 03 l.29 | 3.1 CLAUDE.md hierarchy · P · M1 project + root files · ✅ (narrow) · User and directory levels, @import (stre… | P2-7 |
| 03 l.30 | 3.2 Skills & commands · P · M6 · ✅ · Exam answer .claude/commands/ missing | P1-1 |
| 03 l.32 | 3.4 Plan mode & Explore · P · M1 plan mode ·  half · Explore subagent not used | P1-1 |
| 03 l.34 | 5.1 Preserve critical info · P · M5 case facts, M2 trimmed output · ✅ · "Lost in the middle" ordering not dis… | P1-1 |
| 03 l.35 | 5.2 Escalation & ambiguity · P · M5, G6–G8 · ✅ · Eval leakage weakens the check (P1-2) | P1-2 |
| 03 l.41 | 4.2 Few-shot · R · M5 · ✅ · Examples mirror eval cases | P1-2 |
| 03 l.42 | 4.3 Structured output (tool_use + schema) · R · M7 header ·  · M7 uses CLI --json-schema; the tool-schema for… | P1-1 |
| 03 l.47 | D3 counts 3.4, which are only half practised. | P1-1 |
| 03 l.54 | Skill allowed-tools: restricts (guide) vs pre-approves (docs) · M0 bullet, M6 exam lens · ✅. M7 uses the CLI … | P2-9 |
| 03 l.55 | Forced / any tool_choice · M0 bullet only ·  mentioned, never practised | P1-1, P2-9 |
| 03 l.56 | .claude/commands/ for team slash commands · — ·  add to M6 | P1-1, P2-9 |
| 03 l.60 | in the same "answer as the guide says" format M6 already uses. | P2-9 |
| 03 l.67 | README pre-read vs S1 must-read (§7: R1 Q1–Q3, R12 hooks, R9, R14, R10) ·  R14 and R10 are missing from the p… | P2-6 |
| 03 l.68 | Exam Guide sample questions · M4 cites sample Q1. §6/§7 also tie Q3 to 5.2 (cite it in M5) and Q10–Q12 to S5 … | P2-6 |
| 03 l.69 | Resources §6 assigns to W1's task statements ·  Checked for all 22 task statements W1 claims, against every R… | P2-6 |
| 03 l.70 | Resource and policy IDs ·  Policies are P1–P9 and practice resources are P1–P7: M4 links "P4 · Anti-patterns … | P3 |
| 03 l.71 | R13 link in M5 · Goes to …/claude-prompting-best-practices; the R13 entry lists …/multishot-prompting. Pick o… | P2-6 |
| 03 l.72 | Time budget · README: "≈ 2 h reading". Resources §8: ~40 h total study. Say how W1's reading fits into the 40… | P2-6 |
| 03 l.77 | The IDs aren't visible or linkable in the simulator (P0-1). | P0-1 |
| 03 l.82 | T1-S1-03 · PostToolUse normalization · M4 (after P1-1) | P1-1 |
| 03 l.83 | T2-S1-04 · Structured escalation handoff · M2 / M5 | P1-1 |
| 03 l.84 | T3-S1-04 · Handoff after partial actions · M5 (G5-style) | P1-1 |
| 03 l.85 | T2-S1-07 · Forced tool selection · M3 (after adding tool_choice) | P1-1 |
| 03 l.86 | T3-S1-05 · Splitting generic tools · M2 | P2-8 |
| 03 l.87 | T3-S1-08 · Few-shot for output format consistency · M5 | P2-8 |
| 03 l.89 | Questions from other scenarios whose skill W1 already practises (cheap extra practice): | P2-8 |
| 03 l.93 | M7 → T1-S5-02, T2-S5-01, T2-S5-03, T2-S5-05, T2-S5-10, T3-S5-01, T3-S5-04, T1-S5-03. | P2-8 |
| 03 l.99 | 1. Business problem with metrics and policies marked code/judgment · ✅ · Nothing measures the metrics. Have r… | P1-2 |
| 03 l.100 | 2. Golden set of 8–10 behaviour checks · ✅ 10 · See P1-2 for leakage and gaps | P1-2 |
| 03 l.101 | 3. Modules tied to Exercise steps and task statements · ✅ · Headers list task statements; see § A for over-cl… | P1-1 |
| 03 l.103 | "Layered hints" ·  · Mostly a single hint that gives the answer (P2-1) | P2-1 |
| 03 l.104 | "Time box" · ✅ /  · Present, but optimistic (02) | P2-2 |
| 03 l.107 | 7. Wrap-up: DoD plus a 10-question quiz drawn from the simulator ·  · DoD ✅; the quiz is hand-written open Q&… | P2-3 |
| 03 l.108 | Conventions: monorepo, uv, Windows-first, prefixed workflows, SVG/Mermaid · ✅ · One Bash-only step in M7 | P1-6 |
| 03 l.128 | (like me) can then skip what they've done and see what the workshops add on top. | P2-6 |
| 04 #1 | tools.py · run_tool() (main l. 260–274): except (KeyError, TypeError, ValueError) → "validation". Hides handl… | P0-3 |
| 04 #2 | tools.py · four stubs (main): Stubs raise ToolError(VALIDATION, "not implemented"), which satisfies two M2 te… | P0-3 |
| 04 #3 | tools.py · process_refund: promo_not_applied and price_adjustment don't check earlier refunds for the same re… | P0-2 |
| 04 #4 | tools.py · issue_store_credit: goodwill has no rule; late_delivery repeatable per order; no per-case credit t… | P0-2 |
| 04 #5 | tools.py · process_refund: Duplicate charge shares the order's refundable balance, so a later return is refus… | P0-2 |
| 04 #6 | tools.py · process_refund (price_adjustment): Compares order-level current_price with total; correct only for… | P3 |
| 04 #7 | tools.py · get_customer: Unlimited second-factor attempts; a second verification overwrites identity and clea… | P1-5 |
| 04 #8 | tools.py · get_customer description: "ALWAYS call this first … before any other tool" conflicts with policy P… | P1-3 |
| 04 #9 | tools.py · get_customer result: Sends fraud_hold to the model; risks telling a customer they're flagged | P1-5 |
| 04 #10 | tools.py · _require_verified_for_order: Unknown order → validation, foreign order → permission: lets a verifi… | P1-5 |
| 04 #11 | tools.py · escalate_to_human: Ticket customer_id taken from the model's argument over the verified ID | P1-5 |
| 04 #12 | tools.py · escalate_to_human: Handoff completeness (actions, amount) left to the model; could be merged from … | P1-1 |
| 04 #13 | tools.py · escalate_to_human description: "after a reasonable attempt": vague, and differs from the prompt's … | P1-3 |
| 04 #14 | hooks.py · HOOKS: Matcher is hard-coded, separate from MONEY_TOOLS | P1-4 |
| 04 #15 | hooks.py · check_money_action: Compares against refunded_total, which changes only after a tool runs. Raw loo… | P1-4 |
| 04 #16 | hooks.py + tools.py: The $500 cap lives only in the hook; run_tool alone refunds $650 | P1-4 |
| 04 #17 | loop_raw.py · run_conversation: refusal / pause_turn raise RuntimeError; a refusal deserves a graceful reply | P3 |
| 04 #18 | loop_raw.py: No tool_choice anywhere, though 2.3 is claimed as primary | P1-1 |
| 04 #19 | agent.py · ask(): Ignores ResultMessage.is_error / subtype (for example hitting max_turns): the eval shows an… | P1-2 |
| 04 #20 | prompts.py · examples: All three examples mirror golden cases G3, G6, G10 | P1-2 |
| 04 #21 | prompts.py · <policies>, build_case_facts: Policies restated by hand; $500 literal instead of REFUND_CAP_USD | P1-3 |
| 04 #22 | prompts.py + both loops: A new <case_facts> block is added to every user turn; old blocks stay in the history… | P1-1 |
| 04 #23 | evals/run_evals.py · run_one: refunded read from learner-maintained state, not backend.refunds | P1-2 |
| 04 #24 | evals/run_evals.py: One sample per case; -v shows no tool inputs, errors or hook denials; no handoff checks | P1-2 |
| 04 #25 | ci/post_review.py: New comment on every push; pipes (\|) and newlines in findings break the table | P1-7 |
| 04 #26 | w1-claude-review.yml: Read-only by --allowedTools only; no explicit deny; Claude Code not pinned | P1-7 |
| 04 #27 | ci/claude-mention.yml.example: secrets.ANTHROPIC_API_KEY \|\| secrets.ANTHROPIC_AUTH_TOKEN passes a bearer to… | P1-7 |
| 04 #28 | w1-ci.yml + test_m7: M7a PR fails unit tests until M7b adds the mention workflow | P0-4 |
| 04 #29 | pyproject.toml: requires-python >=3.11, stale lower bounds vs uv.lock | P3 |
| 04 #30 | tools/retag.py --check: Doesn't assert that modules start at 0 passed on main | P0-3 |
