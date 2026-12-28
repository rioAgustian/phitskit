"""BNCT organ dosimetry in MRCP phantoms: protocol weighting, sources, input and a full run with
the stand-in PHITS (tests/fake_phits). The dose values of the stand-in are arbitrary."""
import math
import re

import matplotlib
import matplotlib.pyplot
import numpy as np
import pytest

import phitskit as pk
from phitskit.bnct_dose import _add_boron, _rotation
from phitskit.organs import organ
from test_core import CELL, ELE, MATERIAL, NODE

matplotlib.use("Agg")
FAKE = __import__("pathlib").Path(__file__).parent / "fake_phits"


@pytest.fixture
def phantom_dir(tmp_path):
    d = tmp_path / "phits" / "sample" / "icrp" / "mrcp" / "phantoms"
    d.mkdir(parents=True)
    for ext, txt in (("node", NODE), ("ele", ELE), ("material", MATERIAL), ("cell", CELL)):
        (d / f"MRCP-AM.{ext}").write_text(txt)
    return d


@pytest.fixture
def phantom(phantom_dir, tmp_path):
    return pk.load_mrcp("AM", phantom_dir=phantom_dir, cache=False, verbose=False)


class FakeSpectrum:
    """Stand-in for a bsa_result: two bins of neutrons, one of photons."""
    e_lo = np.array([1e-9, 1e-3])
    e_hi = np.array([1e-3, 1.0])
    neutron = np.array([2e-7, 1e-7])
    photon = np.array([0.0, 1e-8])
    current_mA = 1.0
    bsa = None


def test_protocol_lookup_and_factors():
    p = pk.bnct_protocol(blood_ppm=20.0)
    skin = organ(1, "Skin_head")
    mucosa = organ(2, "Oral_mucosa_tongue")
    brain = organ(3, "Brain")
    liver = organ(4, "Liver")
    assert p.ppm(skin) == pytest.approx(30.0)               # group "skin": 1.5 x blood
    assert p.cbe_for(skin) == 2.5
    assert p.cbe_for(mucosa) == 4.9                         # part of the name
    assert p.cbe_for(brain) == 1.3                          # normal tissue default
    assert p.ppm(liver) == 20.0 and p.cbe_for(liver) == p.default_cbe
    f = p.factors(liver)
    assert f["boron"] == pytest.approx(1.3 * 20.0)
    assert f["hydrogen"] == f["other"] == f["nitrogen"] == 3.2 and f["photon"] == 1.0
    assert p.factors(tumor=True)["boron"] == pytest.approx(3.8 * 3.5 * 20.0)
    # an organ ID beats a group
    assert pk.bnct_protocol(cbe={"brain/CNS": 1.35}).cbe_for(brain) == 1.35   # tissue group
    p2 = pk.bnct_protocol(cbe={4: 4.25, "liver": 1.0})
    assert p2.cbe_for(liver) == 4.25
    with pytest.raises(ValueError):
        pk.bnct_protocol(blood_ppm=-1)


def test_boron_added_to_every_material():
    out, skipped = _add_boron(MATERIAL, 2.0)
    assert out.count("5010") == 2 and skipped == []
    assert "-2.000000e-06" in out
    # ORNL style: symbols, continuation lines, comments; atom fractions (air, source) skipped
    ornl = ("mat[1]   Cs 1.0   $ source\nmat[2]   N  0.8   O  0.2   $ air\n"
            "mat[3]   H  -0.1  C -0.2\n         O  -0.7  $ soft tissue\n")
    out, skipped = _add_boron(ornl, 1.0)
    assert skipped == [1, 2]
    lines = out.splitlines()
    assert lines[-1].split()[0] == "5010" and "O  -0.7" in lines[-2]
    # voxel style mn
    out, skipped = _add_boron("$ m1 liver\nm1   H -0.1  O -0.9\nm2   Ca -1.0\n", 1.0)
    assert out.count("5010") == 2 and not skipped
    with pytest.raises(ValueError):
        _add_boron("nothing here\n", 1.0)


@pytest.mark.parametrize("d", ["+x", "-x", "+y", "-y", "+z", "-z", (1.0, 1.0, 0.0)])
def test_rotation_turns_z_into_direction(d):
    R = _rotation(d)
    v = np.zeros(3)
    if isinstance(d, str):
        v["xyz".index(d[1])] = 1.0 if d[0] == "+" else -1.0
    else:
        v = np.asarray(d) / np.linalg.norm(d)
    np.testing.assert_allclose(R @ [0, 0, 1], v, atol=1e-12)
    np.testing.assert_allclose(R @ R.T, np.eye(3), atol=1e-12)


