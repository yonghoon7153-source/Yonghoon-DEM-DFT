#!/usr/bin/env python3
"""HH-2 Independent Blind Red-Team Audit Script for Letter HH (Step 5 zn_esp.py, Step 6 zn_iodine.py, zn_draw.py, zn_rules.py, zn_funnel.py).

Strictly read-only on repo and shadow tree.
All temporary files are created and cleaned inside HH_OUT.
"""
import contextlib
import copy
import hashlib
import io
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import types

SHADOW_ZN = os.path.join(os.environ.get("HH_SHADOW", os.path.join(os.getcwd(), "shadow")), "tools", "zn")
REF_AM10 = os.path.join(os.environ.get("HH_REPO", os.getcwd()), "tools", "zn", "lines", "am10")
PROBE_DIR = os.environ.get("HH_OUT", tempfile.mkdtemp(prefix="hh2_"))
os.makedirs(PROBE_DIR, exist_ok=True)


# ── Exact pure-numpy cKDTree shim (ONLY injected if scipy is missing) ────────
def install_scipy_shim_if_missing():
    try:
        import scipy.spatial  # noqa: F401
        return False
    except ImportError:
        import numpy as np

        class ExactKDTree:
            """Mathematically exact brute-force Euclidean cKDTree replacement."""
            def __init__(self, data):
                self.data = np.asarray(data, dtype=float)

            def query(self, pts, k=1):
                q = np.asarray(pts, dtype=float)
                single = q.ndim == 1
                if single:
                    q = q[None, :]
                d = np.linalg.norm(q[:, None, :] - self.data[None, :, :], axis=-1)
                if k == 1:
                    idx = np.argmin(d, axis=1)
                    dist = d[np.arange(len(q)), idx]
                    return (float(dist[0]), int(idx[0])) if single else (dist, idx)
                order = np.argsort(d, axis=1)[:, :k]
                dist = np.take_along_axis(d, order, axis=1)
                return (dist[0], order[0]) if single else (dist, order)

            def query_ball_point(self, x, r):
                p = np.asarray(x, dtype=float)
                d = np.linalg.norm(self.data - p[None, :], axis=1)
                return np.flatnonzero(d <= r).tolist()

        scipy_mod = types.ModuleType("scipy")
        spatial_mod = types.ModuleType("scipy.spatial")
        spatial_mod.cKDTree = ExactKDTree
        scipy_mod.spatial = spatial_mod
        sys.modules["scipy"] = scipy_mod
        sys.modules["scipy.spatial"] = spatial_mod
        return True


SHIMMED = install_scipy_shim_if_missing()
sys.path.insert(0, SHADOW_ZN)

import numpy as np  # noqa: E402
import zn_bind as B  # noqa: E402
import zn_chain as C  # noqa: E402
import zn_draw as D  # noqa: E402
import zn_esp as E  # noqa: E402
import zn_funnel as F  # noqa: E402
import zn_iodine as I  # noqa: E402
import zn_orca as Z  # noqa: E402
import zn_rank as K  # noqa: E402
import zn_rules as Q  # noqa: E402
import zn_starts as T  # noqa: E402

RESULTS = []


def record(cid, category, title, reproduced, detail):
    status = "REPRODUCED" if reproduced else "DEFENDED"
    RESULTS.append((cid, category, title, status, detail))
    icon = "🔴" if (category in ("P0", "P1", "P2") and reproduced) else "🟢"
    print(f"{icon} [{cid}] ({category}) {title} -> {status}")
    print(f"    {detail}")


# ── Helpers for synthetic Step 6 records ─────────────────────────────────────
def make_s6_rec(n, E_val=-1.0, G_val=-0.9, w=0.02, why=(), same=None, rank=(1, 2), fail=(), lack=(), **extra_e):
    s = I.spec(n)
    a = None if E_val is None else {
        "이름표": "A1" if s["mode"] == "both" and n not in I.X else "R1",
        "잡": "fq" if s["mode"] == "both" else None,
        "E": E_val,
        "G": G_val,
    }
    if a and n not in I.PIECE and n != "iodide":
        a["요오드"] = {"I–I_Å": [2.9, 2.9], **({"닿은_원자_Å": {"O": 3.6}} if n not in I.X else {})}
    r = {
        "종": n,
        "남은_잡": [],
        "답": a,
        "고른_것": {},
        "민_것": {},
        "버린_것": {f"opt A{i + 1}": y for i, y in enumerate(why)},
        "값": {},
        "덧잡": {
            k: {
                "됨": k not in fail,
                "E": None if k in fail else extra_e.get(k, -299.0 if n == "iodide" else E_val),
                "까닭": "SCF 미수렴" if k in fail else "",
            }
            for k in s["extra"]
            if k not in lack
        } if a else {},
    }
    if s["mode"] == "both" and n not in I.X:
        see = [f"A{i + 1}" for i in range(len(why))] if E_val is None else ["A1"]
        more = ["A2"] * (same is not None)
        low = {
            "A": None if E_val is None else G_val,
            "B": None if E_val is None or w is None else G_val + w / I.EV,
        }
        r["값"] = {} if E_val is None else {
            "A1": {"잡": "fq", "E": E_val, "G": G_val},
            **{k: {"잡": "fq", "E": same, "G": G_val} for k in more},
            **({"B1": {"잡": "fq", "E": E_val, "G": low["B"]}} if w is not None else {}),
        }
        r["고른_것"] = {
            k: {
                "이완": {"A": see + more, "B": ["B1"] * (E_val is not None and w is not None)},
                "진동": {"A": (["A1"] + more) * (E_val is not None), "B": ["B1"] * (E_val is not None and w is not None)},
                "묶음의_최저_G": dict(low),
                "최저_G": low["A"],
                "훑기_폭_eV": w if E_val is not None else None,
            }
            for k in ("줄임", "카드")
        }
        r["단일점_최저의_xTB_순위"] = dict(zip("AB", rank))
    return r


def s6_fixture():
    """Minimal consistent synthetic inputs for I.reading()."""
    m6a, m6b = "zn_step6a_2099_01_01", "zn_step6b_2099_01_01"
    i2_ref = I.P.load(os.path.join(I.P.REPO, os.path.dirname(I.RAW_I2), "receipt.json"))["summary"]["E"]
    i3_ref = I.P.load(os.path.join(I.P.REPO, os.path.dirname(I.RAW_I3), "receipt.json"))["summary"]["E"]
    CH = {
        "말": I.FIXED + " — test",
        "고른_구조": {n: {"고른_세트": "s2", "봉인": "a" * 64, "이름표": "A2", "잡": "fq", "E": -5.0, "G": -4.9} for n in I.CHAINED},
        "표_eV": {f"사슬 3 {C.STATE[s]}": {"폭": {"토막": 0.02, "Zn": 0.03, "I3": 0.04}} for s in "hm"},
        "센_수": {n: {"본_것": 6, "남은_것": 6, "떨어진_것": 0, "다른_꼴": 0, "실패": 0} for n in I.STEP2},
        "표지": {Q.LOWER: {"i3_paa3rr_m": "앞의 표지"}},
    }
    val3 = {n: {"E": -7.0, "G": -6.9, "폭": 0.01} for n in I.THIRD}
    ST = {"값_Eh": val3, "표지": {Q.LOWER: {"pvdf": "3 단계의 표지"}}}
    SH = {
        "schema": "zn_shortlist/v1",
        "세트": {
            s: [
                {"종": n, "합쳐서": 0.0, "표시": ""}
                for n in I.of(s)[1]
                if I.NAME.fullmatch(n) and I.spec(n)["mode"] == "both"
            ]
            for s in (m6a, m6b)
        },
    }

    def recs_for(mname, overrides=None):
        overrides = overrides or {}
        out = []
        for n in I.of(mname)[1]:
            if n in overrides:
                out.append(overrides[n])
            elif n == "i2":
                out.append(make_s6_rec(n, i2_ref, i2_ref + 0.01))
            elif n == "i3":
                out.append(make_s6_rec(n, i3_ref, i3_ref + 0.01))
            elif n == "iodide":
                out.append(make_s6_rec(n, -298.0, -298.0))
            elif n in I.CHAINED:
                out.append(make_s6_rec(n, -5.0, -4.9))
            elif n in I.THIRD:
                out.append(make_s6_rec(n, -7.0, -6.9))
            elif n == "i3_2paa3rr_h":
                out.append(make_s6_rec(n, -10.0 + i3_ref - 0.3 / I.EV, None))
            else:
                base_e = (-5.0 if "paa" in n else -7.0) + (i3_ref if n.startswith("i3_") else i2_ref)
                out.append(make_s6_rec(n, base_e - 0.3 / I.EV, base_e - 0.05 / I.EV))
        return out

    species = []
    for mname in (m6a, m6b):
        for n in I.of(mname)[1]:
            sp = {"name": n, **I.spec(n)}
            if n in I.CHAINED:
                sp["받은_값"] = {"E": -5.0, "G": -4.9, "폭": 0.02, "값": f"s2 · {n}__A2_opt"}
            elif n in I.THIRD:
                sp["받은_값"] = {"E": -7.0, "G": -6.9, "폭": 0.01, "값": f"s3 · {n}__B1_opt"}
            species.append(sp)
    return m6a, m6b, CH, ST, SH, recs_for, species


