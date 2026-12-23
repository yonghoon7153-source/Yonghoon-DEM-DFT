#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""펠릿 F0 판정기 — 읽은 값 (readings.json) 에 등록 §8 의 기준만 댄다 (표준 라이브러리만).

    python3 scripts/req04_f0_judge.py <readings.json>

말 넷: met 넘음 · not_met 못 넘음 · technical_stop 기술 중지 (고쳐서 1저자가 다시 승인할 때까지 멈춤) · na N/A.
기준마다 등록 글의 줄과 그 줄의 글자를 단다.  읽은 값이 없거나 유한하지 않으면 넘음이 아니라 기술 중지다.
등록에 통과 선이 없는 것은 판정하지 않는다 — 기준 이름이 없는 값은 실행기의 기록에만 있다.
비교는 적힌 십진수의 정확한 분수로 한다 (꼭 1 % 는 넘음 · 봉인 모듈 `exact` 와 같은 뜻).
"""
from __future__ import annotations

import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Callable, Dict, List, NamedTuple, Optional, Sequence, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from req04_weak_boundary import WeakBoundaryError, exact, force_test  # noqa: E402

MET, NOT_MET, STOP, NA = "met", "not_met", "technical_stop", "na"
WORDS = {MET: "넘음", NOT_MET: "못 넘음", STOP: "기술 중지", NA: "N/A"}

REL = Fraction(1, 10 ** 6)                                     # L653 (O5) 상대 허용
BAND = Fraction(1, 100)                                        # L196 · L656 P_fab ± 1 %
KE_LIMIT = Fraction(1, 10 ** 4)                                # L196 · L198 KE / W_comp
SETTLE_STEPS = 5000                                            # L198 연속 걸음
OVERLAP_LIMIT = Fraction(95, 100)                              # L564 · L583
MIN_POINTS = 4                                                 # L571 창 안 기록
T_CASES = 18                                                   # `req03_trackb_twosphere.py` 의 T1–T8 = 18 건
PHI_WINDOW = {10: ("0.60", "0.78"), 100: ("0.68", "0.86"), 400: ("0.78", "0.96")}      # L572


class Missing(Exception):
    """읽은 값이 없다 · 수가 아니다 · 유한하지 않다."""


class Criterion(NamedTuple):
    name: str
    state: str
    line: int                                                  # 등록 v7.2 의 줄
    quote: str                                                 # 그 줄에 있는 글자
    note: str = ""
    counts: bool = True                                        # 항목 전체의 말에 드는가


def number(r, *path) -> Fraction:
    x = r
    for k in path:
        try:
            x = x[k]
        except (KeyError, IndexError, TypeError):
            raise Missing("없음: " + ".".join(map(str, path)))
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise Missing(f"수가 아님: {'.'.join(map(str, path))} = {x!r}")
    v = float(x)
    if not math.isfinite(v):
        raise Missing(f"유한하지 않음: {'.'.join(map(str, path))} = {x!r}")
    return Fraction(repr(v))


def flag(r, *path) -> bool:
    x = r
    for k in path:
        try:
            x = x[k]
        except (KeyError, IndexError, TypeError):
            raise Missing("없음: " + ".".join(map(str, path)))
    if not isinstance(x, bool):
        raise Missing(f"참/거짓이 아님: {'.'.join(map(str, path))} = {x!r}")
    return x


def guard(name: str, line: int, quote: str, rule: Callable[[], Tuple[str, str]], counts: bool = True) -> Criterion:
    """기준 하나.  읽은 값이 없거나 상했으면 기술 중지다 (넘음으로 세지 않는다)."""
    try:
        state, note = rule()
    except Missing as exc:
        state, note = STOP, str(exc)
    return Criterion(name, state, line, quote, note, counts)


def overall(criteria: Sequence[Criterion]) -> str:
    states = [c.state for c in criteria if c.counts]
    return (STOP if any(s == STOP for s in states) else NOT_MET if any(s == NOT_MET for s in states)
            else NA if any(s == NA for s in states) else MET if states else STOP)


# ───────────────────────── F0-1 ─────────────────────────

def _pairs(r, key: str, need: Sequence[str]) -> Tuple[bool, str]:
    """(이름 · 알려진 값 · 읽은 값) 짝이 모두 상대 10⁻⁶ 안인가 · 있어야 할 이름이 다 있나."""
    rows = r.get(key) if isinstance(r, dict) else None
    if not isinstance(rows, list):
        raise Missing(f"없음: {key}")
    seen, worst = set(), Fraction(0)
    for name, known, read in rows:
        try:
            k, x = exact(known), exact(read)
        except WeakBoundaryError:
            raise Missing(f"유한한 수가 아님: {key} {name}")
        if not k:
            raise Missing(f"알려진 값이 0: {key} {name}")
        seen.add(name)
        worst = max(worst, abs(x - k) / abs(k))
    if not set(need) <= seen:
        return False, "짝이 없음: " + " · ".join(sorted(set(need) - seen))
    return worst <= REL, f"가장 큰 상대 차 {float(worst):.2e}"


def judge_f01(r) -> Tuple[List[Criterion], List[str], Dict[str, str]]:
    paths: Dict[str, str] = {}

    def both():
        pk = r["build"]["packages"] if isinstance(r.get("build"), dict) and isinstance(r["build"].get("packages"), list) else []
        ok = {"GRANULAR", "BPM"} <= set(pk) and flag(r, "build", "mdr_line_ok") and flag(r, "build", "bpm_line_ok")
        return (MET, "") if ok else (STOP, "GRANULAR 의 mdr 과 BPM 의 bpm/rotational (frame average) 이 둘 다 있어야 한다")

    def t18():
        if r.get("twosphere_T1_T8") is None and flag(r, "build", "is_pin_binary"):
            return NA, "실행본이 트랙 B 의 핀과 같은 파일이다"
        n_cases, n_pass = number(r, "twosphere_T1_T8", "n_cases"), number(r, "twosphere_T1_T8", "n_pass")
        return (MET if n_pass == n_cases == T_CASES else STOP), f"{n_pass} / {n_cases}"

    def eta():
        ok, note = _pairs(r, "eta_pairs", ("normal", "tangential"))
        return (MET if ok else STOP), note

    def active():
        n_pressed, n_flagged_pressed = number(r, "active_contact_flag", "n_pressed"), number(r, "active_contact_flag", "n_flagged_pressed")
        n_released, n_flagged_released = number(r, "active_contact_flag", "n_released"), number(r, "active_contact_flag", "n_flagged_released")
        ok = n_pressed > 0 and n_released > 0 and n_flagged_pressed == n_pressed and n_flagged_released == 0
        return (MET if ok else STOP), "힘을 내는 쌍만 골라야 한다 (겹쳐 있어도 힘이 0 이면 아니다)"

    def dump(key):
        return (MET, "") if flag(r, key) else (STOP, "덤프를 못 썼다")

    def area():
        ok, note = _pairs(r, "area_pairs", ("elastic",))
        paths["contact_area"] = "pair/local p13" if ok else "none"
        return (MET if ok else NOT_MET), note + ("" if ok else " → 주 팔을 시작하지 않는다 → 1저자 (O18)")

    def overlap():
        if r.get("overlap_pairs") == []:
            paths["overlap"] = "none"
            return NA, "F0-3 의 겹침 판정 = N/A → 1저자"
        ok, note = _pairs(r, "overlap_pairs", ("side",))
        paths["overlap"] = "records" if ok else "none"
        return (MET if ok else NA), note

    def force():
        table = r.get("force_pairs")
        if not isinstance(table, dict):
            raise Missing("없음: force_pairs")
        got = {s: force_test(s, [tuple(p) for p in table.get(s, [])]) for s in ("bond_local_force", "dump_rebuild")}
        paths["force_source"] = next((s for s in ("bond_local_force", "dump_rebuild") if got[s] == "pass"), "N/A")
        note = " · ".join(f"{s} = {got[s]}" for s in got)
        return (NA if paths["force_source"] == "N/A" else MET), note + " → " + paths["force_source"]

    def once():
        if number(r, "store_local", "ranks") < 2 or not flag(r, "store_local", "crosses_rank_boundary"):
            return NA, "프로세서가 하나라 경계가 없다"
        n_broken, n_lines = number(r, "store_local", "n_broken"), number(r, "store_local", "n_lines")
        return (MET if n_broken > 0 and n_lines == n_broken else NOT_MET), f"끊긴 결합 {n_broken} · 적힌 줄 {n_lines}"

    out = [
        guard("both_in_build", 581, "둘 다 있다", both),
        guard("T1_T8", 581, "T1–T8 을 모두 통과", t18, counts=r.get("twosphere_T1_T8") is not None or not (isinstance(r.get("build"), dict) and r["build"].get("is_pin_binary") is True)),
        guard("eta_path", 581, "η_n 을 넣는 길이 없으면 기술 실패로 중지", eta),
        guard("active_contact_flag", 581, "활성 접촉 판별 출력을 못 찾으면 기술 실패로 중지", active),
        guard("S3_reference_dump", 581, "기준 덤프 · 유지 끝 덤프를 못 쓰면 기술 실패로 중지", lambda: dump("S3_reference_dump")),
        guard("hold_end_dump", 581, "기준 덤프 · 유지 끝 덤프를 못 쓰면 기술 실패로 중지", lambda: dump("hold_end_dump")),
        guard("contact_area_path", 581, "a_c 출력 길이 없으면 주 팔을 시작하지 않는다", area),
        guard("overlap_path", 581, "캡 전 겹침 출력 길이 없으면 F0-3 의 겹침 판정 = N/A", overlap, counts=False),
        guard("force_source", 581, "직접 경로가 걸리면 재구성으로, 둘 다 걸리면 F_n,f = N/A", force, counts=False),
        guard("store_local_once", 581, "프로세서 경계를 건너는 결합의 파단을 한 번 적는지도 본다", once, counts=False),
        guard("event_energy", 581, "사건량을 못 남기면 G_GB · G_eff = N/A",
              lambda: (MET, "") if flag(r, "event_energy_recordable") else (NA, "G_GB · G_eff = N/A"), counts=False),
        guard("damping_work", 581, "감쇠 일 출력이 없으면 ζ_damp = 0 보조 런",
              lambda: (MET, "") if flag(r, "damping_work_output") else (NA, "감쇠 런의 G_eff = N/A · ζ_damp = 0 보조 런에서만"), counts=False),
    ]
    return out, [], paths


# ───────────────────────── F0-2 ─────────────────────────

def _two_sphere(run, tag: str) -> Tuple[List[Criterion], List[str]]:
    flags: List[str] = []

    def finite():
        n_nonfinite = number(run, "n_nonfinite")
        if n_nonfinite != 0:
            return STOP, f"유한하지 않은 기록 {n_nonfinite}"
        return MET, ""

    def steeper():
        if number(run, "n_load_50") < MIN_POINTS or number(run, "n_unload_50") < MIN_POINTS:
            return NA, "창 안 기록 4 점 미만"
        load, unload = number(run, "slope_load_50_nN_per_um"), number(run, "slope_unload_50_nN_per_um")
        first = unload > load
        if number(run, "n_load_70") >= MIN_POINTS and number(run, "n_unload_70") >= MIN_POINTS:
            if (number(run, "slope_unload_70_nN_per_um") > number(run, "slope_load_70_nN_per_um")) != first:
                flags.append("slope_windows_disagree")
        return (MET if first else NOT_MET), f"제하 {float(unload):.6g} · 가압 {float(load):.6g} nN/µm"

    def residual():
        x = number(run, "residual_overlap_um")
        ok = x > Fraction(0)  # residual
        return (MET if ok else NOT_MET), f"{float(x):.6g} µm"

    def dissipation():
        D = number(run, "D_fJ")
        return (MET if D >= 0 else NOT_MET), f"{float(D):.6g} fJ"

    def hertz():
        if number(run, "n_elastic_rows") < 1:
            raise Missing("탄성 구간 기록이 없다")
        e = number(run, "hertz_rel_err_max")
        return (MET if e <= Fraction(1, 100) else NOT_MET), f"{float(e):.3e}"

    def yielded():
        if run.get("delta_Y_side_um", "") is None:
            return NOT_MET, "항복을 못 봤다"
        d = number(run, "delta_Y_side_um")
        return (MET if d > 0 else NOT_MET), f"한 쪽 {float(d):.6g} µm · 더 가까운 식 {run.get('delta_Y_closer_to')}"

    def bounded():
        D, W = number(run, "D_fJ"), number(run, "W_load_fJ")
        return (MET if 0 <= D <= W else NOT_MET), f"D {float(D):.6g} · W_load {float(W):.6g} fJ"

    return [
        guard(f"finite[{tag}]", 582, "힘 유한", finite),
        guard(f"unload_steeper[{tag}]", 582, "제하 가지가 더 가파름", steeper),
        guard(f"residual_overlap[{tag}]", 582, "남은 겹침 > 0", residual),
        guard(f"dissipation[{tag}]", 582, "소산 ≥ 0", dissipation),
        guard(f"hertz[{tag}]", 582, "탄성 구간 Hertz 상대오차 ≤ 1 %", hertz),
        guard(f"delta_Y[{tag}]", 582, "항복 변위 δ_Y 실측 기록", yielded),
        guard(f"dissipation_bounded[{tag}]", 582, "제하 소산 0 ≤ D ≤ W_load", bounded),
    ], flags


def judge_f02(r) -> Tuple[List[Criterion], List[str], Dict[str, str]]:
    runs = r.get("runs")
    if not isinstance(runs, list) or not all(isinstance(x, dict) for x in runs):
        raise Missing("없음: runs")
    if len(runs) != 2:
        raise Missing(f"η_n 두 값으로 한 번씩이어야 한다 (런 {len(runs)})")
    if number(runs[0], "eta_pg_per_us") == number(runs[1], "eta_pg_per_us"):
        raise Missing("두 런의 η_n 이 같다")
    out: List[Criterion] = []
    flags: List[str] = []
    words = []
    for run in runs:
        crit, fl = _two_sphere(run, f"eta={float(number(run, 'eta_pg_per_us')):g}")
        out += crit
        flags += fl
        words.append([c.state for c in crit])
    if words[0] != words[1]:
        flags.append("eta_verdicts_differ")                    # L582 — 결과가 다르면 표지 + 1저자
    return out, flags, {}


# ───────────────────────── F0-3 · F0-4 ─────────────────────────

def _bed(r) -> List[Criterion]:
    def finite():
        n_nonfinite = number(r, "n_nonfinite")
        if n_nonfinite != 0:
            return STOP, f"유한하지 않은 기록 {n_nonfinite}"
        return MET, ""

    def reach():
        return (MET, "") if flag(r, "reached") else (NOT_MET, "목표압 ± 1 % 에 든 기록이 없다")

    def in_band():
        P = number(r, "P_fab_MPa")
        low, high = number(r, "hold", "P_min_MPa"), number(r, "hold", "P_max_MPa")
        n_records, n_expected = number(r, "hold", "n_records"), number(r, "hold", "n_expected")
        ok = n_records == n_expected and low >= P * (1 - BAND)
        ok = ok and high <= P * (1 + BAND)  # hold
        return (MET if ok else NOT_MET), f"기록 {n_records}/{n_expected} · {float(low):.6g}–{float(high):.6g} MPa"

    def quiet():
        k = number(r, "hold", "KE_over_W_last")
        return (MET if k <= KE_LIMIT else NOT_MET), f"{float(k):.3e}"

    def no_rise():
        P, low, high = number(r, "P_fab_MPa"), number(r, "hold", "P_min_MPa"), number(r, "hold", "P_max_MPa")
        ok = high <= P * (1 + BAND)  # rise
        return (MET if ok else NOT_MET), f"가장 높은 기록 {float(high):.6g} · 가장 낮은 기록 {float(low):.6g} MPa"

    def unloaded():
        ok = flag(r, "unload_finished") and number(r, "S2_settled_steps") >= SETTLE_STEPS
        return (MET if ok else NOT_MET), ""

    def overlap():
        if isinstance(r.get("overlap"), dict) and r["overlap"].get("path") == "none":
            return NA, "출력 길이 없다 → 1저자"
        x = number(r, "overlap", "max_side_over_R")
        return (MET if x <= OVERLAP_LIMIT else NOT_MET), f"{float(x):.4f}"

    return [
        guard("finite", 583, "비유한 값 0", finite),
        guard("reach", 583, "400 MPa 도달 (± 1 %)", reach),
        guard("hold_in_band", 656, "유지 창 (2 × 10⁴ 걸음) 의 모든 기록이 P_fab ± 1 % 안", in_band),
        guard("hold_quiet", 656, "KE/W_comp ≤ 10⁻⁴ = 창 마지막 기록", quiet),
        guard("no_pressure_rise", 583, "유지 중 압력 상승 = S1 유지 창의 어느 기록이든 1.01 P_fab 초과", no_rise),
        guard("unload_to_the_end", 583, "제하 끝까지 (§4-1 S2 정착)", unloaded),
        guard("overlap", 583, "모든 접촉의 각 쪽 캡 전 δ^max_geo/R ≤ 0.95", overlap),
    ]


def judge_f03(r) -> Tuple[List[Criterion], List[str], Dict[str, str]]:
    return _bed(r), [], {}


def judge_f04(r) -> Tuple[List[Criterion], List[str], Dict[str, str]]:
    """세 침대 (10 · 100 · 400 MPa).  밀도 창을 벗어나도 입력을 고치지 않는다 — 표지와 1저자."""
    out: List[Criterion] = []
    flags: List[str] = []
    for bed in _beds(r):
        P = int(number(bed, "P_fab_MPa"))

        def window():
            lo, hi = (exact(x) for x in PHI_WINDOW[P])
            phi = number(bed, "phi_after_unload")
            if lo <= phi <= hi:
                return MET, f"φ {float(phi):.4f}"
            flags.append(f"density_proxy_mismatch[P={P}]")
            return NOT_MET, f"φ {float(phi):.4f} · 창 [{float(lo):.2f}, {float(hi):.2f}] → '밀도 대리 불일치' 표지 → 1저자"
        crit = _bed(bed) + [guard("density_window", 572, "10 / 100 / 400 MPa → φ [0.60, 0.78] · [0.68, 0.86] · [0.78, 0.96]", window)]
        out += [c._replace(name=f"{c.name}[P={P}]") for c in crit]
    return out, flags, {}


ENERGY_TOL = Fraction(1, 1000)                                 # L586
DIVISORS = (200, 400)                                          # L586 T_b,min/200 · 예비 /400


def _beds(r) -> List[dict]:
    beds = r.get("beds")
    if not isinstance(beds, list) or sorted(int(number(b, "P_fab_MPa")) for b in beds) != sorted(PHI_WINDOW):
        raise Missing("침대가 10 · 100 · 400 MPa 하나씩이어야 한다")
    return beds


def judge_f05(r) -> Tuple[List[Criterion], List[str], Dict[str, str]]:
    out: List[Criterion] = []
    for bed in _beds(r):
        P = int(number(bed, "P_fab_MPa"))

        def same_bits():
            moved, grown = number(bed, "n_position_bits_differ"), number(bed, "n_radius_bits_differ")
            ok = number(bed, "n_atoms") > 0 and moved == 0 and grown == 0
            return (MET if ok else STOP), f"다른 위치 {moved} · 다른 반지름 {grown}"

        def same_pairs():
            n_bonds = number(bed, "n_bonds")
            return (MET if n_bonds > 0 and flag(bed, "pairs_equal") else STOP), f"결합 {n_bonds}"

        def same_texts():
            texts = number(bed, "n_a_text_differ")
            return (MET if texts == 0 else STOP), ""
        out += [guard(f"bits[P={P}]", 585, "ID 별 위치 · 반지름이 비트 같음", same_bits),
                guard(f"pairs[P={P}]", 585, "정렬한 무순서 쌍 집합이 같음", same_pairs),
                guard(f"radius_texts[P={P}]", 585, "참고 모듈 출력과 글자까지 같은지 대조", same_texts)]
    return out, [], {}


def judge_f06(r) -> Tuple[List[Criterion], List[str], Dict[str, str]]:
    """에너지 요동 ≤ 10⁻³ 인 dt — /200 부터 · 못 넘으면 /400 · 둘 다 못 넘으면 그 망은 중지."""
    out: List[Criterion] = []
    paths: Dict[str, str] = {}
    for bed in _beds(r):
        P = int(number(bed, "P_fab_MPa"))

        def energy():
            trials = bed.get("trials")
            if not isinstance(trials, list) or not trials:
                raise Missing("없음: trials")
            for k, t in enumerate(trials):
                if k >= len(DIVISORS) or number(t, "div") != DIVISORS[k]:
                    raise Missing("나눈 수의 차례가 등록과 다르다")
                e = number(t, "fluct")
                if e <= ENERGY_TOL:
                    paths[f"dt_div[P={P}]"] = str(DIVISORS[k])
                    return MET, f"T_b,min/{DIVISORS[k]} · 요동 {float(e):.2e}"
            if len(trials) < len(DIVISORS):
                raise Missing("예비 /400 을 돌리지 않았다")
            return NOT_MET, "/400 까지 못 넘었다 → 그 망은 중지"
        out.append(guard(f"energy[P={P}]", 586, "요동 ≤ 10⁻³ 인 dt", energy))
    return out, [], paths


def judge_f07(r) -> Tuple[List[Criterion], List[str], Dict[str, str]]:
    """통과 선이 없다 — 끝까지 돌았는지만 보고, 정착하지 못한 유지는 표지로 단다 (2.5 가 미정착이면 3.0 도 N/A · L202)."""
    out: List[Criterion] = []
    flags: List[str] = []
    for bed in _beds(r):
        P = int(number(bed, "P_fab_MPa"))

        def ran():
            if not flag(bed, "finished"):
                return STOP, "끝까지 돌지 못했다"
            holds = bed.get("holds")
            if not isinstance(holds, dict) or len(holds) != 2 or not all(isinstance(h.get("missed"), list) for h in holds.values()):
                raise Missing("유지 둘의 정착 기록이 없다")
            words, prior = [], False
            for p in sorted(holds, key=float):
                missed = list(holds[p]["missed"])
                if prior:
                    missed.insert(0, "prior_hold_unsettled")
                if missed:
                    flags.append(f"S4_hold_NA[P={P} · {p} MPa]")
                    prior = True
                words.append(f"{p} MPa: " + ("N/A " + " ".join(missed) if missed else "정착"))
            return MET, " · ".join(words)
        out.append(guard(f"ran[P={P}]", 587, "기술 시험 — 통과 · 실패 선이 없다", ran))
    return out, flags, {}


ITEMS = {"f01": judge_f01, "f02": judge_f02, "f03": judge_f03, "f04": judge_f04, "f05": judge_f05, "f06": judge_f06, "f07": judge_f07}


def judge(item: str, r) -> dict:
    """읽은 값 하나 → {state, criteria, flags, paths}.  항목 이름이 다르거나 읽을 수 없으면 기술 중지다."""
    if item not in ITEMS:
        raise ValueError(f"판정할 줄 모르는 항목 {item!r}")
    try:
        if not isinstance(r, dict) or r.get("item") != item:
            raise Missing("항목 이름이 없거나 다르다")
        criteria, flags, paths = ITEMS[item](r)
        state = overall(criteria)
    except Missing as exc:
        return {"item": item, "state": STOP, "reason": str(exc), "criteria": [], "flags": [], "paths": {}}
    return {"item": item, "state": state, "criteria": [c._asdict() for c in criteria], "flags": sorted(set(flags)), "paths": paths}


def lines(verdict: dict) -> List[str]:
    """사람이 읽는 줄."""
    out = [f"{verdict['item']}: {WORDS[verdict['state']]}" + (f" — {verdict['reason']}" if verdict.get("reason") else "")]
    for c in verdict["criteria"]:
        out.append(f"  {WORDS[c['state']]:<5} {c['name']} (등록 L{c['line']} '{c['quote']}')" + (f" · {c['note']}" if c["note"] else ""))
    if verdict["paths"]:
        out.append("  길: " + " · ".join(f"{k} = {v}" for k, v in sorted(verdict["paths"].items())))
    if verdict["flags"]:
        out.append("  표지 (→ 1저자): " + " · ".join(verdict["flags"]))
    return out


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    if len(argv) != 1:
        print(__doc__)
        return 2
    r = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    verdict = judge(str(r.get("item")) if isinstance(r, dict) and r.get("item") in ITEMS else "f01", r)
    print("\n".join(lines(verdict)))
    return {MET: 0, NOT_MET: 1, NA: 1, STOP: 3}[verdict["state"]]


if __name__ == "__main__":
    sys.exit(main())
