"""2b 구현 요청서 v6 에 넣은 수와 표 — 모두 이 폴더의 출력 (*.out.txt) · JSON · 모형에서 읽는다. 구현이 아니고 계산도 하지 않는다.

`numbers()` → {이름: 글}. 요청서를 지을 때 이 이름의 자리에 넣었고, `check_request.py` 는 지금의 출력에서 다시 읽은 값으로 채운 토막이 요청서에 그대로 있는지 본다.
출력끼리 맞아야 하는 것 (같은 수가 두 출력에 있는 것 · 부분의 합) 도 여기서 본다. 어긋나면 멈춘다."""
import hashlib
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = sys.modules.get("copies_v6") or load("copies_v6")                      # 사본 표의 도구 — 모형 (J) 과 칸 표의 도구 (FT) 를 함께 읽는다
J, FT = C.J, C.FT
TOOLS = ("judge_model_v6.py", "loop_v6.py", "field_table_v6.py", "FIELD_TABLE_v6.json", "copies_v6.py", "COPIES_v6.json", "facts_v6.py", "FACTS_v6.json", "checks_table_v6.py", "CHECKS_v6.json")
FIFTEEN = ("STORE_A", "ROWS_A", "SUPERVISOR_A", "HEADER", "IDENTITY", "COUNTS", "ROW_INTEGRITY_A", "WARNINGS", "RULE_A", "RESOURCES", "OPERATION", "END_RECORD", "RUN_A", "META", "PRECHECK")
WORDS = {3: "셋", 4: "넷", 5: "다섯", 6: "여섯", 7: "일곱", 8: "여덟", 9: "아홉", 10: "열", 11: "열하나", 12: "열둘", 13: "열셋", 14: "열넷", 15: "열다섯", 16: "열여섯"}


def n(v):
    return int(str(v).replace(",", ""))


def c(v):
    return f"{n(v):,}"


def one(pat, text):
    """그 꼴이 꼭 한 번 나오는 자리."""
    got = re.findall(pat, text)
    assert len(got) == 1, (pat, len(got), got[:5])
    return got[0]


def md5ish(name):
    b = (HERE / name).read_bytes()
    return f"{len(b):,} B `{hashlib.sha256(b).hexdigest()}`"


def out(name):
    return (HERE / f"{name}.out.txt").read_text(encoding="utf-8")


def judged(jm, NUM):
    """judge_model_v6.out.txt — 정상 기록 · 받지 말아야 할 기록 · 하나씩 뺀 판정기 · 전체 크기."""
    NUM["정상"], NUM["정상받음"], NUM["정상보류"] = one(r"(?m)^A\. 정상 기록 (\d+) — 받음 (\d+) · 보류 (\d+) · 거부 0\.", jm)
    names, held = list(J.NORMAL), dict(J.WAITS)
    assert len(names) == n(NUM["정상"]) and len(held) == n(NUM["정상보류"]) and set(held) <= set(names)
    bad = [k for k in names if k.startswith("invalid_") or k == "waves_zero"]
    NUM["무효기록"], NUM["유효기록"] = str(len(bad)), str(len(names) - len(bad))
    v5 = (HERE.parent / "reil_opts2_impl_request_v5_20261224" / "judge_model_v5.out.txt").read_text(encoding="utf-8").split("\nB. ")[0]
    v5 = re.findall(r"(?m)^  ([a-z0-9_]+): start_match 참", v5)
    more = set(names) - set(v5)
    assert len(v5) == len(set(v5)) == 77 and set(v5) <= set(names)
    NUM["옛정상"], NUM["더한정상"], NUM["더한보류"], NUM["더한받음"] = str(len(v5)), str(len(more)), str(len(more & set(held))), str(len(more - set(held)))
    NUM["덮은보류"], NUM["안덮은보류"] = covered(held)
    NUM["경우"], NUM["경우보류"], NUM["경우거부"] = one(r"(?m)^B\. 참이 아니거나 앞뒤가 어긋난 기록 (\d+) — 받음 0 · 보류 (\d+) · 거부 (\d+)\.", jm)
    some = []
    for title, group in J.CASES.items():
        whole, a, b = one(rf"(?m)^  {re.escape(title)} (\d+) — 받음 0 · 보류 (\d+) · 거부 (\d+)$", jm)
        assert n(whole) == len(group) == n(a) + n(b), title
        some.append((title, n(whole), n(a), n(b)))
    assert [t for t, *_ in some] == ["폴더의 사본으로도 보는 것", "확인 함수를 바로 불러서만 보는 것", "v4 에서 더한 것", "v5 에서 더한 것", "v6 에서 더한 것", "줄인 표 밖의 unit 의 부분 기록 (이은 표 · A2 하나 · 여섯째 wave 의 행 9 하나)",
                                     "줄인 표 밖의 unit 의 완료 행 (전체 크기 · A2 하나 · 행 3 – 10 하나)"]
    assert sum(v[1] for v in some) == n(NUM["경우"]) and sum(v[2] for v in some) == n(NUM["경우보류"]) and sum(v[3] for v in some) == n(NUM["경우거부"])
    NUM["폴더경우"], NUM["바로경우"], NUM["새경우"], NUM["밖부분"], NUM["밖행"] = str(some[0][1]), str(sum(v[1] for v in some[1:])), str(some[4][1]), str(some[5][1]), str(some[6][1])
    NUM["작은경우"], NUM["옛경우"] = str(sum(v[1] for v in some[:6])), str(sum(v[1] for v in some[:4]))
    far = [[sum(c[0].startswith(p) for c in group) for p in ("a2_", "later_", "a1_")] for group in list(J.CASES.values())[5:]]
    assert far[0][0] == far[0][1] and far[1][0] == far[1][1] + 1 and far[0][2] == 1 and far[1][2] == 4 and [sum(v) for v in far] == [some[5][1], some[6][1]]
    NUM["밖행마다"], NUM["밖행에이"] = str(far[1][1]), str(far[1][0])         # 확인마다 A2 하나와 행 3 – 10 하나 · 간격 제약이 없는 영역만의 것 하나 (a2_) · A1 과 A2 의 짝을 보는 것 넷 (a1_). 부분 기록의 a1_ 하나는 줄인 표의 것이다
    NUM["이은정상"], NUM["이은경우"], a, b, d, NUM["이은더함"] = one(
        r"(?m)^  이은 표 — wave 일곱인 표 \(`JOINED`\) 로 다시 지은 정상 기록 (\d+) 과 경우 (\d+): 답과 걸린 확인이 모두 줄인 표에서와 같다 \(받음 (\d+) · 보류 (\d+) · 거부 (\d+)\)\. 확인 하나가 더 걸리는 것 1: (\w+)$", jm)
    assert NUM["이은정상"] == NUM["정상"] and n(NUM["이은경우"]) == sum(v[1] for v in some[:5]) and a == NUM["정상받음"] and n(b) == n(NUM["정상보류"]) + sum(v[2] for v in some[:5]) and n(d) == sum(v[3] for v in some[:5])
    assert list(J.ON_JOINED) == [NUM["이은더함"]] == ["last_row_of_a_slow_unit_made_up"] and len(J.plan(J.JOINED, {}, J.MAT["npy"])) == 7
    NUM["깨짐"] = one(r"읽지 못하거나 꼴이 다른 파일 15 × 5 = (\d+) ", jm)
    NUM["확인"], NUM["확인시작점"], NUM["확인옵션"], NUM["확인보류"] = one(
        r"(?m)^C\. 모형이 나눈 확인 (\d+) \(시작점 (\d+) · 옵션 (\d+) · 그 가운데 어긋나면 보류인 것 (\d+)\)\. 하나씩 뺀 판정기를 무엇이 알아채는지는 field_table_v6\.py --checks 가 본다$", jm)
    NUM["확인거부"] = str(n(NUM["확인"]) - n(NUM["확인보류"]))
    assert n(NUM["확인보류"]) == len(J.HOLD)
    NUM["빠르기"], same = one(r"앞에서 지난 행과 wave 를 다시 보지 않는 빠른 길과 매번 다시 보는 길 — 같은 결과 (\d+) / (\d+) \(작은 기록 전부 · 까닭과 쓴 확인의 이름까지\)", jm)
    assert NUM["빠르기"] == same == str(n(NUM["정상"]) + n(NUM["작은경우"]))
    for k, name in (("전체완주", "full_complete"), ("전체중단", "full_stopped_at_row_9"), ("전체건너뜀", "full_without_the_rho_of_row_10"), ("전체긴", "full_with_a_long_first_wave"), ("전체실제", "full_20261208")):
        NUM[k] = one(rf"(?m)^  {name}: start_match 받음 · options_binding 받음 · 대조 ([\d,]+) ", jm)
    assert list(J.FULL) == ["full_complete", "full_stopped_at_row_9", "full_without_the_rho_of_row_10", "full_with_a_long_first_wave", "full_20261208"]
    NUM["전체수"], NUM["이름조건"] = str(len(J.FULL)), str(len(J.SHOWS))
    v5_held = [k for k in v5 if k in held]
    assert v5_held == ["first_wave_stop_midway", "stopped_after_all_rows_finished", "last_task_seen_too_late", "rows_accepted_within_the_tolerance", "error_read_long_after", "notices_lost_at_the_stop",
                       "notices_held_back_at_the_stop", "dead_worker_while_the_others_went_on"], v5_held
    NUM["옛정상보류"] = str(len(v5_held))
    NUM["이확인만"] = str(sum([tuple(v) for v in want] == [(9, "rule_record", J.IN_A_STOP)] for want in held.values()))
    left = {round(J.NORMAL[k]()["SUPERVISOR_A"][0]["remaining"], 4) for k in ("deadline_with_one_unit_left", "deadline_during_a_memory_sample_with_one_unit_left", "deadline_during_a_disk_sample_with_one_unit_left")}
    assert len(left) == 1
    NUM["늦은부름"], NUM["늦은부름앞"], NUM["빠른평가"] = f"{min(left):.0f}", f"{J.REAL_LINES[0]['limits']['measure'] - min(left):,.0f}", str(J.quick.keywords["c"])
    assert set(J.SHOWS) == set(J.NORMAL) | set(J.FULL)                      # 정상 기록마다 이름이 말하는 일이 정말 있는지 본다
    NUM["실제행"] = one(r"(?m)^  full_20261208: start_match 받음 · options_binding 받음 · 대조 [\d,]+ \(관측 일치 ([\d,]+) ", jm)
    NUM["한점unit"], NUM["한점적은"], NUM["한점많은"], NUM["한점비"] = one(r"반경 0\.1 의 것이라고 적은 기록: start_match 보류 7 twin_rows \(다른 시작점의 같은 점\) · options_binding 받음 — .*? 비트까지 같은 행이 unit (\d+) 모두에 있다: 적은 곳 (\d+) · 많은 곳 (\d+), 돌아온 행의 (\d+ – \d+) %", jm)
    w = re.findall(r"(?m)^  (.+?): 줄인 표의 시험 (\d+) 가운데 깨진 것 (\d+) · 줄인 표 밖의 부분 기록 (\d+) 가운데 깨진 것 (\d+) · 전체 크기에서 받지 않은 정상 기록 (.+)$", jm)
    assert len(w) == 6 and {v[2] for v in w} == {"0"} and {v[3] for v in w} == {NUM["밖부분"]} and all(v[5].strip() for v in w)
    NUM["줄인시험"] = w[0][1]
    alone = [re.findall(r"full_\w+", v[5]) for v in w]
    assert [len(v) for v in alone[3:]] == [1, 1, 1] and [v[0] for v in alone[3:]] == ["full_stopped_at_row_9", "full_20261208", "full_with_a_long_first_wave"]      # §3-4 의 글 — 뒤의 셋은 저마다 전체 크기 하나가 잡는다
    NUM["밖부분이잡음"] = str(sum(v[4] != "0" for v in w))
    assert re.search(r"(?m)^  같은 기록 15 / 15: ", jm)
    # 경계를 조금 옮긴 거짓 (§4-10 의 끝 4)
    late, moved = one(r"slow_unit_in_a_stopped_wave — unit 의 마지막 행이 첫 시작에서 ([\d.]+) s 에 끝난 것을 한도 안으로: (.+)", jm)
    moved = re.findall(r"([\d.]+) s → 보류 ([^·]+)", moved)
    assert [float(a) for a, _ in moved] == [899.95, 899.5, 899.0, 895.0, 890.1, 888.0, 840.0] and all("4 unit_verdict (900 s 바로 아래)" in b for _, b in moved[:5]) and all("13 loop_relation (쉬지 않는 작업자)" in b for _, b in moved[5:]) and all("9 rule_record (멈춘 wave 의 unit)" in b for _, b in moved)
    NUM["늦은끝"], NUM["당긴곳"] = f"{float(late):g}", WORDS[len(moved)]
    _, NUM["늦은반환"], told = one(r"invalid_returned_too_late — 마지막 wave 가 돌아온 뒤 ([\d.]+) s 에, 정리 마감을 ([\d.]+) s 넘겨 기록을 시작한 실행을 마감 앞에 시작했다고: (.+)", jm)
    told = re.findall(r"([\d.]+) s 앞 → 보류 ", told)
    assert float(told[0]) == 0.5 and "→ 거부" not in told and "→ 받음" not in told
    NUM["늦은반환"], NUM["당긴자리"] = f"{float(NUM['늦은반환']):g}", WORDS[len(told)]
    NUM["남은산출"], more = one(r"waves_zero — 돌아온 행이 있었는데 wave 를 부른 적이 없다고 적고 산출은 그대로 둔 것: 행 (\d+) 개 몫까지 받음 \(인계는 어차피 0\) · (\d+) 개부터 start_match 보류 13 output_size \(돌아온 행의 수\) · options_binding 받음", jm)
    assert n(more) == n(NUM["남은산출"]) + 1
    NUM["남은산출걸림"] = more
    lies = re.findall(r"(?m)^    worker_held_by_one_task_until_a_stop — .+?: 지어낸 완료 (\d+) · 바퀴 \+0 · 인계 (\d+) → (\d+) · start_match 보류 9 rule_record \(멈춘 wave 의 unit\) · options_binding 받음 · 이 확인을 빼면 start_match 받음 · options_binding 받음$", jm)
    assert len(lies) == 2 and lies[0][0] == "1" and all(n(b) > n(a) for _, a, b in lies)
    NUM["반쪽"], a, b, few = one(r"(?m)^    그 확인을 반만 옮긴 판정기 (\d+) — 정상 (\d+) 과 보류인 경우 (\d+) 가운데 답이 갈리는 기록의 수 \(가장 적은 것 (\d+)\): ", jm)
    assert n(NUM["반쪽"]) == len(J.HALF) and a == NUM["정상"] and n(few) > 0
    NUM["까닭수"] = str(len(J.REASONS))
    NUM["끝났다고인계"] = " → ".join(one(r"(?m)^    마지막 wave 에서 작업 하나만 남은 채 메모리로 멈춘 실행을, 그 작업까지 끝나 중지 없이 돌아왔다고 통째로 고쳐 적은 것: 지어낸 완료 1 · 다른 행은 그대로 · 인계 (\d+) → (\d+) · start_match 받음 · options_binding 받음$", jm))
    NUM["지어낸하나인계"], NUM["지어낸여럿"], NUM["지어낸여럿인계"] = f"{lies[0][1]} → {lies[0][2]}", lies[1][0], f"{lies[1][1]} → {lies[1][2]}"
    one(r"complete — ρ 의 값을 정하지 않는 성분 \(작업 903 의 J_V\) 을 1\.0 에서 0\.9 로: (start_match 받음 · options_binding 받음)", jm)


