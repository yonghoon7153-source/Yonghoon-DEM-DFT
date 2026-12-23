#!/bin/bash
# submit_gbstress_ibb.sh — DEM 03 의 마지막 관문 R4 (남은 응력) 계산 셋을 한 번에 건다: gbstr110 (네 장) · gbstr111 · gbstr010 (세 장씩 · SCF 한 번씩).
#   ibb 로그인 노드에서 사용자가 한 번 붙여넣는다 (부르는 줄 = kb/projects/dem_req03_stress_jobs_2026_12_23.md).
#   하는 일: 큐 · 한도 확인 → 필요한 파일만 받기 (~/work/gbstress_tools — 다른 잡이 쓰는 폴더는 안 건드린다) → 지문 → 제출 셋 → 010r2 를 그 뒤로.
#   110 (잡 436457) 이 아직 돌면 그 뒤에 걸고 (네 장을 쓰고 있어 같이 못 돈다), 끝났으면 바로 낸다.
#   gbstr110 의 입력은 110 이 끝나야 만들 수 있어 잡이 시작할 때 스스로 만든다 (run_gb_stress_after_ibb.sbatch) · 111 · 010 은 봉인된 입력 그대로.
#   010r2 (잡 436627) 는 며칠 도는 잡이라 이 셋 (다 해서 서너 시간) 뒤로 옮긴다 — 결정이 active 일 때만.
#   시간 한도: 파티션이 주는 최대 (사용자 2026-12-23 'time limit 걸지마').
#   다시 붙여넣어도 된다 — 큐에 gbstr* 가 있거나 이미 돈 폴더가 있으면 내지 않는다.
#   못 하는 것: 자리가 언제 나는지는 Slurm 이 정한다 · 판독 (gb_rigid_separation.py read --relax --stress_dir).
set -u
B=claude/friendly-meitner-lldvar
DEC=D-2026-12-23-dem-req03-stress-before-010r2
J110=436457; JR2=436627
MAIN=$HOME/work/Yonghoon-DEM-DFT; W=$HOME/work/gbstress_tools; JOBS=$HOME/work/ibb_jobs; P=$HOME/work/pseudo; PWX=$HOME/apps/qe-7.4.1-gpu/bin/pw.x
PYX=$HOME/apps/miniforge3/envs/uma/bin/python
I=db/inputs/dem_req03_gb_stress_2026_12_23
PP=c307ced30291011baded7efc01075c71e22826de53a006162d604a8d31812f5d
S111=e9fca626d8c058ef042c412e0872b354bdd63d807081a09c68b269c5f41a7f05; S010=50793b0043ae6fcbcc5c43132530888ec0841a4d3970c69a88459b70a84bbf97
PINS="a2c302fdae8c3c436003d6e0a587763b05f3c9c079e309bc1f8814563b9fd0f3  tools/wad/run_gb_relax_ibb.sbatch
ebc0d856395172cdf0876be917e8036619dca43e49aa8c9faa038a98c826fa74  tools/wad/run_gb_stress_after_ibb.sbatch
da43eba31b94b591346f691f9ed23bc1d9fc44697650f363d9c7a8abb2cee1a0  tools/wad/gb_rigid_separation.py
de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53  tools/lib/qe_gpu_runtime.sh
$S111  $I/111_0.45/SHA256SUMS
$PP  $I/111_0.45/PSEUDO_SHA256
$S010  $I/010_0.25/SHA256SUMS
$PP  $I/010_0.25/PSEUDO_SHA256"
say() { printf '%s\n' "$*"; }
SENT=""
stop() {
  say "⛔ $*"
  if [ -z "$SENT" ]; then say "⛔ 멈췄다 — 내지 않았다 (이 화면을 그대로 보내 주세요)"; exit 1; fi
  say "⛔ 멈췄다 — 이미 낸 잡이 있다:$SENT · 다시 붙여넣지 말고 이 화면을 보내 주세요"; exit 12
}

