# MRCP phantoms (ICRP 145)

The ICRP Publication 145 adult **mesh-type reference computational phantoms** (MRCP-AM, MRCP-AF)
are tetrahedral meshes. PHITS reads them as a `LAT=3` tetrahedral universe with `tfile=`.

## Files

PHITS keeps them in `<PHITSPATH>/sample/icrp/mrcp/phantoms`:

| File | Content | Read by |
|---|---|---|
| `MRCP-AM.node` | node coordinates (cm), TetGen format | [`read_node`](../../api/tetmesh.md#phitskit.tetmesh.read_node) |
| `MRCP-AM.ele` | tetrahedra: 4 node IDs + organ ID | [`read_ele`](../../api/tetmesh.md#phitskit.tetmesh.read_ele) |
| `MRCP-AM.cell` | PHITS `[Cell]` block: cell, material, density, `u=`, `VOL=` | [`read_cell_file`](../../api/organs.md#phitskit.organs.read_cell_file) |
| `MRCP-AM.material` | PHITS `[Material]` block, with `$ Name density g/cm3` comments | [`read_material_names`](../../api/organs.md#phitskit.organs.read_material_names) |

The adult female uses `MRCP-AF.*`. Organ IDs run from 100 to 14000. Each ID is also the cell,
material and universe number. Some organs are split into sub-regions: for example
`ET2(0-40)` … `ET2(65-Surface)` are the 40 µm-resolved airway layers (IDs 400–405).

## Loading

```python
am = pk.load_mrcp("AM")                              # from PHITSPATH
af = pk.load_mrcp("AF", phits_path="D:/phits")
am = pk.load_mrcp("AM", phantom_dir="E:/phantoms")   # folder with MRCP-AM.* directly
am = pk.load_mrcp("AM", cache=False)                 # always parse the text files
```

The first load takes about 20 s per phantom; later loads take about 1 s from the cache
(see [Installation](../../installation.md#cache-folder)).

## The phantom object

[`mrcp_phantom`](../../api/phantoms.md#phitskit.phantom.mrcp_phantom) holds:

| Attribute | Meaning |
|---|---|
| `mesh` | a [`tet_mesh`](../../api/tetmesh.md#phitskit.tetmesh.tet_mesh): `nodes` (M, 3) float32 cm, `tets` (N, 4) int32 0-based, `tags` (N,) organ IDs |
| `organs` | `{organ_id: organ}` from `.cell` + `.material` |
| `sex` | `"AM"` or `"AF"` |
| `files` | paths of the four source files |
| `bounds` | `[[xmin, ymin, zmin], [xmax, ymax, zmax]]` cm |

```python
am.mesh.n_tets, am.mesh.n_nodes        # (8233413, 1222593)
vols = am.tag_volumes()                # volumes from the tetrahedra, cm³
liver = am.mask(include=am.find("^Liver"))   # boolean mask over tetrahedra
am.mesh.tets[liver].shape
```

### Organ volumes and masses

Volumes in the organ table come from `VOL=` in the `.cell` file. They agree with the volumes
computed from the tetrahedra to better than 0.13 %. The total masses are 73.0 kg (AM) and
60.0 kg (AF), the ICRP reference values:

```python
v_mesh = am.tag_volumes()
max(abs(v_mesh[u] - o.volume) / o.volume for u, o in am.organs.items() if o.volume)
sum(o.mass for o in am.organs.values()) / 1000      # 73.0
```

!!! note "Blood is included in the MRCP organ masses"
    The MRCP organs include their regional blood content (ICRP 145, Chapter 4). The MRCP-AM
    liver therefore weighs 2.36 kg, against the blood-free 1.80 kg of the ICRP 110 voxel phantom.
    See [Voxel vs. MRCP](voxel.md#voxel-vs-mrcp).

## Working with the mesh directly

[`tet_mesh`](../../api/tetmesh.md#phitskit.tetmesh.tet_mesh) is independent of the ICRP data and
works for any PHITS tetrahedral geometry:

```python
from phitskit import tet_mesh

mesh = tet_mesh.load("my_model.node", "my_model.ele")   # cached like the MRCP
poly, tags, idx, axes = mesh.slice("z", 10.0)          # exact cut polygons (K, 4, 2)
faces = mesh.boundary_faces(mesh.tags == 2)            # outer surface of universe 2
```

To draw a custom tetrahedral model with the phitskit plotting functions, wrap it in
`mrcp_phantom(mesh, organs)` with an `organs` dict of [`organ`](../../api/organs.md#phitskit.organs.organ)
objects.
