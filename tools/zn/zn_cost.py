#!/usr/bin/env python3
"""zn_cost.py — 끝난 ORCA 잡의 벽시계로 Zn 2–6 단계에 걸릴 시간을 어림한다 (시간 · 크기 · 바퀴 수만 읽는다 · 에너지는 읽지도 찍지도 않는다).

  python3 tools/zn/zn_cost.py db/raw/zn_binder_cluster_2026_12_23/hit2_*     # 잰 것 → 잡 하나의 시간 → 계획마다 단계 합 → 기계를 나눠 쓸 때의 날짜
  python3 tools/zn/zn_cost.py --selftest

셈: 이완 한 바퀴 = t0 (N/N0)^p · 진동 = f0 (N/N0)^q · 단일점 = 이완 두 바퀴. t0 · f0 · N0 는 잰 잡 (r2SCAN-3c · 물속) 가운데 가장 큰 것, N 은 def2-mTZVPP 함수 수.
    p · q · 바퀴 수는 짧음 · 가운데 · 긺 세 벌 (SETS) 로 놓는다.
    기계를 나눠 쓸 때: 종 하나는 한 자리에서 이어 돈다 (러너가 그렇다) → 긴 종부터 가장 먼저 끝낼 자리에 담는다. 앞 단계가 다 끝나야 다음 단계를 연다 (ORDER).

⛔ 이 도구가 못 하는 것
  · 큰 잡의 시간을 안다고 하지 않는다 — 잰 크기는 200–304 함수뿐이고 2 단계부터는 350–900 함수다 (바깥 어림 · 폭이 네 배쯤).
  · 실패 · 다시 돌리기 · 훑기 폭이 넓어 시작 수를 두 배로 늘리는 경우를 넣지 않는다.
  · 랭크 수가 다른 잡은 랭크에 반비례한다고 보고 맞춘다 (재지 않았다).
  · 기계의 빠르기 (POOLS) 는 어림이다 — ibb 는 원자 19 개짜리 하나로만 쟀다 (12-24 점검). 큐에서 기다리는 시간 · 사람이 줄을 붙이는 사이는 넣지 않는다.
"""
import argparse
import glob
import math
import os
import re
import sys
import tempfile

BF = {"C": 22, "O": 22, "F": 22, "H": 6, "I": 36, "Zn": 33, "S": 22}      # def2-mTZVPP 함수 수 — H₂O 34 · I₂ 72 · [Zn(H₂O)₆] 237 은 출력과 맞댔다 (S 는 어림)
W = BF["O"] + 2 * BF["H"]
SETS = {"짧음": (80, 1.7, 2.6), "가운데": (120, 2.0, 2.9), "긺": (200, 2.3, 3.2)}      # 이완 바퀴 · p · q
FREQ = ("Property integrals", "SCF Response", "Property calculations")
SP = 2.0                                                                            # 단일점 = 이완 바퀴 둘


# ── 잰 것 ───────────────────────────────────────────────────────────────────
def read_job(path):
    """→ {name, bf, cycles, ranks, cyc_s, freq_s} — 못 쓰는 잡은 까닭 (문자열)."""
    t = open(path, encoding="utf-8", errors="replace").read()
    name = os.path.basename(path)[:-4]
    if "_r2_smd" not in name:
        return "다른 방법 · 용매"
    if "ORCA TERMINATED NORMALLY" not in t:
        return "안 끝남"
    bf = re.search(r"Number of basis functions\s+\.+\s+(\d+)", t)
    rt = re.search(r"TOTAL RUN TIME: (\d+) days (\d+) hours (\d+) minutes (\d+) seconds", t)
    rk = re.search(r"running with (\d+) parallel MPI-processes", t)
    cyc = t.count("GEOMETRY OPTIMIZATION CYCLE")
    if not (bf and rt and rk and cyc):
        return "시간 · 크기 줄이 없음"
    part = {m.group(1).strip(): float(m.group(2)) for m in re.finditer(r"^([A-Z][A-Za-z ]+?)\s+\.\.\.\s+([\d.]+) sec \(=", t, re.M)}
    f = sum(part.get(k, 0.0) for k in FREQ)
    if f <= 0:
        return "진동이 없음"
    s = sum(int(x) * y for x, y in zip(rt.groups(), (86400, 3600, 60, 1)))
    return {"name": name, "bf": int(bf.group(1)), "cycles": cyc, "ranks": int(rk.group(1)), "cyc_s": (s - f) / cyc, "freq_s": f}


