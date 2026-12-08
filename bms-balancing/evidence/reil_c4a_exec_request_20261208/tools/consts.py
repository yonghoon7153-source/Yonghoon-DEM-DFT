"""C4-A 실행 요청서 초안의 정적 검사 — 모듈 상수 추출 (stdlib · AST 만 · 대상 코드를 import · 실행하지 않는다).

usage: /usr/bin/python3.11 -I consts.py <out.json>

모듈 최상위의 단순 대입 (Name = 식 · Name: 주석 = 식) 만 읽는다. 식은 아래의 작은 평가기로만 푼다:
Constant · Tuple · List · Set · Dict · Name (앞서 푼 상수) · BinOp (+ - * / ** //) · UnaryOp (-) · Call float(x) · int(x) ·
dict(Name, k=v) · re.compile("…") (패턴 문자열만 남긴다) · Path(...) / "..." (문자열로만 이어 붙인다). 그 밖은 건너뛴다 (값 없음).
"""
import ast
import json
import sys
from pathlib import Path

BMS = Path("/home/user/Yonghoon-DEM-DFT/bms-balancing")
FILES = {
    "run": BMS / "scripts/reil_c4a_run.py",
    "launch": BMS / "scripts/reil_c4a_launch.py",
    "outer": BMS / "docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt",
    "judge": BMS / "docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt",
    "end": BMS / "docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt",
    "gate": BMS / "scripts/reil_c4a_env_gate.py",
    "e_run": BMS / "scripts/reil_c4e_run.py",
    "p0": BMS / "scripts/reil_p0.py",
}


class Skip(Exception):
    pass


def ev(node, env):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, (ast.Tuple, ast.List)):
        vals = [ev(e, env) for e in node.elts]
        return tuple(vals) if isinstance(node, ast.Tuple) else vals
    if isinstance(node, ast.Set):
        return sorted(ev(e, env) for e in node.elts)
    if isinstance(node, ast.Dict):
        out = {}
        for k, v in zip(node.keys, node.values):
            if k is None:
                raise Skip("dict unpack")
            out[ev(k, env)] = ev(v, env)
        return out
    if isinstance(node, ast.Name):
        if node.id in env:
            return env[node.id]
        raise Skip(f"name {node.id}")
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -ev(node.operand, env)
    if isinstance(node, ast.BinOp):
        a, b = ev(node.left, env), ev(node.right, env)
        if isinstance(node.op, ast.Div) and isinstance(a, str):
            return a.rstrip("/") + "/" + str(b)
        ops = {ast.Add: lambda x, y: x + y, ast.Sub: lambda x, y: x - y, ast.Mult: lambda x, y: x * y,
               ast.Pow: lambda x, y: x ** y, ast.Div: lambda x, y: x / y, ast.FloorDiv: lambda x, y: x // y}
        for t, f in ops.items():
            if isinstance(node.op, t):
                return f(a, b)
        raise Skip("binop")
    if isinstance(node, ast.Call):
        fn = node.func
        name = fn.id if isinstance(fn, ast.Name) else (f"{fn.value.id}.{fn.attr}" if isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name) else None)
        if name in ("float", "int") and len(node.args) == 1 and not node.keywords:
            return {"float": float, "int": int}[name](ev(node.args[0], env))
        if name == "dict" and len(node.args) == 1:
            base = dict(ev(node.args[0], env))
            base.update({kw.arg: ev(kw.value, env) for kw in node.keywords})
            return base
        if name == "re.compile" and node.args:
            return {"__re__": ev(node.args[0], env)}
        if name == "Path" and len(node.args) == 1:
            return str(ev(node.args[0], env))
        raise Skip(f"call {name}")
    raise Skip(type(node).__name__)


