# Beam, phantom and tally options

This page lists every option for proton simulations in water and explains the PHITS input that
phitskit writes.

## The beam

```python
beam = pk.ProtonBeam(energy=150, energy_spread=0.01, spot_sigma=0.3,
                     x=0.0, y=0.0, z=-1.0, particle="proton")
```

| Option | Meaning | Default | Typical values |
|---|---|---|---|
| `energy` | kinetic energy [MeV]; per nucleon for ions | 150 | 70 to 230 MeV for clinical protons |
| `energy_spread` | relative energy spread, 1 sigma | 0.01 (1 %) | 0 (mono-energetic) to 0.02 |
| `spot_sigma` | lateral spot size, 1 sigma [cm] | 0.3 | 0.2 to 0.6; 0 = infinitely thin |
| `x`, `y` | spot position [cm] | 0, 0 | shift the beam off-axis |
| `z` | source plane [cm]; must be in air before the phantom | -1 | any value below 0 |
| `particle` | PHITS particle name | `"proton"` | `"alpha"`, `"12C"`, ... |

Useful properties:

```python
beam.fwhm          # spot FWHM [cm] = 2.355 x spot_sigma
beam.range_csda    # CSDA range in water [cm]
```

### Ranges and energies

```python
pk.csda_range_water(150)                           # 15.77 cm
pk.csda_range_water([100, 150, 200])               # works on arrays
pk.csda_range_water(150, method="bragg-kleeman")   # 15.64 cm, R = 0.0022 E^1.77
pk.energy_for_range(10.0)                          # 115.8 MeV
```

| Energy (MeV) | 70 | 100 | 120 | 150 | 180 | 200 | 230 |
|---|---|---|---|---|---|---|---|
| CSDA range in water (cm) | 4.07 | 7.71 | 10.65 | 15.77 | 21.65 | 25.95 | 32.94 |

The ranges come from integrating the Bethe stopping power with a mean excitation energy of
75 eV, the value PHITS uses for water. They agree with NIST PSTAR within 0.12 % from 90 to
190 MeV. They are for protons only.

### Ions

`particle="alpha"` or `"12C"` writes an ion beam, with `energy` in MeV per nucleon. The PHITS
input is valid, but the range functions, the range warning and the analytical model are for
protons only.

## The water phantom

```python
pk.WaterPhantom()                              # 30 cm cube (default)
pk.WaterPhantom(size=(30, 30, 40))             # box: width x, width y, depth z [cm]
pk.WaterPhantom("cylinder", size=(20, 20, 40)) # cylinder: diameter 20 cm, length 40 cm
pk.WaterPhantom(density=1.05)                  # denser water-like material
```

| Option | Meaning | Default |
|---|---|---|
| `shape` | `"cube"` (a box) or `"cylinder"` | `"cube"` |
| `size` | one number for a cube, or `(x, y, z)` in cm; for a cylinder, `x` is the diameter and `z` the length | 30 |
| `density` | g/cm³ | 1.0 |

The front face is always at `z = 0`, centred on the beam axis. The phantom is surrounded by air.

!!! warning "Make the phantom deep enough"
    A 30 cm cube holds Bragg peaks up to about 210 MeV. If the range is within 1 cm of the
    back face, `write_water_input` warns you. Use a deeper phantom, for example
    `size=(30, 30, 40)`.

`water.plot(beam)` draws the set-up from the side, with the expected range of each beam. Pass
`tally_radius=` to also draw the tally cylinder.

## The input writer

```python
pk.write_water_input(path, beam, phantom=None, maxcas=20000, maxbch=10, dz=0.1,
                     tally_radius=None, lateral=False, let=False, rz_bins=(40, 4.0),
                     title=None)
```

| Option | Meaning | Default |
|---|---|---|
| `path` | the `.inp` file to write; output files are named after it | (required) |
| `beam` | a `ProtonBeam`, or a list of `(ProtonBeam, weight)` for several energies | (required) |
| `phantom` | a `WaterPhantom` | 30 cm cube |
| `maxcas`, `maxbch` | histories per batch and number of batches | 20 000 and 10 |
| `dz` | depth-bin width of the depth-dose tally [cm] | 0.1 (1 mm) |
| `tally_radius` | radius of the depth-dose tally cylinder [cm] | half the phantom width |
| `lateral` | add an r-z dose map for lateral profiles | `False` |
| `rz_bins` | `(number of radial bins, maximum radius in cm)` of the r-z map | `(40, 4.0)` |
| `let` | add a `[T-LET]` tally for LET spectra | `False` |
| `title` | the `[Title]` of the input | automatic |

### Integral or central-axis depth dose

