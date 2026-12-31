#!/usr/bin/env bash
# zn3_ibb.sh [start|stop|upload] — Zn 배터리 3 단계부터의 묶음 (분자 계산 ORCA) 을 학교 클러스터 (ibb) 의 CPU 에서 돌린다. 로그인 노드에서 부른다.
#   start (안 적으면 이것)  아래 표의 잡을 낸다 (한 번에 둘 · 칸 스물씩 = 40 · DEM 몫 20 을 남긴다) — 꺼지거나 시간 한도에 걸린 뒤 이어 돌릴 때도 같은 줄이다 (끝난 계산은 다시 안 돈다 · 큐에 있는 잡은 또 안 낸다)
#   stop                    표의 잡만 거둔다 (뒤엣것부터 — 앞을 먼저 거두면 기다리던 것이 시작한다) — 돌던 계산 하나씩만 버려진다
#   upload                  끝났거나 멈춘 잡의 결과를 저장소의 새 폴더로 올린다 (잡마다 GitHub 아이디 · 토큰을 묻는다 · 계산 노드의 이름도 가린다)
#   붙이는 줄 = kb/projects/zn_step3_ibb_line_2026_12_29.md. 종 하나는 한 잡에서 끝까지 돈다 — 표에 있는 줄은 낸 뒤에 바꾸지 않는다 (줄을 더하기만 한다).
#   바꿀 수 있는 것 (환경 변수): RETRY=1 — 기계 탓으로 멈춘 계산을 한 번 더 · TL=5-00:00:00 — 잡의 시간 한도 (기본 7 일).
# 순서: ① 프로그램 · 큐 → ② 필요한 파일만 받기 (~/work/zn_ibb/<판>) → ③ 지문 · 세트 · 비준 → ④ MPI → ⑤ 제출.
# ⛔ 못 하는 것: ORCA 와 MPI 를 깔지 않는다 (12-24 의 점검 줄이 했다) · 자리가 언제 나는지는 Slurm 이 정한다 · 같은 종이 다른 기계에서도 도는지 모른다 (kgy 는 이 두 종에 닿기 전에 세운다) · 결과를 판정하지 않는다.
set +H; set -o pipefail; export GIT_TERMINAL_PROMPT=0 PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
B=claude/friendly-meitner-lldvar; M=$HOME/work/Yonghoon-DEM-DFT; A=$HOME/apps; L=$HOME/work/ibb_jobs; PYX=$A/miniforge3/envs/uma/bin/python
O=$A/orca-6.1.1/orca; P=$A/openmpi-4.1.6-conda; CARD=db/properties/zn_binder_cluster_estimand_2026_12_23.json
R=$HOME/work/runs/zn3_ibb_2026_12_29
# 잡 | 세트 | 종 | 줄 (같은 줄의 잡은 하나씩 차례로 — 한 번에 도는 잡이 둘을 넘지 않는다) | 그 단계의 도구
T="a|db/inputs/zn_step3a_2026_12_28|cell_w5|1|zn_bind
b|db/inputs/zn_step3a_2026_12_28|cell|2|zn_bind
c|db/inputs/zn_step2f_2026_12_29|i3_paa3rr_m|2|zn_again
d|db/inputs/zn_step2f_2026_12_29|i3_paa3rr_h|1|zn_again
e|db/inputs/zn_step2f_2026_12_29|i3_paa2r_m|2|zn_again
f|db/inputs/zn_step2f_2026_12_29|i3_paa2r_h|1|zn_again"
PINS="552d9f23a1632d5c2bc38e2565c43219b5c1ac7912d2dc1ba1f1bc5ba7d0122b  tools/zn/zn_funnel.py
cbaf6c5f1b7b538b29d5d49a058ef720729db2a61cf022ba559f2aecb6d76d2a  tools/zn/zn_bind.py
3d80cd0f1490c7abc24bb33f8c3a39e53fc61570e9fb17dfc3a9d73b31f13728  tools/zn/zn_again.py
f08616813e9d3574ae8b4cc882d6f9e00592ae1585b11cef961bbb1af27d9cdf  tools/zn/zn_strip.py
9cc0104f790ee95e5e3b19158e2e7d19b59a07e40c505b25e2ef4b7a326bae93  tools/zn/zn_search.py
faf1a3cc4abce81c70e8bb8d20b3a01b156a513bc7fa3bfd6fac7af0f4bd1ea5  tools/zn/zn_orca.py
7092669d51dfb40e9ed2dea5827db31566a58139766fe5a42bcfcddfce8ddbfe  tools/zn/zn_starts.py
27e222ca6e248356fadf4d22754fb691b1074677ebeb5026aae63bb86799ffea  tools/zn/zn_seed.py
ea8b39c66e3f0baffaa49e6d59d79fdad92f4d4daab5cd2c832854896e6a17df  tools/zn/zn_collect.py
49947b780f6eb217a9a69f466138695f6046afd91ec6b5fc107f31b5788d2dd6  tools/zn/zn_slurm.py
458d188dcbb34bf55c089578aff47813600460df5966ece6a0fc0fa26f2c7865  tools/zn/zn2_ibb.py
e309153e7bd05ea4b5f3e2bf5b6aa63e61b03541420643c9e5b892ae7e040f74  tools/zn/zn3_ibb.py
a9a1505da80bbb192e57d50a2e5a65afad9207287b5a85e6828d67be6e105e3d  tools/zn/zn3_ibb.sbatch
cdcb4b76ac862e294d7c05ff17d042caa2f1a35c88c8ee7f78a37467363c99b1  tools/sdcp/orca_mpi_env.sh
c95f38253d808df46837b4ca4003e024983df3bfe56ccb01236e3fb686b1113a  db/inputs/zn_step3a_2026_12_28/SHA256SUMS
eaefcb26b6283a6fbe456bbe3cd87b108b842f189bc99f32bb505a45c7302f89  db/inputs/zn_step2f_2026_12_29/SHA256SUMS"
for v in $(compgen -e | grep -E '^(OMPI|PMIX|PRTE|OPAL)_'); do unset "$v"; done      # 이 기계의 다른 MPI 설정이 섞이지 않게 (이 스크립트 안에서만)

