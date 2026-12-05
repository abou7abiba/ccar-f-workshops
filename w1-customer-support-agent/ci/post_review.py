"""Turn the claude -p JSON output into a PR comment (PROVIDED, used by w1-claude-review.yml).

  python ci/post_review.py review.json            # print the comment (local dry run)
  python ci/post_review.py review.json --pr 12    # post it with the GitHub CLI (needs GH_TOKEN)
Exit code 1 when the verdict is request_changes, so the check fails.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys

ICON = {"critical": "🛑", "major": "⚠️", "minor": "ℹ️"}


def to_markdown(review: dict) -> str:
    lines = [f"### Claude review: `{review['verdict']}`", "", review["summary"], ""]
    if not review["findings"]:
        lines.append("No findings in the review categories.")
    else:
        lines += ["| | File | Category | Issue | Suggested fix |", "|---|---|---|---|---|"]
        for f in review["findings"]:
            loc = f"{f['file']}:{f['line']}" if f.get("line") else f["file"]
            lines.append(f"| {ICON.get(f['severity'], '')} {f['severity']} | `{loc}` | {f['category']} | "
                         f"{f['issue']} | {f['suggested_fix']} |")
    return "\n".join(lines)


def load_review(path: str) -> dict:
    data = json.loads(open(path, encoding="utf-8").read())
    review = data.get("structured_output")
    if not review:  # e.g. the run failed or declined; never post an empty "approve"
        raise SystemExit(f"No structured_output in {path}. Result was: {str(data.get('result'))[:300]}")
    return review


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--pr", type=int)
    args = ap.parse_args()
    review = load_review(args.path)
    body = to_markdown(review)
    if args.pr:
        subprocess.run(["gh", "pr", "comment", str(args.pr), "--body", body], check=True)
    else:
        print(body)
    return 1 if review["verdict"] == "request_changes" else 0


if __name__ == "__main__":
    sys.exit(main())
