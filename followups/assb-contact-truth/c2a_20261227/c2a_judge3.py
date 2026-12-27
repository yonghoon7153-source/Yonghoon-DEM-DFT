"""C2a 판정 — 이어가기 (2026-12-27). 바뀐 것은 S11 (a)′ 의 둘째 통과 조건 하나다 (설계서 DESIGN_C2_v1.md §12-8 — 결과를 본 뒤의 정정 · 사용자 승인).
옛 조건: 두 배제 판정 (Λ_K · Λ_A) 이 모두 표준 자료와 같다. 새 조건: 판정 ① (§2-8) 이 쓰는 배제만 같으면 된다 — 순수 truth 는 상대 가설 하나 · 섞인 truth 는 둘 다.
나머지는 전부 ../c2a_20261224/c2a_judge.py (규칙 고정 2 의 파일) 를 그대로 부른다. 진단 전용 · 인용 금지. 사용법 · 종료 코드도 그 파일과 같다."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "c2a_20261224"))

import c2a_fit as F  # noqa: E402
import c2a_judge as J  # noqa: E402

_both_judged = J.s11_compare                                 # 옛 규칙 — 줄마다의 값과 두 뒤집힘 표시는 여기서 얻는다
USED = {0.0: ("flip_A",), 1.0: ("flip_K",), 0.5: ("flip_K", "flip_A")}   # truth 의 s → 판정 ① 이 쓰는 배제


def s11_compare(s_true: float, std: dict, fine: dict) -> dict:
    """치우침 ≤ 0.02 (그대로) 그리고 판정 ① 이 쓰는 배제가 표준 자료와 같음. flip 은 두 배제 모두를 보는 옛 뜻 그대로라 문장의 '격자 몫' 조건 (grid_conditions) 이 자기 가설 쪽도 본다."""
    r = _both_judged(s_true, std, fine)
    used = any(r[k] for k in USED[s_true])
    return {**r, "flip_used": used, "pass": bool(abs(r["bias"]) <= J.S11_BIAS * (1 + 1e-9)) and not used}


def main(argv=None) -> int:
    J.s11_compare = s11_compare                              # run_s11 은 그 모듈의 전역에서 이 이름을 찾는다
    return J.main(argv)


if __name__ == "__main__":
    rc = main()
    sys.exit(F.mg.rusage_exit_hook() or rc)
