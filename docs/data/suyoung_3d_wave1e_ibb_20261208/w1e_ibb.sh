# w1e_ibb.sh — 수영 3D Wave 1E · ibb 도구 (사전 점검 · 제출 · 감시 · 회수) · 개발 자료 · GPU 첫 실행
#   bash ~/suyoung3d_w1e_20261208/w1e_ibb.sh check            사전 점검만 (제출 안 함)
#   bash ~/suyoung3d_w1e_20261208/w1e_ibb.sh start            점검을 다시 하고 다 통과할 때만 sbatch (출력이 이미 있으면 멈춤)
#   bash ~/suyoung3d_w1e_20261208/w1e_ibb.sh resume           같은 폴더에서 다시 제출 (done 표지가 있는 팔은 잡이 건너뜀)
#   watch -n 30 bash ~/suyoung3d_w1e_20261208/w1e_ibb.sh watch      이 잡만 감시
#   bash ~/suyoung3d_w1e_20261208/w1e_ibb.sh status           한 번 보기 (sacct 포함)
#   bash ~/suyoung3d_w1e_20261208/w1e_ibb.sh collect [partial]  끝난 뒤 가져올 묶음 + npz ①②③④ 목록
#   계획 = docs/data/suyoung_3d_wave1e_ibb_20261208/plan.json · 주소 · 포트 · 계정 · 노드 이름은 어디에도 찍지 않는다
RUN=$(cd "$(dirname "$0")" && pwd)
JOBNAME=w1e_full
OUT=out_wave1e_d84db0237_ibb
PY=$HOME/gpu-venv/bin/python
PART=rtx3090
QOS=rtx3090-5
NEED_GPU=3
NEED_CPU=60
QOS_GPU_MAX=5
QOS_CPU_MAX=100
TIME_S=68400
DEADLINE='2027-01-02 00:00:00 +0900'
EXP_NUMPY=1.26.4
EXP_TAICHI=1.7.3
BUNDLE=w1e_code_d84db0237.tgz
ARMS="w1e_m3_mu25_v0025_8c_s101 w1e_m3_mu25_v00125_8c_s101 w1e_m3_mu25_v0025_10c_s101 w1e_m3_mu25_v0025_8c_sh05 w1e_m3_mu25_v0025_8c_s202 w1e_m3_mu25_v0025_8c_s303 w1e_m3_mu25_v0025_6c_s101 w1e_m3_mu00_v0025_8c_s101"
NPZ_BACK="w1e_m3_mu25_v0025_8c_s101 w1e_m3_mu25_v00125_8c_s101 w1e_m3_mu25_v0025_10c_s101 w1e_m3_mu25_v0025_8c_sh05"
BAD=0
ok(){ echo "  ✅ $*"; }
bad(){ echo "  ⛔ $*"; BAD=$((BAD + 1)); }

sym(){  # 팔 이름 → 번호 · 어림 (등록 §3 · 추정)
  case "$1" in
    w1e_m3_mu25_v0025_8c_s101)  echo "① 2.35 h";;
    w1e_m3_mu25_v00125_8c_s101) echo "② 5.38 h (탈압이 상한까지 가면 6.98 h)";;
    w1e_m3_mu25_v0025_10c_s101) echo "③ 5.3–5.9 h";;
    w1e_m3_mu25_v0025_8c_sh05)  echo "④ 2.45 h";;
    w1e_m3_mu25_v0025_8c_s202)  echo "⑤ 2.46 h";;
    w1e_m3_mu25_v0025_8c_s303)  echo "⑥ 2.32 h";;
    w1e_m3_mu25_v0025_6c_s101)  echo "⑦ 0.81 h";;
    w1e_m3_mu00_v0025_8c_s101)  echo "⑧ 2.53 h";;
    *) echo "?";;
  esac
}

