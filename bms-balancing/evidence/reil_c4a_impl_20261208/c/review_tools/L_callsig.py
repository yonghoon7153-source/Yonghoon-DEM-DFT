"""AST-only: check calls to module-level functions bind to their signatures (positional count, required kw, unknown kw)."""
import ast, sys

def sigs(tree):
    out = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.FunctionDef):
            a = n.args
            pos = [x.arg for x in a.posonlyargs + a.args]
            ndef = len(a.defaults)
            req_pos = pos[:len(pos) - ndef] if ndef else pos
            kwo = [x.arg for x in a.kwonlyargs]
            kwreq = [k for k, d in zip(kwo, a.kw_defaults) if d is None]
            out.setdefault(n.name, []).append({"pos": pos, "req_pos": req_pos, "kwo": kwo, "kwreq": kwreq,
                                               "vararg": a.vararg is not None, "kwarg": a.kwarg is not None, "line": n.lineno})
    return out

for p in sys.argv[1:]:
    tree = ast.parse(open(p, encoding="utf-8").read())
    S = sigs(tree)
    probs = []
    for c in ast.walk(tree):
        if not (isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id in S):
            continue
        if len(S[c.func.id]) != 1:
            continue
        s = S[c.func.id][0]
        if any(isinstance(x, ast.Starred) for x in c.args) or any(k.arg is None for k in c.keywords):
            continue
        npos = len(c.args)
        kws = [k.arg for k in c.keywords]
        if npos > len(s["pos"]) and not s["vararg"]:
            probs.append((c.lineno, c.func.id, f"too many positional {npos} > {len(s['pos'])}"))
        bound_pos = s["pos"][:npos]
        for k in kws:
            if k not in s["pos"] and k not in s["kwo"] and not s["kwarg"]:
                probs.append((c.lineno, c.func.id, f"unknown kw {k}"))
            if k in bound_pos:
                probs.append((c.lineno, c.func.id, f"kw {k} also positional"))
        for r in s["req_pos"]:
            if r not in bound_pos and r not in kws:
                probs.append((c.lineno, c.func.id, f"missing positional {r}"))
        for r in s["kwreq"]:
            if r not in kws:
                probs.append((c.lineno, c.func.id, f"missing kw-only {r}"))
    print(p, "->", probs if probs else "all intra-module calls bind")
