"""Real sealed input inventory; every .out is invented. No ab initio or molecular dynamics.
Each input is routed through its own R.input_text. Optimizer-like responses use deterministic
geometric templates constructed solely from that species' own start. No numerical interpretation.
"""
from world import *
from itertools import product
from push import bad_echo
def minus(u,v):return [x-y for x,y in zip(u,v)]
def unit(u):return [x/math.hypot(*u) for x in u]
def cross(u,v):return [u[i-2]*v[i-1]-u[i-1]*v[i-2] for i in range(3)]
def moved(a,i,v,scale):
    a=deepcopy(a);a[i]=(a[i][0],[x+scale*y for x,y in zip(a[i][1],v)])
    return a
def attach(a,s):
    if not s['metal'] or not s['carbonyl']:return a
    o,c,*_=s['carbonyl'];u=unit(minus(a[o][1],a[c][1]));m=s['metal'][0]
    a=deepcopy(a);a[m]=(a[m][0],[x+1.95*y for x,y in zip(a[o][1],u)])
    return a
def bent(a,s):
    if not s['carbonyl']:return a
    o,c,x,y=s['carbonyl']
    normal=unit(cross(minus(a[x][1],a[o][1]),minus(a[y][1],a[o][1])))
    return min((moved(a,c,normal,h) for h in (-.36,.36)),key=lambda z:R.shape(s,z)['각'])
def cut(a,s,q):
    i,j,r=s['bonds'][q];u=unit(minus(a[j][1],a[i][1]))
    return moved(a,j,u,1.37*r-math.dist(a[i][1],a[j][1]))
class All(Box):
    def __init__(self,tmp):
        self.t=Path(tmp).resolve()
        self.parts=input_only(tmp);self.d0=Path(self.parts[0][1]);self.d1=Path(self.parts[1][1])
        self.ex=self.t/'list'; self.extras=[str(self.ex)];self.sites={};self.config={}
        p=self.pool(); ref={}
        assert p.P[1].doc['앞_세트']['봉인']==p.P[0].seal
        for pp in p.P:
            for x in pp.doc['starts']:
                s=pp.sp[x['species']];n=s['name'];p0=R.read_xyz(str(Path(pp.root)/'starts'/(x['id']+'.xyz')))
                ref.setdefault(n,attach(p0,s))
        count=Counter()
        for pp in p.P:
            for x in pp.doc['starts']:
                s=pp.sp[x['species']];n=s['name'];k=x['kind'];bond=x['bond']; key=(n,k,bond,x["q"])
                self.configure(x,ref[n],s,count[key]);count[key]+=1
        assert sum(count.values())==204
        with patch.object(F,'look',self.lookup):
            for pp in p.P:
                for s in pp.sp.values():
                    for _ in range(4):
                        todo=pp.plan(s)
                        if not todo:break
                        for x,lv in todo:
                            self.write(Path(pp.work),*pp.text(x,lv),geom=lv in R.OPTS)
                    else:raise AssertionError('unclosed initial plan')
            self.add_all()
    def lookup(self,n):
        return self.config.get(n,self.config.get(n.split('.')[0],{}))
    def xyz(self,n,a):
        name=self.t/(n+'.xyz')
        if not name.is_file():safe_write(name,R.xyz_text(a))
        return str(name)
    def configure(self,x,a,s,j):
        i=x['id'];n=s['name'];k=x['kind'];m=x['mult'];bond=x['bond'];na=s['metal']
        # Index offsets only create tests with known positive/negative signs.
        e=['na_ec','na_fec','na_pc','na_emc','na_dmc','na_vc','li_ec','li_fec']
        shift=.21*e.index(n) if n in e else .0
        idx=next(iter(s['mol']),0)
        if s.get('carbonyl'):idx=s['carbonyl'][1]
        if k=='a':idx=na[0]
        spin=lambda p:[float(t==p) for t in range(len(a))]
        w={'스핀':spin(idx)}
        if k=='z':
            w.update(E=(0. if x['q']==0 else -(R.RULE['g0'][n.split('_')[1]]+R.RULE['g0_ref'])/EV)+j*.0005)
        else:
            cat=s.get('cation');h0=-(shift+R.RULE['Eabs'].get(cat,0.))
            h=(0 if k=='p' else h0)+.12*j
            if k=='b':w.update(꼴=self.xyz(n+'_b',bent(a,s)),수준={'lam':(1.-h)/EV})
            elif k=='t':
                u,v,_=s['bonds'][bond]
                h+=.10+.05*list(s['bonds']).index(bond)
                # PC serves only as a synthetic, non-reference missing-candidate control.
                # Two c1 structures within 1 kcal/mol. Fine energies separate them.
                if n=='na_pc' and bond=='c1' and j==1:
                    h=h0+.12
                    w.update(수준={lv:.36/EV for lv in ['v','m','vf','mf','m10','m65','v10','v65']})
                elif n=='na_pc' and not (bond=='c1' and j==0):
                    h+=.40
                w.update(떨림=[u,v],꼴=self.xyz(n+'_t',a))
                self.config[i+'.fp']={'꼴':self.xyz(n+'_cut_'+bond,cut(a,s,bond)),'스핀':spin(idx)}
                self.config[i+'.fm']={'꼴':self.xyz(n+'_b',bent(a,s)),'스핀':spin(idx)}
            elif k=='o':
                w.update(꼴=self.xyz(n+'_cut_'+bond,cut(a,s,bond)));h-=.3
            else:w.update(꼴=self.xyz(n+'_p',a))
            w['E']=h/EV
        self.config[i]=w
