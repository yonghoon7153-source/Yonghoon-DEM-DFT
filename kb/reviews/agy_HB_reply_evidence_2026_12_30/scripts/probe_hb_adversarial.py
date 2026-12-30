#!/usr/bin/env python3
"""Adversarial audit & mutation test suite for tools/doping/metal_site.py (Q7).
Operates strictly on copies in <work_dir>/; never touches __HB_REPO__.
"""
import copy
import gzip
import hashlib
import json
import math
import os
import re
import shutil
import sys
import tempfile

# Add shim for build_neb_inputs & ase.calculators.calculator (needed only by li2s_stage0_run top-level imports)
import types as _types
try:
    import ase.calculators.calculator  # noqa: F401
except ImportError:
    _ase = _types.ModuleType("ase")
    _calc = _types.ModuleType("ase.calculators")
    _cc = _types.ModuleType("ase.calculators.calculator")
    class _DummyCalc:
        pass
    _cc.Calculator = _DummyCalc
    _cc.all_changes = []
    sys.modules.setdefault("ase", _ase)
    sys.modules.setdefault("ase.calculators", _calc)
    sys.modules.setdefault("ase.calculators.calculator", _cc)
try:
    import build_neb_inputs  # noqa: F401
except ImportError:
    _bni = _types.ModuleType("build_neb_inputs")
    def _last_pwscf_segment(text):
        marker = "Program PWSCF"
        idx = text.rfind(marker)
        return text[idx:] if idx >= 0 else text
    _bni._last_pwscf_segment = _last_pwscf_segment
    sys.modules.setdefault("build_neb_inputs", _bni)
REPO = os.environ.get("REPO_ROOT", ".")
sys.path.insert(0, os.path.join(REPO, "tools/doping"))
import metal_site as MS

# REPO set above
INP_SRC = os.path.join(REPO, "db/inputs/cascade_metal_site_2026_12_29")
RAW_SRC = os.path.join(REPO, "db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901")
WORK = os.environ.get("WORK_DIR") or tempfile.mkdtemp(prefix="hb_adv_")
shutil.rmtree(WORK, ignore_errors=True)
os.makedirs(WORK, exist_ok=True)

def clone_pair(name):
    d = os.path.join(WORK, name)
    inp = os.path.join(d, "inp")
    raw = os.path.join(d, "raw")
    shutil.copytree(INP_SRC, inp)
    shutil.copytree(RAW_SRC, raw)
    return inp, raw

def write_gz(path, text):
    with open(path, "wb") as f, gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as g:
        g.write(text.encode("utf-8"))

def read_gz(path):
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        return f.read()

def edit_jsonl_gz(path, fn):
    recs = [json.loads(ln) for ln in read_gz(path).splitlines() if ln.strip()]
    recs = fn(recs)
    txt = "\n".join(json.dumps(r, ensure_ascii=False) for r in recs) + "\n"
    write_gz(path, txt)

def run_read_test(label, mutator, update_sums=True, expect_stop=True):
    inp, raw = clone_pair(label)
    mutator(inp, raw)
    if update_sums:
        MS.write_sums(inp)
        MS.write_sums(raw)
    try:
        res = MS.read_raw(inp, raw)
        status = "PASSED_NO_STOP"
        detail = f"state={res['state']} gauge_stop={res.get('gauge',{}).get('stop')} add_W={res.get('gauge',{}).get('add_W')}"
    except MS.Stop as e:
        status = "STOPPED"
        detail = str(e)
    except Exception as e:
        status = f"CRASH({type(e).__name__})"
        detail = str(e)
    flag = "OK" if ((status == "STOPPED") == expect_stop) else "FINDING!"
    print(f"[{flag:<8}] {label:<34} -> {status:<18} | {detail}")
    return status, detail

print("=" * 100)
print("PART A: MUTATION TESTS AGAINST real raw bundle via metal_site.read_raw()")
print("=" * 100)

# 1. Tampered SHA256SUMS (file edited, SHA256SUMS NOT updated)
def m_tamper_nosum(inp, raw):
    p = os.path.join(raw, "dft/Li2S__p0/x.out.gz")
    write_gz(p, read_gz(p) + " ")
