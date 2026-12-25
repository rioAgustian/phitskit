"""Dimensioned blueprint (A3, 5 sheets) of the R-0223 BSA.

Every number is read from the phitskit model, so the drawing cannot drift from the PHITS input:

    python tools/bsa_blueprint.py docs/images/blueprint

The output goes to the ``media`` branch (``python tools/media.py publish``), never to ``main``.
"""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import to_rgb
from matplotlib.patches import Circle, Polygon, Rectangle

import phitskit as pk
from phitskit.bnct import BSA_MATERIALS

plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42, "svg.fonttype": "path"})
MM = 1 / 25.4
W, H = 420, 297
INK, BLUE, GREY, RED = "#16202C", "#0B4FA8", "#5B6673", "#B3261E"
N_SHEETS = 5
REV = "2 (2026-12-25)"


def f(x):
    """Length in cm without trailing zeros, at most 4 decimals."""
    return f"{x:.4f}".rstrip("0").rstrip(".")


def tint(mat):
    if mat == "void":
        return "#FFFFFF"
    k = {"Pb": 0.55, "B4C": 0.85}.get(mat, 0.62)
    return tuple(1 - k * (1 - c) for c in to_rgb(BSA_MATERIALS[mat].color))


# --------------------------------------------------------------------------- parts
class part:
    """Solid of revolution. ``outer`` and ``inner`` are (z, r) profiles in global coordinates."""

    def __init__(self, no, name, mat, outer, inner=None, pocket=None):
        self.no, self.name, self.mat = no, name, mat
        self.outer, self.inner = outer, inner or []
        self.z0, self.z1 = outer[0][0], outer[-1][0]

    @staticmethod
    def _vol(p):
        return sum(math.pi * (b[0] - a[0]) * (a[1] ** 2 + a[1] * b[1] + b[1] ** 2) / 3
                   for a, b in zip(p, p[1:]))

    @property
    def length(self):
        return self.z1 - self.z0

    @property
    def volume(self):
        return self._vol(self.outer) - self._vol(self.inner)

    @property
    def mass(self):
        return self.volume * BSA_MATERIALS[self.mat].density / 1000

    def polygons(self):
        if not self.inner:
            return [self.outer + [(z, -r) for z, r in reversed(self.outer)]]
        # a bore that stops inside the part (a pocket) closes on the axis
        inn = list(self.inner)
        if inn[-1][0] < self.z1 - 1e-9:
            ring = self.outer + [(self.z1, -self.outer[-1][1])] \
                + [(z, -r) for z, r in reversed(self.outer)] \
                + [(z, -r) for z, r in inn] + [(z, r) for z, r in reversed(inn)]
            return [ring]
        up = self.outer + list(reversed(inn))
        return [up, [(z, -r) for z, r in up]]


def build(b):
    z1 = b.var_1; z2 = z1 + b.var_2; z3 = z2 + b.var_3; z4 = z3 + b.var_4; z5 = z4 + b.var_5
    z6 = z5 + b.var_9; zb = -b.beamline_length; zr = zb + b.var_8
    ra, r6, rr, ro = b.aperture_radius, b.var_6, b.reflector_radius, b.outer_radius
    rc = r6 - (r6 - ra) * b.var_2 / (b.var_2 + b.var_3)
    rp, tt, rt = b.beamline_radius, b.target_thickness, b.target_radius
    rbi = ra + b.aperture_wall
    g = dict(z1=z1, z2=z2, z3=z3, z4=z4, z5=z5, z6=z6, zb=zb, zr=zr, ra=ra, r6=r6, rr=rr, ro=ro,
             rc=rc, rp=rp, tt=tt, rt=rt, rbi=rbi,
             apex=(r6 * z3 - ra * z1) / (r6 - ra),
             half=math.degrees(math.atan((r6 - ra) / (b.var_2 + b.var_3))))
    P = [
        part(1, "Proton beam pipe", "Al", [(zb, rp), (0, rp)], [(zb, b.beamline_bore), (0, b.beamline_bore)]),
        part(2, "Target", "Be", [(0, rt), (tt, rt)]),
        part(3, "Moderator 1", "Al", [(0, r6), (z1, r6)], [(0, rt), (tt, rt)]),
        part(4, "Moderator 2 (cone)", "Al", [(z1, r6), (z2, rc)]),
        part(5, "Fast-neutron filter (cone)", "LiF", [(z2, rc), (z3, ra)]),
        part(6, "Thermal-neutron filter", "B4C", [(z3, ra), (z4, ra)]),
        part(7, "Gamma filter", "Pb", [(z4, ra), (z5, ra)]),
        part(8, "Reflector", "PbF2", [(zr, rr), (z5, rr)],
             [(zr, rp), (0, rp), (0, r6), (z1, r6), (z3, ra), (z5, ra)]),
        part(9, "Gamma shield, sleeve", "Pb", [(zr, ro), (z5, ro)], [(zr, rr), (z5, rr)]),
        part(10, "Gamma shield, rear plate", "Pb", [(zb, ro), (zr, ro)], [(zb, rp), (zr, rp)]),
        part(11, "Gamma shield, front plate", "Pb", [(z5, ro), (z6, ro)], [(z5, rbi), (z6, rbi)]),
        part(12, "Beam aperture tube", "Bi", [(z5, rbi), (z6, rbi)], [(z5, ra), (z6, ra)]),
    ]
    return P, g


