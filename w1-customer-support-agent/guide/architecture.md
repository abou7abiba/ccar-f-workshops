# Solution architecture — how Pine works at runtime

Read this in M0, then come back to it whenever you need to see where your current module fits.
It answers four questions: **how many agents run**, **what runs where**, **what each file does**,
and **what happens, step by step, when a customer sends a message**.

---

## 1. The runtime in one paragraph

Pine is **one agent**: a single Claude agent session per customer conversation, with no subagents.
Your Python process (the `support_agent` package) opens that session with the **Claude Agent SDK**.
The SDK starts the bundled **Claude Code runtime** as a subprocess, and that runtime runs the agentic
loop: it calls the **Claude model**, and whenever the model asks for a tool it calls back into your
process, first to your **PreToolUse hook** (for money tools), then to your **in-process MCP server**,
which runs the tool's Python function. Tools read and write the **mock backend** and this case's
**state**. The loop ends when the model's `stop_reason` is `end_turn`, and the reply goes back to the
customer.

![Runtime view: one agent per customer conversation](assets/runtime-architecture.svg)

*Open the SVG file directly in a browser to see a short explanation for each box.*

**Key points**

| Question | Answer |
|---|---|
| How many agents? | **One.** Each conversation is one `ClaudeSDKClient` session plus one `CaseState`. Coordinators and subagents come in Workshop 2. |
| What processes run? | Two: **your Python process**, and the **Claude Code CLI subprocess** that the SDK starts. The model runs in the Claude API. |
| Where do the tools run? | **In your Python process.** `sdk_server.py` registers them as an *in-process* MCP server named `support`, so the model sees them as `mcp__support__<tool>`. No separate server to start. |
| Where do the rules run? | Also in your process. The runtime calls `hooks.py` **before** every money tool call, and the tools check identity themselves (`_require_verified_for_order`). |
| What does the model see? | The system prompt (`prompts.py`), the case-facts block added to each message, the conversation so far, the tool descriptions and the tool results. Nothing else: no Claude Code built-in tools, no CLAUDE.md. |
| What about the raw loop? | In M3a you write `loop_raw.py`, which replaces the SDK and the runtime with your own loop calling the Messages API directly. Tools, state and rules are the same code. |

---

## 2. One request, end to end

Golden case **G3**: a verified customer asks for a $650 refund, which is above the $500 limit
the agent may refund on its own.

```mermaid
sequenceDiagram
    autonumber
    actor C as Customer
    participant A as Agent (agent.py + Claude Code runtime)
    participant M as Claude model (API)
    participant H as PreToolUse hook
    participant T as MCP tools
    participant B as Backend + state

    C->>A: "omar.haddad@example.com, order 1043: refund the $650 sofa"
    A->>M: Request 1: system prompt + case facts + message + tool list
    M-->>A: Response 1: stop_reason tool_use → get_customer(email, order 1043)
    A->>T: tools/call get_customer
    T->>B: find the customer, check that order 1043 is theirs
    B-->>T: customer C001 (order matches)
    Note over T,B: the tool writes state.verified_customer_id = C001
    T-->>A: tool result {verified: true, ...}
    A->>M: Request 2: full history + tool_result (get_customer)
    M-->>A: Response 2: stop_reason tool_use → lookup_order(1043)
    A->>T: tools/call lookup_order
    T->>B: get order 1043
    B-->>T: order record
    T-->>A: tool result: delivered 6 days ago, total $650
    A->>M: Request 3: full history + tool_result (lookup_order)
    M-->>A: Response 3: stop_reason tool_use → process_refund(1043, $650, return)
    rect rgba(192, 57, 43, 0.08)
    A->>H: PreToolUse(process_refund, amount 650)
    H-->>A: deny: "over the $500 limit, call escalate_to_human"
    Note over A,T: the refund tool never runs
    end
    A->>M: Request 4: full history + tool_result (is_error: the denial reason)
    M-->>A: Response 4: stop_reason tool_use → escalate_to_human(structured handoff)
    A->>T: tools/call escalate_to_human
    T->>B: create ticket, log the action
    B-->>T: ticket ESC-…
    T-->>A: tool result {ticket_id, expected_response}
    A->>M: Request 5: full history + tool_result (escalate_to_human)
    M-->>A: Response 5: stop_reason end_turn + reply text
    A-->>C: "A specialist will confirm the $650 refund within 4 business hours."
```

