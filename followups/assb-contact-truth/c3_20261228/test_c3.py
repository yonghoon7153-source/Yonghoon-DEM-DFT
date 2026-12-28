"""C3 시험 1 — 장부 (T1–T8) 와 판정기 (T9 · T10 · T13). 설계서 DESIGN_C3_v1.md §5 · 읽기 고정 §12-2. 진단 전용 · 인용 금지.
RED 를 먼저 본다 (모듈이 없으면 시험이 하나씩 실패한다). 모형 · 절차 (T11 · T12 · T14) 는 test_c3_model.py."""
import importlib
import math
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def _mod(name):
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as e:
        if e.name != name:
            raise
        return None


L = _mod("c3_ledger")
J = _mod("c3_judge")
SOC = ("0.8", "0.5", "0.2")
NZ = ("낙관", "보통", "비관")
XT, X0 = 0.2614169554718571, 0.9997948995433517
XC = {"0.8": 0.4071878164441787, "0.5": 0.6258441079026611, "0.2": 0.8445003993611435}


# ---------------------------------------------------------------------------------------------- T1 장부
def test_t1_registered_points_and_curve():
    import c1_truth as tr
    assert (L.XT, L.X0) == (XT, X0) and L.XC == XC and L.W == X0 - XT
    x = np.r_[np.linspace(XT, 0.999, 41), X0]
    assert np.max(np.abs(L.U(x) - np.array([tr.ocp(float(t)) for t in x]))) <= 1e-12
    assert np.max(np.abs(L.x_of_U(L.U(x)) - x)) <= 1e-12
    h = 1e-6
    assert np.max(np.abs(L.dU(x[:-2]) - (L.U(x[:-2] + h) - L.U(x[:-2] - h)) / (2 * h))) <= 1e-6
    assert [round(float(L.dU(XC[s])), 3) for s in SOC] == [-1.584, -1.009, -0.813]


@pytest.mark.parametrize("rho_a, rho_c", [(0.0, 0.0), (0.5, 0.3), (1.0, 1.0), (0.0, 1.0)])
def test_t1_shares_sum_to_one_and_reattachment_keeps_lithium(rho_a, rho_c):
    a = dict(q=0.55, x=0.61, ua=0.2, sa=X0, uc=0.15, sc=XT, l=0.1, sl=0.3)
    b = L.reattach(a, rho_a * a["ua"], rho_c * a["uc"])
    assert abs(L.total(a) - 1) <= 1e-12 and abs(L.total(b) - 1) <= 1e-12
    assert abs(L.lithium(a) - L.lithium(b)) <= 1e-12
    assert (b["sa"], b["sc"], b["sl"], b["l"]) == (X0, XT, 0.3, 0.1)                               # 끊긴 무리와 죽은 무리의 조성은 그대로
    assert abs(b["ua"] - (1 - rho_a) * 0.2) <= 1e-15 and abs(b["uc"] - (1 - rho_c) * 0.15) <= 1e-15
    assert abs(L.lithium(a) - (0.55 * 0.61 + 0.2 * X0 + 0.15 * XT + 0.1 * 0.3)) <= 1e-15
    assert (b["x"] == 0.61) == (rho_a == rho_c == 0)


def test_t1_ledger_refuses_impossible_moves():
    a = dict(q=0.55, x=0.61, ua=0.2, sa=X0, uc=0.15, sc=XT, l=0.1, sl=0.3)
    for bad in ((0.21, 0.0), (0.0, 0.16), (-0.01, 0.0)):
        with pytest.raises(ValueError):
            L.reattach(a, *bad)


# ---------------------------------------------------------------------------------------------- T2 계단 식
STEP = {0.002: ((0.51, -2.08), (0.82, -0.83), (1.05, -0.28)), 0.01: ((2.55, -10.17), (4.09, -4.09), (5.21, -1.39)),
        0.05: ((12.31, -45.65), (20.74, -18.82), (24.94, -6.65)), 0.10: ((23.56, -80.88), (42.43, -34.54), (47.37, -12.64))}


@pytest.mark.parametrize("r", list(STEP))
def test_t2_step_table(r):
    for s, (up, down) in zip(SOC, STEP[r]):
        assert abs(L.step_mV(0.9, XC[s], [(r, XT)]) - up) <= 0.0101
        assert abs(L.step_mV(0.9, XC[s], [(r, X0)]) - down) <= 0.0101


def test_t2_cancel_position_and_mixing():
    for s in SOC:
        z = (X0 - XC[s]) / (X0 - XT)
        assert abs(L.step_mV(0.9, XC[s], [(0.1 * (1 - z), X0), (0.1 * z, XT)])) <= 1e-9               # r_c/r = z 면 지워진다
        assert L.step_mV(0.9, XC[s], [(0.1 * (1 - z) - 0.01, X0), (0.1 * z + 0.01, XT)]) > 0.5
    assert L.step_mV(0.9, XC["0.5"], []) == 0.0
    assert abs(L.x_mix(0.7, 0.5, [(0.1, 0.9), (0.2, 0.3)]) - (0.35 + 0.09 + 0.06) / 1.0) <= 1e-15
    D = L.step_mV(0.9, XC["0.8"], [(0.02, X0), (0.08, XT)])
    assert abs(D + 0.3) <= 0.05                                                                      # §4-2: SOC 0.8 의 (0.02, 0.08) → −0.3 mV


# ---------------------------------------------------------------------------------------------- T3 거꾸로 풀기
def test_t3_round_trip_and_unreadable():
    for s in SOC:
        for ra, rc in ((0.05, 0.0), (0.0, 0.05), (0.02, 0.08), (0.05, 0.05), (0.001, 0.001)):
            got = L.read_back(L.step_mV(0.9, XC[s], [(ra, X0), (rc, XT)]), ra + rc, 0.9, XC[s])
            assert abs(got["ra"] - ra) <= 1e-10 and abs(got["rc"] - rc) <= 1e-10
            assert abs(got["sbar"] - (ra * X0 + rc * XT) / (ra + rc)) <= 1e-7
    assert L.read_back(3.0, 0.0, 0.9, XC["0.5"]) is None and L.read_back(3.0, -0.001, 0.9, XC["0.5"]) is None


