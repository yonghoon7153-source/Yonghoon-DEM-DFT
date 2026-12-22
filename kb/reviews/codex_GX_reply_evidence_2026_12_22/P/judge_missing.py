"""A synthetic logical test only, using the pinned judge. No physical scores."""
from pathlib import Path
import json, sys
ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'source'
sys.path.insert(0,str(ROOT/'tools'/'space'))
import htcs_designs as h
assert Path(h.__file__).resolve()==ROOT/'tools'/'space'/'htcs_designs.py'
def load(f):return json.loads((ROOT/'db'/'properties'/f).read_text(encoding='utf8'))
m=load('space_htcs_estimand_2026_12_22.json')['machine (도구가 읽는 칸)']
rows=load('space_htcs_designs.json')['designs']
cls={c['id']:c['class'] for c in m['controls']}
assert cls['Si4']==cls['Al3']==h.GOOD
def witness(absent):
    v={}
    for i,d in enumerate(rows):
        tag=d['id']
        c=cls.get(tag)
        # The test row is arbitrary, not a prediction for this design.
        z=1 if c==h.GOOD else 20 if c==h.POOR else 5 if tag=='Na1' else 50+i
        v[tag]={x['site']:[z]*(2 if c in (h.GOOD,h.POOR) else 1) for x in d['cells']}
    for tag in ['Si4','Al3']:
        v[tag]['P']=[10,10]
        v[tag]['Li']=[None,None] if tag in absent else [1,1]
    r=h.judge(v,cls,rows,28)
    assert '멈춤' not in r
    assert all(g['통과'] for g in r['G4'].values())
    out={'Al_Si_Li_missing':list(absent),'n_g1':r['G1']['셀'],'G4_each_pass':True,'G6_pass':r['G6']['통과'],
         'mean_cutoffs_synthetic_only':r['기준']['평균'],'Na1_grade':r['등급']['Na1']['등급'],
         'Na1_flags':r['등급']['Na1']['표지'],'Na1_selected':'Na1' in r['후보'][1],
         'distinct_picks':r['후보_원소_수'],'picks_valid':r['후보_확정']}
    return out
cases=[witness(absent) for absent in [(),('Si4',),('Si4','Al3')]]
assert [r['Na1_selected'] for r in cases]==[False,True,True]
assert not cases[-1]['Na1_flags']
print(json.dumps({'scope':'Synthetic test only, arbitrary scores, no physical results. Na1 is a test key, not a candidate recommendation.','cases':cases},indent=2,ensure_ascii=False))
