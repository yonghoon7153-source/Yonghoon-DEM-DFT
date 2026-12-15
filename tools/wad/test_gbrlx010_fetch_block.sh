#!/usr/bin/env bash
# =============================================================================
# test_gbrlx010_fetch_block.sh — DEM 03 2 단계 gbrlx010 (402147) 회수 블록 가짜 HOME 시험 (2026-12-15)
#
#   bash tools/wad/test_gbrlx010_fetch_block.sh           # 구조 + 양성 4 + 음성 18
#   bash tools/wad/test_gbrlx010_fetch_block.sh --mutate  # 검사 한 줄씩 끄고 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="c01 n05" · VERBOSE=1
#
# 블록 원문은 kb/projects/dem_req03_gbrlx010_fetch_block_2026_12_15.md 의 첫 ```bash 울타리에서 그대로 읽는다.
#
# 가짜: HOME (메인 clone · ~/work/wt_gbsep · 잡 폴더) · bare origin (claude/friendly-meitner-lldvar) · squeue · sacct
# 진짜: bash · coreutils · git · sha256sum · sed · find
# 보는 것: push 된 커밋이 회수 폴더만 더한다 (나머지 트리 그대로) · 뺄 것 (tmp_* · pseudo_local · *.EXIT · exit_stop.lock) ·
#   가림 (HOME · 실제 경로) · 누출 0 (홈 경로 · 계정 · IPv4) · RAW_SHA256SUMS · 잡 폴더 · ~/work/wt_gbsep · 메인 작업 폴더가 안 바뀐다 ·
#   임시 worktree 는 push 뒤 지워진다 · 멈춰야 할 때 (단계 표지 '== ①' … 로) 그 단계에서 멈추고 origin 이 그대로다.
#
# ⛔ 못 하는 것: 진짜 ibb SSH · 인증 · 진짜 Slurm squeue/sacct · 진짜 QE 출력 (끝-끝은 test_gbrlx010_rerun_e2e.sh) ·
#   ibb 의 git 판 차이 (--no-checkout · worktree remove 가 없는 아주 옛 git) 는 모른다.
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/dem_req03_gbrlx010_fetch_block_2026_12_15.md
INP=db/inputs/dem_req03_gb_relax_2026_12_08/010_0.25
DST=db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147
BR=claude/friendly-meitner-lldvar
TUSER=ibbtestuser
MODE=${1:-test}

