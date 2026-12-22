"""Old names kept as aliases: CamelCase classes and deprecated British spellings.

phitskit uses snake_case for every public name from 0.16.0 (:data:`CAMEL_CASE`) and American
spelling from 0.12.0 (``tumor``, ``center``, ``color``). The British names
still work for a while and emit a :class:`DeprecationWarning`.
"""
from __future__ import annotations

import functools
import warnings

#: CamelCase class names of phitskit < 0.16 -> the snake_case names. The old names stay as plain
#: aliases (the same class, no warning), so existing notebooks keep working.
CAMEL_CASE = {
    "ProtonBeam": "proton_beam",
    "WaterPhantom": "water_phantom",
    "BeamSetupWarning": "beam_setup_warning",
    "BSACollisionError": "bsa_collision_error",
    "BeamSetup": "beam_setup_result",
    "BSAMaterial": "bsa_material",
    "Segment": "bsa_segment",
    "Slab": "bsa_slab",
    "BSAModel": "bsa_model",
    "KansaiBSA": "kansai_bsa",
    "ArdanaSardjonoBSA": "ardana_sardjono_bsa",
    "BSAResult": "bsa_result",
    "BNCTProtocol": "bnct_protocol",
    "TumorSphere": "tumor_sphere",
    "BNCTDoseResult": "bnct_dose_result",
    "BraggMetrics": "bragg_metrics_result",
    "CSGModel": "csg_model",
    "BeamDump": "beam_dump",
    "DumpSpectrum": "dump_spectrum",
    "TissueCylinder": "tissue_cylinder",
    "DumpDoseResult": "dump_dose_result",
    "NeutronBeam": "neutron_beam",
    "OrganMesh": "organ_dose_mesh",
    "Organ": "organ",
    "ORNLPhantom": "ornl_phantom",
    "PhantomBase": "phantom_base",
    "MRCPPhantom": "mrcp_phantom",
    "PHITSRunError": "phits_run_error",
    "WaterResult": "water_result",
    "SOBPResult": "sobp_result",
    "BraggLibrary": "bragg_library",
    "SOBPPlan": "sobp_plan",
    "Table": "tally_table",
    "Map": "tally_map",
    "Tally": "tally_result",
    "TetMesh": "tet_mesh",
    "ToleranceLimit": "tolerance_limit",
    "VoxelPhantom": "voxel_phantom",
}


def _warn(old, new, stacklevel=3):
    warnings.warn(f"'{old}' is deprecated, use '{new}' (phitskit uses American spelling "
                  "since 0.12.0)", DeprecationWarning, stacklevel=stacklevel)


def renamed_kwargs(**old_to_new):
    """Accept old keyword names (``tumour=``) for the new ones (``tumor=``), with a warning."""
    def deco(func):
        @functools.wraps(func)
        def wrapper(*args, **kw):
            for old, new in old_to_new.items():
                if old in kw:
                    if new in kw:
                        raise TypeError(f"{func.__name__}() got both '{old}' and '{new}'")
                    _warn(f"{old}=", f"{new}=")
                    kw[new] = kw.pop(old)
            return func(*args, **kw)
        return wrapper
    return deco


def renamed_attribute(new: str, old: str):
    """A property ``old`` that reads (and, where allowed, writes) the attribute ``new``."""
    def fget(self):
        _warn(old, new)
        return getattr(self, new)

    def fset(self, value):
        _warn(old, new)
        object.__setattr__(self, new, value)

    return property(fget, fset, doc=f"Deprecated alias of ``{new}``.")


def deprecate_fields(cls, **old_to_new):
    """Give a (data)class the old field names as constructor keywords and attributes."""
    cls.__init__ = renamed_kwargs(**old_to_new)(cls.__init__)
    for old, new in old_to_new.items():
        setattr(cls, old, renamed_attribute(new, old))
    return cls


def deprecated_class(new_cls, old_name: str):
    """A subclass under the old name that warns when it is created."""
    def __init__(self, *args, **kw):
        _warn(old_name, new_cls.__name__)
        new_cls.__init__(self, *args, **kw)

    return type(old_name, (new_cls,), {"__init__": __init__, "__doc__":
                                       f"Deprecated alias of :class:`{new_cls.__name__}`.",
                                       "__module__": new_cls.__module__})
