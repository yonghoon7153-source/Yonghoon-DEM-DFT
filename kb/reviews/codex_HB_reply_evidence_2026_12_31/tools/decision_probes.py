"""HB. Offline, synthetic counterexamples using the pinned decision code. No solver, no potential.
All values called targets below are fabricated controls, never estimates for any metal."""
from pathlib import Path
import sys,os,json,copy,tempfile,contextlib,gzip,shutil,math
from unittest.mock import patch
import numpy as np
BASE=Path(__file__).resolve().parents[1]
ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else BASE/'snapshot'
raw=ROOT/'db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901'
inp=ROOT/'db/inputs/cascade_metal_site_2026_12_29'
sys.path.insert(0,str(ROOT/'tools/doping'))
import metal_site as m
results={'scope':'All metal data SYNTHETIC. Real undoped archived records only. No potential or QE calls.'}
# force temporary files into the review area
tempfile.tempdir=str(BASE.parent)
orig=os.path.relpath
def paths():
    return patch.object(m.os.path,'relpath',lambda *a,**kw: orig(*a,**kw).replace(chr(92),'/')) if os.name=='nt' else contextlib.nullcontext()
def ss(x):return json.loads(json.dumps(m.plain(x),ensure_ascii=False))
def make_virt(folder):
    with paths():
        m.unpack(str(raw),str(inp),str(folder))
        r,inputs=m.recheck(str(folder))
        check=ss(m.read_out(r,inputs))
        ref=json.loads((ROOT/'db/properties/cascade_metal_site_gauge_reading_2026_12_30.json').read_text(encoding='utf-8'))
        results['replay']=dict(exact_json=check==ref,net_tasks=[len(r.dft),len(r.uma)],state=check['state'])
        assert check==ref
    assert r.rules['gens']==8 and r.rules['hop_moves']==30
    r.rules['allow']=r.rules['allow']+['gauge']
    assert m.next_step(r)[::2]==('UMA','A')
    w=m._World(inputs)
    # Project selftest fixture only. No metal-related physical observation.
    for i in range(500):
        k,a,s=m.next_step(r)
        if s!='A' or k=='STOP':break
        if k=='UMA':
            for t in a:r.uma[t]=w.uma(r,t)
        elif k=='DFT':r.dft[a]=w.dft(r,a)
        else:raise ValueError(k)
    assert m.ready(r,'Zn') and m.ready(r,'Ge'), (k,a,s)
    return r,inputs
def offset(r,targets):
    # Per formula unit references from undoped data; choose fabricated metal D' at 823 K.
    ds={}
    for metal,target in targets.items():
        p=m.metal(r,metal)['at'][823]
        ds[metal+'_P']=target-(p['D_star'][0]-p['arr'][0])
    s=m._quick(r,**ds)
    s.cost=copy.deepcopy(r.cost)
    return s
def analyze(r,inputs):
    o=m.read_out(r,inputs)
    summary={'next':o['state'],'control_alarm':o.get('controls'),'Z_G':{}}
    for metal in ('Zn','Ge'):
        y=o['metals'][metal]
        summary['Z_G'][metal]={'line':y['line'],'hold':y['hold'],'sites_left':{c:v['left'] for c,v in y['structures'].items()},'Dprime_excluding_arrangement':{t:a['D_star'][0]-a['arr'][0] for t,a in y['at'].items()},'line_by_endpoint':y['line_by_end'],'W':y['W']}
    summary['paired_contrast']={t:summary['Z_G']['Zn']['Dprime_excluding_arrangement'][t]-summary['Z_G']['Ge']['Dprime_excluding_arrangement'][t]+m.COUNT_PAIR[t] for t in (723,823)}
    return ss(summary)
