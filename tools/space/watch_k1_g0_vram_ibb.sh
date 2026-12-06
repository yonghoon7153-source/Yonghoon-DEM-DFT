#!/usr/bin/env bash
# watch_k1_g0_vram_ibb.sh — K1 (개정 5) 시작 조건 ③ G0 selftest + VRAM 드라이런 잡 (tools/space/k1_g0_vram_ibb.sbatch) 감시 · 서버매니저 ⑤ 꼴.
#   watch -n 30 'bash $HOME/work/k1_wt/tools/space/watch_k1_g0_vram_ibb.sh <JOBID>'
#   bash watch_k1_g0_vram_ibb.sh --selftest     # 가짜 잡 폴더로 단계 · 판정 · 경고 길 (음성 포함)
# 개정 6 (kgy · Slurm 없음): watch -n 30 'K1_TMUX=k1_g0 K1_JOBDIR=$HOME/work/runs/k1_g0_vram_kgy bash <이 스크립트> kgy'
#   — K1_TMUX 가 있으면 Slurm 대신 그 tmux 세션이 살아 있는지로 '도는 중' 을 가른다 (squeue · sacct 안 부름).
# 읽는 것 (쓰지 않는다): squeue · sacct · ~/work/ibb_jobs/k1_g0_vram_<잡>/ 의 g0_*.log · g0.txt · vram_<n>_<모드>.log · gpumem.csv ·
#   judge.txt · done.txt. 판정 규칙은 잡이 부른 tools/space/k1_vram_dryrun.py judge 가 결과 전에 정한 그대로 (여기서 다시 판정하지 않는다).
# 못 하는 것: 주소 · 계정을 찍지 않는다 · 경로는 ~ 로 줄인다 · Slurm 이 없으면 (FAKE_Q 없이) 큐 줄이 비어 '큐에 없음' 이 된다.
set -u

