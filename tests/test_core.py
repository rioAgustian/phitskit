"""Tests on a tiny synthetic tetra mesh (the ICRP MRCP data are not redistributable)."""
import numpy as np
import pytest

import phitskit as pk
from phitskit.render import boundary_faces, project

NODE = """# Simple two elements
5   3  0  0
   1    0.0  -2.5  -4.0
   2   -4.0  -2.5   0.0
   3    4.0  -2.5   0.0
   4    0.0  -2.5   4.0
   5    0.0   2.5   0.0
"""
ELE = """# Simple two elements
2  4  1
   1     1  2  3  5    1000
   2     5  2  3  4    1001
"""
MATERIAL = """$ Liver 1.060 g/cm3
MAT[1000]
     1000        -0.102
mt1000 lwtr.20t
$ Femora_upper_cortical 1.920 g/cm3
MAT[1001]
     1000        -0.035
"""
CELL = """$ CELLS FOR PHANTOM
 00001         0        -20            U=15000 LAT=3 tfile=../phantoms/MRCP-AM
 00002         0        -10            FILL=15000
 00003         0        -90     #2
 00004        -1         90
 01000      1000     -1.060    -90     u=1000     VOL=26.6666666667
 01001      1001     -1.920    -90     u=1001     VOL=26.6666666667
"""


@pytest.fixture
def phantom_dir(tmp_path):
    d = tmp_path / "phits" / "sample" / "icrp" / "mrcp" / "phantoms"
    d.mkdir(parents=True)
    for ext, txt in (("node", NODE), ("ele", ELE), ("material", MATERIAL), ("cell", CELL)):
        (d / f"MRCP-AM.{ext}").write_text(txt)
    return d


def test_load_and_volumes(phantom_dir, tmp_path):
    ph = pk.load_mrcp("AM", phantom_dir=phantom_dir, cache=tmp_path / "cache", verbose=False)
    assert ph.mesh.n_tets == 2 and ph.mesh.n_nodes == 5
    assert ph.mesh.tets.min() == 0                      # 1-based ids mapped to rows
    v = ph.mesh.tag_volumes()
    assert v[1000] == pytest.approx(80 / 3)  # base 16 cm2 x height 5 cm / 3
    assert ph.organs[1000].name == "liver" and ph.organs[1000].group == "liver"
    assert ph.organs[1001].group == "cortical_bone"
    assert ph.organs[1000].volume == pytest.approx(v[1000])
    # cached reload
    (tmp_path / "cache").mkdir(exist_ok=True)
    ph2 = pk.load_mrcp("AM", phantom_dir=phantom_dir, cache=tmp_path / "cache", verbose=False)
    np.testing.assert_array_equal(ph.mesh.tets, ph2.mesh.tets)


def test_slice_area(phantom_dir):
    ph = pk.load_mrcp("AM", phantom_dir=phantom_dir, cache=False, verbose=False)
    poly, tags, idx, axes = ph.mesh.slice("y", 0.0)
    assert axes == ("x", "z") and len(poly) == 2

    def area(p):
        x, y = p[:, 0], p[:, 1]
        return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))

    # the square pyramid cut halfway up is a square of half-diagonal 2 -> area 8
    assert sum(area(p) for p in poly) == pytest.approx(8.0)


def test_boundary_and_projection(phantom_dir):
    ph = pk.load_mrcp("AM", phantom_dir=phantom_dir, cache=False, verbose=False)
    faces, tag = boundary_faces(ph.mesh.tets, ph.mesh.tags)
    assert len(faces) == 6                              # 8 faces, 1 shared pair
    lab, depth, normal, ext = project(ph.mesh.nodes, ph.mesh.tets, ph.mesh.tags,
                                      view="front", pixel=0.1)
    assert set(np.unique(lab)) <= {-1, 1000, 1001}
    assert np.nanmin(depth) == pytest.approx(-2.5, abs=1e-5)  # front face at y = -2.5


def test_tissue_groups():
    assert pk.tissue_group("Skin_trunk_sensitive(50-100)") == "skin"
    assert pk.tissue_group("Ulnae_and_radii_cotical") == "cortical_bone"
    assert pk.tissue_group("Humeri_upper_spogiosa") == "spongiosa"
    assert pk.tissue_group("Stomach_contents") == "GI_contents"
    assert pk.tissue_group("Blood_in_heart_chamber") == "blood"
    assert pk.tissue_group("Heart_wall") == "heart"


def test_read_tdeposit_reg(tmp_path):
    f = tmp_path / "t.out"
    f.write_text("h:   x  n  n  y(all),l3  n\n#  num    reg     volume     all         r.err \n"
                 "    1     100   8.3810E+00   1.2000E-16  0.1000\n"
                 "    2     200   8.3810E+00   0.0000E+00  0.0000\n\n")
    t = pk.read_tdeposit_reg(f)
    assert t[100] == (1.2e-16, 0.1) and t[200] == (0.0, 0.0)
    assert pk.values_from_tally(t) == {100: 1.2e-16}


def test_write_input(phantom_dir, tmp_path):
    p = pk.write_mrcp_input(tmp_path / "a.inp", "AM", phantom_dir=phantom_dir, mode="dose")
    txt = p.read_text()
    # PHITS hangs on a long tfile path: the mesh is linked into the run folder instead
    assert "tfile=MRCP-AM\n" in txt or "tfile=MRCP-AM " in txt
    for ext in (".ele", ".node"):
        assert (tmp_path / ("MRCP-AM" + ext)).read_bytes() == (phantom_dir / ("MRCP-AM" + ext)).read_bytes()
    assert "[ T-Deposit ]" in txt and "[ T-3Dshow ]" not in txt
    assert "y0 = -100.0" in txt


def test_default_threads(monkeypatch):
    """Default threads: all logical cores but two (at least 1); PHITSKIT_THREADS overrides."""
    import os
    from phitskit.phits_io import resolve_threads

    monkeypatch.delenv("PHITSKIT_THREADS", raising=False)
    monkeypatch.setattr(os, "cpu_count", lambda: 20)
    assert pk.default_threads() == 18 and resolve_threads(None) == 18
    monkeypatch.setattr(os, "cpu_count", lambda: 2)
    assert pk.default_threads() == 1
    monkeypatch.setenv("PHITSKIT_THREADS", "0")
    assert resolve_threads(None) == 0 and resolve_threads(4) == 4
    with pytest.raises(ValueError):
        resolve_threads(-1)
