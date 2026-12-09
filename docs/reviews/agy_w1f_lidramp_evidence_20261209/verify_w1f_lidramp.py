#!/usr/bin/env python3
"""Independent verification script for W1F-LRP-1209 (lid (a') Stage 1 + Wave 1F preregistration).

Constraints enforced:
- Does NOT import lidramp_compare.py (independent recomputation + AST inspection only).
- Repo-only, deterministic across runs and platforms, zero host paths/timestamps/timings, LF output.
- No remote server access, no GPU/MPM time integration.
"""

from __future__ import annotations

import ast
import hashlib
import inspect
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
BCFIX = REPO / "docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209"
W1F = REPO / "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209"
NOTE = REPO / "docs/collab/agy_to_claude/20261209-0625_wave1f-lidramp-and-prereg.md"
SCRIPTS = REPO / "scripts"

EXPECTED_CODE_SHA256 = {
    "suyoung_3d_am_benchmark.py": "452af29b167ca9c5a64759c18519d91b115749c3469ca3ab4f8dbac9524e0e3a",
    "suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
    "additives.py": "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a",
}

EXPECTED_STAGE1_SHA256 = {
    "lidramp_stage1_20261209.json": "ba82185b06f0185aa94320934f79f4d007943ca8adc068d49982e64ea9b695b7",
    "lidramp_stage1_screen_20261209.txt": "4f64179a2ffd5bf0f09ce45cb2bf51ee37e6712f6407c04eafeebbf18a9b1247",
    "lidramp_local_bitcheck_20261209.json": "c117a2e9c3dda42792cb5fbb142a69c1dc69deaf571a54f92e946df2dd597cb8",
}

RECORDED_GATES = {
    "L0": dict(steps_load=3140, phi_at_target=0.47734, max_rise_mpa=82.62, q12=[17, 0, 0, 0]),
    "A1": dict(steps_load=4400, phi_at_target=0.58396, max_rise_mpa=14.18, q12=[0, 0, 4, 0]),
}

A_PRIME_ARMS = ("R15L", "R2L", "R1S", "R2S")
PREDICT_ONSET_Q = {"R15L": 2, "R2L": 1, "R1S": 3, "R2S": 1}
LOCK_ALPHA = 0.01


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def binom_tail(k: int, n: int, p: float = 0.25) -> float:
    return sum(math.comb(n, i) * (p ** i) * ((1.0 - p) ** (n - i)) for i in range(k, n + 1))


def parse_md_float(tok: str) -> float:
    s = tok.replace("\u2212", "-").replace("`", "").replace("*", "").strip()
    return float(s)