run_read_test("01_tampered_raw_no_sum_update", m_tamper_nosum, update_sums=False, expect_stop=True)

# 2. Tampered raw x.out energy WITH updated SHA256SUMS (dft.jsonl unchanged -> mismatch)
def m_tamper_with_sum(inp, raw):
    p = os.path.join(raw, "dft/Li2S__p0/x.out.gz")
    t = read_gz(p)
    t = re.sub(r"(!\s+total energy\s+=\s+)(-?[\d.]+)", lambda m: m.group(1) + f"{float(m.group(2))+0.01:.8f}", t, count=1)
    write_gz(p, t)
run_read_test("02_tampered_xout_with_sum", m_tamper_with_sum, update_sums=True, expect_stop=True)

# 3. Missing file in raw (remove Li7__kd/x.out.gz)
def m_missing_file(inp, raw):
    os.remove(os.path.join(raw, "dft/Li7__kd/x.out.gz"))
run_read_test("03_missing_file_no_sum", m_missing_file, update_sums=False, expect_stop=True)

# 4. Missing Li7/kd completely (removed from both dft/ and dft.jsonl.gz, sums updated)
def m_missing_kd(inp, raw):
    shutil.rmtree(os.path.join(raw, "dft/Li7__kd"))
    edit_jsonl_gz(os.path.join(raw, "dft.jsonl.gz"), lambda rs: [r for r in rs if r["job"] != "Li7/kd"])
run_read_test("04_missing_kd_job", m_missing_kd, update_sums=True, expect_stop=False)
# Notice: if Li7/kd is missing, does read_raw report state=DFT Li7/kd (incomplete) without gauge? Let's see!

# 5. Unconverged QE SCF in x.out.gz (with matching dft.jsonl)
def m_unconv_scf(inp, raw):
    p = os.path.join(raw, "dft/Li2S__p0/x.out.gz")
    t = read_gz(p).replace("convergence has been achieved", "convergence NOT achieved after 200 iterations: stopping")
    write_gz(p, t)
run_read_test("05_unconverged_scf", m_unconv_scf, update_sums=True, expect_stop=True)

# 6. Partial occupation (-TS >= 1e-5 Ry)
def m_ts_high(inp, raw):
    p = os.path.join(raw, "dft/Li2S__p0/x.out.gz")
    t = re.sub(r"smearing contrib\. \(-TS\)\s*=\s*[-\d.]+\s*Ry", "smearing contrib. (-TS)   =      -0.00005000 Ry", read_gz(p))
    write_gz(p, t)
run_read_test("06_partial_occ_TS_5e-5", m_ts_high, update_sums=True, expect_stop=True)

# 7. NaN injected into uma.jsonl.gz (freq_THz) with updated SHA256SUMS!
def m_nan_freq(inp, raw):
    def f(rs):
        for r in rs:
            if r["task"] == "Li7/v0":
                r["freq_THz"][0][0] = float("nan")
        return rs
    edit_jsonl_gz(os.path.join(raw, "uma.jsonl.gz"), f)
run_read_test("07_nan_in_uma_freq_THz", m_nan_freq, update_sums=True, expect_stop=True)

# 8. Inf injected into uma.jsonl.gz (E of Li7/r00)
def m_inf_uma_e(inp, raw):
    def f(rs):
        for r in rs:
            if r["task"] == "Li7/r00":
                r["E"] = float("-inf")
        return rs
    edit_jsonl_gz(os.path.join(raw, "uma.jsonl.gz"), f)
run_read_test("08_neginf_in_uma_E", m_inf_uma_e, update_sums=True, expect_stop=True)

# 9. NaN injected into cost.jsonl.gz
def m_nan_cost(inp, raw):
    def f(rs):
        rs[0]["s"] = float("nan")
        return rs
    edit_jsonl_gz(os.path.join(raw, "cost.jsonl.gz"), f)
run_read_test("09_nan_in_cost_jsonl", m_nan_cost, update_sums=True, expect_stop=True)

