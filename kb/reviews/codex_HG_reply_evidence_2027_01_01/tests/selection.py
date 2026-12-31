"""Counterfactual controls for final-basis selection, lambda binding and reporting."""
from hg_common import *
def run():
    with tempfile.TemporaryDirectory(prefix='bind-') as d:
        s=M.Pool(input_only(d)).sp
    cc=['na_ec','na_emc','na_fec']
    ns=[n for n,m in s.items() if m['cation'] and m['carbonyl'] and m['core']]
    tabs={n:M.fake_table(E1=.21*i,B={k:.12+.05*j for j,k in enumerate(s[n]['bonds'])},lam=.8,cat=s[n]['cation'],name=n) for i,n in enumerate(ns)}
    for n,e in [('li_ec',0.),('li_fec',.10)]:
        tabs[n]=M.fake_table(E1=e,B={k:.12+.05*j for j,k in enumerate(s[n]['bonds'])},name=n,cat='Li',lam=.8)
    # Distinct b minima, both lambdas are available. Keep the same declared lambda probe method (v).
    tf=tabs['li_fec'];b=tf['b'][0];b['lam']=1.60/EV
    second={**b,'id':'li_fec__b2','lam':.80/EV}
    for lv in ['v','v10','v65','vf']:second[lv]-=.01/EV
    for lv in ['m','m10','m65','mf']:second[lv]+=.01/EV
    tf['b'].append(second)
    A=M.verdicts(s,tabs,synthZ());Li=A['종']['li_fec'];Ec=A['종']['li_ec']
    assert gates(A)==[True]*4
    def local(f):
        p=M.lowest(tf['p'],f);b=M.lowest(tf['b'],f)
        return {**Li,'λ_안':(b['lam']-p['v'])*EV}
    def sign(n,f):
        return M.score(n,f+' 30',.5,1.) > M.score(Ec,f+' 30',.5,1.)
    actual={f:sign(Li,f) for f in M.FUN};local_sign={f:sign(local(f),f) for f in M.FUN}
    emit('I01_G3_lambda',active_b={f:Li['구조'][f]['b'] for f in M.FUN},assigned=[Li['λ_안']]*2,available=[local(f)['λ_안'] for f in M.FUN],reader_sign=actual,same_probe_on_selected_geometry=local_sign,gates=gates(A),na=na_counts(A))
    assert actual=={'v':True,'m':True} and local_sign=={'v':True,'m':False}
    # An M-only shift in [b-p] erases a sign. Compare exactly the same two tables.
    sp=s['na_ec'];a=M.fake_table(E1=.22);b=M.fake_table(E1=0.)
    a['b'][0]['mf']+=.24/EV
    x=M.numbers(sp,a);y=M.numbers(sp,b)
    j=pair(x,y)[E]
    corrected=deepcopy(x)
    for eps in M.EPS:corrected['E1']['m '+eps]-=.24
    u=pair(corrected,y)[E]
    emit('I02_M_only',full_selected=x['온전한_기저'],reader=j[OK],if_constant_full_shift_included=u[OK],signs_change_at_eps30=(x['E1']['m 30']>y['E1']['m 30'] and corrected['E1']['m 30']<y['E1']['m 30']))
    assert ordered(j[OK]) and not ordered(u[OK])
    # Case in which only one rate's mixed cell is above the threshold.
    a=M.numbers(sp,M.fake_table(E1=.30,lam=1.,B={'c1':.05,'e1':.56}))
    b=M.numbers(sp,M.fake_table(E1=0.,lam=1.,B={'c1':.05,'e1':.56}))
    ms={str(r):sum(M.score(a,f+' 30',1.,r)-M.score(b,f+' 30',.5,r) for f in M.FUN)/2 for r in (1.,.01)}
    emit('I03_fix_rate_before_opening',mixed_means=ms,reported=pair(a,b)[U][OK])
    assert ms['1.0']<.15<ms['0.01']
    # Sign of E1 exists without a TS. This quantifies the current joint block, not a new permission.
    T=M.fake_table(E1=.3,B={});n=M.numbers(sp,T)
    emit('I04_E1_no_TS',complete_E1=all(g is not None for g in n['E1'].values()),miss=n['모자람'],pair=current(pair(n,b)))
    # Reportability of product energy when generic missingness is separated from full-basis switch.
    T=M.fake_table(); T.pop('o:c1');n=M.numbers(sp,T)
    emit('I05_absent_o_group',empty=n['끊긴_뒤'],miss=n['모자람'],pair=current(pair(n,b)))
    # Missingness tracked only by rule item, not "bad" list.
    T=M.fake_table(wide=.08);del T['o:c1'][0]['mf'];del T['o:c1'][0]['vf']
    n=M.numbers(sp,T);emit('I06_full_o_no_points',empty=n['끊긴_뒤'],miss=n['모자람'],pair=current(pair(n,b)))
    # Salts are explicitly kept outside carbonate pairs. No effect on Na gating.
    assert not any('pf6' in i for i in A['짝'])
if __name__=='__main__':run()
