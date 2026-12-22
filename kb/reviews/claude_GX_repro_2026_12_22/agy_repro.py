"""우리 재현 — agy GX 회신 (⚑보조 · 카드 개정 2 · 3b889b39f). 판정 코드에 가상 점수만 넣는다 (물리값 없음 · 새 에너지 계산 0 건).

사용: python3 -I agy_repro.py <저장소 뿌리>   (agy 스크립트는 안 부른다 · 여섯 갈래를 동시에 돌린다 · ≈ 20 초)
못 하는 것: XRD 그림 판독 · 실제 점수 분포 · P0-3 의 '염화물이 모자란 몫' 의 실제 크기 (Li₃MCl₆ · LiMS₂ 의 UMA 값이 아직 없다)."""
import contextlib, copy, importlib.util, io, itertools, json, math, re, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / 'tools' / 'space'))
spec = importlib.util.spec_from_file_location('hd', ROOT / 'tools/space/htcs_designs.py')
h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
card = json.loads((ROOT / 'db/properties/space_htcs_estimand_2026_12_22.json').read_text(encoding='utf-8'))
D = json.loads((ROOT / 'db/properties/space_htcs_designs.json').read_text(encoding='utf-8'))
designs = D['designs']; ids = {d['id']: d for d in designs}
m, q = {k: d['M'] for k, d in ids.items()}, {k: d['q'] for k, d in ids.items()}
rev2 = {c['id']: c['class'] for c in card[h.MACHINE]['controls']}
G, P, O = h.GOOD, h.POOR, h.OPEN
SETS = {'개정 2 (5 대 5)': rev2, 'Codex · 우리 A·B (Ca 미정 · Ga 음성 · 4 대 6)': {**rev2, 'Ca2': O, 'Ga3': P},
        'agy (Ca 녹음 · Ga 미정 = 개정 2)': rev2, 'Ca 만 미정 (4 대 5)': {**rev2, 'Ca2': O}, 'Ga 만 음성 (5 대 6)': {**rev2, 'Ga3': P},
        '우리 C (Si 미정 · In 음성 · 3 대 7)': {**rev2, 'Ca2': O, 'Ga3': P, 'Si4': O, 'In3': P}}
judged = lambda cls: {k: v for k, v in cls.items() if v in (G, P)}


def table(cls, ctl, rest=None):
    """대조 점수 → judge 가 읽는 꼴. ctl = {id: 값 또는 {자리: [묶음 1, 묶음 2]}} · 나머지 줄은 rest (id → 값) 또는 2.0."""
    v = {}
    for d in designs:
        k = d['id']; two = cls.get(k) in (G, P)
        z = ctl.get(k, (rest or {}).get(k, 2.0))
        v[k] = {c['site']: list(z.get(c['site'], [None, None])) if isinstance(z, dict) else [float(z)] * (2 if two else 1) for c in d['cells']}
    return v


def run(v, cls):
    with contextlib.redirect_stderr(io.StringIO()):
        return h.judge(v, cls, designs, 28)


# ───────────────────────── 1 · 2 · 3 : 판정 코드 ─────────────────────────

