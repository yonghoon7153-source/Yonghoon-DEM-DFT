#!/usr/bin/env python3
"""Usage python3 -B m3.py /path/to/5c183ed80 . No science values emitted."""
from pathlib import Path
import os, subprocess, sys, shutil, hashlib, tempfile, json, platform
root=Path(sys.argv[1]).resolve()
raw=Path("db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147")
child=Path("db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1")
tag='02_open_relax'
proof=raw/"legacy_parent_proof.json"; local=raw/"rerun_ledger.json"; shared=Path(".gb_relax_ledger.json")
env=dict(os.environ)
env.pop("GB_RELAX_LEDGER",None)
env.pop("GB_RELAX_LEDGER_TEST_ONLY",None)
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
expected_json_blob = "0db851dc92982264386527bc1ee487906d78d79f"  # read_relax.json at 5c183ed80
expected_stdout_blob = "c706a27386b14fb59540ed7a599cb61c749234ad"
record=root/raw.parent/"gbrlx010_402147_read_2026_12_15"
expect_json=(record/"read_relax.json").read_bytes()
expect_text=(record/"read_relax_stdout.txt").read_bytes()
assert blob(expect_json)==expected_json_blob and blob(expect_text)==expected_stdout_blob
result={"python":platform.python_version()}
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    shutil.copytree(root/raw,t/raw,ignore=shutil.ignore_patterns(proof.name,local.name,"stress_ledger.json"))
    tools=t/"tools/wad"
    tools.mkdir(parents=True)
    for name,prefix in [("gb_rigid_separation.py","03c1f8d5ef7ef907"),("gb_relax_parent_proofs.py","46d9eb58d1e2a730")]:
        src=root/"tools/wad"/name
        assert sha(src.read_bytes()).startswith(prefix)
        shutil.copyfile(src,tools/name)
    for dbref in ["dem_req03_gb_sep_010_398866","dem_req03_gb_sep_010_398866_read_2026_12_08"]:
        if (root/"db/raw"/dbref).is_dir():
            shutil.copytree(root/"db/raw"/dbref,t/"db/raw"/dbref)
    def cli(*cmd,override=False):
        e=dict(env)
        if override: e["GB_RELAX_LEDGER"]=str(t/"other.json")
        run=subprocess.run([sys.executable,"-B","tools/wad/"+("gb_relax_parent_proofs.py" if cmd[0]=="legacy" else "gb_rigid_separation.py"),*cmd],cwd=t,capture_output=True,env=e)
        if cmd[0]=="read":
            result[cmd[-1]+"_stdout_matches_committed_blob"]=run.stdout==expect_text
            result["stdout_sha256"]=sha(run.stdout)
        return run.returncode
    def issue(out,override=False):
        return cli("prepare","--rerun","--from",str(raw),"--tag",tag,"--out",str(out),override=override)
    result["read_rc"]=cli("read","--relax","--dir",str(raw),"--json","report.json")
    if (t/"report.json").is_file():
        b=(t/"report.json").read_bytes()
        def strip(x):
            if isinstance(x,dict): return {k:strip(v) for k,v in x.items() if k!="rmsd_A"}
            if isinstance(x,list): return [strip(v) for v in x]
            return x
        result["read_sha"]=sha(b)
        result["read_after_omitting_rmsd_A"]=sha(json.dumps(strip(json.loads(b)),sort_keys=True).encode())
        result["read_matches_committed_blob"]=b==expect_json
    result["proof_rc"]=cli("legacy","--dir",str(raw))
    result["issue_rc"]=issue(child)
    issued=[proof,local,shared]+[child/q.name for q in sorted((root/child).iterdir()) if q.is_file()]
    result["issued"]={q.name:dict(same=(root/q).read_bytes()==(t/q).read_bytes(),sha=sha((t/q).read_bytes())) if (t/q).is_file() else "missing" for q in issued}
    result["same_names"]=sorted(q.name for q in (t/child).glob("*"))==sorted(q.name for q in (root/child).glob("*"))
    result["second_rc"]=issue("dup")
    if result["issue_rc"]==0:
        for j,q in enumerate((local,shared,child/"manifest.json",proof)):
            b=(t/q).read_bytes()
            (t/q).unlink()
            result["missing_"+q.name]=issue("dup"+str(j))
            (t/q).write_bytes(b)
        (t/local).unlink()
        result["new_env_ledger_AND_missing_local_rc"]=issue("dup-env",True)
        result["override_left_outputs"]=[(t/x).exists() for x in ("other.json","dup-env",local)]
        env["GB_RELAX_LEDGER_TEST_ONLY"]="true"
        result["wrong_TEST_ONLY_rc"]=issue("dup-env-true",True)
        env["GB_RELAX_LEDGER_TEST_ONLY"]="1"
        result["explicit_test_switch_rc"]=issue("dup-env-1",True)
print(json.dumps(result,indent=2))
