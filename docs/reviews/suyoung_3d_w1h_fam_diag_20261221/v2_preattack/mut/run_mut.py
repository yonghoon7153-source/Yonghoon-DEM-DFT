import subprocess, sys, os, shutil, importlib.util
A = os.path.dirname(os.path.abspath(__file__)); W = A + "/w"; os.makedirs(W, exist_ok=True)
sys.path.insert(0, A)
from mutants import M
src = open(A + "/base/famdiag_rules_v2.py", encoding="utf-8").read()
base = {}
env = dict(os.environ, OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
def run(d, parts):
    p = subprocess.run([sys.executable, "-B", A + "/run_parts.py", d, parts], capture_output=True, text=True, env=env)
    return p.returncode, p.stdout
want = sys.argv[1:] or None
for s in ("ace", "f", "d", "b"):
    f = A + "/base_%s.txt" % s
    if not os.path.exists(f): open(f, "w").write(run(A + "/base", s)[1])
    base[s] = open(f).read()
res = open(A + "/result.txt", "a")
for i, (name, old, new, *nth) in enumerate(M):
    key = name.split()[0]
    if want and key not in want: continue
    if src.count(old) < 1: print("NOT FOUND", name); continue
    if nth: 
        a, b, c = src.partition(old); mut = a + new + c
    else: mut = src.replace(old, new)
    d = W + "/" + key; os.makedirs(d, exist_ok=True)
    for f in ("check_v2.py", "famdiag_rules_v1.py"): shutil.copy(A + "/base/" + f, d)
    open(d + "/famdiag_rules_v2.py", "w", encoding="utf-8").write(mut)
    verdict, diff = "SURVIVED", []
    for s in ("ace", "f", "d", "b"):
        rc, out = run(d, s)
        if rc: verdict = "killed by %s (rc %d%s)" % (s, rc, "" if out else ", crash"); break
        if out != base[s]: diff.append(s)
    line = "%-60s | %s%s" % (name, verdict, "" if verdict != "SURVIVED" else (" · printed text differs in " + ",".join(diff) if diff else " · output byte-identical"))
    print(line, flush=True); res.write(line + "\n"); res.flush()