def covered(held):
    """보류인 확인 가운데 보류가 되는 정상 기록이 덮는 수와, 덮지 못하는 것의 이름."""
    seen = {(name, where) for want in held.values() for _, name, where in want}
    assert seen <= set(J.HOLD)
    left = [k for k in J.HOLD if k not in seen]
    return str(len(J.HOLD) - len(left)), " · ".join(f"`{name}`" for name, _ in left)


def grouped(lines):
    """'이름: v5 받아들임 → start_match 보류 4 unit_verdict (900 s 바로 아래) + 9 …' 의 줄들 → '4 `unit_verdict` (900 s 바로 아래) 3 · …' — 처음 걸린 확인마다 몇 기록인가 (번호의 차례)."""
    by = {}
    for told in lines:
        for item, no, name, where in re.findall(r"(start_match|options_binding) (?:거부|보류) (\d+) (\w+)(?: \(((?:[^()]|\([^()]*\))*)\))?", told)[:1]:
            key = item != "start_match", int(no), name, where
            by[key] = by.get(key, 0) + 1
    return " · ".join(("옵션 " if opt else "") + f"{no} `{name}`" + (f" ({where})" if where else "") + f" {k}" for (opt, no, name, where), k in sorted(by.items()))


def against(ag, NUM):
    """against_v5.out.txt — 같은 기록을 v5 의 규칙에 넣으면."""
    now = {m[1]: (m[2], m[3]) for m in re.finditer(r"(?m)^   (\w+): v5 (받아들임|.+?) → (.+)$", ag)}
    a, *got = one(r"(?m)^== 정상 기록 (\d+) — v5 거부 → 지금 받음 (\d+) · v5 거부 → 지금 보류 (\d+) · v5 받아들임 → 지금 받음 (\d+) · v5 받아들임 → 지금 보류 (\d+)$", ag)
    assert a == NUM["정상"] and sum(map(n, got)) == n(a) and n(got[0]) + n(got[2]) == n(NUM["정상받음"])
    NUM["옛정상거부"], NUM["옛정상받음"] = str(n(got[0]) + n(got[1])), str(n(got[2]) + n(got[3]))
    NUM["거부가받음"], NUM["거부가보류"], NUM["받음이보류"] = got[0], got[1], got[3]
    a, r_ref, r_held, o_ref, o_held = one(r"(?m)^== 받지 않아야 하는 기록 (\d+) — v5 거부 → 지금 거부 (\d+) · v5 거부 → 지금 보류 (\d+) · v5 받아들임 → 지금 거부 (\d+) · v5 받아들임 → 지금 보류 (\d+)$", ag)
    assert a == NUM["경우"] and n(r_ref) + n(o_ref) == n(NUM["경우거부"]) and n(r_held) + n(o_held) == n(NUM["경우보류"])
    NUM["옛구멍"], NUM["옛구멍거부"], NUM["옛구멍보류"] = str(n(o_ref) + n(o_held)), o_ref, o_held
    holes = {k: told for k, (was, told) in now.items() if was == "받아들임" and k not in J.NORMAL}
    assert len(holes) == n(NUM["옛구멍"])
    NUM["옛구멍거부글"], NUM["옛구멍보류글"] = grouped(v for v in holes.values() if " 거부 " in v), grouped(v for v in holes.values() if " 거부 " not in v)
    more = {k: told for k, (was, told) in now.items() if was == "받아들임" and k in J.WAITS}
    assert len(more) == n(NUM["받음이보류"])
    NUM["받음이보류글"] = " · ".join(f"`{k}` — {grouped([v]).removesuffix(' 1')}" for k, v in more.items())
    kept = ag[ag.index("== v5 의 거부 경우 "):].split("\n== ")[0]
    kept = {m[1]: m[2] for m in re.finditer(r"(?m)^   (\w+): (.+)$", kept)}
    more = ("unit_never_observed", "nothing_checked", "first_wave_not_started", "running_tasks_told_as_never_begun", "last_word_of_a_worker_dropped", "running_tasks_told_as_never_begun_in_a_busy_wave", "data_of_another_digest", "half_cell_of_another_digest", "lengths_of_the_watch_lines_missing", "stderr_file_missing",
            "sample_summary_changed_in_both", "row_never_evaluated_told_as_evaluated", "row_never_called_alone")
    assert set(more) <= set(kept) and len(kept) == 43 + len(more), len(kept)      # 43 은 원장 §231 에서 미리 잰 것이다 (evidence/reil_opts2_impl_v5_review_check_20261224/hold_v5.out.txt)
    NUM["늘어난보류글"] = " · ".join(f"`{k}` ({grouped([kept[k]]).removesuffix(' 1')})" for k in more)
    a, NUM["옛경우거부"], NUM["옛경우보류"] = one(r"(?m)^== v5 의 거부 경우 (\d+) \(모두 이 판에도 같은 이름으로 있다 True\) — 지금도 거부 (\d+) · 보류로 바뀐 것 (\d+)$", ag)
    assert a == NUM["옛경우"] and n(NUM["옛경우거부"]) + n(NUM["옛경우보류"]) == n(a) and n(NUM["옛경우보류"]) == len(kept)
    only5, only6 = one(r"(?m)^== 확인의 목록 — v5 (\d+) · 이 판 " + NUM["확인"] + r" · v5 에만 있는 것 (\d+) · 이 판에만 있는 것 (\d+)$", ag)[1:]
    NUM["확인옛만"], NUM["확인새만"] = only5, only6


