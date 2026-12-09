#!/usr/bin/env bash
# =============================================================================
# test_k1g8_block.sh — K1 G8 DFT 탐침 '고친 판' 블록 (kgy · 2026-12-09 서브) 의 가짜 HOME 시험
#
#   bash tools/space/test_k1g8_block.sh             # 구조 검사 + 양성 + 음성 → 'k1g8 블록 시험 N/N'
#   bash tools/space/test_k1g8_block.sh --mutate    # 블록을 일부러 깨서 (검사 한 줄씩 끔) 시험이 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 …  임시 폴더를 남긴다 · ONLY="c05 c14" … 그 경우만 · VERBOSE=1 … 실패한 경우의 출력 끝을 찍는다
#
# 블록 원문은 kb/projects/space_k1_alpha_T_tools_2026_12_01.md 의 '## kgy G8 DFT 탐침 블록 — 고친 판' 절의 첫 ```bash 울타리에서
# 그대로 읽는다 (복사본을 두지 않는다). 시험에서 바꾸는 것은 둘뿐이다 — P · Cl 유사포텐셜의 기준 해시 (그 UPF 가 저장소에 없다 →
# 가짜 파일의 해시로 바꾼다). li · s 는 저장소의 진짜 파일 (db/inputs/li2s_neb_cellconv_2026_10_09/pseudo) 과 진짜 기준 해시 그대로 본다.
#
# 가짜: HOME · nvidia-smi · ldd · pw.x · mpirun · scp (gabia 대신 폴더) · sleep (3 초 상한)
# 진짜: bash · coreutils · git (이 저장소의 봉인 커밋 2b87799e 를 shared clone · sparse — tools · runs/static_ab) ·
#       tmux (경우마다 전용 서버 — TMUX_TMPDIR) · 봉인 판 실행기 · 감시 스크립트 (clone 안의 것 그대로)
#
# ⛔ 이 시험이 못 하는 것
#   · 진짜 QE · GPU · kgy 파일 시스템 · gabia 접속 — 블록의 셸 문법 · 갈림길 · 멈춤 위치 · 남기는 파일만 본다.
#   · 사용자 셸 (alias · rc · 다른 coreutils 판의 cp -n 경고 문구) 은 흉내 내지 않는다.
#   · 터미널에 붙여넣을 때의 줄 나눔 (붙여넣기 버퍼 · PS2) 은 못 본다 — 블록을 bash -c 로 먹인다.
#   · 실행기 · 감시 스크립트 자체의 시험이 아니다 (그쪽은 각자 --selftest).
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/space_k1_alpha_T_tools_2026_12_01.md
HEADING='## kgy G8 DFT 탐침 블록 — 고친 판'
SEALED=2b87799e05f312e31b0a8b150bf2de1057e4a8a5
PPSRC=$REPO/db/inputs/li2s_neb_cellconv_2026_10_09/pseudo
REAL_LI=02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5
REAL_P=2d112dfec2e2d9b75a971574d9116aa92249988177791659bbcd2ba15f23c20c
REAL_S=84ad731864187f416f714e961c3ad2f04dcbf811618e724d277885c18cb470df
REAL_CL=5b1ebdea1e5ba743fba0100806206287e1f7f00460c7e6f19791446beaee0655
MODE=${1:-test}