def part_code():
    out = []
    say = out.append
    say('== P0-2 녹음 대조 하나가 높으면 기준이 뒤집히나 · 틀린 대조 이름이 나오나')
    ctl = dict(Ag1=0.00, Mg2=0.05, Si4=0.10, Al3=0.15, Ca2=1.25, Ta5=0.80, Y3=0.90, La3=1.00, Nd3=1.50, Sb5=1.60)
    step = {k: 0.04 * i for i, k in enumerate(k for k in ids if k not in rev2)}
    rest = {**step, 'Na1': 0.75, 'Sr2': 0.79, 'Ba2': 1.30}
    def line(name, j):
        g = j['G4']['평균']; head = f'  {name}: 멈춤 {j.get("멈춤")} · 뒤집힌 짝 {g["뒤집힌_짝"]:g} / {g["한도"]}'
        if '등급' not in j: return head
        return head + f' · 기준 (녹 T, 안 T) {j["기준"]["평균"]} · 틀린 대조 {j["틀린_대조"]} · Na (0.75) {j["등급"]["Na1"]["등급"]} · Sr (0.79) {j["등급"]["Sr2"]["등급"]} · Ba (1.30) {j["등급"]["Ba2"]["등급"]}'
    say(line('Ca 0.12 (다 제자리)', run(table(rev2, {**ctl, 'Ca2': .12}, rest), rev2)))
    say(line('Ca 1.25 (거의 안 녹음 셋보다 높다)', run(table(rev2, ctl, rest), rev2)))
    src = 'if v <= t_good 가 아니면 v ≥ t_good + w 여야 안 녹는 쪽 · 녹음 대조는 늘 v ≤ t_good'
    say(f'  녹음 대조가 "안 녹는 쪽" 으로 나올 수 있나: {any(h.grade(x, True, (max(1.0, x), 0.5), 0.1) == "안 녹는 쪽" for x in np.linspace(-3, 100, 2001))} ({src})')
    sym = lambda val, cls: (sorted(val[k] for k in h.of(cls, G))[-2], sorted(val[k] for k in h.of(cls, P))[1])
    c2 = sym(ctl, judged(rev2))
    say(f'  양쪽 다 하나씩 봐주면 (둘째로 높은 녹음 · 둘째로 낮은 안 녹음): 기준 {c2} · Ca {h.grade(1.25, True, c2, .1)} · Na {h.grade(.75, True, c2, .1)} · Ba {h.grade(1.30, True, c2, .1)} · Ta {h.grade(.80, True, c2, .1)}')
    r4 = SETS['Codex · 우리 A·B (Ca 미정 · Ga 음성 · 4 대 6)']
    j = run(table(r4, dict(Ag1=0, Si4=.1, Al3=.15, Mg2=1.25, Ta5=.8, Y3=.9, La3=1.0, Ga3=1.6, Nd3=1.5, Sb5=1.6), rest), r4)
    say(line('Codex 라벨에서도 — Mg 1.25', j) + ' → 라벨을 바꿔도 남는 결함')

    say('== P1-1 두 자리 대조의 한 묶음만 실패하면 열마다 다른 자리를 읽나')
    base = dict(Ag1=0.0, Mg2=0.05, Al3=0.15, Ca2=0.12, Ta5=.9, Y3=1.0, La3=1.1, Nd3=1.5, Sb5=1.6)
    half = {**base, 'Si4': {'Li': [-0.50, None], 'P': [0.50, 0.50]}}
    j = run(table(rev2, half, {k: 0.05 * i for i, k in enumerate(ids) if k not in rev2}), rev2)
    say(f'  Si 의 Li 자리 [−0.50, 실패] · P 자리 [0.50, 0.50] → 기준 (녹) ' + ' · '.join(f'{c} {v[0]}' for c, v in j['기준'].items()) + f' · 보류 {sum(r["등급"] == "보류" for r in j["등급"].values())} 줄')
    full = {**base, 'Si4': {'Li': [None, None], 'P': [0.50, 0.50]}}
    k = run(table(rev2, full, {k: 0.05 * i for i, k in enumerate(ids) if k not in rev2}), rev2)
    say(f'  그 자리를 통째로 비우면 기준 (녹) ' + ' · '.join(f'{c} {v[0]}' for c, v in k['기준'].items()) + f' · 보류 {sum(r["등급"] == "보류" for r in k["등급"].values())} 줄')

    say('== P0-4 되풀이 시험이 중앙값만 본다 — 나쁜 셀이 숨으면 등급이 틀리게 나가나')
    cells9 = [(k, c['site']) for k in judged(rev2) for c in ids[k]['cells'] if (c['site'], q[k]) in h.SAMPLED]
    say(f'  견주는 셀 {len(cells9)}: ' + ' · '.join(f'{k}@{s}' for k, s in cells9))
    true = dict(Ag1=0.0, Mg2=0.05, Si4=0.10, Al3=0.15, Ca2=0.20, Ta5=.9, Y3=1.0, La3=1.1, Nd3=1.2, Sb5=1.3)
    grid = {k: 0.02 * i for i, k in enumerate([k for k in ids if k not in rev2])}
    ref = run(table(rev2, true, grid), rev2)['등급']
    firm = ('녹는 쪽', '안 녹는 쪽')
    tally = Counter(); worst = Counter()
    for n in range(1, 4):
        for cs in itertools.combinations(cells9, n):
            for which in itertools.product(((0, 1.5), (1, 1.5), (0, -1.5), (1, -1.5)), repeat=n):
                v = table(rev2, true, grid)
                for (k, s), (b, x) in zip(cs, which): v[k][s][b] += x
                j = run(v, rev2)
                if '등급' not in j: tally[n, '멈춤 ' + j['멈춤']] += 1; continue
                bad = sum(j['등급'][k]['등급'] in firm and j['등급'][k]['등급'] != ref[k]['등급'] for k in grid)
                hold = sum(j['등급'][k]['등급'] == '보류' for k in grid)
                tally[n, '통과'] += 1; tally[n, '틀린 확정 등급이 난 경우'] += bad > 0; worst[n] = max(worst[n], bad); worst[n, 'h'] = max(worst[n, 'h'], hold)
    for n in range(1, 4):
        say(f'  한 묶음만 ±1.5 eV 어긋난 셀 {n} 개: 멈춤 {sum(v for (a, b), v in tally.items() if a == n and b.startswith("멈춤"))} · 통과 {tally[n, "통과"]} · 그 가운데 참값과 다른 확정 등급이 하나라도 난 것 {tally[n, "틀린 확정 등급이 난 경우"]} (한 번에 많아야 {worst[n]} 줄 / {len(grid)}) · 보류 많아야 {worst[n, "h"]} 줄')
    v = table(rev2, true, grid); v['Si4']['Li'] = [None, None]; j = run(v, rev2)
    say(f'  Si 의 Li 자리 (하나뿐인 Li 자리 4+ 셀) 를 비우면: 멈춤 {j.get("멈춤")} · G1 셀 {j["G1"]["셀"]} — 4+ Li 자리는 하나도 안 본 채 넘어간다')

    say('== P1-6 한 산화수 묶음의 동률이 다른 묶음의 후보까지 "확정 아님" 으로 만드나')
    tie = {**{k: 1.9 for k in ids}, 'Na1': 0.0, 'Zn2': 0.0, 'Ti4': 0.0, 'Nb5': 0.0}
    q3 = [k for k in ids if ids[k]['shortlist_ok'] and q[k] == 3 and k not in judged(rev2)][:6]
    j = run(table(rev2, true, {**tie, **{k: 0.0 for k in q3}, 'Na1': 0.0}), rev2)
    say(f'  멈춤 {j.get("멈춤")} · 후보 { {a: b for a, b in j.get("후보", {}).items()} } · 원소 {j.get("후보_원소_수")} · 확정 {j.get("후보_확정")}')
    return out


