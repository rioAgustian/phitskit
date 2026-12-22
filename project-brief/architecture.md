# Architecture

About 12 000 lines of Python in `src/phitskit/`. Everything public is re-exported from
`phitskit/__init__.py` (`import phitskit as pk`).

## Module map

| Module | Role |
|---|---|
| `paths.py` | Find the PHITS root (`phits_path=` → `PHITSPATH` → common locations); cache dir |
| `phits_io.py` | Write PHITS inputs for phantoms, `run_phits` (subprocess, progress bar, kill tree on interrupt), `default_threads` |
| `tally.py` | Generic ANGEL/tally reader (`read_tally` → `tally_result`, `tally_table`, `tally_map`) |
| `naming.py`, `organs.py` | Organ labels (lowercase rule), tissue groups and colors |
| `phantom.py`, `tetmesh.py` | ICRP 145 MRCP tetrahedral phantoms (read from the PHITS install) |
| `voxel.py` | ICRP 110 voxel phantoms |
| `ornl.py`, `csg.py`, `data/ornl/` | ORNL stylized phantoms: bundled PHITS inputs, a CSG evaluator for plotting |
| `plotting.py`, `render.py`, `interactive.py` | matplotlib slices/projections/outlines; plotly 3D (organs, BSAs) |
| `beam.py`, `bragg.py`, `sobp.py`, `simulate.py` | Proton beams in water, Bragg metrics, SOBP; `simulate_water`, `simulate_sobp`, run cache |
| `bnct.py` | BSA models (`kansai_bsa`, `ardana_sardjono_bsa`, `load_bsa`), `simulate_bsa`, IAEA beam criteria, weight windows |
| `dump.py` | `beam_dump`: particles leaving the BSA face (PHITS dump files), spectra, calibration, `load_dump` (downloads release asset `dump-data-v1`) |
| `neutron_beam.py` | `neutron_beam`: idealized disc beams for benchmarks |
| `beam_setup.py` | Beam angle/tilt geometry, preview plots, BSA–body collision check |
| `bnct_dose.py` | `simulate_bnct`: dose components in phantoms, tumor spheres, protocols (CBE/RBE, boron), `bnct_dose_result` |
| `boron.py` | `boron_method="explicit"`: real 10B concentrations in the materials, GTV as a region, per-ppm normalization |
| `organ_mesh.py` | Fine dose mesh around the tumor for organ DVH and peak doses |
| `tolerance.py` | Organ tolerance tables, EQD2, single-fraction conversions |
| `bnct_report.py` | `res.report()`: text summary of a BNCT run |
| `_compat.py` | British-spelling aliases |

## Data flow of a BNCT run

```
load_bsa("kansai") ──simulate_bsa──▶ bsa_result (port spectrum, IAEA criteria)
        │
load_dump("kansai") ─▶ beam_dump (calibrated weights) ─┐
neutron_beam(...) ─────────────────────────────────────┤
                                                      ▼
load_mrcp("AM") / load_voxel / load_ornl ──▶ simulate_bnct(beam, phantom, tumor=tumor_sphere(...),
                                                    angle=, tilt=, protocol=bnct_protocol(...))
        │  1. beam_setup: aim beam, refuse BSA/body collision
        │  2. write PHITS input ([T-Deposit] per component: boron/1 ppm, nitrogen, hydrogen, other, photon)
        │  3. run PHITS (threads, idmpomp=1 for dumps), cache in phitskit_runs/<name>_<hash>/
        ▼
bnct_dose_result: organ table, tumor target table, DVH, dose maps (jet palette, organ outlines),
                organ DVH/peak, tolerance check, prescription time, report()
```

Dose weighting is done after the run, so protocols (boron concentration, CBE/RBE) can be
changed without re-running PHITS when `boron_method="scaled"`. By default (`"explicit"`) the
concentrations are in the materials and only CBE/RBE can be changed.

## Run cache

Each `simulate_*` hashes its inputs; a folder with `phitskit_run.json` is loaded instead of
re-run. Dump files are written once into `<runs>/_dumps/`.