def test_controls():
    with tempfile.TemporaryDirectory() as td:
        r,inputs=make_virt(Path(td))
    out=results['synthetic_stage_A']={}
    for name,targets in [('clean_pair',{'Zn':1.4,'Ge':-1.6}),('both_line3',{'Zn':.45,'Ge':-.45}),('fails_distance',{'Zn':.42,'Ge':-.42}),('Zn_wrong',{'Zn':-1.6,'Ge':-3.1}),('Ge_wrong',{'Zn':3,'Ge':1.3})]:
        s=offset(r,targets)
        out[name]=analyze(s,inputs)
    assert out['clean_pair']['next']['stage']=='B'
    assert all(out[k]['next']['kind']=='STOP' for k in ['fails_distance','Zn_wrong','Ge_wrong'])
    assert [row['line'] for row in out['both_line3']['Z_G'].values()]==[3,3] and out['both_line3']['next']['stage']=='B'
    # Same synthetic A with P-site Zn displaced from 4b. Update the dense-mesh echo too.
    s=copy.deepcopy(offset(r,{'Zn':1.4,'Ge':-1.6}))
    for j in ('Zn_P/x0','Zn_P/kd','Zn_P/x1'):
        if j in s.dft:
            f=s.dft[j]
            f['pos']=copy.deepcopy(f['pos'])
            xyz=np.asarray(f['pos'][f['sym'].index('Zn')])
            f['pos'][f['sym'].index('Zn')]=(xyz+[1.25,0.,0.]).tolist()
    out['P_site_loss']=analyze(s,inputs)
    assert out['P_site_loss']['Z_G']['Zn']['line'] is None and out['P_site_loss']['Z_G']['Zn']['sites_left']['Zn_P'] and out['P_site_loss']['next']['stage']=='B'
    # Absolute tolerance for the difference exactly at threshold (arithmetic diagnostic).
    def toy(dz,dg):
        fake=[]
        for name,dt in (('Zn',dz),('Ge',dg)):
            fake.append(dict(metal=name,line=3,hold='',at={t:dict(D_star=[dt+m.COUNT[m.Q[name]][t][0]],arr=m.COUNT[m.Q[name]][t]) for t in (723,823)}))
        return m.controls(*fake)
    results['equal_threshold_roundoff']=[dict(zn=a,ge=b,blocked=bool(toy(a,b))) for a,b in [(.44,-.44),(.33,-.55),(.55,-.33),(.41,-.47),(.28,-.60),(.5,-.38)]]
    # Deliberately trigger the registered dense mesh switch: previously quoted W/eps are conditional.
    s=copy.deepcopy(offset(r,{'Zn':1.4,'Ge':-1.6}))
    s.dft['Zn_P/kd']['E']+=.021
    d=m.read_out(s,inputs)
    results['dense_trigger']=ss(dict(dense=d['dense_k'],Zn_W=d['metals']['Zn']['W'],eps=d['gauge']['eps_host'],state=d['state']))
    assert d['dense_k'] and d['metals']['Zn']['W']<.422
    # A failed EOS consistency test stops scheduling but what language is emitted?
    s=copy.deepcopy(offset(r,{'Zn':2.3,'Ge':-1.6}))
    s.final('Zn_P')['P']=2.2
    t=m._World(inputs,res={'Zn_P':.05})
    s.dft['Zn_P/w0']=t.dft(s,'Zn_P/w0')
    d=m.read_out(s,inputs)
    results['failed_EOS']=ss(dict(state=d['state'],Zn_line=d['metals']['Zn']['line'],Zn_checks=d['metals']['Zn']['checks']['stop'],controls=d['controls'],text=d['metals']['Zn']['text']))
    assert d['state']['kind']=='STOP'
    # Follow a positive pair one stage farther using fabricated records exclusively.
    s=copy.deepcopy(offset(r,{'Zn':1.4,'Ge':-1.6}))
    w=m._World(inputs,freq={'Al_P':6.5})
    for i in range(500):
        k,a,st=m.next_step(s)
        if k=='STOP' or st!='B':break
        if k=='UMA':
            for t in a:s.uma[t]=w.uma(s,t)
        elif k=='DFT':s.dft[a]=w.dft(s,a)
        else:break
    assert all(m.ready(s,y) for y in ['Al','La'])
    b=offset(s,{'Al':.16,'La':-.02})
    d=m.read_out(b,inputs)
    results['opposite_orders']=ss(dict(order=d['trivalent_order'],ties=d['trivalent_ties'],state=d['state']))
    b=offset(s,{'Al':-1.7,'La':1.4})
    f=b.final('Al_P')
    f['pos']=copy.deepcopy(f['pos'])
    f['pos'][f['sym'].index('Al')][0]+=1.25
    d=m.read_out(b,inputs)
    results['trivalent_site_loss']=ss(dict(order=d['trivalent_order'],ties=d['trivalent_ties'],Al_line=d['metals']['Al']['line'],state=d['state']))
    assert d['metals']['Al']['line'] is None
def test_malformed():
    out=results['archive_contract']={}
    try:
        m.check_sums(str(raw))
        results['native_path_validation']='pass'
    except m.Stop as exc:
        results['native_path_validation']=str(exc)
    with tempfile.TemporaryDirectory() as tmp,paths():
        tmp=Path(tmp)
        for name in ['unchanged','missing_mode','missing_q','wrong_reps','wrong_hop','extra_task','missing_mode_stale_sha']:
            path=tmp/name
            shutil.copytree(raw,path)
            src=path/'uma.jsonl.gz'
            rows=[json.loads(l) for l in gzip.decompress(src.read_bytes()).decode().splitlines()]
            t={x['task']:x for x in rows}
            f=t['host/v0']['freq_THz']
            if name.startswith('missing_mode'):f[1].pop(0)
            if name=='missing_q':f.pop()
            if name=='wrong_reps':t['host/v0']['reps']=[1,1,1]
            if name=='wrong_hop':t['host/h000']['moves']=1
            if name=='extra_task':rows.append(dict(t['host/v0'],task='host/v9'))
            if name!='unchanged':
                src.write_bytes(gzip.compress((''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows)).encode(),mtime=0))
                if name!='missing_mode_stale_sha':m.write_sums(str(path))
            try:
                o=m.read_raw(str(inp),str(path))
                g=o['gauge']
                out[name]=dict(accepted_at_gauge_stop=o['state']['what'][0][0]=='gauge',stop=g['stop'],eps823=g['eps_host'][823]['lo'],W=m.W_REST+g['add_W'])
            except m.Stop as exc:out[name]={'rejected':str(exc)}
        assert 'rejected' in out['extra_task'] and 'rejected' in out['missing_mode_stale_sha']
        assert out['missing_mode']['accepted_at_gauge_stop'] and abs(out['missing_mode']['W']-out['unchanged']['W'])>1e-4
if __name__=='__main__':
    test_controls()
    test_malformed()
    print(json.dumps(results,ensure_ascii=False,indent=2,allow_nan=False))
