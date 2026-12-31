"""HB independent re-read. No imports of any repository scripts. Python+NumPy.
Run on the archived reference stage only. Values of D' below are cuts, never measured metals."""
import gzip, re, json, math, sys, hashlib, itertools
from pathlib import Path
from collections import Counter
import numpy as np
BASE=Path(__file__).resolve().parents[1]
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else BASE/'snapshot'
archive=root/'db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901'
inputs=root/'db/inputs/cascade_metal_site_2026_12_29'
truth=root/'db/properties/cascade_metal_site_gauge_reading_2026_12_30.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def strict(s):return json.loads(s,parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)))
def manifest(d):
    a=[row.split('  ',1) for row in (d/'SHA256SUMS').read_text('utf-8').splitlines() if row]
    exp={k:h for h,k in a}
    obs={p.relative_to(d).as_posix():sha(p) for p in d.rglob('*') if p.is_file() and p.name!='SHA256SUMS'}
    assert len(a)==len(exp) and obs==exp
    return dict(files=len(obs),sha256sums=sha(d/'SHA256SUMS'))
def read(p):return gzip.decompress(p.read_bytes()).decode('utf8')
def table(name,col):
    rows=list(map(strict,read(archive/(name+'.jsonl.gz')).splitlines()))
    out={r[col]:r for r in rows}
    assert len(rows)==len(out)
    return out
ans={'raw':manifest(archive),'inputs':manifest(inputs)}
rules=strict((inputs/'rules.json').read_text('utf-8'))
runmeta=strict((archive/'run.json').read_text('utf-8'))
def strsha(s):return hashlib.sha256(s.encode()).hexdigest()
# run.json pins initial allow=[]; rules.json subsequently received exactly two explicit overrides.
initial_rules=json.dumps(dict(rules,allow=[]),ensure_ascii=False,indent=1)+'\n'
initial_sums=(inputs/'SHA256SUMS').read_text('utf8').replace(sha(inputs/'rules.json'),strsha(initial_rules))
assert runmeta['inp']==strsha(initial_sums)
assert runmeta['tools'][-1]['sha256']==sha(root/'tools/doping/metal_site.py')
ans['initial_hash_and_allow']=dict(original=runmeta['inp'],allow=rules['allow'],tool=runmeta['tools'][-1])
ans['cost_gpu_hours']=sum(strict(x)['s'] for x in read(archive/'cost.jsonl.gz').splitlines())/3600
assert runmeta['card_sha256']==sha(root/rules['card'])==rules['card_sha256']
assert strict((archive/'rules.json').read_text('utf-8'))==rules
temperatures=(0,723,823)
Ry=13.605693122994
bohr=.529177210903
units=160.21766
hc=.004135667696
kb=8.617333262e-5
k0={'LiCl':[6,6,6,1,1,1],'Li2S':[6,6,6,1,1,1],'beta':[4,3,2,0,0,0]}
sq={'LiCl':2,'Li2S':3,'beta':32,'Li7':56,'host':52}
def coordinates(txt,n):
    line=txt.split('ATOMIC_POSITIONS')[-1].splitlines()[1:1+n]
    assert len(line)==n
    return [a.split()[0] for a in line],np.array([a.split()[1:4] for a in line],float)