def check_v1() -> None:
    print("=== [V1] FILE SHA-256, PRODUCER PIN, & lidramp_compare.py --selftest ===")
    assert "lidramp_compare" not in sys.modules, "lidramp_compare must not be imported"
    in_scope = [
        BCFIX / "lidramp_stage1_20261209.json",
        BCFIX / "lidramp_stage1_screen_20261209.txt",
        BCFIX / "lidramp_local_bitcheck_20261209.json",
        BCFIX / "lidramp_stage1_report_20261209.md",
        W1F / "preregistration.md",
        NOTE,
    ]
    for p in in_scope:
        raw = p.read_bytes()
        h = sha256_bytes(raw)
        exp = EXPECTED_STAGE1_SHA256.get(p.name)
        status = "MATCH" if (exp is None or h == exp) else "MISMATCH"
        if exp is not None:
            assert h == exp, f"SHA-256 mismatch for {p.name}: {h} != {exp}"
        print(f"  FILE {p.name:44s} bytes={len(raw):6d} sha256={h} {status}")

    for fname, exp in EXPECTED_CODE_SHA256.items():
        h = sha256_file(SCRIPTS / fname)
        assert h == exp, f"Producer SHA-256 mismatch for {fname}: {h} != {exp}"
        print(f"  CODE {fname:44s} sha256={h} MATCH")

    r = subprocess.run(
        [sys.executable, str(BCFIX / "lidramp_compare.py"), "--selftest"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0 and "OK (0 problems)" in r.stdout, f"selftest failed: rc={r.returncode} out={r.stdout!r}"
    print(f"  SELFTEST lidramp_compare.py --selftest rc={r.returncode} out={r.stdout.strip()!r}")


def check_v2() -> dict:
    print("\n=== [V2] Q1: INDEPENDENT STAGE-1 RECOMPUTATION & REPORT/SCREEN CROSS-CHECK ===")
    s1_path = BCFIX / "lidramp_stage1_20261209.json"
    s1_txt = s1_path.read_text(encoding="utf-8")
    s1 = json.loads(s1_txt)
    rep_txt = (BCFIX / "lidramp_stage1_report_20261209.md").read_text(encoding="utf-8")
    scr_txt = (BCFIX / "lidramp_stage1_screen_20261209.txt").read_text(encoding="utf-8")

    # 1. Producer SHA-256 inside JSON
    for k, exp in EXPECTED_CODE_SHA256.items():
        assert s1["code_sha256"][k] == exp, f"JSON code_sha256 mismatch for {k}"

    # 2. Independent arm metric recomputation
    arm_order = ("L0", "A1", "R1L", "R15L", "R2L", "R1S", "R2S")
    mismatches = []
    max_tail_err = 0.0
    for name in arm_order:
        m = s1["arms"][name]["metrics"]
        any_lock_48 = False
        for row in m["by_threshold"]:
            q = row["quarters"]
            n = sum(q)
            if n != row["n"]:
                mismatches.append(f"{name} thr={row['thr_mpa']} n={n}!={row['n']}")
            ft = binom_tail(q[0], n) if n else 1.0
            qi = max(range(4), key=lambda i: q[i])
            at = min(1.0, 4.0 * binom_tail(q[qi], n)) if n else 1.0
            b3 = bool(n >= 4 and ft < LOCK_ALPHA)
            al = bool(n >= 4 and at < LOCK_ALPHA)
            max_tail_err = max(max_tail_err, abs(ft - row["first_quarter_tail"]), abs(at - row["any_quarter_tail_x4"]))
            if abs(ft - row["first_quarter_tail"]) > 1e-15 or abs(at - row["any_quarter_tail_x4"]) > 1e-15:
                mismatches.append(f"{name} thr={row['thr_mpa']} tail diff")
            if b3 != row["b3_locked"] or al != row["any_quarter_locked"] or (qi + 1) != row["top_quarter"]:
                mismatches.append(f"{name} thr={row['thr_mpa']} flag diff")
            if row["thr_mpa"] in (4.0, 8.0) and al:
                any_lock_48 = True
        pl = m["phase_lock"]
        lock_ind = bool(any_lock_48 or pl["perm_p"] < LOCK_ALPHA)
        if lock_ind != m["lock_any"]:
            mismatches.append(f"{name} lock_any diff")
        qm_n = sum(x["n"] for x in m["quarter_means"])
        if qm_n != m["n_load_rows"] - 1:
            mismatches.append(f"{name} qm_n={qm_n}!={m['n_load_rows'] - 1}")
        t4, t8, t12, t20 = m["by_threshold"]
        dom4 = t4["top_quarter"] if t4["n"] else None
        if dom4 != m["dominant_quarter_ge4"]:
            mismatches.append(f"{name} dom4 diff")
        qmeans = [x["mean_mpa"] for x in m["quarter_means"]]
        print(
            f"  ARM {name:4s} steps={m['steps']} phi={m['phi_at_target']:.5f} "
            f"p_tb={m['p_top_at_target_gpa']:.5f}/{m['p_bot_at_target_gpa']:.5f} M1={m['max_rise_mpa']:.2f} "
            f"| >=4:{t4['n']}{t4['quarters']}({t4['any_quarter_tail_x4']:.3e}) "
            f">=8:{t8['n']}{t8['quarters']}({t8['any_quarter_tail_x4']:.3e}) "
            f">=12:{t12['n']}{t12['quarters']} >=20:{t20['n']} "
            f"| R={pl['r']:.6f} ph={pl['mean_phase']:.4f} p={pl['perm_p']:.4g} lock={lock_ind} "
            f"tgt=({m['target_phase']['d_after']:.4f},Q{m['target_phase']['quarter']}) qm={qmeans}"
        )

    # 3. Independent gate recomputation (G1, G2, G3)
    for gname, aname in (("G1", "L0"), ("G2", "A1")):
        m = s1["arms"][aname]["metrics"]
        t12 = next(x for x in m["by_threshold"] if x["thr_mpa"] == 12.0)
        got = dict(
            steps_load=m["steps"][0],
            phi_at_target=m["phi_at_target"],
            max_rise_mpa=m["max_rise_mpa"],
            q12=t12["quarters"],
        )
        want = RECORDED_GATES[aname]
        ok = got == want
        assert s1["gates"][gname]["ok"] == ok and s1["gates"][gname]["got"] == got and s1["gates"][gname]["want"] == want
        diff_mpa = round(got["max_rise_mpa"] - want["max_rise_mpa"], 4)
        print(f"  GATE {gname} ({aname}) ok={ok} max_rise_diff={diff_mpa:+.2f} MPa other_fields_exact={got['steps_load']==want['steps_load'] and got['phi_at_target']==want['phi_at_target'] and got['q12']==want['q12']}")

    g3 = s1["gates"]["G3"]
    assert g3["ok"] is True and g3["receipt_diff_keys"] == [] and g3["npz_diff_members"] == [] and g3["npz_only_in_r1l"] == ["lid_ramp_cells", "lid_ramp_shape"]
    print(f"  GATE G3 ok={g3['ok']} diff_keys={g3['receipt_diff_keys']} diff_npz={g3['npz_diff_members']} only_r1l={g3['npz_only_in_r1l']}")
    assert s1["decision"] == {"status": "TECH_HOLD", "reasons": ["G1", "G2"], "candidates": []}
    print(f"  OFFICIAL_DECISION {s1['decision']}")

    # 4. Conditional §11-5 rule (excluding G1/G2 1-ULP cross-CPU gate)
    a1_m1 = s1["arms"]["A1"]["metrics"]["max_rise_mpa"]
    cands = []
    for x in A_PRIME_ARMS:
        m = s1["arms"][x]["metrics"]
        removed = not m["lock_any"]
        smaller = bool(m["max_rise_mpa"] < a1_m1)
        held = bool(m["dominant_quarter_ge4"] == PREDICT_ONSET_Q[x] and m["lock_any"])
        if removed and m["reached_target"]:
            cands.append(x)
        print(
            f"  COND_RULE {x:4s} removed={removed} smaller_than_a1={smaller} "
            f"M1={m['max_rise_mpa']:.2f} dom4=Q{m['dominant_quarter_ge4']} pred=Q{PREDICT_ONSET_Q[x]} "
            f"onset_held={held} perm_p={m['phase_lock']['perm_p']:.4g}"
        )
    cond_status = "A_PRIME_CANDIDATE" if cands else "A_PRIME_NO_REMOVAL"
    assert cond_status == "A_PRIME_NO_REMOVAL" and cands == []
    print(f"  COND_DECISION status={cond_status} candidates={cands} recompute_mismatches={len(mismatches)} max_tail_err={max_tail_err:.3e}")
    assert not mismatches

    # 5. Programmatic report & screen-log cross-check against JSON
    scr_checked = 0
    for name in arm_order:
        m = s1["arms"][name]["metrics"]
        t4, t8, t12 = m["by_threshold"][0], m["by_threshold"][1], m["by_threshold"][2]
        expected_line = (
            f"ARM {name:9s} steps {m['steps']} phi {m['phi_at_target']} max_rise {m['max_rise_mpa']} MPa \u00b7 "
            f">=4 {t4['n']} {t4['quarters']} \u00b7 >=8 {t8['n']} {t8['quarters']} \u00b7 >=12 {t12['n']} {t12['quarters']} \u00b7 "
            f"R {m['phase_lock']['r']} phase {m['phase_lock']['mean_phase']} p {m['phase_lock']['perm_p']:.4g} \u00b7 "
            f"lock_any {m['lock_any']} \u00b7 target {m['target_phase']}"
        )
        assert expected_line in scr_txt, f"Screen log line mismatch for {name}"
        scr_checked += 1

    # Report table §3-1 row check (all 7 arms)
    rep_rows_checked = 0
    for line in rep_txt.splitlines():
        if not line.startswith("| `"):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        arm_col = cols[0].strip("`")
        if arm_col not in arm_order or len(cols) < 12:
            continue
        m = s1["arms"][arm_col]["metrics"]
        t4, t8, t12 = m["by_threshold"][0], m["by_threshold"][1], m["by_threshold"][2]
        # steps
        steps_parsed = [int(x) for x in re.findall(r"\d+", cols[2])]
        assert steps_parsed == m["steps"], f"Report steps mismatch {arm_col}"
        # phi
        assert abs(parse_md_float(cols[3]) - m["phi_at_target"]) == 0.0
        # p_top / p_bot
        pt_s, pb_s = cols[4].split("/")
        assert abs(parse_md_float(pt_s) - m["p_top_at_target_gpa"]) == 0.0
        assert abs(parse_md_float(pb_s) - m["p_bot_at_target_gpa"]) == 0.0
        # M1
        m1_num = parse_md_float(re.search(r"[\d.]+", cols[5]).group(0))
        assert abs(m1_num - m["max_rise_mpa"]) == 0.0
        # M4 >=4 and >=8 counts, quarters, rounded p*4
        for col_txt, trow in ((cols[6], t4), (cols[7], t8)):
            n_val = int(re.match(r"(\d+)", col_txt).group(1))
            q_vals = [int(x) for x in re.search(r"\[([0-9,]+)\]", col_txt).group(1).split(",")]
            p_str = re.search(r"\(`([^`]+)`", col_txt).group(1)
            assert n_val == trow["n"] and q_vals == trow["quarters"]
            p_rep = float(p_str)
            p_ref = trow["any_quarter_tail_x4"]
            rel = abs(p_rep - p_ref) / max(p_ref, 1e-30)
            assert rel < 0.006, f"Report p*4 mismatch {arm_col} {p_rep} vs {p_ref}"
        # M3 >=12
        n12 = int(re.match(r"(\d+)", cols[8]).group(1))
        q12 = [int(x) for x in re.search(r"\[([0-9,]+)\]", cols[8]).group(1).split(",")]
        assert n12 == t12["n"] and q12 == t12["quarters"]
        # M6 R, mean_phase, perm_p
        m6_nums = re.findall(r"[0-9.eE+-]+", cols[9].replace("`", "").replace("*", ""))
        assert abs(float(m6_nums[0]) - round(m["phase_lock"]["r"], 4)) <= 1e-4
        assert abs(float(m6_nums[1]) - round(m["phase_lock"]["mean_phase"], 4)) <= 1e-4
        p_ref_m6 = m["phase_lock"]["perm_p"]
        assert abs(float(m6_nums[2]) - p_ref_m6) / max(p_ref_m6, 1e-30) < 1e-3
        # lock_any & target_phase
        assert str(m["lock_any"]) in cols[10]
        tp_m = re.match(r"([0-9.]+)\s*\(Q(\d)\)", cols[11])
        assert abs(float(tp_m.group(1)) - m["target_phase"]["d_after"]) < 1e-9
        assert int(tp_m.group(2)) == m["target_phase"]["quarter"]
        rep_rows_checked += 1

    # Report M5 quarter means check (lines 89-94)
    qm_checked = 0
    for line in rep_txt.splitlines():
        if "Q1 `" not in line:
            continue
        arms_here = re.findall(r"`(L0|A1|R1L|R15L|R2L|R1S|R2S)`", line)
        qvals = [parse_md_float(x) for x in re.findall(r"Q[1-4]\s+`([^`]+)`", line)]
        assert len(qvals) == 4
        for a in arms_here:
            ref = [x["mean_mpa"] for x in s1["arms"][a]["metrics"]["quarter_means"]]
            assert qvals == ref, f"Report M5 quarter_means mismatch {a}: {qvals} vs {ref}"
            qm_checked += 1

    assert scr_checked == 7 and rep_rows_checked == 7 and qm_checked == 7
    print(f"  CROSS_CHECK screen_arms={scr_checked}/7 report_table_arms={rep_rows_checked}/7 report_M5_arms={qm_checked}/7 ERROR=0")

    # 6. P3-01 provenance check: raw trace rows cited in report L49-51 absent from committed JSON
    raw_tokens = ("3020", "3040", "0.04876", "0.13137", "2840", "2860", "0.09456", "0.10875")
    present = [t for t in raw_tokens if t in s1_txt]
    print(f"  P3-01_RAW_TRACE_TOKENS_IN_STAGE1_JSON present={present} (0/{len(raw_tokens)} in committed JSON)")
    assert present == []
    return s1


def check_v3() -> None:
    print("\n=== [V3] Q2: BITCHECK CROSS-HOST COMPARISON & lidramp_compare.py AST BUG AUDIT ===")
    lb_cont = json.loads((BCFIX / "lidramp_bitcheck_20261209.json").read_text(encoding="utf-8"))
    lb_loc = json.loads((BCFIX / "lidramp_local_bitcheck_20261209.json").read_text(encoding="utf-8"))
    assert lb_cont["all_pass"] is True and lb_loc["all_pass"] is True
    for cid in ("D0", "D1", "D2"):
        cc, lc = lb_cont["cases"][cid], lb_loc["cases"][cid]
        same_host_c = (cc["a"]["state_npz_sha256"] == cc["b"]["state_npz_sha256"]) if cid != "D2" else (cc["compare"]["verdict"] == "IDENTICAL_EXCEPT_RAMP_KEYS")
        same_host_l = (lc["a"]["state_npz_sha256"] == lc["b"]["state_npz_sha256"]) if cid != "D2" else (lc["compare"]["verdict"] == "IDENTICAL_EXCEPT_RAMP_KEYS")
        cross_host_same_a = cc["a"]["state_npz_sha256"] == lc["a"]["state_npz_sha256"]
        assert same_host_c and same_host_l and not cross_host_same_a
        print(
            f"  {cid}: cont={cc['compare']['verdict']}({cc['a']['state_npz_sha256'][:16]}) "
            f"| loc={lc['compare']['verdict']}({lc['a']['state_npz_sha256'][:16]}) "
            f"| same_host_ok=True cross_host_npz_equal={cross_host_same_a}"
        )

    # AST audit of lidramp_compare.py (NO import!)
    src = (BCFIX / "lidramp_compare.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    decide_tech_hold_keys = None
    out_write_line = None
    next_ref_line = None
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "decide":
            for sub in ast.walk(node):
                if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id == "dict":
                    kw = {k.arg: k.value for k in sub.keywords}
                    if "status" in kw and isinstance(kw["status"], ast.Constant) and kw["status"].value == "TECH_HOLD":
                        decide_tech_hold_keys = sorted(kw.keys())
                        decide_tech_hold_line = sub.lineno
        if isinstance(node, ast.FunctionDef) and node.name == "main":
            for sub in ast.walk(node):
                if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) and sub.func.attr == "write_text":
                    out_write_line = sub.lineno
                if isinstance(sub, ast.Subscript) and isinstance(sub.slice, ast.Constant) and sub.slice.value == "next":
                    next_ref_line = sub.lineno
    assert decide_tech_hold_keys == ["candidates", "reasons", "status"]
    assert "next" not in decide_tech_hold_keys
    assert out_write_line is not None and next_ref_line is not None and out_write_line < next_ref_line
    print(
        f"  AST_AUDIT decide_TECH_HOLD line={decide_tech_hold_line} keys={decide_tech_hold_keys} "
        f"| write_text line={out_write_line} < decision['next'] line={next_ref_line} (JSON complete before KeyError)"
    )


def check_v4(s1: dict) -> None:
    print("\n=== [V4] Q3/Q4: R2S M4-VS-M6, n=4 IMPOSSIBILITY, & DOUBLE-CLAMPING Mach^(1/3) SHARPENING ===")
    r2s_p4 = 4.0 * binom_tail(12, 24, 0.25)
    n4_min_x4 = 4.0 * binom_tail(4, 4, 0.25)
    n4_b3 = binom_tail(4, 4, 0.25)
    n5_min_x4 = 4.0 * binom_tail(5, 5, 0.25)
    print(f"  R2S >=4 [10,12,2,0]: 4*binom_tail(12,24,0.25)={r2s_p4:.6f} >= 0.01 (M4 pass) vs M6 perm_p=0.0002 < 0.01 (lock)")
    print(
        f"  P2-03_N4_IMPOSSIBILITY: n=4 b3={n4_b3:.6f} (<0.01 True) | "
        f"4*binom_tail(4,4)={n4_min_x4:.6f} (<0.01 {n4_min_x4 < 0.01}) | "
        f"4*binom_tail(5,5)={n5_min_x4:.6f} (<0.01 {n5_min_x4 < 0.01})"
    )
    assert n4_b3 < 0.01 and not (n4_min_x4 < 0.01) and (n5_min_x4 < 0.01)

    sys.path.insert(0, str(SCRIPTS))
    import suyoung_3d_am_benchmark as bm

    clk15 = bm.compute_3way_physical_clock_schedule(
        am_model="full_mpm", lx_um=2.5, d_se_um=1.0, cells_per_d_se=8,
        e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25,
        platen_mach=0.015, dens_gen="lab20261014",
    )
    dz15 = clk15["v_wall"] * clk15["dt"] * 20.0
    dz25 = dz15 / 6.0

    def sim_double_clamp(dz: float, w: float, shape: str) -> tuple[float, float, float]:
        k, z, v = 20.0, 20.0 + 0.5 * w, 1.0
        imps, zs = [], []
        for _ in range(int(math.ceil(w / dz)) + 5):
            z -= dz
            t = min(max((k + 0.5 * w - z) / w, 0.0), 1.0)
            c = t if shape == "linear" else t * t * (3.0 - 2.0 * t)
            i1 = c * v
            v *= (1.0 - c)
            i2 = c * v
            v *= (1.0 - c)
            imps.append(i1 + i2)
            zs.append(k + 0.5 * w - z)
        a = np.asarray(imps, dtype=np.float64)
        za = np.asarray(zs, dtype=np.float64)
        cum = np.cumsum(a)
        return (
            float(za[int(np.argmax(a))]),
            float(za[int(np.searchsorted(cum, 0.5))]),
            float(za[int(np.searchsorted(cum, 0.9))]),
        )

    print(f"  CLOCK_M0.015 dz_per_substep={dz15:.6f} dx (per cell={1.0/dz15:.1f} steps) | M0.0025 dz={dz25:.6f} dx ({1.0/dz25:.1f} steps)")
    r2s_ratio = None
    for aname, w, sh, d_on in (
        ("A1",   1.0, "linear",     0.50),
        ("R15L", 1.5, "linear",     0.25),
        ("R2L",  2.0, "linear",     0.00),
        ("R1S",  1.0, "smoothstep", 0.50),
        ("R2S",  2.0, "smoothstep", 0.00),
    ):
        pk15, s50_15, s90_15 = sim_double_clamp(dz15, w, sh)
        pk25, s50_25, s90_25 = sim_double_clamp(dz25, w, sh)
        obs = s1["arms"][aname]["metrics"]["phase_lock"]["mean_phase"]
        pred_ph = (d_on + pk15) % 1.0
        lag = (obs - pred_ph + 0.5) % 1.0 - 0.5
        if aname == "R2S":
            r2s_ratio = s90_15 / s90_25
        print(
            f"  DOUBLE_CLAMP {aname:4s} (W={w:.1f} {sh:10s}) d_on={d_on:.2f} | "
            f"M0.015 pk={pk15:.4f} s90={s90_15:.4f} pred={pred_ph:.4f} obs={obs:.4f} lag={lag:+.4f} | "
            f"M0.0025 pk={pk25:.4f} s90={s90_25:.4f} s90_ratio={s90_15/s90_25:.3f}x"
        )
    assert r2s_ratio is not None and r2s_ratio > 1.80
    print(f"  P2-03_R2S_SHARPENING M0.015->M0.0025 s90 shrinks by {r2s_ratio:.3f}x (theory 6^(1/3)={6.0**(1/3):.3f}x)")


def check_v5() -> None:
    print("\n=== [V5] Q4: 16-OFFSET ALGEBRA, n_se=2555, k_floor<2 COUNTEREXAMPLE (P2-02), & 7:6 RAMP META ===")
    offs = (0.0, 0.25, 0.5, 0.75)
    s0 = {(x, y) for x in offs for y in offs}
    s05 = {((x + 0.5) % 1.0, (y + 0.5) % 1.0) for x, y in s0}
    s125 = {(round((x + 0.125) % 1.0, 6), round((y + 0.125) % 1.0, 6)) for x, y in s0}
    assert s05 == s0 and len(s125 & s0) == 0
    print(f"  OFFSET16 (O+0.5)==O -> {s05 == s0} | (O+0.125)&O == empty -> {len(s125 & s0) == 0}")

    sys.path.insert(0, str(SCRIPTS))
    import suyoung_3d_am_benchmark as bm

    for sd in (101, 202, 303):
        pk = bm.generate_composite_3d_packing(
            lx_um=20.0, ly_um=20.0, lz_um=18.0, d_am_um=6.0, d_se_um=1.0,
            am_wt_frac=0.80, n_am_target=16, seed=sd, dens_gen="lab20261014",
        )
        assert pk["n_am"] == 16 and pk["n_se"] == 2555
        print(f"  PACKING seed={sd} n_am={pk['n_am']} n_se={pk['n_se']} pack_sha256={pk['pack_sha256'][:16]}...")

    for c in (6, 8, 10, 12):
        nx = int(round(20.0 * c))
        dx = 1.0 / nx
        z_base = max(2, int(round(0.5 * c)))
        k_fl = bm.resolve_k_floor(z_base, 0.0)
        z_fl_box = (z_base + 0.0) * dx
        assert float(k_fl) * dx == float(z_fl_box)
        print(f"  FLOOR_EXACT {c:2d}c z_base={z_base} k_floor={k_fl} exact_mul_eq={float(k_fl) * dx == float(z_fl_box)}")

    # P2-02 counterexample: test CLI RUN_3WAY refusal timing using a deterministic dummy taichi hook
    harness = r"""
import importlib.abc, importlib.machinery, sys, types
events = []
class Loader(importlib.abc.Loader):
    def create_module(self, spec):
        events.append("IMPORT_TAICHI")
        return types.ModuleType("taichi")
    def exec_module(self, module):
        pass
class Hook(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path, target=None):
        if name == "taichi":
            return importlib.machinery.ModuleSpec("taichi", Loader())
        return None
sys.meta_path.insert(0, Hook())
sys.path.insert(0, sys.argv[1])
import suyoung_3d_am_benchmark as bm
orig_prep = bm.prepare_shifted_3way_initial_state
def wrapped_prep(*a, **kw):
    events.append("ENTER_PACKING")
    return orig_prep(*a, **kw)
bm.prepare_shifted_3way_initial_state = wrapped_prep
try:
    rc = bm.main(sys.argv[2:])
    print(f"RESULT rc={rc} exc=None events={events}")
except Exception as e:
    print(f"RESULT rc=UNCAUGHT exc={type(e).__name__}:{e} events={events}")
"""
    cases = [
        ("nonint_sz", ["RUN_3WAY", "--name", "t", "--am-model", "full_mpm", "--lx", "10.0", "--ly", "10.0", "--lz", "10.0", "--d-am", "3.0", "--d-se", "1.0", "--n-am", "4", "--cells", "8", "--floor-bc", "k_floor", "--grid-origin-shift", "0", "0", "0.5", "--arch", "cpu"]),
        ("kfloor_lt2_4c", ["RUN_3WAY", "--name", "t", "--am-model", "full_mpm", "--lx", "10.0", "--ly", "10.0", "--lz", "10.0", "--d-am", "3.0", "--d-se", "1.0", "--n-am", "4", "--cells", "4", "--floor-bc", "k_floor", "--grid-origin-shift", "0", "0", "-1", "--arch", "cpu"]),
    ]
    for label, cli_args in cases:
        r = subprocess.run([sys.executable, "-c", harness, str(SCRIPTS)] + cli_args, capture_output=True, text=True, check=False)
        out_line = [ln for ln in r.stdout.splitlines() if ln.startswith("RESULT ")][-1]
        print(f"  P2-02_CLI {label:14s} -> {out_line}")
        if label == "nonint_sz":
            assert "rc=2" in out_line and "events=[]" in out_line
        else:
            assert "rc=UNCAUGHT" in out_line and "IMPORT_TAICHI" in out_line and "ENTER_PACKING" in out_line and "k_floor=1 < 2" in out_line

    # Receipt vs NPZ BC member counts (5 vs 4 without ramp; 7 vs 6 with R2S ramp; floor_plane_k=-1 sentinel)
    m_a = bm.make_bc_fix_meta("k_floor", "linear", 4, 1.0 / 160.0)
    m_r2s = bm.make_bc_fix_meta("k_floor", "linear", 4, 1.0 / 160.0, 2.0, "smoothstep")
    m_lid_only = bm.make_bc_fix_meta("legacy", "linear", -1, 1.0 / 160.0)
    with tempfile.TemporaryDirectory() as td:
        for tag, meta in (("kfloor+linear(a)", m_a), ("kfloor+R2S(B)", m_r2s), ("legacy+linear", m_lid_only)):
            p = Path(td) / f"{tag}.npz"
            bm.save_benchmark_state_npz(
                p,
                se_pts_load=np.zeros((2, 3), dtype=np.float32),
                se_pts_ul=np.zeros((2, 3), dtype=np.float32),
                se_gids=np.array([0, 1], dtype=np.int64),
                se_fids=np.array([0, 1], dtype=np.int32),
                am_centers_load_box=np.zeros((1, 3), dtype=np.float32),
                am_centers_ul_box=np.zeros((1, 3), dtype=np.float32),
                am_radii_box=np.array([0.1], dtype=np.float32),
                z_floor_box=0.025, z_after_load=0.5, z_bed_ul_um=10.0,
                dx=1.0 / 160.0, lx_um=20.0, ly_um=20.0, lz_um=18.0, nx=160, ny=160,
                pvol_se_box=1e-6, bc_fix_meta=meta,
            )
            with np.load(p, allow_pickle=False) as z:
                bc_npz_keys = [k for k in z.files if k in ("bc_fix_generation", "floor_bc", "lid_bc", "floor_plane_k", "floor_plane_box", "lid_ramp_cells", "lid_ramp_shape")]
                fk_val = int(z["floor_plane_k"][0])
            print(f"  BC_META {tag:17s} receipt_keys={len(meta)} {list(meta.keys())} | npz_members={len(bc_npz_keys)} {bc_npz_keys} floor_plane_k_npz={fk_val}")
            if tag == "kfloor+linear(a)":
                assert len(meta) == 5 and len(bc_npz_keys) == 4
            elif tag == "kfloor+R2S(B)":
                assert len(meta) == 7 and len(bc_npz_keys) == 6
            elif tag == "legacy+linear":
                assert meta["floor_plane_k"] is None and fk_val == -1


def check_v6() -> None:
    print("\n=== [V6] Q6: P2-01 LAYER-2 .npz PAYLOAD VS SEED REGENERATION, DTYPE, & T13 AUDIT ===")
    sys.path.insert(0, str(SCRIPTS))
    import suyoung_3d_am_benchmark as bm

    sig_prep = list(inspect.signature(bm.prepare_shifted_3way_initial_state).parameters.keys())
    sig_npz = list(inspect.signature(bm.save_benchmark_state_npz).parameters.keys())
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "full_mpm_sample.npz"
        bm.save_benchmark_state_npz(
            p,
            se_pts_load=np.zeros((4, 3), dtype=np.float32),
            se_pts_ul=np.zeros((4, 3), dtype=np.float32),
            se_gids=np.array([0, 1, 2, 2554], dtype=np.int64),
            se_fids=np.array([0, 1, 2, 3], dtype=np.int32),
            am_centers_load_box=np.zeros((1, 3), dtype=np.float32),
            am_centers_ul_box=np.zeros((1, 3), dtype=np.float32),
            am_radii_box=np.array([0.15], dtype=np.float32),
            z_floor_box=0.025, z_after_load=0.5, z_bed_ul_um=10.0,
            dx=1.0 / 160.0, lx_um=20.0, ly_um=20.0, lz_um=18.0, nx=160, ny=160,
            pvol_se_box=1e-6, pvol_am_box=1e-6,
            am_pts_load=np.zeros((4, 3), dtype=np.float32),
            am_pts_ul=np.zeros((4, 3), dtype=np.float32),
            am_gids=np.array([0, 0, 0, 0], dtype=np.int32),
            sid_vox_load=np.zeros((2, 2, 2), dtype=np.uint8),
            sid_vox_ul=np.zeros((2, 2, 2), dtype=np.uint8),
            vox_se_gid_load=np.array([[[-1, 0], [1, 2554]], [[0, -1], [-1, 2]]], dtype=np.int64),
            vox_se_gid_ul=np.array([[[-1, 0], [1, 2554]], [[0, -1], [-1, 2]]], dtype=np.int64),
        )
        with np.load(p, allow_pickle=False) as z:
            keys = sorted(z.files)
            se_gids_dtype = str(z["se_gids"].dtype)
            vox_gid_dtype = str(z["vox_se_gid_load"].dtype)
            has_se_grain_id_key = "se_grain_id" in z.files
            has_init_se = any("init" in k for k in z.files)
            missing_regen_keys = [k for k in ("d_se_um", "am_wt_frac", "n_am_target", "d_am_um", "am_clear_um", "se_clear_um") if k not in z.files]

    prereg_txt = (W1F / "preregistration.md").read_text(encoding="utf-8")
    l183 = [ln for ln in prereg_txt.splitlines() if "T1`" in ln and "T14`" in ln][0]
    t_ids_in_prereg = re.findall(r"`(T\d+)`", l183)
    print(f"  NPZ_COUNT={len(keys)} has_init_key={has_init_se} has_se_grain_id_key={has_se_grain_id_key}")
    print(f"  NPZ_DTYPE se_gids={se_gids_dtype} vox_se_gid_load={vox_gid_dtype} (doc claims se_grain_id int64)")
    print(f"  MISSING_SEED_REGEN_KEYS_IN_NPZ={missing_regen_keys}")
    print(f"  PREPARE_INIT_PARAMS={sig_prep}")
    print(f"  PREREG_L183_TESTS={t_ids_in_prereg} T13_present={'T13' in t_ids_in_prereg} T2_present={'T2' in t_ids_in_prereg} T8_present={'T8' in t_ids_in_prereg}")
    assert not has_init_se and not has_se_grain_id_key
    assert se_gids_dtype == "int32" and vox_gid_dtype == "int32"
    assert "d_se_um" in missing_regen_keys and "am_wt_frac" in missing_regen_keys
    assert "T13" not in t_ids_in_prereg


def check_v7() -> None:
    print("\n=== [V7] Q5 (W1ES0-P201/P301) & Q8 PUBLIC-REPO HYGIENE SWEEP ===")
    prereg_txt = (W1F / "preregistration.md").read_text(encoding="utf-8")
    p201_markers = [
        ("P201_#1_TEST_ONLY", "TEST_ONLY*"),
        ("P201_#2_tool_sha256", "sha256_file(__file__)"),
        ("P201_#3_case_plan", "case_plan_sha256"),
        ("P201_#4_producer_3files", "WAVE1F_PRODUCER_SHA256"),
        ("P201_#5_inputs_after", "sha256_after"),
        ("P201_#6_derived_recompute", "results[]"),
        ("P301_LF", 'newline="\\n"'),
    ]
    for tag, needle in p201_markers:
        present = needle in prereg_txt
        assert present, f"Missing {tag} ({needle}) in preregistration.md"
        print(f"  Q5_CONTRACT {tag:26s} present={present}")

    home_pat = "/" + "home" + "/[A-Za-z0-9._-]+"
    bad_pats = [
        ("host_path_or_email", re.compile(r"[A-Za-z]:\\Users\\|[A-Za-z]:/Users/|" + home_pat + r"|@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")),
        ("ip_addr", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
        ("model_id", re.compile(r"\b(?:claude|gpt|gemini)-\d", re.I)),
        ("bt64", re.compile(r"`[0-9a-f]{64}`")),
    ]
    practice_shas = ("398d2fbc0", "48c47dae0", "5ed9a7a33")
    targets = [
        BCFIX / "lidramp_stage1_report_20261209.md",
        BCFIX / "lidramp_stage1_screen_20261209.txt",
        BCFIX / "lidramp_stage1_20261209.json",
        BCFIX / "lidramp_local_bitcheck_20261209.json",
        W1F / "preregistration.md",
        NOTE,
    ]
    for p in targets:
        raw = p.read_bytes()
        txt = raw.decode("utf-8")
        cr = raw.count(b"\r")
        hits = [(pname, m.group(0)) for pname, pat in bad_pats for m in pat.finditer(txt)]
        sha_hits = [s for s in practice_shas if s in txt]
        assert cr == 0 and not hits and not sha_hits, f"Hygiene failure in {p.name}: cr={cr} hits={hits} shas={sha_hits}"
        print(f"  HYGIENE {p.name:44s} CR={cr} HITS=0 AGY_SHA=0 OK")


def main() -> int:
    check_v1()
    s1 = check_v2()
    check_v3()
    check_v4(s1)
    check_v5()
    check_v6()
    check_v7()
    print("\nALL_CHECKS_DONE status=OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
