# Normal-tissue tolerance

After a BNCT irradiation, `res.tolerance_check` tells you **which organs are over a dose
limit and what effect to expect**. BNCT is given in one session, so the weighted dose of each
organ (Gy-Eq, the photon isoeffective dose of [Boron uptake and weighting](dosimetry.md#boron-uptake-and-weighting))
is compared with single-session limits from four sets:

| Set | What it is | Use it for |
|---|---|---|
| `"bnct"` | Limits used in BNCT trials: normal brain (IAEA 2023), oral mucosa (JHN002), scalp skin (JG002) | The dose-limiting organs of head, neck and brain BNCT |
| `"tg101"` | AAPM TG-101 single-fraction limits (stereotactic radiotherapy) | Serial organs: spinal cord, oesophagus, bowel ... |
| `"conventional"` | QUANTEC, Emami, AIRO 2014 limits for 2 Gy fractions, converted to one session with the linear-quadratic (LQ) model | Organs without single-session data: parotid, thyroid, pituitary, lungs ... |
| `"icrp118"` | ICRP thresholds of tissue reactions after an acute exposure | Organs far from the beam: lens, gonads, red bone marrow |

!!! warning "Research and teaching only"
    These limits come from photon and BNCT clinics with their own beams, boron drugs and
    weighting factors. They are a guide for comparing set-ups, not a clinical decision tool.

## Check a run

```python
import phitskit as pk

res = pk.simulate_bnct(pk.load_dump("kansai"), pk.load_mrcp("AM"), angle=90, tumour=tum)
proto = pk.BNCTProtocol()

t = res.prescription_time(20.0, proto, "GTV", "D90")   # minutes for GTV D90 = 20 Gy-Eq
chk = res.tolerance_check(proto, minutes=t)
chk[chk.status == "exceeded"][["organ", "metric", "dose_GyEq", "limit_GyEq", "effect"]]

print(res.tolerance_report(proto, minutes=t))          # exceeded and near limits, with effects
t_max, organ = res.max_irradiation_time(proto)         # first BNCT / TG-101 limit reached
```

`tolerance_check` returns one row per limit, worst first:

| Column | Meaning |
|---|---|
| `dose_GyEq` | Weighted dose: mass-weighted mean of the matching organs (`mean` limits) or the highest organ mean (`max` limits) |
| `eqd2_Gy` | The same dose as EQD2 (2 Gy fractions) with the limit's α/β, for comparison with photon plans |
| `limit_GyEq`, `ratio` | The single-session limit and dose / limit |
| `status` | `exceeded` (ratio > 1), `near` (ratio ≥ `margin`, default 0.8), `ok`, or `ok (mean only)` |
| `time_to_limit_min` | Minutes of irradiation until this limit is reached |
| `effect`, `endpoint`, `source` | What happens above the limit, the clinical endpoint and its rate, the reference |
| `phantom_organs` | The organs of the phantom that the limit covers |

Use `sets="bnct"` (or a tuple) to keep some sets only, and `phantom_only=False` to list limits
for organs that the phantom does not have (brainstem, optic nerves, cochlea, larynx are not
separate organs in the MRCP).

!!! note "Peaks are not scored"
    phitskit scores the **mean** dose of each organ. A `max` limit (a point or small-volume
    dose) is compared with the organ mean, a lower bound of the peak: `exceeded` is certain,
    but `ok (mean only)` does not prove that the peak is below the limit. In BNCT the peak dose
    of skin, mucosa and brain near the beam port is often two to three times the organ mean.
    Check peaks on the [dose map](dosimetry.md#figures) or with the tumour mesh.

## Your own limits

```python
mine = pk.ToleranceLimit("tongue", match=r"tongue", value=8.0, metric="max",
                         effect="dysgeusia", source="my protocol", set="mine")
res.tolerance_check(proto, t, limits=pk.TOLERANCE_LIMITS + [mine])
pk.tolerance_table()                     # every bundled limit as a table
```

`match` is a regular expression on the organ names of the phantom (lower case). A fractionated
limit is given with `fractionation="eqd2"` and `alpha_beta=`; `pk.single_fraction_dose(eqd2,
alpha_beta)` and `pk.eqd2(dose, alpha_beta)` do the LQ conversion. The LQ model is uncertain
above about 8 to 10 Gy per fraction, so the measured single-session limits (`bnct`, `tg101`)
take priority where they exist.

## Effects seen after BNCT

The trials behind the `bnct` limits report these side effects (accelerator BNCT, BPA):

| Trial | Patients | Most frequent effects |
|---|---|---|
| JHN002, recurrent head and neck cancer, mucosa peak 12 Gy-Eq | 21 | Hyperamylasaemia 86 % (grade 4: 71 %, transient), alopecia 95 %, nausea 81 %, dysgeusia 71 %, parotitis 67 %, oral mucositis 62 % (grade 3: 5 %), hyperprolactinaemia 57 %, dry mouth 43 %, dermatitis 43 % (grade 3: 5 %), conjunctivitis 33 %. Mucositis healed in a median 23 days, alopecia in 156 days. |
| JG002, recurrent glioblastoma, scalp peak 8.5 Gy-Eq, brain peak median 10.9 Gy-Eq | 27 | Amylase increase 82 %, alopecia 67 %, brain oedema 48 % (grade 3: 11 %), nausea 26 %, optic nerve disorder 1 patient (grade 3). |

Hyperamylasaemia and parotitis come from boron uptake in the salivary glands; brain oedema
and radiation necrosis are the main risk of re-irradiating the brain (IAEA 2023, section 13).

## Limits

### BNCT clinical (single session, Gy-Eq)

| Organ | Metric | Limit (Gy-Eq) | Effect if exceeded | Endpoint | Source |
|---|---|---|---|---|---|
| brain | max | 12 | Symptomatic brain radiation necrosis and brain oedema (headache, seizures, neurological deficits; treated with steroids or bevacizumab). | Normal-brain peak 10-12 Gy (IsoE) used in BNCT; brain oedema in 48 % (grade 3: 11 %) of JG002 patients at median peak 10.9 Gy-Eq (re-irradiated brain). | IAEA2023 |
| brain | mean | 6 | Brain radiation necrosis, oedema and late cognitive decline. | Mean normal-brain dose 2-6 Gy (W) without grade 3-4 toxicity (first-line BNCT). | IAEA2023 |
| oral_mucosa | max | 12 | Oral mucositis (pain, dysphagia, weight loss); also dysgeusia and dry mouth. Usually heals within about 3-4 weeks. | Prescribed mucosa peak 12 Gy-Eq: mucositis grade 1-2 in 57 %, grade 3 in 5 % (JHN002); 10-12 Gy (W) in other BNCT trials. | JHN002 |
| skin | max | 8.5 | Alopecia (hair loss, recovers in about 5 months), radiation dermatitis (erythema, desquamation); ulceration at much higher doses. | Scalp peak 8.5 Gy-Eq in JG002 (from the phase I trial): alopecia in 67 %, no grade 3-4 skin reactions. | JG002 |

### AAPM TG-101, one fraction (Gy)

| Organ | Metric | Limit (Gy-Eq) | Effect if exceeded | Endpoint | Source |
|---|---|---|---|---|---|
| spinal_cord | max | 14 | Radiation myelitis (paralysis, sensory loss); irreversible. | Grade 3+ myelitis. | TG101 |
| brainstem | max | 15 | Cranial neuropathy, brainstem necrosis. | Grade 3+ cranial neuropathy. | TG101 |
| optic_pathway | max | 10 | Optic neuritis, optic neuropathy (vision loss). | Grade 3+ neuritis. | TG101 |
| cochlea | max | 9 | Sensorineural hearing loss. | Grade 3+ hearing loss. | TG101 |
| oesophagus | max | 15.4 | Oesophageal stenosis or fistula; acute oesophagitis (dysphagia). | Grade 3+ stenosis / fistula. | TG101 |
| trachea | max | 20.2 | Tracheal stenosis or fistula. | Grade 3+ stenosis / fistula. | TG101 |
| bronchi | max | 13.3 | Bronchial stenosis, atelectasis. | Grade 3+ stenosis / atelectasis. | TG101 |
| heart | max | 22 | Pericarditis. | Grade 3+ pericarditis. | TG101 |
| skin | max | 26 | Skin ulceration. | Grade 3+ ulceration. | TG101 |
| stomach | max | 12.4 | Gastric ulceration. | Grade 3+ ulceration. | TG101 |
| small_intestine | max | 15.4 | Enteritis, bowel obstruction. | Grade 3+ enteritis / obstruction. | TG101 |
| colon | max | 18.4 | Colitis, fistula. | Grade 3+ colitis / fistula. | TG101 |
| rectum | max | 18.4 | Proctitis, fistula. | Grade 3+ proctitis / fistula. | TG101 |
| urinary_bladder | max | 18.4 | Cystitis, fistula. | Grade 3+ cystitis / fistula. | TG101 |

### Conventional 2 Gy fractions (EQD2), converted with the LQ model

| Organ | Metric | EQD2 limit (Gy) | α/β (Gy) | Single session (Gy-Eq) | Effect if exceeded | Endpoint | Source |
|---|---|---|---|---|---|---|---|
| brain | max | 60 | 2 | 14.5 | Symptomatic brain necrosis. | Dmax(1 cc) 60 Gy; TD5/5 1/3 volume 60 Gy. | AIRO2014 |
| spinal_cord | max | 50 | 2 | 13.2 | Radiation myelopathy. | Dmax 50 Gy: myelopathy 0.2 %. | QUANTEC |
| brainstem | max | 54 | 2 | 13.7 | Permanent cranial neuropathy or necrosis. | Dmax 54 Gy: < 5 %. | QUANTEC |
| optic_pathway | max | 55 | 2 | 13.9 | Optic neuropathy (blindness). | Dmax 55 Gy: < 3 %. | QUANTEC |
| cochlea | mean | 45 | 3 | 13.6 | Sensorineural hearing loss. | Mean 45 Gy: < 30 %. | QUANTEC |
| eye (retina) | max | 54 | 3 | 15.0 | Radiation retinopathy (loss of vision). | Retina Dmax(0.1 cc) 54 Gy. | AIRO2014 |
| lens | max | 10 | 1.2 | 5.1 | Cataract needing surgery. | TD5/5 10 Gy. | Emami1991 |
| parotid | mean | 25 | 3 | 9.8 | Xerostomia (dry mouth: long-term loss of saliva, dental caries, difficulty eating); acute parotitis in BNCT. | Mean 25 Gy (both glands): saliva < 25 % of baseline in < 20 %. | QUANTEC |
| submandibular | mean | 35 | 3 | 11.8 | Xerostomia, submandibular sialadenitis. | Mean < 35 Gy. | AIRO2014 |
| thyroid | mean | 40 | 3 | 12.7 | Hypothyroidism (months to years later). | Mean < 40 Gy, V50 < 50 %. | Chow2022 |
| pituitary | max | 50 | 2 | 13.2 | Hypopituitarism (growth hormone, gonadotropin, ACTH, TSH deficiency); hyperprolactinaemia. | Dmax < 50 Gy. | AIRO2014 |
| mandible | max | 70 | 3 | 17.3 | Osteoradionecrosis of the jaw. | Dmax(1 cc) 70-73.5 Gy. | AIRO2014 |
| larynx | mean | 44 | 3 | 13.4 | Laryngeal oedema, dysphonia, aspiration. | Mean < 44 Gy. | QUANTEC |
| oesophagus | mean | 34 | 10 | 15.8 | Acute oesophagitis (grade 3+). | Mean < 34 Gy: 5-20 %. | QUANTEC |
| lungs | mean | 20 | 3 | 8.6 | Symptomatic radiation pneumonitis. | Mean 20 Gy: ~20 %. | QUANTEC |
| heart | mean | 26 | 3 | 10.0 | Pericarditis. | Mean < 26 Gy: < 15 %. | QUANTEC |
| liver | mean | 30 | 2 | 10.0 | Radiation-induced liver disease. | Mean < 30-32 Gy: < 5 %. | QUANTEC |
| kidneys | mean | 18 | 2 | 7.5 | Renal dysfunction. | Bilateral mean < 15-18 Gy: < 5 %. | QUANTEC |
| stomach | mean | 50 | 3 | 14.4 | Ulceration, perforation. | TD5/5 whole organ 50 Gy. | Emami1991 |
| small_intestine | mean | 40 | 3 | 12.7 | Obstruction, perforation, fistula. | TD5/5 whole organ 40 Gy. | Emami1991 |
| rectum | mean | 60 | 3 | 15.9 | Severe proctitis, necrosis, stenosis. | TD5/5 whole organ 60 Gy. | Emami1991 |
| urinary_bladder | mean | 65 | 3 | 16.6 | Symptomatic bladder contracture and volume loss. | TD5/5 whole organ 65 Gy. | Emami1991 |

### ICRP tissue-reaction thresholds (acute exposure)

| Organ | Metric | Limit (Gy-Eq) | Effect if exceeded | Endpoint | Source |
|---|---|---|---|---|---|
| lens | mean | 0.5 | Lens opacities and cataract (years later). | Threshold ~0.5 Gy (ICRP 118). | ICRP118 |
| red_bone_marrow | mean | 0.5 | Depression of blood cell production (haematopoiesis); mean over all spongiosa (red marrow). | Threshold ~0.5 Gy. | ICRP118 |
| testes | mean | 0.1 | Temporary sterility (low sperm count). | Threshold ~0.1-0.15 Gy. | ICRP118 |
| testes | mean | 3.5 | Permanent sterility. | Threshold 3.5-6 Gy. | ICRP118 |
| ovaries | mean | 2.5 | Permanent sterility, early menopause. | Threshold 2.5-6 Gy. | ICRP118 |

### Sources

- **IAEA2023**: IAEA, Advances in Boron Neutron Capture Therapy (Vienna, 2023), sections 11.3 and 14 (normal brain max 10-12 Gy (IsoE); first-line: max 8-15, mean 2-6 Gy (W) without grade 3-4 toxicity; mucosa max 10-12 Gy (W)).
- **JHN002**: Hirose K. et al., Boron neutron capture therapy using cyclotron-based epithermal neutron source and borofalan (10B) for recurrent or locally advanced head and neck cancer (JHN002), Radiother. Oncol. 155 (2021) 182; adverse events: Hirose K. et al., J. Radiat. Res. 63 (2022) 393. Mucosa max 12 Gy-Eq prescribed.
- **JG002**: Kawabata S. et al., Accelerator-based BNCT for patients with recurrent glioblastoma: a multicenter phase II study, Neuro-Oncol. Adv. 3 (2021) vdab067. Scalp skin max 8.5 Gy-Eq (from the phase I trial); median max normal brain 10.9 Gy-Eq.
- **TG101**: Benedict S.H. et al., Stereotactic body radiation therapy: the report of AAPM Task Group 101, Med. Phys. 37 (2010) 4078, table III (1 fraction).
- **QUANTEC**: Marks L.B. et al., Use of normal tissue complication probability models in the clinic (QUANTEC), Int. J. Radiat. Oncol. Biol. Phys. 76 (2010) S10, table 1.
- **Emami1991**: Emami B. et al., Tolerance of normal tissue to therapeutic irradiation, Int. J. Radiat. Oncol. Biol. Phys. 21 (1991) 109 (TD5/5, whole organ).
- **AIRO2014**: Merlotti A. et al., Technical guidelines for head and neck cancer IMRT on behalf of the Italian Association of Radiation Oncology, Radiat. Oncol. 9 (2014) 264, table 2.
- **Chow2022**: Chow J.C.H. et al., Dose-volume predictors of post-radiation primary hypothyroidism in head and neck cancer: a systematic review, Clin. Transl. Radiat. Oncol. 33 (2022) 83 (Dmean < 40 Gy).
- **ICRP118**: ICRP Publication 118, ICRP statement on tissue reactions, Ann. ICRP 41 (2012); ICRP Publication 103, annex A, table A.3.1 (thresholds for ~1 % incidence after an acute exposure).
