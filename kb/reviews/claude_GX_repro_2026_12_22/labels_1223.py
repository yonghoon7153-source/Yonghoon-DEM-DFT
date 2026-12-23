#!/usr/bin/env python3
"""논문 다섯 (Seol 2023 · Hwang 2024 · Kang 2023 · Hikima 2020 · Toan 2024) 을 더한 라벨과 '여는 조건' (GX 대조표 5 절 · 사용자 12-23).
시료 줄은 우리가 그림 · 본문 크롭을 열어 따로 적었고, litdb 조성표 (cation_series_lpscl_2026_12_23.tsv) 와 줄마다 기계로 맞춰 본다.
잣대 = 사용자가 정한 A (저자가 표시한 둘째 상만 · 회절을 보인 시료만 단상 · 안 넣은 시료에도 있는 상은 뺀다 · 열처리 없는 볼밀 논문은 뺀다).
B (다 센다) · C (A + 표시 없는 봉우리) · D (A 에 볼밀 논문까지) 는 결론이 잣대에 달렸는지 보는 것이고 라벨을 정하지 않는다.
여는 조건: '전하 × 원자번호' 와 '자리 전하 차 + c·원자번호' (c 0–1 을 0.002 씩 다) 가 둘 다 시험 (gate4) 에서 떨어지는 라벨 표.
쓰기: python3 -I labels_1223.py <저장소 뿌리>     못 하는 것: 상 동정 · 상의 양 · 무늬가 겹쳐 보이는 까닭 (여기서 판단하지 않는다)."""
import csv, importlib.util, sys
from pathlib import Path
import numpy as np
ROOT = Path(sys.argv[1]).resolve(); HERE = Path(__file__).resolve().parent
def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
h = load('hd', ROOT / 'tools/space/htcs_designs.py'); L = load('ls', HERE / 'label_samples.py')
import json
D = json.loads((ROOT / 'db/properties/space_htcs_designs.json').read_text(encoding='utf-8'))['designs']
card = json.loads((ROOT / 'db/properties/space_htcs_estimand_2026_12_22.json').read_text(encoding='utf-8'))
M, Q = {d['id']: d['M'] for d in D}, {d['id']: d['q'] for d in D}
G, P, O = h.GOOD, h.POOR, h.OPEN
N, NO = '—', '없음 (볼밀만)'
def rows(el, paper, site, heat, xs, ev):
    return [(el, paper, 'Li₆PS₅Cl', site, N, heat, x, seen, mark, host, peak, ev) for x, seen, mark, host, peak in xs]
Y, U = '예', '모름'                                                    # 회절을 보였나
NEW = (
    rows('Ga', 'seol2023', 'P', '500 °C 10 h', [(.013, Y, '', '', ''), (.025, Y, '', '', ''), (.038, Y, '', '', ''), (.05, Y, '', '', ''), (.075, Y, 'Li₂S + 불순물', '', '')], 'Fig. 1a · p.3')
    + rows('Sn', 'hwang2024', 'P', '있음', [(.05, Y, '', '', ''), (.10, Y, 'Li₄SnS₄', '', ''), (.15, Y, 'Li₄SnS₄ + Li₂S + LiCl', '', ''), (.20, Y, 'Li₄SnS₄ + Li₂S + LiCl', '', '')], 'Fig. 1a')
    + rows('Sn', 'kang2023', 'P', '550 °C 6 h', [(.025, Y, '', '', ''), (.05, Y, '', '', ''), (.075, Y, '', '', '≈27.3 · 35.05 · 50.35°'), (.10, Y, 'Li₂S + LiCl + Li₃PO₄', '', '')], 'Fig. 2a')
    + rows('Ca', 'hikima2020', '섞음', NO, [(.0101, U, '', '', ''), (.0204, U, '', '', ''), (.0309, Y, '', '', ''), (.0526, Y, '', '', ''), (.1111, Y, '', '', ''), (.25, Y, 'CaS', '', '')], 'Fig. 1')
    + rows('Sr', 'hikima2020', '섞음', NO, [(.0309, Y, 'Li₂S', 'Li₂S', '')], 'Fig. 3 · p.4') + rows('Ba', 'hikima2020', '섞음', NO, [(.0309, Y, 'Li₂S', 'Li₂S', '')], 'Fig. 3 · p.4')
    + rows('Zn', 'hikima2020', '섞음', NO, [(.0204, U, '', '', ''), (.0309, Y, 'Li₂S', 'Li₂S', '')], 'Fig. 3 · p.4') + rows('Al', 'hikima2020', '섞음', NO, [(.0204, Y, 'Li₂S', 'Li₂S', '')], 'Fig. 3 · p.4')
    + rows('Y', 'hikima2020', '섞음', NO, [(.0204, Y, 'Li₂S', 'Li₂S', ''), (.1111, Y, 'YCl₃ + Li₂S', 'Li₂S', '')], 'Fig. 3 · 6 · p.5')
    + rows('Ca', 'toan2024', 'Li', NO, [(.002, U, '', '', ''), (.005, Y, '', '', ''), (.03, Y, '', '', ''), (.05, Y, '', '', ''), (.10, Y, '', '', '')], 'Fig. 1a')
    + sum((rows(e, 'toan2024', 'Li', NO, [(x, Y, '', '', p)], 'Fig. 1b') for e, x, p in (('Mg', .03, ''), ('Ba', .03, '27.1–27.2°'), ('Zn', .03, '27.1–27.2°'), ('Al', .02, ''), ('Y', .02, '27.1–27.2°'))), []))

