#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""가압 유지 끝의 접촉을 결합하는 길 (bond_state = S1_end) 에 뜻밖의 것이 있나 — 작은 침대 (구 200 개 · 상자 5 µm · 등록하지 않은 시드 · 20 · 250 · 450 MPa · 누르는 빠르기 2 m/s).

    python3 s1end_check.py <실행본> <새 폴더> <압력,…> <시드,…> [구 수] [norest]     # norest = 접촉만 세고 결합 · 다시 누르기는 건너뜀 · 압력 뒤의 h = 가압 유지 끝까지만 (예: 420h)

DEVELOPMENT_DATA_ONLY · 등록 침대의 결과가 아니다.  수 · 몫 · 비 · 정착만 적는다 — 약한 입계 분포 (φ · σ · G) 는 셈하지도 찍지도 않는다.
"""
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
import req04_f0_runner as R  # noqa: E402

LMP, OUT = sys.argv[1], R.new_folder(Path(sys.argv[2]))
Ps, seeds = [(int(x.rstrip("h")), x.endswith("h")) for x in sys.argv[3].split(",")], [int(x) for x in sys.argv[4].split(",")]
N = int(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5] != "norest" else 200               # 구 수 (상자 바닥은 5 µm 그대로 → 많을수록 키 큰 침대)
taken = {R.seed_for(P, k) for P in (10, 100, 400) for k in (1, 2, 3)}
assert not taken & set(seeds) and not {10, 100, 400} & {p for p, _ in Ps}
say = lambda *x: print(*x, flush=True)  # noqa: E731


def context(item, folder, num, **ch):
    return R.Context(item, "demo", num, R.check_choices(dict(R.load_choices(R.ROOT / R.CHOICES_FILE), mc_points=20000, **ch)), LMP, R.new_folder(folder), 2.0, 4.0)


def pressed_only(ctx, folder, P, seed):
    """S0–S1 만 → (가압 유지 끝의 자리, 접촉, 높이, 유지 기록, 가장 큰 겹침)."""
    num, d = ctx.num, R.derive(ctx.num, P)
    start, _ = R.s0_pack(ctx, folder / "S0", d, seed)
    bed, track = R.LammpsBed(ctx, folder / "S1", d, start), R.OverlapTracker(num["L_um"], num["L_um"])
    try:
        h = R.drive_press_hold(bed, float(P), d["v_S1"], num["hold_S1_steps"], num["band"], 100, ctx.choices["ctl_every"], Z1 * d["Z_solid"], num["plate_clip"], "from_start", d["cap_S1"], lambda st, row: track.add(st.step, bed.atoms()) if st.step % 1000 == 0 else None)
        return bed.atoms(), bed.still_contacts(), bed.H, h["hold"], track.worst["side_over_R"]
    finally:
        bed.close()


Z1 = 2.0                                                       # 위 판 계수 = 고체 √(ρM) 의 2 배 (1 배는 450 MPa 에서 출렁인다 — looks ⑧)
for P, hold_only in Ps:
    for seed in seeds:
        t = time.time()
        num = R.registered_numbers()
        num.update(N=N, L_um=5.0, v_S1={P: 2.0}, phi_window={P: (0.0, 1.0)}, eta_factor=2.5e3, hold_S1_steps=8000)
        num = R.check_numbers(num)
        base = OUT / f"P{P}_s{seed}"
        ctx = context("f03", base / "bed", num, plate_slowdown="from_start", ctl_Z_over_solid=Z1)
        if hold_only:
            at, con, H, h, w = pressed_only(ctx, ctx.folder, P, seed)
            a = R.contact_summary(con, {i: x[3] for i, x in at.items()})
            say(f"■ {P} MPa · 시드 {seed} · 구 {N} · 높이 {H:.2f} µm · 유지 {h['P_min_MPa'] / P:.3f}–{h['P_max_MPa'] / P:.3f} 배 · 미는 쌍 {a['n_active']} · 면적 0 = {a['n_a_nonpositive']} · 접촉 반지름 ÷ 작은 구 반지름 최대 {a['a_over_R_max']:.3f} (1 이상 {a['n_a_ge_R']} 쌍) · 두 쪽 겹침 ÷ 반지름 최대 {w:.3f} · {time.time() - t:.0f} 초")
            top = sorted((math.sqrt(max(A, 0.0) / math.pi) / min(at[i][3], at[j][3]) for i, j, _, F, A in con if F > 0.0), reverse=True)
            say(f"  접촉 반지름 ÷ 작은 구 반지름: 큰 것부터 {' '.join(f'{x:.3f}' for x in top[:6])} · 0.9 이상 {sum(x >= 0.9 for x in top)} · 0.95 이상 {sum(x >= 0.95 for x in top)}")
            R.write_state(ctx.folder, "S1_end", at, con)
            r = {"H_hold_um": H, "H_S2_um": H}
            if "norest" in sys.argv:
                continue
        else:
            r = None
        if r is None:
            r = R.run_bed(ctx, ctx.folder, P, seed)
            a, z, k = r["contacts_S1_end"], r["contacts_S2_end"], r["unloading"]
            say(f"■ {P} MPa · 시드 {seed} · 유지 {r['hold']['P_min_MPa'] / P:.3f}–{r['hold']['P_max_MPa'] / P:.3f} 배 · 제하 되돌아옴 {r['recovery_pct']:.1f} % · 침대 {time.time() - t:.0f} 초")
            say(f"  가압 유지 끝: 닿은 쌍 {a['n_touching']} · 미는 쌍 {a['n_active']} · 힘은 있는데 면적 0 = {a['n_a_nonpositive']} · 접촉 반지름 ÷ 작은 구 반지름 최대 {a['a_over_R_max']:.3f} (1 이상 {a['n_a_ge_R']} 쌍) · 두 쪽 겹침 ÷ 반지름 최대 {r['overlap']['max_side_over_R']:.3f}")
            say(f"  제하 끝    : 힘 있는 쌍 {z['n_active']} · 면적 0 = {z['n_a_nonpositive']} · 접촉 반지름 ÷ 작은 구 반지름 최대 {z['a_over_R_max']:.3f}")
            say(f"  둘의 거리  : 밀던 쌍 {k['n_push_hold']} 가운데 남은 쌍 {k['n_kept']} ({k['kept_share']:.1%}) · 새로 생긴 쌍 {k['n_new']} · 남은 쌍의 반지름 비 (중앙) {k['radius_ratio_median']:.3f}")
        for state in ("S1_end",):                              # 제하 끝을 결합한 침대의 다시 누르기는 뺐다: 무른 망이라 단계 상한까지 가고 (20 MPa · 두 시드) 등록 덱에서는 알갱이를 잃는다
            sub = base / state
            try:
                c = context("f05", sub, num, bond_state=state)
                atoms, b = R.prepare(c, P, ctx.folder, r, sub / "net")
                dt = b["T_b_min_us"] / num["dt_div"][0]
                H = r[R.STATE_HEIGHT[state]]
                # (가) 하중 없이 두기: 판은 서 있고 처음 속도 0
                (sub / "rest").mkdir()
                (sub / "rest" / "bonded.data").write_bytes((sub / "net" / "bonded.data").read_bytes())
                bed = R.BondedBed(c, sub / "rest", atoms, b, H, dt, True)
                try:
                    P0, n0 = bed.state.P_top_MPa, bed.s.read(["bonds", "c_pe"])
                    st = bed.advance(0.0, 20000)
                    n1 = bed.s.read(["bonds", "c_pe"])
                    bed.s.do("write_dump all custom rest.dump id x y z modify sort id format float %.17g")
                finally:
                    bed.s.close()
                f, = R.read_dump(sub / "rest" / "rest.dump")
                far = max(R._norm(R.minimum_image((q[1] - atoms[int(q[0])][0], q[2] - atoms[int(q[0])][1], q[3] - atoms[int(q[0])][2]), 5.0, 5.0)) for q in f.rows)
                say(f"  [{state}] 결합 {len(b['bonds'])} (면적 0 이라 뺀 쌍 {b['n_force_without_area']} · 힘의 {b['force_share_without_area']:.2%}) · 하중 없이 20,000 걸음: 끊김 {int(n0[0] - n1[0])} · 가장 멀리 간 입자 {far:.1e} µm · 에너지 {n1[1]:.1e} fJ · 판 압력 {st.P_top_MPa:.1e} MPa")
                say(f"      결합이 하나도 없는 알갱이 {b['n_free']} / {N}")
                # (나) 다시 누르기 2.5 → 3.0 MPa (등록 속도 · 유지 · 정착 규칙 · 개정 A4 · A7) — 판 계수 둘: 개정 A6 의 0.35 · 결합망 자신의 √(ρM)
                for coef in (0.35, "network"):
                    where = sub / f"S4_{coef}"
                    where.mkdir()
                    (where / "bonded.data").write_bytes((sub / "net" / "bonded.data").read_bytes())
                    bed = R.BondedBed(c, where, atoms, b, H, dt, True)
                    try:
                        cap = 4.0e5
                        n0, left = bed.s.read(["bonds"])[0], {}
                        Z = R.s4_coefficient(num, dict(c.choices, s4_Z_over_solid=coef), R.derive(num, P), bed)
                        got = R.drive_s4(bed, num["P_op_MPa"], num["v_S4"], num["hold_S4_steps"], num["band"], 100, c.choices["ctl_every"], Z, num["plate_clip"], "from_start", cap,
                                         lambda p: left.update({p: (bed.s.read(["bonds"])[0], bed.state)}))
                        name = f"{coef}" if coef != "network" else f"결합망 {Z.z / R.derive(num, P)['Z_solid']:.2f}"
                        say(f"      계수 {name} × 고체: " + " | ".join(
                            f"{h['P_op_MPa']} MPa {'정착' if not h['missed'] else 'N/A ' + ' '.join(h['missed'])} (대역까지 {h['steps_to_band']} · 반쪽 차 {h['window']['P_plate_half_drift_rel']:.1e}) 끊긴 결합 {int(n0 - left[h['P_op_MPa']][0])} / {int(n0)} · 아래 판 {left[h['P_op_MPa']][1].P_bot_MPa:.3f} · 줄어든 높이 {100 * (1 - left[h['P_op_MPa']][1].H_um / H):.3f} %" for h in got["holds"]))
                    finally:
                        bed.s.close()
                say(f"      판과 함께 가는 알갱이 위 {bed.riders[0]} · 아래 {bed.riders[1]} · dt {dt * 1e6:.2f} ps")
            except (R.TechnicalStop, R.Refuse) as exc:
                say(f"  [{state}] 멈춤: {exc}")
        say(f"  ({time.time() - t:.0f} 초)")
