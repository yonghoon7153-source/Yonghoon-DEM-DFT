"""C2 시험 (설계서 DESIGN_C2_v1.md §4) — C2b 몫: Ta6 · Ta7 · Ta8 · Tb1–Tb5 와 판정 규칙의 경계값 (Tb6 — 덧붙임).
RED 를 먼저 본다. C2a 의 Ta1–Ta5 는 C2a 를 시작할 때 이 파일에 덧붙인다. 진단 전용 · 인용 금지."""
import os
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(os.environ["C1_COPY"]).resolve()))
sys.path.insert(0, str(HERE.parent / "c1_20261124"))
sys.path.insert(0, str(HERE))

import c2_width as W  # noqa: E402
import c2b_ocv as B   # noqa: E402


@pytest.fixture(scope="session")
def tab():
    return B.ocv_table()


# ------------------------------------------------------------------ Ta6 · 다중 시작 분류 (§2-7 · §3-4 의 3)
def _rows(chi2, u):
    return [{"i": i, "warm": False, "chi2": c, "coord": (x, 0.0)} for i, (c, x) in enumerate(zip(chi2, u))]


def test_ta6_multistart_three_classes_and_other():
    c = W.classify_multistart
    assert c(_rows([5.0] * 8, [0.10] * 8), spread_tol=0.05)["cls"] == "unique_min"
    assert c(_rows([5.0] * 8, [0.0, 0.1] * 4), spread_tol=0.05)["cls"] == "flat_valley"
    r = c(_rows([5.0] + [9.0] * 7, [0.1] + [0.4] * 7), spread_tol=0.05)
    assert r["cls"] == "multimodal" and r["n_near"] == 1
    assert c(_rows([5.0] * 3 + [9.0] * 5, [0.1] * 3 + [0.4] * 5), spread_tol=0.05)["cls"] == "other"


def test_ta6_near_window_is_one_chi2_unit_and_tol_scales_with_m():
    c = W.classify_multistart
    assert c(_rows([5.0, 6.0] + [7.0] * 6, [0.0] * 8), spread_tol=0.05)["n_near"] == 2      # 경계 포함
    rows = _rows([5.0] * 8, [0.0, 0.02] * 4)
    assert c(rows, spread_tol=0.05)["cls"] == "unique_min"
    assert c(rows, spread_tol=0.2 * 0.05)["cls"] == "flat_valley"                              # 0.2·m (m 0.05)


def test_ta6_warm_start_is_refused():
    rows = _rows([5.0] * 8, [0.1] * 8)
    rows[0]["warm"] = True
    with pytest.raises(ValueError):
        W.classify_multistart(rows, spread_tol=0.05)


# ------------------------------------------------------------------ Ta7 · seed 규칙 · 짝 실현
def test_ta7_seed_rule_matches_c1_and_keys_differ():
    import hashlib
    k = B.noise_key("H|u_x0|0.10", 1e-4, 3)
    assert B.seed_of(k) == 101 + int(hashlib.sha1(k.encode()).hexdigest()[:6], 16)
    keys = {B.noise_key(c["key"], s, r) for c in B.truth_cases() for s in (1e-4, 1e-3) for r in range(5)}
    assert len(keys) == 32 * 2 * 5


def test_ta7_same_key_same_noise_other_key_other_noise(tab):
    c = [x for x in B.truth_cases() if x["key"] == "H|u_x0|0.10"][0]
    a, b, d = B.make_data(c, 1e-3, 1, tab), B.make_data(c, 1e-3, 1, tab), B.make_data(c, 1e-3, 2, tab)
    assert np.array_equal(a["V"], b["V"]) and a["qobs"] == b["qobs"]
    assert not np.array_equal(a["V"], d["V"]) and a["qobs"] != d["qobs"]


# ------------------------------------------------------------------ Ta8 · 두 갈래 폭 측정
LB5, UB5 = np.array([0.8, -0.5, 0.8, -0.5, 0.0]), np.array([1.6, 0.0, 1.6, 0.0, 0.5])
BEST5 = np.array([1.2, -0.25, 1.2, -0.2, 0.25])


def _ridge(eps):
    """bms-balancing/tests/test_review_findings.py `_Ridge` 를 옮긴 고정물: p0 = 1 + 0.8·p4 위에서 평평하다 (참 폭 0.4)."""
    return lambda p: 1.0 + ((p[0] - (1.0 + 0.8 * p[4])) / eps) ** 2


