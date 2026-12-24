"""기록의 행 밖 칸에서 같은 값이 두 곳 이상에 적힌 것을 기계로 찾고, 그 자리를 하나씩만 바꾼 기록을 요청서 v4 의 모형이 받아들이는지 센 것 (REIL-COBYQA-OPTS-IMPL-v4 회신 확인 · 구현이 아니다).

표준 라이브러리만 쓴다. 불러 쓰는 것은 커밋된 근거 모형 (evidence/reil_opts2_impl_request_v4_20261224 의 judge_model_v4 · cases_v4) 뿐이다. 파일을 쓰지 않는다.
- '받아들여짐' 은 새 두 항목 (시작점 · 옵션) 이 모두 참이라는 뜻이다. 지금 판정기 초안의 다른 항목 가운데 기록만으로 정해지는 23 (cases_v4.current_items) 이 그 기록을 거부하는지도 함께 적는다.
- 고친 값은 '말이 되는 다른 값' 하나다 (해시 → 다른 해시 · 글 → 다른 글 · 수 → 1 큰 수). 행 (STORE_A · ROWS_A) 은 넣지 않았다 — 거기의 사본은 요청서 §4-10 의 (가) 가 다룬다.
- 우연히 같은 값도 섞인다 (예: 두 wave 의 작업자 시각은 합성 기록을 같은 틀에서 찍어 낸 것이라 같다). 그래서 이 목록은 '한 사실의 사본' 의 후보이고, 사실인지는 생산 코드의 줄로 정해야 한다.

usage: /usr/bin/python3 -I -B copies_unread.py <저장소>"""
import gc
import importlib.util
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

EV = Path(sys.argv[1]) / "bms-balancing/evidence/reil_opts2_impl_request_v4_20261224"


def load(name):
    spec = importlib.util.spec_from_file_location(name, EV / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


J = load("judge_model_v4")
OLD = load("cases_v4").current_items
WORDS = ("COMPLETED", "NOT_STARTED", "WITHIN_900", "INTERRUPTED", "SUPERVISOR", "UNDETERMINED")


def distinct(v):
    """우연히 겹치지 않을 값 — 긴 글 · 유효 숫자 넷 이상의 수."""
    if isinstance(v, str):
        return len(v) >= 8 and v not in WORDS
    return isinstance(v, (int, float)) and not isinstance(v, bool) and len(re.sub(r"[^0-9]", "", repr(v)).strip("0")) >= 4


def walk(o, p, out):
    for k, v in o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else ():
        if isinstance(v, (dict, list)):
            walk(v, p + (str(k),), out)
        elif distinct(v):
            out[json.dumps(v, ensure_ascii=False)].append(p + (str(k),))


def kind(path):
    """자리의 갈래 — 읽는 사람을 위한 묶음."""
    s = ".".join(path)
    if "argv" in path:
        return "명령줄 인자 (HEADER.argv · META.argv · 기록 명령)"
    if "record_files" in path or "run_files" in path:
        return "파일 이름의 목록"
    if "worker_end" in path or "workers" in path:
        return "작업자의 시각 (틀에서 찍어 낸 같은 값)"
    if re.search(r"\.(sha256|bytes|sha256_arg|lock_sha256\w*|manifest_lock_entry|expected)$", s):
        return "파일의 해시와 크기"
    if "path" in path[-1] or "path" in path or str(path[-1]) in ("cwd", "prefix", "venv", "work", "out", "evidence", "xlsx", "util_file", "arrays_dir", "seal_path", "executable", "pycache_prefix", "origin"):
        return "파일과 폴더의 자리"
    return "그 밖 (모듈을 찾은 방식 · 파이썬 판 · 커밋 · 종류)"


def main():
    gc.disable()
    rec, where = J.NORMAL["complete"](), defaultdict(list)
    for f in J.PARTS:
        if f not in ("STORE_A", "ROWS_A"):
            walk(rec[f], (f,), where)
    groups = {v: ps for v, ps in where.items() if len(ps) > 1}
    assert all(x[0] is True for x in J.judge(rec).values()) and all(OLD(rec).values())
    free, old_says, tested = defaultdict(list), {}, 0
    for v, ps in groups.items():
        was = json.loads(v)
        new = "0" * 64 if isinstance(was, str) and re.fullmatch(r"[0-9a-f]{64}", was) else was + "′" if isinstance(was, str) else was + 1
        for p in ps:
            o = rec
            for k in p[:-1]:
                o = o[int(k)] if isinstance(o, list) else o[k]
            k = int(p[-1]) if isinstance(o, list) else p[-1]
            o[k] = new
            tested += 1
            if all(x[0] is True for x in J.judge(rec).values()):
                free[v].append(p)
                old_says[p] = [name for name, ok in OLD(rec).items() if not ok]
            o[k] = was
    places = [p for ps in free.values() for p in ps]
    print(f"행 밖의 칸 가운데 두 곳 이상에 적힌 값 {len(groups)} 가지 · 자리 {tested:,} — 하나씩만 바꾼 기록 {tested:,}")
    print(f"새 두 항목이 받아들임 {len(places)} 자리 (값 {len(free)} 가지) · 그 가운데 지금 항목 23 이 거부 {sum(bool(old_says[p]) for p in places)} · 아무도 거부하지 않음 {sum(not old_says[p] for p in places)}")
    print("거부한 지금 항목:", " · ".join(f"{k} {n}" for k, n in Counter(x for p in places for x in old_says[p]).most_common()) or "없음")
    print("아무도 거부하지 않는 자리의 갈래:", " · ".join(f"{k} {n}" for k, n in Counter(kind(p) for p in places if not old_says[p]).most_common()))
    print("봉인 MANIFEST 의 해시와 옵션 표의 해시는 이 목록에 있는가:", any(("c678341e" in v or "dc4a6d04" in v or v.strip('"') == J.PIN["seal"]) for v in free))
    for v, ps in sorted(free.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        print(f"- {v[:90]} — 적힌 곳 {len(groups[v])} · 혼자 바꿔도 받아들임 {len(ps)}: " + " · ".join(".".join(p) + ("" if not old_says[p] else f" (거부: {' '.join(old_says[p])})") for p in ps))


main()
