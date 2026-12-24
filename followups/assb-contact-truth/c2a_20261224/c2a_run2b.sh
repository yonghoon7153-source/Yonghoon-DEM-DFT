#!/usr/bin/env bash
# C2a 순서 2b — c2a_run2.sh 의 S10′ 이후 줄을 그대로 잇는다. 달라진 것은 적합의 병렬 수 하나 (4 → 3) 다: 대체 격자는 마디가 셀마다 189 개라
# 4 병렬이면 나무 RSS 가 상한 (12e9 B) 에 닿는다 (장난감 실측 투영 11.2e9 · 설계서 §7-2 의 병렬 수 규칙은 합 ≤ 10.8e9). 과제는 서로 독립이라 값은 병렬 수와 무관하다.
# c2a_run2.sh 는 20b 가 도는 동안 이 까닭으로 내가 끝냈다 (끊긴 기록 = run/20b0_nodes_sub_interrupted.*). 종료 코드의 뜻은 c2a_run2.sh 와 같다.
set -u
: "${STEP:?}" "${C2A:?}" "${C2A_OUT:?}" "${PY:?}" "${C1_T0:?}"
fit="$C2A_OUT/fit"; tab="$C2A/tables"
grid="$("$PY" -c "import json,sys; print(json.load(open(sys.argv[1]))['substitute'])" "$tab/s10.json")"
J() { local step="$1" cmd="$2"; bash "$STEP" "$step" "$PY" -B "$C2A/c2a_judge.py" "$cmd" --nodes "$C2A_OUT" --fit "$fit" --tables "$tab" --grid "$grid"; }
FIT() { bash "$STEP" "$1" "$PY" -B "$C2A/c2a_fit.py" "$2" --nodes "$C2A_OUT" --out "$fit" --grid "$grid" --jobs 3; }
bash "$STEP" 20b_nodes_sub bash "$C2A/c2a_cells.sh" nodes --grid "$grid" || exit $?      # 이어 풀기: 이미 있는 묶음은 건너뛴다
bash "$STEP" 20c_check_sub bash "$C2A/c2a_cells.sh" check --grid "$grid" || exit $?
J 20d_s10_sub s10 || exit $?
echo "$grid" > "$C2A_OUT/grid.txt"
J 21_s11 s11 || exit $?
J 22_rule2a rule2a || exit $?
FIT 30_prof prof || exit $?
FIT 31_ms ms || exit $?
J 40_final final
