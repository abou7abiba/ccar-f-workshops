"""Turn the claude -p JSON output into a PR comment (PROVIDED, used by w1-claude-review.yml).

  python ci/post_review.py review.json            # print the comment (local dry run)
  python ci/post_review.py review.json --pr 12    # post it with the GitHub CLI (needs GH_TOKEN)

One "sticky" comment per PR: the comment carries a hidden marker, and later runs EDIT that comment
instead of adding a new one on every push.
Exit code 1 when the verdict is request_changes, so the check fails.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

ICON = {"critical": "🛑", "major": "⚠️", "minor": "ℹ️"}
MARKER = "<!-- w1-claude-review -->"


def cell(text: object) -> str:
    """Make model-written text safe inside a markdown table cell: no pipes or line breaks."""
    return " ".join(str(text).split()).replace("|", "\\|")


def to_markdown(review: dict) -> str:
    lines = [MARKER, f"### Claude review: `{review['verdict']}`", "", cell(review["summary"]), ""]
    if not review["findings"]:
        lines.append("No findings in the review categories.")
    else:
        lines += ["| | File | Category | Issue | Suggested fix |", "|---|---|---|---|---|"]
        for f in review["findings"]:
            loc = f"{f['file']}:{f['line']}" if f.get("line") else f["file"]
            lines.append(f"| {ICON.get(f['severity'], '')} {cell(f['severity'])} | `{cell(loc)}` | "
                         f"{cell(f['category'])} | {cell(f['issue'])} | {cell(f['suggested_fix'])} |")
    return "\n".join(lines)


def load_review(path: str) -> dict:
    with open(path, encoding="utf-8-sig") as fh:          # -sig: a file written by Windows PowerShell may start with a BOM
        data = json.loads(fh.read())
    review = data.get("structured_output")
    if not review:  # e.g. the run failed or declined; never post an empty "approve"
        raise SystemExit(f"No structured_output in {path}. Result was: {str(data.get('result'))[:300]}")
    return review


def _gh(*args: str) -> str:
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def find_sticky_comment(pr: int, repo: str) -> str | None:
    """The id of an earlier review comment on this PR, if there is one."""
    out = _gh("api", f"repos/{repo}/issues/{pr}/comments", "--paginate",
              "--jq", f'.[] | select(.body | startswith("{MARKER}")) | .id')
    ids = out.split()
    return ids[-1] if ids else None


def post(pr: int, body: str) -> None:
    repo = os.getenv("GITHUB_REPOSITORY") or json.loads(_gh("repo", "view", "--json", "nameWithOwner"))["nameWithOwner"]
    comment_id = find_sticky_comment(pr, repo)
    if comment_id:
        _gh("api", "-X", "PATCH", f"repos/{repo}/issues/comments/{comment_id}", "-f", f"body={body}")
    else:
        _gh("pr", "comment", str(pr), "--body", body)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--pr", type=int)
    args = ap.parse_args()
    review = load_review(args.path)
    body = to_markdown(review)
    if args.pr:
        post(args.pr, body)
    else:
        print(body)
    return 1 if review["verdict"] == "request_changes" else 0


if __name__ == "__main__":
    sys.exit(main())