code_sha(){  # 생산자 = Wave 1D 생산자 (d84db0237) 와 같은 바이트
  cat <<'W1E_SHA_EOF'
3b0b47e4f43c6e4ee92d045eb506896c163aba6cd3edd92d7d1e07526c726107  code/scripts/suyoung_3d_am_benchmark.py
3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22  code/scripts/suyoung_3d_stage4_dev.py
e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a  code/scripts/additives.py
W1E_SHA_EOF
}

chk_files(){
  if [ -s "$RUN/run_wave1e_ibb.sh" ] && bash -n "$RUN/run_wave1e_ibb.sh" 2> /dev/null; then
    ok "잡 파일 run_wave1e_ibb.sh (문법 통과)"
  else
    bad "잡 파일 run_wave1e_ibb.sh 없음 또는 문법 오류"
  fi
  mkdir -p "$RUN/logs" || bad "logs 폴더를 못 만듦"
}

chk_code(){
  if [ -d "$RUN/code/scripts" ]; then
    :
  elif [ -s "$RUN/$BUNDLE" ]; then
    if tar -xzf "$RUN/$BUNDLE" -C "$RUN" code/scripts/suyoung_3d_am_benchmark.py \
        code/scripts/suyoung_3d_stage4_dev.py code/scripts/additives.py; then
      ok "코드 묶음 $BUNDLE 풂"
    else
      bad "코드 묶음 $BUNDLE 을 풀지 못함"; return
    fi
  else
    bad "코드 없음 — code/scripts/ 도 $BUNDLE 도 없음 (README 의 연구실 PC 단계 먼저)"; return
  fi
  if (cd "$RUN" && code_sha | sha256sum -c --quiet - > /dev/null 2>&1); then
    ok "생산자 코드 sha256 3/3 = Wave 1D 생산자 (d84db0237) 와 같은 내용"
  else
    bad "생산자 코드 sha256 다름 — 바꾸지 말고 1저자에게"
  fi
}

chk_venv(){
  local V T PYV NPV TIV
  if [ -x "$PY" ]; then :; else bad "~/gpu-venv/bin/python 없음"; return; fi
  V=$("$PY" -c 'import sys, numpy, taichi; print("W1E_VERSION_PROBE %d.%d.%d %s %s" % (sys.version_info[0], sys.version_info[1], sys.version_info[2], numpy.__version__, ".".join(str(v) for v in taichi.__version__)))' 2> /dev/null | grep '^W1E_VERSION_PROBE ' | tail -1)
  read -r T PYV NPV TIV <<< "$V"
  case "${PYV:-}" in 3.10.*) ;; *) bad "gpu-venv python 판 다름 (${PYV:-없음} · 기대 3.10.x)"; return;; esac
  if [ "${NPV:-}" = "$EXP_NUMPY" ] && [ "${TIV:-}" = "$EXP_TAICHI" ]; then
    ok "gpu-venv python $PYV · numpy $NPV · taichi $TIV (Wave 1D 와 같은 판)"
  else
    bad "gpu-venv 판 다름 (numpy ${NPV:-없음} · taichi ${TIV:-없음} · 기대 $EXP_NUMPY · $EXP_TAICHI)"
  fi
}

chk_deadline(){
  local now dl
  now=$(date +%s)
  dl=$(date -d "$DEADLINE" +%s 2> /dev/null)
  case "$dl" in ''|*[^0-9]*) bad "마감 시각을 계산하지 못함 (date -d)"; return;; esac
  if [ $((now + TIME_S)) -le "$dl" ]; then
    ok "지금 + 19 h (끝 상한 $(date -d "@$((now + TIME_S))" '+%m-%d %H:%M') · 서버 시각) < 2027-01-02 00:00 KST"
  else
    bad "지금 + 19 h 가 2027-01-02 00:00 KST 를 넘음 — 배정 기간 안에 못 끝남"
  fi
}

