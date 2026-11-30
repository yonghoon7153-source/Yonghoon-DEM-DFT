import sys, os, time, contextlib, io
import numpy as np
WT = sys.argv[1]
sys.path.insert(0, os.path.join(WT, 'scripts'))
import step3_sigma as S3
import rint2_current_density_figure as M
rng = np.random.default_rng(7)
orig_pb = M.plane_balance
for shape, hi_sig, hi_frac in [((48, 48, 64), 1.0, 0.0), ((48, 48, 64), 1e4, 0.08), ((64, 64, 96), 1e5, 0.08)]:
    nx, ny, nz = shape
    u_ = rng.random(shape)
    sid = np.where(u_ < 0.62, 6, 0).astype(np.int8)
    sid[(u_ >= 0.62) & (u_ < 0.62 + hi_frac)] = 5
    sig = np.zeros(10); sig[6] = 1.0; sig[5] = hi_sig
    vox = 0.15
    with contextlib.redirect_stdout(io.StringIO()):
        res = S3.solve_sigma_z(sid, sig, vox, return_field=True, z_top_um=nz * vox, z_bot_um=0.0)
    cap = M.ionic_capture(dict(sid=sid, sigma_of_sid=sig, vox=vox, z_top_um=nz * vox, z_bot_um=0.0), res)
    got = {}
    def spy(*a, **k):
        got['a'], got['k'] = a, k
        return orig_pb(*a, **k)
    M.plane_balance = spy
    try:
        rd = M.read_ionic(cap)
    except M.FigureRefused as e:
        print(shape, 'REFUSED', e.code, e.failed); M.plane_balance = orig_pb; continue
    M.plane_balance = orig_pb
    pl = rd['planes']; Ib = rd['I_bot']
    tol = np.asarray(pl['tol'])
    a = list(got['a']); k = dict(got['k'])
    nzz, z_u, z_v, I_uv = a[0], a[1], a[2], a[3]
    # mutation: drop the vertical-edge currents of a block of columns (simulate lost/misassigned edges) crossing mid plane
    kmid = nzz // 2
    cross = (np.minimum(z_u, z_v) <= kmid) & (kmid < np.maximum(z_u, z_v))
    idx = np.flatnonzero(cross)
    order = idx[np.argsort(-np.abs(I_uv[idx]))]
    res_lines = []
    for frac_target in (0.001, 0.01, 0.05, 0.2):
        I2 = np.array(I_uv, copy=True)
        acc, j = 0.0, 0
        while acc < frac_target * Ib and j < len(order):
            acc += abs(I2[order[j]]); I2[order[j]] = 0.0; j += 1
        a2 = list(a); a2[3] = I2
        o = orig_pb(*a2, **k)
        res_lines.append(f'drop {frac_target:.3f}·I_bot ({j} edges) → check2 ok={o["ok"]}')
    print(shape, f'σ_hi {hi_sig:g} frac {hi_frac}', 'ndof', int(res['n_dof']), 'tol/I_bot max', f'{tol.max()/Ib:.2e}', ' | '.join(res_lines))
