#!/usr/bin/env bash
# test_theta_v1_kgy_precheck.sh — θ V1 (kgy) 다시 돌리기 전 확인 블록의 가짜 HOME 시험 (리뷰 GR 실행 조건 · GS-0 · 2026-12-18 · GT-B 2026-12-21)
#
#   bash tools/wad/test_theta_v1_kgy_precheck.sh            # 사례 다 → '통과 k/K'
#   bash tools/wad/test_theta_v1_kgy_precheck.sh --mutate   # 기준선 (변이 없는 블록) 이 다 통과해야 · 그 뒤 블록 검사를 한 자리씩 깨서 빨개지는지 → '변이 k/K 빨강'
#   DOC=<다른 md> · KEEP=1 · VERBOSE=1
#
# 블록 = kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md 의 첫 ```bash 울타리 (그대로 읽는다).
# 바꾸는 것은 시험 상수 VS (무효 봉인 지문) 하나뿐 — 가짜 봉인의 지문으로 (정확히 한 번 바뀌어야 한다).
# 가짜: nvidia-smi (사례마다 표본 줄 — 'FAIL' = 종료 1 · 'RC<n>:<글>' = 글 뒤 종료 n · 'SPAWN:<글>' = 그 표본 때 이름이 pw.x 인 프로세스를 띄움 · 글은 printf %b 로 (\n · \0)) ·
#   tmux (has-session 만 · 있으면 0 · 없으면 "can't find session" + 종료 1 · = 없는 이름은 앞자리 맞춤 · mock tmux_rc = 127 없음 · 1 다른 오류 · nosrv = 서버 없음 꼴) ·
#   pgrep · id (mock pgrep_rc · id_fail 이면 그 꼴로 실패 · 아니면 진짜) · sleep (바로 끝) · 이름이 pw.x · mpiexec · orterun · prterun · mpiexec.openmpi 인 프로세스 (진짜 sleep 사본).
# pgrep 은 진짜다 — 그래서 PID 이름공간 안에서 돈다 (같은 기계의 다른 시험이 띄운 가짜 pw.x 를 안 보게): unshare -Urfp --mount-proc 먼저 (권한 없는 기계 · GS P2-6) ·
#   안 되면 unshare -pf --mount-proc · 둘 다 그 안에서 setpriv 로 DAC override 를 뺀다 (권한 000 사례가 진짜로 막히게 — 새 사용자 이름공간은 능력을 다 되돌려 준다).
# --mutate 는 기준선 (변이 없는 블록) 이 다 통과할 때만 변이를 센다 (GS P2-6 — 기준선이 실패하면 '빨강' 이 거짓이다).
#
# 이 시험이 못 하는 것: 진짜 kgy 의 nvidia-smi 꼴 (제한 갈래 문구) · 진짜 S0-5 러너의 PAUSED 기록 (꼴은 run_li2s_stage0_kgy.sh pause_stop 을 따라 만든다) ·
#   사용자 대화형 셸의 별칭 (bash -c 로 돈다 — 셸 옵션 set -f · failglob · nullglob · GLOBIGNORE · set -eo pipefail · IFS 는 블록 앞 줄로 흉내) · 진짜 tmux 판마다의 오류 문구 (3.4 · 옛 꼴 둘만).
set -u
if [ "${PRECHECK_NS:-}" != 1 ]; then
  DROP=(); command -v setpriv > /dev/null 2>&1 && DROP=(setpriv --bounding-set -dac_override,-dac_read_search,-fowner)
  for NS in "unshare -Urfp --mount-proc" "unshare -pf --mount-proc"; do
    [ "${#DROP[@]}" -gt 0 ] && $NS "${DROP[@]}" true 2>/dev/null && exec $NS "${DROP[@]}" env PRECHECK_NS=1 bash "$0" "$@"
    $NS true 2>/dev/null && exec $NS env PRECHECK_NS=1 bash "$0" "$@"
  done
  echo "⚠ PID 이름공간을 못 만든다 — 같은 기계의 pw.x 이름 프로세스가 양성 사례를 빨갛게 할 수 있다 (--mutate 는 기준선이 통과할 때만 센다)"
fi
MODE=${1:-}
REPO=$(cd "$(dirname "$0")/../.." && pwd -P)
DOC=${DOC:-$REPO/kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md}
VS0=a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e
T=$(cd "$(mktemp -d "${TMPDIR:-/tmp}/thpre.XXXXXX")" && pwd -P)
cleanup() { [ -n "${QP:-}" ] && kill "$QP" 2>/dev/null; [ -f "$T/c/fake/spawn.pid" ] && kill "$(cat "$T/c/fake/spawn.pid")" 2>/dev/null; chmod -R u+rwx "$T" 2>/dev/null
  [ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || rm -rf "$T"; }
trap cleanup EXIT
BLOCK0=$(awk 'BEGIN{t="``" "`"} $0==t"bash"{f=1;next} f&&$0==t{exit} f' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 읽었다 ($DOC)"; exit 2; }

# 가짜 명령
FB=$T/fakebin; QB=$T/qbin; mkdir -p "$FB" "$QB"
RPG=$(command -v pgrep); RID=$(command -v id)
cat > "$FB/nvidia-smi" <<EOF
#!/usr/bin/env bash
# 사례마다 \$FAKE_DIR/smi 의 줄을 차례로 하나씩 — FAIL = 종료 1 · RC<n>:<글> = 글 뒤 종료 n · SPAWN:<글> = 이름이 pw.x 인 프로세스를 띄우고 글 · 글은 printf %b (\\n · \\0)
f=\$FAKE_DIR/smi; c=\$FAKE_DIR/smi.n; n=\$(cat "\$c" 2>/dev/null || echo 0); n=\$((n+1)); echo "\$n" > "\$c"
l=\$(sed -n "\${n}p" "\$f"); [ -n "\$l" ] || l=\$(tail -n 1 "\$f")
case \$l in
  FAIL) exit 1;;
  RC*:*) r=\${l%%:*}; printf '%b\n' "\${l#*:}"; exit "\${r#RC}";;
  SPAWN:*) "$QB/pw.x" 60 > /dev/null 2>&1 & echo \$! > "\$FAKE_DIR/spawn.pid"; printf '%b\n' "\${l#SPAWN:}";;
  *) printf '%b\n' "\$l";;
