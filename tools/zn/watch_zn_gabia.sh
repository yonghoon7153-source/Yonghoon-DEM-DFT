#!/usr/bin/env bash
# watch_zn_gabia.sh — Zn 배터리 첫 점검 (ORCA 0 · 1 단계) 감시 화면. zn_orca.py status 를 부르고 tmux · 러너 로그 줄을 더한다 (읽기만 한다).
#   watch -n 30 'bash /data/work/wt_zn_day1/tools/zn/watch_zn_gabia.sh /data/work/runs/zn_binder_cluster_2026_12_23'   (폴더를 안 주면 이 폴더)
#   bash tools/zn/watch_zn_gabia.sh --selftest             (가짜 실행 폴더 · 음성 포함)
#   환경: TMUX_SESSION (기본 zn_day1) · COLUMNS (watch 가 준다 · 없으면 150)
# 보는 것: 러너 (도는 중 · 끝 · 멈춤 · 사라짐) · 단계 표 [대기|진행|끝|멈춤] · 지금 잡 (이완 바퀴 · SCF · 에너지 · 최대 기울기 · 진동수) · CPU · 메모리 ·
#          옆 잡 (GPU pw.x 수) · ⚠ 경고 · 끝/멈춤 까닭 · 판정 (계산 전에 정한 기준) · 끝난 잡.
# ⛔ 못 하는 것: 판정하지 않는다 (판정 글은 러너가 쓴 것을 옮긴다) · 아무것도 끄거나 고치지 않는다 · 남은 시간을 어림하지 않는다 (이 기계의 실측이 아직 없다).
set +H
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); export PYTHONUTF8=1

screen() {   # $1 = 실행 폴더
  local R="$1" S="${TMUX_SESSION:-zn_day1}" W="${COLUMNS:-150}" PY="${PYTHON:-python3}" o rc
  o=$("$PY" "$HERE/zn_orca.py" status --work "$R" --width "$W" 2>&1); rc=$?
  if [ $rc -ne 0 ] || [ -z "$o" ]; then
    echo "⛔ 화면을 못 만들었다 (rc $rc) — 실행 폴더 $R · 도구 $HERE/zn_orca.py"; printf '%s\n' "$o" | tail -n 4; return 1
  fi
  printf '%s\n' "$o" | head -n 2
  if command -v tmux >/dev/null 2>&1 && tmux has-session -t "=$S" 2>/dev/null; then echo "tmux     $S 살아 있음"; else echo "tmux     $S 없음 (러너가 끝나면 세션도 닫힌다)"; fi
  printf '%s\n' "$o" | tail -n +3
  if [ -s "$R/runner.log" ] && [ -e "$R/STOPPED.txt" -o ! -e "$R/RUNNER.json" ]; then echo "로그     마지막 줄 · $(grep -a . "$R/runner.log" | tail -n 1 | cut -c1-300)"; fi
}

selftest() {
  local T ok=0 bad=0 o; T=$(mktemp -d)
  chk() { if [ "$1" = 0 ]; then ok=$((ok+1)); echo "  ⭕ $2"; else bad=$((bad+1)); echo "  ⛔ $2"; fi; }
  has() { case "$o" in *"$1"*) return 0;; *) return 1;; esac; }
  export TMUX_TMPDIR="$T"; unset TMUX
  o=$(COLUMNS=150 bash "$HERE/watch_zn_gabia.sh" "$T/none"); has "아직 시작 전" && has "tmux     zn_day1 없음"; chk $? "시작 전 화면"
  python3 - "$HERE" "$T" <<'P' || { echo "  ⛔ 가짜 실행 폴더를 못 만들었다"; bad=$((bad+1)); }