chk_queue(){  # 같은 이름 잡 · 계정의 GPU (%b) · qos 의 CPU (%C) — squeue 실패 = 빈 큐가 아니다
  local Q rc UG UC
  Q=$(squeue -h -u "$USER" -o '%i|%j|%T|%q|%C|%D|%b' 2> /dev/null)
  rc=$?
  if [ "$rc" = 0 ]; then :; else bad "squeue 실패 (rc $rc) — 큐를 빈 것으로 읽지 않음"; return; fi
  if printf '%s\n' "$Q" | awk -F'|' -v n="$JOBNAME" '$2 == n {f = 1} END {exit f ? 0 : 1}'; then
    bad "같은 이름 잡 ($JOBNAME) 이 큐에 있음"
  else
    ok "같은 이름 잡 ($JOBNAME) 없음"
  fi
  read -r UG UC <<< "$(printf '%s\n' "$Q" | awk -F'|' -v q="$QOS" '
    NF >= 7 {
      g = 0; s = $7
      if (match(s, /gpu(:[A-Za-z0-9_.-]+)?[:=][0-9]+/)) { t = substr(s, RSTART, RLENGTH); sub(/.*[:=]/, "", t); g = t + 0 }
      nn = $6 + 0; if (nn < 1) nn = 1
      G += g * nn
      if ($4 == q) C += $5
    }
    END { print G + 0, C + 0 }')"
  if [ $((UG + NEED_GPU)) -le "$QOS_GPU_MAX" ]; then
    ok "계정 GPU: 큐에 $UG 장 + 이 잡 $NEED_GPU 장 ≤ $QOS_GPU_MAX"
  else
    bad "계정 GPU 자리 없음: 큐에 $UG 장 + 이 잡 $NEED_GPU 장 > $QOS_GPU_MAX (바깥 컴퓨터와 나누기 = 1저자 먼저)"
  fi
  if [ $((UC + NEED_CPU)) -le "$QOS_CPU_MAX" ]; then
    ok "계정 CPU (qos $QOS): 큐에 $UC + 이 잡 $NEED_CPU ≤ $QOS_CPU_MAX"
  else
    bad "계정 CPU 자리 없음 (qos $QOS): 큐에 $UC + 이 잡 $NEED_CPU > $QOS_CPU_MAX"
  fi
}

