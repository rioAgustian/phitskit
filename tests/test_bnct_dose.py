"""BNCT organ dosimetry in MRCP phantoms: protocol weighting, sources, input and a full run with
the stand-in PHITS (tests/fake_phits). The dose values of the stand-in are arbitrary."""
import math
import re

import matplotlib
import numpy as np
import pytest

import phitskit as pk
from phitskit.bnct_dose import _add_boron, _rotation
from phitskit.organs import Organ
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
    """Stand-in for a BSAResult: two bins of neutrons, one of photons."""
    e_lo = np.array([1e-9, 1e-3])
    e_hi = np.array([1e-3, 1.0])
    neutron = np.array([2e-7, 1e-7])
    photon = np.array([0.0, 1e-8])
    current_mA = 1.0
    bsa = None


def test_protocol_lookup_and_factors():
    p = pk.BNCTProtocol(blood_ppm=20.0)
    skin = Organ(1, "Skin_head")
    mucosa = Organ(2, "Oral_mucosa_tongue")
    brain = Organ(3, "Brain")
    liver = Organ(4, "Liver")
    assert p.ppm(skin) == pytest.approx(30.0)               # group "skin": 1.5 x blood
    assert p.cbe_for(skin) == 2.5
    assert p.cbe_for(mucosa) == 4.9                         # part of the name
    assert p.cbe_for(brain) == 1.3                          # normal tissue default
    assert p.ppm(liver) == 20.0 and p.cbe_for(liver) == p.default_cbe
    f = p.factors(liver)
    assert f["boron"] == pytest.approx(1.3 * 20.0)
    assert f["hydrogen"] == f["other"] == f["nitrogen"] == 3.2 and f["photon"] == 1.0
    assert p.factors(tumour=True)["boron"] == pytest.approx(3.8 * 3.5 * 20.0)
    # an organ ID beats a group
    assert pk.BNCTProtocol(cbe={"brain/CNS": 1.35}).cbe_for(brain) == 1.35   # tissue group
    p2 = pk.BNCTProtocol(cbe={4: 4.25, "liver": 1.0})
    assert p2.cbe_for(liver) == 4.25
    with pytest.raises(ValueError):
        pk.BNCTProtocol(blood_ppm=-1)


def test_boron_added_to_every_material():
    out = _add_boron(MATERIAL, 2.0)
    assert out.count("5010") == 2
    assert "-2.000000e-06" in out
    with pytest.raises(ValueError):
        _add_boron("MAT[1]\n  1000  0.5\n", 1.0)            # atom fractions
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


def test_spectrum_source_normalisation():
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
              phantom_dir=phantom_dir, radius=3.0, histories=1000, verbose=False)
    res = pk.simulate_bnct_mrcp(FakeSpectrum(), **kw)
    assert res.source_kind == "spectrum" and not res.cached
    assert set(res.organ_dose) == set(pk.BNCT_COMPONENTS)
    assert res.organ_dose["boron"][1000][0] == pytest.approx(3.0e-17, rel=1e-9)    # per ppm (ref 1 ppm)
    proto = pk.BNCTProtocol(blood_ppm=25.0)
    df = res.table(proto)
    assert list(df["organ_id"]) == [1001, 1000] or set(df["organ_id"]) == {1000, 1001}
    liver = df[df["organ"] == "liver"].iloc[0]
    rate = pk.PROTONS_PER_MA * 60
    assert liver["boron_Gy_per_min"] == pytest.approx(3.0e-17 * 25 * rate)
    expect = rate * (1.3 * 25 * 3e-17 + 3.2 * 2e-17 + 3.2 * 5e-17 + 3.2 * 4e-18 + 6e-17)
    assert liver["weighted_GyEq_per_min"] == pytest.approx(expect)
    assert res.weighted_rate("liver", proto) == pytest.approx(expect)
    assert res.treatment_time(12.0, "liver", proto) == pytest.approx(12.0 / expect)
    t = res.tumour("liver", proto)
    assert t["weighted"]["boron"] == pytest.approx(3.8 * 3.5 * 25 * 3e-17 * rate)
    # doses for a given time
    d60 = res.table(proto, minutes=60.0)
    assert d60["weighted_GyEq"].max() == pytest.approx(60 * df["weighted_GyEq_per_min"].max())
    # maps
    v, x, y, labels = res.map("weighted", proto)
    assert v.shape == (len(y), len(x)) and v.max() > 0 and labels[0].startswith("x")
    res.plot_organs(proto)
    res.plot_map("weighted", proto)
    res.plot_map("boron", log=True)
    res.plot_slice(phantom, "y", 0.0, proto)
    assert "liver" in res.summary(proto)
    assert len(res.to_dataframe()) == 2
    # cached
    again = pk.simulate_bnct_mrcp(FakeSpectrum(), **kw)
    assert again.cached and again.folder == res.folder
    # inside the phantom box -> error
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


def test_dump_path_without_dump_support(monkeypatch, tmp_path):
    if hasattr(pk, "BeamDump"):
        pytest.skip("this phitskit has dump support")
    with pytest.raises(ImportError):
        pk.bnct_source(tmp_path / "x.npz", (0, 0, 0))
