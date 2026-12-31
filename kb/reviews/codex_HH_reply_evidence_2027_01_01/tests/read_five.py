"""Read only the five open sets at the pinned Git commit; NO project imports or energy calculations.
Only selection/comparison from archived text. No paths or command/account data exported.
For a tar, inspect member names before reading regular members and never unpack them to disk.
"""
from pathlib import Path
from collections import Counter, defaultdict
from math import dist, acos, degrees, sqrt, log
import argparse, subprocess, hashlib, json, lzma, re, os, sys, tarfile, itertools
COMMIT = 'ab581c92c4cbfdcee0af699906777f5953cd2679'
SETS = ['zn_step2a_2026_12_24','zn_step2d_2026_12_28','zn_step2e_2026_12_28','zn_step2f_2026_12_29','zn_step3a_2026_12_28']
OPEN = tuple('db/'+d+'/'+x+'/' for d in ['raw','inputs'] for x in SETS)
REF = ['db/properties/zn_step2_chain_reading_2026_12_31.json','db/properties/zn_step3a_reading_2026_12_31.json']
H = lambda data: hashlib.sha256(data).hexdigest()
EV=27.211386245988
def save(p,x):
    Path(p).write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=1,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
def load(p): return json.loads(Path(p).read_text('utf-8'))
def tar_blobs(src):
    with tarfile.open(src,'r:*') as t:
        for m in t:
            if m.isdir(): continue
            assert m.name.startswith(OPEN) and m.isfile() and '..' not in Path(m.name).parts
            yield m.name,t.extractfile(m).read()
