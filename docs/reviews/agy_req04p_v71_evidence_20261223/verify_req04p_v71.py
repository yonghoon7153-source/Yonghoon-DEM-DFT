#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deterministic read-only adversarial verification for REQ04P-V71-1223.

Synthetic inputs and pinned repository files only. Standard library only
(identical output across Python 3.12 and 3.14). Zero network/server access,
zero forbidden paths, zero non-deterministic timestamps.
"""
from __future__ import annotations

import hashlib
import math
import sys
from fractions import Fraction as F
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))

import req04_weak_boundary as wb
import test_req04_weak_boundary as t


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    print("=== [SECTION 1] Target SHA-256, Line Counts, Module Constants, and Frozen Assets ===")
    targets = (
        "docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md",
        "scripts/req04_weak_boundary.py",
        "scripts/test_req04_weak_boundary.py",
        "docs/reviews/w_ad_req04_pellet_v7_changes_20261222.md",
        "docs/reviews/w_ad_req04_pellet_v71_notes_20261222.md",
        "docs/reviews/w_ad_req04_pellet_prereg_draft_v6_20261221.md",
        "scripts/req03_trackb_pellet_runner.py",
        "scripts/req03_trackb_bpm_mapping.py",
    )
    nl = b"\n"
    for rel in targets:
        raw = (REPO / rel).read_bytes()
        print(f"  {rel}: lines={raw.count(nl)} bytes={len(raw)} sha256={sha256_bytes(raw)}")

    ex_lines = t.examples()
    ex_bytes = ("\n".join(ex_lines) + "\n").encode("utf-8")
    print(
        "  module_counts:"
        f" REASONS={len(wb.REASONS)}"
        f" LABELS={len(wb.LABELS)}"
        f" COPY={len(wb.COPY_COLUMNS)}"
        f" TABLE={len(wb.TABLE_COLUMNS)}"
        f" OUT_TABLE={len(wb.OUT_TABLE_COLUMNS)}"
        f" VERDICT={len(wb.VERDICT_COLUMNS)}"
        f" INSIDE_VERDICT={len(wb.INSIDE_VERDICT_COLUMNS)}"
    )
    print(f"  examples_lines={len(ex_lines)} sha256={sha256_bytes(ex_bytes)}")

    k11 = ("main", "100", "311", "0.11")
    k28 = ("main", "100", "311", "0.28")
    k56 = ("main", "100", "311", "0.56")
    kc = ("comp_fixed025", "100", "311", "0.11")

    print("\n=== [SECTION 2] Part A2 Direct Closure Verification (R4V7A-P201..P301) ===")
    for tag, mod_fn in (
        ("dup_id", lambda r: r._replace(bonds=(r.bonds[0], r.bonds[1]._replace(bond_id=r.bonds[0].bond_id)) + tuple(r.bonds[2:]))),
        ("neg_id", lambda r: r._replace(bonds=(r.bonds[0]._replace(bond_id=-1),) + tuple(r.bonds[1:]))),
        ("big_id_1e18", lambda r: r._replace(bonds=(r.bonds[0]._replace(bond_id=10**18),) + tuple(r.bonds[1:]))),
    ):
        rm = t.two_beds()
        rm[k28] = mod_fn(rm[k28])
        pk = wb.package(t.PLAN, list(rm.values()), t.TESTS)
        v_k = [(c.state, c.verdict, sorted(c.why)) for c in wb.decide(t.PLAN, list(rm.values()), t.TESTS) if c.key == k28]
        s313_files = sum(1 for k in pk.files if "s313" in k)
        print(f"  R4V7A-P201_{tag}: no_crash=True sibling_s313_files={s313_files} k28={v_k[0]}")

    for tag, s_val in (
        ("None", None),
        ("garbage", ("BAD", -1, "nan")),
        ("mpi_bool_True", (t.sha("lmp"), True, "2.5e-05")),
        ("exe_mismatch", (t.sha("other_lmp"), 8, "2.5e-05")),
        ("mpi_mismatch", (t.sha("lmp"), 4, "2.5e-05")),
        ("dt_diff_valid", (t.sha("lmp"), 8, "1.5e-05")),
    ):
        rm = t.two_beds()
        rm[kc] = rm[kc]._replace(setup=s_val)
        v_c = [(c.state, c.verdict, dict(c.why)) for c in wb.decide(t.PLAN, list(rm.values()), t.TESTS) if c.key == kc]
        print(f"  R4V7A-P202_comp_{tag}: {v_c[0]}")

    pk_c = wb.package(t.PLAN, list(t.campaign().values()), t.TESTS)
    blob = pk_c.files["P100_s311_W0.28_main__hold_2p5__faces.csv"]
    text = blob.decode("utf-8")
    line_2b = next(x for x in text.split("\n") if ",31;32," in x)
    for tag, tampered in (
        ("neg_broken", text.replace(line_2b, line_2b.replace(",2,2,0,bonded,", ",1,2,-1,bonded,", 1))),
        ("mixed_state", text.replace(line_2b, line_2b.replace(",hold_2p5,2.5,", ",hold_3p0,3.0,", 1))),
    ):
        tb = tampered.encode("utf-8")
        try:
            wb.read_face_copy(tb, sha256_bytes(tb))
            out_t = "ACCEPTED"
        except wb.WeakBoundaryError as exc:
            out_t = f"REFUSED:{exc.reason}"
        print(f"  R4V7A-P203_{tag}: {out_t}")
    line_ub = next(x for x in text.split("\n")[1:-1] if not dict(zip(wb.COPY_COLUMNS, x.split(",")))["bond_ids"])
    cols_ub = dict(zip(wb.COPY_COLUMNS, line_ub.split(",")))
    cols_ub["A_GB_um2"] = wb.canon(float(cols_ub["A_GB_um2"]) / 2.0)
    for kn in ("n_x", "n_y", "n_z"):
        cols_ub[kn] = wb.canon(float(cols_ub[kn]) * 2.0)
    tb_n = text.replace(line_ub, ",".join(cols_ub[c] for c in wb.COPY_COLUMNS), 1).encode("utf-8")
    try:
        wb.read_face_copy(tb_n, sha256_bytes(tb_n))
        non_u = "ACCEPTED"
    except wb.WeakBoundaryError as exc:
        non_u = f"REFUSED:{exc.reason}"
    # 8-cell inner-surrounded-by-boundary missing z-face with n_face=11 passed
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
    raw_p8 = tuple(wb.Particle(p, "0.5", cells_8[p]) for p in range(1, 9))
    raw_f8 = tuple(
        wb.RawFace(100 + k, i, j, A, "0.95" if (i, j) == (1, 2) else "1.1", n, ("0.0", "0.0", "0.0"))
        for k, (i, j, A, n) in enumerate(faces_8)
    )
    u_one = wb.log_radius_bins(["0.1"], "0.5").a_used[0]
    rb = t.campaign()[t.RUN]
    r8 = rb._replace(
        particles=raw_p8,
        faces=raw_f8,
        face_list=(len(raw_f8), wb.face_list_sha256(raw_f8)),
        bonds=(wb.RawBond(1, 1, 2, "0.1", u_one, wb.critical_force_nN(u_one, "0.28")),),
        breaks=(),
        holds={s: rb.holds[s]._replace(forces={1: ("2.0", "0.1", "0.01", "0.01")}) for s in wb.HOLDS},
    )
    pk8 = wb.package(wb.Plan(t.SEEDS, 8), [r8], t.TESTS)
    csv8 = pk8.files["P100_s311_W0.28_main__hold_2p5__faces.csv"].decode("utf-8").splitlines()
    b8_drop = ("\n".join(ln for ln in csv8 if ",103," not in ln) + "\n").encode("utf-8")
    try:
        wb.read_face_copy(b8_drop, sha256_bytes(b8_drop), n_face=11)
        nf8 = "ACCEPTED"
    except wb.WeakBoundaryError as exc:
        nf8 = f"REFUSED:{exc.reason}"
    print(f"  R4V7A-P203_non_unit={non_u} inner_surrounded_with_n_face={nf8}")

    sent_419 = pk_c.files["P400_s419_W0.11_comp_fixed025__hold_3p0__sentences.txt"].decode("utf-8").splitlines()
    print(
        f"  R4V7A-P204_labels_in_sentence:"
        f" pure_bond_network={'pure_bond_network' in sent_419[0]}"
        f" phi_gt1={'φ > 1 인 면' in sent_419[0]}"
        f" no_face={'면이 없는 S3 결합' in sent_419[0]}"
    )
    try:
        wb.area_quantiles([1e-305, 1.0], [1, 99], (90,))
        sub_out = "ACCEPTED"
    except wb.WeakBoundaryError as exc:
        sub_out = f"REFUSED:{exc.reason}"
    q_neg0 = wb.area_quantiles([-0.0, 0.0, 1.0], [1, 1, 8], (10,))[10].value
    print(
        f"  R4V7A-P301:"
        f" subnormal_float={sub_out}"
        f" neg0_signbit={math.copysign(1.0, q_neg0)}"
        f" no_NA_pct={'N/A %' not in sent_419[4]}"
        f" run_total_phrase={'런 전체 S3 뒤 파단' in sent_419[0]}"
    )

    print("\n=== [SECTION 3] Part A3 & Part B Core Verification (PA71, SELF-267, B1-B4) ===")
    # PA71-03 S3_step=nan & float
    for tag, bad_s3 in (("nan", float("nan")), ("float", 5000.0)):
        rm = t.two_beds()
        rm[k11] = rm[k11]._replace(S3_step=bad_s3)
        res = [(c.key[3], c.state, c.verdict, sorted(c.why)) for c in wb.decide(t.PLAN, list(rm.values()), t.TESTS) if c.key[1:3] == ("100", "311")]
        print(f"  PA71-03_S3_step_{tag}: bed_HOLD={sum(1 for x in res if x[2]=='HOLD')} W011={res[0][3]}")

    # PA71-02 same dump twice (W0.28 2.5 sha copied to W0.56 2.5)
    rm = t.two_beds()
    sha28 = rm[k28].holds["hold_2p5"].dump_sha256
    rm[k56] = t.with_hold(rm[k56], "hold_2p5", dump_sha256=sha28)
    res_d = [(c.verdict, sorted(c.why)) for c in wb.decide(t.PLAN, list(rm.values()), t.TESTS) if c.key[1:3] == ("100", "311")]
    print(f"  PA71-02_same_dump_twice: bed_HOLD={sum(1 for v, _ in res_d if v=='HOLD')}")

    # SELF-267 one bed under two names (10/211 reused as 100/307)
    camp = t.campaign()
    for arm, (_rule, ws) in wb.ARMS.items():
        for w in ws:
            src = camp[arm, "10", "211", w]
            camp[arm, "100", "307", w] = src._replace(P_fab_MPa="100", seed="307")
    dec_s267 = wb.decide(t.PLAN, list(camp.values()), t.TESTS)
    h_211 = sum(1 for c in dec_s267 if c.key[1:3] == ("10", "211") and "wcheck_tech_hold" in c.why)
    h_307 = sum(1 for c in dec_s267 if c.key[1:3] == ("100", "307") and "wcheck_tech_hold" in c.why)
    go_rest = sum(1 for c in dec_s267 if c.key[1:3] not in {("10", "211"), ("100", "307")} and c.verdict == "GO")
    print(f"  SELF-267_two_names: hold_211={h_211} hold_307={h_307} go_other_beds={go_rest}")

    # B1 honest incomplete inputs
    rm = t.two_beds()
    del rm[k11]
    go_m1 = sum(1 for c in wb.decide(t.PLAN, list(rm.values()), t.TESTS) if c.key[1:3] == ("100", "311") and c.verdict == "GO")
    rm_sb = {k: v for k, v in t.two_beds().items() if k[1:3] != ("100", "311") or k == kc}
    rc_sb = rm_sb[kc]
    b_sb = tuple(b for b in rc_sb.bonds if b.bond_id != 32)
    rc_sb = t.with_hold(t.with_hold(rc_sb._replace(bonds=b_sb), "hold_2p5", forces={k: v for k, v in rc_sb.holds["hold_2p5"].forces.items() if k != 32}),
                        "hold_3p0", forces={k: v for k, v in rc_sb.holds["hold_3p0"].forces.items() if k != 32})
    rm_sb[kc] = rc_sb
    go_csb = sum(1 for c in wb.decide(t.PLAN, list(rm_sb.values()), t.TESTS) if c.key == kc and c.verdict == "GO")
    rm_mb = {k: v for k, v in t.two_beds().items() if k[1:3] != ("100", "311") or k == kc}
    hold_cmb = [(c.state, c.verdict, dict(c.why)) for c in wb.decide(t.PLAN, list(rm_mb.values()), t.TESTS) if c.key == kc][0]
    rm_r = t.two_beds()
    rr = list(rm_r[k11].holds["hold_2p5"].records)
    rr[-1] = (rr[-1][0], "3.5", rr[-1][2])
    rm_r[k11] = t.with_hold(t.with_hold(rm_r[k11], "hold_2p5", records=tuple(rr)), "hold_3p0", records=(), dump_step=None, dump_sha256=None, forces={})
    go_r = sum(1 for c in wb.decide(t.PLAN, list(rm_r.values()), t.TESTS) if c.key[1:3] == ("100", "311") and c.verdict == "GO")
    print(f"  B1_honest_incomplete: missing_W011_GO={go_m1}/8 singlebond_comp_alone_GO={go_csb}/2 multibond_comp_alone={hold_cmb} fail_r_no3p0_GO={go_r}/8")

    # B4 _percent & phi_area_total_cap1 & huge int 10**400
    pcts = [wb._percent(F(a), F(b)) for a, b in ((0, 100), (100, 100), (1, 5001), (1, 10**12), (10**12 - 1, 10**12), (1, 2))]
    A_t = wb.canon(math.pi * 0.25 * 0.25 * (1 - 1e-15))
    rec_c = wb.face_record(wb.Face(1, 1, 2, A_t, ("0.0", "0.0", "1.0"), ("0.0", "0.0", "0.0"), "inner", "bonded"),
                           [wb.Bond(1, 1, "0.25", "0.25", wb.critical_force_nN("0.25", "0.11"))], "hold_2p5", "0.11")
    dr_c = wb.distribution_row([rec_c], "all", "inner", "all_faces")
    rm_h = t.two_beds()
    f25_h = dict(rm_h[k11].holds["hold_2p5"].forces)
    f25_h[31] = (10**400,) + tuple(f25_h[31][1:])
    rm_h[k11] = t.with_hold(rm_h[k11], "hold_2p5", forces=f25_h)
    h_main = sum(1 for c in wb.decide(t.PLAN, list(rm_h.values()), t.TESTS) if c.key[1:3] == ("100", "311") and c.verdict == "HOLD")
    print(f"  B4_arithmetic: percents={pcts} near1_cap1={dr_c['phi_area_total_cap1']} huge_int_main_bed_HOLD={h_main}/8")

    print("\n=== [SECTION 4] New Findings Direct Reproductions (P2: R4V71A-P201..P203, P3: R4V71A-P301) ===")
    # R4V71A-P201: float steps & NaN step in Hold.records
    rm_f = t.two_beds()
    rf = rm_f[k11]
    for s in wb.HOLDS:
        h = rf.holds[s]
        rf = t.with_hold(rf, s, records=tuple((float(st), p, v) for st, p, v in h.records), dump_step=float(h.dump_step))
    rm_f[k11] = rf
    v_fl = [(c.state, c.verdict) for c in wb.decide(t.PLAN, list(rm_f.values()), t.TESTS) if c.key == k11]
    rm_na = t.two_beds()
    h30 = rm_na[k11].holds["hold_3p0"]
    rm_na[k11] = t.with_hold(rm_na[k11], "hold_3p0", records=((float("nan"), "1.0", "1.0"), (100, "1.0", "1.0")) + tuple(h30.records[2:]))
    v_na = [(c.state, c.verdict, sorted(c.why)) for c in wb.decide(t.PLAN, list(rm_na.values()), t.TESTS) if c.key == k11]
    rm_nb = t.two_beds()
    h25 = rm_nb[k11].holds["hold_2p5"]
    rm_nb[k11] = t.with_hold(
        t.with_hold(rm_nb[k11], "hold_2p5", records=tuple(h25.records[:-1]) + ((float("nan"), h25.records[-1][1], h25.records[-1][2]),)),
        "hold_3p0",
        records=tuple((i * 100, p, v) for i, (_st, p, v) in enumerate(h30.records)),
    )
    v_nb = [(c.state, c.verdict, sorted(c.why)) for c in wb.decide(t.PLAN, list(rm_nb.values()), t.TESTS) if c.key == k11]
    print(f"  R4V71A-P201a_float_record_steps: {v_fl}")
    print(f"  R4V71A-P201b_nan_hold3p0_rec0_leaks_2p5_GO: {v_na}")
    print(f"  R4V71A-P201c_nan_hold2p5_end_silences_record_order: {v_nb}")

    # R4V71A-P202: comp bond_twice bypass when main has a_req_um=None
    rm_bt = {k: v for k, v in t.two_beds().items() if k[1:3] != ("100", "311") or k in (k11, kc)}
    b11 = list(rm_bt[k11].bonds)
    b11[0] = b11[0]._replace(a_req_um=None)
    rm_bt[k11] = rm_bt[k11]._replace(bonds=tuple(b11))
    v_bt = [(c.key[0], c.state, c.verdict, sorted(c.why)) for c in wb.decide(t.PLAN, list(rm_bt.values()), t.TESTS) if c.key in (k11, kc)]
    print(f"  R4V71A-P202_comp_bond_twice_main_a_req_None: {v_bt}")

    # R4V71A-P203: B1/B2 W=0.11 force_source_unqualified (㉣) + dump_sha256 + forces={} vs None vs valid_forces
    good_blf = (("Fn", "10", "10"), ("Fn", "-10", "-10"), ("Fn_moving", "10", "10"), ("engpot0", "0", "0"))
    tests_u = wb.Tests(force={"bond_local_force": good_blf, "dump_rebuild": ()}, laguerre=t.TESTS.laguerre)
    base_u = t.two_beds()
    for k in (k28, k56, kc):
        base_u[k] = base_u[k]._replace(force_source="bond_local_force")
    out_u = {}
    for mode in ("valid_forces", "empty_dict", "None_forces", "no_dump_sha"):
        rm = dict(base_u)
        r11 = rm[k11]._replace(force_source="dump_rebuild")
        if mode == "empty_dict":
            for s in wb.HOLDS:
                r11 = t.with_hold(r11, s, forces={})
        elif mode == "None_forces":
            for s in wb.HOLDS:
                r11 = t.with_hold(r11, s, forces=None)
        elif mode == "no_dump_sha":
            for s in wb.HOLDS:
                r11 = t.with_hold(r11, s, dump_step=None, dump_sha256=None, forces={})
        rm[k11] = r11
        res = [c.verdict for c in wb.decide(t.PLAN, list(rm.values()), tests_u) if c.key[1:3] == ("100", "311")]
        out_u[mode] = (res.count("GO"), res.count("N/A"), res.count("HOLD"))
    print(f"  R4V71A-P203_unqualified_W011_GO_NA_HOLD: {out_u}")

    # R4V71A-P301: (a) cross-W wcheck_normal_na exact reconstruction, (b) read_face_copy dup (i,j) without n_face
    rm5 = t.two_beds()
    p_bd = {p.pid: p.boundary for p in rm5[k28].particles}
    inner_bs = [b.bond_id for b in rm5[k28].bonds if not (p_bd[b.i] or p_bd[b.j])]
    for kw in (k11, k28, k56):
        f25 = dict(rm5[k28].holds["hold_2p5"].forces)
        f30 = dict(rm5[k28].holds["hold_3p0"].forces)
        for bid in inner_bs:
            f25[bid] = ("0.0",) + tuple(f25[bid][1:])
        rm5[kw] = t.with_hold(t.with_hold(rm5[kw]._replace(breaks=()), "hold_2p5", forces=f25), "hold_3p0", forces=f30)
    rm5[k11] = t.with_hold(rm5[k11], "hold_3p0", dump_step=None, dump_sha256=None, forces={})
    pk5 = wb.package(t.PLAN, list(rm5.values()), t.TESTS)
    w11_emitted = sum(1 for k in pk5.files if "W0.11_main" in k and "s311" in k)
    b28_30 = pk5.files["P100_s311_W0.28_main__hold_3p0__faces.csv"]
    recs_28 = wb.read_face_copy(b28_30, sha256_bytes(b28_30))
    c_11 = next(c for c in wb.decide(t.PLAN, list(rm5.values()), t.TESTS) if c.key == k11 and c.state == "hold_2p5")
    recs_11 = wb.face_records(c_11.checked.run, "hold_2p5")
    phi_eq = [wb.canon(a.phi) for a in recs_28] == [wb.canon(b.phi) for b in recs_11]
    # dup (i,j) in read_face_copy without n_face
    lines_c = text.splitlines()
    d1 = dict(zip(wb.COPY_COLUMNS, line_ub.split(",")))
    d2 = dict(d1, face_id="99998")
    d3 = dict(d1, face_id="99999", n_x=wb.canon(-float(d1["n_x"])), n_y=wb.canon(-float(d1["n_y"])), n_z=wb.canon(-float(d1["n_z"])))
    tb_ij = ("\n".join(lines_c + [",".join(d2[c] for c in wb.COPY_COLUMNS), ",".join(d3[c] for c in wb.COPY_COLUMNS)]) + "\n").encode("utf-8")
    dup_ij_len = len(wb.read_face_copy(tb_ij, sha256_bytes(tb_ij)))
    print(f"  R4V71A-P301: cross_W_normal_na(W011_files={w11_emitted},all_15_phi_match={phi_eq}) read_face_copy_dup_ij_no_nface_accepted={dup_ij_len}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
