"""M7 spec: Claude Code in CI/CD (task statements 3.6, 4.3, 4.6)."""
import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.m7
W1 = Path(__file__).resolve().parents[1]
WORKFLOWS = W1.parent / ".github/workflows"


def test_review_workflow_uses_structured_headless_mode():
    wf = (WORKFLOWS / "w1-claude-review.yml").read_text(encoding="utf-8")
    assert "TODO" not in wf
    for flag in ("claude -p", "--output-format json", "--json-schema", "--allowedTools", "--max-turns"):
        assert flag in wf, f"the review step needs {flag}"
    assert "post_review.py" in wf


def test_review_prompt_has_explicit_criteria():
    prompt = (W1 / "ci/review_prompt.md").read_text(encoding="utf-8")
    assert "TODO" not in prompt
    for cat in ("bug", "policy_enforcement_gap", "security", "error_handling", "test_gap"):
        assert cat in prompt
    assert "do not report" in prompt.lower(), "say what NOT to report, to cut false positives"


def test_review_schema_matches_the_prompt():
    schema = json.loads((W1 / "ci/review_schema.json").read_text(encoding="utf-8"))
    item = schema["properties"]["findings"]["items"]["properties"]
    assert set(item["category"]["enum"]) == {"bug", "policy_enforcement_gap", "security", "error_handling", "test_gap"}


def test_mention_workflow_enabled():
    wf = (WORKFLOWS / "w1-claude-mention.yml").read_text(encoding="utf-8")
    assert "anthropics/claude-code-action@v1" in wf and "ANTHROPIC_API_KEY" in wf