def test_spectrum_source_normalization():
    txt = pk.spectrum_source(FakeSpectrum(), (-30.0, 0.0, 10.0), "+x", radius=6.0)
    area = math.pi * 36.0
    tot = float(re.search(r"totfact = (\S+)", txt).group(1))
    assert tot == pytest.approx((3e-7 + 1e-8) * area, rel=1e-5)
    w = [float(x) for x in re.findall(r"<source> = (\S+)", txt)]
    assert w == pytest.approx([3e-7 * area, 1e-8 * area], rel=1e-5)
    assert "proj =  neutron" in txt and "proj =  photon" in txt
    assert txt.count("ne =  -2") == 2
    tr = re.search(r"trcl =  (.+)", txt).group(1).split()
    assert [float(x) for x in tr[:3]] == [-30.0, 0.0, 10.0] and tr[-1] == "1"
    # B7 B8 B9 (third column = image of +z) is the beam direction
    assert [float(x) for x in tr[9:12]] == pytest.approx([1, 0, 0])
    with pytest.raises(ValueError):
        pk.spectrum_source(FakeSpectrum(), (0, 0, 0))       # no radius, no BSA


def test_aim_beam(phantom):
    pos = pk.aim_beam(phantom, "liver", "+x", gap=2.0, radius=5.0)
    # liver = the first tetrahedron, centroid (0, -1.25, -1); the body starts at x = -4 cm
    assert pos[0] == pytest.approx(-6.0) and pos[1] == pytest.approx(-1.25)
    p2 = pk.aim_beam(phantom, (0.0, 0.0, 0.0), "-z", gap=1.0, radius=5.0)
    assert p2[2] > 0 and p2[0] == 0 and p2[1] == 0
    with pytest.raises(KeyError):
        pk.aim_beam(phantom, "spleen", "+x")


def test_beam_miss_message(phantom):
    lo, hi = phantom.bounds
    tum = pk.tumor_sphere((0.0, 0.0, 160.0))
    with pytest.raises(ValueError) as e:
        pk.aim_beam(phantom, tum, "+x")
    msg = str(e.value)
    assert "the beam axis misses the phantom" in msg and "(0, 0, 160) cm" in msg
    assert f"z {lo[2]:.1f} to {hi[2]:.1f} cm" in msg
    assert "outside this range in z." in msg and "tumor_sphere.at" in msg
    # a point inside the range whose axis still misses the body
    with pytest.raises(ValueError) as e:
        pk.aim_beam(phantom, tuple(hi), "+x", radius=1e-6)
    assert "outside this range" not in str(e.value)


def test_write_input(phantom_dir, phantom, tmp_path):
    src = pk.spectrum_source(FakeSpectrum(), (-10, 0, 0), "+x", radius=3.0)
    inp = pk.write_bnct_mrcp_input(tmp_path / "r" / "run.inp", src, "AM", phantom,
                                   phantom_dir=phantom_dir, position=(-10, 0, 0), direction="+x")
    text = inp.read_text()
    assert "(phitskit BNCT dose)" in text
    assert "negs     =         -1" in text
    assert (tmp_path / "r" / "MRCP-AM_B10.material").exists()
    assert "infl:{MRCP-AM_B10.material}" in text
    assert text.count("[ T-Deposit ]") == 10                 # 5 organ + 5 map tallies
    assert "mother = -3" in text and "B N H" in text
    assert "axis = xz" in text                              # beam along x -> x-z map
    nomap = pk.write_bnct_mrcp_input(tmp_path / "n.inp", src, "AM", phantom, phantom_dir=phantom_dir,
                                     map_plane=None).read_text()
    assert nomap.count("[ T-Deposit ]") == 5
    for line in text.splitlines():                         # crucial notice: no '#' comments
        assert not line.lstrip().startswith("#")


