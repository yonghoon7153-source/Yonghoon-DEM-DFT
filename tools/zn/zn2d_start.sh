#!/usr/bin/env bash
# zn2d_start.sh <gabia|hit2|kgy> [start|watch|stop|upload] — Zn 배터리 2 단계의 둘째 묶음 열 종을 '두 고르기 다' 로 잇는다 (분자 계산 ORCA · CPU 만).
#   까닭: 첫 묶음의 확인 (개정 1 ②) 에서 여덟 종 가운데 하나가 기준을 넘었다 → 열 종에 카드가 정한 이완 · 진동을 더한다 (개정 2 ③). 아직 시작하지 않은 세 종은 kgy 로 옮긴다 (개정 4).
#   start (안 적으면 이것)  gabia · hit2: 도는 둘째 묶음 (tmux zn2b) 을 세우고, 끝난 잡을 새 폴더로 옮겨 담고 (옛 폴더는 그대로), 5 분 뒤에 저절로 이어 돈다. kgy: 바로 시작한다.
#                           세웠거나 꺼진 뒤 이어 돌릴 때도 같은 줄이다 (끝난 잡은 다시 안 돈다). 기계가 바쁘면 걸어 두고, 비면 저절로 시작한다
#   watch                   도는 중이면 계산 화면을 · 기다리는 중이면 까닭을 보여 준다 (watch -n 30 으로 부른다)
#   stop                    세우고 걸어 둔 것도 푼다 — 돌던 잡 하나만 버려진다        upload  결과를 저장소의 새 폴더 하나로 올린다 (GitHub 아이디 · 토큰을 묻는다)
#   붙이는 줄 = kb/projects/zn_step2d_both_selections_2026_12_28.md. 종 하나는 한 기계에서 끝까지 돈다 — 아래 표를 시작한 뒤에 바꾸지 않는다.
#   바꿀 수 있는 것 (환경 변수): RETRY=1 — 기계 탓으로 멈춘 잡을 한 번 더 돌린다.
# 시작의 순서: ① 기계 → ② 필요한 파일만 풀기 (work/zn2_tools/<판>d) → ③ 지문 · 세트 · 비준 → (gabia · hit2) 옛 런 세우기 · 옮겨 담기 → ④ tmux zn2d 에서 시작. ③ 까지 다 맞기 전에는 도는 것을 세우지 않는다.
# ⛔ 못 하는 것: 다른 기계가 같은 종을 도는지 모른다 (표가 나눠 둔다) · 이 스크립트를 쓴 뒤에 옛 줄 (zn2b_start.sh) 을 다시 붙이는 것을 막지 못한다 (watch 가 알린다) · 꺼진 잡을 중간에서 잇지 않는다 · 결과를 판정하지 않는다.
set +H; set -o pipefail; export GIT_TERMINAL_PROMPT=0 PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
T=zn2d; W=zn2dwait; B=claude/friendly-meitner-lldvar; CARD=db/properties/zn_binder_cluster_estimand_2026_12_23.json; SET=db/inputs/zn_step2d_2026_12_28
PINS="552d9f23a1632d5c2bc38e2565c43219b5c1ac7912d2dc1ba1f1bc5ba7d0122b  tools/zn/zn_funnel.py
9cc0104f790ee95e5e3b19158e2e7d19b59a07e40c505b25e2ef4b7a326bae93  tools/zn/zn_search.py
faf1a3cc4abce81c70e8bb8d20b3a01b156a513bc7fa3bfd6fac7af0f4bd1ea5  tools/zn/zn_orca.py
7092669d51dfb40e9ed2dea5827db31566a58139766fe5a42bcfcddfce8ddbfe  tools/zn/zn_starts.py
27e222ca6e248356fadf4d22754fb691b1074677ebeb5026aae63bb86799ffea  tools/zn/zn_seed.py
ea8b39c66e3f0baffaa49e6d59d79fdad92f4d4daab5cd2c832854896e6a17df  tools/zn/zn_collect.py
49947b780f6eb217a9a69f466138695f6046afd91ec6b5fc107f31b5788d2dd6  tools/zn/zn_slurm.py
458d188dcbb34bf55c089578aff47813600460df5966ece6a0fc0fa26f2c7865  tools/zn/zn2_ibb.py
cdcb4b76ac862e294d7c05ff17d042caa2f1a35c88c8ee7f78a37467363c99b1  tools/sdcp/orca_mpi_env.sh
61b69b2ceead467c523b2657bc4501c88e8e29aa97bd1965813221e5fe1443e8  db/inputs/zn_step2d_2026_12_28/SHA256SUMS"

