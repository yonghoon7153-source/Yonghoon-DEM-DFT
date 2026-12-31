"""Offline independent selection and comparison. Does not load the audited modules.
Accepted inputs: private parsed five-set facts from read_five, or compact per-job geometric
descriptors and parsed scalars in evidence/out/jobs.json.xz. No external executable is called.
"""
from pathlib import Path
from math import dist, acos, degrees, sqrt, log, isfinite
from collections import Counter,defaultdict
import itertools,sys,hashlib,lzma,json,argparse
from read_five import COMMIT, SETS, EV, REF, save, load
def compress(raw):
    assert raw['source']==COMMIT
    for a in raw['facts']:
        for name,v in a['jobs'].items():
            if 'xyz' not in v: continue
            sy,p=v.pop('xyz'); sy0,p0=v.pop('initial');assert sy0==sy
            v.update(desc(sy,p,p0,a['spec']['kind'],a['set']==SETS[-1]))
    return raw
def desc(S,p,p0,kind,is3):
    # Geometric screening independent of the project's structure labels.
    limits={'HO':1.25,'CH':1.30,'CO':1.70,'CC':1.75,'CF':1.60}
    if is3: limits['OS']=1.75
    ids=lambda sym:[i for i,e in enumerate(S) if e in sym]
    pairs=lambda ix:itertools.combinations(ix,2)
    def edge(q): return {(a,b) for a,b in pairs(range(len(S))) if dist(q[a],q[b])<limits.get(''.join(sorted((S[a],S[b]))),0)}
    edges=edge(p); valid=edges==edge(p0)
    nb=lambda i:{b if i==a else a for a,b in edges if i in (a,b)}
    dd=lambda i,j:dist(p[i],p[j])
    close=any(dd(i,j)<2.20 and j not in nb(i) and not nb(i)&nb(j) for i,j in pairs(ids('CO')))
    lab='free'; bridge=[]
    if 'I' in S:
        iod=ids('I')
        if len(iod)==3 and len(S)>3:
            frag=[i for i,e in enumerate(S) if e!='I']
            lab='i3' if sorted(dd(i,j) for i,j in pairs(iod))[1]<=3.4 and min(dd(i,j) for i in iod for j in frag)<=5 else 'out'
        else: lab='ref'
    if 'Zn' in S:
        z=S.index('Zn');bound={i for i in ids('O') if any(S[j] in ['C','S'] for j in nb(i))}
        solvent=set(ids('O'))-bound
        near={j for j in ids('O') if dd(j,z)<2.60}
        nw,no,nl=len(near&solvent),len(solvent-near),len(near&bound)
        if is3: lab=f'w{nw}o{no}_'+(f'O{nl}' if nl else '-')
        else: lab=f'cn{len(near)}_l{nl}'
        for o in near&solvent:
            for h in nb(o)&set(ids('H')):
                for b in bound:
                    if dd(h,b)>2.5: continue
                    cos=(dd(o,h)**2+dd(h,b)**2-dd(o,b)**2)/(2*dd(o,h)*dd(h,b))
                    bridge.append(degrees(acos(min(1.,max(-1.,cos)))))
    if not valid or close:lab='invalid'
    fingerprint=sorted(dd(i,j) for i,j in pairs([i for i,e in enumerate(S) if e!='H']))
    return dict(label=lab,bridge=max(bridge,default=0),fp=fingerprint)
