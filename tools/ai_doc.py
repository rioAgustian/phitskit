"""Write the whole library into one Markdown file that an AI assistant can read.

    python tools/ai_doc.py phitskit.md

The file is generated, never edited by hand: the guide and API pages follow the ``nav`` of
``mkdocs.yml``, each ``::: phitskit...`` line of an API page is replaced by the source code of that
object, and the code that no API page shows follows at the end, so every line appears once. Pages in
``exclude_docs`` are left out, and so are the objects that only those pages document. Only the
standard library is used. ``.github/workflows/ai-doc.yml`` runs this on every push to ``main``.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://rioagustian.github.io/phitskit/"
#: The pages of a changelog describe old versions, so it goes to the end of the file.
CHANGELOG = "changelog.md"
_FENCE = re.compile(r"^\s*(```+|~~~+)")
_DIRECTIVE = re.compile(r"^::: phitskit\.(\w+)(?:\.(\w+))?\s*$")


def nav_pages(config: str) -> list[str]:
    """The pages of the ``nav`` of ``mkdocs.yml``, in order."""
    nav = config.split("\nnav:\n", 1)[1]
    return re.findall(r"^\s*- (?:.*: )?(\S+\.md)\s*$", nav, re.M)


def excluded_pages(config: str) -> list[Path]:
    """The Markdown files that ``exclude_docs`` keeps out of the site."""
    block = re.search(r"^exclude_docs: \|\n((?:[ \t]+\S.*\n)+)", config, re.M)
    pages = []
    for entry in block.group(1).split() if block else []:
        path = ROOT / "docs" / entry.strip("/")
        pages += sorted(path.rglob("*.md")) if path.is_dir() else [path]
    return pages


def documented(text: str) -> set[tuple[str, str]]:
    """The ``(module, name)`` pairs that a page documents."""
    return {m.groups() for m in map(_DIRECTIVE.match, text.splitlines()) if m and m.group(2)}


class module_source:
    """The source of one module, cut into its top-level statements."""

    def __init__(self, path: Path):
        self.name = path.stem
        self.lines = path.read_text(encoding="utf-8").splitlines()
        self.tree = ast.parse("\n".join(self.lines))
        self.spans = {}  # name -> (first line, last line), 0-based and half open
        for node in self.tree.body:
            for name in self._names(node):
                first = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
                while first > 1 and self.lines[first - 2].startswith("#"):
                    first -= 1  # the comment block above belongs to the object
                self.spans[name] = (first - 1, node.end_lineno)

    @staticmethod
    def _names(node) -> list[str]:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            return [node.name]
        targets = (node.targets if isinstance(node, ast.Assign)
                   else [node.target] if isinstance(node, ast.AnnAssign) else [])
        return [t.id for t in targets if isinstance(t, ast.Name)]

    def code(self, name: str) -> str:
        first, last = self.spans[name]
        return "\n".join(self.lines[first:last])

    def summary(self, name: str) -> str:
        """The first sentence of the docstring of a function or class."""
        for node in self.tree.body:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name == name:
                paragraph = (ast.get_docstring(node) or "").split("\n\n")[0]
                paragraph = " ".join(paragraph.replace("``", "`").split())
                return re.split(r"(?<=[^.]\.)\s", paragraph)[0]
        return ""

    def used_only_by(self, hidden: set[str], elsewhere: str) -> set[str]:
        """``hidden`` with its aliases and the private helpers that nothing else uses."""
        hidden = hidden & set(self.spans)
        while True:
            kept = {n: self.code(n) for n in self.spans if n not in hidden}
            more = set()
            for name, code in kept.items():
                others = "\n".join([elsewhere] + [c for n, c in kept.items() if n != name])
                alias = re.fullmatch(r"\w+ = (\w+)", code)
                if (alias and alias.group(1) in hidden
                        or name.startswith("_") and not re.search(rf"\b{name}\b", others)):
                    more.add(name)
            if not more:
                return hidden
            hidden |= more

    def rest(self, shown: set[str], hidden: set[str]) -> str:
        """The module without the objects that are shown elsewhere or hidden."""
        if hidden:  # the docstring and the imports would name the hidden objects
            keep = sorted(set(self.spans) - shown - hidden, key=lambda n: self.spans[n])
            return "\n\n".join(self.code(name) for name in keep)
        out, cut = list(self.lines), {}
        for name in (shown | hidden) & set(self.spans):
            first, last = self.spans[name]
            cut[first] = f"# {name}: see the API reference above" if name in shown else None
            out[first:last] = [None] * (last - first)
        for first, note in cut.items():
            out[first] = note
        text = "\n".join(line for line in out if line is not None)
        return re.sub(r"\n{3,}", "\n\n", text).strip()


def fenced(code: str) -> str:
    """A Python code block; the fence is longer than any fence inside."""
    ticks = "`" * max([3] + [len(run) + 1 for run in re.findall(r"`{3,}", code)])
    return f"{ticks}python\n{code}\n{ticks}"


def plain_markdown(text: str, level: int) -> str:
    """A MkDocs page as plain Markdown, its headings moved down by ``level``."""
    out, fence = [], None
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)
    text = re.sub(r"<!--.*?-->|<(svg|style|script|iframe)\b.*?</\1>", "", text, flags=re.S)
    block = None  # indentation of an open admonition or tab
    for line in text.splitlines():
        if block is not None:
            if line.startswith(block + "    "):
                line = block + line[len(block) + 4:]
            elif line.strip():
                block = None
        mark = _FENCE.match(line)
        if mark and fence is None:
            fence = mark.group(1)
        elif mark and line.strip() == fence:
            fence = None
        elif fence is None:
            head = re.match(r'^(\s*)(?:!!!|\?\?\?\+?|===)\s*([\w ]*?)\s*(?:"(.*)")?\s*$', line)
            if head and block is None:
                block = head.group(1)
                kind, title = head.group(2).capitalize(), head.group(3)
                out += [f"{block}**{': '.join(filter(None, (kind, title)))}**", ""]
                continue
            elif re.match(r"^#+ ", line):
                line = "#" * level + line
            line = re.sub(r"!\[([^\]]*)\]\([^)]*\)(\{[^}]*\})?", r"(figure: \1)", line)
            line = re.sub(r"\[([^\]]*)\]\((?!https?:)[^)]*\)", r"\1", line)  # links inside the site
            line = re.sub(r"(?<=\))\{[^}`]*\}|\{\s*[.#:][^}`]*\}", "", line)
            line = re.sub(r":(?:material|octicons|fontawesome)-[\w-]+:", "", line)
            line = re.sub(r"</?code>", "`", line.replace("<wbr>", ""))
            line = re.sub(r"</?(?:div|span|a|img|p|br|strong|small|figure|figcaption)\b[^>]*>", " ",
                          line).rstrip()
        out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def notebook_text(path: Path, level: int) -> str:
    """The text and the code of a notebook, without outputs."""
    parts = []
    for cell in json.loads(path.read_text(encoding="utf-8"))["cells"]:
        source = "".join(cell["source"]).strip()
        if source:
            parts.append(fenced(source) if cell["cell_type"] == "code"
                         else plain_markdown(source, level))
    return "\n\n".join(parts)


def build(commit: str = "") -> str:
    """The whole file as text."""
    docs = ROOT / "docs"
    config = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    pages = {name: (docs / name).read_text(encoding="utf-8") for name in nav_pages(config)}
    modules = {p.stem: module_source(p) for p in sorted((ROOT / "src/phitskit").glob("*.py"))}
    package = modules.pop("__init__")

    shown = set().union(*(documented(text) for text in pages.values()))
    hidden = set().union(*(documented(p.read_text(encoding="utf-8"))
                           for p in excluded_pages(config))) - shown

    def part(objects, module):
        return {name for mod, name in objects if mod == module}

    # A module whose public objects are all hidden is left out as a whole.
    gone = {m for m, src in modules.items() if part(hidden, m) and not
            {n for n in src.spans if not n.startswith("_") and n[0].islower()} - part(hidden, m)}
    hidden_names = {name for _, name in hidden}
    left_out = {}
    for module, src in modules.items():
        others = "\n".join("\n".join(s.lines) for m, s in modules.items()
                           if m != module and m not in gone)
        left_out[module] = (src.used_only_by(part(hidden, module) | {"__all__"}, others)
                            if part(hidden, module) else set())

    version = ast.literal_eval(package.code("__version__").split("=", 1)[1].strip())
    out = [f"# phitskit {version}: complete reference for AI assistants",
           "This file holds the documentation, the example notebooks and the source code of the "
           "Python library phitskit. It is generated from the repository on every change of the "
           "code, so do not edit it. "
           f"Repository: https://github.com/rioAgustian/phitskit. Documentation: {SITE}"
           + (f". Generated from commit {commit}." if commit else "."),
           "Contents: 1. Public names. 2. User guide. 3. API reference (with source code). "
           "4. Example notebooks. 5. Internal source code. 6. Changelog.",
           "# 1. Public names",
           "Everything here is imported with `import phitskit as pk`."]

    homes = {}
    for module, src in modules.items():
        for name in src.spans:
            homes.setdefault(name, module)
    rows = []
    public = ast.literal_eval(package.code("__all__").split("=", 1)[1].strip())
    for name in sorted(public, key=str.lower):
        module = homes.get(name)
        if name not in hidden_names and module and module not in gone:
            summary = modules[module].summary(name)
            rows.append(f"- `pk.{name}` ({module}.py)" + (f": {summary}" if summary else ""))
    out.append("\n".join(rows))

    def add_pages(names):
        for name in names:
            url = SITE + re.sub(r"(index)?\.md$", "", name)
            lines, skip = [], False
            for line in pages[name].splitlines():
                m = _DIRECTIVE.match(line)
                if m:
                    module, obj = m.groups()
                    lines += ([f"## phitskit.{module}.{obj}", "", fenced(modules[module].code(obj))]
                              if obj else [ast.get_docstring(modules[module].tree) or ""])
                elif not (skip and (line.startswith("    ") or not line.strip())):
                    lines.append(line)  # the indented lines after ::: are mkdocstrings options
                    skip = False
                    continue
                skip = True
            out.append(f"{plain_markdown(chr(10).join(lines), 1)}\n\n(Page: {url})")

    out.append("# 2. User guide")
    add_pages(n for n in pages if not n.startswith("api/") and n != CHANGELOG)
    out.append("# 3. API reference")
    add_pages(n for n in pages if n.startswith("api/"))

    out.append("# 4. Example notebooks")
    uses_hidden = re.compile(r"\bpk\.(?:%s)\b" % "|".join(sorted(hidden_names) or ["(?!)"]))
    for path in sorted((ROOT / "notebooks").glob("*.ipynb")):
        text = notebook_text(path, 2)
        if not uses_hidden.search(text):
            out += [f"## Notebook {path.stem}", text]

    out += ["# 5. Internal source code",
            "The rest of each module: helpers and constants that the API reference does not show."]
    for module, src in modules.items():
        if module not in gone:
            out += [f"## src/phitskit/{module}.py",
                    fenced(src.rest(part(shown, module), left_out[module]))]

    out += ["# 6. Changelog",
            "History of the library. An older entry may describe behavior that has changed since."]
    if CHANGELOG in pages:
        out.append(plain_markdown(pages[CHANGELOG], 1))
    return "\n\n".join(out) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Write phitskit into one Markdown file for AI.")
    parser.add_argument("output", type=Path)
    parser.add_argument("--commit", default="", help="commit to name in the file")
    args = parser.parse_args()
    text = build(args.commit)
    args.output.write_text(text, encoding="utf-8", newline="\n")
    print(f"{args.output}: {len(text.split()):,} words, {len(text.encode()) / 1e3:,.0f} kB")


if __name__ == "__main__":
    main()
