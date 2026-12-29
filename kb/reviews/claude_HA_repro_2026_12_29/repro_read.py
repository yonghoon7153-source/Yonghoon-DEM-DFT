"""도구의 판독 (read_out) 을 다른 식 · 다른 코드로 다시 셈해 견준다 (개정 1 판).
수는 대조표 4 절 (개정 1 의 글) 과 카드에서 다시 옮겨 적었다. 도구의 함수는 가짜 기록을 만들 때만 쓴다.
python repro_read.py <벌 수> [씨앗] [저장소]"""
import json, math, os, sys, random
import numpy as np
from scipy.optimize import least_squares, brentq
from scipy.integrate import quad
TREE = sys.argv[3] if len(sys.argv) > 3 else os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
sys.path.insert(0, TREE + '/tools/doping')
kB, h = 8.617333262e-5, 4.135667696e-3                      # eV/K · eV/THz
GPa = 160.21766                                             # 1 eV/Å³ = 160.2 GPa
CHARGE = dict(Zn=2, Al=3, Ga=3, In=3, Y=3, La=3, Ge=4)
T2 = (723, 823)
KAM = {0: 0.199, 723: 0.1465, 823: 0.1370}                  # 개정 1 ㄱ 의 표
HOT = {723: -0.0659, 823: -0.0954}
g_ = {723: 0.0599, 823: 0.1087}
G_ = {723: 0.12, 823: 0.22}
ENDS = {2: {723: (-.21, .46), 823: (-.33, .43)}, 3: {723: (-.09, .46), 823: (-.16, .46)}, 4: {723: (.02, .47), 823: (-.01, .50)}}      # ㄷ 의 표
PAIR = {723: -0.46, 823: -0.58}                             # ㅊ


def Fsum(freqs, T, floor):
    """파수 점마다의 진동수 → 자유에너지 (한 칸). 첫 점이 Γ (병진 셋이 빠져 있다)."""
    def one(nu):
        e = h * max(nu, floor)
        return e / 2 if T == 0 else kB * T * math.log(2 * math.sinh(e / (2 * kB * T)))
    n3 = len(freqs[1])
    assert len(freqs[0]) == n3 - 3 and all(len(x) == n3 for x in freqs[1:])
    tot = sum(one(x) for q in freqs for x in q)
    fill = [sum(one(x) for x in sorted(q)[:3]) for q in freqs[1:]]
    return (tot + sum(fill) / len(fill)) / len(freqs)


def zero_pressure(V1, P1, V2, P2, E1):
    """같은 배치의 두 부피 · 압력 → 압력 0 인 부피의 에너지 (B' = 4 의 Birch–Murnaghan 을 최소제곱으로 맞추고, 에너지는 압력을 적분해 낸다)."""
    def P(V, V0, B):
        f = 0.5 * ((V0 / V) ** (2 / 3) - 1)
        return 3 * B * f * (1 + 2 * f) ** 2.5                # B' = 4 이면 뒤의 항이 없다
    s = least_squares(lambda p: [P(V1, p[0] * V1, p[1] * 30) - P1, P(V2, p[0] * V1, p[1] * 30) - P2], [1 + P1 / 27, 0.9], xtol=1e-15, ftol=1e-15, gtol=1e-15)
    V0, B = s.x[0] * V1, s.x[1] * 30
    return E1 - quad(lambda v: P(v, V0, B), V1, V0, epsabs=1e-12)[0] / GPa      # E(V0) = E(V1) − ∫ P dV (V1 → V0)


