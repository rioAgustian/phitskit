"""phitskit - a Python toolkit coupled with PHITS.

First module: load and visualize the two ICRP adult reference phantoms that ship
with PHITS, using matplotlib:

* ICRP Publication 145 mesh-type phantoms (MRCP-AM / MRCP-AF, tetrahedral)
* ICRP Publication 110 voxel phantoms (AM / AF)
* ORNL stylized (mathematical) phantoms, newborn to adult (PHITS inputs bundled)

Proton therapy (phase 1-2): pencil beams in a water cube or cylinder, PHITS tally
readers, Bragg-peak metrics, an analytical Bragg curve, and spread-out Bragg peaks.

BNCT: beam shaping assemblies of accelerator neutron sources, starting with the Kansai BNCT
Medical Center (NeuCure / C-BENS type, 30 MeV protons on Be):

>>> bsa = pk.load_bsa("kansai")
>>> res = pk.simulate_bsa(bsa)          # port neutron spectrum from PHITS

>>> import phitskit as pk
>>> am = pk.load_mrcp("AM")            # reads <PHITSPATH>/sample/icrp/mrcp/phantoms
>>> am.plot_orthogonal((0, 0, 30))
>>> am.plot_projection("front", exclude_groups=["skin", "muscle", "adipose/RST"])
>>> vam = pk.load_voxel("AM")           # <PHITSPATH>/sample/icrp/voxel
>>> vam.plot_orthogonal((0, 0, 30))    # same plotting API
"""
from ._compat import CAMEL_CASE as _CAMEL_CASE
from .naming import display_label, label_key, to_label
from .organs import GROUP_COLORS, TISSUE_GROUPS, organ, tissue_group
from .paths import find_phits_path, mrcp_dir, mrcp_files
from .phantom import mrcp_phantom, phantom_base, load_mrcp, load_phantom
from .phits_io import (default_threads, read_tdeposit_reg, run_phits, values_from_tally, write_mrcp_input,
                       write_ornl_input, write_voxel_input)
from .plotting import (group_legend, plot_orthogonal, plot_organ_3d, plot_outlines, plot_projection,
                       plot_slice, slice_outlines, use_style)
from .csg import csg_model, parse_csg_input
from .interactive import bsa_meshes, organ_meshes, plot_3d, plot_bsa_3d
from .beam import (proton_beam, water_phantom, csda_range_water, energy_for_range,
                   write_bragg_library, write_water_input)
from .bragg import bragg_metrics_result, bortfeld_bragg, bragg_metrics
from .sobp import bragg_library, sobp_plan, design_sobp, sobp_energies, sobp_metrics
from .simulate import (DEFAULT_RUN_DIR, phits_run_error, sobp_result, water_result, check_phits,
                       run_bragg_library, simulate_sobp, simulate_water)
from .tally import tally_map, tally_table, tally_result, dose_averaged_let, read_depth_dose, read_let_spectra, read_tally
from .bnct import (BEAM_LIMITS, ardana_sardjono_bsa, r_0223_bsa, BSA_MATERIALS, BSA_MODELS, PROTONS_PER_MA, bsa_material, bsa_model,
                   bsa_result, kansai_bsa, bsa_segment, bsa_slab, kerma_constant, load_bsa,
                   read_beam_quantities, read_port_spectrum, simulate_bsa, write_bsa_input)
from .beam_setup import beam_setup_result, beam_setup_warning, bsa_collision_error, beam_setup, plot_beam_setup, plot_beam_setup_3d
from .bnct_dose import (BNCT_COMPONENTS, bnct_dose_result, bnct_protocol, tumor_sphere, TumourSphere, aim_beam,
                        beam_angles, beam_direction,
                        bnct_source, organ_centroid, read_bnct_doses, simulate_bnct,
                        simulate_bnct_mrcp, spectrum_source, write_bnct_input,
                        write_bnct_mrcp_input)
from .organ_mesh import organ_dose_mesh, organ_mesh_grid
from .dump import (BSA_DUMPS, DUMP_CALIBRATION, beam_dump, dump_dose_result, dump_spectrum, tissue_cylinder,
                   boron_kerma_constant, load_bsa_dump, load_dump, plot_dump_spectra,
                   simulate_dump, write_dump_input)
