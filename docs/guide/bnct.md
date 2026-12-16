# BNCT beam shaping assembly: Kansai BNCT Medical Center

phitskit builds the beam shaping assembly (BSA) of the **Kansai BNCT Medical Center**, Osaka
Medical and Pharmaceutical University, as a ready-to-run PHITS model. The centre uses the
Sumitomo Heavy Industries **NeuCure** system (C-BENS type): 30 MeV, 1 mA protons from the HM-30
cyclotron hit a beryllium target, and the fast neutrons are moderated by Pb, Fe, Al and CaF2 into
an epithermal beam with a peak near 27 keV.

![Kansai BSA](../images/kansai_bsa_section.png)

!!! warning "Estimated geometry"
    The manufacturer has not published the BSA drawings. phitskit uses every published number
    (energy, current, target, layer order and materials, collimators, the position of the BSA
    exit) and scales the remaining dimensions from the published drawing (IAEA CRCP-BOR-002,
    Fig. X-1). Each dimension is labelled *published*, *inferred*, *estimated* or *assumed*:
    see `bsa.dimensions()`. Compare the simulated port spectrum with the measured beam
    (epithermal flux 1.2 × 10⁹ cm⁻² s⁻¹ at 1 mA) before using absolute values.

## One call

```python
import phitskit as pk

bsa = pk.load_bsa("kansai")                 # or pk.KansaiBSA(collimator_diameter=12)
bsa.dimensions()                            # every dimension with its source
bsa.plot()                                  # section through the beam axis

res = pk.simulate_bsa(bsa, histories=10_000_000)   # write, run PHITS, read the port spectra
print(res.summary())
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
- `importance=True` (default) splits neutrons by 2 per layer from the Pb to the CaF2 (importance
  1 to 16). It is not optimised; `False` gives analogue transport.
- `predefined_materials=True` uses the PHITS predefined material database (`@LEAD@`, `@CAF2@`,
  ..., PHITS 3.37 or later). `False` writes the same compositions element by element for older
  PHITS versions.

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
| `run_flux_xz.out` | neutron fluence map in the x-z plane (read with `pk.read_tally`) |

Multiply by `pk.PROTONS_PER_MA` (6.24 × 10¹⁵ protons/s) for the flux at 1 mA; `BSAResult`
does it for you.

## Sources

- IAEA, *Advances in Boron Neutron Capture Therapy*, CRCP-BOR-002 (2023): Table 2, Table 27,
  Annex X (Kansai BNCT Medical Center, Table X-1 and Fig. X-1) and Annex XI (C-BENS, Fig. XI-2).
- H. Tanaka et al., Experimental verification of beam characteristics for cyclotron-based
  epithermal neutron source (C-BENS), Appl. Radiat. Isot. 69 (2011) 1642–1645.
- T. Mitsumoto et al., BNCT system using 30 MeV H⁻ cyclotron, Cyclotrons 2010, FRM2CCO04.
- N. Hu, H. Tanaka, K. Ono, Design of a filtration system to improve the dose distribution of an
  accelerator-based neutron capture therapy system, Med. Phys. 49 (2022) 6609–6621.
