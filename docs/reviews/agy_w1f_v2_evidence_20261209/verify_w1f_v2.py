#!/usr/bin/env python3
"""Deterministic pure-NumPy independent verification suite for W1F-V2-1209.

Scope: Suyoung 3D Wave 1F producer w1f_route_ii_bc_v2 (lid (b) two_stage_servo,
W1E-RII-P2-01/02 & W1F-LRP-P2-02 fixes, CPU check JSON cross-check, and Q1-Q5
counterexamples). Runs without Taichi so any clean Linux/Windows Python+NumPy
environment reproduces byte-identical output.

No remote servers, no GPU runs, no forbidden files, no timings or host paths.
"""
from __future__ import annotations

from decimal import Decimal
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import warnings

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_am_benchmark as bm  # noqa: E402

EXPECTED_SHA256 = {
    "scripts/suyoung_3d_am_benchmark.py": (
        "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de"
    ),
    "scripts/suyoung_3d_stage4_dev.py": (
        "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22"
    ),
    "scripts/additives.py": (
        "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a"
    ),
    "scripts/test_suyoung_3d_lid_servo_v2.py": (
        "43a498271a9bf0f5e70e80de198a69c63a3aba61d3ff9234fb666a372b2cf6e9"
    ),
    "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_v2_lid_servo_cpu_check_20261209.json": (
        "c8d107b0d434eda3b67deba248909d732eff7fda18c37ee1ca09ebd99200e09f"
    ),
    "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md": (
        "e56dd6d735efeac3da6b6c23cc61e17b89595672ca70d6f531483884f98698b8"
    ),
}

HYGIENE_FILES = tuple(EXPECTED_SHA256.keys()) + (
    "docs/reviews/agy_w1f_v2_request_20261209.md",
    "docs/collab/agy_to_claude/20261209-0920_practice03-w1f-v2-coat-r2-wad-go.md",
)

UPSTREAM_BASE_PIN = "afd05b6315a028ad68cbb7a9ecd34b26ff18227c"


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def binom_tail(k: int, n: int, p: float = 0.25) -> float:
    return sum(math.comb(n, j) * (p ** j) * ((1.0 - p) ** (n - j)) for j in range(k, n + 1))


def section(title: str) -> None:
    print(f"\n=== {title} ===")


def check_pins_and_hygiene() -> None:
    section("1. TARGET SHA-256 PINS & HYGIENE")
    all_pin_ok = True
    for rel, exp_sha in EXPECTED_SHA256.items():
        p = REPO / rel
        got = sha256_file(p)
        ok = got == exp_sha
        all_pin_ok = all_pin_ok and ok
        print(f"PIN {'OK' if ok else 'FAIL'} {rel} bytes={p.stat().st_size} sha256={got}")
    assert all_pin_ok, "SHA-256 pin mismatch"

    # Untouched files vs upstream afd05b631 (if git history available)
    for rel in (
        "scripts/suyoung_3d_stage4_dev.py",
        "scripts/additives.py",
        "scripts/mpm3d_compaction.py",
        "scripts/suyoung_3d_wave1e.py",
    ):
        r = subprocess.run(
            ["git", "-C", str(REPO), "diff", "--quiet", f"{UPSTREAM_BASE_PIN}..HEAD", "--", rel],
            capture_output=True,
        )
        print(f"DIFF_VS_UPSTREAM {rel} unchanged={r.returncode == 0}")
        assert r.returncode == 0, f"Unexpected diff on {rel}"

    for rel in HYGIENE_FILES:
        raw = (REPO / rel).read_bytes()
        cr = raw.count(b"\r")
        txt = raw.decode("utf-8")
        bt_sha = re.findall(r"`[0-9a-fA-F]{64}`", txt)
        priv_pat = re.compile(
            r"(?:[A-Za-z]:" + r"\\" + r"|/(?:ho" + r"me|mn" + r"t/[a-z])/|192\.168\.|10\.\d+\.\d+\.)"
        )
        priv_hits = priv_pat.findall(txt)
        print(f"HYGIENE {rel} CR={cr} bt_sha64={len(bt_sha)} priv_hits={len(priv_hits)}")
        assert cr == 0 and len(bt_sha) == 0 and len(priv_hits) == 0


