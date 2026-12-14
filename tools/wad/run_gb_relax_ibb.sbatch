#!/bin/bash
#SBATCH -p rtx3090
#SBATCH --qos=rtx3090-5
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 8
#SBATCH --gres=gpu:rtx3090:1
#SBATCH -t 6-00:00:00
#SBATCH -o %x_%j.log
# run_gb_relax_ibb.sbatch — 입계 2 단계 이완 사슬 (gb_rigid_separation.py prepare --relax 가 만든 NN_<tag>.in : 01 입계 → 02 열림 · 덧붙인 강체 scf 점) · ibb RTX 3090.
#   1 단계 실행기 run_gb_sep_ibb.sbatch 의 형제 (그 파일은 봉인 · 고치지 않는다). 카드 db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json
#   '⏩_개정_3' (R0–R5 = θ 카드 §5 'DFT_쪽_게이트') · 결정 D-2026-12-08-dem-req03-gb-sep-amend3-stage2.
#   sbatch -J gbrlx010 --gres=gpu:rtx3090:<N> -c <장마다 4–8 × N> --export=NGPU=<N>,SRC=<입력 폴더>,REPO=<저장소 worktree>,EXPECTED_SUMS_SHA256=<sha>,EXPECTED_PP_SUMS_SHA256=<sha> tools/wad/run_gb_relax_ibb.sbatch
#   이어 돌리기: --export=NGPU=<N>,…,RUN_DIR=<옛 계산 폴더> (새 잡 이름 폴더는 옛 폴더를 가리킨다)
#   계산 폴더 = ~/work/ibb_jobs/<잡이름>_<JOBID> (watch_qe_chain_ibb.sh 가 이 이름으로 찾는다) ·
#     done.txt · STOPPED.txt · chain.log ('시작 <tag> (gpumem 줄 N)' = read 가 상태마다 GPU 메모리를 가르는 표) · gpumem.csv · node.txt · r0_gate.txt · running.txt
#   탐침 (PROBE=1 · θ 개정 1 B 의 R0 식 · D-2026-12-09-dem-req03-gb-theta-uma-amend1): --export=NGPU=<N>,SRC=…,REPO=…,PROBE=1[,PROBE_S=360]
#     R0 문턱 대신 단계마다 PROBE_S 초 (기본 360 · 1–360 · 카드 상한) 만 돌리고 끊는다 (timeout TERM → PROBE_KILL_S 초 (기본 30 · 1–120) 뒤 KILL ·
#     그래도 남은 pw.x 는 이 폴더를 cwd 로 쓰는 PID 로만 끝낸다 · 이름으로 안 잡는다) · GPU 표본 2 초 · 단계 사이 PROBE_REST_S 초 (기본 5 · 0–60) 쉼 (메모리가 풀릴 틈)
#     r0_probe.txt = 단계마다 'STEP=<tag> NGPU EST_GB TOTAL_GB SMI_MAX_MIB ITER R0_GB LIMIT_GB RESULT (통과|넘음|멈춤|못읽음) END (시간끝|스스로끝|rc=N) WALL_S [ERR=있음] SYM=<줄>'
#     + 끝 줄 'NGPU=<N> PER_CARD_GB=<값|none> BASIS=…' (R0.txt 꼴 — 그대로 옮겨 붙인다 · 못읽음 · 멈춤 단계가 있으면 none) ·
#     장마다 R0 = max(E_pw + 1.7, 실측 최대 + 1.1) GB (E_pw = 'Estimated max dynamical RAM per process' · 실측 = 그 단계 gpumem 줄 최대 ÷ 1024) ·
#     .out 은 머리 (SCF 앞) + 오류 줄만 <tag>.probe.out 으로 남기고 지운다 (에너지 · 정확도 줄을 안 남긴다) · 한 단계가 죽어도 다음 단계를 돈다 ·
#     RUN_DIR 와 같이 못 쓴다 (RC 2 · 폴더를 만들기 전) · 본 런은 탐침 폴더 (r0_probe.txt) 를 이어 돌리지 않는다 (RC 2 · 폴더는 안 건드림)
# 시작 전 문턱 — 하나라도 걸리면 pw.x 를 띄우지 않는다:
#   ⑥ 중복 실행 가드 (맨 먼저 · 폴더에 아무것도 안 쓴다): 이 노드에서 이 폴더를 cwd 로 쓰는 pw.x (pgrep -x · /proc/<pid>/cwd) ·
#      running.txt 의 잡이 squeue 에서 아직 RUNNING (다른 노드) → RC 6
#   ③ 입력 봉인: SRC 와 폴더의 SHA256SUMS 가 같고 (cmp) 거기 적힌 파일 (입력 · manifest · R0.txt) 이 맞다 (sha256sum -c) · 봉인 밖 NN_*.in 없음 → RC 3
#   ② NGPU 1–4 · 보이는 GPU 수 = NGPU · Slurm CPU (SLURM_CPUS_PER_TASK) 가 장마다 4–8 → RC 2
#   ⑤ R0 (카드: 힘 할당까지 센 장마다 메모리 ≤ 23 GB · 넘으면 멈추고 장 수를 묻는다): R0.txt 의 'NGPU=<N> PER_CARD_GB=' 줄 —
#      없거나 none (식 없음) 이거나 LIMIT_GB 를 넘으면 RC 5 · 본 것은 r0_gate.txt (통과 · 걸림 둘 다 · read 의 R0 가 이 줄을 읽는다)
#   ② QE GPU 런타임 = 바이너리 링크 (tools/lib/qe_gpu_runtime.sh 의 qe_gpu_setup · ldd) → RC 2
# 단계 성공 (ok_out) = 카드 R1 — relax: 'bfgs converged' · 최대 스텝 아님 · 'convergence NOT achieved' 없음 · 'convergence has been achieved' · JOB DONE
#   · scf: 미수렴 없음 · 수렴 · JOB DONE. 같은 규칙의 파이썬 판 = gb_rigid_separation.py r1_check (test_run_gb_relax_ibb.sh 가 같은 가짜 출력으로 맞대 본다).
#   pw.x 가 0 아닌 값으로 끝나거나 ok_out 이 아니면 STOPPED.txt · 뒤 단계는 안 돌린다 (RC = pw.x 값 · 0 이었으면 4).
# 이어 돌리기 규칙: 성공한 단계는 건너뛴다 · 끝까지 돌고 실패한 단계 (JOB DONE · 미수렴 · 최대 스텝 중 하나가 있다) 는 다시 돌리지 않고 멈춘다 (RC 4) ·
#   덜 끝난 단계 (그 셋이 다 없다 — 시간 한도 · 노드 고장) 는 .out · .err · tmp_<tag> 를 *.incomplete_<시각> 으로 옮기고 처음부터 (BFGS 이력을 잇지 않는다).
# 못 하는 것: 입력을 만들지 않는다 · 판독하지 않는다 (R2–R5 · W 는 gb_rigid_separation.py read --relax) ·
#   카드 R1 의 다시 돌리기 ('그 스텝부터 β 0.1 로 한 번') 를 하지 않는다 (입력이 봉인이라 — 1저자가 정하면 새 입력 · 새 폴더) ·
#   R2 (힘 크기 대 성분 · 정의 갈림) 로 멈추지 않는다 (BFGS 수렴이 성분 ≤ forc_conv_thr 을 이미 건다 · 크기는 read 가 본다) ·
#   실행 중 메모리로 멈추지 않는다 (R0 는 시작 전 어림 · 실측 장마다 최대는 read 가 gpumem.csv 로 본다) ·
#   PENDING 인 옛 잡 · 다른 노드의 squeue 없는 실행은 못 막는다 (이어 돌리기 전 옛 잡을 큐에서 뺀다) ·
#   pseudo 지문은 제출 블록이 본다 (여기서는 ESPRESSO_PSEUDO 를 걸기만) · 6 일을 넘기면 Slurm 이 끊는다 → 이어 돌리기 (그 단계는 처음부터) ·
#   탐침: 잡이 단계 중간에 취소되면 그 단계 .out 에 에너지 줄이 남는다 (자르기는 단계가 끝날 때) · 탐침 R0 는 힘 할당 전까지만 잰다
#   (+1.7 · +1.1 이 힘 몫 — 398866 두 장 실측으로 맞춘 여유 · 장 수가 바뀌면 힘 몫도 바뀔 수 있다) · KILL 로도 안 끝나는 pw.x 는 RC 8 로 멈춘다.
set -u
SRC=${SRC:?SRC = 입력 폴더}; REPO=${REPO:?REPO = 저장소 worktree}
PW=${PW:-$HOME/apps/qe-7.4.1-gpu/bin/pw.x}
NGPU=${NGPU:-1}
PROBE=${PROBE:-0}; PROBE_S=${PROBE_S:-360}; PROBE_KILL_S=${PROBE_KILL_S:-30}; PROBE_REST_S=${PROBE_REST_S:-5}
intin() { case "$2" in ''|*[!0-9]*) return 1;; esac; [ "$2" -ge "$3" ] && [ "$2" -le "$4" ]; }   # $1 이름 · $2 값 · $3–$4 범위 (정수)
case "$PROBE" in 0|1) ;; *) echo "STOP: PROBE=$PROBE (0 · 1 만 · 폴더는 안 만듦)"; exit 2;; esac
if [ "$PROBE" = 1 ]; then   # 탐침 인자 — 폴더를 만들기 전에 본다
  [ -z "${RUN_DIR:-}" ] || { echo "STOP: PROBE 와 RUN_DIR 는 같이 못 쓴다 (탐침은 새 폴더에서만 · 옛 폴더는 안 건드림)"; exit 2; }
  intin PROBE_S "$PROBE_S" 1 360 || { echo "STOP: PROBE_S=$PROBE_S (초 · 정수 1–360 · 카드 상한)"; exit 2; }
  intin PROBE_KILL_S "$PROBE_KILL_S" 1 120 || { echo "STOP: PROBE_KILL_S=$PROBE_KILL_S (초 · 정수 1–120)"; exit 2; }
  intin PROBE_REST_S "$PROBE_REST_S" 0 60 || { echo "STOP: PROBE_REST_S=$PROBE_REST_S (초 · 정수 0–60)"; exit 2; }
  command -v timeout >/dev/null 2>&1 || { echo "STOP: timeout 이 없다 (coreutils · 탐침은 시간 끊기가 있어야 한다)"; exit 2; }
