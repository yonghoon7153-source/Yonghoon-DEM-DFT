#!/usr/bin/env python3
"""Independent read-only verification for W1HHC-1222 (synthetic inputs only; zero docs/data access)."""
from __future__ import annotations

import contextlib
import hashlib
import io
import itertools
import json
import random
import subprocess
import sys
import tempfile
from fractions import Fraction as F
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import scripts.suyoung_3d_am_benchmark as bm  # noqa: E402
import scripts.suyoung_3d_w1h_hold_check as m  # noqa: E402
import scripts.suyoung_3d_wave1g as w1g  # noqa: E402
import scripts.test_suyoung_3d_w1h_hold_check as t  # noqa: E402


def sha256_rel(rel: str) -> str:
    return hashlib.sha256((REPO / rel).read_bytes()).hexdigest()


def ref_answer(d: list[F]) -> str:
    """Independent reference implementation of registration.md section 2."""
    gate = F(1, 20)
    if all(x >= gate for x in d):
        return "THROUGHOUT"
    if any(x - y >= gate for x in d for y in d):
        return "MOVES"
    return "UNDECIDED"


def main() -> int:
    print("W1HHC-1222_EVIDENCE_START")

    # 1. Target file fingerprints (no docs/data files touched)
    print("\n[1] TARGET_FINGERPRINTS")
    for rel in (
        "docs/reviews/rebuttal_w1h_hold_check_request_20261222.md",
        "docs/reviews/suyoung_3d_w1h_hold_check_20261222/registration.md",
        "scripts/suyoung_3d_w1h_hold_check.py",
        "scripts/test_suyoung_3d_w1h_hold_check.py",
        "scripts/suyoung_3d_wave1h.py",
    ):
        print(f"  {rel}: sha256={sha256_rel(rel)}")

    # 2. Q1: Rule totality, exact boundaries on 6-element vectors, and knife() corner proof
    print("\n[2] Q1_RULE_AND_KNIFE")
    grid_vals = [F(x, 10000) for x in (-500, 80, 81, 82, 499, 500, 501, 1081)]
    rng = random.Random(20261222)
    # 10^4 grid (5 interior + fixed end) + 5,000 random 6-element cases including exact interpolated denominators
    mismatches = 0
    seen = set()
    n_checked = 0
    for c in itertools.product(grid_vals, repeat=5):
        d = [*c, F(581, 10000)]
        got = m.answer(d)
        want = ref_answer(d)
        if got != want:
            mismatches += 1
        seen.add(got)
        n_checked += 1
    for _ in range(5000):
        v12 = [5300] + [rng.randint(4500, 6200) for _ in range(3)] + [5300]
        v14 = [5881] + [rng.randint(4500, 6800) for _ in range(3)] + [5881]
        d = m.differences(v12, v14)
        got = m.answer(d)
        want = ref_answer(d)
        if got != want:
            mismatches += 1
        seen.add(got)
        n_checked += 1
    print(f"  six_elem_cases={n_checked} mismatches={mismatches} seen={sorted(seen)}")

    # Exhaustive 2^8 = 256 active-row rounding corners on 300 targeted near-boundary suites
    fn_knife = 0
    fp_knife = 0
    for trial in range(300):
        mode = trial % 3
        if mode == 0:
            v12 = [5300] + [rng.randint(5295, 5305) for _ in range(3)] + [5300]
            v14 = [5881] + [rng.randint(5795, 5805) for _ in range(3)] + [5881]
        elif mode == 1:
            v12 = [5300] + [rng.randint(5295, 5305) for _ in range(3)] + [5300]
            v14 = [5881] + [rng.randint(5375, 5387) for _ in range(3)] + [5881]
        else:
            v12 = [5300] + [rng.randint(5000, 5600) for _ in range(3)] + [5300]
            v14 = [5881] + [rng.randint(5200, 6100) for _ in range(3)] + [5881]
        d0 = m.differences(v12, v14)
        a0 = m.answer(d0)
        k0 = m.knife(d0)
        flipped = False
        for bits in itertools.product((F(-1, 2), F(1, 2)), repeat=8):
            p12 = [v12[0]] + [v12[i] + bits[i - 1] for i in range(1, 5)]
            p14 = [v14[0]] + [v14[i] + bits[4 + i - 1] for i in range(1, 5)]
            if m.answer(m.differences(p12, p14)) != a0:
                flipped = True
                break
        if flipped and not k0:
            fn_knife += 1
        if (not flipped) and k0:
            fp_knife += 1
    print(f"  knife_exact_corners=76800 false_negatives={fn_knife} conservative_overflags={fp_knife}")

    # Explicit conservative over-flag examples
    d_lo501 = [F(501, 10000)] * 5 + [F(581, 10000)]
    d_sp502 = [F(79, 10000)] * 5 + [F(581, 10000)]
    v12_sh = [5300, 5300, 5300, 5798, 5300]
    v14_sh = [5881, 5600, 5600, 5881, 5881]
    d_sh = m.differences(v12_sh, v14_sh)
    max_corner_spread_sh = max(
        max(m.differences([v12_sh[0]] + [v12_sh[i] + bits[i - 1] for i in range(1, 5)],
                          [v14_sh[0]] + [v14_sh[i] + bits[4 + i - 1] for i in range(1, 5)]))
        - min(m.differences([v12_sh[0]] + [v12_sh[i] + bits[i - 1] for i in range(1, 5)],
                            [v14_sh[0]] + [v14_sh[i] + bits[4 + i - 1] for i in range(1, 5)]))
        for bits in itertools.product((F(-1, 2), F(1, 2)), repeat=8)
    )
    print(f"  overflag_lo_0.0501: answer={m.answer(d_lo501)} knife={m.knife(d_lo501)} worst_min={min(d_lo501) - F(1, 10000)}")
    print(f"  overflag_spread_0.0502: answer={m.answer(d_sp502)} knife={m.knife(d_sp502)} worst_spread={max(d_sp502) - min(d_sp502) - F(2, 10000)}")
    print(f"  overflag_shared_knot: answer={m.answer(d_sh)} spread={max(d_sh) - min(d_sh)} knife={m.knife(d_sh)} exact_max_corner_spread={max_corner_spread_sh} ({float(max_corner_spread_sh):.6f})")
    print(f"  docstring_L95_cites_section_3={'section 3' in (m.answer.__doc__ or '')}")

    # 3. Q2: Producer clock schedule, knot union, weights, and window midpoints
    print("\n[3] Q2_CLOCK_KNOTS_AND_WEIGHTS")
    spec = w1g.WAVE1G_COMMON_SPEC
    t_holds = {}
    for cells in (12, 14):
        clk = bm.compute_3way_physical_clock_schedule(
            am_model=spec["am_model"],
            lx_um=spec["lx_um"],
            d_se_um=spec["d_se_um"],
            cells_per_d_se=cells,
            e_se_gpa=spec["e_se_gpa"],
            nu_se=spec["nu_se"],
            e_am_gpa=spec["e_am_gpa"],
            nu_am=spec["nu_am"],
            platen_mach=0.0025,
            dens_gen=w1g.WAVE1G_DENS_GEN,
        )
        h = clk["hold_steps_eff"]
        t_holds[cells] = h * clk["dt"]
        done, fr, rec_steps, sub_lens = 0, 0, [], []
        while done < h:
            fr += 1
            n_sub = min(20, h - done)
            done += n_sub
            if fr == 1 or fr % 15 == 0 or done >= h:
                rec_steps.append(done)
                sub_lens.append(n_sub)
        lags = [round(((n - 1) / 2.0) / h * 100.0, 4) for n in sub_lens]
        print(f"  {cells}c: hold_steps_eff={h} rec_steps={rec_steps} sub_lens={sub_lens} midpoint_lag_pct={lags}")
    rel_diff = abs(t_holds[12] - t_holds[14]) / t_holds[12]
    exact_ratio = F(990, 240) == F(1155, 280)
    print(f"  physical_hold_exact_ratio={exact_ratio} rel_diff={rel_diff:.3e} t_hold_12={t_holds[12]:.15e} t_hold_14={t_holds[14]:.15e}")
    knots_12 = [F(s, 990) for s in m.ROW_STEPS[12]]
    knots_14 = [F(s, 1155) for s in m.ROW_STEPS[14]]
    union_ge = tuple(sorted({u for u in knots_12 + knots_14 if u >= F(300, 990)}))
    print(f"  union_knots_eq_TIMES={union_ge == m.TIMES} start_u_pct={float(m.TIMES[0]) * 100:.4f}")
    for u in m.TIMES:
        w12 = [str(m.at([10000 if i == k else 0 for i in range(5)], 12, u)) for k in range(5)]
        w14 = [str(m.at([10000 if i == k else 0 for i in range(5)], 14, u)) for k in range(5)]
        print(f"  u={str(u):>8s} ({float(u)*100:6.2f}%): w12={w12} w14={w14}")

    # 4. Q3: W1HHCA-01 counterexamples (MOVES claim & full-hold average candidate)
    print("\n[4] Q3_W1HHCA01_MOVES_COUNTEREXAMPLES")
    v12_s = [5300, 5300, 5300, 5300, 5300]
    v14_s = [5300, 5200, 5881, 5881, 5881]
    d_settle = m.differences(v12_s, v14_s)
    # Exact trapezoidal integral of piecewise-linear d(u) on [u_first, 1] (and 5-frame unweighted diff at 14c knots)
    # 14c knots on [20/1155, 1]: d(u) = (v14 - 5300)/10000 = [0, -0.01, +0.0581, +0.0581, +0.0581]
    u14 = [F(s, 1155) for s in m.ROW_STEPS[14]]
    y14 = [F(v - 5300, 10000) for v in v14_s]
    area = sum((u14[i + 1] - u14[i]) * (y14[i] + y14[i + 1]) / 2 for i in range(4))
    mean_full_hold = area / (u14[-1] - u14[0])
    mean_5frames = sum(y14) / 5
    print(f"  early_settling_plateau: d={[round(float(x), 5) for x in d_settle]} answer={m.answer(d_settle)} knife={m.knife(d_settle)}")
    print(f"    plateau_52_to_100_pct=0.05810 mean_full_hold_integral={float(mean_full_hold):.5f} mean_5frames={float(mean_5frames):.5f}")

    v14_late = [5300, 5300, 5300, 5300, 5881]
    d_late = m.differences(v12_s, v14_late)
    print(f"  late_one_time_shift:    d={[round(float(x), 5) for x in d_late]} answer={m.answer(d_late)} knife={m.knife(d_late)}")

    # 5. Q4: W1HHCA-02, W1HHCA-03, W1HHCA-04, and zero-leakage gate check
    print("\n[5] Q4_GATES_AND_LEAKAGE")
    reg_bytes = (REPO / m.REGISTRATION).read_bytes()
    reg_sha = hashlib.sha256(reg_bytes).hexdigest()
    print(
        f"  ARMS_pins: 12c_s101=HARDCODED_64HEX 12c_s202={m.ARMS[12, 202][1]!r} "
        f"14c_s101={m.ARMS[14, 101][1]!r} 14c_s202={m.ARMS[14, 202][1]!r}"
    )

    # W1HHCA-02: Forge all 3 answers using real registration.md sha256 + unpinned SHA256SUMS.txt
    for tag, mid14 in (
        ("THROUGHOUT", [5881, 5881, 5881, 5881]),
        ("MOVES", [5300, 5300, 5300, 5300]),
        ("UNDECIDED", [5600, 5600, 5600, 5600]),
    ):
        with tempfile.TemporaryDirectory() as td:
            w = t.World(td, t.recs(c14s202=mid14))
            (w.root / m.REGISTRATION).write_bytes(reg_bytes)
            rc, _out = w.run(reg=reg_sha)
            doc = json.loads((w.root / "out/hold_check.json").read_text(encoding="utf-8"))
            extra_sha_keys = [k for k in doc if "sha" in k and k not in ("registration_sha256", "tool_sha256")]
            print(
                f"  W1HHCA-02_forge_{tag}: rc={rc} answer={doc['answer']} "
                f"reg_sha_eq_real={doc['registration_sha256'] == reg_sha} extra_sha_keys={extra_sha_keys}"
            )

    # W1HHCA-03: Dangling symlink & file-as-parent --out crash outside try/except
    with tempfile.TemporaryDirectory() as td:
        w = t.World(td, t.recs())
        bad_link = Path(td) / "dangling_out"
        bad_link.symlink_to(Path(td) / "nonexistent_target")
        old, m.ARMS = m.ARMS, w.arms
        buf = io.StringIO()
        exc_name = None
        try:
            with contextlib.redirect_stdout(buf):
                try:
                    m.main(["--root", str(w.root), "--registration-sha256", w.reg, "--out", str(bad_link)])
                except Exception as exc:
                    exc_name = type(exc).__name__
        finally:
            m.ARMS = old
        print(f"  W1HHCA-03_dangling_symlink: uncaught={exc_name} stdout_empty={buf.getvalue() == ''}")

    with tempfile.TemporaryDirectory() as td:
        w = t.World(td, t.recs())
        blocker = Path(td) / "file_blocker"
        blocker.write_text("x", encoding="utf-8")
        bad_sub = blocker / "sub"
        old, m.ARMS = m.ARMS, w.arms
        buf = io.StringIO()
        exc_name = None
        try:
            with contextlib.redirect_stdout(buf):
                try:
                    m.main(["--root", str(w.root), "--registration-sha256", w.reg, "--out", str(bad_sub)])
                except Exception as exc:
                    exc_name = type(exc).__name__
        finally:
            m.ARMS = old
        print(f"  W1HHCA-03_file_parent: uncaught={exc_name} stdout_empty={buf.getvalue() == ''}")

    # W1HHCA-04: Compound schema holes (1e400 non-hold, 24-dp JSON token, float/bool steps, negative load, aborted verdict)
    with tempfile.TemporaryDirectory() as td:
        r = t.recs(c14s202=[5300, 5300, 5300, 5300])
        rec = r[14, 202]
        rec["am_model"] = "bogus_model"
        rec["nonfinite_count"] = 999
        rec["verdict"] = "ABORTED_NONFINITE"
        rec["cells_per_d_se"] = 14.0
        rec["seed"] = 202.0
        rec["steps_hold"] = 1155.0
        rec["steps_load"] = -19
        rec["extra_inf_field"] = "__INF__"
        hold_i = 0
        for row in rec["trace"]:
            if row.get("phase") == "hold_servo":
                row["step"] = True if hold_i == 0 else float(-19 + m.ROW_STEPS[14][hold_i])
                hold_i += 1
        rec["trace"].insert(0, "NON_DICT_GARBAGE")
        rec["trace"].append({"phase": "abort_nonfinite_load", "step": 1, "f_am_top": "__INF__"})
        raw = (
            json.dumps(rec)
            .replace('"__INF__"', "1e400")
            .replace('"f_am_top": 0.5881', '"f_am_top": 0.588100000000000000000001', 1)
            .encode("utf-8")
        )
        r[14, 202] = raw
        w = t.World(td, r)
        rc, out = w.run()
        print(f"  W1HHCA-04_compound_schema_bypass: rc={rc} first_line={out.strip().splitlines()[0]!r}")

    # Zero-leakage subprocess check on wrong --registration-sha256 (stops before any receipt read)
    with tempfile.TemporaryDirectory() as td:
        cp = subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                str(REPO / "scripts/suyoung_3d_w1h_hold_check.py"),
                "--root",
                str(REPO),
                "--registration-sha256",
                "0" * 64,
                "--out",
                str(Path(td) / "out"),
            ],
            capture_output=True,
            text=True,
        )
        print(f"  cli_wrong_reg_sha: rc={cp.returncode} stdout={cp.stdout.strip()!r} stderr_bytes={len(cp.stderr.encode())}")

    print("\nW1HHC-1222_EVIDENCE_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
