"""C2a 본 적합 · 판정의 검산 — 적합 (c2a_fit.py) 과 판정 (c2a_judge.py) 을 import 하지 않고 따로 짠 계산이다. 진단 전용 · 인용 금지.
count  실현별 배열 (fit/prof/*.npz) 에서 판정 · 지도 · 문장 · 중단 규칙을 따로 세어 tables/ 의 표와 대조한다.
refit  무작위 단위에서 표본 · 잡음 · 보간 · 군더더기 · 최소화를 처음부터 따로 계산해 배열의 χ²_min · Λ_K · Λ_A · 구간 끝 · W_s 와 대조한다 (같이 쓰는 것 = 푼 마디 파일과 등록된 전류).
z      순수 truth 의 잡음 0 Λ (= 상대 가설까지의 거리 제곱) 를 따로 구해 규칙 ②(b)′ 표의 z² 와 대조한다.
사용: python -B recount_c2a3.py <count|refit|z> --out <묶음 폴더> --tables <표 폴더> [--n 40 --seed 1]"""
import argparse
import csv
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.interpolate import BSpline, make_interp_spline
from scipy.optimize import minimize, minimize_scalar

HERE = Path(__file__).resolve().parent
CELLS = [("G05", "10"), ("G2", "10"), ("G05", "0.1"), ("G2", "0.1")]                 # 배열의 첫 축 (셀 넷)
PULSES = [(s, a, d) for s in ("0.8", "0.5", "0.2") for a in ("lin", "taf") for d in "+-"]
DT, SV, PANEL = ("0.0001", "0.001", "0.01", "0.1", "1"), ("0.0001", "0.001"), ("N0", "N1", "N2")
TRUTH = {"s0": (0.0, -1.0), "s0.5": (-0.5, -1.0), "s1": (-1.0, -1.0), "s0.375": (-0.375, -1.0)}
TN = list(TRUTH)
CUT = 3.84


def fit_file(out, kind, c, p, d):
    return Path(out) / "fit" / kind / f"{CELLS[c][0]}_Wa{CELLS[c][1]}_p{p:02d}_d{d}.npz"


def label(c, p):
    return f"{CELLS[c][0]}|Wa{CELLS[c][1]}|SOC{PULSES[p][0]}|{PULSES[p][1]}{PULSES[p][2]}"


