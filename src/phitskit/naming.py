"""phitskit naming convention for user-facing labels.

Organ, tissue-group, material and BSA-part labels are lowercase with no spaces:
words are joined with ``_`` and ``" / "`` becomes ``"/"``. Acronyms and chemical
formulas keep their capitals, e.g. ``"Adipose / RST"`` -> ``"adipose/RST"``,
``"GI tract"`` -> ``"GI_tract"``, ``"CaF2 moderator"`` -> ``"CaF2_moderator"``.

Lookups by label are case- and space-insensitive, so names written in the old
style (``"Muscle"``, ``"Adipose / RST"``) are still accepted.

Figures show organ and tissue-group labels with spaces (:func:`display_label`).
"""
from __future__ import annotations

import re

__all__ = ["to_label", "label_key", "display_label", "label_dict", "ELEMENTS"]

ELEMENTS = frozenset("""H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co
Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr
Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa
U Np Pu Am Cm Bk Cf Es Fm Md No Lr""".split())


def _keep_case(token: str) -> bool:
    """True for acronyms (``RST``, ``ET``) and chemical formulas (``LiF``, ``CaF2``, ``B4C``)."""
    letters = [c for c in token if c.isalpha()]
    if not letters:
        return True
    if len(letters) >= 2 and all(c.isupper() for c in letters):
        return True
    if any(c.isupper() for c in token[1:]):        # LiF, PbF2, CaF2
        return True
    return any(c.isdigit() for c in token) and any(c.isupper() for c in letters)


def to_label(name: str, chemical: bool = False) -> str:
    """Convert a display name to the phitskit convention (lowercase, no spaces).

    >>> to_label("Adipose / RST")
    'adipose/RST'
    >>> to_label("Other soft tissue")
    'other_soft_tissue'
    >>> to_label("Lymphatic_nodes_ET")
    'lymphatic_nodes_ET'
    >>> to_label("Pb gamma-ray shield (axial)", chemical=True)
    'Pb_gamma-ray_shield_axial'

    With ``chemical=True`` (used for materials and BSA parts) element symbols such as
    ``Pb`` and ``Be`` keep their case and brackets are dropped.
    """
    s = str(name).strip()
    if chemical:
        s = re.sub(r"[()\[\]]", " ", s).strip()
    s = re.sub(r"\s*([/+])\s*", r"\1", s)
    s = re.sub(r"\s+", "_", s.strip())
    s = re.sub(r"_+", "_", s)
    parts = re.split(r"([_/+\-])", s)
    return "".join(p if _keep_case(p) or (chemical and p in ELEMENTS) else p.lower()
                   for p in parts)


def label_key(name: str) -> str:
    """Case-insensitive lookup key of a label (old and new spellings give the same key)."""
    return to_label(name).lower()


def display_label(name) -> str:
    """Text of an organ or tissue-group label in a figure: spaces instead of ``_`` and a space
    before a bracket.

    >>> display_label("skin_head_sensitive(50-100)")
    'skin head sensitive (50-100)'
    """
    return re.sub(r"(?<=\S)\(", " (", str(name).replace("_", " "))


class label_dict(dict):
    """A ``dict`` keyed by labels that also finds a key from its old spelling.

    ``d["Muscle"]``, ``d["muscle"]`` and ``"Adipose / RST" in d`` all work; iteration
    yields the labels in the new convention.
    """

    def _resolve(self, key):
        if dict.__contains__(self, key):
            return key
        if isinstance(key, str):
            k = label_key(key)
            for real in self.keys():
                if isinstance(real, str) and label_key(real) == k:
                    return real
        return key

    def __getitem__(self, key):
        return dict.__getitem__(self, self._resolve(key))

    def __contains__(self, key):
        return dict.__contains__(self, self._resolve(key))

    def get(self, key, default=None):
        return dict.get(self, self._resolve(key), default)

    def canonical(self, key):
        """The stored label that ``key`` refers to (``KeyError`` if none)."""
        real = self._resolve(key)
        if not dict.__contains__(self, real):
            raise KeyError(key)
        return real


# CamelCase names of phitskit < 0.16, kept as aliases
LabelDict = label_dict
