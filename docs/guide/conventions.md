# Conventions

## Coordinates

All three phantom types use the same coordinate system, in **cm**:

| Axis | Positive direction |
|---|---|
| +x | towards the phantom's **left** |
| +y | **posterior** (towards the back) |
| +z | **superior** (towards the head) |

The phantoms stand upright. The ICRP phantoms are centred near the origin; the ORNL phantoms
have z = 0 at the base of the trunk (legs below, head above). In every phantom the liver lies
at −x and the spleen at +x, posterior.

### How the plots are oriented

| Plot | Orientation |
|---|---|
| Transverse cut (`axis="z"`) | anterior **up** (y axis inverted), phantom's right on the image left |
| Coronal cut (`axis="y"`) | head up, phantom's right on the image left |
| Sagittal cut (`axis="x"`) | head up, anterior on the left |
| Projection `"front"` | viewer in front (−y); phantom's right on the image left |
| Projection `"back"` | viewer behind (+y) |
| Projection `"left"` / `"right"` | viewer on the phantom's left (+x) / right (−x) |

Tick labels always show true coordinates, including on axes that are mirrored for display.

## Organ IDs

| Phantom | IDs | In PHITS |
|---|---|---|
| MRCP | 100–14000 (187 organs and sub-regions) | universe = cell = material number; `.ele` attribute |
| ICRP 110 voxel | 1–141 (`pk.ICRP110_ORGANS`) | universe = cell number; lattice values |
| ORNL stylised | the cell numbers of the input (e.g. 10 liver, 44 thyroid, 63 trunk) | cell number |

Because the PHITS region (cell) number equals the organ ID, `[t-deposit] mesh=reg` results map
directly onto every phantom type.

## Units

| Quantity | Unit |
|---|---|
| lengths, coordinates | cm |
| volume | cm³ |
| density | g/cm³ |
| mass | g (`Organ.mass`, `mass_g` column) |
| `[t-deposit] unit = 0` doses | Gy per source particle |

## Tissue groups

