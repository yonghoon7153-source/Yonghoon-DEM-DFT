"""Static undefined-global check via symtable (compile-time analysis only — nothing executed)."""
import ast, builtins, symtable, sys

def module_names(tree):
    names = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n in tree.body:
            names.add(n.name)
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(n.name)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names:
                names.add((a.asname or a.name).split(".")[0])
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                for x in ast.walk(t):
                    if isinstance(x, ast.Name):
                        names.add(x.id)
        elif isinstance(n, (ast.AnnAssign, ast.AugAssign)):
            for x in ast.walk(n.target):
                if isinstance(x, ast.Name):
                    names.add(x.id)
        elif isinstance(n, (ast.If, ast.Try, ast.With, ast.For)):
            for x in ast.walk(n):
                if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store):
                    names.add(x.id)
                if isinstance(x, (ast.FunctionDef, ast.ClassDef)):
                    names.add(x.name)
                if isinstance(x, (ast.Import, ast.ImportFrom)):
                    for a in x.names:
                        names.add((a.asname or a.name).split(".")[0])
    return names

def walk(tab, defined, path, out):
    for s in tab.get_symbols():
        if (s.is_global() or (s.is_free() and False)) and s.is_referenced():
            nm = s.get_name()
            if nm not in defined and not hasattr(builtins, nm) and nm not in ("__file__", "__name__", "__doc__", "__spec__", "__loader__"):
                out.append((path + "/" + tab.get_name(), nm))
    for c in tab.get_children():
        walk(c, defined, path + "/" + tab.get_name(), out)

for p in sys.argv[1:]:
    src = open(p, encoding="utf-8").read()
    tree = ast.parse(src, filename=p)
    defined = module_names(tree)
    top = symtable.symtable(src, p, "exec")
    out = []
    # module-level references
    for s in top.get_symbols():
        if s.is_referenced() and not s.is_assigned() and not s.is_imported() and s.get_name() not in defined and not hasattr(builtins, s.get_name()) \
                and s.get_name() not in ("__file__", "__name__", "__doc__"):
            out.append(("<module>", s.get_name()))
    for c in top.get_children():
        walk(c, defined, "", out)
    print(p, "->", sorted(set(out)) if out else "no undefined globals")