# 10. Negative / huge imaginary frequency (-4.5 THz) at Gamma AND non-Gamma in Li7/v0!
def m_imag_freq(inp, raw):
    def f(rs):
        for r in rs:
            if r["task"] == "Li7/v0":
                r["freq_THz"][0][0] = -4.5
                r["freq_THz"][1][0] = -3.2
        return rs
    edit_jsonl_gz(os.path.join(raw, "uma.jsonl.gz"), f)
run_read_test("10_huge_imag_freq_minus4.5THz", m_imag_freq, update_sums=True, expect_stop=True)

# 11. Pressure > 2 GPa in Li7/x0 (both x.out and dft.jsonl updated coherently, no w0)
def m_high_P(inp, raw):
    p = os.path.join(raw, "dft/Li7__x0/x.out.gz")
    t = read_gz(p)
    # Replace last P= with -25.00 kbar (-2.5 GPa)
    matches = list(re.finditer(r"(P=\s*)(-?[\d.]+)", t))
    m = matches[-1]
    t = t[:m.start()] + m.group(1) + "-25.00" + t[m.end():]
    write_gz(p, t)
    # Update dft.jsonl with matching P and segs sha256!
    sha_in = MS.sha_file(os.path.join(raw, "dft/Li7__x0/x.in.gz"))
    # Wait: segs in dft.jsonl hashes UNCOMPRESSED x.in and x.out!
    h_in = hashlib.sha256(read_gz(os.path.join(raw, "dft/Li7__x0/x.in.gz")).encode("utf-8")).hexdigest()
    h_out = hashlib.sha256(t.encode("utf-8")).hexdigest()
    def f(rs):
        for r in rs:
            if r["job"] == "Li7/x0":
                r["P"] = -2.5
                r["segs"] = [h_in, h_out]
        return rs
    edit_jsonl_gz(os.path.join(raw, "dft.jsonl.gz"), f)
run_read_test("11_pressure_gt_2GPa_no_w0", m_high_P, update_sums=True, expect_stop=False)
# Notice: if P=-2.5 GPa and no w0, next_step should request DFT Li7/w0 (NOT proceed to STOP gauge!)

# 12. Gauge W > W_MAX (0.47 eV) via lowering host stability (shift host E up by +0.20 eV/cell = +0.05 eV/fu -> eps_lo ~ -0.277 -> add_W = 0.254 -> W = 0.522 > 0.47!)
def m_gauge_W_gt_max(inp, raw):
    for jn in ("host__x0", "host__kd"):
        p = os.path.join(raw, f"dft/{jn}/x.out.gz")
        t = read_gz(p)
        # Shift last ! total energy by +0.20 eV in Ry (+0.0146997288 Ry)
        dRy = 0.20 / MS.RY_EV
        matches = list(re.finditer(r"(!\s+total energy\s+=\s+)(-?[\d.]+)(\s+Ry)", t))
        m = matches[-1]
        newE = float(m.group(2)) + dRy
        t = t[:m.start()] + m.group(1) + f"{newE:17.8f}" + m.group(3) + t[m.end():]
        write_gz(p, t)
        h_in = hashlib.sha256(read_gz(os.path.join(raw, f"dft/{jn}/x.in.gz")).encode("utf-8")).hexdigest()
        h_out = hashlib.sha256(t.encode("utf-8")).hexdigest()
        job = jn.replace("__", "/")
        def f(rs, job=job, newE=newE, h_in=h_in, h_out=h_out):
            for r in rs:
                if r["job"] == job:
                    r["E"] = newE * MS.RY_EV
                    r["segs"] = [h_in, h_out]
            return rs
        edit_jsonl_gz(os.path.join(raw, "dft.jsonl.gz"), f)
run_read_test("12_gauge_W_0.52_exceeds_Wmax_0.47", m_gauge_W_gt_max, update_sums=True, expect_stop=True)

