"""AST-only: evaluate simple module-level constants of two files (no import / exec of the targets) and compare named ones."""
import ast
import sys


def consts(path):
    tree = ast.parse(open(path, encoding="utf-8").read(), filename=path)
    env = {}

    def ev(n):
        if isinstance(n, ast.Constant):
            return n.value
        if isinstance(n, ast.Tuple):
            return tuple(ev(e) for e in n.elts)
        if isinstance(n, ast.List):
            return [ev(e) for e in n.elts]
        if isinstance(n, ast.Dict):
            return {ev(k): ev(v) for k, v in zip(n.keys, n.values)}
        if isinstance(n, ast.Name):
            return env[n.id]
        if isinstance(n, ast.BinOp):
            a, b = ev(n.left), ev(n.right)
            op = type(n.op)
            return {ast.Mult: lambda: a * b, ast.Pow: lambda: a ** b, ast.Add: lambda: a + b, ast.Sub: lambda: a - b}[op]()
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "float" and len(n.args) == 1:
            return float(ev(n.args[0]))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "dict":
            base = ev(n.args[0]) if n.args else {}
            out = dict(base)
            for kw in n.keywords:
                out[kw.arg] = ev(kw.value)
            return out
        raise ValueError(ast.dump(n)[:80])

    for node in tree.body:
        if isinstance(node, ast.Assign):
            try:
                val = ev(node.value)
            except Exception:
                continue
            for t in node.targets:
                if isinstance(t, ast.Name):
                    env[t.id] = val
                elif isinstance(t, ast.Tuple) and isinstance(val, tuple) and len(t.elts) == len(val):
                    for e, v in zip(t.elts, val):
                        if isinstance(e, ast.Name):
                            env[e.id] = v
    return env


a, b = consts(sys.argv[1]), consts(sys.argv[2])
names = sys.argv[3].split(",")
for n in names:
    va, vb = a.get(n, "<missing>"), b.get(n, "<missing>")
    same = (va == vb) and (type(va) is type(vb))
    if isinstance(va, dict) and isinstance(vb, dict) and same:
        same = all(type(va[k]) is type(vb[k]) for k in va)
    print(f"{n}: {'SAME' if same else 'DIFF'}  run={va!r}" + ("" if same else f"  launch={vb!r}"))