def fields(ft, fc, fs, NUM):
    """field_table_v6 의 출력 셋 — 칸 표 · 하나씩 뺀 판정기 · 칸의 이름."""
    T = json.loads((HERE / "FIELD_TABLE_v6.json").read_text(encoding="utf-8"))
    assert one(r"표는 FIELD_TABLE_v6\.json · sha256 ([0-9a-f]{64})", ft) == hashlib.sha256((HERE / "FIELD_TABLE_v6.json").read_bytes()).hexdigest()
    NUM["바탕"], covered, held, NUM["보류칸"], every = one(r"(?m)^0\. 바탕 (\d+) \(모두 받음\) 이 덮는 칸 (\d+) · 보류가 되는 정상 기록 (\d+) 에만 있는 칸 (\d+) — 둘을 합치면 정상 기록 " + NUM["정상"] + r" 의 칸 (\d+) 모두다$", ft)
    NUM["칸"], NUM["칸기록"], NUM["칸거부"], NUM["칸보류"], NUM["칸받음"] = map(c, one(r"(?m)^1\. 칸 (\d+) \(파일별 [^)]*\) · 바꾼 기록 (\d+) = 거부 (\d+) \+ 보류 (\d+) \+ 받음 (\d+)$", ft))
    assert c(covered) == NUM["칸"] and n(every) == n(covered) + n(NUM["보류칸"]) and n(NUM["칸기록"]) == n(NUM["칸거부"]) + n(NUM["칸보류"]) + n(NUM["칸받음"])
    NUM["칸셋다"], NUM["칸일부"], NUM["칸안봄"], NUM["까닭"], NUM["칸예외"] = map(c, one(r"어떻게 바꿔도 받지 않음 (\d+) · 일부만 받지 않음 (\d+) · 보지 않음 (\d+) — 까닭 (\d+) 가지 · 까닭 없는 칸 0 · 보류가 나오는 칸 \d+ · 확인을 하다 예외가 난 기록 (\d+) \(보류\)", ft))
    assert n(NUM["칸셋다"]) + n(NUM["칸일부"]) + n(NUM["칸안봄"]) == n(NUM["칸"])
    a, NUM["보류칸기록"], b, d, NUM["보류칸받음"] = one(r"보류가 되는 정상 기록에만 있는 칸 (\d+) — 바꾼 기록 (\d+) = 거부 (\d+) \+ 보류 (\d+) \(그 가운데 바탕의 답 그대로 \d+\) \+ 받음 (\d+)", ft)
    assert a == NUM["보류칸"] and n(NUM["보류칸기록"]) == n(b) + n(d) + n(NUM["보류칸받음"])
    waves, NUM["이은칸"], NUM["이은칸기록"] = one(r"(?m)^   이은 표 \(wave (\d+)\) 의 바탕에서 SUPERVISOR_A · RULE_A · OPERATION · RESOURCES 의 칸 (\d+) 마다 마지막 자리를 값과 형으로 바꾼 기록 (\d+) — 답이 모두 위와 같다$", ft)
    assert waves == "7" and FT.REPEATED == ("SUPERVISOR_A", "RULE_A", "OPERATION", "RESOURCES")
    NUM["본칸"] = f"{len(T['본다']) + len(T['일부만 본다']):,}"
    two = re.findall(r"(?m)^   (.+?) \((\d+) \+ (\d+)\): (.+)$", ft[ft.index("3. 받는 칸의 까닭"):])
    assert len(two) == n(NUM["까닭"]) == len(FT.REASONS) == 7 and sum(n(v[1]) for v in two) == n(NUM["칸안봄"]) and sum(n(v[2]) for v in two) == n(NUM["칸일부"])
    NUM["표까닭"] = "\n".join(["| 까닭 | 보지 않는 칸 + 일부만 보는 칸 | 왜 이 기록만으로는 알 수 없는가 |", "|---|---|---|"] + [f"| {k} | {i} + {j} | {why.replace('|', chr(92) + '|')} |" for k, i, j, why in two])
    NUM["꼴칸"], NUM["꼴합성만"], NUM["꼴실제만"] = map(c, one(r"전체 크기 합성 기록의 칸 (\d+) .*?합성에만 있는 칸 (\d+) \(2b 가 더하는 칸\) · 실제에만 있는 칸 (\d+) ", fs))
    tables, taken = one(r"(?m)^기록 안의 표 (\d+) — 모르는 칸이 하나 더 있어도 받는 표 (\d+): ", fs)
    NUM["모르는표"], NUM["모르는받음"] = tables, taken
    whole, some = fc.split("\n한 무리의 자리에서만 뺀 판정기 ")
    x = one(r"(?m)^확인을 하나씩 어디서나 뺀 판정기 (\d+) — 거부 · 보류 경우 (\d+) 이 알아챔 (\d+) · 칸 표가 더 알아챔 (\d+) · 사실 표가 더 알아챔 (\d+) · 알아채지 못함 (\d+)$", whole)
    assert x[0] == NUM["확인"] and sum(map(n, x[2:])) == n(x[0])
    assert n(x[1]) == n(NUM["경우"]) + n(NUM["정상보류"]) + n(NUM["이은경우"]) + n(NUM["정상보류"])      # 보류가 되는 정상과 경우를 줄인 표 · 전체 크기에서, 그리고 이은 표에서 한 번 더
    NUM["뺌기준"], NUM["뺌경우"], NUM["뺌칸표"], NUM["뺌사실"], NUM["뺌겹침"] = c(x[1]), *x[2:]
    NUM["뺌알아챔"] = str(n(x[0]) - n(x[5]))
    y = one(r"^(\d+) — 거부 · 보류 경우 (\d+) 이 알아챔 (\d+) · 칸 표가 더 알아챔 (\d+) · 알아채지 못함 (\d+)\n", some)
    assert y[1] == x[1] and sum(map(n, y[2:])) == n(y[0])
    NUM["무리판정기"], _, NUM["무리경우"], NUM["무리칸"], NUM["무리남음"] = (c(y[0]), *y[1:])
    NUM["무리확인"], split = one(r"(?m)^   되풀이해서 부르는 확인 (\d+) · 무리마다: (.+)$", some)
    split = [re.fullmatch(r"(.+) (\d+)", v).groups() for v in split.split(" · ")]
    assert [v[0] for v in split] == list(FT.CLASSES) and sum(n(v[1]) for v in split) == n(y[0])
    NUM["무리수"], NUM["무리이름"] = "영 한 두 세 네 다섯 여섯 일곱 여덟 아홉 열 열한 열두".split()[len(split)], " · ".join(v[0] for v in split)

    def told_why(text, many):
        by, line = {}, r"(?m)^   (시작점|옵션) (\d+) (\w+)(?: \(([^)]*)\))? — " + ("(" + "|".join(map(re.escape, FT.CLASSES)) + ") — " if many else "()") + r"(.+)$"
        got = re.findall(line, text)
        assert all(v[5] not in ("까닭 없음", "None") for v in got), got
        for item, no, name, where, group, why in got:
            by.setdefault(why, {}).setdefault(f"{item} {no} `{name}`" + (f" ({where})" if where else ""), []).append(group)
        return len(got), " / ".join(" · ".join(k + (f" [{', '.join(v)}]" if many else "") for k, v in ks.items()) + f" — {why}" for why, ks in by.items())

    (a, NUM["겹침글"]), (b, NUM["무리남음글"]) = told_why(whole, False), told_why(some, True)
    assert (a, b) == (n(NUM["뺌겹침"]), n(NUM["무리남음"])), (a, b)