# ---------------------------------------------------------------------------------------------- T4 남은 용량
def test_t4_remaining_and_full_capacity():
    two = [(0.03, X0), (0.07, XT)]
    assert abs(L.g_rem("chg", two) - 0.03) <= 1e-15 and abs(L.g_rem("dis", two) - 0.07) <= 1e-15
    assert abs(L.g_full(two) - 0.10) <= 1e-15 and L.g_full([]) == 0.0
    mid = {"0.8": (0.010, 0.040), "0.5": (0.025, 0.025), "0.2": (0.039, 0.011)}
    for s, (c, d) in mid.items():
        assert abs(L.g_rem("chg", [(0.05, XC[s])]) - c) <= 5.1e-4 and abs(L.g_rem("dis", [(0.05, XC[s])]) - d) <= 5.1e-4
        assert abs(L.g_rem("chg", [(0.05, XC[s])]) + L.g_rem("dis", [(0.05, XC[s])]) - 0.05) <= 1e-15
    with pytest.raises(ValueError):
        L.g_rem("up", two)


# ---------------------------------------------------------------------------------------------- T5 L1–L3′
def test_t5_point_rules_and_upper_bounds():
    m, r = np.array([0.02, 0.05, 0.10]), np.array([0.15, 0.15, 0.15])                                 # u_a 0.30 의 절반 회복 · 접촉 손실 0 · 죽음 0.10
    assert abs(L.rule_l3(m, r) - (-0.05)) <= 1e-15
    assert abs(L.rule_l3(m, r - 0.15) - 0.10) <= 1e-15                                                # L3′ = 신품 셀의 증가분을 뺀 r′ 로
    assert abs(L.rule_l1(m) - 0.10) <= 1e-15
    u, l = L.rule_l2(m)
    assert abs(u - 0.02) <= 1e-15 and abs(l - 0.08) <= 1e-15
    assert abs(L.rule_l3(m, r, 0.01) - (-0.05 + 0.02)) <= 1e-15                                        # 여유판은 2s 를 민다


def test_t5_point_rules_on_shapes():
    f = lambda **k: L.nominal(L.case(**{**dict(contact="첫 사이클 계단", death="선형", du=0.1, dl=0.1, ua=0.0, rho=0.5, rho_a=0.0), **k}))
    m = lambda n: n["uc"] + n["l"]
    good, swapped, late = f(), f(contact="점진", death="계단"), f(contact="늦은 계단")
    assert np.allclose(L.rule_l2(m(good)), (0.1, 0.1), atol=1e-15)
    assert np.allclose(L.rule_l2(m(swapped)), (0.1, 0.1), atol=1e-15) and swapped["uc"][0] == 0 and swapped["l"][0] == 0.1   # 두 몫을 맞바꾼 채 맞는 척한다
    assert np.allclose(L.rule_l2(m(late)), (0.0, 0.2), atol=1e-15)
    assert L.l2_wrong(late) and not L.l2_wrong(good) and L.l2_wrong(f(contact="점진", death="없음"))
    assert L.l1_wrong(good) and not L.l1_wrong(f(du=0.0)) and not L.l1_wrong(f(du=0.0, death="없음"))


# ---------------------------------------------------------------------------------------------- T6 L4
EX = [  # §2-5 의 아홉: (접촉, 죽음, Δu, Δℓ, u_a, ρ, ρ_a) → (아래끝, 위끝)
    (("첫 사이클 계단", "선형", 0.1, 0.1, 0.0, 0.5, 0.0), (0.10, 0.15)), (("점진", "계단", 0.1, 0.1, 0.0, 0.5, 0.0), (0.10, 0.15)),
    (("점진", "선형", 0.1, 0.1, 0.0, 0.5, 0.0), (0.0, 0.15)), (("첫 사이클 계단", "없음", 0.2, 0.0, 0.0, 0.5, 0.0), (0.0, 0.10)),
    (("늦은 계단", "선형", 0.1, 0.1, 0.0, 0.5, 0.0), (0.075, 0.15)), (("점진", "없음", 0.2, 0.0, 0.0, "떨어짐", 0.0), (0.10, 0.14)),
    (("첫 사이클 계단", "없음", 0.2, 0.0, 0.0, "떨어짐", 0.0), (0.2 - 0.06 / 0.7, 0.14)), (("늦은 계단", "없음", 0.2, 0.0, 0.0, "떨어짐", 0.0), (0.08, 0.14)),
    (("첫 사이클 계단", "선형", 0.1, 0.05, 0.1, 0.5, "떨어짐"), (0.07, 0.11))]
KEYS = ("contact", "death", "du", "dl", "ua", "rho", "rho_a")


@pytest.mark.parametrize("i", range(9))
def test_t6_nine_examples(i):
    c, (lo, hi) = EX[i]
    n = L.nominal(L.case(**dict(zip(KEYS, c))))
    m, r, r0 = L.observed(n)
    a, b, contra = L.rule_l4(m, r - (r0 if c[4] > 0 else 0.0))
    assert abs(a - lo) <= 1e-12 and abs(b - hi) <= 1e-12 and not contra


def test_t6_shapes_of_the_shares():
    n = L.nominal(L.case(contact="늦은 계단", death="선형", du=0.1, dl=0.1, ua=0.05, rho="떨어짐", rho_a="ρ 와 같음"))
    assert np.allclose(n["uc"], [0, 0, 0.1, 0.1, 0.1]) and np.allclose(n["l"], [0, 0.025, 0.05, 0.075, 0.1]) and np.allclose(n["ua"], 0.05)
    assert np.allclose(n["rho"], [0.7, 0.6, 0.5, 0.4, 0.3]) and np.allclose(n["rho_a"], n["rho"]) and n["rho_a0"] == 0.7
    k = L.nominal(L.case(contact="점진", death="계단", du=0.1, dl=0.05, ua=0.05, rho=0.7, rho_a="떨어짐"))
    assert np.allclose(k["uc"], [0, 0.025, 0.05, 0.075, 0.1]) and np.allclose(k["l"], 0.05) and np.allclose(k["rho_a"], [0.5, 0.475, 0.45, 0.425, 0.4]) and k["rho_a0"] == 0.5
    m, r, r0 = L.observed(k)
    assert np.allclose(m, k["uc"] + 0.05) and np.allclose(r, 0.7 * k["uc"] + 0.05 * k["rho_a"]) and abs(r0 - 0.025) <= 1e-15


def test_t6_lower_bound_is_zero_exactly_on_one_line():
    rng = np.random.default_rng(7)
    for _ in range(200):
        m = np.sort(rng.uniform(0.02, 0.4, 5)); rho = rng.uniform(0.2, 1.0)
        lo, hi, contra = L.rule_l4(m, rho * m)
        assert abs(lo) <= 1e-12 and abs(hi - (1 - rho) * m[-1]) <= 1e-12 and not contra
        r = rho * m.copy(); k = rng.integers(0, 4); r[k] += 0.02 * (1 if rng.random() < 0.5 else -1)   # 한 셀만 직선에서 벗어난다
        assert L.rule_l4(m, r)[2] or L.rule_l4(m, r)[0] > 1e-6


