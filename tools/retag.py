"""Move or check the checkpoint tags of a workshop (maintainers only).

  uv run --no-project python tools/retag.py w1            # tag each "w1-mN:" commit on solution as w1-mN
  uv run --no-project python tools/retag.py w1 --check    # verify the expected test results at every tag

--check runs each module's tests at main and at every checkpoint commit, and expects:
  - on main: every module at 0 passed (no test is green before the learner does the work)
  - at wN-mK: modules 1..K all pass, later modules don't
  - each wN-mK tag points at its "wN-mK:" commit
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()


def _has_tag(name: str) -> bool:
    return subprocess.run(["git", "rev-parse", "-q", "--verify", f"refs/tags/{name}"], cwd=REPO,
                          capture_output=True).returncode == 0


def module_commits(ws: str) -> dict[int, str]:
    found = {}
    for line in git("log", "--format=%H %s", "main..solution").splitlines():
        sha, subject = line.split(" ", 1)
        if m := re.match(rf"{ws}-m(\d+):", subject):
            found.setdefault(int(m.group(1)), sha)
    return dict(sorted(found.items()))


def run_marker(workdir: Path, marker: str) -> tuple[bool, int]:
    """(all passed, number passed) for one pytest marker."""
    out = subprocess.run(["uv", "run", "python", "-m", "pytest", "-m", marker, "-q", "-p", "no:cacheprovider"],
                         cwd=workdir, capture_output=True, text=True)
    passed = int(m.group(1)) if (m := re.search(r"(\d+) passed", out.stdout)) else 0
    return out.returncode == 0, passed


def passes(workdir: Path, marker: str) -> bool:
    return run_marker(workdir, marker)[0]


def check(ws: str, commits: dict[int, str]) -> int:
    folder = next(REPO.glob(f"{ws}-*"))
    tmp = REPO.parent / f".retag-check-{ws}"
    git("worktree", "add", "--force", str(tmp), "main")
    problems = 0
    try:
        for n, sha in commits.items():
            tag = git("rev-parse", "-q", "--verify", f"refs/tags/{ws}-m{n}^{{commit}}") if _has_tag(f"{ws}-m{n}") else ""
            if tag != sha:
                print(f"{ws}-m{n} tag points at {tag[:9] or 'nothing'}, expected {sha[:9]}!  (run retag.py {ws})")
                problems += 1
        for label, ref, done in [("main", "main", 0)] + [(f"{ws}-m{n}", sha, n) for n, sha in commits.items()]:
            subprocess.run(["git", "checkout", "-q", "--detach", ref], cwd=tmp, check=True)
            wdir = tmp / folder.name
            subprocess.run(["uv", "sync", "-q"], cwd=wdir, check=True)
            row = []
            for n in commits:
                ok, passed = run_marker(wdir, f"m{n}")
                expected = n <= done
                bad = ok != expected or (done == 0 and passed > 0)     # main: nothing green before the work
                row.append(("✅" if ok else "❌") + (f"({passed} passed)" if done == 0 and passed else "")
                           + ("!" if bad else ""))
                problems += bad
            print(f"{label:<8} provided={'✅' if passes(wdir, 'provided') else '❌'}  " + " ".join(
                f"m{n}{s}" for n, s in zip(commits, row)))
    finally:
        git("worktree", "remove", "--force", str(tmp))
    print("All checkpoints as expected." if not problems else f"{problems} unexpected result(s), marked with !")
    return 1 if problems else 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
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
