#!/bin/bash
# submit_gbrlx010r2_ibb.sh — DEM 03 2 단계 010 을 멈춘 구조에서 한 번 더 이어 돌리는 잡 (gbrlx010r2 · 3 장) 을 110 뒤에 걸어 둔다.
#   ibb 로그인 노드에서 사용자가 한 번 붙여넣는다 (부르는 줄 = kb/projects/dem_req03_gbrlx010r2_submit_2026_12_23.md).
#   하는 일: 큐 · 한도 확인 → 필요한 파일 다섯만 받기 (~/work/gbrlx010r2_tools — 110 이 쓰는 ~/work/wt_gbsep 는 안 건드린다) → 지문 →
#            gbrlx010r1 폴더에서 새 입력 · 이어받기 자리 만들기 (tools/wad/gb_relax_rerun2.py · r1 폴더는 읽기만) → 제출.
#   시간 한도: 파티션이 주는 최대 (사용자 2026-12-23 'time limit 걸지마'). 앞 잡: 큐에 있는 gbrlx110* 이 끝나면 (성공이든 실패든) 시작한다 — 없으면 바로.
#   다시 붙여넣어도 된다 — 큐에 gbrlx010r2 가 있거나 이미 한 번 돈 폴더가 있으면 내지 않고, 만들어 둔 입력 · 자리는 확인만 하고 그대로 쓴다.
#   못 하는 것: 대기하는 동안 이어받기 자리가 바뀌는 것 · 110 이 끝난 뒤 카드가 언제 비는지 · 결정 비준 (원장 상태를 찍기만 한다).
set -u
B=claude/friendly-meitner-lldvar
DEC=D-2026-12-23-dem-req03-gbrlx010-rerun-r1-amend3-second-continuation
MAIN=$HOME/work/Yonghoon-DEM-DFT; W=$HOME/work/gbrlx010r2_tools; JOBS=$HOME/work/ibb_jobs
R1=$JOBS/gbrlx010r1_433743; IN=$JOBS/input_gbrlx010r2; ST=$JOBS/state_gbrlx010r2; P=$HOME/work/pseudo; PWX=$HOME/apps/qe-7.4.1-gpu/bin/pw.x
R1_SUMS=035ad11242b22c899ec6e319ca334e3b6ede6a2359d1aa3ff492663605aa0835   # gbrlx010r1 을 낼 때 고정한 봉인
PP_SUMS=c307ced30291011baded7efc01075c71e22826de53a006162d604a8d31812f5d
PINS='a2c302fdae8c3c436003d6e0a587763b05f3c9c079e309bc1f8814563b9fd0f3  tools/wad/run_gb_relax_ibb.sbatch
de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53  tools/lib/qe_gpu_runtime.sh
11f58129fe79ba5c5c37b4e0f20732fc18a5b99139ae041161d484d8e403f907  tools/wad/gb_relax_rerun2.py'
say() { printf '%s\n' "$*"; }
stop() { say "⛔ $*"; say "⛔ 멈췄다 — 내지 않았다 (이 화면을 그대로 보내 주세요)"; exit 1; }
secs() {  # Slurm 시간 꼴 → 초 (못 읽으면 빈칸 · 한도 없음 = inf)
  case "$1" in infinite|UNLIMITED) echo inf; return;; esac
  awk -v s="$1" 'BEGIN { d = 0; if (s ~ /^[0-9]+-[0-9]+:[0-9]+:[0-9]+$/) { d = substr(s, 1, index(s, "-") - 1); s = substr(s, index(s, "-") + 1) } else if (s !~ /^[0-9]+:[0-9]+:[0-9]+$/) exit; split(s, t, ":"); print d * 86400 + t[1] * 3600 + t[2] * 60 + t[3] }'
}

say "== ① 큐 · 한도 · 잡에 넘길 환경 (아직 아무것도 안 건드림)"
for x in squeue sinfo sbatch python3 git sha256sum ldd awk; do command -v "$x" >/dev/null 2>&1 || stop "$x 가 없다 (ibb 로그인 노드에서 붙여넣는다)"; done
SQ=$(squeue -u "$USER" -h -o '%i %j %T') || stop "squeue 조회 실패 — 큐를 못 본다"
DEP=""; OTHER=""
while read -r id name st; do
  [ -n "$id" ] || continue
  case "$name" in
    gbrlx010r2*) stop "gbrlx010r2 가 이미 큐에 있다 (잡 $id · $st) — 한 번만 낸다";;
    gbrlx110*) printf '%s\n' "$id" | grep -qxE '[0-9]+' || stop "110 의 잡 번호 꼴을 못 읽는다 ($id)"; DEP="$DEP:$id"; say "  · 110 이 큐에 있다: 잡 $id ($st) — 이 잡이 끝나면 시작하게 건다";;
    gbrlx*|r0p*) OTHER="$OTHER $name($id)";;
  esac
