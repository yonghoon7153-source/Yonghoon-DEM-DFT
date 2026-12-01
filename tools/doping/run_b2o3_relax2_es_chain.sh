#!/usr/bin/env bash
# =============================================================================
# run_b2o3_relax2_es_chain.sh — b2o3 B·O 배치 카드의 비준된 두 DFT 단계를 gabia GPU 에서 tmux 사슬 하나로 돌린다.
#   ① 개정 6 (D-2026-11-23-b2o3-bo-placement-amend6-relax2 · active) — 9 단계 2 번 후보 고정셀 이온 이완 셋
#      rx_FP_cfg0019 → rx_FB_cfg0015 → rx_Ffree_cfg0017 (카드 순서) · 실행기 run_force_check_scf.sh (e2d6f728 · 9 단계와 같은
#      GPU_EXCLUSIVE=1 MIN_FREE_MIB=45000) 를 슬롯 (q1_FP · q2_FB · q3_Ffree) 마다 한 번
#   ② 개정 7 (D-2026-12-01-b2o3-bo-placement-amend7-es · active) — 12a/12b 띠틈 · DOS/PDOS 셋 (9 단계 대표 이완 구조 그대로)
#      b2o3_bo_dft_es.py prepare (9 단계 폴더 · PP /data/work/pseudo) → check → 잡마다 run_sei_dft.sh (b99c3880 · 01_NONE · 04_NONE 표지 ·
#      QE_FROM_LDD=1 · gabia GPU pw.x · dos.x · projwfc.x) — es_FB_cfg0040 → es_FP_cfg0015 → es_Ffree_cfg0039 (계획 순서)
#   시작 조건: tmux WAIT_TMUX (기본 bsite_s2) 가 없고 nvidia-smi --query-compute-apps 가 프로세스 0 (조회 실패 = 기다림 · fail-closed) —
#   잡마다 다시 본다 · 대기 중 POLL_S (≥ 600 초) 마다 보고 상태가 바뀔 때만 (+ 6 시간마다) 시각 · 상태 한 줄을 남긴다.
#
#   bash run_b2o3_relax2_es_chain.sh --selftest     # 가짜 실행기 · 가짜 nvidia-smi · tmux 로 사슬 전체 (음성 경로 포함)
#   DRY_RUN=1 W=<worktree> bash run_b2o3_relax2_es_chain.sh   # 점검만 (지문 · 계획 · 잡 상태 · GPU · 디스크 · 원장) — 아무것도 안 돌린다
#   W=<worktree> bash run_b2o3_relax2_es_chain.sh   # tmux 안에서 (블록 c) — 로그 $CH/chain.log · 지금 상태 $CH/state.txt
#
# 규칙 (카드 · 결정 · 사용자 지시 그대로)
#   · 끝난 잡은 건너뛴다 — 이완: b2o3_bo_dft_relax2.py check --job 이 0 (판 고정 이완 출력 검사 통과) · 12: 02 · 03 · 05 · 06 출력에 JOB DONE ·
#     02 수렴 · gap.json · <잡>.pdos_tot.
#   · 실패하면 멈춘다 (STOP 파일 · 다음 잡을 안 띄운다) — 이완은 자동 재시도 없음 (카드에 규칙이 없다 · 실패 출력은 그대로 둔다).
#     12 는 GPU 메모리 부족 (출력의 out of memory · cudaErrorMemoryAllocation · ALLOC_FAILED) 으로 죽으면 그 잡을 같은 설정으로 한 번 다시
#     (죽은 출력은 <단계>.out.oom1 로 보존 · 표지 .oom_retry_used) · 또 죽으면 멈춘다 · 02 SCF 가 200 반복 안에 수렴 안 하면 03 이 돌기 전에
#     실행기를 세우고 멈춘다 (smearing · 믹싱을 안 바꾼다 — 사용자 결정) — 카드 개정 7 멈춤 규칙.
#   · 비용 — 원장 $CH/gpu_ledger.tsv (잡마다 벽시계 시작 · 끝 = GPU-h · GPU 한 장) · 누계 = 9 단계 실제 BASE_GPU_H + 원장 · 잡을 띄우기 전에
#     누계 + 그 잡 어림 (이완 EST_RELAX_H 49 h = 카드 '잡당 15–49 h' 위 끝 · 12 EST_ES_H 10 h = 카드 '12 어림 ≤ 30' ÷ 3) > CAP_GPU_H (230) 이면
#     띄우지 않고 STOP (카드: 넘으면 멈추고 다시 묻는다). 끊긴 잡 (드라이버가 죽은 사이) 은 출력의 마지막 쓰기 시각까지 센다.
#   · 값을 찍지 않는다 — 이 드라이버 · chain.log · state.txt 에는 시각 · 상태 · 잡 이름 · GPU-h · 디스크만. 실행기 로그 (relax_runner.log ·
#     es_runner.log) 는 실행기가 쓰는 그대로 (실패 꼬리 · 12 의 띠틈 결산 줄이 있을 수 있다) — 이 드라이버는 읽어서 띄우지 않는다.
#     도구 출력 (relax2 check · es prepare/check) 은 $CH/tools.log — 12 단계 출력 값은 거기 안 들어간다 (relax2 check 는 숫자를 가린다).
#   · 사용자가 멈추고 싶으면 $CH/STOP 을 만든다 (touch) — 도는 잡은 안 죽이고, 그 잡이 끝난 뒤 · 대기 중 다음 확인 때 멈춘다.
#
# ⛔ 이 드라이버가 못 하는 것
#   · 잡이 도는 중에 다른 GPU 프로세스가 올라오는 것은 막지 못한다 — 시작 때만 본다 (실행기 · 운영 규칙과 같다 · UMA 공존 예외
#     D-2026-12-01-gabia-uma-coexist-bsite-wad-u 는 B 자리 2 단계 옆만이라 이 사슬에는 없다).
#   · 비용 어림은 시작 전 판단이다 — 도는 잡이 어림보다 길어도 죽이지 않는다 (다음 잡 앞에서 원장으로 멈춘다).
#   · 값 (에너지 · 압력 · 띠틈) 을 보지 않는다 — 12 의 CBM ≤ VBM 멈춤 규칙은 판독 (b2o3_bo_dft_es.py read) 이 본다 (그래서 셋이 다 돌 수 있다).
#   · 판독하지 않는다 — 2 번 후보 판독 (b2o3_bo_dft_relax2.py read) · 12 판독 (es read) 은 잡이 끝난 뒤 사용자 블록으로.
#   · 실행기 · 도구를 고치지 않는다 (지문을 보고 다르면 시작하지 않는다).
# =============================================================================
set -u
_ST=${_ST:-0}                                            # selftest 안에서만 1
R=${R:-/data/work/runs/b2o3_bo_2026_11_09}
W=${W:-/data/work/wt_b2o3_chain}
PY=${PY:-/data/apps/miniforge3/envs/uma/bin/python}
C=${C:-$R/s9_v6}                                          # 9 단계 (읽기만)
X=${X:-$R/s9_relax2}                                      # 2 번 후보 이완 (블록 b 의 prepare 가 만든다)
E=${E:-$R/s12_es}                                         # 12 단계 (이 사슬이 prepare)
CH=${CH:-$R/chain_b2o3}                                   # 드라이버 상태 · 로그 · 원장
PSEUDO=${PSEUDO:-/data/work/pseudo}
BIN=${BIN:-/data/apps/qe-7.4.1-gpu/bin}                   # gabia GPU pw.x (9 단계 · B 자리 실행기 기록) · dos.x · projwfc.x (같은 bin)
WAIT_TMUX=${WAIT_TMUX:-bsite_s2}
POLL_S=${POLL_S:-600}
WATCH_S=${WATCH_S:-15}                                    # 12 잡 도는 중 02 SCF 미수렴 줄 확인 간격 (로그 안 남김)
KILL_GRACE_S=${KILL_GRACE_S:-10}
CAP_GPU_H=${CAP_GPU_H:-230}
BASE_GPU_H=${BASE_GPU_H:-100.72}                          # 9 단계 실제 (단일점 183 + 탐침 147 + 대표 이완 5713 분)
EST_RELAX_H=${EST_RELAX_H:-49}
EST_ES_H=${EST_ES_H:-10}
MIN_FREE_MIB=${MIN_FREE_MIB:-45000}
ES_MIN_FREE_MIB=${ES_MIN_FREE_MIB:-45000}
MIN_DISK_GB_RELAX=${MIN_DISK_GB_RELAX:-10}
MIN_DISK_GB_ES=${MIN_DISK_GB_ES:-60}                      # nscf 파동함수 (disk_io medium · 30 k × 388 밴드) ≈ 36–40 GB 고점 · 잡 끝에 지운다
MAX_BACKOFF=${MAX_BACKOFF:-6}
KEEP_WFC=${KEEP_WFC:-0}
DRY_RUN=${DRY_RUN:-0}
NVSMI=${NVSMI:-nvidia-smi}
TMUXB=${TMUXB:-tmux}
RUN_RELAX=${RUN_RELAX:-$W/tools/doping/run_force_check_scf.sh}
RUN_ES=${RUN_ES:-$W/tools/sei/run_sei_dft.sh}
R2=${R2:-$W/tools/doping/b2o3_bo_dft_relax2.py}
ES_TOOL=${ES_TOOL:-$W/tools/doping/b2o3_bo_dft_es.py}
FP_CHECK=${FP_CHECK:-1}
DEC_AM7=D-2026-12-01-b2o3-bo-placement-amend7-es
JOBS_R2="q1_FP:rx_FP_cfg0019 q2_FB:rx_FB_cfg0015 q3_Ffree:rx_Ffree_cfg0017"
JOBS_ES="es_FB_cfg0040 es_FP_cfg0015 es_Ffree_cfg0039"
#: 지문 — 판 고정 (카드 개정 5 · 6 · 7) + 이 사슬의 새 도구 · 이 파일 (worktree 상대 경로)
FP_LIST="0c3b7f51dbebff7ab9b818e165f0a4cf36a627a93efc878d2db04ff69b08cd0b  tools/doping/b2o3_bo_dft.py
872d91f7508ad21c3d67f373bee228bd894994b731a77f69525818db3a8967cf  tools/doping/b2o3_bo_readout.py
e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh
dfdb6e44708da203730629afae5521b4da1a7d87072744ce4d07b511669194f4  tools/doping/b2o3_bo_dft_es.py
b99c38808f0d7ffcccd840f45b5e5aa0a708972ffa319ac4e2fdb7cd84979750  tools/sei/run_sei_dft.sh
30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431  tools/sei/extract_gap.py
fa88469a8889af257316a756af887bf2e56fd3f8b850d98cb2a45ffee12e0b2c  tools/sei/qe_env.sh
697d1c01918cc5b1d00d7a4c02abfa8a14784104e3c9722648166ff06fe96657  tools/doping/b2o3_bo_dft_relax2.py"