def run(z):
    rc,txt,a=z.run()
    assert rc==0
    na=[k for k in a['짝'] if k.startswith('na_')]
    assert len(na)==15 and all(k not in s for s in a['짝'] for k in ('pf6','_a '))
    emit('F01_synthetic_only_real_start_inventory',invented_jobs=len(z.sites),starts=sum(s.rsplit('.',1)[1] in R.OPTS for s in z.sites),seals=a['봉인'],gates=gates(a),na=na_counts(a),salt_records=sorted(a['염']),ec_fec=labels(a),missing={k:v['모자람'] for k,v in a['종'].items() if v['모자람']},need={k:v for k,v in a['남은_잡'].items() if v},bad=a['못_읽은_잡'])
    emit('F02_structural_routes',retained={n:len(v) for n,v in a['구조마다'].items()},unfit=Counter(k for k,U in a['구조마다'].items() for v in U.values() if not v['쓴다']),salt_keys={k:list(v.keys()) for k,v in a['염'].items()},picks={k:v['구조']['v'].get('t:c1') for k,v in a['종'].items()},G0_has_four=len(a['대조']['기준 분자']['값'])==4)
    for m in ('na_ec','na_fec','na_emc','li_ec','li_fec'):
        assert a['종'][m]['구조']['v'].get('t:c1')
    assert gates(a)==[True]*4
    t=a['종']['na_emc']['구조']['v']['t:c1']
    with z.change(t+'.fm',missing=True):
        rc,_,b=z.run()
        emit('F03_unchecked_EMC',ec_fec=labels(b),gates=gates(b),na=na_counts(b),pending=b['남은_잡']['na_emc'],emc_missing=b['종']['na_emc']['모자람'])
    p=z.pool();k=a['종']['na_ec']['구조']['v']['b'];x=z.x(p,k)
    other=z.t/'copy';z.give(p,x,'m10',other,수준={'m10':-.90/EV})
    rc,_,A=z.run(extras=[z.ex,other]);rc,_,C=z.run(extras=[other,z.ex])
    emit('F04_duplicate_sidecar',same_input=sha(z.ex/(k+'.m10')/(k+'.m10.inp'))==sha(other/(k+'.m10')/(k+'.m10.inp')),paired=[labels(A),labels(C)],gates=[gates(A),gates(C)],same_seals=A['봉인']==C['봉인'])
    assert labels(A)!=labels(C)
    u=a['종']['na_ec']['구조']['v']['t:c1']
    with z.change(u+'.fm',edit=lambda x:x+x):
        rc,_,b=z.run()
        emit('F05_double_push_run',ec_fec=labels(b),gates=gates(b),na=na_counts(b),linked=b['표']['na_ec']['t:c1'][0]['끝'])
    with z.change(a['종']['li_fec']['구조']['m']['p']+'.m65',missing=True):
        rc,_,b=z.run()
        emit('F06_unrelated_Li_65',na=na_counts(b),gates=gates(b),reason=b['종']['li_fec']['모자람'])
    with z.change('g0_fec__ze1.z',모드='scf'):
        _,_,b=z.run()
        emit('F07_failed_control_start',gates=gates(b),na=na_counts(b),row=b['구조마다']['g0_fec']['g0_fec__ze1'],G0_present=list(b['대조']['기준 분자']['값']))
    j=a['짝']['na_ec ↔ na_fec']['점수']
    c30=[M.score(a['종']['na_ec'],f+' 30',.5,1.)-M.score(a['종']['na_fec'],f+' 30',1.,1.) for f in M.FUN]
    emit('F08_score_mixed_mean',mean=sum(c30)/2,diagonal=j.get('차'),decision=j['판정'],cli=[l for l in txt.splitlines() if l.startswith('EC ↔ FEC (Na⁺)') and '조건부' in l])
    assert abs(sum(c30)/2)<.15 and ordered(j['판정'])
    def pc(b,id,cli):
        n='na_pc'
        emit(id,gates=gates(b),labels=labels(b,'na_ec',n),directions=[l for l in cli.splitlines() if l.startswith('EC ↔ PC (Na⁺)') and '장벽' in l],read_errors=b['못_읽은_잡'],chosen=b['종'][n]['구조'].get('v',{}).get('t:c1'),miss=b['종'][n]['모자람'],missing_bond=b['종'][n]['결합']['못_찾음'],pending=b['남은_잡'][n])
    pc(a,'F09_PC_full_control',txt)
    v=a['종']['na_pc']['구조']['v']['t:c1']
    with z.change(v+'.t',missing=True):
        _,c,b=z.run();pc(b,'F10_PC_missing_geometry',c)
    with z.change(v+'.t',모드='scf'):
        z.add_all()
        _,c,b=z.run();pc(b,'F11_PC_failed_geometry',c)
    onNa=[1.]+[0.]*(len(p.sp['na_pc']['atoms'])-1)
    with z.change(v+'.m',edit=bad_echo,스핀=onNa),z.change(v+'.v',edit=bad_echo,스핀=onNa):
        z.add_all()
        _,c,b=z.run();pc(b,'F12_PC_SP_wrong_echo_and_state',c)
        q=z.pool();sp=z.x(q,v)
        emit('F12_detail',bad_why=[q.row(sp,k)['why'] for k in M.FUN],chosen=[b['종']['na_pc']['구조'][f]['t:c1'] for f in M.FUN])
    with z.change(v+'.m',edit=bad_echo),z.change(v+'.v',edit=bad_echo):
        _,c,b=z.run();pc(b,'F13_PC_SP_just_wrong_echo',c)
    _,c,b=z.run();pc(b,'F14_PC_return_to_control',c)
if __name__=='__main__':
    with patch.dict(os.environ,{},clear=False), tempfile.TemporaryDirectory(prefix='sealed-') as d:
        os.environ.pop('FAKE_RED_LOG',None);os.environ.pop('FAKE_RED',None)
        z=All(d)
        with patch.object(F,'look',z.lookup):run(z)
