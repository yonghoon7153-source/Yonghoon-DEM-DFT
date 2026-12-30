#!/usr/bin/env python3
"""own.py — a second look at the recalculation, written from the definitions and not from the first program (tools/cascade/neutral_recalc.py).
Reads the frozen Materials Project table directly (CPU, about 20 s):   python3 own.py <repository> <out.json>

 A  the five answers counted again (own composition builder, own linear program; no error bands)
 B  how much higher above its equilibrium phases the oxygen-containing crystal must lie than its oxygen-free partner before the sign of oxygen's share flips
 C  the exchange between the two sites done without any metal: n P -> 5n Li
 D  another measure of the reaction: electrode in excess, per electrolyte atom
 E  half and a quarter of the dopant amount

Limits: same Materials Project table as the first program · equilibrium phases only, no crystal · made after the results, so nothing here is a verdict of the card.
"""
import json, lzma, os, re, sys
from multiprocessing import get_context
import numpy as np
from scipy.optimize import linprog

REPO, OUT = sys.argv[1], sys.argv[2]
MP = os.path.join(REPO, 'db/raw/mp_snapshot_2026_09_28')
HOST = dict(Li=24, P=4, S=20, Cl=4)
VOLTS = [2.5 + .25 * i for i in range(8)]


def table(name):
    best = {}
    for line in lzma.open(os.path.join(MP, f'thermo_{name}.jsonl.xz'), 'rt'):
        r = json.loads(line)
        if not isinstance(r, list) or len(r) < 7:
            continue
        n = sum(r[2].values()); fr = tuple(sorted((k, round(v / n, 7)) for k, v in r[2].items()))
        if fr not in best or r[5] < best[fr][0]:
            best[fr] = (float(r[5]), r[1])
    return [(dict(k), e, f) for k, (e, f) in best.items()]


class PD:
    def __init__(self, name):
        self.ph = table(name); self.names = {p[2] for p in self.ph}; self.keep = {}
        self.li = min(e for c, e, _ in self.ph if set(c) == {'Li'})

    def sub(self, els):
        k = frozenset(els)
        if k not in self.keep:
            q = [p for p in self.ph if set(p[0]) <= k]; el = sorted(k)
            self.keep[k] = (el, np.array([[p[0].get(x, 0.) for p in q] for x in el]), np.array([p[1] for p in q]), [p[2] for p in q])
        return self.keep[k]

    def hull(self, comp, els=None):
        """energy of the cell (eV) at the convex hull and the phases"""
        el, A, e, nm = self.sub(els or comp); n = sum(comp.values())
        r = linprog(e, A_eq=A, b_eq=[comp.get(x, 0.) / n for x in el], method='highs')
        assert r.status == 0, r.message
        return r.fun * n, [(nm[i], v * n) for i, v in enumerate(r.x) if v > 1e-7]

    def react(self, a, b, up=0., excess=False):
        """closed system. a = electrolyte cell (atoms), b = electrode. up = energy (eV per electrolyte cell) by which the crystal lies above its hull.
        → (eV per atom of the mixture at the worst ratio, atom fraction of the electrolyte there, products).  excess: eV per electrolyte atom, electrode in excess"""
        els = set(a) | set(b) | {'Li'}; na, nb = sum(a.values()), sum(b.values())
        ea, eb = (self.hull(a)[0] + up) / na, self.hull(b)[0] / nb
        el, A, e, nm = self.sub(els); fa, fb = (np.array([c.get(x, 0.) / n for x in el]) for c, n in ((a, na), (b, nb)))
        if excess:            # one atom of electrolyte, any amount t of electrode:  min  sum e_i y_i - ea - t eb
            r = linprog(np.append(e, -eb), A_eq=np.column_stack([A, -fb]), b_eq=fa, method='highs'); assert r.status == 0, r.message
            return r.fun - ea, r.x[-1], None
        r = linprog(np.append(e, eb - ea), A_eq=np.column_stack([A, fb - fa]), b_eq=fb, bounds=[(0, None)] * len(e) + [(0, 1)], method='highs'); assert r.status == 0, r.message
        return r.fun - eb, r.x[-1], sorted(((nm[i], round(v, 4)) for i, v in enumerate(r.x[:-1]) if v > 1e-6), key=lambda t: -t[1])

    def grand(self, a, b, volt):
        """open to Li at a voltage; per atom other than Li"""
        mu = self.li - volt; els = set(a) | set(b) | {'Li'}; el, A, e, nm = self.sub(els)
        keep = [i for i in range(len(e)) if A[el.index('Li'), i] < 1 - 1e-9]; li = A[el.index('Li'), keep]; w = 1 - li; rest = [i for i, x in enumerate(el) if x != 'Li']
        G = (e[keep] - mu * li) / w; M = A[np.ix_(rest, keep)] / w; f = []; g = []
        for c in (a, b):
            m = sum(v for k, v in c.items() if k != 'Li'); f.append(np.array([c.get(el[i], 0.) / m for i in rest])); g.append((self.hull(c)[0] - mu * c.get('Li', 0.)) / m)
        r = linprog(np.append(G, g[1] - g[0]), A_eq=np.column_stack([M, f[1] - f[0]]), b_eq=f[1], bounds=[(0, None)] * len(keep) + [(0, 1)], method='highs'); assert r.status == 0, r.message
        return r.fun - g[1]


