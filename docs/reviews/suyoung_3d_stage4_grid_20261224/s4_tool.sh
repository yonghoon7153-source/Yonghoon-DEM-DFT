# s4_tool.sh — 수영 3D 단계 ④ AM 하중 몫과 격자 (점검 · 제출 · 보기 · 거두기) · 개발 자료 · physics_result false
#   bash ~/@@DIR@@/s4_tool.sh check                 점검만 (제출 안 함)
#   bash ~/@@DIR@@/s4_tool.sh start <항복>           1저자의 GO 뒤에만.  <항복> = 단계 ③ 에서 정한 값 (마찰 0.5 · GPa) 을 직접 적는다.  점검을 다시 하고 다 통과할 때만 제출 — 카드 하나로
#                                                   (start <항복> 2 · start <항복> 3 = 둘 · 셋) · 끊긴 뒤에도 같은 줄 (멈춘 데서 이어 간다)
#   watch -n 60 bash ~/@@DIR@@/s4_tool.sh status    보기
#   bash ~/@@DIR@@/s4_tool.sh collect               끝난 뒤 묶음 하나 (도는 중에 중간 것을 보내려면 collect partial)
#   bash ~/@@DIR@@/s4_tool.sh stop                  우리 잡만: 기다리는 것은 지우고 도는 것에는 SIGTERM (상태를 저장하고 끝남) · stop 2 = 둘째 줄만
#   다른 잡이 큐에 있어도 막지 않는다 (자리가 없으면 우리 잡이 큐에서 기다린다) · 이름이 @@JOBNAME@@_ 로 시작하지 않는 잡은 건드리지 않는다
#   주소 · 포트 · 계정 · 노드 이름은 어디에도 찍지 않는다 · 실행 폴더의 s3_run.py = 단계 ③ 의 실행기를 빌려 쓰는 단계 ④ 의 입구
RUN=$(cd "$(dirname "$0")" && pwd)
JOBNAME=@@JOBNAME@@
PY=$HOME/gpu-venv/bin/python
PART=rtx3090
CPU_EACH=20
QOS_GPU_MAX=5
TIME_S=@@TIME_S@@
DISK_GB=@@DISK_GB@@
SAID='@@SAID@@'
END_ON_PAPER='2027-01-02 00:00:00 +0900'
COMMIT=@@COMMIT@@
CODE_TGZ=@@CODE_TGZ@@
CODE_TGZ_SHA256=@@CODE_TGZ_SHA256@@
export TI_SKIP_VERSION_CHECK=ON PYTHONDONTWRITEBYTECODE=1
BAD=0
ok(){ echo "  ✅ $*"; }
bad(){ echo "  ⛔ $*"; BAD=$((BAD + 1)); }
links_of(){ case "$1" in 1) echo @@LINKS1@@;; 2) echo @@LINKS2@@;; *) echo @@LINKS3@@;; esac; }

code_pins(){
  cat <<'S4_PINS'
@@PINS@@
S4_PINS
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

tell_date(){  # 알리기만 한다.  막지도 줄이지도 않는다: 배정은 그때마다 연장된다 (1저자 12-24) · $1 = 이어 거는 잡의 수
  local now end
  now=$(date +%s)
  end=$(date -d "$END_ON_PAPER" +%s 2> /dev/null)
  case "$end" in ''|*[^0-9]*) return;; esac
  if [ $((now + $1 * TIME_S)) -gt "$end" ]; then echo "  · 이어 거는 잡 $1 개가 시간을 다 쓰면 서류에 적힌 배정 끝 (2027-01-02) 을 넘는다 — 그때마다 연장되므로 막지 않는다 · 연장됐는지만 본다"; fi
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
none_running(){ printf '%s\n' "$Q" | awk -F'|' -v ours="^@@JOBNAME@@_" '$2 ~ ours {n++; if ($3 == "PENDING") w++} END {exit n > w ? 1 : 0}'; }
ours_there(){ printf '%s\n' "$Q" | awk -F'|' -v ours="^@@JOBNAME@@_" '$2 ~ ours {f = 1} END {exit f ? 0 : 1}'; }

chk_yield(){  # 항복은 단계 ③ 이 채운다
  local y
  y=$(grep '^ "yield_gpa": ' "$RUN/plan.json" 2> /dev/null)
  case "$y" in
    '') bad "계획에 항복 줄이 없음";;
    *'"mu05": null'*) bad "항복이 비어 있음 — 단계 ③ 의 값이 정해진 뒤 세션이 다시 만든 블록을 붙인다 (다른 줄이 모두 ✅ 면 붙이기와 서버는 괜찮다)";;
    *) ok "항복이 채워져 있음 (단계 ③ 에서 온 값)";;
  esac
}

