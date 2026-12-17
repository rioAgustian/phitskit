# Organ dose with PHITS

phitskit closes the loop between Python and PHITS:

1. **Write** a PHITS input for a phantom: [`write_mrcp_input`](../../api/phits.md#phitskit.phits_io.write_mrcp_input), [`write_voxel_input`](../../api/phits.md#phitskit.phits_io.write_voxel_input) or [`write_ornl_input`](../../api/phits.md#phitskit.phits_io.write_ornl_input)
2. **Run** PHITS: [`run_phits`](../../api/phits.md#phitskit.phits_io.run_phits)
3. **Read** the organ tally: [`read_tdeposit_reg`](../../api/phits.md#phitskit.phits_io.read_tdeposit_reg)
4. **Map** the result onto the anatomy: `plot_slice(..., color_by="value", values=dose)`

## 1. Writing inputs

All three writers support three modes:

| `mode` | PHITS | Tally |
|---|---|---|
| `"gshow"` | `icntl = 7` (geometry check, no transport) | `[T-Gshow]`, xz plane by default |
| `"3dshow"` | `icntl = 11` | `[T-3Dshow]` |
| `"dose"` | `icntl = 0` (transport) | `[T-Deposit] mesh = reg` organ doses |

The default source matches the PHITS ICRP samples: an isotropic 1 MeV photon point source at
y = −100 cm (100 cm in front of the phantom). Override any `[Source]` keyword with `source=`:

```python
src = {"proj": "neutron", "e0": 14.0}
inp = pk.write_mrcp_input("runs/MRCP-AM_n14.inp", "AM", mode="dose", source=src,
                          maxcas=100000, maxbch=20)
```

### MRCP

```python
inp = pk.write_mrcp_input("runs/MRCP-AM_dose.inp", sex="AM", phantom=am,
                          mode="dose", maxcas=100000, maxbch=10, itetra=2)
```

- `[Material]` is `infl:{.../MRCP-AM.material}` and the `[Cell]` block is copied from
  `MRCP-AM.cell` with `tfile=` made absolute, so the input runs from any folder.
- The bounding boxes (surfaces 10 and 20) are fitted to the mesh when `phantom=` is given.
  Without it, the box of the PHITS sample is used.
- `itetra=2` writes `Tetra.bin` on the first run. `itetra=1` reads it back. According to the PHITS
  MRCP README, loading from `.ele`/`.node` takes about 30 minutes and up to 10 GB of memory,
  while `Tetra.bin` loads in under 3 minutes.

### Voxel

```python
inp = pk.write_voxel_input("runs/ICRP110-AM_dose.inp", sex="AM",
                           mode="dose", maxcas=100000, maxbch=10, ivoxel=2)
```

The input contains no copied ICRP data. It pulls the blocks from your PHITS sample by line
range with PHITS's `infl:{file}[n1-n2]`:

```text
[ Material ]
infl:{C:/phits/sample/icrp/voxel/male.inp}[26-710]
[ Cell ]
infl:{C:/phits/sample/icrp/voxel/male.inp}[748-889]
  901    0  -922 921 -924 923 -926 925  lat=1  u=901
        fill=0:253 0:126 0:221
  infl:{C:/phits/sample/icrp/voxel/male-lattice.inp}
  ...
[ Volume ]
infl:{C:/phits/sample/icrp/voxel/male.inp}[924-1066]
```

The line ranges are found by parsing the file, so they stay correct if PHITS updates the sample.
As in the PHITS sample, run once with `ivoxel=2` to write the binary lattice
(`ICRP110-AM-lattice.bin`), then use `ivoxel=1`. In dose mode the tally covers cells 1–141 in
Gy per source particle (`unit = 0`), using the volumes from `[Volume]`.

### ORNL

```python
inp = pk.write_ornl_input("runs/ORNL-AMALE_dose.inp", "AMALE", mode="dose")
```

The phantom input's own `[Source]`, `[Material]`, `[Transform]`, `[Surface]`, `[Cell]` and
`[Volume]` are copied into it. The dose tally covers every organ cell. Run
the [geometry audit](ornl.md#geometry-audit) first: PHITS uses the `[Volume]` entries for the
organ masses.

## 2. Running PHITS

```python
res = pk.run_phits(inp)              # blocks until PHITS finishes
print(res.returncode)
```

- **Windows:** uses `<PHITS>/workbench/task/win/run_phits_no_pause.ps1` when present, so the
  run does not stop at a "press any key" prompt; otherwise `bin/phits.bat`.
- **Linux / macOS:** `phits.sh` on the `PATH`, or `<PHITS>/bin/phits.sh`.
- The working folder is the input's folder (change it with `cwd=`). `PHITSPATH` is set for the
  child process. `timeout=` (seconds) limits the run time.

Long runs are better started outside Python (or in a background process). Read the results
when they finish.

## 3. Reading organ tallies

```python
tally = pk.read_tdeposit_reg("runs/MRCP-AM_dose_reg.out")  # {region: (value, rel_err)}
dose  = pk.values_from_tally(tally, max_rel_err=0.2)       # {organ_id: value}, noisy ones dropped
```

In every phantom type the region (cell) number equals the organ ID, so the result maps
straight onto the phantom.

## 4. Organ-dose maps

```python
fig, axs = plt.subplots(1, 2, figsize=(12, 9))
am.plot_slice("y", 0, ax=axs[0], color_by="value", values=dose, log=True,
              value_label="Absorbed dose (Gy/source)")
am.plot_projection("front", ax=axs[1], color_by="value", values=dose, log=True,
                   exclude_groups=["skin", "muscle", "adipose/RST"],
                   value_label="Absorbed dose (Gy/source)")
```

Dose colours use the jet colour map by default; pass `cmap=` (for example `"viridis"`) to change it.

![Organ dose map](../../images/organ_dose_map_jet.png)

!!! note "About the example figure"
    The figure uses the tally that ships with the PHITS MRCP sample. That run has only 10 000
    histories, so most organ doses carry relative errors above 50 %. It shows the workflow,
    not converged dosimetry. To show every organ, the figure keeps all values (`max_rel_err=None`).
