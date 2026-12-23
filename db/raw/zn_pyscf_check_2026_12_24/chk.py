#!/usr/bin/env python3
"""chk.py <raw folder> job ... — r2SCAN-3c single points with PySCF at ORCA's final geometries; prints PySCF minus ORCA (Eh) and the pieces."""
import os, re, sys, time, json
import numpy as np
from pyscf import gto, dft
from pyscf.dispersion import dftd4, gcp
raw, jobs = sys.argv[1], sys.argv[2:]
Q = {'h2o': 0, 'zn': 2, 'i2': 0}
def orca(job):
    t = open(f'{raw}/{job}/{job}.out', encoding='utf-8', errors='replace').read()
    e = float(re.findall(r'FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)', t)[-1])
    d = re.findall(r'Dispersion correction\s+(-?\d+\.\d+)', t); g = re.findall(r'gCP correction\s+(-?\d+\.\d+)', t)
    cds = re.findall(r'SMD CDS free energy correction energy\s*:\s*(-?\d+\.\d+)|SMD CDS \(Gcds\)\s*:\s*(-?\d+\.\d+)', t)
    diel = re.findall(r'CPCM Dielectric\s*:\s*(-?\d+\.\d+)', t)
    return e, float(d[-1]) if d else None, float(g[-1]) if g else None, cds[-1] if cds else None, float(diel[-1]) if diel else None
def xyz(p):
    L = open(p).read().splitlines(); n = int(L[0]); return [(l.split()[0], [float(x) for x in l.split()[1:4]]) for l in L[2:2 + n]]
out = {}
for job in jobs:
    fx = f'{raw}/{job}/{job}.xyz'
    at = xyz(fx); q = Q[re.match(r'[a-z]+2?o?', job).group(0).rstrip('_')] if False else (0 if job.startswith('h2o') else 2)
    mol = gto.M(atom=at, basis='def2-mtzvpp', charge=q, verbose=0, unit='Angstrom')
    t0 = time.time()
    mf = dft.RKS(mol, xc='r2scan').density_fit(auxbasis='def2-universal-jfit'); mf.grids.atom_grid = (75, 434); mf.conv_tol = 1e-9
    if '_smd' in job:
        mf = mf.SMD(); mf.with_solvent.solvent = 'water'
    e = mf.kernel()
    d4 = dftd4.DFTD4Dispersion(mol, xc='r2scan-3c', atm=True, ga=2.0, gc=1.0); d4.set_param(0.0, 0.42, 5.65, s9=2.0)
    ed = d4.get_dispersion(grad=False)['energy']; eg = gcp.GCP(mol, method='r2scan3c').get_counterpoise()['energy']
    tot = e + ed + eg; o = orca(job)
    out[job] = (tot, o[0])
    print(f'{job:16s} nao {mol.nao:4d} conv {mf.converged} PySCF-ORCA {(tot - o[0]) * 1000:+.3f} mEh · D4 {ed*1000:.3f}/{(o[1] or 0)*1000:.3f} · gCP {eg*1000:.3f}/{(o[2] or 0)*1000:.3f} mEh · CDS ORCA {o[3]} · {time.time()-t0:.0f} s', flush=True)
def dE(w6, w5, h, i): return (out[w5][i] + out[h][i] - out[w6][i]) * 27.2114
for env in ('gas', 'smd'):
    k = [f'zn_w6_r2_{env}', f'zn_w5_r2_{env}', f'h2o_r2_{env}']
    if all(x in out for x in k): print(f'{env}: first water loss PySCF minus ORCA = {dE(k[0], k[1], k[2], 0) - dE(k[0], k[1], k[2], 1):+.4f} eV')