def parse(d):
    c,a=d.name.split('__')
    i,o=read(d/'x.in.gz'),read(d/'x.out.gz')
    n=int(re.search(r'\bnat\s*=\s*(\d+)',i)[1])
    cell=np.array([l.split() for l in i.split('CELL_PARAMETERS angstrom')[-1].splitlines()[1:4]],float)
    V=abs(np.linalg.det(cell))
    k=list(map(int,i.split('K_POINTS automatic')[-1].strip().splitlines()[0].split()))
    assert k==([3,3,3,0,0,0] if a=='kd' else k0.get(c,[2,2,2,1,1,1]))
    assert sq[c]==n and 'JOB DONE' in o and 'convergence NOT achieved' not in o
    z,xyz=coordinates(i,n)
    xr="'relax'" in i
    assert (a.startswith('x'))==xr
    if xr:
        assert 'bfgs converged' in o
        sy,fin=coordinates(o,n)
        assert z==sy
    else:fin=xyz
    e=[float(l.split('=')[1].split()[0]) for l in o.splitlines() if l.lstrip().startswith('!') and 'total energy' in l]
    p=[float(l.split('P=')[-1])*.1 for l in o.splitlines() if '(kbar)' in l and 'P=' in l]
    f=np.array([l.split('force =')[-1].split()[:3] for l in o.splitlines() if 'force =' in l and l.lstrip().startswith('atom')][-n:],float)*Ry/bohr
    ts=abs(float(re.findall(r'smearing contrib\.\s*\(-TS\)\s*=\s*([\-0-9.]+)',o)[-1]))
    assert ts<1e-5 and f.shape==(n,3)
    assert len(e) and len(p)
    en=Ry*e[-1]
    return dict(E=en,P=p[-1],n=n,k=k,V=V,bangs=len(e),fmax=np.max(np.linalg.norm(f,axis=1)),max_component=np.max(abs(f)),absTS_Ry=ts),z,xyz,fin,cell
raw={p.name.replace('__','/'):parse(p) for p in sorted((archive/'dft').iterdir()) if p.is_dir()}
jobs={key:v[0] for key,v in raw.items()}
assert len(jobs)==22
ans['QE_last_bang_eV_GPa_A3']=jobs
def move(j):
    r,z,x,y,C=raw[j]
    dc=(y-x)@np.linalg.inv(C)
    d=(dc-np.rint(dc))@C
    return np.linalg.norm(d-np.median(d,axis=0),axis=1).max()
# DFT energies are from text only. Independently match inputs to saved vibrational coordinates.
U=table('uma','task')
assert len(U)==249
def coord_same(j,t):
    _,z,x,_,_=raw[j]
    return z==U[t]['sym'] and np.max(abs(x-np.array(U[t]['pos'])))<2e-6
selected={}
mapv={}
for c in ('host','Li7'):
    spp=sorted(range(3),key=lambda i:jobs[f'{c}/s{i}']['E'])
    for i in range(3):assert coord_same(f'{c}/s{i}',f'{c}/v{i}')
    for i in (0,1):
        j=f'{c}/x{i}'
        mapv[j]=f'{c}/v{spp[i]}'
        assert coord_same(j,mapv[j])
    assert np.allclose(raw[c+'/kd'][2],raw[c+'/x0'][3],atol=2e-6,rtol=0)
assert coord_same('beta/x1','beta/v0')
for c in ('host','Li7','beta'):
    selected[c]=min([c+'/x0',c+'/x1'],key=lambda j: jobs[j]['E'])
vt={c:mapv[selected[c]] if c in ('Li7','host') else c+'/v0' for c in sq}
assert selected['beta']=='beta/x1'
ans['selected']=dict(DFT=selected,freq=vt,max_motion_A={c:move(j) for c,j in selected.items()})
# Compare the independent raw extraction with the saved DFT metadata only after parsing.
D=table('dft','job')
assert set(D)==set(jobs)
delta={key:max(abs(D[j][key]-d[key]) for j,d in jobs.items()) for key in ('E','P','V','fmax')}
assert delta['E']<1e-7 and delta['P']<1e-9 and delta['V']<1e-5 and delta['fmax']<1e-7,delta
ans['QE_metadata_max_abs_difference']=delta
# Vibrational rows are four-f.u. conventional cells in all five cases. Half-grid at Gamma filled in free-energy space.
def spec(t):
    row=U[t]
    n=row['n']
    c=t.split('/')[0]
    reps={'beta':[3,2,1],'LiCl':[3,3,3],'Li2S':[3,3,3]}.get(c,[2,2,2])
    assert row['state']=='ok' and row['reps']==reps and row['fmax']<=.00301
    f=[np.asarray(v,float) for v in row['freq_THz']]
    assert len(f)==math.prod(reps)
    for a,v in enumerate(f):
        assert v.shape==(3*n-3*(a==0),) and np.isfinite(v).all() and (np.diff(v)>=0).all()
    return f
