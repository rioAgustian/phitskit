# Voxel phantoms (ICRP 110)

The ICRP Publication 110 adult reference computational phantoms are segmented CT voxel models.
PHITS models them as a **repeated lattice** (`lat=1`) of one unit voxel. Each lattice element
holds a universe number equal to the ICRP 110 **organ ID** (1–141).

![Voxel phantoms, front views](../../images/voxel_front_views.png)

## Files

PHITS keeps them in `<PHITSPATH>/sample/icrp/voxel`:

| File | Content |
|---|---|
| `male.inp` / `female.inp` | complete PHITS input: `[Material]`, `[Mat Name Color]`, organ cells (`u=` 1–141), lattice cell with `fill=`, unit-voxel surfaces, `[Volume]` |
| `male-lattice.inp` / `female-lattice.inp` | the lattice: one universe number per voxel, x fastest, then y, then z |
| `organ-cell.xls` | organ ↔ cell table and cell volumes |

| | AM | AF |
|---|---|---|
| Lattice | 254 × 127 × 222 | 299 × 137 × 348 |
| Voxel size (cm) | 0.2137 × 0.2137 × 0.8 | 0.1775 × 0.1775 × 0.484 |
| Total mass | 73.15 kg | 60.03 kg |

phitskit reads the geometry from the input itself: the `lat=1` cell, its `fill=` range, and the
`px`/`py`/`pz` planes of the unit voxel and the lattice box. So it also works with modified
voxel inputs that use the same structure.

## Loading

```python
vam = pk.load_voxel("AM")                           # from PHITSPATH
vaf = pk.load_voxel("AF", voxel_dir="E:/icrp/voxel")
ph  = pk.load_phantom("voxel", "AM")                # same result
```

## The phantom object

[`voxel_phantom`](../../api/phantoms.md#phitskit.voxel.voxel_phantom) holds:

| Attribute | Meaning |
|---|---|
| `labels` | (nx, ny, nz) uint16 organ IDs; 0 = outside the body |
| `spacing` | voxel size (dx, dy, dz) in cm |
| `origin` | lower corner of voxel (0, 0, 0) in cm |
| `organs` | `{organ_id: organ}` (names from the ICRP 110 list, densities from the input) |
| `geometry` | everything parsed from the input (see [`read_voxel_input`](../../api/phantoms.md#phitskit.voxel.read_voxel_input)) |

```python
vam.labels.shape                    # (254, 127, 222)
i = vam.index_of("z", 46.0)         # lattice index of the plane containing z = 46 cm
z = vam.centers("z")                # voxel-center coordinates
liver = vam.labels == 95            # boolean volume
liver.sum() * vam.voxel_volume      # cm³
sel = vam.mask_volume(exclude_groups=["skin", "muscle"])   # selection as a volume
```

The universe used for the space around the body (555 in the PHITS files) is a void cell. It is
stored as 0.

### Organ names

PHITS's voxel input has no organ names, only cell numbers. phitskit uses the ICRP 110 organ-ID
list, available as `pk.ICRP110_ORGANS` (for example 95 `Liver`, 61 `Brain`, 88
`Blood_in_heart_chamber`, 128 `Teeth`). The voxel-counted volumes agree with the `[Volume]`
section of the PHITS input to better than 10⁻¹⁰.

![Voxel orthogonal cuts](../../images/voxel_orthogonal_AM.png)

## Voxel vs. MRCP

The MRCP were derived from the ICRP 110 voxel phantoms. They keep the reference organ masses
while resolving thin structures that voxels cannot represent: skin, airway and gut walls, and
the eye lens.

![Voxel vs MRCP, AM](../../images/voxel_vs_mrcp_AM.png)

![Eyes, voxel vs MRCP](../../images/eyes_voxel_vs_mrcp.png)

Masses by tissue group (adult male) mostly agree within a few per cent. The large differences
have clear causes:

| Group | Voxel AM (kg) | MRCP AM (kg) | Why |
|---|---|---|---|
| liver | 1.800 | 2.360 | MRCP organ masses include regional blood (ICRP 145, Ch. 4) |
| spleen | 0.150 | 0.228 | as above |
| kidneys | 0.310 | 0.422 | as above |
| blood | 0.881 | 1.854 | MRCP models the large arteries and veins explicitly |
| airways | 0.152 | 0.055 | MRCP models thin target layers; voxel airways are thick voxelized volumes |
| lungs | 1.201 | 1.199 | — |
| cortical_bone | 4.399 | 4.444 | — |

Notebook [`02_ICRP110_voxel_vs_MRCP`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/02_ICRP110_voxel_vs_MRCP.ipynb)
reproduces this table for all groups.