BLOCK0=$(awk -v h="$HEADING" 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 찾았다: $DOC '$HEADING'"; exit 2; }

T=$(mktemp -d "${TMPDIR:-/tmp}/k1g8.XXXXXX")
cleanup() {
  local s
  for s in "$T"/c*/tmux; do [ -d "$s" ] && TMUX_TMPDIR=$s tmux kill-server >/dev/null 2>&1; done
  if [ "${KEEP:-0}" = 1 ]; then echo "  (임시 폴더 남김: $T)"; else rm -rf "$T"; fi
}
trap cleanup EXIT

# ── 가짜 P · Cl 내용 → 시험용 블록 (기준 해시 둘만 바꿈 · 각각 두 번 나와야 한다) ─────────────
printf 'fake P UPF for test_k1g8_block\n'  > "$T/fakeP";  FAKE_P=$(sha256sum < "$T/fakeP"  | cut -c1-64)
printf 'fake Cl UPF for test_k1g8_block\n' > "$T/fakeCl"; FAKE_CL=$(sha256sum < "$T/fakeCl" | cut -c1-64)
NP_=$(grep -o "$REAL_P" <<< "$BLOCK0" | wc -l); NC_=$(grep -o "$REAL_CL" <<< "$BLOCK0" | wc -l)
BLOCK=${BLOCK0//$REAL_P/$FAKE_P}; BLOCK=${BLOCK//$REAL_CL/$FAKE_CL}

ok=0; bad=0; FAILED=""
chk() {  # chk <이름> <명령…>
  local name=$1; shift
  if "$@"; then ok=$((ok+1)); else bad=$((bad+1)); FAILED="$FAILED|$name"; echo "  ✗ $name"
    if [ -n "${VERBOSE:-}" ] && [ -n "${CUR:-}" ] && [ -f "$CUR/out.txt" ]; then tail -12 "$CUR/out.txt" | sed 's/^/      │ /'; fi
  fi
}

# ── 봉인 판 clone 셋 (sealed · other = 다른 커밋 · dirty = 감시 스크립트에 한 줄 덧붙임) ───────
mkclone() {  # mkclone <폴더> <커밋>
  git clone -q --shared --no-checkout "$REPO" "$1" && git -C "$1" sparse-checkout set --cone tools runs/static_ab \
    && git -C "$1" -c advice.detachedHead=false checkout -q --detach "$2"
}
mkclone "$T/wt_sealed" "$SEALED" || { echo "⛔ 봉인 커밋 clone 실패"; exit 2; }
OTHER=$(git -C "$REPO" rev-parse HEAD); [ "$OTHER" != "$SEALED" ] || OTHER=$(git -C "$REPO" rev-parse HEAD~1)
mkclone "$T/wt_other" "$OTHER" || { echo "⛔ 다른 커밋 clone 실패"; exit 2; }
# 더럽힌 파일은 지문 넷 밖 (tools/convention_check.py) — 지문 검사가 아니라 status 검사가 잡는지 본다
mkclone "$T/wt_dirty" "$SEALED" && echo "# dirty" >> "$T/wt_dirty/tools/convention_check.py"

DOT_li=li_pbe_v1.4.uspp.F.UPF;  US_li=li_pbe_v1_4_uspp_F.UPF
DOT_P=P.pbe-n-rrkjus_psl.1.0.0.UPF; US_P=P_pbe-n-rrkjus_psl_1_0_0.UPF
DOT_s=s_pbe_v1.4.uspp.F.UPF;    US_s=s_pbe_v1_4_uspp_F.UPF
DOT_cl=cl_pbe_v1.4.uspp.F.UPF;  US_cl=cl_pbe_v1_4_uspp_F.UPF
good_hash() { case "$1" in li) echo "$REAL_LI";; s) echo "$REAL_S";; P) echo "$FAKE_P";; cl) echo "$FAKE_CL";; esac; }
hash_of() { [ -f "$1" ] && sha256sum < "$1" | cut -c1-64; }

# mk_case <번호> — 가짜 HOME (입력 10 점 · 실행기가 찾는 GPU pw.x · ldd · MPI · nvidia-smi · scp · sleep)
mk_case() {
  CUR=$T/$1; local H=$CUR/home C=$T/$1
  local R=$H/work/runs/k1_alpha_kgy_2026_12_07; local D=$R/g8_dft
  mkdir -p "$C/bin" "$C/mock" "$C/gabia" "$C/tmux" "$R/logs" "$H/work/pseudo_wadu" "$H/work/pseudo_b2o3s9" \
           "$H/apps/qe-7.4.1-gpu/bin" "$H/apps/openmpi-4.1.6/bin" "$H/apps/openmpi-4.1.6/lib"
  chmod 700 "$C/tmux"
  ln -s "$T/wt_sealed" "$H/work/k1_wt"
  local tk st n
  for tk in 253p15 333p15; do for st in 0 5000 10000 15000 20000; do
    n=k1g8_${tk}_s${st}; mkdir -p "$D/$n"
    sed -e "s|^\( *pseudo_dir *= *\)'[^']*'|\1'$H/work/pseudo'|" -e "s|^\( *prefix *= *\)'[^']*'|\1'$n'|" \
        "$T/wt_sealed/runs/static_ab/a/scf.in" > "$D/$n/scf.in"
    echo '{"T_K": 0, "test": true}' > "$D/$n/frame.json"
  done; done
  echo 3995 > "$C/mock/gpu_used"; echo 20000 > "$C/mock/gpu_free"; : > "$C/mock/scp_calls"
  cat > "$C/bin/nvidia-smi" <<EOF
#!/bin/bash
case "\$*" in
  *query-compute-apps*) exit 0 ;;
  *memory.used,memory.total*) echo "\$(cat $C/mock/gpu_used), 24576" ;;
  *memory.free*) cat $C/mock/gpu_free ;;
  *) echo "| fake nvidia-smi"; echo "| Processes:"; echo "|  (none)" ;;
