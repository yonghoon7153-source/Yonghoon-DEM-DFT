#!/usr/bin/env bash
# li2s_refs_kgy.sh — Li₂S 양극 도핑 0 단계 S0-6 · S0-7 (UMA 역방향 힘 + 기준상 이완 → 이긴 상만 DFT vc-relax) 을 kgy 에서 시작하고 (start) 끝난 뒤 저장소로 올린다 (upload).
#   붙이는 줄 = kb/projects/li2s_stage0_s067_kgy_blocks_2026_12_23.md (그 줄이 이 파일의 지문을 확인하고 부른다)
#   start  = 이미 도나 → 저장소 새 판 · 지문 → 부피 규칙 결정이 원장에 비준돼 있나 → 입력 계획 (검사용 CPU ≈ 10 초) → tmux li2s_s06 에 러너 (GPU run · 저절로 끝난다) → 처음 점검이 지날 때까지 보여 준다.
#            끊겼거나 잠깐 멈췄거나 고르기에서 멈춘 런이면 같은 줄로 이어 돈다 (끝난 과제 · 잡은 건너뛴다 — 12-24 에 멈춘 폴더는 UMA 155 를 다시 안 돌고 고르기부터).
#   upload = 끝난 실행 폴더를 묶음 → 누출 검사 → 커밋 → 푸시 (GitHub 아이디 · 토큰을 묻는다). 앞서 커밋까지 됐는데 푸시만 실패했으면 푸시만 다시 한다.
#            이어 돌리기 전 (12-24 에 멈춘 그대로) 이면 올리지 않는다 — 그 기록은 이미 $OLD 에 있고, 새 자리에 먼저 올리면 이어 돈 결과를 못 올린다.
# ⛔ 못 하는 것: 판정하지 않는다 (러너 · 구동기 몫 · G0 판정은 저장소에서) · 다른 프로그램을 끄지 않는다 · GPU 가 바쁜지는 러너가 본다 (비면 저절로 시작 · 6 시간 기다림) ·
#   계산 폴더를 지우지 않는다 · 원격이 그 사이 바뀌면 커밋을 그 위로 옮겨 얹는다 (같은 파일을 건드린 커밋이면 멈춘다).
set +H; set -o pipefail; export PYTHONUTF8=1
B=claude/friendly-meitner-lldvar; M=$HOME/lldvar; W=$HOME/work/wt_li2s_s0; R=$HOME/work/runs/li2s_s06_kgy_run1; T=li2s_s06
PY=$HOME/apps/miniforge3/envs/uma/bin/python; PWX=$HOME/apps/qe-7.4.1-gpu/bin/pw.x; DRV=tools/doping/li2s_stage0_refs.py
SEAL=0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe; PLAN=e41be446f257ca58bb22f6909f8300d8a33b5753b7e31a3d068cb8cba0d7e45a
CAP_GPUH=10     # vc-relax 몫의 비용 상한 (GPU-h) — 카드의 '기준상 vc-relax ≤ 6 잡' 안에서 더 조인 값 · 넘으면 멈추고 사용자 결정
UMA_CAP_H=6     # UMA 몫의 시간 상한 (시간) — 넘으면 멈추고 사용자 결정
OLD=db/raw/li2s_cathode_doping_stage0_2026_12_23/kgy_s067      # 12-24 고르기에서 멈춘 기록 (올라가 있다 · 안 건드린다)
OUT=db/raw/li2s_cathode_doping_stage0_2026_12_24/kgy_s07       # 이어 돈 결과가 올라갈 자리
RULE=D-2026-12-24-li2s-stage0-volume-guard      # 부피 규칙 결정 — 원장에서 비준돼 있어야 시작한다 (원장은 날마다 바뀌어 지문으로 안 묶고 그 항목만 읽는다)
IN=db/inputs/li2s_cathode_doping_stage0_2026_12_08
PINS=(
  "ffa4357d6e719d72d8863cadded7dbc81e9367b6740937dab6692a0988322613  tools/doping/li2s_stage0_refs.py"
  "ba7c2888509ba01f537c8162156395e44dc41433e87492d0f50170983e2e98bb  tools/doping/li2s_stage0_run.py"
  "717d5701793cbc6ecfad8541ff3c28fd69da714838d4c083c1364771241dacab  tools/doping/run_li2s_stage0_kgy.sh"
  "27512b3465b8ebe4af612d26da1003b8544180e692b17226db4c6018af1e868c  tools/doping/watch_li2s_stage0.sh"
  "d0292a02ea38ba14ea4f1dbf600af3b336a53145790babbbc572dcc098d1522a  tools/doping/li2s_screen.py"
  "9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095  tools/doping/li2s_orbits.py"
  "7f6d083256aeff1c20549a2a926b9ac3d93eea68fe938d4295098d0c2de2a78a  tools/doping/run_uma_screening.py"
  "f7ccf0edf3572e62b318e8b6166cec2365337e23fef10eeecb1940bd0fbb9e05  tools/doping/_provenance.py"
  "59d0cad60e9631230d028297e053dbb3f43f704decbe13e83fe3c8511d6006fa  tools/cascade/dissolution_energy.py"
  "40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163  tools/sei/build_neb_inputs.py"
  "d372044fb5da58a010a7777ec37e82df59865a47523e11c3d9511d1154c61c12  tools/sei/collect_neb.py"
  "de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53  tools/lib/qe_gpu_runtime.sh"
  "5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777  db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json"
  "6c2a0c33c45cb462fc92676470228fee35d84985397768d1765e4c2ece77ed24  $IN/manifest.json"
  "5eda0478b1eee6d941ddd54f720e29128f3c86ee8ee14bc34728b96a6c3e16da  $IN/pseudo/SHA256SUMS"
)