def replayed(rp, NUM):
    """replay_v6.out.txt — 2026-12-08 실행을 다시 돌려 본 것과, 폭 옆의 실제 값."""
    NUM["재생틱"], same = one(r"(?m)^tick ([\d,]+) / ([\d,]+)$", rp)
    NUM["첫waveunit"], NUM["첫닫힘"], NUM["첫wave길이"] = one(r"(?m)^unit 이 닫힌 때 — 첫 wave 는 unit (\d+) · 처음 닫힌 것 ([\d.]+) s · 마지막 ([\d.]+) s · 나머지 wave 11 의 unit 은 하나씩 \(마지막 [\d.]+ – [\d.]+ s\) · 멈춘 wave 0$", rp)
    NUM["띄움"], NUM["쉰시간"], NUM["첫작업"], NUM["끝알림"], NUM["오래된행"], _ = one(
        r"폭 5\.0 s 에 견준 2026-12-08 의 실제 \(최대\) — wave 의 시작에서 작업자가 시작을 알리기까지 ([\d.]+) s · 작업 사이에 쉰 시간 ([\d.]+) s \([\d,]+ 곳\) · 시작을 알리고 첫 작업까지 ([\d.]+) s · 마지막 작업에서 끝을 알리기까지 ([\d.]+) s · "
        r"그때까지 끝났는데 세지 않은 행의 나이 ([\d.]+) s · 한 바퀴 ([\d.]+) s", rp)
    NUM["더기다림"], NUM["반환쓰기"], NUM["반환기록"], NUM["기록끝"], NUM["메모리비"], NUM["사전대조"], NUM["틈"] = one(
        r"launcher 의 폭 60 s 와 64 MiB — 실행기가 산 시간보다 더 기다린 것 ([\d.]+) s · 마지막 wave 가 돌아온 때에서 마지막 쓰기까지 ([\d.]+) s \(기록을 시작하기까지 ([\d.]+) s\) · 기록을 시작한 때에서 launcher 가 본 끝까지 ([\d.]+) s · "
        r"메모리 표본의 최대 ÷ \(가장 컸던 프로세스 × 5\) = ([\d.]+) · 사전 대조까지 쓴 시간 ([\d.]+) s \(한도는 300 s\) · 폭을 두지 않은 wave 사이의 틈 ([\d.]+) s", rp)
    NUM["평가빠름"], NUM["평가느림"], NUM["평가가운데"], NUM["첫틈"] = one(
        r"(?m)^평가 하나에 걸린 시간 \(행마다 걸린 시간 ÷ 평가 수\) ([\d.]+) – ([\d.]+) s · 가운데 ([\d.]+) s · 마감을 재기 시작한 때에서 첫 wave 까지 ([\d.]+) s$", rp)
    NUM["긴unit"], NUM["프로세서"], NUM["준비끝"] = one(
        r"(?m)^나머지 폭 셋 — 가장 긴 unit ([\d.]+) s \(보류는 890 s 를 넘고부터\) · 행의 프로세서 시간에서 걸린 시간을 뺀 것의 최대 ([\d.]+) s \(봐주는 것 1 s\) · HEADER 의 재료를 만든 때에서 실행을 시작한 때까지 ([\d.]+) s \(봐주는 것 1 s\)$", rp)
    NUM["마감여유"] = c(one(r"(?m)^정리 마감은 launcher 가 잰 끝으로 견준다 \(폭 없음\) — 마지막 wave 가 돌아온 때에서 그 끝까지 [\d.]+ s, 그 끝에서 마감까지 (\d+) s 가 남았다$", rp))
    NUM["꺾인unit"], NUM["꺾인있음"], NUM["꺾인행"] = one(r"(?m)^ρ 의 두 성분에 남는 흔적 — unit (\d+) 가운데 (\d+) 에서, 두 성분을 저마다의 분모로 나눈 두 몫이 상대 1e-6 안에서 같은 행이 128 행 가운데 (\d+ – \d+) \(나머지 unit 은 0\)\. 분모 하나를 1 % 크게 적은 기록에서는 0 ", rp)
    NUM["외삽최대"] = one(r"(?m)^외삽 라벨의 수는 많아야 (\d+) — ", rp)
    at, whole, low, high, turns = one(r"통지를 1 s 다 기다린 바퀴 ([\d,]+) / ([\d,]+) — ([\d.]+) – ([\d.]+) s \(빈 큐로 세는 것은 1\.0 이상 1\.2 s 미만\) · 나머지 바퀴와 통지의 수 (.+?) · 한 tick 에 새로 센 완료는 많아야 2", rp)
    turns = [v.split("/") for v in turns.split(" · ")]
    assert whole == same and len(turns) == 12 and all(a == b for a, b in turns[1:]) and n(turns[0][0]) < n(turns[0][1])
    NUM["기다린바퀴"], NUM["기다린길이"], NUM["바퀴통지"] = f"{at} / {whole}", f"{low} – {high}", " / ".join(turns[0])
    NUM["끝표본"] = one(r"마지막 표본에서 멈출 때까지 길어야 ([\d.]+) s \(봐주는 것 7\.0 s\)", rp)
    _, back = one(r"멈춘 때에서 돌아온 때까지 ([\d.]+) – ([\d.]+) s \(12 wave 모두 중지 없이 끝났고 남은 작업자가 없다 — 위쪽 끝은 20\.1 s\)", rp)
    NUM["돌아옴"] = f"{float(back):.3f}"
    NUM["끝의크기"], NUM["덩어리"], NUM["돌아온행"], NUM["평가수"], NUM["평가경고"] = one(
        r"산출의 크기 — 끝의 stderr ([\d,]+) B = ([\d,]+) × \(돌아온 행 ([\d,]+) \+ 셀 11\) True · .*? 그 wave 의 돌아온 행 12 / 12 · 평가 ([\d,]+) 번 · 평가마다의 경고 \[(\d+)\]", rp)
    NUM["사슬"], chain, NUM["끝더함"] = one(
        r"크기의 사슬 — .*? 첫 디스크 표본과 같은 곳 (\d+) / (\d+) · .*? 끝 기록을 쓴 뒤의 [\d,]+ B 와 같음 True · launcher 가 잰 [\d,]+ B 는 .*? 저장소 상태 글 ([\d,]+) B 를 더한 것 True", rp)
    assert NUM["사슬"] == chain and NUM["끝더함"] == c(J.AFTER_BYTES)
    _, NUM["줄인자리"], NUM["줄인걸림"], b, d = one(r"줄인 표의 온전한 기록 complete .*? 모두에 맞는 덩어리의 크기 \(([\d, ]+)\) · 돌아온 행 하나를 숨기면 (\d+) 자리 가운데 (\d+) · 지어내면 (\d+) 자리 가운데 (\d+) 를 크기만으로 거부", rp)
    assert (b, d) == (NUM["줄인자리"], NUM["줄인걸림"])
    hid, made_up = one(r"돌아온 행 하나를 숨기면 — ([\d,]+) 자리 가운데 끝의 수까지 보면 (?:\1) ", rp), one(r"돌아온 행 하나를 지어내면 — ([\d,]+) 자리 가운데 끝의 수까지 보면 (?:\1) ", rp)
    assert hid == made_up and n(NUM["끝의크기"]) == n(NUM["덩어리"]) * (n(NUM["돌아온행"]) + 11) and n(NUM["돌아온행"]) < n(NUM["실제행"])      # 나머지는 오류로 끝난 행이다 (경고가 없다)
    NUM["크기자리"] = hid
    NUM["덩어리줄"], NUM["덩어리경로"], NUM["덩어리나머지"], most, NUM["덩어리한도"] = one(r"한 덩어리의 글 — 경로로 시작하는 줄 (\d+) \(경로 (\d+) 자\) 과 나머지 (\d+) B\. 판정기가 두는 위쪽 끝 ([\d,]+) B 는 경로가 ([\d,]+) 자일 때까지다", rp)
    assert n(most) == J.LOOP.BLOCK_MOST == 8 << 10 and n(NUM["덩어리줄"]) * n(NUM["덩어리경로"]) + n(NUM["덩어리나머지"]) == n(NUM["덩어리"]) == J.LOOP.BLOCK
    NUM["긴덩어리"] = c(J.LOOP.BLOCK + J.LONGER_PATH)
    assert J.LONGER_PATH == n(NUM["덩어리줄"]) * 132
    NUM["멈춘표본"], NUM["숨긴앞"], NUM["숨긴뒤"] = one(r"첫 wave 를 디스크 표본 (\d+) 곳에서 멈춘 것으로 보면 — 오류로 적어도 크기가 맞는 행: 먼저 끝난 것부터 (\d+ – \d+) · 멈추기 10 s 앞까지 끝난 것 가운데 늦게 끝난 것부터 (\d+ – \d+) ", rp)
    assert NUM["재생틱"] == same and len(re.findall(r"어긋난 관계 0 .*? 규칙 기록 전체가 같음 True", rp)) == 12
    NUM["격자"], NUM["격자옛"] = map(c, one(r"([\d,]+) 쌍 — 받음 (?:\1) · 요청서 v4 의 식이 거부했을 것 ([\d,]+) · 첫 표본이 0\.0 초에 끝난 줄도 받음 True", rp))
    a, NUM["부른wave"], NUM["부른규칙"] = one(r"(?m)^정상 기록 (\d+) — 부른 wave ([\d,]+) · 규칙을 부른 수 ([\d,]+) · 남겨 둔 부름만으로 다시 부른 규칙 기록이 모두 같음$", rp)
    assert a == NUM["정상"]
    NUM["평가수범위"], NUM["반복수범위"], NUM["어긴최대"] = one(
        r"돌아온 행 " + NUM["돌아온행"] + r" — 평가 수 ([\d,]+ – [\d,]+) · 반복 수 ([\d,]+ – [\d,]+) · 평가 수가 9 – 9 \+ 2 × 반복 수의 밖 0 · 반복 6 미만 0 · 상자 밖의 점 0 · 간격 제약을 어긴 만큼의 최대 ([\d.e-]+) \(봐주는 것 2e-12\) · "
        r"`fun` 과 `value` 가 다른 행 0 · 재평가의 오류 0 · 상태 번호 0 이 " + NUM["돌아온행"] + r"\n", rp)
    assert 0 < float(NUM["어긴최대"]) < 1e-14
    NUM["가장적은평가"], NUM["가장적은반복"] = (NUM[k].split(" – ")[0] for k in ("평가수범위", "반복수범위"))
    NUM["지킨시작"], NUM["아홉안"] = one(r"(?m)^처음 아홉 점과 돌려준 점 — 시작점이 간격 제약을 지킨 행 ([\d,]+) · 시작점은 어겼지만 아홉 가운데 지킨 점이 있는 행 ([\d,]+) · 돌려준 점이 관계를 어긴 행 0 · 값이 유한하지 않은 행 0 · 유한하지 않은 평가 0 · ", rp)
    assert n(NUM["지킨시작"]) + n(NUM["아홉안"]) == n(NUM["돌아온행"])
    NUM["서로다른점"] = one(r"(?m)^unit 하나의 결과를 통째로 다른 자료 행의 unit 의 것으로 — 2026-12-08 에 목적함수와 상자마다 서로 다른 점 ([\d,]+) 가운데 자료 행 둘 이상이 함께 돌려받은 것 0$", rp)
    one(r"(?m)^   J_V\|A0\|1 에 J_V\|A0\|2 의 것 → start_match 받음 · options_binding 받음 · 인계 (10) · rho\|A0\|1 의 분모 .*? · 두 unit 에서 점과 값이 비트까지 같은 행 128$", rp)
    a, NUM["아홉밖A0"], b, NUM["아홉밖A1"] = one(r"(?m)^봉인 시작점의 처음 아홉 점과 간격 제약 \(반경 0\.1\) — A0 의 128 가운데 옮긴 시작점이 지킨 것 (\d+) · 아홉이 모두 어긴 것 (\d+) / A1 의 128 가운데 옮긴 시작점이 지킨 것 (\d+) · 아홉이 모두 어긴 것 (\d+)$", rp)
    NUM["시작밖A0"], NUM["시작밖A1"] = (str(128 - int(x) - int(NUM[k])) for x, k in ((a, "아홉밖A0"), (b, "아홉밖A1")))
    assert len(re.findall(r"(?m)^   (?:시작점만 어긴 run \d+ 을 그렇게 적고 유한하지 않은 값이 아홉이었다고|지킨 시작점의 run \d+ 을 첫 평가부터 끝까지 NaN 이었다고) 적으면 — 같은 아홉을 평가한 ρ 의 행이 있을 때 → start_match 거부 7 twin_rows "
                          r"\(처음 아홉 점\) · options_binding 받음 / 그 ρ 가 돌지 않은 실행에서 → start_match 받음 · options_binding 받음$", rp)) == 2
    assert len(re.findall(r"(?m)^   (?:아홉이 모두 어긴 run \d+ 이 (?:가장 작은 값을 냄|예산으로 끝나 제약을 어긴 점을 돌려받음)|평가 10 번 · 반복 (?:6|4,000) 번으로 수렴했다고 적은 행) → start_match 받음 · options_binding 받음 · 인계 10 · ", rp)) == 4
    NUM["같은묶음"], NUM["일찍묶음"], NUM["같은점묶음"], NUM["같은점행"] = one(
        r"자료 행 · 상자 · run 이 같은 묶음 ([\d,]+) 가운데 처음 9 평가 안에서 오류가 난 묶음 ([\d,]+) · 어긋남 0 · 한 번도 불리지 않은 행 0 · 돌려준 점이 비트까지 같은 묶음 ([\d,]+) \(행 ([\d,]+)\) · 거기서 값이나 라벨이 다른 것 0", rp)
    NUM["같은시작묶음"], NUM["같은시작행"], NUM["꼭짓점행"], NUM["꼭짓점시작"] = one(
        r"반경 1\.0 에서 시작점이 같아지는 묶음 ([\d,]+) \(행 ([\d,]+)\) — 결과가 다른 묶음 0\. 그 시작점이 다른데 돌려준 점이 비트까지 같은 행 0 · 꼭짓점에서 끝난 행 (\d+) \(그 실행의 시작점은 (\d+) 가지\)\. .*? 마지막 자리 \(다른 시작점의 같은 점\) 에 걸리지 않는가 False", rp)
    NUM["끝좌표행"], NUM["분모unit"], NUM["분모끝"] = one(r"끝자리가 갈리는 네 좌표에 놓인 행 (\d+) — .*? ρ 의 분모를 정하는 unit (\d+) 가운데 가장 작은 값의 행이 거기에 놓인 것 (\d+) ", rp)
    NUM["섞인적"], NUM["섞인많"], NUM["남은합"] = one(
        r"다른 반경의 결과를 섞은 기록 — 그 실행의 unit 마다 돌려준 점 가운데 서로 다른 것 (\d+) – (\d+) · 되살린 정상 기록 \(한 점에 모인 행은 떼어 놓은 것\) 에 반경 1\.0 의 결과 그대로 남은 행 unit 마다 \d+ – \d+ · 모두 ([\d,]+)", rp)
    mixed = r"작은 정상 기록의 J_V\|A0\|1 128 행 가운데 (\d+) 행을 그 결과로 적음 \(겹친 점의 행은 많아야 "
    NUM["섞임하나"] = one(mixed + r"1\) → start_match 받음 · options_binding 받음", rp)
    NUM["섞임받음"] = one(mixed + r"7\) → start_match 받음 · options_binding 받음", rp)
    NUM["섞임보류"] = one(mixed + r"8\) → start_match 보류 7 twin_rows \(다른 시작점의 같은 점\) · options_binding 받음", rp)
    NUM["섞임네unit"] = one(r"네 unit \(J_V\|A0\|1 · J_D\|A0\|1 · J_V\|A0\|2 · J_D\|A0\|2\) 에 점마다 한 행씩 (\d+) 행 → start_match 받음 · options_binding 받음 · 그 기록의 ρ 의 분모 넷 가운데 반경 1\.0 의 최솟값인 것 4", rp)
    assert (J.POINTS, J.ROUNDS, J.SAME_ENDS, J.PRINTED) == (9, 6, 8, "trust-region radius") and (J.KEPT, J.GAP) == (J.Fraction(1, 10 ** 12), J.Fraction(1, 10 ** 4)) and J.NEAR_S == 10.0