stop() { echo "⛔ $1"; exit 1; }          # 붙이는 줄이 이어서 '화면을 그대로 보내 주세요' 를 찍는다
short() { echo "${1/#$HOME/\~}"; }
lost() { grep 'not found' | sed -E 's/^[[:space:]]+//; s/ =>.*//' | sort -u | head -3 | tr '\n' ' '; }
queue() { Q=$(squeue -u "$USER" -h -p cpu -o '%j %i %T %C') || stop "squeue 조회 실패 — 큐를 못 본다"; }
inq() { printf '%s\n' "$Q" | awk -v n="zn3_$1" '$1 == n { print $2, $3; exit }'; }      # 큐에 있는 우리 잡 → 번호 상태
col() { printf '%s\n' "$T" | awk -F'|' -v x="$1" -v c="$2" '$1 == x { print $c }'; }
ALL=$(printf '%s\n' "$T" | cut -d'|' -f1); SETS=$(printf '%s\n' "$T" | cut -d'|' -f2 | sort -u)
what=${1:-start}
case "$what" in start|stop|upload) ;; *) stop "할 일은 start · stop · upload 가운데 하나다";; esac
for x in sbatch squeue scancel sinfo git tar sha256sum ldd awk; do command -v "$x" > /dev/null 2>&1 || stop "$x 가 없다 (ibb 로그인 노드에서 붙인다)"; done
"$PYX" -I -c 'import sys; sys.exit(sys.version_info < (3, 8))' 2> /dev/null || stop "python 3.8 이상이 없다 ($(short "$PYX"))"

if [ "$what" = stop ]; then
  queue; for x in $(printf '%s\n' $ALL | tac); do read -r j st <<< "$(inq $x)"; if [ -n "$j" ]; then scancel "$j" && echo "   zn3_$x (잡 $j · $st) 를 거뒀다"; else echo "   zn3_$x 는 큐에 없다"; fi; done
  for i in $(seq 30); do queue; y=; for x in $ALL; do y=$y$(inq $x); done; [ -z "$y" ] && { echo "✅ 멈췄다 — 끝난 계산은 그대로 있다 (이어 돌릴 때는 제출한 줄을 다시 붙인다)"; exit 0; }; sleep 2; done; stop "1 분이 지나도 큐에 남아 있다"
