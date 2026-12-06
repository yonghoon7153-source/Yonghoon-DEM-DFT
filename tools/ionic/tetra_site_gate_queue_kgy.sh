#!/usr/bin/env bash
# tetra_site_gate_queue_kgy.sh — ③ 사면체 자리 카드 (D-2026-12-01 · 개정 3 = kgy) 런마다 G6 (uma env) · occupancy (분석 env · G0–G4 · G1b)
# 를 차례로 돌리는 큐 + 서버매니저 ⑤ 꼴 감시 화면. 계산 = CPU 분석 (GPU 안 씀 · MD 안 돌림).
#   tmux new -d -s tetra_gate 'bash <이 파일> run'          # 큐 (이미 끝난 런은 건너뛴다 · 다시 돌려도 된다)
#   watch -n 30 'bash <이 파일> status'                      # 감시
#   bash <이 파일> --selftest                                # 가짜 도구로 큐 · 화면 길 (음성 포함)
# 런: comp1 (단계 1 · 600 K · 시드 2 3 4 · 새 런 · 러너 판 = <O1>/logs/worktree_commit.txt) +
#     modelc (옛 궤적 9 · 600 · 800 · 1000 K · 시드 2 3 4 · 러너 판 5fcea55e6 — 블록 0 (b) 에서 받은 것).
#   STAGE=2 를 주면 comp1 800 · 1000 K 여섯 런 (단계 2) 만 돈다.
# ⛔ 화면 · 로그에 p_k · q 값을 내지 않는다 — 판독 (comp1 대 modelc 비교) 은 readout 한 번 (카드 §6 · 개정 1 Q6).
#   occupancy 가 찍는 'p_k (…) = …' 줄은 로그에서도 거른다 (값은 occ_*.json 에만 있다).
# 못 하는 것: 게이트를 판정하지 않는다 (도구가 한 판정을 옮겨 적을 뿐) · 단계 2 를 띄우지 않는다 (사람이 정한다).
set -u
W=${W:-$HOME/wt_tetra_occ}; R=${R:-$HOME/work/runs/tetra_site_2026_12_01}; O1=${O1:-$HOME/work/runs/highT_reseed_traj_comp1}
SA=${SA:-/home/kgy/apps/miniforge3/envs/sa312/bin/python}; UMA=${UMA:-/home/kgy/apps/miniforge3/envs/uma/bin/python}
TOOL=${TOOL:-$W/tools/ionic/tetra_site_occupancy.py}; RCM=5fcea55e6feadb8269638faa0d3667fb4496f7c2
G=$R/gate

runs() {
  if [ "${STAGE:-1}" = 2 ]; then for T in 800 1000; do for S in 2 3 4; do echo "comp1 $S $T"; done; done; return; fi
  for S in 2 3 4; do echo "comp1 $S 600"; done
  for T in 600 800 1000; do for S in 2 3 4; do echo "modelc $S $T"; done; done
}
traj_of() { if [ "$1" = comp1 ]; then echo "$O1/comp1/s$2/d0.00_cfg0/T$3/traj.xyz"; else echo "$R/modelc/s$2/d0.00_cfg0/T$3/traj.xyz"; fi; }
rc_of() { if [ "$1" = comp1 ]; then cat "$O1/logs/worktree_commit.txt" 2>/dev/null; else echo "$RCM"; fi; }

