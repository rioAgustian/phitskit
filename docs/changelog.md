# Changelog

## 0.19.0 — 2026-12-28

**The "other" dose is optional, and left out by default**

- **Changed doses:** BNCT doses now count boron, nitrogen, hydrogen and photons. The `other` component
  (neutron kerma of O, C, P, Ca ...) is nearly negligible and no longer part of the organ, tumor and
  target doses, DVHs, tolerance checks, irradiation times, dose maps, figures and the dose report.
- `pk.simulate_bnct(..., include_other=True)` counts it, as phitskit < 0.19 did. On a finished
  result, `res.include_other = True` does the same.
- PHITS still scores it in every run, so finished runs are reused and the option needs no new run.
  `res.to_dataframe()` and `res.map("other")` always show it.
- Effect in finished PHITS runs of the validation (ORNL adult male and MRCP-AM, 40 to 150 ppm in
  the tumor): the mean GTV dose is 0.1 to 0.4 % lower and the mean brain dose 0.9 to 2.3 % lower
  ([details](guide/therapy/bnct/dosimetry.md#the-other-dose)).
- The validation scripts in `validation/brain_bnct` set `include_other=True`, so they still give
  the published results.

## 0.18.1 — 2026-12-27

**Organ names with spaces in figures**

- Figures show organ and tissue-group names with spaces: "skin head insensitive" instead of
  "skin_head_insensitive", and "skin head sensitive (50-100)" with a space before the bracket. This
  covers `plot_organs`, `plot_organ_dvh`, the tissue-group legends, the title of `plot_organ_3d` and
  the names in `plot_3d`. Tables, reports and lookups keep the names with `_`.
- The x axis of `plot_organs` no longer shows the proton current ("1 mA").
- The guide explains the `other` dose component and the "(50-100)" of the MRCP skin names.

## 0.18.0 — 2026-12-25

**The optimized BSA is now called R-0223**

- `pk.load_bsa("R-0223")`, `pk.load_dump("R-0223")` and the class `pk.r_0223_bsa` are the names to
  use. Plots, summaries, the dose report, the documentation and the blueprint say R-0223 too.
- The old names (`"ardana-sardjono"`, `pk.ardana_sardjono_bsa`, `pk.ArdanaSardjonoBSA`) still work,
  without a warning. The key of this design in `pk.BSA_MODELS` is now `"R-0223"`.
- Finished runs and downloaded dumps are still found: run folders, the dump file and the PHITS input
  title keep the old key `bsa_ardana_sardjono`.
- Ardana & Sardjono (2017) stays cited as the source of the baseline layout.

## 0.17.0 — 2026-12-25

**A message before the progress bar, title=False everywhere, blue neutrons and red photons**

- `pk.simulate_bnct()` says what it does before the progress bar appears: finding the beam position,
  checking for a collision and writing the PHITS input, and writing the beam dump the first time a
  dump is used. With a BSA model as the beam it also says that PHITS simulates the BSA first.
  `verbose=False` hides these messages.
- `pk.simulate_bsa()` names the WWG generator in its message and on its progress bar
  ("BSA step 1/2, WWG generator").
- Every plotting function and method takes `title=`: `False` for no title, `True` for the automatic
  one, or your own text. Figures that had a title keep it by default; the others still have none.
- **Changed colors:** in `plot_spectrum()` and `pk.plot_dump_spectra()` neutrons are blue and photons
  red. The legend says only "neutron" / "photon"; with several spectra in one figure, also when drawn
  one by one on the same `ax`, it names the beam too, and each beam has its own line style and shade.
  `bsa_result.plot_spectrum()` takes `label=` for that name.

## 0.16.0 — 2026-12-22

**snake_case names, relative errors in %, a progress bar that keeps moving**

- Every public class is now snake_case: `pk.tumor_sphere`, `pk.bnct_protocol`, `pk.kansai_bsa`,
  `pk.mrcp_phantom`, `pk.phits_run_error`, ... The CamelCase names (`pk.TumorSphere`, ...) are
  still there as aliases of the same classes, without a warning, so existing notebooks run as before.
- Names that would clash with a function, a module or a Python built-in got a longer one:
  `BeamSetup` → `beam_setup_result`, `BraggMetrics` → `bragg_metrics_result`, `OrganMesh` →
  `organ_dose_mesh`, `Tally` / `Table` / `Map` → `tally_result` / `tally_table` / `tally_map`,
  `Slab` / `Segment` → `bsa_slab` / `bsa_segment`.
- `pk.neutron_beam` is now the class (it was the module of the same name);
  `from phitskit.neutron_beam import ...` works as before.
- **Changed columns:** relative errors in tables are in %, and the columns say so: `rel_err` →
  `rel_err_%`, `mean_rel_err` → `mean_rel_err_%`, `max_rel_err` → `max_rel_err_%`,
  `weighted_rel_err` → `weighted_rel_err_%`, `<component>_rel_err` → `<component>_rel_err_%`. The
  dose report shows % too. Code that reads an old column stops with a `KeyError`. Arrays
  (`res.err`, `res.neutron_err`), `(value, rel_err)` pairs and `max_rel_err=` stay fractions.
- The progress bar moves during a batch too, at the mean speed of the finished batches. Before, it
  moved only when a batch ended. The time left no longer counts the loading of the phantom.
- `pk.simulate_bnct()` splits short runs into at least 10 batches where possible. Before, a dump run
  with `histories` of 50,000 or less had one batch, so its bar jumped from 0 % to 100 %. Spectrum
  beams use 10 to 50 batches by default (was 10). Finished runs are still loaded.

## 0.15.3 — 2026-12-22

The first release after 0.15.0; it includes the changes of 0.15.1 and 0.15.2.

**Clearer error when the beam misses the phantom**

- "the beam axis misses the phantom" now also gives the target point, the beam direction and the
  range of the phantom's coordinates, and points to `pk.TumorSphere.at`.
- The "In one call" example of the BNCT dosimetry guide placed its tumor at z = 160 cm, above
  the head of the phantoms. It now uses `pk.TumorSphere.at(ph, "brain", ...)`.
- Several examples of the BNCT guide used beam directions that `simulate_bnct` refuses because the
  BSA would cut into the shoulder, and an organ name that the MRCP phantoms do not have. They now
  use directions that clear the body (`direction="-z"`, or a tilt of 30 degrees or more).

## 0.15.2 — released with 0.15.3

- `res.criteria()` and `res.summary()` of a BSA run mark a criterion `"undetermined"` when the run
  counted nothing for it. Before, a gamma or fast-neutron dose of exactly 0 in a short run was
  marked as a pass. Its relative error is now `nan`.

## 0.15.1 — released with 0.15.3

**Progress and stopping of PHITS runs, simpler BSA tables and names**

- The progress bar of every PHITS run keeps its clock moving between batches and says what PHITS
  is doing ("initializing", "batch 3 of 100 running"). Before, it stood still until the end of a
  batch, about 5 minutes with the defaults of `pk.simulate_bsa()`. When PHITS stops early because
  the weight windows are stable, the bar says so.
- `pk.simulate_bsa()` splits the main run into up to 100 batches by default (was 10), so the bar
  moves about every 30 s. Finished runs with the old default are still loaded.
- Pressing "Interrupt kernel" several times no longer disturbs stopping PHITS.

- `res.summary()` of a BSA run, the BSA references and the dump plot labels write cm² and φ
  instead of cm2 and phi.
- `res.criteria()` drops the `margin`, `margin_2sigma` and `pass_2sigma` columns. `pass` compares
  the value with the limit; `adjusted` is the value moved by `k` standard errors towards failing.
  The `symbol` column (φ_epi, J/φ, ...) replaces `key`; `res.beam_quality()` keeps its keys.
- BSA materials go by their real names: `bsa.plot_3d(opacity={"Pb": 0.35, "polyethylene": 0.2})`,
  also in `include`, `exclude`, `bsa.materials()`, `bsa.model().table()` and `pk.BSA_MATERIALS`.
  The old lowercase keys (`"pb"`, `"pe"`, `"lifpe"`, ...) are still accepted.
- `pk.load_bsa()` takes `"kansai"` and `"ardana-sardjono"` (or `"R-0223"`) only; the other aliases
  (`"ompu"`, `"neucure"`, `"ardana"`, ...) are gone, and the documentation shows R-0223 only.
- The PHITS inputs are unchanged, so finished runs are still found.

## 0.15.0 — 2026-12-22

**Real boron concentrations in the transport**

- `pk.simulate_bnct(..., protocol=proto)` now puts the 10B concentration of the protocol in every
  organ material and makes the GTV a region of its own with the tumor concentration, so the
  neutrons absorbed by the boron are taken out of the field (`boron_method="explicit"`, the new
  default; ORNL and MRCP phantoms; one PHITS run per set of concentrations). Without `protocol`
  it uses `pk.BNCTProtocol()`.
- **Changed default:** `boron_method="scaled"` is the method of the earlier versions: 1 ppm
  everywhere, the boron dose scaled afterwards, one run for every concentration. In the ORNL
  adult male it overestimates the mean GTV dose by 5 % at 40 ppm and 20 % at 150 ppm.
  Pass it to reproduce earlier results or to scan concentrations.
- The ICRP 110 voxel phantoms support `"scaled"` only: they use it by default, with a warning.
- A finished scaled run in an explicit `folder=` is loaded with a warning, never overwritten.
- Fixed: `mean_rel_err` of `target_table` (and of the report) treated the mesh bins as
  independent and was 2 to 7 times too small. It now comes from the GTV region tally of an
  explicit run, else from the bins with their correlation. The doses do not change.
- `res.boron_method` and the dose report say which method was used. An explicit run warns when
  it is evaluated with a protocol of other concentrations.

## 0.14.4 — 2026-12-21 (released with 0.15.0)

**Clearer BSA tables and plots**

- `pk.load_bsa("ardana-sardjono")` offers one design, the optimal R-0223. The other candidates
  of the search (`"R-0231"`, `"S1-0307"`, ...) are no longer selectable; `from_vars()` still
  takes nine numbers for advanced use.
- `dimensions()` of the Ardana & Sardjono BSA drops the `status` column and the `design` row;
  the remaining columns are parameter, value, unit and note. The Kansai table keeps its
  status column, which says which dimensions are published and which are estimated.
- `bsa.plot()` and `bsa.plot_3d()`: material names in sentence case with spaces
  ("Lead fluoride", not "lead_fluoride"); the beam-port label stays inside the plot.
- `bsa.materials()`: the material keys of a BSA, for `plot_3d(include=..., exclude=...)`.
  `bsa.plot_3d()` gains `include=` and names the valid keys when it gets an unknown one.
- Arguments of the beam set-up plots (`views`, `window`, `show_bsa`, `bsa_opacity`, ...) given
  to `bsa.plot()` or `bsa.plot_3d()` raise a `TypeError` that points to
  `pk.beam_setup(...).plot()` / `.plot_3d()`.
- Notebook `06_BNCT_brain_tumor`: the BNCT workflow with both BSAs, from the dump spectra to
  the dose report of a brain tumor in the ORNL adult male.

## 0.14.3 — 2026-12-19

**Tumor and organ DVHs keep bins that scored no dose**

- The GTV, CTV and PTV statistics (`target_table`, `dvh`, `prescription_time`) used to treat a
  tumor-mesh bin as outside the body when it scored no dose. With few histories, bins inside the
  body can score nothing; they dropped out of the volume and biased the mean, the minimum and
  D90 upward. A bin now counts as in the body when its center lies in a body voxel or
  tetrahedron of the phantom (or it scored dose), so such bins stay in with dose 0. Results where
  every bin inside the body scored dose are unchanged.
- The organ DVHs of the organ dose mesh (`organ_dvh`, `organ_dvh_table`, `organ_peak`) keep
  their zero-dose bins too: those bins come from the phantom geometry, so they are in the organ.
- No PHITS rerun is needed; finished runs give the corrected values when loaded.

## 0.14.2 — 2026-12-19

**Run-cache and MRCP fixes**

- `pk.NeutronBeam(spectrum=...)`: the run cache now tells spectra with the same energy bins but
  different weights apart. Before, such a beam could load the run of another spectrum.
  Monoenergetic beams keep their cache keys.
- `pk.simulate_bnct_mrcp(beam, "AM", position=...)` without `phantom=` no longer fails with
  `AttributeError`: the mesh is read once to cut the beam path out of the mesh container.
- The organ dose mesh fractions cached in a run folder are keyed by the phantom too, so a
  `folder=` reused for another phantom does not mix their organs. Existing runs recompute the
  fractions once (no PHITS rerun).
- Cached BNCT dump runs are unchanged.

## 0.14.1 — 2026-12-19

**The Kansai beam is also calibrated to the measured thermal flux in water**

- With the 0.14.0 calibration, the Kansai dump gave 1.9 times the thermal-neutron flux in water
  measured by Hu et al. (Radiat. Oncol. 16, 243, 2021) for the 12 cm collimator at 1 mA. This
  was the cause of the common factor of about 1.6 between the brain benchmark of that paper and
  phitskit. `pk.load_dump("kansai")` now also scales neutrons below 40 keV by 0.53
  (`slow_neutron_factor` in `pk.DUMP_CALIBRATION`), which brings the thermal flux in water to
  1.33 / 1.08 × 10⁹ cm⁻² s⁻¹ at 2 / 4 cm (measured 1.33 / 1.05; checked with PHITS 3.370). The
  fast-neutron and photon factors are unchanged. Absolute Kansai doses from boron, nitrogen and photons fall by about
  half; irradiation times for a prescribed dose roughly double.
- The free-air epithermal flux of the calibrated Kansai dump is now 0.56 × 10⁹ cm⁻² s⁻¹, half
  the published 1.2 × 10⁹; per epithermal neutron the fast-neutron kerma is 7.4e-13 Gy cm² and
  the gamma kerma 3.8e-13: see [Calibrated beam](guide/therapy/bnct/kansai.md#calibrated-beam).

## 0.14.0 — 2026-12-18

**The Kansai beam is calibrated to the published NeuCure beam quality**

- The modeled Kansai BSA uses estimated dimensions (the drawings are not published). Its free
  beam has the measured epithermal flux, but about 6 times the fast-neutron and gamma kerma
  per epithermal neutron of the real NeuCure beam: D_f/phi_epi = 4.2e-12 Gy cm² against
  6.6e-13 (IAEA CRCP-BOR-002), D_g/phi_epi = 1.2e-12 against the IAEA limit of 2e-13. No
  change of the estimated layer thicknesses reaches both the fast-neutron figure and the flux.
  `pk.load_dump("kansai")` now scales the weights of neutrons above 40 keV (× 0.0251) and of
  photons (× 0.164) so that the free beam matches 6.6e-13 and 2.0e-13 Gy cm² (checked with
  PHITS: 6.61e-13 and 2.0e-13). The epithermal and thermal neutrons are not changed.
  `pk.load_dump("kansai", calibrated=False)` gives the dump of the modeled geometry as before.
  The factors are in `pk.DUMP_CALIBRATION`.
- Kansai results change: in the brain benchmark of Hu et al. (2021) the normal-brain dose falls
  from 19 to about 7 Gy-Eq per hour and the tumor-to-brain ratio rises from 7 to 15, as in the
  reference. Kansai examples in these docs made with earlier versions overestimate the
  normal-tissue doses.
- `BeamDump.scale(factor, particle, emin, emax)` and `BeamDump.calibrate(calibration)`.

## 0.13.0 — 2026-12-17

**Idealized neutron beams for benchmarks**

- `pk.NeutronBeam(energy=... | spectrum=(edges, weights), radius=...)`: a parallel disc of
  monoenergetic neutrons or of a given spectrum, with no BSA behind it, for reproducing
  published BNCT benchmarks (for example the 10 eV - 10 keV beams of Hervé et al.). It goes
  wherever `simulate_bnct` takes a beam. `intensity=` (neutrons/s, default 1e9) sets the rates
  of the result tables only; optional `photon_fraction`/`photon_energy` add photons.
- `res.per_source(organ, protocol=None)`: dose components (and weighted doses) per source
  particle, the unit benchmark papers tabulate.
- `validation/brain_bnct/campaign.py`: the brain BNCT validation campaign (three published
  studies), made of short cached runs that can be paused (`--pause`, or Ctrl+C) and resumed.

## 0.12.2 — 2026-12-17

- `res.plot_organ_dvh(..., targets=)` draws the tumor target volumes in the same DVH or dose
  histogram as the organs (thick dashed lines, tumor boron and CBE): `"auto"` (default) adds
  the GTV when the run has a tumor, `("GTV", "CTV", "PTV")` adds all three, `None` shows the
  organs only.

## 0.12.1 — 2026-12-17

- Region outlines on dose maps are now white with a thin dark edge, so they are visible on
  every color of `jet` (the black lines of 0.12.0 disappeared in the dark blue).
  `outline_style={"color": "black", "halo": False}` gives the old look;
  `pk.plot_outlines(..., halo=False)` drops the edge.

## 0.12.0 — 2026-12-17

**American spelling, and region outlines on dose maps**

- phitskit now uses American spelling throughout: API, messages and documentation
  (`tumor`, `center`, `color`, `optimized`, `stylized` ...). The British names of 0.11.0 keep
  working for now and raise a `DeprecationWarning`:
  `pk.TumourSphere` → `pk.TumorSphere`, `centre=` → `center=`, `tumour=` → `tumor=`,
  `tumour_resolution=` → `tumor_resolution=`, `tumour_to_blood` / `cbe_tumour` →
  `tumor_to_blood` / `cbe_tumor`, `res.tumour_dose` / `res.tumour_edges` / `res.tumour()` →
  `res.tumor_dose` / `res.tumor_edges` / `res.tumor()`, `let_centre=` → `let_center=`,
  `beam_setup(tumour=)` → `beam_setup(tumor=)`.
- Finished BNCT runs of 0.11.0 are still found and loaded without running PHITS again: the
  cache key is unchanged and the old `run_<component>_tumour.out` files are read. New runs
  write `run_<component>_tumor.out`. ICRP organ names (for example `oesophagus`) keep the
  spelling of the ICRP data files.
- `res.plot_map` outlines the phantom's regions over the dose map: `outlines="organ"`
  (default), `"group"`, `"body"` or `None`, and `outline_style=` for the lines. `res.plot_slice`
  outlines them too; its `phantom` is now optional (the irradiated phantom).
- `BNCTDoseResult.phantom` keeps the irradiated phantom; an MRCP run made without loading the
  mesh loads it the first time a map is drawn.
- New `pk.plot_outlines(ph, axis, value, ax)` and `pk.slice_outlines` (exact for MRCP, voxel
  edges for ICRP 110 and ORNL); `plot_slice(..., outlines=True)` on any phantom cut (on by
  default for `color_by="value"`).

**Organ peak doses and DVHs, IsoE labels and a BNCT dose report**

- Every `pk.simulate_bnct` run scores an **organ dose mesh** (24 cm cube, 0.5 cm bins, around
  the tumor or the beam entry; `organ_mesh=`, `organ_mesh_size=`, `organ_mesh_resolution=`).
  New: `res.organ_dvh_table(proto, minutes)` (max, D0.1cc, D1cc, D2, D50, D98, mean,
  coverage per organ), `res.organ_dvh(organ, proto)`, `res.organ_peak(organ, proto)` and
  `res.plot_organ_dvh(proto)` (cumulative DVH or, `cumulative=False`, the dose histogram of each
  organ).
- `res.tolerance_check`, `tolerance_report` and `max_irradiation_time` compare `max` limits
  with the organ peak from the mesh (column `basis`; `peak="D0.1cc"` etc.) instead of the organ
  mean.
- `proto.isoe_label()` gives the dose unit with its factors, e.g. `Gy (IsoE; RBE_H = 3.2,
  RBE_N = 3.2, RBE_gamma = 1, CBE = 3.8)`, as the IAEA asks; `proto.describe()`.
- `res.report(proto, minutes=None, path=None)`: Markdown dose report with the items asked for
  by the IAEA (2023, section 12.6) and ICRU 83: set-up and proton charge, boron and weighting,
  tumor D98/D90/D50/D2, organ peaks, limits, dose components, Monte Carlo details and
  uncertainty. `res.meta` holds the set-up and calculation details.
- Runs finished by older versions load as before (without the mesh); `rerun=True` adds it.
- New guide page: BNCT → Organ peaks, DVHs and dose report.

## 0.11.0 — 2026-12-17

**Normal-tissue tolerance check for BNCT**

- `res.tolerance_check(protocol, minutes)` compares the weighted organ doses of a
  `pk.simulate_bnct` run with 45 published limits and returns, worst first, the dose, the
  limit, the ratio, a status (`exceeded`, `near`, `ok`), the minutes until the limit is reached
  and the **effect to expect** (radiation necrosis, mucositis, alopecia, xerostomia, myelitis,
  cataract ...), with the endpoint and the reference.
- Four sets of single-session limits: `"bnct"` (normal brain, IAEA 2023; oral mucosa 12 Gy-Eq,
  JHN002; scalp skin 8.5 Gy-Eq, JG002), `"tg101"` (AAPM TG-101, one fraction), `"conventional"`
  (QUANTEC, Emami, AIRO 2014, thyroid 2022, converted from EQD2 with the linear-quadratic model)
  and `"icrp118"` (lens, gonads, red bone marrow thresholds).
- `res.tolerance_report(protocol, minutes)`: text summary of the exceeded and near limits.
- `res.max_irradiation_time(protocol)`: minutes until the first BNCT or TG-101 limit, and the
  dose-limiting organ.
- `pk.tolerance_table()`, `pk.ToleranceLimit` (your own limits), `pk.eqd2`,
  `pk.single_fraction_dose`.
- New guide page: BNCT → Normal-tissue tolerance, with the full table of limits, effects and
  sources, and the side effects reported in the JHN002 and JG002 trials.

## 0.10.7 — 2026-12-17

- Default threads of every `simulate_*` (`pk.simulate_bnct`, `pk.simulate_bnct_mrcp`,
  `pk.simulate_dump`, `pk.simulate_bsa`, `pk.simulate_water`, `pk.run_bragg_library`,
  `pk.simulate_sobp`): all logical cores but two, at least 1 (`pk.default_threads()`), instead
  of all cores, so the computer stays usable. `threads=0` still takes every core. The
  `PHITSKIT_THREADS` environment variable sets the default for every run.
- MRCP phantoms run again on Windows: PHITS 3.370 hung for hours after reading the mesh when
  `tfile` held a long path, as phitskit wrote it. The `.ele` and `.node` files are now linked
  into the run folder (a hard link, or a copy on another drive) and `tfile` is just their name.
  A short MRCP BNCT run now starts in under a minute; the PHITS MRCP sample runs in 5 minutes.
- MRCP BNCT runs no longer lose particles: the beam port usually lies inside the mesh
  container's box, where PHITS loses particles that start outside every tetrahedron. The
  beam path upstream of the port is now cut out of the container (a cylinder that stops short
  of the body), so the beam starts in empty space.

## 0.10.6 — 2026-12-17

**Faster BNCT runs in phantoms**

- Dump beams on several OpenMP threads now use PHITS's fast dump reading (`idmpomp = 1`):
  `threads=0` went from 95 s to 22 s (5.7x faster than one thread instead of 1.3x) on a 14-core
  laptop. Results agree with single-thread runs within their statistical errors but are not
  bit-reproducible; `reproducible=True` in `pk.simulate_bnct`, `pk.simulate_bnct_mrcp`,
  `pk.simulate_dump` and `BeamDump.source` restores the old behavior.
- **All cores by default:** `threads=0` is now the default of `pk.simulate_bnct`,
  `pk.simulate_bnct_mrcp`, `pk.simulate_dump`, `pk.simulate_bsa`, `pk.simulate_water`,
  `pk.run_bragg_library` and `pk.simulate_sobp` (was 1). Pass `threads=1` for a single thread.
- `outfield_radius=` sets where the roulette below starts (default: the aperture radius).
- `outfield_keep=` in `pk.simulate_bnct` and `pk.simulate_bnct_mrcp` (dump beams): Russian
  roulette on the dump particles that leave the BSA face outside the beam aperture. About 96 %
  of the `"ardana-sardjono"` dump particles (97 % of its neutron weight) leave outside the 5 cm
  aperture, so they take most of the run time. `outfield_keep=0.1` transports one in ten of
  them with ten times the weight: expected doses unchanged, larger errors for doses that come
  from the leakage. Default 1 (all particles, as before). Also `BeamDump.roulette(keep)`.
- A dump is written once into `_dumps/` next to the run folders and reused by every run with
  the same particles, instead of a fresh copy (1.2 GB for the whole `"ardana-sardjono"` dump) in
  each run folder. Copies left in old run folders are removed when that run is repeated; old
  run folders can be deleted by hand.
- The BSA collision check scans only the body's surface voxels of ORNL and ICRP 110 phantoms
  (same result, about 5 times faster: 10 s to 2 s per run for the ORNL adult male).
- ORNL phantoms: with any source other than the sample's own, its 1 cm cesium source sphere
  (cell 1, 100 cm in front of the body) is now air. Before, it stayed in the geometry.

## 0.10.5 — 2026-12-17

- `histories=` now limits a dump beam in `pk.simulate_bnct`, `pk.simulate_bnct_mrcp` and
  `pk.simulate_dump`: only the particles of the first `histories` source protons are run (whole
  batches; fewer than one batch is taken exactly), for quick tests. Doses stay per source proton,
  so they are scaled correctly. Default: the whole dump, as before. Before, `histories` was
  ignored for a dump.
- `BeamDump.first(n)` keeps exactly `n` protons when `n` is less than one batch.
- `threads=` (OpenMP, `$OMP`) in `pk.simulate_bnct`, `pk.simulate_bnct_mrcp`,
  `pk.simulate_water`, `pk.run_bragg_library` and `pk.simulate_sobp`, as in `pk.simulate_bsa`
  and `pk.simulate_dump`. `threads=0` uses all cores. Changing `threads` reuses a finished run.

**`pip install git+https://...` downloads no images**

- The library needs no figures, so they are no longer on `main`. Docs images, the interactive
  3D pages and the executed notebooks (with outputs) moved to the new `media` branch. `main`
  keeps the notebooks with outputs cleared. The tree that `pip install git+https://github.com/rioAgustian/phitskit`
  downloads went from about 30 MB (17 MB packed) to about 1 MB.
- README images and notebook links point to the `media` branch; the docs build fetches the
  media itself (MkDocs hook `tools/media.py`).
- `python tools/media.py fetch | publish | strip` manages the media; a test keeps images and
  notebook outputs off `main`.

## 0.10.4 — 2026-12-17

- Progress bar fix: the bar now shows the total, percentage and time left
  (e.g. `48%| 1.20M/2.50M [04:43<05:06, 4.25khist/s, batch 23]`). It read the number of
  batches from a misspelt key (`maxbas` instead of PHITS's `maxbch`), so it never knew the
  total and showed `1.20M/?`.

## 0.10.3 — 2026-12-17

- `pk.simulate_bnct` refuses a set-up where the BSA cuts into the body
  (`pk.BSACollisionError`), since it cannot be done in a real treatment;
  `allow_collision=True` runs it anyway. The check needs the loaded phantom (MRCP, ICRP 110
  voxel or ORNL) and a beam that knows its BSA.
- `pk.beam_setup` takes `"AM"`/`"AF"` to load the MRCP phantom, warns
  (`pk.BeamSetupWarning`) when the BSA cuts into the body or the port is inside it, and
  `setup.plot()` labels such set-ups in red.
- `setup.plot()` draws the BSA where the plane through the target crosses it, instead of its
  projection, which covered the body for tilted beams.
- Stopping a PHITS run: Jupyter's "Interrupt kernel" (or Ctrl+C) now stops `pk.run_phits` and
  every `pk.simulate_*`, ending PHITS and all processes it started (wrapper script, PHITS,
  MPI/OpenMP workers) on Windows, Linux and macOS, then ends the cell with `KeyboardInterrupt`.
  `timeout=` stops the whole process tree the same way. Before, the kernel waited for PHITS to
  finish and a stopped run could leave PHITS running in the background.

## 0.10.2 — 2026-12-17

- Beam angle as a variable: `pk.simulate_bnct(beam, ph, angle=60, tilt=0, tumor=tum)` (also
  `simulate_bnct_mrcp` and `aim_beam`). Angle 0 = from the front, 90 = from the phantom's left,
  180 = from the back, 270 = from its right; `tilt` raises the source towards the head.
  `pk.beam_direction(angle, tilt)` and `pk.beam_angles(direction)` convert between angles and
  direction vectors; `BNCTDoseResult.angle` and `.tilt` record them. Coplanar angled beams map
  the dose in the axial plane, and oblique `direction` vectors now get the axis plane closest
  to the beam instead of the plane of their largest component.
- Beam set-up preview before running PHITS: `pk.beam_setup(beam, ph, angle=, tilt=, tumor=)`
  places the beam exactly as `simulate_bnct` will and reports the port position, the depth of
  the target below the skin and whether the BSA would cut into the body (`setup.clearance`).
  `setup.plot()` (also `pk.plot_beam_setup`) draws the beam, port, BSA envelope and GTV/CTV/PTV
  on an axial cut and front and side views; `setup.plot_3d()` (`pk.plot_beam_setup_3d`) is an
  interactive 3D view with the real BSA layers at the beam port.
- Progress bar while PHITS runs (`pk.run_phits` and every `pk.simulate_*`): histories done
  out of `maxcas` x `maxbch`, batch, elapsed time and time left, from the `bat[ n] ncas = ...`
  lines PHITS prints after each batch, with `batch.out` as a fallback. Uses `tqdm` when
  installed. `run_phits(..., progress=False)` or `PHITSKIT_PROGRESS=0` turns it off;
  `quiet=False` also prints the PHITS console output live.

## 0.10.1 — 2026-12-17

- Dose maps use the jet color map by default (`BNCTDoseResult.plot_map`, organ coloring by
  value in `plot_slice`, `plot_projection` and `Phantom.plot_slice`); pass `cmap=` to change it.
- Documentation: jet dose figures; the home page sidebar lists the User guide, every sidebar
  section stays open, and headings 1 to 3 have distinct styles.

## Documentation update — 2026-12-17

- Radiation therapy > BNCT > Dosimetry in phantoms: real PHITS results of both BSA dumps on a
  brain tumor in the ORNL adult male (doses, DVHs, dose map, organ doses), replacing the
  figures with made-up numbers; the examples use `pk.load_dump`.

## 0.10.0 — 2026-12-17

**BSA dump sources and neutron spectra**

- `pk.load_dump("kansai")` or `"ardana-sardjono"` (also `pk.load_bsa_dump`): every neutron and
  photon at the beam port of either BSA, ready to use. The files (119 and 275 MB) are on the
  GitHub release `dump-data-v1`, downloaded and checked on first use only.
- `dump.plot_spectrum()`, `pk.plot_dump_spectra("kansai", "ardana-sardjono")` and
  `dump.spectrum()` (`DumpSpectrum.to_dataframe()`): neutron spectrum at the port, per lethargy
  or per MeV, absolute or normalized, with statistical errors.
- `pk.simulate_dump(dump, pk.TissueCylinder())`: dose components against depth in tissue from
  track-length kerma. `variance_reduction="wwg"` (off by default) makes weight windows in the
  phantom automatically with two short `[T-WWG]` runs: about half the error of the fast-neutron
  dose at depth for Ardana & Sardjono, but noisier boron and photon doses.
- `pk.simulate_bsa(..., dump=True, threads=, navigate=, seed=)`, `BSAResult.read_dump`,
  `BeamDump.merge`, `save`, `source`: make, join and reuse your own dumps.
- Fixed: `pk.simulate_bnct` and `pk.write_bnct_input` stopped with `UnicodeEncodeError` on
  Windows.
- Fixed: `write_ornl_input` copies the sections of the phantom file instead of using several
  `infl:{file}[n1-n2]`, which PHITS 3.370 rejects after the first one.
- Docs: Radiation therapy > BNCT > Dump sources and neutron spectra.

**BNCT dosimetry: every phantom, both BSAs, a spherical tumor**

- `pk.simulate_bnct(beam, phantom, position, direction, tumor=...)`: BNCT doses in any
  phitskit phantom: MRCP (ICRP 145), ICRP 110 voxel and ORNL stylized, with the beam of either
  BSA (Kansai, Ardana & Sardjono) as a dump, a `BSAResult` or the BSA model.
  `pk.simulate_bnct_mrcp` now calls it.
- `pk.TumorSphere(center, gtv_radius, ctv_margin, ptv_margin)` (or `TumorSphere.at(phantom,
  organ, ...)`): a spherical tumor with adjustable center, GTV radius and CTV and PTV margins,
  scored on a fine `[T-Deposit]` mesh around the PTV in the phantom's own tissues.
- `BNCTDoseResult.target_table` (mean, min, max, D98, D95, D90, D50, D2 and component means of
  the GTV, CTV and PTV), `dvh`, `plot_dvh`, `prescription_time(dose, protocol, volume, metric)`;
  `plot_map` outlines the target volumes.
- `pk.aim_beam` and the new `pk.organ_centroid` work for every phantom; the beam can be aimed
  at a tumor, and the port may sit inside the phantom's box as long as it is outside the body.
- 10B is added to every phantom material given by mass fractions (MRCP, voxel and ORNL
  formats); atom-fraction materials such as air are left as they are.
- `write_mrcp_input`, `write_voxel_input`, `write_ornl_input`: new `material`, `parameters`
  and `tallies` arguments, and `source` may be the text of the whole section.
- Docs: Radiation therapy > BNCT > Dosimetry in phantoms (organs, tumor).

## 0.9.0 — 2026-12-16

First release on PyPI: `pip install "phitskit[interactive]"`.

**BNCT: organ dosimetry in the MRCP phantoms**

- `pk.simulate_bnct_mrcp(beam, sex, position, direction)`: irradiates MRCP-AM/AF with a BNCT
  beam and reads the mean absorbed dose of every organ in five components (boron per ppm of
  10B, nitrogen, hydrogen, other nuclei, photon), using `[T-Deposit]` with `mother` and the
  kerma approximation. The beam is a dump of the BSA exit (any object with
  `source(path, position=, direction=)`, e.g. `pk.BeamDump`, or a saved `.npz`), a
  `BSAResult` or a BSA model (port spectra as a parallel disc beam).
- `pk.BNCTProtocol`: blood 10B concentration, tissue-to-blood ratios, CBE and RBE factors,
  tumor ratio and CBE, keyed by organ ID, name, part of a name or tissue group. Defaults
  (all adjustable): 25 ppm in blood, tumor/blood 3.5, CBE 1.3 normal tissue (skin 2.5, mucosa
  4.9) and 3.8 tumor, RBE 3.2 for nitrogen and fast-neutron doses, 1.0 for photons.
- `BNCTDoseResult`: `table(protocol, minutes)`, `components`, `tumor`, `weighted_rate`,
  `treatment_time`, `plot_organs`, `plot_map` (dose map through the beam axis), `plot_slice`,
  `to_dataframe`.
- `pk.aim_beam(phantom, target, direction, gap)`: beam port position aimed at an organ.
- `pk.write_bnct_mrcp_input`, `pk.bnct_source`, `pk.spectrum_source`, `pk.read_bnct_doses`.
- Docs: Radiation therapy > BNCT > Organ dosimetry in MRCP phantoms, with head-and-neck and
  brain examples on a user-chosen phantom (AM or AF). Not yet run with real PHITS.

## 0.8.0 — 2026-12-16

**Faster installation**

- Recommended install is now the source archive of `main` (a few hundred kB, no `git`) or a
  prebuilt wheel from the GitHub releases, instead of `git+https://...`, which cloned about
  30 MB of notebooks and docs images and built the package locally.
- `.gitattributes` keeps notebooks, docs, tests and tools out of GitHub's source archives.
- New GitHub Actions workflow builds the wheel and sdist on every `v*` tag, attaches them
  to the GitHub release and publishes them to PyPI (trusted publishing).
- Docs: table of optional extras; the large `notebook` extra is only for setups without Jupyter.

**Naming convention: lowercase, no spaces**

- Every user-facing name is now lowercase with no spaces; acronyms and chemical symbols keep
  their capitals. Tissue groups: `"Muscle"` -> `"muscle"`, `"Adipose / RST"` -> `"adipose/RST"`,
  `"Cortical bone"` -> `"cortical_bone"`, `"Brain / CNS"` -> `"brain/CNS"`, ORNL `"Soft tissue"` ->
  `"soft_tissue"`. Organ names (MRCP, voxel `pk.ICRP110_ORGANS`, ORNL), BSA slabs and parts
  (`"Pb_reflector"`, `"CaF2_moderator"`), BSA material labels (`"beryllium_target"`,
  `"LiF-polyethylene"`, `"void"`) and the legends of the 2D and 3D viewers follow the same rule.
- Backward compatible: `include_groups=`, `exclude_groups=`, `opacity={...}`,
  `pk.GROUP_COLORS[...]` and `ph.find(...)` also accept the old spellings.
- New `pk.to_label(name)` / `pk.label_key(name)` (module `phitskit.naming`) to convert names.
- `BSAMaterial.description` keeps the long material text for PHITS input comments.
- Docs: new Conventions > Naming section; examples, notebooks, BSA figures and interactive 3D
  pages use the new names.

**BNCT: interactive 3D view of the beam shaping assemblies**

- `bsa.plot_3d()` (also `BSAModel.plot_3d()` and `pk.plot_bsa_3d`): Plotly 3D model of a BSA,
  made by turning the exact (r, z) cell boundaries about the beam axis, with an adjustable
  cut-away wedge, one legend entry per material (click to hide), hover with material, density
  and parts, the proton beam and the beam port. Needs the `interactive` extra.
- `pk.bsa_meshes(bsa)`: the triangle meshes, one per material.
- Docs: new page Radiation therapy > BNCT > Interactive 3D BSA with both assemblies embedded.

**Documentation: a visual home page**

- The home page now shows what phitskit can do at a glance: a hero with quick links, eight
  feature cards with figures (phantoms, cuts, shaded views, interactive 3D, organ dose maps,
  proton beams, both BNCT BSAs), a seven-step workflow strip, tabbed code examples, the
  interactive 3D demo embedded, and a figure gallery.
- `mkdocs.yml`: adds the `pymdownx.tabbed` and `pymdownx.emoji` extensions.

**Documentation: two-part structure**

- The user guide is split into **Phantoms** (MRCP, voxel, ORNL, plotting, interactive 3D, organ
  dose with PHITS) and **Radiation therapy** (Proton therapy, BNCT), each with an overview page.
  The side navigation shows the nesting with indents and guide lines. The API reference is
  grouped the same way.
- Guide pages moved to `guide/phantoms/` and `guide/therapy/{proton,bnct}/`; "Coupling with
  PHITS" is now "Organ dose with PHITS". Old URLs redirect to the new ones (`mkdocs-redirects`,
  added to the `docs` extra).
- Home page: smaller logo; feature cards and feature list grouped by the two parts.

## 0.7.0 — 2026-12-16

**BNCT: the optimized Ardana & Sardjono beam shaping assembly**

- `ArdanaSardjonoBSA` (`pk.load_bsa("ardana-sardjono")`): the Bayesian-optimized version of the
  Ardana & Sardjono (2017) BSA, design R-0223 by default. 30 MeV protons on Be in an Al
  moderator, a tapered Al moderator and LiF filter (one `kz` cone), B4C, Pb, a Bi aperture, a
  PbF2 reflector and a Pb shield. It keeps the nine design variables `var_1` ... `var_9`, has
  `from_vars()` and the labeled designs of the search (`"R-0223"`, `"S1-0307"`, ...), and
  publishes the R-0223 reference values in `BSAResult.summary()`.
- `Segment.r_out_hi`: tapered (conical) segments, written as one-sheet `kz` surfaces and
  handled by `plot`, `material_at` and `csg_check`. `BSAModel.surroundings`: `"air"` or
  `"void"`.
- New materials: `lif`, `b4c`, `pbf2`, `bi`. Run folders are named after the BSA.

## 0.6.0 — 2026-12-16

**BNCT: the beam shaping assembly of the Kansai BNCT Medical Center**

- `KansaiBSA` (`pk.load_bsa("kansai")`): the NeuCure / C-BENS beam shaping assembly of the Kansai
  BNCT Medical Center, Osaka Medical and Pharmaceutical University. 30 MeV protons on a 5.5 mm,
  19 cm Be target; Pb, Fe, Al, CaF2, Al, Cd, Pb gamma shield and a LiF-polyethylene collimator
  (10, 12 or 15 cm; 0, 5 or 10 cm extension). Every dimension is labeled published, inferred,
  estimated (from IAEA CRCP-BOR-002 Fig. X-1) or assumed: `bsa.dimensions()`.
- `write_bsa_input` (spectrum or gshow mode, geometric splitting, PHITS predefined or explicit
  materials, JENDL-5 proton data for 9Be), `simulate_bsa` (one call, cached runs) and `BSAResult`
  (port spectra, thermal / epithermal / fast / photon flux at 1 mA, IAEA ratios, plots).
- IAEA beam-quality criteria: epithermal flux, thermal/epithermal ratio, current-to-flux ratio
  (`[T-Cross]` through the aperture), fast-neutron and gamma kerma dose per epithermal fluence
  (tissue kerma multipliers with `C` from the total atoms per gram, `pk.kerma_constant`).
  `BSAResult.criteria(limits="iaea2023" | "tecdoc1223", k=2)` reports values, propagated errors,
  k-sigma adjusted values, margins and pass flags (`pk.BEAM_LIMITS`, `pk.read_beam_quantities`).
- Weight windows: `simulate_bsa` (default `variance_reduction="wwg"`) first runs a `[T-WWG]`
  generation and then the main run with `infl:{wwg.out}`; `"importance"` and `"none"` remain.
  Inputs set `negs = -1` and `igamma = 2`; energy tallies reach 40 MeV.
- `BSAModel`, `Slab`, `Segment`: a generic coaxial assembly description for further BSAs, with
  `plot()` and `csg_check()` (no gaps or overlaps, checked with phitskit's CSG engine).

## 0.5.0 — 2026-12-15

**One-call simulations and a parser tested on real PHITS outputs**

- `simulate_water(beam, ...)` writes the PHITS input, runs PHITS, checks that it finished and
  reads every tally into a `WaterResult` (depth dose, errors, Gy, Bragg metrics, lateral map,
  LET, plots, DataFrame). Runs are kept in `phitskit_runs/<name>_<id>` and reused when the
  settings are the same (`rerun=True` to force). `backend="auto"` falls back to the analytical
  model when PHITS is not installed.
- `simulate_sobp(proximal, distal)` chooses the energies, runs the library, designs the weights
  and checks the plan with one PHITS run. `run_bragg_library(energies)` returns a
  `BraggLibrary` directly. `check_phits()` reports where PHITS is.
- `PHITSRunError` quotes the end of `phits.out` when PHITS fails.
- Tally reader fixes, found on PHITS's own sample outputs:
    - `[T-LET]` written with `samepage = z` (all depth bins as columns of one table) was read
      as a single depth bin; both page layouts are now read.
    - Bin ranges on separate page lines (`#   z = ( a - b )`) are parsed (`page["z_range"]`).
    - Axis titles (`x: z [cm]`) are kept, and `Map.oriented("r", "z")` orients 2D maps.
    - 2D maps drawn as contours (`h2:`) and other ANGEL map types are read.
    - Relative errors of 2D maps are read from `<file>_err.out` (`Map.error`).
    - Fortran numbers without `E` (`1.2345-100`) are read as one number.
    - `Table.series()` returns every curve of a table (several particles or bins).
- Documentation: the proton guide is rewritten around the one-call API.

## Documentation update — 2026-12-15

- New proton-beam user guide in six pages: overview, Tutorial 1 (a Bragg peak), beam, phantom
  and tally options, reading PHITS results, Tutorial 2 (a spread-out Bragg peak) and
  troubleshooting.
- New color palette, "night owl" navy with amber, taken from the logo.

## 0.4.0 — 2026-12-15

**Proton beams (roadmap phases 1-2), interactive 3D, bundled ORNL phantoms**

- `ProtonBeam`, `WaterPhantom` (water cube by default, or cylinder), `write_water_input`
  (PHITS recommended particle-therapy settings, Gaussian spot and energy spread,
  multi-energy `<source>` fields, optional `[T-LET]` and r-z map), `write_bragg_library`
  (with `run_all.bat`/`run_all.sh`).
- `csda_range_water` (Bethe, I = 75 eV; within 0.12 % of NIST PSTAR, 90-190 MeV),
  `energy_for_range`.
- `phitskit.tally`: readers for PHITS tally outputs (1D tables, 2D `hc:` maps, all pages);
  `read_depth_dose`, `read_let_spectra`, `dose_averaged_let`.
- `bragg_metrics` (peak, R90/R80/R50/R20, distal fall-off, peak-to-entrance) and
  `bortfeld_bragg` (Bortfeld 1997 analytical Bragg curve).
- SOBP: `sobp_energies`, `BraggLibrary` (from PHITS outputs or the analytical model),
  `design_sobp` (NNLS weights), `SOBPPlan` (plot, table, PHITS beams), `sobp_metrics`.
- `plot_3d`: interactive Plotly 3D for MRCP, voxel and ORNL phantoms (legend toggles,
  hover names, opacity per tissue, value coloring, HTML export).
- The seven ORNL phantoms are bundled (`phitskit/data/ornl`), converted from the MCNP-4B
  inputs of Krstić & Nikezić (2007), with citations and a list of known issues;
  `tools/mcnp2phits.py` added.
- Notebooks `04_proton_bragg_peaks_and_SOBP` and `05_interactive_3d`.

## 0.3.0 — 2026-12-15

**ORNL stylized (mathematical) phantoms**

- `phitskit.csg`: numpy evaluator for PHITS/MCNP combinatorial geometry: `p, px/py/pz,
  s/so/sx/sy/sz, sq, gq, cx/cy/cz, c/x c/y c/z, kx/ky/kz, tx/ty/tz` surfaces, `[Transform]`
  (*M* = ±1), cells with `:`, parentheses, `#n` and `#(...)`. Agrees with PHITS `[T-Gshow]` on
  99.0–99.9 % of pixels for all seven ORNL phantoms.
- `ORNLPhantom`, `load_ornl`: the ORNL family (newborn … adult male) from PHITS inputs;
  cached 0.2 cm voxelization; planar cuts evaluated directly from the surfaces; exact
  first-surface refinement of projections; ORNL tissue grouping (new group *Soft tissue*).
- Geometry audit: overlapping cells and gaps (`check`), geometry volume vs. `[Volume]`
  (`volume_check`), and `left_right_check` (also available for voxel phantoms).
- `write_ornl_input`: gshow / 3dshow / dose inputs reusing the phantom input via `infl:`.
- `load_phantom("ornl", name)`.
- Notebook `03_ORNL_stylised_phantoms`.

## 0.2.0 — 2026-12-15

**ICRP 110 voxel phantoms**

- `VoxelPhantom`, `load_voxel`: read PHITS voxel inputs (`male.inp`, `female.inp`: `lat=1`
  cell, `fill=` range, unit-voxel and box surfaces) and lattice files; cached as compressed
  binary.
- `ICRP110_ORGANS`: ICRP 110 organ-ID names. Voxel-counted volumes match PHITS `[Volume]`
  (relative difference < 10⁻¹⁰); masses are 73.15 kg (AM) and 60.03 kg (AF).
- `PhantomBase`: one API (`organ_table`, `find`, `plot_*`) for MRCP and voxel phantoms;
  `load_phantom(kind, sex)` chooses the type.
- Voxel renderers: first-hit projection with smoothed-depth shading; exposed-face organ
  surfaces.
- `write_voxel_input`: gshow / 3dshow / dose inputs that pull materials, organ cells and
  `[Volume]` from the PHITS sample with `infl:{file}[n1-n2]`; `ivoxel` workflow.
- Notebook `02_ICRP110_voxel_vs_MRCP`.

## 0.1.0 — 2026-12-15

**First release: ICRP 145 MRCP**

- Readers for TetGen `.node`/`.ele`, MRCP `.cell`/`.material`; binary mesh cache.
- Organ table with anatomical tissue groups; volumes checked against `VOL=`.
- Exact planar cuts, orthogonal views, z-buffer shaded projections, 3D organ surfaces.
- `write_mrcp_input`, `run_phits`, `read_tdeposit_reg`, `values_from_tally`.
- Notebook `01_MRCP_phantom_visualisation`.
