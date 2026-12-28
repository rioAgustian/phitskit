"""Write the whole library into one Markdown file that an AI assistant can read.

    python tools/ai_doc.py phitskit.md

The file is generated, never edited by hand: the guide and API pages follow the ``nav`` of
``mkdocs.yml``, each ``::: phitskit...`` line of an API page is replaced by the source code of that
object, and the code that no API page shows follows at the end, so every line appears once. Pages in
``exclude_docs`` are left out, and so are the objects that only those pages document. The function
guide (signatures, defaults, examples) and the list of errors with the conditions that raise them are
read from the code too, so a new function or error appears without editing anything. Only the
rules for the assistant (``tools/ai_instructions.md``) are written by hand. Only the standard library is used. ``.github/workflows/ai-doc.yml`` runs this on every push to ``main``.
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


def signature(node) -> str:
    """The call of a function, or of a class: its ``__init__`` or its dataclass fields."""
    args, skip = None, 0
    if isinstance(node, ast.FunctionDef):
        args = node.args
    else:
        for item in node.body:
            if isinstance(item, ast.FunctionDef) and item.name == "__init__":
                args, skip = item.args, 1
    if args is None:
        fields = [item for item in node.body if isinstance(item, ast.AnnAssign)
                  and not item.target.id.startswith("_") and "ClassVar" not in ast.unparse(item)]
        parts = [f.target.id + _default(f.value) for f in fields]
    else:
        names = args.posonlyargs + args.args
        defaults = [None] * (len(names) - len(args.defaults)) + args.defaults
        parts = [a.arg + _default(d) for a, d in zip(names, defaults)][skip:]
        parts += [f"*{args.vararg.arg}"] if args.vararg else ["*"] if args.kwonlyargs else []
        parts += [a.arg + _default(d) for a, d in zip(args.kwonlyargs, args.kw_defaults)]
        parts += [f"**{args.kwarg.arg}"] if args.kwarg else []
    return f"pk.{node.name}({', '.join(p for p in parts if not p.startswith('_'))})"


def _default(value) -> str:
    """``=default`` of an argument; a dataclass ``field(...)`` gives what its factory makes."""
    if value is None:
        return ""
    if isinstance(value, ast.Call) and ast.unparse(value.func).endswith("field"):
        for key in value.keywords:
            if key.arg == "default":
                return f"={ast.unparse(key.value)}"
            if key.arg == "default_factory":
                made = key.value.body if isinstance(key.value, ast.Lambda) else None
                return f"={ast.unparse(made)}" if made else "=..."
        return ""
    return f"={ast.unparse(value)}"


def _message(node, module: module_source) -> str:
    """The text of an error message, with ``{...}`` for the parts filled in when it is raised."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(p.value if isinstance(p, ast.Constant) else "{" + ast.unparse(p.value) + "}"
                       for p in node.values)
    if isinstance(node, ast.BinOp):
        return _message(node.left, module) + _message(node.right, module)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):  # a helper writes the text
        for top in module.tree.body:
            if isinstance(top, ast.FunctionDef) and top.name == node.func.id:
                inner = {id(n) for v in ast.walk(top) if isinstance(v, ast.FormattedValue)
                         for n in ast.walk(v)}  # f-strings and formats inside another one
                return " ".join(_message(n, module) for n in ast.walk(top)
                                if isinstance(n, ast.JoinedStr) and id(n) not in inner)
    return ""


def errors(module: module_source, skip: set[str]) -> list[str]:
    """One line for each error and warning of a module: its text, where and when it is raised."""
    found = []

    def visit(node, where, when):
        for name, value in ast.iter_fields(node):
            for child in value if isinstance(value, list) else [value]:
                if not isinstance(child, ast.AST):
                    continue
                inner_where, inner_when = where, when
                if isinstance(child, (ast.FunctionDef, ast.ClassDef)):
                    inner_where, inner_when = where + [child.name], ""
                elif isinstance(node, ast.If) and name in ("body", "orelse"):
                    test = " ".join(ast.unparse(node.test).split())
                    inner_when = test if name == "body" else f"not ({test})"
                elif isinstance(child, ast.ExceptHandler):
                    inner_when = f"{ast.unparse(child.type) if child.type else 'an error'} is raised"
                if isinstance(child, ast.Raise) and isinstance(child.exc, ast.Call):
                    add(ast.unparse(child.exc.func), child.exc, inner_where, inner_when)
                elif (isinstance(child, ast.Call) and ast.unparse(child.func) == "warnings.warn"):
                    add("warning", child, inner_where, inner_when)
                visit(child, inner_where, inner_when)

    def add(kind, call, where, when):
        kind = "error" if kind == "fail" else kind  # a local function that raises phits_run_error
        text = " ".join(_message(call.args[0], module).split()) if call.args else ""
        if text.strip() and where and not skip & set(where):
            line = f'- {kind}: "{text}" Raised by {".".join(where)} ({module.name}.py)'
            found.append(line + (f", when: {when}" if when else ""))

    visit(module.tree, [], "")
    return found