# --------------------------------------------------------------------------- drawing helpers (page mm)
class sheet:
    def __init__(self, n, title, scale):
        self.fig = plt.figure(figsize=(W * MM, H * MM), facecolor="white")
        self.ax = ax = self.fig.add_axes([0, 0, 1, 1])
        ax.set(xlim=(0, W), ylim=(0, H)); ax.axis("off")
        ax.add_patch(Rectangle((8, 8), W - 16, H - 16, fill=False, ec=INK, lw=1.2))
        x, y, w, h = W - 8 - 206, 8, 206, 24
        ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=INK, lw=1.0, zorder=5))
        for a, c in (((x + 112, x + 112), (y, y + h)), ((x + 160, x + 160), (y, y + h)),
                     ((x + 112, x + w), (y + h / 2, y + h / 2))):
            ax.plot(a, c, color=INK, lw=0.6, zorder=6)
        t = lambda *a, **k: ax.text(*a, va="center", color=INK, zorder=7, **k)
        t(x + 3, y + 18.5, "BSA design R-0223", fontsize=12, weight="bold")
        t(x + 3, y + 11.5, title, fontsize=9)
        t(x + 3, y + 5, f"Bayesian-optimized BSA. Source: phitskit {pk.__version__}", fontsize=7)
        for cx, cy, a, v in ((112, 12, "Scale", scale), (160, 12, "Sheet", f"{n} of {N_SHEETS}"),
                             (112, 0, "Unit", "cm (1 cm = 10 mm)"), (160, 0, "Revision", REV)):
            t(x + cx + 2, y + cy + 9, a, fontsize=6)
            t(x + cx + 2, y + cy + 4, v, fontsize=8 if len(v) < 20 else 7.2, weight="bold")

    def text(self, x, y, s, size=8, color=INK, ha="left", va="center", box=False, **k):
        if box:
            k["bbox"] = dict(fc="white", ec="none", pad=0.8)
        return self.ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, zorder=8, **k)

    def line(self, x, y, lw=0.4, color=INK, ls="-", z=4):
        self.ax.plot(x, y, color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="butt")

    def _arrow(self, tip, tail, color):
        d = math.hypot(tip[0] - tail[0], tip[1] - tail[1])
        ux, uy = (tail[0] - tip[0]) / d, (tail[1] - tip[1]) / d
        L, w = 2.2, 0.42
        self.ax.add_patch(Polygon([tip, (tip[0] + L * ux - w * uy, tip[1] + L * uy + w * ux),
                                   (tip[0] + L * ux + w * uy, tip[1] + L * uy - w * ux)],
                                  fc=color, ec="none", zorder=7))

    def dim(self, a, b, at, label, ext=None, vertical=False, color=INK, size=8, out=0, shift=0, bg="white"):
        """Dimension between a and b (page mm) on the line ``at``. ``ext``: where extension lines
        start (one value or a pair). ``out`` = +1/-1 puts the text outside, after b / before a."""
        a, b = min(a, b), max(a, b)
        sw = (lambda u, v: (v, u)) if vertical else (lambda u, v: (u, v))
        if ext is not None:
            e = ext if isinstance(ext, tuple) else (ext, ext)
            for u, s in ((a, e[0]), (b, e[1])):
                g = math.copysign(1, at - s)
                p, q = sw(u, s + 0.8 * g), sw(u, at + 1.5 * g)
                self.line((p[0], q[0]), (p[1], q[1]), 0.3, color)
        if vertical and not out and b - a < 9:
            out = 1
        tight = b - a < 6
        if tight:
            for u, s in ((a, -1), (b, 1)):
                p, q = sw(u, at), sw(u + 5 * s, at)
                self.line((p[0], q[0]), (p[1], q[1]), 0.4, color)
                self._arrow(p, q, color)
        else:
            self._arrow(sw(a, at), sw(b, at), color); self._arrow(sw(b, at), sw(a, at), color)
        p, q = sw(a, at), sw(b, at)
        self.line((p[0], q[0]), (p[1], q[1]), 0.4, color)
        c = (a + b) / 2 + shift if not out else (b + 6 if out > 0 else a - 6)
        kw = dict(size=size, color=color)
        if out and not vertical:
            self.text(c, at, label, ha="left" if out > 0 else "right", **kw)
        elif vertical:
            self.text(at - 0.8, c, label, ha="right", rotation=90, va="center" if not out else
                      ("bottom" if out > 0 else "top"), rotation_mode="default",
                      bbox=dict(fc=bg, ec="none", pad=0.6), **kw)
        else:
            self.text(c, at + 0.7, label, ha="center", va="bottom", **kw)

    def leader(self, tip, to, label, ha="left", color=INK, size=8):
        self.line((tip[0], to[0]), (tip[1], to[1]), 0.4, color, z=7)
        self.ax.add_patch(Circle(tip, 0.55, fc=color, ec="none", zorder=7))
        self.text(to[0] + (1 if ha == "left" else -1), to[1], label, ha=ha, size=size, color=color)

    def balloon(self, x, y, n, tip=None):
        if tip:
            self.line((tip[0], x), (tip[1], y), 0.4, INK, z=8)
            self.ax.add_patch(Circle(tip, 0.55, fc=INK, ec="none", zorder=8))
        self.ax.add_patch(Circle((x, y), 3.3, fc="white", ec=INK, lw=0.8, zorder=9))
        self.ax.text(x, y - 0.1, str(n), fontsize=8, weight="bold", ha="center", va="center",
                     color=INK, zorder=10)

    def table(self, x, y, widths, rows, rh=6, size=8, align=None, head=True):
        align = align or ["left"] * len(widths)
        for i, r in enumerate(rows):
            yy = y - rh * (i + 0.5)
            h = head and i == 0
            if h:
                self.ax.add_patch(Rectangle((x, y - rh), sum(widths), rh, fc="#E6EBF1", ec="none"))
            cx = x
            for w, c, al in zip(widths, r, align):
                col = INK
                if isinstance(c, tuple):
                    c, col = c
                self.text(cx + (1.5 if al == "left" else w - 1.5), yy, c, size=size, ha=al,
                          color=col, weight="bold" if h else "normal")
                cx += w
            self.line((x, x + sum(widths)), (y - rh * (i + 1),) * 2, 0.3, "#A9B3BF")
        return y - rh * len(rows)


