#!/usr/bin/env bash
# =============================================================================
# read_b2o3_11b.sh — b2o3 11b 골격 열적안정 MD 판독 준비 (계산 없음 · CPU · gabia pw.x 옆에서 돌아도 된다)
#
#   계약: db/properties/b2o3_bo_placement_stage1_runlog_2026_11_09.json `11b_판독_계약_결과_전_2026_11_23`
#     (첫 단위가 끝나기 전에 박음 · 도구 판 837cc6e8b — 이 스크립트를 쓴 2026-11-29 까지 두 도구 변경 0)
#   ① 런마다 tools/ionic/framework_site_census.py --traj <run>/traj.xyz --dt_ps 0.1 --card <카드>
#        → <run>/site_census.json (+ site_census.log) · 카드 = db/properties/lpsocl_box331_closure_amendment_2026_09_11.json
#        · 프레임 간격 0.1 ps = 11b 계획 '100 fs 저장' (400 ps 생산 · 4000 프레임)
#   ② 단위마다 --aggregate <단위> --group_n (b2o3 P_center=8,S_free=6,Cl=16 · 대조 modelc_* P_center=10,S_free=4,Cl=16 —
#        계약 그대로) → $X/agg_<단위>.json (+ .log)
#   ③ 단위마다 β (기록 · 판정 아님) tools/ionic/msd_diffusive_check.py --glob '<단위>/s*/d0.00_cfg0/T*/msd.json'
#        --framework --from_traj --framework_elems --window 2 50 --save_fs 100 → $X/beta_<단위>.log
#        · 로그에는 **골격 검사 절만** 남기고 그 절의 Li MSD 열도 지운다 — 11b 카드 ⛔ '드라이버가 msd.json 에 D · Ea 를
#          쓰지만 읽지 않는다' (Li 확산 출력은 화면 · 파일 어디에도 안 남긴다)
#
#   ⛔ 못 하는 것 (한계)
#     · 판정하지 않는다 — 배치마다 8 런 사건 합 ≤ 2 단단 · ≥ 12 움직임 · 사이 회색 · 대조 > 2 무효 는 회수한
#       site_census.json 으로 따로 (계약 '배치마다_판정')
#     · 회수 · 커밋 · push 를 하지 않는다
#     · 궤적이 N_EXPECT (기본 32 = 단위 8 × 4 온도) 개가 아니면 시작하지 않는다 — 누락 ≠ 실패 (계약 '언제')
#     · census 가 invalid (rc 2) 이거나 죽은 런은 세고 다음으로 간다 — 그 배치 판정 보류는 판독 때 (계약)
#     · 이미 site_census.json 이 있는 런은 다시 안 돌린다 (끊긴 뒤 다시 띄워도 된다) — 내용이 맞는지는 판독이 본다
#     · --from_traj 는 msd.json 에 종별 MSD · 원자 수를 되쓴다 (그 도구의 동작 · 궤적은 안 건드린다)
#
#   쓰는 법 (gabia · tmux 안에서):
#     O=<…/s11b_md> X=<판독 출력 폴더> W=<worktree> PY=<uma python> bash tools/doping/read_b2o3_11b.sh
#     bash tools/doping/read_b2o3_11b.sh --selftest      # 가짜 python · 가짜 트리 · 음성 포함
# =============================================================================
set -u

CARD_REL=db/properties/lpsocl_box331_closure_amendment_2026_09_11.json
GN_B2O3="P_center=8,S_free=6,Cl=16"
GN_CTRL="P_center=10,S_free=4,Cl=16"

# β 출력 거르기 — 골격 검사 절만 · 그 절의 헤더 (MSD_Li) 줄 버림 · 런 줄에서 5 번째 칸 (MSD_Li) 을 뺀다
beta_filter() {
  awk '/골격\(비-Li\) 검사/{on=1}
       !on {next}
       /MSD_Li/ {next}
       ($7 ~ /^(framework_|sample_too_thin)/) {print $1, $2, "β=" $3, "ratio=" $4, $6, $7; next}
       {print}'
}