def test_t6_tiny_loss_differences_and_contradiction_are_handled():
    m = np.array([0.1, 0.1 + 1e-9, 0.2])                                                              # 차가 10⁻⁹ 이하인 짝은 쓰지 않는다
    assert abs(L.rule_l4(m, np.array([0.03, 0.05, 0.10]))[0] - (0.2 - 0.10 / 0.7)) <= 1e-8
    assert L.rule_l4(np.array([1e-9, 0.1, 0.2]), np.array([0.05, 0.05, 0.10]))[2] == False            # noqa: E712 — 손실 0 인 셀의 비율은 쓰지 않는다
    assert L.rule_l4(np.array([0.1, 0.2]), np.array([0.1, 0.2]))[2] == False                          # noqa: E712 — ρ 1 은 모순이 아니다
    lo, hi, contra = L.rule_l4(np.array([0.10, 0.20]), np.array([0.0, 0.11]))                         # 기울기 1.1 → 모순
    assert contra
    lo, hi, contra = L.rule_l4(np.array([0.1, 0.2]), np.array([0.0, -0.01]))                          # ρ_lo ≤ 0 → 한계 없음
    assert lo == 0.0 and abs(hi - 0.21) <= 1e-15 and not contra
    lo, hi, contra = L.rule_l4(np.array([0.0, 0.0]), np.array([0.0, 0.0]))                            # 쓸 수 있는 비가 하나도 없다
    assert lo == 0.0 and hi == 0.0 and not contra


# ---------------------------------------------------------------------------------------------- T7 L4s · 세기
def test_t7_margins_by_hand():
    s = L.margins(2e-3, 0.0, False)
    assert np.allclose((s["m"], s["r"], s["d"]), (2e-3 * math.sqrt(2), 2e-3 * math.sqrt(2), 4e-3), atol=1e-15)
    t = L.margins(2e-3, 3e-3, True)
    assert np.allclose((t["m"], t["r"], t["d"]), (2e-3 * math.sqrt(2), math.sqrt(4 * 4e-6 + 2 * 9e-6), 2 * math.sqrt(13e-6)), atol=1e-15)
    m, r = np.array([0.1, 0.125, 0.15, 0.175, 0.2]), np.full(5, 0.05)
    assert abs(L.rule_l4(m, r, s)[0] - 0.0617) <= 1e-4 and abs(L.rule_l4(m, 2 * r, s)[0] - 0.0760) <= 1e-4
    lin = np.array([0, 0.0125, 0.025, 0.0375, 0.05])
    assert abs(L.rule_l4(m, lin, s)[0] - 0.0512) <= 1e-4 and abs(L.rule_l4(m, 2 * lin, s)[0] - 0.0703) <= 1e-4
    assert abs(L.rule_l4(m, r, t)[0] - 0.0244) <= 1e-4 and abs(L.rule_l4(m, r, t)[1] - (0.15 + 2 * t["r"])) <= 1e-15


def test_t7_bundles_and_when_the_fresh_gain_is_subtracted():
    b = lambda **k: L.bundle(L.case(**{**dict(contact="점진", death="없음", du=0.1, dl=0.0, ua=0.0, rho=0.7, rho_a=0.0), **k}))
    assert b() == ("H1", False) and b(rho_a="떨어짐") == ("H1", False) and b(ua=0.1) == ("H2", True) and b(ua=0.1, rho_a="ρ 와 같음") == ("H2", True)
    assert b(rho="떨어짐") == ("H4", False) and b(rho="떨어짐", ua=0.1) == ("H4", True) and b(rho="떨어짐", ua=0.1, rho_a="떨어짐") == ("H4", True) and b(ua=0.1, rho_a="떨어짐") == ("H5", True)
    cs = L.cases()
    assert len(cs) == 15552 and len({c["id"] for c in cs}) == 15552
    n = {h: sum(L.bundle(c)[0] == h for c in cs) for h in ("H1", "H2", "H4", "H5")}
    assert n == {"H1": 2916, "H2": 5832, "H4": 3888, "H5": 2916} and sum(n.values()) == 15552


def test_t7_counter_classifies_known_draws():
    truth = np.array([0.10, 0.10, 0.10, 0.10, 0.10, 0.10])
    lo = np.array([0.05, 0.11, 0.00, 0.10 + 1e-10, 0.20, 0.12]); hi = np.array([0.15, 0.20, 0.09, 0.15, 0.30, 0.09])
    contra = np.array([False, False, False, False, True, False])
    c = L.count(lo, hi, contra, truth)
    assert c["false_death"] == pytest.approx(2 / 6) and c["false_comfort"] == pytest.approx(2 / 6) and c["contradiction"] == pytest.approx(1 / 6)
    assert c["lower_pos"] == pytest.approx(4 / 6) and c["width"] == pytest.approx(np.mean([0.10, 0.09, 0.09, 0.05, -0.03]))
    assert L.count(lo[4:5], hi[4:5], contra[4:5], truth[4:5])["width"] is None


def test_t7_known_rates_and_unscattered_zero_shares():
    c = L.case(contact="점진", death="선형", du=0.1, dl=0.1, ua=0.0, rho=1.0, rho_a=0.0, s_cell=0.0)
    d = L.draw(c, 2e-3, 40000)
    out = L.judge_case(c, 2e-3, 40000)
    assert abs(out["L3"]["false_comfort"] - 0.02275) <= 3 * math.sqrt(0.02275 * 0.97725 / 40000)       # ρ 1 이면 참값이 위끝에 있다: Φ(−2)
    bare = np.mean(L.rule_l3(d["m"], d["r"]) < d["l"][:, -1])
    assert abs(bare - 0.5) <= 3 * 0.5 / 200                                                           # 여유가 없으면 절반이 틀린다
    e = L.draw(L.case(contact="점진", death="없음", du=0.1, dl=0.1, ua=0.0, rho=0.7, rho_a=0.0, s_cell=0.03), 0.0, 2000)
    assert np.all(e["l"] == 0) and np.all(e["ua"] == 0) and np.all(e["uc"][:, 0] == 0) and np.all(e["r0"] == 0)
    assert np.all(e["uc"] >= 0) and np.mean(e["uc"][:, 1] == 0) > 0.1 and abs(np.std(e["uc"][:, 4]) - 0.03) < 0.002   # 음수는 0 · 나머지는 흩어진다
    f = L.draw(L.case(contact="첫 사이클 계단", death="계단", du=0.1, dl=0.1, ua=0.3, rho=0.7, rho_a=0.3, s_cell=0.01), 0.0, 4000)
    assert abs(np.corrcoef(f["ua"][:, 0], f["ua"][:, 1])[0, 1]) < 0.06 and abs(np.std(f["r0"]) - 0.003) < 0.0003      # 셀마다 따로 · 신품 셀의 증가분 = ρ_a·u_a
    assert np.allclose(f["r"], 0.7 * f["uc"] + 0.3 * f["ua"], atol=1e-15) and np.allclose(f["m"], f["uc"] + f["l"], atol=1e-15)