# ---------------------------------------------------------------------------------------------- count
def count(a):
    n_file = 0
    verdict, cover, touch0, opp = {}, defaultdict(list), defaultdict(int), {}
    for c in range(4):
        for p in range(12):
            for d in range(5):
                with np.load(fit_file(a.out, "prof", c, p, d)) as z:
                    A = {k: z[k] for k in ("lam_K", "lam_A", "W_s", "touch_lo", "touch_hi", "cover")}
                n_file += 1
                for (t, tn) in enumerate(TN):
                    for s in range(2):
                        for j in range(3):
                            K, L, W = (A[k][t, s, j] for k in ("lam_K", "lam_A", "W_s"))
                            assert K.shape == (20,) and all(np.isfinite(x).all() for x in (K, L, W))
                            outK, outA = [k > CUT for k in K], [x > CUT for x in L]          # 순수 j0 가설 배제 · 순수 면적 가설 배제
                            good = sum({"s0": outA, "s1": outK}.get(tn) or [x and y for x, y in zip(outK, outA)])
                            hit = sum(1 for x, y in zip(A["touch_lo"][t, s, j], A["touch_hi"][t, s, j]) if x > 0 or y > 0)
                            if j == 0:
                                touch0[(d, s)] += hit
                            med = sorted(W)[9] / 2 + sorted(W)[10] / 2
                            blind = j > 0 and hit >= 2
                            v = "분리" if good >= 18 and not blind else ("비분리" if med >= 0.9 else "경계")
                            verdict[(tn, c, p, d, s, j)] = (v, blind, good)
                            cover[(tn, d, s, j)] += list(A["cover"][t, s, j])
                            if tn in ("s0", "s1") and j < 2:
                                opp[(tn, c, p, d, s, j)] = good
    T = Path(a.tables)
    rep = {"files": n_file, "verdicts": len(verdict)}
    # 지도
    rows = list(csv.DictReader(open(T / "split_width_map.csv", encoding="utf-8")))
    bad, m = [], {}
    for r in rows:
        k = (r["truth"], DT.index(f"{float(r['dt']):g}"), SV.index(f"{float(r['sigma']):g}"), PANEL.index(r["panel"]))
        mine = [verdict[(k[0], c, p, *k[1:])] for c in range(4) for p in range(12)]
        n = {v: sum(x[0] == v for x in mine) for v in ("분리", "경계", "비분리")}
        n["곱도 안 보임"] = sum(x[1] for x in mine)
        m[k] = n["분리"]
        cv = float(np.mean(cover[k]))
        if any(int(r[q]) != n[q] for q in n) or abs(float(r["coverage"]) - cv) > 1e-5 or (r["구간 보정 이상"] == "True") != (cv < 0.9):
            bad.append([*k, n, cv, r])
    rep["map_rows"], rep["map_mismatch"] = len(rows), len(bad)
    # 칸 표
    nb = nc = 0
    for tn in TN:
        for r in csv.DictReader(open(T / f"cells_{tn.replace('.', 'p')}.csv", encoding="utf-8")):
            c, p = next((c, p) for c in range(4) for p in range(12) if label(c, p) == r["cell"])
            v = verdict[(tn, c, p, DT.index(f"{float(r['dt']):g}"), SV.index(f"{float(r['sigma']):g}"), PANEL.index(r["panel"]))]
            nc += 1
            nb += (r["verdict"], r["label_P"], int(r["n_ok"])) != (v[0], str(v[1]), v[2])
    rep["cell_rows"], rep["cell_mismatch"] = nc, nb
    # 문장 (44 칸 이상)
    S = json.loads((T / "summary.json").read_text(encoding="utf-8"))
    mine = {("pure", d, s, j) for d in range(5) for s in range(2) for j in range(3) if m[("s0", d, s, j)] >= 44 and m[("s1", d, s, j)] >= 44} | \
           {("mixed", d, s, j) for d in range(5) for s in range(2) for j in range(3) if m[("s0.5", d, s, j)] >= 44}
    got = {(x["kind"], DT.index(f"{x['dt']:g}"), SV.index(f"{x['sigma']:g}"), PANEL.index(x["panel"])) for x in S["sentences"]}
    rep["sentences_mine"], rep["sentences_file"], rep["sentences_equal"] = len(mine), len(got), mine == got or bool(S["stops"])
    # 문장의 '격자 몫' 조건 — S11 표에서 다시 만든다
    cond = defaultdict(set)
    for r in csv.DictReader(open(T / "s11.csv", encoding="utf-8")):
        k = (r["variant"], f"{float(r['dt']):g}", f"{float(r['sigma']):g}")
        if k[1:] == ("0.0001", "0.0001") and float(r["chi2_min"]) > 1:
            for d in DT:
                for s in SV:
                    cond[(r["variant"], r["panel"], d, s)].add(r["pulse"])
        if (float(r["lam_K_std"]) > CUT) != (float(r["lam_K"]) > CUT) or (float(r["lam_A_std"]) > CUT) != (float(r["lam_A"]) > CUT):
            cond[(r["variant"], r["panel"], *k[1:])].add(r["pulse"])
    nb = 0
    for x in S["sentences"]:
        for v, name in (("a", "격자 몫"), ("b", "두께 격자 몫")):
            want = cond[(v, x["panel"], f"{x['dt']:g}", f"{x['sigma']:g}")]
            txt = next((q for q in x["conditions"] if q.startswith(name + " (")), "")
            nb += {q for q in txt[len(name) + 2:-1].split(", ") if q} != want or (bool(want) and x["text"].find(txt) < 0)
        want = any(np.mean(cover[(t, DT.index(f"{x['dt']:g}"), SV.index(f"{x['sigma']:g}"), PANEL.index(x["panel"]))]) < 0.9 for t in (("s0", "s1") if x["kind"] == "pure" else ("s0.5",)))
        nb += ("구간 보정 이상" in x["conditions"]) != want
    rep["sentence_condition_mismatch"] = nb
    # ⑤ N0 · ②(b)′
    rep["rule5_max"], rep["rule5_limit"] = max(touch0.values()), 0.05 * 4 * 48 * 20
    nb = app = 0
    low = 20
    for r in csv.DictReader(open(T / "rule2b.csv", encoding="utf-8")):
        c, p = next((c, p) for c in range(4) for p in range(12) if label(c, p) == r["cell"])
        k = (c, p, DT.index(f"{float(r['dt']):g}"), SV.index(f"{float(r['sigma']):g}"), PANEL.index(r["panel"]))
        n1, n0 = opp[("s1", *k)], opp[("s0", *k)]
        nb += (int(r["n_s1"]), int(r["n_s0"])) != (n1, n0)
        if float(r["z"]) >= 5:
            app += 1
            low = min(low, n1, n0)
    rep["rule2b_applies"], rep["rule2b_min_count"], rep["rule2b_count_mismatch"] = app, low, nb
    # 다중 시작 — 갈래는 (가까운 시작 수 · 퍼짐) 으로, 도달은 프로파일의 최소와 다시 견준다
    by, nb, reach, n_ms = {v: [0, 0, 0, 0] for v in ("분리", "경계", "비분리")}, 0, 0, 0
    for c in range(4):
        for p in range(12):
            for d in range(5):
                with np.load(fit_file(a.out, "ms", c, p, d)) as z, np.load(fit_file(a.out, "prof", c, p, d)) as q:
                    B = {k: z[k] for k in ("cls", "n_near", "spread", "chi2", "s", "reached")}
                    cm, sh = q["chi2_min"][:, :, 1], q["s_hat"][:, :, 1]
                for t, tn in enumerate(TN):
                    for s in range(2):
                        v = verdict[(tn, c, p, d, s, 1)][0]
                        for m in range(20):
                            k, near, wide = int(B["cls"][t, s, m]), int(B["n_near"][t, s, m]), bool(B["spread"][t, s, m] > 0.05 * (1 + 1e-9))
                            want = {1} if near >= 2 and wide else ({0} if near == 8 else ({2, 3} if near == 1 else {3}))
                            got_there = abs(B["s"][t, s, m] - sh[t, s, m]) <= 0.01 + 1e-9 and abs(B["chi2"][t, s, m] - cm[t, s, m]) <= 0.01 + 1e-9
                            nb += k not in want or bool(B["reached"][t, s, m]) != bool(got_there)
                            by[v][k] += 1
                            reach += got_there
                            n_ms += 1
    names = ("unique_min", "flat_valley", "multimodal", "other")
    rep["multistart_n"], rep["multistart_mismatch"], rep["multistart_reached"] = n_ms, nb, reach / n_ms
    rep["multistart_table_equal"] = all(S["multistart"]["by_verdict"][v][k] == by[v][i] for v in by for i, k in enumerate(names)) and abs(S["multistart"]["reached_frac"] - reach / n_ms) < 1e-9
    rep["stops_file"] = S["stops"]
    txt = json.dumps(rep, ensure_ascii=False, indent=1, default=lambda x: x.item())                    # numpy 수를 파이썬 수로
    print(txt)
    (T / "recount_count.json").write_text(txt + "\n", encoding="utf-8")
    ok = not (rep["map_mismatch"] or rep["cell_mismatch"] or rep["sentence_condition_mismatch"] or rep["rule2b_count_mismatch"] or rep["multistart_mismatch"]) and rep["sentences_equal"] and rep["multistart_table_equal"]
    ok = ok and len(rows) == 120 and nc == 5760 and n_ms == 38400
    return 0 if ok else 1


