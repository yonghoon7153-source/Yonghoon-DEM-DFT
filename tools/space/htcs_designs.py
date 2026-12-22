#!/usr/bin/env python3
"""htcs_designs.py — 우주 HTCS 0 단: 규칙으로 뽑은 도펀트 목록 (에너지 계산 0 건) · 봉인 자료 점검 · 판정 규칙 · 카드 대조.

카드  db/properties/space_htcs_estimand_2026_12_22.json   (트랙 우주배터리 · 1저자 = 사용자)
입력  db/properties/dopant_pool_audit.json                 (S6 · MP 규칙 R1–R7 로 센 이원 화합물)
      db/external/pymatgen_oxidation_states/common_2026_12_15.json   (흔한 산화수 표)

  build [--out F]   S6 화합물 → 형식전하 → (원소, 산화수) → Li₂₄P₄S₂₀Cl₄ 에 M 하나를 넣은 셀 조성
  shape             봉인 원자료 (91 종 · 축 ① · ③) 에서 '조성 꼴' 이 값을 얼마나 정하는지 다시 센다
  geometry          호스트 구조에서 빈 Li 자리 · 대칭 · 서로 다른 시작 배치 수 · 두 배 셀을 센다 (기하만 · numpy · scipy · ase)
  check [--card F]  카드의 문턱 · 상한이 아래 봉인 표 (SEALED) 와 같은지 · 목록을 다시 만들어 전부 같은지 ·
                    라벨 (농도 → 등급) · digest 인용 · 정확 확률 · 섞임 두 모형 · 기하 · 결정 원장의 card_sha256 을 본다
  (judge)           2 · 3 단 값 표 → 게이트 · 등급 · 표지 · 후보. 명령이 아니라 함수다 — 값은 아직 없다 (판독 도구가 불러 쓴다)
  --selftest        합성 입력 (양성 + 음성)

규칙 (카드 §2-0 과 같다)
  · 형식전하: O −2 · S −2 · N −3 · F · Cl · Br · I −1 → M 의 q 가 정수이고 '흔한 산화수' 표에 있을 때만 남긴다.
    예외 하나 = Cu¹⁺ (표에는 2 만 있다 · 91 명단에 Cu₂O 가 있다).
  · 음이온은 후보를 늘리지 않는다 — 셀에는 M 만 넣고 음이온은 호스트의 S · Cl 그대로다.
  · 자리: q ≤ 2 → Li 자리 · q = 3, 4 → Li 자리와 P 자리 둘 다 · q ≥ 5 → P 자리. 전하는 Li 수로만 맞춘다.
  · 후보 목록 자격: 귀금속 · d 껍질이 일부만 찬 전이금속 (d¹–d⁹ = 족 번호 − q) · 산화수가 여럿인 란타넘족 · q ≥ 6 은
    지도에는 남기고 후보 목록에서는 뺀다. V⁵⁺ · Te⁴⁺ 는 '환원 쉬움' 표지만 단다.

이 도구가 못 하는 것
  · 도펀트가 들어가는지 · 좋은지 말하지 않는다 — 조성만 만든다 (에너지 없음).
  · 형식전하는 셀의 Li 수를 정할 뿐이다. 황화물 안의 실제 산화수가 아니다 (특히 q ≥ 6 · 전이금속).
  · MP 에 없는 화합물 · 삼원 이상 전구체 · 비화학량은 못 본다 (S6 의 한계를 그대로 물려받는다).
  · '흔한 산화수' 표 밖의 산화수 (예 Ti³⁺ · Mn³⁺ · Mo⁵⁺) 는 버려지고, 버린 목록만 남는다.
  · shape 는 91 종 봉인값의 기술 통계다 — 원인을 증명하지 않는다.
  · geometry 의 '빈 자리' 는 음이온 넷이 만든 구멍의 기하다 — Li 가 거기서 안정하다는 뜻이 아니다.
  · 섞임 엔트로피 (mix_ts) 는 두 모형의 이상 섞임 어림이다 — 진동 · 상호작용은 없고, 어느 모형이 맞는지 모른다 (그래서 등급에 안 쓴다).
  · check 는 인용문이 digest 에 있는지만 본다 — 논문 원문이 맞는지는 digest 를 쓴 사람의 몫이다.
    문턱 표 (SEALED) 와 카드를 같이 고치면 통과한다 — 그건 git 이력과 결정 원장의 card_sha256 이 잡는다.
  · judge 는 받은 값에 규칙만 건다 — 값이 맞는지 · 시험을 넘은 것이 원소를 읽어서인지는 모른다 (단순한 자도 G4 를 넘는다).
"""
import argparse
import json
import re
import sys
import tempfile
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations
from math import comb, factorial, log, sqrt
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'cascade'))
from dopant_pool_audit import FETCH_ANIONS, Stop, parse_formula, sha256_file, split_mx, stop  # noqa: E402

S6 = 'db/properties/dopant_pool_audit.json'
OXI = 'db/external/pymatgen_oxidation_states/common_2026_12_15.json'
OUT = 'db/properties/space_htcs_designs.json'
CARD = 'db/properties/space_htcs_estimand_2026_12_22.json'
DECISIONS = 'db/governance/decisions.json'
DIGESTS = 'litdb/papers'
HOST_CIF = 'db/structures/comp1_V0_k444.cif'
MACHINE = 'machine (도구가 읽는 칸)'

QX = {'O': -2, 'S': -2, 'N': -3, 'F': -1, 'Cl': -1, 'Br': -1, 'I': -1}
HOST = {'Li': 24, 'P': 4, 'S': 20, 'Cl': 4}                      # comp1 k444 셀 · 4 화학식 단위
HOST_Q = {'Li': 1, 'P': 5, 'S': -2, 'Cl': -1}
K_B = 8.617333e-5                                               # eV/K
T_SYN = 823                                                     # K · 550 °C (아지로다이트 소성에 흔한 온도)
VOID_LI, VOID_P, ADD_GAP = 2.0, 2.6, 2.0                        # Å · 빈 자리에서 Li 까지 · P 까지 · 더한 Li 끼리 최소 거리
NEAR_M, STARTS = 4.5, 40                                        # Å · '가까운 배치' = 빈자리 · 더한 Li 가 모두 M 에서 이 안 · 한 묶음의 시작 수
SAMPLED = {('Li', 3), ('Li', 4), ('P', 3), ('P', 7)}            # 서로 다른 배치가 STARTS 보다 많아 뽑아서 쓰는 셀 (geometry 가 확인한다)
BIG = ((1, 1, 0), (0, 1, 1), (1, 0, 1))                         # 두 배 셀 (행렬식 +2 · 면심 꼴)
MIX_MODELS = ('다 퍼짐', '자리 짝마다 하나')
GOOD, POOR, OPEN, NOTE = '녹음', '거의 안 녹음', '미정', '기록만'
CLASSES = (GOOD, POOR, OPEN, NOTE)
EXCEPT = {('Cu', 1): 'Cu¹⁺ — 흔한 산화수 표에는 2 만 있다 (ICSD 표에는 1 이 있다) · 91 명단의 Cu₂O 가 이 산화수다'}
NOBLE = {'Ru', 'Rh', 'Pd', 'Os', 'Ir', 'Pt', 'Au'}
F4 = {'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu'}
F4_VALENCE = {'Ce', 'Pr', 'Sm', 'Eu', 'Tb', 'Tm', 'Yb'}           # 산화수가 둘 이상인 란타넘족
REDUCIBLE = {('V', 5), ('Te', 4)}                                 # 황화물에서 환원되기 쉬운 산화수 — 표지만
PLUS_U = {'Co', 'Cr', 'Fe', 'Mn', 'Mo', 'Ni', 'V', 'W'}           # MP 가 산화물 · 불화물에서만 +U 를 쓰는 원소
D_GROUP = {'Sc': 3, 'Ti': 4, 'V': 5, 'Cr': 6, 'Mn': 7, 'Fe': 8, 'Co': 9, 'Ni': 10, 'Cu': 11, 'Zn': 12,
           'Y': 3, 'Zr': 4, 'Nb': 5, 'Mo': 6, 'Ru': 8, 'Rh': 9, 'Pd': 10, 'Ag': 11,
           'Hf': 4, 'Ta': 5, 'W': 6, 'Re': 7, 'Os': 8, 'Ir': 9, 'Pt': 10, 'Au': 11}   # 족 번호 − q = d 전자 수

