"""Scaled against explicit 10B: how much dose does the "1 ppm, scaled afterwards" method overstate?

For the V2 and V3 set-ups of ``campaign.py`` the same beam is run with 1 ppm of 10B everywhere
(``boron_method="scaled"``) and with the real concentrations in the tissues and the GTV
(``boron_method="explicit"``). A control run (explicit, 1 ppm everywhere, GTV as its own region)
must agree with the scaled run: it checks the geometry and the normalization.

    python boron_method.py            ORNL adult male (a few minutes per run)
    python boron_method.py --mrcp     also V2 in MRCP AM (about an hour per run)
    python boron_method.py --report   only rebuild results/boron_method.csv

Finished runs (folders in ``runs_boron/``) are loaded, so it can be stopped and resumed.
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
import traceback

import phitskit as pk
from campaign import HERE, RESULTS, phantom, protocol_v2, protocol_v3, v3_tumor, vertex_tumor

RUNS = HERE / "runs_boron"
OUT = RESULTS / "boron_method.csv"


def control():
    return pk.bnct_protocol(name="control, 1 ppm", blood_ppm=1.0, tissue_to_blood={},
                           tumor_to_blood=1.0)


def cases(mrcp=False):
    """``(set-up, phantom, label, loaded protocol or None, protocols to report)``"""
    v3 = [protocol_v3(p) for p in (40, 80, 100, 150)]
    out = [("V2", "ornl", "scaled", None, [protocol_v2()]),
           ("V2", "ornl", "explicit", protocol_v2(), [protocol_v2()]),
           ("V3_PA", "ornl", "scaled", None, v3 + [control()]),
           ("V3_PA", "ornl", "control", control(), v3 + [control()])]
    out += [("V3_PA", "ornl", f"explicit_{p.blood_ppm * 10:g}ppm", p, [p])
            for p in (v3[3], v3[0], v3[2], v3[1])]
    out += [("V3_LLAT", "ornl", "scaled", None, [v3[3]]),
            ("V3_LLAT", "ornl", "explicit_150ppm", v3[3], [v3[3]])]
    if mrcp:
        out += [("V2", "mrcp", "scaled", None, [protocol_v2(), control()]),
                ("V2", "mrcp", "control", control(), [protocol_v2(), control()]),
                ("V2", "mrcp", "explicit", protocol_v2(), [protocol_v2()])]
    return out


def folder(c):
    return RUNS / f"{c[0]}_{c[1]}_{c[2]}"


def run(c, verbose=True):
    setup, kind, _, proto, _ = c
    ph = phantom(kind)
    kw = dict(folder=folder(c), verbose=verbose, protocol=proto, include_other=True,
              boron_method="scaled" if proto is None else "explicit")
    dump = pk.load_bsa_dump("kansai")
    if setup == "V2":
        return pk.simulate_bnct(dump, ph, tumor=vertex_tumor(ph, 4.0, 0.5), tilt=90, **kw)
    return pk.simulate_bnct(dump, ph, tumor=v3_tumor(ph), gap=1.0, allow_collision=True,
                            angle={"V3_PA": 180, "V3_LLAT": 90}[setup], **kw)


def rows(c, res):
    out = []
    for p in c[4]:
        t = res.target_table(p).set_index("volume").loc["GTV"]
        r = {"setup": c[0], "phantom": c[1], "method": c[2], "blood_ppm": p.blood_ppm,
             "tumor_ppm": p.blood_ppm * p.tumor_to_blood, "gtv_mean_GyEq_per_min":
             t["mean_GyEq_per_min"], "gtv_rel_err_%": t["mean_rel_err_%"],
             "gtv_D90_GyEq_per_min": t["D90_GyEq_per_min"]}
        r |= {f"gtv_{k}_Gy_per_min": t[f"{k}_Gy_per_min"] for k in pk.BNCT_COMPONENTS}
        b = res.components("brain", p)
        r["brain_mean_GyEq_per_min"] = sum(b["weighted"].values())
        r |= {f"brain_{k}_Gy_per_min": b[k][0] for k in pk.BNCT_COMPONENTS}
        r["brain_max_GyEq_per_min"] = res.organ_peak("brain", p)
        r["skin_max_GyEq_per_min"] = res.organ_peak("skin", p)
        # the GTV region tally must agree with the GTV mean of the 0.25 cm mesh
        v = res.tumor_region.get("boron")
        r["gtv_region_boron_Gy_per_min"] = v[0] * res.rate * r["tumor_ppm"] if v else ""
        r["seconds"] = res.meta.get("seconds")
        out.append(r)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mrcp", action="store_true")
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args(argv)
    table, failed = [], 0
    for c in cases(a.mrcp):
        done = (folder(c) / "phitskit_run.json").exists()
        if a.report and not done:
            continue
        print(f"\n[{time.strftime('%H:%M:%S')}] {folder(c).name}", flush=True)
        try:
            table += rows(c, run(c, verbose=not done))
        except Exception:                                  # keep going with the other cases
            traceback.print_exc()
            failed += 1
            continue
        RESULTS.mkdir(exist_ok=True)
        with open(OUT, "w", newline="") as f:
            w = csv.DictWriter(f, list(table[0]))
            w.writeheader()
            w.writerows(table)
    print(f"\nFinished, {failed} failed. Results in {OUT}", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
