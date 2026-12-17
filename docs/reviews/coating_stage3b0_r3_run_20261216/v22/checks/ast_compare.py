"""Module-level comparison of two versions of the r3 tool (v2.1 = `git show 55fb4ba53:scripts/coating_mpm_stage3b0_r3.py`,
v2.2 = the working file): top-level name assignments (ast.Assign / AnnAssign, compared by ast.dump of the value) and
top-level def / class (compared by ast.dump).  Usage: python3 -B ast_compare.py <v2.1 file> <v2.2 file>"""
import ast
import sys


def tops(path):
    t = ast.parse(open(path, encoding="utf-8").read())
    consts, defs = {}, {}
    for n in t.body:
        if isinstance(n, ast.Assign):
            for tg in n.targets:
                if isinstance(tg, ast.Name):
                    consts[tg.id] = ast.dump(n.value)
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.value is not None:
            consts[n.target.id] = ast.dump(n.value)
        elif isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            defs[n.name] = ast.dump(n)
    return consts, defs


def cmp(label, a, b):
    same = [k for k in a if k in b and a[k] == b[k]]
    print(f"{label}: v2.1 {len(a)} · v2.2 {len(b)} · same {len(same)}")
    print("  changed:", [k for k in a if k in b and a[k] != b[k]])
    print("  added:", [k for k in b if k not in a])
    print("  removed:", [k for k in a if k not in b])


ca, da = tops(sys.argv[1])
cb, db = tops(sys.argv[2])
cmp("module constants", ca, cb)
cmp("top-level def / class", da, db)
