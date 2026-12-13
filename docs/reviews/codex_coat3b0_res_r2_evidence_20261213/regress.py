"""Only the existing ten coating unittest modules, using the provided mock fixtures."""
from pathlib import Path
import os,sys,subprocess,json,re,collections,hashlib
root=Path(sys.argv[1]).resolve()
paths=[p.relative_to(root).as_posix() for pat in ['test_coating_mpm*.py','test_coating_stage3a*.py'] for p in sorted((root/'scripts').glob(pat))]
assert len(paths)==10
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
q=subprocess.run([sys.executable,'-B','-W','default','-m','unittest','-v',*paths],cwd=root,env=env,text=True,capture_output=True)
log=q.stderr+'\n'+q.stdout
tests=re.findall(r"^(test_\w+) \(scripts\.(test_coating_\w+)\.",log,re.M)
assert re.search(r"^OK$",log,re.M)
blocks=re.split(r'^test_\w+ \(scripts\.test_coating_\w+\.',log,flags=re.M)[1:]
assert len(blocks)==94 and all(re.search(r'(?:^| )ok$',block,re.M) for block in blocks)
assert "Warning:" not in log
ident=lambda x:hashlib.sha256(x.encode()).hexdigest()
warns=re.findall(r"^.*?:\d+: (\w*Warning): ",log,re.M)
n=int(re.search(r"Ran (\d+) tests",log)[1])
summary=dict(rc=q.returncode,version=sys.version.split()[0],ran=n,modules=dict(collections.Counter(ident(t[1]) for t in tests)),warnings=warns,tests=[(ident(t[1]),ident(t[0]),"ok") for t in tests])
print(summary['rc'],summary['ran'],len(tests),summary['modules'],warns)
if q.returncode or len(tests)!=n:
    print('\n'.join(line[:140] for line in log.splitlines() if ('FAIL' in line or 'Error:' in line or '... ' in line and not line.endswith('ok')))[:1500])
    Path('local_test_diagnostics.log').write_text(log,encoding='utf8')
assert q.returncode==0 and n==len(tests)==94 and len(set(tests))==94 and not warns
Path('regress.json').write_bytes((json.dumps(summary,indent=2)+'\n').encode())
