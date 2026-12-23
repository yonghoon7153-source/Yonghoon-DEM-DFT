# gpu2_tool.sh — 수영 3D 엔진 v2 · GPU 단계 ② 블록 @@STAGE@@ (점검 · 제출 · 보기 · 거두기) · 개발 자료 · physics_result false
#   bash ~/@@DIR@@/gpu2_tool.sh check                 점검만 (제출 안 함)
#   bash ~/@@DIR@@/gpu2_tool.sh start                 점검을 다시 하고 다 통과할 때만 제출 — 남은 잡을 두 줄로 건다 (동시에 많아야 카드 둘) · 끊긴 뒤에도 같은 줄 (멈춘 데서 이어 간다)
#   watch -n 30 bash ~/@@DIR@@/gpu2_tool.sh status    보기
#   bash ~/@@DIR@@/gpu2_tool.sh collect               끝난 뒤 묶음 하나 (덜 끝났으면 collect partial)
#   bash ~/@@DIR@@/gpu2_tool.sh stop                  우리 잡만: 기다리는 것은 지우고 도는 것에는 SIGTERM (상태를 저장하고 끝남)
#   다른 잡이 큐에 있어도 막지 않는다 (자리가 없으면 우리 잡이 큐에서 기다린다) · 이름이 @@JOBNAME@@_ 로 시작하지 않는 잡은 건드리지 않는다
#   주소 · 포트 · 계정 · 노드 이름은 어디에도 찍지 않는다
RUN=$(cd "$(dirname "$0")" && pwd)
STAGE=@@STAGE@@
JOBNAME=@@JOBNAME@@
LANES="@@LANES@@"
PY=$HOME/gpu-venv/bin/python
PART=rtx3090
CPU_EACH=20
QOS_GPU_MAX=5
TIME_S=@@TIME_S@@
DISK_GB=@@DISK_GB@@
SAID='@@SAID@@'
TIMES='@@TIMES@@'
DEADLINE='2027-01-02 00:00:00 +0900'
COMMIT=@@COMMIT@@
CODE_TGZ=@@CODE_TGZ@@
CODE_TGZ_SHA256=@@CODE_TGZ_SHA256@@
export TI_SKIP_VERSION_CHECK=ON PYTHONDONTWRITEBYTECODE=1
BAD=0
RETRY=
ok(){ echo "  ✅ $*"; }
bad(){ echo "  ⛔ $*"; BAD=$((BAD + 1)); }
name_of(){ if [ "$LANES" = "$1" ]; then echo "$JOBNAME"; else echo "${JOBNAME}_$1"; fi; }

code_pins(){
  cat <<'GPU2_PINS'
@@PINS@@
GPU2_PINS
}

pins_ok(){ (cd "$RUN/code" 2> /dev/null && code_pins | sha256sum -c --quiet - > /dev/null 2>&1); }

chk_code(){
  local repo sum path t
  if pins_ok; then ok "코드 $(code_pins | wc -l) 파일 지문 = 정해 둔 커밋"; return; fi
  for t in "$RUN/$CODE_TGZ" "$HOME/$CODE_TGZ"; do
    if [ -s "$t" ] && [ "$(sha256sum < "$t" | cut -c1-64)" = "$CODE_TGZ_SHA256" ]; then
      rm -rf "$RUN/code"
      mkdir -p "$RUN/code"
      tar -xzf "$t" -C "$RUN/code"
      if pins_ok; then ok "코드 묶음 $CODE_TGZ 를 풂 · 지문 맞음"; return; fi
    fi
  done
  repo=$(cat "$RUN/code_source.txt" 2> /dev/null)
  case "$repo" in
    ''|*'<'*) bad "코드가 없음 — 블록 둘째 줄의 저장소 이름을 채우거나, 세션이 드린 $CODE_TGZ 를 홈에 올린 뒤 check 를 다시"; return;;
  esac
  while read -r sum path; do
    mkdir -p "$RUN/code/$(dirname "$path")"
    curl -fsSL --retry 3 --max-time 120 -o "$RUN/code/$path" "https://raw.githubusercontent.com/$repo/$COMMIT/$path" || { bad "공개 저장소에서 못 받음: $path"; return; }
  done <<< "$(code_pins)"
  if pins_ok; then ok "공개 저장소의 정해 둔 커밋에서 코드를 받음 · 지문 맞음"; else bad "받은 코드의 지문이 다름 — 바꾸지 말고 세션에 알리기"; fi
}

