# k02f.sh — 수영 2D K02 탈압 한 짝 (s303 · g16 · A05 · F05) 을 입자 위치 프레임과 함께 다시 돌린다 (hit2 · 개발 자료 · 영상 그림용 · 판정에 쓰지 않음)
#   bash ~/k02ul_frames_20261208/k02f.sh check     판 · 스레드 · 코드 핀 · 디스크 · 앞 100 걸음 시험 (12-07 trace 와 비트 같아야 통과) · 본 런 안 띄움
#   bash ~/k02ul_frames_20261208/k02f.sh start     check 통과 기록이 있을 때만 — 두 팔을 뒤에서 띄움 (로그 logs/ · pid pids/ · 출력 out/)
#   bash ~/k02ul_frames_20261208/k02f.sh status    팔마다 한 줄 (watch -n 60 bash ~/k02ul_frames_20261208/k02f.sh status)
#   bash ~/k02ul_frames_20261208/k02f.sh verify    끝난 뒤 — 새 trace.csv 18 열 = 12-07 원본 trace.csv (비트 같음 또는 첫 차이)
#   bash ~/k02ul_frames_20261208/k02f.sh collect   가져올 묶음 (프레임 · trace · 영수증 · 로그) + sha256
#   멈춤 = kill -- -<pid> (pids/<팔>.pid 첫 칸 · 팔마다 setsid 로 따로 띄움) · 주소 · 계정 · 홈 경로는 찍지 않는다 (홈 = ~)
RUN=$(cd "$(dirname "$0")" && pwd)
PY=${PY:-$HOME/mpm_venv/bin/python3}
TOOLPY=$RUN/k02ul_frames.py
PY_MD5=a56d107e81e22d174f4a535b22ce20c0
ARMS="K02UL_A05_g16_s303 K02UL_F05_g16_s303"
EVERY=100
SMOKE=${K02F_SMOKE_STEPS:-100}
SMOKE_EVERY=50
EXP_PYV=3.14.4
EXP_NPV=2.5.5
PIN=7b311b1e5
ORIG_DIR=${K02F_ORIG:-$HOME/k02ul_20261207}
ORIG_TGZ=${K02F_ORIG_TGZ:-$HOME/k02ul_full.tgz}
NEED_KB=2097152
TILDE='~'
BAD=0
ok(){ echo "  ✅ $*"; }
bad(){ echo "  ⛔ $*"; BAD=$((BAD + 1)); }
info(){ echo "  · $*"; }
tilde(){ local s=$1; echo "${s/#"$HOME"/$TILDE}"; }
hm(){ local s=${1:-0}; case "$s" in ''|*[^0-9]*) echo "?"; return;; esac; printf '%d:%02d' $((s / 3600)) $((s % 3600 / 60)); }
have_py(){ [ -x "$PY" ]; }
alive(){ local s; s=$(ps -o stat= -p "$1" 2> /dev/null); case "$s" in ''|Z*) return 1;; *) return 0;; esac; }   # 좀비 = 끝

chk_tool(){
  if [ -s "$TOOLPY" ] && [ "$(md5sum < "$TOOLPY" | cut -c1-32)" = "$PY_MD5" ]; then
    ok "도구 k02ul_frames.py (md5 같음)"
  else
    bad "도구 k02ul_frames.py 없음 또는 md5 다름 — 블록을 다시 붙여 넣는다"
  fi
}