# ───────────────────────── 4 : 세 열 대 평균 · 최댓값 문턱 ─────────────────────────

def part_power():
    out = ['== P1-2 · P0-4 시험을 세 열에서 다 넘게 하는 값 대 agy 의 고침 (평균만 + 최대 차이 ≤ 0.25) — 가상 모형 (원소 오차 s · 묶음 잡음 b · 두 무리 간격 d · eV/M)']
    r = np.random.default_rng(20261222); n = 200_000
    cls = judged(rev2); good, poor = h.of(cls, G), h.of(cls, P); u = h.u_limit(len(good), len(poor))
    same, heavy = h.must_pairs(cls, m, q); at = {k: i for i, k in enumerate(good + poor)}; g, p = len(good), len(poor)

    def ok(X):
        A, B = X[:, :g, None], X[:, None, g:]
        res = (B < A).sum((1, 2)) + .5 * (B == A).sum((1, 2)) <= u
        for a, b in same + heavy: res &= X[:, at[a]] < X[:, at[b]]
        return res
    # 우리 식이 judge 와 같은가 — 200 번 대조
    X = r.normal(np.r_[np.zeros(g), np.full(p, .4)], .25, (200, g + p)); mine = ok(X)
    ref = [h.gate4(dict(zip(good + poor, x)), cls, m, q)['통과'] for x in X]
    out.append(f'  벡터로 쓴 시험 = gate4: {bool((mine == np.array(ref)).all())} (200 번)')
    out.append('  d / s / b        | 평균만 | 세 열 다 | 중앙값 ≤ 0.10 | 최대 ≤ 0.25 | 지금 규칙 (중앙값 · 세 열) | agy (중앙값 · 최대 · 평균)')
    for d, s, b in ((.5, .15, .05), (.5, .15, .08), (.3, .15, .08), (.3, .10, .10), (.25, .10, .12), (0., .25, .05), (0., .25, .08)):
        t = np.r_[np.zeros(g), np.full(p, d)] + r.normal(0, s, (n, g + p)); x, y = t + r.normal(0, b, t.shape), t + r.normal(0, b, t.shape)
        gap = np.abs(x - y); nine = np.c_[gap[:, [at[k] for k in ('Al3', 'Y3', 'La3', 'Nd3', 'Si4')]], np.abs(r.normal(0, b * 2 ** .5, (n, 4)))]
        mean, all3 = ok((x + y) / 2), None; all3 = mean & ok(x) & ok(y); med, top = np.median(nine, 1) <= .10, nine.max(1) <= .25
        out.append(f'  {d:.2f} / {s:.2f} / {b:.2f} | {mean.mean():.3f} | {all3.mean():.3f} | {med.mean():.3f} | {top.mean():.3f} | {(med & all3).mean():.3f} | {(med & top & mean).mean():.3f}')
    return out


