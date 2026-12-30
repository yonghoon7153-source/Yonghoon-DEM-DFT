#!/usr/bin/env python3
"""metal_part.py — what is left of the metal when the Li2S and P2S5 content is held equal, and what the whole oxide does (CPU, seconds):
   python3 metal_part.py <repository> <out.json>

Every metal-only cell of the card is the host plus n MS(q/2) minus some Li2S and P2S5:   metal on Li: - (q n / 2) Li2S;   metal on P: - (n / 2) P2S5 + ((5 - q) n / 2) Li2S.
'without the metal' is the host with the same Li2S and P2S5 taken out or put in and nothing else. metal's own part = E(metal-only cell) - E(without the metal); negative = the metal adds reaction.
Uses the linear program of own.py. Made after the results; not a verdict of the card."""
import json
import os
import sys
from multiprocessing import get_context

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import own as W  # noqa: E402


def plain(dLi2S, dP2S5):
    c = dict(W.HOST); c['Li'] += 2 * dLi2S; c['S'] += dLi2S + 5 * dP2S5; c['P'] += 2 * dP2S5
    assert min(c.values()) > 0, c
    return c


def one(a):
    r, site = a; m, q, n, k = r['metal'], r['q'], r['n'], r['k']
    d = (-q * n / 2, 0.) if site == 'Li' else ((5 - q) * n / 2, -n / 2)
    o = {'species': r['species'], 'metal': m, 'q': q, 'n': n, 'k': k, 'site': site, 'site_of_our_table': site == r['site'], 'dLi2S': d[0], 'dP2S5': d[1]}
    for s, b in W.SIDES.items():
        h = W.P.react(W.HOST, b)[0]
        o[s] = {k_: round((W.P.react(c, b)[0] - h) * 1e3, 3) for k_, c in (('metal_only', W.cell(m, q, n, site)), ('without_the_metal', plain(*d)), ('oxide', W.cell(m, q, n, site, k)))}
    return o


if __name__ == '__main__':
    W.P = W.PD('GGA_GGA+U')
    with get_context('fork').Pool(3) as pool:
        got = pool.map(one, [(r, s) for r in W.OX for s in ('Li', 'P')], chunksize=2)
    json.dump(got, open(sys.argv[2], 'w'), indent=1)
    for s, t in (('half', 'Li0.5NiO2'), ('li', 'Li metal')):
        for site in ('Li', 'P'):
            g = [x for x in got if x['site'] == site]; d = sorted((x[s]['metal_only'] - x[s]['without_the_metal'], x['metal']) for x in g); v = [x for x, _ in d]
            print(f"{t}, metal counted on {site}: metal's own part, min / median / max {v[0]:+.0f} / {np.median(v):+.0f} / {v[-1]:+.0f} meV/atom · within 10: {sum(abs(x) <= 10 for x in v)} of 36 · most negative {', '.join(f'{m} {x:+.0f}' for x, m in d[:6])} · most positive {', '.join(f'{m} {x:+.0f}' for x, m in d[::-1][:4])}")
            print(f"      whole oxide less reactive than the host: {sum(x[s]['oxide'] > 0 for x in g)} of 36")
    own = [x for x in got if x['site_of_our_table']]
    print('sites of our table, whole oxide less reactive than the host: Li0.5NiO2', sum(x['half']['oxide'] > 0 for x in own), 'of 36 · Li metal', sum(x['li']['oxide'] > 0 for x in own), 'of 36 · both', sum(min(x['half']['oxide'], x['li']['oxide']) > 0 for x in own))
    print('   both:', ', '.join(f"{x['species']} ({x['site']})" for x in own if min(x['half']['oxide'], x['li']['oxide']) > 0))
