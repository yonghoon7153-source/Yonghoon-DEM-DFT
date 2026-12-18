"""Real Bash, small process tables, native defaults, no GPU; probe resource limits."""
import os,sys,json,tempfile,subprocess
from pathlib import Path
ctx={'__file__':__file__}
exec(Path(__file__).with_name("bytecheck.py").read_text().split('\nout={}',1)[0],ctx)
reader,gate,smi=[ctx[k] for k in ('read','gate','smi')]
out={}
with tempfile.TemporaryDirectory() as td:
 d=Path(td)
 f=d/'nvidia-smi';f.write_text(smi.replace("echo '233, 2500';","cat x;"));f.chmod(0o755)
 def run(s):
  return subprocess.run(['bash','--norc','--noprofile','-c',s],cwd=d,capture_output=True,env=dict(TMPDIR=td,PATH=td+':/usr/bin:/bin',CASE='busy',LANG='C.UTF-8'),timeout=10)
 out['bash']=run('printf %s "$BASH_VERSION"').stdout.decode().split('(')[0]
 for n in [0,1,12,40,50]:
  data=b''.join(b'%d, 2\n'%i for i in range(100000,100000+n))+b'233, 2500\n'
  (d/'x').write_bytes(data)
  results={}
  for k,pre in [('normal',''),('filesize_1k',"ulimit -f 1;trap '' XFSZ\n"),('filesize_0',"ulimit -f 0;trap '' XFSZ\n"),*((f'fd_{i}',f'ulimit -n {i}\n') for i in range(4,18))]:
   direct=run('set -u\n'+pre+reader+'\nz=old;smi_read z x; r=$?;printf %s "$z";exit "$r"')
   check=run(pre+gate)
   if k=="fd_4":
    patch_src=Path(__file__).with_name('bytecheck.py').read_text()
    env={}
    exec(patch_src[patch_src.index(' bad='):patch_src.index(' assert gate.count')].lstrip().replace('\n good=', '\ngood=').replace('\n bad=', '\nbad='),env)
    patched=reader.replace(env["bad"],env["good"])
    assert patched!=reader
    rep=run('set -u\n'+pre+patched+'\nz=old;smi_read z x; r=$?;printf %s "$z";exit "$r"')
    sparse=dict(raw_len=len(direct.stdout),diagnostic=direct.stderr.decode().strip().replace(str(d),'<fixture>')[:300],patched_rc=rep.returncode,patched_roundtrip=rep.stdout==data)
   results[k]=dict(read_rc=direct.returncode,roundtrip=direct.stdout==data,gate_rc=check.returncode,empty_claim='\uacc4\uc0b0 \ud504\ub85c\uc138\uc2a4 0 \uac1c' in check.stdout.decode(),warning=bool(check.stderr))
  out[str(len(data))]=dict(fd4=sparse,cases=len(results),gate_accepted=[k for k,v in results.items() if not v['gate_rc']],read_rc0_changed=[k for k,v in results.items() if not v['read_rc'] and not v['roundtrip']],normal=results['normal'],filesize_1k=results['filesize_1k'],errors=[k for k,v in results.items() if v['read_rc']])
print(json.dumps(out,indent=2))
