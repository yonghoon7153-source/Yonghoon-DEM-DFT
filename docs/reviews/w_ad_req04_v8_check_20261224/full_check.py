# my own recount of the full-size practice bed, from its raw files only (no helper code imported)
import csv, json, math, sys
from pathlib import Path
f = Path(sys.argv[1])
rows = list(csv.DictReader(open(f/'records.tsv'), delimiter='\t'))
L = 12.0
def num(r, k): return float(r[k])
stops = [9, 28, 90, 190, 290, 390]
work = 0.0
print('--- holds, counted by me from records.tsv')
for T in stops:
    seg = [r for r in rows if r['phase'].endswith('_%d' % T)]
    allp = [100*(num(r,'P_top_MPa')/T-1) for r in seg]
    # first record inside 0.5 %
    k = next(i for i, d in enumerate(allp) if abs(d) <= 0.5)
    # first record inside 1 %
    k1 = next(i for i, d in enumerate(allp) if abs(d) <= 1.0)
    after = allp[k:]
    after1 = allp[k1:k1+201]
    H = num(seg[-1],'H_um')
    # path length used by the program to divide the kinetic energy: work done in this stage
    W_end = num(seg[-1],'W_top_fJ')
    print('%3d MPa: records after first inside 0.5%% = %d (step %s to %s), deviation %.4f .. %.4f %%; from first inside 1%%: %d records, %.4f .. %.4f %%; top-bottom at end %.2e %%; KE end %.3g fJ, W column end %.5g fJ' % (
        T, len(after), seg[k]['step'], seg[-1]['step'], min(after), max(after), len(after1), min(after1), max(after1),
        100*(num(seg[-1],'P_top_MPa')/num(seg[-1],'P_bot_MPa')-1), num(seg[-1],'KE_fJ'), W_end))
print('--- overlaps, density, force balance, from the atom and contact files')
V0 = 2112*4/3*math.pi*0.5**3
for T in stops:
    st = json.load(open(f/('P%03d_state.json' % T)))
    atoms = {int(r['id']): tuple(float(r[c]) for c in ('x_um','y_um','z_um','R_um')) for r in csv.DictReader(open(f/('P%03d_atoms.tsv' % T)), delimiter='\t')}
    con = [(int(r['i']), int(r['j']), float(r['dist_um']), float(r['F_n_nN']), float(r['area_um2'])) for r in csv.DictReader(open(f/('P%03d_contacts.tsv' % T)), delimiter='\t')]
    H = st['H_um']
    push = [c for c in con if c[3] > 0]
    aR = [math.sqrt(c[4]/math.pi)/min(atoms[c[0]][3], atoms[c[1]][3]) for c in push]
    # force through horizontal planes: normal forces only
    planes = [H*q for q in (0.25, 0.5, 0.75)]
    res = []
    for zp in planes:
        Fz = 0.0
        for i, j, d, F, A in push:
            zi, zj = atoms[i][2], atoms[j][2]
            if (zi-zp)*(zj-zp) < 0:
                Fz += F*abs(zi-zj)/d
        res.append(Fz/(L*L)*1e-3)    # nN/um2 = kPa -> MPa
    meanR = sum(a[3] for a in atoms.values())/len(atoms)
    volR = sum(4/3*math.pi*a[3]**3 for a in atoms.values())
    print('%3d MPa: H %.4f um | mass density %.4f, union %.4f, spheres with grown radii / box %.4f | pairs pushing %d, a/R>0.95: %d = %.3f %% (max %.3f) | normal force through planes at 1/4,1/2,3/4: %.1f %.1f %.1f MPa | mean radius %.4f' % (
        T, H, V0/(L*L*H), st['density_union']['phi'], volR/(L*L*H), len(push), sum(x > 0.95 for x in aR), 100*sum(x > 0.95 for x in aR)/len(push), max(aR), *res, meanR))
