"""A dose report of a BNCT run, with the items that BNCT dosimetry papers and the IAEA ask for.

:meth:`phitskit.bnct_dose_result.report` writes, in Markdown:

1. **Set-up**: phantom and its tissue data set, beam shaping assembly, proton energy, current
   and charge (mA min), aperture, beam port, direction (angle, tilt), irradiation time.
2. **Boron and weighting**: blood 10B, tumor-to-blood and tissue ratios, CBE and RBE factors,
   and the dose unit with its factors, e.g. ``Gy (IsoE; RBE_H = 3.2, ..., CBE = 3.8)``
   (IAEA 2023, section 12.6.1).
3. **Tumor**: D98, D50, D2 (ICRU 83 level 2), D90, minimum, mean and maximum of the GTV, CTV
   and PTV, and their absorbed dose components.
4. **Organs at risk**: peak (max, D0.1cc, D1cc), D2, D50 and mean of the organs with the
   highest doses (organ dose mesh), or their mean doses.
5. **Normal-tissue limits**: the dose-limiting organ and the limits exceeded or near.
6. **Absorbed dose components** D_B, D_N, D_H and D_gamma (and D_other with
   ``include_other``) of those organs, in Gy.
7. **Calculation**: Monte Carlo code and version, nuclear data, physics, histories, mesh
   sizes, statistical errors, run time.
8. **Uncertainty**: what is included (statistics) and what is not.

Sources: IAEA, *Advances in Boron Neutron Capture Therapy* (Vienna, 2023), sections 11.3 and
12.6; ICRU Report 83 (2010).
"""
from __future__ import annotations

import math

__all__ = ["bnct_report"]

_COMPONENT_HEADS = {"boron": "D_B", "nitrogen": "D_N", "hydrogen": "D_H", "other": "D_other",
                    "photon": "D_gamma"}


def _fmt(v, digits=3):
    if v is None:
        return "-"
    if isinstance(v, str):
        return v
    try:
        if math.isnan(v):
            return "-"
    except TypeError:
        return str(v)
    if v == 0:
        return "0"
    a = abs(v)
    if a >= 1e4 or a < 1e-3:
        return f"{v:.{digits - 1}e}"
    return f"{v:.{digits}g}"