# ---------------------------------------------------------------------------------------------- 처음부터 따로 하는 적합
def times(t_len):
    return np.concatenate([np.arange(5000) * 1e-4, 0.5 + np.arange(int(round((t_len - 0.5) / 0.01)) + 1) * 0.01])


def sample(dt):
    """전류가 바뀐 뒤의 시각이 Δt 의 배수인 표본 (t > 0) — 펄스 10 s 와 휴지 60 s."""
    tp, tr = times(10.0), times(60.0)
    pick = lambda t: np.flatnonzero((t > 1e-9) & (np.abs(t / dt - np.round(t / dt)) < 1e-6))          # noqa: E731
    ip, ir = pick(tp), pick(tr)
    return np.concatenate([ip, tp.size + ir]), ip.size


class Surf:
    """(셀 · 펄스 · Δt) 의 마디 전압을 B-스플라인 계수로 바꿔 (u, w) 에서 표본 전체를 바로 낸다."""

    def __init__(self, V, idx):
        self.U, self.W = np.arange(-16, 5) / 8.0, np.arange(-12, -3) / 8.0
        su = make_interp_spline(self.U, V[:, :, idx], k=3, axis=0)
        sw = make_interp_spline(self.W, np.moveaxis(su.c, 1, 0), k=3, axis=0)
        self.tu, self.tw, self.C = su.t, sw.t, sw.c                                                   # C[b (w), a (u), 표본]

    def __call__(self, u, w):
        bu = BSpline.design_matrix(np.array([u]), self.tu, 3).tocoo()
        bw = BSpline.design_matrix(np.array([w]), self.tw, 3).tocoo()
        i, j = slice(bw.col.min(), bw.col.max() + 1), slice(bu.col.min(), bu.col.max() + 1)
        x, y = np.zeros(self.tw.size - 4), np.zeros(self.tu.size - 4)
        x[bw.col], y[bu.col] = bw.data, bu.data
        return np.einsum("b,a,ban->n", x[i], y[j], self.C[i, j])