stop() { echo "⛔ $1"; exit 1; }          # 붙이는 줄이 이어서 '화면을 그대로 보내 주세요' 를 찍는다
tilde() { local h="${HOME%/}"; printf '~%s' "${1#"$h"}"; }
alive() { local p; p=$(cat "$1/runner.pid" 2>/dev/null); [ -n "$p" ] && tr '\0' ' ' < "/proc/$p/cmdline" 2>/dev/null | grep -q run_li2s_stage0_kgy; }     # 그 PID 가 정말 우리 러너인가

start() {
  export GIT_TERMINAL_PROMPT=0
  echo "kgy — GPU run (UMA 단일점 · 이완 155 과제 → DFT vc-relax 최대 6 잡 · pw.x · tmux 러너) · CPU 는 검사만 (지문 · 입력 계획 · run 아님) · 다른 프로그램은 건드리지 않는다"
  local s P i
  for s in "$T" li2s_s05 li2s_s04; do tmux has-session -t "=$s" 2>/dev/null && stop "tmux $s 가 이미 있다 — 새로 시작하지 않는다 (watch 줄로 본다)"; done
  for s in "$R" "$HOME/work/runs/li2s_s05_kgy_run1"; do alive "$s" && stop "러너가 아직 돈다 — $(tilde "$s")"; done
  [ -x "$PY" ] && [ -x "$PWX" ] || stop "uma python 이나 GPU pw.x 가 없다"
  echo "== ① 저장소 새 판 — $(tilde "$W")"
  if [ -e "$W" ]; then git -C "$W" fetch -q origin "$B" && git -C "$W" checkout -q --detach FETCH_HEAD || stop "저장소의 새 판을 못 받았다"
  else git -C "$M" fetch -q origin "$B" && git -C "$M" worktree add -q --detach "$W" FETCH_HEAD || stop "저장소 사본을 못 만들었다"; fi
  echo "   판: $(git -C "$W" log --oneline -1 | cut -c1-90)"
  ( cd "$W" && printf '%s\n' "${PINS[@]}" | sha256sum -c --quiet - ) || stop "도구나 카드가 이 스크립트가 아는 것과 다르다 — 시작하지 않았다"
  echo "   지문 ${#PINS[@]} 개 맞음"
  "$PY" - "$W/db/governance/decisions.json" "$RULE" <<'EOF' || stop "부피 규칙 결정 $RULE 이 원장에 비준된 것으로 없다 (승인 전) — 시작하지 않았다 · 승인이 저장소에 올라간 뒤 같은 줄을 다시"
import json, sys
d = [x for x in json.load(open(sys.argv[1], encoding='utf-8'))['decisions'] if x.get('id') == sys.argv[2]]
ok = len(d) == 1 and d[0].get('decision_state') == 'active' and d[0].get('status') in (None, 'active') and (d[0].get('ratification') or {}).get('state') == 'ratified'
sys.exit(0 if ok else 1)
EOF
  echo "   부피 규칙 결정이 비준돼 있다 ($RULE)"
  echo "== ② 입력 계획 — 검사용 (CPU ≈ 10 초 · 원자료 다시 셈 · run 아님)"
  timeout 180 "$PY" "$W/$DRV" dft-plan --expect-seal "$SEAL" --expect-plan "$PLAN" || stop "입력 계획이 이 기계에서 다르게 나온다 — 시작하지 않았다"
  echo "== ③ 러너 — tmux $T · $(tilde "$R") · vc-relax 상한 $CAP_GPUH GPU-h · UMA 상한 $UMA_CAP_H 시간$([ -e "$R/refs_meta.json" ] && echo ' · 앞서 돌던 폴더라 이어 돈다')"
  mkdir -p "$R" && rm -f "$R/state.txt" || stop "실행 폴더를 못 만들었다"          # 앞 런의 상태 글을 이번 것으로 읽지 않게 (지난 단계는 logs/phases.log 에 남는다)
  tmux new-session -d -s "$T" "MODE=S06 PY=$PY PWX=$PWX SEAL=$SEAL EXPECT_PLAN=$PLAN CAP_GPUH=$CAP_GPUH UMA_CAP_H=$UMA_CAP_H bash $W/tools/doping/run_li2s_stage0_kgy.sh $W $R 2>&1 | tee -a $R/runner.log" || stop "tmux 를 못 띄웠다"
  echo "== ④ 처음 점검을 기다린다 (GPU · pw.x · 봉인 · UMA 가중치 · 계획) — 보통 1–3 분"
  for i in $(seq "${START_WAIT:-60}"); do
    sleep 5
    if [ ! -e "$R/state.txt" ]; then     # 새 러너가 상태를 쓰기 전 — 앞 런의 멈춤 표시를 보지 않는다
      tmux has-session -t "=$T" 2>/dev/null && continue
      sleep 1; [ -e "$R/state.txt" ] || stop "러너가 시작하지 못했다 — $(tail -n 1 "$R/runner.log" 2>/dev/null | cut -c1-200)"
    fi
    if [ -e "$R/STOPPED.txt" ]; then echo "   $(tail -n +2 "$R/STOPPED.txt" | cut -c1-300)"; stop "러너가 멈췄다"; fi
    P=$(sed -n 's/^PHASE=//p' "$R/state.txt" 2>/dev/null)
    case "$P" in V|P|J|C|END) break;; esac
  done
  sed -n 's/^MSG=/   지금: /p' "$R/state.txt" 2>/dev/null
  case "$P" in
    END) echo "✅ 이미 다 끝난 런이다 — 올리기 줄을 붙인다. 화면은 아래 한 줄:";;
    V|P|J|C) echo "✅ 시작했다 — 저절로 끝난다 (보통 하루 저녁). 화면은 아래 한 줄:";;
    *) echo "✅ 러너는 떠 있고 처음 점검 중이다 (GPU 를 다른 잡이 쓰면 6 시간까지 기다렸다가 저절로 시작한다). 화면은 아래 한 줄:";;
  esac
  echo "watch -n 30 'bash \$HOME/work/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh \$HOME/work/runs/li2s_s06_kgy_run1'"
}