fi
SRC_REAL=$(readlink -f "$SRC" 2>/dev/null)
[ -d "$SRC" ] && [ -n "$SRC_REAL" ] || { echo "STOP: SRC 폴더 없음 $SRC (폴더는 안 만듦)"; exit 2; }
JOBDIR=$HOME/work/ibb_jobs/${SLURM_JOB_NAME:-gbrlx}_${SLURM_JOB_ID:-0}
if [ -n "${RUN_DIR:-}" ]; then
  [ -d "$RUN_DIR" ] || { echo "STOP: RUN_DIR 없음 $RUN_DIR"; exit 2; }
  R_REAL=$(readlink -f "$RUN_DIR" 2>/dev/null)
  [ -n "$R_REAL" ] || { echo "STOP: RUN_DIR 경로 확인 실패 $RUN_DIR"; exit 2; }
  case "$R_REAL/" in "$SRC_REAL/"*) echo "STOP: RUN_DIR ($R_REAL) 이 봉인 입력 폴더 SRC ($SRC_REAL) 와 같거나 그 안이다 — 봉인 폴더에 쓰지 않는다"; exit 2;; esac
  case "$SRC_REAL/" in "$R_REAL/"*) echo "STOP: SRC ($SRC_REAL) 가 RUN_DIR ($R_REAL) 안에 있다 — 봉인 폴더 경계 위반"; exit 2;; esac
  mkdir -p "$HOME/work/ibb_jobs" && ln -sfn "$RUN_DIR" "$JOBDIR"; R=$RUN_DIR
else
  J_REAL=$(readlink -m "$JOBDIR" 2>/dev/null)
  case "$J_REAL/" in "$SRC_REAL/"*) echo "STOP: JOBDIR ($J_REAL) 이 SRC ($SRC_REAL) 안이다 — 봉인 폴더에 쓰지 않는다"; exit 2;; esac
  case "$SRC_REAL/" in "$J_REAL/"*) echo "STOP: SRC ($SRC_REAL) 가 JOBDIR ($J_REAL) 안에 있다 — 봉인 폴더 경계 위반"; exit 2;; esac
  R=$JOBDIR; mkdir -p "$R"
fi
cd "$R" || exit 2
# ⑥ 중복 실행 가드 — 남의 잡 폴더일 수 있으니 여기까지는 아무것도 쓰지 않는다
RR=$(readlink -f .)
for p in $(pgrep -x pw.x 2>/dev/null); do
  if [ "$(readlink -f "/proc/$p/cwd" 2>/dev/null)" = "$RR" ]; then echo "STOP: 이 폴더에서 pw.x 가 이미 돈다 (PID $p · 중복 실행 가드 · 폴더는 안 건드림)"; exit 6; fi
done
if [ -s running.txt ]; then
  read -r OJ _ < running.txt
  if [ "$OJ" != "${SLURM_JOB_ID:-0}" ]; then
    SQO=$(squeue -h -j "$OJ" -o %T 2>/dev/null); sqrc=$?
    if [ "$sqrc" -ne 0 ]; then
      echo "STOP: squeue 조회 실패 (rc $sqrc · running.txt 잡 $OJ 확인 불가 · 폴더는 안 건드림)"; exit 6
    fi
    if echo "$SQO" | grep -q RUNNING; then
      echo "STOP: 잡 $OJ 가 이 폴더로 아직 돈다 (running.txt · squeue RUNNING · 폴더는 안 건드림)"; exit 6
    fi
  fi
fi
if [ "$PROBE" != 1 ] && [ -e r0_probe.txt ]; then echo "STOP: 탐침 폴더 (r0_probe.txt) — 본 런의 이어 돌리기에 못 쓴다 (본 런은 새 폴더 · 폴더는 안 건드림)"; exit 2; fi
PREV_DONE=""
PREV_STOP=""
HAS_PREV_STATE=0
if [ -s STOPPED.txt ]; then
  PREV_STOP=$(cat STOPPED.txt)
  HAS_PREV_STATE=1
  echo "[$(date '+%F %T')] 이전 STOP 보존: $(head -1 STOPPED.txt)" >> chain.log
fi
if [ -s done.txt ]; then
  PREV_DONE=$(cat done.txt)
  HAS_PREV_STATE=1
  echo "[$(date '+%F %T')] 이전 done 보존: $(head -1 done.txt)" >> chain.log
fi
RESUMED_RAN=0
stop() {
  if [ "$RESUMED_RAN" = 0 ] && [ "$HAS_PREV_STATE" = 1 ]; then
    echo "[$(date '+%F %T')] 재개 거부 (rc=$1 · 기존 done/STOP 보존): $2" >> resume_refused.log
    echo "[$(date '+%F %T')] 재개 거부 (rc=$1): $2" >> chain.log
  else
    echo "$2" > STOPPED.txt
    echo "RC=$1 WALL_S=0" > done.txt
  fi
  echo "$2"
  exit "$1"
}
echo "${SLURM_JOB_ID:-0} $(hostname) $$" > running.txt
trap 'rm -f running.txt; [ -n "${SMI:-}" ] && kill "$SMI" 2>/dev/null' EXIT
# ③ 입력 봉인 — SHA256SUMS 에 적힌 파일만 옮기고 (있으면 그대로) 그것만 돌린다
[ -s "$SRC/SHA256SUMS" ] || stop 3 "STOP: SRC 에 SHA256SUMS 없음"
for f in $(awk '{print $2}' "$SRC/SHA256SUMS") SHA256SUMS; do
  [ -e "$f" ] || cp "$SRC/$f" . || stop 2 "STOP: 복사 실패 $f"
done
[ -e PSEUDO_SHA256 ] || [ ! -e "$SRC/PSEUDO_SHA256" ] || cp "$SRC/PSEUDO_SHA256" .
if [ -e "$SRC/PSEUDO_SHA256" ]; then
  cmp -s "$SRC/PSEUDO_SHA256" PSEUDO_SHA256 || stop 3 "STOP: PSEUDO_SHA256 불일치 — SRC 와 폴더의 PSEUDO_SHA256 가 다르다"
fi
cmp -s "$SRC/SHA256SUMS" SHA256SUMS || stop 3 "STOP: 입력 sha256 불일치 — SRC 와 폴더의 SHA256SUMS 가 다르다 (새 입력은 새 폴더로)"
sha256sum -c --quiet SHA256SUMS >/dev/null 2>&1 || stop 3 "STOP: 입력 sha256 불일치 (폴더의 입력 · manifest · R0.txt 가 봉인과 다르다)"
SUMS_FILE_SHA=$(sha256sum SHA256SUMS | awk '{print $1}')
if [ "$PROBE" != 1 ] || [ "${EXPECTED_SUMS_SHA256+x}" = x ]; then
  [ -n "${EXPECTED_SUMS_SHA256:-}" ] && [ "$SUMS_FILE_SHA" = "$EXPECTED_SUMS_SHA256" ] ||
    stop 3 "STOP: SHA256SUMS sha256 누락/불일치 — 제출 시 고정한 EXPECTED_SUMS_SHA256 필수 (대기 중 입력/합계표 변경 또는 핀 미전달)"
fi
STEPS=$(awk '{print $2}' SHA256SUMS | grep -E '^[0-9][0-9]_.+\.in$' | sort)
[ -n "$STEPS" ] || stop 3 "STOP: 봉인에 NN_*.in 이 없다"
for f in [0-9][0-9]_*.in; do
  [ -e "$f" ] || continue
  echo "$STEPS" | grep -qxF "$f" || stop 3 "STOP: 봉인 밖 입력 $f (SHA256SUMS 에 없다)"
