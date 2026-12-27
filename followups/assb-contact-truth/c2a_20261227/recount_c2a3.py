"""C2a 본 적합 · 판정의 검산 — 적합 (c2a_fit.py) 과 판정 (c2a_judge.py) 을 import 하지 않고 따로 짠 계산이다. 진단 전용 · 인용 금지.
count  실현별 배열 (fit/prof · fit/ms/*.npz · fit/s11_rows.json) 에서 공식 표 열셋의 모든 줄 · 모든 열과 요약 둘 (summary.json · s11.json — 중단 규칙 · 문장의 글까지) 을 따로 내서 통째로 대조한다. 하나라도 다르면 rc 1.
refit  무작위 단위에서 표본 · 잡음 · 보간 · 군더더기 · 최소화를 처음부터 따로 계산해 배열의 χ²_min · Λ_K · Λ_A · 구간 끝 · 덮음 · '곱의 끝에 닿음' 과 대조한다 (같이 쓰는 것 = 푼 마디 파일과 등록된 전류). 판정이 다르거나 수가 1e-6 넘게 다르면 rc 1.
s11    격자 검사 (§12-8) 의 판정에 쓴 108 줄을 정밀 격자 해에서 처음부터 따로 맞춰 치우침 · 두 Λ · 통과를 대조한다.
z      순수 truth 의 잡음 0 Λ (= 상대 가설까지의 거리 제곱) 를 따로 구해 규칙 ②(b)′ 표의 z² 와 대조한다.
사용: python -B recount_c2a3.py <count|refit|s11|z> --out <묶음 폴더> --tables <표 폴더> [--n 40 --seed 1]"""
import argparse
import csv
import hashlib
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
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
CUT, CUT2 = 3.84, 5.99                                                                                # χ² 95 % — 매개 하나 · 둘 (곱의 끝에 닿음은 둘 — §12-6)


def fit_file(out, kind, c, p, d):
    return Path(out) / "fit" / kind / f"{CELLS[c][0]}_Wa{CELLS[c][1]}_p{p:02d}_d{d}.npz"


def label(c, p):
    return f"{CELLS[c][0]}|Wa{CELLS[c][1]}|SOC{PULSES[p][0]}|{PULSES[p][1]}{PULSES[p][2]}"


# ---------------------------------------------------------------------------------------------- count
LINE = ("lam_K", "lam_A", "W_s", "W_s2", "W_j1", "W_w", "W_w2", "s_hat", "w_hat", "lo", "hi", "touch_lo", "touch_hi", "cover", "n_pieces")
KIND = ("분리", "경계", "비분리")
CLS = ("unique_min", "flat_valley", "multimodal", "other")
C1V = ("가른다", "경계", "못 가른다")
PAN = {"N0": "(f_A, f_k) 자유", "N1": "(f_A, f_k) + ΔR0 자유", "N2": "(f_A, f_k) + ΔR0 · ΔV₀ 자유"}      # 문장의 꼴 — 설계서 §2-8 ④ · §1-4 를 보고 따로 적었다
READ = {"0.0001": "0.1 ms", "0.001": "1 ms", "0.01": "10 ms", "0.1": "0.1 s", "1": "1 s"}
NOISE = {"0.0001": "0.1 mV", "0.001": "1 mV"}
ALWAYS = "백색 가우스 잡음 · 전류 정확 · 이상 평탄 상대극 · 단일 이온 SE · PyBaMM 26.8 · AD 는 대리"