read_11b() {
  local O=$1 X=$2 W=$3 PY=$4
  local C=$W/$CARD_REL CEN=$W/tools/ionic/framework_site_census.py MSD=$W/tools/ionic/msd_diffusive_check.py
  ts() { date '+%m-%d %H:%M:%S'; }
  [ -f "$C" ] && [ -f "$CEN" ] && [ -f "$MSD" ] || { echo "⛔ 카드 · 도구가 없다 (W=$W) — 시작하지 않는다"; return 2; }
  local TR=()
  mapfile -t TR < <(ls "$O"/*/s[12]/d0.00_cfg0/T*/traj.xyz 2>/dev/null | sort)
  [ "${#TR[@]}" = "${N_EXPECT:-32}" ] || { echo "⛔ 궤적 ${#TR[@]} 개 ≠ ${N_EXPECT:-32} — 시작하지 않는다 (누락 ≠ 실패)"; return 2; }
  mkdir -p "$X"
  echo "[$(ts)] census 시작 · 궤적 ${#TR[@]} · census $(sha256sum "$CEN" | cut -c1-16) · msd $(sha256sum "$MSD" | cut -c1-16) · 카드 $(basename "$C")"
  local n=0 bad=0 t d rc
  for t in "${TR[@]}"; do
    d=$(dirname "$t"); n=$((n + 1))
    if [ -s "$d/site_census.json" ]; then echo "[$(ts)] ↷ ${d#"$O"/} (있음 · 다시 안 돌림)"; continue; fi
    "$PY" "$CEN" --traj "$t" --dt_ps 0.1 --card "$C" --out "$d/site_census.json" > "$d/site_census.log" 2>&1
    rc=$?
    [ "$rc" = 0 ] || bad=$((bad + 1))
    echo "[$(ts)] ${d#"$O"/} rc=$rc · $(grep -a -m1 '판정' "$d/site_census.log" | sed 's/^ *//')"
  done
  echo "[$(ts)] census 끝 — 런 $n · rc≠0 $bad"
  local u nm g
  for u in "$O"/*/; do
    u=${u%/}; [ -d "$u/s1" ] || continue; nm=$(basename "$u")
    case "$nm" in modelc_*) g=$GN_CTRL ;; *) g=$GN_B2O3 ;; esac
    "$PY" "$CEN" --aggregate "$u" --group_n "$g" --out "$X/agg_$nm.json" > "$X/agg_$nm.log" 2>&1
    rc=$?
    echo "[$(ts)] 집계 $nm rc=$rc ($g)"
    "$PY" "$MSD" --glob "$u/s*/d0.00_cfg0/T*/msd.json" --framework --from_traj --framework_elems --window 2 50 --save_fs 100 2>&1 \
      | beta_filter > "$X/beta_$nm.log"
    rc=${PIPESTATUS[0]}
    echo "[$(ts)] β $nm rc=$rc · 줄 $(wc -l < "$X/beta_$nm.log") (기록만 · Li 열 지움)"
  done
  echo "[$(ts)] 끝"
}

selftest() {
  local T ok=0 bad=0
  T=$(mktemp -d)
  chk() { if eval "$2"; then ok=$((ok + 1)); echo "  ✓ $1"; else bad=$((bad + 1)); echo "  ✗ $1"; fi; }
  mkdir -p "$T/W/db/properties" "$T/W/tools/ionic" "$T/X"
  : > "$T/W/$CARD_REL"; : > "$T/W/tools/ionic/framework_site_census.py"; : > "$T/W/tools/ionic/msd_diffusive_check.py"
  local u s K
  for u in cfg0001_E-1 modelc_1x2x5_124; do for s in s1 s2; do for K in 300 1000; do
    mkdir -p "$T/O/$u/$s/d0.00_cfg0/T$K"; : > "$T/O/$u/$s/d0.00_cfg0/T$K/traj.xyz"; : > "$T/O/$u/$s/d0.00_cfg0/T$K/msd.json"
  done; done; done
  echo '{"pre": 1}' > "$T/O/cfg0001_E-1/s1/d0.00_cfg0/T300/site_census.json"     # 이미 있는 런 → 건너뛴다
  cat > "$T/py" <<'EOF'
#!/usr/bin/env bash
# 가짜 python — 부른 인자를 적고 도구 흉내만 낸다
echo "$*" >> "$(dirname "$0")/calls.log"
args=("$@"); out=""; mode=""
for ((i=0; i<${#args[@]}; i++)); do
  case "${args[$i]}" in --out) out=${args[$((i+1))]};; --traj) mode=traj;; --aggregate) mode=agg;; --glob) mode=beta;; esac
