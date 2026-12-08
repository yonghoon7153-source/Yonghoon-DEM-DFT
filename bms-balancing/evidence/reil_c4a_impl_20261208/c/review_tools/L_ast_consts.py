"""AST-only constant extraction (no import / exec of the target file)."""
import ast, sys, json

ALLOWED_CALLS = {"float": float, "int": int, "tuple": tuple, "dict": dict}

def ev(node, env):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Tuple):
        return tuple(ev(e, env) for e in node.elts)
    if isinstance(node, ast.List):
        return [ev(e, env) for e in node.elts]
    if isinstance(node, ast.Dict):
        return {ev(k, env): ev(v, env) for k, v in zip(node.keys, node.values)}
    if isinstance(node, ast.Name):
        if node.id in env:
            return env[node.id]
        raise KeyError(node.id)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -ev(node.operand, env)
    if isinstance(node, ast.BinOp):
        a, b = ev(node.left, env), ev(node.right, env)
        ops = {ast.Mult: lambda x, y: x * y, ast.Pow: lambda x, y: x ** y, ast.Add: lambda x, y: x + y, ast.Sub: lambda x, y: x - y}
        return ops[type(node.op)](a, b)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ALLOWED_CALLS and not node.keywords:
        return ALLOWED_CALLS[node.func.id](*[ev(a, env) for a in node.args])
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "dict":
        base = ev(node.args[0], env) if node.args else {}
        d = dict(base)
        for kw in node.keywords:
            d[kw.arg] = ev(kw.value, env)
        return d
    raise TypeError(type(node).__name__)

def consts(path):
    tree = ast.parse(open(path, encoding="utf-8").read(), filename=path)
    env = {}
    for n in tree.body:
        if isinstance(n, ast.Assign):
            for t in n.targets:
                names = [t] if isinstance(t, ast.Name) else (t.elts if isinstance(t, ast.Tuple) else [])
                try:
                    v = ev(n.value, env)
                except Exception:
                    continue
                if isinstance(t, ast.Name):
                    env[t.id] = v
                elif isinstance(t, ast.Tuple) and isinstance(v, tuple) and len(v) == len(t.elts):
                    for tt, vv in zip(t.elts, v):
                        if isinstance(tt, ast.Name):
                            env[tt.id] = vv
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.value is not None:
            try:
                env[n.target.id] = ev(n.value, env)
            except Exception:
                pass
    return env

if __name__ == "__main__":
    a, b = consts(sys.argv[1]), consts(sys.argv[2])
    names = sys.argv[3].split(",")
    for k in names:
        va, vb = a.get(k, "<missing>"), b.get(k, "<missing>")
        same = (va == vb) and (type(va) is type(vb))
        # deep type check for dict values (4 vs 4.0)
        def canon(x):
            return json.dumps(x, ensure_ascii=False, sort_keys=True, default=repr)
        print(f"{k}: {'EQUAL' if same and canon(va) == canon(vb) else 'DIFF'}  L={va!r}  R={vb!r}")
