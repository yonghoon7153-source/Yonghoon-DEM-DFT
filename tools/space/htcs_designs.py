#!/usr/bin/env python3
"""htcs_designs.py — 우주 HTCS 0 단: 규칙으로 뽑은 도펀트 목록 (에너지 계산 0 건) · 봉인 자료 점검 · 카드 대조.

카드  db/properties/space_htcs_estimand_2026_12_22.json   (트랙 우주배터리 · 1저자 = 사용자)
입력  db/properties/dopant_pool_audit.json                 (S6 · MP 규칙 R1–R7 로 센 이원 화합물)
      db/external/pymatgen_oxidation_states/common_2026_12_15.json   (흔한 산화수 표)

  build [--out F]   S6 화합물 → 형식전하 → (원소, 산화수) → Li₂₄P₄S₂₀Cl₄ 에 M 하나를 넣은 셀 조성
  shape             봉인 원자료 (91 종 · 축 ① · ③) 에서 '조성 꼴' 이 값을 얼마나 정하는지 다시 센다
  geometry          호스트 구조에서 빈 Li 자리 · 대칭 · 서로 다른 시작 배치 수를 센다 (기하만 · numpy · scipy · ase)
  check [--card F]  카드의 셈 · 대조 라벨 인용 · 정확 확률 · 섞임 엔트로피 · 기하가 목록 · digest · 구조와 같은지 본다
  --selftest        합성 입력 (양성 + 음성)

규칙 (카드 §2-0 과 같다)
  · 형식전하: O −2 · S −2 · N −3 · F · Cl · Br · I −1 → M 의 q 가 정수이고 '흔한 산화수' 표에 있을 때만 남긴다.
    예외 하나 = Cu¹⁺ (표에는 2 만 있다 · 91 명단에 Cu₂O 가 있다).
  · 음이온은 후보를 늘리지 않는다 — 셀에는 M 만 넣고 음이온은 호스트의 S · Cl 그대로다.
  · 자리: q ≤ 2 → Li 자리 · q = 3, 4 → Li 자리와 P 자리 둘 다 · q ≥ 5 → P 자리. 전하는 Li 수로만 맞춘다.
  · 후보 목록 자격: 귀금속 · d 껍질이 일부만 찬 전이금속 (d¹–d⁹ = 족 번호 − q) · q ≥ 6 은 지도에는 남기고 후보 목록에서는 뺀다.

이 도구가 못 하는 것
  · 도펀트가 들어가는지 · 좋은지 말하지 않는다 — 조성만 만든다 (에너지 없음).
  · 형식전하는 셀의 Li 수를 정할 뿐이다. 황화물 안의 실제 산화수가 아니다 (특히 q ≥ 6 · 전이금속).
  · MP 에 없는 화합물 · 삼원 이상 전구체 · 비화학량은 못 본다 (S6 의 한계를 그대로 물려받는다).
  · '흔한 산화수' 표 밖의 산화수 (예 Ti³⁺ · Mn³⁺ · Mo⁵⁺) 는 버려지고, 버린 목록만 남는다.
  · shape 는 91 종 봉인값의 기술 통계다 — 원인을 증명하지 않는다.
  · geometry 의 '빈 자리' 는 음이온 넷이 만든 구멍의 기하다 — Li 가 거기서 안정하다는 뜻이 아니다.
  · 섞임 엔트로피 (mix_ts) 는 자리마다 아무렇게나 섞인다고 본 어림이다 — 진동 · 상호작용 · 호스트 Li 의 무질서는 없다.
  · check 는 인용문이 digest 에 있는지만 본다 — 논문 원문이 맞는지는 digest 를 쓴 사람의 몫이다.
"""
import argparse
import json
import re
import sys
import tempfile
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations
from math import comb, factorial, log, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'cascade'))
from dopant_pool_audit import FETCH_ANIONS, Stop, parse_formula, sha256_file, split_mx, stop  # noqa: E402

S6 = 'db/properties/dopant_pool_audit.json'
OXI = 'db/external/pymatgen_oxidation_states/common_2026_12_15.json'
OUT = 'db/properties/space_htcs_designs.json'
CARD = 'db/properties/space_htcs_estimand_2026_12_22.json'
DIGESTS = 'litdb/papers'
HOST_CIF = 'db/structures/comp1_V0_k444.cif'
MACHINE = 'machine (도구가 읽는 칸)'

QX = {'O': -2, 'S': -2, 'N': -3, 'F': -1, 'Cl': -1, 'Br': -1, 'I': -1}
HOST = {'Li': 24, 'P': 4, 'S': 20, 'Cl': 4}                      # comp1 k444 셀 · 4 화학식 단위
HOST_Q = {'Li': 1, 'P': 5, 'S': -2, 'Cl': -1}
K_B = 8.617333e-5                                               # eV/K
T_SYN = 823                                                     # K · 550 °C (아지로다이트 소성에 흔한 온도)
VOID_LI, VOID_P, ADD_GAP = 2.0, 2.6, 2.0                        # Å · 빈 자리에서 Li 까지 · P 까지 · 더한 Li 끼리 최소 거리
CLASSES = ('녹음', '거의 안 녹음', '짝 시험만', '기록만')
EXCEPT = {('Cu', 1): 'Cu¹⁺ — 흔한 산화수 표에는 2 만 있다 (ICSD 표에는 1 이 있다) · 91 명단의 Cu₂O 가 이 산화수다'}
NOBLE = {'Ru', 'Rh', 'Pd', 'Os', 'Ir', 'Pt', 'Au'}
F4 = {'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu'}
F4_VALENCE = {'Ce', 'Pr', 'Sm', 'Eu', 'Tb', 'Tm', 'Yb'}           # 산화수가 둘 이상인 란타넘족
PLUS_U = {'Co', 'Cr', 'Fe', 'Mn', 'Mo', 'Ni', 'V', 'W'}           # MP 가 산화물 · 불화물에서만 +U 를 쓰는 원소
D_GROUP = {'Sc': 3, 'Ti': 4, 'V': 5, 'Cr': 6, 'Mn': 7, 'Fe': 8, 'Co': 9, 'Ni': 10, 'Cu': 11, 'Zn': 12,
           'Y': 3, 'Zr': 4, 'Nb': 5, 'Mo': 6, 'Ru': 8, 'Rh': 9, 'Pd': 10, 'Ag': 11,
           'Hf': 4, 'Ta': 5, 'W': 6, 'Re': 7, 'Os': 8, 'Ir': 9, 'Pt': 10, 'Au': 11}   # 족 번호 − q = d 전자 수

SHAPE_SRC = {
    '①': {'host': 'db/raw/cascade_axis_ncm_v2_2026_11_04/host.jsonl',
          'designs': 'db/raw/cascade_axis_ncm_v2_2026_11_04/designs_lno.jsonl', 'cathode': 'LNO_half'},
    '③': {'host': 'db/raw/cascade_axis_li_2026_11_04/host_li.jsonl',
          'designs': 'db/raw/cascade_axis_li_2026_11_04/designs_li.jsonl', 'cathode': 'Li'},
}


def read_json(p, root=ROOT):
    return json.load(open(Path(root) / p, encoding='utf-8'))


# ───────────────────────── 0 단: 목록 ─────────────────────────

def formal_q(formula):
    """이원 화합물의 (M, X, q). q 는 Fraction (정수가 아닐 수 있다)."""
    c = parse_formula(formula)
    m, x = split_mx(c, FETCH_ANIONS)
    if m is None:
        stop(f'이원 (금속 + 음이온) 이 아니다: {formula}')
    return m, x, Fraction(-QX[x] * c[x], c[m])


