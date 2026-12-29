#!/usr/bin/env python3
"""I₂ 종의 시작 구조를 줄 세울 점수를 고른다 — 6 단계 등록 (`db/properties/zn_step6_iodine_prereg_2026_12_28.json`) 의 '추가_기록_2026_12_29_I2_종의_점수를_고르는_법' 그대로.

  python3 judge.py scores.csv
  python3 judge.py --selftest

'가' = 물의 몫이 CPCM-X 인 점수 (rank_cpcmx) · '나' = ALPB 인 점수 (rank_alpb).
못 하는 것: 두 점수의 낮은 넷 밖에 더 낮은 꼴이 있는지는 모른다 (본 구조 안에서만 견준다). i2_cell 과 i2_zn_paa3rr_m 은 보지 않았다.
"""
import csv
import sys

SPECIES = ("i2_paa3rr_m", "i2_paa3rr_h", "i2_pvdf")
TOP, SAME, WARN = 4, 0.03, 0.05                    # 점수로 낮은 넷 · 같다고 보는 폭 · 값 옆에 적는 폭 (eV)


def missed(rows):
    """{'가': eV, '나': eV} — 점수로 낮은 넷의 DFT 최저가 본 것 전체의 최저를 얼마나 놓치나. rows = (DFT eV, 가의 등수, 나의 등수)."""
    for k in (1, 2):
        if sum(r[k] <= TOP for r in rows) != TOP:
            raise SystemExit("⛔ 점수로 낮은 넷이 다 들어 있지 않다")
    low = min(r[0] for r in rows)
    return {n: min(r[0] for r in rows if r[k] <= TOP) - low for n, k in (("가", 1), ("나", 2))}


def choose(M):
    """종마다의 놓치는 폭 → (고른 점수, 큰 폭 둘, 값 옆에 적을 종)."""
    big = {k: max(m[k] for m in M.values()) for k in "가나"}
    pick = "가" if big["가"] - big["나"] <= SAME else "나"
    return pick, big, [n for n, m in M.items() if m[pick] > WARN]


def main():
    R = list(csv.DictReader(open(sys.argv[1], encoding="utf-8"))); M = {}
    for n in SPECIES:
        rows = [(float(r["dft_eV"]), int(r["rank_cpcmx"]), int(r["rank_alpb"])) for r in R if r["species"] == n]; M[n] = missed(rows)
        print(f"{n}: 본 구조 {len(rows)} · 놓치는 폭 가 {M[n]['가']:.3f} · 나 {M[n]['나']:.3f} eV")
    pick, big, warn = choose(M)
    print(f"가장 큰 놓치는 폭: 가 {big['가']:.3f} · 나 {big['나']:.3f} eV → '{pick}' 를 쓴다" + (f" · 값 옆에 '더 낮은 꼴이 남아 있을 수 있다': {' '.join(warn)}" if warn else ""))
    return 0


def selftest():
    ok = bad = 0

    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m); ok, bad = ok + bool(c), bad + (not c)

    def stops(f):
        try:
            f()
        except SystemExit:
            return True
        return False
    P = ((1, 9), (2, 3), (3, 1), (4, 30), (8, 2), (9, 4)); D = lambda *e: [(x, *p) for x, p in zip(e, P)]
    m = missed(D(0.2, 0.1, 0.3, 0.4, 0.0, 0.5)); chk(abs(m["가"] - 0.1) < 1e-9 and abs(m["나"]) < 1e-9, "놓치는 폭: 그 점수의 낮은 넷 안에서만 최저를 찾는다")
    m = missed(D(0.0, 0.1, 0.3, 0.4, 0.2, 0.5)); chk(abs(m["가"]) < 1e-9 and abs(m["나"] - 0.1) < 1e-9, "놓치는 폭: 거꾸로도 같다")
    T = lambda *p: choose({n: {"가": a, "나": b} for n, (a, b) in zip(SPECIES, p)})
    chk(T((0.30, 0.0), (0.0, 0.0), (0.0, 0.05))[0] == "나" and T((0.0, 0.30), (0.0, 0.0), (0.0, 0.0))[0] == "가", "고르기: 가장 큰 폭이 작은 쪽")
    chk(T((0.10, 0.08), (0, 0), (0, 0))[0] == "가" and T((0.10, 0.06), (0, 0), (0, 0))[0] == "나", "고르기: 0.03 eV 안이면 '가' 그대로")
    chk(T((0.0, 0.1), (0.06, 0.2), (0.05, 0.0))[2] == ["i2_paa3rr_h"], "값 옆에 적기: 고른 점수로 0.05 eV 넘게 놓친 종만")
    chk(stops(lambda: missed(D(0, 0, 0, 0, 0))) and stops(lambda: missed(D(0, 0, 0, 0, 0, 0)[1:])), "⛔음성: 낮은 넷 가운데 하나라도 빠지면 읽지 않는다")
    print(f"  judge selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main())
