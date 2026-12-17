"""Print hashes over the full byte sequences of synthetic CLI channels. No real evaluation data."""
import sys, tempfile, hashlib, json, subprocess
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,"scripts")
import suyoung_3d_wave1h as h
import suyoung_3d_wave1g as g
import test_suyoung_3d_wave1h as t
old="fcfa559fead96bd88b6beea67652a695c54a4f2063683b0c546976b6dbe99654"
new="62ed52e15562b1df7e56f00b5d0989cd799e8d1bcc6f183132c85d17ddb52a86"
def sha(b):return hashlib.sha256(b).hexdigest()
def mask(b):return b.replace(new.encode(),old.encode()).replace(b'"v0.8"',b'"v0.7"')
p=h.build_wave1h_plan()
assert p["tool_version"]=="v0.7"
print("plan",h.wave1h_plan_sha256(),sha(g._canon_json(dict(p,tool_version="v0.8")).encode()))
print("vocab",len(h.WAVE1H_REASON_CODES),len(h.WAVE1H_REASON_SCOPES),sha(json.dumps([sorted(h.WAVE1H_REASON_CODES),sorted(h.WAVE1H_REASON_SCOPES)]).encode()))
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    av,pins,paths=t._cli_full_setup(h,root)
    manifest=root/"manifest.sha256"
    saved=manifest.read_bytes().replace(b"code_v02/",b"code_v07/")
    out=root/"eval.json"
    detail=h._detail_path(out)
    src=[root/("h%d_rec.json"%i) for i in (1,2)]
    originals=[f.read_bytes() for f in src]
    def run(tag,changes,want):
        argv=av.copy()
        manifest.write_bytes(saved)
        for f,b in zip(src,originals): f.write_bytes(b)
        for i,key,tok in changes:
            if key=="manifest07":
                manifest.write_bytes(saved.replace(new.encode(),old.encode()))
            elif key=="id":
                argv[argv.index("--run-id")+1]="?"
            elif key=="cut":
                src[i].write_bytes(b"{")
            else:
                obj=json.loads(src[i].read_bytes())
                obj[key]="REPLACE"
                src[i].write_text(json.dumps(obj).replace('"REPLACE"',tok))
        out.write_bytes(b"STALE")
        detail.write_bytes(b"STALE")
        rc,so,se,ex=t._run_main_both(h,argv)
        assert ex is None,(tag,ex)
        pub=json.loads(out.read_bytes())
        assert rc==json.loads(so)["rc"]
        assert pub["physics_result"] is pub["stage3_go"] is pub["three_dimensional_go"] is False
        assert pub["contact_area_role"]=="diagnostic_only" and not pub["contact_area_gated"]
        assert b"STALE" not in detail.read_bytes()
        if rc==2:assert not pub["both_go"] and pub["numbers_withheld"]
        if want is not None:assert rc==want,(tag,rc,pub["tech_reasons"])
        if tag=="manifest07" and h.WAVE1H_TOOL_VERSION=="v0.8":
            assert "manifest:manifest_tool_mismatch" in pub["tech_reasons"]
            assert not any("adopted_tools_not_running_tool" in e for e in pub["tech_reasons"])
        parts=[so.encode(),se.encode(),out.read_bytes(),detail.read_bytes()]
        print(tag,rc,pub["mechanical_verdict"],pub["transport_verdict"],pub["tech_reasons"],*[sha(mask(b)) for b in parts])
    with patch.object(h,"WAVE1H_REUSE_12C",pins),patch.object(g,"probe_live_ram_budget",return_value=t.RAM):
        run("ok",[],0)
        for j in range(2):
            for key,tok,rc in [("ke_am_over_wext_target","-1e-400",2),("ke_am_over_wext_target","0.01",None),
                    ("ke_am_over_wext_target","0.009999",0),("nonfinite_count",'"0.9"',2),
                    ("voxel_unload",'"u"',0),("voxel_unload",'{"fv_converged":true,"se_percolating":false}',0),
                    ("voxel_unload",'{"fv_converged":true,"fv_converged":false}',2),
                    ("voxel_load",'"u"',2),("cut","",2)]:
                run(f"h{j+1}:{key}:{tok}",[(j,key,tok)],rc)
        run("both",[(0,"nonfinite_count",'"0"'),(1,"ke_se_over_wext_target","1e-400")],2)
        run("badid",[(0,"id",None)],2)
        run("manifest07",[(0,"manifest07",None)],2 if new.encode() in saved else 0)
    for tail in [[],["--help"],["--check-w1h"],["EVAL_W1H","--help"],["VERIFY_REUSE"],["--bad"]]:
        sub=subprocess.run([sys.executable,"-B","scripts/suyoung_3d_wave1h.py",*tail],capture_output=True)
        print("sub",tail,sub.returncode,sha(mask(sub.stdout)),sha(mask(sub.stderr)))
