#!/usr/bin/env python3
"""python3 -B proof.py /path/to/5c183ed80 . Synthetic runner receipts and local copies only."""
from pathlib import Path
import os,sys,tempfile,hashlib,json,io,contextlib,shutil
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/"tools/wad"))
import gb_rigid_separation as g, gb_relax_parent_proofs as p
sha=lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
assert sha(g.__file__).startswith("03c1f8d5ef7ef907") and sha(p.__file__).startswith("46d9eb58d1e2a730")
tag="02_open_relax"
report={"python":sys.version.split()[0]}
def fixture(t,n,change=lambda s:s,rc=0):
    d=t/n/"gbrlx110_888"
    d.mkdir(parents=True)
    (d/"PSEUDO_SHA256").write_text(g._pseudo_text())
    (d/"done.txt").write_text(f"RC={rc} WALL_S=5\n")
    inp=d/(tag+".in")
    shutil.copyfile(root/"db/inputs/dem_req03_gb_relax_2026_12_08/110_0.47/04_open_relax.in",inp)
    out=d/(tag+".out")
    s=change(p._fake_out(tag,"/fictional/work/ibb_jobs/gbrlx110_888/pseudo_local")+"     number of atomic types = 4\n")
    out.write_text(s)
    raw=sha(out)
    rec=d/(tag+(".postcheck" if rc else ".receipt"))
    content=[f"STEP={tag}",f"RC={rc}"]+(["POSTCHECK=ok"] if rc else [])
    for k,v in [("IN",inp),("PP",d/"PSEUDO_SHA256"),("OUT",out)]:
        content.append(k+"_SHA256="+sha(v))
    content.append("RUNTIME_SHA256="+g.RUNTIME_LIB_SHA256)
    rec.write_text("\n".join(content)+"\n")
    out.write_text(s.replace("/fictional","~"))
    red=sha(out)
    proof=d/p.REDACTION_PROOF_FILE
    proof.write_text(f"SCHEMA={p.REDACTION_SCHEMA}\nJOB=888 gbrlx110\nBOUND {rec.name} OUT_SHA256 {out.name} raw={raw} red={red}\n")
    p._reraw(d)
    return d,rec,out,proof
def ok(d):
    return g._check_runner_status(str(d),[tag])["pass"] is True
def diag(d):
    with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
        return p.main(["redaction","--dir",str(d)])
