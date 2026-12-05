"""M6 spec: a productivity skill, and the tool you generated with it (task statement 3.2)."""
from pathlib import Path

import pytest
import yaml

from conftest import call, verify
from support_agent.tools import TOOLS

pytestmark = pytest.mark.m6
W1 = Path(__file__).resolve().parents[1]
SKILL = W1 / ".claude/skills/new-tool/SKILL.md"


def test_skill_frontmatter():
    text = SKILL.read_text(encoding="utf-8")
    assert "TODO" not in text
    fm = yaml.safe_load(text.split("---")[1])
    assert fm["name"] == "new-tool" and len(fm["description"]) > 40
    assert fm.get("context") == "fork", "run the skill in a forked context so it doesn't fill your session"
    assert fm.get("argument-hint") and fm.get("allowed-tools")


def test_skill_teaches_the_house_rules():
    body = SKILL.read_text(encoding="utf-8").split("---", 2)[2]
    assert "TODO" not in body, "finish the skill body"
    assert "_require_verified_for_order" in body and "ToolError" in body and "tests/" in body
    assert "MONEY_TOOLS" in body, "a new money tool must be added to MONEY_TOOLS (the hook matcher follows it)"


def test_generated_tool_exists_and_is_described():
    assert "get_return_label" in TOOLS, "run /new-tool to add get_return_label"
    d = TOOLS["get_return_label"].description
    assert len(d) >= 200 and "not" in d.lower()


def test_generated_tool_behaves():
    payload, is_error = call("get_return_label", order_id="1042")
    assert is_error and payload["errorCategory"] == "permission"
    verify()
    payload, is_error = call("get_return_label", order_id="1042")
    assert not is_error and payload["label_id"].startswith("RL-")


def test_generated_tool_has_its_own_tests():
    assert (W1 / "tests/test_tool_get_return_label.py").exists()
