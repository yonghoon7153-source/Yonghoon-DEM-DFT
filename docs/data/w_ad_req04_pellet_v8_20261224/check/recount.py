"""Own recount of one pellet bed from its raw tables only (atoms, contacts, records). No repository code is imported.

faces   = regular (power) triangulation from the lower hull of the lifted points (qhull), polygon = ring of power centres round an edge
plates  = mirror images of the grains behind the two plates
share   = overlap of the contact circle (512 sides, same area) with the face (GEOS) / face area
strength= sqrt(4 E* W / (pi a)) x share   (spring of the disc stiffness that holds W per area when it snaps, as registered; the fracture-mechanics value is sqrt 2 larger; E* = E / 2(1 - nu^2))
"""
import csv, json, math, sys, time
from collections import defaultdict
from pathlib import Path
import numpy as np, shapely
from scipy.spatial import ConvexHull

E, NU, WS = 22.06e9, 0.356, (0.11, 0.28, 0.56)
ES = E / (2 * (1 - NU * NU))
SIDES = 512
GROW = math.sqrt((2 * math.pi / SIDES) / math.sin(2 * math.pi / SIDES))          # same area as the true circle
MARGIN = 3.5


def read(p):
    with open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def faces(xyz, R, L, H):
    """-> i, j (real index, i<j), area, axis, distance, centre foot, polygons; plate flag per grain; volume check"""
    n = len(R)
    pts, own, mir = [], [], []
    for sx in (-1, 0, 1):
        for sy in (-1, 0, 1):
            q = xyz + np.array([sx * L, sy * L, 0.0])
            ok = np.ones(n, bool) if sx == sy == 0 else ((q[:, 0] > -MARGIN) & (q[:, 0] < L + MARGIN) & (q[:, 1] > -MARGIN) & (q[:, 1] < L + MARGIN))
            k = np.flatnonzero(ok)
            pts.append(q[k]); own.append(k); mir.append(np.full(len(k), 0 if sx == sy == 0 else 1))
    P, own, mir = np.vstack(pts), np.concatenate(own), np.concatenate(mir)
    lo, hi = np.flatnonzero(P[:, 2] < MARGIN), np.flatnonzero(P[:, 2] > H - MARGIN)
    A, B = P[lo] * [1, 1, -1], P[hi] * [1, 1, -1] + [0, 0, 2 * H]
    P2 = np.vstack([P, A, B]); own2 = np.concatenate([own, own[lo], own[hi]]); kind = np.concatenate([mir, np.where(mir[lo] == 0, 2, 3), np.where(mir[hi] == 0, 4, 5)])
    c0 = np.array([L / 2, L / 2, H / 2]); X = P2 - c0
    w = (X ** 2).sum(1) - R[own2] ** 2
    hull = ConvexHull(np.c_[X, w], qhull_options='Qt')
    low = hull.equations[:, 3] < -1e-12
    tet, eq = hull.simplices[low], hull.equations[low]
    cen = -eq[:, :3] / (2 * eq[:, 3:4])                                          # power centre of every cell of the triangulation
    a = np.concatenate([tet[:, [p, q]] for p in range(4) for q in range(p + 1, 4)])
    t = np.tile(np.arange(len(tet)), 6)
    a.sort(axis=1)
    ka, kb = kind[a[:, 0]], kind[a[:, 1]]
    real = (ka <= 1) & (kb <= 1) & ((ka == 0) | (kb == 0))
    plate = (((ka == 0) & ((kb == 2) | (kb == 4))) | ((kb == 0) & ((ka == 2) | (ka == 4)))) & (own2[a[:, 0]] == own2[a[:, 1]])
    out = {}
    for name, sel in (('grain', real), ('plate', plate)):
        e, te = a[sel], t[sel]
        key = e[:, 0].astype(np.int64) * len(P2) + e[:, 1]
        o = np.argsort(key, kind='stable'); key, e, te = key[o], e[o], te[o]
        first = np.r_[True, key[1:] != key[:-1]]; idx = np.cumsum(first) - 1; E2 = e[first]
        pa, pb = X[E2[:, 0]], X[E2[:, 1]]
        d = np.linalg.norm(pb - pa, axis=1); u = (pb - pa) / d[:, None]
        Ra, Rb = R[own2[E2[:, 0]]], R[own2[E2[:, 1]]]
        foot = pa + u * ((d ** 2 + Ra ** 2 - Rb ** 2) / (2 * d))[:, None]
        h = np.where(np.abs(u[:, :1]) < 0.7, np.array([[1.0, 0, 0]]), np.array([[0, 1.0, 0]]))
        e1 = np.cross(u, h); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(u, e1)
        r = cen[te] - foot[idx]
        s1, s2, off = (r * e1[idx]).sum(1), (r * e2[idx]).sum(1), (r * u[idx]).sum(1)
        m = np.bincount(idx); g1, g2 = np.bincount(idx, s1) / m, np.bincount(idx, s2) / m
        ang = np.arctan2(s2 - g2[idx], s1 - g1[idx])
        o = np.lexsort((ang, idx)); s1, s2, idx = s1[o], s2[o], idx[o]
        start = np.flatnonzero(np.r_[True, idx[1:] != idx[:-1]]); end = np.r_[start[1:], len(idx)]
        nxt = np.arange(len(idx)) + 1; nxt[end - 1] = start
        area = 0.5 * np.add.reduceat(s1 * s2[nxt] - s1[nxt] * s2, start)
        out[name] = dict(E=E2, area=np.abs(area), d=d, u=u, foot=foot, s=np.c_[s1, s2], idx=idx, m=m, off=float(np.abs(off).max()), own=own2[E2], kind=kind[E2], Ra=Ra, Rb=Rb, t=((d ** 2 + Ra ** 2 - Rb ** 2) / (2 * d)))
    G, W = out['grain'], out['plate']
    flag = np.zeros(n, bool); flag[W['own'][W['area'] > 1e-9, 0]] = True
    # volume of all cells = sum over faces of area x height / 3 on both sides + plate faces
    prim = G['kind'] == 0
    vol = (G['area'] * (G['t'] * prim[:, 0] + (G['d'] - G['t']) * prim[:, 1])).sum() / 3 + (W['area'] * W['d'] / 2).sum() / 3
    both = prim.all(1); keep = both | np.where(prim[:, 0], G['own'][:, 0] < G['own'][:, 1], G['own'][:, 1] < G['own'][:, 0])
    return G, keep, flag, vol / (L * L * H)


