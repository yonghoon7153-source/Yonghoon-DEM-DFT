"""정정 기록 2 (`docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_CORRECTION2_20261231.md`) 의 검사 — 인용한 줄 · 수 · 파일의 바이트. 표준 라이브러리만 · 커밋된 파일만 읽는다.
표 둘 (다시 계산한 것 · 근거 파일) 은 이 도구가 이 폴더의 출력에서 짓는다. 기록의 글이 그것과 같지 않거나 인용한 줄에 그 글이 없으면 0 이 아닌 값으로 끝난다.
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_correction2_v6_20261231/check_correction2.py [--write <틀>]"""
import difflib
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMS = HERE.parents[1]
OLD = HERE.parent / "reil_opts2_impl_correction_v6_20261230"
DOC = BMS / "docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_CORRECTION2_20261231.md"
KEPT = {"docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md": "cf352a6a829d21d25ba75bd3534664cc64a3d1ccc72956341bb36f464236c6be",
        "docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_CORRECTION_20261230.md": "d0be573db7d64d83af43b9613dd5e2f9fbcf853531570bd51191dac267570285"}
OLD_FOLDER = ("fb151059af67fb27c41129e833a77f9ef1e134514a444b2b864a06220e006d42", 41)      # 원장 §239 가 효력을 준 바이트
REQ, COR = KEPT
# (파일, 줄, 그 줄에 있어야 하는 글)
CITED = [("scripts/reil_c4_monitor.py", (202, 205), ['elif st:', '"state": "STARTED_INTERRUPTED"', '"interrupt_reason": reason}']), ("scripts/reil_c4_monitor.py", (210, 211), ['"NOT_STARTED"', "작업자가 끝난 뒤 남은 작업"]),
         ("scripts/reil_c4a_run.py", (1415, 1417), ['elif state in ("STARTED_INTERRUPTED", "NOT_STARTED"):', 'r.get("interrupt_reason")', 'row_errs.append(("field"']),
         ("scripts/reil_c4a_run.py", (1427, 1427), ['"ok": all(v["integrity_ok"]']), ("scripts/reil_c4a_run.py", (1530, 1533), ['integrity.get("ok") is not True', "ROW_INTEGRITY_A — 구조적 행 오류가 있는 run unit"]),
         (f"evidence/{OLD.name}/judge_model_v6.py", (1515, 1519), ['r["state"] == "COMPLETED" and not row_ok', '"legit_incomplete"']), (f"evidence/{OLD.name}/judge_model_v6.py", (2536, 2539), ["def defects(r):", "return [], []"]),
         (f"evidence/{OLD.name}/judge_model_v6.py", (2689, 2689), ['"legit_incomplete"']), (COR, (123, 123), ["유효한 실행 175 · 유효하지 않지만 앞뒤가 맞는 것 21"]), (COR, (290, 290), ["`valid` — 유효한 실행 175 / `invalid` 21"]),
         (REQ, (1294, 1294), ["test_t05_synthetic_records_match_the_runner"]), (REQ, (429, 429), ["그 실행은 유효할 수 있다"]), (REQ, (501, 501), ["`_completed_errors` :1327"]), (REQ, (1573, 1573), ["`finished_notice_lost_in_the_queue`"]),
         (REQ, (1564, 1564), ["유효하지 않지만 앞뒤가 맞는"]), (REQ, (716, 716), ["세기만 했다"]), (REQ, (1739, 1739), ["끝만 잃으면 감시는 그 행을 하던 것으로 적은 채 중지 없이 끝난다"])]
