"""Check your setup before Module 0.   uv run --no-project python tools/doctor.py [--ping] [--ping-sdk]

Checks: Python, uv, git, the solution branch, Claude Code, GitHub CLI, each workshop's environment,
and each workshop's model endpoint settings from its .env (the secret is never printed).
--ping sends a one-token request to the endpoint (raw API), to prove the URL, credential and model work.
--ping-sdk also runs one short turn through the Agent SDK, to prove the endpoint works for the SDK too.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OK, WARN, FAIL = "✅", "⚠️ ", "❌"
problems = 0


def run(*cmd: str, cwd: Path = REPO) -> str | None:
    if not shutil.which(cmd[0]):
        return None
    try:
        out = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=60)
        return (out.stdout or out.stderr).strip() if out.returncode == 0 else None
    except Exception:
        return None


def report(ok: bool | None, label: str, detail: str = "", fix: str = "") -> None:
    global problems
    icon = OK if ok else (WARN if ok is None else FAIL)
    if ok is False:
        problems += 1
    print(f"{icon} {label}{(': ' + detail) if detail else ''}")
    if not ok and fix:
        print(f"     → {fix}")


def check_endpoint(ws: Path, flags: list[str]) -> None:
    pkg = next((p.parent.name for p in ws.glob("src/*/config.py")), None)
    if not pkg:
        return
    cmd = ["uv", "run", "python", "-m", f"{pkg}.config"] + flags
    try:
        out = subprocess.run(cmd, cwd=ws, capture_output=True, text=True, timeout=120)
        lines = [ln for ln in (out.stdout + out.stderr).splitlines() if ln.strip() and "warning:" not in ln]
        ok = out.returncode == 0
        report(ok, f"{ws.name} model endpoint", "\n     ".join(lines[-3:]) if lines else "no output",
               "copy .env.example to .env in the workshop folder and fill it in (see the comments in it)")
    except Exception as e:
        report(False, f"{ws.name} model endpoint", str(e))


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")   # ✅ and → print on any console, even redirected to a file
    print(f"Checking {REPO}\n")
    report(sys.version_info >= (3, 12), "Python", sys.version.split()[0], "install Python 3.12: uv python install 3.12")
    uv = run("uv", "--version")
    report(bool(uv), "uv", uv or "not found", "winget install --id=astral-sh.uv -e   (then open a new terminal)")
    git = run("git", "--version")
    report(bool(git), "git", git or "not found", "winget install --id=Git.Git -e")
    branches = run("git", "branch", "-a", "--format=%(refname:short)") or ""
    report("solution" in branches or "origin/solution" in branches, "solution branch available",
           "" if "solution" in branches else "missing",
           "git fetch origin solution:solution   (or clone/fork with all branches)")
    cc = run("claude", "--version")
    report(bool(cc), "Claude Code", cc or "not found", "see https://code.claude.com/docs/en/setup")
    gh = run("gh", "--version")
    report(bool(gh) or None, "GitHub CLI (needed in M7)", (gh or "not found").splitlines()[0],
           "winget install --id=GitHub.cli -e")
    for ws in sorted(REPO.glob("w*-*/pyproject.toml")):
        synced = (ws.parent / ".venv").exists()
        report(synced or None, f"{ws.parent.name} environment", "synced" if synced else "not synced yet",
               f"cd {ws.parent.name}; uv sync")
        if synced:
            check_endpoint(ws.parent, [f for f in ("--ping", "--ping-sdk") if f in sys.argv])
    print("\nAll set." if problems == 0 else f"\n{problems} problem(s) to fix first.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
