"""M1 spec: Claude Code configuration (task statements 3.1, 3.3)."""
from pathlib import Path

import pytest
import yaml

pytestmark = pytest.mark.m1
W1 = Path(__file__).resolve().parents[1]
REPO = W1.parent


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---"), f"{path.name} needs YAML frontmatter between --- lines"
    return yaml.safe_load(text.split("---")[1]) or {}


def test_project_claude_md_has_the_required_sections():
    text = (W1 / "CLAUDE.md").read_text(encoding="utf-8")
    assert "TODO" not in text, "finish every TODO in w1-customer-support-agent/CLAUDE.md"
    for heading in ("## Project", "## Commands", "## Conventions", "## Enforced in code", "## Never"):
        assert heading in text, f"missing section {heading}"
    assert "python -m pytest" in text


def test_root_claude_md_is_shared_and_short():
    text = (REPO / "CLAUDE.md").read_text(encoding="utf-8")
    assert len(text.splitlines()) < 60, "keep the shared CLAUDE.md short: it loads in every workshop"


def test_tools_rule_is_path_scoped():
    fm = frontmatter(W1 / ".claude/rules/tools.md")
    assert any("tools" in p for p in fm.get("paths", [])), "scope the rule to src/support_agent/tools*.py"
    assert "TODO" not in (W1 / ".claude/rules/tools.md").read_text(encoding="utf-8")


def test_tests_rule_is_path_scoped():
    fm = frontmatter(W1 / ".claude/rules/tests.md")
    assert any(p.startswith("tests/") for p in fm.get("paths", [])), "scope the rule to tests/**"
    assert "TODO" not in (W1 / ".claude/rules/tests.md").read_text(encoding="utf-8")
