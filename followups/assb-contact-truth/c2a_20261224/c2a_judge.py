"""C2a 판정 — §2-8 의 규칙 · §12-5 의 정정 (⑤′ · S11 (a)′ · S10′ · ②(b)′) · §12-6 의 읽기를 글자대로. 표 · 요약 json 도 여기서 쓴다.
설계서 DESIGN_C2_v1.md. 진단 전용 · 인용 금지. 문턱은 이 파일의 상수뿐이다 (실행 전 고정 · 결과를 본 뒤 바꾸지 않는다).

사용: python -B c2a_judge.py <s10|s11|rule2a|final|mis> --nodes <폴더> --fit <폴더> --tables <폴더> [--grid std|u|w|uw]
종료 코드: 0 통과 · 3 = 중단 규칙 발동 (기록 뒤) · 10 = S10 실패 (대체 S10′ 가 남아 있다 — 방향을 s10_<격자>.json 에 적는다)."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import c2a_fit as F  # noqa: E402
import c2a_nodes as N  # noqa: E402
import c2_knobs as K  # noqa: E402

NEED = 18                                                    # ① 20 실현 중
W_NON = 0.9                                                  # ② W_s 중앙값
CELLS_NEED = 44                                              # ④ 48 의 90 %
COV_MIN = 0.90                                               # ⑦
TOUCH_FRAC, TOUCH_N = 0.05, 2                                # ⑤ · ⑤′
Z_MIN, OPP_NEED = 5.0, 15                                    # ②(b)′
S10_MAX = 0.1
S11_BIAS, S11_CHI = 0.02, 1.0
A_S, A_W, A_CHI = 1e-3, 1e-4, 1e-6                           # ②(a)
FINEST = (1e-4, 1e-4)                                        # Δt 0.1 ms · σ_V 0.1 mV
VERDICTS = ("분리", "경계", "비분리")
C1_VERDICTS = ("가른다", "경계", "못 가른다")
PANEL_TEXT = {"N0": "(f_A, f_k) 자유", "N1": "(f_A, f_k) + ΔR0 자유", "N2": "(f_A, f_k) + ΔR0 · ΔV₀ 자유"}
ALWAYS = "백색 가우스 잡음 · 전류 정확 · 이상 평탄 상대극 · 단일 이온 SE · PyBaMM 26.8 · AD 는 대리"


# -------------------------------------------------------------------------------------------- §2-8 ① – ③ · §12-5 ⑤′
def verdict(truth: str, lam_K, lam_A, w_s, touch, panel: str) -> dict:
    """한 (truth · 칸 · Δt · σ_V · 판) 의 20 실현 → 분리 · 경계 · 비분리 + '곱도 안 보임' 표지.
    ① 과 ② 가 함께 서면 ① 로 적고 both 로 따로 센다 (규칙 고정 2 에 적은 읽기)."""
    xk, xa = np.asarray(lam_K) > F.CHI1, np.asarray(lam_A) > F.CHI1
    ok = {"s0": xa, "s1": xk, "s0.5": xk & xa, "s0.375": xk & xa}[truth]
    sep, med = int(ok.sum()) >= NEED, float(np.median(w_s))
    non = med >= W_NON
    label = panel != "N0" and int(np.sum(touch)) >= TOUCH_N
    if sep and not label:
        v = "분리"
    elif non:
        v = "비분리"
    else:
        v = "경계"
    return {"verdict": v, "label_P": bool(label), "n_ok": int(ok.sum()), "med_W": med, "both": bool(sep and non)}


def rule5_n0(touch) -> dict:
    """⑤ (N0): (Δt · σ_V) 하나의 truth 넷 × 48 칸 × 20 실현을 모아 w 끝에 닿은 비율이 5 % 를 넘으면 멈춘다."""
    t = np.asarray(touch, bool)
    return {"n": int(t.sum()), "of": int(t.size), "stop": bool(t.sum() > TOUCH_FRAC * t.size)}


def enough(n: int) -> bool:
    return n >= CELLS_NEED


def general(n_sep: dict) -> dict:
    """④ 순수 문장 = s0 과 s1 이 저마다 44 이상 · 섞인 문장 = s0.5 가 44 이상 (마디 밖 truth 는 쓰지 않는다)."""
    return {"pure": enough(n_sep["s0"]) and enough(n_sep["s1"]), "mixed": enough(n_sep["s0.5"])}


def coverage_low(c: float) -> bool:
    return not c >= COV_MIN


def calibration_flag(kind: str, cov: dict) -> bool:
    return any(coverage_low(cov[t]) for t in {"pure": ("s0", "s1"), "mixed": ("s0.5",)}[kind])


def _dt_text(dt):
    return f"{dt * 1e3:g} ms" if dt < 0.05 else f"{dt:g} s"


def sentence(kind: str, dt: float, sigma: float, panel: str, *, conditions) -> str:
    """§2-8 ④ 의 문장 꼴 그대로 + §1-4 의 조건."""
    head = f"R5 가정 아래 · 1D 균질 truth · 모형을 아는 적합 ({PANEL_TEXT[panel]}) · (Δt {_dt_text(dt)} · σ_V {sigma * 1e3:g} mV) 관측"
    body = {"pure": "에서 R_ct ×2 손실이 순수 면적인지 순수 `j₀` 인지 가른다.",
            "mixed": " — 같은 조건에서 면적 · `j₀` 반반 손실을 순수 양끝과 가른다."}[kind]
    return head + body + " [" + " · ".join([ALWAYS, *conditions]) + "]"


# -------------------------------------------------------------------------------------------- 중단 규칙의 비교 함수
def rule2a(dt, sigma, *, s_hat, s_true, w_hat, chi2_min, chi2_true, w_true: float = -1.0) -> bool:
    """②(a) + §12-6 의 5: 자리 (ŝ · ŵ) 는 Δt 0.1 ms · σ_V 0.1 mV 에서만 · χ² 조건은 모든 Δt."""
    ok = chi2_min <= A_CHI and chi2_true - chi2_min <= A_CHI
    if (dt, sigma) == FINEST:
        ok = ok and abs(s_hat - s_true) <= A_S * (1 + 1e-9) and abs(w_hat - w_true) <= A_W * (1 + 1e-9)
    return bool(ok)


def rule2b(z, *, lam_K_s1, lam_A_s0) -> dict:
    """②(b)′: z ≥ 5 인 칸에서 순수 truth 둘의 상대 가설 배제가 저마다 20 중 15 이상."""
    n1, n0 = int(np.sum(np.asarray(lam_K_s1) > F.CHI1)), int(np.sum(np.asarray(lam_A_s0) > F.CHI1))
    ap = bool(z >= Z_MIN)
    return {"applies": ap, "n_s1": n1, "n_s0": n0, "pass": (not ap) or (n1 >= OPP_NEED and n0 >= OPP_NEED)}


def s10_pass(rows) -> bool:
    return bool(rows) and all(r["err"] <= S10_MAX for r in rows)


def s10_substitute(rows):
    """S10′: 실패한 확인점의 방향 (u 쪽 = w −1 위의 점 · w 쪽 = u −0.5 위의 점)."""
    bad = [r for r in rows if not r["err"] <= S10_MAX]
    d = ("u" if any(r["w"] == -1.0 for r in bad) else "") + ("w" if any(r["w"] != -1.0 for r in bad) else "")
    return d or None


def s11_compare(s_true: float, std: dict, fine: dict) -> dict:
    """S11 (a)′: 치우침 ≤ 0.02 그리고 두 배제 판정 (Λ_K · Λ_A) 이 모두 표준 자료와 같음. χ²_min > 1 은 '격자 몫' 표지일 뿐이다."""
    fk = bool(std["lam_K"] > F.CHI1) != bool(fine["lam_K"] > F.CHI1)
    fa = bool(std["lam_A"] > F.CHI1) != bool(fine["lam_A"] > F.CHI1)
    bias = fine["s_hat"] - s_true
    return {"s_hat": fine["s_hat"], "bias": bias, "chi2_min": fine["chi2_min"], "lam_K_std": std["lam_K"], "lam_A_std": std["lam_A"],
            "lam_K": fine["lam_K"], "lam_A": fine["lam_A"], "flip_K": fk, "flip_A": fa, "flip": fk or fa,
            "grid_share": bool(fine["chi2_min"] > S11_CHI), "pass": bool(abs(bias) <= S11_BIAS * (1 + 1e-9)) and not (fk or fa)}


def grid_conditions(rows):
    """§12-6 의 6: χ²_min > 1 (Δt 0.1 ms · σ_V 0.1 mV) 인 펄스 종류는 그 판의 모든 (Δt · σ_V) 에, 뒤집힌 짝은 그 (Δt · σ_V) 에만. a → 격자 몫 · b → 두께 격자 몫."""
    def at(panel, dt, sigma):
        out = {}
        for var, name in (("a", "격자 몫"), ("b", "두께 격자 몫")):
            m = [r for r in rows if r["variant"] == var and r["panel"] == panel]
            out[name] = sorted({r["pulse"] for r in m if ((r["dt"], r["sigma"]) == FINEST and r["grid_share"])
                                or ((r["dt"], r["sigma"]) == (dt, sigma) and r["flip"])})
        return out
    return at


def cross_table(c1: dict, c2: dict) -> dict:
    if set(c1) != set(c2):
        raise ValueError("두 판정의 칸이 다르다")
    t = {(a, b): 0 for a in C1_VERDICTS for b in VERDICTS}
    for k in c1:
        t[(c1[k], c2[k])] += 1
    return t


def width_ok(w_profile: float, w_two_way: float) -> bool:
    """두 갈래 폭 대조 (C2b 와 같은 기준): 프로파일 폭의 0.9 이상 · 넘어도 0.001 이내."""
    return bool(0.9 * w_profile - 1e-9 <= w_two_way <= w_profile + 1e-3 + 1e-9)


# -------------------------------------------------------------------------------------------- 파일
def wcsv(path, rows):
    keys = list(rows[0])
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(keys)
        for r in rows:
            w.writerow([f"{v:.6g}" if isinstance(v, (float, np.floating)) else v for v in (r[k] for k in keys)])


def jdump(path, obj):
    def conv(o):
        if isinstance(o, (np.floating, np.integer, np.bool_)):
            return o.item()
        if isinstance(o, np.ndarray):
            return o.tolist()
        raise TypeError(type(o))
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=1, default=conv) + "\n", encoding="utf-8")


def pulse_text(p: int) -> str:
    s, amp, sgn = K.PULSES[p]
    return f"SOC{s}|{amp}{sgn}"


def run_s10(a) -> int:
    """S10 (첫 실패면 rc 10 · 대체 뒤 실패면 rc 3) — 마디 밖 truth 의 잡음 0 치우침도 적는다 (문턱 없음)."""
    rows, off = [], []
    for sh, wa in K.GROUPS:
        g = F.load_group(a.nodes, sh, wa, a.grid)
        rows += F.s10_rows(a.nodes, g, a.grid)
        for p in range(12):
            off += [dict(shape=sh, Wa=wa, **r) for r in F.noise_free(g, p, 0, {"s0.375": g["truth"]["s0.375"]}) if r["sigma"] == 1e-4]
    ok = s10_pass(rows)
    sub = None if ok else s10_substitute(rows)
    T = Path(a.tables)
    tag = "" if a.grid == "std" else f"_{a.grid}"
    wcsv(T / f"s10{tag}.csv", [dict(r, pulse=pulse_text(r["pulse"]), ok=r["err"] <= S10_MAX) for r in rows])
    wcsv(T / f"s10{tag}_offnode_bias.csv", [dict(shape=r["shape"], Wa=r["Wa"], pulse=pulse_text(r["pulse"]), panel=r["panel"], s_hat=r["s_hat"], bias=r["s_hat"] - 0.375,
                                                 chi2_min=r["chi2_min"], half_width=(r["hi"] - r["lo"]) / 2) for r in off])
    side = {n: max(r["err"] for r in rows if (r["w"] == -1.0) == (n == "u")) for n in ("u", "w") if any((r["w"] == -1.0) == (n == "u") for r in rows)}
    jdump(T / f"s10{tag}.json", {"grid": a.grid, "pass": ok, "max_err": max(r["err"] for r in rows), "max_err_by_side": side, "limit": S10_MAX, "n": len(rows),
                                 "n_over": sum(not r["err"] <= S10_MAX for r in rows), "substitute": sub,
                                 "offnode_max_abs_bias": max(abs(r["s_hat"] - 0.375) for r in off)})
    print(f"S10 [{a.grid}]: {'통과' if ok else '실패'} · 최대 {max(r['err'] for r in rows):.3g} (문턱 {S10_MAX}) · 넘은 줄 {sum(not r['err'] <= S10_MAX for r in rows)} / {len(rows)}"
          + ("" if ok else f" · 대체 방향 {sub}"), flush=True)
    return 0 if ok else (10 if a.grid == "std" else 3)


def run_s11(a) -> int:
    sh, wa = N.FINE_GROUP
    g = F.load_group(a.nodes, sh, wa, a.grid)
    V = {f"std/{t}": g["truth"][t] for t in N.FINE_TRUTHS}
    for v in N.FINE:
        for t in N.FINE_TRUTHS:
            V[f"{v}/{t}"] = np.load(Path(a.nodes) / "fine" / f"{v}_{t}.npz")["V"]
    rows = []
    for p in range(12):
        for d in range(len(K.DTS)):
            R = {(r["name"], r["panel"], r["sigma"]): r for r in F.noise_free(g, p, d, V)}
            for v in N.FINE:
                for t in N.FINE_TRUTHS:
                    for pn in K.PANELS:
                        for sg in K.SIGS:
                            rows.append(dict(variant=v, truth=t, pulse=p, panel=pn, dt=K.DTS[d], sigma=sg,
                                             **s11_compare(K.s_true(t), R[(f"std/{t}", pn, sg)], R[(f"{v}/{t}", pn, sg)])))
    T = Path(a.tables)
    wcsv(T / "s11.csv", [dict(r, pulse=pulse_text(r["pulse"])) for r in rows])
    judged = [r for r in rows if r["variant"] == "a" and (r["dt"], r["sigma"]) == FINEST]
    bad = [r for r in judged if not r["pass"]]
    b = [r for r in rows if r["variant"] == "b" and (r["dt"], r["sigma"]) == FINEST]
    res = {"pass": not bad, "n_judged": len(judged), "n_fail": len(bad), "max_abs_bias": max(abs(r["bias"]) for r in judged), "bias_limit": S11_BIAS,
           "n_flip_opposite": sum((r["flip_A"] and r["truth"] == "s0") or (r["flip_K"] and r["truth"] == "s1") or (r["flip"] and r["truth"] == "s0.5") for r in judged),
           "n_flip_own": sum((r["flip_K"] and r["truth"] == "s0") or (r["flip_A"] and r["truth"] == "s1") for r in judged),
           "max_chi2_min_a": max(r["chi2_min"] for r in judged), "max_chi2_min_b": max(r["chi2_min"] for r in b), "max_abs_bias_b": max(abs(r["bias"]) for r in b),
           "fails": [dict(r, pulse=pulse_text(r["pulse"])) for r in bad], "n_flip_other_obs_a": sum(r["flip"] for r in rows if r["variant"] == "a") - sum(r["flip"] for r in judged),
           "n_flip_b": sum(r["flip"] for r in rows if r["variant"] == "b")}
    jdump(T / "s11.json", res)
    jdump(Path(a.fit) / "s11_rows.json", rows)
    print(f"S11 (a)′: {'통과' if not bad else '실패'} · 판정 {len(judged)} 줄 가운데 어긋남 {len(bad)} · |치우침| 최대 {res['max_abs_bias']:.3g} (문턱 {S11_BIAS}) · "
          f"배제 판정 뒤집힘: 상대 가설 {res['n_flip_opposite']} · 자기 가설 {res['n_flip_own']}", flush=True)
    return 0 if not bad else 3


def run_rule2a(a) -> int:
    rows = []
    for sh, wa in K.GROUPS:
        g = F.load_group(a.nodes, sh, wa, a.grid)
        V = {t: g["truth"][t] for t in N.FINE_TRUTHS}
        for p in range(12):
            for d, dt in enumerate(K.DTS):
                for r in F.noise_free(g, p, d, V):
                    if r["sigma"] == 1e-4:
                        rows.append({"cell": K.cell_name(sh, wa, K.PULSES[p]), "truth": r["name"], "dt": dt, "panel": r["panel"], "s_hat": r["s_hat"], "w_hat": r["w_hat"],
                                     "chi2_min": r["chi2_min"], "chi2_true": r["chi2_true"], "n_bad": r["n_bad"],
                                     "ok": rule2a(dt, 1e-4, **{k: r[k] for k in ("s_hat", "s_true", "w_hat", "chi2_min", "chi2_true")})})
    bad = [r for r in rows if not r["ok"]]
    fin = [r for r in rows if r["dt"] == 1e-4]
    T = Path(a.tables)
    wcsv(T / "rule2a.csv", rows)
    jdump(T / "rule2a.json", {"pass": not bad, "n": len(rows), "n_fail": len(bad), "max_abs_ds_finest": max(abs(r["s_hat"] - K.s_true(r["truth"])) for r in fin),
                              "max_abs_dw_finest": max(abs(r["w_hat"] + 1.0) for r in fin), "max_chi2_min": max(r["chi2_min"] for r in rows),
                              "max_chi2_true_minus_min": max(r["chi2_true"] - r["chi2_min"] for r in rows), "fails": bad[:50]})
    print(f"규칙 ②(a): {'통과' if not bad else '실패'} · {len(rows)} 줄 가운데 어긋남 {len(bad)}", flush=True)
    return 0 if not bad else 3


def gather(fit, kind, fields):
    """과제 파일 → 배열 (셀 4 · 펄스 12 · Δt 5 · …). 하나라도 없으면 멈춘다."""
    out = {}
    for i, (sh, wa) in enumerate(K.GROUPS):
        for p in range(12):
            for d in range(len(K.DTS)):
                with np.load(F._paths(fit, kind, sh, wa, p, d)) as z:
                    for f in fields:
                        out.setdefault(f, {})[(i, p, d)] = z[f]
    first = {f: next(iter(v.values())) for f, v in out.items()}
    return {f: np.array([[[v[(i, p, d)] for d in range(len(K.DTS))] for p in range(12)] for i in range(4)]) if first[f].dtype.kind != "U" else v for f, v in out.items()}


def judge_all(A: dict, *, truths=K.TRUTHS) -> list:
    """지표 배열 (셀 · 펄스 · Δt · truth · σ · 판 · 실현) → (truth · 칸 · Δt · σ · 판) 마다 한 줄."""
    rows = []
    for t, tn in enumerate(truths):
        for i, (sh, wa) in enumerate(K.GROUPS):
            for p in range(12):
                for d, dt in enumerate(K.DTS):
                    for s, sg in enumerate(K.SIGS):
                        for j, pn in enumerate(K.PANELS):
                            x = {f: A[f][i, p, d, t, s, j] for f in F.FIELDS}
                            touch = (x["touch_lo"] > 0) | (x["touch_hi"] > 0)
                            v = verdict(tn, x["lam_K"], x["lam_A"], x["W_s"], touch, pn)
                            half, crb = (x["hi"] - x["lo"]) / 2.0, 1.96 * A["crb"][i, p, d, t, s, j]
                            rows.append({"truth": tn, "cell": K.cell_name(sh, wa, K.PULSES[p]), "dt": dt, "sigma": sg, "panel": pn, **v, "n_touch": int(touch.sum()),
                                         "med_s_hat": float(np.median(x["s_hat"])), "med_w_hat": float(np.median(x["w_hat"])), "med_lam_K": float(np.median(x["lam_K"])),
                                         "min_lam_K": float(np.min(x["lam_K"])), "med_lam_A": float(np.median(x["lam_A"])), "min_lam_A": float(np.min(x["lam_A"])),
                                         "med_width_box": float(np.median(2 * half)), "med_W_5.99": float(np.median(x["W_s2"])), "med_W_J1pct": float(np.median(x["W_j1"])),
                                         "med_Iw": float(np.median(x["W_w"])), "med_Iw_5.99": float(np.median(x["W_w2"])), "coverage": float(np.mean(x["cover"])),
                                         "max_pieces": int(np.max(x["n_pieces"])), "crb_ratio": float(np.median(half) / crb) if crb > 0 else float("nan")})
    return rows


def _pick(rows, **k):
    return [r for r in rows if all(r[a] == b for a, b in k.items())]


def run_final(a) -> int:
    T = Path(a.tables)
    A = gather(a.fit, "prof", [*F.FIELDS, "crb"])
    rows = judge_all(A)
    out = {"stops": [], "grid": a.grid}
    idx = {t: i for i, t in enumerate(K.TRUTHS)}
    # ⑤ N0
    r5 = []
    for d, dt in enumerate(K.DTS):
        for s, sg in enumerate(K.SIGS):
            touch = (A["touch_lo"][:, :, d, :, s, 0] > 0) | (A["touch_hi"][:, :, d, :, s, 0] > 0)
            r5.append({"dt": dt, "sigma": sg, **rule5_n0(touch)})
    wcsv(T / "rule5_n0.csv", r5)
    if any(r["stop"] for r in r5):
        out["stops"].append("⑤ (N0)")
    # ②(b)′
    c1 = {}
    with open(HERE.parent / "c1_20261124" / "run6_tables" / "c1a_verdicts.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["f"] == "0.5":
                c1[(r["cell"], float(r["dt_s"]), float(r["sigma_V"]), {"none": "N0", "free": "N1"}[r["dR0"]])] = (r["verdict"], float(r["z"]))
    r2b = []
    for i, (sh, wa) in enumerate(K.GROUPS):
        g = F.load_group(a.nodes, sh, wa, a.grid)
        for p in range(12):
            for d, dt in enumerate(K.DTS):
                for s, sg in enumerate(K.SIGS):
                    for j, pn in enumerate(("N0", "N1")):
                        z = F.node_z(g, p, dt, sg, pn)
                        cell = K.cell_name(sh, wa, K.PULSES[p])
                        v = rule2b(z, lam_K_s1=A["lam_K"][i, p, d, idx["s1"], s, j], lam_A_s0=A["lam_A"][i, p, d, idx["s0"], s, j])
                        r2b.append({"cell": cell, "dt": dt, "sigma": sg, "panel": pn, "z": z, **v, "z_C1a_기록": c1[(cell, dt, sg, pn)][1], "z_비": z / c1[(cell, dt, sg, pn)][1]})
    wcsv(T / "rule2b.csv", r2b)
    bad = [r for r in r2b if not r["pass"]]
    if bad:
        out["stops"].append("②(b)′")
    ap = [r for r in r2b if r["applies"]]
    out["rule5_n0"] = {"max_n": max(r["n"] for r in r5), "of": r5[0]["of"], "pass": not any(r["stop"] for r in r5)}
    out["rule2b"] = {"n": len(r2b), "n_applies": len(ap), "n_fail": len(bad), "min_count": min(min(r["n_s1"], r["n_s0"]) for r in ap), "pass": not bad,
                     "z_ratio_to_C1a_record": [min(r["z_비"] for r in r2b), max(r["z_비"] for r in r2b)], "fails": bad[:50]}
    # 지도 · 칸 표
    s11 = json.loads((Path(a.fit) / "s11_rows.json").read_text())
    cond = grid_conditions(s11)
    maps, sents = [], []
    for d, dt in enumerate(K.DTS):
        for sg in K.SIGS:
            for pn in K.PANELS:
                n_sep, cov = {}, {}
                for t in K.TRUTHS:
                    R = _pick(rows, truth=t, dt=dt, sigma=sg, panel=pn)
                    n = {v: sum(r["verdict"] == v for r in R) for v in VERDICTS}
                    n_sep[t], cov[t] = n["분리"], float(np.mean([r["coverage"] for r in R]))
                    maps.append({"truth": t, "dt": dt, "sigma": sg, "panel": pn, **n, "곱도 안 보임": sum(r["label_P"] for r in R), "① 과 ② 함께": sum(r["both"] for r in R),
                                 "coverage": cov[t], "구간 보정 이상": coverage_low(cov[t]), "W_s 중앙값의 중앙값": float(np.median([r["med_W"] for r in R])),
                                 "I_w 폭 중앙값의 중앙값": float(np.median([r["med_Iw"] for r in R])), "비고": "마디 위" if t == "s0.375" and a.grid in ("u", "uw") else ("문장에 안 씀" if t == "s0.375" else "")})
                for kind, ok in general(n_sep).items():
                    if ok:
                        c = cond(pn, dt, sg)
                        cs = [f"{k} ({', '.join(pulse_text(p) for p in v)})" for k, v in c.items() if v]
                        if calibration_flag(kind, cov):
                            cs.append("구간 보정 이상")
                        sents.append({"kind": kind, "dt": dt, "sigma": sg, "panel": pn, "n": [n_sep[t] for t in (("s0", "s1") if kind == "pure" else ("s0.5",))],
                                      "conditions": cs, "text": sentence(kind, dt, sg, pn, conditions=cs)})
    wcsv(T / "split_width_map.csv", maps)
    for t in K.TRUTHS:
        wcsv(T / f"cells_{t.replace('.', 'p')}.csv", _pick(rows, truth=t))
    out["sentences"] = [] if out["stops"] else sents
    out["sentences_withheld_by_stop"] = len(sents) if out["stops"] else 0
    # CRB
    wcsv(T / "crb_ratio.csv", [{"truth": t, "dt": dt, "sigma": sg, "panel": pn, **dict(zip(("min", "q25", "median", "q75", "max"), np.nanpercentile(
        [r["crb_ratio"] for r in _pick(rows, truth=t, dt=dt, sigma=sg, panel=pn)], [0, 25, 50, 75, 100])))} for t in K.TRUTHS for dt in K.DTS for sg in K.SIGS for pn in K.PANELS])
    # C1a 교차표 · 예측
    cross = []
    by = {(r["truth"], r["cell"], r["dt"], r["sigma"], r["panel"]): r for r in rows}
    for t in ("s0", "s1"):
        for dt in K.DTS:
            for sg in K.SIGS:
                for pn in ("N0", "N1"):
                    x = cross_table({c: c1[(c, dt, sg, pn)][0] for c in K.cells()}, {c: by[(t, c, dt, sg, pn)]["verdict"] for c in K.cells()})
                    cross.append({"truth": t, "dt": dt, "sigma": sg, "panel": pn, **{f"C1a {p} × C2a {q}": n for (p, q), n in x.items()}})
    wcsv(T / "c1a_cross.csv", cross)
    out["predictions"] = predictions(rows, maps, c1, by, sents)
    # 다중 시작 · 두 갈래
    B = gather(a.fit, "ms", ("cls", "n_near", "spread", "chi2", "s", "reached", "nfev_med", "nfev_max", "below", "two_way"))
    names = ("unique_min", "flat_valley", "multimodal", "other")
    ms, msmap = [], []
    for t, tn in enumerate(K.TRUTHS):
        for d, dt in enumerate(K.DTS):
            for s, sg in enumerate(K.SIGS):
                c = B["cls"][:, :, d, t, s]
                msmap.append({"truth": tn, "dt": dt, "sigma": sg, **{n: int((c == k).sum()) for k, n in enumerate(names)}, "reached_frac": float(B["reached"][:, :, d, t, s].mean()),
                              "n_near_median": float(np.median(B["n_near"][:, :, d, t, s])), "nfev_median": float(np.median(B["nfev_med"][:, :, d, t, s])),
                              "nfev_max": int(B["nfev_max"][:, :, d, t, s].max()), "프로파일보다 1e-6 넘게 낮음": int((B["below"][:, :, d, t, s] > 1e-6).sum())})
                for i, (sh, wa) in enumerate(K.GROUPS):
                    for p in range(12):
                        x = c[i, p]
                        ms.append({"truth": tn, "cell": K.cell_name(sh, wa, K.PULSES[p]), "dt": dt, "sigma": sg, "C2a 판정 (N1)": by[(tn, K.cell_name(sh, wa, K.PULSES[p]), dt, sg, "N1")]["verdict"],
                                   **{n: int((x == k).sum()) for k, n in enumerate(names)}, "reached": int(B["reached"][i, p, d, t, s].sum())})
    wcsv(T / "multistart.csv", ms)
    wcsv(T / "multistart_map.csv", msmap)
    by_v = {v: {n: sum(r[n] for r in ms if r["C2a 판정 (N1)"] == v) for n in names} for v in VERDICTS}
    out["multistart"] = {"by_verdict": by_v, "reached_frac": float(B["reached"].mean()), "n": int(B["cls"].size), "below_profile_1e-6": int((B["below"] > 1e-6).sum()),
                         "max_below": float(B["below"].max())}
    tw = []
    for v in B["two_way"].values():
        for r in v:
            lo, hi, tl, th, sa, sb = (float(x) for x in r[3:9])
            tw.append({"truth": r[0], "cell": r[1], "dt": float(r[2]), "sigma": 1e-3, "panel": "N1", "profile_lo": lo, "profile_hi": hi, "two_way_lo": tl, "two_way_hi": th,
                       "a_span": sa, "b_span": sb, "ok": width_ok(hi - lo, th - tl), "error": r[9]})
    wcsv(T / "two_way.csv", tw)
    out["two_way"] = {"n": len(tw), "n_ok": sum(r["ok"] for r in tw), "n_error": sum(bool(r["error"]) for r in tw),
                      "n_narrow": sum(not r["ok"] and (r["two_way_hi"] - r["two_way_lo"]) < 0.9 * (r["profile_hi"] - r["profile_lo"]) for r in tw),
                      "n_wide": sum(not r["ok"] and (r["two_way_hi"] - r["two_way_lo"]) > (r["profile_hi"] - r["profile_lo"]) + 1e-3 for r in tw)}
    out["diagnostics"] = {"profiles": int(A["s_hat"].size), "n_bad_total": int(A["n_bad"].sum()), "axis_gap": [float(A["axis_gap"].min()), float(A["axis_gap"].max())],
                          "max_pieces": int(A["n_pieces"].max()), "cells_both": sum(r["both"] for r in rows), "nonfinite": int(sum((~np.isfinite(A[f])).sum() for f in F.FIELDS if f not in ("dR0", "dV0")))}
    jdump(T / "summary.json", out)
    print(f"판정: 중단 {out['stops'] or '없음'} · 문장 {len(out['sentences'])} · 묶음 {A['s_hat'].size} 프로파일", flush=True)
    return 3 if out["stops"] else 0


def predictions(rows, maps, c1, by, sents) -> dict:
    """§2-9 P1 – P6 을 숫자로 (판정 아님 — 맞았는지 틀렸는지는 이 숫자로 적는다)."""
    p = {}
    v1, z5 = {}, {}
    for pn in ("N0", "N1"):
        for dt in K.DTS:
            for sg in K.SIGS:
                for t in ("s0", "s1"):
                    k = f"{t}|dt{dt:g}|sv{sg:g}|{pn}"
                    yes = [c for c in K.cells() if c1[(c, dt, sg, pn)][0] == "가른다"]
                    v1[k] = [len(yes), sum(by[(t, c, dt, sg, pn)]["verdict"] != "분리" for c in yes)]
                    zz = [c for c in K.cells() if c1[(c, dt, sg, pn)][1] >= 5]
                    z5[k] = [len(zz), sum(by[(t, c, dt, sg, pn)]["verdict"] == "분리" for c in zz)]
    p["P1"] = {"C1a 가른다 칸": sum(v[0] for v in v1.values()), "그 가운데 C2a 분리가 아닌 칸": sum(v[1] for v in v1.values()), "by": v1}
    p["P2"] = {"C1a z ≥ 5 칸": sum(v[0] for v in z5.values()), "그 가운데 C2a 분리": sum(v[1] for v in z5.values()), "by": z5,
               "순수 문장이 선 (Δt · σ_V · 판)": [[s["dt"], s["sigma"], s["panel"]] for s in sents if s["kind"] == "pure"]}
    g = lambda t, dt, sg, pn: next(m for m in maps if (m["truth"], m["dt"], m["sigma"], m["panel"]) == (t, dt, sg, pn))            # noqa: E731
    p["P3"] = {f"dt0.01|sv{sg:g}|{pn}": {t: g(t, 1e-2, sg, pn)["분리"] for t in ("s0", "s1", "s0.5")} for sg in K.SIGS for pn in K.PANELS}
    long = [r for r in rows if r["dt"] >= 0.1]
    p["P4"] = {"Δt ≥ 0.1 s 의 (truth · 칸 · σ_V · 판)": len(long), "비분리": sum(r["verdict"] == "비분리" for r in long), "분리": sum(r["verdict"] == "분리" for r in long),
               "by": {f"dt{dt:g}|sv{sg:g}|{pn}": {v: sum(r["verdict"] == v for r in _pick(long, dt=dt, sigma=sg, panel=pn)) for v in VERDICTS}
                      for dt in (0.1, 1.0) for sg in K.SIGS for pn in K.PANELS}}
    p["P5"] = {f"{t}|dt{dt:g}|sv{sg:g}": {pn: g(t, dt, sg, pn)["분리"] for pn in K.PANELS} for t in ("s0", "s0.5", "s1") for dt in (1e-4, 1e-3) for sg in K.SIGS}
    return p


def run_mis(a) -> int:
    """§2-10 M2 · M1 (판정 없음 — 진단): ŝ · P̂ 의 치우침 · χ²_min / N · '분리' 꼴이 나오는가."""
    rows = []
    for sh, wa in K.GROUPS:
        for p in range(12):
            for d, dt in enumerate(K.DTS):
                n = F.sampling(dt, F.NT_PULSE, 1.0)[0].size
                with np.load(F._paths(a.fit, "mis", sh, wa, p, d)) as z:
                    for t, tn in enumerate(("M2", "M1")):
                        for s, sg in enumerate(K.SIGS):
                            for j, pn in enumerate(K.PANELS):
                                x = {f: z[f][t, s, j] for f in ("s_hat", "w_hat", "chi2_min", "lam_K", "lam_A", "W_s", "touch_lo", "touch_hi")}
                                rows.append({"arm": tn, "cell": K.cell_name(sh, wa, K.PULSES[p]), "dt": dt, "sigma": sg, "panel": pn, "med_s_hat": float(np.median(x["s_hat"])),
                                             "med_P_hat": float(np.median(2.0 ** x["w_hat"])), "chi2_min_over_N": float(np.median(x["chi2_min"])) / n,
                                             "n_excl_K": int((x["lam_K"] > F.CHI1).sum()), "n_excl_A": int((x["lam_A"] > F.CHI1).sum()), "med_W": float(np.median(x["W_s"])),
                                             "n_touch": int(((x["touch_lo"] > 0) | (x["touch_hi"] > 0)).sum())})
    T = Path(a.tables)
    for tn in ("M2", "M1"):
        wcsv(T / f"mis_{tn}.csv", _pick(rows, arm=tn))
    m = []
    for tn in ("M2", "M1"):
        for dt in K.DTS:
            for sg in K.SIGS:
                for pn in K.PANELS:
                    R = _pick(rows, arm=tn, dt=dt, sigma=sg, panel=pn)
                    s = np.array([r["med_s_hat"] for r in R])
                    m.append({"arm": tn, "dt": dt, "sigma": sg, "panel": pn, "s_hat 중앙값": float(np.median(s)), "s_hat q25": float(np.percentile(s, 25)), "s_hat q75": float(np.percentile(s, 75)),
                              "P_hat 중앙값": float(np.median([r["med_P_hat"] for r in R])), "chi2/N 중앙값": float(np.median([r["chi2_min_over_N"] for r in R])),
                              "chi2/N > 1.1 칸": sum(r["chi2_min_over_N"] > 1.1 for r in R),
                              "순수 면적 (s 1) 을 배제한 칸": sum(r["n_excl_A"] >= NEED for r in R), "순수 j0 (s 0) 를 배제한 칸": sum(r["n_excl_K"] >= NEED for r in R),
                              "둘 다 배제한 칸": sum(r["n_excl_A"] >= NEED and r["n_excl_K"] >= NEED for r in R)})
    wcsv(T / "mis_map.csv", m)
    print("M2 · M1 표를 썼다 (판정 없음)", flush=True)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("s10", "s11", "rule2a", "final", "mis"))
    ap.add_argument("--nodes", required=True)
    ap.add_argument("--fit", required=True)
    ap.add_argument("--tables", required=True)
    ap.add_argument("--grid", default="std", choices=tuple(N.STEP))
    a = ap.parse_args(argv)
    for d in (a.fit, a.tables):
        Path(d).mkdir(parents=True, exist_ok=True)
    return {"s10": run_s10, "s11": run_s11, "rule2a": run_rule2a, "final": run_final, "mis": run_mis}[a.cmd](a)


if __name__ == "__main__":
    rc = main()
    sys.exit(F.mg.rusage_exit_hook() or rc)