say "== ① 큐 · 한도 · 잡에 넘길 환경 (아직 아무것도 안 건드림)"
for x in squeue sinfo sbatch scontrol python3 git sha256sum ldd awk; do command -v "$x" >/dev/null 2>&1 || stop "$x 가 없다 (ibb 로그인 노드에서 붙여넣는다)"; done
SQ=$(squeue -u "$USER" -h -o '%i %P %T %j') || stop "squeue 조회 실패 — 큐를 못 본다"
RUNS=""; WAITS=""; ST110=""; STR2=""
while read -r id part st name; do
  [ -n "$id" ] || continue
  case "$name" in gbstr*) stop "$name 이 이미 큐에 있다 (잡 $id · $st) — 한 번만 낸다";; esac
  [ "$id" = "$J110" ] && ST110=$st
  [ "$id" = "$JR2" ] && STR2=$st
  [ "$part" = rtx3090 ] || continue
  case "$st" in PENDING) WAITS="$WAITS $name($id)"; continue;; COMPLETING) continue;; esac
  RUNS="$RUNS $name($id)"
done <<< "$SQ"
say "  · 지금 도는 GPU 잡:${RUNS:- 없음}"
[ -z "$WAITS" ] || say "  · 기다리는 GPU 잡:$WAITS"
OLD=$(cd "$JOBS" 2>/dev/null && ls -d gbstr* 2>/dev/null | head -3 | tr '\n' ' '); [ -z "$OLD" ] || stop "이미 돈 폴더가 있다 ($OLD) — 두 번 돌리지 않는다"
[ -d "$JOBS/gbrlx110_$J110" ] || stop "110 의 잡 폴더 (~/work/ibb_jobs/gbrlx110_$J110) 가 없다"
if [ -n "$ST110" ]; then DEP=afterany:$J110; say "  · 110 (잡 $J110 · $ST110) 뒤에 건다"
else DEP=""; [ -s "$JOBS/gbrlx110_$J110/done.txt" ] || stop "110 이 큐에 없는데 끝난 기록 (done.txt) 도 없다 — 어떻게 끝났는지 먼저 본다"; say "  · 110 은 끝났다 — 앞 잡 없이 낸다"; fi
case "$STR2" in
  PENDING) say "  · 010r2 (잡 $JR2) 는 아직 기다린다 — 이 셋 뒤로 옮긴다";;
  "") say "  · 010r2 (잡 $JR2) 는 큐에 없다 — 옮길 것이 없다";;
  *) stop "010r2 (잡 $JR2) 가 이미 $STR2 다 — 차례를 다시 정해야 한다";;
