#!/usr/bin/env bash
# metal_site_gabia.sh [start|watch|stop|upload] — gabia 의 GPU 한 장에서 '도펀트 금속이 P 자리에 앉나 Li 자리에 앉나' 를 돈다 (UMA 로 배치 찾기 · 진동 → DFT 이온 이완 · 논문 2).
#   start (안 적으면 이것)  기계 · 지문 · 비준 · PP · UMA 와 pw.x 를 한 번씩 확인하고 시작한다. CPU 에서 도는 계산 (Zn 4 단계) 과는 같이 돌아도 된다 — GPU 와 코어 서넛만 쓴다.
#                           세웠거나 꺼진 뒤 이어 돌릴 때도 같은 줄이다 (끝난 것은 다시 안 돈다)
#   watch                   화면 (watch -n 30 으로 부른다) — 에너지는 안 찍는다
#   stop                    세운다 — 돌던 UMA 과제 (많아야 셋) 는 다음에 처음부터 다시 하고, 돌던 이완은 마지막 구조에서 이어진다        upload  결과를 저장소의 새 폴더 하나로 올린다 (GitHub 아이디 · 토큰을 묻는다)
#   붙이는 줄 = kb/projects/cascade_metal_site_line_2026_12_29.md · 읽는 규칙 = db/properties/cascade_metal_site_dft_prereg_2026_12_29.json
# 도는 차례는 도구 (tools/doping/metal_site.py) 가 정한다: next 가 UMA · DFT · STOP · END 가운데 하나를 내고, 여기서는 그것을 하나씩 한다. UMA 와 pw.x 를 같이 띄우지 않는다.
# ⛔ 못 하는 것: 판정하지 않는다 (저장소에서 읽는다) · 묻고 멈출 때 (STOP) 대신 고르지 않는다 · 도는 중에 다른 잡이 GPU 에 붙는 것은 못 막는다 · 계산 폴더를 지우지 않는다.
set +H; set -o pipefail; export GIT_TERMINAL_PROMPT=0 PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
T=metal; IN=db/inputs/cascade_metal_site_2026_12_29; WORKERS=3      # UMA 일꾼 셋이 GPU 한 장을 나눠 쓴다 (54 원자라 하나로는 GPU 가 논다)
PINS="bc5005f63d6a84e717f21382cd6781a62c996fbdd53ab8f7ed1983f3b0828af2  tools/doping/metal_site.py
d12e120ffc4b78358e856341b030a36c8f7e9e5c5f4087746998bfebbce5e2cf  tools/doping/run_anneal.py
f7ccf0edf3572e62b318e8b6166cec2365337e23fef10eeecb1940bd0fbb9e05  tools/doping/_provenance.py
ba7c2888509ba01f537c8162156395e44dc41433e87492d0f50170983e2e98bb  tools/doping/li2s_stage0_run.py
ffa4357d6e719d72d8863cadded7dbc81e9367b6740937dab6692a0988322613  tools/doping/li2s_stage0_refs.py
ba898d41d72815f828ac68c866204a6fdca7fa824b6a2f2d2fa1cbf00700b853  tools/doping/li2s_stage0_gap.py
3a75299e103eeaf4761f3b9ce70046103cc462ed1c4c8781506aa39645f4b478  tools/doping/li2s_stage1.py
ea2dcc43b84939de06c1aa631107d4658dcd5efaac58826bbae77b3fd4d6cdee  tools/doping/li2s_stage2.py
6a46488d0b2a2dab1597b8fdfa151d50f4f48df171f12ba95e698302b27368b0  tools/doping/b2o3_enumerate.py
5b5ee674f88871329af1ccb72301a32ec18d4419255e2927db2f854e3618fa7b  tools/doping/li2s_screen.py
9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095  tools/doping/li2s_orbits.py
16cefac2b5f1214baa6c4fa37c31a708df088a6c9dcb35eea83fa9e775fff2ec  tools/doping/run_li2s_stage0_kgy.sh
59d0cad60e9631230d028297e053dbb3f43f704decbe13e83fe3c8511d6006fa  tools/cascade/dissolution_energy.py
0369973016775f06511149da2778d2c6ffb85878a0ff239799dc60f540af6580  tools/cascade/element_effects.py
40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163  tools/sei/build_neb_inputs.py
fbf62b7ec9744fed9309d9684901e1ee2e4bb40904cb91c3ec4994fc3cf7a464  tools/sei/electronic_class.py
de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53  tools/lib/qe_gpu_runtime.sh
ea8b39c66e3f0baffaa49e6d59d79fdad92f4d4daab5cd2c832854896e6a17df  tools/zn/zn_collect.py
55d33af04603b555a2a0582f493d864182c6412e03176daba95a2b1cb88e1ccf  db/properties/cascade_metal_site_dft_estimand_2026_12_29.json
d1df4729b8e8c096d9c250dd86fa072a363f10c82129493b4f546f9943e54e8a  db/inputs/cascade_metal_site_2026_12_29/SHA256SUMS"
M=/data/work/repo; K=/data/work; A=/data/apps        # gabia 의 저장소 · 작업 자리 · 프로그램 자리
PY=$A/miniforge3/envs/uma/bin/python; PWX=$A/qe-7.4.1-gpu/bin/pw.x; PPD=$K/pseudo; TAR=$K/pseudo_gbrv/all_pbe_UPF_v1.5.tar.gz
TAR_URL=https://www.physics.rutgers.edu/gbrv/all_pbe_UPF_v1.5.tar.gz; TAR_SHA=4ebfeaa4c9d916c1ac2da6e89ec888fdffce096714f1956db01fea5ec9c9e4f0
R=$K/runs/metal_site_2026_12_29; ME=$K/metal_site_gabia.sh; G=$R.log      # G = 러너의 기록 (실행 폴더 밖 · 폴더를 만들기 전에도 쓴다)

