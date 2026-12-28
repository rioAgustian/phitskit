# Workflow

## Branches and PRs

- `main` is always releasable. Work happens on feature branches and is squash-merged via PR.
- `media` (orphan) holds figures, interactive pages and executed notebooks. Never merge it.
- Each PR: code + tests + changelog entry + version bump (if user-visible) + docs page update.

## Testing

1. `python -m pytest -q` with the fake PHITS (fast, runs anywhere).
2. For anything that changes a PHITS input or run: a real PHITS run (PHITS 3.37x on Windows)
   on the maintainer's laptop before merge. MRCP runs take 2 h+ of geometry setup each.

## Release

Bump the version on `main`, then create a GitHub release `vX.Y.Z`. `.github/workflows/release.yml`
builds and publishes to PyPI with trusted publishing (tag must equal the package version).
The workflow runs only for a pushed `v*` tag or a manual start. Keep it that way, keep its actions
pinned to full commit hashes, and give each job only the permission it needs
(`tests/test_repo_safety.py` checks this). To update an action, look up the commit of its new
release tag in the action's own repository.
The build tools are locked by hash in `.github/release-requirements.txt`; update them there.
Beam dump data is a separate release asset (`dump-data-v1`), downloaded by `load_dump`.

## Docs

MkDocs Material + mkdocstrings, site at https://rioagustian.github.io/phitskit/. Structure:
User guide → Phantoms / Radiation therapy (BNCT); API grouped the same way. New pages
must go into this tree and `mkdocs.yml` nav (and the always-expanded home sidebar in
`overrides/home.html`). Dose maps use the **jet** palette with organ outlines. Old URLs are kept
with `mkdocs-redirects`. Deploy: `mkdocs gh-deploy` from `main`.

**Proton therapy is hidden from the docs for now** (maintainer, 2026-12-24: the focus is BNCT).
The code, its tests, notebook 04 and the pages (`docs/guide/therapy/proton/`, `docs/api/proton.md`)
stay in the repository; `exclude_docs` in `mkdocs.yml` keeps the pages out of the site. Do not add
proton therapy to the docs or the README until the maintainer asks. To show it again, revert the
commit "docs: hide proton therapy"; it also holds the nav entries, the redirects and the texts
removed from the home page, the overviews and the README.

## The one-file version for AI assistants

`tools/ai_doc.py` writes the docs, the notebooks and the source code into one Markdown file,
`phitskit.md`. It follows the nav of `mkdocs.yml`, so pages hidden from the docs (and the code only
they document) are left out. `.github/workflows/ai-doc.yml` rebuilds it on every push to `main` and
publishes it on the branch `ai-docs`, which holds only that file and is overwritten each time. Never
edit the file or merge that branch. `tools/notebooklm_sync.gs` is a Google Apps Script that copies
the file to Google Drive every hour, because NotebookLM syncs Drive files but not web addresses.

`docs/guide/recipes.md` (recipes and troubleshooting) is part of that file. `tests/test_recipes.py`
runs its examples, checks that the errors it quotes are still in the source, and asks for an example of
every new public function: when a change breaks it, update the page. The function guide and the error
list of `phitskit.md` are read from the code and need no editing. `tools/ai_instructions.md` holds the
rules for the assistant in that file; `tools/notebooklm_chat.md` is the fixed text of NotebookLM's
custom chat settings, which only points to them. Do not copy text of the PHITS manual into the docs.

## Style preferences for docs and UI

Sharp, technical look (blueprint style), no playful styling. Formal, direct English.
