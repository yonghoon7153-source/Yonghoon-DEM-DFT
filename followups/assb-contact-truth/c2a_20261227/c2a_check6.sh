#!/usr/bin/env bash
# C2a 이어가기 순서 6 (판정 뒤): 따로 짠 검산 다섯과 사후 계산 · 마지막 점검. 서로 독립이라 함께 돌린다. 사용: c2a_check6.sh recount | extra | mis | final
set -u
: "${STEP:?}" "${C2A:?}" "${C2A3:?}" "${C2A_OUT:?}" "${PY:?}" "${C1_RUN:?}" "${C1_REPO:?}"
tab="$C2A3/tables"; rc="$C2A3/recount_c2a3.py"; bad=0; pids=()
go() { bash "$STEP" "$@" & pids+=($!); }
case "$1" in
recount)
  go 70_count "$PY" -B "$rc" count --out "$C2A_OUT" --tables "$tab"
  go 71_refit_1 "$PY" -B "$rc" refit --out "$C2A_OUT" --tables "$tab" --n 40 --seed 1
  go 72_refit_2 "$PY" -B "$rc" refit --out "$C2A_OUT" --tables "$tab" --n 40 --seed 2
  go 73_z "$PY" -B "$rc" z --out "$C2A_OUT" --tables "$tab"
  go 80_s11_refit "$PY" -B "$rc" s11 --out "$C2A_OUT" --tables "$tab" ;;
extra)
  go 74_count_sensitivity "$PY" -B "$C2A3/recount_sensitivity.py" "$C2A_OUT" "$TMPDIR/sens"
  go 75_rc_estimate "$PY" -B "$C2A3/rc_estimate.py" --tables "$tab"
  go 76_info_time "$PY" -B "$C2A3/info_time.py" --out "$C2A_OUT" --tables "$tab"
  go 77_threshold_scan "$PY" -B "$C2A3/threshold_scan.py" --out "$C2A_OUT" --tables "$tab"
  go 81_box_widen "$PY" -B "$C2A3/box_widen.py" --out "$C2A_OUT" --tables "$tab"
  go 82_ms_walls "$PY" -B "$C2A3/ms_walls.py" --out "$C2A_OUT" --tables "$tab" ;;
mis)
  go 78_m1_identity "$PY" -B "$C2A3/m1_identity.py" --out "$C2A_OUT" --tables "$tab"
  go 79_mis_visible "$PY" -B "$C2A3/mis_visible.py" --out "$C2A_OUT" --tables "$tab" ;;
final)
  go 90_final_tests_new "$PY" -B -m pytest -q -p no:cacheprovider "$C2A3/test_c2a3.py"
  go 90_final_tests_old "$PY" -B -m pytest -q -p no:cacheprovider "$C2A/test_c2a.py"
  go 90_frozen_check bash -c 'cd "$C1_REPO" && grep -E "^[0-9a-f]{64}  followups/" "$C1_RUN/09_rules_fixed.txt" | grep -v DESIGN_C2_v1.md | sha256sum -c && echo "RUN_SCOPE 차이 $(git diff e9b1d29 HEAD -- degradation-degeneracy | wc -l) 줄 · 작업 트리 $(git status --porcelain -- degradation-degeneracy | wc -l)"'
  go 90_large_sha bash -c 'cd "$C2A_OUT/.." && f="$C2A3/LARGE_OUTPUTS_SHA256.txt" && { echo "# 저장소에 넣지 않은 이번 산출 (스크래치 out/fit · out/mis) — sha256 · 크기. 푼 마디의 목록은 ../c2a_20261224/LARGE_OUTPUTS_SHA256.txt. 컨테이너가 사라지면 다시 만들어야 한다 (같은 사본 · 같은 고정 코드로)."
    find out/fit out/mis -type f ! -name "*.tmp*" | sort | while read -r x; do printf "%s  %s (%s B)\n" "$(sha256sum "$x" | cut -d" " -f1)" "$x" "$(stat -c %s "$x")"; done; } > "$f" && echo "$(($(wc -l < "$f") - 1)) 파일"' ;;
*) echo "모르는 순서: $1"; exit 2 ;;
esac
for p in "${pids[@]}"; do wait "$p" || bad=1; done
exit $bad
