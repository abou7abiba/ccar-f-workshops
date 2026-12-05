"""See which modules you've finished.   uv run --no-project python tools/progress.py [w1]

Runs each module's tests (no API key needed) and prints a status table.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def module_markers(ws: Path) -> list[tuple[str, str]]:
    text = (ws / "pyproject.toml").read_text(encoding="utf-8")
    return re.findall(r'"(m\d+): ([^"]+)"', text)


def run_module(ws: Path, marker: str) -> tuple[int, int]:
    out = subprocess.run(["uv", "run", "python", "-m", "pytest", "-m", marker, "-q", "-p", "no:cacheprovider"],
                         cwd=ws, capture_output=True, text=True).stdout
    passed = int(m.group(1)) if (m := re.search(r"(\d+) passed", out)) else 0
    failed = sum(int(n) for n in re.findall(r"(\d+) (?:failed|error)", out))
    return passed, failed


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")   # ✅ and → print on any console, even redirected to a file
    prefix = sys.argv[1] if len(sys.argv) > 1 else "w"
    for ws in sorted(p.parent for p in REPO.glob(f"{prefix}*-*/pyproject.toml")):
        print(f"\n{ws.name}")
        done = 0
        modules = module_markers(ws)
        for marker, title in modules:
            passed, failed = run_module(ws, marker)
            status = "✅ done" if passed and not failed else "⬜ to do"
            done += status.startswith("✅")
            print(f"  {marker.upper():<4} {title:<45} {status:<15} {passed}/{passed + failed} tests")
        print(f"  {done}/{len(modules)} modules complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