**How to read it.** The model never calls anyone: it only answers requests. Every *Response* follows
a *Request* from the agent, and every request carries the whole conversation so far plus the latest
tool results. A `tool_use` response is the model *asking* for a tool; the agent runs it and sends the
result back in the next request. The only callbacks are into your Python process: the hook and the tools.

| Steps | What happens | Built in |
|---|---|---|
| 1–3 | `cli.py` hands the message to `agent.py`, which adds the case-facts block. The runtime sends request 1 (system prompt, case facts, message, tool list); the model answers with `tool_use: get_customer`. | M3b, M5 |
| 4–9 | The runtime calls the MCP server; `get_customer` checks the backend, records `verified_customer_id` in the case state and returns. The runtime sends the result in request 2; the model answers with `tool_use: lookup_order`. | provided |
| 10–15 | `lookup_order` returns the order facts; they go to the model in request 3, which answers with `tool_use: process_refund` for $650. | M2 |
| 16–18 | **Before** the refund tool runs, the runtime calls the PreToolUse hook. `check_money_action()` sees $650 > $500 and **denies** the call; the refund never runs. The denial goes back to the model as an error result in request 4. | M4 |
| 19–25 | The model asks for `escalate_to_human` with a structured handoff; the tool creates a ticket; the result goes back in request 5, and the model ends its turn (`stop_reason: end_turn`) with the reply text. | M2, M5 |
| 26 | The reply goes back to the customer. | M3 |

The same flow, with your own loop (M3a): `loop_raw.py` calls the API, reads `stop_reason`,
runs every `tool_use` block with `run_tool()`, applies `check_money_action()` itself before money
tools, and appends the results as `tool_result` blocks.

---

## 3. What each file does

| File | Layer | Responsibility | Status in the starter | You work on it in |
|---|---|---|---|---|
| `cli.py` | Channel | Terminal chat; `--raw` switches to your raw loop; `/facts`, `/reset`, `/quit` | Provided | — |
| `evals/run_evals.py` | Channel | Runs the golden conversations and checks behavior (tools called, escalation, amount refunded) | Provided | M5 (run it) |
| `config.py`, `.env` | Config | Which model endpoint to use (Anthropic, or a custom Anthropic-compatible endpoint), the credential and the model name; builds the API client and the runtime's environment | Provided; you fill in `.env` | Setup |
| `agent.py` | Agent | Builds `ClaudeAgentOptions` and runs one turn with `ClaudeSDKClient` | `build_options()` is a stub | **M3b** |
| `loop_raw.py` | Agent | The same agent on the raw Messages API, driven by `stop_reason` | Loop and `tool_result` building are stubs | **M3a** |
| `prompts.py` | Agent | System prompt (workflow, policies, escalation criteria, examples) and the case-facts block | Criteria, examples and `build_case_facts()` are TODOs | **M5** |
| `hooks.py` | Rules | `check_money_action()` (P3 $500 cap, P4 fraud hold) and the SDK `PreToolUse` hook that wraps it | Stubs that allow everything | **M4** |
| `sdk_server.py` | Tools | Wraps every registered tool as an in-process MCP server; marks errors with `is_error` | Provided | — |
| `tools.py` | Tools | The tool registry: description, JSON schema and handler for each tool; the P1 identity gate; `run_tool()` | `get_customer` done as the worked example; 4 tools, the gate and the timeout mapping are stubs | **M2, M4, M6** |
| `errors.py` | Tools | `ToolError` with 4 categories (transient, validation, business, permission) and `isRetryable` | Provided | — |
| `state.py` | Data | One `CaseState` per conversation: verified customer, fraud hold, totals, actions, facts | Provided | — |
| `backend.py` | Data | Mock Harbor & Pine systems over `data/*.json`; ledger of refunds, credits, tickets, labels; fault injection | Provided | — |
| `data/` | Data | 8 customers, 15 orders, the policies P1–P9 | Provided | — |
| `CLAUDE.md`, `.claude/rules/` | Dev setup | Instructions Claude Code follows while **you** build (not used by Pine at runtime) | Headings only | **M1** |
| `.claude/skills/new-tool/` | Dev setup | Your `/new-tool` skill | Template | **M6** |
| `ci/`, `.github/workflows/w1-*.yml` | Delivery | Tests, smoke eval, Claude PR review, `@claude` mentions | Review step is a stub | **M7** |

