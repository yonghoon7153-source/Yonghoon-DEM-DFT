#!/usr/bin/env bash
# =============================================================================
# run_sei_dft.sh — SEI 상들의 갭 + DOS/PDOS 체인을 순차 실행한다.
#   ① vc-relax → ② scf → ③ nscf(fixed, 갭) → ④ nscf(dos) → ⑤ dos.x → ⑥ projwfc.x
#
# ⚠ 갭은 ③의 **고유값**으로만 낸다. DOS 문턱 판독 금지(~0.3 eV 과소, CLAUDE.md 규율).
# ⛔ 2026-09-18 정정 — 위 줄은 원래 "계가 3–32 원자라 메모리 문제가 없다" 였고 **거짓이 됐다.**
#   §C 판별종 10 종에 NdP5O14 **80 원자** · Nd3PO7 66 · NdPS4 48 · Nd2O3 40 이 들어오면서
#   전제가 깨졌는데 주석은 안 바뀌었다. 그날 gabia 는 LOBSTER(27 GB) + Nd3PO7 + pw.x 6 개가
#   붙어 호스트 MemAvailable 이 **2.2 GB** 였다. 주석만 믿고 던졌으면 OOM 이었다.
# ⇒ 아래 _mem_preflight 가 **원자수를 입력에서 읽고** MemAvailable 문턱을 강제한다.
# ⛔ 이 도구가 **못 하는 것**: 필요 메모리를 예측하지 않는다. 바닥선만 지킨다 —
#   실제 소요는 QE 가 출력에 찍는 "Estimated max dynamical RAM" 을 봐야 안다.
#   SEI_MIN_AVAIL_GB 로 바닥선 조정, SEI_SKIP_MEM_CHECK=1 로 우회(사유를 남길 것).
#
#   bash tools/sei/run_sei_dft.sh --selftest  # 시험 (음성 경로 포함)
#   bash tools/sei/run_sei_dft.sh            # 전부
#   bash tools/sei/run_sei_dft.sh li2o_mp-1960   # 하나만
# =============================================================================
set -uo pipefail; set +H
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
WORK=${WORK:-/data/work/runs/sei_dft}
# ⛔⛔ 2026-09-01 — MPI 환경 블록을 **정본(qe_env.sh)으로 합쳤다.**
#   여기 있던 사본은 gabia 경로가 하드코딩돼 kgy 에서 두 번 죽었다:
#     ① `mpirun: No such file or directory`      (경로 없음)
#     ② `mpirun: Error: unknown option "-np"`     (OPAL_PREFIX 가 없는 트리를 가리킴)
#   ②는 옵션 문제로 보이지만 **환경 문제**다. 정본은 OPAL_PREFIX 를 하드코딩하지 않고
#   실제로 쓰는 mpirun 의 트리에서 유도한다 — 사본이 있는 한 또 갈라진다.
# shellcheck disable=SC1090
. "$(dirname "$0")/qe_env.sh"
# ⛔ QE_FROM_LDD=1 로 불렀는데 바이너리 링크를 못 읽었으면 **시작하지 않는다** (2026-10-27 · kgy)
if [ -n "${QE_ENV_ERROR:-}" ]; then echo "⛔ QE 환경: $QE_ENV_ERROR — 시작하지 않는다"; exit 2; fi
QE=${QE:-$PW}                                   # 이 스크립트는 pw.x 를 QE 로 부른다
[ -x "$QE" ] || QE=$(command -v pw.x || echo "$QE")
DOSX=${DOSX:-/data/apps/qe-7.4.1-gpu/bin/dos.x}
[ -x "$DOSX" ] || DOSX=$(command -v dos.x || echo "$DOSX")
PROJ=${PROJ:-/data/apps/qe-7.4.1-gpu/bin/projwfc.x}
[ -x "$PROJ" ] || PROJ=$(command -v projwfc.x || echo "$PROJ")
for _d in ${SEI_LD_EXTRA:-}; do
  [ -d "$_d" ] && export LD_LIBRARY_PATH="$_d:${LD_LIBRARY_PATH:-}"
done
ts(){ echo "[$(date +%H:%M:%S)] $*"; }

