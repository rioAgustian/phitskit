# Interactive 3D BSA

`bsa.plot_3d()` turns a beam shaping assembly into a 3D model you can handle with the mouse, in
Jupyter or in a stand-alone HTML page. The assembly is coaxial, so phitskit turns every cell
boundary of the PHITS model about the beam axis and removes a wedge so that the moderator,
filters and collimator are visible inside.

| Action | Mouse |
|---|---|
| Rotate | drag with the left button |
| Zoom | scroll wheel |
| Pan | drag with the right button |
| Hide or show a material | click its name in the legend (double-click: show only that one) |
| Identify a part | hover over the surface (material, density and the parts made of it) |

The red line is the proton beam and the dashed red circle is the beam port.

=== "Kansai BNCT Medical Center"

    <iframe src="../../../../assets/interactive/kansai_bsa_3d.html" width="100%" height="700"
            style="border: 1px solid #ddd; border-radius: 4px;" loading="lazy"
            title="Interactive 3D Kansai BSA"></iframe>

    [Open in a new tab](../../../assets/interactive/kansai_bsa_3d.html). The polyethylene shield is
    drawn at 35 % opacity.

=== "Optimized Ardana & Sardjono"

    <iframe src="../../../../assets/interactive/ardana_sardjono_bsa_3d.html" width="100%" height="700"
            style="border: 1px solid #ddd; border-radius: 4px;" loading="lazy"
            title="Interactive 3D optimized Ardana & Sardjono BSA"></iframe>

    [Open in a new tab](../../../assets/interactive/ardana_sardjono_bsa_3d.html)

## Usage

```python
pip install "phitskit[interactive]"
```

```python
import phitskit as pk

bsa = pk.load_bsa("kansai")                       # or "ardana-sardjono"
fig = bsa.plot_3d(opacity={"polyethylene": 0.35})
fig.show()                                        # in Jupyter
fig.write_html("kansai_bsa_3d.html", include_plotlyjs="cdn")   # stand-alone page, ~0.4 MB
```

Changed parameters are drawn as they are, so a design variant can be checked by eye before it
is simulated:

```python
pk.load_bsa("kansai", collimator_diameter=15, t_caf2=20).plot_3d(cutaway=180, view="side")
pk.load_bsa("ardana-sardjono").plot_3d(exclude=["Pb", "void", "air"])   # without the Pb shield
```

| Argument | Meaning |
|---|---|
| `cutaway` | opening in degrees of the removed wedge (default 90; 0 is the closed assembly, 180 a half section) |
| `cut_angle` | direction of the middle of the removed wedge, in degrees from +x towards +y (default 135, facing the camera) |
| `exclude` | material keys not drawn (default `("air", "void")`); the names are in the `key` column of `bsa.materials()`: `"Pb"`, `"Al"`, `"PbF2"`, `"polyethylene"`, ... |
| `opacity` | one number, or `{material: opacity}` such as `{"Pb": 0.35, "polyethylene": 0.3}` |
| `n_phi` | segments of a full turn (default 96) |
| `beam` | draw the proton beam and the beam port (default `True`) |
| `view` | initial camera: `"iso"`, `"side"`, `"top"` or `"port"` (looking into the port) |

The axes are the PHITS axes of the model, with the beam (+z) drawn horizontally. The same view is
available for any custom coaxial assembly through `bsa_model.plot_3d()` or `pk.plot_bsa_3d(model)`,
and the meshes themselves through `pk.bsa_meshes(bsa)`. The flat section from `bsa.plot()`
remains the reference drawing with exact dimensions.
