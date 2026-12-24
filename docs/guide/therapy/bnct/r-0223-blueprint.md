# R-0223 blueprint

This page gives the size of every component of the
[optimized Ardana & Sardjono BSA](ardana-sardjono.md), design **R-0223**, so that others can
rebuild it in any Monte Carlo code or adapt it to their own beam.

[Download the blueprint (PDF, A3, 5 sheets)](../../../images/blueprint/R-0223_blueprint.pdf){ .md-button .md-button--primary }
[Download the parts list (CSV)](../../../images/blueprint/R-0223_parts.csv){ .md-button }

All sizes are in cm. All parts are concentric with the beam axis. The beam travels along +z, and
`z = 0` is the upstream face of the Be target.

!!! warning "This is the simulation geometry, not a construction drawing"
    Target cooling, the vacuum window, joints, gaps, supports and alloy grades are not in the
    model. The sizes are the optimizer's output; no tolerance study has been made. A builder must
    design these items and simulate the result again.

## Sheets

Select a sheet to enlarge it. Blue values are the design variables `var_1` to `var_9`, black
values are fixed sizes of the study's PHITS input, and gray values in parentheses are calculated
from the others.

### Sheet 1: general assembly

[![General assembly of R-0223 with overall sizes, in section and seen from the beam port](../../../images/blueprint/R-0223_sheet_1.png)](../../../images/blueprint/R-0223_sheet_1.png)

### Sheet 2: moderators, filters and aperture

[![Detail of the moderator cone, the filters and the aperture of R-0223](../../../images/blueprint/R-0223_sheet_2.png)](../../../images/blueprint/R-0223_sheet_2.png)

### Sheet 3: target and filter stack

[![Details of the target and of the filter stack of R-0223](../../../images/blueprint/R-0223_sheet_3.png)](../../../images/blueprint/R-0223_sheet_3.png)

### Sheet 4: component drawings

[![Each of the 12 parts of R-0223 with its sizes](../../../images/blueprint/R-0223_sheet_4.png)](../../../images/blueprint/R-0223_sheet_4.png)

### Sheet 5: parts list, materials and notes

[![Parts list, materials and notes of the R-0223 blueprint](../../../images/blueprint/R-0223_sheet_5.png)](../../../images/blueprint/R-0223_sheet_5.png)

## Parts list

| Part | Outer Ø | Inner Ø | Length | z | Mass (kg) |
|---|---|---|---|---|---|
| 1. Proton beam pipe, Al | 15 | 10 | 35 | -35 to 0 | 9.274 |
| 2. Target, Be | 12 | solid | 0.5 | 0 to 0.5 | 0.105 |
| 3. Moderator 1, Al | 48.3 | pocket 12 | 59.68 | 0 to 59.68 | 295 |
| 4. Moderator 2 (cone), Al | 48.3 to 17.7959 | solid | 29.26 | 59.68 to 88.94 | 72.5 |
| 5. Fast-neutron filter (cone), LiF | 17.7959 to 10 | solid | 7.478 | 88.94 to 96.418 | 3.068 |
| 6. Thermal-neutron filter, B4C | 10 | solid | 0.1329 | 96.418 to 96.5509 | 0.026 |
| 7. Gamma filter, Pb | 10 | solid | 2.962 | 96.5509 to 99.5129 | 2.640 |
| 8. Reflector, PbF2 | 118.08 | stepped (sheet 4) | 126.9149 | -27.402 to 99.5129 | 9,417 |
| 9. Gamma shield, sleeve, Pb | 133.276 | 118.08 | 126.9149 | -27.402 to 99.5129 | 4,321 |
| 10. Gamma shield, rear plate, Pb | 133.276 | 15 | 7.598 | -35 to -27.402 | 1,188 |
| 11. Gamma shield, front plate, Pb | 133.276 | 11 | 22.8 | 99.5129 to 122.3129 | 3,586 |
| 12. Beam aperture tube, Bi | 11 | 10 | 22.8 | 99.5129 to 122.3129 | 3.678 |

- Parts 4 and 5 share one straight cone: 24.15 cm radius at `z = 59.68`, 5 cm radius at
  `z = 96.418`, half angle 27.531°.
- `var_7` is a radial margin over `var_6`: the reflector radius is 24.15 + 34.89 = 59.04 cm.
- Parts 9, 10 and 11 are one lead region in the simulation. The split is a drawing choice.
- Masses are calculated from the volumes and the [densities of the model](ardana-sardjono.md#geometry-and-coordinates).
  Li and B are natural, not enriched.

## Make it your own

Change any size and check the new geometry before the PHITS run:

```python
import phitskit as pk

bsa = pk.ardana_sardjono_bsa(var_1=55.0, var_6=22.0, target_radius=7.0)   # the rest stays R-0223
bsa.model().csg_check()                       # gaps and overlaps must be 0
bsa.model().table()                           # every cell with its sizes
pk.write_bsa_input("my_bsa.inp", bsa)         # the PHITS input
res = pk.simulate_bsa(bsa)                    # needs PHITS
res.criteria()
```

To check a rebuilt R-0223, compare its beam with the
[published values](ardana-sardjono.md#differences-from-the-original-optimization-input), and note
the different kerma constant described there.

The sheets are drawn from the phitskit model by
[`tools/bsa_blueprint.py`](https://github.com/rioAgustian/phitskit/blob/main/tools/bsa_blueprint.py).
