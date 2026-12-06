# /// script
# requires-python = ">=3.12"
# dependencies = ["markdown-it-py>=3,<5", "mdit-py-plugins>=0.4", "linkify-it-py>=2", "pyyaml>=6"]
# ///
"""Build the GitHub Pages site: the docs/ pages plus the workshop guides rendered as web pages.

    uv run tools/site/build_site.py                  # build into _site/ (gitignored), check every link
    uv run tools/site/build_site.py --out <folder>   # somewhere else
    uv run --no-project python -m http.server -d _site 8000   # then open http://127.0.0.1:8000

The Markdown files stay the only source. Published as pages: the root README, each workshop's README and
guide/*.md, and the Markdown docs in docs/. A link to a published page becomes a link to its .html page; a
link to anything else in the repository (code, tests, data) goes to that file on GitHub; links to the site's
own HTML pages stay on the site. The build fails if a relative link or an #anchor doesn't resolve.
The pages workflow (.github/workflows/pages.yml) runs this on every push to main and deploys _site.
"""
from __future__ import annotations

import argparse
import html
import posixpath
import re
import shutil
import sys
from pathlib import Path

import yaml
from markdown_it import MarkdownIt
from mdit_py_plugins.tasklists import tasklists_plugin

ROOT = Path(__file__).resolve().parents[2]
REPO = "https://github.com/abou7abiba/ccar-f-workshops"
PAGES = "https://abou7abiba.github.io/ccar-f-workshops/"
WORKSHOPS = {"w1-customer-support-agent": "W1 · Customer support agent"}
# Reading order of a workshop's pages (the sidebar and Previous / Next follow it).
ORDER = ["README.md", "guide/m0-orientation.md", "guide/m1-claude-code-setup.md", "guide/m2-tools-and-errors.md",
         "guide/m3-agentic-loop.md", "guide/m4-enforcement-in-code.md", "guide/m5-judgment-and-context.md",
         "guide/failure-lab.md", "guide/m6-productivity-skill.md", "guide/m7-ci-cd.md", "guide/wrap-up.md",
         "guide/architecture.md", "guide/test-data.md"]
DOCS_MD = ["preparation-resources.md", "series-overview.md", "maintainers.md"]
ALLOWED_TAGS = {"a", "details", "summary", "br", "b", "i", "em", "strong", "code", "kbd", "sub", "sup", "img",
                "p", "div", "span", "hr", "table", "thead", "tbody", "tr", "th", "td", "ul", "ol", "li", "pre",
                "blockquote", "picture", "source"}


# ── which repository files become which pages ──────────────────────────────────
def published() -> dict[str, str]:
    """Repository path of each Markdown source -> site path of its page."""
    pages = {"README.md": "start.html"}
    for ws in WORKSHOPS:
        for rel in sorted((ROOT / ws).glob("guide/*.md")) + [ROOT / ws / "README.md"]:
            src = rel.relative_to(ROOT).as_posix()
            pages[src] = src[:-len("README.md")] + "index.html" if src.endswith("README.md") else src[:-3] + ".html"
    for name in DOCS_MD:
        pages[f"docs/{name}"] = name[:-3] + ".html"
    return pages


def site_path(repo_path: str, pages: dict[str, str]) -> str | None:
    """Where a repository file lives on the site, or None if it isn't published."""
    if repo_path in pages:
        return pages[repo_path]
    if repo_path.startswith("docs/") and not repo_path.endswith(".md"):
        return repo_path[len("docs/"):]                      # docs/*.html etc. are served from the site root
    if "/guide/assets/" in repo_path:
        return repo_path                                     # images used by the guides are copied as they are
    return None


def rel(from_page: str, to_page: str) -> str:
    r = posixpath.relpath(to_page, posixpath.dirname(from_page) or ".")
    return r