class view:
    """Maps model (z, r) in cm to page mm at 1:scale, optionally clipped to a window."""

    def __init__(self, sh, x, y, scale, zref=0.0, clip=None):
        self.s, self.x, self.y, self.k, self.zref = sh, x, y, 10 / scale, zref
        self.clip = None
        if clip:
            z0, z1, r = clip
            self.clip = Rectangle((self.X(z0), self.Y(-r)), (z1 - z0) * self.k, 2 * r * self.k,
                                  fill=False, ec=GREY, lw=0.6, ls=(0, (6, 3)), zorder=3.5)
            sh.ax.add_patch(self.clip)

    def X(self, z): return self.x + (z - self.zref) * self.k
    def Y(self, r): return self.y + r * self.k
    def P(self, z, r): return self.X(z), self.Y(r)

    def draw(self, parts, lw=0.8):
        for p in parts:
            for poly in p.polygons():
                q = Polygon([self.P(*v) for v in poly], fc=tint(p.mat), ec=INK, lw=lw, zorder=3,
                            joinstyle="miter")
                self.s.ax.add_patch(q)
                if self.clip:
                    q.set_clip_path(self.clip)

    def axis(self, z0, z1):
        self.s.line((self.X(z0), self.X(z1)), (self.y, self.y), 0.4, RED, (0, (12, 3, 2, 3)), z=5)


def legend_dims(s, x, y):
    s.text(x, y, "How to read the sizes", 9, weight="bold")
    s.text(x, y - 6, "var_1 = 59.68", 8, BLUE); s.text(x + 34, y - 6, "design value, optimization study Table S1")
    s.text(x, y - 11.5, "Ø 12", 8); s.text(x + 34, y - 11.5, "fixed value from the study's PHITS input")
    s.text(x, y - 17, "(157.3129)", 8, GREY); s.text(x + 34, y - 17, "calculated from the values above")