def cell(metal=None, q=0, n=0, site='Li', k=0, part=1.):
    """charge-balanced cell; part = fraction of the design's change"""
    c = dict(HOST); n, k = n * part, k * part
    if metal:
        c[metal] = c.get(metal, 0) + n
        if site == 'P':
            c['P'] -= n
    if k:
        c['S'] -= k; c['O'] = k
    plus = 5 * c['P'] + (q * n if metal else 0); minus = 2 * c['S'] + 2 * c.get('O', 0) + c['Cl']
    if metal == 'Li':
        raise ValueError
    c['Li'] = minus - plus
    if metal in HOST and metal != 'Li':
        raise ValueError
    return {x: v for x, v in c.items() if v}


LCO = {'Li': .5, 'Ni': 1., 'O': 2.}; FULL = {'Li': 1., 'Ni': 1., 'O': 2.}; LI = {'Li': 1.}
SIDES = {'half': LCO, 'li': LI}
OX = [r for r in json.load(open(os.path.join(REPO, 'db/properties/cascade_neutral_roster_2026_12_28.json')))['rows'] if r['kind'] == 'design' and r['family'] == 'O' and r['metal']]
SEEN = {'BaO', 'CaO', 'Ga2O3', 'GeO2', 'HfO2', 'Na2O', 'SnO2'}
P = R = None


def one(r):
    m, q, n, k, s = r['metal'], r['q'], r['n'], r['k'], r['site']; o = 'P' if s == 'Li' else 'Li'; out = {'species': r['species'], 'metal': m, 'site': s, 'k': k, 'n': n, 'q': q, 'seen': r['species'] in SEEN}
    ox, no, on, sw = cell(m, q, n, s, k), cell(m, q, n, s), cell(k=k), cell(m, q, n, o)
    out['same_formula'] = {x: round(v, 6) for x, v in ox.items()} == {x: round(v, 6) for x, v in json.loads(json.dumps(parse(r['formula']))).items()}
    pp, ll = (no, sw) if s == 'P' else (sw, no)
    bare = {'Li': HOST['Li'] + 5 * n, 'P': HOST['P'] - n, 'S': 20, 'Cl': 4}          # n P replaced by 5n Li, no metal at all
    for side, b in SIDES.items():
        E = {x: P.react(c, b) for x, c in (('ox', ox), ('no', no), ('on', on), ('host', HOST), ('pp', pp), ('ll', ll), ('bare', bare))}
        d = {'V1': E['ox'][0] - E['no'][0], 'alone': E['on'][0] - E['host'][0], 'V2': E['pp'][0] - E['ll'][0], 'no_metal_P': E['bare'][0] - E['host'][0], 'host': E['host'][0], 'x_ox': E['ox'][1], 'x_no': E['no'][1]}
        # D: electrode in excess, per electrolyte atom
        X = {x: P.react(c, b, excess=True)[0] for x, c in (('ox', ox), ('no', no), ('pp', pp), ('ll', ll), ('host', HOST))}
        d['V1_excess'], d['V2_excess'], d['host_excess'] = X['ox'] - X['no'], X['pp'] - X['ll'], X['host']
        # B: extra height of the doped crystal (eV per O, eV per metal) that would undo the sign — bisection
        def flip(hi_c, lo_c, unit):
            base = P.react(lo_c, b)[0]; lo, hi = 0., 40.
            if P.react(hi_c, b, up=hi * unit)[0] >= base:
                return None
            for _ in range(24):
                mid = (lo + hi) / 2
                if P.react(hi_c, b, up=mid * unit)[0] >= base:
                    lo = mid
                else:
                    hi = mid
            return lo
        d['flip_per_O'], d['flip_per_metal'] = flip(ox, no, k), flip(pp, ll, n)
        for part in (.5, .25):
            d[f'V1_{part}'] = P.react(cell(m, q, n, s, k, part), b)[0] - P.react(cell(m, q, n, s, part=part), b)[0]
            d[f'V2_{part}'] = P.react(cell(m, q, n, 'P', part=part), b)[0] - P.react(cell(m, q, n, 'Li', part=part), b)[0]
        need = {p for c in (ox, no) for p, _ in P.hull(c)[1] + [(x, 0) for x, _ in P.react(c, b)[2]]}
        d['V4'] = (R.react(ox, b)[0] - R.react(no, b)[0]) if need <= R.names else None
        out[side] = d
    out['V3'] = [P.grand(ox, FULL, v) - P.grand(no, FULL, v) for v in VOLTS]
    return out