def test_simulate_with_fake_phits(phantom_dir, phantom, tmp_path, monkeypatch):
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    monkeypatch.chdir(tmp_path)
    kw = dict(sex="AM", position=(-10.0, 0.0, 0.0), direction="+x", phantom=phantom,
              phantom_dir=phantom_dir, radius=3.0, histories=1000, verbose=False,
              boron_method="scaled")
    res = pk.simulate_bnct_mrcp(FakeSpectrum(), **kw)
    assert res.source_kind == "spectrum" and not res.cached
    assert set(res.organ_dose) == set(pk.BNCT_COMPONENTS)
    assert res.organ_dose["boron"][1000][0] == pytest.approx(3.0e-17, rel=1e-9)    # per ppm (ref 1 ppm)
    proto = pk.bnct_protocol(blood_ppm=25.0)
    df = res.table(proto)
    assert list(df["organ_id"]) == [1001, 1000] or set(df["organ_id"]) == {1000, 1001}
    liver = df[df["organ"] == "liver"].iloc[0]
    rate = pk.PROTONS_PER_MA * 60
    assert liver["boron_Gy_per_min"] == pytest.approx(3.0e-17 * 25 * rate)
    expect = rate * (1.3 * 25 * 3e-17 + 3.2 * 2e-17 + 3.2 * 5e-17 + 6e-17)      # no "other"
    assert liver["weighted_GyEq_per_min"] == pytest.approx(expect)
    assert res.weighted_rate("liver", proto) == pytest.approx(expect)
    assert res.treatment_time(12.0, "liver", proto) == pytest.approx(12.0 / expect)
    t = res.tumor("liver", proto)
    assert t["weighted"]["boron"] == pytest.approx(3.8 * 3.5 * 25 * 3e-17 * rate)
    # doses for a given time
    d60 = res.table(proto, minutes=60.0)
    assert d60["weighted_GyEq"].max() == pytest.approx(60 * df["weighted_GyEq_per_min"].max())
    # maps
    v, x, y, labels = res.map("weighted", proto)
    assert v.shape == (len(y), len(x)) and v.max() > 0 and labels[0].startswith("x")
    ax = res.plot_organs(proto)
    assert ax.get_xlabel() == "Weighted dose rate (Gy-Eq/min)"
    res.organs[1000].name = "skin_head_sensitive(50-100)"       # figures: spaces; tables: the label
    ax = res.plot_organs(proto, minutes=30)
    assert ax.get_xlabel() == "Weighted dose after 30.0 min (Gy-Eq)"
    assert "skin head sensitive (50-100)" in [t.get_text() for t in ax.get_yticklabels()]
    assert "skin_head_sensitive(50-100)" in list(res.table(proto)["organ"])
    res.organs[1000].name = "liver"
    res.plot_map("weighted", proto)
    res.plot_map("boron", log=True)
    res.plot_slice(phantom, "y", 0.0, proto)
    assert "liver" in res.summary(proto)
    assert len(res.to_dataframe()) == 2
    # cached
    again = pk.simulate_bnct_mrcp(FakeSpectrum(), **kw)
    assert again.cached and again.folder == res.folder
    # inside the body -> error
    with pytest.raises(ValueError):
        pk.simulate_bnct_mrcp(FakeSpectrum(), **(kw | {"position": (0.0, 0.0, 0.0)}))


def test_dump_like_beam(phantom_dir, phantom, tmp_path, monkeypatch):
    """Anything with source(path, position=, direction=) plugs in as a dump."""
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    calls = {}

    class Dump:
        maxcas, maxbch, current_mA, bsa = 50000, 4, 1.0, "bsa_kansai"
        e = np.array([1e-3, 2e-3], np.float32)
        wt = np.ones(2, np.float32)

        def source(self, path, position=None, direction="+z"):
            calls.update(path=path, position=position, direction=direction)
            return "   s-type =  17\n     file =  x_dmp.out"

    res = pk.simulate_bnct_mrcp(Dump(), "AM", (-10.0, 0.0, 0.0), "+x", phantom=phantom,
                                phantom_dir=phantom_dir, folder=tmp_path / "d", verbose=False)
    assert res.source_kind == "dump" and res.label == "bsa_kansai"
    assert calls["position"] == (-10.0, 0.0, 0.0) and calls["direction"] == "+x"
    text = (tmp_path / "d" / "run.inp").read_text()
    assert "s-type =  17" in text and "maxcas   =      50000" in text


def test_dump_histories_limits_the_run(phantom_dir, phantom, tmp_path, monkeypatch):
    """histories= runs only the first protons of a dump; the input's maxcas x maxbch follow."""
    from test_dump import _dump

    monkeypatch.setenv("PHITSPATH", str(FAKE))
    kw = dict(phantom=phantom, phantom_dir=phantom_dir, verbose=False, allow_collision=True)
    pk.simulate_bnct_mrcp(_dump(), "AM", (-10.0, 0.0, 0.0), "+x", folder=tmp_path / "all", **kw)
    assert "maxbch   =          2" in (tmp_path / "all" / "run.inp").read_text()
    pk.simulate_bnct_mrcp(_dump(), "AM", (-10.0, 0.0, 0.0), "+x", histories=30,
                          folder=tmp_path / "few", **kw)
    text = (tmp_path / "few" / "run.inp").read_text()
    assert "maxcas   =         30" in text and "maxbch   =          1" in text
    shared = sorted((tmp_path / "_dumps").glob("*_dmp.out"))
    assert len(shared) == 2 and not (tmp_path / "few" / "source_dmp.out").exists()
    few = [f for f in (tmp_path / "_dumps").glob("*.out") if not f.stem.endswith("_dmp")
           and f"{30.0:.17E}" in f.read_text()]
    assert len(few) == 1 and few[0].stem in text
    # threads= adds $OMP and does not change the settings id (the finished run is reused)
    r = pk.simulate_bnct_mrcp(_dump(), "AM", (-10.0, 0.0, 0.0), "+x", histories=30, threads=4,
                              folder=tmp_path / "few", **kw)
    assert r.cached
    r = pk.simulate_bnct_mrcp(_dump(), "AM", (-10.0, 0.0, 0.0), "+x", histories=30, threads=4,
                              rerun=True, folder=tmp_path / "few", **kw)
    assert (tmp_path / "few" / "run.inp").read_text().startswith("$OMP = 4\n")


