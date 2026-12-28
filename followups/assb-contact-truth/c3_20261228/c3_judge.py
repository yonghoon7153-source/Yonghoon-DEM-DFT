"""C3 판정기 — 잡음 · 문턱 · 부호 규칙 · 사다리 · 거짓 주장 세기. 설계서 DESIGN_C3_v1.md §4-3 – §4-7 · 읽기 고정 §12-2. 진단 전용 · 인용 금지.
행 하나 = truth 하나: id · group · app (chg | dis) · soc · t1 [h] · qb · xc · ret [(몫, 조성)] · fr · rw · fw · D2 · D10 [mV] · G (한 바퀴 증가)."""
from __future__ import annotations

import math

import numpy as np
from scipy.optimize import brentq

import c3_ledger as L

NOISE = {"낙관": dict(sD=0.1, drift=0.0, delta=0.05, sQ=1e-4), "보통": dict(sD=0.3, drift=0.02, delta=0.5, sQ=2e-3), "비관": dict(sD=1.0, drift=0.1, delta=2.0, sQ=5e-3)}
SIGN = {"chg": 1, "dis": -1}                                      # 3 단을 주장하는 D 의 부호
ALPHA, DETECT, COVER, R4, HOLD, NDRAW = 0.05, 0.90, 0.90, 0.04, 1.3, 1000
R_MAX, F_MAX, R_STAR_MAX = 30.0, 1e-6, 0.05                       # '읽힌다' 의 선 (§4-6 규칙 3)
Z90, Z95 = 1.2815515655446004, 1.6448536269514722


# ------------------------------------------------------------------------------------ 잡음과 문턱 (§4-5)
def sigma(nz: str, t2: float) -> float:
    return math.hypot(NOISE[nz]["sD"], NOISE[nz]["drift"] * t2)


def d_crit(nz: str, t2: float) -> float:
    return 5 * sigma(nz, t2) + NOISE[nz]["delta"]


def q_crit(nz: str) -> float:
    return 5 * math.sqrt(2) * NOISE[nz]["sQ"]


def noise(key: str, nz: str, n: int = NDRAW):
    return np.random.default_rng(L.seed(f"{key}|{nz}")).standard_normal((2, n))


def observe(D, G, nz: str, t2: float, push: float, key: str, n: int = NDRAW):
    """(잰 D, 잰 한 바퀴 증가). push = 어긋남 δ 를 넣는 방향 (+1 · −1 · 0)"""
    z = noise(key, nz, n)
    return D + push * NOISE[nz]["delta"] + sigma(nz, t2) * z[0], G + math.sqrt(2) * NOISE[nz]["sQ"] * z[1]


# ------------------------------------------------------------------------------------ 사다리 (§4-6 규칙 4 · §4-7)
def r_needed(dv_mV, xc: float, qb: float):
    """전압이 dv 만큼 움직이려면 적어도 얼마가 돌아와야 하나 — 올랐으면 x_top 의 입자, 내렸으면 x₀ 의 입자로"""
    dv = np.asarray(dv_mV, float)
    xm = L.x_of_U(L.U(xc) + dv * 1e-3)
    num, den = np.where(dv > 0, xc - xm, xm - xc), np.where(dv > 0, xm - L.XT, L.X0 - xm)
    return np.where(dv == 0, 0.0, np.where(den > 0, qb * num / np.where(den > 0, den, 1.0), np.inf))


def rungs(app: str, D, G, xc: float, qb: float, nz: str, t2: float) -> dict:
    D, G, c = np.asarray(D, float), np.asarray(G, float), d_crit(nz, t2)
    over = np.abs(D) > c
    need = r_needed(np.where(over, np.sign(D) * (np.abs(D) - c), 0.0), xc, qb)
    hold = over & (need > np.maximum(G + q_crit(nz), HOLD * G))
    r2 = over & ~hold
    r3 = r2 & (SIGN[app] * D > 0)
    return {"r1": G > q_crit(nz), "r2": r2, "r3": r3, "vague": r2 & ~r3, "hold": hold}


def rate(app, D, G, xc, qb, nz, t2, push, key, n=NDRAW, rung="r3") -> float:
    d, g = observe(D, G, nz, t2, push, key, n)
    return float(np.mean(rungs(app, d, g, xc, qb, nz, t2)[rung]))


_GL = np.polynomial.legendre.leggauss(400)