def filtered(ft, NUM):
    """filter_v6.out.txt — 최적화기의 거름을 옮긴 모사. 처음 아홉 점의 확인 둘이 나올 수 있는 것을 거부하지 않는가 · 받는 것은 나올 수 있는가 · 식의 조각마다 알아채는 기록이 있는가."""
    NUM["거름여유"] = one(r"(?m)^봉인 시작점 128 × 상자 둘의 처음 아홉 점 — 간격 제약의 경계에서 가장 가까운 것도 ([\d.e-]+) 떨어져 있다 \(최적화기의 폭 1e-12\)$", ft)
    NUM["거름묶음"], NUM["거름행"], kinds = one(r"(?m)^하나\. 무작위 묶음 ([\d,]+) — 돌려받은 행 ([\d,]+) \((.+)\)$", ft)
    kinds = dict(re.fullmatch(r"(.+) ([\d,]+)", k).groups() for k in kinds.split(" · "))
    NUM["거름어긴"] = c(sum(n(kinds[k]) for k in ("시작점이 어겼고 지킨 점을 돌려받음", "시작점이 어겼고 어긴 점을 돌려받음")))
    NUM["거름비유한"], NUM["거름일찍"] = kinds["값이 유한하지 않은 채 돌려받음"], c(sum(n(kinds[k]) for k in ("아홉을 마치기 앞에 돌아옴", "첫 평가가 실패함")))
    assert n(NUM["거름행"]) == n(NUM["거름어긴"]) + n(kinds["시작점이 간격 제약을 지킴"]) and "   '돌려준 점' 에 걸린 행 0 · '처음 아홉 점' 에 걸린 묶음 0\n" in ft
    NUM["거름끊긴"], NUM["거름끊긴안"], last = one(r"(?m)^   오류로 끊겨 돌려준 것이 없는 행 ([\d,]+) \(아홉 안에서 ([\d,]+) · 아홉을 마친 뒤 ([\d,]+)\)$", ft)
    assert n(NUM["거름끊긴"]) == n(NUM["거름끊긴안"]) + n(last)
    NUM["지은시작점"], NUM["지은꼴"], NUM["지은갈래"], NUM["두번갈래"], NUM["지은결과"], taken = one(
        r"(?m)^둘\. 시작점 (\d+) — 꼴 (\d+), 꼴마다 갈래 ([\d,]+) \(그 가운데 (\d+) 은 뒤의 평가 두 번까지, 나머지는 한 번까지\) — 나올 수 있는 결과 ([\d,]+) · 식이 받는 결과 ([\d,]+) · 나오는데 거부한 것 0 · 받는데 나오지 않는 것 0$", ft)
    assert taken == NUM["지은결과"] and NUM["지은시작점"] == "384"
    NUM["무작위갈래"], twice = one(r"(?m)^FREE, TWICE = (\d+), (\d+) ", (HERE / "filter_v6.py").read_text(encoding="utf-8"))
    assert n(NUM["지은갈래"]) == 2 * (J.POINTS + 1) - 1 + n(NUM["무작위갈래"]) and twice == NUM["두번갈래"] and 3 ** J.POINTS == 19683      # 고른 열아홉과 무작위
    NUM["견준값"], yes, no = one(r"(?m)^   아는 값 하나와 견주기 ([\d,]+) — 받는 것 ([\d,]+) · 거부하는 것 ([\d,]+) · 벌점을 훑어 본 것과 어긋난 것 0$", ft)
    assert n(NUM["견준값"]) == n(yes) + n(no)
    NUM["함께놓기"] = one(r"(?m)^셋\. 함께 놓기 ([\d,]+) — 놓을 수 있는 것 [\d,]+ · 없는 것 [\d,]+ · 빠짐없이 놓아 본 것과 어긋난 것 0$", ft)
    NUM["거름조각"], NUM["거름기록"], NUM["조각글"] = one(r"(?m)^넷\. 식의 조각 (\d+) — 조각을 하나씩 틀리게 바꾼 판정기로 등록한 기록 (\d+) 을 다시 판정했다: (.+)$", ft)
    each = re.findall(r"(?m)^   \w+ — .+: (\w+) (거부|보류|받음) → (거부|보류|받음)(?: \(.+\))?$", ft)
    assert len(each) == n(NUM["거름조각"]) and len({v[0] for v in each}) == n(NUM["거름기록"])
    assert " · ".join(f"{a} → {b} {sum(v[1:] == (a, b) for v in each)}" for a, b in sorted({v[1:] for v in each})) == NUM["조각글"]


def rolled(rr, NUM):
    """random_runs_v6.out.txt."""
    NUM["무작위"], NUM["무작위받음"], NUM["무작위보류"] = one(r"(?m)^A\. 무작위 정상 실행 (\d+) — 받음 (\d+) · 보류 (\d+) · 잘못 거부 0$", rr)
    assert n(NUM["무작위"]) == n(NUM["무작위받음"]) + n(NUM["무작위보류"])
    held = [(int(no), name, where, k) for no, name, where, k in re.findall(r"(?m)^   보류 · (\d+) (\w+)(?: \((.+)\))? (\d+)$", rr)]
    assert {v[:3] for v in held} <= {(4, "unit_verdict", "900 s 바로 아래"), (4, "missing_stop", "끝나지 않은 작업"), (9, "rule_record", "멈춘 wave 의 unit"), (13, "loop_relation", "빠진 통지"),
                                   (13, "output_size", "돌아온 행의 수")}, held      # §4-11 의 글 — 관계 목록에서는 빠진 통지만 걸린다. 산출의 크기는 큐가 통지를 넷 넘게 버린 실행에서 (추적 글의 바이트)
    NUM["무작위보류글"] = " · ".join(f"{no} `{name}` ({where}) {k}" for no, name, where, k in held)
    stops = one(r"(?m)^   멈춘 꼴: (.+)$", rr).split(" · ")
    assert any(k.startswith("멈추지 않음") for k in stops)
    NUM["멈춘꼴"], NUM["무작위행"] = str(len(stops) - 1), one(r"섞인 것: 행 ([\d,]+) · ", rr)
    NUM["잃은실행"] = one(r"큐가 통지를 잃은 실행 ([\d,]+)", rr)
    NUM["쌓인실행"] = one(r"통지를 5 s 넘게 뒤에 읽었거나 잃은 실행 ([\d,]+)", rr)
    NUM["변조"], NUM["변조종류"], NUM["변조거부"], NUM["변조보류"] = one(r"(?m)^B\. 같은 실행에 변조 하나씩 (\d+) \(변조의 종류 (\d+)\) — 알아챔 (?:\1) \(거부 (\d+) · 새로 걸린 보류 (\d+)\) · 놓침 0$", rr)
    NUM["섞은"], NUM["섞은거부"], NUM["섞은보류"], NUM["섞은뺀것"] = one(r"(?m)^C\. .*? 두 실행을 섞은 기록 (\d+) — 거부 (\d+) · 보류 (\d+) · 받음 0 \(그대로 보류라 쓰지 않은 짝 (\d+)\)", rr)
    assert n(NUM["섞은"]) == n(NUM["섞은거부"]) + n(NUM["섞은보류"])


def copied(cp, NUM):
    """copies_v6.out.txt — 두 곳 이상에 적힌 값."""
    assert one(r"표는 COPIES_v6\.json · sha256 ([0-9a-f]{64})", cp) == hashlib.sha256((HERE / "COPIES_v6.json").read_bytes()).hexdigest()
    a, NUM["사본바탕"], b, NUM["보류만어려운"], NUM["보류만쉬운"] = one(r"(?m)^0\. 정상 기록 (\d+) 가운데 그대로 받음 (\d+) 을 바탕으로 쓴다\. 나머지 (\d+) 에만 있는 묶음 — 우연히 같기 어려운 값 (\d+) · 쉬운 값 (\d+)$", cp)
    assert (a, NUM["사본바탕"], b) == (NUM["정상"], NUM["정상받음"], NUM["정상보류"])
    table = json.loads((HERE / "COPIES_v6.json").read_text(encoding="utf-8"))
    alone = {p for k in ("묶음", "우연히 같기 쉬운 값의 묶음") for g in table[k] for p in (*g["견줌"], *g["밝힘"])}
    lone = re.findall(r"(?m)^   (.+)$", cp[:cp.index("\n1. ")])
    assert len(lone) == n(NUM["보류만어려운"]) + n(NUM["보류만쉬운"]) and all(p in alone for g in lone for p in g.split(" · "))      # §4-10 의 (다) 의 글 — 그 자리는 모두 다른 묶음에서 하나씩 바꿔 보았다
    hard = one(r"(?m)^1\. 정상 기록 " + NUM["사본바탕"] + r" — 두 곳 이상에 적힌 값 [\d,]+ · 자리 [\d,]+ · 적힌 자리의 이름이 다른 묶음 ([\d,]+) · 자리의 이름 ([\d,]+)$", cp)
    easy = one(r"(?m)^5\. 우연히 같기 쉬운 값 — 칸의 이름까지 같은 묶음 ([\d,]+) · 자리의 이름 ([\d,]+)$", cp)
    NUM["어려운묶음"], NUM["어려운이름"], NUM["쉬운묶음"], NUM["쉬운이름"], NUM["묶음"] = *hard, *easy, c(n(hard[0]) + n(easy[0]))
    alone = [tuple(map(n, v)) for v in re.findall(r"한 자리씩 바꾼 기록 ([\d,]+) \(묶음과 이름마다 처음과 마지막 자리\) — 묶음과 이름의 짝 ([\d,]+) = 견줌 ([\d,]+) \(그 가운데 보류로만 걸리는 것 ([\d,]+)\) \+ 밝힘 ([\d,]+)", cp)]
    both = [tuple(map(n, v)) for v in re.findall(r"모두 함께 바꾸면 받음 ([\d,]+) \(이 기록만으로는 알 수 없는 것\) · 모두 함께 바꿔도 받지 않음 ([\d,]+) · 일부만 함께 바꿔도 받음 ([\d,]+) · 바꾼 기록 ([\d,]+)", cp)]
    assert len(alone) == len(both) == 2 and all(v[1] == v[2] + v[4] for v in alone) and both[0][2] == 0 and both[1][2] == len(C.APART) == 2
    NUM["사본한자리"], _, NUM["사본견줌"], NUM["사본보류"], NUM["사본밝힘"] = (c(sum(v[i] for v in alone)) for i in range(5))
    NUM["사본모두"], _, NUM["사본일부"], NUM["사본여럿"] = (c(sum(v[i] for v in both)) for i in range(4))
    NUM["사본일부글"] = "완료 행의 `n_nonfinite` 와 `nit` 이고, 그대로 둔 것은 멈춘 작업의 부분 기록의 수다. 다른 작업의 수가 우연히 같을 뿐이다"
    assert list(C.APART) == [(f"ROWS_A.rows[].{k}", f"STORE_A.phase_a.<unit>[].{k}") for k in ("n_nonfinite", "nit")]
    kinds = {}
    for name, k, rest in re.findall(r"(?m)^   모두 함께 · (.+?) (\d+): (.+)$", cp):
        kinds.setdefault(name, [0, []])
        kinds[name][0] += int(k)
        kinds[name][1] += [re.sub(r" \(\d+\)$", "", v) for v in rest.split(" · ")]
    assert set(kinds) == {t[0] for t in C.TOGETHER} and sum(v[0] for v in kinds.values()) == n(NUM["사본모두"])

    def sample(places, k=4):
        places = list(dict.fromkeys(places))
        return " · ".join(f"`{p}`" for p in places[:k]) + (f" 등 {len(places)} 이름" if len(places) > k else "")

    NUM["표모두"] = "\n".join(["| 갈래 | 묶음 | 왜 이 기록만으로는 알 수 없는가 | 묶음의 자리 하나씩 |", "|---|---|---|---|"]
                           + [f"| {name} | {kinds[name][0]} | {why} | {sample(kinds[name][1])} |" for name, why, _ in C.TOGETHER])
    NUM["옛견줌"], NUM["옛밝힘"] = one(r"(?m)^4\. v4 의 모형이 받아들인 자리 322 — 지금 견줌 (\d+) · 밝힘 (\d+) \(감시가 그때 본 값 (?:\2)\)$", cp)
    assert n(NUM["옛견줌"]) + n(NUM["옛밝힘"]) == 322


