"""늘어난 셀에서 낸 진동이 Li7PS6 의 자유 에너지를 얼마나 낮추나 — UMA 가 아닌 다른 공개 퍼텐셜로 부피를 바꿔 본다 (DFT 0 건 · CPU 10 분 안팎).
돌리기: python volume_check.py <mace32|chgnet> <스레드> <과제:화학식 수,…> <저장소> <모형 파일> <결과 JSON>
못 하는 것: 작은 셀의 Γ 점 진동만 본다 (도구는 2×2×2 셀을 쓴다). 그래서 절대값이 아니라 부피를 바꿀 때 바뀌는 양만 쓴다."""
import sys, json, gzip, time, warnings
warnings.filterwarnings('ignore')
import numpy as np, torch
which, thr = sys.argv[1], int(sys.argv[2]); torch.set_num_threads(thr)
REPO, MODEL, OUT = sys.argv[4], sys.argv[5], sys.argv[6]
sys.path.insert(0, REPO + '/tools/doping')
sys.dont_write_bytecode = True
import metal_site as M
from ase import Atoms
if which.startswith('mace'):
    from mace.calculators import MACECalculator
    calc = MACECalculator(model_paths=MODEL, device='cpu', default_dtype='float64' if '64' in which else 'float32')
else:
    from chgnet.model.dynamics import CHGNetCalculator
    calc = CHGNetCalculator(use_device='cpu')
raw = {}
for l in gzip.open(REPO + '/db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901/uma.jsonl.gz', 'rt'):
    d = json.loads(l)
    if '/v' in d['task']: raw[d['task']] = d
cells = json.load(open(REPO + '/db/inputs/cascade_metal_site_2026_12_29/cells.json'))
def cell_of(t):
    d = raw[t]
    if t.split('/')[0] in ('Li7', 'host'): a = d['V'] ** (1 / 3); return np.eye(3) * a
    c = cells[t.split('/')[0]]; return np.array(c['cell'])
def P(at): return -at.get_stress(voigt=True)[:3].mean() / M.GPA if hasattr(M, 'GPA') else -at.get_stress(voigt=True)[:3].mean() * 160.21766208
def vib(at):
    ms = np.array([M.MASS[s] for s in at.get_chemical_symbols()])
    x0 = at.get_positions(); f, u = M.modes(M.dynmat(M.hessian(at), (1, 1, 1), ms, (0, 0, 0)), ms); at.set_positions(x0)
    return f
KB, H = 8.617333262e-5, 4.135667696e-3   # eV/K · eV/THz
def F(f, T):
    f = np.maximum(np.abs(f), 0.5); x = H * f
    return float((x / 2).sum() + (0 if T == 0 else KB * T * np.log1p(-np.exp(-x / (KB * T))).sum()))
def U(f, T):
    f = np.maximum(np.abs(f), 0.5); x = H * f
    return float((x / 2).sum() + (0 if T == 0 else (x / np.expm1(x / (KB * T))).sum()))
if __name__ == '__main__':
    out = {}
    for t, nfu in [(a, int(b)) for a, b in (x.split(':') for x in sys.argv[3].split(','))]:
        d = raw[t]; c0 = cell_of(t); at = Atoms(d['sym'], positions=d['pos'], cell=c0, pbc=True); at.calc = calc
        V0 = at.get_volume(); rows = []
        for tag in ('같은 부피', '압력 0'):
            t0 = time.time()
            if tag == '압력 0':          # 모형 자신의 압력이 0 인 부피로 (모양은 그대로)
                for _ in range(6):
                    p = P(at)
                    if abs(p) < 0.03: break
                    s = (1 + p / 27.1) ** (1 / 3); at.set_cell(at.get_cell() * s, scale_atoms=True); M.optimize(at, 0.01)
            M.optimize(at, 0.005); p = P(at); f = vib(at)
            rows.append(dict(tag=tag, V=at.get_volume(), P=float(p), E=float(at.get_potential_energy()), lo=float(f[0]), F0=F(f, 0), F723=F(f, 723), F823=F(f, 823), U823=U(f, 823), U0=U(f, 0), wall=time.time() - t0))
            print(which, t, tag, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in rows[-1].items()}, flush=True)
        a, b = rows; dl = np.log(b['V'] / a['V'])
        if abs(dl) > 1e-4:
            print('  → 부피 %.2f %% · γ(823) %.2f · γ(0) %.2f · 화학식마다 F(823)−F(0) 의 변화 %+.4f eV · F(823) %+.4f · F(0) %+.4f' % (100 * (b['V'] / a['V'] - 1), -(b['F823'] - a['F823']) / dl / a['U823'], -(b['F0'] - a['F0']) / dl / a['U0'], ((b['F823'] - b['F0']) - (a['F823'] - a['F0'])) / nfu, (b['F823'] - a['F823']) / nfu, (b['F0'] - a['F0']) / nfu), flush=True)
        out[t] = dict(nfu=nfu, rows=rows)
    json.dump(out, open(OUT, 'w'), indent=1)
