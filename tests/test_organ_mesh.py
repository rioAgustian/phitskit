"""Organ dose mesh (organ peak doses and DVHs), the IsoE label and the BNCT dose report, with
the stand-in PHITS (tests/fake_phits)."""
import json

import matplotlib
import numpy as np
import pytest

import phitskit as pk
from phitskit.organ_mesh import dose_at_fraction, dose_at_volume, organ_mesh_fractions
from test_bnct_dose import FAKE, FakeSpectrum
from test_voxel import INP as VINP, LAT

matplotlib.use("Agg")


@pytest.fixture
def vox(tmp_path, monkeypatch):
    d = tmp_path / "voxel"
    d.mkdir()
    (d / "male.inp").write_text(VINP)
    (d / "male-lattice.inp").write_text(LAT)
    (d / "tiny-lattice.inp").write_text(LAT)
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    return pk.load_voxel("AM", voxel_dir=d, cache=False, verbose=False)


def test_grid_is_clipped_and_capped():
    e = pk.organ_mesh_grid([[-10, -5, -20], [10, 5, 20]], (0, 0, 0), size=24.0, resolution=0.5)
    assert [len(x) - 1 for x in e] == [40, 20, 48]
    assert e[0][0] == -10 and e[1][-1] == 5 and e[2][0] == -12
    big = pk.organ_mesh_grid([[-100] * 3, [100] * 3], (0, 0, 0), size=60.0, resolution=0.5)
    assert all(len(x) - 1 == 80 for x in big)            # capped: bins grow to 0.75 cm
    with pytest.raises(ValueError):
        pk.organ_mesh_grid([[0] * 3, [1] * 3], (50, 50, 50), size=4.0)


def test_fractions_of_voxels(vox, tmp_path):
    e = pk.organ_mesh_grid([[-2, -1.5, -2], [2, 1.5, 2]], (0, 0, 0), resolution=0.5)
    oid, b, v, tot = organ_mesh_fractions(vox, e, cache=tmp_path / "f.npz")
    assert tot == pytest.approx({95: 8.0, 128: 4.0})        # 4 and 2 voxels of 2 cm3
    assert v[oid == 95].sum() == pytest.approx(8.0) and v[oid == 128].sum() == pytest.approx(4.0)
    again = organ_mesh_fractions(vox, e, cache=tmp_path / "f.npz")    # from the cache
    np.testing.assert_array_equal(again[1], b)


def test_dose_volume_helpers():
    d = np.array([1.0, 2.0, 3.0, 4.0])
    v = np.array([1.0, 1.0, 1.0, 1.0])
    assert dose_at_volume(d, v, 1.0) == 4.0 and dose_at_volume(d, v, 2.0) == 3.0
    assert np.isnan(dose_at_volume(d, v, 10.0))
    assert dose_at_fraction(d, v, 0.5) == pytest.approx(3.0)


def test_voxel_run_with_organ_mesh(vox, tmp_path):
    tum = pk.tumor_sphere.at(vox, "liver", 0.4, 0.2, 0.1)
    res = pk.simulate_bnct(FakeSpectrum(), vox, direction="+x", tumor=tum, gap=1.0, radius=1.0,
                           histories=100, folder=tmp_path / "v", verbose=False,
                           organ_mesh_resolution=0.5)
    om = res.organ_mesh
    assert om is not None and set(om.organ_ids()) == {95, 128}
    assert om.coverage(95) == pytest.approx(1.0) and om.coverage(128) == pytest.approx(1.0)
    assert (tmp_path / "v" / "organ_mesh_fractions.npz").exists()
    proto = pk.bnct_protocol()
    tab = res.organ_dvh_table(proto).set_index("organ_id")
    r = tab.loc[95]
    assert r["mesh_cm3"] == pytest.approx(8.0)
    assert r["D98_GyEq_per_min"] <= r["D50_GyEq_per_min"] <= r["D2_GyEq_per_min"] \
        <= r["max_GyEq_per_min"]
    assert r["D1cc_GyEq_per_min"] <= r["D0.1cc_GyEq_per_min"] <= r["max_GyEq_per_min"]
    # the bin of the liver dose maximum: weighted with the liver factors by hand
    d, vol, _ = res._mesh_organ(95, proto)
    fac = proto.factors(vox.organs[95])
    i = om.bin[om.organ_id == 95]
    hand = sum(om.flat(c)[0][i] * fac[c] for c in res.counted_components) * res.rate
    assert d.max() == pytest.approx(hand.max())
    # doses after a time scale linearly
    t40 = res.organ_dvh_table(proto, minutes=40).set_index("organ_id")
    assert t40.loc[95, "max_GyEq"] == pytest.approx(40 * r["max_GyEq_per_min"])
    dose, frac = res.organ_dvh("liver", proto)
    assert frac[-1] == pytest.approx(1.0) and np.all(np.diff(dose) <= 0)
    _, cc = res.organ_dvh("liver", proto, absolute=True)
    assert cc[-1] == pytest.approx(8.0)
    assert res.organ_peak("liver", proto) == pytest.approx(r["max_GyEq_per_min"])
    assert res.organ_peak("liver", proto, metric="D1cc") == pytest.approx(r["D1cc_GyEq_per_min"])
    res.plot_organ_dvh(proto)
    res.plot_organ_dvh(proto, organs=["liver", 128], cumulative=False, minutes=30)
    ax = res.plot_organ_dvh(proto)                      # tumor run: GTV added by default
    assert "GTV (tumor)" in [t.get_text() for t in ax.get_legend().get_texts()]
    ax = res.plot_organ_dvh(proto, targets=("GTV", "CTV", "PTV"), cumulative=False)
    labels = [t.get_text() for t in ax.get_legend().get_texts()]
    assert {"GTV (tumor)", "CTV (tumor)", "PTV (tumor)"} <= set(labels)
    ax = res.plot_organ_dvh(proto, targets=None)
    assert not any("tumor" in t.get_text() for t in ax.get_legend().get_texts())
    with pytest.raises(ValueError):
        res.plot_organ_dvh(proto, targets="ITV")
    assert "organ dose mesh" in res.summary(proto)


