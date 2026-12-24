#!/usr/bin/env bash
# zn_ibb_check.sh — 학교 클러스터 (ibb) 의 CPU 노드에서 Zn 배터리 ORCA (분자 계산) 를 쓸 수 있는지 보는 점검 잡 하나를 낸다. 로그인 노드에서 부른다. 본 계산은 안 낸다.
#   붙이는 한 줄 = kb/projects/zn_step2_ibb_check_2026_12_24.md (그 줄이 ORCA 와 MPI 를 옮기고 · 이 파일의 지문을 확인하고 부른다).
#   점검 = 물 넷 · I2 · Zn(H2O)6 을 돌려 hit2 의 에너지 · 시간과 맞댄다 (작업 열 = 칸 스물 · 40 GB · 한도 두 시간).
# 순서: ① 프로그램 · 큐 → ② 필요한 파일만 받기 (~/work/zn_ibb/<판> · 다른 잡이 쓰는 폴더는 안 건드린다) → ③ 지문 · 비준 → ④ ORCA 와 MPI 짝 → ⑤ 제출.
# MPI: kgy 에서 옮겨 온 ~/apps/openmpi-4.1.6 이 이 기계에서 돌면 그것 · 안 되면 conda-forge 의 OpenMPI 4.1.6 을 홈 안에 받는다 (sudo 없음 · ≈ 60 MB). 이 기계에 이미 있는 mpirun 은 쓰지도 바꾸지도 않는다.
# 다시 붙여도 된다 — 점검 잡이 큐에 있으면 내지 않는다 · 점검 폴더는 낼 때마다 새로 만든다.
# ⛔ 못 하는 것: ORCA 를 옮기지 않는다 (붙이는 줄이 먼저 한다) · 자리가 언제 나는지는 Slurm 이 정한다 · 계산 노드가 로그인 노드와 다른 판의 리눅스면 여기서 본 MPI 시험이 소용없다 (그러면 잡이 스스로 멈춘다).
set +H; set -o pipefail; export GIT_TERMINAL_PROMPT=0 PYTHONUTF8=1
B=claude/friendly-meitner-lldvar; M=$HOME/work/Yonghoon-DEM-DFT; A=$HOME/apps; OD=$A/orca-6.1.1; L=$HOME/work/ibb_jobs; PYX=$A/miniforge3/envs/uma/bin/python
SET=db/inputs/zn_binder_cluster_2026_12_23; CARD=db/properties/zn_binder_cluster_estimand_2026_12_23.json
SRC=db/raw/zn_binder_cluster_2026_12_23/hit2_1223_190905; WANT=be56e235d838bc1aad5be721166527501db57e0238d30a71ba759eb930b5c59c
MM_URL=https://github.com/mamba-org/micromamba-releases/releases/download/2.10.0-0/micromamba-linux-64
MM_SHA=443d1d661dae658b6759b11202ab3f914678e4a0fff571d27c0d574182d1b520
PINS="49947b780f6eb217a9a69f466138695f6046afd91ec6b5fc107f31b5788d2dd6  tools/zn/zn_slurm.py
bb4e2747698087f58d16044e4931e0cb37cc6356531f85fed31d37513da43f24  tools/zn/zn_ibb_check.sbatch
6d6c5aef8514fc87ed4f5ab4384e0b98a35c7961705e1fc70eb2582eea0abcd3  tools/zn/watch_zn_ibb_check.sh
faf1a3cc4abce81c70e8bb8d20b3a01b156a513bc7fa3bfd6fac7af0f4bd1ea5  tools/zn/zn_orca.py
7092669d51dfb40e9ed2dea5827db31566a58139766fe5a42bcfcddfce8ddbfe  tools/zn/zn_starts.py
27e222ca6e248356fadf4d22754fb691b1074677ebeb5026aae63bb86799ffea  tools/zn/zn_seed.py
cdcb4b76ac862e294d7c05ff17d042caa2f1a35c88c8ee7f78a37467363c99b1  tools/sdcp/orca_mpi_env.sh
8fd411c239ec31b794e410e7b3dcb403cf3f526602f1fad00601791ffeb18248  db/inputs/zn_binder_cluster_2026_12_23/SHA256SUMS
be56e235d838bc1aad5be721166527501db57e0238d30a71ba759eb930b5c59c  db/raw/zn_binder_cluster_2026_12_23/hit2_1223_190905/SHA256SUMS"
for v in $(compgen -e | grep -E '^(OMPI|PMIX|PRTE|OPAL)_'); do unset "$v"; done      # 이 기계의 다른 MPI 설정이 섞이지 않게 (이 스크립트 안에서만)

