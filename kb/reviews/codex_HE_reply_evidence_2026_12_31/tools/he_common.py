"""Inputs and independent composition accounting. No import from the reviewed code."""
from pathlib import Path
import sys, math, json, re, hashlib, csv, statistics
BASE=Path(__file__).resolve().parents[1]
ROOT=BASE/'snapshot'
DB=ROOT/'db/raw/mp_snapshot_2026_09_28'
RAW=ROOT/'db/raw/cascade_neutral_recalc_2026_12_28'
PROP=ROOT/'db/properties'
def read(p):
    return json.loads(p.read_text('utf-8'))
def csvrows(p):
    with p.open(encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
def save(d,p):
    p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(d,allow_nan=False,indent=1,ensure_ascii=False,sort_keys=True)+'\n',encoding='utf8',newline='\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def triple(xs,n=7):
    ys=list(xs)
    return [round(float(f(ys)),n) for f in [min,statistics.median,max]]
def parse(s):
    parts=re.findall(r'([A-Z][a-z]?)(\d*\.?\d*)',s)
    assert ''.join(a+b for a,b in parts)==s and len(set(a for a,b in parts))==len(parts),s
    return {a:float(b or 1) for a,b in parts}
CLOSED={'half':'Li0.5NiO2','li':'Li','full':'LiNiO2','full_co':'LiCoO2','half_co':'Li0.5CoO2'}
SIDES=['half','li']
NI=[f'ni@{2.5+i/4:.2f}' for i in range(8)]
ALL_LANES={k:(c,None) for k,c in CLOSED.items()}|{f'{met}@{2.5+i/4:.2f}':(cat,2.5+i/4) for met,cat in [('ni','LiNiO2'),('co','LiCoO2')] for i in range(8)}
SEEN={'BaO','CaO','Ga2O3','GeO2','HfO2','Na2O','SnO2'}
ROSTER=PROP/'cascade_neutral_roster_2026_12_28.json'
ROWS=read(ROSTER)['rows']
FORM={t['name']:t['formula'] for t in ROWS}
assert len(ROWS)==len(FORM)
HOST=FORM['HOST']
assert parse(HOST)==dict(Li=24,P=4,S=20,Cl=4)
DGN={r['species']:r for r in ROWS if r['kind']=='design'}
OX={s:r for s,r in DGN.items() if 'O' in parse(s) and 'Li' not in parse(s)}
NEW=sorted(set(OX)-SEEN)
assert len(OX)==36 and len(NEW)==29
def case(s):
    r=OX[s];site=r['site'];other='Li' if site=='P' else 'P'
    x=FORM[s];m=FORM[s+'/metal'];a=FORM['O'+str(r['k'])]
    opp=FORM[s+'/'+other+'-site/metal'];opx=FORM[s+'/'+other+'-site/oxide']
    pp,ll=(m,opp) if site=='P' else (opp,m)
    po,lo=(x,opx) if site=='P' else (opx,x)
    return x,m,a,pp,ll,po,lo
V=read(RAW/'values.json')
