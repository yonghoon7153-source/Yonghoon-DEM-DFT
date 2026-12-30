"""두 회신의 지적을 닫는 규칙을 우리 모형의 판정 쪽 글에 메모리에서만 넣어 보는 고침들 (구현 아님). `harness_v6.judge_with` 에 준다."""

# [C] CP-B1 — 돌려준 좌표가 최적화기의 식에서 나올 수 있는 수인가
IMAGE = '''def ways_to(v, a, b):
    """돌려준 좌표 v 를 내는 축척한 좌표 z 가 [−1, 1] 에 몇이나 있는가 — 최적화기는 z 를 그 안에 넣은 뒤 z × 반폭 + 중심을 상자에 넣어 돌려준다 (cobyqa/problem.py:735–737 · :1146–1148 · :1292–1296 · main.py:1446 · :1471).
    z 의 차례가 지켜지므로 실수의 차례대로 이진 탐색해 처음과 마지막을 찾는다."""
    half, mid = 0.5 * (b - a), 0.5 * (b + a)

    def z_of(n):
        z = struct.unpack("<d", struct.pack("<q", abs(n)))[0]
        return z if n >= 0 else -z

    def first(past):
        lo, hi = -ONE_BITS, ONE_BITS + 1
        while lo < hi:
            m = (lo + hi) // 2
            lo, hi = (lo, m) if past(min(max(z_of(m) * half + mid, a), b)) else (m + 1, hi)
        return lo
    return first(lambda y: y > v) - first(lambda y: y >= v)


ONE_BITS = struct.unpack("<q", struct.pack("<d", 1.0))[0]
ways_to = functools.lru_cache(maxsize=None)(ways_to)


def returned_ok(r, box):'''
B1 = [("def returned_ok(r, box):", IMAGE),
      ("all(a <= v <= b and (v != 0 or math.copysign(1.0, v) > 0) for v, a, b in zip(r[\"x\"], *box))",
       "all(a <= v <= b and (v != 0 or math.copysign(1.0, v) > 0) and ways_to(v, a, b) > 0 for v, a, b in zip(r[\"x\"], *box))")]

# [C] CP-B2 — 뒤에 평가한 점이라도 간격 제약을 정하는 두 좌표의 z 가 하나뿐이면 어긴 만큼이 처음 아홉의 그 점과 같다
SOLE = ("on_the_edge(p, (lo, hi)), False if near & {-1, 0}",
        "on_the_edge(p, (lo, hi)), all(ways_to(v, a, b) == 1 and v not in (min(max(z * (0.5 * (b - a)) + 0.5 * (b + a), a), b) for z in (-1.0, 1.0)) for v, a, b in zip(p[2:], lo[2:], hi[2:])), False if near & {-1, 0}")
B2 = [B1[0], SOLE, ("(far, r[\"x\"][2:] if at < size else None)", "(far, r[\"x\"][2:] if at < size or nine[k][3] else None)")]

# [C] CP-IF1 — 성분이 1.4e154 를 넘지 않는다는 것은 util 이 돌려주는 수가 배정도 실수일 때의 이야기다 (reil_c4_h.py:468–471 은 제곱근 **뒤에** float 로 바꾼다). 그 전제로만 갈리는 기록은 거부가 아니라 보류로
IF1 = [("def nine_agree(pa, back, told):", "def nine_agree(pa, back, told, wide=False):"),
       ("(0, 1) if rated and min(dens[row]) < 1e-154 else (0,)", "(0, 1) if rated and (wide or min(dens[row]) < 1e-154) else (0,)"),
       ('    need("twin_rows", "처음 아홉 점", nine_agree(pa, back, told))\n', '    need("twin_rows", "처음 아홉 점", nine_agree(pa, back, told, True))\n    need("twin_rows", "넘친 비", nine_agree(pa, back, told))\n'),
       ('    ("twin_rows", "다른 시작점의 같은 점"): ', '    ("twin_rows", "넘친 비"): "util 이 돌려주는 수의 형을 보인 근거가 없다 — 배정도 실수보다 넓으면 유한한 두 성분의 비도 넘칠 수 있다",\n    ("twin_rows", "다른 시작점의 같은 점"): ')]

# [우리] CP-B2 와 같은 까닭 — 아홉이 모두 NaN 이던 행이 뒤에 평가한 점을 돌려받으려면 그 점이 더 덜 어겨야 하는데, z 가 하나뿐인 같은 두 좌표면 똑같이 어긴다
NAN = [B1[0], SOLE, ("bare = low > 0 and (far <= low + 2 * KEPT or c == 0 and after > 1)",
                     "bare = low > 0 and (far <= low + 2 * KEPT and not any(tie and p[2:] == r[\"x\"][2:] for p, _, _, tie, *_ in nine) or c == 0 and after > 1)")]

