"""카드 §2-3 '원소 표 값 스무 가지를 두 방향으로 대 보면' 의 원 스크립트 — 원소 표 값 하나로 2 단 시험의 (가) (나) 를 넘는 것을 찾는다 (에너지 계산 0).

agy P2 지적 (저장소에 없다) 로 넣었다. pymatgen-core 가 있는 파이썬으로 돌린다 (표 파일만 읽는다 · 결과는 2026.12.15 판).
못 하는 것: 두 값을 섞은 자는 안 본다 (그건 confound.py)."""
import gzip, json
from pathlib import Path
import pymatgen.core as pc
P = json.load(gzip.open(Path(pc.__file__).with_name('periodic_table.json.gz'), 'rt', encoding='utf-8')); print('pymatgen-core', pc.__version__)
good=['Ag1','Mg2','Si4']; poor=['Zn2','Y3','La3','Nd3','In3','Ga3','Sb5','Ta5']; al='Al3'
pairs=[('Mg2','Zn2')]+[('Al3',b) for b in ('Y3','La3','Nd3','In3','Ga3')]
E=lambda i:i.rstrip('0123456789'); Q=lambda i:int(i[len(E(i)):])
def num(x):
    if isinstance(x,(int,float)): return float(x)
    try: return float(str(x).split()[0])
    except Exception: return None
def shannon(i,cn='VI'):
    s=P[E(i)].get('Shannon radii',{}).get(str(Q(i)),{})
    for c in ([cn] if cn in s else []) :
        v=s[c]; k='' if '' in v else ('High Spin' if 'High Spin' in v else list(v)[0]); return v[k]['ionic_radius']
    return None
D={'산화수':lambda i:float(Q(i))}
for k in ('Atomic no','Atomic mass','X','Mendeleev no','Atomic radius','Atomic radius calculated','Van der waals radius','Metallic radius','Melting point','Boiling point','Density of solid','Bulk modulus','Molar volume','Electron affinity','Thermal conductivity','IUPAC ordering','Velocity of sound','Youngs modulus'):
    D[k]=lambda i,k=k:num(P[E(i)].get(k))
D['첫 이온화']=lambda i:num((P[E(i)].get('Ionization energies') or [None])[0])
D['이온 반지름 VI']=lambda i:shannon(i,'VI'); D['이온 반지름 IV']=lambda i:shannon(i,'IV')
D['q/r (VI)']=lambda i:(Q(i)/shannon(i,'VI')) if shannon(i,'VI') else None
D['|r−r(Li,VI)|']=lambda i:abs(shannon(i,'VI')-0.76) if shannon(i,'VI') else None
D['|q−자리 전하| (Li 1·P 5)']=lambda i:float(min(abs(Q(i)-1) if Q(i)<=4 else 9, abs(Q(i)-5) if Q(i)>=3 else 9))
rows=[]
for n,f in D.items():
    v={i:f(i) for i in good+poor+[al]}
    miss=[i for i in v if v[i] is None]
    for sgn,lab in ((1,'작을수록 녹음'),(-1,'클수록 녹음')):
        if miss: rows.append((n,lab,None,None,miss)); break
        U=sum((sgn*v[g]>sgn*v[p])+0.5*(v[g]==v[p]) for g in good for p in poor)
        ok=sum(sgn*v[a]<sgn*v[b] for a,b in pairs)
        rows.append((n,lab,U,ok,[]))
for r in sorted(rows,key=lambda r:(r[2] is None, r[2] if r[2] is not None else 0)):
    print(f'{r[0]:28s} {r[1]:10s} U={r[2]} 짝 {r[3]}/6', '★ (가) (나) 다 통과' if r[2] is not None and r[2]<=3 and r[3]==6 else ('(가)만' if r[2] is not None and r[2]<=3 else ''), r[4] or '')