stop() { echo "⛔ $1"; exit 1; }          # 붙이는 줄이 이어서 '화면을 그대로 보내 주세요' 를 찍는다
case "$1" in      # 저장소 사본 · 작업 자리 · 프로그램 자리 · ORCA 에 맞는 MPI (비면 러너가 찾는다) · 비켜서 쓸 코어의 최소 · 옛 런의 폴더 · 종 (도는 차례 = 세트에 적힌 차례) · kgy 로 옮긴 종
  gabia) M=/data/work/repo; K=/data/work; A=/data/apps; P=; MIN=4; OLD=zn2b_2026_12_24; SP="paa2r_m paa2r_h paa3rr_h zn_paa2r_m"; AWAY="zn_paa2r_h zn_paa3rr_h";;
  hit2)  M=$HOME/work/zn_day1_repo; K=$HOME/work; A=$HOME/apps; P=$A/openmpi-4.1.6/lib; MIN=4; OLD=zn2c_2026_12_25; SP="i3_paa2r_m i3_paa2r_h i3_paa3rr_m"; AWAY="i3_paa3rr_h";;
  kgy)   M=$HOME/lldvar; K=$HOME/work; A=$HOME/apps; P=$A/openmpi-4.1.6/lib; MIN=3; OLD=; SP="i3_paa3rr_h zn_paa2r_h zn_paa3rr_h"; AWAY=;;
  *) stop "기계 이름이 없다 — gabia · hit2 · kgy 가운데 하나";;