# ───────────────────────── 5 · 6 : 우연 확률 (무리 지어 움직일 때) · 단순한 규칙 ─────────────────────────

def block_null(cls, blocks):
    good, poor = h.of(cls, G), h.of(cls, P); same, heavy = h.must_pairs(cls, m, q); u = h.u_limit(len(good), len(poor))
    names = good + poor; blk = [list(b) for b in blocks if all(x in names for x in b)]; left = [x for x in names if not any(x in b for b in blk)]
    units = [[x] for x in left] + blk; hit = tot = 0
    for perm in itertools.permutations(range(len(units))):
        v = {x: perm[i] for i, un in enumerate(units) for x in un}; tot += 1
        if any(not v[a] < v[b] for a, b in same + heavy): continue
        hit += sum(1. if v[b] < v[a] else .5 if v[a] == v[b] else 0. for a in good for b in poor) <= u
    return hit, tot, len(units)


def part_null(name):
    cls = SETS[name]; good, poor = h.of(cls, G), h.of(cls, P); same, heavy = h.must_pairs(cls, m, q); u = h.u_limit(len(good), len(poor))
    iid = h.gate_chance(good, poor, same + heavy, u)
    RE, Q5 = ('Y3', 'La3', 'Nd3'), ('Sb5', 'Ta5')
    row = [f'  {name}: {len(good)} 대 {len(poor)} · 원소마다 따로 {iid} = {float(iid):.4f}']
    for lab, bl in (('희토류 셋이 한 몸', (RE,)), ('+ 5+ 둘이 한 몸', (RE, Q5)), ('+ Mg · Ca 가 한 몸', (RE, Q5, ('Mg2', 'Ca2')))):
        if bl[-1] == ('Mg2', 'Ca2') and not all(x in good for x in bl[-1]): continue
        a, b, n = block_null(cls, bl); row.append(f'{lab} {a}/{b} = {a / b:.4f}')
    return [' · '.join(row)]


R6 = dict(Ag=1.15, Mg=.72, Si=.40, Al=.535, Ca=1.00, Y=.90, La=1.032, Nd=.983, Sb=.60, Ta=.64, Ga=.62, In=.80)      # Shannon 6 배위 (Å)
CHI = dict(Ag=1.93, Mg=1.31, Si=1.90, Al=1.61, Ca=1.00, Y=1.22, La=1.10, Nd=1.14, Sb=2.05, Ta=1.5, Ga=1.81, In=1.78)  # Pauling


