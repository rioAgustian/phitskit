# BNCT organ dosimetry in the MRCP phantoms

`pk.simulate_bnct_mrcp` puts a BNCT beam on an ICRP 145 mesh-type phantom (MRCP-AM or AF) and
scores the mean absorbed dose of every organ, split into the BNCT dose components. RBE and CBE
weighting is applied afterwards, so one PHITS run serves any boron concentration,
tumour-to-blood ratio and weighting factor.

!!! warning "Not yet checked against a real PHITS run"
    The inputs follow the PHITS BNCT recommendation (2025) and the test suite checks them with
    a stand-in for PHITS, but this workflow has not been run with PHITS yet. Check the first
    results (for example the skin and brain dose of a lateral head beam) against published
    values before using the numbers.

## In one call

The phantom is your choice: `"AM"` (adult male) or `"AF"` (adult female).

```python
import phitskit as pk

am = pk.load_mrcp("AM")                          # or pk.load_mrcp("AF")
pos = pk.aim_beam(am, target="brain", direction="+x", gap=2.0)   # port 2 cm from the skin

# 1. accurate: a dump (phase space) of the BSA exit, when available
res = pk.simulate_bnct_mrcp("bsa_kansai.npz", "AM", position=pos, direction="+x", phantom=am)

# 2. fallback: the BSA model (simulate_bsa runs or loads first), as a parallel beam
res = pk.simulate_bnct_mrcp(pk.load_bsa("kansai"), "AM", position=pos, direction="+x",
                            phantom=am, histories=2_000_000)

proto = pk.BNCTProtocol(blood_ppm=25.0)          # BPA, typical factors
res.table(proto)                                  # Gy/min and Gy-Eq/min per organ
res.treatment_time(limit=12.0, organ="skin", protocol=proto)    # minutes
res.table(proto, minutes=40)                      # doses for a 40 min irradiation
```

## Head, neck and brain examples

```python
import phitskit as pk

sex = "AF"                                        # or "AM"
ph = pk.load_mrcp(sex)
bsa = pk.load_bsa("kansai")                       # or a dump: "bsa_kansai.npz"
proto = pk.BNCTProtocol()                         # 25 ppm blood, tumour/blood 3.5

# Brain tumour, lateral field: aim at the brain, port 2 cm from the skin
pos = pk.aim_beam(ph, "brain", "+x", gap=2.0)
brain = pk.simulate_bnct_mrcp(bsa, sex, pos, "+x", phantom=ph)
t = brain.treatment_time(limit=12.0, organ="skin", protocol=proto)   # skin mean 12 Gy-Eq
brain.tumour("brain", proto)                       # tumour dose rates in the brain
brain.table(proto, minutes=t).head(10)
brain.plot_organs(proto, organs=["brain", "skin", "eye", "lens", "spinal_cord"], minutes=t)

# Head and neck (e.g. parotid tumour), lateral field
pos = pk.aim_beam(ph, "parotid", "-x", gap=2.0)
hn = pk.simulate_bnct_mrcp(bsa, sex, pos, "-x", phantom=ph)
t = hn.treatment_time(limit=12.0, organ="mucosa", protocol=proto)   # oral mucosa constraint
hn.tumour("parotid", proto)
hn.plot_organs(proto, organs=["mucosa", "skin", "salivary", "thyroid", "brain", "spinal_cord"],
               minutes=t)
hn.plot_map("weighted", proto, tumour=True)        # tumour dose if the tumour were anywhere
```

Organ names are those of the MRCP files in the phitskit naming convention; `ph.find("parotid")`
lists matching organs. Mean organ doses understate peak doses, so check small organs (lens,
mucosa) and the dose map as well.

## The beam

| `beam=` | What is used | When |
|---|---|---|
| a dump (`pk.BeamDump`, or a saved `.npz`) | every neutron and photon leaving the BSA, restarted with `s-type = 17` | the accurate option; tallies are per source proton |
| a `BSAResult` (from `pk.simulate_bsa`) | the port neutron and photon spectra as a parallel disc beam of the aperture radius | set-up, relative comparisons |
| a BSA model (`pk.load_bsa(...)`) | `pk.simulate_bsa` first (cached), then its spectra as above | same as the row above |

Any object with a `source(path, position=, direction=)` method that writes the PHITS dump files
and returns the `[Source]` lines works as a dump, so dumps made on another computer plug in
directly. The parallel beam ignores the beam divergence (`J/phi` is about 0.7 to 0.8, not 1)
and neutrons scattered back by the collimator, so it overestimates the dose at depth.

