"""One command that decides whether a change is finished:  python tools/check.py [--base v0.18.0] [--no-tests]

  FAIL     exit 1   repair it and run this again
  BLOCKED  exit 2   the change alters PHITS input files, so it needs a real PHITS run on the maintainer's laptop:
                    python tools/real_phits.py   (writes validation/real_phits/<version>.json; commit that file)
  PASS     exit 0   ready to merge

The fake PHITS of the test suite checks file formats, not physics. This script therefore writes a set
of standard inputs with the last release and with the present code and compares them. Equal inputs
need no new PHITS run. The record of a real run counts only for exactly the inputs it was made with.
"""
import argparse
import ast
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "validation" / "real_phits"
# These writers need ICRP data of a PHITS installation. Their code is compared instead of their files.
NOT_WRITTEN = {"src/phitskit/phits_io.py": ("write_mrcp_input", "write_voxel_input"),
               "src/phitskit/bnct_dose.py": ("write_bnct_mrcp_input",)}

# Runs in a fresh process with PYTHONPATH set to the source to be examined.
WRITER = r'''
import sys, warnings
from pathlib import Path
import numpy as np
import phitskit as pk
warnings.simplefilter("ignore"); out = Path(sys.argv[1])
for name in ("kansai", "ardana-sardjono"):
    for vr in ("none", "importance", "wwg-generate", "wwg"):
        pk.write_bsa_input(out / f"bsa_{name}_{vr}.inp", pk.load_bsa(name), variance_reduction=vr, seed=11)
pk.write_bsa_input(out / "bsa_dump.inp", pk.load_bsa("kansai"), dump=True, navigate=50.0, threads=4)
for e, let in ((70.0, False), (150.0, True), (230.0, False)):
    pk.write_water_input(out / f"water_{e:.0f}.inp", pk.ProtonBeam(e), let=let, lateral=True)
ph = pk.load_ornl("AMALE", resolution=2.0, cache=False, verbose=False)
c = tuple(float(v) for v in np.asarray(pk.organ_centroid(ph, "brain")))
pk.write_bnct_input(out / "bnct_ornl.inp", "   s-type = 1", ph, tumor=pk.TumorSphere(c, 1.5))
pk.write_ornl_input(out / "ornl.inp", "AMALE")
n, rng, m = 400, np.random.default_rng(1), pk.load_bsa("kansai").model()
f = lambda a: np.asarray(a, np.float32)
dump = pk.beam_dump(
    kf=np.where(np.arange(n) % 4 == 0, 22, 2112).astype(np.int32), x=f(rng.uniform(-4, 4, n)), y=f(rng.uniform(-4, 4, n)),
    u=f(rng.uniform(-.3, .3, n)), v=f(rng.uniform(-.3, .3, n)), e=f(rng.uniform(1e-3, 5, n)), wt=f(np.full(n, 2e-4)),
    cas=np.sort(rng.integers(1, 101, n)).astype(np.int32), batch=np.repeat([1, 2], n // 2).astype(np.int32),
    maxcas=100, maxbch=2, port_z=m.port_z, port_radius=m.port_radius, bsa="bsa_kansai")._sorted()
pk.write_dump_input(out / "dump_air.inp", dump, bsa=pk.load_bsa("kansai"))
pk.write_dump_input(out / "dump_phantom.inp", dump, phantom=pk.tissue_cylinder())
'''


def git(*a, cwd=ROOT):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, encoding="utf-8")


def inputs(source):
    """{file name: text} of the standard inputs written by the phitskit in ``source``."""
    with tempfile.TemporaryDirectory() as t:
        env = {**os.environ, "PYTHONPATH": str(Path(source) / "src"), "PYTHONIOENCODING": "utf-8"}
        p = subprocess.run([sys.executable, "-c", WRITER, t], env=env, capture_output=True, text=True, cwd=t)
        if p.returncode:
            raise RuntimeError(p.stderr[-1500:])
        out = {}
        for f in sorted(Path(t).rglob("*")):
            if f.is_file():
                text = f.read_text(encoding="utf-8", errors="replace").replace(str(Path(t)), "<dir>").replace(str(source), "<src>")
                text = re.sub(r"phitskit \d+\.\d+\.\d+", "phitskit", text)
                # comments and the run title have no effect on the calculation
                out[f.relative_to(t).as_posix()] = "\n".join(
                    s for s in (re.split(r"\s*\$", x)[0].rstrip() for x in _without_title(text)) if s)
        return out


