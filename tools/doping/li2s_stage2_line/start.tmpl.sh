#!/usr/bin/env bash
# li2s_stage2_kgy.sh — Li₂S 양극 도핑 2 단계 (UMA 순위의 위 다섯을 DFT 로 확인) 를 kgy 의 GPU 에서 시작하고 (start) · 잠깐 멈추고 (stop) · 저장소로 올린다 (upload).
#   붙이는 줄 = @DOC@ (그 줄이 이 파일의 지문을 확인하고 부른다)
#   start  = 이미 도나 → 저장소 새 판 · 지문 → 카드와 2 단계 결정이 원장에 비준돼 있나 → 디스크 → 새 원소의 PP 묶음 (GBRV v1.5 · 한 번만 받고 지문을 본다) → 입력 계획 (검사용 CPU 몇 초) →
#            tmux li2s_s2 에 러너 (GPU run · 저절로 끝난다) → 처음 점검이 지날 때까지 지켜본다. 끊겼거나 잠깐 멈춘 런이면 같은 줄로 이어 돈다 (끝난 잡은 건너뛴다).
#   stop   = 지금 잡을 걸음 끝에서 깨끗이 멈춘다 (이어 돌 수 있다)
#   upload = 끝났거나 규칙에 걸려 멈춘 런의 기록을 묶음 → 누출 검사 → 커밋 → 푸시 (GitHub 아이디 · 토큰을 묻는다). 푸시만 실패했으면 푸시만 다시 한다.
# ⛔ 못 하는 것: 판정하지 않는다 (저장소에서 li2s_stage2.py read) · 다른 프로그램을 끄지 않는다 · GPU 가 바쁜지는 러너가 본다 (비면 저절로 시작 · 6 시간 기다림) ·
#   계산 폴더를 지우지 않는다 · 에너지 · 장벽 · 띠틈을 화면에 안 찍는다 · 규칙 R1 · R2 에 걸려 멈춘 런을 이어 돌리지 않는다 (사용자 결정 뒤 새 등록).
set +H; set -o pipefail; export PYTHONUTF8=1
B=claude/friendly-meitner-lldvar; M=$HOME/lldvar; W=$HOME/work/wt_li2s_s0; R=$HOME/work/runs/li2s_s2_kgy_run1; T=li2s_s2; ME=$HOME/work/li2s_stage2_kgy.sh
PY=$HOME/apps/miniforge3/envs/uma/bin/python; PWX=$HOME/apps/qe-7.4.1-gpu/bin/pw.x; DRV=tools/doping/li2s_stage2.py
SEAL=0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe; PLAN=@PLAN@
TARGETS=@TARGETS@       # 1 단계 순위에서 만든 대상 파일 (지문은 아래 PINS)
CAP_GPUH=60     # 비용 상한 (GPU-h · 결정 D-2026-12-28-li2s-stage2-dft-check) — 넘으면 멈추고 사용자 결정
FREE_GB=30      # 빈 디스크 (GB) — 한 잡의 파동함수가 많아야 ≈ 9 GB 이고 잡이 끝나면 지운다 · 밀도와 출력이 잡마다 남는다
OUTS=@OUTS@       # 결과가 올라갈 자리 (안에 kgy_<END|STOP>_<적힌 잡 수>)
RULES="D-2026-12-08-li2s-cathode-doping-screen D-2026-12-28-li2s-stage2-dft-check"      # 원장에서 지금도 비준돼 있어야 시작한다
TAR=$HOME/work/gbrv/all_pbe_UPF_v1.5.tar.gz; TAR_URL=https://www.physics.rutgers.edu/gbrv/all_pbe_UPF_v1.5.tar.gz; TAR_SHA=4ebfeaa4c9d916c1ac2da6e89ec888fdffce096714f1956db01fea5ec9c9e4f0
IN=db/inputs/li2s_cathode_doping_stage0_2026_12_08
PINS=(
@PINS@
)

stop() { echo "⛔ $1"; exit 1; }          # 붙이는 줄이 이어서 '화면을 그대로 보내 주세요' 를 찍는다
tilde() { local h="${HOME%/}"; printf '~%s' "${1#"$h"}"; }
alive() { local p; p=$(cat "$1/runner.pid" 2>/dev/null); [ -n "$p" ] && tr '\0' ' ' 2>/dev/null < "/proc/$p/cmdline" | grep -qE 'run_li2s_stage0_kgy|li2s_stage1_kgy'; }     # 그 PID 가 정말 우리 러너인가

