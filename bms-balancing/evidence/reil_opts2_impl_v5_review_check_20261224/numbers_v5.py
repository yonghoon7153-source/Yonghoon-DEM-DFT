"""두 회신과 원장 §231 이 적은 2026-12-08 의 수를 커밋된 기록에서 따로 센다 — 우리 모형도 검토자의 파일도 쓰지 않는다.

stderr 는 크기만 본다 (글을 읽지도 내지도 않는다). usage: python3 -I -B numbers_v5.py      (표준 라이브러리만 · 파일을 쓰지 않는다)"""
import bisect
import json
import os
from pathlib import Path

REPO = Path(os.environ.get("REPO") or Path(__file__).resolve().parents[3])
R = REPO / "bms-balancing/evidence/reil_c4a_20261208"


def load(name):
    return json.loads((R / name).read_text(encoding="utf-8"))


STORE, END, META, RULE = load("run/STORE_A.json"), load("run/END_RECORD.json"), load("07_phase_a.meta.json"), load("run/RULE_A.json")
WAVES = [json.loads(v) for v in (R / "run/SUPERVISOR_A.jsonl").read_text(encoding="utf-8").splitlines() if v.strip()]
LAST = json.loads((R / "07_phase_a.stdout.log").read_text(encoding="utf-8").splitlines()[-1])
rows = [r for rs in STORE["phase_a"].values() for r in rs]
back = [r for r in rows if r["termination"] != "solver_error"]

print(f"행 {len(rows):,} = 돌아온 행 {len(back):,} + solver_error {len(rows) - len(back):,} · 평가 {sum(r['n_eval'] for r in rows):,} · 경고 {sum(r['warnings_n_total'] for r in rows):,} · "
      f"모든 행에서 경고 = 16 × 평가 {all(r['warnings_n_total'] == 16 * r['n_eval'] for r in rows)}")
print(f"fun 과 value 가 다른 행 {sum(r['fun'] != r['value'] for r in back)} · nfev 가 [9, 9 + 2 × nit] 밖인 행 {sum(not 9 <= r['nfev'] <= 9 + 2 * r['nit'] for r in back)} · "
      f"라벨 오류 {sum('label_error' in r for r in rows)} · 유한하지 않은 값이 있던 행 {sum(r['n_nonfinite'] > 0 for r in rows)}")
print(f"멈춘 때에서 wave 가 돌아온 때까지 가장 긴 것 {max(w['t_return'] - w['t0'] - w['t_stop'] for w in WAVES):.6f} s · 마지막 메모리 표본에서 멈춘 때까지 가장 긴 것 {max(w['t_stop'] - w['samples']['rss'][-1]['t_after'] for w in WAVES):.6f} s")
gaps = []
for w in WAVES:
    first, last = w["task_ids"]
    for k in range(4):
        mine = sorted((r for r in rows if first <= r["task_id"] <= last and r["worker"] == k), key=lambda r: r["task_id"])
        gaps += [b["t_start_rel"] + w["t0"] - a["t_end"] for a, b in zip(mine, mine[1:])]
print(f"한 작업자의 이어진 두 작업 사이 {len(gaps):,} 곳 · 가장 긴 것 {max(gaps):.6f} s")
dl, snap, wait = END["deadlines"], LAST["record"]["final_snapshot"], META["child"]["wait_s"]
print(f"기록 쓰기 시작 {dl['t_rec0']:.6f} · 다 쓴 때 {snap:.6f} (쓰는 데 {snap - dl['t_rec0']:.6f} s · 마지막 wave 가 돌아온 뒤 {snap - WAVES[-1]['t_return']:.6f} s) · "
      f"launcher 가 기다린 끝 − 다 쓴 때 (기동과 종료) {wait - (snap - dl['t_a0']):.6f} s")
print("감시를 준비한 시간 (첫 표본의 끝 − 그 표본이 적은 공백) — 첫 두 wave 의 (메모리, 디스크): "
      + " · ".join(str(tuple(round(w["samples"][k][0]["t_after"] - w["samples"][k][0]["gap_since_valid"], 6) for k in ("rss", "disk"))) for w in WAVES[:2]))
size = (R / "07_phase_a.stderr.log").stat().st_size
print(f"stderr 파일의 크기 {size:,} B = {size // (len(back) + 11):,} × ({len(back):,} + 11) {size % (len(back) + 11) == 0} · 끝 기록의 크기 {END['stderr_bytes_at_end']['bytes']:,} B")
seen, disk = WAVES[0]["samples"]["rss"], WAVES[0]["samples"]["disk"]
ends = sorted([v for x in (*seen, *disk) for v in (x["t_before"], x["t_after"])] + [x[0] if isinstance(x, list) else x["now"] for x in RULE["waves"][0]["stop_rule"]["ticks"]])
waits = [(x["t_before"] - ends[max(bisect.bisect_left(ends, x["t_before"]) - 1, 0)], i) for i, x in enumerate(seen)]
print(f"첫 wave 의 바퀴 {len(seen):,} · 표본 앞의 기다림이 0.99 – 1.0 s 인 바퀴 {[(i, round(v, 6)) for v, i in waits if 0.99 <= v < 1.0]} · 가장 긴 기다림 {max(v for v, _ in waits):.6f} s")
points = {u: len({tuple(r["x"]) for r in rs if r["x"]}) for u, rs in STORE["phase_a"].items()}
print(f"행이 있는 unit {len(points)} · unit 하나에서 서로 다른 끝점의 수 {min(points.values())} – {max(points.values())}")