def part_simple():
    out = ['== P0-1 (3) 구조도 에너지도 모르는 규칙이 시험을 넘는 비율']
    r = np.random.default_rng(11)
    for name, cls in SETS.items():
        if name.startswith('agy'): continue
        good, poor = h.of(cls, G), h.of(cls, P); names = good + poor; g = len(good); u = h.u_limit(g, len(poor))
        F = np.array([[q[k], h.atomic_number(m[k]), R6[m[k]], CHI[m[k]]] for k in names], float); F = (F - F.mean(0)) / F.std(0)
        X = r.normal(size=(200_000, 4)) @ F.T; at = {k: i for i, k in enumerate(names)}
        ok = (X[:, :g, None] > X[:, None, g:]).sum((1, 2)) <= u
        for a, b in sum(h.must_pairs(cls, m, q), []): ok &= X[:, at[a]] < X[:, at[b]]
        jc = judged(cls); f = lambda fn: (lambda z: f'{z["뒤집힌_짝"]:g}{"✓" if z["통과"] else "✗"}')(h.gate4({k: fn(k) for k in jc}, jc, m, q))
        cs = [c for c in np.arange(.001, .4, .001) if h.gate4({k: h.charge_gap(q[k]) + c * h.atomic_number(m[k]) for k in jc}, jc, m, q)['통과']]
        out.append(f'  {name}: (전하 · 원자번호 · 반지름 · 전기음성도) 를 무작위로 섞은 규칙 {ok.mean():.3f} · 전하 × 원자번호 {f(lambda k: q[k] * h.atomic_number(m[k]))} · 전하 × 반지름 {f(lambda k: q[k] * R6[m[k]])} · 자리 전하 차 + c·Z 가 넘는 c {min(cs):.3f}–{max(cs):.3f}')
    out.append(f'  원소 표 87 가지 × 두 방향 = 174 번 재면 우연히 넘는 기대 수 {174 * 49 / 2400:.2f} · agy 가 찾은 것 3 → 우연과 같은 수준 (열전도도가 특별한 것이 아니다)')
    out.append('  전하 × 원자번호 를 판정 코드에 넣으면 (배율이 답을 바꾼다 — 단위가 없는 값이라 폭 0.10 과 견줄 수 없다):')
    for name in ('개정 2 (5 대 5)', 'Codex · 우리 A·B (Ca 미정 · Ga 음성 · 4 대 6)'):
        for scale in (.001, .01, 1.):
            cls = SETS[name]; j = run(table(cls, {}, None) | {d['id']: {c['site']: [scale * q[d['id']] * h.atomic_number(m[d['id']])] * (2 if cls.get(d['id']) in (G, P) else 1) for c in d['cells']} for d in designs}, cls)
            out.append(f'    {name} · × {scale}: 멈춤 {j.get("멈춤")} · 후보 {j.get("후보")}')
    return out


# ───────────────────────── 7 : 라벨과 실험 조건의 섞임 · 경쟁상 수 · 안쪽 검사 ─────────────────────────

def fisher(a, b, c, d):
    n, r1, c1 = a + b + c + d, a + b, a + c; pr = lambda x: math.comb(r1, x) * math.comb(n - r1, c1 - x) / math.comb(n, c1)
    p0 = pr(a); return sum(pr(x) for x in range(max(0, c1 - (n - r1)), min(r1, c1) + 1) if pr(x) <= p0 * (1 + 1e-9))


