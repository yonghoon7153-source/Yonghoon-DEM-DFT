#!/usr/bin/env bash
# =============================================================================
# exit_stop_relax_ibb.sh — ibb (Slurm) 에서 도는 pw.x relax 를 시간 한도 전에 QE EXIT 파일로 깨끗이 세운다.
#
# 왜 (2026-12-15 · gbrlx010 잡 402147): 02_open_relax 가 6 일 한도 (12-15 19:55 KST) 전에 수렴을 못 한다
#   (BFGS 74 · 힘 성분 0.0557 > 문턱 0.0257 eV/Å · 스텝당 ≈ 46 분). Slurm 이 끊으면 (TERM → 곧 KILL)
#   메모리에 있던 파동함수 · SCF 상태가 안 남아 restart_mode='restart' 를 QE 가 보장하지 않는다
#   (INPUT_PW: max_seconds · EXIT 로 선 계산만) · 러너는 덜 끝난 단계를 처음부터 다시 돈다.
#   EXIT 로 세우면 outdir 에 .bfgs (BFGS 이력) · .save · wfc 가 남는다.
#   gabia 선례 (10-01 · 10-11 · pause_relax_at_bfgs.sh) 는 pw.x 와 러너가 같은 기계에 있어 그 도구가 맞지 않는다:
#   ibb 는 pw.x 가 계산 노드에 있고 (로그인 노드 pgrep 으로 안 보인다) 얼릴 러너도 없다 (02 가 마지막 단계면
#   러너는 pw.x 가 끝난 뒤 STOPPED · done 만 쓰고 끝난다). 그래서 이 도구는 공유 폴더의 파일과 squeue 만 본다.
#
# QE 7.4.1 소스에서 확인 (Modules/check_stop.f90 · PW/src/run_pwscf.f90 · electrons.f90 · move_ions.f90):
#   <prefix>.EXIT 를 **현재 폴더 (pw.x cwd) 에서 먼저**, 없으면 outdir 에서 찾는다 · SCF 반복마다 본다 ·
#   찾으면 파일을 지우고 'Program stopped by user request' · SCF 상태 저장 · punch('config') ·
#   BFGS 이력 = outdir/<prefix>.bfgs · 셸에는 rc 0 (러너는 ok_out 실패 → STOPPED rc 4 · tmp 를 안 지운다).
#
# 순서 (하나라도 어긋나면 EXIT 를 만들지 않는다)
#   ① 문턱: 폴더 · <stage>.in (prefix · outdir) · <stage>.out · outdir/<prefix>.bfgs 있음 · .out 에 JOB DONE 없음 ·
#      EXIT 파일이 두 곳 다 없음 · squeue 상태 RUNNING · 지금 < --late · --at < --late < --end
#   ② --at 까지 기다린다 (--poll 초마다 잡을 본다 — 그 사이 잡이 끝나면 EXIT 를 안 만들고 rc 5)
#   ③ --at: 다시 RUNNING · JOB DONE 없음 · 지금 < --late 이면 <폴더>/<prefix>.EXIT 생성 (아니면 rc 5 · 6)
#   ④ 끝을 기다린다: .out 에 'Program stopped by user request' + 'JOB DONE' · 또는 --end (squeue 빈 답으로는 안 끝낸다)
#   ⑤ 확인: 멈춤 문구 · EXIT 파일이 사라짐 (QE 가 먹음) · .bfgs 남음 → rc 0.
#      ⚠ QE 가 EXIT 를 안 먹었으면 (그 전에 끊김 · 스스로 끝남) **남은 EXIT 파일을 지운다** — 남기면 다음 pw.x 가
#      첫 SCF 반복에서 바로 선다 (pause_relax_at_bfgs.sh 와 같은 규칙) → rc 7 · --end 에 잡이 아직 RUNNING 이면 지우지 않는다 (rc 8).
#   결과는 화면과 <폴더>/exit_stop.log 에 남는다 (경로는 ~ 로 줄인다).
#
# ⛔ 이 도구가 못 하는 것
#   · 재개하지 않는다 — restart 입력 · 새 잡 · 봉인은 1저자 결정 (개정) 뒤 따로 · 이 도구는 세우기만 한다
#   · 물리를 판정하지 않는다 — '세웠다' 는 미수렴이라는 뜻이다
#   · ibb 에 접속하지 않는다 — 사용자가 로그인 노드에서 tmux 로 띄운다 (로그인 노드가 사용자 프로세스를 죽이면 같이 죽는다)
#   · Slurm 이 먼저 끊으면 (늦게 띄움 · 노드 고장 · NFS 지연이 길어 QE 가 늦게 봄) 막지 못한다 — 그래서 한도 40 분 전에 만든다
#   · squeue 조회 실패와 '잡 없음' 을 가르지 않는다 — ③ 은 --late 까지 되묻고 그래도 RUNNING 이 아니면 안 만든다 (rc 6 · 안전한 쪽)
#   · pw.x 하나 · 폴더 하나만 다룬다 · 같은 폴더에 두 번 띄우면 잠금 (exit_stop.lock) 으로 거부한다
#
#   bash tools/wad/exit_stop_relax_ibb.sh --job 402147 --dir ~/work/ibb_jobs/gbrlx010_402147 --stage 02_open_relax \
#        --at '2026-12-15 19:15' --late '2026-12-15 19:40' --end '2026-12-15 19:58' [--check] [--poll 30] [--tz Asia/Seoul]
#   --check    ① 만 보고 끝낸다 (EXIT 를 안 만든다 · 블록이 tmux 로 띄우기 전에 화면에서 본다)
#   bash tools/wad/exit_stop_relax_ibb.sh --selftest
# =============================================================================
set -uo pipefail