start() {
  export GIT_TERMINAL_PROMPT=0
  echo "kgy — GPU run (2 단계 DFT · pw.x · tmux 러너 · 하루 안팎) · CPU 는 검사만 (지문 · 입력 계획 · run 아님) · 다른 프로그램은 건드리지 않는다"
  local s P i
  for s in "$T" li2s_s1 li2s_s08 li2s_s06; do tmux has-session -t "=$s" 2>/dev/null && stop "tmux $s 가 이미 있다 — 새로 시작하지 않는다 (watch 줄로 본다)"; done
  for s in "$R" "$HOME/work/runs/li2s_s1_kgy" "$HOME/work/runs/li2s_s08_kgy_run1"; do alive "$s" && stop "러너가 아직 돈다 — $(tilde "$s")"; done
  [ -x "$PY" ] && [ -x "$PWX" ] || stop "uma python 이나 GPU pw.x 가 없다"
  [ -e "$R/STOPPED.txt" ] && grep -qE '^R[12] — ' "$R/STOPPED.txt" && stop "앞서 규칙 $(grep -oE '^R[12]' "$R/STOPPED.txt" | head -1) 에 걸려 멈춘 런이다 — 이어 돌리지 않는다 (올리기 줄 → 사용자 결정)"
  echo "== ① 저장소 새 판 — $(tilde "$W")"
  if [ -e "$W" ]; then git -C "$W" fetch -q origin "$B" && git -C "$W" checkout -q --detach FETCH_HEAD || stop "저장소의 새 판을 못 받았다"
  else git -C "$M" fetch -q origin "$B" && git -C "$M" worktree add -q --detach "$W" FETCH_HEAD || stop "저장소 사본을 못 만들었다"; fi
  echo "   판: $(git -C "$W" --no-pager log --oneline -1 | cut -c1-90)"
  ( cd "$W" && printf '%s\n' "${PINS[@]}" | sha256sum -c --quiet - ) || stop "도구나 카드가 이 스크립트가 아는 것과 다르다 — 시작하지 않았다"
  echo "   지문 ${#PINS[@]} 개 맞음"
  "$PY" - "$W/db/governance/decisions.json" $RULES <<'EOF' || stop "카드나 2 단계 결정이 원장에 비준된 것으로 없다 — 시작하지 않았다"
import json, sys
by = {}
for x in json.load(open(sys.argv[1], encoding='utf-8'))['decisions']:
    by.setdefault(x.get('id'), []).append(x)
for i in sys.argv[2:]:
    d = by.get(i, [])
    if not (len(d) == 1 and d[0].get('decision_state') == 'active' and d[0].get('status') in (None, 'active') and (d[0].get('ratification') or {}).get('state') == 'ratified'):
        sys.exit(f'   {i}: 비준된 항목이 아니다')
EOF
  echo "   카드와 2 단계 결정이 비준돼 있다"
  mkdir -p "$R" "${TAR%/*}" || stop "실행 폴더를 못 만들었다"
  i=$(df -Pk "$R" | awk 'NR == 2 {print int($4 / 1048576)}')
  [[ $i =~ ^[0-9]+$ ]] && [ "$i" -ge "${MIN_FREE_GB:-$FREE_GB}" ] || stop "디스크가 모자란다 — 빈 곳 ${i:-?} GB (${MIN_FREE_GB:-$FREE_GB} GB 넘게 필요하다) · 시작하지 않았다"
  echo "== ② 새 원소의 PP 묶음 (GBRV v1.5) 과 입력 계획 — 검사용 (CPU 몇 초 · run 아님) · 빈 디스크 $i GB"
  if ! echo "$TAR_SHA  $TAR" | sha256sum -c --quiet - > /dev/null 2>&1; then
    rm -f "$TAR.part"; curl -fsSL --retry 3 --max-time 600 -o "$TAR.part" "$TAR_URL" || { rm -f "$TAR.part"; stop "GBRV 묶음을 못 받았다 ($TAR_URL) — 시작하지 않았다"; }
    echo "$TAR_SHA  $TAR.part" | sha256sum -c --quiet - > /dev/null 2>&1 || { rm -f "$TAR.part"; stop "받은 GBRV 묶음의 지문이 다르다 — 시작하지 않았다"; }
    mv -f "$TAR.part" "$TAR" || stop "GBRV 묶음을 못 옮겼다"; echo "   받았다 — $(tilde "$TAR")"
  fi
  echo "   GBRV 묶음 지문 맞음"
  timeout 180 "$PY" "$W/$DRV" dft-plan --expect-seal "$SEAL" --targets "$W/$TARGETS" --expect-plan "$PLAN" || stop "입력 계획이 이 기계에서 다르게 나온다 — 시작하지 않았다"
  echo "== ③ 러너 — tmux $T · $(tilde "$R") · 상한 $CAP_GPUH GPU-h$([ -e "$R/s2_meta.json" ] && echo ' · 앞서 돌던 폴더라 이어 돈다')"
  rm -f "$R/state.txt" "$R/cur.txt" || stop "앞 런의 상태 글을 못 지웠다"          # 앞 런의 상태 · 지금 잡을 이번 것으로 읽지 않게 (지난 단계는 logs/phases.log 에 남는다)
  tmux new-session -d -s "$T" "MODE=S2 PY=$PY PWX=$PWX SEAL=$SEAL TARGETS=$TARGETS PP_TAR=$TAR EXPECT_PLAN=$PLAN CAP_GPUH=$CAP_GPUH bash $W/tools/doping/run_li2s_stage0_kgy.sh $W $R 2>&1 | tee -a $R/runner.log" || stop "tmux 를 못 띄웠다"
  echo "== ④ 처음 점검과 첫 잡을 기다린다 (GPU · pw.x · 봉인 · 계획) — 보통 1–2 분"
  for i in $(seq "${START_WAIT:-60}"); do
    sleep 5
    if [ ! -e "$R/state.txt" ]; then     # 새 러너가 상태를 쓰기 전 — 앞 런의 멈춤 표시를 보지 않는다
      tmux has-session -t "=$T" 2>/dev/null && continue
      sleep 1; [ -e "$R/state.txt" ] || stop "러너가 시작하지 못했다 — $(tail -n 1 "$R/runner.log" 2>/dev/null | cut -c1-200)"
    fi
    if [ -e "$R/STOPPED.txt" ]; then echo "   $(tail -n +2 "$R/STOPPED.txt" | cut -c1-300)"; stop "러너가 멈췄다"; fi
    P=$(sed -n 's/^PHASE=//p' "$R/state.txt" 2>/dev/null)
    case "$P" in J) [ -e "$R/cur.txt" ] && break;; C|END) break;; esac          # 잡 단계에 들어선 것만으로는 시작이 아니다 — 첫 잡이 떠야 시작이다
  done
  sed -n 's/^MSG=/   지금: /p' "$R/state.txt" 2>/dev/null
  case "$P" in
    END) echo "✅ 이미 다 끝난 런이다 — 올리기 줄을 붙인다. 화면은 아래 한 줄:";;
    J|C) echo "✅ 시작했다 — 저절로 끝난다 (어림 13–46 시간 · 상한 $CAP_GPUH 시간). 화면은 아래 한 줄:";;
    *) echo "✅ 러너는 떠 있고 처음 점검 중이다 (GPU 를 다른 잡이 쓰면 6 시간까지 기다렸다가 저절로 시작한다). 화면은 아래 한 줄:";;
  esac
  echo "watch -n 30 'bash \$HOME/work/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh \$HOME/work/runs/li2s_s2_kgy_run1'"
}