show() {
  local J="$1" D="${K1_JOBDIR:-$HOME/work/ibb_jobs/k1_g0_vram_$1}" q run=0
  echo "══ K1 G0 · VRAM 드라이런 · 잡 $J · $(date '+%m-%d %H:%M:%S') ══"
  local qw="" t
  if [ -n "${K1_TMUX:-}" ]; then                                         # 개정 6 kgy: tmux 세션이 곧 잡
    if [ -n "${FAKE_TMUX+x}" ]; then t="$FAKE_TMUX"; elif tmux has-session -t "$K1_TMUX" 2>/dev/null; then t=up; else t=down; fi
    if [ "$t" = up ]; then echo "tmux   $K1_TMUX · 돌고 있음"; run=1; else echo "tmux   $K1_TMUX 없음 — 끝났거나 안 떴다"; fi
  else
  if [ -n "${FAKE_Q+x}" ]; then q="$FAKE_Q"; else q=$(squeue -h -j "$J" -o '%T %M %R' 2>/dev/null); fi   # %R = 돌면 노드 · 기다리면 이유
  if [ -n "$q" ]; then echo "Slurm  $q"; case "$q" in RUNNING*) run=1;; PENDING*QOS*) qw="Slurm 이 QOS 한도로 기다린다 — 같은 계정의 다른 잡이 몫을 쓰는 중이다 (자리 대기와 다르다 · 그 잡이 끝나야 뜬다)";; esac
  else echo "Slurm  큐에 없음 · sacct: $( [ -n "${FAKE_Q+x}" ] || sacct -j "$J" -X -n -o State,Elapsed,ExitCode 2>/dev/null | head -1 | xargs)"; fi
  fi
  [ -n "$qw" ] && echo "⚠      $qw"
  [ -d "$D" ] || { echo "폴더   아직 없음 — 잡이 시작하면 생긴다"; return 0; }
  case $D in "$HOME"/*) echo "폴더   ~${D#$HOME}";; *) echo "폴더   $D";; esac
  local g0=""; [ -f "$D/g0.txt" ] && g0=$(cat "$D/g0.txt")
  local line="" item key name f st warn=()
  for item in g0a g0d 2_default 2_turbo 3_default 3_turbo; do
    case $item in g0a) f="$D/g0_k1_alpha.log"; name="G0 k1_alpha";; g0d) f="$D/g0_driver.log"; name="G0 드라이버";;
      *) f="$D/vram_${item}.log"; name="$( [ "${item%%_*}" = 2 ] && echo 416 || echo 1404) ${item#*_}";; esac
    if [ -f "$f" ] && { grep -aq "^rc=" "$f" || grep -aqE "^ *selftest:? [0-9]+/[0-9]+" "$f"; }; then st="끝"
    elif [ -f "$f" ] && [ "$run" = 1 ]; then st="진행"
    elif [ -f "$f" ]; then st="멈춤"; warn+=("$name 멈춤 — 로그는 있는데 끝 줄이 없고 잡이 돌지 않는다")
    elif [ -f "$D/done.txt" ] && [[ "$g0" == "G0 fail"* ]] && [[ "$item" != g0* ]]; then st="건너뜀"
    elif [ -f "$D/done.txt" ] || [ "$run" = 0 ]; then st="멈춤"
    else st="대기"; fi
    line="$line $name [$st] ·"
  done
  echo "단계  ${line% ·}"
  [ -n "$g0" ] && echo "G0     ${g0}"
  for f in "$D"/vram_*.log; do [ -f "$f" ] && grep -a "^VRAM" "$f" | tail -1 | sed 's/^/MD     /' | cut -c1-200; done
  if [ -s "$D/gpumem.csv" ]; then
    local now="" mx; mx=$(awk -F', *' '$2 ~ /^[0-9]+$/ {if ($2 > m) m = $2} END {printf "%.1f", m/1024}' "$D/gpumem.csv")
    [ -f "$D/done.txt" ] || now=" · 지금 $(tail -1 "$D/gpumem.csv" | awk -F', *' '{printf "%.1f", $2/1024}') GB"
    echo "GPU    1 장${now} · 최대 ${mx} GB / 24 (잡의 nvidia-smi 표본$( [ -n "${K1_TMUX:-}" ] && echo ' · 카드 전체 — 다른 사람 화면 앱 포함'))"
  fi
  for f in "$D"/vram_*.log "$D"/g0_*.log; do
    [ -f "$f" ] || continue
    grep -anE "Traceback|^[A-Za-z]*Error:|Killed|CUDA error" "$f" | grep -v "^[0-9]*:VRAM" | tail -1 | while IFS= read -r x; do echo "⚠      $(basename "$f"):${x:0:150}"; done
  done
  local w; for w in "${warn[@]+"${warn[@]}"}"; do echo "⚠      $w"; done
  [ -f "$D/done.txt" ] && echo "끝     $(cat "$D/done.txt")"
  [ -f "$D/judge.txt" ] && cat "$D/judge.txt"
  return 0
}

selftest() {
  local T ok=0 bad=0 o; T=$(mktemp -d)
  chk() { if echo "$o" | grep -q -- "$2"; then ok=$((ok + 1)); else bad=$((bad + 1)); echo "  ✗ $1 — '$2' 없음"; echo "$o" | sed 's/^/      /'; fi; }
  nchk() { if echo "$o" | grep -q -- "$2"; then bad=$((bad + 1)); echo "  ✗ [음성] $1 — '$2' 가 나왔다"; else ok=$((ok + 1)); fi; }
  local D="$T/work/ibb_jobs/k1_g0_vram_777"
  # ① 도는 중: G0 끝 (통과) · 416 default 진행
  mkdir -p "$D"; echo "selftest: 221/221" > "$D/g0_k1_alpha.log"; printf '\n  selftest 48/48 통과\n' > "$D/g0_driver.log"
  echo "G0 pass · k1_alpha 'selftest: 221/221' · 드라이버 'selftest 48/48 통과'" > "$D/g0.txt"; echo "loading" > "$D/vram_2_default.log"
  printf '0, 1200\n0, 5300\n0, 4100\n' > "$D/gpumem.csv"
  o=$(HOME="$T" FAKE_Q="RUNNING 3:10 gpu02" show 777)
  chk "머리" "══ K1 G0 · VRAM 드라이런 · 잡 777"; chk "Slurm" "Slurm  RUNNING 3:10 gpu02"; chk "폴더 ~" "폴더   ~/work/ibb_jobs/k1_g0_vram_777"
  chk "단계" "G0 k1_alpha \[끝\] · G0 드라이버 \[끝\] · 416 default \[진행\] · 416 turbo \[대기\]"; chk "G0 줄" "G0     G0 pass"
  chk "GPU 지금 · 최대" "GPU    1 장 · 지금 4.0 GB · 최대 5.2 GB"; nchk "판정 아직 없음" "판정"
  # ② 다 끝: VRAM 줄 · 판정 · '지금' 없음
  for k in 2_default 2_turbo 3_default 3_turbo; do printf 'VRAM %s: ok · torch 예약 최대 3000 MiB\nrc=0\n' "$k" > "$D/vram_$k.log"; done
  echo "RC=0 G0=pass WALL_S=600" > "$D/done.txt"; printf '판정   416 원자 · default ok → fits (10 스텝 OOM 없음)\n판정   1404 원자 · default ok → fits (10 스텝 OOM 없음)\n' > "$D/judge.txt"
  o=$(HOME="$T" FAKE_Q="" show 777)
  chk "끝 단계" "1404 turbo \[끝\]"; chk "VRAM 줄" "MD     VRAM 3_turbo: ok"; chk "끝" "끝     RC=0 G0=pass"; chk "판정" "판정   1404 원자 · default ok → fits"
  nchk "끝난 잡엔 지금 없음" "지금"; nchk "경고 없음" "⚠"
  # ③ [음성] G0 실패 → VRAM 은 건너뜀
  rm -f "$D"/vram_*.log; echo "G0 fail · k1_alpha 'selftest: 220/221' · 드라이버 'selftest 48/48 통과'" > "$D/g0.txt"
  echo "RC=0 G0=fail WALL_S=30" > "$D/done.txt"; printf '판정   416 원자 — 기록 없음 (돌지 않았다)\n' > "$D/judge.txt"
  o=$(HOME="$T" FAKE_Q="" show 777)
  chk "[음성] G0 실패 줄" "G0     G0 fail"; chk "[음성] 건너뜀" "416 default \[건너뜀\]"; chk "[음성] 기록 없음 판정" "기록 없음"
  # ④ [음성] 잡이 사라졌는데 끝 줄 없음 → 멈춤 + 경고 · Traceback
  rm -f "$D/done.txt" "$D/judge.txt" "$D/g0.txt"; printf 'Traceback (most recent call last):\nRuntimeError: CUDA error: an illegal memory access\n' > "$D/vram_2_turbo.log"
  printf 'VRAM 2_default: ok\nrc=0\n' > "$D/vram_2_default.log"
  o=$(HOME="$T" FAKE_Q="" show 777)
  chk "[음성] 멈춤" "416 turbo \[멈춤\]"; chk "[음성] 멈춤 경고" "416 turbo 멈춤 — 로그는 있는데"; chk "[음성] Traceback" "⚠      vram_2_turbo.log:.*CUDA error"
  # ⑤ 폴더 없음
  o=$(HOME="$T" FAKE_Q="PENDING 0:00 (Resources)" show 888); chk "대기 중 폴더 없음" "아직 없음 — 잡이 시작하면"; chk "PENDING" "Slurm  PENDING"
  nchk "자리 대기는 경고 없음" "QOS 한도"
  o=$(HOME="$T" FAKE_Q="PENDING 0:00 (QOSMaxGRESPerUser)" show 888); chk "[음성] QOS 대기 경고" "⚠      Slurm 이 QOS 한도로 기다린다"
  # ⑥ 개정 6 kgy tmux: 도는 중 (G0 끝 · 416 default 진행) — Slurm 줄이 없어야 한다
  local K="$T/work/runs/k1_g0_vram_kgy"; mkdir -p "$K"; echo "selftest: 221/221" > "$K/g0_k1_alpha.log"; printf 'selftest 48/48 통과\n' > "$K/g0_driver.log"
  echo "G0 pass · k1_alpha 'selftest: 221/221' · 드라이버 'selftest 48/48 통과'" > "$K/g0.txt"; echo "loading" > "$K/vram_2_default.log"; printf '0, 4900\n0, 9100\n' > "$K/gpumem.csv"
  o=$(HOME="$T" K1_TMUX=k1_g0 K1_JOBDIR="$K" FAKE_TMUX=up show kgy)
  chk "tmux 도는 중" "tmux   k1_g0 · 돌고 있음"; chk "tmux 단계 진행" "416 default \[진행\]"; chk "tmux 폴더" "폴더   ~/work/runs/k1_g0_vram_kgy"
  chk "공유 GPU 표지" "카드 전체 — 다른 사람 화면 앱 포함"; nchk "[음성] tmux 모드엔 Slurm 줄 없음" "Slurm"
  # ⑦ [음성] tmux 가 사라졌는데 끝 줄 · done 없음 → 멈춤 + 경고
  o=$(HOME="$T" K1_TMUX=k1_g0 K1_JOBDIR="$K" FAKE_TMUX=down show kgy)
  chk "[음성] tmux 없음" "tmux   k1_g0 없음"; chk "[음성] tmux 멈춤" "416 default \[멈춤\]"; chk "[음성] tmux 멈춤 경고" "416 default 멈춤 — 로그는 있는데"
  # ⑧ tmux 끝 · done · 판정
  printf 'VRAM 416 default: ok\nrc=0\n' > "$K/vram_2_default.log"; echo "RC=0 G0=pass WALL_S=900" > "$K/done.txt"
  printf '판정   416 원자 · default ok → fits (10 스텝 OOM 없음)\n' > "$K/judge.txt"
  o=$(HOME="$T" K1_TMUX=k1_g0 K1_JOBDIR="$K" FAKE_TMUX=down show kgy)
  chk "tmux 끝" "끝     RC=0 G0=pass WALL_S=900"; chk "tmux 판정" "판정   416 원자 · default ok → fits"; nchk "[음성] 끝난 tmux 잡에 멈춤 경고 없음" "멈춤 — 로그는"
  rm -rf "$T"; echo "selftest ${ok}/$((ok + bad))"; [ "$bad" = 0 ]
}

case "${1:-}" in
  --selftest) selftest;;
  "") echo "쓰는 법: bash watch_k1_g0_vram_ibb.sh <JOBID>"; exit 2;;
  *) show "$1";;
esac
