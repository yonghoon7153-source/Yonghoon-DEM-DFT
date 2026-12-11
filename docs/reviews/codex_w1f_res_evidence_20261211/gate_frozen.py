"""CPU-only gate replay. Run from the review checkout with the script path."""
from copy import deepcopy
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path("scripts").resolve()))
import suyoung_3d_wave1f as f

data = Path("docs/data/suyoung_3d_wave1f_20261211")
rawdir = data / "return_402802/out"
names = [
    "w1f_gpu_bitcheck_legacy_8c_s101", "w1f_m3_mu25_v0025_8c_s101",
    "w1f_m3_mu25_v00125_8c_s101", "w1f_m3_mu25_v0025_10c_s101",
    "w1f_m3_mu25_v0025_8c_shxy", "w1f_m3_mu25_v0025_8c_s202",
    "w1f_m3_mu25_v0025_8c_s303", "w1f_m3_mu25_v0025_6c_s101",
    "w1f_m3_mu00_v0025_8c_s101",
]
tool = Path("scripts/suyoung_3d_wave1f.py")
agg = json.loads((data / "tau2_geom16_all8.json").read_bytes())
arm = [json.loads((rawdir / (nm + ".json")).read_bytes()) for nm in names]
validation = [f.validate_w1f_arm_receipt(rec) for rec in arm]
assert not any(validation)
for i in range(1,9):
    arm[i]["tau2_geom16"] = agg["derived"][names[i]]
    assert not f._check_arm_mechanical(arm[i])[0]

apis = {"qs": f.evaluate_w1f_qs(arm[1], arm[2]),
        "grid_shift": f.evaluate_w1f_grid_shift(arm[1], arm[3], arm[4], arm7_6c=arm[7]),
        "seeds": f.evaluate_w1f_seeds(arm[1], arm[5], arm[6])}
audit = {}
with tempfile.TemporaryDirectory() as tmp:
    wd = Path(tmp)
    for i in range(1,9):
        (wd / str(i)).write_bytes(json.dumps(arm[i], ensure_ascii=True, allow_nan=False).encode())
    cmds = {"qs": ["--arm1", wd/"1", "--arm2", wd/"2"],
            "grid_shift": ["--base",wd/"1","--refined",wd/"3","--shifted",wd/"4","--arm6c",wd/"7"],
            "seeds": ["--arms",wd/"1",wd/"5",wd/"6"]}
    for k, fn in apis.items():
        out = wd/(k+".json")
        cmd = [sys.executable, "-B", str(tool), "EVAL_W1F_"+k.upper(), *[str(x) for x in cmds[k]], "--out", str(out)]
        run = subprocess.run(cmd, capture_output=True,
                             env={**os.environ, "PYTHONIOENCODING":"utf-8","CUDA_VISIBLE_DEVICES":""})
        assert run.returncode == 0
        observed = out.read_bytes()
        sealed = (data/("eval_w1f_"+k+".json")).read_bytes()
        obj = json.loads(observed)
        assert obj == fn and obj == json.loads(sealed)
        audit[k] = {"rc":run.returncode, "api_and_cli_and_seal_exact_json":True,
                    "bytes_equal":observed==sealed, "bytes_equal_after_lf_normalization":observed.replace(b"\r\n",b"\n")==sealed.replace(b"\r\n",b"\n"),
                    "sha256_cli_lf":sha256(observed.replace(b"\r\n",b"\n")).hexdigest(),
                    "sha256_seal":sha256(sealed).hexdigest(),
                    "verdicts":[fn["mechanical_verdict"],fn["transport_verdict"]],
                    "tech_reasons":fn["tech_reasons"],"mech_reasons":fn["mech_reasons"],"transport_reasons":fn["transport_reasons"]}

controls={}
for nm,i,key,relative,delta,reg,documented in (
    ("QS_phi",2,"phi_deformed_j_load",False,0.015,.01,.02),
    ("QS_tau",2,"tau2_geom16",True,0.07,.05,.10),
    ("refinement_phi",3,"phi_deformed_j_load",False,0.015,.01,.02),
    ("shift_xy_tau",4,"tau2_geom16",True,0.07,.05,.10)):
    replacement = deepcopy(arm[i])
    if relative:
        replacement[key][key] = float(Decimal(str(arm[1][key][key]))*(1-Decimal(str(delta))))
    else:
        replacement[key] = float(Decimal(str(arm[1][key]))+Decimal(str(delta)))
    if i==2:
        ret = f.evaluate_w1f_qs(arm[1], replacement)
    else:
        ret = f.evaluate_w1f_grid_shift(arm[1], replacement if i==3 else arm[3],
                                      replacement if i==4 else arm[4], arm7_6c=arm[7])
    reasons = ret["transport_reasons" if relative else "mech_reasons"]
    assert reg < delta < documented and ret["transport_verdict" if relative else "mechanical_verdict"]=="SCIENTIFIC_HOLD" and reasons
    controls[nm] = {"probe_delta":delta,"preregistered_exclusive_limit":reg,"readme_exclusive_limit":documented,
                    "frozen_reasons":reasons,"readme_standalone_metric_would_pass":True}
print(json.dumps({"frozen_tool_sha256":sha256(tool.read_bytes()).hexdigest(),
                  "receipt_validation_without_external_npz":validation,"gates":audit,
                  "readme_threshold_positive_controls":controls}, ensure_ascii=True, indent=2,sort_keys=True))