WHAT = {"judge_model_v6": "등록한 기록 모두의 답", "checks_table_v6": "확인의 표", "field_table_v6": "칸을 하나씩 바꾼 표", "field_table_v6_checks": "확인을 하나씩 뺀 판정기", "field_table_v6_shape": "실제 기록의 칸과 견줌",
        "copies_v6": "두 곳에 적힌 값의 한 자리만 바꾼 표", "facts_v6": "여러 곳에 적힌 사실의 일부만 바꾼 표", "facts_v6_pieces": "그 사실의 자리를 일부만 바꿔도 받는 조각", "replay_v6": "2026-12-08 의 규칙 기록", "filter_v6": "최적화기가 점을 거르고 고르는 식",
        "random_runs_v6": "무작위 정상 실행과 그 변조", "cases_v6": "경우마다 바탕과 바뀐 칸"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def changed_lines(name):
    a, b = ((d / f"{name}.out.txt").read_text(encoding="utf-8").splitlines() for d in (OLD, HERE))
    ops = [op for op in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if op[0] != "equal"]
    return sum(max(j - i, l - k) for _, i, j, k, l in ops), len(b)


def table():
    """출력마다 — 앞 폴더의 것과 다른 줄의 수, 그 폴더의 JSON 이 같은 바이트인가, 다른 까닭."""
    rows = ["| 다시 계산한 것 | 출력에서 다른 줄 / 모든 줄 | 시험이 쓰는 표 | 다른 까닭 |", "|---|---|---|---|"]
    json_of = {"checks_table_v6": "CHECKS_v6.json", "field_table_v6": "FIELD_TABLE_v6.json", "copies_v6": "COPIES_v6.json", "facts_v6": "FACTS_v6.json"}
    for name, what in WHAT.items():
        n, whole = changed_lines(name)
        j = json_of.get(name)
        same = "—" if j is None else f"`{j}` " + ("같은 바이트" if (HERE / j).read_bytes() == (OLD / j).read_bytes() else "다르다")
        rows.append(f"| {what} (`{name}.out.txt`) | {n} / {whole} | {same} | {WHY[name] if n else '—'} |")
    return "\n".join(rows)


WHY = {"judge_model_v6": "기록의 이름 하나 — 답은 그대로다", "copies_v6": "보류가 되는 정상 기록에만 있는 묶음의 수와 그 목록 (아래)", "random_runs_v6": "무작위로 지은 실행의 구성을 센 줄 하나 (아래)",
       "facts_v6_pieces": "찾으면서 판정한 기록의 수 넷 (아래) — 조각은 그대로 0",
       "cases_v6": "바탕의 이름 다섯과, 그 기록에서 거짓이 되는 옛 항목의 목록 여섯 줄"}      # 다른 줄이 있는데 까닭이 없으면 여기서 멈춘다


def files():
    rows = ["| 파일 | 크기 | sha256 |", "|---|---|---|"]
    for p in sorted(HERE.iterdir()):
        if p.name not in ("check_correction2.out.txt",):
            rows.append(f"| `{p.name}` | {p.stat().st_size:,} | `{sha(p)}` |")
    return "\n".join(rows)


def problems(text):
    out = []
    for rel, (a, b), some in CITED:
        lines = "\n".join((BMS / rel).read_text(encoding="utf-8").splitlines()[a - 1:b])
        out += [f"{rel}:{a}–{b} 에 없다 — {x}" for x in some if x not in lines]
    out += [f"바뀌면 안 되는 문서가 바뀌었다 — {rel}" for rel, want in KEPT.items() if sha(BMS / rel) != want]
    whole = "".join(f"{p.name} {sha(p)}\n" for p in sorted(OLD.iterdir()))
    if (hashlib.sha256(whole.encode("utf-8")).hexdigest(), len(whole.splitlines())) != OLD_FOLDER:
        out.append("정정 기록 1 의 폴더가 바뀌었다")
    for title, body in (("다시 계산한 것", table()), ("근거 파일", files())):
        if body not in text:
            out.append(f"기록의 표 ({title}) 가 이 폴더의 출력에서 지은 것과 다르다")
    said = (HERE / "difference_v6.out.txt").read_text(encoding="utf-8")
    for x in ("유효한 실행 174 · 유효하지 않지만 앞뒤가 맞는 것 22", "두 모형으로 지은 기록 1143 — 내용이 다른 것 6 · 답이나 걸린 확인이 다른 것 0", "나머지 1137 은 바이트까지 같은 기록이고"):
        if x not in said:
            out.append(f"견준 출력에 없다 — {x}")
    model = (HERE / "judge_model_v6.out.txt").read_text(encoding="utf-8")
    for x in ("정상 기록 196 — 받음 97 · 보류 99 · 거부 0", "앞뒤가 어긋난 기록 942 — 받음 0 · 보류 135 · 거부 807"):
        if x not in model:
            out.append(f"모형의 출력에 없다 — {x}")
    copies = (HERE / "copies_v6.out.txt").read_text(encoding="utf-8")
    if "나머지 99 에만 있는 묶음 — 우연히 같기 어려운 값 20 · 쉬운 값 12" not in copies:
        out.append("사본 표의 출력에 없다 — 20 · 12")
    runs = (HERE / "random_runs_v6.out.txt").read_text(encoding="utf-8")
    out += [f"무작위 실행의 출력에 없다 — {x}" for x in ("인계할 unit 이 없는 실행 237 ·", "끝 기록을 쓴 뒤에 무효가 된 실행 25 ·") if x not in runs]
    pieces = (HERE / "facts_v6_pieces.out.txt").read_text(encoding="utf-8")
    if "갈리는 사실 86 에서 0 (판정한 기록 72924) · 고정한 사실 114 에서 0 (판정한 기록 14440)" not in pieces:
        out.append("조각을 찾은 출력에 없다 — 72924 · 14440")
    out += [f"시험이 맞추는 표가 앞 폴더와 다르다 — {j}" for j in ("CHECKS_v6.json", "FIELD_TABLE_v6.json", "COPIES_v6.json", "FACTS_v6.json") if (HERE / j).read_bytes() != (OLD / j).read_bytes()]
    for m in re.findall(r"\{\{[^}]*\}\}", text):
        out.append(f"채우지 않은 자리 {m}")
    return out


def main(argv):
    if argv[:1] == ["--write"]:
        t = Path(argv[1]).read_text(encoding="utf-8").replace("{{TABLE}}", table()).replace("{{FILES}}", files())
        DOC.write_text(t, encoding="utf-8")
    text = DOC.read_text(encoding="utf-8")
    bad = problems(text)
    print(f"인용한 줄 {len(CITED)} · 근거 파일 {len(files().splitlines()) - 2} · 다시 계산한 출력 {len(WHAT)} · 문제 {len(bad)}", *bad, sep="\n  ")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
