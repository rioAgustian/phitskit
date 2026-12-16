# Interactive 3D

`plot_3d()` turns any phantom into 3D surfaces you can handle with the mouse, in Jupyter or
in a stand-alone HTML page.

| Action | Mouse |
|---|---|
| Rotate | drag with the left button |
| Zoom | scroll wheel |
| Pan | drag with the right button |
| Hide or show a tissue | click its name in the legend (double-click: show only that one) |
| Identify an organ | hover over the surface |

Try it on the ORNL adult male bundled with phitskit:

<iframe src="../../../assets/interactive/ornl_amale_3d.html" width="100%" height="740"
        style="border: 1px solid #ddd; border-radius: 4px;" loading="lazy"></iframe>

[Open the demo in a new tab](../../assets/interactive/ornl_amale_3d.html)

## Usage

```python
pip install "phitskit[interactive] @ https://github.com/rioAgustian/phitskit/archive/refs/heads/main.zip"
```

```python
am = pk.load_ornl("AMALE")
fig = am.plot_3d(exclude_groups=["Soft tissue"], opacity={"Skin": 0.12})
fig.show()                                    # in Jupyter
fig.write_html("ornl_amale_3d.html")          # stand-alone page
```

The same call works for every phantom type:

```python
pk.load_mrcp("AM").plot_3d(exclude_groups=["Muscle", "Adipose / RST", "Breast", "Air"],
                           opacity={"Skin": 0.1})
pk.load_voxel("AF").plot_3d(include_groups=["Cortical bone", "Spongiosa"], view="left")
```

| Argument | Meaning |
|---|---|
| `include`, `exclude`, `include_groups`, `exclude_groups` | tissue selection, as in the other plot functions |
| `color_by` | `"group"` (one trace per tissue group), `"organ"` (one per organ) or `"value"` (with `values={id: value}`, e.g. organ doses) |
| `opacity` | one number, or `{name: opacity}` such as `{"Skin": 0.12}` |
| `resolution` | simplification grid in cm (default 0.6 MRCP, 0.4 voxel/ORNL); smaller is finer and heavier |
| `view` | initial camera: `"front"`, `"back"`, `"left"`, `"right"`, `"top"` |

## How the surfaces are made

- **MRCP:** the boundary triangles of each tissue's tetrahedra.
- **Voxel and ORNL:** marching cubes (scikit-image) on a lightly smoothed mask.

Each surface is then simplified by vertex clustering on a `resolution` grid, which keeps a
full-body view responsive in the browser. Typical sizes are 0.2–0.5 million triangles, or
5–13 MB of HTML with `include_plotlyjs="cdn"`.

!!! warning "ICRP phantoms"
    An exported HTML file contains the phantom surfaces. For the ICRP 110 and 145 phantoms,
    whose redistribution is not allowed, keep such files to yourself. The demo above uses the
    ORNL phantom bundled with phitskit.

The static alternative is [`plot_organ_3d`](plotting.md#3d-organ-surfaces). Run it with
`%matplotlib widget` (ipympl) in Jupyter to make it rotatable too, though it is slower for
large surfaces.
