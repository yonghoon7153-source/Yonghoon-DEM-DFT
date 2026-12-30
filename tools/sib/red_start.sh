#!/usr/bin/env bash
# red_start.sh [start|watch|stop|upload] — kgy 에서 SIB 환원 차례의 1 단계 (작은 분자 덩어리) 가운데 이 기계의 몫 (MINE) 을 돈다 (분자 계산 ORCA · CPU 만). 나머지 종은 ibb 의 잡 넷이 돈다 (red_ibb.sh).
#   start (안 적으면 이것)  Zn 3 단계 앞부분 (tmux zn3a) 이 이 기계에서 내려가기를 기다렸다가 저절로 시작한다. 안 돌고 있으면 바로 시작한다. 세웠거나 꺼진 뒤 이어 돌릴 때도 같은 줄이다 (끝난 잡은 다시 안 돈다)
#   watch                   도는 중이면 계산 화면을 · 기다리는 중이면 까닭을 보여 준다 (watch -n 30 으로 부른다)
#   stop                    세우고 걸어 둔 것도 푼다 — 돌던 잡 하나만 버려진다        upload  결과를 저장소의 새 폴더 하나로 올린다 (GitHub 아이디 · 토큰을 묻는다)
#   붙이는 줄 = kb/projects/sib_reduction_line_2026_12_30.md · 결과 전에 정한 읽는 규칙 = 카드 (CARD). 바꿀 수 있는 것 (환경 변수): RETRY=1 — 기계 탓으로 멈춘 잡을 한 번 더 돌린다 · ALL=1 — ibb 를 안 쓸 때 종 전부를 여기서 돈다.
# 시작의 순서: ① 기계 → ② 필요한 파일만 풀기 (work/sib_tools/<판>) → ③ 지문 · 세트 · 승인 → (Zn 을 기다림) → ④ tmux sibred 에서 시작. 기다리는 동안 저장소가 바뀌어도 ② 에서 푼 파일로 돈다.
# ⛔ 못 하는 것: Zn 계산을 대신 세우거나 올리지 않는다 · 꺼진 잡을 중간에서 잇지 않는다 · 결과를 판정하지 않는다. 상한 (192 시간) 에 닿으면 멈추고 기다린다.
set +H; set -o pipefail; export GIT_TERMINAL_PROMPT=0 PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
T=sibred; W=sibredwait; B=claude/friendly-meitner-lldvar; CARD=db/properties/sib_reduction_order_estimand_2026_12_30.json; SET=db/inputs/sib_reduction_2026_12_30; CAP=192
MINE="g0_fec g0_mfdmc g0_dfdmc g0_tfdmc na_ec na_emc"
PINS="bdc758c6d70c04ff810df8e2f73aee42c71fc2feb15c0b9ba6d126382750e391  tools/sib/red_orca.py
faf1a3cc4abce81c70e8bb8d20b3a01b156a513bc7fa3bfd6fac7af0f4bd1ea5  tools/zn/zn_orca.py
552d9f23a1632d5c2bc38e2565c43219b5c1ac7912d2dc1ba1f1bc5ba7d0122b  tools/zn/zn_funnel.py
9cc0104f790ee95e5e3b19158e2e7d19b59a07e40c505b25e2ef4b7a326bae93  tools/zn/zn_search.py
7092669d51dfb40e9ed2dea5827db31566a58139766fe5a42bcfcddfce8ddbfe  tools/zn/zn_starts.py
ea8b39c66e3f0baffaa49e6d59d79fdad92f4d4daab5cd2c832854896e6a17df  tools/zn/zn_collect.py
cdcb4b76ac862e294d7c05ff17d042caa2f1a35c88c8ee7f78a37467363c99b1  tools/sdcp/orca_mpi_env.sh
058ea3458e90c271008eb50d8873e1e76d1a613e117c8b86b78a17ba2d79c1bb  db/inputs/sib_reduction_2026_12_30/SHA256SUMS"

