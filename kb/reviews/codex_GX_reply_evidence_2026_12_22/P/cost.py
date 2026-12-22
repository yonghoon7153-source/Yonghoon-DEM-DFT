"""Card bookkeeping only. Cost equivalents, not measurements. No solver."""
from pathlib import Path
import sys,json
root=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'source')
def get(k):return json.loads((root/'db'/'properties'/k).read_text(encoding='utf8'))
rows=get('space_htcs_designs.json')['designs']
m=get('space_htcs_estimand_2026_12_22.json')['machine (도구가 읽는 칸)']
test={d['id'] for d in m['controls'] if d['class'] in ('녹음','거의 안 녹음')}
record={d['id'] for d in m['controls'] if d['class']=='기록만'}
ids={d['id'] for d in rows}
def report(tag,controls):
    amap=ids-controls-record
    first={d['id'] for d in rows if d['id'] in amap and d['shortlist_ok']}
    n=lambda labels:sum(len(d['cells']) for d in rows if d['id'] in labels)
    g1=sum({3:2,4:1}.get(d['q'],0) for d in rows if d['id'] in controls)
    assert n(controls)+n(record)+n(amap)==122
    gate=n(controls)*2+1
    size=12
    all_equiv=gate+size+n(record)+4+n(amap)
    print(tag)
    print('  control cells, G1 cells, record cells excluding four co-doping variants, map cells:',n(controls),g1,n(record),n(amap))
    print('  candidate eligible rows, map cells first, rest:',len(first),n(first),n(amap-first))
    print('  equivalent batches gate, gate+size, all:',gate, gate+size, all_equiv)
    print('  hours excluding LP at assumed 0.10 s/step: gate, gate+size, all:',*(round(z*23600*.1/3600,3) for z in (gate,gate+size,all_equiv)))
    print('  map-first eligible among Ca,Ga,Zn:',sorted(first&{'Ca2','Ga3','Zn2'}))
for name,cont in [('R2',test),('Ca undecided',test-{'Ca2'}),('Ga as 0.10',test|{'Ga3'}),('Ca undecided and Ga as 0.10',test-{'Ca2'}|{'Ga3'}),('Ca poor and Ga as 0.10',test|{'Ga3'})]:
    report(name,cont)
