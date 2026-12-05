import os

import pytest

os.environ.setdefault("SUPPORT_TODAY", "2026-12-01")

from support_agent import state  # noqa: E402
from support_agent.config import load_config  # noqa: E402

# Unit tests never call a model, so they use a fixed fake configuration, not your .env.
TEST_CFG = load_config({"LLM_PROVIDER": "anthropic", "ANTHROPIC_API_KEY": "sk-test-not-used"}, read_env_file=False)


@pytest.fixture(autouse=True)
def fresh_case():
    """Every test starts a new case with an empty ledger and no injected faults."""
    os.environ.pop("SUPPORT_FAULTS", None)
    state.reset()
    yield


def call(tool_name, **args):
    from support_agent.tools import run_tool
    return run_tool(tool_name, args)


def verify(email="omar.haddad@example.com", order_id="1042"):
    payload, is_error = call("get_customer", email=email, order_id=order_id)
    assert not is_error and payload["verified"], payload
    return payload