# 결과 전에 봉인한 문턱 — 카드 machine 칸과 글자까지 같아야 한다 (한쪽만 고치면 check 가 빨간불)
SEALED = {
    'thresholds': {
        'x_per_fu': 0.25, 'label_cut_M_per_fu': 0.10, 'seeds': [20261222, 20261223],
        'starts_per_batch': STARTS, 'starts_near': 20, 'near_M_A': NEAR_M, 'min_converged': 20, 'min_valid': 20,
        'void_Li_A': VOID_LI, 'void_P_A': VOID_P, 'added_Li_gap_A': ADD_GAP,
        'relax_fmax_eV_A': 0.05, 'relax_max_steps': 1500,
        'anneals': 3, 'anneal_gap_eV': 0.02, 'anneal_K': 600, 'anneal_ps': 10, 'anneal_dt_fs': 2, 'anneal_friction_ase': 0.02,
        'G1_host_eV_per_cell': 0.05, 'G1_doped_median_eV': 0.10,
        'G2_PS_A': 2.5, 'G2_SS_A': 2.4, 'G2_PP_A': 2.6, 'G2_volume_frac': 0.10,
        'G3_host_eV_atom': 0.040, 'G3_tol_eV_atom': 0.005, 'LP_balance_atoms': 1e-8, 'LP_objective_eV': 1e-6,
        'shell_window_eV_atom': 0.10, 'few_phases': 2,
        'G4_pairs_per_inversion': 8, 'G4_p_max': 0.05, 'G4_min_good': 3, 'G4_min_poor': 4, 'G4_min_same_q': 3,
        'w8_floor_eV_per_M': 0.10, 'w8_median_factor': 2, 'G6_iqr_over_w8': 2, 'pick_elements_max': 8, 'T_mix_K': T_SYN},
    'caps_gpu_h': {'stage2': 30, 'stage3': 60, 'total': 90},
    'stop_and_close': ['G1', 'G4', 'G5', 'G6', '상한'],
}
TH = SEALED['thresholds']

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


def mix_ts(site, q, model, n_empty, t=T_SYN):
    """이상 섞임 어림 — M 하나당 T·S (eV) · 도핑 셀의 섞임에서 호스트의 Li 섞임을 뺀 것.

    '다 퍼짐' = Li 가 24 자리와 빈 자리 n_empty 곳에 똑같이 퍼진다 · '자리 짝마다 하나' = 가까운 두 자리 짝에 Li 가 하나씩
    있고 더한 Li 만 빈 자리로 간다. 두 값이 산화수에 따라 0.02–0.55 eV 갈린다 — 그래서 등급에 안 쓰고 표지에만 쓴다."""
    def x(n):
        if n < 0:
            stop(f'자리 수가 안 맞는다: {site}{q} · {n}')
        return n * log(n) if n else 0.0
    if site not in ('Li', 'P'):
        stop(f'모르는 자리: {site}')
    li, p, add = HOST['Li'], HOST['P'], 5 - q
    on_p = x(p) - x(p - 1)                                          # P 네 자리 가운데 하나에 M
    if model == '다 퍼짐':
        left, n = (li - q, li + n_empty - 1) if site == 'Li' else (li + add, li + n_empty)   # 남은 Li · Li 가 앉을 수 있는 자리
        k = x(li) + x(n_empty) - x(left) - x(n - left) + (on_p if site == 'P' else 0.0)
    elif model == '자리 짝마다 하나':
        if site == 'Li':
            k = x(li) - x(q - 1) - x(li - q) - (q - 1) * log(2)
        else:
            k = on_p + (x(n_empty) - x(add) - x(n_empty - add) if add >= 0 else x(li) - x(-add) - x(li + add) + add * log(2))
    else:
        stop(f'모르는 섞임 모형: {model}')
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
                                  ('+U 원소', m in PLUS_U), ('q ≥ 6', q >= 6), ('환원 쉬움', (m, q) in REDUCIBLE),
                                  ('d 껍질 열림', open_d(m, q))) if hit]
        designs.append({'id': f'{m}{q}', 'M': m, 'q': q, 'compounds': sorted(forms), 'in_91': known, 'flags': flags,
                        'order_group': order_group(m, q, bool(known)),
                        'shortlist_ok': m not in NOBLE and m not in F4_VALENCE and not open_d(m, q) and q <= 5,
                        'cells': cells_for(m, q)})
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

    near = {}

    def orbits(name, confs, which):
        """대칭으로 같은 것은 하나로 센다. 빈자리 · 더한 Li 가 모두 M 에서 NEAR_M 안인 것은 따로 센다 (near)."""
        seen, n, k, home = set(), 0, 0, lattice if which == 0 else by['P']
        for c in confs:
            if c not in seen:
                n += 1
                k += all(dist(home[c[0]], lattice[[x]])[0] <= NEAR_M for x in c[1])
                seen.update((g[which][c[0]], frozenset(g[0][x] for x in c[1])) for g in ops)
        near[name] = k
        return n
    e_idx = range(n_li, len(lattice))
    far = {(i, j) for i in e_idx for j in e_idx if i < j and dist(lattice[i], lattice[[j]])[0] >= ADD_GAP}
    combos = itertools.combinations
    def with_gaps(q):                                               # Li 자리 치환 — M 하나와 빈자리 q − 1 개
        return ((m, frozenset(v)) for m in range(n_li) for v in combos([x for x in range(n_li) if x != m], q - 1))
    confs = {f'Li{q}': (with_gaps(q), 0) for q in (1, 2, 3, 4)}
    confs.update({'P3': (((p, frozenset(c)) for p in range(4) for c in sorted(far)), 1),
                  'P4': (((p, frozenset([c])) for p in range(4) for c in e_idx), 1),
                  'P5': (((p, frozenset()) for p in range(4)), 1),
                  'P6': (((p, frozenset([c])) for p in range(4) for c in range(n_li)), 1),
                  'P7': (((p, frozenset(c)) for p in range(4) for c in combos(range(n_li), 2)), 1),
                  '호스트_Li_하나_옮김': (((v, frozenset([c])) for v in range(n_li) for c in e_idx), 0)})
    n_conf = {k: orbits(k, *v) for k, v in confs.items()}
    return {'구멍': len(holes), '빈_자리': len(empty), '대칭_연산': len(ops), '서로_다른_배치': n_conf,
            '모두_4.5_A_안인_배치': {k: near[k] for k in ('Li3', 'Li4', 'P3', 'P7')}, '두_배_셀': big_cell(cell)}


def big_cell(cell):
    """크기 시험 셀 — 부피 배수 · 주기상 M 사이 거리 (Å) · 한 축만 두 배로 늘렸을 때와 비교."""
    import itertools
    import numpy as np

    def nearest(rows):
        lat = np.array(rows, float) @ cell
        return min(np.linalg.norm(np.array(n) @ lat) for n in itertools.product(range(-2, 3), repeat=3) if any(n))
    return {'행렬': [list(r) for r in BIG], '부피_배수': int(round(np.linalg.det(np.array(BIG, float)))),
            'M_사이_A': round(float(nearest(BIG)), 1), '한_축만_두_배면_A': round(float(nearest(((2, 0, 0), (0, 1, 0), (0, 0, 1)))), 1)}


# ───────────────────────── 라벨 · 짝 · 확률 ─────────────────────────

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


def of(cls, label):
    return [k for k in cls if cls[k] == label]