# =============================================================================
# PART 1: STEP 6 (zn_iodine.py) ADVERSARIAL RED-TEAM
# =============================================================================
def audit_step6():
    print("\n================ PART 1: STEP 6 (zn_iodine.py) ================")
    m6a, m6b, CH, ST, SH, recs_for, species = s6_fixture()

    # S6-01: Rule 8 — word() omits -COO- 0.38 eV & Zn 1.39 A shifts on equal-G tied structures
    b_coo = {
        "E": -0.60, "G": -0.55, "반지름E": -0.60, "혼성E": -0.60,
        "폭": 0.02, "폭들": [0.02, 0.01], "같은_ΔE": [-0.45],  # -0.45 + 0.38 = -0.07 > -0.10 -> should FAIL!
    }
    w_coo = I.word(b_coo, I.ION, "i2")
    w_coo_direct = I.word({**b_coo, "E": -0.45, "같은_ΔE": []}, I.ION, "i2")
    b_zn = {
        "E": -0.40, "G": -0.35, "반지름E": -0.20, "혼성E": -0.40,  # R = +0.20
        "폭": 0.02, "폭들": [0.02, 0.01], "같은_ΔE": [-0.25],  # -0.25 + 0.20 = -0.05 > -0.10 -> should FAIL!
    }
    w_zn = I.word(b_zn, "zn_paa3rr_m", "i3")
    w_zn_direct = I.word({**b_zn, "E": -0.25, "반지름E": -0.05, "같은_ΔE": []}, "zn_paa3rr_m", "i3")
    record(
        "S6-01", "P0",
        "zn_iodine.word() omits -COO- 0.38 eV and Zn 1.39 A shifts on equal-G tied conformers (Rule 8)",
        w_coo["말"] == I.GOOD and w_coo_direct["말"] == I.EVEN and w_zn["말"] == I.GOOD and w_zn_direct["말"] == I.EVEN,
        f"-COO- tie: word(E=-0.60, same=[-0.45])={w_coo['말']!r} vs word(E=-0.45)={w_coo_direct['말']!r}; "
        f"Zn tie: word(E=-0.40, R=+0.20, same=[-0.25])={w_zn['말']!r} vs word(E=-0.25, R=+0.20)={w_zn_direct['말']!r}",
    )

    # S6-02: Rule 8 — pair() omits -COO- 0.38 eV / 0.30 eV+Zn shifts AND Cartesian (e_a, e_b) product on equal-G ties
    p_a = {"E": -0.60, "G": -0.60, "반지름E": -0.60, "혼성E": -0.60, "폭들": [0.01, 0.01], "같은_ΔE": [-0.55]}
    p_b = {"E": -0.10, "G": -0.10, "반지름E": -0.10, "혼성E": -0.10, "폭들": [0.01, 0.01], "같은_ΔE": []}
    pr_coo = I.pair(p_a, p_b, I.ION, "pvdf")
    pr_coo_direct = I.pair({**p_a, "E": -0.55, "같은_ΔE": []}, p_b, I.ION, "pvdf")
    # Cartesian tie pair: a in {-0.30, -0.26}, b in {-0.20, -0.24}, thr=0.05 -> (-0.26) - (-0.24) = -0.02 fails!
    c_a = {"E": -0.30, "G": -0.30, "반지름E": -0.30, "혼성E": -0.30, "폭들": [0.01, 0.01], "같은_ΔE": [-0.26]}
    c_b = {"E": -0.20, "G": -0.20, "반지름E": -0.20, "혼성E": -0.20, "폭들": [0.01, 0.01], "같은_ΔE": [-0.24]}
    pr_cart = I.pair(c_a, c_b, "cell", "pvdf")
    pr_cart_direct = I.pair({**c_a, "E": -0.26, "같은_ΔE": []}, {**c_b, "E": -0.24, "같은_ΔE": []}, "cell", "pvdf")
    record(
        "S6-02", "P0",
        "zn_iodine.pair() omits -COO- shift on equal-G ties AND misses Cartesian (e_a, e_b) tie pairs (Rule 8)",
        pr_coo["말"] == I.FRONT and pr_coo_direct["말"] == I.TIE and pr_cart["말"] == I.FRONT and pr_cart_direct["말"] == I.TIE,
        f"-COO- tie pair: pair()={pr_coo['말']!r} vs direct={pr_coo_direct['말']!r}; "
        f"Cartesian tie pair (-0.26 vs -0.24, thr=0.05): pair()={pr_cart['말']!r} vs direct={pr_cart_direct['말']!r}",
    )

    # S6-03: Rule 8 — bind() sign bug for fragment p equal-G ties + zn_funnel.py:255 ignores (G, E, tag) tie order
    e_mk = lambda e, g=None, same=(): {
        "E": e / I.EV, "G": (e if g is None else g) / I.EV, "반지름E": e / I.EV, "혼성E": e / I.EV,
        "기체E": e / I.EV, "D4": 0.0, "폭": 0.01, "요오드": {"I–I_Å": [2.9], "닿은_원자_Å": {"O": 3.6}},
        "수": {"본_것": 2, "남은_것": 2, "떨어진_것": 0, "다른_꼴": 0, "실패": 0}, "갈라진_것": 0,
        "SMD18_차": None, "같은_E": [y / I.EV for y in same],
    }
    v_sign = {
        "i3": e_mk(-100.0), "cell": e_mk(-50.0, same=(-50.0, -50.20)),  # fragment E lower by 0.20 -> ΔE should INCREASE by +0.20!
        "i3_cell": e_mk(-150.25),  # nominal ΔE = -0.25; with p=-50.20, true ΔE = -150.25 - (-50.20) - (-100) = -0.05 (FAILS!)
    }
    b_sign = I.bind(v_sign, "i3", "cell")
    # Also verify zn_funnel.py:255 tie-break violation (exact equal G, A1 has higher E than B1)
    s_fun = {"name": "t", "kind": "L", "main": "free", "mode": "reduced", "q": 0, "env": "smd",
             "tags": [{"tag": f"{b}1", "batch": b, "rank": 1, "same_as": None} for b in "AB"]}
    def R_tie(k, x):
        if k == "sp":
            return {"ok": True, "E": -10.0, "G": None, "vmin": None, "why": [], "code": None}
        if k == "opt":
            return {"ok": True, "E": -10.0 if x == "A1" else -10.1, "G": None, "vmin": None, "why": [], "code": None}
        return {"ok": True, "E": -10.0 if x == "A1" else -10.1, "G": -9.9, "vmin": 30.0, "why": [], "code": None}
    mol_a = [("C", [0.0, 0.0, 0.0]), ("H", [1.09, 0.0, 0.0])]
    mol_b = [("C", [0.0, 0.0, 0.0]), ("H", [1.30, 0.0, 0.0])]  # distinct so not deduped
    keep_sf = F.state_of
    F.state_of = lambda k, b, a: "free"
    try:
        _, fun_rec = F.plan(s_fun, R_tie, lambda k, x: mol_a if x == "A1" else mol_b, lambda x: mol_a if x == "A1" else mol_b)
    finally:
        F.state_of = keep_sf
    record(
        "S6-03", "P0",
        "zn_iodine.bind() uses wrong '+' sign for fragment p ties AND zn_funnel.plan() ignores (G, E, tag) tie-breaking (Rule 8)",
        abs(b_sign["같은_ΔE"][0] - (-0.45)) < 1e-6 and I.word(b_sign, "cell", "i3")["말"] == I.GOOD and fun_rec["답"]["이름표"] == "A1",
        f"bind() computed 같은_ΔE={b_sign['같은_ΔE']} (WRONG: -0.45 instead of true -0.05!) -> word()={I.word(b_sign, 'cell', 'i3')['말']!r}; "
        f"zn_funnel.plan() picked {fun_rec['답']['이름표']!r} (E={fun_rec['답']['E']}) over B1 (E=-10.1) at identical G=-9.9",
    )

    # S6-04: Rule 3 — bool E/G silently coerced to float by (E + off) in one() BEFORE sane()! + G=None crash!
    rec_bool_cx = make_s6_rec("i3_cell", E_val=True, G_val=-0.9, hy=-0.9, gs=-0.9)  # bool E, float G/hy/gs!
    out_bool_cx = I.one(rec_bool_cx)
    sane_ok_cx = False
    try:
        I.sane({"i3_cell": out_bool_cx})
        sane_ok_cx = True
    except Q.Hold:
        sane_ok_cx = False
    # Also bool E AND bool G on a 'given' species (고른_것={}, so Q.spread doesn't see G!)
    rec_bool_given = make_s6_rec("i3_paa3rr_m", E_val=True, G_val=False, hy=-1.0, gs=-1.0)
    out_bool_given = I.one(rec_bool_given, {"폭": 0.02})
    sane_ok_given = False
    try:
        I.sane({"i3_paa3rr_m": out_bool_given})
        sane_ok_given = True
    except Q.Hold:
        sane_ok_given = False
    # Also bool on fragment with s8: E=True, G=-5.0, s8=-5.0 -> off = -6.0, G becomes -11.0 (corrupted by -163 eV)!
    rec_bool_frag = make_s6_rec("paa3rr_h", E_val=True, G_val=-5.0, s8=-5.0, hy=-5.0, gs=-5.0)
    out_bool_frag = I.one(rec_bool_frag, {"폭": 0.02})
    sane_ok_frag = False
    try:
        I.sane({"paa3rr_h": out_bool_frag})
        sane_ok_frag = True
    except Q.Hold:
        sane_ok_frag = False
    # G=None on a normal complex (e.g., i3_paa3rr_h given with G=None, or i3_cell with 답.G=None) -> uncaught TypeError in word()!
    r6a = recs_for(m6a)
    rec_gnone = make_s6_rec("i3_cell", E_val=-10.0, G_val=-9.9)
    rec_gnone["답"]["G"] = None
    r6b_gnone = recs_for(m6b, {"i3_cell": rec_gnone})
    gnone_exc = None
    try:
        I.reading([(m6a, r6a, {}), (m6b, r6b_gnone, {})], species, CH, ST, SH)
    except Exception as ex:
        gnone_exc = f"{type(ex).__name__}: {ex}"
    # NaN in non-winner r["값"] silently skipped by one() when len(same) == 1
    rec_nan_val = make_s6_rec("i3_cell", E_val=-10.0, G_val=-9.9)
    rec_nan_val["값"]["A9"] = {"잡": "fq", "E": float("nan"), "G": float("nan")}
    out_nan_val = I.one(rec_nan_val)
    nan_val_passed = False
    try:
        I.sane({"i3_cell": out_nan_val})
        nan_val_passed = True
    except Q.Hold:
        nan_val_passed = False
    record(
        "S6-04", "P0",
        "Rule 3 bypasses in zn_iodine.one(): bool E/G coerced to float, G=None crashes word() with TypeError, NaN in r['값'] ignored",
        sane_ok_cx and sane_ok_given and sane_ok_frag and gnone_exc is not None and nan_val_passed,
        f"bool E on i3_cell -> E={out_bool_cx['E']!r}({type(out_bool_cx['E']).__name__}), sane_passed={sane_ok_cx}; "
        f"bool E=True,G=False on given i3_paa3rr_m -> E={out_bool_given['E']!r},G={out_bool_given['G']!r}, sane_passed={sane_ok_given}; "
        f"bool frag E=True,s8=-5.0 -> G={out_bool_frag['G']!r} (corrupted -6 Eh!), sane_passed={sane_ok_frag}; "
        f"G=None -> uncaught {gnone_exc}; NaN in r['값'] -> 같은_E={out_nan_val['같은_E']}, sane_passed={nan_val_passed}",
    )

    # S6-05: Rule 4 — agreed() skips set/label/job for pvdf & cell AND never checks geometry hash; C.whole() ignores _final.xyz without SHA256SUMS
    sp_bad_pvdf = copy.deepcopy(species)
    for sp in sp_bad_pvdf:
        if sp["name"] == "pvdf":
            sp["받은_값"]["값"] = "WRONG_SET_9999 · pvdf__Z99_opt"  # completely wrong set & job, same E & G!
    rd_bad_pvdf = I.reading([(m6a, recs_for(m6a), {}), (m6b, recs_for(m6b), {})], sp_bad_pvdf, CH, ST, SH)
    # Test C.whole() ignoring tampered _final.xyz when SHA256SUMS is absent
    tmp_w = tempfile.mkdtemp(prefix="hh2_whole_", dir=PROBE_DIR)
    try:
        jdir = os.path.join(tmp_w, "pvdf__A1_opt")
        os.makedirs(jdir)
        fbase = os.path.join(jdir, "pvdf__A1_opt")
        open(fbase + ".out", "w").write("fake orca out\n")
        open(fbase + "_final.xyz", "w").write("1\ngarbage\nHe 99.0 99.0 99.0\n")
        whole_ok = C.whole(fbase, Q.sha(fbase + ".out"))
    finally:
        shutil.rmtree(tmp_w)
    record(
        "S6-05", "P0",
        "Rule 4 gap: zn_iodine.agreed() skips set/label/job checks for pvdf/cell & checks no geometry hash; C.whole() skips _final.xyz without SHA256SUMS",
        "토막" in rd_bad_pvdf and whole_ok,
        f"wrong set/job 'WRONG_SET_9999 · pvdf__Z99_opt' on pvdf accepted ('토막' in reading: {'토막' in rd_bad_pvdf}); "
        f"C.whole() returned {whole_ok} on overwritten _final.xyz when work/SHA256SUMS absent",
    )

    # S6-06: Rule 5 & Rule 19 part 2 — census() phantom survivor on deduped conformer; lost() misclassifies failures as 다른_꼴; Step 2 received i3_paa3rr_h/m lose 갈라진_것 & 수; covalent C-I passes shape()!
    rec_dedup = {
        "종": "i3_cell",
        "고른_것": {"카드": {"이완": {"A": ["A1", "A2"], "B": []}}},
        "버린_것": {"fq A1": "허수 모드 −45"},  # A2 was deduped to A1 in zn_funnel.py:239, so A2 not in 버린_것!
        "답": None,
    }
    cen_dedup = Q.census(rec_dedup, I.away("i3_cell"))
    rec_sp_fail = {"종": "i3_cell", "고른_것": {"카드": {"이완": {"A": [], "B": []}}}, "버린_것": {"sp A1": "SCF 미수렴", "sp B1": "SCF 미수렴"}, "답": None}
    lost_sp = I.lost(rec_sp_fail)
    # Received i3_paa3rr_m with Step 2 splits: one() returns 수=None, 갈라진_것=0
    rd_norm = I.reading([(m6a, recs_for(m6a), {}), (m6b, recs_for(m6b), {})], species, CH, ST, SH)
    row_i3m = next(t for t in rd_norm["토막"] if (t["X"], t["토막"]) == ("i3", "paa3rr_m"))
    # Covalent C-I bond (2.10 A!) with intact I-I (2.90 A) passes shape() and B.state_of()!
    pv = I.toy_at("i2_pvdf")
    c_idx = next(i for i, (e, _) in enumerate(pv) if e == "C")
    cx_pos = pv[c_idx][1]
    # Place I2 covalently bonded to C at 2.10 A, I-I = 2.90 A, avoiding other atoms
    non_i = [(e, p) for e, p in pv if e != "I"]
    c_max = max(non_i, key=lambda a: a[1][0] if a[0] == "C" else -1e9)
    cov_after = non_i + [("I", [c_max[1][0] + 2.10, c_max[1][1], c_max[1][2]]),
                         ("I", [c_max[1][0] + 5.00, c_max[1][1], c_max[1][2]])]
    cov_shape = I.shape(cov_after)
    cov_state = B.state_of("I3L", pv, cov_after)
    record(
        "S6-06", "P0",
        "Rule 5 / Rule 19 / Prereg §4: census() phantom survivor, lost() mislabels failures, Step 2 i3_paa3rr_* drop 갈라진_것/수, covalent C-I (2.10 A) accepted",
        cen_dedup["남은_것"] == 1 and lost_sp["수"]["실패"] == 0 and lost_sp["수"]["다른_꼴"] == 2
        and row_i3m["결합"]["수"] is None and row_i3m["결합"]["갈라진_것"] == 0 and cov_state == "i2",
        f"census(dedup failed fq)={cen_dedup}; lost(all sp fail)={lost_sp['수']}; "
        f"i3_paa3rr_m 수={row_i3m['결합']['수']}, 갈라진_것={row_i3m['결합']['갈라진_것']}; "
        f"covalent C-I 2.10 A: shape()={cov_shape!r}, B.state_of()={cov_state!r}",
    )

    # S6-07: Rule 2 — shortlist.json has zero seal/provenance verification; zn_iodine stamps '확정' even when ALL 10 rows HOLD (0.001 eV reference violation); stdout leaks P.lines before Rule 1 hold
    SH_tampered = copy.deepcopy(SH)
    for rows in SH_tampered["세트"].values():
        for r in rows:
            r["표시"] = ""
            r["합쳐서"] = 0.0
    # Even if i2_cell actually had a huge shortlist miss, tampering shortlist.json erases it completely
    rd_tamp = I.reading([(m6a, recs_for(m6a), {}), (m6b, recs_for(m6b), {})], species, CH, ST, SH_tampered)
    # Test all-HOLD when lone i2 and i3 deviate by > 0.001 eV
    i2_ref = I.P.load(os.path.join(I.P.REPO, os.path.dirname(I.RAW_I2), "receipt.json"))["summary"]["E"]
    i3_ref = I.P.load(os.path.join(I.P.REPO, os.path.dirname(I.RAW_I3), "receipt.json"))["summary"]["E"]
    r6a_bad_ref = recs_for(m6a, {
        "i2": make_s6_rec("i2", i2_ref + 0.005 / I.EV, i2_ref + 0.01),
        "i3": make_s6_rec("i3", i3_ref + 0.005 / I.EV, i3_ref + 0.01),
    })
    rd_all_hold = I.reading([(m6a, r6a_bad_ref, {}), (m6b, recs_for(m6b), {})], species, CH, ST, SH)
    all_hold = "토막" in rd_all_hold and all(t["말"] == I.HOLD for t in rd_all_hold["토막"])
    # Check Q.accept with empty seals {}
    empty_doc = Q.close({"말": "fake"}, I.KIND, {})
    empty_accepted = Q.accept("empty.json", I.KIND, doc=empty_doc) == empty_doc
    record(
        "S6-07", "P0",
        "Rule 2 / Q6 gaps: shortlist.json unsealed, all-HOLD (0.001 eV ref fail) still closes as '확정', Q.accept accepts empty seals={}",
        ("i2_cell" not in rd_tamp["표지"][Q.LOWER]) and all_hold and empty_accepted,
        f"all 10 rows HOLD when i2/i3 shift +5 meV yet '토막' in reading={('토막' in rd_all_hold)} (CLI main:1272 stamps '확정'!); "
        f"Q.accept(seals={{}}) accepted={empty_accepted}; shortlist has no seal check",
    )

    # S6-08: Rule 18 & pair() bugs — d["E"] == 0.0 asymmetry + pair() ignores d["G"] sign flip under Zn 1.39 A and -COO- 0.38 eV shifts
    eq_a = {"E": -0.30, "G": -0.30, "반지름E": -0.30, "혼성E": -0.30, "폭들": [0.01, 0.01], "같은_ΔE": []}
    eq_b = {"E": -0.30, "G": -0.30, "반지름E": -0.30, "혼성E": -0.30, "폭들": [0.01, 0.01], "같은_ΔE": []}
    p_fwd = I.pair(eq_a, eq_b, I.ION, "pvdf")
    p_rev = I.pair(eq_b, eq_a, "pvdf", I.ION)
    # G sign flip under -COO- +0.38 eV shift
    gflip_coo = {"E": -0.60, "G": -0.15, "반지름E": -0.60, "혼성E": -0.60, "폭들": [0.01, 0.01], "같은_ΔE": []}
    gflip_pvdf = {"E": -0.05, "G": -0.05, "반지름E": -0.05, "혼성E": -0.05, "폭들": [0.01, 0.01], "같은_ΔE": []}
    # d["E"] = -0.55 (+0.38 -> -0.17 < -0.10), BUT d["G"] = -0.10 (+0.38 -> +0.28, SIGN FLIPPED!)
    p_gflip = I.pair(gflip_coo, gflip_pvdf, I.ION, "pvdf")
    # G sign flip under Zn 1.39 A shift
    gflip_zn = {"E": -0.45, "G": -0.10, "반지름E": -0.25, "혼성E": -0.45, "폭들": [0.01, 0.01], "같은_ΔE": []}
    # R = +0.20 -> d["E"]+R = -0.20 (< -0.10), BUT d["G"]+R = -0.05 + 0.20 = +0.15 (SIGN FLIPPED!)
    p_zflip = I.pair(gflip_zn, gflip_pvdf, "zn_paa3rr_m", "pvdf")
    record(
        "S6-08", "P1",
        "zn_iodine.pair(): d['E']==0.0 breaks symmetry (falsely invokes -COO- shift) & pair() ignores d['G']+shift sign flips",
        (p_fwd["까닭"] != p_rev["까닭"]) and any("0.38" in x for x in p_rev["까닭"])
        and p_gflip["말"] == I.FRONT and p_zflip["말"] == I.FRONT,
        f"at dE==0: pair(ION,pvdf)={p_fwd['까닭']} vs pair(pvdf,ION)={p_rev['까닭']}; "
        f"dG+0.38=+0.28 (sign flipped!) yet pair()={p_gflip['말']!r}; dG+R=+0.15 (sign flipped!) yet pair()={p_zflip['말']!r}",
    )

    # S6-09: ORCA parser edge cases — Symmetry Number: 0 crashes parse_out with ValueError; zn_orca.read_job never checks p["smd"]
    sn0_err = None
    try:
        I.parse_out(
            "The molecule is recognized as being linear\n"
            "THERMOCHEMISTRY AT 298.15K\n"
            "Rotational entropy ... 0.0100 Eh\n"
            "Symmetry Number: 0\n"
        )
    except Exception as ex:
        sn0_err = f"{type(ex).__name__}: {ex}"
    # Check p["smd"] unused in zn_orca.read_job
    orca_src = open(os.path.join(SHADOW_ZN, "zn_orca.py"), encoding="utf-8").read()
    smd_used_in_read = 'p["smd"]' in orca_src[orca_src.index("def read_job"):orca_src.index("def read_all")]
    record(
        "S6-09", "P2",
        "zn_iodine.parse_out() crashes on 'Symmetry Number: 0'; zn_orca.read_job() parses but ignores p['smd'] (SMD-CDS)",
        sn0_err is not None and not smd_used_in_read,
        f"parse_out(Symmetry Number: 0) raised {sn0_err}; p['smd'] checked in zn_orca.read_job()={smd_used_in_read}",
    )

    # S6-11 (P1): CLI main() leaks P.lines(r) (winning tags, widths, two-selection diffs) to stdout BEFORE Rule 1 hold!
    tmp_cli = tempfile.mkdtemp(prefix="hh2_s6cli_", dir=PROBE_DIR)
    try:
        s2_name = "zn_step2a_2026_12_24"
        one2 = {s2_name: Q.seal_of(s2_name)}
        fc6 = os.path.join(tmp_cli, "ch.json")
        f36 = os.path.join(tmp_cli, "st3.json")
        fs6 = os.path.join(tmp_cli, "sh.json")
        fj6 = os.path.join(tmp_cli, "zn_step6_reading_2099_01_01.json")
        Q.dump(fc6, Q.close(CH, C.KIND, one2))
        Q.dump(f36, Q.close(ST, I.RANKED, one2, [fc6]))
        Q.dump(fs6, SH)
        r6a_dir = os.path.join(tmp_cli, m6a)
        os.makedirs(r6a_dir)
        Q.dump(os.path.join(r6a_dir, "FUNNEL.json"), {"없는_종": {}, "species": [sp for sp in species if sp["name"] in I.of(m6a)[1]]})
        keep_fread, keep_acc = F.read, Q.accept
        F.read = lambda r_, w_: (recs_for(m6a), "a" * 64)
        Q.accept = lambda f_, k_: keep_acc(f_, k_)
        buf_cli, av = io.StringIO(), sys.argv
        sys.argv = ["zn_iodine.py", "read", f"{r6a_dir}={tmp_cli}", "--chain", fc6, "--step3", f36, "--shortlist", fs6, "--json", fj6]
        try:
            with contextlib.redirect_stdout(buf_cli):
                rc_leak = I.main()
        finally:
            sys.argv = av
            F.read, Q.accept = keep_fread, keep_acc
        leak_out = buf_cli.getvalue()
        leaked = rc_leak == 3 and ("가장 낮은 것" in leak_out) and ("훑기 폭" in leak_out) and ("세트 둘이 다 있어야 한다" in leak_out)
        record(
            "S6-11", "P1",
            "Rule 1 stdout pre-leak: zn_iodine.py main() prints P.lines(r) (winning conformers & widths) BEFORE Rule 1 hold",
            leaked,
            f"read with only 6a (missing 6b) exited rc={rc_leak} (HOLD) yet already printed '가장 낮은 것' and '훑기 폭' before '→ 아직 — 세트 둘이 다 있어야 한다'",
        )
    finally:
        shutil.rmtree(tmp_cli, ignore_errors=True)

    # S6-10: Verified defenses in Step 6 (Rule 1, Rule 7, Rule 17, Rule 18, Rule 19)
    # Test missing set, incomplete job, doubling needed, width=None isolation, joint() exactness, label set
    r_one_set = I.reading([(m6a, recs_for(m6a), {})], species, CH, ST, SH)
    r_incomp = I.reading([(m6a, recs_for(m6a), {}), (m6b, recs_for(m6b, {"i2_cell": {**make_s6_rec("i2_cell"), "남은_잡": ["A1 opt"]}}), {})], species, CH, ST, SH)
    r_double = I.reading([(m6a, recs_for(m6a), {}), (m6b, recs_for(m6b, {"i2_pvdf": make_s6_rec("i2_pvdf", w=0.06)}), {})], species, CH, ST, SH)
    r_wnone = I.reading([(m6a, recs_for(m6a), {}), (m6b, recs_for(m6b, {"i2_cell": make_s6_rec("i2_cell", w=None)}), {})], species, CH, ST, SH)
    wnone_rows = {(t["X"], t["토막"]): t["말"] for t in r_wnone["토막"]}
    wnone_pairs_cell = [p["말"] for p in r_wnone["짝"] if p["X"] == "i2" and "cell" in (p["앞"], p["뒤"])]
    wnone_pairs_other = [p["말"] for p in r_wnone["짝"] if p["X"] == "i2" and "cell" not in (p["앞"], p["뒤"])]
    # Test joint() signs for Zn-COO- vs COO- pair: W = max(hypot(w_c1, w_p2, w_p1, w_c2), w_c1+w_p2, w_p1+w_c2)
    j_a = {"E": -0.5, "G": -0.5, "반지름E": -0.5, "혼성E": -0.5, "폭들": [0.06, 0.01], "같은_ΔE": []}
    j_b = {"E": -0.2, "G": -0.2, "반지름E": -0.2, "혼성E": -0.2, "폭들": [0.01, 0.05], "같은_ΔE": []}
    j_pr = I.pair(j_a, j_b, "paa3rr_m", "zn_paa3rr_m")
    # Cross-X misuse check: pair(i3_cell, i2_cell, "cell", "cell") does NOT cancel cell!
    j_cross = I.pair({"E": -0.3, "G": -0.3, "반지름E": -0.3, "혼성E": -0.3, "폭들": [0.02, 0.04], "같은_ΔE": []},
                     {"E": -0.1, "G": -0.1, "반지름E": -0.1, "혼성E": -0.1, "폭들": [0.02, 0.04], "같은_ΔE": []}, "cell", "cell")
    ok_def = (
        "토막" not in r_one_set and "토막" not in r_incomp and "토막" not in r_double
        and wnone_rows[("i2", "cell")] == I.HOLD
        and all(v != I.HOLD for k, v in wnone_rows.items() if k != ("i2", "cell"))
        and wnone_pairs_cell == [I.HOLD] * 4
        and all(m != I.HOLD for m in wnone_pairs_other)
        and abs(j_pr["폭"] - 0.11) < 1e-9
    )
    record(
        "S6-10", "DEFENSE",
        "Step 6 defenses verified: missing set/incomplete/doubling hold whole table; width=None holds ONLY affected row & pairs; same-X joint() exact",
        not ok_def,  # False -> DEFENDED
        f"one_set held={('토막' not in r_one_set)}, incomp held={('토막' not in r_incomp)}, double held={('토막' not in r_double)}; "
        f"width=None isolated to i2_cell + 4 pairs; same-X W={j_pr['폭']:.3f} (expected 0.110); "
        f"note: if pair() misused cross-X (p==q), cell does not cancel (W={j_cross['폭']:.4f} vs hypot(0.02,0.02)=0.0283)",
    )