def p_claim(app, D, G, xc, qb, nz, t2, push, delta=None) -> float:
    """3 단 주장이 나올 확률의 닫힌 식 (보류까지). delta 를 주면 실제 어긋남만 바꾼다 — 문턱은 가정한 δ 그대로."""
    s, sg = SIGN[app], sigma(nz, t2)
    mu = s * (D + push * (NOISE[nz]["delta"] if delta is None else delta))
    a = max((d_crit(nz, t2) - mu) / sg, -9.0)
    if a >= 9.0:
        return 0.0
    z, w = 0.5 * (9.0 - a) * _GL[0] + 0.5 * (9.0 + a), 0.5 * (9.0 - a) * _GL[1]
    need = r_needed(s * np.maximum(mu + sg * z - d_crit(nz, t2), 1e-300), xc, qb)
    gmin = np.minimum(need - q_crit(nz), need / HOLD)              # 보류가 아니려면 잰 증가가 이보다 커야 한다
    tail = 0.5 * np.array([math.erfc((g - G) / (2 * NOISE[nz]["sQ"])) for g in gmin])
    return float(np.sum(w * np.exp(-0.5 * z * z) / math.sqrt(2 * math.pi) * tail))


# ------------------------------------------------------------------------------------ 주장의 참 · 거짓
def claim_is_true(row: dict) -> bool:
    """돌아온 (끊겨 있던) 무리 가운데 주장한 종류 — 시험 상태보다 Li 가 적은 (충전) · 많은 (방전) 것 — 이 하나라도 있는가. 이어져 있던 무리의 주장은 늘 거짓이다."""
    s = SIGN[row["app"]]
    return any(s * (row["xc"] - comp) > 0 for r, comp in row["ret"] if r > 0)


def lagged(app: str, x_hold: float, xc: float) -> bool:
    """이름 (판정에는 쓰지 않는다): 유지가 끝났을 때 시험 상태의 조성을 넘어서지 못한 이어진 입자"""
    return SIGN[app] * (xc - x_hold) >= 0


def _D(row: dict, t2: float) -> float:
    return row["D2"] if t2 == 2 else row["D10"]


def rate_row(row: dict, nz: str, t2: float = 10, n: int = NDRAW) -> float:
    """3 단 주장이 나올 비율 — 거짓이면 어긋남을 주장 쪽으로, 참이면 반대쪽으로"""
    push = SIGN[row["app"]] * (-1 if claim_is_true(row) else 1)
    return rate(row["app"], _D(row, t2), row["G"], row["xc"], row["qb"], nz, t2, push, row["id"], n)


def rate2_row(row: dict, nz: str, t2: float = 10, n: int = NDRAW) -> float:
    """2 단 주장이 나올 비율 — 두 부호 가운데 나쁜 쪽"""
    return max(rate(row["app"], _D(row, t2), row["G"], row["xc"], row["qb"], nz, t2, p, row["id"], n, "r2") for p in (1, -1))


def last_pass(passes: dict, order):
    """덜 느린 것부터 보아, 그 값까지 모두 통과한 가장 느린 값 (없으면 None)"""
    best = None
    for v in order:
        if not passes[v]:
            break
        best = v
    return best


def r_star_grid(det: dict):
    """그 값과 그보다 큰 시험값이 모두 검출 확률 0.90 이상인 가장 적은 몫"""
    return last_pass({r: p >= DETECT for r, p in det.items()}, sorted(det, reverse=True))


def r_star_solved(app, xc, qb, reach: dict, nz, t2):
    """계단 식 × 도달 비율 (이웃한 두 몫 사이는 직선) 이 검출 확률 0.90 에 필요한 전압에 닿는 몫"""
    need, comp, rs = d_crit(nz, t2) + NOISE[nz]["delta"] + Z90 * sigma(nz, t2), L.XT if app == "chg" else L.X0, sorted(reach)
    f = lambda r: abs(L.step_mV(qb, xc, [(r, comp)])) * float(np.interp(r, rs, [reach[k] for k in rs])) - need
    return float(brentq(f, 1e-9, 0.5, xtol=1e-12)) if f(0.5) > 0 else None


def w_flip(app, s, xc, nz, t2, qb: float = 0.9):
    """조성 s 의 느린 무리가 이어진 몫 qb 가운데 얼마부터 거짓 주장 (확률 > 0.05) 이 되나 — 다 쉰 계단 · 보류는 안 봄 · 없으면 None"""
    need = d_crit(nz, t2) - NOISE[nz]["delta"] - Z95 * sigma(nz, t2)
    f = lambda w: SIGN[app] * 1e3 * float(L.U(((qb - w) * xc + w * s) / qb) - L.U(xc)) - need
    return float(brentq(f, 0.0, qb, xtol=1e-13)) if f(qb) > 0 else None


# ------------------------------------------------------------------------------------ 4 단 (§4-6 규칙 6 · 부록 A-7)
def sigma_s(r, xm, xc, qb, nz, t2):
    sv = math.hypot(sigma(nz, t2), NOISE[nz]["delta"]) * 1e-3
    return np.hypot((1 + qb / r) * sv / np.abs(L.dU(xm)), (xm - xc) * qb / r ** 2 * math.sqrt(2) * NOISE[nz]["sQ"])


