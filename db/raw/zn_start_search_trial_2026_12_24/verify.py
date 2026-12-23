#!/usr/bin/env python3
"""verify.py <out folder> — independent check of zn_search structures: rebuild the ligand from coordinates only (RDKit DetermineBonds), compare its SMILES (with stereo) to the intended molecule."""
import glob, json, os, re, sys
from rdkit import Chem, RDLogger
from rdkit.Chem import rdDetermineBonds, AllChem
from rdkit.Geometry import Point3D
RDLogger.DisableLog('rdApp.*')
def lig_only(L):
    at = [(l.split()[0], tuple(float(x) for x in l.split()[1:4])) for l in L]
    d = lambda a, b: sum((x - y) ** 2 for x, y in zip(a, b)) ** .5
    keep = [i for i, (e, _) in enumerate(at) if e not in ('Zn', 'I')]
    # connected component holding the carbons (waters and ions fall away)
    R = {'H': .32, 'C': .77, 'O': .73}
    adj = {i: [j for j in keep if j != i and d(at[i][1], at[j][1]) < 1.25 * (R[at[i][0]] + R[at[j][0]])] for i in keep}
    start = next(i for i in keep if at[i][0] == 'C'); seen, st = {start}, [start]
    while st:
        for j in adj[st.pop()]:
            if j not in seen: seen.add(j); st.append(j)
    waters = sum(1 for i in keep if at[i][0] == 'O' and i not in seen)
    return [at[i] for i in sorted(seen)], waters
def smiles(at, q):
    rw = Chem.RWMol(); cf = Chem.Conformer(len(at))
    for i, (e, p) in enumerate(at): rw.AddAtom(Chem.Atom(e)); cf.SetAtomPosition(i, Point3D(*p))
    m = rw.GetMol(); m.AddConformer(cf); rdDetermineBonds.DetermineBonds(m, charge=q); Chem.AssignStereochemistryFrom3D(m)
    m = Chem.RemoveHs(m); cc = Chem.FindMolChiralCenters(m, useLegacyImplementation=False, includeUnassigned=True)
    for a in m.GetAtoms(): a.SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
    return Chem.MolToSmiles(m), cc
def want(n, state):
    m = Chem.MolFromSmiles('CC(C(=O)O)' * n + 'C')
    if state == 'm':
        u = sorted(m.GetSubstructMatches(Chem.MolFromSmarts('[CX4;H1]C(=O)[OX2H]')))[(n - 1) // 2]; m.GetAtomWithIdx(u[3]).SetFormalCharge(-1); Chem.SanitizeMol(m)
    return Chem.MolToSmiles(m)
bad = tot = 0
for j in sorted(glob.glob(sys.argv[1] + '/*/SEARCH.json')):
    d = json.load(open(j, encoding='utf-8')); nm = d['종']; b = re.search(r'paa(\d)([mr]*)_([hm])', nm); n, tact, st = int(b[1]), b[2], b[3]
    ccs = []
    for f in sorted(glob.glob(os.path.dirname(j) + '/*.xyz')):
        L = open(f).read().splitlines(); at, w = lig_only(L[2:]); s, cc = smiles(at, -1 if st == 'm' else 0); tot += 1
        ok = s == want(n, st) and w == (5 if nm.startswith('zn_') else 0); bad += not ok; ccs.append(''.join(x for _, x in cc))
        if not ok: print('  BAD', os.path.basename(f), s, want(n, st), 'waters', w)
    print(f'{nm:14s} files {len(ccs):2d} smiles {want(n, st)} · R/S along chain {sorted(set(ccs))}')
print('checked', tot, 'bad', bad)