esac
EOF
cat > "$FB/tmux" <<'EOF'
#!/usr/bin/env bash
# has-session -t =<이름> 만 — $FAKE_DIR/tmux 에 그 이름이 있으면 0 · 없으면 "can't find session" + 1 (tmux 3.4 꼴) · = 없으면 앞자리 맞춤 (진짜 tmux 처럼) ·
#   tmux_rc = 127 (tmux 없음) · 1 (다른 오류 — 소켓 권한) · nosrv = 서버 없음 꼴 (3.4: error connecting … (No such file or directory) · 옛 판: no server running on …) · tmux_cfs_rc = 'can't find session' 문구 + 그 종료
[ "${1:-}" = has-session ] && [ "${2:-}" = -t ] || exit 9
if [ -s "$FAKE_DIR/tmux_rc" ]; then r=$(cat "$FAKE_DIR/tmux_rc"); [ "$r" = 127 ] && exit 127; echo "error connecting to /tmp/tmux-0/default (Permission denied)" >&2; exit "$r"; fi
[ -s "$FAKE_DIR/tmux_cfs_rc" ] && { echo "can't find session: ${3#=}" >&2; exit "$(cat "$FAKE_DIR/tmux_cfs_rc")"; }   # 문구는 '없음' 꼴인데 종료가 1 이 아님 (다른 판 · 감싼 스크립트)
case $(cat "$FAKE_DIR/tmux_nosrv" 2>/dev/null) in
  new) echo "error connecting to /tmp/tmux-0/default (No such file or directory)" >&2; exit 1;;
  old) echo "no server running on /tmp/tmux-0/default" >&2; exit 1;;
esac
case $3 in =*) grep -qxF "${3#=}" "$FAKE_DIR/tmux" 2>/dev/null && exit 0;; *) grep -q "^$3" "$FAKE_DIR/tmux" 2>/dev/null && exit 0;; esac
echo "can't find session: ${3#=}" >&2; exit 1
EOF
cat > "$FB/pgrep" <<EOF
#!/usr/bin/env bash
[ -s "\$FAKE_DIR/pgrep_rc" ] && exit "\$(cat "\$FAKE_DIR/pgrep_rc")"
exec "$RPG" "\$@"
EOF
cat > "$FB/id" <<EOF
#!/usr/bin/env bash
[ -e "\$FAKE_DIR/id_fail" ] && [ "\${1:-}" = -u ] && exit 1
exec "$RID" "\$@"
EOF
printf '#!/usr/bin/env bash\nexit 0\n' > "$FB/sleep"
chmod +x "$FB/nvidia-smi" "$FB/tmux" "$FB/pgrep" "$FB/id" "$FB/sleep"
for q in pw.x mpiexec orterun prterun mpiexec.openmpi; do cp "$(command -v sleep)" "$QB/$q"; done