def analyze(a):
    spec=a['spec'];n=spec['name'];data=a['jobs']
    row=lambda tag,k:data[tag+'_'+k]
    def val(tag,stage):
        r=row(tag,stage)
        assert r['state']=='done' and r['normal']
        return r['E']
    src=dict(n=n,run=a['set'],seal=a['seal'],size=spec['K'])
    if spec['mode']=='ref':
        return dict(src,pick={'tag':'R1','stage':'opt','G':None,'E':val('R1','opt')},width=None,choices=[],ties=[],miss=0,score={},counts=None,bridge={})
    # Normalize aliases within and across groups. Rebuild the two paths from SP energies and xTB ranks.
    rank={b:{} for b in 'AB'}
    for item in spec['tags']:rank[item['batch']].setdefault(item['same_as'] or item['tag'],item['rank'])
    def sp(x):return val(x,'sp')
    def opt(x):return val(x,'opt')
    valid=lambda x,k:row(x,k)['label']==spec['main'] and row(x,k)['state']=='done'
    missing=lambda group:(min(sp(x) for b in group for x,k in rank[b].items() if k<=12)-min(sp(x) for b in group for x in rank[b]))*EV
    pool={};idx={}
    for g in 'AB':
        raw=sorted(rank[g],key=lambda x:rank[g][x]);eorder=sorted(raw,key=sp)[:4]
        idx[g]=rank[g][eorder[0]]
        reduced=[]
        for x in eorder:
            if (sp(x)-sp(eorder[0]))*EV>0.15 and sum(valid(y,'opt') for y in reduced)>=2:break
            reduced.append(x)
        pool[g,'energy']=reduced
        pool[g,'rank']=raw[:4]
    order=list(dict.fromkeys(itertools.chain.from_iterable(pool.values())))
    assert set(order)=={x[:-4] for x in data if x.endswith('_opt')},(n,'opt')
    # Collapse same-geometry optima on both energy and sorted heavy-atom distance vector.
    def twin(u,v):
        if abs(opt(u)-opt(v))>1.e-4:return False
        x,y=[row(t,'opt')['fp'] for t in (u,v)]
        return len(x)==len(y) and all(abs(i-j)<=.10 for i,j in zip(x,y))
    canon={};unique=[]
    for x in order:
        if valid(x,'opt'):
            rep=next((y for y in unique if twin(y,x)),x)
            canon[x]=rep
            if x==rep:unique.append(x)
    fq={}; min_by_group={'A':{},'B':{}}
    def lookup(x):
        if x not in fq:
            step,geo='fq','opt'
            if row(x,step)['min_freq']< -20:
                step,geo='pf','po'
                assert valid(x,geo),(n,x)
            if row(x,step)['min_freq']< -20: return None
            fq[x]=dict(tag=x,stage=step,E=val(x,step),G=row(x,step)['G'],bridge=row(x,geo)['bridge'],structure=row(x,geo)['sha256_xyz'])
        return fq[x]
    for (g,mode),ts in pool.items():
        line=sorted(dict.fromkeys(canon[x] for x in ts if x in canon),key=opt)
        for i,x in enumerate(line):
            if mode=='energy' and min_by_group[g].get(mode) and (i>=2 or (opt(x)-opt(line[0]))*EV>0.05): break
            if lookup(x):min_by_group[g].setdefault(mode,[]).append(x)
    assert set(fq)=={x[:-3] for x in data if x.endswith('_fq')},(n,'fq')
    bridge={}
    key=lambda t:(fq[t]['G'],fq[t]['E'],t)
    elig=set(fq)
    if n.endswith('_w6x'):
        elig={x for x,r in fq.items() if r['bridge']>130}
        strict={x for x,r in fq.items() if r['bridge']>150}
        bridge=dict(all=len(fq),n130=len(elig),n150=len(strict),at130=min(elig,key=key),at150=min(strict,key=key) if strict else None)
    best=fq[min(elig,key=key)]
    variants=[fq[x] for x in sorted(elig,key=key) if fq[x]['G']-best['G']<=1.e-6]
    by={g:{m:min(set(ids)&elig,key=key) for m,ids in modes.items() if set(ids)&elig} for g,modes in min_by_group.items()}
    width=abs(min(fq[x]['G'] for x in by['A'].values())-min(fq[x]['G'] for x in by['B'].values()))*EV
    q={x for row_ in by.values() for x in row_.values()}
    extras={k:val(best['tag'],k) for k in spec.get('extra',[])}
    return dict(src,pick=best,width=width,per_group=by,choices=[fq[x] for x in sorted(q)],ties=variants,
                miss=missing('AB'),miss_A=missing('A'),miss_B=missing('B'),score=idx,
                counts=[len(order),len(canon)],bridge=bridge,checks=extras)

