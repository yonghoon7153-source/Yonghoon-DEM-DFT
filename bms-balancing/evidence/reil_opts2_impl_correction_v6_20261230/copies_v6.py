"""2b 구현 요청서 v6 의 계산 근거 4 — 사본 표. 구현이 아니다 (judge_model_v6.py 의 모형으로 센다).

같은 값이 두 곳 이상에 적힌 것을 기계로 뽑고, 그 자리마다 '견줌' 인지 '밝힘' 인지를 계산으로 정한다. 사람이 고르는 것은 밝힘의 까닭뿐이다.
바탕은 두 항목이 모두 '받음' 인 정상 기록이다 (그대로 두어도 보류인 것은 무엇을 바꿔도 보류라 견주는지를 말하지 못한다).
  1. 뽑기 — 그 기록 모두의 끝 칸 가운데 우연히 같기 어려운 값 (여덟 자 이상의 글 · 유효 숫자 넷 이상의 수) 을 모은다. 행 밖에 한 번이라도 적힌 값만 본다 — 행 안에만 있는 값은
     두 파일의 사본이고 칸 표 · 사실 표가 다룬다. 적힌 자리의 이름들이 같은 값은 한 묶음이고, 묶음마다 처음 나온 값 하나를 본다.
     우연히 같기 쉬운 값 (작은 수 · 참 거짓 · 짧은 글) 은 5 가 따로 본다.
  2. 한 자리씩 — 그 자리만 가장 가까운 다른 값으로 바꾼다 (해시 → 다른 해시 · 글 → 한 자 더 · 정수 → 1 큰 수 · 실수 → 바로 다음 수). 받지 않으면 (거부이거나 보류이면) 견줌, 받으면 밝힘이다.
     밝힘은 모두 칸 표 (field_table_v6.py 의 `REASONS`) 의 까닭에 들어야 한다.
  3. 여러 자리 — 견주는 자리 하나에서 시작해, 걸린 확인을 넘기는 자리를 찾아 더하기를 되풀이한다. 받는 데에 이르면 없어도 되는 자리를 뺀다.
     견주는 자리의 일부만 함께 바꾼 기록을 받으면 그 자리들은 다른 사실이거나 구멍이다 — 모두 `APART` 에 까닭과 함께 적혀 있어야 한다.
     모두 함께 바꾸면 받는 묶음은 이 기록만으로는 알 수 없는 값이어야 한다 — 실행기의 코드가 값을 정해 둔 것이 섞이지 않았는지 하나씩 보고 `TOGETHER` 에 갈래를 적었다.
  4. v4 의 모형이 받아들인 322 자리 (원장 §225 · copies_unread.out.txt) 가 지금 어느 쪽인가.
  5. 우연히 같기 쉬운 값 — 값만으로 묶으면 다른 사실이 섞이므로 칸의 이름까지 같은 것끼리 묶고, 2 와 3 을 그대로 한다.

usage (저장소 뿌리에서): python3 -I -B …/copies_v6.py [--write]"""
import gc
import importlib.util
import json
import math
import multiprocessing
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


J = sys.modules.get("judge_model_v6") or load("judge_model_v6")
FT = sys.modules.get("field_table_v6") or load("field_table_v6")
TABLE = HERE / "COPIES_v6.json"
OLD = J.BMS / "evidence" / "reil_opts2_impl_v4_review_check_20261224" / "copies_unread.out.txt"
BASES = [n for n in J.NORMAL if n not in J.WAITS]                       # 바탕으로 쓰는 정상 기록
OUTSIDE = tuple(f for f in J.PARTS if f not in ("STORE_A", "ROWS_A"))
APART = {tuple(f"{f}.{k}" for f in ("ROWS_A.rows[]", "STORE_A.phase_a.<unit>[]")): "완료 행의 수다. 그대로 둔 셋은 멈춘 작업의 부분 기록이고, 다른 작업의 수가 우연히 같을 뿐이다"
         for k in ("n_nonfinite", "nit")} | {                          # {자리의 이름들: 까닭} — 값은 같지만 다른 사실인 것
         tuple(f"{f}.error.{k}" for f in ("ROWS_A.rows[]", "STORE_A.phase_a.<unit>[]")): "완료 행이 최적화 중에 만난 오류다. 그대로 둔 셋은 멈춘 작업이 다른 점을 다시 계산하다 만난 오류이고, 글이 같을 뿐이다"
         for k in ("message", "traceback[]", "type")}
