#!/usr/bin/env bash
# =============================================================================
# stage2_submit_testkit.sh — DEM 03 2단계 제출 블록 가짜 HOME 시험의 공용 부품 (source 해서 쓴다 · 직접 돌리면 --selftest)
#
#   . tools/wad/stage2_submit_testkit.sh
#   tk_init <작업 폴더>                    # 가짜 QE 를 한 번 빌드 (cc) · root 면 TK_PRIV = setpriv (DAC 우회 권한 뺌)
#   tk_install_qe <HOME> <bin> [nompi]     # HOME/apps/qe-7.4.1-gpu/bin/pw.x = 진짜 ELF ($TK_MPI_SO · $TK_CUDART_SO 에 링크 · RPATH 없음) ·
#                                          #   HOME/apps/fakempi/{lib/$TK_MPI_SO,bin/mpirun} · HOME/apps/fakecuda/lib/$TK_CUDART_SO ·
#                                          #   <bin>/nvidia-smi (SLURM_JOB_GPUS 수만큼 장) · <bin>/hostname · <bin>/ldd (= $TK_LDD · 아래) · TK_LD = 두 lib 폴더 (LD_LIBRARY_PATH 꼴)
#                                          #   pw.x 가 할 일은 그 옆 pw.x.sh 에 시험이 쓴다 (ELF 가 인자 그대로 bash 로 돈다 · 기본 = rc 1)
#   tk_mock_slurm <bin> <기록 폴더>         # squeue · sinfo · sbatch 가짜 — sbatch 는 인자를 sbatch_calls (빈칸 이음) 와
#                                          #   sbatch_argv.<n> (NUL 구분 · tk_run_job 이 읽는다) 에 남긴다 · MOCK_* 로 실패 꼴
#   tk_run_job <sbatch_argv.n> <JOBID> <로그> [뺄 키 …]
#                                          # Slurm 흉내: --export 를 쉼표로 잘라 (ALL · NONE 은 거부) 그 변수 + SLURM_* 만 넘겨
#                                          #   스크립트를 /bin/bash 로 돈다 (cwd = 부른 곳 = 제출 폴더) · 뺄 키 = 그 변수가 제출 줄에서 빠진 꼴
#   bash tools/wad/stage2_submit_testkit.sh --selftest
#
# 왜 진짜 ELF 인가: 제출 블록은 로그인 노드에서 `env -i HOME PATH LD_LIBRARY_PATH ldd pw.x` 로 'not found' 를 본다.
#   가짜 ldd (echo) 로는 그 검사가 헛것을 잰다 — 진짜 ldd · 진짜 동적 링커가 답하게 한다 (라이브러리를 못 찾으면 rc 127).
# 호스트 격리 (2026-12-16 리뷰 GL R20 · agy A-P2-4 — WSL 에 시스템 libmpi.so.40 · libcuda.so.1 이 있어 '없음' 시험이 빨갰다):
#   · 가짜 MPI · cudart 의 soname 은 호스트에 없을 이름 ($TK_MPI_SO · $TK_CUDART_SO) 이다 — 블록 · 실행기는 'libmpi.so*' 꼴로만 읽는다.
#   · 드라이버 흉내는 블록의 예외 이름 그대로 libcuda.so.1 이라, 시험의 ldd ($TK_LDD · tk_install_qe 가 <bin>/ldd 로 둔다) 는
#     진짜 ldd 와 같은 길 (진짜 동적 링커 · LD_TRACE_LOADED_OBJECTS · 같은 출력 · 같은 끝 코드) 에 --inhibit-cache 만 더해 호스트
#     /etc/ld.so.cache 의 같은 이름 (WSL /usr/lib/wsl/lib/libcuda.so.1 등) 을 안 본다.
#
# ⛔ 이 키트가 못 하는 것
#   · 진짜 Slurm 의 --export 처리 전부가 아니다: 따옴표 안의 쉼표 · 값 없는 이름 (제출 환경에서 복사) · ALL 의 우선순위 ·
#     사이트 설정 · prolog/TaskProlog 가 넣는 변수 · slurmstepd 가 HOME 등을 채우는지 — '목록 + SLURM_* 만' 이라는 가장 좁은 꼴만 흉내낸다.
#   · 진짜 GPU · CUDA 드라이버 (libcuda.so.1) · Lmod module 함수 (ALL 없이는 잡에 안 넘어온다) · ibb 로그인 노드 · GPU 노드의 라이브러리 구성.
#   · 가짜 libmpi 는 빈 함수 하나다 — mpirun 은 '--oversubscribe -np N' 을 버리고 pw.x 를 한 번 돈다 (랭크 · 평면파 나눔 없음).
#   · 동적 링커의 기본 폴더 (/lib/x86_64-linux-gnu · /usr/lib/x86_64-linux-gnu 등 — 캐시를 꺼도 본다) 에 libcuda.so.1 이 있는 호스트
#     (리눅스에 NVIDIA 드라이버를 깐 기계) 에서는 '로그인 노드에 드라이버 없음' 흉내 (c26g · s16) 가 안 된다 — 그런 호스트는 s16 이 빨갛다
#     (가리지 않는다 · 셀프테스트 s19 가 캐시 흉내로 WSL 꼴만 본다).
# =============================================================================