JOB=""; DIR=""; STAGE=""; AT_S=""; LATE_S=""; END_S=""; POLL=30; TZN="Asia/Seoul"; CHECK=0; SELFTEST=0
while [ $# -gt 0 ]; do
  case "$1" in
    --job) JOB="$2"; shift ;;
    --dir) DIR="$2"; shift ;;
    --stage) STAGE="$2"; shift ;;
    --at) AT_S="$2"; shift ;;
    --late) LATE_S="$2"; shift ;;
    --end) END_S="$2"; shift ;;
    --poll) POLL="$2"; shift ;;
    --tz) TZN="$2"; shift ;;
    --check) CHECK=1 ;;
    --selftest) SELFTEST=1 ;;
    -h|--help) sed -n '2,44p' "$0"; exit 0 ;;
    *) echo "⛔ 모르는 인자: $1"; exit 2 ;;
  esac; shift
done

LOG=""
tsk(){ TZ="$TZN" date '+%F %T'; }
short(){ printf '%s' "$1" | sed "s#^$HOME#~#"; }
say(){ local m; m="[$(tsk) KST] $*"; echo "$m"; [ -n "$LOG" ] && echo "$m" >> "$LOG"; return 0; }
epoch(){ TZ="$TZN" date -d "$1" +%s 2>/dev/null; }   # 'YYYY-MM-DD HH:MM' 또는 '@초' (시험)
inkey(){ grep -aiE "^[[:space:]]*$2[[:space:]]*=" "$1" | head -1 | sed -E "s/^[^=]*=[[:space:]]*//; s/[\"',]//g; s/[[:space:]]+$//"; }
jstate(){ squeue -h -j "$JOB" -o %T 2>/dev/null | head -1 | tr -d ' '; }
out_state(){   # pause_relax_at_bfgs.sh out_state 와 같은 낱말
  if grep -aq "bfgs converged" "$1"; then echo done
  elif grep -aqi "maximum number of steps has been reached" "$1"; then echo exhausted
  elif grep -aqE "Program stopped by user request|Maximum CPU time exceeded" "$1"; then echo stopped
  else echo other; fi; }