def test_tolerance_uses_peak(vox, tmp_path):
    res = pk.simulate_bnct(FakeSpectrum(), vox, (-3.0, 0.0, 0.0), "+x", radius=1.0,
                           histories=100, folder=tmp_path / "p", verbose=False)
    assert res.organ_mesh is not None                    # auto: on the axis under the skin
    proto = pk.bnct_protocol()
    lim = pk.tolerance_limit("liver", r"liver", 10.0, "max", set="custom")
    chk = res.tolerance_check(proto, 1.0, limits=[lim])
    row = chk.iloc[0]
    assert row["basis"] == "mesh max" and row["status"] in ("ok", "near", "exceeded")
    peak = res.organ_peak("liver", proto)
    mean = res.weighted_rate("liver", proto)
    assert row["dose_GyEq"] == pytest.approx(max(peak, mean))
    t, worst = res.max_irradiation_time(proto, sets=None, limits=[lim])
    assert t == pytest.approx(10.0 / max(peak, mean))
    mean_lim = pk.tolerance_limit("liver", r"liver", 10.0, "mean", set="custom")
    assert res.tolerance_check(proto, 1.0, limits=[mean_lim]).iloc[0]["basis"] == "organ mean"


def test_old_runs_load_without_mesh(vox, tmp_path):
    kw = dict(position=(-3.0, 0.0, 0.0), direction="+x", radius=1.0, histories=100,
              folder=tmp_path / "old", verbose=False)
    old = pk.simulate_bnct(FakeSpectrum(), vox, organ_mesh=None, **kw)
    assert old.organ_mesh is None
    again = pk.simulate_bnct(FakeSpectrum(), vox, **kw)   # default "auto": reuses the old run
    assert again.cached and again.organ_mesh is None
    with pytest.raises(ValueError):
        again.organ_dvh_table(pk.bnct_protocol())
    new = pk.simulate_bnct(FakeSpectrum(), vox, rerun=True, **kw)
    assert not new.cached and new.organ_mesh is not None
    rec = json.loads((tmp_path / "old" / "phitskit_run.json").read_text())
    assert "organ_mesh" in rec["settings"]


def test_isoe_label_and_report(vox, tmp_path):
    p = pk.bnct_protocol()
    assert p.isoe_label(tumor=True) == ("Gy (IsoE; RBE_H = 3.2, RBE_N = 3.2, RBE_gamma = 1, "
                                        "CBE = 3.8)")
    assert "CBE = 1.3" in p.isoe_label() and "25 ppm" in p.describe()
    tum = pk.tumor_sphere.at(vox, "liver", 0.4, 0.2, 0.1)
    res = pk.simulate_bnct(FakeSpectrum(), vox, direction="+x", tumor=tum, gap=1.0, radius=1.0,
                           histories=100, folder=tmp_path / "r", verbose=False)
    text = res.report(p, path=tmp_path / "report.md")
    assert (tmp_path / "report.md").read_text(encoding="utf-8") == text
    assert "rates per minute" in text                    # no BNCT/TG-101 limit fits these organs
    for part in ("## 1. Irradiation set-up", "## 3. Tumor", "D98",
                 "## 4. Organs at risk", "D1cc", "## 5. Normal-tissue limits",
                 "## 6. Absorbed dose components", "## 7. Calculation", "PHITS",
                 "## 8. Uncertainty", "Gy (IsoE; RBE_H = 3.2"):
        assert part in text, part
    lim = pk.tolerance_limit("liver", r"liver", 10.0, "max", source="test", set="custom")
    limited = res.report(p, sets=None, limits=[lim])
    t, _ = res.max_irradiation_time(p, sets=None, limits=[lim])
    assert f"{t:.4g} min (first limit reached: liver max 10 Gy (IsoE), test)" in limited
    assert "Proton charge" in limited and "mesh max" in limited
    fixed = res.report(p, minutes=30.0)
    assert "| 30 min |" in fixed and "30 mA min" in fixed
    assert res.meta["seconds"] is not None
    # a run without the organ dose mesh falls back to organ means
    res2 = pk.simulate_bnct(FakeSpectrum(), vox, (-3.0, 0.0, 0.0), "+x", radius=1.0,
                            histories=100, folder=tmp_path / "m", verbose=False, organ_mesh=None)
    assert "organ means only" in res2.report(p, minutes=10.0)
