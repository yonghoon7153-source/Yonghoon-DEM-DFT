"""고정하기 전의 연습 — M2 (수집) 와 M3 (RED) 를 그 명령 그대로, 출력만 이 개발 실행의 폴더에 두고 한 번 돌려 본다. 판정에 쓰지 않는다.
usage (저장소 뿌리에서): … run_stage.py dev venv evidence/reil_opts2_impl_20261223/m1/rehearse.py
본다: 수집한 이름이 EXPECTED_NODEIDS.txt 와 차례까지 같은가 · 허용표를 계수기가 받는가 · RED 가 RED_EXPECT.json 과 이름마다 같은가 (`tools/check_records.py` 의 `red_problems` 그대로)."""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMS = HERE.parents[2]
OUT = Path(os.environ["REIL_OPTS2_EVIDENCE"]).resolve().parent
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tool(name):
    sys.path.insert(0, str(HERE.parent / "tools"))
    spec = importlib.util.spec_from_file_location(name, HERE.parent / "tools" / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def call(argv, name, env, limit):
    t0 = time.monotonic()
    with open(OUT / f"{name}.txt", "xb") as f:
        rc = subprocess.run(argv, cwd=BMS, env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, timeout=limit).returncode
    print(name, "rc", rc, f"· {time.monotonic() - t0:.1f} s", flush=True)
    return rc


def main():
    S = tool("run_stage")
    C = tool("check_records")
    p = dict(S.production_plan(), python=sys.executable, cwd=BMS)
    env, rel, bad = dict(os.environ, PYTHONPATH=str(Path(sys.prefix).parent / "pytest_t")), lambda x: str(Path(x).relative_to(BMS)), []
    table, first = HERE / "ALLOW_TABLE.json", HERE / "ALLOW_COLLECT.json"
    rc = call(S.pytest_argv(p, "collect", rel(first), sha(first), rel(OUT / "collect"), S.FILES, ("--c4a-table", rel(table), "--c4a-table-sha256", sha(table))), "rehearse_collect", env, 200)
    want = (HERE / "EXPECTED_NODEIDS.txt").read_bytes()
    got = (OUT / "collect/NODEIDS_A.txt").read_bytes() if (OUT / "collect/NODEIDS_A.txt").is_file() else b""
    record = json.loads((OUT / "collect/B1_RECORD_A.json").read_text(encoding="utf-8"))
    bad += ["수집의 종료 값"] * (rc != 0) + ["수집한 이름이 기대 목록과 다르다"] * (got != want) + [f"수집 기록 {record.get('problems')} · 건너뜀 {record.get('skipped')}"] * (record.get("ok") is not True or record.get("skipped") != C.SKIPPED)
    print("이름", len(got.splitlines()), "· 같다" if got == want else "· 다르다", "· 표의 행", record["mapping"]["rows"], "· 어긋난 행", record["mapping"]["mismatch"], flush=True)
    rc = call(S.pytest_argv(p, "run", rel(OUT / "collect/ALLOW_A.json"), sha(OUT / "collect/ALLOW_A.json"), rel(OUT / "red"), S.RED_FILES), "rehearse_red", env, 600)
    rows = json.loads((HERE / "RED_EXPECT.json").read_text(encoding="utf-8"))
    calls = json.loads((OUT / "red/CALLS_RED_A.json").read_text(encoding="utf-8"))
    wrong = C.red_problems(calls, rows, (OUT / "rehearse_red.txt").read_text(encoding="utf-8"), str(BMS))
    bad += ["RED 의 종료 값"] * (rc != 1) + wrong
    print("RED 이름", len(rows), "· 어긋난 것", len(wrong), "· 실제 minimize", sum(b["kinds"]["K1"]["reserved"] for b in calls["buckets"].values()), flush=True)
    print("문제", len(bad), *bad[:30], sep="\n  ")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