def must_pairs(cls, m, q):
    """꼭 제 순서여야 하는 짝 전부 (골라 담지 않는다) → (산화수가 같은 짝, 원자번호 순서가 라벨과 반대인 짝).

    앞 = 산화수만 읽는 자를 떨어뜨리는 짝 · 뒤 = '가벼울수록 녹는다' 만 읽는 자를 떨어뜨리는 짝."""
    pairs = [(g, b) for g in of(cls, GOOD) for b in of(cls, POOR)]
    return [(g, b) for g, b in pairs if q[g] == q[b]], [(g, b) for g, b in pairs if atomic_number(m[g]) > atomic_number(m[b])]


def label_class(single_max, second_min, cut=TH['label_cut_M_per_fu']):
    """실험 농도 (화학식 단위당 M) → 등급. single_max = 단상으로 보고된 가장 큰 x · second_min = 둘째 상이 나온 가장 작은 x (없으면 None).

    경계 양쪽을 가르지 못하거나 (둘 다 아님) 두 보고가 서로 반대면 (둘 다) 미정."""
    good, poor = single_max is not None and single_max > cut, second_min is not None and second_min < cut
    return OPEN if good == poor else GOOD if good else POOR


def u_limit(n_good, n_poor):
    """봐주는 뒤집힌 짝 수 — 짝 여덟에 하나 (내림)."""
    return n_good * n_poor // TH['G4_pairs_per_inversion']


def gate4(val, cls, m, q):
    """도구 시험 G4 한 번 — 뒤집힌 짝 수 (같으면 0.5) 가 한도 안이고 꼭 맞아야 하는 짝이 모두 제 순서 (같으면 어긋난 것)."""
    good, poor = of(cls, GOOD), of(cls, POOR)
    u = inverted_pairs([val[k] for k in good], [val[k] for k in poor])
    wrong = [p for pairs in must_pairs(cls, m, q) for p in pairs if not val[p[0]] < val[p[1]]]
    return {'뒤집힌_짝': u, '한도': u_limit(len(good), len(poor)), '어긋난_꼭_짝': wrong,
            '통과': u <= u_limit(len(good), len(poor)) and not wrong}


# 구조도 에너지도 모르는 단순한 자 둘 — 이것도 G4 를 넘으므로 UMA 점수 옆에 늘 같이 적는다 (GW 처분 2)
RULERS = {'q × Z': lambda m, q: q * atomic_number(m),
          '자리 전하 차 + Z': lambda m, q: 1.5 * charge_gap(q) + 0.05 * atomic_number(m)}


# ───────────────────────── 판정 규칙 (카드 §2-4 · §2-5 · §4 의 정본) ─────────────────────────

def lowest(cells, sites, batch=None, minus=None):
    """한 원소의 값 → (값, 자리, 자리가 다 있나). cells = {자리: [묶음마다 ⑧₀ · 못 잰 묶음은 None]} · batch 를 주면 그 묶음만 본다.

    자리마다 묶음을 먼저 평균 내고 그다음 낮은 자리를 고른다. 묶음 하나라도 비면 그 자리는 없는 것이다 (남은 묶음으로 메우지 않는다).
    자리가 빠지면 남은 값은 진짜 최솟값의 상한이다."""
    got = {}
    for site in sites:
        v = cells.get(site) or [None, None]
        v = v if batch is None else [v[batch]]
        if None not in v:
            got[site] = sum(v) / len(v) - (minus[site] if minus else 0.0)
    if not got:
        return None, None, False
    site = min(got, key=lambda k: (got[k], k))
    return got[site], site, len(got) == len(sites)


def cuts(val, cls):
    """→ (T_녹, T_안). T_안 은 '거의 안 녹음' 가운데 둘째로 낮은 값이다 — 시험이 대조 하나의 실수를 봐주므로 기준도 같게 맞춘다."""
    good, poor = [val[k] for k in of(cls, GOOD)], sorted(val[k] for k in of(cls, POOR))
    if not good or len(poor) < 2:
        stop('기준을 낼 대조가 모자란다')
    return max(good), poor[1]


def grade(v, full, cut, w):
    """등급 하나. 자리가 빠졌으면 (full = False) 값이 상한이라 '녹는 쪽' 만 줄 수 있다."""
    if v is None:
        return '미판정'
    t_good, t_poor = cut
    if v <= t_good and v <= t_poor - w:
        return '녹는 쪽'
    if not full:
        return '미판정'
    return '안 녹는 쪽' if v >= t_poor and v >= t_good + w else '애매'


def spread(by_q, w):
    """G6 — ⑧ 이 원소를 가르나. by_q = {산화수: [⑧₀ …]}. 사분위 범위 (선형 보간) ≥ 2w 이고 산화수 묶음 안 SD (자유도 = 수 − 묶음 수) ≥ w."""
    v = sorted(x for vs in by_q.values() for x in vs)
    dof = len(v) - len(by_q)
    if len(v) < 4 or dof < 1:
        return {'통과': False, '까닭': '값이 모자라 판정할 수 없다', 'n': len(v)}

    def quart(p):
        i = p * (len(v) - 1)
        lo = int(i)
        return v[lo] + (i - lo) * (v[min(lo + 1, len(v) - 1)] - v[lo])
    iqr = quart(0.75) - quart(0.25)
    sd = sqrt(sum((x - sum(vs) / len(vs)) ** 2 for vs in by_q.values() for x in vs) / dof)
    return {'통과': iqr >= TH['G6_iqr_over_w8'] * w and sd >= w, '사분위_범위': iqr, '묶음_안_SD': sd, 'n': len(v), '자유도': dof}


