"""M4 의 개발 실행에서만 쓴다 — 시험을 여러 묶음으로 나누어 나란히 (한 번에 넷까지) 돌린다. 판정에 쓰지 않는다 (판정은 기록 실행 한 번씩만으로 한다).
usage (저장소 뿌리에서): … run_stage.py dev venv evidence/reil_opts2_impl_20261223/m4/par.py <묶음 파일.json> <그칠 때 (s)> [묶음의 이름 …]
묶음 파일 = {이름: [pytest 의 인자 …] 또는 {"counted": [인자 …]} (호출 계수기와 M2 의 실행용 표를 붙여서) 또는 {"script": 파일}} — 적힌 차례로 시작한다. 출력은 그 개발 실행의 번호 폴더에
이름마다 글로 남는다. 그칠 때가 되면 이 프로세스가 띄운 것만 스스로 끝낸다 (개발 실행의 상한보다 먼저)."""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMS = HERE.parents[2]
OUT = Path(os.environ["REIL_OPTS2_EVIDENCE"]).resolve().parent
AT_ONCE = 4
TABLE = HERE.parent / "m2/calls/ALLOW_A.json"


def words(name, what):
    """그 묶음의 명령 — 파이썬 뒤의 글."""
    if isinstance(what, dict) and "script" in what:
        return [str(HERE / what["script"])]
    count = [] if isinstance(what, list) else ["-p", "tests.c4a_callcount", "--c4a-mode", "run", "--c4a-allow", str(TABLE.relative_to(BMS)), "--c4a-allow-sha256", hashlib.sha256(TABLE.read_bytes()).hexdigest(),
                                               "--c4a-calls", str((OUT / f"{name}_calls").relative_to(BMS))]
    return ["-m", "pytest", "-p", "no:cacheprovider", *count, "--rootdir", str(BMS), "-q", "-rfE", "--tb=short", "--durations=12", *(what if isinstance(what, list) else what["counted"])]


def main(argv):
    groups, limit = json.loads((HERE / argv[0]).read_text(encoding="utf-8")), float(argv[1])
    env, t0, worst, running = dict(os.environ, PYTHONPATH=str(Path(sys.prefix).parent / "pytest_t")), time.monotonic(), 0, []
    waiting = list(argv[2:] or groups)

    def start(name):
        mine = OUT / "tmp" / name                                       # T2 의 점 기록은 묶음마다 다른 폴더에 — 같은 이름의 파일을 두 번 쓰지 않는다
        mine.mkdir(parents=True)
        out = open(OUT / f"{name}.txt", "xb")
        return name, out, time.monotonic(), subprocess.Popen([sys.executable, "-B", *words(name, groups[name])], cwd=BMS, env=dict(env, REIL_OPTS2_EVIDENCE=str(mine)), stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT)
    while waiting or running:
        late = time.monotonic() - t0 > limit
        while waiting and len(running) < AT_ONCE and not late:
            running.append(start(waiting.pop(0)))
        if late:
            for *_, p in running:
                p.kill()
        for one in [r for r in running if r[3].poll() is not None or late]:
            name, out, began, p = one
            rc = p.wait()
            out.close()
            running.remove(one)
            worst = max(worst, abs(rc))
            last = Path(out.name).read_text(encoding="utf-8", errors="replace").splitlines()[-1:]
            print(name, "rc", rc, "·", *last, f"· {time.monotonic() - began:.0f} s", "· 그칠 때가 되어 끝냄" if late else "", flush=True)
        if late and waiting:
            print("시작하지 못한 묶음", waiting, flush=True)
            return 9
        time.sleep(0.2)
    print(f"모두 {time.monotonic() - t0:.0f} s", flush=True)
    return min(worst, 9)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
