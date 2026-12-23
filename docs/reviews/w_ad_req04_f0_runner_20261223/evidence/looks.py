#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""선택값 (choices_proposed.json) 을 고른 근거 — 등록하지 않은 숫자의 작은 시험 일곱.  등록 침대의 결과가 아니다.

    python3 looks.py <실행본> <새 폴더> > looks.txt

① 판을 세우는 법 두 가지 ② 되먹임 계수 ③ S4 되먹임 계수 (손 답이 있는 결합 격자) ④ 힘은 있는데 면적이 0 인 접촉 ⑤ 빠르기
⑥ 에너지 점검에서 결합을 끊기게 둘 때와 안 둘 때 ⑦ S0 (겹침 없는 처음 자리 · 등록 크기 · 등록하지 않은 시드).
①② 는 구 200 개 (상자 5 µm) · 압력 7 · 20 · 330 MPa 다 — 기록하는 것은 '압력 ÷ 목표압' 뿐이고 밀도 · 접촉 반지름은 찍지 않는다.
"""
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
import req04_f0_known as K  # noqa: E402
import req04_f0_runner as R  # noqa: E402

LMP, OUT = sys.argv[1], R.new_folder(Path(sys.argv[2]))
say = lambda *x: print(*x, flush=True)  # noqa: E731


def context(name, num):
    return R.Context("f03", "demo", num, R.demo_choices(), LMP, R.new_folder(OUT / name), 2.0, 4.0)


def press(name, P, v, eta, Z, slow, hold=8000):
    num = R.registered_numbers()
    num.update(N=200, L_um=5.0, v_S1={P: v}, phi_window={P: (0.0, 1.0)}, hold_S1_steps=hold)
    ctx = context(name, R.check_numbers(num))
    d = dict(R.derive(num, P), eta=eta)
    atoms, _ = R.s0_pack(ctx, ctx.folder / "S0", d, 12345)
    bed = R.LammpsBed(ctx, ctx.folder / "S1", d, atoms)
    try:
        h = R.drive_press_hold(bed, float(P), v, hold, 0.01, 100, 20, Z, 0.001, slow, d["cap_S1"])
    finally:
        bed.close()
    p = [r["P_top_MPa"] / P for r in h["rows"] if r["phase"] == "hold"]
    ok = min(p) >= 0.99 and max(p) <= 1.01
    say(f"  {P:>4} MPa · {v} m/s · Z {Z:.0f} · {slow:<10} → 유지 기록 {min(p):.4f}–{max(p):.4f} 배 · {'모두 ±1 % 안' if ok else '대역을 벗어난 기록 있음'} · 끝 {p[-1]:.4f}")


Zs = R.derive(R.registered_numbers(), 10)["Z_solid"]
say("① 판을 세우는 법 (Z = 고체 √(ρM))")
for P, v, eta in ((7, 0.3, 820.0), (20, 0.3, 820.0)):
    for slow in ("from_start", "after_band"):
        press(f"stop_{P}_{slow}", P, v, eta, Zs, slow)
say("② 되먹임 계수 (330 MPa · 2 m/s)")
for Z in (2000.0, Zs):
    press(f"Z{Z:.0f}", 330, 2.0, 2050.0, Z, "from_start")

say("③ S4 되먹임 계수 — 결합 격자 4×4×8 (4 → 5 MPa · 유지 10,000 걸음 · 정착은 봉인 모듈의 (ㄱ)–(ㄹ))")
for slow, f in [(w, x) for w in ("after_band", "from_start") for x in (1.0, 0.7, 0.5, 0.35, 0.25, 0.15)]:
    ctx = context(f"s4_{slow}_{f}", R.demo_numbers())
    num = dict(ctx.num, W_F07=0.40)
    atoms, contacts, L, H, _ = K.lattice(num, 4, 8, 0.2)
    num["L_um"] = L
    ctx.num = num
    b = R.build_bonds(num, atoms, contacts, L, L, 0.40, "hold")
    sub = ctx.folder / "S4"
    sub.mkdir()
    R.write_text(sub / "bonded.data", R.bonded_data(num, atoms, b, L, H))
    run = R.BondedBed(ctx, sub, atoms, b, H, b["T_b_min_us"] / 200, True)
    try:
        got = R.drive_s4(run, num["P_op_MPa"], num["v_S4"], 10000, 0.01, 100, 20, f * R.derive(R.demo_numbers(), 60)["Z_solid"], 0.001, slow, 1e6)
    finally:
        run.s.close()
    say(f"  {slow:<10} · Z / 고체 {f:<4} → " + " · ".join(f"{h['P_op_MPa']:g} MPa {'정착' if not h['missed'] else 'N/A ' + ' '.join(h['missed'])} (반쪽 차 {h['window']['P_plate_half_drift_rel']:.1e})" for h in got["holds"]))

say("④ 힘은 있는데 MDR 면적이 0 — 두 구를 항복 변위의 몇 배까지 눌렀다 놓을 때")
num = R.demo_numbers()
d, R0 = R.derive(num, 60), num["R0_um"]
dy = R.yield_side_um(R0, num["E_GPa"], num["nu"], num["Y_GPa"], 4.4)
for peak in (1.02, 1.1, 1.5, 3.0):
    n = 2000
    v = 2 * peak * dy / (n * d["dt_us"])
    deck = (R.HEAD_MDR.format(b="f f f", cut="1.6") + f"region box block -2 2 -2 2 -2 3\ncreate_box 1 box\ncreate_atoms 1 single 0 0 0\ncreate_atoms 1 single 0 0 {2 * R0}\nset group all diameter {2 * R0} density {num['rho']}\n"
            + R.mdr_pair_line(num, dict(d, eta=0.0)) + f"\nneighbor 0.2 bin\ntimestep {R.g17(d['dt_us'])}\ngroup a id 1\ngroup b id 2\nvelocity b set 0 0 {R.g17(-v)}\nfix ma a move linear 0 0 0\nfix mb b move linear 0 0 {R.g17(-v)}\nrun 0 post no\n"
            "compute pl all pair/local force p13 cutoff radius\ncompute F all reduce sum c_pl[1] inputs local\ncompute A all reduce sum c_pl[2] inputs local\nthermo 0\n"
            f"run {n} post no\nunfix mb\nvelocity b set 0 0 {R.g17(v)}\nfix mb b move linear 0 0 {R.g17(v)}\nfix o all print 5 \"$(z[2]:%.15g) $(c_F:%.15g) $(c_A:%.15g)\" file u.txt screen no\nrun {n} post no\n")
    R.run_deck([LMP], OUT / f"zero_{peak}", "in.z", deck, time.time() + 60)
    rows = [tuple(map(float, x.split())) for x in (OUT / f"zero_{peak}" / "u.txt").read_text().splitlines()[1:]]
    bad = [F for _, F, A in rows if F > 0 and A <= 0]
    say(f"  δ_Y 의 {peak} 배까지 → 제하 기록 {len(rows)} 가운데 {len(bad)} · 그때 힘은 꼭대기의 {max(bad, default=0) / max(F for _, F, _ in rows):.0%} 까지")

say("⑤ 빠르기 (구 1,000 개 · 상자 7.2 µm · 다른 숫자 · 한 코어 · 이 기계는 다른 일과 나눠 쓰는 중)")
num = R.demo_numbers()
num.update(N=1000, L_um=7.2, v_S1={280: 4.0}, phi_window={280: (0.0, 1.0)}, eta_factor=4e2)
ctx = context("speed", R.check_numbers(num))
d = R.derive(num, 280)
atoms, _ = R.s0_pack(ctx, ctx.folder / "S0", d, 4242)
bed, track = R.LammpsBed(ctx, ctx.folder / "S1", d, atoms), R.OverlapTracker(7.2, 7.2)
lam = pyt = 0.0
last = 0
try:
    while bed.state.P_top_MPa < 280.0:
        a = time.time()
        bed.advance(-4.0, 100)
        c = time.time()
        track.add(bed.state.step, bed.atoms())
        lam, pyt = lam + c - a, pyt + time.time() - c
        if bed.state.step - last >= 6000:
            n = bed.state.step - last
            say(f"  쌓인 정도 (질량 ÷ 상자) {1000 * d['V0_um3'] / 7.2 ** 2 / bed.H:.2f} · 접촉 수 {2 * len(track.pairs) / 1000:.1f} → {1000 * n / lam:.2e} 입자·걸음/초 · 기록 일은 그 {pyt / lam:.0%} · 메모리 {bed.s.peak_gb:.3f} GB")
            last, lam, pyt = bed.state.step, 0.0, 0.0
finally:
    bed.close()

say("⑥ F0-6 에너지 점검 — 결합이 끊기게 둘 때 (yes) 와 안 둘 때 (no) · 구 60 개 · 60 MPa 침대 · 10⁴ 걸음 · 등록 선 1e-3")
num = R.demo_numbers()
ctx = context("energy_bed", num)
bed = R.run_bed(ctx, ctx.folder, 60, R.DEMO_SEED)
for word in ("yes", "no"):
    c = R.Context("f05", "demo", num, dict(R.demo_choices(), energy_check_break=word), LMP, R.new_folder(OUT / f"energy_{word}"), 2.0, 4.0)
    atoms, b = R.prepare(c, 60, ctx.folder, bed, c.folder / "P60")
    say(f"  {word:<3} → " + " · ".join(f"T_b,min/{t['div']}: 요동 {t['fluct']:.1e} (끊김 {t['n_bonds_broken']})" for t in (R.energy_trial(c, c.folder / "P60", atoms, b, div) for div in (200, 400))))

say("⑦ S0 — 구 2,112 개 · 상자 12 µm · 등록하지 않은 시드 여섯 (자리만 · 누르지 않음)")
num = R.registered_numbers()
ctx, d = context("s0", num), R.derive(num, 400)
taken = {R.seed_for(P, k) for P in (10, 100, 400) for k in (1, 2, 3)}
for seed in (777, 12345, 4242, 31, 2718, 161803):
    assert seed not in taken
    t = time.time()
    _, s0 = R.s0_pack(ctx, ctx.folder / str(seed), d, seed)
    say(f"  시드 {seed:<6} → 겹침 0 · 충전율 {s0['phi0']:.4f} · 가장 가까운 두 중심 {s0['nearest_pair_um']:.4f} µm · {s0['steps']} 걸음 · {time.time() - t:.1f} 초")