# [A] CP-IF1 의 한 자리 (`_check1_disk` 가 세지 못한 용량 표본) — 거부가 아니라 보류로 · [A] CP-IF2 — 재평가를 잃은 행도 남은 확인을 끝까지 본다
ONE_PLACE = [("""    ("resources_copy", "표본의 요약"): """, """    ("post_items", "세지 않은 용량 표본"): "표본이 수인지 보다가 난 예외를 실행기는 '수가 아니다' 로 읽는다",
    ("resources_copy", "표본의 요약"): """),
             ("""        need("post_items", "", eq(fails, post_told(ln, p6, us, pa, p5)))
""", """        told = post_told(ln, p6, us, pa, p5)
        uncounted = not eq(fails, told) and not str(g).startswith("디스크 표본:") and eq(fails, [f for f in told if f["value"]["item"] != "check_1_in_wave_sample"])
        need("post_items", "", eq(fails, told) or uncounted)
        need("post_items", "세지 않은 용량 표본", not uncounted)
""")]
LOST_ROW = [("""    if lost:
        return o
    need("row_result", "목적함수의 조각", e or (r["components"] is None) == (x["objective"] != "rho"))
""", """    need("row_result", "목적함수의 조각", e or lost or (r["components"] is None) == (x["objective"] != "rho"))
"""),
            ("""need("row_result", "칸의 이름", set(r) - {"label_error"} == FINISHED and ("label_error" not in r or not e and r["n_out_PE"] == r["n_out_NE"] == "미확인"))""",
             """need("row_result", "칸의 이름", set(r) - {"label_error"} == FINISHED and ("label_error" not in r or not e and not lost and r["n_out_PE"] == r["n_out_NE"] == "미확인")
         and (not lost or r["n_out_PE"] == r["n_out_NE"] == "미확인"))"""),
            ("""same(r, "nfev", r["n_eval"]) and told_twice(r, boxes[x["region"]]))""", """same(r, "nfev", r["n_eval"]) and (lost or told_twice(r, boxes[x["region"]])))"""),
            ("""need("row_result", "끝자리 좌표의 두 수", e or eq(r["fun"], r["value"]))""", """need("row_result", "끝자리 좌표의 두 수", e or lost or eq(r["fun"], r["value"]))"""),
            ("""need("row_type", "수와 점", numbers_ok(r, e, boxes[x["region"]]))""", """need("row_type", "수와 점", numbers_ok(dict(r, value=0.0) if lost else r, e, boxes[x["region"]]))"""),
            ("""r.get("witness") == ("invalid:SOLVER_ERROR" if e else witness_of(r)))""", """r.get("witness") == ("invalid:SOLVER_ERROR" if e else "invalid:REEVAL_ERROR" if lost else witness_of(r)))""")]

# 짓는 쪽 — 우리가 지어낸 돌려준 좌표 셋을 최적화기가 돌려줄 수 있는 수로 옮긴다 ([C] CP-B3)
MADE = [("def over_the_gap(r):", '''def landed(v, a, b):
    """최적화기가 이 자리에서 돌려줄 수 있는 수 — v 가 그런 수면 그대로, 아니면 축척했다가 되돌린 것."""
    half, mid = 0.5 * (b - a), 0.5 * (b + a)
    return v if ways_to(v, a, b) else min(max(min(max((v - mid) / half, -1.0), 1.0) * half + mid, a), b)


def over_the_gap(r):'''),
        ('    low = box_of(r["region"])[0][2]\n    at_point(r, [*r["x"][:2], low, low + 0.25])', '    lo, hi = box_of(r["region"])\n    at_point(r, [*r["x"][:2], landed(lo[2], lo[2], hi[2]), landed(lo[2] + 0.25, lo[3], hi[3])])'),
        ('    return [*r["x"][:2], lo[2], hi[3]]', '    return [*r["x"][:2], landed(lo[2], lo[2], hi[2]), hi[3]]'),
        ("[*r[\"x\"][:2], 0.25, 0.25 - 1e-4 + at]", "[*r[\"x\"][:2], landed(0.25, *(e[2] for e in box_of(r[\"region\"]))), landed(0.25 - 1e-4 + at, *(e[3] for e in box_of(r[\"region\"])))]")]