# ㉠ — 시작점 · 옵션 · 인계 목록 · 다음 단계가 읽는 값과, 그것을 정하는 값 (§4-10 의 (라))
RESULT = (
    ("시작점", ("완료 작업의 x0", "완료 작업의 run 번호", "완료 작업의 unit", "완료 작업의 나머지 신원 (목적 · 영역 · 셀 · seed)", "완료 작업의 예측 시작점과 첫 평가점", "부분 기록 작업의 x0", "부분 기록 작업의 예측 시작점과 첫 평가점",
             "완료 행이 첫 평가를 했는가", "부분 기록이 첫 평가를 했는가", "배열 MANIFEST 의 sha256", "배열 네 파일이 봉인과 같은가")),
    ("옵션", ("봉인 MANIFEST 의 sha256", "옵션 표의 sha256", "옵션의 세대", "initial_tr_radius 의 값", "나머지 옵션 여섯의 값", "maxfev", "최적화기가 모른다고 한 옵션이 있는가", "부분 기록에서 최적화기가 모른다고 한 옵션이 있는가", "봉인의 대조가 통과했는가", "끝에서 옵션을 다시 읽었는가")),
    ("인계 목록", ("unit 이 다 끝났는가 (마지막 작업 하나)", "마지막 wave 가 중지 없이 끝났는가 (작업 하나만 남은 채 멈췄는가)", "작업이 끝났는가 (멈춘 바로 뒤)", "작업 넷이 마감 바로 뒤에 끝났는가", "부분 기록을 돌려받았는가", "unit 이 900 s 를 넘겼는가 (마지막 작업이 마감 앞에 끝났는가)", "마지막 wave 를 불렀는가", "wave 를 하나라도 불렀는가",
              "ρ 를 돌렸는가 (J_D 의 증인이 하나라도 있는가)", "J_Vs 의 미실행 분류", "ρ 의 미실행 분류", "계획한 unit 의 목록", "첫 셀의 끝점 관문의 판정", "행의 시각이 맞는가 (P4)", "작업자가 남았는가 (P1)", "멈추면서 큐를 끝까지 비웠는가",
              "wave 뒤에 다시 잰 여유가 하한 위인가 (P6)", "산출 용량이 상한 안인가 — wave 뒤에 다시 잰 것 (P6)", "정리 마감 안에 돌아왔는가 (D_clean)", "끝에서 입력이 달라졌는가", "산출 용량이 상한 안인가 — 끝 기록을 쓰기 전", "산출 용량이 상한 안인가 — 끝 기록을 쓴 뒤", "끝 기록을 기록 한도 안에 다 썼는가",
              "산출 용량이 상한 안인가 — launcher 의 확인", "launcher 의 사후 대조가 통과했는가", "launcher 자신의 오류가 없는가", "사전 대조가 통과했는가", "STORE_A 의 게시가 성공했는가")),
    ("다음 단계가 읽는 값", ("완료 행의 다시 계산한 값 (분모가 아닌 행)", "ρ 의 분모의 값", "ρ 행의 값", "ρ 행의 두 성분 가운데 값을 정하지 않은 쪽", "완료 행의 점이 허용 안인가 (증인인가)", "완료 행의 외삽 라벨 — 양극 (밖으로 나간 점의 수)", "완료 행의 외삽 라벨 — 음극 (밖으로 나간 점의 수)", "완료 행이 오류로 끝났는가", "완료 행이 수렴했는가, 평가 수를 다 썼는가", "완료 행의 평가 수",
              "완료 행을 다시 계산했는가 (재평가의 오류)", "완료 행의 점이 유한한가", "완료 행의 점이 상자 안인가", "같은 점을 돌려준 두 행의 값", "처음 아홉 평가 안에서 오류가 났는가 (자료 행 · 상자 · run 이 같은 행 셋)", "최적화기가 목적함수를 불렀는가 (상자 · run 이 같은 모든 행)")),
)
FAMILY = (("중지의 까닭 — ", "중지의 까닭 — ", "중지의 까닭 (이것인가, 뒤의 것인가)"), ("완료 행의 외삽 라벨 — ", "완료 행의 외삽 라벨 — ", "완료 행의 외삽 라벨 (밖으로 나간 점의 수 — 양극 · 음극)"), ("비용 규칙의 tick — ", "비용 규칙의 tick — ", "비용 규칙의 tick 의 수"), ("비용 규칙의 설명 글 — ", "비용 규칙의 설명 글 — ", "비용 규칙의 설명 글"),
          ("입력의 기대 sha256 — ", "입력의 기대 sha256 — ", "입력의 기대 sha256"), ("자료 파일의 크기 — ", "자료 파일의 크기 — ", "자료 파일의 크기"),
          ("소스 목록 밖 파일의 ", "소스 목록 밖 파일의 ", "소스 목록 밖에서 실행되는 파일의 기대값"), ("파일의 자리 — ", "파일의 자리 — ", "파일의 자리"),
          ("산출 용량이 상한 안인가 — ", "산출 용량이 상한 안인가 — ", "산출 용량이 상한 안인가 (P6)"), ("부르지 않은 wave 의 ", "부르지 않은 wave 의 ", "부르지 않은 wave 의 계획"),
          *((h, "wave 의 ", "wave 의 계획") for h in ("wave 의 번호", "wave 의 작업", "wave 의 첫 unit")))
FOUR_WAYS = {"다른 시계": {"utc", "t0_utc", "start_utc", "end_utc"}, "폭": {"t_return", "t_rec0", "final_snapshot", "wait_s", "child_maxrss_kib", "prepare_elapsed_s", "t_stop", "worker_end", "cpu", "stderr_bytes"},
             "따로": {"rss", "disk", "exitcodes", "structural", "run_files"}, "한쪽": {"message", "traceback"}}      # §4-10 의 (마) 가 네 갈래로 적은 이름 — 받은 이름이 달라지면 글을 다시 본다


def told_items(text):
    """'start_match 거부 4 line_plan (자리) + options_binding 보류 읽지 못함' → [(항목, 답, 번호, 이름)] — '읽지 못함' 에는 번호와 이름이 없다."""
    got = []
    for part in text.split(" + "):
        m = re.match(r"(?:(start_match|options_binding) )?(거부|보류) (?:(\d+) (\w+)|읽지 못함)", part) or re.match(r"()()(\d+) (\w+)", part)
        if m:
            item, answer = m[1] or (got[-1][0] if got else ""), m[2] or (got[-1][1] if got else "")
            got.append((item, answer, int(m[3] or 99), m[4]))
    return got


def checks_of(texts):
    """그 글들이 말하는 확인 — '시작점 4 `line_plan` · 13 `loop_relation` (보류)'."""
    by = {}
    for text in texts:
        for item, answer, no, name in told_items(text):
            by.setdefault((item == "options_binding", no), {}).setdefault(name, set()).add(answer)
    return " · ".join(("옵션 " if opt else "") + ("" if no == 99 else f"{no} ") + " ".join((f"`{k}`" if k else "읽지 못함") + (" (보류)" if a == {"보류"} else " (거부 · 보류)" if len(a) == 2 else "") for k, a in ks.items()) for (opt, no), ks in sorted(by.items()))