class Mine:
    def __init__(s, uma, dft, li2s, dense, floor=0.5):
        s.u, s.d, s.li2s, s.dense, s.floor = uma, dft, li2s, dense, floor
        V, E = np.array([(dft[f'LiCl/p{i}']['V'], dft[f'LiCl/p{i}']['E']) for i in range(7)]).T
        c = np.polyfit(V ** (-2 / 3), E - E.mean(), 3)
        r = [x.real for x in np.roots(np.polyder(c)) if abs(x.imag) < 1e-12 and np.polyval(np.polyder(c, 2), x.real) > 0]
        s.licl = float(np.polyval(c, r[0]) + E.mean())
        s.cF = {}

    def chosen(s, c):
        return min((s.d[f'{c}/x{i}'] for i in (0, 1, 2) if f'{c}/x{i}' in s.d), key=lambda r: r['E'])

    def Ecell(s, c):
        r, w = s.chosen(c), s.d.get(c + '/w0')
        e = zero_pressure(r['V'], r['P'], w['V'], w['P'], r['E']) if w else r['E'] - (r['P'] ** 2 * r['V'] / 2 / GPa) * (1 / 21.7 + 1 / 32.5) / 2
        return e + (s.d[f'{c}/kd']['E'] - r['E'] if s.dense and c != 'beta' else 0)

    def Fcell(s, c, T):
        t = f'{c}/v0' if c in ('Li2S', 'beta', 'LiCl') else f"{c}/v{s.chosen(c)['src']}"
        if (t, T) not in s.cF:
            s.cF[t, T] = Fsum(s.u[t]['freq_THz'], T, s.floor)
        return s.cF[t, T]

    def gauge(s):
        o = {}
        eb, e7, eh = s.Ecell('beta') / 4, s.Ecell('Li7') / 4, s.Ecell('host') / 4
        for T in (0, 723, 823):
            fb, f7, fs = s.Fcell('beta', T) / 4, s.Fcell('Li7', T) / 4, s.Fcell('Li2S', T) / 4      # 한 칸에 화학식 넷
            o['X', T] = (e7 + f7) - (eb + fb) - 2 * (s.li2s + fs)
            o['V', T] = f7 - fb - 2 * fs
        for T in T2:
            o['shift', T] = 2 * (KAM[T] - o['X', T])
            fb, fh, fs, fl = (s.Fcell(c, T) / 4 for c in ('beta', 'host', 'Li2S', 'LiCl'))
            raw = [(eb + fb + HOT[T]) + (s.li2s + fs) + (s.licl + fl) - (eh + fh + a * T / 823) for a in (-0.06, -0.34)]
            o['raw', T] = raw
            o['eps', T] = [x - (KAM[T] - o['X', T]) / 2 for x in raw]      # 작은 쪽 · 큰 쪽
            o['E', T] = max(0.25, max(o['eps', T]) + 0.05)
        o['addW'] = 2 * max(0, -0.15 - min(o['eps', 823]))
        o['cond'] = any(min(o['eps', T]) < g_[T] / 2 for T in T2)
        o['both'] = max(abs(o['shift', T]) for T in T2) > 0.40
        o['stop'] = (max(abs(o['shift', T]) for T in T2) > 0.60) + (abs(o['V', 823] - o['V', 0] + 0.062) > 0.10)
        return o

    def low(s, c, kinds):
        e = []
        for t, r in s.u.items():
            a, b = t.split('/')
            if a == c and b[0] in kinds:
                e += [q['E'] for q in r['q']] if 'q' in r else [r['E']] if r['state'] == 'ok' else []
        return min(e)

    def add9(s, m):
        P, L = m + '_P', m + '_Li'
        base = s.low(P, 'rh') - s.low(L, 'rh')
        d = [s.low(P, k) - s.low(L, k) - base for k in (('xy', 'XY') if m in ('Zn', 'Ge') else ('xy',))]
        return max(0, max(abs(x) for x in d) - 0.10)

    def part(s, name):
        t, _, i = name.partition('#')
        r = s.u[t]
        return r if not i else r['q'][int(i)]

    def size_one(s, c):
        """416 원자 셀 하나씩 — 넘어가지 않은 첫 것."""
        L = 10.055095635733188
        for i in range(3):
            b = s.u.get(f'{c}/b{i}')
            if b is None:
                return None
            hst = s.u[b['src']]
            small = s.part(hst['src'])
            want = [np.asarray(small['pos'])] + [np.asarray(hst['pos']) + L * np.array([x, y, z]) for x in (0, 1) for y in (0, 1) for z in (0, 1) if x + y + z]
            d = np.asarray(b['pos']) - np.vstack(want)
            d -= 2 * L * np.round(d / (2 * L))
            d -= np.median(d, axis=0)
            assert hst['moved'] <= 1.0
            if np.sqrt((d ** 2).sum(1)).max() <= 1.0 and b['state'] == 'ok':
                pv = lambda P, V: P ** 2 * V / 2 / GPa * (1 / 21.7 + 1 / 32.5) / 2
                V = L ** 3
                return b['E'] - pv(b['P'], 8 * V) - 7 * (hst['E'] - pv(hst['P'], V)) - (small['E'] - pv(small['P'], V))
        return None

    def metal(s, m):
        g, q = s.gauge(), CHARGE[m]
        P, L = m + '_P', m + '_Li'
        D0 = s.Ecell(P) + s.Ecell('beta') / 4 - s.Ecell(L) - 4 * s.li2s
        a, b = s.size_one(P), s.size_one(L)
        z = None if a is None or b is None else a - b
        D = D0 + (z if z is not None and abs(z) > 0.10 else 0)
        a9 = s.add9(m) if m in ('Zn', 'Ge', 'Al', 'La') else max(s.add9('Al'), s.add9('La'))
        W = 0.26814 + g['addW'] + a9
        o = dict(D0=D0, size=z, W=W, at={}, edge=9.0)
        says = [[], []]
        for T in T2:
            v = s.Fcell(P, T) + s.Fcell('beta', T) / 4 - s.Fcell(L, T) - s.Fcell('Li2S', T)      # Li2S 넷 = 한 칸
            E, G = g['E', T], G_[T]
            for i, c in enumerate(ENDS[q][T]):
                DT = D + v + c + HOT[T]
                Ds = DT + g['shift', T]
                for x in ([Ds, DT] if g['both'] else [Ds]):
                    says[i].append([x > W + E, x > W, x < -(W + G), x < -(W + 4 * E)])
                    o['edge'] = min([o['edge']] + [abs(x - y) for y in (W + E, W, -(W + G), -(W + 4 * E))])
                o['at'][T, i] = (DT, Ds)
        pick = lambda a: 1 if a[0] else 2 if a[1] else 5 if a[3] else 4 if a[2] else 3
        o['ends'] = [pick(np.all(x, axis=0)) for x in says]
        o['line'] = pick(np.all(says[0] + says[1], axis=0))
        return o


