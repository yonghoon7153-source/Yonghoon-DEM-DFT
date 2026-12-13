"""Run on a reviewed checkout. Only small synthetic inputs, public parsers and mock devices are used."""
from collections import defaultdict
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
import numpy as np

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "scripts"))
import suyoung_3d_wave1g as g
import suyoung_3d_am_benchmark as bm
import test_suyoung_3d_wave1g as fixtures

G = 1 << 30
out = {}
def cli(*args):
    stream = io.StringIO()
    with redirect_stdout(stream):
        rc = g.main([str(a) for a in args])
    return rc, json.loads(stream.getvalue())

def rcmd(*args):
    cp = subprocess.run([sys.executable,"-B","-X","utf8",str(root/"scripts"/"suyoung_3d_wave1g.py"),*map(str,args)],capture_output=True,encoding="utf8",check=False)
    return cp.returncode, json.loads(cp.stdout)

with tempfile.TemporaryDirectory() as scratch:
    d = Path(scratch)
    # The first case traverses the actual CLI in a separate interpreter with all terms supplied.
    ram_args = ["PREFLIGHT_RAM","--workload","12c_layer2"]
    lo_opts = ["--override-host-avail-bytes",80*G,"--override-cgroup-avail-bytes",64*G,"--override-slurm-limit-bytes",64*G,"--override-rss-bytes",2*G,"--override-rlimit-as-bytes",50*G,"--override-vmsize-bytes",36*G]
    rc, rec = rcmd(*ram_args,*lo_opts)
    assert rc==2 and rec["eff_avail_bytes"]==14*G
    out["RAM_as"] = [rc,rec["eff_avail_bytes"],rec["status"]]
    cases = {"slurm_44":{"slurm_limit_bytes":64*G,"current_rss_bytes":20*G},"at_floor":{"host_mem_avail_bytes":48*G},"one_byte_below":{"host_mem_avail_bytes":48*G-1},"missing_VmSize":{"rlimit_as_soft_bytes":50*G}}
    out["RAM_controls"]={}
    for name,kwargs in cases.items():
        with patch.object(g,"probe_live_ram_budget",return_value={"host_mem_avail_bytes":80*G,**kwargs}):
            rc,r=cli(*ram_args)
        assert rc==(0 if name=="at_floor" else 2)
        out["RAM_controls"][name]=[rc,r["eff_avail_bytes"],r["reasons"]]
    def fake_file(name,data):
        p = d / "files" / name.lstrip("/")
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(data,encoding="utf8")
        return p
    def fake_path(name):
        return d/"files"/str(name).lstrip("/")
    fake_file("proc/self/cgroup","0::/job\n")
    fake_file("sys/fs/cgroup/cgroup.controllers","memory\n")
    fake_file("sys/fs/cgroup/memory.max","max\n")
    fake_file("sys/fs/cgroup/job/memory.max",str(32*G))
    fake_file("proc/self/status","VmRSS: 0 kB\nVmSize: 0 kB\n")
    fake_file("proc/meminfo",f"MemAvailable: {80*G//1024} kB\n")
    for version in ("v2","v1"):
        if version=="v2":
            usage="sys/fs/cgroup/job/memory.current"
        else:
            fake_file("proc/self/cgroup","1:memory:/job\n")
            fake_file("sys/fs/cgroup/job/memory.max","max")
            fake_file("sys/fs/cgroup/memory/job/memory.limit_in_bytes",str(32*G))
            usage="sys/fs/cgroup/memory/job/memory.usage_in_bytes"
        for key,data in (("readable",str(4*G)),("missing_usage",None),("malformed_usage","unavailable"),("negative_usage","-1"),("fractional_usage","0.5")):
            if data is None: fake_path(usage).unlink()
            else: fake_file(usage,data)
            with patch.object(g,"Path",side_effect=fake_path),patch.dict(os.environ,{},clear=True),patch.object(g,"_read_rlimit_as_soft_bytes",return_value=None):
                rc,r=cli(*ram_args)
            out.setdefault("finite_cgroup32_"+version,{})[key]=[rc,r["eff_avail_bytes"],r["status"],r["reasons"]]
            assert rc==2 and r["status"]=="REFUSED_INSUFFICIENT_RAM"
            if key=="readable": assert r["eff_avail_bytes"]==28*G
            else: assert "cgroup_avail_invalid" in r["reasons"]
    low={"host_mem_avail_bytes":80*G,"cgroup_avail_bytes":64*G,"slurm_limit_bytes":64*G,"current_rss_bytes":2*G,"rlimit_as_soft_bytes":50*G,"current_virtual_bytes":36*G}
    guarded=d/"shape.npz"
    np.savez(guarded,nx=np.array([240]),lx_um=np.array([20.0]))
    r=g.compute_layer2_from_npz_w1g(guarded,d/"unused.json",ram_preflight_override=low)
    assert r["rc"]==2 and r["ram_preflight"]["eff_avail_bytes"]==14*G
    out["layer2_before_particle_fields"]=[r["rc"],r["status"]]
    # Enumerate the materialized members in the public Stage 1 evaluation path.
    names=["w1f_m3_mu25_v0025_10c_s101","w1g_m3_mu25_v0025_12c_s101","w1g_m3_mu25_v0025_10c_s202","w1g_m3_mu25_v0025_12c_s202"]
    records=[fixtures._make_valid_arm_receipt(n,tau2_g16=t) for n,t in zip(names,[5.5881,5.27,4.5,4.25])]
    base=root/"docs"/"data"/"suyoung_3d_wave1f_20261211"
    records[0]=g.attach_g0_tau2_from_w1f_aggregate(base/"tau2_geom16_all8.json",base/"return_402802"/"out"/(names[0]+".json"))
    p=d/"g1.npz"
    np.savez(p,z_after_load=np.array([records[1]["z_after_load_box"]]),se_pts_load=np.array([[0,0,0.3]]),am_pts_load=np.array([[0,0,0.4]]))
    records[1]["state_npz_sha256"]=g.sha256_file(p)
    args=["EVAL_STAGE1"]
    for i,rec in enumerate(records):
        f=d/f"g{i}.json";f.write_text(json.dumps(rec),encoding="utf8");args+=["--g"+str(i),f]
    ev=d/"e.json"; ev.write_text(json.dumps(fixtures._make_valid_g0_evidence()),encoding="utf8")
    args+=["--g1-npz",p,"--g0-evidence",ev,"--out",d/"decision.json"]
    with np.load(p) as archive:
        archive_type=type(archive)
    reads=[]
    read=archive_type.__getitem__
    def tracked(archive,key):
        reads.append(key)
        return read(archive,key)
    with patch.object(g,"probe_live_ram_budget",return_value=low) as budget,patch.object(archive_type,"__getitem__",tracked):
        rc,r=cli(*args)
    assert rc==2 and not r["stage2_eligible"] and budget.call_count==1 and not reads, (rc, r, reads, budget.call_count)
    out["stage1_floor_path_low_budget"]={"direct_preflight_rc":2,"available_GiB":14,"ram_probe_calls":budget.call_count,"NPZ_materializations":list(reads),"evaluation_rc":rc,"stage2_eligible":r["stage2_eligible"],"reasons":r.get("tech_reasons",[])}
    high={"host_mem_avail_bytes":80*G}
    with patch.object(g,"probe_live_ram_budget",return_value=high) as budget,patch.object(archive_type,"__getitem__",tracked):
        rc,r=cli(*args)
    assert rc==0 and r["stage2_eligible"] and budget.call_count==1, (rc, r, reads, budget.call_count)
    assert reads.count("se_pts_load")==reads.count("am_pts_load")==1
    out["stage1_floor_path_high_budget"]={"available_GiB":80,"ram_probe_calls":budget.call_count,"NPZ_materializations":list(reads),"evaluation_rc":rc,"stage2_eligible":r["stage2_eligible"]}
    # Audit the same public evaluator with a damaged but readable, rehashed NPZ.
    for variant in ("penetration_or_bad_height","missing","empty"):
        for key in ("am_pts_load","se_pts_load","z_after_load"):
            members={"z_after_load":np.array([records[1]["z_after_load_box"]]),"se_pts_load":np.array([[0,0,0.3]]),"am_pts_load":np.array([[0,0,0.4]])}
            if variant=="missing": del members[key]
            elif variant=="empty": members[key]=members[key][:0]
            else: members[key][...]=0.
            np.savez(p,**members)
            records[1]["state_npz_sha256"]=g.sha256_file(p)
            (d/"g1.json").write_text(json.dumps(records[1]),encoding="utf8")
            with patch.object(g,"probe_live_ram_budget",return_value=high):
                rc,r=cli(*args)
            published=json.loads((d/"decision.json").read_text(encoding="utf-8"))
            assert published==r
            if variant=="penetration_or_bad_height":
                assert rc==2 and not r["stage2_eligible"]
            out.setdefault("adjacent_npz_resealed",{}).setdefault(variant,{})[key]={"rc":rc,**{k:r.get(k) for k in ("mechanical_verdict","transport_verdict","stage2_eligible","tech_reasons")}}
    # Exercise the physical device selection API without querying hardware.
    rows="0, GPU-A, 24576, 22528\n1, GPU-B, 24576, 6144"
    def vram(dev,raw):
        return rcmd("PREFLIGHT_VRAM","--cells",12,"--device-id",dev,"--nvidia-smi-csv",raw)
    rr,vr=vram("1",rows)
    assert rr==2 and vr["assigned_free_mib"]==6144
    out["assigned_low"]=[rr,vr["assigned_free_mib"]]
    inverted="0, GPU-A, 24576, 1024\n1, GPU-B, 24576, 22528"
    rr,vr=vram("GPU-B",inverted)
    assert rr==2 and vr["assigned_free_mib"]==22528 and vr["producer_init_cap_gb"]==2.
    for mib in [9500,9600,22528]:
        code,mem=vram("GPU-B",inverted.replace("1024",str(mib)))
        out.setdefault("row0_sweep",{})[mib]=[code,mem["producer_init_cap_gb"],mem["field_floor_gib"]]
        assert code==(2 if mib==9500 else 0)
    # Stop the real parser before the engine on every role.
    parser_records={}
    class Parsed(Exception):pass
    def intercept(**kwargs):
        parser_records[kwargs["name"]]=[kwargs["cells_per_d_se"],kwargs["seed"],kwargs["max_load_steps"],kwargs["gpu_mem_gb"]]
        raise Parsed
    for name,spec in g.WAVE1G_REGISTERED_ARMS.items():
        if spec.get("reuse_pinned"):
            try:g.build_arm_cli_args(name,out_dir=d)
            except ValueError:out["G0_refused"]=True
            else:raise AssertionError("G0 accepted")
            continue
        with patch.object(bm,"run_am_3way_benchmark",intercept):
            try:bm.main(g.build_arm_cli_args(name,out_dir=d))
            except Parsed:pass
            else:raise AssertionError("parser failed")
        assert parser_records[name]==[spec["cells_per_d_se"],spec["seed"],600000,18.0]
    assert len(parser_records)==6
    out["registered_six"]=parser_records
    # Intercept the exact ti.init() call in the locked producer. No particle or device is allocated.
    class InitIntercept(Exception):pass
    class StubTi:
        cuda="cuda";cpu="cpu";f32="f32"
        def init(self,**kwargs):
            self.init_kwargs=kwargs
            raise InitIntercept
    stub=StubTi()
    state=defaultdict(lambda:1,pack={"am_centers_um":[],"am_radii_um":[]},grid_origin_shift_dx=[0,0,0],nx=240,ny=240,nz=216,dx=1/240,z_floor_base_cells=6,z_floor_box=6/240,z_lid_init=0.9)
    physical_mem_rows="24576,23552,1024\n24576,2048,22528"
    with patch.dict(sys.modules,taichi=stub),patch.object(bm,"prepare_shifted_3way_initial_state",return_value=state),patch.object(bm.s3d.subprocess,"check_output",return_value=physical_mem_rows) as mem_query,patch.dict(os.environ,{"CUDA_VISIBLE_DEVICES":"1"}):
        try:bm.main(g.build_arm_cli_args(names[1],out_dir=d))
        except InitIntercept:pass
        else:raise AssertionError("not intercepted")
    assert stub.init_kwargs["device_memory_GB"]==2.0
    out["blocked_GPU1_with_busy_GPU0"]={"assigned_device":"1","assigned_free_MiB":vr["assigned_free_mib"],"preflight_rc":rr,"GPU0_free_MiB":1024,"requested_device_memory_GB":18,"producer_ti_init_device_memory_GB":stub.init_kwargs["device_memory_GB"],"producer_query":mem_query.call_args.args[0],"production_steps":0}
print(json.dumps(out,indent=2,sort_keys=True))