def examples(pages: dict[str, str], notebooks: dict[str, str]) -> list[str]:
    """The code examples of the docs and notebooks; the tested recipes come first."""
    texts = [pages.get("guide/recipes.md", "")]
    texts += [t for n, t in pages.items() if n != "guide/recipes.md" and n != CHANGELOG]
    texts += notebooks.values()
    return [code.rstrip() for text in texts
            for code in re.findall(r"^```python\n(.*?)^```", plain_markdown(text, 0) + "\n", re.S | re.M)]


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


def load_modules() -> dict[str, module_source]:
    """The modules of the library by name."""
    return {p.stem: module_source(p) for p in sorted((ROOT / "src/phitskit").glob("*.py"))}


def build(commit: str = "") -> str:
    """The whole file as text."""
    return "\n\n".join(parts(commit)) + "\n"


def parts(commit: str = "", modules: dict[str, module_source] | None = None) -> list[str]:
    """The blocks of the file. ``modules`` replaces the modules of the library, for tests."""
    docs = ROOT / "docs"
    config = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    pages = {name: (docs / name).read_text(encoding="utf-8") for name in nav_pages(config)}
    modules = dict(modules or load_modules())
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
           "Contents: 1. Instructions for AI assistants. 2. Function guide. 3. Errors and warnings. "
           "4. User guide, with recipes and troubleshooting. 5. API reference (with source code). "
           "6. Example notebooks. 7. Internal source code. 8. Changelog.",
           "# 1. Instructions for AI assistants",
           (ROOT / "tools" / "ai_instructions.md").read_text(encoding="utf-8").strip()
           .replace("{version}", version)]

    uses_hidden = re.compile(r"\bpk\.(?:%s)\b" % "|".join(sorted(hidden_names) or ["(?!)"]))
    notebooks = {p.stem: notebook_text(p, 2) for p in sorted((ROOT / "notebooks").glob("*.ipynb"))}
    notebooks = {n: text for n, text in notebooks.items() if not uses_hidden.search(text)}

    out += ["# 2. Function guide",
            "Every public name, imported with `import phitskit as pk`: the call with its present "
            "defaults, what it does, and an example where the docs have one. An example can use "
            "variables made earlier on its page. Part 5 explains the arguments."]
    homes = {}
    for module, src in modules.items():
        for name in src.spans:
            homes.setdefault(name, module)
    codes = examples(pages, notebooks)
    public = ast.literal_eval(package.code("__all__").split("=", 1)[1].strip())
    for name in sorted(public, key=str.lower):
        module = homes.get(name)
        if name in hidden_names or not module or module in gone:
            continue
        src = modules[module]
        node = next((n for n in src.tree.body if name in src._names(n)), None)
        lines = [f"## pk.{name}", "", src.summary(name)]
        if name.endswith(("_error", "_warning")):
            pass  # part 3 says when it is raised
        elif isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            lines += ["", fenced(signature(node))]
        elif isinstance(getattr(node, "value", None), ast.Dict):
            keys = [ast.unparse(k) for k in node.value.keys if k]
            lines += ["", f"Keys: {', '.join(keys)}"]
        elif isinstance(node, (ast.Assign, ast.AnnAssign)) and len(ast.unparse(node)) < 200:
            lines += ["", fenced(ast.unparse(node))]
        if isinstance(node, ast.ClassDef):
            methods = [m.name for m in node.body
                       if isinstance(m, ast.FunctionDef) and not m.name.startswith("_")]
            lines += ["", f"Methods and properties: {', '.join(methods)}"] if methods else []
        example = next((c for c in codes if re.search(rf"\bpk\.{name}\(", c)), "")
        lines += ["", "Example:", "", fenced(example)] if example else []
        lines += ["", f"(Defined in {module}.py)"]
        out.append(re.sub(r"\n{3,}", "\n\n", "\n".join(lines)))

    out += ["# 3. Errors and warnings",
            "Every error and warning of the library, read from the code. `{...}` stands for a value "
            "that is filled in, and the condition after \"when\" is the Python test that leads to it."]
    for module, src in modules.items():
        found = errors(src, left_out[module]) if module not in gone else []
        if found:
            out += [f"## Errors of {module}.py", "\n".join(found)]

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

    out.append("# 4. User guide")
    add_pages(n for n in pages if not n.startswith("api/") and n != CHANGELOG)
    out.append("# 5. API reference")
    add_pages(n for n in pages if n.startswith("api/"))

    out.append("# 6. Example notebooks")
    for name, text in notebooks.items():
        out += [f"## Notebook {name}", text]

    out += ["# 7. Internal source code",
            "The rest of each module: helpers and constants that the API reference does not show."]
    for module, src in modules.items():
        if module not in gone:
            out += [f"## src/phitskit/{module}.py",
                    fenced(src.rest(part(shown, module), left_out[module]))]

    out += ["# 8. Changelog",
            "History of the library. An older entry may describe behavior that has changed since."]
    if CHANGELOG in pages:
        out.append(plain_markdown(pages[CHANGELOG], 1))
    return out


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
