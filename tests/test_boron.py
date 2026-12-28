"""Explicit 10B concentrations (boron_method="explicit"): materials, GTV region, normalization."""
import warnings

import numpy as np
import pytest

import phitskit as pk
from phitskit.boron import boron_loading
from phitskit.bnct_dose import _material_blocks, _spec
from phitskit.csg import parse_csg_input
from test_bnct_dose import FAKE, FakeSpectrum, phantom, phantom_dir  # noqa: F401


@pytest.fixture(scope="module")
def ornl():
    return pk.load_ornl("AMALE", resolution=0.5, cache=False, verbose=False)


@pytest.fixture
def fake(monkeypatch, tmp_path):
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    monkeypatch.chdir(tmp_path)


def _b10(text):
    """{material: ppm of 10B}"""
    out = {}
    for num, _, block, _ in _material_blocks(text):
        for l in block:
            t = l.split("$")[0].split()
            if "5010" in t:
                out[num] = -float(t[t.index("5010") + 1]) * 1e6
    return out


PROTO = pk.bnct_protocol(blood_ppm=20.0, tumor_to_blood=4.0, tissue_to_blood={"skin": 1.5})


def test_ornl_geometry_is_a_partition(ornl, tmp_path):
    """The GTV crosses brain, skull and scalp: every point stays in exactly one cell, in the
    tissue it had, and the GTV cells fill the sphere."""
    c = np.asarray(pk.organ_centroid(ornl, "brain")) + [4.3, 4.5, -1.5]
    tum = pk.tumor_sphere(tuple(c), 2.2, 0.0, 0.0)
    load = boron_loading.build(_spec(ornl), PROTO, tum)
    inp = pk.write_bnct_input(tmp_path / "run.inp", "   s-type = 1", ornl, tumor=tum, loading=load)
    text = inp.read_text().replace("infl:{ORNL-AMALE_B10.material}",
                                   (tmp_path / "ORNL-AMALE_B10.material").read_text())
    inp.write_text(text)
    new, old = parse_csg_input(inp)["model"], ornl.model
    rng = np.random.default_rng(0)
    pts = np.concatenate([c + rng.uniform(-4, 4, (60000, 3)),
                          rng.uniform([-25, -15, -85], [25, 15, 95], (60000, 3))])
    a, b = old.evaluate(*pts.T), new.evaluate(*pts.T)
    r = np.linalg.norm(pts - c, axis=1)
    count = sum(m.astype(int) for m in b.values())
    assert np.array_equal(count, sum(m.astype(int) for m in a.values()))
    hosts = {t: h for t, h, _ in load.tumor_cells}
    assert len(hosts) >= 2                                    # really crosses tissues
    for t, h in hosts.items():
        assert np.array_equal(b[t], a[h] & (r < 2.2)) and b[t].any()
        assert np.array_equal(b[h], a[h] & (r >= 2.2))
        assert new.cells[t].density == old.cells[h].density
    for n in set(a) - set(hosts.values()):
        assert np.array_equal(a[n], b[n])
    # concentrations: 80 ppm in the GTV, 30 in the skin, 20 elsewhere
    ppm = _b10(text.split("[ Transform ]")[0])
    for t in hosts:
        assert ppm[new.cells[t].material] == pytest.approx(80.0)
    skin = ornl.find("skin")[0]
    assert ppm[new.cells[skin].material] == pytest.approx(30.0)
    assert ppm[new.cells[17].material] == pytest.approx(20.0)
    vol = parse_csg_input(inp)["volumes"]
    assert all(vol[t] == pytest.approx(v, rel=1e-4) for t, _, v in load.tumor_cells)
    assert sum(v for *_, v in load.tumor_cells) <= 4 / 3 * np.pi * 2.2 ** 3 * 1.0001