def aw(x, A, k):
    o = np.argsort(x, kind='stable'); c = np.cumsum(A[o]); return x[o][np.searchsorted(c, k / 100 * c[-1] * (1 - 1e-13))]


def cq(x, k):
    x = np.sort(x); return x[math.ceil(len(x) * k / 100 - 1e-9) - 1]


def one(folder, P):
    st = json.load(open(folder / f'P{P:03d}_state.json')); L, H = st['L_um'], st['H_um']
    at = read(folder / f'P{P:03d}_atoms.tsv'); ids = np.array([int(r['id']) for r in at])
    xyz = np.array([[float(r[c]) for c in ('x_um', 'y_um', 'z_um')] for r in at]); R = np.array([float(r['R_um']) for r in at])
    xyz[:, :2] %= L
    G, keep, plate, vol = faces(xyz, R, L, H)
    con = {}
    for r in read(folder / f'P{P:03d}_contacts.tsv'):
        con[int(r['i']), int(r['j'])] = (float(r['dist_um']), float(r['F_n_nN']), float(r['area_um2']))
    keep &= G['area'] > 1e-13
    F = np.flatnonzero(keep)
    pair = np.sort(ids[G['own'][F]], axis=1)
    ref = [con.get((int(i), int(j))) for i, j in pair]
    a = np.array([math.sqrt(c[2] / math.pi) if c and c[1] > 0 and c[2] > 0 else 0.0 for c in ref])
    dd = max(abs(c[0] - G['d'][f]) for c, f in zip(ref, F) if c)
    pos = np.full(len(G['area']), -1); pos[F] = np.arange(len(F))
    sel = pos[G['idx']] >= 0
    poly = shapely.polygons(shapely.linearrings(G['s'][sel], indices=pos[G['idx']][sel]))
    hit = a > 0
    disc = shapely.buffer(shapely.points(np.zeros((hit.sum(), 2))), a[hit] * GROW, quad_segs=SIDES // 4)
    share = np.zeros(len(F)); share[hit] = np.minimum(1.0, shapely.area(shapely.intersection(poly[hit], disc)) / G['area'][F][hit])
    area = G['area'][F]; gap = G['d'][F] - R[G['own'][F]].sum(1); ratio = a / R[G['own'][F]].min(1); nz = np.abs(G['u'][F][:, 2])
    inner = ~plate[G['own'][F]].any(1)
    noface = sum(1 for k, c in con.items() if c[1] > 0 and c[2] > 0) - int(hit.sum())
    lines = {}
    for pop, sp in (('inner', inner), ('boundary', ~inner)):
        for o, so in (('all', nz > -1), ('nz_ge_0.866', nz >= 0.866), ('nz_0.5_0.866', (nz >= 0.5) & (nz < 0.866)), ('nz_lt_0.5', nz < 0.5)):
            for rows in ('all', 'bonded'):
                s = sp & so & ((share > 0) if rows == 'bonded' else True)
                A, x, shut = area[s], share[s], share[s] == 0
                base = dict(n_face=int(s.sum()), A_face_um2=A.sum(), open_count_frac=shut.mean(), open_area_frac=A[shut].sum() / A.sum(), apart_area_frac=A[shut & (gap[s] > 0)].sum() / A.sum(),
                            n_wide=int((ratio[s] > .8).sum()), n_covered=int((x > .8).sum()))
                far = np.sort(gap[s][shut & (gap[s] > 0)])
                base['open_gap_median_um'] = float(far[(len(far) - 1) // 2]) if len(far) else None
                for k in (10, 50, 90):
                    base[f'share_p{k}'], base[f'share_aw_p{k}'] = cq(x, k), aw(x, A, k)
                for W in WS:
                    T = np.zeros(len(x)); b = x > 0; T[b] = np.sqrt(4 * ES * W / (math.pi * a[s][b] * 1e-6)) * 1e-6 * x[b]
                    line = dict(base)
                    for k in (10, 50, 90):
                        line[f'energy_p{k}_Jm2'], line[f'energy_aw_p{k}_Jm2'] = W * base[f'share_p{k}'], W * base[f'share_aw_p{k}']
                        line[f'strength_p{k}_MPa'], line[f'strength_aw_p{k}_MPa'] = cq(T, k), aw(T, A, k)
                    lines[pop, o, rows, W] = line
    push = [(k, c) for k, c in con.items() if c[1] > 0]
    row = {i: n for n, i in enumerate(ids)}
    z = xyz[:, 2]; f95 = np.mean([math.sqrt(c[2] / math.pi) / min(R[row[k[0]]], R[row[k[1]]]) > 0.95 for k, c in push])
    planes = []
    for q in (.25, .5, .75):
        planes.append(sum(c[1] * abs(z[row[i]] - z[row[j]]) / c[0] for (i, j), c in push if (z[row[i]] - q * H) * (z[row[j]] - q * H) < 0) / L / L * 1e-3)
    side = dict(vol=vol, off=G['off'], dist=dd, noface=noface, a95=f95, planes=planes, n_push=len(push), mass=len(R) * 4 / 3 * math.pi * .125 / (L * L * H), H=H, n=len(R), first=xyz[0].tolist())
    return lines, side


def holds(folder, stops=(10, 30, 100, 200, 300, 400)):
    rec, work, out = read(folder / 'records.tsv'), 0.0, {}
    for P in stops:
        seg = [r for r in rec if r['phase'].endswith(f'_{P}')]
        dev = [float(r['P_top_MPa']) / P - 1 for r in seg]
        k = next(i for i, x in enumerate(dev) if abs(x) <= 0.005)
        hold = seg[k:]; step = [int(r['step']) for r in hold]
        work += float(seg[-1]['W_top_fJ'])
        out[P] = dict(n=len(hold), even=all(b - a == 100 for a, b in zip(step, step[1:])), lo=min(dev[k:]) * 100, hi=max(dev[k:]) * 100, ke=float(hold[-1]['KE_fJ']) / work, bal=float(hold[-1]['P_bot_MPa']) / float(hold[-1]['P_top_MPa']) - 1)
    return out


if __name__ == '__main__':
    beds, label, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); t0 = time.time()
    folder = beds / label / 'try1'; res = dict(holds=holds(folder), side={}, lines=[])
    for P in (10, 30, 100, 200, 300, 400):
        lines, res['side'][P] = one(folder, P)
        res['lines'] += [dict(bed=label, P_MPa=P, population=k[0], orient=k[1], rows=k[2], W_Jm2=k[3], **{c: (None if v is None else float(v)) for c, v in ln.items()}) for k, ln in lines.items()]
    out.write_text(json.dumps(res)); print(label, round(time.time() - t0, 1), 's')
