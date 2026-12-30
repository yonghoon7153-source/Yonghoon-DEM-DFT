#!/usr/bin/env python3
"""b2o3_o_check.py 의 시험 — 장난감 퍼텐셜 · 가짜 pw.x 출력 위에서 처음부터 끝까지 돌리고, 틀린 것을 넣어 멈추는지 본다.

  python3 tools/doping/b2o3_o_check.py --selftest      (또는 이 파일을 바로)

장난감 세계: 원자마다 자기 자리로 당기는 용수철 + 산소가 앉은 꼭짓점마다의 에너지. 'UMA' 와 'DFT' 는 용수철의 세기 · 자리 · 꼭짓점 에너지가 조금씩 다르다 — 그래서 답 (가장 낮은 것 · 두 꼴의 차) 을 따로 셈할 수 있다.
⛔ 못 하는 것: 진짜 UMA · QE 의 값 · 속도 · 메모리 · 수렴은 못 본다.
도구를 63 곳에서 일부러 깨 보고, 시험이 못 잡던 열 곳의 시험을 더했다 (2026-12-31 · 결과 전). 남은 한 곳 (다른 입력으로 돈 앞데우기를 받는 것) 은 metal_site.judge 가 입력이 다르면 늘 끊긴 것으로 돌려줘서 일어나지 않는다.
"""
import contextlib
import io
import itertools
import json
import os
import re
import shutil
import sys
import tempfile
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import b2o3_o_check as X  # noqa: E402

M = X.M


class World:
    """장난감 세계 하나. e_b = B 꼭짓점의 산소가 P 꼭짓점보다 높은 만큼 (UMA) · gap = DFT 에서 더해지는 만큼."""

    def __init__(self, inp, e_b=0.2, gap=0.05, seed=1, stiff=1.25, shift=0.04):
        r = np.random.default_rng(seed)
        J = inp['june']
        self.cell, self.known, self.door = np.asarray(J['cell'], float), inp['known'], inp['door']
        self.x0 = np.asarray(J['pos'], float)
        self.own = X.owners(J['sym'], J['pos'], J['cell'])
        self.el = J['sym']
        n = len(self.x0)
        self.eps = {a: float(r.uniform(0, 0.6)) + (e_b if self.el[w[0]] == 'B' else 0.0) for a, w in self.own.items() if w}
        self.eps_d = {a: e + float(r.uniform(-0.03, 0.03)) + (gap if self.el[self.own[a][0]] == 'B' else 0.0) for a, e in self.eps.items()}
        self.k, self.kd = 3.0, 3.0 * stiff
        d = r.normal(size=(n, 3))
        self.shift = shift * d / np.linalg.norm(d, axis=1)[:, None]
        self.calls = 0

    def ref(self, sym):
        x = self.x0.copy()
        for a, w in self.own.items():
            if w:
                c, v, _ = w
                x[a] = self.x0[c] + v / np.linalg.norm(v) * X.BOND[self.el[c], sym[a]]
        return x

    def energy(self, sym, pos, cell, dft=False):
        """→ (에너지, 힘)"""
        pos = np.asarray(pos, float)
        if np.abs(np.asarray(cell, float) - self.cell).max() > 1e-3:             # 6월 셀이 아니다 — 문 앞 확인이거나 지난 이완
            if len(sym) == len(self.door['sym']) and np.abs(pos - np.asarray(self.door['pos'])).max() < 1e-3:
                return self.door['E'], np.zeros_like(pos)
            r = min((np.asarray(k['pos']) for k in self.known if len(k['sym']) == len(sym)), key=lambda q: np.abs(q - pos).max(), default=pos)
            return -100.0 + 0.5 * 5.0 * ((pos - r) ** 2).sum(), -5.0 * (pos - r)
        k = self.kd if dft else self.k
        d = X.mic(pos - self.ref(sym), self.cell) - (self.shift if dft else 0.0)      # 이웃 칸에 적힌 원자도 같은 자리로 본다
        e = sum((self.eps_d if dft else self.eps).get(a, 9.0) for a, s in enumerate(sym) if s == 'O')
        return -500.0 + e + 0.5 * k * (d ** 2).sum(), -k * d

    def uma(self):
        from ase.calculators.calculator import Calculator, all_changes
        W = self

        class _U(Calculator):
            implemented_properties = ['energy', 'forces', 'stress']

            def calculate(self, atoms=None, properties=('energy',), system_changes=all_changes):
                super().calculate(atoms, properties, system_changes)
                W.calls += 1
                e, f = W.energy(atoms.get_chemical_symbols(), atoms.get_positions(), atoms.cell.array)
                self.results = dict(energy=float(e), forces=f, stress=np.zeros(6))
        return _U()

    def best(self, k, dft=False, uma_pick=True):
        """B 에 산소 k 개인 꼴에서 UMA 가 가장 낮은 것 → (꼭짓점, 에너지)"""
        b = [a for a, w in self.own.items() if w and self.el[w[0]] == 'B']
        p = [a for a, w in self.own.items() if w and self.el[w[0]] == 'P']
        t = min((u + v for u in itertools.combinations(b, k) for v in itertools.combinations(p, 3 - k)), key=lambda t: sum(self.eps[a] for a in t))
        return t, sum((self.eps_d if dft else self.eps)[a] for a in t)


def fake_out(world, text, md5, P=0.5, **bad):
    """우리 입력 → 장난감 DFT 의 에너지와 힘이 든 pw.x 꼴의 출력."""
    sym, pos, cell = M.read_in(text)
    e, f = world.energy(sym, pos, cell, dft=True) if len(sym) > 9 else (-300.0, np.zeros((len(sym), 3)))
    warm = 'electron_maxstep = 15\n' in text                       # 앞데우기 — 열다섯 번에서 덜 풀린 채 끊긴다
    acc = bad.pop('acc', 0.3 if warm else 1e-5)
    o = M._fake_pw(text, e, P, md5, **dict(bad, **(dict(noconv=1) if warm else {}))).replace('beta= 0.30\n', f'beta= 0.30\n     estimated scf accuracy    <  {acc:14.8f} Ry\n')
    f = f / M.RY_EV * M.BOHR_A
    return re.sub(r'^     atom\s+(\d+) type  1   force = .*$', lambda m: f'     atom {int(m.group(1)):4d} type  1   force = ' + ' '.join(f'{v:14.8f}' for v in f[int(m.group(1)) - 1]), o, flags=re.M)


