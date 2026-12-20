"""Scratch check: compare top-level functions (source text of each, AST segment) and module-level assignments between
two copies of the tool.  Usage: fn_compare2.py <old tool> <new tool> <name> ...  (prints only; reads two files)."""
import ast, hashlib, sys
from pathlib import Path
a, b = Path(sys.argv[1]).read_text(encoding="utf-8"), Path(sys.argv[2]).read_text(encoding="utf-8")
def fns(src):
    t = ast.parse(src)
    return {n.name: (ast.get_source_segment(src, n), n.lineno, n.end_lineno) for n in t.body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
def assigns(src):
    t = ast.parse(src)
    out = {}
    for n in t.body:
        if isinstance(n, (ast.Assign, ast.AnnAssign)):
            tg = n.targets if isinstance(n, ast.Assign) else [n.target]
            for x in tg:
                if isinstance(x, ast.Name):
                    out[x.id] = ast.get_source_segment(src, n)
    return out
def ntop(src):
    return sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) for n in ast.parse(src).body)
h = lambda s: hashlib.sha256(s.encode()).hexdigest()[:12]
fa, fb = fns(a), fns(b)
for name in sys.argv[3:]:
    x, y = fa.get(name), fb.get(name)
    if x is None or y is None:
        print(name, "MISSING", x is None, y is None)
        continue
    print(name, "SAME" if x[0] == y[0] else "DIFF", f"v23 L{x[1]}-L{x[2]}", f"v24 L{y[1]}-L{y[2]}", h(x[0]), h(y[0]))
print("changed functions:", sorted(n for n in fa.keys() & fb.keys() if fa[n][0] != fb[n][0]))
print("removed:", sorted(fa.keys() - fb.keys()))
print("added:", sorted(fb.keys() - fa.keys()))
va, vb = assigns(a), assigns(b)
print("module assignments v23", len(va), "v24", len(vb))
print("changed:", sorted(n for n in va.keys() & vb.keys() if va[n] != vb[n]))
print("removed:", sorted(va.keys() - vb.keys()))
print("added:", sorted(vb.keys() - va.keys()))
print("top-level functions + classes: v2.3", ntop(a), "· v2.4-b1", ntop(b))
