#!/usr/bin/env bash
# zn2_wait.sh <kgy|gabia|hit2> [arm|watch|off] — Zn 배터리 2 단계 첫 묶음을 걸어 둔다: 기계가 비면 zn2_start.sh 를 저절로 부른다 (tmux zn2wait · 분자 계산 ORCA · CPU).
#   arm (안 적으면 이것)  걸어 둔다        watch  기다리는 중이면 까닭을 · 시작했으면 계산 화면을 보여 준다 (watch -n 30 으로 부른다)
#   off                   걸어 둔 것을 푼다 (이미 시작한 계산은 안 건드린다 — 그건 zn2_start.sh … stop)
# 까닭: 랭크 수는 시작할 때 한 번 정해져 끝까지 간다 — 바쁠 때 시작하면 적은 랭크로 하루 반을 돈다.
# 차례: 앞 잡 (tmux li2s_s08 = Li₂S 띠틈) 이 있으면 끝날 때까지 → 5 분 (부하가 가라앉게) → 시작 → '기계가 바쁘다' 로 멈추면 10 분 뒤 다시 (이틀까지) · 다른 까닭으로 멈추면 거기서 끝낸다.
# ⛔ 못 하는 것: 비켜서 쓸 코어의 최소를 낮추지 않는다 (zn2_start.sh 가 정한다) · 다른 프로그램을 끄지 않는다 · 이름이 다른 앞 잡은 못 알아본다 (그때는 부하만 본다) · 기계가 꺼지면 걸어 둔 것도 사라진다.
set +H; set -o pipefail; export GIT_TERMINAL_PROMPT=0
START=2f1e66011afa1b65d68137eb5a7b4582d33dd5291c1e1fd243e3c9a509d0e645        # zn2_start.sh 의 지문
T=zn2wait; RUN=zn2; PREV=li2s_s08; B=claude/friendly-meitner-lldvar
stop() { echo "⛔ $1"; exit 1; }
case "$1" in
  hit2) M=$HOME/work/zn_day1_repo; K=$HOME/work;; gabia) M=/data/work/repo; K=/data/work;; kgy) M=$HOME/lldvar; K=$HOME/work;;
  *) stop "기계 이름이 없다 — hit2 · gabia · kgy 가운데 하나";;
esac
F=$K/zn2_start.sh; R=$K/runs/zn2a_2026_12_24; L=$R/wait.log; ME=$K/zn2_wait.sh
has() { tmux has-session -t "=$1" 2> /dev/null; }
say() { echo "[$(date '+%m-%d %H:%M:%S')] $1" >> "$L"; }

case "${2:-arm}" in
  arm)
    has $RUN && stop "tmux $RUN 가 이미 있다 — 벌써 돌고 있다 (watch 줄로 본다)"
    has $T && stop "이미 걸려 있다 (tmux $T) — 한 번만 건다"
    echo "$START  $F" | sha256sum -c --quiet - > /dev/null 2>&1 || stop "시작 스크립트가 없거나 다르다 ($F) — 문서의 시작 줄을 먼저 붙인다"
    mkdir -p "$R" && say "걸었다 ($1)" && tmux new-session -d -s $T "PATH=$(printf %q "$PATH") exec bash '$ME' $1 loop" && sleep 1 && has $T || stop "tmux 를 못 띄웠다"
    if has $PREV; then echo "✅ 걸어 뒀다 — Li₂S 띠틈 잡 (tmux $PREV) 이 끝나고 5 분 뒤에 저절로 시작한다. 볼 때:"
    else echo "✅ 걸어 뒀다 — 5 분 뒤에 시작해 보고, 바쁘면 10 분마다 다시 본다. 볼 때:"; fi
    echo "watch -n 30 'bash $ME $1 watch'";;
  loop)
    has $PREV && say "Li₂S 띠틈 잡 (tmux $PREV) 이 끝나기를 기다린다"
    while has $PREV; do sleep 60; done
    say "5 분 뒤에 시작해 본다 (부하가 가라앉게)"; sleep 300
    for i in $(seq 288); do
      has $RUN && { say "✅ 누가 먼저 시작했다 — 걸어 둔 것은 끝낸다"; exit 0; }
      git -C "$M" fetch -q $([ "$1" = hit2 ] && echo --depth 1) origin $B 2> /dev/null || { say "저장소를 못 받았다 (인터넷?) — 10 분 뒤에 다시 본다"; sleep 600; continue; }
      O=$R/wait_start.txt; bash "$F" "$1" > "$O" 2>&1; rc=$?
      sleep 5; [ $rc = 0 ] && { has $RUN || [ -e "$R/END.txt" ]; } && { say "✅ 시작했다"; exit 0; }      # 러너가 '바쁘다' 를 남기고 꺼지는 순간을 시작 스크립트가 도는 것으로 볼 때가 있다 → 조금 뒤에 다시 본다
      x=$(grep -aoE '비켜서 쓸 코어가 -?[0-9]+ 개뿐이다 \(최소 [0-9]+\)' "$O" | tail -n 1)
      [ -n "$x" ] || { say "⛔ 시작이 멈췄다 — $(grep -a '⛔' "$O" | head -n 1 | sed 's/^.*⛔ //' | cut -c1-160) (전부는 ~${O#"$HOME"})"; exit 1; }
      say "아직 바쁘다 — $x · 10 분 뒤에 다시 본다"; sleep 600
    done
    say "⛔ 이틀 동안 자리가 안 났다 — 걸어 둔 것을 끝낸다"; exit 1;;
  watch)
    if has $RUN || { ! has $T && grep -aq '✅' "$L" 2> /dev/null; }; then exec bash "$R/watch.sh"; fi
    echo "══ Zn ORCA · 2 단계 첫 묶음 · $1 · 시작을 기다리는 중 · $(date '+%m-%d %H:%M:%S') ══"
    if has $T; then echo "상태     [기다림] tmux $T 가 걸려 있다"; else echo "상태     [멈춤] 걸려 있지 않다 — 이 화면을 보내 주세요"; fi
    if has $PREV; then echo "앞 잡    Li₂S 띠틈 (tmux $PREV) 이 도는 중 — 끝나면 5 분 뒤에 시작한다"; else echo "앞 잡    없다"; fi
    read -r a b _ < /proc/loadavg; echo "기계     부하 $a (5 분 $b) · 논리 코어 $(nproc) · CPU 를 많이 쓰는 것: $(ps -eo pcpu,comm --sort=-pcpu --no-headers | head -3 | awk '{ printf "%s %s%% · ", $2, $1 }')"
    echo "기록"; tail -n 5 "$L" 2> /dev/null | sed 's/^/  /';;
  off) has $T || stop "걸려 있지 않다"; tmux kill-session -t "=$T" && say "풀었다" && echo "✅ 풀었다 — 이미 시작한 계산은 그대로다";;
  *) stop "할 일은 arm · watch · off 가운데 하나다";;
esac