# --------------------------------------------------------------------------- sheets
def sheet1(b, P, g):
    s = sheet(1, "General assembly", "1:10")
    v = view(s, 88, 187, 10)
    v.draw(P)
    v.axis(-43, 131)
    X, Y = v.X, v.Y
    s.text(X(g["zb"]), 281, "Section through the beam axis", 11, weight="bold")
    # rows of axial dimensions below the section
    y1, y2, y3, y4 = (Y(-g["ro"]) - d for d in (9, 18, 27, 36))
    e = Y(-g["ro"])
    s.dim(X(g["zb"]), X(0), y1, f(-g["zb"]), e)
    s.dim(X(0), X(g["z1"]), y1, f"var_1 = {f(b.var_1)}", e, color=BLUE)
    s.dim(X(g["z1"]), X(g["z2"]), y1, f"var_2 = {f(b.var_2)}", e, color=BLUE)
    s.dim(X(g["z2"]), X(g["z5"]), y2, f"filter stack, detail C ({f(g['z5'] - g['z2'])})", e, color=GREY, out=1, size=7.5)
    s.dim(X(g["z5"]), X(g["z6"]), y1, f"var_9 = {f(b.var_9)}", e, color=BLUE, size=7.5)
    s.dim(X(g["zb"]), X(g["zr"]), y2, f"var_8 = {f(b.var_8)}", e, color=BLUE, out=-1)
    s.dim(X(g["zr"]), X(g["z5"]), y3, f"reflector and shield sleeve ({f(g['z5'] - g['zr'])})", e, color=GREY)
    s.dim(X(g["zb"]), X(g["z6"]), y4, f"overall ({f(g['z6'] - g['zb'])})", e, color=GREY)
    # diameters on the left
    l = X(g["zb"])
    s.dim(Y(-g["rp"]), Y(g["rp"]), l - 9, f"Ø {f(2 * g['rp'])}", l, True)
    s.dim(Y(-g["rr"]), Y(g["rr"]), l - 19, f"Ø ({f(2 * g['rr'])})", (X(g["zr"]),) * 2, True, GREY)
    s.dim(Y(-g["ro"]), Y(g["ro"]), l - 29, f"Ø ({f(2 * g['ro'])})", l, True, GREY)
    s.dim(Y(-g["r6"]), Y(g["r6"]), X(27), f"Ø 2 × var_6 = {f(2 * b.var_6)}", None, True, BLUE, bg=tint("Al"))
    s.dim(Y(-g["rr"]), Y(-g["r6"]), X(27), f"var_7 = {f(b.var_7)}", None, True, BLUE, bg=tint("PbF2"))
    # port and origin
    for z, lab in ((0, "z = 0"), (g["z6"], f"beam port, z = {f(g['z6'])}")):
        s.line((X(z),) * 2, (Y(g["ro"]) + 0.5, Y(g["ro"]) + 6), 0.5, RED)
        s.text(X(z), Y(g["ro"]) + 8, lab, 8, RED, ha="center" if z == 0 else "right")
    s._arrow((X(-36), Y(0)), (X(-44), Y(0)), RED)
    s.text(X(-33), Y(0) + 2.6, "protons", 7.5, RED)
    # balloons
    for n, tz, tr, bz, br in ((1, -14, 6.2, -14, 17), (2, .25, 3, 6, 15), (3, 45, 10, 45, 10),
                              (4, 72, 5, 72, 5), (5, 92, 3, 88, 21), (6, g["z3"] + .066, 2.5, 95, 27.5),
                              (7, 98, 2.5, 102, 21), (8, 40, 42, 40, 42), (9, 70, 62.8, 70, 74),
                              (10, -31, 40, -45.5, 60), (11, 111, 35, 111, 35), (12, 116, 5.25, 116, 17)):
        s.balloon(X(bz), Y(br), n, None if (tz, tr) == (bz, br) else (X(tz), Y(tr)))
    s.line((X(82), X(103), X(103), X(82), X(82)), (Y(-11), Y(-11), Y(11), Y(11), Y(-11)), .5, INK, (0, (5, 3)), 6)
    s.text(X(82), Y(-14), "C (sheet 3)", 7.5)
    s.line((X(-9), X(10), X(10), X(-9), X(-9)), (Y(-10), Y(-10), Y(10), Y(10), Y(-10)), .5, INK, (0, (5, 3)), 6)
    s.text(X(-9), Y(-13), "B (sheet 3)", 7.5)
    # end view
    cx, cy = 330, 187
    s.text(cx - 66.6, 281, "View from the beam port", 11, weight="bold")
    A = s.ax.add_patch
    A(Circle((cx, cy), g["ro"], fc=tint("Pb"), ec=INK, lw=.9, zorder=3))
    for r in (g["rr"], g["r6"]):
        A(Circle((cx, cy), r, fill=False, ec=INK, lw=.5, ls=(0, (6, 4)), zorder=4))
    A(Circle((cx, cy), g["rbi"], fc=tint("Bi"), ec=INK, lw=.7, zorder=4))
    A(Circle((cx, cy), g["ra"], fc="white", ec=INK, lw=.7, zorder=5))
    for q in (((cx - 71, cx + 71), (cy, cy)), ((cx, cx), (cy - 71, cy + 71))):
        s.line(*q, .35, RED, (0, (12, 3, 2, 3)), z=6)
    def rad(r, ang, to, lab, col, ha="left"):
        t = math.radians(ang)
        s.leader((cx + r * math.cos(t), cy + r * math.sin(t)), to, lab, ha, col)
    rad(g["ra"], 215, (cx - 10, cy - 13), f"aperture Ø {f(2 * g['ra'])}", INK, "right")
    rad(g["rbi"], 325, (cx + 9, cy - 13), f"tube Ø {f(2 * g['rbi'])}", INK)
    rad(g["r6"], 50, (cx + 21, cy + 30), f"moderator 1 Ø {f(2 * g['r6'])}", BLUE)
    rad(g["rr"], 128, (cx - 32, cy + 38), f"reflector Ø ({f(2 * g['rr'])})", INK)
    yb = cy - g["ro"] - 9
    s.dim(cx + g["rr"], cx + g["ro"], yb, f"var_8 = {f(b.var_8)}", (cy - 10, cy), color=BLUE, out=-1)
    s.text(cx - 66.6, yb - 9, "Dashed circles are hidden behind the lead front plate.", 7.5, GREY)
    # key
    y = 70
    s.text(14, y, "Parts", 9, weight="bold")
    for i, p in enumerate(P):
        xx, yy = 14 + 62 * (i // 6), y - 7 - 6.2 * (i % 6)
        s.ax.add_patch(Rectangle((xx, yy - 1.8), 5, 3.6, fc=tint(p.mat), ec=INK, lw=.5))
        s.text(xx + 7, yy, f"{p.no}", 8, weight="bold")
        s.text(xx + 12, yy, f"{p.name}, {p.mat}", 7.5)
    legend_dims(s, 212, y - 8)
    s.text(14, 14, "Beam line and aperture are vacuum. All parts are concentric with the beam axis.", 7.5, GREY)
    return s.fig


def sheet2(b, P, g):
    s = sheet(2, "Detail A: moderators, filters and aperture", "1:2.5")
    v = view(s, 52, 160, 2.5, zref=55, clip=(55, 126, 27))
    v.draw(P, 1.0); v.axis(53, 128.5)
    X, Y = v.X, v.Y
    s.text(X(55), 281, "Detail A: beam-axis components from z = 55 cm to the beam port", 11, weight="bold")
    s.text(X(55), 275, "The reflector and the lead shield continue beyond the dashed frame.", 8, GREY)
    bot = Y(-27)
    ra, rc, r6 = g["ra"], g["rc"], g["r6"]
    y1, y2 = bot - 8, bot - 17
    s.dim(X(g["z1"]), X(g["z2"]), y1, f"var_2 = {f(b.var_2)}", (Y(-r6), Y(-rc)), color=BLUE)
    s.dim(X(g["z2"]), X(g["z3"]), y1, f"var_3 = {f(b.var_3)}", (Y(-rc), Y(-ra)), color=BLUE, size=7.5)
    s.dim(X(g["z5"]), X(g["z6"]), y1, f"var_9 = {f(b.var_9)}", (Y(-ra), Y(-g["rbi"])), color=BLUE)
    s.dim(X(g["z1"]), X(g["z3"]), y2, f"cone length ({f(g['z3'] - g['z1'])})", (Y(-r6), Y(-ra)), color=GREY)
    s.leader((X((g["z3"] + g["z4"]) / 2), Y(4)), (X(85), Y(21)), f"6  B4C, var_4 = {f(b.var_4)}", color=BLUE)
    s.leader((X((g["z4"] + g["z5"]) / 2), Y(3)), (X(100.5), Y(11.5)), f"7  Pb, var_5 = {f(b.var_5)}", color=BLUE)
    s.dim(Y(-r6), Y(r6), X(g["z1"]) - 12, f"Ø 2 × var_6 = {f(2 * r6)}", None, True, BLUE, bg=tint("Al"))
    s.dim(Y(-rc), Y(rc), X(g["z2"]) - 5, f"Ø ({f(2 * rc)})", None, True, GREY, bg=tint("Al"))
    s.dim(Y(-ra), Y(ra), X(107), f"Ø {f(2 * ra)}", None, True)
    s.dim(Y(-g["rbi"]), Y(g["rbi"]), X(126) + 8, f"Ø {f(2 * g['rbi'])}", X(g["z6"]), True)
    for n, z, r in ((3, 58.5, 15), (4, 74, 6), (5, 92.7, 4), (8, 78, 24), (11, 116, 16)):
        s.balloon(X(z), Y(r), n)
    s.balloon(X(116), Y(10), 12, (X(116), Y(5.25)))
    # cone angle against a line parallel to the axis
    zc = 70; r_at = lambda z: r6 - (r6 - ra) * (z - g["z1"]) / (g["z3"] - g["z1"])
    s.line((X(zc), X(zc + 12)), (Y(r_at(zc)),) * 2, .4, GREY)
    from matplotlib.patches import Arc
    s.ax.add_patch(Arc((X(zc), Y(r_at(zc))), 74, 74, theta1=-g["half"], theta2=0, ec=GREY, lw=.5, zorder=6))
    s.text(X(zc + 9.8), Y(r_at(zc) - 2.4), f"({g['half']:.2f}°)", 8, GREY)
    # right-hand column
    x = 352
    s.text(x, 262, "Axial positions", 9, weight="bold")
    rows = [("z (cm)", "Plane")] + [(f"{z:.4f}", n) for z, n in (
        (g["zb"], "beam pipe inlet"), (g["zr"], "rear plate end"), (0, "target inlet"),
        (g["tt"], "target outlet"), (g["z1"], "moderator 1 / 2"), (g["z2"], "Al / LiF"),
        (g["z3"], "LiF / B4C"), (g["z4"], "B4C / Pb"), (g["z5"], "Pb / aperture"), (g["z6"], "beam port"))]
    yy = s.table(x, 258, [19, 39], rows, size=7.5, align=["right", "left"])
    s.text(x, yy - 9, "Cone (parts 4 and 5)", 9, weight="bold")
    for i, t in enumerate((f"Parts 4 and 5 share one", "straight cone.",
                           f"Half angle {g['half']:.3f}°", f"Apex at z = {f(g['apex'])}",
                           f"Ø {f(2 * r6)} at z = {f(g['z1'])}", f"Ø {f(2 * rc)} at z = {f(g['z2'])}",
                           f"Ø {f(2 * ra)} at z = {f(g['z3'])}")):
        s.text(x, yy - 16 - 5.4 * i, t, 8)
    return s.fig


def sheet3(b, P, g):
    s = sheet(3, "Details B and C: target and filter stack", "1:2 and 1:1")
    v = view(s, 94, 160, 2, clip=(-12, 13, 12))
    v.draw(P, 1.0); v.axis(-13.5, 14.5)
    X, Y = v.X, v.Y
    s.text(X(-12), 281, "Detail B: target and beam pipe, 1:2", 11, weight="bold")
    s.dim(Y(-b.beamline_bore), Y(b.beamline_bore), X(-6), f"bore Ø {f(2 * b.beamline_bore)}", None, True)
    s.dim(Y(-g["rp"]), Y(g["rp"]), X(-12) - 7, f"pipe Ø {f(2 * g['rp'])}", None, True)
    s.dim(Y(-g["rt"]), Y(g["rt"]), X(7), f"target Ø {f(2 * g['rt'])}", X(g["tt"]), True, bg=tint("Al"))
    s.dim(X(0), X(g["tt"]), Y(12) + 8, f"target thickness {f(g['tt'])}", Y(g["rt"]), out=1)
    s.text(X(0), Y(12) + 24, "z = 0 at the target inlet face", 8, RED, ha="center")
    s.line((X(0),) * 2, (Y(12) + 1, Y(12) + 21), .4, RED)
    for n, z, r, bz, br in ((1, -9, 6.3, -9, 10), (2, .25, -3, 3, -3), (3, 10, 8, 10, 8), (8, -3.5, 10, -3.5, 10)):
        s.balloon(X(bz), Y(br), n, None if (z, r) == (bz, br) else (X(z), Y(r)))
    for i, t in enumerate(("Target 2 sits in a pocket of moderator 1:",
                           f"Ø {f(2 * g['rt'])}, depth {f(g['tt'])}. The face is flush at z = 0.",
                           f"The proton beam is a uniform disc, Ø {f(2 * b.beam_radius)},",
                           f"{f(b.proton_energy)} MeV, {f(b.proton_current_mA)} mA.")):
        s.text(X(-12), Y(-12) - 10 - 5.6 * i, t, 8)
    v = view(s, 205, 160, 1, zref=86, clip=(86, 103.4, 9.2))
    v.draw(P, 1.0); v.axis(85.4, 104)
    X, Y = v.X, v.Y
    s.text(X(86), 281, "Detail C: filter stack, full size 1:1", 11, weight="bold")
    ra, rc = g["ra"], g["rc"]; bot = Y(-9.2)
    s.dim(X(g["z2"]), X(g["z3"]), bot - 9, f"var_3 = {f(b.var_3)}", (Y(-rc), Y(-ra)), color=BLUE)
    s.dim(X(g["z4"]), X(g["z5"]), bot - 9, f"var_5 = {f(b.var_5)}", (Y(-ra), Y(-ra)), color=BLUE)
    s.dim(X(g["z3"]), X(g["z4"]), bot - 19, f"var_4 = {f(b.var_4)}", Y(-ra), color=BLUE, out=1)
    s.dim(X(g["z2"]), X(g["z5"]), bot - 28, f"filter stack ({f(g['z5'] - g['z2'])})", (Y(-rc), Y(-ra)), color=GREY)
    s.dim(Y(-rc), Y(rc), X(g["z2"]) - 6, f"Ø ({f(2 * rc)})", None, True, GREY, bg=tint("Al"))
    s.dim(Y(-ra), Y(ra), X(98.2), f"Ø {f(2 * ra)}", None, True, bg=tint("Pb"))
    s.dim(Y(ra), Y(g["rbi"]), X(103.4) + 8, f"wall {f(b.aperture_wall)}", X(103.4), True, out=1)
    for n, z, r, bz, br in ((4, 87.4, 4, 87.4, 4), (5, 92.5, 3, 92.5, 3), (6, g["z3"] + .07, 3.8, 94.8, 7.4),
                            (7, 97.3, 3, 97.3, 3), (8, 97.5, 7.4, 97.5, 7.4), (11, 101.7, 7.4, 101.7, 7.4),
                            (12, 100.4, 5.25, 100.4, 3.6)):
        s.balloon(X(bz), Y(br), n, None if (z, r) == (bz, br) else (X(z), Y(r)))
    s.text(X(100.3), Y(-3), "vacuum", 8, GREY)
    s.text(14, 14, "Scales hold when printed on A3 at 100%.", 7.5, GREY)
    return s.fig


def sheet4(b, P, g):
    s = sheet(4, "Component drawings", "as marked")
    s.text(14, 281, "Each part on its own, in section", 11, weight="bold")
    s.text(110, 281, "The beam enters from the left. Sizes in cm.", 8, GREY)
    scales = {1: 10, 2: 4, 3: 20, 4: 10, 5: 5, 6: 4, 7: 4, 8: 30, 9: 30, 10: 30, 11: 30, 12: 10}
    cw, ch = 101, 79
    for p in P:
        i = p.no - 1
        x0, y0 = 8 + cw * (i % 4), 275 - ch * (i // 4)
        if i % 4: s.line((x0, x0), (y0, y0 - ch), .3, "#A9B3BF")
        s.line((8, W - 8), (y0, y0), .3, "#A9B3BF")
        s.balloon(x0 + 6, y0 - 6, p.no)
        s.text(x0 + 11.5, y0 - 5, p.name, 8.5, weight="bold")
        s.text(x0 + 11.5, y0 - 10, f"{p.mat}, scale 1:{scales[p.no]}", 7.5, GREY)
        k = 10 / scales[p.no]
        v = view(s, x0 + 50 - p.length * k / 2, y0 - 41, scales[p.no], zref=p.z0)
        v.draw([p]); v.axis(p.z0 - 4 / k, p.z1 + 4 / k)
        X, Y = v.X, v.Y; R = max(r for _, r in p.outer); L, Rr = X(p.z0), X(p.z1); bot = Y(-R)
        def D(lab, r, side, off, col=INK, zed=None):
            at = L - off if side == "l" else Rr + off
            e = X(zed) if zed is not None else (L if side == "l" else Rr)
            s.dim(Y(-r), Y(r), at, lab, e, True, col, 7.5)
        def Lg(lab, col=INK, a=p.z0, c=p.z1, off=8, out=0, ext=None):
            s.dim(X(a), X(c), bot - off, lab, bot if ext is None else ext, color=col, size=7.5, out=out)
        n = p.no
        if n == 1:
            D(f"Ø {f(2*g['rp'])}", g["rp"], "l", 7); D(f"Ø {f(2*b.beamline_bore)}", b.beamline_bore, "r", 9)
            Lg(f(p.length))
        elif n == 2:
            D(f"Ø {f(2*g['rt'])}", g["rt"], "l", 8); Lg(f(g["tt"]), out=1)
        elif n == 3:
            D(f"Ø {f(2*g['r6'])}", g["r6"], "r", 9, BLUE); D(f"Ø {f(2*g['rt'])}", g["rt"], "l", 7)
            Lg(f"var_1 = {f(b.var_1)}", BLUE)
            s.leader((X(.25), Y(3)), (X(6), Y(5)), f"pocket, {f(g['tt'])} deep", size=7.5)
        elif n == 4:
            D(f"Ø {f(2*g['r6'])}", g["r6"], "l", 8, BLUE); D(f"Ø ({f(2*g['rc'])})", g["rc"], "r", 9, GREY)
            Lg(f"var_2 = {f(b.var_2)}", BLUE, ext=(bot, Y(-g["rc"])))
        elif n == 5:
            D(f"Ø ({f(2*g['rc'])})", g["rc"], "l", 8, GREY); D(f"Ø {f(2*g['ra'])}", g["ra"], "r", 9)
            Lg(f"var_3 = {f(b.var_3)}", BLUE, ext=(bot, Y(-g["ra"])), out=1)
        elif n in (6, 7):
            D(f"Ø {f(2*g['ra'])}", g["ra"], "l", 8)
            Lg(f"var_{n-2} = {f(p.length)}", BLUE, out=1)
        elif n == 8:
            D(f"Ø ({f(2*g['rr'])})", g["rr"], "l", 16, GREY); D(f"Ø {f(2*g['rp'])}", g["rp"], "l", 7)
            D(f"Ø {f(2*g['ra'])}", g["ra"], "r", 9)
            zz = [g["zr"], 0, g["z1"], g["z3"], g["z5"]]
            for a, c, col in zip(zz, zz[1:], (GREY, BLUE, GREY, GREY)):
                t = f(c - a) if col == BLUE else f"({f(c - a)})"
                s.dim(X(a), X(c), bot - 6, t, bot, color=col, size=6, out=1 if c - a < 5 else 0)
            Lg(f"({f(p.length)})", GREY, off=13)
            s.text(X(28), Y(0) + 3, f"Ø {f(2*g['r6'])}", 7, BLUE, ha="center")
        elif n == 9:
            D(f"Ø ({f(2*g['ro'])})", g["ro"], "l", 8, GREY); D(f"Ø ({f(2*g['rr'])})", g["rr"], "r", 9, GREY)
            Lg(f"({f(p.length)})", GREY)
        elif n == 10:
            D(f"Ø ({f(2*g['ro'])})", g["ro"], "l", 9, GREY); D(f"Ø {f(2*g['rp'])}", g["rp"], "r", 9)
            Lg(f"var_8 = {f(b.var_8)}", BLUE, out=1)
        elif n == 11:
            D(f"Ø ({f(2*g['ro'])})", g["ro"], "l", 9, GREY); D(f"Ø {f(2*g['rbi'])}", g["rbi"], "r", 9)
            Lg(f"var_9 = {f(b.var_9)}", BLUE, out=1)
        elif n == 12:
            D(f"Ø {f(2*g['rbi'])}", g["rbi"], "l", 7); D(f"Ø {f(2*g['ra'])}", g["ra"], "r", 9)
            Lg(f"var_9 = {f(b.var_9)}", BLUE)
    s.line((8, W - 8), (275 - 3 * ch,) * 2, .3, "#A9B3BF")
    s.text(14, 22, "Parts 9, 10 and 11 are one lead region in the simulation.", 7.5, GREY)
    s.text(14, 16.5, "The split into three pieces is a drawing choice.", 7.5, GREY)
    return s.fig


def parts_rows(b, P, g):
    out = []
    for p in P:
        ro0, ro1 = p.outer[0][1], p.outer[-1][1]
        od = f(2 * ro0) if abs(ro0 - ro1) < 1e-9 else f"{f(2 * ro0)} to {f(2 * ro1)}"
        idd = {1: f(2 * b.beamline_bore), 3: f"pocket {f(2 * g['rt'])}", 8: "stepped, sheet 4"}.get(
            p.no, f(2 * p.inner[0][1]) if p.inner else "solid")
        out.append((p.no, p.name, p.mat, f"{BSA_MATERIALS[p.mat].density:g}", od, idd, f(p.length),
                    f"{p.z0:.4f}", f"{p.z1:.4f}", p.volume, p.mass))
    return out


def sheet5(b, P, g):
    s = sheet(5, "Parts list, materials and notes", "none")
    s.text(14, 281, "Parts list", 11, weight="bold")
    rows = [("No.", "Part", "Material", "g/cm³", "Outer Ø (cm)", "Inner Ø (cm)", "Length (cm)",
             "z from (cm)", "z to (cm)", "Volume (cm³)", "Mass (kg)")]
    rr = parts_rows(b, P, g)
    fm = lambda m: f"{m:,.0f}" if m >= 100 else (f"{m:.1f}" if m >= 10 else f"{m:.3f}")
    rows += [tuple(map(str, r[:9])) + (f"{r[9]:,.1f}", fm(r[10])) for r in rr]
    rows.append(("", "Total") + ("",) * 7 + (f"{sum(r[9] for r in rr):,.0f}", f"{sum(r[10] for r in rr):,.0f}"))
    al = ["right", "left", "left"] + ["right"] * 8
    y = s.table(14, 277, [11, 56, 20, 18, 42, 38, 30, 30, 30, 34, 28], rows, 5.9, 7.5, al)
    y -= 8
    s.text(14, y, "Materials in the simulation", 9, weight="bold")
    comp = {"Al": "aluminum", "Be": "beryllium", "LiF": "lithium fluoride, natural Li (not enriched)",
            "B4C": "boron carbide, natural B (not enriched)", "Pb": "lead", "PbF2": "lead fluoride",
            "Bi": "bismuth"}
    mr = [("Material", "Density", "Composition by mass")]
    for m, d in comp.items():
        M = BSA_MATERIALS[m]
        c = "" if len(M.composition) == 1 else ": " + ", ".join(f"{e} {100 * w:.2f}%" for e, w in M.composition)
        mr.append((m, f"{M.density:g}", d + c))
    y2 = s.table(14, y - 4, [20, 18, 108], mr, 5.6, 7.5, ["left", "right", "left"])
    s.text(14, y2 - 8, "Beam reported for R-0223, to check a copy against", 9, weight="bold")
    s.table(14, y2 - 12, [92, 54], [
        ("Quantity at the beam port", "Study, 10⁸ histories"),
        ("epithermal flux φ_epi", "7.03 × 10⁸ /cm²/s"), ("thermal / epithermal flux", "0.0307"),
        ("epithermal current / flux", "0.671"), ("fast-neutron dose / φ_epi  (note 5)", "4.93 × 10⁻¹³ Gy cm²"),
        ("gamma dose / φ_epi", "3.97 × 10⁻¹⁴ Gy cm²")], 5.6, 7.5)
    x = 172
    s.text(x, y, "Notes", 9, weight="bold")
    notes = [
        (INK, f"1. var_7 = {f(b.var_7)} is a radial margin added to var_6. The reflector radius is var_6 + var_7 = {f(g['rr'])},\n"
              f"    and the shield radius is var_6 + var_7 + var_8 = {f(g['ro'])}."),
        (INK, "2. Sizes come from the simulation model. Blue values are the optimizer's output (Table S1). They are not\n"
              "    manufacturing tolerances, and no tolerance study has been made."),
        (INK, "3. Fixed sizes (beam pipe, target, aperture radius and wall) come from the study's PHITS input, not Table S1."),
        (INK, "4. Not in the model, so not drawn: target cooling, vacuum window, joints, gaps, supports, alloy grades.\n"
              "    A builder must design these and simulate the result again."),
        (INK, "5. phitskit uses a larger tissue kerma constant (1.535e-11, study 9.668e-12), so its fast-neutron dose\n"
              "    is expected to be about 1.59 times the study's value for the same geometry."),
        (INK, "6. Masses are calculated from the drawn volumes and the densities listed here."),
        (INK, "7. To adapt the design, change any var or fixed size in phitskit and simulate again:\n"
              "        bsa = pk.r_0223_bsa(var_1=59.68, var_6=24.15)\n"
              "        bsa.model().csg_check()          # gaps and overlaps\n"
              "        res = pk.simulate_bsa(bsa)       # needs PHITS"),
        (INK, "8. Baseline layout: I. M. Ardana, Y. Sardjono, Tri Dasa Mega 19(3) (2017) 121."),
    ]
    yy = y - 6
    for c, t in notes:
        s.ax.text(x, yy, t, fontsize=8, color=c, va="top", linespacing=1.45)
        yy -= 4.15 * (t.count("\n") + 1) + 2.6
    return s.fig


def main(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    b = pk.load_bsa("R-0223")
    P, g = build(b)
    with PdfPages(out / "R-0223_blueprint.pdf") as pdf:
        for i, fn in enumerate((sheet1, sheet2, sheet3, sheet4, sheet5), 1):
            fig = fn(b, P, g)
            pdf.savefig(fig); fig.savefig(out / f"R-0223_sheet_{i}.png", dpi=150); plt.close(fig)
    with open(out / "R-0223_parts.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["no", "part", "material", "density_g_cm3", "outer_diameter_cm", "inner_diameter_cm",
                    "length_cm", "z_from_cm", "z_to_cm", "volume_cm3", "mass_kg"])
        w.writerows([r[:9] + (round(r[9], 3), round(r[10], 4)) for r in parts_rows(b, P, g)])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "blueprint")
