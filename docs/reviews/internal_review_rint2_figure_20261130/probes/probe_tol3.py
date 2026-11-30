import sys, os, time, contextlib, io
import numpy as np
WT = sys.argv[1]
sys.path.insert(0, os.path.join(WT, 'scripts'))
import step3_sigma as S3
import rint2_current_density_figure as M
rng = np.random.default_rng(11)
orig_pb = M.plane_balance
for shape, hi_sig, hi_frac in [((80, 80, 128), 2e6, 0.03)]:
    nx, ny, nz = shape
    u_ = rng.random(shape)
    sid = np.where(u_ < 0.62, 6, 0).astype(np.int8)
    sid[(u_ >= 0.62) & (u_ < 0.62 + hi_frac)] = 5
    sig = np.zeros(10); sig[6] = 1.0; sig[5] = hi_sig
    vox = 0.15
    t = time.time()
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
        print(shape, 'REFUSED', e.code, e.failed, res.get('resid'), res.get('unconverged')); M.plane_balance = orig_pb; continue
    M.plane_balance = orig_pb
    pl = rd['planes']; Ib = rd['I_bot']
    tol = np.asarray(pl['tol']); err = np.asarray(pl['err'])
    a = list(got['a']); k = dict(got['k'])
    I_uv = a[3]
    # mutation: scale ALL edge currents crossing mid plane by 0.5 (lose half the through current)
    nzz, z_u, z_v = a[0], a[1], a[2]
    kmid = nzz // 2
    cross = (np.minimum(z_u, z_v) <= kmid) & (kmid < np.maximum(z_u, z_v))
    I2 = np.array(I_uv, copy=True); I2[cross] *= 0.5
    a2 = list(a); a2[3] = I2
    o = orig_pb(*a2, **k)
    print(shape, f'σ_hi {hi_sig:g} frac {hi_frac}', 'ndof', int(res['n_dof']), 'resid', res['resid'],
          'tol/I_bot max', f'{tol.max()/Ib:.2e}', '|err|/I_bot max', f'{np.abs(err).max()/Ib:.2e}',
          'check2', rd['checks']['check2_plane']['ok'], 'check4 err/tol', f"{rd['checks']['check4_energy']['energy_err_over_tol']:.2e}",
          '| halve ALL mid-plane crossing currents → check2 ok =', o['ok'], f'(err at mid {o["err"][kmid]/Ib:.2f}·I_bot vs tol {o["tol"][kmid]/Ib:.2f}·I_bot)', f'{time.time()-t:.0f}s')
