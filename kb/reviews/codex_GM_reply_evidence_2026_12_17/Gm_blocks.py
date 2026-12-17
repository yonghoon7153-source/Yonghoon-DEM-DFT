"""Run single, isolated grammar checks from pinned submit and collection blocks, never a job."""
from pathlib import Path
import re,subprocess,json,sys,tempfile,hashlib
r=Path(sys.argv[1])/'kb/projects'
names=['dem_req03_stage2_fetch_block_v2_2026_12_15.md','dem_req03_stage2_submit_blocks_v2_2026_12_15.md','dem_req03_gbrlx010r1_submit_block_2026_12_15.md','dem_req03_theta_v1_kgy_blocks_2026_12_16.md']
d=[(r/p).read_text() for p in names]
cc={}
for i,idx in [(0,0),(1,0),(1,1),(2,0),(3,0),(3,1)]:
 s=re.findall(r'^\x60\x60\x60bash\n(.*?)^\x60\x60\x60',d[i],re.M|re.S)[idx]
 assert 'B=claude/evac-2026-12-16' in s
 cc[names[i]+'_'+str(idx)]={'sha256':hashlib.sha256(s.encode()).hexdigest(),'old_branch':'friendly-meitner' in s,'fetch_B':s.count('fetch -q origin "$B"'),'push_literal_B':s.count('push origin HEAD:refs/heads/$B')}
out={'blocks':cc,'queue':{}}
for i,line in [(1,113),(2,142)]:
 gate=d[i].splitlines()[line-1].strip().removesuffix('\\').strip().removeprefix('&& ')
 assert 'grep -qE' in gate and 'sbatch' not in gate and 'squeue' not in gate
 tests={}
 for mode,cmd in [('normal',''),('grep_error','grep(){ return 2; }; '),('normal_empty','SQ=; ')]:
  a=subprocess.run(['bash','--noprofile','--norc','-c','SQ=gbrlx111; '+cmd+gate],capture_output=True)
  tests[mode+'_gate_continues']=a.returncode==0
 out['queue'][names[i]]=tests
scan=d[3].split("RX='",1)[1].split("'\n{ ( TD=",1)[0]
with tempfile.TemporaryDirectory() as t:
 root=Path(t); f=root/'run.log'; h=str(root/'demo-home')
 cases={}
 for tag,z in [('legitimate','run_gb_theta_uma_kgy.sh'),('adjacent','run_gb_theta_uma_kgy.sh _kgy'),('bare','kgy'),('prefix','run_gb_theta_uma_kgy.shx'),('prefix_user','id_run_gb_theta_uma_kgy.sh'),('other_ipv6','[2001:db8::9]'),('listed_ipv6','[2001:db8::7]')]:
  f.write_text(z)
  a=subprocess.run([sys.executable,'-I','-c',scan,'scan',h,h,h,'kgy','synthetic-host','2001:db8::7',str(f)],capture_output=True)
  cases[tag]=a.returncode
 out['tool_name_exception_scan_rc']=cases
print(json.dumps(out,indent=2))
