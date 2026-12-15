# Data and citation

## The phantoms are not part of phitskit

Both ICRP phantom sets are distributed **with PHITS, with ICRP approval**. PHITS's own README for
the MRCP states that the files may not be redistributed. Therefore:

- phitskit contains **no phantom data**. It reads the files from `<PHITSPATH>/sample/icrp/` on
  your own computer.
- The inputs from `write_voxel_input` reference the PHITS sample files with `infl:` instead of
  copying them.
- `pk.ICRP110_ORGANS` contains only the published ICRP 110 organ-ID names.
- The binary cache that phitskit writes (see [Installation](installation.md#cache-folder))
  **is** phantom data. Keep it on your own computer and do not commit or share it.
  The repository's `.gitignore` excludes `*.node`, `*.ele`, `*.npz` and the MRCP `.cell`/`.material` files.

The **ORNL stylised phantoms** are read from PHITS inputs you supply; phitskit contains none of
them. Check the terms of the source you obtained the original (e.g. MCNP) inputs from before
sharing converted files.

Figures rendered from the phantoms, like those in this documentation, are fine to publish
with the citation below.

## How to cite

When you publish results that use the phantoms, cite the publication of the phantom you
used, and the PHITS reference paper for your PHITS version:

> ICRP, 2009. Adult Reference Computational Phantoms. ICRP Publication 110. Ann. ICRP 39(2).

> ICRP, 2020. Adult Mesh-type Reference Computational Phantoms. ICRP Publication 145.
> Ann. ICRP 49(3).

> M. Cristy and K. F. Eckerman, 1987. Specific absorbed fractions of energy at various ages from
> internal photon sources. ORNL/TM-8381. Oak Ridge National Laboratory.

> K. F. Eckerman, M. Cristy and J. C. Ryman, 1996. The ORNL mathematical phantom series.
> Oak Ridge National Laboratory.

To cite phitskit itself:

> Fernando, R. A. G. (2026). *phitskit: a Python toolkit coupled with PHITS* (version 0.3.0).
> https://github.com/rioAgustian/phitskit