stop() { echo "⛔ $1"; exit 1; }          # 붙이는 줄이 이어서 '화면을 그대로 보내 주세요' 를 찍는다
M=$HOME/lldvar; K=$HOME/work; A=$HOME/apps; P=$A/openmpi-4.1.6/lib; MIN=3      # kgy 의 저장소 · 작업 자리 · 프로그램 자리 · ORCA 에 맞는 MPI · 비켜서 쓸 코어의 최소 (다른 계정과 같이 쓰는 기계다)
O=$A/orca-6.1.1/orca; R=$K/runs/sib_reduction_2026_12_30; ME=$K/sib_red_start.sh; L=$R/wait.log
short() { echo "${1/#$HOME/\~}"; }
has() { tmux has-session -t "=$1" 2> /dev/null; }
say() { echo "[$(date '+%m-%d %H:%M:%S')] $1" >> "$L"; }
load() { ps -eo pcpu,comm --sort=-pcpu --no-headers | head -4 | awk '{ printf "%s %s%% · ", $2, $1 }'; }
first() {         # Zn 3 단계 앞부분이 내려갔나 — 내려갔으면 0 · 아니면 까닭을 WHY 에
  { has zn3a || has zn3await; } && { WHY="Zn 3 단계 앞부분 (tmux zn3a) 이 아직 돈다"; return 1; }
  return 0
}
arm() {
  mkdir -p "$R" && echo "$D" > "$R/TOOLS" && say "걸었다" && tmux new-session -d -s $W "PATH=$(printf %q "$PATH") RETRY=${RETRY:-0} ALL=${ALL:-0} exec bash '$ME' loop" && sleep 1 && has $W || stop "tmux 를 못 띄웠다"
  echo "✅ 걸어 뒀다 — $1. 볼 때:"; echo "watch -n 30 'bash $ME watch'"
}
check() ( cd "$1" && sha256sum -c --quiet SIB_PINS && "$PY" tools/sib/red_orca.py check "$SET" --approved )
prep() {          # ① ② ③ — 여기까지는 아무것도 시작하지 않는다
  echo "== ① 기계"
  PY=$(command -v python3) && "$PY" -I -c 'import sys; sys.exit(sys.version_info < (3, 8))' || stop "python3 이 3.8 보다 낮다"
  free -g | sed -n 1,2p; echo "   CPU 를 많이 쓰는 것: $(load)"
  echo "== ② 파일 풀기"
  F="$(printf '%s\n' "$PINS" | awk '$2 !~ /SHA256SUMS$/ { print $2 }' | tr '\n' ' ')$SET $CARD db/governance/decisions.json"
  REV=$(git -C "$M" rev-parse --verify -q 'FETCH_HEAD^{commit}') || stop "저장소 사본에 받은 판이 없다 ($(short "$M"))"
  git -C "$M" config --get-regexp '^(remote\..*\.(promisor|partialclonefilter)|extensions\.partialclone)$' > /dev/null && stop "~/lldvar 가 파일 내용을 빼고 받은 사본이다 — 이 기계의 옛 git 은 거기서 파일을 못 푼다"
  D=$K/sib_tools/${REV:0:12}; mkdir -p "$D" && git -C "$M" archive "$REV" $F | tar -x -C "$D" || stop "필요한 파일을 못 풀었다"
  echo "   판: $(git -C "$M" --no-pager log -1 --format='%h %s' "$REV")"
  echo "== ③ 지문 · 세트 · 승인"
  printf '%s\n' "$PINS" > "$D/SIB_PINS" && check "$D" || stop "지문이나 승인이 안 맞는다 — 시작하지 않았다"
}

