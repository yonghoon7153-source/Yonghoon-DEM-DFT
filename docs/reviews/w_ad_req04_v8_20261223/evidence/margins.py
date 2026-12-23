# 끝난 침대의 유지와 넓은 접촉이 한계에서 얼마나 떨어져 있나 — 리포 맨 위에서: python3 docs/reviews/w_ad_req04_v8_20261223/evidence/margins.py <침대 폴더 (…/try1)> scripts
import sys, math
from pathlib import Path
sys.path.insert(0,sys.argv[2]); sys.dont_write_bytecode=True
import req04_v8_press as P, req04_f0_runner as R
f=Path(sys.argv[1]); L=[l.split('\t') for l in (f/'records.tsv').read_text().splitlines()]; rows=[dict(zip(L[0],l)) for l in L[1:]]; work=0.0
for stop in sorted(int(p.name[1:4]) for p in f.glob('P*_atoms.tsv')):
    h=[r for r in rows if r['phase']==f'hold_{stop}']; dev=[100*(float(r['P_top_MPa'])/stop-1) for r in h]; work+=float(h[-1]['W_top_fJ'])
    late=dev[len(dev)//4:]
    a,c,st=P.read_state(f,stop); push=[x for x in c if x[3]>0]; w=[math.sqrt(x[4]/math.pi)/min(a[x[0]][3],a[x[1]][3]) for x in push]
    ov=[max(q/r for q,r in zip(R.side_overlaps(max(0.0,a[x[0]][3]+a[x[1]][3]-x[2]),a[x[0]][3],a[x[1]][3]),(a[x[0]][3],a[x[1]][3]))) for x in push]
    print('%3d MPa: %d records, deviation %+.3f %% to %+.3f %% (limit +-1 %%), after the first quarter %+.3f to %+.3f | kinetic energy / work %.1e (limit 1e-4) | pairs %d, a/R > 0.95: %d = %.3f %% (limit 1 %%), largest a/R %.3f | overlap/R > 0.95: %d, largest %.3f | density mass %.3f, union %.3f'%(
        stop,len(h),min(dev),max(dev),min(late),max(late),float(h[-1]['KE_fJ'])/work,len(push),sum(x>0.95 for x in w),100*sum(x>0.95 for x in w)/len(push),max(w),sum(x>0.95 for x in ov),max(ov),st['density_mass'],st['density_union']['phi']))
