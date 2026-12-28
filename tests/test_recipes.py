"""Every example of docs/guide/recipes.md runs (with the stand-in PHITS), and the errors it quotes
are still in the source."""
import inspect
import re
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np

import phitskit as pk

matplotlib.use("Agg")
ROOT = Path(__file__).resolve().parents[1]
PAGE = (ROOT / "docs" / "guide" / "recipes.md").read_text(encoding="utf-8")


def _dump(name="kansai"):
    """A small dump in the place of the downloaded one."""
    rng = np.random.default_rng(1)
    n, model = 400, pk.load_bsa(name).model()
    f = lambda a: np.asarray(a, np.float32)
    return pk.beam_dump(
        kf=np.where(np.arange(n) % 4 == 0, 22, 2112).astype(np.int32),
        x=f(rng.uniform(-4, 4, n)), y=f(rng.uniform(-4, 4, n)), u=f(rng.uniform(-.3, .3, n)),
        v=f(rng.uniform(-.3, .3, n)), e=f(rng.uniform(1e-3, 5, n)), wt=f(np.full(n, 2e-4)),
        cas=np.sort(rng.integers(1, 101, n)).astype(np.int32),
        batch=np.repeat([1, 2], n // 2).astype(np.int32), maxcas=100, maxbch=2,
        port_z=model.port_z, port_radius=model.port_radius, bsa=model.name)._sorted()


def test_recipes_run(tmp_path, monkeypatch):
    monkeypatch.setenv("PHITSPATH", str(ROOT / "tests" / "fake_phits"))
    monkeypatch.chdir(tmp_path)
    load_ornl = pk.load_ornl
    monkeypatch.setattr(pk, "load_ornl", lambda name: load_ornl(name, resolution=0.5, cache=False,
                                                                verbose=False))
    monkeypatch.setattr(pk, "load_dump", _dump)
    monkeypatch.setattr("phitskit.dump.load_bsa_dump", _dump)
    page = re.sub(r"<!-- not tested.*?-->\n```python\n.*?```", "", PAGE, flags=re.S)
    names = {}
    for code in re.findall(r"^```python\n(.*?)^```", page, re.S | re.M):
        exec(compile(code, "recipes.md", "exec"), names)      # noqa: S102 - our own page
        plt.close("all")
    assert names["minutes"] > 0 and names["free"]
    assert (tmp_path / "dvh.png").is_file() and (tmp_path / "report.md").is_file()


def test_quoted_errors_exist():
    source = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "src/phitskit").glob("*.py"))
    source = re.sub(r'"\s*\n\s*f?"', "", source)              # messages split over lines
    for text in ("PHITS root folder not found.", "Missing MRCP files:", "Missing voxel phantom files:",
                 "Unknown ORNL phantom", "cm into the body", "the beam axis misses the phantom",
                 "no organ or tissue group matches", "boron_method='explicit' is not available for",
                 "this run has no tumor", "this run has no organ dose mesh",
                 "tally file not found (did PHITS run and finish?)", "(PHITS stopped early?)",
                 "is damaged (wrong checksum); try again", "plot_3d needs plotly"):
        assert text in PAGE and text in source, text


# Low-level functions that had no example when this list was made. Do not add to it: a new public
# function gets a recipe (or an example on its guide page) in the same pull request.
WITHOUT_EXAMPLE = set("""
bnct_source boron_kerma_constant bortfeld_bragg bundled_ornl_dir check_tolerance display_label
kerma_constant label_key load_bsa_dump mrcp_dir organ_centroid organ_mesh_grid organ_meshes
parse_csg_input plot_3d plot_beam_setup plot_beam_setup_3d plot_organ_3d plot_orthogonal
plot_projection read_bnct_doses read_ele read_lattice read_node read_port_spectrum
read_voxel_input slice_outlines spectrum_source tissue_group write_bnct_input
write_bnct_mrcp_input write_bragg_library write_dump_input
""".split())


def test_every_public_function_has_an_example():
    docs = "\n".join(p.read_text(encoding="utf-8") for p in sorted((ROOT / "docs").rglob("*.md"))
                     if p.name != "changelog.md")
    missing = {n for n in pk.__all__ if inspect.isfunction(getattr(pk, n))
               and not re.search(rf"\bpk\.{n}\(", docs)}
    assert missing <= WITHOUT_EXAMPLE, f"add a recipe for {sorted(missing - WITHOUT_EXAMPLE)}"
