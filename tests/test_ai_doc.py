"""The one-file Markdown version of the library (tools/ai_doc.py)."""
import importlib.util
import re
from pathlib import Path

import pytest

import phitskit as pk

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "ai_doc.py"


@pytest.fixture(scope="module")
def ai_doc():
    spec = importlib.util.spec_from_file_location("ai_doc", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def text(ai_doc):
    return ai_doc.build("abc1234")


@pytest.fixture(scope="module")
def hidden(ai_doc):
    config = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    return {name for page in ai_doc.excluded_pages(config)
            for _, name in ai_doc.documented(page.read_text(encoding="utf-8"))}


def test_every_public_name_is_listed(text, hidden):
    from phitskit._compat import CAMEL_CASE
    section = text.split("\n# 1. ", 1)[1].split("\n# 2. ", 1)[0]
    index = set(re.findall(r"^- `pk\.(\w+)`", section, re.M))
    assert index == set(pk.__all__) - hidden - set(CAMEL_CASE)


def test_version_commit_and_code_are_current(text):
    assert text.startswith(f"# phitskit {pk.__version__}: ")
    assert "commit abc1234" in text
    assert "def simulate_bnct(" in text and "def _spectrum_legend(" in text


def test_pages_hidden_from_the_docs_are_left_out(text, hidden):
    for name in hidden:
        assert not re.search(rf"^(def|class) {name}\b", text, re.M), name


def test_no_mkdocs_syntax_is_left(text):
    assert not re.search(r"^(:::|!!!|\?\?\?|===) ", text, re.M)
    assert not re.search(r"</?(div|span|svg|iframe)\b", text)


def test_fits_in_one_notebooklm_source(text):
    assert len(text.split()) < 500_000


def test_nested_blocks_and_code_are_kept(ai_doc):
    page = ('# T\n\n!!! note "N"\n    body\n\n=== "Tab"\n\n    ```python\n'
            '    # not a heading\n    if x:\n        y\n    ```\n\nend [a](b.md) [c](https://d.e)\n')
    assert ai_doc.plain_markdown(page, 1) == (
        "## T\n\n**Note: N**\n\nbody\n\n**Tab**\n\n```python\n# not a heading\nif x:\n    y\n```\n\n"
        "end a [c](https://d.e)")