chk_venv(){
  local V T P N I
  if [ -x "$PY" ]; then :; else bad "~/gpu-venv/bin/python 없음"; return; fi
  V=$("$PY" -c 'import importlib.metadata as m, sys; print("GPU2_VERSIONS %d.%d.%d %s %s" % (sys.version_info[0], sys.version_info[1], sys.version_info[2], m.version("numpy"), m.version("taichi")))' 2> /dev/null | grep '^GPU2_VERSIONS ' | tail -1)
  read -r T P N I <<< "$V"
  case "${P:-}" in @@PYTHON@@.*) ;; *) bad "python 판 다름 (${P:-없음} · 기대 @@PYTHON@@.x)"; return;; esac
  if [ "${N:-}" = @@NUMPY@@ ] && [ "${I:-}" = @@TAICHI@@ ]; then ok "gpu-venv python $P · numpy $N · taichi $I"; else bad "판 다름 (numpy ${N:-없음} · taichi ${I:-없음} · 기대 @@NUMPY@@ · @@TAICHI@@)"; fi
}

chk_deadline(){
  local now dl
  now=$(date +%s)
  dl=$(date -d "$DEADLINE" +%s 2> /dev/null)
  case "$dl" in ''|*[^0-9]*) bad "배정 끝 시각을 계산하지 못함"; return;; esac
  if [ $((now + 2 * TIME_S)) -le "$dl" ]; then ok "지금 + 시간 한도 둘 (잡이 둘씩 이어진다) < 배정 끝 (2027-01-02 00:00 KST)"; else bad "지금 + 시간 한도 둘이 배정 끝 (2027-01-02 00:00 KST) 을 넘음"; fi
}

chk_disk(){
  local free
  free=$(df -Pk "$RUN" 2> /dev/null | awk 'NR == 2 {print int($4 / 1048576)}')
  case "$free" in ''|*[^0-9]*) bad "디스크 여유를 못 읽음"; return;; esac
  if [ "$free" -ge "$DISK_GB" ]; then ok "디스크 여유 $free GB >= $DISK_GB GB"; else bad "디스크 여유 $free GB < $DISK_GB GB"; fi
}

read_queue(){  # Q = 우리 계정의 큐 · 실패하면 빈 것으로 읽지 않는다
  Q=$(squeue -h -u "$USER" -o '%i|%j|%T|%q|%C|%D|%b' 2> /dev/null)
  if [ "$?" = 0 ]; then return 0; fi
  bad "squeue 실패 — 큐를 빈 것으로 읽지 않음"
  return 1
}
in_queue(){ printf '%s\n' "$Q" | awk -F'|' -v n="$1" '$2 == n {f = 1} END {exit f ? 0 : 1}'; }

tell_queue(){  # 알리기만 한다.  막지 않는다: 자리가 없으면 우리 잡이 큐에서 기다린다
  printf '%s\n' "$Q" | awk -F'|' -v ours="^@@JOBNAME@@_" -v most="$QOS_GPU_MAX" '
    NF >= 7 {
      g = 0; s = $7
      if (match(s, /gpu(:[A-Za-z0-9_.-]+)?[:=][0-9]+/)) { t = substr(s, RSTART, RLENGTH); sub(/.*[:=]/, "", t); g = t + 0 }
      nn = $6 + 0; if (nn < 1) nn = 1
      N[($2 ~ ours ? "ours" : "other") ($3 == "RUNNING" ? "run" : "wait")] += g * nn
    }
    END { printf "  · 이 계정의 카드 — 다른 잡: %d 장 도는 중 · %d 장 몫 기다림 / 우리 잡: %d 장 도는 중 · %d 장 몫 기다림 (한도 %d 장 · 넘는 것은 큐에서 기다린다)\n", N["otherrun"], N["otherwait"], N["oursrun"], N["ourswait"], most }'
}

tell_cards(){
  local S
  S=$(sinfo -h -N -p "$PART" -O 'NodeList:40,StateCompact:16,CPUsState:24,Gres:48,GresUsed:64' 2> /dev/null)
  if [ "$?" = 0 ]; then :; else echo "  · 빈 카드는 읽지 못함 (sinfo 실패 · 막지 않음)"; return; fi
  printf '%s\n' "$S" | awk -v nc="$CPU_EACH" '
    NF >= 5 {
      n++; split($3, c, "/"); idle = c[2] + 0
      tot = 0; if (match($4, /gpu(:[A-Za-z0-9_.-]+)?:[0-9]+/)) { t = substr($4, RSTART, RLENGTH); sub(/.*:/, "", t); tot = t + 0 }
      used = 0; if (match($5, /gpu(:[A-Za-z0-9_.-]+)?:[0-9]+/)) { t = substr($5, RSTART, RLENGTH); sub(/.*:/, "", t); used = t + 0 }
      free = ($2 == "idle" || $2 == "mix") ? tot - used : 0
      room = int(idle / nc); if (free > room) free = room
      F += free
    }
    END { printf "  · 지금 쓸 수 있는 RTX 3090 %d 장 (노드 %d 개) — 없으면 큐에서 기다린다\n", F + 0, n }'
}