TK_SRC=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/$(basename "${BASH_SOURCE[0]}")
TK_MPI_SO=libmpi.so.9999       # 호스트에 없을 이름 (GL R20) — 블록 · 실행기는 'libmpi.so' 머리만 본다
TK_CUDART_SO=libcudart.so.9999

tk_init() {  # $1 = 작업 폴더 (TK_DIR = $1/tk)
  TK_DIR=$1/tk; TK_PRIV=()
  mkdir -p "$TK_DIR/src" "$TK_DIR/lib" || { echo "⛔ tk_init: $TK_DIR 를 못 만든다"; return 2; }
  if [ "$(id -u)" = 0 ]; then
    TK_SETPRIV=$(command -v setpriv) || { echo "⛔ root 인데 setpriv 가 없다 — 실행기 pseudo_local 읽기 전용 검사를 재현 못 한다 (root 아닌 계정으로 돌린다)"; return 2; }
    TK_PRIV=("$TK_SETPRIV" --bounding-set -dac_override,-dac_read_search,-fowner)
  fi
  TK_CC=$(command -v cc || command -v gcc) || { echo "⛔ C 컴파일러 (cc · gcc) 가 없다 — 진짜 ELF 가짜 pw.x 를 못 만든다"; return 2; }
  TK_REAL_LDD=$(PATH=/usr/bin:/bin command -v ldd) || { echo "⛔ ldd 가 없다 (/usr/bin · /bin)"; return 2; }
  local rtlds; rtlds=$(sed -n 's/^RTLDLIST=//p' "$TK_REAL_LDD" | tr -d '"')
  [ -n "$rtlds" ] || { echo "⛔ $TK_REAL_LDD 에서 RTLDLIST 를 못 읽는다 (glibc ldd 가 아니다) — 호스트 캐시를 끈 시험 ldd 를 못 만든다"; return 2; }
  TK_LDD=$TK_DIR/ldd
  cat > "$TK_LDD" <<EOF
#!/bin/bash
# 시험 ldd (stage2_submit_testkit · 2026-12-16 리뷰 GL R20) — glibc ldd 와 같은 길 (RTLD --verify → LD_TRACE_LOADED_OBJECTS=1 RTLD 파일)
# 에 --inhibit-cache 만 더한다: 호스트 /etc/ld.so.cache 의 같은 이름 라이브러리를 안 본다. 파일 하나가 아니거나 동적 ELF 가 아니면 진짜 ldd.
if [ \$# -eq 1 ] && [ -f "\$1" ]; then
  f=\$1; case \$f in */*) ;; *) f=./\$f;; esac
  for r in $rtlds; do
    [ -x "\$r" ] || continue
    "\$r" --verify "\$f" > /dev/null 2>&1
    case \$? in 0|2) exec env LD_TRACE_LOADED_OBJECTS=1 "\$r" --inhibit-cache "\$f";; esac
  done
fi
exec $TK_REAL_LDD "\$@"
EOF
  chmod +x "$TK_LDD" || return 2
  printf 'int tk_fake_mpi(void) { return 40; }\n' > "$TK_DIR/src/mpi.c"
  printf 'int tk_fake_cudart(void) { return 12; }\n' > "$TK_DIR/src/cudart.c"
  printf 'int tk_fake_cuda(void) { return 1; }\n' > "$TK_DIR/src/cuda.c"   # GPU 드라이버 (libcuda.so.1) 흉내 — 로그인 노드에는 없다
  cat > "$TK_DIR/src/pw.c" <<'EOF'
/* 가짜 pw.x — 진짜 ELF · 자기 옆 pw.x.sh 를 인자 그대로 bash 로 돈다 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#ifndef TK_NOMPI
int tk_fake_mpi(void);
#endif
int tk_fake_cudart(void);
#ifdef TK_DRV
int tk_fake_cuda(void);
#endif
int main(int argc, char **argv) {
#ifndef TK_NOMPI
  if (tk_fake_mpi() != 40) return 125;
#endif
  if (tk_fake_cudart() != 12) return 125;
#ifdef TK_DRV
  if (tk_fake_cuda() != 1) return 125;
#endif
  char self[4096];
  ssize_t n = readlink("/proc/self/exe", self, sizeof self - 4);
  if (n <= 0) { perror("readlink /proc/self/exe"); return 126; }
  self[n] = '\0';
  strcat(self, ".sh");
  char **av = calloc((size_t)argc + 2, sizeof *av);
  if (!av) return 126;
  av[0] = "bash"; av[1] = self;
  for (int i = 1; i < argc; i++) av[i + 1] = argv[i];
  execv("/bin/bash", av);
  perror("execv /bin/bash");
  return 127;
}
EOF
  # RPATH · RUNPATH 없이 — LD_RUN_PATH 가 있으면 링커가 RUNPATH 를 박는다
  env -u LD_RUN_PATH "$TK_CC" -shared -fPIC -Wl,-soname,$TK_MPI_SO -o "$TK_DIR/lib/$TK_MPI_SO" "$TK_DIR/src/mpi.c" \
    && env -u LD_RUN_PATH "$TK_CC" -shared -fPIC -Wl,-soname,$TK_CUDART_SO -o "$TK_DIR/lib/$TK_CUDART_SO" "$TK_DIR/src/cudart.c" \
    && env -u LD_RUN_PATH "$TK_CC" -o "$TK_DIR/pw.x" "$TK_DIR/src/pw.c" -L"$TK_DIR/lib" -l:$TK_MPI_SO -l:$TK_CUDART_SO \
    && env -u LD_RUN_PATH "$TK_CC" -DTK_NOMPI -o "$TK_DIR/pw_nompi.x" "$TK_DIR/src/pw.c" -L"$TK_DIR/lib" -l:$TK_CUDART_SO \
    && mkdir -p "$TK_DIR/drv" \
    && env -u LD_RUN_PATH "$TK_CC" -shared -fPIC -Wl,-soname,libcuda.so.1 -o "$TK_DIR/drv/libcuda.so.1" "$TK_DIR/src/cuda.c" \
    && env -u LD_RUN_PATH "$TK_CC" -DTK_DRV -o "$TK_DIR/pw_drv.x" "$TK_DIR/src/pw.c" -L"$TK_DIR/lib" -L"$TK_DIR/drv" -l:$TK_MPI_SO -l:$TK_CUDART_SO -l:libcuda.so.1 \
    || { echo "⛔ tk_init: 가짜 pw.x · 라이브러리 컴파일 실패 ($TK_CC)"; return 2; }
}

tk_install_qe() {  # $1 = HOME · $2 = PATH 앞에 둘 bin · $3 = nompi (libmpi 없는 ELF) | drv (드라이버 libcuda.so.1 에도 링크된 ELF)
  local H=$1 B=$2 Q=$1/apps/qe-7.4.1-gpu/bin elf=pw.x
  [ "${3:-}" = nompi ] && elf=pw_nompi.x
  [ "${3:-}" = drv ] && elf=pw_drv.x
  mkdir -p "$Q" "$H/apps/fakempi/lib" "$H/apps/fakempi/bin" "$H/apps/fakecuda/lib" "$B" || return 1
  cp "$TK_DIR/$elf" "$Q/pw.x" && cp "$TK_DIR/lib/$TK_MPI_SO" "$H/apps/fakempi/lib/" && cp "$TK_DIR/lib/$TK_CUDART_SO" "$H/apps/fakecuda/lib/" \
    && cp "$TK_LDD" "$B/ldd" || return 1
  printf '#!/bin/bash\necho "가짜 pw.x: pw.x.sh 를 시험이 아직 안 썼다" >&2\nexit 1\n' > "$Q/pw.x.sh"
  printf '#!/bin/bash\nshift 3\nexec "$@"\n' > "$H/apps/fakempi/bin/mpirun"   # --oversubscribe -np N 을 버리고 pw.x 를 그대로
  cat > "$B/nvidia-smi" <<'EOF'
#!/bin/bash
n=0; [ -n "${SLURM_JOB_GPUS:-}" ] && n=$(printf '%s\n' "$SLURM_JOB_GPUS" | tr ',' '\n' | grep -c .)
case "$*" in
  *memory.used*) exit 0;;
  *index,name*) for ((i = 0; i < n; i++)); do echo "$i, FAKE RTX 3090, 0, 24576 MiB"; done;;
  *) for ((i = 0; i < n; i++)); do echo "$i"; done;;
esac
EOF
  printf '#!/bin/bash\necho fakenode\n' > "$B/hostname"
  chmod +x "$Q/pw.x" "$H/apps/fakempi/bin/mpirun" "$B/nvidia-smi" "$B/hostname" "$B/ldd" || return 1
  TK_LD="$H/apps/fakempi/lib:$H/apps/fakecuda/lib"
  # 드라이버는 GPU 노드의 시스템 경로에 있다 (잡 환경 값과 무관) — 흉내: TK_LD 에 안 넣는 따로 폴더 TK_DRV_LD
  TK_DRV_LD="$H/nodedrv/lib"; mkdir -p "$TK_DRV_LD" && cp "$TK_DIR/drv/libcuda.so.1" "$TK_DRV_LD/" || return 1
}

tk_mock_slurm() {  # $1 = bin · $2 = 기록 폴더 (queue · *_calls · sbatch_argv.<n>)
  local B=$1 M=$2
  mkdir -p "$B" "$M" || return 1
  : > "$M/queue"; : > "$M/sbatch_calls"; : > "$M/squeue_calls"; : > "$M/sinfo_calls"; rm -f "$M"/sbatch_argv.*
  cat > "$B/squeue" <<EOF
#!/bin/bash
printf '%s\n' "\$*" >> "$M/squeue_calls"
[ -n "\${MOCK_SQ_RC:-}" ] && { echo "squeue: error: fake rc \$MOCK_SQ_RC" >&2; exit "\$MOCK_SQ_RC"; }
cat "$M/queue"
EOF
  cat > "$B/sinfo" <<EOF
#!/bin/bash
printf '%s\n' "\$*" >> "$M/sinfo_calls"
[ -n "\${MOCK_SI_RC:-}" ] && { echo "sinfo: error: fake rc \$MOCK_SI_RC" >&2; exit "\$MOCK_SI_RC"; }
[ "\${MOCK_SI_EMPTY:-0}" = 1 ] && exit 0
printf '%s\n' "\${MOCK_SI_OUT:-14-00:00:00}"
EOF
  cat > "$B/sbatch" <<EOF
#!/bin/bash
[ "\${MOCK_SB_FAIL:-0}" = 1 ] && { echo "sbatch: error: fake failure" >&2; exit 1; }
printf '%s\n' "\$*" >> "$M/sbatch_calls"
n=\$(wc -l < "$M/sbatch_calls" | tr -d ' '); printf '%s\0' "\$@" > "$M/sbatch_argv.\$n"
[ "\${MOCK_SB_EMPTY:-0}" = 1 ] && exit 0
echo "\${MOCK_SB_OUT:-510001}"
EOF
  chmod +x "$B/squeue" "$B/sinfo" "$B/sbatch"
}

tk_run_job() {  # $1 = sbatch_argv.<n> · $2 = JOBID · $3 = 로그 · 나머지 = --export 에서 뺄 키
  local av=$1 id=$2 log=$3 a i k tok exp="" name="" cpus="" ng=0 script="" drop
  shift 3
  local -a A=() E=() T=()
  [ -s "$av" ] || { echo "tk_run_job: sbatch 인자 기록이 없다 ($av)" > "$log"; return 90; }
  while IFS= read -r -d '' a; do A+=("$a"); done < "$av"
  for ((i = 0; i < ${#A[@]}; i++)); do
    a=${A[$i]}
    case $a in
      --export=*) exp=${a#--export=};;
      --gres=gpu:*) ng=${a##*:};;
      -J) i=$((i + 1)); name=${A[$i]};;
      -c) i=$((i + 1)); cpus=${A[$i]};;
      -t|-A|-p|--qos|-N|-n) i=$((i + 1));;
      --parsable|--dependency=*|--no-requeue|--output=*|--mem=[0-9]*G) ;;   # 대기 · 되돌리기 · 로그 자리 · 메모리 한도는 흉내내지 않는다 (잡을 바로 돈다)
      -*) echo "tk_run_job: 흉내 못 내는 sbatch 인자 '$a'" > "$log"; return 90;;
      *) script=$a;;
    esac
  done
  [ -n "$script" ] && [ -f "$script" ] || { echo "tk_run_job: 잡 스크립트가 없다 ('$script')" > "$log"; return 90; }
  [[ "$ng" =~ ^[0-9]+$ ]] || { echo "tk_run_job: --gres 장 수를 못 읽는다 ('$ng')" > "$log"; return 90; }
  [ -n "$exp" ] || { echo "tk_run_job: --export 가 없다 = Slurm 기본 ALL — 이 키트는 ALL 을 흉내내지 않는다" > "$log"; return 91; }
  IFS=, read -r -a T <<< "$exp"   # Slurm 처럼 쉼표로 자른다 (값 안의 쉼표도 자른다)
  : > "$log"
  for tok in "${T[@]}"; do
    case $tok in
      ALL|NONE) echo "tk_run_job: --export 에 $tok — 블록은 목록 꼴만 쓴다" >> "$log"; return 92;;
      "") ;;
      *=*) k=${tok%%=*}
           for drop in "$@"; do [ "$drop" = "$k" ] && continue 2; done
           E+=("$tok");;
      *) echo "tk_run_job: '=' 없는 조각 '$tok' 은 버렸다 (Slurm 은 제출 환경에서 그 이름을 찾는다 · 없으면 버린다)" >> "$log";;
    esac
  done
  E+=(SLURM_JOB_ID="$id" SLURM_JOBID="$id" SLURM_JOB_NAME="$name" SLURM_SUBMIT_DIR="$PWD")
  [ -n "$cpus" ] && E+=(SLURM_CPUS_PER_TASK="$cpus")
  [ "$ng" -gt 0 ] && E+=(SLURM_JOB_GPUS="$(seq -s, 0 $((ng - 1)))")
  env -i "${E[@]}" ${TK_PRIV[@]+"${TK_PRIV[@]}"} /bin/bash "$script" >> "$log" 2>&1
}

# ── selftest (직접 돌릴 때만) ────────────────────────────────────────────────────────────────────────────
_tk_selftest() {
  local W ok=0 bad=0 r H M out
  W=$(mktemp -d "${TMPDIR:-/tmp}/tkst.XXXXXX") || return 2
  trap 'chmod -R u+w "$W" 2>/dev/null; rm -rf "$W"' RETURN
  _c() { if eval "$2"; then ok=$((ok+1)); echo "  ✓ $1"; else bad=$((bad+1)); echo "  ✗ $1"; fi; }
  tk_init "$W" || return 2
  H=$W/home; M=$W/mock; mkdir -p "$H"
  tk_install_qe "$H" "$W/bin" && tk_mock_slurm "$W/bin" "$M" || { echo "⛔ 설치 실패"; return 2; }
  local Q=$H/apps/qe-7.4.1-gpu/bin
  local BP="$W/bin:/usr/bin:/bin"   # 블록처럼 <bin> 이 앞 — ldd = 시험 ldd (호스트 캐시 끔)
  _c "s01 pw.x 는 ELF 다 (가짜 ldd 아님 · 진짜 ldd 가 읽는다)" '[ "$(head -c 4 "$Q/pw.x" | od -An -c | tr -d " ")" = "177ELF" ]'
  out=$(env -i PATH="$BP" ldd "$Q/pw.x" 2>&1)
  _c "s02 ⛔음성 LD 없이 ldd — $TK_MPI_SO · $TK_CUDART_SO 둘 다 not found (RPATH 없음 · 블록 검사가 헛것을 안 잰다)" \
     'grep -qF "$TK_MPI_SO => not found" <<< "$out" && grep -qF "$TK_CUDART_SO => not found" <<< "$out"'
  out=$(env -i PATH="$BP" LD_LIBRARY_PATH="$TK_LD" ldd "$Q/pw.x" 2>&1)
  _c "s03 LD = TK_LD 면 not found 0 · libmpi 가 fakempi/lib 절대 경로로 풀린다" \
     '! grep -q "not found" <<< "$out" && grep -qF "$TK_MPI_SO => $H/apps/fakempi/lib/$TK_MPI_SO " <<< "$out"'
  _c "s18 시험 ldd = <bin>/ldd · 진짜 ldd 와 같은 줄 (주소만 빼고 · LD 있음 · 없음 · 동적 아님 · 없는 파일 끝 코드까지)" '
    [ "$(env -i PATH="$BP" bash -c "command -v ldd")" = "$W/bin/ldd" ] && cmp -s "$W/bin/ldd" "$TK_LDD" &&
    for ld in "$TK_LD" ""; do
      a=$(env -i PATH="$BP" LD_LIBRARY_PATH="$ld" ldd "$Q/pw.x" 2>&1; echo "rc=$?"); b=$(env -i PATH=/usr/bin:/bin LD_LIBRARY_PATH="$ld" "$TK_REAL_LDD" "$Q/pw.x" 2>&1; echo "rc=$?")
      [ "$(sed "s/ (0x[0-9a-f]*)//" <<< "$a")" = "$(sed "s/ (0x[0-9a-f]*)//" <<< "$b")" ] || exit 1
    done &&
    for f in "$Q/pw.x.sh" "$W/nope"; do
      a=$(env -i PATH="$BP" ldd "$f" 2>&1; echo "rc=$?"); b=$(env -i PATH=/usr/bin:/bin "$TK_REAL_LDD" "$f" 2>&1; echo "rc=$?")
      [ "$a" = "$b" ] && [ "${a##*rc=}" != 0 ] || exit 1
    done'
  printf '#!/bin/bash\necho "ARGS:$*"\n' > "$Q/pw.x.sh"
  out=$(env -i PATH=/usr/bin:/bin "$Q/pw.x" -nk 1 -in x.in 2>&1); r=$?
  _c "s04 ⛔음성 LD 없이 pw.x 실행 — 진짜 동적 링커가 rc 127 로 멈춘다" '[ "$r" = 127 ] && grep -q "error while loading shared libraries" <<< "$out"'
  out=$(env -i PATH=/usr/bin:/bin LD_LIBRARY_PATH="$TK_LD" "$Q/pw.x" -nk 1 -in x.in 2>&1); r=$?
  _c "s05 LD 있으면 pw.x 가 옆 pw.x.sh 를 인자 그대로 돈다" '[ "$r" = 0 ] && [ "$out" = "ARGS:-nk 1 -in x.in" ]'
  tk_install_qe "$W/h2" "$W/bin2" nompi
  out=$(env -i PATH="$BP" LD_LIBRARY_PATH="$TK_LD" ldd "$W/h2/apps/qe-7.4.1-gpu/bin/pw.x" 2>&1)
  _c "s06 ⛔음성 nompi ELF — ldd 에 libmpi 줄이 없다 · libcudart 는 풀린다" '! grep -q "libmpi" <<< "$out" && grep -qF "$TK_CUDART_SO => /" <<< "$out"'
  tk_install_qe "$W/h3" "$W/bin3" drv
  out=$(env -i PATH="$BP" LD_LIBRARY_PATH="$TK_LD" ldd "$W/h3/apps/qe-7.4.1-gpu/bin/pw.x" 2>&1)
  _c "s16 ⛔음성 drv ELF · 로그인 노드 흉내 (LD = TK_LD) — 시험 ldd 에 'libcuda.so.1 => not found' 하나뿐 · libmpi · libcudart 는 풀린다" \
     '[ "$(grep -c "not found" <<< "$out")" = 1 ] && grep -qE "^[[:space:]]*libcuda\.so\.1 => not found" <<< "$out" && grep -qF "$TK_MPI_SO => /" <<< "$out" && grep -qF "$TK_CUDART_SO => /" <<< "$out"'
  out=$(env -i PATH="$BP" LD_LIBRARY_PATH="$TK_LD:$TK_DRV_LD" ldd "$W/h3/apps/qe-7.4.1-gpu/bin/pw.x" 2>&1)
  _c "s17 drv ELF · GPU 노드 흉내 (드라이버 폴더 있음) — not found 0 · libcuda.so.1 이 nodedrv 로 풀린다" \
     '! grep -q "not found" <<< "$out" && grep -qE "libcuda\.so\.1 => $W/h3/nodedrv/lib/libcuda\.so\.1 " <<< "$out"'
  # s19 호스트 흉내 (GL R20 · WSL 꼴) — 이 마운트 이름공간 안에서만 /etc/ld.so.cache 를 '시스템 libmpi.so.40 · libcudart.so.12 · libcuda.so.1 이 있는'
  #   캐시로 바꿔 끼우고 s02 · s16 꼴을 다시 본다 (root · unshare · ldconfig 가 있어야 — 없으면 건너뜀을 찍는다 · 호스트 파일은 안 건드린다)
  if [ "$(id -u)" = 0 ] && unshare -m --propagation private true 2>/dev/null && command -v ldconfig > /dev/null; then
    mkdir -p "$W/hostlib" && for so in mpi:libmpi.so.40 cudart:libcudart.so.12 cuda:libcuda.so.1; do
      env -u LD_RUN_PATH "$TK_CC" -shared -fPIC -Wl,-soname,${so#*:} -o "$W/hostlib/${so#*:}" "$TK_DIR/src/${so%%:*}.c" || return 2; done
    env -u LD_RUN_PATH "$TK_CC" -o "$W/hostprobe" "$TK_DIR/src/pw.c" -DTK_DRV -L"$W/hostlib" -l:libmpi.so.40 -l:libcudart.so.12 -l:libcuda.so.1 2> /dev/null \
      || { echo "⛔ s19 탐침 ELF 를 못 만든다"; return 2; }
    { echo "$W/hostlib"; cat /etc/ld.so.conf.d/*.conf 2>/dev/null | grep '^/'; } > "$W/host.conf" && ldconfig -X -C "$W/host.cache" -f "$W/host.conf" 2> /dev/null \
      || { echo "⛔ s19 흉내 캐시를 못 만든다 (ldconfig -C)"; return 2; }
    out=$(unshare -m --propagation private bash -c 'mount --bind "$1" /etc/ld.so.cache || exit 9
      echo "== probe"; env -i PATH=/usr/bin:/bin ldd "$2"
      echo "== pw"; env -i PATH="$3" ldd "$4"
      echo "== drv"; env -i PATH="$3" LD_LIBRARY_PATH="$5" ldd "$6"
      echo "== drv_real"; env -i PATH=/usr/bin:/bin LD_LIBRARY_PATH="$5" ldd "$6"' _ "$W/host.cache" "$W/hostprobe" "$BP" "$Q/pw.x" "$TK_LD" "$W/h3/apps/qe-7.4.1-gpu/bin/pw.x" 2>&1)
    sec() { awk -v s="== $1" '''$0 == s { p = 1; next } /^== / { p = 0 } p''' <<< "$out"; }
    _c "s19 시험 자체 (호스트 흉내 캐시) — 진짜 ldd 가 libmpi.so.40 · libcudart.so.12 · libcuda.so.1 을 흉내 호스트 폴더로 푼다 · 드라이버 ELF 의 libcuda.so.1 도 (옛 키트의 s02 · s16 이 여기서 빨갛다)" \
       '[ "$(sec probe | grep -c "=> $W/hostlib/")" = 3 ] && sec drv_real | grep -qF "libcuda.so.1 => $W/hostlib/libcuda.so.1"'
    _c "s19 ⛔음성 호스트 흉내 캐시 안에서도 — LD 없이 $TK_MPI_SO · $TK_CUDART_SO not found · 드라이버 ELF 는 시험 ldd 에 libcuda.so.1 => not found 하나뿐" \
       'sec pw | grep -qF "$TK_MPI_SO => not found" && sec pw | grep -qF "$TK_CUDART_SO => not found" &&
        [ "$(sec drv | grep -c "not found")" = 1 ] && sec drv | grep -qE "^[[:space:]]*libcuda\.so\.1 => not found"'
  else
    echo "  · s19 건너뜀 (root · unshare -m · ldconfig 중 없음 — 호스트 흉내 캐시를 못 끼운다)"
  fi
  # 잡 환경 — 목록 + SLURM_* 만
  printf '#!/bin/bash\nenv | LC_ALL=C sort > "$OUTF"\necho "GPUS=$(nvidia-smi --query-gpu=index --format=csv,noheader 2>/dev/null | grep -c .)" >> "$OUTF"\n' > "$W/job.sh"
  mkdir -p "$W/sub"
  ( cd "$W/sub" && env -i PATH="$W/bin:/usr/bin:/bin" OUTF="$W/env1" sbatch --parsable -J tkjob --gres=gpu:rtx3090:3 -c 12 -t 7-00:00:00 \
      --export=NGPU=3,OUTF="$W/env1",PATH="$W/bin:/usr/bin:/bin" "$W/job.sh" > /dev/null )
  ( cd "$W/sub" && tk_run_job "$M/sbatch_argv.1" 7001 "$W/job1.log" ); r=$?
  _c "s07 잡 환경 = 목록 (NGPU · OUTF · PATH) + SLURM_* (+ bash 가 스스로 두는 PWD · SHLVL · _) 뿐 — HOME · LD_LIBRARY_PATH · USER 없음" \
     '[ "$r" = 0 ] && [ "$(cut -d= -f1 "$W/env1" | grep -vE "^(GPUS|PWD|SHLVL|_)$" | tr "\n" " ")" = "NGPU OUTF PATH SLURM_CPUS_PER_TASK SLURM_JOBID SLURM_JOB_GPUS SLURM_JOB_ID SLURM_JOB_NAME SLURM_SUBMIT_DIR " ]'
  _c "s08 --gres 3 장 → 잡 안 nvidia-smi 3 장 · SLURM_CPUS_PER_TASK 12 · cwd = 제출 폴더" \
     'grep -qx "GPUS=3" "$W/env1" && grep -qx "SLURM_CPUS_PER_TASK=12" "$W/env1" && grep -qx "PWD=$W/sub" "$W/env1"'
  ( cd "$W/sub" && tk_run_job "$M/sbatch_argv.1" 7002 "$W/job2.log" PATH ); r=$?
  _c "s09 ⛔음성 뺄 키 PATH — 잡에 PATH 없음 (bash 기본값) · 가짜 nvidia-smi 못 찾음 0 장" \
     '[ "$r" = 0 ] && ! grep -q "^PATH=$W/bin" "$W/env1" && grep -qx "GPUS=0" "$W/env1"'
  ( cd "$W/sub" && env -i PATH="$W/bin:/usr/bin:/bin" sbatch -J tkjob2 --export=OUTF="$W/env3",PATH=/usr/bin:/opt/a,b:/bin "$W/job.sh" > /dev/null )
  ( cd "$W/sub" && tk_run_job "$M/sbatch_argv.2" 7003 "$W/job3.log" ); r=$?
  _c "s10 ⛔음성 값 안의 쉼표 — Slurm 처럼 잘려 PATH=/usr/bin:/opt/a · 'b:/bin' 조각은 버림 (기록)" \
     '[ "$r" = 0 ] && grep -qx "PATH=/usr/bin:/opt/a" "$W/env3" && grep -qF "'\''b:/bin'\'' 은 버렸다" "$W/job3.log"'
  ( cd "$W/sub" && env -i PATH="$W/bin:/usr/bin:/bin" sbatch -J tkjob3 --export=ALL,OUTF=x "$W/job.sh" > /dev/null )
  ( cd "$W/sub" && tk_run_job "$M/sbatch_argv.3" 7004 "$W/job4.log" ); r=$?
  _c "s11 ⛔음성 --export=ALL,… 거부 (rc 92)" '[ "$r" = 92 ]'
  ( cd "$W/sub" && env -i PATH="$W/bin:/usr/bin:/bin" sbatch -J tkjob4 "$W/job.sh" > /dev/null )
  ( cd "$W/sub" && tk_run_job "$M/sbatch_argv.4" 7005 "$W/job5.log" ); r=$?
  _c "s12 ⛔음성 --export 없음 (= 기본 ALL) 거부 (rc 91)" '[ "$r" = 91 ]'
  ( cd "$W/sub" && env -i PATH="$W/bin:/usr/bin:/bin" sbatch -J tkjob5 --exclusive --export=OUTF=x "$W/job.sh" > /dev/null )
  ( cd "$W/sub" && tk_run_job "$M/sbatch_argv.5" 7006 "$W/job6.log" ); r=$?
  _c "s13 ⛔음성 흉내 못 내는 sbatch 인자 (--exclusive) 거부 (rc 90)" '[ "$r" = 90 ]'
  ( cd "$W/sub" && env -i PATH="$W/bin:/usr/bin:/bin" sbatch -J tkjob6 --mem=lots --export=OUTF=x "$W/job.sh" > /dev/null )
  ( cd "$W/sub" && tk_run_job "$M/sbatch_argv.6" 7007 "$W/job7.log" ); r=$?
  _c "s13b ⛔음성 --mem 이 숫자+G 꼴이 아니면 거부 (rc 90)" '[ "$r" = 90 ]'
  if [ "$(id -u)" = 0 ]; then
    : > "$W/ro"; chmod 0444 "$W/ro"
    printf '#!/bin/bash\n[ -w "$1" ] && echo W || echo RO\n' > "$W/wr.sh"
    _c "s14 ⛔음성 root — setpriv 없이는 0444 파일도 쓸 수 있다 (그래서 실행기 검사가 안 걸린다)" '[ "$(/bin/bash "$W/wr.sh" "$W/ro")" = W ]'
    _c "s15 root — TK_PRIV (DAC 우회 권한 뺌) 아래에서는 0444 파일을 못 쓴다" '[ "$(env -i "${TK_PRIV[@]}" /bin/bash "$W/wr.sh" "$W/ro")" = RO ]'
  fi
  echo "stage2_submit_testkit selftest $ok/$((ok+bad))"
  [ "$bad" = 0 ]
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then
  case "${1:-}" in
    --selftest) _tk_selftest; exit $?;;
    *) echo "쓰는 법: source 해서 tk_* 함수를 쓴다 · 직접 돌리면 --selftest"; exit 2;;
  esac
fi
