"""Check and generate a workshop's reading plan ("Learn first" sections and times).

  uv run --project w1-customer-support-agent python tools/check_reading.py w1           # check
  uv run --project w1-customer-support-agent python tools/check_reading.py w1 --write   # regenerate

The plan is <workshop>/guide/reading-plan.yaml. From it this script:
  1. computes each module's reading time (articles and docs by word count, courses by the Academy's time),
  2. checks coverage: for every task statement a module practises, the resources that
     docs/preparation-resources.md §6 lists for it are read in that module or an earlier one
     (primary and secondary resources where the module is primary for it; primary resources where it
     only reinforces it), and
  3. checks that the generated parts of the guides and the README match the plan:
     each module's "📚 Learn first" section, its time in the header row, and the README's time table
     and reading index. With --write it rewrites those parts.
Exit code 1 if anything is missing or out of date.
"""
from __future__ import annotations

import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
KIND_LABEL = {"first": "First read", "refresher": "Refresher"}


def load(ws: str):
    folder = next(REPO.glob(f"{ws}-*"))
    plan = yaml.safe_load((folder / "guide/reading-plan.yaml").read_text(encoding="utf-8"))
    return folder, plan


def minutes(item: dict, plan: dict) -> int:
    if "minutes" in item:
        return int(item["minutes"])
    if item["kind"] == "course":
        c = plan["courses"][item["res"]]
        return math.ceil(len(item["lessons"]) * c["minutes"] / c["lessons"])
    if item["kind"] == "refresher":
        return plan["refresher_min"]
    return max(1, math.ceil(item["words"] / plan["rate_wpm"]))


def totals(plan: dict) -> dict[str, dict[str, int]]:
    out = {}
    for mid, m in plan["modules"].items():
        t = defaultdict(int)
        for it in m["items"]:
            t[it["kind"]] += minutes(it, plan)
        read = t["first"] + t["refresher"]
        out[mid] = {"read": read, "extended": t["extended"], "courses": t["course"],
                    "core": read + m["build"]["core"], "full": read + t["extended"] + m["build"]["full"]}
    for xid, x in plan.get("extras", {}).items():
        out[xid] = {"read": 0, "extended": 0, "courses": 0, "core": x["build"]["core"], "full": x["build"]["full"]}
    return out


# ── coverage against preparation-resources.md §6 ──────────────────────────────
def matrix() -> dict[str, tuple[list[str], list[str]]]:
    text = (REPO / "docs/preparation-resources.md").read_text(encoding="utf-8")
    out = {}
    for line in text.splitlines():
        m = re.match(r"^\| (\d\.\d) [^|]*\| (.*?) \| (.*?) \| (.*?) \|$", line)
        if m:
            ts, p, s, _ = m.groups()
            out[ts] = (re.findall(r"\[(R\d+|P\d+)\]", p), re.findall(r"\[(R\d+|P\d+)\]", s))
    return out


def coverage(plan: dict) -> list[str]:
    mat, order = matrix(), list(plan["modules"])
    read_by: dict[str, int] = {}                       # resource → index of the first module that reads it
    for i, (mid, m) in enumerate(plan["modules"].items()):
        for it in m["items"]:
            read_by.setdefault(it["res"], i)
    problems = []
    for ts in sorted({t for m in plan["modules"].values() for k in ("P", "R") for t in m["practises"][k]}):
        prim = [i for i, m in enumerate(plan["modules"].values()) if ts in m["practises"]["P"]]
        reinf = [i for i, m in enumerate(plan["modules"].values()) if ts in m["practises"]["R"]]
        p, s = mat[ts]
        if prim:
            need, by = p + s, prim[0]
        else:
            need, by = p, reinf[0]
        for r in need:
            if r in plan["not_required"]:
                continue
            if read_by.get(r, 99) > by:
                where = order[read_by[r]] if r in read_by else "no module"
                problems.append(f"{ts}: {r} must be read by {order[by]} (read in {where})")
    return problems


# ── rendering ───────────────────────────────────────────────────────────────
def link(plan: dict, it: dict) -> str:
    r = plan["resources"][it["res"]]
    label = r["name"] if it["res"] in ("ARCH",) else f"{it['res']} · {r['name']}"
    return f"[{label}]({it.get('url', r['url'])})"


def first_read_module(plan: dict, res: str, url: str | None) -> str | None:
    for mid, m in plan["modules"].items():
        for it in m["items"]:
            if it["res"] == res and it["kind"] == "first" and (url is None or it.get("url") == url):
                return mid
    return None


def learn_first(plan: dict, mid: str, t: dict) -> str:
    m = plan["modules"][mid]
    items = m["items"]
    head = f"### 📚 Learn first ({t['read']} min)"
    lines = [head, "",
             "Read these before the steps. Articles and docs are timed at "
             f"{plan['rate_wpm']} words a minute; a refresher is a quick skim of something an earlier module read.",
             "", "| Resource | Read this part | Why | | Min |", "|---|---|---|---|---|"]
    for it in items:
        if it["kind"] not in ("first", "refresher"):
            continue
        kind = "First read"
        if it["kind"] == "refresher":
            src = first_read_module(plan, it["res"], it.get("url")) or first_read_module(plan, it["res"], None)
            kind = f"Refresher (from {src})" if src else "Refresher"
        lines.append(f"| {link(plan, it)} | {it['part']} | {it['why']} | {kind} | {minutes(it, plan)} |")
    courses = [it for it in items if it["kind"] == "course"]
    if courses:
        lines += ["", f"**Courses, if you haven't done them** (+{t['courses']} min at the Academy's times; not part "
                      "of the module time):", ""]
        for it in courses:
            lessons = ", ".join(f"“{x}”" for x in it["lessons"])
            lines.append(f"- {link(plan, it)}: {lessons}. {it['why']}. {minutes(it, plan)} min")
    ext = [it for it in items if it["kind"] == "extended"]
    if ext:
        lines += ["", f"**⏩ Extended** (full path, +{t['extended']} min):", ""]
        for it in ext:
            lines.append(f"- {link(plan, it)}: {it['part']}. {it['why']}. {minutes(it, plan)} min")
    return "\n".join(lines) + "\n\n"