fi
if [ "$what" = upload ]; then
  W=$(cat "$R/TOOLS" 2> /dev/null) && ( cd "$W" && sha256sum -c --quiet ZN_PINS ) || stop "올릴 폴더나 도구가 없다 ($(short "$R"))"
  queue; n=0; for x in $ALL; do read -r j st <<< "$(inq $x)"
    if [ -n "$j" ]; then echo "── zn3_$x: 아직 큐에 있다 (잡 $j · $st) — 끝난 뒤에 올린다"; continue; fi
    [ -d "$R/$x" ] || { echo "── zn3_$x: 결과 폴더가 없다"; continue; }
    echo "── zn3_$x 를 올린다"; "$PYX" -I -X utf8 -B "$W/tools/zn/zn3_ibb.py" collect --work "$R/$x" --repo "$M" --dest "db/raw/$(basename "$(col $x 2)")" --label "ibb$x" || stop "zn3_$x 를 못 올렸다 — 바로 위 줄이 까닭이다"; n=$((n + 1))
  done; [ $n -gt 0 ] || stop "올릴 것이 없다"; exit 0
fi

echo "CPU ORCA (분자 계산 · GPU 를 안 쓴다) — ibb · Zn 배터리 (셀룰로스 둘 · I₃⁻ 넷) · 한 번에 잡 둘 (칸 스물씩) · 다른 잡은 건드리지 않는다"
echo "== ① 프로그램 · 큐"
case "$HOME" in *,*) stop "홈 폴더 이름에 쉼표가 있다 — Slurm 이 잡에 넘길 변수를 쉼표로 자른다";; esac
[ -x "$O" ] && [ -x "$P/bin/mpirun" ] || stop "ORCA 나 MPI 가 없다 ($(short "$A")) — 12-24 의 점검 줄 (kb/projects/zn_step2_ibb_check_2026_12_24.md) 이 먼저다"
queue; echo "   이 계정의 CPU 잡: $(printf '%s\n' "$Q" | awk 'NF == 4 { n++; if ($3 == "RUNNING") c += $4 } END { printf "%d 개 · 지금 쓰는 칸 %d (한도 60)", n, c }')"
N=; for x in $ALL; do read -r j st <<< "$(inq $x)"
  if [ -n "$j" ]; then echo "   zn3_$x: 이미 큐에 있다 (잡 $j · $st) — 또 내지 않는다"
  elif [ -e "$R/$x/END.txt" ]; then echo "   zn3_$x: 맡은 종이 다 끝나 있다 — 올리는 줄을 붙인다"
  else N="$N $x"; fi; done
[ -n "$N" ] || { echo "✅ 새로 낼 잡이 없다"; exit 0; }

echo "== ② 파일 받기"
FR=refs/znfetch/x$$-$RANDOM
git -C "$M" fetch -q origin "+refs/heads/$B:$FR" && REV=$(git -C "$M" rev-parse --verify -q "$FR^{commit}") && git -C "$M" update-ref -d "$FR" || stop "GitHub 에서 $B 를 못 받았다"
W=$HOME/work/zn_ibb/${REV:0:12}; F="$(printf '%s\n' "$PINS" | awk '$2 !~ /SHA256SUMS$/ { print $2 }' | tr '\n' ' ')$(echo $SETS) $CARD db/governance/decisions.json"
git -C "$M" ls-tree -r "$REV" -- $F | awk '{ print $3 }' | sort -u | git -C "$M" -c fetch.negotiationAlgorithm=noop fetch -q origin --no-tags --no-write-fetch-head --recurse-submodules=no --filter=blob:none --stdin 2> /dev/null      # 한 번에 받아 둔다 (안 되면 아래에서 하나씩 받는다)
mkdir -p "$W" && git -C "$M" archive "$REV" $F | tar -x -C "$W" || stop "파일을 못 풀었다"
echo "   판: $(git -C "$M" --no-pager log -1 --format='%h · %ci' "$REV")"

echo "== ③ 지문 · 세트 · 비준"
printf '%s\n' "$PINS" > "$W/ZN_PINS" && ( cd "$W" && sha256sum -c --quiet ZN_PINS && for x in $(printf '%s\n' "$T" | awk -F'|' '!s[$2]++ { print $1 }'); do "$PYX" -B "tools/zn/$(col $x 5).py" check "$(col $x 2)" --approved || exit 1; done ) || stop "지문이나 비준이 안 맞는다 — 내지 않았다"

