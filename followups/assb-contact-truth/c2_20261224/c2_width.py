"""C2 공용 — 근최적 폭의 두 갈래 측정 · 격자 프로파일 구간 · 다중 시작 분류 (설계서 DESIGN_C2_v1.md §2-6 · §2-7 · §3-4).

두 갈래 측정은 `bms-balancing/bms_balancing/verify.py` 의 `near_optimal_extrema` · `mode_profile_extrema` 와 같은 방법 · 같은 해법 설정이다.
그 두 함수는 모드를 `degradation_modes` 로 정해 계산하고 모드 함수를 받지 않아서 여기 다시 썼다 (중복 — §9 의 합칠 후보). 다른 점은 둘:
모드 함수를 인자로 받고, 한계가 '최솟값 × (1 + tol)' 이 아니라 'χ²_min + Δ' 다. 진단 전용 · 인용 금지."""
from __future__ import annotations

import numpy as np
from scipy.optimize import NonlinearConstraint, minimize


def lhs(n: int, lb, ub, seed: int) -> np.ndarray:
    """라틴 초입방 표본 n 개 (칸마다 하나 · 칸 안은 균등)."""
    lb, ub = np.asarray(lb, float), np.asarray(ub, float)
    rng = np.random.default_rng(seed)
    u = np.column_stack([(rng.permutation(n) + rng.random(n)) / n for _ in range(lb.size)])
    return lb + u * (ub - lb)


# -------------------------------------------------------------------------------------------- 두 갈래 폭
def _check(obj, best, limit, lb, ub):
    best = np.asarray(best, float)
    if best.shape != lb.shape or not np.all(np.isfinite(best)) or not np.isfinite(limit):
        raise ValueError("기준점 · 한계가 유한하지 않다 — 폭이 정의되지 않는다")
    if np.any(best < lb - 1e-12) or np.any(best > ub + 1e-12):
        raise ValueError("기준점이 상자 밖이다")
    f = float(obj(best))
    if not np.isfinite(f) or f > limit * (1 + 1e-9):
        raise RuntimeError(f"obj(best) = {f:.6g} 가 한계 {limit:.6g} 밖이다 — 전달된 기준값이 이 점의 값이 아니다")
    return best


def _in_box(q, lb, ub):
    q = np.asarray(q, float)
    return q.shape == lb.shape and np.all(np.isfinite(q)) and np.all(q >= lb - 1e-9) and np.all(q <= ub + 1e-9)


def near_optimal_extrema(obj, mode, best, limit, lb, ub, *, seeds=(), n_starts: int = 8, seed: int = 0) -> dict:
    """갈래 (i): obj(q) ≤ limit 을 제약으로 mode 를 최소 · 최대화 (SLSQP · 여러 시작)."""
    lb, ub = np.asarray(lb, float), np.asarray(ub, float)
    best = _check(obj, best, limit, lb, ub)
    bounds = list(zip(lb, ub))
    rng = np.random.default_rng(seed + 7)
    starts = [best] + [np.asarray(x, float) for x in list(seeds)[:n_starts]]
    for i in range(lb.size):
        for frac in (0.02, 0.98):
            q = best.copy()
            q[i] = lb[i] + frac * (ub[i] - lb[i])
            starts.append(q)
    starts += list(lb + rng.random((n_starts, lb.size)) * (ub - lb))
    con = NonlinearConstraint(lambda q: limit - obj(np.asarray(q, float)), 0.0, np.inf)
    feas = []
    for q in starts:
        if not _in_box(q, lb, ub):
            continue
        if obj(q) > limit:                                   # 먼저 근최적 집합 안으로 들여보낸다
            r0 = minimize(obj, q, method="L-BFGS-B", bounds=bounds, options={"maxiter": 300, "ftol": 1e-14})
            if np.isfinite(r0.fun):
                q = np.asarray(r0.x, float)
        if _in_box(q, lb, ub) and obj(q) <= limit * (1 + 1e-9):
            feas.append(q)
    if not feas:
        raise RuntimeError("근최적 집합 안에 유효한 점이 하나도 없다 — 폭을 0 으로 적지 않는다")
    vals = [float(mode(best))] + [float(mode(q)) for q in feas]
    for sign in (1.0, -1.0):
        for q0 in feas:
            r = minimize(lambda q: -sign * mode(q), q0, method="SLSQP", bounds=bounds, constraints=[con],
                         options={"maxiter": 200, "ftol": 1e-12})
            if np.isfinite(r.fun) and _in_box(r.x, lb, ub) and obj(np.asarray(r.x, float)) <= limit * (1 + 1e-9):
                vals.append(float(mode(r.x)))
    v = np.array(vals)
    if not np.all(np.isfinite(v)):
        raise RuntimeError("모드 값에 비유한이 있다")
    return {"min": float(v.min()), "max": float(v.max()), "span": float(v.max() - v.min()), "n_feasible": len(feas),
            "is_lower_bound": True}