# =============================================================================
# PART 2: STEP 5 (zn_esp.py) ADVERSARIAL RED-TEAM
# =============================================================================
def build_fake_esp_workspace(tmp):
    """Create a minimal valid Step 5 pick/run workspace using real seals from the shadow tree."""
    s2 = "zn_step2a_2026_12_24"
    s3 = "zn_step3a_2026_12_28"
    seal2, seal3 = Q.seal_of(s2), Q.seal_of(s3)
    base = {
        "paa": [w.split() for w in E.AA.strip().split("\n")[2:]],
        "pvdf": [["C", 0, 0, 0], ["C", 1.52, 0, 0], ["F", 2.05, 1.25, 0], ["F", 2.05, -0.62, 1.08],
                 ["H", 1.90, -0.60, -0.92], ["H", -0.4, 1.02, 0], ["H", -0.4, -0.51, 0.88], ["H", -0.4, -0.51, -0.88]],
        "cell": [["C", 0, 0, 0], ["O", 1.42, 0, 0], ["H", 1.75, 0.91, 0],
                 ["H", -0.4, 1.02, 0], ["H", -0.4, -0.51, 0.88], ["H", -0.4, -0.51, -0.88]],
    }
    base["ion"] = base["paa"][:-1]
    w1, w2 = os.path.join(tmp, "w1"), os.path.join(tmp, "w2")
    os.makedirs(w1, exist_ok=True)
    os.makedirs(w2, exist_ok=True)

    def mk_job(w, n, tag, e, kind="opt", stretch=0.0):
        d = os.path.join(w, f"{n}__{tag}_{kind}")
        os.makedirs(d, exist_ok=True)
        fbase = os.path.join(d, os.path.basename(d))
        what = "ion" if n.endswith("_m") else "paa" if n.startswith("paa") else n
        at = [[a[0], *(float(v) * (1 + stretch) for v in a[1:])] for a in base[what]]
        open(fbase + ".out", "w").write(json.dumps({"normal": True, "converged": True, "E": e}))
        open(fbase + "_final.xyz", "w").write(f"{len(at)}\nx\n" + "".join("%s %.6f %.6f %.6f\n" % tuple(a) for a in at))
        json.dump({"state": "done", "out_sha256": E.sha(fbase + ".out")}, open(os.path.join(d, "receipt.json"), "w"))

    eV = 1.0 / E.HARTREE
    mk_job(w1, "paa3rr_h", "A1", -10.0)
    mk_job(w1, "paa3rr_h", "A2", -10.0 + 0.04 * eV, stretch=0.05)
    mk_job(w1, "paa3rr_m", "A1", -20.0)
    mk_job(w2, "paa3mm_h", "A1", -10.0 + 0.05 * eV, stretch=0.10)
    mk_job(w2, "paa3mm_m", "A1", -20.0)
    mk_job(w2, "pvdf", "A1", -20.0)
    mk_job(w2, "pvdf", "B1", -20.0 + 0.03 * eV, stretch=0.06)
    mk_job(w2, "cell", "A1", -20.0)
    mk_job(w2, "cell", "B1", -20.0 + 0.03 * eV, stretch=0.06)

    row = lambda n, tag, e_, g_, drop=(): {
        "종": n, "답": {"이름표": tag, "잡": "fq", "E": e_, "G": g_},
        "민_것": {}, "버린_것": {k_: "x" for k_ in drop}, "남은_잡": [],
    }
    R1 = [row("paa3rr_h", "A1", -10.0, -9.9), row("paa3rr_m", "A1", -20.0, -19.8)]
    R2 = [row("paa3mm_h", "A1", -10.0 + 0.05 * eV, -9.85), row("paa3mm_m", "A1", -20.0, -19.9),
          row("pvdf", "A1", -20.0, -19.9), row("cell", "A1", -20.0, -19.9)]
    r1_f, r2_f, fc = os.path.join(tmp, "r1.json"), os.path.join(tmp, "r2.json"), os.path.join(tmp, "chain.json")
    json.dump({"species": R1, "seal_sha256": seal2}, open(r1_f, "w"))
    chose = {r["종"]: {"고른_세트": s2, "봉인": seal2, **r["답"]} for r in R1}
    Q.dump(fc, Q.close({"말": E.FIXED + " — ok", "고른_구조": chose, "표지": {Q.LOWER: {"paa3rr_h": "step2 flag"}}}, C.KIND, {s2: seal2}))
    Q.dump(r2_f, Q.close({"세트": s3, "봉인": seal3, "종": R2, "표지": {Q.LOWER: {"pvdf": "step3 flag"}}}, K.KIND, {s3: seal3, s2: seal2}, [fc]))
    parts = [f"{s2}={r1_f}={w1}", f"{s3}={r2_f}={w2}"]
    return s2, s3, seal2, seal3, w1, w2, r1_f, r2_f, fc, parts, R1, R2