def _cloud(obj, limit, n=400, seed=0):
    rng = np.random.default_rng(seed)
    q = np.clip(BEST5 + rng.normal(0, 0.02, (n, 5)) * (UB5 - LB5), LB5, UB5)
    v = [x[0] for x in q if obj(x) <= limit] + [BEST5[0]]
    return max(v) - min(v)


@pytest.mark.parametrize("eps,frac", [(1e-2, 0.9), (1e-8, 0.375)])
def test_ta8_ridge_with_and_without_volume(eps, frac):
    obj = _ridge(eps)
    w = W.two_way_width(obj, lambda p: float(p[0]), BEST5, 1.0, 0.01, LB5, UB5, seeds=[], seed=0)
    assert w["is_lower_bound"] is True
    assert w["span"] > frac * 0.4, w
    assert w["span"] > 5 * _cloud(obj, 1.01)
    assert w["span"] <= 0.4 + 0.2 * eps + 1e-6            # 참 폭 = 0.4 + 2·√0.01·eps (한계 = 최솟값 + 0.01)


def test_ta8_branch_a_alone_reaches_the_ends():
    """제약 최적화 갈래만으로도 굽은 골짜기 (부피 있음) 의 폭 0.9 이상 — 시작점 범위로 대신하지 못하게."""
    w = W.near_optimal_extrema(_ridge(1e-2), lambda p: float(p[0]), BEST5, 1.01, LB5, UB5, seeds=[], seed=0)
    assert w["span"] > 0.36 and w["is_lower_bound"] is True


def test_ta8_union_takes_the_wider_end(monkeypatch):
    """합집합 — 어느 갈래가 더 멀리 가든 바깥 끝을 쓴다."""
    obj, best = (lambda p: 1.0), BEST5
    for wide in ("a", "b"):
        r = {"a": {"min": 1.0, "max": 1.1, "span": 0.1}, "b": {"min": 1.0, "max": 1.1, "span": 0.1}}
        r[wide] = {"min": 0.9, "max": 1.3, "span": 0.4}
        monkeypatch.setattr(W, "near_optimal_extrema", lambda *a, _r=r, **k: _r["a"])
        monkeypatch.setattr(W, "mode_profile_extrema", lambda *a, _r=r, **k: _r["b"])
        w = W.two_way_width(obj, lambda p: float(p[0]), best, 1.0, 0.01, LB5, UB5, seeds=[], seed=0)
        assert (w["min"], w["max"]) == (0.9, 1.3) and w["span"] == pytest.approx(0.4)


def test_ta8_union_of_branches_and_refusals():
    obj = _ridge(1e-2)
    w = W.two_way_width(obj, lambda p: float(p[0]), BEST5, 1.0, 0.01, LB5, UB5, seeds=[], seed=0)
    assert w["min"] == min(w["a"]["min"], w["b"]["min"]) and w["max"] == max(w["a"]["max"], w["b"]["max"])
    with pytest.raises(ValueError):
        W.two_way_width(obj, lambda p: float(p[0]), np.array([np.nan, 0, 1, 0, 0.1]), 1.0, 0.01, LB5, UB5, seeds=[], seed=0)
    with pytest.raises(RuntimeError):                       # best 가 한계 밖 = 기준값이 이 점의 값이 아니다
        W.two_way_width(obj, lambda p: float(p[0]), BEST5 + np.array([0.3, 0, 0, 0, 0]), 1.0, 0.01, LB5, UB5, seeds=[], seed=0)


# ------------------------------------------------------------------ 격자 구간 (§3-4 의 1 · §12-3 의 5)
def test_grid_interval_analytic_single_piece_and_point():
    g = np.round(np.arange(0, 0.5005, 0.001), 6)
    s0, sig = 0.2, 0.01
    r = W.grid_interval(g, ((g - s0) / sig) ** 2 + 7.0, 3.84)
    assert r["n_pieces"] == 1 and r["lo"] == pytest.approx(0.181) and r["hi"] == pytest.approx(0.219)   # 1.9596σ = 0.0196
    assert r["width"] == pytest.approx(0.038)
    r = W.grid_interval(g, ((g - s0) / 1e-5) ** 2, 3.84)
    assert (r["lo"], r["hi"], r["width"], r["n_in"]) == (0.2, 0.2, 0.0, 1)


