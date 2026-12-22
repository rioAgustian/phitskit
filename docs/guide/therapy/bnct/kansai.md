# BNCT: Kansai BNCT Medical Center BSA

phitskit builds the beam shaping assembly (BSA) of the **Kansai BNCT Medical Center**, Osaka
Medical and Pharmaceutical University, as a ready-to-run PHITS model. The center uses the
Sumitomo Heavy Industries **NeuCure** system (C-BENS type): 30 MeV, 1 mA protons from the HM-30
cyclotron hit a beryllium target, and the fast neutrons are moderated by Pb, Fe, Al and CaF2 into
an epithermal beam with a peak near 27 keV.

![Kansai BSA](../../../images/kansai_bsa_section.png)

!!! warning "Estimated geometry"
    The manufacturer has not published the BSA drawings. phitskit uses every published number
    (energy, current, target, layer order and materials, collimators, the position of the BSA
    exit) and scales the remaining dimensions from the published drawing (IAEA CRCP-BOR-002,
    Fig. X-1). Each dimension is labeled *published*, *inferred*, *estimated* or *assumed*:
    see `bsa.dimensions()`. Compare the simulated port spectrum with the measured beam
    (epithermal flux 1.2 × 10⁹ cm⁻² s⁻¹ at 1 mA) before using absolute values.

## Calibrated beam

The estimated geometry gives the measured epithermal flux (1.05 × 10⁹ cm⁻² s⁻¹ at 1 mA, measured
1.2 × 10⁹), but far more fast neutrons and photons than the real machine:

| Free beam at the port, 12 cm | Model | NeuCure | Ready-made dump (`pk.load_dump("kansai")`) |
|---|---|---|---|
| Fast-neutron kerma / epithermal flux | 4.2 × 10⁻¹² Gy cm² | 6.6 × 10⁻¹³ (IAEA 2023) | 6.6 × 10⁻¹³ |
| Gamma kerma / epithermal flux | 1.2 × 10⁻¹² Gy cm² | not published; IAEA limit 2 × 10⁻¹³ | 2.0 × 10⁻¹³ |

Thicker Fe, Al, CaF2 or Pb layers lower the fast-neutron kerma only together with the epithermal
flux (10 cm more Fe: half the fast-neutron kerma, two thirds of the flux), so the geometry is not
fitted. Instead the ready-made dump is **calibrated**: the weights of neutrons above 40 keV are
multiplied by 0.0251 and those of photons by 0.164, which brings the free beam to the values in
the last column.

The model beam also gives too many thermal neutrons in tissue. In water, with the 12 cm
collimator at 1 mA, Hu et al. (Radiat. Oncol. 16, 243, 2021, Fig. 3) measured a thermal-neutron
flux of 1.33 × 10⁹ cm⁻² s⁻¹ at 2 cm and 1.05 × 10⁹ at 4 cm; the model beam gives 2.5 × 10⁹ and
2.0 × 10⁹ (PHITS, water cylinder 30 cm across at the port). So, since 0.14.1, the weights of
neutrons below 40 keV are multiplied by 0.53, which brings the thermal flux in water to the
measurement. This matters most for absolute doses: the boron, nitrogen and photon doses in a
patient follow the thermal flux.

| Calibrated dump, 12 cm, 1 mA (PHITS 3.370) | Value | Reference |
|---|---|---|
| Thermal flux in water at 2 / 4 / 6 cm | 1.33 / 1.08 / 0.63 × 10⁹ cm⁻² s⁻¹ | 1.33 / 1.05 / 0.64 × 10⁹ (measured) |
| Epithermal flux in air | 0.56 × 10⁹ cm⁻² s⁻¹ | 1.2 × 10⁹ (published) |
| Fast-neutron kerma / epithermal flux | 7.4 × 10⁻¹³ Gy cm² | 6.6 × 10⁻¹³ (IAEA 2023) |
| Gamma kerma / epithermal flux | 3.8 × 10⁻¹³ Gy cm² | IAEA limit 2 × 10⁻¹³ |

The fast-neutron and photon factors were left as they are. Neutrons between 10 and 40 keV count
in the fast-neutron kerma and are now scaled by 0.53 too, so the fast-neutron kerma per
epithermal neutron stays close to the NeuCure figure; the gamma kerma per epithermal neutron is
now about twice the limit. The free-air epithermal flux is about half the published one. Both
say that the spectrum or angular spread of the model beam differs from the real one, which can't
be fixed without the real drawings. The calibration favors what sets the patient dose: the
thermal flux at depth.