def med(x):
    v = sorted(map(float, x))
    return 0.5 * (v[(len(v) - 1) // 2] + v[len(v) // 2])


def quantiles(x):
    v = sorted(q for q in map(float, x) if q == q)
    out = []
    for f in (0, 0.25, 0.5, 0.75, 1):
        h = f * (len(v) - 1)
        out.append(v[int(h)] + (h - int(h)) * (v[min(int(h) + 1, len(v) - 1)] - v[int(h)]) if v else float("nan"))
    return out


def one_line(tn, j, x, crb):
    """(손실 · 칸 · Δt · σ_V · 판) 하나의 20 실현 → 칸 표의 한 줄."""
    assert all(v.shape == (20,) and np.isfinite(v).all() for v in x.values())
    outK, outA = [k > CUT for k in x["lam_K"]], [a > CUT for a in x["lam_A"]]                          # 순수 j0 가설 배제 · 순수 면적 가설 배제
    good = sum({"s0": outA, "s1": outK}.get(tn) or [a and b for a, b in zip(outK, outA)])
    hit = sum(1 for a, b in zip(x["touch_lo"], x["touch_hi"]) if a > 0 or b > 0)
    m, wide = med(x["W_s"]), med(x["hi"] - x["lo"])
    blind = j > 0 and hit >= 2
    return {"verdict": "분리" if good >= 18 and not blind else ("비분리" if m >= 0.9 else "경계"), "label_P": blind, "n_ok": good, "med_W": m, "both": good >= 18 and m >= 0.9, "n_touch": hit,
            "med_s_hat": med(x["s_hat"]), "med_w_hat": med(x["w_hat"]), "med_lam_K": med(x["lam_K"]), "min_lam_K": float(min(x["lam_K"])), "med_lam_A": med(x["lam_A"]), "min_lam_A": float(min(x["lam_A"])),
            "med_width_box": wide, "med_W_5.99": med(x["W_s2"]), "med_W_J1pct": med(x["W_j1"]), "med_Iw": med(x["W_w"]), "med_Iw_5.99": med(x["W_w2"]), "coverage": float(sum(x["cover"])) / 20,
            "max_pieces": int(max(x["n_pieces"])), "crb_ratio": 0.5 * wide / (1.96 * float(crb)) if crb > 0 else float("nan")}


def load(out):
    """푼 적합의 배열을 읽어 공식 표와 요약이 담아야 할 값을 전부 따로 낸다 — 표 이름 → (열쇠 열, {열쇠: {열: 값}}) 와 요약."""
    C1 = {}
    with open(HERE.parent / "c1_20261124" / "run6_tables" / "c1a_verdicts.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["f"] == "0.5":
                C1[(r["cell"], f"{float(r['dt_s']):g}", f"{float(r['sigma_V']):g}", "N0" if r["dR0"] == "none" else "N1")] = (r["verdict"], float(r["z"]))
    L, touch, own, ms, ms_own, two, diag = {}, defaultdict(int), defaultdict(int), {}, 0, {}, {"n_bad_total": 0, "axis_gap": [], "max_pieces": 0, "nonfinite": 0, "profiles": 0}
    cells = [(c, p) for c in range(4) for p in range(12)]
    for c, p in cells:
        for d in range(5):
            with np.load(fit_file(out, "prof", c, p, d)) as z:
                A = {k: z[k] for k in z.files if z[k].ndim >= 3}
            with np.load(fit_file(out, "ms", c, p, d)) as z:
                B = {k: z[k] for k in z.files}
            diag["profiles"] += A["s_hat"].size
            diag["n_bad_total"] += int(A["n_bad"].sum())
            diag["axis_gap"] += [float(A["axis_gap"].min()), float(A["axis_gap"].max())]
            diag["max_pieces"] = max(diag["max_pieces"], int(A["n_pieces"].max()))
            diag["nonfinite"] += sum(int((~np.isfinite(v)).sum()) for k, v in A.items() if v.ndim == 4 and k not in ("dR0", "dV0"))
            # 배열끼리의 앞뒤 — 덮음은 χ² 두 개에서, W_s 는 한 토막일 때 구간의 두 끝에서 다시 낸다
            own["cover"] += int(((A["chi2_true"] - A["chi2_min"] <= CUT) != (A["cover"] > 0)).sum())
            w = np.clip(np.minimum(A["hi"], 1) - np.maximum(A["lo"], 0), 0, None)
            own["W_s"] += int(((A["n_pieces"] == 1) & (np.abs(w - A["W_s"]) > 1e-9)).sum())
            for t, tn in enumerate(TN):
                for s in range(2):
                    for j in range(3):
                        L[(tn, c, p, d, s, j)] = r = one_line(tn, j, {k: A[k][t, s, j] for k in LINE}, A["crb"][t, s, j])
                        if j == 0:
                            touch[(d, s)] += r["n_touch"]
                    # 다중 시작 — 갈래는 (가까운 시작 수 · 퍼짐) 으로, 도달은 프로파일의 최소와 다시 견준다
                    k = {q: B[q][t, s] for q in B if B[q].ndim == 3}
                    ds, dc = np.abs(k["s"] - A["s_hat"][t, s, 1]), A["chi2_min"][t, s, 1] - k["chi2"]
                    got = (ds <= 0.01 + 1e-9) & (np.abs(dc) <= 0.01 + 1e-9)
                    for m in range(20):
                        near, wide = int(k["n_near"][m]), bool(k["spread"][m] > 0.05 * (1 + 1e-9))
                        want = {1} if near >= 2 and wide else ({0} if near == 8 else ({2, 3} if near == 1 else {3}))
                        ms_own += int(k["cls"][m]) not in want or bool(k["reached"][m]) != bool(got[m]) or abs(dc[m] - k["below"][m]) > 1e-6
                    ms[(tn, c, p, d, s)] = {"cls": [int((k["cls"] == q).sum()) for q in range(4)], "reached": int(got.sum()), "near": list(k["n_near"]), "nfev": list(k["nfev_med"]), "most": int(k["nfev_max"].max()),
                                            "below": list(k["below"])}
            for r in B["two_way"]:
                lo, hi, tl, th, sa, sb = map(float, r[3:9])
                t = TN.index(str(r[0]))
                own["two_way"] += str(r[1]) != label(c, p) or float(r[2]) != float(DT[d]) or lo != A["lo"][t, 1, 1, 0] or hi != A["hi"][t, 1, 1, 0]      # 실현 0 · σ_V 1 mV · N1 의 프로파일 구간인가
                two[(str(r[0]), label(c, p), DT[d], "0.001", "N1")] = {"profile_lo": lo, "profile_hi": hi, "two_way_lo": tl, "two_way_hi": th, "a_span": sa, "b_span": sb,
                                                                       "ok": 0.9 * (hi - lo) - 1e-9 <= th - tl <= hi - lo + 1e-3 + 1e-9, "error": str(r[9])}
    T, S = {}, {"grid": "uw", "stops": []}
    obs = [(d, s) for d in range(5) for s in range(2)]
    # 칸 표 넷 · 지도 · CRB 비
    for tn in TN:
        T[f"cells_{tn.replace('.', 'p')}.csv"] = (("truth", "cell", "dt", "sigma", "panel"), {(tn, label(c, p), DT[d], SV[s], PANEL[j]): L[(tn, c, p, d, s, j)] for c, p in cells for d, s in obs for j in range(3)})
    M, Q = {}, {}
    for tn in TN:
        for d, s in obs:
            for j in range(3):
                R = [L[(tn, c, p, d, s, j)] for c, p in cells]
                cv = sum(r["coverage"] for r in R) / 48
                M[(tn, DT[d], SV[s], PANEL[j])] = {**{v: sum(r["verdict"] == v for r in R) for v in KIND}, "곱도 안 보임": sum(r["label_P"] for r in R), "① 과 ② 함께": sum(r["both"] for r in R), "coverage": cv,
                                                   "구간 보정 이상": cv < 0.9, "W_s 중앙값의 중앙값": med(r["med_W"] for r in R), "I_w 폭 중앙값의 중앙값": med(r["med_Iw"] for r in R), "비고": "마디 위" if tn == "s0.375" else ""}
                Q[(tn, DT[d], SV[s], PANEL[j])] = dict(zip(("min", "q25", "median", "q75", "max"), quantiles(r["crb_ratio"] for r in R)))
    T["split_width_map.csv"], T["crb_ratio.csv"] = (("truth", "dt", "sigma", "panel"), M), (("truth", "dt", "sigma", "panel"), Q)
    # ⑤ N0 · ②(b)′ — 중단 규칙
    T["rule5_n0.csv"] = (("dt", "sigma"), {(DT[d], SV[s]): {"n": touch[(d, s)], "of": 3840, "stop": touch[(d, s)] > 192} for d, s in obs})
    S["rule5_n0"] = {"max_n": max(touch.values()), "of": 3840, "pass": max(touch.values()) <= 192}
    if max(touch.values()) > 192:
        S["stops"].append("⑤ (N0)")
    S["_opp"] = {(label(c, p), DT[d], SV[s], PANEL[j]): (L[("s1", c, p, d, s, j)]["n_ok"], L[("s0", c, p, d, s, j)]["n_ok"]) for c, p in cells for d, s in obs for j in range(2)}
    S["_c1z"] = {k: v[1] for k, v in C1.items()}
    # 다중 시작 · 두 갈래
    T["multistart.csv"] = (("truth", "cell", "dt", "sigma"), {(tn, label(c, p), DT[d], SV[s]): {"C2a 판정 (N1)": L[(tn, c, p, d, s, 1)]["verdict"], **dict(zip(CLS, ms[(tn, c, p, d, s)]["cls"])), "reached": ms[(tn, c, p, d, s)]["reached"]}
                                                                for tn in TN for c, p in cells for d, s in obs})
    mm = {}
    for tn in TN:
        for d, s in obs:
            R = [ms[(tn, c, p, d, s)] for c, p in cells]
            mm[(tn, DT[d], SV[s])] = {**{n: sum(r["cls"][i] for r in R) for i, n in enumerate(CLS)}, "reached_frac": sum(r["reached"] for r in R) / 960, "n_near_median": med(v for r in R for v in r["near"]),
                                      "nfev_median": med(v for r in R for v in r["nfev"]), "nfev_max": max(r["most"] for r in R), "프로파일보다 1e-6 넘게 낮음": sum(v > 1e-6 for r in R for v in r["below"])}
    T["multistart_map.csv"], T["two_way.csv"] = (("truth", "dt", "sigma"), mm), (("truth", "cell", "dt", "sigma", "panel"), two)
    S["multistart"] = {"by_verdict": {v: {n: sum(r["cls"][i] for k, r in ms.items() if L[(*k, 1)]["verdict"] == v) for i, n in enumerate(CLS)} for v in KIND}, "reached_frac": sum(r["reached"] for r in ms.values()) / (20 * len(ms)),
                       "n": 20 * len(ms), "below_profile_1e-6": sum(v > 1e-6 for r in ms.values() for v in r["below"]), "max_below": float(max(v for r in ms.values() for v in r["below"]))}
    w = [(r["profile_hi"] - r["profile_lo"], r["two_way_hi"] - r["two_way_lo"], r) for r in two.values()]
    S["two_way"] = {"n": len(w), "n_ok": sum(r["ok"] for *_, r in w), "n_error": sum(bool(r["error"]) for *_, r in w), "n_narrow": sum(not r["ok"] and b < 0.9 * a for a, b, r in w), "n_wide": sum(not r["ok"] and b > a + 1e-3 for a, b, r in w)}
    S["diagnostics"] = {**diag, "axis_gap": [min(diag["axis_gap"]), max(diag["axis_gap"])], "cells_both": sum(r["both"] for r in L.values())}
    # C1a 와의 교차표 · 미리 적은 예측 P1 – P5
    V = lambda tn, k: T[f"cells_{tn}.csv"][1][(tn, *k)]["verdict"]                                    # noqa: E731
    name = [label(c, p) for c, p in cells]
    X, P1, P2 = {}, {}, {}
    for tn in ("s0", "s1"):
        for d, s in obs:
            for pn in ("N0", "N1"):
                pair = [(*C1[(q, DT[d], SV[s], pn)], V(tn, (q, DT[d], SV[s], pn))) for q in name]
                X[(tn, DT[d], SV[s], pn)] = {f"C1a {a} × C2a {b}": sum(x[0] == a and x[2] == b for x in pair) for a in C1V for b in KIND}
                k = f"{tn}|dt{DT[d]}|sv{SV[s]}|{pn}"
                P1[k] = [sum(x[0] == "가른다" for x in pair), sum(x[0] == "가른다" and x[2] != "분리" for x in pair)]
                P2[k] = [sum(x[1] >= 5 for x in pair), sum(x[1] >= 5 and x[2] == "분리" for x in pair)]
    T["c1a_cross.csv"] = (("truth", "dt", "sigma", "panel"), X)
    pure = [[float(DT[d]), float(SV[s]), PANEL[j]] for d, s in obs for j in range(3) if min(M[(tn, DT[d], SV[s], PANEL[j])]["분리"] for tn in ("s0", "s1")) >= 44]
    late = {f"dt{DT[d]}|sv{SV[s]}|{PANEL[j]}": {v: sum(M[(tn, DT[d], SV[s], PANEL[j])][v] for tn in TN) for v in KIND} for d in (3, 4) for s in range(2) for j in range(3)}
    S["predictions"] = {"P1": {"C1a 가른다 칸": sum(v[0] for v in P1.values()), "그 가운데 C2a 분리가 아닌 칸": sum(v[1] for v in P1.values()), "by": P1},
                        "P2": {"C1a z ≥ 5 칸": sum(v[0] for v in P2.values()), "그 가운데 C2a 분리": sum(v[1] for v in P2.values()), "by": P2, "순수 문장이 선 (Δt · σ_V · 판)": pure},
                        "P3": {f"dt0.01|sv{SV[s]}|{pn}": {tn: M[(tn, "0.01", SV[s], pn)]["분리"] for tn in ("s0", "s1", "s0.5")} for s in range(2) for pn in PANEL},
                        "P4": {"Δt ≥ 0.1 s 의 (truth · 칸 · σ_V · 판)": 48 * 4 * 12, "비분리": sum(v["비분리"] for v in late.values()), "분리": sum(v["분리"] for v in late.values()), "by": late},
                        "P5": {f"{tn}|dt{dt}|sv{SV[s]}": {pn: M[(tn, dt, SV[s], pn)]["분리"] for pn in PANEL} for tn in ("s0", "s0.5", "s1") for dt in DT[:2] for s in range(2)}}
    return {"tables": T, "summary": S, "map": M, "s11": json.loads((Path(out) / "fit" / "s11_rows.json").read_text(encoding="utf-8")), "own": {"덮음률의 근거": own["cover"], "W_s 와 구간의 끝": own["W_s"], "두 갈래 표의 프로파일 구간": own["two_way"], "다중 시작의 갈래 · 도달": ms_own}, "n_lines": len(L)}


def same(text, v, tol=6e-6):
    """표의 글자 ↔ 따로 낸 값. 실수는 유효 숫자 여섯 자리로 적혀 있다 (반올림의 상대 크기 ≤ 5e-6)."""
    if isinstance(v, (bool, np.bool_)):
        return text == str(bool(v))
    if isinstance(v, (int, np.integer)):
        return text == str(int(v))
    if isinstance(v, (float, np.floating)):
        try:
            x = float(text)
        except ValueError:
            return False
        return (x != x and v != v) or abs(x - v) <= tol * abs(v)
    return text == v


def table(path, keys, want, loose=()):
    """공식 표 한 장 ↔ {열쇠: {열: 값}}. 줄이 빠지거나 겹치거나 남는 것 · 열이 다른 것도 어긋남으로 센다. loose = 이미 반올림한 수 둘로 다시 낸 열 (허용 폭 두 배)."""
    with open(path, encoding="utf-8") as fh:
        rd = csv.reader(fh)
        head, R = next(rd), list(rd)
    if head != [*keys, *next(iter(want.values()))]:
        return len(R), [("열", head)]
    got, bad, nk = {}, [], len(keys)
    for r in R:
        k = tuple(r[:nk])
        if k in got or len(r) != len(head):
            bad.append(("겹침", k))
        got[k] = r
    bad += [("빠짐", k) for k in want if k not in got] + [("남음", k) for k in got if k not in want]
    for k, w in want.items():
        if k in got and len(got[k]) == len(head):
            bad += [(k, c, a, b) for c, a, b in zip(head[nk:], got[k][nk:], w.values()) if not same(a, b, 1.2e-5 if c in loose else 6e-6)]
    return len(R), bad


def tree(x, y, path=""):
    """요약 두 개의 다른 자리 — 열쇠 · 길이 · 값 (실수는 표를 거친 것이 있어 상대 1.2e-5)."""
    if isinstance(x, dict) and isinstance(y, dict):
        return [f"{path}/{k} 열쇠" for k in x.keys() ^ y.keys()] + [q for k in x.keys() & y.keys() for q in tree(x[k], y[k], f"{path}/{k}")]
    if isinstance(x, (list, tuple)) and isinstance(y, (list, tuple)):
        return [f"{path} 길이"] if len(x) != len(y) else [q for i, (a, b) in enumerate(zip(x, y)) for q in tree(a, b, f"{path}/{i}")]
    if isinstance(y, (bool, str, type(None))) or isinstance(x, (bool, str, type(None))) or (isinstance(x, int) and isinstance(y, int)):
        return [] if type(x) is type(y) and x == y else [f"{path}: {x} ↔ {y}"]
    return [] if abs(x - y) <= 1.2e-5 * abs(y) else [f"{path}: {x} ↔ {y}"]


def s11_tables(T, rows):
    """S11 — 풀이가 남긴 줄 (치우침 · 두 Λ) 에서 뒤집힘 · 통과 · 요약을 다시 낸다 (그 숫자 자체는 s11 갈래가 처음부터 다시 푼다)."""
    want, keys = {}, ("variant", "truth", "pulse", "panel", "dt", "sigma")
    for r in rows:
        v = {k: float(r[k]) for k in ("s_hat", "bias", "chi2_min", "lam_K_std", "lam_A_std", "lam_K", "lam_A")}
        K, L = (v["lam_K_std"] > CUT) != (v["lam_K"] > CUT), (v["lam_A_std"] > CUT) != (v["lam_A"] > CUT)
        used = {"s0": L, "s1": K}.get(r["truth"], K or L)
        k = (r["variant"], r["truth"], label(0, r["pulse"]).split("|", 2)[2], r["panel"], f"{r['dt']:g}", f"{r['sigma']:g}")
        want[k] = {**v, "flip_K": K, "flip_A": L, "flip": K or L, "grid_share": v["chi2_min"] > 1, "pass": abs(v["bias"]) <= 0.02 and not used, "flip_used": used}
    full = {(v, t, label(0, p).split("|", 2)[2], pn, d, s) for v in "ab" for t in ("s0", "s0.5", "s1") for p in range(12) for pn in PANEL for d in DT for s in SV}
    n, bad = table(T / "s11.csv", keys, want)
    bad += [("줄", k) for k in full ^ set(want)] + [("줄 수", n)] * (n != len(full))
    bad += [(k, "치우침", w["bias"]) for k, w in want.items() if abs(w["s_hat"] - {"s0": 0.0, "s0.5": 0.5, "s1": 1.0}.get(k[1], np.nan) - w["bias"]) > 1e-12]
    F_ = {v: {k: w for k, w in want.items() if k[0] == v and k[4:] == ("0.0001", "0.0001")} for v in "ab"}
    J_ = F_["a"]
    q = {"pass": all(w["pass"] for w in J_.values()), "n_judged": len(J_), "n_fail": sum(not w["pass"] for w in J_.values()), "max_abs_bias": max(abs(w["bias"]) for w in J_.values()), "bias_limit": 0.02,
         "n_flip_opposite": sum(w["flip_used"] for w in J_.values()), "n_flip_own": sum(w["flip"] and not w["flip_used"] for w in J_.values()), "max_chi2_min_a": max(w["chi2_min"] for w in J_.values()),
         "max_chi2_min_b": max(w["chi2_min"] for w in F_["b"].values()), "max_abs_bias_b": max(abs(w["bias"]) for w in F_["b"].values()), "fails": [],
         "n_flip_other_obs_a": sum(w["flip"] for k, w in want.items() if k[0] == "a") - sum(w["flip"] for w in J_.values()), "n_flip_b": sum(w["flip"] for k, w in want.items() if k[0] == "b")}
    return n, bad, q, want


def compare(X, T, only=None):
    """따로 낸 값 (load) ↔ 표 폴더. only = 그 파일이 끼치는 곳만 (변이 시험이 빨리 돌게)."""
    T, S, rep = Path(T), dict(X["summary"]), {"표": {}, "배열끼리의 앞뒤": X["own"]}
    opp, c1z = S.pop("_opp"), S.pop("_c1z")
    for name, (keys, want) in X["tables"].items():
        if only in (None, name):
            rep["표"][name] = table(T / name, keys, want)
    if only not in (None, "rule2b.csv", "summary.json", "s11.csv", "s11.json"):
        return rep, not any(b for _, b in rep["표"].values())
    # ②(b)′ — 거리 z 는 표의 값을 쓰고 (그 값의 검산은 z 갈래), 대상 · 통과 · 요약은 다시 낸다
    with open(T / "rule2b.csv", encoding="utf-8") as fh:
        zs = {(r.get("cell"), r.get("dt"), r.get("sigma"), r.get("panel")): r.get("z") or "nan" for r in csv.DictReader(fh)}
    want = {}
    for k, (n1, n0) in opp.items():
        z = float(zs.get(k, "nan"))
        want[k] = {"z": z, "applies": z >= 5, "n_s1": n1, "n_s0": n0, "pass": z < 5 or min(n1, n0) >= 15, "z_C1a_기록": c1z[k], "z_비": z / c1z[k]}
    n, bad = table(T / "rule2b.csv", ("cell", "dt", "sigma", "panel"), want, loose=("z_비",))
    rep["표"]["rule2b.csv"] = (n, bad + [("z 가 수가 아님", k) for k, w in want.items() if w["z"] != w["z"]])
    ap, fail = [w for w in want.values() if w["applies"]], [k for k, w in want.items() if not w["pass"]]
    S["rule2b"] = {"n": 960, "n_applies": len(ap), "n_fail": len(fail), "min_count": min(min(w["n_s1"], w["n_s0"]) for w in ap), "pass": not fail,
                   "z_ratio_to_C1a_record": [min(w["z_비"] for w in want.values()), max(w["z_비"] for w in want.values())], "fails": [{"cell": k[0]} for k in fail[:50]]}
    S["stops"] = S["stops"] + ["②(b)′"] * bool(fail)
    # S11 과 문장의 '격자 몫' 조건
    n, bad, q, rows = s11_tables(T, X["s11"])
    rep["표"]["s11.csv"] = (n, bad)
    rep["s11.json"] = tree(q, json.loads((T / "s11.json").read_text(encoding="utf-8")))
    share = defaultdict(set)
    for (v, _, pulse, pn, d, s), w in rows.items():
        if (d, s) == ("0.0001", "0.0001") and w["grid_share"]:
            for o in [(a, b) for a in DT for b in SV]:
                share[(v, pn, *o)].add(pulse)
        if w["flip"]:
            share[(v, pn, d, s)].add(pulse)
    order, sents = [label(0, p).split("|", 2)[2] for p in range(12)], []
    for d in DT:
        for s in SV:
            for pn in PANEL:
                for kind, tr in (("pure", ("s0", "s1")), ("mixed", ("s0.5",))):
                    m = [X["map"][(t, d, s, pn)] for t in tr]
                    if min(r["분리"] for r in m) < 44:
                        continue
                    cs = [f"{name} ({', '.join(q for q in order if q in share[(v, pn, d, s)])})" for v, name in (("a", "격자 몫"), ("b", "두께 격자 몫")) if share[(v, pn, d, s)]]
                    cs += ["구간 보정 이상"] * any(r["coverage"] < 0.9 for r in m)
                    body = "에서 R_ct ×2 손실이 순수 면적인지 순수 `j₀` 인지 가른다." if kind == "pure" else " — 같은 조건에서 면적 · `j₀` 반반 손실을 순수 양끝과 가른다."
                    sents.append({"kind": kind, "dt": float(d), "sigma": float(s), "panel": pn, "n": [r["분리"] for r in m], "conditions": cs,
                                  "text": f"R5 가정 아래 · 1D 균질 truth · 모형을 아는 적합 ({PAN[pn]}) · (Δt {READ[d]} · σ_V {NOISE[s]}) 관측{body} [{' · '.join([ALWAYS, *cs])}]"})
    S["sentences"], S["sentences_withheld_by_stop"] = ([], len(sents)) if S["stops"] else (sents, 0)
    rep["문장"], rep["중단"] = len(sents), S["stops"]
    rep["summary.json"] = tree(S, json.loads((T / "summary.json").read_text(encoding="utf-8")))
    return rep, not (any(b for _, b in rep["표"].values()) or rep["s11.json"] or rep["summary.json"] or any(X["own"].values()))


def count(a):
    X = load(a.out)
    rep, ok = compare(X, a.tables)
    S, R = X["summary"], {k: v for k, v in rep.items() if k != "표"}
    R["표"] = {k: {"줄": n, "어긋남": len(b), "처음 몇": [str(q)[:200] for q in b[:3]]} for k, (n, b) in rep["표"].items()}
    R["대조한 칸"] = sum(len(w) * len(next(iter(w.values()))) for _, w in X["tables"].values()) + 960 * 7 + 2160 * 13
    R.update({"verdicts": X["n_lines"], "map_rows": rep["표"]["split_width_map.csv"][0], "rule5_max": S["rule5_n0"]["max_n"], "rule5_limit": 192, "multistart_n": S["multistart"]["n"], "ok": ok})
    txt = json.dumps(R, ensure_ascii=False, indent=1, default=lambda x: x.item())                      # numpy 수를 파이썬 수로
    print(txt)
    (Path(a.tables) / "recount_count.json").write_text(txt + "\n", encoding="utf-8")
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


def edge(f, w):
    """w 를 고정하고 u 를 최소화 (상자 u ∈ [−2, 0.5])."""
    g = np.linspace(-2, 0.5, 51)
    v = [f(u, w) for u in g]
    best = min(v)
    for i in range(51):
        if (i == 0 or v[i] <= v[i - 1]) and (i == 50 or v[i] <= v[i + 1]) and v[i] < best + 0.05 * abs(best) + 50:
            best = min(best, minimize_scalar(lambda u: f(u, w), bounds=(g[max(i - 1, 0)], g[min(i + 1, 50)]), method="bounded", options={"xatol": 1e-10}).fun)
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
            o = {k: float(z[k][t, s, j, m]) for k in ("chi2_min", "s_hat", "lam_K", "lam_A", "lo", "hi", "wall", "W_s", "n_pieces", "cover", "touch_lo", "touch_hi")}
        ends = [abs(prof(f, o[k]) - cm - CUT) for k, bit in (("lo", 1), ("hi", 2)) if not int(o["wall"]) & bit]
        cov, low, high = prof(f, TRUTH[tn][0] / TRUTH[tn][1]) - cm <= CUT, edge(f, -1.5) - cm <= CUT2, edge(f, -0.5) - cm <= CUT2
        g = np.linspace(0, 1, 51)
        W = float(np.mean([prof(f, x) - cm <= CUT for x in g[:-1] + 0.01]))                           # 칸 가운데 50 점으로 어림한 W_s
        rows.append({"cell": label(c, p), "truth": tn, "dt": dt, "sigma": sg, "panel": PANEL[j], "m": m, "n": idx.size, "chi2_min": cm, "d_chi2_min": o["chi2_min"] - cm, "s_hat": sh, "d_s_hat": o["s_hat"] - sh,
                     "lam_K": K, "d_lam_K": o["lam_K"] - K, "lam_A": L, "d_lam_A": o["lam_A"] - L, "d_ends": max(ends, default=0.0), "W_s": o["W_s"], "W_s_50": W, "n_pieces": o["n_pieces"],
                     "touch": low or high, "same_K": (K > CUT) == (o["lam_K"] > CUT), "same_A": (L > CUT) == (o["lam_A"] > CUT), "same_cover": cov == bool(o["cover"]),
                     "same_touch": (low, high) == (bool(o["touch_lo"]), bool(o["touch_hi"]))})
        print(n, rows[-1]["cell"], tn, DT[d], SV[s], PANEL[j], f"dχ² {rows[-1]['d_chi2_min']:.2e} dΛ {rows[-1]['d_lam_K']:.2e} {rows[-1]['d_lam_A']:.2e} 끝 {rows[-1]['d_ends']:.1e} W {o['W_s']:.3f}/{W:.2f}", flush=True)
    T = Path(a.tables)
    with open(T / f"recount_refit_{a.seed}.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)
    rel = lambda k, q: abs(k) / max(1.0, abs(q))                                                      # noqa: E731
    res = {"n": len(rows), "verdict_bits_differ": sum(not (r["same_K"] and r["same_A"]) for r in rows), "cover_differ": sum(not r["same_cover"] for r in rows),
           "touch_differ": sum(not r["same_touch"] for r in rows), "n_touch": int(sum(r["touch"] for r in rows)), "max_abs_d_chi2_min": max(abs(r["d_chi2_min"]) for r in rows),
           "code_higher_than_mine_max": max(r["d_chi2_min"] for r in rows), "max_rel_d_lam": max(max(rel(r["d_lam_K"], r["lam_K"]), rel(r["d_lam_A"], r["lam_A"])) for r in rows),
           "max_d_ends": max(r["d_ends"] for r in rows), "max_abs_dW_vs_50pt": max(abs(r["W_s"] - r["W_s_50"]) for r in rows)}
    print(json.dumps(res, ensure_ascii=False))
    (T / f"recount_refit_{a.seed}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return int(res["verdict_bits_differ"] + res["cover_differ"] + res["touch_differ"] > 0 or max(res["max_abs_d_chi2_min"], res["max_rel_d_lam"], res["max_d_ends"]) > 1e-6)


def s11_one(job):
    """정밀 격자에서 푼 자료 (잡음 0) 하나를 표준 격자의 보간으로 처음부터 맞춘다."""
    out, r, cur = job
    c, p, dt, sg = CELLS.index(("G05", "0.1")), r["pulse"], r["dt"], r["sigma"]
    idx, np_ = sample(dt)
    f = chi2(Surf(nodes(out, c)[:, :, p], idx), np.load(Path(out) / "fine" / f"{r['variant']}_{r['truth']}.npz")["V"][p][idx], regress(r["panel"], np_, idx.size, cur[PULSES[p][1] + PULSES[p][2]]), sg)
    cm, sh = global_min(f)
    K, L = prof(f, 0.0) - cm, prof(f, 1.0) - cm
    bias = sh - {"s0": 0.0, "s0.5": 0.5, "s1": 1.0}[r["truth"]]
    std = (r["lam_K_std"] > CUT, r["lam_A_std"] > CUT)                                                # 표준 격자 자료의 두 배제 (②(a) 가 따로 본 잡음 0 의 답)
    ok = abs(bias) <= 0.02 and all((x > CUT) == y for x, y, use in ((K, std[0], r["truth"] != "s0"), (L, std[1], r["truth"] != "s1")) if use)
    return {"variant": r["variant"], "truth": r["truth"], "pulse": label(0, p).split("|", 2)[2], "panel": r["panel"], "s_hat": sh, "d_bias": r["bias"] - bias, "chi2_min": cm, "rel_chi2": abs(r["chi2_min"] - cm) / max(1.0, cm),
            "lam_K": K, "lam_A": L, "rel_lam": max(abs(r["lam_K"] - K) / max(1.0, K), abs(r["lam_A"] - L) / max(1.0, L)), "pass": ok, "same_bits": (K > CUT, L > CUT) == (r["lam_K"] > CUT, r["lam_A"] > CUT), "same_pass": ok == r["pass"]}


def s11check(a):
    cur = json.loads((HERE.parent / "c1_20261124" / "spikes6" / "s6_registered.json").read_text())["pulse_I_A"]
    R = [r for r in json.loads((Path(a.out) / "fit" / "s11_rows.json").read_text(encoding="utf-8")) if r["variant"] == "a" and r["dt"] == 1e-4 and r["sigma"] == 1e-4]
    with ProcessPoolExecutor(3) as ex:
        rows = list(ex.map(s11_one, [(a.out, r, cur) for r in R], chunksize=6))
    with open(Path(a.tables) / "recount_s11.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)
    res = {"n": len(rows), "n_pass": sum(r["pass"] for r in rows), "bits_differ": sum(not r["same_bits"] for r in rows), "pass_differ": sum(not r["same_pass"] for r in rows), "max_abs_bias": max(abs(r["s_hat"] - {"s0": 0.0, "s0.5": 0.5, "s1": 1.0}[r["truth"]]) for r in rows),
           "max_abs_d_bias": max(abs(r["d_bias"]) for r in rows), "max_rel_d_chi2": max(r["rel_chi2"] for r in rows), "max_rel_d_lam": max(r["rel_lam"] for r in rows)}
    print(json.dumps(res))
    (Path(a.tables) / "recount_s11.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    return 0 if res["n"] == 108 and not res["bits_differ"] + res["pass_differ"] and max(res["max_rel_d_chi2"], res["max_rel_d_lam"]) < 1e-5 else 1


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
    ap.add_argument("cmd", choices=("count", "refit", "s11", "z"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--tables", required=True)
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--only-d", type=int, default=None)
    A = ap.parse_args()
    sys.exit({"count": count, "refit": refit, "s11": s11check, "z": zcheck}[A.cmd](A))