`position` is the centre of the beam port in phantom coordinates and `direction` the beam
direction (`"+x"` ... `"-z"`, or a vector). `pk.aim_beam` finds a position so that the beam axis
passes through an organ (its volume-weighted centroid) or a point, with an air gap to the skin.
The phantom is in vacuum, as in the PHITS MRCP samples.

## Dose components

PHITS `[T-Deposit]` with the `mother` parameter and the kerma approximation (`negs = -1`):

| Component | Scored as | Default weighting |
|---|---|---|
| `boron` | neutron kerma of B: 10B(n,α)7Li, per ppm of 10B | CBE x concentration |
| `nitrogen` | neutron kerma of N: 14N(n,p)14C | `rbe_nitrogen` = 3.2 |
| `hydrogen` | neutron kerma of H: recoil protons | `rbe_hydrogen` = 3.2 |
| `other` | neutron kerma of all other nuclei (O, C, P, Ca ...) | `rbe_hydrogen` |
| `photon` | photon kerma: beam photons and capture gamma rays | `rbe_photon` = 1.0 |

Every organ material gets 1 ppm of 10B (`boron_ref_ppm`), too little to change the neutron
field, and the boron dose is scaled to each organ's concentration afterwards.

## Boron uptake and weighting

`pk.BNCTProtocol` holds the blood concentration, tissue-to-blood ratios, CBE and RBE factors.
The defaults are common values for BPA in head-and-neck and brain BNCT. Every value is
adjustable, so researchers can set their own protocol.

| Parameter | Default (BPA) |
|---|---|
| `blood_ppm` | 25 |
| `tissue_to_blood` | skin 1.5, others 1.0 (`default_ratio`) |
| `cbe` | normal tissue 1.3 (`default_cbe`), skin 2.5, mucosa 4.9 |
| `tumour_to_blood`, `cbe_tumour` | 3.5, 3.8 |
| `rbe_hydrogen`, `rbe_nitrogen`, `rbe_photon` | 3.2, 3.2, 1.0 (the PHITS BNCT sample uses 2.5 for neutrons) |

Keys of `tissue_to_blood` and `cbe` can be an organ ID, an organ name (`"skin_head"`), a part of
a name (`"mucosa"`) or a tissue group (`"brain/CNS"`), following the
[naming convention](../../conventions.md).

```python
proto = pk.BNCTProtocol(blood_ppm=20.0, tumour_to_blood=4.0, rbe_hydrogen=2.5, rbe_nitrogen=2.5,
                        cbe={"skin": 2.5, "mucosa": 4.9, "brain/CNS": 1.35})
res.components("brain", proto)        # Gy/min of each component, and the weighted ones
res.tumour("brain", proto)            # a tumour in the brain: tumour boron and CBE
```

The MRCP has no tumour, so `res.tumour(host, protocol)` uses the physical doses of the host
organ with the tumour's boron concentration and CBE, as a treatment planning system does.

## Figures

```python
res.plot_organs(proto, n=12)                  # stacked weighted dose of each component
res.plot_map("weighted", proto)               # map through the beam axis (normal tissue)
res.plot_map("weighted", proto, tumour=True)  # as if tumour were at every point
res.plot_map("boron", log=True)               # one component, per ppm
res.plot_slice(am, "z", 80.0, proto)          # organs coloured by their weighted dose
```

![Weighted organ doses, illustration](../../../images/bnct_organ_doses_illustration.png)

*The figure shows the layout with made-up numbers. It is not a PHITS result.*

The dose map is a `[T-Deposit] mesh = xyz` slab (2 cm thick, 0.5 cm bins) through the beam
axis, in the plane that holds the beam and the body axis (`map_plane="auto"`); set
`map_plane=None` to skip it.

## Outputs and units

Each run folder (`phitskit_runs/bnct_<bsa>_<sex>_<id>`) holds `run.inp`, the boron-loaded
materials `MRCP-<sex>_B10.material`, and for each component `run_<component>_reg.out` (organ
doses) and `run_<component>_map.out`. Raw values are Gy per source proton; `res.to_dataframe()`
returns them. Rates use the BSA's proton current (`current_mA`). A run with the same settings
is loaded again unless `rerun=True`.

The organ dose is a mean over the organ: a peak-dose limit (for example 12 Gy-Eq to the
mucosa) needs a small organ or the dose map.