main(){
  local AT LATE END now PFX OD OUTD IN OUT BF X X2 st t
  [ -n "$JOB" ] && [ -n "$DIR" ] && [ -n "$STAGE" ] && [ -n "$AT_S" ] && [ -n "$LATE_S" ] && [ -n "$END_S" ] || { echo "⛔ --job --dir --stage --at --late --end 가 다 있어야 한다"; return 2; }
  [[ "$JOB" =~ ^[0-9]+$ ]] || { echo "⛔ --job 은 숫자 ($JOB)"; return 2; }
  [[ "$STAGE" =~ ^[0-9]{2}_[A-Za-z0-9_]+$ ]] || { echo "⛔ --stage 꼴 NN_이름 ($STAGE)"; return 2; }
  [[ "$POLL" =~ ^[0-9]+([.][0-9]+)?$ ]] || { echo "⛔ --poll 은 초 ($POLL)"; return 2; }
  AT=$(epoch "$AT_S"); LATE=$(epoch "$LATE_S"); END=$(epoch "$END_S")
  [ -n "$AT" ] && [ -n "$LATE" ] && [ -n "$END" ] || { echo "⛔ 시각을 못 읽었다 (--at '$AT_S' · --late '$LATE_S' · --end '$END_S')"; return 2; }
  [ "$AT" -lt "$LATE" ] && [ "$LATE" -lt "$END" ] || { echo "⛔ 시각 순서는 --at < --late < --end"; return 2; }
  [ -d "$DIR" ] || { echo "⛔ 폴더 없음 $(short "$DIR")"; return 2; }
  IN="$DIR/$STAGE.in"; OUT="$DIR/$STAGE.out"
  [ -s "$IN" ] || { echo "⛔ 입력 없음 $(short "$IN")"; return 2; }
  [ -s "$OUT" ] || { echo "⛔ 출력 없음 $(short "$OUT") (단계가 아직 안 시작했거나 폴더가 다르다)"; return 2; }
  [ "$(inkey "$IN" calculation)" = relax ] || { echo "⛔ calculation 이 relax 가 아니다 ($(inkey "$IN" calculation))"; return 2; }
  PFX=$(inkey "$IN" prefix); OD=$(inkey "$IN" outdir)
  [[ "$PFX" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "⛔ prefix 를 못 읽었다 ($PFX)"; return 2; }
  [ -n "$OD" ] || { echo "⛔ outdir 를 못 읽었다"; return 2; }
  case "$OD" in /*) OUTD="$OD" ;; *) OUTD="$DIR/${OD#./}" ;; esac
  OUTD="${OUTD%/}"; BF="$OUTD/$PFX.bfgs"; X="$DIR/$PFX.EXIT"; X2="$OUTD/$PFX.EXIT"
  [ -s "$BF" ] || { echo "⛔ BFGS 이력 없음 $(short "$BF") — 세워도 이어받을 게 없다"; return 2; }
  if [ -e "$X" ] || [ -e "$X2" ]; then echo "⛔ EXIT 파일이 이미 있다 ($(short "$X") 또는 outdir) — 남이 만든 것일 수 있어 안 건드린다"; return 2; fi
  grep -aq "JOB DONE" "$OUT" && { echo "⛔ 출력에 이미 JOB DONE ($(out_state "$OUT")) — 세울 게 없다"; return 2; }
  st=$(jstate); [ "$st" = RUNNING ] || { echo "⛔ 잡 $JOB 가 RUNNING 이 아니다 (${st:-큐에 없음 또는 squeue 실패})"; return 2; }
  now=$(date +%s); [ "$now" -lt "$LATE" ] || { echo "⛔ 너무 늦다 (지금 $(tsk) ≥ --late $LATE_S) — EXIT 를 안 만든다 (한도에 끊기게 둔다)"; return 2; }
  if [ "$CHECK" = 1 ]; then
    echo "✅ 점검 통과 — 잡 $JOB RUNNING · $STAGE · prefix $PFX · .bfgs $(stat -c %s "$BF") B · BFGS 줄 $(grep -ac 'number of bfgs steps' "$OUT") · EXIT 없음 · --at $AT_S (지금부터 $(( (AT - now) / 60 )) 분)"
    return 0
  fi
  mkdir "$DIR/exit_stop.lock" 2>/dev/null || { echo "⛔ 이미 이 폴더를 보는 실행이 있다 ($(short "$DIR")/exit_stop.lock)"; return 2; }
  trap 'rmdir "$DIR/exit_stop.lock" 2>/dev/null' EXIT
  LOG="$DIR/exit_stop.log"
  say "시작 — 잡 $JOB · $(short "$DIR") · $STAGE · prefix $PFX · .bfgs $(stat -c %s "$BF") B · --at $AT_S · --late $LATE_S · --end $END_S"
  # ② --at 까지 — 출력이 끝나거나 squeue 가 RUNNING 아닌 상태를 **말하면** 그만둔다 (빈 답은 조회 실패일 수 있어 기다린다)
  while [ "$(date +%s)" -lt "$AT" ]; do
    grep -aq "JOB DONE" "$OUT" && { say "출력이 --at 전에 끝났다 ($(out_state "$OUT")) — EXIT 를 안 만든다"; return 5; }
    st=$(jstate); [ -n "$st" ] && [ "$st" != RUNNING ] && { say "잡이 --at 전에 끝나 간다 (상태 $st) — EXIT 를 안 만든다"; return 5; }
    sleep "$POLL"
  done
  # ③ 만들기 전 다시 본다 — RUNNING 을 확인할 때까지 --late 안에서 되묻는다
  while :; do
    grep -aq "JOB DONE" "$OUT" && { say "--at 에 출력이 이미 끝남 ($(out_state "$OUT")) — EXIT 를 안 만든다"; return 5; }
    st=$(jstate)
    [ "$st" = RUNNING ] && break
    [ -n "$st" ] && { say "--at 에 잡이 RUNNING 아님 ($st) — EXIT 를 안 만든다"; return 5; }
    [ "$(date +%s)" -lt "$LATE" ] || { say "⛔ --late 까지 RUNNING 을 확인 못 했다 (큐에 없음 또는 squeue 실패) — EXIT 를 안 만든다"; return 6; }
    sleep "$POLL"
  done
  [ "$(date +%s)" -lt "$LATE" ] || { say "⛔ --late 를 넘었다 — EXIT 를 안 만든다 (한도에 끊기게 둔다)"; return 6; }
  if [ -e "$X" ] || [ -e "$X2" ]; then say "⛔ 그 사이 EXIT 파일이 생겼다 — 남의 것일 수 있어 안 건드린다"; return 6; fi
  : > "$X"; t=$(date +%s)
  say "EXIT 생성 $(short "$X") · BFGS 줄 $(grep -ac 'number of bfgs steps' "$OUT")"
  # ④ 끝을 기다린다 — 출력의 멈춤 문구 + JOB DONE 또는 --end 만 본다 (squeue 빈 답 한 번으로 끝내지 않는다:
  #    끝냈다고 보고 ⑤ 에서 EXIT 를 지우면 QE 가 못 본다)
  while :; do
    if grep -aq "Program stopped by user request" "$OUT" && grep -aq "JOB DONE" "$OUT"; then break; fi
    [ "$(date +%s)" -ge "$END" ] && break
    sleep "$POLL"
  done
  sleep "$POLL"
  # ⑤ 확인
  local stopped=0 eaten=1 bf_ok=0 rc=0
  grep -aq "Program stopped by user request" "$OUT" && stopped=1
  if [ -e "$X" ] || [ -e "$X2" ]; then
    eaten=0
    if [ "$(jstate)" = RUNNING ]; then
      say "⚠ --end 인데 잡이 아직 RUNNING 이고 EXIT 가 그대로다 — 지우지 않는다 (QE 가 볼 것) · 사람이 본다"; return 8
    fi
    rm -f "$X" "$X2"
    say "⚠ QE 가 EXIT 파일을 안 먹었다 — 지웠다 (남기면 다음 pw.x 가 첫 반복에서 선다)"
  fi
  [ -s "$BF" ] && bf_ok=1
  [ "$stopped" = 1 ] && [ "$eaten" = 1 ] && [ "$bf_ok" = 1 ] || rc=7
  say "결과: $(out_state "$OUT") · 멈춤 문구 $([ $stopped = 1 ] && echo 있음 || echo 없음) · EXIT $([ $eaten = 1 ] && echo '먹음' || echo '안 먹음 (지움)') · .bfgs $([ $bf_ok = 1 ] && echo "있음 $(stat -c %s "$BF") B" || echo 없음) · EXIT 뒤 $(( ($(date +%s) - t) / 60 )) 분 · 잡 $(jstate | sed 's/^$/큐에 없음/') · rc $rc"
  [ -s "$DIR/STOPPED.txt" ] && say "STOPPED.txt: $(head -1 "$DIR/STOPPED.txt" | cut -c1-160)"
  return $rc
}

selftest(){
  local T B P pass=0 fail=0 SELF; SELF=$(readlink -f "$0")
  T=$(mktemp -d); B="$T/bin"; mkdir -p "$B"
  cat > "$B/squeue" <<'EOF'
#!/usr/bin/env bash
s=$(cat "$FAKE_SQ" 2>/dev/null); [ -n "$s" ] && echo "$s"; exit 0
EOF
  chmod +x "$B/squeue"
  ck(){ if [ "$2" = "$3" ]; then pass=$((pass+1)); echo "  ✓ $1"; else fail=$((fail+1)); echo "  ✗ $1 — 얻음 [$2] 기대 [$3]"; fi; }
  mk(){   # $1 = 사례 · 좋은 폴더
    local d="$T/$1"; mkdir -p "$d/tmp_02_open_relax"
    printf "&CONTROL\n    calculation = 'relax'\n    prefix      = '02_open_relax'\n    outdir      = './tmp_02_open_relax'\n/\n" > "$d/02_open_relax.in"
    printf '     number of bfgs steps    =   73\n     number of bfgs steps    =   74\n' > "$d/02_open_relax.out"
    echo bfgs > "$d/tmp_02_open_relax/02_open_relax.bfgs"; echo RUNNING > "$T/$1.sq"; }
  qe(){   # 가짜 pw.x — $1 사례 · $2 = eat|ignore · EXIT 를 먹으면 QE 처럼 지우고 멈춤 문구 · 잡을 큐에서 뺀다
    local d="$T/$1" k=0
    while [ $k -lt 60 ]; do
      if [ "$2" = eat ] && [ -e "$d/02_open_relax.EXIT" ]; then rm -f "$d/02_open_relax.EXIT"
        printf '\n     Program stopped by user request\n\n     JOB DONE.\n' >> "$d/02_open_relax.out"; sleep 0.3; : > "$T/$1.sq"; return; fi
      if [ "$2" = ignore ] && [ $k -ge 12 ]; then : > "$T/$1.sq"; return; fi
      sleep 0.5; k=$((k+1))
    done; }
  run(){   # $1 사례 · 나머지 = 인자
    local c=$1; shift
    ( PATH="$B:$PATH" FAKE_SQ="$T/$c.sq" bash "$SELF" --job 402147 --dir "$T/$c" --stage 02_open_relax --poll 0.5 "$@" ) > "$T/$c.log" 2>&1; echo $?; }
  now=$(date +%s)
  echo "[selftest] 가짜 squeue · 가짜 pw.x (공유 폴더 흉내)"
  mk a; qe a eat & P=$!
  ck "양성: --at 에 EXIT → QE 가 먹고 멈춤 → rc 0" "$(run a --at @$((now+2)) --late @$((now+30)) --end @$((now+40)))" 0
  wait $P 2>/dev/null
  ck "양성: 멈춤 문구가 출력에 있다" "$(grep -c 'Program stopped by user request' "$T/a/02_open_relax.out")" 1
  ck "양성: EXIT 파일이 남지 않았다" "$([ -e "$T/a/02_open_relax.EXIT" ] && echo yes || echo no)" no
  ck "양성: 로그에 '결과: stopped'" "$(grep -c '결과: stopped' "$T/a/exit_stop.log")" 1
  ck "양성: 잠금이 풀렸다" "$([ -e "$T/a/exit_stop.lock" ] && echo yes || echo no)" no
  mk b; echo PENDING > "$T/b.sq"
  ck "⛔음성: RUNNING 아님 → 거부 rc 2" "$(run b --at @$((now+1)) --late @$((now+30)) --end @$((now+40)))" 2
  ck "⛔음성: 거부했으면 EXIT 없음" "$([ -e "$T/b/02_open_relax.EXIT" ] && echo yes || echo no)" no
  mk c; : > "$T/c/02_open_relax.EXIT"
  ck "⛔음성: EXIT 가 이미 있음 → 거부 rc 2" "$(run c --at @$((now+1)) --late @$((now+30)) --end @$((now+40)))" 2
  ck "⛔음성: 남의 EXIT 는 안 지운다" "$([ -e "$T/c/02_open_relax.EXIT" ] && echo yes || echo no)" yes
  mk d
  ck "⛔음성: 지금 ≥ --late → 거부 rc 2" "$(run d --at @$((now-20)) --late @$((now-10)) --end @$((now+40)))" 2
  ck "⛔음성: 늦으면 EXIT 없음" "$([ -e "$T/d/02_open_relax.EXIT" ] && echo yes || echo no)" no
  mk e; printf '\n     JOB DONE.\n' >> "$T/e/02_open_relax.out"
  ck "⛔음성: 출력이 이미 끝남 → 거부 rc 2" "$(run e --at @$((now+1)) --late @$((now+30)) --end @$((now+40)))" 2
  mk f; rm -f "$T/f/tmp_02_open_relax/02_open_relax.bfgs"
  ck "⛔음성: .bfgs 없음 → 거부 rc 2" "$(run f --at @$((now+1)) --late @$((now+30)) --end @$((now+40)))" 2
  now=$(date +%s); mk g; ( sleep 1; printf '\n     bfgs converged in 80 scf cycles and 79 bfgs steps\n     JOB DONE.\n' >> "$T/g/02_open_relax.out" ) &
  ck "경계: 출력이 --at 전에 끝남 → EXIT 안 만듦 rc 5" "$(run g --at @$((now+4)) --late @$((now+30)) --end @$((now+40)))" 5
  ck "경계: 그때 EXIT 없음" "$([ -e "$T/g/02_open_relax.EXIT" ] && echo yes || echo no)" no
  now=$(date +%s); mk g2; ( sleep 1; : > "$T/g2.sq" ) &
  ck "경계: 잡이 큐에서 사라짐 → --late 까지 되묻고 EXIT 안 만듦 rc 6" "$(run g2 --at @$((now+3)) --late @$((now+6)) --end @$((now+9)))" 6
  ck "경계: 그때 EXIT 없음" "$([ -e "$T/g2/02_open_relax.EXIT" ] && echo yes || echo no)" no
  now=$(date +%s); mk h; qe h ignore & P=$!
  ck "⛔음성: QE 가 EXIT 를 안 먹음 → rc 7" "$(run h --at @$((now+1)) --late @$((now+8)) --end @$((now+14)))" 7
  wait $P 2>/dev/null
  ck "⛔음성: 남은 EXIT 를 지웠다" "$([ -e "$T/h/02_open_relax.EXIT" ] && echo yes || echo no)" no
  ck "⛔음성: 로그에 '안 먹었다'" "$(grep -c 'EXIT 파일을 안 먹었다' "$T/h/exit_stop.log")" 1
  mk i
  ck "⛔음성: 시각을 못 읽음 → rc 2" "$(run i --at 'not a time' --late @$((now+30)) --end @$((now+40)))" 2
  ck "⛔음성: 시각 순서 틀림 → rc 2" "$(run i --at @$((now+30)) --late @$((now+10)) --end @$((now+40)))" 2
  mk j
  ck "점검 (--check): 통과 rc 0" "$(run j --check --at @$((now+600)) --late @$((now+900)) --end @$((now+999)))" 0
  ck "점검 (--check): EXIT 를 안 만든다" "$([ -e "$T/j/02_open_relax.EXIT" ] && echo yes || echo no)" no
  ck "점검 (--check): 로그 파일도 안 만든다" "$([ -e "$T/j/exit_stop.log" ] && echo yes || echo no)" no
  mk k; sed -i "s/'relax'/'scf'/" "$T/k/02_open_relax.in"
  ck "⛔음성: relax 아닌 입력 → rc 2" "$(run k --check --at @$((now+600)) --late @$((now+900)) --end @$((now+999)))" 2
  mk l; mkdir "$T/l/exit_stop.lock"
  ck "⛔음성: 잠금이 있으면 거부 rc 2" "$(run l --at @$((now+1)) --late @$((now+30)) --end @$((now+40)))" 2
  # squeue 가 EXIT 뒤 잠깐 빈 답을 해도 (조회 실패 흉내) 끝났다고 보지 않는다 — QE 가 나중에 먹는다
  now=$(date +%s); mk m
  ( k=0; while [ ! -e "$T/m/02_open_relax.EXIT" ] && [ $k -lt 40 ]; do sleep 0.25; k=$((k+1)); done
    : > "$T/m.sq"; sleep 2; echo RUNNING > "$T/m.sq"; sleep 1; rm -f "$T/m/02_open_relax.EXIT"
    printf '\n     Program stopped by user request\n\n     JOB DONE.\n' >> "$T/m/02_open_relax.out"; sleep 0.3; : > "$T/m.sq" ) &
  ck "⛔음성: 빈 squeue 한 번에 EXIT 를 안 지운다 → 나중에 QE 가 먹고 rc 0" "$(run m --at @$((now+1)) --late @$((now+20)) --end @$((now+30)))" 0
  ck "⛔음성: 그 사례에 '안 먹었다' 가 없다" "$(grep -c 'EXIT 파일을 안 먹었다' "$T/m/exit_stop.log")" 0
  # --end 에 잡이 아직 RUNNING 이면 EXIT 를 안 지운다 (rc 8)
  now=$(date +%s); mk n
  ck "⛔음성: --end 에 RUNNING · EXIT 그대로 → 안 지움 rc 8" "$(run n --at @$((now+1)) --late @$((now+3)) --end @$((now+5)))" 8
  ck "⛔음성: 그때 EXIT 가 남아 있다 (QE 몫)" "$([ -e "$T/n/02_open_relax.EXIT" ] && echo yes || echo no)" yes
  rm -rf "$T"
  echo "[selftest] 통과 $pass · 실패 $fail"; [ "$fail" = 0 ]
}

if [ "$SELFTEST" = 1 ]; then selftest; exit $?; fi
main; exit $?
