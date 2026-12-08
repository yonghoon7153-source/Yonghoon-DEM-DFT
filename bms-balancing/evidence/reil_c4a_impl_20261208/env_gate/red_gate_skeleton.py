"""REIL C4-A 착수 전 필수 읽기 전용 환경 확인 (RES-IF1) — 골격 (RED 단계 · 몸통 없음)."""
import sys

SP = ""
PINS = {}


def production_plan(repo=None):
    raise NotImplementedError


def runtime_facts():
    raise NotImplementedError


def require_runtime(isolated, dont_write_bytecode, executable):
    raise NotImplementedError


def run(plan):
    raise NotImplementedError


def main(argv=None):
    raise NotImplementedError


if __name__ == "__main__":
    sys.exit(main())
