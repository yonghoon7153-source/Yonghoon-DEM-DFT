"""Extract peaks from original (already finished) S0 PW image logs.
Without --extract this uses the compressed quantities supplied in the bundle.
The stored unit is Ry for energies, Ry/bohr for per-atom force norms.
"""
from common import *
from pathlib import Path
import argparse,re,math,gzip,hashlib,statistics
p=argparse.ArgumentParser();p.add_argument('--extract',type=Path);p.add_argument('--out',type=Path,default=Path('out'))
a=p.parse_args()
ry2ev=13.605693122994;bohr_a=.529177210903
G='db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s05'
rows={}
if a.extract:
    checks={q.removeprefix('./'):s for s,q in [line.split('  ',1) for line in (a.extract/G/'SHA256SUMS').read_text('utf8').splitlines()]}
    for el in ('Zr','CuI'):
        rec=[]
        for i in range(2,7):
            f,=(a.extract/G/'jobs'/('NEB_'+el)/'images').glob('*_'+str(i)+'__PW.out.gz')
            rel=f.relative_to(a.extract/G).as_posix();digest=sha(f);assert checks[rel]==digest
            text=gzip.decompress(f.read_bytes()).decode('utf8')
            iters=re.split(r'!\s+total energy\s+=\s*',text)[1:]
            states=[]
            for l in iters:
                er=float(l.split()[0])
                nums=re.findall(r'^\s*atom\s+\d+\s+type\s+\d+\s+force\s+=\s+([^\n]+)',l,flags=re.M)
                forces=[math.sqrt(sum(float(w)**2 for w in line.split())) for line in nums]
                assert len(forces)>=70 and math.isfinite(er)
                states.append([er,max(forces),len(forces)])
            rec.append(dict(path=rel,image=i,digest=digest,steps=states))
        rows[el]=rec
    save('data/r2_peaks.json',dict(folder=G,sums=sha(a.extract/G/'SHA256SUMS'),images=rows))
raw=jsonf('data/r2_peaks.json')['images']
rule=jsonf('data/judge_inputs.json')['constants']
by={}
for name,images in raw.items():
    counts={len(x['steps']) for x in images}
    assert len(counts)==1
    peaks=[]
    for t in range(counts.pop()):
        k=max(range(len(images)),key=lambda i:images[i]['steps'][t][0])
        er,fr,n=images[k]['steps'][t]
        peaks.append(dict(step=t+1,image=k+2,E_ry=er,max_force=fr*ry2ev/bohr_a,atoms=n))
    for p in peaks:
        p['signed_diff_to_final']=ry2ev*(p['E_ry']-peaks[-1]['E_ry'])
        p['R2_pass']=p['max_force']<=rule['FORCE_MAX']
    def summ(p):
        ed=[x['signed_diff_to_final'] for x in p]
        return dict(n=len(p),max_abs=max(map(abs,ed)) if ed else None,
            n_within_R1=sum(abs(d)<=rule['CAL_EV'] for d in ed),n_above=sum(d>0 for d in ed),n_below=sum(d<0 for d in ed))
    by[name]=dict(steps=peaks,inside=summ([x for x in peaks if x['R2_pass']]),
                  outside=summ([x for x in peaks if not x['R2_pass']]),not_final=summ([x for x in peaks[:-1] if x['R2_pass']]))
assert {e:(len(z['steps']),z['inside']['n']) for e,z in by.items()}=={'Zr':(44,38),'CuI':(32,30)}
assert all(v['inside']['max_abs']<.045 for v in by.values())
save(a.out/'r2_audit.json',dict(method="max energy internal image at each matched iteration, vs last such peak of that hop; same endpoints, not independent calibrations",n_paths=len(by),series=by))
print('R2',[(e,v['inside'],v['outside']) for e,v in by.items()])
