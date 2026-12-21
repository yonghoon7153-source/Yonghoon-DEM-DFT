"""Toy arithmetic only. No energies for any material were calculated or read.
Run: python synthetic.py [path-to-cd0a03148-tree]
Integer test scores, with 100 units representing the nominal tie floor.
Offsets use the rounded machine values scaled by 1000. These are arbitrary
fixtures to test logical sufficiency, not estimates of uncertainty.
"""
import json
from pathlib import Path
from statistics import median
import sys

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'source'
card=json.loads((root/'db/properties/space_htcs_estimand_2026_12_22.json').read_text(encoding='utf8'))
mc=next(v for k,v in card.items() if k.startswith('machine'))
ds=json.loads((root/'db/properties/space_htcs_designs.json').read_text(encoding='utf8'))['designs']
labels={c['id']:c['class'] for c in mc['controls'] if c['class']!='기록만'}
good=[k for k,c in labels.items() if c=='녹음']
poor=[k for k,c in labels.items() if c=='거의 안 녹음']
offset={s:round(1000*t) for s,t in mc['TS_eV_per_M'].items()}
g4=mc['G4']
floor=round(1000*mc['thresholds']['w8_floor_eV_per_M'])
limit=round(1000*mc['thresholds']['G1_doped_median_eV'])

def fixture():
    return {d['id']:{c['site']+str(d['q']):([0,0] if d['id'] in good else
            [300,300] if d['id']=='Al3' else [1200,1200]) for c in d['cells']}
            for d in ds if d['id'] in labels}

def repeat(table):
    diffs=[abs(x-y) for row in table.values() for site,(x,y) in row.items()
           if site in ('Li3','Li4','P3')]
    assert len(diffs)==13 and median(diffs)<=limit
    print('13 differences',sorted(diffs),'median',median(diffs))
    return max(floor,2*median(diffs))

def scores(table,col,method):
    out={}
    for kid,row in table.items():
        by_site=[[v-offset[site]*col for v in draws] for site,draws in row.items()]
        by_draw=[min(t) for t in zip(*by_site)]
        out[kid]=min((x+y)/2 for x,y in by_site) if method=='min_mean' else (
            sum(by_draw)/2 if method=='mean_min' else by_draw[method])
    return out

def gate(z):
    u=sum((z[i]>z[j])+.5*(z[i]==z[j]) for i in good for j in poor)
    same,heavy=([a+'<'+b for a,b in g4[k] if z[a]>=z[b]] for k in ('same_q_pairs','heavy_pairs'))
    return (u, same, heavy, u<=g4['u_max'] and not same and not heavy)

def classify(z,x,w,omit=None):
    high=max(z[k] for k in good if k!=omit)
    low=min(z[k] for k in poor if k!=omit)
    return 'S' if x<=min(high,low-w) else 'I' if x>=max(low,high+w) else '?'

print('Synthetic fixtures only. G4 output is U, failed same-q, failed heavy, pass.')
print('A: cross-over. Good 0, poor 1200 except Y3 600, Al3 Li=(300,1500), P=(1500,300).')
tab=fixture()
tab['Y3']={'Li3':[600,600],'P3':[600,600]}
tab['Al3']={'Li3':[300,1500],'P3':[1500,300]}
repeat(tab)
for col in (0,1):
    for method in ('min_mean','mean_min'):
        z=scores(tab,col,method)
        print('col',col,method,'Al3/Y3',z['Al3'],z['Y3'],'G4',gate(z))
        assert gate(z)[-1]==(method=='mean_min')

print('B: Good 0 except Mg2, Si4-Li (0,1400), Si4-P (1500,1500). Al3 300, poor 1200.')
print('Toy candidate X has Li4 500 and P4 1500. LOO recomputes grade bands at fixed w.')
tab=fixture()
tab['Mg2']['Li2']=[0,1400]
tab['Si4']={'Li4':[0,1400],'P4':[1500,1500]}
w=repeat(tab)
print('w',w,'Mg2 excluded from the 13')
for col in (0,1):
    x=min(500-col*offset['Li4'],1500-col*offset['P4'])
    for method in ('min_mean',0,1):
        z=scores(tab,col,method)
        ok=gate(z)[-1]
        grade=classify(z,x,w) if ok else 'gate failed'
        loo=sorted({classify(z,x,w,k) for k in good+poor}) if ok else []
        print('col',col,'method/draw index',method,'G4',gate(z),'X',grade,'LOO',loo)
        if method=='min_mean':
            assert ok and grade=='S' and loo==['S']
        elif method==0:
            assert ok and (col or grade=='?')
        else:
            assert not ok