# ── GitHub-style heading ids ────────────────────────────────────────────────────
def gh_slug(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def md() -> MarkdownIt:
    m = MarkdownIt("commonmark", {"html": True, "linkify": True, "typographer": False})
    m.enable(["table", "strikethrough", "linkify"])
    m.use(tasklists_plugin)
    return m


def escape_unknown_html(content: str) -> str:
    """GitHub drops tags it doesn't know (e.g. <name> placeholders in prose); show them as text instead."""
    def fix(mt: re.Match) -> str:
        tag = mt.group(1).lower()
        return mt.group(0) if tag in ALLOWED_TAGS else html.escape(mt.group(0))
    return re.sub(r"</?([A-Za-z][A-Za-z0-9-]*)\b[^>]*>", fix, content)


class Page:
    def __init__(self, src: str, out: str, pages: dict[str, str]):
        self.src, self.out, self.pages = src, out, pages
        self.text = (ROOT / src).read_text(encoding="utf-8")
        self.links: list[tuple[str, str]] = []      # (site target page, anchor) to check after the build
        self.missing: list[str] = []
        self.ids: set[str] = set()
        self.has_mermaid = False
        self.title = src

    def fix_url(self, url: str) -> str:
        if url.startswith(PAGES):
            target = url[len(PAGES):] or "index.html"
            path, _, anchor = target.partition("#")
            self.links.append((path or "index.html", anchor))
            return rel(self.out, path or "index.html") + (f"#{anchor}" if anchor else "")
        if re.match(r"^[a-z][a-z0-9+.-]*:", url) or url.startswith("//"):
            return url
        path, _, anchor = url.partition("#")
        if not path:
            self.links.append((self.out, anchor))
            return url
        repo_path = posixpath.normpath(posixpath.join(posixpath.dirname(self.src), path))
        if not (ROOT / repo_path).exists():
            self.missing.append(url)
            return url
        target = site_path(repo_path, self.pages)
        if target:
            self.links.append((target, anchor))
            return rel(self.out, target) + (f"#{anchor}" if anchor else "")
        kind = "tree" if (ROOT / repo_path).is_dir() else "blob"
        return f"{REPO}/{kind}/main/{repo_path}" + (f"#{anchor}" if anchor else "")

    def render(self) -> str:
        m = md()
        tokens = m.parse(self.text)
        seen: dict[str, int] = {}
        for i, t in enumerate(tokens):
            if t.type == "heading_open":
                inline = tokens[i + 1]
                raw = "".join(c.content for c in (inline.children or []) if c.type in ("text", "code_inline"))
                base = gh_slug(raw)
                n = seen.get(base, 0)
                seen[base] = n + 1
                hid = base if n == 0 else f"{base}-{n}"
                t.attrSet("id", hid)
                self.ids.add(hid)
                if t.tag == "h1" and self.title == self.src:
                    self.title = raw.strip()
            if t.type == "fence" and t.info.strip() == "mermaid":
                self.has_mermaid = True
            for c in [t] + list(t.children or []):
                if c.type in ("html_block", "html_inline"):
                    self.ids.update(re.findall(r'<a id="([^"]+)"', c.content))
                if c.type == "link_open" and c.attrGet("href") is not None:
                    c.attrSet("href", self.fix_url(c.attrGet("href")))
                if c.type == "image" and c.attrGet("src"):
                    c.attrSet("src", self.fix_url(c.attrGet("src")))
                if c.type in ("html_block", "html_inline"):
                    c.content = re.sub(r'(href|src)="([^"]+)"', lambda mt: f'{mt.group(1)}="{self.fix_url(mt.group(2))}"',
                                       escape_unknown_html(c.content))
        default_fence = m.renderer.rules.get("fence")

        def fence(_self, tokens, idx, options, env):
            tok = tokens[idx]
            if tok.info.strip() == "mermaid":
                return f'<pre class="mermaid">{html.escape(tok.content)}</pre>\n'
            return default_fence(tokens, idx, options, env)
        m.add_render_rule("fence", fence)
        return m.renderer.render(tokens, m.options, {})


# ── page layout ─────────────────────────────────────────────────────────────────
CSS = """
:root{--bg:#f6f5f1;--panel:#fff;--ink:#1d1d1b;--muted:#6b6a65;--line:#e4e2db;--soft:#efede6;--accent:#b45309;--link:#1d4ed8;
  font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--panel:#1f1f1d;--ink:#ecebe6;--muted:#a3a29b;--line:#33322e;--soft:#2a2a27;--accent:#fbbf24;--link:#60a5fa}}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--ink);font-size:15.5px;line-height:1.6}
a{color:var(--link)}
.top{position:sticky;top:0;z-index:5;background:var(--panel);border-bottom:1px solid var(--line)}
.top nav{max-width:1320px;margin:0 auto;padding:10px 20px;display:flex;gap:18px;align-items:center;flex-wrap:wrap;font-size:14px}
.top nav a{text-decoration:none;color:var(--ink)} .top nav a.brand{font-weight:700} .top nav .sp{flex:1}
.wrap{max-width:1320px;margin:0 auto;display:grid;grid-template-columns:250px minmax(0,1fr) 220px;gap:28px;padding:0 20px}
.wrap.nosidebar{grid-template-columns:minmax(0,1fr) 220px;max-width:1100px}
aside.side{position:sticky;top:52px;align-self:start;max-height:calc(100vh - 60px);overflow:auto;padding:20px 0;font-size:14px}
aside.side h4{margin:0 0 8px;font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)}
aside.side a{display:block;padding:4px 10px;border-radius:6px;text-decoration:none;color:var(--ink)}
aside.side a.on{background:var(--soft);font-weight:650;box-shadow:inset 3px 0 0 var(--accent)}
aside.toc{position:sticky;top:52px;align-self:start;max-height:calc(100vh - 60px);overflow:auto;padding:24px 0;font-size:13px}
aside.toc a{display:block;padding:2px 0;color:var(--muted);text-decoration:none} aside.toc a:hover{color:var(--ink)}
article{padding:24px 0 40px;min-width:0}
article h1{font-size:30px;line-height:1.25;margin:4px 0 16px} article h2{font-size:22px;margin:34px 0 10px;padding-top:6px;border-top:1px solid var(--line)}
article h3{font-size:18px;margin:26px 0 8px}
article table{border-collapse:collapse;display:block;overflow-x:auto;font-size:14px;margin:12px 0}
article th,article td{border:1px solid var(--line);padding:6px 10px;vertical-align:top;text-align:left}
article th{background:var(--soft)}
article code{background:var(--soft);border-radius:4px;padding:1px 5px;font-size:.88em}
article pre{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px;overflow-x:auto;font-size:13.5px;line-height:1.5}
article pre code{background:none;padding:0;font-size:inherit}
article blockquote{margin:12px 0;padding:8px 16px;border-left:4px solid var(--accent);background:var(--panel);border-radius:0 8px 8px 0}
article details{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:8px 14px;margin:10px 0}
article summary{cursor:pointer;font-weight:600}
article img{max-width:100%;height:auto;background:#fff;border-radius:8px}
article .task-list-item{list-style:none} article .task-list-item input{margin-right:6px}
pre.mermaid{background:#fff;text-align:center}
.pager{display:flex;justify-content:space-between;gap:12px;margin-top:36px;padding-top:16px;border-top:1px solid var(--line)}
.pager a{display:block;border:1px solid var(--line);border-radius:10px;padding:10px 14px;text-decoration:none;color:var(--ink);background:var(--panel);max-width:48%}
.pager small{display:block;color:var(--muted)}
.src{font-size:13px;color:var(--muted);margin-top:22px}
@media (max-width:1100px){.wrap{grid-template-columns:220px minmax(0,1fr)} aside.toc{display:none} .wrap.nosidebar{grid-template-columns:minmax(0,1fr)}}
@media (max-width:760px){.wrap{grid-template-columns:minmax(0,1fr)} aside.side{position:static;max-height:none;padding:12px 0 0;border-bottom:1px solid var(--line)}}
"""
HLJS = ('<link rel="stylesheet" media="(prefers-color-scheme: light)" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github.min.css">'
        '<link rel="stylesheet" media="(prefers-color-scheme: dark)" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github-dark.min.css">'
        '<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>'
        '<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/powershell.min.js"></script>'
        '<script>document.addEventListener("DOMContentLoaded",()=>document.querySelectorAll("pre code").forEach(el=>{'
        'if(!/language-(text|mermaid)/.test(el.className))hljs.highlightElement(el)}));</script>')
MERMAID = ('<script type="module">import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";'
           'mermaid.initialize({startOnLoad:true,theme:"default"});</script>')


def layout(p: Page, body: str, sidebar: str, pager: str, toc: list[tuple[str, str]]) -> str:
    home = rel(p.out, "index.html")
    nav = (f'<a class="brand" href="{home}">CCAR-F workshops</a>'
           f'<a href="{rel(p.out, "w1-customer-support-agent/index.html")}">Workshop 1</a>'
           f'<a href="{rel(p.out, "CCAR-F_Exam_Simulator.html")}">Exam Simulator</a>'
           f'<a href="{rel(p.out, "CCAR-F_Progress_Tracker.html")}">Progress Tracker</a>'
           f'<a href="{rel(p.out, "preparation-resources.html")}">Resources</a><span class="sp"></span>'
           f'<a href="{REPO}">GitHub ↗</a>')
    toc_html = "".join(f'<a href="#{i}">{html.escape(t)}</a>' for i, t in toc)
    side = f'<aside class="side">{sidebar}</aside>' if sidebar else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(p.title)} · CCAR-F workshops</title>