def part_rest():
    out = ['== P0-1 (1) 라벨이 자리 · 같이 넣은 것과 섞여 있나 (라벨을 정한 논문의 조건 · label_samples.csv)']
    site = dict(Ag='Li', Al='Li', Ca='Li', Mg='Li', Si='P', Y='P', La='P', Nd='P', Sb='P', Ta='P', Ga='P')
    only = dict(Ag=1, Al=1, Ca=1, Mg=0, Si=0, Y=0, La=0, Nd=0, Sb=0, Ta=0, Ga=0)       # Li₆PS₅Cl 에 그 금속만
    for name in ('개정 2 (5 대 5)', 'Codex · 우리 A·B (Ca 미정 · Ga 음성 · 4 대 6)'):
        cls = SETS[name]; g, p = [m[k] for k in h.of(cls, G)], [m[k] for k in h.of(cls, P)]
        a, c = sum(site[x] == 'P' for x in p), sum(site[x] == 'P' for x in g)
        out.append(f'  {name}: P 자리 실험 — 거의 안 녹음 {a}/{len(p)} · 녹음 {c}/{len(g)} (정확 검정 {fisher(a, len(p) - a, c, len(g) - c):.4f}) · 금속만 넣은 실험 — 거의 안 녹음 {sum(only[x] for x in p)}/{len(p)} · 녹음 {sum(only[x] for x in g)}/{len(g)}')
    out.append('  Ga 는 Seol 2023 (P 자리 · Ga 만 · Cl 그대로 · 열처리 · x ≤ 0.075 에 불순물 봉우리 — Codex 가 출판사 본문에서 확인 · 그림은 아무도 못 봤다) 을 넣으면 "금속만" 이 1/6 이 된다')

    mf = json.loads((ROOT / 'db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json').read_text(encoding='utf-8'))
    al = {x['material_id']: x for v in mf['chemsys'].values() for x in v['docs']}
    w = [x for x in al.values() if x['energy_above_hull'] <= .10 and not x['deprecated']]
    el = lambda f: set(re.findall('[A-Z][a-z]?', f)); per = Counter(e for x in w for e in el(x['formula_pretty']) - {'Li', 'S'})
    M58 = sorted(set(m.values())); have = [e for e in M58 if e in per]
    out += ['== P0-3 (3) 경쟁상이 몇이나 되나 — 우리가 이미 받은 Li · S · M 껍질 (12-16 · MP 2026.09.28)',
            f'  상 {len(al)} · 창 0.10 eV/원자 안 {len(w)} · 원자 100 개 이상 {sum(x["nsites"] >= 100 for x in w)} (가장 큰 것 {max(x["nsites"] for x in w)}) · 가장 많은 것 {Counter(x["formula_pretty"] for x in w).most_common(2)}',
            f'  지도 원소 {len(M58)} 가운데 {len(have)} 가 여기 있고 원소마다 평균 {sum(per[e] for e in have) / len(have):.0f} 상 → 58 원소면 Li · S · M 만으로도 ≈ {sum(per[e] for e in have) / len(have) * len(M58):.0f} (P · Cl 이 든 상은 아직 안 셌다) — 카드의 "1,500 안팎" 은 모자란다']
    hull = (ROOT / 'db/properties/lpscl_li2s_hull_layer0_2026_09_11.json').read_text(encoding='utf-8')
    out += ['== P0-3 (1) 창 안에 있는 Li₆PS₅Cl 을 LP 가 고르나',
            f'  mp-985592 의 MP 값 82.9 meV/원자 (창 안): {"82.9 meV/atom" in hull} · UMA 로도 분해상보다 48.2 meV/원자 위: {"48.2" in hull} — 분해상보다 높은 상은 선형계획의 답에 들어갈 수 없다 (GW 재현 lp.txt 세 줄째부터) → 빼도 안 빼도 값이 같다']

    built = h.build(h.read_json(h.S6), h.read_json(h.OXI)); out.append('== P1-7 안쪽 검사 check() 가 통과시키는 것')
    def tryit(name, fc=None, fd=None):
        c, d = copy.deepcopy(card), copy.deepcopy(D)
        if fc: fc(c)
        if fd: fd(d)
        try:
            with contextlib.redirect_stderr(io.StringIO()): r = h.check(c, d, built); res = f'어긋남 {len(r)} 건'
        except (Exception, SystemExit) as e: res = f'죽는다 ({type(e).__name__})'
        out.append(f'  {name}: {res}')
    ct = lambda c, i: next(x for x in c[h.MACHINE]['controls'] if x['id'] == i)
    tryit('원본')
    tryit('목록 파일의 입력 해시를 지어냄', fd=lambda d: d.__setitem__('inputs', {'x': '0' * 64}))
    tryit('목록 파일의 호스트 셀을 지움', fd=lambda d: d.pop('host_cell'))
    tryit('목록 파일의 MP 판을 바꿈', fd=lambda d: d.__setitem__('mp_database_version', '1999'))
    tryit('카드에 결과를 봤다고 적음', lambda c: c.__setitem__('results_seen', True))
    tryit('카드를 인용 가능으로 바꿈', lambda c: c.__setitem__('citable', True))
    tryit('본문 §4 를 통째로 지움', lambda c: [c.pop(k) for k in list(c) if k.startswith('4_')])
    tryit('인용문을 한 글자로', lambda c: ct(c, 'Ag1').__setitem__('quote', '0'))
    tryit('단상 최대를 참/거짓 값으로 (True > 0.10)', lambda c: ct(c, 'Ag1').__setitem__('x_single_max', True))
    tryit('근거 목록의 꼴이 틀림', lambda c: ct(c, 'Ga3').__setitem__('also', ['글']))
    tryit('대조의 이름이 없음', lambda c: ct(c, 'Ag1').pop('id'))
    return out