def test_t7_measurement_errors_share_the_pre_press_reading():
    c = L.case(contact="점진", death="없음", du=0.1, dl=0.0, ua=0.1, rho=0.7, rho_a=0.3, s_cell=0.0)
    d = L.draw(c, 5e-3, 40000)
    em, er = d["m"][:, 4] - 0.1, d["r"][:, 4] - 0.1
    assert abs(np.std(em) - 5e-3 * math.sqrt(2)) < 1e-4 and abs(np.std(er) - 5e-3 * math.sqrt(2)) < 1e-4
    assert abs(np.corrcoef(em, er)[0, 1] - 0.5) < 0.02 and abs(np.std(d["r0"]) - 5e-3 * math.sqrt(2)) < 1e-4            # 누르기 전 한 값을 함께 쓴다 → 상관 +½
    a, b = L.draw(c, 5e-3, 100), L.draw(c, 5e-3, 100)
    assert np.array_equal(a["m"], b["m"]) and not np.array_equal(a["m"], L.draw(c, 2e-3, 100)["m"])


def test_t7_h3_uses_the_same_draws_without_subtracting():
    c = L.case(contact="점진", death="선형", du=0.1, dl=0.1, ua=0.3, rho=1.0, rho_a="ρ 와 같음", s_cell=0.0)
    o = L.judge_case(c, 0.0, 1)
    assert o["bundle"] == "H2" and o["L4"]["contradiction"] == 0 and o["L4"]["false_death"] == 0 and o["H3"]["contradiction"] == 1.0
    assert o["L3"]["false_comfort"] == 1.0 and o["L3p"]["false_comfort"] == 0.0                         # 신품 몫을 안 빼면 위끝이 참값 아래로 간다
    assert L.judge_case(L.case(contact="점진", death="선형", du=0.1, dl=0.1, ua=0.0, rho=1.0, rho_a=0.0, s_cell=0.0), 0.0, 1)["H3"] is None


def test_t7_bundle_verdict_needs_every_case():
    rows = [dict(bundle="H1", false_death=0.01, false_comfort=0.05, contradiction=0.0), dict(bundle="H1", false_death=0.05, false_comfort=0.0, contradiction=0.02)]
    assert L.bundle_verdict(rows)["usable"] and L.bundle_verdict(rows)["false_death"] == 0.05
    assert not L.bundle_verdict(rows + [dict(bundle="H1", false_death=0.0, false_comfort=0.051, contradiction=0.0)])["usable"]
    assert not L.bundle_verdict(rows + [dict(bundle="H1", false_death=0.051, false_comfort=0.0, contradiction=0.0)])["usable"]
    ok = dict(usable=True, contradiction=0.01); bad = dict(usable=False, contradiction=0.3)
    assert L.sentences(dict(H1=ok, H2=ok, H3=bad, H4=bad, H5=bad)) == {"L4": "ρ 와 신품 몫의 회복이 사이클 수와 무관하다는 것을 따로 보였을 때만", "모순": True}
    assert L.sentences(dict(H1=ok, H2=dict(usable=True, contradiction=0.06), H3=bad, H4=ok, H5=bad)) == {"L4": "ρ 와 신품 몫의 회복이 사이클 수와 무관하다는 것을 따로 보였을 때만", "모순": False}
    assert L.sentences(dict(H1=ok, H2=bad, H3=bad, H4=bad, H5=bad)) == {"L4": "오차가 있는 자료에서는 쓰지 않는다", "모순": False}
    assert L.sentences(dict(H1=ok, H2=ok, H3=ok, H4=ok, H5=ok)) == {"L4": "그 조건에서 쓸 수 있다", "모순": True}


# ---------------------------------------------------------------------------------------------- T8 유한 Li
def test_t8_finite_lithium_table():
    for lam, gain in ((0.0, 0.05), (0.05, 0.05), (0.10, 0.0), (0.15, 0.0)):
        assert abs(L.regained(0.7, uc=0.10, lam=lam, rc=0.05, ra=0.0, finite=True) - gain) <= 1e-15
        assert abs(L.regained(0.7, uc=0.10, lam=lam, rc=0.05, ra=0.0, finite=False) - 0.05) <= 1e-15
        assert abs(L.regained(0.7, uc=0.10, lam=lam, rc=0.0, ra=0.05, finite=True) - 0.05) <= 1e-15       # 신품 몫은 제 Li 를 가지고 돌아온다


def test_t8_matches_the_c2b_ledger():
    sys.path.insert(0, str(HERE.parent / "c2_20261224"))
    import c2b_ocv as B
    n = 0
    for c in B.truth_cases():
        if c["mode"] not in ("u_x0", "u_xtop", "l_li", "l_de", "lam"):
            continue
        m = c["m"]; k = dict(u_x0=dict(q=1 - m), u_xtop=dict(q=1 - m, uc=m), l_li=dict(q=1 - m), l_de=dict(q=1 - m), lam=dict(q=1.0, lam=m))[c["mode"]]
        got = L.capacity(k["q"], uc=k.get("uc", 0.0), lam=k.get("lam", 0.0), finite=c["board"] == "F")
        want = B.truth_end(c)["qend"]
        if c["mode"] == "l_de":                                                                          # 죽으며 내놓은 Li 는 C3 장부에 없다 — 양극이 받는 쪽만 견준다
            want = B.ledger(c)["p"]
        assert abs(got - want) <= 1e-12, c
        n += 1
    assert n >= 10


# ---------------------------------------------------------------------------------------------- T9 판정기
def _row(app="chg", soc="0.5", group="G1", ret=((0.05, XT),), D10=None, G=None, xc=None, qb=0.9, t1=10.0, **k):
    xc = XC[soc] if xc is None else xc
    D = L.step_mV(qb, xc, list(ret)) if D10 is None else D10
    base = dict(id=f"{group}|{app}|{soc}|{t1:g}|{sorted(k.items())}|{ret}", group=group, app=app, soc=soc, ret=list(ret), D2=D, D10=D, G=sum(r for r, _ in ret) if G is None else G,
                xc=xc, qb=qb, t1=t1, rw=None, fw=None, fr=1.0, xhold=None)
    base.update(k)
    return base


