"""The commands of a submission in order, with an older marker (job over) in the way.  argv: kind"""
from c291 import *
kind = int(sys.argv[1])
with tmp() as td:
    f = F(td, kind)
    p = f.submit("late"); print("late:", p.returncode, last(p)[:140], "| lock", f.lock(), "| marker", f.number(), f.jobs())
    p = f.submit(); print("older:", p.returncode, "| marker", f.number(), f.jobs()); f.slurm.over("700002", "CANCELLED")
    s = f.stepped.read_text().replace('if [ "$A_N" -eq "${A_K:-0}" ]; then', 'printf "%3d %s: %s\\n" "$A_N" "${FUNCNAME[0]:-main}" "$BASH_COMMAND" >> "$A_WHERE"; if false; then', 1)
    (f.td / "list.sh").write_text(s)
    p = subprocess.run(["bash", str(f.td / "list.sh"), *f.cmd], env=dict(f.env, A_WHERE=str(f.td / "where"), A_K="0"), capture_output=True, text=True)
    print("new:", p.returncode, "| marker", f.number(), f.jobs(), sorted(x.name for x in f.run.iterdir()))
    print("\n".join(l[:170] for l in (f.td / "where").read_text().splitlines()))