done <<< "$SQ"
[ -z "$OTHER" ] || stop "다른 2 단계 잡이 큐에 있다 —$OTHER"
[ -n "$DEP" ] || say "  · 110 이 큐에 없다 (끝났거나 멈췄다) — 기다리지 않고 자리가 나는 대로 시작한다"
OLD=$(cd "$JOBS" 2>/dev/null && ls -d gbrlx010r2_* 2>/dev/null | head -3 | tr '\n' ' '); [ -z "$OLD" ] || stop "이미 돈 폴더가 있다 ($OLD) — 두 번 돌리지 않는다"
TL=$(sinfo -h -p rtx3090 -o %l | sort -u) || stop "sinfo 조회 실패 — 파티션 시간 한도를 못 본다"
S=$(secs "$TL"); [ -n "$S" ] || stop "파티션 rtx3090 의 시간 한도를 못 읽는다 ('$(printf '%s' "$TL" | tr '\n' ' ')')"
if [ "$S" = inf ]; then LIMIT=UNLIMITED; else [ "$S" -ge 604800 ] || stop "파티션 rtx3090 의 시간 한도 $TL 이 7 일보다 짧다"; LIMIT=$TL; fi
C=""; case "$HOME" in *,*) C="$C HOME";; esac; case "$PATH" in *,*) C="$C PATH";; esac; case "${LD_LIBRARY_PATH:-}" in *,*) C="$C LD_LIBRARY_PATH";; esac
[ -z "$C" ] || stop "잡에 넘길 변수에 쉼표가 있다 ($C ) — Slurm 이 --export 를 쉼표로 자른다"
LDO=$(env -i HOME="$HOME" PATH="$PATH" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" ldd "$PWX" 2>&1) || stop "ldd 가 pw.x 를 못 읽는다 (~/apps/qe-7.4.1-gpu/bin/pw.x)"
NF=$(printf '%s\n' "$LDO" | awk '/not found/ { sub(/^[ \t]+/, ""); n = ($2 == "=>" ? $1 : $0); if (n != "libcuda.so.1") print n }' | tr '\n' ' ')   # libcuda.so.1 = GPU 드라이버 — 로그인 노드에는 없다
[ -z "$NF" ] || stop "잡에 넘길 환경으로는 pw.x 라이브러리를 못 찾는다: $NF"
printf '%s\n' "$LDO" | awk '$1 ~ /^libmpi\.so/ && $2 == "=>" && $3 ~ /^\// { f = 1 } END { exit !f }' || stop "ldd 에 libmpi 가 안 풀린다 — 실행기가 MPI 를 못 정해 시작하지 않는다"
AW=$(sacctmgr -nP show assoc where user="$USER" format=MaxWall,GrpWall 2>/dev/null | grep -oE '[0-9]+(-[0-9]+)?:[0-9:]+' | sort -u | tr '\n' ' '); [ -z "$AW" ] || say "  ⚠ 계정에 시간 한도가 적혀 있다 ($AW) — 파티션 최대로 낸 잡이 큐에서 안 움직이면 이 줄을 보내 주세요"
RSV=$(scontrol show res -o 2>/dev/null | grep -oE '(ReservationName|StartTime|EndTime|Nodes)=[^ ]+' | tr '\n' ' '); [ -z "$RSV" ] || say "  ⚠ 예약이 있다 (긴 잡은 예약 시작 전에 못 들어갈 수 있다): $RSV"
say "  ✓ 내도 되는 큐 · 시간 한도 $LIMIT (파티션 최대) · 잡 환경 · pw.x 라이브러리"

say "== ② 파일 받기 (~/work/gbrlx010r2_tools · 110 이 쓰는 폴더는 안 건드린다)"
[ ! -e "$W" ] || [ -d "$W" ] || stop "~/work/gbrlx010r2_tools 가 폴더가 아니다"
FR=refs/gbfetch/s$$-$RANDOM
git -C "$MAIN" fetch -q origin "+refs/heads/$B:$FR" && REV=$(git -C "$MAIN" rev-parse --verify -q "$FR^{commit}") && git -C "$MAIN" update-ref -d "$FR" || stop "GitHub 에서 $B 를 못 받았다"
( set -o pipefail; mkdir -p "$W" && git -C "$MAIN" archive "$REV" tools/wad/run_gb_relax_ibb.sbatch tools/wad/gb_relax_rerun2.py tools/lib/qe_gpu_runtime.sh tools/electronic/watch_qe_chain_ibb.sh db/governance/decisions.json | tar -x -C "$W" ) || stop "파일을 못 풀었다"
git --no-pager -C "$MAIN" log -1 --format='  판 %h %s' "$REV" | cut -c1-80

say "== ③ 지문 — 실행기 · 런타임 · 이어받기 도구 · r1 봉인 · PP"
( cd "$W" && printf '%s\n' "$PINS" | sha256sum -c --quiet - ) || stop "실행기 · 런타임 · 도구의 sha256 이 다르다 (위 줄)"
[ -d "$R1" ] || stop "r1 폴더 ~/work/ibb_jobs/gbrlx010r1_433743 이 없다"
( cd "$R1" && printf '%s\n' "$R1_SUMS  SHA256SUMS" "$PP_SUMS  PSEUDO_SHA256" | sha256sum -c --quiet - ) || stop "r1 의 봉인 · PP 목록이 낼 때와 다르다 (위 줄)"
( cd "$P" && sha256sum -c --quiet "$R1/PSEUDO_SHA256" ) || stop "~/work/pseudo 의 UPF 가 목록과 다르다 (위 줄)"
say "  ✓ 다 맞다"

say "== ④ 새 입력 · 이어받기 자리 (r1 은 읽기만)"
OUT=$(python3 "$W/tools/wad/gb_relax_rerun2.py" prepare --r1 "$R1" --input "$IN" --state "$ST" --expect-sums "$R1_SUMS" --expect-pp "$PP_SUMS" 2>&1); RC=$?
printf '%s\n' "$OUT" | grep -v '^SUMS_SHA256='
[ "$RC" = 0 ] || stop "이어받기를 못 만들었다 (위 줄)"
SUMS=$(printf '%s\n' "$OUT" | sed -n 's/^SUMS_SHA256=//p')
printf '%s\n' "$SUMS" | grep -qxE '[0-9a-f]{64}' && ( cd "$IN" && printf '%s\n' "$SUMS  SHA256SUMS" "$PP_SUMS  PSEUDO_SHA256" | sha256sum -c --quiet - && sha256sum -c --quiet SHA256SUMS ) || stop "새 입력의 봉인이 안 맞는다"
grep -qE '^NGPU=3 PER_CARD_GB=16\.94 ' "$IN/R0.txt" && grep -qx 'LIMIT_GB=23' "$IN/R0.txt" || stop "R0.txt 에 3 장 16.94 GB · 문턱 23 GB 줄이 없다"
LED=$(python3 - "$W/db/governance/decisions.json" "$DEC" <<'PY' 2>/dev/null
import io, json, sys
d = [x for x in json.load(io.open(sys.argv[1], encoding="utf-8"))["decisions"] if x.get("id") == sys.argv[2]]
print(d[0].get("decision_state", "?") if len(d) == 1 else "?")
PY
)
say "  · 결정 원장의 이 건: ${LED:-?} (proposed = 제안으로만 적혀 있다)"

say "== ⑤ 제출 — gbrlx010r2 · 3 장 · CPU 12 · 시간 $LIMIT${DEP:+ · 110 이 끝난 뒤}"
J_RAW=$(sbatch --parsable ${ACCT:+-A "$ACCT"} -J gbrlx010r2 ${DEP:+"--dependency=afterany$DEP"} --no-requeue "--output=$JOBS/%x_%j.log" --gres=gpu:rtx3090:3 -c 12 -t "$LIMIT" --export=NGPU=3,SRC="$IN",REPO="$W",EXPECTED_SUMS_SHA256="$SUMS",EXPECTED_PP_SUMS_SHA256="$PP_SUMS",HOME="$HOME",PATH="$PATH",LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" "$W/tools/wad/run_gb_relax_ibb.sbatch") || stop "sbatch 가 거절했다 (위 줄)"
J=${J_RAW%%;*}
printf '%s\n' "$J" | grep -qxE '[0-9]+' || { say "⛔ sbatch 응답이 이상하다 ('$J_RAW') — 접수됐는지 모른다. 다시 붙여넣지 말고 이 화면을 보내 주세요"; exit 11; }
sleep "${SQ_WAIT:-3}"
NOW=$(squeue -h -j "$J" -o '%T · 까닭 %r · 시간 한도 %l' 2>/dev/null)
say "  잡 $J · ${NOW:-큐 상태는 아직 안 보인다}"
case "$NOW" in *Limit*\ ·\ 시간*|*Never*|*Invalid*) say "  ⚠ 이 까닭이면 저절로 시작하지 않을 수 있다 — 이 화면을 보내 주세요";; esac
say "✅ 걸어 뒀다 (gbrlx010r2 = 잡 $J). 볼 때:"
say "watch -n 30 'squeue -u \"\$USER\"; KIND=\"입계 이완\" VERDICT=gates bash \$HOME/work/gbrlx010r2_tools/tools/electronic/watch_qe_chain_ibb.sh $J'"
