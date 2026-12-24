"""C2a 시험 — 설계서 DESIGN_C2_v1.md §4 의 C2a 몫 (Ta1–Ta7) + 추가 시험 (§12-5 · §12-6 의 규칙). RED 를 먼저 본다. 진단 전용 · 인용 금지.

모듈이 아직 없으면 None 으로 두어 시험이 하나씩 실패하게 한다 (모으기 단계에서 한꺼번에 멈추면 어느 시험이 처음부터 통과하는지 안 보인다)."""
import csv
import hashlib
import importlib
import itertools
import json
import os
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
for _p in (HERE.parent / "c1_20261124", HERE.parent / "c2_20261224", Path(os.environ["C1_COPY"]).resolve(), HERE):
    sys.path.insert(0, str(_p))

import c1_truth as tr  # noqa: E402

SPK = HERE.parent / "c1_20261124" / "spikes6"
REG = json.loads((SPK / "s6_registered.json").read_text())


def _mod(name):
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as e:
        if e.name != name:
            raise
        return None


K, N, F, J = (_mod(n) for n in ("c2_knobs", "c2a_nodes", "c2a_fit", "c2a_judge"))
BASE = tr.base_inputs(shape="G05", Wa=0.1, x_mid=REG["x_mid"])


# ------------------------------------------------------------------------------------------ Ta1 · 노브
def test_ta1_pure_ends_equal_c1_arms_exactly():
    for k in (2, 3, 4, 5, 6):
        w = -k / 4
        assert K.knobs_uw(0.0, w, base=BASE) == tr.knob_inputs("K", 2.0 ** w, base=BASE)        # s = 0
        assert K.knobs_uw(w, w, base=BASE) == tr.knob_inputs("A", 2.0 ** w, base=BASE)          # s = 1
    assert K.knobs_uw(0.0, -1.0, base=BASE) != K.knobs_uw(-1.0, -1.0, base=BASE)


def test_ta1_multipliers_and_unchanged_inputs():
    before = dict(BASE)
    d = K.knobs_uw(-0.5, -1.25, base=BASE)
    assert d["k0"] == pytest.approx(BASE["k0"] * 2.0 ** -1.25, rel=1e-15)
    assert d["c_dl"] == pytest.approx(BASE["c_dl"] * 2.0 ** -0.5, rel=1e-15)
    for k in ("D_s", "eps_am", "eps_se", "sigma_s", "kappa"):                                   # R3 · D_s 불변
        assert d[k] == BASE[k]
    assert set(d) == set(BASE) and BASE == before
    e = K.knobs_uw(0.5, -0.5, base=BASE)                                                        # 상자는 f_A > 1 까지 연다
    assert e["c_dl"] == pytest.approx(BASE["c_dl"] * 2.0 ** 0.5, rel=1e-15)
    assert e["k0"] == pytest.approx(BASE["k0"] * 2.0 ** -0.5, rel=1e-15)


def test_ta1_truths_and_misfit_truths():
    assert [(n, K.truth_uw(n)) for n in K.TRUTHS] == [("s0", (0.0, -1.0)), ("s0.5", (-0.5, -1.0)), ("s1", (-1.0, -1.0)),
                                                      ("s0.375", (-0.375, -1.0))]
    assert [K.s_true(n) for n in K.TRUTHS] == [0.0, 0.5, 1.0, 0.375]
    m2 = K.mis_inputs("M2", base=BASE)
    assert m2 == tr.knob_inputs("AD", 0.5, base=BASE) and m2["D_s"] == 0.25 * BASE["D_s"]
    m1 = K.mis_inputs("M1", base=BASE)
    assert m1["k0"] == 0.5 * BASE["k0"] and m1["c_dl"] == pytest.approx(BASE["c_dl"] * 2.0 ** -0.5, rel=1e-15)
    assert m1["D_s"] == BASE["D_s"]
    with pytest.raises(ValueError):
        K.mis_inputs("M3", base=BASE)


# ------------------------------------------------------------------------------------------ Ta7 · 잡음 열쇠 · 칸
def test_ta7_noise_key_and_seed_rule():
    key = K.noise_key("s0.375", "G05|Wa0.1|SOC0.8|lin+", 1e-4, 1e-3, 7)
    assert key == "c2a|s0.375|G05|Wa0.1|SOC0.8|lin+|dt0.0001|sv0.001|m7"
    assert K.noise_seed("s0.375", "G05|Wa0.1|SOC0.8|lin+", 1e-4, 1e-3, 7) == 101 + int(hashlib.sha1(key.encode()).hexdigest()[:6], 16)
    keys = {K.noise_key(t, c, dt, sv, m) for t in K.TRUTHS for c in K.cells() for dt in K.DTS for sv in K.SIGS for m in range(K.M)}
    assert len(keys) == 4 * 48 * 5 * 2 * 20
    assert K.noise_key("s1", "x", 1.0, 1e-4, 0) == "c2a|s1|x|dt1|sv0.0001|m0"


def test_ta7_cells_are_the_c1a_judging_cells():
    with open(HERE.parent / "c1_20261124" / "run6_tables" / "c1a_verdicts.csv") as fh:
        c1 = {r["cell"] for r in csv.DictReader(fh) if r["f"] == "0.5"}
    assert len(K.cells()) == 48 and set(K.cells()) == c1
    import c1_grid as cg
    assert K.PULSES == cg.PULSES and len(K.PULSES) == 12
    assert K.cells()[:2] == ["G05|Wa10|SOC0.8|lin+", "G05|Wa10|SOC0.8|lin-"] and K.cells()[12].startswith("G2|Wa10|")
    assert [K.cell_name(sh, wa, p) for sh, wa in K.GROUPS for p in K.PULSES] == K.cells()


# ------------------------------------------------------------------------------------------ 마디 목록 · 확인점 (§2-5 · §12-6 의 7 · 13)
def test_node_lists_and_order():
    std = N.node_list("std")
    assert len(std) == 55 and set(std) == set(itertools.product(np.arange(-8, 3) / 4, np.arange(-6, -1) / 4))
    assert std[:3] == [(0.0, -1.0), (-0.5, -1.0), (-1.0, -1.0)]                                 # 마디 위 truth
    line_a = {(w, w) for w in (-1.5, -1.25, -0.75, -0.5)}
    line_k = {(0.0, w) for w in (-1.5, -1.25, -0.75, -0.5)}
    assert set(std[3:7]) == line_a and set(std[7:11]) == line_k                                 # A 선 · K 선이 먼저


def test_node_lists_after_the_substitute():
    std = set(N.node_list("std"))
    size = {"u": 50, "w": 44, "uw": 134}
    axes = {"u": (21, 5), "w": (11, 9), "uw": (21, 9)}
    for g, n in size.items():
        ex = N.node_list(g)
        assert len(ex) == len(set(ex)) == n and not (set(ex) & std)
        U, W = N.grid_axes(g)
        assert (len(U), len(W)) == axes[g] and set(ex) | std == set(itertools.product(U, W))
    U, W = N.grid_axes("std")
    assert (len(U), len(W)) == (11, 5) and U[0] == -2 and U[-1] == 0.5 and W[0] == -1.5 and W[-1] == -0.5


def test_checkpoints_are_never_nodes():
    std = set(N.node_list("std"))
    assert N.checkpoints("std") == [(-0.125, -1.0), (-0.375, -1.0), (-0.625, -1.0), (-0.875, -1.0), (-0.5, -0.875), (-0.5, -1.125)]
    assert not set(N.checkpoints("std")) & std
    # 간격을 반으로 하면 옛 확인점은 마디가 된다 — 그래서 새 확인점으로 옮긴다
    full = {g: std | set(N.node_list(g)) for g in ("u", "w", "uw")}
    assert set(N.checkpoints("std")[:4]) <= full["u"] and set(N.checkpoints("std")[4:]) <= full["w"]
    new_u = [(-0.0625, -1.0), (-0.3125, -1.0), (-0.5625, -1.0), (-0.9375, -1.0)]
    new_w = [(-0.5, -0.9375), (-0.5, -1.0625)]
    assert N.checkpoints("u") == new_u and N.checkpoints("w") == new_w and N.checkpoints("uw") == new_u + new_w
    for g in ("u", "w", "uw"):
        assert not set(N.checkpoints(g)) & full[g]


def test_file_names_are_unique_and_parse_back():
    names = {}
    for g in ("std", "u", "w", "uw"):
        for u, w in N.node_list(g) + N.checkpoints(g):
            names[N.node_name("G05", 0.1, u, w)] = (u, w)
    pts = {p for g in ("std", "u", "w", "uw") for p in N.node_list(g) + N.checkpoints(g)}
    assert len(names) == len(pts)
    for n, (u, w) in names.items():
        assert N.parse_name(n) == ("G05", 0.1, u, w)
    assert N.node_name("G2", 10.0, -0.0, -1.0) == N.node_name("G2", 10.0, 0.0, -1.0) == "G2_Wa10_u+0.0000_w-1.0000"


# ------------------------------------------------------------------------------------------ 풀이 구동 · 중단 규칙 ③ · ④ · ⑦
def _fake_bundle(calls, li=1e-9, fail_at=()):
    def run(model, solver, sim, d, R, pulses=None):
        calls.append((d["k0"], d["c_dl"]))
        if len(calls) - 1 in fail_at:
            raise RuntimeError("해법 실패 (일부러)")
        return np.full((12, 5), d["c_dl"]), np.full(12, li), 3
    return run


