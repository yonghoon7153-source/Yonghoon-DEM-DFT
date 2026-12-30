#!/usr/bin/env python3
"""probe_tools_adversarial.py — Adversarial test suite across all 5 Zn judging tools (+ zn_bind).
ZERO raw binder/iodine energies touched. Only synthetic records + open Step 4 reading.
"""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
import copy, json, math, os, sys

REPO = _REPO_ROOT
sys.path.insert(0, os.path.join(REPO, "tools/zn"))

import zn_chain as C
import zn_rank as R
import zn_strip as P
import zn_iodine as I
import zn_esp as E
import zn_bind as B

nan, inf = float("nan"), float("inf")
results = []

def record(tool, tid, sev, title, got, expected, bug_confirmed):
    status = "BUG_CONFIRMED" if bug_confirmed else "GUARDED_OK"
    results.append((tool, tid, sev, status, title, got, expected))
    print(f"[{tool:9s} | {tid:4s} | {sev:2s} | {status:13s}] {title}")
    print(f"    got     : {got}")
    print(f"    expected: {expected}")

# === PART 1: zn_chain ===
W = {"h2o": (-76.0, -76.0), "w6": (-2236.0, -2235.0), "w5w1": (-2235.99, -2234.99)}
KNOWN = {
    "a" * 64: ("zn_step2A", {n: 120 for n in C.NEED if "2r" not in n}),
    "b" * 64: ("zn_step2B", {n: 120 for n in C.NEED if "2r" in n}),
    "c" * 64: ("zn_step2C", {"zn_paa3rr_m": 240, "i3_paa3rr_m": 240}),
    "d" * 64: ("zn_step2D_dup", {"zn_paa3rr_m": 120}),
}
CALM = {(1, "h"): 0.10, (2, "h"): 0.06, (3, "h"): 0.05, (1, "m"): -0.50, (2, "m"): -0.44, (3, "m"): -0.43}

def c_rec(n, e, g, wid_card=0.01, wid_red=0.0, drop=None, left=()):
    return {
        "종": n,
        "고른_것": {} if n == "i3" else {"줄임": {"훑기_폭_eV": wid_red}, "카드": {"훑기_폭_eV": wid_card}},
        "버린_것": drop or {},
        "답": None if drop else {"이름표": "A1", "E": e, "G": g},
        "남은_잡": list(left),
    }

def c_world(ex=None, bind_e=None, bind_g=None, **kw):
    ex = ex if ex is not None else CALM
    L = [c_rec("i3", -893.0, None)]
    for (n, s), x in ex.items():
        c = f"{C.CHAIN[n]}_{s}"
        e = -300.0 * n - (0.5 if s == "h" else 0.0)
        g = e + 0.1 * n
        be = -0.10 if bind_e is None else bind_e.get((n, s), -0.10)
        bg = 0.0 if bind_g is None else bind_g.get((n, s), 0.0)
        L += [
            c_rec(c, e, g),
            c_rec("zn_" + c, e + W["w6"][0] - W["h2o"][0] + (x - 0.2) / C.EV, g + W["w6"][1] - W["h2o"][1] + (x - C.W_STD) / C.EV),
            c_rec("i3_" + c, e - 893.0 + be / C.EV, e - 893.0 + bg / C.EV),
        ]
    L = [dict(r, **kw.get(r["종"], {})) for r in L]
    return [
        {"schema": "zn_funnel_read/v1", "seal_sha256": k * 64, "species": [r for r in L if ("2r" in r["종"]) == (k == "b")]}
        for k in "ab"
    ]

print("=== PART 1: zn_chain.py ===")
base_ans = next(r for d in c_world() for r in d["species"] if r["종"] == "zn_paa3rr_m")["답"]
r1 = C.read(c_world(zn_paa3rr_m={"고른_것": {"줄임": {"훑기_폭_eV": 0.0}, "카드": {"훑기_폭_eV": False}}}), KNOWN, W)
r1b = C.read(c_world(zn_paa3rr_m={"답": {**base_ans, "G": True}}), KNOWN, W)
record("zn_chain", "C1", "P1", "bool (False in width, True in G) bypasses finite check (zn_chain.py:72)", f"wid=False->{r1['말'][:15]} | G=True->{r1b['말'][:15]}", "Refuse bool", r1["말"].startswith("사슬 3") and r1b["말"].startswith("사슬 4"))

r2 = C.read(c_world(zn_paa3rr_m={"고른_것": {"줄임": {"훑기_폭_eV": 0.0}, "카드": {"훑기_폭_eV": -0.50}}}), KNOWN, W)
record("zn_chain", "C2", "P1", "Negative search width (-0.50 eV) accepted (zn_chain.py:72,141)", r2["말"], "Refuse negative width", r2["말"].startswith("사슬 3"))

W_nan = {"h2o": (nan, nan), "w6": (-2236.0, -2235.0), "w5w1": (-2235.99, -2234.99)}
r3 = C.read(c_world(), KNOWN, W_nan)
record("zn_chain", "C3", "P0", "NaN in water ref w silently freezes at chain 3 (zn_chain.py:110,129)", f"{r3['말'][:30]} | dG={r3['변화_2→3_eV']['교환 ΔG –COOH']}", "Refuse NaN in w", r3["말"].startswith("사슬 3"))

