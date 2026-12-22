"""Coupling to PHITS: write MRCP input files, run PHITS, read region tallies.

Input-writing rules follow the PHITS workbench AI notice: the source is kept off
geometry boundaries, ``#`` is not used as a comment in [cell]/[surface], and
[t-3dshow] is added only on request.
"""
from __future__ import annotations

import contextlib
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np

from .paths import find_phits_path, mrcp_files

__all__ = ["write_mrcp_input", "write_voxel_input", "write_ornl_input", "run_phits",
           "read_tdeposit_reg",
           "values_from_tally"]


def _params(L, parameters, mode):
    """Append the extra parameters and the dose-mode ``negs`` (unless overridden)."""
    parameters = dict(parameters or {})
    if mode == "dose" and "negs" not in parameters:
        L.append(" negs     =          1")
    for k, v in parameters.items():
        L.append(f" {k:<8s} = {v:>10}")


def _source(L, source, default):
    if isinstance(source, str):
        L.append(source.rstrip())
    else:
        src = dict(default)
        src.update(source or {})
        for k, v in src.items():
            L.append(f" {k:>8s} = {v}")


def _box(mesh_bounds, margin):
    lo, hi = mesh_bounds
    return lo - margin, hi + margin


def _link_tetra_files(stem, run_dir) -> str:
    """Put ``<stem>.ele`` and ``<stem>.node`` in ``run_dir`` and return the short ``tfile``.

    A hard link costs no disk space (same drive); otherwise the files are copied (about
    460 MB for an MRCP phantom). Files already there are kept.
    """
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    name = Path(stem).name
    for ext in (".ele", ".node"):
        src = Path(str(stem) + ext)
        dst = run_dir / (name + ext)
        if dst.exists() and dst.stat().st_size == src.stat().st_size:
            continue
        if dst.exists():
            dst.unlink()
        try:
            os.link(src, dst)
        except OSError:
            shutil.copyfile(src, dst)
    return name