to_do(){  # 덜 끝난 줄 가운데 (고르면 그 안에서) 큐에 없는 것
  local open lane pick
  open=$("$PY" -B "$RUN/gpu2_run.py" lanes $RETRY) || return 1
  pick=" ${*:-$LANES} "
  TODO=
  for lane in $open; do
    case "$pick" in *" $lane "*) ;; *) continue;; esac
    if in_queue "$(name_of "$lane")"; then echo "  · $(name_of "$lane"): 같은 이름 잡이 이미 큐에 있음 — 내지 않음"; else TODO="$TODO $lane"; fi
  done
}

run_checks(){
  echo "--- 점검 · 블록 $STAGE · 카드 한 장짜리 잡 · 시간 한도 $((TIME_S / 3600)) 시간 ---"
  if [ -n "$SAID" ]; then echo "$SAID"; echo "$TIMES"; fi
  mkdir -p "$RUN/logs"
  chk_code
  chk_venv
  chk_deadline
  chk_disk
  read_queue || return
  if [ "$BAD" = 0 ]; then to_do "$@" || bad "남은 일을 읽지 못함"; fi
  tell_queue
  tell_cards
}

do_check(){
  run_checks
  if [ "$BAD" = 0 ]; then
    echo "✅ 점검 모두 통과 — 아직 아무것도 내지 않았다.  내는 줄: bash ~/@@DIR@@/gpu2_tool.sh start"
    return 0
  fi
  echo "⛔ 점검 $BAD 개 실패 — 내지 않음"
  return 1
}

ours_in_queue(){  # 큐에 있는 우리 잡의 번호, 낸 차례대로
  local lane
  for lane in $LANES; do printf '%s\n' "$Q" | awk -F'|' -v n="$(name_of "$lane")" '$2 == n {print $1}'; done | sort -n
}

ends_of_lines(){  # 그 가운데 뒤에 이어진 것이 없는 것 = 줄의 끝 (jobs.txt 의 다섯째 칸 = 그 잡이 기다리는 잡)
  ours_in_queue | awk -v f="$RUN/jobs.txt" '
    { here[$1] = 1; id[++n] = $1 }
    END {
      while ((getline line < f) > 0) { split(line, c, " "); if ((c[1] in here) && (c[5] in here)) followed[c[5]] = 1 }
      for (i = 1; i <= n; i++) if (id[i] in followed) continue; else print id[i]
    }'
}

do_start(){  # 두 줄로 건다: 줄마다 앞 잡이 끝나야 (어떻게 끝나든) 다음이 시작한다 → 동시에 많아야 카드 둘
  local J lane a W n=0 pick= last0= last1=
  for a in "$@"; do
    case "$a" in
      retry) RETRY=--retry;;
      *) case " $LANES " in *" $a "*) pick="$pick $a";; *) echo "⛔ 모르는 말: $a (줄 이름 = $LANES)"; return 2;; esac;;
    esac
  done
  run_checks $pick
  if [ "$BAD" = 0 ]; then :; else echo "⛔ 점검 $BAD 개 실패 — 내지 않음"; return 1; fi
  if [ -n "${TODO# }" ]; then :; else echo "낼 것이 없음 (끝났거나 큐에 있음) — status 로 보기 · 끝났으면 collect"; return 1; fi
  set -- $(ends_of_lines)                # 이미 걸린 우리 잡이 있으면 그 줄의 끝에 잇는다 · 한 줄만 있으면 첫 잡은 새 줄로 (바로 시작)
  if [ "$#" -ge 2 ]; then shift $(($# - 2)); last0=$1; last1=$2; elif [ "$#" = 1 ]; then last1=$1; fi
  for lane in $TODO; do
    if [ $((n % 2)) = 0 ]; then W=$last0; else W=$last1; fi
    J=$(cd "$RUN" && sbatch --parsable ${W:+--dependency=afterany:$W} --job-name="$(name_of "$lane")" gpu2_job.sh "$lane" $RETRY 2> "$RUN/.sbatch_err")
    J=${J%%;*}
    case "$J" in ''|*[^0-9]*) echo "⛔ sbatch 실패 ($lane): $(tail -1 "$RUN/.sbatch_err" 2> /dev/null)"; echo "   이미 건 $n 개는 그대로 간다 · 까닭을 본 뒤 같은 start 줄로 나머지를 건다"; return 1;; esac
    echo "$J $lane $(date -u '+%FT%TZ') ${RETRY:-start} ${W:--}" >> "$RUN/jobs.txt"
    echo "✅ 냄: job $J ($(name_of "$lane"))${W:+ · job $W 다음에 시작}"
    if [ $((n % 2)) = 0 ]; then last0=$J; else last1=$J; fi
    n=$((n + 1))
  done
  echo "보기: watch -n 30 bash ~/@@DIR@@/gpu2_tool.sh status"
  echo "@@LOOK@@"
}