def judge(vals, cls, designs, n_empty):
    """2 · 3 단 값 → 판정. 규칙만 건다 (값을 만들지 않는다).

    vals = {id: {자리: [묶음 1, 묶음 2 …]}} — 판정 대조는 두 묶음 · 나머지는 한 묶음 · 구조 시험이나 계산이 어긋난 묶음은 None ·
    안 돈 id 는 넣지 않는다. 멈춤이 있으면 등급을 내지 않는다."""
    ids = {d['id']: d for d in designs}
    m, q = {k: d['M'] for k, d in ids.items()}, {k: d['q'] for k, d in ids.items()}
    sites = {k: [c['site'] for c in d['cells']] for k, d in ids.items()}
    jc = {k: v for k, v in cls.items() if v in (GOOD, POOR)}
    cols = {'평균': None, '묶음 1': 0, '묶음 2': 1}
    for k in jc:
        if any(len(v) != 2 for v in vals.get(k, {}).values()):
            stop(f'판정 대조는 두 묶음이어야 한다: {k}')
    ctl = {c: {k: lowest(vals.get(k, {}), sites[k], b) for k in jc} for c, b in cols.items()}
    lost = sorted(k for k in jc if any(t[k][0] is None or (jc[k] == POOR and not t[k][2]) for t in ctl.values()))
    if lost:                                                        # 남은 자리 값은 상한이라 '안 녹는' 대조로는 쓸 수 없다
        return {'멈춤': 'G4', '까닭': '대조가 빠져 시험을 판정할 수 없다', '빠진_대조': lost}
    gaps = [abs(vals[k][x][0] - vals[k][x][1]) for k in jc for x in sites[k] if (x, q[k]) in SAMPLED and None not in vals[k].get(x, [None])]
    g1 = {'셀': len(gaps), '중앙값': median(gaps) if gaps else None, '최대': max(gaps, default=None)}
    if not gaps or g1['중앙값'] > TH['G1_doped_median_eV']:
        return {'멈춤': 'G1', '까닭': '두 묶음이 서로 다르다' if gaps else '두 묶음을 견줄 셀이 없다', 'G1': g1}
    w = max(TH['w8_floor_eV_per_M'], TH['w8_median_factor'] * g1['중앙값'])
    val = {c: {k: t[k][0] for k in jc} for c, t in ctl.items()}
    g4 = {c: gate4(v, jc, m, q) for c, v in val.items()}
    res = {'G1': g1, 'w8': w, 'G4': g4,
           '단순한_자': {n: gate4({k: f(m[k], q[k]) for k in jc}, jc, m, q) for n, f in RULERS.items()}}
    if not all(g['통과'] for g in g4.values()):
        return {'멈춤': 'G4', '까닭': '알려진 도펀트를 제 순서로 못 놓는다', **res}
    cut = {c: cuts(v, jc) for c, v in val.items()}
    drop = [cuts(val['평균'], {k: v for k, v in jc.items() if k != x}) for x in jc]
    mixed = {}
    for model in MIX_MODELS:
        ts = {k: {x: mix_ts(x, q[k], model, n_empty) for x in sites[k]} for k in ids}
        mixed[model] = ts, cuts({k: lowest(vals[k], sites[k], None, ts[k])[0] for k in jc}, jc)
    rows = {}
    for k in ids:
        if k in jc:
            continue
        note = ['기록만'] if cls.get(k) == NOTE else []
        if k not in vals:
            rows[k] = {'등급': '안 돌림', '표지': note}
            continue
        v, site, full = lowest(vals[k], sites[k])
        g = grade(v, full, cut['평균'], w)
        flags = note + ([] if full or v is None else ['한 자리만'])
        if any(grade(v, full, c, w) != g for c in drop):
            flags.append('라벨 하나에 기댐')
        alt = [(lowest(vals[k], sites[k], None, ts[k]), c) for ts, c in mixed.values()]
        if any(grade(x[0], x[2], c, w) != g for x, c in alt):
            flags.append('섞임 모형에 따라 등급이 바뀜')
        if any(x[1] != site for x, _ in alt):
            flags.append('섞임 모형에 따라 낮은 자리가 바뀜')
        moved = any(grade(v, full, cut[c], w) != g for c in ('묶음 1', '묶음 2'))
        rows[k] = {'등급': '보류' if moved else g, '값': v, '자리': site, '표지': flags}
    pool = [k for k in ids if ids[k]['shortlist_ok'] and cls.get(k) not in (GOOD, POOR, NOTE)]
    by_q = defaultdict(list)
    for k in pool:
        if k in vals and lowest(vals[k], sites[k])[2]:
            by_q[q[k]].append(rows[k]['값'])
    res['G6'] = spread(by_q, w)
    if not res['G6']['통과']:
        return {'멈춤': 'G6', '까닭': '⑧ 도 원소를 못 가른다', **res}
    picks = {}
    for n in sorted({q[k] for k in pool}):
        group = [k for k in pool if q[k] == n]
        if any(rows[k]['등급'] == '안 돌림' for k in group):
            picks[n] = '보류 (다 못 돌았다)'
            continue
        soft = sorted((rows[k]['값'], k) for k in group if rows[k]['등급'] == '녹는 쪽')
        picks[n] = [k for v, k in soft if v - soft[0][0] <= w]
    names = {m[k] for g in picks.values() if isinstance(g, list) for k in g}
    wrong = [k for k in jc if grade(val['평균'][k], ctl['평균'][k][2], cut['평균'], w) == {GOOD: '안 녹는 쪽', POOR: '녹는 쪽'}[jc[k]]]
    return {**res, '기준': cut, '틀린_대조': wrong, '등급': rows, '후보': picks, '후보_원소_수': len(names),
            '후보_확정': len(names) <= TH['pick_elements_max']}


# ───────────────────────── 카드 대조 ─────────────────────────

KEYS = {'counts', 'controls', 'digest_대기', 'G4', 'cells', 'geometry', 'TS_eV_per_M', 'sealed_exact', 'shape', *SEALED}


def diff(name, card, want):
    """사전 둘이 글자까지 같은가 → 어긋난 말. 빠진 칸 · 남은 칸 · 다른 값을 다 말한다."""
    if not isinstance(card, dict):
        return [f'{name}: 칸이 없거나 꼴이 다르다']
    return [f'{name}: {k} 칸이 없다' for k in want if k not in card] + [f'{name}: 모르는 칸 {k}' for k in card if k not in want] + \
           [f'{name}: {k} 가 다르다 — 카드 {card[k]} · 계산 {v}' for k, v in want.items() if k in card and card[k] != v]


def check_labels(ctr, waiting, ids, root, digests):
    bad = [f'대조 원소가 두 번: {k}' for k, n in Counter(c['id'] for c in ctr).items() if n > 1]
    for c in ctr:
        i, label = c['id'], c.get('class')
        if i not in ids:
            bad.append(f'대조 원소가 목록에 없다: {i}')
        if label not in CLASSES:
            bad.append(f'모르는 라벨: {i} {label}')
        elif label == NOTE:
            if not c.get('why'):
                bad.append(f'기록만 두는 까닭이 없다: {i}')
        elif 'x_single_max' not in c or 'x_second_min' not in c:
            bad.append(f'농도 칸이 없다: {i}')
        elif label != label_class(c['x_single_max'], c['x_second_min']):
            bad.append(f'라벨이 농도와 안 맞는다: {i} 카드 {label} · 농도로는 {label_class(c["x_single_max"], c["x_second_min"])}')
        for e in ([c] if c.get('digest') else []) + c.get('also', []):  # also = 다른 논문의 근거 (반대 보고 · 둘째 상 쪽)
            p = Path(root) / digests / (e.get('digest') or '')
            if not p.is_file():
                bad.append(f'digest 가 없다: {i} {e.get("digest")}')
            elif not e.get('quote') or e['quote'] not in p.read_text(encoding='utf-8'):
                bad.append(f'인용문이 digest 에 없다: {i} «{e.get("quote")}»')
        if c.get('digest'):
            if i in waiting:
                bad.append(f'digest 가 있는데 대기에 남아 있다: {i}')
        elif i not in waiting or not c.get('source'):
            bad.append(f'근거가 없다 (digest 도 대기 · 원문 표시도 없음): {i}')
    return bad + [f'대기에 있는데 대조가 아니다: {i}' for i in waiting if i not in {c['id'] for c in ctr}]


def g4_table(cls, m, q):
    """라벨 → G4 칸 전부 (카드가 싣는 값과 견준다)."""
    good, poor = of(cls, GOOD), of(cls, POOR)
    same, heavy = must_pairs(cls, m, q)
    u = u_limit(len(good), len(poor))
    p = gate_chance(good, poor, same + heavy, u)
    side = lambda f: inverted_pairs([f(k) for k in good], [f(k) for k in poor])
    return {'n_good': len(good), 'n_poor': len(poor), 'u_max': u, 'p_pairs_only': list(exact_p(len(good), len(poor), u)),
            'same_q_pairs': [list(x) for x in same], 'heavy_pairs': [list(x) for x in heavy], 'p_joint': [p.numerator, p.denominator],
            'u_charge_gap': side(lambda k: charge_gap(q[k])), 'u_best_charge_only': best_charge_only([q[k] for k in good], [q[k] for k in poor]),
            'u_Z': side(lambda k: atomic_number(m[k])),
            'simple_rulers': {n: [r['뒤집힌_짝'], r['통과']] for n, f in RULERS.items()
                              for r in [gate4({k: f(m[k], q[k]) for k in good + poor}, cls, m, q)]}}