run_queue() {
  mkdir -p "$G"
  local rc1; rc1=$(rc_of comp1); [ -n "$rc1" ] || { echo "⛔ $O1/logs/worktree_commit.txt 가 없다 — comp1 러너 판을 모른다"; return 1; }
  if [ "${STAGE:-1}" = 1 ] && [ ! -s "$G/settings_comp1_stage1.json" ]; then
    echo "[$(date '+%m-%d %T')] 설정 대조 comp1 (단계 1 세 런)"
    "$SA" "$TOOL" settings --system comp1 --runner_commit "$rc1" --out "$G/settings_comp1_stage1.json" \
      --traj $(for S in 2 3 4; do traj_of comp1 $S 600; done) 2>&1 | grep -v "p_k" | tail -4
  fi
  local sys s t lab tr
  while read -r sys s t; do
    lab="${sys}_s${s}_T${t}"; tr=$(traj_of "$sys" "$s" "$t")
    [ -f "$tr" ] || { echo "[$(date '+%m-%d %T')] $lab 궤적 없음 — 건너뜀 ($tr)" | tee -a "$G/$lab.log"; continue; }
    if [ ! -s "$G/g6_$lab.json" ]; then
      echo "[$(date '+%m-%d %T')] $lab G6 시작" | tee -a "$G/$lab.log"
      "$UMA" "$TOOL" g6 --traj "$tr" --out "$G/g6_$lab.json" >> "$G/$lab.log" 2>&1
      echo "  rc=$? (G6)" >> "$G/$lab.log"
    fi
    if [ ! -s "$G/occ_$lab.json" ]; then
      echo "[$(date '+%m-%d %T')] $lab occupancy 시작" | tee -a "$G/$lab.log"
      "$SA" "$TOOL" occupancy --traj "$tr" --system "$sys" --runner_commit "$(rc_of "$sys")" --label "$lab" \
        --out "$G/occ_$lab.json" 2>&1 | grep -v "p_k (" >> "$G/$lab.log"
      echo "  rc=${PIPESTATUS[0]} (occupancy)" >> "$G/$lab.log"
    fi
    echo "[$(date '+%m-%d %T')] $lab 끝" | tee -a "$G/$lab.log"
  done < <(runs)
  echo "[$(date '+%m-%d %T')] 큐 끝" | tee "$G/queue_done.txt"
}

summ() {  # 한 런 요약 — 값 없이 판정만
  python3 - "$1" "$2" <<'PY'
import json, sys
from pathlib import Path
g6p, occp = Path(sys.argv[1]), Path(sys.argv[2])
out = []
if g6p.is_file():
    try:
        j = json.loads(g6p.read_text()); pv = (j.get("judge") or {}).get("pass")      # 도구 기록 = judge.pass (12-06 확인)
        out.append("G6 " + ("통과" if pv is True else "못 지남" if pv is False else "판정 없음"))
    except Exception:
        out.append("G6 기록 못 읽음")
if occp.is_file():
    try:
        j = json.loads(occp.read_text())
        st = str(j.get("status", "?")).split(" — ")[0][:40]
        gates = []
        for k in ("G0", "G1", "G1b", "G2", "G3", "G4"):
            v = j.get(k)
            if isinstance(v, dict) and "pass" in v:
                gates.append(f"{k}{'✓' if v['pass'] else '✗'}")
        out.append(f"occupancy {st} · " + " ".join(gates))
    except Exception:
        out.append("occupancy 기록 못 읽음")
print(" · ".join(out))
PY
}

