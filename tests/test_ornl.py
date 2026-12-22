"""CSG evaluator and ORNL loader tests on a tiny synthetic stylized phantom."""
import numpy as np
import pytest

import phitskit as pk
from phitskit.csg import csg_surface, _parse_expr

INP = """[ Title ]
Input file of ORNL phantom - toy (test)

[ Parameters ]
 icntl = 0

[ Source ]
   s-type = 9
     proj = photon
       r2 = 1

[ Material ]
mat[1]   Cs 1.0                       $ source
mat[2]   N  0.8   O  0.2              $ air
mat[3]   H  -0.1  O  -0.9             $ soft tissue (mass fraction)
mat[4]   H  -0.1  O  -0.9             $ lung (mass fraction)
mat[5]   Ca -1.0                      $ skeleton (mass fraction)

[ Transform ]
 tr1  2 0 0  0 1 0  -1 0 0  0 0 1  1

[ Surface ]
1     s    0 -100 0 1                 $ source sphere
11    sq   1 4 0 0 0 0 -100 0 0 0     $ trunk-skin: ellipse a=10, b=5
16    sq   1.0404 4.1616 0 0 0 0 -100 0 0 0
5     pz   0
6     pz   20
21    so   300
30    s    -5 0 10 2                  $ right lung
31    1 c/z  0 0 1                    $ bone: cylinder r=1 around x=2 via TR1
32    pz   2
33    pz   18
40    tz   6.2 0 10 2.5 0.5
           0.5                        $ torus split over two lines

[ Cell ]
1     1 -1.87     -1                  $ source
7     3 -1.04     -11 16 5 -6         $ skin
8     4 -0.296    -30                 $ right lung
21    5 -1.4      -31 32 -33          $ bones
22    3 -1.04     -40                 $ colon
63    3 -1.04     -16 5 -6 #8 #21 #22 $ trunk
5     2 -0.00129  -21 1 #7 #63 #8 #21 #22  $ outsides of phantom
65   -1           21                  $ outer void

[ Volume ]
 reg vol
 8   33.51
 21  50.0

[ End ]
"""


@pytest.fixture
def odir(tmp_path):
    d = tmp_path / "ornl" / "AMALE"
    d.mkdir(parents=True)
    (d / "AMALE_phits.inp").write_text(INP)
    return tmp_path / "ornl"


def test_surfaces_and_expressions():
    s = csg_surface(1, "s", [0, 0, 0, 2])
    assert s(0.0, 0.0, 0.0) < 0 and s(3.0, 0.0, 0.0) > 0
    t = csg_surface(2, "tz", [0, 0, 0, 5, 1, 1])
    assert t(5.0, 0.0, 0.0) < 0 and t(0.0, 0.0, 0.0) > 0
    k = csg_surface(3, "kz", [0, 1])           # 45-degree cone
    assert k(0.5, 0.0, 1.0) < 0 and k(2.0, 0.0, 1.0) > 0
    # intersection binds tighter than union: A : (B C)
    assert _parse_expr("(-1 2):(-3 #4) #(5 -6)") == (
        "or", [("and", [("surf", -1), ("surf", 2)]),
               ("and", [("and", [("surf", -3), ("cellnot", 4)]),
                        ("not", ("and", [("surf", 5), ("surf", -6)]))])])


def test_parse_and_transform(odir):
    info = pk.parse_csg_input(odir / "AMALE" / "AMALE_phits.inp")
    M = info["model"]
    assert M.surfaces[40].params == [6.2, 0, 10, 2.5, 0.5, 0.5]      # continuation line joined
    assert M.surfaces[31].tr == 1 and 1 in M.transforms
    # c/z r=1 placed at x=2 by TR1 (rotation about z keeps the axis vertical)
    inside = M.evaluate(np.array([2.0, 0.0]), np.array([0.0, 0.0]), np.array([10.0, 10.0]),
                        cells=[21])[21]
    assert inside.tolist() == [True, False]
    assert info["materials"][4].startswith("lung") and info["volumes"][8] == 33.51


def test_load_volumes_groups_and_checks(odir, tmp_path):
    p = pk.load_ornl("AM", ornl_dir=odir, resolution=0.25, cache=tmp_path / "c", verbose=False)
    assert set(p.organs) == {7, 8, 21, 22, 63}                    # no source/air/void
    assert p.check["overlap_voxels"] == 0 and p.check["undefined_voxels"] == 0
    assert p.organs[8].volume == pytest.approx(4 / 3 * np.pi * 8, rel=0.03)
    assert p.organs[21].volume == pytest.approx(np.pi * 16, rel=0.05)
    assert p.organs[8].group == "lungs" and p.organs[21].group == "cortical_bone"
    assert p.organs[7].group == "skin" and p.organs[63].group == "soft_tissue"
    lr = p.left_right_check()
    assert lr.loc[8, "left_cm3"] == 0                             # right lung only at x<0
    vc = p.volume_check()
    assert vc.loc[8, "ratio"] == pytest.approx(1.0, rel=0.03)
    # cached reload and exact slice
    p2 = pk.load_ornl("AMALE", ornl_dir=odir, resolution=0.25, cache=tmp_path / "c", verbose=False)
    np.testing.assert_array_equal(p.labels, p2.labels)
    lab, ext = p.slice_labels("z", 10.0, resolution=0.05)
    assert 8 in lab and 21 in lab and 22 in lab


def test_projection_refinement(odir):
    p = pk.load_ornl("AMALE", ornl_dir=odir, resolution=0.5, cache=False, verbose=False)
    from phitskit.render import voxel_project

    lab, depth, nrm, ext = voxel_project(p.labels, p.spacing, p.origin, "front")
    lab2, depth2 = p.refine_projection(lab, depth, "front", ext)
    # skin is 0.1 cm thick here, thinner than the 0.5 cm voxels: refinement finds it
    assert (lab2 == 7).sum() >= (lab == 7).sum()
    assert (lab2[lab2 >= 0] == 7).mean() > 0.9


def test_write_ornl_input(odir, tmp_path):
    f = pk.write_ornl_input(tmp_path / "o.inp", "AMALE", ornl_dir=odir, mode="dose")
    t = f.read_text()
    assert "infl:" not in t                    # PHITS 3.370 takes only one infl:{file}[n1-n2] per input
    for sec in ("Source", "Material", "Transform", "Surface", "Cell", "Volume"):
        assert t.count(f"[ {sec} ]") == 1
    assert "reg = 7 8 21 22 63" in t and "unit = 0" in t


def test_own_source_turns_the_cesium_sphere_into_air(odir, tmp_path):
    """With another source the sample's cesium source sphere (cell 1) becomes air."""
    keep = pk.write_ornl_input(tmp_path / "a.inp", "AMALE", ornl_dir=odir, mode="dose").read_text()
    assert "1     1 -1.87     -1" in keep                       # sample source: unchanged
    t = pk.write_ornl_input(tmp_path / "b.inp", "AMALE", ornl_dir=odir, mode="dose",
                            source={"s-type": 1, "proj": "neutron", "e0": 1e-6}).read_text()
    assert "-1.87" not in t and "1     2 -0.00129     -1" in t
