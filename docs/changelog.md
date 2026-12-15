# Changelog

## 0.3.0 — 2026-12-15

**ORNL stylised (mathematical) phantoms**

- `phitskit.csg`: numpy evaluator for PHITS/MCNP combinatorial geometry: `p, px/py/pz,
  s/so/sx/sy/sz, sq, gq, cx/cy/cz, c/x c/y c/z, kx/ky/kz, tx/ty/tz` surfaces, `[Transform]`
  (*M* = ±1), cells with `:`, parentheses, `#n` and `#(...)`. Agrees with PHITS `[T-Gshow]` on
  99.0–99.9 % of pixels for all seven ORNL phantoms.
- `ORNLPhantom`, `load_ornl`: the ORNL family (newborn … adult male) from PHITS inputs;
  cached 0.2 cm voxelisation; planar cuts evaluated directly from the surfaces; exact
  first-surface refinement of projections; ORNL tissue grouping (new group *Soft tissue*).
- Geometry audit: overlapping cells and gaps (`check`), geometry volume vs. `[Volume]`
  (`volume_check`), and `left_right_check` (also available for voxel phantoms).
- `write_ornl_input`: gshow / 3dshow / dose inputs reusing the phantom input via `infl:`.
- `load_phantom("ornl", name)`.
- Notebook `03_ORNL_stylised_phantoms`.

## 0.2.0 — 2026-12-15

**ICRP 110 voxel phantoms**

- `VoxelPhantom`, `load_voxel`: read PHITS voxel inputs (`male.inp`, `female.inp`: `lat=1`
  cell, `fill=` range, unit-voxel and box surfaces) and lattice files; cached as compressed
  binary.
- `ICRP110_ORGANS`: ICRP 110 organ-ID names. Voxel-counted volumes match PHITS `[Volume]`
  (relative difference < 10⁻¹⁰); masses are 73.15 kg (AM) and 60.03 kg (AF).
- `PhantomBase`: one API (`organ_table`, `find`, `plot_*`) for MRCP and voxel phantoms;
  `load_phantom(kind, sex)` chooses the type.
- Voxel renderers: first-hit projection with smoothed-depth shading; exposed-face organ
  surfaces.
- `write_voxel_input`: gshow / 3dshow / dose inputs that pull materials, organ cells and
  `[Volume]` from the PHITS sample with `infl:{file}[n1-n2]`; `ivoxel` workflow.
- Notebook `02_ICRP110_voxel_vs_MRCP`.

## 0.1.0 — 2026-12-15

**First release: ICRP 145 MRCP**

- Readers for TetGen `.node`/`.ele`, MRCP `.cell`/`.material`; binary mesh cache.
- Organ table with anatomical tissue groups; volumes checked against `VOL=`.
- Exact planar cuts, orthogonal views, z-buffer shaded projections, 3D organ surfaces.
- `write_mrcp_input`, `run_phits`, `read_tdeposit_reg`, `values_from_tally`.
- Notebook `01_MRCP_phantom_visualisation`.