stop() { echo "⛔ $1"; exit 1; }          # 붙이는 줄이 이어서 '화면을 그대로 붙여 주세요' 를 찍는다
mp() { local P=$1; shift; OPAL_PREFIX=$P PATH=$P/bin:$PATH LD_LIBRARY_PATH=$P/lib OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,vader OMPI_MCA_hwloc_base_binding_policy=none "$@"; }
lost() { grep 'not found' | sed -E 's/^[[:space:]]+//; s/ \(required by.*//; s/^.*(version `[^ ]+).*/\1/; s/ =>.*//' | sort -u | head -3 | tr '\n' ' '; }      # ldd 가 못 찾은 것 (라이브러리 이름이나 GLIBC 판)
mpi_ok() {   # $1 = OpenMPI 폴더 — 4.1.x 인가 · 빠진 라이브러리가 없나 · 랭크 둘이 진짜로 뜨나. 안 되면 까닭을 WHY 에.
  local P=$1 x
  [ -x "$P/bin/mpirun" ] && [ -e "$P/lib/libmpi.so.40" ] || { WHY="폴더가 없다"; return 1; }
  x=$(LD_LIBRARY_PATH=$P/lib ldd "$P/bin/mpirun" "$P/lib/libmpi.so.40" 2>&1 | lost); [ -z "$x" ] || { WHY="빠진 라이브러리 $x"; return 1; }
  x=$(mp "$P" mpirun --version 2>&1 | grep -m1 -oE 'Open MPI\) [0-9.]+'); case "$x" in *" 4.1."*) ;; *) WHY="판이 4.1 이 아니다 (${x:-못 읽음})"; return 1;; esac
  x=$(mp "$P" timeout 60 mpirun --oversubscribe -np 2 sh -c 'echo rank$OMPI_COMM_WORLD_RANK' 2>&1 | grep -E '^rank[01]$' | sort | tr '\n' ' '); [ "$x" = "rank0 rank1 " ] || { WHY="랭크 둘이 안 뜬다"; return 1; }
}
orca_ok() {   # $1 = OpenMPI 폴더 — ORCA 병렬 바이너리가 이 MPI 로 다 풀리나
  local n x; n=$(ls "$OD" | grep -m1 -E '^orca_.*_mpi$') || { WHY="ORCA 폴더에 병렬 바이너리 (*_mpi) 가 없다"; return 1; }
  x=$(LD_LIBRARY_PATH=$1/lib:$OD:$OD/lib ldd "$OD/$n" 2>&1 | lost); [ -z "$x" ] || { WHY="$n 에 빠진 라이브러리 $x"; return 1; }
}
get_mpi() {   # conda-forge 의 OpenMPI 4.1.6 을 홈 안에 (sudo 없음)
  local m=$A/micromamba
  mkdir -p "$A" && curl -fsSL -m 300 "$MM_URL" -o "$m" && echo "$MM_SHA  $m" | sha256sum -c --quiet - && chmod +x "$m" \
    && MAMBA_ROOT_PREFIX=$A/mamba_root "$m" create -y -q -p "$A/openmpi-4.1.6-conda" -c conda-forge --override-channels openmpi=4.1.6 > "$A/openmpi_conda.log" 2>&1
}

echo "CPU ORCA 점검 (분자 계산 · GPU 를 안 쓴다) — ibb 의 CPU 노드 · 잡 하나 · 본 계산은 안 낸다"
echo "== ① 프로그램 · 큐"
for x in sbatch squeue git tar sha256sum ldd curl awk; do command -v "$x" > /dev/null 2>&1 || stop "$x 가 없다 (ibb 로그인 노드에서 붙인다)"; done
"$PYX" -I -c 'import sys; sys.exit(sys.version_info < (3, 8))' 2> /dev/null || stop "python 3.8 이상이 없다 (~/apps/miniforge3/envs/uma/bin/python)"
Q=$(squeue -u "$USER" -h -p cpu -o '%j %T %C') || stop "squeue 조회 실패 — 큐를 못 본다"
printf '%s\n' "$Q" | awk '$1 == "zncheck" { f = 1 } END { exit !f }' && stop "점검 잡 (zncheck) 이 이미 큐에 있다 — 한 번만 낸다"
echo "   이 계정의 CPU 잡: $(printf '%s\n' "$Q" | awk 'NF == 3 { n++; if ($2 == "RUNNING") c += $3 } END { printf "%d 개 · 지금 쓰는 칸 %d (한도 60)", n, c }')"
[ -x "$OD/orca" ] || stop "ORCA 가 없다 (~/apps/orca-6.1.1) — 문서의 한 줄을 통째로 붙인다 (그 줄이 옮긴다)"
case "$HOME" in *,*) stop "홈 폴더 이름에 쉼표가 있다 — Slurm 이 잡에 넘길 변수를 쉼표로 자른다";; esac

