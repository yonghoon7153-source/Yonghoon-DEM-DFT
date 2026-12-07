#!/usr/bin/env python3
"""unittest -v 출력 둘의 구조 대조 (12-07 · 우리 트리 재현용 · 표준 라이브러리만 · 파일 쓰기 없음).

agy 사본 (unittest_35_scrubbed.txt) 은 119 자에서 줄이 접혀 있고 경로가 <tmp> 로 가려져 있어 cmp 로 대조할 수 없다.
그래서 줄바꿈을 지운 문자열에서 세 가지를 뽑아 견준다:
  ① 시험 이름 35 개의 순서 (모듈 앞 `scripts.` 접두는 무시)
  ② 끝 줄 `Ran N tests … OK`
  ③ `[TEST-STANDIN]` 줄 수 · 대괄호 표지 (예: [DONE-VERIFIED] · [RUN_ALL COMPLETE]) 종류별 개수
시간 (wall=…s · Ran … in …s) 과 경로는 견주지 않는다.

명령: python3 -I -B compare_unittest_structure.py <agy 출력> <우리 출력>
"""
import re
import sys
from collections import Counter

TEST_RX = re.compile(r"(test_\w+) \((?:scripts\.)?(test_wad_\w+)\.(\w+)\.(test_\w+)\)")
TAG_RX = re.compile(r"\[([A-Z][A-Z0-9_\-]*(?: [A-Za-z0-9][A-Za-z0-9_\-]*)*)\]")
FINAL_RX = re.compile(r"Ran (\d+) tests? in [\d.]+s\s*\n\s*\n?(OK[^\n]*|FAILED[^\n]*)")


def joined(t: str) -> str:
    return "".join(t.splitlines())


def tests(t: str) -> list:
    return [(m.group(2), m.group(3), m.group(4)) for m in TEST_RX.finditer(joined(t)) if m.group(1) == m.group(4)]


def final(t: str):
    m = FINAL_RX.search(t)
    return (int(m.group(1)), m.group(2).strip()) if m else None


def main() -> int:
    a = open(sys.argv[1], encoding="utf-8").read()
    o = open(sys.argv[2], encoding="utf-8").read()
    ta, to = tests(a), tests(o)
    print(f"agy_tests={len(ta)} ours_tests={len(to)} same_ordered_list={ta == to}")
    print(f"agy_final={final(a)} ours_final={final(o)}")
    sa = sum("TEST-STANDIN" in ln for ln in a.splitlines())
    so = sum("TEST-STANDIN" in ln for ln in o.splitlines())
    print(f"agy_TEST-STANDIN_lines={sa} ours_TEST-STANDIN_lines={so}")
    ga, go = Counter(TAG_RX.findall(joined(a))), Counter(TAG_RX.findall(joined(o)))
    keys = sorted(set(ga) | set(go))
    nd = 0
    for k in keys:
        if ga.get(k, 0) != go.get(k, 0):
            nd += 1
            print(f"  tag_count_diff [{k}]: agy={ga.get(k, 0)} ours={go.get(k, 0)}")
    print(f"bracket_tags_distinct={len(keys)} tag_count_diffs={nd}")
    same = ta == to and final(a) == final(o) and sa == so and nd == 0
    print(f"STRUCTURE_SAME={same}")
    return 0 if same else 1


if __name__ == "__main__":
    raise SystemExit(main())