def alter(f,a,b):
    content=f.read_text()
    assert a in content
    f.write_text(content.replace(a,b))
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    d,r,o,f=fixture(t,"valid")
    report["valid"]=ok(d)
    report["diag_rc"]=diag(d)
    report["diag_no_receipt_rc"]=diag(t)
    assert report["valid"] and report["diag_rc"]==0
    (d/"stress_ledger.json").write_text("{}")
    (d/"rerun_ledger.json").write_text("{}")
    report["allowed_later"]=ok(d)
    (d/p.LEGACY_PROOF_FILE).write_text("{}")
    report["stale_legacy_rejected"]=not ok(d) and diag(d)==2
    for n,change in [
        ("double_space_wrong_job", lambda s:s.replace("PseudoPot. #","PseudoPot.  #").replace("_888/","_777/")),
        ("another_job",lambda s:s.replace("_888/","_777/")),
        ("dotdot",lambda s:s.replace("/pseudo_local/","/other/../pseudo_local/")),
        ("relative",lambda s:s.replace("/fictional/","relative/")),
        ("missing_headers",lambda s:s.replace("PseudoPot.","Missing.")),
        ("ntyp_mismatch",lambda s:s.replace("types = 4","types = 3")),
        ("wrong_file",lambda s:s.replace("cl_pbe_v1.4.uspp.F.UPF","OTHER.UPF")),
        ("duplicate_element",lambda s:s.replace("for Li ","for Cl ")),
        ("cross_file",lambda s:s.replace("cl_pbe_v1.4.uspp.F.UPF","li_pbe_v1.4.uspp.F.UPF")),
        ("wrong_md5",lambda s:s.replace(p.CANONICAL_PP_MD5["cl_pbe_v1.4.uspp.F.UPF"],"0"*32))]:
        d,r,o,f=fixture(t,n,change)
        report[n+"_accepted"]=ok(d)
    for n in ["wrong_job","raw_equal_red","step","outside_symlink","edited"]:
        d,r,o,f=fixture(t,n)
        if n=="wrong_job": alter(f,"JOB=888","JOB=777")
        if n=="raw_equal_red":
            raw=f.read_text().split(" raw=")[1].split()[0]
            alter(f,raw,sha(o))
        if n=="step": alter(r,"STEP="+tag,"STEP=03_OTHER")
        if n=="outside_symlink":
            q=t/"synthetic.out"
            o.rename(q)
            o.symlink_to(q)
        if n=="edited": o.write_text(o.read_text()+"late\n")
        p._reraw(d)
        report[n+"_rejected"]=not ok(d) and diag(d)==2
    for rc in (0,4):
        d,r,o,f=fixture(t,"legacy"+str(rc),rc=rc)
        (d/g.LEGACY_COLLECT_FILE).write_text("old runner\n")
        if rc: (d/"done.txt").write_text("RC=0 WALL_S=5\n")
        report[r.suffix+"_legacy_here"]=[g._check_runner_status(str(d),[tag],legacy_proof=x)["mode"] for x in [None,str(f)]]
    # Assemble all planned here-tags with actual sealed inputs + synthetic receipt and output.
    ct="01_gb_relax"
    orig=root/"db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147"
    pp_root=root/"db/inputs"
    for job,job_src in [("gbrlx111", "dem_req03_gb_relax_2026_12_08/111_0.45"),
                    ("gbrlx110","dem_req03_gb_relax_2026_12_08/110_0.47"),
                    ("gbrlx010r1","dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1")]:
        d=t/"jobs"/(job+"_888")
        shutil.copytree(pp_root/job_src,d)
        (d/"done.txt").write_text("RC=0 WALL_S=5\n")
        lines=["SCHEMA="+p.REDACTION_SCHEMA,"JOB=888 "+job]
        tags=[]
        for inp in sorted(d.glob("*.in")):
            own=inp.stem
            tags.append(own)
            o=d/(own+".out"); receipt=d/(own+".receipt")
            txt=p._fake_out(own,"/fictional/work/ibb_jobs/"+job+"_888/pseudo_local")+"     number of atomic types = 4\n"
            o.write_text(txt)
            raw=sha(o)
            receipt.write_text(f"STEP={own}\nRC=0\nIN_SHA256={sha(inp)}\nPP_SHA256={sha(d/'PSEUDO_SHA256')}\nOUT_SHA256={raw}\nRUNTIME_SHA256={g.RUNTIME_LIB_SHA256}\n")
            o.write_text(txt.replace("/fictional","~"))
            lines.append(f"BOUND {receipt.name} OUT_SHA256 {o.name} raw={raw} red={sha(o)}")
        (d/p.REDACTION_PROOF_FILE).write_text("\n".join(lines)+"\n")
        p._reraw(d)
        man=json.loads((d/"manifest.json").read_bytes())
        carried=[]
        if job=="gbrlx010r1":
            cc=t/orig.relative_to(root)
            shutil.copytree(orig,cc)
            held=g._repo_root
            g._repo_root=lambda:str(t)
            carried=[(ct,str(cc),str(cc/(ct+".in")),str(cc/(ct+".out")))]
        o=g._check_runner_status(str(d),tags,carried_checks=carried,man=man)
        report[job]={"receipts":o['receipts'],"pass":o["pass"],"proof_diag":diag(d)}
        if carried:
            g._repo_root=held
    g._repo_root=lambda:str(t)
    a=cc
    cin=a/(ct+".in")
    cout=a/(ct+".out")
    pp=sha(a/"PSEUDO_SHA256")
    child=json.loads((root/"db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1/manifest.json").read_bytes())
    m={"job_id":g.LEGACY_010_JOB_ID,"job_name":g.LEGACY_010_JOB_NAME,
       "parent_inputs_sha256_file_sha256":sha(a/"SHA256SUMS"),"parent_pseudo_sha256":pp,
       "parent_chain_log_sha256":sha(a/"chain.log"),"parent_done_sha256":sha(a/"done.txt")}
    legacy=t/"manual.json"
    legacy.write_text(json.dumps(dict(**m,sacct_line="402147|gbrlx010|FAILED|4:0",carried_outputs_sha256={ct:sha(cout)},
        carried_step_success={ct:dict(**m,step_rc=0,in_sha256=sha(cin),out_sha256=sha(cout))})))
    d,r,o,f=fixture(t,"child")
    def carry(manual):
        status=g._check_runner_status(str(d),[tag],legacy_proof=str(legacy) if manual else None,carried_checks=[(ct,str(a),str(cin),str(cout))],man=child)
        return status["pass"],status["receipts"].get("carried:"+ct,"").split("(")[0]
    for n in ["clean",".postcheck",".receipt","_other.postcheck","_other.receipt","_broken.postcheck","_broken.receipt"]:
        q=a/(ct+n)
        if "_broken" in n: q.symlink_to(t/"missing")
        elif n!="clean": q.write_text(f"STEP={ct}\nRC=4\n")
        report["legacy_carry_"+n]={"automatic":carry(False),"explicit":carry(True)}
        if n!="clean": q.unlink()
print(json.dumps(report,indent=2))