def check_unit_tests() -> None:
    section("2. UNIT TEST SUITES (PURE-NUMPY, -W DEFAULT)")
    env = os.environ.copy()
    for k in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
        "TI_CPU_MAX_NUM_THREADS",
    ):
        env[k] = "1"
    for rel, exp_run, exp_skip in (
        ("scripts/test_suyoung_3d_lid_servo_v2.py", 6, 0),
        ("scripts/test_suyoung_3d_lid_ramp.py", 9, 0),
        ("scripts/test_suyoung_3d_bc_fix.py", 10, 4),
    ):
        mod_name = Path(rel).stem
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromName(mod_name)
        buf = io.StringIO()
        with warnings.catch_warnings(record=True) as wrec:
            warnings.simplefilter("default")
            runner = unittest.TextTestRunner(stream=buf, verbosity=0)
            res = runner.run(suite)
        n_run = res.testsRun
        n_skip = len(res.skipped)
        n_fail = len(res.failures) + len(res.errors)
        n_warn = len(wrec)
        print(
            f"UNITTEST {rel} ran={n_run} skipped={n_skip} failed={n_fail} "
            f"warnings={n_warn} ok={res.wasSuccessful()}"
        )
        assert res.wasSuccessful() and n_run == exp_run and n_skip == exp_skip and n_warn == 0


def check_q1_refusals() -> None:
    section("3. Q1 PRE-TAICHI REFUSALS & EDGE CASES")
    # 3a. Direct validate_bc_modes & compute_z_floor_base_cells parity
    for cells, exp_base in ((4, 2), (6, 3), (8, 4), (10, 5), (12, 6)):
        zb = bm.compute_z_floor_base_cells(20.0, cells)
        zb_small = bm.compute_z_floor_base_cells(2.5, cells)
        assert zb == exp_base and zb_small == exp_base
    print("Z_FLOOR_BASE_CELLS_PARITY 4c/6c/8c/10c/12c (20um & 2.5um): PASS (2,3,4,5,6)")

    # 3b. 4c sz=-1 raises ValueError in validate_bc_modes
    raised_4c = False
    try:
        bm.validate_bc_modes("k_floor", "linear", (0.0, 0.0, -1.0), cells_per_d_se=4, lx_um=20.0)
    except ValueError as exc:
        raised_4c = "k_floor=1 < 2" in str(exc)
    print(f"VALIDATE_BC_MODES_4C_SZ_M1 refused={raised_4c}")
    assert raised_4c

    # 3c. Backward-compatible call without grid kwargs (P3-01 observation)
    no_grid_ret = bm.validate_bc_modes("k_floor", "linear", (0.0, 0.0, -1.0))
    print(f"P3_01_VALIDATE_NO_GRID_KWARGS returned={no_grid_ret}")

    # 3d. Poisoned taichi module -> run_am_3way_benchmark refuses BEFORE import taichi
    class _PoisonTaichi:
        def __getattr__(self, name):
            raise AssertionError(f"taichi accessed before validation: {name}")

    saved_ti = sys.modules.get("taichi")
    sys.modules["taichi"] = _PoisonTaichi()  # type: ignore[assignment]
    try:
        for label, kw in (
            ("4c_sz_m1", dict(cells_per_d_se=4, grid_origin_shift_dx=(0.0, 0.0, -1.0), floor_bc="k_floor", lid_bc="linear")),
            ("bad_ctrl", dict(lid_control="bogus")),
            ("nondef_kp_const", dict(lid_control="constant_v_fixed_hold", lid_servo_kp=0.8)),
        ):
            try:
                bm.run_am_3way_benchmark(name=f"ref_{label}", am_model="full_mpm", arch="cpu", **kw)
                raise AssertionError(f"Expected ValueError for {label}")
            except ValueError as exc:
                print(f"PRE_TAICHI_REFUSAL {label} ValueError=True msg_prefix={str(exc)[:55]!r}")
    finally:
        if saved_ti is None:
            sys.modules.pop("taichi", None)
        else:
            sys.modules["taichi"] = saved_ti

    # 3e. CLI RUN_3WAY rc=2 checks + P3-01 rc=1 counterexample (sz=-2 outside try block)
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "1"
    cli_cases = [
        ("4c_sz_m1", 2, ["--cells", "4", "--grid-origin-shift", "0", "0", "-1", "--floor-bc", "k_floor", "--lid-bc", "linear"]),
        ("bad_lid_ctrl", 2, ["--lid-control", "bogus"]),
        ("nondef_kp_const", 2, ["--lid-control", "constant_v_fixed_hold", "--lid-servo-kp", "0.8"]),
        ("kp_neg", 2, ["--lid-control", "two_stage_servo", "--lid-servo-kp", "-0.1"]),
        ("kp_gt5", 2, ["--lid-control", "two_stage_servo", "--lid-servo-kp", "5.1"]),
        ("trig_0", 2, ["--lid-control", "two_stage_servo", "--lid-slow-trigger-frac", "0.0"]),
        ("trig_1", 2, ["--lid-control", "two_stage_servo", "--lid-slow-trigger-frac", "1.0"]),
        ("fac_0", 2, ["--lid-control", "two_stage_servo", "--lid-slow-factor", "0.0"]),
        ("fac_gt1", 2, ["--lid-control", "two_stage_servo", "--lid-slow-factor", "1.1"]),
        ("P3_01_sz_m2_outside_try", 1, ["--cells", "6", "--grid-origin-shift", "0", "0", "-2", "--floor-bc", "k_floor", "--lid-bc", "linear"]),
    ]
    for tag, exp_rc, extra in cli_cases:
        r = subprocess.run(
            [sys.executable, str(SCRIPTS / "suyoung_3d_am_benchmark.py"), "RUN_3WAY",
             "--name", f"cli_{tag}", "--am-model", "full_mpm", "--arch", "cpu"] + extra,
            capture_output=True, text=True, env=env,
        )
        print(f"CLI_RUN_3WAY {tag:24s} rc={r.returncode} exp={exp_rc} match={r.returncode == exp_rc}")
        assert r.returncode == exp_rc


