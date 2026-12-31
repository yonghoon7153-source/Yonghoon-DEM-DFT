"""Only the released Step 4 table. No binder exchange or iodine energies."""
import sys,json,math,io
from pathlib import Path
D=Path(__file__).resolve().parents[1]; S=D/'snapshot'
sys.path.insert(0,str(S/'tools/zn'))
import zn_strip as strip
def read(p):return json.loads(p.read_text(encoding='utf-8'))
doc=read(S/'db/properties/zn_step4_reading_2026_12_30.json')
trace=read(D/'data/step4_trace.json')['verified']
sp={x['종']:x for x in doc['종']}
factor=27.211386245988
def get(name,k):
    row=sp[name]
    return row['답'][k] if k in ['E','G'] else row['덧잡'][k]['E']
for tag,t in trace.items():
    s,job=tag.split('__')
    label,which=job.split('_')
    assert sp[s]['답']['이름표']==label
    assert abs(get(s,which if which!='fq' else 'E')-t['E_line_Eh'][1])<1e-9
    if which=='fq':assert abs(get(s,'G')-t['G_line_Eh'][1])<1e-9
    assert t['radius_line_A'][1]==(1.39 if which=='rz' else 2.10)
assert len(trace)==17
target=doc['표']['첫_단계의_차 (–COO⁻ 있음 − 없음)']
def delta(endlig,endbare,k):
    # Removed water and any common standard state terms cancel algebraically.
    return ((get(endlig,k)-get('coo_w5',k))-(get(endbare,k)-get('w6',k)))*factor
x={}
for typ,suf in [('먼',''),('곁','_out1')]:
    ll='coo_w4'+suf;bb='w5'+suf
    m={k:delta(ll,bb,k) for k in ('E','G','hy','rz')}
    for k,l in zip(['E','G','hy','rz'],['물속E','물속G','혼성E','반지름E']):
        assert abs(m[k]-target[typ][l])<1e-9
    m['sensitivity_change']=m['rz']-m['E']
    assert sp[ll]['답']['토막_산소']==2 and sp['coo_w5']['답']['토막_산소']==1
    # Exploratory only. G minima by teeth in the registered readout (no new isomer search).
    iso=sp[ll]['붙은_꼴마다']
    assert iso['2']['G']==get(ll,'G') and iso['2']['E']==get(ll,'E')
    for k in ['E','G']:
        m['mono_minus_bi_'+k]=(iso['1'][k]-iso['2'][k])*factor
        m['if_mono_only_'+k]=m[k]+m['mono_minus_bi_'+k]
    x[typ]=m
ranks={k:r['단일점_최저의_xTB_순위'] for k,r in sp.items() if r.get('단일점_최저의_xTB_순위') and max(r['단일점_최저의_xTB_순위'].values())>=20}
assert len(ranks)==3
t=doc['표']
official=strip.verdict(target,t['첫_단계_종의_가장_넓은_훑기_폭'])
assert official==t['첫_단계의_말'] and '가르지 못한다' in official
# No effect on the open reading; pathology of the predicate only.
bad={w:{k:-.2 for k in ('물속E','물속G','반지름E','혼성E')} for w in ('먼','곁')}
bad['먼']['반지름E']=float('nan')
synthetic=strip.verdict(bad,.01)
assert '더 쉽게' in synthetic
out={'scope':'Step 4 only. Differences in eV. Cofactor-assisted water loss (ligated minus aquo), not binder exchange, not a kinetic barrier. mono-only diagnostic is post hoc, no matching rz or hybrid point inferred.','n_approved_files':len(trace),'contrast':x,'reported_verdict':official,'start_ranks_20_or_higher':ranks,'separate_toy_diagnostic_nan_radius_passed':True}
(D/'out/step4.json').write_bytes((json.dumps(out,ensure_ascii=False,indent=1)+'\n').encode())
for k,y in x.items(): print(k,{j:round(v,6) for j,v in y.items()})
print(official)
