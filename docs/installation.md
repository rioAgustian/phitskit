# Installation

## Requirements

- Python ≥ 3.9
- numpy, matplotlib, pandas, scipy (installed automatically)
- **PHITS ≥ 3.02** with its `sample/icrp` folder. The phantoms are read from there.

## Install from GitHub

```bash
pip install git+https://github.com/rioAgustian/phitskit
```

With Jupyter support, and with the interactive 3D views (Plotly, scikit-image):

```bash
pip install "phitskit[notebook,interactive] @ git+https://github.com/rioAgustian/phitskit"
```

For development (editable install with tests):

```bash
git clone https://github.com/rioAgustian/phitskit
cd phitskit
pip install -e ".[test]"
pytest
```

The tests use a small synthetic tetrahedral mesh and voxel lattice, so they run without the ICRP data.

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

## ORNL phantom folder

The ORNL stylised phantoms are bundled with phitskit, so nothing is needed. To use your own or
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
