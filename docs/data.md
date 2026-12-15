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

The **ORNL stylised phantoms** *are* bundled with phitskit (`phitskit/data/ornl`), converted to
PHITS from the MCNP-4B input files of D. Krstić and D. Nikezić (University of Kragujevac), which
the authors provide free of charge on condition that their papers are cited. See the citation
list below and [`phitskit/data/ornl/README.md`](https://github.com/rioAgustian/phitskit/blob/main/src/phitskit/data/ornl/README.md).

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

For the bundled ORNL inputs, also cite the MCNP input files they were converted from:

> D. Krstić and D. Nikezić, 2006. External doses in humans from 137Cs in soil.
> Health Physics 91(3), 249–257.

> D. Krstić and D. Nikezić, 2007. Input files with ORNL-mathematical phantoms of the human body
> for MCNP-4B. Computer Physics Communications 176, 33–37. doi:10.1016/j.cpc.2006.06.016

> D. Krstić and D. Nikezić, 2007. Conversion coefficients for age dependent ORNL phantoms from
> 137Cs in soil as a source of external exposure. Nucl. Instrum. Methods A 580(1), 540–543.

> D. Krstić and D. Nikezić, 2011. Debugging of ORNL series of mathematical phantoms of human body.
> Acta Physica Polonica A 119(3), 279. doi:10.12693/APhysPolA.119.279

For the proton tools, cite the analytical Bragg curve if you use it:

> T. Bortfeld, 1997. An analytical approximation of the Bragg curve for therapeutic proton beams.
> Medical Physics 24, 2024–2033.

To cite phitskit itself:

> Fernando, R. A. G. (2026). *phitskit: a Python toolkit coupled with PHITS* (version 0.4.0).
> https://github.com/rioAgustian/phitskit
