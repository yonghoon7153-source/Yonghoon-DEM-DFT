"""우리 재현 — Codex GX 회신 (카드 개정 2 · 3b889b39f). 판정 코드에 가상 점수만 넣는다 (물리값 없음).

사용: python3 -I gx_repro.py <저장소 뿌리>   (Codex 스크립트는 안 부른다 · 확률은 두 가지 다른 방법으로 따로 센다)
못 하는 것: XRD 그림 판독 · 실제 점수 분포 · 비용 실측."""
import copy, importlib.util, itertools, json, math, sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / 'tools' / 'space'))
spec = importlib.util.spec_from_file_location('hd', ROOT / 'tools/space/htcs_designs.py')
h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
card = json.loads((ROOT / 'db/properties/space_htcs_estimand_2026_12_22.json').read_text(encoding='utf-8'))
mc = card[h.MACHINE]
designs = json.loads((ROOT / 'db/properties/space_htcs_designs.json').read_text(encoding='utf-8'))['designs']
ids = {d['id']: d for d in designs}
cls2 = {c['id']: c['class'] for c in mc['controls']}
rec = {**cls2, 'Ca2': h.OPEN, 'Ga3': h.POOR}                 # Codex Q1 권고 라벨 (Ca 미정 · Ga 음성)


def scores(cls, cand=None, low=0.0):
    """양성 1 · 음성 20 · 후보 하나만 low · 나머지는 50 부터 하나씩 — 판정 대조는 두 묶음."""
    v = {}
    for i, d in enumerate(designs):
        z = {h.GOOD: 1.0, h.POOR: 20.0}.get(cls.get(d['id']), low if d['id'] == cand else 50.0 + i)
        v[d['id']] = {c['site']: [z] * (2 if cls.get(d['id']) in (h.GOOD, h.POOR) else 1) for c in d['cells']}
    return v


def show(name, v, cls, cand):
    try:
        j = h.judge(v, cls, designs, 28)
    except (SystemExit, Exception) as e:
        print(f'  {name:<34} → {type(e).__name__}: {str(e)[:90]}'); return None
    r = j.get('등급', {}).get(cand, {})
    q = ids[cand]['q']
    print(f'  {name:<34} → 멈춤 {j.get("멈춤")} · G1 셀 {j.get("G1", {}).get("셀")} · G4 {[g["통과"] for g in j.get("G4", {}).values()]} · {cand} {r.get("등급")} {r.get("표지")} · 후보({q}+) {j.get("후보", {}).get(q)}')
    return j


print('== P1-1 대조 한 자리가 비면 다른 원소의 등급이 바뀌나 (Na1 = 시험용 열쇠 · 값은 가상)')
for miss in ((), ('Si4',), ('Si4', 'Al3')):
    v = scores(cls2, 'Na1', 5.0)
    for k in ('Si4', 'Al3'):
        v[k]['P'] = [10.0, 10.0]
        v[k]['Li'] = [None, None] if k in miss else [1.0, 1.0]
    show('Li 자리 빠짐: ' + (' · '.join(miss) or '없음'), v, cls2, 'Na1')
print('  Ag1 처럼 자리가 하나뿐인 대조 · 음성 대조의 빈 자리 (이미 막혀 있나):')
v = scores(cls2, 'Na1', 5.0); v['Y3']['Li'] = [None, None]; show('음성 Y3 의 Li 자리 빠짐', v, cls2, 'Na1')

