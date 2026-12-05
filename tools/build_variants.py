"""Derive the starter and every checkpoint of a workshop from its reference (maintainers only).

  uv run --no-project python tools/build_variants.py w1 --from <solution tree> --stage 0 --to <dir>
  uv run --no-project python tools/build_variants.py w1 --from <solution tree> --check

--stage N writes the tree as it is after module N (0 = the starter on main). It copies the reference
and replaces everything that belongs to a later module with the stubs in tools/variants/<ws>/spec.py.
--check builds every stage and verifies: stage 7 is identical to the reference, and every stage
parses as Python. docs/maintainers.md shows how the branches and tags are rebuilt from these stages.
"""
from __future__ import annotations

import argparse
import ast
import importlib.util
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKIP = {".git", ".venv", "__pycache__", ".pytest_cache", "report.json"}


def load_spec(ws: str):
    path = REPO / "tools" / "variants" / ws / "spec.py"
    spec = importlib.util.spec_from_file_location(f"variants_{ws}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _offsets(text: str) -> list[int]:
    starts, pos = [0], 0
    for line in text.splitlines(keepends=True):
        pos += len(line)
        starts.append(pos)
    return starts


def _find(tree: ast.Module, edit: dict) -> ast.AST:
    for node in tree.body:
        if edit["kind"] in ("function", "remove_tool", "description") and isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if edit["kind"] == "function" and node.name == edit["name"]:
                return node
            for deco in node.decorator_list:
                if (isinstance(deco, ast.Call) and getattr(deco.func, "id", None) == "register"
                        and isinstance(deco.args[0], ast.Constant) and deco.args[0].value == edit["name"]):
                    return deco.args[1] if edit["kind"] == "description" else node
        if edit["kind"] == "assign" and isinstance(node, ast.Assign) and any(
                getattr(t, "id", None) == edit["name"] for t in node.targets):
            return node
    raise SystemExit(f"{edit['file']}: no {edit['kind']} named {edit['name']!r} in the reference")


def apply_edits(text: str, edits: list[dict]) -> str:
    """Apply several edits to one file, computed against the original text, bottom-up."""
    tree, starts, spans = ast.parse(text), _offsets(text), []
    for edit in edits:
        node = _find(tree, edit)
        if edit["kind"] == "description":
            a = starts[node.lineno - 1] + node.col_offset
            b = starts[node.end_lineno - 1] + node.end_col_offset
            spans.append((a, b, edit["text"]))
        elif edit["kind"] in ("function", "assign"):
            first = node.lineno
            if edit["kind"] == "assign":        # take the comment block right above the assignment too
                while first > 1 and text.splitlines()[first - 2].startswith("#"):
                    first -= 1
            spans.append((starts[first - 1], starts[node.end_lineno], edit["text"] + "\n"))
        else:                                   # remove_tool: decorators, the def, and its comment header
            lines = text.splitlines(keepends=True)
            first = node.decorator_list[0].lineno if node.decorator_list else node.lineno
            while first > 1 and lines[first - 2].startswith("#"):
                first -= 1
            last = node.end_lineno
            while last < len(lines) and not lines[last].strip():
                last += 1
            spans.append((starts[first - 1], starts[last], ""))
    for a, b, new in sorted(spans, reverse=True):
        text = text[:a] + new + text[b:]
    return text


def build(ws: str, src: Path, stage: int, dst: Path) -> None:
    spec = load_spec(ws)
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=lambda d, names: [n for n in names if n in SKIP or n.endswith(".egg-info")])
    by_file: dict[str, list[dict]] = {}
    for edit in spec.EDITS:
        if edit["module"] > stage:
            by_file.setdefault(edit["file"], []).append(edit)
    for rel, edits in by_file.items():
        path = dst / rel
        path.write_text(apply_edits(path.read_text(encoding="utf-8"), edits), encoding="utf-8", newline="\n")
    files = REPO / "tools" / "variants" / ws / "files"
    for rel, module in spec.WHOLE_FILES.items():
        if module > stage:
            shutil.copyfile(files / rel, dst / rel)
    for rel, module in spec.REMOVED_UNTIL.items():
        if module > stage and (dst / rel).exists():
            (dst / rel).unlink()
            parent = (dst / rel).parent
            while parent != dst and not any(parent.iterdir()):   # git doesn't keep empty folders either
                parent.rmdir()
                parent = parent.parent


def same_tree(a: Path, b: Path) -> list[str]:
    def files(root: Path) -> dict[str, bytes]:
        return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*")
                if p.is_file() and not (set(p.relative_to(root).parts) & SKIP) and ".egg-info" not in str(p)}
    fa, fb = files(a), files(b)
    return sorted(k for k in fa.keys() | fb.keys() if fa.get(k) != fb.get(k))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ws")
    ap.add_argument("--from", dest="src", required=True, type=Path, help="the reference tree (solution branch)")
    ap.add_argument("--stage", type=int)
    ap.add_argument("--to", type=Path)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if not args.check:
        build(args.ws, args.src, args.stage, args.to)
        print(f"{args.ws} stage {args.stage} → {args.to}")
        return 0
    problems = 0
    with tempfile.TemporaryDirectory() as tmp:
        modules = max(e["module"] for e in load_spec(args.ws).EDITS)
        for stage in range(0, 8):
            out = Path(tmp) / f"stage{stage}"
            build(args.ws, args.src, stage, out)
            for py in out.rglob("*.py"):
                try:
                    ast.parse(py.read_text(encoding="utf-8"))
                except SyntaxError as e:
                    print(f"stage {stage}: {py.relative_to(out)} doesn't parse: {e}")
                    problems += 1
        diff = same_tree(Path(tmp) / f"stage{max(modules, 7)}", args.src)
        if diff:
            print("The last stage differs from the reference in:", *diff, sep="\n  ")
            problems += 1
    print("Variants OK." if not problems else f"{problems} problem(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