chk_py(){
  local V T PYV NPV
  if have_py; then :; else bad "해석기 없음: $(tilde "$PY") (다른 해석기 = PY=<경로> bash $0 check)"; return 1; fi
  V=$("$PY" -I -B -c 'import sys, numpy; print("K02F_VERSION_PROBE %d.%d.%d %s" % (sys.version_info[0], sys.version_info[1], sys.version_info[2], numpy.__version__))' 2> /dev/null | grep '^K02F_VERSION_PROBE ' | tail -1)
  read -r T PYV NPV <<< "$V"
  if [ "${PYV:-}" = "$EXP_PYV" ] && [ "${NPV:-}" = "$EXP_NPV" ]; then
    ok "python $PYV · numpy $NPV (12-07 K02 런과 같은 판) · $(tilde "$PY")"
  else
    bad "판 다름: python ${PYV:-없음} · numpy ${NPV:-없음} (기대 $EXP_PYV · $EXP_NPV · 12-07 K02 런) — 띄우지 않음"
    return 1
  fi
}

chk_threads(){
  local k v badl=""
  for k in OMP_NUM_THREADS OPENBLAS_NUM_THREADS MKL_NUM_THREADS NUMEXPR_NUM_THREADS; do
    v=$(printenv "$k")
    case "$v" in ''|1) ;; *) badl="$badl $k=$v";; esac
  done
  if [ -z "$badl" ]; then
    ok "스레드 변수 넷 = 1 또는 비어 있음 (비어 있으면 도구가 1 로 둔다 · 12-07 과 같음)"
  else
    bad "스레드 변수가 1 이 아님:$badl — unset 또는 1 로 바꾼 뒤 다시"
  fi
}

code_ok(){ "$PY" -I -B "$TOOLPY" verify-code --code "$1" > /dev/null 2>&1; }

candidates(){
  if [ -n "${K02F_CODE:-}" ]; then echo "$K02F_CODE"; fi
  find "$HOME" -maxdepth 6 \( -path "$HOME/.*" -o -path "$RUN" -o -name site-packages -o -name node_modules -o -name __pycache__ \) -prune \
    -o -type f -name suyoung_planA_step2_driver.py -path '*/scripts/*' -print 2> /dev/null \
    | sed 's#/scripts/suyoung_planA_step2_driver.py$##' | sort
}

chk_code(){
  local root n=0
  if have_py; then :; else bad "해석기가 없어 코드 대조를 못 함"; return 1; fi
  if [ -d "$RUN/code" ]; then
    if code_ok "$RUN/code"; then ok "코드 핀 $PIN 의 10 파일 sha256 10/10 같음 (이 폴더 code/)"; return 0; fi
    bad "code/ 가 있는데 내용이 코드 핀 $PIN 과 다름 — 지우지 않는다 (1저자가 옮긴 뒤 다시 check)"
    return 1
  fi
  while IFS= read -r root; do
    [ -n "$root" ] || continue
    n=$((n + 1))
    if code_ok "$root"; then
      if "$PY" -I -B "$TOOLPY" copy-code --from "$root" --to "$RUN/code" > /dev/null 2>&1; then
        ok "코드 핀 $PIN 의 10 파일 sha256 10/10 같음 ($(tilde "$root") 에서 code/ 로 복사 · 그 폴더는 그대로)"
        return 0
      fi
      bad "code/ 로 복사하지 못함 ($(tilde "$root"))"
      return 1
    fi
  done < <(candidates)
  bad "코드 없음 — 코드 핀 $PIN 의 10 파일 (scripts · docs/reviews) 을 가진 폴더를 못 찾음 (홈 아래 후보 $n 개 · 없거나 내용 다름) · 12-07 처럼 받은 폴더를 K02F_CODE=<폴더> 로 알려 주고 다시"
  return 1
}

chk_disk(){
  local av
  av=$(df -Pk "$RUN" 2> /dev/null | awk 'NR == 2 {print $4}')
  case "$av" in ''|*[^0-9]*) bad "디스크 여유를 못 읽음 (df)"; return 1;; esac
  if [ "$av" -ge "$NEED_KB" ]; then
    ok "디스크 여유 $((av / 1048576)) GB (≥ 2 GB · 프레임 두 팔 ≈ 0.15 GB [추정])"
  else
    bad "디스크 여유 $((av / 1024)) MB < 2 GB"
  fi
}