def check_q2_npz_roundtrip() -> None:
    section("4. Q2 .NPZ 1:1 METADATA ROUND-TRIP (LEGACY / V1 / V2 / COMBO)")
    with tempfile.TemporaryDirectory(prefix="w1f_v2_npz_") as td:
        td_p = Path(td)
        dummy = dict(
            se_pts_load=np.zeros((2, 3), dtype=np.float32),
            se_pts_ul=np.zeros((2, 3), dtype=np.float32),
            se_gids=np.array([0, 1], dtype=np.int32),
            se_fids=np.array([0, 1], dtype=np.int32),
            am_centers_load_box=np.zeros((1, 3), dtype=np.float32),
            am_centers_ul_box=np.zeros((1, 3), dtype=np.float32),
            am_radii_box=np.array([0.1], dtype=np.float32),
            z_floor_box=0.2,
            z_after_load=0.864679,
            z_bed_ul_um=1.7,
            dx=0.05,
            lx_um=2.5,
            ly_um=2.5,
            lz_um=3.0,
            nx=20,
            ny=20,
            pvol_se_box=1e-4,
        )
        cases = [
            ("legacy", bm.make_bc_fix_meta("legacy", "legacy", -1, 0.05)),
            ("v1_a", bm.make_bc_fix_meta("k_floor", "linear", 4, 0.05)),
            ("v1_ap", bm.make_bc_fix_meta("k_floor", "linear", 4, 0.05, 2.0, "smoothstep")),
            ("v2_servo", bm.make_bc_fix_meta("k_floor", "linear", 4, 0.05, lid_control="two_stage_servo")),
            ("P3_02_legacy_servo", bm.make_bc_fix_meta("legacy", "legacy", -1, 0.05, lid_control="two_stage_servo")),
            ("P3_02_ramp_servo", bm.make_bc_fix_meta("k_floor", "linear", 4, 0.05, 2.0, "smoothstep", lid_control="two_stage_servo")),
        ]
        for tag, meta in cases:
            p = td_p / f"{tag}.npz"
            bm.save_benchmark_state_npz(p, bc_fix_meta=meta, **dummy)
            with np.load(p, allow_pickle=False) as zf:
                bc_npz = sorted(k for k in zf.files if k.startswith(("bc_fix", "floor_", "lid_")))
                meta_keys = sorted(meta.keys()) if meta is not None else []
                fpb_nan = ("floor_plane_box" in zf.files) and math.isnan(float(zf["floor_plane_box"][0]))
                print(
                    f"NPZ_META {tag:20s} meta_n={len(meta_keys)} npz_n={len(bc_npz)} "
                    f"exact_1to1={meta_keys == bc_npz} floor_plane_box_nan={fpb_nan}"
                )
                if tag == "v2_servo":
                    assert meta_keys == bc_npz and len(bc_npz) == 9
                    assert abs(float(zf["floor_plane_box"][0]) - 0.2) < 1e-12
                    assert str(zf["lid_control"].item()) == "two_stage_servo"
                    assert abs(float(zf["z_after_load"][0]) - 0.864679) < 1e-12


