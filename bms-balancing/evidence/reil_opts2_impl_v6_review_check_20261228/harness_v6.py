"""두 창의 v6 회신을 다시 확인하는 스크립트들이 함께 쓰는 틀 (구현 아님). 요청서 v6 의 근거로 커밋한 우리 모형만 부르고, 파일을 쓰지 않는다.
고친 규칙은 모형의 글을 메모리에서 바꿔 본 것이라 커밋된 모형은 그대로다. 저장소 안에서 `python3 -I -B <스크립트>` 로 부른다."""
import importlib.util
import sys
import types
from pathlib import Path

EVIDENCE = "bms-balancing/evidence/reil_opts2_impl_request_v6_20261228"
REPO = next(p for q in (Path(__file__).resolve(), Path.cwd() / "x") for p in q.parents if (p / EVIDENCE).is_dir())
TOOLS = REPO / EVIDENCE
SRC = (TOOLS / "judge_model_v6.py").read_text(encoding="utf-8")
GEN_MARK = "# ================================================================ 4. "                      # 여기부터는 기록을 짓는 쪽이다


def load(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


J, F = load("judge_model_v6"), load("facts_v6")
NORMAL = J.NORMAL


def judge_with(*edits):
    """모형의 판정 쪽 (1–3 절) 의 글만 고친 판정 함수. 고칠 글은 한 번만 나와야 한다."""
    text = SRC.split(GEN_MARK)[0]
    for old, new in edits:
        assert text.count(old) == 1, (text.count(old), old[:90])
        text = text.replace(old, new)
    m = types.ModuleType("judge_only")
    m.__file__ = str(TOOLS / "judge_model_v6.py")
    exec(compile(text, "judge_only", "exec"), m.__dict__)
    return m.judge


def said(got):
    """항목마다 답 — 보류면 걸린 확인 전부, 거부면 처음 걸린 것."""
    out = []
    for item, (ok, no, name, where, _, word, held) in got.items():
        if word == "보류":
            out.append(f"{item} 보류 " + " + ".join(f"{a} {b}" + (f" ({c})" if c else "") for a, b, c in held))
        elif not ok:
            out.append(f"{item} {word} {no} {name}" + (f" ({where})" if where else ""))
    return " · ".join(out) or "받음"


def rehashed(rec, base):
    """바뀐 파일의 대체 해시 · 두 사본 · 끝 기록의 해시까지 새로 맞춘다 (실제 파일로 만들 때와 같은 차례)."""
    for n in [n for n in J.RECORDED if not J.eq(rec[n[:-5]], base[n[:-5]])]:
        v = J.HASHES[n] + "′"
        rec["mat"]["rec_sha"][n] = rec["END_RECORD"]["records_before_end"]["files"][n] = rec["RUN_A"]["record"]["files"][n] = v
        if n == "STORE_A.json":
            for f in ("END_RECORD", "RUN_A"):
                rec[f]["store_publish"].update(sha256=v)
    if not J.eq(rec["END_RECORD"], base["END_RECORD"]):
        rec["mat"]["rec_sha"]["END_RECORD.json"] = rec["RUN_A"]["record"]["files"]["END_RECORD.json"] = J.HASHES["END_RECORD.json"] + "′"


def forged(base, change):
    """정상 기록 하나를 짓고 고친 뒤 해시까지 맞춘 기록."""
    old = NORMAL[base]()
    rec = J.clone(old)
    change(rec)
    rehashed(rec, old)
    return rec


def differs(base, rec):
    """바탕과 다른 칸의 수."""
    a = NORMAL[base]()
    return len(F.diff({k: v for k, v in a.items() if k != "mat"}, {k: v for k, v in rec.items() if k != "mat"}))


def model_with(*edits):
    """모형 전체 (판정 쪽과 기록을 짓는 쪽) 의 글을 메모리에서 고친 모듈. 고칠 글은 한 번만 나와야 한다."""
    text = SRC
    for old, new in edits:
        assert text.count(old) == 1, (text.count(old), old[:90])
        text = text.replace(old, new)
    m = sys.modules["model_fixed"] = types.ModuleType("model_fixed")
    m.__file__ = str(TOOLS / "judge_model_v6.py")
    exec(compile(text, "model_fixed", "exec"), m.__dict__)
    return m