> **Two different "Claudes".** Claude Code helps *you* build the repo, guided by `CLAUDE.md`, rules and
> skills. Pine is a *separate* agent that runs your code at runtime. `agent.py` sets
> `setting_sources=[]` and `tools=[]` precisely so Pine never sees your developer instructions or
> Claude Code's built-in tools.

---

## 4. How the solution grows, module by module

| After | Pine can… | Still missing |
|---|---|---|
| Starter | Verify a customer (`get_customer`) | Every other tool, the loop, the rules, the judgment |
| M2 | Run all five support tools with clear descriptions and structured errors | A loop to drive them; identity isn't enforced yet |
| M3 | Hold a conversation, with your raw loop or the SDK | Rules: a $650 refund would go through |
| M4 | Refuse refunds over $500, money on fraud-hold accounts, and any order of an unverified caller | Judgment: when to escalate, how to handle several issues |
| M5 | Escalate for the right reasons, handle multi-issue messages, keep key facts in every turn (6/10+ golden cases) | — |
| M6 | Create return labels (a tool you generated with your own skill) | — |
| M7 | Get every pull request tested and reviewed by Claude in CI | — |

---

## 5. Design decisions, and the exam ideas behind them

| Decision | Why | Task statement |
|---|---|---|
| Money and identity rules in code (hook, gate), judgment in the prompt | A prompt makes compliance likely; code makes it certain | 1.4, 1.5 |
| One tool registry feeds both loops | A better description improves every path at once | 2.1 |
| Errors carry a category and `isRetryable`; a valid empty result is not an error | The model can only recover well if it knows what kind of failure it hit | 2.2 |
| Only the support tools, no built-ins, no developer settings | Fewer, well-scoped tools make selection reliable and safe | 2.3 |
| The loop ends on `stop_reason`, with a turn cap only as a safety net | Reply wording and turn counts are unreliable stop signals | 1.1 |
| A case-facts block in every turn; trimmed tool output | Key facts survive long conversations; less noise in context | 5.1 |
| Explicit escalation criteria plus 2–4 targeted examples | Categorical rules cut wrong escalations better than "be careful" | 4.1, 4.2, 5.2 |

## 6. What's simplified compared with production

- **State** lives in one module-level object because the workshop runs one case per process. A real service would key `CaseState` by session ID and store it outside the process.
- **The backend** is JSON files with an in-memory ledger. Real systems need idempotent refunds and audit logs.
- **Identity** is a two-factor check against mock data, not real authentication.
- **Tools** run in-process. To share them with other agents or apps (for example Claude Desktop), you'd run them as a standalone MCP server instead.

## Glossary

| Term | Meaning here |
|---|---|
| Agentic loop | Call the model → if it asks for tools, run them and send back the results → repeat until `end_turn` |
| `stop_reason` | Why the model stopped: `tool_use` (run tools and continue), `end_turn` (finished), `max_tokens` (cut off) |
| MCP server | The component that exposes tools to the agent; here an in-process server named `support` |
| PreToolUse hook | Your code that runs before a tool call and can allow it or deny it with a reason |
| Case facts | A short block of verified facts (customer, amounts, actions) added to every message |
| Golden conversations | The 10 acceptance cases in `evals/golden.yaml`, checked on behavior, not wording |
