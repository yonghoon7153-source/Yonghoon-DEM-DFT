"""Feed only synthetic query replies to the unmodified fix1 predicate and its held-row recheck."""
import sys, hashlib, subprocess as sp
from pathlib import Path
b=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(b).hexdigest()=="5e5f5fd1bc9b7642884342a00c2b49460a25ab392d75cba6b707ddc3a9e73ae3"
lines=b.decode().splitlines()
env="\n".join(lines[7:lines.index("W1H_V07_FILE_1_EOF")])+"\n"
assert hashlib.md5(env.encode()).hexdigest().startswith("363ab905")
print("env_md5",hashlib.md5(env.encode()).hexdigest())
guard="\n".join(lines[311:324])
assert guard.startswith("Q=$(squeue") and guard.endswith("done")
assert not any(k in env+guard for k in ("sbatch ","scancel ","srun "))
body=env+r'''
sacct() {
  if [[ " $* " == *" -j "* ]]; then printf '%s\n' "$ids"; return "$ri"; fi
  printf '%s\n' "$win"; return "$rw"
}
squeue() { printf '%s\n' "$live"; return "$rq"; }
win=$1; ids=$2; live=$3; rw=$4; ri=$5; rq=$6
out=$(w1h_expect_check); a=$?
guard() {
'''+guard+r'''
}
second=$(guard); g=$?
printf '%s %s\n' "$a" "$g"
'''
p1="412123|w1h_h1|COMPLETED|0:0"
p2="412124|w1h_h2|COMPLETED|0:0"
p3="412125|w1h_r101|COMPLETED|0:0"
p4="412126|w1h_r202|COMPLETED|0:0"
s="\n".join([p1,p2,p3,p4])
jobs=["412127|w1h_t16_h1","412128|w1h_t16_h2","412129|w1h_eval"]
q="\n".join(j+"|PENDING|JobHeldUser|cpu" for j in jobs)
all7=s+"\n"+"\n".join(j+"|PENDING|0:0" for j in jobs)
def run(label,expected_stop=True,win=s,ids=s,live=q,rw=0,ri=0,rq=0):
    r=sp.run(["bash","-c",body,"_",win,ids,live,str(rw),str(ri),str(rq)],capture_output=True,text=True,check=True)
    assert not r.stderr
    a,c=map(int,r.stdout.split())
    print(label,"want",int(expected_stop),"check_rc",a,"held_recheck_rc",c,
          "agree" if bool(a)==expected_stop else "DIFF")
run("held_by_id",False,ids=all7)
run("held_queue_only",False)
running=s.replace(p2,p2.replace("COMPLETED","RUNNING"))
run("h2_running",False,win=running,ids=running,live=q+"\n412124|w1h_h2|RUNNING|None|gpu")
run("already_cancelled",False,ids=all7.replace(jobs[0]+"|PENDING",jobs[0]+"|CANCELLED"),live=q.split("\n",1)[1])
run("unrelated",False,live=q+"\n900000|unrelated|PENDING|Dependency|cpu")
for i,j in enumerate(jobs):
    alt=q.replace(j,jobs[(i+1)%3].replace(jobs[(i+1)%3][:6],j[:6]))
    missing="\n".join(x for x in q.splitlines() if not x.startswith(j+"|"))
    for path,rows in [("queue",s),("id",all7)]:
        key=f"{path}_{i}"
        run(key+"_missing",ids=rows,live=missing)
        run(key+"_dependency",ids=rows,live=q.replace(j+"|PENDING|JobHeldUser",j+"|PENDING|Dependency"))
        run(key+"_rename",ids=rows,live=alt)
run("bad_acct_name",ids=all7.replace("w1h_eval","w1h_t16_h1"))
run("bad_exit",ids=s.replace(p1,p1[:-3]+"1:0"))
run("missing_completed",ids=s.replace(p1,""),win=s.replace(p1,""),live=q+"\n"+p1.replace("COMPLETED|0:0","PENDING|JobHeldUser|cpu"))
run("missing_running",ids=s.replace(p2,""),win=s.replace(p2,""),live=q+"\n412124|w1h_h2|RUNNING|None|gpu")
run("other_window",win=s+"\n500000|w1h2_eval|COMPLETED|0:0")
run("other_queue",live=q+"\n500000|w1h2_eval|PENDING|JobHeldUser|cpu")
run("other_queue_07",live=q+"\n500000|w1h7_r101|PENDING|Dependency|cpu")
run("bad_queue_rc",rq=1)
run("bad_window_rc",rw=1)
run("bad_id_rc",ri=1)
run("part_only",live=q.replace("|cpu","|other",1))
run("queue_live_despite_cancel",ids=all7.replace(jobs[0]+"|PENDING",jobs[0]+"|CANCELLED"),
    live=q.replace("JobHeldUser","Dependency",1))
run("window_failed_id_ok",win=s.replace(p3,p3.replace("COMPLETED|0:0","FAILED|1:0")))
run("completed_live_pending",live=q+"\n412125|w1h_r101|PENDING|Dependency|cpu")
run("old_name_array",live=q+"\n500000_1|w1h2_eval|PENDING|JobHeldUser|cpu")
run("old_name_array_range",live=q+"\n500000_[1-3]|w1h2_eval|PENDING|JobHeldUser|cpu")
run("other_unlisted_name",live=q+"\n500000|w1h2_extra|PENDING|JobHeldUser|cpu")
run("acct_window_duplicate",win=s+"\n"+p3.replace("COMPLETED|0:0","FAILED|1:0"))
