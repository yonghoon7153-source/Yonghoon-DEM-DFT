"""따로 짠 풀이 (verify_solver/) 의 값으로 판정기를 돌려, 우리 풀이로 낸 판정과 같은지 본다. 판정에는 쓰지 않는 확인이다. 진단 전용 · 인용 금지.
사용: cross_judge.py <c3c_rows.jsonl> <견줄 표 폴더> <임시 폴더> <그쪽 값 json …>"""
import csv
import json
import subprocess
import sys
from pathlib import Path

SWAP = ("xc", "xhold", "D2", "D10", "G", "Grem", "step_mV")
VERDICT = ("status", "readable", "rule1a", "r_P", "f_P", "r_star", "rung2", "rung3", "rung4")


def table(folder, name):
    return list(csv.DictReader(open(Path(folder) / name, encoding="utf-8")))


def main() -> int:
    rows, ours, tmp, own = sys.argv[1], sys.argv[2], Path(sys.argv[3]), {}
    for p in sys.argv[4:]:
        own.update(json.loads(Path(p).read_text(encoding="utf-8")))
    tmp.mkdir(parents=True, exist_ok=True)
    out, n = [], 0
    for r in map(json.loads, Path(rows).read_text(encoding="utf-8").splitlines()):
        if r["group"] != "안 누름":
            n, q = n + 1, own[r["id"]]
            r.update({k: q[k] for k in SWAP if r.get(k) is not None})
            assert None not in (r["xc"], r["D2"], r["D10"], r["G"]), r["id"]
        out.append(json.dumps(r, ensure_ascii=False))
    (tmp / "rows.jsonl").write_text("\n".join(out) + "\n", encoding="utf-8")
    subprocess.run([sys.executable, "-B", str(Path(__file__).resolve().parent / "c3c_judge_run.py"), str(tmp / "rows.jsonl"), str(tmp)], check=True, stdout=subprocess.DEVNULL)
    a, b = table(ours, "c3c_cells.csv"), table(tmp, "c3c_cells.csv")
    where = lambda x: tuple(x[k] for k in ("app", "soc", "noise", "t1", "t2"))
    assert len(own) == n and [where(x) for x in a] == [where(x) for x in b]
    bad = [(where(x), k, x[k], y[k]) for x, y in zip(a, b) for k in VERDICT if x[k] != y[k]]
    print(f"바꿔 넣은 truth {n} · 칸 {len(a)} (주 판독 {sum(x['t1'] == x['t2'] == '10' for x in a)}) × 열 {len(VERDICT)} · 다른 판정 {len(bad)}")
    for d in bad:
        print("  다름", d)
    print(f"푼 r* 의 가장 큰 차 {max(abs(float(x['r_star_solved']) - float(y['r_star_solved'])) for x, y in zip(a, b) if x['r_star_solved'] and y['r_star_solved']):.1e}")
    p, q = table(ours, "c3c_rates.csv"), table(tmp, "c3c_rates.csv")
    for name, group in (("모든 truth", None), ("느린 입자 (N2 · N3)", ("N2", "N3"))):
        d, i = max((abs(float(x["p_closed"]) - float(y["p_closed"])), f"{x['id']} {x['noise']} {x['t2']} h") for x, y in zip(p, q) if group is None or x["group"] in group)
        print(f"식으로 셈한 주장 확률의 가장 큰 차 — {name}: {d:.1e} ({i})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
