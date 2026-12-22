#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deterministic read-only adversarial verification for REQ04P-V7-1222.

Synthetic inputs and pinned repository files only. Zero network/server access,
zero forbidden paths, zero non-deterministic timestamps.
"""
from __future__ import annotations

import csv
import hashlib
import io
import math
import random
import sys
from bisect import bisect_right
from decimal import Context, Decimal, ROUND_HALF_EVEN
from fractions import Fraction as F
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))

import req04_weak_boundary as wb
import test_req04_weak_boundary as t


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_csv_bytes(data: bytes):
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8"))))
    return rows


def main() -> int:
    print("=== [SECTION 1] Target SHA-256, Line Counts, and Frozen Files ===")
    targets = (
        "docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md",
        "docs/reviews/w_ad_req04_pellet_prereg_draft_v6_20261221.md",
        "docs/reviews/w_ad_req04_pellet_v7_changes_20261222.md",
        "scripts/req04_weak_boundary.py",
        "scripts/test_req04_weak_boundary.py",
        "scripts/req03_trackb_pellet_runner.py",
        "scripts/req03_trackb_bpm_mapping.py",
    )
    for rel in targets:
        raw = (REPO / rel).read_bytes()
        n_lines = raw.count(b"\n")
        print(f"  {rel}: lines={n_lines} bytes={len(raw)} sha256={sha256_bytes(raw)}")

    v7_text = (REPO / targets[0]).read_text(encoding="utf-8")
    print(
        "  module_counts:"
        f" REASONS={len(wb.REASONS)}"
        f" LABELS={len(wb.LABELS)}"
        f" COPY_COLUMNS={len(wb.COPY_COLUMNS)}"
        f" TABLE_COLUMNS={len(wb.TABLE_COLUMNS)}"
        f" OUT_TABLE_COLUMNS={len(wb.OUT_TABLE_COLUMNS)}"
        f" VERDICT_COLUMNS={len(wb.VERDICT_COLUMNS)}"
    )
    print(f"  v7_contains_SENTENCE_verbatim={wb.SENTENCE in v7_text}")
    print(f"  v7_contains_LIMIT_STATEMENT_verbatim={wb.LIMIT_STATEMENT in v7_text}")

    print("\n=== [SECTION 2] Hand Examples & Python 3.12+ Quantile Flip vs v7 Exact Quantiles ===")
    ex_lines = t.examples()
    ex_bytes = ("\n".join(ex_lines) + "\n").encode("utf-8")
    print(f"  examples_lines={len(ex_lines)} sha256={sha256_bytes(ex_bytes)}")
    print(f"  python_minor_ge_312={sys.version_info >= (3, 12)}")
    for k, v, A in (
        (10, [0.0, 0.0, 0.5], [0.011, 0.011, 0.198]),
        (50, [0.0, 0.0, 0.0, 0.5], [0.009, 0.009, 0.009, 0.027]),
        (90, [0.0] * 9 + [0.5], [0.1] * 10),
    ):
        old_res = t.v6_q_area(v, A, k)
        new_res = wb.area_quantiles(v, A, (k,))[k]
        print(
            f"  [Python>=3.12_sum_sensitive] k={k}: v6_q_area={old_res[0]}"
            f" | v7_exact={new_res.value} flags={new_res.flags}"
        )

    print("\n=== [SECTION 3] Part B Normal-Input Checks (C1, C2, C3) ===")
    _runs, pack = t.packaged()
    rebuilt_mismatches = 0
    checked_cells = (
        "P100_s311_W0.28_main__hold_2p5",
        "P400_s419_W0.11_comp_fixed025__hold_3p0",
    )
    for base in checked_cells:
        f_blob = pack.files[f"{base}__faces.csv"]
        t_rows = parse_csv_bytes(pack.files[f"{base}__table.csv"])
        recs = wb.read_face_copy(f_blob, sha256_bytes(f_blob))
        for row in t_rows:
            re_dist = wb.distribution_row(recs, row["orient_bin"], row["population"], row["rows"])
            for col in wb.DIST_COLUMNS:
                if row[col] != re_dist[col]:
                    rebuilt_mismatches += 1
            sel = [
                r for r in recs
                if r.face.population == row["population"]
                and row["orient_bin"] in ("all", r.orient_bin)
            ]
            if int(row["n_bond_S3"]) != sum(r.n_bond_S3 for r in sel):
                rebuilt_mismatches += 1
            if int(row["n_break_cum_since_S3"]) != sum(r.n_bond_S3 - len(r.bonds) for r in sel):
                rebuilt_mismatches += 1
    print(f"  C1_copy_to_table_rebuilt_mismatches={rebuilt_mismatches} (checked_cells={len(checked_cells)})")

    # C1 HOLD-state non-leakage: hold_2p5 HOLD vs hold_3p0 GO, break at 2p5 vs break at 3p0
    r_a = t.campaign()[t.RUN]
    r_b = r_a._replace(breaks=((31, 9000),))
    r_c = r_a._replace(breaks=((31, 20000),))
    r_b = t.with_hold(r_b, "hold_2p5", forces={k: v for k, v in r_a.holds["hold_2p5"].forces.items() if k != 31})
    r_b = t.with_hold(r_b, "hold_3p0", forces={k: v for k, v in r_a.holds["hold_3p0"].forces.items() if k != 31})
    r_c = t.with_hold(r_c, "hold_3p0", forces={k: v for k, v in r_a.holds["hold_3p0"].forces.items() if k != 31})
    # Make hold_2p5 HOLD (missing force on surviving bond 32) on both r_b and r_c
    r_b_h25 = t.with_hold(r_b, "hold_2p5", forces={k: v for k, v in r_b.holds["hold_2p5"].forces.items() if k != 32})
    r_c_h25 = t.with_hold(r_c, "hold_2p5", forces={k: v for k, v in r_c.holds["hold_2p5"].forces.items() if k != 32})
    pb = wb.package(t.PLAN, [r_b_h25], t.TESTS)
    pc = wb.package(t.PLAN, [r_c_h25], t.TESTS)
    h25_emitted = [k for k in pb.files if "hold_2p5" in k]
    h30_same = all(
        pb.files[f"P100_s311_W0.28_main__hold_3p0__{suf}"] == pc.files[f"P100_s311_W0.28_main__hold_3p0__{suf}"]
        for suf in ("faces.csv", "table.csv", "sentences.txt")
    )
    print(f"  C1_hold2p5_emitted_files={len(h25_emitted)} hold3p0_byte_identical_across_2p5_vs_3p0_break={h30_same}")

    # C2: 500-set log_radius_bins stress test (bound <= 2% & minimal n_bins)
    rng = random.Random(20261222)
    test_sets = [
        [1e-5, 0.499],
        [1e-4, 0.499],
        [0.25, 0.250000000001],
        [0.1, 0.1 * (1.02 ** 2)],
        [0.1, 0.1 * (1.02 ** 2) * (1 + 1e-12)],
        [0.1, 0.1 * (1.02 ** 4)],
        [0.1, 0.1 * (1.02 ** 4) * (1 - 1e-12)],
        [0.005, 0.005 * 1.0201, 0.35],
    ]
    for _ in range(492):
        lo = 10 ** rng.uniform(-5, -0.5)
        hi = min(0.499, lo * (10 ** rng.uniform(0.0, 3.5)))
        if hi <= lo:
            hi = lo
        k = rng.randint(2, 30)
        pts = [lo, hi] + [math.exp(rng.uniform(math.log(lo), math.log(hi))) for _ in range(k - 2)]
        test_sets.append(pts)
    ctx = Context(prec=50, rounding=ROUND_HALF_EVEN)
    short = Context(prec=12, rounding=ROUND_HALF_EVEN)
    bound_violations = 0
    non_minimal = 0
    for pts in test_sets:
        b = wb.log_radius_bins(pts, "0.6")
        vals = [wb.exact(x) for x in b.a_req]
        used = [wb.exact(x) for x in b.a_used]
        if any(abs(u - a) > F(1, 50) * a for a, u in zip(vals, used)):
            bound_violations += 1
        if b.n_bins >= 2:
            n_prev = b.n_bins - 1
            lo_t = b.a_req[vals.index(min(vals))]
            hi_t = b.a_req[vals.index(max(vals))]
            ln_lo = ctx.ln(Decimal(lo_t))
            span = ctx.subtract(ctx.ln(Decimal(hi_t)), ln_lo)
            centers = [
                short.plus(ctx.exp(ctx.add(ln_lo, ctx.divide(ctx.multiply(span, 2 * j + 1), 2 * n_prev))))
                for j in range(n_prev)
            ]
            u_prev = [F(c) for c in centers]
            edges2 = [u_prev[j] * u_prev[j + 1] for j in range(n_prev - 1)]
            idx = [bisect_right(edges2, a * a) for a in vals]
            if all(abs(u_prev[j] - a) <= F(1, 50) * a for a, j in zip(vals, idx)):
                non_minimal += 1
    print(f"  C2_log_radius_bins_stress: sets={len(test_sets)} bound_violations={bound_violations} non_minimal={non_minimal}")

    # C2: 100% bond breakage at hold_3p0 (normal physical case -> GO, all_faces phi=0, bonded_faces N/A)
    run_ab = t.campaign()[t.RUN]
    all_brk = tuple((b.bond_id, 20000) for b in run_ab.bonds)
    run_ab = t.with_hold(run_ab._replace(breaks=all_brk), "hold_3p0", forces={})
    pack_ab = wb.package(t.PLAN, [run_ab], t.TESTS)
    v_ab = [
        (r["state"], r["verdict"], r["reasons"])
        for r in parse_csv_bytes(pack_ab.files["verdicts.csv"])
        if r["run_id"] == "P100_s311_W0.28_main"
    ]
    tbl_ab = parse_csv_bytes(pack_ab.files["P100_s311_W0.28_main__hold_3p0__table.csv"])
    r_all = next(r for r in tbl_ab if (r["orient_bin"], r["population"], r["rows"]) == ("all", "inner", "all_faces"))
    r_bnd = next(r for r in tbl_ab if (r["orient_bin"], r["population"], r["rows"]) == ("all", "inner", "bonded_faces"))
    print(
        f"  C2_all_bonds_broken: verdicts={v_ab}"
        f" all_faces(phi_p10={r_all['phi_p10']},ub_broken_cnt={r_all['ub_broken_count_frac']})"
        f" bonded_faces(dist_na={r_bnd['dist_na_reason']})"
    )

    # C2/C3: comp_fixed025 gate coverage (F_rc, face_open, main wcheck_fail, main wcheck_tech_hold)
    comp_k = ("comp_fixed025", "100", "311", "0.11")
    for desc in ("comp_F_rc_mismatch", "comp_face_open", "comp_main_wcheck_fail", "comp_main_wcheck_tech_hold"):
        runs = t.two_beds()
        if desc == "comp_F_rc_mismatch":
            runs[comp_k] = runs[comp_k]._replace(bonds=tuple(b._replace(F_rc_nN="1.0") for b in runs[comp_k].bonds))
        elif desc == "comp_face_open":
            runs[comp_k] = runs[comp_k]._replace(faces=runs[comp_k].faces[1:])
        elif desc == "comp_main_wcheck_fail":
            k28 = ("main", "100", "311", "0.28")
            f25 = runs[k28].holds["hold_2p5"].forces
            runs[k28] = t.with_hold(runs[k28], "hold_2p5", forces={**f25, 31: ("9.0",) + f25[31][1:]})
        elif desc == "comp_main_wcheck_tech_hold":
            k28 = ("main", "100", "311", "0.28")
            runs[k28] = runs[k28]._replace(setup=(t.sha("other_lmp"), 8, "2.5e-05"))
        res = [(c.state, c.verdict, sorted(c.why)) for c in wb.decide(t.PLAN, list(runs.values()), t.TESTS) if c.key == comp_k]
        print(f"  C2_C3_{desc}: {res}")

    # C3: W-check priority ordering
    p_ex_na = {"Fn": "na", "Fs": "exceed", "taub": "pass", "taut": "pass"}
    p_fn_na = {"Fn": "na", "Fs": "pass", "taub": "pass", "taut": "pass"}
    p_norm_only = {"Fn": "pass", "Fs": "na", "taub": "pass", "taut": "pass"}
    print(
        "  C3_wcheck_priority:"
        f" exceed+Fn_na={wb.wcheck_status([p_ex_na])}"
        f" Fn_na_only={wb.wcheck_status([p_fn_na])}"
        f" normal_only={wb.wcheck_status([p_norm_only])}"
    )

    print("\n=== [SECTION 4] New Findings Direct Reproductions (P2: R4V7A-P201..P204, P3: R4V7A-P301) ===")

    # R4V7A-P201 (a): Duplicate bond_id crashes package() instead of HOLD
    run_dup = t.campaign()[t.RUN]
    bl = list(run_dup.bonds)
    run_dup = run_dup._replace(bonds=(bl[0], bl[1]._replace(bond_id=bl[0].bond_id)) + tuple(bl[2:]))
    c_dup = [(c.state, c.verdict, dict(c.why)) for c in wb.decide(t.PLAN, [run_dup], t.TESTS) if c.key == t.RUN]
    try:
        wb.package(t.PLAN, [run_dup], t.TESTS)
        dup_out = "NO_CRASH"
    except Exception as exc:
        dup_out = f"UNCAUGHT_{type(exc).__name__}:{getattr(exc, 'reason', exc)}"
    print(f"  R4V7A-P201a_dup_bond_id: decide={c_dup} | package={dup_out}")

    # R4V7A-P201 (b): bond_id=-1 on surviving bond collides with read_face_copy dummy Bond(-1-m)
    run_negb = t.campaign()[t.RUN]
    b_mod = tuple(b._replace(bond_id=-1) if b.bond_id == 31 else b for b in run_negb.bonds)
    f25_nb = {(-1 if k == 31 else k): v for k, v in run_negb.holds["hold_2p5"].forces.items() if k != 32}
    f30_nb = {(-1 if k == 31 else k): v for k, v in run_negb.holds["hold_3p0"].forces.items() if k != 32}
    run_negb = t.with_hold(t.with_hold(run_negb._replace(bonds=b_mod, breaks=((32, 9000),)), "hold_2p5", forces=f25_nb), "hold_3p0", forces=f30_nb)
    try:
        wb.package(t.PLAN, [run_negb], t.TESTS)
        negb_out = "NO_CRASH"
    except Exception as exc:
        negb_out = f"UNCAUGHT_{type(exc).__name__}:{getattr(exc, 'reason', exc)}"
    print(f"  R4V7A-P201b_neg_bond_id: package={negb_out}")

    # R4V7A-P202: comp_fixed025 setup ignored + mpi=True accepted
    runs_base = t.two_beds()
    for tag, bad_setup in (
        ("comp_setup_None", None),
        ("comp_setup_garbage", ("BAD", -1, "nan")),
        ("comp_setup_mpi_bool_True", (t.sha("lmp"), True, "2.5e-05")),
    ):
        rm = dict(runs_base)
        rm[comp_k] = rm[comp_k]._replace(setup=bad_setup)
        res = [(c.state, c.verdict, dict(c.why)) for c in wb.decide(t.PLAN, list(rm.values()), t.TESTS) if c.key == comp_k]
        pk = wb.package(t.PLAN, list(rm.values()), t.TESTS)
        n_emit = sum(1 for k in pk.files if "comp_fixed025" in k and "s311" in k)
        print(f"  R4V7A-P202_{tag}: decide={res} emitted_files={n_emit}")
    runs_bm = t.two_beds()
    for W in ("0.11", "0.28", "0.56"):
        k = ("main", "100", "311", W)
        runs_bm[k] = runs_bm[k]._replace(setup=(t.sha("lmp"), True, "2.5e-05"))
    res_bm = [(c.state, c.verdict, dict(c.why)) for c in wb.decide(t.PLAN, list(runs_bm.values()), t.TESTS) if c.key == t.RUN]
    print(f"  R4V7A-P202_main_mpi_bool_True: decide={res_bm}")

    # R4V7A-P203 (a): 8-particle closed bed with inner particle 1 surrounded only by boundary particles 2..8
    s3_2 = math.sqrt(3.0) / 2.0
    cells_8 = {1: False, 2: True, 3: True, 4: True, 5: True, 6: True, 7: True, 8: True}
    faces_8 = [
        (1, 2, "1.0", ("1.0", "0.0", "0.0")),
        (1, 3, "1.0", ("-0.5", wb.canon(s3_2), "0.0")),
        (1, 4, "1.0", ("-0.5", wb.canon(-s3_2), "0.0")),
        (1, 5, "1.0", ("0.0", "0.0", "1.0")),
        (1, 6, "1.0", ("0.0", "0.0", "-1.0")),
        (2, 3, "1.0", ("0.5", wb.canon(-s3_2), "0.0")),
        (2, 4, "1.0", ("0.5", wb.canon(s3_2), "0.0")),
        (5, 6, "1.0", ("1.0", "0.0", "0.0")),
        (5, 7, "1.0", ("-1.0", "0.0", "0.0")),
        (6, 8, "1.0", ("1.0", "0.0", "0.0")),
        (7, 8, "1.0", ("-1.0", "0.0", "0.0")),
    ]
    faces_8_drop = [f for f in faces_8 if (f[0], f[1]) != (1, 5)]
    plan_8 = wb.Plan(t.SEEDS, 8)
    rb = t.campaign()[t.RUN]
    raw_p8 = tuple(wb.Particle(p, "0.5", cells_8[p]) for p in range(1, 9))
    raw_f8 = tuple(
        wb.RawFace(100 + k, i, j, A, "0.95" if (i, j) == (1, 2) else "1.1", n, ("0.0", "0.0", "0.0"))
        for k, (i, j, A, n) in enumerate(faces_8)
    )
    u_one = wb.log_radius_bins(["0.1"], "0.5").a_used[0]
    raw_b8 = (wb.RawBond(1, 1, 2, "0.1", u_one, wb.critical_force_nN(u_one, "0.28")),)
    h8 = {s: rb.holds[s]._replace(forces={1: ("2.0", "0.1", "0.01", "0.01")}) for s in wb.HOLDS}
    run_8 = rb._replace(particles=raw_p8, faces=raw_f8, bonds=raw_b8, breaks=(), holds=h8)
    pack_8 = wb.package(plan_8, [run_8], t.TESTS)
    csv_8 = pack_8.files["P100_s311_W0.28_main__hold_2p5__faces.csv"].decode("utf-8").splitlines()
    csv_8_drop = [ln for ln in csv_8 if not ln.startswith("P100_s311_W0.28_main,main,100,311,0.28,a_c,hold_2p5,2.5,103,")]
    blob_drop = ("\n".join(csv_8_drop) + "\n").encode("utf-8")
    back_drop = wb.read_face_copy(blob_drop, sha256_bytes(blob_drop))
    print(
        f"  R4V7A-P203a_inner_surrounded_by_boundary: true_open_cells={wb.open_cells(cells_8, faces_8_drop)}"
        f" | read_face_copy_accepted_faces={len(back_drop)}/{len(faces_8)}"
    )

    # R4V7A-P203 (b)-(c): direct read_face_copy accepts negative n_broken_cum=-1 and non-unit |n|=2
    blob_std = pack.files["P100_s311_W0.28_main__hold_2p5__faces.csv"]
    text_std = blob_std.decode("utf-8")
    line_2b = next(x for x in text_std.split("\n") if ",31;32," in x)
    tamper_neg = text_std.replace(line_2b, line_2b.replace(",2,2,0,bonded,", ",1,2,-1,bonded,", 1)).encode("utf-8")
    recs_neg = wb.read_face_copy(tamper_neg, sha256_bytes(tamper_neg))
    line_ub = next(x for x in text_std.split("\n")[1:-1] if not dict(zip(wb.COPY_COLUMNS, x.split(",")))["bond_ids"])
    cols_ub = dict(zip(wb.COPY_COLUMNS, line_ub.split(",")))
    cols_ub["A_GB_um2"] = wb.canon(float(cols_ub["A_GB_um2"]) / 2.0)
    for k_n in ("n_x", "n_y", "n_z"):
        cols_ub[k_n] = wb.canon(float(cols_ub[k_n]) * 2.0)
    tamper_n = text_std.replace(line_ub, ",".join(cols_ub[c] for c in wb.COPY_COLUMNS), 1).encode("utf-8")
    recs_n = wb.read_face_copy(tamper_n, sha256_bytes(tamper_n))
    print(f"  R4V7A-P203bc_read_face_copy_tamper: neg_broken_accepted={len(recs_neg)} non_unit_normal_accepted={len(recs_n)}")

    # R4V7A-P204: pure_bond_network and n_face_phi_gt1 absent from labels & __sentences.txt
    sent_419_lines = pack.files["P400_s419_W0.11_comp_fixed025__hold_3p0__sentences.txt"].decode("utf-8").splitlines()
    tbl_419 = parse_csv_bytes(pack.files["P400_s419_W0.11_comp_fixed025__hold_3p0__table.csv"])[0]
    print(
        f"  R4V7A-P204_sentence_omissions: rho={tbl_419['omitted_repulsion_class']}"
        f" n_face_phi_gt1={tbl_419['n_face_phi_gt1']}"
        f" pure_bond_network_in_labels={'pure_bond_network' in tbl_419['labels']}"
        f" pure_bond_network_in_sentence={'pure_bond_network' in sent_419_lines[0]}"
        f" phi_gt1_in_sentence={('phi' in sent_419_lines[0] and '> 1' in sent_419_lines[0]) or ('G_face' in sent_419_lines[0])}"
    )

    # R4V7A-P301: _value subnormal float bypass & -0.0, boundary 'N/A %', no_face-only break wording
    q_sub = wb.area_quantiles([1e-305, 1.0], [1, 99], (90,))[90].value
    try:
        wb.area_quantiles(["1e-305", "1.0"], [1, 99], (90,))
        str_sub = "ACCEPTED"
    except wb.WeakBoundaryError as exc:
        str_sub = f"REFUSED:{exc.reason}"
    q_neg0 = wb.area_quantiles([-0.0, 0.0, 1.0], [1, 1, 8], (10,))[10].value
    run_nf = t.campaign()[t.RUN]._replace(breaks=((38, 9000),))
    run_nf = t.with_hold(run_nf, "hold_2p5", forces={k: v for k, v in run_nf.holds["hold_2p5"].forces.items() if k != 38})
    run_nf = t.with_hold(run_nf, "hold_3p0", forces={k: v for k, v in run_nf.holds["hold_3p0"].forces.items() if k != 38})
    pack_nf = wb.package(t.PLAN, [run_nf], t.TESTS)
    tbl_nf = parse_csv_bytes(pack_nf.files["P100_s311_W0.28_main__hold_2p5__table.csv"])
    nf_in = next(r for r in tbl_nf if (r["orient_bin"], r["population"], r["rows"]) == ("all", "inner", "all_faces"))
    nf_bd = next(r for r in tbl_nf if (r["orient_bin"], r["population"], r["rows"]) == ("all", "boundary", "all_faces"))
    print(
        f"  R4V7A-P301_minor: float_1e-305_val={q_sub} str_1e-305={str_sub}"
        f" neg_zero_signbit={math.copysign(1.0, q_neg0)}"
        f" boundary_sentence_NA_pct={'N/A %' in sent_419_lines[4]}"
        f" noface_break_inner={nf_in['n_break_cum_since_S3']}/{nf_in['n_bond_S3']}"
        f" boundary={nf_bd['n_break_cum_since_S3']}/{nf_bd['n_bond_S3']}"
        f" label_has_1={'파단 1 건' in nf_in['labels']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
