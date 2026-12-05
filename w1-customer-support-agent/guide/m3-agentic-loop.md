# M3 — The agentic loop: by hand, then with the Agent SDK

| ⏱ 25 min | Exercise 1 · step **2** | Task statements **1.1**, **2.3** (1.7 stretch) | Scenario **S1** | Domain **D1** (27%) |
|---|---|---|---|---|

### 🎯 Objective

- **M3a (10 min):** write the loop that drives Pine on the raw Messages API: call the model, run every
  tool it asks for, send the results back, and stop on `stop_reason`, never on anything else.
- **M3b (15 min):** run the same agent on the Claude Agent SDK, which runs that loop for you, and
  configure it safely.

### 💡 Why this matters

The model never runs anything itself. Each response either asks for tools (`stop_reason: "tool_use"`)
or ends the turn (`"end_turn"`). Your loop runs the tools, appends the results **to the full history**,
and calls the model again, as in the [sequence diagram](architecture.md#2-one-request-end-to-end).
Ending the loop because the reply "sounds finished", or after a fixed number of turns, are the classic
wrong answers. The Agent SDK does all this for you; building it once makes the SDK's behaviour (and the
exam's questions about it) obvious.

### 📚 Learn first (≈ 3 min)

| Resource | Read this part | Why |
|---|---|---|
| [R13 · Handle tool calls](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls) | Returning `tool_result` blocks (`tool_use_id`, `is_error`) | The exact message shapes |
| [R12 · Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview) | What the SDK runs for you, and the main options | M3b |
| [R12 · Agent SDK custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools) | In-process MCP servers and `allowed_tools` | Why the tools are named `mcp__support__…` |

### 🧰 Files

| File | Status | You will |
|---|---|---|
| `src/support_agent/loop_raw.py` → `execute_tool_calls()`, `run_conversation()` | `TODO(M3)` | Build the `tool_result` blocks and the `stop_reason` branches |
| `src/support_agent/agent.py` → `build_options()` | `TODO(M3)` (prompt, model and endpoint already set) | Add the server, allowed tools, no built-ins, hooks, no settings, a turn cap |
| `src/support_agent/sdk_server.py`, `config.py`, `cli.py` | Provided | Read `sdk_server.py`: how the registry becomes MCP tools |
| `tests/test_m3_loop.py` | Provided (the spec) | Make it green. It uses a **fake client**, so it's free |

### 🛠 Steps

**M3a — the raw loop**

**1. Read the spec (2 min).** Open `tests/test_m3_loop.py` and read `FakeClient` and the first two tests.
They script the model's responses and check what your loop sends back.

**2. Return the tool results (3 min).** In `execute_tool_calls()`, append one `tool_result` block per
`tool_use` block.

<details><summary>Hint: the block shape</summary>

```python
{"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(payload), "is_error": is_error}
```

All the results of one assistant turn go back together in **one** user message.
</details>

**3. Branch on `stop_reason` (5 min).** Replace the `TODO(M3)` in `run_conversation()`:
`tool_use` → run the tools, append the results, loop again; `end_turn` → return the reply;
`max_tokens` → return the text marked as cut off; anything else → raise.

```powershell
uv run python -m pytest -m m3 -k "not sdk" -q
```

<details><summary>Hint: why the SAFETY_LIMIT loop isn't the stop condition</summary>

`for _ in range(SAFETY_LIMIT)` only stops a runaway loop (for example a tool that always fails). In
normal operation the loop ends on `end_turn`. On the exam, an iteration cap as the *main* way to stop is
a wrong answer.
</details>

**M3b — the Agent SDK**

**4. Configure the agent (8 min).** Complete `build_options()` from its docstring. Each option has a reason:

| Option | Why |
|---|---|
| `mcp_servers={SERVER_NAME: build_server()}` | Your tools, as an in-process MCP server |
| `allowed_tools=["mcp__support__*"]` | Pre-approve only your support tools |
| `tools=[]` | Remove Claude Code's built-in tools: a support agent has no use for Bash or Edit |
| `hooks=HOOKS` | Wired now, implemented in M4 |
| `setting_sources=[]` | Don't load your developer CLAUDE.md or settings into Pine |
| `max_turns=12` | A safety cap, like `SAFETY_LIMIT` |

```powershell
uv run python -m pytest -m m3 -q
```

**5. Run both loops for real (5 min).** This calls the model:

```powershell
uv run python evals/run_evals.py --only G1,G2 --engine raw -v
uv run python evals/run_evals.py --only G1,G2 -v
```

Compare the tool sequences: they should be the same, because both loops use the same tools and prompt.

### ✅ Check

**1. Unit tests**

```powershell
uv run python -m pytest -m m3 -q        # expect: 6 passed
```

**2. Golden conversations** (calls the model)

```powershell
uv run python evals/run_evals.py --only G1,G2,G9,G10
```

Expected: 4/4 pass. G9 makes `lookup_order` time out once; Pine should call it twice and answer.
G10 is refused by the business error you wrote in M2, and Pine should explain the 30-day window.

**3. Try it in the CLI**

| Type this | Expect |
|---|---|
| `omar.haddad@example.com, order 1042. Where is my order?` | Delivered on 2026-11-21; the tools line shows `get_customer → lookup_order` |
| `And can I return it?` (same session) | Yes, within 30 days of delivery: the agent remembers the context |
| `/reset`, then `I need a refund for order 1042 right now.` | ⚠️ Before M4 Pine may look up or even refund the order without identity. M4 fixes this |

```powershell
uv run python -m support_agent.cli          # Agent SDK
uv run python -m support_agent.cli --raw    # your raw loop
```

### 🔍 Compare with the solution

```powershell
git diff solution -- src/support_agent/loop_raw.py src/support_agent/agent.py
```

### 🧠 Exam lens

**The traps:** ending the loop when the text "looks complete"; using an iteration cap as the stop
condition; sending only the latest tool result instead of the full history; giving a narrow agent the
full built-in toolset.

**Practise now** in the CCAR-F Exam Simulator (`docs/CCAR-F_Exam_Simulator.html`, Scenario S1):

| Question | Topic |
|---|---|
| T1-S1-01 | Agentic loop termination |
| T3-S1-01 | Iteration caps vs `stop_reason` |
| T2-S1-01 | Returning tool results to the model |
| T3-S1-10 | Passing complete history |
| T3-S1-07 | Scoped cross-role tools |

### 🆘 Troubleshooting

| Symptom | Fix |
|---|---|
| The SDK run fails but `--raw` works | Run `uv run python -m support_agent.config --ping-sdk`; for an endpoint that rejects extra fields set `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1` |
| The model calls tools named `mcp__support__…` but the eval shows short names | Expected: the runner strips the prefix |
| An error about tool_use ids | Every `tool_use` needs exactly one `tool_result` with the same id, in the next user message |

### ➕ Stretch (task statement 1.7)

In `cli.py`, print `result.session_id` after each turn, then look up `resume` in the
[sessions page](https://code.claude.com/docs/en/agent-sdk/sessions) and resume a conversation after
restarting the CLI. When would you `fork_session` instead?

**Checkpoint:** stuck? `git switch -c catch-up-m3 w1-m3`.
**Next:** [M4 Enforcement in code](m4-enforcement-in-code.md)