`pk.load_dump("kansai", calibrated=False)` gives the dump of the model as it is, and
`dump.calibrate(pk.DUMP_CALIBRATION["bsa_kansai"])` applies the same factors to a dump of your
own (they were derived for the 12 cm collimator). `simulate_bsa` itself always gives the model's
beam.

## One call

```python
import phitskit as pk

bsa = pk.load_bsa("kansai")                 # or pk.kansai_bsa(collimator_diameter=12)
bsa.dimensions()                            # every dimension with its source
bsa.plot()                                  # section through the beam axis
bsa.plot_3d()                               # interactive 3D cut-away

res = pk.simulate_bsa(bsa, histories=10_000_000)   # weight windows, then the main run
print(res.summary())
res.criteria()                              # IAEA beam-quality criteria with errors and limits
res.plot_spectrum()                         # flux per lethargy at 1 mA
res.components                              # thermal / epithermal / fast / photon flux
```

`simulate_bsa` keeps each run in `phitskit_runs/bsa_kansai_<id>` and reloads it when the settings
are the same, exactly like `simulate_water`.

## Options

| Parameter | Default | Meaning |
|---|---|---|
| `collimator_diameter` | 12 | Aperture in cm. Kansai: 10, 12 or 15 |
| `collimator_extension` | 0 | Extension collimator length in cm (Kansai: 0, 5 or 10, with the 12 cm aperture). The beam port moves to `z = collimator_extension` |
| `beam_radius` | 8 | Radius of the uniform proton beam on the target (assumed) |
| `t_fe`, `t_caf2`, ... | see `dimensions()` | Any layer thickness or radius can be changed for design studies |

`write_bsa_input(path, bsa, ...)` writes the input without running it:

- `mode="gshow"` draws the geometry with `[T-Gshow]` (`icntl = 7`).
- `variance_reduction` chooses the variance reduction:
    - `"wwg"` reads a weight window from `wwg.out` (`infl:{wwg.out}` after `[Cell]`);
    - `"wwg-generate"` writes a `[T-WWG]` tally (xyz mesh over the assembly, all particles) that
      produces `wwg.out`;
    - `"importance"` uses fixed cell importances, splitting by 2 per layer from the Pb to the CaF2
      (1 to 16, not optimized);
    - `"none"` gives analog transport.
- `predefined_materials=True` uses the PHITS predefined material database (`@LEAD@`, `@CAF2@`,
  ..., PHITS 3.37 or later). `False` writes the same compositions element by element for older
  PHITS versions.

`simulate_bsa(..., variance_reduction="wwg")` (default) runs PHITS twice: a short
`"wwg-generate"` run (`wwg_histories`, default one tenth of `histories`) in
`wwg_generation/`, then the main run with the generated window. `variance_reduction="importance"`
or `"none"` makes a single run. Every input sets `negs = -1` (kerma approximation for photons and
electrons) and `igamma = 2`.

## Beam-quality criteria

`res.criteria(limits="iaea2023", k=2)` compares the free beam at the port with the five
IAEA criteria:

| Key | Quantity | IAEA 2023 (CRCP-BOR-002) | TECDOC-1223 |
|---|---|---|---|
| `phi_epi` | epithermal flux (0.5 eV–10 keV), 1/cm²/s at the nominal current | ≥ 5 × 10⁸ | ≥ 1 × 10⁹ |
| `th_epi` | thermal (< 0.5 eV) / epithermal flux | ≤ 0.05 | ≤ 0.05 |
| `J_phi` | epithermal current / flux | ≥ 0.7 | ≥ 0.7 |
| `Df_phi` | fast-neutron (> 10 keV) kerma dose / epithermal flux, Gy cm² | ≤ 7 × 10⁻¹³ | ≤ 2 × 10⁻¹³ |
| `Dg_phi` | gamma kerma dose / epithermal flux, Gy cm² | ≤ 2 × 10⁻¹³ | ≤ 2 × 10⁻¹³ |