docs_dbl = c_world()
orig_sp = copy.deepcopy(next(r for d in docs_dbl for r in d["species"] if r["종"] == "zn_paa3rr_m"))
orig_sp["고른_것"]["카드"]["훑기_폭_eV"] = 0.40
docs_dbl.append({"schema": "zn_funnel_read/v1", "seal_sha256": "c" * 64, "species": [orig_sp]})
r4 = C.read(docs_dbl, KNOWN, W)
record("zn_chain", "C4", "P1", "Doubled species with 0.40 eV residual width (8x LIMIT) freezes at chain 3 (zn_chain.py:141)", r4["말"], "Cannot certify |Δ|<=0.05 under 0.40 eV width", r4["말"].startswith("사슬 3"))

r5a = C.read(c_world(zn_paa3rr_m={"고른_것": {"줄임": {"훑기_폭_eV": 0.30}, "카드": {"훑기_폭_eV": 0.01}}}), KNOWN, W)
r5b = C.read(c_world(zn_paa3rr_m={"고른_것": {"줄임": {"훑기_폭_eV": None}, "카드": {"훑기_폭_eV": 0.01}}}), KNOWN, W)
record("zn_chain", "C5", "P1", "'줄임' width=0.30 or None completely ignored by zn_chain.py:71", f"0.30->{r5a['말'][:15]} | None->{r5b['말'][:15]}", "Check both rules", r5a["말"].startswith("사슬 3") and r5b["말"].startswith("사슬 3"))

docs_3 = copy.deepcopy(docs_dbl)
dup_sp = copy.deepcopy(orig_sp); dup_sp["고른_것"]["카드"]["훑기_폭_eV"] = 0.01
docs_3.append({"schema": "zn_funnel_read/v1", "seal_sha256": "d" * 64, "species": [dup_sp]})
r6 = C.read(docs_3, KNOWN, W)
record("zn_chain", "C6", "P1", "Duplicate K=120 set after K=240 bypasses old['K']==new['K'] guard (zn_chain.py:79-82)", f"merged={r6['두_배로_늘린_종']['zn_paa3rr_m']['세트']}", "Refuse duplicate K=120", "zn_step2D_dup" in r6["두_배로_늘린_종"]["zn_paa3rr_m"]["세트"])

ex_a = {**CALM, (2, "h"): 0.10, (3, "h"): 0.15, (2, "m"): -0.44, (3, "m"): -0.40}
ex_b = {**CALM, (2, "h"): 0.10, (3, "h"): 0.05, (2, "m"): -0.44, (3, "m"): -0.46}
ra, rb = C.read(c_world(ex_a), KNOWN, W), C.read(c_world(ex_b), KNOWN, W)
record("zn_chain", "C7", "P2", "IEEE-754/Eh roundtrip at exact ±0.05 eV flips verdict (+0.05 -> chain 4, -0.05 -> chain 3) (zn_chain.py:129)", f"0.15-0.10={ra['변화_2→3_eV']['교환 ΔG –COOH']:+.17f}->{ra['말'][:11]} | 0.05-0.10={rb['변화_2→3_eV']['교환 ΔG –COOH']:+.17f}->{rb['말'][:11]}", "Consistent boundary (both <= 0.05)", ra["말"][:4] != rb["말"][:4])

r8 = C.read(c_world(bind_e={(2, "h"): -0.10, (3, "h"): -0.11}, bind_g={(2, "h"): 0.00, (3, "h"): 0.20}), KNOWN, W)
record("zn_chain", "C8", "P1", "I3- ΔG shifts +0.20 eV (2->3) while ΔE shifts -0.01 eV -> freezes at 3 (zn_chain.py:112,121)", r8["말"], "Check I3- ΔG convergence too", r8["말"].startswith("사슬 3"))

docs_g = c_world(i3_paa3rr_h={"답": None, "버린_것": {"opt A1": "꼴이 바뀜 (i3_away)"}, "고른_것": {"줄임": {"훑기_폭_eV": 0.0}, "카드": {"훑기_폭_eV": nan}}})
docs_g = [dict(d, species=[dict(r, **({"답": None, "버린_것": {"opt A1": "꼴이 바뀜 (i3_away)"}} if r["종"] == "i3_paa2r_h" else {})) for r in d["species"]]) for d in docs_g]
r9 = C.read(docs_g, KNOWN, W)
w_leak = r9["표_eV"]["사슬 3 –COOH"]["폭"]["I3"]
record("zn_chain", "C9", "P2", "gone=True species with NaN width leaks NaN past `if a and` guard (zn_chain.py:72)", f"말={r9['말'][:15]} | 폭={w_leak!r}", "Refuse NaN width", isinstance(w_leak, float) and math.isnan(w_leak))

# === PART 2: zn_rank & zn_bind ===
print("\n=== PART 2: zn_rank.py & zn_bind.py ===")
def V_rank(coo=-0.80, acid=0.05, pvdf=0.35, cell=0.12, bias=0.0, other=0.04, w_comp=0.02, w_lig=0.01):
    v = {n: dict.fromkeys(R.K, 0.0) | {"폭": 0.0} for n in ("w6", "h2o", "w5_out1", "so4_w6x")}
    v["so4_w5_out1"] = {**dict.fromkeys(R.K, (B.EXP - bias) / P.EV), "폭": 0.01}
    for (_, ns), e in zip(R.BINDERS, (coo, acid, pvdf, cell)):
        for i, n in enumerate(ns):
            v[n] = {**dict.fromkeys(R.K, 0.0), "폭": w_lig}
            v[R.cplx(n)] = {k: (e + i * other - (P.STD_W if k == "G" else 0)) / P.EV for k in R.K} | {"폭": w_comp}
    return v

def pair_say(v, pair=("PAA –COOH", "PVDF")):
    return next(x for x in R.judge(v)["순서"] if (x["앞"], x["뒤"]) == pair)