running_here(){ pgrep -f "$TOOLPY run " > /dev/null 2>&1; }

expected_of(){ "$PY" -I -B "$TOOLPY" expected --arm "$1" 2> /dev/null; }

orig_for(){  # 12-07 원본 trace.csv (sha256 = 12-07 기록) 경로 · 없으면 빈 줄
  local a=$1 f want
  want=$(expected_of "$a" | cut -d' ' -f1)
  [ -n "$want" ] || return 0
  for f in "$ORIG_DIR/$a/trace.csv" "$RUN/orig/k02ul_20261207/$a/trace.csv"; do
    if [ -s "$f" ] && [ "$(sha256sum < "$f" | cut -c1-64)" = "$want" ]; then echo "$f"; return 0; fi
  done
  if [ -s "$ORIG_TGZ" ]; then
    mkdir -p "$RUN/orig"
    if tar -xzf "$ORIG_TGZ" -C "$RUN/orig" "k02ul_20261207/$a/trace.csv" 2> /dev/null; then
      f="$RUN/orig/k02ul_20261207/$a/trace.csv"
      if [ "$(sha256sum < "$f" | cut -c1-64)" = "$want" ]; then echo "$f"; return 0; fi
    fi
  fi
  return 0
}

launch(){  # $1 = pid 파일 · 나머지 = 명령 — setsid 로 새 세션 (pid = pgid) · pid 는 그 프로세스가 스스로 적는다
  local pidf=$1 log=$2
  shift 2
  setsid nohup bash -c 'echo "$$ $(date +%s)" > "$1"; shift; exec "$@"' k02f "$pidf" "$@" > "$log" 2>&1 < /dev/null &
}

smoke(){
  local stamp a o rc v
  stamp=$(date +%Y%m%d_%H%M%S)
  mkdir -p "$RUN/smoke/$stamp"
  for a in $ARMS; do
    o=$(orig_for "$a")
    if [ -n "$o" ]; then info "$a 12-07 원본 trace 있음 (칸마다 대조 · sha256 = 12-07 기록) — $(tilde "$o")"; else info "$a 12-07 원본 trace 없음 → 앞 $SMOKE 걸음 sha256 (도구에 적힌 12-07 값) 로만 대조"; fi
    ( "$PY" -I -B "$TOOLPY" run --code "$RUN/code" --arm "$a" --out "$RUN/smoke/$stamp/$a" \
        --frames "$RUN/smoke/$stamp/$a.frames" --every "$SMOKE_EVERY" --max-steps "$SMOKE" \
        --receipt "$RUN/smoke/$stamp/$a.receipt.json" ${o:+--orig "$o"} > "$RUN/smoke/$stamp/$a.log" 2>&1
      echo $? > "$RUN/smoke/$stamp/$a.rc" ) &
  done
  wait
  for a in $ARMS; do
    v=$(cat "$RUN/smoke/$stamp/$a.receipt.verdict" 2> /dev/null)
    rc=$(cat "$RUN/smoke/$stamp/$a.rc" 2> /dev/null)
    if [ "$rc" = 0 ]; then
      ok "$a 앞 $SMOKE 걸음 시험 (프레임 매 $SMOKE_EVERY 걸음): $v"
    else
      bad "$a 앞 $SMOKE 걸음 시험 rc ${rc:-?}: ${v:-$(tail -n 3 "$RUN/smoke/$stamp/$a.log" 2> /dev/null | sed "s#$HOME#~#g")}"
    fi
  done
  echo "$stamp" > "$RUN/smoke/LAST"
}