def write_mrcp_input(path, sex="AM", phantom=None, phits_path=None, phantom_dir=None,
                     mode="gshow", source=None, maxcas=10000, maxbch=10, itetra=0,
                     gshow_axis="xz", nmesh=(150, 1, 400), title=None, material=None,
                     parameters=None, tallies=None, beam_cut=None, loading=None) -> Path:
    """Write a PHITS input that loads the MRCP phantom from your PHITS install.

    Parameters
    ----------
    path : output ``.inp`` file
    mode : ``"gshow"`` (icntl=7 geometry plot, no transport), ``"3dshow"`` (icntl=11),
           or ``"dose"`` (transport + organ-dose [t-deposit] in region mesh)
    source : dict of [source] keywords overriding the default (an isotropic 1 MeV
             photon point source at y = -100 cm, as in the PHITS MRCP samples).
    itetra : 0 read .ele/.node, 2 also write Tetra.bin, 1 read Tetra.bin (fast reload)
    material : str, optional
        Body of the ``[Material]`` section replacing the phantom's materials (e.g. an
        ``infl:`` of a boron-loaded copy), used by the BNCT dosimetry.
    parameters : dict, optional
        Extra ``[Parameters]``; a ``negs`` here replaces the default of dose mode.
    tallies : list of str, optional
        Lines replacing the default ``[T-Deposit]`` of ``mode="dose"``.
    beam_cut : (position, direction, radius), optional
        Cut a cylinder of this radius out of the mesh container, from just in front of the
        beam port upstream. A source inside the container's box but outside every
        tetrahedron makes PHITS lose particles ("error in region check"); with the cut the
        beam starts in empty space and enters the mesh as from outside. The radius must
        leave the body out (see ``write_bnct_input``).
    loading : :class:`phitskit.boron.boron_loading`, optional
        Real 10B concentrations: changes the cell materials and cuts the GTV out of the mesh
        container as a cell of its own.
    """
    f = mrcp_files(sex, phantom_dir=phantom_dir, phits_path=phits_path)
    pdir = f["cell"].parent.as_posix()
    stem = f"{pdir}/MRCP-{sex.upper()}"
    if phantom is not None:
        bmin, bmax = phantom.mesh.bounds
    else:  # box values used in the PHITS samples
        bmin = np.array([-37.8854, -24.56301, -98.00236])
        bmax = -bmin
    lo, hi = bmin - 0.1, bmax + 0.1
    lo2, hi2 = lo - 0.2, hi + 0.2
    icntl = {"gshow": 7, "3dshow": 11, "dose": 0}[mode]

    cell_txt = f["cell"].read_text(errors="replace").splitlines()
    # PHITS 3.370 on Windows hangs for hours after reading the mesh when the tfile path is
    # long (an absolute C:/... path or a long ../../ path), while a short name loads in about a
    # minute. So the mesh files are linked into the run folder and tfile is just their name.
    tfile = _link_tetra_files(stem, Path(path).parent)
    out_cells = []
    for line in cell_txt:
        if "tfile" in line.lower():
            import re
            line = re.sub(r"tfile\s*=\s*\S+", f"tfile={tfile}", line, flags=re.I)
        out_cells.append(line)

    L = []
    L.append(f"[ Title ]\n{title or f'MRCP-{sex.upper()} generated by phitskit ({mode})'}\n")
    L.append("[ Parameters ]")
    L.append(f" icntl    = {icntl:>10d}")
    L.append(f" maxcas   = {maxcas:>10d}")
    L.append(f" maxbch   = {maxbch:>10d}")
    L.append(f" itetvol  = {0:>10d}")
    L.append(f" ntetelem = {2000:>10d}")
    L.append(f" maxbnk   = {1000000:>10d}")
    L.append(f" itetra   = {itetra:>10d}")
    L.append(" file(6)  =  phits.out")
    _params(L, parameters, mode)
    L.append("")
    L.append("[ Source ]")
    # Default = the source of the PHITS MRCP samples: isotropic 1 MeV photon point
    # source 100 cm in front of the phantom (outside every geometry boundary).
    _source(L, source, {"s-type": 1, "proj": "photon", "e0": 1.0, "r0": 0.0, "x0": 0.0,
                        "y0": -100.0, "z0": 0.0, "z1": 0.0, "dir": "all"})
    L.append("")
    L.append("[ Material ]")
    L.append(material.rstrip() if material else f"infl:{{{stem}.material}}")
    L.append("")
    L.append("[ Surface ]")
    L.append(f"  10  rpp {lo[0]:.5f} {hi[0]:.5f} {lo[1]:.5f} {hi[1]:.5f} {lo[2]:.5f} {hi[2]:.5f}")
    L.append(f"  20  rpp {lo2[0]:.5f} {hi2[0]:.5f} {lo2[1]:.5f} {hi2[1]:.5f} {lo2[2]:.5f} {hi2[2]:.5f}")
    L.append("  90  so  1000.0")
    if beam_cut is not None:
        bpos, bdir, brad = beam_cut
        bdir = np.asarray(bdir, float) / np.linalg.norm(bdir)
        base = np.asarray(bpos, float) + 0.01 * bdir          # just in front of the port
        h = -2000.0 * bdir                                    # far upstream, past the box
        L.append(f"  11  rcc {base[0]:.6f} {base[1]:.6f} {base[2]:.6f} "
                 f"{h[0]:.6f} {h[1]:.6f} {h[2]:.6f} {float(brad):.4f}"
                 "  $ beam path cut out of the mesh container")
    if loading is not None:
        L.extend(loading.surface_lines)
    L.append("")
    L.append("[ Cell ]")
    cells = [l for l in out_cells if not l.lstrip().startswith("$ CELLS")]
    if loading is not None:
        cells = loading.cells("\n".join(cells)).splitlines()
    if beam_cut is not None:
        import re
        n = 0
        for i, l in enumerate(cells):
            m = re.match(r"^(\s*0*2\s+0\s+)-10(\s)", l)
            if m:
                cells[i] = m.group(1) + "-10 11" + l[m.end(1) + 3:]
                n += 1
        if n != 1:
            raise RuntimeError("could not find the MRCP container cell (2) to cut the beam path")
    L.extend(cells)
    L.append("")
    nx, ny, nz = nmesh
    if mode == "gshow":
        L.append("[ T-Gshow ]")
        L.append("     mesh = xyz")
        L.append(f"   x-type = 2\n     xmin = {lo[0]:.4f}\n     xmax = {hi[0]:.4f}\n       nx = {nx}")
        L.append(f"   y-type = 2\n     ymin = {lo[1]:.4f}\n     ymax = {hi[1]:.4f}\n       ny = {max(ny,1)}")
        L.append(f"   z-type = 2\n     zmin = {lo[2]:.4f}\n     zmax = {hi[2]:.4f}\n       nz = {nz}")
        L.append(f"     axis = {gshow_axis}")
        L.append(f"     file = MRCP-{sex.upper()}_gshow.out")
        L.append("   output = 2")
        L.append("    width = 0.01")
        L.append("   epsout = 1")
    elif mode == "3dshow":
        L.append("[ T-3Dshow ]")
        L.append(f"     file = MRCP-{sex.upper()}_3dshow.out")
        L.append("    e-the = 80.0\n    e-phi = 225.0\n    w-wdt = 100.0\n    w-hgt = 190.0")
        L.append("    w-dst = 170.0\n    w-mnw = 200\n    w-mnh = 380\n  heaven = z")
        L.append("   output = 3\n     line = 0\n   shadow = 1\n   epsout = 1")
    elif tallies is not None:
        L.extend(tallies)
    else:
        L.append("[ T-Deposit ]")
        L.append(f"     file = MRCP-{sex.upper()}_dose_reg.out")
        L.append("     mesh = reg\n      reg = all\n     axis = reg\n     unit = 0")
    L.append("")
    L.append("[ End ]")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n")
    return path


