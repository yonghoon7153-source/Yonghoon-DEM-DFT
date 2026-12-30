#!/usr/bin/env python3
"""shell2_radius.py <folder of shell2_build.py> <clusters per state> <threads> - how far does the r2SCAN/def2-mTZVPP + SMD energy move when the Zn radius of
the continuum goes from 2.10 to 1.39 Angstrom, for the lowest relaxed clusters of each state (PySCF)? Prints only the shift, never a total energy.
Without the second shell the shift changes by -0.28 eV when a water leaves the bare ion and by -0.04 eV with a carboxylate (step 4)."""
import glob, json, os, sys, time
N, T = int(sys.argv[2]), int(sys.argv[3]); os.environ['OMP_NUM_THREADS'] = str(T)
from pyscf import gto, dft, lib
from pyscf.solvent import smd
from pyscf.data import radii
lib.num_threads(T)
S = os.path.abspath(sys.argv[1]) + '/'; OUT = S + 'rz.jsonl'
Q = {'w6': 2, 'w5_out1': 2, 'coo_w5': 1, 'coo_w4_out1': 1}; WANT = {'w6': (6,), 'w5_out1': (5,), 'coo_w5': (5,), 'coo_w4_out1': (4,)}
done = {json.loads(l)['id'] for l in open(OUT)} if os.path.exists(OUT) else set()
pick = {}
for k in Q:
    L = [(json.load(open(f)), os.path.dirname(f)) for f in glob.glob(S + f'x/{k}_*/done.json') if os.path.basename(os.path.dirname(f)).rsplit('_', 1)[0] == k]
    pick[k] = [d for j, d in sorted(((j, d) for j, d in L if j['ok'] and j['cn'][0] in WANT[k]), key=lambda x: x[0]['E'])][:N]
    print(k, 'relaxed', len(L), '- first shell kept in', sum(j['ok'] and j['cn'][0] in WANT[k] for j, _ in L), flush=True)
for i in range(N):
    for k in Q:
        if i >= len(pick[k]): continue
        d = pick[k][i]; n = os.path.basename(d)
        if n in done: continue
        L = open(d + '/xtbopt.xyz').read().split('\n'); at = [(l.split()[0], [float(x) for x in l.split()[1:4]]) for l in L[2:2 + int(L[0])]]; t0 = time.time(); e = {}; dm = None
        mol = gto.M(atom=at, basis='def2-mtzvpp', charge=Q[k], verbose=0, max_memory=7000)
        for r in (2.10, 1.39):
            mf = dft.RKS(mol, xc='r2scan').density_fit(auxbasis='def2-universal-jfit'); mf.grids.atom_grid = (50, 194); mf.conv_tol = 1e-6
            mf = mf.SMD(); mf.with_solvent.solvent = 'water'; mf.with_solvent.lebedev_order = 17
            t = smd.smd_radii(0.82); t[30] = r / radii.BOHR; mf.with_solvent.radii_table = t
            e[r] = float(mf.kernel(dm0=dm)); dm = mf.make_rdm1(); assert mf.converged, (n, r)
        open(OUT, 'a').write(json.dumps({'id': n, 'k': k, 'e210': e[2.10], 'e139': e[1.39], 's': round(time.time() - t0), 'nao': int(mol.nao)}) + '\n')
        print(n, f'shift {(e[1.39] - e[2.10]) * 27.2114:+.3f} eV', flush=True)
