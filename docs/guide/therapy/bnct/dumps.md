# Dump sources and neutron spectra

A dump (phase-space file) holds every neutron and photon that leaves the exit face of a BSA. The
slow part, 30 MeV protons through the target and the moderator, has already been run, so a dose
calculation in a phantom starts at the beam port and takes minutes.

phitskit has a ready-made dump for each BSA. The files are not in the package: `load_dump`
downloads the one you ask for the first time and keeps it, with its checksum verified.

| `pk.load_dump(...)` | Download | Source protons | Particles | Relative error at the aperture: epithermal flux / fast-neutron dose / photon dose |
|---|---|---|---|---|
| `"kansai"` | 119 MB | 7.5 million | 8.1 million | 0.34 % / 0.83 % / 0.99 % |
| `"ardana-sardjono"` | 275 MB | 9.0 million | 12.5 million | 0.33 % / 1.55 % / 3.00 % |

```python
import phitskit as pk

dump = pk.load_dump("kansai")
print(dump.summary())                   # thermal, epithermal, fast and photon flux with errors
```

The cache is `%LOCALAPPDATA%\phitskit\dumps` on Windows and `~/.cache/phitskit/dumps` elsewhere.
To use a file you already have, give its path (`pk.load_dump("kansai", path="D:/dumps")`) or set
`PHITSKIT_DUMPS` to its folder.

The Kansai dump is **calibrated** when loaded: its fast neutrons (above 40 keV) and photons are
scaled to the published NeuCure beam quality, because the estimated Kansai geometry lets through
about 6 times too many, and its slower neutrons to the thermal flux measured in water (see
[Kansai: calibrated beam](kansai.md#calibrated-beam)).
`pk.load_dump("kansai", calibrated=False)` gives the modeled beam. The Ardana & Sardjono dump is
used as it is.

!!! note "What the errors mean"
    They are statistical errors only. The BSA models themselves carry their own assumptions: see
    [Kansai](kansai.md) and [Ardana & Sardjono](ardana-sardjono.md). Particles that leave through
    the side of the assembly are not stored.

## Neutron spectrum

```python
dump.plot_spectrum()                                   # one BSA
pk.plot_dump_spectra("kansai", "ardana-sardjono")      # both in one figure
```

![Neutron spectra at the beam port of both BSAs](../../../images/bsa_dump_spectra.png)

The dotted lines are the limits of the thermal, epithermal and fast ranges (0.5 eV and 10 keV).
The flux is the mean over the beam aperture at the beam current of each BSA. Neutrons are blue and
photons red. The legend says only "neutron" and "photon" for one dump; with several, it names the
dump too, and each dump has its own line style and shade.

| Option | Effect |
|---|---|
| `lethargy=False` | flux per MeV instead of per unit lethargy |
| `normalize=True` | divide by the total flux, to compare shapes |
| `per_mA=False` | per source proton |
| `photon=True` | add the photon spectrum (red) |
| `title=False` | no title (or `title="your text"`) |
| `radius=2` | mean over a disc of 2 cm instead of the aperture |
| `bins_per_decade=20` | finer bins (default 10) |
| `ax=ax` | draw in your own matplotlib axes |

The numbers behind the figure, with the statistical error of each bin:

```python
sp = dump.spectrum()                    # or dump.spectrum(edges=[...]) with your own bins in MeV
sp.to_dataframe().to_csv("kansai_spectrum.csv")
sp.e_lo, sp.e_hi, sp.flux, sp.err       # flux in 1/cm² per source proton
dump.flux(0.5e-6, 10e-3)                # epithermal flux and its relative error
```

The default bins add up exactly to the thermal, epithermal and fast flux of `dump.flux`. Bins
below about 10⁻⁸ MeV hold few neutrons and are noisy.

## Dose in a tissue cylinder

```python
res = pk.simulate_dump(dump, pk.tissue_cylinder(radius=10, length=20), threads=8)
res.plot()
res.to_dataframe()
```

`threads` are OpenMP threads of PHITS (default: all logical cores but two). A dump holds a fixed
number of source protons, so the whole dump is run by default; `histories=100_000` runs only the
particles of the first 100,000 protons, for a quick test with larger errors. The doses are track-length kerma (`[T-Track]` fluence
times the kerma factor), so every particle that crosses a depth bin counts.

### Weight windows in the phantom (optional)

Few fast neutrons reach depth, so the fast-neutron dose there is the noisiest component.
`variance_reduction="wwg"` makes PHITS `[Weight Window]` for the phantom by itself:

```python
res = pk.simulate_dump(dump, pk.tissue_cylinder(), threads=8, variance_reduction="wwg")
```

1. A short run with `[T-WWG]` on the first tenth of the dump writes the first windows.
2. A second short run uses them and writes better ones.
3. The full run reads the result as `[Weight Window]`.

You set nothing by hand. The windows split neutrons above 10 keV only.

Relative error of the dose on the axis of a 10 cm radius, 20 cm long tissue cylinder, whole dump,
median over the depth range (18 threads of a laptop, PHITS 3.370):

| | Kansai, off | Kansai, `"wwg"` | Ardana & Sardjono, off | Ardana & Sardjono, `"wwg"` |
|---|---|---|---|---|
| Fast neutrons, 10 to 15 cm | 10.1 % | 7.0 % | 34.6 % | 16.4 % |
| Fast neutrons, 15 to 20 cm | 13.1 % | 8.0 % | 38.0 % | 18.9 % |
| Boron, 0 to 5 cm | 1.1 % | 1.3 % | 0.9 % | 3.1 % |
| Photons, 0 to 5 cm | 2.2 % | 2.3 % | 1.7 % | 3.1 % |
| PHITS time, windows included | 276 s | 348 s | 548 s | 477 s |

The doses with and without windows agree within their statistics. The windows are off by default
because the boron, thermal-neutron and photon doses, most of the dose in BNCT, get noisier. Use
them when you need the fast-neutron dose at depth.

## Dose in a patient phantom

The dump is also the beam of [`pk.simulate_bnct`](dosimetry.md):

```python
ph = pk.load_mrcp("AM")
pos = pk.aim_beam(ph, "brain", "-z", gap=2.0)
res = pk.simulate_bnct(dump, ph, position=pos, direction="-z")
```

For your own PHITS input, `dump.source(path, position=..., direction=...)` writes the PHITS files
and returns the lines of the `[Source]` section. The dump is restarted with `s-type = 17` and
`idmpmode = 1`, which keeps all particles of one proton in one history, so the errors reported by
PHITS are correct and tallies are per source proton. `multiply=` uses each particle several times;
this lowers the noise of the transport in the phantom, not the uncertainty of the dump.

!!! note "Leakage around the port"
    The dump holds everything that leaves the exit face, not only the port. The modeled Kansai
    assembly leaks photons around it: 30 to 45 cm from the axis their current is about twice that
    at the port, and it gives the chest a photon dose comparable to the head's when the beam is on
    the brain. `dump.select(rmax=dump.port_radius)` keeps the beam through the port only, to see
    how much of a dose comes from leakage.
    These figures are for the modeled beam (`calibrated=False`); the calibration multiplies all
    photons of the Kansai dump, leakage included, by 0.164.

## Make your own dump

```python
res = pk.simulate_bsa(pk.load_bsa("kansai", collimator_diameter=10), dump=True, threads=8)
res.read_dump().save("my_kansai_10cm.npz")
dump = pk.beam_dump.load("my_kansai_10cm.npz")
```

Runs with different `seed` can be joined with `pk.beam_dump.merge([...])`.
