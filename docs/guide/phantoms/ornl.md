# ORNL stylised phantoms

The ORNL family (Cristy & Eckerman 1987; Eckerman, Cristy & Ryman 1996) describes the body and
its organs with **quadric surfaces**: planes, ellipsoids, elliptical cylinders, truncated cones and
tori. There are seven members:

| Name | Aliases | Phantom |
|---|---|---|
| `NEWB` | `"newborn"`, `0` | Newborn |
| `AGE01` | `1`, `"1y"` | 1 year |
| `AGE05` | `5`, `"5y"` | 5 years |
| `AGE10` | `10`, `"10y"` | 10 years |
| `AGE15` | `15`, `"15y"` | 15 years |
| `AFEMALE` | `"AF"`, `"female"` | Adult female |
| `AMALE` | `"AM"`, `"male"` | Adult male |

![ORNL family](../../images/ornl_family.png)

## Files

**All seven phantoms are bundled with phitskit** as PHITS inputs (`phitskit/data/ornl`), so
`pk.load_ornl("AMALE")` works with no setup. They were converted with
[`tools/mcnp2phits.py`](https://github.com/rioAgustian/phitskit/blob/main/tools/mcnp2phits.py)
from the MCNP-4B input files of Krstić and Nikezić (2007). **Cite them** when you use these
phantoms (see [How to cite](#how-to-cite)).

To use your own or corrected inputs instead, point phitskit at a folder with one sub-folder per
phantom, in any letter case:

```text
ORNL_phantoms/
    NEWB/NEWB_phits.inp
    Age01/Age01_phits.inp
    AGE05/AGE05_phits.inp     AGE10/…     AGE15/…
    AFEMALE/AFEMALE_phits.inp
    AMALE/AMALE_phits.inp
```

Pass that folder with `ornl_dir=`, or set the `ORNL_PHANTOMS` environment variable once. Any
single input can also be loaded with `file=`. The order of precedence is `file=`, then
`ornl_dir=`, then `ORNL_PHANTOMS`, then the bundled inputs.

```python
am  = pk.load_ornl("AMALE")                        # bundled inputs
p5  = pk.load_ornl(5)
nb  = pk.load_phantom("ornl", "newborn")
own = pk.load_ornl("AMALE", ornl_dir="D:/ORNL_phantoms")
toy = pk.load_ornl("AMALE", file="my_variant/AMALE_phits.inp")
```

## How to cite

The phantom definitions are from ORNL; the MCNP input files are by Krstić and Nikezić, who
provide them free of charge and ask users to cite their papers. When you use the bundled ORNL
phantoms, cite:

- M. Cristy and K. F. Eckerman, ORNL/TM-8381, Oak Ridge National Laboratory (1987).
- K. F. Eckerman, M. Cristy and J. C. Ryman, *The ORNL mathematical phantom series*, ORNL (1996).
- D. Krstić and D. Nikezić, *Health Physics* 91(3), 249–257 (2006).
- D. Krstić and D. Nikezić, *Computer Physics Communications* 176, 33–37 (2007).
  doi:10.1016/j.cpc.2006.06.016
- D. Krstić and D. Nikezić, *Nucl. Instrum. Methods A* 580(1), 540–543 (2007).
- D. Krstić and D. Nikezić, *Acta Physica Polonica A* 119(3), 279 (2011), the authors'
  correction of geometry errors in these inputs. doi:10.12693/APhysPolA.119.279
- phitskit (this package).

The inputs are distributed as converted, without corrections. Known issues found with the audit
below are listed in
[`phitskit/data/ornl/README.md`](https://github.com/rioAgustian/phitskit/blob/main/src/phitskit/data/ornl/README.md).

## How the geometry is read

The input's own geometry is evaluated in numpy by [`phitskit.csg`](../../api/ornl.md#phitskit.csg):

- **Surfaces:** `p` (4 coefficients or 3 points), `px py pz`, `s so sx sy sz`, `sq`, `gq`,
  `cx cy cz`, `c/x c/y c/z`, `kx ky kz` (with optional sheet), `tx ty tz`; continuation lines
  are joined.
- **Transforms:** `[Transform]` `TRn` cards (*M* = 1 or −1) on surfaces.
- **Cells:** intersection (blank), union (`:`), parentheses, complement `#n` and `#(...)`, with
  intersection binding tighter than union, as in PHITS and MCNP.

Tested against PHITS's own `[T-Gshow]` output for all seven phantoms, the material maps agree on
**99.0–99.9 %** of pixels. The rest are boundary pixels, where gshow draws at 0.5 cm.

Organ cells are the cells that are not void, outer void, air or the source. Names come from the
`$` comment on each cell card. A cell called only `contents` takes the name of the cell before it
(e.g. `stomach contents`).

## Voxelisation, cuts and views

On first load the geometry is **voxelised** (default 0.2 cm, 4–40 s per phantom) and cached.
The voxel grid is used for volumes and for the 3D-like views. Two steps keep the figures exact:

- **Planar cuts** are evaluated directly from the surfaces at `slice_resolution` (default 0.1 cm):
  `am.plot_slice("z", 50, slice_resolution=0.05)`.
- **Projections** take the first voxel hit, then re-evaluate the exact geometry along each ray in
  1/8-voxel steps ([`refine_projection`](../../api/ornl.md#phitskit.ornl.ORNLPhantom.refine_projection)).
  Shells thinner than a voxel, such as the ORNL skin (about 0.2 cm), are therefore never lost.

![ORNL adult male, orthogonal cuts](../../images/ornl_orthogonal_AM.png)

![Organs and skeleton](../../images/ornl_organs.png)

The ORNL body tissue (muscle and fat together, in cells such as *legs*, *trunk*, *head and neck*) is
the tissue group **`soft_tissue`**. Hide it with `exclude_groups=["skin", "soft_tissue"]` to reveal
the organs.

## Geometry audit

Because phitskit evaluates the same surfaces as PHITS, it can check a converted input
**before** any transport run:

| Check | How |
|---|---|
| Overlapping cells and gaps | `ph.check`: counts of voxels in more than one cell / in no cell, and which cell pairs overlap where |
| Volumes vs. `[Volume]` | `ph.volume_check()`: geometry volume, `[Volume]` entry and their ratio per organ |
| Left/right symmetry | `ph.left_right_check()`: organ volume on each side of x = 0 |

```python
am.check
# {'overlap_voxels': 0, 'undefined_voxels': 0, 'total_voxels': 22499750, 'overlap_pairs': ''}
am.volume_check().sort_values("ratio").head()
am.left_right_check(min_volume=0.05).loc[[44, 45, 50]]       # thyroid, kidneys, adrenals
```

!!! warning "Why the `[Volume]` check matters"
    With `[t-deposit] unit = 0`, PHITS converts deposited energy to dose with the mass from the
    `[Volume]` section. If an entry differs from the true cell volume, the organ dose is wrong by
    the same factor.

Read a volume ratio in context. A ratio that is the same in all seven phantoms (for example
legs ≈ 0.75, trunk ≈ 0.70) means the `[Volume]` entry describes a larger region than the cell. A
ratio far off in one phantom only usually points to a typo in a surface card. Notebook
[`03_ORNL_stylised_phantoms`](https://github.com/rioAgustian/phitskit/blob/main/notebooks/03_ORNL_stylised_phantoms.ipynb)
runs all three checks on the family and lists the outliers.

![ORNL transverse cuts](../../images/ornl_transverse.png)

## Three generations of reference phantoms

![ORNL vs ICRP 110 vs ICRP 145](../../images/three_generations_AM.png)

## PHITS input

[`write_ornl_input`](../../api/phits.md#phitskit.phits_io.write_ornl_input) re-uses the phantom
input's own `[Source]`, `[Material]`, `[Transform]`, `[Surface]`, `[Cell]` and `[Volume]` with
`infl:{file}[n1-n2]`. A correction made in the phantom file is therefore picked up automatically:

```python
inp = pk.write_ornl_input("runs/ORNL-AMALE_dose.inp", "AMALE", mode="dose",
                          maxcas=100000, maxbch=10)              # organ doses, Gy/source
inp = pk.write_ornl_input("runs/ORNL-AGE05_gshow.inp", "AGE05", mode="gshow")
inp = pk.write_ornl_input("runs/ORNL-AF_n.inp", "AF", mode="dose",
                          source={"s-type": 1, "proj": "neutron", "e0": 1.0, "r0": 0,
                                  "x0": 0, "y0": -100, "z0": 40, "z1": 40, "dir": "all"})
```

With `source=None` (the default) the input's own `[Source]` is used, together with its source
cell.
