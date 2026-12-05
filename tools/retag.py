"""Move or check the checkpoint tags of a workshop (maintainers only).

  uv run --no-project python tools/retag.py w1            # tag each "w1-mN:" commit on solution as w1-mN
  uv run --no-project python tools/retag.py w1 --check    # verify the expected test results at every tag
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()


def module_commits(ws: str) -> dict[int, str]:
    found = {}
    for line in git("log", "--format=%H %s", "main..solution").splitlines():
        sha, subject = line.split(" ", 1)
        if m := re.match(rf"{ws}-m(\d+):", subject):
            found.setdefault(int(m.group(1)), sha)
    return dict(sorted(found.items()))


def passes(workdir: Path, marker: str) -> bool:
    out = subprocess.run(["uv", "run", "python", "-m", "pytest", "-m", marker, "-q", "-p", "no:cacheprovider"],
                         cwd=workdir, capture_output=True, text=True)
    return out.returncode == 0


def check(ws: str, commits: dict[int, str]) -> int:
    folder = next(REPO.glob(f"{ws}-*"))
    tmp = REPO.parent / f".retag-check-{ws}"
    git("worktree", "add", "--force", str(tmp), "main")
    problems = 0
    try:
        for ref, done in [("main", 0)] + [(f"{ws}-m{n}", n) for n in commits]:
            subprocess.run(["git", "checkout", "-q", "--detach", ref], cwd=tmp, check=True)
            wdir = tmp / folder.name
            subprocess.run(["uv", "sync", "-q"], cwd=wdir, check=True)
            row = []
            for n in commits:
                ok = passes(wdir, f"m{n}")
                expected = n <= done
                row.append(("✅" if ok else "❌") + ("" if ok == expected else "!"))
                problems += ok != expected
            print(f"{ref:<8} provided={'✅' if passes(wdir, 'provided') else '❌'}  " + " ".join(
                f"m{n}{s}" for n, s in zip(commits, row)))
    finally:
        git("worktree", "remove", "--force", str(tmp))
    print("All checkpoints as expected." if not problems else f"{problems} unexpected result(s), marked with !")
    return 1 if problems else 0


def main() -> int:
    ws = sys.argv[1] if len(sys.argv) > 1 else "w1"
    commits = module_commits(ws)
    if not commits:
        print(f"No '{ws}-mN:' commits between main and solution.")
        return 1
    if "--check" in sys.argv:
        return check(ws, commits)
    for n, sha in commits.items():
        git("tag", "-f", f"{ws}-m{n}", sha)
        print(f"{ws}-m{n} → {sha[:9]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
