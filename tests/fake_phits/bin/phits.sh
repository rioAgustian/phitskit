#!/usr/bin/env python3
"""A stand-in for PHITS used by the phitskit test suite.

It reads a water-phantom input written by phitskit and writes tally files in the same
layout as real PHITS 3.3x outputs (input echo, #newpage:, page lines, x:/y: titles, h:
tables with r.err, hc: maps with a separate _err file, '# sum over', restart block).
The numbers come from the Bortfeld model plus noise; only the file format matters here.
A title containing FAIL imitates a PHITS input error (phits.out only, no tallies).
"""
import re
import sys
from pathlib import Path

import numpy as np

inp = Path(sys.argv[1])
text = inp.read_text()
here = inp.parent
rng = np.random.default_rng(1)

# console progress like PHITS: one 'bat[ n] ncas = ...' line per batch (maxcas x maxbch)
_mc = re.search(r"(?im)^\s*maxcas\s*=\s*(\d+)", text)
_mb = re.search(r"(?im)^\s*maxbch\s*=\s*(\d+)", text)
if _mc and _mb:
    for _b in range(1, int(_mb.group(1)) + 1):
        print(f"bat[{_b:6d}] ncas = {_b * int(_mc.group(1)):12d}. : "
              "date = 2026-12-17 : time = 14h 29m 45s", flush=True)

if "HANG" in text.split("[ Parameters ]")[0]:
    # imitate a long run with worker processes (like MPI ranks): never finishes by itself
    import os
    import subprocess
    import time
    kids = [subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"])
            for _ in range(2)]
    (here / "hang_pids.txt").write_text(" ".join(str(p) for p in [os.getpid()] +
                                                 [k.pid for k in kids]))
    time.sleep(600)

if "[ Source ]" not in text:                  # a bare input: console progress only
    (here / "phits.out").write_text("   end of execution\n")
    sys.exit(0)

if "FAIL" in text.split("[ Parameters ]")[0]:
    (here / "phits.out").write_text(" Error: unknown parameter in [ Source ] at line 17\n"
                                    "  >>> s-type = 99\n Program terminated.\n")
    sys.exit(0)

if "(phitskit BSA)" in text.split("[ Parameters ]")[0]:
    # BSA input: write the port spectra (neutron and photon on one page, samepage = part)
    stem = re.search(r"file\s*=\s*(\S+)_port\.out", text).group(1)
    port = text.split("_port.out")[0].split("[ T-Track ]")[1]
    ne = int(re.search(r"\bne\s*=\s*(\d+)", port).group(1))
    edges = np.logspace(-10, np.log10(40.0), ne + 1)
    ec = np.sqrt(edges[1:] * edges[:-1])
    leth = np.log(edges[1:] / edges[:-1])
    # epithermal-peaked shape (~27 keV), per lethargy, scaled to ~2e-7 /cm2 per proton
    neu = 4e-8 * leth * (np.exp(-0.5 * (np.log(ec / 0.027) / 1.6) ** 2) + 0.02 * (ec < 5e-7))
    pho = 1e-8 * leth * (ec > 0.01) * np.exp(-ec / 5.0)
    err = 0.02 + 0.01 * rng.random(ne)
    rows = "\n".join(f"  {a:11.4E}  {b:11.4E}  {v:11.4E}  {e:6.4f}  {w:11.4E}  {e:6.4f}"
                     for a, b, v, w, e in zip(edges[:-1], edges[1:], neu, pho, err))
    body = ("[ T-Track ]\n     file = x\n\n#newpage:\n#   no. =  1   ir  =  1   iz  =  1\n\n"
            "x: Energy [MeV]\ny: Flux [1/cm^2/source]\n"
            "h: n            x            y(neutron  ),hh0l   y(photon   ),hh1l   n\n"
            "#  e-lower      e-upper      neutron      r.err        photon      r.err\n"
            f"{rows}\n\n")
    (here / f"{stem}_port.out").write_text(body)

    def table1d(name, part, rows):
        """One-page 1D table (e-lower, e-upper, value, r.err) like a PHITS reg tally."""
        lines = "\n".join(f"  {a:11.4E}  {b:11.4E}  {v:11.4E}  {e:6.4f}" for a, b, v, e in rows)
        return (f"[ {name} ]\n     file = x\n\n#newpage:\n#   no. =  1   reg =  997\n\n"
                f"x: Energy [MeV]\ny: value\nh: n            x            y({part:<9s}),hh0l n\n"
                f"#  e-lower      e-upper      {part:<9s}  r.err\n{lines}\n\n")

    groups = [(0.0, 5e-7, 2.0e-9, 0.03), (5e-7, 1e-2, 2.0e-7, 0.01), (1e-2, 40.0, 6.0e-8, 0.02)]
    if f"{stem}_groups.out" in text:
        (here / f"{stem}_groups.out").write_text(table1d("T-Track", "neutron", groups))
    if f"{stem}_current.out" in text:
        cur = [(a, b, 0.8 * v, e) for a, b, v, e in groups]
        (here / f"{stem}_current.out").write_text(table1d("T-Cross", "neutron", cur))
    if f"{stem}_dose_fast.out" in text:
        (here / f"{stem}_dose_fast.out").write_text(
            table1d("T-Track", "neutron", [(1e-2, 40.0, 1.0e-19, 0.02)]))
    if f"{stem}_dose_gamma.out" in text:
        (here / f"{stem}_dose_gamma.out").write_text(
            table1d("T-Track", "photon", [(0.0, 40.0, 3.0e-20, 0.03)]))
    if "[ T-WWG ]" in text:
        (here / "wwg.out").write_text("[ Weight Window ]\n  mesh = xyz\n  part = all\n"
                                      "  eng = 1\n  1.0E+05\n  1.0 0.5 0.25\n")
    (here / "phits.out").write_text("           [ Summary for the end of job ]\n   end of execution\n")
    sys.exit(0)