def check_q3_q4_crosscheck() -> None:
    section("5. Q3/Q4 INDEPENDENT NUMERICAL CROSS-CHECK & CLOCK SCALING")
    cj = json.loads(
        (REPO / "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_v2_lid_servo_cpu_check_20261209.json")
        .read_text(encoding="utf-8")
    )
    assert cj["producer_sha256"] == EXPECTED_SHA256["scripts/suyoung_3d_am_benchmark.py"]
    assert cj["stage4_sha256"] == EXPECTED_SHA256["scripts/suyoung_3d_stage4_dev.py"]
    assert cj["additives_sha256"] == EXPECTED_SHA256["scripts/additives.py"]

    for arm_k in ("A1_v1_m015", "B1_v2_m015", "B2_v2_m0075"):
        a = cj["small_bed_runs"][arm_k]
        pt, pb = a["p_top_at_target_gpa"], a["p_bot_at_target_gpa"]
        fb_recomp = round(abs(pt - pb) / pt, 4)
        fb_diff = abs(fb_recomp - a["force_balance_rel_at_target"])
        print(f"ARM {arm_k:12s} FB json={a['force_balance_rel_at_target']:.4f} recomp={fb_recomp:.4f} diff={fb_diff:.6f}")
        assert fb_diff <= 1e-4

        if a["lid_control"] == "two_stage_servo":
            v_slow_exp = 0.25 * a["v_wall"]
            assert abs(a["lid_v_slow"] - v_slow_exp) < 1e-15
            assert a["steps_load_stage1"] + a["steps_load_stage2"] == a["steps_load"]
            assert a["lid_stage2_latch_step"] == a["steps_load_stage1"]
            hre_5dp = abs(a["p_top_hold_last25_gpa"] - 0.30) / 0.30
            hre_diff = abs(hre_5dp - a["hold_pressure_rel_err_end"])
            print(
                f"  SERVO v_slow_diff={abs(a['lid_v_slow'] - v_slow_exp):.1e} "
                f"hold_rel_err json={a['hold_pressure_rel_err_end']:.5f} "
                f"from_5dp={hre_5dp:.5f} diff={hre_diff:.6f}"
            )
            assert hre_diff <= 3e-5

        for tk in ("ge_4mpa", "ge_8mpa", "ge_12mpa"):
            d = a["lid_spikes"][tk]
            q = d["quarters"]
            n = d["n"]
            assert sum(q) == n
            q0_t = round(binom_tail(q[0], n, 0.25), 6)
            any_b = round(min(1.0, 4.0 * binom_tail(max(q), n, 0.25)), 6)
            assert abs(q0_t - d["q0_tail"]) <= 1e-6
            assert abs(any_b - d["any_q_bonf"]) <= 1e-6
            print(f"  SPIKES {tk:8s} n={n:2d} q={q} q0_tail={q0_t:.6f} any_q_bonf={any_b:.6f} MATCH")

    b1 = cj["small_bed_runs"]["B1_v2_m015"]
    b2 = cj["small_bed_runs"]["B2_v2_m0075"]
    qs = cj["qs_pair_B1_vs_B2"]
    vw_rat = b2["v_wall"] / b1["v_wall"]
    vs_rat = b2["lid_v_slow"] / b1["lid_v_slow"]
    th_rel = abs(b2["t_hold_phys"] - b1["t_hold_phys"]) / b1["t_hold_phys"]
    d_phi_def = abs(b2["phi_deformed_j_load"] - b1["phi_deformed_j_load"])
    d_phi_tgt = abs(b2["phi_at_target"] - b1["phi_at_target"])
    rel_p_b1 = abs(b2["p_top_hold_last25_gpa"] - b1["p_top_hold_last25_gpa"]) / b1["p_top_hold_last25_gpa"]
    rel_p_tgt = abs(b2["p_top_hold_last25_gpa"] - b1["p_top_hold_last25_gpa"]) / 0.30
    print(f"QS_PAIR v_wall_ratio={vw_rat:.6f} (json={qs['v_wall_ratio_b2_over_b1']})")
    print(f"QS_PAIR v_slow_ratio={vs_rat:.6f} (json={qs['v_slow_ratio_b2_over_b1']})")
    print(f"QS_PAIR t_hold_rel={th_rel:.6f} (json={qs['t_hold_phys_rel_diff']})")
    print(f"QS_PAIR d_phi_def_load={d_phi_def:.5f} (json={qs['d_phi_def_load']}) vs d_phi_at_target={d_phi_tgt:.5f} gap={abs(d_phi_tgt - d_phi_def):.5f}")
    print(f"QS_PAIR rel_p_hold_last25 json={qs['rel_p_top_hold_last25']:.5f} /B1={rel_p_b1:.5f} /target_0.30={rel_p_tgt:.5f}")
    assert abs(vw_rat - 0.5) < 1e-12 and abs(vs_rat - 0.5) < 1e-12 and th_rel == 0.0
    assert abs(d_phi_def - qs["d_phi_def_load"]) < 1e-12
    assert abs(round(rel_p_b1, 5) - qs["rel_p_top_hold_last25"]) < 1e-12

    # Production 8c clock & servo max-stroke scaling
    for mach in (0.015, 0.0075, 0.0025, 0.00125):
        clk = bm.compute_3way_physical_clock_schedule(
            am_model="full_mpm", lx_um=20.0, d_se_um=1.0, cells_per_d_se=8,
            e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25,
            platen_mach=mach, dens_gen="lab20261014",
        )
        dx = 1.0 / 160.0
        v_slow = 0.25 * clk["v_wall"]
        t_hold = clk["hold_steps_eff"] * clk["dt"]
        dz_max_dx = (v_slow * t_hold) / dx
        print(
            f"CLOCK_PROD_8C mach={mach:<7g} hold_steps={clk['hold_steps_eff']} "
            f"t_hold={t_hold:.6f} v_slow={v_slow:.6e} dz_max={dz_max_dx:.5f} dx"
        )


