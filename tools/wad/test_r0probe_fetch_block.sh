#!/usr/bin/env bash
# =============================================================================
# test_r0probe_fetch_block.sh — DEM 03 ibb R0 탐침 4잡 회수 블록 (§18 · 401922–401925) 가짜 HOME 시험
#
#   bash tools/wad/test_r0probe_fetch_block.sh           # 구조 + 양성(r0-fill 포함) + 음성 11
#   bash tools/wad/test_r0probe_fetch_block.sh --mutate  # 검사 한 줄씩 끄고 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="c01 c10" · VERBOSE=1
#
# 블록 원문은 kb/projects/dem_request03_lpscl_gb_2026_12_07.md 의
# '## 18. ibb R0 탐침 17:31 실측 · 4잡 회수 블록' 절 첫 ```bash 울타리에서 그대로 읽는다.
#
# 가짜: HOME · bare origin (agy/evac-2026-12-09) · squeue · 4개 R0 탐침 잡 폴더
# 진짜: bash · coreutils · git · sha256sum · gb_rigid_separation.py r0-fill (회수물 호환 끝-끝 검증)
#
# ⛔ 못 하는 것: 진짜 ibb SSH/인증 · 진짜 Slurm squeue · 실제 401925 완료 여부.
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/dem_request03_lpscl_gb_2026_12_07.md
HEADING='## 18. ibb R0 탐침 17:31 실측 · 4잡 회수 블록'
INP=db/inputs/dem_req03_gb_relax_2026_12_08
DST=db/raw/dem_req03_gb_relax_r0probe_2026_12_09
BR=agy/evac-2026-12-09
MODE=${1:-test}