v_q9a_1 = V_rank(bias=0.60, coo=-0.30)
v_q9a_2 = copy.deepcopy(v_q9a_1); v_q9a_2["so4_w5_out1"]["폭"] = 0.70
record("zn_rank", "Q9a", "P0", "Sulfate check passes more easily as width grows (zn_rank.py:225)", f"w=0.01: bias={R.lean(v_q9a_1):.2f}->{pair_say(v_q9a_1, ('PAA –COO⁻','PVDF'))['말']} | w=0.70: bias={R.lean(v_q9a_2):.2f}->{pair_say(v_q9a_2, ('PAA –COO⁻','PVDF'))['말']}", "Conservative worst-case shift / never certify 0 under high noise", R.lean(v_q9a_2) == 0.0)

v_q9b = V_rank(acid=0.05, other=0.01); v_q9b["zn_paa3mm_h"]["폭"] = 0.40
record("zn_rank", "Q9b", "P0", "Competing PAA tacticity +0.01 eV higher with 0.40 eV width ignored (zn_rank.py:213-214)", f"reported 폭={R.table(v_q9b)['PAA –COOH']['폭']} -> {pair_say(v_q9b)['말']}", "Propagate competing tacticity width", R.table(v_q9b)["PAA –COOH"]["폭"] == 0.02)

v_q9c_1 = {**V_rank(), "paa3rr_h_w4_out1": dict.fromkeys(R.K, 0.0) | {"G": -0.10 / P.EV, "폭": 0.90}, "pvdf_w4_out1": dict.fromkeys(R.K, 0.0) | {"폭": 0.90}}
v_q9c_2 = {**V_rank(), "paa3rr_h_w4_out1": dict.fromkeys(R.K, 0.0) | {"G": -0.10 / P.EV, "폭": None}, "pvdf_w4_out1": dict.fromkeys(R.K, 0.0) | {"폭": None}}
record("zn_rank", "Q9c", "P0", "Condition ⑥ (5+1) reads sign with width=0.90 > |diff|=0.10 OR width=None (zn_rank.py:214,247-250)", f"w=0.90->{pair_say(v_q9c_1)['말']} | w=None->{pair_say(v_q9c_2)['말']}", "Block when w5 >= |diff| or w5 is None", pair_say(v_q9c_1)["말"] == "앞이 낫다" and pair_say(v_q9c_2)["말"] == "앞이 낫다")

def mk_raw_rec(n, e=0.0, g=0.0, hy=0.0, rz=0.0, wid_red=0.01, wid_card=0.01, ans=True, drop=None):
    return {
        "종": n, "남은_잡": [], "버린_것": drop or {},
        "고른_것": {"줄임": {"훑기_폭_eV": wid_red}, "카드": {"훑기_폭_eV": wid_card}},
        "답": None if not ans else {"E": e, "G": g, "폭": wid_card},
        "덧잡": {"hy": {"됨": True, "E": hy}, "rz": {"됨": True, "E": rz}},
    }

step4_stub = {"종": [mk_raw_rec(n, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0) for n in ("h2o", "w6", "w5_out1")]}
_orig_known = B.known
B.known = lambda step4=None: {"w6": {"E": 0.0, "G": 0.0, "반지름E": 0.0, "혼성E": 0.0, "폭": 0.0}, "coo": {"E": 0.0, "G": 0.0, "반지름E": 0.0, "혼성E": 0.0, "폭": 0.0}}
try:
    doc_imag = {"종": [
        mk_raw_rec("pvdf"), mk_raw_rec("pvdf_w5", ans=False, drop={"fq A1": "허수 모드 -45 cm⁻¹", "opt B1": "양성자 이동"}),
        mk_raw_rec("paa3rr_h"), mk_raw_rec("zn_paa3rr_h", 0.05/P.EV, (0.05-P.STD_W)/P.EV, 0.05/P.EV, 0.05/P.EV),
        mk_raw_rec("paa3mm_h"), mk_raw_rec("zn_paa3mm_h", 0.09/P.EV, (0.09-P.STD_W)/P.EV, 0.09/P.EV, 0.09/P.EV),
    ]}
    j_imag = R.judge(R.values(step4_stub, doc_imag))
    pvdf_row = j_imag["바인더"]["PVDF"]
    p_imag = next(x for x in j_imag["순서"] if (x["앞"], x["뒤"]) == ("PAA –COOH", "PVDF"))
    record("zn_rank", "R1", "P0", "Imaginary-mode/proton-transfer failure in pvdf_w5 misclassified as 'fell off first shell' (zn_rank.py:189,207)", f"PVDF={pvdf_row} | 순서={p_imag['말']} ({p_imag['까닭']})", "Refuse ('손으로 본다'), NOT '떨어진다'", pvdf_row.get("떨어짐") == ["pvdf"])

    doc_lf = {"종": [mk_raw_rec("pvdf", ans=False, drop={"fq A1": "허수 모드 -50 cm⁻¹"}), mk_raw_rec("pvdf_w5", 0.35/P.EV, (0.35-P.STD_W)/P.EV, 0.35/P.EV, 0.35/P.EV)]}
    j_lf = R.judge(R.values(step4_stub, doc_lf))
    record("zn_rank", "R1b", "P0", "Free-ligand total failure (pvdf 답=None) silently reported as '아직' (zn_rank.py:211)", f"PVDF={j_lf['바인더']['PVDF']}", "Refuse ('손으로 본다')", "아직" in j_lf["바인더"]["PVDF"])

    doc_wm = {"종": [
        mk_raw_rec("pvdf", wid_red=0.01, wid_card=None),
        mk_raw_rec("pvdf_w5", 0.35/P.EV, (0.35-P.STD_W)/P.EV, 0.35/P.EV, 0.35/P.EV, wid_red=0.01, wid_card=None),
        mk_raw_rec("paa3rr_h"), mk_raw_rec("zn_paa3rr_h", 0.05/P.EV, (0.05-P.STD_W)/P.EV, 0.05/P.EV, 0.05/P.EV),
        mk_raw_rec("paa3mm_h"), mk_raw_rec("zn_paa3mm_h", 0.09/P.EV, (0.09-P.STD_W)/P.EV, 0.09/P.EV, 0.09/P.EV),
    ]}
    v_wm = R.values(step4_stub, doc_wm)
    p_wm = pair_say(v_wm)
    record("zn_rank", "R2", "P0", "Missing '카드' width (None) silently masked by '줄임' width via zn_strip.values() (zn_rank.py:189 -> zn_strip.py:433)", f"v['pvdf_w5']['폭']={v_wm['pvdf_w5']['폭']} -> {p_wm['말']}", "폭=None -> '아직'", p_wm["말"].startswith("앞이 낫다"))