def test_grid_interval_two_pieces_and_walls():
    g = np.round(np.arange(0, 0.5005, 0.001), 6)
    v = np.minimum(((g - 0.1) / 0.01) ** 2, ((g - 0.4) / 0.01) ** 2 + 1.0)
    r = W.grid_interval(g, v, 3.84)
    assert r["n_pieces"] == 2 and r["width"] == pytest.approx(0.038 + 0.032) and not r["wall_lo"] and not r["wall_hi"]
    r = W.grid_interval(g, np.zeros_like(g), 3.84)
    assert r["wall_lo"] and r["wall_hi"] and r["width"] == pytest.approx(0.5) and r["n_in"] == 501
    assert W.overlap(r["pieces"], 0.0, 0.1) == pytest.approx(0.1)
    assert W.overlap([(0.02, 0.05), (0.08, 0.3)], 0.0, 0.1) == pytest.approx(0.05)


# ------------------------------------------------------------------ Tb1 · 장부
def test_tb1_li_is_conserved_for_every_case():
    cases = B.truth_cases()
    assert len(cases) == 32
    for c in cases:
        L = B.ledger(c)
        tot = L["connected"] + L["isolated"] + L["dead"] + L["plated"] + L["lost"]
        assert abs(tot - B.X0) <= 1e-12 * B.X0, (c["key"], tot)


def test_tb1_buckets_by_hand():
    dx = B.X0 - B.XT
    L = {c["key"]: B.ledger(c) for c in B.truth_cases()}
    assert L["F|u_x0|0.10"]["isolated"] == pytest.approx(0.1 * B.X0, rel=1e-14)
    assert L["F|u_xtop|0.10"]["isolated"] == pytest.approx(0.1 * B.XT, rel=1e-14)
    assert L["F|u_xtop|0.10"]["plated"] == pytest.approx(dx, rel=1e-14)               # 고립 입자도 x_top 까지 내줬다
    assert L["F|l_de|0.10"]["plated"] == pytest.approx(0.9 * dx + 0.1 * B.X0, rel=1e-14)
    assert L["F|l_li|0.10"]["dead"] == pytest.approx(0.1 * B.X0, rel=1e-14)
    assert L["F|lam|0.10"]["lost"] == pytest.approx(0.1 * dx, rel=1e-14)
    assert L["F|pair|0.10"]["lost"] == pytest.approx(0.1 * B.X0, rel=1e-14)
    assert L["F|pair|0.10"]["plated"] == pytest.approx(L["F|u_x0|0.10"]["plated"], rel=1e-13)


# ------------------------------------------------------------------ Tb2 · 관측 사상
def test_tb2_model_map():
    dx = B.X0 - B.XT
    p, xe, qe = B.model_map((0.1, 0.2, 0.05), "F")
    assert p == pytest.approx(0.72) and qe == pytest.approx(0.67) and xe == pytest.approx(B.X0 - 0.05 * dx / 0.72)
    assert B.model_map((0.1, 0.2, 0.05), "H") == pytest.approx((0.72, B.X0, 0.72))
    assert B.model_map((0.1, 0.2, 0.03), "F") == pytest.approx(B.model_map((0.2, 0.1, 0.03), "F"))
    a = 1 - 0.72 / 0.95
    assert B.model_map((0.05, a, 0.0), "H")[0] == pytest.approx(0.72, rel=1e-14)


def test_tb2_identity_pair_same_data(tab):
    c = {x["key"]: x for x in B.truth_cases()}
    for m in ("0.05", "0.10", "0.20"):
        q1, v1, e1 = B.clean_curve(c[f"F|u_x0|{m}"], tab)
        q2, v2, e2 = B.clean_curve(c[f"F|pair|{m}"], tab)
        assert np.array_equal(q1, q2) and np.max(np.abs(v1 - v2)) <= 1e-12 and abs(e1 - e2) <= 1e-12


# ------------------------------------------------------------------ Tb3 · OCP 표
def test_tb3_table_matches_ocp_function(tab):
    rng = np.random.default_rng(1)
    x = np.concatenate([rng.uniform(B.XT, B.X0, 1500), tab.mid(first=50, last=50)])
    U = np.array([B.ocp_exact(t) for t in x])
    assert tab.n == 20001
    assert np.max(np.abs(tab(x)[0] - U)) <= 1e-7
    h = 1e-7
    y = rng.uniform(B.XT + 0.01, 0.98, 200)
    assert np.allclose(tab(y)[1], (tab(y + h)[0] - tab(y - h)[0]) / (2 * h), rtol=1e-5, atol=1e-6)