_V = {}


def nodes(out, c):
    if c not in _V:
        sh, wa = CELLS[c]
        _V[c] = np.array([[np.load(Path(out) / "nodes" / f"{sh}_Wa{wa}_u{u / 8:+.4f}_w{w / 8:+.4f}.npz")["V"] for w in range(-12, -3)] for u in range(-16, 5)])
    return _V[c]


def chi2(surf, y, X, sigma):
    def f(u, w):
        r = y - surf(u, w)
        if X.shape[1]:
            r = r - X @ np.linalg.solve(X.T @ X, X.T @ r)
        return float(r @ r) / sigma ** 2
    return f


def regress(panel, n_pulse_part, n, current):
    i = np.zeros(n)
    i[:n_pulse_part] = current
    return np.column_stack([i, np.ones(n)])[:, :PANEL.index(panel)]


def prof(f, s):
    """s 를 고정하고 w 를 최소화 (상자 u ∈ [−2, 0.5] · w ∈ [−1.5, −0.5])."""
    lo = -1.5 if s == 0 else max(-1.5, (-2.0 / s if s > 0 else 0.5 / s))
    g = np.linspace(lo, -0.5, 33)
    v = [f(s * w, w) for w in g]
    best = min(v)
    for i in range(33):
        if (i == 0 or v[i] <= v[i - 1]) and (i == 32 or v[i] <= v[i + 1]) and v[i] < best + 0.05 * abs(best) + 50:
            best = min(best, minimize_scalar(lambda w: f(s * w, w), bounds=(g[max(i - 1, 0)], g[min(i + 1, 32)]), method="bounded", options={"xatol": 1e-10}).fun)
    return best


def global_min(f):
    U, W = np.linspace(-2, 0.5, 26), np.linspace(-1.5, -0.5, 11)
    G = np.array([[f(u, w) for w in W] for u in U])
    P = np.pad(G, 1, constant_values=np.inf)
    loc = [(G[i, j], i, j) for i in range(26) for j in range(11) if G[i, j] <= min(P[i, j + 1], P[i + 2, j + 1], P[i + 1, j], P[i + 1, j + 2])]
    best = (np.inf, 0, 0)
    for _, i, j in sorted(loc)[:4]:
        x = np.array([U[i], W[j]])
        for _ in range(2):                                                                            # 좁은 골짜기라 다시 시작한다 (마지막 자리는 아래의 1 차원 최소화가 정한다)
            r = minimize(lambda x: f(*x), x, method="Nelder-Mead", bounds=[(-2, 0.5), (-1.5, -0.5)], options={"xatol": 1e-6, "fatol": 1e-6, "maxiter": 300})
            x = r.x
        if r.fun < best[0]:
            best = (float(r.fun), float(r.x[0]), float(r.x[1]))
    # 골짜기를 따라 한 번 더: s 둘레에서 프로파일의 최소
    s = best[1] / best[2]
    r = minimize_scalar(lambda q: prof(f, q), bounds=(max(s - 0.02, -1), min(s + 0.02, 4)), method="bounded", options={"xatol": 1e-8})
    return (float(r.fun), float(r.x)) if r.fun < best[0] else (best[0], s)


def data(out, c, p, tn):
    """truth 는 마디 위의 해 그대로 (s 0.375 도 대체 격자에서는 마디다)."""
    u, w = TRUTH[tn]
    return nodes(out, c)[int(round(u * 8)) + 16, int(round(w * 8)) + 12, p]