def check(card, designs, rebuilt, root=ROOT, digests=DIGESTS):
    """→ 어긋난 것 목록 (빈 목록이면 통과). designs = 목록 파일 · rebuilt = 원자료에서 방금 다시 만든 목록 (build)."""
    mc = card.get(MACHINE)
    if not isinstance(mc, dict):
        return ['카드에 machine 칸이 없다']
    if set(mc) != KEYS:
        return [f'machine 칸이 다르다: 빠짐 {sorted(KEYS - set(mc))} · 남음 {sorted(set(mc) - KEYS)}']
    bad = [f'목록 파일이 다시 만든 것과 다르다: {k}' for k in ('designs', 'counts', 'dropped') if designs.get(k) != rebuilt[k]]
    for k, v in SEALED.items():
        bad += diff(k, mc[k], v) if isinstance(v, dict) else [] if mc[k] == v else [f'{k} 가 봉인 표와 다르다']
    bad += diff('셈', mc['counts'], rebuilt['counts'])
    ids = {d['id']: d for d in rebuilt['designs']}
    m, q = {k: d['M'] for k, d in ids.items()}, {k: d['q'] for k, d in ids.items()}
    wrong = check_labels(mc['controls'], mc['digest_대기'], ids, root, digests)
    if wrong:
        return bad + wrong                                          # 라벨이 어긋나면 그 아래 셈은 뜻이 없다
    cls = {c['id']: c['class'] for c in mc['controls']}
    want = g4_table(cls, m, q)
    bad += diff('G4', mc['G4'], want)
    if want['n_good'] < TH['G4_min_good'] or want['n_poor'] < TH['G4_min_poor'] or len(want['same_q_pairs']) < TH['G4_min_same_q'] \
            or Fraction(*want['p_joint']) > Fraction(str(TH['G4_p_max'])):
        bad.append(f'대조가 모자란다: 녹음 {want["n_good"]} · 거의 안 녹음 {want["n_poor"]} · 산화수 같은 짝 {len(want["same_q_pairs"])} · 우연 {want["p_joint"]}')
    size = lambda *labels: sum(len(ids[k]['cells']) for k, v in cls.items() if v in labels)
    n = {'판정_대조': size(GOOD, POOR), '기록만': size(NOTE)}
    pick = [d for k, d in ids.items() if d['shortlist_ok'] and cls.get(k) not in (GOOD, POOR, NOTE)]
    bad += diff('셀 수', mc['cells'], {**n, '지도_나머지': rebuilt['counts']['셀'] - sum(n.values()), '후보가_될_수_있는_것': len(pick),
                                     '3단_먼저_도는_셀': sum(len(d['cells']) for d in pick)})
    geo, axes = facts(root)
    bad += diff('기하', mc['geometry'], geo)
    many = {(k[:-1], int(k[-1])) for k, v in geo['서로_다른_배치'].items() if k[-1].isdigit() and v > STARTS}
    if many != SAMPLED:
        bad.append(f'배치를 뽑아서 쓰는 셀이 다르다: 기하 {sorted(many)} · 코드 {sorted(SAMPLED)}')
    bad += diff('섞임', mc['TS_eV_per_M'], ts_table(geo['빈_자리']))
    for ax, r in axes.items():
        if mc['sealed_exact'] != r['똑같은_셀']:
            bad.append(f'봉인된 같은 셀 목록이 다르다: {ax} 계산 {r["똑같은_셀"]}')
    return bad + diff('꼴 분석', mc['shape'], shape_table(axes))


@lru_cache(maxsize=None)
def facts(root):
    """구조 · 봉인 자료에서 센 것 — (기하, 꼴 분석). 같은 폴더면 한 번만 센다."""
    return host_geometry(root=root), shape(root)


def check_decision(card, sha, decisions):
    """카드가 가리키는 결정이 이 카드 파일의 해시를 싣고 있나."""
    d = [x for x in decisions if x.get('id') == card.get('decision')]
    if len(d) != 1:
        return [f'결정이 하나가 아니다: {card.get("decision")} · {len(d)} 개']
    return [] if d[0].get('card_sha256') == sha else [f'결정 원장의 card_sha256 이 카드와 다르다: {d[0].get("card_sha256")} · 카드 {sha}']


def ts_table(n_empty):
    """섞임 두 모형의 T·S 표 (eV/M · 소수 셋째 자리)."""
    cells = [('Li', q) for q in (1, 2, 3, 4)] + [('P', q) for q in (3, 4, 5, 6, 7)]
    return {model: {f'{x}{q}': round(mix_ts(x, q, model, n_empty), 3) for x, q in cells} for model in MIX_MODELS}