print('== P1-2 안 돈 것 · 실패한 것 · 유한하지 않은 값')
for cand, cls in (('Ga3', cls2), ('In3', rec)):
    print(f' 라벨 = {"개정 2" if cls is cls2 else "Codex 권고"} · 후보 {cand}')
    show('다 있음', scores(cls, cand), cls, cand)
    v = scores(cls, cand); del v[cand]; show('줄이 통째로 없음 (안 돎)', v, cls, cand)
    v = scores(cls, cand); del v[cand]['Li']; show('Li 자리 열쇠만 없음 (안 돎)', v, cls, cand)
    v = scores(cls, cand); v[cand]['Li'] = [None]; show('Li 자리 None (돌았는데 실패)', v, cls, cand)
    v = scores(cls, cand); v[cand]['li'] = v[cand].pop('Li'); show('자리 이름 오타', v, cls, cand)
    v = scores(cls, cand); v[cand]['Li'], v[cand]['P'] = [0.0, 10.0], [10.0]; show('한 묶음 칸에 두 묶음 (0 · 10)', v, cls, cand)
    v = scores(cls, cand); v['Mg2']['Li'] = [math.nan] * 2; show('양성 대조 Mg2 = NaN', v, cls, cand)
    v = scores(cls, cand); v['Ta5']['P'] = [math.inf] * 2; show('음성 대조 Ta5 = 무한대', v, cls, cand)

print('== P2 근거 바꿔 넣기 — 내부 검사가 잡나 (목록은 원자료에서 다시 만든 것과 견준다)')
built = h.build(h.read_json(h.S6), h.read_json(h.OXI)) if (ROOT / h.S6).is_file() else None
if built:
    D = h.read_json('db/properties/space_htcs_designs.json')
    print('  원본:', len(h.check(card, D, built)), '건 어긋남')
    c = copy.deepcopy(card); ct = {x['id']: x for x in c[h.MACHINE]['controls']}
    ct['Ag1']['digest'], ct['Ag1']['quote'] = ct['Zn2']['digest'], ct['Zn2']['quote']
    print('  Ag 에 Zn 의 논문 · 인용문:', len(h.check(c, D, built)), '건')
    c = copy.deepcopy(card); ct = {x['id']: x for x in c[h.MACHINE]['controls']}; del ct['Ga3']['also']
    print('  Ga 의 둘째 근거 지움:', len(h.check(c, D, built)), '건')
    c = copy.deepcopy(card); ct = {x['id']: x for x in c[h.MACHINE]['controls']}; ct['Ga3']['x_single_max'] = 0.99
    print('  Ga 단상 최대를 0.99 로 (라벨은 그대로 미정):', len(h.check(c, D, built)), '건')

print("== P2 '자리 전하 차 + Z' 의 부동소수 동점")
m, q = {k: d['M'] for k, d in ids.items()}, {k: d['q'] for k, d in ids.items()}
f = h.RULERS['자리 전하 차 + Z']
g = lambda M, Q: 30 * h.charge_gap(Q) + h.atomic_number(M)
jc = {k: v for k, v in cls2.items() if v in (h.GOOD, h.POOR)}
print('  Al', repr(f('Al', 3)), '· Ta', repr(f('Ta', 5)), '· 정수로', g('Al', 3), g('Ta', 5))
for name, fn in (('부동소수', f), ('정수', g)):
    r = h.gate4({k: fn(m[k], q[k]) for k in jc}, jc, m, q); print(f'  {name}: 뒤집힌 짝 {r["뒤집힌_짝"]} · 통과 {r["통과"]}')


def brute(good, poor, pairs, u):
    """확률을 다른 방법으로 — 원소 순열 대신 '양성 자리 집합 + 짝 순서' 를 하나씩 놓으며 센다 (재귀 · 메모)."""
    from functools import lru_cache
    names = list(good) + list(poor); at = {n: i for i, n in enumerate(names)}
    below = {}
    for a, b in pairs: below.setdefault(at[b], set()).add(at[a])
    G = set(range(len(good)))

    @lru_cache(None)
    def go(placed, inv):
        if inv > u: return 0
        if len(placed) == len(names): return 1
        t = 0
        for i in range(len(names)):
            if i in placed or not below.get(i, set()) <= placed: continue
            t += go(placed | {i}, inv + (len(G - placed) if i not in G else 0))
        return t
    n = go(frozenset(), 0); return n, Fraction(n, math.factorial(len(names)))


