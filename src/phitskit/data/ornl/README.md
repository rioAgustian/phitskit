# ORNL stylised phantoms in PHITS format

PHITS inputs of the ORNL mathematical (stylised) phantom series: newborn (`NEWB`), 1 year (`Age01`),
5 years (`AGE05`), 10 years (`AGE10`), 15 years (`AGE15`), adult female (`AFEMALE`) and
adult male (`AMALE`).

## Provenance

1. **Phantom definitions:** M. Cristy and K. F. Eckerman (ORNL/TM-8381, 1987) and
   K. F. Eckerman, M. Cristy and J. C. Ryman (ORNL, 1996).
2. **MCNP-4B input files:** D. Krstić and D. Nikezić, University of Kragujevac, Serbia
   (Computer Physics Communications 176 (2007) 33–37; CPC Program Library ADYF_v1_0,
   doi:10.17632/6d5wtzdc8x.1). The authors provide the files free of charge and ask users
   to cite the references below.
3. **Conversion to PHITS:** R. A. G. Fernando with `tools/mcnp2phits.py` (this repository):
   materials as mass fractions, photon-only transport (`negs = -1`), tallies converted to
   `[T-Track]`/`[T-Deposit]`, plus `[T-Gshow]` geometry views. In `AGE05` the right-adrenal
   transform `tr2` was mirrored to match the left adrenal.

## How to cite

If you use these phantoms, cite the phantom definitions, the MCNP input files and phitskit:

- M. Cristy and K. F. Eckerman, *Specific absorbed fractions of energy at various ages from
  internal photon sources*, ORNL/TM-8381, Oak Ridge National Laboratory (1987).
- K. F. Eckerman, M. Cristy and J. C. Ryman, *The ORNL mathematical phantom series*,
  Oak Ridge National Laboratory (1996).
- D. Krstić and D. Nikezić, External doses in humans from 137Cs in soil, *Health Physics*
  91(3) 249–257 (2006).
- D. Krstić and D. Nikezić, Input files with ORNL-mathematical phantoms of the human body
  for MCNP-4B, *Computer Physics Communications* 176, 33–37 (2007).
  doi:10.1016/j.cpc.2006.06.016
- D. Krstić and D. Nikezić, Conversion coefficients for age dependent ORNL phantoms from
  137Cs in soil as a source of external exposure, *Nuclear Instruments and Methods in Physics
  Research A* 580(1) 540–543 (2007).
- D. Krstić and D. Nikezić, Debugging of ORNL series of mathematical phantoms of human body,
  *Acta Physica Polonica A* 119(3) 279 (2011). doi:10.12693/APhysPolA.119.279
- R. A. G. Fernando, *phitskit: a Python toolkit coupled with PHITS*,
  https://github.com/rioAgustian/phitskit

## Known issues (found with the phitskit geometry audit)

The inputs are distributed as converted, without corrections. Notebook
`03_ORNL_stylised_phantoms` reproduces these findings:

- **AMALE, surface 130 (thyroid):** G and K have the wrong sign compared with the mirror
  surface 129 and with the other six phantoms. Corrected values `G = +8`, `K = -212.437`
  make the thyroid lobes symmetric (6.72 / 6.74 cm³).
- **AGE10:** cells 18 (oesophagus) and 47 (pancreas) overlap by about 0.4 cm³ near
  (1.6, −0.2, 27.4) cm.
- **`[Volume]` entries that disagree with the geometry in one phantom only:** AGE01 kidneys,
  AMALE scapulae, NEWB gall bladder and stomach contents, AGE10 left atrium, spleen and
  pancreas, AGE15/AFEMALE left atrium. PHITS uses `[Volume]` to convert energy into dose
  (`unit = 0`), so check these before using organ doses. Compare with the corrections
  proposed by Krstić and Nikezić (2011).