@contextlib.contextmanager
def small():
    """시험에서만 — 고르는 수와 어닐의 길이를 줄인다."""
    old = {k: getattr(X, k) for k in ('N_RELAX', 'N_ANNEAL', 'N_RELAX2', 'N_ANNEAL2', 'ANNEAL', 'N_SCAN')}
    X.N_RELAX, X.N_ANNEAL, X.N_RELAX2, X.N_ANNEAL2 = {0: 5, 1: 2, 2: 2, 3: 4}, {0: 3, 1: 1, 2: 1, 3: 3}, {0: 3, 3: 3}, {0: 1, 3: 1}
    X.ANNEAL, X.N_SCAN = dict(X.ANNEAL, heat=0.01, hold=0.02, quench=0.01), 3000
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(X, k, v)


def play(R, world, stop=lambda run: False, tamper=None, limit=400):
    """러너처럼 — 다음 할 일을 물어 하나씩 한다 → (마지막 next_step, 한 일의 이름들)"""
    log, calc = [], world.uma()
    md5 = {e: x['md5'] for e, x in M.read_json(os.path.join(R, 'run.json'))['pp'].items()}
    for _ in range(limit):
        run = X.load_run(R)
        X.sweep(R, run)
        kind, what, st = X.next_step(run)
        if kind in ('STOP', 'END') or stop(run):
            return (kind, what, st), log
        if kind == 'UMA':
            for t in what:
                r = X.uma_work(X.job_of(run, t), calc)
                M.add_line(os.path.join(R, 'uma.jsonl'), r)
                M.add_line(os.path.join(R, 'cost.jsonl'), dict(stage=st, what=t, s=1.0))
                log.append(t)
        else:
            d = X.prep(R, what)
            text = open(os.path.join(d, 'x.in'), encoding='utf-8').read()
            s_, x_, c_ = M.read_in(text)
            if "startingpot = 'file'" in text:                       # 읽을 전하 = 끝까지 간 바로 앞 것 (그 단일점의 앞데우기거나 앞 단일점) 을 새 좌표로 옮긴 것이어야 한다
                T_, n_ = what.split('/')
                now = seen_rho(d, s_, x_, c_)
                assert min(np.abs(now - own_part(z, len(now))).max() for z in (f'{what} warm', f'{T_}/{int(n_) - 1}')) < 1e-7, what
            o = fake_out(world, text, [md5[e] for e in dict.fromkeys(s_)], **((tamper or {}).get(what, {}) if 'only' not in (tamper or {}) or tamper['only'] in text else {}))
            open(os.path.join(d, 'x.out'), 'w', encoding='utf-8').write(o)
            warm = 'electron_maxstep = 15\n' in text and 'Error' not in o
            fake_save(d, s_, x_, c_, f'{what} warm' if warm else what if 'convergence NOT' not in o and 'JOB DONE' in o else what + ' 안 됨')
            log.append((what, X.done(R, what)))
    raise AssertionError('끝나지 않는다')


Z_EL = dict(Li=3, S=6, Cl=7, P=5, B=3, O=6)


def fake_upf(e):
    """전자 수와 원자 전하만 있는 가짜 유사퍼텐셜 — 원자 전하는 가우스 꼴이라 푸리에 계수를 손으로 안다: z·exp(−G²/4)."""
    r = np.arange(241) * 0.05
    f = Z_EL[e] * 4 / np.sqrt(np.pi) * r ** 2 * np.exp(-r ** 2)
    w = lambda x: ' '.join(f'{v:.12e}' for v in x)
    return (f'<UPF version="2.0.1">\n<PP_HEADER element="{e}" z_valence="{Z_EL[e]:.2f}"/>\n<PP_MESH>\n<PP_R type="real" size="241">\n{w(r)}\n</PP_R>\n<PP_RAB type="real">\n{w(0 * r + 0.05)}\n</PP_RAB>\n</PP_MESH>\n'
            f'<PP_RHOATOM type="real">\n{w(f)}\n</PP_RHOATOM>\n</UPF>\n')


def by_hand(sym, pos, cell, mill):
    """fake_upf 의 원자들을 놓은 전하 — 식으로 바로 센다 (도구의 셈을 쓰지 않는다)."""
    a = np.asarray(cell, float) / M.BOHR_A
    G = mill @ (2 * np.pi * np.linalg.inv(a).T)
    z = np.array([Z_EL[s] for s in sym])
    return np.exp(-(G ** 2).sum(1) / 4) * (np.exp(-1j * G @ (np.asarray(pos, float) / M.BOHR_A).T) @ z) / abs(np.linalg.det(a))


def own_part(name, n):
    """그 단일점만의 전하 (원자를 따라 움직이지 않는 몫) — 이름으로 정해지는 난수."""
    import zlib
    r = np.random.default_rng(zlib.crc32(name.encode()))
    x = 1e-4 * (r.normal(size=n) + 1j * r.normal(size=n))
    x[0] = 0
    return x


def mills(n=160):
    r = np.random.default_rng(4)
    x = np.unique(np.c_[r.integers(-3, 4, 4 * n), r.integers(-3, 4, 4 * n), r.integers(-30, 31, 4 * n)], axis=0)
    x = x[(x != 0).any(1)]
    return np.r_[[[0, 0, 0]], r.permutation(x)[:n]].astype('<i4')


def fake_save(d, sym, pos, cell, name):
    """끝까지 간 pw.x 가 남기는 것 — 전하 (진짜와 같은 기록 넷) 와 파동함수."""
    sv = os.path.join(d, 'tmp', 'x.save')
    os.makedirs(sv, exist_ok=True)
    m = mills()
    rho = by_hand(sym, pos, cell, m) + own_part(name, len(m))
    b = 2 * np.pi * np.linalg.inv(np.asarray(cell, float) / M.BOHR_A).T
    with open(os.path.join(sv, 'charge-density.dat'), 'wb') as fh:
        for x in (np.array([0, len(m), 1], '<i4'), b.astype('<f8'), m, rho.astype('<c16')):
            x = x.tobytes()
            fh.write(len(x).to_bytes(4, 'little') + x + len(x).to_bytes(4, 'little'))
    open(os.path.join(sv, 'wfc1.dat'), 'w').write(name)


def seen_rho(d, sym, pos, cell):
    """시작할 때 읽게 될 전하에서 원자의 몫을 뺀 것 → 어느 단일점의 것인지 견줄 수 있다."""
    raw = open(os.path.join(d, 'tmp', 'x.save', 'charge-density.dat'), 'rb').read()
    m = mills()
    return np.frombuffer(raw[-4 - 16 * len(m):-4], '<c16') - by_hand(sym, pos, cell, m)


