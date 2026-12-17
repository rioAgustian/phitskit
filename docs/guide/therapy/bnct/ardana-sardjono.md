# BNCT: optimized Ardana & Sardjono BSA

phitskit includes the Bayesian-optimized version of the beam shaping assembly (BSA) of
**Ardana & Sardjono (2017)**. The baseline layout was optimized over nine dimensions with a
multi-fidelity Tree-structured Parzen Estimator search (Optuna, PHITS with weight windows)
against the five IAEA free-beam criteria. The default is the best compromise design, **R-0223**.

![Optimized Ardana & Sardjono BSA](../../../images/ardana_sardjono_bsa_section.png)

30 MeV, 1 mA protons (uniform disc, 5 cm radius) hit a 0.5 cm Be target (6 cm radius) that sits
in the first Al moderator. Downstream are:

- a second Al moderator and a LiF fast-neutron filter, which share one cone that narrows from
  the moderator radius to the 5 cm aperture;
- a B4C thermal-neutron filter;
- a Pb gamma filter;
- a Bi aperture (10 cm diameter).

A PbF2 reflector and a Pb gamma shield surround the stack. The outside is vacuum.

## One call

```python
import phitskit as pk

bsa = pk.load_bsa("ardana-sardjono")          # design R-0223 (= pk.ArdanaSardjonoBSA())
bsa.dimensions()                              # the nine design variables and the fixed parts
bsa.plot()
bsa.plot_3d()                                 # interactive 3D cut-away

res = pk.simulate_bsa(bsa, histories=10_000_000)   # T-WWG step, then the main run
print(res.summary())                          # includes the published R-0223 values
res.criteria()                                # the five IAEA criteria, errors, k-sigma margins
```

Every tool for the Kansai BSA works the same way: `write_bsa_input`, `simulate_bsa`,
`BSAResult`, `criteria`, weight windows and `csg_check`
(see [Kansai beam shaping assembly](kansai.md)).

## Design variables

The parameters keep the names used in the optimization (`var_1` ... `var_9`, in cm):

| Variable | Part | R-0223 |
|---|---|---|
| `var_1` | moderator 1 (Al) thickness | 59.68 |
| `var_2` | moderator 2 (Al, tapered) thickness | 29.26 |
| `var_3` | fast-neutron filter (LiF, tapered) thickness | 7.478 |
| `var_4` | thermal-neutron filter (B4C) thickness | 0.1329 |
| `var_5` | gamma filter (Pb) thickness | 2.962 |
| `var_6` | moderator 1 radius | 24.15 |
| `var_7` | PbF2 reflector margin over `var_6` | 34.89 |
| `var_8` | Pb gamma shield radial thickness | 7.598 |
| `var_9` | Pb gamma shield axial thickness (aperture length) | 22.8 |

Other designs of the search load by label or from their variables:

```python
pk.load_bsa("S1-0307")                                  # labels in pk.ArdanaSardjonoBSA.DESIGNS
pk.ArdanaSardjonoBSA.from_vars([57.69, 24.96, 10.15, 0.7202, 5.862, 22.41, 37.24, 7.133, 7.955])
pk.ArdanaSardjonoBSA(var_1=60.0, var_6=25.0)            # or change any dimension
```

`reflector_is_margin=True` (default) reads `var_7` as a radial margin, so the reflector radius
is `var_6 + var_7` (59.04 cm for R-0223). `False` uses `var_7` as the reflector radius itself.

## Geometry and coordinates

`z = 0` is the upstream face of the Be target, as in the original PHITS input. The beam port
(the exit of the Bi aperture) is at `z = var_1 + var_2 + var_3 + var_4 + var_5 + var_9`
(122.31 cm for R-0223). The proton beam line (Al pipe, 7.5 cm outer and 5 cm inner radius)
starts 35 cm upstream. The cone is a single one-sheet `kz` surface: apex
`z = (var_6 (var_1+var_2+var_3) - 5 var_1) / (var_6 - 5)` and `tan²θ = ((var_6 - 5)/(var_2 + var_3))²`.
For this, `Segment` gained `r_out_hi` (a tapered outer boundary), and `BSAModel` gained
`surroundings="void"`. `csg_check()` finds no gaps or overlaps for R-0223, for S1-0307 and with
either reading of `var_7`.

| Material | Density (g/cm³) | Composition |
|---|---|---|
| Al | 2.6989 | Al |
| Be | 1.848 | Be |
| LiF | 2.635 | natural Li, F |
| B4C | 2.52 | natural B, C |
| Pb | 11.35 | Pb |
| PbF2 | 7.55 | PbF2 |
| Bi | 9.78 | Bi |

## Differences from the original optimization input

- **Exit plane.** The original input scores in a 0.1 cm void phantom behind the aperture.
  phitskit scores in its standard 1 cm port disc in the vacuum beyond the port, with the same
  aperture radius.
- **Energy range.** The tallies reach 40 MeV, not 20 MeV, so neutrons above 20 MeV are
  included.
- **Kerma constant.** The fast-neutron kerma uses `C = 1.535e-11`, from the total atoms per
  gram of tissue (`pk.kerma_constant`). The optimization used `C = 9.668e-12`, so phitskit's
  fast dose is expected to be about 1.59 times higher.
- **Proton source.** The source sits 0.5 cm inside the beam line, not on its first plane.

The published R-0223 values (10⁸ histories) are:

| φepi (cm⁻² s⁻¹) | φth/φepi | J/φ | Df/φ (Gy cm²) | Dγ/φ (Gy cm²) |
|---|---|---|---|---|
| 7.03 × 10⁸ | 0.0307 | 0.671 | 4.93 × 10⁻¹³ | 3.97 × 10⁻¹⁴ |

## Sources

- I. M. Ardana, Y. Sardjono, Optimization of a neutron beam shaping assembly design for BNCT and
  its dosimetry simulation based on MCNPX, Tri Dasa Mega 19(3) (2017) 121.
- Bayesian optimization of beam shaping assembly design for boron neutron capture therapy
  (manuscript and supplement: design variables in Table S1, results in Table S2).