def test_t9_thresholds():
    assert abs(J.sigma("보통", 10) - math.sqrt(0.13)) <= 1e-15 and abs(J.d_crit("보통", 10) - 2.3027756) <= 1e-6
    assert abs(J.d_crit("낙관", 10) - 0.55) <= 1e-12 and abs(J.d_crit("비관", 10) - (5 * math.sqrt(2) + 2)) <= 1e-12
    assert abs(J.q_crit("보통") - 0.0141421) <= 1e-6 and abs(J.q_crit("낙관") - 5 * math.sqrt(2) * 1e-4) <= 1e-15


def test_t9_sign_rule_is_mirrored_between_approaches():
    for nz in NZ:
        c = J.d_crit(nz, 10)
        D, G = np.array([c + 1e-6, c - 1e-6, -c - 1e-6, -c + 1e-6, 0.0]), np.full(5, 0.2)
        a, b = (J.rungs(app, D, G, XC["0.5"], 0.9, nz, 10) for app in ("chg", "dis"))
        assert a["r3"].tolist() == [True, False, False, False, False] and b["r3"].tolist() == [False, False, True, False, False]
        assert a["r2"].tolist() == b["r2"].tolist() == [True, False, True, False, False]
        assert a["vague"].tolist() == [False, False, True, False, False] and b["vague"].tolist() == [True, False, False, False, False]
        assert a["r1"].all() and not J.rungs("chg", D, np.full(5, J.q_crit(nz)), XC["0.5"], 0.9, nz, 10)["r1"].any()


def test_t9_needed_share_returns_the_share_that_made_the_step():
    for s in SOC:
        for r in (0.002, 0.01, 0.05, 0.10):
            for comp in (XT, X0):
                assert abs(float(J.r_needed(L.step_mV(0.9, XC[s], [(r, comp)]), XC[s], 0.9)) - r) <= 1e-9
    assert float(J.r_needed(0.0, XC["0.5"], 0.9)) == 0.0
    assert math.isinf(float(J.r_needed(900.0, XC["0.5"], 0.9))) and math.isinf(float(J.r_needed(-900.0, XC["0.5"], 0.9)))


def test_t9_hold_compares_with_the_larger_of_the_two():
    s, nz = "0.5", "보통"
    c, thr = J.d_crit(nz, 10), J.q_crit(nz)
    D = L.step_mV(0.9, XC[s], [(0.03, XT)]) + c                                                          # r_D = 0.03 이 되는 전압
    G = np.array([0.03 - thr - 1e-6, 0.03 - thr + 1e-6])
    assert J.rungs("chg", np.full(2, D), G, XC[s], 0.9, nz, 10)["hold"].tolist() == [True, False]
    D = L.step_mV(0.9, XC[s], [(0.10, XT)]) + c                                                          # 큰 몫에서는 1.3 배가 이긴다
    G = np.array([0.10 / 1.3 - 1e-6, 0.10 / 1.3 + 1e-6])
    a = J.rungs("chg", np.full(2, D), G, XC[s], 0.9, nz, 10)
    assert a["hold"].tolist() == [True, False] and a["r3"].tolist() == [False, True] and a["r2"].tolist() == [False, True]
    assert not J.rungs("chg", np.array([c - 0.1]), np.array([-1.0]), XC[s], 0.9, nz, 10)["hold"].any()     # 문턱 아래면 보류도 없다


def test_t9_rung_three_implies_rung_two():
    rng = np.random.default_rng(3)
    for app in ("chg", "dis"):
        for nz in NZ:
            r = J.rungs(app, rng.uniform(-60, 60, 5000), rng.uniform(-0.02, 0.15, 5000), XC["0.2"], 0.9, nz, 10)
            assert r["r3"].sum() > 50 and not np.any(r["r3"] & ~r["r2"]) and not np.any(r["r2"] & r["hold"])


@pytest.mark.parametrize("nz", NZ)
def test_t9_draws_match_the_closed_form(nz):
    n = 20000
    for app, sg in (("chg", 1), ("dis", -1)):
        c, s = J.d_crit(nz, 10), J.sigma(nz, 10)
        for off, G in ((0.0, 0.2), (0.8, 0.2), (-1.0, 0.2), (30.0 / s, 0.02)):
            D = sg * (c + off * s)
            for push in (+1, -1):
                p = J.p_claim(app, D, G, XC["0.5"], 0.9, nz, 10, push)
                f = J.rate(app, D, G, XC["0.5"], 0.9, nz, 10, push, key=f"{app}{off}{push}", n=n)
                assert abs(p - f) <= 3 * math.sqrt(max(p * (1 - p), 1e-4) / n) + 1e-9, (app, off, push, p, f)
        plain = J.p_claim(app, sg * (c + 0.8 * s), 5.0, XC["0.5"], 0.9, nz, 10, 0)
        assert abs(plain - 0.5 * (1 + math.erf(0.8 / math.sqrt(2)))) <= 1e-6                              # 보류가 없으면 Φ


# ---------------------------------------------------------------------------------------------- T10 잡음
def test_t10_noise_is_reproducible_and_depends_on_truth_and_set():
    a, b = J.noise("t1", "보통", 1000), J.noise("t1", "보통", 1000)
    assert a.shape == (2, 1000) and np.array_equal(a, b)
    assert not np.array_equal(a, J.noise("t2", "보통", 1000)) and not np.array_equal(a, J.noise("t1", "비관", 1000))
    assert abs(np.corrcoef(a)[0, 1]) < 0.12


def test_t10_drift_is_multiplied_by_the_rest_time():
    assert abs(J.sigma("비관", 2) - math.hypot(1.0, 0.2)) <= 1e-15 and abs(J.sigma("비관", 10) - math.hypot(1.0, 1.0)) <= 1e-15
    assert J.sigma("낙관", 2) == J.sigma("낙관", 10) == 0.1


def test_t10_offset_is_added_against_us():
    for nz in NZ:
        c, d, s = J.d_crit(nz, 10), J.NOISE[nz]["delta"], J.sigma(nz, 10)
        for app, sg in (("chg", 1), ("dis", -1)):
            lie, true = _row(app=app, group="N2", ret=(), rw=30.0, D10=sg * (c - d), G=0.3), _row(app=app, ret=((0.3, XT if sg > 0 else X0),), D10=sg * (c + d), G=0.3)
            assert abs(J.rate_row(lie, nz, 10, n=20000) - 0.5) < 0.012 and abs(J.rate_row(true, nz, 10, n=20000) - 0.5) < 0.012
            z = J.observe(0.0, 0.0, nz, 10, +1 * sg, "k", 20000)[0]
            assert abs(np.mean(z) - sg * d) < 0.03 * s