def write_voxel_input(path, sex="AM", phits_path=None, voxel_dir=None, mode="gshow",
                      source=None, maxcas=10000, maxbch=10, ivoxel=2, gshow_axis="xz",
                      nmesh=(200, 1, 400), title=None, material=None, parameters=None,
                      tallies=None) -> Path:
    """Write a PHITS input for the ICRP 110 voxel phantom shipped with PHITS.

    The organ cells, materials, colors and ``[Volume]`` are taken from
    ``<PHITS>/sample/icrp/voxel/(fe)male.inp`` with ``infl:{file}[n1-n2]`` (absolute
    path, nothing copied); the lattice is read from ``(fe)male-lattice.inp``.

    Parameters
    ----------
    mode   : ``"gshow"`` (icntl=7), ``"3dshow"`` (icntl=11) or ``"dose"`` (organ dose in
             Gy/source, ``[t-deposit] mesh=reg`` over cells 1-141)
    ivoxel : 2 = read the lattice text and write the binary ``file(18)`` (first run);
             1 = read the binary (fast). The ``infl:`` of the lattice is kept either way,
             as recommended in the PHITS manual (PHITS skips it when ivoxel=1).
    source : dict of [source] keywords overriding the default (isotropic 1 MeV photon
             point source at y = -100 cm, as in :func:`write_mrcp_input`), or the text of
             the whole section (``str``).
    material, parameters, tallies : see :func:`write_mrcp_input`.
    """
    from .voxel import read_voxel_input, voxel_files

    f = voxel_files(sex, voxel_dir=voxel_dir, phits_path=phits_path)
    geo = read_voxel_input(f["inp"])
    tmpl = f["inp"].absolute().as_posix()
    lat = f["lattice"].absolute().as_posix()
    rng = geo["lines"]
    nx, ny, nz = geo["shape"]
    dx, dy, dz = geo["spacing"]
    o = geo["origin"]
    hi = o + geo["spacing"] * geo["shape"]
    sexname = sex.upper()
    icntl = {"gshow": 7, "3dshow": 11, "dose": 0}[mode]

    L = [f"[ Title ]\n{title or f'ICRP 110 voxel {sexname} generated by phitskit ({mode})'}\n"]
    L.append("[ Parameters ]")
    L.append(f" icntl    = {icntl:>10d}")
    L.append(f" maxcas   = {maxcas:>10d}")
    L.append(f" maxbch   = {maxbch:>10d}")
    L.append(f" ivoxel   = {ivoxel:>10d}")
    L.append(" file(6)  =  phits.out")
    L.append(f" file(18) =  ICRP110-{sexname}-lattice.bin")
    _params(L, parameters, mode)
    L.append("")
    L.append("[ Source ]")
    _source(L, source, {"s-type": 1, "proj": "photon", "e0": 1.0, "r0": 0.0, "x0": 0.0,
                        "y0": -100.0, "z0": 0.0, "z1": 0.0, "dir": "all"})
    L.append("")
    L.append("[ Material ]")
    L.append(material.rstrip() if material else
             f"infl:{{{tmpl}}}[{rng['material'][0]}-{rng['material'][1]}]")
    L.append("")
    if rng.get("mat name color"):
        L.append("[ Mat Name Color ]")
        L.append(f"infl:{{{tmpl}}}[{rng['mat name color'][0]}-{rng['mat name color'][1]}]")
        L.append("")
    L.append("[ Surface ]")
    L.append(f"  911   px  {o[0]+0.001:.6f}")
    L.append(f"  912   px  {hi[0]-0.001:.6f}")
    L.append(f"  913   py  {o[1]+0.001:.6f}")
    L.append(f"  914   py  {hi[1]-0.001:.6f}")
    L.append(f"  915   pz  {o[2]+0.001:.6f}")
    L.append(f"  916   pz  {hi[2]-0.001:.6f}")
    L.append(f"  921   px  {o[0]:.6f}")
    L.append(f"  922   px  {o[0]+dx:.6f}")
    L.append(f"  923   py  {o[1]:.6f}")
    L.append(f"  924   py  {o[1]+dy:.6f}")
    L.append(f"  925   pz  {o[2]:.6f}")
    L.append(f"  926   pz  {o[2]+dz:.6f}")
    L.append("  666   so  500.0")
    L.append("")
    L.append("[ Cell ]")
    L.append(f"infl:{{{tmpl}}}[{rng['organ cells'][0]}-{rng['organ cells'][1]}]")
    L.append("  901    0  -922 921 -924 923 -926 925  lat=1  u=901")
    L.append(f"        fill=0:{nx-1} 0:{ny-1} 0:{nz-1}")
    L.append(f"  infl:{{{lat}}}")
    L.append("  990    0  -912 911 -914 913 -916 915  fill=901")
    L.append("  2500   0  -666 #990")
    L.append("  666   -1   666")
    L.append("")
    if rng.get("volume"):
        L.append("[ Volume ]")
        L.append(f"infl:{{{tmpl}}}[{rng['volume'][0]}-{rng['volume'][1]}]")
        L.append("")
    if mode == "gshow":
        L.append("[ T-Gshow ]")
        L.append("     mesh = xyz")
        L.append(f"   x-type = 2\n     xmin = {o[0]:.4f}\n     xmax = {hi[0]:.4f}\n       nx = {nmesh[0]}")
        L.append(f"   y-type = 2\n     ymin = -0.5\n     ymax = 0.5\n       ny = {max(nmesh[1], 1)}")
        L.append(f"   z-type = 2\n     zmin = {o[2]:.4f}\n     zmax = {hi[2]:.4f}\n       nz = {nmesh[2]}")
        L.append(f"     axis = {gshow_axis}")
        L.append(f"     file = ICRP110-{sexname}_gshow.out")
        L.append("   output = 2")
        L.append("    gslat = 0")
        L.append("   epsout = 1")
    elif mode == "3dshow":
        L.append("[ T-3Dshow ]")
        L.append(f"     file = ICRP110-{sexname}_3dshow.out")
        L.append("    e-the = 80.0\n    e-phi = 225.0\n    w-wdt = 100.0\n    w-hgt = 190.0")
        L.append("    w-dst = 170.0\n    w-mnw = 200\n    w-mnh = 380\n  heaven = z")
        L.append("   output = 3\n     line = 0\n   shadow = 1\n   epsout = 1")
    elif tallies is not None:
        L.extend(tallies)
    else:
        L.append("[ T-Deposit ]")
        L.append(f"     file = ICRP110-{sexname}_dose_reg.out")
        L.append("     mesh = reg\n      reg = { 1 - 141 }\n     axis = reg")
        L.append(" material = all\n   output = dose\n     unit = 0")
    L.append("")
    L.append("[ End ]")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n")
    return path


