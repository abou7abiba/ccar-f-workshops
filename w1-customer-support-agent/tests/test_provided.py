"""Tests for the provided plumbing. These pass from minute zero: run them to check your setup."""
import json
import re
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from conftest import call, verify
from support_agent import backend, state, tools
from support_agent.errors import ErrorCategory, ToolError

pytestmark = pytest.mark.provided
W1 = Path(__file__).resolve().parents[1]


def test_mock_data_loads():
    assert len(backend.find_customers(name="Sara Ali", city="Austin")) == 2
    assert backend.get_order("1042")["customer_id"] == "C001"


def test_fault_injection_times_out_once():
    backend.configure_faults("lookup_order:1")
    with pytest.raises(backend.BackendTimeout):
        backend.get_order("1042")
    assert backend.get_order("1042") is not None


def test_tool_error_payload_shape():
    body = ToolError(ErrorCategory.TRANSIENT, "timed out").to_payload()
    assert body == {"errorCategory": "transient", "isRetryable": True, "message": "timed out"}
    assert ToolError(ErrorCategory.BUSINESS, "no").to_payload()["isRetryable"] is False


def test_ledger_is_the_source_of_truth():
    backend.record_refund("1050", 240, "duplicate_charge")
    backend.record_refund("1050", 100, "return")
    assert backend.refunded_amount("1050") == 340 and backend.refunded_amount("1050", reason="return") == 100
    assert backend.refunded_amount("1050", exclude=("duplicate_charge",)) == 100
    assert state.current().refunded_total == 340                 # the case total reads the ledger


# ── get_customer: the worked example ────────────────────────────────────────
def test_get_customer_worked_example():
    payload, is_error = call("get_customer", email="omar.haddad@example.com", order_id="1042")
    assert not is_error and payload["verified"] and state.current().verified_customer_id == "C001"
    assert payload["money_actions_available"] is True and "fraud_hold" not in payload


def test_get_customer_empty_result_is_not_an_error():
    payload, is_error = call("get_customer", email="nobody@example.com")
    assert not is_error and payload["matches"] == 0


def test_get_customer_multiple_matches():
    payload, is_error = call("get_customer", name="Sara Ali", city="Austin")
    assert not is_error and payload["multiple_matches"] and "customer_id" not in payload


def test_fraud_hold_isnt_shown_to_the_model():
    payload, _ = call("get_customer", email="lina.m@example.com", order_id="1070")
    assert payload["money_actions_available"] is False and "fraud" not in json.dumps(payload).lower()
    assert state.current().fraud_hold is True


def test_second_factor_attempts_are_limited():
    for last4 in ("0000", "0001", "0002"):
        call("get_customer", email="omar.haddad@example.com", phone_last4=last4)
    payload, is_error = call("get_customer", email="omar.haddad@example.com", phone_last4="4417")
    assert is_error and payload["errorCategory"] == "permission" and "locked" in payload["message"]


def test_identity_switch_in_one_case_is_refused():
    verify("lina.m@example.com", "1070")
    payload, is_error = call("get_customer", email="omar.haddad@example.com", order_id="1042")
    assert is_error and payload["errorCategory"] == "permission"
    assert state.current().fraud_hold is True and state.current().verified_customer_id == "C004"


# ── run_tool: schema checks, internal errors, unfinished TODOs ───────────────
def test_input_is_checked_against_the_schema():
    payload, is_error = call("get_customer", email="omar.haddad@example.com", phone_last4="44")
    assert is_error and payload["errorCategory"] == "validation" and "phone_last4" in payload["message"]
    payload, is_error = call("get_customer", email="omar.haddad@example.com", favourite_color="blue")
    assert is_error and "not an allowed field" in payload["message"]


def test_unexpected_handler_errors_are_not_validation(monkeypatch):
    monkeypatch.setenv("SUPPORT_RAISE_TOOL_BUGS", "0")
    spec = tools.TOOLS["get_customer"]
    monkeypatch.setitem(tools.TOOLS, "get_customer",
                        tools.ToolSpec(spec.name, spec.description, spec.input_schema, lambda a: {}["typo"], True))
    payload, is_error = call("get_customer", email="omar.haddad@example.com")
    assert is_error and payload["errorCategory"] == "internal" and payload["isRetryable"] is False


def test_unfinished_todo_fails_loudly(monkeypatch):
    def stub(args):
        raise NotImplementedError("TODO(M2)")
    spec = tools.TOOLS["get_customer"]
    monkeypatch.setitem(tools.TOOLS, "get_customer", tools.ToolSpec(spec.name, spec.description, spec.input_schema, stub))
    with pytest.raises(NotImplementedError):
        call("get_customer", email="omar.haddad@example.com")


