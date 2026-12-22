"""(마) v2.6 <-> v2.7: which top-level definitions differ (AST), every constant compared by value, arm table, frozen pins, kernel."""
import ast, importlib.util, json, os, subprocess, sys
from pathlib import Path
W = Path(__import__("os").environ["W"])   # the work folder (tree/ = this tool, old/ = v2.6)
src = {v: (W / v / "scripts/coating_mpm_stage3b0_r3.py").read_text(encoding="utf-8") for v in ("old", "tree")}
def defs(txt):
    t = ast.parse(txt); out = {}
    for n in t.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            if isinstance(n, ast.ClassDef):
                for m in n.body:
                    if isinstance(m, ast.FunctionDef):
                        out[f"{n.name}.{m.name}"] = strip(m)
            out[n.name] = strip(n)
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            tg = n.targets if isinstance(n, ast.Assign) else [n.target]
            for g in tg:
                for e in ([g] if isinstance(g, ast.Name) else list(getattr(g, "elts", []))):
                    if isinstance(e, ast.Name):
                        out["= " + e.id] = ast.dump(n.value) if n.value else ""
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            out["import " + ast.unparse(n)] = ""
    return out
def strip(n):
    import copy
    n = copy.deepcopy(n)
    for x in ast.walk(n):
        if isinstance(x, (ast.FunctionDef, ast.ClassDef)) and x.body and isinstance(x.body[0], ast.Expr) and isinstance(getattr(x.body[0], "value", None), ast.Constant) and isinstance(x.body[0].value.value, str):
            x.body = x.body[1:] or [ast.Pass()]
    return ast.dump(n)
a, b = defs(src["old"]), defs(src["tree"])
print("removed:", sorted(set(a) - set(b)))
print("added:", sorted(set(b) - set(a)))
print("changed code (docstrings ignored):", sorted(k for k in set(a) & set(b) if a[k] != b[k]))
