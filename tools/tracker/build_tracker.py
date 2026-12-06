"""Build the CCAR-F Progress Tracker from its template and the workshops' reading plans.

    uv run --project w1-customer-support-agent python tools/tracker/build_tracker.py           # write docs/
    uv run --project w1-customer-support-agent python tools/tracker/build_tracker.py --check   # CI: is docs/ in step?
    ... build_tracker.py --variant drive --out <folder>/CCAR-F_Progress_Tracker.html            # maintainer's local copy

The tracker is one self-contained page. Its resources, task statements and scenarios live in
tools/tracker/template.html. The workshops part (modules, the scenario, exercise and task statements each
module practises, build minutes, reading minutes, practice-set sizes) is generated here from
<workshop>/guide/reading-plan.yaml and the simulator's sets, so it can't drift from the guides.

Variants differ only in links: "repo" (docs/, published on GitHub Pages) links the Exam Guide and the
Preparation Resources on the web; "drive" links local copies kept next to the page.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import check_reading  # noqa: E402

REPO = "https://github.com/abou7abiba/ccar-f-workshops"
EXAM_GUIDE_WEB = "https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification/486716"
VARIANTS = {
    "repo": {
        "@@EXAM_GUIDE@@": EXAM_GUIDE_WEB,
        "@@P2_URL2@@": "",
        "@@PREP_URL@@": f"{REPO}/blob/main/docs/preparation-resources.md",
    },
    "drive": {
        "@@EXAM_GUIDE@@": "./Exam_Guide.pdf",
        "@@P2_URL2@@": 'url2:{label:"Sample exam PDF", url:"./CCAF-Sample-Exam.pdf"}, ',
        "@@PREP_URL@@": "./Preparation%20Resources.md",
    },
}

# Live workshops are read from their reading plan; planned ones are described here until they exist.
WORKSHOPS = [
    {"id": "W1", "folder": "w1-customer-support-agent", "title": "Workshop 1 — Customer support agent “Pine”",
     "scenario": "S1", "tracks": ["S2", "S4", "S5"], "main": "Ex1", "track": ["Ex2"],
     "why": "Builds Exercise 1 for S1 (tools, loop, errors, hooks, handoff); the tracks practise S2 (Claude Code "
            "builds it), S4 (a /new-tool skill) and S5 (CI review). Reading is in each module's Learn first."},
    {"id": "W2", "planned": True, "title": "Workshop 2 — Multi-agent research system",
     "scenario": "S3", "tracks": ["S2", "S4", "S5"], "main": "Ex4", "track": ["Ex2"],
     "dom": {"D1": "P", "D2": "S", "D3": "S", "D5": "P"},
     "why": "Planned: coordinator + search / analysis / synthesis subagents producing a cited brief (Exercise 4)."},
    {"id": "W3", "planned": True, "title": "Workshop 3 — Structured data extraction",
     "scenario": "S6", "tracks": ["S2", "S4", "S5"], "main": "Ex3", "track": ["Ex2"],
     "dom": {"D3": "S", "D4": "P", "D5": "P"},
     "why": "Planned: tool_use + JSON schema extraction, validation-retry, a Message Batches run, a review queue (Exercise 3)."},
]
EXERCISES = [
    {"id": "Ex1", "scenarios": ["S1"]},
    {"id": "Ex2", "scenarios": ["S2", "S4", "S5"]},
    {"id": "Ex3", "scenarios": ["S6", "S5"]},
    {"id": "Ex4", "scenarios": ["S3"]},
]
ORDER = ["M0", "M1", "M2", "M3", "M4", "M5", "FL", "M6", "M7", "WU"]


def set_sizes() -> dict[str, int]:
    """Question count of each workshop set in the simulator (const SETS = {...})."""
    html = (ROOT / "docs" / "CCAR-F_Exam_Simulator.html").read_text(encoding="utf-8")
    sets = {k: json.loads(v) for k, v in re.findall(r'"(w\d-[a-z0-9]+)": \{"label": "[^"]*", "ids": (\[[^\]]*\])', html)}
    for k, v in re.findall(r'"(w\d-[a-z0-9]+)": \{"label": "[^"]*", "from": (\[[^\]]*\])', html):
        sets[k] = sorted({q for part in json.loads(v) for q in sets.get(part, [])})  # a set made of other sets
    return {k: len(v) for k, v in sets.items()}


def live_modules(ws: dict, sizes: dict[str, int]) -> list[dict]:
    _, plan = check_reading.load(ws["id"].lower())
    tt = check_reading.totals(plan)
    base = f"{REPO}/blob/main/{ws['folder']}/guide/"
    out = []
    for mid in ORDER:
        m = plan["modules"].get(mid) or plan["extras"].get(mid)
        if m is None:
            continue
        build = m["build"]
        opt = build["core"] == 0
        key = f"{ws['id'].lower()}-{mid.lower()}"
        ex = m.get("exercise", "")
        out.append({
            "id": f"{ws['id']}.{mid}", "n": mid if mid.startswith("M") else "", "t": m["title"],
            "url": base + m["guide"], "h": round((build["full"] if opt else build["core"]) / 60, 3), "opt": opt,
            "s": m.get("scenario", ws["scenario"] if mid in ("FL", "WU") else ""),
            "ex": ex if mid.startswith("M") else ("Ex1 failure drills" if mid == "FL" else "All steps, exam-style practice"),
            "P": m.get("practises", {}).get("P", []), "R": m.get("practises", {}).get("R", []),
            "read": tt.get(mid, {}).get("read", 0),
            "set": key if key in sizes else (f"{ws['id'].lower()}-all" if mid == "WU" else ""),
            "q": sizes.get(key, sizes.get(f"{ws['id'].lower()}-all", 0) if mid == "WU" else 0),
        })
    return out


def runs(mods: list[str]) -> list[str]:
    """["M1", "M6", "M7"] -> ["M1", "M6", "M7"]; ["M2", "M3", "M4", "M5"] -> ["M2–M5"]."""
    nums = [int(m[1:]) for m in mods]
    out, start = [], 0
    for i in range(1, len(nums) + 1):
        if i == len(nums) or nums[i] != nums[i - 1] + 1:
            seq = mods[start:i]
            out += [f"{seq[0]}–{seq[-1]}"] if len(seq) > 2 else seq
            start = i
    return out


def built_in(ex: str, workshops: list[dict]) -> str:
    parts = []
    for w in workshops:
        if w.get("planned"):
            if w["main"] == ex:
                parts.append(f"{w['id']} (planned)")
            elif ex in w["track"]:
                parts.append(f"{w['id']} track (planned)")
            continue
        mods = [m["n"] for m in w["modules"] if m["n"] and m["ex"].startswith(ex) and "overview" not in m["ex"]]
        if mods:
            label = ", ".join(runs(mods))
            parts.append(f"{w['id']} {label}" + ("" if w["main"] == ex else " (part)"))
    return " · ".join(parts) or "build it yourself"


def render(variant: str) -> str:
    sizes = set_sizes()
    workshops = []
    for w in WORKSHOPS:
        w = {k: v for k, v in w.items() if k != "folder"} | ({"folder": w["folder"]} if "folder" in w else {})
        if not w.get("planned"):
            w["modules"] = live_modules(w, sizes)
            w["url"] = f"{REPO}/blob/main/{w['folder']}/README.md"
        w.pop("folder", None)
        workshops.append(w)
    exercises = [x | {"built": built_in(x["id"], workshops)} for x in EXERCISES]
    data = ("/* Generated by tools/tracker/build_tracker.py from the reading plans. Don't edit here. */\n"
            f"const WORKSHOPS = {json.dumps(workshops, ensure_ascii=False)};\n"
            f"const EXERCISES = {json.dumps(exercises, ensure_ascii=False)};")
    html = (ROOT / "tools" / "tracker" / "template.html").read_text(encoding="utf-8")
    html = html.replace("/*@WORKSHOPS@*/", data).replace("@@REPO@@", REPO)
    for k, v in VARIANTS[variant].items():
        html = html.replace(k, v)
    left = re.findall(r"@@[A-Z0-9_]+@@", html)
    if left:
        raise SystemExit(f"unfilled tokens: {sorted(set(left))}")
    return html


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--variant", choices=VARIANTS, default="repo")
    ap.add_argument("--out", type=Path, default=ROOT / "docs" / "CCAR-F_Progress_Tracker.html")
    ap.add_argument("--check", action="store_true", help="fail if the output file is out of date")
    a = ap.parse_args()
    html = render(a.variant)
    if a.check:
        if not a.out.exists() or a.out.read_text(encoding="utf-8") != html:
            print(f"{a.out.relative_to(ROOT)} is out of date: run tools/tracker/build_tracker.py")
            return 1
        print("Progress tracker OK.")
        return 0
    a.out.write_text(html, encoding="utf-8", newline="\n")
    print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