# ---------------------------------------------------------------------------------------------- T13 거짓 주장 세기
def test_t13_truth_of_the_claim():
    t = J.claim_is_true
    assert t(_row("chg", ret=((0.05, XT),))) and not t(_row("chg", ret=((0.05, X0),))) and t(_row("dis", ret=((0.05, X0),))) and not t(_row("dis", ret=((0.05, XT),)))
    assert t(_row("chg", group="G3", ret=((0.08, X0), (0.02, XT)))) and t(_row("dis", group="G3", ret=((0.02, X0), (0.08, XT))))
    for soc, s, up, down in (("0.5", XC["0.8"], True, False), ("0.5", XC["0.2"], False, True)):
        assert t(_row("chg", soc, group="G2", ret=((0.05, s),))) is up and t(_row("dis", soc, group="G2", ret=((0.05, s),))) is down
    x = XC["0.5"]
    assert t(_row("chg", "0.5", group="G2", ret=((0.05, x),), xc=x + 1e-3)) and not t(_row("chg", "0.5", group="G2", ret=((0.05, x),), xc=x - 1e-3))   # 이름표가 아니라 실제 x_c
    for lag in (XT, X0):                                                                               # 이어져 있던 무리는 못 따라왔어도 거짓
        assert not t(_row("chg", group="N2", ret=(), rw=100.0, xhold=lag)) and not t(_row("dis", group="N3", ret=(), fw=1e-4, xhold=lag))


def test_t13_names_point_opposite_ways():
    x = XC["0.5"]
    assert J.lagged("chg", x - 0.1, x) and not J.lagged("chg", x + 0.1, x) and J.lagged("dis", x + 0.1, x) and not J.lagged("dis", x - 0.1, x)
    assert J.lagged("chg", x, x) and J.lagged("dis", x, x)                                             # '넘어서지 못한'


def test_t13_slowest_passing_value():
    f = J.last_pass
    assert f({1: True, 3: True, 10: True, 30: False, 100: True}, (1, 3, 10, 30, 100)) == 10
    assert f({1: False, 3: True, 10: True}, (1, 3, 10)) is None and f({1: True, 3: True, 10: True}, (1, 3, 10)) == 10
    assert f({1e-2: True, 1e-3: True, 1e-4: False, 1e-6: True}, (1e-2, 1e-3, 1e-4, 1e-6)) == 1e-3


N2D = {  # §4-8 의 N2 표 (손셈 · mV): r_w 1 · 3 · 10 · 30 · 100 | f_w 10⁻² · 10⁻³ · 10⁻⁴ · 10⁻⁶ → r_P · f_P (낙관 · 보통 · 비관)
    ("chg", "0.8"): ((0, -1.69, -12.84, -11.87, 0.19), (-4.40, -11.39, -21.45, -34.94), (100, 100, 100), (1e-6, 1e-6, 1e-6)),
    ("chg", "0.5"): ((-0.04, -2.19, -6.14, 0.86, 11.82), (-6.60, -15.84, -20.15, -11.51), (10, 30, 30), (1e-6, 1e-6, 1e-6)),
    ("chg", "0.2"): ((-0.04, -0.97, -0.12, 8.83, 18.46), (-5.89, -7.08, -7.09, 0.23), (10, 10, 10), (1e-6, 1e-6, 1e-6)),
    ("dis", "0.8"): ((0, 0.17, -2.14, -17.06, -35.71), (2.93, -0.40, -8.27, -27.56), (3, 3, 10), (1e-2, 1e-3, 1e-3)),
    ("dis", "0.5"): ((0.01, 0.68, 3.06, -2.55, -12.69), (2.83, 7.25, 6.74, -6.11), (10, 10, 30), (1e-4, 1e-4, 1e-4)),
    ("dis", "0.2"): ((0.07, 2.13, 7.77, 5.83, -1.33), (4.96, 10.08, 13.28, 4.87), (30, 30, 100), (1e-6, 1e-6, 1e-6))}
RW, FW = (1.0, 3.0, 10.0, 30.0, 100.0), (1e-2, 1e-3, 1e-4, 1e-6)


def _cell(app, soc):
    """판정 한 칸에 필요한 truth 를 계단 식 · 손셈 표로 채운 가짜 표"""
    dr, df, _, _ = N2D[app, soc]
    good, other = (XT, X0) if app == "chg" else (X0, XT)
    rows = [_row(app, soc, "N0", (), D10=0.0, G=0.0), _row(app, soc, "N1", (), D10=0.0, G=0.002), _row(app, soc, "N4", (), D10=0.0, G=0.0, kind="D01")]
    rows += [_row(app, soc, "N2", (), D10=d, G=0.05, rw=w, xhold=good) for w, d in zip(RW, dr)]                     # 이름이 '못 따라옴' 이어도 판정에는 든다
    rows += [_row(app, soc, "N2", (), D10=d, G=0.05, fw=w, xhold=good) for w, d in zip(FW, df)]
    rows += [_row(app, soc, "N3", (), D10=-5.0 if app == "chg" else 5.0, G=0.05, rw=10.0), _row(app, soc, "N3", (), D10=-5.0 if app == "chg" else 5.0, G=0.05, fw=1e-4)]
    rows += [_row(app, soc, "G1", ((r, s),)) for r in (0.002, 0.01, 0.05, 0.10) for s in (good, other)]
    return rows


@pytest.mark.parametrize("app, soc", list(N2D))
def test_t13_judging_a_cell_reproduces_the_predicted_table(app, soc):
    lim = {("chg", "0.8"): (0.28, 1.29, 5.2), ("chg", "0.5"): (0.18, 0.80, 3.1), ("chg", "0.2"): (0.14, 0.62, 2.5),
           ("dis", "0.8"): (0.07, 0.32, 1.3), ("dis", "0.5"): (0.17, 0.79, 3.3), ("dis", "0.2"): (0.52, 2.39, 10.0)}[app, soc]
    readable = {("chg", "0.8"): (1, 1, 0), ("chg", "0.5"): (0, 1, 1), ("chg", "0.2"): (0, 0, 0), ("dis", "0.8"): (0, 0, 0), ("dis", "0.5"): (0, 0, 0), ("dis", "0.2"): (1, 1, 0)}[app, soc]
    rows = _cell(app, soc)
    for i, nz in enumerate(NZ):
        c = J.judge_cell(rows, app, soc, nz, need={r["id"] for r in rows})
        assert c["status"] == "판정" and (c["r_P"], c["f_P"]) == (N2D[app, soc][2][i], N2D[app, soc][3][i]) and c["rule1a"] and c["rung3"]
        assert abs(100 * c["r_star_solved"] - lim[i]) <= (0.0051 if nz != "비관" else 0.51 if lim[i] == 10.0 else 0.051)     # 설계서가 적은 자릿수까지
        assert c["r_star"] == min(r for r in (0.002, 0.01, 0.05, 0.10) if r >= c["r_star_solved"]) if c["r_star_solved"] <= 0.1 else c["r_star"] is None
        assert c["readable"] is bool(readable[i])
        assert c["rung2"] is True


