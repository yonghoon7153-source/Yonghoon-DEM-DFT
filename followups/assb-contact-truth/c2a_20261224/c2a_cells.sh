#!/usr/bin/env bash
# C2a — 셀 넷을 프로세스 하나씩 (4 병렬) 돌린다. run_step.sh 안에서 부른다 (경비 하나가 나무 전체를 본다).
# 사용: c2a_cells.sh <nodes|check|mis> [--grid …]   ·   c2a_cells.sh fine   ·   종료 코드 = 자식 가운데 가장 큰 것
set -u
: "${C2A:?}" "${C2A_OUT:?}" "${PY:?}" "${C1_RUN:?}"
cmd="$1"; shift
step="${C1_STEP:-c2a_$cmd}"
pids=()
run() {  # <꼬리표> <인자…>
  local tag="$1"; shift
  C1_STEP="${step}_$tag" "$PY" -B "$C2A/c2a_nodes.py" "$@" --out "$C2A_OUT" > "$C1_RUN/${step}_$tag.stdout.log" 2> "$C1_RUN/${step}_$tag.stderr.log" &
  pids+=($!)
}
finish() { local rc=0 r p; for p in "${pids[@]}"; do wait "$p"; r=$?; [ "$r" -gt "$rc" ] && rc=$r; done; pids=(); return "$rc"; }
if [ "$cmd" = fine ]; then   # 정밀 묶음 — 메모리 때문에 3 병렬씩 (a 셋 → b 셋)
  for v in a b; do
    for t in s0 s0.5 s1; do run "${v}_$t" fine --variant "$v" --truth "$t"; done
    finish || exit $?
  done
  exit 0
fi
for wa in 10 0.1; do for sh in G05 G2; do run "${sh}_Wa$wa" "$cmd" --shape "$sh" --Wa "$wa" "$@"; done; done
finish
