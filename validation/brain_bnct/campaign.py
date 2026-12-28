"""Validation campaign of phitskit BNCT dosimetry against published brain-tumor studies.

V1  Hervé, Sauzet & Santos, Physica Medica (arXiv:2102.02698): monoenergetic neutrons
    (10 eV - 10 keV, 21 cm disc) from the vertex, tumor r = 1.5 cm at 4-8 cm depth.
V2  Hu et al., Radiat. Oncol. 16:243 (2021): Kansai NeuCure BSA, 12 cm collimator, vertex,
    tumor 1 cm diameter at 4 cm depth, 25 ppm, 1 h.
V3  Sulistiawati et al., Tri Dasa Mega 27(1):39 (2025): ORNL adult male, 30 MeV cyclotron
    BSA, left-lateral (90 deg) and posterior (180 deg) beams, boron 40-150 ppm (trends only).

The campaign is made of many short runs. Each finished run is cached by phitskit and skipped
next time, so the campaign can be stopped at any moment and resumed later:

    python campaign.py --list           what will run, and what is done
    python campaign.py                  run everything that is not done yet (ORNL only)
    python campaign.py --only V1        one study
    python campaign.py --mrcp           also the long MRCP run of V2 (2 h+ geometry set-up)
    python campaign.py --pause          ask a running campaign to stop after its current run
    python campaign.py --report         rebuild the result tables from finished runs only

Pause: create the file PAUSE next to this script (or run --pause); the campaign stops after
the run in progress. Stop now: Ctrl+C (or interrupt the notebook kernel); phitskit kills PHITS
and only the run in progress is lost (a few minutes). Closing the laptop lid has the same
effect as Ctrl+C. To resume, run the same command again.
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
import traceback
from pathlib import Path

import numpy as np

import phitskit as pk

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
RESULTS = HERE / "results"
PAUSE = HERE / "PAUSE"
LOG = RESULTS / "progress.csv"

MeV = {"10eV": 1e-5, "100eV": 1e-4, "1keV": 1e-3, "10keV": 1e-2}


# ----------------------------------------------------------------------------- protocols
def protocol_v1():
    # Hervé et al. Table 1: blood 15 ppm, tumor 3.5 (52.5 ppm), skin 1.5 (22.5 ppm), brain and
    # skull 1; CBE tumor 3.8, normal 1.3, skin 2.5; RBE 3.2 for neutrons and protons; gamma 1
    return pk.bnct_protocol(name="BPA (Hervé 2021)", blood_ppm=15.0, tissue_to_blood={"skin": 1.5},
                           cbe={"skin": 2.5}, default_cbe=1.3, rbe_hydrogen=3.2,
                           rbe_nitrogen=3.2, tumor_to_blood=3.5, cbe_tumor=3.8)


def protocol_v2():
    # Hu et al. Table 3: uniform 25 ug/g, tumor/blood 3.5; CBE tumor 3.8, skin 2.5,
    # brain and soft tissue 1.34; RBE nitrogen 2.9, hydrogen 2.4, gamma 1
    return pk.bnct_protocol(name="BPA (Hu 2021)", blood_ppm=25.0, tissue_to_blood={},
                           cbe={"skin": 2.5}, default_cbe=1.34, rbe_hydrogen=2.4,
                           rbe_nitrogen=2.9, tumor_to_blood=3.5, cbe_tumor=3.8)


def protocol_v3(tumor_ppm):
    # Sulistiawati et al.: tumor:normal 10:1; factors as phitskit defaults (3.8/1.3/3.2/1)
    return pk.bnct_protocol(name=f"BPA {tumor_ppm:g} ppm (Sulistiawati 2025)",
                           blood_ppm=tumor_ppm / 10.0, tissue_to_blood={}, cbe={"skin": 2.5},
                           tumor_to_blood=10.0)


# ----------------------------------------------------------------------------- geometry
_PH = {}


def phantom(kind):
    if kind not in _PH:
        _PH[kind] = (pk.load_ornl("AMALE", verbose=False) if kind == "ornl"
                     else pk.load_mrcp("AM", verbose=True))
    return _PH[kind]


def vertex_tumor(ph, depth, radius):
    """Tumor on the vertical axis through the brain centroid, ``depth`` cm under the skin."""
    c = np.asarray(pk.organ_centroid(ph, "brain"), float)
    skin = np.asarray(pk.aim_beam(ph, c, tilt=90, gap=0.0, radius=0.3), float)
    return pk.tumor_sphere(center=tuple(skin - np.array([0.0, 0.0, depth])), gtv_radius=radius,
                          ctv_margin=0.0, ptv_margin=0.0)


def v3_tumor(ph):
    # "lower left posterior part of the head", GTV about 5 x 4.2 x 4 cm, 1.5-2 cm under the
    # skin: approximated by a 2.2 cm sphere (same volume order) 4.3 cm left, 4.5 cm posterior
    # and 1.5 cm below the brain centroid (ICRP axes: +x left, +y posterior, +z up)
    c = np.asarray(pk.organ_centroid(ph, "brain"), float) + np.array([4.3, 4.5, -1.5])
    return pk.tumor_sphere(center=tuple(c), gtv_radius=2.2, ctv_margin=0.0, ptv_margin=0.0)


# ----------------------------------------------------------------------------- cases
def cases(histories, mrcp):
    out = []
    for depth in (4, 5, 6, 7, 8):                    # depth 4 first: the energy table
        for e in ("10keV", "1keV", "100eV", "10eV"):
            out.append(dict(id=f"V1_{e}_d{depth}", study="V1", phantom="ornl", energy=e,
                            depth=depth, histories=histories))
    out.append(dict(id="V2_kansai_ornl", study="V2", phantom="ornl", bsa="kansai"))
    for bsa in ("ardana-sardjono", "kansai"):
        for angle, lab in ((90, "LLAT"), (180, "PA")):
            out.append(dict(id=f"V3_{bsa}_{lab}", study="V3", phantom="ornl", bsa=bsa,
                            angle=angle))
    if mrcp:
        out.append(dict(id="V2_kansai_mrcp", study="V2", phantom="mrcp", bsa="kansai"))
    return out


def run_case(c, verbose=True):
    ph = phantom(c["phantom"])
    folder = RUNS / c["id"]
    # one run serves every concentration; boron_method.py compares it with the real ones
    # (include_other: the published results of this campaign count the "other" neutron dose)
    common = dict(folder=folder, verbose=verbose, boron_method="scaled", include_other=True)
    if c["study"] == "V1":
        tumor = vertex_tumor(ph, c["depth"], 1.5)
        beam = pk.neutron_beam(energy=MeV[c["energy"]], radius=10.5)
        return pk.simulate_bnct(beam, ph, tumor=tumor, tilt=90, gap=2.0,
                                histories=c["histories"], batches=20, **common), tumor
    dump = pk.load_bsa_dump(c["bsa"])
    if c["study"] == "V2":
        tumor = vertex_tumor(ph, 4.0, 0.5)
        if c["phantom"] == "mrcp":
            return pk.simulate_bnct_mrcp(dump, "AM", phantom=ph, tumor=tumor, tilt=90,
                                         **common), tumor
        return pk.simulate_bnct(dump, ph, tumor=tumor, tilt=90, **common), tumor
    tumor = v3_tumor(ph)
    # the reference study put the source 1 cm from the skin without a BSA body: compare the
    # beam geometry, not the clinical feasibility
    return pk.simulate_bnct(dump, ph, tumor=tumor, angle=c["angle"], gap=1.0,
                            allow_collision=True, **common), tumor


# ----------------------------------------------------------------------------- results
def _mesh_mean(res, proto, key):
    try:
        t = res.organ_dvh_table(proto)
    except Exception:
        return float("nan")
    rows = t[t["organ"].str.contains(key, case=False)]
    col = [k for k in t.columns if k.startswith("mean_")][0]
    return float(rows[col].iloc[0]) if len(rows) else float("nan")


def rows_for(c, res):
    if c["study"] == "V1":
        p = protocol_v1()
        r = {"case": c["id"], "energy": c["energy"], "depth_cm": c["depth"]}
        for org in ("brain", "skull-cranium"):
            ps = res.per_source(org, p)
            for comp in pk.BNCT_COMPONENTS:
                r[f"{org}_{comp}_Gy_per_n"] = ps[comp][0]
            r[f"{org}_weighted_GyEq_per_n"] = sum(ps["weighted"].values())
        r["brain_B10_ppm"] = p.blood_ppm
        rate = res.rate
        r["scalp_mesh_weighted_GyEq_per_n"] = _mesh_mean(res, p, "skin") / rate
        tt = res.target_table(p).set_index("volume")
        r["tumor_weighted_GyEq_per_n"] = float(tt.loc["GTV", "mean_GyEq_per_min"]) / rate
        r["TG_tumor_over_brain"] = r["tumor_weighted_GyEq_per_n"] / r["brain_weighted_GyEq_per_n"]
        return [r]
    if c["study"] == "V2":
        p = protocol_v2()
        tt = res.target_table(p, minutes=60).set_index("volume")
        r = {"case": c["id"], "current_mA": res.current_mA,
             "tumor_mean_GyEq_1h": float(tt.loc["GTV", "mean_GyEq"]),
             "brain_mean_GyEq_1h": res.weighted_rate("brain", p) * 60,
             "skin_max_GyEq_1h": res.organ_peak("skin", p, minutes=60),
             "ref_tumor_GyEq_1h": "66.2-67.9", "ref_brain_GyEq_1h": "4.2-4.5",
             "ref_skin_max_GyEq_1h": "18.2-18.3"}
        for comp in pk.BNCT_COMPONENTS:
            r[f"tumor_{comp}_Gy_1h"] = float(tt.loc["GTV", f"{comp}_Gy"])
        r["ratio_tumor_brain"] = r["tumor_mean_GyEq_1h"] / r["brain_mean_GyEq_1h"]
        return [r]
    rows = []
    for ppm in (40, 80, 100, 150):
        p = protocol_v3(ppm)
        tt = res.target_table(p).set_index("volume")
        gtv = float(tt.loc["GTV", "mean_GyEq_per_min"])
        r = {"case": c["id"], "tumor_ppm": ppm, "angle_deg": c["angle"],
             "gtv_mean_GyEq_per_min": gtv, "minutes_for_20GyEq_mean": 20.0 / gtv}
        for org in ("brain", "spine"):
            r[f"{org}_GyEq_per_min"] = res.weighted_rate(org, p)
        r["skin_mesh_GyEq_per_min"] = _mesh_mean(res, p, "skin")
        rows.append(r)
    return rows


def write_results(done):
    RESULTS.mkdir(exist_ok=True)
    by = {}
    for c, res in done:
        by.setdefault(c["study"], []).extend(rows_for(c, res))
    for study, rows in by.items():
        keys = list(dict.fromkeys(k for r in rows for k in r))
        with open(RESULTS / f"{study}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, keys)
            w.writeheader()
            w.writerows(rows)


def log(case_id, status, seconds, note=""):
    RESULTS.mkdir(exist_ok=True)
    new = not LOG.exists()
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["time", "case", "status", "seconds", "note"])
        w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), case_id, status, f"{seconds:.0f}", note])


def is_done(c):
    return (RUNS / c["id"] / "phitskit_run.json").exists()


# ----------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", default="", help="comma-separated studies or case ids (V1,V2,V3_kansai_PA)")
    ap.add_argument("--mrcp", action="store_true", help="include the MRCP run of V2 (long)")
    ap.add_argument("--histories", type=int, default=10_000_000, help="source neutrons per V1 run")
    ap.add_argument("--list", action="store_true", help="list the cases and their state")
    ap.add_argument("--pause", action="store_true", help="stop a running campaign after its current run")
    ap.add_argument("--report", action="store_true", help="only rebuild results/ from finished runs")
    a = ap.parse_args(argv)

    if a.pause:
        PAUSE.write_text("pause requested " + time.strftime("%Y-%m-%d %H:%M:%S\n"))
        print(f"Pause requested ({PAUSE}). The campaign stops after the run in progress.")
        return 0
    todo = cases(a.histories, a.mrcp)
    if a.only:
        keys = [k.strip() for k in a.only.split(",") if k.strip()]
        todo = [c for c in todo if c["study"] in keys or c["id"] in keys]
    if a.list:
        for c in todo:
            print(f"{'done   ' if is_done(c) else 'pending'}  {c['id']}")
        n = sum(map(is_done, todo))
        print(f"{n} of {len(todo)} done")
        return 0
    PAUSE.unlink(missing_ok=True)
    finished = []
    for i, c in enumerate(todo, 1):
        if a.report and not is_done(c):
            continue
        if PAUSE.exists():
            print(f"\nPaused before {c['id']} ({i - 1} of {len(todo)} handled). It is safe to "
                  "close the laptop. Run the same command again to resume.")
            PAUSE.unlink(missing_ok=True)
            break
        was_done = is_done(c)
        print(f"\n[{i}/{len(todo)}] {c['id']} {'(finished before, loading)' if was_done else ''}",
              flush=True)
        t0 = time.time()
        try:
            res, _ = run_case(c, verbose=not was_done)
        except KeyboardInterrupt:
            log(c["id"], "interrupted", time.time() - t0)
            print(f"\nStopped during {c['id']}; that run will be redone on resume. It is safe "
                  "to close the laptop.")
            write_results(finished)
            return 130
        except Exception as e:                      # keep going with the other cases
            log(c["id"], "failed", time.time() - t0, f"{type(e).__name__}: {e}"[:300])
            traceback.print_exc()
            continue
        finished.append((c, res))
        if not was_done:
            log(c["id"], "done", time.time() - t0)
        write_results(finished)                     # results are current after every run
    else:
        print(f"\nAll {len(todo)} cases handled. Results in {RESULTS}. It is safe to close the laptop.")
    write_results(finished)
    return 0


if __name__ == "__main__":
    sys.exit(main())