def test_t13_rung_two_uses_the_worse_offset_sign():
    c, d = J.d_crit("보통", 10), J.NOISE["보통"]["delta"]
    for app in ("chg", "dis"):
        for sg in (1, -1):
            assert abs(J.rate2_row(_row(app, group="N0", ret=(), D10=sg * (c - d), G=0.3), "보통", 10, n=20000) - 0.5) < 0.012


def test_t13_missing_truths_make_the_cell_undecided():
    rows = _cell("chg", "0.8"); need = {r["id"] for r in rows}
    for k in (0, 5, 12, 14):
        c = J.judge_cell(rows[:k] + rows[k + 1:], "chg", "0.8", "보통", need=need)
        assert c["status"] == "미판정" and not c["readable"] and not c["rung3"] and rows[k]["id"] in c["missing"]
    bad = [dict(r) for r in rows]; bad[5]["D10"] = float("nan")
    assert J.judge_cell(bad, "chg", "0.8", "보통", need=need)["status"] == "미판정"


def test_t13_first_group_blocks_rung_three_and_no_passing_value_blocks_it_too():
    rows = _cell("chg", "0.8"); need = {r["id"] for r in rows}
    j = lambda rr, **k: J.judge_cell(rr, "chg", "0.8", "보통", need=need, **k)
    worse = [dict(r, D10=6.0, G=0.2) if r["group"] == "N1" else r for r in rows]
    c = j(worse)
    assert not c["rule1a"] and not c["rung3"] and not c["readable"] and [i for i in c["fail_a"] if "N1" in i] and not c["rung2"]
    opp = [dict(r, D10=6.0) if r["group"] == "G1" and r["ret"] == [(0.05, X0)] else r for r in rows]
    assert not j(opp)["rule1a"] and j(opp)["rung2"]                                                     # 2 단은 N0 · N1 · N4 만 본다
    neg = [dict(r, D10=-6.0, G=0.2) if r["group"] == "N0" else r for r in rows]
    assert j(neg)["rule1a"] and not j(neg)["rung2"]                                                     # 부호가 반대면 3 단은 안 걸리고 2 단만 걸린다
    for w in (dict(rw=1.0), dict(fw=1e-2)):
        k = [dict(r, D10=9.0, G=0.2) if r["group"] == "N2" and all(r[a] == b for a, b in w.items()) else r for r in rows]
        c = j(k)
        assert (c["r_P"] is None) == ("rw" in w) and (c["f_P"] is None) == ("fw" in w) and not c["rung3"] and not c["readable"]
    n3 = [dict(r, D10=9.0, G=0.2) if r["group"] == "N3" and r["rw"] == 10.0 else r for r in rows]
    assert j(n3)["r_P"] == 3.0 and j(n3)["rung3"] and not j(n3)["readable"]                             # N3 도 그 값이 통과했는지에 든다
    out = [dict(r, D10=9.0, G=0.2) if r["group"] == "N4" else r for r in rows]
    assert not j(out)["rule1a"] and j(out, exclude={r["id"] for r in out if r["group"] == "N4"})["rule1a"]   # S5 (b) 가 실패하면 뺀다


def test_t13_opposite_and_two_hour_rows_are_not_mixed_into_the_main_reading():
    rows = _cell("chg", "0.8"); need = {r["id"] for r in rows}
    short = [_row("chg", "0.8", "N2", (), D10=40.0, G=0.3, rw=1.0, t1=2.0), _row("dis", "0.8", "N2", (), D10=40.0, G=0.3, rw=1.0), _row("chg", "0.5", "N2", (), D10=40.0, G=0.3, rw=1.0)]
    a, b = J.judge_cell(rows, "chg", "0.8", "보통", need=need), J.judge_cell(rows + short, "chg", "0.8", "보통", need=need)
    assert a["r_P"] == b["r_P"] == 100
    slow = _row("chg", "0.8", "G1", ((0.05, XT),), fr=0.1, D10=0.0)                                     # f_r 0.1 은 r* 에 안 든다
    assert J.judge_cell(rows + [slow], "chg", "0.8", "보통", need=need)["r_star"] == a["r_star"]
    d2 = [dict(r, D2=0.0) for r in rows]
    assert J.judge_cell(d2, "chg", "0.8", "보통", need=need, t2=2)["r_star"] is None                     # 2 h 표는 D2 를 읽는다


def test_t13_detection_grid_must_hold_for_every_larger_share():
    assert J.r_star_grid({0.002: 0.95, 0.01: 0.5, 0.05: 0.95, 0.10: 0.99}) == 0.05 and J.r_star_grid({0.002: 0.1, 0.01: 0.2, 0.05: 0.3, 0.10: 0.89}) is None
    assert J.r_star_grid({0.002: 0.95, 0.01: 0.90, 0.05: 0.95, 0.10: 0.99}) == 0.002


def test_t13_offsets_outside_the_assumption():
    want = {("chg", "0.8"): 0.06, ("chg", "0.2"): 0.40, ("dis", "0.8"): 0.99}
    for (app, soc), p in want.items():
        got = J.p_claim(app, 0.0, 0.0, XC[soc], 0.9, "보통", 10, 1 if app == "chg" else -1, delta=10.0)
        assert (got <= p + 0.005) if p == 0.06 else abs(got - p) <= 0.0101
    assert abs(J.p_claim("dis", 0.0, 0.0, XC["0.2"], 0.9, "보통", 10, -1, delta=5.0) - 0.08) <= 0.0101
    assert J.p_claim("chg", 0.0, 0.0, XC["0.5"], 0.9, "보통", 10, 1, delta=5.0) >= 0.87


def test_t13_smallest_share_that_makes_a_false_claim():
    x = XC["0.5"]
    w = J.w_flip("chg", XT, x, "보통", 10)
    D = 1e3 * (L.U(((0.9 - w) * x + w * XT) / 0.9) - L.U(x))
    assert abs(D - (J.d_crit("보통", 10) - 0.5 - 1.6448536 * J.sigma("보통", 10))) <= 1e-6 and J.w_flip("chg", X0, x, "보통", 10) is None and J.w_flip("dis", X0, x, "보통", 10) > 0


