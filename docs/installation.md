# Installation

## Requirements

- Python ≥ 3.9
- numpy, matplotlib, pandas, scipy (installed automatically)
- **PHITS ≥ 3.02** with its `sample/icrp` folder. The phantoms are read from there.

## Install from PyPI

```bash
pip install "phitskit[interactive]"
```

This downloads a prebuilt wheel (about 160 kB) with no build step. Drop `[interactive]` if you
do not need the Plotly 3D views. Inside a Jupyter notebook, use `%pip install ...` so the
package goes into the kernel's environment. To upgrade later: `pip install -U phitskit`.

## Latest development version

To get changes on `main` that are not released yet, install the small source archive
(a few hundred kB, no `git` needed):

```bash
pip install "phitskit[interactive] @ https://github.com/rioAgustian/phitskit/archive/refs/heads/main.zip"
```

You can also install straight from GitHub:

```bash
pip install -U git+https://github.com/rioAgustian/phitskit
```

`main` holds only code and text (about 1 MB), so this downloads no images. The figures, the
interactive 3D pages and the executed notebooks live on the separate `media` branch.

### Optional extras

| Extra | Adds | When you need it |
|---|---|---|
| `interactive` | plotly, scikit-image | rotatable 3D phantoms and BSA views |
| `notebook` | jupyter, ipykernel | only if Jupyter is **not** installed yet; it is a large download |
| `test` | pytest | running the test suite |
| `docs` | mkdocs-material, mkdocstrings | building this documentation |

If you use Anaconda, install the heavy scientific packages with conda first, so pip only
fetches phitskit itself:

```bash
conda install numpy scipy pandas matplotlib plotly scikit-image
pip install --no-deps phitskit
```

## For development

Editable install with tests:

```bash
git clone https://github.com/rioAgustian/phitskit
cd phitskit
pip install -e ".[test]"
pytest
```

The tests use a small synthetic tetrahedral mesh and voxel lattice, so they run without the ICRP data.

### Figures and notebooks (`media` branch)

Docs images (`docs/images/`), interactive pages (`docs/assets/interactive/`) and the executed
notebooks are kept on the `media` branch, so that installing from GitHub stays small.

- `mkdocs build`, `mkdocs serve` and `mkdocs gh-deploy` fetch the media automatically (a hook in
  `mkdocs.yml`). To fetch them by hand: `python tools/media.py fetch`.
- After adding or changing a figure in `docs/images/`, or running a notebook, publish it with
  `python tools/media.py publish`. This pushes the media to the `media` branch and clears the
  notebook outputs on `main`; then commit the cleared notebooks as usual.
- A test fails if images or notebook outputs are committed to `main`.

## Tell phitskit where PHITS is

phitskit looks for the PHITS root folder in this order:

1. the `phits_path=` argument, e.g. `pk.load_mrcp("AM", phits_path="C:/phits")`
2. the `PHITSPATH` environment variable
3. common locations: `C:/phits`, `D:/phits`, `~/phits`, `/opt/phits`, `/usr/local/phits`

The PHITS installer usually sets `PHITSPATH` already. To set it for one Python session:

```python
import os
os.environ["PHITSPATH"] = "C:/phits"
```

Check what phitskit finds:

```python
import phitskit as pk
pk.find_phits_path()      # WindowsPath('C:/phits')
pk.mrcp_files("AM")       # paths of MRCP-AM.node/.ele/.cell/.material
pk.voxel_files("AM")      # paths of male.inp and male-lattice.inp
```

You can also point at a phantom folder directly with `phantom_dir=` (MRCP) or `voxel_dir=`
(voxel). This is useful if you keep a copy of the phantoms elsewhere.

### Progress of a PHITS run

Every function that runs PHITS (`pk.run_phits`, `pk.simulate_*`) shows a progress bar while
PHITS works: histories done out of `maxcas` x `maxbch`, the batch, the elapsed time and the time
left.

```text
PHITS run.inp: [#############-----------------]  43.3% 433,000/1,000,000 histories (batch 14 of 30 running, 2m10s, ETA 2m50s)
```

PHITS reports progress only at the end of each batch. During a batch the bar moves on at the mean
speed of the batches before it, never past the end of the running batch. Until the first batch ends
it stays at 0 % while the clock runs. `pk.run_phits` on your own input needs several batches
(`maxbch`): a run of one batch jumps from 0 % to 100 %. With `tqdm` installed (`pip install tqdm`) the bar is a
tqdm bar, which looks better in Jupyter. To print the full PHITS console output as well, use
`pk.run_phits(inp, quiet=False)`. To turn the bar off, pass `progress=False` to `pk.run_phits`,
or set the environment variable `PHITSKIT_PROGRESS=0` for every run (useful for logs and batch
jobs).

On Windows, a script that prints a summary into a file (`python run.py > log.txt`, or a Task
Scheduler job) needs `PYTHONIOENCODING=utf-8` for symbols such as φ; without it, `print` stops with
a `UnicodeEncodeError`. Jupyter is not affected.

### Stopping a PHITS run

Use **Interrupt kernel** in Jupyter (the ■ button, or `I`, `I` in command mode), or Ctrl+C in
a terminal. phitskit stops PHITS together with every process it started (the wrapper script,
the PHITS executable, MPI or OpenMP workers), so nothing keeps running in the background, and
the cell ends with `KeyboardInterrupt`. The kernel and its variables stay as they were. Tally
files keep the results PHITS wrote at the last completed batch.

## ORNL phantom folder

The ORNL stylized phantoms are bundled with phitskit, so nothing is needed. To use your own or
corrected inputs, keep them in one folder with a sub-folder per phantom
(`NEWB/NEWB_phits.inp`, …, `AMALE/AMALE_phits.inp`), then either pass `ornl_dir=` or set the
environment variable once:

```python
os.environ["ORNL_PHANTOMS"] = "D:/ORNL_phantoms"
pk.ornl_file("AMALE")     # path of AMALE/AMALE_phits.inp
```

## Cache folder

The first load parses the large text files (about 460 MB for MRCP-AM) and saves a binary copy.
Later loads take about a second.

| Platform | Default cache folder |
|---|---|
| Windows | `%LOCALAPPDATA%\phitskit` |
| Linux / macOS | `$XDG_CACHE_HOME/phitskit` or `~/.cache/phitskit` |

Set `PHITSKIT_CACHE` to use another folder, pass `cache="D:/somewhere"` to a loader, or
`cache=False` to disable caching. The cache key includes each source file's path, size and
modification time (for ORNL inputs, the file content and the voxel size), so an updated phantom
file is re-read automatically. The cache holds phantom
data: keep it on your own computer and do not share it.