<style>{CSS}</style>
{HLJS}
{MERMAID if p.has_mermaid else ""}
</head>
<body>
<header class="top"><nav>{nav}</nav></header>
<div class="wrap{"" if sidebar else " nosidebar"}">
{side}
<article>
{body}
{pager}
<p class="src">This page is generated from <a href="{REPO}/blob/main/{p.src}">{p.src}</a> on GitHub, where you can also see its history.</p>
</article>
<aside class="toc">{"<b>On this page</b>" + toc_html if toc else ""}</aside>
</div>
</body>
</html>
"""


def short(title: str) -> str:
    """Sidebar label: "M2 — Tools and structured errors" -> "M2 · Tools and structured errors"; a workshop's
    README -> "Overview and setup"; anything else up to its first dash."""
    m = re.match(r"^(M\d+[ab]?)\s+—\s+(.*)$", title)
    if m:
        return f"{m.group(1)} · {m.group(2)}"
    if title.startswith("Workshop "):
        return "Overview and setup"
    return re.sub(r"\s+—.*$", "", title)


def nav_labels(ws: str) -> dict[str, str]:
    """Short sidebar labels from the workshop's reading plan: "M4 · Enforcement in code"."""
    plan_file = ROOT / ws / "guide" / "reading-plan.yaml"
    if not plan_file.exists():
        return {}
    plan = yaml.safe_load(plan_file.read_text(encoding="utf-8"))
    out = {}
    for mid, m in {**plan.get("modules", {}), **plan.get("extras", {})}.items():
        out[f"{ws}/guide/{m['guide']}"] = f"{mid} · {m['title']}" if mid.startswith("M") else m["title"]
    return out