if "(phitskit BNCT dose)" in text.split("[ Parameters ]")[0]:
    # BNCT doses in a phantom: [T-Deposit] mesh = reg (one row per organ cell), mesh = xyz maps
    # (one hc: page, + _err file) and the tumor mesh (axis = xy, one page per z bin).
    # Values: a fixed scale per component, varying with organ or position.
    scale = {"boron": 3.0e-17, "nitrogen": 2.0e-17, "hydrogen": 5.0e-17, "other": 4.0e-18,
             "photon": 6.0e-17}

    def hc_page(t, k, hx, vy, cx, cy, arr, extra=""):
        data = " ".join(f"{v:10.3E}" for v in arr.ravel())
        data = "\n".join(data[i:i + 110] for i in range(0, len(data), 110))
        return (f"#newpage:\n#   no. = {k:2d}   part. = all\n{extra}\nx: {hx} [cm]\ny: {vy} [cm]\n"
                f"hc:  y = {cy[-1]:12.6f} to {cy[0]:12.6f} by {cy[0] - cy[1] if len(cy) > 1 else 1:12.6f} ; "
                f"x = {cx[0]:12.6f} to {cx[-1]:12.6f} by {cx[1] - cx[0] if len(cx) > 1 else 1:12.6f} ;\n"
                f"{data}\n\n")

    for t in re.split(r"\n(?=\[ )", text):
        if not t.startswith("[ T-Deposit ]"):
            continue
        out = re.search(r"file\s*=\s*(\S+)", t).group(1)
        comp = re.match(r"run_(\w+?)_(reg|map|tumor|tumour|organs)\.out", out).group(1)
        if "mesh = reg" in t:
            spec = t.split("reg =", 1)[1].split("axis")[0]
            if spec.strip().startswith("all"):
                organs = [int(m.group(1)) for m in re.finditer(
                    r"^\s*(\d+)\s+\d+\s+-[\d.]+\s.*\s(?:u=\d+\s+)?vol=", text, re.M | re.I)]
            else:
                organs = [int(v) for v in spec.split()]
            rows = "\n".join(f"  {i + 1:4d}  {o:6d}  {26.67:11.4E}  {scale[comp] * (1 + 0.5 * i):11.4E}"
                             f"  {0.01 + 0.01 * i:6.4f}" for i, o in enumerate(organs))
            (here / out).write_text(f"{t.strip()}\n\n#newpage:\n#   no. =  1   part. = {comp}\n\n"
                                    "h: n                 x       y(all     ),hh0l n\n"
                                    f"#  num    reg     volume     all        r.err\n{rows}\n\n")
            continue
        g = {a: (float(re.search(rf"{a}min\s*=\s*(\S+)", t).group(1)),
                 float(re.search(rf"{a}max\s*=\s*(\S+)", t).group(1)),
                 int(re.search(rf"\bn{a}\s*=\s*(\d+)", t).group(1))) for a in "xyz"}
        cen = {}
        for a in "xyz":
            e = np.linspace(*g[a][:2], g[a][2] + 1)
            cen[a] = 0.5 * (e[1:] + e[:-1])
        axis = re.search(r"axis\s*=\s*(\w+)", t).group(1)
        hx, vy = axis[0], axis[1]                                  # PHITS: x = 1st, y = 2nd
        nrm = ({"x", "y", "z"} - {hx, vy}).pop()
        cx, cy = cen[hx], cen[vy]
        pages, epages = [], []
        for k, w in enumerate(cen[nrm], 1):
            P = {hx: cx[None, :], vy: cy[::-1, None], nrm: w}
            val = scale[comp] * np.exp(-((P["x"] / 15) ** 2 + (P["y"] / 30) ** 2)) * (1 + 0.01 * P["z"])
            val = val * np.ones((len(cy), len(cx)))
            e0 = cen[nrm][0] - (cen[nrm][1] - cen[nrm][0] if len(cen[nrm]) > 1 else 1) / 2
            dz = cen[nrm][1] - cen[nrm][0] if len(cen[nrm]) > 1 else 1
            extra = (f"#   {nrm} = (  {e0 + (k - 1) * dz:.4E}  -  {e0 + k * dz:.4E}  )\n"
                     if len(cen[nrm]) > 1 else "")
            pages.append(hc_page(t, k, hx, vy, cx, cy, val, extra))
            epages.append(hc_page(t, k, hx, vy, cx, cy, np.full_like(val, 0.05), extra))
        (here / out).write_text(t.strip() + "\n\n" + "".join(pages))
        (here / out.replace(".out", "_err.out")).write_text(t.strip() + "\n\n" + "".join(epages))
    (here / "phits.out").write_text("           [ Summary for the end of job ]\n   end of execution\n")
    sys.exit(0)

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))
from phitskit.bragg import bortfeld_bragg  # noqa: E402