def facts(fa, NUM):
    """facts_v6.out.txt 와 FACTS_v6.json — 갈리는 사실 · 고정한 사실 · 맞춘 칸."""
    F = json.loads((HERE / "FACTS_v6.json").read_text(encoding="utf-8"))
    G, P = F["갈리는 사실"], F["고정한 사실"]
    split = r"((?:거부|보류|받음) \d+(?: \+ (?:거부|보류|받음) \d+)*)"
    NUM["일부만기록"], NUM["일부만나눔"], NUM["모두기록"], NUM["모두나눔"] = one(rf"(?m)^일부만 바꾼 기록 (\d+) = {split} · 등록한 값을 모두 바꾼 기록 (\d+) = {split}", fa)
    parts = {k: int(v) for k, v in (w.split() for w in NUM["일부만나눔"].split(" + "))}
    assert parts.get("받음", 0) == 0 and sum(parts.values()) == n(NUM["일부만기록"]) == sum(v["하나씩"] + v["여럿씩"] for v in [*G.values(), *P.values()])
    whole = {k: int(v) for k, v in (w.split() for w in NUM["모두나눔"].split(" + "))}
    assert whole.get("받음", 0) == 0 and sum(whole.values()) == n(NUM["모두기록"]) == len(P)
    NUM["일부만기록"], NUM["모두기록"] = c(NUM["일부만기록"]), c(NUM["모두기록"])
    NUM["일부만나눔"], NUM["모두나눔"] = (" · ".join(f"{k} {c(v)}" for k, v in d.items() if v) for d in (parts, whole))
    NUM["남은칸"] = one(r"(?m)^다\. 한 칸만 바꿔도 받지 않는 칸 가운데 어느 사실에도 들지 않은 것 (\d+)$", fa)
    assert NUM["남은칸"] == "0" and F["사실에 들지 않은 칸"] == []
    assert all(v["모두 함께"] != "받음" for v in P.values()) and "받음" not in {w for v in [*G.values(), *P.values()] for q in v["자리"].values() for w in q[1:]}
    near, unclosed = "start_match 4 unit_verdict (900 s 바로 아래)", "start_match 9 rule_record (멈춘 wave 의 unit)"
    assert F["그대로 두어도 걸리는 보류"] == {"중지의 까닭 — 끝난 통지를 늦게 받은 unit 의 900 s 초과 (진행 중)인가, 같은 바퀴의 메모리 상한인가": [[near, unclosed]] * 2,
                                     "중지의 까닭 — 다 끝난 unit 의 900 s 미확인 (완료 관측 지연)인가, 같은 바퀴의 메모리 상한인가": [[near, unclosed]] * 2,
                                     "중지의 까닭 — 다 끝난 unit 의 900 s 초과 (완료 하한)인가, 같은 바퀴의 메모리 상한인가": [[unclosed]] * 2,
                                     "unit 이 다 끝났는가 (마지막 작업 하나)": [[], [unclosed]]}, F["그대로 두어도 걸리는 보류"]      # §4-10 의 글
    NUM["갈리는"], NUM["고정"], NUM["모든사실"] = str(len(G)), str(len(P)), str(len(G) + len(P))
    NUM["갈리는한칸"], NUM["갈리는섞음"] = c(sum(v["하나씩"] for v in G.values())), c(sum(v["여럿씩"] for v in G.values()))
    NUM["고정한칸"], NUM["고정섞음"] = c(sum(v["하나씩"] for v in P.values())), c(sum(v["여럿씩"] for v in P.values()))
    NUM["시험갈리는"], NUM["시험고정"] = map(c, one(r"(?m)^등록 시험이 쓰는 것 갈리는 사실 (\d+) · 고정한 사실 (\d+) ", fa))
    NUM["맞춘기록"], NUM["맞춘사실"], NUM["맞춘거부"], NUM["맞춘보류"], NUM["맞춘받음"] = map(c, one(r"(?m)^마\. 맞춘 칸에 다른 쪽의 값을 남긴 기록 (\d+) \(사실 (\d+)\) — 거부 (\d+) · 보류 (\d+) · 받음 (\d+)\. 받은 것은 이름마다 까닭이 있다$", fa))
    assert n(NUM["맞춘기록"]) == n(NUM["맞춘거부"]) + n(NUM["맞춘보류"]) + n(NUM["맞춘받음"])
    two = re.findall(r"(?m)^   (.+?) 를 다른 쪽의 것으로 남겨도 두 방향 모두 받는 사실 (\d+) — 그 칸들은 그 사실을 말하지 않는다: (.+)$", fa)
    assert len(two) == 2 and "그 짝에서만" in two[0][0]
    NUM["맞춘짝둘"], NUM["맞춘짝글"], NUM["맞춘모두둘"], NUM["맞춘모두글"] = *two[0][1:], *two[1][1:]
    got = {k for k, v in F["맞춘 칸"].items() if v["받음"] and not k.startswith("(")}
    assert got == set().union(*FOUR_WAYS.values()), (sorted(got - set().union(*FOUR_WAYS.values())), sorted(set().union(*FOUR_WAYS.values()) - got))
    held_only = [(name, place) for name, v in [*G.items(), *P.items()] for place, q in v["자리"].items() if all(w[0] == "보류" or " 보류 " in w and " 거부 " not in w for w in q[1:])]
    NUM["보류자리"] = str(len(held_only))

    def files_of(places):
        some = {p.split(".")[0].split("[")[0] for p in places}
        assert some <= set(FIFTEEN) | {"mat"}, some
        return [f for f in FIFTEEN if f in some]

    def rows_of(table):
        """→ {줄의 이름: [든 사실들, 자리의 수들, 칸의 수들, 기록들, 모두 함께]} — 같은 갈래의 사실은 한 줄에 모은다."""
        rows = {}
        for name, v in table.items():
            head, title = next(((cut, t) for h, cut, t in FAMILY if name.startswith(h)), ("", name))
            r = rows.setdefault(title, [[], [], [], [], []])
            r[0].append(name.removeprefix(head))
            r[1].append(len(v["자리"])), r[2].append(sum(q[0] for q in v["자리"].values()))
            r[3] += [f for f in files_of(v["자리"]) if f not in r[3]]
            r[4].append(v.get("모두 함께"))
        return rows

    def span(v):
        return c(v[0]) if min(v) == max(v) else f"{c(min(v))} – {c(max(v))}"

    def short(some):
        left = [f for f in FIFTEEN if f not in some]
        return "열다섯 모두" if not left else f"{len(some)} — {' · '.join(left)} 를 뺀 모두" if len(some) > 9 else " · ".join(f for f in FIFTEEN if f in some)

    def md(table):
        more = table is P
        lines = ["| 사실 | 자리 (칸) | 적힌 기록 |" + (" 모두 함께 바꾸면 걸리는 곳 |" if more else ""), "|---|---|---|" + ("---|" if more else "")]
        for title, (some, places, cells, files, together) in rows_of(table).items():
            label = title if len(some) == 1 else f"{title} {len(some)} — " + " · ".join(some)
            said = " / ".join(dict.fromkeys(checks_of([w]) for w in together)) if more else ""
            lines.append(f"| {label} | {span(places)} ({span(cells)}) | {short(files)} |" + (f" {said} |" if more else ""))
        return "\n".join(lines).replace("|0|", "\\|0\\|")

    NUM["표갈리는"], NUM["표고정"] = md(G), md(P)
    lines = ["| 무엇 | 사실 | 자리 (칸) | 그 자리 하나만 바꾸면 걸리는 확인 |", "|---|---|---|---|"]
    for what, some in RESULT:
        for name in some:
            v = {**G, **P}[name]
            lines.append(f"| {what} | {name} | {len(v['자리'])} ({sum(q[0] for q in v['자리'].values()):,}) | {checks_of(w for q in v['자리'].values() for w in q[1:])} |")
    NUM["표결과"], NUM["결과사실"] = "\n".join(lines), str(sum(len(s) for _, s in RESULT))


def pieces(fp, NUM):
    """facts_v6.py --pieces 의 출력."""
    x = one(r"(?m)^라\. .*? 받는 조각 — 갈리는 사실 (\d+) 에서 (\d+) \(판정한 기록 (\d+)\) · 고정한 사실 (\d+) 에서 (\d+) \(판정한 기록 (\d+)\) · 일부러 두 사실을 묶은 짝에서는 찾는다$", fp)
    assert (x[0], x[3], x[1], x[4]) == (NUM["갈리는"], NUM["고정"], "0", "0") and fp.count("따로 바뀔 수 있음") >= 1 and fp.index("따로 바뀔 수 있음") > fp.index("(시험) 두 사실을 한 줄로 묶은 것")
    NUM["조각"], NUM["조각기록"] = "0", c(n(x[2]) + n(x[5]))
    x = one(r"(?m)^   산출의 크기를 적은 칸만 \(같은 때에 잰 것끼리 묶은 넷의 모든 조합 — 판정한 기록 (\d+)\) 바꿔도 받는 사실 (\d+) — 위에 세지 않았다\.", fp)
    only = [m[1] for m in re.finditer(r"(?m)^   ([^\n]+): 자리 \d+ · 판정한 기록 \d+ · 조각 0\n      산출의 크기를 적은 칸만: ", fp)]
    assert n(x[1]) == len(only) <= 9 and len(set(only)) == len(only)
    NUM["크기만기록"], NUM["크기만사실"], NUM["크기만이름"] = c(x[0]), x[1], " · ".join(f"'{v}'" for v in only)


def checks(ch, NUM):
    """checks_table_v6.out.txt 와 CHECKS_v6.json — §4-12 의 표. §4-11 의 표는 loop_v6.py 의 목록이다."""
    head, _, table = ch.partition("\n\n")
    a, b, o, r, h, NUM["확인행"] = one(r"(?m)^확인 (\d+) \(시작점 (\d+) · 옵션 (\d+)\) = 거부 (\d+) · 보류 (\d+) · 표의 행 (\d+)$", head)
    assert (a, b, o, r, h) == tuple(NUM[k] for k in ("확인", "확인시작점", "확인옵션", "확인거부", "확인보류"))
    NUM["확인토막"] = one(r"(?m)^근거 줄 (\d+) 개의 토막이 그 자리에 있다$", head)
    NUM["전제행"] = one(r"(?m)^전제에 기대는 행: (.+)$", head)
    NUM["표확인"] = table.rstrip("\n")
    assert NUM["표확인"].count("\n") == n(NUM["확인행"]) + 1
    said = json.loads((HERE / "CHECKS_v6.json").read_text(encoding="utf-8"))
    assert len(said["rows"]) == n(NUM["확인행"]) and len(said["checks"]) == n(NUM["확인"])
    short = {"reil_c4_monitor.py": "MON", "reil_c4a_run.py": "RUN", "reil_c4_h.py": "ROW"}
    lines = ["| 번호 | 관계 | 성립하는 것 | 어긋나면 | 소스 |", "|---|---|---|---|---|"]
    for i, (name, text, where, _) in enumerate(J.LOOP.RELATIONS, 1):
        for k, v in short.items():
            where = where.replace(k, v)
        lines.append(f"| {i} | {name} | {text} | " + (f"**보류** — {J.LOOP.HELD[name]}" if name in J.LOOP.HELD else "거부") + f" | {where} |")
    NUM["표관계"] = "\n".join(lines)
    assert len(J.LOOP.RELATIONS) == 30 and {r[0] for r in J.LOOP.RELATIONS[22:]} == set(J.LOOP.HELD) and J.LOOP.WIDTH == 5.0 and J.LOOP.SOON == 1.0


SAY = {                                                                     # 이름만으로 뜻이 안 보이는 경우에만 붙이는 설명
    "box_file": "MANIFEST 는 그대로 두고 상자 파일만", "npy_file": "파일 하나", "options_file": "MANIFEST 는 그대로",
    "unit_hidden_wrong_reason": "`J_V\\|A1\\|0` 을 끝점 관문의 까닭으로 숨김", "unit_hidden_data_gate": "같은 행의 J_D 와 ρ 를 함께 자료 관문으로 숨김",
    "rho_hidden": "앞 조건이 맞는 ρ 를 미실행으로", "rho_hidden_before_the_stop": "둘째 ρ 에서 중지된 실행에서, 이미 끝난 첫 ρ 를 미실행으로",
    "pair_swap": "두 작업의 번호와 시작점을 맞바꿈", "unit_swap": "`J_V\\|A0\\|0` 과 `J_V\\|A1\\|0` 의 행을 맞바꿈", "row_order_in_unit": "이웃한 두 행의 자리를 바꿈",
    "duplicate_row": "앞 행을 한 번 더 넣음", "missing_row": "`J_V\\|A1\\|0` 의 행 하나를 뺌", "rows_a_only": "한쪽 사본만",
    "no_call_with_value": "평가 수 0 의 오류 행으로 바꾼 뒤 `x_first` 에 예측을 적음", "no_call_without_note": "평가 수 0 의 오류 행으로 바꾼 뒤 까닭을 지움",
    "evaluated_without_value": "평가 수는 그대로 두고 `null` 로", "partial_no_call_with_value": "평가 수 0 의 부분 기록에 값",
    "unit_never_observed": "`J_V\\|A1\\|0` 의 128 행이 모두 미관측인데 인계 목록에 있음", "partial_missing_in_row": "행의 사본만 지움", "partial_missing_in_line": "감시 줄의 항목만 지움",
    "one_value_everywhere": "`final_tr_radius` 를 세 파일과 모든 행에서", "supervisor_x0": "한 작업의 시작점",
}
SEALED = {"planned_value", "documented_false", "accepted_false", "implementation_names"}


def cases(cs):
    """cases_v6.out.txt → [(묶음, 이름, [(항목, 답, [(번호, 확인, 자리)])], 바탕, 고정값도, [(기록 이름들, 칸의 글)])]"""
    got, group = [], None
    for ln in cs.splitlines():
        if ln.startswith("== "):
            group = ln[3:]
            if group.startswith("같은 기록에서"):
                break
        elif ln.startswith("   "):
            files, _, what = ln.strip().partition(": ")
            got[-1][5].append((files.split(" · "), what))
        elif " — " in ln:
            name, what, base, *rest = ln.split(" — ")
            told = []
            for w in re.split(r" · (?=(?:시작점|옵션) (?:거부|보류) )", what):
                item, answer, some = re.fullmatch(r"(시작점|옵션) (거부|보류) (.+)", w).groups()
                told.append((item, answer, [re.fullmatch(r"(\d+) (\w+)(?: \((.+)\))?", v).groups() for v in some.split(" + ")]))
            got.append((group, name, told, base.removeprefix("바탕 "), bool(rest), []))
    return got