def mode_profile_extrema(obj, mode, best, limit, lb, ub, *, n_grid: int = 21, n_starts: int = 3, seed: int = 0, hint=None) -> dict:
    """갈래 (ii): mode(q) = v 를 등식으로 묶고 obj 를 최소화해 v 가 도달 가능한지 묻는다 (힌트 둘레 ±50 % 에 격자)."""
    lb, ub = np.asarray(lb, float), np.asarray(ub, float)
    best = _check(obj, best, limit, lb, ub)
    bounds = list(zip(lb, ub))
    rng = np.random.default_rng(seed + 11)
    vb = np.array([mode(q) for q in lb + rng.random((256, lb.size)) * (ub - lb)])
    v_lo, v_hi, v_best = float(vb.min()), float(vb.max()), float(mode(best))
    g_lo, g_hi = v_lo, v_hi
    if hint is not None:
        pad = max((hint[1] - hint[0]) * 0.5, 1e-4)
        a, b = max(v_lo, hint[0] - pad), min(v_hi, hint[1] + pad)
        if b > a:
            g_lo, g_hi = a, b
    grid = np.unique(np.concatenate([np.linspace(g_lo, g_hi, n_grid), [v_best]]))
    starts = [best] + list(lb + rng.random((n_starts, lb.size)) * (ub - lb))
    att = []
    for v in grid:
        con = {"type": "eq", "fun": (lambda q, _v=v: mode(q) - _v)}
        hit = np.inf
        for q0 in starts:
            r = minimize(obj, q0, method="SLSQP", bounds=bounds, constraints=[con], options={"maxiter": 200, "ftol": 1e-12})
            q = np.asarray(r.x, float)
            if not np.isfinite(r.fun) or not _in_box(q, lb, ub) or abs(mode(q) - v) > 1e-6 * max(1.0, abs(v)):
                continue
            hit = min(hit, float(obj(q)))
        if hit <= limit * (1 + 1e-9):
            att.append(float(v))
    if not att:
        att = [v_best]
    return {"min": min(att), "max": max(att), "span": max(att) - min(att), "n_attainable": len(att), "n_grid": int(grid.size),
            "is_lower_bound": True}


def two_way_width(obj, mode, best, chi2_min: float, delta: float, lb, ub, *, seeds, seed: int = 0) -> dict:
    """두 갈래의 합집합 [min, max]. 국소 해법이라 여전히 하한이다."""
    limit = float(chi2_min) + float(delta)
    if not np.isfinite(limit) or delta < 0:
        raise ValueError("한계가 유한한 값이 아니다")
    a = near_optimal_extrema(obj, mode, best, limit, lb, ub, seeds=seeds, seed=seed)
    b = mode_profile_extrema(obj, mode, best, limit, lb, ub, seed=seed, hint=(a["min"], a["max"]))
    lo, hi = min(a["min"], b["min"]), max(a["max"], b["max"])
    return {"min": lo, "max": hi, "span": hi - lo, "a": a, "b": b, "is_lower_bound": True}


# -------------------------------------------------------------------------------------------- 격자 프로파일의 구간
def grid_interval(grid, values, delta: float) -> dict:
    """격자 위의 프로파일에서 격자 최솟값 + delta 안의 점들 — 이어진 조각마다 [처음, 끝] · 폭은 조각 길이의 합 (점 하나면 0)."""
    g, v = np.asarray(grid, float), np.asarray(values, float)
    inside = np.isfinite(v) & (v - np.nanmin(v) <= delta)
    idx = np.where(inside)[0]
    cut = np.where(np.diff(idx) > 1)[0]
    lo_i, hi_i = np.concatenate([[idx[0]], idx[cut + 1]]), np.concatenate([idx[cut], [idx[-1]]])
    pieces = [(float(g[a]), float(g[b])) for a, b in zip(lo_i, hi_i)]
    return {"pieces": pieces, "lo": pieces[0][0], "hi": pieces[-1][1], "width": float(sum(b - a for a, b in pieces)),
            "n_pieces": len(pieces), "n_in": int(idx.size), "wall_lo": bool(inside[0]), "wall_hi": bool(inside[-1])}


def overlap(pieces, lo: float, hi: float) -> float:
    return float(sum(max(0.0, min(b, hi) - max(a, lo)) for a, b in pieces))


# -------------------------------------------------------------------------------------------- 다중 시작 분류
def classify_multistart(rows, *, spread_tol: float, near: float = 1.0) -> dict:
    """rows = [{i, warm, chi2, coord}] → unique_min · flat_valley · multimodal · other (§2-7 · §12-3 의 9).
    퍼짐 = 가장 낮은 χ² 의 해에서 좌표마다 잰 거리의 최대. warm start 가 섞이면 세 갈래의 뜻이 깨지므로 거부한다 (F21b)."""
    if any(r["warm"] for r in rows):
        raise ValueError("warm start 가 섞여 있다")
    c = np.array([r["chi2"] for r in rows], float)
    q = np.array([r["coord"] for r in rows], float)
    k = int(np.argmin(c))
    d = np.max(np.abs(q - q[k]), axis=1)
    m = c <= c[k] + near
    n_near, s_near, s_all = int(m.sum()), float(d[m].max()), float(d.max())
    if n_near >= 2 and s_near > spread_tol:
        cls = "flat_valley"
    elif n_near == len(rows):
        cls = "unique_min"
    elif n_near == 1 and s_all > spread_tol:
        cls = "multimodal"
    else:
        cls = "other"
    return {"cls": cls, "n_near": n_near, "spread_near": s_near, "spread_all": s_all, "chi2_best": float(c[k]), "n": len(rows)}