def _file_lines(path, first: int, last: int) -> str:
    """Lines ``first`` to ``last`` (from 1) of a PHITS file, to copy into an input. PHITS 3.370
    stops with "File Name is wrong in INFL" at the second ``infl:{file}[n1-n2]`` of an input."""
    return "\n".join(Path(path).read_text(errors="replace").splitlines()[first - 1:last])


_ORNL_SOURCE_CELL = re.compile(r"(?m)^(1\s+)1(\s+)-1\.87(\s+-1\b)")


def _ornl_source_cell_to_air(cells: str) -> str:
    """The ORNL samples hold their own source, a 1 cm sphere of cesium (cell 1, material 1,
    1.87 g/cm3) 100 cm in front of the body. With another source it would only scatter and
    absorb particles, so it is turned into air (material 2) like its surroundings."""
    return _ORNL_SOURCE_CELL.sub(r"\g<1>2\g<2>-0.00129\g<3>", cells, count=1)


def write_ornl_input(path, name="AMALE", ornl_dir=None, file=None, mode="gshow", source=None,
                     maxcas=100000, maxbch=10, gshow_axis="xz", nmesh=(200, 1, 400),
                     title=None, material=None, parameters=None, tallies=None, loading=None) -> Path:
    """Write a PHITS input for an ORNL stylized phantom.

    ``[Material]``, ``[Transform]``, ``[Surface]``, ``[Cell]`` and ``[Volume]`` are taken from
    the phantom's own PHITS input, so any correction made to that file is picked up the next
    time the input is written.

    Parameters
    ----------
    name, ornl_dir, file
        Which phantom input to use (see :func:`phitskit.load_ornl`).
    mode : {"gshow", "3dshow", "dose"}
        Geometry plot (icntl=7), 3D view (icntl=11), or organ doses in Gy/source
        (``[t-deposit] mesh=reg`` over every organ cell, ``unit = 0``).
    source : dict, str or None
        A ``str`` is the text of the whole section. ``None`` reuses the ``[Source]`` section of the phantom input (with its source
        cell). A dict replaces it, e.g. ``{"s-type": 1, "proj": "photon", "e0": 1.0,
        "r0": 0, "x0": 0, "y0": -100, "z0": 40, "z1": 40, "dir": "all"}``.

    material, parameters, tallies, loading
        See :func:`write_mrcp_input`.

    Notes
    -----
    In dose mode PHITS divides the deposited energy by the mass from the ``[Volume]``
    section. Check those volumes against the geometry first with
    :meth:`ornl_phantom.volume_check`.
    """
    from .csg import parse_csg_input
    from .ornl import ornl_file, organ_cells_of

    f = Path(file) if file else ornl_file(name, ornl_dir)
    info = parse_csg_input(f)
    sec = info["sections"]

    def rng(nm):
        if nm not in sec:
            return None
        a, b = sec[nm]
        return _file_lines(f, a + 2, b)

    icntl = {"gshow": 7, "3dshow": 11, "dose": 0}[mode]
    L = [f"[ Title ]\n{title or f'ORNL stylised phantom {f.stem} generated by phitskit ({mode})'}\n"]
    L.append("[ Parameters ]")
    L.append(f" icntl    = {icntl:>10d}")
    L.append(f" maxcas   = {maxcas:>10d}")
    L.append(f" maxbch   = {maxbch:>10d}")
    L.append(" file(6)  =  phits.out")
    for k, v in (parameters or {}).items():
        L.append(f" {k:<8s} = {v:>10}")
    L.append("")
    L.append("[ Source ]")
    if source is None and "source" in sec:
        L.append(rng("source"))
    else:
        _source(L, source, {"s-type": 1, "proj": "photon", "e0": 1.0, "r0": 0.0, "x0": 0.0,
                            "y0": -100.0, "z0": 40.0, "z1": 40.0, "dir": "all"})
    L.append("")
    for nm, head in (("material", "Material"), ("transform", "Transform"),
                     ("surface", "Surface"), ("cell", "Cell"), ("volume", "Volume")):
        if nm == "material" and material:
            L += ["[ Material ]", material.rstrip(), ""]
        elif nm in sec:
            L.append(f"[ {head} ]")
            text = rng(nm)
            if nm == "cell" and source is not None:
                text = _ornl_source_cell_to_air(text)
            if loading is not None:
                if nm == "cell":
                    text = loading.cells(text)
                elif nm == "surface":
                    text = "\n".join([text.rstrip(), *loading.surface_lines])
                elif nm == "volume":
                    text = "\n".join([text.rstrip(), *loading.volume_lines])
            L.append(text)
            L.append("")
    if mode == "gshow":
        model = info["model"]
        L.append("[ T-Gshow ]")
        L.append("     mesh = xyz")
        L.append(f"   x-type = 2\n     xmin = -25.0\n     xmax = 25.0\n       nx = {nmesh[0]}")
        L.append(f"   y-type = 2\n     ymin = -0.5\n     ymax = 0.5\n       ny = {max(nmesh[1], 1)}")
        L.append(f"   z-type = 2\n     zmin = -85.0\n     zmax = 100.0\n       nz = {nmesh[2]}")
        L.append(f"     axis = {gshow_axis}")
        L.append(f"     file = {f.stem}_gshow.out")
        L.append("   output = 2")
        L.append("   epsout = 1")
    elif mode == "3dshow":
        L.append("[ T-3Dshow ]")
        L.append(f"     file = {f.stem}_3dshow.out")
        L.append("    e-the = 80.0\n    e-phi = 225.0\n    w-wdt = 80.0\n    w-hgt = 190.0")
        L.append("    w-dst = 170.0\n    w-mnw = 200\n    w-mnh = 380\n  heaven = z")
        L.append("   output = 3\n     line = 0\n   shadow = 1\n   epsout = 1")
    elif tallies is not None:
        L.extend(tallies)
    else:
        ids = sorted(c.number for c in organ_cells_of(info))
        regs = " ".join(str(i) for i in ids)
        import textwrap
        L.append("[ T-Deposit ]")
        L.append(f"     file = {f.stem}_dose_reg.out")
        L.append("     mesh = reg")
        wrapped = textwrap.wrap(regs, 60)
        L.append("      reg = " + wrapped[0])
        L.extend("            " + w for w in wrapped[1:])
        L.append("     axis = reg\n   output = dose\n     unit = 0\n     part = all")
    L.append("")
    L.append("[ End ]")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n")
    return path