src = text.split("[ Source ]")[1].split("[ Material ]")[0]
blocks = re.split(r"<source>\s*=", src)
beams = []
if len(blocks) == 1:
    blocks = ["1.0\n" + blocks[0]]
else:
    blocks = blocks[1:]
for b in blocks:
    w = float(b.split()[0])
    m = re.search(r"eg0\s*=\s*([\d.Ee+-]+)", b) or re.search(r"\be0\s*=\s*([\d.Ee+-]+)", b)
    beams.append((float(m.group(1)), w))


def f(x):
    """Format like PHITS, with Fortran's E-less three-digit exponents for tiny values."""
    s = f"{x:11.4E}"
    if abs(x) > 0 and abs(np.log10(abs(x))) >= 99.5:
        mant, exp = f"{x:.4E}".split("E")
        s = f"{mant}{exp[0]}{exp[1:].zfill(3)}"
    return s


def tallies(name):
    return [t for t in re.split(r"\n(?=\[ )", text) if t.startswith(name)]


def get(t, key):
    return float(re.search(rf"^\s*{key}\s*=\s*([\d.Ee+-]+)", t, re.M).group(1))


def fname(t):
    return re.search(r"file\s*=\s*(\S+)", t).group(1)


def depth_dose(z):
    d = sum(w * bortfeld_bragg(z, E, 0.01) for E, w in beams)
    return d * 5.0          # absolute scale shared by every run, like MeV/source


restart = ("\n# Information for Restart Calculation\n# This calculation was newly started\n"
           "# istdev =  2 # 1:Batch variance, 2:History variance\n")