def measure(dirs):
    good, skip = [], []
    for d in dirs:
        for f in sorted(glob.glob(os.path.join(d, "*", "*.out"))):
            r = read_job(f)
            (good if isinstance(r, dict) else skip).append(r if isinstance(r, dict) else (os.path.basename(f)[:-4], r))
    return good, skip


def reference(good, ranks):
    """가장 큰 잡들의 평균 → (t0, f0, N0) · ranks 로 맞춘다."""
    if not good:
        raise ValueError("쓸 수 있는 잡이 없다 (r2SCAN-3c · 물속 · 끝난 이완 + 진동)")
    n0 = max(p["bf"] for p in good)
    big = [p for p in good if p["bf"] == n0]
    k = lambda p: p["ranks"] / ranks
    return sum(p["cyc_s"] * k(p) for p in big) / len(big), sum(p["freq_s"] * k(p) for p in big) / len(big), n0


# ── 종 (카드 2 절 · 4b 절) ────────────────────────────────────────────────────
def paa(n, minus=0):
    """C(3n+1) O(2n) H(4n+4−음전하 수)"""
    return (3 * n + 1) * BF["C"] + 2 * n * BF["O"] + (4 * n + 4 - minus) * BF["H"]


def zn(lig, w=5):
    return lig + BF["Zn"] + w * W


PVDF, CELL = 7 * BF["C"] + 10 * BF["H"] + 6 * BF["F"], 14 * BF["C"] + 26 * BF["H"] + 11 * BF["O"]
I2, I3, SO4 = 2 * BF["I"], 3 * BF["I"], BF["S"] + 4 * BF["O"]


def step2(ns, tact):
    return [v for n in ns for _ in range(1 if n == 1 else tact) for L in (paa(n), paa(n, 1)) for v in (L, zn(L), L + I3)]


def step3():
    two = paa(3, 2)
    return [paa(3), zn(paa(3)), paa(3, 1), zn(paa(3, 1))] + [two, zn(two, 4)] * 2 + [PVDF, zn(PVDF), CELL, zn(CELL)] + [paa(1, 1) + 2 * W, SO4, zn(SO4)]


def step4():
    a = paa(1, 1)
    bare, with_a = [zn(0, w) for w in range(5, 0, -1)], [zn(a, w) for w in range(5, -1, -1)]
    return bare + with_a + [zn(0, 6)] * 5 + [zn(a, 5)] * 5                      # 뒤 열 = 곁 계산 4 (뗀 물을 둘째 껍질에)


def step6():
    frag = [PVDF, PVDF, paa(3), paa(3, 1), zn(paa(3, 1)), CELL]
    return [f + x for f in frag for x in (I2, I3)] + [2 * paa(3) + I3]


def hours(bf, ref, s, relax=1, freq=1, sp=0):
    t0, f0, n0 = ref
    cyc, p, q = SETS[s]
    r = bf / n0
    return ((relax * cyc + sp * SP) * t0 * r ** p + freq * f0 * r ** q) / 3600


FULL = dict(relax=8, freq=8, sp=0)
CHECK = dict(relax=12, freq=10, sp=48)    # 확인: 카드대로 (xTB 순위로 묶음마다 넷) + 줄인 규칙이 고른 것 (겹치지 않는 몫 = 넷 · 진동 둘로 어림)
CUT2, CUT4 = dict(relax=4, freq=2, sp=48), dict(relax=8, freq=4, sp=48)      # 묶음마다 스물넷을 단일점으로 세운 뒤 묶음마다 둘 (적어도) · 넷 (많아야) 만 이완


def cut_plan(cut):
    more = [zn(paa(3, 1)), paa(3, 1)]         # n 3 의 둘도 확인에 넣는다: 주 숫자의 종 [Zn(H₂O)₅ · –COO⁻ 토막]⁺ · 맨 –COO⁻ 토막 (xTB 가 가장 못 믿을 종)
    rest = step2((2, 3), 1)
    for b in more:
        rest.remove(b)
    return [("2 확인 (n 1 여섯 + n 3 둘)", step2((1,), 1) + more, CHECK), ("2 사슬 길이 (n 2 · 3 의 나머지)", rest, cut), ("3 교환", step3(), cut),
            ("4 탈용매화", step4(), cut), ("6 요오드종", step6(), cut)]