TOGETHER = (                                                           # 모두 함께 바꾸면 받는 묶음의 갈래 — (이름, 왜 이 기록만으로는 알 수 없는가, 자리의 이름의 꼴)
    ("행에 적힌 관측", "최적화기와 목적함수가 그때 낸 값과 오류다. 판정기는 목적함수를 다시 계산하지 않는다", (r"^ROWS_A\.rows\[\]\.(x\[\]|fun|nit|n_nonfinite|error\.(type|message|traceback\[\]))$", r"^ROWS_A\.rows\[\]\.structural_partial\.(warnings|n_(?!out_)|nit$|fun|x\[\]|stop_error|reeval_error\.(type|message|traceback))")),
    ("멈춘 작업이 돌려받은 점에 대해 적은 것", "실행기가 그 점에서 셈해 적은 칸 — 증인 · 외삽 라벨 · 오류의 단계 — 이다. 부분 기록에서는 세 사본이 같은지만 본다 (한계로 적었다)", (r"^ROWS_A\.rows\[\]\.structural_partial\.(witness|n_out_[NP]E|reeval_error\.stage)$",)),
    ("시각", "그때 시계를 한 번 읽은 값이다. 다른 시각과의 앞뒤와 한도만 정해진다", (r"\.t_(a0|run0|rec0|return|start|start_rel)$", r"\.t0_utc$", r"\.closed_at\.", r"\.ticks\[\]\[\]$")),
    ("잰 메모리와 디스크 용량", "그때 한 번 잰 값이다", (r"\.resources\.",)),
    ("승인 절과, 그 절이 가리키는 파일의 자리 · 해시", "실행 요청서 · 원장 · 두 목록은 이 기록 밖에 있다. launcher 와 실행기가 시작 전에 저장소의 것과 견준다",
     (r"^HEADER\.approval\.(approval\.|request_sha256|ledger_sha256|section_sha256|binding\.sources_a)",)),
    ("소스 파일의 해시 · 크기와 입력 파일의 크기", "그 파일이 이 기록 밖에 있다. launcher 가 시작 전에 (소스는 끝난 뒤에도) 그 파일을 읽어 견준다", (r"^(IDENTITY\.start|META\.postcheck\.frame)\.<파일>\.",)),
    ("해석기의 판과 저장소의 커밋", "그 기기와 저장소의 그때 상태다", (r"^HEADER\.identity\.record\.version$", r"^META\.records\.")),
)


def pattern(path):
    """자리의 이름 — 파일.경로 (unit · 번호 · 파일 이름은 묶는다)."""
    out = []
    for i, k in enumerate(path):
        out.append("[]" if isinstance(k, int) else ("" if i == 0 else ".") + FT.norm(k, path[i - 1] if i else None))
    return "".join(out)


def telling(v):
    """우연히 같기 어려운 값인가."""
    return len(v) >= 8 if isinstance(v, str) else isinstance(v, (int, float)) and not isinstance(v, bool) and len(re.sub("[^0-9]", "", repr(v)).strip("0")) >= 4


def in_row(path):
    """행의 칸인가 — 두 파일의 사본."""
    return path[:2] in (("STORE_A", "phase_a"), ("ROWS_A", "rows"))


def leaves(rec, files=OUTSIDE):
    out = []

    def go(o, path):
        for k, v in o.items() if isinstance(o, dict) else enumerate(o):
            go(v, path + (k,)) if isinstance(v, (dict, list)) else out.append((path + (k,), v))
    for f in files:
        go(rec[f], (f,))
    return out


def other(v):
    if v is None or isinstance(v, bool):
        return "x" if v is None else not v
    if isinstance(v, str):
        return "0" * len(v) if re.fullmatch("[0-9a-f]{40}|[0-9a-f]{64}", v) else v + "x"
    return v + 1 if isinstance(v, int) else 0.0 if math.isnan(v) else math.nextafter(v, math.inf)


