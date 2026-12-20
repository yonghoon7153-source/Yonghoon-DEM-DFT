#!/usr/bin/env bash
# test_theta_v1_kgy_precheck.sh — θ V1 (kgy) 다시 돌리기 전 확인 블록의 가짜 HOME 시험 (리뷰 GR 실행 조건 · GS-0 · 2026-12-18)
#
#   bash tools/wad/test_theta_v1_kgy_precheck.sh            # 사례 다 → '통과 k/K'
#   bash tools/wad/test_theta_v1_kgy_precheck.sh --mutate   # 블록 검사를 한 자리씩 깨서 빨개지는지 → '변이 k/K 빨강'
#   DOC=<다른 md> · KEEP=1 · VERBOSE=1
#
# 블록 = kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md 의 첫 ```bash 울타리 (그대로 읽는다).
# 바꾸는 것은 시험 상수 VS (무효 봉인 지문) 하나뿐 — 가짜 봉인의 지문으로 (정확히 한 번 바뀌어야 한다).
# 가짜: nvidia-smi (사례마다 표본 줄) · tmux (has-session 만 · 사례마다 살아 있는 이름) · sleep (바로 끝) · 이름이 pw.x 인 프로세스 (진짜 sleep 사본).
# pgrep 은 진짜다 — 그래서 PID 이름공간 (unshare -pf --mount-proc) 안에서 돈다 (같은 기계의 다른 시험이 띄운 가짜 pw.x 를 안 보게).
#
# 이 시험이 못 하는 것: 진짜 kgy 의 nvidia-smi 꼴 (여러 장 · 제한 갈래 문구) · 진짜 S0-5 러너의 PAUSED 기록 (꼴은 run_li2s_stage0_kgy.sh pause_stop 을 따라 만든다) ·
#   사용자 대화형 셸의 별칭 · 옵션 (bash -c 로 돈다).
set -u
if [ "${PRECHECK_NS:-}" != 1 ]; then
  if unshare -pf --mount-proc true 2>/dev/null; then exec unshare -pf --mount-proc env PRECHECK_NS=1 bash "$0" "$@"; fi
  echo "⚠ PID 이름공간을 못 만든다 — 같은 기계의 pw.x 이름 프로세스가 양성 사례를 빨갛게 할 수 있다"