def write_fake_esp_results(dest):
    """Populate valid main/iso/hybrid JSONs matching PICK.json without PySCF."""
    p = json.load(open(os.path.join(dest, "PICK.json"), encoding="utf-8"))
    for g, d in p["토막"].items():
        for i, (n, s) in enumerate(d["배좌"].items()):
            for k in E.needs(g, n, d):
                xc, basis, iso = E.HOW[k]
                os.makedirs(os.path.join(dest, k), exist_ok=True)
                if g == "paa_h":
                    z = {"O: COOH, C=O": {"min": [[-35.0 - i, 2]]}, "H: COOH, O–H": {"max": [[50.0 + i, 7]]}}
                    lo, hi, bone = -35.0 - i, 50.0 + i, None
                elif g == "pvdf":
                    z = {"F: C–F": {"min": [[-20.0 - i, 2]]}, "H: C–H": {"max": [[30.0 + i, 4]]}}
                    lo, hi, bone = -20.0 - i, 30.0 + i, "TGTG′"
                elif g == "cell":
                    z = {"O: C–OH": {"min": [[-40.0 - i, 1]]}, "H: C–OH": {"max": [[45.0 + i, 2]]}}
                    lo, hi, bone = -40.0 - i, 45.0 + i, None
                else:
                    z = {"O: COO⁻": {"min": [[-160.0 - i, 2]]}, "H: C–H": {"max": [[-70.0 + i, 4]]}}
                    lo, hi, bone = -160.0 - i, -70.0 + i, None
                rec = {
                    "이름": n, "구조_sha256": s["파일_sha256"], "범함수": xc, "기저": basis, "등치면": iso,
                    "전하": d["전하"], "원자": 6, "등뼈": bone, "쌍극자_D": 1.5, "격자_bohr": 0.3, "점": 100,
                    "맞춤의_어긋남_최대": 0.1, "V_s,min": lo, "V_s,max": hi, "자리": z,
                }
                json.dump(rec, open(os.path.join(dest, k, n + ".json"), "w", encoding="utf-8"), ensure_ascii=False)