echo "== ② 파일 받기"
FR=refs/znfetch/x$$-$RANDOM
git -C "$M" fetch -q origin "+refs/heads/$B:$FR" && REV=$(git -C "$M" rev-parse --verify -q "$FR^{commit}") && git -C "$M" update-ref -d "$FR" || stop "GitHub 에서 $B 를 못 받았다"
W=$HOME/work/zn_ibb/${REV:0:12}; F="$(printf '%s\n' "$PINS" | awk '$2 !~ /SHA256SUMS$/ { print $2 }' | tr '\n' ' ')$SET $CARD db/governance/decisions.json $SRC"
git -C "$M" ls-tree -r "$REV" -- $F | awk '{ print $3 }' | sort -u | git -C "$M" -c fetch.negotiationAlgorithm=noop fetch -q origin --no-tags --no-write-fetch-head --recurse-submodules=no --filter=blob:none --stdin 2> /dev/null      # 한 번에 받아 둔다 (안 되면 아래에서 하나씩 받는다)
mkdir -p "$W" && git -C "$M" archive "$REV" $F | tar -x -C "$W" || stop "파일을 못 풀었다"
echo "   판: $(git -C "$M" --no-pager log -1 --format='%h %s' "$REV" | cut -c1-80)"

echo "== ③ 지문 · 비준"
printf '%s\n' "$PINS" > "$W/ZN_PINS" && ( cd "$W" && sha256sum -c --quiet ZN_PINS && "$PYX" -B tools/zn/zn_orca.py check --approved ) || stop "지문이나 비준이 안 맞는다 — 내지 않았다"

echo "== ④ ORCA 와 MPI 짝"
P=
for c in "$A/openmpi-4.1.6" "$A/openmpi-4.1.6-conda" get; do
  if [ "$c" = get ]; then echo "   MPI 를 새로 받는다 (conda-forge OpenMPI 4.1.6 · 홈 안 · ≈ 60 MB)"; get_mpi || stop "MPI 를 못 받았다 — $(tail -n 2 "$A/openmpi_conda.log" 2> /dev/null | tr '\n' ' ')"; c=$A/openmpi-4.1.6-conda; fi
  if mpi_ok "$c" && orca_ok "$c"; then P=$c; break; fi
  echo "   안 쓴다: ~${c#"$HOME"} — $WHY"
done
[ -n "$P" ] || stop "ORCA 와 맞는 MPI 를 못 찾았다"
echo "   ORCA 6.1.1 폴더 ✓ · MPI = ~${P#"$HOME"} (랭크 둘 시험 ✓)"

echo "== ⑤ 제출 — 작업 열 (칸 스물) · 메모리 40 GB · 한도 두 시간"
mkdir -p "$L" "$HOME/work/runs" || stop "폴더를 못 만들었다"
raw=$(sbatch --parsable -J zncheck --no-requeue "--output=$L/%x_%j.log" --export=REPO="$W",HOME="$HOME",PYX="$PYX",MPI="$P",ORCA="$OD/orca",SRC="$W/$SRC",WANT="$WANT",WORK="$HOME/work/runs/zn_ibb_check_$(date +%m%d_%H%M%S)" "$W/tools/zn/zn_ibb_check.sbatch") || stop "sbatch 가 거절했다 (위 줄)"
j=${raw%%;*}; printf '%s\n' "$j" | grep -qxE '[0-9]+' || stop "sbatch 응답이 이상하다 ('$raw') · 접수됐는지 모른다 — 다시 붙이지 말고 이 화면을 보내 주세요"
echo "✅ 냈다 — 점검 잡 $j. 볼 때:"
echo "watch -n 30 'bash \$HOME${W#"$HOME"}/tools/zn/watch_zn_ibb_check.sh $j'"
