"""등록 초안 v2 의 분류 규칙 — 합성 입력 확인용 참조 구현 (진단 도구가 아니다).

영수증 · 상태 파일을 읽지 않고, 받은 숫자에 초안 §3–§5 의 규칙만 댄다.  표준 라이브러리 + NumPy · Python 3.8 이상.
몫 (셀) 을 만드는 합만 float64 이고, 그 뒤의 뺄셈 · 비교는 모두 정확한 유리수다 (float 를 Fraction 으로 그대로
옮긴다) — 계산 순서로 답이 갈리지 않는다."""
import math
from collections import namedtuple
from fractions import Fraction as F
from itertools import product

import numpy as np

MET, NOT, UNK, INSEP, BOTH = "충족", "미충족", "판단 불가", "분리 불가", "신호 · s202 고유 아님"
SMALL, LARGE = F(1, 40), F(1, 20)          # §4-1: 작다 < 0.025 · 크다 >= 0.05
NEAR, FAR = F(1, 10), F(1, 4)              # §3-3: 상판에 가까움 <= 0.10 um · 멂 > 0.25 um
KNIFE = F(1, 10 ** 9)                      # §4-4: 칼날 창
HOLD = {10: 825, 12: 990, 14: 1155}        # §2-3 TRACE: 유지 걸음
STEPS = {10: (20, 300, 600, 825), 12: (20, 300, 600, 900, 990), 14: (20, 300, 600, 900, 1155)}
U = (F(1, 3), F(2, 3))                     # §3-1: 보는 두 시각 (유지 비율)
BREAKS = (F(300, 990), F(600, 1155), F(600, 990), F(900, 1155))   # 두 격자 중간 행 공통 구간의 꺾임 시각


class TechError(Exception):
    """고정 코드만 담는다 (§2-3)."""


# ---- (i) 두 시각에서 따로 ------------------------------------------------------------------------
def trace_gate(c, steps_hold, steps):
    if steps_hold != HOLD[c] or tuple(steps) != STEPS[c]:
        raise TechError("TRACE_STEPS_MISMATCH")


def at(c, rows, u):
    """저장 4 자리 정수 행을 유지 비율 u 에서 읽은 값."""
    s, t = STEPS[c], u * HOLD[c]
    for i in range(len(s) - 1):
        if s[i] <= t <= s[i + 1]:
            w = (t - s[i]) / (s[i + 1] - s[i])
            return ((1 - w) * rows[i] + w * rows[i + 1]) / 10000
    raise TechError("INTERP_OUT_OF_RANGE")


def diffs(rows12, rows14, times=U):
    return tuple(at(14, rows14, u) - at(12, rows12, u) for u in times)


def level(d):
    """끝 도약 (+) 을 기준으로 부호를 붙인 다섯 칸."""
    if d <= -LARGE:
        return "반대 큼"
    if d <= -SMALL:
        return "반대 중간"
    if d < SMALL:
        return "작음"
    return "중간" if d < LARGE else "큼"


def class_i(d202, d101, between=None):
    a, b = level(d202[0]), level(d202[1])
    tags = ["부호 반전"] if "반대" in a + b else []
    if any(abs(d) >= SMALL for d in d101):
        return UNK, tags + ["대조 기준 아님"]
    res = UNK if tags else MET if a == b == "작음" else NOT if a == b == "큼" else UNK
    if between is not None and ((res == MET and any(abs(d) >= SMALL for d in between)) or
                                (res == NOT and any(d < LARGE for d in between))):
        tags.append("사이 시각 벌어짐")    # 표지만 (부류는 두 시각으로)
    return res, tags


# ---- (ii) 알갱이가 두 띠 사이를 넘었나 ------------------------------------------------------------
Flip = namedtuple("Flip", "may n_in n_out lo hi")


def gap_pt(z_lid_box, z_top_box, lx_um=20):
    """상판 간격 [um] = (상판 높이 - 알갱이 맨 위 점) x lx · 저장된 두 수의 정확한 차."""
    return (F(float(z_lid_box)) - F(float(z_top_box))) * F(lx_um)


def _sides(g):
    """한 간격의 (가까움, 멂) — 문턱에서 1e-9 안이면 두 쪽 다."""
    near = [g <= NEAR] if abs(g - NEAR) > KNIFE else [True, False]
    far = [g > FAR] if abs(g - FAR) > KNIFE else [True, False]
    return [(n, f) for n in near for f in far]


def signal(g12, g14):
    """알갱이별 12c · 14c 간격 → 신호의 가능한 값 · N_flip 명목값 (들어옴 · 나감) · 가능한 범위 lo–hi."""
    lo = hi = n_in = n_out = 0
    for x, y in zip(g12, g14):
        x, y = F(x), F(y)
        can = {(n1 and f2) or (n2 and f1) for n1, f1 in _sides(x) for n2, f2 in _sides(y)}
        lo += can == {True}
        hi += True in can
        n_in += x > FAR and y <= NEAR
        n_out += x <= NEAR and y > FAR
    return Flip({True} if lo else {True, False} if hi else {False}, n_in, n_out, lo, hi)


