"""Voxel-phantom tests on a tiny synthetic PHITS lattice input (no ICRP data needed)."""
import numpy as np
import pytest

import phitskit as pk
from phitskit.render import voxel_project, voxel_surface

INP = """[ Title ]
tiny voxel phantom

[ Parameters ]
 icntl = 0

[ Material ]
$ m1 liver
m1   H -0.1  O -0.9
$ m2 bone
m2   Ca -1.0

[ Mat Name Color ]
   mat   name   size  color
    1    Liver   2.0  brown
    2    Bone    2.0  white

[ Cell ]
c organ cells
95    1   -1.050      -666  u= 95
128   2   -2.750      -666  u=128
555   0                -666  u=555
c lattice
901    0  -922 921  -924 923  -926 925    lat= 1   u= 901
       fill=0:3  0:2  0:1
 infl: {tiny-lattice.inp}
  990     0     -912 911 -914 913 -916 915   fill=901
 2500     0     -666 #990
  666    -1     666

[ Surface ]
  911   px  -2.0+0.001
  912   px   2.0-0.001
  913   py  -1.5+0.001
  914   py   1.5-0.001
  915   pz  -2.0+0.001
  916   pz   2.0-0.001
  921   px  -2.0
  922   px  -1.0
  923   py  -1.5
  924   py  -0.5
  925   pz  -2.0
  926   pz   0.0
  666   so   500.0

[ Volume ]
reg   vol
95    4.0
128   2.0

[ End ]
"""
# 4 x 3 x 2 lattice, x fastest; k=0 layer then k=1 layer
LAT = """555 555 555 555  555  95  95 555  555 555 555 555
555 555 555 555  555 128 128 555  555  95  95 555
"""


@pytest.fixture
def vdir(tmp_path):
    d = tmp_path / "voxel"
    d.mkdir()
    (d / "male.inp").write_text(INP)
    (d / "male-lattice.inp").write_text(LAT)
    (d / "tiny-lattice.inp").write_text(LAT)
    return d


def test_geometry_and_lattice(vdir):
    g = pk.read_voxel_input(vdir / "male.inp")
    assert g["shape"] == (4, 3, 2)
    np.testing.assert_allclose(g["spacing"], [1.0, 1.0, 2.0])
    np.testing.assert_allclose(g["origin"], [-2.0, -1.5, -2.0])
    assert g["outside"] == [555] and set(g["cells"]) == {95, 128}
    assert g["mat_names"][1] == "Liver"
    a = pk.read_lattice(vdir / "male-lattice.inp", g["shape"])
    assert a.shape == (4, 3, 2)
    assert a[1, 1, 0] == 95 and a[2, 1, 0] == 95      # x fastest, then y
    assert a[1, 1, 1] == 128 and a[1, 2, 1] == 95     # then z


def test_load_volumes_groups(vdir, tmp_path):
    v = pk.load_voxel("AM", voxel_dir=vdir, cache=tmp_path / "c", verbose=False)
    assert v.labels.max() == 128 and (v.labels == 555).sum() == 0
    assert v.organs[95].name == "liver" and v.organs[95].group == "liver"
    assert v.organs[95].volume == pytest.approx(4 * 2.0)   # 4 voxels x 2 cm3
    assert v.organs[128].group == "teeth"
    assert v.organs[95].mass == pytest.approx(8.0 * 1.05)
    v2 = pk.load_voxel("AM", voxel_dir=vdir, cache=tmp_path / "c", verbose=False)
    np.testing.assert_array_equal(v.labels, v2.labels)


def test_projection_and_surface(vdir):
    v = pk.load_voxel("AM", voxel_dir=vdir, cache=False, verbose=False)
    lab, depth, normal, ext = voxel_project(v.labels, v.spacing, v.origin, "front")
    assert lab.shape == (2, 4)                          # rows = z (2), cols = x (4)
    # upper row (z top, k=1): first hit along +y at x index 1 is 128 (j=1)
    assert lab[0, 1] == 128 and lab[0, 0] == -1
    assert np.nanmin(depth) == pytest.approx(-0.5)      # face at y = -1.5 + 1
    q = voxel_surface(v.labels == 128, v.spacing, v.origin)
    assert q.shape == (10, 4, 3)                        # 2 adjacent voxels -> 10 faces


def test_load_phantom_dispatch(vdir):
    v = pk.load_phantom("voxel", "AM", voxel_dir=vdir, cache=False, verbose=False)
    assert isinstance(v, pk.voxel_phantom) and v.label == "ICRP110-AM"


def test_write_voxel_input(vdir, tmp_path):
    p = pk.write_voxel_input(tmp_path / "v.inp", "AM", voxel_dir=vdir, mode="dose")
    t = p.read_text()
    tmpl = (vdir / "male.inp").absolute().as_posix()
    assert f"infl:{{{tmpl}}}[" in t
    assert "fill=0:3 0:2 0:1" in t and "reg = { 1 - 141 }" in t
    lines = (vdir / "male.inp").read_text().splitlines()
    import re
    a, b = map(int, re.search(r"male.inp\}\[(\d+)-(\d+)\]\n  901", t).groups())
    assert lines[a - 1].startswith("95") and lines[b - 1].startswith("555")
