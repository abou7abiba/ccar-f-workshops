"""Tests for the provided plumbing. These pass from minute zero: run them to check your setup."""
import json

import pytest

from conftest import call
from support_agent import backend, state
from support_agent.errors import ErrorCategory, ToolError

pytestmark = pytest.mark.provided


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


def test_get_customer_worked_example():
    payload, is_error = call("get_customer", email="omar.haddad@example.com", order_id="1042")
    assert not is_error and payload["verified"] and state.current().verified_customer_id == "C001"


def test_get_customer_empty_result_is_not_an_error():
    payload, is_error = call("get_customer", email="nobody@example.com")
    assert not is_error and payload["matches"] == 0


def test_get_customer_multiple_matches():
    payload, is_error = call("get_customer", name="Sara Ali", city="Austin")
    assert not is_error and payload["multiple_matches"] and "customer_id" not in payload


def test_eval_checker():
    from evals.run_evals import check
    assert check({"must_call": ["lookup_order"], "escalated": False}, ["get_customer", "lookup_order"], "", 0) == []
    fails = check({"must_call": ["escalate_to_human"], "max_refunded": 0}, ["process_refund"], "", 650)
    assert len(fails) == 2


def test_post_review_formats_findings(tmp_path):
    from ci.post_review import load_review, to_markdown
    out = tmp_path / "review.json"
    out.write_text(json.dumps({"structured_output": {"summary": "s", "verdict": "comment", "findings": [
        {"file": "a.py", "line": 3, "category": "test_gap", "severity": "minor", "issue": "i", "suggested_fix": "f"}]}}))
    assert "a.py:3" in to_markdown(load_review(str(out)))
    out.write_text(json.dumps({"result": "declined"}))
    with pytest.raises(SystemExit):
        load_review(str(out))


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
