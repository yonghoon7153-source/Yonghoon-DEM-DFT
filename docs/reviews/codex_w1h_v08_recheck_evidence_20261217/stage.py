"""Only export the specified tool, control inputs and public probes. No broad checkout."""
from pathlib import Path
import hashlib, io, os, sys, subprocess as sp, shutil
os.environ.update(GIT_NO_LAZY_FETCH='1',GIT_ALLOW_PROTOCOL='file')
sys.stdout.reconfigure(newline='\n')
dest=Path(sys.argv[1]).resolve()
assert Path.cwd().resolve() not in (dest,*dest.parents)
def git(*a): return sp.check_output(["git","-c","safe.directory="+Path.cwd().as_posix(),*a])
g="docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783"
f="docs/data/suyoung_3d_wave1f_20261211"
r="docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215"
test="scripts/test_suyoung_3d_wave1h.py"
files=["scripts/"+s+".py" for s in ("suyoung_3d_wave1h","test_suyoung_3d_wave1h","suyoung_3d_wave1g","suyoung_3d_am_benchmark","suyoung_3d_stage4_dev","additives")]
files+=[r+"/preregistration_draft.md",f+"/tau2_geom16_all8.json",f+"/return_402802/out/w1f_m3_mu25_v0025_10c_s101.json"]
for name in ("10c_s202","12c_s101","12c_s202"):
    for pref in ("out_wave1g/","post_stage1/t16_"):
        files.append(f"{g}/{pref}w1g_m3_mu25_v0025_{name}.json")
for prefix,names in [
   ("docs/reviews/codex_w1h_v07_recheck_evidence_20261216","fields nested pipes"),
   ("docs/reviews/codex_w1h_v04_recheck_evidence_20261216","probe boundary"),
   ("docs/reviews/codex_w1h_v06_recheck_evidence_20261216","api cli red_launch"),
   ("docs/reviews/codex_w1h_v05_recheck_evidence_20261216","numeric_cases streams prior binding compare"),
   (r+"/v05_fix_evidence_20261216","count_boundaries trace_gate_reads"),
   ("docs/reviews/codex_w1h_fix_recheck_evidence_20261215","verify")]:
    files.extend(prefix+"/"+name+".py" for name in names.split())
for folder,ref in [("v07","55fb4ba53"),("v08","d9191cc18")]:
    tree=dest/folder
    assert not tree.exists()
    buf=io.BytesIO(sp.check_output(["git","-c","safe.directory="+Path.cwd().as_posix(),"cat-file","--batch"],input="".join(ref+":"+p+"\n" for p in files).encode()))
    for name in files:
        header=buf.readline().split()
        assert len(header)==3 and header[1]==b"blob",name
        data=buf.read(int(header[2]))
        assert buf.read(1)==b"\n"
        assert hashlib.sha1(b"blob "+header[2]+b"\0"+data).hexdigest()==header[0].decode()
        t=tree/name
        t.parent.mkdir(parents=True,exist_ok=True)
        if t.exists():assert t.read_bytes()==data
        else:t.write_bytes(data)
    print("blob export",folder,len(files),git("rev-parse",ref).decode().strip())
for name,base,tref in [("red","v07","09c033b4b"),("hybrid","v07","d9191cc18"),("reverse","v08","55fb4ba53")]:
    shutil.copytree(dest/base,dest/name)
    data=git("show",tref+":"+test)
    (dest/name/test).write_bytes(data)
    print(name,base,"test",tref,hashlib.sha256(data).hexdigest())
