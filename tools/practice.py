"""Open a workshop practice set in the exam simulator, from your local copy (works offline).

    uv run --no-project python tools/practice.py w1-m2      # from the repository root
    uv run --no-project python ..\\tools\\practice.py w1-m2  # from a workshop folder
    uv run --no-project python tools/practice.py            # the simulator's start page

It serves the repository's docs/ folder on http://127.0.0.1 (a local address only) and opens
docs/CCAR-F_Exam_Simulator.html#set=<set> in your browser. Press Ctrl+C to stop it when you're done.

Why a tiny server instead of opening the file: some systems drop the "#set=…" part of a link when
they open a local file, so the simulator would start at its home page. Over http the link is kept.
If you'd rather not run anything, open docs/CCAR-F_Exam_Simulator.html and pick the set under
"Workshop sets".
"""
from __future__ import annotations

import functools
import http.server
import re
import sys
import threading
import webbrowser
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
PAGE = "CCAR-F_Exam_Simulator.html"


def known_sets() -> list[str]:
    """Set names embedded in the simulator page (const SETS = {...})."""
    text = (DOCS / PAGE).read_text(encoding="utf-8")
    block = re.search(r"const SETS = (\{.*?\});", text, re.S)
    return re.findall(r'"([a-z0-9-]+)": \{"label"', block.group(1)) if block else []


def main() -> int:
    name = sys.argv[1].strip().lower() if len(sys.argv) > 1 else ""
    sets = known_sets()
    if name and name not in sets:
        print(f"No practice set called {name!r}. Available: {', '.join(sets)}")
        return 1
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(DOCS))
    handler.log_message = lambda *args: None  # keep the console quiet
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    url = f"http://127.0.0.1:{server.server_address[1]}/{PAGE}" + (f"#set={name}" if name else "")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"Simulator: {url}\nOpening your browser. Press Ctrl+C here when you've finished.")
    webbrowser.open(url)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
