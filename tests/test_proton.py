"""Proton phase 1-2: ranges, inputs, tally readers, Bragg metrics, SOBP."""
import numpy as np
import pytest

import phitskit as pk

# NIST PSTAR CSDA ranges in liquid water [cm] (I = 75 eV), as tabulated on the UCL proton
# therapy wiki (https://www.hep.ucl.ac.uk/pbt/wiki/Proton_ranges).
PSTAR = {90: 6.398, 100: 7.718, 120: 10.660, 150: 15.770, 170: 19.610, 190: 23.770}


def test_csda_range_against_pstar():
    for E, ref in PSTAR.items():
        assert pk.csda_range_water(E) == pytest.approx(ref, rel=0.005)
    assert pk.energy_for_range(15.77) == pytest.approx(150, rel=0.003)


def test_water_inputs(tmp_path):
    b = pk.proton_beam(energy=150, energy_spread=0.01, spot_sigma=0.3)
    f = pk.write_water_input(tmp_path / "p150.inp", b, let=True, lateral=True)
    t = f.read_text()
    assert "rpp  -15.0000 15.0000  -15.0000 15.0000  0.0 30.0000" in t      # 30 cm cube
    for key in ("e-mode   =           2", "nedisp   =           1", "nspred   =           2",
                "s-type =  13", "e-type =   2", "file =  p150_idd.out", "[ T-LET ]"):
        assert key in t
    assert "r1 =  0.70646" in t or "r1 =  0.70645" in t
    cyl = pk.write_water_input(tmp_path / "c.inp", b, pk.water_phantom("cylinder", (20, 20, 25)))
    assert "rcc  0 0 0   0 0 25.0000   10.0000" in cyl.read_text()
    multi = pk.write_water_input(tmp_path / "m.inp", [(b, 0.7), (pk.proton_beam(120), 0.3)])
    assert multi.read_text().count("<source> =") == 2
    files = pk.write_bragg_library(tmp_path / "lib", [100, 150.5])
    assert [p.name for p in files] == ["p100_000.inp", "p150_500.inp"]
    assert (tmp_path / "lib" / "run_all.bat").exists() and (tmp_path / "lib" / "run_all.sh").exists()


def _write_phits_1d(path, z_edges, values, errors):
    """Write a depth-dose table in the layout PHITS uses for axis = z."""
    lines = ["[ T-Deposit ]", "     mesh =  r-z", "     unit =    2            # unit is [MeV/source]",
             "#newpage:", "#   no. =  1", "", "x: z [cm]", "h: n            x            y(all     ),n",
             "#  z-lower      z-upper      all          r.err"]
    for a, b, v, e in zip(z_edges[:-1], z_edges[1:], values, errors):
        lines.append(f"   {a:.4E}   {b:.4E}   {v:.4E}  {e:.4f}")
    lines.append("")
    path.write_text("\n".join(lines))


def test_tally_readers(tmp_path):
    z = np.linspace(0, 1, 11)
    _write_phits_1d(tmp_path / "d.out", z, np.arange(10) + 1.0, np.full(10, 0.01))
    zc, d, e = pk.read_depth_dose(tmp_path / "d.out")
    assert zc[0] == pytest.approx(0.05) and d[-1] == 10 and e[0] == 0.01
    t = pk.read_tally(tmp_path / "d.out")
    assert t.unit == "MeV/source"
    # 2D hc block (two rows of three)
    (tmp_path / "m.out").write_text("[ T-Deposit ]\n     unit =    1   # unit is [MeV/cm^3/source]\n"
                                     "hc:  y =   1.0  to  0.0  by  1.0 ; x =  0.5  to  2.5  by  1.0 ;\n"
                                     " 1.0E+00 2.0E+00 3.0E+00\n 4.0E+00 5.0E+00 6.0E+00\n")
    m = pk.read_tally(tmp_path / "m.out").maps[0]
    assert m.values.shape == (2, 3) and m.values[1, 2] == 6 and list(m.y) == [1.0, 0.0]
    # LET: dose-averaged LET of a single-bin spectrum is that bin's LET
    L = np.array([1.0, 2.0, 3.0])
    assert pk.dose_averaged_let(L, [[0, 1, 0]])[0] == pytest.approx(2.0)


def test_bragg_metrics_and_model():
    z = np.arange(0.05, 20, 0.1)
    d = pk.bortfeld_bragg(z, 150.0)
    m = pk.bragg_metrics(z, d)
    R0 = 0.0022 * 150**1.77
    assert m.r80 == pytest.approx(R0, abs=0.05)                 # Bortfeld: R80 = R0
    assert m.peak_depth < m.r90 < m.r80 < m.r50 < m.r20
    assert 0.2 < m.distal_falloff_80_20 < 0.8
    assert 2.5 < m.peak_to_entrance < 4.5


def test_sobp_from_model_and_phits_files(tmp_path):
    E = pk.sobp_energies(10, 15)
    lib = pk.bragg_library.from_bortfeld(E)
    plan = pk.design_sobp(lib, 10, 15)
    assert plan.metrics["flatness"] < 0.01
    assert plan.metrics["distal_90"] > 15 - 0.05
    assert abs(sum(w for _, w in plan.beams()) - 1) < 1e-9
    # same library written as PHITS outputs and read back through from_phits
    edges = np.arange(0, 20.01, 0.1)
    zc = 0.5 * (edges[1:] + edges[:-1])
    for e in E[::3]:
        inp = pk.write_water_input(tmp_path / f"p{e}" / f"p{e}.inp", pk.proton_beam(float(e)))
        _write_phits_1d(inp.with_name(inp.stem + "_idd.out"), edges, pk.bortfeld_bragg(zc, e),
                        np.full(len(zc), 0.02))
    lib2 = pk.bragg_library.from_phits(tmp_path)
    assert np.allclose(lib2.energies, np.sort(E[::3]))
    assert lib2.dose.shape == (len(E[::3]), len(zc))