def test_t13_composition_interval_covers_the_truth():
    r = _row("chg", "0.5", "G1", ((0.05, XT),))
    c = J.coverage(r, "보통", 10, n=4000)
    assert c["n"] > 3000 and 0.90 <= c["cover"] <= 1.0 and abs(c["s_true"] - XT) <= 1e-12
    assert J.coverage(_row("chg", "0.5", "G1", ((0.01, XT),)), "보통", 10, n=1000) is None                # 읽은 r 이 0.04 에 못 미친다
    m = J.coverage(_row("chg", "0.5", "G3", ((0.02, X0), (0.08, XT))), "낙관", 10, n=1000)
    assert abs(m["s_true"] - (0.02 * X0 + 0.08 * XT) / 0.10) <= 1e-12
    s = J.sigma_s(0.05, XC["0.5"] - 0.02, XC["0.5"], 0.9, "보통", 10)
    sv, k = math.hypot(J.sigma("보통", 10), 0.5) * 1e-3, 0.9 / 0.05
    assert abs(s - math.hypot((1 + k) * sv / abs(L.dU(XC["0.5"] - 0.02)), 0.02 * k / 0.05 * math.sqrt(2) * 2e-3)) <= 1e-12
    biased = dict(r, D10=r["D10"] - 8.0)                                                                 # 전압이 덜 올랐으면 담지 못한다
    assert J.coverage(biased, "낙관", 10, n=1000)["cover"] < 0.05


def _cover_by_hand(row, nz, push, n=60000):
    """담는 비율을 판정기의 뽑기 · 문턱 함수를 쓰지 않고 다시 센 것 (보류가 걸리지 않는 truth 에만 쓴다). push = 어긋남을 넣는 방향"""
    a = {"낙관": (0.1, 0.0, 0.05, 1e-4), "보통": (0.3, 0.02, 0.5, 2e-3), "비관": (1.0, 0.1, 2.0, 5e-3)}[nz]
    rng, sg = np.random.default_rng(20261228), math.hypot(a[0], 10 * a[1])
    d, g = row["D10"] + push * a[2] + sg * rng.standard_normal(n), row["G"] + math.sqrt(2) * a[3] * rng.standard_normal(n)
    use = (d * (1 if row["app"] == "chg" else -1) > 5 * sg + a[2]) & (g >= 0.04)
    d, g, xc, qb = d[use], g[use], row["xc"], row["qb"]
    xm = L.x_of_U(L.U(xc) + d * 1e-3); s = xm + (xm - xc) * qb / g
    half = 2 * np.hypot((1 + qb / g) * math.hypot(sg, a[2]) * 1e-3 / np.abs(L.dU(xm)), (xm - xc) * qb / g ** 2 * math.sqrt(2) * a[3])
    want = sum(r * c for r, c in row["ret"]) / sum(r for r, _ in row["ret"])
    return float(np.mean(np.abs(s - want) <= half))


# 어긋남은 '늘 불리한 쪽 부호로 넣는다' (설계서 §4-5) — 담는 비율도 두 쪽 가운데 낮은 쪽이다. 첫 판정 (run/61) 은 검출에 불리한 쪽 하나만 넣었고, 따로 짠 검산이 찾았다 (첫 줄이 그 반례다).
@pytest.mark.parametrize("app,soc,comp,d,g,worse", [("chg", "0.8", XT, 0.971, 0.940, 1), ("chg", "0.5", XT, 0.984, 0.934, 1), ("dis", "0.8", X0, 0.988, 0.927, -1),       # 용량이 덜 는 쪽이 크면 주장 쪽이 나쁘다
                                                    ("dis", "0.2", X0, 0.692, 0.927, 1), ("dis", "0.5", X0, 0.929, 0.927, 1), ("chg", "0.2", XT, 1.0, 1.0, -1)])              # 전압이 덜 간 쪽이 크면 반대쪽이 나쁘다
def test_t13_composition_interval_is_judged_at_the_worse_offset_side(app, soc, comp, d, g, worse):
    r = _row(app, soc, "G1", ((0.10, comp),), G=0.10 * g)
    r["D10"] = r["D2"] = d * r["D10"]
    hand = {p: _cover_by_hand(r, "보통", p) for p in (1, -1)}
    assert hand[worse] < hand[-worse] - 0.004, hand
    c = J.coverage(r, "보통", 10, n=20000)
    assert abs(c["cover"] - hand[worse]) < 0.012, (c, hand)
    assert c["side"] == ("주장 쪽" if worse == J.SIGN[app] else "반대쪽")


def test_t13_composition_side_without_enough_draws_is_left_out():
    """한쪽으로 밀면 3 단이 거의 안 나오는 truth — 나오는 쪽만으로 센다"""
    r = _row("chg", "0.8", "G1", ((0.10, XT),))
    r["D10"] = J.d_crit("보통", 10) + 0.05
    against = J.observe(r["D10"], r["G"], "보통", 10, -1, r["id"], 1000)[0]
    assert np.mean(against > J.d_crit("보통", 10)) > 0.05                                                                  # 이 truth 는 두 쪽 다 5 % 를 넘는다
    r2 = dict(r, D10=J.d_crit("보통", 10) - 0.35)
    assert np.mean(J.observe(r2["D10"], r2["G"], "보통", 10, -1, r2["id"], 1000)[0] > J.d_crit("보통", 10)) < 0.05
    c = J.coverage(r2, "보통", 10, n=1000)
    assert c is not None and c["side"] == "주장 쪽"


def test_t13_composition_rung_needs_every_truth():
    """4 단은 truth 하나하나에서 본다 — 하나가 못 담으면 평균이 높아도 쓰지 않는다"""
    good = [r for r in _cell("chg", "0.8") if r["group"] != "G1" or r["fr"] == 1.0]
    slow = _row("chg", "0.8", "G1", ((0.10, XT),), fr=0.1)
    slow["D10"], slow["G"] = 0.971 * slow["D10"], 0.940 * slow["G"]                                     # 검산이 찾은 칸 (접촉이 10 배 나쁜 채 돌아온 입자)
    fine = J.judge_cell(good, "chg", "0.8", "보통", need=set())
    assert fine["rung3"] and fine["rung4"] and min(c["cover"] for c in fine["cover"].values() if c) >= 0.90
    c = J.judge_cell(good + [slow], "chg", "0.8", "보통", need=set())
    seen = [v["cover"] for v in c["cover"].values() if v]
    assert c["rung3"] and np.mean(seen) >= 0.90 > min(seen) and c["rung4"] is False