finally:
    B.known = _orig_known

v_bool = V_rank(); v_bool["pvdf_w5"]["폭"] = False; v_bool["pvdf"]["폭"] = -0.50
j_bool = pair_say(v_bool)
record("zn_rank", "R3", "P1", "bool (False) & negative width (-0.50) bypass zn_rank.sane() (zn_rank.py:180)", f"말={j_bool['말']} | thr={j_bool['문턱']}", "Refuse bool / negative width", j_bool["말"].startswith("앞이 낫다"))

v_w4 = V_rank(acid=0.00, pvdf=0.06, w_comp=0.049, w_lig=0.049)
p_w4 = pair_say(v_w4)
v_w6 = V_rank(acid=0.00, pvdf=0.15); v_w6["w6"]["폭"] = 0.20
p_w6 = pair_say(v_w6)
record("zn_rank", "R4", "P1", "4 species each w=0.049 (sum=0.196, RMS=0.098) -> thr=0.050 passes |ΔΔG|=0.06; cancelled w6 w=0.20 inflates thr (zn_rank.py:172,235)", f"4x0.049->thr={p_w4['문턱']}, {p_w4['말']} | w6=0.20->thr={p_w6['문턱']}, {p_w6['말']}", "Quadrature/sum over 4 species & exclude cancelled w6", p_w4["말"].startswith("앞이 낫다") and p_w6["말"] == "갈리지 않는다")

v_joint = V_rank(coo=-0.55, pvdf=0.00); v_joint["zn_paa3rr_m"]["반지름E"] = (-0.55 + 0.25) / P.EV
p_joint = pair_say(v_joint, ("PAA –COO⁻", "PVDF"))
record("zn_rank", "R5", "P1", "Conditions ④ (+0.25) and ⑤ (+0.38) pass separately on dG=-0.55 though combined is +0.08 eV (sign flip!) (zn_rank.py:238-242)", f"말={p_joint['말']}", "Joint ④+⑤ check", p_joint["말"].startswith("앞이 낫다"))

v_48 = V_rank(coo=-0.48, pvdf=0.00, w_comp=0.01, w_lig=0.01)
p_48 = pair_say(v_48, ("PAA –COO⁻", "PVDF"))
t_48 = p_48["차"]["G"] + R.DELTA
record("zn_rank", "R6", "P2", "Exact 0.48 eV boundary after Eh->eV roundtrip (zn_rank.py:242)", f"dG={p_48['차']['G']:.17f}, t={t_48:.17f}, 말={p_48['말']}", "갈리지 않는다", p_48["말"] != "갈리지 않는다")

v_bn = {"h2o": dict.fromkeys(B.K, 0.0)|{"폭": 0.0}, "w6": dict.fromkeys(B.K, 0.0)|{"폭": 0.0}, "so4_w6x": dict.fromkeys(B.K, 0.0)|{"폭": 0.01}, "so4_w5_out1": {"E": 0.0, "G": nan, "반지름E": 0.0, "혼성E": 0.0, "폭": 0.01}}
vb_msg = B.verdict(B.table(v_bn))
v_bwn = copy.deepcopy(v_bn); v_bwn["so4_w5_out1"]["G"] = (B.EXP + 0.05) / P.EV; v_bwn["so4_w5_out1"]["폭"] = nan
vb_wmsg = B.verdict(B.table(v_bwn))
record("zn_bind", "R7", "P0", "zn_bind.verdict() has NO NaN check (G=nan->'더 좋아한다'; 폭=nan->0.10) & omits prereg -COO- vs SO4²⁻ rule (zn_bind.py:340-349)", f"G=nan->{vb_msg[:52]} | 폭=nan->{vb_wmsg}", "Refuse NaN & implement -COO- vs SO4²⁻ rule", ("더 좋아한다" in vb_msg) and ("폭 0.10 eV 안이다" in vb_wmsg))