Every organ is assigned to one anatomical group by matching its name, case-insensitively, against
the patterns below. The first match wins. ORNL cells are grouped by
[`ornl_group`](../api/ornl.md#phitskit.ornl.ornl_group), which also uses the material
(lung, skeleton) and separates heart wall from heart contents (blood).
[`tissue_group(name)`](../api/organs.md#phitskit.organs.tissue_group) applies the rules, and
`pk.GROUP_COLORS` holds the colours.

| Colour | Group | Hex | Name patterns (regex) |
|---|---|---|---|
| <span class="swatch" style="background:#E3AE8C"></span> | `skin` | `#E3AE8C` | `^skin` |
| <span class="swatch" style="background:#B4554B"></span> | `muscle` | `#B4554B` | `^muscle` |
| <span class="swatch" style="background:#F3E2AE"></span> | `adipose/RST` | `#F3E2AE` | `^rst` |
| <span class="swatch" style="background:#F2BDC1"></span> | `breast` | `#F2BDC1` | `breast` |
| <span class="swatch" style="background:#F4EFE1"></span> | `cortical_bone` | `#F4EFE1` | `cortical|cotical` |
| <span class="swatch" style="background:#D8C39A"></span> | `spongiosa` | `#D8C39A` | `spongiosa|spogiosa` |
| <span class="swatch" style="background:#C4875A"></span> | `medullary_cavity` | `#C4875A` | `medullary` |
| <span class="swatch" style="background:#A7C7D9"></span> | `cartilage` | `#A7C7D9` | `cartilage` |
| <span class="swatch" style="background:#FFFFFF"></span> | `teeth` | `#FFFFFF` | `^teeth` |
| <span class="swatch" style="background:#8E1B22"></span> | `blood` | `#8E1B22` | `blood` |
| <span class="swatch" style="background:#B8343F"></span> | `heart` | `#B8343F` | `heart_wall` |
| <span class="swatch" style="background:#F1A7B5"></span> | `lungs` | `#F1A7B5` | `^lung`, `lung` |
| <span class="swatch" style="background:#6FA7D2"></span> | `airways` | `#6FA7D2` | `^et[12]|^bb\(|bronchi|trachea|oral_mucosa` |
| <span class="swatch" style="background:#D6C0DA"></span> | `brain/CNS` | `#D6C0DA` | `brain|spinal_cord|pituitary` |
| <span class="swatch" style="background:#4F86C6"></span> | `eyes` | `#4F86C6` | `eye|cornea|aqueous|vitreous` |
| <span class="swatch" style="background:#D88B6C"></span> | `GI_tract` | `#D88B6C` | `stomach|intestine|colon|rectum|oesophagus|gall_bladder` |
| <span class="swatch" style="background:#977552"></span> | `GI_contents` | `#977552` | `content` |
| <span class="swatch" style="background:#7A3B28"></span> | `liver` | `#7A3B28` | `liver` |
| <span class="swatch" style="background:#9C3757"></span> | `kidneys` | `#9C3757` | `kidney` |
| <span class="swatch" style="background:#6B2346"></span> | `spleen` | `#6B2346` | `spleen` |
| <span class="swatch" style="background:#E1B157"></span> | `pancreas` | `#E1B157` | `pancreas` |
| <span class="swatch" style="background:#E6D166"></span> | `urinary` | `#E6D166` | `bladder|ureter` |
| <span class="swatch" style="background:#6FB96F"></span> | `lymph_nodes` | `#6FB96F` | `lymph` |
| <span class="swatch" style="background:#3F9C93"></span> | `glands` | `#3F9C93` | `thyroid|thymus|adrenal|salivary|prostate|testis|ovar|uter|tonsil` |
| <span class="swatch" style="background:#C79F7C"></span> | `other_soft_tissue` | `#C79F7C` | anything not matched above |
| <span class="swatch" style="background:#E8F2FA"></span> | `air` | `#E8F2FA` | `^air` |
| <span class="swatch" style="background:#D9A08A"></span> | `soft_tissue` | `#D9A08A` | ORNL phantoms only: generic body tissue (legs, trunk, head and neck) |

Group names are the values accepted by `include_groups=` / `exclude_groups=`. They are listed in
`pk.TISSUE_GROUPS`. The older spellings (`"Adipose / RST"`, `"Cortical bone"`, ...)
are still accepted, see [Naming](#naming).

## Naming

Every user-facing name in phitskit (organ names, tissue groups, BSA materials, slabs and parts,
legend and hover labels in the viewers) follows one convention:

- **lowercase**, with **no spaces**: words are joined with `_`, and `" / "` becomes `/`;
- **acronyms and chemical symbols keep their capitals**: `RST`, `CNS`, `GI`, `ET`, `Pb`, `Be`,
  `CaF2`, `LiF`.

| Old | Now |
|---|---|
| `"Muscle"`, `"Breast"` | `"muscle"`, `"breast"` |
| `"Adipose / RST"` | `"adipose/RST"` |
| `"Cortical bone"`, `"GI tract"`, `"Brain / CNS"` | `"cortical_bone"`, `"GI_tract"`, `"brain/CNS"` |
| `"Femora_upper_cortical"`, `"Lymphatic_nodes_ET"` | `"femora_upper_cortical"`, `"lymphatic_nodes_ET"` |
| `"Pb reflector"`, `"CaF2 moderator"` (BSA parts) | `"Pb_reflector"`, `"CaF2_moderator"` |
| `"beryllium target"`, `"void (vacuum)"` (BSA materials) | `"beryllium_target"`, `"void"` |

Wherever a name is used to look something up (`include_groups=`, `exclude_groups=`,
`opacity={...}`, `pk.GROUP_COLORS[...]`, `ph.find(...)`), the match ignores case and spaces, so code
written with the old names keeps working. `pk.to_label(name)` converts any name to the
convention:

```python
pk.to_label("Adipose / RST")                    # 'adipose/RST'
pk.to_label("Pb gamma shield", chemical=True)   # 'Pb_gamma_shield'
```
