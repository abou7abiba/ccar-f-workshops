"""M5 spec: judgment and context (Exercise 1 step 5 · task statements 4.1, 4.2, 5.1, 5.2)."""
import re
from pathlib import Path

import pytest
import yaml

from conftest import call, verify
from support_agent import state
from support_agent.policy import ESCALATION_KEYWORDS, REFUND_CAP_USD
from support_agent.prompts import SYSTEM_PROMPT, build_case_facts
from support_agent.tools import TOOLS

pytestmark = pytest.mark.m5
GOLDEN = yaml.safe_load((Path(__file__).resolve().parents[1] / "evals/golden.yaml").read_text(encoding="utf-8"))


def section(tag):
    m = re.search(rf"<{tag}>(.*?)</{tag}>", SYSTEM_PROMPT, re.S)
    assert m, f"the system prompt needs a <{tag}> section"
    text = m.group(1)
    assert "TODO" not in text, f"finish the <{tag}> section"
    return text.lower()


def test_prompt_is_finished():
    assert "TODO" not in SYSTEM_PROMPT


def test_escalation_criteria_are_explicit():
    crit = section("escalation_criteria")
    assert "human" in crit and "500" in crit and "fraud" in crit
    assert "competitor" in crit or "not covered" in crit, "name the policy-gap case"
    assert "do not escalate" in crit or "don't escalate" in crit, "say when NOT to escalate too"


def test_prompt_and_tool_description_agree():
    """The model reads both: the same triggers, the same limit (task statement 2.1's trap)."""
    crit, desc = section("escalation_criteria"), TOOLS["escalate_to_human"].description.lower()
    for word in ESCALATION_KEYWORDS:
        assert word in crit, f"<escalation_criteria> doesn't mention {word!r}"
        assert word in desc, f"escalate_to_human's description doesn't mention {word!r}"
    assert f"${REFUND_CAP_USD:.0f}" in crit, "state the limit from policy.REFUND_CAP_USD"


def test_ambiguous_identity_is_handled():
    assert "multiple matches" in section("escalation_criteria") + section("workflow")


def test_two_to_four_targeted_examples():
    n = len(re.findall(r"<example>", section("examples")))
    assert 2 <= n <= 4, f"use 2-4 short examples, found {n}"


def test_examples_dont_copy_the_golden_cases():
    """Examples should teach the ambiguity, not the answers to the eval (task statement 4.2)."""
    examples = section("examples")
    for case in GOLDEN:
        text = " ".join(case.get("turns") or [case["message"]])
        for token in re.findall(r"\b\d{4}\b|\$\d+", text):
            assert token.lower() not in examples, f"{case['id']}: the examples reuse {token!r} from the golden set"


def test_multi_concern_instruction():
    flow = section("workflow")
    assert "each" in flow and ("several" in flow or "multiple" in flow)


def test_only_the_latest_case_facts_count():
    assert re.search(r"only the (latest|newest|most recent)", SYSTEM_PROMPT.lower()), \
        "tell the model that only the latest <case_facts> block is current"


def test_case_facts_block():
    assert "NOT VERIFIED" in build_case_facts(state.current())
    verify()
    call("process_refund", order_id="1042", amount=120, reason="return")
    facts = build_case_facts(state.current())
    assert facts.startswith("<case_facts>") and "C001" in facts and "120.00" in facts and "refund" in facts
    assert f"${REFUND_CAP_USD:.0f}" in facts