def _without_title(text):
    skip = False
    for line in text.splitlines():
        if line.lstrip().startswith("["):
            skip = bool(re.match(r"\s*\[\s*title\s*\]", line, re.I))
        if not skip:
            yield line


def digest(snapshot):
    return hashlib.sha256(json.dumps(snapshot, sort_keys=True).encode()).hexdigest()


def function_code(source):
    """{function name: code} without docstrings and comments."""
    out = {}
    for n in ast.parse(source).body:
        if isinstance(n, ast.FunctionDef):
            if ast.get_docstring(n) is not None:
                n.body = n.body[1:]
            out[n.name] = ast.dump(n)
    return out


def version(text, pattern):
    m = re.search(pattern, text, re.M)
    return m[1] if m else None


def last_release(root=ROOT):
    """The newest release before the present commit (a tag on the commit itself is the release being checked)."""
    here = git("tag", "--points-at", "HEAD", cwd=root).stdout.split()
    tags = [t for t in git("tag", "--list", "v*", cwd=root).stdout.split()
            if re.fullmatch(r"v\d+\.\d+\.\d+", t) and t not in here]
    return max(tags, key=lambda t: [int(x) for x in t[1:].split(".")], default=None)


def check_versions(root, base):
    """Version numbers and changelog agree; a changed package has a new version."""
    bad = []
    read = lambda p: (root / p).read_text(encoding="utf-8")
    v = version(read("pyproject.toml"), r'^version = "([^"]+)"')
    init = version(read("src/phitskit/__init__.py"), r'^__version__ = "([^"]+)"')
    log = version(read("docs/changelog.md"), r"^## (\d+\.\d+\.\d+)")
    if not v == init == log:
        bad.append(f"versions differ: pyproject {v}, __init__ {init}, top of the changelog {log}")
    changed = git("diff", "--name-only", base, "--", "src", cwd=root).stdout.split() if base else []
    if changed and base == f"v{v}":
        bad.append(f"src/ changed since {base}, but the version is still {v}")
    return v, bad


def check_inputs(root, base, v, evidence=None):
    """Returns (blocked, notes)."""
    evidence = evidence or EVIDENCE
    with tempfile.TemporaryDirectory() as t:
        old = Path(t) / "base"
        p = git("worktree", "add", "--detach", str(old), base, cwd=root)
        if p.returncode:
            raise RuntimeError(p.stderr)
        try:
            a, b = inputs(old), inputs(root)
        finally:
            git("worktree", "remove", "--force", str(old), cwd=root)
    different = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    for f, names in NOT_WRITTEN.items():
        old_code, new_code = function_code(git("show", f"{base}:{f}", cwd=root).stdout), function_code((root / f).read_text(encoding="utf-8"))
        different += [f"{n} (code)" for n in names if old_code.get(n) != new_code.get(n)]
    if not different:
        return [], [f"{len(b)} standard PHITS inputs are identical to {base}: no real run needed"]
    f = evidence / f"{v}.json"
    r = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if r.get("inputs_sha256") == digest(b) and r.get("passed") is True:
        return [], [f"PHITS inputs changed; real run with PHITS {r.get('phits_version')} on {r.get('date')} covers them"]
    why = "there is no record of a real PHITS run" if not r else "the recorded real run failed or was made with other inputs"
    return [f"PHITS inputs changed since {base} and {why}: {', '.join(different)}"], []


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--base", default=None, help="release to compare with (default: the newest tag)")
    a.add_argument("--no-tests", action="store_true", help="only when pytest has just run on the same files")
    a = a.parse_args()
    base = a.base or last_release()
    fail, blocked, notes = [], [], []
    v, fail = check_versions(ROOT, base)
    if base is None:
        blocked.append("no release tag here: git fetch --tags")
    else:
        try:
            blocked, notes = check_inputs(ROOT, base, v)
        except RuntimeError as e:
            fail.append(f"the standard inputs could not be written: {e}")
    if not a.no_tests:
        p = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, capture_output=True, text=True)
        last = (p.stdout.strip().splitlines() or ["no output"])[-1]
        (notes if p.returncode == 0 else fail).append(f"pytest: {last}")
        if p.returncode:
            print(p.stdout[-4000:])
    for tag, lines in (("FAIL", fail), ("BLOCKED", blocked), ("NOTE", notes)):
        for x in lines:
            print(tag, "-", x)
    verdict = "FAIL" if fail else "BLOCKED" if blocked else "PASS"
    print("VERDICT:", verdict)
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2}[verdict]


if __name__ == "__main__":
    sys.exit(main())