esac
O=$A/orca-6.1.1/orca; R=$K/runs/zn2d_2026_12_28; ME=$K/zn2d_start.sh; L=$R/wait.log
short() { echo "${1/#$HOME/\~}"; }
has() { tmux has-session -t "=$1" 2> /dev/null; }
say() { echo "[$(date '+%m-%d %H:%M:%S')] $1" >> "$L"; }
load() { ps -eo pcpu,comm --sort=-pcpu --no-headers | head -4 | awk '{ printf "%s %s%% · ", $2, $1 }'; }
arm() {
  mkdir -p "$R" && say "걸었다 ($1)" && tmux new-session -d -s $W "PATH=$(printf %q "$PATH") RETRY=${RETRY:-0} exec bash '$ME' $1 loop" && sleep 1 && has $W || stop "tmux 를 못 띄웠다"
  echo "✅ 걸어 뒀다 — $2. 볼 때:"; echo "watch -n 30 'bash $ME $1 watch'"
}
prep() {          # ① ② ③ — 여기까지는 아무것도 세우거나 시작하지 않는다
  echo "== ① 기계"
  PY=$(command -v python3) && "$PY" -I -c 'import sys; sys.exit(sys.version_info < (3, 8))' || stop "python3 이 3.8 보다 낮다"
  free -g | sed -n 1,2p; echo "   CPU 를 많이 쓰는 것: $(load)"
  echo "== ② 파일 풀기"
  F="$(printf '%s\n' "$PINS" | awk '$2 !~ /SHA256SUMS$/ { print $2 }' | tr '\n' ' ')$SET $CARD db/governance/decisions.json"
  REV=$(git -C "$M" rev-parse --verify -q 'FETCH_HEAD^{commit}') || stop "저장소 사본에 받은 판이 없다 ($(short "$M"))"
  [ "$1" = kgy ] && git -C "$M" config --get-regexp '^(remote\..*\.(promisor|partialclonefilter)|extensions\.partialclone)$' > /dev/null && stop "~/lldvar 가 파일 내용을 빼고 받은 사본이다 — 이 기계의 옛 git 은 거기서 파일을 못 푼다"
  D=$K/zn2_tools/${REV:0:12}d; mkdir -p "$D" && git -C "$M" archive "$REV" $F | tar -x -C "$D" || stop "필요한 파일을 못 풀었다"
  echo "   판: $(git -C "$M" --no-pager log -1 --format='%h %s' "$REV")"
  echo "== ③ 지문 · 세트 · 비준"
  printf '%s\n' "$PINS" > "$D/ZN2_PINS" && cd "$D" && sha256sum -c --quiet ZN2_PINS && "$PY" tools/zn/zn2_ibb.py gate "$SET" && "$PY" - "$1" $SP <<'X' || stop "지문이나 비준이 안 맞는다 — 시작하지 않았다"
import json, sys
e = [x for x in json.load(open("db/governance/decisions.json", encoding="utf-8"))["decisions"] if x.get("id") == "D-2026-12-28-zn-binder-cluster-amend4"]
if len(e) != 1 or e[0].get("decision_state") != "active" or (e[0].get("ratification") or {}).get("state") != "ratified": sys.exit("⛔ 카드 개정 4 (도는 곳) 가 비준돼 있지 않다")
if e[0]["machine"]["where"].get(sys.argv[1]) != sys.argv[2:]: sys.exit("⛔ 개정 4 의 표와 이 기계의 종이 다르다")
print(f"   도는 곳: {sys.argv[1]} — 개정 4 (사용자 12-28 'kgy로 하자')")
X
}
carry() {         # 옛 런의 끝난 잡을 새 폴더로 — 파일은 하드 링크 (자리를 안 쓴다 · 안 되면 베낀다). 끝나지 않은 잡은 옮기지 않는다 (새 폴더에서 처음부터 돈다)
  "$PY" - "$1" "$R" <<'X'
import json, os, shutil, sys
old, new = sys.argv[1:]; n = {"옮김": 0, "이미": 0, "두고_옴": 0}
def link(a, b):
    try: os.link(a, b)
    except OSError: shutil.copy2(a, b)
def tree(a, b):          # 옆에 다 만든 뒤 이름을 바꾼다 — 끊겨도 반쪽 폴더가 끝난 잡으로 보이지 않는다
    t = b + ".part"; shutil.rmtree(t, ignore_errors=True); shutil.copytree(a, t, copy_function=link); os.replace(t, b)
os.makedirs(new, exist_ok=True)
for j in sorted(os.listdir(old)):
    p = os.path.join(old, j, "receipt.json")
    if "__" not in j or "." in j or not os.path.exists(p): continue
    done = json.load(open(p, encoding="utf-8")).get("state") in ("done", "failed"); there = os.path.isdir(os.path.join(new, j))
    n["이미" if there else "옮김" if done else "두고_옴"] += 1
    if done and not there: tree(os.path.join(old, j), os.path.join(new, j))
for k in ("inputs", "starts"):          # 러너가 이어 쓰기 전에 '앞에 지은 것과 글자까지 같은가' 를 보는 입력 · 시작 구조
    a, b = (os.path.join(x, "_jobs", k) for x in (old, new)); os.makedirs(b, exist_ok=True)
    for f in os.listdir(a) if os.path.isdir(a) else []:
        if os.path.isdir(os.path.join(new, f.rsplit(".", 1)[0])) and not os.path.exists(os.path.join(b, f)): shutil.copy2(os.path.join(a, f), os.path.join(b, f))
print(f"   끝난 잡 {n['옮김']} 개를 옮겨 담았다 (옛 폴더는 그대로 · 이미 있던 것 {n['이미']} · 멈춘 자리에서 돌던 잡 {n['두고_옴']} 개는 처음부터)")
X
}