def test_dump_path_without_dump_support(monkeypatch, tmp_path):
    if hasattr(pk, "beam_dump"):
        pytest.skip("this phitskit has dump support")
    with pytest.raises(ImportError):
        pk.bnct_source(tmp_path / "x.npz", (0, 0, 0))


# --------------------------------------------------------------------------- tumor volumes
def test_tumor_sphere_volumes_and_fractions():
    t = pk.tumor_sphere((1.0, 2.0, 3.0), gtv_radius=1.0, ctv_margin=0.5, ptv_margin=0.25)
    assert t.radii == {"GTV": 1.0, "CTV": 1.5, "PTV": 1.75}
    assert t.volumes["GTV"] == pytest.approx(4 / 3 * math.pi)
    edges = t.grid(0.125)
    assert all(abs(0.5 * (e[0] + e[-1]) - c) < 1e-9 for e, c in zip(edges, t.center))
    assert edges[0][-1] - edges[0][0] >= 2 * 1.75
    f = t.fractions(edges, sub=4)
    dv = 0.125 ** 3
    for k in ("GTV", "CTV", "PTV"):
        assert f[k].sum() * dv == pytest.approx(t.volumes[k], rel=0.02)
    assert (f["GTV"] <= f["CTV"] + 1e-12).all() and (f["CTV"] <= f["PTV"] + 1e-12).all()
    coarse = pk.tumor_sphere((0, 0, 0), 10.0).grid(0.1)        # capped at 80 bins
    assert len(coarse[0]) == 81
    for bad in (dict(gtv_radius=0), dict(ctv_margin=-1), dict(center=(1, 2))):
        with pytest.raises(ValueError):
            pk.tumor_sphere(**{"center": (0, 0, 0), **bad})


def test_tumor_at_organ(phantom):
    t = pk.tumor_sphere.at(phantom, "liver", 0.5, offset=(0.0, 0.0, 0.5))
    assert t.center == pytest.approx((0.0, -1.25, -0.5))
    assert t.name == "tumor_liver"
    assert pk.aim_beam(phantom, t, "+x", gap=1.0, radius=5.0)[0] == pytest.approx(-5.0)


def test_mrcp_with_tumor(phantom_dir, phantom, tmp_path, monkeypatch):
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    tum = pk.tumor_sphere((0.0, 0.0, 0.0), gtv_radius=1.0, ctv_margin=0.5, ptv_margin=0.5)
    res = pk.simulate_bnct(FakeSpectrum(), phantom, direction="+x", tumor=tum, radius=3.0,
                           histories=1000, folder=tmp_path / "t", verbose=False,
                           tumor_resolution=0.2)
    assert res.position[0] < -4 and res.phantom_label == "MRCP-AM"
    text = (tmp_path / "t" / "run.inp").read_text()
    assert text.count("[ T-Deposit ]") == 20 and "run_boron_tumor.out" in text
    assert "run_boron_organs.out" in text
    om = res.organ_mesh                                     # tetrahedra split among the bins
    assert set(om.organ_ids()) == {1000, 1001}
    assert om.coverage(1000) == pytest.approx(1.0) and om.coverage(1001) == pytest.approx(1.0)
    assert om.total_volume[1000] == pytest.approx(phantom.mesh.volumes()[0])
    nb = len(res.tumor_edges[0]) - 1
    assert res.tumor_dose["photon"][0].shape == (nb, nb, nb)
    proto = pk.bnct_protocol()
    tt = res.target_table(proto).set_index("volume")
    assert list(tt.index) == ["GTV", "CTV", "PTV"]
    for v in ("GTV", "CTV", "PTV"):
        r = tt.loc[v]
        assert r["min_GyEq_per_min"] <= r["D95_GyEq_per_min"] <= r["D50_GyEq_per_min"] \
            <= r["D2_GyEq_per_min"] <= r["max_GyEq_per_min"]
        assert r["in_body"] == pytest.approx(1.0)
    # the weighted mean equals the sum of weighted component means
    g = tt.loc["GTV"]
    rbe = {"nitrogen": 3.2, "hydrogen": 3.2, "photon": 1.0}
    expect = 3.8 * g["boron_Gy_per_min"] + sum(rbe[c] * g[f"{c}_Gy_per_min"] for c in rbe)
    assert g["mean_GyEq_per_min"] == pytest.approx(expect, rel=1e-9)
    # boron at the tumor concentration: 25 ppm x 3.5
    d = res.tumor_dose["boron"][0]
    w = tum.fractions(res.tumor_edges)["GTV"]
    assert g["boron_Gy_per_min"] == pytest.approx((w * d).sum() / w.sum() * 87.5 * res.rate)
    t = res.prescription_time(20.0, proto, "GTV", "D90")
    assert t == pytest.approx(20.0 / g["D90_GyEq_per_min"])
    dose, frac = res.dvh(proto, "PTV", minutes=t)
    assert frac[-1] == pytest.approx(1.0) and np.all(np.diff(dose) <= 0)
    res.plot_dvh(proto, minutes=t)
    res.plot_map("weighted", proto, tumor=True)
    assert "GTV" in res.summary(proto)
    with pytest.raises(ValueError):
        res.prescription_time(20.0, proto, "GTV", "D33")


