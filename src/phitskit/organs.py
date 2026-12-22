"""Organ/tissue table of the ICRP MRCP phantoms, read from the PHITS ``.cell`` and
``.material`` files, plus an anatomical tissue grouping and color scheme."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .naming import label_dict, to_label

__all__ = ["organ", "read_material_names", "read_cell_file", "tissue_group",
           "TISSUE_GROUPS", "GROUP_COLORS", "build_organ_table"]

# Tissue groups, in legend order, with an anatomical-atlas color for each.
# Labels follow the phitskit naming convention (lowercase, no spaces, acronyms kept;
# see :mod:`phitskit.naming`); old spellings such as ``"Adipose / RST"`` still work as keys.
GROUP_COLORS: dict[str, str] = label_dict({
    "skin":               "#E3AE8C",
    "muscle":             "#B4554B",
    "adipose/RST":        "#F3E2AE",
    "breast":             "#F2BDC1",
    "cortical_bone":      "#F4EFE1",
    "spongiosa":          "#D8C39A",
    "medullary_cavity":   "#C4875A",
    "cartilage":          "#A7C7D9",
    "teeth":              "#FFFFFF",
    "blood":              "#8E1B22",
    "heart":              "#B8343F",
    "lungs":              "#F1A7B5",
    "airways":            "#6FA7D2",
    "brain/CNS":          "#D6C0DA",
    "eyes":               "#4F86C6",
    "GI_tract":           "#D88B6C",
    "GI_contents":        "#977552",
    "liver":              "#7A3B28",
    "kidneys":            "#9C3757",
    "spleen":             "#6B2346",
    "pancreas":           "#E1B157",
    "urinary":            "#E6D166",
    "lymph_nodes":        "#6FB96F",
    "glands":             "#3F9C93",
    "other_soft_tissue":  "#C79F7C",
    "air":                "#E8F2FA",
})
TISSUE_GROUPS = list(GROUP_COLORS)

# (regex on organ name, group) - first match wins
_RULES = [
    (r"^skin", "skin"),
    (r"^muscle", "muscle"),
    (r"^rst", "adipose/RST"),
    (r"breast", "breast"),
    (r"cortical|cotical", "cortical_bone"),
    (r"spongiosa|spogiosa", "spongiosa"),
    (r"medullary", "medullary_cavity"),
    (r"cartilage", "cartilage"),
    (r"^teeth", "teeth"),
    (r"heart_wall", "heart"),
    (r"^lung", "lungs"),
    (r"blood", "blood"),
    (r"lung", "lungs"),
    (r"^et[12]|^bb\(|bronchi|trachea|oral_mucosa", "airways"),
    (r"brain|spinal_cord|pituitary", "brain/CNS"),
    (r"eye|cornea|aqueous|vitreous", "eyes"),
    (r"content", "GI_contents"),
    (r"stomach|intestine|colon|rectum|oesophagus|gall_bladder", "GI_tract"),
    (r"liver", "liver"),
    (r"kidney", "kidneys"),
    (r"spleen", "spleen"),
    (r"pancreas", "pancreas"),
    (r"bladder|ureter", "urinary"),
    (r"lymph", "lymph_nodes"),
    (r"thyroid|thymus|adrenal|salivary|prostate|testis|ovar|uter|tonsil", "glands"),
    (r"^air", "air"),
]


def tissue_group(name: str) -> str:
    """Anatomical group of an MRCP organ name, e.g. ``'femora_upper_cortical'`` -> ``'cortical_bone'``."""
    n = name.lower()
    for pat, grp in _RULES:
        if re.search(pat, n):
            return grp
    return "other_soft_tissue"


@dataclass
class organ:
    """One organ or tissue of a phantom.

    Attributes
    ----------
    id : int
        Universe number in PHITS. It is also the cell and material number for the MRCP
        and the ICRP 110 organ ID for the voxel phantoms.
    name : str
        Organ name, e.g. ``"liver"`` or ``"Femora_upper_cortical"``.
    density : float or None
        Mass density in g/cm³.
    volume : float or None
        Volume in cm³.
    group : str
        Anatomical tissue group, set automatically from ``name`` (see :func:`tissue_group`).
    """

    id: int                      # universe / material / cell number in PHITS
    name: str
    density: float | None = None  # g/cm3
    volume: float | None = None   # cm3 (VOL= in .cell)
    group: str = field(init=False)

    def __post_init__(self):
        self.name = to_label(self.name)
        self.group = tissue_group(self.name)

    @property
    def mass(self) -> float | None:
        """Mass in g (density x volume)."""
        if self.density is None or self.volume is None:
            return None
        return self.density * self.volume

    @property
    def color(self) -> str:
        """Hex color of the organ's tissue group."""
        return GROUP_COLORS[self.group]


def read_material_names(path) -> dict[int, tuple[str, float | None]]:
    """``{material_id: (name, density)}`` from the ``$ Name density g/cm3`` comment above each ``MAT[n]``."""
    out: dict[int, tuple[str, float | None]] = {}
    last = None
    for line in Path(path).read_text(errors="replace").splitlines():
        s = line.strip()
        m = re.match(r"^\$\s*(\S+)\s+([0-9.]+)\s*g/cm3", s)
        if m:
            last = (m.group(1), float(m.group(2)))
            continue
        m = re.match(r"^MAT\[\s*(\d+)\s*\]", s, re.I)
        if m and last:
            out[int(m.group(1))] = last
            last = None
    return out


def read_cell_file(path) -> dict:
    """Parse an MRCP ``.cell`` file.

    Returns ``{"tfile": str, "cells": {universe: {"cell", "mat", "density", "volume"}}}``.
    """
    tfile, cells = None, {}
    for line in Path(path).read_text(errors="replace").splitlines():
        s = line.split("$", 1)[0].strip()
        if not s:
            continue
        m = re.search(r"tfile\s*=\s*(\S+)", s, re.I)
        if m:
            tfile = m.group(1)
            continue
        m = re.match(r"^(\d+)\s+(\d+)\s+(-?[0-9.Ee+-]+)\s+.*?\bu\s*=\s*(\d+)", s, re.I)
        if m:
            u = int(m.group(4))
            vol = re.search(r"vol\s*=\s*([0-9.Ee+-]+)", s, re.I)
            cells[u] = {"cell": int(m.group(1)), "mat": int(m.group(2)),
                        "density": abs(float(m.group(3))),
                        "volume": float(vol.group(1)) if vol else None}
    return {"tfile": tfile, "cells": cells}


def build_organ_table(cell_file, material_file) -> dict[int, organ]:
    """Combine ``.cell`` and ``.material`` into ``{organ_id: organ}``."""
    names = read_material_names(material_file)
    cells = read_cell_file(cell_file)["cells"]
    table = {}
    for u, c in sorted(cells.items()):
        name, dens = names.get(c["mat"], (f"organ_{u}", None))
        table[u] = organ(id=u, name=name, density=c["density"] or dens, volume=c["volume"])
    return table


# CamelCase names of phitskit < 0.16, kept as aliases
Organ = organ