def delta_table(rows):
    db=defaultdict(list)
    for r in rows: db[r['n']].append(r)
    picks={}; choices={}; marks=[]; widths={}
    for n,rs in db.items():
        if n=='i3':
            r=rs[0]
        else:r=min(rs,key=lambda y:(y['pick']['G'],y['pick']['E'],y['run'],y['pick']['tag']))
        w=max(rs,key=lambda y:y['size'])
        if w['miss']>.05 or (w['run']==SETS[3] and max(w['score'].values())>12):marks.append(n)
        widths[n]=[w['run'],w['width']]
        picks[n]=dict(r['pick'],run=r['run'],seal=r['seal'])
        choices[n]=w['choices']+[picks[n]]
    sts=['h','m']
    def diffs(s,x):
        # Exact cancellation of water, hydrated zinc and isolated I3 between lengths.
        l2,l3,z2,z3,i2,i3=x
        zinc=EV*((z3['G']-l3['G'])-(z2['G']-l2['G']))
        iod=EV*((i3['E']-l3['E'])-(i2['E']-l2['E']))
        return zinc,iod
    main={};rows2={}
    for s in sts:
        keys=[prefix+frag+'_'+s for prefix in ['','zn_','i3_'] for frag in ('paa2r','paa3rr')]
        main[s]=diffs(s,[picks[n] for n in keys])
        rows2[s]=list(set(diffs(s,q) for q in itertools.product(*(choices[n] for n in keys))))
    def vec(a,b):return (a[0],b[0],b[0]-a[0],a[1],b[1])
    out=vec(*[main[s] for s in sts])
    low=[float('inf')]*5;high=[float('-inf')]*5;settle=set();over=[]
    for h,m in itertools.product(*[rows2[s] for s in sts]):
        tup=vec(h,m)
        settle.add(max(map(abs,tup))<=.05)
        low=[min(a,b) for a,b in zip(low,tup)];high=[max(a,b) for a,b in zip(high,tup)]
    for i,q in enumerate(out):
        if abs(q)>.05:over.append(i+1)
    return dict(delta=out,range=list(zip(low,high)),over_1based=over,action='add 4' if over else 'use 3',vary=len(settle)>1,
                flags=sorted(marks),selected=picks,width_set=widths)
def sulfate(rows):
    reg={r['n']:r for r in rows}
    one,two=reg['so4_w5_out1'],reg['so4_w6x']
    dg=(one['pick']['G']-two['pick']['G'])*EV
    w1,w2=one['width'],two['width']
    wid=max(w1,w2,sqrt(w1*w1+w2*w2))
    raman=-8.617333262145e-5*298.15*log(44/56); ref=.0062
    deviation=dg-ref
    return dict(dG=dg,W=wid,reg_reference=ref,raman_unrounded=raman,d=deviation,abs_d_minus_W=abs(deviation)-wid,
                match='fits' if abs(deviation)+wid<=.1 else 'disagrees' if abs(deviation)-wid>.1 else 'hold',
                selected={k:t['pick'] for k,t in reg.items()},widths={k:t['width'] for k,t in reg.items()},
                bridges={k:t['bridge'] for k,t in reg.items() if t['bridge']},checks={k:t['checks'] for k,t in reg.items()})
def evaluate(x):
    assert x['source']==COMMIT
    rows=[analyze(a) for a in x['facts']]
    return dict(chain=delta_table([r for r in rows if r['run']!=SETS[-1]]),sulfate=sulfate([r for r in rows if r['run']==SETS[-1]]),audit=x['audit'],per_set=rows)
