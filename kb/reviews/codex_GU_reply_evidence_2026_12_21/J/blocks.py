"""GU block SHA and marker checks. No real scheduler commands or remote actions."""
import sys,subprocess,hashlib,re,json
from pathlib import Path
p=Path(sys.argv[1])/'kb/projects'
files=['dem_req03_stage2_fetch_block_v2_2026_12_15.md','dem_req03_stage2_submit_blocks_v2_2026_12_15.md','dem_req03_gbrlx010r1_submit_block_2026_12_15.md','dem_req03_gbrlx111_preserve_block_2026_12_17.md','dem_req03_theta_v1_kgy_blocks_2026_12_16.md','dem_req03_theta_v1_kgy_precheck_2026_12_18.md']
ex='b940f561ac8b974b b0903319a929267e cfc1197b98d7784b 6a5695e56e9ca49c 48255005215b2b79 845c7f4960b92b87 801c2c20fc9261da 2f4e2bc8dea73e93 c0e6cc973a3afdec 86ec08ab97ef187c 899dd027ce9b9245'.split()
d={}
for f in files:
 for i,b in enumerate(re.findall(r'^\x60\x60\x60bash\n(.*?)^\x60\x60\x60',(p/f).read_text(),re.M|re.S)):
  h=hashlib.sha256(b.encode()).hexdigest()
  assert h.startswith(ex[len(d)])
  r={'sha256':h,'mentions_FETCH_HEAD_including_echo':bool(re.search(r'(?<!\w)FETCH_HEAD(?!\w)',b)),'uses_TEST_ONLY':'GB_RELAX_LEDGER_TEST_ONLY' in b}
  d[f+'#'+str(i)]=r
assert len(d)==11
print(json.dumps(d,indent=2))