leaks() {   # 커밋에 넣을 파일에 홈 경로 · 계정 · 주소 · 기계 이름 · 키 꼴이 있나 (압축 파일은 풀어서) — 있거나 검사가 실패하면 멈춘다
  local u h z=$W/.li2s_gz_check; u=$(id -un); h=$(hostname)
  { find "$W/$OUT" -type f ! -name '*.gz' -exec cat {} + && find "$W/$OUT" -name '*.gz' -exec gzip -dc {} +; } > "$z" || stop "묶은 파일을 못 읽었다 — 올리지 않았다"
  grep -qaF -f <(printf '%s\n' "$HOME" "/$u/" "$u@" $(hostname -I 2>/dev/null)) "$z"; [ $? -eq 1 ] || { rm -f "$z"; stop "올릴 파일에 홈 경로 · 계정 · 주소가 있다 (또는 검사 실패) — 올리지 않았다"; }
  grep -qawF -e "$h" "$z"; [ $? -eq 1 ] || { rm -f "$z"; stop "올릴 파일에 기계 이름이 있다 — 올리지 않았다"; }
  grep -qaE -e '-----BEGIN [A-Z ]*PRIVATE KEY' -e 'gh[pousr]_[A-Za-z0-9]{30,}' -e 'hf_[A-Za-z0-9]{30,}' -e 'AKIA[0-9A-Z]{16}' "$z"; [ $? -eq 1 ] || { rm -f "$z"; stop "키 꼴 문자열이 있다 — 올리지 않았다"; }
  rm -f "$z"
}

