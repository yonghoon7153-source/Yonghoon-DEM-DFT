#!/usr/bin/env python3
"""sp.py <목록.jsonl> <결과.jsonl> [--threads n] [--stop 초] — r2SCAN-3c/SMD18(물) 단일점을 PySCF 로 (우리 ORCA 와 같은 수준 · 점수 두 가지를 견주는 데만 쓴다).
격자 (50, 194) · 용매 표면 110 점 · SCF 1e-6 Eh — 같은 분자의 꼴끼리 차례를 보는 데 넉넉한 값이다 (ORCA 와의 차는 val 로 잰다).
목록 한 줄 = {"id": …, "q": 전하, "atoms": [[원소, [x, y, z]], …]} · 이미 있는 id 는 건너뛴다. 결과 = {"id", "E" (Eh), "conv", "s"}. --stop = 이만큼 지나면 새 것을 시작하지 않는다."""
import json, os, sys, time
opt = lambda n, d: int(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T, STOP, t00 = opt('--threads', 1), opt('--stop', 10 ** 9), time.time()
os.environ['OMP_NUM_THREADS'] = str(T)
from pyscf import gto, dft, lib
from pyscf.solvent import smd
from pyscf.data import radii
from pyscf.dispersion import dftd4, gcp
lib.num_threads(T)
out = sys.argv[2]; done = {json.loads(l)['id'] for l in open(out)} if os.path.exists(out) else set()
for l in open(sys.argv[1]):
    r = json.loads(l)
    if r['id'] in done: continue
    if time.time() - t00 > STOP: print('시간이 다 됐다 — 이어서 부른다', flush=True); break
    t0 = time.time(); el = {a[0] for a in r['atoms']}
    mol = gto.M(atom=[(e, p) for e, p in r['atoms']], basis='def2-mtzvpp', ecp={'I': 'def2-tzvpp'} if 'I' in el else {}, charge=r['q'], verbose=0, max_memory=7000)
    mf = dft.RKS(mol, xc='r2scan').density_fit(auxbasis='def2-universal-jfit'); mf.grids.atom_grid = (50, 194); mf.conv_tol = 1e-6
    mf = mf.SMD(); mf.with_solvent.solvent = 'water'; mf.with_solvent.lebedev_order = 17
    t = smd.smd_radii(0.82); t[53] = 2.74 / radii.BOHR; mf.with_solvent.radii_table = t      # SMD18: I 2.74 Å
    e = mf.kernel()
    d4 = dftd4.DFTD4Dispersion(mol, xc='r2scan-3c', atm=True, ga=2.0, gc=1.0); d4.set_param(0.0, 0.42, 5.65, s9=2.0)
    tot = float(e + d4.get_dispersion(grad=False)['energy'] + gcp.GCP(mol, method='r2scan3c').get_counterpoise()['energy'])
    open(out, 'a').write(json.dumps({'id': r['id'], 'E': tot, 'conv': bool(mf.converged), 's': round(time.time() - t0), 'nao': int(mol.nao)}) + '\n')
    print(r['id'], f'{tot:.6f}', mf.converged, round(time.time() - t0), 's', flush=True)
