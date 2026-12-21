"""등록 초안 v1 §3–§4 의 옛 규칙 — 같은 입력에서 무엇이 달라졌는지 보는 데만 쓴다.

v1 이 적지 않은 곳 (여러 칼날이 함께 걸릴 때) 은 두 판정문이 읽은 대로 '비교를 하나씩만 뒤집어 보기' 로 둔다
(v1 L139 · L268).  L 번호 = preregistration_draft_v1.md."""
import math

import numpy as np

from famdiag_rules_v2 import (BOTH, INSEP, KNIFE, LARGE, MET, NOT, SMALL, UNK, F, TechError, parts, share)


def class_i(d202, d101):
    """두 시각 차의 평균 하나 · 절댓값만 (L241 · L250)."""
    m, k = abs(sum(d202)) / 2, abs(sum(d101)) / 2
    if k >= SMALL:
        return UNK, ["대조 기준 아님"]
    return (MET if m < SMALL else NOT if m >= LARGE else UNK), []


def trace_gate(steps):
    """걸음은 '늘어남' 만 본다 (L124)."""
    if any(b <= a for a, b in zip(steps, steps[1:])):
        raise TechError("TRACE_STEPS_MISMATCH")


def cells(clouds, lid_um):
    """S_R0(v; p) 에 구름 p 의 상판 높이를 쓴다 (L209)."""
    return {(v, p): share(clouds[p], 1.0 / v, lid_um[p] * v) for v in (12, 14) for p in (12, 14)}


def share_change(clouds):
    """(dS_0.10, theta = max(0.025, 3 nu)) — 띠 끝 하나라도 0/0 이면 TECH_ERROR (L140 · L166 · L180)."""
    s0, nu = [], []
    for c in (12, 14):
        g, m, am = clouds[c]
        s, out = 0.5 / c, []
        for b in (0.10 - s / 2, 0.10, 0.10 + s / 2):
            w = m * np.clip((b - g + 0.5 * s) / s, 0.0, 1.0)
            tot = float(np.sum(w))
            out.append(float(np.sum(w[am])) / tot if tot > 0.0 else float("nan"))
        if not all(map(math.isfinite, out)):
            raise TechError("NONFINITE_MEASURE")
        s0.append(out[1]), nu.append(max(out) - min(out))
    return s0[1] - s0[0], max(0.025, 3.0 * max(nu))


def _once(state, flips, judge):
    """명목 답 + 칼날 비교를 하나씩만 뒤집은 답들 → 모두 같으면 그 답, 아니면 판단 불가."""
    got = {judge(state)}
    for k in flips:
        t = dict(state)
        t[k] = not t[k]
        got.add(judge(t))
    return next(iter(got)) if len(got) == 1 else UNK


def class_ii(s202, s101):
    """s = (12c 간격들, 14c 간격들, dS, theta) · 신호 = N_flip >= 1 또는 |dS| >= theta (L251)."""
    state, knife = {}, []
    for who, (g12, g14, d, th) in (("2", s202), ("1", s101)):
        for c, g in ((12, g12), (14, g14)):
            for a, x in enumerate(g):
                for mark, thr in (("near", F(1, 10)), ("far", F(1, 4))):
                    state[who, c, a, mark] = F(x) <= thr if mark == "near" else F(x) > thr
                    if abs(F(x) - thr) <= KNIFE:
                        knife.append((who, c, a, mark))
        state[who, "share"] = abs(d) >= th
        if abs(abs(d) - th) <= float(KNIFE):
            knife.append((who, "share"))

    def judge(t):
        sig = [t[w, "share"] or any((t[w, 12, a, "near"] and t[w, 14, a, "far"]) or (t[w, 14, a, "near"] and t[w, 12, a, "far"])
                                    for a in range(len(s[0]))) for w, s in (("2", s202), ("1", s101))]
        return NOT if not sig[0] else BOTH if sig[1] else MET
    return _once(state, knife, judge)


def class_iii(cells202, cells101, ii):
    """부호를 끝 도약과 견주지 않는다 · 대조는 rep 만 (L252) · (ii) 가 칼날로 판단 불가이면 (iii) 도 (L268)."""
    if ii != NOT:
        return UNK if ii == UNK else INSEP
    state, knife = {}, []
    for who, cl in (("2", cells202), ("1", cells101)):
        for n, v in parts(cl).items():
            if n != "total":
                state[who, n, "big"], state[who, n, "neg"] = abs(v) >= SMALL, v < 0
                if abs(abs(v) - SMALL) <= KNIFE:
                    knife.append((who, n, "big"))

    def rep(t, w):
        a, b = t[w, "rep12", "big"], t[w, "rep14", "big"]
        if not a and not b:
            return "없음"
        return "신호" if a and b and t[w, "rep12", "neg"] == t[w, "rep14", "neg"] else "불분명"

    def judge(t):
        if t["2", "geo12", "big"] or t["2", "geo14", "big"]:
            return INSEP
        r = rep(t, "2")
        if r != "신호":
            return NOT if r == "없음" else UNK
        return {"없음": MET, "신호": BOTH}.get(rep(t, "1"), UNK)
    return _once(state, knife, judge)


def bind(counted_sha, local_rows):
    """서버에 함께 놓인 목록 사본과만 견준다 (L111)."""
    return "PASS" if counted_sha in local_rows else "RECEIPT_SHA_MISMATCH"