def world(t, inp, seed):
    """가짜 세계 하나 — 에너지 · 압력 · 탄성률 · 진동수 · 크기 · 섞임을 아무렇게나."""
    g = random.Random(seed)
    cells = ['Li7', 'host', 'beta'] + [c for m in t.Q for c in t.pair(m)]
    sc = g.choice([0.4, 0.9, 1.6])
    ex = {c: g.uniform(-sc, sc) for c in cells}
    ex['Li7'], ex['host'], ex['beta'] = 4 * g.uniform(-0.1, 0.45), 4 * g.uniform(-0.5, 0.3), g.uniform(-0.3, 0.3)
    big = g.random() < 0.5
    P = {c: g.uniform(-2.7, 3.5) if big and g.random() < 0.35 else g.uniform(-1.9, 1.9) for c in cells}
    B = {c: g.uniform(20.5, 34) for c in cells}
    few = lambda s, two=False: {c: (g.uniform(-s, s), g.uniform(-s, s)) if two and c[:2] in ('Zn', 'Ge') else g.uniform(-s, s) for c in cells[3:] if g.random() < 0.6}
    fr = {c: (g.uniform(4.2, 5.6), g.randrange(0, 5), g.choice([-0.3, 0.2, 0.7, 1.4])) for c in cells + ['Li2S', 'LiCl']}
    dl = {c: {f'{k}{i}': g.uniform(-0.3, 0.0) for k in 'hyY' for w in range(2) for i in range(100 * w, 100 * w + 48)} | {f'{k}{i}': g.uniform(0, 0.6) for k in 'rxX' for i in range(48)} for c in cells}
    jump = [f'{c}/b{i}' for c in cells[3:] for i in range(3) if g.random() < 0.2] + [f'{c}/t{k:02d}' for c in cells[3:] for k in range(96) if g.random() < 0.3]
    return t._World(inp, ex, P=P, B=B, dk={c: g.uniform(-0.03, 0.03) for c in cells} if g.random() < 0.5 else {}, size=few(0.25), swap=few(0.25, True), delta=dl, freq=fr, jump=jump)