def vib(t,T,floor=.5):
    modes=spec(t)
    ft=[]
    for v in modes:
        quanta=hc*np.maximum(v,floor)
        energy=quanta/2
        if T:energy+=kb*T*np.log(-np.expm1(-quanta/(kb*T)))
        ft.append(energy)
    gamma_replacement=sum(map(lambda x:sum(x[:3]),ft[1:]))/(len(ft)-1)
    return (sum(map(np.sum,ft))+gamma_replacement)/len(ft)
ans['spectra_per_cell']={}
for t in sorted(x for x in U if '/v' in x):
    a=spec(t)
    ans['spectra_per_cell'][t]=dict(q=len(a),n=U[t]['n'],gamma_min=min(a[0]),any_min=min(map(min,a)),negative=sum(sum(x<0) for x in a),F={T:vib(t,T) for T in temperatures},lift=vib(t,823,1)-vib(t,823))
# LiCl: use a scaled-domain polynomial, not the repo's polyfit. Primitive fcc volume V=a^3/4.
Vp=np.array([jobs[f'LiCl/p{i}']['V'] for i in range(7)])
Ep=np.array([jobs[f'LiCl/p{i}']['E'] for i in range(7)])
t=Vp**(-2/3)
p=np.polynomial.Polynomial.fit(t,Ep-Ep.min(),3)
x,=[x.real for x in p.deriv().roots() if np.isreal(x) and min(t)<x<max(t) and p.deriv(2)(x)>0]
V0=x**(-1.5)
E0=p(x)+Ep.min()
B0=units*(4/9)*p.deriv(2)(x)*x**2/V0
ans['LiCl']=dict(a=(4*V0)**(1/3),V=V0,E=E0,B_GPa=B0,residual=max(abs(Ep-p(t)-Ep.min())))
assert abs(U['LiCl/v0']['V']-4*V0)<1e-5
assert abs(U['Li2S/v0']['V']-4*jobs['Li2S/p0']['V'])<1e-5
# Reconstruct all 24 starts and both ladders per material. No use of summary energies.
search={}
for c in ('Li7','host'):
    pool=[]; n_h=0; n_init=0; fail=[]; steps=0
    for key,u in U.items():
        cc,q=key.split('/')
        if c!=cc or q[0] not in 'rh':continue
        ix=int(q[1:])%100
        if q.startswith('h'):
            n_h+=1
            assert u['moves']==30 and len(u['trace'])==31 and u['T']==[823,624,473,358,271,205][ix%12]
            steps+=u['moves']
            for j,a in enumerate(u['q']):
                if a['fmax']<.010001:pool.append((a['E'],ix,key+'#'+str(j)))
                else:fail.append([key+'#'+str(j),a['fmax']])
        else:
            n_init+=1
            if u['state']=='ok':pool.append((u['E'],ix,key))
            else:fail.append([key,u['state']])
    assert n_h==2*8*6 and n_init==24
    pool.sort()
    a,b=[min(y for y in pool if y[1]//12==k) for k in (0,1)]
    chosen=[pool[0]]
    for must_differ in [True,False]:
        chosen.append(next(y for y in pool if ((not must_differ) or y[1]//12!=pool[0][1]//12) and min(abs(y[0]-z[0]) for z in chosen)>.01))
    assert [a[2] for a in chosen]==[U[c+'/v'+str(i)]['src'] for i in range(3)]
    search[c]=dict(initial=n_init,hops=steps,accepted_in_pool=len(pool),fail=fail,block_bests=[a,b],gap=abs(a[0]-b[0]),selected=chosen)
ans['search']=search
kam={0:.199,723:.1465,823:.137}
h={723:-.0659,823:-.0954}
conf7={723:-.2723,823:-.3411}
G={723:.12,823:.22}
g={T:-kam[T]-conf7[T]+h[T] for T in G}
W0=math.hypot(.12,.10,.10,.10,.05,.05,.15)
counts={2:{723:(-.21,.46),823:(-.33,.43)},3:{723:(-.09,.46),823:(-.16,.46)},4:{723:(.02,.47),823:(-.01,.50)}}
def E(job,fix='avg'):
    d=jobs[job]
    if fix==0:return d['E']
    invB=(1/21.7+1/32.5)/2 if fix=='avg' else 1/float(fix)
    return d['E']-d['P']**2*d['V']*invB/(2*units)
def calc(fix='avg',floor=.5,dense=False,alt=None):
    en={'LiCl':E0,'Li2S':jobs['Li2S/p0']['E']}
    vf=vt.copy()
    for c,j in selected.items():
        if alt==c:
            j=c+'/x1'
            vf[c]=mapv[j]
        e=E(j,fix.get(c,'avg') if isinstance(fix,dict) else fix)
        if dense and c in ['Li7','host']:e+=jobs[c+'/kd']['E']-jobs[j]['E']
        en[c]=e/4
    xe=en['Li7']-en['beta']-2*en['Li2S']
    rows={}
    for T in temperatures:
        f={c:vib(vf[c],T,floor)/4 for c in vf}
        x_v=f['Li7']-f['beta']-2*f['Li2S']
        X=xe+x_v
        a=rows[T]=dict(X=X,Xv=x_v,F_fu=f)
        if T:
            shift=2*(kam[T]-X)
            core=en['LiCl']+en['beta']+en['Li2S']-en['host']+h[T]+f['LiCl']+f['beta']+f['Li2S']-f['host']
            low,high=core+.06*T/823,core+.34*T/823
            lo,hi=low-shift/4,high-shift/4
            a.update(shift=shift,eps_raw=[low,high],eps=[lo,hi],E=max(.25,hi+.05),g_over_2=g[T]/2,
                     high_minus_g_over_2=hi-g[T]/2,host_share_needed=-(g[T]/2-core+shift/4),
                     corrected_identity_err=abs(shift+4*lo-4*low))
    excess=2*max(0,-.15-rows[823]['eps'][0])
    dv=rows[823]['Xv']-rows[0]['Xv']
    return dict(X_energy=xe,energies_per_fu=en,T=rows,W0=W0,add_W=excess,W=W0+excess,dvib=dv,dvib_headroom=.10-abs(dv+.062))
base=ans['base']=calc()
ans['sensitivity']={}
for key,kw in [('no_pressure',dict(fix=0)),('common_21.7',dict(fix=21.7)),('common_32.5',dict(fix=32.5)),('dense_refs',dict(dense=True)),('floor1',dict(floor=1)),('Li7_second',dict(alt='Li7')),('host_second',dict(alt='host'))]:
    q=calc(**kw)
    ans['sensitivity'][key]=dict(W=q['W'],dvib=q['dvib'],X_energy=q['X_energy'],T={T:{k:q['T'][T][k] for k in ['shift','eps','high_minus_g_over_2']} for T in G})
ans['paired_ref_envelope']=[]
for r in itertools.product((21.7,32.5),repeat=3):
    b=dict(zip(selected,r))
    z=calc(fix=b)
    ans['paired_ref_envelope'].append(dict(B=b,W=z['W'],eps_high_minus_g2=z['T'][823]['high_minus_g_over_2'],shift=z['T'][823]['shift']))
ans['candidates_eV_cell']={}
for c in ('Li7','host'):
    z=ans['candidates_eV_cell'][c]={}
    for i in (1,2):
        dv={T:vib(c+'/v'+str(i),T)-vib(c+'/v0',T) for T in temperatures}
        de=U[c+'/v'+str(i)]['E']-U[c+'/v0']['E']
        ds=jobs[c+'/s'+str(i)]['E']-jobs[c+'/s0']['E']
        z['v'+str(i)]=dict(ML_rel=de,SP_rel=ds,vib_rel=dv,ML_plus_vib={T:de+dv[T] for T in temperatures})
    dv=z[mapv[c+'/x1'].split('/')[1]]['vib_rel']
    de=E(c+'/x1')-E(c+'/x0')
    z['relaxed_second_minus_selected']=dict(before=jobs[c+'/x1']['E']-jobs[c+'/x0']['E'],after=de,after_plus_vib={T:de+dv[T] for T in temperatures})
ans['cuts_assuming_no_extra_swap']={}
for charge,ranges in counts.items():
    for T,(low,high) in ranges.items():
        w=base['W']
        zn=w-low
        pp=-(w+G[T]+high)
        ans['cuts_assuming_no_extra_swap'].setdefault(charge,{})[T]=dict(Li_lower_if_gt=zn,P_lower_if_lt=pp,width=zn-pp,
            direct_range=high-low,fraction=(high-low)/(zn-pp),with_host_widening=(high-low+2*base['add_W'])/(zn-pp))
ans['remaining_W_room']=.47-base['W']
ans['first_swap_magnitude_exhausting_cap']=.10+ans['remaining_W_room']
ans['min_difference_Dprime']={723:.30+.46,823:.30+.58}
ans['counts_uncoupled_adverse_delta']={T:counts[2][T][0]-counts[4][T][1] for T in G}
# compare with submitted values last, preserving full precision in this file
s=strict(truth.read_text('utf-8'))
record=s['gauge']
diffs={}
def check(key,x,y):
    diffs[str(key)]=abs(x-y)
    assert abs(x-y)<=.00000051,(key,x,y)
for T,r in base['T'].items():
    k=str(T)
    check('X'+k,r['X'],record['X_eV_per_fu'][k])
    check('Xv'+k,r['Xv'],record['X_vib'][k])
    if T:
        check('E'+k,r['E'],record['E'][k])
        check('shift'+k,r['shift'],record['shift'][k])
        for i,end in enumerate(['lo','hi']):
            check('eps'+k+end,r['eps'][i],record['eps_host'][k][end])
            check('raw'+k+end,r['eps_raw'][i],record['eps_host'][k]['raw'][i])
        for b in ('21.7','32.5'):
            check('B'+b+k,ans['sensitivity']['common_'+b]['T'][T]['shift'],record['shift_by_B'][b][k])
for v in ['add_W','X_energy']:check(v,base[v],record[v])
check('dvib',base['dvib'],record['dvib_0_823'])
check('Xraw',ans['sensitivity']['no_pressure']['X_energy'],record['X_energy_raw'])
check('B0',B0,record['LiCl']['B0_GPa'])
check('a',ans['LiCl']['a'],record['LiCl']['a'])
for c in ('host','Li7'):
    check('gap'+c,search[c]['gap'],record['search'][c]['gap'])
    check('moved'+c,ans['selected']['max_motion_A'][c],record['moved_A'][c])
for c in sq:check('lift'+c,ans['spectra_per_cell'][vt[c]]['lift'],record['soft'][c]['lift_eV'])
for key,var in [('eps','eps'),('shift','shift')]:
    z=ans['sensitivity']['dense_refs']['T'][823][var]
    y=base['T'][823][var]
    check('dense_'+key,z[0]-y[0] if isinstance(z,list) else z-y,record['k_change'][key])
ans['reproduced']={'fields':len(diffs),'worst_rounding_residual':max(diffs.values()),'max_at':max(diffs,key=diffs.get)}
print(json.dumps(ans,indent=2,ensure_ascii=False,default=lambda x:x.item(),allow_nan=False))
