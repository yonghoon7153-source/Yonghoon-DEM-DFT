"""Local gate only. No genuine scheduler executable on PATH. Never run the payload."""
from pathlib import Path
import tempfile, hashlib, subprocess, re, shutil
folder=Path("docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v07_fix_evidence_20261216/server_block")
src=(folder/"w1h_v07_block_1_prepare_fix1.txt").read_bytes()
assert hashlib.sha256(src).hexdigest()=="5e5f5fd1bc9b7642884342a00c2b49460a25ab392d75cba6b707ddc3a9e73ae3"
block4=(folder/"w1h_v07_block_4_eval_after_go.txt").read_bytes()
def extract(n):
    tag="W1H_V07_FILE_%d_EOF"%n
    return src.split(("<<'"+tag+"'\n").encode(),1)[1].split((tag+"\n").encode(),1)[0]
shell=extract(5)
assert b"w1h_expect_check" not in shell and b"w1h_eval_v07.sh --codex-go --first-author-go" in block4
for k,b in (("launcher",shell),("env",extract(1)),("entry",block4)):
    print(k,hashlib.sha256(b).hexdigest())
    subprocess.run(["bash","-n"],input=b,check=True)
def mock(p,body):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text("#!/bin/bash\n"+body+"\n")
    p.chmod(0o700)
names=("w1h7_r101","w1h7_r202","w1h7_t16_h1","w1h7_t16_h2")
tasks=("r101","r202","h1","h2")
flags=["--codex-go","--first-author-go"]
def run(case,mask=12,expect=2,dep=None):
    with tempfile.TemporaryDirectory() as d:
        home=Path(d)
        path=home/"stub"
        path.mkdir()
        for name in "awk grep bash head wc dirname sha256sum tail date".split():
            (path/name).symlink_to(shutil.which(name))
        mock(path/"id","echo demo")
        mock(path/"squeue",'''if [[ " $* " == *" -n "* ]]; then
  if [[ "$CASE" == collision ]]; then echo 901; fi
  if [[ "$CASE" == queue1 ]]; then exit 3; fi
else
  if [[ "$CASE" == queue2 ]]; then exit 4; fi
  printf "%s" "$LIVE"
fi''')
        mock(path/"sbatch",'''printf "%s\\n" "$*" >> calls
echo 9001''')
        mock(home/"gpu-venv/bin/python",'[[ "$1" == - && "$CASE" != env ]]')
        root=home/"wave1h_run_20261215"
        post=root/"post_v07"
        (post/"logs").mkdir(parents=True)
        (root/"logs").mkdir()
        (root/"w1h_env_v07.sh").write_bytes(extract(1))
        (root/"w1h_eval_v07.sh").write_bytes(shell)
        (root/"fake").write_bytes(b"good")
        (root/"w1h_manifest_v07.sha256").write_text(hashlib.sha256(b"bad" if case=="hash" else b"good").hexdigest()+"  fake\n")
        (post/"run_id.txt").write_text({"badid":"*\n","extraid":"w1h7_test\nextra"}.get(case,"w1h7_test\n"))
        if case=="started": (post/"eval.utc_start").touch()
        if case=="existing": (post/"eval_w1h.json").touch()
        live=[str(101+i) for i in range(4) if mask & (1<<i)]
        rows=[]
        for i,(name,task) in enumerate(zip(names,tasks)):
            jid=str(101+i)
            if case=="missing" and i==1: continue
            rows.append(f"{jid} {name} timestamp\n")
            if jid in live or (i==0 and case=="noend"):continue
            ok=f"TASK={task} RC=0 END_UTC=2026-12-17T00:00:00Z\n"
            bad=ok.replace("RC=0","RC=2")
            marker={"rc2":bad,"conflict":ok+bad,"emptytime":ok.split("UTC=")[0]+"UTC=\n","wrongname":ok.replace("r101","h2")}.get(case,ok) if i==0 else ok
            (root/"logs"/f"{name}_{jid}.out").write_text(marker)
        if case=="dupid":
            rows.append("999 w1h7_t16_h1 timestamp\n")
            (root/"logs/w1h7_t16_h1_999.out").write_text("TASK=h1 RC=0 END_UTC=2026-12-17T00:00:00Z\n")
        if case=="eval":rows.append("901 w1h7_eval timestamp\n")
        if case=="cut":rows.append("901 w1h7_eval\n")
        if case!="nojobs": (root/"jobs_w1h_v07.txt").write_text("".join(rows))
        args={"no1":flags[1:],"no2":flags[:1],"swap":flags[::-1],"none":[]}.get(case,flags)
        cmd=["/bin/bash","w1h_eval_v07.sh",*args] if args!=flags else ["/bin/bash","-s"]
        p=subprocess.run(cmd,input=block4 if args==flags else None,cwd=root,env=dict(PATH=str(path),HOME=d,LIVE="\n".join(live),CASE=case),capture_output=True,timeout=8)
        calls=(root/"calls").read_text().splitlines() if (root/"calls").exists() else []
        got="none"
        if calls:
            m=re.search(r"--dependency=afterok:([0-9:]+)",calls[0])
            if m:got=m[1]
            assert all(s in calls[0].split() for s in ("--job-name=w1h7_eval","--kill-on-invalid-dep=yes","--export=ALL,TASK=eval","w1h_cpu_v07.sbatch"))
            assert b"W1H_V07_EVAL_SUBMITTED eval=9001" in p.stdout
        print(case,mask,"rc",p.returncode,"calls",len(calls),"afterok",got)
        assert p.returncode==expect and len(calls)==int(expect==0), (case,p.stdout,p.stderr)
        if expect==0:assert got==(dep or ":".join(live) or "none")
for mask in range(16):run("normal",mask,0)
for s in "no1 no2 swap none nojobs badid missing noend rc2 wrongname eval started existing collision queue1 queue2 env hash".split():run(s)
print("edge cases below: intended conservative action = stop, observed accepted")
for s in "conflict emptytime cut extraid dupid".split():
    run(s,expect=0,dep="104" if s=="dupid" else None)