# === PART 3: zn_strip ===
print("\n=== PART 3: zn_strip.py ===")
good_diff = {"먼": {"기체E": -0.5, "물속E": -0.30, "물속G": -0.30, "반지름E": -0.25, "혼성E": -0.25}, "곁": {"기체E": -0.1, "물속E": -0.15, "물속G": -0.15, "반지름E": -0.15, "혼성E": -0.15}}
nan_cases = [
    ("물속E=nan", {**good_diff, "먼": {**good_diff["먼"], "물속E": nan}}, 0.02),
    ("물속G=nan", {**good_diff, "먼": {**good_diff["먼"], "물속G": nan}}, 0.02),
    ("반지름E=nan", {**good_diff, "먼": {**good_diff["먼"], "반지름E": nan}}, 0.02),
    ("혼성E=nan", {**good_diff, "먼": {**good_diff["먼"], "혼성E": nan}}, 0.02),
    ("곁.물속E=nan", {**good_diff, "곁": {**good_diff["곁"], "물속E": nan}}, 0.02),
    ("wide=nan", good_diff, nan),
]
s1_outs = {lbl: P.verdict(d_, w_) for lbl, d_, w_ in nan_cases}
record("zn_strip", "S1", "P0", "ALL 6 NaN injections silently PASS zn_strip.verdict() (zn_strip.py:473-488)", "; ".join(f"{k}=>{v[:20]}" for k, v in s1_outs.items()), "Refuse on any NaN/Inf", all("떨어진다" in v for v in s1_outs.values()))

s4_real = json.load(open(os.path.join(REPO, "db/properties/zn_step4_reading_2026_12_30.json")))
real_v = s4_real["표"]["첫_단계의_말"]
real_dn = copy.deepcopy(s4_real["표"]["첫_단계의_차 (–COO⁻ 있음 − 없음)"]); real_dn["먼"]["반지름E"] = nan
flip_v = P.verdict(real_dn, s4_real["표"]["첫_단계_종의_가장_넓은_훑기_폭"])
record("zn_strip", "S1b", "P0", "REAL Step 4 verdict flips from '가르지 못한다' to '더 쉽게 떨어진다' if 반지름E=NaN (zn_strip.py:484)", f"real='{real_v}' -> NaN='{flip_v[:35]}'", "Refuse NaN", "더 쉽게 떨어진다" in flip_v)

s4_vals = P.values(s4_real["종"])
s4_m = copy.deepcopy(s4_vals)
for n in ("w5", "coo_w5", "coo_w4"):
    s4_m[n]["폭"] = None
s4_m["coo_w4"]["반지름E"] = s4_m["coo_w4"]["반지름E"] - 0.5 / P.EV
s4_st = P.steps(s4_m, s4_m["h2o"]["기체E"] or -76.0)
record("zn_strip", "S2", "P0", "Missing width (None) on 3 of 4 first-step species silently dropped in zn_strip.steps() (zn_strip.py:468)", f"wide={s4_st['첫_단계_종의_가장_넓은_훑기_폭']} -> {s4_st['첫_단계의_말'][:38]}", "wide=None -> '아직'", s4_st["첫_단계_종의_가장_넓은_훑기_폭"] == 0.0 and "떨어진다" in s4_st["첫_단계의_말"])

d_s3 = copy.deepcopy(good_diff); d_s3["곁"] = {"기체E": 0.50, "물속E": -0.001, "물속G": 0.50, "반지름E": 0.50, "혼성E": 0.50}
v_s3 = P.verdict(d_s3, 0.02)
record("zn_strip", "S3", "P1", "2nd-shell width omitted (real coo_w4_out1=0.0536 vs reported=0.0222) & ④ ignores G/rz/hy/width (zn_strip.py:468,486)", f"real out1={s4_vals['coo_w4_out1']['폭']:.4f} vs reported={s4_real['표']['첫_단계_종의_가장_넓은_훑기_폭']:.4f} | b.E=-0.001,b.G=+0.50->{v_s3[:25]}", "Include out1 widths & check 곁 G/width", s4_vals["coo_w4_out1"]["폭"] > s4_real["표"]["첫_단계_종의_가장_넓은_훑기_폭"] and "떨어진다" in v_s3)

d_s4 = copy.deepcopy(good_diff); d_s4["먼"] = {"기체E": -0.5, "물속E": -0.25, "물속G": -0.15, "반지름E": -0.12, "혼성E": -0.25}
v_s4 = P.verdict(d_s4, 0.02)
record("zn_strip", "S4", "P1", "zn_strip checks ΔE(1.39)=-0.12 directly without shifting ΔG (-0.15+0.13=-0.02 fails 0.10!) (zn_strip.py:484)", f"verdict='{v_s4[:35]}'", "Shift ΔG by (반지름E - 물속E)", "떨어진다" in v_s4)

s5_v, s5_vb = P.verdict(good_diff, -0.50), P.verdict(good_diff, False)
s4_f = copy.deepcopy(s4_vals); s4_f["coo_w4"]["물속E"] = s4_f["coo_w4"]["물속G"] = None
s5_f = P.steps(s4_f, -76.0)["첫_단계의_말"]
record("zn_strip", "S5", "P1", "Negative/bool width accepted & failed species (답=None) emits '아직' instead of Refuse (zn_strip.py:432,475)", f"w=-0.5->{s5_v[:15]} | w=False->{s5_vb[:15]} | failed->{s5_f}", "Refuse invalid width or total failure", "떨어진다" in s5_v and "떨어진다" in s5_vb and s5_f.startswith("아직"))

# === PART 4: zn_iodine ===
print("\n=== PART 4: zn_iodine.py ===")
def V_iod(e_map=None, g_map=None, w_map=None, hy_map=None, rz_map=None, tri=-0.15):
    one_ = lambda E_, G_, **q: {**dict.fromkeys(I.K, E_ / I.EV), "G": G_ / I.EV, "D4": -0.2 / I.EV, "폭": 0.0, "SMD18_차": None, "요오드": {"I–I_Å": [2.95, 2.95], "I–I–I_°": 179.0, "닿은_원자_Å": {"F": 3.5}}, "점수": None, **q}
    v = {n: one_(0.0, 0.0, D4=0.0, 요오드=None) for n in (*I.X, "iodide", *I.PIECE)}
    v["i3"]["G"] = (tri + P.STD_1M) / I.EV
    for n, (e0, g0) in I.TOY.items():
        x = I.parse(n)["x"]
        ev, gv = (e_map or {}).get(n, e0), (g_map or {}).get(n, g0)
        hy, rz, wv = (hy_map or {}).get(n, ev), (rz_map or {}).get(n, ev), (w_map or {}).get(n, 0.02)
        v[n] = one_(ev, gv + P.STD_1M + v[x]["G"] * I.EV, 반지름E=rz / I.EV, 혼성E=hy / I.EV, 기체E=2 * ev / I.EV, 폭=wv)
    return v

