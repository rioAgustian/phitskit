"""The blueprint of design R-0223 must describe the same geometry as the PHITS input."""
import importlib.util
import math
from pathlib import Path

import numpy as np
import pytest

import phitskit as pk

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def blueprint():
    import matplotlib
    matplotlib.use("Agg")
    spec = importlib.util.spec_from_file_location("bsa_blueprint", ROOT / "tools" / "bsa_blueprint.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("kw", [{}, {"var_1": 50.0, "var_6": 20.0, "target_radius": 9.0}])
def test_parts_match_the_model(blueprint, kw):
    bsa = pk.ardana_sardjono_bsa(**kw)
    parts, g = blueprint.build(bsa)
    model = bsa.model()
    rng = np.random.default_rng(0)
    z = rng.uniform(g["zb"], g["z6"], 50_000)
    r = rng.uniform(0, g["ro"], z.size)
    n = 15_000                                  # more points in the thin filters
    z[:n], r[:n] = rng.uniform(g["z2"], g["z5"], n), rng.uniform(0, 10, n)
    drawn = np.full(z.size, "void", dtype=object)
    for p in parts:
        inside = (z > p.z0) & (z < p.z1) & (r < np.interp(z, *zip(*p.outer)))
        for (za, ra), (zb, rb) in zip(p.inner, p.inner[1:]):
            if zb > za:
                inside &= ~((z > za) & (z < zb) & (r < ra + (rb - ra) * (z - za) / (zb - za)))
        assert (drawn[inside] == "void").all()  # no two parts overlap
        drawn[inside] = p.mat
    assert (drawn == model.material_at(r, z)).all()


def test_parts_fill_the_assembly(blueprint):
    parts, g = blueprint.build(pk.load_bsa("R-0223"))
    assert len(parts) == 12
    vacuum = math.pi * g["ra"] ** 2 * (35 + 22.8)
    total = math.pi * g["ro"] ** 2 * (g["z6"] - g["zb"])
    assert sum(p.volume for p in parts) == pytest.approx(total - vacuum, rel=1e-9)
    assert 2 * g["rr"] == pytest.approx(118.08) and 2 * g["ro"] == pytest.approx(133.276)
