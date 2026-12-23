#!/usr/bin/env bash
# start_zn_hit2.sh — Zn 배터리 첫 점검 (ORCA 0 · 1 단계 · 잡 22 개) 을 hit2 (WSL · CPU 10 코어 · GPU 없음) 에서 시작한다.
#   하는 일은 gabia 블록 (kb/projects/zn_step0_gabia_block_2026_12_23.md) 과 같다 — 같은 도구 · 같은 봉인 입력 · 같은 비준 확인. 자리와 ORCA · MPI 찾기만 다르다.
#   붙이는 한 줄 · watch 한 줄 = kb/projects/zn_step0_hit2_block_2026_12_23.md (그 줄이 ORCA 를 옮기고 · 이 파일의 지문을 확인하고 부른다).
#   바꿀 수 있는 것 (환경 변수): NUMHESS=none|smd · RETRY=0|1
# 순서: ① 이미 도나 · 기계 → ② 필요한 파일만 풀기 → ③ 지문 · 비준 · ORCA 와 MPI 짝 → ④ tmux 에서 시작 (3 분 지켜봄).
# MPI: 옮겨 온 ~/apps/openmpi-4.1.6 이 이 기계에서 돌면 그것 · 안 되면 conda-forge 의 OpenMPI 4.1.6 을 홈 안에 받는다 (sudo 없음 · ≈ 60 MB). 이 기계에 이미 있는 mpirun 은 쓰지도 바꾸지도 않는다.
# ⛔ 못 하는 것: ORCA 를 옮기지 않는다 (붙이는 줄이 먼저 한다) · 다른 프로그램을 끄지 않는다 · 결과를 저장소로 보내지 않는다 · 걸릴 시간을 어림하지 않는다.
set +H; set -o pipefail; export GIT_TERMINAL_PROMPT=0 PYTHONUTF8=1
W=$HOME/work/zn_day1_repo; R=$HOME/work/runs/zn_binder_cluster_2026_12_23; S=zn_day1; A=$HOME/apps; OD=$A/orca-6.1.1; NUMHESS=${NUMHESS:-none}; RETRY=${RETRY:-0}
SET=db/inputs/zn_binder_cluster_2026_12_23; CARD=db/properties/zn_binder_cluster_estimand_2026_12_23.json
MM_URL=https://github.com/mamba-org/micromamba-releases/releases/download/2.10.0-0/micromamba-linux-64
MM_SHA=443d1d661dae658b6759b11202ab3f914678e4a0fff571d27c0d574182d1b520
for v in $(compgen -e | grep -E '^(OMPI|PMIX|PRTE|OPAL)_'); do unset "$v"; done      # 이 기계의 다른 MPI 설정이 섞이지 않게 (이 스크립트 안에서만)

stop() { echo "⛔ $1"; exit 1; }          # 붙이는 줄이 이어서 '화면을 그대로 붙여 주세요' 를 찍는다
mp() { local P=$1; shift; OPAL_PREFIX=$P PATH=$P/bin:$PATH LD_LIBRARY_PATH=$P/lib OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1 OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,vader OMPI_MCA_hwloc_base_binding_policy=none "$@"; }
mpi_ok() {   # $1 = OpenMPI 폴더 — 4.1.x 인가 · 빠진 라이브러리가 없나 · 랭크 둘이 진짜로 뜨나. 안 되면 까닭을 WHY 에.
  local P=$1 x
  [ -x "$P/bin/mpirun" ] && [ -e "$P/lib/libmpi.so.40" ] || { WHY="폴더가 없다"; return 1; }
  x=$(LD_LIBRARY_PATH=$P/lib ldd "$P/bin/mpirun" "$P/lib/libmpi.so.40" 2>&1 | grep 'not found' | awk '{print $1}' | sort -u | tr '\n' ' '); [ -z "$x" ] || { WHY="빠진 라이브러리 $x"; return 1; }
  x=$(mp "$P" mpirun --version 2>&1 | grep -m1 -oE 'Open MPI\) [0-9.]+'); case "$x" in *" 4.1."*) ;; *) WHY="판이 4.1 이 아니다 (${x:-못 읽음})"; return 1;; esac
  x=$(mp "$P" timeout 60 mpirun --oversubscribe -np 2 sh -c 'echo rank$OMPI_COMM_WORLD_RANK' 2>&1 | grep -E '^rank[01]$' | sort | tr '\n' ' '); [ "$x" = "rank0 rank1 " ] || { WHY="랭크 둘이 안 뜬다"; return 1; }
}
orca_ok() {   # $1 = OpenMPI 폴더 — ORCA 병렬 바이너리가 이 MPI 로 다 풀리나
  local n x; n=$(ls "$OD" | grep -m1 -E '^orca_.*_mpi$') || { WHY="ORCA 폴더에 병렬 바이너리 (*_mpi) 가 없다"; return 1; }
  x=$(LD_LIBRARY_PATH=$1/lib:$OD:$OD/lib ldd "$OD/$n" 2>&1 | grep 'not found' | awk '{print $1}' | sort -u | tr '\n' ' '); [ -z "$x" ] || { WHY="$n 에 빠진 라이브러리 $x"; return 1; }
}
get_mpi() {   # conda-forge 의 OpenMPI 4.1.6 을 홈 안에 (sudo 없음)
  local M=$A/micromamba
  mkdir -p "$A" && curl -fsSL -m 300 "$MM_URL" -o "$M" && echo "$MM_SHA  $M" | sha256sum -c --quiet - && chmod +x "$M" \
    && MAMBA_ROOT_PREFIX=$A/mamba_root "$M" create -y -q -p "$A/openmpi-4.1.6-conda" -c conda-forge --override-channels openmpi=4.1.6 > "$A/openmpi_conda.log" 2>&1
}