BLOCK0=$(awk -v h="$HEADING" 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 찾았다: $DOC '$HEADING'"; exit 2; }
BLOCK=$BLOCK0

T=$(mktemp -d "${TMPDIR:-/tmp}/r0fetch.XXXXXX")
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || rm -rf "$T"' EXIT

# 가짜 origin 한 번 생성 (실제 입력 세 폴더 + gb_rigid_separation.py 포함)
mkorigin() {
  local S=$T/src; rm -rf "$S"; mkdir -p "$S/tools/wad" "$S/$(dirname $INP)"
  cp -r "$REPO/$INP" "$S/$INP"
  cp "$REPO/tools/wad/gb_rigid_separation.py" "$S/tools/wad/"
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
    [ -n "${VERBOSE:-}" ] && [ -f "${CUR:-/x}/out.txt" ] && tail -12 "$CUR/out.txt" | sed 's/^/      │ /'
  fi
}

mk_job() {  # mk_job <HOME> <job_folder> <tag> <ngpu> <per_gb> <result>
  local H=$1 jf=$2 tag=$3 ng=$4 per=$5 res=$6
  local JD=$H/work/ibb_jobs/$jf
  mkdir -p "$JD"
  cp "$REPO/$INP/$tag/SHA256SUMS" "$JD/SHA256SUMS"
  echo "RC=0 WALL_S=900" > "$JD/done.txt"
  echo "NGPU=$ng PER_CARD_GB=none LIMIT_GB=23 RESULT=탐침 BASIS=탐침 모드" > "$JD/r0_gate.txt"
  printf 'gpu03\n0, NVIDIA GeForce RTX 3090, 570.124.06, 24576 MiB\nNGPU=%s\n' "$ng" > "$JD/node.txt"
  printf '0, 15000\n1, 15000\n' > "$JD/gpumem.csv"
  printf '[2026-12-09 16:30:00] 탐침 시작 (%s/work/ibb_jobs/%s)\n' "$H" "$jf" > "$JD/chain.log"
  : > "$JD/r0_probe.txt"
  local inp step
  for inp in $(awk '{print $2}' "$JD/SHA256SUMS" | grep -E '^[0-9][0-9]_.+\.in$' | sort); do
    step=${inp%.in}
    echo "STEP=$step NGPU=$ng EST_GB=14.00 TOTAL_GB=42.00 SMI_MAX_MIB=15000 ITER=1 R0_GB=$per LIMIT_GB=23 RESULT=$res END=시간끝 WALL_S=360 SYM=No symmetry found" >> "$JD/r0_probe.txt"
    printf '     Program PWSCF v.7.4.1 starts\n     PseudoPot. # 1 read from file: %s/work/pseudo/li_pbe_v1.4.uspp.F.UPF\n     No symmetry found\n' "$H" > "$JD/$step.probe.out"
  done
  echo "NGPU=$ng PER_CARD_GB=$per BASIS=탐침 잡 ${jf##*_} — 장마다 max(E_pw + 1.7, 실측 최대 + 1.1) GB (θ 개정 1 B R0)" >> "$JD/r0_probe.txt"
}

mk_case() {
  CUR=$T/$1; local H=$CUR/home
  mkdir -p "$CUR/bin" "$CUR/mock" "$H/work/ibb_jobs"
  cp -r "$T/origin.git" "$CUR/origin.git"
  git clone -q "$CUR/origin.git" "$H/work/Yonghoon-DEM-DFT" 2>/dev/null
  git -C "$H/work/Yonghoon-DEM-DFT" worktree add -q --detach "$H/work/wt_gbsep" HEAD
  mk_job "$H" r0p010_401922  010_0.25 3 16.94 통과
  mk_job "$H" r0p111_401923  111_0.45 3 16.62 통과
  mk_job "$H" r0p110a_401924 110_0.47 3 25.78 넘음
  mk_job "$H" r0p110b_401925 110_0.47 4 19.50 통과
  : > "$CUR/mock/queue"
  cat > "$CUR/bin/squeue" <<EOF
#!/bin/bash
cat "$CUR/mock/queue"
EOF
  chmod +x "$CUR/bin/squeue"
}

run_block() {
  local b=${1:-$BLOCK}
  ( cd "$CUR/home" && env -i HOME="$CUR/home" USER=ibbtestuser PATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 \
      GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 \
      bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
last_stage() { [ "$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }
origin_sha() { git --git-dir="$CUR/origin.git" rev-parse "refs/heads/$BR"; }
origin_unchanged() { [ "$(origin_sha)" = "$BASE_SHA" ]; }
stopped_at() { has "⛔ 멈췄다" && origin_unchanged && last_stage "$1"; }

c01() { mk_case c01; run_block "${1:-}"
  chk "c01 양성: origin 에 새 커밋 push 성공" test "$(origin_sha)" != "$BASE_SHA"
  local V=$CUR/verify; git clone -q -b "$BR" "$CUR/origin.git" "$V"
  chk "c01 양성: 4개 잡 폴더 존재 + RAW_SHA256SUMS 통과" bash -c '
    for d in r0p010_401922 r0p111_401923 r0p110a_401924 r0p110b_401925; do
      ( cd "$1/$d" && sha256sum -c --quiet RAW_SHA256SUMS ) || exit 1
    done' _ "$V/$DST"
  chk "c01 양성: 홈 경로 → ~ 가림 및 계정 누출 0" bash -c '
    grep -q "~/work/pseudo/" "$1/r0p010_401922/01_gb_relax.probe.out" &&
    ! grep -rnF "$2" "$1" && ! grep -rnwF "ibbtestuser" "$1"' _ "$V/$DST" "$CUR/home"
  chk "c01 양성: 회수물로 실제 gb_rigid_separation.py r0-fill 4/4 성공 (111 대칭 검증 포함)" bash -c '
    cd "$1" &&
    python3 tools/wad/gb_rigid_separation.py r0-fill --probe "$2/r0p010_401922" --dir "$3/010_0.25" --ngpu 3 >/dev/null &&
    python3 tools/wad/gb_rigid_separation.py r0-fill --probe "$2/r0p111_401923" --dir "$3/111_0.45" --ngpu 3 >/dev/null &&
    python3 tools/wad/gb_rigid_separation.py r0-fill --probe "$2/r0p110a_401924" --dir "$3/110_0.47" --ngpu 3 >/dev/null &&
    python3 tools/wad/gb_rigid_separation.py r0-fill --probe "$2/r0p110b_401925" --dir "$3/110_0.47" --ngpu 4 >/dev/null' _ "$V" "$DST" "$INP"; }

c02() { mk_case c02; echo 401925 > "$CUR/mock/queue"; run_block "${1:-}"
  chk "c02 음성 (401925 큐에 있음) — ① 에서 멈춤 · push 안 함" stopped_at "①"; }
c03() { mk_case c03; echo "STOP" > "$CUR/home/work/ibb_jobs/r0p110b_401925/STOPPED.txt"; run_block "${1:-}"
  chk "c03 음성 (STOPPED.txt 존재) — ① 에서 멈춤 · push 안 함" stopped_at "①"; }
c04() { mk_case c04; echo "RC=4 WALL_S=100" > "$CUR/home/work/ibb_jobs/r0p110b_401925/done.txt"; run_block "${1:-}"
  chk "c04 음성 (RC!=0) — ① 에서 멈춤 · push 안 함" stopped_at "①"; }
c05() { mk_case c05; sed -i '/^NGPU=4 /d' "$CUR/home/work/ibb_jobs/r0p110b_401925/r0_probe.txt"; run_block "${1:-}"
  chk "c05 음성 (r0_probe.txt 끝 줄 없음) — ① 에서 멈춤 · push 안 함" stopped_at "①"; }
c06() { mk_case c06; echo "full out" > "$CUR/home/work/ibb_jobs/r0p010_401922/01_gb_relax.out"; run_block "${1:-}"
  chk "c06 음성 (미절단 .out 남음) — ① 에서 멈춤 · push 안 함" stopped_at "①"; }
c07() { mk_case c07; echo "# dirty" >> "$CUR/home/work/wt_gbsep/tools/wad/gb_rigid_separation.py"; run_block "${1:-}"
  chk "c07 음성 (wt_gbsep 더러움) — ② 에서 멈춤 · push 안 함" stopped_at "②"; }
c08() { mk_case c08; sed -i '1s/^./f/' "$CUR/home/work/ibb_jobs/r0p111_401923/SHA256SUMS"; run_block "${1:-}"
  chk "c08 음성 (SHA256SUMS 불일치) — ② 에서 멈춤 · push 안 함" stopped_at "②"; }
c09() { mk_case c09; rm -f "$CUR/home/work/ibb_jobs/r0p110b_401925/04_open_relax.probe.out"; run_block "${1:-}"
  chk "c09 음성 (.probe.out 하나 빠짐) — ③ 에서 멈춤 · push 안 함" stopped_at "③"; }
c10() { mk_case c10; echo "user ibbtestuser on gpu03" >> "$CUR/home/work/ibb_jobs/r0p010_401922/node.txt"; run_block "${1:-}"
  chk "c10 음성 (계정 이름 누출) — ③ 에서 멈춤 · push 안 함" stopped_at "③"
  chk "c10 실패 뒤 wt_gbsep 깨끗함" test -z "$(git -C "$CUR/home/work/wt_gbsep" status --porcelain)"; }
c11() { mk_case c11; echo "!    total energy              =  -999.1234 Ry" >> "$CUR/home/work/ibb_jobs/r0p010_401922/01_gb_relax.probe.out"; run_block "${1:-}"
  chk "c11 음성 (에너지 줄 누출) — ③ 에서 멈춤 · push 안 함" stopped_at "③"
  chk "c11 실패 뒤 wt_gbsep 깨끗함" test -z "$(git -C "$CUR/home/work/wt_gbsep" status --porcelain)"; }
c12() { mk_case c12
  local P=$CUR/pre; git clone -q -b "$BR" "$CUR/origin.git" "$P"
  mkdir -p "$P/$DST/r0p010_401922"; touch "$P/$DST/r0p010_401922/x"
  git -C "$P" add -A && git -C "$P" -c user.name=t -c user.email=t@t commit -q -m pre && git -C "$P" push -q origin "$BR"
  BASE_SHA=$(origin_sha)
  run_block "${1:-}"
  chk "c12 음성 (목적 폴더 이미 존재) — ② 에서 멈춤 · push 안 함" stopped_at "②"
  BASE_SHA=$(git --git-dir="$T/origin.git" rev-parse "refs/heads/$BR"); }

CASES="c01 c02 c03 c04 c05 c06 c07 c08 c09 c10 c11 c12"

if [ "$MODE" = --mutate ]; then
  MT=(); MO=(); MN=()
  mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); }
  mut c02 '! squeue -u "$USER" -h -o "%i" | grep -qxE '\''401922|401923|401924|401925'\'' ||' 'true ||'
  mut c03 '[ ! -e "$JD/STOPPED.txt" ] ||' 'true ||'
  mut c04 '[ -s "$JD/done.txt" ] && grep -q '\''^RC=0 '\'' "$JD/done.txt" ||' 'true ||'
  mut c05 '[ -s "$JD/r0_probe.txt" ] && grep -qE "^NGPU=$3 PER_CARD_GB=" "$JD/r0_probe.txt" ||' 'true ||'
  mut c06 '[ -z "$(find "$JD" -maxdepth 1 -type f -name '\''[0-9][0-9]_*.out'\'' ! -name '\''*.probe.out'\'')" ] ||' 'true ||'
  mut c07 '[ -z "$(git -C "$W" status --porcelain)" ] ||' 'true ||'
  mut c08 'cmp -s "$JD/SHA256SUMS" "$I/$2/SHA256SUMS" ||' 'true ||'
  mut c09 '[ -f "$JD/$pf" ] ||' 'true ||'
  mut c10 '! grep -rnwF "$USER" "$TMP" >/dev/null ||' 'true ||'
  mut c11 '! grep -rnE '\''^! *total energy'\'' "$TMP" >/dev/null ||' 'true ||'
  mut c12 '[ ! -e "$W/$DST" ] ||' 'true ||'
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
  echo "r0fetch 블록 변이 $red/$tot 빨강"; [ "$red" = "$tot" ]; exit $?
fi

CUR=""
chk "구조: 첫 줄 set +H" test "$(head -1 <<< "$BLOCK0")" = "set +H"
chk "구조: 둘째 줄 '검사용 · run 아님'" bash -c 'sed -n 2p <<< "$1" | grep -q "검사용 · run 아님"' _ "$BLOCK0"
chk "구조: bash -n 통과" bash -n <(printf '%s\n' "$BLOCK0")
chk "구조: 대상 브랜치 = agy/evac-2026-12-09 (본/대피/main 아님)" bash -c 'grep -q "^B=agy/evac-2026-12-09;" <<< "$1"' _ "$BLOCK0"
chk "구조: git push 가 마지막 줄 (인증 줄 뒤 없음)" bash -c 'tail -1 <<< "$1" | grep -qE "&& git -C \"\\\$W\" push origin HEAD:refs/heads/\\\$B$"' _ "$BLOCK0"
chk "구조: 봉인 세 폴더 SHA256SUMS 해시 = 현재 저장소" bash -c '
  for t in 010_0.25 111_0.45 110_0.47; do
    h=$(sha256sum < "$1/$t/SHA256SUMS" | cut -c1-64); grep -qF "$h  $t/SHA256SUMS" <<< "$2" || exit 1
  done' _ "$REPO/$INP" "$BLOCK0"

for c in $CASES; do want "$c" && "$c"; done
echo "r0fetch 블록 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