def groups(name):
    """정상 기록 하나 → 우연히 같기 어려운 값과 쉬운 값마다 (값의 수, 자리의 수, {자리의 이름들: (값, {이름: [자리]})})."""
    kinds, out = ({}, {}), []
    for path, v in leaves(J.NORMAL[name](), J.PARTS):
        easy = not telling(v)
        key = (type(v).__name__, repr(v)) + ((next(k for k in reversed(path) if isinstance(k, str)),) if easy else ())
        kinds[easy].setdefault(key, (v, []))[1].append(path)
    for easy, seen in enumerate(kinds):
        seen, by = {k: x for k, x in seen.items() if len(x[1]) > 1 and not all(map(in_row, x[1]))}, {}
        for v, ps in seen.values():
            at = {}
            for p in ps:
                at.setdefault(pattern(p), []).append(p)
            if len(at) > easy:                                         # 쉬운 값은 이름이 다른 자리가 둘 이상일 때만 — 한 이름 안에서 같은 것은 칸 표가 본다
                by.setdefault(tuple(sorted(at)), (v, at))
        out.append((len(seen), sum(len(x[1]) for x in seen.values()), by))
    return out


KEPT = {}


def record(name):
    if name not in KEPT:
        KEPT.clear()
        KEPT[name] = J.NORMAL[name]()
    return KEPT[name]


def judged(rec, places, v):
    """그 자리들을 v 로 바꾼 기록의 판정 — 칸 표의 글자 (`FT.text`). 기록은 되돌려 놓는다."""
    old = []
    for p in places:
        par = FT.at(rec, p[:-1])
        old.append((par, p[-1], par[p[-1]]))
        par[p[-1]] = v
    got = J.judge(rec)
    for par, k, was in reversed(old):
        par[k] = was
    return FT.text(FT.caught(got))


def tried(arg):
    """묶음 하나 → {"한 자리": {이름: 결과}, "함께": [(시작한 이름, 마지막 이름들, 결과)], "바꾼 기록": 수}."""
    base, names, v, at = arg
    rec, new, n, alone = record(base), other(v), 0, {}

    def look(some):
        nonlocal n
        n += 1
        return judged(rec, [p for x in some for p in at[x]], new)
    for x in names:
        got = []
        for p in dict.fromkeys((at[x][0], at[x][-1])):
            got.append(judged(rec, [p], new))
            n += 1
        alone[x] = got[0] if len(set(got)) == 1 else got
    held = [x for x in names if alone[x] != "받음"]
    ends = []
    for start in held:
        if any(start in some for _, some, _ in ends):                   # 앞에서 이미 함께 다룬 자리
            continue
        some, got = [start], look([start])
        while got != "받음":
            rest = [x for x in held if x not in some]
            more = [x for x in rest if look(some + [x]) != got]
            more = more or [x for x in rest if set(got.split(" + ")) & set((alone[x] if isinstance(alone[x], str) else " + ".join(alone[x])).split(" + "))]
            if not more:
                break
            some = some + more
            got = look(some)
        if got == "받음":
            for x in some[:0:-1]:                                      # 없어도 되는 자리를 뺀다
                less = [y for y in some if y != x]
                if look(less) == "받음":
                    some = less
        ends.append((start, sorted(some), got))
    return {"한 자리": alone, "함께": ends, "바꾼 기록": n}


def cell_of(rec, path):
    """칸 표의 이름 — "파일|어느 것|경로"."""
    out = {}
    FT.walk(rec[path[0]], (), (), "", out)
    return next(f"{path[0]}|{lab}|{p}" for (lab, p), qs in out.items() if path[1:] in qs)


def why(cell):
    hit = [n for n, _, pats, _ in FT.REASONS if any(re.fullmatch(q, cell) for q in pats)]
    return hit[0] if len(hit) == 1 else None


def reasons(arg):
    """받은 자리마다 칸 표의 까닭."""
    base, names, v, at = arg
    rec = record(base)
    return {x: why(cell_of(rec, at[x][0])) for x in names}