def monte(good, poor, pairs, u, n=400000, seed=7):
    import random
    r = random.Random(seed); names = list(good) + list(poor); hit = 0
    for _ in range(n):
        r.shuffle(names); p = {x: i for i, x in enumerate(names)}
        hit += all(p[a] < p[b] for a, b in pairs) and sum(p[b] < p[a] for a in good for b in poor) <= u
    return hit / n


print('== 확률 — 우리 코드 · 따로 센 것 · 무작위 40 만 번')
cases = {'개정 2 (5 대 5)': cls2, 'Codex 권고 (Ca 미정 · Ga 음성 · 4 대 6)': rec,
         '권고 + Al 미정': {**rec, 'Al3': h.OPEN}, '권고 + Ca 음성': {**rec, 'Ca2': h.POOR},
         '권고 + Zn 음성': {**rec, 'Zn2': h.POOR}, '권고 + Nd 미정': {**rec, 'Nd3': h.OPEN}, '권고 + Si 미정': {**rec, 'Si4': h.OPEN},
         '권고 + In 음성': {**rec, 'In3': h.POOR}, '권고 + Si 미정 · In 음성 (표시 없는 봉우리까지 셀 때)': {**rec, 'Si4': h.OPEN, 'In3': h.POOR}}
for name, cls in cases.items():
    good, poor = h.of(cls, h.GOOD), h.of(cls, h.POOR)
    same, heavy = h.must_pairs(cls, m, q); u = h.u_limit(len(good), len(poor))
    p = h.gate_chance(good, poor, same + heavy, u); n, p2 = brute(good, poor, same + heavy, u)
    opened = len(good) >= h.TH['G4_min_good'] and len(poor) >= h.TH['G4_min_poor'] and len(same) >= h.TH['G4_min_same_q'] and p <= Fraction(str(h.TH['G4_p_max']))
    al = [a for a, b in same]
    print(f'  {name}: {len(good)} 대 {len(poor)} · 한도 {u}/{len(good)*len(poor)} · 같은 전하 {len(same)} (앞이 다 Al: {set(al) <= {"Al3"} and bool(al)}) · Z 반대 {len(heavy)} · p {p} = {float(p):.5f} · 따로 {p == p2} ({n}) · 무작위 {monte(good, poor, same+heavy, u):.4f} · 시험 열림 {opened}')
    jc = {k: v for k, v in cls.items() if v in (h.GOOD, h.POOR)}
    print('     단순한 자:', {nm: (lambda r: (r['뒤집힌_짝'], r['통과']))(h.gate4({k: fn(m[k], q[k]) for k in jc}, jc, m, q)) for nm, fn in {**h.RULERS, '정수 자리': g}.items()})

print('== 셀 수 (판정 대조 · 기록 · 지도 · 후보 자격)')
for name, cls in (('개정 2', cls2), ('Codex 권고', rec)):
    size = lambda *lab: sum(len(ids[k]['cells']) for k, v in cls.items() if v in lab)
    jc = [k for k, v in cls.items() if v in (h.GOOD, h.POOR)]
    n, r = size(h.GOOD, h.POOR), size(h.NOTE)
    g1 = sum((c['site'], q[k]) in h.SAMPLED for k in jc for c in ids[k]['cells'])
    pick = [d for k, d in ids.items() if d['shortlist_ok'] and cls.get(k) not in (h.GOOD, h.POOR, h.NOTE)]
    tot = sum(len(d['cells']) for d in designs)
    print(f'  {name}: 판정 {n} · G1 {g1} · 판정 묶음 (두 번씩 + 호스트 1) {2*n+1} · 기록 {r} · 지도 {tot-n-r} · 후보 자격 {len(pick)} 행 {sum(len(d["cells"]) for d in pick)} 셀')
