#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""verify_judge.py - independent re-implementation of the C3 bookkeeping, judging
rules and tables.  Written from DESIGN_C3_v1.md only (sections 1-1, 2, 3-2, 3-3,
4-2, 4-5, 4-6, 4-7, 4-9, 12-2, appendix A 1/2/3/7).  It imports nothing from the
c3 folder of the repository and reads only published CSV / JSON files.

usage:  python verify_judge.py TABLES_DIR PART [--out DIR] [--half 0|1|all] ...
parts, in this order (each about a minute or less):
        a_draw --half 0 ; a_draw --half 1   C3a draws (own seeds), split by capacity error
        a_tables       C3a tables from the draws + comparison with the published ones
        a_worst        C3a worst cases with 200,000 draws, closed form of the upper end, empty intervals, examples of sec. 2-5
        a_use          median lower end of L4s for the statements of sec. 2-5
        b              C3b map, crossings, sentences, drift with the cycle
        c_rates ; c_cover   C3c rates of every truth (exact and own draws) ; coverage of the fourth rung
        c              C3c judging from c3c_truths.csv with those two + comparison with every table
        c_alt          closeness of every verdict to its limit, other readings of the fourth rung
        c_extra        consistency with the document's own statements, margins, w_F, seed-sensitive coverage
        d              C3d recount
