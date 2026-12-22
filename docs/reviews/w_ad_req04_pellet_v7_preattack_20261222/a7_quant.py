"""Attack 7: quantiles and table cells against an own brute-force reader; random and nasty inputs, incl. what the author's reader test leaves out."""
# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
TREE=__import__('os').environ['V7_TREE']
import sys,random,math,itertools,csv,io
from fractions import Fraction as F
from decimal import Decimal as D
sys.path.insert(0,TREE+'/scripts')
import req04_weak_boundary as wb, test_req04_weak_boundary as T
rng=random.Random(20261222)
def brute_area(v,A,k):
    X=[F(D(wb.canon(x))) for x in v]; B=[F(D(wb.canon(a))) for a in A]
    tot=sum(B); 
    if not B: return None
    if tot==0: return None
    c=[x for x,b in zip(X,B) if b>0 and 100*sum(bb for xx,bb in zip(X,B) if xx<=x)>=k*tot]
    return min(c)
def brute_count(v,k):
    X=sorted(F(D(wb.canon(x))) for x in v); return X[math.ceil(F(len(X)*k,100))-1]
bad=0
for t in range(6000):
    n=rng.choice((1,2,3,5,10,11,20,29))
    pool=[0.0,0.0,0.1,0.3,0.30000000000000004,1e-17,5e-324 if False else 1e-200,2.5]
    v=[rng.choice(pool) for _ in range(n)]
    A=[rng.choice((0.0,0.011,0.198,0.1,0.29,2.61,0.9999999999999999,1.0,1e-18,1e15)) for _ in range(n)]
    q=wb.area_quantiles(v,A); c=wb.count_quantiles(v)
    for k in (10,50,90):
        b=brute_area(v,A,k)
        if q[k].exact!=b: bad+=1; print('AREA',v,A,k,q[k],b)
        if c[k].exact!=brute_count(v,k): bad+=1; print('COUNT',v,k)
print('area/count quantile mismatches',bad)

def random_run(seed):
    r=random.Random(seed); nf=r.choice((1,2,3,8,20,40)); faces=[];bonds=[];bid=0;areq=[]
    plan=[]
    for f in range(1,nf+1):
        nb=r.choice((0,0,1,1,1,2,3))
        A=r.choice((r.uniform(1e-4,0.6),0.1,0.05,0.25))
        nz=r.uniform(-1,1); plan.append((f,nb,A,nz))
        for _ in range(nb): bid+=1; areq.append((bid,f,r.choice((r.uniform(0.005,0.35),0.1,0.25))))
    if not areq: return None
    b=wb.log_radius_bins([a for *_,a in areq],"0.6")
    for (i,f,a),q,u in zip(areq,b.a_req,b.a_used): bonds.append(wb.Bond(i,f,q,u,wb.critical_force_nN(u,"0.11"),r.choice(("","","","hold_2p5","hold_3p0"))))
    for f,nb,A,nz in plan:
        faces.append(wb.Face(f,f,f+1,wb.canon(A),(wb.canon(math.sqrt(1-nz*nz)),"0",wb.canon(nz)),("0","0","0"),r.choice(("inner","inner","boundary")),"bonded" if nb else r.choice(("pore_nbr","geo_only"))))
    keys=dict(run_id=f"r{seed}",arm="main",P_fab_MPa="10",seed="1",W_Jm2="0.11",a_b_rule="a_c",a_bin_rule="log_rel2pct",a_rel_err_max=wb.canon(float(b.rel_err_max)))
    return wb.Run(keys,tuple(faces),tuple(bonds),{"hold_2p5":dict(T.GO),"hold_3p0":dict(T.GO)})

def reader(faces_csv,table_csv):
    """own reader: definitions of sec 6-3-6 / 7-3 only."""
    fs=list(csv.DictReader(io.StringIO(faces_csv.decode()))); tb=list(csv.DictReader(io.StringIO(table_csv.decode())))
    out=[]
    ex=lambda s:F(D(s))
    for row in tb:
        base=[f for f in fs if f['population']==row['population'] and row['orient_bin'] in('all',f['orient_bin'])]
        sel=base if row['rows']=='all_faces' else [f for f in base if f['bond_ids']]
        exp={}
        A=sum((ex(f['A_GB_um2']) for f in sel),F(0))
        exp['n_face']=str(len(sel)); exp['n_face_bonded']=str(sum(1 for f in base if f['bond_ids']))
        exp['n_face_multi_bond']=str(sum(1 for f in sel if f['bond_ids'].count(';')>0))
        exp['n_face_phi_gt1']=str(sum(1 for f in sel if ex(f['phi_f'])>1))
        exp['n_break_cum_since_S3']=str(sum(int(f['n_broken_cum']) for f in base)); exp['n_bond_S3']=str(sum(int(f['n_bond_S3']) for f in base))
        qf=[];qa=[]
        for name,col,unit in (('phi','phi_f',''),('sigma_face','sigma_face_MPa','_MPa'),('G_face','G_face_Jm2','_Jm2')):
            X=[ex(f[col]) for f in sel]; B=[ex(f['A_GB_um2']) for f in sel]
            for k in (10,50,90):
                if not sel: exp[f'{name}_p{k}{unit}']='N/A'; exp[f'{name}_aw_p{k}{unit}']='N/A'; continue
                i=math.ceil(F(len(X)*k,100)); exp[f'{name}_p{k}{unit}']=repr(float(sorted(X)[i-1]))
                if i==1: qf.append(f'{name}_p{k}=q_eq_min')
                if i==len(X): qf.append(f'{name}_p{k}=q_eq_max')
                x=min(x for x in X if 100*sum(b for y,b in zip(X,B) if y<=x)>=k*A); exp[f'{name}_aw_p{k}{unit}']=repr(float(x))
                if x==min(X): qa.append(f'{name}_aw_p{k}=qa_eq_min')
                if x==max(X): qa.append(f'{name}_aw_p{k}=qa_eq_max')
        exp['q_flags']=set(qf); exp['qa_flags']=set(qa)
        if sel:
            s=sum((ex(u)**2 for f in sel for u in f['a_used_um'].split(';') if u),F(0))
            exp['phi_area_total~']=math.pi*float(s/A)
            exp['cap~']=math.fsum(min(math.pi*float(sum((ex(u)**2 for u in f['a_used_um'].split(';') if u),F(0))),float(ex(f['A_GB_um2']))) for f in sel)/float(A)
        for k,vv in exp.items():
            got=row.get(k.rstrip('~'),row.get('phi_area_total_cap1'))
            if k=='cap~': got=row['phi_area_total_cap1']
            if k in('q_flags','qa_flags'): got=set(x for x in row[k].split(';') if x)
            if k.endswith('~'):
                if abs(float(got)-vv)>1e-13*max(1,vv): out.append((k,got,vv))
            elif got!=vv: out.append((row['orient_bin'],row['population'],row['rows'],k,got,vv))
    return out
nbad=0;nr=0
for s in range(400):
    r=random_run(s)
    if r is None: continue
    for st,c in wb.handover_copies(r).items():
        nr+=1; o=reader(c.faces_csv,c.table_csv)
        if o: nbad+=1; print(s,st,o[:3])
print('copies read back by own reader',nr,'with mismatches',nbad)
