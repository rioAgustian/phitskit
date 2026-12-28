# BNCT physics model and validation

## Dose model

- Components scored with `[T-Deposit]` per organ (kerma approximation for neutrons):
  **boron** (per 1 ppm ¹⁰B added to tissue, scaled afterwards), **nitrogen**, **hydrogen**,
  **photon**, and **other** (O, C, ...), which is scored but not counted in the doses unless
  `include_other=True` (maintainer's decision, 0.19.0). The validation results below include it.
- Default weighting (all adjustable via `bnct_protocol`): CBE 1.3 normal tissue, 3.8 tumor;
  RBE 3.2 for thermal (N) and fast neutrons; photons 1.0; blood boron 25 ppm; tumor/normal
  ratio 3.5; skin CBE 2.5, mucosa 4.9, skin T/B 1.5. Reported in Gy-Eq (IsoE label).
- Tumors: `tumor_sphere(center, gtv_radius, ctv_margin, ptv_margin)` scored on a fine mesh.
- Beam axes follow ICRP phantom axes (+x left, +y posterior, +z head). angle 0 = anterior,
  90 = from the left, 180 = posterior, 270 = right; tilt > 0 tilts the source toward the head
  (90 = vertex).

## BSAs

- **Kansai (NeuCure, 30 MeV p on Be).** Exact drawings are proprietary; dimensions were scaled
  from IAEA CRCP-BOR-002 Annex X (Fig. X-1) and are labeled *estimated*. The modeled free
  beam had ~6x the fast-neutron and gamma kerma per epithermal neutron of the real beam, so
  `load_dump("kansai")` is **calibrated** (`pk.DUMP_CALIBRATION`):
  - 0.14.0: neutrons > 40 keV × 0.0251, photons × 0.164 → D_f/φ_epi = 6.6e-13 Gy cm²,
    D_γ/φ_epi = 2.0e-13 Gy cm² (IAEA figures).
  - 0.14.1: neutrons < 40 keV × 0.53 → thermal flux in water 1.33 / 1.08 × 10⁹ cm⁻² s⁻¹ at
    2 / 4 cm (measured by Hu et al. 2021: 1.33 / 1.05). Free-air epithermal flux is then
    ~0.56 × 10⁹, half the published 1.2 × 10⁹ — a known, documented inconsistency.
  - `calibrated=False` gives the raw modeled dump.
- **R-0223.** The maintainer's Bayesian-optimized design (5 IAEA criteria); baseline layout from
  Ardana & Sardjono (2017), which stays cited as the source. Run folders, dump files and PHITS
  titles keep the old key `bsa_ardana_sardjono`, so existing runs are still found.
  Reflector radius = var_6 + var_7 (var_7 is a margin) = 59.04 cm.

## Validation campaign (`validation/brain_bnct/campaign.py`)

25 short ORNL adult-male runs (+ optional MRCP), pausable and resumable.

| Case | Reference | Result |
|---|---|---|
| V1 | Hervé, Sauzet & Santos 2021 (arXiv:2102.02698), monoenergetic 10 eV–10 keV discs, brain tumor | Brain relative dose vs energy within 1–3 points. Skull dose flat vs energy (mismatch, open). Therapeutic gain of low energies ~5 % vs 54 % (open). |
| V2 | Hu et al. 2021, Radiat. Oncol. 16:243 (Kansai, PHITS, vertex 12 cm, 1 h) | After 0.14.0 calibration T/B = 14.9 (ref 14.7–16). After 0.14.1 thermal anchor the remaining uniform ~1.6x absolute offset is removed. MRCP run (pre-anchor) T/B 18.7. |
| V3 | Sulistiawati et al. 2025, Tri Dasa Mega 27(1):39 (ORNL-MIRD, 30 MeV cyclotron) | Trend comparison only (reference numbers internally inconsistent); trends match. |

Known geometry differences: ORNL brain semi-axes 6.6 × 8.6 × 5.75 cm vs Snyder 6 × 9 × 6.5 cm;
ORNL skin is one organ for the whole body, so scalp dose comes from the organ dose mesh.

## Things a physicist reviewer should question

- Whether calibrating the dump weights (rather than fixing the geometry) is acceptable, and
  how it is disclosed.
- The H-only vs total-atom neutron kerma constant in BSA figures of merit (`kerma_constant`).
- Kerma approximation and 1-ppm boron insertion into mass-fraction materials
  (`boron_method="scaled"`), which leaves out the flux depression by the real boron;
  `"explicit"` includes it.
- Statistical uncertainty of tumor D98/D2 with out-of-field roulette (`outfield_keep`, off by default).