def classify(formula, common, icsd):
    """→ (M, X, q, 상태). 상태: 흔한 · 예외 · ICSD 만 · 표 밖 · 비정수."""
    m, x, q = formal_q(formula)
    if q.denominator != 1:
        return m, x, float(q), '비정수'
    q = int(q)
    if m not in common:
        stop(f'산화수 표에 없는 원소: {m} ({formula})')
    if q in (common[m] or []):
        return m, x, q, '흔한'
    if (m, q) in EXCEPT:
        return m, x, q, '예외'
    return m, x, q, 'ICSD 만' if q in (icsd.get(m) or []) else '표 밖'


def charge(counts, m, q):
    return sum(n * (q if e == m else HOST_Q[e]) for e, n in counts.items())


def cells_for(m, q):
    """M 하나를 넣은 셀 조성들 (Li₂₄P₄S₂₀Cl₄ 기준 · 전하는 Li 수로만). 전하합이 0 이 아니면 멈춘다."""
    if m in HOST:
        stop(f'호스트 원소는 도펀트가 아니다: {m}')
    if not isinstance(q, int) or not 1 <= q <= 8:
        stop(f'산화수가 이상하다: {m} {q}')
    out = []
    if q <= 4:
        out.append(('Li', {'Li': HOST['Li'] - q, m: 1, 'P': 4, 'S': 20, 'Cl': 4}))
    if q >= 3:
        out.append(('P', {'Li': HOST['Li'] + 5 - q, 'P': 3, m: 1, 'S': 20, 'Cl': 4}))
    cells = []
    for site, c in out:
        if charge(c, m, q) != 0:
            stop(f'전하합이 0 이 아니다: {m}{q} {site} {c}')
        cells.append({'site': site, 'counts': c, 'n_atoms': sum(c.values()),
                      'formula': ''.join(f'{e}{n if n > 1 else ""}' for e, n in c.items())})
    return cells


def mix_ts(site, q, n_empty, t=T_SYN):
    """이상 섞임 어림 — M 하나당 T·S (eV). Li 자리: 24 자리에 M 하나 · 빈자리 q − 1. P 자리: 4 자리에 M 하나 + 더한 Li (또는 뺀 Li)."""
    def s(n, *part):
        if sum(part) != n or min(part) < 0:
            stop(f'자리 수가 안 맞는다: {n} {part}')
        return n * log(n) - sum(p * log(p) for p in part if p)
    if site == 'Li':
        k = s(HOST['Li'], 1, q - 1, HOST['Li'] - q)
    elif site == 'P':
        add = 5 - q
        k = s(HOST['P'], 1, HOST['P'] - 1)
        k += s(n_empty, add, n_empty - add) if add >= 0 else s(HOST['Li'], -add, HOST['Li'] + add)
    else:
        stop(f'모르는 자리: {site}')
    return K_B * t * k


def open_d(m, q):
    """d 껍질이 일부만 찬 전이금속인가 (d¹–d⁹) — 전해질에 전자 길 · 산화환원 자리를 만들 수 있어 후보 목록에서 뺀다."""
    return m in D_GROUP and 1 <= D_GROUP[m] - q <= 9


def order_group(m, q, known):
    """3 단 (지도) 에서 도는 차례 (상한에 걸리면 뒤 묶음부터 빠진다)."""
    if m in NOBLE:
        return 4
    if q >= 6:
        return 3
    return 1 if known else 2


def build(s6, oxi):
    lst = s6['primary_lists']['compound']
    common, icsd = oxi['common'], oxi['icsd']
    host_els = set(HOST)
    roster = {}                                                     # (M, q) → 91 명단 화합물
    roster_forms = list(lst['overlap']) + [r['key'] for r in lst['roster_only']]
    for f in roster_forms:
        m, x, q = formal_q(f)
        if m not in host_els and q.denominator == 1:
            roster.setdefault((m, int(q)), []).append(f)
    auto = list(lst['overlap']) + list(lst['auto_only'])
    if len(auto) != len(set(auto)):
        stop('S6 목록에 같은 화합물이 두 번 있다')
    tally, kept, dropped = Counter(), defaultdict(list), defaultdict(list)
    for f in auto:
        m, x, q, st = classify(f, common, icsd)
        tally[st] += 1
        (kept[(m, q)] if st in ('흔한', '예외') else dropped[st]).append(f)
    designs = []
    for (m, q), forms in sorted(kept.items()):
        known = sorted(roster.get((m, q), []))
        flags = [n for n, hit in (('귀금속', m in NOBLE), ('4f', m in F4), ('4f 산화수 여럿', m in F4_VALENCE),
                                  ('+U 원소', m in PLUS_U), ('q ≥ 6', q >= 6),
                                  ('d 껍질 열림', open_d(m, q))) if hit]
        designs.append({'id': f'{m}{q}', 'M': m, 'q': q, 'compounds': sorted(forms), 'in_91': known, 'flags': flags,
                        'order_group': order_group(m, q, bool(known)),
                        'shortlist_ok': m not in NOBLE and not open_d(m, q) and q <= 5, 'cells': cells_for(m, q)})
    n_auto = len(auto)
    counts = {'S6_화합물': n_auto, '상태별': dict(tally), '규칙_통과_화합물': tally['흔한'] + tally['예외'],
              '통과_흔한': tally['흔한'], '통과_예외_Cu1': tally['예외'],
              '원소_산화수': len(designs), '원소': len({d['M'] for d in designs}),
              '91_에_있던_것': sum(bool(d['in_91']) for d in designs),
              '91_에_없던_것': sum(not d['in_91'] for d in designs),
              '셀': sum(len(d['cells']) for d in designs),
              '후보_자격': sum(d['shortlist_ok'] for d in designs),
              '산화수별': {str(k): v for k, v in sorted(Counter(d['q'] for d in designs).items())},
              '차례별': {str(k): v for k, v in sorted(Counter(d['order_group'] for d in designs).items())}}
    return {'designs': designs, 'counts': counts, 'dropped': {k: sorted(v) for k, v in dropped.items()}}


# ───────────────────────── 봉인 자료: 조성 꼴 ─────────────────────────

def frac_formula(f):
    c = Counter()
    for e, n in re.findall(r'([A-Z][a-z]?)([\d.]*)', f):
        c[e] += float(n) if n else 1.0
    return c


def shape_key(formula):
    """원소 이름을 지운 조성 꼴 — Li · P · S · Cl 수 · 도펀트 원자 수 · 다른 음이온 수."""
    c = frac_formula(formula)
    anions = set(FETCH_ANIONS)
    m = sum(v for e, v in c.items() if e not in anions and e not in ('Li', 'P'))
    other = tuple(sorted((e, v) for e, v in c.items() if e in ('O', 'N', 'F', 'Br', 'I')))
    return c.get('Li', 0), c.get('P', 0), c.get('S', 0), c.get('Cl', 0), m, other