_OMP_RE = re.compile(r"(?im)^\s*\$OMP\s*=.*\n?")


def default_threads() -> int:
    """Default OpenMP threads of every phitskit run: all logical cores but two (at least 1), so
    the computer stays usable. The ``PHITSKIT_THREADS`` environment variable overrides it
    (``0`` = all cores)."""
    env = os.environ.get("PHITSKIT_THREADS", "").strip()
    if env:
        n = int(env)
        if n < 0:
            raise ValueError("PHITSKIT_THREADS must be 0 (all cores) or a positive number")
        return n
    return max(1, (os.cpu_count() or 1) - 2)


def resolve_threads(threads: int | None) -> int:
    """``threads`` of a ``simulate_*`` call: None means :func:`default_threads`."""
    if threads is None:
        return default_threads()
    if int(threads) < 0:
        raise ValueError("threads must be 0 (all cores) or a positive number")
    return int(threads)


def with_threads(text: str, threads: int | None) -> str:
    """Input ``text`` set to run on ``threads`` OpenMP threads: ``$OMP = threads`` as the first
    line (any old ``$OMP`` line removed). ``threads=1`` or None: single thread (no line);
    ``threads=0``: PHITS uses all cores of the computer."""
    text = _OMP_RE.sub("", text)
    if threads is None or int(threads) == 1:
        return text
    if int(threads) < 0:
        raise ValueError("threads must be 0 (all cores) or a positive number")
    return f"$OMP = {int(threads)}\n" + text


def set_threads(inp, threads: int | None):
    """Rewrite the PHITS input file ``inp`` for ``threads`` OpenMP threads (see
    :func:`with_threads`). Returns the path."""
    inp = Path(inp)
    inp.write_text(with_threads(inp.read_text(), threads))
    return inp


def say(text):
    """``print`` that cannot fail on symbols (φ, ²): on a Windows console or log file with an old
    code page they are replaced by ``?``, so a finished run is never lost to a print."""
    try:
        print(text, flush=True)
    except UnicodeEncodeError:
        enc = getattr(sys.stdout, "encoding", None) or "ascii"
        print(text.encode(enc, "replace").decode(enc), flush=True)


_BAT_RE = re.compile(r"bat\[\s*(\d+)\s*\]\s*ncas\s*=\s*([\d.Ee+-]+)")


def _param_value(text, key):
    """Numeric value of ``key = ...`` in the [Parameters] sections of an input (last wins)."""
    val = None
    for sec in re.split(r"(?im)^\s*\[\s*", text):
        if not sec.lower().replace(" ", "").startswith("parameters]"):
            continue
        for m in re.finditer(rf"(?im)^\s*{re.escape(key)}\s*=\s*([^\s$#%!]+)", sec):
            try:
                val = float(m.group(1).replace("d", "e").replace("D", "e"))
            except ValueError:
                val = None
    return val


