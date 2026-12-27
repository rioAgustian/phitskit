# Workflow

## Branches and PRs

- `main` is always releasable. Work happens on feature branches and is squash-merged via PR.
- `media` (orphan) holds figures, interactive pages and executed notebooks. Never merge it.
- Each PR: code + tests + changelog entry + version bump (if user-visible) + docs page update.

## Testing

1. `python -m pytest -q` with the fake PHITS (fast, runs anywhere).
2. For anything that changes a PHITS input or run: a real PHITS run (PHITS 3.37x on Windows)
   on the maintainer's laptop before merge. MRCP runs take 2 h+ of geometry setup each.
3. `python tools/check.py` decides whether step 2 is needed: it writes 19 standard inputs with the
   last release and with the present code. Equal inputs need no new run. Otherwise
   `python tools/real_phits.py` makes short real runs and records them in `validation/real_phits/`.
   The record counts only for exactly the inputs it was made with. MRCP and voxel inputs are
   compared by their code, because they need ICRP data.

`.github/workflows/tests.yml` runs steps 1 and 3 on every pull request.

## Release

Bump the version on `main`, then create a GitHub release `vX.Y.Z`. `.github/workflows/release.yml`
runs the tests and `tools/check.py`, then builds and publishes to PyPI with trusted publishing
(tag must equal the package version). Nothing is published when a check fails.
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

## Style preferences for docs and UI

Sharp, technical look (blueprint style), no playful styling. Formal, direct English.