"""
import sys, os, json, math, time, argparse, itertools
import numpy as np
import pandas as pd
from scipy.special import ndtr, ndtri
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ C3a ledger
T_POS = np.array([0.0, 0.25, 0.5, 0.75, 1.0])           # N / N_end of the five sister cells
CONTACT = ['첫 사이클 계단', '점진', '늦은 계단']
DEATH = ['없음', '계단', '선형']
D_U = [0.0, 0.05, 0.10]
D_L = [0.0, 0.05, 0.10]
U_A = [0.0, 0.05, 0.10, 0.30]
RHO = ['0.3', '0.7', '1.0', '떨어짐']
RHO_A = ['0.0', 'ρ 와 같음', '떨어짐']
S_CELL = [0.0, 0.003, 0.01, 0.03]
S_Q = [0.0, 1e-4, 2e-3, 5e-3]
NDRAW = 1000
TINY = 1e-9
MASTER = 20261228777                                      # my own seed


def shape_contact(name):
    if name == '첫 사이클 계단':
        return np.ones(5)
    if name == '점진':
        return T_POS.copy()
    return (T_POS >= 0.5).astype(float)


def shape_death(name):
    if name == '없음':
        return np.zeros(5)
    if name == '계단':
        return np.ones(5)
    return T_POS.copy()


def rho_of(name):
    return 0.7 - 0.4 * T_POS if name == '떨어짐' else np.full(5, float(name))


def rho_a_of(name, rho_name):
    if name == 'ρ 와 같음':
        return rho_of(rho_name)
    if name == '떨어짐':
        return 0.5 - 0.1 * T_POS
    return np.zeros(5)


def cases():
    """all 15,552 cases, overlapping ones included, as a data frame"""
    rows = list(itertools.product(CONTACT, DEATH, D_U, D_L, U_A, RHO, RHO_A, S_CELL))
    df = pd.DataFrame(rows, columns=['contact', 'death', 'du', 'dl', 'ua', 'rho', 'rhoa', 's_cell'])
    falling = df.rho.eq('떨어짐')
    b = np.where(falling, 'H4', np.where(df.ua.eq(0), 'H1', np.where(df.rhoa.eq('떨어짐'), 'H5', 'H2')))
    df['bundle'] = b
    return df


def nominal(df):
    """uc, l, ua, rho, rho_a at the five cells (n x 5)"""
    cs = {c: shape_contact(c) for c in CONTACT}
    ds = {d: shape_death(d) for d in DEATH}
    rs = {r: rho_of(r) for r in RHO}
    uc = np.stack([cs[c] for c in df.contact]) * df.du.values[:, None]
    ll = np.stack([ds[c] for c in df.death]) * df.dl.values[:, None]
    ua = np.repeat(df.ua.values[:, None], 5, axis=1)
    rho = np.stack([rs[r] for r in df.rho])
    rhoa = np.stack([rho_a_of(a, r) for a, r in zip(df.rhoa, df.rho)])
    return uc, ll, ua, rho, rhoa


PAIRS = [(i, j) for i in range(5) for j in range(i + 1, 5)]


def judge_ledger(m, r, r0, l_true, sQ, sC, subtract):
    """m, r: (..., 5) measured; r0: (...,) ; subtract: bool array broadcastable to (...,)
    returns dict of (false_death, false_comfort, contradiction, width, lower_pos) for L3, L3p, L4"""
    sm = math.sqrt(2) * sQ
    sr_sub = math.sqrt(4 * sQ ** 2 + 2 * sC ** 2)
    sr = np.where(subtract, sr_sub, math.sqrt(2) * sQ)     # (n,1) or (...,)
    sd = 2 * math.sqrt(sQ ** 2 + sC ** 2)
    out = {}
    mK, rK = m[..., 4], r[..., 4]
    # L3 : l <= m_K - r_K                                (s = sqrt2 sigma_Q)
    up3 = mK - rK + 2 * math.sqrt(2) * sQ
    out['L3'] = (np.zeros(up3.shape, bool), up3 < l_true - TINY, np.zeros(up3.shape, bool), up3, np.zeros(up3.shape, bool))
    # L3p : adds r0 where it is subtracted
    up3p = mK - rK + np.where(subtract, r0, 0.0) + 2 * sr
    out['L3p'] = (np.zeros(up3.shape, bool), up3p < l_true - TINY, np.zeros(up3.shape, bool), up3p, np.zeros(up3.shape, bool))
    # L4
    rp = r - np.where(subtract, r0, 0.0)[..., None]
    best = np.full(mK.shape, -np.inf)
    for k in range(5):
        ok = m[..., k] > TINY
        q = (rp[..., k] - 2 * sr) / np.where(ok, m[..., k] + 2 * sm, 1.0)
        best = np.where(ok & (q > best), q, best)
    for i, j in PAIRS:
        dm = m[..., j] - m[..., i]
        ok = dm > TINY
        q = (rp[..., j] - rp[..., i] - 2 * sd) / np.where(ok, dm + 2 * sd, 1.0)
        best = np.where(ok & (q > best), q, best)
    contra = best > 1 + TINY
    nob = best <= 0                                        # also covers 'no usable ratio' (-inf)
    lo = np.where(nob, 0.0, np.maximum(0.0, (mK - 2 * sm) - (rp[..., 4] + 2 * sr) / np.where(nob, 1.0, best)))
    up = mK - rp[..., 4] + 2 * sr
    out['L4'] = ((lo > l_true + TINY) & ~contra, (up < l_true - TINY) & ~contra, contra,
                 np.where(contra, np.nan, up - lo), (lo > 0) & ~contra)
    out['_rho_lo'] = best
    out['_lo'] = lo
    out['_up'] = up
    out['_inv'] = (lo > up + TINY) & ~contra               # empty interval: lower end above the upper end (the document is silent on it)
    return out


def simulate(rng, uc, ll, ua, rho, rhoa, sC, sQ, nd):
    """uc.. (n,5) nominal -> measured m, r (n, nd, 5), r0 (n, nd), true l of the last cell (n, nd)"""
    n = uc.shape[0]

    def scat(x, size):                                     # own error per cell and per share, only where nominal > 0, clipped at 0
        x = np.broadcast_to(x[:, None], size)
        if sC == 0:
            return x
        return np.where(x > 0, np.maximum(0.0, x + sC * rng.standard_normal(size)), 0.0)

    A = scat(ua, (n, nd, 5))
    C = scat(uc, (n, nd, 5))
    L = scat(ll, (n, nd, 5))
    A0 = scat(ua[:, 0], (n, nd))
    back = rho[:, None, :] * C + rhoa[:, None, :] * A      # what really comes back
    back0 = rhoa[:, 0][:, None] * A0
    if sQ > 0:
        e = sQ * rng.standard_normal((3, n, nd, 5))
        e0 = sQ * rng.standard_normal((2, n, nd))
    else:
        e = np.zeros((3, 1, 1, 1))
        e0 = np.zeros((2, 1, 1))
    # Q_new = 1 - A, Q_before = 1 - A - C - L, Q_after = Q_before + back
    m = (C + L) + e[0] - e[1]
    r = back + e[2] - e[1]
    r0 = back0 + e0[1] - e0[0]
    return m, r, r0, L[:, :, 4]


def part_a_draw(args):
    t0 = time.time()
    df = cases()
    assert len(df) == 15552
    uc, ll, ua, rho, rhoa = nominal(df)
    sub = (df.ua.values > 0)                               # r0 subtracted wherever u_a > 0 (H2, H4 with u_a > 0, H5)
    halves = {'0': [0, 1], '1': [2, 3], 'all': [0, 1, 2, 3]}[args.half]
    for iq in halves:
        sQ = S_Q[iq]
        res = {}
        for ic, sC in enumerate(S_CELL):
            idx = np.where(df.s_cell.values == sC)[0]
            nd = 1 if (sQ == 0 and sC == 0) else NDRAW
            step = 4000 if nd == 1 else 48
            for ch, a in enumerate(range(0, len(idx), step)):
                k = idx[a:a + step]
                rng = np.random.Generator(np.random.SFC64([MASTER, iq, ic, ch]))
                m, r, r0, lt = simulate(rng, uc[k], ll[k], ua[k], rho[k], rhoa[k], sC, sQ, nd)
                passes = [('own', sub[k][:, None])]
                if (df.bundle.values[k] == 'H2').any():
                    passes.append(('H3', np.zeros((len(k), 1), bool)))
                for tag, s in passes:
                    o = judge_ledger(m, r, r0, lt, sQ, sC, s)
                    for rule in ('L3', 'L3p', 'L4'):
                        fd, fc, ct, w, lp = o[rule]
                        with np.errstate(all='ignore'):
                            cnt = np.sum(~np.isnan(w), axis=1)
                            wm = np.where(cnt > 0, np.nansum(w, axis=1) / np.maximum(cnt, 1), np.nan)
                        rec = np.stack([fd.mean(1), fc.mean(1), ct.mean(1), wm, lp.mean(1)], axis=1)
                        res.setdefault((tag, rule), np.full((len(df), 5), np.nan))[k] = rec
                    iv = o['_inv']
                    fd, fc, ct, w, lp = o['L4']
                    with np.errstate(all='ignore'):
                        w2 = np.where(iv, np.nan, w)
                        cnt = np.sum(~np.isnan(w2), axis=1)
                        wm = np.where(cnt > 0, np.nansum(w2, axis=1) / np.maximum(cnt, 1), np.nan)
                    rec = np.stack([iv.mean(1), (fd & ~iv).mean(1), (fc & ~iv).mean(1), wm, np.where(ct | iv, -1, o['_lo']).max(1)], axis=1)
                    res.setdefault((tag, 'INV'), np.full((len(df), 5), np.nan))[k] = rec
        np.savez_compressed(os.path.join(args.out, 'a_draw_sq%d.npz' % iq),
                            **{'%s_%s' % kk: v for kk, v in res.items()})
        print('sigma_Q', sQ, 'done', round(time.time() - t0, 1), 's', flush=True)


def load_a(out):
    df = cases()
    rows = []
    for iq, sQ in enumerate(S_Q):
        z = np.load(os.path.join(out, 'a_draw_sq%d.npz' % iq))
        for tag in ('own', 'H3'):
            for rule in ('L3', 'L3p', 'L4'):
                d = df.copy()
                d['s_Q'] = sQ
                d['rule'] = rule
                d[['fd', 'fc', 'ct', 'width', 'lpos']] = z['%s_%s' % (tag, rule)]
                if tag == 'H3':
                    d = d[d.bundle == 'H2'].copy()
                    d['bundle'] = 'H3'
                rows.append(d)
    return pd.concat(rows, ignore_index=True)


def name_case(r):
    return ' · '.join(str(x) for x in (r.contact, r.death, r.du, r.dl, r.ua, r.rho, r.rhoa, r.s_cell, r.s_Q))


def part_a_tables(args):
    a = load_a(args.out)
    pub = pd.read_csv(os.path.join(args.tables, 'c3a_bundles.csv'))
    pubn = pd.read_csv(os.path.join(args.tables, 'c3a_by_noise.csv'))
    mine = []
    for (b, rule), g in a.groupby(['bundle', 'rule']):
        mine.append(dict(bundle=b, rule=rule, n=len(g), usable=bool((g.fd.max() <= 0.05) and (g.fc.max() <= 0.05)),
                         max_false_death=g.fd.max(), max_false_comfort=g.fc.max(), max_contradiction=g.ct.max(),
                         mean_width=g.width.mean(), mean_lower_pos=g.lpos.mean(),
                         cases_death_over=int((g.fd > 0.05).sum()), cases_comfort_over=int((g.fc > 0.05).sum()),
                         cases_contra_over=int((g.ct > 0.05).sum()),
                         worst_false_death=name_case(g.loc[g.fd.idxmax()]) if g.fd.max() > 0 else '',
                         worst_false_comfort=name_case(g.loc[g.fc.idxmax()]) if g.fc.max() > 0 else '',
                         worst_contradiction=name_case(g.loc[g.ct.idxmax()]) if g.ct.max() > 0 else ''))
    mine = pd.DataFrame(mine)
    c = mine.merge(pub, on=['bundle', 'rule'], how='left', suffixes=('_mine', '_pub'))
    c.to_csv(os.path.join(args.out, 'c3a_bundles_compare.csv'), index=False)
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 60); pd.set_option('display.max_rows', 400)
    print(c[['bundle', 'rule', 'n_mine', 'n_pub', 'usable_mine', 'usable_pub', 'max_false_death_mine', 'max_false_death_pub',
             'max_false_comfort_mine', 'max_false_comfort_pub', 'max_contradiction_mine', 'max_contradiction_pub',
             'mean_width_mine', 'mean_width_pub', 'mean_lower_pos_mine', 'mean_lower_pos_pub']].to_string())
    # by noise and scatter
    bn = []
    for (b, rule, sq, sc), g in a.groupby(['bundle', 'rule', 's_Q', 's_cell']):
        bn.append(dict(bundle=b, rule=rule, s_Q=sq, s_cell=sc, n=len(g),
                       usable=bool((g.fd.max() <= 0.05) and (g.fc.max() <= 0.05)),
                       max_false_death=g.fd.max(), max_false_comfort=g.fc.max(), max_contradiction=g.ct.max(),
                       over_death=int((g.fd > 0.05).sum()), over_comfort=int((g.fc > 0.05).sum()), over_contra=int((g.ct > 0.05).sum()),
                       mean_width=g.width.mean(), mean_lower_pos=g.lpos.mean()))
    bn = pd.DataFrame(bn)
    cb = bn.merge(pubn, on=['bundle', 'rule', 's_Q', 's_cell'], how='outer', suffixes=('_mine', '_pub'), indicator=True)
    for col in ('max_false_death', 'max_false_comfort', 'max_contradiction', 'mean_width', 'mean_lower_pos', 'over_death', 'over_comfort', 'over_contra'):
        cb['d_' + col] = cb[col + '_mine'] - cb[col + '_pub']
    cb.to_csv(os.path.join(args.out, 'c3a_by_noise_compare.csv'), index=False)
    both = cb[cb._merge == 'both']
    summ = dict(rows_mine=len(bn), rows_pub=len(pubn), rows_matched=len(both), n_equal=bool((both.n_mine == both.n_pub).all()),
                usable_disagree=both.loc[both.usable_mine != both.usable_pub, ['bundle', 'rule', 's_Q', 's_cell']].values.tolist(),
                largest_abs_diff={k: float(both['d_' + k].abs().max()) for k in ('max_false_death', 'max_false_comfort', 'max_contradiction', 'mean_width', 'mean_lower_pos', 'over_death', 'over_comfort', 'over_contra')},
                zero_noise_abs_diff={k: float(both[(both.s_Q == 0) & (both.s_cell == 0)]['d_' + k].abs().max()) for k in ('max_false_death', 'max_false_comfort', 'max_contradiction', 'mean_width', 'mean_lower_pos', 'over_death', 'over_comfort', 'over_contra')})
    only = cb[cb._merge != 'both'][['bundle', 'rule']].drop_duplicates().values.tolist()
    summ['rows_only_one_side'] = only
    # point rules (noise-free cases)
    df = cases()
    uc, ll, ua, rho, rhoa = nominal(df)
    z = df.s_cell.values == 0
    m = uc + ll
    l1 = np.abs(m[:, 4] - ll[:, 4]) > 0.02
    l2 = np.abs((m[:, 4] - m[:, 0]) - ll[:, 4]) > 0.02
    p = df[z].assign(l1=l1[z], l2=l2[z]).groupby(['contact', 'death']).agg(n=('l1', 'size'), l1_wrong=('l1', 'sum'), l2_wrong=('l2', 'sum')).reset_index()
    pp = pd.read_csv(os.path.join(args.tables, 'c3a_points.csv'))
    pj = p.merge(pp, on=['contact', 'death'], suffixes=('_mine', '_pub'))
    pj.to_csv(os.path.join(args.out, 'c3a_points_compare.csv'), index=False)
    summ['point_rules_equal'] = bool((pj.l1_wrong_mine == pj.l1_wrong_pub).all() and (pj.l2_wrong_mine == pj.l2_wrong_pub).all() and (pj.n_mine == pj.n_pub).all() and len(pj) == 9)
    # zero-error misses of L3p and L4 in H1 / H2
    q = a[(a.s_Q == 0) & (a.s_cell == 0) & a.bundle.isin(['H1', 'H2']) & a.rule.isin(['L3p', 'L4'])]
    summ['zero_error_misses_H1_H2'] = int(((q.fd > 0) | (q.fc > 0)).sum())
    summ['zero_error_contradictions_H1_H2'] = int((q.ct > 0).sum())
    json.dump(summ, open(os.path.join(args.out, 'c3a_compare_summary.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(summ, ensure_ascii=False, indent=1))
    print(pj.to_string())


def closed_L3p(df, sQ):
    """P(upper end of L3p < true l) for every case, by quadrature over the clipped scatter of u_c and of the two u_a
    (last cell and new cell); the capacity errors are integrated exactly.  Upper - l = (1-rho_K) C + rho_a0 A0 - rho_aK A_K + 2 s + errors"""
    uc, ll, ua, rho, rhoa = nominal(df)
    key = np.stack([(1 - rho[:, 4]), uc[:, 4], ua[:, 4], rhoa[:, 0], rhoa[:, 4], df.s_cell.values], axis=1).round(12)
    un, inv = np.unique(key, axis=0, return_inverse=True)
    g = np.linspace(-6, 6, 121); w = np.exp(-0.5 * g * g); w /= w.sum()
    res = np.zeros(len(un))
    for i, (k1, c, a, r0, rK, sC) in enumerate(un):
        sub = a > 0
        s = math.sqrt(4 * sQ ** 2 + 2 * sC ** 2) if sub else math.sqrt(2) * sQ
        sd = (2.0 if sub else math.sqrt(2)) * sQ
        cl = lambda x: np.maximum(0.0, x + sC * g) if (x > 0 and sC > 0) else np.array([x])
        ww = lambda x: w if (x > 0 and sC > 0) else np.array([1.0])
        C, A0, AK = cl(c), cl(a), cl(a)
        d = (r0 * A0[:, None] - rK * AK[None, :]).ravel(); wd = (ww(a)[:, None] * ww(a)[None, :]).ravel()
        tot = 0.0
        for x, wx in zip(C, ww(c)):
            mu = k1 * x + d + 2 * s
            tot += wx * float(np.sum(wd * (ndtr(-mu / sd) if sd > 0 else (mu < -TINY))))
        res[i] = tot
    return res[np.ravel(inv)]


def rerun(df_rows, sQs, nd, seed):
    """many draws for chosen (case, sigma_Q) rows; returns rates of L3p, L4 and of empty intervals"""
    rec = []
    for q, (r, sQ, sub) in enumerate(zip(df_rows.itertuples(), sQs, df_rows['sub'])):
        one = pd.DataFrame([dict(contact=r.contact, death=r.death, du=r.du, dl=r.dl, ua=r.ua, rho=r.rho, rhoa=r.rhoa)])
        uc, ll, ua, rho, rhoa = nominal(one)
        rng = np.random.Generator(np.random.SFC64([MASTER, seed, q]))
        acc = np.zeros(6); tot = 0
        for _ in range(int(math.ceil(nd / 20000))):
            m, rr, r0, lt = simulate(rng, uc, ll, ua, rho, rhoa, r.s_cell, sQ, 20000)
            o = judge_ledger(m, rr, r0, lt, sQ, r.s_cell, np.array([[bool(sub)]]))
            acc += [o['L3p'][1].sum(), o['L4'][0].sum(), o['L4'][1].sum(), o['L4'][2].sum(), o['_inv'].sum(), (o['L4'][0] & ~o['_inv']).sum()]
            tot += 20000
        rec.append(acc / tot)
    return np.array(rec)


def ledger_interval(contact, death, du, dl, ua, rho, rhoa):
    """error-free L4 interval of the last cell and its L3 / L3p ends"""
    uc = du * shape_contact(contact); ll = dl * shape_death(death)
    rho = np.full(5, rho) if np.isscalar(rho) else np.asarray(rho)
    rhoa = np.full(5, rhoa) if np.isscalar(rhoa) else np.asarray(rhoa)
    m = (uc + ll)[None, None, :]
    r = (rho * uc + rhoa * ua)[None, None, :]
    r0 = np.array([[rhoa[0] * ua]])
    o = judge_ledger(m, r, r0, np.array([[ll[4]]]), 0.0, 0.0, np.array([[ua > 0]]))
    return float(o['_lo'][0, 0]), float(o['_up'][0, 0]), bool(o['L4'][2][0, 0]), float(o['_rho_lo'][0, 0])


def part_a_worst(args):
    a = load_a(args.out)
    out = {}
    pub = pd.read_csv(os.path.join(args.tables, 'c3a_bundles.csv'))
    # --- worst cases with 200,000 draws
    pick = []
    L4 = a[a.rule == 'L4']
    for b in ('H1', 'H2', 'H4', 'H5'):
        g = L4[L4.bundle == b]
        for col, lab in (('fd', 'false_death'), ('fc', 'false_comfort'), ('ct', 'contradiction')):
            if b in ('H4', 'H5') and col == 'fd':
                continue
            for r in g.nlargest(6, col).itertuples():
                pick.append(dict(bundle=b, what=lab, src='mine', contact=r.contact, death=r.death, du=r.du, dl=r.dl, ua=r.ua, rho=r.rho, rhoa=r.rhoa, s_cell=r.s_cell, s_Q=r.s_Q, table=getattr(r, col)))
            p = pub[(pub.bundle == b) & (pub.rule == 'L4')].iloc[0]
            nm = p['worst_' + lab]
            if isinstance(nm, str) and nm:
                f = nm.split(' · ')
                pick.append(dict(bundle=b, what=lab, src='published', contact=f[0], death=f[1], du=float(f[2]), dl=float(f[3]), ua=float(f[4]), rho=f[5], rhoa=f[6], s_cell=float(f[7]), s_Q=float(f[8]), table=p['max_' + lab]))
    P = pd.DataFrame(pick)
    P['sub'] = P.ua > 0
    rr = rerun(P, P.s_Q.values, 200000, 901)
    for i, c in enumerate(('L3p_comfort', 'L4_death', 'L4_comfort', 'L4_contra', 'L4_empty', 'L4_death_without_empty')):
        P[c + '_200k'] = rr[:, i]
    P.to_csv(os.path.join(args.out, 'c3a_worst_200k.csv'), index=False)
    out['worst_200k'] = {b + ' ' + w: dict(max_200k=float(g[{'false_death': 'L4_death_200k', 'false_comfort': 'L4_comfort_200k', 'contradiction': 'L4_contra_200k'}[w]].max()),
                                          published_max=float(pub[(pub.bundle == b) & (pub.rule == 'L4')]['max_' + w].iloc[0])) for (b, w), g in P.groupby(['bundle', 'what'])}
    # --- by-noise verdicts close to 0.05: the three worst cases of each with 200,000 draws
    nb = []
    for (b, sq, sc), g in L4[L4.bundle != 'H3'].groupby(['bundle', 's_Q', 's_cell']):
        for col, k in (('fd', 1), ('fc', 2), ('ct', 3)):
            if 0.036 <= g[col].max() <= 0.12 and not (col == 'fc'):
                h = g.nlargest(4, col).copy(); h['sub'] = h.ua > 0
                q = rerun(h, h.s_Q.values, 200000, 902)
                nb.append(dict(bundle=b, s_Q=sq, s_cell=sc, what={'fd': 'false_death', 'ct': 'contradiction'}[col], my_table_max=float(g[col].max()), rate_200k_max=float(q[:, k].max()),
                               n_cases_over_0_04=int((g[col] > 0.04).sum()), case=name_case(h.iloc[int(np.argmax(q[:, k]))])))
    pd.DataFrame(nb).to_csv(os.path.join(args.out, 'c3a_by_noise_near_limit.csv'), index=False)
    print(pd.DataFrame(nb).to_string())
    # --- closed form of the upper end over all rows
    z = []
    for sQ in S_Q:
        d = a[(a.rule == 'L3p') & (a.s_Q == sQ) & (a.bundle != 'H3')]
        p = closed_L3p(d, sQ)
        z.append(pd.DataFrame(dict(bundle=d.bundle.values, s_Q=sQ, s_cell=d.s_cell.values, ua=d.ua.values, du=d.du.values, dl=d.dl.values, p=p, got=d.fc.values)))
    z = pd.concat(z)
    q = z[(z.p > 1e-3)]
    zz = (q.got - q.p) / np.sqrt(q.p * (1 - q.p) / NDRAW)
    small = q.s_cell.values <= 0.01
    out['closed_upper_end'] = dict(max_closed_by_bundle={b: float(g.p.max()) for b, g in z.groupby('bundle')}, rows=len(q),
                                   z_mean_all=float(zz.mean()), z_sd_all=float(zz.std()), z_mean_small_scatter=float(zz[small].mean()), z_sd_small_scatter=float(zz[small].std()))
    from scipy.stats import binom
    out['prob_table_max_over_0_05'] = {b: float(1 - np.prod(binom.cdf(50, NDRAW, np.clip(g.p, 0, 1)))) for b, g in z.groupby('bundle')}
    # --- empty intervals
    ev = []
    dfc = cases()
    for iq, sQ in enumerate(S_Q):
        zf = np.load(os.path.join(args.out, 'a_draw_sq%d.npz' % iq))
        for tag in ('own', 'H3'):
            d = dfc.copy(); d['s_Q'] = sQ
            d[['inv', 'fd_x', 'fc_x', 'w_x', 'lo_max']] = zf['%s_INV' % tag]
            d[['fd', 'fc', 'ct', 'w', 'lp']] = zf['%s_L4' % tag]
            if tag == 'H3':
                d = d[d.bundle == 'H2'].copy(); d['bundle'] = 'H3'
            ev.append(d)
    E = pd.concat(ev, ignore_index=True)
    e = E.groupby('bundle').agg(n=('inv', 'size'), mean_share_empty=('inv', 'mean'), max_share_empty=('inv', 'max'), max_false_death=('fd', 'max'), max_false_death_without_empty=('fd_x', 'max'),
                                max_false_comfort_without_empty=('fc_x', 'max'), mean_width=('w', 'mean'), mean_width_without_empty=('w_x', 'mean'), median_case_width=('w', 'median'), min_case_width=('w', 'min')).reset_index()
    e['cases_death_over'] = [int((E[E.bundle == b].fd > 0.05).sum()) for b in e.bundle]
    e['cases_death_over_without_empty'] = [int((E[E.bundle == b].fd_x > 0.05).sum()) for b in e.bundle]
    E['ct_or_empty'] = E.ct + E.inv
    e['max_contradiction'] = [float(E[E.bundle == b].ct.max()) for b in e.bundle]
    e['max_contradiction_or_empty'] = [float(E[E.bundle == b].ct_or_empty.max()) for b in e.bundle]
    e['max_false_death_not_counting_contradictions_in_denominator'] = [float((E[E.bundle == b].fd / (1 - E[E.bundle == b].ct).clip(lower=1e-12)).where(E.ct < 1).max()) for b in e.bundle]
    e['max_false_comfort_not_counting_contradictions_in_denominator'] = [float((E[E.bundle == b].fc / (1 - E[E.bundle == b].ct).clip(lower=1e-12)).where(E.ct < 1).max()) for b in e.bundle]
    e.to_csv(os.path.join(args.out, 'c3a_empty_intervals.csv'), index=False)
    # the same by noise (which published by-noise verdicts depend on the empty intervals)
    e2 = E.groupby(['bundle', 's_Q', 's_cell']).agg(max_false_death=('fd', 'max'), max_false_death_without_empty=('fd_x', 'max'), max_share_empty=('inv', 'max'), mean_width=('w', 'mean'), mean_width_without_empty=('w_x', 'mean')).reset_index()
    e2.to_csv(os.path.join(args.out, 'c3a_empty_by_noise.csv'), index=False)
    # --- error-free examples of section 2-5 (rho 0.5 unless said otherwise)
    t = T_POS
    ex = [('접촉 계단 + 죽음 선형', ('첫 사이클 계단', '선형', 0.1, 0.1, 0, 0.5, 0), (0.10, 0.15), 0.10),
          ('접촉 점진 + 죽음 계단', ('점진', '계단', 0.1, 0.1, 0, 0.5, 0), (0.10, 0.15), 0.10),
          ('둘 다 선형', ('점진', '선형', 0.1, 0.1, 0, 0.5, 0), (0.0, 0.15), 0.10),
          ('접촉만 계단 0.20', ('첫 사이클 계단', '없음', 0.2, 0, 0, 0.5, 0), (0.0, 0.10), 0.0),
          ('접촉 늦은 계단 + 죽음 선형', ('늦은 계단', '선형', 0.1, 0.1, 0, 0.5, 0), (0.075, 0.15), 0.10),
          ('접촉만 점진 0.20 rho 0.7->0.3', ('점진', '없음', 0.2, 0, 0, 0.7 - 0.4 * t, 0), (0.10, 0.14), 0.0),
          ('접촉만 계단 0.20 rho 0.7->0.3', ('첫 사이클 계단', '없음', 0.2, 0, 0, 0.7 - 0.4 * t, 0), (0.11, 0.14), 0.0),
          ('접촉만 늦은 계단 0.20 rho 0.7->0.3', ('늦은 계단', '없음', 0.2, 0, 0, 0.7 - 0.4 * t, 0), (0.08, 0.14), 0.0),
          ('접촉 계단 0.10 + 죽음 선형 0.05 신품 0.10 rho_a 0.5->0.4', ('첫 사이클 계단', '선형', 0.1, 0.05, 0.10, 0.5, 0.5 - 0.1 * t), (0.07, 0.11), 0.05)]
    rows = []
    for nm, c, doc, tr in ex:
        lo, up, ct, rl = ledger_interval(*c)
        rows.append(dict(case=nm, lower=lo, upper=up, contradiction=ct, rho_lo=rl, doc_lower=doc[0], doc_upper=doc[1], true=tr,
                         ok=bool(abs(lo - doc[0]) <= 0.00501 and abs(up - doc[1]) <= 0.00501)))
    # finite-lithium table of section 2-4 : capacity = min(1 - lambda, connected share)
    fl = [(lam, min(1 - lam, 0.95) - min(1 - lam, 0.90)) for lam in (0, 0.05, 0.10, 0.15)]
    pd.DataFrame(rows).to_csv(os.path.join(args.out, 'c3a_examples_2_5.csv'), index=False)
    out['examples_2_5_ok'] = [r['ok'] for r in rows]
    out['finite_li_gain'] = fl
    json.dump(out, open(os.path.join(args.out, 'c3a_worst_summary.json'), 'w'), ensure_ascii=False, indent=1)
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 60); pd.set_option('display.max_rows', 400)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    print(pd.DataFrame(rows).to_string())
    print(e.T.to_string())
    print(P.drop(columns=['sub']).to_string())


# ------------------------------------------------------------------ registered compositions, OCV
def registered(args):
    p = args.registered or os.path.normpath(os.path.join(args.tables, '..', '..', 'c1_20261124', 'spikes6', 's6_registered.json'))
    j = json.load(open(p))
    return dict(x_top=j['x_top'], x0=j['x0_assembled'], xc={float(k): v for k, v in j['soc_x'].items()})


def U(x):                                                  # appendix A-1
    return (-0.8090 * x + 4.4875 - 0.0428 * np.tanh(18.5138 * (x - 0.5542)) - 17.7326 * np.tanh(15.7890 * (x - 0.3117))
            + 17.5842 * np.tanh(15.9308 * (x - 0.3120)) + 1e-4 * (1 / x + 1 / (x - 1)))


def dU(x):
    c = lambda a, b: a / np.cosh(a * (x - b)) ** 2
    return (-0.8090 - 0.0428 * c(18.5138, 0.5542) - 17.7326 * c(15.7890, 0.3117) + 17.5842 * c(15.9308, 0.3120)
            - 1e-4 * (1 / x ** 2 + 1 / (x - 1) ** 2))


_XG = np.concatenate([np.linspace(0.20, 0.99, 200001), 1 - np.geomspace(0.01, 1e-6, 20001)[1:]])
_UG = U(_XG)


def Uinv(v):
    """x with U(x) = v (vectorised: table look-up, then Newton)"""
    v = np.asarray(v, float)
    x = np.interp(-v, -_UG, _XG)
    for _ in range(4):
        x = np.clip(x - (U(x) - v) / dU(x), 0.15, 1 - 1e-9)
    return x


NOISE = {'낙관': dict(sD=0.1, drift=0.0, delta=0.05, sQ=1e-4),
         '보통': dict(sD=0.3, drift=0.02, delta=0.5, sQ=2e-3),
         '비관': dict(sD=1.0, drift=0.1, delta=2.0, sQ=5e-3)}
RW = [1.0, 3.0, 10.0, 30.0, 100.0]
FW = [1e-2, 1e-3, 1e-4, 1e-6]
P_FALSE, P_DET, COVER_MIN, R_READ = 0.05, 0.90, 0.90, 0.04
Z90 = float(ndtri(0.90))


def noise_of(name, t2):
    n = NOISE[name]
    s = math.sqrt(n['sD'] ** 2 + (n['drift'] * t2) ** 2)
    return dict(sigma=s, delta=n['delta'], Dcrit=5 * s + n['delta'], sG=math.sqrt(2) * n['sQ'], Gcrit=5 * math.sqrt(2) * n['sQ'])


def r_needed(d, Dcrit, xc, qb, reg):
    """smallest share that a voltage difference d (mV) asks for, section 4-6 rule 4 (inf when no composition reaches it)"""
    d = np.asarray(d, float)
    e = np.maximum(np.abs(d) - Dcrit, 0.0) * 1e-3
    uc = U(xc)
    xu = Uinv(np.minimum(uc + e, U(0.2)))
    up = np.where((uc + e < U(reg['x_top'])) & (xu > reg['x_top']), qb * (xc - xu) / np.where(xu > reg['x_top'], xu - reg['x_top'], 1), np.inf)
    xd = Uinv(uc - e)
    dn = np.where((uc - e > U(reg['x0'])) & (xd < reg['x0']), qb * (xd - xc) / np.where(xd < reg['x0'], reg['x0'] - xd, 1), np.inf)
    return np.where(d > 0, up, dn)


def held(d, g, nz, xc, qb, reg):
    rD = r_needed(d, nz['Dcrit'], xc, qb, reg)
    return rD > np.maximum(g + nz['Gcrit'], 1.3 * g)


_GL_X, _GL_W = np.polynomial.legendre.leggauss(600)


def p_side(D, G, off, side, nz, xc, qb, reg, hold=True):
    """P(side*(D + off + sigma n) > D_crit and not held): one-dimensional quadrature, exact in G"""
    mu = side * (D + off)
    a = max((nz['Dcrit'] - mu) / nz['sigma'], -9.0)
    if a >= 9.0:
        return 0.0
    if not hold:
        return float(ndtr(-a))
    # split the range so that the hold step is well resolved
    n = 0.5 * (9.0 - a) * _GL_X + 0.5 * (9.0 + a)
    w = 0.5 * (9.0 - a) * _GL_W
    d = side * (mu + nz['sigma'] * n)
    rD = r_needed(d, nz['Dcrit'], xc, qb, reg)
    gmin = np.minimum(rD - nz['Gcrit'], rD / 1.3)
    pg = ndtr((G - gmin) / nz['sG'])
    return float(np.sum(w * np.exp(-0.5 * n * n) / math.sqrt(2 * math.pi) * pg))


def p_claim3(D, G, nz, xc, qb, reg, app, kind, hold=True):
    """kind 'false': offset toward the claim; 'detect': offset against it"""
    side = 1 if app == 'chg' else -1
    off = side * nz['delta'] * (1 if kind == 'false' else -1)
    return p_side(D, G, off, side, nz, xc, qb, reg, hold)


def p_claim2(D, G, nz, xc, qb, reg, hold=True):
    """second rung: size of D over the threshold, either sign, not held; the worse of the two offset signs (= larger probability)"""
    return max(p_side(D, G, o, 1, nz, xc, qb, reg, hold) + p_side(D, G, o, -1, nz, xc, qb, reg, hold) for o in (nz['delta'], -nz['delta']))


def step_mV(shares, comps, xc, qb):
    r = float(np.sum(shares))
    xm = (qb * xc + float(np.dot(shares, comps))) / (qb + r)
    return (U(xm) - U(xc)) * 1e3


def binom_le(k, n, p):
    from scipy.stats import binom
    return float(binom.cdf(k, n, p))


def load_truths(args):
    t = pd.read_csv(os.path.join(args.tables, 'c3c_truths.csv'))
    t['ret'] = t.ret.apply(json.loads)
    t['side'] = np.where(t.app == 'chg', 1, -1)
    # is the third-rung claim true for this truth?  (some returned group was on the claim side of the actual x_c)
    t['true3'] = [any(((s < x) if a == 'chg' else (s > x)) for w, s in r) for r, x, a in zip(t.ret, t.xc, t.app)]
    return t


def same_input(X, t, path):
    """an intermediate file must come from the truths table given now, otherwise stop"""
    q = t.set_index('id'); d = X.t2.map({10: 'D10', 2: 'D2'})
    want = np.array([q.at[i, c] for i, c in zip(X.id, d)])
    if 'D' in X and not np.array_equal(want, X.D.values):
        raise SystemExit('intermediate file does not belong to these tables, delete it: ' + path)


def rates_all(t, reg):
    """rate of every truth in every noise set and rest time: exact and with own draws"""
    rng = np.random.Generator(np.random.SFC64([MASTER, 77]))
    rows = []
    for nz_name in NOISE:
        for t2 in (10, 2):
            nz = noise_of(nz_name, t2)
            for r in t.itertuples():
                D = r.D10 if t2 == 10 else r.D2
                kind = 'detect' if r.true3 else 'false'
                p = p_claim3(D, r.G, nz, r.xc, r.qb, reg, r.app, kind)
                p_do = p_claim3(D, r.G, nz, r.xc, r.qb, reg, r.app, kind, hold=False)
                p2 = p_claim2(D, r.G, nz, r.xc, r.qb, reg)
                # own draws
                n1 = rng.standard_normal(NDRAW); n2 = rng.standard_normal(NDRAW)
                off = r.side * nz['delta'] * (1 if kind == 'false' else -1)
                d = D + off + nz['sigma'] * n1
                g = r.G + nz['sG'] * n2
                pd_ = float(np.mean((r.side * d > nz['Dcrit']) & ~held(d, g, nz, r.xc, r.qb, reg)))
                p2d = 0.0
                for o in (nz['delta'], -nz['delta']):
                    dd = D + o + nz['sigma'] * n1
                    p2d = max(p2d, float(np.mean((np.abs(dd) > nz['Dcrit']) & ~held(dd, g, nz, r.xc, r.qb, reg))))
                rows.append((r.id, r.group, r.app, r.soc, nz_name, r.t1, t2, r.true3, D, r.G, pd_, p, p_do, p2d, p2))
    R = pd.DataFrame(rows, columns=['id', 'group', 'app', 'soc', 'noise', 't1', 't2', 'true3', 'D', 'G', 'p_draw', 'p_exact', 'p_Donly', 'p2_draw', 'p2_exact'])
    return R


def part_c_rates(args):
    R = rates_all(load_truths(args), registered(args))
    R.to_csv(os.path.join(args.out, 'c3c_rates_mine.csv'), index=False); print('rows', len(R))


def part_c_cover(args):
    COV = coverage_all(load_truths(args), registered(args))
    COV.to_csv(os.path.join(args.out, 'c3c_cover_mine.csv'), index=False); print('rows', len(COV))


def part_c(args):
    reg = registered(args)
    t = load_truths(args)
    out = {}
    # ---- 0. checks of the inputs against the step formula of section 4-2
    st = []
    for r in t.itertuples():
        f = step_mV([a for a, b in r.ret], [b for a, b in r.ret], r.xc, r.qb) if r.ret else 0.0
        st.append(f)
    t['step'] = st
    q = t[t.ret.apply(len) > 0]
    out['inputs'] = dict(truths=len(t), by_group=t.groupby('group').size().to_dict(),
                         step_vs_pub_max_abs_mV=float((q.step - q.step_mV).abs().max()),
                         U_top=float(U(reg['x_top'])), U_x0=float(U(reg['x0'])),
                         slopes_V=[float(dU(reg['xc'][s])) for s in (0.8, 0.5, 0.2)],
                         reach_D10_over_step_G1_fr1=[float(v) for v in np.percentile((t[(t.group == 'G1') & (t.fr == 1)].D10 / t[(t.group == 'G1') & (t.fr == 1)].step), [0, 50, 100])])
    # ---- 1. rate of every truth in every noise set and rest time (part c_rates)
    p = os.path.join(args.out, 'c3c_rates_mine.csv')
    R = pd.read_csv(p, float_precision='round_trip') if os.path.exists(p) else rates_all(t, reg)
    same_input(R, t, p)
    pub = pd.read_csv(os.path.join(args.tables, 'c3c_rates.csv'))
    M = R.merge(pub, on=['id', 'noise', 't2'], how='outer', suffixes=('', '_pub'), indicator=True)
    for a, b in (('p_drawn', 'z_pub_vs_exact'), ('p_draw', 'z_mine_vs_exact')):
        s = np.sqrt(np.maximum(M.p_exact * (1 - M.p_exact), 1e-300) / NDRAW)
        M[b] = np.where(M.p_exact * (1 - M.p_exact) > 1e-9, (M[a] - M.p_exact) / s, 0.0)
    s2 = np.sqrt((M.p_draw * (1 - M.p_draw) + M.p_drawn * (1 - M.p_drawn)) / NDRAW)
    M['z_two_sided'] = np.where(s2 > 0, (M.p_draw - M.p_drawn) / np.where(s2 > 0, s2, 1), np.where(M.p_draw == M.p_drawn, 0, np.inf))
    s2 = np.sqrt((M.p2_draw * (1 - M.p2_draw) + M.p2_drawn * (1 - M.p2_drawn)) / NDRAW)
    M['z2_two_sided'] = np.where(s2 > 0, (M.p2_draw - M.p2_drawn) / np.where(s2 > 0, s2, 1), np.where(M.p2_draw == M.p2_drawn, 0, np.inf))
    M.to_csv(os.path.join(args.out, 'c3c_rates_compare.csv'), index=False)
    out['rates'] = dict(rows=len(R), rows_pub=len(pub), matched=int((M._merge == 'both').sum()),
                        claim_true_disagree=M.loc[M.true3 != M.claim_true, 'id'].unique().tolist(),
                        D_max_abs_diff=float((M.D - M.D_pub).abs().max()), G_max_abs_diff=float((M.G - M.G_pub).abs().max()),
                        exact_vs_pub_closed_max=float((M.p_exact - M.p_closed).abs().max()),
                        Donly_vs_pub_closed_max=float((M.p_Donly - M.p_closed).abs().max()),
                        n_beyond_3s_mine_vs_pub=int((M.z_two_sided.abs() > 3).sum()),
                        n_beyond_3s_pub_vs_exact=int((M.z_pub_vs_exact.abs() > 3).sum()),
                        n_beyond_3s_mine_vs_exact=int((M.z_mine_vs_exact.abs() > 3).sum()),
                        n_between=int(((M.p_exact > 1e-3) & (M.p_exact < 1 - 1e-3)).sum()),
                        n2_beyond_3s=int((M.z2_two_sided.abs() > 3).sum()),
                        max_abs_diff_draws=float((M.p_draw - M.p_drawn).abs().max()))
    # ---- 2. judging, cell by cell
    X = R.set_index(['id', 'noise', 't2'])
    idx = {}
    for r in t.itertuples():
        idx.setdefault((r.app, r.soc, r.t1), []).append(r)
    p = os.path.join(args.out, 'c3c_cover_mine.csv')                       # part c_cover
    COV = pd.read_csv(p, float_precision='round_trip') if os.path.exists(p) else coverage_all(t, reg)
    same_input(COV, t, p)
    cells = []
    for app in ('chg', 'dis'):
        for soc in (0.8, 0.5, 0.2):
            for nz_name in NOISE:
                for t1, t2 in ((10, 10), (10, 2), (2, 10), (2, 2)):
                    for src in ('p_exact', 'p_draw', 'p_pub'):
                        cells.append(judge_cell(app, soc, nz_name, t1, t2, src, idx[(app, soc, t1)], X, M, COV, reg, t))
    C = pd.DataFrame(cells)
    C.to_csv(os.path.join(args.out, 'c3c_cells_mine.csv'), index=False)
    cmp_cells(args, C, out)
    # ---- 3. slow groups, detection, offset check
    slow_compare(args, t, X, reg, out)
    detect_compare(args, t, X, reg, out)
    offset_compare(args, t, reg, out)
    cover_compare(args, COV, out)
    flip_table(args, t, X, COV, out)
    json.dump(out, open(os.path.join(args.out, 'c3c_compare_summary.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str))


def cover_big(r, nz, reg, sign, nd=200000, seed=0):
    """share of draws with a fourth-rung statement (third rung claimed, not held, read r >= 0.04) and the coverage of
    s_bar +- 2 sigma_s among them.  sign +1: offset toward the claim, -1: against it.
    returns share, coverage with the slope at the read x_m, coverage with the slope at x_c"""
    rng = np.random.Generator(np.random.SFC64([MASTER, 80, seed]))
    d = r['Dval'] + r['side'] * sign * nz['delta'] + nz['sigma'] * rng.standard_normal(nd)
    g = r['G'] + nz['sG'] * rng.standard_normal(nd)
    ok = (r['side'] * d > nz['Dcrit']) & (g >= R_READ)
    if ok.any():
        ok[ok] = ~held(d[ok], g[ok], nz, r['xc'], r['qb'], reg)
    sh = float(ok.mean())
    if sh == 0:
        return 0.0, np.nan, np.nan
    rt = sum(a for a, b in r['ret']); st = sum(a * b for a, b in r['ret']) / rt
    dd, gg = d[ok], g[ok]
    xm = Uinv(U(r['xc']) + dd * 1e-3)
    sb = xm + (xm - r['xc']) * r['qb'] / gg                                # mean composition of what came back (4-2)
    sV = math.sqrt(nz['sigma'] ** 2 + nz['delta'] ** 2) * 1e-3
    res = []
    for sl in (np.abs(dU(xm)), abs(dU(r['xc']))):
        ss = np.sqrt(((1 + r['qb'] / gg) * sV / sl) ** 2 + ((xm - r['xc']) * (r['qb'] / gg ** 2) * nz['sG']) ** 2)
        res.append(float(np.mean(np.abs(sb - st) <= 2 * ss)))
    return sh, res[0], res[1]


_GP_X, _GP_W = np.polynomial.legendre.leggauss(24)


def cover_exact(r, nz, reg, sign, panels=40):
    """the same three quantities as cover_big without draws.  For a given voltage reading d the hold rule and the limit
    r >= 0.04 are a lower end for the read G, and  |s_bar - s| <= 2 sigma_s  is a quartic inequality in u = 1/G, so the
    probability over the G noise is a sum of normal probabilities; the D noise is integrated by quadrature."""
    mu = r['side'] * r['Dval'] + sign * nz['delta']
    a = max((nz['Dcrit'] - mu) / nz['sigma'], -8.5)
    if a >= 8.5:
        return 0.0, np.nan, np.nan
    e = np.linspace(a, 8.5, panels + 1); h = 0.5 * np.diff(e)
    n = (0.5 * (e[1:] + e[:-1])[:, None] + h[:, None] * _GP_X).ravel(); w = (h[:, None] * _GP_W).ravel() * np.exp(-0.5 * n * n) / math.sqrt(2 * math.pi)
    d = r['side'] * (mu + nz['sigma'] * n)
    rD = r_needed(d, nz['Dcrit'], r['xc'], r['qb'], reg)
    glow = np.maximum(R_READ, np.minimum(rD - nz['Gcrit'], rD / 1.3))
    up = lambda g: ndtr((r['G'] - g) / nz['sG'])                             # P(read G > g)
    share = float(np.sum(w * up(glow)))
    if share <= 0:
        return 0.0, np.nan, np.nan
    rt = sum(p for p, q in r['ret']); st = sum(p * q for p, q in r['ret']) / rt
    xm = Uinv(U(r['xc']) + d * 1e-3); c = (xm - r['xc']) * r['qb']; off = xm - st; qb = r['qb']
    sV = math.sqrt(nz['sigma'] ** 2 + nz['delta'] ** 2) * 1e-3
    res = []
    for sl in (np.abs(dU(xm)), np.full_like(xm, abs(dU(r['xc'])))):
        A2 = (sV / sl) ** 2
        p4, p2, p1, p0 = 4 * (c * nz['sG']) ** 2, 4 * A2 * qb ** 2 - c * c, 8 * A2 * qb - 2 * c * off, 4 * A2 - off * off
        P = lambda u: (p4[:, None] * u ** 2 + p2[:, None]) * u ** 2 + p1[:, None] * u + p0[:, None]
        M = np.zeros((len(d), 4, 4)); M[:, 1, 0] = M[:, 2, 1] = M[:, 3, 2] = 1.0
        M[:, 0, 3], M[:, 1, 3], M[:, 2, 3] = -p0 / p4, -p1 / p4, -p2 / p4
        z = np.linalg.eigvals(M); umax = 1.0 / glow
        u = np.where((np.abs(z.imag) < 1e-7 * (1 + np.abs(z.real))) & (z.real > 0), z.real, np.inf)
        u = np.sort(np.minimum(u, umax[:, None]), axis=1)
        lo = np.concatenate([np.zeros((len(d), 1)), u], axis=1); hi = np.concatenate([u, umax[:, None]], axis=1)
        inside = (P(0.5 * (lo + hi)) >= 0) & (hi > lo)
        with np.errstate(divide='ignore'):
            m = np.where(inside, up(1.0 / np.maximum(hi, 1e-300)) - np.where(lo > 0, up(1.0 / np.maximum(lo, 1e-300)), 0.0), 0.0)
        res.append(float(np.sum(w * m.sum(axis=1)) / share))
    return share, res[0], res[1]


def coverage_all(t, reg):
    rows = []
    T = t[t.group.isin(['G1', 'G2', 'G3'])]
    for r in T.to_dict('records'):
        rt = sum(a for a, b in r['ret'])
        if rt < 0.05 - 1e-12:
            continue
        for nz_name in NOISE:
            for t2 in (10, 2):
                r['Dval'] = r['D10'] if t2 == 10 else r['D2']
                rec = dict(id=r['id'], group=r['group'], app=r['app'], soc=r['soc'], noise=nz_name, t1=r['t1'], t2=t2, fr=r['fr'], r=rt, true3=r['true3'], D=r['Dval'])
                for sg, tag in ((1, 'plus'), (-1, 'minus')):               # plus: offset toward the claim
                    rec['share_' + tag], rec['cov_' + tag], rec['covc_' + tag] = cover_exact(r, noise_of(nz_name, t2), reg, sg)
                rows.append(rec)
    return pd.DataFrame(rows)


def passed_slowest(vals, ok, slower_is_larger=True):
    """slowest tested value that passed with every less slow one"""
    v = sorted(vals, reverse=not slower_is_larger)
    last = None
    for x in v:
        if not ok[x]:
            break
        last = x
    return last


def solve_rstar(rs, reach, xc, qb, comp, nz, hold=False):
    """share where |step| x reach = (5 + z90) sigma + 2 delta (appendix A-3), reach linear between neighbours, constant outside"""
    need = (5 + Z90) * nz['sigma'] + 2 * nz['delta']
    f = lambda r: abs(step_mV([r], [comp], xc, qb)) * float(np.interp(r, rs, reach)) - need
    if f(1e-9) > 0:
        return 0.0
    hi = 5.0
    if f(hi) < 0:
        return np.nan
    return brentq(f, 1e-9, hi, xtol=1e-14)


def judge_cell(app, soc, nz_name, t1, t2, src, tr, X, M, COV, reg, t):
    nz = noise_of(nz_name, t2)
    if src == 'p_pub':
        if not hasattr(judge_cell, 'pub'):
            judge_cell.pub = M.set_index(['id', 'noise', 't2'])[['p_drawn', 'p2_drawn']]
        P = lambda i: judge_cell.pub.at[(i, nz_name, t2), 'p_drawn']
        P2 = lambda i: judge_cell.pub.at[(i, nz_name, t2), 'p2_drawn']
    else:
        P = lambda i: X.at[(i, nz_name, t2), src]
        P2 = lambda i: X.at[(i, nz_name, t2), src.replace('p_', 'p2_')]
    res = dict(app=app, soc=soc, noise=nz_name, t1=t1, t2=t2, source=src)
    a = [r for r in tr if not r.true3 and r.group in ('N0', 'N1', 'N4', 'G1', 'G2', 'G3', 'G4', 'G5', 'G6')]
    fa = [r.id for r in a if P(r.id) > P_FALSE]
    res['rule1a'] = not fa
    res['fail_a'] = ' ; '.join(fa)
    res['max_p_1a'] = max(P(r.id) for r in a)
    okr = {v: True for v in RW}; okf = {v: True for v in FW}
    seen_r, seen_f = set(), set()
    for r in tr:
        if r.group in ('N2', 'N3'):
            bad = P(r.id) > P_FALSE
            if r.rw == r.rw:
                seen_r.add(r.rw); okr[r.rw] &= not bad
            else:
                k = min(FW, key=lambda v: abs(math.log(v / r.fw))); seen_f.add(k); okf[k] &= not bad
    assert seen_r == set(RW) and seen_f == set(FW), (seen_r, seen_f)
    res['r_P'] = passed_slowest(RW, okr, True)
    res['f_P'] = passed_slowest(FW, okf, False)
    comp = 'top' if app == 'chg' else 'x0'
    g1 = sorted([(r.ret[0][0], r) for r in tr if r.group == 'G1' and r.fr == 1.0 and r.true3], key=lambda z: z[0])
    rs = [z[0] for z in g1]
    det = [P(z[1].id) >= P_DET for z in g1]
    star = np.nan
    for k in range(len(rs)):
        if all(det[k:]):
            star = rs[k]
            break
    res['r_star'] = star
    reach = [((z[1].D10 if t2 == 10 else z[1].D2) / z[1].step) for z in g1]
    res['r_star_solved'] = solve_rstar(rs, reach, g1[0][1].xc, g1[0][1].qb, reg['x_top'] if app == 'chg' else reg['x0'], nz)
    res['rung3'] = bool(res['rule1a'] and res['r_P'] is not None and res['f_P'] is not None)
    res['readable'] = bool(res['rule1a'] and star <= 0.05 and res['r_P'] is not None and res['r_P'] >= 30 and res['f_P'] is not None and res['f_P'] <= 1.0001e-6)
    n_ = [(P2(r.id), r.id) for r in tr if r.group in ('N0', 'N1', 'N4')]
    res['max_rung2'], res['max_rung2_id'] = max(n_)
    res['rung2'] = bool(res['max_rung2'] <= P_FALSE)
    c = COV[(COV.app == app) & (COV.soc == soc) & (COV.noise == nz_name) & (COV.t1 == t1) & (COV.t2 == t2)]
    m = [(x.cov_minus, x.id) for x in c.itertuples() if x.share_minus >= 0.05]                       # 12-2 item 19: offset against the claim
    w = m + [(x.cov_plus, x.id) for x in c.itertuples() if x.share_plus >= 0.05]                      # 4-5: "always the unfavourable sign"
    res['n_cover'] = len(m)
    res['min_cover'], res['min_cover_id'] = min(m) if m else (np.nan, '')
    res['rung4'] = bool(res['rung3'] and m and res['min_cover'] >= COVER_MIN)
    res['min_cover_worse_sign'] = min(w)[0] if w else np.nan
    res['rung4_worse_sign'] = bool(res['rung3'] and w and res['min_cover_worse_sign'] >= COVER_MIN)
    return res


def _same(a, b):
    na = a is None or (isinstance(a, float) and math.isnan(a))
    nb = b is None or (isinstance(b, float) and math.isnan(b))
    if na or nb:
        return na and nb
    if isinstance(a, (bool, np.bool_)) or isinstance(b, (bool, np.bool_)):
        return bool(a) == bool(b)
    return abs(float(a) - float(b)) <= 1e-9 * max(1.0, abs(float(a)))


def cmp_cells(args, C, out):
    pub = pd.read_csv(os.path.join(args.tables, 'c3c_cells.csv'))
    keys = ['app', 'soc', 'noise', 't1', 't2']
    dis = []
    for src in ('p_exact', 'p_draw', 'p_pub'):
        m = C[C.source == src].merge(pub, on=keys, suffixes=('', '_pub'))
        assert len(m) == len(pub) == 72, (len(m), len(pub))
        for r in m.itertuples():
            for f in ('rule1a', 'r_P', 'f_P', 'r_star', 'readable', 'rung2', 'rung3', 'rung4'):
                a, b = getattr(r, f), getattr(r, f + '_pub')
                if not _same(a, b):
                    dis.append(dict(source=src, app=r.app, soc=r.soc, noise=r.noise, t1=r.t1, t2=r.t2, field=f, mine=a, published=b))
            if src == 'p_exact' and abs(r.r_star_solved - r.r_star_solved_pub) > 1e-7:
                dis.append(dict(source=src, app=r.app, soc=r.soc, noise=r.noise, t1=r.t1, t2=r.t2, field='r_star_solved', mine=r.r_star_solved, published=r.r_star_solved_pub))
        if src == 'p_exact':
            m.to_csv(os.path.join(args.out, 'c3c_cells_compare.csv'), index=False)
            out['cells'] = dict(rstar_solved_max_abs_diff=float((m.r_star_solved - m.r_star_solved_pub).abs().max()),
                                max_rung2_abs_diff=float((m.max_rung2 - m.max_rung2_pub).abs().max()),
                                min_cover_abs_diff_main_where_rung4_matters=float((m.min_cover - m.min_cover_pub)[(m.t1 == 10) & (m.t2 == 10)].abs().max()),
                                n_cover_differs=int((m.n_cover != m.n_cover_pub).sum()))
    D = pd.DataFrame(dis)
    D.to_csv(os.path.join(args.out, 'c3c_cells_disagree.csv'), index=False)
    out['cells']['disagreements'] = len(D)
    out['cells']['disagreement_list'] = [' '.join(str(v) for v in d.values()) for d in dis]
    main = C[(C.t1 == 10) & (C.t2 == 10)]
    out['cells']['main_counts'] = {s: {f: int(main[main.source == s][f].sum()) for f in ('rule1a', 'readable', 'rung2', 'rung3', 'rung4', 'rung4_worse_sign')} for s in ('p_exact', 'p_draw', 'p_pub')}
    out['cells']['readable_by_combo'] = {'t1 %d t2 %d' % k: int(g[g.source == 'p_exact'].readable.sum()) for k, g in C.groupby(['t1', 't2'])}


def slow_compare(args, t, X, reg, out):
    pub = pd.read_csv(os.path.join(args.tables, 'c3c_slow.csv')).set_index(['id', 'noise', 't2'])
    rows = []
    for r in t[t.group.isin(['N2', 'N3'])].itertuples():
        for nz_name in NOISE:
            for t2 in (10, 2):
                nz = noise_of(nz_name, t2)
                D = r.D10 if t2 == 10 else r.D2
                pb = pub.loc[(r.id, nz_name, t2)]
                need = (5 + float(ndtri(P_FALSE))) * nz['sigma']   # the claim-side offset cancels the one inside the threshold

                def f(w, x):                                       # fully rested step when a share w of the connected 0.90 sits at x
                    return r.side * (U(((r.qb - w) * r.xc + w * x) / r.qb) - U(r.xc)) * 1e3 - need
                w = np.nan
                if r.side * (r.xc - r.xhold) > 0:
                    if f(r.qb, r.xhold) > 0:
                        w = brentq(lambda z: f(z, r.xhold), 1e-12, r.qb, xtol=1e-14)
                # variant: with the 'hold' rule, G scaled with the share (G of the truth / 0.05)
                wh = np.nan
                if r.side * (r.xc - r.xhold) > 0:
                    def ph(z):
                        Dz = (U(((r.qb - z) * r.xc + z * r.xhold) / r.qb) - U(r.xc)) * 1e3
                        return p_claim3(Dz, r.G * z / 0.05, nz, r.xc, r.qb, reg, r.app, 'false') - P_FALSE
                    zz = np.geomspace(1e-4, r.qb, 400)
                    vv = np.array([ph(z) for z in zz])
                    k = np.where(vv > 0)[0]
                    if len(k):
                        wh = zz[0] if k[0] == 0 else brentq(ph, zz[k[0] - 1], zz[k[0]], xtol=1e-10)
                # variant: use the composition implied by the computed D of the 0.05 truth (what the slow group really was when pressed)
                xm = float(Uinv(U(r.xc) + D * 1e-3))
                xs = r.xc + (xm - r.xc) * r.qb / 0.05
                wd = np.nan
                if r.side * D > 0:
                    if f(r.qb, xs) > 0:
                        wd = brentq(lambda z: f(z, xs), 1e-12, r.qb, xtol=1e-14)
                rows.append(dict(id=r.id, app=r.app, soc=r.soc, noise=nz_name, t1=r.t1, t2=t2, rw=r.rw, fw=r.fw, D=D,
                                 toward=bool(r.side * D > 0), toward_pub=bool(pb.toward_claim),
                                 p_false=X.at[(r.id, nz_name, t2), 'p_exact'], p_false_pub=pb.p_false,
                                 lagged=bool(r.side * (r.xc - r.xhold) > 0), lagged_pub=bool(pb.lagged),
                                 x_hold=r.xhold, xc=r.xc, x_slow_from_D=xs,
                                 w_F=w, w_F_pub=pb.w_flip, w_F_with_hold=wh, w_F_from_D=wd))
    S = pd.DataFrame(rows)
    S.to_csv(os.path.join(args.out, 'c3c_slow_compare.csv'), index=False)
    both = S.w_F.notna() & S.w_F_pub.notna()
    out['slow'] = dict(rows=len(S), toward_disagree=S.loc[S.toward != S.toward_pub, 'id'].unique().tolist(),
                       lagged_disagree=S.loc[S.lagged != S.lagged_pub, 'id'].unique().tolist(),
                       w_F_both=int(both.sum()), w_F_only_mine=S.loc[S.w_F.notna() & S.w_F_pub.isna(), ['id', 'noise', 't2']].values.tolist(),
                       w_F_only_pub=S.loc[S.w_F.isna() & S.w_F_pub.notna(), ['id', 'noise', 't2']].values.tolist(),
                       w_F_max_abs_diff=float((S.w_F - S.w_F_pub)[both].abs().max()) if both.any() else None,
                       w_F_max_rel_diff=float(((S.w_F - S.w_F_pub) / S.w_F_pub)[both].abs().max()) if both.any() else None)


def detect_compare(args, t, X, reg, out):
    pub = pd.read_csv(os.path.join(args.tables, 'c3c_detect.csv'))
    rows = []
    for p in pub.itertuples():
        nz = noise_of(p.noise, p.t2)
        side_ok = 'top' if p.app == 'chg' else 'x0'
        q = t[(t.app == p.app) & (t.soc == p.soc) & (t.t1 == p.t1) & t.true3]
        if p.kind.startswith('G1'):
            q = q[(q.group == 'G1') & (q.fr == float(p.kind.split()[-1]))]
        elif p.kind.startswith('G5'):
            q = q[(q.group == 'G5') & q.id.str.contains('|' + p.kind.split()[1] + '|', regex=False) & q.id.str.contains('|' + p.kind.split()[2], regex=False)]
        else:
            q = q[(q.group == 'G6') & q.id.str.endswith(p.kind.split()[1])]
        q = q.assign(r=[z[0][0] for z in q.ret]).sort_values('r')
        rec = dict(kind=p.kind, app=p.app, soc=p.soc, noise=p.noise, t1=p.t1, t2=p.t2, n_truths=len(q))
        if len(q):
            D = (q.D10 if p.t2 == 10 else q.D2).values
            pr = [X.at[(i, p.noise, p.t2), 'p_exact'] for i in q.id]
            ps = [X.at[(i, p.noise, p.t2), 'p_draw'] for i in q.id]
            star = [r for k, r in enumerate(q.r) if all(v >= P_DET for v in pr[k:])]
            reach = (D / q.step.values)
            rec.update(r_star_grid=star[0] if star else np.nan,
                       r_star_solved=solve_rstar(list(q.r), list(reach), q.xc.iloc[0], q.qb.iloc[0], reg['x_top'] if side_ok == 'top' else reg['x0'], nz),
                       reach_at_0_05=float(reach[list(q.r).index(0.05)]), p_at_0_05=pr[list(q.r).index(0.05)], p_at_0_05_draw=ps[list(q.r).index(0.05)])
        rec.update(r_star_grid_pub=p.r_star_grid, r_star_solved_pub=p.r_star_solved, reach_pub=p.reach_at_0_05, p_pub=p.p_at_0_05)
        rows.append(rec)
    S = pd.DataFrame(rows)
    S.to_csv(os.path.join(args.out, 'c3c_detect_compare.csv'), index=False)
    g1 = S[S.kind.str.startswith('G1')]
    out['detect'] = dict(rows=len(S), empty=int((S.n_truths == 0).sum()),
                         grid_disagree=[(r.kind, r.app, r.soc, r.noise, r.t1, r.t2, r.r_star_grid, r.r_star_grid_pub) for r in g1.itertuples() if not _same(r.r_star_grid, r.r_star_grid_pub)],
                         solved_max_abs_diff=float((S.r_star_solved - S.r_star_solved_pub).abs().max()),
                         solved_nan_mismatch=int((S.r_star_solved.isna() != S.r_star_solved_pub.isna()).sum()),
                         reach_max_abs_diff=float((S.reach_at_0_05 - S.reach_pub).abs().max()),
                         p_max_abs_diff=float((S.p_at_0_05 - S.p_pub).abs().max()))


def offset_compare(args, t, reg, out):
    pub = pd.read_csv(os.path.join(args.tables, 'c3c_offset.csv'))
    rows = []
    rng = np.random.Generator(np.random.SFC64([MASTER, 79]))
    for p in pub.itertuples():
        r = t[(t.group == 'N0') & (t.app == p.app) & (t.soc == p.soc) & (t.t1 == 10)].iloc[0]
        nz = noise_of(p.noise, 10)
        ex = p_side(r.D10, r.G, r.side * p.offset_mV, r.side, nz, r.xc, r.qb, reg)
        d = r.D10 + r.side * p.offset_mV + nz['sigma'] * rng.standard_normal(NDRAW)
        g = r.G + nz['sG'] * rng.standard_normal(NDRAW)
        dr = float(np.mean((r.side * d > nz['Dcrit']) & ~held(d, g, nz, r.xc, r.qb, reg)))
        ex_plus = p_side(r.D10, r.G, r.side * (p.offset_mV + nz['delta']), r.side, nz, r.xc, r.qb, reg)
        rows.append(dict(app=p.app, soc=p.soc, noise=p.noise, offset_mV=p.offset_mV, mine_exact=ex, mine_draw=dr, pub_draw=p.p_drawn, pub_closed=p.p_closed, mine_exact_with_delta_on_top=ex_plus))
    S = pd.DataFrame(rows)
    S.to_csv(os.path.join(args.out, 'c3c_offset_compare.csv'), index=False)
    s = np.sqrt(np.maximum(S.mine_exact * (1 - S.mine_exact), 1e-12) / NDRAW)
    out['offset'] = dict(rows=len(S), exact_vs_pub_closed_max=float((S.mine_exact - S.pub_closed).abs().max()),
                         pub_draw_beyond_3s=int((((S.pub_draw - S.mine_exact).abs() > 3 * s) & ((S.pub_draw - S.mine_exact).abs() > 0.002)).sum()))


def cover_compare(args, COV, out):
    pub = pd.read_csv(os.path.join(args.tables, 'c3c_cover.csv'))
    m = COV[(COV.t1 == 10) & (COV.t2 == 10)].merge(pub, on=['id', 'app', 'soc', 'noise'], how='outer', indicator=True, suffixes=('', '_pub'))
    m['mine_min'] = m[['cov_plus', 'cov_minus']].min(axis=1)
    for k in ('cov_plus', 'cov_minus', 'covc_plus', 'covc_minus', 'mine_min'):
        m['d_' + k] = m[k] - m.cover
    m['z_pub_vs_exact'] = (m.cover - m.cov_minus) / np.sqrt(np.maximum(m.cov_minus * (1 - m.cov_minus), 1e-12) / m.n)
    m.to_csv(os.path.join(args.out, 'c3c_cover_compare.csv'), index=False)
    q = m[(m._merge == 'both') & (m.n >= 50) & m.cover.notna()]
    z = q[(q.cov_minus > 0.01) & (q.cov_minus < 0.99)]
    out['cover'] = dict(z_rows=len(z), z_mean=float(z.z_pub_vs_exact.mean()), z_sd=float(z.z_pub_vs_exact.std()), z_beyond_3=z[z.z_pub_vs_exact.abs() > 3][['id', 'noise', 'n', 'cover', 'cov_minus', 'z_pub_vs_exact']].values.tolist(),
                        n_vs_share_max_z=float(((q.n / NDRAW - q.share_minus).abs() / np.sqrt(np.maximum(q.share_minus * (1 - q.share_minus), 1e-6) / NDRAW)).max()),
                        rows_pub=len(pub), matched=int((m._merge == 'both').sum()),
                        rows_only_mine=m.loc[m._merge == 'left_only', 'id'].unique().tolist(), rows_only_pub=m.loc[m._merge == 'right_only', 'id'].unique().tolist(),
                        max_abs_diff={k: float(q['d_' + k].abs().max()) for k in ('cov_plus', 'cov_minus', 'covc_plus', 'covc_minus', 'mine_min')},
                        median_abs_diff={k: float(q['d_' + k].abs().median()) for k in ('cov_plus', 'cov_minus', 'covc_plus', 'covc_minus', 'mine_min')})


def flip_table(args, t, X, COV, out):
    """for every cell the probability that a fresh set of 1,000 draws gives another verdict than the exact probabilities"""
    from scipy.stats import binom
    rows = []
    pf = lambda p: float(binom.cdf(50, NDRAW, min(max(p, 0.0), 1.0)))              # 'passes' : share <= 0.05
    pdg = lambda p: float(binom.sf(899, NDRAW, min(max(p, 0.0), 1.0)))             # 'detected' : share >= 0.90
    for (app, soc, t1), g in t.groupby(['app', 'soc', 't1']):
        for nz_name in NOISE:
            for t2 in (10, 2):
                near = []
                def add(what, i, p, pp, lim):
                    q = min(pp, 1 - pp)
                    if q > 1e-4 or abs(p - lim) < 0.02:
                        near.append(dict(app=app, soc=soc, noise=nz_name, t1=t1, t2=t2, what=what, id=i, p_exact=p, limit=lim,
                                         verdict_exact='pass' if ((p <= lim) if what != 'detect' and what != 'rung4 cover' else (p >= lim)) else 'fail',
                                         prob_other_seed_differs=(1 - pp) if ((p <= lim) if what not in ('detect', 'rung4 cover') else (p >= lim)) else pp))
                for r in g.itertuples():
                    p = X.at[(r.id, nz_name, t2), 'p_exact']
                    if not r.true3:
                        add('false claim ' + ('slow' if r.group in ('N2', 'N3') else '1a'), r.id, p, pf(p), P_FALSE)
                    elif r.group == 'G1' and r.fr == 1.0:
                        add('detect', r.id, p, pdg(p), P_DET)
                    if r.group in ('N0', 'N1', 'N4'):
                        p2 = X.at[(r.id, nz_name, t2), 'p2_exact']
                        add('rung2', r.id, p2, pf(p2), P_FALSE)
                c = COV[(COV.app == app) & (COV.soc == soc) & (COV.noise == nz_name) & (COV.t1 == t1) & (COV.t2 == t2)]
                for x in c.itertuples():
                    cv, sh = x.cov_minus, x.share_minus
                    if sh >= 0.05:
                        n = max(int(round(sh * NDRAW)), 1)
                        add('rung4 cover', x.id, cv, float(binom.sf(math.ceil(0.9 * n - 1e-9) - 1, n, cv)), COVER_MIN)
                rows += near
    S = pd.DataFrame(rows)
    S.to_csv(os.path.join(args.out, 'c3c_near_limits.csv'), index=False)
    out['near_limits_rows'] = len(S)


# ------------------------------------------------------------------ C3b
RW_B = [0.3, 1.0, 3.0, 10.0, 30.0, 100.0]
FW_B = [1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6]                # f_w 1 is the reference, f_w 0 is the disconnected group itself
PRED_B = {                                                 # typed from the table of section 3-4 (percent of the slow group's own share)
    'O1': ([19, 58, 88, 100, 100, 100], [9, 22, 45, 74, 100, 100]), 'O2': ([9, 44, 82, 100, 100, 100], [9, 21, 41, 68, 98, 100]),
    'O3': ([4, 32, 75, 99, 100, 100], [9, 21, 38, 64, 95, 100]), 'O4': ([3, 24, 66, 94, 100, 100], [9, 21, 35, 59, 92, 100]),
    'O5': ([4, 37, 78, 99, 100, 100], [9, 21, 38, 64, 95, 100]), 'O6': ([3, 21, 63, 93, 100, 100], [9, 21, 38, 64, 95, 100]),
    'O7': ([3, 18, 74, 100, 100, 100], [9, 21, 34, 53, 87, 100]), 'O10': ([3, 18, 53, 83, 94, 98], [9, 21, 33, 45, 66, 94]),
    'O8': ([3, 18, 53, 83, 94, 98], [9, 21, 33, 45, 65, 88]), 'O9': ([15, 50, 86, 100, 100, 100], [13, 25, 44, 74, 100, 100]),
    'O11': ([0, 11, 39, 83, 100, 100], [6, 18, 33, 56, 89, 100]), 'O12': ([0, 0, 0, 30, 69, 91], [0, 4, 17, 29, 41, 60])}
OPS = ['O%d' % i for i in range(1, 13)]
OP_TEXT = {'O1': '충전 C/10 정전류 → 4.3 V 정전압 (C/100) · 방전 C/5', 'O2': '같은 충전 · 방전 C/10', 'O3': '같은 충전 · 방전 C/20', 'O4': '같은 충전 · 방전 C/40',
           'O5': '같은 충전 · C/10 방전 → 휴지 1 h → C/20', 'O6': '같은 충전 · C/10 방전 → 휴지 10 h → C/20', 'O7': '같은 충전 · C/10 방전 → 3.0 V 유지 (C/100 에서 끊음)',
           'O8': '같은 충전 · C/10 방전 → 2.6 V 24 h 유지', 'O9': '충전 정전압 없음 · C/10 방전', 'O10': '같은 충전 · C/10 방전 → 3.0 V 24 h 유지',
           'O11': '충전과 방전 둘 다 C/40', 'O12': '충전 끝 4.3 V 와 방전 끝 2.6 V 를 둘 다 24 h 유지'}


def interval(vals, y, level):
    """vals ordered from the least slow to the slowest; (less slow side, slower side), nan = outside the tested values"""
    y = np.asarray(y, float)
    if level < 0.9:                                        # first crossing from the less slow side
        k = [i for i in range(len(y)) if y[i] > level]
        if not k:
            return vals[-1], np.nan
        return (np.nan if k[0] == 0 else vals[k[0] - 1]), vals[k[0]]
    k = len(y)                                             # everything slower is at or above 0.95
    while k > 0 and y[k - 1] >= level:
        k -= 1
    return (np.nan if k == 0 else vals[k - 1]), (np.nan if k == len(y) else vals[k])


def part_b(args):
    c = pd.read_csv(os.path.join(args.tables, 'c3b_cycles.csv'))
    out = {}
    main = c[(c.w == 0.1) & (c.scale == 1.0) & c.kind.isin(['rw', 'fw'])]
    ref = main[(main.kind == 'fw') & (main.value == 1.0)].set_index(['op', 'cycle']).Qd
    c = c.copy()
    c['Mw'] = [(1 - q / ref[(o, k)]) / w if (o, k) in ref.index and w > 0 else np.nan for q, o, k, w in zip(c.Qd, c.op, c.cycle, c.w)]
    d = c[c.kind.isin(['rw', 'fw']) & (c.w > 0)]
    out['cycles'] = dict(rows=len(c), runs=int(c.id.nunique()), main_runs=int(main.id.nunique()), M_over_w_max_abs_diff=float((d.Mw - d.M_over_w).abs().max()),
                         CE_max_abs_diff=float((c.Qd / c.Qc - c.CE).abs().max()), errors=int(c.error.notna().sum()))
    # map
    pub = pd.read_csv(os.path.join(args.tables, 'c3b_map.csv'))
    piv = c[(c.scale == 1.0) & c.kind.isin(['rw', 'fw'])].pivot_table(index=['op', 'kind', 'value', 'w'], columns='cycle', values='Mw').reset_index()
    rows = []
    for o in OPS:
        for kind, vals in (('rw', RW_B), ('fw', FW_B)):
            for i, v in enumerate(vals):
                r = piv[(piv.op == o) & (piv.kind == kind) & np.isclose(piv.value, v, rtol=1e-9) & (piv.w == 0.1)].iloc[0]
                r2 = piv[(piv.op == o) & (piv.kind == kind) & np.isclose(piv.value, v, rtol=1e-9) & (piv.w == 0.2)]
                pr = PRED_B[o][0 if kind == 'rw' else 1][i] / 100
                rows.append(dict(op=o, kind=kind, value=v, c1=r[1], c2=r[2], c3=r[3], pred=pr, w02=r2.iloc[0][3] if len(r2) else np.nan))
    A = pd.DataFrame(rows)
    m = A.merge(pub.assign(value=pub.value.astype(float)), on=['op', 'kind'], how='inner', suffixes=('', '_pub'))
    m = m[np.isclose(m.value, m.value_pub, rtol=1e-9)]
    out['map'] = dict(rows=len(m), rows_pub=len(pub), max_abs_diff=float(max((m.c1 - m.M_over_w_1).abs().max(), (m.c2 - m.M_over_w_2).abs().max(), (m.c3 - m.M_over_w_3).abs().max())),
                      w02_max_abs_diff=float((m.w02 - m.M_over_w_3_w02).abs().max()), w02_mismatch_nan=int((m.w02.isna() != m.M_over_w_3_w02.isna()).sum()),
                      predicted_typed_from_doc_differs=m.loc[(m.pred - m.predicted).abs() > 1e-9, ['op', 'kind', 'value', 'pred', 'predicted']].values.tolist(),
                      above_one_max=float(A[['c1', 'c2', 'c3']].max().max()),
                      largest_miss_pp={k: float((g.c3.clip(upper=1.0) - g.pred).abs().max() * 100) for k, g in A.groupby('kind')},
                      largest_miss_pp_unclipped={k: float((g.c3 - g.pred).abs().max() * 100) for k, g in A.groupby('kind')},
                      largest_miss_pp_where={k: ' '.join(str(z) for z in g.loc[(g.c3.clip(upper=1.0) - g.pred).abs().idxmax(), ['op', 'value', 'c3', 'pred']]) for k, g in A.groupby('kind')})
    m.to_csv(os.path.join(args.out, 'c3b_map_compare.csv'), index=False)
    # crossings
    pubx = pd.read_csv(os.path.join(args.tables, 'c3b_crossings.csv'))
    rows = []
    for (o, kind), g in A.groupby(['op', 'kind'], sort=False):
        for cy in (1, 2, 3):
            for lv in (0.05, 0.5, 0.95):
                a, b = interval(list(g.value), g['c%d' % cy], lv)
                y = g['c%d' % cy].values
                # nearest distance of a tested value to the level (how close the interval is to moving)
                rows.append(dict(op=o, kind=kind, cycle=cy, level=lv, less_slow=a, slower=b, nearest_to_level=float(np.min(np.abs(y - lv))), nearest_value=float(g.value.values[np.argmin(np.abs(y - lv))]),
                                 monotone=bool(np.all(np.diff(y) >= 0))))
    B = pd.DataFrame(rows)
    x = B.merge(pubx, on=['op', 'kind', 'cycle', 'level'], suffixes=('', '_pub'), how='outer', indicator=True)
    x['same'] = [_same(a, b) and _same(p, q) for a, b, p, q in zip(x.less_slow, x.less_slow_pub, x.slower, x.slower_pub)]
    x.to_csv(os.path.join(args.out, 'c3b_crossings_compare.csv'), index=False)
    out['crossings'] = dict(rows=len(B), rows_pub=len(pubx), all_matched=bool((x._merge == 'both').all()), different=x.loc[~x.same, ['op', 'kind', 'cycle', 'level', 'less_slow', 'slower', 'less_slow_pub', 'slower_pub']].values.tolist(),
                            closest_to_a_level=x.sort_values('nearest_to_level')[['op', 'kind', 'cycle', 'level', 'nearest_value', 'nearest_to_level']].head(12).values.tolist())
    # sentences, third cycle, cautious ends (sentence 1: less slow end, 3: slower end, 2: tested values that surely lie between)
    S = []
    X3 = B[B.cycle == 3].set_index(['op', 'kind', 'level'])
    F = lambda v: '%g' % v
    nan = lambda v: v != v
    for o in OPS:
        g = {k: A[(A.op == o) & (A.kind == k)] for k in ('rw', 'fw')}
        r05, f05 = X3.loc[(o, 'rw', 0.05)], X3.loc[(o, 'fw', 0.05)]
        r95, f95 = X3.loc[(o, 'rw', 0.95)], X3.loc[(o, 'fw', 0.95)]
        r1 = None if nan(r05.less_slow) else r05.less_slow
        f1 = 1.0 if nan(f05.less_slow) else f05.less_slow     # f_w 1 is a tested grid point with M = 0, so it is the less slow end
        s3r = None if nan(r95.slower) else r95.slower
        s3f = None if nan(f95.slower) else f95.slower
        y1r, y1f = 100 * g['rw'].c3.iloc[0], 100 * g['fw'].c3.iloc[0]
        if r1:
            s1 = ('이 truth 에서 [%s] 뒤에도 남는 손실은 접촉 저항이 %s Ω m² 를 넘는 (또는 접촉 면적 배율이 %s 보다 작은) 느린 입자 · 끊긴 입자 · 죽은 입자에서만 나온다 (그보다 덜 느린 입자가 내는 것은 제 몫의 5 %% 아래다).'
                  % (OP_TEXT[o], F(r1), F(f1)))
            if f1 == 1.0:
                s1 += ' ※ 면적 배율 쪽은 아무것도 걸러 주지 못한다 — 0.1 에서 이미 제 몫의 %.1f %% 라 덜 느린 끝이 1 이다. 이 괄호를 빼면 문장이 틀린다.' % y1f
        else:
            s1 = '쓰지 않는다 — 시험한 가장 덜 느린 값 (0.3 Ω m² · 배율 0.1) 이 이미 제 몫의 %.0f · %.0f %% 를 내서, 댈 수 있는 끝이 0 과 1 뿐이다.' % (y1r, y1f)
        mid = {k: [v for v, y in zip(z.value, z.c3) if 0.05 < y < 0.95] for k, z in g.items()}
        s2 = '접촉 저항 %s Ω m² (또는 접촉 면적 배율 %s) 의 느린 입자는 제 몫의 일부만 손실로 낸다 (시험한 값 가운데 확실히 5–95 %% 사이인 것).' % (
            '–'.join(F(v) for v in (mid['rw'][0], mid['rw'][-1])) if len(mid['rw']) > 1 else F(mid['rw'][0]), '–'.join(F(v) for v in (mid['fw'][0], mid['fw'][-1])) if len(mid['fw']) > 1 else F(mid['fw'][0]))
        use3 = ' (또는 '.join(x for x in (('접촉 저항이 %s Ω m² 이상인' % F(s3r)) if s3r else None, ('접촉 면적 배율이 %s 이하인' % F(s3f)) if s3f else None) if x) + (')' if (s3r and s3f) else '')
        no3 = ([] if s3r else ['저항형에는 쓰지 않는다 (100 Ω m² 에서 %.0f %%)' % (100 * g['rw'].c3.iloc[-1])]) + ([] if s3f else ['반응형에는 쓰지 않는다 (10⁻⁶ 에서 %.0f %%)' % (100 * g['fw'].c3.iloc[-1])])
        s3 = ((use3 + ' 느린 입자는 이 절차로는 (세 번째 사이클에서) 끊긴 입자와 구별되지 않는다.') if use3 else '쓰지 않는다.') + ((' ※ ' + ' · '.join(no3)) if no3 else '')
        S.append(dict(op=o, procedure=OP_TEXT[o], r05='%s–%s' % (r05.less_slow, r05.slower), r50='%s–%s' % (X3.loc[(o, 'rw', 0.5)].less_slow, X3.loc[(o, 'rw', 0.5)].slower), r95='%s–%s' % (r95.less_slow, r95.slower),
                      f05='%s–%s' % (f05.less_slow, f05.slower), f50='%s–%s' % (X3.loc[(o, 'fw', 0.5)].less_slow, X3.loc[(o, 'fw', 0.5)].slower), f95='%s–%s' % (f95.less_slow, f95.slower),
                      s1_r=r1, s1_f=f1, s2_r='–'.join(F(v) for v in mid['rw']), s2_f='–'.join(F(v) for v in mid['fw']), s3_r=s3r, s3_f=s3f, sentence1=s1, sentence2=s2, sentence3=s3))
    # drift of the 95 % edge from cycle to cycle : how many more cycles until a value now at or above 0.95 falls below it (straight line)
    dr = A[(A.c3 >= 0.95) & (A.c3 < A.c2 - 1e-3)].copy(); dr['per_cycle'] = dr.c3 - dr.c2; dr['more_cycles_to_0_95'] = (dr.c3 - 0.95) / -dr.per_cycle
    dr.to_csv(os.path.join(args.out, 'c3b_drift_of_95_edge.csv'), index=False)
    out['drift_95_edge_within_3_more_cycles'] = dr[dr.more_cycles_to_0_95 <= 3][['op', 'kind', 'value', 'c1', 'c2', 'c3', 'more_cycles_to_0_95']].values.tolist()
    ed = B.pivot_table(index=['op', 'kind', 'level'], columns='cycle', values='slower', dropna=False)
    out['intervals_that_move_between_cycles'] = [list(k) + [float(ed.loc[k, c_]) for c_ in (1, 2, 3)] for k in ed.index if not (_same(ed.loc[k, 1], ed.loc[k, 2]) and _same(ed.loc[k, 2], ed.loc[k, 3]))]
    S = pd.DataFrame(S)
    S.to_csv(os.path.join(args.out, 'c3b_sentences.csv'), index=False)
    # section 7 (2a)/(2b): reference runs
    k = c[c.value.eq(1.0) & c.kind.eq('fw') & c.w.eq(0.1)].set_index(['op', 'cycle']).Qd
    z = c[c.value.eq(0.0) & c.kind.eq('fw') & c.w.eq(0.1)].set_index(['op', 'cycle']).Qd
    ot = c[~c.kind.isin(['rw', 'fw'])]
    chk = []
    for r in ot.itertuples():
        t_ = k.get((r.op, r.cycle)) if r.scale == 1.0 else z.get((r.op, r.cycle))
        chk.append(dict(id=r.id, op=r.op, cycle=r.cycle, kind=r.kind, scale=r.scale, Qd=r.Qd, twin=t_, diff_raw=r.Qd - t_, diff_09=0.9 * r.Qd - t_))
    pd.DataFrame(chk).to_csv(os.path.join(args.out, 'c3b_reference_runs.csv'), index=False)
    out['fw0_equals_share_M_over_w'] = float((c[(c.kind == 'fw') & (c.value == 0) & (c.w == 0.1)].Mw).min()), float((c[(c.kind == 'fw') & (c.value == 0) & (c.w == 0.1)].Mw).max())
    out['n_reference_rows'] = len(chk)
    json.dump(out, open(os.path.join(args.out, 'c3b_compare_summary.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 40); pd.set_option('display.max_columns', 30)
    print(S[['op', 'r05', 'r50', 'r95', 'f05', 'f50', 'f95', 's1_r', 's1_f', 's3_r', 's3_f']].to_string())
    print(pd.DataFrame(chk).to_string())


# ------------------------------------------------------------------ C3d
DOC_D = {  # typed from section 4-9 : (min z, n z>=5) none / free, n '가른다' none / free
    (1e-4, 1e-4): (97.6, 48, 41.1, 48, 48, 48), (1e-4, 1e-3): (9.8, 48, 4.1, 34, 48, 48), (1e-3, 1e-4): (31.1, 48, 12.5, 48, 48, 48),
    (1e-3, 1e-3): (3.1, 40, 1.3, 28, 37, 30), (1e-2, 1e-4): (9.8, 48, 2.5, 36, 6, 6), (1e-2, 1e-3): (0.98, 28, 0.25, 16, 4, 2)}


def part_d(args):
    base = args.c1 or os.path.normpath(os.path.join(args.tables, '..', '..', 'c1_20261124', 'run6_tables'))
    z = pd.read_csv(os.path.join(base, 'c1a_zmap.csv')); v = pd.read_csv(os.path.join(base, 'c1a_verdicts.csv'))
    pub = pd.read_csv(os.path.join(args.tables, 'c3d_stored.csv'))
    out = {}
    # which grid steps are the losses 0.159 and 0.293 ?  f = 2^(-k/4) at k 2,4,8 (0.7071, 0.5, 0.25) -> loss 1 - 2^(-k/4)
    kk = v[['k', 'f']].drop_duplicates().sort_values('k')
    out['k_to_factor'] = {int(a): float(b) for a, b in kk.values}
    fk = {int(k): 2 ** (-k / 4) for k in range(9)}
    out['loss_by_k'] = {k: round(1 - f, 4) for k, f in fk.items()}
    k159 = min(fk, key=lambda k: abs(1 - fk[k] - 0.159)); k293 = min(fk, key=lambda k: abs(1 - fk[k] - 0.293))
    out['k_used'] = dict(loss_0_159=k159, loss_0_293=k293)
    rows = []
    for (dt, sv), want in DOC_D.items():
        rec = dict(dt_s=dt, sigma_V=sv)
        for j, dr in enumerate(('none', 'free')):
            a = z[(z.k == k159) & np.isclose(z.dt_s, dt) & np.isclose(z.sigma_V, sv) & (z.dR0 == dr)]
            b = v[(v.k == k293) & np.isclose(v.dt_s, dt) & np.isclose(v.sigma_V, sv) & (v.dR0 == dr)]
            rec['cells_' + dr] = a.cell.nunique(); rec['min_z_' + dr] = a.z.min(); rec['n_z5_' + dr] = int((a.z >= 5).sum())
            rec['loss_at_z5_' + dr] = (1 - fk[k159]) * 5 / a.z.min()
            rec['verdict_cells_' + dr] = b.cell.nunique(); rec['n_told_' + dr] = int((b.verdict == '가른다').sum())
            rec['n_border_' + dr] = int((b.verdict == '경계').sum()); rec['n_not_' + dr] = int((b.verdict == '못 가른다').sum())
            # recount of the C1 rule itself: z >= 5 and the time constant visible
            rec['n_rule_' + dr] = int(((b.z >= 5) & b.feature_pass.astype(bool)).sum())
            # ratio of z between the two losses
            q = z[(z.k == k293) & np.isclose(z.dt_s, dt) & np.isclose(z.sigma_V, sv) & (z.dR0 == dr)].set_index('cell').z / a.set_index('cell').z
            rec['z_ratio_min_' + dr], rec['z_ratio_max_' + dr] = float(q.min()), float(q.max())
        w = want
        rec['doc_min_z'] = '%s / %s' % (w[0], w[2]); rec['doc_n'] = '%d/%d' % (w[1], w[3]); rec['doc_told'] = '%d/%d' % (w[4], w[5])
        sig = lambda x, y: abs(x - y) <= 0.5 * 10 ** (-len(str(y).split('.')[1])) * 1.0001
        rec['doc_ok'] = bool(sig(rec['min_z_none'], w[0]) and sig(rec['min_z_free'], w[2]) and rec['n_z5_none'] == w[1] and rec['n_z5_free'] == w[3] and rec['n_told_none'] == w[4] and rec['n_told_free'] == w[5])
        rows.append(rec)
    A = pd.DataFrame(rows)
    m = A.merge(pub, on=['dt_s', 'sigma_V'], suffixes=('', '_pub'))
    d = {}
    for cc in ('cells_none', 'min_z_none', 'n_z5_none', 'loss_at_z5_none', 'cells_free', 'min_z_free', 'n_z5_free', 'loss_at_z5_free', 'verdict_cells_none', 'n_told_none', 'verdict_cells_free', 'n_told_free'):
        d[cc] = float((m[cc] - m[cc + '_pub']).abs().max())
    m.to_csv(os.path.join(args.out, 'c3d_compare.csv'), index=False)
    out['rows'] = len(m); out['max_abs_diff_by_column'] = d; out['doc_rows_ok'] = A.doc_ok.tolist(); out['pub_same_as_design'] = pub.same_as_design.tolist()
    out['stored_verdict_equals_rule'] = bool(((A.n_rule_none == A.n_told_none) & (A.n_rule_free == A.n_told_free)).all())
    # does the stored z of the verdict file agree with the zmap at the same k ?
    j = v.merge(z, on=['cell', 'k', 'dt_s', 'sigma_V', 'dR0'], suffixes=('', '_map'))
    out['z_in_both_files_max_rel_diff'] = float(((j.z - j.z_map).abs() / j.z_map.abs().clip(lower=1e-300)).max())
    json.dump(out, open(os.path.join(args.out, 'c3d_compare_summary.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 60)
    print(A.T.to_string())


# ------------------------------------------------------------------ C3c : closeness to the limits and other readings
def _pass_false(p, n=NDRAW):
    from scipy.stats import binom
    return float(binom.cdf(int(math.floor(P_FALSE * n + 1e-9)), n, min(max(p, 0.0), 1.0)))


def _pass_det(p, lim, n):
    from scipy.stats import binom
    return float(binom.sf(int(math.ceil(lim * n - 1e-9)) - 1, n, min(max(p, 0.0), 1.0)))


def part_c_alt(args):
    reg = registered(args)
    t = load_truths(args)
    pubcells = pd.read_csv(os.path.join(args.tables, 'c3c_cells.csv')).set_index(['app', 'soc', 'noise', 't1', 't2'])
    rows = []; near = []; cov_rows = []
    combos = [(10, 10), (10, 2), (2, 10), (2, 2)]
    for app in ('chg', 'dis'):
        for soc in (0.8, 0.5, 0.2):
            for nn in NOISE:
                for t1, t2 in combos:
                    nz = noise_of(nn, t2)
                    q = t[(t.app == app) & (t.soc == soc) & (t.t1 == t1)].copy()
                    q['Dval'] = q.D10 if t2 == 10 else q.D2
                    q['p'] = [p_claim3(r.Dval, r.G, nz, r.xc, r.qb, reg, app, 'detect' if r.true3 else 'false') for r in q.itertuples()]
                    pb = pubcells.loc[(app, soc, nn, t1, t2)]
                    rec = dict(app=app, soc=soc, noise=nn, t1=t1, t2=t2)
                    # rule 1a
                    one = q[~q.true3 & ~q.group.isin(['N2', 'N3'])]
                    pa = float(np.prod([_pass_false(p) for p in one.p]))
                    rec['max_p_1a'] = float(one.p.max()); rec['P_1a_pass'] = pa
                    # r_P, f_P : distribution over seeds
                    def chain(vals, col, larger, with_n3=True):
                        cur = 1.0; dist = {}; last = 'none'; exact = None; stop = False
                        for v in sorted(vals, reverse=not larger):
                            z = q[np.isclose(q[col].astype(float), v, rtol=1e-6) & (q.group.isin(['N2', 'N3']) if with_n3 else q.group.eq('N2'))]
                            ps = float(np.prod([_pass_false(p) for p in z.p]))
                            dist[last] = cur * (1 - ps); cur *= ps; last = v
                            if not stop and (z.p <= P_FALSE).all():
                                exact = v
                            else:
                                stop = True
                        dist[last] = cur
                        return exact, dist
                    rP, dr = chain(RW, 'rw', True); fP, df_ = chain(FW, 'fw', False)
                    rec['r_P'] = rP; rec['f_P'] = fP; rec['r_P_pub'] = pb.r_P; rec['f_P_pub'] = pb.f_P
                    rec['P_seed_other_r_P'] = 1 - dr[rP]; rec['P_seed_other_f_P'] = 1 - df_[fP]
                    rec['r_P_without_N3'] = chain(RW, 'rw', True, False)[0]; rec['f_P_without_N3'] = chain(FW, 'fw', False, False)[0]
                    # detection
                    g1 = q[(q.group == 'G1') & (q.fr == 1.0) & q.true3].copy(); g1['r'] = [z[0][0] for z in g1.ret]; g1 = g1.sort_values('r')
                    pdet = [_pass_det(p, P_DET, NDRAW) for p in g1.p]
                    star = [r for k, r in enumerate(g1.r) if (g1.p.values[k:] >= P_DET).all()]
                    rec['r_star'] = star[0] if star else np.nan; rec['r_star_pub'] = pb.r_star
                    k05 = [k for k, r in enumerate(g1.r) if r >= 0.05 - 1e-12]
                    P05 = float(np.prod([pdet[k] for k in k05]))
                    P_r30 = sum(v for k, v in dr.items() if k != 'none' and k >= 30); P_f6 = df_.get(1e-6, 0.0)
                    Pread = pa * P05 * P_r30 * P_f6
                    rec['readable'] = bool(rec['max_p_1a'] <= P_FALSE and star and star[0] <= 0.05 and rP is not None and rP >= 30 and fP is not None and fP < 1.1e-6)
                    rec['readable_pub'] = bool(pb.readable); rec['P_seed_readable'] = Pread
                    rec['rung3'] = bool(rec['max_p_1a'] <= P_FALSE and rP is not None and fP is not None); rec['rung3_pub'] = bool(pb.rung3)
                    rec['P_seed_rung3'] = pa * (1 - dr['none']) * (1 - df_['none'])
                    # rung 2 alone
                    n_ = q[q.group.isin(['N0', 'N1', 'N4'])]
                    p2 = [p_claim2(r.Dval, r.G, nz, r.xc, r.qb, reg) for r in n_.itertuples()]
                    rec['max_p_rung2'] = max(p2); rec['rung2'] = bool(max(p2) <= P_FALSE); rec['rung2_pub'] = bool(pb.rung2)
                    rec['P_seed_rung2'] = float(np.prod([_pass_false(p) for p in p2])); rec['rung2_rests_on_N4'] = bool((n_.group == 'N4').any())
                    # rung 4 under several readings
                    c = q[q.group.isin(['G1', 'G2', 'G3'])].copy(); c['rt'] = [sum(a for a, b in z) for z in c.ret]; c = c[c.rt >= 0.05 - 1e-12]
                    res = {}
                    for i, r in enumerate(c.to_dict('records')):
                        for sg in (-1, 1):
                            sh, c1, c2 = cover_exact(r, nz, reg, sg)
                            res[(r['id'], sg, 'xm')] = (sh, c1); res[(r['id'], sg, 'xc')] = (sh, c2)
                        cov_rows.append(dict(id=r['id'], app=app, soc=soc, noise=nn, t1=t1, t2=t2, fr=r['fr'], share_against=res[(r['id'], -1, 'xm')][0], cover_against=res[(r['id'], -1, 'xm')][1],
                                             share_toward=res[(r['id'], 1, 'xm')][0], cover_toward=res[(r['id'], 1, 'xm')][1]))
                    def r4(signs, only1=False, sl='xm', minshare=0.05):
                        mn = np.inf; who = ''; P = 1.0; n = 0
                        for r in c.to_dict('records'):
                            if only1 and r['fr'] == 0.1:
                                continue
                            for sg in signs:
                                sh, cv = res[(r['id'], sg, sl)]
                                if sh >= minshare:
                                    n += 1
                                    P *= _pass_det(cv, COVER_MIN, max(int(round(sh * NDRAW)), 1))
                                    if cv < mn:
                                        mn, who = cv, r['id']
                        ok = bool(rec['rung3'] and n > 0 and mn >= COVER_MIN)
                        return ok, (mn if n else np.nan), who, (P * rec['P_seed_rung3'] if n else 0.0), n
                    for nm, a in (('published reading (offset against the claim)', ((-1,),)), ('worse of the two offset signs', ((-1, 1),)), ('offset against, f_r 1 only', ((-1,), True)),
                                  ('worse sign, f_r 1 only', ((-1, 1), True)), ('offset against, slope at x_c', ((-1,), False, 'xc')), ('offset against, every truth counted', ((-1,), False, 'xm', 1e-5))):
                        ok, mn, who, P, n = r4(*a)
                        rec['rung4 | ' + nm] = ok; rec['mincov | ' + nm] = mn; rec['who | ' + nm] = who; rec['P_seed | ' + nm] = P; rec['n | ' + nm] = n
                    z = [res[(i, -1, 'xm')] for i in c.id if res[(i, -1, 'xm')][0] >= 0.05]
                    rec['pooled_cover'] = float(sum(a * b for a, b in z) / sum(a for a, b in z)) if z else np.nan
                    rec['rung4 | pooled'] = bool(rec['rung3'] and z and rec['pooled_cover'] >= COVER_MIN)
                    rec['rung4_pub'] = bool(pb.rung4); rec['min_cover_pub'] = pb.min_cover
                    rows.append(rec)
    A = pd.DataFrame(rows)
    A.to_csv(os.path.join(args.out, 'c3c_verdict_stability.csv'), index=False)
    pd.DataFrame(cov_rows).to_csv(os.path.join(args.out, 'c3c_cover_exact.csv'), index=False)
    pd.set_option('display.width', 260); pd.set_option('display.max_columns', 80); pd.set_option('display.max_rows', 400); pd.set_option('display.max_colwidth', 40)
    f = lambda x: '%.3g' % x
    print(A[['app', 'soc', 'noise', 't1', 't2', 'max_p_1a', 'P_1a_pass', 'r_P', 'r_P_pub', 'P_seed_other_r_P', 'f_P', 'f_P_pub', 'P_seed_other_f_P', 'r_P_without_N3', 'f_P_without_N3', 'r_star', 'r_star_pub', 'readable', 'readable_pub', 'P_seed_readable']].to_string(float_format=f))
    print(A[['app', 'soc', 'noise', 't1', 't2', 'rung3', 'rung3_pub', 'P_seed_rung3', 'rung2', 'rung2_pub', 'max_p_rung2', 'P_seed_rung2', 'rung2_rests_on_N4']].to_string(float_format=f))
    for nm in ('published reading (offset against the claim)', 'worse of the two offset signs', 'offset against, f_r 1 only', 'worse sign, f_r 1 only', 'offset against, slope at x_c', 'offset against, every truth counted'):
        print('\n== rung 4 :', nm)
        x = A[(A.t1 == 10) & (A.t2 == 10)][['app', 'soc', 'noise', 'rung4_pub', 'min_cover_pub', 'rung4 | ' + nm, 'mincov | ' + nm, 'who | ' + nm, 'P_seed | ' + nm, 'n | ' + nm]]
        print(x.to_string(float_format=f)); print('main cells true:', int(x['rung4 | ' + nm].sum()), 'published', int(x.rung4_pub.sum()))
    x = A[(A.t1 == 10) & (A.t2 == 10)]
    print('\n== rung 4 : pooled over the truths of a cell'); print(x[['app', 'soc', 'noise', 'rung4_pub', 'pooled_cover', 'rung4 | pooled']].to_string(float_format=f)); print('main cells true:', int(x['rung4 | pooled'].sum()))


# ------------------------------------------------------------------ further checks (consistency with the document, margins)
DOC_SLOW_D = {('chg', .8): [0, -1.7, -12.8, -11.9, .2, -4.4, -11.4, -21.5, -34.9], ('chg', .5): [0, -2.2, -6.1, .9, 11.8, -6.6, -15.8, -20.2, -11.5],
              ('chg', .2): [0, -1.0, -.1, 8.8, 18.5, -5.9, -7.1, -7.1, .2], ('dis', .8): [0, .2, -2.1, -17.1, -35.7, 2.9, -.4, -8.3, -27.6],
              ('dis', .5): [0, .7, 3.1, -2.6, -12.7, 2.8, 7.3, 6.7, -6.1], ('dis', .2): [.1, 2.1, 7.8, 5.8, -1.3, 5.0, 10.1, 13.3, 4.9]}
DOC_RP = {('chg', .8): (100, 100, 100), ('chg', .5): (10, 30, 30), ('chg', .2): (10, 10, 10), ('dis', .8): (3, 3, 10), ('dis', .5): (10, 10, 30), ('dis', .2): (30, 30, 100)}
DOC_FP = {('chg', .8): (1e-6,) * 3, ('chg', .5): (1e-6,) * 3, ('chg', .2): (1e-6,) * 3, ('dis', .8): (1e-2, 1e-3, 1e-3), ('dis', .5): (1e-4,) * 3, ('dis', .2): (1e-6,) * 3}
DOC_READ = {('chg', .8, '낙관'), ('chg', .8, '보통'), ('chg', .5, '보통'), ('chg', .5, '비관'), ('dis', .2, '낙관'), ('dis', .2, '보통')}
DOC_RSTAR = {'chg': {'낙관': (.28, .18, .14), '보통': (1.29, .80, .62), '비관': (5.2, 3.1, 2.5)}, 'dis': {'낙관': (.07, .17, .52), '보통': (.32, .79, 2.39), '비관': (1.3, 3.3, 10)}}


def part_c_extra(args):
    reg = registered(args); t = load_truths(args); W = reg['x0'] - reg['x_top']; out = {}
    t['step'] = [step_mV([w for w, s in r], [s for w, s in r], x, q) if r else 0.0 for r, x, q in zip(t.ret, t.xc, t.qb)]
    t['r'] = [sum(w for w, s in r) for r in t.ret]
    t['rem'] = [sum(w * ((s - reg['x_top']) if ap == 'chg' else (reg['x0'] - s)) for w, s in r) / W for r, ap in zip(t.ret, t.app)]
    g = t[t.group.isin(['G1', 'G2', 'G3', 'G4']) & (t.fr == 1)]
    out['ledger_check_section7_2d'] = dict(rows=len(g), G_full_minus_r=float((g.G - g.r).abs().max()), G_rem_minus_formula=float((g.Grem - g.rem).abs().max()), Qa_minus_Qb_minus_G=float((t.Qa - t.Qb - t.G).abs().max()))
    q = t[t.group == 'G1']
    for fr in (1.0, 0.1):
        z = q[q.fr == fr]
        out['reach_G1_fr%g' % fr] = dict(h2=[float((z.D2 / z.step).min()), float((z.D2 / z.step).max())], h10=[float((z.D10 / z.step).min()), float((z.D10 / z.step).max())])
    for R_ in ('R0.5', 'R2.0'):
        z = t[(t.group == 'G5') & t.id.str.contains(R_, regex=False)]
        out['reach_G5_' + R_] = dict(h2=[float((z.D2 / z.step).min()), float((z.D2 / z.step).max())], h10=[float((z.D10 / z.step).min()), float((z.D10 / z.step).max())], G=[float(z.G.min()), float(z.G.max())])
    pub = pd.read_csv(os.path.join(args.tables, 'c3c_rates.csv'))
    out['published_worst_drawn_minus_closed'] = [float((pub.p_drawn - pub.p_closed).abs().max()), json.load(open(os.path.join(args.tables, 'c3c_judge_summary.json')))['worst_drawn_minus_closed']]
    # prediction tables of 4-8, typed from the document
    rows = []
    for (ap, s), v in DOC_SLOW_D.items():
        q = t[(t.group == 'N2') & (t.app == ap) & (t.soc == s) & (t.t1 == 10)]
        for k, x in enumerate(v):
            d = q[np.isclose(q.rw, RW[k])].iloc[0] if k < 5 else q[np.isclose(q.fw, FW[k - 5], rtol=1e-6)].iloc[0]
            rows.append((ap, s, d.id, x, d.D10, d.D10 - x))
    S = pd.DataFrame(rows, columns=['app', 'soc', 'id', 'doc_mV', 'D10_mV', 'diff'])
    out['slow_D_vs_doc_max_mV'] = float(S['diff'].abs().max())
    S.to_csv(os.path.join(args.out, 'c3c_slow_vs_doc_prediction.csv'), index=False)
    pr = pd.read_csv(os.path.join(args.tables, 'c3c_against_prediction.csv'))
    bad = []
    for r in pr.itertuples():
        k = list(NOISE).index(r.noise)
        if not (_same(r.r_P_pred, DOC_RP[(r.app, r.soc)][k]) and _same(r.f_P_pred, DOC_FP[(r.app, r.soc)][k]) and bool(r.readable_pred) == ((r.app, r.soc, r.noise) in DOC_READ)):
            bad.append((r.app, r.soc, r.noise))
    out['prediction_columns_not_as_in_doc'] = bad
    out['cells_where_result_differs_from_prediction'] = [(r.app, r.soc, r.noise, r.r_P, r.r_P_pred, r.f_P, r.f_P_pred, r.readable, r.readable_pred) for r in pr.itertuples() if not (_same(r.r_P, r.r_P_pred) and _same(r.f_P, r.f_P_pred) and r.readable == r.readable_pred)]
    C = pd.read_csv(os.path.join(args.tables, 'c3c_cells.csv')); C = C[(C.t1 == 10) & (C.t2 == 10)]
    out['rstar_solved_vs_doc_max_pct_points'] = float(max(abs(x.r_star_solved * 100 - DOC_RSTAR[x.app][x.noise][[.8, .5, .2].index(x.soc)]) for x in C.itertuples()))
    # margins of the slow groups: D against the D at which the claim probability is 0.05
    rows = []
    for r in t[t.group.isin(['N2', 'N3'])].itertuples():
        for nn in NOISE:
            for t2 in (10, 2):
                nz = noise_of(nn, t2); D = r.D10 if t2 == 10 else r.D2; lim = (5 + float(ndtri(P_FALSE))) * nz['sigma']
                rows.append((r.id, r.app, r.soc, nn, r.t1, t2, D, lim, r.side * D - lim, (r.side * D - lim) / lim, p_claim3(D, r.G, nz, r.xc, r.qb, reg, r.app, 'false')))
    S = pd.DataFrame(rows, columns=['id', 'app', 'soc', 'noise', 't1', 't2', 'D_mV', 'D_at_5_percent_mV', 'margin_mV', 'margin_rel', 'p_exact'])
    S.to_csv(os.path.join(args.out, 'c3c_slow_margins.csv'), index=False)
    m = S[(S.t1 == 10) & (S.t2 == 10) & (S.margin_rel.abs() < 0.5)].sort_values('margin_rel', key=abs)
    out['closest_slow_truths_main'] = m[['id', 'noise', 'D_mV', 'D_at_5_percent_mV', 'p_exact']].values.tolist()
    # smallest slow share w_F against what the computed 0.05 truth does
    p = os.path.join(args.out, 'c3c_slow_compare.csv')
    if os.path.exists(p):
        w = pd.read_csv(p); w = w[(w.t1 == 10) & (w.t2 == 10) & w.w_F_pub.notna()]
        w['fails'] = w.p_false > 0.05
        x = w[((w.w_F_pub < 0.05) & ~w.fails) | ((w.w_F_pub > 0.05) & w.fails)]
        out['w_F_contradicts_the_computed_truth'] = x[['id', 'noise', 'D', 'p_false', 'w_F_pub', 'w_F_from_D']].values.tolist()
        q = (w.w_F_from_D / w.w_F_pub)
        out['w_F_from_D_over_published'] = [float(q.min()), float(q.median()), float(q.max())]
    # pooled reading of the fourth rung, from the published coverage table
    cv = pd.read_csv(os.path.join(args.tables, 'c3c_cover.csv')); cv = cv[cv.n >= 50]
    rows = []
    for k, z in cv.groupby(['app', 'soc', 'noise'], sort=False):
        c = C[(C.app == k[0]) & (C.soc == k[1]) & (C.noise == k[2])].iloc[0]
        one = z[~z.id.str.endswith('fr0.1')]
        rows.append(dict(app=k[0], soc=k[1], noise=k[2], truths=len(z), min_cover=z.cover.min(), min_cover_fr1_only=one.cover.min(), pooled=float((z.n * z.cover).sum() / z.n.sum()), rung4_pub=bool(c.rung4),
                         min_as_published=bool(abs(z.cover.min() - c.min_cover) < 1e-9)))
    Z = pd.DataFrame(rows); Z['rung4_if_pooled'] = Z.pooled >= 0.9; Z['rung4_fr1_only'] = Z.min_cover_fr1_only >= 0.9
    Z.to_csv(os.path.join(args.out, 'c3c_rung4_from_published_cover.csv'), index=False)
    out['rung4_counts_from_published_cover'] = dict(published=int(Z.rung4_pub.sum()), pooled=int(Z.rung4_if_pooled.sum()), fr1_only=int(Z.rung4_fr1_only.sum()), min_equal_everywhere=bool(Z.min_as_published.all()))
    # seed-sensitive coverage with 4 million draws (offset against the claim)
    rows = []
    for i, nn in (('G1|dis|0.5|t10|r0.1|x0|fr0.1', '보통'), ('G1|dis|0.5|t10|r0.05|x0|fr0.1', '비관'), ('G1|chg|0.2|t10|r0.05|top|fr1.0', '비관'), ('G2|dis|0.8|t10|iso0.2', '비관'), ('G1|chg|0.5|t10|r0.05|top|fr1.0', '비관')):
        r = t[t.id == i].iloc[0].to_dict(); r['Dval'] = r['D10']; nz = noise_of(nn, 10)
        v = [cover_big(r, nz, reg, -1, 1000000, 100 + k) for k in range(4)]
        sh = float(np.mean([x[0] for x in v])); c = float(np.mean([x[1] for x in v])); n = int(round(sh * NDRAW))
        ex = cover_exact(r, nz, reg, -1)
        rows.append(dict(id=i, noise=nn, share=sh, cover=c, se=float(np.std([x[1] for x in v]) / 2), share_exact=ex[0], cover_exact=ex[1], P_1000_draws_say_pass=_pass_det(ex[1], COVER_MIN, n)))
    out['seed_sensitive_coverage_4M'] = rows
    json.dump(out, open(os.path.join(args.out, 'c3c_extra_summary.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str)); print(Z.to_string())


def part_a_use(args):
    """the statements of section 2-5 on how little the widened rule L4s gives (median lower end; true l = 0.10)"""
    rows = []
    rng = np.random.Generator(np.random.SFC64([MASTER, 55]))
    for nm, c, d in (('접촉 계단 + 죽음 선형', '첫 사이클 계단', '선형'), ('접촉 점진 + 죽음 계단', '점진', '계단'), ('접촉 늦은 계단 + 죽음 선형', '늦은 계단', '선형'), ('접촉 늦은 계단 + 죽음 계단', '늦은 계단', '계단')):
        for ua in (0.0, 0.10):
            for rh in (0.5, 0.7, 1.0):
                for sQ in (2e-3, 5e-3):
                    for sC in (0.0, 0.003, 0.01):
                        uc = (0.1 * shape_contact(c))[None]; ll = (0.1 * shape_death(d))[None]; rho = np.full((1, 5), rh)
                        m, r, r0, lt = simulate(rng, uc, ll, np.full((1, 5), ua), rho, rho, sC, sQ, 20000)
                        o = judge_ledger(m, r, r0, lt, sQ, sC, np.array([[ua > 0]]))
                        lo = o['_lo'][~o['L4'][2]]
                        rows.append(dict(case=nm, u_a=ua, rho=rh, s_Q=sQ, s_cell=sC, median_lower=float(np.median(lo)), mean_lower=float(lo.mean()), share_positive=float(np.mean(lo > 0))))
    A = pd.DataFrame(rows); A.to_csv(os.path.join(args.out, 'c3a_usefulness_2_5.csv'), index=False)
    print(A.groupby(['case', 'u_a', 's_Q', 's_cell'], sort=False).median_lower.agg(['min', 'max']).round(4).to_string())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tables')
    ap.add_argument('part')
    ap.add_argument('--out', default=os.path.join(HERE, 'out'))
    ap.add_argument('--half', default='all', help='a_draw only: 0 or 1')
    ap.add_argument('--registered', default=None)
    ap.add_argument('--c1', default=None)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    globals()['part_' + args.part](args)


if __name__ == '__main__':
    main()
