"""Normal-tissue dose limits and a tolerance check for BNCT organ doses.

BNCT is given in one session, so the weighted (photon isoeffective) dose of an organ, in Gy-Eq
or Gy (IsoE), is compared with **single-fraction** limits. Four sets of limits are bundled:

=================  =================================================================================
``"bnct"``         Limits used in BNCT clinics and trials: normal brain (IAEA 2023), oral mucosa
                   (JHN002 trial, accelerator BNCT with borofalan) and scalp skin (JG002 trial).
``"tg101"``        Single-fraction limits for stereotactic radiotherapy (AAPM TG-101, 2010): point
                   doses for serial organs (spinal cord, oesophagus, bowel ...).
``"conventional"`` Limits for conventional 2 Gy fractions (QUANTEC 2010, Emami 1991, the Italian
                   AIRO head-and-neck guideline 2014, thyroid review 2022), given as EQD2 and
                   converted to an isoeffective single dose with the linear-quadratic model.
``"icrp118"``      Thresholds of tissue reactions after an acute exposure (ICRP 103 and 118):
                   lens, gonads and red bone marrow. Relevant for organs far from the beam.
=================  =================================================================================

>>> import phitskit as pk
>>> pk.tolerance_table()                           # every limit, its effect and source
>>> chk = res.tolerance_check(proto, minutes=45)   # res: a bnct_dose_result
>>> chk[chk.status == "exceeded"]                  # organs over a limit and the effect expected
>>> print(res.tolerance_report(proto, minutes=45))
>>> res.max_irradiation_time(proto)                # minutes until the first BNCT/TG-101 limit

Limitations
-----------
* A ``max`` limit (point or small-volume dose) is compared with the organ's **peak** dose from
  the organ dose mesh of the run (:meth:`phitskit.bnct_dose_result.organ_peak`; highest 0.5 cm
  bin by default, ``peak="D0.1cc"`` etc. for a volume metric), column ``basis``. Organs outside
  the mesh, and runs without one, fall back to the organ **mean**, a lower bound of the peak:
  ``exceeded`` is then certain, but ``ok`` does not prove that the peak is below the limit
  (status ``ok (mean only)``). In BNCT the peak of skin, mucosa and brain near the beam is
  often 2-3 times the organ mean.
* The linear-quadratic conversion of fractionated limits to one fraction is uncertain above
  about 8-10 Gy per fraction; the ``tg101`` and ``bnct`` limits are measured single-session data
  and take priority where they exist.
* Limits are for photon-isoeffective doses. The BNCT weighted dose uses fixed RBE and CBE
  factors (:class:`phitskit.bnct_protocol`), which carry their own uncertainty.
* Not for clinical decisions: the values are for research and teaching.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, replace

__all__ = ["tolerance_limit", "TOLERANCE_LIMITS", "TOLERANCE_SOURCES", "TOLERANCE_SETS",
           "tolerance_table", "eqd2", "single_fraction_dose", "check_tolerance",
           "tolerance_report", "max_irradiation_time"]

TOLERANCE_SETS = ("bnct", "tg101", "conventional", "icrp118")

TOLERANCE_SOURCES = {
    "IAEA2023": "IAEA, Advances in Boron Neutron Capture Therapy (Vienna, 2023), sections 11.3 "
                "and 14 (normal brain max 10-12 Gy (IsoE); first-line: max 8-15, mean 2-6 Gy (W) "
                "without grade 3-4 toxicity; mucosa max 10-12 Gy (W)).",
    "JHN002": "Hirose K. et al., Boron neutron capture therapy using cyclotron-based epithermal "
              "neutron source and borofalan (10B) for recurrent or locally advanced head and neck "
              "cancer (JHN002), Radiother. Oncol. 155 (2021) 182; adverse events: Hirose K. et "
              "al., J. Radiat. Res. 63 (2022) 393. Mucosa max 12 Gy-Eq prescribed.",
    "JG002": "Kawabata S. et al., Accelerator-based BNCT for patients with recurrent "
             "glioblastoma: a multicenter phase II study, Neuro-Oncol. Adv. 3 (2021) vdab067. "
             "Scalp skin max 8.5 Gy-Eq (from the phase I trial); median max normal brain "
             "10.9 Gy-Eq.",
    "TG101": "Benedict S.H. et al., Stereotactic body radiation therapy: the report of AAPM "
             "Task Group 101, Med. Phys. 37 (2010) 4078, table III (1 fraction).",
    "QUANTEC": "Marks L.B. et al., Use of normal tissue complication probability models in the "
               "clinic (QUANTEC), Int. J. Radiat. Oncol. Biol. Phys. 76 (2010) S10, table 1.",
    "Emami1991": "Emami B. et al., Tolerance of normal tissue to therapeutic irradiation, Int. J. "
                 "Radiat. Oncol. Biol. Phys. 21 (1991) 109 (TD5/5, whole organ).",
    "AIRO2014": "Merlotti A. et al., Technical guidelines for head and neck cancer IMRT on behalf "
                "of the Italian Association of Radiation Oncology, Radiat. Oncol. 9 (2014) 264, "
                "table 2.",
    "Chow2022": "Chow J.C.H. et al., Dose-volume predictors of post-radiation primary "
                "hypothyroidism in head and neck cancer: a systematic review, Clin. Transl. "
                "Radiat. Oncol. 33 (2022) 83 (Dmean < 40 Gy).",
    "ICRP118": "ICRP Publication 118, ICRP statement on tissue reactions, Ann. ICRP 41 (2012); "
               "ICRP Publication 103, annex A, table A.3.1 (thresholds for ~1 % incidence after "
               "an acute exposure).",
}


@dataclass(frozen=True)
class tolerance_limit:
    """One normal-tissue dose limit.

    Parameters
    ----------
    organ : str
        Name shown in the tables, e.g. ``"oral_mucosa"``.
    match : str
        Regular expression searched in the (lowercase) organ names of the phantom; every matching
        organ counts, e.g. ``r"parotid"`` matches both parotid glands.
    value : float
        The limit as published: single-session Gy (IsoE) when ``fractionation="single"``, EQD2 in
        Gy (2 Gy fractions) when ``"eqd2"``.
    metric : str
        ``"max"`` (point or small-volume maximum) or ``"mean"`` (mean dose of the organ).
    effect : str
        What happens when the limit is exceeded.
    endpoint : str
        The clinical endpoint and its rate at the limit, as reported by the source.
    source : str
        Key of :data:`TOLERANCE_SOURCES` (or any text).
    set : str
        ``"bnct"``, ``"tg101"``, ``"conventional"``, ``"icrp118"`` or your own label.
    fractionation : str
        ``"single"`` or ``"eqd2"``.
    alpha_beta : float
        alpha/beta ratio [Gy] for the linear-quadratic conversion (``"eqd2"`` limits) and for the
        EQD2 column of :func:`check_tolerance`.
    exclude : str
        Regular expression of organ names to leave out (e.g. contents of hollow organs).
    """

    organ: str
    match: str
    value: float
    metric: str = "max"
    effect: str = ""
    endpoint: str = ""
    source: str = ""
    set: str = "custom"
    fractionation: str = "single"
    alpha_beta: float = 3.0
    exclude: str = r"content|air"

    def __post_init__(self):
        if self.metric not in ("max", "mean"):
            raise ValueError("metric must be 'max' or 'mean'")
        if self.fractionation not in ("single", "eqd2"):
            raise ValueError("fractionation must be 'single' or 'eqd2'")
        if self.value <= 0 or self.alpha_beta <= 0:
            raise ValueError("value and alpha_beta must be positive")

    @property
    def single_dose(self) -> float:
        """The limit as a single-session photon-isoeffective dose [Gy-Eq]."""
        if self.fractionation == "single":
            return float(self.value)
        return single_fraction_dose(self.value, self.alpha_beta)

    def organs(self, organs) -> list:
        """The :class:`phitskit.organ` objects of ``organs`` (a dict or list) this limit covers."""
        vals = organs.values() if isinstance(organs, dict) else organs
        inc, exc = re.compile(self.match, re.I), re.compile(self.exclude, re.I) if self.exclude else None
        return [o for o in vals if inc.search(o.name) and not (exc and exc.search(o.name))]


def eqd2(dose: float, alpha_beta: float, n: int = 1) -> float:
    """Equivalent dose in 2 Gy fractions of ``dose`` given in ``n`` equal fractions."""
    d = dose / n
    return dose * (d + alpha_beta) / (2.0 + alpha_beta)


def single_fraction_dose(eqd2_value: float, alpha_beta: float) -> float:
    """Single dose with the same EQD2 (linear-quadratic model): the root of
    ``D (D + a/b) = EQD2 (2 + a/b)``."""
    ab = alpha_beta
    return (-ab + math.sqrt(ab * ab + 4.0 * eqd2_value * (2.0 + ab))) / 2.0


def _L(*a, **k):
    return tolerance_limit(*a, **k)


_CONT = r"content|air|blood"
TOLERANCE_LIMITS: list[tolerance_limit] = [
    # ---- BNCT clinical (single session, Gy-Eq)
    _L("brain", r"^brain$|^brain_|_brain$", 12.0, "max",
       "Symptomatic brain radiation necrosis and brain edema (headache, seizures, neurological "
       "deficits; treated with steroids or bevacizumab).",
       "Normal-brain peak 10-12 Gy (IsoE) used in BNCT; brain edema in 48 % (grade 3: 11 %) "
       "of JG002 patients at median peak 10.9 Gy-Eq (re-irradiated brain).",
       "IAEA2023", "bnct"),
    _L("brain", r"^brain$|^brain_|_brain$", 6.0, "mean",
       "Brain radiation necrosis, edema and late cognitive decline.",
       "Mean normal-brain dose 2-6 Gy (W) without grade 3-4 toxicity (first-line BNCT).",
       "IAEA2023", "bnct"),
    _L("oral_mucosa", r"oral_mucosa|mucosa", 12.0, "max",
       "Oral mucositis (pain, dysphagia, weight loss); also dysgeusia and dry mouth. Usually heals "
       "within about 3-4 weeks.",
       "Prescribed mucosa peak 12 Gy-Eq: mucositis grade 1-2 in 57 %, grade 3 in 5 % (JHN002); "
       "10-12 Gy (W) in other BNCT trials.",
       "JHN002", "bnct"),
    _L("skin", r"^skin", 8.5, "max",
       "Alopecia (hair loss, recovers in about 5 months), radiation dermatitis (erythema, "
       "desquamation); ulceration at much higher doses.",
       "Scalp peak 8.5 Gy-Eq in JG002 (from the phase I trial): alopecia in 67 %, no grade 3-4 "
       "skin reactions.",
       "JG002", "bnct"),
    # ---- AAPM TG-101, one fraction, point maxima
    _L("spinal_cord", r"spinal_cord|spine_cord|cord", 14.0, "max",
       "Radiation myelitis (paralysis, sensory loss); irreversible.", "Grade 3+ myelitis.",
       "TG101", "tg101", exclude=_CONT),
    _L("brainstem", r"brain_?stem", 15.0, "max",
       "Cranial neuropathy, brainstem necrosis.", "Grade 3+ cranial neuropathy.", "TG101", "tg101"),
    _L("optic_pathway", r"optic|chiasm", 10.0, "max",
       "Optic neuritis, optic neuropathy (vision loss).", "Grade 3+ neuritis.", "TG101", "tg101"),
    _L("cochlea", r"cochlea|inner_ear", 9.0, "max",
       "Sensorineural hearing loss.", "Grade 3+ hearing loss.", "TG101", "tg101"),
    _L("oesophagus", r"oesophag|esophag", 15.4, "max",
       "Esophageal stenosis or fistula; acute esophagitis (dysphagia).",
       "Grade 3+ stenosis / fistula.", "TG101", "tg101"),
    _L("trachea", r"trachea", 20.2, "max", "Tracheal stenosis or fistula.",
       "Grade 3+ stenosis / fistula.", "TG101", "tg101"),
    _L("bronchi", r"bronch|^bb", 13.3, "max", "Bronchial stenosis, atelectasis.",
       "Grade 3+ stenosis / atelectasis.", "TG101", "tg101"),
    _L("heart", r"heart|ventricle|atrium", 22.0, "max", "Pericarditis.",
       "Grade 3+ pericarditis.", "TG101", "tg101", exclude=_CONT),
    _L("skin", r"^skin", 26.0, "max", "Skin ulceration.", "Grade 3+ ulceration.",
       "TG101", "tg101"),
    _L("stomach", r"stomach", 12.4, "max", "Gastric ulceration.", "Grade 3+ ulceration.",
       "TG101", "tg101"),
    _L("small_intestine", r"small_intestine|duoden|jejun|ileum", 15.4, "max",
       "Enteritis, bowel obstruction.", "Grade 3+ enteritis / obstruction.", "TG101", "tg101"),
    _L("colon", r"colon", 18.4, "max", "Colitis, fistula.", "Grade 3+ colitis / fistula.",
       "TG101", "tg101"),
    _L("rectum", r"rectum", 18.4, "max", "Proctitis, fistula.", "Grade 3+ proctitis / fistula.",
       "TG101", "tg101"),
    _L("urinary_bladder", r"bladder(?!.*gall)|urinary_bladder", 18.4, "max",
       "Cystitis, fistula.", "Grade 3+ cystitis / fistula.", "TG101", "tg101",
       exclude=r"content|gall"),
    # ---- conventional fractionation (EQD2), converted with the LQ model
    _L("brain", r"^brain$|^brain_|_brain$", 60.0, "max",
       "Symptomatic brain necrosis.", "Dmax(1 cc) 60 Gy; TD5/5 1/3 volume 60 Gy.",
       "AIRO2014", "conventional", "eqd2", 2.0),
    _L("spinal_cord", r"spinal_cord|cord", 50.0, "max",
       "Radiation myelopathy.", "Dmax 50 Gy: myelopathy 0.2 %.", "QUANTEC", "conventional",
       "eqd2", 2.0, exclude=_CONT),
    _L("brainstem", r"brain_?stem", 54.0, "max", "Permanent cranial neuropathy or necrosis.",
       "Dmax 54 Gy: < 5 %.", "QUANTEC", "conventional", "eqd2", 2.0),
    _L("optic_pathway", r"optic|chiasm", 55.0, "max", "Optic neuropathy (blindness).",
       "Dmax 55 Gy: < 3 %.", "QUANTEC", "conventional", "eqd2", 2.0),
    _L("cochlea", r"cochlea|inner_ear", 45.0, "mean", "Sensorineural hearing loss.",
       "Mean 45 Gy: < 30 %.", "QUANTEC", "conventional", "eqd2", 3.0),
    _L("eye (retina)", r"eye_bulb|eyeball|retina|^eye$|^eyes?_(left|right)$", 54.0, "max",
       "Radiation retinopathy (loss of vision).", "Retina Dmax(0.1 cc) 54 Gy.", "AIRO2014",
       "conventional", "eqd2", 3.0, exclude=r"lens|content"),
    _L("lens", r"lens", 10.0, "max", "Cataract needing surgery.", "TD5/5 10 Gy.",
       "Emami1991", "conventional", "eqd2", 1.2),
    _L("parotid", r"parotid", 25.0, "mean",
       "Xerostomia (dry mouth: long-term loss of saliva, dental caries, difficulty eating); "
       "acute parotitis in BNCT.", "Mean 25 Gy (both glands): saliva < 25 % of baseline in < 20 %.",
       "QUANTEC", "conventional", "eqd2", 3.0),
    _L("submandibular", r"submaxillary|submandibular|sublingual", 35.0, "mean",
       "Xerostomia, submandibular sialadenitis.", "Mean < 35 Gy.", "AIRO2014", "conventional",
       "eqd2", 3.0),
    _L("thyroid", r"thyroid", 40.0, "mean", "Hypothyroidism (months to years later).",
       "Mean < 40 Gy, V50 < 50 %.", "Chow2022", "conventional", "eqd2", 3.0),
    _L("pituitary", r"pituitary", 50.0, "max",
       "Hypopituitarism (growth hormone, gonadotropin, ACTH, TSH deficiency); "
       "hyperprolactinaemia.", "Dmax < 50 Gy.", "AIRO2014", "conventional", "eqd2", 2.0),
    _L("mandible", r"mandible", 70.0, "max", "Osteoradionecrosis of the jaw.",
       "Dmax(1 cc) 70-73.5 Gy.", "AIRO2014", "conventional", "eqd2", 3.0),
    _L("larynx", r"larynx", 44.0, "mean", "Laryngeal edema, dysphonia, aspiration.",
       "Mean < 44 Gy.", "QUANTEC", "conventional", "eqd2", 3.0),
    _L("oesophagus", r"oesophag|esophag", 34.0, "mean", "Acute esophagitis (grade 3+).",
       "Mean < 34 Gy: 5-20 %.", "QUANTEC", "conventional", "eqd2", 10.0),
    _L("lungs", r"lung", 20.0, "mean", "Symptomatic radiation pneumonitis.",
       "Mean 20 Gy: ~20 %.", "QUANTEC", "conventional", "eqd2", 3.0, exclude=_CONT),
    _L("heart", r"heart|ventricle|atrium", 26.0, "mean", "Pericarditis.", "Mean < 26 Gy: < 15 %.",
       "QUANTEC", "conventional", "eqd2", 3.0, exclude=_CONT),
    _L("liver", r"liver", 30.0, "mean", "Radiation-induced liver disease.",
       "Mean < 30-32 Gy: < 5 %.", "QUANTEC", "conventional", "eqd2", 2.0),
    _L("kidneys", r"kidney", 18.0, "mean", "Renal dysfunction.",
       "Bilateral mean < 15-18 Gy: < 5 %.", "QUANTEC", "conventional", "eqd2", 2.0),
    _L("stomach", r"stomach", 50.0, "mean", "Ulceration, perforation.", "TD5/5 whole organ 50 Gy.",
       "Emami1991", "conventional", "eqd2", 3.0),
    _L("small_intestine", r"small_intestine", 40.0, "mean", "Obstruction, perforation, fistula.",
       "TD5/5 whole organ 40 Gy.", "Emami1991", "conventional", "eqd2", 3.0),
    _L("rectum", r"rectum", 60.0, "mean", "Severe proctitis, necrosis, stenosis.",
       "TD5/5 whole organ 60 Gy.", "Emami1991", "conventional", "eqd2", 3.0),
    _L("urinary_bladder", r"urinary_bladder|^bladder", 65.0, "mean",
       "Symptomatic bladder contracture and volume loss.", "TD5/5 whole organ 65 Gy.",
       "Emami1991", "conventional", "eqd2", 3.0),
    # ---- ICRP: thresholds of tissue reactions after an acute exposure
    _L("lens", r"lens", 0.5, "mean", "Lens opacities and cataract (years later).",
       "Threshold ~0.5 Gy (ICRP 118).", "ICRP118", "icrp118"),
    _L("red_bone_marrow", r"spongiosa|spogiosa", 0.5, "mean",
       "Depression of blood cell production (hematopoiesis); mean over all spongiosa (red marrow).",
       "Threshold ~0.5 Gy.",
       "ICRP118", "icrp118"),
    _L("testes", r"testis|testes", 0.1, "mean", "Temporary sterility (low sperm count).",
       "Threshold ~0.1-0.15 Gy.", "ICRP118", "icrp118"),
    _L("testes", r"testis|testes", 3.5, "mean", "Permanent sterility.", "Threshold 3.5-6 Gy.",
       "ICRP118", "icrp118"),
    _L("ovaries", r"ovar", 2.5, "mean", "Permanent sterility, early menopause.",
       "Threshold 2.5-6 Gy.", "ICRP118", "icrp118"),
]

# alpha/beta of the single-session limits, for their EQD2 column (late effects ~2-3 Gy, acute
# mucosa and skin reactions ~10 Gy, lens ~1.2 Gy)
_AB = {"brain": 2.0, "spinal_cord": 2.0, "brainstem": 2.0, "optic_pathway": 2.0,
       "oral_mucosa": 10.0, "skin": 10.0, "lens": 1.2, "red_bone_marrow": 10.0}
TOLERANCE_LIMITS = [replace(lim, alpha_beta=_AB[lim.organ])
                    if lim.fractionation == "single" and lim.organ in _AB else lim
                    for lim in TOLERANCE_LIMITS]


def _select(sets, limits):
    if limits is None:
        limits = TOLERANCE_LIMITS
    else:
        limits = list(limits)
    if sets is not None:
        sets = (sets,) if isinstance(sets, str) else tuple(sets)
        limits = [lim for lim in limits if lim.set in sets]
    return limits


def tolerance_table(sets=None, limits=None):
    """The dose limits as a table: organ, metric, limit as published and as a single-session
    dose (Gy-Eq), alpha/beta, effect, endpoint, set and source. ``sets`` picks some of
    ``"bnct"``, ``"tg101"``, ``"conventional"``, ``"icrp118"``; ``limits`` replaces the bundled
    list (:data:`TOLERANCE_LIMITS`)."""
    import pandas as pd

    rows = [{"organ": lim.organ, "metric": lim.metric, "limit": lim.value,
             "fractionation": lim.fractionation, "alpha_beta": lim.alpha_beta,
             "limit_single_GyEq": lim.single_dose, "effect": lim.effect,
             "endpoint": lim.endpoint, "set": lim.set, "source": lim.source}
            for lim in _select(sets, limits)]
    return pd.DataFrame(rows)


def check_tolerance(result, protocol, minutes=None, sets=None, limits=None, margin: float = 0.8,
                    phantom_only: bool = True, peak: str = "max"):
    """Compare the weighted organ doses of a :class:`phitskit.bnct_dose_result` with the limits.

    Parameters
    ----------
    result : bnct_dose_result
    protocol : bnct_protocol
        Boron concentrations and RBE/CBE factors of the weighted dose.
    minutes : float, optional
        Irradiation time. Without it only ``time_to_limit_min`` is meaningful (the doses are for
        one minute).
    sets, limits
        As in :func:`tolerance_table`; add your own :class:`tolerance_limit` objects with
        ``limits=pk.TOLERANCE_LIMITS + [...]``.
    margin : float
        Fraction of a limit from which the status is ``near`` (default 0.8).
    phantom_only : bool
        Leave out limits for organs the phantom does not have (default).
    peak : str
        Peak metric of the organ dose mesh for ``max`` limits: ``"max"`` (highest bin,
        default), ``"D0.1cc"``, ``"D1cc"`` or ``"D2"``.

    Returns
    -------
    pandas.DataFrame
        One row per limit, worst first: ``organ``, ``metric``, ``dose_GyEq`` (mass-weighted mean
        of the matching organs for ``mean``; for ``max`` the highest organ peak, see ``basis``),
        ``basis`` (``organ mean``, ``mesh <peak>`` or ``mesh <peak>, part of organ``), ``eqd2_Gy``,
        ``limit_GyEq`` (single session), ``ratio``, ``status`` (``exceeded``, ``near``, ``ok``,
        ``ok (mean only)``, or ``not in phantom``), ``time_to_limit_min``, ``effect``,
        ``endpoint``, ``set``, ``source`` and ``phantom_organs``.
    """
    import pandas as pd

    t = 1.0 if minutes is None else float(minutes)
    tab = result.table(protocol)
    rate = dict(zip(tab["organ_id"], tab["weighted_GyEq_per_min"]))
    om = getattr(result, "organ_mesh", None)
    in_mesh = set(om.organ_ids()) if om is not None and om.dose else set()
    rows = []
    for lim in _select(sets, limits):
        orgs = [o for o in lim.organs(result.organs) if o.id in rate]
        row = {"organ": lim.organ, "metric": lim.metric}
        if not orgs:
            if phantom_only:
                continue
            row.update(dose_GyEq=float("nan"), status="not in phantom")
        else:
            basis = "organ mean"
            if lim.metric == "mean":
                w = [o.mass or 1.0 for o in orgs]
                r = sum(wi * rate[o.id] for wi, o in zip(w, orgs)) / sum(w)
            else:
                r = max(rate[o.id] for o in orgs)
                meshed = [o for o in orgs if o.id in in_mesh]
                if meshed:
                    p = max(result.organ_peak(o.id, protocol, metric=peak) for o in meshed)
                    if p == p:                                   # not nan
                        r = max(r, p)
                        part = (len(meshed) < len(orgs)
                                or any(om.coverage(o.id) < 0.99 for o in meshed))
                        basis = f"mesh {peak}" + (", part of organ" if part else "")
            row["dose_GyEq"] = r * t
            row["basis"] = basis
        lim_d = lim.single_dose
        d = row["dose_GyEq"]
        row.update(eqd2_Gy=eqd2(d, lim.alpha_beta) if not math.isnan(d) else float("nan"),
                   limit_GyEq=lim_d, ratio=d / lim_d if not math.isnan(d) else float("nan"))
        if "status" not in row:
            ratio = row["ratio"]
            if ratio > 1.0:
                row["status"] = "exceeded"
            elif ratio >= margin:
                row["status"] = "near"
            else:
                row["status"] = ("ok" if lim.metric == "mean" or row["basis"] != "organ mean"
                                 else "ok (mean only)")
        r_min = d / t if not math.isnan(d) else 0.0
        row["time_to_limit_min"] = lim_d / r_min if r_min > 0 else float("inf")
        row.update(effect=lim.effect, endpoint=lim.endpoint, set=lim.set, source=lim.source,
                   phantom_organs=", ".join(o.name for o in orgs))
        rows.append(row)
    df = pd.DataFrame(rows)
    if len(df):
        df = df.sort_values("ratio", ascending=False, na_position="last").reset_index(drop=True)
    return df


def tolerance_report(result, protocol, minutes, sets=None, limits=None, margin=0.8,
                     peak="max") -> str:
    """Plain-text summary of :func:`check_tolerance`: the limits that are exceeded or near, with
    the effect to expect."""
    df = check_tolerance(result, protocol, minutes, sets, limits, margin, peak=peak)
    lines = [f"Normal-tissue check for {minutes:g} min of irradiation "
             f"({protocol.name}, {protocol.blood_ppm:g} ppm blood 10B):"]
    if not len(df):
        return lines[0] + "\n  no limit matches an organ of this phantom"
    for status, title in (("exceeded", "EXCEEDED"), ("near", f"NEAR (>= {margin:.0%} of limit)")):
        sub = df[df["status"] == status]
        if not len(sub):
            continue
        lines.append(f"{title}:")
        for _, r in sub.iterrows():
            lines.append(f"  {r['organ']} ({r['metric']}, {r['basis']}): {r['dose_GyEq']:.2f} Gy-Eq vs "
                         f"{r['limit_GyEq']:.2f} [{r['set']}, {r['source']}] -> {r['effect']}")
    if not (df["status"].isin(["exceeded", "near"])).any():
        lines.append("  no limit exceeded or near")
    n = (df["status"] == "ok (mean only)").sum()
    if n:
        lines.append(f"{n} peak (max) limits are met by the organ mean only (organ outside the "
                     "organ dose mesh); check the peak on the dose map.")
    return "\n".join(lines)


def max_irradiation_time(result, protocol, sets=("bnct", "tg101"), limits=None, peak="max"):
    """Irradiation time [min] at which the first limit of ``sets`` is reached, and that limit's
    row of :func:`check_tolerance` (the dose-limiting organ)."""
    df = check_tolerance(result, protocol, None, sets, limits, peak=peak)
    if not len(df):
        raise ValueError("no limit of these sets matches an organ of this phantom")
    i = df["time_to_limit_min"].idxmin()
    return float(df.loc[i, "time_to_limit_min"]), df.loc[i]


# CamelCase names of phitskit < 0.16, kept as aliases
ToleranceLimit = tolerance_limit
