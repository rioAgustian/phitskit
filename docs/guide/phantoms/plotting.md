# Plotting

All four plot functions take an MRCP, voxel or ORNL phantom, and are also available as phantom
methods (`am.plot_slice(...)` is `pk.plot_slice(am, ...)`). Each one draws into a new figure or
into the matplotlib `ax=` you pass.

| Function | Shows | Returns |
|---|---|---|
| [`plot_slice`](../../api/plotting.md#phitskit.plotting.plot_slice) | one planar cut | `Axes` |
| [`plot_orthogonal`](../../api/plotting.md#phitskit.plotting.plot_orthogonal) | coronal + sagittal + transverse cuts through a point | `Figure` |
| [`plot_projection`](../../api/plotting.md#phitskit.plotting.plot_projection) | shaded 3D-like view of selected tissues | `Axes` |
| [`plot_organ_3d`](../../api/plotting.md#phitskit.plotting.plot_organ_3d) | 3D surfaces of organs | `Axes3D` |

## Publication style

```python
pk.use_style()
```

This sets serif fonts (Times New Roman when installed), inside tick marks on all four sides,
minor ticks, and 300 dpi with a tight bounding box for `savefig`. Call it once per session; it
changes matplotlib's global `rcParams`.

## Planar cuts

```python
am.plot_slice("z", 46)          # transverse: anterior up, phantom's right on the left
am.plot_slice("y", 0)           # coronal
am.plot_slice("x", 3.5)         # sagittal
am.plot_orthogonal((0, 0, 30))  # all three through (0, 0, 30) cm
```

For **MRCP** the cut is exact: every tetrahedron crossed by the plane becomes a filled
triangle or quadrilateral. For **voxel** phantoms the plane of voxels containing the coordinate
is drawn without interpolation. For **ORNL** phantoms the plane is evaluated directly from the
PHITS surfaces at `slice_resolution` (default 0.1 cm).

![Transverse series](../../images/transverse_series_AM.png)

Zoom with ordinary matplotlib calls. For transverse cuts, give the y-limits in reverse order to
keep anterior up:

```python
ax = am.plot_slice("z", 77.7, color_by="organ", legend=False)
ax.set_xlim(-10, 10); ax.set_ylim(4, -12)
```

`edges=True` outlines the cut tetrahedra (MRCP only), which is useful for checking the mesh.

## Colouring

`color_by` controls the colours in every plot function:

| `color_by` | Colour | Typical use |
|---|---|---|
| `"group"` (default) | anatomical colour of the organ's tissue group | anatomy figures; legend shown |
| `"organ"` | a distinct colour per organ ID | sub-structure (eye, airways, bone regions) |
| `"value"` | a scalar per organ through `cmap` | organ doses, masses, any organ property |

![Colour by organ](../../images/organ_colours_eye.png)

```python
# colour by any per-organ value, e.g. density
dens = {u: o.density for u, o in am.organs.items()}
am.plot_slice("y", 0, color_by="value", values=dens, cmap="viridis",
              value_label="Density (g/cm³)")

# PHITS organ doses on a log scale (see Organ dose with PHITS)
am.plot_slice("y", 0, color_by="value", values=dose, log=True,
              value_label="Absorbed dose (Gy/source)")
```

Organs without a value are drawn grey. The [tissue groups and colours](../conventions.md#tissue-groups)
are listed under Conventions.

## Selecting tissues

Every plot function accepts the same four selectors:

| Argument | Keeps / removes |
|---|---|
| `include=[ids]` | only these organ IDs |
| `exclude=[ids]` | everything except these organ IDs |
| `include_groups=[...]` | only these tissue groups |
| `exclude_groups=[...]` | everything except these tissue groups |

Organ IDs usually come from `ph.find(regex)` or `ph.ids_in_groups(group)`:

```python
outer    = ["Skin", "Muscle", "Adipose / RST", "Breast", "Lymph nodes", "Air"]
skeleton = ["Cortical bone", "Spongiosa", "Medullary cavity", "Cartilage", "Teeth"]

am.plot_projection("front", exclude_groups=outer)               # organs + skeleton
am.plot_projection("left",  include_groups=skeleton)            # skeleton only
am.plot_projection("front", exclude_groups=outer + skeleton + ["Blood"])   # soft organs
am.plot_slice("z", 30, include=am.find("Liver|Kidney|Spleen"))  # only three organs
```

## Shaded 3D-like views

```python
am.plot_projection("front")     # also "back", "left", "right"
```

`plot_projection` draws the first surface of the selection seen along the viewing direction.
The light comes from the upper left.

- **MRCP:** an orthographic z-buffer of the selection's boundary triangles, shaded with their
  true normals. `pixel=` sets the image resolution (default 0.25 cm). A full-body view takes
  about 4 s.
- **Voxel:** the first voxel hit along each grid line, shaded with normals from the smoothed
  depth map, which softens the voxel staircase. It takes under 1 s.
- **ORNL:** as voxel, then the exact surfaces are re-evaluated along each ray, so shells thinner
  than a voxel (the skin) stay visible. An adult takes 1–2 s.

`view="left"` means the viewer stands on the phantom's left side (+x). In the front view the
phantom's right side appears on the image left. `shading=False` gives flat colours.

## 3D organ surfaces

```python
am.plot_organ_3d(["^Liver", "Kidney", "Spleen", "Pancreas"])     # regex names
am.plot_organ_3d("Lungs", alpha=0.6, azim=-60, elev=15)          # a tissue group
vam.plot_organ_3d([95, 127])                                     # organ IDs
```

These use matplotlib's `Poly3DCollection`: boundary triangles for MRCP and exposed voxel faces
for voxel and ORNL phantoms. Matplotlib's 3D renderer is slow for very large surfaces, so each organ is
randomly thinned to `max_faces` (default 300 000). Single organs and small groups work best.

![Organ surfaces](../../images/organ_surfaces_3d.png)

## Combining figures

```python
fig, axs = plt.subplots(1, 3, figsize=(14, 9))
am.plot_projection("front", ax=axs[0], legend=False, title=False)
am.plot_projection("front", ax=axs[1], exclude_groups=outer, legend=False, title=False)
am.plot_projection("left",  ax=axs[2], include_groups=skeleton, title=False)
for a, t in zip(axs, ["Skin", "Organs", "Skeleton"]):
    a.set_title(t)
fig.savefig("mrcp_am_views.png")
```

`pk.group_legend(ax, groups)` adds a tissue-group legend to any axes.
