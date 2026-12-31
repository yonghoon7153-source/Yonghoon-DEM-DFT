"""판정기 v4 가 정정 기록의 모형과 같은 확인을 하는가 — 두 글을 구문으로만 견준다 (어느 쪽도 돌리지 않는다).
모형의 정의마다 정해 둔 바꾸기 (이름 다섯 · 기억하는 길을 뺀 것 · 인자만 받는 함수로 나눈 넷) 를 넣은 것이 v4 의 정의와 같아야 한다.
usage: python3 -I -B check_judge.py <v4 파일> <모형 폴더>"""
import ast, json, sys
from pathlib import Path
V4, E = Path(sys.argv[1]), Path(sys.argv[2])
v4 = ast.parse(V4.read_text(encoding="utf-8"))
model, loop = (ast.parse((E / n).read_text(encoding="utf-8")) for n in ("judge_model_v6.py", "loop_v6.py"))
RENAME = {"predict": "predict_start", "LEDGER": "LEDGER_REL", "MON": "MONITOR_PY", "RUN": "RUN_PY", "plan": "make_plan"}


def defs(tree, last=10 ** 9):
    out = {}
    for n in tree.body:
        if n.lineno <= last:
            for k in ([n.name] if isinstance(n, (ast.FunctionDef, ast.ClassDef)) else [t.id for x in n.targets for t in ast.walk(x) if isinstance(t, ast.Name)] if isinstance(n, ast.Assign) else []):
                out[k] = n
    return out


class Same(ast.NodeTransformer):
    def visit_Attribute(self, n):
        if isinstance(n.value, ast.Name) and n.value.id == "LOOP":
            return ast.copy_location(ast.Name(RENAME.get(n.attr, n.attr), n.ctx), n)
        self.generic_visit(n)
        if ast.unparse(n) == "os.path.normpath":
            return ast.parse("posixpath.normpath", mode="eval").body
        return n

    def visit_Subscript(self, n):
        return ast.Name("ARRAYS_MANIFEST_SHA256", ast.Load()) if ast.unparse(n) == "PIN['arrays']" else self.generic_visit(n)

    def visit_Name(self, n):
        n.id = RENAME.get(n.id, n.id)
        return n

    def visit_FunctionDef(self, n):
        n.name = RENAME.get(n.name, n.name)
        return self.generic_visit(n)

    def visit_Call(self, n):
        if ast.unparse(n.func) == "need.once":
            return self.visit(n.args[2].body)
        return self.generic_visit(n)


def quiet(n):
    """설명 글을 뺀 구문의 글자."""
    n = ast.parse(ast.unparse(n)).body[0]
    for f in ast.walk(n):
        if isinstance(f, (ast.FunctionDef, ast.ClassDef)) and f.body and isinstance(f.body[0], ast.Expr) and isinstance(f.body[0].value, ast.Constant):
            f.body = f.body[1:] or [ast.Pass()]
    return ast.dump(n)


def code(text):
    return ast.parse(text).body


