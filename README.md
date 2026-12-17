# phitskit media

Images, interactive 3D pages and executed notebooks (with outputs) for the
[phitskit](https://github.com/rioAgustian/phitskit) docs and README.

They live on this branch, not on `main`, so that
`pip install git+https://github.com/rioAgustian/phitskit` downloads only the library.
The docs build fetches them automatically; to update them run
`python tools/media.py publish` on `main` (see `tools/media.py`).