def variance_split(values, groups):
    """→ (꼴 사이 몫, 꼴 안 SD, 자유도, 전체 SD). groups: 이름 → 꼴."""
    names = list(values)
    n = len(names)
    mean = sum(values.values()) / n
    tot = sum((values[s] - mean) ** 2 for s in names)
    by = defaultdict(list)
    for s in names:
        by[groups[s]].append(values[s])
    within = sum(sum((v - sum(vs) / len(vs)) ** 2 for v in vs) for vs in by.values())
    dof = n - len(by)
    if tot <= 0 or dof <= 0:
        stop('분산을 가를 수 없다 (값이 다 같거나 모든 꼴이 하나씩이다)')
    return {'n': n, '꼴_수': len(by), '꼴_사이_몫_pct': 100 * (1 - within / tot), '꼴_안_SD': sqrt(within / dof),
            '자유도': dof, '전체_SD': sqrt(tot / (n - 1))}


def load_axis(src, root=ROOT):
    def rows(p):
        out = {}
        for line in open(Path(root) / p, encoding='utf-8'):
            d = json.loads(line)
            if d.get('cathode') == src['cathode'] and 'dE_eV_per_atom' in d:
                out[d['species']] = d
        return out
    host, des = rows(src['host']), rows(src['designs'])
    if len(host) != 1 or not des:
        stop(f'봉인 자료를 못 읽었다: {src}')
    h = next(iter(host.values()))['dE_eV_per_atom']
    return {s: (d['dE_eV_per_atom'] - h) * 1000 for s, d in des.items()}, {s: d['formula'] for s, d in des.items()}


def spectator_spread(values, formulas):
    """할로겐을 한 종류로 읽으면 같은 셀이 되는 설계끼리 δ 가 얼마나 벌어지나 (할로겐이 구경꾼이면 0)."""
    g = defaultdict(list)
    for s in values:
        c = frac_formula(formulas[s])
        if any(c.get(e) for e in ('O', 'N')):
            continue
        hal = sum(c.pop(e, 0) for e in ('F', 'Cl', 'Br', 'I'))
        g[tuple(sorted(c.items())) + (('할로겐', hal),)].append(s)
    return [(sorted(v), max(values[s] for s in v) - min(values[s] for s in v)) for v in g.values() if len(v) > 1]


def sealed_same_cells(formulas):
    """봉인된 황화물 · 할로겐화물 설계 (M 하나) 가운데 우리 셀 규칙과 조성이 같은 것 (할로겐은 한 종류로 읽는다)."""
    same, total = [], 0
    for s, f in formulas.items():
        try:
            m, x, q = formal_q(s)
        except Stop:
            continue
        c = frac_formula(f)
        if x in ('O', 'N') or m in HOST or q.denominator != 1:
            continue
        total += 1
        hal = sum(c.pop(e, 0) for e in ('F', 'Cl', 'Br', 'I'))
        c['Cl'] = hal
        if any(dict(c) == {e: float(n) for e, n in k['counts'].items()} for k in cells_for(m, int(q))):
            same.append(s)
    return sorted(same), total


def sealed_exact_cells(formulas):
    """봉인된 설계 (M 하나 · S 와 Cl 만) 가운데 우리 셀과 조성이 똑같은 것 — 1 단 도구를 되짚어 볼 때 쓴다 (G7)."""
    out = []
    for s, f in formulas.items():
        try:
            m, x, q = formal_q(s)
        except Stop:
            continue
        if m not in HOST and q.denominator == 1 and any(
                dict(frac_formula(f)) == {e: float(n) for e, n in k['counts'].items()} for k in cells_for(m, int(q))):
            out.append(s)
    return sorted(out)


def shape(root=ROOT):
    res = {}
    for ax, src in SHAPE_SRC.items():
        v, f = load_axis(src, root)
        r = variance_split(v, {s: shape_key(f[s]) for s in v})
        r['구경꾼_폭'] = spectator_spread(v, f)
        r['같은_셀'] = sealed_same_cells(f)
        r['똑같은_셀'] = sealed_exact_cells(f)
        res[ax] = r
    return res


# ───────────────────────── 호스트 기하 ─────────────────────────

def host_geometry(atoms=None, root=ROOT):
    """빈 Li 자리 · 대칭 연산 · 서로 다른 (대칭으로 같은 것은 하나로) 시작 배치 수. 정육면체 셀만 다룬다."""
    import itertools
    import numpy as np
    from ase.io import read
    from scipy.spatial import Delaunay
    a = atoms if atoms is not None else read(str(Path(root) / HOST_CIF))
    par = a.cell.cellpar()
    if max(abs(par[:3] - par[0])) > 1e-3 or max(abs(par[3:] - 90)) > 1e-3:
        stop('정육면체 셀이 아니다 — 대칭 세기가 맞지 않는다')
    cell, sy, fr = a.cell.array, np.array(a.get_chemical_symbols()), a.get_scaled_positions() % 1

    def dist(f, others):
        d = others - f
        return np.linalg.norm((d - np.round(d)) @ cell, axis=1)
    by = {e: fr[sy == e] for e in ('Li', 'P', 'S', 'Cl')}
    shifts = np.array(list(itertools.product((-1, 0, 1), repeat=3)))
    pts = (np.vstack([by['S'], by['Cl']])[:, None, :] + shifts[None]).reshape(-1, 3) @ cell
    inv, holes = np.linalg.inv(cell), []
    for tet in Delaunay(pts).simplices:                             # 음이온 넷의 외접구 중심 = 구멍 중심
        v = pts[tet]
        m = 2 * (v[1:] - v[0])
        if abs(np.linalg.det(m)) < 1e-6:
            continue
        f = np.linalg.solve(m, (v[1:] ** 2).sum(1) - (v[0] ** 2).sum()) @ inv
        if np.all(f >= -1e-6) and np.all(f < 1 - 1e-6):
            holes.append(f)
    empty = np.array([f for f in holes if dist(f, by['Li']).min() >= VOID_LI and dist(f, by['P']).min() >= VOID_P])
    li, n_li = by['Li'], len(by['Li'])
    lattice = np.vstack([li, empty])                                # 0 … 23 = Li · 그 뒤 = 빈 자리

    def image(rot, t, x, tol):
        out = [int(d.argmin()) if (d := dist(y, x)).min() <= tol else -1 for y in (x @ rot.T + t) % 1]
        return out if -1 not in out and len(set(out)) == len(x) else None
    ops = []
    for perm in itertools.permutations(range(3)):
        for sg in itertools.product((1, -1), repeat=3):
            rot = np.zeros((3, 3))
            for i, j in enumerate(perm):
                rot[i, j] = sg[i]
            for c in by['Cl']:
                t = c - rot @ by['Cl'][0]
                if all(image(rot, t, by[e], 0.2) for e in ('Cl', 'P', 'S', 'Li')):
                    g = image(rot, t, lattice, 0.4), image(rot, t, by['P'], 0.2)
                    if g[0] is None:
                        stop('대칭 연산이 빈 자리를 제자리로 못 보낸다 — 문턱을 다시 본다')
                    ops.append(g)

    def orbits(confs, which):
        seen, n = set(), 0
        for c in confs:
            if c not in seen:
                n += 1
                seen.update((g[which][c[0]], frozenset(g[0][x] for x in c[1])) for g in ops)
        return n
    e_idx = range(n_li, len(lattice))
    far = {(i, j) for i in e_idx for j in e_idx if i < j and dist(lattice[i], lattice[[j]])[0] >= ADD_GAP}
    combos = itertools.combinations
    n_conf = {f'Li{q}': orbits(((m, frozenset(v)) for m in range(n_li) for v in combos([x for x in range(n_li) if x != m], q - 1)), 0)
              for q in (1, 2, 3, 4)}
    n_conf.update({'P3': orbits(((p, frozenset(c)) for p in range(4) for c in sorted(far)), 1),
                   'P4': orbits(((p, frozenset([c])) for p in range(4) for c in e_idx), 1),
                   'P5': orbits(((p, frozenset()) for p in range(4)), 1),
                   'P6': orbits(((p, frozenset([c])) for p in range(4) for c in range(n_li)), 1),
                   'P7': orbits(((p, frozenset(c)) for p in range(4) for c in combos(range(n_li), 2)), 1),
                   '호스트_Li_하나_옮김': orbits(((v, frozenset([c])) for v in range(n_li) for c in e_idx), 0)})
    return {'구멍': len(holes), '빈_자리': len(empty), '대칭_연산': len(ops), '서로_다른_배치': n_conf}


