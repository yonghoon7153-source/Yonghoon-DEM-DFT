"""C4-A b2 — RED 1 회 (요청서 v4 §7 b2 · 원장 §155 · 정적 검토 §153 의 틀).

깨끗한 env (b1 과 같은 이름 · 값) · cwd `bms-balancing` · 봉인 venv python `-B -m pytest -rA` · 계수기 켬 (실행 모드 · 실행용 표 `b1/calls/ALLOW_A.json` + B1_RECORD_A 의 결과 sha).
경로 = 자체 검증 파일 → 대상 파일 (NODEIDS_A 의 순서 그대로). `-x` · `--maxfail` 없음 (대상의 RED 실패가 정상). 상한 600 s · 재시도 0.
상한에 닿으면 프로세스 그룹에 TERM → 10 s → KILL (기록에 남긴다). 기록은 이 파일 옆에 x 모드로 (run.json · stdout.log · stderr.log) · 계수기 산출은 `calls/`.
usage: /usr/bin/python3.11 -I -B run_b2.py
"""
import hashlib
import json
import os
import signal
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
B1 = json.loads((CWD / EV / "b1/calls/B1_RECORD_A.json").read_text(encoding="utf-8"))
RUN1 = json.loads((CWD / EV / "b1/run.json").read_text(encoding="utf-8"))
ENV = dict(RUN1["env"])                                     # b1 과 같은 env
PATHS = ["tests/test_c4a_callcount.py", "tests/test_reil_c4a.py"]
ARGV = [VENV_PY, "-B", "-m", "pytest", "-rA", "-p", "no:cacheprovider", "-p", "tests.c4a_callcount",
        "--rootdir", str(CWD), "--c4a-mode", "run",
        "--c4a-allow", EV + "/b1/calls/ALLOW_A.json", "--c4a-allow-sha256", B1["result_table"]["sha256"],
        "--c4a-calls", EV + "/b2/calls"] + PATHS
LIMIT_S = 600


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    if sys.executable != "/usr/bin/python3.11" or not (sys.flags.isolated and sys.dont_write_bytecode):
        print("시스템 /usr/bin/python3.11 -I -B 로 부른다", file=sys.stderr)
        return 2
    if (OUT / "calls").exists() or (OUT / "run.json").exists():
        print("이미 돌았다 — 재시도 0", file=sys.stderr)
        return 2
    assert sha_file(CWD / EV / "b1/calls/ALLOW_A.json") == B1["result_table"]["sha256"]
    gate = CWD / EV / "gates/pre_b2.json"
    g = json.loads(gate.read_text(encoding="utf-8"))
    if g.get("ok") is not True:
        print("b2 직전 RES-IF1 확인이 통과가 아니다 — 들어가지 않는다", file=sys.stderr)
        return 2
    start, t0, timed_out, kill = utc(), time.monotonic(), False, None
    p = subprocess.Popen(ARGV, cwd=str(CWD), env=ENV, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    try:
        so, se = p.communicate(timeout=LIMIT_S)
    except subprocess.TimeoutExpired:
        timed_out, kill = True, []
        for sig, wait in ((signal.SIGTERM, 10), (signal.SIGKILL, 10)):
            try:
                os.killpg(p.pid, sig)
                kill.append(sig.name)
            except ProcessLookupError:
                break
            try:
                so, se = p.communicate(timeout=wait)
                break
            except subprocess.TimeoutExpired:
                so, se = b"", b""
    rc = p.returncode
    elapsed = round(time.monotonic() - t0, 3)
    for name, data in (("stdout.log", so or b""), ("stderr.log", se or b"")):
        with open(OUT / name, "xb") as f:
            f.write(data)
    calls = OUT / "calls"
    produced = [{"path": str(q.relative_to(calls)), "bytes": q.stat().st_size, "sha256": sha_file(q)}
                for q in sorted(calls.rglob("*")) if q.is_file()] if calls.is_dir() else []
    rec = {"kind": "C4A_STAGE_RUN", "stage": "b2", "basis": "요청서 v4 §7 b2 · 원장 §155", "argv": ARGV, "cwd": str(CWD), "env": ENV,
           "limit_s": LIMIT_S, "start_utc": start, "end_utc": utc(), "elapsed_s": elapsed, "rc": rc, "timed_out": timed_out, "kill": kill,
           "stdout_sha256": hashlib.sha256(so or b"").hexdigest(), "stderr_sha256": hashlib.sha256(se or b"").hexdigest(),
           "allow_a_sha256": B1["result_table"]["sha256"], "gate_pre_b2": {"path": EV + "/gates/pre_b2.json", "sha256": sha_file(gate)},
           "produced": produced, "tool_sha256": sha_file(__file__)}
    with open(OUT / "run.json", "x", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, sort_keys=True, indent=1)
        f.write("\n")
    print(json.dumps({"rc": rc, "timed_out": timed_out, "elapsed_s": elapsed, "produced": [x["path"] for x in produced]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
