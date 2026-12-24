#!/usr/bin/env bash
# C2a 순서 3b (c2a_run3.sh 에서 적합의 병렬 수만 4 → 3 · 까닭은 c2a_run2b.sh 머리말) — (예산이 남을 때만 · 판정 없음) M2 · M1 truth 8 묶음 → 같은 대리로 적합 → 표 (§2-10). 이어서 진짜 자료에서 묶음 계산 ↔ 글자대로 한 계산 대조.
set -u
: "${STEP:?}" "${C2A:?}" "${C2A_OUT:?}" "${PY:?}" "${C1_T0:?}"
fit="$C2A_OUT/fit"; tab="$C2A/tables"; grid="$(cat "$C2A_OUT/grid.txt")"
bash "$STEP" 50_mis_solve bash "$C2A/c2a_cells.sh" mis || exit $?
bash "$STEP" 51_mis_fit "$PY" -B "$C2A/c2a_fit.py" mis --nodes "$C2A_OUT" --out "$fit" --grid "$grid" --jobs 3 || exit $?
bash "$STEP" 52_mis_table "$PY" -B "$C2A/c2a_judge.py" mis --nodes "$C2A_OUT" --fit "$fit" --tables "$tab" --grid "$grid" || exit $?
bash "$STEP" 60_crosscheck "$PY" -B "$C2A/c2a_crosscheck.py" --nodes "$C2A_OUT" --fit "$fit" --tables "$tab" --grid "$grid" --n 96