def git_blobs(repo):
    cmd = ['git','-C',str(repo)]
    ls=subprocess.check_output(cmd+['ls-tree','-rz',COMMIT,'--',*OPEN]).decode('utf8').split('\0')
    with subprocess.Popen(cmd+['cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as pipe:
        for l in ls:
            if not l:continue
            pre,n=l.split('\t',1); sha=pre.split()[-1].encode()
            assert n.startswith(OPEN) and '..' not in Path(n).parts
            pipe.stdin.write(sha+b'\n');pipe.stdin.flush()
            obj,b,size=pipe.stdout.readline().split()
            assert obj==sha and b==b'blob'
            blob=pipe.stdout.read(int(size)); assert pipe.stdout.read(1)==b'\n'
            assert hashlib.sha1(b'blob '+size+b'\0'+blob).hexdigest().encode()==sha
            yield n,blob
        pipe.stdin.close()
def xyz(blob):
    a=blob.decode('utf8').splitlines()
    el=[];p=[]
    for row in a[2:2+int(a[0])]:
        e,*q=row.split();el.append(e);p.append(tuple(map(float,q[:3])))
    assert len(el)==int(a[0]) and all(len(x)==3 for x in p)
    return el,p
def parse(blob,phase):
    t=lzma.decompress(blob).decode('utf-8',errors='replace')
    def end(p,s=t):
        all_=re.findall(p,s,re.M)
        return float(all_[-1]) if all_ else None
    opt=phase in ['opt','po']; fq=phase in ['fq','pf']
    active=t.split('FINAL ENERGY EVALUATION AT THE STATIONARY POINT')[-1] if opt else t
    es=re.findall(r'^\s*FINAL SINGLE POINT ENERGY\s+([+-]?[\d.]+)',active,re.M)
    e=float(es[0 if opt else -1]) if es else None
    good=t.count('ORCA TERMINATED NORMALLY')==1 and (not opt or 'THE OPTIMIZATION HAS CONVERGED' in t)
    g=f=None
    if fq:
        gr=end(r'Final Gibbs free energy\s+[.]+\s+([+-]?[\d.]+) Eh')
        sr=end(r'Rotational entropy\s+[.]+\s+([+-]?[\d.]+) Eh')
        sn=end(r'sn=\s*1\s*\|\s*S\(rot\)=\s*([+-]?[\d.]+) Eh')
        if gr is not None and sr is not None and sn is not None: g=gr+sr-sn
        vals=re.findall(r'^\s*\d+:\s+([-+.\d]+)\s+cm\*\*-1',t.split('VIBRATIONAL FREQUENCIES')[-1].split('NORMAL MODES')[0],re.M)
        f=min((float(v) for v in vals if float(v)!=0),default=None)
    return dict(normal=good,E=e,G=g,min_freq=f)
def extract(source):
    data={};counts=Counter(); index={}
    for path,buf in source:
        assert path not in data
        data[path]=buf; counts[path.split('/')[2]]+=1
        index[path]=H(buf)
    jobs=defaultdict(dict); runs={}; receipt_match=Counter()
    for p in data:
        if not p.endswith('/RUNNER.json'): continue
        d=p[:-len('RUNNER.json')]; runs[d]=len(runs)+1
    active=defaultdict(list)
    for p in data:
        if not p.endswith('/receipt.json'):continue
        base=p[:-len('receipt.json')];d,job=base[:-1].rsplit('/',1);d+='/'
        n,tag=job.split('__');tag,k=tag.rsplit('_',1);s=d.split('/')[2]
        active[s,n].append(d)
        package=base+job; r=json.loads(data[p]);z=data[package+'.out.xz']
        v=parse(z,k); status=r['state']
        rec=r.get('summary') or {}
        differs=[key for key,ref in [('E','E'),('G','G'),('min_freq','vmin')] if (rec.get(ref)!=v[key] and not (rec.get(ref) is not None and v[key] is not None and abs(v[key]-rec[ref])<1e-9))]
        receipt_match[status,'diff' if differs else 'same']+=1
        if status!='interrupted':
            assert not differs,(s,job,differs)
            assert v['normal'] and v['E'] is not None
            if k in ('fq','pf'):assert v['G'] is not None and v['min_freq'] is not None
            assert (status=='failed')==(v['min_freq'] is not None and v['min_freq'] < -20)
        v.update(sha256_xz=H(z),state=status)
        if package+'_final.xyz' in data:
            b=data[package+'_final.xyz'];v['xyz']=xyz(b);v['sha256_xyz']=H(b)
        jobs[d,n][tag,k]=v
    meta={'n_files':len(data),'set_counts':dict(counts),'n_runs':len(runs),'receipts':{a+'_'+b:v for (a,b),v in receipt_match.items()},
          'out_xz_count':sum(p.endswith('.out.xz') for p in data),'manifest_of_input_hashes':H('\n'.join(sorted(k+' '+v for k,v in index.items())).encode()),
          'duplicates':[],'ignored':[]}
    # A partial run can own some completed species. Resolve ONLY by per-species terminal marker
    # and actual completeness. It supplies no choices, labels, comparisons or numeric values.
    facts=[]
    for s in SETS:
        base='db/inputs/'+s+'/'; seal=H(data[base+'SHA256SUMS'])
        for spec in json.loads(data[base+'FUNNEL.json'])['species']:
            n=spec['name'];parts=sorted(set(active[s,n]))
            ready=[p for p in parts if p+'VERDICT_'+n+'.txt' in data]
            if len(parts)>1:
                meta['duplicates'].append([s,n,[(len(jobs[x,n]),x in ready) for x in parts]])
            assert len(ready)==1,(s,n,len(ready))
            src=ready[0]
            for x in parts:
                if x!=src:
                    other=jobs[x,n];cur=jobs[src,n]
                    stats=Counter((j[1],v['state']) for j,v in other.items())
                    paired=[(j,j in cur and abs(v['E']-cur[j]['E'])<1e-9) for j,v in other.items() if v['state']=='done']
                    meta['ignored'].append(dict(set=s,species=n,n=len(other),states={a+'_'+b:c for (a,b),c in stats.items()},matching=sum(x[1] for x in paired)))
            results={x+'_'+k:y for (x,k),y in jobs[src,n].items()}
            for key,v in results.items():
                tag,phase=key.split('_')
                if phase in ['opt','po']:
                    a=data[base+'starts/'+n+'__'+tag+'.xyz'];v['initial']=xyz(a)
            facts.append({'spec':spec,'set':s,'seal':seal,'jobs':results})
    assert meta['out_xz_count']==sum(receipt_match.values())
    return {'source':COMMIT,'audit':meta,'facts':facts}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ex=ap.add_mutually_exclusive_group(required=True)
    ex.add_argument('--repo');ex.add_argument('--archive');ap.add_argument('--to',type=Path,required=True);args=ap.parse_args()
    x=extract(git_blobs(args.repo) if args.repo else tar_blobs(args.archive))
    save(args.to,x);print(json.dumps(x['audit'],ensure_ascii=False))