tell_queue(){  # 알리기만 한다.  막지 않는다: 자리가 없으면 우리 잡이 큐에서 기다린다
  printf '%s\n' "$Q" | awk -F'|' -v ours="^@@JOBNAME@@_" -v most="$QOS_GPU_MAX" '
    NF >= 7 {
      g = 0; s = $7
      if (match(s, /gpu(:[A-Za-z0-9_.-]+)?[:=][0-9]+/)) { t = substr(s, RSTART, RLENGTH); sub(/.*[:=]/, "", t); g = t + 0 }
      nn = $6 + 0; if (nn < 1) nn = 1
      N[($2 ~ ours ? "ours" : "other") ($3 == "RUNNING" ? "run" : "wait")] += g * nn
    }
    END { printf "  · 이 계정의 카드 — 다른 잡: %d 장 도는 중 · %d 장 몫 기다림 / 우리 잡: %d 장 도는 중 (한도 %d 장 · 넘는 것은 큐에서 기다린다)\n", N["otherrun"], N["otherwait"], N["oursrun"], most }'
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

run_checks(){  # $1 = 카드 몇 장으로
  echo "--- 점검 · 단계 ④ · 카드 $1 장으로 · 잡마다 한 장 · 시간 한도 $((TIME_S / 3600)) 시간 ---"
  echo "$SAID"
  mkdir -p "$RUN/logs"
  chk_yield
  chk_code
  chk_venv
  chk_disk
  read_queue || return
  tell_queue
  tell_cards
  tell_date "$(links_of "$1")"
}

do_check(){
  run_checks 1
  if [ "$BAD" = 0 ]; then
    echo "✅ 점검 모두 통과 — 아직 아무것도 내지 않았다.  1저자의 GO 뒤에 내는 줄 (카드 하나 · 둘이면 끝에 2): bash ~/@@DIR@@/s4_tool.sh start <항복>"
    echo "   <항복> 자리에 단계 ③ 에서 정한 값 (마찰 0.5 · GPa) 을 직접 적는다 — 이 블록의 값과 다르면 내지 않는다"
    return 0
  fi
  echo "⛔ 점검 $BAD 개 실패 — 내지 않음"
  return 1
}

over(){ "$PY" -B "$RUN/s3_run.py" over > "$RUN/.over" 2>&1; }  # 0 = 끝났다 · 7 = 남은 런이 있다 · 그 밖 = 읽지 못함

do_start(){  # 줄마다 잡 여럿을 이어 건다 (앞 잡이 어떻게 끝나든 다음이 시작한다).  무엇을 돌지는 잡이 그때그때 공유 폴더에서 집는다
  local J k n W said=${1:-} cards=${2:-1} sent=0
  case "$cards" in 1|2|3) ;; *) echo "⛔ 카드 수는 1 · 2 · 3 가운데 하나"; return 2;; esac
  run_checks "$cards"
  if [ "$BAD" = 0 ]; then :; else echo "⛔ 점검 $BAD 개 실패 — 내지 않음"; return 1; fi
  "$PY" -B "$RUN/s3_run.py" word "$said" || return 1
  over
  case "$?" in
    0) echo "낼 것이 없음 — 끝: $(cat "$RUN/.over")"; echo "묶기: bash ~/@@DIR@@/s4_tool.sh collect"; return 1;;
    7) ;;
    *) cat "$RUN/.over"; echo "⛔ 남은 일을 읽지 못함 — 내지 않음"; return 1;;
  esac
  for k in $(seq 1 "$cards"); do
    if in_queue "${JOBNAME}_$k"; then echo "  · ${JOBNAME}_$k: 이미 큐에 있음 — 그대로 둠"; continue; fi
    W=
    for n in $(seq 1 "$(links_of "$cards")"); do
      J=$(cd "$RUN" && sbatch --parsable ${W:+--dependency=afterany:$W} --job-name="${JOBNAME}_$k" s4_job.sh "$k" 2> "$RUN/.sbatch_err")
      J=${J%%;*}
      case "$J" in ''|*[^0-9]*) echo "⛔ sbatch 실패 (줄 $k 의 $n 번째): $(tail -1 "$RUN/.sbatch_err" 2> /dev/null)"; echo "   이미 건 $sent 개는 그대로 간다 · 까닭을 본 뒤 같은 start 줄을 다시"; return 1;; esac
      echo "$J $k $(date -u '+%FT%TZ') ${W:--}" >> "$RUN/jobs.txt"
      sent=$((sent + 1))
      if [ "$n" = 1 ]; then echo "✅ 냄: job $J (${JOBNAME}_$k)"; else echo "     이어서 job $J (job $W 다음 · 앞에서 다 끝나면 바로 끝난다)"; fi
      W=$J
    done
  done
  if [ "$sent" = 0 ]; then echo "새로 낸 것 없음 — 모두 이미 큐에 있다"; return 1; fi
  echo "보기: watch -n 60 bash ~/@@DIR@@/s4_tool.sh status"
}

