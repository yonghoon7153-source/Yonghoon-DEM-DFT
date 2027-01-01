#!/usr/bin/env bash
# Li₂S 양극 도핑 0 단계 — kgy 러너: S0-1 (UMA 이완 → 고르기 · 풀어낸 상태 · 앞방향 11 · QE 입력) → S0-2 (QE scf 11 · GPU) → 회수 ·
#   MODE=S03 이면 S0-3 (UMA NEB — 회수된 S0 원자료의 C* · 풀어낸 상태에서 탈출 · 첫 껍질 · 먼 경로 → E3 줄 · G0 ⑥ 고르기) ·
#   MODE=S04 이면 S0-4 (DFT E4 이온 이완 4 · GPU pw.x) · MODE=S05 이면 S0-5 (DFT NEB 두 경로 — 끝점 이완 2 + neb.x no-CI → CI · GPU) ·
#   MODE=S06 이면 S0-6 · S0-7 (UMA 역방향 힘 + E1 기준상 이완 → 껍질 LP → 이긴 상만 DFT vc-relax · GPU · 구동기 li2s_stage0_refs.py) ·
#   MODE=S08 이면 S0-8 (띠틈 — 다섯 셀마다 SCF → 고정 점유 nscf · GPU pw.x · 구동기 li2s_stage0_gap.py).
# (트랙 Li₂S 양극 도핑 · 1저자 = 재민 · 계산 쪽 결정 = 사용자 · 블록 노트 kb/projects/li2s_stage0_kgy_blocks_2026_12_16.md ·
#  S0-3 블록 노트 kb/projects/li2s_stage0_s03_kgy_blocks_2026_12_17.md · S0-4 · S0-5 블록 노트 kb/projects/li2s_stage0_s045_kgy_blocks_2026_12_17.md ·
#  S0-6 · S0-7 블록 노트 kb/projects/li2s_stage0_s067_kgy_blocks_2026_12_23.md ·
#  S0-8 블록 노트 kb/projects/li2s_stage0_s08_kgy_blocks_2026_12_24.md)
#
#   PY=<uma python> PWX=<GPU pw.x> SEAL=<봉인 sha256> [NSHARD=2] [GPU_WAIT_MAX=21600] \
#     bash tools/doping/run_li2s_stage0_kgy.sh <W 저장소 worktree> <R 실행 폴더>        (tmux 안에서)
#   MODE=S03 PY=<uma python> SEAL=<봉인> SRC=<S0 원자료 · 저장소 상대> SRC_SUMS=<그 SHA256SUMS 의 sha256> EXPECT_PLAN=<경로 수> \
#     [NSHARD=2] bash tools/doping/run_li2s_stage0_kgy.sh <W> <R>                       (tmux 안에서 · pw.x 안 씀)
#   MODE=S04 PY=<uma python> PWX=<GPU pw.x> SEAL=<봉인> SRC=<S0 원자료> SRC_SUMS=<지문> EXPECT_PLAN=<S0-4 계획 해시> CAP_GPUH=<GPU-h> \
#     bash tools/doping/run_li2s_stage0_kgy.sh <W> <R4>                                  (tmux 안에서)
#   MODE=S05 … (S0-4 와 같음 · EXPECT_PLAN = S0-5 계획 해시) NEBX=<GPU neb.x> SRC3=<S0-3 원자료> SRC3_SUMS=<지문> PLAN4=<S0-4 계획 해시> \
#     S04_RUN=<S0-4 실행 폴더> bash tools/doping/run_li2s_stage0_kgy.sh <W> <R5>
#   MODE=S06 PY=<uma python> PWX=<GPU pw.x> SEAL=<봉인> EXPECT_PLAN=<계획 해시> CAP_GPUH=<GPU-h · vc-relax 몫> [NSHARD=2] [UMA_CAP_H=6] \
#     bash tools/doping/run_li2s_stage0_kgy.sh <W> <R6>                                  (tmux 안에서 · 원자료 경로 · 지문은 구동기에 있다)
#   MODE=S08 PY=<uma python> PWX=<GPU pw.x> SEAL=<봉인> EXPECT_PLAN=<계획 해시> CAP_GPUH=<GPU-h> \
#     bash tools/doping/run_li2s_stage0_kgy.sh <W> <R8>                                  (tmux 안에서 · UMA 안 씀)
#   MODE=S2 BUNDLE=A|B|C PY=<uma python> PWX=<GPU pw.x> SEAL=<봉인> TARGETS=<대상 파일 (저장소 경로)> PP_TAR=<GBRV 묶음 (절대경로)> EXPECT_PLAN=<계획 해시> CAP_GPUH=<GPU-h> \
#     bash tools/doping/run_li2s_stage0_kgy.sh <W> <R2>                                  (2 단계 · tmux 안에서 · UMA 안 씀 · 구동기 li2s_stage2.py)
#   bash tools/doping/run_li2s_stage0_kgy.sh --selftest
#
# S0-4 · S0-5 단계: CHECK (pw.x · neb.x 링크 (CUDA · 같은 libmpi) · 빈 입력 머리 · 봉인 · 판 · 원자료 · 입력 계획 = EXPECT_PLAN · init) →
#   J (구동기 dft-next 가 내는 잡을 차례로 · 잡마다 GPU 문 · 비용 상한 (CAP_GPUH · segments.tsv) · GPU 줄 없으면 끊음 · E4 첫 SCF ≠ S0-2 면 끊음 ·
#     잠깐 멈춤 PAUSE_NOW (EXIT 로 깨끗이) · PAUSE_AFTER (잡 끝나고) · 끝나면 dft-check 가 기록 (ok · failed · flagged) — failed 도 적고 다음 잡) →
#   C (dft-collect — 회수 묶음을 쓰고 ok 아닌 잡이 있으면 멈춤) → END / STOP / PAUSED.
#
# S0-6 · S0-7 단계: CHECK (위와 같음 + UMA 체크포인트 해시 · 단일점 1) → V (UMA 조각 NSHARD 개 · 과제마다 기록 · 메모리 부족 과제가 남으면 한 조각으로 한 번 더) →
#   P (껍질 LP · 이긴 상 · vc-relax 입력 — 기준을 어기면 멈춤) → J (이긴 상 vc-relax · 위와 같은 고리) → C → END / STOP / PAUSED.
#
# S0-8 단계: S0-4 와 같은 고리 (CHECK → J → C) — 셀마다 SCF 다음에 그 밀도를 읽는 nscf · 기록된 잡의 파동함수만 지운다 (밀도는 둔다).
#
# 2 단계 (S2): S0-8 과 같은 고리 (CHECK → J → C) — BUNDLE A = 작은 셀 (kgy) · B = 큰 셀 (gabia) · C = 장벽 (kgy · A · B 를 읽은 뒤) · 새 원소의 PP 는 dft-init 이 PP_TAR 에서 꺼낸다.
#
# S0-3 단계: CHECK (봉인 · fairchem/ase 판 · UMA 체크포인트 해시 · 단일점 1 · 원자료 지문 · 경로 계획 = EXPECT_PLAN) →
#   N (NEB 조각 NSHARD 개 · 배경 · 조각마다 로그 · rc — 실패 경로 (끝점 이완 미수렴 · NEB 미수렴 · 판독 실패) 는 failed 로 적고 다음 경로로 간다 ·
#   예외 · 단일점 대조 실패는 그 조각이 바로 멈춘다 (rc ≠ 0 → 러너 멈춤)) →
#   C (neb-collect — E3 줄 · G0 ⑥ 고르기를 쓰고, 실패 경로가 있거나 고르기 불가면 멈춤) → END / STOP.
#
# 단계 (state.txt 의 PHASE — watch 가 읽는다):
#   CHECK  pw.x 링크 (MPI · CUDA) · 빈 입력 머리 (판) · 구동기 check (봉인 · fairchem/ase 판 · UMA 체크포인트 해시 · 단일점 1)
#   U      UMA 이완 조각 NSHARD 개 (배경 · 조각마다 로그 · rc) — 하나라도 rc≠0 이면 멈춤 (다시 돌리면 기록된 배치는 건너뛴다)
#   P      고르기 → 풀어낸 상태 → E2 → 앞방향 11 → QE scf 입력 11 (빠짐 · 실패가 있으면 구동기가 멈춘다 — QE 입력 없음)
#   D      pw.x scf 11 을 차례로 (GPU · -np 1 -nk 1 · OMP 1) — 이미 끝난 역할은 건너뛰고 · 처음 나쁜 역할에서 멈춘다
#   C      qe-collect (G0 앞방향 행 · 벽시계)
#   END / STOP
#
# 지키는 것: 실행 폴더마다 러너 하나 (flock) · 시작할 때 도구를 실행 폴더 snap/ 으로 떠서 거기서 돈다 (worktree 가 바뀌어도 도는 런은 안 바뀐다) ·
#   단계마다 GPU 가 비었는지 본다 (합계 ≤ 8000 MiB · 1024 MiB 넘는 계산 프로세스 없음 — 다른 잡이면 GPU_WAIT_MAX 초까지 기다린 뒤 멈춤 ·
#   프로세스별 조회가 'Process-level GPU information is restricted.' 한 줄로 막힌 계정이면 (kgy · 사용자 12-17 '합계와 사용률')
#   합계 ≤ 8000 MiB + 5 초 간격 사용률 3 번이 다 정수 ≤ GPU_UTIL_MAX (30 %) 일 때만 비었다고 보고 그 판단 한 줄을 runner.log · gpu_gate.txt 에 남긴다
#   (kgy 는 우리 잡이 없어도 사용률 13–20 % · 메모리 ≈ 3.8 GB 가 늘 잡힌다 — 12-17 읽기 확인 · 12-09 에도 3,953 MiB → 사용자 12-17 '30 % 로 올림') ·
#   다른 오류 글 · 빈 출력 · 정수 아닌 줄 · 시간 초과는 전부 바쁨 (모르면 안 쓴다) · nvidia-smi 는 부를 때마다 timeout -k 2 10) ·
#   pw.x 가 GPU 줄 없이 k 점 줄을 찍으면 (CPU 빌드) 바로 끊고 멈춘다 · 끝난 scf 의 파동함수 파일은 지운다 (전하밀도 · xml 은 둔다).
#
# ⛔ 이 도구가 못 하는 것
#   · 결과를 판정하지 않는다 — 판정은 구동기 (li2s_stage0_run.py qe-check · status) 가 미리 정한 기준으로 한다.
#   · 멈춘 자리를 고치지 않는다 (미수렴 scf 를 다시 돌리거나 설정을 바꾸지 않는다) — 사용자 결정.
#   · 남의 잡을 죽이지 않는다 — 끊는 것은 이 러너가 띄운 PID 뿐이다.
#   · GPU 가 비었는지는 시작 순간만 본다 — 도는 동안 다른 잡이 붙으면 막지 못한다 (gpumem.csv 에 남는다).
#   · 막힌 갈래의 GPU 문 (GN 조임 12-17) 은 표본 셋 (5 초 간격 · 한 조회에 메모리 · 사용률 · 꼭 한 줄 두 칸 · 칸마다 정수 1–6 자리) 이 다 문턱 안일 때만
#     비었다고 본다 — 그래도 '우리 잡이 없을 때의 바탕' 과 '작은 남의 잡' 은 못 가른다 (문턱 아래의 남의 잡은 비었다고 읽는다).
#   · QE 의 EXIT 처리 (relax · neb.x 가 <prefix>.EXIT 를 언제 보는지) 는 시험 대역으로만 봤다 — 안 멈추면 EXIT_WAIT 초 뒤 끊는다.
set -u