cmd_check(){
  echo "[K02F check] $(tilde "$RUN") · 팔 $ARMS · 프레임 매 $EVERY 걸음 · 개발 자료 (영상 그림용 · 판정에 쓰지 않음)"
  BAD=0
  chk_tool
  chk_py
  chk_threads
  chk_code
  chk_disk
  if running_here; then info "이 폴더의 k02ul_frames.py 가 이미 도는 중 (start 는 거부)"; fi
  if [ "$BAD" -gt 0 ]; then rm -f "$RUN/check_ok"; echo "[K02F check] ⛔ $BAD 개 — 시험 런 · 본 런 모두 띄우지 않음"; return 1; fi
  smoke
  if [ "$BAD" -gt 0 ]; then rm -f "$RUN/check_ok"; echo "[K02F check] ⛔ $BAD 개 — 본 런 띄우지 않음 (smoke/ 의 로그 · 영수증)"; return 1; fi
  echo "$PY_MD5 $PIN $(cat "$RUN/smoke/LAST")" > "$RUN/check_ok"
  echo "[K02F check] ✅ 통과 — 다음 = start"
}

cmd_start(){
  local a o i
  echo "[K02F start] $(tilde "$RUN") · 팔 $ARMS · 프레임 매 $EVERY 걸음"
  BAD=0
  chk_tool
  chk_py
  chk_threads
  chk_code
  chk_disk
  for a in $ARMS; do
    if [ -e "$RUN/pids/$a.pid" ] || [ -e "$RUN/out/$a" ] || [ -e "$RUN/out/$a.frames" ] || [ -e "$RUN/out/$a.receipt.json" ]; then
      bad "$a 이미 띄웠거나 출력이 있음 — 덮지 않는다 (다시 하려면 1저자가 out/$a* · pids/$a.pid 를 옮긴 뒤)"
    fi
  done
  if running_here; then bad "이 폴더의 k02ul_frames.py 가 이미 도는 중"; fi
  if [ -s "$RUN/check_ok" ] && [ "$(cut -d' ' -f1-2 < "$RUN/check_ok")" = "$PY_MD5 $PIN" ]; then
    ok "check 통과 기록 (시험 smoke/$(cut -d' ' -f3 < "$RUN/check_ok"))"
  else
    bad "check 통과 기록 없음 — 먼저 check"
  fi
  if [ "$BAD" -gt 0 ]; then echo "[K02F start] ⛔ $BAD 개 — 띄우지 않음"; return 1; fi
  mkdir -p "$RUN/out" "$RUN/logs" "$RUN/pids"
  for a in $ARMS; do
    o=$(orig_for "$a")
    launch "$RUN/pids/$a.pid" "$RUN/logs/$a.log" "$PY" -I -B "$TOOLPY" run --code "$RUN/code" --arm "$a" \
      --out "$RUN/out/$a" --frames "$RUN/out/$a.frames" --every "$EVERY" --receipt "$RUN/out/$a.receipt.json" ${o:+--orig "$o"}
  done
  for a in $ARMS; do
    for i in 1 2 3 4 5 6 7 8 9 10; do [ -s "$RUN/pids/$a.pid" ] && break; sleep 0.5; done
    if [ -s "$RUN/pids/$a.pid" ]; then ok "$a 띄움 (pid $(cut -d' ' -f1 < "$RUN/pids/$a.pid")) · 로그 logs/$a.log"; else bad "$a pid 파일이 안 생김 — 로그 logs/$a.log"; fi
  done
  echo "[K02F start] 두 팔 · 끝 어림 2–2.5 h [추정 · 12-07 hit2 실측 2.3 h (12 동시)] · 보기: watch -n 60 bash $(tilde "$RUN")/k02f.sh status"
  [ "$BAD" -eq 0 ]
}

