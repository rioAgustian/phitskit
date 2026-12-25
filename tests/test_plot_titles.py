"""``title=`` of the plotting functions, and the colors and legends of the spectra."""
import inspect

import matplotlib
import matplotlib.pyplot
import numpy as np
import pytest
from matplotlib.colors import to_rgb

import phitskit as pk
from phitskit import beam_setup_result, plotting
from test_dump import _dump

matplotlib.use("Agg")


@pytest.fixture(autouse=True)
def _close_figures():
    yield
    matplotlib.pyplot.close("all")


def _plot_callables():
    seen = {}
    for name in dir(pk):
        obj = getattr(pk, name)
        if inspect.isclass(obj):
            for m, f in inspect.getmembers(obj, inspect.isfunction):
                if m == "plot" or m.startswith("plot_"):
                    seen[f.__qualname__] = f
        elif inspect.isfunction(obj) and name.startswith("plot_"):
            seen[obj.__qualname__] = obj
    return seen


def test_every_plot_takes_a_title():
    found = _plot_callables()
    assert len(found) > 25
    for name, f in found.items():
        par = inspect.signature(f).parameters
        # wrappers hand **kw to a function that is in this list itself
        assert "title" in par or any(p.kind is p.VAR_KEYWORD for p in par.values()), name


def _axes_titles(out):
    axes = out if isinstance(out, list) else out.axes if hasattr(out, "axes") and isinstance(
        out.axes, list) else [out]
    return [a.get_title() for a in axes]


def test_title_false_true_and_text():
    orn = pk.load_ornl("AMALE", resolution=2.0, cache=False, verbose=False)
    bsa = pk.load_bsa("kansai")
    dump = _dump()
    water = pk.water_phantom()
    setup = pk.beam_setup(bsa, orn, position=(0.0, -30.0, 80.0), direction="+y", warn=False)
    assert isinstance(setup, beam_setup_result)
    for draw in (lambda **k: orn.plot_slice("z", 80, slice_resolution=1.0, **k),
                 lambda **k: orn.plot_projection("front", **k),
                 lambda **k: orn.plot_organ_3d("brain", **k),
                 lambda **k: bsa.plot(resolution=1.0, **k), water.plot, dump.plot_spectrum):
        assert _axes_titles(draw(title=False)) == [""]
        assert _axes_titles(draw(title=True)) != [""]
        assert _axes_titles(draw(title="mine")) == ["mine"]
    many = (lambda **k: orn.plot_orthogonal((0, 0, 80), slice_resolution=1.0, **k),
            lambda **k: setup.plot(slice_resolution=1.0, views=("axial",), **k))
    for draw in many:
        assert set(_axes_titles(draw(title=False))) == {""}
        assert "" not in _axes_titles(draw())
        out = draw(title="mine")
        fig = out[0].figure if isinstance(out, list) else out
        assert fig.get_suptitle() == "mine" and set(_axes_titles(out)) == {""}


def _bsa_result(name="kansai"):
    lo = np.logspace(-9, 1, 20)
    one = np.ones(20)
    return pk.bsa_result(lo, lo * 3, one, 0.1 * one, 0.1 * one, 0.1 * one, 1.0, 100, False, None, None,
                         pk.load_bsa(name))


@pytest.mark.parametrize("beam", [_dump, _bsa_result])
def test_spectrum_colors_and_legend(beam):
    ax = beam().plot_spectrum(photon=True)
    assert [t.get_text() for t in ax.get_legend().get_texts()] == ["neutron", "photon"]
    n, p = (to_rgb(a.get_edgecolor()) for a in ax.patches)
    assert n[2] == max(n) and p[0] == max(p)                        # blue, red
    ax = beam().plot_spectrum()
    assert [t.get_text() for t in ax.get_legend().get_texts()] == ["neutron"]


def test_spectra_drawn_one_by_one():
    ax = _dump().plot_spectrum()
    assert ax.get_title() == "Kansai: neutron spectrum at the beam port"
    _bsa_result("ardana-sardjono").plot_spectrum(ax=ax, photon=True)
    assert [t.get_text() for t in ax.get_legend().get_texts()] == [
        "Kansai, neutron", "Ardana & Sardjono, neutron", "Ardana & Sardjono, photon"]
    assert ax.get_title() == ""                                      # it named one beam only
    assert len({(a.get_edgecolor(), a.get_linestyle()) for a in ax.patches}) == 3
    _dump().plot_spectrum(ax=ax, labels=["third"])
    _dump().plot_spectrum(ax=ax)
    names = [t.get_text() for t in ax.get_legend().get_texts()]
    assert names[0] == "Kansai (1), neutron" and names[-1] == "Kansai (2), neutron"
    assert plotting.SPECTRUM_COLORS["neutron"][0] == "#1f5fd6"
