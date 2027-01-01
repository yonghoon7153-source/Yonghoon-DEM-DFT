"""M8 (GREEN) 의 시간 상한만 바꿔 단계 실행기를 부른다 — 1저자 결정 AO1 (원장 §246): 15,000 s → 28,800 s. 표준 라이브러리만 쓴다.

`run_stage.py` 의 바이트는 고치지 않는다 (앞의 기록이 그 sha256 을 적고 있다). 그 파일의 계획에서 `m8` 의 `limit_s` 하나만 바꾼 사본을 넘기므로 순서 · 명령 · 환경 · 게이트 · 기록은 모두 그대로다.
usage (저장소 뿌리에서): /usr/bin/python3.11 -I -B bms-balancing/evidence/reil_opts2_impl_20261223/tools/run_m8.py [--detach]      종료 값은 run_stage.py 와 같다"""
import importlib.util
import sys
from pathlib import Path

LIMIT_S = 28800


def approved(p):
    """그 계획에서 M8 의 시간 상한만 승인한 값으로 바꾼 사본."""
    stages = p["stages"]
    return dict(p, stages=lambda q: {k: dict(v, limit_s=LIMIT_S) if k == "m8" else v for k, v in stages(q).items()})


def main(argv):
    if argv not in ([], ["--detach"]):
        print(__doc__, file=sys.stderr)
        return 2
    spec = importlib.util.spec_from_file_location("run_stage", Path(__file__).resolve().parent / "run_stage.py")
    S = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(S)
    return S.main(["m8", *argv], approved(S.production_plan()))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