ts() { date '+%m-%d %H:%M:%S'; }
log() { local l; l="[$(ts)] $*"; echo "$l"; [ "$DRY_RUN" = 1 ] || echo "$l" >> "$CH/chain.log"; }
state() { [ "$DRY_RUN" = 1 ] || echo "[$(ts)] $*" > "$CH/state.txt"; }
_mask() { sed -E 's/[-+]?([0-9]+\.?[0-9]*|\.[0-9]+)([eEdD][-+]?[0-9]+)?/…/g'; }
stop_chain() {   # $1 = 이유 · $2… = 사용자가 할 일 → STOP 파일 (DRY_RUN 이면 화면만) · 종료 3
  local why=$1; shift
  if [ "$DRY_RUN" != 1 ]; then
    { echo "STOP $(date '+%F %T')"; echo "이유: $why"; for l in "$@"; do echo "할 일: $l"; done
      echo "도구 기록 끝 (숫자 가림 · 자세히는 $CH/tools.log):"; tail -n 4 "$CH/tools.log" 2>/dev/null | _mask | sed 's/^/  /'
      echo "다시 걸기: 사용자가 정한 뒤 이 파일을 STOP.<날짜> 로 옮기고 (지우지 않는다) 블록 (c) 를 다시 붙여넣는다 — 끝난 잡은 건너뛴다"; } > "$CH/STOP"
  fi
  log "⛔ 멈춤 — $why"; state "멈춤 — $why"; exit 3
}
tool() { echo "=== [$(ts)] $*" >> "$CH/tools.log"; "$@" >> "$CH/tools.log" 2>&1; }
sha16() { sha256sum "$1" 2>/dev/null | cut -c1-16; }
fmt_h() { awk -v s="$1" 'BEGIN{printf "%.1f", s / 3600}'; }

# ── 원장 (GPU-h) ─────────────────────────────────────────────────────────────
LEDGER=$CH/gpu_ledger.tsv
used_h() { awk -v b="$BASE_GPU_H" '$1 == "end" {s += $5} END {printf "%.2f", b + s / 3600}' "$LEDGER" 2>/dev/null || echo "$BASE_GPU_H"; }
ledger() { [ "$DRY_RUN" = 1 ] || echo "$*" >> "$LEDGER"; }
job_outputs() { case $1 in relax2) ls "$X"/q*/relax/"$2"/scf.out 2>/dev/null ;; es) ls "$E/es/$2"/0[2-6]_*.out 2>/dev/null ;; esac; }
ledger_recover() {   # 'start' 뒤 'end' 가 없는 잡 (드라이버가 죽은 사이) → 그 잡 출력의 마지막 쓰기까지 센다
  [ -f "$LEDGER" ] || return 0
  local open t0 st jb f m newest secs
  open=$(awk '$1 == "start" {o[$3 " " $4] = $2} $1 == "end" {delete o[$3 " " $4]} END {for (k in o) print o[k], k}' "$LEDGER")
  [ -n "$open" ] || return 0
  while read -r t0 st jb; do
    if [ "$st" = relax2 ]; then f=$(ls -d "$X"/q*/relax/"$jb" 2>/dev/null | head -1); else f="$E/es/$jb"; fi
    [ -n "$f" ] && busy_in "$f" && { log "원장 — $jb 은 아직 도는 QE 프로세스가 있어 나중에 센다"; continue; }
    newest=0
    for f in $(job_outputs "$st" "$jb"); do m=$(stat -c %Y "$f" 2>/dev/null || echo 0); [ "$m" -gt "$newest" ] && newest=$m; done
    secs=0; [ "$newest" -gt "$t0" ] && secs=$((newest - t0))
    ledger "end $(date +%s) $st $jb $secs recovered"
    log "원장 — 끊긴 잡 $jb 을 출력 마지막 쓰기까지 $(fmt_h "$secs") h 로 셌다 (드라이버가 그 사이 죽었다)"
  done <<< "$open"
}
cost_ok() {   # $1 = 어림 h · $2 = 잡
  local u; u=$(used_h)
  awk -v u="$u" -v e="$1" -v c="$CAP_GPU_H" 'BEGIN {exit !(u + e <= c)}' && return 0
  stop_chain "비용 상한 — 누계 $u GPU-h + $2 어림 $1 h > $CAP_GPU_H GPU-h (카드 개정 7: 넘으면 멈추고 다시 묻는다)" \
             "상한을 다시 정할지 · 여기서 멈출지 사용자 결정 (원장 $LEDGER)"
}