PLANS = {
    "카드대로": [("2 사슬 길이 (n 1–4 · 배열 둘)", step2((1, 2, 3, 4), 2), FULL), ("3 교환", step3(), FULL), ("4 탈용매화", step4(), FULL), ("6 요오드종", step6(), FULL)],
    "줄인 깔때기 · 묶음마다 둘 이완": cut_plan(CUT2),
    "줄인 깔때기 · 묶음마다 넷 이완": cut_plan(CUT4),
}
EXTRA = [("n 4 를 더하면 (둘 · 넷 이완)", step2((4,), 1), c) for c in (CUT2, CUT4)]


# ── 기계를 나눠 쓰면 ─────────────────────────────────────────────────────────
# 빠르기 = hit2 의 8 랭크 한 잡에 견준 것. gabia = 같은 CPU (그래픽 카드 사슬과 코어를 나눈다) · kgy = 4 랭크 남짓 × 랭크마다 1.4–1.8 배 (12-23 시험 운전) ·
# ibb = CPU 칸 60 가운데 40 (DEM 몫 20 을 남긴다) → 10 랭크 (칸 스물) 두 자리. 12-24 점검: Zn(H2O)6 이 10 랭크로 10.0 분 · hit2 7 랭크로 11.0 분 → 한 자리가 hit2 8 랭크 한 잡과 거의 같다 (0.96 → 1.0).
#   점검 전에는 한 자리를 1.25 로 놓았다 (코어 하나가 hit2 와 같다고 본 것) — 재 보니 코어마다 0.76 배였다.
OWN = [1.0, 0.9, 0.8]
POOLS = [("hit2 만", OWN[:1]), ("hit2 · gabia · kgy", OWN), ("여기에 ibb CPU 40", OWN + [1.0] * 2)]
ORDER = (("2 확인",), ("2 사슬", "4 "), ("3 ", "6 "))        # 4 단계는 n 1 토막만 써서 사슬 길이를 기다리지 않는다


def pack(work, slots):
    """→ 마지막 자리가 비는 시각 (시간). 긴 종부터, 가장 먼저 끝낼 자리에."""
    t = [0.0] * len(slots)
    for h in sorted(work, reverse=True):
        i = min(range(len(slots)), key=lambda k: t[k] + h / slots[k])
        t[i] += h / slots[i]
    return max(t)


def pool_days(rows, ref, slots, s):
    return sum(pack([hours(b, ref, s, **kw) for lab, sp, kw in rows if lab.startswith(heads) for b in sp], slots) for heads in ORDER) / 24


def plan_hours(rows, ref):
    return [(lab, len(sp), {s: sum(hours(b, ref, s, **kw) for b in sp) for s in SETS}) for lab, sp, kw in rows]