def shape_table(axes):
    """꼴 분석 표 — 몫은 자유도로 보정한 값도 같이 (꼴이 45 가지라 그냥 몫은 부풀어 있다)."""
    return {ax: {'n': r['n'], '꼴_수': r['꼴_수'], '꼴_사이_몫_pct': round(r['꼴_사이_몫_pct'], 1),
                 '보정한_몫_pct': round(100 * (1 - (r['꼴_안_SD'] / r['전체_SD']) ** 2), 1),
                 '꼴_안_SD': round(r['꼴_안_SD'], 1), '전체_SD': round(r['전체_SD'], 1)} for ax, r in axes.items()}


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
    rare = build({'primary_lists': {'compound': {'overlap': [], 'roster_only': [], 'auto_only': ['Ce2O3', 'Nd2O3', 'V2O5', 'TeO2', 'Ta2O5']}}},
                 {'common': {'Ce': [3], 'Nd': [3], 'V': [5], 'Te': [4], 'Ta': [5]}, 'icsd': {}})['designs']
    ok({d['id'] for d in rare if d['shortlist_ok']} == {'Nd3', 'V5', 'Te4', 'Ta5'}, '산화수가 여럿인 란타넘족만 후보에서 빠진다')
    ok({d['id'] for d in rare if '환원 쉬움' in d['flags']} == {'V5', 'Te4'}, '환원되기 쉬운 것은 표지만')
    ok('Mg2' not in by, '명단에만 있는 화합물은 새 후보를 만들지 않는다')
    dup = json.loads(json.dumps(s6))
    dup['primary_lists']['compound']['auto_only'].append('Al2O3')
    raises(lambda: build(dup, oxi), '같은 화합물 두 번', '두 번 있다')
    miss = json.loads(json.dumps(oxi))
    del miss['common']['Ta']
    raises(lambda: build(s6, miss), '산화수 표에 없는 원소', '산화수 표에 없는')
    # 결정 원장의 해시
    dec = [{'id': 'D-1', 'card_sha256': 'aa'}, {'id': 'D-2', 'card_sha256': 'bb'}]
    ok(check_decision({'decision': 'D-1'}, 'aa', dec) == [] and 'card_sha256' in check_decision({'decision': 'D-1'}, 'bb', dec)[0], '카드 해시')
    ok('하나가 아니다' in check_decision({'decision': 'D-3'}, 'aa', dec)[0], '없는 결정')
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
    ok(gate_chance(['a'], ['x'], [('a', 'x')], 0) == Fraction(1, 2), '짝의 방향 — 앞이 더 낮다 (거꾸로 걸면 0)')
    ok(gate_chance([], [], [('g', 'b'), ('h', 'b')], 0) == Fraction(1, 3), '한 원소 위에 둘 → 셋 가운데 가장 높을 확률')
    # 섞임 엔트로피 — 두 모형 · 손으로 푼 답
    X = lambda n: n * log(n)
    full, pair = MIX_MODELS
    ts = lambda site, q, model, n=28: mix_ts(site, q, model, n, 1 / K_B)
    ok(all(abs(ts('Li', 1, k) - (X(24) - X(23))) < 1e-12 for k in MIX_MODELS), 'Li 자리 q = 1 — 빈자리가 없으면 두 모형이 같다')
    ok(all(abs(ts('P', 5, k) - (X(4) - X(3))) < 1e-12 for k in MIX_MODELS), 'P 자리 q = 5 — Li 수가 그대로면 두 모형이 같다')
    ok(abs(ts('Li', 4, full) - (X(24) + X(28) - X(20) - X(31))) < 1e-12, '다 퍼짐 · Li 자리 q = 4')
    ok(abs(ts('P', 3, full) - (X(24) + X(28) - 2 * X(26) + X(4) - X(3))) < 1e-12, '다 퍼짐 · P 자리 q = 3')
    ok(abs(ts('Li', 3, pair) - (X(24) - X(21) - X(2) - 2 * log(2))) < 1e-12, '자리 짝 · Li 자리 q = 3 (빈 짝은 둘 중 어디냐를 잃는다)')
    ok(abs(ts('P', 3, pair) - (X(4) - X(3) + X(28) - X(26) - X(2))) < 1e-12, '자리 짝 · 더한 Li 는 빈 자리에')
    ok(abs(ts('P', 7, pair) - (X(4) - X(3) + X(24) - X(22) - X(2) - 2 * log(2))) < 1e-12, '자리 짝 · q = 7 은 Li 를 뺀다')
    ok(abs(mix_ts('Li', 1, full, 28) - 0.2954) < 1e-3, '823 K 에서 0.295 eV')
    raises(lambda: mix_ts('S', 2, full, 28), '없는 자리', '모르는 자리')
    raises(lambda: mix_ts('Li', 2, '얼어 있음', 28), '없는 모형', '모르는 섞임 모형')
    for k in MIX_MODELS:
        raises(lambda: mix_ts('P', 3, k, 1), '빈 자리보다 많은 Li', '자리 수가 안 맞는다')
    # 라벨 규칙 (농도 → 등급)
    ok([label_class(*x) for x in ((0.6, None), (0.125, 0.25), (0.06, 0.08), (None, 0.05))] == [GOOD, GOOD, POOR, POOR], '경계 양쪽을 가르는 농도')
    ok([label_class(*x) for x in ((0.08, 0.10), (0.10, 0.20), (0.2, 0.075), (None, None))] == [OPEN] * 4, '경계 위 · 두 보고가 반대 · 자료 없음 → 미정')
    ok([u_limit(*x) for x in ((3, 8), (4, 6), (4, 4), (5, 6))] == [3, 3, 2, 3], '봐주는 짝 수 = 여덟에 하나')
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
        ok(g['모두_4.5_A_안인_배치'] == {'Li3': 44, 'Li4': 87, 'P3': 34, 'P7': 21}, f'가까운 배치 수 {g["모두_4.5_A_안인_배치"]}')
        ok(g['두_배_셀'] == {'행렬': [[1, 1, 0], [0, 1, 1], [1, 0, 1]], '부피_배수': 2, 'M_사이_A': 14.2, '한_축만_두_배면_A': 10.1}, f'두 배 셀 {g["두_배_셀"]}')
        import numpy as np
        ok(big_cell(np.array([[10.0, 0, 0], [9.0, 5.0, 0], [0, 0, 10.0]]))['M_사이_A'] == 5.1, '빼는 쪽 격자점까지 본다 (기운 셀)')
        moved = h2.copy()
        li0 = [i for i, a in enumerate(moved) if a.symbol == 'Li'][0]
        moved.positions[li0] += (0.6, 0.0, 0.0)
        ok(host_geometry(moved)['대칭_연산'] < 16, 'Li 하나를 밀면 대칭이 줄어든다')
        slab = h2.copy()
        slab.set_cell([10.0, 10.0, 12.0, 90, 90, 90], scale_atoms=True)
        raises(lambda: host_geometry(slab), '정육면체가 아닌 셀', '정육면체 셀이 아니다')
    # 판정 규칙 (합성 값) — 녹음 Mg2 Ag1 Al3 · 거의 안 녹음 Y3 La3 Ga3 Ta5
    def listing(*names):
        els = {re.sub(r'\d', '', x): int(re.sub(r'\D', '', x)) for x in names}
        ox = {'common': {e: [q] for e, q in els.items()}, 'icsd': {}}
        comp = [f'{e}2O{q}' if q % 2 else f'{e}O{q // 2}' if q > 2 else f'{e}O' for e, q in els.items()]
        return {'primary_lists': {'compound': {'overlap': [], 'roster_only': [], 'auto_only': comp}}}, ox
    lab = {'Mg2': GOOD, 'Ag1': GOOD, 'Al3': GOOD, 'Y3': POOR, 'La3': POOR, 'Ga3': POOR, 'Ta5': POOR, 'Zn2': OPEN, 'Cu1': NOTE}
    big = build(*listing(*lab, 'Na1', 'K1', 'Rb1', 'Ca2', 'Sr2', 'Ba2', 'Sc3', 'B3', 'Nb5', 'W6'))
    dz, zs, qs = big['designs'], {d['id']: d['M'] for d in big['designs']}, {d['id']: d['q'] for d in big['designs']}
    ok(must_pairs(lab, zs, qs) == ([('Al3', 'Y3'), ('Al3', 'La3'), ('Al3', 'Ga3')], [('Ag1', 'Y3'), ('Ag1', 'Ga3')]), '꼭 맞아야 하는 짝 목록 (빠짐없이)')
    ok(must_pairs({'Si4': GOOD, 'Zn2': POOR}, {'Si4': 'Si', 'Zn2': 'Zn'}, {'Si4': 4, 'Zn2': 2}) == ([], []), '산화수가 더 큰 것은 같은 짝이 아니다')
    ok(RULERS['q × Z']('Si', 4) == 56 and abs(RULERS['자리 전하 차 + Z']('Si', 4) - 2.2) < 1e-12, '단순한 자 둘의 값')
    ctl = {'Mg2': 0.0, 'Ag1': 0.1, 'Al3': 0.2, 'Y3': 1.0, 'La3': 1.1, 'Ga3': 0.9, 'Ta5': 1.2}
    ok(gate4(ctl, lab, zs, qs) == {'뒤집힌_짝': 0, '한도': 1, '어긋난_꼭_짝': [], '통과': True}, 'G4 통과')
    ok(gate4(dict(ctl, Ta5=0.15), lab, zs, qs)['통과'], '짝에 없는 대조 하나가 한 칸 틀린 것은 봐준다')
    ok(gate4(dict(ctl, Ta5=0.05), lab, zs, qs) == {'뒤집힌_짝': 2, '한도': 1, '어긋난_꼭_짝': [], '통과': False}, '뒤집힌 짝이 한도를 넘음')
    ok(gate4(dict(ctl, Ga3=0.2), lab, zs, qs) == {'뒤집힌_짝': 0.5, '한도': 1, '어긋난_꼭_짝': [('Al3', 'Ga3')], '통과': False}, '꼭 맞아야 하는 짝은 같아도 떨어진다')
    ok(lowest({'Li': [0.0, 1.0], 'P': [1.0, 0.2]}, ['Li', 'P']) == (0.5, 'Li', True), '자리마다 묶음 평균 먼저 (묶음마다 최저 먼저면 0.1)')
    ok(lowest({'Li': [0.0, 1.0], 'P': [1.0, 0.2]}, ['Li', 'P'], 1) == (0.2, 'P', True), '묶음 하나만 볼 때')
    ok(lowest({'Li': [0.0, None], 'P': [0.7, 0.9]}, ['Li', 'P']) == (0.8, 'P', False), '묶음 하나가 비면 그 자리는 없다')
    ok(lowest({'Li': [0.3]}, ['Li', 'P'], None, {'Li': 0.1, 'P': 0.0})[0::2] == (0.3 - 0.1, False) and lowest({}, ['Li']) == (None, None, False), '빠진 자리 · 빈 값')
    ok(cuts(ctl, lab) == (0.2, 1.0) and cuts(dict(ctl, Ta5=-1.0), lab) == (0.2, 0.9), '기준 = 녹음 최댓값 · 거의 안 녹음 둘째')
    raises(lambda: cuts({'Mg2': 0, 'Y3': 1}, {'Mg2': GOOD, 'Y3': POOR}), '대조 하나로는 둘째가 없다', '모자란다')
    ok([grade(v, True, (0.2, 1.0), 0.1) for v in (0.2, 0.21, 0.99, 1.0, None)] == ['녹는 쪽', '애매', '애매', '안 녹는 쪽', '미판정'], '등급 경계')
    ok([grade(v, False, (0.2, 1.0), 0.1) for v in (0.2, 0.5, 1.5)] == ['녹는 쪽', '미판정', '미판정'], '한 자리만 있으면 녹는 쪽만 준다')
    ok(grade(0.95, True, (0.95, 1.0), 0.1) == '애매' and grade(1.02, True, (0.95, 1.0), 0.1) == '애매', '기준 둘이 가까우면 양쪽 다 안 준다')
    r = spread({1: [0.0, 1.0], 2: [2.0, 3.0]}, 0.5)
    ok(abs(r['사분위_범위'] - 1.5) < 1e-12 and abs(r['묶음_안_SD'] - sqrt(0.5)) < 1e-12 and r['통과'] and r['자유도'] == 2, f'G6 손으로 푼 답 {r}')
    ok(not spread({1: [0.0, 0.1], 2: [2.0, 2.1]}, 0.5)['통과'], '산화수만 가르고 원소는 못 가르면 떨어진다')
    ok(not spread({1: [0.0, 1.0], 2: [0.0, 1.0]}, 0.55)['통과'], '사분위 범위가 좁으면 떨어진다')
    ok(not spread({1: [0.0], 2: [5.0], 3: [9.0], 5: [1.0]}, 0.1)['통과'] and not spread({1: [0.0, 9.0]}, 0.1)['통과'], '자유도 0 · 값 부족')
    site_of = {d['id']: [c['site'] for c in d['cells']] for d in dz}
    base = {k: {x: [v, v] for x in site_of[k]} for k, v in ctl.items()}
    one = dict(Zn2=0.05, Cu1=0.0, Na1=0.15, K1=0.6, Rb1=1.5, Ca2=0.1, Sr2=0.5, Ba2=2.0, Sc3=0.1, B3=1.4, Nb5=0.0, W6=0.3)
    allv = {**base, **{k: {x: [v] for x in site_of[k]} for k, v in one.items()}}
    run = lambda **kw: judge({**{k: v for k, v in allv.items() if kw.get(k, 1) is not None}, **{k: v for k, v in kw.items() if v is not None}}, lab, dz, 28)
    r = run()
    ok('멈춤' not in r and r['w8'] == 0.10 and r['기준']['평균'] == (0.2, 1.0) and r['틀린_대조'] == [] and r['G1']['셀'] == 8,
       f'다 넘는 값 · 되풀이는 배치를 뽑는 여덟 셀로만 잰다 {r.get("까닭")}')
    ok({k: v['등급'] for k, v in r['등급'].items()} == dict(Zn2='녹는 쪽', Cu1='녹는 쪽', Na1='녹는 쪽', K1='애매', Rb1='안 녹는 쪽', Ca2='녹는 쪽',
       Sr2='애매', Ba2='안 녹는 쪽', Sc3='녹는 쪽', B3='안 녹는 쪽', Nb5='녹는 쪽', W6='애매'), '등급')
    ok(r['후보'] == {1: ['Na1'], 2: ['Zn2', 'Ca2'], 3: ['Sc3'], 5: ['Nb5']} and r['후보_확정'] and r['후보_원소_수'] == 5, f'후보 {r["후보"]}')
    ok(r['등급']['Cu1']['표지'][0] == '기록만' and all(set(g) == {'뒤집힌_짝', '한도', '어긋난_꼭_짝', '통과'} for g in r['단순한_자'].values()), '기록만 · 단순한 자의 점수')
    ok('라벨 하나에 기댐' in r['등급']['Na1']['표지'] and '라벨 하나에 기댐' not in r['등급']['Nb5']['표지'], 'Al3 를 빼면 T_녹 0.1 → Na1 (0.15) 만 바뀐다')
    ok(run(Na1=None)['후보'][1] == '보류 (다 못 돌았다)' and run(Na1=None)['등급']['Na1']['등급'] == '안 돌림', '덜 돈 산화수 묶음은 고르지 않는다')
    r = run(Sc3={'Li': [None], 'P': [0.1]}, B3={'Li': [None], 'P': [1.4]})
    ok((r['등급']['Sc3']['등급'], r['등급']['B3']['등급']) == ('녹는 쪽', '미판정') and '한 자리만' in r['등급']['Sc3']['표지'], '한 자리가 어긋난 원소')
    r = run(Y3={'Li': [1.0, 1.0], 'P': [None, 1.0]})
    ok(r['멈춤'] == 'G4' and r['빠진_대조'] == ['Y3'] and '등급' not in r, '안 녹는 대조의 자리가 빠지면 시험을 판정할 수 없다')
    ok('멈춤' not in run(Al3={'Li': [0.2, 0.2], 'P': [None, 1.0]}), '녹는 대조는 남은 자리로 된다 (상한이 이미 낮다)')
    ok(run(Mg2=None)['빠진_대조'] == ['Mg2'], '대조가 통째로 없음')
    raises(lambda: run(Mg2={'Li': [0.0]}), '대조가 한 묶음', '두 묶음이어야')
    wide = {k: {x: [ctl[k] - 0.06, ctl[k] + 0.06] for x in site_of[k]} for k in ('Al3', 'Y3', 'La3', 'Ga3')}
    ok(run(**wide)['멈춤'] == 'G1', '두 묶음 차이의 중앙값이 문턱을 넘으면 멈춘다')
    near = {k: {x: [ctl[k] - 0.04, ctl[k] + 0.04] for x in site_of[k]} for k in ('Al3', 'Y3', 'La3', 'Ga3')}
    ok(abs(run(**near)['w8'] - 0.16) < 1e-9, '동률 폭 = 중앙값의 두 배')
    few = {'Mg2': GOOD, 'Ag1': GOOD, 'Ta5': POOR, 'Nb5': POOR}
    r = judge({**base, 'Nb5': {'P': [1.0, 1.0]}}, few, dz, 28)
    ok((r['멈춤'], r['까닭']) == ('G1', '두 묶음을 견줄 셀이 없다'), '되풀이를 잴 셀이 없으면 넘은 것으로 치지 않는다')
    r = run(Ga3={'Li': [0.9, 0.15], 'P': [5.0, 5.0]})
    ok(r['멈춤'] == 'G4' and [r['G4'][c]['통과'] for c in ('평균', '묶음 1', '묶음 2')] == [True, True, False], '한 묶음에서만 떨어져도 멈춘다')
    r = run(Al3={'Li': [0.2, 0.3], 'P': [5.0, 5.0]}, Na1={'Li': [0.22]})
    ok(r['등급']['Na1']['등급'] == '보류' and r['후보'][1] == [], '묶음에 따라 등급이 바뀌면 보류')
    r = run(Ta5={'P': [0.15, 0.15]})
    ok('멈춤' not in r and r['기준']['평균'] == (0.2, 0.9) and r['틀린_대조'] == ['Ta5'] and r['등급']['Sc3']['등급'] == '녹는 쪽',
       '대조 하나가 틀려도 기준은 둘째로 낮은 값 (가장 낮은 값이면 녹는 쪽이 하나도 없다)')
    r = run(**{k: {x: [1.0] for x in site_of[k]} for k in one})
    ok(r['멈춤'] == 'G6' and '등급' not in r, '⑧ 이 다 같으면 등급을 내지 않는다')
    r = run(Sr2={'Li': [0.35]}, Sc3={'Li': [0.31], 'P': [0.35]})
    ok('섞임 모형에 따라 등급이 바뀜' in r['등급']['Sc3']['표지'] and r['등급']['Sc3']['등급'] == '애매', f'섞임으로 바뀌는 원소에 표지 {r["등급"]["Sc3"]}')
    ok('섞임 모형에 따라 낮은 자리가 바뀜' in run(Sc3={'Li': [0.10], 'P': [0.09]})['등급']['Sc3']['표지'], '낮은 자리가 바뀌는 원소에 표지')
    many = build(*listing(*lab, *[f'{e}1' for e in ('Na', 'K', 'Rb', 'Cs', 'Tl', 'In', 'Au', 'Hg', 'Fr')], 'Nb5', 'B3', 'Ca2', 'Sr2', 'Ba2', 'Pb2'))['designs']
    high = {'Nb5': 3.0, 'B3': 2.0, 'Ca2': 2.0, 'Sr2': 2.5, 'Ba2': 3.0, 'Pb2': 3.5, 'Zn2': 0.05, 'Tl1': 0.02, 'In1': 1.9}
    vm = {**base, **{d['id']: {c['site']: [high.get(d['id'], 0.0)] for c in d['cells']} for d in many if d['id'] not in ctl}}
    r = judge(vm, lab, many, 28)
    ok(r['후보'][1] == ['Cs1', 'Fr1', 'Hg1', 'K1', 'Na1', 'Rb1', 'Tl1'] and r['후보_원소_수'] == 8 and r['후보_확정'], f'동률은 폭 안에서 다 싣는다 {r["후보"]}')
    vm['In1'] = {'Li': [0.0]}
    ok(judge(vm, lab, many, 28)['후보_확정'] is False, '여덟을 넘으면 가를 수 없음')

    # 카드 대조 (합성 카드 · digest) — 기하 · 봉인 자료는 저장소 것
    if have_geo:
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / 'dg').mkdir()
            (Path(td) / 'dg' / 'x.md').write_text('본문: 고용한계 x = 0.05 이다\n', encoding='utf-8')
            (Path(td) / 'db').symlink_to(ROOT / 'db')
            geo, axes = facts(td)
            ev = {'digest': 'x.md', 'quote': '고용한계 x = 0.05'}
            ctr = [{'id': k, 'class': v, **ev, **({'why': '자리가 다르다'} if v == NOTE else dict(zip(('x_single_max', 'x_second_min'),
                   {GOOD: (0.2, None), POOR: (0.02, 0.05), OPEN: (0.2, 0.05)}[v])))} for k, v in lab.items()]
            mc0 = {'counts': big['counts'], 'controls': ctr, 'digest_대기': [], 'G4': g4_table(lab, zs, qs),
                   'cells': {'판정_대조': 11, '기록만': 1, '지도_나머지': 13, '후보가_될_수_있는_것': 10, '3단_먼저_도는_셀': 12},
                   'geometry': geo, 'TS_eV_per_M': ts_table(28), 'sealed_exact': axes['①']['똑같은_셀'], 'shape': shape_table(axes), **SEALED}
            mc0 = json.loads(json.dumps(mc0, ensure_ascii=False))

            def chk(change=None, listing=None):
                mc = json.loads(json.dumps(mc0, ensure_ascii=False))
                if change:
                    change(mc)
                return check({MACHINE: mc}, listing or big, big, root=td, digests='dg')

            def says(change, *words):
                out = chk(change)
                ok(out and all(any(w in x for x in out) for w in words), f'{words} 를 말해야 한다 — {out}')
            ok(chk() == [], f'맞는 카드 {chk()}')
            ok(check({}, big, big) == ['카드에 machine 칸이 없다'], 'machine 칸 없음')
            for k in sorted(KEYS):
                ok('빠짐' in chk(lambda mc: mc.pop(k))[0], f'{k} 칸을 지우면 잡는다 (죽지 않는다)')
            says(lambda mc: mc.update(메모=1), '남음')
            for k in ('T_mix_K', 'starts_per_batch', 'w8_floor_eV_per_M'):
                says(lambda mc: mc['thresholds'].update({k: 9999}), f'thresholds: {k}')
                says(lambda mc: mc['thresholds'].pop(k), f'{k} 칸이 없다')
            says(lambda mc: mc['thresholds'].update(새_문턱=1), '모르는 칸 새_문턱')
            says(lambda mc: mc['caps_gpu_h'].update(stage2=1), 'caps_gpu_h: stage2')
            says(lambda mc: mc['stop_and_close'].pop(), 'stop_and_close')
            says(lambda mc: mc['counts'].update(셀=9), '셈: 셀')
            says(lambda mc: mc['counts'].pop('산화수별'), '셈: 산화수별')
            says(lambda mc: mc['cells'].update(기록만=9), '셀 수: 기록만')
            says(lambda mc: mc['geometry'].update(빈_자리=27), '기하: 빈_자리')
            says(lambda mc: mc['TS_eV_per_M'][pair].update(Li4=0.93), f'섞임: {pair}')
            says(lambda mc: mc['sealed_exact'].pop(), '같은 셀 목록')
            says(lambda mc: mc['shape']['①'].update(보정한_몫_pct=96.3), '꼴 분석: ①')
            for k, v in (('p_joint', [1, 9]), ('p_pairs_only', [1, 9]), ('u_max', 9), ('u_Z', 9), ('u_charge_gap', 9), ('u_best_charge_only', 9),
                         ('same_q_pairs', []), ('heavy_pairs', []), ('simple_rulers', {}), ('n_good', 9)):
                says(lambda mc: mc['G4'].update({k: v}), f'G4: {k}')
            says(lambda mc: mc['controls'].append(ctr[0]), '두 번')
            says(lambda mc: mc['controls'][0].update(id='Zz1'), '목록에 없다')
            says(lambda mc: mc['controls'][0].update({'class': '잘 녹음'}), '모르는 라벨')
            says(lambda mc: mc['controls'][0].update({'class': POOR}), '라벨이 농도와 안 맞는다')
            says(lambda mc: mc['controls'][0].update(x_second_min=0.05), '라벨이 농도와 안 맞는다')
            says(lambda mc: mc['controls'][0].pop('x_single_max'), '농도 칸이 없다')
            says(lambda mc: mc['controls'][-1].pop('why'), '까닭이 없다')
            says(lambda mc: mc['controls'][0].update(quote='없는 문장'), '인용문이 digest 에 없다')
            says(lambda mc: mc['controls'][0].update(quote=''), '인용문이 digest 에 없다')
            says(lambda mc: mc['controls'][0].update(digest='y.md'), 'digest 가 없다')
            both = lambda *es: lambda mc: mc['controls'][0].update(also=list(es))   # 다른 논문의 근거도 똑같이 본다
            ok(chk(both(dict(ev))) == [], '근거 둘 다 맞으면 통과')
            says(both(dict(ev), {'digest': 'x.md', 'quote': '없는 문장'}), '인용문이 digest 에 없다')
            says(both({'digest': 'y.md', 'quote': ev['quote']}), 'digest 가 없다')
            says(both({'quote': ev['quote']}), 'digest 가 없다')
            says(lambda mc: mc['controls'][0].pop('digest'), '근거가 없다')
            says(lambda mc: (mc['controls'][0].pop('digest'), mc['digest_대기'].append(ctr[0]['id'])), '근거가 없다')
            ok(chk(lambda mc: (mc['controls'][0].pop('digest'), mc['controls'][0].update(source='원문'), mc['digest_대기'].append(ctr[0]['id']))) == [],
               'digest 전이면 원문 표시 + 대기 목록')
            says(lambda mc: mc['digest_대기'].append(ctr[0]['id']), '대기에 남아 있다')
            says(lambda mc: mc['digest_대기'].append('Rb1'), '대조가 아니다')
            few = lambda mc: mc['controls'].pop(3)                  # Y3 를 빼면 산화수가 같은 짝이 둘
            says(few, '대조가 모자란다')
            says(lambda mc: (mc['controls'][2].update(id='Na1'), mc['controls'].append(dict(ctr[3], id='Nb5'))), '산화수 같은 짝 0')   # 수와 확률은 되는데 산화수가 같은 짝이 없다
            says(lambda mc: (mc['controls'][0].pop('digest'), mc['controls'][0].update(source='원문')), '근거가 없다')
            other = json.loads(json.dumps(big, ensure_ascii=False))
            other['designs'][0]['cells'][0]['formula'] = 'Li1'
            ok(chk(None, other) == ['목록 파일이 다시 만든 것과 다르다: designs'], '목록 파일의 셀 하나가 다르다')
            other = json.loads(json.dumps(big, ensure_ascii=False))
            other['dropped'] = {'표 밖': []}
            ok(chk(None, other) == ['목록 파일이 다시 만든 것과 다르다: dropped'], '버린 목록이 다르다')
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
        for model, row in ts_table(g['빈_자리']).items():
            print(f'T·S (eV / M · {T_SYN} K) · {model}:', row)
    elif a.cmd == 'check':
        card = read_json(a.card)
        bad = check(card, read_json(a.designs), build(read_json(S6), read_json(OXI)))
        bad += check_decision(card, sha256_file(ROOT / a.card), read_json(DECISIONS)['decisions'])
        print('\n'.join('✗ ' + x for x in bad) if bad else '✅ 카드 = 봉인 표 = 다시 만든 목록 = digest 인용 = 결정 원장의 해시')
        if not bad and card[MACHINE]['digest_대기']:
            print('⏳ G0 가 아직 닫혀 있다 — digest 를 기다리는 라벨:', ' · '.join(card[MACHINE]['digest_대기']))
        return 1 if bad else 0
    else:
        ap.print_help()
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Stop as e:
        sys.exit(f'⛔ {e}')
