"""Dump sources and weight windows in the phantom (no PHITS needed)."""
import numpy as np
import pytest

import phitskit as pk


def _dump(n=400, weight=2e-4):
    rng = np.random.default_rng(1)
    bsa = pk.load_bsa("kansai").model()
    f = lambda a: np.asarray(a, np.float32)
    return pk.beam_dump(
        kf=np.where(np.arange(n) % 4 == 0, 22, 2112).astype(np.int32), x=f(rng.uniform(-4, 4, n)),
        y=f(rng.uniform(-4, 4, n)), u=f(rng.uniform(-.3, .3, n)), v=f(rng.uniform(-.3, .3, n)),
        e=f(rng.uniform(1e-3, 5, n)), wt=f(np.full(n, weight)),
        cas=np.sort(rng.integers(1, 101, n)).astype(np.int32), batch=np.repeat([1, 2], n // 2).astype(np.int32),
        maxcas=100, maxbch=2, port_z=bsa.port_z, port_radius=bsa.port_radius, bsa="bsa_kansai")._sorted()


def test_npz_and_phits_round_trip(tmp_path):
    d = _dump()
    a = pk.beam_dump.load(d.save(tmp_path / "d.npz"))
    d.write_phits(tmp_path / "source")
    b = pk.beam_dump.read_phits(tmp_path / "source.out", pk.load_bsa("kansai"))
    for k in d._ARR:
        assert np.array_equal(getattr(d, k), getattr(a, k))
        assert np.array_equal(getattr(d, k), getattr(b, k))
    assert a.histories == b.histories == 200


def test_phantom_tallies_are_track_length_kerma(tmp_path):
    t = pk.write_dump_input(tmp_path / "run.inp", _dump(), phantom=pk.tissue_cylinder()).read_text()
    assert t.count("[ T-Track ]") == 4 and "T-Deposit" not in t
    assert "1 -4 )" in t and "-5 -6 )" in t
    assert "T-WWG" not in t and "infl:" not in t


def test_weight_windows_follow_the_dump_weights(tmp_path):
    ph = pk.tissue_cylinder()
    t = pk.write_dump_input(tmp_path / "g.inp", _dump(), phantom=ph, wwg_split=2,
                            variance_reduction="wwg-generate").read_text()
    assert t.count("[ T-WWG ]") == 2 and t.count("wwmax =  1.0000E-04") == 2
    assert t.rstrip().endswith("[ End ]")
    t = pk.write_dump_input(tmp_path / "r.inp", _dump(), phantom=ph,
                            variance_reduction="wwg").read_text()
    assert "infl:{wwg_neutron.out}" in t and "infl:{wwg_photon.out}" in t and "T-WWG" not in t


def test_weight_windows_need_a_phantom(tmp_path):
    with pytest.raises(ValueError, match="phantom"):
        pk.write_dump_input(tmp_path / "r.inp", _dump(), variance_reduction="wwg")
    with pytest.raises(ValueError, match="phantom"):
        pk.simulate_dump(_dump(), variance_reduction="wwg", folder=tmp_path)
    with pytest.raises(ValueError, match="variance_reduction"):
        pk.simulate_dump(_dump(), pk.tissue_cylinder(), variance_reduction="x", folder=tmp_path)


def test_spectrum_adds_up_to_the_group_fluxes():
    d = _dump()
    s = d.spectrum()
    for lo, hi in ((0, pk.bnct.THERMAL_MAX), (pk.bnct.THERMAL_MAX, pk.bnct.EPITHERMAL_MAX),
                   (pk.bnct.EPITHERMAL_MAX, np.inf)):
        m = (s.e_hi > lo) & (s.e_hi <= hi)
        assert s.flux[m].sum() == pytest.approx(d.flux(lo, hi)[0])
    one = d.spectrum(edges=[1e-10, 30.0])                       # one bin: same value and error
    assert (one.flux[0], one.err[0]) == pytest.approx(d.flux())
    assert (s.values(normalize=True) * np.log(s.e_hi / s.e_lo)).sum() == pytest.approx(1)
    assert len(s.to_dataframe()) == len(s.flux)
    assert d.spectrum("photon").flux.sum() == pytest.approx(d.flux(particle="photon")[0])


def test_spectrum_rejects_bad_bins():
    with pytest.raises(ValueError, match="edges"):
        _dump().spectrum(edges=[1.0, 0.5])
    with pytest.raises(ValueError, match="lethargy"):
        _dump().spectrum(edges=[0.0, 1.0]).values()


def test_plot_spectra_of_two_dumps():
    import matplotlib
    matplotlib.use("Agg")
    a, b = _dump(), _dump()
    b.bsa = "bsa_ardana_sardjono"
    ax = pk.plot_dump_spectra(a, b)
    assert [x.get_text() for x in ax.get_legend().get_texts()] == [
        "Kansai, neutron", "Ardana & Sardjono, neutron"]
    assert ax.get_xscale() == ax.get_yscale() == "log"
    assert len(a.plot_spectrum(photon=True).patches) == 2


def test_windows_act_on_fast_neutrons_only():
    from phitskit.dump import _fast_windows
    t = _fast_windows("1 1 1 (2.0E-01+c100)/c101 (3.0E-01+c102)/c103\n", 1e-4)
    assert t == "1 1 1 1.0000E-04 (3.0E-01+c102)/c103\n"
    with pytest.raises(ValueError, match="format"):
        _fast_windows("nothing", 1e-4)


def test_rebatch_only_changes_the_batch_labels():
    d = _dump()
    r = d.rebatch(20)
    assert (r.maxbch, r.maxcas, r.histories) == (20, 10, d.histories)
    hist = lambda b: (b.batch - 1) * b.maxcas + b.cas
    assert np.array_equal(hist(r), hist(d)) and r.cas.min() >= 1 and r.cas.max() <= 10
    assert np.array_equal(r.wt, d.wt) and np.array_equal(r.e, d.e)
    assert r.flux() == pytest.approx(d.flux())
    assert d.rebatch(2) is d                                        # already enough
    assert d.first(97).rebatch(20).histories == d.first(97).histories


def test_short_dump_run_has_batches(tmp_path, monkeypatch):
    """histories below one dump batch: PHITS still reports 10 times; the run is found again."""
    from pathlib import Path

    from phitskit.phits_io import _run_plan

    monkeypatch.setenv("PHITSPATH", str(Path(__file__).parent / "fake_phits"))
    d = _dump(4000)
    d.maxcas, d.maxbch = 2000, 1
    d.cas = (d.batch - 1) * 100 + d.cas
    d.batch = np.ones_like(d.batch)
    ph = pk.load_ornl("NEWB", resolution=1.0, cache=tmp_path / "c", verbose=False)
    kw = dict(position=(0, -40, 10), direction="+y", folder=tmp_path / "r", verbose=False,
              organ_mesh=None, allow_collision=True)
    res = pk.simulate_bnct(d, ph, **kw)
    assert _run_plan(tmp_path / "r" / "run.inp")[:2] == (200, 10)
    assert (res.meta["maxcas"], res.meta["maxbch"]) == (200, 10) and not res.cached
    assert pk.simulate_bnct(d, ph, **kw).cached


def test_first_keeps_the_first_protons():
    d = _dump()                                          # 2 batches of 100 protons
    one = d.first(150)                                   # whole batches, rounded up
    assert (one.maxcas, one.maxbch, one.histories) == (100, 2, 200)
    b1 = d.first(100)
    assert (b1.maxbch, b1.histories) == (1, 100) and set(b1.batch) == {1}
    part = d.first(30)                                   # less than a batch: exactly 30 protons
    assert (part.maxcas, part.maxbch, part.histories) == (30, 1, 30)
    keep = (d.batch == 1) & (d.cas <= 30)
    assert len(part) == keep.sum() and part.cas.max() <= 30
    np.testing.assert_array_equal(part.e, d.e[keep])
    assert d.first(10**9).histories == d.histories      # never more than the dump


def test_roulette_is_unbiased_and_keeps_the_field():
    """Out-of-field Russian roulette: every in-field particle kept, weight sums unbiased."""
    d = _dump(n=4000)
    r = np.hypot(d.x, d.y)
    out = r > 2.0
    sub = d.roulette(0.25, radius=2.0, seed=3)
    rs = np.hypot(sub.x, sub.y)
    assert (rs <= 2.0).sum() == (~out).sum()                       # the field is untouched
    assert 0.15 < (rs > 2.0).sum() / out.sum() < 0.35
    assert sub.wt[rs > 2.0] == pytest.approx(4 * 2e-4)
    assert sub.wt[rs > 2.0].sum() == pytest.approx(d.wt[out].sum(), rel=0.1)
    assert sub.histories == d.histories and sub.meta["roulette"]["keep"] == 0.25
    again = d.roulette(0.25, radius=2.0, seed=3)                  # repeatable
    assert np.array_equal(again.x, sub.x) and d.roulette(1.0) is d
    with pytest.raises(ValueError):
        d.roulette(0.0)


def test_write_phits_reuse(tmp_path):
    """reuse=True keeps dump files that already hold this dump and rewrites stale ones."""
    d = _dump()
    f = d.write_phits(tmp_path / "s", reuse=True)
    stamp = f.stat().st_mtime_ns
    import time
    time.sleep(0.01)
    assert d.write_phits(tmp_path / "s", reuse=True).stat().st_mtime_ns == stamp
    d.first(50).write_phits(tmp_path / "s", reuse=True)            # other dump: rewritten
    assert pk.beam_dump.read_phits(tmp_path / "s.out").histories == 50
    assert not list(tmp_path.glob("*.part"))


def test_scale_and_kansai_calibration(tmp_path):
    d = _dump()
    c = pk.DUMP_CALIBRATION["bsa_kansai"]
    s = d.calibrate(c)
    n, ph = d.kf == 2112, d.kf == 22
    fast, slow = n & (d.e >= c["neutron_split_MeV"]), n & (d.e < c["neutron_split_MeV"])
    assert np.allclose(s.wt[fast], d.wt[fast] * c["fast_neutron_factor"], rtol=1e-6)
    assert np.allclose(s.wt[ph], d.wt[ph] * c["photon_factor"], rtol=1e-6)
    assert np.allclose(s.wt[slow], d.wt[slow] * c["slow_neutron_factor"], rtol=1e-6)
    assert s.histories == d.histories and s.meta["calibration"]["photon_factor"] == c["photon_factor"]
    assert not np.array_equal(s.wt, d.wt) and "calibration" not in d.meta
    # load_bsa_dump applies it by default, calibrated=False gives the dump as saved
    d.save(tmp_path / "bsa_kansai.npz")
    a = pk.load_bsa_dump("kansai", path=tmp_path, download=False)
    b = pk.load_bsa_dump("kansai", path=tmp_path, download=False, calibrated=False)
    assert np.allclose(a.wt, s.wt) and np.array_equal(b.wt, d.wt)