done
# ② 장 수 · GPU · CPU
case "$NGPU" in 1|2|3|4) ;; *) stop 2 "STOP: NGPU=$NGPU (1–4 만 · 한 노드 안)";; esac
NV=$(nvidia-smi --query-gpu=index --format=csv,noheader 2>/dev/null | grep -c .)
[ "$NV" = "$NGPU" ] || stop 2 "STOP: 보이는 GPU $NV 장 ≠ NGPU=$NGPU (sbatch --gres=gpu:rtx3090:$NGPU 와 맞춘다)"
if [ -n "${SLURM_CPUS_PER_TASK:-}" ]; then
  [ "$SLURM_CPUS_PER_TASK" -ge $((4 * NGPU)) ] && [ "$SLURM_CPUS_PER_TASK" -le $((8 * NGPU)) ] ||
    stop 2 "STOP: CPU $SLURM_CPUS_PER_TASK 개 — 장마다 4–8 ($((4 * NGPU))–$((8 * NGPU)) · sbatch -c 로 맞춘다)"
fi
# ⑤ R0 — 힘 할당까지 센 장마다 메모리 어림 (R0.txt 는 봉인 안에 있다)
LIM=$(sed -nE 's/^LIMIT_GB=([0-9]+(\.[0-9]+)?)$/\1/p' R0.txt | head -1)
LINE=$(grep -E "^NGPU=$NGPU PER_CARD_GB=" R0.txt | head -1)
EST=$(echo "$LINE" | sed -nE 's/^NGPU=[0-9]+ PER_CARD_GB=([0-9]+(\.[0-9]+)?|none)( .*)?$/\1/p')
if [ "$PROBE" = 1 ]; then   # 탐침은 문턱을 걸지 않는다 — 문턱 값만 판정에 쓴다 (r0_probe.txt)
  [ -n "$LIM" ] || stop 5 "STOP: 탐침 — R0.txt 에 LIMIT_GB 가 없다 (판정 문턱)"
  echo "NGPU=$NGPU PER_CARD_GB=none LIMIT_GB=$LIM RESULT=탐침 BASIS=탐침 모드 — R0 문턱을 걸지 않고 단계마다 $PROBE_S 초만 돈다 (r0_probe.txt)" > r0_gate.txt
