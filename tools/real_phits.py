"""Short runs with the real PHITS, recorded for tools/check.py:  python tools/real_phits.py

Run it on the maintainer's laptop, when no other PHITS job is running. It simulates both BSAs and a
proton beam in water with this checkout, checks that PHITS ended normally and lost no particle, and
compares with the newest earlier record. The record is validation/real_phits/<version>.json.
"""
import datetime
import json
import math
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]
import check  # noqa: E402

import phitskit as pk  # noqa: E402

HISTORIES, SEED, SIGMA = 200_000, 11, 4.0


def finished(folder):
    """(PHITS version, problems) from phits.out."""
    t = (Path(folder) / "phits.out").read_text(errors="replace") if (Path(folder) / "phits.out").exists() else ""
    lost, v = re.findall(r"Number of lost particles\s*=\s*(\d+)", t), re.findall(r"Version\s*=\s*([\d.]+)", t)
    bad = [] if lost else ["PHITS did not reach its normal end"]
    if lost and int(lost[-1]):
        bad.append(f"{lost[-1]} lost particles")
    return (v[-1] if v else None), bad


def compare(new, old):
    """Quantities that moved by more than SIGMA combined standard errors."""
    out = []
    for k, (v, e) in new.items():
        if k in old:
            w, f = old[k]
            s = math.hypot(v * e, w * f)
            if abs(v - w) > SIGMA * s:
                out.append(f"{k}: {w:.4g} -> {v:.4g} ({abs(v - w) / s if s else math.inf:.1f} standard errors)")
    return out


def main():
    problems, values, phits = [], {}, None
    with tempfile.TemporaryDirectory() as t:
        for name in ("kansai", "R-0223"):
            r = pk.simulate_bsa(pk.load_bsa(name), histories=HISTORIES, folder=Path(t) / name, seed=SEED, rerun=True)
            phits, bad = finished(r.folder)
            problems += [f"{name}: {b}" for b in bad]
            for k, (v, e) in r.quantities.items():
                values[f"{name}.{k}"] = (float(v), float(e))
                if not (v > 0 and math.isfinite(v) and math.isfinite(e)):
                    problems.append(f"{name}: {k} counted nothing")
        w = pk.simulate_water(pk.proton_beam(150.0), histories=20_000, folder=Path(t) / "water", rerun=True)
        problems += [f"water: {b}" for b in finished(w.folder)[1]]
    old = [json.loads(f.read_text(encoding="utf-8")) for f in check.EVIDENCE.glob("*.json") if f.stem != pk.__version__]
    old = max((o for o in old if o.get("passed")), key=lambda o: o["date"], default=None)
    moved = compare(values, {k: tuple(v) for k, v in old["values"].items()}) if old else []
    rec = {"version": pk.__version__, "date": datetime.date.today().isoformat(), "phits_version": phits,
           "histories": HISTORIES, "seed": SEED, "inputs_sha256": check.digest(check.inputs(ROOT)),
           "values": values, "problems": problems, "changed_since": {old["version"]: moved} if old else {},
           "passed": not problems}
    check.EVIDENCE.mkdir(parents=True, exist_ok=True)
    f = check.EVIDENCE / f"{pk.__version__}.json"
    f.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print("\n".join(["PROBLEM - " + p for p in problems] + ["CHANGED - " + m for m in moved]))
    print(f"{'passed' if rec['passed'] else 'FAILED'}: {f}")
    return 0 if rec["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
