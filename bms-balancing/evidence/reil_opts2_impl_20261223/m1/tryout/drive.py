"""대역 시험을 네 묶음으로 나누어 나란히 돌린다 (개발 실행 하나). 출력은 그 개발 실행의 번호 폴더에 글로 남긴다."""
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMS = HERE.parents[3]
OUT = Path(os.environ["REIL_OPTS2_EVIDENCE"]).resolve().parent
GROUPS = sys.argv[1:] or ["test_a_", "test_b_", "test_c_", "test_d_", "test_e_ or test_f_"]
LIMIT_S = 900.0


def main():
    env, t0 = dict(os.environ, PYTHONPATH=str(Path(sys.prefix).parent / "pytest_t")), time.monotonic()
    kids = []
    for i, group in enumerate(GROUPS):
        out = open(OUT / f"tryout_{i}.txt", "xb")
        argv = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "--rootdir", str(BMS), "-q", "-rfE", "--tb=short", "--durations=6", str(HERE / "test_tryout.py"), "-k", group]
        kids.append((group, out, subprocess.Popen(argv, cwd=BMS, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT)))
    worst = 0
    for group, out, p in kids:
        try:
            rc = p.wait(timeout=max(1.0, LIMIT_S - (time.monotonic() - t0)))
        except subprocess.TimeoutExpired:                              # 개발 실행의 상한보다 먼저 스스로 그친다 (이 프로세스가 띄운 것만)
            p.kill()
            rc = p.wait()
        out.close()
        worst = max(worst, rc)
        last = Path(out.name).read_text(encoding="utf-8", errors="replace").splitlines()[-1:]
        print(group, "rc", rc, "·", *last, f"· {time.monotonic() - t0:.0f} s", flush=True)
    return worst


if __name__ == "__main__":
    sys.exit(main())
