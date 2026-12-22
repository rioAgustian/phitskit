"""Region outlines on cuts and dose maps."""
import matplotlib

matplotlib.use("Agg")
import numpy as np  # noqa: E402

import phitskit as pk  # noqa: E402
from phitskit.organs import organ  # noqa: E402
from phitskit.plotting import slice_outlines  # noqa: E402
from test_bnct_dose import FAKE, FakeSpectrum, phantom, phantom_dir  # noqa: E402,F401


def test_mrcp_outlines_are_exact(phantom):
    # two tetrahedra of different organs sharing one face: the y = 0 cut is two triangles
    seg, axes = slice_outlines(phantom, "y", 0.0, "organ")
    assert axes == ("x", "z") and seg.shape == (5, 2, 2)        # 3 + 3 edges, one shared
    body, _ = slice_outlines(phantom, "y", 0.0, "body")
    assert len(body) == 4                                         # the shared edge is inside
    # the shared edge lies on x = 0 (face 2-3-5 cut at y = 0 runs from (-2, 0) to (2, 0))
    inner = [s for s in seg if not any(np.allclose(s, b) or np.allclose(s, b[::-1]) for b in body)]
    assert len(inner) == 1 and np.allclose(sorted(inner[0][:, 0]), [-2.0, 2.0])


def _voxel():
    lab = np.zeros((4, 3, 2), np.uint16)
    lab[1:3, :, :] = 1
    lab[2, 1, :] = 2
    organs = {1: organ(1, "muscle"), 2: organ(2, "brain")}
    return pk.voxel_phantom(lab, (1.0, 1.0, 1.0), (0.0, 0.0, 0.0), organs)


def test_voxel_outlines():
    ph = _voxel()
    seg, axes = slice_outlines(ph, "z", 0.5, "organ")
    assert axes == ("x", "y")
    # body: 2 x 3 block -> perimeter 10 unit edges; organ 2 adds a 1 x 1 square (4 edges,
    # one of which, at x = 3, is already on the perimeter)
    assert len(seg) == 13
    assert np.allclose(np.abs(seg[:, 0] - seg[:, 1]).sum(1), 1.0)
    assert len(slice_outlines(ph, "z", 0.5, "body")[0]) == 10


def test_plot_map_draws_outlines(phantom, tmp_path, monkeypatch):
    from matplotlib.collections import LineCollection

    monkeypatch.setenv("PHITSPATH", str(FAKE))
    res = pk.simulate_bnct(FakeSpectrum(), phantom, direction="+x", position=(-6.0, 0.0, 0.0),
                           radius=3.0, histories=100, folder=tmp_path / "m", verbose=False)
    assert res.phantom is phantom
    ax = res.plot_map("weighted", pk.bnct_protocol())
    assert any(isinstance(c, LineCollection) for c in ax.collections)
    ax = res.plot_map("weighted", pk.bnct_protocol(), outlines=None)
    assert not any(isinstance(c, LineCollection) for c in ax.collections)
    # a result without the phantom object loads the MRCP phantom from its files
    res.phantom = None
    ax = res.plot_map("total", outlines="body")
    assert any(isinstance(c, LineCollection) for c in ax.collections)
    ax = res.plot_slice(axis="y", value=0.0)
    assert any(isinstance(c, LineCollection) for c in ax.collections)


def test_outlines_are_white_with_a_halo(phantom):
    import matplotlib.pyplot as plt

    _, ax = plt.subplots()
    lc = pk.plot_outlines(phantom, "y", 0.0, ax)
    assert np.allclose(lc.get_colors()[0][:3], 1.0) and len(lc.get_path_effects()) == 2
    lc = pk.plot_outlines(phantom, "y", 0.0, ax, halo=False, color="black")
    assert np.allclose(lc.get_colors()[0][:3], 0.0) and not lc.get_path_effects()
