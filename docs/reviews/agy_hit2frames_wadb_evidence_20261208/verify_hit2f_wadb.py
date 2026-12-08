#!/usr/bin/env python3
"""Deterministic read-only verification and counterexample suite for HIT2F-WADB-1208.

Covers:
  - Part A (hit2 K02 video-frame block): pins, block.txt freshness & bash -n,
    unit tests (A-D), NaN/Inf write_json crash counterexample (HIT2F-P2-01),
    prefix extra-row / -0.0 / header-swap checks, local bash fail-closed &
    k02f.sh edge-case tests, hygiene (A5), and scope labels (A6).
  - Part B (W_ad request 1 answer & explainer): BPM default `frame average`
    symmetric compression-break proof (WADB-P1-01), Stage 1/2/5 geometry &
    parameter arithmetic, JKR table, binder 0.1x-100x scaling, Option A-D
    calculations, numerical limits (dt, recoil speed, VGCF threshold),
    Stage 5 allowed config-only fields, canonical litdb cross-check,
    and B6/B7 hygiene & non-leakage checks.

Hard constraints respected:
  - Read-only on repository files; never touches verdict_results.json or
    W_ad 23-run reconfirmation (3) verdict metrics.
  - Zero timestamps, zero host/home paths in output -> byte-exact determinism.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import math
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
PART_A_DIR = REPO / "docs/data/suyoung_2d_k02ul_frames_20261208"
PART_B_ANS = REPO / "docs/reviews/wad_binder_screen_answer_20261208.md"
PART_B_EXP = REPO / "docs/reviews/wad_binder_force_explainer_20261208.md"


def _sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _md5_bytes(b: bytes) -> str:
    return hashlib.md5(b).hexdigest()


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(REPO), *args],
        capture_output=True,
        check=False,
    )


def run_part_a() -> None:
    print("============================================================")
    print("PART A: hit2 K02 video-frame block (A1-A6)")
    print("============================================================")
    sys.path.insert(0, str(REPO / "scripts"))
    sys.path.insert(0, str(PART_A_DIR))
    import suyoung_2d_k02ul_frames as W
    import make_block as mb
    import test_suyoung_2d_k02ul_frames as T

    # A1/A4: CODE_FILES 10/10 vs working tree and pin 7b311b1e5
    pin = W.CODE_PIN[:9]
    all_wt = True
    all_pin = True
    for rel, want in W.CODE_FILES.items():
        wt_sha = _sha256_bytes((REPO / rel).read_bytes())
        pin_res = _git("show", f"{pin}:{rel}")
        pin_sha = _sha256_bytes(pin_res.stdout) if pin_res.returncode == 0 else "MISSING"
        if wt_sha != want:
            all_wt = False
        if pin_sha != want:
            all_pin = False
    print(f"A1_CODE_FILES_COUNT={len(W.CODE_FILES)} MATCH_WT={all_wt} MATCH_PIN_{pin}={all_pin}")

    # block.txt freshness, md5, sha256, CR=0, bash -n (binary LF)
    block_bytes = (PART_A_DIR / "block.txt").read_bytes()
    k02f_bytes = (PART_A_DIR / "k02f.sh").read_bytes()
    synced = mb.tool_text_synced()
    rebuilt = mb.build(synced).encode("utf-8")
    print(
        f"A2_BLOCK_STATS md5={_md5_bytes(block_bytes)} sha256={_sha256_bytes(block_bytes)} "
        f"bytes={len(block_bytes)} lines={len(block_bytes.splitlines())} CR={block_bytes.count(b'\x0d')} "
        f"rebuilt_exact={rebuilt == block_bytes} k02f_synced={(PART_A_DIR / 'k02f.sh').read_text(encoding='utf-8') == synced}"
    )

    bash_bin = shutil.which("bash")
    if bash_bin:
        bn_blk = subprocess.run([bash_bin, "-n"], input=block_bytes, capture_output=True)
        bn_sh = subprocess.run([bash_bin, "-n"], input=k02f_bytes, capture_output=True)
        print(f"A2_BASH_N block_rc={bn_blk.returncode} k02f_rc={bn_sh.returncode}")
    else:
        print("A2_BASH_N skipped (bash unavailable)")

    # Run deterministic unit tests A, B, C (C1-C2; C3 skips without bundle), D1-D4
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for cls in (T.A_PinsAndArgs, T.B_Scripted, T.C_RealShortPrefix):
        suite.addTests(loader.loadTestsFromTestCase(cls))
    for name in ("test_D1_exact", "test_D2_first_numeric_difference", "test_D3_row_count_and_prefix", "test_D4_header_and_format"):
        suite.addTest(T.D_Compare(name))
    buf = io.StringIO()
    res = unittest.TextTestRunner(stream=buf, verbosity=0).run(suite)
    print(
        f"A1_UNITTESTS_A_TO_D4 run={res.testsRun} failures={len(res.failures)} "
        f"errors={len(res.errors)} skipped={len(res.skipped)} ok={res.wasSuccessful()}"
    )

    # A3 Counterexamples: NaN/Inf write_json crash (HIT2F-P2-01), rows=N extra rows (HIT2F-P3-01), -0.0, header swap
    cols = list(W.TRACE_COLUMNS)
    hdr = ",".join(cols) + "\r\n"
    r0 = ["0", "0.0", "INITIAL"] + ["0.0"] * (len(cols) - 3)
    r1 = ["1", "1e-6", "LOAD"] + ["1.0"] * (len(cols) - 3)
    r2 = ["2", "2e-6", "LOAD"] + ["2.0"] * (len(cols) - 3)

    def _csv(rows: list[list[str]]) -> bytes:
        return (hdr + "".join(",".join(r) + "\r\n" for r in rows)).encode("ascii")

    with tempfile.TemporaryDirectory() as td_s:
        td = pathlib.Path(td_s)
        orig_b = _csv([r0, r1])
        orig_p = td / "orig.csv"
        orig_p.write_bytes(orig_b)
        for tag in ("nan", "inf"):
            r1_bad = list(r1)
            r1_bad[3] = tag
            bad_b = _csv([r0, r1_bad])
            bad_p = td / f"new_{tag}.csv"
            bad_p.write_bytes(bad_b)
            cmp_d = W.compare_traces(bad_b, orig_b)
            fd = cmp_d["first_difference"]
            try:
                W.write_json(td / f"rc_{tag}.json", cmp_d)
                wj = "OK"
            except ValueError as exc:
                wj = f"ValueError: {exc}"
            cli = subprocess.run(
                [sys.executable, "-I", "-B", "-X", "utf8", str(REPO / "scripts/suyoung_2d_k02ul_frames.py"),
                 "compare", "--new", str(bad_p), "--orig", str(orig_p)],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            print(
                f"A3_CE_P2_01_{tag.upper()} match={cmp_d['match']} abs_diff={fd.get('abs_diff')} "
                f"rel_diff={fd.get('rel_diff')} write_json={wj!r} cli_rc={cli.returncode}"
            )

        # Extra trailing row ignored by compare_traces(rows=2)
        extra_b = _csv([r0, r1, r2])
        cmp_ex = W.compare_traces(extra_b, orig_b, rows=2)
        print(
            f"A3_CE_P3_01_EXTRA_ROWS rows=2 match={cmp_ex['match']} "
            f"rows_new={cmp_ex['rows_new']} rows_orig={cmp_ex['rows_orig']} compared={cmp_ex['rows_compared']}"
        )

        # -0.0 vs 0.0, header swap, nan vs nan, NaN vs nan
        r1_pz = list(r1); r1_pz[3] = "0.0"
        r1_nz = list(r1); r1_nz[3] = "-0.0"
        c_neg0 = W.compare_traces(_csv([r0, r1_nz]), _csv([r0, r1_pz]))
        sw_hdr = ",".join([cols[0], cols[2], cols[1]] + cols[3:]) + "\r\n"
        c_hdr = W.compare_traces((sw_hdr + ",".join(r0) + "\r\n").encode("ascii"), orig_b)
        r1_nan = list(r1); r1_nan[3] = "nan"
        r1_NaN = list(r1); r1_NaN[3] = "NaN"
        c_nn = W.compare_traces(_csv([r0, r1_nan]), _csv([r0, r1_nan]))
        c_Nn = W.compare_traces(_csv([r0, r1_NaN]), _csv([r0, r1_nan]))
        print(
            f"A3_EDGE_CASES neg0_match={c_neg0['match']} neg0_kind={c_neg0['first_difference']['kind']} "
            f"hdr_match={c_hdr['match']} hdr_kind={c_hdr['first_difference']['kind']} "
            f"nan_eq_nan={c_nn['match']} NaN_eq_nan={c_Nn['match']}"
        )

    # Local bash tests for block.txt & k02f.sh edge cases (deterministic output: no timestamps/paths)
    if bash_bin:
        b64 = base64.b64encode(block_bytes).decode("ascii")
        sh = r"""set -u