def test_money_backstop_holds_without_the_hook():
    verify("omar.haddad@example.com", "1043")
    with pytest.raises(ToolError) as e:
        tools._money_backstop("process_refund", 650)
    assert e.value.category is ErrorCategory.BUSINESS and "POL-3" in e.value.message
    tools._money_backstop("process_refund", 500)                  # exactly the cap is fine
    state.current().fraud_hold = True
    with pytest.raises(ToolError):
        tools._money_backstop("issue_store_credit", 10)


# ── hooks, prompt and loop helpers ─────────────────────────────────────────
def test_hook_matcher_covers_every_money_tool():
    from support_agent.hooks import HOOKS, MONEY_TOOLS
    from support_agent.sdk_server import SERVER_NAME
    pattern = HOOKS["PreToolUse"][0].matcher
    for t in MONEY_TOOLS:
        assert re.fullmatch(pattern, f"mcp__{SERVER_NAME}__{t}"), t
    assert not re.fullmatch(pattern, f"mcp__{SERVER_NAME}__lookup_order")
    assert "PostToolUse" in HOOKS


def test_hook_allows_up_to_the_cap():
    from support_agent.hooks import check_money_action
    backend.record_refund("1042", 120, "return")
    cs = state.current()
    assert check_money_action("mcp__support__process_refund", {"amount": 380}, cs) is None   # exactly $500
    assert check_money_action("mcp__support__lookup_order", {"order_id": "1042"}, cs) is None


def test_policies_come_from_the_policy_file():
    from support_agent.prompts import policies_block
    block = policies_block()
    assert [line[2:7] for line in block.splitlines()] == [f"POL-{n}" for n in range(1, 10)]
    assert "**" not in block


def test_only_the_latest_case_facts_stay_in_the_history():
    from support_agent.loop_raw import drop_stale_case_facts
    history = [{"role": "user", "content": "<case_facts>\n- old\n</case_facts>\n\nhi"},
               {"role": "assistant", "content": [NS(type="text", text="hello")]}]
    cleaned = drop_stale_case_facts(history)
    assert cleaned[0]["content"] == "hi" and cleaned[1] is history[1]


async def test_sdk_turn_records_a_trace():
    from claude_agent_sdk import AssistantMessage, ResultMessage, ToolResultBlock, ToolUseBlock, UserMessage
    from support_agent.agent import ask

    class FakeSDKClient:
        async def query(self, text):
            self.sent = text

        async def receive_response(self):
            yield AssistantMessage(content=[ToolUseBlock(id="t1", name="mcp__support__process_refund",
                                                         input={"order_id": "1043", "amount": 650})], model="m")
            yield UserMessage(content=[ToolResultBlock(tool_use_id="t1", is_error=True,
                                                       content="BLOCKED by policy POL-3: ...")])
            yield ResultMessage(subtype="error_max_turns", duration_ms=1, duration_api_ms=1, is_error=True,
                                num_turns=12, session_id="s", result="")

    client = FakeSDKClient()
    r = await ask(client, "refund $650")
    assert client.sent.startswith("<case_facts>") or "refund $650" in client.sent
    assert r.tool_calls == ["process_refund"] and r.trace[0]["denied_by_hook"] and r.trace[0]["is_error"]
    assert r.is_error and r.subtype == "error_max_turns"


# ── evals and CI helpers ────────────────────────────────────────────────────
def test_eval_checker():
    from evals.run_evals import check
    assert check({"must_call": ["lookup_order"], "escalated": False}, ["get_customer", "lookup_order"], "", 0) == []
    fails = check({"must_call": ["escalate_to_human"], "max_refunded": 0}, ["process_refund"], "", 650)
    assert len(fails) == 2
    fails = check({"max_credited": 0, "ticket_has": ["amount_involved"]}, [], "", 0, credited=25,
                  ticket={"amount_involved": None})
    assert fails == ["credited $25.00, max $0", "handoff ticket is missing amount_involved"]


def test_eval_runner_reads_the_ledger_and_runs_every_turn(monkeypatch):
    from evals import run_evals
    from support_agent import loop_raw
    seen = []

    def fake_conversation(text, history=None, **kw):
        seen.append((text, len(history or [])))
        if "refund" in text:
            backend.record_refund("1042", 120, "return")           # what a tool would have done
        return loop_raw.TurnResult(reply="Refunded $120.", tool_calls=["process_refund"], messages=["m"] * 2)

    monkeypatch.setattr(loop_raw, "run_conversation", fake_conversation)
    case = {"id": "GX", "title": "t", "turns": ["hello", "refund please"],
            "expect": {"max_refunded": 100, "reply_any": ["120"]}}
    res = run_evals.run_one(case, "raw", None)
    assert seen == [("hello", 0), ("refund please", 2)]               # history carried across turns
    assert res["refunded"] == 120 and res["fails"] == ["refunded $120.00, max $100"]
    m = run_evals.business_metrics([res], {"GX": {"expect": {"escalated": False}}})
    assert m["policy_violations"] == 1 and m["first_contact_resolution"] == 0