do_status(){
  local k
  echo "단계 ④ AM 하중 몫과 격자 · $(date '+%m-%d %H:%M:%S') · 개발 자료"
  BAD=0
  if read_queue; then
    for k in 1 2 3; do
      if in_queue "${JOBNAME}_$k"; then
        squeue -h -u "$USER" -n "${JOBNAME}_$k" -o '%i %T %M %l %r' 2> /dev/null | awk -v k="$k" '
          $2 == "RUNNING" {printf "  카드 줄 %s · job %s 도는 중 %s / 한도 %s\n", k, $1, $3, $4; next}
          {w[++n] = $1; why = $5}
          END {if (n) printf "  카드 줄 %s · 기다리는 잡 %d 개 (%s)\n", k, n, why == "Dependency" ? "앞 잡 다음" : why}'
      fi
    done
    if ours_there; then :; else echo "  큐에 우리 잡 없음 (아래에 남은 것이 있으면 같은 start 줄)"; fi
  fi
  "$PY" -B "$RUN/s3_run.py" status
}

do_collect(){
  local ids target
  read_queue || return 1
  if [ "${1:-}" = partial ]; then :; elif ours_there; then
    over
    if [ "$?" = 0 ] && none_running; then
      echo "끝났고 도는 것이 없다 → 뒤에 걸려 있던 빈 잡을 지운다"
      drop_waiting
    else echo "⛔ 우리 잡이 아직 큐에 있음 — 끝난 뒤 collect (중간 것을 보내려면 collect partial)"; return 1; fi
  fi
  if [ -s "$RUN/jobs.txt" ]; then :; else echo "⛔ 낸 기록이 없음 (jobs.txt)"; return 1; fi
  ids=$(cut -d' ' -f1 "$RUN/jobs.txt" | paste -sd, -)
  sacct -j "$ids" -n -X -P -o JobID,JobName,State,Elapsed,ExitCode,Submit,Start,End,AllocTRES > "$RUN/sacct.txt" 2> /dev/null
  target=$RUN/stage4_return.tgz
  if [ "${1:-}" = partial ]; then target=$RUN/stage4_return_partial.tgz; "$PY" -B "$RUN/s3_run.py" pack "$target" --partial; else "$PY" -B "$RUN/s3_run.py" pack "$target"; fi || { echo "⛔ 묶지 않음 (덜 끝났으면 같은 start 줄로 이어 가거나 collect partial)"; return 1; }
  echo "✅ 가져올 묶음 하나: ~/@@DIR@@/$(basename "$target")"
}

state_of_job(){  # $1 번호 $2 줄 → 큐에 있는 우리 잡의 상태 (번호와 이름이 둘 다 맞을 때만)
  printf '%s\n' "$Q" | awk -F'|' -v i="$1" -v n="${JOBNAME}_$2" '$1 == i && $2 == n {print $3}'
}

drop_waiting(){  # 우리 잡 가운데 아직 시작하지 않은 것 ($1 = 한 줄만)
  local id k rest only=${1:-}
  while read -r id k rest; do
    if [ -n "$only" ] && [ "$k" = "$only" ] || [ -z "$only" ]; then
      if [ "$(state_of_job "$id" "$k")" = PENDING ]; then scancel --state=PENDING "$id" && echo "지움 (시작 전): job $id (줄 $k)"; fi
    fi
  done < "$RUN/jobs.txt"
}

do_stop(){
  local id k rest only=${1:-}
  read_queue || return 1
  if [ -s "$RUN/jobs.txt" ]; then :; else echo "낸 기록이 없음 (jobs.txt)"; return 1; fi
  drop_waiting "$only"                   # 기다리는 것부터: 앞 잡이 끝나면 곧바로 시작하기 때문이다
  while read -r id k rest; do
    if [ -n "$only" ] && [ "$k" = "$only" ] || [ -z "$only" ]; then
      if [ "$(state_of_job "$id" "$k")" = RUNNING ]; then scancel --batch --signal=TERM "$id" && echo "SIGTERM 보냄: job $id (줄 $k) — 상태를 저장하고 끝난다 (1 분쯤)"; fi
    fi
  done < "$RUN/jobs.txt"
}

case "${1:-}" in
  check) do_check;;
  start) do_start "${2:-}" "${3:-}";;
  status) do_status;;
  collect) do_collect "${2:-}";;
  stop) do_stop "${2:-}";;
  *) echo "쓰는 법: bash ~/@@DIR@@/s4_tool.sh check | start <항복> [1|2|3] | status | collect [partial] | stop [1|2|3]"; exit 2;;
esac