# ── GPU · 디스크 ─────────────────────────────────────────────────────────────
gpu_state() {   # → free | busy:<상태> — 모르면 busy (fail-closed)
  local s rc raw n
  for s in $WAIT_TMUX; do
    $TMUXB has-session -t "$s" 2>/dev/null; rc=$?
    [ "$rc" = 0 ] && { echo "busy:tmux $s 있음"; return; }
    [ "$rc" = 1 ] || { echo "busy:tmux 조회 실패 ($rc)"; return; }
  done
  raw=$($NVSMI --query-compute-apps=pid --format=csv,noheader 2>/dev/null); rc=$?
  [ "$rc" = 0 ] || { echo "busy:nvidia-smi 조회 실패 ($rc)"; return; }
  n=$(printf '%s\n' "$raw" | grep -cvE '^[[:space:]]*$|[Nn]o running')
  [ "$n" = 0 ] || { echo "busy:GPU compute 프로세스 $n"; return; }
  echo free
}
wait_gpu() {   # $1 = 다음 잡
  local st last="" tl=0 now
  while :; do
    [ -e "$CH/STOP" ] && { log "STOP 파일이 있다 — 다음 잡 ($1) 을 띄우지 않고 멈춘다"; state "멈춤 — STOP 파일"; exit 3; }
    st=$(gpu_state)
    if [ "$st" = free ]; then [ -n "$last" ] && log "GPU 빔 — $1 차례"; return 0; fi
    [ "$DRY_RUN" = 1 ] && { log "(DRY_RUN) 지금 ${st#busy:} — 사슬이면 여기서 기다린다"; return 0; }
    now=$(date +%s)
    if [ "$st" != "$last" ] || [ $((now - tl)) -ge 21600 ]; then log "대기 — ${st#busy:} (다음 $1 · ${POLL_S} 초마다 본다)"; tl=$now; fi
    state "대기 — ${st#busy:} · 다음 $1"; last=$st
    sleep "$POLL_S"
  done
}
disk_ok() {   # $1 = 폴더 · $2 = 최소 GB · $3 = 잡
  local a; a=$(df -BG --output=avail "$1" 2>/dev/null | tail -1 | tr -dc 0-9)
  [ -n "$a" ] || stop_chain "디스크 여유를 못 읽었다 ($1)" "df -h $1 확인"
  [ "$a" -ge "$2" ] || stop_chain "디스크 여유 ${a} GB < ${2} GB ($1 · 다음 $3)" "자리를 만든 뒤 다시 건다"
}
kill_by_cwd() {   # $1 = 잡 폴더 — 이름 (pw.x) 이 아니라 작업 폴더로 우리 잡만 (CLAUDE.md)
  local x c
  for x in $(pgrep -x pw.x; pgrep -x dos.x; pgrep -x projwfc.x; pgrep -x mpirun); do
    c=$(readlink "/proc/$x/cwd" 2>/dev/null)
    case "$c" in "$1"|"$1"/*) kill "$x" 2>/dev/null && log "  세움 $x ($(basename "$c"))" ;; esac
  done
}

busy_in() {   # $1 = 잡 폴더 — 거기서 도는 QE 프로세스가 있나 (드라이버가 죽은 사이 남은 고아 — 실패로 읽지 않는다)
  local x c
  for x in $(pgrep -x pw.x; pgrep -x dos.x; pgrep -x projwfc.x); do
    c=$(readlink "/proc/$x/cwd" 2>/dev/null)
    case "$c" in "$1"|"$1"/*) return 0 ;; esac
  done
  return 1
}
wait_orphan() {   # $1 = 잡 폴더 · $2 = 잡 — 끝날 때까지 기다린 뒤 원장을 다시 센다
  local said=0
  while busy_in "$1"; do
    [ "$said" = 0 ] && log "$2 — 잡 폴더에서 아직 도는 QE 프로세스가 있다 (드라이버 밖 · 고아) — 끝나기를 기다린다"; said=1
    [ "$DRY_RUN" = 1 ] && return 0
    state "대기 — $2 의 고아 QE 프로세스가 끝나기를"
    sleep "$POLL_S"
  done
  [ "$said" = 1 ] && ledger_recover
  return 0
}

# ── 2 번 후보 이완 ───────────────────────────────────────────────────────────
r2_state() { tool "$PY" "$R2" check --plan "$X/relax2_plan.json" --job "$1"; }   # 0 완료 · 3 대기 · 4 문제 · 그 밖 = 결속 실패
run_relax2() {
  local sj slot job rc rr t0 secs boff
  for sj in $JOBS_R2; do
    slot=${sj%%:*}; job=${sj##*:}; boff=0
    while :; do
      wait_orphan "$X/$slot/relax/$job" "$job"
      r2_state "$job"; rc=$?
      case $rc in
        0) log "$job 완료 — 건너뜀"; break ;;
        3) ;;
        4) stop_chain "$job 출력이 판 고정 이완 출력 검사에 걸린다 (실패 · 미수렴 · 끊김 — 출력은 그대로 둔다)" \
                      "문제 목록: $PY $R2 check --plan $X/relax2_plan.json --job $job (숫자 가림)" \
                      "카드에 이완 자동 재시도 규칙이 없다 — 다시 돌릴지 사용자 결정 (그러면 scf.out → scf.out.rejected.N 으로 옮긴 뒤)" ;;
        *) stop_chain "2 번 후보 계획 결속 실패 (relax2 check 종료코드 $rc)" "$CH/tools.log 끝을 본다" ;;
      esac
      wait_gpu "$job"
      fp_ok
      cost_ok "$EST_RELAX_H" "$job"
      disk_ok "$X" "$MIN_DISK_GB_RELAX" "$job"
      if [ "$DRY_RUN" = 1 ]; then log "(DRY_RUN) $job 대기 — 띄우지 않는다"; break; fi
      log "▶ $job 시작 (2 번 후보 이완 · 슬롯 $slot · 누계 $(used_h) GPU-h · 어림 ≤ $EST_RELAX_H h)"
      state "도는 중 — $job (2 번 후보 이완 · $(date '+%m-%d %H:%M') 시작)"
      t0=$(date +%s); ledger "start $t0 relax2 $job"
      GPU_EXCLUSIVE=1 MIN_FREE_MIB=$MIN_FREE_MIB bash "$RUN_RELAX" "$X/$slot/relax" >> "$X/relax_runner.log" 2>&1; rr=$?
      secs=$(( $(date +%s) - t0 ))
      if [ ! -e "$X/$slot/relax/$job/scf.out" ]; then
        ledger "end $(date +%s) relax2 $job $secs not_started"
        [ "$rr" = 0 ] || stop_chain "$job — 실행기가 pw.x 를 띄우지 않고 끝났다 (종료코드 $rr · 사전 점검)" "$X/relax_runner.log 끝 (점검 줄) 을 본다"
        boff=$((boff + 1))
        [ "$boff" -ge "$MAX_BACKOFF" ] && stop_chain "$job — 실행기가 $boff 번 연속 물러났다 (GPU 확인 · 잠금)" "GPU · /tmp/force_check_scf.lock 을 본다"
        log "$job — 실행기가 물러났다 (GPU 확인 · 잠금 · $boff/$MAX_BACKOFF) — 다시 기다린다"; continue
      fi
      r2_state "$job"; rc=$?
      ledger "end $(date +%s) relax2 $job $secs rc$rc"
      [ "$rc" = 0 ] || stop_chain "$job 실패 — 출력이 완료가 아니다 (check 종료코드 $rc · 실행기 $rr · $(fmt_h "$secs") h)" \
                                  "문제 목록: $PY $R2 check --plan $X/relax2_plan.json --job $job (숫자 가림)" \
                                  "카드에 이완 자동 재시도 규칙이 없다 — 사용자 결정"
      log "✓ $job 완료 ($(fmt_h "$secs") h · 누계 $(used_h) GPU-h)"
      break
    done
  done
}

# ── 12a/12b ──────────────────────────────────────────────────────────────────
is_oom() { grep -aqiE "out.?of.?memory|cudaErrorMemoryAllocation|ALLOC_FAILED|insufficient[^[:cntrl:]]*memory" "$1"; }
es_state() {   # → done | pending | fail:<단계>:<oom|scfnc|other|nogap|nopdos>
  local d="$E/es/$1" s
  if [ -f "$d/02_scf.out" ] && grep -aq "convergence NOT achieved" "$d/02_scf.out"; then echo "fail:02_scf:scfnc"; return; fi
  for s in 02_scf 03_nscf_gap 05_dos 06_projwfc; do
    [ -f "$d/$s.out" ] || { echo pending; return; }
    if ! grep -aq "JOB DONE" "$d/$s.out"; then
      if is_oom "$d/$s.out"; then echo "fail:$s:oom"; else echo "fail:$s:other"; fi; return
    fi
  done
  [ -s "$d/gap.json" ] || { echo "fail:03_nscf_gap:nogap"; return; }
  [ -f "$d/$1.pdos_tot" ] || { echo "fail:06_projwfc:nopdos"; return; }
  echo done
}
_snap() { local d="$E/es/$1" s; for s in 02_scf 03_nscf_gap 05_dos 06_projwfc; do stat -c "%n %s %Y" "$d/$s.out" 2>/dev/null; done; }
run_es_job() {   # $1 = 잡 → RR (실행기 종료코드) · 02 미수렴 줄을 보면 03 이 돌기 전에 실행기를 세운다
  local job=$1 d="$E/es/$1" pid
  ( exec setsid env QE_FROM_LDD=1 PW="$BIN/pw.x" QE="$BIN/pw.x" DOSX="$BIN/dos.x" PROJ="$BIN/projwfc.x" \
         SEI_MIN_FREE_MIB="$ES_MIN_FREE_MIB" SEI_VRAM_WAIT_S=600 SEI_VRAM_POLL_S=60 WORK="$E/es" \
         bash "$RUN_ES" "$job" >> "$E/es_runner.log" 2>&1 ) &
  pid=$!
  while kill -0 "$pid" 2>/dev/null; do
    if [ -f "$d/02_scf.out" ] && grep -aq "convergence NOT achieved" "$d/02_scf.out"; then
      log "$job — 02 SCF 미수렴 줄 → 실행기를 세운다 (03 을 안 돌린다 · 카드 개정 7 멈춤 규칙)"
      kill -TERM -- "-$pid" 2>/dev/null; sleep "$KILL_GRACE_S"; kill -KILL -- "-$pid" 2>/dev/null
      kill_by_cwd "$d"; break
    fi
    sleep "$WATCH_S"
  done
  wait "$pid" 2>/dev/null; RR=$?
}
run_es() {
  local job d st step kind rc boff t0 secs before
  log "== 12a/12b (개정 7) — 결정 · 2 번 후보 계획 다시 결속"
  tool "$PY" "$R2" check --plan "$X/relax2_plan.json" --decision "$DEC_AM7"; rc=$?
  [ "$rc" = 0 ] || stop_chain "개정 7 결정이 active 가 아니거나 2 번 후보 계획 결속 실패 (종료코드 $rc)" "$CH/tools.log 끝을 본다"
  if [ ! -e "$E/es_plan.json" ]; then
    [ -e "$E" ] && stop_chain "$E 가 있는데 es_plan.json 이 없다 (반쯤 만든 폴더)" "안을 본 뒤 옮기고 (지우지 않는다) 다시 건다"
    [ "$DRY_RUN" = 1 ] && { log "(DRY_RUN) 12 단계 prepare 는 이완 셋 뒤 사슬이 한다 — $E 아직 없음 (정상)"; return 0; }
    tool "$PY" "$ES_TOOL" prepare --stage9 "$C" --pseudo_dir "$PSEUDO" --out_dir "$E" \
      || stop_chain "12 단계 prepare 실패 (9 단계 사슬 · 이완 출력 · 구조 · PP)" "$CH/tools.log 끝을 본다"
    log "12 단계 prepare 통과 — es_plan.json $(sha16 "$E/es_plan.json") (9 단계 폴더 $C · PP $PSEUDO)"
  fi
  tool "$PY" "$ES_TOOL" check --plan "$E/es_plan.json" || stop_chain "12 단계 check 실패 (계획 · 9 단계 사슬 · PP · 입력 바이트)" "$CH/tools.log 끝을 본다"
  for job in $JOBS_ES; do
    d="$E/es/$job"; boff=0
    [ -d "$d" ] && [ -f "$d/01_NONE.json" ] && [ -f "$d/04_NONE.json" ] || stop_chain "$d — 잡 폴더 · 01_NONE · 04_NONE 표지가 없다 (계획과 다른 잡)" "es_plan.json 을 본다"
    while :; do
      wait_orphan "$d" "$job"
      st=$(es_state "$job")
      case $st in
        done) log "$job 완료 — 건너뜀"; break ;;
        pending) ;;
        fail:*:scfnc) stop_chain "$job — 02 SCF 가 200 반복 안에 수렴하지 않았다 (카드: smearing · 믹싱을 바꾸지 않고 멈춘다 · 사용자 결정)" "출력은 그대로 있다" ;;
        fail:*:oom)
          step=${st#fail:}; step=${step%%:*}
          [ -e "$d/.oom_retry_used" ] && stop_chain "$job — GPU 메모리 부족 두 번째 ($step · 카드: 한 번 다시 · 또 죽으면 멈추고 묻는다)" "보존본 $d/*.oom1 · 사용자 결정"
          [ "$DRY_RUN" = 1 ] && { log "(DRY_RUN) $job — $step 메모리 부족 출력 (사슬이면 보존하고 한 번 다시)"; break; }
          mv "$d/$step.out" "$d/$step.out.oom1" && date '+%F %T' > "$d/.oom_retry_used" \
            || stop_chain "$job — 메모리 부족 출력을 보존해 옮기지 못했다" "권한 · 디스크를 본다"
          log "$job — $step GPU 메모리 부족 → $step.out.oom1 로 보존 · 같은 설정으로 한 번 다시 (카드 개정 7)" ;;
        fail:*)
          stop_chain "$job — ${st#fail:} (메모리 부족이 아닌 실패 · 출력은 그대로)" "출력 상태: 02 · 03 · 05 · 06 의 JOB DONE · gap.json · pdos — 원인 확인 뒤 사용자 결정" ;;
      esac
      wait_gpu "$job"
      fp_ok
      cost_ok "$EST_ES_H" "$job"
      disk_ok "$E" "$MIN_DISK_GB_ES" "$job"
      tool "$PY" "$ES_TOOL" check --plan "$E/es_plan.json" || stop_chain "12 단계 check 실패 ($job 앞)" "$CH/tools.log 끝을 본다"
      if [ "$DRY_RUN" = 1 ]; then log "(DRY_RUN) $job 대기 — 띄우지 않는다"; break; fi
      before=$(_snap "$job")
      log "▶ $job 시작 (12a/12b · 누계 $(used_h) GPU-h · 어림 ≤ $EST_ES_H h)"
      state "도는 중 — $job (12a/12b · $(date '+%m-%d %H:%M') 시작)"
      t0=$(date +%s); ledger "start $t0 es $job"
      run_es_job "$job"
      secs=$(( $(date +%s) - t0 ))
      ledger "end $(date +%s) es $job $secs rc$RR"
      if [ "$(_snap "$job")" = "$before" ]; then
        [ "$RR" = 0 ] || stop_chain "$job — 실행기가 아무 단계도 띄우지 않고 끝났다 (종료코드 $RR · QE 환경)" "$E/es_runner.log 앞쪽 (환경 줄) 을 본다"
        boff=$((boff + 1))
        [ "$boff" -ge "$MAX_BACKOFF" ] && stop_chain "$job — 실행기가 $boff 번 연속 물러났다 (VRAM · 호스트 메모리 · 잠금)" "GPU · 메모리를 본다"
        log "$job — 실행기가 물러났다 ($boff/$MAX_BACKOFF) — 다시 기다린다"; continue
      fi
      boff=0
      st=$(es_state "$job")
      if [ "$st" = done ]; then
        log "✓ $job 완료 ($(fmt_h "$secs") h · 누계 $(used_h) GPU-h)"
        if [ "$KEEP_WFC" != 1 ]; then
          rm -f "$d"/tmp/"$job".save/wfc*.dat "$d"/tmp/"$job".wfc* 2>/dev/null
          log "  $job 파동함수 지움 (06 projwfc 끝 · pdos 있음 · 밀도 · xml 은 둔다)"
        fi
        break
      fi
      log "$job — 이번 실행 뒤 상태 ${st} — 규칙대로 다시 본다"
    done
  done
}

# ── 점검 · 본체 ──────────────────────────────────────────────────────────────
fp_ok() {   # 잡마다 다시 — 사슬이 도는 동안 worktree 가 바뀌면 (git checkout 등) 다음 잡을 띄우지 않는다
  [ "$FP_CHECK" = 1 ] || return 0
  ( cd "$W" 2>/dev/null && printf '%s\n' "$FP_LIST" | sha256sum -c --quiet - ) >/dev/null 2>&1 \
    || stop_chain "도구 · 실행기 지문이 이 판과 다르다 ($W)" "블록 (a) 의 지문 확인을 다시 — worktree 가 올린 커밋이어야 한다 · 사슬이 도는 동안 이 worktree 를 바꾸지 않는다"
}
preflight() {
  local b
  [ -x "$PY" ] || stop_chain "파이썬 $PY 가 없다" "PY=<uma env python>"
  fp_ok
  for b in pw.x dos.x projwfc.x; do [ -x "$BIN/$b" ] || stop_chain "$BIN/$b 가 없다 (실행 파일)" "BIN=<QE GPU bin>"; done
  if [ "$_ST" != 1 ]; then
    ldd "$BIN/pw.x" 2>/dev/null | grep -q "not found" && stop_chain "ldd $BIN/pw.x — 못 찾는 라이브러리" "ldd 확인"
  fi
  [ -f "$X/relax2_plan.json" ] || stop_chain "$X/relax2_plan.json 이 없다" "블록 (b) (prepare) 를 먼저"
  [ -d "$C" ] || stop_chain "9 단계 폴더 $C 가 없다" "C=<9 단계 폴더>"
}

main() {
  if [ "$POLL_S" -lt 600 ] 2>/dev/null && [ "$_ST" != 1 ]; then echo "⛔ POLL_S=$POLL_S < 600 — 10 분보다 자주 보지 않는다"; exit 2; fi
  mkdir -p "$CH" || { echo "⛔ $CH 를 못 만든다"; exit 2; }
  exec 8>"$CH/.lock" || { echo "⛔ 잠금 파일 $CH/.lock 를 못 연다"; exit 2; }
  flock -n 8 || { echo "[$(ts)] 이미 도는 드라이버가 있다 (flock $CH/.lock) — 이 실행은 그냥 끝낸다"; exit 0; }
  if [ -e "$CH/STOP" ]; then log "STOP 파일이 있다 ($CH/STOP) — 시작하지 않는다 (사용자 결정 뒤 STOP.<날짜> 로 옮기고 다시)"; exit 3; fi
  if [ -e "$CH/DONE" ]; then log "DONE 파일이 있다 — 이 사슬은 이미 끝났다"; exit 0; fi
  [ -f "$LEDGER" ] || ledger "# 원장 — 9 단계 실제 ${BASE_GPU_H} GPU-h 가 바탕 · 줄: start <epoch> <단계> <잡> / end <epoch> <단계> <잡> <초> <결과> · 상한 ${CAP_GPU_H}"
  log "== 사슬 시작 $([ "$DRY_RUN" = 1 ] && echo '(DRY_RUN — 아무것도 안 돌린다)') · 누계 $(used_h) GPU-h / 상한 $CAP_GPU_H · 기다림 tmux [$WAIT_TMUX] + GPU compute 0"
  preflight
  ledger_recover
  log "== 2 번 후보 이완 셋 (개정 6) — 순서 F_P → F_B → F_free"
  run_relax2
  run_es
  if [ "$DRY_RUN" = 1 ]; then log "(DRY_RUN) 끝 — 아무것도 안 돌렸다"; exit 0; fi
  date '+%F %T' > "$CH/DONE"
  log "== 끝 — 2 번 후보 이완 셋 · 12a/12b 셋 · 누계 $(used_h) GPU-h · 판독은 사용자 블록 (relax2 read · es read)"
  state "끝 — 판독 블록 차례"
}

# ── --selftest ───────────────────────────────────────────────────────────────
_selftest() {
  local n=0 f=0 me
  me=$(readlink -f "$0")
  T=$(mktemp -d)                                           # 전역 (EXIT 덫이 쓴다)
  trap "rm -rf '$T'" EXIT                                   # 값을 지금 펼친다 (함수가 끝난 뒤 EXIT 때 T 가 없어도)
  _ok() { if eval "$2"; then n=$((n + 1)); echo "  ✓ $1"; else f=$((f + 1)); echo "  ✗ $1"; fi; }
  mkdir -p "$T/bin" "$T/qe"
  for b in pw.x dos.x projwfc.x; do printf '#!/bin/sh\nexit 0\n' > "$T/qe/$b"; chmod +x "$T/qe/$b"; done
  # 가짜 nvidia-smi · tmux
  cat > "$T/bin/nvsmi" <<'EOS'
#!/bin/bash
[ -f "$SIM/gpu_rc" ] && exit "$(cat "$SIM/gpu_rc")"
cat "$SIM/gpu_apps" 2>/dev/null; exit 0
EOS
  cat > "$T/bin/tmux" <<'EOS'
#!/bin/bash
[ "$1" = has-session ] && { [ -e "$SIM/tmux_$3" ] && exit 0 || exit 1; }
exit 1
EOS
  # 가짜 relax2 도구 (check --job: scf.out 없음 3 · GOOD 0 · 그 밖 4 · --decision: SIM/dec_rc)
  cat > "$T/bin/r2.sh" <<'EOS'
#!/bin/bash
plan=""; job=""; dec=""
while [ $# -gt 0 ]; do case $1 in --plan) plan=$2; shift;; --job) job=$2; shift;; --decision) dec=$2; shift;; esac; shift; done
X=$(dirname "$plan"); [ -f "$plan" ] || exit 1
[ -n "$dec" ] && exit "$(cat "$SIM/dec_rc" 2>/dev/null || echo 0)"
o=$(ls "$X"/q*/relax/"$job"/scf.out 2>/dev/null | head -1)
[ -n "$o" ] || exit 3
grep -q GOOD "$o" && exit 0
echo "  - Final energy -7.42 ≠ 마지막 '!' -7.38"; exit 4
EOS
  cat > "$T/bin/es.sh" <<'EOS'
