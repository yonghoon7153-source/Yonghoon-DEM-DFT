"""Independent line mutants. Use a scratch tree containing only the paths from the request."""
import ast, re, tempfile, runpy, json, subprocess, sys
from pathlib import Path
h=runpy.run_path('docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py')
D,R,M,B=[h[k] for k in ('DRV','RUN','MK','BLK')]
cases=[
(2395,'if receipt','if False and receipt','57'),
(2458,'if _jdump','if False and _jdump','57'),
(2460,'if _jdump','if False and _jdump','57'),
(2828,'or (xf_ok and xf)','or False','55,74'),
(2835,'derived.add','pass # derived.add','55,70'),
(3055,'if _jdump(k1) == _jdump(k2)','if software_key(k1) == software_key(k2)','58,75'),
(3095,'== CLASS_FAIL','in (CLASS_FAIL,CLASS_OK)','59'),
(3297,'nxt >','nxt >=','59'),
(4206,'or st_w','and st_w','60'),
(4287,'not all','not any','62'),
(4632,'if probs','if False and probs','70'),
(168,'%%;*','%;*','60,70',R),
(2300,'probs.append','pass # probs.append','71'),
(2308,'clean and','True and','72,79'),
(2543,'step < 1','step < 0','74'),
(2546,'1 if which','2 if which','74'),
(2580,'type(v) is int','isinstance(v,int)','85'),
(3754,'**_env_notes(fin)','**{}','86'),
(2284,'== sig_step','<= sig_step','89,90,91'),
(2086,'|ratio_max_b','|ratio_max_zz','94'),
(2228,'if steps else None','if steps else 1','89,90,91'),
(2102,'[a-z_]+','[a-z]+','92'),
(2223,'if core','if (ex and ex.get("type") == "KeyboardInterrupt") or core','89'),
(2166,'!= 0','> 1','80'),
(269,r'\Z',r'\s*\Z','84')]
with tempfile.TemporaryDirectory() as tmp:
    dest=Path(tmp)
    h['_copy_tree'](dest)
    saved={p:(dest/p).read_bytes() for p in (D,R,M,B)}
    names=re.findall(r'def (test_\d+_\w+)\(',(dest/h['TEST_REL']).read_text())
    for n,a,b,tests,*rel in cases:
        p=rel[0] if rel else D
        rows=saved[p].decode().splitlines(True)
        assert a in rows[n-1],n
        rows[n-1]=rows[n-1].replace(a,b,1)
        src=''.join(rows)
        if p!=R:ast.parse(src)
        (dest/p).write_text(src)
        mk=h['_maker'](dest)
        if tests=='all':
            x=subprocess.run([sys.executable,'-B','-m','unittest','-q',h['TEST_MOD']],cwd=dest,env=h['_env'](),capture_output=True,text=True)
            rc,tail=x.returncode,x.stderr.splitlines()[-1]
        else:
            sel=tuple(s for s in names if s.split('_')[1] in tests.split(','))
            assert sel,tests
            rc,_,tail=h['_run_tests'](dest,sel,300)
        print(json.dumps(dict(file=p,line=n,tests=tests,build=mk,rc=rc,result=tail.split(' (scripts.')[0])),flush=True)
        for file,blob in saved.items():(dest/file).write_bytes(blob)