def build(out: Path) -> list[str]:
    pages = published()
    built: dict[str, Page] = {}
    rendered: dict[str, str] = {}
    for src, dst in pages.items():
        p = Page(src, dst, pages)
        rendered[dst] = p.render()
        built[dst] = p
    problems = [f"{p.src}: missing {u}" for p in built.values() for u in p.missing]

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    # docs/ files (start page, simulator, tracker, .nojekyll): copied, with GitHub links to published pages
    # rewritten to the pages themselves
    for f in sorted((ROOT / "docs").iterdir()):
        if f.is_file() and f.suffix != ".md":
            data = f.read_bytes()
            if f.suffix == ".html":
                text = data.decode("utf-8")
                for src, dst in pages.items():
                    text = text.replace(f"{REPO}/blob/main/{src}", dst)
                data = text.encode("utf-8")
            (out / f.name).write_bytes(data)
    for ws in WORKSHOPS:
        assets = ROOT / ws / "guide" / "assets"
        if assets.exists():
            shutil.copytree(assets, out / ws / "guide" / "assets")

    for dst, p in built.items():
        ws = next((w for w in WORKSHOPS if p.src.startswith(w + "/")), None)
        sidebar = pager = ""
        if ws:
            order = [f"{ws}/{o}" for o in ORDER if (ROOT / ws / o).exists()]
            order += [s for s in pages if s.startswith(ws + "/") and s not in order]
            labels = nav_labels(ws)
            links = []
            for s in order:
                t = labels.get(s) or short(built[pages[s]].title)
                links.append(f'<a class="{"on" if s == p.src else ""}" href="{rel(dst, pages[s])}">{html.escape(t)}</a>')
            sidebar = f"<h4>{html.escape(WORKSHOPS[ws])}</h4>" + "".join(links)
            i = order.index(p.src)
            prev_ = order[i - 1] if i > 0 else None
            next_ = order[i + 1] if i + 1 < len(order) else None
            pager = '<nav class="pager">' + (
                f'<a href="{rel(dst, pages[prev_])}"><small>← Previous</small>{html.escape(short(built[pages[prev_]].title))}</a>' if prev_ else "<span></span>") + (
                f'<a href="{rel(dst, pages[next_])}" style="text-align:right"><small>Next →</small>{html.escape(short(built[pages[next_]].title))}</a>' if next_ else "") + "</nav>"
        toc = [(hid, re.sub(r"<[^>]+>", "", t)) for hid, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', rendered[dst])]
        target = out / dst
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(layout(p, rendered[dst], sidebar, pager, [(i, html.unescape(t)) for i, t in toc]),
                          encoding="utf-8", newline="\n")

    # every link inside the site must land on a page, and every #anchor on an id
    ids = {dst: p.ids for dst, p in built.items()}
    for dst, p in built.items():
        for target, anchor in p.links:
            if not (out / target).exists():
                problems.append(f"{p.src}: links to {target}, which isn't on the site")
            elif anchor and target in ids and anchor not in ids[target]:
                problems.append(f"{p.src}: #{anchor} isn't a heading in {target}")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=ROOT / "_site")
    a = ap.parse_args()
    problems = build(a.out)
    for pr in problems:
        print(pr)
    n = sum(1 for _ in a.out.rglob("*.html"))
    print(f"{n} pages in {a.out}" + (f" · {len(problems)} problem(s)" if problems else " · all links resolve"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
