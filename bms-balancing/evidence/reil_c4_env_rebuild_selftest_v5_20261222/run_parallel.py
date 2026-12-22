"""자체 시험을 n 조각으로 나눠 함께 돌리고 합친다 (2026-12-22 · v5 · 원장 §198 AA5 — 시험 내용 · 판정 식은 selftest_runner.py 그대로).

  /usr/bin/python3.11 -I -B run_parallel.py --repo /home/user/Yonghoon-DEM-DFT [--parts 16 --jobs 6] [--status-out F]
  /usr/bin/python3.11 -I -B run_parallel.py --code-root <거울> [--parts 16 --jobs 6] [--status-out F]

- 조각 = `selftest_runner.py --shard k/n` 프로세스 하나 (시험 함수 단위 · 사례마다 자기 샌드박스라 서로 기대지 않는다). --repo 면 거울을 한 번만 만들어 모든 조각이
  같은 바이트를 본다. 한 번에 jobs 조각까지 함께 돈다 (끝나는 대로 다음 조각 — 오래 기다리는 사례가 한 조각에 몰리지 않게 잘게 나눈다).
- 합치기 = 조각의 판정 JSON 을 모아 (1) ID 가 두 조각에 겹치지 않음 · (2) 합집합 = 전체 사례 ID · (3) 조각 rc 를 확인한다. 하나라도 어긋나면 rc 1.
- 출력 = 조각의 출력을 차례로 (k 순서) 그대로 옮기고, 끝 줄에 전체 합계.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main() -> int:
    ap = argparse.ArgumentParser(description="자체 시험을 조각으로 나눠 함께 돌리고 합친다")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--repo", type=Path)
    src.add_argument("--code-root", type=Path)
    ap.add_argument("--parts", type=int, default=16)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--status-out", type=Path)
    a = ap.parse_args()
    S = _load("selftest_runner")
    S.L.assert_sp0_absent("시작")
    t0 = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="rebuild_parallel_") as tmp:
        tmp = Path(tmp)
        code = a.code_root
        if code is None:
            code = tmp / "code"
            S.L.make_mirror(a.repo, code)
        def one(k: int) -> int:
            with open(tmp / f"{k}.out", "wb") as out:
                return subprocess.run([sys.executable, "-I", "-B", str(HERE / "selftest_runner.py"), "--code-root", str(code), "--shard", f"{k}/{a.parts}",
                                       "--status-out", str(tmp / f"{k}.json")], stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL).returncode
        with ThreadPoolExecutor(max_workers=a.jobs) as ex:
            rcs = list(ex.map(one, range(a.parts)))
        ids, errors, bad = {}, [], []
        for k in range(a.parts):
            print(f"── 조각 {k}/{a.parts} (rc {rcs[k]}) ──")
            sys.stdout.write((tmp / f"{k}.out").read_text(encoding="utf-8", errors="replace"))
            try:
                d = json.loads((tmp / f"{k}.json").read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                bad.append(f"조각 {k} 의 판정 JSON 이 없다 ({type(exc).__name__})")
                continue
            twice = sorted(set(ids) & set(d["ids"]))
            if twice:
                bad.append(f"두 조각에 겹친 ID {twice}")
            ids.update(d["ids"])
            errors += d["errors"]
        want = S.all_ids()
        if set(want) != set(ids) or len(want) != len(set(want)):
            bad.append(f"전체 ID 와 다름: 빠짐 {sorted(set(want) - set(ids))} · 더함 {sorted(set(ids) - set(want))}")
        n = {s: sum(v == s for v in ids.values()) for s in ("PASS", "FAIL", "UNREACHED")}
        ok = not bad and not errors and n["PASS"] == len(want) and all(r == 0 for r in rcs)
        el = round(time.monotonic() - t0, 1)
        if a.status_out:
            a.status_out.write_text(json.dumps({"ids": {i: ids.get(i, "MISSING") for i in want}, "errors": errors, "counts": n, "parts": a.parts, "jobs": a.jobs,
                                                "part_rcs": rcs, "merge_problems": bad, "elapsed_s": el}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        for b in bad:
            print(f"ERROR 합치기 — {b}")
        print(f"합계 {n['PASS']} / {len(want)} PASS · FAIL {n['FAIL']} · UNREACHED {n['UNREACHED']} · 예외 {len(errors)} · 조각 {a.parts} · 함께 {a.jobs} (rc {rcs}) · {el} s")
    S.L.assert_sp0_absent("끝")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
