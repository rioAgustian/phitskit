"""British spellings of phitskit <= 0.11.0 still work, with a DeprecationWarning."""
import pytest

import phitskit as pk
from test_bnct_dose import phantom, phantom_dir  # noqa: F401


def test_tumour_sphere_alias():
    with pytest.warns(DeprecationWarning, match="tumor_sphere"):
        t = pk.TumourSphere(centre=(1, 2, 3), gtv_radius=1.0)
    assert isinstance(t, pk.tumor_sphere)
    assert t.center == (1.0, 2.0, 3.0)
    with pytest.warns(DeprecationWarning, match="center"):
        assert t.centre == t.center


def test_protocol_fields():
    with pytest.warns(DeprecationWarning):
        p = pk.bnct_protocol(tumour_to_blood=4.0, cbe_tumour=4.0)
    assert p.tumor_to_blood == 4.0 and p.cbe_tumor == 4.0
    with pytest.warns(DeprecationWarning):
        assert p.tumour_to_blood == 4.0
    with pytest.warns(DeprecationWarning):
        f = p.factors(tumour=True)
    assert f == p.factors(tumor=True)


def test_both_names_is_an_error():
    with pytest.raises(TypeError, match="both"):
        pk.bnct_protocol(tumour_to_blood=4.0, tumor_to_blood=3.0)


def test_let_centre_keyword():
    import numpy as np
    sp = np.ones((2, 3))
    with pytest.warns(DeprecationWarning):
        a = pk.dose_averaged_let(let_centre=[1.0, 2.0, 3.0], spectra=sp)
    assert np.allclose(a, pk.dose_averaged_let([1.0, 2.0, 3.0], sp))


def test_runs_of_0_11_still_load(phantom_dir, phantom, tmp_path, monkeypatch):
    """A finished run of phitskit <= 0.11.0 (``*_tumour.out``, same cache key) loads unchanged."""
    import shutil

    from test_bnct_dose import FAKE, FakeSpectrum

    monkeypatch.setenv("PHITSPATH", str(FAKE))
    tum = pk.tumor_sphere((0.0, 0.0, 0.0), gtv_radius=1.0, ctv_margin=0.5, ptv_margin=0.5)
    kw = dict(direction="+x", tumor=tum, radius=3.0, histories=1000, folder=tmp_path / "t",
              verbose=False)
    first = pk.simulate_bnct(FakeSpectrum(), phantom, **kw)
    for f in (tmp_path / "t").glob("run_*_tumor.out"):
        shutil.move(f, f.with_name(f.name.replace("_tumor.out", "_tumour.out")))
    again = pk.simulate_bnct(FakeSpectrum(), phantom, **kw)
    assert again.cached
    assert (again.tumor_dose["boron"][0] == first.tumor_dose["boron"][0]).all()
