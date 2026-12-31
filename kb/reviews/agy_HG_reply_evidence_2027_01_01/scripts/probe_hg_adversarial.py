#!/usr/bin/env python3
"""probe_hg_adversarial.py — Adversarial red-team audit of red_read.py, red_orca.py, red_list.py, list_line.py.
Runs ONLY against <REPO_ROOT> using synthetic/invented data and fake_red.py inside <OUT_DIR>/.
Never touches kb/reviews/, db/raw/, or <REPO_CLONE>, and never runs real ORCA.
"""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
_WORK_DIR = _os.environ.get("WORK_DIR", _OUT_DIR)
import copy
import json
import math
import os
import re
import shutil
import sys
import tempfile

REPO = _REPO_ROOT
sys.path.insert(0, os.path.join(REPO, "tools", "sib"))
sys.path.insert(0, os.path.join(REPO, "tools", "zn"))

import red_orca as R
import red_read as M
import red_list as L
import test_red_read as T_E2E

EV = R.EV
KT = R.KT
KTH = R.KTH
Z = R.Z

RESULTS = []


def rec(pid, severity, category, title, status, detail):
    RESULTS.append({
        "id": pid,
        "severity": severity,
        "category": category,
        "title": title,
        "status": status,  # "EXPLOITED" | "BLOCKED" | "UNEXPECTED"
        "detail": detail,
    })
    mark = "💥 EXPLOITED" if status == "EXPLOITED" else ("🛡️ BLOCKED" if status == "BLOCKED" else "❓ UNEXPECTED")
    print(f"[{pid}] ({severity}) {mark} — {title}\n    {detail}\n", flush=True)


def std_species():
    S1 = {
        "name": "na_x", "cation": "Na", "carbonyl": [1, 2, 3, 4],
        "bonds": {"c1": [2, 3, 1.3], "e1": [3, 5, 1.4], "c2": [2, 4, 1.3], "e2": [4, 6, 1.4]},
        "same": {}, "core": True, "cc": False,
    }
    three = ("na_ec", "na_fec", "na_emc")
    sp = {
        n: {**S1, "name": n, "cation": n[:2].title(), "cc": n in three}
        for n in (*three, "na_pc", "li_ec", "li_fec")
    }
    z = {m: {0: 0.0, -1: -(R.RULE["g0"][m] + R.RULE["g0_ref"]) / EV} for m in M.G0}
    return sp, z


def std_tabs(sp, **overrides):
    defaults = {
        "na_ec": dict(E1=-0.30, B={"c1": 0.40, "e1": 0.60, "c2": 0.45, "e2": 0.65}),
        "na_fec": dict(E1=0.00, B={"c1": 0.40, "e1": 0.60, "c2": 0.45, "e2": 0.65}),
        "na_emc": dict(E1=-0.35, B={"c1": 0.40, "e1": 0.60, "c2": 0.45, "e2": 0.65}),
        "na_pc": dict(E1=-0.32, B={"c1": 0.40, "e1": 0.60, "c2": 0.45, "e2": 0.65}),
        "li_ec": dict(E1=-0.20, B={"c1": 0.40, "e1": 0.60, "c2": 0.45, "e2": 0.65}),
        "li_fec": dict(E1=0.20, B={"c1": 0.40, "e1": 0.60, "c2": 0.45, "e2": 0.65}),
    }
    out = {}
    for n in sp:
        kw = {**defaults[n], "name": n, "cat": n[:2].title(), **overrides.get(n, {})}
        out[n] = M.fake_table(**kw)
    return out


def build_e2e_world(work_root):
    """Build a complete passing fake_red.py world (W1, W2, V1, V2) via test_red_read.World."""
    w = T_E2E.World(work_root)
    W1, W2 = os.path.join(work_root, "w1"), os.path.join(work_root, "w2")
    T_E2E.quiet(lambda: w.run(w.S1, W1), work_root)
    T_E2E.quiet(lambda: w.run(w.S2, W2), work_root)
    P0 = [(w.S1, W1), (w.S2, W2)]
    D = os.path.join(work_root, "list")
    M.build(M.Pool(P0), D)
    V1, V2 = os.path.join(work_root, "v1"), os.path.join(work_root, "v2")
    T_E2E.quiet(lambda: w.list(D, V1, "1/2"), work_root)
    T_E2E.quiet(lambda: w.list(D, V2, "2/2"), work_root)
    return w, P0, [V1, V2], D


def find_job_dir(folders, job):
    for f in folders:
        p = os.path.join(f, job)
        if os.path.isdir(p):
            return f
    raise FileNotFoundError(job)


def patch_job_out(folder, job, fn, drop_sha=False, rehash=True):
    """Patch job .out; optionally update receipt out_sha256 (simulating ORCA having produced it) or drop out_sha256."""
    d = os.path.join(folder, job)
    out_p = os.path.join(d, job + ".out")
    rec_p = os.path.join(d, "receipt.json")
    orig_out = open(out_p, encoding="utf-8").read()
    orig_rec = open(rec_p, encoding="utf-8").read()
    new_out = fn(orig_out)
    assert new_out != orig_out, f"patch was a no-op on {job}"
    open(out_p, "w", encoding="utf-8").write(new_out)
    r = json.loads(orig_rec)
    if drop_sha:
        r.pop("out_sha256", None)
    elif rehash:
        r["out_sha256"] = R.sha(out_p)
    R.dump(rec_p, r)

    def restore():
        open(out_p, "w", encoding="utf-8").write(orig_out)
        open(rec_p, "w", encoding="utf-8").write(orig_rec)
    return restore