# ───────────────────────── 카드 대조 ─────────────────────────

def exact_p(n1, n2, u):
    """두 무리가 섞여 있을 때 (차이 없음) 뒤집힌 짝이 u 이하일 정확 확률 (한쪽)."""
    hit = sum(1 for idx in combinations(range(n1 + n2), n1) if sum(idx) - n1 * (n1 - 1) // 2 <= u)
    return hit, comb(n1 + n2, n1)


def gate_chance(good, poor, pairs, u_max):
    """차이가 없을 때 (순서가 무작위) 두 조건을 다 넘을 정확 확률 — 뒤집힌 짝 ≤ u_max 그리고 pairs (앞이 더 낮다) 가 전부 제 순서."""
    names = sorted(set(good) | set(poor) | {x for p in pairs for x in p})
    at = {n: i for i, n in enumerate(names)}
    need = defaultdict(int)
    for g, b in pairs:
        need[at[b]] |= 1 << at[g]
    goods, poors = sum(1 << at[g] for g in set(good)), {at[p] for p in poor}
    state = {0: {0: 1}}
    for _ in names:                                                 # 낮은 값부터 하나씩 놓는다
        nxt = defaultdict(lambda: defaultdict(int))
        for mask, by_u in state.items():
            for i in range(len(names)):
                if mask >> i & 1 or need[i] & ~mask:
                    continue
                add = bin(goods & ~mask).count('1') if i in poors else 0
                for u, k in by_u.items():
                    if u + add <= u_max:
                        nxt[mask | 1 << i][u + add] += k
        state = nxt
    return Fraction(sum(sum(v.values()) for v in state.values()), factorial(len(names)))


def inverted_pairs(good, bad):
    """good 이 더 낮아야 옳다. 뒤집힌 짝 수 (같으면 0.5)."""
    return sum(1.0 if b < g else 0.5 if b == g else 0.0 for g in good for b in bad)


def charge_gap(q):
    """전하 차이만 보는 단순 규칙 — 들어갈 수 있는 자리 가운데 |q − 자리 전하| 의 최소."""
    return min(abs(q - 1) if s == 'Li' else abs(q - 5) for s in [c['site'] for c in cells_for('Mg', q)])


def best_charge_only(good, poor):
    """산화수만 읽는 자 (같은 산화수는 동점) 가운데 가장 유리한 것의 뒤집힌 짝 수 — 이게 문턱 아래면 그 시험만으로는 원소를 읽는지 모른다."""
    qs = sorted(set(good) | set(poor))
    return min(inverted_pairs([o.index(q) for q in good], [o.index(q) for q in poor]) for o in permutations(qs))


def atomic_number(el):
    from ase.data import atomic_numbers
    return atomic_numbers[el]


def must_pairs(cls, m, q):
    """꼭 제 순서여야 하는 짝 전부 (골라 담지 않는다) → (산화수가 같은 짝, 원자번호 순서가 라벨과 반대인 짝).

    앞 = 산화수만 읽는 자를 떨어뜨리는 짝 · 뒤 = '가벼울수록 녹는다' 만 읽는 자를 떨어뜨리는 짝."""
    good, poor = ([k for k in cls if cls[k] == v] for v in ('녹음', '거의 안 녹음'))
    same = [(g, b) for g in good + [k for k in cls if cls[k] == '짝 시험만'] for b in poor if q[g] == q[b]]
    return same, [(g, b) for g in good for b in poor if atomic_number(m[g]) > atomic_number(m[b])]


def check(card, designs, root=ROOT, digests=DIGESTS):
    """→ 어긋난 것 목록 (빈 목록이면 통과)."""
    bad = []
    mc = card.get(MACHINE)
    if not isinstance(mc, dict):
        return ['카드에 machine 칸이 없다']
    for k, v in mc.get('counts', {}).items():
        if designs['counts'].get(k) != v:
            bad.append(f'셈이 다르다: {k} 카드 {v} · 목록 {designs["counts"].get(k)}')
    if not mc.get('counts'):
        bad.append('카드에 counts 가 없다')
    ids = {d['id']: d for d in designs['designs']}
    ctr = mc.get('controls', [])
    if not ctr:
        bad.append('대조 원소가 없다')
    seen = Counter(c['id'] for c in ctr)
    bad += [f'대조 원소가 두 번: {k}' for k, n in seen.items() if n > 1]
    for c in ctr:
        if c['id'] not in ids:
            bad.append(f'대조 원소가 목록에 없다: {c["id"]}')
        p = Path(root) / digests / c['digest']
        if not p.is_file():
            bad.append(f'digest 가 없다: {c["digest"]}')
        elif not c.get('quote') or c['quote'] not in p.read_text(encoding='utf-8'):
            bad.append(f'인용문이 digest 에 없다: {c["id"]} «{c.get("quote")}»')
        if c['class'] not in CLASSES:
            bad.append(f'모르는 라벨: {c["id"]} {c["class"]}')
    good = [ids[c['id']]['q'] for c in ctr if c['class'] == '녹음' and c['id'] in ids]
    poor = [ids[c['id']]['q'] for c in ctr if c['class'] == '거의 안 녹음' and c['id'] in ids]
    g4 = mc.get('G4', {})
    if (len(good), len(poor)) != (g4.get('n_good'), g4.get('n_poor')):
        bad.append(f'G4 표본 수가 다르다: 라벨 {len(good)} 대 {len(poor)} · 카드 {g4.get("n_good")} 대 {g4.get("n_poor")}')
    else:
        hit, tot = exact_p(len(good), len(poor), g4.get('u_max', -1))
        if [hit, tot] != g4.get('p_exact'):
            bad.append(f'정확 p 가 다르다: 계산 {hit}/{tot} · 카드 {g4.get("p_exact")}')
        base = inverted_pairs([charge_gap(q) for q in good], [charge_gap(q) for q in poor])
        if base != g4.get('baseline_u_charge_only'):
            bad.append(f'단순 규칙 U 가 다르다: 계산 {base} · 카드 {g4.get("baseline_u_charge_only")}')
        if 'best_u_charge_only' in g4 and best_charge_only(good, poor) != g4['best_u_charge_only']:
            bad.append(f'산화수만 읽는 자의 U 가 다르다: 계산 {best_charge_only(good, poor)} · 카드 {g4["best_u_charge_only"]}')
    pairs = [tuple(p) for p in g4.get('same_q_pairs', [])]
    cls = {c['id']: c['class'] for c in ctr}
    for g, b in pairs:
        if g not in ids or b not in ids or ids[g]['q'] != ids[b]['q']:
            bad.append(f'산화수가 같은 짝이 아니다: {g} · {b}')
        elif cls.get(g) not in ('녹음', '짝 시험만') or cls.get(b) != '거의 안 녹음':
            bad.append(f'짝의 라벨이 맞지 않는다: {g} ({cls.get(g)}) · {b} ({cls.get(b)})')
    if set(k for k, v in cls.items() if v == '짝 시험만') - {g for g, _ in pairs}:
        bad.append('짝 시험만 하는 대조가 짝에 없다')
    heavy = [tuple(p) for p in g4.get('heavy_pairs', [])]
    in_list = {k: v for k, v in cls.items() if k in ids}
    must = must_pairs(in_list, {k: ids[k]['M'] for k in in_list}, {k: ids[k]['q'] for k in in_list})
    for name, got, want in zip(('산화수가 같은 짝', '원자번호가 라벨과 반대인 짝'), (pairs, heavy), must):
        if sorted(got) != sorted(want):
            bad.append(f'{name}을 그대로 다 싣지 않았다: 빠짐 {sorted(set(want) - set(got))} · 남음 {sorted(set(got) - set(want))}')
    uz = inverted_pairs(*([atomic_number(ids[k]['M']) for k in in_list if cls[k] == v] for v in ('녹음', '거의 안 녹음')))
    if uz != g4.get('baseline_u_Z'):
        bad.append(f'원자번호만 읽는 자의 U 가 다르다: 계산 {uz} · 카드 {g4.get("baseline_u_Z")}')
    p = gate_chance([k for k, v in cls.items() if v == '녹음'], [k for k, v in cls.items() if v == '거의 안 녹음'],
                    pairs + heavy, g4.get('u_max', -1))
    if [p.numerator, p.denominator] != g4.get('p_joint'):
        bad.append(f'다 넘을 확률이 다르다: 계산 {p} · 카드 {g4.get("p_joint")}')
    n_cells = {'gate': 0, 'record': 0}
    for c in ctr:
        if c['id'] in ids:
            n_cells['record' if c['class'] == '기록만' else 'gate'] += len(ids[c['id']]['cells'])
    want = mc.get('cells', {})
    rest = designs['counts']['셀'] - n_cells['gate'] - n_cells['record']
    for k, v in (('대조_판정', n_cells['gate']), ('대조_기록', n_cells['record']), ('지도_나머지', rest)):
        if want.get(k) != v:
            bad.append(f'셀 수가 다르다: {k} 계산 {v} · 카드 {want.get(k)}')
    geo = mc.get('geometry')
    if geo:
        got = host_geometry(root=root)
        bad += [f'기하가 다르다: {k} 계산 {got.get(k)} · 카드 {v}' for k, v in geo.items() if got.get(k) != v]
    for key, v in (mc.get('TS_eV_per_M') or {}).items():
        got = round(mix_ts(key[:-1], int(key[-1]), (geo or {}).get('빈_자리', 0)), 2)
        if got != v:
            bad.append(f'섞임 엔트로피가 다르다: {key} 계산 {got} · 카드 {v}')
    axes = shape(root) if mc.get('shape') or mc.get('sealed_exact') else {}
    for ax, r in axes.items():
        if mc.get('sealed_exact') != r['똑같은_셀']:
            bad.append(f'봉인된 같은 셀 목록이 다르다: {ax} 계산 {r["똑같은_셀"]}')
    for ax, w in (mc.get('shape') or {}).items():
        got = axes[ax]
        for k, v in w.items():
            if abs(round(got[k], 1) - v) > 1e-9:
                bad.append(f'꼴 분석이 다르다: {ax} {k} 계산 {got[k]:.2f} · 카드 {v}')
    return bad


# ───────────────────────── 시험 ─────────────────────────

def selftest():
    n = 0

    def ok(cond, what):
        nonlocal n
        n += 1
        if not cond:
            raise SystemExit(f'✗ selftest {n}: {what}')

    def raises(fn, what, msg):
        """멈추는지 + **그 이유로** 멈추는지 (다른 문턱이 대신 막은 것을 통과로 세지 않는다)."""
        try:
            fn()
        except Stop as e:
            return ok(msg in str(e), f'{what} — 다른 이유로 멈췄다: {e}')
        ok(False, f'멈춰야 하는데 안 멈췄다 — {what}')

    # 형식전하
    ok(formal_q('Al2O3') == ('Al', 'O', 3), 'Al₂O₃ → 3')
    ok(formal_q('Ca3N2')[2] == 2, 'Ca₃N₂ → 2')
    ok(formal_q('Fe3O4')[2] == Fraction(8, 3), 'Fe₃O₄ 는 정수가 아니다')
    raises(lambda: formal_q('LiAlO2'), '삼원', '이원')
    raises(lambda: formal_q('SO2'), '음이온 둘', '이원')
    # 셀 조성 · 전하
    ok([c['formula'] for c in cells_for('Fe', 3)] == ['Li21FeP4S20Cl4', 'Li26P3FeS20Cl4'], 'q=3 은 두 자리')
    ok([c['site'] for c in cells_for('Mg', 2)] == ['Li'], 'q=2 는 Li 자리')
    ok([c['site'] for c in cells_for('Ta', 5)] == ['P'], 'q=5 는 P 자리')
    ok(cells_for('Ti', 4)[1]['counts'] == {'Li': 25, 'P': 3, 'Ti': 1, 'S': 20, 'Cl': 4}, 'Ti⁴⁺ P 자리')
    ok(all(charge(c['counts'], 'Hf', 4) == 0 for c in cells_for('Hf', 4)), '전하합 0')
    ok(charge({'Li': 24, 'Fe': 1, 'P': 4, 'S': 20, 'Cl': 4}, 'Fe', 3) == 3, '빈자리를 안 빼면 전하가 남는다')
    raises(lambda: cells_for('Li', 1), '호스트 원소', '호스트 원소')
    raises(lambda: cells_for('Mg', 0), '산화수 0', '산화수가 이상')
    raises(lambda: cells_for('Mg', 2.0), '정수가 아닌 산화수', '산화수가 이상')
    HOST['Li'] += 1                                                 # 호스트 셀이 중성이 아니면 전하 문턱이 막아야 한다
    try:
        raises(lambda: cells_for('Mg', 2), '중성이 아닌 셀', '전하합이 0')
    finally:
        HOST['Li'] -= 1
    # 목록 만들기 (합성)
    oxi = {'common': {'Al': [3], 'Fe': [2, 3], 'Cu': [2], 'Ta': [5], 'Au': [3], 'W': [4, 6], 'Mg': [2]},
           'icsd': {'Al': [3], 'Fe': [2, 3], 'Cu': [1, 2], 'Ta': [3, 5], 'Au': [], 'W': [6], 'Mg': [2]}}
    s6 = {'primary_lists': {'compound': {
        'overlap': ['Al2O3', 'Cu2O'],
        'auto_only': ['AlN', 'Fe3O4', 'FeCl2', 'TaF5', 'TaS2', 'AuCl', 'AuCl3', 'WO3', 'TaCl3', 'CuCl'],
        'roster_only': [{'key': 'LiF'}, {'key': 'WO3x'}][:1] + [{'key': 'MgO'}]}}}
    b = build(s6, oxi)
    by = {d['id']: d for d in b['designs']}
    ok(set(by) == {'Al3', 'Cu1', 'Fe2', 'Ta5', 'Au3', 'W6'}, f'남는 것 {sorted(by)}')
    ok(b['counts']['상태별'] == {'흔한': 6, '예외': 2, '비정수': 1, '표 밖': 2, 'ICSD 만': 1}, b['counts']['상태별'])
    ok(by['Al3']['compounds'] == ['Al2O3', 'AlN'], '산화물 · 질화물이 한 (원소, 산화수) 로 모인다')
    ok(by['Cu1']['in_91'] == ['Cu2O'] and not by['Fe2']['in_91'], '91 표지')
    ok([by[k]['order_group'] for k in ('Al3', 'Fe2', 'W6', 'Au3')] == [1, 2, 3, 4], '차례 묶음')
    ok(b['counts']['셀'] == 2 + 1 + 1 + 1 + 2 + 1, '셀 수')
    ok([open_d(*x) for x in (('Fe', 2), ('Cu', 2), ('Mn', 4), ('W', 4), ('Au', 3))] == [True] * 5, 'd¹–d⁹ 는 열림')
    ok([open_d(*x) for x in (('Zn', 2), ('Cu', 1), ('Ti', 4), ('W', 6), ('Al', 3), ('Nd', 3))] == [False] * 6, 'd⁰ · d¹⁰ · d 구역 밖')
    ok({k for k, d in by.items() if d['shortlist_ok']} == {'Al3', 'Cu1', 'Ta5'} and b['counts']['후보_자격'] == 3, '후보 자격 (귀금속 · 열린 d · q ≥ 6 은 빠진다)')
    ok('d 껍질 열림' in by['Fe2']['flags'] and 'd 껍질 열림' not in by['Ta5']['flags'], 'd 껍질 표지')
    ok('Mg2' not in by, '명단에만 있는 화합물은 새 후보를 만들지 않는다')
    dup = json.loads(json.dumps(s6))
    dup['primary_lists']['compound']['auto_only'].append('Al2O3')
    raises(lambda: build(dup, oxi), '같은 화합물 두 번', '두 번 있다')
    miss = json.loads(json.dumps(oxi))
    del miss['common']['Ta']
    raises(lambda: build(s6, miss), '산화수 표에 없는 원소', '산화수 표에 없는')
    # 분산 가르기
    vals = {'a': 0.0, 'b': 2.0, 'c': 10.0, 'd': 12.0}
    r = variance_split(vals, {'a': 1, 'b': 1, 'c': 2, 'd': 2})
    ok(abs(r['꼴_사이_몫_pct'] - 100 * 100 / 104) < 1e-9 and abs(r['꼴_안_SD'] - sqrt(2)) < 1e-9, '손으로 푼 답')
    r2 = variance_split(vals, {'a': 1, 'b': 2, 'c': 1, 'd': 2})
    ok(r2['꼴_사이_몫_pct'] < 5, '꼴과 상관없는 값이면 몫이 작다')
    raises(lambda: variance_split(vals, {k: k for k in vals}), '모든 꼴이 하나씩', '분산을 가를 수 없다')
    ok(shape_key('Li21P4S20FeCl4') == shape_key('Li21P4S20AlCl4'), '원소 이름만 다르면 같은 꼴')
    ok(shape_key('Li21P4S20FeCl4') != shape_key('Li26P3S20FeCl4'), '자리가 다르면 다른 꼴')
    sf = {'AlF3': 'Cl1Li21P4S20Al1F3', 'AlCl3': 'Cl4Li21P4S20Al1', 'AlBr3': 'Cl4Li21P4S17Al1Br3', 'MgO': 'Cl4Li22P4S19O1Mg1',
          'MgS': 'Cl4Li22P4S20Mg1', 'Mg3N2': 'Cl4Li18P4S17N2Mg3', 'MgO+Br': 'Cl3Br1Li22P4S19O1Mg1'}
    sv = {'AlF3': -24.5, 'AlCl3': -24.5, 'AlBr3': -14.9, 'MgO': 1.0, 'MgS': 0.0, 'Mg3N2': 2.0, 'MgO+Br': 1.0}
    ok(spectator_spread(sv, sf) == [(['AlCl3', 'AlF3'], 0.0)], '같은 셀끼리만 견준다 (S 자리에 간 Br 는 다른 셀)')
    ok(spectator_spread(dict(sv, AlF3=-20.0), sf)[0][1] == 4.5, '폭이 있으면 그대로 나온다')
    sf.pop('MgO+Br')
    ok(sealed_same_cells(sf) == (['AlCl3', 'AlF3', 'MgS'], 4), f'봉인 셀 대조 {sealed_same_cells(sf)}')
    ok(sealed_same_cells({'AlCl3': 'Cl5Li21P4S20Al1'}) == ([], 1), '할로겐 수가 다르면 같은 셀이 아니다')
    ok(sealed_same_cells({'AlCl3': 'Cl4Li22P4S20Al1'}) == ([], 1), 'Li 수가 다르면 같은 셀이 아니다')
    # 정확 p · 뒤집힌 짝
    ok(exact_p(3, 8, 3) == (7, 165), '3 대 8 · U ≤ 3 → 7/165')
    ok(exact_p(3, 8, 0) == (1, 165) and exact_p(3, 8, 24) == (165, 165), '양 끝')
    ok(inverted_pairs([0, 1], [2, 3]) == 0 and inverted_pairs([5], [1, 5]) == 1.5, '뒤집힌 짝 (동점 0.5)')
    ok([charge_gap(q) for q in (1, 2, 3, 4, 5)] == [0, 1, 2, 1, 0], '전하 차이')
    ok(best_charge_only([1, 2, 4], [2, 3, 3, 5]) == 0.5, '산화수만 읽어도 0.5 까지 간다 (같은 산화수 짝만 동점)')
    ok(best_charge_only([3], [3, 3]) == 1.0 and best_charge_only([1], [2]) == 0.0, '산화수가 같으면 동점 · 다르면 0')
    # 두 조건을 다 넘을 확률
    g3, b8 = ['a', 'b', 'c'], [f'x{i}' for i in range(8)]
    ok(gate_chance(g3, b8, [], 3) == Fraction(7, 165), '짝 조건이 없으면 U 조건만 (7/165)')
    ok(gate_chance([], [], [('g', 'b')], 0) == Fraction(1, 2), '짝 하나 → 1/2')
    ok(gate_chance([], [], [('g', b) for b in 'vwxyz'], 0) == Fraction(1, 6), '한 원소가 다섯보다 다 낮다 → 1/6')
    ok(gate_chance([], [], [('m', 'n')] + [('g', b) for b in 'vwxyz'], 0) == Fraction(1, 12), '두 짝 무리는 따로 → 1/12')
    ok(gate_chance(['a'], ['x'], [('a', 'x')], 1) == Fraction(1, 2), 'U 를 넉넉히 줘도 짝 조건이 남는다')
    ok(gate_chance([], [], [('g', 'b'), ('h', 'b')], 0) == Fraction(1, 3), '한 원소 위에 둘 → 셋 가운데 가장 높을 확률')
    # 섞임 엔트로피
    ok(abs(mix_ts('Li', 1, 0, 1 / K_B) - (24 * log(24) - 23 * log(23))) < 1e-12, 'Li 자리 q = 1 은 24 자리에 하나')
    ok(abs(mix_ts('P', 5, 28, 1 / K_B) - (4 * log(4) - 3 * log(3))) < 1e-12, 'P 자리 q = 5 는 4 자리에 하나')
    ok(abs(mix_ts('P', 4, 28, 1 / K_B) - mix_ts('P', 5, 28, 1 / K_B) - (28 * log(28) - 27 * log(27))) < 1e-12, '더한 Li 는 빈 자리에')
    ok(abs(mix_ts('P', 6, 28, 1 / K_B) - mix_ts('P', 5, 28, 1 / K_B) - (24 * log(24) - 23 * log(23))) < 1e-12, 'q = 6 은 Li 를 뺀다')
    ok(abs(mix_ts('Li', 3, 0, 1 / K_B) - (24 * log(24) - 21 * log(21) - 2 * log(2))) < 1e-12, 'M 과 빈자리는 다른 것으로 센다')
    raises(lambda: mix_ts('S', 2, 28), '없는 자리', '모르는 자리')
    raises(lambda: mix_ts('P', 3, 1), '빈 자리보다 많은 Li', '자리 수가 안 맞는다')
    # 봉인 설계 가운데 똑같은 셀
    se = {'AlCl3': 'Cl4Li21P4S20Al1', 'AlF3': 'Cl1Li21P4S20Al1F3', 'MgS': 'Cl4Li22P4S20Mg1', 'MgO': 'Cl4Li22P4S19O1Mg1', 'CaS': 'Cl4Li21P4S20Ca1'}
    ok(sealed_exact_cells(se) == ['AlCl3', 'MgS'], f'S · Cl 만 · Li 수까지 같은 것 {sealed_exact_cells(se)}')
    # 호스트 기하 (ase · scipy 가 있을 때)
    try:
        import ase  # noqa: F401
        import scipy  # noqa: F401
        have_geo = True
    except ImportError:
        have_geo = False
    if have_geo:
        from ase.io import read
        h2 = read(str(ROOT / HOST_CIF))
        g = host_geometry(h2)
        ok((g['구멍'], g['빈_자리'], g['대칭_연산']) == (136, 28, 16), f'H2 기하 {g}')
        ok(g['서로_다른_배치']['Li1'] == 2 and g['서로_다른_배치']['P5'] == 1 and g['서로_다른_배치']['Li2'] == 36, 'H2 배치 수')
        moved = h2.copy()
        li0 = [i for i, a in enumerate(moved) if a.symbol == 'Li'][0]
        moved.positions[li0] += (0.6, 0.0, 0.0)
        ok(host_geometry(moved)['대칭_연산'] < 16, 'Li 하나를 밀면 대칭이 줄어든다')
        slab = h2.copy()
        slab.set_cell([10.0, 10.0, 12.0, 90, 90, 90], scale_atoms=True)
        raises(lambda: host_geometry(slab), '정육면체가 아닌 셀', '정육면체 셀이 아니다')
    # 카드 대조 (합성 카드 · digest)
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / 'dg').mkdir()
        (Path(td) / 'dg' / 'x.md').write_text('본문: 고용한계 x = 0.05 이다\n', encoding='utf-8')

        def card(**kw):
            mc = {'counts': {'원소_산화수': 6, '셀': 8},
                  'controls': [{'id': 'Cu1', 'class': '녹음', 'digest': 'x.md', 'quote': '고용한계 x = 0.05'},
                               {'id': 'Al3', 'class': '거의 안 녹음', 'digest': 'x.md', 'quote': '고용한계'}],
                  'G4': {'n_good': 1, 'n_poor': 1, 'u_max': 0, 'p_exact': [1, 2], 'baseline_u_charge_only': 0.0,
                         'same_q_pairs': [], 'heavy_pairs': [['Cu1', 'Al3']], 'baseline_u_Z': 1.0, 'p_joint': [1, 2]},
                  'cells': {'대조_판정': 3, '대조_기록': 0, '지도_나머지': 5}}
            mc.update(kw)
            return {MACHINE: mc}

        def run(c):
            return check(c, b, root=td, digests='dg')
        ok(run(card()) == [], f'맞는 카드 {run(card())}')
        ok(any('셈이 다르다' in x for x in run(card(counts={'셀': 9}))), '셈이 틀린 카드')
        ok(any('counts 가 없다' in x for x in run(card(counts={}))), 'counts 가 빈 카드')
        ctr = card()[MACHINE]['controls']
        ok(any('인용문이' in x for x in run(card(controls=[dict(ctr[0], quote='없는 문장'), ctr[1]]))), '없는 인용')
        ok(any('인용문이' in x for x in run(card(controls=[dict(ctr[0], quote=''), ctr[1]]))), '빈 인용')
        ok(any('digest 가 없다' in x for x in run(card(controls=[dict(ctr[0], digest='y.md'), ctr[1]]))), '없는 digest')
        ok(any('목록에 없다' in x for x in run(card(controls=[dict(ctr[0], id='Zz1'), ctr[1]]))), '목록 밖 대조')
        ok(any('두 번' in x for x in run(card(controls=[ctr[0], ctr[0], ctr[1]]))), '대조 중복')
        ok(any('모르는 라벨' in x for x in run(card(controls=[ctr[0], dict(ctr[1], **{'class': '잘 녹음'})]))), '모르는 라벨')
        ok(any('p 가 다르다' in x for x in run(card(G4=dict(card()[MACHINE]['G4'], p_exact=[1, 3])))), '틀린 p')
        ok(any('단순 규칙' in x for x in run(card(G4=dict(card()[MACHINE]['G4'], baseline_u_charge_only=1.0)))), '틀린 단순 규칙')
        ok(any('셀 수가' in x for x in run(card(cells={'대조_판정': 3, '대조_기록': 0, '지도_나머지': 6}))), '틀린 셀 수')
        ok(any('산화수만 읽는 자' in x for x in run(card(G4=dict(card()[MACHINE]['G4'], best_u_charge_only=9)))), '틀린 산화수 규칙 U')
        ok(run(card(G4=dict(card()[MACHINE]['G4'], best_u_charge_only=0.0))) == [], '맞는 산화수 규칙 U')
        ok(run({}) == ['카드에 machine 칸이 없다'], 'machine 칸 없음')
        # 같은 산화수 짝 (Al3 대 Fe3 은 목록에 없어 Au3 을 빌린다 — 산화수만 본다)
        g4 = dict(card()[MACHINE]['G4'], same_q_pairs=[['Al3', 'Au3']], heavy_pairs=[], baseline_u_Z=0.0)
        pc = [ctr[0], dict(ctr[1], **{'class': '짝 시험만'}), dict(ctr[1], id='Au3')]
        good = dict(controls=pc, G4=dict(g4, p_joint=[1, 4]), cells={'대조_판정': 5, '대조_기록': 0, '지도_나머지': 3})
        ok(run(card(**dict(good, G4=dict(good['G4'], p_joint=[1, 9])))) == ['다 넘을 확률이 다르다: 계산 1/3 · 카드 [1, 9]'], run(card(**good)))
        good['G4']['p_joint'] = [1, 3]
        ok(run(card(**good)) == [], f'맞는 짝 {run(card(**good))}')
        ok(any('산화수가 같은 짝이' in x for x in run(card(**dict(good, G4=dict(good['G4'], same_q_pairs=[['Cu1', 'Au3']]))))), '산화수가 다른 짝')
        ok(any('짝의 라벨' in x for x in run(card(**dict(good, G4=dict(good['G4'], same_q_pairs=[['Au3', 'Al3']]))))), '짝의 앞뒤가 바뀜')
        ok(any('짝에 없다' in x for x in run(card(**dict(good, G4=dict(good['G4'], same_q_pairs=[]))))), '짝 시험 대조가 짝에 없음')
        ok(run(card(**dict(good, G4=dict(good['G4'], same_q_pairs=[['Al3', 'Au3'], ['Al3', 'Au3']])))) ==
           ['산화수가 같은 짝을 그대로 다 싣지 않았다: 빠짐 [] · 남음 []'], '같은 짝을 두 번')
        # 원자번호가 라벨과 반대인 짝 (Cu 29 는 Al 13 보다 무거운데 녹음)
        ok(run(card(G4=dict(card()[MACHINE]['G4'], heavy_pairs=[]))) ==
           ["원자번호가 라벨과 반대인 짝을 그대로 다 싣지 않았다: 빠짐 [('Cu1', 'Al3')] · 남음 []"], '반대 짝이 빠짐')
        ok(any('남음 [(\'Al3\', \'Cu1\')]' in x for x in run(card(G4=dict(card()[MACHINE]['G4'], heavy_pairs=[['Cu1', 'Al3'], ['Al3', 'Cu1']])))), '반대 짝이 남음')
        ok(run(card(G4=dict(card()[MACHINE]['G4'], baseline_u_Z=0.0))) == ['원자번호만 읽는 자의 U 가 다르다: 계산 1.0 · 카드 0.0'], '틀린 원자번호 U')
        ok(run(card(G4={k: v for k, v in card()[MACHINE]['G4'].items() if k != 'p_joint'})) == ['다 넘을 확률이 다르다: 계산 1/2 · 카드 None'], '확률 칸이 없음')
        lab = {'Mg2': '녹음', 'Ag1': '녹음', 'Zn2': '거의 안 녹음', 'Cu1': '거의 안 녹음', 'Y3': '거의 안 녹음', 'Al3': '짝 시험만', 'W6': '기록만'}
        ok(must_pairs(lab, {k: k[:-1] for k in lab}, {k: int(k[-1]) for k in lab}) ==
           ([('Mg2', 'Zn2'), ('Ag1', 'Cu1'), ('Al3', 'Y3')], [('Ag1', 'Zn2'), ('Ag1', 'Cu1'), ('Ag1', 'Y3')]), '꼭 맞아야 하는 짝 목록')
        two = [ctr[0], ctr[1], dict(ctr[1], id='Au3')]                # 반대 짝이 확률에 실제로 들어가나 (u_max 1 이면 짝 조건이 갈린다)
        g5 = {'n_good': 1, 'n_poor': 2, 'u_max': 1, 'p_exact': [2, 3], 'baseline_u_charge_only': 0.0, 'same_q_pairs': [],
              'heavy_pairs': [['Cu1', 'Al3']], 'baseline_u_Z': 1.0, 'p_joint': [1, 2]}
        ok(run(card(controls=two, G4=g5, cells={'대조_판정': 5, '대조_기록': 0, '지도_나머지': 3})) == [], '반대 짝이 확률에 든다')
        ok(any('엔트로피가' in x for x in run(card(TS_eV_per_M={'Li1': 0.5}))) and run(card(TS_eV_per_M={'Li1': 0.29})) == [], '섞임 엔트로피 대조')
        # 저장소 자료에 대는 칸 (봉인 설계 · 호스트 기하)
        (Path(td) / 'db').symlink_to(ROOT / 'db')
        got = shape()['①']
        ok(run(card(sealed_exact=got['똑같은_셀'], shape={'①': {'꼴_안_SD': round(got['꼴_안_SD'], 1)}})) == [], '봉인 자료 대조')
        ok(any('같은 셀 목록이' in x for x in run(card(sealed_exact=got['똑같은_셀'][1:]))), '봉인 목록이 하나 빠짐')
        ok(any('꼴 분석이' in x for x in run(card(sealed_exact=got['똑같은_셀'], shape={'①': {'꼴_안_SD': 9.9}}))), '꼴 분석 값이 다름')
        if have_geo:
            ok(run(card(geometry={'빈_자리': 28}, TS_eV_per_M={'P4': 0.47})) == [], '기하 대조')
            ok(any('기하가 다르다' in x for x in run(card(geometry={'빈_자리': 27}))), '빈 자리 수가 다름')
    print(f'selftest {n}/{n} 통과' + ('' if have_geo else ' · ⚠ 기하 시험은 건너뜀 (ase · scipy 없음)'))