stop() { echo "⛔ $1"; exit 1; }          # 붙이는 줄이 이어서 '화면을 그대로 보내 주세요' 를 찍는다
short() { echo "${1/#$HOME/\~}"; }
has() { tmux has-session -t "=$1" 2> /dev/null; }
say() { echo "[$(date '+%m-%d %H:%M:%S')] $1" >> "$G/runner.log"; }
drv() { local c=$1; shift; OMP_NUM_THREADS=${NT:-2} OPENBLAS_NUM_THREADS=${NT:-2} HF_HUB_OFFLINE=${ONLINE:-1} "$PY" "$D/tools/doping/metal_site.py" "$c" --run "$R" "$@"; }
tools() { D=$(cat "$G/TOOLS" 2> /dev/null) && ( cd "$D" && sha256sum -c --quiet PINS ) || stop "풀어 둔 도구의 지문이 다르다 ($(short "$G"))"; }
gpu_free() { eval "$(sed -n '/^GPU_RESTRICTED_MSG=/,/^_gpu_gate_note()/p' "$D/tools/doping/run_li2s_stage0_kgy.sh" | sed '$d')"; _gpu_free_q; }      # Li2S 러너의 것 그대로 (합계 8 GB 아래 · 1 GB 넘는 계산 없음)
pw() (            # $1 = 폴더 — x.in → x.out. 실행 환경은 바이너리에게 묻는다 (그 환경이 UMA 의 python 에 새지 않게 괄호 안에서)
  cd "$1" && source "$D/tools/lib/qe_gpu_runtime.sh" && qe_gpu_require "$PWX" > qe_env.log || exit 9
  export OMP_NUM_THREADS=1 OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1
  [ -n "$PIDF" ] && echo $BASHPID > "$PIDF"                      # exec 뒤에는 mpirun 의 번호다 — 7 시간 넘게 안 끝나면 이것만 끊는다
  exec "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$PWX" -nk 1 -in x.in > x.out 2> x.err
)
prep() {          # 여기까지는 아무 계산도 시작하지 않는다 (확인만)
  local i F REV
  echo "== ① 기계"
  for i in "$PY" "$PWX"; do [ -x "$i" ] || stop "$(short "$i") 가 없다 — 이 줄이 맞는 기계인가"; done
  i=$(df -Pk "$K" | awk 'NR == 2 { print int($4 / 1048576) }'); [[ $i =~ ^[0-9]+$ ]] && [ "$i" -ge "${MIN_GB:-20}" ] || stop "디스크가 모자란다 (빈 곳 ${i:-?} GB)"
  F=$(awk '/^MemAvailable:/ { print int($2 / 1048576) }' /proc/meminfo); [ "${F:-0}" -ge "${MIN_MEM:-20}" ] || stop "남은 메모리가 모자란다 (${F:-?} GB) — CPU 에서 도는 계산이 메모리를 많이 쓰고 있다"
  echo "   빈 디스크 $i GB · 남은 메모리 $F GB · GPU $(nvidia-smi --query-gpu=name,memory.used --format=csv,noheader 2> /dev/null | head -n 1)"
  echo "== ② 파일 풀기 · 지문 · 비준"
  F="$(printf '%s\n' "$PINS" | awk '$2 !~ /SHA256SUMS$/ { print $2 }' | tr '\n' ' ')$IN db/governance/decisions.json"
  REV=$(git -C "$M" rev-parse --verify -q 'FETCH_HEAD^{commit}') || stop "저장소 사본에 받은 판이 없다 ($(short "$M"))"
  D=$K/metal_tools/${REV:0:12}; mkdir -p "$D" "$G" && git -C "$M" archive "$REV" $F | tar -x -C "$D" || stop "필요한 파일을 못 풀었다"
  printf '%s\n' "$PINS" > "$D/PINS"; i=$(cat "$G/TOOLS" 2> /dev/null)
  if [ "$i" != "$D" ] && cmp -s "$i/PINS" "$D/PINS" && ! ( cd "$D" && sha256sum -c --quiet PINS ) > /dev/null 2>&1; then          # 이어 돌리는데 다른 일 때문에 공용 도구가 바뀌었다 → 처음에 푼 것을 그대로 쓴다 (원장만 새것)
    tar -c -C "$i" $(awk '{ print $2 }' "$D/PINS") | tar -x -C "$D" && echo "   공용 도구가 그 사이에 바뀌었다 — 처음 시작할 때 푼 것으로 이어 돈다"
  fi
  ( cd "$D" && sha256sum -c --quiet PINS ) || stop "지문이 안 맞는다 — 시작하지 않았다"
  "$PY" "$D/tools/doping/metal_site.py" check --approved --inp "$D/$IN" || stop "비준이나 입력이 안 맞는다 — 시작하지 않았다"
  echo "   판: $(git -C "$M" --no-pager log -1 --format='%h %s' "$REV" | cut -c1-100)"
  echo "== ③ 유사퍼텐셜 · 실행 폴더"
  if ! echo "$TAR_SHA  $TAR" | sha256sum -c --quiet - > /dev/null 2>&1; then
    mkdir -p "${TAR%/*}"; rm -f "$TAR.part"; curl -fsSL --retry 3 --max-time 600 -o "$TAR.part" "$TAR_URL" || { rm -f "$TAR.part"; stop "GBRV 묶음을 못 받았다 ($TAR_URL)"; }
    echo "$TAR_SHA  $TAR.part" | sha256sum -c --quiet - > /dev/null 2>&1 || { rm -f "$TAR.part"; stop "받은 GBRV 묶음의 지문이 다르다"; }
    mv -f "$TAR.part" "$TAR" || stop "GBRV 묶음을 못 옮겼다"
  fi
  drv init --inp "$D/$IN" --pp "$PPD" --tar "$TAR" || stop "실행 폴더를 못 만들었다"
  echo "$D" > "$G/TOOLS" || stop "기록 폴더에 못 쓴다"
  echo "== ④ UMA 와 pw.x 를 한 번씩 — 검사용 (GPU 1–2 분 · 결과로 쓰지 않는다)"
  gpu_free || stop "GPU 가 비어 있지 않다 — $GPU_WHY"
  drv door 2> "$G/door.err" || { grep -qi 'offline\|LocalEntryNotFound' "$G/door.err" && echo "   모델 파일이 이 기계의 사본에 없다 — 한 번 받는다" && ONLINE=0 drv door 2> "$G/door.err"; } || { tail -n 3 "$G/door.err"; stop "UMA 확인이 안 됐다"; }
  i=$(drv probe) && pw "$i"; drv probe --look || { tail -n 3 "$i/x.err" 2> /dev/null; stop "pw.x 확인이 안 됐다"; }
}
arm() {
  rm -f "$G"/STOPPED.txt "$G"/PAUSED.txt "$G"/END.txt "$R/STOP"
  tmux new-session -d -s $T "PATH=$(printf %q "$PATH") exec bash '$ME' run" && sleep 1 && { has $T || [ -e "$G/END.txt" ] || [ -e "$G/STOPPED.txt" ]; } || stop "tmux 를 못 띄웠다"
}
fin() { say "$2"; printf '%s\n%s\n' "$(date '+%m-%d %H:%M:%S')" "$2" > "$G/$1.txt"; rm -f "$G/runner.pid" "$G/now.txt"; exit 0; }