def class_ii(f202, f101):
    return {NOT if not a else BOTH if b else MET for a in f202.may for b in f101.may}


def tags_ii(f202, f101):
    """명목값으로 붙이는 표지 (부류는 안 바꾼다)."""
    tags = ["14c 에서 떨어짐만"] if f202.n_out and not f202.n_in else []
    if f101.n_in + f101.n_out and not f202.n_in + f202.n_out:
        tags.append("대조에만 신호")
    return tags


# ---- (iii) 교차 분해 -----------------------------------------------------------------------------
def lid_weight(g_um, dx_um, lid_cells):
    """상판 아래 g 인 점의 무게 = 생산자 이차 B-스플라인 x 선형 상판 무게 (위상 = 무게를 대는 격자의 실제 상판)."""
    ph = lid_cells - math.floor(lid_cells)
    z = ph - np.asarray(g_um, dtype=np.float64) / dx_um
    base = np.floor(z - 0.5)
    fx = z - base
    w = (0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2)
    return sum(w[k] * np.clip(base + k + 0.5 - ph, 0.0, 1.0) for k in range(3))


def share(cloud, dx_um, lid_cells):
    g, m, am = cloud
    e = m * lid_weight(g, dx_um, lid_cells)
    top, tot = float(np.sum(e[am])), float(np.sum(e))
    if not (math.isfinite(top) and math.isfinite(tot)):
        raise TechError("NONFINITE_MEASURE")
    if tot == 0.0:
        raise TechError("ZERO_DENOMINATOR")
    return top / tot


def cells_v2(clouds, lid_um):
    """S_R0(v; p): 격자 v 의 간격 · v 의 실제 상판 높이로 구름 p 의 깊이 분포를 잰 AM 몫."""
    return {(v, p): share(clouds[p], 1.0 / v, lid_um[v] * v) for v in (12, 14) for p in (12, 14)}


def same_phase(clouds, lid_um):
    """상판 위상을 한쪽에 고정하고 격자 간격만 바꾼 몫 넷 (두 구름 x 두 상판) — '위상 몫' 표지의 재료."""
    return [share(clouds[p], 1.0 / 14, lid_um[v] * v) - share(clouds[p], 1.0 / 12, lid_um[v] * v)
            for p in (12, 14) for v in (12, 14)]


PARTS = {"rep12": ((14, 12), (12, 12)), "rep14": ((14, 14), (12, 14)),
         "geo12": ((12, 14), (12, 12)), "geo14": ((14, 14), (14, 12)), "total": ((14, 14), (12, 12))}
COMPARE = [(n, s) for n in ("rep12", "rep14", "geo12", "geo14") for s in "+-"] + [("total", "+")]


def parts(cells):
    s = {k: F(v) for k, v in cells.items()}
    return {n: s[x] - s[y] for n, (x, y) in PARTS.items()}


def _holds(value, sign):                   # "+": 값 >= 0.025 · "-": 값 <= -0.025
    return value >= SMALL if sign == "+" else value <= -SMALL


def _move(truth, cells, eps=F(1, 10 ** 30)):
    """네 셀을 함께 조금 옮겨 비교 결과 묶음 truth 를 만든 자리 (차 부등식의 정확한 풀이 · 없으면 None)."""
    edges = []                             # (a, b, w): b <= a + w · 엄격한 부등호는 -eps
    for (n, s), yes in truth.items():
        x, y = PARTS[n]
        if s == "+":
            edges.append((x, y, -SMALL) if yes else (y, x, SMALL - eps))
        else:
            edges.append((y, x, -SMALL) if yes else (x, y, SMALL - eps))
    pos = {k: F(v) for k, v in cells.items()}
    for _ in range(6):
        moved = False
        for a, b, w in edges:
            if pos[a] + w < pos[b]:
                pos[b], moved = pos[a] + w, True
        if not moved:
            return pos
    return None


def patterns(cells, consistent=True):
    """명목 비교 묶음 (맨 앞) 과, 문턱 거리 1e-9 이하인 비교 (칼날) 를 함께 뒤집어 본 묶음들.
    consistent = 나머지 비교를 명목 쪽에 둔 채 네 셀을 함께 옮겨 실제로 만들 수 있는 묶음만."""
    p = parts(cells)
    truth = {(n, s): _holds(p[n], s) for n, s in COMPARE}
    knife = [(n, s) for n, s in COMPARE if abs(p[n] - (SMALL if s == "+" else -SMALL)) <= KNIFE]
    if not knife:
        return [(truth, cells)], knife
    out = []
    for flip in product((False, True), repeat=len(knife)):
        t = dict(truth)
        for k, f in zip(knife, flip):
            t[k] = truth[k] != f
        spot = _move(t, cells)
        if spot is not None or not consistent:
            out.append((t, spot))
    return out, knife


def _sign(t, n):
    return "+" if t[n, "+"] else "-" if t[n, "-"] else "0"