H=$(mktemp -d /tmp/agy_hit2f_XXXXXX)
trap 'rm -rf "$H"' EXIT
printf '%s' '__B64__' | base64 -d > "$H/block.txt"
HOME="$H" bash "$H/block.txt" > "$H/p.out" 2> "$H/p.err"
paste_rc=$?
echo "BASH_T1_EMPTY_HOME paste_rc=$paste_rc check_ok=$([ -e "$H/k02ul_frames_20261208/check_ok" ] && echo YES || echo NO) out=$([ -e "$H/k02ul_frames_20261208/out" ] && echo YES || echo NO) pids=$([ -e "$H/k02ul_frames_20261208/pids" ] && echo YES || echo NO) err_bytes=$(wc -c < "$H/p.err" | tr -d ' ')"

K="$H/k02ul_frames_20261208/k02f.sh"
sed '/^case "${1:-}" in/,$d' "$K" > "$H/lib.sh"

# T2: OMP_NUM_THREADS="" vs chk_threads & os.environ.setdefault
HOME="$H" OMP_NUM_THREADS="" bash -c 'source "$1"; BAD=0; chk_threads >/dev/null; echo "BASH_T2_EMPTY_OMP chk_threads_BAD=$BAD"' _ "$H/lib.sh"

# T3: cmd_verify without orig prints cached EXACT_MATCH on corrupted trace.csv, rc=0
mkdir -p "$H/r3/out/K02UL_A05_g16_s303" "$H/r3/out/K02UL_F05_g16_s303"
cp "$H/k02ul_frames_20261208/k02ul_frames.py" "$H/r3/k02ul_frames.py"
cp "$H/k02ul_frames_20261208/k02f.sh" "$H/r3/k02f.sh"
echo "EXACT_MATCH (cached)" > "$H/r3/out/K02UL_A05_g16_s303.receipt.verdict"
echo "EXACT_MATCH (cached)" > "$H/r3/out/K02UL_F05_g16_s303.receipt.verdict"
printf "corrupted\n" > "$H/r3/out/K02UL_A05_g16_s303/trace.csv"
v3=$(HOME="$H" K02F_RUN="$H/r3" PY="$(command -v python3)" bash "$H/r3/k02f.sh" verify 2>&1)
v3_rc=$?
echo "BASH_T3_VERIFY_NO_ORIG_CORRUPT rc=$v3_rc mentions_no_orig=$(printf '%s' "$v3" | grep -c '원본 trace 없음') prints_cached_exact=$(printf '%s' "$v3" | grep -c 'EXACT_MATCH (cached)')"