leaks() {   # 커밋에 넣을 파일에 홈 경로 · 계정 · 주소 · 기계 이름 · 키 꼴이 있나 (압축 파일은 풀어서) — 있거나 검사가 실패하면 멈춘다
  local u h; u=$(id -un); h=$(hostname)
  git -C "$W" grep -qIF --cached -f <(printf '%s\n' "$HOME" "/$u/" "$u@" $(hostname -I 2>/dev/null)) -- "$OUT"; [ $? -eq 1 ] || stop "올릴 파일에 홈 경로 · 계정 · 주소가 있다 (또는 검사 실패) — 올리지 않았다"
  git -C "$W" grep -qIwF --cached -e "$h" -- "$OUT"; [ $? -eq 1 ] || stop "올릴 파일에 기계 이름이 있다 — 올리지 않았다"
  git -C "$W" grep -qIE --cached -e '-----BEGIN [A-Z ]*PRIVATE KEY' -e 'gh[pousr]_[A-Za-z0-9]{30,}' -e 'hf_[A-Za-z0-9]{30,}' -e 'AKIA[0-9A-Z]{16}' -e 'sk-[A-Za-z0-9]{30,}' -- "$OUT"; [ $? -eq 1 ] || stop "키 꼴 문자열이 있다 — 올리지 않았다"
  find "$W/$OUT" -name '*.gz' -exec gzip -dc {} + > "$W/.li2s_gz_check" || stop "압축 파일을 못 풀었다 — 올리지 않았다"
  grep -qaF -e "$HOME" -e "/$u/" -e "$u@" "$W/.li2s_gz_check"; [ $? -eq 1 ] || { rm -f "$W/.li2s_gz_check"; stop "압축 파일 안에 홈 경로 · 계정이 있다 — 올리지 않았다"; }
  grep -qawF -e "$h" "$W/.li2s_gz_check"; [ $? -eq 1 ] || { rm -f "$W/.li2s_gz_check"; stop "압축 파일 안에 기계 이름이 있다 — 올리지 않았다"; }
  rm -f "$W/.li2s_gz_check"
}