esac
TL=$(sinfo -h -p rtx3090 -o %l | sort -u) || stop "sinfo 조회 실패 — 파티션 시간 한도를 못 본다"
LIMIT=7-00:00:00; MEM=64G      # 우리 계정은 잡 하나가 7 일까지다 (더 길게 내면 AssocMaxWallDurationPerJobLimit 로 시작하지 않는다) · 메모리를 안 적으면 노드 전체를 잡는다 (같은 크기 잡들의 실측 최대 15.4 GB)
case "$TL" in infinite|UNLIMITED) ;; *) printf '%s\n' "$TL" | tr '\n' '|' | grep -qxE '[0-9]+-[0-9]+:[0-9]+:[0-9]+\|' || stop "파티션 rtx3090 의 시간 한도를 못 읽거나 하루보다 짧다 ('$(printf '%s' "$TL" | tr '\n' ' ')')"; [ "${TL%%-*}" -ge 7 ] || LIMIT=$TL;; esac
C=""; case "$HOME" in *,*) C="$C HOME";; esac; case "$PATH" in *,*) C="$C PATH";; esac; case "${LD_LIBRARY_PATH:-}" in *,*) C="$C LD_LIBRARY_PATH";; esac
[ -z "$C" ] || stop "잡에 넘길 변수에 쉼표가 있다 ($C ) — Slurm 이 --export 를 쉼표로 자른다"
LDO=$(env -i HOME="$HOME" PATH="$PATH" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" ldd "$PWX" 2>&1) || stop "ldd 가 pw.x 를 못 읽는다 (~/apps/qe-7.4.1-gpu/bin/pw.x)"
NF=$(printf '%s\n' "$LDO" | awk '/not found/ { sub(/^[ \t]+/, ""); n = ($2 == "=>" ? $1 : $0); if (n != "libcuda.so.1") print n }' | tr '\n' ' ')   # libcuda.so.1 = GPU 드라이버 — 로그인 노드에는 없다
[ -z "$NF" ] || stop "잡에 넘길 환경으로는 pw.x 라이브러리를 못 찾는다: $NF"
printf '%s\n' "$LDO" | awk '$1 ~ /^libmpi\.so/ && $2 == "=>" && $3 ~ /^\// { f = 1 } END { exit !f }' || stop "ldd 에 libmpi 가 안 풀린다 — 실행기가 MPI 를 못 정해 시작하지 않는다"
"$PYX" -I -c 'import sys; sys.exit(sys.version_info < (3, 8))' 2>/dev/null || stop "110 몫의 입력을 만들 python (3.8 이상 · ~/apps/miniforge3/envs/uma/bin/python) 이 없다"
RSV=$(scontrol show res -o 2>/dev/null | grep -oE '(ReservationName|StartTime|EndTime|Nodes)=[^ ]+' | tr '\n' ' '); [ -z "$RSV" ] || say "  ⚠ 예약이 있다 (긴 한도로 낸 잡은 예약 시작 전에 못 들어갈 수 있다): $RSV"
say "  ✓ 내도 되는 큐 · 시간 한도 $LIMIT (잡 하나의 최대) · 메모리 $MEM · 잡 환경 · pw.x 라이브러리 · python"

say "== ② 파일 받기 (~/work/gbstress_tools · 다른 잡이 쓰는 폴더는 안 건드린다)"
[ ! -e "$W" ] || [ -d "$W" ] || stop "~/work/gbstress_tools 가 폴더가 아니다"
FR=refs/gbfetch/x$$-$RANDOM
git -C "$MAIN" fetch -q origin "+refs/heads/$B:$FR" && REV=$(git -C "$MAIN" rev-parse --verify -q "$FR^{commit}") && git -C "$MAIN" update-ref -d "$FR" || stop "GitHub 에서 $B 를 못 받았다"
( set -o pipefail; mkdir -p "$W" && git -C "$MAIN" archive "$REV" tools/wad/run_gb_relax_ibb.sbatch tools/wad/run_gb_stress_after_ibb.sbatch tools/wad/gb_rigid_separation.py tools/lib/qe_gpu_runtime.sh tools/electronic/watch_qe_chain_ibb.sh "$I/111_0.45" "$I/010_0.25" db/governance/decisions.json | tar -x -C "$W" ) || stop "파일을 못 풀었다"
git --no-pager -C "$MAIN" log -1 --format='  판 %h %s' "$REV" | cut -c1-80

say "== ③ 지문 — 실행기 · 도구 · 런타임 · 입력 · PP · 결정"
( cd "$W" && printf '%s\n' "$PINS" | sha256sum -c --quiet - ) || stop "실행기 · 도구 · 입력 봉인의 sha256 이 다르다 (위 줄)"
for k in 111_0.45 010_0.25; do
  ( cd "$W/$I/$k" && sha256sum -c --quiet SHA256SUMS ) || stop "입력 $k 이 봉인과 다르다 (위 줄)"
  n=$(cd "$W/$I/$k" && ls [0-9][0-9]_*.in | tr '\n' ' '); [ "$n" = "01_stress_scf.in " ] || stop "입력 폴더 $k 에 다른 단계가 섞여 있다 ($n)"
done
( cd "$P" && sha256sum -c --quiet "$W/$I/111_0.45/PSEUDO_SHA256" ) || stop "~/work/pseudo 의 UPF 가 목록과 다르다 (위 줄)"
LED=$(python3 - "$W/db/governance/decisions.json" "$DEC" <<'PY' 2>/dev/null
import io, json, sys
d = [x for x in json.load(io.open(sys.argv[1], encoding="utf-8"))["decisions"] if x.get("id") == sys.argv[2]]
print(d[0].get("decision_state", "?") if len(d) == 1 else "?")
PY
)
[ "$LED" = active ] || stop "결정 원장에서 이 계산이 active 가 아니다 (${LED:-?}) — 대조 계산 통과와 차례 승인 뒤에 낸다"
say "  ✓ 다 맞다 · 결정 active"

say "== ④ 제출 — 앞 잡 ${DEP:-없음} · 시간 $LIMIT · 메모리 $MEM"
ENV=REPO="$W",HOME="$HOME",PATH="$PATH",LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}",EXPECTED_PP_SUMS_SHA256=$PP
IDS=""
sub() {  # $1 = 잡 이름 · $2 = 장 수 · $3 = 잡마다 다른 변수 · $4 = 스크립트
  local raw j
  raw=$(sbatch --parsable ${ACCT:+-A "$ACCT"} -J "$1" --no-requeue "--output=$JOBS/%x_%j.log" --gres=gpu:rtx3090:"$2" -c $((4 * $2)) --mem="$MEM" -t "$LIMIT" ${DEP:+--dependency="$DEP"} --export=NGPU="$2","$3","$ENV" "$W/tools/wad/$4") || stop "$1 — sbatch 가 거절했다 (위 줄)"
  j=${raw%%;*}
  printf '%s\n' "$j" | grep -qxE '[0-9]+' || { SENT="$SENT $1(?)"; stop "$1 — sbatch 응답이 이상하다 ('$raw') · 접수됐는지 모른다"; }
  SENT="$SENT $1($j)"; IDS="$IDS:$j"; say "  $1 = 잡 $j ($2 장)"
}
sub gbstr110 4 "FROM=$JOBS/gbrlx110_$J110,KEY=110_0.47,PYX=$PYX" run_gb_stress_after_ibb.sbatch
sub gbstr111 3 "SRC=$W/$I/111_0.45,EXPECTED_SUMS_SHA256=$S111" run_gb_relax_ibb.sbatch
sub gbstr010 3 "SRC=$W/$I/010_0.25,EXPECTED_SUMS_SHA256=$S010" run_gb_relax_ibb.sbatch

