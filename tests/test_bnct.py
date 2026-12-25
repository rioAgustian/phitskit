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
    assert isinstance(bsa, pk.kansai_bsa)
    df = bsa.dimensions()
    assert set(df["status"]) <= {"published", "inferred", "estimated from IAEA Fig. X-1", "assumed"}
    assert df.set_index("parameter").loc["t_target", "status"] == "published"
    m = bsa.model()
    mats = [s.segments[0].material for s in m.slabs]
    # beam bore, Be, water, Pb, Fe, Al, CaF2, Al, Cd, Pb, collimator aperture (air)
    assert mats == ["void", "Be", "water", "Pb", "Fe", "Al", "CaF2", "Al", "Cd", "Pb", "air"]
    assert m.port_z == 0.0 and m.port_radius == 6.0
    assert abs(bsa.target_z + 68.65) < 1e-9
    ext = pk.kansai_bsa(collimator_extension=10).model()
    assert ext.port_z == 10.0 and ext.slabs[-1].segments[1].material == "LiF-polyethylene"


@pytest.mark.parametrize("kw", [{}, {"collimator_extension": 5}, {"collimator_diameter": 15}])
def test_geometry_has_no_gaps_or_overlaps(kw):
    chk = pk.kansai_bsa(**kw).model().csg_check(step=1.0)
    assert chk["gaps"] == 0 and chk["overlaps"] == 0


def test_input_follows_phits_rules(tmp_path):
    inp = pk.write_bsa_input(tmp_path / "k.inp", pk.kansai_bsa())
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
    m = pk.kansai_bsa().model()
    tr = next(t for t in text.split("[ T-Track ]") if "_flux_xz.out" in t)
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
    m = pk.BSA_MATERIALS["LiF-polyethylene"]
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


def test_kerma_constant_uses_total_atoms_per_gram():
    # ICRU four-component tissue: n = 9.5806e22 atoms/g -> C = 1.602177e-10 * n * 1e-24
    assert pk.kerma_constant("tissue") == pytest.approx(1.5350e-11, rel=1e-3)
    assert set(pk.BEAM_LIMITS) == {"iaea2023", "tecdoc1223"}
    assert pk.BEAM_LIMITS["iaea2023"]["phi_epi"] == ("min", 5e8)


def test_criterion_tallies_and_weight_windows(tmp_path):
    text = pk.write_bsa_input(tmp_path / "k.inp", variance_reduction="wwg-generate").read_text()
    assert "negs" in text and "igamma" in text
    assert "[ T-Cross ]" in text and re.search(r"\b997\b.*113\.097", text)   # aperture area
    c = f"{pk.kerma_constant('tissue'):.6e}"
    assert re.search(rf"\(\s*{c}\s+\d+\s+1\s+-4\s*\)", text)                  # neutron kerma
    assert re.search(rf"\(\s*{c}\s+\d+\s+-5\s+-6\s*\)", text)                 # photon kerma
    assert "[ T-WWG ]" in text and "[ Importance ]" not in text
    use = pk.write_bsa_input(tmp_path / "w.inp", variance_reduction="wwg").read_text()
    assert "infl:{wwg.out}" in use and "[ T-WWG ]" not in use
    imp = pk.write_bsa_input(tmp_path / "i.inp", variance_reduction="importance").read_text()
    assert "[ Importance ]" in imp and "infl:" not in imp
    none = pk.write_bsa_input(tmp_path / "n.inp", variance_reduction="none").read_text()
    assert "[ Importance ]" not in none and "infl:" not in none
    with pytest.raises(ValueError):
        pk.write_bsa_input(tmp_path / "x.inp", variance_reduction="bogus")


def test_criteria_with_weight_window_run(tmp_path, monkeypatch):
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    monkeypatch.chdir(tmp_path)
    r = pk.simulate_bsa(histories=1000, verbose=False)
    assert r.variance_reduction == "wwg" and (r.folder / "wwg.out").exists()
    assert (r.folder / "wwg_generation" / "wwg.out").exists()
    q = r.beam_quality()
    assert q["J_phi"][0] == pytest.approx(0.8)
    assert q["th_epi"][0] == pytest.approx(0.01)
    df = r.criteria("iaea2023", k=2)
    assert list(df.columns) == ["criterion", "symbol", "value", "rel_err_%", "limit", "adjusted",
                                "pass"]
    assert list(df["symbol"]) == ["φ_epi", "φ_th/φ_epi", "J/φ", "D_f/φ", "D_γ/φ"]
    row = df.set_index("symbol").loc["J/φ"]
    assert row["pass"] and row["adjusted"] == pytest.approx(row["value"] * (1 - 2 * row["rel_err_%"] / 100))
    hard = dict(pk.BEAM_LIMITS["iaea2023"], J_phi=("min", 0.9))
    assert list(r.criteria(hard)["pass"]) == [True, True, False, True, True]
    text = r.summary()
    assert "IAEA" in text and "/cm²/s" in text and "J/φ" in text
    assert "cm2" not in text and "phi_" not in text and "/phi " not in text
    imp = pk.simulate_bsa(histories=1000, variance_reduction="importance", verbose=False)
    assert imp.folder != r.folder and not (imp.folder / "wwg_generation").exists()