_orig_again = I.again
I.again = lambda v: {}
try:
    rec_i1 = {"종": "i3_pvdf", "남은_잡": [], "버린_것": {}, "고른_것": {"줄임": {"훑기_폭_eV": 0.01}, "카드": {"훑기_폭_eV": None}}, "답": {"E": -100.0, "G": -100.0}, "덧잡": {"hy": {"됨": True, "E": -100.0}, "gs": {"됨": True, "E": -100.0, "D4": -0.01}}}
    o_i1 = I.one(rec_i1)
    record("zn_iodine", "I1", "P0", "one(r) silently drops None '카드' width when '줄임' has float width (zn_iodine.py:560)", f"폭={o_i1['폭']!r}", "폭=None -> '아직'", o_i1["폭"] == 0.01)

    rec_i2 = {"종": "pvdf", "남은_잡": [], "버린_것": {}, "고른_것": {}, "답": {"E": -500.0, "G": -499.9, "폭": 0.01}, "덧잡": {"s8": {"됨": False, "E": None, "까닭": "skipped"}, "hy": {"됨": True, "E": -500.0}, "gs": {"됨": True, "E": -500.0, "D4": -0.01}}}
    o_i2 = I.one(rec_i2)
    rec_i2c = copy.deepcopy(rec_i2); rec_i2c["답"]["G"] = None; rec_i2c["덧잡"]["s8"] = {"됨": True, "E": -500.01}
    try:
        I.one(rec_i2c); crashed = "no crash"
    except TypeError as ex:
        crashed = f"TypeError: {ex}"
    record("zn_iodine", "I2", "P0", "Failed/skipped s8 silently mixes SMD fragment with SMD18 complex & G=None+s8 crashes TypeError (zn_iodine.py:566-568)", f"s8=None->E={o_i2['E']},SMD18_차={o_i2['SMD18_차']} | G=None+s8->{crashed}", "Block when s8 missing & guard G is None", o_i2["E"] == -500.0 and o_i2["SMD18_차"] is None and "TypeError" in crashed)

    v_i3 = V_iod(e_map={"i3_paa3rr_m": +0.15}, g_map={"i3_paa3rr_m": +0.20})
    w_coo = next(x for x in I.judge(v_i3)["토막"] if x["X"] == "i3" and x["토막"] == "paa3rr_m")
    v_i3p = V_iod(e_map={"i3_pvdf": -0.15, "i3_paa3rr_m": +0.05}, g_map={"i3_pvdf": -0.05, "i3_paa3rr_m": +0.15})
    p_coo = next(x for x in I.judge(v_i3p)["짝"] if x["X"] == "i3" and {x["앞"], x["뒤"]} == {"pvdf", "paa3rr_m"})
    record("zn_iodine", "I3", "P0", "'밀려난다' for I3- + -COO- (q=-2 dianion!) has NO δ=0.38 protection & pair() skips δ when -COO- is weaker (zn_iodine.py:629-631,648)", f"word(i3,-COO-,+0.15/+0.20)='{w_coo['말']}' | pair(pvdf vs -COO-)='{p_coo['말']}'", "Symmetric δ protection for repulsion & -COO- pair direction", w_coo["말"] == "밀려난다" and p_coo["말"] in ("앞이 더 낮다", "뒤가 더 낮다"))

    rec_i4 = {"종": "i3_zn_paa3rr_m", "버린_것": {"opt A1": "꼴이 바뀜 (w4o1_O1_i3_away)", "opt B1": "꼴이 바뀜 (w3o2_-_i3_away)"}}
    lk, ls = I.lost(rec_i4)
    record("zn_iodine", "I4", "P0", "lost(r) substring '_away' misclassifies collapsed Zn shell as clean '안 붙음' (zn_iodine.py:551)", f"({lk!r}, {ls!r})", "('손으로', ...)", lk == "안 붙음")

    v_i5 = V_iod(e_map={"i3_pvdf": -0.30}, g_map={"i3_pvdf": -0.25}, w_map={"i3_pvdf": False}); v_i5["pvdf"]["폭"] = -0.50
    w_i5 = next(x for x in I.judge(v_i5)["토막"] if x["X"] == "i3" and x["토막"] == "pvdf")
    record("zn_iodine", "I5", "P1", "bool (False) & negative width (-0.50) bypass zn_iodine.sane() (zn_iodine.py:581)", f"말={w_i5['말']}, 문턱={w_i5['문턱']}", "Refuse bool / negative width", w_i5["말"] == "붙는다")

    v_i6 = V_iod(e_map={"i3_zn_paa3rr_m": -0.50, "i3_pvdf": -0.10}, g_map={"i3_zn_paa3rr_m": -0.0201, "i3_pvdf": -0.0200}, rz_map={"i3_zn_paa3rr_m": -0.30, "i3_pvdf": -0.10}, w_map={"i3_zn_paa3rr_m": 0.09, "i3_pvdf": 0.09})
    p_i6 = next(x for x in I.judge(v_i6)["짝"] if x["X"] == "i3" and {x["앞"], x["뒤"]} == {"pvdf", "zn_paa3rr_m"})
    v_i6b = V_iod(e_map={"i3_pvdf": +0.20, "i3_cell": +0.40}, g_map={"i3_pvdf": +0.30, "i3_cell": +0.50})
    p_i6b = next(x for x in I.judge(v_i6b)["짝"] if x["X"] == "i3" and {x["앞"], x["뒤"]} == {"pvdf", "cell"})
    record("zn_iodine", "I6", "P1", "pair() ignores |ΔΔG|=0.0001<<w=0.09, omits rz shift on ΔΔG (+0.20 flip!), & ranks two repelling species (zn_iodine.py:645-650)", f"dG=-0.0001,dG_rz=+0.20->{p_i6['말']} | both repel->{p_i6b['말']}", "Gate ΔΔG magnitude & shifted ΔΔG", p_i6["말"] in ("앞이 더 낮다", "뒤가 더 낮다") and p_i6b["말"] == "앞이 더 낮다")

    j_i7 = I.judge(V_iod(e_map={"i3_pvdf": -0.30}, g_map={"i3_pvdf": -0.25}, tri=-0.80))
    w_i7 = next(x for x in j_i7["토막"] if x["X"] == "i3" and x["토막"] == "pvdf")
    j_i7b = I.judge(V_iod(tri=-0.269))
    record("zn_iodine", "I7", "P2", "tri() fail (-0.80 eV) does not gate word(); TRI=-0.1682 vs prereg -0.17 flips at -0.269 (zn_iodine.py:64,658)", f"tri=-0.80: 된다={j_i7['기준']['된다']}, pvdf={w_i7['말']} | tri=-0.269: 된다={j_i7b['기준']['된다']}", "Clarify scope & -0.1682 vs -0.17", (not j_i7["기준"]["된다"]) and w_i7["말"] == "붙는다" and (not j_i7b["기준"]["된다"]))

    at_499 = [("C", [0.0,0.0,0.0]), ("H", [-1.0,0.0,0.0]), ("I", [4.99,0.0,0.0]), ("I", [7.90,0.0,0.0]), ("I", [10.81,0.0,0.0])]
    at_501 = [("C", [0.0,0.0,0.0]), ("H", [-1.0,0.0,0.0]), ("I", [5.01,0.0,0.0]), ("I", [7.92,0.0,0.0]), ("I", [10.83,0.0,0.0])]
    record("zn_iodine", "I8", "P2", "Discontinuous flip at NEAR=5.0 Å: 4.99 Å -> 'i3' (can '밀려난다') vs 5.01 Å -> 'i3_away' ('가르지 못한다') (zn_iodine.py:60,165)", f"4.99->{I.shape(at_499)!r}, 5.01->{I.shape(at_501)!r}", "Note sharp boundary sensitivity", I.shape(at_499) == "i3" and I.shape(at_501) == "i3_away")