def old_places():
    """원장 §225 가 세어 둔 322 자리 → [자리의 글]."""
    out = []
    for line in OLD.read_text(encoding="utf-8").splitlines():
        if line.startswith("- "):
            out += [re.sub(r" \(거부: .*\)$", "", x) for x in line.split(": ", 1)[1].split(" · ")] if ": " in line else []
    return out


def old_now(some):
    rec = record("complete")
    where = {".".join(map(str, p)): (p, v) for p, v in leaves(rec)}
    out = []
    for text in some:
        p, v = where[text]
        got = judged(rec, [p], other(v))
        out.append((text, got, why(cell_of(rec, p)) if got == "받음" else None))
    return out


def survey(pool, found):
    """한 갈래의 묶음들 → (값의 수, 자리의 수, [(묶음, 결과, {받은 이름: 까닭})])."""
    jobs, total = {}, [0, 0]
    for name, (n_values, n_places, by) in zip(BASES, found):
        total = [total[0] + n_values, total[1] + n_places]
        for names, (v, at) in by.items():
            jobs.setdefault(names, (name, names, v, at))
    jobs = sorted(jobs.values(), key=lambda j: BASES.index(j[0]))
    got = pool.map(tried, jobs, chunksize=2)
    free = [(b, tuple(x for x in names if g["한 자리"][x] == "받음" or "받음" in g["한 자리"][x]), v, at) for (b, names, v, at), g in zip(jobs, got)]
    return *total, list(zip(jobs, got, pool.map(reasons, free, chunksize=2)))


def kind_of(names):
    """모두 함께 바꾸면 받는 묶음의 갈래 — 하나에만 들어야 한다."""
    hit = [k for k, _, pats in TOGETHER if any(re.search(p, x) for p in pats for x in names)]
    return hit[0] if len(hit) == 1 else hit


def shown(done, title):
    """→ 표의 줄들. 한 자리씩과 여러 자리의 셈을 적는다."""
    apart, bare, whole, fixed, doc = [], [], [], 0, []
    for (base, names, v, at), g, r in done:
        held = sorted(x for x in names if g["한 자리"][x] != "받음")     # 처음 자리와 마지막 자리 가운데 하나라도 받지 않은 이름
        bare += [(base, x) for x, w in r.items() if w is None]
        for start, some, end in g["함께"]:
            if end != "받음":
                fixed += 1
            elif some == held:
                whole.append((base, v, tuple(some)))
            else:
                apart.append((base, v, tuple(some), tuple(x for x in held if x not in some)))
        doc.append({"기록": base, "견줌": {x: g["한 자리"][x] for x in held}, "밝힘": r, "함께": [[some, end] for _, some, end in g["함께"]]})
    pairs, free = sum(len(j[1]) for j, _, _ in done), sum(len(r) for _, _, r in done)
    held_only = sum(all(FT.kind(v) == "보류" for v in ([w] if isinstance(w, str) else w)) for _, g, r in done for x, w in g["한 자리"].items() if x not in r)
    singles = sum(len(dict.fromkeys((at[x][0], at[x][-1]))) for (_, ns, _, at), _, _ in done for x in ns)
    print(f"{title[0]}. 한 자리씩 바꾼 기록 {singles:,} (묶음과 이름마다 처음과 마지막 자리) — 묶음과 이름의 짝 {pairs:,} = 견줌 {pairs - free:,} (그 가운데 보류로만 걸리는 것 {held_only}) + 밝힘 {free}")
    for w, n in Counter(w for _, _, r in done for w in r.values()).most_common():
        print(f"   밝힘 · {w} {n}: " + " · ".join(sorted({x for _, _, r in done for x, y in r.items() if y == w})))
    print(f"{title[1]}. 견주는 자리에서 시작해 함께 바꾼 끝 {len(whole) + fixed + len(apart)} — 모두 함께 바꾸면 받음 {len(whole)} (이 기록만으로는 알 수 없는 것) · 모두 함께 바꿔도 받지 않음 {fixed} · "
          f"일부만 함께 바꿔도 받음 {len(apart)} · 바꾼 기록 {sum(g['바꾼 기록'] for _, g, _ in done):,}")
    kinds = {}
    for base, v, some in whole:
        kinds.setdefault(str(kind_of(some)), []).append(f"{min(some, key=lambda x: (len(x), x))} ({len(some)})")
    for k, some in sorted(kinds.items(), key=lambda x: -len(x[1])):
        print(f"   모두 함께 · {k} {len(some)}: " + " · ".join(sorted(some)))
    for base, v, some, rest in apart:
        print(f"   일부만 · {base} · 값 {str(v)[:60]} · 함께 바꾼 자리 {' · '.join(some)} | 그대로 둔 자리 {' · '.join(rest)} — {APART.get(some, '까닭 없음')}")
    odd = [x for *_, x in whole if not isinstance(kind_of(x), str)]
    return doc, bare, [a[2] for a in apart], odd


