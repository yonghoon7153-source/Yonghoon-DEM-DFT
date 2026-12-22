import sys, ast
from pathlib import Path
sys.dont_write_bytecode = True
root = Path(sys.argv[1]); src = (root / "scripts/coating_mpm_stage3b0_r3.py").read_text(encoding="utf-8")
tree = ast.parse(src)
ns = {"ast": ast, "Any": object, "REPO": root, "_MODULE_CODE_NAMES": {}, "frozenset": frozenset}
for n in tree.body:
    if isinstance(n, ast.FunctionDef) and n.name == "module_code_names":
        exec(compile("from __future__ import annotations\n" + ast.get_source_segment(src, n), "x", "exec"), ns)
    if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "LOCKED_CORE_FILES" for t in n.targets):
        exec(compile(ast.get_source_segment(src, n), "y", "exec"), ns)
def names(c):
    out = {c.co_name}
    for k in c.co_consts:
        if hasattr(k, "co_name"): out |= names(k)
    return out
miss = {r: sorted(names(compile((root / r).read_text(encoding="utf-8"), r, "exec")) - ns["module_code_names"](r)) for r in sorted(ns["LOCKED_CORE_FILES"])}
print(sys.version.split()[0], "files", len(miss), "missing names", {k: v for k, v in miss.items() if v})