# T4: version prefix attacks 3.14.40 / 2.5.50 vs exact 3.14.4 2.5.5
mkdir -p "$H/fp"
printf '#!/usr/bin/env bash\necho "K02F_VERSION_PROBE 3.14.40 2.5.5"\n' > "$H/fp/p1"
printf '#!/usr/bin/env bash\necho "K02F_VERSION_PROBE 3.14.4 2.5.50"\n' > "$H/fp/p2"
printf '#!/usr/bin/env bash\necho "K02F_VERSION_PROBE 3.14.4 2.5.5"\n' > "$H/fp/p3"
chmod +x "$H/fp/p1" "$H/fp/p2" "$H/fp/p3"
b1=$(HOME="$H" PY="$H/fp/p1" bash -c 'source "$1"; BAD=0; chk_py >/dev/null; echo $BAD' _ "$H/lib.sh")
b2=$(HOME="$H" PY="$H/fp/p2" bash -c 'source "$1"; BAD=0; chk_py >/dev/null; echo $BAD' _ "$H/lib.sh")
b3=$(HOME="$H" PY="$H/fp/p3" bash -c 'source "$1"; BAD=0; chk_py >/dev/null; echo $BAD' _ "$H/lib.sh")
echo "BASH_T4_VERSION_CHECK py31440_BAD=$b1 np2550_BAD=$b2 exact_BAD=$b3"