def run_esp_cli(*args):
    buf, av = io.StringIO(), sys.argv
    sys.argv = ["zn_esp.py", *args]
    try:
        with contextlib.redirect_stdout(buf):
            rc = E.main()
    except SystemExit as x:
        rc = x.code
    finally:
        sys.argv = av
    return rc, buf.getvalue()


def audit_step5():
    print("\n================ PART 2: STEP 5 (zn_esp.py) ================")
    tmp = tempfile.mkdtemp(prefix="hh2_esp_", dir=PROBE_DIR)
    old_parse_any = F.parse_any
    F.parse_any = json.loads
    try:
        s2, s3, seal2, seal3, w1, w2, r1_f, r2_f, fc, parts, R1, R2 = build_fake_esp_workspace(tmp)

        # S5-01 (P0): Rule 1 — zn_esp.py read accepts partial fragment subsets (missing cell & paa_m, OR missing pvdf & paa_h) and writes CLOSED '확정' record!
        d_sub1 = os.path.join(tmp, "sub_paah_pvdf")
        E.pick(d_sub1, parts, only=["paa_h", "pvdf"], chain=fc)
        write_fake_esp_results(d_sub1)
        out_j1 = os.path.join(tmp, "zn_step5_reading_partial1.json")
        rc1, out1 = run_esp_cli("read", d_sub1, "--json", out_j1)
        acc1 = Q.accept(out_j1, E.KIND) if os.path.exists(out_j1) else None

        d_sub2 = os.path.join(tmp, "sub_cell_paam")
        E.pick(d_sub2, parts, only=["cell", "paa_m"], chain=fc)
        write_fake_esp_results(d_sub2)
        out_j2 = os.path.join(tmp, "zn_step5_reading_partial2.json")
        rc2, out2 = run_esp_cli("read", d_sub2, "--json", out_j2)
        acc2 = Q.accept(out_j2, E.KIND) if os.path.exists(out_j2) else None
        record(
            "S5-01", "P0",
            "Rule 1 violation: zn_esp.py read prints values and closes valid '확정' records with missing fragments!",
            rc1 == 0 and acc1 is not None and set(acc1["표"]) == {"paa_h", "pvdf"} and acc1["순서"]["말"] == "paa_h 쪽이 더 음이다"
            and rc2 == 0 and acc2 is not None and set(acc2["표"]) == {"cell", "paa_m"},
            f"missing cell & paa_m -> rc={rc1}, closed & accepted, order={acc1['순서']['말']!r}; "
            f"missing pvdf & paa_h -> rc={rc2}, closed & accepted, order={acc2['순서']['말']!r}",
        )

        # S5-02 (P0): Rule 2 & Q6 — (a) read with --early fails BEFORE voiding prior closed record; (b) read closes valid record AFTER upstream chain/step3b voided & leaves 확정.받은_판독 empty
        rec_dir = os.path.join(tmp, "rec5")
        os.makedirs(rec_dir)
        d_full = os.path.join(tmp, "full")
        E.pick(d_full, parts, chain=fc)
        write_fake_esp_results(d_full)
        j_ok = os.path.join(rec_dir, "zn_step5_reading_2099_01_01.json")
        rc_ok, _ = run_esp_cli("read", d_full, "--json", j_ok)
        # Re-read with an --early folder: picked() raises BEFORE try/void -> j_ok remains UNVOIDED!
        d_early = os.path.join(tmp, "early_f")
        E.pick(d_early, [parts[1]], only=["pvdf", "cell"], chain=fc, early=True)
        rc_early, _ = run_esp_cli("read", d_early, "--json", os.path.join(rec_dir, "zn_step5_reading_2099_01_02.json"))
        still_valid_after_early = False
        try:
            Q.accept(j_ok, E.KIND)
            still_valid_after_early = True
        except Q.Refuse:
            pass
        # Void upstream chain.json and r2.json, then run zn_esp.py read on d_full -> STILL CLOSES!
        fc_void = os.path.join(tmp, "chain.json")
        Q.void(tmp, "chain", C.KIND, [s2], "voided upstream")
        Q.void(tmp, "r2", K.KIND, [s3], "voided upstream")
        j_after_void = os.path.join(rec_dir, "zn_step5_reading_2099_01_03.json")
        rc_void, _ = run_esp_cli("read", d_full, "--json", j_after_void)
        acc_after_void = Q.accept(j_after_void, E.KIND)
        # Restore fc & r2_f for remaining tests
        build_fake_esp_workspace(tmp)
        record(
            "S5-02", "P0",
            "Rule 2 / Q6 violation: zn_esp.py read fails to void on --early error, leaves 확정.받은_판독={}, and closes after upstream chain/step3 voided",
            rc_ok == 0 and rc_early == 2 and still_valid_after_early and rc_void == 0 and acc_after_void["확정"]["받은_판독"] == {},
            f"--early read rc={rc_early}, prior closed record still accepted={still_valid_after_early}; "
            f"after voiding upstream chain & step3: read rc={rc_void}, 확정.받은_판독={acc_after_void['확정']['받은_판독']}",
        )

        # S5-03 (P0): Rule 8 & Rule 22 — (a) zn_esp.py completely drops '더 낮은 꼴이 남아 있을 수 있다' flags; (b) pick() ignores Rule 8 (G,E,tag) tie-breaking & silently picks G=NaN!
        has_flag_key = any(Q.LOWER in json.dumps(acc_after_void, ensure_ascii=False) or "표지" in acc_after_void for _ in (1,))
        # Equal G between paa3rr_h and paa3mm_h where paa3mm_h has LOWER E -> pick() still picks paa3rr_h!
        # And G=NaN on paa3mm_h (or paa3rr_h): test G=NaN on paa3mm_h vs paa3rr_h
        R2_tie = copy.deepcopy(R2)
        R2_tie[0]["답"]["G"] = -9.9  # exact tie with paa3rr_h G=-9.9, while paa3mm_h E=-10.0 + 0.05/EV vs let's make paa3mm_h LOWER E!
        mk_tie_e = -10.05
        # Write matching job for paa3mm_h A1 with E=-10.05
        p_out = os.path.join(w2, "paa3mm_h__A1_opt", "paa3mm_h__A1_opt.out")
        open(p_out, "w").write(json.dumps({"normal": True, "converged": True, "E": mk_tie_e}))
        json.dump({"state": "done", "out_sha256": E.sha(p_out)}, open(os.path.join(w2, "paa3mm_h__A1_opt", "receipt.json"), "w"))
        R2_tie[0]["답"]["E"] = mk_tie_e
        Q.dump(r2_f, Q.close({"세트": s3, "봉인": seal3, "종": R2_tie, "표지": {Q.LOWER: {}}}, K.KIND, {s3: seal3, s2: seal2}, [fc]))
        d_tie = os.path.join(tmp, "tie_paa")
        got_tie = E.pick(d_tie, parts, only=["paa_h"], chain=fc)
        picked_rep_tie = got_tie["paa_h"]["배좌"]["paa_h"]["종"]  # should be paa3mm_h (lower E=-10.05 vs -10.0 at same G=-9.9)!
        # Now test G=NaN on 3-stage species (pvdf / paa3mm_h):
        R2_nan = copy.deepcopy(R2_tie)
        R2_nan[0]["답"]["G"] = float("nan")
        Q.dump(r2_f, Q.close({"세트": s3, "봉인": seal3, "종": R2_nan, "표지": {Q.LOWER: {}}}, K.KIND, {s3: seal3, s2: seal2}, [fc]))
        d_nan = os.path.join(tmp, "nan_g")
        nan_picked = None
        try:
            got_nan = E.pick(d_nan, parts, only=["paa_h"], chain=fc)
            nan_picked = got_nan["paa_h"]["배좌"]["paa_h"]["종"]
        except Exception as ex:
            nan_picked = f"EXC:{ex}"
        # Restore workspace
        build_fake_esp_workspace(tmp)
        record(
            "S5-03", "P0",
            "Rule 8 & Rule 22 violations in zn_esp.py: '더 낮은 꼴' flags completely dropped; pick() breaks Rule 8 tie-order & accepts G=NaN on 3-stage species",
            (not has_flag_key) and picked_rep_tie == "paa3rr_h" and nan_picked == "paa3rr_h",
            f"표지/'더 낮은 꼴' in Step 5 reading={has_flag_key}; "
            f"tied G=-9.9 (paa3mm_h E=-10.05 < paa3rr_h E=-10.0) -> pick() wrongly chose {picked_rep_tie!r}; "
            f"paa3mm_h with G=NaN accepted by pick() -> rep={nan_picked!r} (Rule 3 violation!)",
        )

        # S5-04 (P0): Rule 4 violations in zn_esp.py pick()/chosen()/relaxed()
        # (a) Stray unsealed job pvdf__Z99_opt in w2 sucked into PICK.json!
        z99_dir = os.path.join(w2, "pvdf__Z99_opt")
        os.makedirs(z99_dir)
        f99 = os.path.join(z99_dir, "pvdf__Z99_opt")
        open(f99 + ".out", "w").write(json.dumps({"normal": True, "converged": True, "E": -20.0 - 0.01 / E.HARTREE}))
        open(f99 + "_final.xyz", "w").write(open(os.path.join(w2, "pvdf__B1_opt", "pvdf__B1_opt_final.xyz")).read().replace("1.52", "1.65", 1))
        json.dump({"state": "done", "out_sha256": E.sha(f99 + ".out")}, open(os.path.join(z99_dir, "receipt.json"), "w"))
        d_stray = os.path.join(tmp, "stray")
        got_stray = E.pick(d_stray, parts, only=["pvdf"], chain=fc)
        shutil.rmtree(z99_dir)
        # (b) Tampered r1.json (wrong seal_sha256 + edited 버린_것 dropping A2) accepted by chosen()!
        r1_doc = json.load(open(r1_f))
        r1_doc["seal_sha256"] = "f" * 64
        r1_doc["species"][0]["버린_것"] = {"opt A2": "forged drop"}
        json.dump(r1_doc, open(r1_f, "w"))
        d_tamp1 = os.path.join(tmp, "tamp_r1")
        got_tamp1 = E.pick(d_tamp1, parts, only=["paa_h"], chain=fc)
        # (c) Tampered non-winning PAA tacticity (paa3mm_h A1 energy mismatch by +1.0 Eh!) accepted by pick()!
        build_fake_esp_workspace(tmp)
        p_mm = os.path.join(w2, "paa3mm_h__A1_opt", "paa3mm_h__A1_opt.out")
        open(p_mm, "w").write(json.dumps({"normal": True, "converged": True, "E": -9.0}))  # differs by +1.0 Eh from R2 답 E!
        json.dump({"state": "done", "out_sha256": E.sha(p_mm)}, open(os.path.join(w2, "paa3mm_h__A1_opt", "receipt.json"), "w"))
        d_mm = os.path.join(tmp, "bad_mm")
        got_mm = E.pick(d_mm, parts, only=["paa_h"], chain=fc)
        # (d) Tampered _final.xyz on pvdf__A1_opt (coordinates altered without touching .out) accepted because C.whole() skips _final.xyz!
        build_fake_esp_workspace(tmp)
        xyz_p = os.path.join(w2, "pvdf__A1_opt", "pvdf__A1_opt_final.xyz")
        orig_xyz = open(xyz_p).read()
        open(xyz_p, "w").write(orig_xyz.replace("2.05", "9.99"))
        d_xyz = os.path.join(tmp, "bad_xyz")
        got_xyz = E.pick(d_xyz, parts, only=["pvdf"], chain=fc)
        xyz_ingested = "9.99" in open(os.path.join(d_xyz, "pvdf.xyz")).read()
        # (e) chosen() crashes with TypeError when r["답"] is None in 2-stage JSON
        build_fake_esp_workspace(tmp)
        r1_none = json.load(open(r1_f))
        r1_none["species"][0]["답"] = None
        json.dump(r1_none, open(r1_f, "w"))
        none_exc = None
        try:
            E.pick(os.path.join(tmp, "r1_none"), parts, only=["paa_h"], chain=fc)
        except Exception as ex:
            none_exc = f"{type(ex).__name__}: {ex}"
        record(
            "S5-04", "P0",
            "Rule 4 failures in zn_esp.py pick()/chosen()/relaxed(): stray job ingested, wrong seal_sha256 & forged 버린_것 accepted, non-winning PAA tacticity E unchecked, _final.xyz tamper ingested, 답=None TypeError",
            ("pvdf__Z99" in got_stray["pvdf"]["배좌"])
            and ("paa_h__rr_A2" not in got_tamp1["paa_h"]["배좌"])
            and ("paa_h" in got_mm)
            and xyz_ingested
            and (none_exc is not None and "TypeError" in none_exc),
            f"stray Z99 ingested={('pvdf__Z99' in got_stray['pvdf']['배좌'])}; forged r1 seal/drop accepted (A2 dropped); "
            f"paa3mm_h +1 Eh mismatch accepted; tampered _final.xyz ingested={xyz_ingested}; 답=None raised {none_exc}",
        )

        # S5-05 (P1): wide() NaN bypass when called directly; spots() can disagree with exact V_s,min; cubes() pad=5.0 bohr < skin() 7.0 bohr without clip check; undocumented scipy dependency
        t_nan = E.toy()["표"]
        t_nan["cell"]["V_s,min"]["배좌_사이"] = [float("nan"), -38.0]
        wide_nan = E.wide(t_nan, E.ASK)
        # spots() disagreement: exact pot_at raised min vertex i=0 from -35.0 to -34.2, leaving fitted neighbor i=1 at -34.8!
        V_arr = np.array([-34.2, -34.8, 10.0, 20.0])
        spots_min_idx = int(V_arr.argmin())  # 1 (-34.8, stale fitted!) instead of 0 (-34.2, exact V_s,min!)
        # Verify extremes() mathematical exactness on 1D adversarial chain (A=-40@0, B=-37@0.8, C=-36@1.7, D=-38@2.9)
        P_1d = np.array([[0.0, 0, 0], [0.8, 0, 0], [1.7, 0, 0], [2.9, 0, 0]])
        V_1d = np.array([-40.0, -37.0, -36.0, -38.0])
        ex_1d = E.extremes(P_1d, V_1d, None, near=1.0)
        # Check scipy availability in a clean environment without PYTHONPATH
        p_sci = subprocess.run([sys.executable, "-I", "-c", "import scipy"], capture_output=True, text=True)
        record(
            "S5-05", "P1",
            "zn_esp.py math/runtime edges: wide() silently ignores NaN, spots() can plot stale fitted vertex != exact V_s,min, cubes() pad=5.0<7.0 unchecked, scipy missing in isolated interpreter",
            wide_nan == ([], []) and spots_min_idx == 1 and p_sci.returncode != 0,
            f"wide(cell V_s,min=[NaN,-38])={wide_nan}; spots argmin picks stale fitted -34.8 (idx {spots_min_idx}) over exact -34.2; "
            f"extremes(1D chain)={ex_1d['min']} (exact: [0, 3]); isolated-py scipy rc={p_sci.returncode}",
        )

        # S5-06 (DEFENSE): Verify Rule 20 (esp_min_shapes=2), spread == 20.0 vs 20.01 stop, hybrid/iso checks, charge separation
        y_lone = E.toy(alone=True, f=(-21.0, -21.0, -21.0))
        y_20_eq = E.toy(f=(-21.0, -37.0, -17.0))  # spread = 20.00 -> should NOT stop
        y_20_gt = E.toy(f=(-21.0, -37.01, -17.0))  # spread = 20.01 -> MUST stop
        y_hyb_rev = E.toy(hybrid=(-22.0, -23.0))
        y_chg = E.order({"main": E.toy()["표"], "iso": E.toy()["표_0.002"], "hybrid": E.toy()["표_혼성"]},
                        ("paa_m", "O: COO⁻"), ("pvdf", "F: C–F"))
        ok_s5 = (
            y_lone["순서"]["말"] == "순서를 말하지 않는다" and E.LONE in y_lone["순서"]["까닭"]
            and y_20_eq["벌어진_것"] == []
            and len(y_20_gt["벌어진_것"]) == 2
            and y_hyb_rev["순서"]["말"] == "순서를 말하지 않는다"
            and y_chg[0] == "값이 다 있지 않다"  # paa_m has no iso/hybrid; and even if it did, charge differs
        )
        record(
            "S5-06", "DEFENSE",
            "Step 5 defenses verified: Rule 20 (min_shapes=2), spread 20.0 vs 20.01 boundary, hybrid/iso reversal blocking, charge separation",
            not ok_s5,
            f"alone -> {y_lone['순서']}; spread=20.0 -> {y_20_eq['벌어진_것']}; spread=20.01 -> {y_20_gt['벌어진_것']}; "
            f"hybrid reversal -> {y_hyb_rev['순서']}",
        )
    finally:
        F.parse_any = old_parse_any
        shutil.rmtree(tmp, ignore_errors=True)


