"""Normal-tissue tolerance check of BNCT organ doses."""
import math

import pytest

import phitskit as pk
from phitskit.organs import organ

NAMES = {1: "brain", 2: "oral_mucosa_tongue", 3: "skin_head", 4: "salivary_glands_parotid",
         5: "lung_left_blood", 6: "lung_left_tissue", 7: "eye_lens_left",
         8: "cranium_spongiosa", 9: "stomach_contents"}
# weighted dose rate wanted per organ [Gy-Eq/min], all from the photon component (RBE 1)
RATE = {1: 0.30, 2: 0.25, 3: 0.10, 4: 0.20, 5: 0.5, 6: 0.01, 7: 0.02, 8: 0.004, 9: 1.0}


@pytest.fixture
def res():
    organs = {i: organ(i, n, density=1.0, volume=10.0) for i, n in NAMES.items()}
    per_proton = 1.0 / (pk.PROTONS_PER_MA * 60.0)
    dose = {c: {i: (0.0, 0.0) for i in organs} for c in pk.BNCT_COMPONENTS}
    dose["photon"] = {i: (RATE[i] * per_proton, 0.01) for i in organs}
    return pk.bnct_dose_result(organ_dose=dose, organs=organs)


def test_lq_conversion():
    assert pk.eqd2(10.0, 3.0) == pytest.approx(26.0)
    for ab in (1.2, 2.0, 3.0, 10.0):
        assert pk.eqd2(pk.single_fraction_dose(50.0, ab), ab) == pytest.approx(50.0)
    assert pk.eqd2(2.0, 3.0) == pytest.approx(2.0)                 # 2 Gy is its own EQD2
    assert pk.eqd2(20.0, 3.0, n=10) == pytest.approx(20.0)


def test_table_and_limits():
    t = pk.tolerance_table()
    assert set(t["set"]) == set(pk.TOLERANCE_SETS)
    assert set(t["source"]) <= set(pk.TOLERANCE_SOURCES)
    assert (t["effect"].str.len() > 0).all() and (t["limit_single_GyEq"] > 0).all()
    assert len(pk.tolerance_table("bnct")) == 4
    brain = t[(t["organ"] == "brain") & (t["set"] == "bnct") & (t["metric"] == "max")].iloc[0]
    assert brain["limit_single_GyEq"] == 12.0
    with pytest.raises(ValueError):
        pk.tolerance_limit("x", "x", 1.0, metric="peak")


def test_check(res):
    proto = pk.bnct_protocol()
    chk = res.tolerance_check(proto, minutes=50)
    assert chk["ratio"].is_monotonic_decreasing
    row = lambda organ, s: chk[(chk["organ"] == organ) & (chk["set"] == s)].iloc[0]
    # brain: 15 Gy-Eq > 12 (max) -> exceeded; mean 15 > 6 -> exceeded
    b = chk[(chk["organ"] == "brain") & (chk["set"] == "bnct")]
    assert set(b["status"]) == {"exceeded"} and b["dose_GyEq"].iloc[0] == pytest.approx(15.0)
    assert "necrosis" in b["effect"].iloc[0]
    # mucosa 12.5 > 12 exceeded; skin 5 < 8.5 ok (mean only)
    assert row("oral_mucosa", "bnct")["status"] == "exceeded"
    assert row("skin", "bnct")["status"] == "ok (mean only)"
    # parotid 10 Gy-Eq: single limit 9.78 -> exceeded, EQD2 = 10 * 13 / 5 = 26
    p = row("parotid", "conventional")
    assert p["status"] == "exceeded" and p["eqd2_Gy"] == pytest.approx(26.0)
    # lungs: blood excluded -> 0.5 Gy-Eq, ok
    assert row("lungs", "conventional")["dose_GyEq"] == pytest.approx(0.5)
    # lens 1 Gy-Eq vs ICRP 0.5 -> exceeded; marrow 0.2 ok
    assert row("lens", "icrp118")["status"] == "exceeded"
    assert row("red_bone_marrow", "icrp118")["status"] == "ok"
    # contents never count, limits of absent organs are left out
    assert "stomach" not in set(chk["organ"])
    full = res.tolerance_check(proto, 50, phantom_only=False)
    assert (full["status"] == "not in phantom").any() and len(full) == len(pk.TOLERANCE_LIMITS)
    # near
    near = res.tolerance_check(proto, 12 * 0.9 / 0.25, sets="bnct")     # mucosa at 0.9 of 12
    assert near[near["organ"] == "oral_mucosa"]["status"].iloc[0] == "near"


def test_time_report_and_custom(res):
    proto = pk.bnct_protocol()
    t, lim = res.max_irradiation_time(proto)
    assert t == pytest.approx(6.0 / 0.30) and lim["organ"] == "brain" and lim["metric"] == "mean"
    txt = res.tolerance_report(proto, minutes=50)
    assert "EXCEEDED" in txt and "oral_mucosa" in txt and "peak" in txt
    mine = pk.tolerance_limit("tongue", r"tongue", 3.0, "mean", "dysgeusia", set="mine")
    chk = res.tolerance_check(proto, 20, limits=pk.TOLERANCE_LIMITS + [mine], sets="mine")
    assert list(chk["organ"]) == ["tongue"] and chk["status"][0] == "exceeded"
    assert math.isinf(res.tolerance_check(proto, 1, limits=[pk.tolerance_limit(
        "x", "stomach", 1.0)], phantom_only=False)["time_to_limit_min"][0])
