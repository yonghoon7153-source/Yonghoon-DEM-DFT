import sys, os, contextlib, io
import numpy as np
WT = sys.argv[1]
sys.path.insert(0, os.path.join(WT, 'scripts'))
with contextlib.redirect_stdout(io.StringIO()):
    import test_rint2_current_density_figure as T
M = T.M
def indep(cap, rd):
    S = cap['res']['_cjunc']['sys']; phi = cap['res']['_cjunc']['phi_dof']; dc = cap['dmap']['dof_cell']
    shape = rd['shape']; nx, ny, nz = shape; vox = rd['vox']
    net = {}
    multi = {}
    for u, v, G in zip(S['u'], S['v'], S['G']):
        cu, cv = int(dc[u]), int(dc[v])
        iu = np.array(np.unravel_index(cu, shape)); iv = np.array(np.unravel_index(cv, shape))
        d = iv - iu
        if np.abs(d).sum() != 1:
            continue
        ax = int(np.flatnonzero(d)[0])
        lo = cu if d[ax] > 0 else cv
        I = G * (phi[u] - phi[v]) / vox                     # u -> v
        up = I if d[ax] > 0 else -I                          # lower -> upper
        net[(ax, lo)] = net.get((ax, lo), 0.0) + up
        multi[(ax, lo)] = multi.get((ax, lo), 0) + 1
    comp = np.zeros((3, nx * ny * nz))
    st = (ny * nz, nz, 1)
    for (ax, lo), f in net.items():
        comp[ax, lo] += 0.5 * abs(f); comp[ax, lo + st[ax]] += 0.5 * abs(f)
    jm = np.sqrt((comp ** 2).sum(0)).reshape(shape)
    return jm, sum(1 for k, c in multi.items() if c > 1)
for nm, poly, n in (('F1 crossing', T.TCJ.F1, T.TCJ.F1_N), ('F2 face junction', T.TCJ.F2, T.TCJ.F2_N), ('FC corner', T.FC, T.FC_N)):
    with contextlib.redirect_stdout(io.StringIO()):
        cap, rd, res = T.e_read(poly, n)
    jm, nmulti = indep(cap, rd)
    print(nm, 'faces with >1 edge:', nmulti, ' max|jmag - indep|/max:', float(np.max(np.abs(rd['jmag'] - jm)) / max(np.max(jm), 1e-300)))

def edit(sid):
    for c in [(0, 1, 3), (2, 1, 3), (1, 0, 3), (1, 2, 3), (0, 1, 2), (2, 1, 2), (0, 0, 3)]:
        if sid[c] == 0:
            sid[c] = 1
with contextlib.redirect_stdout(io.StringIO()):
    try:
        cap, rd, res = T.e_read(T.TCJ.F1, T.TCJ.F1_N, sid_edit=edit)
        ok = True
    except M.FigureRefused as e:
        ok = False; err = e
if ok:
    jm, nmulti = indep(cap, rd)
    print('F1+AM neighbours: faces with >1 edge:', nmulti, ' max|jmag - indep|/max:', float(np.max(np.abs(rd['jmag'] - jm)) / max(np.max(jm), 1e-300)),
          ' checks ok:', all(v.get('ok') for v in rd['checks'].values()))
    S = cap['res']['_cjunc']['sys']
    import collections
    print('  CAT counts:', collections.Counter(M._CAT_NAME[int(c)] for c in S['CAT']))
else:
    print('refused', err.code, err.failed)

# two fibres sharing a column of cells (parallel, 0.2 apart) + one going on to the top
PAR = [[(1.4, 1.5, 0.5), (1.4, 1.5, 5.5)], [(1.6, 1.5, 2.5), (1.6, 1.5, 7.5)]]
PAR_N = (4, 3, 8)
for rj in (2.0e3, 50.0):
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            cap, rd, res = T.e_read(PAR, PAR_N, rj=rj)
            ok = True
        except M.FigureRefused as e:
            ok, err = False, e
    if ok:
        jm, nmulti = indep(cap, rd)
        import collections
        S = cap['res']['_cjunc']['sys']
        print(f'PAR rj={rj}: faces with >1 edge:', nmulti, ' max|jmag - indep|/max:', float(np.max(np.abs(rd['jmag'] - jm)) / max(np.max(jm), 1e-300)),
              ' checks ok:', all(v.get('ok') for v in rd['checks'].values()), collections.Counter(M._CAT_NAME[int(c)] for c in S['CAT']),
              'n_dof', int(S['n']), 'extra', cap['dmap']['n_extra'])
    else:
        print('PAR refused', err.code, err.failed)