def test_include_other(tmp_path, phantom, monkeypatch):
    """The "other" dose is left out by default; switching it on needs no new PHITS run."""
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    tum = pk.tumor_sphere((0.0, 0.0, 0.0), gtv_radius=1.0, ctv_margin=0.5, ptv_margin=0.5)
    kw = dict(direction="+x", tumor=tum, radius=3.0, histories=1000, folder=tmp_path / "o",
              verbose=False)
    proto = pk.bnct_protocol()
    res = pk.simulate_bnct(FakeSpectrum(), phantom, **kw)
    assert not res.cached and not res.include_other
    assert res.counted_components == ("boron", "nitrogen", "hydrogen", "photon")
    on = pk.simulate_bnct(FakeSpectrum(), phantom, include_other=True, **kw)
    assert on.cached and on.include_other and on.counted_components == tuple(pk.BNCT_COMPONENTS)

    other = 4e-18 * res.rate                                 # Gy/min in the fake PHITS
    a, b = (r.table(proto).set_index("organ").loc["liver"] for r in (res, on))
    assert "other_Gy_per_min" not in a and b["other_Gy_per_min"] == pytest.approx(other)
    assert b["total_Gy_per_min"] - a["total_Gy_per_min"] == pytest.approx(other)
    assert b["weighted_GyEq_per_min"] - a["weighted_GyEq_per_min"] == pytest.approx(3.2 * other)
    assert (on.table().set_index("organ").loc["liver", "total_Gy_per_min"]
            - res.table().set_index("organ").loc["liver", "total_Gy_per_min"]
            == pytest.approx(other))
    assert "other" not in res.components("liver") and "other" in on.components("liver", proto)
    assert "other" not in res.per_source("liver", proto)["weighted"]

    # everything that sums the components follows: tumor, organ mesh, maps, times
    def values(r):
        tt = r.target_table(proto).set_index("volume")
        return [r.weighted_rate("liver", proto), tt.loc["GTV", "mean_GyEq_per_min"],
                tt.loc["GTV", "D90_GyEq_per_min"], r.organ_peak("liver", proto),
                r.map("weighted", proto)[0].max(), r.map("total", proto)[0].max(),
                1 / r.treatment_time(10.0, "liver", proto),
                1 / r.prescription_time(20.0, proto)]
    lo, hi = values(res), values(on)
    assert all(x < y for x, y in zip(lo, hi)), (lo, hi)
    assert "other_Gy_per_min" not in res.target_table(proto)
    legend = [[t.get_text() for t in r.plot_organs(proto).get_legend().get_texts()]
              for r in (res, on)]
    assert legend == [list(res.counted_components), list(on.counted_components)]
    assert "D_other |" not in res.report(proto, 10.0) and "D_other |" in on.report(proto, 10.0)
    assert "not included" in res.report(proto, 10.0)
    # the scored value stays available, and a finished result can be switched
    assert "other_Gy_per_proton" in res.to_dataframe() and res.map("other")[0].max() > 0
    res.include_other = True
    assert values(res) == pytest.approx(hi)


