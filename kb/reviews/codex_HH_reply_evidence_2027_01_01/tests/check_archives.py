"""Independently replay archival hash checks & compare final ordered Cartesian coordinates.
Only the five approved Git trees. Can instead be run with --archive for an exact export.
"""
from read_five import *
def audit(stream):
    files=dict(stream);seals={}; stats=Counter();errs=Counter()
    def sums(p):
        pairs=[(x[66:],x[:64]) for x in files[p].decode().splitlines() if x]
        assert len(pairs)==len(dict(pairs))
        return dict(pairs)
    def compare(name,ok):
        stats[name]+=1
        if not ok:errs[name]+=1
    for s in SETS:
        d='db/inputs/'+s+'/';seals[s]=H(files[d+'SHA256SUMS'])
        for p,w in sums(d+'SHA256SUMS').items():
            compare('input_bytes',p.startswith(('FUNNEL.json','starts/')) and H(files[d+p])==w)
    mx=0.;maxe=0.;prior=defaultdict(list); maxprior=0.
    qmap={(s,a['name']):a['q'] for s in SETS for a in json.loads(files['db/inputs/'+s+'/FUNNEL.json'])['species']}
    for k,b in files.items():
        if not k.endswith('/RUNNER.json'):continue
        root=k[:-11];s=k.split('/')[2];owner=json.loads(b)
        compare('runner_to_input',seals[s]==owner['seal'])
        raw=sums(root+'RAW_SHA256SUMS')
        txt=sums(root+'TEXT_SHA256SUMS')
        packed=sums(root+'SHA256SUMS')
        compare('raw_and_text_names',set(raw)==set(txt))
        for p,expected in packed.items():
            compare('packed_upload',H(files[root+p])==expected)
        for p,h in txt.items():
            data=lzma.decompress(files[root+p+'.xz']) if p.endswith('.out') else files[root+p]
            compare('text_upload',H(data)==h)
            if not p.endswith('.out'):continue
            job=p.split('/')[0]
            rc=json.loads(files[root+job+'/receipt.json'])
            compare('job_label',job==rc['job'])
            if rc.get('seal_sha256')==seals[s]:stats['receipt_current']+=1
            else:
                assert s==SETS[1]
                prior[rc['seal_sha256']].append(job)
                n,tag=job.split('__');tag,phase=tag.split('_')
                stats['prior_'+phase]+=1
                fkey=job+'/'+job+'.inp'
                compare('prior_receipt_inp',rc['executed_sha256']==raw[fkey])
                inp=files[root+fkey].decode()
                start='db/inputs/'+s+'/starts/'+n+'__'+tag+'.xyz' if phase in ['sp','opt'] else root+f'{n}__{tag}_opt/{n}__{tag}_opt_final.xyz'
                sy,pts=xyz(files[start])
                mat=re.search(r'(?mi)^\s*\*\s*xyz\s+([+-]?\d+)\s+(\d+)\s*\n',inp)
                compare('prior_q_spin',(int(mat[1]),int(mat[2]))==(qmap[s,n],1))
                coords=[line.split() for line in inp[mat.end():].splitlines()[:len(sy)]]
                compare('prior_input_labels',[x[0] for x in coords]==sy)
                dd=max(dist(pt,tuple(map(float,x[1:4]))) for pt,x in zip(pts,coords))
                maxprior=max(maxprior,dd);compare('prior_start_within_2e-8A',dd<2e-8)
            if rc.get('out_sha256') is not None:
                compare('raw_output_receipt',rc['out_sha256']==raw[p])
            else:stats['no_raw_digest_'+rc['state']]+=1
            fx=p[:-4]+'_final.xyz'
            if fx not in txt:continue
            compare('final_xyz_raw_receipt',rc.get('final_xyz_sha256')==raw[fx])
            sy,xyz0=xyz(files[root+fx])
            t=data.decode(errors='replace')
            last=t.split('FINAL ENERGY EVALUATION AT THE STATIONARY POINT')[-1]
            tail=last.split('CARTESIAN COORDINATES (ANGSTROEM)')[-1].splitlines()
            actual=[]
            for line in tail[2:2+len(sy)]:
                fields=line.split()
                if len(fields)==4:actual.append((fields[0],tuple(map(float,fields[1:]))))
            same=sy==[el for el,_ in actual]
            compare('opt_labels',same)
            if same:
                err=max(dist(a,p) for a,(_,p) in zip(xyz0,actual))
                mx=max(mx,err);compare('opt_xyz_within_2e-6A',err<2e-6)
            if job.endswith(('_opt','_po')):
                n,tag=job.split('__');tag,phase=tag.split('_')
                probe=n+'__'+tag+('_fq' if phase=='opt' else '_pf')
                rel=root+probe+'/receipt.json'
                if rel in files and json.loads(files[rel])['state']=='done':
                    other=json.loads(files[rel])
                    de=abs(rc['summary']['E']-other['summary']['E']);maxe=max(maxe,de)
                    compare('opt_freq_E_within_1e-5Eh',de<1e-5)
    return dict(baseline=COMMIT,input_seals=seals,checked=stats,mismatches=errs,max_displacement_A=mx,max_opt_fq_Eh=maxe,prior_2d={k:sorted(v) for k,v in prior.items()},prior_2d_max_A=maxprior)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ex=ap.add_mutually_exclusive_group(required=True)
    ex.add_argument('--repo');ex.add_argument('--archive');ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
    result=audit(git_blobs(args.repo) if args.repo else tar_blobs(args.archive))
    print(json.dumps({k:v for k,v in result.items() if k!='prior_2d'}));save(args.out,result)
    if result['mismatches']:raise SystemExit(1)
