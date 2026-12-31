"""Synthetic selection/geometry linkage cases. Coordinates are public starts standing in for fake final structures only."""
from probes import *
g=records()
C,Rk,W=g['C'],g['R'],g['W']
import zn_again as A
sets=C.sets()
mapping={v[0][8]:(k,v[0],v[1]) for k,v in sets.items()}
def rows():
    base={r["종"]:r for a in g['world'](g['CALM']) for r in a['species']}
    docs=[]
    for k in 'adef':
        h,sett,nn=mapping[k]
        rr=[]
        for n in nn:
            r=copy.deepcopy(base[n])
            if n=='zn_paa3rr_m':r.update(g['wid'](.07))
            if r['답']:r['답']['잡']='fq'
            rr.append(r)
        docs.append({'schema':'zn_funnel_read/v1','seal_sha256':h,'species':rr})
    return docs
with patch.object(C,'water',return_value=W),tempfile.TemporaryDirectory() as tmp:
    docs=rows()
    n='zn_paa3rr_m'
    assert Rk.C is C
    low=next(r for r in docs[2]['species'] if r['종']==n)
    low['답']['G']-=.001/C.EV
    chosen=C.merge(docs,sets)[0][n]
    assert chosen['봉인']==mapping['e'][0] and chosen['이름표']=='A1'
    assert C.read(docs)['말'].startswith(Rk.FIXED)
    loc=Path(tmp);p=loc/(n+'.xyz')
    def simulate(k,phase,consumer):
        q=R/'db/inputs'/mapping[k][1]/'starts'/(n+'__A1.xyz')
        p.write_bytes(q.read_bytes())
        put(loc/'INDEX.json',{'종':{n:{'세트':mapping[k][1],'잡':n+'__A1_'+phase,'파일_sha256':sha(p),'파일':p.name,'용매':'smd','전하':1,'출력_sha256':'a'*64}}})
        assert Rk.B.shape(Rk.P.read_xyz(str(p)))==Rk.parse(n)['main']
        a=consumer(tmp,docs)(n)
        return {'accepts':a[1]['G']==chosen['G'],'supplied_digest':sha(p)}
    # Each tool changes common module-level functions when imported. Finish rank first.
    pairs=[('e','opt'),('a','opt'),('e','po')]
    rr=[simulate(k,p0,Rk.received) for k,p0 in pairs]
    import zn_iodine as I
    ii=[simulate(k,p0,I.kept) for k,p0 in pairs]
    ok,diff,other=[dict(rank_accepts=a['accepts'],iodine_accepts=b['accepts'],supplied_digest=a['supplied_digest']) for a,b in zip(rr,ii,strict=True)]
    assert diff['supplied_digest']!=ok['supplied_digest']
    log('B01_valid_e',ok,ok['rank_accepts'] and ok['iodine_accepts'])
    log('B02_stale_a_vs_e_same_tag',diff,diff['rank_accepts'] and diff['iodine_accepts'])
    log('B03_wrong_phase_same_tag',other,other['rank_accepts'] and other['iodine_accepts'])
    put(loc/'INDEX.json',{'종':{n:{'없음':'stale missing record'}}})
    gone=I.kept(tmp,docs)(n)
    log('B04_stale_absent_despite_selected_record',gone,gone=='stale missing record')
    d=docs[3];q=d['species'][0]
    q['단일점_최저의_xTB_순위']={'A':24,'B':19}
    d['점수의_확인']={q['종']:A.told(q)}
    warning=d['점수의_확인'][q['종']]['말']
    obj=C.read(docs)
    obs={'producer_warning':warning,'visible':warning in '\n'.join(C.show(obj)),'in_json':warning in json.dumps(obj,ensure_ascii=False)}
    log('B05_score_flag_not_carried_in_chain',obs,not obs['visible'] and not obs['in_json'] and '남아' in warning)
    print('Source check',len(out))
    put(D/'out/selection.json',{'synthetic_and_standins_only':True,'checks':len(out),'data':out})
