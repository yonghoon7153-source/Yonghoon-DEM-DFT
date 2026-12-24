#!/usr/bin/env bash
# zn2_start.sh <hit2|gabia|kgy> [start|stop|upload] — Zn 배터리 2 단계의 첫 묶음 (줄여도 되는지 확인하는 여덟 종 · 분자 계산 ORCA) 을 이 기계의 CPU 에서 돌린다.
#   start (안 적으면 이것)  시작한다 — 세웠거나 꺼진 뒤 이어 돌릴 때도 같은 줄이다 (끝난 잡은 다시 안 돈다)
#   stop                    세운다 — 돌던 잡 하나만 버려진다
#   upload                  끝난 결과를 저장소의 새 폴더 하나로 올린다 (GitHub 아이디 · 토큰을 묻는다)
#   붙이는 줄 · watch = kb/projects/zn_step2_start_lines_2026_12_24.md. 종 하나는 한 기계에서 끝까지 돈다 (카드 개정 1) — 아래 표를 시작한 뒤에 바꾸지 않는다.
#   바꿀 수 있는 것 (환경 변수): RETRY=1 — 기계 탓으로 멈춘 잡을 한 번 더 돌린다.
# 시작의 순서: ① 이미 도나 · 기계 → ② 필요한 파일만 풀기 (work/zn2_tools/<판>) → ③ 지문 · 세트 · 비준 → (gabia 의 첫 번만 ③-1: 물 넷 · I2 를 돌려 hit2 와 맞댄다 · ≈ 2 분) → ④ tmux zn2 에서 시작.
# ⛔ 못 하는 것: ORCA 를 깔지 않는다 · 다른 기계가 같은 종을 도는지 모른다 (표가 나눠 둔다) · 다른 프로그램을 끄지 않는다 · 꺼진 잡을 중간에서 잇지 않는다 (그 잡만 처음부터) · 결과를 판정하지 않는다.
set +H; set -o pipefail; export GIT_TERMINAL_PROMPT=0 PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
SET=db/inputs/zn_step2a_2026_12_24; NAME=zn2a_2026_12_24; T=zn2
CARD=db/properties/zn_binder_cluster_estimand_2026_12_23.json; SET1=db/inputs/zn_binder_cluster_2026_12_23
SRC=db/raw/zn_binder_cluster_2026_12_23/hit2_1223_190905; WANT=be56e235d838bc1aad5be721166527501db57e0238d30a71ba759eb930b5c59c; JOBS=h2o_r2_gas,h2o_r2_smd,h2o_b3g_smd,h2o_r2_cpcm,i2_r2_smd18
PINS="552d9f23a1632d5c2bc38e2565c43219b5c1ac7912d2dc1ba1f1bc5ba7d0122b  tools/zn/zn_funnel.py
9cc0104f790ee95e5e3b19158e2e7d19b59a07e40c505b25e2ef4b7a326bae93  tools/zn/zn_search.py
faf1a3cc4abce81c70e8bb8d20b3a01b156a513bc7fa3bfd6fac7af0f4bd1ea5  tools/zn/zn_orca.py
7092669d51dfb40e9ed2dea5827db31566a58139766fe5a42bcfcddfce8ddbfe  tools/zn/zn_starts.py
27e222ca6e248356fadf4d22754fb691b1074677ebeb5026aae63bb86799ffea  tools/zn/zn_seed.py
ea8b39c66e3f0baffaa49e6d59d79fdad92f4d4daab5cd2c832854896e6a17df  tools/zn/zn_collect.py
cdcb4b76ac862e294d7c05ff17d042caa2f1a35c88c8ee7f78a37467363c99b1  tools/sdcp/orca_mpi_env.sh
098bd61065b53654195ebf55ff45da29d1459690b80ad1337ce9e88ac96de553  db/inputs/zn_step2a_2026_12_24/SHA256SUMS"

stop() { echo "⛔ $1"; exit 1; }          # 붙이는 줄이 이어서 '화면을 그대로 보내 주세요' 를 찍는다
case "$1" in      # 저장소 사본 · 작업 자리 · 프로그램 자리 · ORCA 에 맞는 MPI (비면 러너가 찾는다) · 비켜서 쓸 코어의 최소 · 종
  hit2)  M=$HOME/work/zn_day1_repo; K=$HOME/work; A=$HOME/apps; P=$A/openmpi-4.1.6/lib; MIN=4; SP="zn_paa3rr_m";;
  gabia) M=/data/work/repo; K=/data/work; A=/data/apps; P=; MIN=4; SP="i3 paa1_h i3_paa1_h zn_paa1_m zn_paa1_h";;
  kgy)   M=$HOME/lldvar; K=$HOME/work; A=$HOME/apps; P=$A/openmpi-4.1.6/lib; MIN=3; SP="paa1_m i3_paa1_m paa3rr_m";;
  *) stop "기계 이름이 없다 — hit2 · gabia · kgy 가운데 하나";;
esac
O=$A/orca-6.1.1/orca; R=$K/runs/$NAME; short() { echo "${1/#$HOME/\~}"; }
use() { env ${P:+LD_LIBRARY_PATH="$P"} "$@"; }

case "${2:-start}" in
  start) ;;
  stop) tmux kill-session -t "=$T" 2> /dev/null || echo "   tmux $T 가 없다 — 이미 안 돌고 있다"
    for i in $(seq 60); do [ -e "$R/.lock" ] || break; sleep 1; done; tail -n 2 "$R/runner.log"
    [ -e "$R/.lock" ] && stop "아직 남은 것이 있다"; echo "✅ 멈췄다 — 끝난 잡은 그대로 있다 (이어 돌릴 때는 시작한 줄을 다시 붙인다)"; exit 0;;
  upload) D=$(cat "$R/TOOLS" 2> /dev/null) && ( cd "$D" && sha256sum -c --quiet ZN2_PINS ) || stop "올릴 폴더나 도구가 없다 ($(short "$R"))"
    exec python3 -I -X utf8 -B "$D/tools/zn/zn_collect.py" --work "$R" --repo "$M" --dest "db/raw/${SET##*/}" --label "$1" --pack;;
  *) stop "할 일은 start · stop · upload 가운데 하나다";;