def report(dirs, ranks):
    good, skip = measure(dirs)
    ref = reference(good, ranks)
    print("잰 것 (r2SCAN-3c · 물속):")
    for p in good:
        print(f"  {p['name']:26s} 함수 {p['bf']:4d} · {p['ranks']} 랭크 · 이완 {p['cycles']:3d} 바퀴 · 한 바퀴 {p['cyc_s']:5.1f} s · 진동 {p['freq_s']:4.0f} s")
    why = {}
    for _, w in skip:
        why[w] = why.get(w, 0) + 1
    print("  뺀 잡: " + (" · ".join(f"{w} {c}" for w, c in sorted(why.items())) or "없음"))
    print(f"기준 ({ranks} 랭크로 맞춤): 함수 {ref[2]} · 한 바퀴 {ref[0]:.1f} s · 진동 {ref[1]:.0f} s")
    print("잡 하나 (이완 + 진동 · 시간):")
    for lab, b in [(f"[Zn(H₂O)₅ · PAA n {n}]", zn(paa(n, 1))) for n in (1, 2, 3, 4)] + [("PAA n 3 + I₃⁻", paa(3, 1) + I3), ("[Zn(H₂O)₅ · 셀룰로스]", zn(CELL))]:
        print(f"  {lab:24s} 함수 {b:4d}  " + " · ".join(f"{s} {hours(b, ref, s):5.1f}" for s in SETS))
    for name, rows in PLANS.items():
        print(f"{name}:")
        tot = dict.fromkeys(SETS, 0.0)
        for lab, n, h in plan_hours(rows, ref):
            for s in SETS:
                tot[s] += h[s]
            print(f"  {lab:34s} 종 {n:3d}  " + " · ".join(f"{s} {h[s]:6.0f} h" for s in SETS))
        print(f"  {'합 (한 번에 한 잡)':34s}        " + " · ".join(f"{s} {tot[s] / 24:5.1f} 일" for s in SETS))
        print("  이완 " + str(sum(kw["relax"] * len(sp) for _, sp, kw in rows)) + " 번 · 진동 " + str(sum(kw["freq"] * len(sp) for _, sp, kw in rows)) + " 번 · 단일점 " + str(sum(kw["sp"] * len(sp) for _, sp, kw in rows)) + " 번")
        for lab, slots in POOLS:
            print(f"    {lab:32s}        " + " · ".join(f"{s} {pool_days(rows, ref, slots, s):5.1f} 일" for s in SETS))
    for lab, n, h in plan_hours(EXTRA, ref):
        print(f"  {lab:34s} 종 {n:3d}  " + " · ".join(f"{s} {h[s]:6.0f} h" for s in SETS))
    return ref


# ── selftest ────────────────────────────────────────────────────────────────
def fake_out(bf=200, cyc=10, ranks=8, total=(0, 0, 20, 0), freq=(50.0, 30.0, 20.0), end=True):
    return (f"           *        Program running with {ranks} parallel MPI-processes     *\nNumber of basis functions                   ...  {bf:5d}\n"
            + "GEOMETRY OPTIMIZATION CYCLE\n" * cyc
            + "".join(f"{k:33s}...{v:13.3f} sec (= x min)  5 %\n" for k, v in zip(FREQ, freq))
            + "FINAL SINGLE POINT ENERGY   -12.345\n" + ("ORCA TERMINATED NORMALLY\n" if end else "")
            + "TOTAL RUN TIME: %d days %d hours %d minutes %d seconds 0 msec\n" % total)


