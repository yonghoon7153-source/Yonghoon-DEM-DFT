#!/usr/bin/env python3
"""i2_zn_paa3rr_m 에서 두 점수가 DFT 최저를 얼마나 놓치나 — 셈은 앞 기록의 judge.py 를 그대로 쓴다.  python3 check.py"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "zn_start_score_iodine_2026_12_30"))
import judge  # noqa: E402

R = list(csv.DictReader(open(os.path.join(HERE, "scores.csv"), encoding="utf-8")))
m = judge.missed([(float(r["dft_eV"]), int(r["rank_cpcmx"]), int(r["rank_alpb"])) for r in R])
pick = "나" if abs(m["가"] - m["나"]) <= judge.SAME else min(m, key=m.get)          # 덜 놓치는 점수 · 0.03 eV 안에서 같으면 '나'
print(f"본 구조 {len(R)} · 놓치는 폭 가 {m['가']:.3f} · 나 {m['나']:.3f} eV → '{pick}' 를 쓴다" + (" · 값 옆에 '더 낮은 꼴이 남아 있을 수 있다' 를 적는다" if m[pick] > judge.WARN else ""))
