"""Every small change, one at a time, on the lines of the module that v7.2 wrote; does a test see it?

    python3 one_place_v72.py OLD_MODULE [first [last]]       OLD_MODULE = scripts/req04_weak_boundary.py of v7.1 (git show 21d549a25:scripts/req04_weak_boundary.py)

Changes (syntax tree, only nodes that begin on a new or changed line): < <= > >= == != is in turned · and/or · 'not' dropped · + - turned · * to + · whole numbers + 1 · True/False · the two sides of 'a if t else b' ·
a statement that only calls something, a 'raise' or an assignment of an existing name dropped · continue/pass turned · _step(x), exact(x) to x · 'return x' to 'return None'.
Texts are not changed.  A change is run on class TestV72 first; what passes there, on the whole file.  One test reads the text of the module, and a module written back from its tree has other
quotes: the old text goes along as a comment, so that this test sees nothing (without it every change would look caught).
"""
import ast
import copy
import difflib
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("mutants_v71b", HERE.parent / "w_ad_req04_pellet_v71b_checks_20261222/mutants_v71b.py")
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
old, new = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n"), b.SRC.split("\n")
lines = {j + 1 for op, _a, _b, c, d in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes() if op != "equal" for j in range(c, d)}
TREE = ast.parse(b.SRC)
SWAP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.Is: ast.IsNot, ast.IsNot: ast.Is, ast.In: ast.NotIn, ast.NotIn: ast.In}
DOC = {id(n.body[0]) for n in ast.walk(TREE) if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}


def spots():
    """(line, what, path to the node, function that changes it in place or returns another node)."""
    def walk(node, path):
        if getattr(node, "lineno", None) in lines and id(node) not in DOC:
            yield from changes(node, path)
        for name, value in ast.iter_fields(node):
            for k, child in enumerate(value) if isinstance(value, list) else [(None, value)]:
                if isinstance(child, ast.AST) and id(child) not in DOC:
                    yield from walk(child, path + [(name, k)])

    def changes(n, path):
        src = ast.unparse(n).split("\n")[0][:110]
        if isinstance(n, ast.Compare):
            for k, op in enumerate(n.ops):
                yield n.lineno, f"{type(op).__name__} -> {SWAP[type(op)].__name__}: {src}", path, lambda m, k=k: m.ops.__setitem__(k, SWAP[type(m.ops[k])]())
        elif isinstance(n, ast.BoolOp):
            yield n.lineno, f"and/or turned: {src}", path, lambda m: setattr(m, "op", ast.Or() if isinstance(m.op, ast.And) else ast.And())
            for k in range(len(n.values)):
                yield n.lineno, f"part {k + 1} dropped: {src}", path, lambda m, k=k: m.values.pop(k) and None if len(m.values) > 2 else m.values[1 - k]
        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
            yield n.lineno, f"not dropped: {src}", path, lambda m: m.operand
        elif isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub, ast.Mult, ast.BitAnd)):
            yield n.lineno, f"{type(n.op).__name__} turned: {src}", path, lambda m: setattr(m, "op", {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Add, ast.BitAnd: ast.BitOr}[type(m.op)]())
        elif isinstance(n, ast.Constant) and isinstance(n.value, bool):
            yield n.lineno, f"{n.value} turned", path, lambda m: setattr(m, "value", not m.value)
        elif isinstance(n, ast.Constant) and isinstance(n.value, int):
            yield n.lineno, f"number {n.value} + 1", path, lambda m: setattr(m, "value", m.value + 1)
        elif isinstance(n, ast.IfExp):
            yield n.lineno, f"sides turned: {src}", path, lambda m: ast.IfExp(m.test, m.orelse, m.body)
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("_step", "exact"):
            yield n.lineno, f"{n.func.id} dropped: {src}", path, lambda m: m.args[0]
        elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) or isinstance(n, ast.Raise):
            yield n.lineno, f"statement dropped: {src}", path, lambda m: ast.Pass()
        elif isinstance(n, ast.Continue):
            yield n.lineno, "continue -> pass", path, lambda m: ast.Pass()
        elif isinstance(n, ast.Return) and n.value is not None:
            yield n.lineno, f"returns None: {src}", path, lambda m: setattr(m, "value", ast.Constant(None))
    return list(walk(TREE, []))


def written(tree):
    return ast.unparse(tree) + "\n" + "\n".join("# " + x for x in new) + "\n"


def changed(path, how):
    tree = copy.deepcopy(TREE)
    parent, node = None, tree
    for step in path:
        parent, (name, k) = node, step
        node = getattr(node, name) if k is None else getattr(node, name)[k]
    other = how(node)
    if other is not None:
        name, k = path[-1]
        if k is None:
            setattr(parent, name, other)
        else:
            getattr(parent, name)[k] = other
    return written(ast.fix_missing_locations(tree))


if __name__ == "__main__":
    M = spots()
    first, last = int(sys.argv[2]) if len(sys.argv) > 2 else 0, min(int(sys.argv[3]) if len(sys.argv) > 3 else len(M) - 1, len(M) - 1)
    rc, bad = b.hits(written(TREE), [])
    print(f"{len(lines)} new lines, {len(M)} changes; the module written back from its own tree:", "passes" if rc == 0 else bad, flush=True)
    caught = 0
    for k in range(first, last + 1):
        line, what, path, how = M[k]
        code = changed(path, how)
        rc, bad = b.hits(code, ["TestV72"])
        if not bad:
            rc, bad = b.hits(code, [])
        caught += bool(bad)
        print(f"{k:3d}", "caught    " if bad else "PASSES ALL", f"L{line} | {what} |", " ".join(bad), flush=True)
    print(f"caught {caught} of {last + 1 - first}")
