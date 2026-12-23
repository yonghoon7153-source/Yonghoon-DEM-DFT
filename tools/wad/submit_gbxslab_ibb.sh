#!/bin/bash
# submit_gbxslab_ibb.sh — DEM 03 대조 계산 gbxslab (RTX 3090 한 장): Xie 2024 의 떼어 낸 판 둘 (111 · 010) 을 저자 구조 그대로 우리 설정으로 SCF 한 번씩.
#   ibb 로그인 노드에서 사용자가 한 번 붙여넣는다 (부르는 줄 = kb/projects/dem_req03_xie_slab_control_2026_12_23.md).
#   하는 일: 큐 · 한도 확인 → 필요한 파일만 받기 (~/work/gbxslab_tools — 다른 잡이 쓰는 폴더는 안 건드린다) → 지문 → 제출.
#   앞 잡: 지금 GPU 파티션에서 도는 이 계정의 잡 (DEM · 110) 가운데 **먼저 끝나는 것** 뒤에 저절로 시작한다 (--dependency=afterany:A?afterany:B ·
#     사용자 2026-12-23 '지금 dem에서 쓰고 있어서 dependency로 걸어둬봐'). 도는 잡이 없으면 바로 시작한다.
#   시간 한도: 파티션이 주는 최대 (사용자 2026-12-23 'time limit 걸지마').
#   다시 붙여넣어도 된다 — 큐에 gbxslab 이 있거나 이미 돈 폴더가 있으면 내지 않는다.
#   못 하는 것: 앞 잡이 끝난 뒤 카드를 누가 먼저 잡는지 (기다리던 DEM 잡이 먼저 들어가면 그 뒤로 밀린다 — Slurm 이 정한다) · 판독 (gb_xie_slab_control.py read).
set -u
B=claude/friendly-meitner-lldvar
DEC=D-2026-12-23-dem-req03-xie-slab-control
MAIN=$HOME/work/Yonghoon-DEM-DFT; W=$HOME/work/gbxslab_tools; JOBS=$HOME/work/ibb_jobs; P=$HOME/work/pseudo; PWX=$HOME/apps/qe-7.4.1-gpu/bin/pw.x
I=db/inputs/dem_req03_gb_xslab_2026_12_23/run
PINS='b1bf2a2df76de076b6fc524536adbbb90deb58dcf50adf2780764fa6c3ba1c60  tools/wad/run_gb_sep_ibb.sbatch
de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53  tools/lib/qe_gpu_runtime.sh
4631ab932e916e7cd366229586827c6ed67deab52fd97a01e912927f85386e56  db/inputs/dem_req03_gb_xslab_2026_12_23/run/SHA256SUMS
c307ced30291011baded7efc01075c71e22826de53a006162d604a8d31812f5d  db/inputs/dem_req03_gb_xslab_2026_12_23/run/PSEUDO_SHA256'
say() { printf '%s\n' "$*"; }
stop() { say "⛔ $*"; say "⛔ 멈췄다 — 내지 않았다 (이 화면을 그대로 보내 주세요)"; exit 1; }

say "== ① 큐 · 한도 · 잡에 넘길 환경 (아직 아무것도 안 건드림)"
for x in squeue sinfo sbatch python3 git sha256sum ldd awk; do command -v "$x" >/dev/null 2>&1 || stop "$x 가 없다 (ibb 로그인 노드에서 붙여넣는다)"; done
SQ=$(squeue -u "$USER" -h -o '%i %P %T %j') || stop "squeue 조회 실패 — 큐를 못 본다"
DEP=""; RUNS=""; WAITS=""
while read -r id part st name; do
  [ -n "$id" ] || continue
  case "$name" in gbxslab*) stop "gbxslab 이 이미 큐에 있다 (잡 $id · $st) — 한 번만 낸다";; esac
  [ "$part" = rtx3090 ] || continue
  case "$st" in PENDING) WAITS="$WAITS $name($id)"; continue;; COMPLETING) continue;; esac
  printf '%s\n' "$id" | grep -qxE '[0-9]+(_[0-9]+)?' || stop "도는 잡의 번호 꼴을 못 읽는다 ($id)"
  DEP="${DEP:+$DEP?}afterany:$id"; RUNS="$RUNS $name($id)"
