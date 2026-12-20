"""GS offline marker and queue predicate checks. No real scheduler commands or remote actions."""
import sys,subprocess,hashlib,re,json
from pathlib import Path
p=Path(sys.argv[1])/'kb/projects'
files=['dem_req03_stage2_fetch_block_v2_2026_12_15.md','dem_req03_stage2_submit_blocks_v2_2026_12_15.md','dem_req03_gbrlx010r1_submit_block_2026_12_15.md','dem_req03_gbrlx111_preserve_block_2026_12_17.md','dem_req03_theta_v1_kgy_blocks_2026_12_16.md','dem_req03_theta_v1_kgy_precheck_2026_12_18.md']
ex='ba381f6618699818 cfc1197b98d7784b 6a5695e56e9ca49c 48255005215b2b79 845c7f4960b92b87 c382d2de11c1db4e 331538d71971cdf2 9a5819908f2797a4 e9afa7f01c6d5a07'.split()
d={}
for f in files:
 for i,b in enumerate(re.findall(r'^\x60\x60\x60bash\n(.*?)^\x60\x60\x60',(p/f).read_text(),re.M|re.S)):
  h=hashlib.sha256(b.encode()).hexdigest()
  assert h.startswith(ex[len(d)])
  r={'sha256':h,'mentions_FETCH_HEAD_including_echo':bool(re.search(r'(?<!\w)FETCH_HEAD(?!\w)',b)),'uses_TEST_ONLY':'GB_RELAX_LEDGER_TEST_ONLY' in b}
  if 'submit_block' in f:
   g=next(x for x in b.splitlines() if 'case ' in x and '$SQ' in x and 'gbrlx' in x)
   g=g.strip().removeprefix('&& ').removesuffix('\\').rstrip()
   assert 'sbatch' not in g and 'squeue' not in g
   r['queue_continues_with_grep_error']={}
   for case,txt in dict(none='',running='gbrlx111',r1='x\ngbrlx010r1',probe='r0p123\nx',other='abcgbrlx111').items():
    a=subprocess.run(['bash','--noprofile','--norc','-c','grep(){ return 2; }; SQ="$1"; '+g,'probe',txt],capture_output=True)
    r['queue_continues_with_grep_error'][case]=a.returncode==0
  d[f+'#'+str(i)]=r
assert len(d)==9
print(json.dumps(d,indent=2))
