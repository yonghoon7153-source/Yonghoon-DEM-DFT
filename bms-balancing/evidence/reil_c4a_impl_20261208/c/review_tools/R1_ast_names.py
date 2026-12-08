"""AST-only: parse a file as Python 3.11 and report unresolved Name loads in chosen functions. Does not import the target."""
import ast, builtins, sys
path = sys.argv[1]
targets = set(sys.argv[2].split(","))
src = open(path, encoding="utf-8").read()
tree = ast.parse(src, filename=path, feature_version=(3, 11))
mod_names = set(dir(builtins))
for node in tree.body:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        mod_names.add(node.name)
    elif isinstance(node, (ast.Import, ast.ImportFrom)):
        for a in node.names:
            mod_names.add((a.asname or a.name).split(".")[0])
    elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
        tgts = node.targets if isinstance(node, ast.Assign) else [node.target]
        for t in tgts:
            for n in ast.walk(t):
                if isinstance(n, ast.Name):
                    mod_names.add(n.id)
    elif isinstance(node, (ast.If, ast.Try)):
        for n in ast.walk(node):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
                mod_names.add(n.id)
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                mod_names.add(n.name)
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                for a in n.names:
                    mod_names.add((a.asname or a.name).split(".")[0])

def local_names(fn):
    names = set()
    a = fn.args
    for arg in a.posonlyargs + a.args + a.kwonlyargs:
        names.add(arg.arg)
    if a.vararg: names.add(a.vararg.arg)
    if a.kwarg: names.add(a.kwarg.arg)
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            names.add(n.id)
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n is not fn:
            names.add(n.name)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for al in n.names:
                names.add((al.asname or al.name).split(".")[0])
        elif isinstance(n, ast.ExceptHandler) and n.name:
            names.add(n.name)
        elif isinstance(n, ast.arg):
            names.add(n.arg)
    return names

found = {}
def visit(node, prefix=""):
    for ch in ast.iter_child_nodes(node):
        if isinstance(ch, ast.ClassDef):
            visit(ch, prefix + ch.name + ".")
        elif isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
            q = prefix + ch.name
            if q in targets:
                found[q] = ch
visit(tree)
print("parsed ok (feature_version 3.11); targets found:", sorted(found))
missing = set(targets) - set(found)
if missing:
    print("MISSING targets:", sorted(missing))
for q, fn in sorted(found.items()):
    loc = local_names(fn)
    bad = sorted({n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)
                  and n.id not in loc and n.id not in mod_names})
    print(f"{q}: lines {fn.lineno}-{fn.end_lineno} unresolved={bad}")
