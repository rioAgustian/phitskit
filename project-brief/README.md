# phitskit project brief

A handoff for reviewers and agents who have not followed the project. Read
[`../AGENTS.md`](../AGENTS.md) first for the rules; this folder gives the context.

## Goal

Make PHITS usable from Python for medical-physics research, so that a student or researcher
can go from "phantom + beam" to "organ doses, DVHs and a report" in a few calls, without
hand-writing PHITS inputs. The near-term goal is **BNCT (boron neutron capture therapy) for
brain, head and neck tumors**: compare beam shaping assemblies (BSAs), scan beam angles, and
compute tumor and organ doses in realistic ICRP/ORNL phantoms.

A journal article on phitskit for BNCT is being prepared by the maintainer. It needs the
library validated against published brain-tumor BNCT dosimetry in ICRP or ORNL phantoms
(not simple water or Snyder phantoms). Validation comes before the article.

## Status (December 2026, version 0.14.1)

| Area | State |
|---|---|
| Phantoms (MRCP, ICRP 110 voxel, ORNL) | Done: load, slice, project, 3D, organ outlines |
| Proton therapy | Done: water pencil beams, Bragg metrics, SOBP design |
| BNCT BSAs | Kansai (estimated geometry, calibrated dump) and Ardana & Sardjono R-0223 |
| BNCT dosimetry | `simulate_bnct` in MRCP / voxel / ORNL, tumor GTV/CTV/PTV, organ DVH, tolerance, report |
| Beam setup | angle/tilt, 3D preview, BSA–body collision refusal |
| Validation | V1 and V3 trends match; V2 matched after Kansai calibration (see physics doc) |
| Performance | multi-threaded PHITS with `idmpomp=1` for dump sources (~5.7x) |

## Open work

- PR 45: notebook 06, "BNCT brain tumor, from the BSAs to the dose report" (awaiting a real-PHITS run).
- Remaining validation items: V1 skull dose is flat versus energy (mismatch with the reference);
  V1 therapeutic gain of low energies ~5 % versus 54 % in the reference; V2 in MRCP after the
  thermal anchor; V1/V3 in MRCP.
- Reporting gaps not yet covered: AD/AR/ADDR, photon-isoeffective dose model, systematic
  uncertainty budget.
- The maintainer is now using the library hands-on; findings arrive one at a time as issues/PRs.
- Possible later: an editable local dev setup on the maintainer's laptop; Web PHITS integration.

## Files in this folder

- [architecture.md](architecture.md) — modules, data flow, run cache
- [bnct-physics-and-validation.md](bnct-physics-and-validation.md) — BNCT model and results
- [workflow.md](workflow.md) — how changes are made, tested, released and documented
- [review-guide.md](review-guide.md) — suggested review focus and known risks