def test_criteria_undetermined_when_nothing_was_counted(tmp_path, monkeypatch):
    """A gamma dose of exactly 0 in a short run is not a pass."""
    import math

    monkeypatch.setenv("PHITSPATH", str(FAKE))
    monkeypatch.chdir(tmp_path)
    r = pk.simulate_bsa(histories=1000, verbose=False)
    assert "all met" in r.summary() and all(p is True for p in r.criteria()["pass"])
    r.quantities["D_gamma"] = (0.0, 0.0)
    row = r.criteria().set_index("symbol").loc["D_γ/φ"]
    assert row["pass"] == "undetermined" and row["value"] == 0
    assert math.isnan(row["rel_err_%"]) and math.isnan(row["adjusted"])
    text = r.summary()
    assert "undetermined (nothing counted): D_γ/φ" in text and "all met" not in text
    r.quantities["J_epi"] = (1e-9, 0.1)                       # one failed, one undetermined
    assert "not met: J/φ; undetermined" in r.summary()
    r.quantities["phi_epi"] = (0.0, 0.0)                      # nothing at all: every ratio is nan
    assert set(r.criteria()["pass"]) == {"undetermined"} and r.summary()


def test_simulate_bsa_default_batches_and_old_runs(tmp_path, monkeypatch):
    """Many batches by default (the bar moves once per batch); 10-batch runs are still loaded."""
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    monkeypatch.chdir(tmp_path)
    kw = dict(histories=1_000_000, variance_reduction="none", verbose=False)
    old = pk.simulate_bsa(batches=10, **kw)
    r = pk.simulate_bsa(**kw)
    assert r.cached and r.folder == old.folder and r.histories == 1_000_000
    new = pk.simulate_bsa(rerun=True, **kw)
    text = new.input_file.read_text()
    assert not new.cached and new.folder != old.folder
    assert re.search(r"maxcas\s*=\s*10000\b", text) and re.search(r"maxbch\s*=\s*100\b", text)
    assert pk.simulate_bsa(**kw).folder == new.folder


# ---- R-0223 BSA
def test_r_0223_design_and_loading():
    b = pk.load_bsa("R-0223")
    assert isinstance(b, pk.r_0223_bsa) and b.design == "R-0223"
    assert b.reflector_radius == pytest.approx(24.15 + 34.89)
    assert b.port_z == pytest.approx(59.68 + 29.26 + 7.478 + 0.1329 + 2.962 + 22.8)
    custom = pk.r_0223_bsa.from_vars((59.42, 9.139, 10.98, 0.7256, 11.21, 18.77, 33.57,
                                             9.218, 28.15))
    assert custom.design == "custom" and custom.var_9 == 28.15
    lit = pk.r_0223_bsa(reflector_is_margin=False)
    assert lit.reflector_radius == 34.89 and lit.outer_radius == pytest.approx(34.89 + 7.598)
    m = b.model()
    assert m.surroundings == "void" and "air" not in m.materials_used()
    mats = {g.material for s in m.slabs for g in s.segments}
    assert {"Be", "Al", "LiF", "B4C", "Pb", "PbF2", "Bi"} <= mats
    seg = m.slabs[4].segments[0]                                     # Al moderator 2
    assert seg.tapered and seg.r_out == 24.15
    # the cone reaches the 5 cm aperture at the end of the LiF filter
    assert m.slabs[5].segments[0].r_hi == pytest.approx(5.0)
    with pytest.raises(ValueError):
        pk.r_0223_bsa(var_6=4.0)


@pytest.mark.parametrize("bsa", [pk.r_0223_bsa(), pk.r_0223_bsa(reflector_is_margin=False),
                                 pk.r_0223_bsa.from_vars("R-0223")])