def tables_of_cases(cs, NUM):
    """§6-1 의 세 표 — 폴더로도 보는 경우 (시작점 · 옵션) 와 함수를 바로 불러서만 보는 경우."""
    every = cases(cs)

    def waits(told):
        """그 기록의 답이 보류인가 — 두 항목 가운데 하나라도 거부면 거부다."""
        return {answer for _, answer, _ in told} == {"보류"}

    assert len(every) == n(NUM["경우"]) and sum(waits(r[2]) for r in every) == n(NUM["경우보류"])
    wide = "줄인 표 밖의 unit 의 완료 행"
    for name, mine in (("작은경우", [r for r in every if not r[0].startswith(wide)]), ("밖행", [r for r in every if r[0].startswith(wide)]), ("폴더경우", [r for r in every if r[0].startswith("폴더의 사본")])):
        held = sum(waits(r[2]) for r in mine)
        assert len(mine) == n(NUM[name]), name
        NUM[name + "거부"], NUM[name + "보류"] = str(len(mine) - held), str(held)

    def cells(what):
        """칸의 글을 표에 넣을 꼴로 — 자리마다 칸 이름 (여섯을 넘으면 앞의 셋과 수)."""
        got = []
        for p in what.split(" / "):
            at = re.match(r"\[([^\]]+)\] (.*)", p) if not p.startswith("[]") else None
            where, some = (at[1], at[2]) if at else ("", p)
            some = [x.removeprefix("행의 ").removeprefix("[].") for x in some.split(" · ")]
            some = [re.sub(r"^(\S+)( ×\d+)?$", r"`\1`\2", x) for x in some]
            some = " · ".join(some) if len(some) <= 6 else " · ".join(some[:3]) + f" 등 {len(some)} 칸"
            where = re.sub(r"^작업 \d+ … 작업 \d+ 의 (\d+) 곳$", r"작업 \1 곳", where)
            got.append((where.replace("|", "\\|") + ": " if where else "") + some)
        return " / ".join(got)

    def folder_table(kind):
        """폴더로도 보는 경우 하나에 줄 하나 — kind '시작점' 은 시작점 항목이 걸리는 것 (seal_manifest 는 옵션 쪽에 둔다)."""
        mine = [r[1:] for r in every if r[0].startswith("폴더의 사본") and (r[2][0][0] == "시작점" and len(r[2]) == 1) == (kind == "시작점")]
        lines = ["| 걸리는 확인 | 경우 | 바탕 | 바꾸는 칸 |", "|---|---|---|---|"]
        for name, told, base, pins, changed in mine:
            (no, check, _), = told[-1][2]
            check = f"{no} `{check}`" + (" (두 항목 모두)" if len(told) > 1 else "") + (" — **보류**" if told[-1][1] == "보류" else "")
            if base == "다시 지음":
                text = "기록 전체를 그 꼴로 다시 지음"
            elif name in SEALED:
                own = [x for x in changed[0][1].split(" · ") if x.startswith("opt.")]
                assert changed[0][0] == ["재료"] and len(own) == 1 and pins and sum(len(fs) * len(w.split(" · ")) for fs, w in changed[1:]) == 24, name      # 봉인 MANIFEST 가 적힌 21 과 옵션 표가 적힌 3
                text = f"재료의 `{own[0].removeprefix('opt.')}` · 봉인 MANIFEST 와 옵션 표의 sha256 이 적힌 자리 전부 (24) · 판정기의 고정값 둘"
            else:
                assert not pins, name
                text = " / ".join(f"{'재료' if fs == ['재료'] else ' · '.join(f'`{f}`' for f in fs)} — {cells(w)}" for fs, w in changed)
            lines.append(f"| {check} | `{name}`" + (f" ({SAY[name]})" if name in SAY else "") + f" | {'—' if base == '다시 지음' else f'`{base}`'} | {text} |")
        return "\n".join(lines), str(len(mine))

    NUM["표폴더시작점"], NUM["폴더시작점"] = folder_table("시작점")
    NUM["표폴더옵션"], NUM["폴더옵션"] = folder_table("옵션")
    assert n(NUM["폴더시작점"]) + n(NUM["폴더옵션"]) == n(NUM["폴더경우"])
    by, rows = {}, [r for r in every if not r[0].startswith("폴더의 사본")]
    for group, name, told, *_ in rows:
        key = tuple((item, answer, tuple(dict.fromkeys((int(no), check) for no, check, _ in some))) for item, answer, some in told)
        by.setdefault(key, []).append(f"`{name}`" + (" ＋" if group.startswith(("v6 에서", "줄인 표 밖")) else ""))
    NUM["더한경우"], NUM["작은바로"] = str(sum(" ＋" in v for some in by.values() for v in some)), str(len(rows) - n(NUM["밖행"]))
    assert len(rows) == n(NUM["바로경우"]) and n(NUM["더한경우"]) == n(NUM["새경우"]) + n(NUM["밖부분"]) + n(NUM["밖행"]) and n(NUM["작은바로"]) + n(NUM["폴더경우"]) == n(NUM["작은경우"])
    lines = ["| 걸리는 확인 | 답 | 경우 |", "|---|---|---|"]
    for key in sorted(by, key=lambda k: (k[0][0] != "시작점", waits(k), k[0][2][0][0])):
        check = " · ".join(f"{item} " + " + ".join(f"{no} `{name}`" for no, name in some) + " (보류)" * (answer == "보류" and not waits(key)) for item, answer, some in key)
        lines.append(f"| {check} | {'**보류**' if waits(key) else '거부'} | {' · '.join(by[key])} |")
    NUM["표바로"] = "\n".join(lines)
    NUM["현행항목"], a, b = one(r"(?m)^기록만으로 정해지는 항목 (\d+) — 폴더로 보는 정상 (\d+) 과 받지 않는 것 (\d+) 에서 모두 참$", cs)
    assert n(a) == len(J.FOLDER_ACCEPT) and b == NUM["폴더경우"]


TEST_OF = {                                                                 # cost_v6.py 의 묶음 → (시험, 시험 이름의 수, 판정한 기록의 수가 되어야 하는 이름들)
    "칸 하나씩": ("`test_t05_judge_one_field_changes` · `test_t05_judge_on_a_longer_table` 의 `fields`", 16, ("칸기록", "보류칸기록", "이은칸기록")),
    "사실의 자리를 일부만": ("`test_t05_judge_partial_changes`", 2, ("시험갈리는", "시험고정")),
    "사본의 자리를 하나씩": ("`test_t05_judge_copied_values`", 1, ("사본한자리",)),
    "직접 부르기 (정상 · 거부와 보류 · 깨짐 · 전체 크기의 정상)": ("`test_t05_judge_direct_cases` · `test_f8_the_judge_accepts_full_size_records`", 8, ("정상", "작은경우", "깨짐", "전체수")),
    "이은 표로 다시 (정상 · 거부와 보류)": ("`test_t05_judge_on_a_longer_table` 의 `accepts` · `refuses`", 2, ("이은정상", "이은경우")),
    "줄인 표 밖의 완료 행 (전체 크기)": ("`test_f8_the_judge_refuses_full_size_records`", 3, ("밖행",)),
}


def times(co, NUM):
    """cost_v6.out.txt — 지름길 없이 잰 시간. 상한은 (두 배 + 2026-12-08 의 GREEN 전체의 다섯 배) 를 600 s 단위로 올린 것이다."""
    NUM["시간판"] = one(r"(?m)^파이썬 (3\.\d+\.\d+) · 묶음마다 한 프로세스 · 지름길 없이$", co)
    got = re.findall(r"(?m)^(.+?): 기록 ([\d,]+) · (\d+) s · 가장 많이 쓴 기억 장치 ([\d,]+) MiB$", co)
    assert [g[0] for g in got] == list(TEST_OF)
    for name, seen, _, _ in got:
        assert n(seen) == sum(n(NUM[k]) for k in TEST_OF[name][2]), name
    NUM["표시간"] = "\n".join(["  | 묶음 | 시험 | 판정한 기록 | 시간 | 가장 많이 쓴 기억 장치 |", "  |---|---|---|---|---|"]
                           + [f"  | {name} | {TEST_OF[name][0]} | {c(n(seen))} | {c(n(s))} s | {mib} MiB |" for name, seen, s, mib in got])
    total = sum(n(g[2]) for g in got)
    guess = math.ceil(2 * total + 5 * 120.6)
    NUM["시간합"], NUM["시간어림"], NUM["시간상한"], NUM["시간이름"] = c(total), c(guess), c(-(-guess // 600) * 600), str(sum(v[1] for v in TEST_OF.values()))


PAIR = {"은": "은는", "는": "은는", "이": "이가", "가": "이가", "을": "을를", "를": "을를", "과": "과와", "와": "과와", "이다": ("이다", "다")}
HOLE = re.compile(r"⟦([^⟧]+)⟧(?:( ?)(이다|은|는|이|가|을|를|과|와)(?![가-힣]))?")


def fill(text, NUM):
    """빈칸에 값을 넣고, 바로 뒤의 조사를 그 끝소리에 맞춘다 (2 · 4 · 5 · 9 는 받침이 없다). 값이 없는 빈칸은 그대로 둔다."""
    def put(m):
        if m[1] not in NUM:
            return m[0]
        v, gap, word = str(NUM[m[1]]), m[2] or "", m[3]
        return v + gap + PAIR[word][v[-1] in "2459"] if word else v
    return HOLE.sub(put, text)


def new_tests(text):
    """요청서 §6-1 의 표 → (함수의 수, 시험 이름의 수, [(함수, 경우의 수를 적은 칸)])."""
    part = text[text.index("### 6-1. 새 시험"):]
    got = re.findall(r"(?m)^\| `(test_\w+)` \| (.+?) \|", part[:part.index("\n- 함수는 ")])
    assert len(got) == len({k for k, _ in got})
    return len(got), sum(1 if how == "—" else math.prod(map(int, re.findall(r"(\d+)(?= ×|$)", how))) for _, how in got), got


def numbers(draft=False):
    """→ {이름: 글}. draft 이면 아직 없는 출력은 건너뛴다 (무엇을 건너뛰었는지 찍는다)."""
    NUM = {"도구들": " · ".join(f"`{f}` {md5ish(f)}" for f in TOOLS if (HERE / f).exists() or not draft)}
    steps = ((judged, ("judge_model_v6",)), (against, ("against_v5",)), (fields, ("field_table_v6", "field_table_v6_checks", "field_table_v6_shape")), (replayed, ("replay_v6",)), (filtered, ("filter_v6",)), (rolled, ("random_runs_v6",)),
             (copied, ("copies_v6",)), (facts, ("facts_v6",)), (pieces, ("facts_v6_pieces",)), (checks, ("checks_table_v6",)), (tables_of_cases, ("cases_v6",)), (times, ("cost_v6",)))
    for step, names in steps:
        if draft and not all((HERE / f"{k}.out.txt").exists() for k in names):
            print("아직 없는 출력:", step.__name__, " · ".join(names))
            continue
        step(*map(out, names), NUM)
    return NUM
