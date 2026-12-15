# Changelog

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