def _table(rows, cols, heads=None):
    heads = heads or cols
    out = ["| " + " | ".join(heads) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for r in rows:
        out.append("| " + " | ".join(_fmt(r.get(c)) for c in cols) + " |")
    return "\n".join(out)


def bnct_report(result, protocol, minutes=None, n_organs: int = 10, sets=("bnct", "tg101"),
                peak: str = "max", limits=None) -> str:
    """Markdown dose report of a :class:`phitskit.bnct_dose_result` (see the module docs).

    ``minutes`` = irradiation time; None uses the time at which the first normal-tissue limit
    of ``sets`` is reached (the dose-limiting organ), or reports dose rates if no limit applies.
    ``limits`` replaces the bundled limits (:data:`phitskit.TOLERANCE_LIMITS`), as in
    :func:`phitskit.check_tolerance`.
    """
    res, p = result, protocol
    meta = dict(getattr(res, "meta", {}) or {})
    om = getattr(res, "organ_mesh", None)
    has_mesh = om is not None and bool(om.dose)
    limiting = None
    if minutes is None:
        try:
            minutes, limiting = res.max_irradiation_time(p, sets=sets, limits=limits, peak=peak)
            if not math.isfinite(minutes):
                minutes, limiting = None, None
        except ValueError:
            minutes = None
    per = minutes is None
    u = "GyEq_per_min" if per else "GyEq"
    unit = "Gy (IsoE)/min" if per else "Gy (IsoE)"
    L = ["# BNCT dose report", ""]
    if res.target is not None:
        L.append(f"Tumor dose unit: {p.isoe_label(tumor=True)}.  ")
    L += [f"Normal-tissue dose unit: {p.isoe_label()} (organ-specific CBE below).", ""]

    # 1. set-up
    L += ["## 1. Irradiation set-up", ""]
    cur = res.current_mA
    rows = [("Phantom", f"{res.phantom_label or res.sex}: {meta.get('phantom_data', '-')}"),
            ("Beam shaping assembly", f"{res.label} ({meta.get('bsa') or '-'})"),
            ("Proton energy", f"{_fmt(meta.get('proton_energy_MeV'))} MeV"),
            ("Proton current", f"{cur:g} mA"),
            ("Beam aperture diameter", f"{_fmt(meta.get('aperture_diameter_cm'))} cm"),
            ("Beam source", {"dump": "phase-space dump at the BSA face",
                             "spectrum": "parallel disc beam with the port spectra"}.get(
                                 res.source_kind, res.source_kind)),
            ("Beam port center", f"{tuple(round(float(x), 2) for x in res.position)} cm"),
            ("Direction", (f"angle {res.angle:g} deg, tilt {res.tilt or 0:g} deg"
                           if res.angle is not None else str(res.direction)))]
    if per:
        rows.append(("Irradiation time", "not set: doses are rates per minute"))
    else:
        why = (f" (first limit reached: {limiting['organ']} {limiting['metric']} "
               f"{limiting['limit_GyEq']:g} Gy (IsoE), {limiting['source']})"
               if limiting is not None else "")
        rows += [("Irradiation time", f"{minutes:.4g} min{why}"),
                 ("Proton charge", f"{cur * minutes:.4g} mA min")]
    L += ["| Item | Value |", "|---|---|"] + [f"| {a} | {b} |" for a, b in rows] + [""]

    heads = [_COMPONENT_HEADS[c] for c in res.counted_components]

    # 2. boron and weighting
    L += ["## 2. Boron and biological weighting", "", p.describe(), "",
          "The neutron dose to other nuclei (O, C, P, Ca ...), D_other, is "
          + (f"included with the RBE of hydrogen, {p.rbe_hydrogen:g}." if res.include_other else
             "not included (nearly negligible; `include_other=True` adds it)."), ""]

    # 3. tumor
    if res.target is not None and res.tumor_dose:
        t = res.target
        L += ["## 3. Tumor", "",
              f"Sphere '{t.name}' at {tuple(round(c, 2) for c in t.center)} cm: GTV radius "
              f"{t.gtv_radius:g} cm, CTV margin {t.ctv_margin:g} cm, PTV margin "
              f"{t.ptv_margin:g} cm. Weighted dose in {unit}, absorbed components in "
              f"Gy{'/min' if per else ''} (boron at the tumor concentration).", ""]
        tt = res.target_table(p, minutes).to_dict("records")
        cols = ["volume", f"D98_{u}", f"D90_{u}", f"D50_{u}", f"D2_{u}", f"min_{u}",
                f"mean_{u}", f"max_{u}", "mean_rel_err_%", "in_body"]
        L += [_table(tt, cols, ["Volume", "D98", "D90", "D50", "D2", "Min", "Mean", "Max",
                                "Mean rel. err (%)", "Part in body"]), ""]
        cu = "Gy_per_min" if per else "Gy"
        L += [_table(tt, ["volume"] + [f"{c}_{cu}" for c in res.counted_components],
                     ["Volume"] + heads), ""]
    else:
        L += ["## 3. Tumor", "", "No tumor in this run.", ""]

    # 4. organs at risk
    L += ["## 4. Organs at risk", ""]
    mean_tab = res.table(p, minutes)
    mean_col = "weighted_GyEq_per_min" if per else "weighted_GyEq"
    mean_of = dict(zip(mean_tab["organ_id"], mean_tab[mean_col]))
    if has_mesh:
        dv = res.organ_dvh_table(p, minutes, min_volume=0.05).head(n_organs).to_dict("records")
        for r in dv:
            r["organ_mean"] = mean_of.get(r["organ_id"])
        L += [f"Organ dose mesh: {om.resolution:g} cm bins. Max = highest bin; D0.1cc and D1cc "
              "= lowest dose in the hottest 0.1 and 1 cm³; Mean = whole organ (region tally); "
              f"Coverage = part of the organ inside the mesh. Weighted doses in {unit}.", "",
              _table(dv, ["organ", f"max_{u}", "max_rel_err_%", f"D0.1cc_{u}", f"D1cc_{u}",
                          f"D2_{u}", f"D50_{u}", "organ_mean", "coverage"],
                     ["Organ", "Max", "Max rel. err (%)", "D0.1cc", "D1cc", "D2", "D50", "Mean",
                      "Coverage"]), ""]
    else:
        L += ["This run has no organ dose mesh: organ means only (peaks are higher).", ""]
        top = mean_tab.head(n_organs).to_dict("records")
        L += [_table(top, ["organ", mean_col, "weighted_rel_err_%"],
                     ["Organ", f"Mean ({unit})", "Rel. err (%)"]), ""]

    # 5. limits
    L += ["## 5. Normal-tissue limits", ""]
    chk = res.tolerance_check(p, minutes, sets=sets, limits=limits, peak=peak)
    if len(chk):
        rows = chk.head(8).to_dict("records")
        L += [_table(rows, ["organ", "metric", "basis", "dose_GyEq", "limit_GyEq", "ratio",
                            "status", "source"],
                     ["Limit", "Metric", "Dose from", f"Dose ({unit})", "Limit (Gy (IsoE))",
                      "Ratio", "Status", "Source"]), ""]
    else:
        L += ["No limit of the chosen sets matches an organ of this phantom.", ""]

    # 6. components
    cu = "Gy_per_min" if per else "Gy"
    ids = ([r["organ_id"] for r in dv] if has_mesh else list(mean_tab["organ_id"][:n_organs]))
    comp = mean_tab[mean_tab["organ_id"].isin(ids)].to_dict("records")
    L += ["## 6. Absorbed dose components (organ means)", "",
          f"Gy{'/min' if per else ''}; boron at each organ's concentration.", "",
          _table(comp, ["organ", "boron_ppm"] + [f"{c}_{cu}" for c in res.counted_components]
                 + [f"total_{cu}"], ["Organ", "10B (ppm)"] + heads + ["Total"]), ""]

    # 7. calculation
    hist = meta.get("source_protons")
    cas = (f"{meta.get('maxcas', 0) * meta.get('maxbch', 0):,} histories "
           f"({meta.get('maxcas')} x {meta.get('maxbch')} batches)")
    if hist:
        cas += f" from a dump of {hist:,} source protons"
    rows = [("Monte Carlo code", f"PHITS {meta.get('phits_version') or '(version not found)'}"),
            ("Nuclear data", meta.get("nuclear_data") or "as configured in PHITS"),
            ("Physics", meta.get("physics", "-")),
            ("Histories", cas),
            ("Boron reference", (
                f"{_fmt(meta.get('boron_ref_ppm'))} ppm 10B in every organ "
                "material, scaled to the protocol afterwards"
                if meta.get("boron_method", "scaled") == "scaled" else
                "explicit: real 10B concentration in every organ material"
                + (f" and {_fmt(res.boron.tumor_ppm)} ppm in the GTV" if res.boron is not None
                   and res.boron.tumor is not None else ""))),
            ("Dose map", f"plane {meta.get('map_plane')}, {_fmt(meta.get('map_resolution'))} cm"),
            ("Tumor mesh", f"{_fmt(meta.get('tumor_resolution'))} cm"),
            ("Organ dose mesh", f"{_fmt(meta.get('organ_mesh_resolution'))} cm"),
            ("Run time", f"{_fmt(meta.get('seconds'))} s"),
            ("Run folder", str(res.folder) if res.folder else "-")]
    L += ["## 7. Calculation", "", "| Item | Value |", "|---|---|"]
    L += [f"| {a} | {b} |" for a, b in rows] + [""]

    # 8. uncertainty
    L += ["## 8. Uncertainty", "",
          "The relative errors above are the Monte Carlo statistical errors (1 sigma) only. Not "
          "included: nuclear data and beam model (the IAEA quotes about 7 % (1 sigma) for the "
          "total delivered dose, without boron), the 10B concentration and its tumor-to-blood "
          "ratio, the RBE and CBE factors, set-up and the phantom's anatomy versus a patient. "
          "For research and teaching, not for clinical decisions.", ""]
    return "\n".join(L)