def part_breakers():
    """어떤 원소의 실험이 있으면 단순한 규칙이 시험에서 떨어지나 — 라벨 하나를 더 넣어 본다 (Codex · 우리 A·B 라벨 위에)."""
    base = SETS['Codex · 우리 A·B (Ca 미정 · Ga 음성 · 4 대 6)']; out = ['== 단순한 규칙 둘을 떨어뜨리는 라벨 — 하나만 더 있다면 (4 대 6 위에)']
    grid = np.arange(0, 1.001, .002)

    def simple(cls):
        jc = judged(cls); f = lambda fn: h.gate4({k: fn(k) for k in jc}, jc, m, q)['통과']
        return f(lambda k: q[k] * h.atomic_number(m[k])), any(f(lambda k, c=c: h.charge_gap(q[k]) + c * h.atomic_number(m[k])) for c in grid)
    out.append(f'  지금 라벨에서: 전하 × 원자번호 {"넘는다" if simple(base)[0] else "떨어진다"} · 자리 전하 차 + c·Z (c 0–1) {"넘는 c 가 있다" if simple(base)[1] else "넘는 c 가 없다"}')
    for lab, name in ((G, '녹음'), (P, '거의 안 녹음')):
        both, one = [], []
        for d in designs:
            if base.get(d['id']) in (G, P) or not d['shortlist_ok'] and base.get(d['id']) is None: continue
            a, b = simple({**base, d['id']: lab}); (both if not a and not b else one if not a or not b else []).append(d['id'])
        out.append(f'  "{name}" 이면 둘 다 떨어뜨리는 것 {len(both)}: {" ".join(both)}'); out.append(f'    하나만 떨어뜨리는 것 {len(one)}: {" ".join(one)}')
    a, b = simple({**base, 'Sn4': G, 'Zr4': P}); out.append(f'  agy 가 권한 짝 (Sn⁴⁺ 녹음 + Zr⁴⁺ 거의 안 녹음): 전하 × 원자번호 {"넘는다" if a else "떨어진다"} · 자리 전하 차 + c·Z {"넘는 c 가 있다" if b else "없다"} — 그러나 Sn 은 두 논문 (Kang 2023 원문 0.075 / 0.10 · Hwang 2024 요약 0.10 / 0.15) 다 "미정" 이다')
    return out


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex:
        a, b, c, d, e = (ex.submit(f) for f in (part_code, part_power, part_simple, part_rest, part_breakers))
        nul = [ex.submit(part_null, n) for n in SETS if not n.startswith('agy')]
        for x in (a, b): print('\n'.join(x.result()))
        print('== P0-1 (2) 우연히 넘을 확률 — 비슷한 원소가 한 몸으로 움직일 때')
        for x in nul: print('\n'.join(x.result()))
        for x in (c, e, d): print('\n'.join(x.result()))