def _run_plan(inp):
    """``(maxcas, maxbch, batch_file_name)`` read from a PHITS input, None where unknown."""
    try:
        text = Path(inp).read_text(errors="replace")
    except OSError:
        return None, None, "batch.out"
    maxcas, maxbch = _param_value(text, "maxcas"), _param_value(text, "maxbch")
    m = re.search(r"(?im)^\s*file\(22\)\s*=\s*(\S+)", text)
    return (int(maxcas) if maxcas else None, int(maxbch) if maxbch else None,
            m.group(1) if m else "batch.out")


def _is_live(stream):
    """True when a redrawn line is seen as one line: a terminal or a Jupyter cell, not a log."""
    if type(stream).__module__.split(".")[0] == "ipykernel":
        return True
    try:
        return bool(stream.isatty())
    except Exception:
        return False


class _ProgressBar:
    """Text progress bar for a PHITS run: histories done out of maxcas x maxbch.

    Uses ``tqdm`` (notebook widget or terminal) when it is installed, else draws its
    own one-line bar on stderr with carriage returns. PHITS reports only at the end of a
    batch; between two reports :meth:`tick` keeps the clock moving, moves the bar on at the
    mean speed of the finished batches (never past the end of the running batch) and says which
    batch is running.
    """

    TICK = 1.0          # seconds between two redraws without news from PHITS

    def __init__(self, total, label, batches=None):
        self.total, self.label, self.n, self.batch = total, label, 0, 0
        self.batches, self.started, self.early = batches, False, False
        self.t0 = self._drawn = self._t_start = self._t_batch = time.time()
        self._tqdm = None
        self._live = _is_live(sys.stderr)
        try:
            from tqdm.auto import tqdm
            self._tqdm = tqdm(total=total, desc=label, unit="hist", unit_scale=True,
                              dynamic_ncols=True, leave=True, postfix=self.status)
            self._tqdm.set_postfix_str(self.status)
        except Exception:
            self._tqdm = None
            self._draw()

    @property
    def status(self):
        """What PHITS is doing now, e.g. ``"batch 3 of 100 running"``."""
        of = f" of {self.batches}" if self.batches else ""
        if self.early:
            return f"finished early after batch {self.batch}{of}"
        if self.batches and self.batch >= self.batches:
            return f"{self.batch}{of} batches done"
        if self.batch or self.started:
            return f"batch {self.batch + 1}{of} running"
        return "initializing: PHITS reads the geometry and data"

    @property
    def shown(self):
        """Histories to show now: those reported, plus an estimate for the running batch."""
        if not self.batch or not self._live or (self.batches and self.batch >= self.batches):
            return self.n
        per_batch, seconds = self.n / self.batch, (self._t_batch - self._t_start) / self.batch
        if seconds <= 0:
            return self.n
        part = min((time.time() - self._t_batch) / seconds, 0.95)
        return int(self.n + part * per_batch)

    def update(self, ncas, batch):
        if ncas <= self.n:
            return
        self.n = ncas
        self.batch, self.started = max(self.batch, batch), True
        self._drawn = self._t_batch = time.time()
        if self._tqdm is not None:
            self._tqdm.set_postfix_str(self.status, refresh=False)
            self._tqdm.update(max(self.n - self._tqdm.n, 0))
        else:
            self._draw()

    def start(self):
        """PHITS has read its data and started the first batch."""
        if not self.started:
            self.started = True
            self._t_start = self._t_batch = time.time()
            if self._tqdm is not None:
                self._tqdm.last_print_t = self._t_start      # no loading time in the speed
            self._refresh()

    def tick(self):
        """Redraw with the current time; does nothing in a log file."""
        # without tqdm every redraw is kept in the notebook file, so redraw less often there
        wait = self.TICK if self._tqdm is not None or sys.stderr.isatty() else 5 * self.TICK
        if self._live and time.time() - self._drawn >= wait:
            self._refresh()

    def _refresh(self):
        self._drawn = time.time()
        if self._tqdm is not None:
            self._tqdm.set_postfix_str(self.status, refresh=False)
            self._tqdm.update(max(self.shown - self._tqdm.n, 0))
            self._tqdm.refresh()
        else:
            self._draw()

    def _draw(self, end=""):
        dt = time.time() - self.t0
        if self.total:
            n = self.shown
            f = min(n / self.total, 1.0)
            w = 30
            bar = "#" * int(round(w * f)) + "-" * (w - int(round(w * f)))
            run = time.time() - self._t_start           # without the loading time before batch 1
            eta = f", ETA {_fmt_time(run / f - run)}" if 0 < f < 1 else ""
            s = (f"\r{self.label}: [{bar}] {100 * f:5.1f}% {n:,}/{self.total:,} histories"
                 f" ({self.status}, {_fmt_time(dt)}{eta})")
        else:
            s = f"\r{self.label}: {self.n:,} histories ({self.status}, {_fmt_time(dt)})"
        sys.stderr.write(s + " " * 4 + end)
        sys.stderr.flush()

    def close(self, ok=True):
        if ok and self.total and self.n < self.total:
            if self.batch:                  # PHITS stopped early by itself (stable windows)
                self.early, self.total = True, self.n
            else:                           # no batch line was seen
                self.n = self.total
                self.batch = self.batches or self.batch
        if self._tqdm is not None:
            t = self._tqdm
            t.total = self.total
            try:
                t.container.children[1].max = self.total       # the notebook widget
            except Exception:
                pass
            t.n = self.n                            # the reported histories, not the estimate
            if ok:
                t.set_postfix_str(self.status, refresh=False)
            t.refresh()
            t.close()
            return
        self._draw(end="\n")


