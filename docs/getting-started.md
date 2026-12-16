# Getting started

This page loads a phantom, looks at its organs and draws the three standard views.
For more detail see the user guide.

## 1. Load a phantom

```python
import matplotlib.pyplot as plt
import phitskit as pk

pk.use_style()                    # serif fonts, inside ticks on all four sides

am  = pk.load_mrcp("AM")          # ICRP 145 mesh-type, adult male
vaf = pk.load_voxel("AF")         # ICRP 110 voxel, adult female
ph  = pk.load_phantom("voxel", "AM")   # choose the type with a string
```

```text
>>> am
<MRCPPhantom AM: 8,233,413 tetrahedra, 1,222,593 nodes, 187 organs/tissues,
 bbox x[-28.7,27.1] y[-13.6,15.5] z[-87.9,88.1] cm>
>>> pk.load_voxel("AM")
<VoxelPhantom AM (ICRP 110): 254x127x222 voxels of 0.2137x0.2137x0.8000 cm,
 141 organs/tissues, bbox x[-27.1,27.1] y[-13.6,13.6] z[-88.8,88.8] cm>
```

## 2. Explore the organs

```python
tab = am.organ_table()            # pandas DataFrame indexed by organ ID
tab.head()

am.find("Liver")                  # [9500]       organ IDs whose name matches (regex)
am.find("Kidney")                 # [8900, 9000, 9100, 9200, 9300, 9400]
am.organs[9500].mass              # 2360.0 g
am.ids_in_groups("Lungs")         # IDs in a tissue group

# total mass by tissue group, kg
(tab.groupby("group")["mass_g"].sum() / 1000).sort_values(ascending=False)
```

Each organ is an [`Organ`](api/organs.md#phitskit.organs.Organ) with `id`, `name`,
`density` (g/cm³), `volume` (cm³), `mass` (g), `group` and `color`.

## 3. Draw it

```python
am.plot_orthogonal(point=(0, 0, 30))           # coronal + sagittal + transverse
am.plot_slice("z", 46)                         # one transverse cut (thorax)
am.plot_projection("front")                    # skin surface
am.plot_projection("front",                    # organs and skeleton
                   exclude_groups=["Skin", "Muscle", "Adipose / RST", "Breast",
                                   "Lymph nodes", "Air"])
am.plot_organ_3d(["^Liver", "Kidney", "Spleen"])
plt.show()
```

![Skeleton and organs](images/skeleton_and_organs.png)

Every plotting method accepts an existing matplotlib `ax=`, so figures can be combined freely:

```python
fig, axs = plt.subplots(1, 2, figsize=(10, 9))
am.plot_projection("front", ax=axs[0], legend=False)
pk.load_voxel("AM").plot_projection("front", ax=axs[1])
fig.savefig("am_mrcp_vs_voxel.png")          # 300 dpi with pk.use_style()
```

## 4. Next

- [MRCP phantoms](guide/phantoms/mrcp.md): files, organ table and mesh access
- [Voxel phantoms](guide/phantoms/voxel.md): lattice geometry and the ICRP 110 organ list
- [Plotting](guide/phantoms/plotting.md): every option of the four plot functions
- [Organ dose with PHITS](guide/phantoms/organ-dose.md): write inputs, run PHITS, map organ doses