case "${1:-start}" in
  start)
    echo "CPU ORCA (분자 계산 · GPU 를 안 쓴다) — kgy · SIB 환원 차례 1 단계 (작은 분자 덩어리) · 맡은 종: $([ "${ALL:-0}" = 1 ] && echo 전부 || echo "$MINE") · 다른 프로그램은 건드리지 않는다"
    has $T && stop "tmux $T 가 이미 있다 — 새로 시작하지 않는다 (watch 줄로 본다)"
    has $W && stop "이미 걸려 있다 (tmux $W) — 한 번만 건다 (watch 줄로 본다)"
    [ -x "$O" ] || stop "ORCA 가 없다 ($(short "$O")) — 이 줄이 맞는 기계인가"
    prep
    first || { arm "$WHY · 내려가면 저절로 시작한다"; exit 0; }
    mkdir -p "$R"; echo "$D" > "$R/TOOLS"; bash "$ME" go 2>&1 | tee "$R/start.txt"; [ "${PIPESTATUS[0]}" = 0 ] && exit 0
    grep -aqE '비켜서 쓸 코어가 -?[0-9]+ 개뿐이다' "$R/start.txt" || exit 1
    echo "   바빠서 시작하지 않았다 — 걸어 둔다"; arm "10 분마다 다시 보고, 비면 저절로 시작한다"; exit 0;;
  loop)
    for i in $(seq 1008); do          # 일주일
      has $T && { say "✅ 누가 먼저 시작했다 — 걸어 둔 것은 끝낸다"; exit 0; }
      first || { [ "$WHY" = "$x0" ] || say "$WHY"; x0=$WHY; sleep 600; continue; }
      [ -n "$x0" ] && { say "Zn 이 내려갔다 — 5 분 뒤에 시작한다 (부하가 가라앉게)"; x0=; sleep 300; }
      S=$R/start.txt; bash "$ME" go > "$S" 2>&1; rc=$?
      sleep 5; [ $rc = 0 ] && { has $T || [ -e "$R/END.txt" ]; } && { say "✅ 시작했다"; exit 0; }      # 러너가 '바쁘다' 를 남기고 꺼지는 순간을 도는 것으로 볼 때가 있다 → 조금 뒤에 다시 본다
      x=$(grep -aoE '비켜서 쓸 코어가 -?[0-9]+ 개뿐이다 \(최소 [0-9]+\)' "$S" 2> /dev/null | tail -n 1)
      [ -n "$x" ] || { say "⛔ 시작이 멈췄다 — $(grep -a '⛔' "$S" | head -n 1 | sed 's/^.*⛔ //' | cut -c1-160) (전부는 $(short "$S"))"; exit 1; }
      say "아직 바쁘다 — $x · 10 분 뒤에 다시 본다"; sleep 600
    done
    say "⛔ 일주일 동안 자리가 안 났다 — 걸어 둔 것을 끝낸다"; exit 1;;
  watch)
    if has $T || { ! has $W && [ -e "$R/watch.sh" ]; }; then exec bash "$R/watch.sh"; fi
    echo "══ SIB 환원 차례 · 1 단계 (작은 분자 덩어리) · kgy · 시작을 기다리는 중 · $(date '+%m-%d %H:%M:%S') ══"
    if has $W; then first && WHY="Zn 이 내려갔다 — 기계가 비면 시작한다"; echo "상태     [기다림] $WHY"; else echo "상태     [멈춤] 걸려 있지 않다 — 이 화면을 보내 주세요"; fi
    read -r a b _ < /proc/loadavg; echo "기계     부하 $a (5 분 $b) · 논리 코어 $(nproc) · CPU 를 많이 쓰는 것: $(load)"
    echo "기록"; tail -n 4 "$L" 2> /dev/null | sed 's/^/  /';;
  stop) tmux kill-session -t "=$W" 2> /dev/null && say "풀었다" && echo "   걸어 둔 것을 풀었다"
    tmux kill-session -t "=$T" 2> /dev/null || echo "   tmux $T 가 없다 — 안 돌고 있다"
    for i in $(seq 60); do [ -e "$R/.lock" ] || break; sleep 1; done; tail -n 2 "$R/runner.log" 2> /dev/null
    [ -e "$R/.lock" ] && stop "아직 남은 것이 있다"; echo "✅ 멈췄다 — 끝난 잡은 그대로 있다 (이어 돌릴 때는 시작한 줄을 다시 붙인다)";;
  upload) D=$(cat "$R/TOOLS" 2> /dev/null) && ( cd "$D" && sha256sum -c --quiet SIB_PINS ) || stop "올릴 폴더나 도구가 없다 ($(short "$R"))"
    exec python3 -I -X utf8 -B "$D/tools/sib/red_orca.py" upload "$D/$SET" --work "$R" --repo "$M" --label kgy;;
  go)
    PY=$(command -v python3); D=$(cat "$R/TOOLS" 2> /dev/null) && check "$D" || stop "풀어 둔 도구의 지문이나 승인이 안 맞는다 — 시작하지 않았다"
    echo "== ④ 시작 — tmux $T · 로그 $(short "$R")/runner.log"
    touch "$R/runner.log" && N=$(wc -l < "$R/runner.log") && cat > "$R/watch.sh" <<X || stop "실행 폴더를 못 만들었다"
export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
exec "$PY" "$D/tools/sib/red_orca.py" status "$D/$SET" --work "$R" --width "\${COLUMNS:-150}"
X
    tmux new-session -d -s $T "cd '$D' && export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 && export LD_LIBRARY_PATH='$P' && exec '$PY' tools/sib/red_orca.py run '$SET' --work '$R' --orca '$O' --min_np $MIN --cap_h $CAP $([ "${ALL:-0}" = 1 ] || echo "--species $MINE") $([ "${RETRY:-0}" = 1 ] && echo --retry) >> '$R/runner.log' 2>&1" || stop "tmux 를 못 띄웠다"
    new() { tail -n +$((N + 1)) "$R/runner.log"; }
    echo "   첫 잡이 끝나는지 5 분까지 지켜본다 (안 끝나도 계산은 이어진다)"
    for i in $(seq 60); do sleep 5; new | grep -qE '^\[[^]]*\]   끝 |══ 끝 ══|^(\[[^]]*\] )?⛔' && break; has $T || break; done
    new | tail -n 40; new | grep -a '비켜서 쓸 코어가' > /dev/null && { sleep 1; stop "기계가 바빠 러너가 스스로 멈췄다"; }
    if has $T; then echo "✅ 돌고 있다. 볼 때:"; echo "watch -n 30 'bash $ME watch'"
    elif new | grep -q '══ 끝 ══'; then echo "✅ 이 기계의 몫이 다 끝나 있다 — 이제 결과를 올린다:"; echo "bash $ME upload"
    else stop "러너가 멈췄다 — 바로 위의 ⛔ 줄이 까닭이다"; fi;;
  *) stop "할 일은 start · watch · stop · upload 가운데 하나다";;
esac
