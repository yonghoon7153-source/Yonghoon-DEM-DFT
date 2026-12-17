"""Exercise documented checks at the exact point the original selftest has a valid synthetic V1 fixture. No source edits."""
import subprocess,sys,hashlib,os,copy,json,contextlib,io
from pathlib import Path
root=Path(sys.argv[1]).resolve()
wad=root/"tools/wad"
sys.path.insert(0,str(wad))
import gb_theta_uma as g
assert g._sha(g.__file__).startswith("7f41224640d61210")
sh=(wad/'run_gb_theta_uma_kgy.sh').read_text()
sealchk=sh.split("SEALCHK='",1)[1].split("'\nBINDPROBE=",1)[0]
doc=(root/'kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md').read_text()
gr=[l.split('&& grep -qF ')[1].split(' || ')[0] for l in doc.splitlines() if '&& grep -qF ' in l and 'checkpoint_sha256' in l and '"$D/' in l]
assert len(gr)==1
r={}
class Finished(Exception): pass
def trace(f,e,v):
 if f.f_code is not g._selftest.__code__:return None
 if e!='line' or f.f_lineno!=3862:return trace
 sys.settrace(None)
 t=f.f_locals
 path=Path(t['T'])/'v1_uma_energies.json'
 for mode in ('normal','wrong_ledger','conflicting_annotation','missing_aux','wrong_version'):
  a=copy.deepcopy(t['sv']);k='a'*64
  if mode in ('wrong_ledger','conflicting_annotation'): k='9'*64
  if mode=='conflicting_annotation':a['annotation']={'checkpoint_sha256':k}
  if mode=='missing_aux':a['calc']['loaded_checkpoint_evidence']['aux_package_loads'].pop()
  if mode=='wrong_version':a['calc']['fairchem.core']='2.20.0'
  h=g._seal(path,a)
  d={'bind_report':g.v1_bind_probe_report(a['calc'],k)[0],
  'runner_SEALCHK':subprocess.run([sys.executable,'-I','-c',sealchk,str(path),k]).returncode==0,
  'cloud_ck_line':subprocess.run(['bash','-c','grep -qF '+gr[0]],env={'PATH':'/usr/bin:/bin','D':str(path.parent),'CK':k}).returncode==0}
  try:
   g.v1_judge(str(path),h,t['cp'],t['rp_'],quiet=True)
  except g.Refuse as x:d['offline_admits']=False;d['why']=str(x)[:90]
  else:d['offline_admits']=True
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
