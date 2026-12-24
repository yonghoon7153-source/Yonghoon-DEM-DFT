"""C2b — OCV 만의 3 매개 적합 (θ 손실 u · LAM_PE ℓ · LLI λ). 설계서 DESIGN_C2_v1.md §3 · 읽기 고정 §12-3. 진단 전용 · 인용 금지.

Li 는 Q_x (연결 부피 전체의 Δx = 1 당 전하) 로, 전하는 신품 창 용량 Q_win = Q_x·(X0 − XT) 로 나눠 쓴다.
사용: python -I c2b_ocv.py <s13|plumb|oeq|pocv|judge> --out <dir> [--procs N]   (환경변수 C1_COPY)"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize, minimize_scalar

HERE = Path(__file__).resolve().parent
C1 = HERE.parent / "c1_20261124"
for _p in (os.environ["C1_COPY"], str(C1), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import c2_width as W  # noqa: E402

REG = json.loads((C1 / "spikes6" / "s6_registered.json").read_text())
XT, X0 = float(REG["x_top"]), float(REG["x0_assembled"])      # U⁻¹(4.3 V) · U⁻¹(3.0 V) — C1 6 차 등록점
DX = X0 - XT
V_LOW, DQ, SQ, DELTA = 3.0, 0.002, 1e-4, 3.84
MS, SV, M_REAL = (0.05, 0.10, 0.20), (1e-4, 1e-3), 5
LB, UB = np.zeros(3), np.full(3, 0.5)
GRID = {k: np.round(np.arange(0, hi + 5e-4, 1e-3), 6) for k, hi in (("u", 0.5), ("l", 0.5), ("lam", 0.5), ("a", 0.75))}
MODES = {"u": lambda q: float(q[0]), "l": lambda q: float(q[1]), "lam": lambda q: float(q[2]),
         "a": lambda q: float(1.0 - (1.0 - q[0]) * (1.0 - q[1]))}
NM = {"xatol": 1e-7, "fatol": 1e-12, "maxiter": 4000, "maxfev": 4000}      # degradation-degeneracy/src/fitting.py _NM_OPTIONS 와 같은 값


# -------------------------------------------------------------------------------------------- OCP 표
def ocp_exact(x: float) -> float:
    import c1_truth as tr
    return tr.ocp(float(x))


class OcvTable:
    """U(x) 의 20,001 점 표 + 3 차 보간 (§12-3 의 4): [XT, 0.99] 균일 · 그 뒤 1 − x 를 기하 간격으로 1,001 점."""

    def __init__(self, n: int = 20001, n_end: int = 1001):
        self.split, self.n = 0.99, n
        a = np.linspace(XT, self.split, n - n_end + 1)
        self.h, self.na = a[1] - a[0], a.size - 1
        self.d0, self.lr = 1.0 - self.split, np.log((1.0 - X0) / (1.0 - self.split)) / (n_end - 1)
        b = 1.0 - self.d0 * np.exp(self.lr * np.arange(n_end))
        b[-1] = X0
        self.x = np.concatenate([a, b[1:]])
        self.u = np.array([ocp_exact(t) for t in self.x])
        self.c = CubicSpline(self.x, self.u).c

    def __call__(self, x):
        """(U, dU/dx)"""
        x = np.asarray(x, float)
        i = np.minimum(((x - XT) / self.h).astype(np.int64), self.na - 1)
        e = x > self.split
        if np.any(e):
            j = (np.log(np.maximum(1.0 - x[e], 1e-300) / self.d0) / self.lr).astype(np.int64)
            i[e] = self.na + np.minimum(j, self.x.size - self.na - 2)
        i = np.clip(i, 0, self.x.size - 2)
        t = x - self.x[i]
        c0, c1, c2, c3 = self.c[:, i]
        return ((c0 * t + c1) * t + c2) * t + c3, (3.0 * c0 * t + 2.0 * c1) * t + c2

    def mid(self, first: int = 50, last: int = 50):
        m = 0.5 * (self.x[1:] + self.x[:-1])
        return np.concatenate([m[:first], m[-last:]])


_TAB = None


def ocv_table() -> OcvTable:
    global _TAB
    if _TAB is None:
        _TAB = OcvTable()
    return _TAB


# -------------------------------------------------------------------------------------------- truth · 장부
def truth_cases() -> list[dict]:
    out = []
    for board, modes in (("H", ("u_x0", "u_xtop", "l_li", "l_de")), ("F", ("u_x0", "u_xtop", "l_li", "l_de", "lam", "pair"))):
        out += [{"board": board, "mode": md, "m": m} for md in modes for m in MS]
        out.append({"board": board, "mode": "fresh", "m": 0.0})
    for c in out:
        c["key"] = f"{c['board']}|{c['mode']}|{c['m']:.2f}"
    return out


def ledger(c: dict) -> dict:
    """첫 충전이 끝난 때의 Li 장부 (Q_x 단위 · 조립 상태의 합 = X0). 도금 칸은 H 에서 저장고로 나간 몫이다."""
    m, md = c["m"], c["mode"]
    u = m if md in ("u_x0", "u_xtop") else 0.0
    l = m if md in ("l_li", "l_de", "pair") else 0.0
    p = (1.0 - u) * (1.0 - l)
    x_iso = X0 if md == "u_x0" else XT                       # 고립된 때의 x
    x_dead = X0 if md == "l_li" else 0.0                     # li: 품은 채 죽는다 · de: 재고로 내놓는다
    lost = m * DX if md == "lam" else (m * X0 if md == "pair" else 0.0)
    released = p * (X0 - XT) + u * (X0 - x_iso) + l * (X0 - x_dead)
    return {"p": p, "connected": p * XT, "isolated": u * x_iso, "dead": l * x_dead, "plated": released - lost, "lost": lost}


def truth_end(c: dict) -> dict:
    L = ledger(c)
    room, li = L["p"] * DX, L["plated"]                      # 양극이 받을 수 있는 몫 · 도금된 몫
    lim = "li" if c["board"] == "F" and li < room * (1.0 - 1e-12) else "cathode"
    q = li if lim == "li" else room
    return {"qend": q / DX, "limited_by": lim, "x_end": XT + q / L["p"], "p": L["p"]}


def truth_modes(c: dict) -> dict:
    return {"a": 1.0 - ledger(c)["p"], "lam": c["m"] if c["mode"] == "lam" else 0.0}


def qgrid(qend: float) -> np.ndarray:
    q = (np.arange(int(1.0 / DQ) + 1) + 0.5) * DQ
    return q[q <= qend * (1.0 + 1e-12)]


def clean_curve(c: dict, tab: OcvTable):
    e = truth_end(c)
    q = qgrid(e["qend"])
    return q, tab(XT + q * DX / e["p"])[0], e["qend"]


# -------------------------------------------------------------------------------------------- 잡음 · 자료
def noise_key(case_key: str, sigma_V: float, r: int) -> str:
    return f"C2b|{case_key}|sV{sigma_V:g}|r{r}"


def seed_of(key: str) -> int:
    return 101 + int(hashlib.sha1(key.encode()).hexdigest()[:6], 16)


def make_data(c: dict, sigma_V: float, r, tab: OcvTable) -> dict:
    """r = 0…4 실현 · r = None 은 잡음 0 (대수 예상 §3-5 와의 대조 — 판정에 쓰지 않는다)."""
    from src.curves import add_noise
    q, v, qe = clean_curve(c, tab)
    if r is None:
        return {"q": q, "V": v, "qobs": qe, "sigma": sigma_V, "board": c["board"]}
    k = noise_key(c["key"], sigma_V, r)
    return {"q": q, "V": add_noise(v, sigma_V, seed_of(k)), "sigma": sigma_V, "board": c["board"],
            "qobs": qe * float(add_noise(np.ones(1), SQ, seed_of(k + "|Q"))[0])}


# -------------------------------------------------------------------------------------------- 적합 모형 (§3-3)
def model_map(q, board: str):
    """(u, ℓ, λ) → (p, x_end, Q̂_end)"""
    p = (1.0 - q[0]) * (1.0 - q[1])
    lam = q[2] if board == "F" else 0.0
    return p, X0 - lam * DX / p, p - lam


def model_v(qg, q, board: str, tab: OcvTable) -> np.ndarray:
    p, _, qe = model_map(q, board)
    v = np.full(qg.shape, V_LOW)
    s = qg <= qe * (1.0 + 1e-12)
    v[s] = tab(np.minimum(XT + qg[s] * DX / p, X0))[0]
    return v


class Chi2:
    def __init__(self, data: dict, tab: OcvTable):
        self.d, self.tab, self.w, self.qs = data, tab, 1.0 / data["sigma"], SQ * data["qobs"]
        self.F = data["board"] == "F"

    def g_p(self, p: float, lam: float):
        """(χ², ∂/∂p, ∂/∂λ) — 모형은 (u, ℓ) 를 p 로만 본다."""
        d, qe = self.d, (p - lam if self.F else p)
        n = int(np.searchsorted(d["q"], qe * (1.0 + 1e-12), side="right"))
        qg = d["q"][:n]
        v, dv = self.tab(np.minimum(XT + qg * DX / p, X0))
        r = (d["V"][:n] - v) * self.w
        tail = (d["V"][n:] - V_LOW) * self.w
        e = (d["qobs"] - qe) / self.qs
        f = float(r @ r + tail @ tail + e * e)
        gp = float(2.0 * (r @ (dv * qg)) * self.w * DX / (p * p) - 2.0 * e / self.qs)
        return f, gp, (2.0 * e / self.qs if self.F else 0.0)

    def __call__(self, q) -> float:
        return self.g_p((1.0 - q[0]) * (1.0 - q[1]), q[2])[0]

    def fg(self, q):
        f, gp, gl = self.g_p((1.0 - q[0]) * (1.0 - q[1]), q[2])
        return f, np.array([-gp * (1.0 - q[1]), -gp * (1.0 - q[0]), gl])


OPT = {"maxiter": 500, "ftol": 1e-15, "gtol": 1e-9, "maxls": 50}


def lam_hat(obj: Chi2, p: float) -> float:
    """p 를 묶었을 때 끝 전하를 맞추는 λ (F) — 자료의 끝점은 언제나 관측된 끝 전하보다 칸 반 (10 σ_Q) 안쪽이라 잘림이 바뀌지 않는다."""
    return float(np.clip(p - obj.d["qobs"], 0.0, 0.5)) if obj.F else 0.0


def global_best(obj: Chi2, seed: int) -> dict:
    """p 를 0.001 간격으로 훑어 어림 → 1 차원 다듬기 · 라틴 초입방 8 시작 L-BFGS-B 와 대조해 낮은 쪽."""
    ps = np.arange(0.25, 1.0005, 1e-3)
    f = [obj.g_p(p, lam_hat(obj, p))[0] for p in ps]
    k = int(np.argmin(f))
    r = minimize_scalar(lambda p: obj.g_p(p, lam_hat(obj, p))[0], bounds=(ps[max(k - 1, 0)], min(ps[min(k + 1, ps.size - 1)], 1.0)),
                        method="bounded", options={"xatol": 1e-13, "maxiter": 300})
    p = float(r.x) if r.fun <= f[k] else float(ps[k])
    if obj.g_p(1.0, lam_hat(obj, 1.0))[0] < obj.g_p(p, lam_hat(obj, p))[0]:
        p = 1.0
    s = 1.0 - np.sqrt(p)
    best = {"q": np.array([s, s, lam_hat(obj, p)]), "p": p, "lam": lam_hat(obj, p)}
    best["chi2"] = obj(best["q"])
    lb = [minimize(obj.fg, q0, jac=True, method="L-BFGS-B", bounds=list(zip(LB, UB)), options=OPT) for q0 in W.lhs(8, LB, UB, seed)]
    j = min(lb, key=lambda t: t.fun)
    best["chi2_lbfgs"] = float(j.fun)
    if j.fun < best["chi2"] - 1e-6:
        q = np.clip(j.x, LB, UB)
        best.update(q=q, p=float((1 - q[0]) * (1 - q[1])), lam=float(q[2]), chi2=float(j.fun))
    return best


def _min2(fun, starts, bounds):
    lo, hi = np.array(bounds).T
    best = (np.inf, None)
    for s in starts:
        r = minimize(fun, np.clip(s, lo, hi), jac=True, method="L-BFGS-B", bounds=bounds, options=OPT)
        if r.fun < best[0]:
            best = (float(r.fun), r.x)
    return best


def mode_profile(obj: Chi2, mode: str, best: dict) -> np.ndarray:
    """0.001 격자마다 모드를 묶고 나머지 둘을 최소화 (L-BFGS-B · 시작 3 = 이웃 격자점의 해 · 자료에서 어림한 해 · 상자 가운데)."""
    g, out, prev = GRID[mode], [], None
    box = [(0.0, 0.5), (0.0, 0.5)]
    for v in g:
        if mode in ("u", "l"):
            def fun(z, v=v):
                f, gp, gl = obj.g_p((1.0 - v) * (1.0 - z[0]), z[1])
                return f, np.array([-gp * (1.0 - v), gl])
            guess, bd = np.array([1.0 - best["p"] / (1.0 - v), best["lam"]]), box
        elif mode == "lam":
            def fun(z, v=v):
                f, gp, _ = obj.g_p((1.0 - z[0]) * (1.0 - z[1]), v)
                return f, np.array([-gp * (1.0 - z[1]), -gp * (1.0 - z[0])])
            pp = float(np.clip(obj.d["qobs"] + v, 0.25, 1.0)) if obj.F else best["p"]
            guess, bd = np.array([1.0 - np.sqrt(pp)] * 2), box
        else:
            p = 1.0 - v
            def fun(z, p=p):
                f, _, gl = obj.g_p(p, z[1])
                return f, np.array([0.0, gl])
            bd = [(max(0.0, 1.0 - 2.0 * p), min(0.5, 1.0 - p)), (0.0, 0.5)]
            guess = np.array([0.5 * (bd[0][0] + bd[0][1]), lam_hat(obj, p)])
        mid = np.array([0.5 * (a + b) for a, b in bd])
        f, z = _min2(fun, [guess, mid] + ([prev] if prev is not None else []), bd)
        prev = z
        out.append(f)
    return np.array(out)


def mode_interval(obj: Chi2, mode: str, best: dict) -> dict:
    pr = mode_profile(obj, mode, best)
    r = W.grid_interval(GRID[mode], pr, DELTA)
    r["chi2_grid_min"] = float(pr.min())
    return r


def refined_interval(obj: Chi2, mode: str, best: dict) -> tuple[float, float]:
    """격자 없이 끝을 근 찾기로 구한 구간 — 진단 전용 (§12-3 의 5). mode 는 a 또는 lam (F)."""
    if mode == "a":
        fun = lambda a: obj.g_p(1.0 - a, lam_hat(obj, 1.0 - a))[0]   # noqa: E731
        c, lo, hi = 1.0 - best["p"], 0.0, 0.75
    else:
        def fun(lam):
            r = minimize_scalar(lambda p: obj.g_p(p, lam)[0], bounds=(max(0.25, best["p"] - 2e-3), min(1.0, best["p"] + 2e-3)), method="bounded",
                                options={"xatol": 1e-12, "maxiter": 200})
            return min(r.fun, obj.g_p(1.0, lam)[0]) if best["p"] > 1.0 - 2e-3 else r.fun
        c, lo, hi = best["lam"], 0.0, 0.5
    t = min(best["chi2"], fun(c)) + DELTA
    ends = []
    for wall, sgn in ((lo, -1.0), (hi, 1.0)):
        st, x = 1e-7, c
        while True:
            y = c + sgn * st
            if (y - wall) * sgn >= 0:
                y = wall
            if fun(y) > t:
                ends.append(float(brentq(lambda s: fun(s) - t, *sorted((x, y)), xtol=1e-13)) if x != y else float(y))
                break
            if y == wall:
                ends.append(float(wall))
                break
            x, st = y, st * 2.0
    return ends[0], ends[1]


# -------------------------------------------------------------------------------------------- 판정 (§3-6 · §12-3 의 6)
def judge(c: dict, iv: dict) -> dict:
    """실현 하나의 규칙 ① · ② · ③. 적용되지 않는 규칙은 None."""
    m, t, eps = c["m"], truth_modes(c), 1e-9
    r1 = r2 = None
    if c["mode"] not in ("fresh", "lam"):
        r1 = bool(all(W.overlap(iv[k]["pieces"], 0.0, m) >= 0.9 * m - eps for k in ("u", "l")))
    if c["mode"] != "fresh":
        chk = ["a"] + (["lam"] if c["mode"] == "lam" else [])
        r2 = bool(all(any(a - eps <= t[k] <= b + eps for a, b in iv[k]["pieces"]) and iv[k]["width"] <= 0.1 * m + eps for k in chk))
    r3 = bool(iv["lam"]["n_in"] == GRID["lam"].size) if c["board"] == "H" else None
    return {"r1": r1, "r2": r2, "r3": r3}


def harness_ok(w_profile: float, w_two_way: float) -> bool:
    return bool(0.9 * w_profile - 1e-9 <= w_two_way <= w_profile + 1e-3 + 1e-9)


# -------------------------------------------------------------------------------------------- 실현 하나
def run_one(job) -> dict:
    key, sv, r = job
    t0 = time.time()
    tab, c = ocv_table(), {x["key"]: x for x in truth_cases()}[key]
    obj = Chi2(make_data(c, sv, r, tab), tab)
    sd = seed_of(noise_key(key, sv, -1 if r is None else r) + "|fit")
    best = global_best(obj, sd)
    iv = {k: mode_interval(obj, k, best) for k in ("u", "l", "lam", "a")}
    out = {"key": key, "sigma_V": sv, "r": r, "n": int(obj.d["q"].size), "chi2_min": best["chi2"], "chi2_lbfgs": best["chi2_lbfgs"],
           "p_hat": best["p"], "lam_hat": best["lam"], "iv": iv, "rules": judge(c, iv)}
    if r is not None:
        ref = {"a": refined_interval(obj, "a", best)}
        if c["mode"] == "lam":
            ref["lam"] = refined_interval(obj, "lam", best)
        out["refined"] = ref
        ms = []
        for i, q0 in enumerate(W.lhs(8, LB, UB, sd + 1)):
            z = minimize(obj, q0, method="Nelder-Mead", bounds=list(zip(LB, UB)), options=NM)
            ms.append({"i": i, "warm": False, "chi2": float(z.fun), "coord": [float(z.x[0]), float(z.x[1])], "lam": float(z.x[2]), "nfev": int(z.nfev)})
        out["ms"] = dict(W.classify_multistart(ms, spread_tol=0.2 * c["m"]), rows=ms) if c["m"] > 0 else None
        seeds = [np.array([*s["coord"], s["lam"]]) for s in sorted(ms, key=lambda s: s["chi2"])]
        tw = {}
        for k, md in MODES.items():
            try:
                w = W.two_way_width(obj, md, best["q"], best["chi2"], DELTA, LB, UB, seeds=seeds, seed=sd % 100000)
                tw[k] = {"min": w["min"], "max": w["max"], "span": w["span"], "a_span": w["a"]["span"], "b_span": w["b"]["span"],
                         "ok": harness_ok(iv[k]["width"], w["span"])}
            except RuntimeError as e:
                tw[k] = {"error": str(e)[:160], "ok": False}
        out["two_way"] = tw
    out["elapsed_s"] = time.time() - t0
    return out


def jobs(real=(None, *range(M_REAL))):
    return [(c["key"], s, r) for c in truth_cases() for s in SV for r in real]


def _conv(o):
    if isinstance(o, (np.floating, np.integer, np.bool_)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def dump(obj, path):
    Path(path).write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=_conv) + "\n")


# -------------------------------------------------------------------------------------------- 단계
def st_s13(out: Path, procs: int):
    tab = ocv_table()
    rng = np.random.default_rng(13)
    x = np.concatenate([rng.uniform(XT, X0, 10000), tab.mid(50, 50)])
    d = np.abs(tab(x)[0] - np.array([ocp_exact(t) for t in x]))
    r = {"spike": "S13", "n_table": tab.n, "n_points": int(x.size), "max_abs_V": float(d.max()), "at_1_minus_x": float(1 - x[int(d.argmax())]),
         "limit_V": 1e-7, "U_x_top": ocp_exact(XT), "U_x0": ocp_exact(X0), "pass": bool(d.max() <= 1e-7)}
    dump(r, out / "s13.json")
    print("S13", "PASS" if r["pass"] else "FAIL")
    return 0 if r["pass"] else 3


def st_oeq(out: Path, procs: int):
    from multiprocessing import get_context
    js, t0, n = jobs(), time.time(), 0
    ocv_table()                                              # fork 전에 표를 만들어 나눠 쓴다
    with get_context("fork").Pool(procs) as pool, open(out / "oeq.jsonl", "w") as f:
        for r in pool.imap_unordered(run_one, js, chunksize=1):
            f.write(json.dumps(r, ensure_ascii=False, default=_conv) + "\n")
            f.flush()
            n += 1
    print(f"oeq {n}/{len(js)} · {time.time() - t0:.0f} s")
    return 0 if n == len(js) else 4


def st_plumb(out: Path, procs: int):
    """축소 묶음 — 예외가 없는지만 본다. 값은 버리고 찍지 않는다."""
    ks = ("H|u_x0|0.05", "F|lam|0.20")
    for k in ks:
        run_one((k, 1e-3, 0))
    run_one(("F|fresh|0.00", 1e-4, None))
    print("plumb: 예외 없음 (결과 버림)")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("s13", "plumb", "oeq"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sys.exit({"s13": st_s13, "plumb": st_plumb, "oeq": st_oeq}[a.stage](out, a.procs))


if __name__ == "__main__":
    main()