def run_unit_probes():
    sp, z = std_species()

    # ── P1: Missing bond in Y reverses pair()["점수"] order ──
    tabs = std_tabs(
        sp,
        na_ec=dict(E1=-0.30, B={"c1": 0.45, "e1": 0.60, "c2": 0.50, "e2": 0.65}),
        # True na_fec has higher E1 (-0.25) and low barrier f=0.30, but missed c1/c2/e2 and only found slow e1=0.73
        na_fec=dict(E1=-0.25, B={"e1": 0.73}),
    )
    V = M.verdicts(sp, tabs, z)
    q = V["짝"]["na_ec ↔ na_fec"]
    true_tabs = std_tabs(
        sp,
        na_ec=dict(E1=-0.30, B={"c1": 0.45, "e1": 0.60, "c2": 0.50, "e2": 0.65}),
        na_fec=dict(E1=-0.25, B={"c1": 0.30, "e1": 0.73, "c2": 0.50, "e2": 0.65}),
    )
    q_true = M.verdicts(sp, true_tabs, z)["짝"]["na_ec ↔ na_fec"]
    ok = (
        q["끊기는_장벽"]["판정"] == "보류"
        and q["점수"]["판정"] == "앞이 높다"
        and q_true["점수"]["판정"] in ("뒤가 높다", "가르지 못한다")
        and q_true["점수"]["차"][0.5] < 0
    )
    rec(
        "P1", "P0", "Q2/Q3-missing-bond",
        "Missing bond on loser silently reverses pair()['점수'] order while barrier holds",
        "EXPLOITED" if ok else "BLOCKED",
        f"na_fec missing={V['종']['na_fec']['결합']['못_찾음']}; barrier={q['끊기는_장벽']['판정']}; "
        f"score={q['점수']['판정']} (diff={q['점수']['차']}, range={q['점수']['범위']}); "
        f"with found c1=0.30 true score={q_true['점수']['판정']} (diff={q_true['점수']['차']})",
    )

    # ── P2: Missing bond on li_ec falsely passes G3 (lithium) and unlocks all Na+ pairs ──
    # Make li_ec intrinsically MORE reducible (E1=0.00, true c1=0.30) than li_fec (E1=-0.10, all bonds 0.55)
    # so G3 SHOULD FAIL, but drop c1/c2/e2 from li_ec leaving only slow e1=0.73
    tabs_g3_miss = std_tabs(
        sp,
        li_ec=dict(E1=0.00, B={"e1": 0.73}),
        li_fec=dict(E1=-0.10, B={"c1": 0.55, "e1": 0.60, "c2": 0.55, "e2": 0.60}),
    )
    tabs_g3_true = std_tabs(
        sp,
        li_ec=dict(E1=0.00, B={"c1": 0.30, "e1": 0.73, "c2": 0.55, "e2": 0.60}),
        li_fec=dict(E1=-0.10, B={"c1": 0.55, "e1": 0.60, "c2": 0.55, "e2": 0.60}),
    )
    V_miss = M.verdicts(sp, tabs_g3_miss, z)
    V_true = M.verdicts(sp, tabs_g3_true, z)
    ok = (
        V_true["대조"]["Li⁺ 의 FEC ↔ EC"]["ok"] is False
        and V_miss["대조"]["Li⁺ 의 FEC ↔ EC"]["ok"] is True
        and V_miss["짝"]["na_ec ↔ na_fec"]["전자를_받는_전위"]["판정"] == "뒤가 높다"
    )
    rec(
        "P2", "P0", "Q2/Q3-G3-missing-bond",
        "Missing bond on li_ec flips G3 Li+ control from FAIL to PASS and unlocks all Na+ pair orders",
        "EXPLOITED" if ok else "BLOCKED",
        f"true G3={V_true['대조']['Li⁺ 의 FEC ↔ EC']}; missing-bond G3={V_miss['대조']['Li⁺ 의 FEC ↔ EC']}; "
        f"li_ec missing={V_miss['종']['li_ec']['결합']['못_찾음']}; unlocked na_ec<->na_fec E1={V_miss['짝']['na_ec ↔ na_fec']['전자를_받는_전위']['판정']}",
    )

    # ── P3: Negative barrier B emits false barrier order (contradicts Item 3 'negative barrier counts as zero') ──
    tabs_neg = std_tabs(
        sp,
        na_ec=dict(E1=-0.30, B={"c1": -0.25, "e1": 0.40, "c2": 0.45, "e2": 0.65}),
        na_pc=dict(E1=-0.30, B={"c1": -0.05, "e1": 0.40, "c2": 0.45, "e2": 0.65}),
    )
    V_neg = M.verdicts(sp, tabs_neg, z)
    jb = V_neg["짝"]["na_ec ↔ na_pc"]["끊기는_장벽"]
    js = V_neg["짝"]["na_ec ↔ na_pc"]["점수"]
    ok = jb["판정"] == "앞이 낮다" and abs(jb["차"] - (-0.20)) < 1e-6 and js["판정"] == "가르지 못한다"
    rec(
        "P3", "P0", "Q2-negative-barrier",
        "Negative barriers (-0.25 vs -0.05 eV, both barrierless=0) emit false '앞이 낮다' order in pair()['끊기는_장벽']",
        "EXPLOITED" if ok else "BLOCKED",
        f"B_ec=-0.25, B_pc=-0.05 -> barrier verdict={jb}; score verdict={js['판정']} (clamped to 0 in onset(), unclamped in pair())",
    )

    # ── P4: Huge barrier B=20 eV crashes onset() with ZeroDivisionError ──
    crashed = None
    try:
        M.onset(-0.30, 1.0, [20.0], 1.0)
    except ZeroDivisionError as e:
        crashed = repr(e)
    tabs_bigB = std_tabs(sp, na_ec=dict(E1=-0.30, B={"c1": 20.0, "e1": 25.0, "c2": 22.0, "e2": 30.0}))
    verdict_crash = None
    try:
        M.verdicts(sp, tabs_bigB, z)
    except ZeroDivisionError as e:
        verdict_crash = repr(e)
    rec(
        "P4", "P1", "Q2-numeric-underflow",
        "Barrier >= 19.2 eV underflows exp(-B/kT)==0 -> kc==0 -> ZeroDivisionError crashes onset() and verdicts()",
        "EXPLOITED" if (crashed and verdict_crash) else "BLOCKED",
        f"onset(-0.3, 1.0, [20.0], 1.0) -> {crashed}; verdicts() -> {verdict_crash}",
    )

    # ── P5: onset() lo = E1 - lam false '닿지 않는다' when k(U) peaks below E1 - lam ──
    E1_5, lam_5, B_5, k0_5 = 0.0, 0.05, [0.7544], 1.0
    kc_5 = KTH * math.exp(-B_5[0] / KT)
    r_at_lo = M.rate(E1_5 - lam_5, E1_5, lam_5, kc_5)
    r_below = M.rate(E1_5 - 0.15, E1_5, lam_5, kc_5)
    u_5 = M.onset(E1_5, lam_5, B_5, k0_5)
    ok = (u_5 is None) and (r_at_lo < k0_5) and (r_below > k0_5)
    rec(
        "P5", "P1", "Q2-onset-math",
        "onset() checks only lo = E1 - lam, falsely returning None ('닿지 않는다') when total rate peaks below E1 - lam",
        "EXPLOITED" if ok else "BLOCKED",
        f"lam={lam_5}, B={B_5[0]}, kc={kc_5:.4f} s^-1: rate(E1-lam)={r_at_lo:.4f} < 1.0 -> onset()={u_5}, "
        f"yet rate(E1-0.15)={r_below:.4f} > 1.0 (reachable!)",
    )

    # ── P6: Negative λ_in silently accepted when λ_in + λ_out > 0 (and flips equal-E1/equal-B pair into emitting order!) ──
    tabs_nlam = std_tabs(
        sp,
        na_ec=dict(E1=-0.30, B={"c1": 0.05, "e1": 0.05, "c2": 0.05, "e2": 0.05}, lam=-0.35),
        na_pc=dict(E1=-0.30, B={"c1": 0.05, "e1": 0.05, "c2": 0.05, "e2": 0.05}, lam=2.50),
    )
    V_nlam = M.verdicts(sp, tabs_nlam, z)
    ok = (
        V_nlam["종"]["na_ec"]["모자람"] == []
        and V_nlam["종"]["na_ec"]["λ_안"] < -0.34
        and V_nlam["짝"]["na_ec ↔ na_pc"]["점수"]["판정"] == "앞이 높다"
    )
    rec(
        "P6", "P1", "Q2-negative-lambda",
        "Unphysical negative λ_in (-0.35 eV) passes numbers() with no error/warning and flips an equal-E1/equal-B pair into emitting '앞이 높다'",
        "EXPLOITED" if ok else "BLOCKED",
        f"na_ec λ_안={V_nlam['종']['na_ec']['λ_안']:.3f} eV, 모자람={V_nlam['종']['na_ec']['모자람']}, "
        f"equal-E1/equal-B pair na_ec<->na_pc score={V_nlam['짝']['na_ec ↔ na_pc']['점수']}",
    )

    # ── P7: Exact 0.15 / 0.05 / 0.08 / 0.10 floating-point subtraction / Hartree->eV boundary drift ──
    # Find exact decimal pair with exact diff 0.15 that drifts > 0.15 through Hartree->eV!
    # E1_A = -0.15, E1_B = -0.30 (or -0.05 vs -0.20, or +0.15 vs 0.00, or 0.45 vs 0.30)
    drift_015 = None
    for a_e1 in (-0.60, -0.50, -0.40, -0.35, -0.25, -0.20, -0.15, -0.10, -0.05, 0.00, 0.10, 0.15, 0.25, 0.45):
        b_e1 = round(a_e1 - 0.15, 10)
        V_try = M.verdicts(sp, std_tabs(sp, na_ec=dict(E1=a_e1), na_pc=dict(E1=b_e1)), z)
        jt = V_try["짝"]["na_ec ↔ na_pc"]["전자를_받는_전위"]
        if jt["판정"] == "앞이 높다":
            drift_015 = (a_e1, b_e1, jt)
            break
    # Also exact core_err_V = 0.05 eV through Hartree->eV
    drift_005 = None
    for e1_try in (-0.50, -0.30, -0.10, 0.00, 0.20):
        nt = M.numbers(sp["na_ec"], M.fake_table(e1_try, wide=0.05))
        if nt["온전한_기저"]:
            drift_005 = (e1_try, nt["몫"]["b"])
            break
    # Also exact g0_tol = 0.08 V through Hartree->eV
    g0_drift = None
    for m_g0 in ("fec", "mfdmc", "dfdmc", "tfdmc"):
        for sgn in (+1, -1):
            z_try = {**z, m_g0: {0: 0.0, -1: -(R.RULE["g0"][m_g0] + sgn * 0.08 + R.RULE["g0_ref"]) / EV}}
            g0_try = M.basics(z_try)
            if g0_try["ok"] is False:
                g0_drift = (m_g0, sgn * 0.08, g0_try["값"][m_g0] - R.RULE["g0"][m_g0])
                break
        if g0_drift:
            break
    # Also exact pair_err_V = 0.10 eV through Hartree->eV
    three = ("na_ec", "na_fec", "na_emc")
    ref_010 = M.reference({
        "na_ec": M.fake_table(-0.30, name="na_ec", err=(0.0, 0.0)),
        "na_fec": M.fake_table(-0.30, name="na_fec", err=(0.10, 0.0)),
        "na_emc": M.fake_table(-0.30, name="na_emc", err=(0.0, 0.0)),
    }, three)
    ok = (drift_015 is not None) or (ref_010["방법"]["v"]["ok"] is False)
    rec(
        "P7", "P1", "Q2-float-boundary",
        "Floating-point Hartree->eV round-trip drifts exact 0.15 V (emitting forbidden order!) and exact 0.10/0.08/0.05 across strict inequalities",
        "EXPLOITED" if ok else "BLOCKED",
        f"exact ΔE1=0.15 drift->order: {drift_015}; "
        f"exact wide=0.05 drift->full-basis: {drift_005}; "
        f"exact g0_err=0.08 drift->FAIL: {g0_drift}; "
        f"exact ref_err=0.10 -> G2 v ok={ref_010['방법']['v']['ok']} (val={ref_010['방법']['v']['짝']['na_ec − na_fec (b)']!r})",
    )

    # ── P8: NaN / +Inf poisoning in basics(), onset()/lithium(), judge(), fit() ──
    z_nan = {**z, "fec": {0: 0.0, -1: float("nan")}}
    g0_nan = M.basics(z_nan)
    # NaN barrier B=[nan] in onset()! max(nan, 0.0)==nan -> kc==nan -> rate()==nan -> nan<k0 is False -> onset() returns FINITE lo=E1-lam!
    u_nan_B = M.onset(0.2, 1.0, [float("nan")], 1.0)
    N_nan = {
        "li_fec": {"모자람": [], "E1": {"v 30": 0.2, "m 30": 0.2}, "B": {"v 30": {"c1": 0.4}, "m 30": {"c1": float("nan")}}, "λ_안": 1.0},
        "li_ec": {"모자람": [], "E1": {"v 30": -0.2, "m 30": -2.0}, "B": {"v 30": {"c1": 0.4}, "m 30": {"c1": 0.4}}, "λ_안": 1.0},
    }
    g3_nan = M.lithium(N_nan)
    j_inf = M.judge({(f, e): float("inf") for f in M.FUN for e in M.EPS}, [], "앞이 높다", "뒤가 높다", "전위")
    # fit() with NaN metal coordinate, NaN metal spin (mol=1.0), NaN mode vector
    A_ec = [e for e, _ in R.ECX["p"]]
    E_ec = {"name": "na_ec", "atoms": A_ec, "metal": [0], "mol": list(range(1, 11)), "carbonyl": [1, 2, 3, 6],
            "bonds": {"c1": [2, 3, 1.33], "e1": [3, 4, 1.44], "c2": [2, 6, 1.33], "e2": [6, 5, 1.44]}, "same": {}}
    ref_g = M.graph(A_ec, [p for _, p in R.ECX["p"]])
    nan_atoms = [("Na", [float("nan"), 0.0, 0.0])] + list(M.tied("t")[1:])
    nan_spin = [float("nan"), 0.0, 1.0] + [0.0] * 8
    nan_vec = [[float("nan"), 0.0, 0.0]] + [[0.0, 0.0, 0.0]] * 10
    fit_nan_bad, _ = M.fit(E_ec, "t:e1", nan_atoms, nan_spin, nan_vec, ref_g)
    ok = (g0_nan["ok"] is True) and (g3_nan["ok"] is True) and (j_inf["판정"] == "앞이 높다") and (fit_nan_bad == [])
    rec(
        "P8", "P1", "Q2-nan-inf-hygiene",
        "NaN silently passes G0 basics(), onset()/G3 lithium() (B=NaN returns finite E1-λ!), and fit() metal/spin/mode gates; +Inf emits verdict with non-JSON Infinity",
        "EXPLOITED" if ok else "BLOCKED",
        f"basics(NaN)={g0_nan['ok']} ({g0_nan['말']}); onset(B=[NaN])={u_nan_B}; lithium(m B=NaN)={g3_nan['ok']} (d={g3_nan.get('값')}); "
        f"judge(+Inf)={j_inf}; fit(NaN Na-coord/Na-spin/mode-vec) bad={fit_nan_bad}",
    )

    # ── P10e: Standalone numbers() ignores 끝=False on lowest TS ──
    T_push_false = M.fake_table(-0.30)
    for k in list(T_push_false):
        if k.startswith("t:"):
            T_push_false[k][0]["끝"] = False
    n_pf = M.numbers(sp["na_ec"], T_push_false)
    rec(
        "P10e", "P2", "Q2-push-standalone",
        "numbers() checks P[f][t].get('끝') is None, silently accepting 끝=False when called via numbers()/verdicts()",
        "EXPLOITED" if n_pf["모자람"] == [] else "BLOCKED",
        f"All TS rows have 끝=False -> numbers()['모자람']={n_pf['모자람']}",
    )

    # ── P12b: wide=True silently empties out['끊긴_뒤'] ──
    T_wide = M.fake_table(-0.30, wide=0.08)
    # In real Pool/need, o:* NEVER gets vf/mf, so remove vf/mf from o:c1 just as Pool produces it
    T_wide["o:c1"][0].pop("vf", None)
    T_wide["o:c1"][0].pop("mf", None)
    n_wide = M.numbers(sp["na_ec"], T_wide)
    ok = n_wide["온전한_기저"] is True and n_wide["모자람"] == [] and n_wide["끊긴_뒤"] == {"v": {}, "m": {}}
    rec(
        "P12b", "P1", "Q2-wide-empty-o",
        "When core shift > 0.05 eV triggers 온전한_기저=True, out['끊긴_뒤'] silently becomes empty {} because o:* never gets vf/mf",
        "EXPLOITED" if ok else "BLOCKED",
        f"온전한_기저={n_wide['온전한_기저']}, 모자람={n_wide['모자람']}, 끊긴_뒤={n_wide['끊긴_뒤']}",
    )

    # ── P12c: M06-2X core-basis error > 0.05 eV completely unchecked when ωB97X-V <= 0.05 eV ──
    T_m_core = M.fake_table(-0.30, wide=0.02)
    T_m_core["b"][0]["mf"] = T_m_core["b"][0]["m"] + 0.30 / EV  # 0.30 eV error in M06-2X!
    n_mc = M.numbers(sp["na_ec"], T_m_core)
    ok = (n_mc["온전한_기저"] is False) and abs(n_mc["E1"]["m 30"] - (-0.30)) < 1e-6
    rec(
        "P12c", "P1", "Q2-core-m062x-blind",
        "Core-basis 0.05 eV check is only evaluated for ωB97X-V; 0.30 eV M06-2X core error is silently ignored",
        "EXPLOITED" if ok else "BLOCKED",
        f"ωB97X-V shift=0.02 eV, M06-2X shift=0.30 eV -> 온전한_기저={n_mc['온전한_기저']}, M06-2X E1={n_mc['E1']['m 30']:.3f} V (unshifted!)",
    )

    # ── P14: salts() includes 'b' in numeric output despite saying '셈에 넣지 않는다' ──
    sp_salt = {"na2_pf6": {"name": "na2_pf6", "cation": "Na", "carbonyl": None, "bonds": {"f1": [2, 3, 1.6]}, "same": {}, "core": True}}
    tab_salt = {"na2_pf6": M.fake_table(-0.50, B={"f1": 0.4}, name="na2_pf6")}
    sr = M.salts(sp_salt, tab_salt)
    ok = ("b" in sr["na2_pf6"]["ωB97X-V"]) and ("셈에 넣지 않는다" in sr["na2_pf6"].get("살펴볼_것", ""))
    rec(
        "P14", "P2", "Q2-salts-b-contradiction",
        "salts() warns 'b ... 셈에 넣지 않는다' while actually computing and outputting 'b' in both functional dicts",
        "EXPLOITED" if ok else "BLOCKED",
        f"salts output={sr['na2_pf6']}",
    )

    # ── P17: Signed Löwdin spin cancellation (single-metal negative spin AND two-metal Na2PF6 cancellation) ──
    # Single metal: Na0 = -0.55, C2 = +1.55 (total = +1.00)
    sp_neg = [-0.55, 0.0, 1.55] + [0.0] * 8
    sh_b = R.shape(E_ec, M.tied("b"), sp_neg)
    st_b, w_b = R.state_of(E_ec, {"kind": "b", "bond": None, "mult": 2}, sh_b, [50.0] * 3)
    tt = M.tied("t")
    v34 = [tt[3][1][q] - tt[4][1][q] for q in range(3)]
    good_vec = [[0.0, 0.0, 0.0]] * 11
    good_vec[3] = [c * 0.5 for c in v34]
    good_vec[4] = [-c * 0.5 for c in v34]
    fit_neg_bad, _ = M.fit(E_ec, "t:e1", tt, sp_neg, good_vec, ref_g)
    # Multi-metal na2_pf6: Na0=+0.65, Na1=-0.60, P=+0.95 -> metal sum = +0.05 < 0.5, mol = +0.95 >= 0.8
    na2_s = json.load(open(os.path.join(REPO, "db/inputs/sib_reduction_2026_12_30/SET.json")))["species"]
    na2_sp = next(s for s in na2_s if s["name"] == "na2_pf6")
    na2_atoms = R.read_xyz(os.path.join(REPO, "db/inputs/sib_reduction_2026_12_30/starts/na2_pf6__p1.xyz"))
    sp_na2 = [0.65, -0.60, 0.95, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    sh_na2 = R.shape(na2_sp, na2_atoms, sp_na2)
    st_na2, _ = R.state_of(na2_sp, {"kind": "b", "bond": None, "mult": 2}, sh_na2, [50.0] * 3)
    ok = (st_b == "b") and (fit_neg_bad == []) and (st_na2 == "b") and abs(sh_na2["금속_스핀"] - 0.05) < 1e-9
    rec(
        "P17", "P0", "Q6-signed-spin-cancel",
        "Signed sum(spin) allows Na=-0.55/mol=+1.55 and na2_pf6 Na0=+0.65/Na1=-0.60 (sum=+0.05) to pass as clean 'b'/'t'",
        "EXPLOITED" if ok else "BLOCKED",
        f"na_ec (Na=-0.55, C=+1.55): state_of={st_b}, fit_t_bad={fit_neg_bad}; "
        f"na2_pf6 (Na0=+0.65, Na1=-0.60, P=+0.95): metal_spin={sh_na2['금속_스핀']:.2f}, mol_spin={sh_na2['분자_스핀']:.2f}, state_of={st_na2}",
    )

    # ── P18b: x4_hf completely unchecked in cc() ──
    T_x4 = M.fake_table(-0.30, name="na_ec")
    T_x4["b"][0]["x4_hf"] = +0.50  # wildly different QZ HF electronic state (+13.6 eV!)
    T_x4["b"][0]["x4"] = +0.50     # keeping correlation unchanged so total jumps by +13.6 eV
    e_cc, w_cc = M.cc(T_x4["b"][0])
    e_base, _ = M.cc(M.fake_table(-0.30, name="na_ec")["b"][0])
    ok = (w_cc is None) and abs((e_cc - e_base) - 0.50) < 1e-9
    rec(
        "P18b", "P0", "Q6-x4-hf-unchecked",
        "cc() checks |x3_hf - c3_hf| and |c3_hf - c3t_hf| <= 2e-4 Eh, but NEVER checks x4_hf (wrong QZ state passes silently)",
        "EXPLOITED" if ok else "BLOCKED",
        f"Shifted x4_hf by +0.50 Eh (+13.6 eV) -> cc() err={w_cc}, ΔE_cc={(e_cc - e_base)*EV:+.3f} eV",
    )

    # ── P27: Second-step TS (another table bond ALREADY broken at 3.0 Å) passes state_of() and fit() ──
    tt2 = copy.deepcopy(tt)
    # Stretch e1 (O3-C4) to 3.0 Å while keeping c1 (C2-O3) vibrating as top mode
    # Actually move C4, C5, O6, Hs? Simpler: stretch e1 by moving C4 away from O3 (keeping C4-C5 within graph? No, move whole C4-C5-H4 block or stretch e1 in a clean way):
    # Wait: in EC ring, C4-C5 is NOT in s["bonds"], so move O3? No, just check with linear EMC or move O3-C2-O1-Na?
    # Let's stretch e1 AND keep C4-C5 intact by moving C4, C5, H7, H8, H9, H10 together away from O3 & O6 (stretches e1 & e2, both are in s["bonds"]!)
    for idx in (4, 5, 7, 8, 9, 10):
        tt2[idx] = (tt2[idx][0], [tt2[idx][1][0], tt2[idx][1][1], tt2[idx][1][2] + 1.8])
    v23 = [tt2[2][1][q] - tt2[3][1][q] for q in range(3)]
    vec_c1 = [[0.0, 0.0, 0.0]] * 11
    vec_c1[2] = [c * 0.5 for c in v23]
    vec_c1[3] = [-c * 0.5 for c in v23]
    sh_t2 = R.shape(E_ec, tt2, [0.0, 0.0, 1.0] + [0.0] * 8)
    st_t2, _ = R.state_of(E_ec, {"kind": "t", "bond": "c1", "mult": 2}, sh_t2, [-400.0] + [50.0] * 32, vec_c1, tt2)
    bad_t2, note_t2 = M.fit(E_ec, st_t2, tt2, [0.0, 0.0, 1.0] + [0.0] * 8, vec_c1, ref_g)
    ok = (st_t2 == "t:c1") and (bad_t2 == []) and ("e1" in sh_t2["끊김"])
    rec(
        "P27", "P1", "Item8-second-step-TS",
        "TS where other table bonds (e1, e2) are ALREADY broken (>3.0 Å) passes state_of() and fit() as valid first-cleavage t:c1",
        "EXPLOITED" if ok else "BLOCKED",
        f"sh['끊김']={sh_t2['끊김']}, state_of={st_t2}, fit bad={bad_t2}, fit note={note_t2}",
    )


def run_e2e_probes():
    T = tempfile.mkdtemp(prefix="hg_probe2_", dir=_OUT_DIR)
    keep_env = dict(os.environ)
    keep_led = Z.LEDGER
    try:
        w, P0, extra, D = build_e2e_world(T)
        (S1, W1), (S2, W2) = P0
        V1, V2 = extra
        all_dirs = [W1, W2, V1, V2]

        # Baseline sanity
        base_pool = M.Pool(P0, extra)
        base_X = M.analyse(base_pool)
        assert base_X["막는_까닭"] == [], f"Baseline failed: {base_X['막는_까닭']}"
        assert base_X["짝"]["na_ec ↔ na_fec"]["전자를_받는_전위"]["판정"] == "뒤가 높다"

        # ── P11: Reverse set order [(S2, W2), (S1, W1)] silently drops cc=True on na_fec and na_emc! ──
        rev_pool = M.Pool([(S2, W2), (S1, W1)], extra)
        rev_X = M.analyse(rev_pool)
        # Also test on REAL sealed SET.json files in repo (without running anything, just Pool.sp)
        real_s1 = os.path.join(REPO, "db/inputs/sib_reduction_2026_12_30")
        real_s2 = os.path.join(REPO, "db/inputs/sib_reduction_more_2026_12_31")
        real_fwd = M.Pool([(real_s1, W1), (real_s2, W2)])
        real_rev = M.Pool([(real_s2, W2), (real_s1, W1)])
        cc_fwd = sorted(n for n, s in real_fwd.sp.items() if s.get("cc"))
        cc_rev = sorted(n for n, s in real_rev.sp.items() if s.get("cc"))
        ok = (cc_fwd == ["na_ec", "na_emc", "na_fec"]) and (cc_rev == ["na_ec"]) and (rev_X["대조"]["기준 계산"]["방법"]["v"]["ok"] is None)
        rec(
            "P11", "P0", "Q2-set-order-bug",
            "Passing sealed sets as (more, base) instead of (base, more) silently drops cc=True on na_fec & na_emc (missing REF jobs in need/build & breaking G2)",
            "EXPLOITED" if ok else "BLOCKED",
            f"Real repo SET.json cc species: forward={cc_fwd}, reversed={cc_rev}; "
            f"reversed G2 v={rev_X['대조']['기준 계산']['방법']['v']['ok']} (pairs={len(rev_X['대조']['기준 계산']['방법']['v']['짝'])})",
        )

        # ── P9: top() skips incomplete TS conformer (missing/scf v) -> G2 passes on WRONG TS -> unlocks other pairs! ──
        # Add a second conformer of na_ec t:c1 within 1 kcal/mol whose .v failed with scf (SOFT),
        # while t:e1 is complete and higher energy!
        T9 = os.path.join(T, "p9")
        os.makedirs(T9)
        # Copy W1, W2, V1, V2 and S1, S2; in S1 add na_ec__t3_c1 (same geom as t2_c1, +0.2 kcal/mol)
        S1_9, W1_9, W2_9, V1_9, V2_9 = [os.path.join(T9, x) for x in ("s1", "w1", "w2", "v1", "v2")]
        for src, dst in ((S1, S1_9), (W1, W1_9), (W2, W2_9), (V1, V1_9), (V2, V2_9)):
            shutil.copytree(src, dst)
        # Add na_ec__t3_c1 to S1_9
        doc9 = json.load(open(os.path.join(S1_9, "SET.json"), encoding="utf-8"))
        t2_entry = next(x for x in doc9["starts"] if x["id"] == "na_ec__t2_c1")
        t3_entry = {**t2_entry, "id": "na_ec__t3_c1"}
        doc9["starts"].append(t3_entry)
        shutil.copy(os.path.join(S1_9, "starts", "na_ec__t2_c1.xyz"), os.path.join(S1_9, "starts", "na_ec__t3_c1.xyz"))
        R.dump(os.path.join(S1_9, "SET.json"), doc9)
        R.seal(S1_9)
        # Copy na_ec__t2_c1.t -> na_ec__t3_c1.t (identical energy, within 1 kcal/mol), fixing # name in inp/out
        for ext in ("t", "v", "m"):
            src_d = os.path.join(W1_9, f"na_ec__t2_c1.{ext}")
            dst_d = os.path.join(W1_9, f"na_ec__t3_c1.{ext}")
            shutil.copytree(src_d, dst_d)
            for fn in os.listdir(dst_d):
                new_fn = fn.replace("na_ec__t2_c1", "na_ec__t3_c1")
                os.rename(os.path.join(dst_d, fn), os.path.join(dst_d, new_fn))
            for suf in (".inp", ".out", "_final.xyz"):
                fp = os.path.join(dst_d, f"na_ec__t3_c1.{ext}{suf}")
                if os.path.exists(fp):
                    txt = open(fp, encoding="utf-8").read().replace("na_ec__t2_c1", "na_ec__t3_c1")
                    open(fp, "w", encoding="utf-8").write(txt)
            rp = os.path.join(dst_d, "receipt.json")
            rj = json.load(open(rp, encoding="utf-8"))
            rj["job"] = f"na_ec__t3_c1.{ext}"
            rj["out_sha256"] = R.sha(os.path.join(dst_d, f"na_ec__t3_c1.{ext}.out"))
            R.dump(rp, rj)
        # Now make na_ec__t3_c1.v fail with SCF NOT CONVERGED (SOFT!), AND give na_ec__t1_e1 full REF jobs (c3, c3t, x3, x4, vg, mg)
        # Copy REF jobs from na_ec__t2_c1 to na_ec__t1_e1 (matching t1_e1's geometry!)
        # Actually, easier: run fake_red for na_ec__t1_e1's REF jobs by putting them in V1_9? Even simpler:
        # Make na_ec__t3_c1.v fail with scf:
        t3v_d = os.path.join(W1_9, "na_ec__t3_c1.v")
        t3v_out = os.path.join(t3v_d, "na_ec__t3_c1.v.out")
        txt = open(t3v_out, encoding="utf-8").read()
        txt = txt.replace("****ORCA TERMINATED NORMALLY****", "SCF NOT CONVERGED AFTER 300 CYCLES\nORCA finished by error termination in LEANSCF")
        open(t3v_out, "w", encoding="utf-8").write(txt)
        rj = json.load(open(os.path.join(t3v_d, "receipt.json")))
        rj.update(state="failed", code="scf", rc=55, out_sha256=R.sha(t3v_out))
        R.dump(os.path.join(t3v_d, "receipt.json"), rj)
        # Now run Pool.need on S1_9: see what it schedules for na_ec!
        p9 = M.Pool([(S1_9, W1_9), (S2, W2_9)], [V1_9, V2_9])
        need9 = [(x["id"], lv) for x, lv in p9.need(p9.sp["na_ec"])]
        # Build and run the needed list into V3_9!
        D9 = os.path.join(T9, "list9")
        V3_9 = os.path.join(T9, "v3")
        M.build(p9, D9)
        T_E2E.quiet(lambda: w.list(D9, V3_9), T9)
        # Now run analyse()!
        p9_after = M.Pool([(S1_9, W1_9), (S2, W2_9)], [V1_9, V2_9, V3_9])
        X9 = M.analyse(p9_after)
        # Check: na_ec__t2_c1 (lower by 0.17 eV!) was skipped because t3_c1.v failed scf!
        # So need9 pushed/reffed t1_e1, G2 PASSED using t1_e1, and na_fec <-> na_emc emitted an order!
        ok = (
            ("na_ec__t1_e1", "c3t") in need9
            and X9["대조"]["기준 계산"]["방법"]["v"]["ok"] is True
            and X9["종"]["na_ec"]["모자람"] == ["한 점이 모자라다"]
            and X9["짝"]["na_fec ↔ na_emc"]["전자를_받는_전위"]["판정"] == "앞이 높다"
        )
        rec(
            "P9", "P0", "Q2-top-skips-incomplete-TS",
            "top()/tops() silently skip TS bond whose 2nd conformer failed v (scf): need() refs wrong TS t1_e1, G2 PASSES on wrong TS, and other pairs emit orders!",
            "EXPLOITED" if ok else "BLOCKED",
            f"na_ec need() scheduled REF on t1_e1: {sorted(lv for i, lv in need9 if i=='na_ec__t1_e1')}; "
            f"after running list: na_ec 모자람={X9['종']['na_ec']['모자람']}, G2 v ok={X9['대조']['기준 계산']['방법']['v']['ok']}, "
            f"na_fec<->na_emc E1 verdict={X9['짝']['na_fec ↔ na_emc']['전자를_받는_전위']['판정']}",
        )

        # ── P10a/b/c/d: Push (Item 5) Pool.end() bypass suite ──
        fp_job = "na_ec__t2_c1.fp"
        fm_job = "na_ec__t2_c1.fm"
        fp_dir = find_job_dir([V1, V2], fp_job)
        fm_dir = find_job_dir([V1, V2], fm_job)

        # 10a: fp relaxes to Na0 (Na_spin=1.0, mol_spin=0.0) + broken c1
        def make_na0_spin(t):
            # Replace spin column: atom 0 (Na) -> 1.0, all others -> 0.0
            def repl(m):
                idx = int(m.group(1))
                return f"{m.group(1)} {m.group(2)}:   {m.group(3)}   {'1.000000' if idx == 0 else '0.000000'}"
            return re.sub(r"^(\s*\d+)\s+([A-Z][a-z]?)\s*:\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)$", repl, t, flags=re.M)
        undo_10a = patch_job_out(fp_dir, fp_job, make_na0_spin)
        try:
            q10a = M.Pool(P0, extra)
            x_t2 = next(x for x in q10a.starts["na_ec"] if x["id"] == "na_ec__t2_c1")
            r_fp = q10a.row(x_t2, "fp")
            lnk_10a = q10a.linked(x_t2, "t:c1")
            rec(
                "P10a", "P0", "Q2/Q6-push-Na0",
                "Push fp relaxing to Na⁰ (Na_spin=1.0, mol_spin=0.0) has its code='state' wiped by Pool.end() and passes as valid 'o:c1' (linked=True)",
                "EXPLOITED" if (r_fp and r_fp["ok"] and r_fp["끝"] == "o:c1" and lnk_10a is True) else "BLOCKED",
                f"fp with Na_spin=1.0/mol_spin=0.0 -> ok={r_fp and r_fp['ok']}, 끝={r_fp and r_fp.get('끝')}, linked={lnk_10a}",
            )
        finally:
            undo_10a()

        # 10b: fp explodes ALL 4 bonds + Na detached 10 Å; fm has Na detached 10 Å + C=O broken (2.5 Å) + flat carbonyl (360°)
        def make_detached_exploded_fp(t):
            # Move Na to x+10, C2-O3 broken, O3-C4 broken, C2-O6 broken, O6-C5 broken
            # Atom order for na_ec: 0:Na, 1:O(carb), 2:C(carb), 3:O, 4:C, 5:C, 6:O, 7-10:H
            bad_coords = [
                ("Na", [15.0, 0.0, 0.0]),
                ("O",  [0.0, 0.0, 0.0]),
                ("C",  [0.0, 0.0, 1.2]),
                ("O",  [3.0, 0.0, 1.2]),
                ("C",  [6.0, 0.0, 1.2]),
                ("C",  [6.0, 1.5, 1.2]),
                ("O",  [3.0, 3.0, 1.2]),
                ("H",  [6.0, 0.0, 2.3]),
                ("H",  [7.0, 0.0, 1.2]),
                ("H",  [6.0, 1.5, 2.3]),
                ("H",  [7.0, 1.5, 1.2]),
            ]
            block = "\n".join(f"  {a:<2s} {p[0]:12.6f} {p[1]:12.6f} {p[2]:12.6f}" for a, p in bad_coords)
            return re.sub(r"(CARTESIAN COORDINATES \(ANGSTROEM\)\n-+\n).*?\n\n", lambda m: m[1] + block + "\n\n", t, flags=re.S)

        def make_detached_flat_co_broken_fm(t):
            # Use planar 'p' coords (360° flat carbonyl!), detach Na by +10 Å, and break C=O (O1 moved -1.5 Å in z)!
            a = copy.deepcopy(R.ECX["p"])
            a[0] = ("Na", [a[0][1][0] + 10.0, a[0][1][1], a[0][1][2]])
            a[1] = ("O",  [a[1][1][0], a[1][1][1], a[1][1][2] - 1.5])
            block = "\n".join(f"  {e:<2s} {p[0]:12.6f} {p[1]:12.6f} {p[2]:12.6f}" for e, p in a)
            return re.sub(r"(CARTESIAN COORDINATES \(ANGSTROEM\)\n-+\n).*?\n\n", lambda m: m[1] + block + "\n\n", t, flags=re.S)

        undo_fp = patch_job_out(fp_dir, fp_job, make_detached_exploded_fp)
        undo_fm = patch_job_out(fm_dir, fm_job, make_detached_flat_co_broken_fm)
        try:
            q10b = M.Pool(P0, extra)
            x_t2 = next(x for x in q10b.starts["na_ec"] if x["id"] == "na_ec__t2_c1")
            rfp, rfm = q10b.row(x_t2, "fp"), q10b.row(x_t2, "fm")
            lnk_10b = q10b.linked(x_t2, "t:c1")
            rec(
                "P10b", "P0", "Q2-push-detached-rearranged",
                "Push accepts detached Na+ (10-15 Å), exploded ring (o:c1+c2+e1+e2), broken C=O, and flat carbonyl (360°) as valid linked=True",
                "EXPLOITED" if (lnk_10b is True) else "BLOCKED",
                f"fp 끝={rfp and rfp.get('끝')}, fm 끝={rfm and rfm.get('끝')}, linked={lnk_10b}",
            )
        finally:
            undo_fp()
            undo_fm()

        # 10c: Push fp hits noopt + wrong Epsilon (80.4) + mutated echoed input (PBE0) + concatenated 2nd INPUT FILE!
        def make_corrupt_noopt_fp(t):
            t2 = t.replace("wB97X-D4", "PBE0")  # mutated echoed input!
            t2 = t2.replace("30.0000", "80.4000")  # wrong solvent!
            t2 = t2.replace("CPCM SOLVATION MODEL", "NO_SOLVENT")  # no CPCM!
            t2 = t2.replace("****ORCA TERMINATED NORMALLY****", "The optimization did not converge but reached the maximum\nORCA finished by error termination in GSTEP")
            t2 = t2 + "\nINPUT FILE\n"  # second run!
            return t2
        undo_10c = patch_job_out(fp_dir, fp_job, make_corrupt_noopt_fp)
        # Also set receipt rc=1, code="noopt"
        rec_p_10c = os.path.join(fp_dir, fp_job, "receipt.json")
        r_10c = json.load(open(rec_p_10c))
        r_10c.update(rc=1, state="failed", code="noopt")
        R.dump(rec_p_10c, r_10c)
        try:
            q10c = M.Pool(P0, extra)
            x_t2 = next(x for x in q10c.starts["na_ec"] if x["id"] == "na_ec__t2_c1")
            rfp = q10c.row(x_t2, "fp")
            lnk_10c = q10c.linked(x_t2, "t:c1")
            rec(
                "P10c", "P0", "Item8-push-skips-strict",
                "Pool.strict() returns early at line 206 for push (fp/fm), skipping echo, single-run, CPCM, and Epsilon checks (esp. on noopt)",
                "EXPLOITED" if (rfp and rfp["ok"] and lnk_10c is True) else "BLOCKED",
                f"fp with noopt + PBE0 echoed + no CPCM + Eps=80.4 + 2x INPUT FILE -> ok={rfp and rfp['ok']}, 끝={rfp and rfp.get('끝')}, linked={lnk_10c}",
            )
        finally:
            undo_10c()

        # 10d: Push fp/fm hits noopt right on the 1.30x threshold edge (1.31x vs 1.29x, barely moved from TS, never reached b or o!)
        def make_edge_coords(scale):
            def _fn(t):
                a = copy.deepcopy(M.tied("b"))
                p2, p3 = a[2][1], a[3][1]
                u = [p3[q] - p2[q] for q in range(3)]
                cur = math.hypot(*u)
                target = scale * 1.33
                a[3] = ("O", [p2[q] + u[q] * (target / cur) for q in range(3)])
                block = "\n".join(f"  {e:<2s} {p[0]:12.6f} {p[1]:12.6f} {p[2]:12.6f}" for e, p in a)
                t2 = re.sub(r"(CARTESIAN COORDINATES \(ANGSTROEM\)\n-+\n).*?\n\n", lambda m: m[1] + block + "\n\n", t, flags=re.S)
                t2 = t2.replace("****ORCA TERMINATED NORMALLY****", "The optimization did not converge but reached the maximum\nORCA finished by error termination in GSTEP")
                return t2
            return _fn
        undo_10d_fp = patch_job_out(fp_dir, fp_job, make_edge_coords(1.31))
        undo_10d_fm = patch_job_out(fm_dir, fm_job, make_edge_coords(1.29))
        for d_, j_ in ((fp_dir, fp_job), (fm_dir, fm_job)):
            rp = os.path.join(d_, j_, "receipt.json")
            rj = json.load(open(rp))
            rj.update(rc=1, state="failed", code="noopt")
            R.dump(rp, rj)
        try:
            q10d = M.Pool(P0, extra)
            x_t2 = next(x for x in q10d.starts["na_ec"] if x["id"] == "na_ec__t2_c1")
            rfp, rfm = q10d.row(x_t2, "fp"), q10d.row(x_t2, "fm")
            lnk_10d = q10d.linked(x_t2, "t:c1")
            rec(
                "P10d", "P1", "Q2-push-noopt-edge",
                "Push fp/fm hitting maxiter (noopt) just 0.027 Å apart on the 1.30x edge (1.31x vs 1.29x, never reaching b or o) passes as linked=True",
                "EXPLOITED" if (lnk_10d is True) else "BLOCKED",
                f"fp (1.31*r0=1.742 Å, noopt) 끝={rfp and rfp.get('끝')}; fm (1.29*r0=1.716 Å, noopt) 끝={rfm and rfm.get('끝')}; linked={lnk_10d}",
            )
        finally:
            undo_10d_fp(); undo_10d_fm()

        # ── P12a: wide=True flips lowest TS from c1 to e1 -> Pool.need()==[] deadlock while read holds ──
        # In base world, na_ec has t2_c1 (bar=0.45) and t1_e1 (bar=0.62).
        # Shift na_ec__t2_c1.vf UP by +0.25 eV (triggering wide=True AND making t1_e1 lower than t2_c1 in vf!)
        undo_vf = patch_job_out(
            W1, "na_ec__t2_c1.vf",
            lambda t: re.sub(r"(FINAL SINGLE POINT ENERGY\s+)(-\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + 0.25 / EV:.12f}", t),
        )
        try:
            q12a = M.Pool(P0, extra)
            # First see what need() asks for: it will ask for mf (because wide=True), NOT push on t1_e1!
            nd12a = [(x["id"], lv) for x, lv in q12a.need(q12a.sp["na_ec"])]
            # Even if we supply all mf jobs, does need() ask for fp/fm on t1_e1?
            has_e1_push = any(i == "na_ec__t1_e1" and lv in ("fp", "fm") for i, lv in nd12a)
            # Run mf jobs via build/list into a temp extra dir so only the missing push remains!
            T12 = os.path.join(T, "p12a")
            D12, V12 = os.path.join(T12, "list"), os.path.join(T12, "v")
            os.makedirs(T12)
            # Make sure fake_red gives t2_c1.mf the same +0.25 eV shift
            w.save(**{"na_ec__t2_c1.mf": {"수준": {"mf": +0.25 / EV}}})
            M.build(q12a, D12)
            T_E2E.quiet(lambda: w.list(D12, V12), T12)
            w.save()
            q12a2 = M.Pool(P0, [*extra, V12])
            nd12a2 = q12a2.need(q12a2.sp["na_ec"])
            X12a = M.analyse(q12a2)
            na_ec_miss = X12a["종"]["na_ec"]["모자람"]
            ok = (nd12a2 == []) and any("잇는지 안 봤다" in m and "e1" in m for m in na_ec_miss)
            rec(
                "P12a", "P0", "Q2-wide-TS-deadlock",
                "When 온전한_기저=True flips lowest TS from c1 to e1, need() returns [] (uses core-only v/m) while read permanently holds on unpushed e1",
                "EXPLOITED" if ok else "BLOCKED",
                f"need() after running all requested mf jobs={nd12a2}, yet analyse()['종']['na_ec']['모자람']={na_ec_miss}",
            )
        finally:
            undo_vf()

        # ── P13: Stage-1 conformer b1 has v=ok, m=state; conformer b2 already has v=ok, m=ok (within 1 kcal/mol) -> need/tabulate deadlock ──
        T13 = os.path.join(T, "p13")
        os.makedirs(T13)
        W1_13 = os.path.join(T13, "w1")
        shutil.copytree(W1, W1_13)
        # Shift b2.g E and G down by 0.19 eV so G(b2) - G(b1) = 0.01 eV < 1 kcal/mol
        dE13 = -0.19 / EV
        def shift_g(t):
            t = re.sub(r"(FINAL SINGLE POINT ENERGY\s+)(-\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + dE13:.12f}", t)
            t = re.sub(r"(Electronic energy\s+\.\.\.\s+)(-\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + dE13:.8f}", t)
            t = re.sub(r"(Total Enthalpy\s+\.\.\.\s+)(-\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + dE13:.8f}", t)
            t = re.sub(r"(Final Gibbs free energy\s+\.\.\.\s+)(-\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + dE13:.8f}", t)
            return t
        patch_job_out(W1_13, "na_ec__b2.g", shift_g)
        # Simulate Stage 1 red_orca.py having run v and m on BOTH b1 and b2 (since both are within 1 kcal/mol),
        # and v10/v65/vf/lam only on b1 (i==0 in red_orca.py), with b1.m shifting to Na0 (code="state")!
        # Run just b2.v and b2.m via red_orca Runner first, then make b1.m shift to Na0:
        T_E2E.quiet(lambda: w.run(S1, W1_13, names=("na_ec",)), T13)
        patch_job_out(W1_13, "na_ec__b1.m", make_na0_spin)
        # Now run need->build->list passes (b2 ALREADY has v and m, so need() sees bv=b1, bm=b2 and ONLY asks m10/m65 for b2!)
        p13_ex = list(extra)
        for it in (1, 2):
            q13 = M.Pool([(S1, W1_13), (S2, W2)], p13_ex)
            if not q13.need(q13.sp["na_ec"]):
                break
            di, vi = os.path.join(T13, f"list_{it}"), os.path.join(T13, f"v_{it}")
            M.build(q13, di)
            T_E2E.quiet(lambda: w.list(di, vi), T13)
            p13_ex.append(vi)
        q13_end = M.Pool([(S1, W1_13), (S2, W2)], p13_ex)
        nd13_end = q13_end.need(q13_end.sp["na_ec"])
        X13_end = M.analyse(q13_end)
        ok = (nd13_end == []) and bool(X13_end["종"]["na_ec"]["모자람"])
        rec(
            "P13", "P1", "Q2-state-asymmetry-deadlock",
            "Conformer b1 has v=ok, m=state while b2 has v=ok, m=ok (from Stage 1): need() puts v10/v65/vf/lam on b1, tabulate() drops b1 -> permanent deadlock (need=[] yet read holds)",
            "EXPLOITED" if ok else "BLOCKED",
            f"After exhausting need() passes: need(na_ec)={nd13_end}, yet na_ec 모자람={X13_end['종']['na_ec']['모자람']}",
        )

        # ── P15: TS single-point jobs NEVER check mol_spin >= 0.8 (Na=0.49, mol=0.51 passes ALL 14 TS SP levels!) ──
        def make_half_transferred_spin(t):
            def repl(m):
                idx = int(m.group(1))
                val = "0.490000" if idx == 0 else ("0.510000" if idx == 2 else "0.000000")
                return f"{m.group(1)} {m.group(2)}:   {m.group(3)}   {val}"
            return re.sub(r"^(\s*\d+)\s+([A-Z][a-z]?)\s*:\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)$", repl, t, flags=re.M)

        ts_levels = ["v", "m", "v10", "v65", "m10", "m65", "vf", "vg", "mg", "x3", "x4", "c3", "c3t"]
        undos_15 = []
        try:
            for lv in ts_levels:
                jn = f"na_ec__t2_c1.{lv}"
                fd = find_job_dir(all_dirs, jn)
                undos_15.append(patch_job_out(fd, jn, make_half_transferred_spin))
            q15 = M.Pool(P0, extra)
            x_t2 = next(x for x in q15.starts["na_ec"] if x["id"] == "na_ec__t2_c1")
            passed_lvs = [lv for lv in ts_levels if (q15.row(x_t2, lv) or {}).get("ok")]
            X15 = M.analyse(q15)
            ok = (passed_lvs == ts_levels) and (X15["막는_까닭"] == []) and (X15["종"]["na_ec"]["모자람"] == [])
            rec(
                "P15", "P0", "Q6-TS-SP-missing-mol-spin",
                "Run.read() only checks mol_spin >= 0.8 when k == 'b', NEVER for TS k == 't:*': Na=0.49/mol=0.51 passes ALL 13 TS SP levels silently!",
                "EXPLOITED" if ok else "BLOCKED",
                f"Passed {len(passed_lvs)}/{len(ts_levels)} TS SP levels ({passed_lvs}); na_ec 모자람={X15['종']['na_ec']['모자람']}, 막는_까닭={X15['막는_까닭']}",
            )
        finally:
            for u in undos_15:
                u()

        # ── P16: Wild <S^2> = 1.65 and T1 diagnostic = 0.095 silently accepted across all jobs ──
        undos_16 = []
        try:
            for jn in ("na_ec__b1.g", "na_ec__t2_c1.t", "na_ec__b1.v", "na_ec__t2_c1.m", "na_ec__b1.c3", "na_ec__b1.c3t", "na_ec__b1.x3", "na_ec__b1.x4"):
                fd = find_job_dir(all_dirs, jn)
                def inject_s2_t1(t, is_cc=jn.endswith((".c3", ".c3t"))):
                    ins = "\nExpectation value of <S**2>     :     1.650000\nIdeal value S*(S+1) for S=0.5   :     0.750000\n"
                    if is_cc:
                        ins += "T1 diagnostic                                       ...  0.095000000\n"
                    return t.replace("FINAL SINGLE POINT ENERGY", ins + "FINAL SINGLE POINT ENERGY", 1)
                undos_16.append(patch_job_out(fd, jn, inject_s2_t1))
            q16 = M.Pool(P0, extra)
            X16 = M.analyse(q16)
            ok = (X16["막는_까닭"] == []) and (X16["종"]["na_ec"]["모자람"] == []) and (X16["짝"]["na_ec ↔ na_fec"]["전자를_받는_전위"]["판정"] == "뒤가 높다")
            rec(
                "P16", "P0", "Q6-S2-T1-unchecked",
                "Severe spin contamination (<S²>=1.65 vs ideal 0.75) and multireference T1=0.095 pass ALL DFT/MP2/CCSD(T)/(T1) checks silently",
                "EXPLOITED" if ok else "BLOCKED",
                f"Injected <S²>=1.65 into 8 jobs + T1=0.095 into c3/c3t -> 막는_까닭={X16['막는_까닭']}, G2 v={X16['대조']['기준 계산']['방법']['v']['ok']}, verdict={X16['짝']['na_ec ↔ na_fec']['전자를_받는_전위']['판정']}",
            )
        finally:
            for u in undos_16:
                u()

        # ── P18a: Gas-phase ref jobs (c3, c3t, x3, x4) with NO spin block all converged to wrong Na0 state (-0.10 Eh) pass G2! ──
        undos_18a = []
        try:
            # Put ALL 3 cc molecules' b states in wrong gas-phase Na0 state (-0.10 Eh shift on c3, c3t, x3, x4 + strip spin block)
            # Wait: shift all 3 molecules by SAME -0.10 Eh (cancels in pairwise G2!) OR shift ONLY na_ec by +0.15 eV to flip a bad functional into passing!
            for mol in ("na_ec", "na_fec", "na_emc"):
                bid = "na_emc__nb1" if mol == "na_emc" else f"{mol}__b1"
                for lv in ("x3", "x4", "c3", "c3t"):
                    jn = f"{bid}.{lv}"
                    fd = find_job_dir(all_dirs, jn)
                    def strip_spin_and_shift(t):
                        t2 = re.sub(r"-+\nLOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS\n-+\n.*?Sum of atomic charges.*?\n", "", t, flags=re.S)
                        t2 = re.sub(r"(Total Energy\s+:\s+)(-\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) - 0.10:.14f}", t2)
                        t2 = re.sub(r"(FINAL SINGLE POINT ENERGY\s+)(-\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) - 0.10:.12f}", t2)
                        return t2
                    undos_18a.append(patch_job_out(fd, jn, strip_spin_and_shift))
            q18a = M.Pool(P0, extra)
            X18a = M.analyse(q18a)
            # Verify raw G2 error jumped by +2.72 eV on every molecule, yet G2 passed!
            err_ec = X18a["대조"]["기준 계산"]["방법"]["v"]["어긋남"]["na_ec b"]["(T0)"]
            ok = (X18a["대조"]["기준 계산"]["방법"]["v"]["ok"] is True) and (abs(err_ec - 2.7211386) < 1e-3)
            rec(
                "P18a", "P0", "Q6-ref-no-spin-Na0",
                "Gas-phase c3/c3t/x3/x4 without spin block all converging to wrong Na⁰ state (-2.72 eV shift, ΔHF=0) pass Run.read(), cc(), and G2 silently!",
                "EXPLOITED" if ok else "BLOCKED",
                f"Stripped Löwdin spin + shifted HF&E by -0.10 Eh (-2.721 eV) on all 3 cc b states -> G2 v ok={X18a['대조']['기준 계산']['방법']['v']['ok']}, "
                f"na_ec b raw err={err_ec:+.3f} eV (yet pairwise G2=0.000 eV!)",
            )
        finally:
            for u in undos_18a:
                u()

        # ── P18c: MOREAD vr has no MOM -> excited doublet b* (+0.30 eV, Na=0, mol=1) passes AND took() ignores vr_a echo/version/spin! ──
        T18c = os.path.join(T, "p18c")
        os.makedirs(T18c)
        W1_18 = os.path.join(T18c, "w1")
        shutil.copytree(W1, W1_18)
        # Make na_ec__b1.vf shift to Na0 -> triggers vr!
        patch_job_out(W1_18, "na_ec__b1.vf", make_na0_spin)
        p18c = M.Pool([(S1, W1_18), (S2, W2)], extra)
        D18c, V18c = os.path.join(T18c, "list18c"), os.path.join(T18c, "v18c")
        M.build(p18c, D18c)
        vr_inp = open(os.path.join(D18c, "inputs", "na_ec__b1.vr.inp")).read()
        has_mom = bool(re.search(r"\bMOM\b", vr_inp, re.I))
        # Run vr_a (with normal v energy) and vr (converging to excited doublet b*, +0.30 eV higher, still mol_spin=1.0!)
        # Note fake_red matches longest prefix, so specify na_ec__b1.vr_a explicitly to keep its energy equal to v!
        e_b1_base = -(T_E2E.E1["na_ec"] + 1.73) / EV
        w.save(**{
            "na_ec__b1.vr_a": {"E": e_b1_base, "스핀": [0.0, 0.0, 1.0] + [0.0] * 8},
            "na_ec__b1.vr": {"E": e_b1_base + 0.30 / EV, "스핀": [0.0, 0.0, 1.0] + [0.0] * 8},
        })
        T_E2E.quiet(lambda: w.list(D18c, V18c), T18c)
        w.save()
        # ALSO corrupt vr_a.out with wrong ORCA version (6.0.0), wrong echoed input (PBE0), and Na0 spin (1.0 on Na!)
        def corrupt_vr_a(t):
            t2 = t.replace("Program Version 6.1.1", "Program Version 6.0.0")
            t2 = t2.replace("wB97X-V", "PBE0")
            t2 = make_na0_spin(t2)
            return t2
        patch_job_out(V18c, "na_ec__b1.vr_a", corrupt_vr_a, rehash=False)  # don't even update receipt out_sha256!
        q18c = M.Pool([(S1, W1_18), (S2, W2)], [*extra, V18c])
        x_b1 = next(x for x in q18c.starts["na_ec"] if x["id"] == "na_ec__b1")
        r_vr = q18c.row(x_b1, "vr")
        X18c = M.analyse(q18c)
        sh_b = X18c["종"]["na_ec"]["몫"].get("b")
        ok = (not has_mom) and (r_vr is not None and r_vr["ok"]) and (sh_b is not None and abs(sh_b - 0.30) < 1e-4)
        rec(
            "P18c", "P0", "Q6-MOREAD-no-MOM-and-took-bypass",
            "vr/mr uses plain MOREAD (no MOM), silently accepting excited doublet b* (+0.30 eV); took() ignores donor vr_a's out_sha256, ORCA version, echo, and spin!",
            "EXPLOITED" if ok else "BLOCKED",
            f"MOM in vr.inp={has_mom}; corrupted vr_a (v6.0.0 + PBE0 echo + Na⁰ spin + unhashed edit) + excited b* (+0.30 eV) -> "
            f"vr ok={r_vr and r_vr['ok']}, bad={q18c.bad}, na_ec core shift={sh_b}, 온전한_기저={X18c['종']['na_ec']['온전한_기저']}",
        )

        # ── P18d: Closed-shell lam (+1, mult=1 at distorted b geom) & p (+1, mult=1) have no stability/spin/excited-state check ──
        undo_18d = patch_job_out(
            W1, "na_ec__b1.lam",
            lambda t: re.sub(r"(FINAL SINGLE POINT ENERGY\s+)(-\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + 0.04:.12f}", t),
        )
        try:
            q18d = M.Pool(P0, extra)
            X18d = M.analyse(q18d)
            dlam = X18d["종"]["na_ec"]["λ_안"] - base_X["종"]["na_ec"]["λ_안"]
            lam_inp = open(os.path.join(W1, "na_ec__b1.lam", "na_ec__b1.lam.inp")).read()
            has_stab = bool(re.search(r"STAB|BROKENSYM", lam_inp, re.I))
            ok18d = (not has_stab) and (q18d.bad == {}) and abs(dlam - 0.04 * EV) < 1e-3
            rec(
                "P18d", "P1", "Q6-closed-shell-lam-p",
                "Closed-shell lam (+1, mult=1 at bent b geom) and p have no RKS->UKS stability or excited-singlet check; excited/wrong singlet passes rc=0 and shifts λ_in (+1.09 eV)",
                "EXPLOITED" if ok18d else "BLOCKED",
                f"STAB in lam.inp={has_stab}; excited singlet lam (+0.04 Eh) -> bad={q18d.bad}, λ_안={X18d['종']['na_ec']['λ_안']:.3f} eV (Δ={dlam:+.3f} eV)",
            )
        finally:
            undo_18d()

        # ── P19: E_note '(Wavefunction not fully converged!)' silently accepted on g, t, v, m, c3 ──
        undos_19 = []
        try:
            for jn in ("na_ec__b1.g", "na_ec__t2_c1.t", "na_ec__b1.v", "na_ec__b1.m", "na_ec__b1.c3"):
                fd = find_job_dir(all_dirs, jn)
                undos_19.append(patch_job_out(
                    fd, jn,
                    lambda t: re.sub(r"(FINAL SINGLE POINT ENERGY\s+-\d+\.\d+)", r"\1  (Wavefunction not fully converged!)", t),
                ))
            q19 = M.Pool(P0, extra)
            X19 = M.analyse(q19)
            ok = (X19["막는_까닭"] == []) and (X19["종"]["na_ec"]["모자람"] == []) and (q19.bad == {})
            rec(
                "P19", "P0", "Item8-E-note-ignored",
                "Unconverged-SCF marker '(Wavefunction not fully converged!)' on FINAL SINGLE POINT ENERGY is ignored by red_orca/red_read (unlike zn_orca)",
                "EXPLOITED" if ok else "BLOCKED",
                f"Added '(Wavefunction not fully converged!)' to 5 jobs (g, t, v, m, c3) -> bad={q19.bad}, 막는_까닭={X19['막는_까닭']}, na_ec 모자람={X19['종']['na_ec']['모자람']}",
            )
        finally:
            for u in undos_19:
                u()

        # ── P20: Thermochemistry E_th mismatch (-0.05 Eh = -1.36 eV) silently corrupts dG and E1/B ──
        def shift_eth_and_g(t):
            dE = -0.05  # -1.36 eV injected into thermo block only (FINAL SINGLE POINT ENERGY untouched! keeps b1 lowest)
            t = re.sub(r"(Electronic energy\s+\.\.\.\s+)(-\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + dE:.8f}", t)
            t = re.sub(r"(Total Enthalpy\s+\.\.\.\s+)(-\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + dE:.8f}", t)
            t = re.sub(r"(Final Gibbs free energy\s+\.\.\.\s+)(-\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + dE:.8f}", t)
            return t
        undo_20 = patch_job_out(W1, "na_ec__b1.g", shift_eth_and_g)
        try:
            q20 = M.Pool(P0, extra)
            X20 = M.analyse(q20)
            e1_before = base_X["종"]["na_ec"]["E1"]["v 30"]
            e1_after = X20["종"]["na_ec"]["E1"]["v 30"]
            ok = (q20.bad == {}) and (X20["종"]["na_ec"]["모자람"] == []) and abs((e1_after - e1_before) - (0.05 * EV)) < 1e-4
            rec(
                "P20", "P0", "Item8-Eth-E-mismatch",
                "Thermochemistry 'Electronic energy' (E_th) is never compared to FINAL SINGLE POINT ENERGY (E): -0.05 Eh mismatch shifts dG & E1 by +1.361 V silently",
                "EXPLOITED" if ok else "BLOCKED",
                f"bad={q20.bad}; na_ec E1 shifted from {e1_before:+.4f} V to {e1_after:+.4f} V (Δ={e1_after - e1_before:+.4f} V)",
            )
        finally:
            undo_20()

        # ── P21: Epsilon first-match bypass, gas-phase CPCM unchecked, and G0 SMD(ACETONE) accepts CPCM(WATER) ──
        # 21a: Multiple Epsilon lines (30.0000 then 80.4000) in na_ec__b1.v
        undo_21a = patch_job_out(
            W1, "na_ec__b1.v",
            lambda t: t.replace("Epsilon function type", "Epsilon                                         ...      80.4000\n  Epsilon function type"),
        )
        # 21b: CPCM SOLVATION MODEL + Epsilon 80.4 in gas-phase na_ec__b1.vg and na_ec__b1.c3
        solv_blk = "--------------------\nCPCM SOLVATION MODEL\n--------------------\nCPCM parameters:\n  Epsilon                                         ...      80.4000\n"
        undo_21b1 = patch_job_out(W1, "na_ec__b1.vg", lambda t: t.replace("SCF ITERATIONS", solv_blk + "SCF ITERATIONS", 1))
        undo_21b2 = patch_job_out(W1, "na_ec__b1.c3", lambda t: t.replace("SCF ITERATIONS", solv_blk + "SCF ITERATIONS", 1))
        # 21c: G0 g0_fec__z1.z has CPCM Epsilon 80.4 (water) and NO SMD-CDS
        undo_21c = patch_job_out(W1, "g0_fec__z1.z", lambda t: t.replace("20.4900", "80.4000"))
        try:
            q21 = M.Pool(P0, extra)
            X21 = M.analyse(q21)
            ok = (q21.bad == {}) and (X21["막는_까닭"] == []) and (X21["대조"]["기준 분자"]["ok"] is True)
            rec(
                "P21", "P0", "Item8-solvent-epsilon",
                "Epsilon uses re.search (1st match, ignoring trailing 80.4); gas-phase vg/c3 accept CPCM; G0 SMD(ACETONE) accepts CPCM water (80.4) with no SMD-CDS",
                "EXPLOITED" if ok else "BLOCKED",
                f"All 3 solvent corruptions active simultaneously -> bad={q21.bad}, 막는_까닭={X21['막는_까닭']}, G0 ok={X21['대조']['기준 분자']['ok']}",
            )
        finally:
            undo_21a(); undo_21b1(); undo_21b2(); undo_21c()

        # ── P22: Appending spoofed LOEWDIN + THERMOCHEMISTRY + Total Energy AFTER 'ORCA TERMINATED NORMALLY' bypasses single-run check! ──
        def append_post_termination_g(t):
            # Spoof Gibbs free energy -0.10 Eh lower AFTER ****ORCA TERMINATED NORMALLY**** (keeps b1 lowest!)
            mG = re.search(r"Final Gibbs free energy\s+\.\.\.\s+(-\d+\.\d+)", t)
            newG = float(mG[1]) - 0.10
            spoof = (
                "\n--------------------------\nTHERMOCHEMISTRY AT 298.15K\n--------------------------\n"
                "Quasi RRHO          ...     True\n"
                f"Final Gibbs free energy         ... {newG:14.8f} Eh\n"
            )
            return t + spoof
        def append_post_termination_hf(t):
            mH = re.search(r"^Total Energy\s+:\s+(-\d+\.\d+)\s+Eh", t, re.M)
            newH = float(mH[1]) - 0.05  # hijack E_hf!
            return t + f"\nTotal Energy       :  {newH:24.14f} Eh            -1000.00000 eV\n"
        undo_22g = patch_job_out(W1, "na_ec__b1.g", append_post_termination_g)
        undo_22c = patch_job_out(W1, "na_ec__b1.x4", append_post_termination_hf)
        try:
            q22 = M.Pool(P0, extra)
            X22 = M.analyse(q22)
            e1_before = base_X["종"]["na_ec"]["E1"]["v 30"]
            e1_after = X22["종"]["na_ec"]["E1"]["v 30"]
            ok = (q22.bad == {}) and abs((e1_after - e1_before) - (0.10 * EV)) < 1e-4
            rec(
                "P22", "P0", "Item8-post-termination-append",
                "Blocks appended after '****ORCA TERMINATED NORMALLY****' (without INPUT FILE or FINAL SINGLE POINT ENERGY) bypass single-run check and hijack G, dG, E_hf, spin",
                "EXPLOITED" if ok else "BLOCKED",
                f"Appended spoofed THERMOCHEMISTRY (-0.10 Eh) to b1.g and Total Energy to b1.x4 -> bad={q22.bad}, "
                f"na_ec E1 hijacked {e1_before:+.4f} -> {e1_after:+.4f} V (Δ={e1_after - e1_before:+.4f} V)",
            )
        finally:
            undo_22g(); undo_22c()

        # ── P23: Element swap in _final.xyz bypasses geom_ok() and geom(), propagating swapped elements into build() SP inputs! ──
        T23 = os.path.join(T, "p23")
        os.makedirs(T23)
        W1_23 = os.path.join(T23, "w1")
        shutil.copytree(W1, W1_23)
        # Swap element symbols of atom 0 (Na) and atom 1 (O) in na_ec__b1.g_final.xyz (coordinates IDENTICAL!)
        fxyz = os.path.join(W1_23, "na_ec__b1.g", "na_ec__b1.g_final.xyz")
        lines = open(fxyz, encoding="ascii").read().splitlines()
        assert lines[2].startswith("Na") and lines[3].startswith("O ")
        lines[2] = "O " + lines[2][2:]
        lines[3] = "Na" + lines[3][2:]
        open(fxyz, "w", encoding="ascii").write("\n".join(lines) + "\n")
        # Remove na_ec__b1.v so build() generates na_ec__b1.v.inp from Pool.geom()!
        shutil.rmtree(os.path.join(W1_23, "na_ec__b1.v"))
        q23 = M.Pool([(S1, W1_23), (S2, W2)], extra)
        x_b1_23 = next(x for x in q23.starts["na_ec"] if x["id"] == "na_ec__b1")
        r_g23 = q23.row(x_b1_23, "g")  # calls geom_ok()!
        _, inp_v23 = q23.text(x_b1_23, "v")
        after_xyz = inp_v23.split("* xyz", 1)[1].splitlines()[1:]
        xyz_lines = [ln.strip() for ln in after_xyz if ln.strip() and not ln.strip().startswith("*")]
        ok = (r_g23 is not None and r_g23["ok"]) and xyz_lines[0].startswith("O ") and xyz_lines[1].startswith("Na ")
        rec(
            "P23", "P0", "Item8-final-xyz-element-swap",
            "geom_ok() and geom() only compare (x,y,z) distances, NEVER element symbols: swapping Na<->O in _final.xyz passes geom_ok() and corrupts downstream SP inputs!",
            "EXPLOITED" if ok else "BLOCKED",
            f"b1.g with Na<->O swapped in _final.xyz -> row ok={r_g23 and r_g23['ok']}, bad={q23.bad}; generated b1.v.inp first 2 atoms: {xyz_lines[:2]}",
        )

        # ── P24: Closed-shell NumFreq (p1.gn, mult=1) missing STATIONARY POINT marker falls back to displaced geometry E_last (+7 Eh)! ──
        T24 = os.path.join(T, "p24")
        os.makedirs(T24)
        W1_24 = os.path.join(T24, "w1")
        shutil.copytree(W1, W1_24)
        # Convert na_ec__p1.g to cpscf failure and run na_ec__p1.gn via fake_red!
        w.save(**{"na_ec__p1.g": {"모드": "cpscf"}})
        shutil.rmtree(os.path.join(W1_24, "na_ec__p1.g"))
        T_E2E.quiet(lambda: w.run(S1, W1_24, names=("na_ec",)), T24)
        w.save()
        assert os.path.isdir(os.path.join(W1_24, "na_ec__p1.gn"))
        # Now delete the STATIONARY POINT banner from na_ec__p1.gn.out!
        patch_job_out(W1_24, "na_ec__p1.gn", lambda t: t.replace("FINAL ENERGY EVALUATION AT THE STATIONARY POINT", "STATIONARY BANNER REMOVED"))
        q24 = M.Pool([(S1, W1_24), (S2, W2)], extra)
        x_p1_24 = next(x for x in q24.starts["na_ec"] if x["id"] == "na_ec__p1")
        r_p1_gn = q24.row(x_p1_24, "gn")
        r_p1_orig = base_pool.row(next(x for x in base_pool.starts["na_ec"] if x["id"] == "na_ec__p1"), "g")
        ok = (r_p1_gn is not None and r_p1_gn["ok"]) and abs((r_p1_gn["E"] - r_p1_orig["E"]) - 7.0) < 1e-4
        rec(
            "P24", "P1", "Item8-numfreq-displaced-fallback",
            "Closed-shell NumFreq (gn/zn, mult=1) missing STATIONARY POINT banner silently falls back to displaced-geometry E_last (+7 Eh) and corrupts dG by -190.5 eV!",
            "EXPLOITED" if ok else "BLOCKED",
            f"p1.gn ok={r_p1_gn and r_p1_gn['ok']}, E shift={r_p1_gn['E'] - r_p1_orig['E']:+.3f} Eh, dG shift={(r_p1_gn['dG'] - r_p1_orig['dG'])*EV:+.2f} eV",
        )

        # ── P25: Missing out_sha256 in receipt.json disables tamper check completely ──
        # Shift b1.v by -0.001 Eh (-0.0272 eV < 0.05 eV core threshold, so it stays in core-only mode and directly shifts E1!)
        undo_25 = patch_job_out(
            W1, "na_ec__b1.v",
            lambda t: re.sub(r"(FINAL SINGLE POINT ENERGY\s+)(-\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) - 0.001:.12f}", t),
            drop_sha=True,
        )
        try:
            q25 = M.Pool(P0, extra)
            X25 = M.analyse(q25)
            dE25 = X25["종"]["na_ec"]["E1"]["v 30"] - base_X["종"]["na_ec"]["E1"]["v 30"]
            ok = (q25.bad == {}) and abs(dE25 - 0.001 * EV) < 1e-4
            rec(
                "P25", "P1", "Item8-missing-out-sha256",
                "Deleting 'out_sha256' from receipt.json disables output tamper detection (if rec.get('out_sha256') silently skips check)",
                "EXPLOITED" if ok else "BLOCKED",
                f"Edited b1.v energy by -0.001 Eh and popped out_sha256 -> bad={q25.bad}, E1 shifted by {dE25:+.4f} V",
            )
        finally:
            undo_25()

        # ── P26: Conflicting duplicate job across two --extra folders silently picks first folder ──
        m10_job = "na_ec__b1.m10"
        m10_dir = find_job_dir([V1, V2], m10_job)
        V_dup = os.path.join(T, "v_dup")
        shutil.copytree(m10_dir, V_dup)
        patch_job_out(
            V_dup, m10_job,
            lambda t: re.sub(r"(FINAL SINGLE POINT ENERGY\s+)(-\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) - 0.05:.12f}", t),
        )
        q26_a = M.Pool(P0, [V1, V2, V_dup])
        q26_b = M.Pool(P0, [V_dup, V1, V2])
        e_a = M.analyse(q26_a)["종"]["na_ec"]["E1"]["m 10"]
        e_b = M.analyse(q26_b)["종"]["na_ec"]["E1"]["m 10"]
        ok = abs((e_b - e_a) - 0.05 * EV) < 1e-4
        rec(
            "P26", "P1", "Item8-extra-duplicate-conflict",
            "Pool accepts conflicting duplicate jobs across --extra folders without refusal, silently returning whichever folder came first",
            "EXPLOITED" if ok else "BLOCKED",
            f"order [V1,V2,V_dup] m10 E1={e_a:+.4f} V vs [V_dup,V1,V2] m10 E1={e_b:+.4f} V (Δ={e_b - e_a:+.4f} V, no Refuse!)",
        )

        # ── P28: Unhandled crashes (truncated NORMAL MODES in t -> uncaught Refuse; missing _final.xyz -> FileNotFoundError) ──
        undo_28a = patch_job_out(W1, "na_ec__t2_c1.t", lambda t: re.sub(r"NORMAL MODES.*?(?=THERMOCHEMISTRY)", "NORMAL MODES\n", t, flags=re.S))
        err_28a = None
        try:
            M.analyse(M.Pool(P0, extra))
        except Exception as e:
            err_28a = f"{type(e).__name__}: {e}"
        finally:
            undo_28a()

        fxyz28 = os.path.join(W1, "na_ec__b1.g", "na_ec__b1.g_final.xyz")
        bak28 = open(fxyz28).read()
        os.remove(fxyz28)
        err_28b = None
        try:
            M.analyse(M.Pool(P0, extra))
        except Exception as e:
            err_28b = f"{type(e).__name__}: {e}"
        finally:
            open(fxyz28, "w").write(bak28)
        rec(
            "P28", "P2", "Item8-unhandled-exceptions",
            "Truncated NORMAL MODES in TS raises uncaught Refuse inside Run.read(); missing _final.xyz raises uncaught FileNotFoundError inside geom_ok()",
            "EXPLOITED" if (err_28a and "FileNotFoundError" in (err_28b or "")) else "BLOCKED",
            f"truncated NORMAL MODES -> {err_28a}; missing _final.xyz -> {err_28b}",
        )

        # ── P29: red_list.py status() and resume misclassify accepted push noopt as '못 낸 것' (failed) ──
        T29 = os.path.join(T, "p29")
        os.makedirs(T29)
        small29 = os.path.join(T29, "small")
        os.makedirs(os.path.join(small29, "inputs"))
        d_list = json.load(open(os.path.join(D, "LIST.json"), encoding="utf-8"))
        fp_j = next(j for j in d_list["jobs"] if j["lev"] == "fp")
        shutil.copy(os.path.join(D, "inputs", fp_j["name"] + ".inp"), os.path.join(small29, "inputs"))
        R.dump(os.path.join(small29, "LIST.json"), {**d_list, "jobs": [fp_j]})
        F29 = ["LIST.json", f"inputs/{fp_j['name']}.inp"]
        open(os.path.join(small29, "SHA256SUMS"), "w").write("".join(f"{R.sha(os.path.join(small29, f))}  {f}\n" for f in F29))
        W29 = os.path.join(T29, "w29")
        w.save(**{fp_j["name"]: {"모드": "noopt"}})
        T_E2E.quiet(lambda: w.list(small29, W29), T29)
        w.save()
        end1 = open(os.path.join(W29, "END.txt"), encoding="utf-8").read().strip()
        st1 = L.status(small29, W29)
        # Re-run (resume) without --retry: END.txt now falsely lists the accepted noopt fp job as '못 낸 것 1'!
        T_E2E.quiet(lambda: w.list(small29, W29), T29)
        end2 = open(os.path.join(W29, "END.txt"), encoding="utf-8").read().strip()
        ok29 = ("못 낸 것" not in end1) and ("못 낸 것 1" in st1) and ("못 낸 것 1" in end2)
        rec(
            "P29", "P2", "red_list-noopt-resume",
            "red_list.py writes state='failed' for accepted push noopt; status() and resumed END.txt contradict initial END.txt by reporting it as '못 낸 것 1'",
            "EXPLOITED" if ok29 else "BLOCKED",
            f"run1 END.txt={end1!r}; status() has '못 낸 것 1'={'못 낸 것 1' in st1}; resume END.txt={end2!r}",
        )

        # ═══════════════════════════════════════════════════════════════════════
        # GROUP 4: CONTROL PROBES — VERIFYING ATTACKS THAT red_read.py BLOCKS!
        # ═══════════════════════════════════════════════════════════════════════
        sp_u, z_u = std_species()

        # B1: Salt cannot enter pairs or words
        sp_with_salt = {**sp_u, "na2_pf6": {"name": "na2_pf6", "cation": "Na", "carbonyl": None, "bonds": {"f1": [2, 3, 1.6]}, "same": {}, "core": True}}
        t_with_salt = {**std_tabs(sp_u), "na2_pf6": M.fake_table(-0.90, B={"f1": 0.1}, name="na2_pf6")}
        V_salt = M.verdicts(sp_with_salt, t_with_salt, z_u)
        salt_in_pairs = any("pf6" in k for k in V_salt["짝"])
        rec("B1", "CONTROL", "Blocked-defenses", "Salt species (na2_pf6) excluded from pairs", "BLOCKED" if not salt_in_pairs else "EXPLOITED",
            f"pairs={list(V_salt['짝'])}")

        # B2: G0 fail blocks all orders
        z_bad = {**z_u, "fec": {0: 0.0, -1: -(R.RULE["g0"]["fec"] + 0.09 + R.RULE["g0_ref"]) / EV}}
        V_g0 = M.verdicts(sp_u, std_tabs(sp_u), z_bad)
        all_hold_g0 = all(v[q]["판정"] == "보류" for v in V_g0["짝"].values() for q in v)
        rec("B2", "CONTROL", "Blocked-defenses", "G0 failure (+0.09 V) blocks all pair orders", "BLOCKED" if all_hold_g0 else "EXPLOITED",
            f"막는_까닭={V_g0['막는_까닭']}")

        # B3: Single functional failing G2 blocks ALL orders (does NOT emit order from surviving functional)
        t_g2_one = std_tabs(sp_u)
        for d in t_g2_one["na_fec"]["b"]:
            d["mg"] += 0.12 / EV  # only M06-2X fails G2; wB97X-V still passes!
        V_g2_one = M.verdicts(sp_u, t_g2_one, z_u)
        all_hold_g2 = (V_g2_one["대조"]["기준 계산"]["방법"]["v"]["ok"] is True
                       and V_g2_one["대조"]["기준 계산"]["방법"]["m"]["ok"] is False
                       and all(v[q]["판정"] == "보류" for v in V_g2_one["짝"].values() for q in v))
        rec("B3", "CONTROL", "Blocked-defenses", "1 of 2 functionals failing G2 blocks all pair orders", "BLOCKED" if all_hold_g2 else "EXPLOITED",
            f"v ok={V_g2_one['대조']['기준 계산']['방법']['v']['ok']}, m ok={V_g2_one['대조']['기준 계산']['방법']['m']['ok']}, all hold={all_hold_g2}")

        # B4: G2 missing 1 of 6 pairs / missing (T1) / HF mismatch 2.1e-4 Eh blocks all orders
        t_hf = std_tabs(sp_u)
        t_hf["na_emc"]["b"][0]["c3_hf"] += 2.1e-4
        V_hf = M.verdicts(sp_u, t_hf, z_u)
        all_hold_hf = all(v[q]["판정"] == "보류" for v in V_hf["짝"].values() for q in v)
        rec("B4", "CONTROL", "Blocked-defenses", "G2 HF mismatch (2.1e-4 > 2e-4 Eh) on 1 of 6 ref states blocks all orders", "BLOCKED" if all_hold_hf else "EXPLOITED",
            f"v ok={V_hf['대조']['기준 계산']['방법']['v']['ok']}, why={V_hf['대조']['기준 계산']['방법']['v']['까닭']}")

        # B5: G3 Li+ failure blocks all Na+ pairs
        V_g3 = M.verdicts(sp_u, std_tabs(sp_u, li_fec=dict(E1=-0.50)), z_u)
        na_hold = all(v[q]["판정"] == "보류" for k, v in V_g3["짝"].items() if k.startswith("na_") for q in v)
        rec("B5", "CONTROL", "Blocked-defenses", "G3 Li+ control reversal blocks all Na+ pair orders", "BLOCKED" if na_hold else "EXPLOITED",
            f"G3={V_g3['대조']['Li⁺ 의 FEC ↔ EC']['ok']}, all Na+ pairs hold={na_hold}")

        # B6: Core-basis shift missing vf OR >0.05 without mf holds
        t_core = std_tabs(sp_u)
        t_core["na_ec"]["b"][0].pop("vf")
        V_c1 = M.verdicts(sp_u, t_core, z_u)
        c1_hold = V_c1["짝"]["na_ec ↔ na_fec"]["전자를_받는_전위"]["판정"] == "보류"
        rec("B6", "CONTROL", "Blocked-defenses", "Missing vf holds species pairs", "BLOCKED" if c1_hold else "EXPLOITED",
            f"na_ec 모자람={V_c1['종']['na_ec']['모자람']}")

        # B7: Conformer missing v/m holds numbers() (does not fall back to other conformer)
        t_c2 = M.fake_table(-0.30)
        t_c2["b"].append({k: v for k, v in t_c2["b"][0].items() if k != "m"})
        t_c2["b"][1]["id"] = "x__b2"
        n_c2 = M.numbers(sp_u["na_ec"], t_c2)
        rec("B7", "CONTROL", "Blocked-defenses", "2nd conformer missing m holds numbers() without falling back to 1st", "BLOCKED" if n_c2["모자람"] == ["한 점이 모자라다"] else "EXPLOITED",
            f"모자람={n_c2['모자람']}")

        # B8: Mutating %basis newgto or %cpcm refrac in SP .out echo is caught
        undo_b8a = patch_job_out(W1, "na_ec__b1.v", lambda t: t.replace("refrac 1.40", "refrac 1.90"))
        undo_b8b = patch_job_out(W1, "na_ec__b1.m", lambda t: t.replace("newgto Na", "newgto Li"))
        try:
            qb8 = M.Pool(P0, extra)
            xb1 = next(x for x in qb8.starts["na_ec"] if x["id"] == "na_ec__b1")
            r_a, r_b = qb8.row(xb1, "v"), qb8.row(xb1, "m")
            rec("B8", "CONTROL", "Blocked-defenses", "Echoed-input mutation of %cpcm refrac or %basis newgto on SP is caught",
                "BLOCKED" if (r_a is None and r_b is None) else "EXPLOITED",
                f"v bad={qb8.bad.get('na_ec__b1.v')}; m bad={qb8.bad.get('na_ec__b1.m')}")
        finally:
            undo_b8a(); undo_b8b()

        # B9: Coordinate drift of 0.005 Å in _final.xyz is caught by geom_ok (>2e-5 Å)
        fxyz9 = os.path.join(W1, "na_ec__b1.g", "na_ec__b1.g_final.xyz")
        bak9 = open(fxyz9).read()
        open(fxyz9, "w").write(re.sub(r"^(Na\s+)(-?\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + 0.005:.8f}", bak9, count=1, flags=re.M))
        try:
            qb9 = M.Pool(P0, extra)
            xb1 = next(x for x in qb9.starts["na_ec"] if x["id"] == "na_ec__b1")
            rg9 = qb9.row(xb1, "g")
            rec("B9", "CONTROL", "Blocked-defenses", "0.005 Å drift in _final.xyz is caught by geom_ok()",
                "BLOCKED" if (rg9 is None and "좌표가 출력" in qb9.bad.get("na_ec__b1.g", "")) else "EXPLOITED",
                f"bad={qb9.bad.get('na_ec__b1.g')}")
        finally:
            open(fxyz9, "w").write(bak9)

        # B10: Different lowest TS for v vs m -> need() pushes BOTH, and failing push drops it globally (v, m, B, score)
        # Shift na_ec__t1_e1.m down by 0.25 eV so under m, t1_e1 is lowest while under v, t2_c1 is lowest!
        undo_b10 = patch_job_out(
            W1, "na_ec__t1_e1.m",
            lambda t: re.sub(r"(FINAL SINGLE POINT ENERGY\s+)(-\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) - 0.25 / EV:.12f}", t),
        )
        try:
            qb10 = M.Pool(P0, extra)
            nd10 = {(x["id"], lv) for x, lv in qb10.need(qb10.sp["na_ec"])}
            pushes_e1 = {("na_ec__t1_e1", "fp"), ("na_ec__t1_e1", "fm")} <= nd10
            # Now make t2_c1 (v's lowest TS) fail push (fm -> o:c1) and confirm it drops from BOTH v and m tables!
            fp_txt = open(os.path.join(fp_dir, fp_job, fp_job + ".out")).read()
            fp_coords = re.search(r"CARTESIAN COORDINATES \(ANGSTROEM\)\n-+\n(.*?)\n\n", fp_txt, re.S)[1]
            undo_b10_fm = patch_job_out(
                fm_dir, fm_job,
                lambda t: re.sub(r"(CARTESIAN COORDINATES \(ANGSTROEM\)\n-+\n).*?\n\n", lambda m: m[1] + fp_coords + "\n\n", t, flags=re.S),
            )
            try:
                qb10_2 = M.Pool(P0, extra)
                tab_ec = M.tabulate(qb10_2, qb10_2.sp["na_ec"])
                dropped_both = "t:c1" not in tab_ec
            finally:
                undo_b10_fm()
            rec("B10", "CONTROL", "Blocked-defenses", "Distinct v/m lowest TSs both get pushed; failed push drops TS globally from v, m, B, and score",
                "BLOCKED" if (pushes_e1 and dropped_both) else "EXPLOITED",
                f"need() pushed m-lowest t1_e1={pushes_e1}; failed t2_c1 dropped from tabulate()={dropped_both}")
        finally:
            undo_b10()

        # B11: Tampering red_list manifest (LIST.json / inputs / SHA256SUMS) is caught by red_list.check()
        D_tam = os.path.join(T, "list_tamper")
        shutil.copytree(D, D_tam)
        j0 = json.load(open(os.path.join(D_tam, "LIST.json")))["jobs"][0]["name"]
        open(os.path.join(D_tam, "inputs", j0 + ".inp"), "a").write("# tamper\n")
        caught_b11 = None
        try:
            L.check(D_tam)
        except R.Refuse as e:
            caught_b11 = str(e)
        rec("B11", "CONTROL", "Blocked-defenses", "Tampering inputs/*.inp in sealed list manifest is caught by red_list.check()",
            "BLOCKED" if (caught_b11 and "바뀌었다" in caught_b11) else "EXPLOITED",
            f"Refuse={caught_b11}")

    finally:
        Z.LEDGER = keep_led
        os.environ.clear()
        os.environ.update(keep_env)
        shutil.rmtree(T, ignore_errors=True)


def main():
    print("=" * 80)
    print("HG-2 ADVERSARIAL RED-TEAM PROBE SUITE")
    print("=" * 80 + "\n")
    run_unit_probes()
    run_e2e_probes()
    exp = [r for r in RESULTS if r["status"] == "EXPLOITED"]
    blk = [r for r in RESULTS if r["status"] == "BLOCKED"]
    unx = [r for r in RESULTS if r["status"] == "UNEXPECTED"]
    print("=" * 80)
    print(f"SUMMARY: EXPLOITED={len(exp)} (P0={sum(r['severity']=='P0' for r in exp)}, P1={sum(r['severity']=='P1' for r in exp)}, P2={sum(r['severity']=='P2' for r in exp)}) | BLOCKED={len(blk)} | UNEXPECTED={len(unx)}")
    print("=" * 80)
    out_json = f"{_OUT_DIR}/probe_results.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(RESULTS, f, ensure_ascii=False, indent=2)
    print(f"Wrote {out_json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
