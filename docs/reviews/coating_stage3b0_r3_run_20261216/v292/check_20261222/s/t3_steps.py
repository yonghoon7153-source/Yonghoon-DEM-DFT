from c291 import *
src = Path("e2b_before_lock.py").read_text(); hook = src.split("HOOKB = r'''")[1].split("'''")[0]
for kind in (0, 1, 2):
    with tmp() as td:
        f = F(td, kind); assert f.submit().returncode == 0
        f.slurm.over("700001", "CANCELLED")
        s = SRC.replace("set -u\n\n", "set -u\n" + hook.replace('if [ "$A_N" -eq "${A_K:-0}" ]; then', 'printf "%d %s: %s\\n" "$A_N" "${FUNCNAME[0]:-main}" "$BASH_COMMAND" >> "$A_WHERE"; if false; then') + "\n", 1)
        (f.td / "l.sh").write_text(s); p = subprocess.run(["bash", str(f.td / "l.sh"), *f.cmd], env=dict(f.env, A_WHERE=str(f.td / "where")), capture_output=True, text=True)
        L = (f.td / "where").read_text().splitlines(); print("kind", kind, "rc", p.returncode, len(L)); print("\n".join("  " + l[:110] for l in L if "shift" not in l and "case \"$1\"" not in l and "$# -gt" not in l)[:4200])