# T5: K02F_CODE bad dir still falls back to $HOME scan
mkdir -p "$H/bad_code" "$H/other_repo/scripts"
touch "$H/other_repo/scripts/suyoung_planA_step2_driver.py"
cands=$(HOME="$H" K02F_CODE="$H/bad_code" bash -c 'source "$1"; candidates | sed "s#$2#<H>#g" | tr "\n" ","' _ "$H/lib.sh" "$H")
echo "BASH_T5_K02F_CODE_FALLBACK candidates=$cands"

# T6: cmd_verify exits rc=0 even when compare returns DIFFERENT (rc=4)
mkdir -p "$H/r6/out/K02UL_A05_g16_s303" "$H/r6/out/K02UL_F05_g16_s303"
cp "$H/k02ul_frames_20261208/k02ul_frames.py" "$H/r6/k02ul_frames.py"
echo "EXACT_MATCH (cached)" > "$H/r6/out/K02UL_A05_g16_s303.receipt.verdict"
echo "EXACT_MATCH (cached)" > "$H/r6/out/K02UL_F05_g16_s303.receipt.verdict"
printf "a\n" > "$H/r6/out/K02UL_A05_g16_s303/trace.csv"
printf "a\n" > "$H/r6/out/K02UL_F05_g16_s303/trace.csv"
printf '#!/usr/bin/env bash\necho "DIFFERENT mock_diff"\nexit 4\n' > "$H/fp/pydiff"
chmod +x "$H/fp/pydiff"
v6_out=$(HOME="$H" PY="$H/fp/pydiff" bash -c 'source "$1"; RUN="$2"; TOOLPY="$RUN/k02ul_frames.py"; orig_for(){ echo "$2/mock_orig.csv"; }; cmd_verify' _ "$H/lib.sh" "$H/r6")
v6_rc=$?
echo "BASH_T6_VERIFY_DIFF rc=$v6_rc diff_lines=$(printf '%s' "$v6_out" | grep -c 'DIFFERENT mock_diff')"
""".replace("__B64__", b64)
        bp = subprocess.run([bash_bin, "-s"], input=sh.encode("utf-8"), capture_output=True)
        for ln in bp.stdout.decode("utf-8", "replace").splitlines():
            print(ln)

    # A5 hygiene + A6 scope labels across all 12 Part A files
    part_a_files = [
        REPO / "scripts/suyoung_2d_k02ul_frames.py",
        REPO / "scripts/test_suyoung_2d_k02ul_frames.py",
        PART_A_DIR / "k02f.sh",
        PART_A_DIR / "make_block.py",
        PART_A_DIR / "block.txt",
        PART_A_DIR / "README.md",
    ] + sorted((PART_A_DIR / "evidence").glob("*"))
    hyg_pats = [
        ("email", r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
        ("ip_port", r"\b\d{1,3}(?:\.\d{1,3}){3}\b|(?<![A-Za-z0-9_]):\d{4,5}\b"),
        ("abs_home", r"(?:/home/[A-Za-z0-9_.-]+|/root/|C:\\Users\\|/Users/[A-Za-z0-9_.-]+)"),
        ("ssh_user_host", r"\bssh\s+|\b[a-z][a-z0-9_-]{2,}@[a-z0-9.-]+\b"),
    ]
    total_cr = 0
    real_hyg_hits = 0
    for p in part_a_files:
        b = p.read_bytes()
        total_cr += b.count(b"\r")
        txt = b.decode("utf-8", errors="replace")
        for pname, pat in hyg_pats:
            for ln in txt.splitlines():
                if re.search(pat, ln):
                    # Exclude negative hygiene assertions themselves in test/make_block
                    if "assertNotRegex" in ln or 're.search(r"/home/' in ln:
                        continue
                    real_hyg_hits += 1
    print(f"A5_HYGIENE files={len(part_a_files)} total_CR={total_cr} real_hyg_hits={real_hyg_hits}")
    print(
        f"A6_LABELS label={W.HEADER['label']} physics_result={W.HEADER['physics_result']} "
        f"purpose={W.PURPOSE} scope_note_has_noverdict={'판정에 쓰지 않는다' in W.SCOPE_NOTE}"
    )


def run_part_b() -> None:
    print("\n============================================================")
    print("PART B: W_ad request 1 answer & explainer (B1-B7)")
    print("============================================================")
    sys.path.insert(0, str(REPO / "scripts"))
    import carbon_peel_stage1_run as s1

    ans_lines = PART_B_ANS.read_text(encoding="utf-8").splitlines()
    exp_lines = PART_B_EXP.read_text(encoding="utf-8").splitlines()
    s2_lines = (REPO / "scripts/carbon_peel_stage2_run.py").read_text(encoding="utf-8").splitlines()
    s5_lines = (REPO / "scripts/carbon_peel_stage5_p1_closure_run.py").read_text(encoding="utf-8").splitlines()
    req3_lines = (REPO / "docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md").read_text(encoding="utf-8").splitlines()

    # WADB-P1-01 direct proof
    print("WADB_P1_01_PROOF:")
    print(f"  stage2_L105: {s2_lines[104].strip()}")
    print(f"  stage5_L450: {s5_lines[449].strip()}")
    print(f"  ans_L37_has_signed_fr: {'f_r/f_rc' in ans_lines[36] and '|f_r|/f_rc' not in ans_lines[36]}")
    print(f"  exp_L122_has_signed_fr: {'f_r/f_rc' in exp_lines[121] and '|f_r|/f_rc' not in exp_lines[121]}")
    print(f"  req03_L433_repo_fact: {req3_lines[432].strip()[:120]}")

    # WADB-P3-01 line reference check in explainer §7 L156
    print(f"WADB_P3_01_LINES stage5_L441={s5_lines[440].strip()!r} stage5_L550={s5_lines[549].strip()!r}")

    # B1: Geometry, solid volume fractions, JKR table, CNF beam, binder 1x-100x
    bed = s1.build_stage1_bed(seed=101)
    v_cb_w, v_ag_w, v_pvdf_w = 69.0 / 1.58, 23.0 / 10.49, 8.0 / 1.79
    fv_pvdf = v_pvdf_w / (v_cb_w + v_ag_w + v_pvdf_w)
    v_cnf_w, v_sbr_w = 66.7 / 1.60, 33.3 / 0.94
    fv_sbr = v_sbr_w / (v_cnf_w + v_sbr_w)
    V_agc = bed["V_agc_solid_um3"]
    V_pvdf = V_agc * (fv_pvdf / (1.0 - fv_pvdf))
    r_lo = (4.0 * 15.0 * (V_pvdf / 6888.0 * 1e9) / math.pi) ** 0.25
    r_hi = (4.0 * 35.0 * (V_pvdf / 6547.0 * 1e9) / math.pi) ** 0.25
    print(
        f"B1_BED n_total={bed['n_total']} n_cnf={bed['n_cnf']} n_cb={bed['n_cb']} n_ag={bed['n_ag']} "
        f"V_agc={V_agc:.6f} fv_pvdf={fv_pvdf*100:.3f}% fv_sbr={fv_sbr*100:.3f}% neck_rb_nm={r_lo:.2f}..{r_hi:.2f}"
    )

    radii = {1: 0.125, 2: 0.070, 3: 0.030}
    names = {1: "CNF", 2: "CB", 3: "Ag"}
    print("B1_JKR_TABLE:")
    for (t1, t2), (_Ein, _eta, _nu, gamma, Estar) in sorted(s1.PAIR_TABLE.items()):
        Rstar = radii[t1] * radii[t2] / (radii[t1] + radii[t2])
        W_val = 2.0 * gamma
        Fc = 1.5 * math.pi * Rstar * W_val
        a0 = (9.0 * math.pi * W_val * Rstar**2 / (2.0 * Estar)) ** (1.0 / 3.0)
        d0 = (a0**2) / (3.0 * Rstar)
        dpull = ((3.0 * math.pi**2 / 64.0) * (Rstar * W_val**2 / Estar**2)) ** (1.0 / 3.0)
        print(
            f"  {names[t1]}-{names[t2]:3s}: R*={Rstar*1e3:5.2f}nm E*={Estar/1e6:6.3f}GPa W={W_val/1e3:.3f} "
            f"Fc={Fc:5.2f}nN a0={a0*1e3:5.2f}nm d0={d0*1e3:5.3f}nm dpull={dpull*1e3:5.3f}nm"
        )

    # CNF beam stiffness
    E_cnf, nu_cnf, d_cnf, L_cnf = 100.0e6, 0.30, 0.250, 0.250
    G_cnf = E_cnf / (2.0 * (1.0 + nu_cnf))
    A_cnf = math.pi * (d_cnf / 2.0) ** 2
    I_cnf = math.pi * (d_cnf**4) / 64.0
    J_cnf = math.pi * (d_cnf**4) / 32.0
    print(
        f"B1_CNF_BEAM kr={E_cnf*A_cnf/L_cnf:.4e} ks={G_cnf*A_cnf/L_cnf:.4e} "
        f"kt={G_cnf*J_cnf/L_cnf:.4e} kb={E_cnf*I_cnf/L_cnf:.4e}"
    )

    # Binder 1x & Option D & b-5 ③/⑥/⑦
    frc_sbr = 5.0e3 * math.pi * (0.045**2)
    frc_pvdf = 8.0e3 * math.pi * (0.028**2)
    w_sbr = 0.5 * frc_sbr * 40.0
    w_pvdf = 0.5 * frc_pvdf * 5.0
    f_ge = 300e6 * math.pi * (35e-9) ** 2 * 1e9
    f_zh = 36e6 * math.pi * (140e-9) ** 2 * 1e9
    a0_cb = (9.0 * math.pi * 332.0 * 0.035**2 / (2.0 * s1.PAIR_TABLE[(2, 2)][4])) ** (1.0 / 3.0)
    f_ng = 70e6 * math.pi * (a0_cb * 1e-6) ** 2 * 1e9
    eps_d = 18.5 / 1780.0
    u_d = eps_d * 50.0
    f_d = 18.5e3 * math.pi * (0.028**2)
    k_d = f_d / (u_d * 1e-3)
    w_d = 0.5 * f_d * u_d
    print(
        f"B1_B3_BINDER frc_sbr={frc_sbr:.2f}nN w_sbr={w_sbr:.2f}aJ frc_pvdf={frc_pvdf:.2f}nN w_pvdf={w_pvdf:.2f}aJ "
        f"Ge={f_ge:.1f}nN Zhang={f_zh:.1f}nN Ngandjong={f_ng:.2f}nN "
        f"OptD_eps={eps_d*100:.2f}% OptD_u={u_d:.2f}nm OptD_kr={k_d:.0f} OptD_frc={f_d:.2f}nN OptD_W={w_d:.2f}aJ"
    )

    # B4: Numerical stability (dt, shear lever-arm tightening, recoil v_Ag, VGCF 1200 nN)
    r_ag = 0.030
    m_ag = (4.0 / 3.0) * math.pi * (r_ag**3) * 10.49
    I_ag = 0.4 * m_ag * (r_ag**2)
    print(f"B4_AG m_Ag={m_ag:.6e}pg I_Ag={I_ag:.6e}pg*um2")
    for s in (1, 3, 10, 30, 100):
        gb = 0.02 * math.sqrt(s)
        gb_plus_gs = (0.02 + (r_ag**2) * 1.5) * math.sqrt(s)
        dt_4 = 2.0 * I_ag / (4.0 * gb)
        dt_8 = 2.0 * I_ag / (8.0 * gb)
        dt_8_full = 2.0 * I_ag / (8.0 * gb_plus_gs)
        dt_10_full = 2.0 * I_ag / (10.0 * gb_plus_gs)
        v_ag = math.sqrt(2.0 * (0.5 * 19.70 * 0.005 * s) / m_ag)
        print(
            f"  s={s:3d}x: dt_gb(4/8)={dt_4:.2e}/{dt_8:.2e}us "
            f"dt_gb+r2gs(8/10)={dt_8_full:.2e}/{dt_10_full:.2e}us v_Ag={v_ag:.2f}m/s"
        )
    print(f"B4_VGCF_1200 sbr_x={1200.0/31.81:.2f} pvdf_x={1200.0/19.70:.2f} pull_speed_ratio={0.10/(0.01/60.0):.1f}x")

    # Stage 5 allowed non-verdict structural fields ONLY
    s5_json = json.loads((REPO / "docs/reviews/dft_carbon_peel_stage5_p1_closure_20261201/stage5_summary.json").read_text(encoding="utf-8"))
    bond_runs = [r for r in s5_json["runs"] if r.get("binder") == "bonds"]
    pouch_inter = sorted({r["binder_bridges_inter_added"] for r in bond_runs if r["pressure_branch"] == "pouch"})
    mold_inter = sorted({r["binder_bridges_inter_added"] for r in bond_runs if r["pressure_branch"] == "mold"})
    agc_all = sorted({r["binder_bridges_agc_added"] for r in bond_runs})
    mold_loc = sorted({r["break_location"] for r in bond_runs if r["pressure_branch"] == "mold"})
    print(
        f"B1_STAGE5_ALLOWED bond_runs={len(bond_runs)} pouch_inter={pouch_inter} "
        f"mold_inter={mold_inter} agc_range={min(agc_all)}..{max(agc_all)} mold_break_loc={mold_loc}"
    )

    # B2: Canonical litdb cross-check (if origin/claude/friendly-meitner-lldvar fetched)
    lit_ref = "origin/claude/friendly-meitner-lldvar"
    r_sha = _git("rev-parse", lit_ref)
    if r_sha.returncode == 0:
        lit_sha = r_sha.stdout.decode("ascii").strip()
        cards_out = _git("ls-tree", "-r", "--name-only", lit_ref, "litdb/papers/").stdout.decode("utf-8").splitlines()
        cited_cards = [
            "jeong2025_tough_adhesive_binder_shield_ncm811.md",
            "han2025_icep_conductive_elastic_binder.md",
            "devasconcelos2019_insitu_nanoindentation_nmc532_liquid_electrolyte.md",
            "devasconcelos2016_grid_indentation_nmc532_cbpvdf_composite_electrode.md",
            "kim2026_pregranulation_ptfe_dry_nca_cathode_crack_delithiation.md",
            "park2026_thiolene_sbr_binder_assb.md",
            "ge2022_xct_initial_structure_dem_calendering_nmc333.md",
            "zhang2026_xct_dem_cathode_calendering_peel_calibration.md",
            "ngandjong2021_dem_calendering_digital_twin.md",
            "sangros2019_dem_calendering_lib_electrode.md",
            "sangros2020_lib_electrode_dem_mech_elec_ionic.md",
            "varkey2026_multicontact_elastoplastic_dem.md",
            "sonzogni2024_dem_rotating_roll_calendering_binder_coated_nmc811.md",
            "kim2026_charge_engineered_cnf_binder.md",
            "lyu2025_3d_dem_drying_calendering_lib.md",
        ]
        card_set = set(cards_out)
        present = sum(1 for c in cited_cards if f"litdb/papers/{c}" in card_set)
        # Check [미확인] claims: SBR UTS and 45 C PVDF/SBR binder mechanics
        g_45 = _git("grep", "-i", "-E", r"(45\s*°C|45\s*C\b).*(PVDF|SBR|바인더|binder)|(PVDF|SBR|바인더|binder).*(45\s*°C|45\s*C\b)", lit_ref, "--", "litdb/papers/").stdout.decode("utf-8", "replace").splitlines()
        # Exclude 245 C PS and 45 um film hits
        real_45 = [l for l in g_45 if "245" not in l and "45 µm" not in l]
        park2025_exists = "litdb/papers/park2025_li_kinetics_agc_porous_interlayer_reservoir_free.md" in card_set
        niu2019_exists = "litdb/papers/niu2019_fracture_toughness_model_solids.md" in card_set
        print(
            f"B2_LITDB ref_sha={lit_sha[:12]} total_cards={len(cards_out)} cited_present={present}/{len(cited_cards)} "
            f"real_45C_binder_hits={len(real_45)} park2025_exists={park2025_exists} niu2019_exists={niu2019_exists}"
        )
    else:
        print("B2_LITDB skipped (origin/claude/friendly-meitner-lldvar not fetched)")

    # B6/B7: Hygiene & 23-run reconfirmation (3) non-leakage scan
    for name, p in [("answer", PART_B_ANS), ("explainer", PART_B_EXP)]:
        b = p.read_bytes()
        txt = b.decode("utf-8")
        email_h = len(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", txt))
        ip_h = len(re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b|(?<![A-Za-z0-9_]):\d{4,5}\b", txt))
        home_h = len(re.findall(r"(?:/home/[A-Za-z0-9_.-]+|/root/|C:\\Users\\|/Users/[A-Za-z0-9_.-]+)", txt))
        # Numeric 23-run (3) metric leak check (excluding L17 non-read disclaimer)
        v_hits = [
            i for i, ln in enumerate(txt.splitlines(), 1)
            if re.search(r"(?i)(verdict_results|w2302b|23run_refin|stage7c.*results|stage6c|stage7b.*results|stage8.*results)", ln)
        ]
        print(f"B6_B7_{name.upper()} CR={b.count(b'\x0d')} email={email_h} ip={ip_h} home={home_h} leak_hits={len(v_hits)}")


def main() -> int:
    run_part_a()
    run_part_b()
    print("\nVERIFY_HIT2F_WADB_DONE=OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
