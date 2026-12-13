"""POSIX-only replay of unmodified local mock scripts. Usage: python -B block_e3.py INPUT_TREE"""
from pathlib import Path
import json, hashlib, sys, subprocess, os
tree=Path(sys.argv[1]).resolve()
D=tree/'docs/reviews'
meta={}
for name in ('link','export_check','rollback','block_plus'):
    tag='2' if name=='block_plus' else '3'
    script=D/('codex_coat3b0_r2impl'+tag+'_evidence_20261213')/(name+'.py')
    p=subprocess.run([sys.executable,'-B','-W','default',str(script),str(tree)],capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
    assert p.returncode==0 and not p.stderr,(name,p.stderr)
    out=json.loads(Path(name+'.json').read_bytes())
    meta[name]={'sha256':hashlib.sha256(script.read_bytes()).hexdigest(),'rc':p.returncode,'count':len(out.get('cases',out.get('archive_tests',[])))}
    print(name,[(r.get('case',r.get('tag')),r.get('rc')) for r in out.get('cases',out.get('archive_tests',[]))])
Path('block_e3.json').write_text(json.dumps(meta,indent=2)+'\n')
