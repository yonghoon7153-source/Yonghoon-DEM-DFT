#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""펠릿 F0 실행기의 알려진 답 시험 — 진짜 LAMMPS 로, 등록하지 않은 숫자로만 (`req04_f0_runner.demo_numbers`).

    python3 scripts/req04_f0_runner.py known --lmp <실행본> --out <새 폴더> [--mpi "mpiexec -n"]

손으로 풀 수 있거나 어긋나면 안 되는 것만 본다: 두 구 ↔ 닫힌식 · 결합 힘의 부호 · 0 걸음 에너지 · 운동량 · 재시작 · 같은 입력 = 같은 답 · 결합 격자의 판 압력.
작은 침대 (구 60 개 · 25 · 60 MPa) 는 코드가 끝까지 도는지를 보려는 것이라, 거기서 나온 값은 등록 침대의 결과가 아니다.
"""
from __future__ import annotations

import json
import math
import shutil
import time
from pathlib import Path
from typing import Callable, List, Tuple

import req04_f0_judge as J
import req04_f0_runner as R


class Report:
    def __init__(self):
        self.rows: List[dict] = []

    def check(self, name: str, ok: bool, note: str = "") -> None:
        self.rows.append({"name": name, "ok": bool(ok), "note": note})
        print(("  맞음  " if ok else "  틀림  ") + name + (f" — {note}" if note else ""), flush=True)


def rel(a: float, b: float) -> float:
    return abs(a - b) / max(abs(b), 1e-300)


def context(a, item: str, folder: Path, **choices) -> R.Context:
    return R.Context(item, "demo", R.demo_numbers(), R.check_choices(dict(R.demo_choices(), **choices)), a.lmp, R.new_folder(folder), 0.5, 4.0, a.mpi or "")


# ───────────────────────── 두 구 · 결합 하나 ─────────────────────────

def two_bodies(a, out: Path, rep: Report) -> None:
    ctx = context(a, "f01", out / "f01")
    v = R.run_item(ctx)
    r = json.loads((ctx.folder / "readings.json").read_text(encoding="utf-8"))
    rep.check("F0-1 전체 (다른 숫자)", v["state"] == J.MET, f"{v['state']} · 힘 출처 {v['paths'].get('force_source')} · T1–T8 {r.get('twosphere_T1_T8')} · mdr {r['build']['mdr_line_ok']} · bpm {r['build']['bpm_line_ok']}")
    if "records" not in r:
        raise R.TechnicalStop("이 실행본으로는 F0-1 을 끝내지 못한다 (위 줄의 mdr · bpm)")
    c = r["records"]["bond_cases"]
    u = c["inside_tension"]["r_um"] - c["inside_tension"]["r0_um"]
    k = c["inside_tension"]["known_Fn_nN"] / u
    rep.check("결합 힘의 부호: 늘이면 양, 누르면 음", c["tension"]["rebuilt_Fn_Fs_taub_taut"][0] > 0 > c["compression"]["rebuilt_Fn_Fs_taub_taut"][0],
              f"{c['tension']['rebuilt_Fn_Fs_taub_taut'][0]:.6g} · {c['compression']['rebuilt_Fn_Fs_taub_taut'][0]:.6g} nN")
    rep.check("재구성 ↔ 입자가 받은 힘 (네 성분을 함께 준 짝)", max(rel(x, y) for x, y in zip(c["four_modes"]["rebuilt_Fn_Fs_taub_taut"], c["four_modes"]["from_atom_forces_Fn_Fs_taub_taut"])) < 1e-6)
    rep.check("0 걸음 에너지: 안쪽 결합 = 0", c["inside_tension"]["engpot_step0_fJ"] == 0.0)
    rep.check("당긴 결합의 에너지 = ½ k u² (손 답)", rel(c["inside_tension"]["bond_local_engpot_fJ"], 0.5 * k * u * u) < 1e-9, f"{c['inside_tension']['bond_local_engpot_fJ']:.6g} fJ")
    rep.check("알려진 결함: 주기 경계를 건너는 결합의 0 걸음 에너지가 0 이 아니다", c["tension"]["engpot_step0_fJ"] != 0.0, f"{c['tension']['engpot_step0_fJ']:.3g} fJ → 직접 경로를 쓰지 않는다")
    rep.check("알려진 결함: bond/local force = 힘 × 길이", rel(-c["inside_tension"]["bond_local_force_raw"], c["inside_tension"]["known_Fn_nN"] * c["inside_tension"]["r_um"]) < 1e-9)
    rep.check("짝의 힘 합 = 0", max(x["pair_force_sum_nN"] for x in c.values() if isinstance(x, dict)) < 1e-6)
    p = r["records"]["plates"]
    rep.check("판 둘 사이의 구: 위아래 판 힘이 같고 닫힌식과 맞다", rel(-p["F_top_nN"], p["F_bottom_nN"]) < 1e-6 and rel(p["F_bottom_nN"], p["closed_form_nN"]) < 1e-3, f"{p['F_bottom_nN']:.6g} · 닫힌식 {p['closed_form_nN']:.6g} nN")

    ctx = context(a, "f02", out / "f02")
    v = R.run_item(ctx)
    r = json.loads((ctx.folder / "readings.json").read_text(encoding="utf-8"))
    rep.check("F0-2 전체 (다른 숫자)", v["state"] == J.MET and not v["flags"], v["state"])
    for x in r["runs"]:
        step = 0.5 * x["v_close_m_s"] * R.derive(ctx.num, max(ctx.num["v_S1"]))["dt_us"]
        rep.check(f"탄성 구간 ↔ Hertz (η_n {x['eta_pg_per_us']:.0f})", x["hertz_rel_err_max"] < 1e-3, f"가장 큰 상대 차 {x['hertz_rel_err_max']:.2e} (감쇠를 빼지 않으면 {x['hertz_rel_err_max_with_damping']:.2g})")
        rep.check(f"항복 변위 ↔ 식 A.14 (η_n {x['eta_pg_per_us']:.0f})", 0 <= x["delta_Y_side_um"] - x["delta_Y_A14_side_um"] <= 1.01 * step, f"{x['delta_Y_side_um']:.7g} · {x['delta_Y_A14_side_um']:.7g} µm (한 걸음 {step:.1e})")
        rep.check(f"작용 = 반작용 (η_n {x['eta_pg_per_us']:.0f})", x["equal_and_opposite_rel"] < 1e-12)


# ───────────────────────── 침대 ─────────────────────────

def small_beds(a, out: Path, rep: Report) -> None:
    num = R.demo_numbers()
    ctx = context(a, "f03", out / "beds" / "f03")
    R.run_item(ctx)
    r = json.loads((ctx.folder / "readings.json").read_text(encoding="utf-8"))
    h = r["hold"]
    P = r["P_fab_MPa"]
    rep.check("작은 침대: 유지 기록이 모두 목표압 ± 1 % 안", h["n_records"] == h["n_expected"] and h["P_min_MPa"] >= 0.99 * P and h["P_max_MPa"] <= 1.01 * P, f"{h['P_min_MPa']:.4g}–{h['P_max_MPa']:.4g} / {P} MPa")
    rep.check("작은 침대: 제하 끝 정착", r["unload_finished"] and r["S2_settled_steps"] >= num["settle_S2_steps"] and abs(r["P_top_S2_end_MPa"]) <= num["sig_S2_MPa"])
    again = R.Context("f03", "demo", num, ctx.choices, a.lmp, R.new_folder(out / "again" / "f03"), 0.5, 4.0)
    R.run_item(again)
    same = [(ctx.folder / n).read_bytes() == (again.folder / n).read_bytes() for n in ("records.tsv", "S2_end_atoms.tsv", "S2_end_contacts.tsv")]
    rep.check("같은 입력 = 같은 바이트 (기록 · 자리 · 접촉)", all(same))
    ctx4 = context(a, "f04", out / "beds" / "f04")
    R.run_item(ctx4)
    beds = json.loads((ctx4.folder / "readings.json").read_text(encoding="utf-8"))["beds"]
    rep.check("두 침대를 나란히 · 앞 항목의 침대를 다시 읽음", [b["P_fab_MPa"] for b in beds] == sorted(num["v_S1"]))
    odd = sum(b["contacts_S2_end"]["n_a_nonpositive"] for b in beds)
    print(f"  적음  힘은 있는데 MDR 면적이 0 인 접촉: {odd} 쌍 (작은 침대 둘) — 등록 §5 대로면 그 침대의 S3 가 기술 HOLD 다")
    ctx5 = context(a, "f05", out / "beds" / "f05")
    R.run_item(ctx5)
    for b in json.loads((ctx5.folder / "readings.json").read_text(encoding="utf-8"))["beds"]:
        rep.check(f"넘김 {b['P_fab_MPa']} MPa: 자리 · 반지름 비트 같음 · 쌍 같음 · 질량 보존", b["n_position_bits_differ"] == b["n_radius_bits_differ"] == b["n_a_text_differ"] == 0 and b["pairs_equal"] and b["mass_rel_err_max"] < 1e-14,
                  f"구 {b['n_atoms']} · 결합 {b['n_bonds']}")
        rep.check(f"넘김 {b['P_fab_MPa']} MPa: 만든 순간 힘이 없다", b["largest_force_at_creation_nN"] < 1e-6, f"{b['largest_force_at_creation_nN']:.1e} nN")
    ctx6 = context(a, "f06", out / "beds" / "f06")
    R.run_item(ctx6)
    for b in json.loads((ctx6.folder / "readings.json").read_text(encoding="utf-8"))["beds"]:
        t = b["trials"][-1]
        rep.check(f"결합망 에너지 {b['P_fab_MPa']} MPa: 요동 ≤ 10⁻³", t["fluct"] <= num["energy_tol"], f"T_b,min/{t['div']} · {t['fluct']:.1e}")


    # F0-7 을 끝까지: 이 작은 침대는 아주 무르다 (몇 MPa 를 못 버틴다) → 낮은 압력 둘 · 그만큼 작은 되먹임 계수 · 결합이 몇 개 끊기는 채로
    ctx7 = context(a, "f07", out / "beds" / "f07", s4_Z_over_solid=0.05)
    shutil.copytree(out / "f01", out / "beds" / "f01")
    ctx7.num = dict(ctx7.num, v_S4=0.1, P_op_MPa=(0.15, 0.18))
    R.run_item(ctx7)
    r7 = json.loads((ctx7.folder / "readings.json").read_text(encoding="utf-8"))
    for b in r7["beds"]:
        hs = list(b["holds"].values())
        rep.check(f"구동압 유지 {b['P_fab_MPa']} MPa 침대: 두 유지를 끝까지 · 101 기록씩", b["finished"] and [h["n_records"] for h in hs] == [101, 101])
        rep.check(f"구동압 유지 {b['P_fab_MPa']} MPa 침대: 살아남은 결합 = 처음 − 끊긴 줄 (유지마다)", all(h["survivors_agree"] and h["n_bonds_alive"] == b["n_bonds_S3"] - h["n_broken_so_far"] for h in hs) and hs[-1]["n_broken_so_far"] > 0,
                  f"처음 {b['n_bonds_S3']} · 끊김 {hs[0]['n_broken_so_far']} → {hs[-1]['n_broken_so_far']} · 유지 끝 가장 큰 깨짐 값 {max(h['B_max_at_end'] for h in hs):.2f}")
        rep.check(f"구동압 유지 {b['P_fab_MPa']} MPa 침대: 유지 끝 덤프 둘이 S3 기준 덤프의 지문을 담는다",
                  all(f"S3_reference_sha256 {R.sha256(ctx7.folder / ('P%d' % b['P_fab_MPa']) / 'S3_reference.txt')}" in (ctx7.folder / ("P%d" % b["P_fab_MPa"]) / f"hold_{h['P_op_MPa']:g}.txt").read_text(encoding="utf-8") for h in hs))
    for item, r in (("f03", r), ("f04", {"beds": beds}), ("f07", r7)):
        for ln in R.notes(item, r):
            print("  적음  " + ln)


def _fresh_bed(a, folder: Path, P: int, choices=None) -> Tuple[R.Context, dict, R.LammpsBed]:
    ctx = R.Context("f03", "demo", R.demo_numbers(), choices or R.demo_choices(), a.lmp, R.new_folder(folder), 0.5, 4.0)
    d = R.derive(ctx.num, P)
    atoms, _ = R.s0_pack(ctx, ctx.folder / "S0", d, R.DEMO_SEED)
    return ctx, d, R.LammpsBed(ctx, ctx.folder / "S1", d, atoms)


def momentum_and_restart(a, out: Path, rep: Report) -> None:
    ctx, d, bed = _fresh_bed(a, out / "press", max(R.demo_numbers()["v_S1"]))
    try:
        bed.s.do("compute net all reduce sum fx fy fz\ncompute wx all reduce sum f_wt[2]\ncompute wy all reduce sum f_wt[3]\ncompute bx all reduce sum f_wb[2]\ncompute by all reduce sum f_wb[3]\ncompute ra all property/atom radius\ncompute rm all reduce max c_ra\n"
                 "compute fa all property/atom fz\ncompute fm all reduce maxabs c_fa\n"
                 "thermo_style custom step c_ft c_fb c_pv[1] c_pv[2] c_pv[3] c_ke c_er vol c_net[1] c_net[2] c_net[3] c_wx c_wy c_bx c_by c_rm c_fm\nrun 0 post no")

        scale = [1e-300]

        def balance() -> Tuple[float, float]:
            """(남는 힘 ÷ 그때까지 본 가장 큰 힘, 가장 큰 반지름)."""
            ft, fb, nx, ny, nz, wx, wy, bx, by, rm, fm = bed.s.read(["c_ft", "c_fb", "c_net[1]", "c_net[2]", "c_net[3]", "c_wx", "c_wy", "c_bx", "c_by", "c_rm", "c_fm"])
            scale[0] = max(scale[0], abs(ft), abs(fb), fm)
            return max(abs(nz - ft - fb), abs(nx - wx - bx), abs(ny - wy - by)) / scale[0], rm
        still = []
        for k in range(240):
            bed.advance(-d["v_S1"], 100)
            left, rm = balance()
            if rm == ctx.num["R0_um"]:                         # 아직 아무 반지름도 자라지 않았다
                still.append(left)
        rep.check("운동량: 반지름이 자라기 전 — 모든 힘의 합 = 두 판의 힘", len(still) > 3 and max(still) < 1e-9, f"기록 {len(still)} · 남는 몫 {max(still, default=9):.1e}")
        rep.check("운동량: 반지름이 자란 뒤 — 남는 몫이 10⁻⁵ 보다 작다", left < 1e-5, f"{left:.1e} (주기 경계 너머로 넘어가는 반지름이 한 걸음 늦어 꼭 0 은 아니다)")
        bed.save("mid")
        H = bed.H
        bed.advance(-d["v_S1"], 0)
        for _ in range(20):
            bed.advance(-d["v_S1"], 100)
        want, end = bed.state, bed.atoms()
    finally:
        bed.close()
    other = R.resume_bed(ctx, ctx.folder / "resumed", d, ctx.folder / "S1" / "mid", H)
    try:
        other.advance(-d["v_S1"], 0)
        for _ in range(20):
            other.advance(-d["v_S1"], 100)
        got, end2 = other.state, other.atoms()
    finally:
        other.close()
    gap = max(abs(x - y) for i in end for x, y in zip(end[i], end2[i]))
    rep.check("재시작 (MDR · 이력을 되돌려 넣음) = 이어 돈 것", rel(got.P_top_MPa, want.P_top_MPa) < 1e-9 and gap < 1e-9, f"2,000 걸음 뒤 자리 · 반지름 차 {gap:.1e} µm · 압력 {got.P_top_MPa:.9g} / {want.P_top_MPa:.9g} MPa")
    keep, R.MDR_COLUMNS = R.MDR_COLUMNS, ()
    try:
        worse = R.resume_bed(ctx, ctx.folder / "resumed_plain", d, ctx.folder / "S1" / "mid", H)
        try:
            for _ in range(20):
                worse.advance(-d["v_S1"], 100)
            bad = worse.state
        finally:
            worse.close()
    finally:
        R.MDR_COLUMNS = keep
    rep.check("알려진 결함: LAMMPS 재시작만으로는 답이 달라진다 (입자 이력이 버려진다)", rel(bad.P_top_MPa, want.P_top_MPa) > 1e-3, f"압력 {bad.P_top_MPa:.6g} ↔ {want.P_top_MPa:.6g} MPa → 실행기는 이어 돌리지 않는다")


# ───────────────────────── 결합 격자 (손 답이 있는 침대) ─────────────────────────

def lattice(num: dict, nx: int, nz: int, a: float) -> Tuple[dict, list, float, float, float]:
    """단순 입방 격자 — 이웃마다 같은 접촉.  z 로 누르면 세로 결합만 일한다: P = k_r u / d² (u = 층 사이 다가옴)."""
    R0 = num["R0_um"]
    d = 1.8 * R0
    L = nx * d
    H = (nz - 1) * d + 2.0 * R0
    at = lambda i, j, k: i * nx * nz + j * nz + k + 1  # noqa: E731
    atoms = {at(i, j, k): ((i + 0.25) * d, (j + 0.25) * d, R0 + k * d, R0) for i in range(nx) for j in range(nx) for k in range(nz)}
    area = math.pi * a * a
    contacts = []
    for i in range(nx):
        for j in range(nx):
            for k in range(nz):
                for q in (((i + 1) % nx, j, k), (i, (j + 1) % nx, k)) + (((i, j, k + 1),) if k + 1 < nz else ()):
                    x, y = sorted((at(i, j, k), at(*q)))
                    contacts.append((x, y, d, 1.0, area))
    return atoms, contacts, L, H, d


def bonded_lattice(a, out: Path, rep: Report) -> None:
    ctx = context(a, "f07", out / "lattice")
    num = dict(ctx.num, W_F07=0.40)
    atoms, contacts, L, H, d = lattice(num, 4, 8, 0.2)
    num["L_um"] = L
    ctx.num = num
    b = R.build_bonds(num, atoms, contacts, L, L, num["W_F07"], "hold")
    sub = ctx.folder / "S4"
    sub.mkdir()
    R.write_text(sub / "bonded.data", R.bonded_data(num, atoms, b, L, H))
    sign = R.bond_virial_sign(ctx)
    run = R.BondedBed(ctx, sub, atoms, b, H, b["T_b_min_us"] / 200, sign)
    try:
        run.s.do(f"write_dump all custom S3.dump {R.BPM_ATOM_COLUMNS} modify sort id format float %.15g")
        S3, = R.read_dump(sub / "S3.dump")
        ref = sub / "S3_reference.txt"
        R.write_text(ref, R.dump_text("S3 기준 덤프", S3, b["bonds"], {}))
        ends = {}
        Z = ctx.choices["s4_Z_over_solid"] * R.derive(R.demo_numbers(), 60)["Z_solid"]
        got = R.drive_s4(run, num["P_op_MPa"], num["v_S4"], num["hold_S4_steps"], num["band"], 100, 20, Z, num["plate_clip"], "from_start", 1e6, lambda p: ends.update({p: (run.hold_end(p, ref), run.state, run.H)}))
    finally:
        run.s.close()
    k_r = b["types"][0].k[0]
    for h in got["holds"]:
        P = h["P_op_MPa"]
        info, st, Hn = ends[P]
        now, = R.read_dump(sub / f"hold_{P:g}.dump")
        parts = R.rebuild_all(num, S3, now, b["bonds"])
        up = [x[0] for x, q in zip(parts, b["bonds"]) if abs(q["i"] - q["j"]) == 1]
        side = [x[0] for x, q in zip(parts, b["bonds"]) if abs(q["i"] - q["j"]) != 1]
        want = -st.P_top_MPa * R.MPA * d * d                    # 기둥 하나가 지는 힘 (압축 = 음)
        rep.check(f"격자 {P:g} MPa: 덤프에서 다시 만든 세로 결합 힘 = −P d²", rel(sum(up) / len(up), want) < 1e-3 and max(map(abs, side)) < 1e-2 * abs(want), f"{sum(up) / len(up):.6g} · 손 답 {want:.6g} nN")
        pv = st.P_top_MPa * 7 * d / Hn                          # 결합 몫만의 비리얼 = P × (층 사이 길이의 합 ÷ 높이)
        rep.check(f"격자 {P:g} MPa: 비리얼 압력 (압축 양) = P × 7d/H", rel(st.p_vir_MPa[2], pv) < 5e-3 and info["stress_MPa"][2] < 0, f"{st.p_vir_MPa[2]:.6g} · {pv:.6g} MPa")
        u = (H - Hn) / 7
        rep.check(f"격자 {P:g} MPa: 판이 내려온 거리 = 7 P d² / k_r", rel(u, st.P_top_MPa * R.MPA * d * d / k_r) < 1e-2, f"{u * 1e3:.5g} nm")
        rep.check(f"격자 {P:g} MPa: 101 기록 · 끝 기록이 대역 안 · 끊김 0", h["n_records"] == 101 and abs(st.P_top_MPa - P) <= 0.01 * P and info["n_bonds_alive"] == len(b["bonds"]), "정착 " + ("넘음" if not h["missed"] else " ".join(h["missed"])))
    # 결합 침대의 재시작
    deck = R.bonded_head(num, atoms, b) + f"fix in all nve/bpm/sphere\ntimestep {R.g17(b['T_b_min_us'] / 200)}\n"
    tail = "write_dump all custom {n} id x y z vx vy vz omegax omegay omegaz modify sort id format float %.17g\n"
    R.run_deck(ctx.cmd, sub, "in.one", deck + "velocity all create 1.0e5 12345 dist gaussian\nrun 500 post no\nwrite_restart half.restart\nrun 500 post no\n" + tail.format(n="one.dump"), ctx.deadline)
    again = ("newton off\natom_modify map array\nread_restart half.restart\n" + deck[deck.index("comm_modify"):deck.index("special_bonds")] + deck[deck.index("special_bonds"):deck.index("read_data")] + deck[deck.index("pair_style zero"):] + "run 500 post no\n" + tail.format(n="two.dump"))
    R.run_deck(ctx.cmd, sub, "in.two", again, ctx.deadline)
    A, B = (R.read_dump(sub / n)[0].by_id() for n in ("one.dump", "two.dump"))
    gap = max(abs(A[i][c] - B[i][c]) for i in A for c in "xyz")
    rep.check("재시작 (결합 침대) = 이어 돈 것", gap < 1e-11, f"500 걸음 뒤 자리 차 {gap:.1e} µm")


def refusals(a, out: Path, rep: Report) -> None:
    """잘못된 입력은 거부하거나 기술 중지 — 넘음으로 끝나면 안 된다."""
    def stops(f: Callable[[], object], kind) -> bool:
        try:
            f()
        except kind:
            return True
        except Exception:
            return False
        return False
    ctx = context(a, "f01", out / "refuse")
    num = ctx.num
    rep.check("거부: 없는 실행본", stops(lambda: R.Context("f01", "demo", num, ctx.choices, "/nonexistent/lmp", ctx.folder, 0.5, 4.0), R.Refuse))
    rep.check("거부: 표에 없는 제작압", stops(lambda: R.derive(num, 61), R.Refuse))
    rep.check("거부: 점착 · 구름 마찰을 켠 숫자", stops(lambda: R.mdr_model(dict(num, dgamma=1.0), R.derive(num, 60), 0.0), R.Refuse))
    rep.check("기술 중지: LAMMPS 가 모르는 명령", stops(lambda: ctx.deck("bad", "in.bad", "units micro\nnot_a_command 1\n"), R.TechnicalStop))
    s = R.Session(ctx.cmd, ctx.folder / "nan", ctx.deadline, 4.0)
    try:
        s.do("units micro\nvariable x equal 0.0")
        rep.check("기술 중지: 유한하지 않은 값", stops(lambda: s.read(["v_x", "ln(v_x)"]), R.TechnicalStop) or stops(lambda: s.read(["v_x"]), R.TechnicalStop))
    finally:
        s.close()
    late = R.Session(ctx.cmd, ctx.folder / "late", time.time() + 0.01, 4.0)
    try:
        time.sleep(0.05)
        rep.check("기술 중지: 시간 상한", stops(lambda: late.do("units micro"), R.TechnicalStop))
    finally:
        late.close()


def main(a) -> int:
    if not a.lmp or not a.out:
        raise R.Refuse("--lmp 와 --out 이 있어야 한다")
    R.need_python()
    out = R.new_folder(Path(a.out))
    rep, t0 = Report(), time.time()
    f = R.lammps_facts([R.need_file(a.lmp, "실행본")], out)
    print(f"실행본 {f['version']} · sha256 {f['sha256'][:12]}… · 다른 숫자 (구 60 · R 0.4 µm · 25 · 60 MPa) 로만 돈다")
    for part in (refusals, two_bodies, momentum_and_restart, small_beds, bonded_lattice):
        t = time.time()
        try:
            part(a, out, rep)
        except Exception as exc:                               # 한 묶음이 죽어도 나머지를 본다 — 죽은 것은 틀림이다
            what = Path(str(exc.filename)).name if isinstance(exc, OSError) and exc.filename else exc
            rep.check(part.__name__, False, f"{type(exc).__name__}: {what}")
        print(f"  ({part.__name__} {time.time() - t:.0f} s)", flush=True)
    bad = [r["name"] for r in rep.rows if not r["ok"]]
    R.write_json(out / "known.json", {"lammps": f, "checks": rep.rows, "n": len(rep.rows), "n_bad": len(bad), "seconds": round(time.time() - t0, 1),
                                      "code_sha256": {p: R.sha256(R.ROOT / p) for p in R.CODE_FILES + ("scripts/req04_f0_known.py",)}})
    print(f"알려진 답 시험: {len(rep.rows) - len(bad)} / {len(rep.rows)} 맞음 · {time.time() - t0:.0f} s" + ("" if not bad else " · 틀림: " + " / ".join(bad)))
    return 1 if bad else 0