def outcome(t, control=False):
    """한 시드의 교차 분해 칸 (§4-2 표의 줄 순서)."""
    if _sign(t, "geo12") != "0" or _sign(t, "geo14") != "0":
        return "기준 아님" if control else "구름 몫 큼"
    pair = _sign(t, "rep12") + _sign(t, "rep14")
    if pair == "00":
        return "없음"
    if pair == "--":
        return "신호" if control else "rep 반대 부호"
    if pair == "++":
        return "신호" if control or t["total", "+"] else "총차 작음"
    return "rep 불분명"


OWN = {"구름 몫 큼": INSEP, "없음": NOT, "rep 반대 부호": NOT, "총차 작음": UNK, "rep 불분명": UNK}
AGAINST = {"없음": MET, "신호": BOTH, "rep 불분명": UNK, "기준 아님": UNK}


def class_iii(cells202, cells101, f202, f101, reading="가", consistent=True):
    """(iii) 의 가능한 부류 집합 · reading: '가' = 가지마다 읽기 · '나' = (ii) 가 갈리면 곧바로 판단 불가 (§4-4)."""
    if reading == "나" and len(class_ii(f202, f101)) > 1:
        return {UNK}
    ctrl = {"기준 아님"} if True in f101.may else set()
    if False in f101.may:
        ctrl |= {outcome(t, control=True) for t, _ in patterns(cells101, consistent)[0]}
    out = {INSEP} if True in f202.may else set()
    if False in f202.may:
        for o in {outcome(t) for t, _ in patterns(cells202, consistent)[0]}:
            out |= {AGAINST[c] for c in ctrl} if o == "신호" else {OWN[o]}
    return out


def tags_iii(cells202, cells101, f101, same202=None):
    """명목값으로 붙이는 표지 (부류는 안 바꾼다)."""
    t2, t1 = patterns(cells202)[0][0][0], patterns(cells101)[0][0][0]
    o2, o1 = outcome(t2), outcome(t1, control=True)
    tags = [] if o2 in ("신호", "없음") else [o2]
    if o1 == "기준 아님" or f101.n_in + f101.n_out:
        tags.append("대조 기준 아님")
    if o2 == o1 == "신호" and _sign(t1, "rep12") == "-":
        tags.append("대조 rep 부호 반대")
    if o2 == "신호" and same202 is not None and any(F(x) < SMALL for x in same202):
        tags.append("위상 몫")
    return tags


# ---- 한 부류로 · (iv) ----------------------------------------------------------------------------
def one(possible):
    return next(iter(possible)) if len(possible) == 1 else UNK


def class_iv(i, ii, iii):
    return "해당" if MET not in (i, ii, iii) else "아님"


def tags_both(i, iii):
    return ["모순 · 판단 불가"] if i == iii == MET else []


# ---- 곁 보고 (분류에 안 쓴다) ---------------------------------------------------------------------
def band_share(cloud, b_um, s_um):
    """띠 b 의 AM 질량 몫: 모든 점에 세로 폭 비율을 건다 (받침 = g < b + s/2) · 분모 0 = 값 없음 (None)."""
    g, m, am = cloud
    w = m * np.clip((b_um - g + 0.5 * s_um) / s_um, 0.0, 1.0)
    tot = float(np.sum(w))
    return float(np.sum(w[am])) / tot if tot > 0.0 and math.isfinite(tot) else None


def band_side(cloud, c):
    """(S_0.10, nu) — 띠 끝 셋 가운데 하나라도 값 없음이면 nu 도 값 없음."""
    s = 0.5 / c
    v = [band_share(cloud, b, s) for b in (0.10 - s / 2, 0.10, 0.10 + s / 2)]
    return v[1], None if None in v else max(v) - min(v)


# ---- 결속 · 무엇을 낼 수 있나 (§2-2 · §5-6) --------------------------------------------------------
def bind(counted_sha, canonical_rows):
    """센 영수증 해시 ↔ 정본 목록 (등록 핀 커밋의 파일) 에서 그 파일 이름의 줄들."""
    if len(canonical_rows) != 1:
        return "BIND_ROW_NOT_UNIQUE"
    return "PASS" if canonical_rows[0] == counted_sha else "RECEIPT_SHA_MISMATCH"


def overall(main, selected=None):
    """main = 주 네 팔 상태 · selected = 10c 두 팔 상태 (Q1 = 아니오 이면 None) · 위 줄이 앞선다."""
    if "TECH_ERROR" in main:
        return "분류 없음"
    if "PENDING_BINDING" in main:
        return "분류 보류"
    if selected is None or any(s != "PASS" for s in selected):
        return "분류 (10c 미포함)"
    return "분류 (10c 표 포함)"


RELEASE = {"분류 없음": ("상태 요약",), "분류 보류": ("상태 요약",),
           "분류 (10c 미포함)": ("상태 요약", "결과 요약", "세부", "팔 JSON"),
           "분류 (10c 표 포함)": ("상태 요약", "결과 요약", "세부", "팔 JSON")}
