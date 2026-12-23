#!/usr/bin/env bash
# start_zn_kgy.sh — hit2 에서 세운 Zn ORCA 첫 점검 (0 · 1 단계) 을 kgy 의 CPU 에서 이어 돌린다 (사용자 12-23 'kgy 끝나서 kgy에서 해도 될듯 이어서').
#   붙이는 한 줄 · watch 한 줄 = kb/projects/zn_step0_kgy_block_2026_12_23.md (그 줄이 이 파일의 지문을 확인하고 부른다).
#   바꿀 수 있는 것 (환경 변수 · 아래 스크립트가 받는다): NUMHESS=none|smd · RETRY=0|1
# 순서: ① 이미 도나 · ORCA 가 있나 → ② 저장소의 hit2 결과로 계산 폴더 만들기 (이미 있으면 건너뜀) → ③ 같은 시작 스크립트 (start_zn_hit2.sh) 를 부른다.
# 같은 ORCA 다: hit2 의 ORCA 6.1.1 과 OpenMPI 4.1.6 은 이 기계의 ~/apps 에서 옮겨 간 것이다.
# ⛔ 못 하는 것: 돌다가 꺼진 잡의 중간 자리에서 잇지 않는다 (그 잡은 처음부터) · 다른 프로그램을 끄지 않는다 · 결과를 저장소로 보내지 않는다 · 걸릴 시간을 어림하지 않는다.
set +H; set -o pipefail; export GIT_TERMINAL_PROMPT=0 PYTHONUTF8=1
W=$HOME/work/zn_day1_repo; R=$HOME/work/runs/zn_binder_cluster_2026_12_23
SRC=db/raw/zn_binder_cluster_2026_12_23/hit2_1223_190905; WANT=be56e235d838bc1aad5be721166527501db57e0238d30a71ba759eb930b5c59c
START=d926ba0a04b50beb4a6c6d418e03abb5915b54ea2e4bdac25b5ba35226e6cacc; SEED=63f707a7628d45aff8f3723041196b5216276d3f85f77bc4b41924b18453e54a

stop() { echo "⛔ $1"; exit 1; }          # 붙이는 줄이 이어서 '화면을 그대로 붙여 주세요' 를 찍는다

echo "CPU ORCA (분자 계산 · GPU 를 안 쓴다) — kgy 에서 이어 돌린다 · 다른 프로그램은 건드리지 않는다"
tmux has-session -t "=zn_day1" 2>/dev/null && stop "tmux zn_day1 가 이미 있다 — 새로 시작하지 않는다 (watch 줄로 본다)"
[ -x "$HOME/apps/orca-6.1.1/orca" ] || stop "ORCA 가 없다 (~/apps/orca-6.1.1)"
git -C "$W" config gc.auto 0          # 파일을 하나씩 받을 때마다 'Auto packing …' 이 찍히는 것을 막는다 (이 사본만)
git -C "$W" update-ref --no-deref HEAD FETCH_HEAD && git -C "$W" read-tree HEAD || stop "저장소 사본이 이상하다"
git -C "$W" ls-tree -r HEAD -- tools/zn "$SRC" | awk '{print $3}' | git -C "$W" -c fetch.negotiationAlgorithm=noop fetch -q origin --no-tags --no-write-fetch-head --recurse-submodules=no --filter=blob:none --stdin 2>/dev/null      # 한 번에 받아 두기 — 안 되면 다음 줄이 하나씩 받는다
git -C "$W" checkout -q HEAD -- tools/zn "$SRC" || stop "저장소에서 도구나 hit2 결과를 못 풀었다"
printf '%s\n' "$SEED  $W/tools/zn/zn_seed.py" "$START  $W/tools/zn/start_zn_hit2.sh" | sha256sum -c --quiet - || stop "도구가 이 스크립트가 아는 것과 다르다 — 시작하지 않았다"
if [ -e "$R" ]; then
  echo "== 계산 폴더가 이미 있다 — 그대로 이어 간다 (~${R#"$HOME"})"
else
  echo "== hit2 결과로 계산 폴더 만들기 — ~${R#"$HOME"}"
  mkdir -p "$(dirname "$R")" && python3 "$W/tools/zn/zn_seed.py" --src "$W/$SRC" --work "$R" --want "$WANT" || stop "hit2 결과를 못 가져왔다 — 시작하지 않았다"
fi
echo "== 여기부터는 hit2 와 같은 시작 스크립트다 (화면에 hit2 라고 나와도 도는 곳은 이 기계다)"
cp "$W/tools/zn/start_zn_hit2.sh" "$W/.git/start_zn_hit2.sh" && exec bash "$W/.git/start_zn_hit2.sh"
