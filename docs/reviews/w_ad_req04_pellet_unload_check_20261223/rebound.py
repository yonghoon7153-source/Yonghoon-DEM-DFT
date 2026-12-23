"""펠릿 등록 v7.2 의 제하 단계 (S2) 설계 점검 — 등록하지 않은 숫자 (구 200 개 · 시드 12345 · 누르는 빠르기 2 m/s) 의 작은 침대가 놓은 뒤 얼마나 부푸나.
등록 침대의 결과가 아니다 · DEVELOPMENT_DATA_ONLY.  필요한 것 = F0 실행기 (scripts/req04_f0_runner.py · 가지 tmp/req04-f0-1223 의 8aed3bda1) 와 핀 판 LAMMPS.

    python3 rebound.py <이름> <점착 J/m²> <제하 빠르기 m/s> <압력 MPa> <구름 마찰> <실행본> <실행기 폴더 scripts> <새 결과 폴더>"""
import json, math, sys, time
from pathlib import Path
LMP, SCRIPTS, OUT = sys.argv[6], sys.argv[7], Path(sys.argv[8])
sys.path.insert(0, SCRIPTS)
import req04_f0_runner as R
name, dg, vu = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
P = int(sys.argv[4])
MUR = float(sys.argv[5])     # 구름 마찰 (논문 1.0 · k_roll = 9/4 µ² E R)
MUT = 0.3     # 미끄럼 마찰 (등록)
def model(num, d, mu):                                  # 등록 덱의 줄 그대로 · 쌍에만 Δγ (J/m² → ×1000 pg/µs²) · 판에는 점착 없음
    g = num["dgamma"] * 1e3 if mu > 0 else 0.0
    return (f"mdr {R.g17(num['E_GPa'] * R.GPA)} {R.g17(num['nu'])} {R.g17(num['Y_GPa'] * R.GPA)} {R.g17(g)} {R.g17(num['psi_b'])} {R.g17(d['eta'])} damping mdr 2 "
            f"tangential linear_history {R.g17(d['k_t'])} {R.g17(num['x_gt'])} {R.g17(MUT if mu > 0 else mu)}"
            + (f" rolling sds {R.g17(2.25 * MUR * MUR * num['E_GPa'] * R.GPA * num['R0_um'])} {R.g17(d['eta'])} {R.g17(MUR)}" if mu > 0 and MUR > 0 else ""))
R.mdr_model = model
num = R.registered_numbers()
num.update(N=200, L_um=5.0, v_S1={P: 2.0}, phi_window={P: (0.0, 1.0)}, hold_S1_steps=8000, dgamma=dg)
out = OUT / name
ctx = R.Context("f03", "demo", R.check_numbers(num), R.demo_choices(), LMP, R.new_folder(out), 2.0, 4.0)
d = R.derive(num, P)
d = dict(d, eta=2050.0)
t = time.time()
atoms, _ = R.s0_pack(ctx, out / 'S0', d, 12345)
bed = R.LammpsBed(ctx, out / 'S1', d, atoms)
TAB = []
def pairs():
    bed.s.do('write_dump all local look.dump c_pp[1] c_pp[2] c_pl[1] c_pl[2] c_pl[3] modify format float %.17g')
    f, = R.read_dump(bed.folder / 'look.dump')
    TAB.append({(int(min(r[0], r[1])), int(max(r[0], r[1]))): (r[3], r[4]) for r in f.rows})
    return len(f.rows), sum(1 for r in f.rows if r[3] > 0), sum(1 for r in f.rows if r[3] < 0)
try:
    h = R.drive_press_hold(bed, float(P), 2.0, 8000, 0.01, 100, 20, d['Z_solid'], 0.001, 'from_start', d['cap_S1'])
    top = bed.state; n1 = pairs()
    keep = []
    u = R.drive_unload(bed, vu, num['sig_S2_MPa'], num['ke_ratio'], h['W_comp_fJ'], num['settle_S2_steps'], 100, max_records=12000, on_record=lambda st, r: keep.append(r))
    end = bed.state; n2 = pairs()
finally:
    bed.close()
V = num['N'] * d['V0_um3'] / num['L_um'] ** 2
first = next(r for r in keep if r['P_top_MPa'] <= 0.05)
print(json.dumps({'이름': name, 'mu_roll': MUR, 'mu_t': MUT, 'dgamma': dg, 'v_unload': vu, 'P': P, 'H_가압 끝': round(top.H_um, 4), '충전(질량) 가압 끝': round(V / top.H_um, 4), 'p_xx 가압 끝 MPa': round(top.p_vir_MPa[0], 1),
  '되돌아옴 % (판 압력이 처음 0.05 이하)': round(100 * (first['H_um'] / top.H_um - 1), 2), 'p_xx 그때': round(first['p_vir_xx_MPa'], 2),
  '되돌아옴 % (끝)': round(100 * (end.H_um / top.H_um - 1), 2), '충전(질량) 끝': round(V / end.H_um, 4), 'p_xx 끝': round(end.p_vir_MPa[0], 3),
  '닿은 쌍 · 힘 내는 쌍 (가압 끝)': n1, '닿은 쌍 · 힘 내는 쌍 (끝)': n2, '제하 걸음': u['steps'], '초': round(time.time() - t)}, ensure_ascii=False), flush=True)
A0, A1 = TAB
keep_ = [k for k in A0 if k in A1 and A1[k][0] != 0.0]
rat = sorted(math.sqrt(A1[k][1] / A0[k][1]) for k in keep_ if A0[k][1] > 0)
print(json.dumps({'가압 끝 쌍 가운데 제하 끝에도 힘이 있는 몫': round(len(keep_) / len(A0), 3), '그 쌍의 반지름 비 (중앙)': round(rat[len(rat) // 2], 3) if rat else None}, ensure_ascii=False), flush=True)
(out / 'path.json').write_text(json.dumps(keep[::5]))
