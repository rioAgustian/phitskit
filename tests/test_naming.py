"""Naming convention: user-facing labels are lowercase, no spaces, acronyms kept."""
import pytest

import phitskit as pk
from phitskit.naming import ELEMENTS, label_dict, label_key, to_label


@pytest.mark.parametrize("old,new", [
    ("Muscle", "muscle"), ("Adipose / RST", "adipose/RST"), ("Breast", "breast"),
    ("Brain / CNS", "brain/CNS"), ("GI tract", "GI_tract"), ("Other soft tissue", "other_soft_tissue"),
    ("Lymphatic_nodes_ET", "lymphatic_nodes_ET"), ("ET1(bas)", "ET1(bas)"),
    ("Femora_upper_cortical", "femora_upper_cortical"),
])
def test_to_label(old, new):
    assert to_label(old) == new
    assert label_key(old) == label_key(new)


def test_to_label_chemical():
    assert to_label("Pb gamma-ray shield (axial)", chemical=True) == "Pb_gamma-ray_shield_axial"
    assert to_label("CaF2 moderator", chemical=True) == "CaF2_moderator"


def _ok(label):
    if " " in label:
        return False
    import re
    for tok in re.split(r"[_/+\-]", label):
        letters = [c for c in tok if c.isalpha()]
        if tok and tok != tok.lower() and not (
                tok in ELEMENTS or any(c.isupper() for c in tok[1:]) or all(c.isupper() for c in letters)):
            return False
    return True


def test_tissue_groups_follow_convention():
    assert pk.TISSUE_GROUPS[:4] == ["skin", "muscle", "adipose/RST", "breast"]
    assert all(_ok(g) for g in pk.TISSUE_GROUPS)
    assert all(_ok(n) for n in pk.ICRP110_ORGANS.values())


def test_display_label():
    assert pk.display_label("skin_head_insensitive") == "skin head insensitive"
    assert pk.display_label("skin_head_sensitive(50-100)") == "skin head sensitive (50-100)"
    assert pk.display_label("adipose/RST") == "adipose/RST"
    assert pk.display_label("already spaced (x)") == "already spaced (x)"


def test_group_colors_accept_old_names():
    c = pk.GROUP_COLORS
    assert c["Adipose / RST"] == c["adipose/RST"]
    assert "Muscle" in c and c.get("Cortical bone") == c["cortical_bone"]
    assert list(c)[0] == "skin"
    d = label_dict({"skin": 1})
    assert d["Skin"] == 1 and d.canonical("SKIN") == "skin"


@pytest.mark.parametrize("name", ["kansai", "R-0223"])
def test_bsa_labels_follow_convention(name):
    df = pk.load_bsa(name).model().table()
    assert all(_ok(x) for x in df["slab"]) and all(_ok(x) for x in df["part"])
    assert all(_ok(m.label) for m in pk.BSA_MATERIALS.values())


def test_old_group_names_still_select(tmp_path):
    p = pk.load_ornl("NEWB", resolution=1.0, cache=tmp_path, verbose=False)
    assert p.ids_in_groups(["Skin", "Soft tissue"]) == p.ids_in_groups(["skin", "soft_tissue"])
    with pytest.raises(ValueError):
        p.ids_in_groups("not a group")
