#!/usr/bin/env python3
"""i3_zn_paa3rr_m 에서 두 점수가 DFT 최저를 얼마나 놓치나 — 셈은 앞 기록의 judge.py 를 그대로 쓴다.  python3 check.py"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "zn_start_score_iodine_2026_12_30"))
import judge  # noqa: E402

R = list(csv.DictReader(open(os.path.join(HERE, "scores.csv"), encoding="utf-8")))
m = judge.missed([(float(r["dft_eV"]), int(r["rank_cpcmx"]), int(r["rank_alpb"])) for r in R])
worse = m["나"] - m["가"]
print(f"본 구조 {len(R)} · 놓치는 폭 가 {m['가']:.3f} · 나 {m['나']:.3f} eV → " + ("⛔ '나' 가 0.03 eV 넘게 더 놓친다 — 세트를 짓기 전에 멈추고 묻는다" if worse > judge.SAME else "'나' 를 그대로 쓴다"))