BLOCK0=$(awk '/^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 찾았다: $DOC"; exit 2; }
BLOCK=$BLOCK0

T=$(mktemp -d "${TMPDIR:-/tmp}/gbrlx010fetch.XXXXXX")
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || { chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"; }' EXIT

# 가짜 origin — 실제 010_0.25 입력 + 회수와 상관없는 파일 둘 (커밋이 트리를 지우지 않는지 본다)
mkorigin() {
  local S=$T/src; rm -rf "$S"; mkdir -p "$S/$(dirname "$INP")" "$S/litdb/figures/x" "$S/kb"
  cp -r "$REPO/$INP" "$S/$INP"
  echo "keep me" > "$S/kb/README_fake.md"; printf 'PNG\0fake' > "$S/litdb/figures/x/fig.png"
  git -C "$S" init -q -b "$BR" && git -C "$S" -c user.name=t -c user.email=t@t add -A \
    && git -C "$S" -c user.name=t -c user.email=t@t commit -q -m "fake base"
  git clone -q --bare "$S" "$T/origin.git"
}
mkorigin || { echo "⛔ 가짜 origin 생성 실패"; exit 2; }
BASE_SHA=$(git --git-dir="$T/origin.git" rev-parse "refs/heads/$BR")

ok=0; bad=0; FAILED=""
want() { [ -z "${ONLY:-}" ] || grep -qw -- "$1" <<< "$ONLY"; }
chk() {
  local n=$1; shift
  if "$@"; then ok=$((ok+1)); else
    bad=$((bad+1)); FAILED="$FAILED $n"; echo "  ✗ $n"
    [ -n "${VERBOSE:-}" ] && [ -f "${CUR:-/x}/out.txt" ] && tail -15 "$CUR/out.txt" | sed 's/^/      │ /'
  fi
}

# 잡 폴더 (옛 실행기 f39bac4b 가 남기는 꼴 + exit_stop 도구) — RC · OUT2 (exit|cut) 로 갈래
mk_job() {
  local H=$1 rc=${RC:-4} JD=$1/work/ibb_jobs/gbrlx010_402147
  mkdir -p "$JD/tmp_02_open_relax"
  ( cd "$REPO/$INP" && cp SHA256SUMS PSEUDO_SHA256 01_gb_relax.in 02_open_relax.in manifest.json R0.txt "$JD/" )
  echo "RC=$rc WALL_S=518377" > "$JD/done.txt"
  echo "STOP 02_open_relax rc=$rc (bfgs converged 없음 — 카드 R1 · 뒤 단계는 안 돌린다)" > "$JD/STOPPED.txt"
  printf '[2026-12-09 19:55:31] 시작 01_gb_relax (gpumem 줄 0)\n[2026-12-11 08:12:40] 끝 01_gb_relax (relax · gpumem 줄 79314)\n[2026-12-11 08:12:40] 시작 02_open_relax (gpumem 줄 79314)\n[2026-12-15 19:41:33] 멈춤 02_open_relax rc=%s\n' "$rc" > "$JD/chain.log"
  printf '0, 15872\n1, 15790\n2, 15801\n0, 22016\n1, 21950\n2, 21980\n' > "$JD/gpumem.csv"
  printf 'gpu03\n0, NVIDIA GeForce RTX 3090, 570.124.06, 24576 MiB\n1, NVIDIA GeForce RTX 3090, 570.124.06, 24576 MiB\n2, NVIDIA GeForce RTX 3090, 570.124.06, 24576 MiB\nNGPU=3 (mpirun -np 3 · pw.x -nk 1 · 평면파 나눔) · CPU 12 · R0 NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=탐침\n' > "$JD/node.txt"
  echo "NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=탐침 잡 401922 — 장마다 max(E_pw + 1.7, 실측 최대 + 1.1) GB · 2 단계 중 최대 · 다 통과 (θ 개정 1 B R0) · r0-fill: r0_probe.txt sha256 233dd2eab450" > "$JD/r0_gate.txt"
  local hdr="     Program PWSCF v.7.4.1 starts on  9Dec2026 at 19:55:33
     Parallel version (MPI), running on     3 processors
     Reading input from %s.in
     PseudoPot. # 1 for Cl read from file:
     $H/work/pseudo/cl_pbe_v1.4.uspp.F.UPF
     MD5 check sum: 0f3e2f0a
"
  { printf "$hdr" 01_gb_relax; printf '     number of bfgs steps    =   12\n     bfgs converged in  13 scf cycles and  12 bfgs steps\n     JOB DONE.\n'; } > "$JD/01_gb_relax.out"
  { printf "$hdr" 02_open_relax; printf '     number of bfgs steps    =   75\n     number of bfgs steps    =   76\n'
    if [ "${OUT2:-exit}" = exit ]; then
      printf '     Program stopped by user request\n\n     Writing config to output data dir ./tmp_02_open_relax/02_open_relax.save/\n   JOB DONE.\n'
    fi; } > "$JD/02_open_relax.out"
  : > "$JD/01_gb_relax.err"; echo "note: rank 0 on gpu03" > "$JD/02_open_relax.err"
  printf '[2026-12-15 17:00:12 KST] 시작 — 잡 402147 · ~/work/ibb_jobs/gbrlx010_402147 · 02_open_relax · prefix 02_open_relax · .bfgs 6144005 B\n[2026-12-15 19:15:00 KST] EXIT 생성 ~/work/ibb_jobs/gbrlx010_402147/02_open_relax.EXIT · BFGS 줄 76\n[2026-12-15 19:42:03 KST] 결과: stopped · 멈춤 문구 있음 · EXIT 먹음 · .bfgs 있음 6150000 B · EXIT 뒤 27 분 · 잡 큐에 없음 · rc 0\n' > "$JD/exit_stop.log"
  echo bfgs > "$JD/tmp_02_open_relax/02_open_relax.bfgs"; head -c 4096 /dev/zero > "$JD/tmp_02_open_relax/wfc1.dat"
}

mk_case() {
  CUR=$T/$1; local H=$CUR/home
  rm -rf "$CUR"; mkdir -p "$CUR/bin" "$CUR/mock"
  if [ "${SYMHOME:-0}" = 1 ]; then mkdir -p "$CUR/phys_home"; ln -s "$CUR/phys_home" "$H"; else mkdir -p "$H"; fi
  mkdir -p "$H/work/ibb_jobs" "$H/work/pseudo"
  cp -r "$T/origin.git" "$CUR/origin.git"
  git clone -q "$CUR/origin.git" "$H/work/Yonghoon-DEM-DFT" 2>/dev/null
  git -C "$H/work/Yonghoon-DEM-DFT" worktree add -q --detach "$H/work/wt_gbsep" HEAD
  printf 'fake\n' > "$H/work/pseudo/cl_pbe_v1.4.uspp.F.UPF"
  mk_job "$H"
  : > "$CUR/mock/queue"; echo 0 > "$CUR/mock/sq_rc"
  cat > "$CUR/bin/squeue" <<EOF
#!/bin/bash
cat "$CUR/mock/queue"; exit \$(cat "$CUR/mock/sq_rc")
EOF
  cat > "$CUR/bin/sacct" <<EOF
#!/bin/bash
[ -e "$CUR/mock/sacct_fail" ] && exit 1
printf '%s\n' 'JobID|JobName|State|ExitCode|Elapsed|Start|End' '402147|gbrlx010|FAILED|4:0|5-23:46:11|2026-12-09T19:55:22|2026-12-15T19:41:33' '402147.batch|batch|FAILED|4:0|5-23:46:11|2026-12-09T19:55:22|2026-12-15T19:41:33' '402147.extern|extern|COMPLETED|0:0|5-23:46:11|2026-12-09T19:55:22|2026-12-15T19:41:33'
EOF
  chmod +x "$CUR/bin/squeue" "$CUR/bin/sacct"
}
JDOF() { echo "$CUR/home/work/ibb_jobs/gbrlx010_402147"; }
fp_tree() { ( cd "$1" 2>/dev/null && find . -printf '%P %y %s %m\n' | LC_ALL=C sort && find . -type f -exec sha256sum {} + 2>/dev/null | LC_ALL=C sort ) | sha256sum | cut -c1-64; }
snap() {   # 잡 폴더 · wt_gbsep · 메인 작업 폴더 지문 (블록 전)
  local H=$CUR/home
  JD_FP=$(fp_tree "$(JDOF)")
  WT_FP="$(git -C "$H/work/wt_gbsep" rev-parse HEAD) $(git -C "$H/work/wt_gbsep" status --porcelain | sha256sum | cut -c1-16) $(fp_tree "$H/work/wt_gbsep/tools" ; cat "$H/work/wt_gbsep/kb/README_fake.md" | sha256sum | cut -c1-16)"
  MAIN_FP="$(git -C "$H/work/Yonghoon-DEM-DFT" rev-parse HEAD) $(git -C "$H/work/Yonghoon-DEM-DFT" status --porcelain | sha256sum | cut -c1-16)"
}
untouched() {
  local H=$CUR/home
  [ "$(fp_tree "$(JDOF)")" = "$JD_FP" ] || { echo "      잡 폴더가 바뀌었다"; return 1; }
  [ "$(git -C "$H/work/wt_gbsep" rev-parse HEAD) $(git -C "$H/work/wt_gbsep" status --porcelain | sha256sum | cut -c1-16) $(fp_tree "$H/work/wt_gbsep/tools" ; cat "$H/work/wt_gbsep/kb/README_fake.md" | sha256sum | cut -c1-16)" = "$WT_FP" ] || { echo "      wt_gbsep 이 바뀌었다"; return 1; }
  [ "$(git -C "$H/work/Yonghoon-DEM-DFT" rev-parse HEAD) $(git -C "$H/work/Yonghoon-DEM-DFT" status --porcelain | sha256sum | cut -c1-16)" = "$MAIN_FP" ] || { echo "      메인 작업 폴더가 바뀌었다"; return 1; }
}

run_block() {
  local b=${1:-$BLOCK}
  snap
  ( cd "$CUR/home" && env -i HOME="$CUR/home" USER=$TUSER PATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 \
      GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 \
      bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
last_stage() { [ "$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }
origin_sha() { git --git-dir="$CUR/origin.git" rev-parse "refs/heads/$BR"; }
origin_unchanged() { [ "$(origin_sha)" = "${CASE_BASE:-$BASE_SHA}" ]; }
stopped_at() { has "⛔ 멈췄다" && origin_unchanged && last_stage "$1" && ! has "✅ 회수 push 끝" && untouched; }
pushed_ok() {   # 양성 공통 — push · 회수 폴더만 더함 · 나머지 트리 그대로 · RAW_SHA256SUMS · 누출 0 · 뺄 것 · 임시 worktree 지움 · 손대지 않음
  local V=$CUR/verify H=$CUR/home
  [ "$(origin_sha)" != "$BASE_SHA" ] || { echo "      push 안 됨"; return 1; }
  rm -rf "$V"; git clone -q -b "$BR" "$CUR/origin.git" "$V" || return 1
  [ -z "$(git -C "$V" diff --name-status "$BASE_SHA" HEAD | awk -v d="$DST/" '!($1 == "A" && index($2, d) == 1)')" ] || { echo "      회수 폴더 밖 변경"; return 1; }
  [ -f "$V/kb/README_fake.md" ] && [ -f "$V/litdb/figures/x/fig.png" ] && [ -f "$V/$INP/SHA256SUMS" ] || { echo "      다른 파일이 지워졌다"; return 1; }
  ( cd "$V/$DST" && sha256sum -c --quiet RAW_SHA256SUMS ) || { echo "      RAW_SHA256SUMS 실패"; return 1; }
  [ "$(cd "$V/$DST" && ls -A | LC_ALL=C sort | tr '\n' ' ')" = "$EXPECT_FILES" ] || { echo "      파일 목록 다름: $(cd "$V/$DST" && ls -A | LC_ALL=C sort | tr '\n' ' ')"; return 1; }
  ! grep -rqF -e "$H" -e "$(cd "$H" && pwd -P)" "$V/$DST" || { echo "      홈 경로 남음"; return 1; }
  ! grep -rqwF "$TUSER" "$V/$DST" || { echo "      계정 남음"; return 1; }
  grep -q "~/work/pseudo/cl_pbe_v1.4.uspp.F.UPF" "$V/$DST/02_open_relax.out" || { echo "      가림 꼴 다름"; return 1; }
  cmp -s "$V/$DST/SHA256SUMS" "$REPO/$INP/SHA256SUMS" && cmp -s "$V/$DST/02_open_relax.in" "$REPO/$INP/02_open_relax.in" || { echo "      봉인 파일 바이트 다름"; return 1; }
  [ ! -e "$H/work/wt_fetch402147" ] && ! git -C "$H/work/Yonghoon-DEM-DFT" worktree list | grep -q wt_fetch402147 || { echo "      임시 worktree 남음"; return 1; }
  has "✅ 회수 push 끝" || return 1
  untouched
}
BASEFILES="01_gb_relax.err 01_gb_relax.in 01_gb_relax.out 02_open_relax.err 02_open_relax.in 02_open_relax.out PSEUDO_SHA256 R0.txt RAW_SHA256SUMS SHA256SUMS STOPPED.txt chain.log collect_402147.txt done.txt exit_stop.log gpumem.csv manifest.json node.txt r0_gate.txt"
EXPECT_DEFAULT="$BASEFILES sacct_402147.txt "
EXPECT_DEFAULT=$(tr ' ' '\n' <<< "$EXPECT_DEFAULT" | grep . | LC_ALL=C sort | tr '\n' ' ')

c01() { mk_case c01; run_block "${1:-}"; EXPECT_FILES=$EXPECT_DEFAULT
  chk "c01 양성 (EXIT 정지 · rc 4): push · 회수 폴더만 더함 · 누출 0 · 뺄 것 빠짐 · 손대지 않음" pushed_ok
  chk "c01 판정 줄 '✅ EXIT 정지 확인' · collect VERDICT=EXIT_STOP · sacct 들어감" bash -c '
    grep -q "✅ EXIT 정지 확인" "$1/out.txt" && grep -qx "VERDICT=EXIT_STOP" "$1/verify/$2/collect_402147.txt" &&
    grep -q "^402147|gbrlx010|FAILED|4:0|" "$1/verify/$2/sacct_402147.txt" && grep -q "결과: stopped" "$1/out.txt"' _ "$CUR" "$DST"; }
c02() { mk_case c02; OUT2=cut mk_job "$CUR/home"; run_block "${1:-}"; EXPECT_FILES=$EXPECT_DEFAULT
  chk "c02 양성 (EXIT 정지 아님 · 한도에 끊긴 꼴) — '⚠ EXIT 정지가 아니다' 를 찍고 그래도 회수" pushed_ok
  chk "c02 판정 줄 · collect VERDICT=NOT_EXIT_STOP" bash -c 'grep -q "⚠ EXIT 정지가 아니다" "$1/out.txt" && ! grep -q "✅ EXIT 정지 확인" "$1/out.txt" && grep -qx "VERDICT=NOT_EXIT_STOP" "$1/verify/$2/collect_402147.txt"' _ "$CUR" "$DST"; }
c03() { mk_case c03; local H=$CUR/home JD; JD=$(JDOF)
  RC=255 mk_job "$H"
  : > "$JD/02_open_relax.EXIT"; mkdir -p "$JD/exit_stop.lock" "$JD/pseudo_local"; echo x > "$JD/pseudo_local/cl.UPF"; touch "$CUR/mock/sacct_fail"
  echo "# dirty" >> "$H/work/wt_gbsep/kb/README_fake.md"
  git -C "$H/work/Yonghoon-DEM-DFT" worktree add -q --detach "$H/work/wt_fetch402147" HEAD && echo junk > "$H/work/wt_fetch402147/junk.txt"
  run_block "${1:-}"; EXPECT_FILES=$(tr ' ' '\n' <<< "$BASEFILES" | grep . | LC_ALL=C sort | tr '\n' ' ')
  chk "c03 양성 (rc 255 · 남은 EXIT · lock · pseudo_local · sacct 실패 · wt_gbsep 더러움 · 전 회 worktree 남음) — 회수 · EXIT 경고 · 뺌" pushed_ok
  chk "c03 경고 줄 (남은 EXIT · sacct) · done/STOPPED rc 255" bash -c 'grep -q "⚠ 남은 EXIT 파일: 02_open_relax.EXIT" "$1/out.txt" && grep -q "⚠ sacct 못 읽음" "$1/out.txt" && grep -q "STOPPED rc=255" "$1/out.txt"' _ "$CUR"
  chk "c03 '뺀 것' 줄 · collect SKIPPED = EXIT(f) · lock · pseudo_local · tmp_02 (d)" bash -c 'w="02_open_relax.EXIT(f) exit_stop.lock(d) pseudo_local(d) tmp_02_open_relax(d)"; grep -qF "뺀 것 (d = 폴더): $w" "$1/out.txt" && grep -qxF "SKIPPED=$w " "$1/verify/$2/collect_402147.txt"' _ "$CUR" "$DST"; }
c04() { SYMHOME=1 mk_case c04; local JD; JD=$(JDOF)
  echo "cwd $CUR/phys_home/work/ibb_jobs/gbrlx010_402147 (실제 경로)" >> "$JD/02_open_relax.err"
  run_block "${1:-}"; EXPECT_FILES=$EXPECT_DEFAULT
  chk "c04 양성 (HOME 이 심볼릭 링크 · 실제 경로가 .err 에) — 둘 다 ~ 로 가림" pushed_ok
  chk "c04 실제 경로 → ~ (긴 것부터)" bash -c 'grep -q "^cwd ~/work/ibb_jobs/gbrlx010_402147 " "$1/verify/$2/02_open_relax.err"' _ "$CUR" "$DST"; }

neg() { local id=$1 st=$2 msg=$3; shift 3; mk_case "$id"; "$@"; run_block "${MB:-}"; chk "$id 음성 ($msg) — $st 에서 멈춤 · push 안 함 · 손대지 않음" stopped_at "$st"; }
n05() { MB=${1:-} neg n05 "①" "402147 큐에 있음" eval 'echo 402147 > "$CUR/mock/queue"'; }
n06() { MB=${1:-} neg n06 "①" "squeue 실패" eval 'echo 1 > "$CUR/mock/sq_rc"'; }
n07() { MB=${1:-} neg n07 "①" "잡 폴더 없음" eval 'rm -rf "$(JDOF)"'; }
n08() { MB=${1:-} neg n08 "①" "done.txt 없음" eval 'rm -f "$(JDOF)/done.txt"'; }
n09() { MB=${1:-} neg n09 "①" "done.txt 두 줄" eval 'echo "junk" >> "$(JDOF)/done.txt"'; }
n10() { MB=${1:-} neg n10 "①" "STOPPED rc 4 ≠ done RC 255" eval 'echo "RC=255 WALL_S=518377" > "$(JDOF)/done.txt"'; }
n11() { MB=${1:-} neg n11 "①" "STOPPED rc=0 · done RC=0" eval 'echo "RC=0 WALL_S=518377" > "$(JDOF)/done.txt"; echo "STOP 02_open_relax rc=0 (x)" > "$(JDOF)/STOPPED.txt"'; }
n12() { MB=${1:-} neg n12 "①" "STOPPED 없음" eval 'rm -f "$(JDOF)/STOPPED.txt"'; }
n13() { MB=${1:-} neg n13 "①" "STOPPED 이 01_gb_relax" eval 'echo "STOP 01_gb_relax rc=4 (x)" > "$(JDOF)/STOPPED.txt"'; }
n14() { MB=${1:-} neg n14 "①" "STOPPED 두 줄" eval 'echo "STOP 01_gb_relax rc=4 (y)" >> "$(JDOF)/STOPPED.txt"'; }
n15() { MB=${1:-} neg n15 "①" "봉인 입력 바뀜 (sha256sum -c 실패)" eval 'echo "! x" >> "$(JDOF)/02_open_relax.in"'; }
n16() { MB=${1:-} neg n16 "①" "다시 봉인한 SHA256SUMS ≠ efee2118" eval 'echo "! x" >> "$(JDOF)/02_open_relax.in"; ( cd "$(JDOF)" && sha256sum 01_gb_relax.in 02_open_relax.in manifest.json R0.txt > SHA256SUMS )'; }
n17() { MB=${1:-} neg n17 "③" "~/work/wt_fetch402147 자리에 남의 폴더" eval 'mkdir -p "$CUR/home/work/wt_fetch402147" && echo mine > "$CUR/home/work/wt_fetch402147/notes.txt"'
  chk "n17 남의 폴더 그대로 (notes.txt)" bash -c '[ "$(cat "$1/home/work/wt_fetch402147/notes.txt" 2>/dev/null)" = mine ]' _ "$CUR"; }
n18() { mk_case n18; local P=$CUR/pre; git clone -q -b "$BR" "$CUR/origin.git" "$P"
  echo "# changed" >> "$P/$INP/SHA256SUMS"; git -C "$P" -c user.name=t -c user.email=t@t commit -qam pre && git -C "$P" push -q origin "$BR"
  CASE_BASE=$(origin_sha); run_block "${1:-}"; chk "n18 음성 (origin 봉인 ≠ 잡 폴더 봉인) — ③ 에서 멈춤 · push 안 함" stopped_at "③"; CASE_BASE=""; }
n19() { mk_case n19; local P=$CUR/pre; git clone -q -b "$BR" "$CUR/origin.git" "$P"
  mkdir -p "$P/$DST"; echo x > "$P/$DST/old.txt"; git -C "$P" add -A && git -C "$P" -c user.name=t -c user.email=t@t commit -qm pre && git -C "$P" push -q origin "$BR"
  CASE_BASE=$(origin_sha); run_block "${1:-}"; chk "n19 음성 (목적 폴더가 origin 에 이미 있음) — ③ 에서 멈춤 · push 안 함" stopped_at "③"; CASE_BASE=""; }
n20() { MB=${1:-} neg n20 "④" "한 파일 60 MiB > 50 MiB" eval 'truncate -s 60M "$(JDOF)/02_open_relax.err"'; }
n21() { MB=${1:-} neg n21 "④" "계정 이름이 든 다른 경로" eval 'echo "scratch /scratch/$TUSER/run1" >> "$(JDOF)/02_open_relax.err"'; }
n22() { MB=${1:-} neg n22 "④" "IPv4 주소" eval 'echo "btl_tcp: connect to 192.0.2.10 failed (RFC 5737 문서용 주소)" >> "$(JDOF)/02_open_relax.err"'; }
n24() { MB=${1:-} neg n24 "④" "잡 폴더가 심볼릭 링크 + 60 MiB 파일 (링크라도 안에서 잰다)" eval 'J0=$(JDOF); mkdir -p "$CUR/scratch" && mv "$J0" "$CUR/scratch/run402147" && ln -s "$CUR/scratch/run402147" "$J0" && truncate -s 60M "$J0/02_open_relax.err"'; }

CASES="c01 c02 c03 c04 n05 n06 n07 n08 n09 n10 n11 n12 n13 n14 n15 n16 n17 n18 n19 n20 n21 n22 n24"

if [ "$MODE" = --mutate ]; then
  MT=(); MO=(); MN=(); MO2=(); MN2=()
  mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); MO2+=("${4:-}"); MN2+=("${5:-}"); }
  mut n05 '! printf '\''%s\n'\'' "$SQ" | grep -qx "$J" ||' 'true ||'
  mut n06 '{ SQ=$(squeue -u "$U" -h -o "%i") ||' '{ SQ=$(squeue -u "$U" -h -o "%i"; true) ||'
  mut n09 '[ "$(grep -c . "$JD/done.txt")" = 1 ] && [ -n "$DRC" ] ||' 'true ||'
  mut n10 '[ "$SRC_RC" = "$DRC" ] ||' 'true ||'
  mut n11 '[ "$SRC_RC" -gt 0 ] &&' 'true &&'
  mut n14 '[ "$(grep -c . "$JD/STOPPED.txt" 2>/dev/null)" = 1 ] &&' 'true &&'
  mut n15 '( cd "$JD" && sha256sum -c --quiet SHA256SUMS ) ||' 'true ||'
  mut n16 '[ "$(sha256sum < "$JD/SHA256SUMS" | cut -c1-64)" = "$EXP" ] ||' 'true ||'
  mut n18 'git -C "$W" show "HEAD:$I/SHA256SUMS" | cmp -s - "$JD/SHA256SUMS" ||' 'true ||'
  mut n19 '! git -C "$W" cat-file -e "HEAD:$DST" 2>/dev/null ||' 'true ||'
  mut n20 '[ -z "$BIG" ] ||' 'true ||'
  mut n21 '! grep -rlwF -- "$U" "$G" >/dev/null ||' 'true ||'
  mut n24 '{ BIG=$(cd "$JD" && find . -maxdepth 1' '{ BIG=$(find "$JD" -maxdepth 1'                    # 링크 폴더에서 find 가 안 내려가던 옛 꼴
  mut n22 '! grep -rlE "$IPRE" "$G" >/dev/null ||' 'true ||'
  mut c01 'sed -e "s#$E1#~#g" -e "s#$E2#~#g" "$JD/$f"' 'cat "$JD/$f"'                                   # 가림을 끄면 블록의 홈 경로 검사가 잡는다
  mut c01 'sed -e "s#$E1#~#g" -e "s#$E2#~#g" "$JD/$f"' 'cat "$JD/$f"' '! grep -rlF -e "$HOME" -e "$HP" "$G" >/dev/null ||' 'true ||'   # 가림 + 검사 둘 다 끄면 시험의 검증이 잡는다
  mut c01 '&& git -C "$W" read-tree HEAD' ''                                                              # 색인이 비면 블록의 색인 검사가 잡는다
  GUARD=$(grep -F '&& { [ -z "$(git -C "$W" diff --cached --name-status HEAD' <<< "$BLOCK" | sed 's/ \\$//')   # 색인 검사 줄 통째
  mut c01 '&& git -C "$W" read-tree HEAD' '' "$GUARD" ' && true'                                        # 색인 검사도 통째로 끄면 시험의 검증 (회수 폴더 밖 변경) 이 잡는다
  mut c01 '&& git -C "$MAIN" worktree remove --force "$W"' ''                                            # push 뒤 정리
  mut c02 'if grep -aq '\''Program stopped by user request'\'' "$JD/02_open_relax.out" 2>/dev/null && grep -aq '\''JOB DONE'\'' "$JD/02_open_relax.out"; then' 'if true; then'
  mut c03 '-type f ! -name '\''*.EXIT'\'' ! -name '\''tmp_*'\'' -printf' '-type f ! -name '\''tmp_*'\'' -printf'
  red=0; tot=0
  for i in "${!MT[@]}"; do
    tgt=${MT[$i]}; old=${MO[$i]}; new=${MN[$i]}
    want "$tgt" || continue
    tot=$((tot+1))
    MB=${BLOCK/"$old"/"$new"}
    o2=${MO2[$i]}; n2=${MN2[$i]}
    if [ -n "$o2" ]; then M1=$MB; MB=${MB/"$o2"/"$n2"}; [ "$MB" != "$M1" ] || { echo "  ⚠ 변이 $((tot)) ($tgt) — 둘째 글이 블록에 없다: $(printf '%s' "$o2" | cut -c1-70)"; continue; }; fi
    if [ "$MB" = "$BLOCK" ]; then echo "  ⚠ 변이 $tot ($tgt) — 찾을 글이 블록에 없다: $(printf '%s' "$old" | cut -c1-70)"; continue; fi
    b0=$bad; ok0=$ok; F0=$FAILED
    $tgt "$MB" > "$T/mut_$tot.log" 2>&1; cp "$CUR/out.txt" "$T/mut_$tot.out" 2>/dev/null
    if [ "$bad" -gt "$b0" ]; then red=$((red+1)); echo "  ✓ 변이 $tot ($tgt) 빨강 — $(printf '%s' "$old" | cut -c1-70)"
    else echo "  ✗ 변이 $tot ($tgt) 초록으로 남음 — $(printf '%s' "$old" | cut -c1-70)"; fi
    bad=$b0; ok=$ok0; FAILED=$F0
  done
  echo "gbrlx010 회수 블록 변이 $red/$tot 빨강"; [ "$red" = "$tot" ]; exit $?
fi

CUR=""
chk "구조: 첫 줄 set +H" test "$(head -1 <<< "$BLOCK0")" = "set +H"
chk "구조: 둘째 줄 '검사용 · run 아님'" bash -c 'sed -n 2p <<< "$1" | grep -q "^# 검사용 · run 아님"' _ "$BLOCK0"
chk "구조: bash -n 통과" bash -n <(printf '%s\n' "$BLOCK0")
chk "구조: 대상 브랜치 = $BR · 목적 폴더 = $DST" bash -c 'grep -q "^B=claude/friendly-meitner-lldvar;" <<< "$1" && grep -qF "DST=$2;" <<< "$1"' _ "$BLOCK0" "$DST"
chk "구조: git push 는 마지막 줄에만 (인증 줄 뒤 없음 · 정리는 push 성공에 &&)" bash -c '
  [ "$(grep -c "git -C \"\$W\" push" <<< "$1")" = 1 ] &&
  tail -1 <<< "$1" | grep -qE "&& git -C \"\\\$W\" push origin HEAD:refs/heads/\\\$B && git -C \"\\\$MAIN\" worktree remove --force \"\\\$W\" && echo \"✅ 회수 push 끝"' _ "$BLOCK0"
chk "구조: 봉인 sha256 (EXP) = 저장소 $INP/SHA256SUMS" bash -c 'h=$(sha256sum < "$1" | cut -c1-64); grep -qF "EXP=$h;" <<< "$2"' _ "$REPO/$INP/SHA256SUMS" "$BLOCK0"
chk "구조: ~/work/wt_gbsep 을 git 으로 안 건드린다 (말로만 나온다)" bash -c '! grep -E "git[^#]*wt_gbsep" <<< "$1" >/dev/null' _ "$BLOCK0"
chk "구조: 블록 · 문서에 홈 경로 · IPv4 · 계정 꼴 없음" bash -c '! grep -nE "/home/[a-z]|/Users/|([0-9]{1,3}\.){3}[0-9]{1,3}|@[0-9]{1,3}\.|ssh " "$1" >/dev/null' _ "$DOC"

for c in $CASES; do want "$c" && "$c"; done
echo "gbrlx010 회수 블록 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
