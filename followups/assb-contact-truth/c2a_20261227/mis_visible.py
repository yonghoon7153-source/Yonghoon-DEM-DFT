"""모형이 틀렸을 때 적합이 그것을 알려 주는가 (사후 · 판정 아님 · 새 적합 0) — M2 · M1 의 적합 배열 (fit/mis) 에서.

칸마다 셋으로 나눈다. ① 안 맞음이 보임 = χ²_min 이 카이제곱 분포 (자유도 = 표본 수 − 맞춘 매개 수) 의 99 % 점을 넘은 실현이 20 가운데 18 이상 — 모형이 틀렸다고 알 수 있다.
② 안 보이는데 두 순수 가설을 다 배제 (20 가운데 18 이상) — '섞인 손실' 로 조용히 잘못 읽힌다. ③ 그 밖. 문턱 (99 % · 18 / 20) 은 여기서 정한 것이고 판정에 쓰지 않는다.
사용: python -B mis_visible.py --out <묶음 폴더> --tables <폴더>"""
import argparse, csv, os, sys
from pathlib import Path

import numpy as np
from scipy.stats import chi2

sys.path.insert(0, os.environ["C2A"])
import c2_knobs as K                                                                                  # noqa: E402
import c2a_fit as F                                                                                   # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--tables", required=True)
A = ap.parse_args()
rows = []
for t, tn in enumerate(("M2", "M1")):
    for d, dt in enumerate(K.DTS):
        n = F.sampling(dt, F.NT_PULSE, 1.0)[0].size
        for s, sg in enumerate(K.SIGS):
            for j, pn in enumerate(K.PANELS):
                cut, c = chi2.ppf(0.99, n - 2 - j), {"보임": 0, "안 보이고 둘 다 배제": 0, "안 보이고 순수 면적만 남음": 0, "안 보이고 순수 j0 만 남음": 0, "안 보이고 둘 다 남음": 0}
                sh_hat, big = [], []
                for sh, wa in K.GROUPS:
                    for p in range(12):
                        with np.load(F._paths(Path(A.out) / "fit", "mis", sh, wa, p, d)) as z:
                            x, k, a = z["chi2_min"][t, s, j], z["lam_K"][t, s, j] > F.CHI1, z["lam_A"][t, s, j] > F.CHI1
                            sh_hat.append(float(np.median(z["s_hat"][t, s, j]))); big.append(float(np.median(x)) / n)
                        assert x.size == 20
                        K_, A_ = k.sum() >= 18, a.sum() >= 18                                         # 순수 j₀ 배제 · 순수 면적 배제
                        c["보임" if (x > cut).sum() >= 18 else "안 보이고 둘 다 배제" if K_ and A_ else "안 보이고 순수 면적만 남음" if K_ else "안 보이고 순수 j0 만 남음" if A_ else "안 보이고 둘 다 남음"] += 1
                assert sum(c.values()) == 48
                rows.append({"arm": tn, "dt": dt, "sigma": sg, "panel": pn, "표본 수": n, "99 % 점 / N": cut / n, **c, "ŝ 최소": min(sh_hat), "ŝ 중앙": float(np.median(sh_hat)), "ŝ 최대": max(sh_hat), "chi2/N 최대": max(big)})
with (Path(A.tables) / "mis_visible.csv").open("w", encoding="utf-8", newline="") as h:
    w = csv.DictWriter(h, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
for r in rows:
    if r["dt"] in (1e-3, 1e-2) and r["panel"] == "N1":
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
print(f"mis_visible: {len(rows)} 줄")
