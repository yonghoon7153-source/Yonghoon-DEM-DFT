#!/usr/bin/env python3
"""rad.py <raw folder> <Zn radius in Å> job ... — r2SCAN-3c/SMD single points with PySCF at ORCA's final geometries, with a chosen Zn cavity radius (PySCF default 1.39)."""
import re, sys, time
from pyscf import gto, dft
from pyscf.solvent import smd
from pyscf.data import radii
from pyscf.dispersion import dftd4, gcp
raw, rz, jobs = sys.argv[1], float(sys.argv[2]), sys.argv[3:]
def xyz(p):
    L = open(p).read().splitlines(); n = int(L[0]); return [(l.split()[0], [float(x) for x in l.split()[1:4]]) for l in L[2:2 + n]]
def orca(job):
    t = open(f'{raw}/{job}/{job}.out', encoding='utf-8', errors='replace').read(); return float(re.findall(r'FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)', t)[-1])
for job in jobs:
    mol = gto.M(atom=xyz(f'{raw}/{job}/{job}.xyz'), basis='def2-mtzvpp', charge=0 if job.startswith('h2o') else 2, verbose=0); t0 = time.time()
    mf = dft.RKS(mol, xc='r2scan').density_fit(auxbasis='def2-universal-jfit'); mf.grids.atom_grid = (75, 434); mf.conv_tol = 1e-9
    mf = mf.SMD(); mf.with_solvent.solvent = 'water'
    t = smd.smd_radii(0.82); t[30] = rz / radii.BOHR; mf.with_solvent.radii_table = t
    e = mf.kernel()
    d4 = dftd4.DFTD4Dispersion(mol, xc='r2scan-3c', atm=True, ga=2.0, gc=1.0); d4.set_param(0.0, 0.42, 5.65, s9=2.0)
    tot = e + d4.get_dispersion(grad=False)['energy'] + gcp.GCP(mol, method='r2scan3c').get_counterpoise()['energy']
    print(f'{job:16s} rZn {rz:.2f} conv {mf.converged} E {tot:.6f} PySCF-ORCA {(tot - orca(job)) * 1000:+.3f} mEh · CDS {mf.with_solvent.e_cds*1000:.3f} mEh · {time.time()-t0:.0f} s', flush=True)
