"""No calculators. Use the supplied geometries and the already opened Step 4 only."""
from pathlib import Path
import sys, json, math, hashlib, re
from collections import Counter
D=Path(__file__).resolve().parents[1]
R=D/'snapshot'; A=R/'db/structures/zn_step4_relaxed_2026_12_30'
V=R/'kb/reviews/claude_HD_repro_2026_12_30'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def save(name,o):(D/'out'/name).write_bytes((json.dumps(o,indent=1,ensure_ascii=False,allow_nan=False)+'\n').encode())
def xyzs(p):
    lines=p.read_text(encoding='utf-8').splitlines()
    while lines:
        n=int(lines[0]); atoms=[(r.split()[0],tuple(map(float,r.split()[1:4]))) for r in lines[2:2+n]]
        assert len(atoms)==n
        yield lines[1], atoms
        lines=lines[2+n:]
def single(p):return next(xyzs(p))[1]
def environment(a,cut=2.6):
    z=next(p for e,p in a if e=='Zn')
    water=set(); lig=set()
    for i,(e,p) in enumerate(a):
        if e!='O':continue
        nH=sum(q=='H' and math.dist(qx,p)<1.27 for q,qx in a)
        nC=sum(q=='C' and math.dist(qx,p)<1.65 for q,qx in a)
        assert (nH,nC) in ((2,0),(0,1)),(i,nH,nC)
        (water if nH==2 else lig).add(i)
    near={i for i,(e,p) in enumerate(a) if e=='O' and math.dist(p,z)<cut}
    return sorted(water&near),sorted(lig&near),len(water)
def shells():
    index=load(A/'INDEX.json')['종']
    for k,item in index.items():
        assert hashlib.sha256((A/item['파일']).read_bytes()).hexdigest()==item['파일_sha256']
    cases={'w6':(6,0),'w5_out1':(5,0),'coo_w5':(5,1),'coo_w4_out1':(4,2)}
    out={k:[] for k in cases};ok=Counter()
    for comment,a in xyzs(V/'shell2_structures.xyz'):
        k=comment.split()[0]; b=single(A/(k+'.xyz'))
        # Script appends 12 waters. Check elemental order before tracing atom index.
        assert [x[0] for x in a]==[x[0] for x in b]+['O','H','H']*12
        old,lig0,w0=environment(b); now,lig1,w1=environment(a)
        assert (len(old),len(lig0))==cases[k] and w1==w0+12
        ok[k]+=int((len(now),len(lig1))==cases[k])
        out[k].append({'index':int(comment.split()[2]),'water_total':w1,'water_first':len(now),'carboxylate_first':len(lig1),'enters_1based':sorted(i+1 for i in set(now)-set(old)),'leaves_1based':sorted(i+1 for i in set(old)-set(now)),'prefix_length':len(b),'CN_2.50_2.70':[list(map(len,environment(a,q)[:2])) for q in [2.5,2.7]]})
    assert [ok[k] for k in cases]==[6,3,6,6] and all(len(rows)==6 for rows in out.values())
    rows=[list(map(float,re.findall(r'[-+]\d+\.\d+',l))) for l in (V/'shell2.out').read_text(encoding='utf-8').splitlines()[12:16]]
    assert list(map(len,rows))==[3,3,3,2]
    def contrast(w6,w5,c5,c4):return c4-c5-w5+w6
    no=contrast(*(row[0] for row in rows))
    yes=contrast(*(sum(row[1:])/(len(row)-1) for row in rows))
    print('shell counts',dict(ok),'refill',[(r['index'],r['enters_1based'],r['leaves_1based']) for r in out['w5_out1'] if r['water_first']==6])
    save('shells.json',{'source':'atom index tracked assuming xTB preserves order. Coordination 2.60 A. Geometry only. No xTB or PBE run.','verified_index_hashes':len(index),'retained':ok,'radius_change_difference_eV_reconstructed_from_displayed_PBE_numbers':{'unaugmented_local':round(no,6),'augmented_mean_of_available':round(yes,6),'n_per_state':[len(r)-1 for r in rows],'rounding_only_worst_case_per_contrast':.02},'frames':out})
def shared():
    sys.path.insert(0,str(R/'tools/zn'))
    import zn_bind as B
    a=single(R/'db/inputs/zn_step3a_2026_12_28/starts/so4_w6x__A1.xyz')
    z=next(x for e,x in a if e=='Zn')
    s=next(x for e,x in a if e=='S')
    group={i for i,(e,p) in enumerate(a) if e=='S' or (e=='O' and math.dist(p,s)<1.75)}
    assert len(group)==5
    def obs(b):
        d=min(math.dist(p,r) for i,(e,p) in enumerate(b) if i in group and e=='O' for q,r in b if q=='H')
        return {'min_sulfate_O_to_water_H_A':round(d,4),'state':B.state_of("ZnL",a,b),'target':B.parse('so4_w6x')['main']}
    v=tuple((b-c)*8/math.dist(s,z) for b,c in zip(s,z))
    bad=[(e,tuple(k+t for k,t in zip(p,v)) if i in group else p) for i,(e,p) in enumerate(a)]
    y,u=obs(a),obs(bad)
    assert y['state']==u['target']==u['state'] and u['min_sulfate_O_to_water_H_A']>6
    print('sulfate geometry probe',y,u)
    save('shared_pair.json',{'scope':'B.state_of / B.parse only. Rigid translation of sulfate, no energy read.','original':y,'move_8A_outward':u})
if __name__=='__main__':shells();shared()