def test_voxel_phantom(tmp_path, monkeypatch):
    from test_voxel import INP as VINP, LAT

    d = tmp_path / "voxel"
    d.mkdir()
    (d / "male.inp").write_text(VINP)
    (d / "male-lattice.inp").write_text(LAT)
    (d / "tiny-lattice.inp").write_text(LAT)
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    vox = pk.load_voxel("AM", voxel_dir=d, cache=False, verbose=False)
    pos = pk.aim_beam(vox, "liver", "+x", gap=1.0, radius=3.0)
    assert pos[0] == pytest.approx(-2.0)                    # body voxels start at x = -1 cm
    tum = pk.tumor_sphere.at(vox, "liver", 0.4, 0.2, 0.1)
    res = pk.simulate_bnct(FakeSpectrum(), vox, direction="+x", tumor=tum, gap=1.0, radius=1.0,
                           histories=100, folder=tmp_path / "v", verbose=False)
    text = (tmp_path / "v" / "run.inp").read_text()
    assert "reg = 95 128" in text and "infl:{ICRP110-AM_B10.material}" in text
    assert " negs     =         -1" in text and text.count(" negs ") == 1
    mat = (tmp_path / "v" / "ICRP110-AM_B10.material").read_text()
    assert mat.count("5010") == 2
    assert set(res.organ_dose["photon"]) == {95, 128}
    assert res.phantom_label == "ICRP110-AM"
    assert len(res.table(pk.bnct_protocol())) == 2
    assert res.target_table(pk.bnct_protocol())["mean_GyEq_per_min"].notna().all()


def test_ornl_phantom(tmp_path, monkeypatch):
    from test_ornl import INP as OINP

    d = tmp_path / "ornl" / "AMALE"
    d.mkdir(parents=True)
    (d / "AMALE_phits.inp").write_text(OINP)
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    orn = pk.load_ornl("AMALE", ornl_dir=tmp_path / "ornl", resolution=1.0, cache=False,
                       verbose=False)
    res = pk.simulate_bnct(FakeSpectrum(), orn, (0.0, -20.0, 10.0), "+y", radius=2.0,
                           boron_method="scaled",
                           histories=100, folder=tmp_path / "o", verbose=False)
    text = (tmp_path / "o" / "run.inp").read_text()
    assert "infl:{ORNL-AMALE_B10.material}" in text and "axis = yz" in text
    mat = (tmp_path / "o" / "ORNL-AMALE_B10.material").read_text()
    assert mat.count("5010") == 3                         # tissue, lung, skeleton; not air/source
    assert set(res.organ_dose["photon"]) == set(orn.organs)
    assert res.phantom_label == "ORNL-AMALE"


@pytest.mark.parametrize("name", ["kansai", "R-0223"])
def test_both_bsas(name, phantom_dir, phantom, tmp_path, monkeypatch):
    """Both BSA models run end to end: simulate_bsa (stand-in), then the phantom run."""
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    monkeypatch.chdir(tmp_path)
    bsa = pk.load_bsa(name)
    res = pk.simulate_bnct(bsa, phantom, (-12.0, 0.0, 0.0), "+x", histories=100,
                           bsa_kwargs={"histories": 1000, "variance_reduction": "importance"},
                           verbose=False)
    text = (res.folder / "run.inp").read_text()
    r = float(re.search(r"r0 =  (\S+)", text).group(1))
    assert r == pytest.approx(bsa.model().port_radius)
    assert res.label == {"kansai": "bsa_kansai"}.get(name, name) and res.current_mA == bsa.proton_current_mA


def test_messages_before_the_progress_bar_and_titles(phantom, tmp_path, monkeypatch, capsys):
    """The user sees what runs before PHITS starts; every figure of the result takes title=."""
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    monkeypatch.chdir(tmp_path)
    tum = pk.tumor_sphere((0.0, 0.0, 0.0), 1.0, 0.5, 0.5)
    kw = dict(position=(-12.0, 0.0, 0.0), direction="+x", histories=100, tumor=tum,
              bsa_kwargs={"histories": 1000, "variance_reduction": "importance"})
    res = pk.simulate_bnct(pk.load_bsa("kansai"), phantom, **kw)
    out = capsys.readouterr().out
    steps = ["Preparing the BNCT run", "PHITS simulates the BSA first", "Running PHITS: BSA",
             "Running PHITS: spectrum beam"]
    assert [out.index(s) for s in steps] == sorted(out.index(s) for s in steps)
    pk.simulate_bnct(pk.load_bsa("kansai"), phantom, verbose=False, **kw)
    assert capsys.readouterr().out == ""
    pr = pk.bnct_protocol()
    for draw in (res.plot_dvh, res.plot_organs, res.plot_organ_dvh,
                 lambda _, **k: res.plot_map(protocol=pr, **k),
                 lambda _, **k: res.plot_slice(**k)):
        for title, want in ((False, ""), ("mine", "mine")):
            assert draw(pr, title=title).get_title() == want
        assert draw(pr, title=True).get_title()
        matplotlib.pyplot.close("all")