# ⛔⛔ 2026-09-02 — lock 이 **전역**이라 서로 무관한 상들을 동시에 못 돌렸다.
#   li3nd r2 가 돌고 있어서 r1 재시작이 "⛔ 이미 돈다" 로 막혔다. 두 상은 폴더도
#   입력도 겹치지 않는다 — 막을 이유가 없다. (`run_orca_stage_a.sh` 에서 같은
#   이유로 이미 seed 별 lock 으로 바꿨는데 여기가 남아 있었다.)
#   ⇒ **대상별** lock. 같은 상을 두 번 도는 것은 여전히 막는다.
_lock_key() { printf '%s' "${WORK}/$1" | tr -c 'A-Za-z0-9' '_'; }
_take_lock() {
  local k; k=$(_lock_key "$1")
  exec 9>"/tmp/sei_dft_${k}.lock"
  command -v flock >/dev/null || return 0
  flock -n 9 || { ts "⛔ $1 은 이미 돈다 (다른 상은 영향 없다)"; return 1; }
}

# ── 메모리 프리플라이트 (2026-09-18 신설) ────────────────────────────────
#  fail-closed: 못 읽으면 **통과시키지 않는다** (run_force_check_scf.sh 와 같은 규율).
_nat_of() {   # $1 = 대상 폴더 → QE 입력의 nat. 못 읽으면 빈 문자열
  grep -ahoiE '^[[:space:]]*nat[[:space:]]*=[[:space:]]*[0-9]+' "$1"/*.in 2>/dev/null \
    | head -1 | grep -oE '[0-9]+'
}
_mem_preflight() {  # $1 = 대상 이름, $2 = 대상 폴더
  [ "${SEI_SKIP_MEM_CHECK:-0}" = "1" ] && { ts "  ⚠ 메모리 검사 우회됨 (SEI_SKIP_MEM_CHECK=1)"; return 0; }
  local floor=${SEI_MIN_AVAIL_GB:-8} avail nat
  avail=$(awk '/^MemAvailable:/{print int($2/1048576)}' "${SEI_MEMINFO:-/proc/meminfo}" 2>/dev/null)
  if [ -z "$avail" ]; then
    ts "  ⛔ MemAvailable 을 못 읽었다 — **모르는 것을 통과로 읽지 않는다.** 건너뛴다."
    ts "     우회하려면 SEI_SKIP_MEM_CHECK=1 (사유를 기록에 남길 것)"
    return 1
  fi
  nat=$(_nat_of "$2")
  if [ -n "$nat" ] && [ "$nat" -gt 32 ]; then
    ts "  ⚠ $1 은 **${nat} 원자** — 이 스크립트가 오래 전제하던 3–32 원자 범위 **밖**이다"
  fi
  if [ "$avail" -lt "$floor" ]; then
    ts "  ⛔ 호스트 여유 ${avail} GB < 문턱 ${floor} GB — $1 을 **시작하지 않는다**"
    ts "     (nvidia-smi 의 VRAM 이 아니라 호스트 RAM 이다. 다른 잡이 끝나면 다시 돌려라)"
    return 1
  fi
  ts "  ✓ 메모리 프리플라이트: 여유 ${avail} GB ≥ ${floor} GB${nat:+ · ${nat} 원자}"
  return 0
}

# ── VRAM 양보 (2026-10-27 · kgy 에서 cascade UMA 옆) ─────────────────────────
#  SEI_MIN_FREE_MIB > 0 이면 pw.x 를 띄우기 전에 GPU 여유를 본다. 모자라면 **기다린다**
#  (SEI_VRAM_POLL_S 간격 · 최대 SEI_VRAM_WAIT_S). 시간이 다 되면 그 단계를 띄우지 않는다.
#  fail-closed: nvidia-smi 를 못 읽으면 통과시키지 않는다 (모르는 것을 여유로 읽지 않는다).
#  ⛔ 못 하는 것: 이미 돈 pw.x 가 나중에 커지는 것은 못 막는다 — 시작 시점만 본다.
_vram_free() {
  ${SEI_NVSMI:-nvidia-smi} --query-gpu=memory.free --format=csv,noheader,nounits \
    -i "${CUDA_VISIBLE_DEVICES:-0}" 2>/dev/null | head -1 | tr -dc '0-9'
}
_vram_wait() {  # $1 = 무엇을 띄우려는가
  local need=${SEI_MIN_FREE_MIB:-0}; [ "$need" -gt 0 ] 2>/dev/null || return 0
  local waited=0 max=${SEI_VRAM_WAIT_S:-21600} poll=${SEI_VRAM_POLL_S:-120} free
  while :; do
    free=$(_vram_free)
    if [ -z "$free" ]; then
      ts "  ⛔ GPU 여유를 못 읽었다 — $1 을 띄우지 않는다 (SEI_MIN_FREE_MIB=0 이면 검사 끔)"
      return 1
    fi
    [ "$free" -ge "$need" ] && { ts "  ✓ VRAM 여유 ${free} MiB ≥ ${need} — $1"; return 0; }
    [ "$waited" -ge "$max" ] && { ts "  ⛔ VRAM 여유 ${free} MiB < ${need} — ${max}s 기다렸다. $1 을 띄우지 않는다"; return 1; }
    [ "$waited" = 0 ] && ts "  ⏳ VRAM 여유 ${free} MiB < ${need} — 기다린다 (최대 ${max}s)"
    sleep "$poll"; waited=$((waited + poll))
  done
}

# ── 01 · 04 단계 표지 (2026-12-01 · b2o3 B·O 배치 12a/12b — tools/doping/b2o3_bo_dft_es.py prepare 가 쓴다) ──────
#  01_NONE.json : 이완 단계가 없다 — 기하는 02 · 03 입력에 이미 있다 (사유 · 계보를 그 파일에 적는다). 01_*.in 과 같이 있으면 멈춘다.
#  04_NONE.json : DOS 용 nscf (04) 가 없다 — 05 dos.x · 06 projwfc.x 는 03 (fixed nscf) 의 파동함수를 읽는다. 03 입력이 있어야 하고
#                 04_nscf_dos.in 과 같이 있으면 멈춘다 (어느 파동함수로 DOS 를 낼지 모른다).
#  표지가 없으면 옛 동작 그대로다 (01: relax 또는 vc-relax · 둘 다면 멈춤 · 04: 돈다).
_relax_policy() {  # $1 = 대상 폴더 → none | relax | vcrelax | conflict
  local d=$1 n=0
  [ -f "$d/01_relax.in" ] && n=$((n+1)); [ -f "$d/01_vcrelax.in" ] && n=$((n+1)); [ -f "$d/01_NONE.json" ] && n=$((n+1))
  if [ "$n" -gt 1 ]; then echo conflict; return; fi
  if [ -f "$d/01_NONE.json" ]; then echo none; elif [ -f "$d/01_relax.in" ]; then echo relax; else echo vcrelax; fi
}
_dos_policy() {    # $1 = 대상 폴더 → nscf_dos | from_gap | conflict
  local d=$1
  if [ -f "$d/04_NONE.json" ]; then
    if [ -f "$d/04_nscf_dos.in" ] || [ ! -f "$d/03_nscf_gap.in" ]; then echo conflict; else echo from_gap; fi
  else echo nscf_dos; fi
}

# ── --selftest (2026-09-18) — **음성 경로 포함**. 양성만 있는 시험은 아무것도 보증 못 한다.
if [ "${1:-}" = "--selftest" ]; then
  _T=$(mktemp -d); trap 'rm -rf "$_T"' EXIT
  _ok=0; _fail=0
  _chk(){ if [ "$1" = "$2" ]; then echo "  ✓ $3"; _ok=$((_ok+1));
          else echo "  ✗ $3  (기대 $2, 얻은 $1)"; _fail=$((_fail+1)); fi; }
  mkdir -p "$_T/big" "$_T/small" "$_T/noin"
  printf '&SYSTEM\n  nat = 80\n  ntyp=3\n/\n' > "$_T/big/01_vcrelax.in"
  printf '&SYSTEM\n  nat=12\n/\n'             > "$_T/small/01_vcrelax.in"
  printf 'MemTotal: 100000000 kB\nMemAvailable: 52428800 kB\n' > "$_T/mem50"
  printf 'MemTotal: 100000000 kB\nMemAvailable:  2097152 kB\n' > "$_T/mem2"
  printf 'MemTotal: 100000000 kB\n'                            > "$_T/memnone"
  _chk "$(_nat_of "$_T/big")"   "80" "nat 을 입력에서 읽는다 (공백 있는 표기)"
  _chk "$(_nat_of "$_T/small")" "12" "nat 을 읽는다 (공백 없는 표기)"
  _chk "$(_nat_of "$_T/noin")"  ""   "[음성] 입력이 없으면 빈 값 — 0 으로 지어내지 않는다"
  SEI_MEMINFO=$_T/mem50 SEI_MIN_AVAIL_GB=8 _mem_preflight big "$_T/big" >/dev/null 2>&1
  _chk "$?" "0" "여유 50 GB ≥ 8 → 통과"
  SEI_MEMINFO=$_T/mem2 SEI_MIN_AVAIL_GB=8 _mem_preflight big "$_T/big" >/dev/null 2>&1
  _chk "$?" "1" "[음성] 여유 2 GB < 8 → 거부 (2026-09-18 gabia 실측 상황)"
  SEI_MEMINFO=$_T/memnone SEI_MIN_AVAIL_GB=8 _mem_preflight big "$_T/big" >/dev/null 2>&1
  _chk "$?" "1" "[음성] MemAvailable 을 못 읽으면 거부 — 모르는 것을 통과로 읽지 않는다"
  SEI_SKIP_MEM_CHECK=1 SEI_MEMINFO=$_T/mem2 _mem_preflight big "$_T/big" >/dev/null 2>&1
  _chk "$?" "0" "우회 플래그는 실제로 우회한다"
  case "$(SEI_MEMINFO=$_T/mem50 _mem_preflight big "$_T/big" 2>&1)" in
    *"80 원자"*) _chk 1 1 "80 원자가 3–32 범위 밖이라고 말한다";;
    *)           _chk 0 1 "80 원자 경고";; esac
  case "$(SEI_MEMINFO=$_T/mem50 _mem_preflight small "$_T/small" 2>&1)" in
    *"밖**이다"*) _chk 0 1 "[음성] 12 원자엔 경고를 안 낸다";;
    *)            _chk 1 1 "[음성] 12 원자엔 경고를 안 낸다";; esac
  # VRAM 양보 (2026-10-27)
  printf '#!/bin/sh\necho 20000\n' > "$_T/nv20k"; printf '#!/bin/sh\necho 3000\n' > "$_T/nv3k"
  printf '#!/bin/sh\nexit 9\n' > "$_T/nvbad"; chmod +x "$_T"/nv*
  SEI_NVSMI=$_T/nv20k SEI_MIN_FREE_MIB=16000 _vram_wait x >/dev/null 2>&1
  _chk "$?" "0" "VRAM 20000 ≥ 16000 → 띄운다"
  SEI_NVSMI=$_T/nv3k SEI_MIN_FREE_MIB=16000 SEI_VRAM_WAIT_S=0 _vram_wait x >/dev/null 2>&1
  _chk "$?" "1" "[음성] VRAM 3000 < 16000 · 기다림 0 → 안 띄운다"
  SEI_NVSMI=$_T/nvbad SEI_MIN_FREE_MIB=16000 _vram_wait x >/dev/null 2>&1
  _chk "$?" "1" "[음성] nvidia-smi 실패 → 안 띄운다 (fail-closed)"
  SEI_NVSMI=$_T/nvbad SEI_MIN_FREE_MIB=0 _vram_wait x >/dev/null 2>&1
  _chk "$?" "0" "SEI_MIN_FREE_MIB=0 이면 검사 끔"
  _st=$(date +%s); SEI_NVSMI=$_T/nv3k SEI_MIN_FREE_MIB=16000 SEI_VRAM_WAIT_S=2 SEI_VRAM_POLL_S=1 \
    _vram_wait x >/dev/null 2>&1; _rc=$?; _el=$(( $(date +%s) - _st ))
  _chk "$_rc:$([ "$_el" -ge 2 ] && echo waited)" "1:waited" "[음성] 모자라면 정말 기다린 뒤 거부"
  # 01 · 04 표지 (2026-12-01) — 표지가 없으면 옛 동작 그대로인지가 먼저다
  for _c in p0 pr pv pb pn pnr q0 qn qnd qnx; do mkdir -p "$_T/$_c"; done
  : > "$_T/pr/01_relax.in"; : > "$_T/pv/01_vcrelax.in"; : > "$_T/pb/01_relax.in"; : > "$_T/pb/01_vcrelax.in"
  : > "$_T/pn/01_NONE.json"; : > "$_T/pnr/01_NONE.json"; : > "$_T/pnr/01_relax.in"
  : > "$_T/qn/04_NONE.json"; : > "$_T/qn/03_nscf_gap.in"
  : > "$_T/qnd/04_NONE.json"; : > "$_T/qnd/03_nscf_gap.in"; : > "$_T/qnd/04_nscf_dos.in"; : > "$_T/qnx/04_NONE.json"
  _chk "$(_relax_policy "$_T/p0")"  "vcrelax"  "표지 없음 · 01 입력 없음 → 옛 동작 (vc-relax 를 찾는다)"
  _chk "$(_relax_policy "$_T/pr")"  "relax"    "01_relax.in → relax (옛 동작)"
  _chk "$(_relax_policy "$_T/pv")"  "vcrelax"  "01_vcrelax.in → vc-relax (옛 동작)"
  _chk "$(_relax_policy "$_T/pb")"  "conflict" "[음성] 01_relax.in + 01_vcrelax.in → 멈춤 (옛 동작)"
  _chk "$(_relax_policy "$_T/pn")"  "none"     "01_NONE.json → 이완 건너뜀"
  _chk "$(_relax_policy "$_T/pnr")" "conflict" "[음성] 01_NONE.json + 01_relax.in → 멈춤 (이완 정책이 둘)"
  _chk "$(_dos_policy "$_T/q0")"    "nscf_dos" "표지 없음 → 04 를 돈다 (옛 동작)"
  _chk "$(_dos_policy "$_T/qn")"    "from_gap" "04_NONE.json + 03 입력 → 05 · 06 은 03 의 파동함수"
  _chk "$(_dos_policy "$_T/qnd")"   "conflict" "[음성] 04_NONE.json + 04_nscf_dos.in → 멈춤"
  _chk "$(_dos_policy "$_T/qnx")"   "conflict" "[음성] 04_NONE.json 인데 03 입력이 없다 → 멈춤"
  echo "selftest $([ "$_fail" = 0 ] && echo PASS || echo FAIL)  ($_ok/$((_ok+_fail)))"
  [ "$_fail" = 0 ]; exit $?
fi

TARGETS=("$@"); [ ${#TARGETS[@]} -eq 0 ] && TARGETS=($(ls "$WORK"))

for t in "${TARGETS[@]}"; do
  d="$WORK/$t"; [ -d "$d" ] || { ts "⛔ 없음: $d"; continue; }
  _take_lock "$t" || continue          # 이 상만 건너뛴다 (2026-09-02)
  ts "═══ $t ═══"
  _mem_preflight "$t" "$d" || continue
  cd "$d" || continue

  # ⛔⛔ 2026-08-12 사고 — Nd PP 를 frozen-4f 로 바꿔 입력을 새로 만들었는데, 옛 .out 이
  #   'JOB DONE' 이라 **전 단계를 건너뛰고 옛 결과(전자 46·spin-polarized)를 판정에 썼다.**
  #   PP·전자수·스핀이 통째로 달랐다. NEB 러너엔 이 가드가 있는데(P0-3) 여기엔 없었다.
  #   → 입력 지문을 옆에 박아 두고, 다르면 **건너뛰지 않고 멈춘다**.
  run(){  # $1=입력 $2=출력 $3=실행파일
    local in=$1 out=$2 exe=${3:-$QE}
    local fp="${in}.sha256" now
    now=$(sha256sum "$in" 2>/dev/null | cut -c1-16)
    if grep -aq "JOB DONE" "$out" 2>/dev/null; then
      if [ ! -f "$fp" ]; then
        # 지문 없는 옛 산출 — 지금 시점 입력으로 박아 둔다(소급 보증은 못 한다)
        echo "$now" > "$fp"
        ts "  ✓ $in 이미 완료  ⚠ 지문 없던 옛 산출 — 지금 입력 기준으로 지문을 박았다"
        return 0
      fi
      if [ "$(cat "$fp")" != "$now" ]; then
        ts "  ⛔ $in 이 **바뀌었는데** 옛 $out 이 있다 (지문 $(cat "$fp") → $now)."
        ts "     옛 결과를 그대로 쓰면 다른 계를 판정하게 된다. 이 조성은 멈춘다."
        ts "     다시 돌리려면:  TAG=$t bash tools/sei/redo_stages.sh 01 02 03 04 05 06"
        return 1
      fi
      ts "  ✓ $in 이미 완료"; return 0
    fi
    # GPU 를 쓰는 pw.x 만 VRAM 을 기다린다 (dos.x · projwfc.x 는 안 본다)
    if [ "$exe" = "$QE" ]; then _vram_wait "$in" || return 1; fi
    ts "  ▶ $in"
    $MPIRUN $MPI_NP $MPI_OVERSUB "$exe" -in "$in" > "$out" 2>&1
    if grep -aq "JOB DONE" "$out"; then
      sha256sum "$in" 2>/dev/null | cut -c1-16 > "${in}.sha256"
      return 0
    fi
    ts "  ✗ $in 실패 — 꼬리:"; tail -6 "$out"; return 1
  }

  # ── P0-2 control (회신 I 실행순서 3) — 이 디렉터리는 control relax **하나만** 돈다.
  #   갭/DOS 체인을 타지 않는다: 묻는 것이 전자구조가 아니라 "공공 없는 pristine 셀에서도
  #   같은 Nd 재배열이 나오는가" 이기 때문이다.
  if [ -f 00_control_relax.in ]; then
    run 00_control_relax.in 00_control_relax.out || continue
    ts "  ✓ control relax 완료 — 대칭 복원 여부는 symmetric_saddle.py --align_check 로 본다"
    continue
  fi

  # ★ 2026-10-27 — 고정셀 태그(분자결정)는 01_relax.in 이다 (build_dft_inputs --fixed_cell).
  #   셀이 안 변하니 relax 출력엔 CELL_PARAMETERS 가 없다 → 좌표만 승계한다.
  #   둘 다 있으면 어느 쪽인지 모른다 — 멈춘다 (생성기는 반대쪽을 지운다).
  #   ★ 2026-12-01 — 01_NONE.json (이완 없음 · 기하가 02 · 03 에 이미 있다) 도 정책 하나로 센다 (_relax_policy).
  _gtargets=""; for _x in 02_scf.in 03_nscf_gap.in 04_nscf_dos.in; do [ -f "$_x" ] && _gtargets="$_gtargets $_x"; done
  case "$(_relax_policy .)" in        # cd "$d" 뒤라 '.' (WORK 가 상대경로여도 옛 판의 [ -f 01_relax.in ] 과 같은 자리)
  conflict)
    ts "  ⛔ 01 정책이 둘 이상 (01_relax.in · 01_vcrelax.in · 01_NONE.json 중 둘 이상) — 셀 정책을 모른다. 이 상은 멈춘다"; continue ;;
  none)
    ts "  ⏭ 01 없음 (01_NONE.json) — 기하는 02 · 03 입력에 이미 있다 · 승계하지 않는다" ;;
  relax)
    run 01_relax.in 01_relax.out || continue
    # shellcheck disable=SC2086
    python3 "$REPO/tools/sei/splice_relaxed.py" --out 01_relax.out --positions_only \
        --targets $_gtargets || { ts "  ✗ 기하 승계 실패"; continue; } ;;
  *)
  run 01_vcrelax.in 01_vcrelax.out || continue
  # ⚠ vc-relax 의 최종 좌표·셀을 scf 이후 입력에 반영해야 한다.
  #   QE 는 vc-relax 뒤 'Begin final coordinates' 블록을 찍는다 — 그걸 스플라이스한다.
  python3 "$REPO/tools/sei/splice_relaxed.py" --out 01_vcrelax.out \
      --targets 02_scf.in 03_nscf_gap.in 04_nscf_dos.in || { ts "  ✗ 기하 승계 실패"; continue; } ;;
  esac

  run 02_scf.in 02_scf.out || continue
  # ⚠ 스핀분극 계는 scf 가 **자기 모멘트를 스스로 찾는데**(smearing), 03 은 fixed 라
  #   tot_magnetization 을 고정해야 한다. 생성기가 가정한 3xN_Nd 와 scf 수렴값이 다르면
  #   전하밀도와 점유수가 어긋나 VBM > CBM 이 나온다 (2026-08-07 nd2o3: gap -6.460 eV).
  python3 "$REPO/tools/sei/sync_magnetization.py" "$d" || ts "  ⚠ 모멘트 동기화 실패"
  # ⛔ 2026-08-11 자체검토 P0-3 — 03 입력이 **없는 게 정상**인 경우가 생겼다:
  #   electronic_class=metal 이면 build_dft_inputs 가 갭 단계를 아예 안 만든다
  #   (금속엔 VBM/CBM 이 없는데 fixed-occ 는 숫자를 내기 때문). 옛 러너는 없는 입력으로
  #   pw.x 를 띄워 실패 → `|| continue` → **04~06 까지 통째로 스킵**했다.
  #   금속은 03 이후(DOS/PDOS)가 전부인데 거기서 끊겼다 = 금속 확인 경로가 막혔다.
  if [ -f 03_nscf_gap.in ]; then
    run 03_nscf_gap.in 03_nscf_gap.out || continue
    python3 "$REPO/tools/sei/extract_gap.py" --nscf 03_nscf_gap.out --tag "$t" \
        --json "$d/gap.json" || ts "  ⚠ 갭 추출 실패"
  else
    ts "  ⏭ 03(갭) 입력 없음 — electronic_class=metal 로 의도된 것인지 확인:"
    [ -f 03_GAP_NOT_APPLICABLE.json ] \
      && { ts "     ✔ 사유 파일 있음 → DOS/PDOS 로 E_F 상태를 본다"; \
           cp 03_GAP_NOT_APPLICABLE.json "$d/gap.json"; } \
      || ts "     ⚠ 사유 파일도 없다 — build_dft_inputs.py 를 다시 돌릴 것"
  fi

  case "$(_dos_policy .)" in
  conflict)
    ts "  ⛔ 04_NONE.json 인데 04_nscf_dos.in 이 있거나 03 (fixed nscf) 입력이 없다 — DOS 를 어느 파동함수로 낼지 모른다. 이 상은 멈춘다"
    continue ;;
  from_gap)
    grep -aq "JOB DONE" 03_nscf_gap.out 2>/dev/null \
      || { ts "  ⛔ 04_NONE.json — 03 (fixed nscf) 이 안 끝났다. 05 · 06 을 띄우지 않는다"; continue; }
    ts "  ⏭ 04 없음 (04_NONE.json) — 05 dos.x · 06 projwfc.x 는 03 (fixed nscf) 의 파동함수를 읽는다" ;;
  *)
    run 04_nscf_dos.in 04_nscf_dos.out || continue ;;
  esac
  run 05_dos.in 05_dos.out "$DOSX" || true
  run 06_projwfc.in 06_projwfc.out "$PROJ" || true
  fails=0
  [ -s "$d/gap.json" ] || { ts "  ⚠ gap.json 없음 — 갭 추출 실패"; fails=$((fails+1)); }
  ls "$d"/*.pdos_atm* >/dev/null 2>&1 || { ts "  ⚠ PDOS 없음 — projwfc 실패"; fails=$((fails+1)); }
  [ "$fails" = 0 ] && ts "  ✅ 완료 → $d" || ts "  ⚠ $fails 개 산출 누락 (위 참조) → $d"
  cd - >/dev/null
done

ts "═══ 결산 ═══"
python3 - "$WORK" <<'PYS'
import glob, json, os, sys
w = sys.argv[1]
rows = []
for j in sorted(glob.glob(os.path.join(w, "*", "gap.json"))):
    d = json.load(open(j)); rows.append(d)
if not rows:
    print("  (아직 gap.json 이 없다)"); raise SystemExit
print(f"  {'상':26s} {'VBM':>8s} {'CBM':>8s} {'gap(eV)':>9s}  판정")
for d in rows:
    # ⚠ P1-7 — metal 은 gap.json 에 vbm/cbm 이 **없다**(NOT_APPLICABLE). 옛 코드는
    #   KeyError 로 죽어 그 WORK 의 **모든** 상에 대한 결산 표가 통째로 날아갔다.
    if not isinstance(d.get('gap'), (int, float)):   # None 도 문자열 sentinel 도 잡는다
        print(f"  {d.get('tag','?'):26s} {'—':>8s} {'—':>8s} {'—':>9s}  "
              f"{d.get('verdict', 'NOT_APPLICABLE')}")
        continue
    print(f"  {d['tag']:26s} {d.get('vbm', float('nan')):8.3f} "
          f"{d.get('cbm', float('nan')):8.3f} {d['gap']:9.3f}  {d['verdict']}")
print("\n  ⚠ PBE 갭은 이 계열에서 30-50% 과소평가된다 — 실험값과 나란히 놓지 말 것.")
print("  ⚠ 갭은 fixed-occ nscf 고유값이다. DOS 문턱 판독 금지.")
PYS
