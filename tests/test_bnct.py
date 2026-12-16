"""Kansai BNCT beam shaping assembly: geometry, PHITS input rules and the one-call run."""
import re
from pathlib import Path

import numpy as np
import pytest

import phitskit as pk

FAKE = Path(__file__).parent / "fake_phits"


def _section(text, name):
    return text.split(f"[ {name} ]")[1].split("\n[")[0]


def test_dimensions_and_layer_order():
    bsa = pk.load_bsa("kansai")
    assert isinstance(bsa, pk.KansaiBSA)
    df = bsa.dimensions()
    assert set(df["status"]) <= {"published", "inferred", "estimated from IAEA Fig. X-1", "assumed"}
    assert df.set_index("parameter").loc["t_target", "status"] == "published"
    m = bsa.model()
    mats = [s.segments[0].material for s in m.slabs]
    # beam bore, Be, water, Pb, Fe, Al, CaF2, Al, Cd, Pb, collimator aperture (air)
    assert mats == ["void", "be", "water", "pb", "fe", "al", "caf2", "al", "cd", "pb", "air"]
    assert m.port_z == 0.0 and m.port_radius == 6.0
    assert abs(bsa.target_z + 68.65) < 1e-9
    ext = pk.KansaiBSA(collimator_extension=10).model()
    assert ext.port_z == 10.0 and ext.slabs[-1].segments[1].material == "lifpe"


@pytest.mark.parametrize("kw", [{}, {"collimator_extension": 5}, {"collimator_diameter": 15}])
def test_geometry_has_no_gaps_or_overlaps(kw):
    chk = pk.KansaiBSA(**kw).model().csg_check(step=1.0)
    assert chk["gaps"] == 0 and chk["overlaps"] == 0


def test_input_follows_phits_rules(tmp_path):
    inp = pk.write_bsa_input(tmp_path / "k.inp", pk.KansaiBSA())
    text = inp.read_text()
    for sec in ("Parameters", "Source", "Material", "Surface", "Cell", "T-Track"):
        assert f"[ {sec} ]" in text
    cell, surf = _section(text, "Cell"), _section(text, "Surface")
    assert "#" not in cell and "#" not in surf                      # no '#' at all
    assert not re.search(r"^\s*c\s", text, re.M)                    # no 'c' comments
    # cell numbers are unique
    nums = [int(l.split()[0]) for l in cell.strip().splitlines()]
    assert len(nums) == len(set(nums))
    # the source plane is not on any pz surface
    z0 = float(re.search(r"z0 =\s*(\S+)", text).group(1))
    planes = [float(l.split()[2]) for l in surf.strip().splitlines() if " pz " in l]
    assert min(abs(z0 - p) for p in planes) > 0.01
    # the x-z map covers the whole assembly
    m = pk.KansaiBSA().model()
    tr = text.split("[ T-Track ]")[2]
    get = lambda k: float(re.search(rf"{k}\s*=\s*(\S+)", tr).group(1))
    assert get("xmin") <= -m.radius and get("xmax") >= m.radius
    assert get("ymin") <= -m.radius and get("ymax") >= m.radius
    assert get("zmin") <= m.z_rear and get("zmax") >= m.z_front
    assert "@LEAD@" in text and "mt" in _section(text, "Material")


def test_explicit_materials(tmp_path):
    text = pk.write_bsa_input(tmp_path / "k.inp", predefined_materials=False).read_text()
    mat = _section(text, "Material")
    assert "@" not in mat and "Pb -1.0000000" in mat and "poly.20t" in mat
    gs = pk.write_bsa_input(tmp_path / "g.inp", mode="gshow").read_text()
    assert "icntl    =           7" in gs and "[ T-Gshow ]" in gs and "[ Importance ]" not in gs


def test_lif_pe_composition():
    m = pk.BSA_MATERIALS["lifpe"]
    assert abs(sum(f for _, f in m.composition) - 1) < 1e-9
    assert 1.3 < m.density < 1.45


def test_simulate_bsa_with_fake_phits(tmp_path, monkeypatch):
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    monkeypatch.chdir(tmp_path)
    r = pk.simulate_bsa(histories=1000, verbose=False)
    assert not r.cached and r.photon is not None and len(r.e_lo) == 130
    c = r.components
    assert c["epithermal"] > c["thermal"] > 0 and c["fast"] > 0
    ep, err = r.flux(0.5e-6, 1e-2, per_mA=False)
    assert ep == pytest.approx(np.sum(r.neutron * pk.bnct._bin_fraction(r.e_lo, r.e_hi, 0.5e-6, 1e-2)))
    assert r.flux(per_mA=True)[0] == pytest.approx(r.flux(per_mA=False)[0] * pk.PROTONS_PER_MA)
    again = pk.simulate_bsa(histories=1000, verbose=False)
    assert again.cached and again.folder == r.folder
    assert "epithermal flux" in r.summary()
    assert set(r.to_dataframe().columns) >= {"e_lower_MeV", "neutron_per_cm2_per_proton"}


def test_bin_fraction_is_lethargy_weighted():
    f = pk.bnct._bin_fraction(np.array([1e-3]), np.array([1e-1]), 1e-2, np.inf)
    assert f[0] == pytest.approx(0.5)
