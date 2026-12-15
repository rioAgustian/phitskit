"""phitskit - a Python toolkit coupled with PHITS.

First module: load and visualise the two ICRP adult reference phantoms that ship
with PHITS, using matplotlib:

* ICRP Publication 145 mesh-type phantoms (MRCP-AM / MRCP-AF, tetrahedral)
* ICRP Publication 110 voxel phantoms (AM / AF)
* ORNL stylised (mathematical) phantoms, newborn to adult, from your PHITS inputs

>>> import phitskit as pk
>>> am = pk.load_mrcp("AM")            # reads <PHITSPATH>/sample/icrp/mrcp/phantoms
>>> am.plot_orthogonal((0, 0, 30))
>>> am.plot_projection("front", exclude_groups=["Skin", "Muscle", "Adipose / RST"])
>>> vam = pk.load_voxel("AM")           # <PHITSPATH>/sample/icrp/voxel
>>> vam.plot_orthogonal((0, 0, 30))    # same plotting API
"""
from .organs import GROUP_COLORS, TISSUE_GROUPS, Organ, tissue_group
from .paths import find_phits_path, mrcp_dir, mrcp_files
from .phantom import MRCPPhantom, PhantomBase, load_mrcp, load_phantom
from .phits_io import (read_tdeposit_reg, run_phits, values_from_tally, write_mrcp_input,
                       write_ornl_input, write_voxel_input)
from .plotting import (group_legend, plot_orthogonal, plot_organ_3d, plot_projection,
                       plot_slice, use_style)
from .csg import CSGModel, parse_csg_input
from .ornl import ORNL_PHANTOMS, ORNLPhantom, load_ornl, ornl_file
from .tetmesh import TetMesh, read_ele, read_node
from .voxel import (ICRP110_ORGANS, VoxelPhantom, load_voxel, read_lattice, read_voxel_input,
                    voxel_files)

__version__ = "0.3.0"

__all__ = [
    "PhantomBase", "MRCPPhantom", "load_mrcp", "VoxelPhantom", "load_voxel", "load_phantom",
    "read_voxel_input", "read_lattice", "voxel_files", "ICRP110_ORGANS",
    "ORNLPhantom", "load_ornl", "ornl_file", "ORNL_PHANTOMS", "write_ornl_input",
    "CSGModel", "parse_csg_input", "write_voxel_input", "TetMesh", "read_node", "read_ele", "Organ",
    "tissue_group", "TISSUE_GROUPS", "GROUP_COLORS", "find_phits_path", "mrcp_dir",
    "mrcp_files", "plot_slice", "plot_orthogonal", "plot_projection", "plot_organ_3d",
    "group_legend", "use_style", "write_mrcp_input", "run_phits", "read_tdeposit_reg",
    "values_from_tally",
]