def _fmt_time(s):
    s = int(round(s))
    return f"{s // 3600:d}h{s % 3600 // 60:02d}m{s % 60:02d}s" if s >= 3600 else f"{s // 60:d}m{s % 60:02d}s"


def _progress_default():
    v = os.environ.get("PHITSKIT_PROGRESS", "1").strip().lower()
    return v not in ("0", "false", "no", "off")


def run_phits(inp, phits_path=None, cwd=None, timeout=None, quiet=True, progress=None,
              label=None):
    """Run PHITS on ``inp`` and wait for it to finish. Returns the CompletedProcess.

    While PHITS runs, a progress bar shows the histories done out of
    ``maxcas x maxbch`` (from the input's [Parameters]), the batch number, the elapsed
    time and an estimate of the time left. It follows the ``bat[ n] ncas = ...`` lines
    PHITS prints after each batch, and ``batch.out`` (or ``file(22)``) as a fallback when
    the console output is buffered. During a batch the bar moves on at the mean speed of the
    batches before it, so it needs several batches (``maxbch``): a run of one batch gives no
    news until it ends. Uses ``tqdm`` when installed.

    Parameters
    ----------
    inp : path
        PHITS input file.
    phits_path : path, optional
        PHITS install folder (see :func:`phitskit.find_phits_path`).
    cwd : path, optional
        Working folder; default the input's folder.
    timeout : float, optional
        Seconds before the run is stopped (``subprocess.TimeoutExpired``).
    quiet : bool
        True (default): keep PHITS's console output in the result's ``stdout`` only.
        False: also print it live.
    progress : bool, optional
        Show the progress bar. Default True, or the ``PHITSKIT_PROGRESS`` environment
        variable (``0`` turns it off everywhere, e.g. for batch jobs and logs).
    label : str, optional
        Text in front of the bar. Default ``PHITS <input name>``.

    Notes
    -----
    Stopping a run: Jupyter's "Interrupt kernel" (or Ctrl+C in a terminal) stops PHITS
    and every process it started (wrapper script, PHITS executable, MPI/OpenMP
    workers), then raises ``KeyboardInterrupt`` so the cell ends. A ``timeout`` stops the
    whole tree the same way. Tally files keep whatever PHITS wrote at the last
    completed batch (``itall = 0``, the default, rewrites them every batch).

    Windows uses ``<PHITS>/workbench/task/win/run_phits_no_pause.ps1`` when present
    (so the run does not stop at a 'press any key' prompt), else ``bin/phits.bat``;
    Linux/macOS use ``bin/phits.sh``.
    """
    root = find_phits_path(phits_path)
    inp = Path(inp).resolve()
    cwd = Path(cwd or inp.parent)
    if os.name == "nt":
        ps1 = root / "workbench" / "task" / "win" / "run_phits_no_pause.ps1"
        if ps1.exists():
            cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                   str(ps1), "-InputFile", str(inp)]
        else:
            cmd = ["cmd", "/c", str(root / "bin" / "phits.bat"), str(inp)]
    else:
        exe = shutil.which("phits.sh") or str(root / "bin" / "phits.sh")
        cmd = [exe, str(inp)]
    env = dict(os.environ, PHITSPATH=str(root))
    if progress is None:
        progress = _progress_default()
    return _run_process(cmd, cwd, env, timeout, quiet, inp, progress, label)


