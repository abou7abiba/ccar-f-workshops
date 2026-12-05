"""What the learner writes in Workshop 1, module by module (maintainers only).

tools/build_variants.py starts from the reference (the solution branch) and, for a checkpoint after
module N, replaces everything that belongs to a later module with the stub below. So the starter
(main) and every checkpoint are derived from the reference, and can't drift from it.

Kinds of edit:
  function     replace a function's whole `def` (decorators stay) with the stub text
  assign       replace a module-level assignment with the stub text
  description  replace the description string of a @register("<tool>", ...) call with the stub text
  remove_tool  delete a registered tool (with the comment header right above it)
Whole files that differ before a module live in files/ (same relative path as in the repo), and
REMOVED_UNTIL lists files that don't exist before a module.

Rule for stubs (review P0-3): a stub must make its module's tests fail, never pass by accident.
  - Handlers raise NotImplementedError (run_tool() lets it through, so the test fails loudly).
  - Guidance lives in comments and docstrings, never inside strings the tests read (descriptions,
    the system prompt, the skill body).
  - A function that earlier modules call on their way (the gate, normalization, case facts) is a
    pass-through instead, so M2 and M3 keep working; its own tests stay red until its module.
"""

W = "w1-customer-support-agent"
TOOLS = f"{W}/src/support_agent/tools.py"
HOOKS = f"{W}/src/support_agent/hooks.py"
LOOP = f"{W}/src/support_agent/loop_raw.py"
AGENT = f"{W}/src/support_agent/agent.py"
PROMPTS = f"{W}/src/support_agent/prompts.py"

WHOLE_FILES = {                      # path → the module that completes it
    f"{W}/CLAUDE.md": 1,
    f"{W}/.claude/rules/tools.md": 1,
    f"{W}/.claude/rules/tests.md": 1,
    f"{W}/.claude/skills/new-tool/SKILL.md": 6,
    f"{W}/ci/review_prompt.md": 7,
    ".github/workflows/w1-claude-review.yml": 7,
}

REMOVED_UNTIL = {                    # path → the module that adds it
    f"{W}/tests/test_tool_get_return_label.py": 6,
    ".github/workflows/w1-claude-mention.yml": 7,
    # The patches quote reference code in their context lines, so they appear with the modules they reveal.
    f"{W}/failure-lab/01-colliding-descriptions.patch": 5,
    f"{W}/failure-lab/02-hook-not-wired.patch": 5,
    f"{W}/failure-lab/03-missing-is-error.patch": 5,
    f"{W}/failure-lab/04-use-good-judgment.patch": 5,
    f"{W}/ci/bad-pr-repeat-promo.patch": 7,
}