cmd_status(){
  local a p st0 now el line step phase fr v total eta pct
  echo "[K02F status] $(date '+%m-%d %H:%M') · $(tilde "$RUN") · 개발 자료 (영상 그림용 · 판정에 쓰지 않음)"
  if [ -d "$RUN/pids" ]; then :; else echo "  · 아직 띄우지 않음 (check → start)"; return 0; fi
  for a in $ARMS; do
    if [ -s "$RUN/pids/$a.pid" ]; then :; else echo "  $a  띄우지 않음"; continue; fi
    read -r p st0 < "$RUN/pids/$a.pid"
    total=$(expected_of "$a" | cut -d' ' -f3)
    now=$(date +%s)
    el=$((now - ${st0:-$now}))
    line=$(tail -c 8192 "$RUN/out/$a/trace.csv" 2> /dev/null | tr -d '\r' | awk -F, 'NF == 18 {l = $1 " " $3} END {print l}')
    step=""; phase=""
    read -r step phase <<< "$line"
    fr=$(ls "$RUN/out/$a.frames" 2> /dev/null | grep -c '^f_.*\.npz$')
    if alive "$p"; then
      eta="?"; pct="?"
      case "$step" in ''|*[^0-9]*) ;; *)
        if [ "$step" -gt 0 ] && [ -n "$total" ] && [ "$total" -gt "$step" ]; then
          eta=$(hm $((el * (total - step) / step))); pct="$((100 * step / total)) %"
        fi;;
      esac
      echo "  $a  도는 중 (pid $p) · step ${step:-?} / ${total:-?} ($pct) ${phase:-} · 프레임 $fr · 경과 $(hm "$el") · 남은 어림 $eta"
    else
      v=$(cat "$RUN/out/$a.receipt.verdict" 2> /dev/null)
      if [ -n "$v" ]; then
        echo "  $a  끝 · step ${step:-?} / ${total:-?} · 프레임 $fr · $v"
      else
        echo "  $a  ⛔ 멈춤 (pid $p 없음 · 영수증 없음) · step ${step:-?} · 로그 = tail -n 20 $(tilde "$RUN")/logs/$a.log"
      fi
    fi
  done
}

cmd_verify(){
  local a v o r
  echo "[K02F verify] 새 trace.csv (18 열 · 모든 행) = 12-07 원본 trace.csv ?"
  for a in $ARMS; do
    v=$(cat "$RUN/out/$a.receipt.verdict" 2> /dev/null)
    if [ -z "$v" ]; then echo "  $a  아직 끝나지 않음 (영수증 없음)"; continue; fi
    o=$(orig_for "$a")
    if [ -n "$o" ] && [ -s "$RUN/out/$a/trace.csv" ]; then
      r=$("$PY" -I -B "$TOOLPY" compare --new "$RUN/out/$a/trace.csv" --orig "$o" 2>&1 | tail -n 1)
      echo "  $a  원본과 칸마다: $r"
    else
      echo "  $a  원본 trace 없음 → 영수증 (sha256 · 12-07 기록) 로: $v"
    fi
  done
}

cmd_collect(){
  local a t f
  for a in $ARMS; do
    if [ -s "$RUN/out/$a.receipt.verdict" ]; then :; else echo "[K02F collect] ⛔ $a 아직 끝나지 않음 — 둘 다 끝난 뒤"; return 1; fi
  done
  mkdir -p "$RUN/return_logs"
  for f in "$RUN"/logs/*.log; do sed "s#$HOME#~#g" "$f" > "$RUN/return_logs/$(basename "$f")"; done
  t=$HOME/k02ul_frames_20261208_return.tgz
  tar -czf "$t" -C "$RUN" out return_logs smoke check_ok k02ul_frames.py k02f.sh
  echo "[K02F collect] 가져올 것 = ~/k02ul_frames_20261208_return.tgz · $(du -h "$t" | cut -f1) · sha256 $(sha256sum < "$t" | cut -c1-64)"
  echo "  연구실 PC 에서: scp <hit2>:k02ul_frames_20261208_return.tgz <DL>/ && sha256sum <DL>/k02ul_frames_20261208_return.tgz   # 위 sha256 와 대조"
}

case "${1:-}" in
  check) cmd_check;;
  start) cmd_start;;
  status) cmd_status;;
  verify) cmd_verify;;
  collect) cmd_collect;;
  *) sed -n '2,7p' "$0"; exit 2;;
esac