esac
EOF
  cat > "$C/bin/ldd" <<EOF
#!/bin/bash
case "\$1" in
  */qe-7.4.1-gpu/bin/pw.x)
    printf '\tlibmpi.so.40 => %s (0x00007f0000001000)\n' "$H/apps/openmpi-4.1.6/lib/libmpi.so.40"
    printf '\tlibnvomp.so => %s (0x00007f0000002000)\n' "$H/apps/nvhpc/compilers/lib/libnvomp.so"
    printf '\tlibgomp.so.1 => /lib/x86_64-linux-gnu/libgomp.so.1 (0x00007f0000003000)\n' ;;
  *) exec /usr/bin/ldd "\$@" ;;
esac
EOF
  : > "$H/apps/openmpi-4.1.6/lib/libmpi.so.40"
  cat > "$H/apps/openmpi-4.1.6/bin/mpirun" <<'EOF'
#!/bin/bash
while [ $# -gt 0 ]; do case "$1" in --oversubscribe) shift ;; -np) shift 2 ;; *) break ;; esac; done
exec "$@"
EOF
  cat > "$H/apps/qe-7.4.1-gpu/bin/pw.x" <<'EOF'
#!/bin/bash
# 가짜 pw.x — scf.in 의 pseudo_dir · ATOMIC_SPECIES 파일이 있어야 '수렴' 을 찍는다 (QE 가 없는 파일에서 죽는 것을 흉내)
in=""; while [ $# -gt 0 ]; do case "$1" in -in|-inp|-i) in=$2; shift 2 ;; *) shift ;; esac; done
pd=$(grep -a -m1 pseudo_dir "$in" | sed "s/.*=\s*'\([^']*\)'.*/\1/")
for f in $(awk '/^ATOMIC_SPECIES/{c=1;next} /^(CELL_PARAMETERS|ATOMIC_POSITIONS|K_POINTS)/{c=0} c&&NF==3{print $3}' "$in"); do
  [ -f "$pd/$f" ] || { echo "     Error in routine readpp (1): file $pd/$f not found"; exit 1; }
done
echo "     Program PWSCF v.7.4.1 (fake) starts"; sleep 1
echo "     iteration #  1"
echo "     convergence has been achieved in  12 iterations"
echo "     Forces acting on atoms (cartesian axes, Ry/au):"
echo "     total   stress  (Ry/bohr**3)                   (kbar)     P=        1.23"
echo "JOB DONE."
EOF
  cat > "$C/bin/scp" <<EOF
#!/bin/bash
# 가짜 scp — gabia:/data/work/pseudo/<이름> → $C/gabia/<이름>
src=\${@: -2:1}; dst=\${@: -1}; echo "\$src" >> $C/mock/scp_calls
f=$C/gabia/\${src##*/}; [ -f "\$f" ] || { echo "scp: \${src#*:}: No such file or directory" >&2; exit 1; }
cp "\$f" "\$dst"
EOF
  cat > "$C/bin/sleep" <<'EOF'
#!/bin/bash
n=${1%%.*}; case "$n" in ''|*[!0-9]*) n=1 ;; esac; [ "$n" -gt 3 ] && n=3; exec /usr/bin/sleep "$n"
EOF
  chmod +x "$C/bin/"* "$H/apps/openmpi-4.1.6/bin/mpirun" "$H/apps/qe-7.4.1-gpu/bin/pw.x"
}
# put <where: wadu|b2o3s9|gabia|pd> <li|P|s|cl> <good|bad>
put() {
  local H=$CUR/home dst name
  case "$1" in
    wadu) dst=$H/work/pseudo_wadu; eval "name=\$DOT_$2" ;;
    b2o3s9) dst=$H/work/pseudo_b2o3s9; eval "name=\$DOT_$2" ;;
    gabia) dst=$CUR/gabia; eval "name=\$DOT_$2" ;;
    pd) dst=$H/work/pseudo; mkdir -p "$dst"; eval "name=\$US_$2" ;;
  esac
  if [ "$3" = good ]; then
    case "$2" in li) cp "$PPSRC/$DOT_li" "$dst/$name" ;; s) cp "$PPSRC/$DOT_s" "$dst/$name" ;;
                 P) cp "$T/fakeP" "$dst/$name" ;; cl) cp "$T/fakeCl" "$dst/$name" ;; esac
  else printf 'corrupted %s (test)\n' "$2" > "$dst/$name"; fi
}
ts_() { TMUX_TMPDIR=$CUR/tmux tmux "$@"; }
run_block() {  # run_block [블록 텍스트] → $CUR/out.txt · $CUR/rc
  local b=${1:-$BLOCK}
  ( cd "$CUR/home" && env -i HOME="$CUR/home" USER=kgy LOGNAME=kgy SHELL=/bin/bash TERM=xterm LANG=C.UTF-8 \
      PATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin" TMUX_TMPDIR="$CUR/tmux" /bin/bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
  echo $? > "$CUR/rc"
}
stop_tmux() { ts_ kill-server >/dev/null 2>&1; true; }
wait_k1g8() { local i; for i in $(seq 1 60); do ts_ has-session -t k1g8 2>/dev/null || return 0; /usr/bin/sleep 1; done; return 1; }
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
hasnt() { ! grep -aqF -- "$1" "$CUR/out.txt"; }
last_stage() { [ "$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }
stopped_at() { has "⛔ 멈췄다" && hasnt "✅ 띄움" && last_stage "$1"; }
launched() { has "✅ 띄움" && hasnt "⛔ 멈췄다"; }
no_run() { ! ts_ has-session -t k1g8 2>/dev/null && [ "$(ls "$CUR"/home/work/runs/k1_alpha_kgy_2026_12_07/g8_dft/*/scf.out 2>/dev/null | wc -l)" = 0 ]; }
pd_has_good() { local x f; for x in "$@"; do eval "f=\$US_$x"; [ "$(hash_of "$CUR/home/work/pseudo/$f")" = "$(good_hash "$x")" ] || return 1; done; }
pd_lacks() { local x f; for x in "$@"; do eval "f=\$US_$x"; [ ! -e "$CUR/home/work/pseudo/$f" ] || return 1; done; }
no_part() { [ -z "$(find "$CUR/home/work" -name '.*.part' 2>/dev/null)" ]; }
no_pd() { [ ! -e "$CUR/home/work/pseudo" ]; }
want() { [ -z "${ONLY:-}" ] || [[ " $ONLY " == *" $1 "* ]]; }
D_of() { echo "$CUR/home/work/runs/k1_alpha_kgy_2026_12_07/g8_dft"; }

# ── 경우들 (함수 하나 = 준비 + 실행 + 판정 · 변이 모드가 같은 함수를 부른다) ───────────────────
c01() { mk_case c01; local x; for x in li P s cl; do put wadu $x good; done; run_block "${1:-}"
  chk "c01 양성 (pseudo_wadu 넷) — 띄움" launched
  chk "c01 PD 넷 다 기준 해시" pd_has_good li P s cl
  chk "c01 출처 줄 (~ 로 줄임)" has "✓ $US_li ← ~/work/pseudo_wadu/$DOT_li"
  chk "c01 DRY_RUN 대기 10" has "대기 점 10 (10 이어야)"
  chk "c01 입력 지문 줄" has "입력 지문 "
  chk "c01 scp 안 부름" test ! -s "$CUR/mock/scp_calls"
  chk "c01 사본은 그대로" test "$(hash_of "$CUR/home/work/pseudo_wadu/$DOT_li")" = "$REAL_LI"
  chk "c01 실행기가 10 점 다 돎 (60 초 안)" wait_k1g8
  chk "c01 완료 10 · 실패 0" grep -aq "끝 — 완료 10 · 건너뜀 0 · 실패 0" "$CUR/home/work/runs/k1_alpha_kgy_2026_12_07/logs/g8_dft_probe.log"
  chk "c01 12:09 로그를 안 덮음 (dry2)" test -s "$CUR/home/work/runs/k1_alpha_kgy_2026_12_07/logs/g8_dft_dry2.log"
  stop_tmux; }
c02() { mk_case c02; put wadu li good; put wadu s good; put wadu P bad; put b2o3s9 P good; put b2o3s9 cl good; run_block "${1:-}"
  chk "c02 양성 (섞임 · wadu P 해시 다름 → b2o3s9) — 띄움" launched
  chk "c02 해시 다른 사본 '안 쓴다' 줄" has "⚠ ~/work/pseudo_wadu/$DOT_P 해시가 다르다 — 안 쓴다"
  chk "c02 P 는 b2o3s9 에서" has "✓ $US_P ← ~/work/pseudo_b2o3s9/$DOT_P"
  chk "c02 PD 넷 다 기준 해시" pd_has_good li P s cl
  stop_tmux; }
c03() { mk_case c03; local x; for x in li P s cl; do put gabia $x good; done; run_block "${1:-}"
  chk "c03 양성 (gabia 넷) — 띄움" launched
  chk "c03 gabia 줄 넷" test "$(grep -ac "← gabia" "$CUR/out.txt")" = 4
  chk "c03 PD 넷 다 기준 해시" pd_has_good li P s cl
  chk "c03 .part 안 남음" no_part
  stop_tmux; }
c04() { mk_case c04; local x; for x in li P s cl; do put pd $x good; done; run_block "${1:-}"
  chk "c04 양성 (밑줄 파일이 이미 있음) — 띄움" launched
  chk "c04 '있던 것' 넷" test "$(grep -ac "(있던 것 · 해시 맞음)" "$CUR/out.txt")" = 4
  chk "c04 scp 안 부름" test ! -s "$CUR/mock/scp_calls"
  stop_tmux; }
c05() { mk_case c05; put wadu li good; put wadu s good; run_block "${1:-}"
  chk "c05 음성 (P 사본 없음) — ③ 에서 멈춤" stopped_at "③"
  chk "c05 P 못 구함 줄" has "⛔ $US_P — 해시 맞는 사본을 못 구했다"
  chk "c05 앞선 li 는 기준 해시로 남음 · P · cl 없음" eval 'pd_has_good li && pd_lacks P cl'
  chk "c05 계산 0" no_run
  put b2o3s9 P good; put b2o3s9 cl good; run_block "${1:-}"
  chk "c05 다시 붙임 → 띄움 (li 는 '있던 것')" eval 'launched && has "✓ $US_li (있던 것 · 해시 맞음)"'
  chk "c05 다시 붙임 → PD 넷 다 기준 해시" pd_has_good li P s cl
  stop_tmux; }
c06() { mk_case c06; local x; for x in li P s cl; do put wadu $x good; done; ts_ new -d -s k1_q "/usr/bin/sleep 600"; run_block "${1:-}"
  chk "c06 음성 (k1_q 살아 있음) — ① 에서 멈춤" stopped_at "①"
  chk "c06 k1_q 줄" has "⛔ tmux k1_q 가 살아 있다"
  chk "c06 PD 안 만듦 · 계산 0" eval 'no_pd && no_run'
  stop_tmux; }
c07() { mk_case c07; ts_ new -d -s k1g8 "/usr/bin/sleep 600"; run_block "${1:-}"
  chk "c07 음성 (k1g8 있음) — ① 에서 멈춤" stopped_at "①"
  chk "c07 k1g8 줄" has "⛔ tmux k1g8 가 이미 있다"
  stop_tmux; }
c08() { mk_case c08; echo 9000 > "$CUR/mock/gpu_used"; run_block "${1:-}"
  chk "c08 음성 (GPU 9,000 MiB) — ① 에서 멈춤" stopped_at "①"
  chk "c08 GPU 줄" has "⛔ GPU 메모리가 이미 9000 MiB"
  chk "c08 PD 안 만듦" no_pd; }
c09() { mk_case c09; rm -rf "$(D_of)"; run_block "${1:-}"
  chk "c09 음성 (\$D 없음) — ① 에서 멈춤" stopped_at "①"
  chk "c09 \$D 없음 줄" has "가 없다 — 12-09 블록 ③ 이 만든 입력이 있어야 한다"; }
c10() { mk_case c10; rm -f "$(D_of)/k1g8_333p15_s20000/scf.in"; run_block "${1:-}"
  chk "c10 음성 (scf.in 9) — ① 에서 멈춤" stopped_at "①"
  chk "c10 '입력 9' 줄" has "입력 9 ·"
  chk "c10 PD 안 만듦" no_pd; }
c11() { mk_case c11; echo "JOB DONE" > "$(D_of)/k1g8_253p15_s0/scf.out"; run_block "${1:-}"
  chk "c11 음성 (scf.out 하나 있음) — ① 에서 멈춤" stopped_at "①"
  chk "c11 'scf.out 1' 줄" has "scf.out 1 (0 이어야)"; }
c12() { mk_case c12; touch "$(D_of)/.fc_run_started"; run_block "${1:-}"
  chk "c12 음성 (.fc_run_started) — ① 에서 멈춤" stopped_at "①"
  chk "c12 실행 흔적 줄" has "실행기가 이미 돈 적이 있다"; }
c13() { mk_case c13; rm -f "$(D_of)/k1g8_253p15_s5000/frame.json"; run_block "${1:-}"
  chk "c13 음성 (frame.json 9) — ① 에서 멈춤" stopped_at "①"
  chk "c13 'frame.json 9' 줄" has "frame.json 9 (둘 다 10 이어야)"; }
c14() { mk_case c14; rm "$CUR/home/work/k1_wt"; ln -s "$T/wt_dirty" "$CUR/home/work/k1_wt"; local x; for x in li P s cl; do put wadu $x good; done; run_block "${1:-}"
  chk "c14 음성 (worktree 더러움) — ② 에서 멈춤" stopped_at "②"
  chk "c14 PD 안 만듦" no_pd; }
c15() { mk_case c15; rm "$CUR/home/work/k1_wt"; ln -s "$T/wt_other" "$CUR/home/work/k1_wt"; run_block "${1:-}"
  chk "c15 음성 (커밋 다름) — ② 에서 멈춤" stopped_at "②"
  chk "c15 PD 안 만듦" no_pd; }
c16() { mk_case c16; local f; for f in "$(D_of)"/k1g8_*/scf.in; do sed -i "s|/work/pseudo'|/work/pseudo_x'|" "$f"; done
  local x; for x in li P s cl; do put wadu $x good; done; run_block "${1:-}"
  chk "c16 음성 (pseudo_dir 다름) — ③ 에서 멈춤" stopped_at "③"
  chk "c16 pseudo_dir 줄" has "⛔ scf.in 의 pseudo_dir 가"
  chk "c16 어느 PD 도 안 만듦" eval 'no_pd && [ ! -e "$CUR/home/work/pseudo_x" ]'; }
c17() { mk_case c17; sed -i "s|/work/pseudo'|/work/pseudo_x'|" "$(D_of)/k1g8_333p15_s0/scf.in"; run_block "${1:-}"
  chk "c17 음성 (pseudo_dir 가 점마다 다름) — ③ 에서 멈춤" stopped_at "③"
  chk "c17 pseudo_dir 줄" has "하나가 아니다"; }
c18() { mk_case c18; sed -i "/^ATOMIC_SPECIES/a\\  O  15.9990  O.pbe-n-kjpaw_psl.0.1.UPF" "$(D_of)/k1g8_253p15_s10000/scf.in"
  local x; for x in li P s cl; do put wadu $x good; done; run_block "${1:-}"
  chk "c18 음성 (ATOMIC_SPECIES 에 O 하나 더) — ③ 에서 멈춤" stopped_at "③"
  chk "c18 종 줄" has "⛔ ATOMIC_SPECIES 가 밑줄 넷이 아니다"
  chk "c18 PD 안 만듦" no_pd; }
c19() { mk_case c19; put wadu li bad; run_block "${1:-}"
  chk "c19 음성 (사본 해시 다름 · 다른 데 없음) — ③ 에서 멈춤" stopped_at "③"
  chk "c19 '안 쓴다' + '못 구했다'" eval 'has "⚠ ~/work/pseudo_wadu/$DOT_li 해시가 다르다 — 안 쓴다" && has "⛔ $US_li — 해시 맞는 사본을 못 구했다"'
  chk "c19 PD 에 li 없음 · .part 없음" eval 'pd_lacks li && no_part'
  chk "c19 계산 0" no_run; }
c20() { mk_case c20; put pd li bad; local before; before=$(hash_of "$CUR/home/work/pseudo/$US_li"); local x; for x in li P s cl; do put wadu $x good; done; run_block "${1:-}"
  chk "c20 음성 (밑줄 파일 있는데 해시 다름) — ③ 에서 멈춤" stopped_at "③"
  chk "c20 '덮지 않는다' 줄" has "가 이미 있는데 해시가 다르다 — 덮지 않는다"
  chk "c20 있던 파일 그대로 (해시 불변)" test "$(hash_of "$CUR/home/work/pseudo/$US_li")" = "$before"; }
c21() { mk_case c21; put gabia li bad; run_block "${1:-}"
  chk "c21 음성 (gabia 사본 해시 다름) — ③ 에서 멈춤" stopped_at "③"
  chk "c21 PD 에 li 없음 · .part 없음" eval 'pd_lacks li && no_part'
  chk "c21 scp 한 번 부름" test "$(wc -l < "$CUR/mock/scp_calls")" = 1; }
c22() { mk_case c22; echo 5000 > "$CUR/mock/gpu_free"; local x; for x in li P s cl; do put wadu $x good; done; run_block "${1:-}"
  chk "c22 음성 (띄울 때 VRAM 여유 5,000 < 12,000) — ⑤ 에서 멈춤" stopped_at "⑤"
  chk "c22 '시작하지 않았다' 줄" has "⛔ 실행기가 시작하지 않았다"
  chk "c22 계산 0 (scf.out 0)" test "$(ls "$(D_of)"/*/scf.out 2>/dev/null | wc -l)" = 0
  stop_tmux; }
c23() { mk_case c23; rm -f "$CUR/home/apps/qe-7.4.1-gpu/bin/pw.x"; local x; for x in li P s cl; do put wadu $x good; done; run_block "${1:-}"
  chk "c23 음성 (GPU pw.x 없음) — ④ 에서 멈춤" stopped_at "④"
  chk "c23 실행기 줄" has "GPU 빌드 pw.x 를 못 찾았다"
  chk "c23 계산 0" no_run; }
c24() { mk_case c24; sed -i "s|mixing_beta *= *0.3|mixing_beta  = 0.2|" "$(D_of)/k1g8_333p15_s15000/scf.in"; local x; for x in li P s cl; do put wadu $x good; done; run_block "${1:-}"
  chk "c24 음성 (한 점 설정 다름) — ④ 에서 멈춤" stopped_at "④"
  chk "c24 균일성 줄" has "SCF 설정이 점마다 다르다"
  chk "c24 계산 0" no_run; }
c25() { mk_case c25; mkdir -p "$(D_of)/extra_pt"; cp "$(D_of)/k1g8_253p15_s0/scf.in" "$(D_of)/extra_pt/scf.in"; local x; for x in li P s cl; do put wadu $x good; done; run_block "${1:-}"
  chk "c25 음성 (\$D 에 k1g8 아닌 점 폴더 하나 더 → 실행기 대기 11) — ④ 에서 멈춤" stopped_at "④"
  chk "c25 '대기 점 11' 줄" has "대기 점 11 (10 이어야)"
  chk "c25 계산 0" no_run; }
CASES="c01 c02 c03 c04 c05 c06 c07 c08 c09 c10 c11 c12 c13 c14 c15 c16 c17 c18 c19 c20 c21 c22 c23 c24 c25"

if [ "$MODE" = --mutate ]; then
  # 변이: <대상 경우>|<찾을 글 (그대로)>|<바꿀 글>  — 블록에서 검사 하나를 끈다 → 그 경우가 빨개져야 한다
  # 변이 = (대상 경우 · 찾을 글 (그대로) · 바꿀 글) — 블록에서 검사 하나를 끈다 → 그 경우가 빨개져야 한다
  MT=(); MO=(); MN=()
  mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); }
  mut c20 'if [ -e $t ]; then [ "$(sha256sum < $t | cut -c1-64)" = $3 ] ||' 'if [ -e $t ]; then true ||'
  mut c19 '[ "$(sha256sum < $c | cut -c1-64)" = $3 ] && { s=$c; break; }' '{ s=$c; break; }'
  mut c21 '&& [ "$(sha256sum < $PD/.$1.part | cut -c1-64)" = $3 ] && mv -n' '&& mv -n'
  mut c11 ' && [ "$NO" = 0 ]' ''
  mut c12 '[ ! -e $D/.fc_run_started ] ||' 'true ||'
  mut c10 '[ "$NI" = 10 ] && ' ''
  mut c13 '[ "$NJ" = 10 ] && ' ''
  mut c09 '[ -d $D ] ||' 'true ||'
  mut c16 '[ "$PD" = "$HOME/work/pseudo" ] ||' 'true ||'
  mut c18 '[ "$SP" = "P_pbe-n-rrkjus_psl_1_0_0.UPF cl_pbe_v1_4_uspp_F.UPF li_pbe_v1_4_uspp_F.UPF s_pbe_v1_4_uspp_F.UPF " ] ||' 'true ||'
  mut c08 '[ "$GU" -le 8000 ] 2>/dev/null ||' 'true ||'
  mut c06 '! tmux has-session -t k1_q 2>/dev/null ||' 'true ||'
  mut c07 '! tmux has-session -t k1g8 2>/dev/null ||' 'true ||'
  mut c14 '[ -z "$(git -C $W status --porcelain --untracked-files=no -- tools db runs/static_ab)" ]' 'true'
  mut c15 '[ "$(git -C $W rev-parse HEAD)" = 2b87799e05f312e31b0a8b150bf2de1057e4a8a5 ]' 'true'
  mut c22 '! grep -aq "물러난다\|이미 도는 인스턴스" $R/logs/g8_dft_probe.log ||' 'true ||'
  mut c25 ' && [ "$NW" = 10 ]; }' '; }'
  red=0; tot=0
  for i in "${!MT[@]}"; do
    tgt=${MT[$i]}; old=${MO[$i]}; new=${MN[$i]}
    want "$tgt" || continue
    tot=$((tot+1))
    MB=${BLOCK/"$old"/"$new"}
    if [ "$MB" = "$BLOCK" ]; then echo "  ⚠ 변이 $tot ($tgt) — 찾을 글이 블록에 없다: $old"; continue; fi
    b0=$bad; ok0=$ok; F0=$FAILED
    $tgt "$MB" > "$T/mut_$tot.log" 2>&1
    if [ "$bad" -gt "$b0" ]; then red=$((red+1)); echo "  ✓ 변이 $tot ($tgt) 빨강 — $(printf '%s' "$old" | cut -c1-60)"
    else echo "  ✗ 변이 $tot ($tgt) 초록으로 남음 — $(printf '%s' "$old" | cut -c1-60)"; fi
    bad=$b0; ok=$ok0; FAILED=$F0
  done
  echo "k1g8 블록 변이 $red/$tot 빨강"; [ "$red" = "$tot" ]; exit $?
fi

# ── 구조 검사 ────────────────────────────────────────────────────────────────
CUR=""
chk "구조: 블록 첫 줄 set +H" test "$(head -1 <<< "$BLOCK0")" = "set +H"
chk "구조: bash -n 통과" bash -n <(printf '%s\n' "$BLOCK0")
chk "구조: P · Cl 기준 해시가 블록에 두 번씩 (넷 목록 · 끝 sha256sum -c)" test "$NP_:$NC_" = "2:2"
chk "구조: 블록의 PP 해시 넷 = runs/static_ab/manifest.json (봉인 커밋)" python3 - "$BLOCK0" "$T/wt_sealed/runs/static_ab/manifest.json" <<'EOF'
import json, sys
blk, man = sys.argv[1], json.load(open(sys.argv[2]))["pp_sha256_reference"]["files"]
sys.exit(0 if all(blk.count(f"{d} {h}") == 1 and blk.count(h) == 2 for d, h in man.items()) and len(man) == 4 else 1)
EOF
chk "구조: 블록의 지문 넷 = 봉인 커밋 파일의 sha256" bash -c '
  for p in tools/space/k1_alpha.py tools/doping/run_force_check_scf.sh tools/doping/watch_force_check.sh runs/static_ab/a/scf.in; do
    h=$(git -C "$1" show "$2:$p" | sha256sum | cut -c1-64); grep -qF "$h  $p" <<< "$3" || exit 1; done' _ "$REPO" "$SEALED" "$BLOCK0"
chk "구조: li · s 진짜 파일 = 기준 해시" eval '[ "$(hash_of "$PPSRC/$DOT_li")" = "$REAL_LI" ] && [ "$(hash_of "$PPSRC/$DOT_s")" = "$REAL_S" ]'
chk "구조: 봉인 clone HEAD = 2b87799e · 깨끗함" eval '[ "$(git -C "$T/wt_sealed" rev-parse HEAD)" = "$SEALED" ] && [ -z "$(git -C "$T/wt_sealed" status --porcelain --untracked-files=no)" ]'

for c in $CASES; do want "$c" && "$c"; done
echo "k1g8 블록 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