finally:
    I.again = _orig_again

# === PART 5: zn_esp ===
print("\n=== PART 5: zn_esp.py ===")
def mk_esp(a_val=-35.0, a_rng=(-38.0, -33.0), b_val=-21.0, b_rng=(-28.0, -17.0), iso=(-38.0, -24.0), hyb=(-36.0, -23.0), qa=0, qb=0, n_a=2, n_b=2):
    row = lambda q, val, rng, n, si: {"전하": q, "배좌": n, "V_s,min": {"값": val, "배좌_사이": list(rng)}, "V_s,max": {"값": 30.0, "배좌_사이": [28.0, 32.0]}, "자리": {si: {"낮은": {"값": val, "배좌_사이": list(rng), "보인_배좌": n}}}}
    return {
        "main": {"paa_h": row(qa, a_val, a_rng, n_a, "O: COOH, C=O"), "pvdf": row(qb, b_val, b_rng, n_b, "F: C–F")},
        "iso": {"paa_h": row(qa, iso[0], (iso[0], iso[0]), 1, "O: COOH, C=O"), "pvdf": row(qb, iso[1], (iso[1], iso[1]), 1, "F: C–F")},
        "hybrid": {"paa_h": row(qa, hyb[0], (hyb[0], hyb[0]), 1, "O: COOH, C=O"), "pvdf": row(qb, hyb[1], (hyb[1], hyb[1]), 1, "F: C–F")},
    }

m_e1a, _ = E.order(mk_esp(a_val=-21.0, a_rng=(-24.0, -18.0), b_val=-35.0, b_rng=(-38.0, -33.0), iso=(nan, -30.0), hyb=(-20.0, nan)), *E.ASK)
m_e1b, _ = E.order(mk_esp(a_val=-35.0, a_rng=(-38.0, -33.0), b_val=nan, b_rng=(-28.0, -17.0), iso=(-20.0, nan), hyb=(-20.0, nan)), *E.ASK)
record("zn_esp", "E1", "P0", "NaN in iso/hybrid (side=False) OR NaN in b['값'] silently PASSES zn_esp.order() (zn_esp.py:314-319)", f"iso/hyb=nan(side=F)->'{m_e1a}' | b=nan->'{m_e1b}'", "Refuse NaN/Inf", m_e1a == "pvdf 쪽이 더 음이다" and m_e1b == "pvdf 쪽이 더 음이다")

