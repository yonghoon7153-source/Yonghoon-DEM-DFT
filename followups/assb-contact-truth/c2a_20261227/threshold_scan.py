"""미리 정한 문턱을 옮기면 선 문장이 얼마나 바뀌나 `[사후 · 판정 아님]` — 배제 실현 수의 문턱 (판정은 18 / 20) · 칸 수의 문턱 (판정은 44 / 48) · Δχ² 문턱 (판정은 3.84) 을 하나씩 바꿔 센다. 실현별 배열만 쓴다. 진단 전용 · 인용 금지.
사용: python -B threshold_scan.py --out <묶음 폴더> --tables <표 폴더>"""
import argparse
import json
from pathlib import Path

import numpy as np

import recount_c2a3 as R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--tables", required=True)
    a = ap.parse_args()
    K, A, T = (np.empty((4, 12, 5, 4, 2, 3, 20)) for _ in range(3))
    for c in range(4):
        for p in range(12):
            for d in range(5):
                with np.load(R.fit_file(a.out, "prof", c, p, d)) as z:
                    K[c, p, d], A[c, p, d], T[c, p, d] = z["lam_K"], z["lam_A"], (z["touch_lo"] > 0) | (z["touch_hi"] > 0)

    def count(cut=3.84, need=18, cells=44):
        k, l = K > cut, A > cut
        good = np.stack([l[:, :, :, 0], (k & l)[:, :, :, 1], k[:, :, :, 2]], 3).sum(-1)                # 순수 j0 → 면적 가설 배제 · 반반 → 둘 다 · 순수 면적 → j0 가설 배제
        blind = T[:, :, :, :3].sum(-1) >= 2
        blind[..., 0] = False
        n = ((good >= need) & ~blind).reshape(48, 5, 3, 2, 3).sum(0)
        return int(((n[:, 0] >= cells) & (n[:, 2] >= cells)).sum()), int((n[:, 1] >= cells).sum())
    assert R.TN[:3] == ["s0", "s0.5", "s1"]
    rows = [{"바꾼 것": "없음 (판정)", "순수": count()[0], "반반": count()[1]}]
    for need in (10, 15, 19, 20):
        x = count(need=need)
        rows.append({"바꾼 것": f"배제 실현 {need} / 20", "순수": x[0], "반반": x[1]})
    for cells in (36, 40, 48):
        x = count(cells=cells)
        rows.append({"바꾼 것": f"칸 {cells} / 48", "순수": x[0], "반반": x[1]})
    for cut in (2.71, 6.63, 10.83):
        x = count(cut=cut)
        rows.append({"바꾼 것": f"Δχ² 문턱 {cut}", "순수": x[0], "반반": x[1]})
    for r in rows:
        print(r)
    (Path(a.tables) / "threshold_scan.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