# 13. Block gap > 0.20 eV in Li7 (shift all block 1 UMA energies up by +0.30 eV) -> check if replay/next_step stops or rejects!
def m_block_gap(inp, raw):
    def f(rs):
        for r in rs:
            c, j = r["task"].split("/")
            if c == "Li7" and j[0] in "rh":
                k = int(j[1:]) % 100
                if k // 12 == 1:
                    r["E"] += 0.30
                    if "q" in r:
                        for q in r["q"]:
                            q["E"] += 0.30
        return rs
    edit_jsonl_gz(os.path.join(raw, "uma.jsonl.gz"), f)
run_read_test("13_block_gap_gt_0.20eV_at_n24", m_block_gap, update_sums=True, expect_stop=True)

# 14. Tampered Li2S_old_eV in inp/cells.json (raw unchanged) -> does unpack check run.json['inp']?
def m_tamper_cells_li2s_old(inp, raw):
    p = os.path.join(inp, "cells.json")
    c = json.load(open(p))
    c["Li2S_old_eV"] = -999.0
    json.dump(c, open(p, "w"))
run_read_test("14_tamper_inp_cells_Li2S_old", m_tamper_cells_li2s_old, update_sums=True, expect_stop=True)

# 15. Tampered raw/rules.json allow (sneak in allow=['6','gauge'] in raw while inp/rules.json doesn't have it)
def m_tamper_raw_allow(inp, raw):
    p = os.path.join(raw, "rules.json")
    r = json.load(open(p))
    r["allow"] = ["tool:ce8857d2", "redo:LiCl/p0", "gauge", "6"]
    json.dump(r, open(p, "w"))
run_read_test("15_tamper_raw_allow_ignored", m_tamper_raw_allow, update_sums=True, expect_stop=False)

# 16. NaN in x.out.gz pressure ("P=   NaN")
def m_nan_P_xout(inp, raw):
    p = os.path.join(raw, "dft/Li2S__p0/x.out.gz")
    t = re.sub(r"P=\s*-?[\d.]+", "P=        NaN", read_gz(p))
    write_gz(p, t)
run_read_test("16_nan_pressure_in_xout", m_nan_P_xout, update_sums=True, expect_stop=True)

print("\n" + "=" * 100)
print("PART B: SYNTHETIC IN-MEMORY ADVERSARIAL CHECKS (CONTROLS, left_site, stage C gate, W_MAX in gauge)")
print("=" * 100)
inp_real = MS.load_inp(INP_SRC)
# Build a full simulated run through stages G, A, B, C using MS._World!
rules_all = dict(gens=2, hop_moves=5, allow=["gauge"])
w = MS._World(inp_real, ex=MS._BASE)
run_full, kind, what, st, _ = MS._simulate(w, rules_all)
print(f"Baseline full _World simulation: kind={kind}, st={st}, what={what}")

# Test B1: Control gate Zn vs Ge (< 0.30 eV apart, and opposite sides)
w_close = MS._World(inp_real, ex=dict(MS._BASE, Zn_P=-0.20, Ge_P=-0.20))
r_cl, k_cl, wh_cl, st_cl, _ = MS._simulate(w_close, rules_all)
print(f"[OK      ] B1_controls_apart_lt_0.30        -> {k_cl} ({st_cl}) | {wh_cl}")

w_flip = MS._World(inp_real, ex=dict(MS._BASE, Zn_P=-1.50, Ge_P=+1.50))
r_fl, k_fl, wh_fl, st_fl, _ = MS._simulate(w_flip, rules_all)
print(f"[OK      ] B2_controls_opposite_sides       -> {k_fl} ({st_fl}) | {wh_fl}")

# Test B3: What if Zn_P migrates OUT of its 4b site (left_site == True) in DFT? Does next_step() stop at stage A?
w_migr = MS._World(inp_real, ex=MS._BASE)
r_m = MS.Run({}, {}, rules_all, {}, inp_real["cells"])
# Simulate step by step, shifting Zn atom in Zn_P/x0 by 2.5 A after it finishes!
for _ in range(4000):
    k, wh, s = MS.next_step(r_m)
    if k == "UMA":
        for t in wh:
            r_m.uma[t] = w_migr.uma(r_m, t)
    elif k == "DFT":
        rec = w_migr.dft(r_m, wh)
        if wh == "Zn_P/x0":
            izn = rec["sym"].index("Zn")
            rec["pos"][izn] = [rec["pos"][izn][0] + 2.5, rec["pos"][izn][1], rec["pos"][izn][2]]
        r_m.dft[wh] = rec
    else:
        break
