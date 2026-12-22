"""agy P1-7 재현 — check 가 못 잡는 고침 (카드 사본만 고친다)."""
import json, sys, copy
from pathlib import Path
R = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R/'tools/space'))
import htcs_designs as h
C = json.loads((R/h.CARD).read_text()); D = json.loads((R/h.OUT).read_text()); M = h.MACHINE
def t(name, f):
    c = copy.deepcopy(C); f(c)
    try: b = h.check(c, D, root=R); print(f'{name}: ' + (('통과 (정상)' if name == '그대로' else '못 잡는다 (통과)') if not b else f'잡는다 — {b[0][:70]}'))
    except BaseException as e: print(f'{name}: 도구가 죽는다 — {type(e).__name__}: {str(e)[:80]}')
t('그대로', lambda c: None)
t('섞임 온도 9999 K', lambda c: c[M]['thresholds'].update(T_mix_K=9999))
t('훑기 시작 배치 1', lambda c: c[M]['thresholds'].update(starts_per_batch=1))
t('전체 상한 1 GPU-h', lambda c: c[M]['caps_gpu_h'].update(total=1))
t('문턱 칸 통째로 지움', lambda c: c[M].pop('thresholds'))
t('상한 칸 통째로 지움', lambda c: c[M].pop('caps_gpu_h'))
t('섞임 표 지움', lambda c: c[M].pop('TS_eV_per_M'))
t('기하 칸 지움', lambda c: c[M].pop('geometry'))
t('G2 게이트 글 지움', lambda c: c['4_검증_게이트 (결과 전)'].pop('G2_구조_유지'))
t('본문 U ≤ 3 → 12', lambda c: c['4_검증_게이트 (결과 전)']['G4_도구_시험'].update({'(가)': '뒤집힌 짝 12 이하'}))
# Codex P1 — 이완이 허용한 마지막 걸음에서 수렴하면 '미수렴' 으로 적히나 (EMT 구리 · 에너지 값은 안 쓴다)
sys.path.insert(0, str(R/'tools/doping'))
from run_uma_screening import relax_structure
from ase.build import bulk
from ase.calculators.emt import EMT
def cu():
    a = bulk('Cu', cubic=True); a.positions[0] += .15; return a
a, _, n = relax_structure(cu(), EMT(), cell_relax=False); b, ok, _ = relax_structure(cu(), EMT(), steps=n, cell_relax=False)
print(f'필요한 걸음 {n} 을 그대로 상한으로 주면: 남은 힘 {abs(b.get_forces()).max():.3f} (문턱 0.05 아래) · 도구는 수렴 {ok} 라고 적는다')