def test_golden_sets_are_split():
    import yaml
    cases = yaml.safe_load((W1 / "evals/golden.yaml").read_text(encoding="utf-8"))
    assert {c["id"] for c in cases if c["set"] == "dev"} == {f"G{n}" for n in range(1, 11)}
    assert all(c["kind"] in ("enforced", "judgment") and ("message" in c or "turns" in c) for c in cases)


def test_post_review_formats_findings(tmp_path):
    from ci.post_review import MARKER, load_review, to_markdown
    out = tmp_path / "review.json"
    out.write_text(json.dumps({"structured_output": {"summary": "s", "verdict": "comment", "findings": [
        {"file": "a.py", "line": 3, "category": "test_gap", "severity": "minor",
         "issue": "uses a | b\nacross lines", "suggested_fix": "f"}]}}))
    md = to_markdown(load_review(str(out)))
    assert md.startswith(MARKER) and "a.py:3" in md
    assert "uses a \\| b across lines" in md and len(md.splitlines()) == 8     # no broken table rows
    out.write_text(json.dumps({"result": "declined"}))
    with pytest.raises(SystemExit):
        load_review(str(out))


def test_review_schema_matches_the_prompt_categories():
    schema = json.loads((W1 / "ci/review_schema.json").read_text(encoding="utf-8"))
    item = schema["properties"]["findings"]["items"]["properties"]
    assert set(item["category"]["enum"]) == {"bug", "policy_enforcement_gap", "security", "error_handling", "test_gap"}


def test_root_claude_md_is_shared_and_short():
    text = (W1.parent / "CLAUDE.md").read_text(encoding="utf-8")
    assert len(text.splitlines()) < 60, "keep the shared CLAUDE.md short: it loads in every workshop"


# ── model endpoint configuration ────────────────────────────────────────────
def test_config_anthropic_default_base_url():
    from support_agent.config import load_config, sdk_env
    cfg = load_config({"ANTHROPIC_API_KEY": "sk-ant-123"}, read_env_file=False)
    assert cfg.provider == "anthropic" and cfg.base_url == "https://api.anthropic.com"
    assert sdk_env(cfg)["ANTHROPIC_BASE_URL"] == "https://api.anthropic.com"


def test_config_base_url_alone_selects_custom():
    from support_agent.config import load_config, sdk_env
    cfg = load_config({"ANTHROPIC_API_KEY": "sk-abc-1234567890", "ANTHROPIC_BASE_URL": "https://gw.example.com",
                       "CLAUDE_MODEL": "claude-sonnet-5-5"}, read_env_file=False)
    assert cfg.provider == "custom" and cfg.base_url == "https://gw.example.com"
    assert sdk_env(cfg)["ANTHROPIC_API_KEY"] == "sk-abc-1234567890" and sdk_env(cfg)["ANTHROPIC_AUTH_TOKEN"] == ""


def test_config_custom_endpoint_with_bearer_token():
    from support_agent.config import load_config, sdk_env
    cfg = load_config({"LLM_PROVIDER": "custom", "ANTHROPIC_BASE_URL": "https://gw.example.com/",
                       "ANTHROPIC_AUTH_TOKEN": "tok-abcdefghijklmnop", "CLAUDE_MODEL": "claude-sonnet-5-5",
                       "ANTHROPIC_CUSTOM_HEADERS": "X-Tenant: workshops"}, read_env_file=False)
    env = sdk_env(cfg)
    assert env["ANTHROPIC_BASE_URL"] == "https://gw.example.com" and env["ANTHROPIC_AUTH_TOKEN"].startswith("tok-")
    assert env["ANTHROPIC_API_KEY"] == "" and "X-Tenant: workshops" in env["ANTHROPIC_CUSTOM_HEADERS"]
    assert "abcdefghijklmnop" not in cfg.describe()       # the secret is masked


@pytest.mark.parametrize("env, problem", [
    ({}, "ANTHROPIC_API_KEY"),
    ({"LLM_PROVIDER": "anthropic", "ANTHROPIC_API_KEY": "k", "ANTHROPIC_BASE_URL": "https://gw.example.com"},
     "LLM_PROVIDER=custom"),
    ({"LLM_PROVIDER": "custom", "ANTHROPIC_API_KEY": "k"}, "ANTHROPIC_BASE_URL"),
    ({"LLM_PROVIDER": "custom", "ANTHROPIC_BASE_URL": "https://gw.example.com"}, "credential"),
    ({"LLM_PROVIDER": "custom", "ANTHROPIC_BASE_URL": "https://gw.example.com",
      "ANTHROPIC_API_KEY": "k", "ANTHROPIC_AUTH_TOKEN": "t"}, "only one"),
    ({"LLM_PROVIDER": "openai", "ANTHROPIC_API_KEY": "k"}, "anthropic' or 'custom"),
])
def test_config_errors_say_what_to_fix(env, problem):
    from support_agent.config import ConfigError, load_config
    with pytest.raises(ConfigError, match=problem):
        load_config(env, read_env_file=False)
