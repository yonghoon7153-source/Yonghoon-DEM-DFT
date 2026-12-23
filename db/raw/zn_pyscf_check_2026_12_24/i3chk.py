#!/usr/bin/env python3
"""i3chk.py <xyz of fragment + I3-> <charge> — is xTB's short I...H contact real? r2SCAN-3c/SMD single points with PySCF at the xTB pose and with I3- slid outwards
(along the line from the closest H to its iodine) until that H...I distance is 2.4, 2.9, 3.3 A. Prints energies relative to the xTB pose (eV)."""
import sys, time
from pyscf import gto, dft
from pyscf.dispersion import dftd4, gcp
L = open(sys.argv[1]).read().splitlines(); at = [(l.split()[0], [float(x) for x in l.split()[1:4]]) for l in L[2:2 + int(L[0])]]; q = int(sys.argv[2])
d = lambda a, b: sum((x - y) ** 2 for x, y in zip(a, b)) ** .5
I = [i for i, (e, _) in enumerate(at) if e == 'I']; H = [i for i, (e, _) in enumerate(at) if e == 'H']
r0, i0, h0 = min((d(at[i][1], at[h][1]), i, h) for i in I for h in H)
u = [(a - b) / r0 for a, b in zip(at[i0][1], at[h0][1])]
ref = None
for r in [r0] + [x for x in (2.4, 2.9, 3.3) if x > r0 + .1]:
    g = [(e, [x + (r - r0) * v for x, v in zip(p, u)] if i in I else p) for i, (e, p) in enumerate(at)]; t0 = time.time()
    mol = gto.M(atom=g, basis='def2-mtzvpp', ecp={'I': 'def2-tzvpp'}, charge=q, verbose=0)
    mf = dft.RKS(mol, xc='r2scan').density_fit(auxbasis='def2-universal-jfit'); mf.grids.atom_grid = (75, 302); mf.conv_tol = 1e-8
    mf = mf.SMD(); mf.with_solvent.solvent = 'water'; e = mf.kernel()
    d4 = dftd4.DFTD4Dispersion(mol, xc='r2scan-3c', atm=True, ga=2.0, gc=1.0); d4.set_param(0.0, 0.42, 5.65, s9=2.0)
    tot = e + d4.get_dispersion(grad=False)['energy'] + gcp.GCP(mol, method='r2scan3c').get_counterpoise()['energy']
    ref = tot if ref is None else ref
    near = min(d(g[i][1], g[j][1]) for i in I for j, (el, _) in enumerate(g) if el in 'CO')
    print(f'H...I {r:.2f} A (nearest C/O {near:.2f}) conv {mf.converged} E - E(xTB pose) {(tot - ref) * 27.2114:+.3f} eV · nao {mol.nao} · {time.time() - t0:.0f} s', flush=True)