def header_cell(t: dict) -> str:
    return f"| ⏱ {t['core']} min core · {t['full']} min full (📚 {t['read']} min reading) |"


def readme_times(plan: dict, tt: dict) -> str:
    rows = ["| Module | Reading | Core | Full | Courses, if you haven't done them |", "|---|---|---|---|---|"]
    names = {**{k: (v["title"], v["guide"]) for k, v in plan["modules"].items()},
             **{k: (v["title"], v["guide"]) for k, v in plan.get("extras", {}).items()}}
    order = list(plan["modules"])
    order = order[:6] + ["FL"] + order[6:] + ["WU"]               # the failure lab sits after M5
    for k in order:
        title, guide = names[k]
        t = tt[k]
        label = f"[{k} {title}](guide/{guide})" if k.startswith("M") else f"[{title}](guide/{guide})"
        rows.append(f"| {label} | {t['read'] or '—'} | {t['core'] or '—'} | {t['full']} | "
                    f"{('+' + str(t['courses'])) if t['courses'] else '—'} |")
    s = {k: sum(tt[x][k] for x in order) for k in ("read", "core", "full", "courses")}
    hm = lambda n: f"{n // 60} h {n % 60:02d}"
    rows.append(f"| **Total** | **{s['read']} min** | **{hm(s['core'])}** | **{hm(s['full'])}** | **+{hm(s['courses'])}** |")
    return "\n".join(rows)


def readme_index(plan: dict) -> str:
    seen: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for mid, m in plan["modules"].items():
        for it in m["items"]:
            if it["res"] == "ARCH":
                continue
            col = {"first": "first", "refresher": "refresh", "course": "course", "extended": "first"}[it["kind"]]
            if mid not in seen[it["res"]][col]:
                seen[it["res"]][col].append(mid)
    key = lambda r: (r[0], int(re.sub(r"\D", "", r) or 0))
    rows = ["| Resource | Read in | Refreshed in | Course lessons in |", "|---|---|---|---|"]
    for r in sorted(seen, key=key):
        name = plan["resources"][r]["name"]
        d = seen[r]
        rows.append(f"| {r} · {name} | {', '.join(d['first']) or '—'} | {', '.join(d['refresh']) or '—'} | "
                    f"{', '.join(d['course']) or '—'} |")
    return "\n".join(rows)


def replace_block(text: str, tag: str, body: str) -> str:
    pat = re.compile(rf"(<!-- generated:{tag} -->\n).*?(<!-- /generated:{tag} -->)", re.S)
    if not pat.search(text):
        raise SystemExit(f"README is missing the <!-- generated:{tag} --> block")
    return pat.sub(lambda m: m.group(1) + body + "\n" + m.group(2), text)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ws = sys.argv[1] if len(sys.argv) > 1 else "w1"
    write = "--write" in sys.argv
    folder, plan = load(ws)
    tt = totals(plan)
    problems = coverage(plan)
    for mid, m in plan["modules"].items():
        path = folder / "guide" / m["guide"]
        text = path.read_text(encoding="utf-8")
        new = re.sub(r"### 📚 Learn first.*?(?=### 🧰)", lambda _: learn_first(plan, mid, tt[mid]), text, count=1, flags=re.S)
        new = re.sub(r"^\| ⏱ [^|]*\|", header_cell(tt[mid]), new, count=1, flags=re.M)
        if new != text:
            if write:
                path.write_text(new, encoding="utf-8", newline="\n")
            else:
                problems.append(f"{path.relative_to(REPO)}: Learn first or header time is out of date")
    for xid, x in plan.get("extras", {}).items():
        path = folder / "guide" / x["guide"]
        text = path.read_text(encoding="utf-8")
        t = tt[xid]
        cell = (f"| ⏱ {t['full']} min, ⏩ Extended |" if not t["core"] else
                f"| ⏱ {t['core']} min core · {t['full']} min full |")
        new = re.sub(r"^\| ⏱ [^|]*\|", cell, text, count=1, flags=re.M)
        if new != text:
            if write:
                path.write_text(new, encoding="utf-8", newline="\n")
            else:
                problems.append(f"{path.relative_to(REPO)}: header time is out of date")
    readme = folder / "README.md"
    text = readme.read_text(encoding="utf-8")
    new = replace_block(replace_block(text, "times", readme_times(plan, tt)), "reading-index", readme_index(plan))
    if new != text:
        if write:
            readme.write_text(new, encoding="utf-8", newline="\n")
        else:
            problems.append(f"{readme.relative_to(REPO)}: time table or reading index is out of date")
    for k, t in tt.items():
        print(f"{k:<3} reading {t['read']:>3} min · core {t['core']:>3} · full {t['full']:>3} · courses +{t['courses']}")
    for p in problems:
        print("✗", p)
    print("Reading plan OK." if not problems else f"{len(problems)} problem(s)." + ("" if write else " Run with --write to regenerate."))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
