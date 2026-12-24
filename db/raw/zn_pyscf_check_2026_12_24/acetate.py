#!/usr/bin/env python3
"""acetate.py <raw folder> — acetate exchange [Zn(H2O)6]2+ + acetate- -> [Zn(H2O)5(acetate)]+ + H2O, r2SCAN-3c/SMD single points with PySCF at ORCA's final geometries,
Zn cavity radius 2.10 A (ORCA, NWChem) and 1.39 A (Bondi; Gaussian, PySCF default). Prints PySCF minus ORCA per species and the exchange energies."""
import re, sys, time
from pyscf import gto, dft
from pyscf.solvent import smd
from pyscf.data import radii
from pyscf.dispersion import dftd4, gcp
raw = sys.argv[1]
Q = {'h2o_r2_smd': 0, 'acetate_r2_smd': -1, 'zn_w6_r2_smd': 2, 'zn_w5_ac_mono_r2_smd': 1, 'zn_w5_ac_chel_r2_smd': 1}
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
        mol = gto.M(atom=xyz(f'{raw}/{job}/{job}.xyz'), basis='def2-mtzvpp', charge=q, verbose=0, max_memory=2500)
        mf = dft.RKS(mol, xc='r2scan').density_fit(auxbasis='def2-universal-jfit'); mf.grids.atom_grid = (75, 434); mf.conv_tol = 1e-8
        mf = mf.SMD(); mf.with_solvent.solvent = 'water'
        t = smd.smd_radii(0.82); t[30] = r / radii.BOHR; mf.with_solvent.radii_table = t
        e = mf.kernel(dm0=dm.get(job)); dm[job] = mf.make_rdm1()
        d4 = dftd4.DFTD4Dispersion(mol, xc='r2scan-3c', atm=True, ga=2.0, gc=1.0); d4.set_param(0.0, 0.42, 5.65, s9=2.0)
        E[job, r] = e + d4.get_dispersion(grad=False)['energy'] + gcp.GCP(mol, method='r2scan3c').get_counterpoise()['energy']
        print(f'{job:24s} rZn {r:.2f} nao {mol.nao} conv {mf.converged} PySCF-ORCA {(E[job, r] - orca(job)) * 1000:+.3f} mEh · {time.time() - t0:.0f} s', flush=True)
    for ac in ('zn_w5_ac_mono_r2_smd', 'zn_w5_ac_chel_r2_smd'):
        f = lambda e: (e(ac) + e('h2o_r2_smd') - e('zn_w6_r2_smd') - e('acetate_r2_smd')) * 27.2114
        print(f'exchange dE {ac}, rZn {r:.2f}: PySCF {f(lambda j: E[j, r]):+.3f} eV · ORCA (2.10) {f(orca):+.3f} eV', flush=True)