def check_q5_counterexamples() -> None:
    section("6. Q5 DETERMINISTIC COUNTEREXAMPLES (P2-01 / P2-02 / P2-03)")

    # P2-01: Legacy _extract_load_target_height_interval_um rejects valid two_stage_servo receipts
    for tag, tr_lt_um, z_at_tgt_box, z_after_box, z_hold_um, hs_last_um in (
        ("B1_v2_m015", 1.6650, 0.865993, 0.864679, 1.661698, 1.6617),
        ("B2_v2_m0075", 1.6483, 0.859328, 0.858869, 1.647173, 1.6472),
        ("B3_v2_m0025", 1.6125, 0.844989, 0.844895, 1.612238, 1.6122),
    ):
        rec = dict(
            z_floor_box=0.2,
            z_floor_um=0.5,
            z_at_target_box=z_at_tgt_box,
            z_after_load_box=z_after_box,
            z_lid_load_target_um=z_hold_um,
            trace=[
                dict(phase="load_target", z_lid_um=tr_lt_um),
                dict(phase="hold_servo", z_lid_um=hs_last_um),
            ],
        )
        reasons = []
        h_lo, h_hi = bm._extract_load_target_height_interval_um(tag, rec, 2.5, reasons)
        # Split witness check (how Wave 1F evaluator must verify both heights separately)
        tgt_diff = abs(tr_lt_um - (z_at_tgt_box - 0.2) * 2.5)
        hold_diff = abs(hs_last_um - z_hold_um)
        print(
            f"P2_01_HEIGHT_CONFLICT {tag:12s} legacy_h=({h_lo},{h_hi}) "
            f"conflict={'load_target_height_conflict' in (reasons[0] if reasons else '')} "
            f"split_tgt_diff={tgt_diff:.6f}um split_hold_diff={hold_diff:.6f}um"
        )
        assert h_lo is None and reasons and reasons[0].startswith("load_target_height_conflict:")
        assert tgt_diff <= 5e-5 and hold_diff <= 5e-5

    # P2-03a: Analytic negative signed hold work counterexample (exact B1_v2 v_slow & t_hold)
    # Suppose target_gpa=0.30, p_top_prev=0.36 (20% overshoot), v_slow=0.02283366, kp=0.5, t_hold=0.875666
    v_up = bm.compute_two_stage_servo_velocity(0.36, 0.30, 0.02283366, 0.5)
    assert v_up > 0.0  # lid moves UP (relief)
    dw_hold = 0.33 * 1.0 * (-v_up * 0.875666)
    w_load_only = 0.0060
    ke_target = 0.000058  # 0.009667 < 0.01 on load-only work
    ratio_load_only = ke_target / w_load_only
    ratio_mixed = ke_target / max(w_load_only + dw_hold, 1e-12)
    print(
        f"P2_03_NEG_HOLD_WORK v_servo={v_up:+.6f} dw_hold={dw_hold:+.6f} "
        f"ke/w_load={ratio_load_only:.6f}(<0.01) ke/(w_load+dw_hold)={ratio_mixed:.6f}(>=0.01? {ratio_mixed >= 0.01})"
    )
    assert dw_hold < 0.0 and ratio_load_only < 0.01 and ratio_mixed >= 0.01

    # P2-03b: Extreme negative work clamping at 1e-12 (w_load_small < |dw_hold|)
    w_net_neg = 0.0005 + dw_hold
    ratio_blowup = ke_target / max(w_net_neg, 1e-12)
    print(f"P2_03_NEG_WORK_CLAMP w_net={w_net_neg:+.6f} ke/max(w,1e-12)={ratio_blowup:.3e}")
    assert w_net_neg < 0.0 and ratio_blowup > 1e7

    # P2-03c: Discrete 1-frame-delay P-controller Nyquist stability gain check
    # Loop gain G = kp * (K_eff / H) * (v_slow * dt_frame) / target_gpa; unstable for G > 2
    # At B_negwork (target=0.05, kp=2.0, M=0.04): v_slow=0.06089, dt_fr=0.026535 -> v_slow*dt_fr = 0.001616
    # With K_eff/H ~ 50 GPa/box_unit: G = 2.0 * 50 * 0.001616 / 0.05 = 3.23 > 2 -> period-2 limit cycle!
    # At production (target=0.30, kp=0.5, M=0.0025): v_slow=0.003806, dt_fr=0.003317 -> v_slow*dt_fr = 1.262e-5
    # G_prod = 0.5 * 50 * 1.262e-5 / 0.30 = 0.00105 << 2 (deeply overdamped / stable!).
    g_negwork = 2.0 * 50.0 * (0.06089 * 0.026535) / 0.05
    g_prod = 0.5 * 50.0 * (0.00380561 * 0.00331691) / 0.30
    print(f"P2_03_NYQUIST_GAIN G_high_kp_counterexample={g_negwork:.3f}(>2 unstable) G_prod_kp0.5_M0.0025={g_prod:.5f}(<<2 stable)")
    assert g_negwork > 2.0 and g_prod < 0.01


def main() -> int:
    print("W1F-V2-1209 INDEPENDENT DETERMINISTIC VERIFICATION")
    check_pins_and_hygiene()
    check_unit_tests()
    check_q1_refusals()
    check_q2_npz_roundtrip()
    check_q3_q4_crosscheck()
    check_q5_counterexamples()
    print("\nALL_CHECKS_PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
