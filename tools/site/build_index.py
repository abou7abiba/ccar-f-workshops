"""Build docs/index.html, the start page of the GitHub Pages site (https://abou7abiba.github.io/ccar-f-workshops/).

    uv run --project w1-customer-support-agent python tools/site/build_index.py           # write docs/index.html
    uv run --project w1-customer-support-agent python tools/site/build_index.py --check   # CI: is it in step?

GitHub Pages serves main:/docs as plain files (docs/.nojekyll turns Jekyll off), so the site's root needs an
index.html. The workshop list, module times and practice-set sizes come from the same sources as the progress
tracker (each workshop's guide/reading-plan.yaml and the simulator's sets), so the page can't drift from the
guides. Guides and Markdown docs are linked on GitHub, where Markdown is rendered.
"""
from __future__ import annotations

import argparse
import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "tracker"))
import check_reading  # noqa: E402
import build_tracker as bt  # noqa: E402

OUT = ROOT / "docs" / "index.html"
REPO = bt.REPO
SCEN = {"S1": "Customer Support Resolution Agent", "S2": "Code Generation with Claude Code",
        "S3": "Multi-Agent Research System", "S4": "Developer Productivity with Claude",
        "S5": "Claude Code for CI/CD", "S6": "Structured Data Extraction"}
SUMMARY = {
    "W1": "“Pine”, a support agent with MCP tools, structured errors, a stop_reason loop, a refund-limit hook, "
          "escalation, a /new-tool skill and a Claude Code PR review in CI.",
    "W2": "A coordinator with search, analysis and synthesis subagents producing a cited brief.",
    "W3": "An extraction pipeline with JSON schemas, validation and retry, a Message Batches run and a review queue.",
}
e = html.escape


def hm(minutes: int) -> str:
    return f"{minutes // 60} h {minutes % 60:02d}" if minutes >= 60 else f"{minutes} min"


def workshop_card(w: dict, sizes: dict[str, int]) -> str:
    tracks = " ".join(f'<span class="pill" title="{e(SCEN[s])}">{s}</span>' for s in w["tracks"])
    head = (f'<div class="wtop"><span class="wid">{w["id"]}</span><h3>{e(w["title"].split(" — ", 1)[-1])}</h3>'
            f'{"<span class=planned>planned</span>" if w.get("planned") else ""}</div>'
            f'<p class="meta"><span class="pill P" title="{e(SCEN[w["scenario"]])}">{w["scenario"]}</span> '
            f'{e(SCEN[w["scenario"]])} · tracks {tracks} · builds Exam Guide {w["main"]}'
            f'{" (+ part of " + ", ".join(w["track"]) + ")" if w["track"] else ""}</p>'
            f'<p>{e(SUMMARY[w["id"]])}</p>')
    if w.get("planned"):
        return f'<article class="card planned-card">{head}<p class="muted">Same model as Workshop 1: reading as you go, tests as the spec, a practice set per module.</p></article>'
    folder = next(x["folder"] for x in bt.WORKSHOPS if x["id"] == w["id"])
    _, plan = check_reading.load(w["id"].lower())
    tt = check_reading.totals(plan)
    rows = []
    for m in bt.live_modules({**w, "folder": folder}, sizes):
        mid = m["id"].split(".")[1]
        t = tt[mid]
        name = f'{m["n"]} {m["t"]}'.strip()
        time = f'+{t["full"]} min' if m["opt"] else f'{t["core"]} / {t["full"]} min'
        practice = (f'<a href="./CCAR-F_Exam_Simulator.html#set={m["set"]}">{m["q"]} questions</a>'
                    if m["set"] else "—")
        ts = ", ".join([f"<b>{n}</b>" for n in m["P"]] + m["R"]) or "—"
        rows.append(f'<tr><td class="l"><a href="{m["url"]}">{e(name)}</a></td><td>{m["s"] or "—"}</td>'
                    f'<td class="l">{ts}</td><td>{t["read"] or "—"}</td><td>{time}</td><td>{practice}</td></tr>')
    core = sum(tt[k]["core"] for k in tt)
    full = sum(tt[k]["full"] for k in tt)
    read = sum(tt[k]["read"] for k in tt)
    readme = f"{REPO}/blob/main/{folder}/README.md"
    return f'''<article class="card">{head}
  <p class="cta"><a class="btn primary" href="{readme}">Start {w["id"]}: README and the 10-minute Prepare checklist →</a>
  <a class="btn" href="./CCAR-F_Exam_Simulator.html#set={w["id"].lower()}-all">{w["id"]} practice set ({sizes.get(w["id"].lower() + "-all", 0)} questions)</a></p>
  <p class="muted">About {hm(core)} core / {hm(full)} full, of which {read} min is reading (no pre-read: each module's
  “Learn first” has its own). Do the modules in order. Bold task statements are practised as primary.</p>
  <table><thead><tr><th class="l">Module (guide)</th><th>Scenario</th><th class="l">Task statements</th><th>Reading (min)</th><th>Core / full</th><th>Practice set</th></tr></thead>
  <tbody>{"".join(rows)}</tbody></table>
</article>'''