chk_nodes(){  # 한 노드에 빈 RTX 3090 3 장 + 빈 CPU 60 (노드 이름은 찍지 않는다)
  local S rc R G NN
  S=$(sinfo -h -N -p "$PART" -O 'NodeList:40,StateCompact:16,CPUsState:24,Gres:48,GresUsed:64' 2> /dev/null)
  rc=$?
  if [ "$rc" = 0 ]; then :; else bad "sinfo 실패 (rc $rc) — 빈 장을 확인 못 함"; return; fi
  R=$(printf '%s\n' "$S" | awk -v ng="$NEED_GPU" -v nc="$NEED_CPU" '
    NF >= 5 {
      n++; st = $2; split($3, c, "/"); idle = c[2] + 0
      tot = 0; if (match($4, /gpu(:[A-Za-z0-9_.-]+)?:[0-9]+/)) { t = substr($4, RSTART, RLENGTH); sub(/.*:/, "", t); tot = t + 0 }
      used = 0; if (match($5, /gpu(:[A-Za-z0-9_.-]+)?:[0-9]+/)) { t = substr($5, RSTART, RLENGTH); sub(/.*:/, "", t); used = t + 0 }
      free = tot - used
      good = (st == "idle" || st == "mix") && free >= ng && idle >= nc
      if (good) G++
      printf "     · rtx3090 노드 %d: %s · 빈 GPU %d/%d · 빈 CPU %d%s\n", n, st, free, tot, idle, (good ? " ← 들어감" : "")
    }
    END { printf "GOOD %d %d\n", G + 0, n + 0 }')
  printf '%s\n' "$R" | grep -v '^GOOD '
  read -r T G NN <<< "$(printf '%s\n' "$R" | grep '^GOOD ' | tail -1)"
  if [ "${G:-0}" -ge 1 ]; then
    ok "한 노드에 빈 RTX 3090 ≥ $NEED_GPU 장 + 빈 CPU ≥ $NEED_CPU (그런 노드 $G 곳 · 노드 ${NN:-0} 곳 중)"
  else
    bad "한 노드에 빈 RTX 3090 $NEED_GPU 장 + 빈 CPU $NEED_CPU 이 없음 — 기다렸다가 check 다시"
  fi
}

chk_outputs(){  # $1 = start | resume
  local a d=0 r=0 list=
  for a in $ARMS; do
    if [ -e "$RUN/$OUT/done/$a.done" ]; then d=$((d + 1)); list="$list $a"; fi
    if [ -e "$RUN/$OUT/$a.json" ]; then r=$((r + 1)); fi
  done
  if [ "$1" = start ]; then
    if [ "$d" = 0 ] && [ "$r" = 0 ]; then
      ok "출력 폴더 비어 있음 (새로 시작)"
    else
      bad "출력이 이미 있음 (done 표지 $d · 영수증 $r) — 이어 돌리려면 resume · 새로 하려면 다른 폴더"
    fi
  else
    ok "이어 돌리기 — done 표지 $d 개 팔은 잡이 건너뜀:${list:- 없음}"
  fi
}

run_checks(){
  echo "--- 사전 점검 (Wave 1E · $JOBNAME · RTX 3090 × $NEED_GPU · 한 노드 · --time=19:00:00) ---"
  chk_files
  chk_code
  chk_venv
  chk_deadline
  chk_queue
  chk_nodes
}

do_check(){
  run_checks
  if [ "$BAD" = 0 ]; then
    echo "✅ 점검 모두 통과 — 제출은 따로 (1저자 발사 GO 뒤): bash ~/suyoung3d_w1e_20261208/w1e_ibb.sh start"
    return 0
  fi
  echo "⛔ 점검 $BAD 개 실패 — 제출 안 함"
  return 1
}

do_start(){  # $1 = start | resume
  local J
  echo "=== Wave 1E 제출 ($1) ==="
  chk_outputs "$1"
  run_checks
  if [ "$BAD" = 0 ]; then :; else echo "⛔ 점검 $BAD 개 실패 — 제출 안 함"; return 1; fi
  J=$(cd "$RUN" && sbatch --parsable run_wave1e_ibb.sh --confirm-first-author-go 2> "$RUN/.sbatch_err")
  J=${J%%;*}
  case "$J" in
    ''|*[^0-9]*) echo "⛔ sbatch 실패 — $(tail -1 "$RUN/.sbatch_err" 2> /dev/null)"; return 1;;
  esac
  echo "$J $(date -u '+%FT%TZ') $1" >> "$RUN/w1e_jobid.txt"
  echo "✅ 제출: job $J ($JOBNAME · RTX 3090 × $NEED_GPU · --time=19:00:00)"
  squeue -h -j "$J" -o '%i %j %T %M %l %r' 2> /dev/null
  echo "감시: watch -n 30 bash ~/suyoung3d_w1e_20261208/w1e_ibb.sh watch"
}

last_job(){ tail -1 "$RUN/w1e_jobid.txt" 2> /dev/null | cut -d' ' -f1; }