echo "CPU ORCA (분자 계산 · GPU 를 안 쓴다) — hit2 · 다른 프로그램은 건드리지 않는다"
echo "== ① 이미 도나 · 기계"
tmux has-session -t "=$S" 2>/dev/null && stop "tmux $S 가 이미 있다 — 새로 시작하지 않는다 (watch 줄로 본다)"
free -g | sed -n 1,2p; echo "   CPU 를 많이 쓰는 것: $(ps -eo pcpu,comm --sort=-pcpu --no-headers | head -3 | awk '{printf "%s %s%% · ", $2, $1}')"

echo "== ② 판 풀기 — $(git -C "$W" log --oneline -1 FETCH_HEAD | cut -c1-90)"
git -C "$W" update-ref --no-deref HEAD FETCH_HEAD && git -C "$W" read-tree HEAD \
  && git -C "$W" checkout -q HEAD -- tools/zn tools/sdcp/orca_mpi_env.sh $SET $CARD db/governance/decisions.json || stop "필요한 파일을 못 풀었다"

echo "== ③ 지문 · 비준 — 도구 넷 · 봉인 목록 · 입력 22 개 · 결정 원장 · ORCA 와 MPI 짝"
( cd "$W" && printf '%s\n' \
  "faf1a3cc4abce81c70e8bb8d20b3a01b156a513bc7fa3bfd6fac7af0f4bd1ea5  tools/zn/zn_orca.py" \
  "7092669d51dfb40e9ed2dea5827db31566a58139766fe5a42bcfcddfce8ddbfe  tools/zn/zn_starts.py" \
  "22018e7aff79fc3d1ab01a4e5cc151053bfbbc528e7dc8ac2815303c514434ca  tools/zn/watch_zn_gabia.sh" \
  "cdcb4b76ac862e294d7c05ff17d042caa2f1a35c88c8ee7f78a37467363c99b1  tools/sdcp/orca_mpi_env.sh" \
  "8fd411c239ec31b794e410e7b3dcb403cf3f526602f1fad00601791ffeb18248  $SET/SHA256SUMS" \
  | sha256sum -c --quiet - && python3 tools/zn/zn_orca.py check --approved ) || stop "지문이나 비준이 안 맞는다 — 시작하지 않았다"
[ -x "$OD/orca" ] || stop "ORCA 가 없다 (~/apps/orca-6.1.1) — 문서의 한 줄을 통째로 붙인다 (그 줄이 옮긴다)"
P=
for c in "$A/openmpi-4.1.6" "$A/openmpi-4.1.6-conda" get; do
  if [ "$c" = get ]; then echo "   MPI 를 새로 받는다 (conda-forge OpenMPI 4.1.6 · 홈 안 · ≈ 60 MB)"; get_mpi || stop "MPI 를 못 받았다 — $(tail -n 2 "$A/openmpi_conda.log" 2>/dev/null | tr '\n' ' ')"; c=$A/openmpi-4.1.6-conda; fi
  if mpi_ok "$c" && orca_ok "$c"; then P=$c; break; fi
  echo "   안 쓴다: ~${c#"$HOME"} — $WHY"
done
[ -n "$P" ] || stop "ORCA 와 맞는 MPI 를 못 찾았다"
echo "   ORCA 6.1.1 폴더 ✓ · MPI = ~${P#"$HOME"} (랭크 둘 시험 ✓)"

echo "== ④ 시작 — tmux $S · 프로브 (물 · I2) → 0 단계 → 통과할 때만 1 단계 (로그 ~${R#"$HOME"}/runner.log)"
mkdir -p "$R" && touch "$R/runner.log" && N=$(wc -l < "$R/runner.log") && PY=$(command -v python3) || stop "실행 폴더를 못 만들었다"
tmux new-session -d -s $S "cd '$W' && LD_LIBRARY_PATH='$P/lib' PYTHONUTF8=1 exec '$PY' tools/zn/zn_orca.py run --work '$R' --orca '$OD/orca' --numhess $NUMHESS $([ "$RETRY" = 1 ] && echo --retry) >> '$R/runner.log' 2>&1" || stop "tmux 를 못 띄웠다"
echo "   프로브가 끝나는지 3 분까지 지켜본다 (안 끝나도 계산은 이어진다)"
for i in $(seq 36); do sleep 5; tail -n +$((N+1)) "$R/runner.log" | grep -qE '══ 0 단계|══ 끝|⛔' && break; tmux has-session -t "=$S" 2>/dev/null || break; done
tail -n +$((N+1)) "$R/runner.log" | tail -n 40
if tmux has-session -t "=$S" 2>/dev/null; then echo "== 끝 — 돌고 있다. watch 줄로 본다"
elif tail -n +$((N+1)) "$R/runner.log" | grep -q '══ 끝 ══'; then echo "== 끝 — 0 · 1 단계가 다 끝나 있다"
else stop "러너가 멈췄다 — 바로 위의 ⛔ 줄이나 '판정: 멈춤' 줄이 까닭이다"; fi
