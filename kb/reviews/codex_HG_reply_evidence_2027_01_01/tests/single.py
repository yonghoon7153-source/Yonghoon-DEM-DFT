"""Targeted read-path checks using just one changed job in the full sealed inventory.
No search of any other directories. All changes are to synthetic responses under a temporary root.
"""
from sealed import *
def test(z):
    _,_,base=z.run()
    pc=base['종']['na_pc']['구조']['v']['t:c1']
    assert pc=='na_pc__t1_c1'
    @contextmanager
    def extras(tag):
        previous=z.ex,z.extras,z.sites
        z.ex=z.t/('supplement_'+tag)
        z.extras=previous[1]+[str(z.ex)]
        z.sites=dict(previous[2])
        try:yield
        finally:z.ex,z.extras,z.sites=previous
    def record(tag,job,*,fill=False,**kw):
        with extras(tag),z.change(job,**kw):
            if fill:z.add_all()
            p=z.pool();x=z.x(p,job)
            q=p.row(x,job.rsplit('.',1)[1])
            rc,out,a=z.run()
            k=x['species']
            emit(tag,job=job,rc=rc,ok=q and q.get('ok'),code=q and q.get('code'),end=q and q.get('끝'),
                bad=a['못_읽은_잡'],gates=gates(a),pc=labels(a,'na_ec','na_pc'),ec_fec=labels(a),
                pc_selected={f:a['종']['na_pc']['구조'][f].get('t:c1') for f in M.FUN},
                gate_count=[len(u['짝']) for u in a['대조']['기준 계산']['방법'].values()],
                supplement=sorted(f.name for f in z.ex.iterdir()) if z.ex.exists() else [],pending={n:v for n,v in a['남은_잡'].items() if v},miss=a['종'].get(k,{}).get('모자람'))
            return a
    # Only one of two reference push records is damaged. All other responses unchanged.
    em=base['종']['na_emc']['구조']['m']['t:c1']
    def stop_early(t):
        assert 'THE OPTIMIZATION HAS CONVERGED' in t
        k=t.replace('THE OPTIMIZATION HAS CONVERGED','The optimization did not converge but reached the maximum').replace('FINAL ENERGY EVALUATION AT THE STATIONARY POINT','END OF OPT CYCLE')
        assert not Z.parse_out(k)['converged'] and Z.parse_out(k)['normal']
        return k
    record('J01_unconverged_push_direction_only',em+'.fm',edit=stop_early)
    def lose_input(t):
        return t.replace('MaxIter 300','MaxIter 310')
    record('J02_only_one_EMC_echo',em+'.fm',edit=lose_input)
    record('J03_only_one_EMC_SCF',em+'.fm',모드='scf')
    record('J04_EMC_CC_SCF',em+'.c3t',모드='scf')
    record('J05_EMC_CC_no_spin',em+'.c3t',모드='nospin')
    # A bad temperature in a G0 row is a positive control on evidence checks.
    record('J06_G0_wrong_temperature','g0_fec__ze1.z',edit=lambda t:t.replace('298.15K','299.15K'))
    # Distinguish selections made on the two functionals and the requested repair list.
    s=z.pool().sp['na_pc'];on=[1.]+[0.]*(len(s['atoms'])-1)
    record('J07_PC_bad_echo_only',pc+'.v',edit=bad_echo)
    record('J08_PC_bad_echo_and_metal_v',pc+'.v',스핀=on,edit=bad_echo,fill=True)
    record('J09_PC_bad_echo_and_metal_m',pc+'.m',스핀=on,edit=bad_echo,fill=True)
    record('J10_PC_one_clean_state_change_v',pc+'.v',스핀=on,fill=True)
    record('J11_PC_SP_scf',pc+'.v',모드='scf',fill=True)
    # Parallel pre-existing valid supplemental jobs are available on both near candidates.
    with extras('broad'):
        p=z.pool();q=z.x(p,'na_pc__t2_c1')
        for lv in ('vf','v10','v65','m10','m65','fp','fm'):
            if p.row(q,lv) is None:z.give(p,q,lv)
        _,_,b=z.run()
        emit('J12_both_near_candidates_covered',pc=labels(b,'na_ec','na_pc'),gates=gates(b),data_added=sorted(f.name for f in z.ex.iterdir()))
        assert labels(b,'na_ec','na_pc')==labels(base,'na_ec','na_pc')
        record('J13_covered_m_wrong_echo_only',pc+'.m',edit=bad_echo)
        bad=record('J14_covered_m_wrong_echo_metal',pc+'.m',스핀=on,edit=bad_echo)
        assert ordered(labels(bad,'na_ec','na_pc')[1]) and not bad['못_읽은_잡']
        record('J15_covered_v_only_state_change',pc+'.v',스핀=on)
    _,_,end=z.run()
    assert gates(base)==gates(end) and labels(base,'na_ec','na_pc')==labels(end,'na_ec','na_pc')
    emit('J16_PC_control_restored',pc=labels(end,'na_ec','na_pc'),gates=gates(end))
if __name__=='__main__':
    with patch.dict(os.environ,{},clear=False), tempfile.TemporaryDirectory(prefix='single-') as d:
        os.environ.pop('FAKE_RED_LOG',None);os.environ.pop('FAKE_RED',None)
        z=All(d)
        with patch.object(F,'look',z.lookup):test(z)
