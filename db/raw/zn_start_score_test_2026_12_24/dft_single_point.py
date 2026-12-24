#!/usr/bin/env python3
"""XTB=<xtb> xtb_vs_dft.py <frames.xyz> <charge> <out.csv> — how well does GFN2-xTB order relaxed start structures? Does not write input for any run.
frames.xyz = one frame per structure, comment line = its tag. For each frame at the same geometry: GFN2-xTB (ALPB water) and r2SCAN-3c with SMD water (PySCF 2.15.1; D4 and gCP added by hand,
grid (50,194), cavity 110 points per atom, SCF 1e-6: coarser than the ORCA runs, good to about 0.01 eV for differences). Appends one line per structure, so a stop loses nothing.
`xtb_vs_dft.py --read <out.csv>...` prints the spread between the two methods."""
import csv, os, re, subprocess, sys, tempfile, time
EV = 27.211386245988


def frames(p):
    L = open(p).read().splitlines(); i = 0
    while i < len(L) and L[i].strip():
        n = int(L[i]); yield L[i + 1].split()[0], [(l.split()[0], [float(x) for x in l.split()[1:4]]) for l in L[i + 2:i + 2 + n]]; i += n + 2


def read(p):
    import numpy as np
    R = list(csv.DictReader(open(p))); x, d = (np.array([float(r[k]) for r in R]) * EV for k in ('xtb_Eh', 'dft_Eh')); x -= x.min(); d -= d.min()
    e = d - x; e -= e.mean(); o = np.argsort(x); i = int(np.argmin(d))
    print(f"{os.path.basename(p)}: {len(R)} structures, xTB spread {x.max():.3f} eV · standard deviation of DFT - xTB {e.std(ddof=1):.3f} eV, largest deviation {abs(e).max():.3f} eV")
    print(f"  lowest in DFT = number {int(np.where(o == i)[0][0]) + 1} in xTB ({x[i]:.3f} eV above the xTB lowest) · the xTB lowest is {d[o[0]]:.3f} eV above the DFT lowest · best of the four lowest in xTB: {d[o[:4]].min():.3f} eV")


def main():
    from pyscf import gto, dft
    from pyscf.dispersion import dftd4, gcp
    f, q, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    done = {r['tag'] for r in csv.DictReader(open(out))} if os.path.exists(out) else set()
    if not done:
        open(out, 'w').write('tag,xtb_Eh,dft_Eh\n')
    for tag, at in frames(f):
        if tag in done:
            continue
        with tempfile.TemporaryDirectory() as t:
            open(t + '/s.xyz', 'w').write(f'{len(at)}\n{tag}\n' + ''.join(f'{a} {x[0]:.8f} {x[1]:.8f} {x[2]:.8f}\n' for a, x in at))
            o = subprocess.run([os.environ.get('XTB', 'xtb'), 's.xyz', '--gfn', '2', '--chrg', str(q), '--alpb', 'water', '--sp'], cwd=t, capture_output=True, text=True, env=dict(os.environ, OMP_NUM_THREADS='1')).stdout
        ex = float(re.findall(r'TOTAL ENERGY\s+(-?\d+\.\d+)', o)[-1]); t0 = time.time()
        mol = gto.M(atom=at, basis='def2-mtzvpp', ecp={'I': 'def2-tzvpp'} if any(x == 'I' for x, _ in at) else {}, charge=q, verbose=0)
        mf = dft.RKS(mol, xc='r2scan').density_fit(auxbasis='def2-universal-jfit'); mf.grids.atom_grid = (50, 194); mf.conv_tol = 1e-6
        mf = mf.SMD(); mf.with_solvent.solvent = 'water'; mf.with_solvent.lebedev_order = 17; e = mf.kernel()
        if not mf.converged:
            print(tag, 'SCF did not converge - left out', flush=True); continue
        d4 = dftd4.DFTD4Dispersion(mol, xc='r2scan-3c', atm=True, ga=2.0, gc=1.0); d4.set_param(0.0, 0.42, 5.65, s9=2.0)
        tot = float(e + d4.get_dispersion(grad=False)['energy'] + gcp.GCP(mol, method='r2scan3c').get_counterpoise()['energy'])
        open(out, 'a').write(f'{tag},{ex:.8f},{tot:.8f}\n'); print(tag, f'{ex:.6f} {tot:.6f} {time.time() - t0:.0f} s', flush=True)


if __name__ == '__main__':
    [read(p) for p in sys.argv[2:]] if sys.argv[1:2] == ['--read'] else main()
