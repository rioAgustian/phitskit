"""Interactive 3D (Plotly) on the bundled ORNL phantoms and the mesh simplifier."""
import numpy as np
import pytest

import phitskit as pk
from phitskit.interactive import cluster_decimate

plotly = pytest.importorskip("plotly")
pytest.importorskip("skimage")


def test_cluster_decimate():
    v = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0.01, 0.01, 0]], float)
    f = np.array([[0, 1, 2], [3, 1, 2]])
    v2, f2 = cluster_decimate(v, f, 0.5)
    assert len(v2) == 3 and len(f2) == 1          # vertices 0 and 3 merge; duplicate face dropped


def test_plot_3d_bundled_ornl(tmp_path):
    p = pk.load_ornl("NEWB", resolution=0.5, cache=tmp_path, verbose=False)
    fig = p.plot_3d(exclude_groups=["Soft tissue"], opacity={"Skin": 0.2}, resolution=0.6)
    names = {t.name for t in fig.data}
    assert {"Skin", "Lungs", "Liver"} <= names
    skin = next(t for t in fig.data if t.name == "Skin")
    assert skin.opacity == 0.2 and len(skin.i) > 100
    fig2 = p.plot_3d(color_by="value", values={10: 1.0, 17: 2.0}, include=[10, 17])
    assert len([t for t in fig2.data if t.type == "mesh3d"]) == 2