Pass `limits="tecdoc1223"` or your own dict (same form as `pk.BEAM_LIMITS`). The relative error
of each ratio is `sqrt(rA² + rB²)`. The table gives the value, its relative error in %, the value moved
by `k` standard deviations towards failing (`adjusted`) and whether the value meets the limit
(`pass`; `"undetermined"` if the run counted nothing for it, so it needs more histories). If `adjusted` meets the limit too, statistics do not put the result in doubt. The table
and `res.summary()` show the symbols φ_epi, φ_th/φ_epi, J/φ, D_f/φ and D_γ/φ; the keys above are
those of `res.beam_quality()` and of a limits dict. `res.beam_quality()` returns the same five values as
`(value, rel_err)` pairs.

The current `J` is a `[T-Cross]` tally (`mesh = reg`, `output = current`) from the collimator
aperture into the air beyond the port, divided by the aperture area. The doses are track-length
kerma tallies in ICRU four-component soft tissue: the neutron kerma uses the multiplier
`(C m 1 -4)` and the photon kerma `(C m -5 -6)`, with
`C = 1.602177 × 10⁻¹⁰ × n × 10⁻²⁴` Gy per (MeV b) and `n` the **total** number of atoms per gram
of tissue (9.58 × 10²² /g, `C = 1.535 × 10⁻¹¹`; see `pk.kerma_constant`). Energy tallies extend to
40 MeV, so neutrons above 20 MeV from the 30 MeV p + Be reaction are counted.

## Geometry and coordinates

The beam travels along **+z**. `z = 0` is the exit face of the fixed collimator; the Be target's
front face is at `z = -68.65` cm. Every part is a coaxial cylinder or annulus, so the model is a
set of axial slabs split radially (`bsa.model().table()` lists every cell). Only `cz`, `pz` and
`so` surfaces are used and no cell uses the `#` operator. `bsa.model().csg_check()` evaluates the
written input with phitskit's own CSG engine and confirms that there are no gaps or overlaps.

| Slab | Thickness (cm) | Status |
|---|---|---|
| Be target, Ø 19 cm | 0.55 | published |
| cooling water | 0.5 | assumed |
| Pb | 13.0 | estimated |
| Fe | 11.5 | estimated |
| Al | 10.0 | estimated |
| CaF2 (Ø 48 cm, Al sleeve to Ø 52 cm) | 17.0 | estimated |
| Al | 5.0 | estimated |
| Cd | 0.1 | assumed |
| Pb gamma-ray shield | 3.0 | estimated |
| LiF-polyethylene collimator (50/50 by mass) | 8.0 | inferred |

A Pb reflector surrounds the moderator, and a polyethylene shield (outer radius 60 cm)
surrounds the reflector.

## Outputs

| File | Content |
|---|---|
| `run_port.out` | neutron and photon fluence spectra at the port, 1/cm²/source proton, averaged over the aperture in a 1 cm air disc |
| `run_groups.out` | thermal, epithermal and fast neutron fluence in the port disc |
| `run_current.out` | neutron current through the aperture in the same three groups |
| `run_dose_fast.out`, `run_dose_gamma.out` | fast-neutron and gamma kerma in tissue, Gy/source proton |
| `run_flux_xz.out` | neutron fluence map in the x-z plane (read with `pk.read_tally`) |
| `wwg.out` | weight window used by the main run (with `variance_reduction="wwg"`) |

Multiply by `pk.PROTONS_PER_MA` (6.24 × 10¹⁵ protons/s) for the flux at 1 mA; `bsa_result`
does it for you. `pk.read_beam_quantities(folder)` reads the four criterion tallies of any run
folder.

## Sources

- IAEA, *Advances in Boron Neutron Capture Therapy*, CRCP-BOR-002 (2023): Table 2, Table 27,
  Annex X (Kansai BNCT Medical Center, Table X-1 and Fig. X-1) and Annex XI (C-BENS, Fig. XI-2).
- H. Tanaka et al., Experimental verification of beam characteristics for cyclotron-based
  epithermal neutron source (C-BENS), Appl. Radiat. Isot. 69 (2011) 1642–1645.
- T. Mitsumoto et al., BNCT system using 30 MeV H⁻ cyclotron, Cyclotrons 2010, FRM2CCO04.
- N. Hu, H. Tanaka, K. Ono, Design of a filtration system to improve the dose distribution of an
  accelerator-based neutron capture therapy system, Med. Phys. 49 (2022) 6609–6621.