import os, sys, io, contextlib
H, T = sys.argv[1:3]; sys.path.insert(0, H)
import zn_orca as z
orca = z.fake_install(os.path.join(T, "fake")); os.environ["PATH"] = os.path.join(T, "fake", "bin") + ":" + os.environ["PATH"]
os.environ.update(ZN_ORCA_TEST_HOST="cores=10,load=1.0,mem=40000,disk=100", FAKE_ORCA_CYCLES="2")
z.LEDGER = os.path.join(T, "ledger.json")          # 지어낸 원장 — 러너가 비준을 보고 시작하므로 (진짜 원장은 읽지도 쓰지도 않는다)
z.dump(z.LEDGER, {"decisions": [{"id": z.DECISION, "decision_state": "active", "ratification": {"state": "ratified"}, "card_sha256": z.sha(z.CARD)}]})
for w, plan in (("ok", ""), ("stop", "h2o_r2_smd=syntax")):
    os.environ["FAKE_ORCA_PLAN"] = plan
    os.makedirs(os.path.join(T, w))
    with open(os.path.join(T, w, "runner.log"), "w") as f, contextlib.redirect_stdout(f):
        r = z.Runner(z.SET, os.path.join(T, w), orca); r.go(["probe", "0", "1"]); r.unlock()
P
  o=$(COLUMNS=150 bash "$HERE/watch_zn_gabia.sh" "$T/ok"); has "러너     끝" && has "[끝] 1 단계 9/9" && has "판정: 통과"; chk $? "끝난 화면 — 단계 표 · 판정"
  ! has "로그     마지막"; chk $? "끝난 화면에는 로그 줄이 없다"
  o=$(COLUMNS=150 bash "$HERE/watch_zn_gabia.sh" "$T/stop"); has "러너     멈춤" && has "입력 문법" && has "로그     마지막 줄 · "; chk $? "⛔음성: 멈춘 화면 — 까닭과 로그 마지막 줄"
  o=$(COLUMNS=60 bash "$HERE/watch_zn_gabia.sh" "$T/ok" | python3 -c 'import sys,unicodedata as u; print(max(sum(2 if u.east_asian_width(c) in "WF" else 1 for c in l.rstrip("\n")) for l in sys.stdin))'); [ "$o" -le 62 ]; chk $? "좁은 창에서 줄이 접히지 않는다 (가장 긴 줄 $o 칸)"
  o=$(PYTHON=/no/such/python bash "$HERE/watch_zn_gabia.sh" "$T/ok"); has "화면을 못 만들었다"; chk $? "⛔음성: 파이썬이 없으면 빈 화면이 아니라 까닭을 찍는다"
  mkdir -p "$T/refused"; echo "⛔ 디스크 여유가 2.0 GB 다" > "$T/refused/runner.log"
  o=$(COLUMNS=150 bash "$HERE/watch_zn_gabia.sh" "$T/refused"); has "디스크 여유가 2.0 GB"; chk $? "⛔음성: 시작을 거부당한 러너의 까닭이 화면에 나온다"
  if command -v tmux >/dev/null 2>&1; then
    tmux new-session -d -s zn_day1x "sleep 30"; o=$(bash "$HERE/watch_zn_gabia.sh" "$T/ok"); has "zn_day1 없음"; chk $? "⛔음성: 이름이 비슷한 세션 (zn_day1x) 을 우리 것으로 안 센다"
    tmux new-session -d -s zn_day1 "sleep 30"; o=$(bash "$HERE/watch_zn_gabia.sh" "$T/ok"); has "zn_day1 살아 있음"; chk $? "tmux 세션이 있으면 살아 있음"
    tmux kill-server 2>/dev/null          # TMUX_TMPDIR 이 따로라 이 시험의 서버만 닫힌다
  fi
  rm -rf "$T"; echo "  watch_zn_gabia selftest: ⭕ $ok · ⛔ $bad"; [ $bad = 0 ]
}

if [ "${1:-}" = "--selftest" ]; then selftest; exit $?; fi
screen "${1:-/data/work/runs/zn_binder_cluster_2026_12_23}"
