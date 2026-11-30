"""개발 실행 1 차의 RM11 (subreaper 끔) 을 따로 — 시작 전 남은 표지 프로세스가 없음을 확인하고, 변이 사본에서 selftest_runner 의 전체 출력을 본다.
입력은 dev1 때의 바이트 (스크래치 dev1_inputs/) 로 고정 — 저장소 파일이 바뀌어도 같은 것을 돌린다. 저장소는 읽기만.
usage: python3 -I -B rm11_isolated.py <repo> <dev1_inputs_dir>"""
import hashlib
import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO, INP = Path(sys.argv[1]), Path(sys.argv[2])
WANT = {"reil_c4_env_reseal_run.py": "9f8282af91352092d74327cdaf4edb2384383e0f7d94dd5a32bc85bd3daffe99",
        "reil_c4_env_reseal_harness.py": "4093622047c85b9480bf0c7a2852c1408397a383d94eaf531ebd8e4a75ac2efb",
        "reil_c4_env_reseal_check.py": "b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787",
        "selftest_runner.py": "6573aab7d429023f89e29dd7724e78b50d5493a5daa1b1f0f449275ec3c0864b",
        "mutation_proof_runner.py": "f6c6db9e5367d263e03eccaffe494ed5cbe5dbe683db7e55326c01d99d2473d6"}
for n, w in WANT.items():
    got = hashlib.sha256((INP / n).read_bytes()).hexdigest()
    assert got == w, f"{n}: {got[:12]} ≠ {w[:12]}"
MARKERS = ("31.4159", "27.1828", "41.4142", "51.6180", "61.8034")
left = [m for m in MARKERS if subprocess.run(["pgrep", "-f", m], capture_output=True).returncode == 0]
print("시작 전 남은 표지 프로세스:", left or "없음", flush=True)
assert not left, "남은 표지 프로세스가 있다 — 깨끗한 상태에서만 돈다"
with tempfile.TemporaryDirectory(prefix="rm11_iso_") as tmp:
    m = Path(tmp) / "repo"
    rels = {"reil_c4_env_reseal_run.py": "bms-balancing/scripts/reil_c4_env_reseal_run.py",
            "reil_c4_env_reseal_harness.py": "bms-balancing/scripts/reil_c4_env_reseal_harness.py",
            "reil_c4_env_reseal_check.py": "bms-balancing/scripts/reil_c4_env_reseal_check.py",
            "selftest_runner.py": "bms-balancing/evidence/reil_c4_env_reseal_v3_selftest_20261130/selftest_runner.py"}
    for n, rel in rels.items():
        t = (INP / n).read_text(encoding="utf-8")
        if n == "reil_c4_env_reseal_harness.py":
            old = "    if not set_subreaper(True):"
            assert t.count(old) == 1
            t = t.replace(old, "    if not set_subreaper(False):")      # RM11 과 같은 변이
        (m / rel).parent.mkdir(parents=True, exist_ok=True)
        (m / rel).write_text(t, encoding="utf-8")
    oct_rel = "bms-balancing/evidence/reil_c4_env_20261013"
    os.symlink(REPO / oct_rel, m / oct_rel)
    env = dict(os.environ)
    env["TMPDIR"] = tmp
    r = subprocess.run([sys.executable, "-I", "-B", str(m / rels["selftest_runner.py"])], cwd=str(m), capture_output=True, text=True, timeout=900, env=env)
    print(r.stdout, end="")
    print("rc", r.returncode, "· stderr", len(r.stderr), "B")
left = [m for m in MARKERS if subprocess.run(["pgrep", "-f", m], capture_output=True).returncode == 0]
print("끝난 뒤 남은 표지 프로세스:", left or "없음")
for mk in left:
    subprocess.run(["pkill", "-9", "-f", mk], capture_output=True)
