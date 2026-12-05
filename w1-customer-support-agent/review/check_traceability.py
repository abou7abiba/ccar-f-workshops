"""Check that every finding in this review has an action in the plan, and re-run the resource-coverage check.

  uv run --no-project python review/check_traceability.py            (from w1-customer-support-agent)
  uv run --no-project python review/check_traceability.py --table    also print the mapping table for 05-traceability.md
  uv run --no-project python review/check_traceability.py --resources  also check resource coverage (plan item P2-6)

Checks:
  1. every flagged line (🔴 🟠 🟡 ⚠️ ❌) in 02 and 03 links to an item in 01-action-plan.md
     (lines that link to the plan without a flag are findings too, and go into the table)
  2. every row of the findings table in 04 names a plan item that exists
  3. every link to 01-action-plan.md#… points at a real heading
  4. (--resources) for each task statement W1 claims (docs/series-overview.md §3), every resource that
     docs/preparation-resources.md §6 lists as primary is linked from the W1 README or a guide.
     These are gaps in the workshop, tracked by plan item P2-6, so they're reported separately.
Exit code 1 if checks 1–3 fail, or with --resources if check 4 finds gaps.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
W1 = HERE.parent
REPO = W1.parent
FLAG = re.compile("🔴|🟠|🟡|⚠️|❌")
problems: list[str] = []
resource_gaps: list[str] = []


def slug(heading: str) -> str:
    h = re.sub(r"[^\w\- ]", "", heading.strip().lower())
    return h.replace(" ", "-")


plan = (HERE / "01-action-plan.md").read_text(encoding="utf-8")
plan_anchors = {slug(h) for h in re.findall(r"^#+ (.*)$", plan, re.M)}
plan_items = set(re.findall(r"^### (P\d-\d+) ", plan, re.M)) | {"P3"}       # P3 is one table, no sub-items
rows: list[tuple[str, str, list[str]]] = []


def plain(text: str, n: int = 110) -> str:
    text = re.sub(r"\s*→\s*\[.*$", "", text)                       # drop the trailing plan links
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[*`]|^\s*-\s*|^\|\s*", "", text.replace("\\|", "\0"))
    text = text.replace("|", "·").replace("\0", "\\|").strip(" ·")
    text = FLAG.sub("", text).strip()
    return text if len(text) <= n else text[: n - 1] + "…"


# 1 + 3: flagged lines in 02 and 03
for name in ("02-learner-walkthrough.md", "03-alignment-with-docs.md"):
    for n, line in enumerate((HERE / name).read_text(encoding="utf-8").splitlines(), 1):
        targets = re.findall(r"01-action-plan\.md#([\w\-]+)", line)
        if line.startswith("Severity") or not (FLAG.search(line) or targets):
            continue
        if not targets:
            problems.append(f"{name}:{n} finding without a plan link: {plain(line, 80)}")
            continue
        ids = re.findall(r"\[(P\d(?:-\d+)?)\]\(01-action-plan\.md#", line)
        rows.append((f"{name[:2]} l.{n}", plain(line), ids))

for name in ("README.md", "02-learner-walkthrough.md", "03-alignment-with-docs.md", "04-code-and-design-review.md", "05-traceability.md"):
    path = HERE / name
    if path.exists():
        for anchor in re.findall(r"01-action-plan\.md#([\w\-]+)", path.read_text(encoding="utf-8")):
            if anchor not in plan_anchors:
                problems.append(f"{name}: link to a missing plan heading #{anchor}")

# 2: the findings table in 04
for line in (HERE / "04-code-and-design-review.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\| (\d+) \| (.*?) \| (.*?) \| (\S+) \| (P\d(?:-\d+)?) \|$", line)
    if m:
        if m.group(5) not in plan_items:
            problems.append(f"04 row {m.group(1)}: plan item {m.group(5)} doesn't exist")
        rows.append((f"04 #{m.group(1)}", plain(f"{m.group(2)}: {m.group(3)}"), [m.group(5)]))

# 4: resource coverage
prep = (REPO / "docs/preparation-resources.md").read_text(encoding="utf-8")
overview = (REPO / "docs/series-overview.md").read_text(encoding="utf-8")
claimed = {m.group(1): m.group(2) for m in re.finditer(r"^\| (\d\.\d) [^|]*\| (\*\*P\*\*|R) \|", overview, re.M)}
matrix = {m.group(1): re.findall(r"\[(R\d+|P\d+)\]", m.group(2))
          for m in re.finditer(r"^\| (\d\.\d) [^|]*\| (.*?) \| .*? \| .*? \|$", prep, re.M)}
urls = {rid.upper(): re.findall(r"\((https?://[^)\s]+)\)", line)
        for rid, line in re.findall(r'<a id="(r\d+|p\d+)"></a>(.*)', prep)}
w1_text = "\n".join(p.read_text(encoding="utf-8") for p in [W1 / "README.md", *sorted((W1 / "guide").glob("*.md"))])


def linked(rid: str) -> bool:
    if rid.startswith("P"):                       # resource P-numbers collide with policy P-numbers: match URLs only
        return any(u in w1_text for u in urls.get(rid, []))
    return bool(re.search(rf"\b{rid}\b", w1_text)) or any(u in w1_text for u in urls.get(rid, []))


for ts, kind in sorted(claimed.items()):
    missing = [r for r in matrix.get(ts, []) if not linked(r)]
    if missing:
        resource_gaps.append(f"task statement {ts} ({'primary' if 'P' in kind else 'reinforced'} in W1) "
                        f"has primary resource(s) {', '.join(missing)} not linked in W1")

if "--table" in sys.argv:
    print("| Source | Finding | Plan item(s) |\n|---|---|---|")
    for src, text, ids in rows:
        print(f"| {src} | {text} | {', '.join(ids)} |")
    print()

print(f"Review traceability: {len(rows)} findings mapped to the plan · {len(problems)} problem(s)")
for p in problems:
    print("  ✗", p)
if "--resources" in sys.argv:
    print(f"Resource coverage (plan item P2-6): {len(resource_gaps)} gap(s)")
    for g in resource_gaps:
        print("  ✗", g)
sys.exit(1 if problems or ("--resources" in sys.argv and resource_gaps) else 0)
