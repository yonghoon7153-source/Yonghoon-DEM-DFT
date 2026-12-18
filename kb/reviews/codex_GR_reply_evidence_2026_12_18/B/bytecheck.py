"""GR smi_read offline byte roundtrip and here-string breakdown. No real GPU."""
from pathlib import Path
import hashlib,sys,os,subprocess,json,tempfile
rn=(Path(sys.argv[1])/'tools/wad/run_gb_theta_uma_kgy.sh').read_text()
assert hashlib.sha256(rn.encode()).hexdigest().startswith('8790600ff0314d6d')
read=rn[rn.index('smi_read() {'):rn.index('\n}',rn.index('smi_read() {'))+2]
gatectx={}
exec(Path(__file__).with_name('gpu_gate.py').read_text().split('\nout={}',1)[0],gatectx)
gate=gatectx['gate']
smi=gatectx['smi']
out={}
with tempfile.TemporaryDirectory() as d:
 root=Path(d)
 env=dict(TMPDIR=d,PATH=d+':/usr/bin:/bin',LANG='C.UTF-8')
 def sh(text,*args,**opts):
  return subprocess.run(['bash','--norc','--noprofile','-c',text,'test',*args],cwd=d,env={**env,**opts},capture_output=True,timeout=20)
 def test(data=None,name='x',pre=''):
  if data is not None:(root/name).write_bytes(data)
  return sh('set -u\n'+pre+read+'\nx=old;smi_read x "$1";r=$?;printf %s "$x";exit "$r"',name)
 def check(data,expected):
  r=test(data)
  return r.returncode==expected and (r.stdout==data if expected==0 else r.stdout==b'')
 out['byte_probes_passed']=sum(check(b'x'+bytes([i])+b'y\n\n',0 if i==10 or 32<=i<127 else 2) for i in range(256))
 out['roundtrip']={k:check(v,0) for k,v in dict(empty=b'',blank=b'\n\n',all_printable=bytes(range(32,127)),repeated=b'foo  \n'*800,literal=br'\\\c\x00\000\n %s %b $*()+[]').items()}
 for name in ['missing','.']:
  r=test(None,name)
  out['missing' if name=='missing' else 'directory']=dict(rc=r.returncode,cleared=not r.stdout)
 # Capture file fits, but the shell may use a larger temporary file for the hex text.
 # Bash here-string read guarded by an explicit delimiter (suggested two-line change only).
 bad="""_h=$(LC_ALL=C od -An -v -tx1 2>/dev/null < "$2") || return 1
  read -r -d '' -a _a <<< "$_h" """
 good="""_h=$(LC_ALL=C od -An -v -tx1 2>/dev/null < "$2" && printf '#') || return 1
  read -r -d '#' -a _a <<< "$_h" || return 1"""
 bad=bad.rstrip()
 assert gate.count(bad)==read.count(bad)==1
 gate_base,read_base=gate,read
 for n,pre in [(40,"BASH_COMPAT=5.0; ulimit -f 1; trap '' XFSZ\n"),(2400,"ulimit -f 32; trap '' XFSZ\n")]:
  app=b''.join(b'%d, 2\n'%i for i in range(100000,100000+n))+b'233, 2500\n'
  sf=root/'nvidia-smi';sf.write_text(smi.replace("echo '233, 2500';","cat x;"));sf.chmod(0o755)
  for case,limits,fix in [('normal','',False),('limited',pre,False),('limited_patched',pre,True),('normal_patched','',True)]:
   gate,read=(gate_base.replace(bad,good),read_base.replace(bad,good)) if fix else (gate_base,read_base)
   r=test(app,pre=limits)
   c=sh(limits+gate,CASE='busy')
   out[f'processes_{n+1}_{case}']=dict(input_bytes=len(app),read_rc=r.returncode,output_bytes=len(r.stdout),warning=bool(c.stderr),heredoc_error=b'here-document' in c.stderr or b'here-string' in c.stderr or b'File too large' in c.stderr,gate_rc=c.returncode,empty_claim='\uacc4\uc0b0 \ud504\ub85c\uc138\uc2a4 0 \uac1c' in c.stdout.decode())
 out['patched_empty']=check(b'',0)
 out['patched_byte_probes_passed']=sum(check(b'x'+bytes([i])+b'y\n\n',0 if i==10 or 32<=i<127 else 2) for i in range(256))
 # Closely model original GQ "drop_after_one" at parent scratch directory level, after opening fd.
 gate,read=gate_base,read_base
 folder=root/'scratch'
 sf.write_text(smi)
 ff=root/'od';ff.write_text("""#!/bin/bash
f=$(readlink /proc/self/fd/0)
case "$f" in "$TMPDIR"/gbthv1smi.*/a)
  mv -- "$TMPDIR" "$TMPDIR.displaced$CASE"
  : > "$TMPDIR" ;;
esac
exec /usr/bin/od "$@"
""");ff.chmod(0o755)
 for code,pre in [('native',''),('compat50','BASH_COMPAT=5.0\n')]:
  folder.mkdir()
  c=sh(pre+gate,CASE='busy',TMPDIR=str(folder))
  out[f'dropped_parent_{code}']=dict(rc=c.returncode,warning=bool(c.stderr),empty_claim='\uacc4\uc0b0 \ud504\ub85c\uc138\uc2a4 0 \uac1c' in c.stdout.decode())
  if folder.is_file():folder.unlink()
  else:break
  if code=='native':(root/'scratch.displacedbusy').rename(root/'native')
print(json.dumps(out,indent=2))