upload() {
  echo "kgy — 결과 묶기 (검사용 CPU 수십 초 · run 아님) → 커밋 → 푸시 (GitHub 아이디 · 토큰을 묻는다) · 계산 폴더는 그대로 둔다"
  local s=STOP n
  [ -e "$R/END.txt" ] && s=END; [ "$s" = END ] || [ -e "$R/STOPPED.txt" ] || stop "아직 돌거나 잠깐 멈춤이다 (끝 표시 없음) — 끝난 뒤에"
  alive "$R" && stop "러너가 아직 산다"
  [ -e "$R/verdict.txt" ] && sed 's/^/   /' "$R/verdict.txt" | cut -c1-300
  n=$(wc -l 2>/dev/null < "$R/jobs.jsonl"); [ "${n:-0}" -gt 0 ] || stop "적힌 잡이 없다 — 올릴 것이 없다"
  OUT=$OUTS/kgy_${s}_$n
  git -C "$W" fetch -q origin "$B" || stop "저장소의 새 판을 못 받았다"
  if git -C "$W" cat-file -e "FETCH_HEAD:$OUT/SHA256SUMS" 2>/dev/null; then echo "✅ 이미 올라가 있다 — $OUT"; return 0; fi
  if git -C "$W" cat-file -e "HEAD:$OUT/SHA256SUMS" 2>/dev/null; then echo "== 앞서 만든 커밋이 있다 — 푸시만 다시 한다"
  else
    echo "== ① 저장소 새 판 — $(tilde "$W")"
    [ -e "$W/$OUT" ] && { git -C "$W" reset -q -- "$OUT"; mv "$W/$OUT" "$W.li2s_half_$(date +%m%d_%H%M%S)" || stop "앞서 만들다 만 묶음을 못 옮겼다"; echo "   앞서 만들다 만 묶음을 옆으로 옮겼다 ($(tilde "$W").li2s_half_… · 지우지 않는다)"; }
    git -C "$W" checkout -q --detach FETCH_HEAD || stop "저장소의 새 판으로 못 바꿨다"
    ( cd "$W" && printf '%s\n' "${PINS[@]}" | sha256sum -c --quiet - ) || stop "저장소의 도구가 이 계산을 시작한 것과 다르다 — 올리지 않았다"
    echo "== ② 묶기 — 대상 · 계획 · 잡 기록 · 입력 · 출력 · 새 원소의 PP · 벽시계 · SHA256SUMS"
    mkdir -p "$W/$OUTS" && timeout 900 "$PY" "$W/$DRV" export --expect-seal "$SEAL" --run "$R" --out "$W/$OUT" || stop "묶기가 멈췄다"
    ( cd "$W/$OUT" && sha256sum -c --quiet SHA256SUMS ) || stop "묶은 파일의 지문이 안 맞는다"
    echo "   지문 $(wc -l < "$W/$OUT/SHA256SUMS") 파일 · $(du -sh "$W/$OUT" | cut -f1)"
    echo "== ③ 누출 검사"; leaks; echo "   누출 0"
    git -C "$W" add "$OUT" && git -C "$W" commit -q -m "li2s cathode doping stage 2: kgy raw (DFT check of the top five, $s, $n jobs recorded)" \
      -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QtbBQvJTvwH5CtkzA6CTzs" || stop "커밋이 멈췄다"
  fi
  git -C "$W" rebase -q FETCH_HEAD || { git -C "$W" rebase --abort 2>/dev/null; stop "저장소의 새 판 위로 못 얹었다"; }
  echo "== ④ 푸시 — GitHub 아이디와 토큰을 묻는다"
  git -C "$W" push -q origin "HEAD:$B" || stop "푸시가 안 됐다 — 같은 줄을 다시 붙이면 푸시만 다시 한다"
  echo "✅ 올렸다 — $(git -C "$W" rev-parse HEAD | cut -c1-12) · $OUT"
}

case "${1:-}" in
  start) start;; upload) upload;;
  stop) alive "$R" || stop "도는 러너가 없다"; : > "$R/PAUSE_NOW"; echo "✅ 멈추라고 적어 뒀다 — 지금 잡을 걸음 끝에서 멈춘다 (길어야 15 분). 이어 돌릴 때는 시작 줄을 다시 붙인다";;
  *) echo "쓰는 법: bash li2s_stage2_kgy.sh start | stop | upload"; exit 2;;
esac