def parse(f):
    c = {}
    for a, x in re.findall(r'([A-Z][a-z]?)(\d*\.?\d*)', f):
        c[a] = c.get(a, 0) + float(x or 1)
    return c


if __name__ == '__main__':
    P, R = PD('GGA_GGA+U'), PD('r2SCAN')
    with get_context('fork').Pool(3) as pool:
        got = pool.map(one, OX, chunksize=1)
    json.dump(got, open(OUT, 'w'), indent=1)
    new = [g for g in got if not g['seen']]; mid = lambda v: float(np.median(v))
    print('oxides', len(got), '· judged', len(new), '· cells equal to the roster', sum(g['same_formula'] for g in got))
    print('A  answers counted again:  1 oxygen', sum(all(g[s]['V1'] > 0 for s in SIDES) for g in new), '/', len(new), '· 2 site', sum(all(g[s]['V2'] > 0 for s in SIDES) for g in got), '/', len(got),
          '· 3 voltage', sum(min(g['V3']) > 0 for g in new), '/', len(new), '· 4 r2SCAN', sum(all(g[s]['V4'] and g[s]['V4'] > 0 for s in SIDES) for g in new), '/', sum(all(g[s]['V4'] is not None for s in SIDES) for g in new),
          '· 5 within 25 %', sum(all(abs(g[s]['V1'] / g[s]['alone'] - 1) <= .25 for s in SIDES) for g in new), '/', len(new))
    label = {'half': 'Li0.5NiO2', 'li': 'Li metal'}
    for s in SIDES:
        h = -got[0][s]['host'] * 1e3; a = [g[s]['V1'] * 1e3 for g in new]; b = [g[s]['V2'] * 1e3 for g in got]; r = [g[s]['no_metal_P'] / g[s]['V2'] for g in got]
        f = sorted((g[s]['flip_per_O'], g['species']) for g in new); m = sorted((g[s]['flip_per_metal'], g['species']) for g in got)
        print(f"\n{label[s]}  (electrolyte's atom fraction at the worst ratio {min(g[s]['x_ox'] for g in got):.2f} - {max(g[s]['x_ox'] for g in got):.2f})")
        print(f'   oxygen share, min / median / max: {min(a):.1f} / {mid(a):.1f} / {max(a):.1f} meV/atom = {100 * min(a) / h:.0f} / {100 * mid(a) / h:.0f} / {100 * max(a) / h:.0f} % of the reaction energy of the undoped host')
        print(f'   site share, min / median / max: {min(b):.1f} / {mid(b):.1f} / {max(b):.1f} meV/atom')
        print(f'C  n P -> 5n Li without a metal, divided by the site share: {min(r):.2f} / {mid(r):.2f} / {max(r):.2f}')
        print(f"B  oxygen's sign flips only if the oxygen-containing crystal lies higher by (eV per O): smallest {f[0][0]:.2f} ({f[0][1]}), {f[1][0]:.2f} ({f[1][1]}); median {mid([x for x, _ in f]):.2f}")
        print(f'   the site sign flips only if the cell with the metal on P lies higher by (eV per metal): smallest {m[0][0]:.1f} ({m[0][1]}); median {mid([x for x, _ in m]):.1f}')
        print('D  electrode in excess: oxygen', sum(g[s]['V1_excess'] > 0 for g in new), '/', len(new), '· site', sum(g[s]['V2_excess'] > 0 for g in got), '/', len(got))
        for part in (.5, .25):
            print(f'E  {part} of the dopant: oxygen', sum(g[s][f'V1_{part}'] > 0 for g in new), '/', len(new), '· site', sum(g[s][f'V2_{part}'] > 0 for g in got), '/', len(got))