def coverage(row: dict, nz: str, t2: float = 10, n: int = NDRAW):
    """적은 조성 구간이 참값을 담는 비율. 어긋남은 두 쪽으로 다 넣어 보고 낮은 쪽을 쓴다 (§4-5 '늘 불리한 쪽 부호로')."""
    both = [c for c in (cover_one_side(row, nz, t2, n, side) for side in ("반대쪽", "주장 쪽")) if c]
    return min(both, key=lambda c: c["cover"]) if both else None


def cover_one_side(row: dict, nz: str, t2: float, n: int, side: str):
    """3 단이 서고 읽은 몫이 0.04 이상인 뽑기에서, 적은 조성 구간 (± 2σ_s) 이 참값을 담는 비율. 그런 뽑기가 5 % 에 못 미치면 None."""
    d, g = observe(_D(row, t2), row["G"], nz, t2, SIGN[row["app"]] * (1 if side == "주장 쪽" else -1), row["id"], n)
    use = rungs(row["app"], d, g, row["xc"], row["qb"], nz, t2)["r3"] & (g >= R4)
    if use.sum() < 0.05 * n:
        return None
    d, g, xc, qb = d[use], g[use], row["xc"], row["qb"]
    xm = L.x_of_U(L.U(xc) + d * 1e-3)
    s_true = sum(r * s for r, s in row["ret"]) / sum(r for r, _ in row["ret"])
    ok = np.abs(xm + (xm - xc) * qb / g - s_true) <= 2 * sigma_s(g, xm, xc, qb, nz, t2)
    return {"n": int(use.sum()), "cover": float(np.mean(ok)), "s_true": s_true, "side": side}


# ------------------------------------------------------------------------------------ 한 칸의 판정 (접근 × SOC × 잡음 묶음)
def judge_cell(rows, app, soc, nz, need, t1: float = 10, t2: float = 10, exclude=()) -> dict:
    sel = [r for r in rows if (r["app"], r["soc"], r["t1"]) == (app, soc, t1) and r["id"] not in exclude]
    sel = [r for r in sel if all(math.isfinite(v) for v in (_D(r, t2), r["G"], r["xc"]))]
    out = {"app": app, "soc": soc, "noise": nz, "t1": t1, "t2": t2, "missing": sorted(set(need) - set(exclude) - {r["id"] for r in sel})}
    if out["missing"]:
        return dict(out, status="미판정", rule1a=None, fail_a=[], r_P=None, f_P=None, rung3=False, r_star=None, r_star_solved=None, readable=False, rung2=False, rung4=False, rates={}, rates2={}, detect={}, cover={})
    slow = [r for r in sel if r["group"] in ("N2", "N3")]
    first = [r for r in sel if r["group"] in ("N0", "N1", "N4") or (r["group"][0] == "G" and not claim_is_true(r))]
    rates = {r["id"]: rate_row(r, nz, t2) for r in first + slow}
    fail = [r["id"] for r in first if rates[r["id"]] > ALPHA]
    last = {}
    for k, slowest_last in (("rw", False), ("fw", True)):
        v = sorted({r[k] for r in slow if r[k] is not None}, reverse=slowest_last)
        last[k] = last_pass({x: all(rates[r["id"]] <= ALPHA for r in slow if r[k] == x) for x in v}, v)
    g1 = [r for r in sel if r["group"] == "G1" and r["fr"] == 1.0 and claim_is_true(r)]
    det = {L.g_full(r["ret"]): rate_row(r, nz, t2) for r in g1}
    reach = {L.g_full(r["ret"]): _D(r, t2) / L.step_mV(r["qb"], r["xc"], r["ret"]) for r in g1}
    star = r_star_grid(det)
    rates2 = {r["id"]: rate2_row(r, nz, t2) for r in sel if r["group"] in ("N0", "N1", "N4")}
    rung3 = not fail and last["rw"] is not None and last["fw"] is not None
    cov = {r["id"]: coverage(r, nz, t2) for r in sel if r["group"] in ("G1", "G2", "G3") and claim_is_true(r) and L.g_full(r["ret"]) >= 0.05 - 1e-12}
    seen = [c["cover"] for c in cov.values() if c]
    return dict(out, status="판정", rule1a=not fail, fail_a=fail, r_P=last["rw"], f_P=last["fw"], rung3=rung3, r_star=star,
                r_star_solved=r_star_solved(app, g1[0]["xc"], g1[0]["qb"], reach, nz, t2) if g1 else None,
                readable=bool(rung3 and star is not None and star <= R_STAR_MAX and last["rw"] >= R_MAX and last["fw"] <= F_MAX),
                rung2=all(p <= ALPHA for p in rates2.values()), rung4=bool(rung3 and seen and min(seen) >= COVER), rates=rates, rates2=rates2, detect=det, cover=cov)