done
case $mode in
  traj) echo '{}' > "$out"; echo "  ★ 판정: **framework_rigid** · 이벤트 0"
        case "$*" in *modelc_1x2x5_124/s2/d0.00_cfg0/T1000*) exit 2;; esac; exit 0;;
  agg)  echo '{}' > "$out"; exit 0;;
  beta) echo "case D_Li=1.23e-05 cm2/s 소수점 Li 확산 (지워져야 한다)"
        echo ""
        echo "골격(비-Li) 검사 — Li 만 움직여야 한다"
        echo "case                                 worst   beta   ratio   MSD_Li  판정"
        printf '%-34s %7s %6s %7.3f %8.1f  %s %s\n' "cfg/s1/T300" "S(44)" "0.31" 0.012 77.7 "⭕" "framework_rigid"
        echo "      S   n=44   β=  0.31  ratio=  0.012  판정 sev=0"
        echo "✅ 1개 전부 골격이 고정돼 있다"; exit 0;;
esac
EOF
  chmod +x "$T/py"
  local OUT
  OUT=$(N_EXPECT=8 read_11b "$T/O" "$T/X" "$T/W" "$T/py" 2>&1)
  local rc=$?
  chk "[양성] 정상 트리 → rc 0 · 끝 줄" "[ $rc = 0 ] && printf '%s' \"\$OUT\" | grep -q '끝\$'"
  chk "[양성] census 7 번 부름 (8 중 1 은 이미 있어 건너뜀)" "[ \"\$(grep -c -- '--traj' $T/calls.log)\" = 7 ] && printf '%s' \"\$OUT\" | grep -q '↷ cfg0001_E-1/s1/d0.00_cfg0/T300'"
  chk "[양성] census 에 프레임 0.1 ps · 카드 경로를 넘긴다" "grep -- '--traj' $T/calls.log | grep -v -- '--dt_ps 0.1 --card $T/W/$CARD_REL' | wc -l | grep -qx 0"
  chk "[음성] census rc 2 (invalid) 런을 세고 계속 간다" "printf '%s' \"\$OUT\" | grep -q 'modelc_1x2x5_124/s2/d0.00_cfg0/T1000 rc=2' && printf '%s' \"\$OUT\" | grep -q 'rc≠0 1'"
  chk "[양성] 집계 group_n — b2o3 8/6/16 · 대조 modelc 10/4/16" "grep -- '--aggregate $T/O/cfg0001_E-1 ' $T/calls.log | grep -q -- '$GN_B2O3' && grep -- '--aggregate $T/O/modelc_1x2x5_124 ' $T/calls.log | grep -q -- '$GN_CTRL'"
  chk "[음성] β 로그에 Li 확산 출력 · Li MSD 값 (77.7) · MSD_Li 머리줄이 없다" "! grep -q 'D_Li\\|77.7\\|MSD_Li' $T/X/beta_cfg0001_E-1.log"
  chk "[양성] β 로그에 골격 원소 줄 · 판정 · β · ratio 는 남는다" "grep -q '      S   n=44' $T/X/beta_cfg0001_E-1.log && grep -q 'cfg/s1/T300 S(44) β=0.31 ratio=0.012 ⭕ framework_rigid' $T/X/beta_cfg0001_E-1.log"
  chk "[양성] β 에 --framework --from_traj --framework_elems --window 2 50 --save_fs 100" "[ \"\$(grep -c -- '--glob .* --framework --from_traj --framework_elems --window 2 50 --save_fs 100' $T/calls.log)\" = 2 ]"
  rm -f "$T/O/modelc_1x2x5_124/s2/d0.00_cfg0/T1000/traj.xyz"
  : > "$T/calls.log"
  OUT=$(N_EXPECT=8 read_11b "$T/O" "$T/X2" "$T/W" "$T/py" 2>&1); rc=$?
  chk "[음성] 궤적 하나 없음 (7 ≠ 8) → 시작하지 않는다 (아무것도 안 부르고 출력 폴더도 안 만든다)" "[ $rc = 2 ] && [ ! -s $T/calls.log ] && [ ! -e $T/X2 ]"
  OUT=$(N_EXPECT=7 read_11b "$T/O" "$T/X3" "$T/nowhere" "$T/py" 2>&1); rc=$?
  chk "[음성] 카드 · 도구가 없는 worktree → 시작하지 않는다" "[ $rc = 2 ] && printf '%s' \"\$OUT\" | grep -q '카드 · 도구가 없다'"
  rm -rf "$T"
  echo "selftest $([ $bad = 0 ] && echo PASS || echo FAIL) ($ok/$((ok + bad)))"
  [ $bad = 0 ]
}

if [ "${1:-}" = "--selftest" ]; then selftest; exit $?; fi
: "${O:?O=<s11b_md 폴더> 가 필요하다}" "${X:?X=<판독 출력 폴더> 가 필요하다}" "${W:?W=<worktree> 가 필요하다}" "${PY:?PY=<uma python> 이 필요하다}"
read_11b "$O" "$X" "$W" "$PY"