def render() -> str:
    sizes = bt.set_sizes()
    cards = "\n".join(workshop_card({k: v for k, v in w.items() if k != "folder"}, sizes) for w in bt.WORKSHOPS)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CCAR-F hands-on workshops</title>
<meta name="description" content="Self-paced developer workshops for the Claude Certified Architect – Foundations exam, with an exam simulator and a progress tracker.">
<style>
  :root{{--bg:#f6f5f1;--panel:#fff;--ink:#1d1d1b;--muted:#6b6a65;--line:#e4e2db;--soft:#efede6;--accent:#b45309;--link:#1d4ed8;
    font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}}
  @media (prefers-color-scheme:dark){{:root{{--bg:#141413;--panel:#1f1f1d;--ink:#ecebe6;--muted:#a3a29b;--line:#33322e;--soft:#2a2a27;--accent:#fbbf24;--link:#60a5fa}}}}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--bg);color:var(--ink);font-size:15px;line-height:1.5}}
  main,header,footer{{max-width:1100px;margin:0 auto;padding:0 24px}}
  header{{padding-top:36px}}
  h1{{font-size:28px;margin:0 0 6px}} h2{{font-size:18px;margin:30px 0 10px}} h3{{font-size:17px;margin:0}}
  .lead{{color:var(--muted);margin:0 0 4px;max-width:820px}}
  a{{color:var(--link)}}
  .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}}
  .card{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin-bottom:12px}}
  .card.tool{{display:flex;flex-direction:column;gap:6px}} .card.tool a.big{{font-weight:650;font-size:16px}}
  .planned-card{{opacity:.72}}
  .wtop{{display:flex;align-items:center;gap:10px}}
  .wid{{border:1.5px solid var(--accent);color:var(--accent);border-radius:6px;padding:0 6px;font-weight:700;font-size:13px}}
  .planned{{font-size:12px;font-style:italic;color:var(--muted);border:1px solid var(--line);border-radius:5px;padding:0 6px}}
  .meta{{color:var(--muted);font-size:13px;margin:6px 0}}
  .muted{{color:var(--muted);font-size:13px}}
  .pill{{display:inline-block;border:1px solid var(--line);border-radius:5px;padding:0 5px;font-size:12px;font-weight:650;color:var(--ink)}}
  .pill.P{{background:var(--ink);color:var(--panel);border-color:var(--ink)}}
  .cta{{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 4px}}
  .btn{{display:inline-block;border:1px solid var(--line);border-radius:8px;padding:6px 12px;text-decoration:none;color:var(--ink);background:var(--soft);font-weight:600;font-size:14px}}
  .btn.primary{{background:var(--accent);border-color:var(--accent);color:#fff}}
  @media (prefers-color-scheme:dark){{.btn.primary{{color:#1d1d1b}}}}
  table{{width:100%;border-collapse:collapse;font-size:13.5px;margin-top:8px;font-variant-numeric:tabular-nums}}
  th,td{{border-bottom:1px solid var(--line);padding:6px 6px;text-align:center;vertical-align:top}}
  th{{color:var(--muted);font-weight:600;font-size:12px}} .l{{text-align:left}}
  ol.steps{{margin:0;padding-left:20px}} ol.steps li{{margin:4px 0}}
  code{{background:var(--soft);border-radius:4px;padding:1px 5px;font-size:13px}}
  footer{{color:var(--muted);font-size:12.5px;padding:24px;border-top:1px solid var(--line);margin-top:28px}}
</style>
</head>
<body>
<header>
  <h1>CCAR-F hands-on workshops</h1>
  <p class="lead">Self-paced developer workshops for the <b>Claude Certified Architect – Foundations</b> exam. Each workshop builds
  a small, working slice of a realistic system with the Claude Agent SDK, Claude Code and GitHub, and practises the exam's
  task statements as you go. Together the three workshops are planned to cover all five domains and all 30 task statements.</p>
  <p class="muted"><a href="{REPO}">Repository on GitHub</a> · <a href="{bt.EXAM_GUIDE_WEB}">Exam Guide (certification page)</a></p>
</header>
<main>
  <h2>Start here</h2>
  <div class="card"><ol class="steps">
    <li>Open the <a href="{REPO}/blob/main/README.md#getting-started">Getting started</a> steps: fork or clone the repository with all its branches.</li>
    <li>Open <a href="{REPO}/blob/main/w1-customer-support-agent/README.md">Workshop 1's README</a> and do its 10-minute <b>Prepare</b> checklist (key, tools, which Academy courses you've done).</li>
    <li>Do the modules in order. Each module starts with its own timed <b>📚 Learn first</b> and ends with <b>Practise now</b>, a set of exam-style questions.</li>
    <li>Tick what you finish in the <a href="./CCAR-F_Progress_Tracker.html">Progress Tracker</a> to see your coverage by domain, scenario and exercise.</li>
  </ol></div>

  <h2>Tools</h2>
  <div class="grid">
    <div class="card tool"><a class="big" href="./CCAR-F_Exam_Simulator.html">CCAR-F Exam Simulator</a>
      <span class="muted">Three 60-question tests in the exam's blueprint, practice and exam modes, per-option explanations, and a practice set per workshop module.</span></div>
    <div class="card tool"><a class="big" href="./CCAR-F_Progress_Tracker.html">CCAR-F Progress Tracker</a>
      <span class="muted">Tick off resources and workshop modules; see readiness by domain, scenario and Exam Guide exercise. Saved in your browser.</span></div>
    <div class="card tool"><a class="big" href="{REPO}/blob/main/docs/preparation-resources.md">Preparation Resources</a>
      <span class="muted">The minimum free resource set (R1–R20, P1–P7) and the matrices that map them to domains, task statements and scenarios.</span></div>
    <div class="card tool"><a class="big" href="{REPO}/blob/main/docs/series-overview.md">Series overview</a>
      <span class="muted">How the workshops are built, and which workshop practises each task statement.</span></div>
  </div>

  <h2>Workshops</h2>
{cards}

  <h2>Offline</h2>
  <div class="card"><p class="muted" style="margin:0">Everything here is also in your clone. Open <code>docs/index.html</code>, the simulator or the tracker
  straight from the <code>docs</code> folder, and read the guides in each workshop's <code>guide</code> folder (in VS Code, open a guide and press
  <code>Ctrl+Shift+V</code>). To open a practice set offline, run <code>uv run --no-project python ..\\tools\\practice.py w1-m2</code> from the workshop folder.</p></div>
</main>
<footer>Built by <code>tools/site/build_index.py</code> from each workshop's reading plan and the simulator's practice sets; CI checks that it's up to date.</footer>
</body>
</html>
'''


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="fail if docs/index.html is out of date")
    a = ap.parse_args()
    page = render()
    if a.check:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != page:
            print("docs/index.html is out of date: run tools/site/build_index.py")
            return 1
        print("Site index OK.")
        return 0
    OUT.write_text(page, encoding="utf-8", newline="\n")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