mk_home() {   # 정상 상태: S0-5 잠깐 멈춤 · 무효 런 (봉인 · done RC=0) · 09:07 런 (GPU 문 멈춤 · RC=2) · GPU 3889 MiB 13 %
  [ -d "${CUR:-/nonexistent}" ] && chmod -R u+rwx "$CUR" 2>/dev/null
  [ -f "${CUR:-/x}/fake/spawn.pid" ] && kill "$(cat "$CUR/fake/spawn.pid")" 2>/dev/null
  CUR=$T/c; rm -rf "$CUR"; H=$CUR/home; R=$H/work/runs; mkdir -p "$R/li2s_s05_kgy_run1" "$R/gbthv1_20261218_091154/out" "$R/gbthv1_20261218_090711" "$CUR/fake"
  printf 'PHASE=J\n사용자 요청 PAUSE_NOW — QE 걸음 끝에서 멈춤\n' > "$R/li2s_s05_kgy_run1/PAUSED.txt"
  printf 'PHASE=PAUSED\nSINCE=2026-12-18 15:40:00\nMSG=사용자 요청\n' > "$R/li2s_s05_kgy_run1/state.txt"
  printf '{"mock": "seal"}\n' > "$R/gbthv1_20261218_091154/out/v1_uma_energies.json"
  VSM=$(sha256sum < "$R/gbthv1_20261218_091154/out/v1_uma_energies.json" | cut -c1-64)
  printf '%s  v1_uma_energies.json\n' "$VSM" > "$R/gbthv1_20261218_091154/out/v1_uma_energies.json.sha256"
  echo "RC=0 WALL_S=46 START=x END=y PREFLIGHT_RC=0 DRIVER_RC=0" > "$R/gbthv1_20261218_091154/done.txt"
  echo "RC=2 WALL_S=5 START=x END=y PREFLIGHT_RC=- DRIVER_RC=-" > "$R/gbthv1_20261218_090711/done.txt"
  echo "STOP: GPU 문턱" > "$R/gbthv1_20261218_090711/STOPPED.txt"
  printf '3889, 13\n3889, 12\n3889, 13\n' > "$CUR/fake/smi"; : > "$CUR/fake/tmux"
}
snap() { (cd "$H" && find . -printf '%p %y %s %T@ %m %l\n' 2>/dev/null | LC_ALL=C sort); }
run_block() {   # run_block <블록 글> — 가짜 HOME · 가짜 PATH 에서 bash -c (대화형 붙여넣기 대신)
  local b=$1 n; n=$(grep -c "VS=$VS0;" <<< "$b")
  [ "$n" = 1 ] || { OUT="(시험 상수 VS 자리가 $n 개)"; LAST_RC=99; return; }
  b=${b/VS=$VS0;/VS=$VSM;}
  local s0; s0=$(snap)
  OUT=$(cd "$H" && env -i HOME="$H" PATH="$FB:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 FAKE_DIR="$CUR/fake" bash -c "$b" 2>&1); LAST_RC=$?
  [ -f "$CUR/fake/spawn.pid" ] && { kill "$(cat "$CUR/fake/spawn.pid")" 2>/dev/null; rm -f "$CUR/fake/spawn.pid"; }
  [ "$(snap)" = "$s0" ] || OUT="$OUT"$'\n'"(HOME 이 바뀌었다 — 읽기만이 아니다)"
}
has() { grep -qF -- "$1" <<< "$OUT"; }
ok_pass() { has "✅ 확인 끝" && ! has "⛔" && ! has "HOME 이 바뀌었다" && [ "$LAST_RC" = 0 ]; }
ok_stop() { has "⛔ 걸림" && ! has "✅ 확인 끝" && ! has "HOME 이 바뀌었다"; }
dac_blocks() {   # 권한 000 이 진짜로 막는가 (root 의 DAC override 가 빠졌나) — 권한 사례의 전제
  local d=$T/dacprobe; rm -rf "$d"; mkdir -p "$d/x" && chmod 000 "$d/x"; local r=0; [ -r "$d/x" ] && r=1; chmod 700 "$d/x"; return $r; }
o_lock() { chmod "$2" "$1"; }   # o_lock <경로> <모드> — 사례 뒤 mk_home 이 u+rwx 로 되돌린다

PASS=0; TOT=0; FAILS=()
chk() { local id=$1 d=$2; shift 2; TOT=$((TOT+1))
  if "$@"; then PASS=$((PASS+1)); [ "${VERBOSE:-0}" = 1 ] && echo "  ✓ $id $d"
  else FAILS+=("$id"); [ "${QUIET:-0}" = 1 ] || { echo "  ✗ $id $d"; sed 's/^/      | /' <<< "$OUT" | tail -n 12; }; fi; }
pchk() {   # pchk <id> <설명> <준비 셸 글> <기대 eval> — 권한 000 사례 (DAC override 가 있으면 준비 오류로 빨강 — 거짓 초록 대신)
  if dac_blocks; then mk_home; R=$H/work/runs; eval "$3"; run_block "$B"; chmod -R u+rwx "$CUR" 2>/dev/null; chk "$1" "$2" eval "$4"
  else OUT="준비 오류 — 권한 000 이 안 막는다 (root 의 DAC override · setpriv --bounding-set -dac_override,-dac_read_search,-fowner 로 돌려야)"; chk "$1" "$2" false; fi; }
S2OK='okrec() { grep -aqE '"'"'^RC=0([^0-9]|$)'"'"' "$1/done.txt" 2>/dev/null || [ -e "$1/out/v1_uma_energies.json.sha256" ] || [ -L "$1/out/v1_uma_energies.json.sha256" ] || grep -aq '"'"'^verdict=봉인 끝'"'"' "$1/out/progress.txt" 2>/dev/null; }'
s2_aligned() {   # 확인 블록의 성공 기록 잣대 = θ 문서 §2 의 okrec (GS S11 'align with §2') — GU-B (GT V6) 뒤 §2 는 같은 세 잣대를 gq (grep 종료 2 = 읽기 오류 멈춤) 로 읽는다:
  #   확인 블록 글 (다시 안 붙임 · 안 고침) 의 grep -aqE/-aq … 2>/dev/null 을 gq … 로 바꾼 글 = §2 okrec (잣대 셋 · 차례 · 파일 같음 · 읽기 오류 처리만 다름)
  local tdoc=$REPO/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md s2 n
  s2=$(awk -v h='## 2.' 'BEGIN{t="``" "`"} index($0,h)==1{a=1} a&&$0==t"bash"{f=1;next} f&&$0==t{exit} f' "$tdoc")
  n=${S2OK//"grep -aqE '"/"gq '"}; n=${n//"grep -aq '"/"gq '"}; n=${n//" 2>/dev/null"/}
  grep -qF "$S2OK" <<< "$B" && grep -qF " && $n" <<< "$s2" && [ "$n" != "$S2OK" ]; }

cases() {   # cases <블록 글>
  local B=$1 R
  mk_home; run_block "$B"; chk p01 "정상 — 확인 끝 · ⚠ 없음 · 09:07 런은 실패 기록 (RC=2) 허용 · QE 두 번 (첫 조회 · GPU 표본 뒤)" eval 'ok_pass && ! has "⚠" && has "실패 기록 (RC=2 · 봉인 없음 · 허용)" && has "✓ gbthv1_20261218_091154 봉인 = 일반 파일" && has "V1 끝난 뒤 S0-5 시작 블록을 다시" &&
    has "✓ 우리 QE · MPI 프로세스 0 (첫 조회)" && has "✓ 우리 QE · MPI 프로세스 0 (GPU 표본 뒤 다시)" && has "✓ tmux li2s_s05 없음" && has "✓ tmux gbthv1 없음"'
  mk_home; printf '3889, 13\n9100, 12\n3889, 13\n' > "$CUR/fake/smi"; run_block "$B"; chk p02 "GPU 메모리 문턱 위 표본 하나 — 확인 끝 + ⚠ 1 (걸림 아님)" eval 'ok_pass && has "GPU ⚠ 1"'
  mk_home; printf '4382, 62\n' > "$CUR/fake/smi"; run_block "$B"; chk p02b "GPU 사용률 62 % (12-21 kgy 실측 · 사용률 30 % 문 뺌) — ⚠ 없음" eval 'ok_pass && ! has "⚠" && has "4382 MiB · 62 % ✓"'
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
  mk_home; "$QB/pw.x" 120 & QP=$!; run_block "$B"; kill "$QP" 2>/dev/null; wait "$QP" 2>/dev/null; QP=
  chk n03 "이름이 pw.x 인 우리 프로세스 — 걸림 (첫 조회 · 표본 뒤 둘 다)" eval 'ok_stop && has "우리 QE · MPI 프로세스 1 개가 아직 돈다 (첫 조회)" && has "우리 QE · MPI 프로세스 1 개가 아직 돈다 (GPU 표본 뒤 다시)"'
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
  mk_home; echo gbthv1 > "$CUR/fake/tmux"; run_block "$B"; chk n13 "tmux gbthv1 있음 — 걸림" eval 'ok_stop && has "tmux gbthv1 가 아직 있다"'
  mk_home; run_block "$B"$'\n''IFS=$'"'"'\n\t'"'"; chk n14 "블록 뒤 줄은 판정에 영향 없음 (양성 그대로)" eval 'ok_pass'
  mk_home; run_block 'IFS=$'"'"'\n\t'"'"$'\n'"$B"; chk n15 "붙이는 셸의 IFS=\$'\\n\\t' — 결과 그대로 (블록 첫머리 표준 IFS)" eval 'ok_pass && has "실패 기록 (RC=2"'
  # ── GT-B (GS S11 · Codex P2-1 · agy P2-4): 프로세스 · tmux 조회 실패는 '없음' 이 아니다 · MPI 런처 · 표본 뒤 다시 · done.txt 꼴은 §2 와 같은 잣대
  mk_home; echo 127 > "$CUR/fake/pgrep_rc"; "$QB/pw.x" 120 & QP=$!; run_block "$B"; kill "$QP" 2>/dev/null; wait "$QP" 2>/dev/null; QP=
  chk n16 "pgrep 이 없음 (종료 127 — agy a1 · Codex pgrep_unavailable) · pw.x 도는 중 — 걸림 '조회 실패' (옛 꼴은 wc 가 0 으로 가려 ✅)" eval 'ok_stop && has "QE · MPI 프로세스 조회 실패 (pgrep 종료 127" && ! has "✓ 우리 QE"'
  mk_home; echo 2 > "$CUR/fake/pgrep_rc"; run_block "$B"; chk n16b "pgrep 오류 (종료 2 — Codex pgrep_error) — 걸림 '조회 실패'" eval 'ok_stop && has "조회 실패 (pgrep 종료 2" && ! has "✓ 우리 QE"'
  mk_home; : > "$CUR/fake/id_fail"; run_block "$B"; chk n16c "id -u 실패 (Codex id_error) — 걸림 (계정 번호를 몰라 못 셈)" eval 'ok_stop && has "못 셌다 (계정 번호 id -u 조회 실패 · 첫 조회)" && ! has "✓ 우리 QE"'
  local q
  for q in mpiexec orterun prterun mpiexec.openmpi; do
    mk_home; "$QB/$q" 120 & QP=$!; run_block "$B"; kill "$QP" 2>/dev/null; wait "$QP" 2>/dev/null; QP=
    chk "n17-$q" "MPI 런처 $q (agy a2 · GS S11) — 걸림" eval 'ok_stop && has "우리 QE · MPI 프로세스 1 개가 아직 돈다 (첫 조회)"'
  done
  mk_home; printf '3889, 13\nSPAWN:3889, 12\n3889, 13\n' > "$CUR/fake/smi"; run_block "$B"
  chk n18 "GPU 표본 도중 QE 시작 (Codex qe_during_samples) — 첫 조회 ✓ · 표본 뒤 다시 걸림" eval 'ok_stop && has "✓ 우리 QE · MPI 프로세스 0 (첫 조회)" && has "우리 QE · MPI 프로세스 1 개가 아직 돈다 (GPU 표본 뒤 다시)"'
  mk_home; echo 127 > "$CUR/fake/tmux_rc"; run_block "$B"; chk n19 "tmux 없음 (종료 127 — Codex tmux_error) — 걸림 '조회 실패' 둘 (li2s_s05 · gbthv1)" eval 'ok_stop && has "tmux li2s_s05 조회 실패 (종료 127" && has "tmux gbthv1 조회 실패 (종료 127" && ! has "✓ tmux"'
  mk_home; echo 1 > "$CUR/fake/tmux_rc"; run_block "$B"; chk n19b "tmux 다른 오류 (종료 1 · 소켓 권한) — 걸림 '조회 실패' (세션 없음으로 안 읽음)" eval 'ok_stop && has "tmux li2s_s05 조회 실패 (종료 1" && ! has "✓ tmux"'
  mk_home; echo new > "$CUR/fake/tmux_nosrv"; run_block "$B"; chk p07 "tmux 서버 없음 (3.4 꼴 'error connecting … No such file or directory') — 세션 없음 ✓" eval 'ok_pass && has "✓ tmux li2s_s05 없음" && has "✓ tmux gbthv1 없음"'
  mk_home; echo old > "$CUR/fake/tmux_nosrv"; run_block "$B"; chk p07b "tmux 서버 없음 (옛 꼴 'no server running') — 세션 없음 ✓" eval 'ok_pass && has "✓ tmux li2s_s05 없음"'
  mk_home; echo li2s_s05_old > "$CUR/fake/tmux"; run_block "$B"; chk p07c "이름이 li2s_s05 로 시작하는 다른 세션만 — 정확한 이름이라 ✓ (= 앞자리 맞춤 아님)" eval 'ok_pass && has "✓ tmux li2s_s05 없음"'
  mk_home; R=$H/work/runs; mkdir -p "$R/gbthv1_20261220_120000/out"; printf 'RC=2 WALL_S=5\nRC=0 WALL_S=46 START=x END=y PREFLIGHT_RC=0 DRIVER_RC=0\n' > "$R/gbthv1_20261220_120000/done.txt"; run_block "$B"
  chk n20 "done.txt 둘째 줄이 RC=0 (agy b5 — 첫 줄만 보던 옛 꼴은 ✅ · §2 okrec 는 멈춤) — 걸림 '성공 기록'" eval 'ok_stop && has "gbthv1_20261220_120000 — 성공 기록"'
  mk_home; R=$H/work/runs; mkdir -p "$R/gbthv1_20261220_120000/out"; echo "RC=00 WALL_S=46 START=x END=y PREFLIGHT_RC=0 DRIVER_RC=0" > "$R/gbthv1_20261220_120000/done.txt"; run_block "$B"
  chk p08 "done.txt RC=00 (agy b4) — §2 okrec 와 같이 성공 기록 아님 · 실패 기록 (RC=00) 허용" eval 'ok_pass && has "gbthv1_20261220_120000 — 실패 기록 (RC=00" && s2_aligned'
  mk_home; R=$H/work/runs; mkdir -p "$R/gbthv1_20261220_120000/out"; echo "RC=4 WALL_S=46 START=x END=y PREFLIGHT_RC=0 DRIVER_RC=0" > "$R/gbthv1_20261220_120000/done.txt"; echo "sealed_sha256=$VSM" > "$R/gbthv1_20261220_120000/out/progress.txt"; run_block "$B"
  chk p08b "RC=4 · DRIVER_RC=0 · progress sealed_sha256 만 (agy b6) — §2 okrec 와 같이 실패 기록 (RC=4) 허용 (§2 · 확인 블록 같은 잣대)" eval 'ok_pass && has "gbthv1_20261220_120000 — 실패 기록 (RC=4" && s2_aligned'
  mk_home; R=$H/work/runs; rm "$R/gbthv1_20261218_091154/done.txt"; run_block "$B"
  chk n21 "무효 런 폴더에 done.txt 없음 (agy b3 — §2 · 실행기는 '끝나지 않은 폴더' 로 멈춤) — 걸림" eval 'ok_stop && has "gbthv1_20261218_091154 — done.txt 가 없거나 비었다"'
  # ── GT-B (GS S10 · Codex P1-3 · agy P2-4 · P3-3): 못 읽음 ≠ 없음 · 셸 glob 설정 · 무효 런 폴더 · out 링크 · 끊긴 옆 .sha256
  mk_home; R=$H/work/runs; mv "$R/gbthv1_20261218_091154" "$CUR/vreal"; ln -s "$CUR/vreal" "$R/gbthv1_20261218_091154"; run_block "$B"
  chk n22 "무효 런 폴더가 링크 (agy b1 — 봉인 바이트는 같음) — 걸림" eval 'ok_stop && has "폴더 · out · 봉인이 링크"'
  mk_home; R=$H/work/runs; mv "$R/gbthv1_20261218_091154/out" "$CUR/vout"; ln -s "$CUR/vout" "$R/gbthv1_20261218_091154/out"; run_block "$B"
  chk n22b "무효 런 out 이 링크 (agy b2) — 걸림" eval 'ok_stop && has "폴더 · out · 봉인이 링크"'
  pchk n23 "다른 폴더 out 권한 000 (봉인 숨김 — Codex P1-3 · agy b11) — 걸림 '못 읽는다' (옛 꼴은 봉인 없음으로 ✅)" 'mkdir -p "$R/gbthv1_20261220_120000/out"; echo "{}" > "$R/gbthv1_20261220_120000/out/v1_uma_energies.json"; echo "RC=2 WALL_S=5" > "$R/gbthv1_20261220_120000/done.txt"; o_lock "$R/gbthv1_20261220_120000/out" 000' \
    'ok_stop && has "gbthv1_20261220_120000 — 못 읽는다"'
  pchk n23b "다른 폴더 통째로 권한 000 — 걸림 '못 읽는다'" 'mkdir -p "$R/gbthv1_20261220_120000/out"; echo "{}" > "$R/gbthv1_20261220_120000/out/v1_uma_energies.json"; o_lock "$R/gbthv1_20261220_120000" 000' 'ok_stop && has "gbthv1_20261220_120000 — 못 읽는다"'
  pchk n23c "~/work/runs 를 못 읽음 (찾기만 · 0311 — 목록이 안 보여 θ 폴더를 못 센다) — 걸림" 'o_lock "$R" 0311' 'ok_stop && has "~/work/runs 를 못 읽는다"'
  pchk n23d "다른 폴더 done.txt 권한 000 (RC=0 일 수 있다) — 걸림 '못 읽는다'" 'mkdir -p "$R/gbthv1_20261220_120000/out"; echo "RC=0 WALL_S=1" > "$R/gbthv1_20261220_120000/done.txt"; o_lock "$R/gbthv1_20261220_120000/done.txt" 000' 'ok_stop && has "gbthv1_20261220_120000 — 못 읽는다"'
  pchk n23f "다른 폴더 progress.txt 권한 000 ('봉인 끝' 일 수 있다 · done RC=2) — 걸림 '못 읽는다'" 'mkdir -p "$R/gbthv1_20261220_120000/out"; echo "RC=2 WALL_S=1" > "$R/gbthv1_20261220_120000/done.txt"; printf "sealed_sha256=%064d\\nverdict=봉인 끝\\n" 6 > "$R/gbthv1_20261220_120000/out/progress.txt"; o_lock "$R/gbthv1_20261220_120000/out/progress.txt" 000' 'ok_stop && has "gbthv1_20261220_120000 — 못 읽는다"'
  mk_home; R=$H/work/runs; ln -s "$CUR/nowhere_dir" "$R/gbthv1_20261220_120000"; run_block "$B"; chk n23e "깨진 링크 θ 폴더 (옛 꼴은 gbthv1_*/ 가 안 잡아 건너뜀) — 걸림 '못 읽는다'" eval 'ok_stop && has "gbthv1_20261220_120000 — 못 읽는다"'
  mk_home; R=$H/work/runs; mkdir -p "$R/gbthv1_20261220_120000/out"; echo "RC=2 WALL_S=5" > "$R/gbthv1_20261220_120000/done.txt"; ln -s "$CUR/nowhere.sha256" "$R/gbthv1_20261220_120000/out/v1_uma_energies.json.sha256"; run_block "$B"
  chk n24 "끊긴 옆 .sha256 링크 (agy P3-3 · Codex rc2_dangling_sidecar) — 성공 기록으로 걸림" eval 'ok_stop && has "gbthv1_20261220_120000 — 성공 기록"'
  mk_home; R=$H/work/runs; mkdir -p "$R/gbthv1_20261220_120000/out"; echo '{}' > "$R/gbthv1_20261220_120000/out/v1_uma_energies.json"; echo "RC=0 WALL_S=1" > "$R/gbthv1_20261220_120000/done.txt"; run_block 'set -f'$'\n'"$B"
  chk n25 "붙이는 셸이 set -f (agy d1 — 옛 꼴은 glob 이 안 퍼져 봉인 폴더를 못 보고 ✅) — 걸림 '봉인이 있다'" eval 'ok_stop && has "gbthv1_20261220_120000 — 봉인이 있다"'
  mk_home; rm -rf "$H/work/runs/gbthv1_20261218_090711"; run_block 'shopt -s failglob'$'\n'"$B"; chk n25b "붙이는 셸이 failglob · 무효 런 말고 폴더 없음 (agy d3 — 옛 꼴은 중간에 끊김) — 확인 끝" eval 'ok_pass && has "무효 런 말고는 없음"'
  mk_home; run_block 'set -eo pipefail'$'\n'"$B"; chk n25c "붙이는 셸이 set -eo pipefail (agy d2 · Codex caller_errexit_pipefail — 옛 꼴은 pgrep 종료 1 에서 끊김) — 확인 끝" eval 'ok_pass && has "✓ 우리 QE · MPI 프로세스 0 (GPU 표본 뒤 다시)"'
  mk_home; R=$H/work/runs; mkdir -p "$R/gbthv1_20261220_120000/out"; echo '{}' > "$R/gbthv1_20261220_120000/out/v1_uma_energies.json"; echo "RC=0 WALL_S=1" > "$R/gbthv1_20261220_120000/done.txt"; run_block 'GLOBIGNORE="$HOME/work/runs/gbthv1_20261220_120000"'$'\n'"$B"
  chk n25d "붙이는 셸의 GLOBIGNORE 가 봉인 폴더를 숨김 (Codex P1-3 · bash 의 GLOBIGNORE 는 * 가 / 를 못 넘어 정확한 경로로) — 걸림 '봉인이 있다'" eval 'ok_stop && has "gbthv1_20261220_120000 — 봉인이 있다"'
  mk_home; run_block 'shopt -s nullglob dotglob nocaseglob'$'\n'"$B"; chk p09 "붙이는 셸이 nullglob · dotglob · nocaseglob — 결과 그대로 (양성)" eval 'ok_pass && has "실패 기록 (RC=2"'
  # ── GT-B (GS S12 · Codex P2-1 · agy P2-5): GPU 칸 — nvidia-smi 종료 0 · 한 줄 '정수, 정수' (1–6 자리) · 메모리 ≤ 8000 이고 사용률 ≤ 100 만 ✓
  mk_home; printf 'RC1:3889, 13\n' > "$CUR/fake/smi"; run_block "$B"; chk n26 "nvidia-smi 종료 1 + 정상 꼴 출력 (agy c4 — 옛 꼴은 | head 가 종료 코드를 가려 ✓) — ⚠ 3" eval 'ok_pass && has "GPU ⚠ 3" && has "(종료 1)" && ! has " % ✓"'
  mk_home; printf '3889, 13\\n22000, 99\n' > "$CUR/fake/smi"; run_block "$B"; chk n26b "GPU 둘 (agy c3 — 옛 꼴은 head -n 1 이 둘째 장을 버려 ✓) — ⚠ 3" eval 'ok_pass && has "GPU ⚠ 3" && ! has " % ✓"'
  mk_home; printf '3889, 1\\00003\n' > "$CUR/fake/smi"; run_block "$B"; chk n26c "출력에 NUL (agy c5 — 명령 치환이 NUL 을 버려 '3889, 13' 으로 ✓ · %b 의 \\0 뒤 세 자리 000 = NUL) — ⚠ 3" eval 'ok_pass && has "GPU ⚠ 3" && ! has " % ✓"'
  mk_home; printf '3889, 101\n' > "$CUR/fake/smi"; run_block "$B"; chk n26d "사용률 101 % (agy c1 · Codex display_101 — 실행기는 멈춤) — ⚠ 3" eval 'ok_pass && has "GPU ⚠ 3" && ! has " % ✓"'
  mk_home; printf '3889, 9999999\n' > "$CUR/fake/smi"; run_block "$B"; chk n26e "사용률 7 자리 (agy c2 — 실행기 int6 는 멈춤) — ⚠ 3" eval 'ok_pass && has "GPU ⚠ 3"'
  mk_home; printf '0003889, 13\n' > "$CUR/fake/smi"; run_block "$B"; chk n26f "메모리 7 자리 (앞 0 — 값은 문턱 안 · 실행기 int6 는 꼴 다름으로 멈춤) — ⚠ 3" eval 'ok_pass && has "GPU ⚠ 3" && ! has " % ✓"'
  mk_home; echo 2 > "$CUR/fake/tmux_cfs_rc"; run_block "$B"; chk n27 "tmux 가 'can't find session' 문구에 종료 2 (문구만 '없음' 꼴 — 종료 1 일 때만 없음으로) — 걸림 '조회 실패'" eval 'ok_stop && has "tmux li2s_s05 조회 실패 (종료 2"'
  mk_home; rm -rf "$H/work/runs/gbthv1_20261218_091154" "$H/work/runs/gbthv1_20261218_090711"; run_block 'shopt -s failglob'$'\n'"$B"; chk n28 "붙이는 셸이 failglob · gbthv1 폴더 하나도 없음 (무효 런 폴더도 없음 — 옛 판 · 첫머리를 빼면 ④ 에서 끊겨 판정 줄이 없다) — 걸림 (판정 줄까지)" eval 'ok_stop && has "봉인이 없거나" && has "== ⑤ 판정"'
  mk_home; printf '8000, 100\n' > "$CUR/fake/smi"; run_block "$B"; chk p10 "경계 8000 MiB · 100 % — ✓ (⚠ 없음)" eval 'ok_pass && ! has "⚠" && has "8000 MiB · 100 % ✓"'
}

if [ "$MODE" = --mutate ]; then
  PASS=0; TOT=0; FAILS=(); QUIET=1 cases "$BLOCK0"
  if [ "$TOT" = 0 ] || [ "${#FAILS[@]}" -gt 0 ]; then echo "⛔ 기준선 (변이 없는 블록) 이 다 통과하지 않는다 ($PASS/$TOT · 실패 [${FAILS[*]}]) — 변이를 세지 않는다 (GS P2-6)"; exit 2; fi
  echo "  기준선 $PASS/$TOT 통과 — 변이 시작"
  MT=(); MO=(); MN=(); mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); }
  mut "잠깐 멈춤 검사 끔" 'if [ "$P" = PAUSED ] && reg PAUSED.txt; then' 'if true; then'
  mut "표지 파일 링크 허용" 'reg() { [ -s "$L5/$1" ] && [ ! -L "$L5/$1" ]; }' 'reg() { [ -s "$L5/$1" ]; }'
  mut "표지 파일 안 봄" 'reg() { [ -s "$L5/$1" ] && [ ! -L "$L5/$1" ]; }' 'reg() { true; }'
  mut "상태 PHASE 안 봄 (잠깐 멈춤)" 'if [ "$P" = PAUSED ] && reg PAUSED.txt; then' 'if reg PAUSED.txt; then'
  mut "끝 표지 안 봄" 'elif [ "$P" = END ] && reg END.txt; then' 'elif [ "$P" = END ]; then'
  mut "멈춤 표지 안 봄" 'elif [ "$P" = STOP ] && reg STOPPED.txt; then' 'elif [ "$P" = STOP ]; then'
  mut "끝이면 다음 할 일 안 바꿈" 'nx="V1 끝난 뒤 S0-5 는 다시 시작하지 말고 회수 블록"' 'nx="V1 끝난 뒤 S0-5 시작 블록을 다시"'
  mut "tmux li2s_s05 안 봄" '  tq li2s_s05' '  :'
  mut "tmux 이름 정확 대조 끔 (= 빠짐 — 앞자리 맞춤)" 'has-session -t "=$1"' 'has-session -t "$1"'
  mut "pw.x 빠짐" "'pw\\.x|neb\\.x|" "'neb\\.x|"
  mut "MPI 런처 빠짐 (mpiexec · orterun · prterun · 꼬리 꼴 — 옛 꼴)" "|mpirun|mpiexec|orterun|prterun|mpirun\\..+|mpiexec\\..+'" "|mpirun'"
  mut "pgrep 조회 실패를 0 으로 (옛 | wc -l 꼴)" '*) no "QE · MPI 프로세스 조회 실패 (pgrep 종료 $rc' '*) echo "  ✓ 우리 QE · MPI 프로세스 0 · pgrep 종료 $rc'
  mut "pgrep 종료 1 만 '없음' 이 아님 (0 도 없음으로)" 'case $rc in 0) no "우리 QE' 'case $rc in 0) echo "우리 QE'
  mut "계정 번호 못 읽어도 조회 (id -u 실패를 안 알림)" '[ -n "$U" ] || { no "QE · MPI 프로세스를 못 셌다 (계정 번호 id -u 조회 실패 · $1)"; return; }; ' ''
  mut "표본 뒤 다시 조회 끔" '  qp "GPU 표본 뒤 다시"' '  :'
  mut "tmux 조회 실패를 세션 없음으로 (옛 2>/dev/null 꼴)" 'elif [ "$rc" = 1 ] && grep -qE "can'"'"'t find session' 'elif true || grep -qE "can'"'"'t find session'
  mut "tmux 종료 1 아니어도 문구만 보고 없음으로" 'elif [ "$rc" = 1 ] && grep -qE' 'elif grep -qE'
  mut "tmux 서버 없음 꼴을 조회 실패로 (3.4 문구 빠짐)" '|error connecting to .*\((No such file or directory|Connection refused)\)' ''
  mut "QE 첫 조회 끔" '; qp "첫 조회"' ''
  mut "봉인 링크 허용" '[ -f "$F" ] && [ ! -L "$F" ] && ' '[ -f "$F" ] && '
  mut "봉인 지문 안 봄" ' && [ "$(sha256sum < "$F" | cut -c1-64)" = "$VS" ]' ''
  mut "무효 런 폴더 링크 허용 (GS S10)" 'if [ ! -L "$RUNS/$VID" ] && ' 'if '
  mut "무효 런 out 링크 허용 (GS S10)" '[ ! -L "$RUNS/$VID/out" ] && [ -f "$F" ]' '[ -f "$F" ]'
  mut "무효 런 done.txt 안 봄 (§2 와 어긋남)" '  [ -s "$RUNS/$VID/done.txt" ] || no' '  true || no'
  mut "다른 봉인 폴더 허용" 'if [ -e "$s" ] || [ -L "$s" ]; then no' 'if false; then no'
  mut "끊긴 링크 봉인 놓침" 'if [ -e "$s" ] || [ -L "$s" ]; then no' 'if [ -e "$s" ]; then no'
  mut "성공 기록 잣대 끔" '    elif okrec "$d"; then no' '    elif false; then no'
  mut "done RC=0 안 봄" "okrec() { grep -aqE '^RC=0([^0-9]|\$)' \"\$1/done.txt\" 2>/dev/null || " 'okrec() { '
  mut "done RC=0 을 첫 줄만 (옛 꼴 · agy b5)" "okrec() { grep -aqE '^RC=0([^0-9]|\$)' \"\$1/done.txt\"" "okrec() { sed -n 1p \"\$1/done.txt\" | grep -aqE '^RC=0([^0-9]|\$)'"
  mut "옆 sha 안 봄" ' || [ -e "$1/out/v1_uma_energies.json.sha256" ] || [ -L "$1/out/v1_uma_energies.json.sha256" ]' ''
  mut "끊긴 옆 sha 링크 놓침" ' || [ -L "$1/out/v1_uma_energies.json.sha256" ]' ''
  mut "봉인 끝 안 봄" " || grep -aq '^verdict=봉인 끝' \"\$1/out/progress.txt\" 2>/dev/null; }" '; }'
  mut "done 없음 허용" 'elif [ ! -s "$d/done.txt" ] || [ -z "$rc" ]; then no' 'elif false; then no'
  mut "꼴 다른 done 허용" ' || [ -z "$rc" ]; then no' '; then no'
  mut "못 읽는 폴더 허용 (GS S10 — 못 읽음 = 없음)" '    seen "$d" || { no' '    true || { no'
  mut "폴더 읽기 권한 안 봄" 'seen() { [ -d "$1" ] && [ -r "$1" ] && [ -x "$1" ] && ' 'seen() { [ -d "$1" ] && '
  mut "out 읽기 · 찾기 권한 안 봄" '{ [ -d "$1/out" ] && [ -r "$1/out" ] && [ -x "$1/out" ]; }' '{ [ -d "$1/out" ]; }'
  mut "done.txt 읽기 권한 안 봄" ' && { [ ! -e "$1/done.txt" ] || [ -r "$1/done.txt" ]; }' ''
  mut "progress.txt 읽기 권한 안 봄" ' && { [ ! -e "$1/out/progress.txt" ] || [ -r "$1/out/progress.txt" ]; }' ''
  mut "~/work/runs 읽기 권한 안 봄" '{ [ -d "$RUNS" ] && [ -r "$RUNS" ] && [ -x "$RUNS" ]; } || no' 'true || no'
  mut "깨진 링크 폴더 건너뜀 (옛 gbthv1_*/ 꼴)" '{ [ -d "$d" ] || [ -L "$d" ]; } || continue' '[ -d "$d" ] || continue'
  mut "셸 set -f 그대로 (GS S10)" 'set +euf +o pipefail;' 'set +eu +o pipefail;'
  mut "셸 set -e 그대로" 'set +euf +o pipefail;' 'set +uf +o pipefail;'
  mut "셸 failglob 그대로" 'shopt -u nullglob failglob nocaseglob;' 'shopt -u nullglob nocaseglob;'
  mut "셸 GLOBIGNORE 그대로" ' unset GLOBIGNORE;' ''
  mut "tmux gbthv1 안 봄" '  tq gbthv1' '  :'
  mut "GPU 문턱 안 봄 (메모리)" '[ "${g%%,*}" -le 8000 ]' 'true'
  mut "사용률을 다시 문턱 30 으로 셈 (12-21 결정 전 꼴)" '[ "${g##*, }" -le 100 ]; then' '[ "${g##*, }" -le 30 ]; then'
  mut "사용률 0–100 범위 안 봄 (GS S12)" ' && [ "${g##*, }" -le 100 ]; then' '; then'
  mut "GPU 줄 꼴 안 봄" '[[ $g =~ ^[0-9]{1,6},\ [0-9]{1,6}$ ]] && ' ''
  mut "GPU 줄 자릿수 한도 끔 (7 자리 통과)" '[[ $g =~ ^[0-9]{1,6},\ [0-9]{1,6}$ ]]' '[[ $g =~ ^[0-9]+,\ [0-9]+$ ]]'
  mut "nvidia-smi 종료 코드 안 봄 (GS S12)" 'if [ "$grc" = 0 ] && [[ $g' 'if [[ $g'
  mut "GPU 첫 줄만 (옛 head -n 1 꼴 · 여러 GPU)" "g=\${g%\$'\\n'}" "g=\${g%%\$'\\n'*}"
  mut "NUL 을 버림 (옛 명령 치환 꼴)" " | tr '\\0' '\\001')" ")"
  mut "걸림을 판정이 안 셈" 'if [ "$bad" != 0 ]; then' 'if false; then'
  # 같은 뜻 변이 (빼 둠): 블록 첫머리 IFS=$' \t\n' 를 지워도 결과가 같다 (n15) · set +o pipefail 을 빼도 같다 — set +e 뒤엔 pipefail 이 끊지 않는다 (n25c) · 방어로 둔 줄.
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