say "== ⑤ 차례 — 010r2 를 이 셋 뒤로"
if [ "$STR2" = PENDING ]; then
  scontrol update JobId="$JR2" Dependency="${DEP:-afterany}$IDS" || stop "010r2 의 차례를 못 바꿨다 (위 줄) — 그대로면 010r2 가 먼저 시작할 수 있다"
  NOW=$(squeue -h -j "$JR2" -o '%T %E' 2>/dev/null); ok=1
  for x in ${IDS//:/ }; do case "$NOW" in *"$x"*) ;; *) ok=0;; esac; done
  [ "$ok" = 1 ] || stop "010r2 의 앞 잡에 이 셋이 안 보인다 ('$NOW') — 그대로면 010r2 가 먼저 시작할 수 있다"
  say "  010r2 (잡 $JR2) 는 이제$SENT 다음이다"
else say "  옮길 010r2 가 없다"; fi
sleep "${SQ_WAIT:-3}"
squeue -u "$USER" 2>/dev/null
say "✅ 냈다 —$SENT. 볼 때 (잡 번호만 바꾸면 셋 다 본다):"
F=${IDS#:}; say "watch -n 30 'squeue -u \"\$USER\"; KIND=\"R4 응력\" VERDICT=none bash \$HOME/work/gbstress_tools/tools/electronic/watch_qe_chain_ibb.sh ${F%%:*}'"
