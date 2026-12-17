"""Beam set-up preview (pk.beam_setup), on the two-tetrahedron MRCP stand-in."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402

import phitskit as pk  # noqa: E402
from test_bnct_dose import phantom, phantom_dir  # noqa: E402,F401


def test_setup_matches_aim_beam(phantom):
    tum = pk.TumourSphere((0.0, 0.0, 0.0), gtv_radius=0.5, ctv_margin=0.2, ptv_margin=0.2)
    s = pk.beam_setup(None, phantom, angle=270, tumour=tum, gap=1.0, radius=1.0)
    assert s.position == pytest.approx(pk.aim_beam(phantom, tum, angle=270, gap=1.0))
    assert s.direction == pytest.approx([1, 0, 0])
    assert (s.angle, s.tilt) == (270.0, 0.0)
    assert s.depth == pytest.approx(4.0, abs=1e-6)           # skin at x = -4, target at 0
    assert s.bsa is None and s.clearance is None and not s.port_in_body
    kw = s.simulate_kwargs()
    assert kw["position"] == pytest.approx(tuple(s.position)) and len(kw["direction"]) == 3
    assert "angle 270 deg" in repr(s)


def test_setup_with_bsa(phantom):
    s = pk.beam_setup("kansai", phantom, angle=90, target=(0.0, 0.0, 0.0), gap=1.0)
    m = pk.load_bsa("kansai").model()
    assert s.radius == pytest.approx(m.port_radius)
    assert s.bsa is not None and s.clearance is not None
    assert s.clearance == pytest.approx(1.0, abs=1e-6)       # flat BSA face 1 cm from the skin
    assert not s.collides
    with pytest.warns(pk.BeamSetupWarning, match="not possible"):
        close = pk.beam_setup("kansai", phantom, angle=90, target=(0.0, 0.0, 0.0),
                              position=(1.0, 0.0, 0.0))       # face inside the body
    assert close.collides and close.port_in_body


def test_setup_needs_aim(phantom):
    with pytest.raises(ValueError):
        pk.beam_setup(None, phantom, angle=0)
    with pytest.raises(ValueError):
        pk.beam_setup(None, None, angle=0, target=(0, 0, 0))


@pytest.mark.parametrize("views", [("axial", "front", "side"), ("coronal", "sagittal")])
def test_plot(phantom, views):
    tum = pk.TumourSphere((0.0, 0.0, 0.0), gtv_radius=0.5, ctv_margin=0.2, ptv_margin=0.2)
    s = pk.plot_beam_setup("kansai", phantom, views=views, angle=30, tilt=10, tumour=tum,
                           window=None)
    assert len(s.axes) == len(views)
    labels = s.axes[0].get_legend_handles_labels()[1]
    assert {"beam", "beam port", "BSA (in the plane of the target)", "GTV", "PTV"} <= set(labels)
    plt.close("all")


def test_plot_3d(phantom):
    pytest.importorskip("plotly")
    pytest.importorskip("skimage")
    tum = pk.TumourSphere((0.0, 0.0, 0.0), gtv_radius=0.5, ctv_margin=0.2, ptv_margin=0.2)
    fig = pk.plot_beam_setup_3d("ardana-sardjono", phantom, angle=45, tumour=tum, cutaway=0)
    names = [t.name for t in fig.data]
    assert "beam" in names and "GTV" in names and any(n.startswith("BSA:") for n in names)
    port = next(t for t in fig.data if t.name == "beam port")
    assert np.allclose(np.mean(port.x[:-1]), fig.data[names.index("beam axis")].x[0])


def test_mrcp_by_name(phantom_dir):
    tum = pk.TumourSphere((0.0, 0.0, 0.0), gtv_radius=0.5, ctv_margin=0.2, ptv_margin=0.2)
    s = pk.beam_setup("kansai", "AM", angle=270, tumour=tum, gap=1.0, phantom_dir=phantom_dir)
    assert s.phantom.kind == "mrcp" and s.clearance == pytest.approx(1.0, abs=1e-6)
    with pytest.raises(ValueError):
        pk.beam_setup(None, "ICRP110-AM", angle=0, target=(0, 0, 0))


def test_voxel_phantom_collision(tmp_path):
    from test_voxel import INP as VINP, LAT

    d = tmp_path / "voxel"
    d.mkdir()
    (d / "male.inp").write_text(VINP)
    (d / "male-lattice.inp").write_text(LAT)
    (d / "tiny-lattice.inp").write_text(LAT)
    vox = pk.load_voxel("AM", voxel_dir=d, cache=False, verbose=False)
    tum = pk.TumourSphere.at(vox, "liver", 0.4, 0.2, 0.1)
    s = pk.beam_setup("kansai", vox, angle=270, tumour=tum, gap=1.0, radius=1.0)
    assert s.position == pytest.approx(pk.aim_beam(vox, tum, angle=270, gap=1.0, radius=2.0))
    assert s.clearance == pytest.approx(1.0, abs=1e-6) and not s.collides
    with pytest.warns(pk.BeamSetupWarning):
        bad = pk.beam_setup("kansai", vox, angle=270, tumour=tum, position=s.position + [1.5, 0, 0])
    assert bad.collides and bad.clearance == pytest.approx(-0.5, abs=1e-6)
    ax = bad.plot(views=("axial", "sagittal"), window=None)
    assert any("cuts" in t.get_text() for t in ax[0].texts)
    plt.close("all")


def test_simulate_bnct_refuses_collision(phantom, tmp_path, monkeypatch):
    from test_bnct_dose import FAKE, FakeSpectrum

    monkeypatch.setenv("PHITSPATH", str(FAKE))

    class KansaiSpectrum(FakeSpectrum):
        bsa = pk.load_bsa("kansai")

    tum = pk.TumourSphere((0.0, 0.0, 0.0), gtv_radius=0.5, ctv_margin=0.2, ptv_margin=0.2)
    kw = dict(radius=1.0, histories=100, verbose=False, tumour=tum)
    ok = pk.simulate_bnct(KansaiSpectrum(), phantom, angle=270, gap=2.0,
                          folder=tmp_path / "ok", **kw)
    assert ok.angle == 270
    # port beside the body (above it): the flat BSA face cuts 0.5 cm into it
    with pytest.raises(pk.BSACollisionError, match="not possible"):
        pk.simulate_bnct(KansaiSpectrum(), phantom, position=(-3.5, 0.0, 3.5), angle=270,
                         folder=tmp_path / "bad", **kw)
    assert not (tmp_path / "bad").exists()
    res = pk.simulate_bnct(KansaiSpectrum(), phantom, position=(-3.5, 0.0, 3.5), angle=270,
                           folder=tmp_path / "forced", allow_collision=True, **kw)
    assert res.folder == tmp_path / "forced"


def test_refused_before_bsa_run(phantom, monkeypatch):
    import phitskit.bnct as bnct

    def boom(*a, **k):
        raise AssertionError("simulate_bsa must not run for a refused set-up")

    monkeypatch.setattr(bnct, "simulate_bsa", boom)
    tum = pk.TumourSphere((0.0, 0.0, 0.0), gtv_radius=0.5, ctv_margin=0.2, ptv_margin=0.2)
    with pytest.raises(pk.BSACollisionError):
        pk.simulate_bnct(pk.load_bsa("kansai"), phantom, position=(-3.5, 0.0, 3.5), angle=270,
                         tumour=tum, verbose=False)


def test_surface_scan_matches_full_scan(tmp_path):
    """The voxel collision check scans surface voxels; it gives the full scan's numbers."""
    from test_voxel import INP as VINP, LAT
    import importlib
    bsm = importlib.import_module("phitskit.beam_setup")

    d = tmp_path / "voxel"
    d.mkdir()
    (d / "male.inp").write_text(VINP)
    (d / "male-lattice.inp").write_text(LAT)
    (d / "tiny-lattice.inp").write_text(LAT)
    vox = pk.load_voxel("AM", voxel_dir=d, cache=False, verbose=False)
    tum = pk.TumourSphere.at(vox, "liver", 0.4, 0.2, 0.1)
    model = pk.load_bsa("kansai").model()
    span = (model.z_rear - model.port_z, max(model.z_front - model.port_z, 0.0))
    for angle in (0, 90, 200, 270):
        s = pk.beam_setup("kansai", vox, angle=angle, tilt=10, tumour=tum, gap=3.0, warn=False)
        full = [bsm._scan(c, p, s.position, s.direction, model, span)
                for c, p in bsm._centres_and_points(vox, None)]
        assert s.clearance == pytest.approx(min(f[2] for f in full))
        assert s.beam_length == pytest.approx(max(max(f[1] for f in full) + 5.0, 20.0))
    n_surf = sum(len(c) for c, _ in bsm._surface_points(vox))
    assert 0 < n_surf <= int((np.asarray(vox.labels) > 0).sum())
