"""Compare the predictions already recorded by c_blind.py with the actual judging path.
No real stage-4 data or solver. DEVELOPMENT_DATA_ONLY, physics_result false.
"""
import c_blind as blind
from decimal import Decimal as D
from pathlib import Path
import collections
import sys
import json
sys.path.insert(0,str(Path.cwd()/'scripts'))
import suyoung_3d_stage4_judge as j
p=j.mk.plan()
r=j.rn
print('windows', {k:v['steps'] for k,v in p['still'].items()},'yield',p['yield_gpa'],'runs',len(p['walk']['runs']))
print('actual factors 8 and 12',r.factor(8,8,14),r.factor(12,8,14))
print('gap limits from t', {n:.05*(2*n)**.5/t for n,t in r.T95.items()})
print('sets: name expected actual | runs expected actual | changes | errors expected actual (8,12)')

def translate(d):
    seen={}
    m=sum(D(z)>0 for z in d['delta'])
    # For each run the grain loads add up to the total AM share; only m grains move.
    # For convenience use the height-table units such that the total load integral is 1.
    off=0
    for spec in p['walk']['runs']:
        k,s,n=spec['run'],spec['pack'],spec['cells']
        idx=blind.cells.index(n)
        x=d['base'][s][idx]
        y=d['solid'][s][idx]
        if any(spec['shift']):
            assert (s,n)==blind.where[off]
            x=d['shift'][off];off+=1
        elif k.count('_')==2:
            z=d[{'mu00':'mu0','am025':'mu25','slow':'slow'}[k.split('_')[-1]]]
            x,y=z if z else (None,None)
        if x is None:
            seen[k]=dict(failed=1)
            continue
        grain=[float(D('.9')/16+((D(x)-D('.90'))/m if i<m else D(0))) for i in range(16)]
        assert min(grain)>=0 and abs(sum(grain)-float(x))<1e-12
        table=dict(grains_band=grain,am=[0]*5+[float(x)]+[0]*14,se=[0]*5+[1-float(x)]+[0]*14)
        obs=dict(window=dict(share=float(x),solid=float(y),porosity_pct=12.),loads=table)
        seen[k]=dict(failed=0,**r.told(obs))
    assert len(seen)==14
    return seen
def grade(d):
    w=r.walk(p,translate(d))
    label=dict(HOLD='HOLD',EIGHT='8',TWELVE='12',SCATTER='scatter',GRID='grid')[w['ending']]
    a=dict(result=label)
    if label=='HOLD':return a,w
    a['line']=[w['left'][s]['share']['in_line'] for s in blind.seeds]
    a['err']=[max(w['left'][s]['share']['on'][n] for s in blind.seeds) for n in (8,12)]
    a['old']=[w['old'][s]['met'] for s in blind.seeds]
    outside=lambda q:None if q is None else not q['met']
    a['friction']=[outside(w['friction'][k]) for k in ('s202_c8_mu00','s202_c8_am025')]
    a['speed']=outside(w['speed']['s202_c8_slow'])
    if label in ('8','12'):a['runs']=w['packings'] or 'box'
    if label=='grid':a['few']=not w['many']
    return a,w

cases=blind.cases()
count=collections.Counter()
def compare(cases):
    for name,d in cases.items():
        b=blind.grade(d)
        a,w=grade(d)
        keys=[k for k in a if k in b and k!='err' and a[k]!=b[k]]
        if b['result']==a['result'] and a['result'] in ('8','12'):
            i=0 if a['result']=='8' else 1
            if [x[i] for x in b['se']]!=[w['se'][s]['met'] for s in blind.seeds]:
                keys.append('se')
        if 'rms' in b: assert abs(w['scatter']['share']-float(b['rms']))<1.e-12
        fm=lambda z:','.join('%.10g'%float(y) for y in z.get('err',[]))
        count.update(keys)
        print(name,b['result'],a['result'],'|',b.get('runs','-'),a.get('runs','-'),'|',','.join(keys) or '=','|',fm(b),fm(a))
        if keys:
            if 'se' in keys:
                print('  allowed to report SE:',[x[i] for x in b['se']],'vs actual',w['se_told'],w['se'])
            print('  changes',[(k,b.get(k),a.get(k)) for k in keys if k!='se'])
            if 'result' in keys or 'runs' in keys: print('  actual followup',w['next'])
        if name=='limits_equal':
            print('  side arms',w['friction'],w['speed'])
compare(cases)
print('blind sets',len(cases),'discrepancies by field',dict(count))
# Follow-ups after inspecting the implementation. No real measurements.
count.clear()
other={f'pack_{v}':blind.make(('.80','.83','.83'),offset=v) for v in ('.0282','.0565','.0843','.0847')}
other['false_grid_8_low']=blind.make(('.93','.95144','.95144'))
other['false_grid_12_high']=blind.make(('.93','.96210','.96210'))
other['line_switch']=blind.make(('.90','.919475','.925'))
other['rule_yes_se']=blind.make(('.93','.933002','.933002'))
other['rule_no_se']=blind.make(('.93','.936','.936'))
other['n5_fp']=blind.make(('.90','.90','.909'),n=5)
other['n5_grid']=blind.make(('.90','.90','.920'),n=5)
other['pack_scatter']=blind.make(('.90','.90','.90'),spread='.016')
compare(other)
print('extra',len(other),'discrepancies by field',dict(count))
for val in ('.900','.901','.901001'):
    for pmean in ('.300','.303','.30300001'):
        for pend in ('.300','.30036'):
            mean=dict(share=.9,solid=.85,p_inside_gpa=float(pmean),p_lid_gpa=.3)
            end=dict(am_share_inside=.9,p_inside_gpa=.30)
            why=r.why_not_read(p,mean,end,float(val),float(pend))
            expect=abs(D(val)-D('.9'))<=D('.001') and abs(D(pmean)/D('.3')-1)<=D('.01')
            print('end share',val,'mean P',pmean,'recount P',pend,'expected_read',expect,'actual',why or 'read')
