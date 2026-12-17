# Phantoms: overview

phitskit reads three families of computational human phantoms and gives them one API.

| | ICRP 145 **mesh-type (MRCP)** | ICRP 110 **voxel** | **ORNL stylized** |
|---|---|---|---|
| Guide | [MRCP phantoms](mrcp.md) | [Voxel phantoms](voxel.md) | [ORNL stylized phantoms](ornl.md) |
| Source | your PHITS installation | your PHITS installation | bundled with phitskit |
| Load | `pk.load_mrcp("AM")` | `pk.load_voxel("AM")` | `pk.load_ornl("AMALE")` |

![Three generations of adult male phantoms](../../images/three_generations_AM.png)

Every phantom has the same methods, so the pages below apply to all three:

- [Plotting](plotting.md): planar cuts, orthogonal views, shaded projections and organ surfaces.
- [Interactive 3D](interactive.md): a rotatable model in the browser, saved as HTML.
- [Organ dose with PHITS](organ-dose.md): write the input, run PHITS, read the organ tally and
  map the dose onto the anatomy.