# ───────────────────────── 명령 ─────────────────────────

def main(argv=None):
    ap = argparse.ArgumentParser(description='우주 HTCS 0 단 목록')
    ap.add_argument('--selftest', action='store_true')
    sub = ap.add_subparsers(dest='cmd')
    p = sub.add_parser('build')
    p.add_argument('--out', default=OUT)
    sub.add_parser('shape')
    sub.add_parser('geometry')
    p = sub.add_parser('check')
    p.add_argument('--card', default=CARD)
    p.add_argument('--designs', default=OUT)
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if a.cmd == 'build':
        s6, oxi = read_json(S6), read_json(OXI)
        b = build(s6, oxi)
        doc = {'schema': 'space_htcs_designs/v1',
               'what': '우주 HTCS 0 단 목록 — S6 이원 화합물에서 규칙으로 뽑은 (원소, 산화수) 와 셀 조성. 에너지 없음 · 좋다/들어간다는 뜻 아님',
               'card': CARD, 'tool': 'tools/space/htcs_designs.py build', 'citable': False,
               'inputs': {S6: sha256_file(ROOT / S6), OXI: sha256_file(ROOT / OXI)},
               'mp_database_version': s6['mp_database_version'], 'host_cell': HOST,
               'exceptions': {f'{m}{q}': why for (m, q), why in EXCEPT.items()},
               '차례_뜻': {'1': '91 명단에 있던 원소 · 산화수', '2': '새것', '3': 'q ≥ 6', '4': '귀금속'}, **b}
        out = Path(a.out) if Path(a.out).is_absolute() else ROOT / a.out
        out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        print(json.dumps(b['counts'], ensure_ascii=False, indent=1))
        print('→', out)
    elif a.cmd == 'shape':
        for ax, r in shape().items():
            sp, (same, tot), exact = r.pop('구경꾼_폭'), r.pop('같은_셀'), r.pop('똑같은_셀')
            print(ax, {k: round(v, 1) if isinstance(v, float) else v for k, v in r.items()})
            print(f'   할로겐만 다른 같은 셀 {len(sp)} 묶음 · 최대 폭 {max(w for _, w in sp):.4f} meV/atom:',
                  ' · '.join('='.join(v) for v, _ in sp))
            print(f'   봉인된 황화물 · 할로겐화물 설계 {tot} 가운데 우리 셀 규칙과 조성이 같은 것 {len(same)}'
                  f' (할로겐은 한 종류로) · S · Cl 만으로 똑같은 것 {len(exact)}: {" ".join(exact)}')
    elif a.cmd == 'geometry':
        g = host_geometry()
        print(json.dumps(g, ensure_ascii=False, indent=1))
        print('T·S (eV / M ·', T_SYN, 'K):', {f'{s}{q}': round(mix_ts(s, q, g['빈_자리']), 2)
                                              for s, qs in (('Li', (1, 2, 3, 4)), ('P', (3, 4, 5, 6, 7))) for q in qs})
    elif a.cmd == 'check':
        bad = check(read_json(a.card), read_json(a.designs))
        print('\n'.join('✗ ' + x for x in bad) if bad else '✅ 카드 = 목록 = digest 인용')
        return 1 if bad else 0
    else:
        ap.print_help()
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Stop as e:
        sys.exit(f'⛔ {e}')