@pytest.mark.parametrize("angle,tilt,vec", [
    (0, 0, (0, 1, 0)), (90, 0, (-1, 0, 0)), (180, 0, (0, -1, 0)), (270, 0, (1, 0, 0)),
    (-90, 0, (1, 0, 0)), (0, 90, (0, 0, -1)), (0, -90, (0, 0, 1)),
    (45, 0, (-0.5 ** 0.5, 0.5 ** 0.5, 0)), (30, 30, (-0.75 ** 0.5 / 2, 0.75, -0.5)),
])
def test_beam_direction(angle, tilt, vec):
    v = pk.beam_direction(angle, tilt)
    assert v == pytest.approx(vec, abs=1e-12) and np.linalg.norm(v) == pytest.approx(1.0)
    a, t = pk.beam_angles(v)
    assert t == pytest.approx(tilt)
    if abs(tilt) != 90:
        assert a == pytest.approx(angle % 360)


def test_beam_angles_of_axis_names():
    assert pk.beam_angles("+y") == (0.0, 0.0)
    assert pk.beam_angles("-x") == (90.0, 0.0)
    assert pk.beam_angles("+x") == (270.0, 0.0)
    assert pk.beam_angles("-z") == (0.0, 90.0)


def test_oblique_map_plane():
    from phitskit.bnct_dose import _map_plane
    assert _map_plane("+x", "auto") == "xz" and _map_plane("+y", "auto") == "yz"
    assert _map_plane(pk.beam_direction(30), "auto") == "xy"       # in the axial plane
    assert _map_plane((1.0, 0.0, 0.3), "auto") == "xz"
    assert _map_plane(pk.beam_direction(30), "yz") == "yz"


def test_aim_beam_with_angle(phantom):
    a = pk.aim_beam(phantom, "liver", angle=270, gap=2.0, radius=5.0)   # from the right = +x
    b = pk.aim_beam(phantom, "liver", "+x", gap=2.0, radius=5.0)
    assert a == pytest.approx(b)
    c = pk.aim_beam(phantom, (0.0, 0.0, 0.0), angle=300, gap=1.0, radius=5.0)
    d = pk.beam_direction(300)
    assert np.cross(c, d) == pytest.approx(np.zeros(3), abs=1e-9)    # axis through the point
    assert c @ d < 0                                                 # port upstream


def test_simulate_bnct_angle(phantom, tmp_path, monkeypatch):
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    tum = pk.tumor_sphere((0.0, 0.0, 0.0), gtv_radius=1.0, ctv_margin=0.5, ptv_margin=0.5)
    res = pk.simulate_bnct(FakeSpectrum(), phantom, angle=240, tumor=tum, radius=3.0,
                           histories=1000, folder=tmp_path / "a", verbose=False)
    d = pk.beam_direction(240)
    assert res.angle == 240 and res.tilt == 0 and np.asarray(res.direction) == pytest.approx(d)
    assert np.cross(res.position, d) == pytest.approx(np.zeros(3), abs=1e-6)
    text = (tmp_path / "a" / "run.inp").read_text()
    assert "axis = xy" in text
    tr = re.search(r"trcl =  (.+)", text).group(1).split()
    assert [float(x) for x in tr[9:12]] == pytest.approx(d)
    assert "angle 240 deg, tilt 0 deg" in res.summary()
    # tilt only: angle 0, a non-coplanar beam
    res2 = pk.simulate_bnct(FakeSpectrum(), phantom, tilt=20, tumor=tum, radius=3.0,
                            histories=1000, folder=tmp_path / "b", verbose=False)
    assert np.asarray(res2.direction) == pytest.approx(pk.beam_direction(0, 20))


def test_outfield_keep(phantom_dir, phantom, tmp_path, monkeypatch):
    """outfield_keep plays Russian roulette with the out-of-field dump particles."""
    from test_dump import _dump

    monkeypatch.setenv("PHITSPATH", str(FAKE))
    d = _dump(n=2000)
    d.port_radius = 3.0
    kw = dict(phantom=phantom, phantom_dir=phantom_dir, verbose=False, allow_collision=True)
    pk.simulate_bnct_mrcp(d, "AM", (-10.0, 0.0, 0.0), "+x", folder=tmp_path / "all", **kw)
    r = pk.simulate_bnct_mrcp(d, "AM", (-10.0, 0.0, 0.0), "+x", outfield_keep=0.2,
                              folder=tmp_path / "rr", **kw)
    assert not r.cached
    sizes = sorted(f.stat().st_size for f in (tmp_path / "_dumps").glob("*_dmp.out"))
    assert len(sizes) == 2 and sizes[0] < 0.75 * sizes[1]