do_watch(){  # 이 잡만 (w1e_jobid.txt 의 마지막 번호)
  local J L k f s a t el now d r
  J=$(last_job)
  if [ -n "$J" ]; then :; else echo "제출 기록 없음 (w1e_jobid.txt)"; return 1; fi
  echo "Wave 1E · job $J · $(date '+%m-%d %H:%M:%S')"
  L=$(squeue -h -j "$J" -o '%i %j %T %M %l %r' 2> /dev/null)
  if [ -n "$L" ]; then echo "  큐    $L"; else echo "  큐    없음 (끝남 → status · collect)"; fi
  now=$(date +%s)
  for k in 0 1 2; do
    f=$RUN/$OUT/lanes/lane$k.log
    if [ -s "$f" ]; then
      s=$(tail -1 "$f")
      case "$s" in
        *"][START] "*)
          a=$(printf '%s\n' "$s" | sed -E 's/.*\]\[START\] ([a-z0-9_]+) .*/\1/')
          t=$(printf '%s\n' "$s" | sed -E 's/^\[([0-9-]+ [0-9:]+)\].*/\1/')
          el=$(( (now - $(date -d "$t" +%s 2> /dev/null || echo "$now")) / 60 ))
          echo "  GPU$k  $a · $el 분째 · 어림 $(sym "$a")";;
        *)
          echo "  GPU$k  $(printf '%s\n' "$s" | cut -c1-160)";;
      esac
    else
      echo "  GPU$k  (아직 기록 없음)"
    fi
  done
  d=0
  r=0
  for a in $ARMS; do
    if [ -e "$RUN/$OUT/done/$a.done" ]; then d=$((d + 1)); fi
    if [ -s "$RUN/$OUT/$a.json" ]; then r=$((r + 1)); fi
  done
  echo "  done 표지 $d/8 · 영수증 $r/8"
  f=$RUN/logs/${JOBNAME}_$J.out
  if [ -s "$f" ]; then grep -a 'WAVE1E_RUNNER_RC=\|runner_status=\|⛔' "$f" | tail -3 | sed 's/^/  /'; fi
}

do_status(){
  local J
  do_watch || return 1
  J=$(last_job)
  echo "  sacct:"
  sacct -j "$J" -n -X -P -o JobID,JobName,State,Elapsed,ExitCode 2> /dev/null | sed 's/^/    /'
  if [ -s "$RUN/$OUT/wave1e_run_status.json" ]; then
    grep -E '"(runner_status|n_receipts|n_rc0|n_rc_nonzero_with_receipt)"' "$RUN/$OUT/wave1e_run_status.json" | sed 's/^ */    /'
  fi
}

