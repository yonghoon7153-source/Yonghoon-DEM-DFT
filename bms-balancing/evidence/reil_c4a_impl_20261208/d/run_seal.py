"""C4-A d ① — `seal-sources-a` 1 회 (요청서 v4 §7 d · 구현 결과 봉인 — SOURCES_A · SOURCES_A_FRAME).

깨끗한 env (b1 · b2 · c 와 같은 이름 · 값 — 회귀용 두 변수는 뺀다) · cwd `bms-balancing` · 봉인 venv python `-I -B scripts/reil_c4a_run.py seal-sources-a
--out <이 폴더>/sources` (새 폴더 — 있으면 하지 않는다). 띄우기 전 확인: 시스템 `/usr/bin/python3.11 -I -B` · 아직 안 돎 · `bms-balancing/` 에 커밋 안 된
변경 0 · 구현 파일 여섯의 바이트 = c/IMPL_FINAL.json (GREEN 이 시험한 바이트를 봉인한다). 기록은 이 파일 옆에 x 모드로 (run.json · stdout.log ·
stderr.log) · 목록 둘은 `sources/`. 상한 120 s · 재시도 0.
usage: /usr/bin/python3.11 -I -B run_seal.py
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
RUN1 = json.loads((CWD / EV / "b1/run.json").read_text(encoding="utf-8"))
FINAL = json.loads((CWD / EV / "c/IMPL_FINAL.json").read_text(encoding="utf-8"))
ENV = dict(RUN1["env"])                                     # b1 과 같은 env (HOME · PATH · LANG · PYTHONPATH · PYTHONDONTWRITEBYTECODE · MPLCONFIGDIR · TMPDIR)
ARGV = [VENV_PY, "-I", "-B", "scripts/reil_c4a_run.py", "seal-sources-a", "--out", EV + "/d/sources"]
LIMIT_S = 120


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    if sys.executable != "/usr/bin/python3.11" or not (sys.flags.isolated and sys.dont_write_bytecode):
        print("시스템 /usr/bin/python3.11 -I -B 로 부른다", file=sys.stderr)
        return 2
    probs = []
    if (OUT / "sources").exists() or (OUT / "run.json").exists():
        probs.append("이미 돌았다 — 재시도 0")
    for rel, ent in FINAL["files"].items():
        if sha_file(CWD / rel) != ent["sha256"]:
            probs.append(f"{rel} 의 바이트가 IMPL_FINAL.json (GREEN 이 시험한 바이트) 과 다르다")
    dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--untracked-files=all", "--", "bms-balancing/scripts", "bms-balancing/tests",
                            "bms-balancing/docs"], capture_output=True, text=True, check=True).stdout
    if dirty.strip():
        probs.append("커밋 안 된 변경: " + " | ".join(dirty.strip().splitlines()[:5]))
    if probs:
        for p in probs:
            print(" -", p, file=sys.stderr)
        return 2
    head = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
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
    src = OUT / "sources"
    produced = [{"path": q.name, "bytes": q.stat().st_size, "sha256": sha_file(q)} for q in sorted(src.iterdir()) if q.is_file()] if src.is_dir() else []
    rec = {"kind": "C4A_STAGE_RUN", "stage": "d_seal_sources_a", "basis": "요청서 v4 §7 d", "argv": ARGV, "cwd": str(CWD), "env": ENV, "limit_s": LIMIT_S,
           "start_utc": start, "end_utc": utc(), "elapsed_s": elapsed, "rc": rc, "timed_out": timed_out, "git_head": head,
           "stdout_sha256": hashlib.sha256(so).hexdigest(), "stderr_sha256": hashlib.sha256(se).hexdigest(),
           "impl_final_sha256": sha_file(CWD / EV / "c/IMPL_FINAL.json"), "produced": produced, "tool_sha256": sha_file(__file__)}
    with open(OUT / "run.json", "x", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, sort_keys=True, indent=1)
        f.write("\n")
    print(json.dumps({"rc": rc, "timed_out": timed_out, "elapsed_s": elapsed, "produced": produced}, ensure_ascii=False))
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
