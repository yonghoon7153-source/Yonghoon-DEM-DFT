#!/usr/bin/env python3
"""reread.py <회수 폴더> <판독 JSON> [저장소] — 눈금 단계를 원래 출력에서 다시 셈해 도구의 판독과 견준다.

도구 (tools/doping/metal_site.py) 의 함수를 쓰지 않는다. pw.x 의 출력 (gz) 에서 에너지 · 압력을, 입력에서 셀 · 원자 수 · k 격자를, 기록 (uma.jsonl.gz) 에서 진동수만 읽고
셈은 반박 HA 때 따로 쓴 식 (repro_read.py 의 Mine.gauge — 개정 1 의 글에서 옮겨 적은 것) 으로 한다.
못 하는 것: 진동수와 Li 배치 찾기는 다시 하지 않는다 (퍼텐셜이 있어야 한다). 판독 JSON 의 멈춤 사유 문장은 견주지 않는다 — 수만 견준다."""
import gzip, json, os, re, sys
import importlib.util
import numpy as np
RY, A = 13.605693122994, 0.529177210903
RAW, JS = sys.argv[1:3]; ROOT = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(__file__), '../../..'))
sys.argv = ['repro_read.py', '0', '0', ROOT]
sp = importlib.util.spec_from_file_location('repro_read', os.path.join(ROOT, 'kb/reviews/claude_HA_repro_2026_12_29/repro_read.py')); H = importlib.util.module_from_spec(sp); sp.loader.exec_module(H)
rd = lambda p: gzip.open(p, 'rt', encoding='utf-8', errors='replace').read()


def job(d):
    """잡 폴더 하나 → E (eV) · P (GPa) · V (Å³) · 원자 수 · k 격자 · 가장 큰 힘 (eV/Å). 이어 돌린 것이면 마지막 조각."""
    x, o = rd(os.path.join(d, 'x.in.gz')), rd(os.path.join(d, 'x.out.gz'))
    assert 'JOB DONE' in o and 'convergence NOT achieved' not in o, d
    e = [float(v) for v in re.findall(r'^!\s+total energy\s+=\s+(-?[\d.]+) Ry', o, re.M)]; p = [float(v) for v in re.findall(r'P=\s*(-?[\d.]+)\s*$', o, re.M)]
    L = x.split('\n'); i = L.index('CELL_PARAMETERS angstrom'); cell = np.array([[float(v) for v in L[i + 1 + k].split()] for k in range(3)])
    n = int(re.search(r'nat = (\d+)', x).group(1)); f = [[float(v) for v in m] for m in re.findall(r'force =\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)', o)][-n:]
    if "'relax'" in x:
        assert 'bfgs converged' in o, d
    return dict(E=e[-1] * RY, P=p[-1] / 10, V=abs(np.linalg.det(cell)), n=n, k=x.split('K_POINTS automatic\n')[1].split('\n')[0].strip(), fmax=float(np.abs(f).max()) * RY / A)


def main():
    uma = {r['task']: r for r in map(json.loads, filter(None, rd(os.path.join(RAW, 'uma.jsonl.gz')).split('\n')))}
    rec = {r['job']: r for r in map(json.loads, filter(None, rd(os.path.join(RAW, 'dft.jsonl.gz')).split('\n')))}
    dft = {}
    for d in sorted(os.listdir(os.path.join(RAW, 'dft'))):
        j = d.replace('__', '/'); dft[j] = dict(job(os.path.join(RAW, 'dft', d)), src=rec[j]['src']) if j in rec else None
        assert dft[j], f'{j}: 기록이 없는 잡'
    assert set(dft) == set(rec), set(dft) ^ set(rec)
    kd = [c for c in ('Li7', 'host') if c + '/kd' in dft]; low = lambda c: min((dft[f'{c}/x{i}'] for i in range(3) if f'{c}/x{i}' in dft), key=lambda r: r['E'])
    a, h = [(dft[c + '/kd']['E'] - low(c)['E']) / 4 for c in ('Li7', 'host')] if len(kd) == 2 else (0, 0)
    dense = max(abs(2 * a), abs(a / 2 - h)) > 0.02
    m = H.Mine(uma, dft, dft['Li2S/p0']['E'], dense); g = m.gauge(); t = json.load(open(JS, encoding='utf-8')); G = t['gauge']; bad, worst = [], 0.0

    def same(what, mine, tool):
        nonlocal worst
        d = abs(float(mine) - float(tool)); worst = max(worst, d)
        if d > 1e-4:
            bad.append(what)
        print(f"{'같다' if d <= 1e-4 else '⛔ 다르다'}  {what:<34s} {mine:+.4f}  {tool:+.4f}")
    for T in (0, 723, 823):
        same(f'Li₇PS₆ 반응 {T} K', g['X', T], G['X_eV_per_fu'][str(T)])
    for T in (723, 823):
        same(f'맞춤 {T} K', g['shift', T], G['shift'][str(T)]); same(f'ε 작은 쪽 {T} K', min(g['eps', T]), G['eps_host'][str(T)]['lo']); same(f'ε 큰 쪽 {T} K', max(g['eps', T]), G['eps_host'][str(T)]['hi']); same(f'E {T} K', g['E', T], G['E'][str(T)])
    same('진동의 몫 0 → 823 K', g['V', 823] - g['V', 0], G['dvib_0_823']); same('W 에 더하는 것', g['addW'], G['add_W'])
    nstop = int(max(abs(g['shift', T]) for T in (723, 823)) > 0.60) + int(abs(g['V', 823] - g['V', 0] + 0.062) > 0.10)
    for n, x, y in (('조건을 붙이나', g['cond'], G['needs_host']), ('맞춤 앞뒤를 다 보나', g['both'], G['both_needed']), ('촘촘한 k', dense, t['dense_k']), ('눈금의 멈춤 사유의 수', nstop, len(G['stop']))):
        print(('같다' if x == y else '⛔ 다르다'), '', n, x, y); bad += [n] if x != y else []
    print(f"잡 {len(dft)} · 가장 큰 힘 {max(r['fmax'] for j, r in dft.items() if '/x' in j):.4f} eV/Å · W {0.26814 + g['addW']:.4f} eV · 가장 큰 차 {worst:.1e} eV")
    print('✅ 모두 같다' if not bad else '⛔ 다른 것: ' + ' · '.join(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
