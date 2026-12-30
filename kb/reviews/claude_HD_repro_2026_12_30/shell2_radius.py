#!/usr/bin/env python3
"""shell2_radius.py <folder of shell2_build.py> <clusters per state> <threads> - how far does the energy in the continuum move when the Zn radius of SMD goes
from 2.10 to 1.39 Angstrom? PySCF at a cheap level (PBE/def2-SVP + SMD). First the four step-4 structures without a second shell, where the r2SCAN-3c shift is
known, then the lowest relaxed clusters of each state whose first shell kept its waters. Prints only the shift, never a total energy.
Known shifts without the shell (r2SCAN-3c, step 4): removing one water changes the shift by -0.24 eV (bare ion) and by -0.05 eV (with one carboxylate).
What it cannot do: a few clusters per state are not a search, and the cheap level is only good for the shift."""
import glob, json, os, sys, time
D, N, T = os.path.abspath(sys.argv[1]) + '/', int(sys.argv[2]), int(sys.argv[3]); os.environ['OMP_NUM_THREADS'] = str(T)
from pyscf import gto, dft, lib
from pyscf.solvent import smd
from pyscf.data import radii
lib.num_threads(T)
OUT = D + 'shift.jsonl'; SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../db/structures/zn_step4_relaxed_2026_12_30/')
Q = {'w6': 2, 'w5_out1': 2, 'coo_w5': 1, 'coo_w4_out1': 1}; WANT = {'w6': 6, 'w5_out1': 5, 'coo_w5': 5, 'coo_w4_out1': 4}
done = {json.loads(l)['id'] for l in open(OUT)} if os.path.exists(OUT) else set()
jobs = [('small_' + k, k, SRC + k + '.xyz') for k in Q]
pick = {}
for k in Q:
    L = [(json.load(open(f)), os.path.dirname(f)) for f in glob.glob(D + f'x/{k}_*/done.json') if os.path.basename(os.path.dirname(f)).rsplit('_', 1)[0] == k]
    pick[k] = [d for j, d in sorted(((j, d) for j, d in L if j['ok'] and j['cn'][0] == WANT[k]), key=lambda x: x[0]['E'])]
    print(k, 'relaxed', len(L), '- first shell kept in', len(pick[k]), flush=True)
jobs += [(os.path.basename(pick[k][i]), k, pick[k][i] + '/xtbopt.xyz') for i in range(N) for k in Q if i < len(pick[k])]
for n, k, f in jobs:
    if n in done: continue
    L = open(f).read().split('\n'); at = [(l.split()[0], [float(x) for x in l.split()[1:4]]) for l in L[2:2 + int(L[0])]]; t0 = time.time(); e = {}; dm = None
    mol = gto.M(atom=at, basis='def2-svp', charge=Q[k], verbose=0, max_memory=5000)
    for r in (2.10, 1.39):
        mf = dft.RKS(mol, xc='pbe').density_fit(auxbasis='def2-universal-jfit'); mf.grids.atom_grid = (35, 110); mf.conv_tol = 1e-6; mf.max_cycle = 80
        mf = mf.SMD(); mf.with_solvent.solvent = 'water'; mf.with_solvent.lebedev_order = 17
        t = smd.smd_radii(0.82); t[30] = r / radii.BOHR; mf.with_solvent.radii_table = t
        e[r] = float(mf.kernel(dm0=dm)); dm = mf.make_rdm1(); assert mf.converged, (n, r)
    s = (e[1.39] - e[2.10]) * 27.211386; open(OUT, 'a').write(json.dumps({'id': n, 'k': k, 'shift_eV': s, 's': round(time.time() - t0), 'nao': int(mol.nao)}) + '\n')
    print(f'{n:18s} shift {s:+.3f} eV', flush=True)