def fake_pp(d, P):
    """전자 수만 맞는 가짜 유사퍼텐셜 여섯 → 도구가 아는 지문을 바꿔 끼운다."""
    import hashlib
    out = {}
    os.makedirs(d, exist_ok=True)
    for e, (f, _) in P.items():
        b = fake_upf(e).encode()
        open(os.path.join(d, f), 'wb').write(b)
        out[e] = (f, hashlib.sha256(b).hexdigest())
    return out


def selftest():
    t0, bad, n = time.time(), [], [0]

    def t(name, ok, more=''):
        n[0] += 1
        if not ok:
            bad.append(name)
        print(f"  {'⭕' if ok else '⛔'} {name}" + (f' — {more}' if more and not ok else ''), flush=True)

    def stops(name, fn, word):
        try:
            fn()
            t(name, False, '안 멈췄다')
        except X.Stop as e:
            t(name, word in str(e), str(e)[:200])
    J = X.june()
    sym, pos, cell = J['sym'], np.asarray(J['pos'], float), np.asarray(J['cell'], float)

    # ── 구조
    c = X.corners(sym, pos, cell)
    P = X.placements(sym, pos, cell, (0, 1, 2, 3))
    nb = [sum(dict(c)[a] == 'B' for a in p) for p in P]
    t('6월 구조: 산소 셋이 P 에 · 꼭짓점 38 (B 여섯)', X.family(sym, pos, cell) == 'P' and len(c) == 38 and sum(e == 'B' for _, e in c) == 6)
    t('놓는 방법 8,436 = 4,960 + 2,976 + 480 + 20', [nb.count(k) for k in range(4)] == [4960, 2976, 480, 20])
    t('일부 꼴만 세도 차례가 같다', X.placements(sym, pos, cell, (3,)) == [p for p, k in zip(P, nb) if k == 3])
    s, x = X.place(sym, pos, cell, ())
    t('모두 S 로 되돌린 틀에는 산소가 없고 다른 원자는 그대로다', s.count('O') == 0 and s.count('S') == 44 and [i for i in range(len(s)) if np.linalg.norm(x[i] - pos[i]) > 1e-9] == [i for i, e in enumerate(sym) if e == 'O'])
    P2 = X.placements(s, x, cell, (0, 1, 2, 3))
    q = [P2[0], P2[5000], P2[8000], P2[-1]]
    f = [X.place(s, x, cell, p) for p in (P2[0], next(p for p in P2 if sum(dict(X.corners(s, x, cell))[a] == 'B' for a in p) == 1), next(p for p in P2 if all(dict(X.corners(s, x, cell))[a] == 'B' for a in p)))]
    t('놓은 뒤의 꼴: P · 섞임 · B', [X.family(a, b, cell) for a, b in f] == ['P', 'M', 'B'])
    t('놓아도 조성이 같고 산소의 결합 길이가 정한 값이다', all(sorted(a) == sorted(sym) for a, _ in f) and all(abs(np.linalg.norm(w[1]) - X.BOND[f[2][0][w[0]], 'O']) < 1e-9 for a, w in X.owners(*f[2], cell).items() if f[2][0][a] == 'O'))
    s1, x1 = X.place(sym, pos, cell, X.placements(sym, pos, cell, (3,))[0])
    w0, o0 = X.owners(sym, pos, cell), [i for i, e in enumerate(sym) if e == 'O']
    t('산소가 이미 있는 구조에 바로 놓아도 산소는 셋이고, 옛 산소 자리는 S 의 결합 길이다', sorted(s1) == sorted(sym) and X.family(s1, x1, cell) == 'B' and all(s1[i] == 'S' and abs(np.linalg.norm(X.mic(x1[i] - x1[w0[i][0]], cell)) - X.BOND['P', 'S']) < 1e-9 for i in o0))
    t('다른 산소 자리에는 없던 충돌이 없다', min(M.closest(M.atoms(*X.place(s, x, cell, p), cell)) for p in q) > 1.3)
    y = pos.copy()
    o = sym.index('O')
    y[o] = pos[sym.index('Li')] + [0, 0, 1.9]
    t('떨어져 나온 산소가 있으면 섞인 꼴로 센다', X.family(sym, y, cell) == 'M')
    a, b = f[2]
    c0, oi = X.owners(a, b, cell)[P2[-1][0]] if P2[-1][0] in X.owners(a, b, cell) else None, [i for i, e in enumerate(a) if e == 'O'][0]
    z = np.array(b)
    k = a.index('P')
    z[k] = z[oi] + X.owners(a, b, cell)[oi][1] / np.linalg.norm(X.owners(a, b, cell)[oi][1]) * 1.6
    t('B 와 P 에 함께 붙은 (다리) 산소가 있으면 섞인 꼴로 센다', X.family(a, z, cell) == 'M' and c0 is not False)
    t('같은 구조로 보는 폭: 0.004 eV 는 하나 · 0.02 eV 는 둘', len(X.distinct([dict(E=0.0), dict(E=0.004), dict(E=0.02)], 5)) == 2 and X.distinct([dict(E=0.0), dict(E=0.02)], 5, [dict(E=0.001)]) == [dict(E=0.02)])

    # ── 지름길 이완
    inp = dict(june=J, known=X.known(), door=M.door_of(X.REPO), rules=dict(allow=[]))
    W = World(inp, stiff=1.4, shift=0.05)
    calc = W.uma()

    def walk(world, x, **k):
        D = []
        for i in range(9):
            e, f_ = world.energy(sym, x, cell, dft=True)
            D.append(dict(pos=np.asarray(x).tolist(), E=e, F=f_.tolist()))
            g = X.shortcut(world.uma(), sym, cell, D, **k)
            if g['state'] == 'done':
                return D, g
            x = g['pos']
        return D, g
    D, g = walk(W, W.ref(sym))
    low = W.energy(sym, W.ref(sym) + W.shift, cell, dft=True)[0]
    t('지름길: 셋 안에 남은 양이 문턱 아래로 간다', g['state'] == 'done' and len(D) <= 3 and abs(min(d['E'] for d in D) - g['pred'] - low) < 0.01, f"{len(D)} 번 · 남은 {g['pred']:.4f}")
    t('지름길: 첫 어림이 진짜 내려갈 양과 같은 크기다 (뻣뻣함이 1.4 배 다르면 1.4 배)', abs(X.shortcut(calc, sym, cell, D[:1], tol=9)['pred'] / (D[0]['E'] - low) - 1.4) < 0.1)
    one = X.shortcut(calc, sym, cell, D[:2], tol=1e-9)
    t('지름길: 둘째 단일점에서 곡률의 차를 배운다 (어림이 진짜 남은 양에 맞는다)', abs(one['pred'] - (min(d['E'] for d in D[:2]) - low)) < 0.3 * (min(d['E'] for d in D[:2]) - low) + 1e-4, f"{one['pred']:.5f} · {min(d['E'] for d in D[:2]) - low:.5f}")
    far = World(inp, shift=0.9)
    e, f_ = far.energy(sym, far.ref(sym), cell, dft=True)
    g = X.shortcut(far.uma(), sym, cell, [dict(pos=far.ref(sym).tolist(), E=e, F=f_.tolist())])
    t('지름길: 멀면 갈 수 있는 거리에서 멈추고 다시 단일점을 부른다', g['state'] == 'edge' and 0.4 < g['move'] < 0.75, str(g['state']) + f" {g['move']:.2f}")
    bad2 = [dict(pos=W.ref(sym).tolist(), E=0.0, F=(0 * W.shift).tolist()), dict(pos=(W.ref(sym) + 10 * W.shift).tolist(), E=5.0, F=(-W.kd * 10 * W.shift).tolist())]
    g = X.shortcut(calc, sym, cell, bad2)
    t('지름길: 마지막 걸음이 더 높으면 낮은 쪽에서 다시 시작한다', g['base'] == 0 and g['state'] == 'done')
    mid = World(inp, shift=0.3)
    r0, u0 = mid.ref(sym), mid.shift / 0.3
    two = [dict(pos=x_.tolist(), E=e_, F=mid.energy(sym, x_, cell, dft=True)[1].tolist()) for x_, e_ in ((r0, 0.0), (r0 + 0.1 * u0, 1.0))]
    a1, a2 = X.shortcut(mid.uma(), sym, cell, two[:1]), X.shortcut(mid.uma(), sym, cell, two)
    t('지름길: 마지막 걸음이 더 높으면 그 걸음의 반에서 끊는다', a1['state'] == 'step' and a1['move'] > 0.29 and a2['base'] == 0 and a2['state'] == 'edge' and a2['move'] < 0.25, f"{a1['state']} {a1['move']:.3f} · {a2['state']} {a2['move']:.3f}")
    left_ = X.shortcut(calc, sym, cell, D[:1], tol=9)['pred']
    t('지름길: 남은 양이 문턱보다 크면 끝났다고 하지 않는다 (문턱의 세 배 · 문턱 아래)', X.shortcut(calc, sym, cell, D[:1], tol=left_ / 3)['state'] == 'step' and X.shortcut(calc, sym, cell, D[:1], tol=1.01 * left_)['state'] == 'done')

    # ── 고르기 (기록만 지어 넣는다)
    al = {k_: dict(task=k_, state='ok', fam=f_, E=e_) for k_, f_, e_ in (('a1/3.0', 'B', -0.90), ('a1/3.1', 'B', -1.00), ('a1/3.2', 'B', -0.95), ('a1/0.0', 'P', 0.30))}
    T_ = X.targets(X.Run(dict(al, j=dict(E=0.0)), {}, inp, {}))
    t('대상: B 꼴에서는 가장 낮은 것이 첫째다', [(z, r_ and r_['task']) for z, r_ in T_][:2] == [('J', None), ('B1', 'a1/3.1')] and dict(T_).get('B2', dict(task='a1/3.2'))['task'] == 'a1/3.2', str([(z, r_ and r_['task']) for z, r_ in T_]))

    # ── 말하는 규칙
    v = lambda D, dv=(0, 0), left=0.0: X.verdict(0.0, D, dv, left)[:2]
    t('차이 0.09 는 비김 · 0.11 은 섞일 수 있음 · 0.25 는 낮다', v(0.09)[0] == 'tie' and v(-0.11) == ('warm', 'B') and v(0.11) == ('warm', 'P') and v(-0.25) == ('low', 'B') and v(0.25) == ('low', 'P'))
    t('부피의 몫이나 남은 양으로 말이 바뀌면 약한 말을 한다', v(-0.12, (0.03, 0.02))[0] == 'tie' and v(-0.22, (0.0, 0.0), 0.02)[0] == 'warm' and v(-0.30, (0.01, 0.0), 0.02)[0] == 'low')
    t('셈에 따라 부호가 바뀌면 비김이다', v(-0.3, (0.7, 0.6))[0] == 'tie')
    t('문장에 산소 하나당의 값과 온도가 들어 있다', '0.040 eV' in X.SAY['warm'].format(w='B', d=0.12, o=0.04, L=0.1, T=823, k=X.KT) and '823 K' in X.SAY['low'].format(w='B', d=0.3, o=0.1, L=0.1, T=823, k=X.KT))

    # ── 입력 · 원장
    pp = {e: f_ for e, (f_, _) in X.PP.items()}
    q1, q2, q3, q4, q5 = (X.qe_in(sym, pos, cell, pp, w) for w in ('first', 'next', 'soft', 'nextl', 'warm'))
    t('입력: 12월과 같은 설정', all(z in q1 for z in ('ecutwfc = 52.0', 'ecutrho = 520.0', "smearing = 'gaussian'", 'degauss = 0.01', 'nosym = .true.', "mixing_mode = 'local-TF'", 'mixing_beta = 0.2', 'conv_thr = 1.0e-08', '  3 3 1 0 0 0', 'tprnfor = .true.', 'tstress = .true.', "calculation = 'scf'")))
    t('입력: 이어서 하는 것만 앞의 전하를 읽는다 · 빠른 길은 60 번에서 끊는다', all("startingpot = 'file'" in z for z in (q2, q4)) and 'startingpot' not in q1 + q3 + q5 and 'mixing_beta = 0.1' in q3 and 'electron_maxstep = 60' in q2 and "'plain'" in q2
      and all('electron_maxstep = 200' in z for z in (q1, q3, q4)) and all('conv_thr = 1.0e-08' in z and 'tprnfor' in z for z in (q1, q2, q3, q4)))
    t('입력: 앞데우기는 열다섯 번에서 끊는 것만 다르다', q5 == q1.replace('electron_maxstep = 200', 'electron_maxstep = 15'))

    # ── 전하 옮기기
    with tempfile.TemporaryDirectory() as td:
        fl = {}
        for e in X.COMP:
            fl[e] = os.path.join(td, e + '.UPF')
            open(fl[e], 'w').write(fake_upf(e))
        r_ = os.path.join(td, 'flat.UPF')
        open(r_, 'w').write(''.join(f"<{k_}>{' '.join(map(str, v_))}</{k_}>" for k_, v_ in (('PP_R', range(14)), ('PP_RAB', [1] * 14), ('PP_RHOATOM', [3] * 14))))
        z = X.upf_rho(r_)
        t('유사퍼텐셜의 원자 전하: 10 bohr 까지 · 심프슨 무게 1 4 2 … 4 1', z[0].tolist() == list(range(11)) and np.allclose(z[1], [1, 4, 2, 4, 2, 4, 2, 4, 2, 4, 1]), str(z[1]))
        m = mills()
        a_ = cell / M.BOHR_A
        got = X.atoms_rho(m, 2 * np.pi * np.linalg.inv(a_).T, abs(np.linalg.det(a_)), sym, pos @ np.linalg.inv(cell), fl)
        t('원자 전하의 합이 손으로 센 식과 같다', np.abs(got - by_hand(sym, pos, cell, m)).max() < 1e-7, f'{np.abs(got - by_hand(sym, pos, cell, m)).max():.1e}')
        x1 = pos + np.random.default_rng(8).normal(0, 0.1, pos.shape)
        f_ = os.path.join(td, 'tmp', 'x.save', 'charge-density.dat')
        fake_save(td, sym, pos, cell, 'a')
        b0 = open(f_, 'rb').read()
        X.carry(f_, sym, cell, pos, x1, fl, 596)
        t('전하를 옮기면 원자의 몫만 새 자리로 가고 나머지는 그대로다', np.abs(seen_rho(td, sym, x1, cell) - own_part('a', len(m))).max() < 1e-7 and np.abs(seen_rho(td, sym, pos, cell) - own_part('a', len(m))).max() > 1e-4 and len(open(f_, 'rb').read()) == len(b0))

        def bad_rho(name, word, raw, c_=cell, n_el=596):
            open(f_, 'wb').write(raw)
            try:
                X.carry(f_, sym, c_, pos, x1, fl, n_el)
                t(name, False, '안 걸렸다')
            except ValueError as e:
                t(name, word in str(e) and open(f_, 'rb').read() == raw, str(e))
        bad_rho('⛔음성: 잘린 전하 파일은 안 건드린다', '기록의 길이', b0[:-40])
        bad_rho('⛔음성: 다른 셀의 전하는 안 건드린다', '역격자', b0, cell * 1.01)
        bad_rho('⛔음성: 전자 수가 다르면 안 건드린다', '전자 수', b0, cell, 600)
        bad_rho('⛔음성: 아는 꼴이 아니면 안 건드린다', '기록의 수', b0[:20])
    t('입력: 유사퍼텐셜 여섯이 원소마다 하나씩', all(q1.count('  ' + e + ' ' + f'{X.MASS[e]:.4f} ' + pp[e]) == 1 for e in X.COMP) and 'ntyp = 6' in q1)
    with tempfile.TemporaryDirectory() as td:
        os.makedirs(os.path.join(td, 'db/governance'))
        os.makedirs(os.path.join(td, 'db/properties'))
        open(os.path.join(td, X.CARD), 'w').write('{}\n')
        h = M.sha_file(os.path.join(td, X.CARD))

        def led(**k):
            d = dict(dict(id=X.RULE, status='active', decision_state='active', card_sha256=h, machine=json.loads(json.dumps(X.machine()))), **k)
            json.dump(dict(decisions=[d]), open(os.path.join(td, 'db/governance/decisions.json'), 'w'))
            return X.ledger_ok(td)[0]
        t('원장: 비준된 것이면 연다', led())
        t('⛔음성: 비준 전 · 카드가 바뀜 · 수가 다름 · 다른 이름이면 안 연다', not any((led(decision_state='proposed'), led(status='proposed'), led(card_sha256='0' * 64), led(machine=dict(X.machine(), cap_gpu_h=100)), led(id='x'))))

        # ── 처음부터 끝까지
        ip = os.path.join(td, 'inp')
        X.make(ip)
        X.check(ip)
        t('입력 폴더를 저장소에서 다시 만들면 같다', True)
        old, X.PP = X.PP, fake_pp(os.path.join(td, 'pp'), X.PP)
        try:
            with small():
                W = World(X.load_inp(ip), e_b=0.05, gap=-0.05)
                R = os.path.join(td, 'run')
                t('실행 폴더를 만든다', '만들었다' in X.init(ip, R, os.path.join(td, 'pp')) and M.read_json(os.path.join(R, 'run.json'))['n_el'] == 596)
                md = {e: z['md5'] for e, z in M.read_json(os.path.join(R, 'run.json'))['pp'].items()}

                def probing(broken=False, **k):
                    """시작 전 확인 — 가짜 pw.x 두 번 → (말, run.json 의 carry)"""
                    for n_ in (0, 1):
                        d = X.probe(R, n_)
                        s_, x_, c_ = M.read_in(open(os.path.join(d, 'x.in')).read())
                        if n_:
                            now.append(np.abs(seen_rho(d, s_, x_, c_) - own_part('p', len(mills()))).max())
                        open(os.path.join(d, 'x.out'), 'w').write(fake_out(W, open(os.path.join(d, 'x.in')).read(), [md['Li'], md['S']], **(k if n_ else {})))
                        fake_save(d, s_, x_, c_, 'p')
                        if broken:
                            open(os.path.join(d, 'tmp/x.save/charge-density.dat'), 'ab').write(b'xx')
                    return X.probe(R, 2), M.read_json(os.path.join(R, 'run.json'))['carry']
                now = []
                w_ = probing(acc=0.02)
                t('⛔음성: 옮긴 전하에서 시작한 첫 오차가 크면 옮기기를 안 쓴다', w_[1] is False and '첫 오차 0.02 Ry' in w_[0], str(w_))
                w_ = probing(broken=True)
                t('⛔음성: 모르는 꼴의 전하 파일이면 옮기기를 안 쓴다 (계산은 한다)', w_[1] is False and '기록의 길이' in w_[0], str(w_))
                stops('⛔음성: 시작 전 확인의 둘째 pw.x 가 끊기면 멈춘다', lambda: probing(error=1), 'pw.x 확인')
                d = X.probe(R, 0)
                open(os.path.join(d, 'x.out'), 'w').write(fake_out(W, open(os.path.join(d, 'x.in')).read(), [md['Li'], md['S']], error=1))
                stops('⛔음성: 첫째가 끊기면 둘째를 준비하지 않는다', lambda: X.probe(R, 1), 'QE 오류')
                stops('⛔음성: 첫째가 끊긴 채로 끝을 보면 그 까닭을 말한다', lambda: X.probe(R, 2), 'QE 오류')
                now = []
                w_ = probing()
                t('시작 전 확인: 움직인 원자를 따라 전하가 옮겨지고, 그것을 쓰기로 적는다', w_[1] is True and '옮기기 확인 지남' in w_[0] and now[0] < 1e-7, str((w_, now)))
                t('같은 입력이면 이어서 한다', '이어서' in X.init(ip, R, os.path.join(td, 'pp')))
                (kind, what, _), log = play(R, W, stop=lambda run: len(run.dft) >= 2)
                u = [z for z in log if isinstance(z, str)]
                cnt = lambda p: sum(z.startswith(p) for z in u)
                t('차례: 6월 구조 → 틀 → 훑기 → 이완 → 어닐 → 되돌림', u[0] == 'j' and [z for z in dict.fromkeys(re.split(r'[/.]', z)[0] for z in u) if z not in ('c',)][:9] == ['j', 'h1', 's1', 'r1', 'a1', 'h2', 'h3', 's2', 's3'], str(u[:30]))
                t('과제 수: 지난 이완 9 · 틀 3 · 이완 13 + 6 · 어닐 8 + 2', (cnt('c/'), cnt('h'), cnt('r1/'), cnt('r2/'), cnt('a1/'), cnt('a2/')) == (9, 3, 13, 6, 8, 2), str((cnt('c/'), cnt('h'), cnt('r1/'), cnt('r2/'), cnt('a1/'), cnt('a2/'))))
                run = X.load_run(R)
                ref = sum(W.eps[a] for a, e in enumerate(sym) if e == 'O')
                for k, f_ in ((0, 'P'), (3, 'B')):
                    t(f'찾기: {f_} 꼴에서 가장 낮은 것이 따로 센 답과 같다', abs((X.low(run, f_)['E'] - run.uma['j']['E']) - (W.best(k)[1] - ref)) < 2e-3, f"{X.low(run, f_)['E'] - run.uma['j']['E']:.4f} · {W.best(k)[1] - ref:.4f}")
                txt = X.status(R)
                t('화면에 에너지가 없다', not re.search(r'-\d{3}\.\d', txt) and '④ DFT' in txt and '[진행] J' in txt, txt)
                (kind, what, _), log = play(R, W)
                t('끝까지 간다', kind == 'END', str(what))
                run = X.load_run(R)
                T = [z for z, _ in X.targets(run)]
                t('대상: 6월 구조가 처음 · B 꼴이 다음', T[:2] == ['J', 'B1'], str(T))
                t('6월 구조의 첫 단일점은 6월에 DFT 로 이완한 좌표 그대로다 (UMA 로 다시 이완한 것이 아니다)', np.abs(np.asarray(X.geometry(run, 'J', 0)[1]) - pos).max() < 1e-7 and np.abs(np.asarray(run.uma['j']['pos']) - pos).max() > 1e-3 and np.abs(np.asarray(run.sps('J')[0]['pos']) - pos).max() < 1e-7)
                h_ = {z: X.job_of(run, z) for z in ('h1', 'h2', 'h3')}
                t('훑기의 틀은 산소가 없는 구조에서 이완한다', all(z['sym'].count('O') == 0 and z['sym'].count('S') == 44 and z['do'] == 'relax' for z in h_.values()) and all(abs(np.linalg.norm(w_[1]) - X.BOND[h_['h1']['sym'][w_[0]], 'S']) < 1e-6 for i, w_ in X.owners(h_['h1']['sym'], h_['h1']['pos'], cell).items() if w_ and i in [k_ for k_, e in enumerate(run.uma['j']['sym']) if e == 'O']))
                ev, s_ = {z: X.value(run, z) for z in T}, {z: run.sps(z) for z in T}
                t('값은 가장 낮은 단일점에서 남은 양의 어림을 뺀 것이다', all(abs(ev[z]['E'] - (min(q_['E'] for q_ in s_[z]) - run.uma[f'g/{z}.{len(s_[z]) - 1}']['pred'])) < 1e-9 and ev[z]['left'] >= 0 for z in T) and abs(ev['J']['E'] - W.energy(sym, W.ref(sym) + W.shift, cell, dft=True)[0]) < 0.01, str({z: v_['E'] for z, v_ in ev.items()}))
                t('대상마다 단일점이 여덟 번 안에 끝난다 · 앞의 전하에서 잇는다', all(1 <= len(run.sps(z)) <= X.N_MAX and all(s_['way'] == 'next' for s_ in run.sps(z)) for z in T) and [z['job'] for z in M.jsonl(os.path.join(R, 'warm.jsonl'))] == [f'{z}/0' for z in T], str(M.jsonl(os.path.join(R, 'warm.jsonl'))))
                t('끝난 대상의 파동함수와 전하는 지운다', not any(os.path.exists(os.path.join(R, 'dft', z, f_)) for z in T for f_ in ('tmp', 'last.save', 'last.json')))
                r = X.read_out(run)
                eD = lambda t_: sum(W.eps_d[a] for a in t_)
                val = {z: eD([a for a, e in enumerate(run.sps(z)[0]['sym']) if e == 'O']) for z in T}
                want = min(v_ for z, v_ in val.items() if z[0] == 'B') - min(v_ for z, v_ in val.items() if z[0] in 'JP')
                t('두 꼴의 차가 따로 센 답과 같다', abs(r['D']['E'] - want) < 0.03, f"{r['D']['E']} · {want:.4f}")
                t('지름길의 어림을 지난 이완 아홉과 견준 표가 있다', len(r['shortcut']['rows']) == 9 and r['shortcut']['rms'] > 0)
                t('판독이 말 하나를 낸다', r['text'].startswith('6월 구조의 셀에서') and r['D']['key'] in X.SAY)
                # 묶어서 다시 읽기
                raw = os.path.join(td, 'raw')
                nu, nd = X.export(R, raw)
                os.makedirs(os.path.join(td, 'back'))
                run2 = X.unpack(raw, ip, os.path.join(td, 'back', 'run')) if os.makedirs(os.path.join(td, 'back', 'run')) is None else None
                X.recheck(run2, raw)
                t('올린 묶음에서 다시 읽어도 같은 답이다', X.read_out(run2)['D'] == r['D'] and nd == len(run.dft))

                # ── 멈춰야 하는 때
                def branch(name, keep):
                    q_ = os.path.join(td, name)
                    shutil.copytree(R, q_)
                    for f_ in ('uma.jsonl', 'dft.jsonl', 'cost.jsonl'):
                        L = [z for z in open(os.path.join(R, f_), encoding='utf-8').read().split('\n') if z and keep(f_, json.loads(z))]
                        open(os.path.join(q_, f_), 'w', encoding='utf-8').write('\n'.join(L) + '\n' if L else '')
                    shutil.rmtree(os.path.join(q_, 'dft'), ignore_errors=True)
                    os.remove(os.path.join(q_, 'warm.jsonl'))
                    return q_
                pre = lambda f_, z: f_ != 'dft.jsonl' and not (f_ == 'uma.jsonl' and z['task'].startswith('g/'))      # DFT 를 시작하기 바로 앞
                q_ = branch('scf', pre)
                (kind, what, _), log = play(q_, W, tamper={'J/0': dict(noconv=1)})
                b_ = M.jsonl(os.path.join(q_, 'bad.jsonl'))
                t('⛔음성: SCF 가 안 되면 더 천천히 한 번 더, 그래도 안 되면 멈춘다', kind == 'STOP' and 'SCF' in what and [z['way'] for z in b_] == ['next', 'nextl', 'first', 'soft'], str((what, b_)))
                q_ = branch('cold', pre)
                (kind, what, _), log = play(q_, W, tamper={'only': 'electron_maxstep = 15\n', 'J/0': dict(acc=5.0)}, stop=lambda run: 'J/0' in run.dft)
                run3 = X.load_run(q_)
                t('앞데우기가 거친 앞부분을 못 지났으면 12월의 길로 끝까지 푼다', run3.dft['J/0']['way'] == 'first' and [z['way'] for z in run3.bad] == ['warm'] and not M.jsonl(os.path.join(q_, 'warm.jsonl')), str(run3.bad))
                q_ = branch('cut', pre)
                d = X.prep(q_, 'J/0')
                s_ = open(os.path.join(d, 'x.in'), encoding='utf-8').read()
                o_ = fake_out(W, s_, [md[e] for e in dict.fromkeys(M.read_in(s_)[0])])
                open(os.path.join(d, 'x.out'), 'w').write(o_[:o_.index('     convergence NOT')] + '     Error in routine cdiaghg (1):\n     problems computing cholesky\n')
                fake_save(d, *M.read_in(s_), 'J/0 warm')
                w_ = X.done(q_, 'J/0')
                t('⛔음성: 앞데우기가 도중에 끊기면 앞데우기를 마친 것으로 치지 않는다', 'electron_maxstep = 15' in s_ and not M.jsonl(os.path.join(q_, 'warm.jsonl')) and [z['kind'] for z in M.jsonl(os.path.join(q_, 'bad.jsonl'))] == ['crash'] and '다시 한다' in w_, w_)
                q_ = branch('crash', pre)
                (kind, what, _), log = play(q_, W, tamper={'J/0': dict(error=1)})
                t('⛔음성: 네 번 끊기면 멈춘다', kind == 'STOP' and '4 번 끊겼다' in what and len(M.jsonl(os.path.join(q_, 'bad.jsonl'))) == 4, str(what))
                q_ = branch('next', pre)
                (kind, what, _), log = play(q_, W, tamper={'only': "mixing_mode = 'plain'", 'J/0': dict(noconv=1), 'B1/1': dict(noconv=1)})
                run3 = X.load_run(q_)
                w_ = [s_['way'] for z in X.targets(run3) for s_ in run3.sps(z[0])]
                t('빠른 섞기가 한 번 안 되면 12월의 섞기로 물러나고, 그 뒤로는 빠른 길을 안 쓴다', kind == 'END' and set(w_) == {'nextl'} and len(run3.bad) == 1 and run3.bad[0]['way'] == 'next', str((w_, run3.bad)))
                q_ = branch('lost', pre)
                play(q_, W, stop=lambda run: 'g/J.0' in run.uma)
                os.remove(os.path.join(q_, 'dft', 'J', 'last.json'))
                (kind, what, _), log = play(q_, W, stop=lambda run: 'J/1' in run.dft)
                t('이어받을 전하가 없어졌으면 앞데우기부터 다시 한다', [z['job'] for z in M.jsonl(os.path.join(q_, 'warm.jsonl'))] == ['J/0', 'J/1'] and X.load_run(q_).sps('J')[1]['way'] == 'next' and not X.load_run(q_).bad, str((M.jsonl(os.path.join(q_, 'warm.jsonl')), [(z['job'], z['way']) for z in X.load_run(q_).dft.values()], kind, what)))
                q_ = branch('still', pre)
                J_ = M.read_json(os.path.join(q_, 'run.json'))
                M.write_json(os.path.join(q_, 'run.json'), dict(J_, carry=False))
                try:
                    play(q_, W, stop=lambda run: 'J/1' in run.dft)
                    t('전하 옮기기를 안 쓰기로 했으면 옮기지 않는다', False, '옮겼다')
                except AssertionError as e:
                    t('전하 옮기기를 안 쓰기로 했으면 옮기지 않는다', str(e) == 'J/1', str(e))
                q_ = branch('next2', pre)
                (kind, what, _), log = play(q_, W, tamper={'only': "startingpot = 'file'", 'J/1': dict(noconv=1), 'B1/1': dict(noconv=1)})
                run3 = X.load_run(q_)
                t('이어서 하는 길이 둘 다 안 되면 원자 전하에서 다시 해 끝까지 간다', kind == 'END' and run3.sps('J')[1]['way'] == 'first' and [z['way'] for z in run3.bad][:2] == ['next', 'nextl'], str(run3.bad))
                for name, k, word in (('판이 다름', dict(version='7.2'), '판 7.2'), ('GPU 가 아님', dict(cpu=1), 'GPU False'), ('유사퍼텐셜이 다름', dict(pp=1), 'PP 지문'), ('좌표가 다름', dict(shift=1), '좌표나 축'), ('부분 점유', dict(ts=-0.01), '부분 점유')):
                    q_ = branch('b' + str(len(name)) + word[:2].replace(' ', ''), pre)
                    stops(f'⛔음성: {name} — 멈춘다', lambda: play(q_, W, tamper={'J/0': k}), word)
                q_ = branch('cap', pre)
                M.add_line(os.path.join(q_, 'cost.jsonl'), dict(stage='1', what='x', s=48 * 3600))
                t('⛔음성: 상한에 닿으면 새로 시작하지 않고 멈춘다', X.next_step(X.load_run(q_))[0] == 'STOP' and '상한 48 시간' in X.next_step(X.load_run(q_))[1] and X.left_s(X.load_run(q_)) == 0)
                q2_ = branch('cap2', pre)
                M.add_line(os.path.join(q2_, 'cost.jsonl'), dict(stage='1', what='x', s=47.9 * 3600 - 600 - sum(z['s'] for z in M.jsonl(os.path.join(q2_, 'cost.jsonl')))))
                play(q2_, W, stop=lambda run: bool(M.jsonl(os.path.join(q2_, 'warm.jsonl'))))
                d = X.prep(q2_, 'J/0')
                s_ = open(os.path.join(d, 'x.in'), encoding='utf-8').read()
                open(os.path.join(d, 'x.out'), 'w').write(fake_out(W, s_, [md[e] for e in dict.fromkeys(M.read_in(s_)[0])]))
                fake_save(d, *M.read_in(s_), 'J/0')
                open(os.path.join(d, 'T0'), 'w').write(f'{time.time() - 700:.0f}\n')
                w_ = X.done(q2_, 'J/0')
                t('단일점이 끝나면서 상한에 닿아도 그 값은 적고, 까닭은 상한이라고 말한다', 'J/0 끝' in w_ and '상한 48 시간' in X.next_step(X.load_run(q2_))[1], w_)
                run4 = X.load_run(q_)
                run4.allow = {'cap'}
                t('상한을 지나가기로 정했으면 이어 간다', X.next_step(run4)[0] == 'DFT' and X.left_s(run4) > 1e8)
                q_ = branch('nob', lambda f_, z: pre(f_, z) and not (f_ == 'uma.jsonl' and re.match(r'(a2|r2|s2|s3|h2|h3)', z['task'])))
                L = [json.loads(z) for z in open(os.path.join(q_, 'uma.jsonl'), encoding='utf-8').read().split('\n') if z]
                open(os.path.join(q_, 'uma.jsonl'), 'w', encoding='utf-8').write(''.join(json.dumps(dict(z, fam='M') if z.get('fam') == 'B' else z, ensure_ascii=False) + '\n' for z in L))
                z = X.next_step(X.load_run(q_))
                t('⛔음성: 산소가 B 에 다 붙은 구조가 하나도 안 남으면 멈춘다', z[0] in ('STOP', 'UMA') and (z[0] == 'STOP' or not any(k_.startswith('h') for k_ in z[1])), str(z)[:120])
                q_ = branch('edit', pre)
                d = X.prep(q_, 'J/0')
                s_ = open(os.path.join(d, 'x.in'), encoding='utf-8').read()
                open(os.path.join(d, 'x.in'), 'w', encoding='utf-8').write(s_.replace('ecutwfc = 52.0', 'ecutwfc = 40.0'))
                open(os.path.join(d, 'x.out'), 'w').write('x')
                stops('⛔음성: 입력을 손으로 고친 단일점은 적지 않는다', lambda: X.done(q_, 'J/0'), '입력이 지금 규칙으로')
                stops('⛔음성: 지금 차례가 아닌 잡은 준비하지 않는다', lambda: X.prep(branch('turn', pre), 'B1/0'), '지금 돌 잡은 B1/0 가 아니다')
                q_ = branch('eq', pre)
                d = X.prep(q_, 'J/0')
                open(os.path.join(d, 'x.out'), 'w').write(open(os.path.join(R, 'dft', 'J', '0.out')).read()[:900])
                t('머리글만 쓰고 끊긴 출력은 다시 한다', '다시 한다' in X.done(q_, 'J/0') and X.next_step(X.load_run(q_))[1] == 'J/0')
                w_ = os.path.join(raw, 'dft', 'J_0.out.gz')
                b_ = open(w_, 'rb').read()
                import gzip
                E0 = re.search(r'^!\s+total energy\s+=\s+(-\d+\.\d+)', gzip.decompress(b_).decode(), re.M).group(1)
                open(w_, 'wb').write(gzip.compress(gzip.decompress(b_).replace(E0.encode(), (E0[:-3] + '999').encode())))
                stops('⛔음성: 올린 출력을 고치면 지문에서 걸린다', lambda: M.check_sums(raw), '지문이 다르다')
                M.write_sums(raw)
                stops('⛔음성: 지문까지 맞춰도 기록과 다르면 걸린다', lambda: X.recheck(run2, raw), '기록이 출력과 다르다')
                f_ = os.path.join(R, 'pseudo', X.PP['O'][0])
                open(f_, 'a').write('x')
                stops('⛔음성: 유사퍼텐셜이 바뀌면 잇지 않는다', lambda: X.init(ip, R, os.path.join(td, 'pp')), '유사퍼텐셜이 바뀌었다')
                shutil.copytree(os.path.join(td, 'pp'), os.path.join(td, 'pp2'))
                open(os.path.join(td, 'pp2', X.PP['B'][0]), 'a').write('x')
                stops('⛔음성: 유사퍼텐셜이 12월에 쓴 파일과 다르면 시작하지 않는다', lambda: X.init(ip, os.path.join(td, 'new2'), os.path.join(td, 'pp2')), '다르다')
                stops('⛔음성: 없는 유사퍼텐셜이면 시작하지 않는다', lambda: X.init(ip, os.path.join(td, 'new'), os.path.join(td, 'none')), '유사퍼텐셜')
        finally:
            X.PP = old
        k = M.read_json(os.path.join(ip, 'known.json'))
        k[0]['drop'] += 0.1
        json.dump(k, open(os.path.join(ip, 'known.json'), 'w'))
        stops('⛔음성: 입력 폴더의 수를 고치면 지문에서 걸린다', lambda: X.load_inp(ip), '지문이 다르다')
        M.write_sums(ip)
        stops('⛔음성: 지문까지 맞춰도 저장소에서 다시 만든 것과 다르면 걸린다', lambda: X.check(ip), '다시 만든 입력과 다르다')

    # ── 어닐이 6월 도구와 같은 값인가
    import ast
    src = open(os.path.join(HERE, 'b2o3_anneal.py'), encoding='utf-8').read()
    d = {k_: ast.literal_eval(v_) for k_, v_ in re.findall(r'add_argument\("--(\w+)", type=float, default=([\d.]+)\)', src)}
    t('어닐의 온도 · 길이 · 걸음 · 마찰이 6월 도구의 값과 같다', (d['T'], d['heat_ps'], d['anneal_ps'], d['quench_ps'], d['dt_fs'], d['friction']) == tuple(X.ANNEAL[k_] for k_ in ('T', 'heat', 'hold', 'quench', 'dt', 'friction')) and 'run(fmax=0.05, steps=400)' in src and 'temperature_K=A.T * 0.5' in src)
    W = World(inp)
    at = M.atoms(sym, pos, cell)
    at.calc = W.uma()
    o_ = io.StringIO()
    with contextlib.redirect_stdout(o_):
        X.anneal(at, 3, dict(X.ANNEAL, heat=0.02, hold=0.02, quench=0.02))
    t('어닐은 아무것도 화면에 찍지 않는다 (에너지가 새지 않는다)', o_.getvalue() == '')
    print(f"selftest: {n[0] - len(bad)} 통과 / {len(bad)} 실패 · {time.time() - t0:.0f} 초" + (' — ' + ' · '.join(bad) if bad else ''))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(selftest())
