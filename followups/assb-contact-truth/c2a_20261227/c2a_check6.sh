#!/usr/bin/env bash
# C2a 이어가기 순서 6 (판정 뒤): 따로 짠 검산 셋과 마지막 점검. 서로 독립이라 함께 돌린다. 사용: c2a_check6.sh recount | final
set -u
: "${STEP:?}" "${C2A:?}" "${C2A3:?}" "${C2A_OUT:?}" "${PY:?}" "${C1_RUN:?}" "${C1_REPO:?}"
tab="$C2A3/tables"; rc="$C2A3/recount_c2a3.py"; bad=0; pids=()
go() { bash "$STEP" "$@" & pids+=($!); }
case "$1" in
recount)
  go 70_count "$PY" -B "$rc" count --out "$C2A_OUT" --tables "$tab"
  go 71_refit_1 "$PY" -B "$rc" refit --out "$C2A_OUT" --tables "$tab" --n 40 --seed 1
  go 72_refit_2 "$PY" -B "$rc" refit --out "$C2A_OUT" --tables "$tab" --n 40 --seed 2
  go 73_z "$PY" -B "$rc" z --out "$C2A_OUT" --tables "$tab" ;;
final)
  go 90_final_tests_new "$PY" -B -m pytest -q -p no:cacheprovider "$C2A3/test_c2a3.py"
  go 90_final_tests_old "$PY" -B -m pytest -q -p no:cacheprovider "$C2A/test_c2a.py"
  go 90_frozen_check bash -c 'cd "$C1_REPO" && grep -E "^[0-9a-f]{64}  followups/" "$C1_RUN/09_rules_fixed.txt" | grep -v DESIGN_C2_v1.md | sha256sum -c && echo "RUN_SCOPE 차이 $(git diff e9b1d29 HEAD -- degradation-degeneracy | wc -l) 줄 · 작업 트리 $(git status --porcelain -- degradation-degeneracy | wc -l)"' ;;
*) echo "모르는 순서: $1"; exit 2 ;;
esac
for p in "${pids[@]}"; do wait "$p" || bad=1; done
exit $bad
