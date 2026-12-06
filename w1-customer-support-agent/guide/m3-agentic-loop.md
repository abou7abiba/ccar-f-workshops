# M3 — The agentic loop: by hand, then with the Agent SDK

| ⏱ 46 min core · 64 min full (📚 24 min reading) | Exercise 1 · step **2** | Task statements **1.1**, **2.3** (1.7 stretch) | Scenario **S1** | Domain **D1** (27%) |
|---|---|---|---|---|

### 🎯 Objective

- **M3a (15 min):** write the loop that drives Pine on the raw Messages API: call the model, run every
  tool it asks for, send the results back, and stop on `stop_reason`, never on anything else. When a
  money action is blocked by policy, **force** the next call to hand off with `tool_choice`.
- **M3b (15 min):** run the same agent on the Claude Agent SDK, which runs that loop for you, and
  configure it safely.

### 💡 Why this matters

The model never runs anything itself. Each response either asks for tools (`stop_reason: "tool_use"`)
or ends the turn (`"end_turn"`). Your loop runs the tools, appends the results **to the full history**,
and calls the model again, as in the [sequence diagram](architecture.md#2-one-request-end-to-end).
Ending the loop because the reply "sounds finished", or after a fixed number of turns, are the classic
wrong answers. The Agent SDK does all this for you; building it once makes the SDK's behaviour (and the
exam's questions about it) obvious.

`tool_choice` decides how free the model is on one request: `auto` (it chooses, the default), `any`
(it must call *some* tool), `{"type": "tool", "name": …}` (it must call *that* tool) and `none` (no
tools). After the hook blocks a refund, "please escalate" in a message is a hope; forcing
`escalate_to_human` on the next request makes the handoff happen in code.

### 📚 Learn first (24 min)

Read these before the steps. Articles and docs are timed at 200 words a minute; a refresher is a quick skim of something an earlier module read.

| Resource | Read this part | Why | | Min |
|---|---|---|---|---|
| [R1 · Exam Guide](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716) | Task statements 1.1 and 2.3 | What the exam asks about the loop and tool_choice | First read | 2 |
| [R13 · Claude API docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls) | Handle tool calls: Handling results from client tools; Handling errors with is_error | The exact tool_result shapes | First read | 5 |
| [R13 · Claude API docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/implement-tool-use) | Implement tool use: Forcing tool use; Model responses with tools | tool_choice for step 4 | First read | 4 |
| [R12 · Agent SDK docs](https://code.claude.com/docs/en/agent-sdk/overview) | Agent SDK overview | What the SDK runs for you | First read | 3 |
| [R12 · Agent SDK docs](https://code.claude.com/docs/en/agent-sdk/custom-tools) | Custom tools: Create, Call, Configure allowed tools, Handle errors | Why the tools are named mcp__support__… | First read | 5 |
| [R7 · Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) | What are agents?; Building block: the augmented LLM; Agents | The loop, in Anthropic's own terms | First read | 4 |
| [R9 · Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) | Choosing the right tools | Few, well-scoped tools (2.3) | Refresher (from M2) | 1 |

**Courses, if you haven't done them** (+79 min at the Academy's times; not part of the module time):

- [R20 · Claude Platform 101](https://academy.claude.com/courses/claude-platform-101): “The agent loop explained”, “What is tool use?”. The loop, from first principles. 14 min
- [R2 · Building with the Claude API](https://anthropic.skilljar.com/claude-with-the-anthropic-api): “Introducing tool use”, “Handling message blocks”, “Sending tool results”, “Multi-turn conversations with tools”, “Implementing multiple turns”, “Using multiple tools”. The same loop, built step by step. 49 min
- [R18 · Tool use with the Messages API](https://academy.claude.com/courses/tool-use-with-the-messages-api): “Parallel tool calling: Cut the latency”. Several tool calls in one response. 10 min
- [R4 · Introduction to Model Context Protocol](https://anthropic.skilljar.com/introduction-to-model-context-protocol): “MCP clients”. What sdk_server.py builds for M3b. 6 min

**⏩ Extended** (full path, +3 min):

- [R12 · Agent SDK docs](https://code.claude.com/docs/en/agent-sdk/sessions): Sessions. For the 1.7 stretch. 3 min

### 🧰 Files

| File | Status | You will |
|---|---|---|
| `src/support_agent/loop_raw.py` → `execute_tool_calls()`, `run_conversation()` | `TODO(M3)` (`run_conversation` raises `NotImplementedError`) | Build the `tool_result` blocks, the `stop_reason` branches and the forced handoff |
| `src/support_agent/agent.py` → `build_options()` | `TODO(M3)` (prompt, model and endpoint already set) | Add the server, allowed tools, no built-ins, hooks, no settings, a turn cap |
| `src/support_agent/sdk_server.py`, `config.py`, `cli.py` | Provided | Read `sdk_server.py`: how the registry becomes MCP tools |
| `tests/test_m3_loop.py` | Provided (the spec) | Make it green. It uses a **fake client**, so it's free |

### 🛠 Steps

**M3a — the raw loop**

**1. Read the spec (2 min).** Open `tests/test_m3_loop.py` and read `FakeClient` and the first two tests.
They script the model's responses and check what your loop sends back.

```powershell
uv run python -m pytest -m m3 -q        # expect: 9 failed (0 passed)
```

**2. Return the tool results (3 min).** In `execute_tool_calls()`, append one `tool_result` block per
`tool_use` block.

<details><summary>💡 Nudge</summary>

R13 "Handle tool calls": the block has four keys, and its id must match the `tool_use` block's id.
</details>
<details><summary>✅ Answer</summary>

```python
results.append({"type": "tool_result", "tool_use_id": block.id,
                "content": json.dumps(payload), "is_error": is_error})
```

All the results of one assistant turn go back together in **one** user message.
</details>

**3. Branch on `stop_reason` (5 min).** Replace the `TODO(M3)` in `run_conversation()`:
`tool_use` → run the tools, append the results, loop again; `pause_turn` → loop again (the API paused a
long turn; sending the history back resumes it); `end_turn` → return the reply; `max_tokens` → return
the text marked as cut off; `refusal` → return `REFUSAL_REPLY` and stop; anything else → raise. Only
`tool_use` and `pause_turn` mean "the model isn't done": everything else ends the turn.

<details><summary>💡 Nudge</summary>

The docstring at the top of `loop_raw.py` lists the five stop reasons and what each one means.
</details>
<details><summary>🧩 Shape</summary>

```python
if response.stop_reason == "tool_use":
    ...                                     # run the tools, append ONE user message
    continue
if response.stop_reason == "pause_turn":
    continue
if response.stop_reason in ("end_turn", "stop_sequence"):
    return TurnResult(...)
...                                         # max_tokens, refusal, anything else
```
</details>
<details><summary>Why the SAFETY_LIMIT loop isn't the stop condition</summary>

`for _ in range(SAFETY_LIMIT)` only stops a runaway loop (for example a tool that always fails). In
normal operation the loop ends on `end_turn`. On the exam, an iteration cap as the *main* way to stop is
a wrong answer.
</details>

**4. Force the handoff after a blocked money action (5 min, task statement 2.3).** In the `tool_use`
branch, compare `len(state.current().denials)` before and after `execute_tool_calls()`. If it grew, a
money action was just blocked by policy (you'll write that rule in M4; the test fakes it): set
`tool_choice = FORCE_HANDOFF` for the **next** request, otherwise back to `None` (auto).

```powershell
uv run python -m pytest -m m3 -k "not sdk and not hook" -q
```

<details><summary>✅ Answer</summary>

```python
denials_before = len(state.current().denials)
messages.append({"role": "user", "content": execute_tool_calls(response.content, tool_calls, trace)})
tool_choice = FORCE_HANDOFF if len(state.current().denials) > denials_before else None
continue
```
</details>

**M3b — the Agent SDK**

**5. Configure the agent (8 min).** Complete `build_options()` from its docstring. Each option has a reason:

| Option | Why |
|---|---|
| `mcp_servers={SERVER_NAME: build_server()}` | Your tools, as an in-process MCP server |
| `allowed_tools=["mcp__support__*"]` | Pre-approve only your support tools |
| `tools=[]` | Remove Claude Code's built-in tools: a support agent has no use for Bash or Edit |
| `hooks=HOOKS` | Wired now (PreToolUse and PostToolUse), implemented in M4 |
| `setting_sources=[]` | Don't load your developer CLAUDE.md or settings into Pine |
| `max_turns=12` | A safety cap, like `SAFETY_LIMIT` |

```powershell
uv run python -m pytest -m m3 -q
```

**6. Run both loops for real (5 min).** This calls the model. **Predict first:** write down the tool
sequence you expect for G1 ("where is my order?") and G2 (a $120 return). Then run:

```powershell
uv run python evals/run_evals.py --only G1,G2 --engine raw -v
uv run python evals/run_evals.py --only G1,G2 -v
```

`-v` prints every tool call with its input and result. Compare with your prediction, and compare the two
loops: the sequences should match, because both use the same tools and prompt.

### ✅ Check

**1. Unit tests**

```powershell
uv run python -m pytest -m m3 -q        # expect: 9 passed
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

Under each reply the CLI prints the tools called, and any tool error or hook denial.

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

**`tool_choice`, side by side:**

| Value | The model must… | Use it when |
|---|---|---|
| `{"type": "auto"}` (default) | decide freely: a tool or plain text | normal turns |
| `{"type": "any"}` | call some tool, its choice | you need structured output but several schemas fit |
| `{"type": "tool", "name": "escalate_to_human"}` | call exactly this tool | the next step is decided in code, like this handoff |
| `{"type": "none"}` | not call tools | you want a plain-text answer |

The Agent SDK has no `tool_choice` option: there, the hook's deny reason redirects the model to
`escalate_to_human`, which is why that reason must say what to do next.
**Guide vs current docs:** current docs say forced (`tool`) and `any` aren't supported together with
extended thinking. On the exam, answer as the Exam Guide says: forcing a tool guarantees that call.

**Practise now**: ▶ [Open the M3 practice set (10 questions)](https://abou7abiba.github.io/ccar-f-workshops/CCAR-F_Exam_Simulator.html#set=w1-m3) · offline: `uv run --no-project python ..\tools\practice.py w1-m3`, or open your [local copy](../../docs/CCAR-F_Exam_Simulator.html#set=w1-m3) and pick **W1-M3** under Workshop sets

### 🆘 Troubleshooting

| Symptom | Fix |
|---|---|
| The SDK run fails but `--raw` works | Run `uv run python -m support_agent.config --ping-sdk`; for an endpoint that rejects extra fields set `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1` |
| The model calls tools named `mcp__support__…` but the eval shows short names | Expected: the runner strips the prefix |
| An error about tool_use ids | Every `tool_use` needs exactly one `tool_result` with the same id, in the next user message |

### ➕ Stretch (task statement 1.7)

⏩ Extended: in `cli.py`, print `result.session_id` after each turn, then look up `resume` in the
[sessions page](https://code.claude.com/docs/en/agent-sdk/sessions) and resume a conversation after
restarting the CLI. When would you `fork_session` instead?

**Checkpoint:** stuck? `git switch -c catch-up-m3 w1-m3`.
**Next:** [M4 Enforcement in code](m4-enforcement-in-code.md)