for k, t in enumerate(tallies("[ T-Deposit ]")):
    zmin, zmax, nz = get(t, "zmin"), get(t, "zmax"), int(get(t, "nz"))
    rmax, nr = get(t, "rmax"), int(get(t, "nr"))
    edges = np.linspace(zmin, zmax, nz + 1)
    zc = 0.5 * (edges[1:] + edges[:-1])
    echo = "\n".join(t.strip().splitlines()) + "\n"
    if re.search(r"axis\s*=\s*z\b", t):
        d = depth_dose(zc)
        d = d * (1 + 0.004 * rng.standard_normal(nz))
        rmax_range = max(E for E, _ in beams) ** 1.77 * 0.0022
        d[zc > rmax_range + 2.5] = 1.2345e-101                # tiny tail values
        err = np.where(d > 1e-50, 0.003 + 0.002 * rng.random(nz), 0.0)
        rows = "\n".join(f"  {f(a)}  {f(b)}  {f(v)}  {e:6.4f}" for a, b, v, e in
                         zip(edges[:-1], edges[1:], d, err))
        body = (f"{echo}\n#newpage:\n#   no. =  1   ir  =  1\n"
                f"#   r = (   {0.0:.4E}  -   {rmax:.4E}  )\n\nx: z [cm]\ny: Dose [MeV/source]\n"
                "p: xlin ylin afac(0.8) form(0.9)\n"
                "h: n            x            y(all     ),hh0l n\n"
                "#  z-lower      z-upper        all       r.err\n"
                f"{rows}\n\n#   sum over                 {f(d.sum())}  0.0021\n\n"
                "'no. =  1,  ir =  1'\nmsuc: {\\huge depth dose}\ne:\n" + restart)
        (here / fname(t)).write_text(body)
    else:                                                     # axis = rz map
        redges = np.linspace(0, rmax, nr + 1)
        rc = 0.5 * (redges[1:] + redges[:-1])
        dd = depth_dose(zc)
        sig = 0.3 + 0.02 * zc
        M = dd[None, :] * np.exp(-0.5 * (rc[:, None] / sig[None, :]) ** 2) / sig[None, :] ** 2
        # PHITS-like plot: x = z (left to right), y = r (top to bottom = descending)
        vals = M[::-1, :]
        err = np.full_like(vals, 0.02)
        for out, arr in ((fname(t), vals), (fname(t).replace(".out", "_err.out"), err)):
            data = " ".join(f"{v:10.3E}" for v in arr.ravel())
            data = "\n".join(data[i:i + 110] for i in range(0, len(data), 110))
            body = (f"{echo}\n#newpage:\n#   no. =  1   part. = all\n\nx: z [cm]\ny: r [cm]\n"
                    f"#  nr = {nr}   nz = {nz}\n# ( ( data(z,r), z = 1, nz ), r = nr, 1, -1 )\n\n"
                    f"hc:  y = {rc[-1]:12.6f} to {rc[0]:12.6f} by {rc[1] - rc[0]:12.6f} ; "
                    f"x = {zc[0]:12.6f} to {zc[-1]:12.6f} by {zc[1] - zc[0]:12.6f} ;\n{data}\n\n"
                    "hc: y= 0.005 to 0.995 by 0.01 ; x= 0.5 to 0.5 by 1 ;\n"
                    + " ".join(str(i) for i in range(1, 101)) + "\n" + restart)
            (here / out).write_text(body)

for t in tallies("[ T-LET ]"):
    zmin, zmax, nz = get(t, "zmin"), get(t, "zmax"), int(get(t, "nz"))
    rmax = get(t, "rmax")
    lmin, lmax, nl = get(t, "lmin"), get(t, "lmax"), int(get(t, "nl"))
    le = np.logspace(np.log10(lmin), np.log10(lmax), nl + 1)
    lc = np.sqrt(le[1:] * le[:-1])
    edges = np.linspace(zmin, zmax, nz + 1)
    zc = 0.5 * (edges[1:] + edges[:-1])
    R = max(E for E, _ in beams) ** 1.77 * 0.0022
    pages = [f"{t.strip()}\n"]
    for i, z in enumerate(zc):
        L0 = 0.8 + 6.0 / max(R - z, 0.15) ** 0.6 if z < R + 0.2 else 0.5
        spec = np.exp(-0.5 * (np.log(lc / L0) / 0.25) ** 2) * (z < R + 0.2)
        rows = "\n".join(f"  {f(a)}  {f(b)}  {f(v)}  {0.01 if v > 0 else 0:6.4f}"
                         for a, b, v in zip(le[:-1], le[1:], spec))
        pages.append(f"#newpage:\n#   no. = {i + 1:2d}   ir  =  1   iz  = {i + 1:2d}\n"
                     f"#   r = (   {0.0:.4E}  -   {rmax:.4E}  )\n"
                     f"#   z = (   {edges[i]:.4E}  -   {edges[i + 1]:.4E}  )\n\n"
                     "x: LET [keV/um]\ny: Dose [MeV/(keV/um)/source]\n"
                     "h: n            x            y(all     ),hh0l n\n"
                     f"#  let-lwr      let-upr        all       r.err\n{rows}\n\n")
    (here / fname(t)).write_text("".join(pages) + restart)

(here / "phits.out").write_text("           [ Summary for the end of job ]\n   end of execution\n")
