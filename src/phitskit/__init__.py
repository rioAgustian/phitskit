"""phitskit - a Python toolkit coupled with PHITS.

First module: load and visualise the ICRP Publication 145 mesh-type reference
computational phantoms (MRCP-AM / MRCP-AF) that ship with PHITS, using matplotlib.

>>> import phitskit as pk
>>> am = pk.load_mrcp("AM")            # reads <PHITSPATH>/sample/icrp/mrcp/phantoms
>>> am.plot_orthogonal((0, 0, 30))
>>> am.plot_projection("front", exclude_groups=["Skin", "Muscle", "Adipose / RST"])
"""
from .organs import GROUP_COLORS, TISSUE_GROUPS, Organ, tissue_group
from .paths import find_phits_path, mrcp_dir, mrcp_files
from .phantom import MRCPPhantom, load_mrcp
from .phits_io import read_tdeposit_reg, run_phits, values_from_tally, write_mrcp_input
from .plotting import (group_legend, plot_orthogonal, plot_organ_3d, plot_projection,
                       plot_slice, use_style)
from .tetmesh import TetMesh, read_ele, read_node

__version__ = "0.1.0"

__all__ = [
    "MRCPPhantom", "load_mrcp", "TetMesh", "read_node", "read_ele", "Organ",
    "tissue_group", "TISSUE_GROUPS", "GROUP_COLORS", "find_phits_path", "mrcp_dir",
    "mrcp_files", "plot_slice", "plot_orthogonal", "plot_projection", "plot_organ_3d",
    "group_legend", "use_style", "write_mrcp_input", "run_phits", "read_tdeposit_reg",
    "values_from_tally",
]
