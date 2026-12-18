"""Output only gate/identity information from GL synthetic-loader tests."""
import hashlib,json,sys,os,platform,re
from importlib.metadata import version
from pathlib import Path
import importlib.util
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rp=Path(sys.argv[1])
pkg=Path(importlib.util.find_spec('fairchem.core').origin).parent
r={"test_type":"CPU, synthetic checkpoint. fairchem genuine package. No production data.", "python":platform.python_version(),"packages":{k:version(k) for k in 'torch fairchem-core omegaconf hydra-core e3nn torchtnt huggingface-hub ase numpy'.split()},"package_sha256":{s:sha(pkg/s) for s in ['models/uma/Jd.pt','models/uma/common/quaternion/wigner_d_coefficients.pt','units/mlip_unit/predict.py','units/mlip_unit/api/inference.py','units/mlip_unit/utils.py','models/uma/nn/execution_backends.py']},'cases':{}}
for f in sorted(rp.glob("*/result.json")):
 z=json.loads(f.read_bytes())
 assert z['case']==f.parent.name and z['pkg_restored']
 e=z.get('evidence') or z.get('bound_evidence') or {}
 t={'made':z.get('made'),'pkg_restored':z['pkg_restored'],'conflict_count':len(z.get("conflicts") or []),'preseal_ok':(z.get('preseal') or {}).get('verify_ok'),'exception':(z.get('error') or '').split(':')[0] or None}
 for k in ('weights_match','weight_param_count','aux_package_loads','pre_eval_weights_verified','pre_seal_weights_verified'):
  if k in e:t[k]=e[k]
 if z['case']=='plain_dict_top': t['reason']=z['error']; t['predict_py_134']='predict.py' in str(z.get('tb')) and '134' in str(z.get('tb'))
 if z['case']=='positive_preseal':t["bind_dtypes"]=z.get('live_jd_dtypes_at_bind')
 r['cases'][z['case']]=t
assert len(r['cases'])==27
print(json.dumps(r,indent=2,ensure_ascii=False))
