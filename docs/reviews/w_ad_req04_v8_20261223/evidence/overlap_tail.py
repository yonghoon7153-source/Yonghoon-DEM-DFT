#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""등록 크기의 400 MPa 침대에서 겹침 한계 (두 쪽 겹침 ÷ 반지름 ≤ 0.95 · 등록 L564) 를 넘는 쌍이 하나라도 나올 어림 — 작은 침대의 꼬리를 지수로 이은 것.  [추정]

    python3 overlap_tail.py <s1end_check.py 가 만든 침대 폴더 (…/bed)> …

구 200 개 침대는 쌍이 약 1,070 개고 등록 침대는 약 11,500 개다.  꼬리의 시작을 셋으로 바꿔 어림이 얼마나 흔들리는지도 보인다.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
import req04_f0_runner as R  # noqa: E402

LIMIT, PAIRS = 0.95, 11500


def sides(folder):
    atoms = {int(r[0]): tuple(map(float, r[1:5])) for r in (ln.split("\t") for ln in (folder / "S1_end_atoms.tsv").read_text().splitlines()[1:])}
    out = []
    for ln in (folder / "S1_end_contacts.tsv").read_text().splitlines()[1:]:
        i, j, dist, force, _ = ln.split("\t")
        if float(force) > 0.0:
            a, b = atoms[int(i)][3], atoms[int(j)][3]
            s = R.side_overlaps(max(0.0, a + b - float(dist)), a, b)
            out.append(max(s[0] / a, s[1] / b))
    return out


x = [q for f in sys.argv[1:] for q in sides(Path(f))]
print(f"침대 {len(sys.argv) - 1} · 쌍 {len(x)} · 가장 큰 겹침 {max(x):.3f}")
for start in (0.40, 0.45, 0.50):
    tail = [q - start for q in x if q > start]
    mean = sum(tail) / len(tail)
    above = PAIRS * len(tail) / len(x) * math.exp(-(LIMIT - start) / mean)
    print(f"  꼬리 {start:.2f} 부터 ({len(tail)} 쌍): 한 침대에 하나라도 {100 * (1 - math.exp(-above)):.0f} % · 아홉 침대에 하나라도 {100 * (1 - math.exp(-9 * above)):.0f} %")