echo "== ④ MPI — ~${P#"$HOME"}"
x=$(LD_LIBRARY_PATH=$P/lib:${O%/*}:${O%/*}/lib ldd "$P/bin/mpirun" "$(ls "${O%/*}"/orca_*_mpi | head -1)" 2>&1 | lost); [ -z "$x" ] || stop "빠진 라이브러리: $x"
x=$(OPAL_PREFIX=$P PATH=$P/bin:$PATH LD_LIBRARY_PATH=$P/lib OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,vader OMPI_MCA_hwloc_base_binding_policy=none timeout 60 mpirun --oversubscribe -np 2 sh -c 'echo rank$OMPI_COMM_WORLD_RANK' 2>&1 | grep -E '^rank[01]$' | sort | tr '\n' ' ')
[ "$x" = "rank0 rank1 " ] || stop "랭크 둘이 안 뜬다"; echo "   랭크 둘 시험 ✓"

echo "== ⑤ 제출 — 잡마다 작업 열 (칸 스물) · 메모리 64 GB · 한도 ${TL:-7-00:00:00}"
mkdir -p "$L" "$R" && touch "$R/JOBS" && echo "$W" > "$R/TOOLS" && cat > "$R/watch.sh" <<W2 || stop "실행 폴더를 못 만들었다"
export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
exec "$PYX" "$W/tools/zn/zn3_ibb.py" status --root "$R" --width "\${COLUMNS:-150}"
W2
for x in $N; do
  d=; for y in $ALL; do [ "$(col $y 4)" = "$(col $x 4)" ] && read -r j st <<< "$(inq $y)" && [ -n "$j" ] && d=$d:$j; done      # 같은 줄의 잡이 큐에 있으면 그것이 끝난 뒤에
  d=$d$(printf '%s\n' "$Q" | awk -v l="$(col $x 4)" '$1 ~ /^sib_/ && (index("abefij", substr($1, 5)) ? 1 : index("cdghkl", substr($1, 5)) ? 2 : l) == l { printf ":%s", $2 }')      # 같은 줄에 소듐의 잡 (a b e f i j = 1 · c d g h k l = 2 · 모르는 이름은 어느 줄이든) 이 있으면 그것까지 — 두 묶음을 합쳐 마흔 칸을 넘지 않게
  raw=$(sbatch --parsable -J zn3_$x --no-requeue ${d:+--dependency=afterany$d} -t "${TL:-7-00:00:00}" "--output=$L/%x_%j.log" --export=REPO="$W",HOME="$HOME",PYX="$PYX",MPI="$P",ORCA="$O",SET="$(col $x 2)",TOOL="$(col $x 5)",WORK="$R/$x",SPECIES="$(col $x 3 | tr ' ' :)",RETRY="${RETRY:-0}" "$W/tools/zn/zn3_ibb.sbatch") || stop "sbatch 가 거절했다 (위 줄)"
  j=${raw%%;*}; printf '%s\n' "$j" | grep -qxE '[0-9]+' || stop "sbatch 응답이 이상하다 ('$raw') · 접수됐는지 모른다 — 다시 붙이지 말고 이 화면을 보내 주세요"
  { grep -v "^$x " "$R/JOBS"; echo "$x $j $(col $x 2) $(col $x 5)"; } > "$R/JOBS.new"; mv "$R/JOBS.new" "$R/JOBS"; Q="$Q
zn3_$x $j PENDING 20"; echo "   zn3_$x = 잡 $j · 종 $(col $x 3)${d:+ · 앞 잡 ${d#:} 이 끝난 뒤}"
done
sleep 5; for x in $N; do y=$(squeue -h -n zn3_$x -u "$USER" -o '%T %r' | head -1); case "$y" in RUNNING*) z="돌기 시작했다";; PENDING*) z="기다리는 중 (${y#PENDING }) — 자리가 나면 저절로 시작한다";; "") z="큐에 없다 (벌써 끝났거나 꺼졌다 — 아래 화면으로 본다)";; *) z=$y;; esac; echo "   zn3_$x: $z"
  case "$y" in *TimeLimit*|*WallDuration*) echo "   ⚠ 시간 한도에 걸려 시작하지 않는다 — 이 화면을 보내 주세요 (한도를 줄여 다시 낸다)";; esac; done
echo "✅ 냈다. 볼 때:"; echo "watch -n 30 'bash \$HOME${R#"$HOME"}/watch.sh'"