fi
MODE=${1:-}
REPO=$(cd "$(dirname "$0")/../.." && pwd -P)
DOC=${DOC:-$REPO/kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md}
VS0=a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e
T=$(cd "$(mktemp -d "${TMPDIR:-/tmp}/thpre.XXXXXX")" && pwd -P)
cleanup() { [ -n "${QP:-}" ] && kill "$QP" 2>/dev/null; [ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || rm -rf "$T"; }
trap cleanup EXIT
BLOCK0=$(awk 'BEGIN{t="``" "`"} $0==t"bash"{f=1;next} f&&$0==t{exit} f' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 읽었다 ($DOC)"; exit 2; }

# 가짜 명령
FB=$T/fakebin; mkdir -p "$FB" "$T/qbin"
cat > "$FB/nvidia-smi" <<'EOF'
#!/usr/bin/env bash
# 사례마다 $FAKE_DIR/smi 의 줄을 차례로 하나씩 (끝 줄 'FAIL' = 종료 1)
f=$FAKE_DIR/smi; c=$FAKE_DIR/smi.n; n=$(cat "$c" 2>/dev/null || echo 0); n=$((n+1)); echo "$n" > "$c"
l=$(sed -n "${n}p" "$f"); [ -n "$l" ] || l=$(tail -n 1 "$f")
[ "$l" = FAIL ] && exit 1; echo "$l"
EOF
cat > "$FB/tmux" <<'EOF'
#!/usr/bin/env bash
# has-session -t =<이름> 만 — $FAKE_DIR/tmux 에 그 이름이 있으면 0
[ "${1:-}" = has-session ] && [ "${2:-}" = -t ] || exit 9
n=${3#=}; grep -qxF "$n" "$FAKE_DIR/tmux" 2>/dev/null
EOF
printf '#!/usr/bin/env bash\nexit 0\n' > "$FB/sleep"
chmod +x "$FB/nvidia-smi" "$FB/tmux" "$FB/sleep"
cp "$(command -v sleep)" "$T/qbin/pw.x"

mk_home() {   # 정상 상태: S0-5 잠깐 멈춤 · 무효 런 (봉인 · done RC=0) · 09:07 런 (GPU 문 멈춤 · RC=2) · GPU 3889 MiB 13 %
  CUR=$T/c; rm -rf "$CUR"; H=$CUR/home; R=$H/work/runs; mkdir -p "$R/li2s_s05_kgy_run1" "$R/gbthv1_20261218_091154/out" "$R/gbthv1_20261218_090711" "$CUR/fake"
  printf 'PHASE=J\n사용자 요청 PAUSE_NOW — QE 걸음 끝에서 멈춤\n' > "$R/li2s_s05_kgy_run1/PAUSED.txt"
  printf 'PHASE=PAUSED\nSINCE=2026-12-18 15:40:00\nMSG=사용자 요청\n' > "$R/li2s_s05_kgy_run1/state.txt"
  printf '{"mock": "seal"}\n' > "$R/gbthv1_20261218_091154/out/v1_uma_energies.json"
  VSM=$(sha256sum < "$R/gbthv1_20261218_091154/out/v1_uma_energies.json" | cut -c1-64)
  printf '%s  v1_uma_energies.json\n' "$VSM" > "$R/gbthv1_20261218_091154/out/v1_uma_energies.json.sha256"
  echo "RC=0 WALL_S=46 START=x END=y PREFLIGHT_RC=0 DRIVER_RC=0" > "$R/gbthv1_20261218_091154/done.txt"
  echo "RC=2 WALL_S=5 START=x END=y PREFLIGHT_RC= DRIVER_RC=" > "$R/gbthv1_20261218_090711/done.txt"
  echo "STOP: GPU 문턱" > "$R/gbthv1_20261218_090711/STOPPED.txt"
  printf '3889, 13\n3889, 12\n3889, 13\n' > "$CUR/fake/smi"; : > "$CUR/fake/tmux"
}
snap() { (cd "$H" && find . -printf '%p %y %s %T@ %l\n' | LC_ALL=C sort); }
run_block() {   # run_block <블록 글> — 가짜 HOME · 가짜 PATH 에서 bash -c (대화형 붙여넣기 대신)
  local b=$1 n; n=$(grep -c "VS=$VS0;" <<< "$b")
  [ "$n" = 1 ] || { OUT="(시험 상수 VS 자리가 $n 개)"; LAST_RC=99; return; }
  b=${b/VS=$VS0;/VS=$VSM;}
  local s0; s0=$(snap)
  OUT=$(cd "$H" && env -i HOME="$H" PATH="$FB:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 FAKE_DIR="$CUR/fake" bash -c "$b" 2>&1); LAST_RC=$?
  [ "$(snap)" = "$s0" ] || OUT="$OUT"$'\n'"(HOME 이 바뀌었다 — 읽기만이 아니다)"
}
has() { grep -qF -- "$1" <<< "$OUT"; }
ok_pass() { has "✅ 확인 끝" && ! has "⛔" && ! has "HOME 이 바뀌었다"; }
ok_stop() { has "⛔ 걸림" && ! has "✅ 확인 끝" && ! has "HOME 이 바뀌었다"; }

PASS=0; TOT=0; FAILS=()
chk() { local id=$1 d=$2; shift 2; TOT=$((TOT+1))
  if "$@"; then PASS=$((PASS+1)); [ "${VERBOSE:-0}" = 1 ] && echo "  ✓ $id $d"
  else FAILS+=("$id"); [ "${QUIET:-0}" = 1 ] || { echo "  ✗ $id $d"; sed 's/^/      | /' <<< "$OUT" | tail -n 12; }; fi; }

cases() {   # cases <블록 글>
  local B=$1 R
  mk_home; run_block "$B"; chk p01 "정상 — 확인 끝 · ⚠ 없음 · 09:07 런은 실패 기록 (RC=2) 허용" eval 'ok_pass && ! has "⚠" && has "실패 기록 (RC=2 · 봉인 없음 · 허용)" && has "✓ gbthv1_20261218_091154 봉인 = 일반 파일" && has "V1 끝난 뒤 S0-5 시작 블록을 다시"'
  mk_home; printf '3889, 13\n9100, 12\n3889, 13\n' > "$CUR/fake/smi"; run_block "$B"; chk p02 "GPU 메모리 문턱 위 표본 하나 — 확인 끝 + ⚠ 1 (걸림 아님)" eval 'ok_pass && has "GPU ⚠ 1"'
  mk_home; printf '4382, 62\n' > "$CUR/fake/smi"; run_block "$B"; chk p02b "GPU 사용률 62 % (12-21 kgy 실측 · 사용률 조건 뺌) — ⚠ 없음" eval 'ok_pass && ! has "⚠" && has "4382 MiB · 62 % ✓"'
  mk_home; printf 'FAIL\n' > "$CUR/fake/smi"; run_block "$B"; chk p03 "nvidia-smi 실패 — ⚠ 3 (읽기 실패)" eval 'ok_pass && has "GPU ⚠ 3" && has "읽기 실패"'
  mk_home; printf '[N/A], 13\n' > "$CUR/fake/smi"; run_block "$B"; chk p03b "숫자 아닌 GPU 줄 — ⚠ (통과로 안 셈)" eval 'ok_pass && has "GPU ⚠ 3"'
  mk_home; printf -- '-1, 13\n' > "$CUR/fake/smi"; run_block "$B"; chk p03c "꼴 밖 GPU 줄 (음수 · 셈은 문턱 안) — ⚠ (꼴 검사가 막음)" eval 'ok_pass && has "GPU ⚠ 3"'
  mk_home; rm -rf "$H/work/runs/gbthv1_20261218_090711"; run_block "$B"; chk p04 "무효 런 말고 θ 폴더 없음 — 확인 끝" eval 'ok_pass && has "무효 런 말고는 없음"'
  R=$H/work/runs
  mk_home; R=$H/work/runs; printf 'PHASE=J\nSINCE=x\n' > "$R/li2s_s05_kgy_run1/state.txt"; rm "$R/li2s_s05_kgy_run1/PAUSED.txt"; run_block "$B"; chk n01 "S0-5 도는 중 (PAUSED 없음) — 걸림" eval 'ok_stop && has "아직 돈다 (PHASE=J)"'
  mk_home; R=$H/work/runs; printf 'PHASE=J\n' > "$R/li2s_s05_kgy_run1/state.txt"; run_block "$B"; chk n01b "PAUSED.txt 는 있는데 상태 PHASE=J — 걸림" eval 'ok_stop && has "아직 돈다"'
  mk_home; R=$H/work/runs; mv "$R/li2s_s05_kgy_run1/PAUSED.txt" "$CUR/p.txt"; ln -s "$CUR/p.txt" "$R/li2s_s05_kgy_run1/PAUSED.txt"; run_block "$B"; chk n01c "PAUSED.txt 가 링크 — 걸림" eval 'ok_stop'
  mk_home; R=$H/work/runs; rm "$R/li2s_s05_kgy_run1/state.txt"; run_block "$B"; chk n01d "state.txt 없음 — 걸림 (PHASE=없음)" eval 'ok_stop && has "PHASE=없음"'
  mk_home; R=$H/work/runs; rm "$R/li2s_s05_kgy_run1/PAUSED.txt"; printf 'PHASE=END\n' > "$R/li2s_s05_kgy_run1/state.txt"; date > "$R/li2s_s05_kgy_run1/END.txt"; run_block "$B"
  chk p05 "S0-5 이미 끝 (END) — 확인 끝 + V1 뒤 회수 블록" eval 'ok_pass && has "S0-5 는 이미 끝" && has "회수 블록"'
  mk_home; R=$H/work/runs; rm "$R/li2s_s05_kgy_run1/PAUSED.txt"; printf 'PHASE=STOP\n' > "$R/li2s_s05_kgy_run1/state.txt"; echo "STOP 사유" > "$R/li2s_s05_kgy_run1/STOPPED.txt"; run_block "$B"
  chk p06 "S0-5 멈춰 있음 (STOP) — 확인 끝 + 화면 먼저" eval 'ok_pass && has "S0-5 는 멈춰 있음" && has "감시 화면을 먼저"'
  mk_home; R=$H/work/runs; rm "$R/li2s_s05_kgy_run1/PAUSED.txt"; printf 'PHASE=END\n' > "$R/li2s_s05_kgy_run1/state.txt"; run_block "$B"; chk n01e "PHASE=END 인데 END.txt 없음 — 걸림" eval 'ok_stop && has "아직 돈다 (PHASE=END)"'
  mk_home; R=$H/work/runs; rm "$R/li2s_s05_kgy_run1/PAUSED.txt"; printf 'PHASE=STOP\n' > "$R/li2s_s05_kgy_run1/state.txt"; run_block "$B"; chk n01f "PHASE=STOP 인데 STOPPED.txt 없음 — 걸림" eval 'ok_stop'
  mk_home; R=$H/work/runs; printf 'PHASE=END\n' > "$R/li2s_s05_kgy_run1/state.txt"; run_block "$B"; chk n01g "PAUSED.txt 만 있고 PHASE=END (END.txt 없음) — 걸림" eval 'ok_stop'
  mk_home; R=$H/work/runs; rm "$R/li2s_s05_kgy_run1/PAUSED.txt"; printf 'PHASE=END\n' > "$R/li2s_s05_kgy_run1/state.txt"; date > "$CUR/e.txt"; ln -s "$CUR/e.txt" "$R/li2s_s05_kgy_run1/END.txt"; run_block "$B"; chk n01h "END.txt 가 링크 — 걸림" eval 'ok_stop'
  mk_home; echo li2s_s05 > "$CUR/fake/tmux"; run_block "$B"; chk n02 "tmux li2s_s05 남음 — 걸림" eval 'ok_stop && has "tmux li2s_s05 가 아직 있다"'
  mk_home; "$T/qbin/pw.x" 120 & QP=$!; run_block "$B"; kill "$QP" 2>/dev/null; wait "$QP" 2>/dev/null; QP=
  chk n03 "이름이 pw.x 인 우리 프로세스 — 걸림" eval 'ok_stop && has "우리 QE 프로세스 1 개가 아직 돈다"'
  mk_home; R=$H/work/runs; rm "$R/gbthv1_20261218_091154/out/v1_uma_energies.json"; run_block "$B"; chk n04 "무효 봉인 없음 — 걸림" eval 'ok_stop && has "봉인이 없거나"'
  mk_home; R=$H/work/runs; mv "$R/gbthv1_20261218_091154/out/v1_uma_energies.json" "$CUR/s.json"; ln -s "$CUR/s.json" "$R/gbthv1_20261218_091154/out/v1_uma_energies.json"; run_block "$B"
  chk n05 "무효 봉인이 링크 (가리키는 글은 같은 지문) — 걸림" eval 'ok_stop && has "봉인이 없거나"'
  mk_home; R=$H/work/runs; echo '{"mock": "other"}' > "$R/gbthv1_20261218_091154/out/v1_uma_energies.json"; run_block "$B"; chk n06 "무효 봉인 지문 다름 — 걸림" eval 'ok_stop && has "sha256 이 다르다"'
  mk_home; R=$H/work/runs; rm -rf "$R/gbthv1_20261218_091154"; run_block "$B"; chk n06b "무효 런 폴더 통째로 없음 — 걸림" eval 'ok_stop && has "봉인이 없거나"'
  mk_home; R=$H/work/runs; mkdir -p "$R/gbthv1_20261218_120000/out"; echo '{}' > "$R/gbthv1_20261218_120000/out/v1_uma_energies.json"; echo "RC=0 WALL_S=1" > "$R/gbthv1_20261218_120000/done.txt"; run_block "$B"
  chk n07 "무효 목록 밖 봉인 폴더 — 걸림" eval 'ok_stop && has "gbthv1_20261218_120000 — 봉인이 있다"'
  mk_home; R=$H/work/runs; mkdir -p "$R/gbthv1_20261218_120000/out"; ln -s /nonexistent "$R/gbthv1_20261218_120000/out/v1_uma_energies.json"; echo "RC=4 WALL_S=1" > "$R/gbthv1_20261218_120000/done.txt"; run_block "$B"
  chk n07b "끊긴 링크 봉인 — 걸림 (봉인이 있다 쪽)" eval 'ok_stop && has "봉인이 있다"'
  mk_home; R=$H/work/runs; mkdir -p "$R/gbthv1_20261218_120000/out"; echo "RC=0 WALL_S=1" > "$R/gbthv1_20261218_120000/done.txt"; run_block "$B"
  chk n08 "done RC=0 인데 봉인 없음 — 걸림" eval 'ok_stop && has "성공 기록 (done RC=0"'
  mk_home; R=$H/work/runs; mkdir -p "$R/gbthv1_20261218_120000/out"; echo "x  v1_uma_energies.json" > "$R/gbthv1_20261218_120000/out/v1_uma_energies.json.sha256"; echo "RC=4 WALL_S=1" > "$R/gbthv1_20261218_120000/done.txt"; run_block "$B"
  chk n09 "옆 sha 만 남음 (RC=4) — 걸림" eval 'ok_stop && has "성공 기록"'
  mk_home; R=$H/work/runs; mkdir -p "$R/gbthv1_20261218_120000/out"; echo 'verdict=봉인 끝' > "$R/gbthv1_20261218_120000/out/progress.txt"; echo "RC=4 WALL_S=1" > "$R/gbthv1_20261218_120000/done.txt"; run_block "$B"
  chk n10 "progress 봉인 끝만 남음 — 걸림" eval 'ok_stop && has "성공 기록"'
  mk_home; R=$H/work/runs; mkdir -p "$R/gbthv1_20261218_120000/out"; run_block "$B"; chk n11 "done.txt 없음 — 걸림" eval 'ok_stop && has "done.txt 가 없거나"'
  mk_home; R=$H/work/runs; mkdir -p "$R/gbthv1_20261218_120000"; echo "XRC=0 WALL_S=1" > "$R/gbthv1_20261218_120000/done.txt"; run_block "$B"; chk n12 "꼴 다른 done (XRC=0) — 걸림" eval 'ok_stop && has "꼴이 다르다"'
  mk_home; R=$H/work/runs; mkdir -p "$R/gbthv1_20261218_120000"; : > "$R/gbthv1_20261218_120000/done.txt"; run_block "$B"; chk n12b "빈 done — 걸림" eval 'ok_stop && has "done.txt 가 없거나"'
  mk_home; echo gbthv1 > "$CUR/fake/tmux"; run_block "$B"; chk n13 "tmux gbthv1 있음 — 걸림" eval 'ok_stop && has "tmux gbthv1 가 있다"'
  mk_home; run_block "$B"$'\n''IFS=$'"'"'\n\t'"'"; chk n14 "블록 뒤 줄은 판정에 영향 없음 (양성 그대로)" eval 'ok_pass'
  mk_home; run_block 'IFS=$'"'"'\n\t'"'"$'\n'"$B"; chk n15 "붙이는 셸의 IFS=\$'\\n\\t' — 결과 그대로 (블록 첫머리 표준 IFS)" eval 'ok_pass && has "실패 기록 (RC=2"'
}

if [ "$MODE" = --mutate ]; then
  MT=(); MO=(); MN=(); mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); }
  mut "잠깐 멈춤 검사 끔" 'if [ "$P" = PAUSED ] && reg PAUSED.txt; then' 'if true; then'
  mut "표지 파일 링크 허용" 'reg() { [ -s "$L5/$1" ] && [ ! -L "$L5/$1" ]; }' 'reg() { [ -s "$L5/$1" ]; }'
  mut "표지 파일 안 봄" 'reg() { [ -s "$L5/$1" ] && [ ! -L "$L5/$1" ]; }' 'reg() { true; }'
  mut "상태 PHASE 안 봄 (잠깐 멈춤)" 'if [ "$P" = PAUSED ] && reg PAUSED.txt; then' 'if reg PAUSED.txt; then'
  mut "끝 표지 안 봄" 'elif [ "$P" = END ] && reg END.txt; then' 'elif [ "$P" = END ]; then'
  mut "멈춤 표지 안 봄" 'elif [ "$P" = STOP ] && reg STOPPED.txt; then' 'elif [ "$P" = STOP ]; then'
  mut "끝이면 다음 할 일 안 바꿈" 'nx="V1 끝난 뒤 S0-5 는 다시 시작하지 말고 회수 블록"' 'nx="V1 끝난 뒤 S0-5 시작 블록을 다시"'
  mut "tmux li2s_s05 안 봄" 'if tmux has-session -t =li2s_s05 2>/dev/null; then' 'if false; then'
  mut "tmux 이름 정확 대조 끔" 'has-session -t =li2s_s05' 'has-session -t =li2s_s05_x'
  mut "QE 프로세스 안 셈" 'q=$(pgrep -u "$(id -u)" -x '"'"'pw\.x|neb\.x|mpirun'"'"' | wc -l)' 'q=0'
  mut "pw.x 빠짐" "'pw\\.x|neb\\.x|mpirun'" "'neb\\.x|mpirun'"
  mut "봉인 링크 허용" '[ -f "$F" ] && [ ! -L "$F" ] && ' '[ -f "$F" ] && '
  mut "봉인 지문 안 봄" ' && [ "$(sha256sum < "$F" | cut -c1-64)" = "$VS" ]' ''
  mut "다른 봉인 폴더 허용" 'if [ -e "$s" ] || [ -L "$s" ]; then no' 'if false; then no'
  mut "끊긴 링크 봉인 놓침" 'if [ -e "$s" ] || [ -L "$s" ]; then no' 'if [ -e "$s" ]; then no'
  mut "done RC=0 안 봄" 'elif [ "$rc" = 0 ] || ' 'elif '
  mut "옆 sha 안 봄" ' || [ -e "$s.sha256" ] || [ -L "$s.sha256" ]' ''
  mut "봉인 끝 안 봄" " || grep -qx 'verdict=봉인 끝' \"\$d/out/progress.txt\" 2>/dev/null" ''
  mut "done 없음 허용" 'elif [ ! -s "$d/done.txt" ] || [ -z "$rc" ]; then no' 'elif false; then no'
  mut "꼴 다른 done 허용" ' || [ -z "$rc" ]; then no' '; then no'
  mut "tmux gbthv1 안 봄" 'if tmux has-session -t =gbthv1 2>/dev/null; then' 'if false; then'
  mut "GPU 문턱 안 봄 (메모리)" '[ "$m" -le 8000 ]' 'true'
  mut "사용률을 다시 문턱으로 셈 (12-21 결정 전 꼴)" '&& [ "$m" -le 8000 ]; then' '&& [ "$m" -le 8000 ] && [ "$u" -le 30 ]; then'
  mut "GPU 줄 꼴 안 봄" '[[ "$g" =~ ^[0-9]+,\ [0-9]+$ ]] && ' ''
  mut "걸림을 판정이 안 셈" 'if [ "$bad" != 0 ]; then' 'if false; then'
  # 같은 뜻 변이 (빼 둠): 블록 첫머리 IFS=$' \t\n' 를 지워도 결과가 같다 — 블록에 IFS 를 타는 풀이 (따옴표 없는 확장 · read) 가 없다 (n15 가 그걸 본다 · 방어로 둔 줄).
  RED=0
  for i in "${!MT[@]}"; do
    o=${MO[$i]}; c=$(grep -cF -- "$o" <<< "$BLOCK0")
    if [ "$c" -lt 1 ]; then echo "  ⛔ 변이 자리 못 찾음 — ${MT[$i]}"; continue; fi
    MB=${BLOCK0/"$o"/"${MN[$i]}"}
    PASS=0; TOT=0; FAILS=(); QUIET=1 cases "$MB"
    if [ "${#FAILS[@]}" -gt 0 ]; then RED=$((RED+1)); echo "  ✓ 빨강 — ${MT[$i]} · FAIL [${FAILS[*]}]"; else echo "  ✗ 초록 (안 잡힘) — ${MT[$i]}"; fi
  done
  echo "변이 $RED/${#MT[@]} 빨강"; [ "$RED" = "${#MT[@]}" ]; exit
fi

cases "$BLOCK0"
echo "통과 $PASS/$TOT"
[ "$PASS" = "$TOT" ]
