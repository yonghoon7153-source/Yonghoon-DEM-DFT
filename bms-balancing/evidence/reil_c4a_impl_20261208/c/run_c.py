"""C4-A c — GREEN 1 회 (요청서 v4 §7 c · 원장 §154 · §156 의 다음).

깨끗한 env (b1 · b2 와 같은 이름 · 값 + v4 459–460 의 `REIL_C4_FIX_EVIDENCE` · `REIL_C4_FIX_STEP`) · cwd `bms-balancing` · 봉인 venv python
`-B -m pytest -rA` · 계수기 켬 (실행 모드 · b2 와 같은 실행용 표 `b1/calls/ALLOW_A.json` · 같은 sha). 경로 = b1 과 같은 13 파일 같은 순서
(자체 검증 → 회귀 11 (이름 순) → 대상) → 수집 = NODEIDS_A 전체 · 같은 순서 (계수기가 GREEN 으로 판정하는 조건). `-x` · `--maxfail` 없음. 상한 1,800 s ·
재시도 0 (상한을 올리지 않는다). 상한에 닿으면 프로세스 그룹에 TERM → 10 s → KILL (기록에 남긴다).

띄우기 전 (하나라도 어긋나면 띄우지 않는다 · rc 2): 시스템 `/usr/bin/python3.11 -I -B` · 아직 돌지 않음 (calls · run.json · fix_outcome 없음) ·
c 직전 RES-IF1 확인 `gates/pre_c.json` ok · 실행용 표 sha = B1_RECORD_A 의 결과 sha · 시험 · 계수기 · 함수표 등 b0 봉인 파일 바이트 = BOOTSTRAP_A
(구현 파일 — h · run · launch · 초안 셋 — 은 c 에서 바뀐 것이므로 sha 를 기록만) · `bms-balancing/` 에 커밋 안 된 변경 0 (깨끗한 커밋에서 돈다).
기록은 이 파일 옆에 x 모드로 (run.json · stdout.log · stderr.log) · 계수기 산출은 `calls/` · 회귀 시험 하나의 기록 위치는 `../fix_outcome/` (여기서 새로 만든다).
usage: /usr/bin/python3.11 -I -B run_c.py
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
FIX_OUTCOME = EV + "/fix_outcome"                           # v4 460 — `evidence/reil_c4a_impl_<D>/fix_outcome/`
FIX_STEP = "c4a_green"                                      # v4 460
B1 = json.loads((CWD / EV / "b1/calls/B1_RECORD_A.json").read_text(encoding="utf-8"))
RUN1 = json.loads((CWD / EV / "b1/run.json").read_text(encoding="utf-8"))
BOOT = json.loads((CWD / EV / "b0/BOOTSTRAP_A.json").read_text(encoding="utf-8"))
ENV = dict(RUN1["env"], REIL_C4_FIX_EVIDENCE=FIX_OUTCOME, REIL_C4_FIX_STEP=FIX_STEP)
PATHS = list(RUN1["argv"][RUN1["argv"].index(EV + "/b1/calls") + 1:])      # b1 과 같은 13 파일 · 같은 순서
ARGV = [VENV_PY, "-B", "-m", "pytest", "-rA", "-p", "no:cacheprovider", "-p", "tests.c4a_callcount",
        "--rootdir", str(CWD), "--c4a-mode", "run",
        "--c4a-allow", EV + "/b1/calls/ALLOW_A.json", "--c4a-allow-sha256", B1["result_table"]["sha256"],
        "--c4a-calls", EV + "/c/calls"] + PATHS
LIMIT_S = 1800
#: c 에서 바뀌는 구현 파일 (sha 를 기록만) — 그 밖의 BOOTSTRAP_A 파일은 b0 바이트 그대로여야 한다
IMPL_FILES = ("scripts/reil_c4_h.py", "scripts/reil_c4a_run.py", "scripts/reil_c4a_launch.py",
              "docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt", "docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt",
              "docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt")


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True).stdout


def prechecks():
    probs = []
    if (OUT / "calls").exists() or (OUT / "run.json").exists() or (CWD / FIX_OUTCOME).exists():
        probs.append("이미 돌았다 (calls · run.json · fix_outcome 중 하나가 있다) — 재시도 0")
    g = json.loads((CWD / EV / "gates/pre_c.json").read_text(encoding="utf-8")) if (CWD / EV / "gates/pre_c.json").is_file() else {}
    if g.get("ok") is not True:
        probs.append("c 직전 RES-IF1 확인 gates/pre_c.json 이 통과가 아니다 (없음 포함)")
    if sha_file(CWD / EV / "b1/calls/ALLOW_A.json") != B1["result_table"]["sha256"]:
        probs.append("실행용 표 ALLOW_A.json sha ≠ B1_RECORD_A 의 결과 sha")
    if len(PATHS) != 13 or PATHS[0] != "tests/test_c4a_callcount.py" or PATHS[-1] != "tests/test_reil_c4a.py":
        probs.append(f"경로가 b1 의 13 파일 순서가 아니다: {PATHS}")
    sealed = {}
    for rel, ent in sorted(BOOT["files"].items()):
        if rel in IMPL_FILES or rel.startswith("evidence/"):
            continue
        got = sha_file(CWD / rel)
        sealed[rel] = got
        if got != ent["sha256"]:
            probs.append(f"b0 봉인 파일 {rel} 의 바이트가 BOOTSTRAP_A 와 다르다")
    dirty = git("status", "--porcelain", "--untracked-files=all", "--", "bms-balancing/scripts", "bms-balancing/tests", "bms-balancing/docs",
                "bms-balancing/conftest.py", "bms-balancing/" + EV + "/b0", "bms-balancing/" + EV + "/b1", "bms-balancing/" + EV + "/gates")
    if dirty.strip():
        probs.append("커밋 안 된 변경이 있다: " + " | ".join(dirty.strip().splitlines()[:5]))
    return probs, sealed


def main():
    if sys.executable != "/usr/bin/python3.11" or not (sys.flags.isolated and sys.dont_write_bytecode):
        print("시스템 /usr/bin/python3.11 -I -B 로 부른다", file=sys.stderr)
        return 2
    probs, sealed = prechecks()
    if probs:
        for p in probs:
            print(" -", p, file=sys.stderr)
        print("띄우지 않는다", file=sys.stderr)
        return 2
    head = git("rev-parse", "HEAD").strip()
    impl = {rel: {"sha256": sha_file(CWD / rel), "bytes": (CWD / rel).stat().st_size} for rel in IMPL_FILES}
    (CWD / FIX_OUTCOME).mkdir()                                  # 새로 (위에서 없음을 확인)
    Path(ENV["TMPDIR"]).mkdir(exist_ok=True)
    start, t0, timed_out, kill = utc(), time.monotonic(), False, None
    p = subprocess.Popen(ARGV, cwd=str(CWD), env=ENV, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    try:
        so, se = p.communicate(timeout=LIMIT_S)
    except subprocess.TimeoutExpired:
        timed_out, kill = True, []
        so, se = b"", b""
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
    fix = [{"path": str(q.relative_to(CWD / FIX_OUTCOME)), "bytes": q.stat().st_size, "sha256": sha_file(q)}
           for q in sorted((CWD / FIX_OUTCOME).rglob("*")) if q.is_file()]
    rec = {"kind": "C4A_STAGE_RUN", "stage": "c", "basis": "요청서 v4 §7 c · 원장 §154 · §156", "argv": ARGV, "cwd": str(CWD), "env": ENV,
           "limit_s": LIMIT_S, "start_utc": start, "end_utc": utc(), "elapsed_s": elapsed, "rc": rc, "timed_out": timed_out, "kill": kill,
           "stdout_sha256": hashlib.sha256(so or b"").hexdigest(), "stderr_sha256": hashlib.sha256(se or b"").hexdigest(),
           "allow_a_sha256": B1["result_table"]["sha256"], "gate_pre_c": {"path": EV + "/gates/pre_c.json", "sha256": sha_file(CWD / EV / "gates/pre_c.json")},
           "git_head": head, "impl_files": impl, "b0_sealed_files_checked": sealed, "produced": produced, "fix_outcome": fix,
           "tool_sha256": sha_file(__file__)}
    with open(OUT / "run.json", "x", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, sort_keys=True, indent=1)
        f.write("\n")
    print(json.dumps({"rc": rc, "timed_out": timed_out, "elapsed_s": elapsed, "n_produced": len(produced), "fix_outcome": [x["path"] for x in fix]},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