ro_m = MS.read_out(r_m, inp_real)
print(f"[FINDING!] B3_Zn_left_site_in_next_step     -> next_step ended: {k} (stage={s}) | read_out Zn.left={ro_m['metals']['Zn']['structures']['Zn_P']['left']}, Zn.line={ro_m['metals']['Zn']['line']}, controls={ro_m.get('controls')}")

# Test B4: What if Al_P leaves its site (left_site == True) while Al and La look like different lines? Does next_step still proceed to stage C?!
w_al = MS._World(inp_real, ex=dict(MS._BASE, Al_P=-1.50, La_P=+1.50))
r_al = MS.Run({}, {}, rules_all, {}, inp_real["cells"])
for _ in range(4000):
    k, wh, s = MS.next_step(r_al)
    if k == "UMA":
        for t in wh:
            r_al.uma[t] = w_al.uma(r_al, t)
    elif k == "DFT":
        rec = w_al.dft(r_al, wh)
        if wh == "Al_P/x0":
            ial = rec["sym"].index("Al")
            rec["pos"][ial] = [rec["pos"][ial][0] + 2.5, rec["pos"][ial][1], rec["pos"][ial][2]]
        r_al.dft[wh] = rec
    else:
        break
ro_al = MS.read_out(r_al, inp_real)
print(f"[FINDING!] B4_Al_left_site_proceeds_to_C    -> next_step ended: {k} (stage={s}) | Al.left={ro_al['metals']['Al']['structures']['Al_P']['left']}, Al.line={ro_al['metals']['Al']['line']}, trivalent_order_823={ro_al['trivalent_order'][823]}")

# Test B5: What if gauge alone produces W > 0.47 (e.g. host +0.4 eV/cell higher -> eps_lo < -0.26 -> W > 0.48), and allow=['gauge']?
w_bigw = MS._World(inp_real, ex=dict(MS._BASE, host=+0.60))
r_bw = MS.Run({}, {}, dict(gens=2, hop_moves=5, allow=[]), {}, inp_real["cells"])
for _ in range(4000):
    k, wh, s = MS.next_step(r_bw)
    if k == "UMA":
        for t in wh:
            r_bw.uma[t] = w_bigw.uma(r_bw, t)
    elif k == "DFT":
        r_bw.dft[wh] = w_bigw.dft(r_bw, wh)
    else:
        break
g_bw = MS.gauge(r_bw)
print(f"[FINDING!] B5_gauge_W_gt_0.47_stop_check    -> W={MS.W_REST + g_bw['add_W']:.4f} (>0.47), gauge.stop={g_bw['stop']}, next_step STOP={wh}")

# Test B6: What if Zn is held (unconverged 48 starts) and user overrides '10' in allow, while Al & La have DIFFERENT clean lines?
r_zn = copy.deepcopy(run_full)
# Make Zn_P have block gap > 0.10 at n=48, and allow=['gauge', '10']
w_znh = MS._World(inp_real, ex=dict(MS._BASE, Al_P=-1.50, La_P=+1.50), delta={"Zn_P": {"r14": 0.5, "r26": 0.5, "r38": 0.5}})
r_znh, k_znh, wh_znh, st_znh, _ = MS._simulate(w_znh, dict(gens=2, hop_moves=5, allow=["gauge", "10"]))
print(f"[FINDING!] B6_Zn_hold_trips_AlLa_stageC     -> {k_znh} (stage={st_znh}) | {wh_znh}")

# Test B7: Check soft()['left'] docstring vs implementation (includes Gamma!)
s_test = MS.soft(dict(freq_THz=[[-1.2, 2.0, 3.0], [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]]))
print(f"[INFO    ] B7_soft_gamma_imag_left          -> {s_test}")