def contrast(report,base):
    # Only after the independent calculation, compare with the two published JSONs.
    s,t=base['chain'],base['sulfate']; a,b=report['chain'],report['sulfate']
    counts=Counter();errors={}
    def check(k,x,y,cat='numbers'):
        if isinstance(x,(float,int)) and not isinstance(x,bool) and isinstance(y,(float,int)):
            if abs(x-y)>2.e-9: errors[k]=[x,y]
        elif x!=y: errors[k]=[x,y]
        counts[cat]+=1
    for name in ['delta','range','flags','vary','action']:
        actual=a[name];want=s[name]
        if name in ['delta','range']:
            for j,row in enumerate(actual):
                if name=='delta':check(f'delta{j}',row,want[j])
                else:
                    for i,u in enumerate(row):check(f'range{j}_{i}',u,want[j][i])
        else:check(name,actual,want,'chain conclusions')
    for k,d in a['selected'].items():
        for i,v in s['selected'][k].items():check('2/'+k+'/'+i,d[i],v,'19 selections, 6 attributes')
    for k,d in a['width_set'].items():
        if k=='i3':continue
        check('width/'+k,d[1],s['widths'][k],'chain widths')
        if k in s['repeats']:check('pool/'+k,d[0],s['repeats'][k],'repeat sources')
    for n,v in s['i3_values'].items():
        ref=a['selected']
        check('I3_'+n,(ref['i3_'+n]['E']-ref[n]['E']-ref['i3']['E'])*EV,v,'I3 row values')
    for n,cs in s['census'].items():
        keep=[r['counts'] for r in report['per_set'] if r['n']==n]
        check('counts'+n,[sum(t) for t in zip(*keep)],cs,'I3 tallies, seen and retained')
    for k,d in b['selected'].items():
        for i,v in t['selected'][k].items():check('3a/'+k+'/'+i,d[i],v,'9 selections, 4 attributes')
        check('s_width/'+k,b['widths'][k],t['widths'][k],'3a widths')
        for i,v in b['checks'][k].items():check('extra/'+k+'/'+i,v,t['checks'][k][i],'3a hy/rz')
    for k in ['dG','W','d','match']:check('sulfate/'+k,b[k],t[k],'sulfate check')
    for k,c in b['bridges'].items():check('bridge/'+k,[c['all'],c['n130'],c['n150'],c['at130']==c['at150']],t['bridges'][k],'bridge counts + selection stability')
    return dict(comparisons=dict(counts),mismatches=errors)
def published(a,b):
    fields=lambda x:{'E':x['E'],'G':x['G'],'stage':x['잡'],'tag':x['이름표']}
    chain=dict(selected={k:dict(fields(v),run=v['고른_세트'],seal=v['봉인']) for k,v in a['고른_구조'].items()},
               widths={},i3_values={},repeats={k:v['폭의_세트'] for k,v in a['두_배로_늘린_종'].items()},
               flags=sorted(next(iter(a['표지'].values()))),delta=list(a['변화_2→3_eV'].values()),range=list(a['고르기']['다섯_수의_범위_eV'].values()),
               vary=a['고르기']['말']=='고르기에 민감하다',action='add 4' if a['말'].startswith('사슬 4 를 더한다') else a['말'],
               census={k:[v['본_것'],v['남은_것']] for k,v in a['센_수'].items()})
    for i,w in enumerate(['paa1','paa2r','paa3rr'],1):
        for st,mode in [('h','–COOH'),('m','–COO⁻')]:
            row=a['표_eV'][f'사슬 {i} {mode}'];name=w+'_'+st
            chain['i3_values'][name]=row['I3_결합_E']
            for label,p in [('토막',''),('Zn','zn_'),('I3','i3_')]:chain['widths'][p+name]=row['폭'][label]
    val=b['황산_이온']
    su=dict(selected={r['종']:fields(r['답']) for r in b['종']},widths={r['종']:b['값_Eh'][r['종']]['폭'] for r in b['종']},
            checks={r['종']:{k:t['E'] for k,t in r['덧잡'].items()} for r in b['종']},
            bridges={n:[v['본_것'],v['수소_결합이_있는_것'],v['더_곧은_각의_남은_것'],v['더_곧은_각에서도_같은_답']] for n,v in b['물을_사이에_둔_쌍'].items()},
            dG=b['표'][0]['G'],W=val['W_eV'],d=val['d_eV'],match='disagrees' if val['말']=='어긋난다' else val['말'])
    return dict(chain=chain,sulfate=su)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--facts',type=Path,help='optional parsed result of read_five.py; no file needed for offline replay')
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--reported',type=Path,help='directory containing two archived open records, optional')
    a=ap.parse_args(); z=Path(__file__).resolve().parents[1]/'out'
    x=compress(load(a.facts)) if a.facts else json.loads(lzma.decompress((z/'jobs.json.xz').read_bytes()))
    report=evaluate(x)
    ref=published(*(load(a.reported/Path(r).name) for r in REF)) if a.reported else load(z/'reported.json')
    report['check']=contrast(report,ref);save(a.out,report)
    print(json.dumps(report['check'],ensure_ascii=False))
    if report['check']['mismatches']:raise SystemExit(1)
if __name__=='__main__':main()
