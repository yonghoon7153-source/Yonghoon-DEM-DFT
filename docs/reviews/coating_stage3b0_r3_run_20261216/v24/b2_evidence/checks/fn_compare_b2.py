"""AST compare of the r3 tool between two revisions read from git objects (no checkout): changed / added / removed
top-level functions, classes' methods and module-level assignments, with line ranges in the newer revision.
Usage (from the repository root): python3 -B fn_compare_b2.py <old-rev> <new-rev>"""
import ast, hashlib, subprocess, sys

REL = "scripts/coating_mpm_stage3b0_r3.py"


def load(rev):
    src = subprocess.run(["git", "show", f"{rev}:{REL}"], capture_output=True, text=True, check=True).stdout
    tree = ast.parse(src)
    out = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out[node.name] = (node.lineno, node.end_lineno, hashlib.sha256(ast.dump(node).encode()).hexdigest()[:12])
            if isinstance(node, ast.ClassDef):
                for sub in node.body:
                    if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        out[f"{node.name}.{sub.name}"] = (sub.lineno, sub.end_lineno,
                                                          hashlib.sha256(ast.dump(sub).encode()).hexdigest()[:12])
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            tg = node.targets if isinstance(node, ast.Assign) else [node.target]
            names = [t.id for t in tg if isinstance(t, ast.Name)]
            if names:
                out["=" + ",".join(names)] = (node.lineno, node.end_lineno,
                                              hashlib.sha256(ast.dump(node).encode()).hexdigest()[:12])
    return out


a, b = load(sys.argv[1]), load(sys.argv[2])
print(f"# AST compare {REL}: {sys.argv[1]} -> {sys.argv[2]} (lines = newer revision)")
for name in sorted(set(a) | set(b), key=lambda n: (b.get(n) or a.get(n))[0]):
    if name not in a:
        print(f"ADDED    {name:45s} L{b[name][0]}-L{b[name][1]}")
    elif name not in b:
        print(f"REMOVED  {name:45s} (old L{a[name][0]}-L{a[name][1]})")
    elif a[name][2] != b[name][2]:
        print(f"CHANGED  {name:45s} L{b[name][0]}-L{b[name][1]} (old L{a[name][0]}-L{a[name][1]})")
same = sum(1 for n in set(a) & set(b) if a[n][2] == b[n][2])
print(f"# same (AST-equal) entries: {same} · changed: {sum(1 for n in set(a) & set(b) if a[n][2] != b[n][2])} · "
      f"added: {len(set(b) - set(a))} · removed: {len(set(a) - set(b))}")
