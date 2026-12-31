"""End-point, SP and reference failures. Every case calls the reader command (main)."""
from world import *
n='na_ec__t2_c1'
def one(z,k,tag,**kw):
    nm=n+'.'+k
    with z.change(nm,**kw) as d:
        p=z.pool(); x=z.x(p,n);a=p.row(x,k)
        g=p.row(x,'t')
        A=summary(z,tag,n,job=nm,accepted=bool(a and a['ok']),end=a and a.get('끝'),linked=p.linked(x,g['state']) if g and g['ok'] else None,spin_mol=a and a.get('분자_스핀'),spin_metal=a and a.get('금속_스핀'))
        return A
def bad_echo(t):
    assert 'MaxIter 300' in t
    return t.replace('MaxIter 300','MaxIter 110',1)
def drop_eps(t):
    m=re.sub(r'(?m)^  Epsilon +\.\.\. .*?\n','',t)
    assert m!=t
    return m
def newxyz(z,name,a):
    s=z.t/(name+'.xyz');safe_write(s,R.xyz_text(a));return str(s)
def check(z):
    A=summary(z,'C00_control',n,synthetic_job_count=len(z.sites))
    assert gates(A)==[True]*4 and ordered(labels(A)[0])
    p=z.pool();x=z.x(p,n);a=p.geom(x)
    disp={k:max(math.dist(c[1],b[1]) for c,b in zip(a,p.pushed(x,k))) for k in M.PUSH}
    assert all(abs(u-.2)<1.e-10 for u in disp.values())
    emit('C01_displacements',max_A=disp)
    one(z,'fp','C02_fp_Na_spin',스핀=[1.]+[0.]*10)
    one(z,'fm','C03_fm_bad_echo',edit=bad_echo)
    one(z,'fm','C04_fm_twice',edit=lambda t:t+t)
    one(z,'fm','C05_fm_EPS_missing',edit=drop_eps)
    g=W.shape('b','Na');g[0][1][0]+=10
    dpath=newxyz(z,'detached',g)
    a=one(z,'fm','C06_fm_detached_Na',꼴=dpath)
    emit('C06_detail',Na_O_min_A=min(math.dist(g[0][1],p) for e,p in g if e=='O'),threshold=R.RULE['touch']['Na'],other_labels=labels(a,'na_ec','na_emc'),barrier_lines=[s for s in M.words(a) if 'EC ↔ EMC (Na⁺)' in s and '장벽' in s])
    g=W.shape('b','Na');g[-1][1][2]+=6
    one(z,'fm','C07_fm_nonlisted_CH_broken',꼴=newxyz(z,'ΔH',g))
    g=W.shape('p','Na')
    emit('C08_geometry',angle=R.shape(p.sp['na_ec'],g)['각'],threshold=R.RULE['flat_deg'])
    one(z,'fm','C09_fm_flat',꼴=newxyz(z,'flat',g))
    one(z,'v','C10_ts_SP_40_60',스핀=[.4,0.,.6]+[0.]*8)
    one(z,'v','C11_ts_SP_40_60_and_eps_lost',스핀=[.4,0.,.6]+[0.]*8,edit=drop_eps)
    one(z,'v','C12_ts_SP_missing_epsilon',edit=drop_eps)
    one(z,'m10','C13_ts_SP_missing_echo',edit=bad_echo)
    one(z,'t','C14_ts_geometry_40_60',스핀=[.4,0.,.6]+[0.]*8)
    one(z,'fm','C15_both_open',꼴=str(z.t/'oc_Na.xyz'))
    one(z,'fp','C16_failed_scf',모드='scf')
    with z.change('na_emc__t2_c1.fm',missing=True):
        a=summary(z,'C17_unresolved_EMC_push','na_emc__t2_c1')
        emit('C17_detail',emc_missing=a['종']['na_emc']['모자람'],G2_count={k:len(v['짝']) for k,v in a['대조']['기준 계산']['방법'].items()})
        assert ordered(labels(a)[0]) and gates(a)==[True]*4
    with z.change('na_emc__t2_c1.fm',꼴=str(z.t/'oc_Na.xyz')):
        p=z.pool();todo=p.need(p.sp['na_emc'])
        for x,lv in todo:
            z.give(p,x,lv,수준={lv:.25/EV} if lv in ('vg','mg') else {})
        a=summary(z,'C17_later_failed_EMC_push_new_t_fails_reference',replaced=[x['id']+'.'+lv for x,lv in todo])
        assert labels(a)==[H]*3
    with z.change('na_emc__t2_c1.c3t',missing=True):
        assert labels(summary(z,'C18_EMC_reference_missing'))==[H]*3
    with z.change('na_ec_a__a1.v',스핀=[0.,0.,1.]+[0.]*8):
        p=z.pool();x=z.x(p,'na_ec_a__a1');r=p.row(x,'v')
        a=M.analyse(p);m=a['전자가_Na_에_앉은_꼴 (곁)']['na_ec']
        emit('C19_metal_control_returns_to_molecule',reported_as_a=m.get('받는_전위') is not None,metal_spin=r.get('금속_스핀'),mol_spin=r.get('분자_스핀'))
    g=W.shape('o','Na');g[-1][1][0]+=6
    with z.change('na_ec__o1_e1.g',꼴=newxyz(z,'product',g)):
        p=z.pool();x=z.x(p,'na_ec__o1_e1');r=p.row(x,'g')
        for lv in ('v','m'):
            z.give(p,x,lv)
        a=M.analyse(z.pool())
        emit('C20_other_bond_changed_o',accepted=r['ok'],note=r.get('곁'),state=r['state'],published={f:sorted(v) for f,v in a['종']['na_ec']['끊긴_뒤'].items()})
    A=M.analyse(z.pool(reverse=True))
    emit('C21_supplement_first',gates=gates(A),EC_FEC=labels(A,'na_fec','na_ec'))
if __name__=='__main__':
    with world() as z:check(z)