def test_mesh_ppm_and_organ_doses(ornl):
    tum = pk.tumor_sphere.at(ornl, "brain", 1.0, 0.0, 0.0)
    load = boron_loading.build(_spec(ornl), pk.bnct_protocol(blood_ppm=20.0, tissue_to_blood={}), tum)
    edges = tum.grid(0.25)
    p = load.mesh_ppm(edges)
    mid = tuple(n // 2 for n in p.shape)
    assert p[mid] == pytest.approx(70.0) and p[0, 0, 0] == pytest.approx(20.0)
    dv = np.prod([e[1] - e[0] for e in edges])
    assert load.gtv_fraction(edges).sum() * dv == pytest.approx(4 / 3 * np.pi, rel=0.01)
    # a uniform flux: every region scores 1e-17 Gy per ppm -> the organ mean is the same
    (cell, host, vol), = load.tumor_cells
    v = load.volumes[host]
    raw = {c: {host: (20e-17 * (1 - vol / v), 0.01), cell: (70e-17, 0.02)} for c in ["boron"]}
    organ, gtv = load.organ_doses(raw)
    assert organ["boron"][host][0] == pytest.approx(1e-17)
    assert gtv["boron"] == (pytest.approx(1e-17), pytest.approx(0.02))


def test_simulate_explicit_ornl(ornl, fake):
    tum = pk.tumor_sphere.at(ornl, "brain", 1.0, 0.0, 0.0)
    kw = dict(tumor=tum, tilt=90, radius=5.0, histories=1000, verbose=False)
    ref = pk.simulate_bnct(FakeSpectrum(), ornl, boron_method="scaled", **kw)
    assert ref.boron_method == "scaled"
    with pytest.raises(ValueError, match="scaled"):
        pk.simulate_bnct(FakeSpectrum(), ornl, boron_method="real", **kw)
    res = pk.simulate_bnct(FakeSpectrum(), ornl, boron_method="explicit", protocol=PROTO, **kw)
    assert res.boron_method == "explicit" and res.folder != ref.folder
    assert set(res.organ_dose["boron"]) == set(ref.organ_dose["boron"])
    # the stand-in ignores the materials, so the tallies equal the reference; per ppm they
    # are divided by the local concentration
    ratio = ref.tumor_dose["boron"][0] / res.tumor_dose["boron"][0]
    assert ratio.max() == pytest.approx(80.0) and ratio.min() == pytest.approx(20.0)
    m = ref.maps["boron"].values / res.maps["boron"].values
    assert 20.0 <= m.min() and 20.0 < m.max() <= 80.0
    j, i = np.unravel_index(np.argmax(m), m.shape)
    mp = res.maps["boron"]
    for lab, v in ((mp.xlabel, mp.x[i]), (mp.ylabel, mp.y[j])):       # the maximum is at the GTV
        assert abs(v - tum.center["xyz".index(lab.strip()[0])]) < 1.0
    assert res.organ_mesh.dose["photon"][0] == pytest.approx(ref.organ_mesh.dose["photon"][0])
    assert "explicit" in res.report(PROTO, minutes=10) and "80 ppm" in res.report(PROTO, minutes=10)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        res.table(PROTO)
        res.target_table(pk.bnct_protocol(blood_ppm=20.0, tumor_to_blood=4.0, cbe_tumor=3.0))
    with pytest.warns(UserWarning, match="explicit 10B"):
        res.target_table(pk.bnct_protocol(blood_ppm=30.0))
    # cached per set of concentrations
    assert pk.simulate_bnct(FakeSpectrum(), ornl, boron_method="explicit", protocol=PROTO,
                            **kw).cached
    other = pk.simulate_bnct(FakeSpectrum(), ornl, boron_method="explicit",
                             protocol=pk.bnct_protocol(blood_ppm=30.0), **kw)
    assert not other.cached and other.folder != res.folder
    with pytest.raises(ValueError, match="outside the body"):
        boron_loading.build(_spec(ornl), PROTO, pk.tumor_sphere((0.0, -60.0, 0.0), 1.0))


def test_simulate_explicit_mrcp(phantom, phantom_dir, fake):  # noqa: F811
    liver = phantom.organs[phantom.find("liver")[0]]
    c = pk.organ_centroid(phantom, "liver")
    tum = pk.tumor_sphere(tuple(c), 0.1, 0.0, 0.0)
    kw = dict(sex="AM", position=(-10.0, 0.0, 0.0), direction="+x", phantom=phantom, tumor=tum,
              phantom_dir=phantom_dir, radius=3.0, histories=1000, verbose=False)
    res = pk.simulate_bnct_mrcp(FakeSpectrum(), boron_method="explicit", protocol=PROTO, **kw)
    text = (res.folder / "run.inp").read_text()
    cell = text.split("[ Cell ]")[1]
    assert "-10 11 7001 " in cell and "#2 #99000" in cell and "7001    s " in text
    gtv = next(l for l in cell.splitlines() if l.startswith("99000")).split()
    ppm = _b10((res.folder / "MRCP-AM_B10.material").read_text())
    assert ppm[int(gtv[1])] == pytest.approx(80.0)
    assert float(gtv[2]) == pytest.approx(-liver.density)
    assert res.tumor_region["boron"][0] > 0 and set(res.organ_dose["boron"]) >= {liver.id}


def test_voxel_not_supported():
    class V:
        kind = "voxel"
    with pytest.raises(NotImplementedError, match="scaled"):
        boron_loading.build(V(), PROTO)


def test_default_method(ornl, phantom, phantom_dir, fake, tmp_path):  # noqa: F811
    """None = explicit with the default protocol; an old scaled run in folder= is kept."""
    tum = pk.tumor_sphere.at(ornl, "brain", 1.0, 0.0, 0.0)
    kw = dict(tumor=tum, tilt=90, radius=5.0, histories=1000, verbose=False)
    res = pk.simulate_bnct(FakeSpectrum(), ornl, **kw)
    assert res.boron_method == "explicit" and res.boron.tumor_ppm == pytest.approx(87.5)
    d = tmp_path / "old"
    pk.simulate_bnct(FakeSpectrum(), ornl, folder=d, boron_method="scaled", **kw)
    stamp = (d / "run_boron_reg.out").stat().st_mtime_ns
    with pytest.warns(UserWarning, match="finished run with boron_method='scaled'"):
        old = pk.simulate_bnct(FakeSpectrum(), ornl, folder=d, **kw)
    assert old.cached and old.boron_method == "scaled"
    assert (d / "run_boron_reg.out").stat().st_mtime_ns == stamp
    with pytest.warns(UserWarning, match="not available for an MRCP phantom"):
        r = pk.simulate_bnct_mrcp(FakeSpectrum(), "AM", (-40.0, 0.0, 0.0), "+x", radius=3.0,
                                  tumor=pk.tumor_sphere((0.0, 0.0, 0.0), 0.1),
                                  phantom_dir=phantom_dir, histories=1000, verbose=False)
    assert r.boron_method == "scaled"


def test_error_of_the_target_mean(ornl, fake):
    from phitskit.bnct_dose import CORRELATION_CM, _correlated_error

    rng = np.random.default_rng(0)
    sig = rng.random((5, 4, 3))
    edges = tuple(0.25 * np.arange(n + 1) for n in sig.shape)
    p = np.stack(np.meshgrid(*[0.25 * np.arange(n) for n in sig.shape], indexing="ij"),
                 -1).reshape(-1, 3)
    d = np.linalg.norm(p[:, None] - p[None], axis=2)
    s = sig.ravel()
    exact = np.sqrt(s @ np.exp(-d / CORRELATION_CM) @ s)
    assert _correlated_error(sig, edges) == pytest.approx(exact)
    assert np.sqrt((s ** 2).sum()) < exact < s.sum()
    # explicit: the GTV error is that of the region tally (stand-in: same error in all components)
    tum = pk.tumor_sphere.at(ornl, "brain", 1.0, 0.5, 0.0)
    kw = dict(tumor=tum, tilt=90, radius=5.0, histories=1000, verbose=False)
    res = pk.simulate_bnct(FakeSpectrum(), ornl, protocol=PROTO, **kw)
    t = res.target_table(PROTO).set_index("volume")
    k = res.rate
    fac = PROTO.factors(tumor=True)
    x = {c: res.tumor_region[c][0] * res.tumor_region[c][1] * fac[c]
         for c in res.counted_components}
    ph = x.pop("photon")
    assert t.loc["GTV", "mean_rel_err_%"] / 100 * t.loc["GTV", "mean_GyEq_per_min"] == pytest.approx(
        k * np.hypot(sum(x.values()), ph))
    assert 0 < t.loc["CTV", "mean_rel_err_%"] < 5                # every bin has 5 %
    m60 = res.target_table(PROTO, minutes=60).set_index("volume")
    assert m60.loc["CTV", "mean_rel_err_%"] == pytest.approx(t.loc["CTV", "mean_rel_err_%"])