def test_solve_list_writes_each_bundle_and_skips_done(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(N, "bundle", _fake_bundle(calls))
    monkeypatch.setattr(N, "budget_left", lambda: 9999.0)
    pts = N.node_list("std")[:4]
    items = [(N.node_name("G05", 0.1, u, w), K.knobs_uw(u, w, base=BASE)) for u, w in pts]
    assert N.solve_list(items, (None, None, None), REG, tmp_path, tag="t", planned=250) == 0
    assert len(calls) == 4 and len(list(tmp_path.glob("*.npz"))) == 4 and not list(tmp_path.glob("*.tmp*"))
    z = np.load(tmp_path / f"{items[1][0]}.npz")
    assert z["V"].shape == (12, 5) and z["li"].shape == (12,) and int(z["n_pulse"]) == 3
    assert z["V"][0, 0] == BASE["c_dl"] * 2.0 ** -0.5                                          # 둘째 = (−0.5, −1) 의 입력으로 풀었다
    assert N.solve_list(items, (None, None, None), REG, tmp_path, tag="t", planned=250) == 0
    assert len(calls) == 4                                                                      # 있는 것은 다시 풀지 않는다
    recs = N.read_records(tmp_path)
    assert [r["status"] for r in recs] == ["ok"] * 4 and [r["run"] for r in recs] == [i[0] for i in items]


def test_li_rule_stops_at_the_first_bad_bundle(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(N, "bundle", _fake_bundle(calls, li=1.01e-6))
    monkeypatch.setattr(N, "budget_left", lambda: 9999.0)
    items = [(N.node_name("G05", 0.1, u, w), K.knobs_uw(u, w, base=BASE)) for u, w in N.node_list("std")[:3]]
    assert N.solve_list(items, (None,) * 3, REG, tmp_path, tag="t", planned=250) == 3 and len(calls) == 1
    assert N.li_bad(np.array([1e-6, 0.0])) is False and N.li_bad(np.array([1.0000001e-6])) is True


def test_failure_fraction_rule_and_failures_are_recorded(tmp_path, monkeypatch):
    assert N.fail_over(12, 250) is False and N.fail_over(13, 250) is True                       # 5 % 초과만
    calls = []
    monkeypatch.setattr(N, "bundle", _fake_bundle(calls, fail_at=(0, 1, 2)))
    monkeypatch.setattr(N, "budget_left", lambda: 9999.0)
    items = [(N.node_name("G05", 0.1, u, w), K.knobs_uw(u, w, base=BASE)) for u, w in N.node_list("std")[:5]]
    assert N.solve_list(items, (None,) * 3, REG, tmp_path, tag="t", planned=40) == 3            # 셋째 실패 = 7.5 % → 멈춤
    assert len(calls) == 3
    recs = N.read_records(tmp_path)
    assert [r["status"] for r in recs] == ["solver_fail"] * 3 and "일부러" in recs[0]["error"]


def test_wallclock_and_disk_stop_before_the_next_bundle(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(N, "bundle", _fake_bundle(calls))
    items = [(N.node_name("G05", 0.1, u, w), K.knobs_uw(u, w, base=BASE)) for u, w in N.node_list("std")[:3]]
    monkeypatch.setattr(N, "budget_left", lambda: 59.0)
    assert N.solve_list(items, (None,) * 3, REG, tmp_path, tag="t", planned=250) == 4 and calls == []
    monkeypatch.setattr(N, "budget_left", lambda: 9999.0)
    monkeypatch.setattr(N, "disk_free", lambda p: 1.9e9)
    assert N.solve_list(items, (None,) * 3, REG, tmp_path, tag="t", planned=250) == 4 and calls == []


# ------------------------------------------------------------------------------------------ Ta2 · 텐서곱 3 차 스플라인 (not-a-knot)
def _pts(n=40, seed=3):
    r = np.random.default_rng(seed)
    return r.uniform(-2, 0.5, n), r.uniform(-1.5, -0.5, n)


@pytest.mark.parametrize("g", ["std", "u", "w", "uw"])
def test_ta2_weights_reproduce_nodes_and_sum_to_one(g):
    B = N.Basis(*N.grid_axes(g))
    uu, ww = np.meshgrid(B.u, B.w, indexing="ij")
    assert np.max(np.abs(B.weights(uu.ravel(), ww.ravel()) - np.eye(uu.size))) <= 1e-12
    u, w = _pts()
    assert np.max(np.abs(B.weights(u, w).sum(axis=1) - 1.0)) <= 1e-12
    assert B.ref == [(float(a), float(b)) for a, b in zip(uu.ravel(), ww.ravel())].index((0.0, -1.0))


def test_ta2_cubic_polynomials_are_exact_and_derivatives_match():
    B = N.Basis(*N.grid_axes("std"))
    uu, ww = (a.ravel() for a in np.meshgrid(B.u, B.w, indexing="ij"))
    u, w = _pts()
    for i, j in itertools.product(range(4), range(4)):                                          # 끝 조건이 not-a-knot 일 때만 3 차까지 정확
        c = uu ** i * ww ** j
        assert np.max(np.abs(B.weights(u, w) @ c - u ** i * w ** j)) <= 1e-11, (i, j)
        du = i * u ** max(i - 1, 0) * (i > 0) * w ** j
        dw = u ** i * j * w ** max(j - 1, 0) * (j > 0)
        duw = i * u ** max(i - 1, 0) * (i > 0) * j * w ** max(j - 1, 0) * (j > 0)
        duu = i * (i - 1) * u ** max(i - 2, 0) * (i > 1) * w ** j
        for d, ref in (((1, 0), du), ((0, 1), dw), ((1, 1), duw), ((2, 0), duu)):
            assert np.max(np.abs(B.weights(u, w, *d) @ c - ref)) <= 2e-10, (i, j, d)


def test_ta2_derivative_weights_match_numeric_for_a_smooth_function():
    B = N.Basis(*N.grid_axes("std"))
    uu, ww = (a.ravel() for a in np.meshgrid(B.u, B.w, indexing="ij"))
    c = np.exp(0.7 * uu) * np.sin(2.0 * ww)
    u, w = (np.clip(a, lo + 1e-3, hi - 1e-3) for a, lo, hi in zip(_pts(), (-2, -1.5), (0.5, -0.5)))
    h = 1e-5
    f = lambda a, b, *d: B.weights(a, b, *d) @ c                                                # noqa: E731
    assert np.max(np.abs((f(u + h, w) - f(u - h, w)) / (2 * h) - f(u, w, 1, 0))) <= 1e-8
    assert np.max(np.abs((f(u, w + h) - f(u, w - h)) / (2 * h) - f(u, w, 0, 1))) <= 1e-8
    assert np.max(np.abs(f(u, w) - np.exp(0.7 * u) * np.sin(2.0 * w))) <= 2e-3                 # 참 함수와도 가깝다 (보간 오차)


# ==========================================================================================
# 2 차 — 적합 · 판정 (규칙 고정 2 의 몫). 자료는 장난감 (아래 식) 뿐이다 — 마디 파일은 쓰지 않는다.
# ==========================================================================================
from scipy.optimize import brentq, minimize_scalar  # noqa: E402

import c1_observe as ob  # noqa: E402
import c2_width as W  # noqa: E402

T_P, T_R = tr.grid_after_step(10.0), tr.grid_after_step(60.0)
NP = T_P.size
CUR = 2.5                                                    # 장난감 전류 [A]


def toy(u, w, r=0.2, tau0=0.03, kd=2e-3, r0=1.5e-3):
    """단일 RC + √t (진짜 truth 모형이 아니다): 반응 분극 = 2 V_T asinh(r·2^−w / 2) · 시정수 ∝ 2^(u − w) · 표본 시각은 실제와 같은 16,902 점."""
    x = r * 2.0 ** (-w)
    eta = 2.0 * tr.VT * np.arcsinh(0.5 * x)
    tau = tau0 * 2.0 ** (u - w) * eta / (tr.VT * x)
    p = 4.0 - (CUR * r0 + eta * -np.expm1(-T_P / tau) + kd * r * np.sqrt(T_P))
    q = 4.0 - (eta * -np.expm1(-10.0 / tau) * np.exp(-T_R / tau) + kd * r * (np.sqrt(T_R + 10.0) - np.sqrt(T_R)))
    return np.concatenate([p, q])


@pytest.fixture(scope="module")
def toy_nodes():
    B = N.Basis(*N.grid_axes("std"))
    uu, ww = (a.ravel() for a in np.meshgrid(B.u, B.w, indexing="ij"))
    return B, {r: np.array([toy(a, b, r) for a, b in zip(uu, ww)]) for r in (0.2, 5.0)}


def _unit(toy_nodes, r, dt, panel):
    B, V = toy_nodes
    idx, i_t = F.sampling(dt, NP, CUR)
    Vn = V[r][:, idx]
    return B, idx, i_t, Vn, F.Unit(Vn, i_t, panel, B)


def _X(panel, i_t):                                          # 시험 쪽의 독립된 회귀자: V_모형 = V(u, w) − I·ΔR0 + ΔV₀
    cols = {"N0": [], "N1": [-i_t], "N2": [-i_t, np.ones_like(i_t)]}[panel]
    return np.column_stack(cols) if cols else np.zeros((i_t.size, 0))


def _direct(y, Vn, B, u, w, X, sig):
    e = y - B.weights(u, w)[0] @ Vn
    if X.shape[1]:
        e = e - X @ np.linalg.lstsq(X, e, rcond=None)[0]
    return float(e @ e) / sig ** 2


def _literal_prof(y, Vn, B, X, s, sig):
    """§2-6 의 1 글자 그대로: s 하나마다 w 상자 (u = s·w ∈ [−2, 0.5] 로 자름) 를 셋으로 나눠 구간마다 Brent · 직접 잔차."""
    lo = max(-1.5, -2.0 / s) if s > 0 else (max(-1.5, 0.5 / s) if s < 0 else -1.5)
    lo = min(lo, -0.5)
    f = lambda w: _direct(y, Vn, B, s * w, w, X, sig)                                            # noqa: E731
    best = min(((f(w), w) for w in (lo, -0.5)), key=lambda t: t[0])
    e = np.linspace(lo, -0.5, 4)
    for a, b in zip(e[:-1], e[1:]):
        if b > a:
            r = minimize_scalar(f, bounds=(a, b), method="bounded", options={"xatol": 1e-13, "maxiter": 500})
            best = min(best, (float(r.fun), float(r.x)), key=lambda t: t[0])
    return best


# ------------------------------------------------------------------------------------------ Ta3 · 사영 · Gram 꼴 χ² = 직접 계산
def test_sampling_matches_c1_and_current_regressor():
    import c1_analyze as ca
    for dt in K.DTS:
        idx, i_t = F.sampling(dt, NP, CUR)
        _, ip, ir, ref = ca.obs_index(dt, NP)
        assert np.array_equal(idx, ref) and idx.min() > 0 and NP not in idx                      # t = 0 표본 둘 (펄스 · 휴지) 은 빠진다
        assert np.array_equal(i_t, np.concatenate([np.full(ip.size, CUR), np.zeros(ir.size)]))
    assert F.sampling(1.0, NP, CUR)[0].size == 70


@pytest.mark.parametrize("panel", ["N0", "N1", "N2"])
@pytest.mark.parametrize("dt", [1e-4, 1e-2, 1.0])
def test_ta3_reduced_chi2_equals_direct(toy_nodes, panel, dt):
    rng = np.random.default_rng(5)
    for r, sig in ((0.2, 1e-4), (5.0, 1e-3)):
        B, idx, i_t, Vn, U = _unit(toy_nodes, r, dt, panel)
        X = _X(panel, i_t)
        y = toy(-0.4, -0.9, r)[idx] - 3e-4 * i_t + 1e-3 + rng.normal(0, sig, idx.size)
        q, rp2 = U.reduce(y[:, None])
        G, b, yy = U.gram(y)
        for u, w in zip(rng.uniform(-2, 0.5, 12), rng.uniform(-1.5, -0.5, 12)):
            ref = _direct(y, Vn, B, u, w, X, sig)
            c = B.weights(u, w)[0]
            assert (U.sq(q, np.array([u]), np.array([w]))[0] + rp2[0]) / sig ** 2 == pytest.approx(ref, rel=1e-9)
            assert (yy - 2 * b @ c + c @ G @ c) / sig ** 2 == pytest.approx(ref, rel=1e-9)


@pytest.mark.parametrize("panel", ["N1", "N2"])
def test_projection_comes_before_the_gram(toy_nodes, panel):
    """성긴 표집 (Δt 1 s) 에서 군더더기를 뺀 신호는 원래의 1e-5 배쯤이다 — Gram 을 만든 뒤에 빼면 유효숫자가 사라진다. 기준 = 긴 부동소수."""
    B, idx, i_t, Vn, U = _unit(toy_nodes, 0.2, 1.0, panel)
    X = _X(panel, i_t).astype(np.longdouble)
    Xo = []
    for j in range(X.shape[1]):                              # 긴 부동소수 그람–슈미트 (두 번)
        v = X[:, j].copy()
        for _ in range(2):
            for o in Xo:
                v = v - o * (o @ v)
        Xo.append(v / np.sqrt(v @ v))
    y = Vn[B.ref + 5]                                        # 다른 마디의 자료 (잡음 0)
    for k in (B.ref + 1, B.ref - 1, 0):                      # w 가 다른 마디 — 펄스 중 정상 몫 (∝ I) 이 달라 상쇄가 크다
        e = y.astype(np.longdouble) - Vn[k].astype(np.longdouble)
        for _ in range(2):
            for o in Xo:
                e = e - o * (o @ e)
        ref = float(e @ e)
        raw = float(np.sum((y - Vn[k]) ** 2))
        assert ref < 1e-6 * raw                              # 고정물이 정말로 상쇄를 일으키는지
        uu, ww = (a.ravel() for a in np.meshgrid(B.u, B.w, indexing="ij"))
        q, rp2 = U.reduce(y[:, None])
        got = U.sq(q, uu[[k]], ww[[k]])[0] + rp2[0]
        assert got == pytest.approx(ref, rel=1e-8)                                               # Gram 뒤에 빼면 1e-5 … 2e-3 어긋난다


def test_ta3_nuisance_estimates_have_the_right_sign_and_size(toy_nodes):
    for panel in ("N1", "N2"):
        B, idx, i_t, Vn, U = _unit(toy_nodes, 5.0, 1e-3, panel)
        k = B.ref + 5
        y = Vn[k] - 4e-4 * i_t + (2e-3 if panel == "N2" else 0.0)                                # ΔR0 = +0.4 mΩ · ΔV₀ = +2 mV
        uu, ww = (a.ravel() for a in np.meshgrid(B.u, B.w, indexing="ij"))
        beta = U.beta(y[:, None], uu[[k]], ww[[k]])
        assert beta[0, 0] == pytest.approx(4e-4, rel=1e-8)
        assert panel == "N1" or beta[0, 1] == pytest.approx(2e-3, rel=1e-8)
        assert U.beta(y[:, None], uu[[k]], ww[[k]]).shape == (1, {"N1": 1, "N2": 2}[panel])


# ------------------------------------------------------------------------------------------ Ta4 · 프로파일 · 구간
def _same(got, ref):
    """§12-6 의 4: χ² 차 ≤ 1e-6. χ² 가 1e5 를 넘는 자리 (판정과 무관하게 먼 곳) 는 배정밀도의 한계라 상대 1e-11 로 본다."""
    return abs(got - ref) <= max(1e-6, 1e-11 * abs(ref))


def _analytic(s0, sig, c=0.0, second=None):
    def fun(k, x):
        f = ((x - np.asarray(s0)[k]) / np.asarray(sig)[k]) ** 2 + c
        return f if second is None else np.minimum(f, ((x - second[0]) / second[1]) ** 2 + second[2])
    return fun


def _sets(fun, n, thr, f0, extra):
    xs = [np.unique(np.concatenate([F.S_GRID, e])) for e in extra]
    fs = [fun(np.full(x.size, k), x) for k, x in enumerate(xs)]
    return F.near_sets(xs, fs, np.asarray(thr, float), np.asarray(f0, float), fun)


def test_ta4_interval_is_the_root_of_the_profile():
    s0, sig = [0.31, 0.5012, 0.7], [0.13, 1e-4, 0.004]                                          # 가운데 것은 격자 한 칸 (0.005) 보다 훨씬 좁다
    fun = _analytic(s0, sig, c=7.0)
    r = _sets(fun, 3, [[7.0 + 3.84, 7.0 + 5.99]] * 3, [7.0] * 3, [[s] for s in s0])
    for k in range(3):
        for j, d in enumerate((3.84, 5.99)):
            (lo, hi), = r[k][j]["pieces"]
            assert lo == pytest.approx(s0[k] - sig[k] * d ** 0.5, abs=1e-9) and hi == pytest.approx(s0[k] + sig[k] * d ** 0.5, abs=1e-9)
            assert not r[k][j]["wall_lo"] and not r[k][j]["wall_hi"]
    assert F.overlap01(r[1][0]["pieces"]) == pytest.approx(2 * 1e-4 * 3.84 ** 0.5, rel=1e-6)     # 폭이 0 이나 0.005 로 뭉개지지 않는다


def test_ta4_two_wells_and_walls():
    fun = _analytic([0.2], [0.05], second=(0.8, 0.03, 1.0))
    p = _sets(fun, 1, [[3.84]], [0.0], [[0.2, 0.8]])[0][0]
    assert len(p["pieces"]) == 2 and p["pieces"][1][0] == pytest.approx(0.8 - 0.03 * 2.84 ** 0.5, abs=1e-9)
    assert F.overlap01(p["pieces"]) == pytest.approx(2 * 0.05 * 3.84 ** 0.5 + 2 * 0.03 * 2.84 ** 0.5, abs=1e-8)
    q = _sets(_analytic([3.9], [0.2]), 1, [[3.84]], [0.0], [[3.9]])[0][0]
    assert q["wall_hi"] and not q["wall_lo"] and q["pieces"][0][1] == 4.0
    assert F.overlap01(q["pieces"]) == 0.0 and F.overlap01([(-1.0, 0.25), (0.75, 4.0)]) == 0.5
    f = _sets(_analytic([0.4], [50.0]), 1, [[3.84]], [0.0], [[0.4]])[0][0]
    assert f["wall_lo"] and f["wall_hi"] and f["pieces"] == [(-1.0, 4.0)] and F.overlap01(f["pieces"]) == 1.0


CASES = [(0.2, 1e-4, 1e-4, "N0", (-0.375, -1.0)), (5.0, 1e-4, 1e-3, "N2", (-1.0, -1.0)), (0.2, 1e-3, 1e-3, "N1", (-0.5, -1.0)),
         (5.0, 1e-2, 1e-4, "N1", (0.0, -1.0)), (0.2, 1e-1, 1e-4, "N0", (-0.5, -1.0)), (5.0, 1e-1, 1e-3, "N1", (0.0, -1.0)),
         (0.2, 1.0, 1e-3, "N2", (-1.0, -1.0)), (5.0, 1.0, 1e-4, "N0", (-0.375, -1.0))]


@pytest.mark.parametrize("case", CASES, ids=lambda c: f"r{c[0]}-dt{c[1]:g}-sv{c[2]:g}-{c[3]}")
def test_batched_fit_equals_the_literal_calculation(toy_nodes, case):
    r, dt, sig, panel, truth = case
    B, idx, i_t, Vn, U = _unit(toy_nodes, r, dt, panel)
    X = _X(panel, i_t)
    rng = np.random.default_rng(17)
    Y = np.column_stack([toy(*truth, r)[idx] + rng.normal(0, sig, idx.size) for _ in range(3)])
    o = F.fit_block(U, Y, np.full(3, sig), keep=True)
    pick = np.concatenate([[0, 200, 400, 1000], rng.integers(0, 1001, 6), [800, 60]])            # s = −1 · 0 · 1 · 4 · 무작위 · 3 · −0.7
    for m in range(3):
        y = Y[:, m]
        for j in pick[: 12 if m == 0 else 6]:
            ref, _ = _literal_prof(y, Vn, B, X, F.S_GRID[j], sig)
            assert _same(o["prof_s"][m, j], ref), (F.S_GRID[j], o["prof_s"][m, j], ref)
        cmin, s_hat = o["chi2_min"][m], o["s_hat"][m]
        assert _direct(y, Vn, B, s_hat * o["w_hat"][m], o["w_hat"][m], X, sig) == pytest.approx(cmin, abs=1e-6)
        assert cmin <= o["prof_s"][m].min() + 1e-9
        k = int(np.argmin(o["prof_s"][m]))
        a, b = F.S_GRID[max(k - 1, 0)], F.S_GRID[min(k + 1, 1000)]
        z = minimize_scalar(lambda s: _literal_prof(y, Vn, B, X, s, sig)[0], bounds=(a, b), method="bounded", options={"xatol": 1e-12})
        assert cmin == pytest.approx(min(z.fun, o["prof_s"][m].min()), abs=1e-6)
        assert o["lam_K"][m] == pytest.approx(o["prof_s"][m, 200] - cmin, abs=1e-9)
        assert o["lam_A"][m] == pytest.approx(o["prof_s"][m, 400] - cmin, abs=1e-9)
        for (lo, hi) in o["pieces"][m]:                                                         # 구간 끝도 글자대로 한 값과 같다
            for e in (lo, hi):
                if -1.0 < e < 4.0:
                    assert _literal_prof(y, Vn, B, X, e, sig)[0] - cmin == pytest.approx(3.84, abs=2e-6)
    if (dt, sig) == (1e-4, 1e-4):
        assert np.all(o["W_s"] < 0.005)                                                         # 이 경우는 정말로 격자 한 칸보다 좁다
        lo = brentq(lambda s: _literal_prof(Y[:, 0], Vn, B, X, s, sig)[0] - o["chi2_min"][0] - 3.84, o["s_hat"][0] - 0.01, o["s_hat"][0], xtol=1e-13)
        assert o["pieces"][0][0][0] == pytest.approx(lo, abs=1e-8)
    assert np.all(o["n_bad"] == 0)


def test_interval_lying_between_two_grid_points_is_found(toy_nodes):
    """구간 전체가 격자점 둘 사이에 들어 있는 경우 — 격자값만 보면 빈 집합이다. (변이 감사에서 '다듬은 최소를 빼는' 결함이 살아남아 더했다:
    위 시험의 참값 0.375 가 마침 격자점이라 결함을 가리고 있었다.)"""
    B, idx, i_t, Vn, U = _unit(toy_nodes, 0.2, 1e-4, "N0")
    rng = np.random.default_rng(23)
    Y = np.column_stack([toy(-0.3775, -1.0)[idx] + rng.normal(0, 3e-5, idx.size) for _ in range(3)])
    o = F.fit_block(U, Y, np.full(3, 3e-5), keep=True)
    assert np.all(o["prof_s"].min(axis=1) > o["chi2_min"] + 3.84)                               # 고정물이 정말로 그런 경우인가
    for m in range(3):
        (lo, hi), = o["pieces"][m]
        assert 0.375 < lo < o["s_hat"][m] < hi < 0.38 and o["W_s"][m] == pytest.approx(hi - lo, abs=1e-12) and o["n_pieces"][m] == 1
        for e in (lo, hi):
            assert _literal_prof(Y[:, m], Vn, B, _X("N0", i_t), e, 3e-5)[0] - o["chi2_min"][m] == pytest.approx(3.84, abs=2e-6)


@pytest.mark.parametrize("Wa,p,panel,m", [(10.0, 11, "N2", 0), (10.0, 11, "N1", 0), (10.0, 2, "N1", 1), (0.1, 11, "N2", 1)])
def test_minimum_is_found_when_the_inner_valley_switches_inside_one_cell(Wa, p, panel, m):
    """재현 시험 (규칙 고정 2 뒤에 찾은 결함): s 격자 한 칸 안에서 가장 낮은 w 골이 바뀌면, 이웃 해를 이은 한 점에서만 출발한 다듬기는
    다른 골에 갇혀 χ²_min 이 글자대로 한 값보다 4e-4 … 1.7e-3 높았다."""
    B = N.Basis(*N.grid_axes("std"))
    uu, ww = (a.ravel() for a in np.meshgrid(B.u, B.w, indexing="ij"))
    sgn, kd, dt, sig = (1 if K.PULSES[p][2] == "+" else -1), 2e-3 * (1.5 if Wa < 1 else 1.0), 0.1, 1e-4
    v = lambda a, b: 4.0 + sgn * (toy(a, b, 5.0, kd=kd) - 4.0) * (1.0 + 0.1 * p)                # noqa: E731
    idx, i_t = F.sampling(dt, NP, F.current(p))
    Vn, X = np.array([v(a, b)[idx] for a, b in zip(uu, ww)]), _X(panel, i_t)
    y = ob.noisy(v(-0.5, -1.0)[idx], sig, K.noise_seed("s0.5", K.cell_name("G05", Wa, K.PULSES[p]), dt, sig, m))
    o = F.fit_block(F.Unit(Vn, i_t, panel, B), y[:, None], np.array([sig]), keep=True)
    j = int(np.argmin(o["prof_s"][0]))
    lit = lambda s: _literal_prof(y, Vn, B, X, float(s), sig)[0]                                # noqa: E731
    z = min(minimize_scalar(lit, bounds=(a, b), method="bounded", options={"xatol": 1e-12}).fun for a, b in zip(F.S_GRID[j - 1:j + 1], F.S_GRID[j:j + 2]))
    assert o["chi2_min"][0] == pytest.approx(min(z, o["prof_s"][0].min()), abs=1e-6)
    for lo, hi in o["pieces"][0]:
        for e in (lo, hi):
            assert not -1.0 < e < 4.0 or lit(e) - o["chi2_min"][0] == pytest.approx(3.84, abs=2e-6)


def test_w_profile_box_ends_and_product_interval(toy_nodes):
    for r, dt, sig, panel in ((5.0, 1e-2, 1e-3, "N1"), (0.2, 1.0, 1e-3, "N1"), (0.2, 1e-1, 1e-3, "N0")):
        B, idx, i_t, Vn, U = _unit(toy_nodes, r, dt, panel)
        X = _X(panel, i_t)
        y = toy(-0.5, -1.0, r)[idx] + np.random.default_rng(2).normal(0, sig, idx.size)
        o = F.fit_block(U, y[:, None], np.array([sig]), keep=True)

        def prof_w(w):
            f = lambda u: _direct(y, Vn, B, u, w, X, sig)                                        # noqa: E731
            e = np.linspace(-2.0, 0.5, 4)
            return min([f(-2.0), f(0.5)] + [float(minimize_scalar(f, bounds=(a, b), method="bounded", options={"xatol": 1e-12}).fun) for a, b in zip(e[:-1], e[1:])])
        for w in (-1.5, -1.0, -0.8, -0.5):
            assert _same(o["prof_w"][0, int(round((w + 1.5) * 200))], prof_w(w)), w
        assert o["touch_lo"][0] == (prof_w(-1.5) <= o["chi2_min"][0] + 5.99) and o["touch_hi"][0] == (prof_w(-0.5) <= o["chi2_min"][0] + 5.99)
        if not (o["touch_lo"][0] or o["touch_hi"][0]):
            for e in (o["w_lo"][0], o["w_hi"][0]):
                assert prof_w(e) - o["chi2_min"][0] == pytest.approx(3.84, abs=2e-6)
    assert bool(o["touch_lo"][0]) is False                                                      # N0 은 곱이 보인다


def test_touch_uses_the_two_dimensional_threshold():
    assert F.touches(np.array([10.0 + 5.0, 10.0 + 5.99, 10.0 + 6.0]), 10.0).tolist() == [True, True, False]


def test_s_axis_cuts_the_w_range_to_the_box():
    lo, hi = F.AX_S.rng(np.array([-1.0, -0.5, 0.0, 1.0, 2.0, 4.0]))
    assert lo.tolist() == [-0.5, -1.0, -1.5, -1.5, -1.0, -0.5] and np.all(hi == -0.5)
    assert F.S_GRID.size == 1001 and F.S_GRID[[0, 200, 275, 300, 400, 1000]].tolist() == [-1.0, 0.0, 0.375, 0.5, 1.0, 4.0]
    assert F.W_GRID.size == 201 and F.W_GRID[[0, 100, 200]].tolist() == [-1.5, -1.0, -0.5]


def test_one_percent_set_and_coverage_flag(toy_nodes):
    B, idx, i_t, Vn, U = _unit(toy_nodes, 0.2, 1e-1, "N0")
    y = toy(-0.5, -1.0)[idx] + np.random.default_rng(8).normal(0, 1e-4, idx.size)
    o = F.fit_block(U, np.column_stack([y, y]), np.full(2, 1e-4), s_true=np.array([0.5, 3.0]), keep=True)
    thr = o["chi2_min"][0] * 1.01 ** 2                                                          # J = RMSE → χ² 는 (1 + 0.01)² 배
    ins = o["prof_s"][0] <= thr
    s = F.S_GRID[ins]
    assert o["W_j1"][0] == pytest.approx(min(s.max(), 1.0) - max(s.min(), 0.0), abs=0.0101)
    assert o["chi2_true"][0] - o["chi2_min"][0] == pytest.approx(o["prof_s"][0, 300] - o["chi2_min"][0], abs=1e-9)
    assert bool(o["cover"][0]) == (o["prof_s"][0, 300] - o["chi2_min"][0] <= 3.84) and not o["cover"][1]


# ------------------------------------------------------------------------------------------ CRB · 자료 만들기 · 다중 시작
def test_crb_matches_profile_width_when_the_problem_is_nearly_linear(toy_nodes):
    B, idx, i_t, Vn, U = _unit(toy_nodes, 0.2, 1e-4, "N1")
    ss = U.crb(-0.5, -1.0, 1e-4)
    h = 1e-4                                                                                   # 직접: 수치 미분으로 Fisher 정보 (군더더기 포함)
    d = [(B.weights(-0.5 + a, -1.0 + b)[0] - B.weights(-0.5 - a, -1.0 - b)[0]) @ Vn / (2 * h) for a, b in ((h, 0), (0, h))]
    A = np.column_stack(d + [-i_t]) / 1e-4
    C = np.linalg.inv(A.T @ A)
    g = np.array([1.0 / -1.0, 0.5 / 1.0])                                                       # s = u/w → ∂s/∂u = 1/w · ∂s/∂w = −u/w²
    assert ss == pytest.approx(float(np.sqrt(g @ C[:2, :2] @ g)), rel=1e-5)
    o = F.fit_block(U, B.weights(-0.5, -1.0)[0][None, :].dot(Vn).T, np.array([1e-4]))
    assert (o["hi"][0] - o["lo"][0]) / 2 == pytest.approx(1.96 * ss, rel=0.01)


def test_ta7_data_block_uses_the_seed_rule_and_is_shared_by_panels():
    v = toy(0.0, -1.0)[::50]
    Y, sig, m = F.data_block(v, "s0", "G05|Wa10|SOC0.8|lin+", 1e-2)
    assert Y.shape == (v.size, 40) and sig.tolist() == [1e-4] * 20 + [1e-3] * 20 and m.tolist() == list(range(20)) * 2
    for j in (0, 7, 33):
        seed = K.noise_seed("s0", "G05|Wa10|SOC0.8|lin+", 1e-2, sig[j], m[j])
        assert np.array_equal(Y[:, j], ob.noisy(v, sig[j], seed))
    assert not np.array_equal(Y[:, 0], Y[:, 1])
    assert "panel" not in F.data_block.__code__.co_varnames


def test_multistart_records_and_reaches_the_profile_minimum(toy_nodes):
    B, idx, i_t, Vn, U = _unit(toy_nodes, 5.0, 1e-3, "N1")
    y = toy(-0.5, -1.0, 5.0)[idx] + np.random.default_rng(4).normal(0, 1e-3, idx.size)
    q, rp2 = U.reduce(y[:, None])
    o = F.fit_block(U, y[:, None], np.array([1e-3]))
    f = F.Scalar(U, q[0], 1e-3)
    for u, w in ((-2.0, -1.5), (0.5, -0.5), (-0.3, -0.77), (-1.0, -1.0), (0.25, -1.25)):         # 스칼라 목적함수 = 묶음 계산 (마디 · 상자 끝 포함)
        assert f(np.array([u, w])) == pytest.approx(float(U.sq(q, np.array([u]), np.array([w]))[0]) / 1e-6, rel=1e-10, abs=1e-9)
    rows = F.multistart(f, seed=123)
    assert len(rows) == 8 and [r["i"] for r in rows] == list(range(8)) and not any(r["warm"] for r in rows)
    assert np.array_equal(np.array([r["start"] for r in rows]), W.lhs(8, F.BOX_LO, F.BOX_HI, 123))
    best = min(rows, key=lambda r: r["chi2"])
    assert best["chi2"] + rp2[0] / 1e-6 == pytest.approx(o["chi2_min"][0], abs=1e-6)
    assert best["coord"][0] == pytest.approx(o["s_hat"][0], abs=1e-5)
    c = F.classify(rows)                                                                        # 이 seed 는 여덟 중 하나가 w 벽에 붙어 멈춘다 (실제 해법의 행동)
    assert c["n_near"] == sum(r["chi2"] <= best["chi2"] + 1.0 for r in rows) == 7 and c["cls"] == "other"
    for dt, panel, want in ((1e-2, "N0", "unique_min"), (1.0, "N1", "flat_valley")):
        B, idx, i_t, Vn, U = _unit(toy_nodes, 0.2, dt, panel)
        q, _ = U.reduce((toy(-0.5, -1.0)[idx] + np.random.default_rng(4).normal(0, 1e-3, idx.size))[:, None])
        c = F.classify(F.multistart(F.Scalar(U, q[0], 1e-3), seed=1))
        assert c["n_near"] == 8 and c["cls"] == want


def test_ta6_classes_use_spread_in_s():
    mk = lambda ch, s: [{"i": i, "warm": False, "chi2": c, "coord": [x]} for i, (c, x) in enumerate(zip(ch, s))]     # noqa: E731
    assert F.classify(mk([1.0] * 8, [0.3, 0.35] * 4))["cls"] == "unique_min"                    # 퍼짐 0.05 는 아직 좁음
    assert F.classify(mk([1.0] * 8, [0.3, 0.3501] * 4))["cls"] == "flat_valley"
    assert F.classify(mk([1.0] + [2.1] * 7, [0.3] + [0.9] * 7))["cls"] == "multimodal"
    assert F.classify(mk([1.0] * 3 + [9.0] * 5, [0.3] * 3 + [0.9] * 5))["cls"] == "other"
    assert F.reached(0.31, 5.009, 0.3, 5.0) and not F.reached(0.3101, 5.0, 0.3, 5.0) and not F.reached(0.3, 5.0101, 0.3, 5.0)


# ------------------------------------------------------------------------------------------ 파일 → 적합 → 판정의 배관 (장난감 마디 파일)
@pytest.fixture(scope="module")
def toy_out(tmp_path_factory):
    """모든 셀이 같은 장난감인 마디 · 확인점 파일 (펄스 12 = 선형 / Tafel 두 진폭 × 방향 부호)."""
    out = tmp_path_factory.mktemp("toy")
    sgn = [(5.0 if p[1] == "taf" else 0.2, 1.0 if p[2] == "+" else -1.0) for p in K.PULSES]

    def V(u, w):
        a = {r: toy(u, w, r) for r in (0.2, 5.0)}
        return np.array([4.0 + g * (a[r] - 4.0) for r, g in sgn])
    for folder, pts in (("nodes", N.node_list("std")), ("check", N.checkpoints("std"))):
        (out / folder).mkdir()
        for u, w in pts:
            v = V(u, w)
            np.savez(out / folder / f"{N.node_name('G05', 0.1, u, w)}.npz", V=v, li=np.full(12, 1e-9), n_pulse=NP)
    return out


def test_group_loader_puts_nodes_in_basis_order(toy_out):
    g = F.load_group(toy_out, "G05", 0.1, "std")
    uu, ww = (a.ravel() for a in np.meshgrid(g["basis"].u, g["basis"].w, indexing="ij"))
    assert g["V"].shape == (55, 12, T_P.size + T_R.size) and g["n_pulse"] == NP
    for k in (0, 7, g["basis"].ref, 54):
        assert np.array_equal(g["V"][k, 0], toy(uu[k], ww[k]))
    for t in K.TRUTHS:
        assert np.array_equal(g["truth"][t][2], toy(*K.truth_uw(t), 5.0))
    os.rename(toy_out / "nodes" / f"{N.node_name('G05', 0.1, 0.5, -0.5)}.npz", toy_out / "x.npz")
    try:
        with pytest.raises(FileNotFoundError):
            F.load_group(toy_out, "G05", 0.1, "std")
    finally:
        os.rename(toy_out / "x.npz", toy_out / "nodes" / f"{N.node_name('G05', 0.1, 0.5, -0.5)}.npz")


def test_task_shapes_and_values(toy_out, toy_nodes):
    g = F.load_group(toy_out, "G05", 0.1, "std")
    cur = [REG["pulse_I_A"][p[1] + p[2]] for p in K.PULSES]
    r = F.fit_task(g, 0, 2, truths=K.TRUTHS)                                                    # 펄스 0 · Δt 10 ms
    assert r["chi2_min"].shape == (4, 2, 3, 20) and set(F.FIELDS) <= set(r)
    B, idx, i_t, Vn, U = _unit(toy_nodes, 0.2, 1e-2, "N1")
    idx, i_t = F.sampling(1e-2, NP, cur[0])
    U = F.Unit(toy_nodes[1][0.2][:, idx], i_t, "N1", B)
    Y, sig, _ = F.data_block(toy(-1.0, -1.0)[idx], "s1", "G05|Wa0.1|SOC0.8|lin+", 1e-2)
    o = F.fit_block(U, Y, sig)
    for f in ("chi2_min", "s_hat", "W_s", "lam_K", "lam_A"):
        assert np.allclose(r[f][K.TRUTHS.index("s1"), :, K.PANELS.index("N1")].ravel(), o[f], rtol=1e-9, atol=1e-9), f


def test_z_from_five_nodes_has_the_meaning_of_z_cell(toy_out):
    g = F.load_group(toy_out, "G05", 0.1, "std")
    logf = np.log(2.0) * np.array([-1.5, -1.25, -1.0, -0.75, -0.5])
    for p, dt, sig in ((0, 1e-3, 1e-4), (2, 1e-1, 1e-3)):
        idx, i_t = F.sampling(dt, NP, REG["pulse_I_A"][K.PULSES[p][1] + K.PULSES[p][2]])
        r, sg = (0.2, 1.0) if p == 0 else (5.0, 1.0)
        A = np.array([toy(w, w, r)[idx] for w in (-1.5, -1.25, -1.0, -0.75, -0.5)])
        Kf = np.array([toy(0.0, w, r)[idx] for w in (-1.5, -1.25, -1.0, -0.75, -0.5)])
        for dr, panel in (("none", "N0"), ("free", "N1")):
            ref = ob.z_cell(A, Kf, logf, idx=2, i_t=i_t, sigma=sig, dR0=dr)
            assert F.node_z(g, p, dt, sig, panel) == pytest.approx(ref, rel=1e-12) and ref > 0
    # 뜻: 잡음 0 순수 면적 truth 에서 상대 가설의 배제 Λ_K 는 (한 방향) z² 와 같은 크기다 — 보간 방식만 다르다
    y = toy(-1.0, -1.0)[F.sampling(1e-3, NP, 1.0)[0]]
    U = F.Unit(g["V"][:, 0][:, F.sampling(1e-3, NP, 1.0)[0]], F.sampling(1e-3, NP, 1.0)[1], "N0", g["basis"])
    lam = F.fit_block(U, y[:, None], np.array([1e-4]))["lam_K"][0]
    z1 = ob.z_profile(y, np.array([toy(0.0, w)[F.sampling(1e-3, NP, 1.0)[0]] for w in (-1.5, -1.25, -1.0, -0.75, -0.5)]), logf,
                      i_t=F.sampling(1e-3, NP, 1.0)[1], sigma=1e-4, dR0="none")
    assert lam == pytest.approx(z1 ** 2, rel=0.02)


# ------------------------------------------------------------------------------------------ Ta5 · 판정 (§2-8 · §12-5 · §12-6)
def _v(truth, k=20, a=20, w=0.2, touch=0, panel="N1"):
    lam = lambda n: np.array([3.85] * n + [3.84] * (20 - n))                                     # noqa: E731 — 3.84 자체는 배제가 아니다
    return J.verdict(truth, lam(k), lam(a), np.full(20, w), np.arange(20) < touch, panel)


def test_ta5_separation_needs_eighteen_of_twenty():
    assert _v("s1", k=18, a=0)["verdict"] == "분리" and _v("s1", k=17, a=20)["verdict"] == "경계"
    assert _v("s0", k=0, a=18)["verdict"] == "분리" and _v("s0", k=20, a=17)["verdict"] == "경계"
    for t in ("s0.5", "s0.375"):
        assert _v(t, k=18, a=20)["verdict"] == "분리" and _v(t, k=17, a=20)["verdict"] == "경계" and _v(t, k=20, a=17)["verdict"] == "경계"
    lk = np.array([4.0] * 10 + [0.0] * 10)                                                       # 섞인 truth 는 같은 실현에서 둘 다여야 한다
    assert J.verdict("s0.5", np.r_[4.0 * np.ones(18), 0, 0], np.r_[0, 0, 4.0 * np.ones(18)], np.full(20, 0.1), np.zeros(20, bool), "N0")["n_ok"] == 16
    assert J.verdict("s0.5", lk, lk[::-1], np.full(20, 0.1), np.zeros(20, bool), "N0")["n_ok"] == 0


def test_ta5_non_separation_uses_the_median_width():
    assert _v("s1", k=0, w=0.9)["verdict"] == "비분리" and _v("s1", k=0, w=0.8999)["verdict"] == "경계"
    w = np.r_[np.full(11, 0.95), np.full(9, 0.0)]                                                # 중앙값이지 평균이 아니다
    assert J.verdict("s1", np.zeros(20), np.zeros(20), w, np.zeros(20, bool), "N0")["verdict"] == "비분리"
    b = _v("s1", k=20, w=0.95)
    assert b["verdict"] == "분리" and b["both"]                                                  # ① 과 ② 가 함께 서면 ① (고정 2 에 적은 읽기) · 따로 센다


def test_product_not_visible_label_is_never_counted_as_separated():
    for n, lab in ((0, False), (1, False), (2, True), (20, True)):
        for panel in ("N1", "N2"):
            v = _v("s1", k=20, touch=n, panel=panel)
            assert v["label_P"] is lab and v["verdict"] == ("경계" if lab else "분리")
    v = _v("s1", k=20, w=0.95, touch=2)
    assert v["verdict"] == "비분리" and v["label_P"]                                             # 비분리 판정은 그대로 둔다
    assert _v("s1", k=20, touch=20, panel="N0")["verdict"] == "분리" and not _v("s1", k=20, touch=20, panel="N0")["label_P"]


def test_rule5_n0_pools_all_realizations():
    t = np.zeros((4, 48, 20), bool)
    t.ravel()[:192] = True
    assert J.rule5_n0(t)["stop"] is False and J.rule5_n0(t)["n"] == 192                          # 5 % 정확히는 넘은 것이 아니다
    t.ravel()[192] = True
    assert J.rule5_n0(t)["stop"] is True


def test_general_sentence_boundary_and_pure_needs_both():
    assert J.enough(44) and not J.enough(43)
    g = lambda **k: J.general({"s0": 48, "s1": 48, "s0.5": 48, "s0.375": 0, **k})                # noqa: E731
    assert g() == {"pure": True, "mixed": True}
    assert g(s0=43)["pure"] is False and g(s1=43)["pure"] is False and g(s0=43)["mixed"] is True
    assert g(**{"s0.5": 43})["mixed"] is False and g(**{"s0.5": 43})["pure"] is True


def test_coverage_flag_boundary_and_which_truths_count():
    assert not J.coverage_low(0.90) and J.coverage_low(0.8999)
    cov = {"s0": 0.95, "s1": 0.89, "s0.5": 0.95, "s0.375": 0.1}
    assert J.calibration_flag("pure", cov) and not J.calibration_flag("mixed", cov)


def test_sentences_are_verbatim_and_carry_their_conditions():
    s = J.sentence("pure", 1e-3, 1e-4, "N1", conditions=["격자 몫 (SOC0.8|taf-)", "구간 보정 이상"])
    assert s.startswith("R5 가정 아래 · 1D 균질 truth · 모형을 아는 적합 ((f_A, f_k) + ΔR0 자유) · (Δt 1 ms · σ_V 0.1 mV) 관측에서 R_ct ×2 손실이 "
                        "순수 면적인지 순수 `j₀` 인지 가른다.")
    assert "격자 몫 (SOC0.8|taf-)" in s and "구간 보정 이상" in s and "백색 가우스 잡음 · 전류 정확" in s and "이상 평탄 상대극 · 단일 이온 SE · PyBaMM 26.8" in s
    m = J.sentence("mixed", 0.1, 1e-3, "N0", conditions=[])
    assert m.startswith("R5 가정 아래 · 1D 균질 truth · 모형을 아는 적합 ((f_A, f_k) 자유) · (Δt 0.1 s · σ_V 1 mV) 관측 — 같은 조건에서 면적 · `j₀` 반반 손실을 순수 양끝과 가른다.")
    assert "ΔR0 · ΔV₀" in J.sentence("pure", 1e-4, 1e-4, "N2", conditions=[])


# ------------------------------------------------------------------------------------------ 규칙 ②(a) · ②(b)′ · S10 · S11 의 비교 함수
def test_rule2a_positions_only_at_the_finest_condition():
    ok = dict(s_hat=0.5 + 1e-3, s_true=0.5, w_hat=-1.0 - 1e-4, chi2_min=1e-6, chi2_true=1e-6)
    f = lambda dt=1e-4, sig=1e-4, **k: J.rule2a(dt, sig, **{**ok, **k})                          # noqa: E731
    assert f() and not f(s_hat=0.50101) and not f(w_hat=-1.000101) and not f(chi2_min=1.01e-6, chi2_true=1.5e-6)
    assert f(dt=1e-3, s_hat=0.9, w_hat=-0.7) and not f(dt=1e-3, chi2_min=2e-6, chi2_true=2e-6)   # 다른 Δt 에서는 자리를 묻지 않는다
    assert not f(dt=1.0, chi2_min=0.0, chi2_true=1.1e-6)
    assert not f(s_hat=float("nan"))


def test_rule2b_counts_opposite_hypothesis_exclusions():
    lam = np.array([3.85] * 15 + [3.84] * 5)
    r = J.rule2b(5.0, lam_K_s1=lam, lam_A_s0=lam)
    assert r["applies"] and r["pass"] and r["n_s1"] == 15
    assert not J.rule2b(5.0, lam_K_s1=np.r_[lam[1:], 0.0], lam_A_s0=lam)["pass"] and not J.rule2b(5.0, lam_K_s1=lam, lam_A_s0=np.r_[lam[1:], 0.0])["pass"]
    n = J.rule2b(4.999, lam_K_s1=np.zeros(20), lam_A_s0=np.zeros(20))
    assert not n["applies"] and n["pass"]


def test_s10_interpolation_error_is_the_raw_voltage_difference(toy_out):
    g = F.load_group(toy_out, "G05", 0.1, "std")
    rows = F.s10_rows(toy_out, g, "std")
    assert len(rows) == 6 * 12 and {(r["u"], r["w"]) for r in rows} == set(N.checkpoints("std"))
    idx = F.sampling(1e-4, NP, 1.0)[0]
    r = next(x for x in rows if (x["u"], x["w"], x["pulse"]) == (-0.5, -0.875, 2))
    d = g["basis"].weights(-0.5, -0.875)[0] @ g["V"][:, 2][:, idx] - toy(-0.5, -0.875, 5.0)[idx]
    assert r["err"] == pytest.approx(float(d @ d) / 1e-8, rel=1e-6)
    assert J.s10_pass([dict(r, err=0.1)]) and not J.s10_pass([dict(r, err=0.1), dict(r, err=0.1001)]) and not J.s10_pass([dict(r, err=float("nan"))])
    bad = lambda *uw: [dict(u=u, w=w, err=1.0 if (u, w) in uw else 0.0) for u, w in N.checkpoints("std")]          # noqa: E731
    assert J.s10_substitute(bad((-0.125, -1.0))) == "u" and J.s10_substitute(bad((-0.5, -1.125))) == "w"
    assert J.s10_substitute(bad((-0.125, -1.0), (-0.5, -0.875))) == "uw" and J.s10_substitute(bad()) is None


def test_s11_comparison_function():
    std = dict(lam_K=0.0, lam_A=50.0, s_hat=0.0, chi2_min=0.0)
    f = lambda **k: J.s11_compare(0.0, std, {**dict(lam_K=0.5, lam_A=49.0, s_hat=0.02, chi2_min=30.0), **k})       # noqa: E731
    assert f()["pass"] and f()["grid_share"]                                                    # χ²_min 은 통과 조건이 아니라 '격자 몫' 표지
    assert not f(s_hat=0.0201)["pass"] and not f(s_hat=-0.0201)["pass"]
    assert not f(lam_A=3.84)["pass"] and f(lam_A=3.85)["pass"]                                   # 상대 가설의 배제가 사라짐
    assert not f(lam_K=3.85)["pass"] and f(lam_K=3.85)["flip"]                                   # 자기 가설이 새로 배제됨 (글자대로: 두 판정 모두)
    assert not f(chi2_min=1.0)["grid_share"] and not f(s_hat=float("nan"))["pass"]


def test_conditions_attach_by_pulse_type_panel_and_observation():
    std = dict(lam_K=0.0, lam_A=50.0, s_hat=0.0, chi2_min=0.0)
    rows = [dict(variant="a", truth="s0", pulse=2, panel="N1", dt=1e-4, sigma=1e-4, **J.s11_compare(0.0, std, dict(std, chi2_min=1.5))),
            dict(variant="a", truth="s0", pulse=5, panel="N1", dt=1e-2, sigma=1e-4, **J.s11_compare(0.0, std, dict(std, lam_A=1.0))),
            dict(variant="a", truth="s0", pulse=7, panel="N1", dt=1e-2, sigma=1e-4, **J.s11_compare(0.0, std, dict(std, chi2_min=9.0))),
            dict(variant="b", truth="s1", pulse=9, panel="N1", dt=1e-4, sigma=1e-4, **J.s11_compare(0.0, std, dict(std, chi2_min=2.0)))]
    c = J.grid_conditions(rows)
    assert c("N1", 1e-4, 1e-4) == {"격자 몫": [2], "두께 격자 몫": [9]} and c("N1", 1.0, 1e-3) == {"격자 몫": [2], "두께 격자 몫": [9]}
    assert c("N1", 1e-2, 1e-4) == {"격자 몫": [2, 5], "두께 격자 몫": [9]}                       # 뒤집힌 짝은 그 (Δt · σ_V) 에만 · χ²_min 은 판정 조건의 것만
    assert c("N0", 1e-4, 1e-4) == {"격자 몫": [], "두께 격자 몫": []}


def test_cross_table_counts_pairs_and_width_comparison():
    c1 = {"c1": "가른다", "c2": "경계", "c3": "못 가른다"}
    t = J.cross_table(c1, {"c1": "분리", "c2": "분리", "c3": "비분리"})
    assert t[("가른다", "분리")] == 1 and t[("경계", "분리")] == 1 and t[("못 가른다", "비분리")] == 1 and sum(t.values()) == 3 and len(t) == 9
    with pytest.raises(ValueError):
        J.cross_table(c1, {"c1": "분리"})
    assert J.width_ok(1.0, 0.9) and not J.width_ok(1.0, 0.89) and J.width_ok(1.0, 1.001) and not J.width_ok(1.0, 1.0011)


# ------------------------------------------------------------------------------------------ 모으기 · 지도 · 문장 (만든 지표 파일)
from argparse import Namespace  # noqa: E402


def _code(i, p, d, t, s, j):
    return i * 1e5 + p * 1e3 + d * 100 + t * 10 + s * 3 + j


def _fake_fit(root, *, n0_touch=False):
    """지표 파일을 지어낸다. 규칙: Δt 0.1 · 1 ms 는 모두 분리 · 그 밖은 비분리. 예외 — (1 ms · 1 mV · N1) 의 s0 는 43 칸만 분리 ·
    (0.1 ms · 0.1 mV · N2) 의 s1 은 칸 열 곳에서 w 끝에 두 실현이 닿음 · (0.1 ms · 1 mV · N0) 의 s0.5 는 덮음률 0.85."""
    for k in ("prof", "ms"):
        (root / k).mkdir(parents=True)
    n = {}
    for i, (sh, wa) in enumerate(K.GROUPS):
        for p in range(12):
            for d in range(5):
                a = {f: np.zeros((4, 2, 3, 20)) for f in F.FIELDS}
                a["crb"] = np.ones((4, 2, 3))
                for t, s, j in itertools.product(range(4), range(2), range(3)):
                    a["s_hat"][t, s, j] = _code(i, p, d, t, s, j)
                    sep = d <= 1
                    if (d, s, j, t) == (1, 1, 1, 0):
                        n["a"] = n.get("a", 0) + 1
                        sep = n["a"] <= 43
                    a["lam_K"][t, s, j] = a["lam_A"][t, s, j] = 50.0 if sep else 0.0
                    a["W_s"][t, s, j] = 0.3 if sep else 1.0
                    a["cover"][t, s, j] = 1.0
                a["hi"][:] = 1.0
                a["n_pieces"][:] = 1.0
                if d == 0:
                    n["b"] = n.get("b", 0) + 1
                    if n["b"] <= 10:
                        a["touch_lo"][2, 0, 2, 3] = a["touch_hi"][2, 0, 2, 9] = 1.0
                    a["cover"][1, 1, 0, :3] = 0.0
                if d == 4 and n0_touch and (i, p) in ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (0, 8), (0, 9)):
                    a["touch_hi"][0, 1, 0] = 1.0                                                # 200 실현 > 192 (N0 · 1 s · 1 mV)
                np.savez(F._paths(root, "prof", sh, wa, p, d), **a)
                m = {f: np.zeros((4, 2, 20)) for f in ("cls", "n_near", "spread", "chi2", "s", "w", "reached", "nfev_med", "nfev_max", "below")}
                m["cls"][3] = 1.0                                                               # s0.375 만 flat_valley
                m["reached"][:, 0] = 1.0
                cell = K.cell_name(sh, wa, K.PULSES[p])
                m["two_way"] = np.array([[tn, cell, repr(K.DTS[d]), "0.0", "1.0", "0.0", "0.95" if tn != "s1" else "0.5", "0.9", "0.9", ""] for tn in K.TRUTHS], dtype=str) \
                    if d in (0, 1, 3) else np.empty((0, 10), dtype=str)
                np.savez(F._paths(root, "ms", sh, wa, p, d), **m)
    std = dict(lam_K=0.0, lam_A=50.0, s_hat=0.0, chi2_min=0.0)
    rows = [dict(variant="a", truth="s0", pulse=2, panel="N1", dt=1e-4, sigma=1e-4, **J.s11_compare(0.0, std, dict(std, chi2_min=1.5))),
            dict(variant="b", truth="s0", pulse=3, panel="N2", dt=1e-4, sigma=1e-4, **J.s11_compare(0.0, std, dict(std, chi2_min=1.5)))]
    J.jdump(root / "s11_rows.json", rows)


@pytest.fixture()
def final_run(tmp_path, monkeypatch):
    monkeypatch.setattr(F, "load_group", lambda *a: None)
    monkeypatch.setattr(F, "node_z", lambda g, p, dt, sg, pn: 7.0 if dt <= 1e-3 and (dt, sg, pn) != (1e-3, 1e-3, "N1") else 1.0)   # 43 칸짜리 조건은 z < 5 로

    def go(**k):
        _fake_fit(tmp_path / "fit", **k)
        (tmp_path / "tab").mkdir()
        rc = J.run_final(Namespace(nodes="-", fit=str(tmp_path / "fit"), tables=str(tmp_path / "tab"), grid="std"))
        return rc, json.loads((tmp_path / "tab" / "summary.json").read_text()), tmp_path / "tab"
    return go


def test_final_tables_keep_the_axis_order(final_run):
    rc, out, tab = final_run()
    seen = 0
    for t, tn in enumerate(K.TRUTHS):
        with open(tab / f"cells_{tn.replace('.', 'p')}.csv") as fh:
            for r in csv.DictReader(fh):
                sh, wa = r["cell"].split("|")[:2]
                i = [f"{a}|Wa{b:g}" for a, b in K.GROUPS].index(f"{sh}|{wa}")
                p = [f"SOC{a}|{b}{c}" for a, b, c in K.PULSES].index(r["cell"].split("|", 2)[2])
                want = _code(i, p, K.DTS.index(float(r["dt"])), t, K.SIGS.index(float(r["sigma"])), K.PANELS.index(r["panel"]))
                assert float(r["med_s_hat"]) == pytest.approx(want, rel=1e-5) and r["truth"] == tn
                seen += 1
    assert seen == 4 * 48 * 5 * 2 * 3
    assert all(f.stat().st_size < 1_000_000 for f in tab.iterdir())


def test_final_sentences_labels_and_conditions(final_run):
    rc, out, tab = final_run()
    assert rc == 0 and out["stops"] == [] and out["rule2b"]["pass"]
    got = {(s["kind"], s["dt"], s["sigma"], s["panel"]): s for s in out["sentences"]}
    allow = {(k, dt, sg, pn) for k in ("pure", "mixed") for dt in (1e-4, 1e-3) for sg in K.SIGS for pn in K.PANELS}
    assert set(got) == allow - {("pure", 1e-3, 1e-3, "N1"), ("pure", 1e-4, 1e-4, "N2")}                              # 43 칸 · 표지 열 칸
    assert got[("mixed", 1e-4, 1e-3, "N0")]["conditions"] == ["구간 보정 이상"] and got[("pure", 1e-4, 1e-3, "N0")]["conditions"] == []
    assert got[("pure", 1e-3, 1e-4, "N1")]["conditions"] == ["격자 몫 (SOC0.8|taf+)"] and got[("pure", 1e-3, 1e-3, "N2")]["conditions"] == ["두께 격자 몫 (SOC0.8|taf-)"]
    with open(tab / "split_width_map.csv") as fh:
        m = {(r["truth"], float(r["dt"]), float(r["sigma"]), r["panel"]): r for r in csv.DictReader(fh)}
    assert len(m) == 120
    assert (m[("s1", 1e-4, 1e-4, "N2")]["분리"], m[("s1", 1e-4, 1e-4, "N2")]["경계"], m[("s1", 1e-4, 1e-4, "N2")]["곱도 안 보임"]) == ("38", "10", "10")
    assert m[("s0", 1e-3, 1e-3, "N1")]["분리"] == "43" and m[("s0", 1e-3, 1e-3, "N1")]["비분리"] == "5" and m[("s1", 1.0, 1e-4, "N0")]["비분리"] == "48"
    assert out["multistart"]["by_verdict"]["분리"]["flat_valley"] == 48 * 2 * 2 * 20 and out["multistart"]["reached_frac"] == 0.5
    assert (out["two_way"]["n"], out["two_way"]["n_ok"], out["two_way"]["n_narrow"], out["two_way"]["n_wide"]) == (576, 432, 144, 0)


def test_final_stop_withholds_sentences(final_run):
    rc, out, _ = final_run(n0_touch=True)
    assert rc == 3 and out["stops"] == ["⑤ (N0)"] and out["sentences"] == [] and out["sentences_withheld_by_stop"] == 22
    assert out["rule5_n0"] == {"max_n": 200, "of": 3840, "pass": False}


def test_final_rule2b_stop(final_run, monkeypatch):
    monkeypatch.setattr(F, "node_z", lambda g, p, dt, sg, pn: 5.0)                              # Δt ≥ 10 ms 의 배제 0 과 어긋난다
    rc, out, _ = final_run()
    assert rc == 3 and out["stops"] == ["②(b)′"] and out["rule2b"]["n_fail"] == 48 * 3 * 2 * 2 + 5


def test_final_refuses_missing_tasks(final_run, tmp_path):
    _fake_fit(tmp_path / "fit")
    F._paths(tmp_path / "fit", "prof", "G2", 0.1, 11, 4).unlink()
    with pytest.raises(FileNotFoundError):
        J.gather(tmp_path / "fit", "prof", F.FIELDS)


# ------------------------------------------------------------------------------------------ 과제 단위 (장난감 마디 · 실현 2)
def test_multistart_task_and_two_way_rows(toy_out, monkeypatch):
    monkeypatch.setattr(K, "M", 2)
    g = F.load_group(toy_out, "G05", 0.1, "std")
    pr = F.fit_task(g, 0, 1)
    r = F.ms_task(g, 0, 1, pr, two_way=True)
    assert r["cls"].shape == (4, 2, 2) and np.all((r["cls"] >= 0) & (r["cls"] <= 3))
    assert np.all(r["reached"] == 1.0) and np.all(np.abs(r["below"]) <= 1e-6)                    # 쉬운 단위: 여덟 중 가장 낮은 것이 늘 프로파일 최소에 닿는다
    assert np.allclose(r["s"], pr["s_hat"][:, :, 1], atol=1e-4)
    tw = r["two_way"]
    assert [t["truth"] for t in tw] == list(K.TRUTHS) and all(t["error"] == "" for t in tw)
    for i, t in enumerate(tw):
        assert (t["lo"], t["hi"]) == (pr["lo"][i, 1, 1, 0], pr["hi"][i, 1, 1, 0]) and J.width_ok(t["hi"] - t["lo"], t["tw_hi"] - t["tw_lo"])
    assert F.ms_task(g, 0, 1, pr, two_way=False)["two_way"] == []


def test_misfit_task_uses_its_own_noise_and_truth(toy_out, monkeypatch):
    monkeypatch.setattr(K, "M", 2)
    g = F.load_group(toy_out, "G05", 0.1, "std")
    V = {"M2": g["truth"]["s0.5"], "M1": g["truth"]["s1"]}
    r = F.mis_task(g, 2, 1, V)
    assert r["s_hat"].shape == (2, 2, 3, 2) and np.all(np.isnan(r["chi2_true"]))
    idx, _, us = F.units(g, 2, 1e-3)
    Y, sig, _ = F.data_block(V["M1"][2][idx], "M1", K.cell_name("G05", 0.1, K.PULSES[2]), 1e-3)
    assert np.allclose(r["s_hat"][1, :, 2].ravel(), F.fit_block(us["N2"], Y, sig)["s_hat"], atol=1e-9)
    assert np.all(np.abs(np.median(r["s_hat"], axis=-1)[0] - 0.5) < 0.2) and np.all(np.abs(np.median(r["s_hat"], axis=-1)[1] - 1.0) < 0.2)


# ------------------------------------------------------------------------------------------ 중단 규칙을 부르는 단계의 배선 (지어낸 줄 · 종료 코드 · 요약 json)
def _step(tmp_path, cmd, grid="std"):
    a = Namespace(nodes=str(tmp_path / "n"), fit=str(tmp_path / "f"), tables=str(tmp_path / "t"), grid=grid)
    for d in ("n", "f", "t"):
        (tmp_path / d).mkdir(exist_ok=True)
    return {"s10": J.run_s10, "s11": J.run_s11, "rule2a": J.run_rule2a}[cmd](a)


def _nf(change):
    """noise_free 를 대신하는 가짜: 이름 · 판 · σ 마다 정답 줄을 만들고 change(줄) 이 고친다."""
    def fake(g, p, d, V, panels=K.PANELS):
        out = []
        for pn in panels:
            for name in V:
                for sg in K.SIGS:
                    st = K.s_true(name.split("/")[-1])
                    r = {"name": name, "s_true": st, "pulse": p, "dt": K.DTS[d], "sigma": sg, "panel": pn, "s_hat": st, "w_hat": -1.0, "chi2_min": 0.0, "chi2_true": 0.0,
                         "lam_K": 0.0 if st == 0 else 50.0, "lam_A": 0.0 if st == 1 else 50.0, "lo": st - 0.1, "hi": st + 0.1, "W_s": 0.1, "n_bad": 0.0, "_Wa": g["Wa"]}
                    change(r)
                    out.append(r)
        return out
    return fake


def test_s10_step_exit_codes_and_substitute(tmp_path, monkeypatch):
    monkeypatch.setattr(F, "load_group", lambda out, sh, wa, grid: {"shape": sh, "Wa": wa, "truth": {"s0.375": None}})
    monkeypatch.setattr(F, "noise_free", _nf(lambda r: None))
    err = {}
    monkeypatch.setattr(F, "s10_rows", lambda out, g, grid: [dict(shape=g["shape"], Wa=g["Wa"], u=u, w=w, pulse=p, err=err.get((g["shape"], u, w, p), 0.1), max_abs_V=0.0)
                                                             for u, w in N.checkpoints(grid) for p in range(12)])
    assert _step(tmp_path, "s10") == 0
    j = json.loads((tmp_path / "t" / "s10.json").read_text())
    assert j["pass"] and j["n"] == 288 and j["max_err"] == 0.1 and j["substitute"] is None
    err[("G2", -0.5, -0.875, 7)] = 0.1001
    assert _step(tmp_path, "s10") == 10                                                          # 첫 실패 = 대체로 (S10′)
    j = json.loads((tmp_path / "t" / "s10.json").read_text())
    assert not j["pass"] and j["substitute"] == "w" and j["n_over"] == 2                         # G2 의 셀 둘 (Wa 10 · 0.1)
    err[("G2", -0.5, -0.9375, 7)] = float("nan")
    assert _step(tmp_path, "s10", grid="w") == 3                                                 # 대체 뒤의 실패 = 멈춤


def test_s11_step_judges_only_the_fine_pair_at_the_finest_condition(tmp_path, monkeypatch):
    (tmp_path / "n" / "fine").mkdir(parents=True)
    for v in N.FINE:
        for t in N.FINE_TRUTHS:
            np.savez(tmp_path / "n" / "fine" / f"{v}_{t}.npz", V=np.zeros((12, 3)))
    monkeypatch.setattr(F, "load_group", lambda out, sh, wa, grid: {"shape": sh, "Wa": wa, "truth": {t: None for t in K.TRUTHS}})
    fin = lambda r: (r["dt"], r["sigma"]) == (1e-4, 1e-4)                                        # noqa: E731

    def go(change):
        monkeypatch.setattr(F, "noise_free", _nf(change))
        rc = _step(tmp_path, "s11")
        return rc, json.loads((tmp_path / "t" / "s11.json").read_text()), json.loads((tmp_path / "f" / "s11_rows.json").read_text())
    rc, j, rows = go(lambda r: None)
    assert rc == 0 and j["n_judged"] == 3 * 12 * 3 and len(rows) == 2 * 3 * 12 * 5 * 3 * 2

    def b_and_coarse(r):                                                                         # 두께판과 성긴 관측의 어긋남은 멈춤이 아니다
        if r["name"].startswith("b/") or (r["name"].startswith("a/") and not fin(r)):
            r.update(s_hat=r["s_hat"] + 0.5, lam_K=0.0, lam_A=0.0, chi2_min=9.0)
    rc, j, rows = go(b_and_coarse)
    assert rc == 0 and j["n_flip_other_obs_a"] > 0 and j["n_flip_b"] > 0 and j["max_chi2_min_b"] == 9.0
    c = J.grid_conditions(rows)("N1", 1e-2, 1e-3)
    assert c["격자 몫"] == list(range(12)) and c["두께 격자 몫"] == list(range(12))

    def one(field, v):
        def f(r):
            if r["name"] == "a/s1" and r["pulse"] == 5 and r["panel"] == "N2" and fin(r):
                r[field] = v
        return f
    for change, own, opp in ((one("s_hat", 1.0201), 0, 0), (one("lam_K", 1.0), 0, 1), (one("lam_A", 4.0), 1, 0)):
        rc, j, _ = go(change)
        assert (rc, j["pass"], j["n_fail"], j["n_flip_own"], j["n_flip_opposite"]) == (3, False, 1, own, opp)
        assert j["fails"][0]["pulse"] == "SOC0.5|lin-" and j["fails"][0]["panel"] == "N2"
    rc, j, rows = go(one("chi2_min", 40.0))                                                      # χ²_min 은 멈춤이 아니라 '격자 몫'
    assert rc == 0 and J.grid_conditions(rows)("N2", 1.0, 1e-3)["격자 몫"] == [5] and J.grid_conditions(rows)("N1", 1.0, 1e-3)["격자 몫"] == []


def test_rule2a_step_covers_every_cell_pulse_dt_panel(tmp_path, monkeypatch):
    monkeypatch.setattr(F, "load_group", lambda out, sh, wa, grid: {"shape": sh, "Wa": wa, "truth": {t: None for t in K.TRUTHS}})
    monkeypatch.setattr(F, "noise_free", _nf(lambda r: None))
    assert _step(tmp_path, "rule2a") == 0
    j = json.loads((tmp_path / "t" / "rule2a.json").read_text())
    assert j["n"] == 48 * 5 * 3 * 3 and j["n_fail"] == 0

    def bad(r):
        if (r["_Wa"], r["pulse"], r["dt"], r["sigma"], r["panel"], r["name"]) == (0.1, 11, 1.0, 1e-4, "N2", "s0.5"):
            r["chi2_min"] = 2e-6
    monkeypatch.setattr(F, "noise_free", _nf(bad))
    assert _step(tmp_path, "rule2a") == 3 and json.loads((tmp_path / "t" / "rule2a.json").read_text())["n_fail"] == 2      # 모양 둘 × Wa 0.1
