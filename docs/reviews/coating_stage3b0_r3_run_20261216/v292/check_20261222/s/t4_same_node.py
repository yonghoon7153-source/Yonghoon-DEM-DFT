"""CK291-02 on ONE login node: A hangs in the queue's answer; 'release' and the same command from another terminal of the same host.  Then A is stopped (SIGSTOP) as by Ctrl-Z."""
from c291 import *
with tmp() as td:
    f = F(td, 0); assert f.submit().returncode == 0; f.slurm.over("700001", "CANCELLED"); d = f.d
    sq = f.slurm.fake.bin / "squeue"; real = f.slurm.fake.bin / "squeue_real"; sq.rename(real)
    T._mkexe(sq, f'case "$*" in *" -n "*"%i"*) if [ -f "{d}/late" ]; then rm -f "{d}/late"; a=$("{real}" "$@"); touch "{d}/late_asked"; while [ ! -f "{d}/late_go" ]; do sleep 0.02; done; printf "%s\\n" "$a"; exit 0; fi ;; esac\nexec "{real}" "$@"\n')
    (d / "late").touch(); A = subprocess.Popen(["bash", str(T.RUNNER), *f.cmd], env=f.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, stdin=subprocess.DEVNULL)
    while not (d / "late_asked").exists(): time.sleep(0.02)
    for how in ("A hangs", "A is stopped"):
        if how == "A is stopped": os.kill(A.pid, signal.SIGSTOP)
        r = f.sh("release"); c = f.sh(*f.cmd); print(how, "| release rc", r.returncode, re.sub(r"\d{3,}", "N", last(r))[:100], "| same command rc", c.returncode, last(c)[:70], "| jobs", f.jobs())
    os.kill(A.pid, signal.SIGCONT); (d / "late_go").touch(); o = A.communicate(timeout=60)[0]; print("A goes on: rc", A.returncode, "| marker", f.number(), "| jobs", f.jobs(), "|", f.close() or "ends in " + f.end, f.faults())
