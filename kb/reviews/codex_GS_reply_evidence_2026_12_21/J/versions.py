"""Independent pin history. Usage: python3 -IB J/versions.py SOURCE [GS0_SOURCE MERGED_SOURCE].
Second form reads 174bb61a4 and d29905e33. Supplying .md and .sh in place of a tree also works as in README."""
from pathlib import Path
import re,hashlib,sys,json,tempfile,shutil,subprocess
def sha(b):return hashlib.sha256(b).hexdigest()
def text(s):return sha(s.encode())
src=Path(sys.argv[1]).resolve()
rd='tools/wad/run_gb_theta_uma_kgy.sh'
md='kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md'
pd='kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md'
gen='tools/wad/theta_v1_kgy_pins.py'
card='db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json'
decs='db/governance/decisions.json'
out={}
def readver(label,doc,runner):
 s,c,j=re.findall(r"^\x60\x60\x60bash\n(.*?)^\x60\x60\x60",doc,re.S|re.M)
 pc=re.search(r"^PIN_CODE='([^']*)'",s,re.M).group(1)
 hv=text(pc+'\n')
 assert hv==re.search(r'^CODE_SHA=(.{64})$',c,re.M).group(1)
 run=sha(runner)
 assert pc.startswith(run+'  '+rd+'\n')
 assert run==re.search(r'^RUN_SHA=(.{64})$',c,re.M).group(1)
 assert len(pc.splitlines())==6
 hvtxt=re.search("^PIN_PATHS='([^']*)'",j,re.M).group(1)
 assert hvtxt==' '.join(x.split()[1] for x in pc.splitlines())
 out[label]=dict(submit=text(s),collect=text(c),judge=text(j),code_sha=hv,runner=run)
 if label=='4a09b2d70':
  for line in pc.splitlines():
   h,x=line.split('  ')
   assert sha((src/x).read_bytes())==h
  pin=re.search("^PIN_IN='([^']*)'",s,re.M).group(1)
  assert pin==re.search("^PIN_IN='([^']*)'",c,re.M).group(1)
  assert len(pin.splitlines())==19
  for line in pin.splitlines():
   h,x=line.split('  ')
   assert sha((src/'db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25'/x).read_bytes())==h
   assert sha((src/'db/raw/dem_req03_gb_sep_010_398866'/x).read_bytes())==h
  out['judge_inputs_equal']=19
 return s,c,j
def readroot(path):
 return (path/md).read_text(),(path/rd).read_bytes()
s,c,j=readver('4a09b2d70',*readroot(src))
if len(sys.argv)>=4:
 for commit,p in zip(['174bb61a4','d29905e33'],sys.argv[2:]):
  path=Path(p)
  if path.is_dir():d,b=readroot(path)
  else:d,b=Path(p+'_1').read_text(),Path(p+'_3').read_bytes()
  s0,c0,j0=readver(commit,d,b)
  if commit=='d29905e33':
   def nopins(x):return re.sub('⟪핀.*?⟪핀 끝⟫','',x,flags=re.S)
   out['merged_diff']=dict(same_after_pin_regions=[nopins(z)==nopins(y) for z,y in zip((s,c,j),(s0,c0,j0))])
   def normalized(x):
    return re.sub(r'(?m)^(?:  )? *(?:say|echo) "[^"\n]*제한 갈래 ✓.*$','',x)
   r=(src/rd).read_text()
   old=b.decode()
   def lines(txt):return [v.strip() for v in txt.splitlines() if v.strip() and not v.strip().startswith('#')]
   def part(s):return s.split('gpu_ok() {',1)[1].split('bind_ok() {',1)[0]
   out['gpu_ok_body_same_except_success_message']=lines(normalized(part(r)))==lines(normalized(part(old)))
   out['new_limit']=re.search('^UTIL_MAX=([0-9]+)',r,re.M).group(1)
   out['old_limit']=re.search('^UTIL_MAX=([0-9]+)',old,re.M).group(1)
did='D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off'
d,=[x for x in json.loads((src/decs).read_text())['decisions'] if x.get('id')==did]
a,=[v for k,v in json.loads((src/card).read_text()).items() if k.startswith('⏩_개정_6') and did in str(v)]
assert d['decision_state']=='active' and a['status'].split()[0]=='active'
out['amend6_active']=did
sys.path.insert(0,str(src/'tools/wad'))
import theta_v1_kgy_pins as g
x=g.build(str(src))
with tempfile.TemporaryDirectory() as td:
 base=Path(td)
 for f in (src/'tools/wad').glob("*.py"):
  target=base/f.relative_to(src)
  target.parent.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(f,target)
 for f in x['code']+[gen,md,card,decs,g.LEDGER_REL,g.GK_PINS_REL]+[g.SRC_REL+'/'+k for k in x['ins']+['SHA256SUMS','manifest.json']]:
  if not (src/f).is_file(): continue
  (base/f).parent.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(src/f,base/f)
 def call(flag):return subprocess.run([sys.executable,'-IB',str(base/gen),flag,'--repo',str(base)],capture_output=True).returncode
 out['temp_write']=call('--write')
 out['temp_check']=call('--check')
 out['byte_identical_after_write']=(src/md).read_bytes()==(base/md).read_bytes()
 if not out['byte_identical_after_write']:
  import difflib
  def fences(path):return [text(x) for x in re.findall(r"^\x60\x60\x60bash\n(.*?)^\x60\x60\x60",path.read_text(),re.S|re.M)]
  out['same_fence_hashes_after_write']=fences(src/md)==fences(base/md)
  out['delta']=[ln[:155] for ln in difflib.unified_diff((src/md).read_text().splitlines(),(base/md).read_text().splitlines(),n=0) if ln.startswith(('+','-','@'))][:15]
print(json.dumps(out,indent=2,ensure_ascii=False))