# ------------------------------------------------------------------ Tb4 · 유한 Li 잘라내기
def test_tb4_li_limited_and_cathode_limited_ends():
    c = {x["key"]: x for x in B.truth_cases()}
    dx = B.X0 - B.XT
    assert B.truth_end(c["F|lam|0.20"])["limited_by"] == "li" and B.truth_end(c["F|lam|0.20"])["qend"] == pytest.approx(0.8)
    assert B.truth_end(c["F|lam|0.20"])["x_end"] == pytest.approx(B.X0 - 0.2 * dx)
    assert B.truth_end(c["F|u_xtop|0.20"])["limited_by"] == "cathode" and B.truth_end(c["F|u_xtop|0.20"])["qend"] == pytest.approx(0.8)
    assert B.truth_end(c["F|l_de|0.20"])["limited_by"] == "cathode"
    assert B.truth_end(c["H|l_de|0.20"])["qend"] == pytest.approx(0.8)


def test_tb4_sampling_and_early_end_fill(tab):
    c = {x["key"]: x for x in B.truth_cases()}
    q, v, e = B.clean_curve(c["F|lam|0.20"], tab)
    assert q.size == 400 and q[0] == pytest.approx(0.001) and q[-1] == pytest.approx(0.799) and e == pytest.approx(0.8)
    assert v[-1] > 3.4                                                                   # Li 한정: 전압이 아직 높다
    m = B.model_v(q, (0.0, 0.0, 0.3), "F", tab)                                            # 모형이 0.7 에서 끝난다
    assert np.all(m[q > 0.7] == 3.0) and np.all(m[q < 0.7] > 3.4)
    assert np.max(np.abs(B.model_v(q, (0.0, 0.0, 0.2), "F", tab) - v)) <= 1e-12


# ------------------------------------------------------------------ 목적함수의 기울기 · Tb5 프로파일
def test_chi2_gradient_matches_numeric(tab):
    c = [x for x in B.truth_cases() if x["key"] == "F|lam|0.10"][0]
    obj = B.Chi2(B.make_data(c, 1e-3, 0, tab), tab)
    for q in ([0.03, 0.02, 0.0503], [0.2, 0.1, 0.0], [0.0, 0.0, 0.0995]):
        q = np.array(q)
        f, g = obj.fg(q)
        assert f == pytest.approx(obj(q), rel=1e-13)
        for i in range(3):
            d = np.zeros(3); d[i] = 1e-7
            n = (obj(q + d) - obj(q - d)) / 2e-7
            assert g[i] == pytest.approx(n, rel=2e-4, abs=1e-3 * max(1.0, abs(g).max()) * 1e-3)


@pytest.mark.parametrize("key", ["H|u_x0|0.10", "F|l_li|0.05"])
def test_tb5_profile_covers_the_null_direction(tab, key):
    c = [x for x in B.truth_cases() if x["key"] == key][0]
    m = c["m"]
    obj = B.Chi2(B.make_data(c, 1e-4, 0, tab), tab)
    best = B.global_best(obj, seed=3)
    for mode in ("u", "l"):
        r = B.mode_interval(obj, mode, best)
        assert r["lo"] == 0.0 and r["n_pieces"] == 1 and m - 0.001 - 1e-9 <= r["hi"] <= m + 1e-9, (mode, r)
    a = B.mode_interval(obj, "a", best)
    assert a["lo"] <= m <= a["hi"] and a["width"] <= 0.1 * m
    lam = B.mode_interval(obj, "lam", best)
    if c["board"] == "H":
        assert (lam["lo"], lam["hi"], lam["n_in"]) == (0.0, 0.5, 501)
    else:
        assert lam["lo"] == 0.0 and lam["width"] <= 0.001 + 1e-9


# ------------------------------------------------------------------ Tb6 · 판정 규칙의 경계값 (§3-6)
def _iv(lo, hi):
    return {"pieces": [(lo, hi)], "lo": lo, "hi": hi, "width": hi - lo, "n_pieces": 1, "n_in": 1, "wall_lo": False, "wall_hi": False}


