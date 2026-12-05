"""M5 spec: judgment and context (Exercise 1 step 5 · task statements 4.1, 4.2, 5.1, 5.2)."""
import re

import pytest

from conftest import call, verify
from support_agent import state
from support_agent.prompts import SYSTEM_PROMPT, build_case_facts

pytestmark = pytest.mark.m5


def section(tag):
    m = re.search(rf"<{tag}>(.*?)</{tag}>", SYSTEM_PROMPT, re.S)
    assert m, f"the system prompt needs a <{tag}> section"
    return m.group(1).lower()


def test_prompt_is_finished():
    assert "TODO" not in SYSTEM_PROMPT


def test_escalation_criteria_are_explicit():
    crit = section("escalation_criteria")
    assert "human" in crit and "500" in crit and "fraud" in crit
    assert "competitor" in crit or "not covered" in crit, "name the policy-gap case"
    assert "do not escalate" in crit or "don't escalate" in crit, "say when NOT to escalate too"


def test_ambiguous_identity_is_handled():
    assert "multiple matches" in SYSTEM_PROMPT.lower()


def test_two_to_four_targeted_examples():
    n = len(re.findall(r"<example>", SYSTEM_PROMPT))
    assert 2 <= n <= 4, f"use 2-4 short examples, found {n}"


def test_multi_concern_instruction():
    flow = section("workflow")
    assert "each" in flow and ("several" in flow or "multiple" in flow)


def test_case_facts_block():
    assert "NOT VERIFIED" in build_case_facts(state.current())
    verify()
    call("process_refund", order_id="1042", amount=120, reason="return")
    facts = build_case_facts(state.current())
    assert facts.startswith("<case_facts>") and "C001" in facts and "120.00" in facts and "refund" in facts
