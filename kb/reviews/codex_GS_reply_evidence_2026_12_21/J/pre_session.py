"""Isolate the shipped sleep-as-pw.x cases in their own session on Linux.
Only pgrep's scope in the mock PATH changes. The actual precheck text stays pinned."""
from pathlib import Path
import sys,os,subprocess,tempfile,hashlib,re,json
repo=Path(sys.argv[1]).resolve()
script=repo/'tools/wad/test_theta_v1_kgy_precheck.sh'
doc=repo/'kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md'
s=script.read_text()
assert hashlib.sha256(script.read_bytes()).hexdigest().startswith('a4ff64820b9e3a9e')
tag='cp "$(command -v sleep)" "$T/qbin/pw.x"'
assert s.count(tag)==1
s=s.replace(tag,tag+"""
cat > "$FB/pgrep" <<'EOF'
#!/bin/bash
exec /usr/bin/pgrep -s 0 "$@"
EOF
chmod +x "$FB/pgrep"
""")
res={}
for mode in ('selftest','mutate'):
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp)/'mock/test'
  p.mkdir(parents=True)
  (p/'test.sh').write_text(s)
  args=['bash','test.sh']+(['--mutate'] if mode=='mutate' else [])
  x=subprocess.run(args,cwd=p,env={'HOME':temp,'TMPDIR':temp,'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','DOC':str(doc),'PRECHECK_NS':'1'},capture_output=True,start_new_session=True,text=True,timeout=300)
  res[mode]={'rc':x.returncode,'last':x.stdout.strip().splitlines()[-1:],'failures':re.findall(r'✗ (\w+)',x.stdout)}
  print(mode,res[mode],file=sys.stderr)
print(json.dumps(res,ensure_ascii=False,indent=2))