def tsv_check():
    """우리 줄 ↔ 듀엣 조성표: 논문 · 금속 · x · 회절을 보였나 · 저자 표시가 있나 — 하나라도 다르면 적는다."""
    p = ROOT / 'litdb/_curation/cation_series_lpscl_2026_12_23.tsv'
    R = list(csv.reader(p.open(encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE)); H, R = R[0], R[1:]
    def num(s):
        s = s.split('=')[1] if s.startswith('[카드 산술]') else s
        return round(float(s.strip().split()[0].split('(')[0]), 4)
    theirs = {}
    for r in R:
        el, x = r[1].split()[0], num(r[4])
        if el.startswith('없음') or x == 0: continue                    # 안 넣은 시료
        k = (r[0].split('_')[0], el, x); assert k not in theirs, k
        theirs[k] = (Y if not r[10].startswith('안 보임') else U, not r[11].startswith(('표시 없음', '본문: 표시 없음')))
    ours = {(r[1], r[0], round(r[6], 4)): (r[7], bool(r[8])) for r in NEW}
    diff = [f'{k}: 우리 {ours.get(k)} · 표 {theirs.get(k)}' for k in sorted(set(ours) | set(theirs)) if ours.get(k) != theirs.get(k)]
    return len(R), len(theirs), len(ours), diff

ROLL = {'A': (False, 'A'), 'B': (False, 'B'), 'C': (False, 'C'), 'D': (True, 'A')}
def labels(mode):
    mill, how = ROLL[mode]; R = L.R + [r for r in NEW if mill or r[5] != NO]
    return {e: L.label(e, how, R) for e in dict.fromkeys(r[0] for r in R)}, R
ID = {'Ag': 'Ag1', 'Mg': 'Mg2', 'Si': 'Si4', 'Al': 'Al3', 'Ca': 'Ca2', 'Y': 'Y3', 'La': 'La3', 'Nd': 'Nd3', 'Sb': 'Sb5', 'Ta': 'Ta5', 'Ga': 'Ga3', 'Zn': 'Zn2', 'In': 'In3', 'Sn': 'Sn4', 'Sr': 'Sr2', 'Ba': 'Ba2'}
def simple(cls):
    c = {k: v for k, v in cls.items() if v in (G, P)}; f = lambda fn: h.gate4({k: fn(k) for k in c}, c, M, Q)
    z = lambda k: h.atomic_number(M[k]); a = f(lambda k: Q[k] * z(k))
    cs = [x for x in np.arange(0, 1.001, .002) if f(lambda k: h.charge_gap(Q[k]) + x * z(k))['통과']]
    return a, cs
WORD = {'녹음': G, '거의 안 녹음': P, '미정': O}

def main():
    n, t, o, diff = tsv_check()
    print(f'조성표 {n} 줄 (안 넣은 시료 빼고 {t}) · 우리가 따로 적은 {o} 줄 → 다른 줄 {len(diff)}'); [print('  ', d) for d in diff]
    f = lambda v: '—' if v is None else f'{v:g}'; res = {m: labels(m)[0] for m in 'ABCD'}
    old = {e: L.label(e, 'A') for e in dict.fromkeys(r[0] for r in L.R)}
    print('| 원소 | 전 (12-22 · A) | A = 라벨 | B | C | D (볼밀까지) |\n|---|---|---|---|---|---|')
    cell = lambda v: '—' if v is None else f'{v[2]} ({f(v[0])} / {f(v[1])})'
    for e in res['D']: print(f'| {e} | ' + ' | '.join(cell(x) for x in (old.get(e), *(res[m].get(e) for m in 'ABCD'))) + ' |')
    out = {}
    for m in 'ABCD':
        cls = {ID[e]: WORD[v[2]] for e, v in res[m].items()}; a, cs = simple(cls); g, p = len(h.of(cls, G)), len(h.of(cls, P)); out[m] = (a['통과'], bool(cs))
        print(f'{m}: 녹음 {g} · 거의 안 녹음 {p} · 전하 × 원자번호 {"넘는다" if a["통과"] else "떨어진다"} (뒤집힌 짝 {a["뒤집힌_짝"]:g} / {a["한도"]}) · 자리 전하 차 + c·원자번호 {"넘는다" if cs else "떨어진다"}'
              + (f' (c {cs[0]:.3f}–{cs[-1]:.3f})' if cs else '') + f' → 여는 조건 {"참" if not a["통과"] and not cs else "거짓"}')
    # 음성 확인 — 조건이 참이 되는 표도 알아보나 · 우리 줄 하나를 바꾸면 표 대조가 잡나
    base = {ID[e]: WORD[v[2]] for e, v in res['A'].items()}; a, cs = simple({**base, 'Na1': P}); assert not a['통과'] and not cs, 'Na 가 거의 안 녹음이면 참이어야 한다'
    i = next(i for i, r in enumerate(NEW) if r[0] == 'Ga' and r[6] == .05); keep = NEW[i]; NEW[i] = keep[:8] + ('Li₂S',) + keep[9:]
    assert len(tsv_check()[3]) == 1, '줄 하나를 바꿨는데 대조가 못 잡는다'
    assert labels('A')[0]['Ga'][1] == .05; NEW[i] = keep
    assert res['A']['Sn'][2] == '미정' and res['A']['Ga'][2] == '거의 안 녹음' and labels('A')[0] == res['A']
    print('확인 4 통과 (Na 를 넣으면 조건이 참 · 줄 하나 바꾸면 대조가 잡음 · Sn 미정 · Ga 거의 안 녹음)')
if __name__ == '__main__': main()