def consts(path: Path) -> dict:
    tree = ast.parse(path.read_bytes().decode("utf-8"), filename=str(path))
    env, lines = {}, {}
    for node in tree.body:
        targets, value = [], None
        if isinstance(node, ast.Assign):
            targets, value = node.targets, node.value
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            targets, value = [node.target], node.value
        else:
            continue
        names = []
        for t in targets:
            if isinstance(t, ast.Name):
                names.append(t.id)
            elif isinstance(t, ast.Tuple) and all(isinstance(e, ast.Name) for e in t.elts):
                names.append(tuple(e.id for e in t.elts))
        try:
            v = ev(value, env)
        except Skip:
            continue
        for n in names:
            if isinstance(n, tuple):
                if isinstance(v, (tuple, list)) and len(v) == len(n):
                    for k, vv in zip(n, v):
                        env[k], lines[k] = vv, node.lineno
            else:
                env[n], lines[n] = v, node.lineno
    return {"values": env, "lines": lines}


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, bytes):
        return {"__bytes__": o.decode("latin-1")}
    return o


def main():
    out = {}
    for key, p in FILES.items():
        c = consts(p)
        out[key] = {"path": str(p), "values": jsonable(c["values"]), "lines": c["lines"],
                    "types": {k: type(v).__name__ for k, v in c["values"].items()}}
    Path(sys.argv[1]).write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    want = {"run": ["APPROVAL_SCOPE", "BINDING_KEYS", "APPROVAL_KEYS", "LIMITS_A", "TIMES_S", "N_WORKERS", "TICK_S", "DISK_EVERY_S",
                    "SOURCES_A_RELPATHS", "INPUT_NAMES", "E3A_RUN_FILES", "P0_RESULT_SHA256", "SEAL_MANIFEST_SHA256", "ARRAYS_MANIFEST_SHA256",
                    "UTIL_BYTES", "RECORD_FILES_A", "STORE_A_NAME", "SUPERVISOR_NAME", "PREP_S", "MEASURE_A", "CLEAN_S", "RECORD_S", "CHILD_WAIT_S"],
            "launch": ["APPROVAL_SCOPE", "BINDING_KEYS", "APPROVAL_KEYS", "LIMITS_A", "TIMES_S", "N_WORKERS", "TICK_S", "DISK_EVERY_S",
                       "CHILD_WAIT_S", "FRAME_RELPATHS", "SOURCES_A_RELPATHS", "DATA_FILES", "EXTRA_EXECUTED", "RECORD_FILES", "STEP_NAME",
                       "SEAL_MANIFEST_SHA256", "C6_LOCK_SHA256", "EVIDENCE_NAME", "SP"],
            "outer": ["ALLOW_S", "SLICE_S_A", "TOTAL_S_A", "RESERVE_S", "START_WAIT_S", "FRAME_COPIES", "FIXED_COPIES", "FRAME_RELPATHS",
                      "K_OVERALL_A", "DATA_SHA256", "FILE_MAX", "COMMIT_MAX", "LAUNCHER_FILES", "OUTER_FILES", "SHELL_FILES", "WATCH", "STEPS"],
            "judge": ["MAX_CALLS", "ALLOW_S", "TOTAL_S_A", "RESERVE_S", "RUN_FILES_A", "FRAME_RELPATHS", "FRAME_COPIES", "BINDING_KEYS",
                      "APPROVAL_KEYS", "APPROVAL_SCOPE", "DISK_NEW_A", "ABSENT", "STAGE_TERMS_A", "DATA_FILES"],
            "end": ["COPIES_A", "OUT", "STEPS"],
            "gate": ["SP", "PINS"],
            "e_run": ["SOURCE_URL", "SOURCE_COMMIT", "UTIL_BYTES", "FETCH_TIMEOUT_S"],
            "p0": ["SHA_XLSX", "SIZE_XLSX", "SHA_UTIL"]}
    for key, names in want.items():
        v, ln = out[key]["values"], out[key]["lines"]
        for n in names:
            print(f"{key:7s} {n:24s} L{ln.get(n, '?')!s:5s} {out[key]['types'].get(n, '-'):6s} {json.dumps(v.get(n, '<없음>'), ensure_ascii=False)[:150]}")


if __name__ == "__main__":
    main()
