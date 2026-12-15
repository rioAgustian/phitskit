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
| <span class="swatch" style="background:#E3AE8C"></span> | Skin | `#E3AE8C` | `^skin` |
| <span class="swatch" style="background:#B4554B"></span> | Muscle | `#B4554B` | `^muscle` |
| <span class="swatch" style="background:#F3E2AE"></span> | Adipose / RST | `#F3E2AE` | `^rst` |
| <span class="swatch" style="background:#F2BDC1"></span> | Breast | `#F2BDC1` | `breast` |
| <span class="swatch" style="background:#F4EFE1"></span> | Cortical bone | `#F4EFE1` | `cortical|cotical` |
| <span class="swatch" style="background:#D8C39A"></span> | Spongiosa | `#D8C39A` | `spongiosa|spogiosa` |
| <span class="swatch" style="background:#C4875A"></span> | Medullary cavity | `#C4875A` | `medullary` |
| <span class="swatch" style="background:#A7C7D9"></span> | Cartilage | `#A7C7D9` | `cartilage` |
| <span class="swatch" style="background:#FFFFFF"></span> | Teeth | `#FFFFFF` | `^teeth` |
| <span class="swatch" style="background:#8E1B22"></span> | Blood | `#8E1B22` | `blood` |
| <span class="swatch" style="background:#B8343F"></span> | Heart | `#B8343F` | `heart_wall` |
| <span class="swatch" style="background:#F1A7B5"></span> | Lungs | `#F1A7B5` | `^lung`, `lung` |
| <span class="swatch" style="background:#6FA7D2"></span> | Airways | `#6FA7D2` | `^et[12]|^bb\(|bronchi|trachea|oral_mucosa` |
| <span class="swatch" style="background:#D6C0DA"></span> | Brain / CNS | `#D6C0DA` | `brain|spinal_cord|pituitary` |
| <span class="swatch" style="background:#4F86C6"></span> | Eyes | `#4F86C6` | `eye|cornea|aqueous|vitreous` |
| <span class="swatch" style="background:#D88B6C"></span> | GI tract | `#D88B6C` | `stomach|intestine|colon|rectum|oesophagus|gall_bladder` |
| <span class="swatch" style="background:#977552"></span> | GI contents | `#977552` | `content` |
| <span class="swatch" style="background:#7A3B28"></span> | Liver | `#7A3B28` | `liver` |
| <span class="swatch" style="background:#9C3757"></span> | Kidneys | `#9C3757` | `kidney` |
| <span class="swatch" style="background:#6B2346"></span> | Spleen | `#6B2346` | `spleen` |
| <span class="swatch" style="background:#E1B157"></span> | Pancreas | `#E1B157` | `pancreas` |
| <span class="swatch" style="background:#E6D166"></span> | Urinary | `#E6D166` | `bladder|ureter` |
| <span class="swatch" style="background:#6FB96F"></span> | Lymph nodes | `#6FB96F` | `lymph` |
| <span class="swatch" style="background:#3F9C93"></span> | Glands | `#3F9C93` | `thyroid|thymus|adrenal|salivary|prostate|testis|ovar|uter|tonsil` |
| <span class="swatch" style="background:#C79F7C"></span> | Other soft tissue | `#C79F7C` | anything not matched above |
| <span class="swatch" style="background:#E8F2FA"></span> | Air | `#E8F2FA` | `^air` |
| <span class="swatch" style="background:#D9A08A"></span> | Soft tissue | `#D9A08A` | ORNL phantoms only: generic body tissue (legs, trunk, head and neck) |

Group names are the values accepted by `include_groups=` / `exclude_groups=`. They are listed in
`pk.TISSUE_GROUPS`.