By default the depth-dose tally is a cylinder as wide as the phantom. It collects the energy of
every proton at each depth: the **integral depth dose** (IDD), the quantity measured with a
large-area ionisation chamber. Set `tally_radius=0.5` (for example) for a **central-axis**
depth dose instead. A narrow tally collects fewer events, so it needs more histories.

### Number of histories

The total is `maxcas x maxbch` source protons (200 000 by default). The statistical error falls
as one over the square root of the number of histories: four times more histories halve the
error. Use fewer histories for quick tests and more for final results and SOBP libraries.

### Several energies in one run

```python
beams = [(pk.ProtonBeam(120), 0.3), (pk.ProtonBeam(150), 0.7)]
pk.write_water_input("runs/two/two.inp", beams, water)
```

Each `(beam, weight)` pair becomes a `<source> =` subsection, so the weights are the relative
number of protons of each energy. [Tutorial 2](sobp.md) uses this to deliver a whole SOBP in a
single run.

### A library of single energies

```python
files = pk.write_bragg_library("runs/library", [100, 120, 150], water,
                               energy_spread=0.01, spot_sigma=0.3,
                               maxcas=20000, maxbch=10, dz=0.1, let=False)
```

This writes one folder and one input per energy (`p100_000/p100_000.inp`, ...), plus
`run_all.bat` (Windows) and `run_all.sh` (Linux and macOS), which run every input one after
another. Use the same phantom and `dz` for all energies, so that their curves share one depth
grid.

## What is in the input

Here is the input written by
`write_water_input("p150.inp", pk.ProtonBeam(150), lateral=True, let=True)`, section by section.

**Parameters.** PHITS's recommended settings for particle therapy (from the PHITS folder
`recommendation/ParticleTherapy`):

```text
[ Parameters ]
 icntl    =           0
 maxcas   =       20000
 maxbch   =          10
 e-mode   =           2       $ event generator (needed for [T-LET])
 nedisp   =           1       $ energy straggling (Bragg-peak shape)
 nspred   =           2       $ Lynch angular straggling (lateral spread)
 ascat1   =  13.6000000
 ascat2   = 3.800000000E-02
 negs     =           1       $ EGS5 electrons
 epstfl   =           1
 file(6)  =  phits.out
```

| Parameter | What it does |
|---|---|
| `e-mode = 2` | event-generator mode; required by `[T-LET]` |
| `nedisp = 1` | energy straggling; without it, the Bragg peak is too sharp |
| `nspred = 2`, `ascat1`, `ascat2` | Lynch's formula for multiple Coulomb scattering; sets the lateral spread |
| `negs = 1` | EGS5 transport of electrons and photons |
| `file(6)` | name of the run summary file |

**Source.** A Gaussian spot with a Gaussian energy spectrum. PHITS takes the FWHM, so phitskit
converts your 1-sigma values (FWHM = 2.355 sigma). The energy is cut at plus or minus three FWHM.

```text
[ Source ]
   s-type =  13                $ Gaussian spot in the x-y plane
       x0 =  0.0000
       y0 =  0.0000
       r1 =  0.70645           $ FWHM [cm] = 2.355 sigma
       z0 =  -1.0000
       z1 =  -1.0000
      dir =   1.0               $ along +z
     proj =  proton
   e-type =   2                $ Gaussian energy spectrum
      eg0 =  150.0000          $ centre [MeV/n]
      eg1 =  3.53223           $ FWHM [MeV/n]
      eg2 =  139.4033
      eg3 =  160.5967
```

With `spot_sigma=0` the source is a thin pencil beam (`s-type = 1`). With `energy_spread=0` the
energy is a single value (`e0`).

**Materials, surfaces and cells.** Water by mass fractions, air around it, and a large sphere
that closes the geometry:

```text
[ Material ]
mat[1]   H -0.1118983441   O -0.8881016559     $ water (mass fractions)
mat[2]   N -0.755   O -0.232   Ar -0.013      $ air

[ Surface ]
  10   rpp  -15.0000 15.0000  -15.0000 15.0000  0.0 30.0000   $ water cube
  99   so   500.0

[ Cell ]
  1    1  -1.0000   -10            $ water
  2    2  -0.001205   10 -99         $ air
  3   -1              99             $ outer void
```

**Tallies.** The depth dose is always written. The r-z map (`lateral=True`) and the LET tally
(`let=True`) are optional.

| Tally | File | Mesh | Unit |
|---|---|---|---|
| depth dose | `<stem>_idd.out` | one radial bin, `dz` depth bins | MeV per source proton, per bin |
| r-z map | `<stem>_rz.out` | `rz_bins` radial bins, 5 x `dz` depth bins | MeV/cm³ per source proton |
| LET spectra | `<stem>_let.out` | one radial bin, 1 mm depth bins, 150 log LET bins from 0.01 to 1000 keV/µm | MeV/(keV/µm) per source proton |

How to read each file is on the next page: [Reading PHITS results](results.md).