M, L, V = defs(model, 1925), defs(loop), defs(v4)
seen, wrong, split = 0, [], []
for name, node in {**{k: v for k, v in L.items()}, **M}.items():
    to = RENAME.get(name, name)
    if to not in V or name in ("plan", "RUN", "BMS", "RUN_FILES", "Need") and name in M:      # 뒤의 셋은 v3 의 것이거나 (이름만 같다) 새로 쓴 모음이다
        continue
    if name == "DATA_SEEN":                                                 # 모형은 2026-12-08 의 HEADER 에서 읽고, 판정기는 글자로 적는다
        head = json.loads((E.parent / "reil_c4a_20261208/run/HEADER.json").read_text(encoding="utf-8"))
        seen += 1
        if json.dumps(ast.literal_eval(V[to].value), sort_keys=True) != json.dumps({k: v for k, v in head.items() if k in ("consumed", "p0_binding")}, sort_keys=True):
            wrong.append(name)
        continue
    n = ast.parse(ast.unparse(node)).body[0]
    if name == "row_ok":                                                    # 기억하는 길을 빼고 바로 셈한다
        n = ast.parse(ast.unparse(M["row_ok_now"])).body[0]
        n.name = "row_ok"
    if name == "line_copies":                                               # 줄 하나의 확인을 `one_line` 으로 나눔
        at = next(i for i, x in enumerate(n.body) if isinstance(x, ast.For))
        body = ast.unparse(ast.Module(n.body[at].body, [])).replace("continue", "return").replace("{rec['END_RECORD']['deadlines']['D_meas']:.3f}", "{d_meas:.3f}")
        one = Same().visit(ast.parse("def one_line(need, ln, w, o, q, pa, us, handed, d_meas):\n" + "\n".join("    " + x for x in body.split("\n"))))
        split.append(("one_line", one.body[0]))
        n.body[at].body = code("one_line(need, ln, w, o, q, pa, us, handed, rec['END_RECORD']['deadlines']['D_meas'])")
    if name == "relations":                                                 # 줄 하나의 관계를 `line_relations` 로 나눔
        at = next(i for i, x in enumerate(n.body) if isinstance(x, ast.FunctionDef) and x.name == "look")
        one = n.body.pop(at)
        one.name, one.args = "line_relations", ast.parse("def f(need, ln, one, rows): pass").body[0].args
        split.append(("line_relations", Same().visit(one)))
        n = ast.parse(ast.unparse(n).replace("look(ln, w['stop_rule'], rows)", "line_relations(need, ln, w['stop_rule'], rows)")).body[0]
    if name == "options_binding":                                           # 행 하나의 옵션 확인을 `row_options` 로 나눔
        at = next(i for i, x in enumerate(n.body) if isinstance(x, ast.For) and "phase_a" in ast.unparse(x.iter))
        split.append(("row_options", Same().visit(ast.parse("def row_options(need, r):\n" + "\n".join("    " + x for x in ast.unparse(ast.Module(n.body[at].body, [])).split("\n"))).body[0])))
        n.body[at].body = code("row_options(need, r)")
    if name == "start_match":                                               # 기억하는 길의 지문과, 영역의 상자를 고르는 함수
        text = ast.unparse(n)
        for a, b in (("boxes = {r: m['box']['boxes'][k] for r, k in BOX_OF.items()}", "boxes = region_boxes(m['box'])"),
                     ("count, sides = ({u: dict.fromkeys(tuple(seen)[:6], 0) for u in order}, {r: marshal.dumps(v, 2) for r, v in boxes.items()})", "count = {u: dict.fromkeys(tuple(seen)[:6], 0) for u in order}"),
                     ("            need.prints[id(r)] = print_of(raw[-1], x)\n", "")):
            assert text.count(a) == 1, a
            text = text.replace(a, b)
        n = ast.parse(text).body[0]
    n = Same().visit(n)
    seen += 1
    if name == "EXTRA":                                                     # 구현이 고친 파일의 크기와 sha256 만 다르다
        a, b = (ast.literal_eval(x.value) for x in (n, V[to]))
        if list(a) != list(b) or list(a.values())[1] != list(b.values())[1]:
            wrong.append(name)
        continue
    if quiet(n) != quiet(V[to]):
        wrong.append(name)
for name, node in split:
    seen += 1
    if quiet(node) != quiet(V[name]):
        wrong.append(name)
moved = {RENAME.get(k, k) for k in {**L, **M}} | {n for n, _ in split} | {"DATA_SEEN"}
own = sorted(k for k in V if k not in moved)
print(f"모형과 견준 정의 {seen} · 다른 것 {len(wrong)} {wrong} · 나눈 함수 {[n for n, _ in split]}")
print("v4 에만 있는 정의", own)
sys.exit(1 if wrong or not seen else 0)