case "${2:-start}" in
  start)
    echo "CPU ORCA (분자 계산 · GPU 를 안 쓴다) — $1 · 둘째 묶음 · 두 고르기 다 · 종: $SP · 다른 프로그램은 건드리지 않는다"
    has $T && stop "tmux $T 가 이미 있다 — 새로 시작하지 않는다 (watch 줄로 본다)"
    has $W && stop "이미 걸려 있다 (tmux $W) — 한 번만 건다 (watch 줄로 본다)"
    [ -x "$O" ] || stop "ORCA 가 없다 ($(short "$O")) — 이 줄이 맞는 기계인가"
    { has zn2 || has zn2wait; } && stop "첫 묶음이 아직 떠 있다 — 그 묶음이 먼저다"
    if [ -n "$OLD" ]; then
      OD=$K/runs/$OLD; [ -d "$OD" ] || stop "이 기계에 둘째 묶음의 폴더가 없다 ($(short "$OD")) — 이 줄이 맞는 기계인가"
      for s in $AWAY; do compgen -G "$OD/${s}__*" > /dev/null && stop "kgy 로 옮길 종 ($s) 이 여기서 이미 시작됐다 — 아무것도 세우지 않았다"; done
      prep "$1"
      echo "== 옛 런 세우기 · 옮겨 담기"
      ran=; tmux kill-session -t "=zn2bwait" 2> /dev/null; tmux kill-session -t "=zn2b" 2> /dev/null && ran=1 && echo "   도는 둘째 묶음 (tmux zn2b) 을 세웠다 — 돌던 잡 하나만 버려진다"
      live() { x=$(grep -aoE '"pid": *[0-9]+' "$OD/.lock/pid" 2> /dev/null | grep -oE '[0-9]+$'); [ -n "$x" ] && [ -d "/proc/$x" ]; }      # 꺼진 러너가 남긴 잠금은 도는 것으로 치지 않는다
      for i in $(seq 60); do live || break; sleep 1; done; live && stop "옛 러너가 아직 남아 있다 — 옮겨 담지 않았다 (1 분 뒤에 같은 줄을 다시 붙여 본다)"
      carry "$OD" || stop "옮겨 담지 못했다 — 옛 폴더는 그대로 있다"
      [ -n "$ran" ] && { arm "$1" "부하가 가라앉게 5 분 뒤에 저절로 시작한다"; exit 0; }
    fi
    mkdir -p "$R"; bash "$ME" "$1" go 2>&1 | tee "$R/start.txt"; [ "${PIPESTATUS[0]}" = 0 ] && exit 0
    grep -aqE '비켜서 쓸 코어가 -?[0-9]+ 개뿐이다' "$R/start.txt" || exit 1
    echo "   바빠서 시작하지 않았다 — 걸어 둔다"; arm "$1" "10 분마다 다시 보고, 비면 저절로 시작한다"; exit 0;;
  loop)
    say "5 분 뒤에 시작해 본다 (부하가 가라앉게)"; sleep 300
    for i in $(seq 288); do
      has $T && { say "✅ 누가 먼저 시작했다 — 걸어 둔 것은 끝낸다"; exit 0; }
      git -C "$M" fetch -q $([ "$1" = hit2 ] && echo --depth 1) origin $B 2> /dev/null || { say "저장소를 못 받았다 (인터넷?) — 10 분 뒤에 다시 본다"; sleep 600; continue; }
      S=$R/start.txt; bash "$ME" "$1" go > "$S" 2>&1; rc=$?
      sleep 5; [ $rc = 0 ] && { has $T || [ -e "$R/END.txt" ]; } && { say "✅ 시작했다"; exit 0; }      # 러너가 '바쁘다' 를 남기고 꺼지는 순간을 도는 것으로 볼 때가 있다 → 조금 뒤에 다시 본다
      x=$(grep -aoE '비켜서 쓸 코어가 -?[0-9]+ 개뿐이다 \(최소 [0-9]+\)' "$S" 2> /dev/null | tail -n 1)
      [ -n "$x" ] || { say "⛔ 시작이 멈췄다 — $(grep -a '⛔' "$S" | head -n 1 | sed 's/^.*⛔ //' | cut -c1-160) (전부는 $(short "$S"))"; exit 1; }
      say "아직 바쁘다 — $x · 10 분 뒤에 다시 본다"; sleep 600
    done
    say "⛔ 이틀 동안 자리가 안 났다 — 걸어 둔 것을 끝낸다"; exit 1;;
  watch)
    { has zn2b || has zn2bwait; } && echo "⚠ 옛 줄 (zn2b) 이 같이 떠 있다 — 이 화면을 보내 주세요"
    if has $T || { ! has $W && [ -e "$R/watch.sh" ]; }; then exec bash "$R/watch.sh"; fi
    echo "══ Zn ORCA · 2 단계 둘째 묶음 (두 고르기 다) · $1 · 시작을 기다리는 중 · $(date '+%m-%d %H:%M:%S') ══"
    if has $W; then echo "상태     [기다림] tmux $W 가 걸려 있다"; else echo "상태     [멈춤] 걸려 있지 않다 — 이 화면을 보내 주세요"; fi
    read -r a b _ < /proc/loadavg; echo "기계     부하 $a (5 분 $b) · 논리 코어 $(nproc) · CPU 를 많이 쓰는 것: $(load)"
    echo "기록"; tail -n 4 "$L" 2> /dev/null | sed 's/^/  /';;
  stop) tmux kill-session -t "=$W" 2> /dev/null && say "풀었다" && echo "   걸어 둔 것을 풀었다"
    tmux kill-session -t "=$T" 2> /dev/null || echo "   tmux $T 가 없다 — 안 돌고 있다"
    for i in $(seq 60); do [ -e "$R/.lock" ] || break; sleep 1; done; tail -n 2 "$R/runner.log" 2> /dev/null
    [ -e "$R/.lock" ] && stop "아직 남은 것이 있다"; echo "✅ 멈췄다 — 끝난 잡은 그대로 있다 (이어 돌릴 때는 시작한 줄을 다시 붙인다)";;
  upload) D=$(cat "$R/TOOLS" 2> /dev/null) && ( cd "$D" && sha256sum -c --quiet ZN2_PINS ) || stop "올릴 폴더나 도구가 없다 ($(short "$R"))"
    exec python3 -I -X utf8 -B "$D/tools/zn/zn_collect.py" --work "$R" --repo "$M" --dest "db/raw/${SET##*/}" --label "$1" --pack;;
  go)
    prep "$1"
    echo "== ④ 시작 — tmux $T · 로그 $(short "$R")/runner.log"
    mkdir -p "$R" && echo "$D" > "$R/TOOLS" && touch "$R/runner.log" && N=$(wc -l < "$R/runner.log") && cat > "$R/watch.sh" <<X || stop "실행 폴더를 못 만들었다"
