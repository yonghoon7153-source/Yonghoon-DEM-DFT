"""C4-A b1 — 수집 1 회 (요청서 v4 §7 b1 · 원장 §154 의 고정 명령 · 정적 검토 §153 의 조건 넷).

깨끗한 env (이름 고정) · cwd `bms-balancing` · 봉인 venv python `-B -m pytest --collect-only` · 계수기 켬 (수집 모드). 상한 120 s · 재시도 0.
기록은 이 파일 옆에 x 모드로 쓴다 (run.json · stdout.log · stderr.log). 계수기의 산출은 `calls/` (미리 만들지 않는다).
usage: /usr/bin/python3.11 -I -B run_b1.py
"""
import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

SP = "/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad"
REPO = Path("/home/user/Yonghoon-DEM-DFT")
CWD = REPO / "bms-balancing"
VENV_PY = SP + "/reil_env18/venv/bin/python"
OUT = Path(__file__).resolve().parent
EV = "evidence/reil_c4a_impl_20261208"
BOOT = json.loads((CWD / EV / "b0/BOOTSTRAP_A.json").read_text(encoding="utf-8"))
REGRESSION = ["tests/test_reil_c4_0a.py", "tests/test_reil_c4_0a_fix.py", "tests/test_reil_c4_0b1.py", "tests/test_reil_c4_0b1_fix.py",
              "tests/test_reil_c4_0b1_fix2.py", "tests/test_reil_c4_0b2.py", "tests/test_reil_c4_0b2_fix.py", "tests/test_reil_c4e.py",
              "tests/test_reil_c4e1_launch.py", "tests/test_reil_c4e1_runner.py", "tests/test_reil_c4e_fix.py"]
PATHS = ["tests/test_c4a_callcount.py"] + REGRESSION + ["tests/test_reil_c4a.py"]
ENV = {"HOME": "/root", "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "PYTHONPATH": SP + "/reil_env18/pytest_t", "PYTHONDONTWRITEBYTECODE": "1",
       "MPLCONFIGDIR": SP + "/c4a_mplconfig_20261208", "TMPDIR": SP + "/c4a_tmp_20261208"}
ARGV = [VENV_PY, "-B", "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "-p", "tests.c4a_callcount",
        "--rootdir", str(CWD), "--c4a-mode", "collect",
        "--c4a-allow", EV + "/b0/ALLOW_COLLECT_A.json", "--c4a-allow-sha256", BOOT["allow_collect_sha256"],
        "--c4a-table", EV + "/b0/ALLOW_A_TABLE.json", "--c4a-table-sha256", BOOT["allow_table_sha256"],
        "--c4a-calls", EV + "/b1/calls"] + PATHS
LIMIT_S = 120


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def main():
    if sys.executable != "/usr/bin/python3.11" or not (sys.flags.isolated and sys.dont_write_bytecode):
        print("시스템 /usr/bin/python3.11 -I -B 로 부른다", file=sys.stderr)
        return 2
    if (OUT / "calls").exists() or (OUT / "run.json").exists():
        print("이미 돌았다 — 재시도 0", file=sys.stderr)
        return 2
    assert all((CWD / p).is_file() for p in PATHS)
    Path(ENV["TMPDIR"]).mkdir(exist_ok=True)
    start, t0, timed_out = utc(), time.monotonic(), False
    try:
        p = subprocess.run(ARGV, cwd=str(CWD), env=ENV, capture_output=True, timeout=LIMIT_S)
        rc, so, se = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as exc:
        rc, so, se, timed_out = None, exc.stdout or b"", exc.stderr or b"", True
    elapsed = round(time.monotonic() - t0, 3)
    for name, data in (("stdout.log", so), ("stderr.log", se)):
        with open(OUT / name, "xb") as f:
            f.write(data)
    calls = OUT / "calls"
    produced = [{"path": str(q.relative_to(calls)), "bytes": q.stat().st_size, "sha256": hashlib.sha256(q.read_bytes()).hexdigest()}
                for q in sorted(calls.rglob("*")) if q.is_file()] if calls.is_dir() else []
    rec = {"kind": "C4A_STAGE_RUN", "stage": "b1", "basis": "요청서 v4 §7 b1 · 원장 §154", "argv": ARGV, "cwd": str(CWD), "env": ENV,
           "limit_s": LIMIT_S, "start_utc": start, "end_utc": utc(), "elapsed_s": elapsed, "rc": rc, "timed_out": timed_out,
           "stdout_sha256": hashlib.sha256(so).hexdigest(), "stderr_sha256": hashlib.sha256(se).hexdigest(),
           "bootstrap_sha256": hashlib.sha256((CWD / EV / "b0/BOOTSTRAP_A.json").read_bytes()).hexdigest(),
           "gate_pre_b1": {"path": EV + "/gates/pre_b1.json", "sha256": hashlib.sha256((CWD / EV / "gates/pre_b1.json").read_bytes()).hexdigest()},
           "produced": produced, "tool_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    with open(OUT / "run.json", "x", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, sort_keys=True, indent=1)
        f.write("\n")
    print(json.dumps({"rc": rc, "timed_out": timed_out, "elapsed_s": elapsed, "produced": [x["path"] for x in produced]}, ensure_ascii=False))
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