done <<< "$SQ"
if [ -n "$DEP" ]; then say "  · 지금 도는 GPU 잡:$RUNS — 이 가운데 먼저 끝나는 것 뒤에 시작하게 건다"; else say "  · 지금 도는 GPU 잡이 없다 — 기다리지 않고 자리가 나는 대로 시작한다"; fi
[ -z "$WAITS" ] || say "  · 기다리는 다른 GPU 잡:$WAITS"
OLD=$(cd "$JOBS" 2>/dev/null && ls -d gbxslab_* 2>/dev/null | head -3 | tr '\n' ' '); [ -z "$OLD" ] || stop "이미 돈 폴더가 있다 ($OLD) — 두 번 돌리지 않는다"
TL=$(sinfo -h -p rtx3090 -o %l | sort -u) || stop "sinfo 조회 실패 — 파티션 시간 한도를 못 본다"
case "$TL" in infinite|UNLIMITED) LIMIT=UNLIMITED;; *) printf '%s\n' "$TL" | tr '\n' '|' | grep -qxE '[0-9]+-[0-9]+:[0-9]+:[0-9]+\|' || stop "파티션 rtx3090 의 시간 한도를 못 읽거나 하루보다 짧다 ('$(printf '%s' "$TL" | tr '\n' ' ')')"; LIMIT=$TL;; esac
C=""; case "$HOME" in *,*) C="$C HOME";; esac; case "$PATH" in *,*) C="$C PATH";; esac; case "${LD_LIBRARY_PATH:-}" in *,*) C="$C LD_LIBRARY_PATH";; esac
[ -z "$C" ] || stop "잡에 넘길 변수에 쉼표가 있다 ($C ) — Slurm 이 --export 를 쉼표로 자른다"
LDO=$(env -i HOME="$HOME" PATH="$PATH" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" ldd "$PWX" 2>&1) || stop "ldd 가 pw.x 를 못 읽는다 (~/apps/qe-7.4.1-gpu/bin/pw.x)"
NF=$(printf '%s\n' "$LDO" | awk '/not found/ { sub(/^[ \t]+/, ""); n = ($2 == "=>" ? $1 : $0); if (n != "libcuda.so.1") print n }' | tr '\n' ' ')   # libcuda.so.1 = GPU 드라이버 — 로그인 노드에는 없다
[ -z "$NF" ] || stop "잡에 넘길 환경으로는 pw.x 라이브러리를 못 찾는다: $NF"
printf '%s\n' "$LDO" | awk '$1 ~ /^libmpi\.so/ && $2 == "=>" && $3 ~ /^\// { f = 1 } END { exit !f }' || stop "ldd 에 libmpi 가 안 풀린다 — 실행기가 MPI 를 못 정해 시작하지 않는다"
RSV=$(scontrol show res -o 2>/dev/null | grep -oE '(ReservationName|StartTime|EndTime|Nodes)=[^ ]+' | tr '\n' ' '); [ -z "$RSV" ] || say "  ⚠ 예약이 있다 (긴 한도로 낸 잡은 예약 시작 전에 못 들어갈 수 있다): $RSV"
say "  ✓ 내도 되는 큐 · 시간 한도 $LIMIT (파티션 최대) · 잡 환경 · pw.x 라이브러리"

say "== ② 파일 받기 (~/work/gbxslab_tools · 다른 잡이 쓰는 폴더는 안 건드린다)"
[ ! -e "$W" ] || [ -d "$W" ] || stop "~/work/gbxslab_tools 가 폴더가 아니다"
FR=refs/gbfetch/x$$-$RANDOM
git -C "$MAIN" fetch -q origin "+refs/heads/$B:$FR" && REV=$(git -C "$MAIN" rev-parse --verify -q "$FR^{commit}") && git -C "$MAIN" update-ref -d "$FR" || stop "GitHub 에서 $B 를 못 받았다"
( set -o pipefail; mkdir -p "$W" && git -C "$MAIN" archive "$REV" tools/wad/run_gb_sep_ibb.sbatch tools/lib/qe_gpu_runtime.sh tools/electronic/watch_qe_chain_ibb.sh "$I" db/governance/decisions.json | tar -x -C "$W" ) || stop "파일을 못 풀었다"
git --no-pager -C "$MAIN" log -1 --format='  판 %h %s' "$REV" | cut -c1-80

say "== ③ 지문 — 실행기 · 런타임 · 입력 · PP · 결정"
( cd "$W" && printf '%s\n' "$PINS" | sha256sum -c --quiet - ) || stop "실행기 · 런타임 · 입력 봉인의 sha256 이 다르다 (위 줄)"
( cd "$W/$I" && sha256sum -c --quiet SHA256SUMS ) || stop "입력이 봉인과 다르다 (위 줄)"
N=$(cd "$W/$I" && ls [0-9][0-9]_*.in | tr '\n' ' '); [ "$N" = "01_xie_slab_111.in 02_xie_slab_010.in " ] || stop "입력 폴더에 다른 단계가 섞여 있다 ($N)"
( cd "$P" && sha256sum -c --quiet "$W/$I/PSEUDO_SHA256" ) || stop "~/work/pseudo 의 UPF 가 목록과 다르다 (위 줄)"
LED=$(python3 - "$W/db/governance/decisions.json" "$DEC" <<'PY' 2>/dev/null
import io, json, sys
d = [x for x in json.load(io.open(sys.argv[1], encoding="utf-8"))["decisions"] if x.get("id") == sys.argv[2]]
print(d[0].get("decision_state", "?") if len(d) == 1 else "?")
PY
)
[ "$LED" = active ] || stop "결정 원장에서 이 계산이 active 가 아니다 (${LED:-?})"
say "  ✓ 다 맞다 · 결정 active"

say "== ④ 제출 — gbxslab · 한 장 · CPU 4 · 시간 $LIMIT${DEP:+ · 도는 잡 가운데 하나가 끝난 뒤}"
J_RAW=$(sbatch --parsable ${ACCT:+-A "$ACCT"} -J gbxslab ${DEP:+"--dependency=$DEP"} --no-requeue "--output=$JOBS/%x_%j.log" --gres=gpu:rtx3090:1 -c 4 -t "$LIMIT" --export=NGPU=1,SRC="$W/$I",REPO="$W",HOME="$HOME",PATH="$PATH",LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" "$W/tools/wad/run_gb_sep_ibb.sbatch") || stop "sbatch 가 거절했다 (위 줄)"
J=${J_RAW%%;*}
printf '%s\n' "$J" | grep -qxE '[0-9]+' || { say "⛔ sbatch 응답이 이상하다 ('$J_RAW') — 접수됐는지 모른다. 다시 붙여넣지 말고 이 화면을 보내 주세요"; exit 11; }
sleep "${SQ_WAIT:-3}"
NOW=$(squeue -h -j "$J" -o '%T · 까닭 %r · 시간 한도 %l' 2>/dev/null)
say "  잡 $J · ${NOW:-큐 상태는 아직 안 보인다}"
case "$NOW" in *Limit*\ ·\ 시간*|*Never*|*Invalid*) say "  ⚠ 이 까닭이면 저절로 시작하지 않을 수 있다 — 이 화면을 보내 주세요";; esac
say "✅ 걸어 뒀다 (gbxslab = 잡 $J). 볼 때:"
say "watch -n 30 'squeue -u \"\$USER\"; KIND=\"Xie 판 대조\" VERDICT=none bash \$HOME/work/gbxslab_tools/tools/electronic/watch_qe_chain_ibb.sh $J'"
