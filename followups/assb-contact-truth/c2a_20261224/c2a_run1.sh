#!/usr/bin/env bash
# C2a 순서 1 — 마디 220 → 확인점 24 → 정밀 묶음 6 (§12-6 의 13). 어느 단계든 종료 코드가 0 이 아니면 거기서 멈춘다.
set -u
: "${STEP:?}" "${C2A:?}" "${C1_T0:?}"
bash "$STEP" 10_nodes bash "$C2A/c2a_cells.sh" nodes || exit $?
bash "$STEP" 11_check bash "$C2A/c2a_cells.sh" check || exit $?
bash "$STEP" 12_fine bash "$C2A/c2a_cells.sh" fine || exit $?
