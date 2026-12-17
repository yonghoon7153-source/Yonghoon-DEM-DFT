"""Use the shipped test fixture via a trace point. No scientific outputs or production evaluation."""
import subprocess,sys,os,copy,json,contextlib,io,re
from pathlib import Path
root=Path(sys.argv[1]).resolve()
wad=root/"tools/wad"
sys.path.insert(0,str(wad))
import gb_theta_uma as g
assert g._sha(g.__file__).startswith("453321564222ef76")
sh=(wad/'run_gb_theta_uma_kgy.sh').read_text()
sealchk=sh.split("SEALCHK='",1)[1].split("'\nBINDPROBE=",1)[0]
doc=(root/'kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md').read_text()
sjs=re.findall("^SJ='(.*?)'$",doc,re.M|re.S)
assert len(sjs)==2 and sjs[0].splitlines()[1:]==sjs[1].splitlines()[1:]
r={}
class Finished(Exception): pass
def trace(f,e,v):
 if f.f_code is not g._selftest.__code__:return None
 if e!='line' or f.f_lineno!=3959:return trace
 sys.settrace(None)
 t=f.f_locals
 path=Path(t['T'])/'v1_uma_energies.json'
 for mode in ('normal','wrong_ledger','annotation_only','missing_aux','wrong_version','missing_ck','duplicate','driver_mismatch','driver_and_node_mismatch','uncommitted_ledger'):
  a=copy.deepcopy(t['sv']);k='a'*64
  led=Path(t['T'])/'gp_ledger.json'
  g.CKPT_LEDGER=str(led)
  if mode in ('wrong_ledger','annotation_only'): k='9'*64
  if mode=='annotation_only':a['annotation']={'checkpoint_sha256':k}
  if mode=='missing_aux':a['calc']['loaded_checkpoint_evidence']['aux_package_loads'].pop()
  if mode=='wrong_version':a['calc']['fairchem.core']='2.20.0'
  if mode=='missing_ck':del a['calc']['checkpoint_sha256']
  drv='d'*64
  if mode.startswith('driver'):a['driver_sha256']='1'*64
  node=a['driver_sha256'] if mode=='driver_and_node_mismatch' else drv
  if mode=='uncommitted_ledger':
   # Simulate the external pinned CK changing without changing our synthetic fixture.
   pass
  led.write_text(json.dumps({'기준_체크포인트':{'sha256':k,'bytes':1}}))
  h=g._seal(path,a)
  if mode=='duplicate':
   path.write_text('{"driver_sha256":"'+drv+'",'+path.read_text().split('{',1)[1]);h=g._sha(path)
   Path(str(path)+'.sha256').write_text(h+'  '+path.name+'\n')
  ok=lambda s,*args:subprocess.run([sys.executable,'-I','-c',s,str(path),*args],capture_output=True).returncode==0
  pinned='9'*64 if mode=='uncommitted_ledger' else k
  d={'runner_SEALCHK':ok(sealchk,pinned,drv),'collect_fields':ok(sjs[0],drv,pinned),'cloud_fields':ok(sjs[1],node,k)}
  try:g.v1_judge(str(path),h,t['cp'],t['rp_'],quiet=True,want_driver_sha=drv,want_ckpt_sha=pinned)
  except g.Refuse as x:d['judge_admits']=False;d['why']=str(x)[:85]
  else:d['judge_admits']=True
  r[mode]=d
 raise Finished
try:
 with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
  sys.settrace(trace)
  g._selftest()
except Finished:pass
finally:sys.settrace(None)
assert r
print(json.dumps(r,ensure_ascii=False,indent=2))