def _popen_tree_kwargs():
    """Start PHITS in its own process group / job so the whole tree can be stopped."""
    if os.name == "nt":
        return {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
    return {"start_new_session": True}


@contextlib.contextmanager
def _no_interrupt():
    """Ignore further interrupts (a second press of the stop button) while PHITS is stopped."""
    import signal

    if threading.current_thread() is not threading.main_thread():
        yield
        return
    old = signal.signal(signal.SIGINT, signal.SIG_IGN)
    try:
        yield
    finally:
        signal.signal(signal.SIGINT, old if old is not None else signal.default_int_handler)


def _kill_tree(proc, grace=3.0):
    """Stop ``proc`` and its children (:func:`_kill_tree_now`), undisturbed by interrupts."""
    with _no_interrupt():
        _kill_tree_now(proc, grace)


def _kill_tree_now(proc, grace):
    """Stop ``proc`` and every process it started (PHITS, MPI ranks, OpenMP workers).

    Windows: ``taskkill /T /F`` on the process tree (the PowerShell or cmd wrapper, the
    PHITS executable and any ``mpiexec`` children). Linux/macOS: SIGTERM to the run's
    process group, then SIGKILL after ``grace`` seconds. ``psutil`` is used as well when
    installed, to catch children that left the group.
    """
    kids = []
    try:
        import psutil
        try:
            kids = psutil.Process(proc.pid).children(recursive=True)
        except psutil.Error:
            pass
    except ImportError:
        pass
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        import signal

        def group_alive():
            proc.poll()                            # reap the leader so it does not linger
            try:
                os.killpg(proc.pid, 0)
                return True
            except OSError:
                return False

        try:
            os.killpg(proc.pid, signal.SIGTERM)    # start_new_session: pgid == pid
        except OSError:
            pass
        t_end = time.time() + grace
        while group_alive() and time.time() < t_end:
            time.sleep(0.05)
        if group_alive():
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except OSError:
                pass
    for k in kids:                                 # children that left the group
        try:
            k.kill()
        except Exception:
            pass
    if proc.poll() is None:
        try:
            proc.kill()
        except OSError:
            pass
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        pass


def _run_process(cmd, cwd, env, timeout, quiet, inp, progress, label=None):
    """Popen PHITS, read its console line by line, drive the progress bar, and stop the
    whole process tree on KeyboardInterrupt (Jupyter "Interrupt kernel", Ctrl+C) or timeout."""
    bar = None
    if progress:
        maxcas, maxbch, bfile = _run_plan(inp)
        total = maxcas * maxbch if maxcas and maxbch else None
        batch_path = Path(cwd) / bfile
        try:
            t_start = batch_path.stat().st_mtime
        except OSError:
            t_start = None
        bar = _ProgressBar(total, label or f"PHITS {inp.name}", maxbch)
    lines, lock = [], threading.Lock()
    news = queue.SimpleQueue()          # only this thread draws the bar, the reader never waits

    def seen(line):
        if bar is not None and (_BAT_RE.search(line) or "start calculation" in line):
            news.put(line)

    def show():
        while not news.empty():
            line = news.get()
            m = _BAT_RE.search(line)
            with lock:
                if m:
                    bar.update(int(float(m.group(2))), int(m.group(1)))
                else:
                    bar.start()

    proc = subprocess.Popen(cmd, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, bufsize=1,
                            errors="replace", **_popen_tree_kwargs())

    def reader():
        for line in proc.stdout:
            lines.append(line)
            if not quiet:
                with lock:
                    if bar is None:
                        sys.stdout.write(line)
                        sys.stdout.flush()
                    elif bar._tqdm is not None:
                        bar._tqdm.write(line.rstrip("\n"))
                    else:                         # clear the bar, print the line, redraw
                        sys.stderr.write("\r" + " " * 100 + "\r")
                        sys.stderr.flush()
                        sys.stdout.write(line)
                        sys.stdout.flush()
                        bar._draw()
            seen(line)

    t = threading.Thread(target=reader, daemon=True)
    t.start()
    deadline = None if timeout is None else time.time() + timeout
    ok = False
    try:
        while proc.poll() is None:
            try:
                proc.wait(timeout=0.5)            # short waits keep Ctrl+C / interrupt responsive
            except subprocess.TimeoutExpired:
                pass
            if bar is not None:
                try:                              # fallback: PHITS rewrites batch.out each batch
                    st = batch_path.stat()
                    if t_start is None or st.st_mtime > t_start:
                        t_start = st.st_mtime
                        seen(batch_path.read_text(errors="replace"))
                except OSError:
                    pass
                show()
                with lock:
                    bar.tick()
            if deadline is not None and time.time() > deadline:
                _kill_tree(proc)
                t.join(2)
                raise subprocess.TimeoutExpired(cmd, timeout, output="".join(lines))
        t.join(5)                                 # drain the rest of the console output
        if bar is not None:
            show()
        ok = proc.returncode == 0
    except KeyboardInterrupt:
        _kill_tree(proc)
        if bar is not None:
            bar.close(False)
            bar = None
        sys.stderr.write(f"\nPHITS run stopped by the user ({inp.name}); PHITS and its "
                         "child processes were terminated. Tally files hold the results up "
                         "to the last completed batch, if any.\n")
        sys.stderr.flush()
        raise
    finally:
        if proc.poll() is None:
            _kill_tree(proc)
        if bar is not None:
            bar.close(ok)
    return subprocess.CompletedProcess(cmd, proc.returncode, stdout="".join(lines), stderr="")


def read_tdeposit_reg(path) -> dict[int, tuple[float, float]]:
    """Read a [t-deposit] ``mesh = reg`` output -> ``{region: (value, rel_err)}``.

    For MRCP inputs the region number equals the organ ID (cell = universe number),
    so the result can be passed straight to ``plot_slice(color_by="value", values=...)``.
    """
    out = {}
    lines = Path(path).read_text(errors="replace").splitlines()
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("#  num") or lines[i].lstrip().startswith("#   num"):
            i += 1
            while i < len(lines):
                p = lines[i].split()
                if len(p) < 5 or not p[0].isdigit():
                    break
                out[int(p[1])] = (float(p[3]), float(p[4]))
                i += 1
        i += 1
    return out


def values_from_tally(tally: dict[int, tuple[float, float]], max_rel_err=None) -> dict[int, float]:
    """Organ values from :func:`read_tdeposit_reg`, optionally dropping noisy ones."""
    return {r: v for r, (v, e) in tally.items()
            if v > 0 and (max_rel_err is None or e <= max_rel_err)}
