#!/usr/bin/env bash
# C2a 이어가기 순서 4 (설계서 §12-8): S11 → ②(a) → 본 적합 → 다중 시작 · 두 갈래 폭 → 판정. 어느 단계든 종료 코드가 0 이 아니면 거기서 멈춘다
# (3 = 중단 규칙 · 4 = 벽시계 · 디스크 · 5 = 메모리). 적합 병렬 3 (규칙 고정 2b). 마디 · 확인점 · 정밀 묶음은 다시 풀지 않는다.
set -u
: "${STEP:?}" "${C2A:?}" "${C2A3:?}" "${C2A_OUT:?}" "${PY:?}" "${C1_T0:?}"
fit="$C2A_OUT/fit"; tab="$C2A3/tables"; grid="$(cat "$C2A_OUT/grid.txt")"
J() { local step="$1" cmd="$2"; bash "$STEP" "$step" "$PY" -B "$C2A3/c2a_judge3.py" "$cmd" --nodes "$C2A_OUT" --fit "$fit" --tables "$tab" --grid "$grid"; }
FIT() { bash "$STEP" "$1" "$PY" -B "$C2A/c2a_fit.py" "$2" --nodes "$C2A_OUT" --out "$fit" --grid "$grid" --jobs 3; }
J 21_s11 s11 || exit $?
J 22_rule2a rule2a || exit $?
FIT 30_prof prof || exit $?
FIT 31_ms ms || exit $?
J 40_final final