GPU_RESTRICTED_MSG='Process-level GPU information is restricted.'   # kgy 비루트 계정의 프로세스별 조회 응답 (사용자 진단 12-17 · 종료 1)
GPU_MEM_MAX=8000  # 막힌 갈래의 표본마다 메모리 문턱 (MiB) — 첫 합계 문턱과 같은 수
GPU_UTIL_MAX=30   # 막힌 갈래의 사용률 문턱 (%) — kgy 바탕 13–20 % (우리 잡 없을 때 · 12-17) · 사용자 12-17 '30 % 로 올림' (블록 ① 과 같은 수)
_nvq() { timeout -k 2 "${NV_TIMEOUT:-10}" nvidia-smi "$@"; }   # nvidia-smi 한 번 — 멈춘 드라이버가 러너를 붙잡지 않게 (넘으면 rc 124 = 모름)
_trim() { local t=$1; t=${t#"${t%%[![:space:]]*}"}; printf '%s' "${t%"${t##*[![:space:]]}"}"; }   # 앞뒤 공백 · 줄바꿈만 뗀다 (멈춤 글에만 쓴다)
_sp() { local t=$1; t=${t#"${t%%[! ]*}"}; printf '%s' "${t%"${t##*[! ]}"}"; }   # 앞뒤 빈칸 (스페이스) 만 뗀다 — 안쪽 빈칸은 둔다 ('2 1' 은 정수가 아니다)

_gpu_sample() {   # 표본 하나 (GN 조임 · 12-17) — 메모리 · 사용률을 한 조회로: 종료 0 · 꼭 한 줄 · 꼭 두 칸 · 칸마다 앞뒤 빈칸만 떼고 ^[0-9]{1,6}$
  # → 0 이면 GS_MEM · GS_UTIL · 1 이면 GS_STATE (실패 상태 — 조회 실패 · 줄 · 칸 · 정수 아님)
  local o rc m u
  GS_MEM=; GS_UTIL=; GS_STATE=
  o=$(_nvq --query-gpu=memory.used,utilization.gpu --format=csv,noheader,nounits 2>/dev/null; printf 'x%d' "$?")
  rc=${o##*x}; o=${o%x*}
  [ "$rc" = 0 ] || { GS_STATE="조회 실패 (종료 $rc)"; return 1; }
  o=${o%$'\n'}
  case $o in *$'\n'*) GS_STATE="한 줄이 아니다"; return 1;; esac
  case $o in *,*,*|'') GS_STATE="두 칸이 아니다 ($(printf '%s' "$o" | tr -d ',' | cut -c1-40))"; return 1;; *,*) ;;
    *) GS_STATE="두 칸이 아니다 ($(printf '%s' "$o" | cut -c1-40))"; return 1;; esac
  m=$(_sp "${o%%,*}"); u=$(_sp "${o#*,}")
  [[ $m =~ ^[0-9]{1,6}$ && $u =~ ^[0-9]{1,6}$ ]] || { GS_STATE="정수 아님 (메모리 '${m:0:20}' · 사용률 '${u:0:20}')"; return 1; }
  GS_MEM=$m; GS_UTIL=$u
}

_gpu_free_q() {   # 0 = 비었다 · 1 = 다른 잡 또는 모름 (모르면 안 쓴다) — 블록 ① 과 같은 문턱
  # GPU_NOTE = 프로세스별 조회가 막혀 표본으로 판단했을 때 남길 한 줄 (표본 셋 그대로) · GPU_WHY = 바쁨 · 모름의 이유 (state · 멈춤 줄)
  local q used apps rc line i us=
  GPU_NOTE=; GPU_WHY=
  q=$(_nvq --query-gpu=memory.used,memory.total --format=csv,noheader,nounits 2>/dev/null | head -1)
  used=${q%%,*}; used=${used// /}
  [[ $used =~ ^[0-9]+$ ]] || { GPU_WHY="GPU 합계를 못 읽음"; return 1; }
  [ "$used" -le 8000 ] || { GPU_WHY="합계 ${used} MiB > 8000"; return 1; }
  apps=$(_nvq --query-compute-apps=pid,used_memory --format=csv,noheader,nounits 2>&1; printf 'x%d' "$?"); rc=${apps##*x}; apps=${apps%x*}
  if [ "$rc" = 0 ]; then   # 줄마다 'pid, MiB' (정수 둘) — 다른 꼴이 하나라도 있으면 모름
    while IFS= read -r line; do
      [ -z "${line//[[:space:]]/}" ] && continue
      [[ $line =~ ^[[:space:]]*[0-9]+,[[:space:]]*([0-9]+)[[:space:]]*$ ]] || { GPU_WHY="프로세스 줄을 못 읽음 ($(_trim "$line" | cut -c1-60))"; return 1; }
      [ "${BASH_REMATCH[1]}" -lt 1024 ] || { GPU_WHY="계산 프로세스 ${BASH_REMATCH[1]} MiB ≥ 1024"; return 1; }
    done <<< "$apps"
    return 0
  fi
  # 막힌 갈래 — 종료 꼭 1 · 출력이 꼭 그 글 (끝 줄바꿈 하나까지만 · 앞뒤 빈칸 · 빈 줄 · 다른 줄이 붙으면 아니다)
  { [ "$rc" = 1 ] && { [ "$apps" = "$GPU_RESTRICTED_MSG" ] || [ "$apps" = "$GPU_RESTRICTED_MSG"$'\n' ]; }; } \
    || { GPU_WHY="프로세스별 조회 실패 (종료 $rc · $(_trim "$apps" | head -1 | cut -c1-60))"; return 1; }
  for ((i = 1; i <= 3; i++)); do   # 표본 셋 (산술 고리 · 고정) — 5 초 간격 · 표본마다 메모리 ≤ GPU_MEM_MAX · 사용률 ≤ GPU_UTIL_MAX
    if [ "$i" -gt 1 ]; then sleep "${GPU_UTIL_GAP:-5}" || { GPU_WHY="프로세스별 조회 막힘 · 표본 사이 sleep 실패 (표본 ${us:-없음})"; return 1; }; fi
    _gpu_sample || { GPU_WHY="프로세스별 조회 막힘 · 표본 $i ${GS_STATE} (앞 표본 ${us:-없음})"; return 1; }
    us="${us:+$us · }${GS_MEM}/${GS_UTIL}"
    { [ "$GS_MEM" -le "$GPU_MEM_MAX" ] && [ "$GS_UTIL" -le "$GPU_UTIL_MAX" ]; } \
      || { GPU_WHY="프로세스별 조회 막힘 · 표본 (MiB/%) ${us} — 표본 $i 이 문턱 (메모리 ≤ ${GPU_MEM_MAX} MiB · 사용률 ≤ ${GPU_UTIL_MAX} %) 넘음"; return 1; }
  done
  GPU_NOTE="GPU 프로세스별 조회 막힘 → 표본 3 개 (메모리 MiB/사용률 %) ${us} 로 판단 (사용자 12-17 '합계와 사용률' · '30 % 로 올림' · GN 조임)"
  return 0
}

_gpu_gate_note() {   # $1 = 실행 폴더 — 막힌 갈래로 판단했으면 그 한 줄을 화면 (runner.log) 과 gpu_gate.txt (watch) 에 남긴다
  [ -n "${GPU_NOTE:-}" ] || return 0
  echo "[러너] $GPU_NOTE"
  printf '%s\t%s\t%s\n' "$(date '+%F %T')" "${PHASE:-?}" "$GPU_NOTE" >> "$1/gpu_gate.txt"
}

gpu_wait() {   # 비었다고 볼 때까지 GPU_POLL 초마다 — 바쁨 · 모름이 GPU_WAIT_MAX 초 넘게 가면 멈춤 (막힌 갈래로 판단했으면 그 한 줄을 남긴다)
  local t0; t0=$(date +%s)   # st · stop 은 러너 몸통에 있다 (selftest 는 대역을 둔다)
  while ! _gpu_free_q; do
    [ $(( $(date +%s) - t0 )) -ge "$GPU_WAIT_MAX" ] && stop "GPU 가 ${GPU_WAIT_MAX} 초 동안 안 비었다 (다른 잡 또는 GPU 상태를 못 읽음 — ${GPU_WHY})"
    st "$PHASE" "GPU 대기 — ${GPU_WHY} (다른 잡 또는 GPU 상태를 못 읽음)"
    sleep "$GPU_POLL"
  done
  _gpu_gate_note "$R"
}

_ldd_has_cuda() {   # $1 = pw.x · 0 = CUDA 라이브러리가 링크돼 있다
  ldd "$1" 2>/dev/null | grep -aqE '(^|[[:space:]/])libcu(da|dart|dafor|blas|blasLt|fft|solver|rand|sparse)\.so'
}

_s03_env_ok() {   # MODE=S03 환경 — SRC 는 저장소 안 상대 경로 (절대 · .. 금지) · SRC_SUMS 는 64 자리 16진 · EXPECT_PLAN 은 비지 않음 (0 = 맞음)
  case "${SRC:-}" in ''|/*|*..*) echo "⛔ SRC 는 저장소 안 상대 경로 (${SRC:-없음})"; return 1;; esac
  printf '%s' "${SRC_SUMS:-}" | grep -qxE '[0-9a-f]{64}' || { echo "⛔ SRC_SUMS 는 64 자리 16진 (원자료 SHA256SUMS 의 sha256)"; return 1; }
  [ -n "${EXPECT_PLAN:-}" ] || { echo "⛔ EXPECT_PLAN (블록이 박은 경로 수) 이 없다"; return 1; }
}

_gpu_sample_line() {   # 도는 동안 표본 한 줄 (gpumem.csv) — ok 는 '시각, 메모리, 사용률, ok' · 실패는 '시각, -, -, 실패 상태' (GN 조임 12-17 · 버리지 않는다)
  if _gpu_sample; then printf '%s, %s, %s, ok\n' "$(date +%s)" "$GS_MEM" "$GS_UTIL"
  else printf '%s, -, -, %s\n' "$(date +%s)" "$(printf '%s' "$GS_STATE" | tr -d ',\n')"; fi
}

_ldd_mpi() { ldd "$1" 2>/dev/null | awk '/libmpi\.so/ {print $3; exit}'; }   # 링크된 libmpi (pw.x · neb.x 가 같은 빌드인지 본다)

_no_gpu_line() {   # $1 잡 폴더 · $2 출력 · $3 pw|neb → 0 = k 점 줄을 찍었는데 GPU 줄이 없는 출력이 있다 (CPU 빌드 — 끊는다 · 구동기가 failed 로 적는다)
  local f
  if [ "$3" = pw ]; then
    f="$1/$2"; grep -aq 'number of k points=' "$f" 2>/dev/null && ! grep -aq 'GPU acceleration is ACTIVE' "$f" 2>/dev/null; return
  fi
  for f in "$1"/tmp/*/PW.out; do
    [ -e "$f" ] && grep -aq 'number of k points=' "$f" && ! grep -aq 'GPU acceleration is ACTIVE' "$f" && return 0
  done
  return 1
}

qe_launch() {   # $1 잡 폴더 · $2 pw|neb · $3 입력 · $4 출력 → QPID (S0-4 · S0-5 · 배경)
  # QE 는 제 세션으로 (setsid — 배경 서브셸은 묶음 우두머리가 아니라 포크 없이 같은 PID · QPID = QE) — tmux 창이 닫히거나 (HUP) Ctrl-C 여도
  # 신호가 QE 에 바로 안 가고 러너 (on_sig) 가 EXIT 로 깨끗이 세운다 · 끊을 때는 kill_qe 가 QPID 와 그 자식만 끊는다
  if [ "$2" = pw ]; then
    ( cd "$1" && export OMP_NUM_THREADS=1 && exec setsid "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$PWX" -nk 1 -in "$3" > "$4" 2> "${4%.out}.err" ) &
  else
    ( cd "$1" && export OMP_NUM_THREADS=1 && exec setsid "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$NEBX" -inp "$3" > "$4" 2> "${4%.out}.err" ) &
  fi
  QPID=$!
}

gpuh() { awk -v s="$1" 'BEGIN {printf "%.2f", s / 3600}'; }   # 초 → GPU-h (두 자리)

_hex64() { printf '%s' "${1:-}" | grep -qxE '[0-9a-f]{64}'; }
_relrepo() { case "${1:-}" in ''|/*|*..*) return 1;; esac; }   # 저장소 안 상대 경로 (절대 · .. 금지)

_plan_cap_ok() {   # MODE=S04 · S05 · S06 · S08 · S2 가 같이 쓰는 둘 (0 = 맞음)
  _hex64 "${EXPECT_PLAN:-}" || { echo "⛔ EXPECT_PLAN 은 64 자리 16진 (블록이 박은 입력 계획 해시)"; return 1; }
  [[ ${CAP_GPUH:-} =~ ^[1-9][0-9]{0,3}$ ]] || { echo "⛔ CAP_GPUH 는 1–9999 정수 (GPU-h · 비용 상한 · 사용자 결정)"; return 1; }
}

_s045_env_ok() {   # MODE=S04 · S05 환경 (0 = 맞음) — 저장소 상대 경로 · 64 자리 16진 지문 · CAP_GPUH 1–9999 정수 (비용 상한 GPU-h · 사용자 결정 값) ·
  #                  S05 는 S0-3 원자료 (SRC3 · SRC3_SUMS) · S0-4 계획 해시 (PLAN4) · S0-4 실행 폴더 (S04_RUN) · neb.x (NEBX)
  _relrepo "${SRC:-}" || { echo "⛔ SRC 는 저장소 안 상대 경로 (${SRC:-없음})"; return 1; }
  _hex64 "${SRC_SUMS:-}" || { echo "⛔ SRC_SUMS 는 64 자리 16진 (S0 원자료 SHA256SUMS 의 sha256)"; return 1; }
  _plan_cap_ok || return 1
  [ "$MODE" = S05 ] || return 0
  _relrepo "${SRC3:-}" || { echo "⛔ SRC3 는 저장소 안 상대 경로 (${SRC3:-없음})"; return 1; }
  _hex64 "${SRC3_SUMS:-}" || { echo "⛔ SRC3_SUMS 는 64 자리 16진 (S0-3 원자료 SHA256SUMS 의 sha256)"; return 1; }
  _hex64 "${PLAN4:-}" || { echo "⛔ PLAN4 는 64 자리 16진 (S0-4 입력 계획 해시)"; return 1; }
  { [ -n "${S04_RUN:-}" ] && [ -d "$S04_RUN" ]; } || { echo "⛔ S04_RUN (S0-4 실행 폴더) 이 없다 (${S04_RUN:-없음})"; return 1; }
  [ -n "${NEBX:-}" ] || { echo "⛔ NEBX (GPU neb.x) 가 없다"; return 1; }
}

_s06_env_ok() {   # MODE=S06 환경 (0 = 맞음) — 계획 해시 64 자리 · CAP_GPUH 1–9999 정수 · NSHARD 1–4 (원자료 경로 · 지문은 구동기가 갖고 있다)
  _plan_cap_ok || return 1
  [[ ${NSHARD:-2} =~ ^[1-4]$ ]] || { echo "⛔ NSHARD 는 1–4 (${NSHARD:-})"; return 1; }
  [[ ${UMA_CAP_H:-6} =~ ^([1-9]|1[0-9]|2[0-4])$ ]] || { echo "⛔ UMA_CAP_H 는 1–24 (시간)"; return 1; }
}

_s2_env_ok() {   # MODE=S2 환경 (0 = 맞음) — 잡 묶음 (A 작은 셀 · B 큰 셀 · C 장벽) · 대상 파일 (저장소 상대 경로) · GBRV 묶음 (절대경로 · 처음 시작할 때만 연다) · 계획 해시 · 비용 상한
  [[ ${BUNDLE:-} =~ ^[ABC]$ ]] || { echo "⛔ BUNDLE 은 A · B · C 가운데 하나 (${BUNDLE:-없음})"; return 1; }
  _relrepo "${TARGETS:-}" || { echo "⛔ TARGETS 는 저장소 안 상대 경로 (${TARGETS:-없음})"; return 1; }
  [[ ${PP_TAR:-} == /* ]] || { echo "⛔ PP_TAR 는 GBRV 묶음의 절대경로 (${PP_TAR:-없음})"; return 1; }
  _plan_cap_ok
}

if [ "${1:-}" = "--selftest" ]; then
  T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; ok=0; n=0
  _t() { n=$((n+1)); if [ "$1" = 0 ]; then ok=$((ok+1)); echo "  ✓ $2"; else echo "  ✗ $2"; fi; }
  mkdir -p "$T/bin"
  cat > "$T/bin/nvidia-smi" <<'EOS'
#!/bin/bash
case "$*" in
  *memory.used,utilization.gpu*) n=$(cat "$FSC" 2>/dev/null); n=${n:-0}; echo $((n + 1)) > "$FSC"   # 표본 — 부를 때마다 FS 의 다음 칸 ('|' 로 나눔 · 끝나면 마지막)
                     IFS='|' read -r -a v <<< "${FS:-}"; i=$(( n < ${#v[@]} ? n : ${#v[@]} - 1 ))
                     case "${v[$i]}" in RC*) exit "${v[$i]#RC}";; esac; printf '%b' "${v[$i]}";;
  *query-gpu*) echo "${FU-500}, 24576";;
  *query-compute-apps*) [ -n "${FSLEEP:-}" ] && sleep "$FSLEEP"
                        if [ -n "${FAE:-}" ]; then printf '%b' "${FA:-}" >&2; else printf '%b' "${FA:-}"; fi; exit "${FRC:-0}";;
esac
EOS
  cat > "$T/bin/ldd" <<'EOS'
#!/bin/sh
printf '%b' "$FL"
EOS
  chmod +x "$T/bin/nvidia-smi" "$T/bin/ldd"
  P0=$PATH; PATH="$T/bin:$PATH"
  M=$GPU_RESTRICTED_MSG
  FU=500 FA='' _gpu_free_q; _t $? "GPU 빈 것 (500 MiB · 프로세스 없음) → 비었다"
  FU=3800 FA='1234, 600\n' _gpu_free_q; _t $? "작은 프로세스 600 MiB 하나 → 비었다"
  FU=9000 FA='' _gpu_free_q; [ $? -ne 0 ]; _t $? "음성: 합계 9000 MiB → 바쁨"
  FU=3000 FA='1234, 2048\n' _gpu_free_q; [ $? -ne 0 ]; _t $? "음성: 2048 MiB 계산 프로세스 → 바쁨"
  FU='' FA='' _gpu_free_q; [ $? -ne 0 ]; _t $? "음성: nvidia-smi 값을 못 읽으면 → 바쁨 (모르면 안 쓴다)"
  FU='[N/A]' FA='' _gpu_free_q; [ $? -ne 0 ] && [ "$GPU_WHY" = "GPU 합계를 못 읽음" ]; _t $? "음성: 합계가 정수가 아니면 → 바쁨 (이유 = 합계를 못 읽음)"
  FU=500 FA='1234, [N/A]\n' _gpu_free_q; [ $? -ne 0 ] && [[ $GPU_WHY == *'프로세스 줄을 못 읽음'* ]]; _t $? "음성: 종료 0 인데 정수 아닌 프로세스 줄 → 바쁨"
  FU=500 FA="$M\n" FRC=0 _gpu_free_q; [ $? -ne 0 ] && [[ $GPU_WHY == *'프로세스 줄을 못 읽음'* ]]; _t $? "음성: 막힘 글이라도 종료 0 이면 막힌 갈래가 아니다 (프로세스 줄로 읽음 → 바쁨)"
  export GPU_UTIL_GAP=0 FSC="$T/s.ctr"
  ok3() { FU=${2:-3817} FA="$M\n" FRC=1 FS="$1" _gpu_free_q; }   # 막힌 갈래 (종료 1 · 그 글 한 줄) + 표본 FS
  : > "$FSC"; ok3 '3817, 0\n|3820, 0\n|3819, 1\n'; r=$?
  [ $r -eq 0 ] && [ "$GPU_NOTE" = "GPU 프로세스별 조회 막힘 → 표본 3 개 (메모리 MiB/사용률 %) 3817/0 · 3820/0 · 3819/1 로 판단 (사용자 12-17 '합계와 사용률' · '30 % 로 올림' · GN 조임)" ] && [ "$(cat "$FSC")" = 3 ]
  _t $? "막힘 (종료 1 · 그 글) + 표본 셋 (한 조회에 메모리 · 사용률) → 비었다 · 판단 한 줄에 표본 셋 그대로 · 표본 꼭 3 번"
  : > "$FSC"; ok3 '3803, 18\n|3803, 20\n|3803, 13\n' 3803; [ $? -eq 0 ] && [[ $GPU_NOTE == *'3803/18 · 3803/20 · 3803/13'* ]]
  _t $? "막힘 + kgy 바탕 (우리 잡 없을 때 18/20/13 % · 3803 MiB — 12-17 실측) → 비었다"
  : > "$FSC"; ok3 '8000, 30\n|8000, 30\n|8000, 30\n' 500; _t $? "막힘 + 표본 8000 MiB · 30 % (문턱과 같음) → 비었다"
  : > "$FSC"; ok3 '500, 31\n|500, 0\n|500, 0\n' 500; [ $? -ne 0 ] && [ -z "$GPU_NOTE" ] && [[ $GPU_WHY == *'500/31 — 표본 1 이 문턱'* ]] && [ "$(cat "$FSC")" = 1 ]
  _t $? "음성: 막힘 + 첫 표본 사용률 31 % → 바쁨 (문턱 바로 위 · 판단 한 줄 지움 · 다음 표본 안 봄)"
  : > "$FSC"; ok3 '500, 0\n|500, 0\n|500, 31\n' 500; [ $? -ne 0 ] && [[ $GPU_WHY == *'표본 3 이 문턱'* ]]; _t $? "음성: 막힘 + 셋째 표본 사용률 31 % → 바쁨 (셋 다 본다)"
  : > "$FSC"; ok3 '3800, 0\n|8001, 0\n|3800, 0\n' 3800; [ $? -ne 0 ] && [[ $GPU_WHY == *'3800/0 · 8001/0 — 표본 2 이 문턱'* ]] && [ "$(cat "$FSC")" = 2 ]
  _t $? "음성: 막힘 + 둘째 표본 메모리 8001 MiB (첫 합계는 3800) → 바쁨 (표본마다 메모리도 본다)"
  : > "$FSC"; ok3 '3800, 0\n|3800, 0\n|8001, 0\n' 3800; [ $? -ne 0 ] && [[ $GPU_WHY == *'표본 3 이 문턱'* ]]; _t $? "음성: 막힘 + 셋째 표본 메모리 8001 MiB → 바쁨"
  for c in "2 1, 5\n:'2 1' (안쪽 빈칸)" "3800, 2 1\n:사용률 '2 1'" "1234567, 5\n:7 자리" "3800, 5.5\n:소수" "[N/A], 5\n:[N/A]" "3800, -1\n:음수" "3800, \n:빈 칸"; do
    : > "$FSC"; ok3 "${c%%:*}|500, 0\n|500, 0\n" 500; [ $? -ne 0 ] && [[ $GPU_WHY == *'표본 1 정수 아님'* ]]; _t $? "음성: 표본 ${c#*:} → 바쁨 (정수 아님)"
  done
  : > "$FSC"; ok3 '3800, 5\n3800, 5\n|500, 0\n|500, 0\n' 500; [ $? -ne 0 ] && [[ $GPU_WHY == *'한 줄이 아니다'* ]]; _t $? "음성: 표본이 두 줄 → 바쁨"
  : > "$FSC"; ok3 '3800, 5\n\n|500, 0\n|500, 0\n' 500; [ $? -ne 0 ] && [[ $GPU_WHY == *'한 줄이 아니다'* ]]; _t $? "음성: 표본 + 빈 줄 → 바쁨"
  : > "$FSC"; ok3 '3800, 5, 1\n|500, 0\n|500, 0\n' 500; [ $? -ne 0 ] && [[ $GPU_WHY == *'두 칸이 아니다'* ]]; _t $? "음성: 표본 세 칸 → 바쁨"
  : > "$FSC"; ok3 '3800\n|500, 0\n|500, 0\n' 500; [ $? -ne 0 ] && [[ $GPU_WHY == *'두 칸이 아니다'* ]]; _t $? "음성: 표본 한 칸 → 바쁨"
  : > "$FSC"; ok3 '500, 0\n|RC2|500, 0\n' 500; [ $? -ne 0 ] && [[ $GPU_WHY == *'표본 2 조회 실패 (종료 2)'* ]]; _t $? "음성: 둘째 표본 조회 실패 (종료 2) → 바쁨"
  : > "$FSC"; ok3 '\n|500, 0\n|500, 0\n' 500; [ $? -ne 0 ]; _t $? "음성: 표본 빈 출력 → 바쁨"
  : > "$FSC"; GPU_UTIL_GAP=bogus ok3 '500, 0\n|500, 0\n|500, 0\n' 500 2>/dev/null; [ $? -ne 0 ] && [[ $GPU_WHY == *'sleep 실패'* ]] && [ "$(cat "$FSC")" = 1 ]
  _t $? "음성: 표본 사이 sleep 이 실패하면 → 바쁨 (표본 1 개로 통과하지 않는다)"
  : > "$FSC"; GPU_SAMPLES=1 UTIL_N=1 GPU_UTIL_N=0 ok3 '500, 0\n' 500; [ $? -eq 0 ] && [ "$(cat "$FSC")" = 3 ]; _t $? "표본 수는 고정 3 — 환경변수로 줄일 수 없다 (0 · 1 표본 통과 없음)"
  : > "$FSC"; FU=500 FA="$M\n\n" FRC=1 FS='0, 0\n' _gpu_free_q; [ $? -ne 0 ] && [[ $GPU_WHY == *'프로세스별 조회 실패 (종료 1'* ]] && [ "$(cat "$FSC")" = "" ]
  _t $? "음성: 막힘 글 + 빈 줄 → 막힌 갈래가 아니다 (바쁨 · 표본 안 봄)"
  : > "$FSC"; FU=500 FA="$M\n" FRC=2 FS='0, 0\n' _gpu_free_q; [ $? -ne 0 ] && [[ $GPU_WHY == *'(종료 2'* ]]; _t $? "음성: 막힘 글이라도 종료 2 → 바쁨 (종료 꼭 1)"
  : > "$FSC"; FU=500 FA="$M" FRC=1 FS='0, 0\n' _gpu_free_q; _t $? "막힘 글 (끝 줄바꿈 없음) · 종료 1 → 막힌 갈래 (끝 줄바꿈은 하나까지만 봐 준다)"
  : > "$FSC"; FU=500 FA="$M\n" FAE=1 FRC=1 FS='0, 0\n' _gpu_free_q; _t $? "막힘 글이 stderr 로 와도 (stdout · stderr 를 같이 받는다) 같은 갈래 → 비었다"
  : > "$FSC"; FU=500 FA="  $M\n" FRC=1 FS='0, 0\n' _gpu_free_q; [ $? -ne 0 ]; _t $? "음성: 막힘 글 앞에 빈칸 → 그 글이 아니다 (바쁨)"
  : > "$FSC"; FU=500 FA="$M \n" FRC=1 FS='0, 0\n' _gpu_free_q; [ $? -ne 0 ]; _t $? "음성: 막힘 글 끝에 빈칸 → 그 글이 아니다 (바쁨)"
  : > "$FSC"; FU=500 FA="$M\nfoo\n" FRC=1 FS='0, 0\n' _gpu_free_q; [ $? -ne 0 ]; _t $? "음성: 막힘 글 + 다른 줄 → 바쁨 (그 한 줄일 때만)"
  : > "$FSC"; FU=500 FA='Failed to initialize NVML: Unknown Error\n' FRC=1 FS='0, 0\n' _gpu_free_q; [ $? -ne 0 ] && [[ $GPU_WHY == *'프로세스별 조회 실패'* ]]; _t $? "음성: 다른 오류 글 (종료 1) → 바쁨"
  FU=500 FA='' FRC=1 _gpu_free_q; [ $? -ne 0 ]; _t $? "음성: 종료 1 · 빈 출력 → 바쁨"
  : > "$FSC"; FU=9000 FA="$M\n" FRC=1 FS='0, 0\n' _gpu_free_q; [ $? -ne 0 ] && [ "$(cat "$FSC")" = "" ]; _t $? "음성: 막힘 + 첫 합계 9000 MiB → 바쁨 (표본은 안 본다)"
  t0=$SECONDS; FU=500 FA='' FSLEEP=5 NV_TIMEOUT=1 _gpu_free_q; [ $? -ne 0 ] && [ $((SECONDS - t0)) -lt 4 ]; _t $? "음성: 프로세스 조회가 안 끝나면 timeout 으로 끊고 바쁨 (러너를 붙잡지 않는다)"
  PHASE=CHECK _gpu_gate_note "$T" > "$T/note0.out"; [ ! -s "$T/note0.out" ] && [ ! -e "$T/gpu_gate.txt" ]
  _t $? "음성: 막힌 갈래로 판단하지 않았으면 (바쁨 · 보통 갈래) 한 줄을 안 남긴다"
  : > "$FSC"; ok3 '3817, 0\n|3820, 0\n|3819, 1\n'
  PHASE=CHECK _gpu_gate_note "$T" > "$T/note.out"; grep -qxF "[러너] $GPU_NOTE" "$T/note.out" && [ "$(cut -f2- "$T/gpu_gate.txt")" = "$(printf 'CHECK\t%s' "$GPU_NOTE")" ]
  _t $? "막힌 갈래로 판단한 한 줄 (표본 셋) → 화면 (runner.log) · gpu_gate.txt (watch) 에 남긴다"
  # 도는 동안 표본 줄 (gpumem.csv) — 실패 표본도 시각과 상태로 남긴다 (버리지 않는다)
  : > "$FSC"; FS='3817, 12\n' _gpu_sample_line > "$T/l1"; : > "$FSC"; FS='RC124' _gpu_sample_line > "$T/l2"; : > "$FSC"; FS='3800, 5, 1\n' _gpu_sample_line > "$T/l3"
  grep -qE '^[0-9]+, 3817, 12, ok$' "$T/l1" && grep -qE '^[0-9]+, -, -, 조회 실패 \(종료 124\)$' "$T/l2" && grep -qE '^[0-9]+, -, -, 두 칸이 아니다 \(3800 5 1\)$' "$T/l3"
  _t $? "도는 동안 표본 줄 — ok 는 '시각, 메모리, 사용률, ok' · 실패는 '시각, -, -, 실패 상태' (쉼표는 지운다)"
  # gpu_wait — 러너가 실제로 쓰는 길 (st · stop 은 대역)
  st() { printf '%s|%s\n' "$1" "$2" >> "$T/st.log"; }; stop() { echo "STOP $1" >> "$T/st.log"; exit 9; }   # 러너의 stop 처럼 끝낸다 (부분 셸)
  rm -f "$T/gpu_gate.txt" "$T/st.log"; : > "$FSC"
  ( FU=3803 FA="$M\n" FRC=1 FS='3803, 18\n|3803, 20\n|3803, 13\n' R=$T PHASE=N GPU_POLL=0 GPU_WAIT_MAX=5 gpu_wait ) > "$T/gw.out"; r=$?
  [ $r -eq 0 ] && grep -qxF "[러너] GPU 프로세스별 조회 막힘 → 표본 3 개 (메모리 MiB/사용률 %) 3803/18 · 3803/20 · 3803/13 로 판단 (사용자 12-17 '합계와 사용률' · '30 % 로 올림' · GN 조임)" "$T/gw.out" \
    && [ "$(cut -f2 "$T/gpu_gate.txt")" = N ] && [ ! -e "$T/st.log" ]
  _t $? "gpu_wait — 막힌 갈래로 비었다고 보면 기다리지 않고 판단 한 줄을 runner.log · gpu_gate.txt 에 남긴다"
  rm -f "$T/gpu_gate.txt" "$T/st.log"; : > "$FSC"
  ( FU=500 FA="$M\n" FRC=1 FS='500, 45\n' R=$T PHASE=CHECK GPU_POLL=0 GPU_WAIT_MAX=0 gpu_wait ) > "$T/gw.out" & gp=$!
  for k in $(seq 50); do kill -0 "$gp" 2>/dev/null || break; sleep 0.2; done; kill "$gp" 2>/dev/null; wait "$gp"; r=$?   # 10 초 지킴 (멈춤을 끄면 끝나지 않는다)
  [ $r -eq 9 ] && grep -q '^STOP GPU 가 0 초 동안 안 비었다 (다른 잡 또는 GPU 상태를 못 읽음 — 프로세스별 조회 막힘 · 표본 (MiB/%) 500/45 — 표본 1 이 문턱' "$T/st.log" && [ ! -e "$T/gpu_gate.txt" ]
  _t $? "음성: gpu_wait — 막힘 + 사용률 45 % 가 GPU_WAIT_MAX 넘게 가면 멈춤 (이유 그대로 · 한 줄 안 남김)"
  unset -f st stop
  unset GPU_UTIL_GAP
  : > "$FSC"; t0=$SECONDS; ok3 '500, 0\n' 500; r=$?; dt=$((SECONDS - t0))
  [ $r -eq 0 ] && [ $dt -ge 9 ] && [ $dt -le 14 ]; _t $? "막힌 갈래의 표본 셋은 기본 5 초 간격 (2 번 쉼 ≈ 10 초 · 이번 ${dt} 초)"
  unset FSC
  FL='\tlibmpi.so.40 => /x/lib/libmpi.so.40 (0x1)\n\tlibcufft.so.11 => /c/lib/libcufft.so.11 (0x2)\n' _ldd_has_cuda "$T/bin/ldd"; _t $? "ldd 에 libcufft → GPU 빌드"
  FL='\tlibmpi.so.40 => /x/lib/libmpi.so.40 (0x1)\n\tlibgomp.so.1 => /g/libgomp.so.1 (0x2)\n' _ldd_has_cuda "$T/bin/ldd"; [ $? -ne 0 ]; _t $? "음성: CUDA 라이브러리 없음 → CPU 빌드"
  FL='\tlibcurl.so.4 => /u/libcurl.so.4 (0x1)\n' _ldd_has_cuda "$T/bin/ldd"; [ $? -ne 0 ]; _t $? "음성: libcurl 은 CUDA 가 아니다"
  K=db/raw/x/kgy_s0; H=$(printf '%064d' 7 | tr 0 a)
  SRC=$K SRC_SUMS=$H EXPECT_PLAN='CuI=2,1,1' _s03_env_ok >/dev/null; _t $? "S0-3 환경: 상대 SRC · 64 자리 지문 · 경로 수 → 맞음"
  SRC=/abs/$K SRC_SUMS=$H EXPECT_PLAN=x _s03_env_ok >/dev/null; [ $? -ne 0 ]; _t $? "음성: SRC 절대 경로 → 거부"
  SRC=db/../$K SRC_SUMS=$H EXPECT_PLAN=x _s03_env_ok >/dev/null; [ $? -ne 0 ]; _t $? "음성: SRC 에 .. → 거부"
  SRC=$K SRC_SUMS=abc EXPECT_PLAN=x _s03_env_ok >/dev/null; [ $? -ne 0 ]; _t $? "음성: SRC_SUMS 가 64 자리 16진이 아니면 거부"
  SRC=$K SRC_SUMS=$H EXPECT_PLAN= _s03_env_ok >/dev/null; [ $? -ne 0 ]; _t $? "음성: EXPECT_PLAN 이 없으면 거부"
  K=db/raw/x/kgy_s0; H=$(printf '%064d' 7 | tr 0 a)
  okenv() { ( MODE=S04 SRC=$K SRC_SUMS=$H EXPECT_PLAN=$H CAP_GPUH=40 SRC3= SRC3_SUMS= PLAN4= S04_RUN= NEBX=
               for a in "$@"; do printf -v "${a%%=*}" '%s' "${a#*=}"; done; _s045_env_ok > /dev/null ); }   # 인자 = 덮어쓸 'NAME=값'
  okenv; _t $? "S0-4 환경: 상대 SRC · 지문 · 계획 해시 · CAP_GPUH → 맞음"
  okenv CAP_GPUH=0; [ $? -ne 0 ]; _t $? "음성: CAP_GPUH 0 → 거부 (비용 상한은 양의 정수)"
  okenv CAP_GPUH=4.5; [ $? -ne 0 ]; _t $? "음성: CAP_GPUH 소수 → 거부"
  okenv CAP_GPUH=; [ $? -ne 0 ]; _t $? "음성: CAP_GPUH 없음 → 거부 (사용자 결정 값이 블록에 있어야)"
  okenv EXPECT_PLAN='CuI=2,1,1'; [ $? -ne 0 ]; _t $? "음성: EXPECT_PLAN 이 64 자리 16진이 아니면 거부"
  okenv SRC_SUMS=abc; [ $? -ne 0 ]; _t $? "음성: SRC_SUMS 가 64 자리 16진이 아니면 거부 (S0-4 · S0-5)"
  okenv SRC=/abs/$K; [ $? -ne 0 ]; _t $? "음성: SRC 절대 경로 → 거부"
  mkdir -p "$T/r4"
  okenv MODE=S05 SRC3=db/raw/y/kgy_s03 SRC3_SUMS=$H PLAN4=$H S04_RUN="$T/r4" NEBX=/x/neb.x; _t $? "S0-5 환경: + S0-3 원자료 · S0-4 계획 · S0-4 폴더 · neb.x → 맞음"
  okenv MODE=S05 SRC3=db/../y SRC3_SUMS=$H PLAN4=$H S04_RUN="$T/r4" NEBX=/x/neb.x; [ $? -ne 0 ]; _t $? "음성: SRC3 에 .. → 거부"
  okenv MODE=S05 SRC3=db/raw/y/kgy_s03 SRC3_SUMS=$H PLAN4=abc S04_RUN="$T/r4" NEBX=/x/neb.x; [ $? -ne 0 ]; _t $? "음성: PLAN4 형식 → 거부"
  okenv MODE=S05 SRC3=db/raw/y/kgy_s03 SRC3_SUMS=abc PLAN4=$H S04_RUN="$T/r4" NEBX=/x/neb.x; [ $? -ne 0 ]; _t $? "음성: SRC3_SUMS 형식 → 거부"
  okenv MODE=S05 SRC3=db/raw/y/kgy_s03 SRC3_SUMS=$H PLAN4=$H S04_RUN="$T/none" NEBX=/x/neb.x; [ $? -ne 0 ]; _t $? "음성: S04_RUN 폴더가 없으면 거부"
  okenv MODE=S05 SRC3=db/raw/y/kgy_s03 SRC3_SUMS=$H PLAN4=$H S04_RUN="$T/r4" NEBX=; [ $? -ne 0 ]; _t $? "음성: NEBX 가 없으면 거부"
  s6env() { ( EXPECT_PLAN=$H CAP_GPUH=10 NSHARD=2; for a in "$@"; do printf -v "${a%%=*}" '%s' "${a#*=}"; done; _s06_env_ok > /dev/null ); }
  s6env; _t $? "S0-6 환경: 계획 해시 · CAP_GPUH · NSHARD → 맞음"
  s6env EXPECT_PLAN=; [ $? -ne 0 ]; _t $? "음성: S0-6 계획 해시가 없으면 거부"
  s6env CAP_GPUH=0; [ $? -ne 0 ]; _t $? "음성: S0-6 CAP_GPUH 0 → 거부"
  s6env NSHARD=0; [ $? -ne 0 ]; _t $? "음성: S0-6 조각 0 → 거부"
  s6env NSHARD=9; [ $? -ne 0 ]; _t $? "음성: S0-6 조각 9 → 거부"
  s6env UMA_CAP_H=0; [ $? -ne 0 ]; _t $? "음성: S0-6 UMA 시간 상한 0 → 거부"
  s2env() { ( BUNDLE=A EXPECT_PLAN=$H CAP_GPUH=30 TARGETS=db/inputs/x/targets.json PP_TAR=/tmp/gbrv.tar.gz; for a in "$@"; do printf -v "${a%%=*}" '%s' "${a#*=}"; done; _s2_env_ok > /dev/null ); }
  s2env; _t $? "2 단계 환경: 대상 파일 · 묶음 · 계획 해시 · CAP_GPUH → 맞음"
  s2env TARGETS=/abs/targets.json; [ $? -ne 0 ]; _t $? "음성: 2 단계 대상 파일이 절대 경로 → 거부"
  s2env TARGETS=; [ $? -ne 0 ]; _t $? "음성: 2 단계 대상 파일이 없으면 거부"
  s2env PP_TAR=gbrv.tar.gz; [ $? -ne 0 ]; _t $? "음성: 2 단계 묶음이 절대 경로가 아니면 거부"
  s2env EXPECT_PLAN=; [ $? -ne 0 ]; _t $? "음성: 2 단계 계획 해시가 없으면 거부"
  s2env CAP_GPUH=0; [ $? -ne 0 ]; _t $? "음성: 2 단계 CAP_GPUH 0 → 거부"
  s2env BUNDLE=C; _t $? "2 단계의 장벽 묶음 C → 맞음"
  s2env BUNDLE=D; [ $? -ne 0 ]; _t $? "음성: 2 단계의 모르는 잡 묶음 → 거부"
  s2env BUNDLE=AB; [ $? -ne 0 ]; _t $? "음성: 2 단계의 묶음을 둘 적으면 거부"
  mkdir -p "$T/j/tmp/neb_zr_2" "$T/j/tmp/neb_zr_3"
  printf 'x\n number of k points=   14\n' > "$T/j/relax.out"; _no_gpu_line "$T/j" relax.out pw; _t $? "GPU 줄 검사 (pw): k 점 줄 + GPU 줄 없음 → 끊을 자리"
  printf 'GPU acceleration is ACTIVE.\n number of k points=   14\n' > "$T/j/relax.out"; _no_gpu_line "$T/j" relax.out pw; [ $? -ne 0 ]; _t $? "GPU 줄 검사 (pw): GPU 줄 있으면 아님"
  printf 'header only\n' > "$T/j/relax.out"; _no_gpu_line "$T/j" relax.out pw; [ $? -ne 0 ]; _t $? "GPU 줄 검사 (pw): 아직 k 점 줄 전이면 아님"
  printf 'GPU acceleration is ACTIVE.\n number of k points=   14\n' > "$T/j/tmp/neb_zr_2/PW.out"; _no_gpu_line "$T/j" neb.out neb; [ $? -ne 0 ]; _t $? "GPU 줄 검사 (neb): 상 출력 GPU 줄 있음 → 아님"
  printf ' number of k points=   14\n' > "$T/j/tmp/neb_zr_3/PW.out"; _no_gpu_line "$T/j" neb.out neb; _t $? "GPU 줄 검사 (neb): 상 하나라도 GPU 줄 없음 → 끊을 자리"
  [ "$(gpuh 5400)" = 1.50 ] && [ "$(gpuh 0)" = 0.00 ]; _t $? "초 → GPU-h (두 자리)"
  [ "$(FL='\tlibmpi.so.40 => /o/lib/libmpi.so.40 (0x1)\n' _ldd_mpi "$T/bin/ldd")" = /o/lib/libmpi.so.40 ]; _t $? "링크된 libmpi 읽기 (pw.x · neb.x 같은 빌드 대조)"
  # QE 띄우기 — 제 세션 (setsid) · 포크 없음 (QPID = QE) · 입력 · 출력 · stderr 자리 · OMP 1
  mkdir -p "$T/ql"; printf '#!/usr/bin/env bash\nwhile [ "${1:-}" = --oversubscribe ] || [ "${1:-}" = -np ]; do [ "$1" = -np ] && shift; shift; done; exec "$@"\n' > "$T/ql/mpirun"
  printf '#!/usr/bin/env bash\necho "$$ $(cut -d" " -f6 /proc/$$/stat) $OMP_NUM_THREADS $PWD $*"; echo err >&2\n' > "$T/ql/qe"; chmod +x "$T/ql/mpirun" "$T/ql/qe"
  for b in pw neb; do
    OMP_NUM_THREADS=8 QE_GPU_MPIRUN="$T/ql/mpirun" PWX="$T/ql/qe" NEBX="$T/ql/qe" qe_launch "$T/ql" $b x.in x.out; wait "$QPID"
    read -r a1 a2 a3 a4 a5 < "$T/ql/x.out"; w="-nk 1 -in x.in"; [ $b = neb ] && w="-inp x.in"
    [ "$a1" = "$QPID" ] && [ "$a2" = "$QPID" ] && [ "$a3" = 1 ] && [ "$a4" = "$T/ql" ] && [ "$(cat "$T/ql/x.err")" = err ] \
      && [ "$(cut -d' ' -f5- "$T/ql/x.out")" = "$w" ]
    _t $? "QE 띄우기 ($b) — 제 세션 (setsid · 세션 = QPID) · 포크 없음 (QE PID = QPID) · OMP 1 · 잡 폴더 · 입력 인자 · stderr 따로"
  done
  ( cd "$T/ql" && exec "$T/ql/qe" > y.out 2> /dev/null ) & q=$!; wait $q; read -r a1 a2 a3 < "$T/ql/y.out"
  [ "$a1" = "$q" ] && [ "$a2" != "$q" ]; _t $? "음성 대조: setsid 없이 띄우면 PID 는 같아도 세션이 러너 것 (위 시험이 둘을 가른다)"
  PATH=$P0
  echo "selftest: $ok/$n"; [ "$ok" = "$n" ]; exit $?
fi

W=${1:?worktree}; R=${2:?실행 폴더}
trap '' PIPE   # tmux 창이 닫혀 tee 가 먼저 죽어도 멈춤 기록 · 정리가 끝까지 가게 (echo 가 SIGPIPE 로 러너를 죽이지 않게)
MODE=${MODE:-S01}
case "$MODE" in S01|S03|S04|S05|S06|S08|S2) ;; *) echo "⛔ MODE 는 S01 · S03 · S04 · S05 · S06 · S08 · S2 ($MODE)"; exit 2;; esac
: "${PY:?PY (uma python 절대경로)}" "${SEAL:?SEAL (봉인 sha256)}"
if [ "$MODE" = S03 ]; then _s03_env_ok || exit 2; else : "${PWX:?PWX (GPU pw.x)}"; fi
if [ "$MODE" = S04 ] || [ "$MODE" = S05 ]; then _s045_env_ok || exit 2; fi
if [ "$MODE" = S06 ]; then _s06_env_ok || exit 2; fi
if [ "$MODE" = S08 ]; then _plan_cap_ok || exit 2; fi
if [ "$MODE" = S2 ]; then _s2_env_ok || exit 2; fi
UMA_CAP_H=${UMA_CAP_H:-6}; UMA_CAP_S=${UMA_CAP_S:-$(( UMA_CAP_H * 3600 ))}; NSHARD=${NSHARD:-2}; GPU_WAIT_MAX=${GPU_WAIT_MAX:-21600}; GPU_POLL=${GPU_POLL:-60}; QE_POLL=${QE_POLL:-20}; EXIT_WAIT=${EXIT_WAIT:-900}
mkdir -p "$R/logs" || exit 2
R=$(cd "$R" && pwd)

# ── 실행 폴더마다 러너 하나 (잠금은 exec 뒤에도 fd 9 로 이어진다)
if [ "${LI2S_S0_SNAPPED:-0}" != 1 ]; then
  exec 9>>"$R/.runner.lock"
  flock -n 9 || { echo "⛔ 이 실행 폴더에 러너가 이미 돈다 ($R) — 두 번 띄우지 않는다"; exit 3; }
  for f in "$R"/uma_s*.pid "$R/qe.pid" "$R"/neb_s*.pid; do
    [ -e "$f" ] || continue
    p=$(cat "$f" 2>/dev/null)
    if [ -n "$p" ] && kill -0 "$p" 2>/dev/null; then
      echo "⛔ 앞 런의 프로세스가 아직 산다 ($(basename "$f") = $p) — 끝나거나 사용자가 정리한 뒤에"; exit 3
    fi
  done
  TS=$(date +%Y%m%d_%H%M%S)
  EXTRA=(); case "$MODE" in S03|S04) EXTRA=("$SRC");; S05) EXTRA=("$SRC" "$SRC3");;
    S06|S08) K=db/raw/li2s_cathode_doping_stage0_2026_12; EXTRA=("${K}_15/gabia" "${K}_16/kgy_s0" "${K}_17/kgy_s04" "${K}_17/kgy_s05" db/inputs/li2s_neb_cellconv_2026_10_09/relaxed/li2s_mp-1153)
      [ "$MODE" = S08 ] && EXTRA+=("${K}_24/g0");; S2) EXTRA=("$TARGETS");; esac   # 원자료 폴더도 떠 간다 (worktree 를 바꿔도 도는 런은 안 바뀐다)
  rm -rf "$R/snap.new" && mkdir -p "$R/snap.new" || exit 2
  ( cd "$W" && tar --exclude='__pycache__' -cf - tools/doping tools/sei tools/cascade tools/lib \
      db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json db/governance/decisions.json \
      db/inputs/li2s_cathode_doping_stage0_2026_12_08 \
      db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json ${EXTRA[@]+"${EXTRA[@]}"} ) | tar -xf - -C "$R/snap.new" \
    || { echo "⛔ 도구 스냅숏 실패 ($W)"; exit 2; }
  ( cd "$R/snap.new" && find . -type f ! -name '*.pyc' | LC_ALL=C sort | xargs -d '\n' sha256sum ) > "$R/logs/snap_$TS.sha256"
  rm -rf "$R/snap" && mv "$R/snap.new" "$R/snap" || exit 2
  echo "[러너] 도구 스냅숏 $(wc -l < "$R/logs/snap_$TS.sha256") 파일 → snap/ (지문 logs/snap_$TS.sha256)"
  exec env LI2S_S0_SNAPPED=1 bash "$R/snap/tools/doping/run_li2s_stage0_kgy.sh" "$W" "$R"
fi

SNAP="$R/snap"; DRV="$SNAP/tools/doping/li2s_stage0_run.py"
[ "$MODE" = S06 ] && DRV="$SNAP/tools/doping/li2s_stage0_refs.py"
[ "$MODE" = S08 ] && DRV="$SNAP/tools/doping/li2s_stage0_gap.py"
[ "$MODE" = S2 ] && DRV="$SNAP/tools/doping/li2s_stage2.py"
echo $$ > "$R/runner.pid"
for f in END.txt STOPPED.txt PAUSED.txt verdict.txt; do [ -e "$R/$f" ] && mv -f "$R/$f" "$R/logs/${f%.txt}_$(date +%Y%m%d_%H%M%S).txt"; done
PHASE=CHECK; SAMPLER=; QPID=; SPIDS=()

st() { printf 'PHASE=%s\nSINCE=%s\nMSG=%s\n' "$1" "$(date '+%F %T')" "${2:-}" > "$R/state.tmp" && mv -f "$R/state.tmp" "$R/state.txt"
       printf '%s\t%s\t%s\n' "$(date '+%F %T')" "$1" "${2:-}" >> "$R/logs/phases.log"; }
drv() { "$PY" "$DRV" "$@" --expect-seal "$SEAL"; }
okmark() { grep -qx "$1" "$R/qe_ok.txt" 2>/dev/null || echo "$1" >> "$R/qe_ok.txt"; }
lastbad() { local l; l=$(grep -a '⛔' "$1" 2>/dev/null | tail -1); [ -n "$l" ] || l=$(tail -n 1 "$1" 2>/dev/null); printf '%s' "$l" | cut -c1-400; }   # ⛔ 줄 · 없으면 (예외 꼬리) 마지막 줄
stop() {   # 기록 → 정리 (이 러너가 띄운 PID 만) → 판정 줄 → 화면 (화면이 닫혀 있어도 앞의 셋은 남는다)
  local why="$1"
  printf 'PHASE=%s\n%s\n' "$PHASE" "$why" > "$R/STOPPED.txt"
  st STOP "$why"
  cleanup
  drv status --run "$R" --write-verdict > /dev/null 2>&1
  echo "⛔ 멈춤 ($PHASE): $why"
  exit 4
}
cleanup() {
  [ -n "$SAMPLER" ] && kill "$SAMPLER" 2>/dev/null
  local p; for p in "${SPIDS[@]}"; do kill -0 "$p" 2>/dev/null && kill "$p" 2>/dev/null; done
  kill_qe
  SAMPLER=
}
kill_qe() {   # 이 러너가 띄운 QE (mpirun) 와 그 자식만 끊는다 — TERM → 30 초 → KILL (이름으로 잡지 않는다)
  [ -n "${QPID:-}" ] && kill -0 "$QPID" 2>/dev/null || return 0
  local kids k; kids=$(pgrep -P "$QPID" 2>/dev/null | tr '\n' ' ')
  kill "$QPID" $kids 2>/dev/null
  for k in $(seq 30); do kill -0 "$QPID" 2>/dev/null || break; sleep 1; done
  kill -0 "$QPID" 2>/dev/null && kill -9 "$QPID" $kids 2>/dev/null
  return 0
}
pause_stop() {   # 잠깐 멈춤 (사용자 요청 PAUSE_NOW · PAUSE_AFTER) — STOPPED 가 아니라 PAUSED (다시 붙이면 이어 돈다) · 정리 · 판정 줄
  printf 'PHASE=%s\n%s\n' "$PHASE" "$1" > "$R/PAUSED.txt"
  rm -f "$R/PAUSE_NOW" "$R/PAUSE_AFTER"
  st PAUSED "$1"
  cleanup
  drv status --run "$R" --write-verdict > /dev/null 2>&1
  echo "⏸ 잠깐 멈춤 ($PHASE): $1"
  exit 5
}
on_sig() { trap - INT TERM HUP   # S0-4 · S0-5 — 도는 QE 가 있으면 EXIT 로 깨끗이 세우고 길어야 SIG_WAIT 초 기다린 뒤 멈춤 기록
  if [ -n "${QPID:-}" ] && [ -n "${PREFIX:-}" ] && [ -n "${DIR:-}" ] && kill -0 "$QPID" 2>/dev/null; then
    mkdir -p "$DIR/tmp" && touch "$DIR/$PREFIX.EXIT" "$DIR/tmp/$PREFIX.EXIT"
    local k; for k in $(seq "${SIG_WAIT:-120}"); do kill -0 "$QPID" 2>/dev/null || break; date +%s > "$DIR/hb_${JOB}.seg${SEG}"; sleep 1; done
  fi
  stop "러너가 신호로 끝났다 ($1) — 다시 붙이면 이어 돈다"; }
trap 'on_sig INT' INT; trap 'on_sig TERM' TERM; trap 'on_sig HUP' HUP
sampler() {   # GPU 표본 (30 초) — 러너가 죽으면 같이 끝난다 · 잠금 fd 9 와 화면 (tee) 을 쥐지 않는다
  ( while kill -0 $$ 2>/dev/null; do printf '%s, %s\n' "$(date +%s)" "$(_nvq --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | head -1)" >> "$R/gpumem.csv"; sleep 30; done ) > /dev/null 2>&1 9>&- &
  SAMPLER=$!
}

gpu_sampler() {   # GPU 표본 (30 초 · S0-4 · S0-5) — 한 조회에 메모리 · 사용률 · 실패 표본도 시각과 상태로 (GN 조임) · 러너가 죽으면 같이 끝난다
  ( while kill -0 $$ 2>/dev/null; do _gpu_sample_line >> "$R/gpumem.csv"; sleep "${GPU_SAMPLE_EVERY:-30}"; done ) > /dev/null 2>&1 9>&- &
  SAMPLER=$!
}

uma_refs() {   # S0-6 — V: UMA 조각 (배경 · 과제마다 기록) → 메모리 부족 (rc 6) 과제가 남으면 한 조각으로 한 번 더 → P: 껍질 LP · 이긴 상 · 입력
  local n=$NSHARD try i rc bad left alive t0; t0=$(date +%s)
  for try in 1 2; do
    PHASE=V; st V "UMA 역방향 · 기준상 — 조각 $n"
    gpu_wait
    SPIDS=()
    for i in $(seq 0 $((n - 1))); do
      rm -f "$R/uma_s$i.rc"
      ( cd "$R" && export HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=1 && exec "$PY" "$DRV" uma --expect-seal "$SEAL" --run "$R" --shard "$i/$n" ) >> "$R/logs/uma_s$i.log" 2>&1 &
      SPIDS[$i]=$!; echo "${SPIDS[$i]}" > "$R/uma_s$i.pid"
    done
    st V "UMA 역방향 · 기준상 — 조각 $n 도는 중$([ "$try" = 2 ] && echo ' (메모리 부족 과제만 다시)')"
    while :; do   # 조각이 다 끝날 때까지 — 잠깐 멈춤 요청이면 조각을 끊는다 (끝난 과제는 기록돼 있고 · 끊긴 과제만 다시 돈다)
      alive=; for i in "${SPIDS[@]}"; do kill -0 "$i" 2>/dev/null && alive=1; done
      [ -n "$alive" ] || break
      if [ -e "$R/PAUSE_NOW" ] || [ -e "$R/PAUSE_AFTER" ]; then
        kill "${SPIDS[@]}" 2>/dev/null; wait "${SPIDS[@]}" 2>/dev/null; SPIDS=()
        pause_stop "UMA — 지금 멈춤 (끝난 과제는 남는다 · 다시 붙이면 나머지만 돈다)"
      fi
      [ $(( $(date +%s) - t0 )) -lt "$UMA_CAP_S" ] || stop "UMA 시간 상한 — ${UMA_CAP_H} 시간 안에 안 끝났다 (기록된 과제는 남는다 · 사용자 결정)"
      sleep "$QE_POLL"
    done
    bad=; left=
    for i in $(seq 0 $((n - 1))); do
      wait "${SPIDS[$i]}"; rc=$?; echo "$rc" > "$R/uma_s$i.rc"
      case $rc in 0) ;; 6) left=1;; *) bad="$bad 조각 $i rc=$rc ($(lastbad "$R/logs/uma_s$i.log"))";; esac
    done
    SPIDS=()
    [ -z "$bad" ] || stop "UMA:$bad"
    [ -n "$left" ] || break
    { [ "$try" = 1 ] && [ "$n" -gt 1 ]; } || stop "UMA — 한 조각으로도 GPU 메모리가 모자란 과제가 있다 ($(grep -a '메모리 부족 — ' "$R/logs/uma_s0.log" | tail -1 | cut -c1-120)) — 사용자 결정"
    n=1
  done
  PHASE=P; st P "껍질 LP · 이긴 상 · vc-relax 입력"
  drv pick --run "$R" > "$R/logs/pick.log" 2>&1 || stop "고르기 — $(lastbad "$R/logs/pick.log")"
  sed 's/^/[pick] /' "$R/logs/pick.log"
}

# ══ S0-4 · S0-5 · S0-8 · 2 단계 (MODE=S04 · S05 · S08 · S2) — CHECK → J (잡 차례로 · GPU pw.x · neb.x) → C (회수 · 판정 줄) → END · S0-6 · S0-7 (MODE=S06) 은 J 앞에 V · P (uma_refs)
#   잡 순서 · 이어 돌기 · 판정은 구동기 (dft-next · dft-check) 가 정한다 — 러너는 띄우고 · 지키고 · 끊고 · 적는다.
if [ "$MODE" = S04 ] || [ "$MODE" = S05 ] || [ "$MODE" = S06 ] || [ "$MODE" = S08 ] || [ "$MODE" = S2 ]; then
  echo "$MODE" > "$R/run.mode"
  rm -f "$R/PAUSE_NOW" "$R/PAUSE_AFTER"   # 앞 런의 잠깐 멈춤 요청은 다시 붙일 때 지운다 (블록을 다시 붙인 것 = 이어 돌라는 뜻)
  printf 'CAP_GPUH=%s\n' "$CAP_GPUH" > "$R/cap.txt"
  CAP_S=$(( CAP_GPUH * 3600 ))
  IA=()   # dft-init 에만 주는 것
  if [ "$MODE" = S06 ] || [ "$MODE" = S08 ]; then PA=(--expect-plan "$EXPECT_PLAN")
  elif [ "$MODE" = S2 ]; then PA=(--targets "$SNAP/$TARGETS" --bundle "$BUNDLE" --expect-plan "$EXPECT_PLAN"); IA=(--pp-tar "$PP_TAR")
  else PA=(--stage "$MODE" --src "$SNAP/$SRC" --src-sums "$SRC_SUMS" --expect-plan "$EXPECT_PLAN"); fi
  [ "$MODE" = S05 ] && PA+=(--s03 "$SNAP/$SRC3" --s03-sums "$SRC3_SUMS" --plan4 "$PLAN4" --s04-run "$S04_RUN")
  st CHECK "pw.x$([ "$MODE" = S05 ] && echo ' · neb.x') 링크 · 머리 · 봉인 · 판 · 원자료 · 입력 계획"
  [ -x "$PY" ] || stop "python 이 없다 ($PY)"
  [ -x "$PWX" ] || stop "pw.x 가 없다 ($PWX)"
  command -v setsid > /dev/null 2>&1 || stop "setsid 가 없다 (util-linux) — QE 를 제 세션으로 못 띄우면 창이 닫힐 때 깨끗이 못 세운다"
  _nvq --query-gpu=memory.used --format=csv,noheader,nounits > /dev/null 2>&1 || stop "nvidia-smi 가 안 된다"
  gpu_wait   # GPU 문이 먼저 — 바쁘면 빈 입력 머리 (QE) 도 안 띄운다
  gpu_sampler
  . "$SNAP/tools/lib/qe_gpu_runtime.sh" ''
  qe_gpu_setup "$PWX" > "$R/logs/qe_runtime.log" 2>&1 || stop "QE-GPU 런타임을 링크에서 못 읽었다 — $(lastbad "$R/logs/qe_runtime.log")"
  _ldd_has_cuda "$PWX" || stop "pw.x 에 CUDA 라이브러리가 링크돼 있지 않다 (CPU 빌드) — QE run 은 GPU 로만"
  ( cd "$R/logs" && : > empty.in && export OMP_NUM_THREADS=1 && timeout 60 "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$PWX" -nk 1 -in empty.in > qe_probe.out 2>&1 )
  grep -aq "Program PWSCF v" "$R/logs/qe_probe.out" || stop "pw.x 머리가 안 나왔다 — $(head -c 300 "$R/logs/qe_probe.out" | tr '\n' ' ')"
  CK=(--qe-out "$R/logs/qe_probe.out")
  if [ "$MODE" = S05 ]; then
    [ -x "$NEBX" ] || stop "neb.x 가 없다 ($NEBX)"
    _ldd_has_cuda "$NEBX" || stop "neb.x 에 CUDA 라이브러리가 링크돼 있지 않다 (CPU 빌드) — QE run 은 GPU 로만"
    [ "$(_ldd_mpi "$NEBX")" = "$(_ldd_mpi "$PWX")" ] || stop "neb.x 와 pw.x 의 libmpi 가 다르다 ($(_ldd_mpi "$NEBX") ≠ $(_ldd_mpi "$PWX")) — 같은 빌드가 아니다"
    ( cd "$R/logs" && : > empty_neb.in && export OMP_NUM_THREADS=1 && timeout 60 "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$NEBX" -inp empty_neb.in > neb_probe.out 2>&1 )
    grep -aq "Program NEB v" "$R/logs/neb_probe.out" || stop "neb.x 머리가 안 나왔다 — $(head -c 300 "$R/logs/neb_probe.out" | tr '\n' ' ')"
    CK+=(--neb-out "$R/logs/neb_probe.out")
  fi
  [ "$MODE" = S06 ] && { CK+=(--uma-load); export HF_HUB_OFFLINE=1; }
  drv check "${CK[@]}" --write-sw "$R/software.json" > "$R/logs/check.log" 2>&1 || stop "구동기 check — $(lastbad "$R/logs/check.log")"
  sed 's/^/[check] /' "$R/logs/check.log"
  drv dft-plan "${PA[@]}" > "$R/logs/dft_plan.log" 2>&1 || stop "입력 계획 — $(lastbad "$R/logs/dft_plan.log")"
  sed 's/^/[plan] /' "$R/logs/dft_plan.log"
  drv dft-init "${PA[@]}" ${IA[@]+"${IA[@]}"} --run "$R" >> "$R/logs/driver.log" 2>&1 || stop "dft-init — $(lastbad "$R/logs/driver.log")"
  [ "$MODE" = S06 ] && uma_refs

  PHASE=J; st J "잡 차례로 — $MODE (비용 상한 ${CAP_GPUH} GPU-h)"
  while :; do
    [ -e "$R/PAUSE_NOW" ] || [ -e "$R/PAUSE_AFTER" ] && pause_stop "잡 사이 — 사용자 요청 (다음 잡을 시작하지 않았다)"
    drv dft-next --run "$R" --expect-plan "$EXPECT_PLAN" > "$R/logs/next.out" 2>> "$R/logs/driver.log" || stop "다음 잡 — $(lastbad "$R/logs/driver.log")"
    JOB=; KIND=; BIN=; DIR=; INPUT=; OUT=; PREFIX=; SEG=; JMODE=; SPCHECK=; STOP_WHY=
    while IFS='=' read -r k v; do
      case "$k" in JOB) JOB=$v;; KIND) KIND=$v;; BIN) BIN=$v;; DIR) DIR=$v;; INPUT) INPUT=$v;; OUT) OUT=$v;; PREFIX) PREFIX=$v;;
                   SEG) SEG=$v;; MODE) JMODE=$v;; SPCHECK) SPCHECK=$v;; STOP_WHY) STOP_WHY=$v;; esac
    done < "$R/logs/next.out"
    [ -n "$STOP_WHY" ] && stop "$STOP_WHY"
    [ -z "$JOB" ] && break
    case "$DIR" in "$R"/jobs/*) ;; *) stop "다음 잡 폴더가 실행 폴더 밖이다 ($DIR)";; esac
    [[ $SEG =~ ^[0-9]+$ && $PREFIX =~ ^[a-z0-9_]+$ && $INPUT =~ ^[a-z_]+\.in$ && $OUT =~ ^[a-z_]+\.out$ && $JOB =~ ^[A-Za-z0-9_]+$ ]] \
      && case "$BIN" in pw|neb) true;; *) false;; esac || stop "다음 잡 줄을 못 읽었다 ($(tr '\n' ' ' < "$R/logs/next.out" | cut -c1-200))"
    USED=$(drv dft-cost --run "$R" 2>/dev/null | sed -n 's/^USED_S=//p')
    [[ $USED =~ ^[0-9]+$ ]] || stop "쓴 GPU 시간을 못 셌다 (segments.tsv)"
    [ "$USED" -lt "$CAP_S" ] || stop "비용 상한 — 쓴 GPU $(gpuh "$USED") h ≥ CAP_GPUH ${CAP_GPUH} h · 다음 잡 $JOB 을 시작하지 않는다 (사용자 결정 — 올리려면 블록의 CAP_GPUH 한 줄)"
    gpu_wait
    T0=$(date +%s)
    printf 'JOB=%s\nKIND=%s\nDIR=%s\nOUT=%s\nSEG=%s\nMODE=%s\nSTART=%s\nUSED_S=%s\nCAP_S=%s\n' "$JOB" "$KIND" "${DIR#"$R"/}" "$OUT" "$SEG" "$JMODE" \
      "$T0" "$USED" "$CAP_S" > "$R/cur.tmp" && mv -f "$R/cur.tmp" "$R/cur.txt"
    st J "$JOB ($KIND · 조각 $SEG · $JMODE) — 도는 중"
    printf '%s\t%s\t%s\t%s\t\tstart\n' "$JOB" "${DIR#"$R"/jobs/}" "$SEG" "$T0" >> "$R/segments.tsv"
    HB="$DIR/hb_${JOB}.seg${SEG}"
    qe_launch "$DIR" "$BIN" "$INPUT" "$OUT"; echo "$QPID" > "$R/qe.pid"
    HOW=; EXITED=
    while kill -0 "$QPID" 2>/dev/null; do
      now=$(date +%s); echo "$now" > "$HB"
      if _no_gpu_line "$DIR" "$OUT" "$BIN"; then HOW="GPU 줄 없음 (CPU 빌드) — 끊음"; kill_qe; break; fi
      if [ "$SPCHECK" = 1 ] && grep -aq '^!' "$DIR/$OUT" 2>/dev/null; then
        drv dft-check --run "$R" --job "$JOB" --early > "$R/logs/early_$JOB.log" 2>&1; c=$?
        case $c in 0) SPCHECK=0;; 5) HOW="첫 SCF ≠ S0-2 단일점 — 끊음"; kill_qe; break;; 7) ;; *) stop "$JOB 첫 SCF 대조 — $(lastbad "$R/logs/early_$JOB.log")";; esac
      fi
      if [ -z "$EXITED" ] && { [ -e "$R/PAUSE_NOW" ] || [ $(( USED + now - T0 )) -ge "$CAP_S" ]; }; then
        EXITED=$now; mkdir -p "$DIR/tmp" && touch "$DIR/$PREFIX.EXIT" "$DIR/tmp/$PREFIX.EXIT"
        if [ -e "$R/PAUSE_NOW" ]; then HOW="지금 멈춤 (사용자) — EXIT"; else HOW="비용 상한 ${CAP_GPUH} GPU-h — EXIT"; fi
        st J "$JOB — $HOW (QE 가 걸음 끝에서 멈추기를 기다린다 · 길어야 ${EXIT_WAIT} 초)"
      fi
      if [ -n "$EXITED" ] && [ $(( now - EXITED )) -ge "$EXIT_WAIT" ]; then HOW="$HOW · ${EXIT_WAIT} 초 안에 안 멈춰 끊음"; kill_qe; break; fi
      sleep "$QE_POLL"
    done
    wait "$QPID" 2>/dev/null; rc=$?; QPID=
    T1=$(date +%s); echo "$T1" > "$HB"
    printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$JOB" "${DIR#"$R"/jobs/}" "$SEG" "$T0" "$T1" "rc=$rc ${HOW:-끝}" >> "$R/segments.tsv"
    drv dft-check --run "$R" --job "$JOB" --expect-plan "$EXPECT_PLAN" > "$R/logs/check_$JOB.log" 2>&1; c=$?
    echo "[러너] $JOB 조각 $SEG — rc $rc · ${HOW:-끝} · 판정 코드 $c $(lastbad "$R/logs/check_$JOB.log")"
    case $c in
      0) ;;
      4) if [ -e "$R/PAUSE_NOW" ]; then pause_stop "$JOB — 지금 멈춤 (EXIT 로 깨끗이 멈춤 · 다시 붙이면 이어 돈다)"
         elif [ -n "$EXITED" ]; then stop "비용 상한 — 쓴 GPU $(gpuh $(( USED + T1 - T0 ))) h ≥ CAP_GPUH ${CAP_GPUH} h · $JOB 을 EXIT 로 깨끗이 멈춤 (사용자 결정 — 올리면 이어 돈다)"
         else stop "$JOB — 요청 없이 깨끗이 멈췄다 ($(lastbad "$R/logs/check_$JOB.log"))"; fi;;
      *) if [ -n "$EXITED" ] && [ -e "$R/PAUSE_NOW" ]; then pause_stop "$JOB — 지금 멈춤 ($HOW · 다시 붙이면 그 잡은 구동기 규칙대로 다시)"
         elif [ -n "$EXITED" ]; then stop "비용 상한 — $HOW (사용자 결정)"
         else stop "$JOB — $(lastbad "$R/logs/check_$JOB.log") (rc=$rc${HOW:+ · $HOW})"; fi;;
    esac
    rm -f "$DIR"/tmp/*.wfc* "$DIR"/tmp/*.mix* "$DIR"/tmp/*/wfc*.dat "$DIR"/tmp/*/*.wfc* "$DIR"/tmp/*.save/wfc*.dat 2>/dev/null   # 기록된 잡의 파동함수 (출력 · .path · xml 은 둔다)
    [ -e "$R/PAUSE_AFTER" ] && pause_stop "$JOB 끝 — 이 잡 끝나고 멈춤 (사용자 요청 · 다시 붙이면 다음 잡부터)"
  done
  rm -f "$R/cur.txt"

  PHASE=C; st C "회수 — $(case "$MODE" in S04) echo 'e4.json (역방향 행 넷)';; S05) echo 'e3_dft.json (DFT NEB 두 경로)';; S08) echo 'e4_gap.json (띠틈 다섯 셀)';; S2) echo 's2_collect (잡 기록)';; *) echo 'refs_collect (역방향 UMA · 기준상 UMA · DFT)';; esac)"
  drv dft-collect --run "$R" --expect-plan "$EXPECT_PLAN" > "$R/logs/collect.log" 2>&1 || stop "회수 — $(lastbad "$R/logs/collect.log")"
  drv status --run "$R" --write-verdict > /dev/null 2>&1
  date '+%F %T' > "$R/END.txt"
  PHASE=END; st END "끝 — $([ "$MODE" = S2 ] && echo '올리기 줄' || echo '회수 블록')을 붙인다"
  echo "[러너] 끝 — $(cat "$R/verdict.txt" 2>/dev/null)"
  trap - INT TERM HUP
  cleanup
  exit 0
fi

# ══ S0-3 (MODE=S03) — CHECK → N (NEB 조각) → C (E3 줄 · G0 ⑥) → END
if [ "$MODE" = S03 ]; then
  echo S03 > "$R/run.mode"
  SA=(--src "$SNAP/$SRC" --src-sums "$SRC_SUMS")
  st CHECK "봉인 · 판 · 체크포인트 · S0 원자료 지문 · 경로 계획"
  [ -x "$PY" ] || stop "uma python 이 없다 ($PY)"
  _nvq --query-gpu=memory.used --format=csv,noheader,nounits > /dev/null 2>&1 || stop "nvidia-smi 가 안 된다"
  gpu_wait
  sampler
  HF_HUB_OFFLINE=1 drv check --uma-load --write-sw "$R/software.json" > "$R/logs/check.log" 2>&1 \
    || stop "구동기 check — $(lastbad "$R/logs/check.log")"
  sed 's/^/[check] /' "$R/logs/check.log"
  drv neb-plan "${SA[@]}" --expect-plan "$EXPECT_PLAN" > "$R/logs/neb_plan.log" 2>&1 || stop "경로 계획 — $(lastbad "$R/logs/neb_plan.log")"
  sed 's/^/[plan] /' "$R/logs/neb_plan.log"

  PHASE=N; st N "UMA NEB — 조각 $NSHARD"
  gpu_wait
  drv neb-init --run "$R" "${SA[@]}" --expect-plan "$EXPECT_PLAN" >> "$R/logs/driver.log" 2>&1 || stop "neb-init — $(lastbad "$R/logs/driver.log")"
  SPIDS=()
  for i in $(seq 0 $((NSHARD - 1))); do
    rm -f "$R/neb_s$i.rc"
    ( cd "$R" && HF_HUB_OFFLINE=1 exec "$PY" "$DRV" neb --expect-seal "$SEAL" --run "$R" "${SA[@]}" --shard "$i/$NSHARD" ) >> "$R/logs/neb_s$i.log" 2>&1 &
    SPIDS[$i]=$!; echo "${SPIDS[$i]}" > "$R/neb_s$i.pid"
  done
  st N "UMA NEB — 조각 $NSHARD 도는 중"
  BAD=
  for i in $(seq 0 $((NSHARD - 1))); do
    wait "${SPIDS[$i]}"; rc=$?; echo "$rc" > "$R/neb_s$i.rc"
    [ "$rc" -eq 0 ] || BAD="$BAD 조각 $i rc=$rc ($(lastbad "$R/logs/neb_s$i.log"))"
  done
  SPIDS=()
  [ -z "$BAD" ] || stop "UMA NEB:$BAD"

  PHASE=C; st C "회수 — E3 줄 · G0 ⑥ 고르기"
  drv neb-collect --run "$R" "${SA[@]}" > "$R/logs/neb_collect.log" 2>&1 || stop "회수 — $(lastbad "$R/logs/neb_collect.log")"
  drv status --run "$R" --write-verdict > /dev/null 2>&1
  date '+%F %T' > "$R/END.txt"
  PHASE=END; st END "끝 — 회수 블록을 붙인다"
  echo "[러너] 끝 — $(cat "$R/verdict.txt" 2>/dev/null)"
  trap - INT TERM HUP
  cleanup
  exit 0
fi

# ── CHECK
st CHECK "pw.x 링크 · 머리 · 봉인 · 판 · 체크포인트"
[ -x "$PY" ] || stop "uma python 이 없다 ($PY)"
[ -x "$PWX" ] || stop "pw.x 가 없다 ($PWX)"
. "$SNAP/tools/lib/qe_gpu_runtime.sh" ''
qe_gpu_setup "$PWX" > "$R/logs/qe_runtime.log" 2>&1 || stop "QE-GPU 런타임을 링크에서 못 읽었다 — $(lastbad "$R/logs/qe_runtime.log")"
_ldd_has_cuda "$PWX" || stop "pw.x 에 CUDA 라이브러리가 링크돼 있지 않다 (CPU 빌드) — QE run 은 GPU 로만"
( cd "$R/logs" && : > empty.in && export OMP_NUM_THREADS=1 && timeout 60 "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$PWX" -nk 1 -in empty.in > qe_probe.out 2>&1 )
grep -aq "Program PWSCF v" "$R/logs/qe_probe.out" || stop "pw.x 머리가 안 나왔다 — $(head -c 300 "$R/logs/qe_probe.out" | tr '\n' ' ')"
_nvq --query-gpu=memory.used --format=csv,noheader,nounits > /dev/null 2>&1 || stop "nvidia-smi 가 안 된다"
gpu_wait
# GPU 표본 (30 초) — 러너가 죽으면 같이 끝난다 · 잠금 fd 9 와 화면 (tee) 을 쥐지 않는다 (남은 sleep 이 다음 시작 · tmux 창 닫힘을 막지 않게)
( while kill -0 $$ 2>/dev/null; do printf '%s, %s\n' "$(date +%s)" "$(_nvq --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | head -1)" >> "$R/gpumem.csv"; sleep 30; done ) > /dev/null 2>&1 9>&- &
SAMPLER=$!
HF_HUB_OFFLINE=1 drv check --qe-out "$R/logs/qe_probe.out" --uma-load --write-sw "$R/software.json" > "$R/logs/check.log" 2>&1 \
  || stop "구동기 check — $(lastbad "$R/logs/check.log")"
sed 's/^/[check] /' "$R/logs/check.log"

# ── U
PHASE=U; st U "UMA 이완 — 조각 $NSHARD"
gpu_wait
drv init --run "$R" >> "$R/logs/driver.log" 2>&1 || stop "init — $(lastbad "$R/logs/driver.log")"
SPIDS=()
for i in $(seq 0 $((NSHARD - 1))); do
  rm -f "$R/uma_s$i.rc"
  ( cd "$R" && HF_HUB_OFFLINE=1 exec "$PY" "$DRV" uma --expect-seal "$SEAL" --run "$R" --shard "$i/$NSHARD" ) >> "$R/logs/uma_s$i.log" 2>&1 &
  SPIDS[$i]=$!; echo "${SPIDS[$i]}" > "$R/uma_s$i.pid"
done
st U "UMA 이완 — 조각 $NSHARD 도는 중"
BAD=
for i in $(seq 0 $((NSHARD - 1))); do
  wait "${SPIDS[$i]}"; rc=$?; echo "$rc" > "$R/uma_s$i.rc"
  [ "$rc" -eq 0 ] || BAD="$BAD 조각 $i rc=$rc ($(lastbad "$R/logs/uma_s$i.log"))"
done
SPIDS=()
[ -z "$BAD" ] || stop "UMA 이완:$BAD"

# ── P
PHASE=P; st P "고르기 · 풀어낸 상태 · E2 · 앞방향 11 · QE 입력"
gpu_wait
( cd "$R" && HF_HUB_OFFLINE=1 exec "$PY" "$DRV" picks --expect-seal "$SEAL" --run "$R" ) >> "$R/logs/picks.log" 2>&1 \
  || stop "$(lastbad "$R/logs/picks.log")"

# ── D
PHASE=D
mapfile -t ROLES < "$R/picks/qe/roles.txt"
[ "${#ROLES[@]}" -eq 11 ] || stop "roles.txt 역할 ${#ROLES[@]} 개 (11 이어야)"
k=0
for role in "${ROLES[@]}"; do
  k=$((k + 1)); D="$R/picks/qe/$role"
  drv qe-check --run "$R" --role "$role" > "$R/logs/qe_check_$role.log" 2>&1; c=$?
  case $c in
    0) okmark "$role"; st D "QE $k/11 $role — 이미 끝 (건너뜀)"; continue;;
    3) ;;
    *) stop "QE $k/11 $role — $(tail -1 "$R/logs/qe_check_$role.log" | cut -c1-300)";;
  esac
  ( cd "$R/picks/qe" && sha256sum -c --quiet SHA256SUMS ) > "$R/logs/qe_sums.log" 2>&1 || stop "QE 입력 · PP 지문이 고르기 때와 다르다 ($(head -2 "$R/logs/qe_sums.log" | tr '\n' ' '))"
  gpu_wait
  [ -e "$D/scf.out" ] && mv -f "$D/scf.out" "$R/logs/scf_${role}_$(date +%Y%m%d_%H%M%S).out.prev"
  st D "QE $k/11 $role — 도는 중"
  echo "$role" > "$R/qe_role.txt"
  T0=$(date +%s)
  ( cd "$D" && export OMP_NUM_THREADS=1 && exec "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$PWX" -nk 1 -in scf.in > scf.out 2> scf.err ) &
  QPID=$!; echo "$QPID" > "$R/qe.pid"
  while kill -0 "$QPID" 2>/dev/null; do
    if grep -aq 'number of k points=' "$D/scf.out" 2>/dev/null && ! grep -aq 'GPU acceleration is ACTIVE' "$D/scf.out" 2>/dev/null; then
      kill "$QPID" 2>/dev/null; wait "$QPID" 2>/dev/null; QPID=
      stop "QE $k/11 $role — GPU 줄 없이 돈다 (CPU 빌드) · 끊었다"
    fi
    sleep "$QE_POLL"
  done
  wait "$QPID"; rc=$?; QPID=
  printf '%s\t%s\t%s\n' "$role" "$(( $(date +%s) - T0 ))" "$rc" >> "$R/qe_wall.tsv"
  [ "$rc" -eq 0 ] || stop "QE $k/11 $role — pw.x rc=$rc ($(grep -a -m1 -A1 'Error in routine' "$D/scf.out" 2>/dev/null | tr -s ' \n' ' ' | cut -c1-200))"
  drv qe-check --run "$R" --role "$role" > "$R/logs/qe_check_$role.log" 2>&1; c=$?
  [ "$c" -eq 0 ] || stop "QE $k/11 $role — $(tail -1 "$R/logs/qe_check_$role.log" | cut -c1-300)"
  okmark "$role"
  rm -f "$D"/tmp/*.wfc* "$D"/tmp/*.mix* "$D"/tmp/"$role".save/wfc*.dat 2>/dev/null
done

# ── C
PHASE=C; st C "회수 — G0 앞방향 행 · 벽시계"
drv qe-collect --run "$R" > "$R/logs/collect.log" 2>&1 || stop "회수 — $(lastbad "$R/logs/collect.log")"
drv status --run "$R" --write-verdict > /dev/null 2>&1
date '+%F %T' > "$R/END.txt"
PHASE=END; st END "끝 — 회수 블록을 붙인다"
echo "[러너] 끝 — $(cat "$R/verdict.txt" 2>/dev/null)"
trap - INT TERM HUP
cleanup
exit 0
