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
    assert {"skin", "lungs", "liver"} <= names
    skin = next(t for t in fig.data if t.name == "skin")
    assert skin.opacity == 0.2 and len(skin.i) > 100
    fig2 = p.plot_3d(color_by="value", values={10: 1.0, 17: 2.0}, include=[10, 17])
    assert len([t for t in fig2.data if t.type == "mesh3d"]) == 2


@pytest.mark.parametrize("name", ["kansai", "ardana-sardjono"])
def test_plot_bsa_3d(name):
    bsa = pk.load_bsa(name)
    model = bsa.model()
    fig = bsa.plot_3d(opacity={"pb": 0.4})
    meshes = [t for t in fig.data if t.type == "mesh3d"]
    drawn = {m["material"] for m in pk.bsa_meshes(bsa)}
    assert drawn == set(model.materials_used()) - {"air", "void"}
    assert len(meshes) == len(drawn)
    lead = next(t for t in meshes if t.name == "Lead")
    assert lead.opacity == 0.4
    assert {"Proton beam", "Beam port"} <= {t.name for t in fig.data}
    # every vertex lies inside the envelope (plot frame: x = beam z, y = x, z = y)
    for t in meshes:
        r = np.hypot(np.asarray(t.y), np.asarray(t.z))
        assert r.max() <= model.radius + 1e-3
        assert model.z_rear - 1e-3 <= min(t.x) and max(t.x) <= model.z_front + 1e-3


def test_bsa_meshes_cutaway():
    bsa = pk.load_bsa("kansai")

    def angles(cutaway):
        m = {x["material"]: x for x in pk.bsa_meshes(bsa, cutaway=cutaway)}
        v = m["pb"]["verts"]
        keep = np.hypot(v[:, 0], v[:, 1]) > 1e-3
        return np.degrees(np.arctan2(v[keep, 1], v[keep, 0])) % 360

    closed, cut = angles(0), angles(90)
    assert ((closed > 91) & (closed < 179)).any()
    assert not ((cut > 91) & (cut < 179)).any()        # the wedge centered on 135 deg is empty
    with pytest.raises(ValueError):
        pk.plot_bsa_3d(bsa, exclude=bsa.model().materials_used() + ["void"])


def test_plot_bsa_3d_include_and_unknown_keys():
    bsa = pk.load_bsa("ardana-sardjono")
    fig = bsa.plot_3d(include=["pb", "al"])
    assert {t.name for t in fig.data if t.type == "mesh3d"} == {"Lead", "Aluminum"}
    with pytest.raises(ValueError, match="materials"):
        bsa.plot_3d(exclude=["lead"])