do_collect(){  # $1 = partial (시간 제한 등으로 끝 표지가 없을 때만)
  local J S f d a h s
  J=$(last_job)
  if [ -n "$J" ]; then :; else echo "⛔ 제출 기록 없음 (w1e_jobid.txt)"; return 1; fi
  if [ -n "$(squeue -h -j "$J" -o %i 2> /dev/null)" ]; then echo "⛔ job $J 가 아직 큐에 있음 — 끝난 뒤 collect"; return 1; fi
  if grep -qx "$J" "$RUN/$OUT/JOB_FINISHED" 2> /dev/null || grep -qx "job=$J" "$RUN/$OUT/GATE_FAIL" 2> /dev/null \
      || [ "${1:-}" = partial ]; then
    :
  else
    echo "⛔ job $J 가 끝났다는 표지 (JOB_FINISHED · GATE_FAIL) 가 없음 — 시간 제한 등으로 끊겼으면 collect partial"
    return 1
  fi
  S=$RUN/w1e_collect_$J
  rm -rf "$S"
  mkdir -p "$S/out" "$S/logs"
  for f in "$RUN/$OUT"/*.json "$RUN/$OUT/code_manifest.sha256" "$RUN/$OUT/SHA256SUMS" \
      "$RUN/$OUT/JOB_STARTED" "$RUN/$OUT/JOB_FINISHED" "$RUN/$OUT/GATE_FAIL"; do
    if [ -e "$f" ]; then cp -p "$f" "$S/out/"; fi
  done
  for d in done notrun lanes arm_logs; do
    if [ -d "$RUN/$OUT/$d" ]; then cp -rp "$RUN/$OUT/$d" "$S/out/"; fi
  done
  if [ -e "$RUN/logs/${JOBNAME}_$J.out" ]; then cp -p "$RUN/logs/${JOBNAME}_$J.out" "$S/logs/"; fi
  sacct -j "$J" -n -X -P -o JobID,JobName,State,Elapsed,ExitCode,MaxRSS,ReqTRES > "$S/sacct_$J.txt" 2> /dev/null
  {
    echo "# Wave 1E · job $J · 가져올 것 (개발 자료 · GPU 첫 실행) · npz = 등록 §3 의 ① ② ③ ④ (사후 ANALYZE_STATE)"
    echo "w1e_ibb_jsons_$J.tgz"
    for a in $NPZ_BACK; do
      if [ -s "$RUN/$OUT/$a.npz" ]; then echo "$OUT/$a.npz $(sha256sum < "$RUN/$OUT/$a.npz" | cut -c1-64)"; else echo "$OUT/$a.npz 없음"; fi
    done
  } > "$S/BRING_BACK.txt"
  # 홈 경로 · 계정 가림 = 로그 · 표지 · 목록만 (영수증 JSON 은 바꾸지 않는다)
  find "$S" -type f \( -name '*.log' -o -name '*.out' -o -name '*.txt' -o -name '*.done' -o -name '*.notrun' \
      -o -name 'JOB_*' -o -name 'GATE_FAIL' \) | while read -r f; do
    sed -i -e "s#$HOME#~#g" "$f"
    if [ "${#USER}" -ge 3 ]; then sed -i -e "s#\b$USER\b#USER#g" "$f"; fi
  done
  if grep -rqsF "$HOME" "$S"; then
    echo "  ⚠ 홈 경로가 남은 파일 (넘기기 전에 확인): $(grep -rlsF "$HOME" "$S" | sed "s#$S/##" | tr '\n' ' ')"
  fi
  tar -czf "$RUN/w1e_ibb_jsons_$J.tgz" -C "$S" . || { echo "⛔ 묶기 실패"; return 1; }
  h=$(sha256sum < "$RUN/w1e_ibb_jsons_$J.tgz" | cut -c1-64)
  echo "✅ 묶음 w1e_ibb_jsons_$J.tgz ($(du -h "$RUN/w1e_ibb_jsons_$J.tgz" | cut -f1)) — 영수증 · 상태 · 표지 · 로그 · SHA256SUMS (npz 없음)"
  echo "가져올 것 (등록 §3: npz 는 ① ② ③ ④ 만 · 나머지 npz 는 ibb 에 둠):"
  echo "  가져올 묶음 w1e_ibb_jsons_$J.tgz sha256 $h"
  for a in $NPZ_BACK; do
    s=$(sym "$a" | cut -d' ' -f1)
    if [ -s "$RUN/$OUT/$a.npz" ]; then
      echo "  가져올 npz $s $OUT/$a.npz sha256 $(sha256sum < "$RUN/$OUT/$a.npz" | cut -c1-64)"
    else
      echo "  ⚠ $s $a.npz 없음 (팔 실패 · done 표지 rc 확인)"
    fi
  done
  for a in $ARMS; do
    case " $NPZ_BACK " in
      *" $a "*) ;;
      *) if [ -s "$RUN/$OUT/$a.npz" ]; then echo "  ibb 에 둠 $(sym "$a" | cut -d' ' -f1) $OUT/$a.npz"; fi;;
    esac
  done
  echo "연구실 PC (WSL) 에서 — <PORT> · <USER> · <IBB_HOST> · <DL> 는 1저자가 채운다 (리포 · 쪽지에 쓰지 않는다):"
  echo "  scp -P <PORT> <USER>@<IBB_HOST>:suyoung3d_w1e_20261208/w1e_ibb_jsons_$J.tgz <DL>/"
  for a in $NPZ_BACK; do
    if [ -s "$RUN/$OUT/$a.npz" ]; then echo "  scp -P <PORT> <USER>@<IBB_HOST>:suyoung3d_w1e_20261208/$OUT/$a.npz <DL>/"; fi
  done
  echo "  (cd <DL> && sha256sum w1e_ibb_jsons_$J.tgz w1e_m3_*.npz)   # 위 sha256 와 대조"
}

case "${1:-}" in
  check) do_check;;
  start) do_start start;;
  resume) do_start resume;;
  watch) do_watch;;
  status) do_status;;
  collect) do_collect "${2:-}";;
  *) echo "사용법: bash ~/suyoung3d_w1e_20261208/w1e_ibb.sh check | start | resume | watch | status | collect [partial]"; exit 2;;
esac