def test_r_0223_geometry_has_no_gaps_or_overlaps(bsa):
    chk = bsa.model().csg_check(step=0.5)
    assert chk["gaps"] == 0 and chk["overlaps"] == 0


def test_r_0223_input(tmp_path):
    text = pk.write_bsa_input(tmp_path / "a.inp", pk.r_0223_bsa()).read_text()
    surf, cell = _section(text, "Surface"), _section(text, "Cell")
    kz = [l for l in surf.splitlines() if " kz " in l]
    assert len(kz) == 1                                              # one cone for both parts
    apex, t2, sheet = (float(v) for v in kz[0].split()[2:5])
    # the authors' formula: c15 = (c6 (c1+c2+c3) - c16 c1) / (c6 - c16)
    assert apex == pytest.approx((24.15 * 96.418 - 5 * 59.68) / 19.15, rel=1e-6)
    assert t2 == pytest.approx((19.15 / 36.738) ** 2, rel=1e-6) and sheet == -1
    assert "#" not in cell and "#" not in surf
    assert re.search(r"^\s*997\s+0\s", cell, re.M)                   # vacuum outside
    assert "lead fluoride" in _section(text, "Material")
    z0 = float(re.search(r"z0 =\s*(\S+)", text).group(1))
    planes = [float(l.split()[2]) for l in surf.strip().splitlines() if " pz " in l]
    assert min(abs(z0 - p) for p in planes) > 0.01


def test_r_0223_with_fake_phits(tmp_path, monkeypatch):
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    monkeypatch.chdir(tmp_path)
    r = pk.simulate_bsa(pk.load_bsa("R-0223"), histories=1000, verbose=False)
    assert "bsa_ardana_sardjono" in str(r.folder)
    assert "R-0223" in r.summary()
    assert len(r.criteria()) == 5


def test_r_0223_only_r0223_and_plain_dimensions():
    assert list(pk.r_0223_bsa.DESIGNS) == ["R-0223"]
    assert pk.load_bsa("R-0223").design == "R-0223"
    with pytest.raises(ValueError):
        pk.load_bsa("S1-0307")
    for other in ("ompu", "kbmc", "ardana", "R-0231"):
        with pytest.raises(ValueError, match="R-0223"):
            pk.load_bsa(other)
    assert pk.load_bsa("Ardana_Sardjono").design == pk.load_bsa("r_0223").design == "R-0223"
    with pytest.raises(ValueError):
        pk.r_0223_bsa.from_vars("S1-0307")
    df = pk.load_bsa("R-0223").dimensions()
    assert "status" not in df.columns and "design" not in set(df["parameter"])


def test_r_0223_old_names_and_run_keys(tmp_path):
    assert pk.ardana_sardjono_bsa is pk.ArdanaSardjonoBSA is pk.r_0223_bsa
    old, new = pk.load_bsa("ardana-sardjono"), pk.load_bsa("R-0223")
    assert old == new and list(pk.BSA_MODELS) == ["kansai", "R-0223"]
    # shown names say R-0223 only
    for text in (new.model().name, new.summary(), repr(new)):
        assert "R-0223" in text and "ardana" not in text.lower()
    custom = pk.r_0223_bsa.from_vars(pk.r_0223_bsa.DESIGNS["R-0223"]).model()
    assert custom.name == "R-0223 layout (custom), phitskit model"
    # the PHITS title and the run name key finished runs: they must not change
    title = "Optimised Ardana & Sardjono BSA (R-0223), phitskit model (phitskit BSA)"
    assert title in pk.write_bsa_input(tmp_path / "a.inp", new).read_text()
    assert new.RUN_NAME == "bsa_ardana_sardjono"


def test_bsa_plot_labels_and_setup_hints():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    bsa = pk.load_bsa("R-0223")
    ax = bsa.plot()
    labels = [t.get_text() for t in ax.get_legend().get_texts()]
    assert "Lead fluoride" in labels and not any("_" in s for s in labels)
    port = next(t for t in ax.texts if t.get_text() == "Beam port")
    assert port.get_position()[1] < ax.get_ylim()[1]          # stays inside the axes
    plt.close("all")
    with pytest.raises(TypeError, match="beam_setup"):
        bsa.plot(views=("axial",))
    with pytest.raises(TypeError, match="beam_setup"):
        bsa.plot_3d(show_bsa=True)
    mats = bsa.materials()
    assert {"Pb", "PbF2", "Al"} <= set(mats["key"])