status() {
  local running=0
  if [ -n "${FAKE_RUNNING+x}" ]; then running=$FAKE_RUNNING
  elif tmux has-session -t "${SESSION:-tetra_gate}" 2>/dev/null; then running=1; fi
  local title="단계 1 (comp1 600 K 셋 + modelc 옛 아홉)"; [ "${STAGE:-1}" = 2 ] && title="단계 2 (comp1 800 · 1000 K 여섯)"
  echo "══ ③ 사면체 자리 게이트 (G6 · occupancy) · ${title} · $(date '+%m-%d %H:%M:%S') ══"
  echo "tmux   ${SESSION:-tetra_gate} $([ "$running" = 1 ] && echo ✓ || echo —)"
  local short="$G"; case $G in "$HOME"/*) short="~${G#$HOME}";; esac
  [ -d "$G" ] || { echo "폴더   $short 아직 없음 — 큐가 시작하면 생긴다"; return 0; }
  echo "폴더   $short"
  [ -s "$G/settings_comp1_stage1.json" ] && echo "설정   $(python3 -c "import json,sys; r=json.load(open(sys.argv[1])).get('rows') or []; n=sum(1 for x in r if x.get('match')); print(f'comp1 단계 1 설정 대조 {n}/{len(r)} 일치' if r else '설정 기록에 행이 없다')" "$G/settings_comp1_stage1.json" 2>/dev/null)"
  local sys s t lab st n=0 nd=0 line warn=()
  while read -r sys s t; do
    lab="${sys}_s${s}_T${t}"; n=$((n + 1))
    if [ -s "$G/occ_$lab.json" ] && [ -s "$G/g6_$lab.json" ]; then st="끝"; nd=$((nd + 1))
    elif [ -f "$G/$lab.log" ] && [ "$running" = 1 ] && ! grep -q " 끝$" "$G/$lab.log"; then st="진행"
    elif [ -f "$G/$lab.log" ] && grep -q "궤적 없음" "$G/$lab.log"; then st="멈춤"; warn+=("$lab 궤적 없음")
    elif [ -f "$G/$lab.log" ]; then st="멈춤"; warn+=("$lab 기록이 다 없다 (로그 $short/$lab.log)")
    else st="대기"; fi
    line=$(summ "$G/g6_$lab.json" "$G/occ_$lab.json")
    printf '런     %-18s [%s]%s\n' "$lab" "$st" "${line:+ · $line}"
  done < <(runs)
  local f; for f in "$G"/*.log; do
    [ -f "$f" ] || continue
    grep -aE "Traceback|Error|⛔" "$f" | tail -1 | while IFS= read -r x; do echo "⚠      $(basename "$f"): ${x:0:140}"; done
  done
  local w; for w in "${warn[@]+"${warn[@]}"}"; do echo "⚠      $w"; done
  [ -f "$G/queue_done.txt" ] && echo "끝     $(cat "$G/queue_done.txt") · 기록 $nd/$n"
  if [ "$nd" = "$n" ]; then
    echo "판정   기록 $nd/$n — 게이트 판정은 도구가 쓴 그대로 (위 ✓ · ✗) · 값은 occ_*.json 에만 · 다음 = 단계 2 를 띄울지 사람이 정한다 (카드 '4': G6 · G4 → 단계 2)"
  fi
}

selftest() {
  local T ok=0 bad=0 o; T=$(mktemp -d)
  chk() { if echo "$o" | grep -q -- "$2"; then ok=$((ok + 1)); else bad=$((bad + 1)); echo "  ✗ $1 — '$2' 없음"; echo "$o" | sed 's/^/      /'; fi; }
  nchk() { if echo "$o" | grep -q -- "$2"; then bad=$((bad + 1)); echo "  ✗ [음성] $1 — '$2' 가 나왔다"; else ok=$((ok + 1)); fi; }
  # 가짜 도구: settings · g6 · occupancy 를 흉내 (occupancy 는 p_k 값 줄을 찍는다 — 걸러야 한다)
  cat > "$T/fake_tool.py" <<'PY'
import json, sys
a = sys.argv[1:]; cmd = a[0]; out = a[a.index("--out") + 1]
if cmd == "settings":
    json.dump({"rows": [{"match": True}] * 3}, open(out, "w")); print("설정 대조 3/3 일치")
elif cmd == "g6":
    tr = a[a.index("--traj") + 1]
    bad = "s3_T800" in tr.replace("/s3/d0.00_cfg0/T800", "s3_T800")
    json.dump({"judge": {"pass": not bad}, "groups": {}}, open(out, "w")); print("G6 " + ("못 지남" if bad else "통과"))
elif cmd == "occupancy":
    lab = a[a.index("--label") + 1]
    if "s4_T1000" in lab:
        print("Traceback (most recent call last):\nRuntimeError: 가짜 실패"); sys.exit(1)
    g4 = "modelc_s2_T600" not in lab
    json.dump({"status": "OK — 가짜", "G0": {"pass": True}, "G1": {"pass": True}, "G2": {"pass": True}, "G3": {"pass": True},
               "G4": {"pass": g4}, "occupancy_by_rc": {"0.5": {"p_k": {"0": 0.123456}}}}, open(out, "w"))
    print("OK — 가짜\n   p_k (r_c 0.5) = 0:0.1235 · 1:0.4321 · q(r 0.5 · 2 프레임) = 0.5555")
PY
  mkdir -p "$T/O1/logs" "$T/R"; echo "abc1234" > "$T/O1/logs/worktree_commit.txt"
  for S in 2 3 4; do mkdir -p "$T/O1/comp1/s$S/d0.00_cfg0/T600"; : > "$T/O1/comp1/s$S/d0.00_cfg0/T600/traj.xyz"
    for t in 600 800 1000; do mkdir -p "$T/R/modelc/s$S/d0.00_cfg0/T$t"; : > "$T/R/modelc/s$S/d0.00_cfg0/T$t/traj.xyz"; done; done
  rm -f "$T/R/modelc/s4/d0.00_cfg0/T800/traj.xyz"      # 궤적 하나 없음 (음성)
  local E="W=$T R=$T/R O1=$T/O1 SA=python3 UMA=python3 TOOL=$T/fake_tool.py HOME=$T"
  o=$(env $E FAKE_RUNNING=0 bash "$0" status); chk "시작 전 폴더 없음" "아직 없음 — 큐가 시작하면"
  env $E bash "$0" run > "$T/run.out" 2>&1
  o=$(cat "$T/run.out" "$T"/R/gate/*.log); nchk "[음성] 로그 · 출력에 p_k 값 없음" "0\.1235"; nchk "[음성] q 값 없음" "0\.5555"
  o=$(env $E FAKE_RUNNING=0 bash "$0" status)
  chk "머리" "══ ③ 사면체 자리 게이트"; chk "설정 줄" "설정   comp1 단계 1 설정 대조 3/3 일치"; chk "경로 ~" "폴더   ~/R/gate"
  chk "comp1 끝 · 게이트" "comp1_s2_T600      \[끝\] · G6 통과 · occupancy OK · G0✓ G1✓ G2✓ G3✓ G4✓"
  chk "[음성] G4 실패 표시" "modelc_s2_T600     \[끝\] · G6 통과 · occupancy OK · G0✓ G1✓ G2✓ G3✓ G4✗"
  chk "[음성] G6 못 지남 표시" "modelc_s3_T800     \[끝\] · G6 못 지남"
  chk "[음성] 궤적 없음 → 멈춤" "modelc_s4_T800     \[멈춤\]"; chk "[음성] 궤적 없음 경고" "⚠      modelc_s4_T800 궤적 없음"
  chk "[음성] occupancy 실패 → 멈춤" "modelc_s4_T1000    \[멈춤\] · G6 통과"; chk "[음성] 오류 줄 경고" "⚠      modelc_s4_T1000.log: RuntimeError: 가짜 실패"
  chk "끝 줄" "끝     .* 큐 끝 · 기록 10/12"; nchk "[음성] 다 안 끝나면 판정 줄 없음" "판정   기록"
  nchk "[음성] 화면에 p_k 값 없음" "0\.123"
  # 다시 돌리면 끝난 런은 건너뛴다 (가짜 도구 호출이 늘지 않는다)
  local before; before=$(cat "$T"/R/gate/*.log | grep -c "시작"); env $E bash "$0" run > /dev/null 2>&1
  o="$(( $(cat "$T"/R/gate/*.log | grep -c "시작") - before ))"; chk "다시 돌리면 실패 런만 (occupancy 1 + 없는 궤적 0)" "^1$"
  o=$(env $E FAKE_RUNNING=1 STAGE=2 bash "$0" status); chk "단계 2 머리" "단계 2 (comp1 800 · 1000 K 여섯)"; chk "단계 2 대기" "comp1_s2_T800      \[대기\]"
  rm -rf "$T"; echo "selftest ${ok}/$((ok + bad))"; [ "$bad" = 0 ]
}

case "${1:-}" in
  run) run_queue;;
  status) status;;
  --selftest) selftest;;
  *) echo "쓰는 법: bash $(basename "$0") run | status | --selftest"; exit 2;;
esac