def refit(a):
    cur = json.loads((HERE.parent / "c1_20261124" / "spikes6" / "s6_registered.json").read_text())["pulse_I_A"]
    rng, rows = np.random.default_rng(a.seed), []
    for n in range(a.n):
        c, p, t, s, j, m = (int(rng.integers(0, k)) for k in (4, 12, 4, 2, 3, 20))
        c, d = (a.seed + n // 5) % 4, n % 5                                                           # 셀 넷 · Δt 다섯을 고르게
        if a.only_d is not None:                                                                      # 도중 점검용: Δt 하나만 · 이미 끝난 파일만
            d = a.only_d
            if not fit_file(a.out, "prof", c, p, d).exists():
                continue
        tn, dt, sg = TN[t], float(DT[d]), float(SV[s])
        idx, np_ = sample(dt)
        key = f"c2a|{tn}|{label(c, p)}|dt{DT[d]}|sv{SV[s]}|m{m}"
        noise = np.random.default_rng(101 + int(hashlib.sha1(key.encode()).hexdigest()[:6], 16)).normal(0.0, sg, size=idx.size)
        f = chi2(Surf(nodes(a.out, c)[:, :, p], idx), data(a.out, c, p, tn)[idx] + noise, regress(PANEL[j], np_, idx.size, cur[PULSES[p][1] + PULSES[p][2]]), sg)
        cm, sh = global_min(f)
        K, L = prof(f, 0.0) - cm, prof(f, 1.0) - cm
        with np.load(fit_file(a.out, "prof", c, p, d)) as z:
            o = {k: float(z[k][t, s, j, m]) for k in ("chi2_min", "s_hat", "lam_K", "lam_A", "lo", "hi", "wall", "W_s", "n_pieces")}
        ends = [abs(prof(f, o[k]) - cm - CUT) for k, bit in (("lo", 1), ("hi", 2)) if not int(o["wall"]) & bit]
        g = np.linspace(0, 1, 51)
        W = float(np.mean([prof(f, x) - cm <= CUT for x in g[:-1] + 0.01]))                           # 칸 가운데 50 점으로 어림한 W_s
        rows.append({"cell": label(c, p), "truth": tn, "dt": dt, "sigma": sg, "panel": PANEL[j], "m": m, "n": idx.size, "chi2_min": cm, "d_chi2_min": o["chi2_min"] - cm, "s_hat": sh, "d_s_hat": o["s_hat"] - sh,
                     "lam_K": K, "d_lam_K": o["lam_K"] - K, "lam_A": L, "d_lam_A": o["lam_A"] - L, "d_ends": max(ends, default=0.0), "W_s": o["W_s"], "W_s_50": W, "n_pieces": o["n_pieces"],
                     "same_K": (K > CUT) == (o["lam_K"] > CUT), "same_A": (L > CUT) == (o["lam_A"] > CUT)})
        print(n, rows[-1]["cell"], tn, DT[d], SV[s], PANEL[j], f"dχ² {rows[-1]['d_chi2_min']:.2e} dΛ {rows[-1]['d_lam_K']:.2e} {rows[-1]['d_lam_A']:.2e} 끝 {rows[-1]['d_ends']:.1e} W {o['W_s']:.3f}/{W:.2f}", flush=True)
    T = Path(a.tables)
    with open(T / f"recount_refit_{a.seed}.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)
    rel = lambda k, q: abs(k) / max(1.0, abs(q))                                                      # noqa: E731
    res = {"n": len(rows), "verdict_bits_differ": sum(not (r["same_K"] and r["same_A"]) for r in rows), "max_abs_d_chi2_min": max(abs(r["d_chi2_min"]) for r in rows),
           "code_higher_than_mine_max": max(r["d_chi2_min"] for r in rows), "max_rel_d_lam": max(max(rel(r["d_lam_K"], r["lam_K"]), rel(r["d_lam_A"], r["lam_A"])) for r in rows),
           "max_d_ends": max(r["d_ends"] for r in rows), "max_abs_dW_vs_50pt": max(abs(r["W_s"] - r["W_s_50"]) for r in rows)}
    print(json.dumps(res, ensure_ascii=False))
    (T / f"recount_refit_{a.seed}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0


def z_five(target, fam, proj):
    """C1 의 정의 그대로 따로: 다섯 마디 (w −1.5 … −0.5) 를 log f 의 이차식으로 잇되 반 칸마다 가장 가까운 세 마디를 쓴다. 최소 ‖target − V(f)‖."""
    x, best = np.array([-1.5, -1.25, -1.0, -0.75, -0.5]), np.inf
    t, F_ = proj(target), np.array([proj(v) for v in fam])
    for k in range(8):                                                                                # 반 칸 여덟
        lo, hi = -1.5 + 0.125 * k, -1.375 + 0.125 * k
        near = np.sort(np.argsort(np.abs(x - 0.5 * (lo + hi)))[:3])
        a, b, c = x[near]
        L = lambda w: np.array([(w - b) * (w - c) / ((a - b) * (a - c)), (w - a) * (w - c) / ((b - a) * (b - c)), (w - a) * (w - b) / ((c - a) * (c - b))])   # noqa: E731
        D = t[None, :] - F_[near]
        G = D @ D.T                                                                                   # Σ L = 1 이므로 잔차 = Σ L_k (t − F_k)
        f = lambda w: float(L(w) @ G @ L(w))                                                          # noqa: E731
        g = np.linspace(lo, hi, 9)
        v = [f(w) for w in g]
        m = int(np.argmin(v))
        best = min(best, min(v), minimize_scalar(f, bounds=(g[max(m - 1, 0)], g[min(m + 1, 8)]), method="bounded", options={"xatol": 1e-12}).fun)
    return np.sqrt(max(best, 0.0))


def zcheck(a):
    """순수 두 가설 사이의 잡음 없는 거리 z (rule2b.csv) 를 두 길로 따로: 같은 정의 (다섯 마디 이차식) · 더 촘촘한 보간 (아홉 마디 스플라인)."""
    cur = json.loads((HERE.parent / "c1_20261124" / "spikes6" / "s6_registered.json").read_text())["pulse_I_A"]
    T = {(r["cell"], f"{float(r['dt']):g}", f"{float(r['sigma']):g}", r["panel"]): r for r in csv.DictReader(open(Path(a.tables) / "rule2b.csv", encoding="utf-8"))}
    same, spl, hit = [], [], []
    for c in range(4):
        V = nodes(a.out, c)                                                                           # (u, w, 펄스, 시각)
        five = [0, 2, 4, 6, 8]
        for p in range(12):
            A_, K_ = np.array([V[8 + (w - 4), w, p] for w in five]), V[16][five, p]                   # 순수 면적 선 u = w · 순수 j₀ 선 u = 0
            for d in range(5):
                idx, np_ = sample(float(DT[d]))
                S = Surf(V[:, :, p], idx)
                for j in (0, 1):
                    X = regress(PANEL[j], np_, idx.size, cur[PULSES[p][1] + PULSES[p][2]])
                    proj = (lambda v: v) if j == 0 else (lambda v: v - X[:, 0] * (X[:, 0] @ v) / (X[:, 0] @ X[:, 0]))
                    z5 = min(z_five(A_[2][idx], K_[:, idx], proj), z_five(K_[2][idx], A_[:, idx], proj)) / 1e-3
                    lam = min(prof(chi2(S, data(a.out, c, p, "s1")[idx], X, 1e-3), 0.0), prof(chi2(S, data(a.out, c, p, "s0")[idx], X, 1e-3), 1.0))
                    for s, q in (("0.001", 1.0), ("0.0001", 10.0)):
                        r = T[(label(c, p), DT[d], s, PANEL[j])]
                        same.append(z5 * q / float(r["z"]))
                        spl.append(np.sqrt(lam) * q / float(r["z"]))
                        if np.sqrt(lam) * q >= 5:
                            hit.append(min(int(r["n_s1"]), int(r["n_s0"])))
    same, spl = np.array(same), np.array(spl)
    res = {"n": int(same.size), "z_same_def_over_table_min": float(same.min()), "z_same_def_over_table_max": float(same.max()), "z_spline_over_table_min": float(spl.min()), "z_spline_over_table_max": float(spl.max()),
           "rule2b_applies_spline": len(hit), "rule2b_min_count_spline": min(hit)}
    print(json.dumps(res))
    (Path(a.tables) / "recount_z.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    return 0 if max(abs(same.min() - 1), abs(same.max() - 1)) < 1e-5 else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("count", "refit", "z"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--tables", required=True)
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--only-d", type=int, default=None)
    A = ap.parse_args()
    sys.exit({"count": count, "refit": refit, "z": zcheck}[A.cmd](A))