upload() {
  echo "kgy — 결과 묶기 (검사용 CPU 수십 초 · run 아님) → 커밋 → 푸시 (GitHub 아이디 · 토큰을 묻는다) · 계산 폴더는 그대로 둔다"
  [ -e "$R/END.txt" ] || [ -e "$R/STOPPED.txt" ] || stop "아직 돌거나 잠깐 멈춤이다 (끝 표시 없음) — 끝난 뒤에"
  alive "$R" && stop "러너가 아직 산다"
  [ -e "$R/verdict.txt" ] && sed 's/^/   /' "$R/verdict.txt" | cut -c1-300
  git -C "$W" fetch -q origin "$B" || stop "저장소의 새 판을 못 받았다"
  git -C "$W" show "FETCH_HEAD:$OLD/STOPPED.txt" 2>/dev/null | cmp -s - "$R/STOPPED.txt" && stop "12-24 에 멈춘 그대로다 — 그 기록은 이미 올라가 있다 ($OLD) · 시작 줄로 이어 돌린 뒤에 올린다"
  if git -C "$W" cat-file -e "FETCH_HEAD:$OUT/SHA256SUMS" 2>/dev/null; then echo "✅ 이미 올라가 있다 — $OUT"; return 0; fi
  if git -C "$W" cat-file -e "HEAD:$OUT/SHA256SUMS" 2>/dev/null; then echo "== 앞서 만든 커밋이 있다 — 푸시만 다시 한다"
  else
    echo "== ① 저장소 새 판 — $(tilde "$W")"
    [ -e "$W/$OUT" ] && { git -C "$W" reset -q -- "$OUT"; mv "$W/$OUT" "$W.li2s_half_$(date +%m%d_%H%M%S)" || stop "앞서 만들다 만 묶음을 못 옮겼다"; echo "   앞서 만들다 만 묶음을 옆으로 옮겼다 ($(tilde "$W").li2s_half_… · 지워도 된다)"; }
    git -C "$W" checkout -q --detach FETCH_HEAD || stop "저장소의 새 판으로 못 바꿨다"
    echo "== ② 묶기 — UMA 기록 · 고르기 · 잡 입력 · 출력 · 벽시계 · SHA256SUMS"
    timeout 600 "$PY" "$W/$DRV" export --expect-seal "$SEAL" --run "$R" --out "$W/$OUT" || stop "묶기가 멈췄다"
    ( cd "$W/$OUT" && sha256sum -c --quiet SHA256SUMS ) || stop "묶은 파일의 지문이 안 맞는다"
    echo "   지문 $(wc -l < "$W/$OUT/SHA256SUMS") 파일 · $(du -sh "$W/$OUT" | cut -f1)"
    echo "== ③ 누출 검사"
    git -C "$W" add "$OUT" || stop "git add 가 멈췄다"
    leaks; echo "   누출 0"
    git -C "$W" commit -q -m "li2s cathode doping stage 0: kgy S0-6/S0-7 raw (reverse UMA rows, UMA reference phases, DFT vc-relax of the winning phases)" \
      -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QtbBQvJTvwH5CtkzA6CTzs" || stop "커밋이 멈췄다"
  fi
  git -C "$W" rebase -q FETCH_HEAD || { git -C "$W" rebase --abort 2>/dev/null; stop "저장소의 새 판 위로 못 얹었다"; }
  echo "== ④ 푸시 — GitHub 아이디와 토큰을 묻는다"
  git -C "$W" push -q origin "HEAD:$B" || stop "푸시가 안 됐다 — 같은 줄을 다시 붙이면 푸시만 다시 한다"
  echo "✅ 올렸다 — $(git -C "$W" rev-parse HEAD | cut -c1-12) · $OUT"
}

case "${1:-}" in start) start;; upload) upload;; *) echo "쓰는 법: bash li2s_refs_kgy.sh start | upload"; exit 2;; esac