esac

echo "CPU ORCA (분자 계산 · GPU 를 안 쓴다) — $1 · 종: $SP · 다른 프로그램은 건드리지 않는다"
echo "== ① 이미 도나 · 기계"
tmux has-session -t "=$T" 2> /dev/null && stop "tmux $T 가 이미 있다 — 새로 시작하지 않는다 (watch 줄로 본다)"
[ -x "$O" ] || stop "ORCA 가 없다 ($(short "$O")) — 이 줄이 맞는 기계인가"
PY=$(command -v python3) && "$PY" -I -c 'import sys; sys.exit(sys.version_info < (3, 8))' || stop "python3 이 3.8 보다 낮다"
free -g | sed -n 1,2p; echo "   CPU 를 많이 쓰는 것: $(ps -eo pcpu,comm --sort=-pcpu --no-headers | head -4 | awk '{ printf "%s %s%% · ", $2, $1 }')"

echo "== ② 파일 풀기"
F="$(printf '%s\n' "$PINS" | awk '$2 !~ /SHA256SUMS$/ { print $2 }' | tr '\n' ' ')$SET $CARD db/governance/decisions.json"; [ "$1" = gabia ] && F="$F $SET1 $SRC"
REV=$(git -C "$M" rev-parse --verify -q 'FETCH_HEAD^{commit}') || stop "저장소 사본에 받은 판이 없다 ($(short "$M"))"
[ "$1" = kgy ] && git -C "$M" config --get-regexp '^(remote\..*\.(promisor|partialclonefilter)|extensions\.partialclone)$' > /dev/null && stop "~/lldvar 가 파일 내용을 빼고 받은 사본이다 — 이 기계의 옛 git 은 거기서 파일을 못 푼다"
D=$K/zn2_tools/${REV:0:12}; mkdir -p "$D" && git -C "$M" archive "$REV" $F | tar -x -C "$D" || stop "필요한 파일을 못 풀었다"
echo "   판: $(git -C "$M" --no-pager log -1 --format='%h %s' "$REV")"

echo "== ③ 지문 · 세트 · 비준"
printf '%s\n' "$PINS" > "$D/ZN2_PINS" && ( cd "$D" && sha256sum -c --quiet ZN2_PINS && "$PY" tools/zn/zn_funnel.py check "$SET" --approved ) || stop "지문이나 비준이 안 맞는다 — 시작하지 않았다"
if [ "$1" = gabia ] && [ ! -e "$R/RUNNER.json" ]; then
  C=$K/runs/zn_gabia_check_$(date +%m%d_%H%M%S); echo "== ③-1 이 기계에서 처음이다 — 물 넷 · I2 를 돌려 hit2 의 에너지와 맞댄다 (≈ 2 분)"
  echo "   (마지막 i2_r2_smd18 은 ⛔ 로 나와도 된다 — hit2 에서도 그랬다. 계산은 끝났고 우리 읽기 도구가 열화학 절을 못 읽는 것이다. NUMHESS 안내는 따르지 않는다)"
  ( cd "$D" && use "$PY" tools/zn/zn_orca.py run --work "$C" --orca "$O" --stages probe --min_np 2 ) || stop "점검이 멈췄다 — 바로 위의 ⛔ 줄이 까닭이다"
  "$PY" "$D/tools/zn/zn_seed.py" --src "$D/$SRC" --same "$C" --jobs "$JOBS" --want "$WANT" || stop "hit2 와 다르다 — 이 기계의 ORCA 를 쓰지 않는다"
fi

echo "== ④ 시작 — tmux $T · 로그 $(short "$R")/runner.log"
mkdir -p "$R" && echo "$D" > "$R/TOOLS" && touch "$R/runner.log" && N=$(wc -l < "$R/runner.log") && cat > "$R/watch.sh" <<W || stop "실행 폴더를 못 만들었다"
export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
exec "$PY" "$D/tools/zn/zn_funnel.py" status "$D/$SET" --work "$R" --width "\${COLUMNS:-150}"
W
tmux new-session -d -s $T "cd '$D' && export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 ${P:+LD_LIBRARY_PATH='$P'} && exec '$PY' tools/zn/zn_funnel.py run '$SET' --work '$R' --orca '$O' --species $SP --min_np $MIN $([ "${RETRY:-0}" = 1 ] && echo --retry) >> '$R/runner.log' 2>&1" || stop "tmux 를 못 띄웠다"
new() { tail -n +$((N + 1)) "$R/runner.log"; }
echo "   첫 잡이 끝나는지 5 분까지 지켜본다 (안 끝나도 계산은 이어진다)"
for i in $(seq 60); do sleep 5; new | grep -qE '^\[[^]]*\]   끝 |══ 끝 ══|⛔' && break; tmux has-session -t "=$T" 2> /dev/null || break; done
new | tail -n 40
if tmux has-session -t "=$T" 2> /dev/null; then echo "✅ 돌고 있다. 볼 때:"; echo "watch -n 30 'bash $R/watch.sh'"
elif new | grep -q '══ 끝 ══'; then echo "✅ 이 기계의 몫이 다 끝나 있다 — 이제 결과를 올린다:"; echo "bash $K/zn2_start.sh $1 upload"
else stop "러너가 멈췄다 — 바로 위의 ⛔ 줄이 까닭이다"; fi