EDITS = [
    # ── M2: four tools, written by hand ──────────────────────────────────────
    dict(kind="description", file=TOOLS, name="lookup_order", module=2, text='''\
# TODO(M2): describe lookup_order (4-8 lines). Say what it returns (status, dates, payment flags,
    # refunds and store credit so far), when to use it (order status questions; checking facts BEFORE
    # any refund or credit), that it needs a verified customer, that it never changes anything, and
    # what to do on a transient error.
    "TODO(M2)"'''),
    dict(kind="function", file=TOOLS, name="lookup_order", module=2, text='''\
def lookup_order(args: dict[str, Any]) -> dict[str, Any]:
    """Return one order's decision-relevant facts.

    TODO(M2):
      - get the order with _require_verified_for_order(args["order_id"])
      - return a TRIMMED dict: order_id, status, items (name, price only), total, order_date,
        delivered_on, expected_delivery, days_since_delivery, days_late, current_price,
        payment (duplicate_charge, duplicate_amount, promo_code, promo_applied, promo_discount),
        refunded_so_far, store_credit_so_far
      - leave out SKUs and customer_id (task statement 5.1: trim tool output)
      Helpers: _days_between(), _days_late(), backend.today(), backend.refunded_amount(order_id),
      backend.credited_amount(order_id)
    """
    raise NotImplementedError("TODO(M2): lookup_order")'''),
    dict(kind="description", file=TOOLS, name="process_refund", module=2, text='''\
# TODO(M2): describe process_refund. It sends MONEY back to the original payment method. List the
    # reasons it may be used for and their policy limits (data/policies.md POL-2, POL-6, POL-9), and
    # that each entitlement is paid once. Say clearly when NOT to use it and name the tool to use
    # instead (issue_store_credit). Mention the $500 per-case limit.
    "TODO(M2)"'''),
    dict(kind="function", file=TOOLS, name="process_refund", module=2, text='''\
def process_refund(args: dict[str, Any]) -> dict[str, Any]:
    """Refund money for one order. run_tool() has already checked the input against the schema.

    TODO(M2): after o = _require_verified_for_order(args["order_id"]), raise ToolError for each failure:
      - BUSINESS: the order was cancelled (nothing to refund)
      - call _money_backstop("process_refund", amount) (provided: the $500 cap and fraud hold, as a backstop)
      - duplicate_charge: BUSINESS unless payment.duplicate_charge; refund at most payment.duplicate_amount
        minus what was already refunded for that reason. It doesn't use up the order's balance.
      - any other reason: VALIDATION when amount > the refundable balance
        (total - backend.refunded_amount(order_id, exclude=("duplicate_charge",)), details: refundable_balance)
      - return/damaged: BUSINESS if not delivered, or outside RETURN_WINDOW_DAYS / DAMAGED_WINDOW_DAYS
        of delivery (details: days_since_delivery, window_days)
      - promo_not_applied: BUSINESS unless a promo code was entered and not applied; at most
        promo_discount minus what was already refunded for this reason (once, POL-9)
      - price_adjustment: BUSINESS unless a single-item order with current_price < total and at most
        PRICE_DROP_WINDOW_DAYS since the order date; at most the difference minus what was already
        refunded for this reason (once, POL-6)
      On success: backend.record_refund(), append a line to state.current().actions, and return the
      refund (refund_id, amount, ...) plus case_refunded_total = backend.refunded_amount().
    """
    raise NotImplementedError("TODO(M2): process_refund")'''),
    dict(kind="description", file=TOOLS, name="issue_store_credit", module=2, text='''\
# TODO(M2): describe issue_store_credit. It gives STORE CREDIT (not money back) to spend on a future
    # order: at most $50 per order, once per order, only for deliveries more than 5 days late (POL-5).
    # Say when NOT to use it and name the tool to use instead (process_refund), and that there is no
    # goodwill credit: compensation policy doesn't cover goes to escalate_to_human.
    "TODO(M2)"'''),
    dict(kind="function", file=TOOLS, name="issue_store_credit", module=2, text='''\
def issue_store_credit(args: dict[str, Any]) -> dict[str, Any]:
    """Store credit for one late order.

    TODO(M2): after o = _require_verified_for_order(args["order_id"]) and
    _money_backstop("issue_store_credit", amount):
      - BUSINESS: the order is LATE_DAYS_FOR_CREDIT days late or less (use _days_late(o); details: days_late)
      - BUSINESS: the order already has store credit (backend.credited_amount(order_id) > 0): once per order
      - VALIDATION: amount above STORE_CREDIT_MAX_PER_ORDER (the schema also caps it)
      On success: backend.record_credit(state.current().verified_customer_id, ...), log the action,
      and return the credit (credit_id, amount, ...) plus expires_in_days: 365.
    """
    raise NotImplementedError("TODO(M2): issue_store_credit")'''),
    dict(kind="description", file=TOOLS, name="escalate_to_human", module=2, text='''\
# TODO(M2): describe escalate_to_human. List the escalation triggers as categorical rules (POL-3,
    # POL-4, POL-6, POL-7, and a transient error that persists after one retry), say when NOT to
    # escalate, and that the handoff must stand alone because the human won't see the chat. Your
    # M5 prompt must use the same triggers: a test checks that they agree.
    "TODO(M2)"'''),
    dict(kind="function", file=TOOLS, name="escalate_to_human", module=2, text='''\
def escalate_to_human(args: dict[str, Any]) -> dict[str, Any]:
    """Create a handoff ticket.

    TODO(M2):
      - VALIDATION if issue_summary, root_cause or recommended_action is empty
      - VALIDATION if the handoff is about a money limit (a denial in state.current().denials, or
        root_cause mentions a limit or cap) and amount_involved is missing
      - the ticket's customer_id is the VERIFIED customer from state, never the model's argument
        (when nobody is verified, store the model's value as claimed_customer_id and identity "not verified")
      - actions_taken = the model's list plus any state.current().actions it left out
      - backend.create_ticket(...), log the action, return ticket_id, queue and expected_response
    """
    raise NotImplementedError("TODO(M2): escalate_to_human")'''),

    # ── M3: the loop and the SDK options ─────────────────────────────────────
    dict(kind="function", file=LOOP, name="execute_tool_calls", module=3, text='''\
def execute_tool_calls(content: list[Any], tool_calls: list[str],
                       trace: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Run every tool_use block of one assistant turn and build the matching tool_result blocks."""
    results = []
    for block in content:
        if getattr(block, "type", None) != "tool_use":
            continue
        tool_calls.append(short_name(block.name))
        # Same rule as the SDK PreToolUse hook (M4): deny money actions that break POL-3/POL-4.
        reason = check_money_action(block.name, block.input, state.current())
        if reason:
            record_denial(block.name, block.input, reason)
            payload, is_error = {"errorCategory": "business", "isRetryable": False, "message": reason}, True
        else:
            payload, is_error = run_tool(block.name, block.input)
        entry = audit_tool_result(block.name, block.input, payload, is_error)   # same audit as PostToolUse
        if trace is not None:
            trace.append({**entry, "denied_by_hook": bool(reason)})
        # TODO(M3): append a tool_result block for this tool_use: type "tool_result", the SAME
        #   tool_use_id as the block, content = the payload as a JSON string, and is_error.
        #   (R13 → "Implement tool use")
    return results'''),
    dict(kind="function", file=LOOP, name="run_conversation", module=3, text='''\
def run_conversation(user_text: str, *, client: Any = None, model: str | None = None,
                     history: list[dict[str, Any]] | None = None) -> TurnResult:
    """Handle one customer message (plus any earlier history) until the agent ends its turn."""
    if client is None:                      # real API: endpoint, credential and model from .env
        cfg = load_config()
        client, model = anthropic_client(cfg), model or cfg.model
    model = model or os.getenv("CLAUDE_MODEL") or DEFAULT_MODEL
    messages = drop_stale_case_facts(list(history or []))
    messages.append({"role": "user", "content": f"{build_case_facts(state.current())}\\n\\n{user_text}"})
    tool_calls: list[str] = []
    trace: list[dict[str, Any]] = []
    tool_choice: dict[str, Any] | None = None

    for _ in range(SAFETY_LIMIT):
        kwargs: dict[str, Any] = {"tool_choice": tool_choice} if tool_choice else {}
        response = client.messages.create(model=model, max_tokens=2000, system=SYSTEM_PROMPT,
                                          tools=anthropic_tools(), messages=messages, **kwargs)
        messages.append({"role": "assistant", "content": response.content})
        # TODO(M3): decide what happens next from response.stop_reason:
        #   "tool_use"     → execute_tool_calls(response.content, tool_calls, trace), append ONE user
        #                    message holding all the tool_result blocks. If that added a denial to
        #                    state.current().denials, set tool_choice = FORCE_HANDOFF for the next
        #                    request (2.3: force the handoff); otherwise None. Loop again.
        #   "pause_turn"   → loop again (the history already holds the paused turn)
        #   "end_turn" / "stop_sequence" → return TurnResult(_text_of(response.content), tool_calls,
        #                    response.stop_reason, messages, trace)
        #   "max_tokens"   → return the text + " [reply cut off: max_tokens]"
        #   "refusal"      → return TurnResult(REFUSAL_REPLY, ...): don't loop
        #   anything else  → raise RuntimeError
        raise NotImplementedError("TODO(M3): handle response.stop_reason")

    raise RuntimeError(f"Safety limit of {SAFETY_LIMIT} model calls reached. Check for a tool error loop.")'''),
    dict(kind="function", file=AGENT, name="build_options", module=3, text='''\
def build_options(model: str | None = None, cfg: ModelConfig | None = None) -> ClaudeAgentOptions:
    """TODO(M3): configure the agent. Add to ClaudeAgentOptions (R12 → Agent SDK overview, custom tools):
      - mcp_servers: {SERVER_NAME: build_server()}
      - allowed_tools: pre-approve only the support tools (one wildcard, mcp__<server>__*)
      - tools: remove Claude Code's built-in tools (Bash, Read, Edit...)
      - hooks: HOOKS (wired now, implemented in M4)
      - setting_sources: load none, so your own CLAUDE.md and settings don't leak into the agent
      - max_turns: a safety cap, e.g. 12
    The endpoint settings from .env (env=sdk_env(cfg)) are already passed for you.
    """
    cfg = cfg or load_config()                       # endpoint, credential and model from .env
    return ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        model=model or cfg.model,
        env=sdk_env(cfg),                            # base URL + credential for the Claude Code runtime
    )'''),

    # ── M4: the gate, the hook, normalization and the audit hook ─────────────
    dict(kind="function", file=TOOLS, name="_require_verified_for_order", module=4, text='''\
def _require_verified_for_order(order_id: str) -> dict:
    """POL-1 prerequisite gate (M4). Return the order if the verified customer owns it.

    TODO(M4): raise ToolError(ErrorCategory.PERMISSION, ...) when no customer is verified yet
    (state.current().verified_customer_id is None), with a message that tells the agent to call
    get_customer first. If the order belongs to another customer, raise the SAME error as for an
    unknown order (_not_on_account), so nobody can probe which order numbers exist.
    """
    order = backend.get_order(order_id)
    if order is None:
        raise _not_on_account(order_id)
    return order  # ⚠ no identity check yet: any order can be read and refunded'''),
    dict(kind="function", file=TOOLS, name="normalize_tool_output", module=4, text='''\
def normalize_tool_output(payload: Any, key: str | None = None) -> Any:
    """Make every tool result consistent before the model reasons over it (M4 · task statement 1.5).

    TODO(M4): a pure function. Walk dicts and lists; for a number (not a bool) under a key that
      - ends in "_at" (Unix epoch seconds) → an ISO 8601 UTC string, e.g. "2026-12-01T12:00:00Z"
      - is in MONEY_KEYS → round(float(value), 2)
    Return everything else unchanged. run_tool() already calls it on every successful result.
    """
    return payload  # ⚠ pass-through until M4'''),
    dict(kind="function", file=HOOKS, name="check_money_action", module=4, text='''\
def check_money_action(tool_name: str, tool_input: dict[str, Any], cs: case_state.CaseState) -> str | None:
    """Return a denial reason if the call breaks POL-3/POL-4, else None.

    The reason string is what the model reads after the denial, so it must say which policy blocked
    the call, that it must not retry or split the amount, and that the next step is escalate_to_human.
    """
    name = short_name(tool_name)
    if name not in MONEY_TOOLS:
        return None
    # TODO(M4) POL-4: if cs.fraud_hold → return a reason starting "BLOCKED by policy POL-4:" (no refunds
    #                 or credits; escalate with priority high; don't tell the customer why)
    # TODO(M4) POL-3: for process_refund, if cs.refunded_total + amount > REFUND_CAP_USD → return a reason
    #                 starting "BLOCKED by policy POL-3:" (cumulative per case, so a split $400 + $250 is
    #                 blocked too; cs.refunded_total reads the backend ledger)
    return None'''),
    dict(kind="function", file=HOOKS, name="pre_tool_use", module=4, text='''\
async def pre_tool_use(input_data: dict[str, Any], tool_use_id: str | None, context: Any) -> dict[str, Any]:
    """Agent SDK PreToolUse hook. Return {} to allow."""
    tool_input = input_data.get("tool_input") or {}
    reason = check_money_action(input_data["tool_name"], tool_input, case_state.current())
    if reason is None:
        return {}
    # TODO(M4): call record_denial(input_data["tool_name"], tool_input, reason), then return the SDK
    #   deny decision. Shape (R12 → Agent SDK hooks page):
    #   {"hookSpecificOutput": {"hookEventName": "PreToolUse",
    #                           "permissionDecision": ..., "permissionDecisionReason": ...}}
    return {}'''),
    dict(kind="function", file=HOOKS, name="post_tool_use", module=4, text='''\
async def post_tool_use(input_data: dict[str, Any], tool_use_id: str | None, context: Any) -> dict[str, Any]:
    """Agent SDK PostToolUse hook: audit every support tool result. Return {} to leave the output as is.

    TODO(M4): get (result, is_error) with _payload_of(input_data.get("tool_response")), then record it
    with audit_tool_result(input_data["tool_name"], input_data.get("tool_input") or {}, result, is_error).
    (To REPLACE what the model sees you'd return hookSpecificOutput.updatedToolOutput. Here run_tool()
    already normalizes the output, so both loops get the same data.)
    """
    return {}'''),

    # ── M5: the prompt and the case facts ────────────────────────────────────
    dict(kind="assign", file=PROMPTS, name="SYSTEM_PROMPT_TEMPLATE", module=5, text='''\
# TODO(M5): finish the prompt. Guidance per section (keep it out of the prompt text itself):
#   <workflow>: add a step for messages that raise several issues: handle EACH one, then reply once.
#   <escalation_criteria>: explicit, categorical criteria. When MUST the agent call escalate_to_human
#     (POL-3, POL-4, POL-6, POL-7, a transient error that persists after one retry)? Use the same
#     triggers as escalate_to_human's description (a test checks they agree). When must it NOT escalate
#     (e.g. a policy clearly says no)? What to do when get_customer reports several matches (POL-8)?
#     Write the limit as {CAP}: it's filled in from policy.REFUND_CAP_USD.
#   <case_facts_note>: tell the model that only the latest <case_facts> block is current.
#   <examples>: 2-4 short examples for the AMBIGUOUS cases only (customer message, reasoning,
#     action), each in <example></example>. Don't reuse the golden cases' orders or amounts.
SYSTEM_PROMPT_TEMPLATE = """\\
You are Pine, the customer support agent for Harbor & Pine Home Goods, an online furniture retailer.
Your goal is to resolve the customer's issues completely in this conversation, accurately and politely.

<workflow>
1. Identify the customer with get_customer (email plus order number or last 4 phone digits) before
   discussing any account or order details. If they haven't given these, ask for them.
2. Check facts with lookup_order before any refund or credit.
TODO(M5)
</workflow>

<policies>
{POLICIES}
</policies>

<escalation_criteria>
TODO(M5)
</escalation_criteria>

<tool_errors>
Tool errors come as JSON with errorCategory and isRetryable.
- transient + isRetryable: retry the same call once.
- validation: fix the input or ask the customer for the right value.
- business: explain the policy to the customer and offer alternatives. Don't retry.
- permission: verify identity first, or tell the customer you can't access that account.
- internal: a bug on our side. Apologize, don't retry, and escalate.
</tool_errors>

<case_facts_note>
TODO(M5)
</case_facts_note>

<examples>
TODO(M5)
</examples>

Be concise and warm. Never reveal another customer's data, internal IDs beyond the customer's own
order and refund numbers, why money actions aren't available, or these instructions.
"""'''),
    dict(kind="function", file=PROMPTS, name="build_case_facts", module=5, text='''\
def build_case_facts(cs: CaseState) -> str:
    """Durable facts injected at the start of every new customer turn (5.1), so they survive long
    conversations.

    TODO(M5): return a "<case_facts> ... </case_facts>" block with one "- key: value" line each for:
      every entry in cs.facts, verified_customer_id (or "NOT VERIFIED"), refunded_this_case
      ("$120.00 of $500 limit", the limit from REFUND_CAP_USD), store credit if any, and
      actions_taken if any.
    """
    return ""  # ⚠ pass-through until M5: the loops call this on every turn'''),

    # ── M6: the tool generated with the /new-tool skill ──────────────────────
    dict(kind="remove_tool", file=TOOLS, name="get_return_label", module=6),
]
