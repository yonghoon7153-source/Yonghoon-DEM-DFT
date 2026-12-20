"""GS GPU read-atomicity probes, run serially with B/gpu_gate.py in the same folder.
This file extracts the very same shipped gpu_ok definitions and device fixture as gpu_gate.py.
The od stand-in emits only a valid-looking prefix then returns an I/O error on the
third capture, simulating failure in a reader. This is a synthetic negative test;
it does not claim an ordinary local filesystem read is likely to split here."""
import os, sys, time, json, subprocess, tempfile
from pathlib import Path
head=Path(__file__).with_name('gpu_gate.py').read_text().split('\nout={}',1)[0]
ns={}
exec(compile(head,'gpu_gate_header','exec'),ns)
gate=ns['gate']
smi=ns['smi'].replace("n=$(wc -l < sampled)", """n=$(wc -l < sampled)
    if [ "$n" = 3 ]; then echo '8000, 101'; exit 0; fi""")
res={}
for mode in ['normal','complete_error','short_error','empty_error']:
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp)
  def tool(name,script):
   x=p/name
   x.write_text(script)
   x.chmod(0o755)
  tool('nvidia-smi',smi)
  tool('sleep','#!/bin/bash\nexit 0\n')
  tool('od',r'''#!/bin/bash
f=$(readlink /proc/self/fd/0)
case "$f" in
 "$TMPDIR"/gbthv1smi.*/s)
   if [ "$(wc -l < sampled)" = 3 ]; then
     cp "$f" sample_before
     case "$READ" in
       complete_error) /usr/bin/od "$@";exit 1;;
       short_error) head -c 7 -- "$f" | /usr/bin/od "$@"; exit 1;;
       empty_error) exit 1;;
     esac
   fi;;
esac
exec /usr/bin/od "$@"
''')
  c=subprocess.run(['bash','--norc','--noprofile','-c',gate],cwd=tmp,env=dict(TMPDIR=tmp,PATH=tmp+':/usr/bin:/bin',READ=mode,CASE='limit',LANG='C.UTF-8'),capture_output=True,timeout=25)
  res[mode]=dict(rc=c.returncode,sample=(p/'sample_before').read_text().strip(),
                 claimed_1='8000/1 ·' in c.stdout.decode() or '8000/1)' in c.stdout.decode(),
                 read_error='못 읽' in c.stdout.decode(),
                 gate_accept='제한 갈래 ✓' in c.stdout.decode())
assert all(v['rc'] and not v['gate_accept'] and v['read_error']==(k!='normal') for k,v in res.items())
print(json.dumps(res,indent=2))
