"""Basis selection, G2 consistency, and incomplete candidate tests from synthetic records."""
from world import *
def levels(p,n):
    return sorted(x['id']+'.'+k for x,k in p.need(p.sp[n]))
def xread(z,p,n,lv):return p.row(z.x(p,n),lv)
def run(z):
    m='na_ec';ts=m+'__t2_c1';e1=m+'__t1_e1'
    p=z.pool()
    n0=levels(p,m)
    assert not n0
    x=z.x(p,ts)
    a=z.give(p,x,'mf',z.alt,수준={'mf':.09/EV})
    p=z.pool([z.ex,z.alt]);T=M.tabulate(p,p.sp[m]);nd=M.numbers(p.sp[m],T)
    emit('D01_M_only',m_shift=(T['t:c1'][0]['mf']-T['t:c1'][0]['m'])*EV,actual_mf_accepted=xread(z,p,ts,'mf')['ok'],wide=nd['온전한_기저'],remaining=levels(p,m))
    assert not nd['온전한_기저']
    # Move only the full-basis value for the c1 barrier, then supply all requested M records.
    with z.change(ts+'.vf',수준={'vf':.31/EV}):
        p=z.pool()
        ask=levels(p,m);emit('D02_switch_requested_jobs',jobs=ask)
        assert ask and all(k.endswith('.mf') for k in ask)
        for u,k in p.need(p.sp[m]):
            z.give(p,u,k,수준={'mf':(.31/EV if u['id']==ts else 0.)})
        p=z.pool()
        T=M.tabulate(p,p.sp[m]);N=M.numbers(p.sp[m],T)
        pick=lambda f:min(N['B'][f+' 30'],key=N['B'][f+' 30'].get)
        a=M.analyse(p)
        emit('D03_top_changes_after_full',core_picked={f:M.top(T,f)[0] for f in M.FUN},full_picked={f:pick(f) for f in M.FUN},needs=levels(p,m),missing=N['모자람'],open_keys={f:sorted(N['끊긴_뒤'][f]) for f in M.FUN},o_present='o:e1' in T,gates=gates(a))
        assert levels(p,m)==[] and pick('v')=='e1' and N['모자람'] and not N['끊긴_뒤']['v']
        for lv in M.PUSH:
            z.give(p,z.x(p,e1),lv)
        a=summary(z,'D04_added_missing_push_only')
        d=a['표'][m]['t:e1'][0]
        emit('D04_detail',final_T_is_linked=d['끝'],ref_not_available=[k for k in M.REF if k not in d],cc_count={k:len(v['짝']) for k,v in a['대조']['기준 계산']['방법'].items()})
        assert d['끝'] and not any(k in d for k in M.REF) and ordered(labels(a)[0])
        # Add all of e1's reference jobs. Shift its gas SP by a quantity over the tolerance.
        for lv in M.REF:
            z.give(p,z.x(p,e1),lv,수준={lv:.22/EV if lv in ('vg','mg') else 0.})
        a=summary(z,'D05_wrong_gas_reference_on_full_winner')
        tab=a['표'];counter=deepcopy(tab)
        del counter[m]['t:c1']
        C=M.reference(counter,['na_ec','na_fec','na_emc'])
        emit('D05_reselect_same_winner_for_G2',actual_gates=gates(a),G2_if_selected_e1={f:q['ok'] for f,q in C['방법'].items()})
        assert not any(q['ok'] for q in C['방법'].values()) and gates(a)==[True]*4
    # resuming after SCF failure vs missing geometry. Extra records above are unused after reset.
    with z.change('na_fec__nt1_c1.t',missing=True):
        a=summary(z,'D06_missing_supplemental_TS','na_fec__nt1_c1');assert not ordered(labels(a)[0])
    with z.change('na_fec__nt1_c1.t',모드='scf'):
        p=z.pool(); ask=levels(p,'na_fec')
        for x,k in p.need(p.sp['na_fec']):z.give(p,x,k)
        a=summary(z,'D07_failed_supplemental_TS','na_fec__nt1_c1',replacement_jobs=ask)
        emit('D07_detail',elected=a['종']['na_fec']['구조']['v'].get('t:c1'),failures=a['못_읽은_잡'])
    # One SP changes electronic state on the geometry that is best for v.
    # The other geometry was outside near previously. Make its G close enough, without changing the ranking.
    with z.change('na_fec__t2_c1.t',dG=-.08/EV):
        p=z.pool()
        k='na_fec'
        assert len(p.near(p.table(p.sp[k])['t:c1']))==2
        two=[x[2]['id'] for x in p.near(p.table(p.sp[k])['t:c1'])]
        rec=levels(p,k)
        for x,l in p.need(p.sp[k]):z.give(p,x,l)
        p=z.pool()
        with z.change('na_fec__nt1_c1.m',스핀=[1.]+[0.]*10):
            p=z.pool()
            # Supply the missing secondary jobs/push with current labels.
            pending=levels(p,k)
            for x,l in p.need(p.sp[k]):z.give(p,x,l)
            p=z.pool();t=p.table(p.sp[k]);T=M.tabulate(p,p.sp[k]); nd=M.numbers(p.sp[k],T)
            emit('D08_functional_cross_pruning',both_candidates=two,first_extra=rec,second_extra=pending,v_winner_in_need=p.best(p.near(t['t:c1']),'v')['id'],v_winner_in_report=nd['구조']['v'].get('t:c1'),survivors=[q['id'] for q in T.get('t:c1',[])],missing=nd['모자람'])
    # All classes fail on just one method, there is another transition state.
    with z.change(ts+'.m',스핀=[1.]+[0.]*10):
        p=z.pool();T=M.tabulate(p,p.sp[m]);a=M.analyse(p)
        emit('D09_state_cross_pruning',candidate_m_code=xread(z,p,ts,'m')['code'],candidate_v_ok=xread(z,p,ts,'v')['ok'],reported_c1='t:c1' in T,remaining=levels(p,m),gates=gates(a),labels=labels(a),picked=a['종'][m]['구조']['v'])
if __name__=='__main__':
    with world() as z:run(z)