def test_fast_dump_reading_on_threads(phantom_dir, phantom, tmp_path, monkeypatch):
    """threads > 1 reads the dump with idmpomp = 1 unless reproducible=True."""
    from test_dump import _dump

    monkeypatch.setenv("PHITSPATH", str(FAKE))
    kw = dict(phantom=phantom, phantom_dir=phantom_dir, verbose=False, allow_collision=True,
              rerun=True)
    for threads, rep, fast in ((1, False, False), (4, False, True), (4, True, False)):
        f = tmp_path / f"t{threads}{rep}"
        pk.simulate_bnct_mrcp(_dump(), "AM", (-10.0, 0.0, 0.0), "+x", threads=threads,
                              reproducible=rep, folder=f, **kw)
        assert ("idmpomp =   1" in (f / "run.inp").read_text()) == fast


def test_mrcp_without_loaded_phantom(phantom_dir, tmp_path, monkeypatch):
    """simulate_bnct_mrcp without phantom= reads the mesh once for the beam-path cut."""
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    res = pk.simulate_bnct_mrcp(FakeSpectrum(), "AM", (-40.0, 0.0, 0.0), "+x",
                                phantom_dir=phantom_dir, radius=3.0, histories=1000,
                                folder=tmp_path / "nomesh", verbose=False)
    assert set(res.organ_dose) == set(pk.BNCT_COMPONENTS)
    assert "beam path cut" in (res.folder / "run.inp").read_text()


def test_organ_mesh_cache_keyed_by_phantom(tmp_path):
    from phitskit.organ_mesh import organ_mesh_fractions
    a, b = pk.load_ornl("AGE05", verbose=False), pk.load_ornl("AGE10", verbose=False)
    edges = [np.linspace(-6, 6, 7), np.linspace(-6, 6, 7), np.linspace(40, 52, 7)]
    cache = tmp_path / "fr.npz"
    ra = organ_mesh_fractions(a, edges, cache=cache)
    rb = organ_mesh_fractions(b, edges, cache=cache)
    fresh = organ_mesh_fractions(b, edges)
    assert np.array_equal(rb[2], fresh[2]) and rb[3] == fresh[3]
    assert ra[3] != rb[3]


def test_zero_dose_bins_stay_in_the_target(phantom_dir, phantom, tmp_path, monkeypatch):
    """A tumor-mesh bin inside the body that scored no dose (few histories) stays in the
    target volume with dose 0, so D90 and the mean are not biased upward."""
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    tum = pk.tumor_sphere((0.0, 0.0, 0.0), gtv_radius=1.0, ctv_margin=0.5, ptv_margin=0.5)
    res = pk.simulate_bnct(FakeSpectrum(), phantom, direction="+x", tumor=tum, radius=3.0,
                           histories=1000, folder=tmp_path / "z", verbose=False,
                           tumor_resolution=0.2)
    proto = pk.bnct_protocol()
    before = res.target_table(proto).set_index("volume").loc["GTV"]
    w = tum.fractions(res.tumor_edges)["GTV"]
    hole = np.zeros(w.shape, bool)
    hole[w > 0] = np.arange((w > 0).sum()) % 4 == 0           # a quarter of the GTV bins
    for c in pk.BNCT_COMPONENTS:
        v, e = res.tumor_dose[c]
        res.tumor_dose[c] = (np.where(hole, 0.0, v), e)
    after = res.target_table(proto).set_index("volume").loc["GTV"]
    assert after["in_body"] == pytest.approx(before["in_body"]) == pytest.approx(1.0)
    assert after["min_GyEq_per_min"] == 0.0
    assert after["mean_GyEq_per_min"] < 0.9 * before["mean_GyEq_per_min"]
    assert after["D90_GyEq_per_min"] < before["D90_GyEq_per_min"]


def test_points_in_body_voxel_and_mesh(phantom):
    from phitskit.bnct_dose import _points_in_body
    orn = pk.load_ornl("AGE05", verbose=False)
    edges = [np.linspace(-20, 20, 41), np.linspace(-1, 1, 3), np.linspace(40, 42, 3)]
    occ = _points_in_body(orn, edges)
    assert occ.shape == (40, 2, 2) and occ[20].all() and not occ[0].any()
    lo, hi = phantom.mesh.bounds
    c = 0.5 * (lo + hi)
    edges = [np.array([c[k] - 0.05, c[k] + 0.05]) for k in range(3)]
    far = [e + 1000.0 for e in edges]
    assert _points_in_body(phantom, far).sum() == 0
    assert _points_in_body(phantom, edges).shape == (1, 1, 1)