else
if [ -z "$LIM" ] || [ -z "$EST" ]; then RES=못읽음; WHY="R0.txt 에 'NGPU=$NGPU PER_CARD_GB=' 줄 또는 LIMIT_GB 가 없다"
elif [ "$EST" = none ]; then RES=식없음; WHY="NGPU=$NGPU 장마다 어림이 없다 (R0.txt — 이 장 수의 식을 1저자가 정한다)"
elif awk -v e="$EST" -v l="$LIM" 'BEGIN{exit !(e <= l)}'; then RES=통과; WHY=""
else RES=넘음; WHY="NGPU=$NGPU 장마다 $EST GB > 문턱 $LIM GB"; fi
B=""; case $LINE in *BASIS=*) B=${LINE#*BASIS=};; esac
if [ "$RES" = 통과 ] || [ "$HAS_PREV_STATE" = 0 ] || [ ! -s r0_gate.txt ]; then
  echo "NGPU=$NGPU PER_CARD_GB=${EST:-none} LIMIT_GB=${LIM:-?} RESULT=$RES BASIS=$B" > r0_gate.txt   # RESULT 는 빈칸 없는 낱말 (감시 화면이 칸으로 자른다)
fi
[ "$RES" = 통과 ] || stop 5 "STOP: R0 $RES — $WHY · 카드: 넘으면 멈추고 장 수를 묻는다 (r0_gate.txt)"
fi
# ② 런타임 및 대기 뒤 신원 재확인 — 보조 스크립트 SHA-256 · 공용 PP SHA-256 확인 뒤 pw.x 를 띄운다
RUNTIME_LIB="$REPO/tools/lib/qe_gpu_runtime.sh"
RUNTIME_SHA256=${RUNTIME_SHA256:-de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53}
[ -s "$RUNTIME_LIB" ] || stop 2 "STOP: 런타임 파일을 못 읽는다 ($RUNTIME_LIB)"
[ "$(sha256sum "$RUNTIME_LIB" | awk '{print $1}')" = "$RUNTIME_SHA256" ] || stop 3 "STOP: 런타임 보조 스크립트 sha256 불일치 ($RUNTIME_LIB · 대기 중 변경)"
type module >/dev/null 2>&1 && module load gnu12/12.2.0 2>/dev/null
# shellcheck disable=SC1091
. "$RUNTIME_LIB" || stop 2 "STOP: 런타임 파일을 못 읽는다 ($RUNTIME_LIB)"
qe_gpu_setup "$PW" || stop 2 "STOP: QE GPU 런타임 (ldd) — 바이너리 링크에서 유도 못 함 · 시작하지 않는다"
export OMP_NUM_THREADS=1 ESPRESSO_PSEUDO=$HOME/work/pseudo
[ -s PSEUDO_SHA256 ] || stop 3 "STOP: PSEUDO_SHA256 없음 — 대기 뒤 PP 지문 확인 불가"
PP_LIST_SHA=$(sha256sum PSEUDO_SHA256 | awk '{print $1}')
if [ "$PROBE" != 1 ] || [ "${EXPECTED_PP_SUMS_SHA256+x}" = x ]; then
  [ -n "${EXPECTED_PP_SUMS_SHA256:-}" ] && [ "$PP_LIST_SHA" = "$EXPECTED_PP_SUMS_SHA256" ] ||
    stop 3 "STOP: PSEUDO_SHA256 sha256 누락/불일치 — 제출 시 고정한 EXPECTED_PP_SUMS_SHA256 필수 (대기 중 PP 목록 변경 또는 핀 미전달)"
fi
( cd "$ESPRESSO_PSEUDO" && sha256sum -c --quiet "$RR/PSEUDO_SHA256" ) >/dev/null 2>&1 || stop 3 "STOP: pseudo sha256 불일치 ($ESPRESSO_PSEUDO · 대기 중 공용 PP 변경 또는 누락)"
# FO P1-3 / FR P1: 검증된 공용 UPF 만 작업 전용 불변 폴더($RR/pseudo_local · 폴더 0500 · 파일 0444) 로 복사·재검증하고 ESPRESSO_PSEUDO 고정
SHARED_PSEUDO="$ESPRESSO_PSEUDO"
PP_LOCAL="$RR/pseudo_local"
pp_mode_ro() {  # $1 = 경로 · $2 = dir|file — 쓰기 비트 금지 (! -w + stat -c '%a' 8진 쓰기 비트 2/3/6/7 금지)
  local p=$1 kind=$2 m
  [ ! -w "$p" ] || return 1
  m=$(stat -c '%a' "$p" 2>/dev/null) || return 1
  case "$kind" in
    dir)  printf '%s\n' "$m" | grep -qxE '([012])?5[0145][0145]' ;;
    file) printf '%s\n' "$m" | grep -qxE '([01])?[45][0145][0145]' ;;
    *) return 1 ;;
  esac
}
pp_files_ok() {  # $1 = pseudo dir — 폴더/파일 쓰기 비트 금지 + PSEUDO_SHA256 항목마다 일반 파일(심볼릭 링크 금지) + sha256sum -c 일치
  local pd=$1 ln pf n_pp=0
  [ -d "$pd" ] && [ ! -L "$pd" ] && pp_mode_ro "$pd" dir || return 1
  while IFS= read -r ln || [ -n "$ln" ]; do
    [ -z "$ln" ] && continue
    case "$ln" in \#*) continue;; esac
    printf '%s\n' "$ln" | grep -qxE '[0-9a-f]{64}  [^/[:space:]]+' || return 1
    pf=${ln#*  }
    [ -f "$pd/$pf" ] && [ ! -L "$pd/$pf" ] && pp_mode_ro "$pd/$pf" file || return 1
    n_pp=$((n_pp + 1))
  done < "$RR/PSEUDO_SHA256"
  [ "$n_pp" -ge 1 ] && ( cd "$pd" && sha256sum -c --quiet "$RR/PSEUDO_SHA256" ) >/dev/null 2>&1
}
if [ -e pseudo_local.tainted ]; then
  stop 3 "STOP: 이전 실행에서 pseudo_local 오염 이력 (pseudo_local.tainted) — 재개/재사용 금지 (새 폴더로 재실행)"
fi
if [ -e "$PP_LOCAL" ]; then
  pp_files_ok "$PP_LOCAL" || {
    echo "TAINTED pseudo_local — 재개 시 pseudo_local 권한/무결성 불일치 ($PP_LOCAL)" > pseudo_local.tainted
    stop 3 "STOP: 기존 작업 전용 pseudo_local 권한/무결성 불일치 ($PP_LOCAL · 재개 거부)"
  }
else
  PP_TMP="$RR/pseudo_local.tmp.$$"
  chmod -R u+w "$PP_TMP" 2>/dev/null; rm -rf "$PP_TMP" && mkdir -p "$PP_TMP" && chmod 0700 "$PP_TMP" || stop 2 "STOP: pseudo_local 임시 폴더 생성 실패"
  while IFS= read -r ln || [ -n "$ln" ]; do
    [ -z "$ln" ] && continue
    case "$ln" in \#*) continue;; esac
    printf '%s\n' "$ln" | grep -qxE '[0-9a-f]{64}  [^/[:space:]]+' || { chmod -R u+w "$PP_TMP" 2>/dev/null; rm -rf "$PP_TMP"; stop 3 "STOP: PSEUDO_SHA256 줄 형식 오류 ($ln)"; }
    pf=${ln#*  }
    cp -L -- "$SHARED_PSEUDO/$pf" "$PP_TMP/$pf" && chmod 0444 "$PP_TMP/$pf" || { chmod -R u+w "$PP_TMP" 2>/dev/null; rm -rf "$PP_TMP"; stop 2 "STOP: pseudo_local 복사 실패 ($pf)"; }
  done < "$RR/PSEUDO_SHA256"
  chmod 0500 "$PP_TMP" && pp_files_ok "$PP_TMP" && mv "$PP_TMP" "$PP_LOCAL" && pp_files_ok "$PP_LOCAL" || {
    chmod -R u+w "$PP_TMP" 2>/dev/null; rm -rf "$PP_TMP"; stop 3 "STOP: 작업 전용 pseudo_local 복사 뒤 권한/sha256 재검증 실패 ($PP_LOCAL)"
  }
fi
export ESPRESSO_PSEUDO="$PP_LOCAL"
{ hostname; nvidia-smi --query-gpu=index,name,driver_version,memory.total --format=csv,noheader
  echo "NGPU=$NGPU (mpirun -np $NGPU · pw.x -nk 1 · 평면파 나눔) · CPU ${SLURM_CPUS_PER_TASK:-?} · R0 $(cut -d' ' -f1-5 r0_gate.txt)$([ "$PROBE" = 1 ] && echo " · 탐침 $PROBE_S 초/단계")"; } > node.txt 2>&1
touch gpumem.csv
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits -l "$([ "$PROBE" = 1 ] && echo 2 || echo 5)" >> gpumem.csv 2>/dev/null & SMI=$!

calc_of() { local c; c=$(grep -aoE "calculation *= *'[a-z-]+'" "$1" | head -1 | grep -oE "'[a-z-]+'" | tr -d "'"); echo "${c:-scf}"; }
last_scf_conv_ok() {  # $1 = 출력 · $2 = calculation · [$3 = expected_nat] — 모든 이온 단계 SCF 유한 에너지·수렴 문구·헤더 원자 수·입력 대조·전 주기 힘 블록·BFGS 스텝 상한·경계 좌표/카운터·후행 기록 검사 (FR/FU/FX/GA/GD/GG)
  local out_f="$1" calc_k="${2:-}" exp_nat="${3:-}" in_f="" exp_f=0 exp_nstep=0 in_meta=""
  case "$out_f" in
    *.out) in_f="${out_f%.out}.in" ;;
  esac
  if [ -n "$in_f" ] && [ -s "$in_f" ]; then
    in_meta=$(awk '
      BEGIN { nl = ""; nat_v = 0; nat_n = 0; tprn = 0; nstep_v = 0; nstep_n = 0; sq = sprintf("%c", 39) }
      {
        line = $0; s = ""; q = ""
        for (i = 1; i <= length(line); i++) {
          ch = substr(line, i, 1)
          if (q != "") { s = s ch; if (ch == q) q = "" }
          else if (ch == sq || ch == "\"") { q = ch; s = s ch }
          else if (ch == "!") break
          else s = s ch
        }
        gsub(/^[ \t]+|[ \t]+$/, "", s)
        if (s == "") next
        ls = tolower(s)
        if (ls ~ /^&[a-z_][a-z0-9_]*/) {
          sub(/^&/, "", ls); sub(/[^a-z0-9_].*$/, "", ls); nl = ls; next
        }
        if (s ~ /^\/([ \t]*$|[ \t])/) { nl = ""; next }
        if (ls ~ /^(atomic_species|atomic_positions|cell_parameters|k_points|constraints|occupations|atomic_forces)([ \t(]|$)/) { nl = ""; next }
        if (nl == "system") {
          t = ls
          while (match(t, /(^|[ \t,])nat[ \t]*=[ \t]*[0-9]+([ \t,]|$)/)) {
            tok = substr(t, RSTART, RLENGTH)
            sub(/^.*=[ \t]*/, "", tok); sub(/[ \t,].*$/, "", tok)
            nat_n++; nat_v = tok + 0
            t = substr(t, RSTART + RLENGTH)
          }
        } else if (nl == "control") {
          t = ls
          while (match(t, /(^|[ \t,])tprnfor[ \t]*=[ \t]*\.(true|false|t|f)\.([ \t,]|$)/)) {
            tok = substr(t, RSTART, RLENGTH)
            sub(/^.*=[ \t]*/, "", tok); sub(/[ \t,].*$/, "", tok)
            tprn = (tok == ".true." || tok == ".t.") ? 1 : 0
            t = substr(t, RSTART + RLENGTH)
          }
          t = ls
          while (match(t, /(^|[ \t,])nstep[ \t]*=[ \t]*[0-9]+([ \t,]|$)/)) {
            tok = substr(t, RSTART, RLENGTH)
            sub(/^.*=[ \t]*/, "", tok); sub(/[ \t,].*$/, "", tok)
            nstep_n++; nstep_v = tok + 0
            t = substr(t, RSTART + RLENGTH)
          }
        }
      }
      END {
        printf "%d %d %d\n", (nat_n == 1 && nat_v >= 1 ? nat_v : 0), tprn, (nstep_n == 1 && nstep_v >= 1 ? nstep_v : 0)
      }
    ' "$in_f")
    if [ -n "$in_meta" ]; then
      set -- $in_meta
      [ -z "$exp_nat" ] && [ "${1:-0}" -gt 0 ] && exp_nat="$1"
      [ "${2:-0}" = 1 ] && exp_f=1
      [ "${3:-0}" -gt 0 ] && exp_nstep="$3"
    fi
  fi
  case "$calc_k" in
    relax|vc-relax) exp_f=1 ;;
  esac
  awk -v calc="$calc_k" -v exp_nat="${exp_nat:-0}" -v exp_f="$exp_f" -v exp_nstep="$exp_nstep" '
    function parse3(rest, arr,    k) {
      for (k = 1; k <= 3; k++) {
        sub(/^[ \t]+/, "", rest)
        if (!match(rest, /^-?[0-9]+(\.[0-9]+)?/)) return 0
        arr[k] = substr(rest, RSTART, RLENGTH) + 0
        rest = substr(rest, RSTART + RLENGTH)
      }
      return (rest ~ /^[ \t]*$/)
    }
    function close_tau_blk() {
      if (!in_tau) return
      if (tau_cnt > 0 && nat > 0 && tau_cnt != nat) nat_bad = 1
      in_tau = 0; tau_cnt = 0
    }
    function close_pos_blk() {
      if (!in_pos_blk) return
      if (pos_cnt > 0 && nat > 0 && pos_cnt != nat) nat_bad = 1
      in_pos_blk = 0; pos_cnt = 0
    }
    function close_force_blk() {
      if (!in_f) return
      if (f_tot_in_blk != 1) f_bad = 1
      if (!f_atom_seen || f_last_idx < 1) f_bad = 1
      if (nat > 0 && f_last_idx != nat) f_bad = 1
      if (f_ref_nat == 0 && f_last_idx > 0) f_ref_nat = f_last_idx
      else if (f_ref_nat > 0 && f_last_idx != f_ref_nat) f_bad = 1
      if (f_contrib && f_tot_in_blk == 0) {
        if (!f_c_atom_seen || (nat > 0 && f_c_last_idx != nat) || (nat == 0 && f_c_last_idx != f_last_idx)) f_bad = 1
      }
      in_f = 0; f_contrib = 0; f_tot_in_blk = 0; f_atom_seen = 0; f_gap_after_atom = 0; f_last_idx = 0
      f_c_atom_seen = 0; f_c_gap = 0; f_c_last_idx = 0; f_sumsq = 0
    }
    BEGIN {
      ne=0; n_bad_e=0; n_hdr=0; n_f=0; n_conv_total=0; dup_conv=0
      bfgs_seen=0; bfgs_cyc=0; bfgs_steps=0; bfgs_bad=0; seen_post_bfgs=0; after_post_bfgs=0
      cnum_cnt=0; cnum_bad=0; pre_pos=0; post_fin_e=0; post_fin_f=0; post_fin_conv=0
      pos_since_e=0; cnum_since_e=0; missing_mid_pos=0; missing_mid_cnum=0
      in_f=0; f_contrib=0; f_tot_in_blk=0; f_atom_seen=0; f_gap_after_atom=0; f_last_idx=0
      f_c_atom_seen=0; f_c_gap=0; f_c_last_idx=0; f_bad=0; f_sumsq=0; f_ref_nat=0
      nat=0; nat_seen=0; nat_bad=0
      in_tau=0; tau_cnt=0; in_pos_blk=0; pos_cnt=0
      conv_before=0; last_e_conv=0; after_e_open=0; new_step_after_e=0; missing_prev=0
      in_fin=0; e_in_step=0; f_in_step=0; after_pos=0; missing_e=0
    }
    in_tau {
      if ($0 ~ /^[ \t]*[0-9]+[ \t]+[A-Za-z][A-Za-z]?[ \t]+tau\([ \t]*[0-9]+\)[ \t]*=/) { tau_cnt++; next }
      if ($0 ~ /^[ \t]*$/) { if (tau_cnt > 0) close_tau_blk(); next }
      close_tau_blk()
    }
    in_pos_blk {
      if ($0 ~ /^[ \t]*[A-Z][a-z]?[ \t]+-?[0-9]+\.[0-9]+[ \t]+-?[0-9]+\.[0-9]+[ \t]+-?[0-9]+\.[0-9]+[ \t]*$/) { pos_cnt++; next }
      if ($0 ~ /^[ \t]*$/ && pos_cnt == 0) next
      close_pos_blk()
    }
    /^[ \t]*site n\.[ \t]+atom[ \t]+positions[ \t]*\(/ {
      close_tau_blk()
      in_tau = 1; tau_cnt = 0
      next
    }
    /^[ \t]*number of atoms\/cell[ \t]*=/ {
      nat_seen++
      if (nat_seen > 1) { nat_bad = 1; next }
      if (match($0, /^[ \t]*number of atoms\/cell[ \t]*=[ \t]*[0-9]+[ \t]*$/)) {
        nv = $0
        sub(/^.*=[ \t]*/, "", nv)
        sub(/[ \t]*$/, "", nv)
        nv = nv + 0
        if (nv < 1) nat_bad = 1
        else if (nat > 0 && nat != nv) nat_bad = 1
        else nat = nv
      } else {
        nat_bad = 1
      }
      next
    }
    /Begin final coordinates/ {
      close_force_blk()
      in_fin=1
      if (after_pos && !e_in_step) missing_e = 1
      if (pos_since_e > 0 || cnum_since_e > 0) missing_e = 1
      next
    }
    in_fin {
      if ($0 ~ /^[ \t]*ATOMIC_POSITIONS/) {
        close_pos_blk()
        in_pos_blk = 1; pos_cnt = 0
        next
      }
      if (calc == "relax") {
        if ($0 ~ /^[ \t]*![ \t]+total energy[ \t]*=/) post_fin_e++
        else if ($0 ~ /^[ \t]*Self-consistent Calculation([ \t]|$)/) post_fin_e++
        else if ($0 ~ /^[ \t]*Forces acting on atoms/) post_fin_f++
        else if ($0 ~ /^[ \t]*atom[ \t]+[0-9]+[ \t]+type[ \t]+[0-9]+[ \t]+force[ \t]*=/) post_fin_f++
        else if ($0 ~ /^[ \t]*Total force[ \t]*=/) post_fin_f++
        else if ($0 ~ /^[ \t]*The[ \t]+.*[ \t]+to[ \t]+forces[ \t]*$/) post_fin_f++
        else if ($0 ~ /convergence has been achieved/) post_fin_conv++
        else if (tolower($0) ~ /bfgs[ \t]+(converged|failed)/) bfgs_bad = 1
      }
      next
    }
    tolower($0) ~ /bfgs[ \t]+failed/ {
      close_force_blk()
      bfgs_bad = 1
      next
    }
    tolower($0) ~ /bfgs[ \t]+converged/ {
      close_force_blk()
      bfgs_seen++
      if (match($0, /bfgs converged in[ \t]+[0-9]+[ \t]+scf cycles and[ \t]+[0-9]+[ \t]+bfgs steps/)) {
        s = substr($0, RSTART, RLENGTH)
        sc = s
        sub(/^bfgs converged in[ \t]+/, "", sc)
        sub(/[ \t]+scf cycles.*/, "", sc)
        bs = s
        sub(/^.*scf cycles and[ \t]+/, "", bs)
        sub(/[ \t]+bfgs steps.*$/, "", bs)
        bc = sc + 0
        bsv = bs + 0
        if (bc < 1 || bsv < 0 || bsv > bc || (exp_nstep > 0 && bsv > exp_nstep)) bfgs_bad = 1
        else { bfgs_cyc = bc; bfgs_steps = bsv }
      } else {
        bfgs_bad = 1
      }
      if (after_pos && !e_in_step) missing_e = 1
      if (pos_since_e > 0 || cnum_since_e > 0) missing_e = 1
      seen_post_bfgs = 1
      after_e_open = 0
      conv_before = 0
      next
    }
    /^[ \t]*![ \t]+total energy[ \t]*=/ {
      close_force_blk()
      if (seen_post_bfgs) after_post_bfgs = 1
      if ($0 !~ /^[ \t]*![ \t]+total energy[ \t]+=[ \t]*-?[0-9]+(\.[0-9]+)?[ \t]+Ry([ \t]*$|[ \t])/) { n_bad_e++; next }
      if (ne > 0 && last_e_conv == 0) missing_prev = 1
      if (ne > 0 && (calc == "relax" || calc == "vc-relax")) {
        if (pos_since_e != 1) missing_mid_pos = 1
        if (cnum_since_e != 1) missing_mid_cnum = 1
      }
      ne++
      e_in_step = 1
      f_in_step = 0
      after_pos = 0
      pos_since_e = 0
      cnum_since_e = 0
      new_step_after_e = 0
      last_e_conv = (conv_before == 1 ? 1 : 0)
      if (conv_before > 1) dup_conv = 1
      conv_before = 0
      after_e_open = 1
      next
    }
    /convergence has been achieved/ {
      if (seen_post_bfgs) after_post_bfgs = 1
      n_conv_total++
      if (after_e_open) {
        if (last_e_conv != 0) dup_conv = 1
        last_e_conv = 1
        after_e_open = 0
      } else {
        conv_before++
        if (conv_before > 1) dup_conv = 1
      }
      next
    }
    /^[ \t]*Self-consistent Calculation([ \t]|$)/ {
      close_force_blk()
      if (seen_post_bfgs) after_post_bfgs = 1
      if (n_hdr > 0 && !after_pos && !e_in_step) missing_e = 1
      n_hdr++
      e_in_step = 0
      f_in_step = 0
      after_pos = 0
      after_e_open = 0
      conv_before = 0
      if (ne > 0) new_step_after_e = 1
      next
    }
    /^[ \t]*Forces acting on atoms/ {
      close_force_blk()
      if (seen_post_bfgs) after_post_bfgs = 1
      n_f++
      if (!e_in_step || f_in_step) missing_e = 1
      f_in_step = 1
      in_f = 1; f_contrib = 0; f_tot_in_blk = 0; f_atom_seen = 0; f_gap_after_atom = 0; f_last_idx = 0
      f_c_atom_seen = 0; f_c_gap = 0; f_c_last_idx = 0; f_sumsq = 0
      after_e_open = 0
      conv_before = 0
      next
    }
    /^[ \t]*number of scf cycles[ \t]*=/ {
      close_force_blk()
      if (!e_in_step) missing_e = 1
      cnum_since_e++
      if (cnum_since_e > 1) missing_mid_cnum = 1
      if (match($0, /^[ \t]*number of scf cycles[ \t]*=[ \t]*[0-9]+[ \t]*$/)) {
        v = $0
        sub(/^.*=[ \t]*/, "", v)
        sub(/[ \t]*$/, "", v)
        cnum_cnt++
        if ((v + 0) != cnum_cnt) cnum_bad = 1
      } else {
        cnum_bad = 1
      }
      after_e_open = 0
      conv_before = 0
      next
    }
    /^[ \t]*(ATOMIC_POSITIONS|BFGS Geometry Optimization|Total force[ \t]*=|Computing stress)/ {
      after_e_open = 0
      conv_before = 0
      if ($0 ~ /^[ \t]*Total force[ \t]*=/) {
        if (!in_f) { f_bad = 1; next }
        if (f_contrib) {
          if (!f_c_atom_seen || (nat > 0 && f_c_last_idx != nat) || (nat == 0 && f_c_last_idx != f_last_idx)) f_bad = 1
        }
        if (!f_atom_seen || f_last_idx < 1 || (nat > 0 && f_last_idx != nat)) f_bad = 1
        f_tot_in_blk++
        if (f_tot_in_blk > 1) {
          f_bad = 1
        } else {
          ts = $0
          sub(/^[ \t]*Total force[ \t]*=[ \t]*/, "", ts)
          if (!match(ts, /^[0-9]+(\.[0-9]+)?([eEdD][+-]?[0-9]+)?([ \t]|$)/)) {
            f_bad = 1
          } else {
            tvs = substr(ts, RSTART, RLENGTH)
            sub(/[ \t]+$/, "", tvs)
            gsub(/[dD]/, "e", tvs)
            tv = tvs + 0
            if (f_last_idx >= 1) {
              fnorm = sqrt(f_sumsq)
              ftol = 5e-7 + 5e-9 * sqrt(3 * f_last_idx) + 1e-12
              fdiff = fnorm - tv; if (fdiff < 0) fdiff = -fdiff
              if (fdiff > ftol) f_bad = 1
            }
          }
        }
        next
      }
      if ($0 ~ /^[ \t]*(Computing stress|BFGS Geometry Optimization)/) {
        if (in_f && f_tot_in_blk == 0) {
          if (f_contrib && f_c_atom_seen) f_c_gap = 1
          else if (!f_contrib && f_atom_seen) f_gap_after_atom = 1
        }
        next
      }
      close_force_blk()
      if ($0 ~ /^[ \t]*ATOMIC_POSITIONS/) {
        close_pos_blk()
        in_pos_blk = 1; pos_cnt = 0
        pre_pos++
        pos_since_e++
        if (pos_since_e > 1) missing_mid_pos = 1
        if (!e_in_step) missing_e = 1
        if (ne > 0) new_step_after_e = 1
        e_in_step = 0
        f_in_step = 0
        after_pos = 1
      }
      next
    }
    /^[ \t]*The[ \t]+.*[ \t]+to[ \t]+forces[ \t]*$/ {
      if (!in_f) { f_bad = 1; next }
      if (f_contrib) {
        if (!f_c_atom_seen || (nat > 0 && f_c_last_idx != nat) || (nat == 0 && f_c_last_idx != f_last_idx)) f_bad = 1
      }
      if (f_tot_in_blk > 0 || !f_atom_seen || f_last_idx < 1 || (nat > 0 && f_last_idx != nat)) f_bad = 1
      f_contrib = 1
      f_c_atom_seen = 0; f_c_gap = 0; f_c_last_idx = 0
      next
    }
    /^[ \t]*atom[ \t]+[0-9]+[ \t]+type[ \t]+[0-9]+[ \t]+force[ \t]*=/ {
      if (!in_f || f_tot_in_blk > 0) { f_bad = 1; next }
      frest = $0
      sub(/^.*force[ \t]*=/, "", frest)
      if (!parse3(frest, fv)) { f_bad = 1; next }
      aidx = $2 + 0
      if (f_contrib) {
        if (f_c_gap) f_bad = 1
        f_c_last_idx++
        if (aidx != f_c_last_idx || aidx > f_last_idx || (nat > 0 && f_c_last_idx > nat)) f_bad = 1
        f_c_atom_seen = 1
      } else {
        if (f_gap_after_atom) f_bad = 1
        f_last_idx++
        if (aidx != f_last_idx || (nat > 0 && f_last_idx > nat)) f_bad = 1
        f_sumsq += fv[1] * fv[1] + fv[2] * fv[2] + fv[3] * fv[3]
        f_atom_seen = 1
      }
      next
    }
    in_f && f_tot_in_blk == 0 {
      if (f_contrib) {
        if (f_c_atom_seen) f_c_gap = 1
      } else {
        if (f_atom_seen) f_gap_after_atom = 1
      }
    }
    END {
      close_tau_blk()
      close_pos_blk()
      close_force_blk()
      if (ne == 0 || n_bad_e > 0 || missing_e || new_step_after_e || missing_prev || dup_conv || after_post_bfgs || cnum_bad || f_bad) exit 1
      if (nat_bad || nat < 1) exit 1
      if (exp_nat > 0 && nat != exp_nat) exit 1
      if (n_conv_total != ne) exit 1
      if (n_hdr > 0 && n_hdr != ne) exit 1
      if ((exp_f == 1 || n_f > 0) && n_f != ne) exit 1
      if (calc == "relax" || calc == "vc-relax") {
        if (bfgs_seen != 1 || bfgs_bad || bfgs_cyc < 1 || ne != bfgs_cyc) exit 1
        if (pre_pos != ne - 1 || missing_mid_pos) exit 1
        if (cnum_cnt != ne - 1 || missing_mid_cnum) exit 1
        if (calc == "relax" && (post_fin_e > 0 || post_fin_f > 0 || post_fin_conv > 0)) exit 1
      } else {
        if (bfgs_bad || (bfgs_cyc > 0 && ne != bfgs_cyc)) exit 1
      }
      exit !(last_e_conv == 1)
    }
  ' "$out_f"
}
ok_out() {  # $1 = 출력 · $2 = calculation — 카드 R1 (r1_check 와 같은 규칙)
  [ -s "$1" ] && grep -aq "JOB DONE" "$1" && ! grep -aq "convergence NOT achieved" "$1" && grep -aq "convergence has been achieved" "$1" || return 1
  last_scf_conv_ok "$1" "$2" "${3:-}" || return 1
  case $2 in relax|vc-relax) grep -aq "bfgs converged" "$1" && ! grep -aq "maximum number of steps has been reached" "$1" || return 1;; esac
  return 0
}
why_bad() {  # $1 = 출력 · $2 = calculation → 못 넘은 까닭 (한 줄)
  local w="" c_chk="$2"
  [ -s "$1" ] || { echo "출력 없음"; return; }
  case $2 in relax|vc-relax)
    grep -aq "bfgs converged" "$1" || { w="$w · bfgs converged 없음"; c_chk="scf"; }
    grep -aq "maximum number of steps has been reached" "$1" && w="$w · 최대 스텝";; esac
  grep -aq "convergence NOT achieved" "$1" && w="$w · SCF 미수렴"
  grep -aq "convergence has been achieved" "$1" || w="$w · 수렴 줄 없음"
  ! grep -aq "convergence NOT achieved" "$1" && grep -aq "convergence has been achieved" "$1" && ! last_scf_conv_ok "$1" "$c_chk" && w="$w · 마지막 SCF 수렴 줄 없음"
  grep -aq "JOB DONE" "$1" || w="$w · JOB DONE 없음"
  echo "${w# · }"
}
finished() { grep -aqE "JOB DONE|convergence NOT achieved|maximum number of steps has been reached" "$1"; }   # 끝까지 돈 출력 (성공이든 실패든)
mine() { for p in $(pgrep -x pw.x 2>/dev/null); do [ "$(readlink -f "/proc/$p/cwd" 2>/dev/null)" = "$RR" ] && echo "$p"; done; }   # 이 폴더를 cwd 로 쓰는 pw.x PID
ram_gb() { awk -v k="$1" 'index($0, k) { v = $(NF-1); u = $NF } END { if (v != "") { if (u == "MB") v /= 1024; else if (u == "KB" || u == "kB") v /= 1048576; printf "%.2f", v } }' "$2"; }   # QE 어림 줄 → GB

# 탐침 (PROBE=1) — 단계마다 PROBE_S 초만 · 끊고 · 남은 pw.x 를 끝내고 · 머리만 남기고 · 다음 단계 (한 단계가 죽어도 간다)
if [ "$PROBE" = 1 ]; then
  : > r0_probe.txt; T0=$(date +%s); rc=0; worst=0; miss=""; over=""; nst=0
  for f in $STEPS; do
    n=${f%.in}; nst=$((nst+1)); a=$(wc -l < gpumem.csv); t1=$(date +%s); err=""
    echo "[$(date '+%F %T')] 탐침 시작 $n (gpumem 줄 $a · $PROBE_S 초)" >> chain.log
    timeout --signal=TERM --kill-after="$PROBE_KILL_S" "$PROBE_S" "$QE_GPU_MPIRUN" --oversubscribe -np "$NGPU" "$PW" -nk 1 -in "$f" > "$n.out" 2> "$n.err"; prc=$?
    el=$(( $(date +%s) - t1 ))
    left=$(mine); k=0   # timeout 의 프로세스 묶음 밖으로 나간 랭크 — TERM → PROBE_KILL_S 초 뒤 KILL (PID 로만)
    while [ -n "$left" ] && [ $k -lt $((PROBE_KILL_S + 10)) ]; do
      if [ $k = 0 ]; then kill -TERM $left 2>/dev/null; elif [ $k -ge "$PROBE_KILL_S" ]; then kill -KILL $left 2>/dev/null; fi
      sleep 1; k=$((k+1)); left=$(mine)
    done
    if [ -n "$left" ]; then
      rc=8; echo "STOP 탐침 $n — pw.x 가 안 끝난다 (PID $(echo $left)) · 뒤 단계는 안 돌린다" > STOPPED.txt
      echo "[$(date '+%F %T')] 멈춤 $n (pw.x 남음)" >> chain.log; break
    fi
    b=$(wc -l < gpumem.csv)
    read -r nsmp smx <<EOF
$(awk -F, -v a="$a" -v b="$b" 'NR > a && NR <= b && $1 ~ /^[ \t]*[0-9]+[ \t]*$/ && $2 ~ /^[ \t]*[0-9]+(\.[0-9]+)?[ \t]*$/ { c++; v = $2 + 0; if (v > m) m = v } END { print c + 0, m + 0 }' gpumem.csv)
EOF
    est=$(ram_gb "Estimated max dynamical RAM per process" "$n.out"); tot=$(ram_gb "Estimated total dynamical RAM" "$n.out")
    sym=$(grep -aE "Sym\. Ops\.|No symmetry found" "$n.out" | head -1 | sed -E 's/^ +//; s/ +/ /g')
    it=$(grep -ac "iteration #" "$n.out")   # 반복 수만 센다 (에너지는 안 읽는다)
    grep -aqiE "Error in routine|cannot allocate|out of memory|CUDA error|cudaError" "$n.out" "$n.err" 2>/dev/null && err=있음
    if [ "$el" -ge "$PROBE_S" ]; then end=시간끝; elif [ "$prc" = 0 ]; then end=스스로끝; else end="rc=$prc"; fi
    if [ -z "$est" ]; then res=못읽음; r0=none; miss="$miss $n"
    else
      r0=$(awk -v e="$est" -v m="$smx" 'BEGIN { x = e + 1.7; y = m / 1024 + 1.1; printf "%.2f", (x > y ? x : y) }')
      if [ -n "$err" ] || { [ "$end" != 시간끝 ] && [ "$end" != 스스로끝 ]; }; then res=멈춤; miss="$miss $n"
      elif [ "${nsmp:-0}" -lt 1 ] || ! awk -v m="$smx" 'BEGIN { exit !(m > 0) }' || [ "${it:-0}" -lt 1 ]; then res=못읽음; r0=none; miss="$miss $n"
      elif awk -v r="$r0" -v l="$LIM" 'BEGIN { exit !(r <= l) }'; then res=통과
      else res=넘음; over="$over $n"; fi
      [ "$r0" != none ] && awk -v r="$r0" -v w="$worst" 'BEGIN { exit !(r > w) }' && worst=$r0
    fi
    echo "STEP=$n NGPU=$NGPU EST_GB=${est:-none} TOTAL_GB=${tot:-none} SMI_MAX_MIB=$smx ITER=$it R0_GB=$r0 LIMIT_GB=$LIM RESULT=$res END=$end WALL_S=$el${err:+ ERR=$err} SYM=${sym:-—}" >> r0_probe.txt
    # 머리 (SCF 앞) + 오류 줄만 남긴다 — 에너지 · 정확도 줄은 남기지 않는다 (결과 전 · 탐침은 메모리만 본다)
    awk '/iteration #|Self-consistent Calculation|total energy|estimated scf accuracy|^ *!/ { cut = 1 }
         !cut { print; next }
         /Error|error|%%%%|cannot allocate|out of memory|CUDA|cudaError/ && !/energy|accuracy|^ *!/ { print }' "$n.out" > "$n.probe.out" && rm -f "$n.out"
    rm -rf "./tmp_$n"
    echo "[$(date '+%F %T')] 탐침 끝 $n (gpumem 줄 $b · $end · $res)" >> chain.log
    sleep "$PROBE_REST_S"
  done
  if [ $rc -ne 0 ]; then per=none; why="끊김 (rc $rc)"
  elif [ -n "$miss" ]; then per=none; why="못읽음 · 멈춤:$miss"
  else per=$worst; why=$([ -n "$over" ] && echo "넘음:$over" || echo "다 통과"); fi
  echo "NGPU=$NGPU PER_CARD_GB=$per BASIS=탐침 잡 ${SLURM_JOB_ID:-0} — 장마다 max(E_pw + 1.7, 실측 최대 + 1.1) GB · $nst 단계 중 최대 · $why (θ 개정 1 B R0)" >> r0_probe.txt
  echo "RC=$rc WALL_S=$(( $(date +%s) - T0 ))" > done.txt
  exit $rc
fi

step_receipt_ok() {  # $1 = 단계 이름 · $2 = 입력 파일 — rc=0 및 입력·PP·출력·런타임 SHA-256 6키 유일 영수증 대조
  local n=$1 f=$2 rp="$1.receipt" r_st r_rc r_in r_pp r_out r_rt cur_in cur_out k
  [ ! -e "$n.tainted" ] || return 1
  [ -s "$rp" ] || return 1
  [ "$(grep -c '[^[:space:]]' "$rp")" = 6 ] || return 1
  for k in STEP RC IN_SHA256 PP_SHA256 OUT_SHA256 RUNTIME_SHA256; do
    [ "$(grep -c "^$k=" "$rp")" = 1 ] || return 1
  done
  r_st=$(sed -n 's/^STEP=//p' "$rp" | head -1)
  r_rc=$(sed -n 's/^RC=//p' "$rp" | head -1)
  r_in=$(sed -n 's/^IN_SHA256=//p' "$rp" | head -1)
  r_pp=$(sed -n 's/^PP_SHA256=//p' "$rp" | head -1)
  r_out=$(sed -n 's/^OUT_SHA256=//p' "$rp" | head -1)
  r_rt=$(sed -n 's/^RUNTIME_SHA256=//p' "$rp" | head -1)
  cur_in=$(sha256sum "$f" | awk '{print $1}')
  cur_out=$(sha256sum "$n.out" | awk '{print $1}')
  [ "$r_st" = "$n" ] && [ "$r_rc" = "0" ] && [ "$r_in" = "$cur_in" ] && [ "$r_pp" = "$PP_LIST_SHA" ] && [ "$r_out" = "$cur_out" ] && [ "$r_rt" = "$RUNTIME_SHA256" ]
}
write_step_receipt() {  # $1 = 단계 이름 · $2 = 입력 파일 — 성공 직후 원자적 영수증 기록
  local n=$1 f=$2 cur_in cur_out tmp="$1.receipt.tmp.$$"
  cur_in=$(sha256sum "$f" | awk '{print $1}') || return 1
  cur_out=$(sha256sum "$n.out" | awk '{print $1}') || return 1
  printf 'STEP=%s\nRC=0\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' "$n" "$cur_in" "$PP_LIST_SHA" "$cur_out" "$RUNTIME_SHA256" > "$tmp" && mv -f "$tmp" "$n.receipt"
}
write_step_postcheck() {  # $1 = 단계 이름 · $2 = 입력 파일 · $3 = 실패 rc — 실패 단계 사후 입력·PP 무결성 통과 증명 (FU P1-2)
  local n=$1 f=$2 frc=$3 cur_in cur_out tmp="$1.postcheck.tmp.$$"
  cur_in=$(sha256sum "$f" | awk '{print $1}') || return 1
  cur_out=$(sha256sum "$n.out" | awk '{print $1}') || return 1
  printf 'STEP=%s\nRC=%s\nPOSTCHECK=ok\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' "$n" "$frc" "$cur_in" "$PP_LIST_SHA" "$cur_out" "$RUNTIME_SHA256" > "$tmp" && mv -f "$tmp" "$n.postcheck"
}
T0=$(date +%s); rc=0; PRESERVE_DONE=0
for f in $STEPS; do
  n=${f%.in}; c=$(calc_of "$f")
  if [ -e "$n.tainted" ]; then
    rc=3
    if [ "$RESUMED_RAN" = 0 ] && [ "$HAS_PREV_STATE" = 1 ]; then
      PRESERVE_DONE=1
    else
      echo "STOP $n — 이전 실행에서 PP/입력 사후 검증 불일치 이력 ($n.tainted) — 재개/재사용 금지 (새 폴더로 재실행)" > STOPPED.txt
    fi
    echo "[$(date '+%F %T')] 재개 거부 $n (오염 이력 $n.tainted · 이전 done 보존: ${PREV_DONE:-없음})" >> resume_refused.log
    echo "[$(date '+%F %T')] 멈춤 $n (오염 이력 $n.tainted · 재개 거부)" >> chain.log; break
  fi
  if [ -s "$n.out" ]; then
    if step_receipt_ok "$n" "$f" && ok_out "$n.out" "$c"; then echo "[$(date '+%F %T')] 건너뜀 $n (이미 성공 · 영수증 일치)" >> chain.log; continue; fi
    if finished "$n.out"; then
      rc=4
      [ "$RESUMED_RAN" = 0 ] && [ "$HAS_PREV_STATE" = 1 ] && PRESERVE_DONE=1
      if ok_out "$n.out" "$c"; then
        [ "$RESUMED_RAN" = 0 ] && [ "$HAS_PREV_STATE" = 1 ] || echo "STOP $n — 성공 영수증 없음 또는 불일치 (이전 rc≠0 · 입력/PP/출력 불일치 가능) · 자동 승격/다시 돌리지 않는다" > STOPPED.txt
        echo "[$(date '+%F %T')] 재개 거부 $n (영수증 없음/불일치 · 이전 done 보존: ${PREV_DONE:-없음})" >> resume_refused.log
        echo "[$(date '+%F %T')] 멈춤 $n (영수증 없음 · 다시 안 돎)" >> chain.log; break
      fi
      why_old=$(why_bad "$n.out" "$c")
      [ "$RESUMED_RAN" = 0 ] && [ "$HAS_PREV_STATE" = 1 ] || echo "STOP $n — 이미 끝까지 돌고 실패한 단계 ($why_old) · 다시 돌리지 않는다 (카드 R1 다시 돌리기는 1저자 결정 · 새 입력 · 새 폴더)" > STOPPED.txt
      echo "[$(date '+%F %T')] 재개 거부 $n (이미 끝까지 돌고 실패한 단계 ($why_old) · 다시 돌리지 않는다 · 이전 done 보존: ${PREV_DONE:-없음})" >> resume_refused.log
      echo "[$(date '+%F %T')] 멈춤 $n (옛 실패 · 다시 안 돎)" >> chain.log; break
    fi
  fi
  [ "$(sha256sum "$RR/SHA256SUMS" | awk '{print $1}')" = "$SUMS_FILE_SHA" ] &&
    [ "$SUMS_FILE_SHA" = "$EXPECTED_SUMS_SHA256" ] &&
    sha256sum -c --quiet "$RR/SHA256SUMS" >/dev/null 2>&1 || {
    rc=3
    if [ "$RESUMED_RAN" = 0 ] && [ "$HAS_PREV_STATE" = 1 ]; then
      PRESERVE_DONE=1
      echo "[$(date '+%F %T')] 재개 거부 $n (단계 시작 전 입력/SHA256SUMS sha256 불일치 · 이전 done/STOP 보존: ${PREV_DONE:-없음})" >> resume_refused.log
    else
      echo "STOP $n — 단계 시작 전 입력/SHA256SUMS sha256 불일치 ($f · 실행 중 변경)" > STOPPED.txt
    fi
    echo "[$(date '+%F %T')] 멈춤 $n (입력 sha256 불일치)" >> chain.log; break
  }
  [ "$(sha256sum "$RR/PSEUDO_SHA256" | awk '{print $1}')" = "$PP_LIST_SHA" ] &&
    [ "$PP_LIST_SHA" = "$EXPECTED_PP_SUMS_SHA256" ] &&
    [ "$ESPRESSO_PSEUDO" = "$PP_LOCAL" ] &&
    pp_files_ok "$ESPRESSO_PSEUDO" || {
    echo "TAINTED $n — 단계 시작 전 pseudo_local 권한/PSEUDO_SHA256 불일치 ($ESPRESSO_PSEUDO)" > "$n.tainted"
    rm -f "$n.receipt"
    rc=3
    if [ "$RESUMED_RAN" = 0 ] && [ "$HAS_PREV_STATE" = 1 ]; then
      PRESERVE_DONE=1
      echo "[$(date '+%F %T')] 재개 거부 $n (단계 시작 전 pseudo_local 권한/PSEUDO_SHA256 불일치 · 이전 done/STOP 보존: ${PREV_DONE:-없음})" >> resume_refused.log
    else
      echo "STOP $n — 단계 시작 전 pseudo_local 권한/PSEUDO_SHA256 sha256 불일치 ($ESPRESSO_PSEUDO)" > STOPPED.txt
    fi
    echo "[$(date '+%F %T')] 멈춤 $n (pseudo 권한/sha256 불일치)" >> chain.log; break
  }
  ts=$(date +%Y%m%d_%H%M%S)
  bk_moved=""
  for x in "$n.out" "$n.err" "tmp_$n" "$n.receipt" "$n.postcheck"; do
    if [ -e "$x" ]; then
      bk="$x.incomplete_$ts"
      if [ -e "$bk" ] || ! mv "$x" "$bk" || [ -e "$x" ]; then
        for rb in $bk_moved; do mv "$rb.incomplete_$ts" "$rb" 2>/dev/null; done
        rc=2
        if [ "$RESUMED_RAN" = 0 ] && [ "$HAS_PREV_STATE" = 1 ]; then
          PRESERVE_DONE=1
          echo "[$(date '+%F %T')] 재개 거부 $n (덜 끝난 $x 백업 이동 실패 · 원본/기존 done·STOP 보존: ${PREV_DONE:-없음})" >> resume_refused.log
        else
          echo "STOP $n — 덜 끝난 $x 백업 이동 실패 (원본 보호 · 덮지 않는다)" > STOPPED.txt
        fi
        echo "[$(date '+%F %T')] 멈춤 $n (백업 이동 실패 $x)" >> chain.log
        break 2
      fi
      bk_moved="$bk_moved $x"
      echo "[$(date '+%F %T')] 덜 끝난 $x → $bk (처음부터)" >> chain.log
    fi
  done
  if [ "$RESUMED_RAN" = 0 ]; then
    RESUMED_RAN=1
    rm -f done.txt STOPPED.txt
  fi
  echo "[$(date '+%F %T')] 시작 $n (gpumem 줄 $(( $(wc -l < gpumem.csv) )))" >> chain.log
  "$QE_GPU_MPIRUN" --oversubscribe -np "$NGPU" "$PW" -nk 1 -in "$f" > "$n.out" 2> "$n.err"; prc=$?
  # FU P1-2: pw.x 성공·실패(rc≠0 포함) 여부와 무관하게 단계 종료 뒤 입력/PP 사후 검증을 항상 선행한다
  [ "$(sha256sum "$RR/SHA256SUMS" | awk '{print $1}')" = "$SUMS_FILE_SHA" ] &&
    [ "$SUMS_FILE_SHA" = "$EXPECTED_SUMS_SHA256" ] &&
    sha256sum -c --quiet "$RR/SHA256SUMS" >/dev/null 2>&1 || {
    echo "TAINTED $n — 단계 종료 뒤 입력/SHA256SUMS sha256 불일치 ($f · prc=$prc)" > "$n.tainted"
    rm -f "$n.receipt" "$n.postcheck"
    rc=3; echo "STOP $n — 단계 종료 뒤 입력/SHA256SUMS sha256 불일치 ($f · 실행 중 변경 · prc=$prc)" > STOPPED.txt
    echo "[$(date '+%F %T')] 멈춤 $n (종료 뒤 입력 sha256 불일치 · prc=$prc)" >> chain.log; break
  }
  [ "$(sha256sum "$RR/PSEUDO_SHA256" | awk '{print $1}')" = "$PP_LIST_SHA" ] &&
    [ "$PP_LIST_SHA" = "$EXPECTED_PP_SUMS_SHA256" ] &&
    [ "$ESPRESSO_PSEUDO" = "$PP_LOCAL" ] &&
    pp_files_ok "$ESPRESSO_PSEUDO" || {
    echo "TAINTED $n — 단계 종료 뒤 pseudo_local/PSEUDO_SHA256 sha256 불일치 ($ESPRESSO_PSEUDO · prc=$prc)" > "$n.tainted"
    rm -f "$n.receipt" "$n.postcheck"
    rc=3; echo "STOP $n — 단계 종료 뒤 pseudo_local/PSEUDO_SHA256 sha256 불일치 ($ESPRESSO_PSEUDO · 실행 중 변경 · prc=$prc)" > STOPPED.txt
    echo "[$(date '+%F %T')] 멈춤 $n (종료 뒤 pseudo sha256 불일치 · prc=$prc)" >> chain.log; break
  }
  if [ $prc -ne 0 ] || ! ok_out "$n.out" "$c"; then
    rc=$prc; [ $rc -eq 0 ] && rc=4
    rm -f "$n.receipt"
    write_step_postcheck "$n" "$f" "$rc" || rm -f "$n.postcheck"
    echo "STOP $n rc=$rc ($(why_bad "$n.out" "$c") — 카드 R1 · 뒤 단계는 안 돌린다)" > STOPPED.txt
    echo "[$(date '+%F %T')] 멈춤 $n rc=$rc" >> chain.log; break
  fi
  rm -f "$n.postcheck"
  write_step_receipt "$n" "$f" || {
    rc=2; echo "STOP $n — 성공 영수증 기록 실패" > STOPPED.txt
    echo "[$(date '+%F %T')] 멈춤 $n (영수증 기록 실패)" >> chain.log; break
  }
  rm -rf "./tmp_$n"
  echo "[$(date '+%F %T')] 끝 $n ($c · gpumem 줄 $(( $(wc -l < gpumem.csv) )))" >> chain.log
done
[ "$PRESERVE_DONE" = 1 ] && [ -n "$PREV_DONE" ] && printf '%s\n' "$PREV_DONE" > done.txt ||
echo "RC=$rc WALL_S=$(( $(date +%s) - T0 ))" > done.txt
exit $rc
