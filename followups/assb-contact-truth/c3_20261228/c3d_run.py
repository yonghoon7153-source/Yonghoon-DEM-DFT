"""C3d — 저장된 C1a 의 표를 '죽은 입자의 표면이 살아 있다면' 으로 옮겨 읽는다 (새 계산 0). 설계서 DESIGN_C3_v1.md §4-9. 진단 전용 · 인용 금지. 사용: c3d_run.py <c1 의 run6_tables> <요약 표 폴더>  rc 3 = 설계서의 표와 다름"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from c3b_run import dump  # noqa: E402

LOSS_K1, Z_NEED = 1 - 2 ** -0.25, 5.0                             # 가장 작은 손실 (k = 1 · 0.159)
# 설계서 §4-9 의 표: (읽는 시간 [s], 잡음 [V]) → (최소 z, z ≥ 5 칸) 옴 저항 안다 / 같이 맞춤 · C1 판정 '가른다' 칸 (손실 0.293)
PRED = {("0.0001", "0.0001"): (97.6, 48, 41.1, 48, 48, 48), ("0.0001", "0.001"): (9.8, 48, 4.1, 34, 48, 48), ("0.001", "0.0001"): (31.1, 48, 12.5, 48, 48, 48), ("0.001", "0.001"): (3.1, 40, 1.3, 28, 37, 30),
        ("0.01", "0.0001"): (9.8, 48, 2.5, 36, 6, 6), ("0.01", "0.001"): (0.98, 28, 0.25, 16, 4, 2)}


def main() -> int:
    src, tab = Path(sys.argv[1]), Path(sys.argv[2])
    read = lambda n: list(csv.DictReader(open(src / n, encoding="utf-8")))
    Z, V, out, bad = read("c1a_zmap.csv"), read("c1a_verdicts.csv"), [], []
    for (dt, sv), want in PRED.items():
        row, got = dict(dt_s=dt, sigma_V=sv), []
        for dr in ("none", "free"):
            z = [float(r["z"]) for r in Z if (r["dt_s"], r["sigma_V"], r["dR0"], r["k"]) == (dt, sv, dr, "1")]
            row |= {f"cells_{dr}": len(z), f"min_z_{dr}": min(z), f"n_z5_{dr}": sum(x >= Z_NEED for x in z), f"loss_at_z5_{dr}": LOSS_K1 * Z_NEED / min(z)}
            got += [min(z), sum(x >= Z_NEED for x in z)]
        for dr in ("none", "free"):
            v = [r["verdict"] for r in V if (r["dt_s"], r["sigma_V"], r["dR0"], r["k"]) == (dt, sv, dr, "2")]
            row |= {f"verdict_cells_{dr}": len(v), f"n_told_{dr}": sum(x == "가른다" for x in v)}
            got.append(sum(x == "가른다" for x in v))
        same = all(abs(g - w) <= (0.05 if w >= 1 else 0.005) + 1e-9 if isinstance(w, float) else g == w for g, w in zip(got, want))     # 설계서가 적은 자릿수까지
        out.append(dict(row, same_as_design=same))
        bad += [] if same else [(dt, sv)]
    dump(tab / "c3d_stored.csv", out)
    print(json.dumps({"rows": out, "different": bad}, ensure_ascii=False, indent=1))
    return 3 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