def selftest():
    ok = bad = 0
    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m)
        ok, bad = ok + bool(c), bad + (not c)
    def put(root, name, **kw):
        d = os.path.join(root, name); os.makedirs(d)
        open(os.path.join(d, name + ".out"), "w").write(fake_out(**kw))
    chk((W, 2 * BF["I"], zn(0, 6), zn(0, 5)) == (34, 72, 237, 203), "함수 수가 ORCA 출력과 같다: H₂O 34 · I₂ 72 · [Zn(H₂O)₆] 237 · [Zn(H₂O)₅] 203")
    chk((paa(1), paa(3), paa(3, 1), zn(paa(3))) == (180, 448, 442, 651), "토막의 식: 이소부티르산 C₄H₈O₂ 180 · C₁₀H₁₆O₆ 448 · 음이온은 수소 하나 적다 · Zn 착물 651")
    chk((len(step2((1, 2, 3, 4), 2)), len(step2((1, 2, 3), 1)), len(step3()), len(step4()), len(step6())) == (42, 18, 15, 21, 13), "종 수: 2 단계 42 (줄이면 18) · 3 단계 15 · 4 단계 21 · 6 단계 13")
    with tempfile.TemporaryDirectory() as t:
        put(t, "a_r2_smd"); put(t, "b_r2_smd", bf=237, cyc=20, total=(1, 1, 0, 40), freq=(100.0, 60.0, 40.0)); put(t, "c_r2_smd", bf=500, end=False)
        put(t, "d_b3g_smd", bf=600); put(t, "e_r2_gas", bf=600); put(t, "f_r2_smd", bf=600, freq=(0.0, 0.0, 0.0)); put(t, "g_r2_smd", bf=600, cyc=0)
        good, skip = measure([t])
        chk([(p["name"], p["bf"], p["cycles"], p["cyc_s"], p["freq_s"]) for p in good] == [("a_r2_smd", 200, 10, 110.0, 100.0), ("b_r2_smd", 237, 20, 4492.0, 200.0)], "읽기: 한 바퀴 = (벽시계 − 진동) / 바퀴 수")
        chk(dict(skip) == {"c_r2_smd": "안 끝남", "d_b3g_smd": "다른 방법 · 용매", "e_r2_gas": "다른 방법 · 용매", "f_r2_smd": "진동이 없음", "g_r2_smd": "시간 · 크기 줄이 없음"}, "⛔음성: 안 끝난 잡 · 다른 방법 · 진동 없는 잡을 기준에서 뺀다")
        chk(reference(good, 8) == (4492.0, 200.0, 237) and reference(good, 16)[0] == 2246.0, "기준 = 가장 큰 잡 · 랭크 수로 맞춘다")
        chk(all("12.345" not in str(p) for p in good), "에너지를 읽지 않는다")
    try:
        reference([], 8); msg = ""
    except ValueError as e:
        msg = str(e)
    chk(msg.startswith("쓸 수 있는 잡이 없다"), "⛔음성: 잰 잡이 없으면 까닭을 말하고 거부")
    ref = (10.0, 200.0, 200)
    chk(abs(hours(200, ref, "가운데") - (120 * 10 + 200) / 3600) < 1e-12 and abs(hours(400, ref, "가운데", 2, 0, 3) - (240 + 6) * 10 * 4 / 3600) < 1e-12, "셈: 기준 크기에서는 잰 값 그대로 · 크기 두 배 = 네 배 (p 2) · 단일점 = 두 바퀴")
    h = {k: sum(x["가운데"] for _, _, x in plan_hours(v, ref)) for k, v in PLANS.items()}
    two, four = h["줄인 깔때기 · 묶음마다 둘 이완"], h["줄인 깔때기 · 묶음마다 넷 이완"]
    chk(two < h["카드대로"] / 2 and two < four < h["카드대로"] and all(x["짧음"] < x["가운데"] < x["긺"] for v in PLANS.values() for _, _, x in plan_hours(v, ref)), "둘씩이면 카드대로의 절반보다 짧고 · 둘 < 넷 < 카드대로 · 세 벌의 차례가 맞다")
    first = plan_hours(cut_plan(CUT2)[:1], ref)[0][2]["가운데"]
    chk(abs(first - sum(12 * hours(b, ref, "가운데", 1, 0) + 10 * hours(b, ref, "가운데", 0, 1) + hours(b, ref, "가운데", 0, 0, 48) for b in (180, 383, 288, 174, 377, 282, 645, 442))) < 1e-9
        and len(cut_plan(CUT2)[1][1]) == 10, "확인 = 사슬 1 의 여섯 종 + n 3 둘 (착물 · 맨 –COO⁻) · 이완 열둘 · 진동 열 · 단일점 마흔여덟 (나머지 열과 겹치지 않는다)")
    chk((pack([1, 1, 2], [1, 1]), pack([10], [1, 2]), pack([5, 1, 1], [1, 0.5]), pack([], [1, 1])) == (2, 5, 5, 0), "나눠 담기: 긴 것부터 · 먼저 끝낼 자리에 · 빠르기로 나눈다 · 할 것이 없으면 0")
    chk(all(abs(pool_days(v, ref, [1.0], s) * 24 - sum(x[s] for _, _, x in plan_hours(v, ref))) < 1e-9 for v in PLANS.values() for s in SETS), "자리 하나면 합과 같다 (단계를 빠뜨리거나 두 번 세지 않는다)")
    day = [[pool_days(v, ref, sl, "가운데") for _, sl in POOLS[:3]] for v in PLANS.values()]
    low = [sum(max(hours(b, ref, "가운데", **kw) for lab, sp, kw in v if lab.startswith(q) for b in sp) for q in ORDER if any(lab.startswith(q) for lab, _, _ in v)) / 24 for v in PLANS.values()]
    chk(all(x[0] > x[1] > x[2] >= l for x, l in zip(day, low)), "기계를 더할수록 짧다 · 그래도 단계마다 가장 긴 종보다 짧아지지 않는다")
    print(f"  selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("raw", nargs="*"); ap.add_argument("--ranks", type=int, default=8); ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.raw:
        ap.error("원자료 폴더를 준다 (db/raw/zn_binder_cluster_…/hit2_…)")
    try:
        report(a.raw, a.ranks)
    except ValueError as e:
        print(f"⛔ {e}"); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
