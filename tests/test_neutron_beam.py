"""pk.neutron_beam: idealized disc beams for benchmarks (stand-in PHITS for the run)."""
import numpy as np
import pytest

import phitskit as pk
from test_bnct_dose import FAKE, phantom, phantom_dir  # noqa: F401  (fixtures)


def test_monoenergetic_source_lines():
    b = pk.neutron_beam(energy=1e-2, radius=10.5)
    txt = pk.spectrum_source(b, (0.0, 0.0, 120.0), "-z")
    assert "e0 =  1.000000e-02" in txt and "r0 =  10.50000" in txt
    assert "totfact = 1.000000e+00" in txt and txt.count("<source>") == 1
    assert "e-type" not in txt
    assert b.port_radius == 10.5 and "10 keV" in b.describe()
    assert b.current_mA * pk.PROTONS_PER_MA == pytest.approx(1e9)


def test_spectrum_and_photons():
    b = pk.neutron_beam(spectrum=([1e-9, 1e-6, 1e-2], [1.0, 3.0]), radius=5.0,
                       photon_fraction=0.1, photon_energy=2.0)
    txt = pk.spectrum_source(b, (0, 0, 0), "+x")
    assert "ne =  -2" in txt and "proj =  photon" in txt and "e0 =  2.000000e+00" in txt
    assert "totfact = 1.100000e+00" in txt
    # the neutron bins carry the relative weights 1 : 3
    w = [float(l.split()[1]) for l in txt.splitlines() if l.strip().startswith(("1.000000e-09", "1.000000e-06"))]
    assert w[1] / w[0] == pytest.approx(3.0)
    assert np.sum(b.neutron) * np.pi * 25 == pytest.approx(1.0)


@pytest.mark.parametrize("kw", [{}, {"energy": 1e-2, "spectrum": ([1, 2], [1])},
                                {"energy": -1}, {"energy": 1e-3, "radius": 0},
                                {"spectrum": ([2, 1], [1])}, {"spectrum": ([1, 2, 3], [1])}])
def test_bad_arguments(kw):
    with pytest.raises(ValueError):
        pk.neutron_beam(**kw)


def test_radius_only_on_the_beam():
    with pytest.raises(ValueError):
        pk.spectrum_source(pk.neutron_beam(energy=1e-3, radius=5), (0, 0, 0), "+x", radius=3.0)


def test_fingerprint_tells_energies_apart():
    a, b = pk.neutron_beam(energy=1e-5), pk.neutron_beam(energy=1e-2)
    assert a.fingerprint() != b.fingerprint()
    assert a.fingerprint() == pk.neutron_beam(energy=1e-5, intensity=5.0).fingerprint()


def test_simulate_with_neutron_beam(phantom_dir, phantom, tmp_path, monkeypatch):  # noqa: F811
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    monkeypatch.chdir(tmp_path)
    kw = dict(sex="AM", position=(-10.0, 0.0, 0.0), direction="+x", phantom=phantom,
              phantom_dir=phantom_dir, histories=1000, verbose=False)
    res = pk.simulate_bnct_mrcp(pk.neutron_beam(energy=1e-2, radius=3.0), **kw)
    assert res.source_kind == "spectrum" and "neutron-beam" in res.folder.name
    assert "e0 =  1.000000e-02" in (res.folder / "run.inp").read_text()
    # per source neutron = raw tally value
    ps = res.per_source("liver")
    assert ps["boron"][0] == pytest.approx(3.0e-17, rel=1e-9)
    proto = pk.bnct_protocol(blood_ppm=15.0)
    w = res.per_source("liver", proto)["weighted"]
    assert w["boron"] == pytest.approx(1.3 * 15 * 3.0e-17, rel=1e-9)
    # a 10 eV beam is another run, the same beam with another intensity is the same run
    other = pk.simulate_bnct_mrcp(pk.neutron_beam(energy=1e-5, radius=3.0), **kw)
    assert other.folder != res.folder and not other.cached
    same = pk.simulate_bnct_mrcp(pk.neutron_beam(energy=1e-2, radius=3.0, intensity=2e9), **kw)
    assert same.cached and same.folder == res.folder
    # rates follow the intensity
    assert same.components("liver")["boron"][0] == pytest.approx(
        2 * res.components("liver")["boron"][0])


def test_fingerprint_tells_spectrum_weights_apart():
    edges = [1e-9, 1e-6, 1e-2]
    a = pk.neutron_beam(spectrum=(edges, [1.0, 3.0]), radius=5.0)
    b = pk.neutron_beam(spectrum=(edges, [3.0, 1.0]), radius=5.0)
    c = pk.neutron_beam(spectrum=(edges, [2.0, 6.0]), radius=5.0)    # same shape as a
    assert a.fingerprint() != b.fingerprint()
    assert a.fingerprint() == c.fingerprint()
    # monoenergetic keys do not change, so their cached runs stay valid
    assert pk.neutron_beam(energy=1e-2, radius=5.0).fingerprint().count("|") == 6