def test_tb6_rule_boundaries():
    c = {x["key"]: x for x in B.truth_cases()}
    h = c["H|u_x0|0.10"]
    full = dict(_iv(0.0, 0.5), n_in=501, wall_lo=True, wall_hi=True)
    ok = {"u": _iv(0.0, 0.09), "l": _iv(0.01, 0.10), "lam": full, "a": _iv(0.095, 0.105)}
    assert B.judge(h, ok) == {"r1": True, "r2": True, "r3": True}
    assert B.judge(h, dict(ok, u=_iv(0.0, 0.0899)))["r1"] is False
    assert B.judge(h, dict(ok, a=_iv(0.095, 0.1051)))["r2"] is False                       # 폭 0.0101 > 0.1·m
    assert B.judge(h, dict(ok, a=_iv(0.101, 0.105)))["r2"] is False                        # 참값을 담지 않는다
    assert B.judge(h, dict(ok, lam=_iv(0.0, 0.499)))["r3"] is False
    f = c["F|lam|0.10"]
    iv = {"u": _iv(0, 0), "l": _iv(0, 0), "lam": _iv(0.1, 0.1), "a": _iv(0.0, 0.0)}
    assert B.judge(f, iv) == {"r1": None, "r2": True, "r3": None}
    assert B.judge(f, dict(iv, lam=_iv(0.099, 0.0999)))["r2"] is False
    assert B.judge(c["H|fresh|0.00"], dict(ok, u=_iv(0, 0), l=_iv(0, 0), a=_iv(0, 0))) == {"r1": None, "r2": None, "r3": True}


def test_tb6_harness_rule():
    assert B.harness_ok(0.10, 0.09) and not B.harness_ok(0.10, 0.0899)
    assert B.harness_ok(0.10, 0.101) and not B.harness_ok(0.10, 0.1011)
    assert B.harness_ok(0.0, 0.0004)


# ------------------------------------------------------------------ Tb7 · 묶음 판정 (덧붙임 — 결과를 보기 전)
def _fake(c, s, r):
    """규칙을 모두 만족하는 가짜 실현 한 줄."""
    m, full = c["m"], dict(_iv(0.0, 0.5), n_in=501, wall_lo=True, wall_hi=True)
    lam = full if c["board"] == "H" else (_iv(m, m) if c["mode"] == "lam" else _iv(0.0, 0.0))
    ul = _iv(0.0, 0.0) if c["mode"] in ("lam", "fresh") else _iv(0.0, m)
    a = _iv(0.0, 0.0) if c["mode"] == "lam" else _iv(m, m)
    iv = {"u": ul, "l": ul, "lam": lam, "a": a}
    row = {"key": c["key"], "sigma_V": s, "r": r, "n": 400, "chi2_min": 400.0, "chi2_lbfgs": 400.0, "p_hat": 1 - m, "lam_hat": 0.0, "iv": iv,
           "rules": B.judge(c, iv), "elapsed_s": 1.0}
    if r is not None:
        row["two_way"] = {k: {"span": iv[k]["width"], "ok": True} for k in ("u", "l", "lam", "a")}
        row["ms"] = {"cls": "flat_valley", "n_near": 8, "spread_near": m} if m > 0 else None
        row["refined"] = {"a": [truth - 1e-6, truth + 1e-6]} if (truth := B.truth_modes(c)["a"]) is not None else {}
        if c["mode"] == "lam":
            row["refined"]["lam"] = [m - 1e-6, m + 1e-6]
    return row


def _all():
    c = {x["key"]: x for x in B.truth_cases()}
    return [_fake(c[k], s, r) for k, s, r in B.jobs()]


def test_tb7_complete_and_passing():
    import c2b_judge as J
    v = J.verdict(_all())
    assert v["complete"] and v["rule_1"]["pass"] and v["rule_2"]["pass"] and v["rule_3"]["pass"] and v["identity"]["pass"] and v["sentence_allowed"]
    assert (v["rule_1"]["n"], v["rule_2"]["n"], v["rule_3"]["n"]) == (27 * 2, 30 * 2, 13 * 2)


def test_tb7_missing_or_duplicate_rows_give_no_verdict():
    import c2b_judge as J
    rows = _all()
    for bad in (rows[:-1], rows + [rows[0]], [dict(rows[0], r=7)] + rows[1:]):
        v = J.verdict(bad)
        assert not v["complete"] and not v["sentence_allowed"] and v["rule_1"]["pass"] is None