do_status(){
  local lane
  echo "블록 $STAGE · $(date '+%m-%d %H:%M:%S')"
  BAD=0
  if read_queue; then
    for lane in $LANES; do
      if in_queue "$(name_of "$lane")"; then squeue -h -u "$USER" -n "$(name_of "$lane")" -o '  큐    %i %j %T %M / %l %r' 2> /dev/null
      else echo "  큐    $(name_of "$lane") 없음 (끝났거나 끊김 — 아래에 남은 것이 있으면 같은 start 줄)"; fi
    done
  fi
  "$PY" -B "$RUN/gpu2_run.py" status
}

do_collect(){
  local lane ids target
  read_queue || return 1
  for lane in $LANES; do
    if in_queue "$(name_of "$lane")"; then echo "⛔ $(name_of "$lane") 이 아직 큐에 있음 — 끝난 뒤 collect"; return 1; fi
  done
  if [ -s "$RUN/jobs.txt" ]; then :; else echo "⛔ 낸 기록이 없음 (jobs.txt)"; return 1; fi
  ids=$(cut -d' ' -f1 "$RUN/jobs.txt" | paste -sd, -)
  sacct -j "$ids" -n -X -P -o JobID,JobName,State,Elapsed,ExitCode,Submit,Start,End,AllocTRES > "$RUN/sacct.txt" 2> /dev/null
  target=$RUN/gpu2_b${STAGE}_return.tgz
  if [ "${1:-}" = partial ]; then "$PY" -B "$RUN/gpu2_run.py" pack "$target" --partial; else "$PY" -B "$RUN/gpu2_run.py" pack "$target"; fi || { echo "⛔ 묶지 않음 (덜 끝났으면 같은 start 줄로 이어 가거나 collect partial)"; return 1; }
  echo "✅ 가져올 묶음 하나: ~/@@DIR@@/gpu2_b${STAGE}_return.tgz"
}

state_of_job(){  # $1 번호 $2 줄 이름 → 큐에 있는 우리 잡의 상태 (번호와 이름이 둘 다 맞을 때만)
  printf '%s\n' "$Q" | awk -F'|' -v i="$1" -v n="$(name_of "$2")" '$1 == i && $2 == n {print $3}'
}

do_stop(){
  local id lane rest
  read_queue || return 1
  if [ -s "$RUN/jobs.txt" ]; then :; else echo "낸 기록이 없음 (jobs.txt)"; return 1; fi
  while read -r id lane rest; do         # 기다리는 것부터: 앞 잡이 끝나면 곧바로 시작하기 때문이다
    if [ "$(state_of_job "$id" "$lane")" = PENDING ]; then scancel --state=PENDING "$id" && echo "지움 (시작 전): job $id ($lane)"; fi
  done < "$RUN/jobs.txt"
  while read -r id lane rest; do
    if [ "$(state_of_job "$id" "$lane")" = RUNNING ]; then scancel --batch --signal=TERM "$id" && echo "SIGTERM 보냄: job $id ($lane) — 상태를 저장하고 끝난다 (1 분쯤)"; fi
  done < "$RUN/jobs.txt"
}

case "${1:-}" in
  check) do_check;;
  start) shift; do_start "$@";;
  status) do_status;;
  collect) do_collect "${2:-}";;
  stop) do_stop;;
  *) echo "쓰는 법: bash ~/@@DIR@@/gpu2_tool.sh check | start | status | collect [partial] | stop"; exit 2;;
esac
