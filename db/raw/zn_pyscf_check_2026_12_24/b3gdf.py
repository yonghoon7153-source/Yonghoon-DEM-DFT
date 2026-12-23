#!/usr/bin/env python3
"""b3gdf.py <raw folder> — exchange energy [Zn(H2O)6]2+ + propionate- -> [Zn(H2O)5(propionate)]+ + H2O in water with a third program.
B3LYP (VWN-RPA = ORCA's B3LYP/G = NWChem's b3lyp) / def2-TZVPP / SMD, PySCF single points at ORCA's final geometries, density fitting (def2-universal-jkfit),
Zn cavity radius 2.10 A (ORCA, NWChem) and 1.39 A (Bondi; Gaussian, riccardi2013). Prints the difference from ORCA per species and the exchange energies."""
import re, sys, time
from pyscf import gto, dft
from pyscf.solvent import smd
from pyscf.data import radii
raw = sys.argv[1]
Q = {'h2o_b3g_smd': 0, 'propionate_b3g_smd': -1, 'zn_w6_b3g_smd': 2, 'zn_w5_pr_mono_b3g_smd': 1}
def xyz(p):
    L = open(p).read().splitlines(); n = int(L[0]); return [(l.split()[0], [float(x) for x in l.split()[1:4]]) for l in L[2:2 + n]]
def orca(job):
    t = open(f'{raw}/{job}/{job}.out', encoding='utf-8', errors='replace').read(); return float(re.findall(r'FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)', t)[-1])
E = {}; dm = {}
for r in (2.10, 1.39):
    for job, q in Q.items():
        if r != 2.10 and not job.startswith('zn_'):
            E[job, r] = E[job, 2.10]; continue
        t0 = time.time()
        mol = gto.M(atom=xyz(f'{raw}/{job}/{job}.xyz'), basis='def2-tzvpp', charge=q, verbose=0, max_memory=5500)
        mf = dft.RKS(mol, xc='b3lyp').density_fit(auxbasis='def2-universal-jkfit'); mf.grids.atom_grid = (75, 434); mf.conv_tol = 1e-8
        mf = mf.SMD(); mf.with_solvent.solvent = 'water'
        t = smd.smd_radii(0.82); t[30] = r / radii.BOHR; mf.with_solvent.radii_table = t
        E[job, r] = mf.kernel(dm0=dm.get(job)); dm[job] = mf.make_rdm1()
        print(f'{job:24s} rZn {r:.2f} nao {mol.nao} conv {mf.converged} PySCF-ORCA {(E[job, r] - orca(job)) * 1000:+.3f} mEh · {time.time() - t0:.0f} s', flush=True)
    f = lambda e: (e('zn_w5_pr_mono_b3g_smd') + e('h2o_b3g_smd') - e('zn_w6_b3g_smd') - e('propionate_b3g_smd')) * 27.2114
    print(f'exchange dE, rZn {r:.2f}: PySCF {f(lambda j: E[j, r]):+.3f} eV · ORCA (2.10) {f(orca):+.3f} eV', flush=True)