export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
exec "$PY" "$D/tools/zn/zn_funnel.py" status "$D/$SET" --work "$R" --width "\${COLUMNS:-150}"
X
    tmux new-session -d -s $T "cd '$D' && export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 ${P:+LD_LIBRARY_PATH='$P'} && exec '$PY' tools/zn/zn_funnel.py run '$SET' --work '$R' --orca '$O' --species $SP --min_np $MIN $([ "${RETRY:-0}" = 1 ] && echo --retry) >> '$R/runner.log' 2>&1" || stop "tmux 를 못 띄웠다"
    new() { tail -n +$((N + 1)) "$R/runner.log"; }
    echo "   첫 잡이 끝나는지 5 분까지 지켜본다 (안 끝나도 계산은 이어진다)"
    for i in $(seq 60); do sleep 5; new | grep -qE '^\[[^]]*\]   끝 |══ 끝 ══|⛔' && break; has $T || break; done
    new | tail -n 40; new | grep -a '비켜서 쓸 코어가' > /dev/null && { sleep 1; stop "기계가 바빠 러너가 스스로 멈췄다"; }
    if has $T; then echo "✅ 돌고 있다. 볼 때:"; echo "watch -n 30 'bash $ME $1 watch'"
    elif new | grep -q '══ 끝 ══'; then echo "✅ 이 기계의 몫이 다 끝나 있다 — 이제 결과를 올린다:"; echo "bash $ME $1 upload"
    else stop "러너가 멈췄다 — 바로 위의 ⛔ 줄이 까닭이다"; fi;;
  *) stop "할 일은 start · watch · stop · upload 가운데 하나다";;
esac