from .tolerance import (TOLERANCE_LIMITS, TOLERANCE_SETS, TOLERANCE_SOURCES, tolerance_limit,
                        check_tolerance, eqd2, single_fraction_dose, tolerance_table)
from .neutron_beam import neutron_beam
from .ornl import ORNL_PHANTOMS, ornl_phantom, bundled_ornl_dir, load_ornl, ornl_file
from .tetmesh import tet_mesh, read_ele, read_node
from .voxel import (ICRP110_ORGANS, voxel_phantom, load_voxel, read_lattice, read_voxel_input,
                    voxel_files)

__version__ = "0.18.1"

__all__ = [
    "kansai_bsa", "r_0223_bsa", "bsa_model", "bsa_slab", "bsa_segment", "bsa_material", "BSA_MATERIALS", "BSA_MODELS",
    "load_bsa", "write_bsa_input", "simulate_bsa", "bsa_result", "read_port_spectrum",
    "read_beam_quantities", "kerma_constant", "BEAM_LIMITS",
    "PROTONS_PER_MA",
    "BNCT_COMPONENTS", "bnct_protocol", "bnct_dose_result", "aim_beam", "bnct_source",
    "spectrum_source", "write_bnct_mrcp_input", "read_bnct_doses", "simulate_bnct_mrcp",
    "tumor_sphere", "TumourSphere", "beam_direction", "beam_angles", "beam_setup_result", "beam_setup_warning", "bsa_collision_error", "beam_setup",
    "plot_beam_setup", "plot_beam_setup_3d", "organ_centroid", "write_bnct_input", "simulate_bnct",
    "tolerance_limit", "TOLERANCE_LIMITS", "TOLERANCE_SETS", "TOLERANCE_SOURCES", "tolerance_table",
    "check_tolerance", "eqd2", "single_fraction_dose",
    "beam_dump", "neutron_beam", "tissue_cylinder", "dump_dose_result", "load_bsa_dump", "simulate_dump",
    "dump_spectrum", "load_dump", "plot_dump_spectra",
    "write_dump_input", "boron_kerma_constant", "BSA_DUMPS", "DUMP_CALIBRATION",
    "simulate_water", "simulate_sobp", "run_bragg_library", "check_phits", "water_result",
    "sobp_result", "phits_run_error", "DEFAULT_RUN_DIR",
    "phantom_base", "mrcp_phantom", "load_mrcp", "voxel_phantom", "load_voxel", "load_phantom",
    "read_voxel_input", "read_lattice", "voxel_files", "ICRP110_ORGANS",
    "ornl_phantom", "load_ornl", "ornl_file", "ORNL_PHANTOMS", "write_ornl_input",
    "organ_dose_mesh", "organ_mesh_grid", "csg_model", "parse_csg_input", "plot_3d", "organ_meshes", "plot_bsa_3d", "bsa_meshes", "bundled_ornl_dir",
    "proton_beam", "water_phantom", "write_water_input", "write_bragg_library",
    "csda_range_water", "energy_for_range", "bragg_metrics_result", "bragg_metrics", "bortfeld_bragg",
    "bragg_library", "sobp_plan", "design_sobp", "sobp_energies", "sobp_metrics",
    "tally_result", "tally_table", "tally_map", "read_tally", "read_depth_dose", "read_let_spectra",
    "dose_averaged_let", "write_voxel_input", "tet_mesh", "read_node", "read_ele", "organ",
    "tissue_group", "TISSUE_GROUPS", "GROUP_COLORS", "find_phits_path", "mrcp_dir",
    "mrcp_files", "plot_slice", "plot_outlines", "slice_outlines", "plot_orthogonal", "plot_projection", "plot_organ_3d",
    "group_legend", "use_style", "write_mrcp_input", "run_phits", "read_tdeposit_reg",
    "default_threads",
    "values_from_tally", "to_label", "label_key", "display_label",
]

# CamelCase class names of phitskit < 0.16 (pk.TumorSphere is pk.tumor_sphere)
globals().update({_old: globals()[_new] for _old, _new in _CAMEL_CASE.items()})
__all__ += list(_CAMEL_CASE)