if __name__ == '__main__':
    import metal_site as t
    inp = {k: json.load(open(f'{TREE}/db/inputs/cascade_metal_site_2026_12_29/{k}.json', encoding='utf-8')) for k in ('starts', 'cells')}
    if 'cells' in inp['starts'] and isinstance(inp['starts'].get('cells'), dict) and 'Li7' in inp['starts']['cells']:
        inp['starts'] = inp['starts']['cells']
    cells = ['Li7', 'host', 'beta'] + [c for m in t.Q for c in t.pair(m)]
    allow = ['gauge', 'cap_all', 'cap_A', '6', '10', 'same_line', '4n', '1:Li7', '1:host'] + [f'4:{c}' for c in cells] + [f'W:{m}' for m in t.Q]
    rules = dict(gens=2, hop_moves=30, allow=allow)
    inp['rules'] = rules
    n, s0 = int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 0
    worst, lines, seen = {}, {}, dict(dense=0, both=0, cond=0, step=0, stop=0, addW=0, size_none=0, hold=0, ctl=0, ends=0, edge=0)
    up = lambda k, v: worst.__setitem__(k, max(worst.get(k, 0.0), abs(v)))
    for k in range(s0, s0 + n):
        run, kind, what, *_ = t._simulate(world(t, inp, k), rules, limit=40000)
        assert kind == 'END', (k, kind, what)
        out = t.read_out(run, inp)
        # ⑤ 를 따로 — 눈금의 두 셀과 Zn · Ge · La
        kd = lambda c: run.dft[c + '/kd']['E'] - min(run.dft[f'{c}/x{i}']['E'] for i in (0, 1, 2) if f'{c}/x{i}' in run.dft)
        dense = max([abs(kd('Li7') / 4 * 2), abs(kd('Li7') / 8 - kd('host') / 4)] + [abs(kd(m + '_P') - kd(m + '_Li')) for m in ('Zn', 'Ge', 'La')]) > 0.02
        assert out['dense_k'] == dense, (k, 'dense')
        me, me2 = Mine(run.uma, run.dft, run.li2s, dense), Mine(run.uma, run.dft, run.li2s, dense, 1.0)
        g, G = me.gauge(), out['gauge']
        for T in (0, 723, 823):
            up('X', g['X', T] - G['X_eV_per_fu'][T])
        for T in T2:
            up('shift', g['shift', T] - G['shift'][T])
            up('eps', min(g['eps', T]) - G['eps_host'][T]['lo']); up('eps', max(g['eps', T]) - G['eps_host'][T]['hi'])
            up('eps', min(g['raw', T]) - G['eps_host'][T]['raw'][0]); up('eps', max(g['raw', T]) - G['eps_host'][T]['raw'][1])
            up('E', g['E', T] - G['E'][T])
        up('dvib', g['V', 823] - g['V', 0] - G['dvib_0_823']); up('addW', g['addW'] - G['add_W'])
        assert g['cond'] == G['needs_host'] and g['both'] == G['both_needed'] and g['stop'] == len(G['stop']), (k, 'gauge flags')
        assert len(out['metals']) == 7
        rec = {}
        for m, r in out['metals'].items():
            a, a2 = me.metal(m), me2.metal(m)
            rec[m] = a
            up('D0', a['D0'] - r['D0']); up('W', a['W'] - r['W'])
            assert (a['size'] is None) == (r['size'] is None), (k, m, 'size')
            if a['size'] is not None:
                up('size', a['size'] - r['size'])
            for T in T2:
                for i in (0, 1):
                    up('D_T', a['at'][T, i][0] - r['at'][T]['D_T'][i]); up('D*', a['at'][T, i][1] - r['at'][T]['D_star'][i])
                    # 항등식: D* + 4ε* = D_T + 4ε_raw
                    up('identity', (a['at'][T, i][1] + 4 * g['eps', T][0]) - (a['at'][T, i][0] + 4 * g['raw', T][0]))
            said = t.metal(run, m, dense=dense)
            near = min(a['edge'], a2['edge']) < 2e-4
            seen['edge'] += near
            ok = all(x['ok'] for x in r['checks']['search'].values())
            hold = not ok or a2['line'] != a['line']
            if not near:
                assert a['line'] == said['line'] and a['ends'] == said['line_by_end'], (k, m, a['line'], said['line'], a['ends'], said['line_by_end'])
                assert bool(r['hold']) == hold, (k, m, 'hold', r['hold'], hold)
            lines[said['line']] = lines.get(said['line'], 0) + 1
            seen['size_none'] += a['size'] is None; seen['hold'] += hold; seen['ends'] += a['ends'][0] != a['ends'][1]
        # ⑩ 을 따로
        z, y = rec['Zn'], rec['Ge']
        d = min((z['at'][T, 0][1] - ENDS[2][T][0]) - (y['at'][T, 0][1] - ENDS[4][T][0]) + PAIR[T] for T in T2)
        bad = (z['line'] in (4, 5)) + (y['line'] in (1, 2)) + (d < 0.30) + sum(bool(out['metals'][m]['hold']) for m in ('Zn', 'Ge'))
        if min(z['edge'], y['edge'], abs(d - 0.30)) > 2e-4:
            assert bad == len(out['controls']), (k, 'controls', bad, out['controls'])
        for w, v in (('dense', dense), ('both', g['both']), ('cond', g['cond']), ('step', sum(x.endswith('/w0') for x in run.dft)), ('stop', g['stop'] > 0), ('addW', g['addW'] > 0), ('ctl', bad > 0)):
            seen[w] += int(v)
    print(f'세계 {n} · 금속 {7 * n} · 줄마다 {dict(sorted(lines.items()))} · 가본 갈래 {seen}')
    print('가장 큰 차 (eV): ' + ' · '.join(f'{k} {v:.1e}' for k, v in worst.items()))