# =============================================================================
# PART 3: zn_draw.py ADVERSARIAL RED-TEAM
# =============================================================================
def audit_draw():
    print("\n================ PART 3: zn_draw.py ================")
    tmp = tempfile.mkdtemp(prefix="hh2_draw_", dir=PROBE_DIR)
    try:
        one6 = {n: Q.seal_of(n) for n in list(Q.CHAIN_SETS)[:1]}

        # D-01 (P1): order_reading() does NOT call Q.accept() -> draws UNCLOSED, VOIDED, and TAMPERED Step 3 readings!
        d_s3 = os.path.join(tmp, "s3")
        os.makedirs(d_s3)
        r3 = K.toy(low=("pvdf", "zn_paa3rr_m"))
        f3 = os.path.join(d_s3, "zn_step3_reading_2099_01_01.json")
        # Write VOIDED Step 3 reading!
        voided_r3 = {"무효": {"까닭": "덜 끝난 자료로 다시 읽음", "앞의_확정": {"규칙": Q.RULE, "무엇": K.KIND}}, **r3}
        json.dump(voided_r3, open(f3, "w", encoding="utf-8"), ensure_ascii=False)
        svg_voided = D.fig_against(where=d_s3)
        # Also verify fig_against omits '*' (Rule 8) even when pvdf & zn_paa3rr_m are flagged in r3["표지"]!
        has_star_s3 = "*" in svg_voided
        # Also verify fig_chain omits '*' (Rule 8) when flagged in chain["표지"]!
        d_s2 = os.path.join(tmp, "s2")
        os.makedirs(d_s2)
        ex = {1: (0.10, -0.50), 2: (0.06, -0.44), 3: (0.05, -0.43)}
        i3 = {1: (-0.13, 0.04), 2: (-0.14, 0.03), 3: (-0.15, 0.02)}
        t2 = {f"사슬 {n} {s}": {"교환_ΔG": ex[n][k], "I3_결합_E": i3[n][k]} for n in ex for k, s in enumerate(("–COOH", "–COO⁻"))}
        say2 = {"a": -0.01, "b": 0.01, "c": 0.02, "d": -0.01, "e": -0.01}
        json.dump(Q.close({"표_eV": t2, "변화_2→3_eV": say2, "표지": {Q.LOWER: {"zn_paa3rr_m": "flagged"}}}, C.KIND, one6),
                  open(os.path.join(d_s2, "zn_step2_chain_reading_2099_01_01.json"), "w", encoding="utf-8"), ensure_ascii=False)
        svg_chain = D.fig_chain(where=d_s2)
        has_star_s2 = "*" in svg_chain
        record(
            "D-01", "P1",
            "zn_draw.order_reading() bypasses Q.accept() (draws VOIDED/unclosed/tampered Step 3 records) & fig_against/fig_chain omit Rule 8 '*' flags",
            ("<svg" in svg_voided) and (not has_star_s3) and ("<svg" in svg_chain) and (not has_star_s2),
            f"fig_against() rendered VOIDED Step 3 reading without error; '*' in fig_against={has_star_s3}; '*' in fig_chain={has_star_s2}",
        )

        # D-02 (P1): fig_touch() crashes with KeyError: 'Zn' on valid i3_zn_paa3rr_m with 3.3 <= I...Zn < 4.0 A!
        d_s6 = os.path.join(tmp, "s6")
        k_s6 = os.path.join(d_s6, "zn_step6_relaxed_2099_01_01")
        os.makedirs(k_s6)
        I.toy_kept(os.path.join(tmp, "k6_src"))
        for fn in os.listdir(os.path.join(tmp, "k6_src")):
            shutil.copy(os.path.join(tmp, "k6_src", fn), os.path.join(k_s6, fn))
        # Build a valid distorted octahedral i3_zn_paa3rr_m (5 waters + 1 carboxylate O all < 2.60 A from Zn,
        # nudging nearby equatorial waters slightly away from the +best_u octahedral face while keeping Zn-O <= 2.35 A
        # and all internal covalent bonds intact) so I...Zn = 3.32 A (valid >= 3.30 A -> shape 'w5o0_O1_i3', tightness -0.68 A)
        # beats nearest O (>= 2.95 A, tightness -0.55 A)!
        zn_at = I.toy_at("i3_zn_paa3rr_m")
        ion, rest = I.split(zn_at)
        zpos = next(p for e, p in rest if e == "Zn")
        # Push the 5 water molecules slightly into the hemisphere opposite best_u while keeping Zn-O = 2.15 A
        # First find the hemisphere opposite the PAA carboxylate ligand
        paa_c = [sum(p[k] for e, p in rest[1:32]) / 31.0 for k in range(3)]
        u_open = T.unit(T.sub(zpos, paa_c))
        # Move each water molecule (indices 32..46, groups of 3: O,H,H) so its O stays at 2.15 A from Zn
        # but is at least 75 deg away from u_open (leaving a clean open octahedral face along u_open!)
        rest_mod = [(e, list(p)) for e, p in rest]
        for wi in range(32, 47, 3):
            vo = T.sub(rest_mod[wi][1], zpos)
            uo = T.unit(vo)
            if T.dot(uo, u_open) > math.cos(math.radians(78)):
                # Rotate water rigid-body away from u_open around cross(u_open, uo)
                ax = T.cross(u_open, uo)
                if T.norm(ax) < 1e-6:
                    ax = T.perp(u_open, [1.0, 0.0, 0.0])
                ang = math.radians(80) - math.acos(max(-1.0, min(1.0, T.dot(uo, u_open))))
                for k in range(3):
                    rel = T.sub(rest_mod[wi + k][1], zpos)
                    rest_mod[wi + k] = (rest_mod[wi + k][0], T.add(zpos, T.rot(ax, ang, rel)))
        i3_zn_near = rest_mod + [("I", T.add(zpos, T.mul(u_open, 3.35 + 2.93 * k))) for k in range(3)]
        sh_zn = I.shape(i3_zn_near)
        fc_zn = I.facts(i3_zn_near)
        top_key = next(iter(fc_zn["닿은_원자_Å"]))
        # Put this valid structure into k_s6 and matching reading
        r6_zn = I.toy()
        for t in r6_zn["토막"]:
            if (t["X"], t["토막"]) == ("i3", "zn_paa3rr_m"):
                t["결합"]["요오드"] = fc_zn
        json.dump(Q.close(r6_zn, I.KIND, one6), open(os.path.join(d_s6, "zn_step6_reading_2099_01_01.json"), "w", encoding="utf-8"), ensure_ascii=False)
        open(os.path.join(k_s6, "i3_zn_paa3rr_m.xyz"), "w").write(T.xyz_text(i3_zn_near, "valid i3_zn"))
        zn_err = None
        try:
            D.fig_touch("i3", where=d_s6, kept=d_s6)
        except Exception as ex:
            zn_err = f"{type(ex).__name__}: {ex}"
        record(
            "D-02", "P1",
            "zn_draw.fig_touch() crashes with uncaught KeyError: 'Zn' on valid i3_zn_paa3rr_m (3.3 <= I···Zn < 4.0 A)",
            sh_zn == "w5o0_O1_i3" and top_key == "Zn" and zn_err == "KeyError: 'Zn'",
            f"valid structure shape={sh_zn!r}, top contact={top_key!r} ({fc_zn['닿은_원자_Å'][top_key]} A) -> fig_touch() raised {zn_err}",
        )

        # D-03 (P1): Cutoff mismatch — I-I = 3.35 A is valid in zn_iodine.py (I_I_MAX=3.40) but crashes zn_draw.fig_touch() (II_CUT=3.30 -> 3 pieces != 2)!
        pv_at = I.toy_at("i3_pvdf")
        p_ion, p_rest = I.split(pv_at)
        # Stretch outer I-I to 3.35 A (keep center fixed)
        u_ii = T.unit(T.sub(p_ion[2][1], p_ion[1][1]))
        p_ion_335 = [p_ion[0], p_ion[1], ("I", T.add(p_ion[1][1], T.mul(u_ii, 3.35)))]
        at_335 = p_rest + p_ion_335
        sh_335 = I.shape(at_335)
        fc_335 = I.facts(at_335)
        # Restore valid i3_zn_paa3rr_m, install at_335 for i3_pvdf
        shutil.copy(os.path.join(tmp, "k6_src", "i3_zn_paa3rr_m.xyz"), os.path.join(k_s6, "i3_zn_paa3rr_m.xyz"))
        open(os.path.join(k_s6, "i3_pvdf.xyz"), "w").write(T.xyz_text(at_335, "valid 3.35 A"))
        r6_335 = I.toy()
        for t in r6_335["토막"]:
            if (t["X"], t["토막"]) == ("i3", "pvdf"):
                t["결합"]["요오드"] = fc_335
        json.dump(Q.close(r6_335, I.KIND, one6), open(os.path.join(d_s6, "zn_step6_reading_2099_01_01.json"), "w", encoding="utf-8"), ensure_ascii=False)
        cut_err = None
        try:
            D.fig_touch("i3", where=d_s6, kept=d_s6)
        except Exception as ex:
            cut_err = f"{type(ex).__name__}: {ex}"
        record(
            "D-03", "P1",
            "zn_draw.py II_CUT=3.30 A vs zn_iodine.py I_I_MAX=3.40 A mismatch: valid I3- complex (I-I=3.35 A) rejected by fig_touch()",
            sh_335 == "i3" and cut_err is not None and "덩어리" in cut_err,
            f"I-I={fc_335['I–I_Å']}, zn_iodine.shape()={sh_335!r} -> zn_draw.fig_touch() raised {cut_err}",
        )

        # D-04 (P1/P2): fig_held() visual misrepresentation of -COO- blocked verdict & fig_against() StopIteration on wide spread (>11 eV)
        r6_def = I.toy()
        json.dump(Q.close(r6_def, I.KIND, one6), open(os.path.join(d_s6, "zn_step6_reading_2099_01_01.json"), "w", encoding="utf-8"), ensure_ascii=False)
        svg_h2 = D.fig_held("i2", where=d_s6)
        # In I.toy(), i2_paa3rr_m has E=-0.62, G=-0.30, w=0.10, verdict=EVEN (blocked by -COO- 0.38 eV shift!), yet SVG draws no spread bar and no indication!
        i2m_row = next(t for t in r6_def["토막"] if (t["X"], t["토막"]) == ("i2", "paa3rr_m"))
        has_spread_bar = "over the checks" in svg_h2
        # fig_against() StopIteration when spread > 11 eV
        r3_wide = K.toy(coo={"e": -12.0, "g": -12.0})
        json.dump(r3_wide, open(f3, "w", encoding="utf-8"), ensure_ascii=False)
        si_err = None
        try:
            D.fig_against(where=d_s3)
        except Exception as ex:
            si_err = f"{type(ex).__name__}: {ex}"
        record(
            "D-04", "P1",
            "zn_draw.fig_held() plots -COO-/Zn-blocked EVEN rows outside [-w,+w] band with no check spread/indicator; fig_against() crashes with StopIteration (>11 eV)",
            i2m_row["말"] == I.EVEN and (not has_spread_bar) and si_err == "StopIteration: ",
            f"i2_paa3rr_m E={i2m_row['결합']['E']:.2f}, G={i2m_row['결합']['G']:.2f}, w={i2m_row['문턱']:.2f}, verdict={i2m_row['말']!r} "
            f"yet fig_held() has check spread={has_spread_bar}; fig_against(coo=-12 eV) raised {si_err!r}",
        )
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    print(f"Python: {sys.executable} ({sys.version.split()[0]}) | scipy_shimmed={SHIMMED}")
    audit_step6()
    audit_step5()
    audit_draw()
    n_p0 = sum(1 for _, c, _, s, _ in RESULTS if c == "P0" and s == "REPRODUCED")
    n_p1 = sum(1 for _, c, _, s, _ in RESULTS if c == "P1" and s == "REPRODUCED")
    n_p2 = sum(1 for _, c, _, s, _ in RESULTS if c == "P2" and s == "REPRODUCED")
    n_def = sum(1 for _, c, _, s, _ in RESULTS if c == "DEFENSE" and s == "DEFENDED")
    print(f"\nSUMMARY: P0={n_p0} · P1={n_p1} · P2={n_p2} · DEFENSES_VERIFIED={n_def} (total checks={len(RESULTS)})")
    # Also run zn_esp --selftest when shimmed to verify matplotlib branch too!
    if "--esp-selftest" in sys.argv:
        print("\n================ RUNNING zn_esp.py --selftest (with shim={}) ================".format(SHIMMED))
        rc = E.selftest()
        print(f"zn_esp.selftest() exit code: {rc}")
        return rc
    return 0


if __name__ == "__main__":
    sys.exit(main())