def main(write):
    with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:
        found = pool.map(groups, BASES, chunksize=1)
        waits = pool.map(groups, J.WAITS, chunksize=1)                 # 그대로 두어도 보류인 정상 기록에만 있는 묶음 — 세어서 적기만 한다
        hard, easy = (survey(pool, [f[i] for f in found]) for i in (0, 1))
        old = old_places()
        now = [x for part in pool.map(old_now, [old[i::J.WORKERS] for i in range(J.WORKERS)], chunksize=1) for x in part]
    names = sorted({x for j, _, _ in hard[2] for x in j[1]})
    only = [sorted({g for f in waits for g in f[i][2]} - {j[1] for j, _, _ in part[2]}) for i, part in ((0, hard), (1, easy))]
    print(f"0. 정상 기록 {len(J.NORMAL)} 가운데 그대로 받음 {len(BASES)} 을 바탕으로 쓴다. 나머지 {len(J.WAITS)} 에만 있는 묶음 — 우연히 같기 어려운 값 {len(only[0])} · 쉬운 값 {len(only[1])}")
    for g in [*only[0], *only[1]]:
        print("   " + " · ".join(g))
    print(f"1. 정상 기록 {len(BASES)} — 두 곳 이상에 적힌 값 {hard[0]:,} · 자리 {hard[1]:,} · 적힌 자리의 이름이 다른 묶음 {len(hard[2])} · 자리의 이름 {len(names)}")
    doc, bare, apart, odd = shown(hard[2], "23")
    held = [x for x in now if x[1] != "받음"]
    print(f"4. v4 의 모형이 받아들인 자리 {len(now)} — 지금 견줌 {len(held)} · 밝힘 {len(now) - len(held)} (" + " · ".join(f"{w} {n}" for w, n in Counter(x[2] for x in now if x[1] == "받음").most_common()) + ")")
    print(f"5. 우연히 같기 쉬운 값 — 칸의 이름까지 같은 묶음 {len(easy[2])} · 자리의 이름 {len({x for j, _, _ in easy[2] for x in j[1]})}")
    small, bare2, apart2, odd2 = shown(easy[2], ("5 가", "5 나"))
    data = json.dumps({"뜻": "묶음마다 — 한 자리씩 바꿨을 때 걸린 확인 (견줌 — 거부이거나 보류) · 받은 자리와 칸 표의 까닭 (밝힘) · 여러 자리를 함께 바꾼 끝", "자리": names, "묶음": doc,
                       "우연히 같기 쉬운 값의 묶음": small}, ensure_ascii=False, indent=0) + "\n"
    if write:
        TABLE.write_text(data, encoding="utf-8")
    print(f"표는 COPIES_v6.json · sha256 {J.sha(data.encode())}" + ("" if write else f" · 저장된 표와 같음 {TABLE.exists() and TABLE.read_text(encoding='utf-8') == data}"))
    assert not bare + bare2, ("까닭 없는 밝힘", bare + bare2)
    assert set(apart + apart2) == set(APART), "일부만 함께 바꿔도 받는 것의 목록이 적어 둔 것과 다르다"
    assert not odd + odd2, ("갈래가 하나가 아닌 묶음", odd + odd2)


if __name__ == "__main__":
    gc.disable()
    main("--write" in sys.argv)