def test_tb7_one_failing_realization_fails_the_rule_and_blocks_the_sentence():
    import c2b_judge as J
    for rule, key in (("r1", "F|l_de|0.20"), ("r2", "F|lam|0.05"), ("r3", "H|fresh|0.00")):
        rows = _all()
        i = [n for n, x in enumerate(rows) if x["key"] == key and x["r"] == 3][0]
        rows[i] = dict(rows[i], rules=dict(rows[i]["rules"], **{rule: False}))
        v = J.verdict(rows)
        assert v["rule_" + rule[1]]["pass"] is False and v["rule_" + rule[1]]["failed"] == [f"{key}|sV{rows[i]['sigma_V']:g}"]
        assert not v["sentence_allowed"]


def test_tb7_noise_free_row_does_not_count():
    """잡음 0 줄은 판정에 쓰지 않는다."""
    import c2b_judge as J
    rows = _all()
    i = [n for n, x in enumerate(rows) if x["key"] == "H|u_x0|0.10" and x["r"] is None][0]
    rows[i] = dict(rows[i], rules={"r1": False, "r2": False, "r3": False})
    assert J.verdict(rows)["sentence_allowed"]


def test_tb7_harness_and_multistart_findings_are_counted_not_judged():
    import c2b_judge as J
    rows = _all()
    i = [n for n, x in enumerate(rows) if x["key"] == "H|u_x0|0.10" and x["r"] == 0][0]
    rows[i] = dict(rows[i], two_way=dict(rows[i]["two_way"], u={"span": 0.0, "ok": False}), ms=dict(rows[i]["ms"], cls="multimodal"))
    v = J.verdict(rows)
    assert v["sentence_allowed"] and v["harness"]["n_bad"] == 1 and v["multistart"]["n_not_flat"] == 1


# ------------------------------------------------------------------ Tb8 · O-pOCV 자료 만들기 (덧붙임)
def test_tb8_pocv_data_from_run_and_truncation(tab):
    import c2b_pocv as P
    qhat = np.linspace(0, 0.9973, 72001)                       # C/20 · 1 s 출력의 점 수
    V = tab(B.XT + qhat * B.DX)[0] - 0.002
    d = P.data_from_curve(qhat, V, 1e-3, "H")
    assert d["qobs"] == pytest.approx(0.9973) and d["q"][-1] == pytest.approx(0.997) and d["q"].size == 499 and d["board"] == "H"
    assert np.max(np.abs(d["V"] - (tab(B.XT + d["q"] * B.DX)[0] - 0.002))) < 1e-6
    t = P.data_from_curve(qhat, V, 1e-3, "F", cut=0.8)
    assert t["qobs"] == pytest.approx(0.8) and t["q"].size == 400
    assert P.data_from_curve(qhat, V, 1e-3, "F", cut=0.999)["qobs"] == pytest.approx(0.9973)      # 곡선이 먼저 끝나면 곡선의 끝


def test_tb8_fit_point_recovers_truth_and_is_the_global_minimum(tab):
    import c2b_pocv as P
    qhat = np.linspace(0, 1.0, 72001)
    for p, lam, board in ((0.9, 0.0, "H"), (0.9, 0.0, "F"), (1.0, 0.1, "F")):
        qh = qhat * (p - lam)
        V = tab(np.minimum(B.XT + qh * B.DX / p, B.X0))[0]
        r = P.fit_point(P.data_from_curve(qh, V, 1e-4, board), tab)
        assert abs(r["p"] - p) < 1e-5 and abs(r["lam"] - lam) < 1e-5, (p, lam, board, r)
        # 분극으로 어긋난 자료 — 성긴 훑기 사이의 골짜기까지 찾는다: 촘촘한 무차별 훑기보다 나쁘지 않다
        d = P.data_from_curve(qh * 0.997, V - 0.004, 1e-4, board)
        obj, r = B.Chi2(d, tab), P.fit_point(d, tab)
        ps = np.linspace(max(r["p"] - 0.03, 0.25), min(r["p"] + 0.03, 1.0), 3001)
        assert r["chi2"] <= min(obj.g_p(x, B.lam_hat(obj, x))[0] for x in ps) * (1 + 1e-9)
