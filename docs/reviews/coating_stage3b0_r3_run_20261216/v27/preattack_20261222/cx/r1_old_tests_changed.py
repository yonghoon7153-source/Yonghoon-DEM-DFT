"""which OLD test functions / helpers differ between v2.6 and v2.7 (AST, docstrings kept), new ones listed separately"""
import ast, sys
from pathlib import Path
W = Path(__import__("os").environ["W"])   # the work folder (tree/ = this tool, old/ = v2.6)
def table(v):
    t = ast.parse((W / v / "scripts/test_coating_mpm_stage3b0_r3.py").read_text(encoding="utf-8")); out = {}
    for n in t.body:
        if isinstance(n, ast.ClassDef):
            for m in n.body:
                if isinstance(m, ast.FunctionDef): out[f"{n.name}.{m.name}"] = ast.dump(m)
        elif isinstance(n, ast.FunctionDef): out[n.name] = ast.dump(n)
        elif isinstance(n, ast.Assign): out["= " + ",".join(getattr(x, "id", "?") for x in n.targets)] = ast.dump(n.value)
    return out
a, b = table("old"), table("tree")
print("changed old:", sorted(k for k in a if k in b and a[k] != b[k]))
print("removed:", sorted(set(a) - set(b)))
print("new tests:", len([k for k in set(b) - set(a) if ".test_" in k]), "new helpers:", sorted(k for k in set(b) - set(a) if ".test_" not in k)[:40])
