# API reference

Everything listed here can be imported from the top-level package (`import phitskit as pk`).
The pages below are generated from the docstrings in the source code.

| Module | Contents |
|---|---|
| [Phantoms](phantoms.md) | `load_mrcp`, `load_voxel`, `load_phantom`, `MRCPPhantom`, `VoxelPhantom`, `PhantomBase`, voxel readers |
| [ORNL phantoms and CSG](ornl.md) | `load_ornl`, `ORNLPhantom`, `ORNL_PHANTOMS`, `bundled_ornl_dir`, `parse_csg_input`, `CSGModel`, `Surface` |
| [Plotting](plotting.md) | `plot_slice`, `plot_orthogonal`, `plot_projection`, `plot_organ_3d`, `plot_3d` (interactive), `use_style`, `group_legend` |
| [Proton beams and SOBP](proton.md) | `ProtonBeam`, `WaterPhantom`, `write_water_input`, `write_bragg_library`, `csda_range_water`, `bragg_metrics`, `bortfeld_bragg`, `BraggLibrary`, `design_sobp`, `read_tally`, `read_depth_dose`, `dose_averaged_let` |
| [PHITS coupling](phits.md) | `write_mrcp_input`, `write_voxel_input`, `write_ornl_input`, `run_phits`, `read_tdeposit_reg`, `values_from_tally` |
| [Organs](organs.md) | `Organ`, `tissue_group`, `TISSUE_GROUPS`, `GROUP_COLORS`, `.cell`/`.material` readers |
| [Tetrahedral mesh](tetmesh.md) | `TetMesh`, `read_node`, `read_ele`, renderers |
| [Paths](paths.md) | `find_phits_path`, `mrcp_dir`, `mrcp_files`, `cache_dir` |