T_nan = E.table({"paa_h": {"전하": 0, "V_s,min": -35.0, "V_s,max": 50.0, "자리": {"O: COOH, C=O": {"min": [[-35.0, 0]]}}}, "paa_h__A2": {"전하": 0, "V_s,min": nan, "V_s,max": nan, "자리": {"O: COOH, C=O": {"min": [[nan, 0]]}}}})
record("zn_esp", "E1c", "P0", "NaN in 2nd conformer swallowed by min()/max() in zn_esp.table() (zn_esp.py:283,286)", f"V_s,min={T_nan['paa_h']['V_s,min']['배좌_사이']}", "Refuse NaN", T_nan["paa_h"]["V_s,min"]["배좌_사이"] == [-35.0, -35.0])

m2t, w2t = E.order(mk_esp(a_val=-35.0, a_rng=(-38.0, -33.0), b_val=-21.0, b_rng=(-28.0, -17.0), iso=(-25.0, -25.0), hyb=(-25.0, -25.0)), *E.ASK)
m2f, w2f = E.order(mk_esp(a_val=-21.0, a_rng=(-24.0, -18.0), b_val=-35.0, b_rng=(-38.0, -33.0), iso=(-25.0, -25.0), hyb=(-25.0, -25.0)), *E.ASK)
record("zn_esp", "E2", "P0", "Asymmetric tie bug in iso/hybrid: tie (-25 vs -25) FAILS when paa_h wins, PASSES when pvdf wins! (zn_esp.py:318)", f"side=True->{m2t} | side=False->{m2f}", "Both fail on exact tie", m2t == "순서를 말하지 않는다" and m2f == "pvdf 쪽이 더 음이다")

m_e3, _ = E.order(mk_esp(a_val=-35.0, a_rng=(-10.0, -40.0), b_val=-21.0, b_rng=(-20.0, -30.0)), *E.ASK)
record("zn_esp", "E3", "P0", "Reversed [max, min] range [-10,-40] vs [-20,-30] bypasses overlap check (zn_esp.py:312)", f"말='{m_e3}'", "Refuse unsorted range", m_e3 == "paa_h 쪽이 더 음이다")

stop_e4, _ = E.wide(mk_esp(a_val=-35.0, a_rng=(-45.02, -24.98), b_val=-15.0, b_rng=(-18.0, -12.0))["main"], E.ASK)
t_e4b = mk_esp(a_val=-55.0, a_rng=(-70.0, -40.0), b_val=-15.0, b_rng=(-20.0, -10.0))
stop_e4b, _ = E.wide(t_e4b["main"], E.ASK); m_e4b, _ = E.order(t_e4b, *E.ASK)
record("zn_esp", "E4", "P1", "wide() rounds 20.04->20.0 bypassing >20.0 stop gate; & spread=30.0 doesn't block order() (zn_esp.py:326,485)", f"spread=20.04->stop={stop_e4} | spread=30.0->stop={len(stop_e4b)}, order='{m_e4b}'", "Compare raw >20.0 & gate order on stop", len(stop_e4) == 0 and len(stop_e4b) > 0 and m_e4b == "paa_h 쪽이 더 음이다")

m_e5_1, _ = E.order(mk_esp(a_val=-35.0, a_rng=(-35.0, -35.0), b_val=-21.0, b_rng=(-21.0, -21.0), n_a=1, n_b=1), *E.ASK)
t_q = mk_esp(); t_q["hybrid"]["pvdf"]["전하"] = -1; m_e5_q, _ = E.order(t_q, *E.ASK)
m_b1, _ = E.order(mk_esp(a_val=-25.1, a_rng=(-26.0, -25.0), b_val=-20.1, b_rng=(-20.5, -19.5)), *E.ASK)
m_b2, _ = E.order(mk_esp(a_val=-25.3, a_rng=(-26.0, -25.0), b_val=-20.3, b_rng=(-20.5, -19.5)), *E.ASK)
record("zn_esp", "E5", "P1", "1-conf [x,x] passes; hybrid charge mismatch unguarded; float drift at exact 5.0 (zn_esp.py:309,314)", f"1-conf->{m_e5_1} | hyb_q=-1->{m_e5_q} | -25.1-(-20.1)={abs(-25.1+20.1):.17f}->{m_b1} | -25.3-(-20.3)={abs(-25.3+20.3):.17f}->{m_b2}", "Check charges in all 3 tables & guard float boundary", m_e5_q == "paa_h 쪽이 더 음이다" or m_b1 != m_b2)


# Additional ±Inf checks in zn_strip and zn_esp
v_inf_s = P.verdict({**good_diff, "먼": {**good_diff["먼"], "혼성E": -inf}}, 0.02)
m_inf_e, _ = E.order(mk_esp(a_val=-inf, a_rng=(-inf, -30.0), b_val=-20.0, b_rng=(-25.0, -15.0), iso=(-inf, -20.0), hyb=(-inf, -20.0)), *E.ASK)
record("zn_strip", "S6", "P0", "-Inf in 혼성E passes zn_strip.verdict(); -Inf in V_s passes zn_esp.order() (no isfinite guard)", f"strip(-inf)->'{v_inf_s[:28]}' | esp(-inf)->'{m_inf_e}'", "Refuse ±Inf in both tools", "떨어진다" in v_inf_s and m_inf_e == "paa_h 쪽이 더 음이다")

print("\n=== SUMMARY ===")
confirmed = [r for r in results if r[3] == "BUG_CONFIRMED"]
print(f"Total tests: {len(results)} | BUG_CONFIRMED: {len(confirmed)} | GUARDED_OK: {len(results) - len(confirmed)}")
for sev in ("P0", "P1", "P2"):
    sub = [r for r in confirmed if r[2] == sev]
    print(f"  {sev}: {len(sub)} -> {[f'{r[0]}:{r[1]}' for r in sub]}")