#!/bin/bash
cmd=$1; shift; out=""; plan=""
while [ $# -gt 0 ]; do case $1 in --out_dir) out=$2; shift;; --plan) plan=$2; shift;; esac; shift; done
echo "$cmd" >> "$SIM/es_calls"
if [ "$cmd" = prepare ]; then
  [ -e "$out/es_plan.json" ] && exit 1
  for j in es_FB_cfg0040 es_FP_cfg0015 es_Ffree_cfg0039; do mkdir -p "$out/es/$j/tmp/$j.save"; : > "$out/es/$j/01_NONE.json"; : > "$out/es/$j/04_NONE.json"; done
  echo '{}' > "$out/es_plan.json"; exit 0
fi
exit "$(cat "$SIM/escheck_rc" 2>/dev/null || echo 0)"
EOS
  # 가짜 이완 실행기 — SIM/relax_mode: good · bad · none (물러남 rc 0) · env (rc 2 · 출력 없음)
  cat > "$T/bin/relax_runner.sh" <<'EOS'
#!/bin/bash
echo "relax $1" >> "$SIM/runner_calls"
m=$(cat "$SIM/relax_mode" 2>/dev/null || echo good)
d=$(ls -d "$1"/*/ | head -1)
case $m in none) exit 0;; env) exit 2;; esac
[ -f "$d/scf.out" ] && grep -q GOOD "$d/scf.out" && exit 0
sleep 0.2; [ "$m" = good ] && echo GOOD > "$d/scf.out" || echo BAD > "$d/scf.out"; exit 0
EOS
  # 가짜 12 실행기 — SIM/es_mode: good · oom03 (첫 번만) · oomoom (늘) · scfnc · other · none
  cat > "$T/bin/es_runner.sh" <<'EOS'
#!/bin/bash
j=$1; d=$WORK/$j; m=$(cat "$SIM/es_mode" 2>/dev/null || echo good)
echo "es $j $m" >> "$SIM/runner_calls"
[ "$m" = none ] && exit 0
cd "$d" || exit 1
step() { [ -f "$1.out" ] && grep -q "JOB DONE" "$1.out" && return 0; sleep 0.2; printf '%s\n   JOB DONE.\n' "$2" > "$1.out"; }
if [ "$m" = scfnc ]; then printf '     convergence NOT achieved after 200 iterations: stopping\n   JOB DONE.\n' > 02_scf.out; echo started > 03_nscf_gap.out; sleep 90; exit 0; fi
step 02_scf "     convergence has been achieved in  15 iterations"
if [ "$m" = oomoom ] || { [ "$m" = oom03 ] && [ ! -f 03_nscf_gap.out.oom1 ]; }; then
  printf 'Accelerator Fatal Error: call to cuMemAlloc returned error 2 (CUDA_ERROR_OUT_OF_MEMORY): Out of memory\n' > 03_nscf_gap.out; exit 0; fi
[ "$m" = other ] && { printf 'Error in routine c_bands (1): too many bands are not converged\n' > 03_nscf_gap.out; exit 0; }
step 03_nscf_gap " highest occupied, lowest unoccupied level"
echo '{"gap": 1}' > gap.json
step 05_dos "DOS"; step 06_projwfc "PROJWFC"; : > "$j.pdos_tot"; : > "tmp/$j.save/wfc1.dat"
exit 0
EOS
  chmod +x "$T"/bin/*
  # 사례마다 새 판 — 환경
  mk() {   # $1 = 이름 → 새 R 트리 · SIM
    local r="$T/$1"
    mkdir -p "$r/sim" "$r/s9_v6"
    for sj in $JOBS_R2; do mkdir -p "$r/s9_relax2/${sj%%:*}/relax/${sj##*:}"; : > "$r/s9_relax2/${sj%%:*}/relax/${sj##*:}/scf.in"; done
    echo '{}' > "$r/s9_relax2/relax2_plan.json"
    echo "$r"
  }
  runc() {   # $1 = R · 나머지 VAR=값 → 드라이버 종료코드 (출력은 R/out.txt)
    local r=$1; shift
    env _ST=1 R="$r" W="$T" C="$r/s9_v6" X="$r/s9_relax2" E="$r/s12_es" CH="$r/chain" BIN="$T/qe" PY=/bin/bash \
        R2="$T/bin/r2.sh" ES_TOOL="$T/bin/es.sh" RUN_RELAX="$T/bin/relax_runner.sh" RUN_ES="$T/bin/es_runner.sh" \
        NVSMI="$T/bin/nvsmi" TMUXB="$T/bin/tmux" FP_CHECK=0 POLL_S=1 WATCH_S=1 MIN_DISK_GB_RELAX=0 MIN_DISK_GB_ES=0 \
        MAX_BACKOFF=2 KILL_GRACE_S=1 SIM="$r/sim" "$@" timeout 150 bash "$me" > "$r/out.txt" 2>&1
  }
  calls() { local c; c=$(grep -c "$2" "$1/sim/runner_calls" 2>/dev/null); echo "${c:-0}"; }

  local r rc
  r=$(mk ok); runc "$r"; rc=$?
  _ok "양성: 사슬 전체 — 이완 셋 (카드 순서) → 12 prepare → 12 셋 → DONE" \
      "[ $rc = 0 ] && [ -f $r/chain/DONE ] && [ \"\$(grep -o 'relax [^ ]*' $r/sim/runner_calls | sed 's#.*/s9_relax2/##' | tr '\n' ' ')\" = 'q1_FP/relax q2_FB/relax q3_Ffree/relax ' ] && [ \$(calls $r '^es ') = 3 ]"
  _ok "양성: 원장 — 잡 여섯 end 줄 · 누계가 바탕 100.72 위" "[ \$(grep -c '^end ' $r/chain/gpu_ledger.tsv) = 6 ]"
  _ok "양성: 12 끝난 잡의 파동함수 (wfc*.dat) 를 지운다 · pdos 는 둔다" "[ ! -e $r/s12_es/es/es_FB_cfg0040/tmp/es_FB_cfg0040.save/wfc1.dat ] && [ -f $r/s12_es/es/es_FB_cfg0040/es_FB_cfg0040.pdos_tot ]"
  _ok "양성: 사슬 로그 · 상태에 값 (eV · Ry · kbar · GPa · VBM · CBM · gap) 이 없다" "! grep -aqE '\\beV\\b|\\bRy\\b|kbar|GPa|VBM|CBM|\\bgap\\b' $r/chain/chain.log $r/chain/state.txt"
  local e0; e0=$(wc -l < "$r/sim/es_calls"); runc "$r" ; rc=$?
  _ok "양성: DONE 있으면 다시 걸어도 아무것도 안 돈다 (실행기 · 도구 호출 0)" "[ $rc = 0 ] && [ \$(wc -l < $r/sim/runner_calls) = 6 ] && [ \$(wc -l < $r/sim/es_calls) = $e0 ]"
  rm -f "$r/chain/DONE"; runc "$r"; rc=$?
  _ok "양성: 끝난 잡은 건너뛴다 (DONE 을 지우고 다시 → 실행기 호출 0 · prepare 다시 안 함)" "[ $rc = 0 ] && [ \$(wc -l < $r/sim/runner_calls) = 6 ] && [ \$(grep -c prepare $r/sim/es_calls) = 1 ]"

  r=$(mk wait); : > "$r/sim/tmux_bsite_s2"; echo "123" > "$r/sim/gpu_apps"
  ( sleep 3; rm -f "$r/sim/tmux_bsite_s2"; sleep 3; : > "$r/sim/gpu_apps" ) &
  runc "$r"; rc=$?; wait
  _ok "양성: bsite_s2 가 있으면 기다리고 · 없어져도 GPU compute 가 있으면 또 기다리고 · 둘 다 비면 시작" \
      "[ $rc = 0 ] && grep -q '대기 — tmux bsite_s2 있음' $r/chain/chain.log && grep -q '대기 — GPU compute 프로세스 1' $r/chain/chain.log && [ -f $r/chain/DONE ]"
  r=$(mk nvfail); echo 9 > "$r/sim/gpu_rc"; ( sleep 3; rm -f "$r/sim/gpu_rc" ) &
  runc "$r"; rc=$?; wait
  _ok "⛔음성: nvidia-smi 조회 실패 → 비었다고 읽지 않고 기다린다 (fail-closed)" "grep -q 'nvidia-smi 조회 실패 (9)' $r/chain/chain.log && [ -f $r/chain/DONE ]"
  r=$(mk tmuxfail); printf '#!/bin/bash\nexit 127\n' > "$T/bin/tmux127"; chmod +x "$T/bin/tmux127"
  runc "$r" TMUXB="$T/bin/tmux127" POLL_S=1 & local dp=$!; sleep 4; : > "$r/chain/STOP"; wait $dp; rc=$?; wait
  _ok "⛔음성: tmux 조회 실패 (127) → 기다린다 · 대기 중 STOP 파일 → 멈춤" "[ $rc = 3 ] && grep -q 'tmux 조회 실패 (127)' $r/chain/chain.log && [ ! -e $r/sim/runner_calls ]"

  r=$(mk bad); echo bad > "$r/sim/relax_mode"; runc "$r"; rc=$?
  _ok "⛔음성: 이완 출력이 검사에 걸린다 → STOP · 다음 잡 안 띄움 · 자동 재시도 없음" \
      "[ $rc = 3 ] && grep -q 'rx_FP_cfg0019 실패' $r/chain/STOP && [ \$(wc -l < $r/sim/runner_calls) = 1 ]"
  _ok "양성: STOP 파일의 도구 기록 꼬리는 숫자를 가린다" "grep -q 'Final energy … ≠' $r/chain/STOP && ! grep -q '7\\.42' $r/chain/STOP"
  echo good > "$r/sim/relax_mode"; runc "$r"; rc=$?
  _ok "⛔음성: STOP 파일이 있으면 다시 걸어도 시작하지 않는다" "[ $rc = 3 ] && [ \$(wc -l < $r/sim/runner_calls) = 1 ]"
  mv "$r/chain/STOP" "$r/chain/STOP.1"; runc "$r"; rc=$?
  _ok "⛔음성: 실패 출력이 남은 잡은 다시 걸어도 돌리지 않고 멈춘다 (덮지 않는다)" "[ $rc = 3 ] && [ \$(wc -l < $r/sim/runner_calls) = 1 ] && grep -q '검사에 걸린다' $r/chain/STOP"

  r=$(mk stop0); for sj in $JOBS_R2; do echo GOOD > "$r/s9_relax2/${sj%%:*}/relax/${sj##*:}/scf.out"; done; mkdir -p "$r/chain"; echo x > "$r/chain/STOP"; runc "$r"; rc=$?
  _ok "⛔음성: STOP 파일이 있으면 이완이 다 끝난 판이라도 12 prepare 를 포함해 아무것도 안 한다" "[ $rc = 3 ] && [ ! -e $r/sim/es_calls ] && [ ! -e $r/sim/runner_calls ]"
  r=$(mk cost); runc "$r" BASE_GPU_H=200; rc=$?
  _ok "⛔음성: 비용 — 누계 200 + 이완 어림 49 > 230 → 첫 잡 전에 STOP · 실행기 호출 0" "[ $rc = 3 ] && grep -q '비용 상한' $r/chain/STOP && [ ! -e $r/sim/runner_calls ]"
  r=$(mk cost2); mkdir -p "$r/chain"; printf '# 원장\nstart 1 relax2 rx_FP_cfg0019\nend 2 relax2 rx_FP_cfg0019 144000 rc0\n' > "$r/chain/gpu_ledger.tsv"
  echo GOOD > "$r/s9_relax2/q1_FP/relax/rx_FP_cfg0019/scf.out"; runc "$r"; rc=$?
  _ok "⛔음성: 비용 — 원장의 첫 잡 40 h + 둘째 어림 49 + 바탕 100.72 > 230? (189.7 ≤ 230 → 돈다) · CAP 180 이면 둘째 앞에서 멈춘다" "[ $rc = 0 ]"
  r=$(mk cost3); mkdir -p "$r/chain"; printf 'end 2 relax2 rx_FP_cfg0019 144000 rc0\n' > "$r/chain/gpu_ledger.tsv"
  echo GOOD > "$r/s9_relax2/q1_FP/relax/rx_FP_cfg0019/scf.out"; runc "$r" CAP_GPU_H=180; rc=$?
  _ok "⛔음성: 비용 — 상한 180 · 누계 140.7 + 49 > 180 → 둘째 잡 (rx_FB_cfg0015) 앞에서 STOP" "[ $rc = 3 ] && grep -q 'rx_FB_cfg0015 어림 49' $r/chain/STOP && [ ! -e $r/sim/runner_calls ]"
  r=$(mk recov); mkdir -p "$r/chain"; t0=$(( $(date +%s) - 7200 )); printf 'start %s relax2 rx_FP_cfg0019\n' "$t0" > "$r/chain/gpu_ledger.tsv"
  echo GOOD > "$r/s9_relax2/q1_FP/relax/rx_FP_cfg0019/scf.out"; touch -d "@$((t0 + 3600))" "$r/s9_relax2/q1_FP/relax/rx_FP_cfg0019/scf.out"; runc "$r" CAP_GPU_H=150.8; rc=$?
  _ok "양성: 원장 — 끊긴 잡 (start 뿐) 은 출력 마지막 쓰기까지 (1 h) 센다 → 누계 101.72 + 49 = 150.72 ≤ 150.8 이라 둘째 잡이 돈다" \
      "grep -q 'end .* relax2 rx_FP_cfg0019 3600 recovered' $r/chain/gpu_ledger.tsv && grep -q '▶ rx_FB_cfg0015' $r/chain/chain.log"
  r=$(mk boff); echo none > "$r/sim/relax_mode"; runc "$r"; rc=$?
  _ok "⛔음성: 실행기가 계속 물러난다 (출력 없음 · 종료 0) → MAX_BACKOFF 번 뒤 STOP" "[ $rc = 3 ] && grep -q '연속 물러났다' $r/chain/STOP && [ \$(calls $r relax) = 2 ]"
  r=$(mk envfail); echo env > "$r/sim/relax_mode"; runc "$r"; rc=$?
  _ok "⛔음성: 실행기가 출력 없이 오류로 끝났다 (종료 2) → 바로 STOP (기다림으로 읽지 않는다)" "[ $rc = 3 ] && grep -q '종료코드 2' $r/chain/STOP && [ \$(calls $r relax) = 1 ]"

  r=$(mk oom); echo oom03 > "$r/sim/es_mode"; runc "$r"; rc=$?
  _ok "양성: 12 — 03 GPU 메모리 부족 한 번 → .oom1 보존 · 같은 설정으로 한 번 다시 → 끝" \
      "[ $rc = 0 ] && [ -f $r/s12_es/es/es_FB_cfg0040/03_nscf_gap.out.oom1 ] && [ -f $r/s12_es/es/es_FB_cfg0040/.oom_retry_used ] && [ -f $r/chain/DONE ]"
  r=$(mk oom2); echo oomoom > "$r/sim/es_mode"; runc "$r"; rc=$?
  _ok "⛔음성: 12 — 메모리 부족 두 번째 → STOP (또 죽으면 멈추고 묻는다)" "[ $rc = 3 ] && grep -q '메모리 부족 두 번째' $r/chain/STOP && [ \$(calls $r '^es ') = 2 ]"
  r=$(mk scfnc); echo scfnc > "$r/sim/es_mode"; local s0; s0=$(date +%s); runc "$r"; rc=$?
  _ok "⛔음성: 12 — 02 SCF 미수렴 → 03 이 도는 중이면 실행기를 세우고 STOP (90 초 잠든 가짜 03 을 기다리지 않는다)" \
      "[ $rc = 3 ] && grep -q '수렴하지 않았다' $r/chain/STOP && [ \$(( \$(date +%s) - s0 )) -lt 60 ] && ! pgrep -f '$T/bin/es_runner.sh es_FB_cfg0040' >/dev/null"
  r=$(mk esnone); echo none > "$r/sim/es_mode"; runc "$r"; rc=$?
  _ok "⛔음성: 12 — 실행기가 아무 단계도 안 띄우고 끝난다 (종료 0 · 물러남) → MAX_BACKOFF 번 뒤 STOP" "[ $rc = 3 ] && grep -q '연속 물러났다' $r/chain/STOP && [ \$(calls $r '^es ') = 2 ]"
  r=$(mk other); echo other > "$r/sim/es_mode"; runc "$r"; rc=$?
  _ok "⛔음성: 12 — 메모리 부족이 아닌 실패 → 다시 안 돌리고 STOP" "[ $rc = 3 ] && grep -q 'other' $r/chain/STOP && [ \$(calls $r '^es ') = 1 ]"
  r=$(mk dec); echo 1 > "$r/sim/dec_rc"; runc "$r"; rc=$?
  _ok "⛔음성: 개정 7 결정이 active 가 아니면 12 단계로 안 간다 (이완 셋은 끝)" "[ $rc = 3 ] && grep -q '개정 7' $r/chain/STOP && [ \$(calls $r '^es ') = 0 ] && [ \$(calls $r relax) = 3 ]"
  r=$(mk half); mkdir -p "$r/s12_es"; runc "$r"; rc=$?
  _ok "⛔음성: 12 폴더가 있는데 계획이 없다 (반쯤) → prepare 안 하고 STOP" "[ $rc = 3 ] && grep -q '반쯤' $r/chain/STOP && [ ! -e $r/sim/es_calls ]"
  r=$(mk disk); runc "$r" MIN_DISK_GB_RELAX=99999999; rc=$?
  _ok "⛔음성: 디스크 여유가 문턱 아래 → STOP" "[ $rc = 3 ] && grep -q '디스크 여유' $r/chain/STOP && [ ! -e $r/sim/runner_calls ]"
  r=$(mk dry); runc "$r" DRY_RUN=1; rc=$?
  _ok "양성: DRY_RUN — 점검만 · 실행기 호출 0 · 원장 · 로그 파일 안 씀" "[ $rc = 0 ] && [ ! -e $r/sim/runner_calls ] && [ ! -e $r/chain/chain.log ] && grep -q 'DRY_RUN' $r/out.txt"
  r=$(mk dry2); runc "$r" DRY_RUN=1 BASE_GPU_H=200; rc=$?
  _ok "⛔음성: DRY_RUN 에서 걸리면 화면만 (STOP 파일 안 씀)" "[ $rc = 3 ] && [ ! -e $r/chain/STOP ] && grep -q '비용 상한' $r/out.txt"
  r=$(mk poll); env _ST=0 POLL_S=5 CH="$r/chain" bash "$me" > "$r/out.txt" 2>&1; rc=$?
  _ok "⛔음성: POLL_S 5 초 (< 600) → 시작하지 않는다" "[ $rc = 2 ] && grep -q 'POLL_S=5' $r/out.txt"
  r=$(mk lock); mkdir -p "$r/chain"; ( exec 7>"$r/chain/.lock"; flock -n 7; sleep 4 ) & sleep 1; runc "$r"; rc=$?; wait
  _ok "⛔음성: 잠금 — 다른 드라이버가 돌면 이 실행은 아무것도 안 하고 끝 (중복 실행 없음)" "[ $rc = 0 ] && [ ! -e $r/sim/runner_calls ] && grep -q '이미 도는 드라이버' $r/out.txt"
  mkdir -p "$T/fp/tools"; echo a > "$T/fp/tools/x"; local good; good="$(sha256sum "$T/fp/tools/x" | cut -c1-64)  tools/x"
  _ok "양성 · ⛔음성: 지문 확인 — 같으면 통과 · 한 바이트 달라도 거부" \
      "( cd $T/fp && printf '%s\n' \"$good\" | sha256sum -c --quiet - ) >/dev/null 2>&1 && echo b > $T/fp/tools/x && ! ( cd $T/fp && printf '%s\n' \"$good\" | sha256sum -c --quiet - ) >/dev/null 2>&1"
  r=$(mk fp); runc "$r" FP_CHECK=1; rc=$?
  _ok "⛔음성: 지문이 다르면 (가짜 worktree) 시작하지 않는다" "[ $rc = 3 ] && grep -q '지문' $r/chain/STOP"
  r=$(mk orphan); mkdir -p "$T/orphan"; printf '#!/bin/bash\nsleep 3\necho GOOD > scf.out\n' > "$T/orphan/pw.x"; chmod +x "$T/orphan/pw.x"
  mkdir -p "$r/chain"; t0=$(date +%s); printf 'start %s relax2 rx_FP_cfg0019\n' "$t0" > "$r/chain/gpu_ledger.tsv"
  echo PARTIAL > "$r/s9_relax2/q1_FP/relax/rx_FP_cfg0019/scf.out"
  ( cd "$r/s9_relax2/q1_FP/relax/rx_FP_cfg0019" && exec "$T/orphan/pw.x" ) & local op=$!
  sleep 0.5; runc "$r"; rc=$?; wait "$op" 2>/dev/null
  _ok "양성: 드라이버가 죽은 사이 남은 고아 pw.x (잡 폴더) → 실패로 읽지 않고 끝나기를 기다린 뒤 완료로 건너뛴다 · 원장은 그 뒤에 센다" \
      "[ $rc = 0 ] && grep -q '고아' $r/chain/chain.log && [ \$(calls $r 'q1_FP') = 0 ] && grep -q '나중에 센다' $r/chain/chain.log && grep -q 'end .* relax2 rx_FP_cfg0019 .* recovered' $r/chain/gpu_ledger.tsv && [ -f $r/chain/DONE ]"
  echo "selftest: $n 통과 · $f 실패"
  [ "$f" = 0 ]
}

if [ "${1:-}" = "--selftest" ]; then _selftest; exit $?; fi
main
