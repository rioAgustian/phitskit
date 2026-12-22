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
from .naming import label_key, to_label
from .organs import GROUP_COLORS, TISSUE_GROUPS, Organ, tissue_group
from .paths import find_phits_path, mrcp_dir, mrcp_files
from .phantom import MRCPPhantom, PhantomBase, load_mrcp, load_phantom
from .phits_io import (default_threads, read_tdeposit_reg, run_phits, values_from_tally, write_mrcp_input,
                       write_ornl_input, write_voxel_input)
from .plotting import (group_legend, plot_orthogonal, plot_organ_3d, plot_outlines, plot_projection,
                       plot_slice, slice_outlines, use_style)
from .csg import CSGModel, parse_csg_input
from .interactive import bsa_meshes, organ_meshes, plot_3d, plot_bsa_3d
from .beam import (ProtonBeam, WaterPhantom, csda_range_water, energy_for_range,
                   write_bragg_library, write_water_input)
from .bragg import BraggMetrics, bortfeld_bragg, bragg_metrics
from .sobp import BraggLibrary, SOBPPlan, design_sobp, sobp_energies, sobp_metrics
from .simulate import (DEFAULT_RUN_DIR, PHITSRunError, SOBPResult, WaterResult, check_phits,
                       run_bragg_library, simulate_sobp, simulate_water)
from .tally import Map, Table, Tally, dose_averaged_let, read_depth_dose, read_let_spectra, read_tally
from .bnct import (BEAM_LIMITS, ArdanaSardjonoBSA, BSA_MATERIALS, BSA_MODELS, PROTONS_PER_MA, BSAMaterial, BSAModel,
                   BSAResult, KansaiBSA, Segment, Slab, kerma_constant, load_bsa,
                   read_beam_quantities, read_port_spectrum, simulate_bsa, write_bsa_input)
from .beam_setup import BeamSetup, BeamSetupWarning, BSACollisionError, beam_setup, plot_beam_setup, plot_beam_setup_3d
from .bnct_dose import (BNCT_COMPONENTS, BNCTDoseResult, BNCTProtocol, TumorSphere, TumourSphere, aim_beam,
                        beam_angles, beam_direction,
                        bnct_source, organ_centroid, read_bnct_doses, simulate_bnct,
                        simulate_bnct_mrcp, spectrum_source, write_bnct_input,
                        write_bnct_mrcp_input)
from .organ_mesh import OrganMesh, organ_mesh_grid
from .dump import (BSA_DUMPS, DUMP_CALIBRATION, BeamDump, DumpDoseResult, DumpSpectrum, TissueCylinder,
                   boron_kerma_constant, load_bsa_dump, load_dump, plot_dump_spectra,
                   simulate_dump, write_dump_input)
from .tolerance import (TOLERANCE_LIMITS, TOLERANCE_SETS, TOLERANCE_SOURCES, ToleranceLimit,
                        check_tolerance, eqd2, single_fraction_dose, tolerance_table)
from .neutron_beam import NeutronBeam
from .ornl import ORNL_PHANTOMS, ORNLPhantom, bundled_ornl_dir, load_ornl, ornl_file
from .tetmesh import TetMesh, read_ele, read_node
from .voxel import (ICRP110_ORGANS, VoxelPhantom, load_voxel, read_lattice, read_voxel_input,
                    voxel_files)

__version__ = "0.15.1"

__all__ = [
    "KansaiBSA", "ArdanaSardjonoBSA", "BSAModel", "Slab", "Segment", "BSAMaterial", "BSA_MATERIALS", "BSA_MODELS",
    "load_bsa", "write_bsa_input", "simulate_bsa", "BSAResult", "read_port_spectrum",
    "read_beam_quantities", "kerma_constant", "BEAM_LIMITS",
    "PROTONS_PER_MA",
    "BNCT_COMPONENTS", "BNCTProtocol", "BNCTDoseResult", "aim_beam", "bnct_source",
    "spectrum_source", "write_bnct_mrcp_input", "read_bnct_doses", "simulate_bnct_mrcp",
    "TumorSphere", "TumourSphere", "beam_direction", "beam_angles", "BeamSetup", "BeamSetupWarning", "BSACollisionError", "beam_setup",
    "plot_beam_setup", "plot_beam_setup_3d", "organ_centroid", "write_bnct_input", "simulate_bnct",
    "ToleranceLimit", "TOLERANCE_LIMITS", "TOLERANCE_SETS", "TOLERANCE_SOURCES", "tolerance_table",
    "check_tolerance", "eqd2", "single_fraction_dose",
    "BeamDump", "NeutronBeam", "TissueCylinder", "DumpDoseResult", "load_bsa_dump", "simulate_dump",
    "DumpSpectrum", "load_dump", "plot_dump_spectra",
    "write_dump_input", "boron_kerma_constant", "BSA_DUMPS", "DUMP_CALIBRATION",
    "simulate_water", "simulate_sobp", "run_bragg_library", "check_phits", "WaterResult",
    "SOBPResult", "PHITSRunError", "DEFAULT_RUN_DIR",
    "PhantomBase", "MRCPPhantom", "load_mrcp", "VoxelPhantom", "load_voxel", "load_phantom",
    "read_voxel_input", "read_lattice", "voxel_files", "ICRP110_ORGANS",
    "ORNLPhantom", "load_ornl", "ornl_file", "ORNL_PHANTOMS", "write_ornl_input",
    "OrganMesh", "organ_mesh_grid", "CSGModel", "parse_csg_input", "plot_3d", "organ_meshes", "plot_bsa_3d", "bsa_meshes", "bundled_ornl_dir",
    "ProtonBeam", "WaterPhantom", "write_water_input", "write_bragg_library",
    "csda_range_water", "energy_for_range", "BraggMetrics", "bragg_metrics", "bortfeld_bragg",
    "BraggLibrary", "SOBPPlan", "design_sobp", "sobp_energies", "sobp_metrics",
    "Tally", "Table", "Map", "read_tally", "read_depth_dose", "read_let_spectra",
    "dose_averaged_let", "write_voxel_input", "TetMesh", "read_node", "read_ele", "Organ",
    "tissue_group", "TISSUE_GROUPS", "GROUP_COLORS", "find_phits_path", "mrcp_dir",
    "mrcp_files", "plot_slice", "plot_outlines", "slice_outlines", "plot_orthogonal", "plot_projection", "plot_organ_3d",
    "group_legend", "use_style", "write_mrcp_input", "run_phits", "read_tdeposit_reg",
    "default_threads",
    "values_from_tally", "to_label", "label_key",
]
