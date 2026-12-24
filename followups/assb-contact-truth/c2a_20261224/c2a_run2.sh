#!/usr/bin/env bash
# C2a 순서 2 (규칙 고정 2 뒤) — S10 → (실패면 S10′ 한 번) → S11 (a)′ → ②(a) → 본 적합 → 다중 시작 · 두 갈래 → 판정 (§12-6 의 13).
# 종료 코드가 0 이 아니면 거기서 멈춘다: 3 = 중단 규칙 · 4 = 벽시계 · 디스크 · 5 = 메모리. 고른 마디 격자는 $C2A_OUT/grid.txt 에 남긴다.
set -u
: "${STEP:?}" "${C2A:?}" "${C2A_OUT:?}" "${PY:?}" "${C1_T0:?}"
fit="$C2A_OUT/fit"; tab="$C2A/tables"; grid=std
J() { local step="$1" cmd="$2"; bash "$STEP" "$step" "$PY" -B "$C2A/c2a_judge.py" "$cmd" --nodes "$C2A_OUT" --fit "$fit" --tables "$tab" --grid "$grid"; }
FIT() { bash "$STEP" "$1" "$PY" -B "$C2A/c2a_fit.py" "$2" --nodes "$C2A_OUT" --out "$fit" --grid "$grid" --jobs 4; }
J 20_s10 s10; rc=$?
if [ $rc -eq 10 ]; then                                      # S10′ (§12-5 · §12-6 의 7): 실패한 방향만 · 네 셀 모두 · 한 번
  grid="$("$PY" -c "import json,sys; print(json.load(open(sys.argv[1]))['substitute'])" "$tab/s10.json")"
  bash "$STEP" 20b_nodes_sub bash "$C2A/c2a_cells.sh" nodes --grid "$grid" || exit $?
  bash "$STEP" 20c_check_sub bash "$C2A/c2a_cells.sh" check --grid "$grid" || exit $?
  J 20d_s10_sub s10; rc=$?
fi
[ $rc -eq 0 ] || exit $rc
echo "$grid" > "$C2A_OUT/grid.txt"
J 21_s11 s11 || exit $?
J 22_rule2a rule2a || exit $?
FIT 30_prof prof || exit $?
FIT 31_ms ms || exit $?
J 40_final final