case "${1:-start}" in
  start)
    echo "gabia — GPU run (이번에는 S 와 Cl 을 섞은 셀 여덟의 DFT 이온 이완 · 하나씩 · 6 GPU 시간 안) · 다른 프로그램은 건드리지 않는다"
    has $T && stop "tmux $T 가 이미 있다 — 새로 시작하지 않는다 (watch 줄로 본다)"
    prep; arm; echo "✅ 시작했다 — 저절로 이어지고 저절로 끝난다. 볼 때:"
    echo "watch -n 30 'bash $ME watch'";;
  run)
    tools; echo $$ > "$G/runner.pid"; say "러너 시작"
    ( while kill -0 $$ 2> /dev/null; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits 2> /dev/null | head -n 1 >> "$G/gpumem.txt"; sleep 60; done ) > /dev/null 2>&1 &
    last=; same=0
    while :; do
      [ -e "$R/STOP" ] && fin PAUSED "잠깐 멈춤 — 시작 줄로 이어 돈다"
      s=$(drv next 2>> "$G/err.log") || fin STOPPED "다음 할 일을 못 정했다 — ${s:-$(tail -n 1 "$G/err.log")}"
      [ "$s" = "$last" ] && same=$((same + 1)) || same=0; last=$s; m=9; [[ $s == DFT* ]] && m=25          # DFT 는 도구가 잡마다 세어 멈춘다 (6 시간 조각 여덟 · 탈 난 것 열) — 여기는 그 바깥의 마지막 울타리
      [ $same -ge $m ] && fin STOPPED "같은 자리에서 $((same + 1)) 번 되풀이했다 ($s)"
      case "$s" in STOP*) fin STOPPED "${s#STOP }";; END*) fin END "${s#END }";; UMA*|DFT*) ;; *) fin STOPPED "모르는 답 ($s)";; esac
      t0=$(date +%s)
      until gpu_free; do
        [ -e "$R/STOP" ] && fin PAUSED "잠깐 멈춤 — 시작 줄로 이어 돈다"
        [ $(( $(date +%s) - t0 )) -ge 21600 ] && fin STOPPED "GPU 가 6 시간 동안 안 비었다 — $GPU_WHY"
        echo "GPU 가 비기를 기다린다 — $GPU_WHY" > "$G/now.txt"; sleep "${GPU_POLL:-60}"
      done
      echo "$s $(date +%s)" > "$G/now.txt"
      if [[ $s == UMA* ]]; then
        say "$s 개"; drv uma --workers $WORKERS >> "$G/uma.log" 2>&1; rc=$?
        [ $rc = 0 ] || { x=$(grep -a '^⛔' "$G/uma.log" | tail -n 1); [ $rc = 3 ] && fin STOPPED "${x#⛔ }"; say "UMA 가 코드 $rc 로 끝났다 — $(tail -n 1 "$G/uma.log" | cut -c1-200)"; sleep "${RETRY_WAIT:-30}"; }
      else
        j=${s#DFT }; d=$(drv prep --job "$j" 2>> "$G/err.log") || fin STOPPED "$d"
        if [ -d "$d" ]; then
          L=$(drv left 2>> "$G/err.log") && [[ $L =~ ^[0-9]+$ ]] || fin STOPPED "상한까지 남은 시간을 못 냈다"
          say "$j"; t0=$(date +%s); rm -f "$G/pw.pid"; PIDF="$G/pw.pid" pw "$d" & p=$!; cut=0
          while kill -0 $p 2> /dev/null; do
            n=$(( $(date +%s) - t0 ))                        # 멈추라고 했거나 상한에 닿았으면 pw.x 가 스스로 닫게 한다 (이완은 마지막 구조에서 이어진다)
            { [ -e "$R/STOP" ] || [ $n -ge "$L" ]; } && [ -d "$d/tmp" ] && : > "$d/tmp/x.EXIT"
            if [ $n -ge "${HANG:-25200}" ] && [ -s "$G/pw.pid" ]; then      # pw.x 는 6 시간이면 스스로 닫는다 — 7 시간이면 굳은 것이다
              x=$(cat "$G/pw.pid"); [ $cut = 0 ] && { say "$j: 7 시간이 지나도 안 끝나 끊는다"; kill -TERM "$x"; cut=$n; }
              [ $n -ge $((cut + ${HANG_KILL:-60})) ] && kill -KILL $(pgrep -P "$x") "$x" 2> /dev/null
            fi
            sleep "${POLL:-5}"
          done
          wait $p; rc=$?; rm -f "$G/pw.pid"; [ $rc = 0 ] || say "$j: pw.x 가 코드 $rc 로 끝났다$(grep -av '^[[:space:]]*$' "$d/x.err" 2> /dev/null | tail -n 1 | cut -c1-160 | sed 's/^/ — /')"
        fi
        x=$(drv "done" --job "$j" 2>> "$G/err.log") || fin STOPPED "${x#⛔ }"; say "$x"
      fi
    done;;
  watch)
    echo "══ 금속의 자리 (UMA · DFT) · gabia · $(date '+%m-%d %H:%M:%S') ══"
    if has $T; then x="[진행] $(cut -d' ' -f1-2 "$G/now.txt" 2> /dev/null)"
    elif [ -e "$G/END.txt" ]; then x="[끝] $(tail -n +2 "$G/END.txt") — 올리는 줄을 붙인다"; elif [ -e "$G/STOPPED.txt" ]; then x="[멈춤] $(tail -n +2 "$G/STOPPED.txt")"
    elif [ -e "$G/PAUSED.txt" ]; then x="[잠깐 멈춤] 시작 줄로 이어 돈다"; else x="[꺼짐] 시작하지 않았거나 끊겼다 — 이 화면을 보내 주세요"; fi
    echo "상태     $x"
    D=$(cat "$G/TOOLS" 2> /dev/null) && [ -e "$R/run.json" ] && drv status 2>&1 | tail -n 40
    j=$(ls -t "$R"/dft/*/x.out 2> /dev/null | head -n 1)
    [ -s "$G/pw.pid" ] && [ -n "$j" ] && echo "DFT      $(basename "$(dirname "$j")") · SCF $(grep -ac '^!  ' "$j") 번 · 이온 걸음 $(grep -ac 'number of bfgs steps' "$j") · $(( ($(date +%s) - $(cat "${j%x.out}T0" 2> /dev/null || date +%s)) / 60 )) 분째 (한 조각)"
    has $T && ! [ -s "$G/pw.pid" ] && echo "UMA      $(grep -av '^[[:space:]]*$' "$G/uma.log" 2> /dev/null | tail -n 1 | cut -c1-110)"
    [ -s "$G/gpumem.txt" ] && echo "GPU      $(tail -n 1 "$G/gpumem.txt") MiB 지금 · $(sort -n "$G/gpumem.txt" | tail -n 1) MiB 최대"
    echo "기록"; tail -n 4 "$G/runner.log" 2> /dev/null | cut -c1-150 | sed 's/^/  /';;
  stop)
    has $T || { echo "✅ 도는 러너가 없다"; exit 0; }
    : > "$R/STOP"; echo "   멈추라고 적었다 — 몇 분 안에 멈춘다"
    for i in $(seq "${STOP_WAIT:-180}"); do has $T || { echo "✅ 멈췄다 — 이어 돌릴 때는 시작한 줄을 다시 붙인다"; exit 0; }; sleep 5; done
    stop "아직 안 멈췄다 — watch 줄로 본다";;
  upload)
    has $T && stop "아직 돈다 — 끝난 뒤에 (먼저 올리고 싶으면 멈추는 줄을 붙인다)"
    tools; echo "== 묶기 · 누출 검사 (CPU 1 분 안팎) → 커밋 → push"; drv upload --repo "$M";;
  *) stop "할 일은 start · watch · stop · upload 가운데 하나다";;
esac
