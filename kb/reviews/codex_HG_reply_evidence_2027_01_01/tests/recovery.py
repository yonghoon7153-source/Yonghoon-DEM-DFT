"""Synthetic input integrity, duplicates, orbital recovery, and pre-opening disclosure probes."""
from world import *
from push import bad_echo, drop_eps
def wrong_pos(t):
    tail='CARTESIAN COORDINATES (ANGSTROEM)\n'
    a,b=t.split(tail,1);assert b.count('Na')>0
    v,count=re.subn(r'(?m)^  Na +[-0-9.]+','  Na        18.000000',b,count=1)
    assert count==1
    return a+tail+v
def no_scf(t):
    return re.sub(r'(?m)^(FINAL SINGLE POINT ENERGY\s+[-\d.]+)',r'\1   (SCF not fully converged!)',t)
def indexes(t):
    lines=t.splitlines(keepends=True)
    i=next(i for i,k in enumerate(lines) if 'LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS' in k)+2
    assert 'Na' in lines[i] and ' C ' in lines[i+2]
    lines[i],lines[i+2]=lines[i+2],lines[i]
    return ''.join(lines)
def levels(p,n):return sorted(x['id']+'.'+k for x,k in p.need(p.sp[n]))
def run(z):
    m='na_ec';b=m+'__b1';t=m+'__t2_c1';n=b+'.v'
    p=z.pool();x=z.x(p,n)
    for i,edit in [('E01_SP_coordinates_different',wrong_pos),('E02_nonconvergence_note',no_scf)]:
        with z.change(n,edit=edit):
            a=summary(z,i)
            emit(i+'_used',accepted='v' in a['표'][m]['b'][0],bad=a['못_읽은_잡'])
    with z.change(n,edit=indexes,스핀=[1.]+[0.]*10):
        q=z.pool();r=q.row(x,'v');a=summary(z,'E03_spin_line_order',accepted=bool(r and r['ok']),read_metal_spin=r.get('금속_스핀') if r else None)
    with z.change(b+'.vf',스핀=[1.]+[0.]*10):
        p=z.pool();asked=levels(p,m)
        assert b+'.vr' in asked
        k=z.t/'chain'; z.give(p,x,'vr',k)
        name=b+'.vr_a'; pre=k/name
        runner=object.__new__(L.ListRunner);runner.work=str(k);runner.clean(name)
        def check(ident):
            p=z.pool([z.ex,k]);v=p.row(x,'vr')
            emit(ident,asked=asked,accepted=bool(v and v['ok']),full=p.full(x,'v') is not None,bad=p.bad,gbw=(pre/(name+'.gbw')).exists(),receipt=(pre/'receipt.json').exists(),remaining=levels(p,m))
        check('E04_parent_good')
        with z.change(name,스핀=[1.]+[0.]*10,edit=bad_echo) as w:
            runner.clean(name);(w/'receipt.json').unlink()
            check('E05_parent_wrong_spin_echo_no_receipt')
            a=summary(z,'E05_cli',extras=[z.ex,k])
        with z.change(name,E=F.look(name)['E']+.001):check('E06_parent_energy_mismatch')
    # Successful replacement that the program requests but ignores.
    with z.change(n,edit=bad_echo):
        p=z.pool(); asked=levels(p,m)
        k=z.t/'repl';z.give(p,x,'v',k)
        q=z.pool([z.ex,k])
        v=q.row(x,'v')
        emit('E07_requested_retry_ignored',primary_requested=n in asked,replacement_valid=q.E[-1].one(x,'v')['ok'],accepted=v is not None and v['ok'],readable_with_both=q.bad,still_asked=n in levels(q,m))
    # Two individually admissible exports of the same ID. Reverse only --extra order.
    k=z.t/'second';z.give(z.pool(),x,'m10',k,수준={'m10':-.60/EV})
    a=summary(z,'E08_primary_first',extras=[z.ex,k])
    a2=summary(z,'E09_second_first',extras=[k,z.ex])
    assert a['봉인']==a2['봉인'] and labels(a)[0]!=labels(a2)[0]
    emit('E10_swap',same_seals=a['봉인']==a2['봉인'],different_verdict=labels(a)!=labels(a2),two_inputs_identical=sha(k/(b+'.m10')/(b+'.m10.inp'))==sha(z.ex/(b+'.m10')/(b+'.m10.inp')))
    # A stale and inconsistent copy using state=failed, rc=0, no SHA.
    with z.change(n) as d:
        R.dump(str(d/'receipt.json'),{'state':'failed','rc':0,'code':'solvent','why':['failed recheck']})
        p=z.pool();v=p.row(x,'v')
        emit('E11_failed_receipt_no_hash',ok=bool(v and v['ok']),bad=p.bad,asked=levels(p,m))
    # Evidence failure of a lower geometry vs. genuine electronic rejection.
    with z.change('na_fec__nt1_c1.t',edit=bad_echo,스핀=[1.]+[0.]*10):
        p=z.pool();c=z.x(p,'na_fec__nt1_c1');r=p.row(c,'t')
        emit('E12_t_spin_and_echo',code=r.get('code') if r else None,bad=p.bad,why=r and r.get('why'),reask_geometry=p.need(p.sp['na_fec'])==['구조'])
    # Primary Z echoes the correct input but effective epsilon is inconsistent.
    nm='g0_fec__ze1.z'
    with z.change(nm,edit=lambda u:u.replace('20.4900','80.4000')):
        p=z.pool();x0=z.x(p,nm);row=p.row(x0,'z');a=M.analyse(p)
        emit('E13_SMD_effective_epsilon_changed',job_ok=row['ok'] if row else None,echoed_actual_epsilon=row and row.get('eps'),gates=gates(a))
    with z.change(t+'.fm',missing=True):
        target=z.t/'new_list'
        rc,txt,_=z.run(mode='need',build=target)
        jobs=L.check(str(target))[0]['jobs']
        emit('E14_before_opening',rc=rc,first_line=txt.splitlines()[0],pushed=[j['name'] for j in jobs if j['lev'] in M.PUSH])
    with z.change(b+'.vf',스핀=[1.]+[0.]*10):
        rc,txt,_=z.run(mode='need')
        emit('E15_before_opening',rc=rc,first_line=txt.splitlines()[0])
    with z.change(b+'.vf',수준={'vf':.08/EV}):
        rc,txt,_=z.run(mode='need')
        emit('E16_before_opening',rc=rc,first_line=txt.splitlines()[0])
    # Exercise only bookkeeping in the error printer with a marker, never invoke a subprocess.
    f=z.t/'mock_view'; k='d.m10'; out=f/k;out.mkdir(parents=True)
    safe_write(out/(k+'.out'),'SYNTHETIC\nFINAL SINGLE POINT ENERGY [SYNTHETIC_SENTINEL]\nFAIL\n')
    r=object.__new__(L.ListRunner);r.work=str(f);r.board=lambda **kw:None
    buf=io.StringIO()
    with redirect_stdout(buf):
        r.after(k,{'state':'failed'},{'ok':False,'why':['no epsilon'],'code':'solvent','state':None})
    emit('E17_failure_tail',marker_leaked='SYNTHETIC_SENTINEL' in buf.getvalue(),failure_buffer=[re.sub(r'^\[[^\]]+\]', '[clock]',s) for s in buf.getvalue().splitlines()])
    # Strict readout under a missing amendment decision, only the disposable test ledger changes.
    z.w.led(amend=None)
    try:L.approved();rejected=False
    except M.Refuse:rejected=True
    a=summary(z,'E18_amendment_missing_in_toy_ledger',runner_refused=rejected)
    z.w.led()
    # Simultaneous invalid evidence and state: which reason is used?
    with z.change(t+'.v',edit=bad_echo,스핀=[1.]+[0.]*10):
        p=z.pool();v=p.row(z.x(p,t),'v')
        emit('E19_bad_echo_and_state',status=v and v['code'],bad=p.bad,why=v and v['why'],reask_sp=(t+'.v') in levels(p,m))
    # TG: truncation of electronic identity in a retry and duplicate final normal.
    with z.change(t+'.v',edit=lambda s:s+s):
        p=z.pool();v=p.row(z.x(p,t),'v');emit('E20_two_complete_SP_runs',usable=v is not None,bad=p.bad)
    with z.change(t+'.v',edit=lambda s:s+'****ORCA TERMINATED NORMALLY****\n'):
        p=z.pool();v=p.row(z.x(p,t),'v');emit('E21_duplicate_termination_only',usable=v is not None,bad=p.bad)
    with z.change(b+'.v',스핀=[.2004,0.,.7996]+[0.]*8):
        p=z.pool();r=p.row(z.x(p,b),'v')
        emit('E22_rounded_before_spin_gate',accepted=bool(r and r['ok']),raw_mol=.7996,stored_mol=r and r['분자_스핀'])
    with z.change(b+'.vf',스핀=[1.]+[0.]*10):
        p=z.pool();q=z.t/'orb_change';x=z.x(p,b)
        z.give(p,x,'vr',q)
        v=q/(b+'.vr_a')/(b+'.vr_a.out');v.write_text(bad_echo(v.read_text('utf8')),encoding='utf8',newline='\n')
        p=z.pool([z.ex,q]); r=p.row(x,'vr')
        emit('E23_stale_parent_hash',parent_receipt_mismatch=readj(v.parent/'receipt.json')['out_sha256']!=sha(v),accepted=bool(r and r['ok']),remaining=levels(p,m))
if __name__=='__main__':
    with world() as z:run(z)
