#!/usr/bin/env bash
# =============================================================================
# test_stage2_gbrlx010r1_block.sh — DEM 03 2단계 010 카드 R1 다시 돌리기 (gbrlx010r1 · 010_0.25_r1 · 3 장 · -t 7-00:00:00) 제출 블록 가짜 HOME 시험
#
#   bash tools/wad/test_stage2_gbrlx010r1_block.sh           # 시험 폴더 확인 + 구조 + 양성 · 음성 + 실제 실행기 종단 (잡 환경 = --export 목록 + SLURM_* 만) · 감시 화면
#   bash tools/wad/test_stage2_gbrlx010r1_block.sh --mutate  # 블록 검사를 한 줄씩 끄고 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="c01 c14" · VERBOSE=1 · SHOW=1 (c14 감시 화면 두 장을 찍는다)
#   R1_DOC=<블록 문서> 면 그 문서의 블록을 돈다 (고치기 전 판으로 빨강 전 확인)
#
# 블록 원문 = kb/projects/dem_req03_gbrlx010r1_submit_block_2026_12_15.md 의 첫 ```bash 울타리 (문서에 하나뿐) 를 그대로 읽는다.
# 공용 부품 = tools/wad/stage2_submit_testkit.sh (진짜 ELF 가짜 pw.x · Slurm --export 흉내 · root 면 setpriv 로 DAC 우회 권한 뺌).
# 시험 폴더 010_0.25_r1 은 임시 저장소 사본에서 만든다 (실제 db/inputs 에는 안 쓴다):
#   010_0.25 입력 → 실제 실행기 (가짜 pw.x · 01 수렴 · 02 EXIT 정지 꼴 = test_rerun_exit_stopped.build) → 회수 꼴 복사 (맨 위 보통 파일만)
#   → 실제 `gb_rigid_separation.py prepare --rerun --tag 02_open_relax`.
# 블록의 EXP_SUMS (자리표시든 채운 값이든) 는 시험 폴더 값으로, 정본 PP 목록 sha256 은 가짜 P/Cl 목록 값으로 바꿔 끼운다.
#
# 가짜: HOME · bare origin (claude/evac-2026-12-16 · 옛 판 → r1 판 두 커밋) · squeue · sinfo · sbatch · sacct ·
#       git (c01f · c02f — 진짜 git 을 감싸 fetch 뒤 그 저장소 FETCH_HEAD 를 옛 판으로 덮는다 · 12-17 리뷰 GM P2-b) · grep (c08h — 큐 이름 grep 만 끝 코드 2 · GM P2-f) ·
#       pw.x (블록 경우 = 진짜 ELF · \$TK_MPI_SO · \$TK_CUDART_SO (호스트에 없을 soname — 리뷰 GL R20) · c26g–i 는 드라이버 libcuda.so.1 에도 링크된 ELF (TK_LD 밖 nodedrv — 로그인 노드엔 없음 흉내) ·
#       시험 폴더의 부모 잡 = bash 가짜 + 가짜 ldd) · mpirun · nvidia-smi · hostname · P/Cl UPF (li/s 는 진짜 UPF) ·
#       링크 HOME (c27 · c27b · c27c — HOME 은 실제 폴더를 가리키는 링크 · ibb 12-15 꼴 · c27d = 그 링크 HOME 끝에 / · c27e = ~/apps 가 다른 곳을 가리키는 중간 링크 — 리뷰 GL R15) ·
#       c27 의 ldd = 시험 ldd 출력의 논리 HOME 을 실제 경로로 바꾸는 가짜 (c27b – c27e 는 시험 ldd · testkit 의 \$TK_LDD)
# 진짜: bash · coreutils · git · ldd · 동적 링커 · sha256sum · awk · python3 · 실행기 run_gb_relax_ibb.sbatch · 런타임 lib · gb_rigid_separation.py · 감시 도구
#
# 못 하는 것: ibb 의 진짜 Slurm (목록 꼴 --export 가 실제로 넘기는 것 · slurmstepd 가 HOME 을 채우는지 · 파티션 한도 출력 꼴 · 대기) ·
#   로그인 노드 · GPU 노드의 진짜 라이브러리 구성 (libcuda.so.1 · gnu12 · RPATH) · 진짜 pw.x · GPU 메모리 ·
#   옛 실행기 (f39bac4b) 로 돈 402147 부모 (02_open_relax.postcheck 없음 · 옛 실행기 증명으로 받는 길은 test_gbrlx010_rerun_e2e.sh ⑧ 이 실물로 본다) — 여기서는
#   지금 실행기로 만든 부모를 쓴다 · 시험 폴더 SHA256SUMS 는 진짜 402147 출력으로 만들 폴더와 값이 다르다 (EXP_SUMS 는 시험 안에서만 바꿔 끼운다) ·
#   ✓ 줄은 libmpi 를 파일 이름만 찍어 (리뷰 GL R15) 어느 경로든 안 나오지만, 블록이 멈출 때 셸 · 도구가 찍는 오류 줄 (cd · sha256sum · git 이 찍는 경로) 은 블록이 안 가린다 ·
#   시험 폴더는 작업 트리의 gb_rigid_separation.py 로 만든다 — 그 파일이 고쳐지는 중이면 시험 폴더 단계에서 멈출 수 있다 (블록 판정과 따로 본다) ·
#   PATH 를 뺀 꼴의 음성은 이 하네스에서 '가짜 nvidia-smi 를 못 찾아 GPU 0 장' 으로 멈춘다 (ibb 에서는 다른 곳에서 멈출 수 있다).
# =============================================================================
set -u
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=${R1_DOC:-$REPO/kb/projects/dem_req03_gbrlx010r1_submit_block_2026_12_15.md}
DOC_V2=$REPO/kb/projects/dem_req03_stage2_submit_blocks_v2_2026_12_15.md
INP=db/inputs/dem_req03_gb_relax_2026_12_08
RAWD=db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147
R1=db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1
PPSRC=$REPO/db/inputs/li2s_neb_cellconv_2026_10_09/pseudo
BR=claude/evac-2026-12-16
PH=FILL_AFTER_PREPARE_RERUN
RUNNER_PIN=a2c302fdae8c3c436003d6e0a587763b05f3c9c079e309bc1f8814563b9fd0f3
MODE=${1:-test}
REAL_GIT=$(command -v git); REAL_GREP=$(command -v grep)
# shellcheck source=tools/wad/stage2_submit_testkit.sh
. "$REPO/tools/wad/stage2_submit_testkit.sh"

BLOCK0=$(awk '/^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 찾았다: $DOC (첫 bash 울타리)"; exit 2; }
EXP0=$(sed -nE 's/^EXP_SUMS=([^;]*);.*/\1/p' <<< "$BLOCK0")
[ -n "$EXP0" ] || { echo "⛔ 블록에 'EXP_SUMS=…;' 줄이 없다"; exit 2; }

T=$(mktemp -d "${TMPDIR:-/tmp}/s2r1.XXXXXX") && [ -d "$T" ] || { echo "⛔ 임시 폴더를 못 만든다 (TMPDIR=${TMPDIR:-/tmp})"; exit 2; }
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || { chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"; }' EXIT
tk_init "$T" || exit 2
PRIV=(${TK_PRIV[@]+"${TK_PRIV[@]}"})
[ ${#PRIV[@]} -gt 0 ] && echo "  (root — 실행기는 setpriv 로 DAC 우회 권한을 빼고 돌린다)"

printf 'fake P UPF r1\n' > "$T/fakeP"; printf 'fake Cl UPF r1\n' > "$T/fakeCl"
FP=$(sha256sum < "$T/fakeP" | cut -c1-64); FC=$(sha256sum < "$T/fakeCl" | cut -c1-64)
REAL_PP_SHA=$(sha256sum < "$REPO/$INP/010_0.25/PSEUDO_SHA256" | cut -c1-64)
REAL_RUNNER_SHA=$(sha256sum < "$REPO/tools/wad/run_gb_relax_ibb.sbatch" | cut -c1-64)
FX=$T/fx

mock_pp_list() {  # $1 = PSEUDO_SHA256 — P/Cl 두 줄만 가짜 UPF 지문으로
  sed -i -e "s/^[0-9a-f]\{64\}  P\.pbe-n-rrkjus_psl\.1\.0\.0\.UPF$/$FP  P.pbe-n-rrkjus_psl.1.0.0.UPF/" \
         -e "s/^[0-9a-f]\{64\}  cl_pbe_v1\.4\.uspp\.F\.UPF$/$FC  cl_pbe_v1.4.uspp.F.UPF/" "$1"
}
fill_pseudo() {  # $1 = 폴더 — li/s 진짜 UPF · P/Cl 가짜
  mkdir -p "$1" && cp "$PPSRC/li_pbe_v1.4.uspp.F.UPF" "$PPSRC/s_pbe_v1.4.uspp.F.UPF" "$1/" \
    && cp "$T/fakeP" "$1/P.pbe-n-rrkjus_psl.1.0.0.UPF" && cp "$T/fakeCl" "$1/cl_pbe_v1.4.uspp.F.UPF"
}
mk_parent_bins() {  # $1 = 폴더 — 시험 폴더의 부모 잡 (402147 꼴 · ALL 로 낸 옛 잡) 전용: 가짜 mpirun · ldd · nvidia-smi (3 장) · squeue · hostname
  mkdir -p "$1/bin" "$1/mpi/lib" "$1/mpi/bin"
  printf '#!/bin/bash\nshift 3\nexec "$@"\n' > "$1/mpi/bin/mpirun"
  : > "$1/mpi/lib/libmpi.so.40"
  printf '#!/bin/bash\necho "\tlibmpi.so.40 => %s/mpi/lib/libmpi.so.40 (0x1)"\n' "$1" > "$1/bin/ldd"
  cat > "$1/bin/nvidia-smi" <<'EOF'
#!/bin/bash
case "$*" in *memory.used*) exit 0;; *index,name*) echo "0, FAKE 3090, 0, 24576 MiB";; *) printf '0\n1\n2\n';; esac
EOF
  printf '#!/bin/bash\nexit 0\n' > "$1/bin/squeue"
  printf '#!/bin/bash\necho fakenode\n' > "$1/bin/hostname"
  chmod +x "$1/bin/"* "$1/mpi/bin/mpirun"
}
gcommit() { git -C "$1" -c user.name=t -c user.email=t@t add -A && git -C "$1" -c user.name=t -c user.email=t@t commit -q -m "$2"; }
reseal() { ( cd "$1" && L=$(awk '{print $2}' SHA256SUMS) && sha256sum $L > SHA256SUMS.n && mv SHA256SUMS.n SHA256SUMS ); }

# ── 시험 폴더: 실제 실행기 (부모 gbrlx010_402147 꼴) → 회수 꼴 → 실제 prepare --rerun ────────────────────────────
FX_PARENT_RC=x; FX_PREP_RC=x
mkfixture() {
  local J=$FX/home/work/ibb_jobs/gbrlx010_402147 x sums pps canon
  mkdir -p "$FX/repo/tools/wad" "$FX/repo/tools/lib" "$FX/repo/tools/electronic" "$FX/repo/$(dirname "$INP")" "$FX/src" "$FX/outs" "$FX/outs_r1" || return 1
  cp "$REPO/tools/wad/gb_rigid_separation.py" "$REPO/tools/wad/test_rerun_exit_stopped.py" "$REPO/tools/wad/run_gb_relax_ibb.sbatch" "$FX/repo/tools/wad/" \
    && cp "$REPO/tools/lib/qe_gpu_runtime.sh" "$FX/repo/tools/lib/" && cp "$REPO/tools/electronic/watch_qe_chain_ibb.sh" "$FX/repo/tools/electronic/" \
    && cp -r "$REPO/$INP" "$FX/repo/$INP" && cp "$REPO/$INP/010_0.25/"* "$FX/src/" || return 1
  mock_pp_list "$FX/src/PSEUDO_SHA256"; fill_pseudo "$FX/home/work/pseudo" || return 1
  ( cd "$FX/home/work/pseudo" && sha256sum -c --quiet "$FX/src/PSEUDO_SHA256" ) || { echo "fixture: 가짜 PP 목록 불일치"; return 1; }
  # 부모 출력 — 01 수렴 · 02 EXIT 정지 (블록 3 다 쓰임 · test_rerun_exit_stopped.build 꼴)
  python3 -B - "$FX/repo/tools/wad" "$FX/src" "$FX/outs" <<'PY' || return 1
import os, sys
sys.path.insert(0, sys.argv[1])
import gb_rigid_separation as g
import test_rerun_exit_stopped as tx
src, outs = sys.argv[2], sys.argv[3]
in1 = open(os.path.join(src, "01_gb_relax.in")).read()
in2 = open(os.path.join(src, "02_open_relax.in")).read()
cell, rows = g._input_cell(in1), g._input_rows(in1)
els, p0 = [e for e, _ in rows], [list(p) for _, p in rows]
p1 = [[x + (0.004 if i == 0 and k == 2 else 0.0) for k, x in enumerate(p)] for i, p in enumerate(p0)]
o1 = g._fake_relax_out(els, [(-3060.10, 0.20, 0.0), (-3060.12, 0.05, 0.0), (-3060.13, 0.01, 0.0)], mid_pos=p1, final_pos=p1,
                       stress=False, cell=cell, init_pos=p0, input_name="01_gb_relax.in")
o1 = o1.replace("     Writing all to output data dir ./tmp/\n", "     Writing all to output data dir ./tmp_01_gb_relax/01_gb_relax.save/\n")
o2 = tx.build(in2)[3]
open(os.path.join(outs, "01_gb_relax.out"), "w").write(o1)
open(os.path.join(outs, "02_open_relax.out"), "w").write(o2)
PY
  mk_parent_bins "$FX"
  cat > "$FX/bin/pw.x" <<EOF
#!/bin/bash
n=\$(basename "\$4" .in); mkdir -p "tmp_\$n"; echo x > "tmp_\$n/wfc"; echo "\$n" >> "$FX/ran.txt"
case \$n in 01_*) printf '0, 15900\n1, 15800\n2, 15850\n' >> gpumem.csv;; *) printf '0, 21500\n1, 21400\n2, 21450\n' >> gpumem.csv;; esac
[ -f "$FX/outs/\$n.out" ] || exit 1
cat "$FX/outs/\$n.out"
EOF
  chmod +x "$FX/bin/pw.x"; : > "$FX/ran.txt"
  sums=$(sha256sum < "$FX/src/SHA256SUMS" | cut -c1-64); pps=$(sha256sum < "$FX/src/PSEUDO_SHA256" | cut -c1-64)
  ( cd "$FX" && env -i PATH="$FX/bin:/usr/bin:/bin" HOME="$FX/home" SLURM_JOB_NAME=gbrlx010 SLURM_JOB_ID=402147 SLURM_CPUS_PER_TASK=12 \
      NGPU=3 SRC="$FX/src" REPO="$FX/repo" PW="$FX/bin/pw.x" EXPECTED_SUMS_SHA256="$sums" EXPECTED_PP_SUMS_SHA256="$pps" \
      ${PRIV[@]+"${PRIV[@]}"} bash "$FX/repo/tools/wad/run_gb_relax_ibb.sbatch" ) > "$FX/parent_runner.log" 2>&1
  FX_PARENT_RC=$?
  # 회수 꼴 — 맨 위 보통 파일만 (tmp_* · pseudo_local 폴더 빼고) · P/Cl 가짜 지문 → 정본 목록 (ibb 에서는 정본 PP 라 실행기가 처음부터 이 값을 쓴다)
  mkdir -p "$FX/repo/$RAWD"
  for x in "$J"/*; do [ -f "$x" ] && cp -p "$x" "$FX/repo/$RAWD/"; done
  cp "$REPO/$INP/010_0.25/PSEUDO_SHA256" "$FX/repo/$RAWD/PSEUDO_SHA256"
  canon=$(sha256sum < "$FX/repo/$RAWD/PSEUDO_SHA256" | cut -c1-64)
  for x in "$FX/repo/$RAWD"/*.receipt "$FX/repo/$RAWD"/*.postcheck; do [ -e "$x" ] && sed -i "s/^PP_SHA256=[0-9a-f]\{64\}$/PP_SHA256=$canon/" "$x"; done
  ( cd "$FX/repo" && GB_RELAX_LEDGER_TEST_ONLY=1 GB_RELAX_LEDGER="$FX/ledger.json" python3 -B tools/wad/gb_rigid_separation.py prepare --rerun --from "$RAWD" --tag 02_open_relax --out "$R1" ) > "$FX/prep.log" 2>&1
  FX_PREP_RC=$?
  [ -f "$FX/repo/$R1/02_open_relax_r1.in" ] || return 0
  # 아이 (r1) 출력 — 수렴 (실행기 종단 · 끝난 감시 화면) · 진행 중 (도는 감시 화면) · 값은 가짜
  python3 -B - "$FX/repo/tools/wad" "$FX/repo/$R1/02_open_relax_r1.in" "$FX/outs_r1" <<'PY' || return 1
import os, sys
sys.path.insert(0, sys.argv[1])
import gb_rigid_separation as g
txt, outs = open(sys.argv[2]).read(), sys.argv[3]
cell, rows = g._input_cell(txt), g._input_rows(txt)
els, p0 = [e for e, _ in rows], [list(p) for _, p in rows]
p1 = [[x + (0.003 if i == 0 and k == 2 else 0.0) for k, x in enumerate(p)] for i, p in enumerate(p0)]
kw = dict(mid_pos=p1, stress=False, cell=cell, init_pos=p0, input_name="02_open_relax_r1.in")
done = g._fake_relax_out(els, [(-3068.86, 0.12, 0.0), (-3068.87, 0.03, 0.0), (-3068.875, 0.008, 0.0)], final_pos=p1,
                         efield=[-0.0011, -0.0012, -0.0012], dipole=[0.0421, 0.0425, 0.0426], **kw)
done = done.replace("     Writing all to output data dir ./tmp/\n",
                    "     Writing all to output data dir ./tmp_02_open_relax_r1/02_open_relax_r1.save/\n")
part = g._fake_relax_out(els, [(-3068.86, 0.12, 0.0), (-3068.87, 0.03, 0.0)], bfgs=False, done=False,
                         efield=[-0.0011, -0.0012], dipole=[0.0421, 0.0425], **kw)
part = part.replace("     Writing all to output data dir ./tmp/\n", "")
open(os.path.join(outs, "02_open_relax_r1.out"), "w").write(done)
open(os.path.join(outs, "02_open_relax_r1.part"), "w").write(part)
PY
}
mkfixture || { echo "⛔ 시험 폴더 생성 실패 (부모 rc=$FX_PARENT_RC · prepare rc=$FX_PREP_RC)"; tail -5 "$FX/prep.log" 2>/dev/null; exit 2; }
[ "$FX_PREP_RC" = 0 ] || { echo "⛔ prepare --rerun 이 시험 부모를 거부했다 (rc=$FX_PREP_RC):"; tail -3 "$FX/prep.log"; exit 2; }
FIX_SUMS=$(sha256sum < "$FX/repo/$R1/SHA256SUMS" | cut -c1-64)

# ── 가짜 origin: 옛 판 (r1 폴더 없음) → r1 판 ───────────────────────────────────────────────────────────────
mkorigin() {
  local S=$T/src; rm -rf "$S"; mkdir -p "$S/tools/wad" "$S/tools/electronic" "$S/tools/lib"
  cp "$REPO/tools/wad/run_gb_relax_ibb.sbatch" "$S/tools/wad/" && cp "$REPO/tools/electronic/watch_qe_chain_ibb.sh" "$S/tools/electronic/" \
    && cp "$REPO/tools/lib/qe_gpu_runtime.sh" "$S/tools/lib/" || return 1
  git -C "$S" init -q -b "$BR" && gcommit "$S" "old (no r1 folder)" || return 1
  mkdir -p "$S/$(dirname "$R1")" && cp -r "$FX/repo/$R1" "$S/$R1" && mock_pp_list "$S/$R1/PSEUDO_SHA256" && gcommit "$S" "r1 folder" || return 1
  git clone -q --bare "$S" "$T/origin.git"
}
mkorigin || { echo "⛔ 가짜 origin 생성 실패"; exit 2; }
OLD=$(git -C "$T/origin.git" rev-parse "$BR~1"); TIP=$(git -C "$T/origin.git" rev-parse "$BR")
MOCK_PP_SHA=$(sha256sum < "$T/src/$R1/PSEUDO_SHA256" | cut -c1-64)
BLOCK=${BLOCK0//"EXP_SUMS=$EXP0;"/"EXP_SUMS=$FIX_SUMS;"}
BLOCK=${BLOCK//"$REAL_PP_SHA"/"$MOCK_PP_SHA"}
ph_block() { printf '%s' "${1//"EXP_SUMS=$FIX_SUMS;"/"EXP_SUMS=$PH;"}"; }

ok=0; bad=0; FAILED=""
want() { [ -z "${ONLY:-}" ] || grep -qw -- "$1" <<< "$ONLY"; }
chk() {
  local n=$1; shift
  if "$@"; then ok=$((ok+1)); else
    bad=$((bad+1)); FAILED="$FAILED $n"; echo "  ✗ $n"
    [ -n "${VERBOSE:-}" ] && [ -f "${CUR:-/x}/out.txt" ] && tail -12 "$CUR/out.txt" | sed 's/^/      │ /'
  fi
}

mk_case() {  # $1 = 이름 · $2 = wt (옛 판 worktree 를 미리) · $3 = HOME 폴더 이름 (쉼표 시험)
  CUR=$T/$1; CH=$CUR/${3:-home}
  chmod -R u+w "$CUR" 2>/dev/null; rm -rf "$CUR"; mkdir -p "$CH/work"
  cp -r "$T/origin.git" "$CUR/origin.git"
  git clone -q "$CUR/origin.git" "$CH/work/Yonghoon-DEM-DFT" 2>/dev/null
  [ "${2:-}" = wt ] && git -C "$CH/work/Yonghoon-DEM-DFT" worktree add -q --detach "$CH/work/wt_gbsep" "$OLD"
  fill_pseudo "$CH/work/pseudo"
  tk_install_qe "$CH" "$CUR/bin" && tk_mock_slurm "$CUR/bin" "$CUR/mock"
  CPATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin"; CLD=$TK_LD
  : > "$CUR/qran.txt"
  # pw.x 가 할 일 — 돈 단계를 qran.txt 에 · 장마다 GPU 메모리 줄 · 시험 폴더의 r1 출력 (수렴 꼴)
  cat > "$CH/apps/qe-7.4.1-gpu/bin/pw.x.sh" <<EOF
n=\$(basename "\$4" .in); mkdir -p "tmp_\$n"; echo x > "tmp_\$n/wfc"; echo "\$n" >> "$CUR/qran.txt"
printf '0, 20100\n1, 19900\n2, 20000\n' >> gpumem.csv
[ -f "$FX/outs_r1/\$n.out" ] || exit 1
cat "$FX/outs_r1/\$n.out"
EOF
}

LAST_RC=0
run_block() {  # $1 = 블록 · CPATH (블록 셸 PATH) · CLD (LD_LIBRARY_PATH · 'unset' = 안 줌) · XENV (더 줄 변수 하나)
  local b=$1; local -a xe=()
  [ "$CLD" = unset ] || xe+=(LD_LIBRARY_PATH="$CLD")
  [ -n "${XENV:-}" ] && xe+=("$XENV")
  ( cd "$CH" && env -i HOME="$CH" USER=tester PATH="$CPATH" LANG=C.UTF-8 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 \
      MOCK_SB_FAIL="${MOCK_SB_FAIL:-0}" MOCK_SB_EMPTY="${MOCK_SB_EMPTY:-0}" MOCK_SB_OUT="${MOCK_SB_OUT:-}" MOCK_SQ_RC="${MOCK_SQ_RC:-}" \
      MOCK_SI_RC="${MOCK_SI_RC:-}" MOCK_SI_EMPTY="${MOCK_SI_EMPTY:-0}" MOCK_SI_OUT="${MOCK_SI_OUT:-}" \
      ${xe[@]+"${xe[@]}"} bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
  LAST_RC=$?
  return $LAST_RC
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
nsb() { wc -l < "$CUR/mock/sbatch_calls" | tr -d ' '; }
last_stage() { [ "$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }
stopped_at() { [ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && ! has "✅ 냈다" && last_stage "$1"; }
W_of() { echo "$CH/work/wt_gbsep"; }
head_is() { [ "$(git -C "$(W_of)" rev-parse HEAD 2>/dev/null)" = "$1" ]; }
no_wt() { [ ! -e "$(W_of)" ]; }
expect_one() {
  local c=$CUR/mock/sbatch_calls
  [ "$(nsb)" = 1 ] || return 1
  ! grep -qE -- '--export=(ALL|NONE)|PROBE=|RUN_DIR=' "$c" &&
  [ "$(cat "$c")" = "--parsable -J gbrlx010r1 --gres=gpu:rtx3090:3 -c 12 -t 7-00:00:00 --export=NGPU=3,SRC=$(W_of)/$R1,REPO=$(W_of),EXPECTED_SUMS_SHA256=$FIX_SUMS,EXPECTED_PP_SUMS_SHA256=$MOCK_PP_SHA,HOME=$CH,PATH=$CPATH,LD_LIBRARY_PATH=$CLD $(W_of)/tools/wad/run_gb_relax_ibb.sbatch" ]
}
submitted() { [ "$LAST_RC" = 0 ] && has "✅ 냈다 (gbrlx010r1 510001)" && ! has "⛔" && expect_one && head_is "$TIP"; }
origin_edit() {  # $1 = 이름 · $2 = 사본 (cwd) 에서 돌릴 명령 — origin 끝 판을 고쳐 push · NH = 고친 SHA256SUMS sha256
  local S=$T/$1s; rm -rf "$S"; git clone -q "$CUR/origin.git" "$S" || return 1
  ( cd "$S" && eval "$2" ) || return 1
  NH=$(sha256sum < "$S/$R1/SHA256SUMS" | cut -c1-64)
  gcommit "$S" "edit $1" && git -C "$S" push -q origin "$BR"
}
run_job() {  # $1 = JOBID · 나머지 = --export 에서 뺄 키 — 블록이 낸 sbatch 인자 그대로 Slurm 흉내 (목록 + SLURM_* 만)
  local id=$1; shift
  : > "$CUR/qran.txt"
  ( cd "$CH" && tk_run_job "$CUR/mock/sbatch_argv.1" "$id" "$CUR/qrun_$id.log" "$@" )
}
run_watch() {  # $1 = JOBID · $2 = 출력 파일 · MOCK_WQ = squeue -j 줄 (없으면 큐에 없음)
  mkdir -p "$CUR/wbin"
  printf '#!/bin/bash\n[ -n "${MOCK_WQ:-}" ] && printf "%%s\\n" "$MOCK_WQ"\nexit 0\n' > "$CUR/wbin/squeue"
  printf '#!/bin/bash\necho "COMPLETED 1-09:12:34 0:0"\n' > "$CUR/wbin/sacct"
  chmod +x "$CUR/wbin/"*
  env -i PATH="$CUR/wbin:/usr/bin:/bin" HOME="$CH" LANG=C.UTF-8 MOCK_WQ="${MOCK_WQ:-}" KIND="입계 이완 R1" VERDICT=gates \
    bash "$(W_of)/tools/electronic/watch_qe_chain_ibb.sh" "$1" > "$2" 2>&1
}
wh() { grep -aqF -- "$2" "$1"; }
ONE_OK="  ✓ 핀 채움 · 큐에 2단계 잡 없음 · 파티션 한도 14-00:00:00 · 잡 환경 쉼표 없음 · ldd not found 0 · libmpi $TK_MPI_SO"   # ① ✓ 줄 — libmpi 는 파일 이름만 (리뷰 GL R15)

c01() { mk_case c01; run_block "${1:-$BLOCK}"
  chk "c01 양성 (worktree 새로) — 냈다 · rc=0 · ⛔ 없음 · sbatch 인자 그대로 (-t 7 일 · HOME · PATH · LD_LIBRARY_PATH) · worktree = 끝 판" submitted
  chk "c01 감시 줄 = watch -n 30 '…' · KIND · VERDICT=gates · \$HOME · JOBID" has "— 감시: watch -n 30 'KIND=\"입계 이완 R1\" VERDICT=gates bash \$HOME/work/wt_gbsep/tools/electronic/watch_qe_chain_ibb.sh 510001'"
  chk "c01 squeue · sinfo 인자 · ✓ 줄 그대로 (ldd not found 0 · libmpi 는 파일 이름만 $TK_MPI_SO — 리뷰 GL R15)" eval '[ "$(cat "$CUR/mock/squeue_calls")" = "-u tester -h -o %j" ] && [ "$(cat "$CUR/mock/sinfo_calls")" = "-h -p rtx3090 -o %l" ] && grep -aqxF -- "$ONE_OK" "$CUR/out.txt" && ! has "$CH/apps"'; }
c02() { mk_case c02 wt; run_block "${1:-$BLOCK}"
  chk "c02 양성 (옛 판의 깨끗한 worktree) — 끝 판으로 옮기고 냈다" submitted; }
c03() { mk_case c03 wt; echo "# dirty" >> "$(W_of)/tools/wad/run_gb_relax_ibb.sbatch"; run_block "${1:-$BLOCK}"
  chk "c03 음성 (worktree 더러움) — ② 멈춤 · sbatch 0 · worktree 옛 판 그대로" eval 'stopped_at "②" && has "커밋 안 된 변경" && [ "$(nsb)" = 0 ] && head_is "$OLD"'; }
c04() { mk_case c04; git -C "$CUR/origin.git" branch -q -m "$BR" other-br; run_block "${1:-$BLOCK}"
  chk "c04 음성 (브랜치 없음) — ② 멈춤 · sbatch 0" eval 'stopped_at "②" && [ "$(nsb)" = 0 ]'; }
c05() { mk_case c05; origin_edit c05 'echo "! changed" >> "$R1/02_open_relax_r1.in" && reseal "$R1"'; run_block "${1:-$BLOCK}"
  chk "c05 음성 (origin 입력 + SHA256SUMS 다시 봉인) — ③ EXP_SUMS 멈춤 · sbatch 0" eval 'stopped_at "③" && [ "$(nsb)" = 0 ]'; }
c05b() { mk_case c05b; origin_edit c05b 'echo "! changed" >> "$R1/02_open_relax_r1.in"'; run_block "${1:-$BLOCK}"
  chk "c05b 음성 (origin 입력만 바뀜 · 봉인 그대로) — ③ SHA256SUMS 대조 멈춤 · sbatch 0" eval 'stopped_at "③" && [ "$(nsb)" = 0 ]'; }
c06() { mk_case c06; echo "bad" >> "$CH/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"; run_block "${1:-$BLOCK}"
  chk "c06 음성 (~/work/pseudo 의 P 바뀜) — ③ 멈춤 · sbatch 0" eval 'stopped_at "③" && [ "$(nsb)" = 0 ]'; }
c07() { mk_case c07; origin_edit c07 'echo "# tampered" >> tools/wad/run_gb_relax_ibb.sbatch'; run_block "${1:-$BLOCK}"
  chk "c07 음성 (origin 실행기 바뀜) — ③ 실행기 핀 멈춤 · sbatch 0" eval 'stopped_at "③" && [ "$(nsb)" = 0 ]'; }
c08() { mk_case c08 wt; printf 'gbthv1\ngbrlx010r1\n' > "$CUR/mock/queue"; run_block "${1:-$BLOCK}"
  chk "c08 음성 (gbrlx010r1 이 이미 큐에) — ① 멈춤 · 이름을 찍음 · sbatch 0 · worktree 안 건드림 (옛 판)" eval 'stopped_at "①" && has "2단계 잡이 큐에 있다 (gbrlx010r1 )" && [ "$(nsb)" = 0 ] && head_is "$OLD"'; }
c08b() { mk_case c08b; echo gbrlx010 > "$CUR/mock/queue"; run_block "${1:-$BLOCK}"
  chk "c08b 음성 (402147 gbrlx010 이 아직 큐에) — ① 멈춤 · sbatch 0 · worktree 안 만듦" eval 'stopped_at "①" && [ "$(nsb)" = 0 ] && no_wt'; }
c08c() { mk_case c08c; echo gbrlx111 > "$CUR/mock/queue"; run_block "${1:-$BLOCK}"
  chk "c08c 음성 (gbrlx111 큐에) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c08d() { mk_case c08d; echo gbrlx110 > "$CUR/mock/queue"; run_block "${1:-$BLOCK}"
  chk "c08d 음성 (gbrlx110 큐에) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c08e() { mk_case c08e; printf 'gbthv1\ndem1_case03\nxgbrlx9\n' > "$CUR/mock/queue"; run_block "${1:-$BLOCK}"
  chk "c08e 양성 (θ V1 gbthv1 · DEM 잡 · 앞머리가 아닌 xgbrlx9 만 큐에) — 냈다" submitted; }
c08f() { mk_case c08f; echo gbrlx111r1 > "$CUR/mock/queue"; run_block "${1:-$BLOCK}"
  chk "c08f 음성 (앞으로의 다시 돌리기 이름 gbrlx111r1 큐에) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c08g() { mk_case c08g; echo r0p010 > "$CUR/mock/queue"; run_block "${1:-$BLOCK}"
  chk "c08g 음성 (R0 탐침 r0p010 큐에 — 같은 worktree 를 핀 없이 읽는다) — ① 멈춤 · sbatch 0 · worktree 안 만듦" eval 'stopped_at "①" && [ "$(nsb)" = 0 ] && no_wt'; }
c09() { mk_case c09; MOCK_SB_FAIL=1 run_block "${1:-$BLOCK}"
  chk "c09 음성 (sbatch 실패) — ④ 멈춤 · 제출 안 함 · sbatch 0" eval 'stopped_at "④" && has "(제출 안 함)" && [ "$(nsb)" = 0 ]'; }
c10() { mk_case c10; MOCK_SB_EMPTY=1 run_block "${1:-$BLOCK}"
  chk "c10 음성 (sbatch 빈 JOBID) — ④ 멈춤 · 접수 여부 미확인" eval 'stopped_at "④" && has "접수 여부 미확인"'; }
c11() { mk_case c11; origin_edit c11 'sed -i "s/^NGPU=3 PER_CARD_GB=16\.94 /NGPU=3 PER_CARD_GB=17.94 /" "$R1/R0.txt" && reseal "$R1"'
  local b=${1:-$BLOCK}; run_block "${b//"EXP_SUMS=$FIX_SUMS;"/"EXP_SUMS=$NH;"}"
  chk "c11 음성 (R0 NGPU=3 값이 부모 어림 16.94 아님 · 봉인 · 핀 맞춤) — ③ R0 멈춤 · sbatch 0" eval 'stopped_at "③" && has "16.94 GB (parent_estimate)" && [ "$(nsb)" = 0 ]'; }
c11b() { mk_case c11b; origin_edit c11b 'sed -i "s/^LIMIT_GB=23$/LIMIT_GB=24/" "$R1/R0.txt" && reseal "$R1"'
  local b=${1:-$BLOCK}; run_block "${b//"EXP_SUMS=$FIX_SUMS;"/"EXP_SUMS=$NH;"}"
  chk "c11b 음성 (LIMIT_GB 24 · 봉인 · 핀 맞춤) — ③ R0 멈춤 · sbatch 0" eval 'stopped_at "③" && has "LIMIT_GB=23 줄이 없다" && [ "$(nsb)" = 0 ]'; }
c11c() { mk_case c11c; origin_edit c11c 'sed -i "s/ · R0_SOURCE=parent_estimate$//" "$R1/R0.txt" && reseal "$R1"'
  local b=${1:-$BLOCK}; run_block "${b//"EXP_SUMS=$FIX_SUMS;"/"EXP_SUMS=$NH;"}"
  chk "c11c 음성 (NGPU=3 줄에 R0_SOURCE=parent_estimate 없음 · 봉인 · 핀 맞춤) — ③ R0 멈춤 · sbatch 0" eval 'stopped_at "③" && has "16.94 GB (parent_estimate)" && [ "$(nsb)" = 0 ]'; }
c12() { mk_case c12; MOCK_SQ_RC=2 run_block "${1:-$BLOCK}"
  chk "c12 음성 (squeue 실패 rc=2) — ① 멈춤 · sbatch 0 · worktree 안 만듦" eval 'stopped_at "①" && has "squeue 조회 실패" && [ "$(nsb)" = 0 ] && no_wt'; }
c13() { mk_case c13
  echo "replaced P" > "$CH/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"
  NP=$(sha256sum < "$CH/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF" | cut -c1-64)
  origin_edit c13 'sed -i "s/^[0-9a-f]\{64\}  P\.pbe-n-rrkjus_psl\.1\.0\.0\.UPF$/$NP  P.pbe-n-rrkjus_psl.1.0.0.UPF/" "$R1/PSEUDO_SHA256"'; run_block "${1:-$BLOCK}"
  chk "c13 음성 (공용 PP + origin PSEUDO_SHA256 같이 바뀜) — ③ 정본 PP 목록 핀 멈춤 · sbatch 0" eval 'stopped_at "③" && [ "$(nsb)" = 0 ]'; }
c14() { mk_case c14; run_block "${1:-$BLOCK}"
  local JD=$CH/work/ibb_jobs/gbrlx010r1_61000 JR=$CH/work/ibb_jobs/gbrlx010r1_61010 q0 qh qp ql q1 q2 q3 q4
  run_job 61000; q0=$?
  chk "c14 종단 양성 (블록이 낸 sbatch 인자 그대로 · 잡 환경 = --export 목록 + SLURM_* 만) — 실행기 rc=0 · pw.x 1 회 = 02_open_relax_r1 만 · 영수증 · done RC=0" \
    eval '[ "$q0" = 0 ] && [ "$(cat "$CUR/qran.txt")" = 02_open_relax_r1 ] && grep -qx "RC=0" "$JD/02_open_relax_r1.receipt" && grep -q "^RC=0 " "$JD/done.txt"'
  chk "c14 잡 전용 새 폴더 gbrlx010r1_<JOBID> · 단계 입력 02_open_relax_r1.in 하나 · 01 흔적 없음 · node.txt GPU 3 장 · CPU 12" \
    eval '[ "$(cd "$JD" && ls -d [0-9][0-9]_*.in)" = 02_open_relax_r1.in ] && ! ls "$JD" | grep -q "^01_" && [ "$(ls "$CH/work/ibb_jobs")" = gbrlx010r1_61000 ] && [ "$(grep -c "FAKE RTX 3090" "$JD/node.txt")" = 3 ] && grep -q "CPU 12 " "$JD/node.txt"'
  chk "c14 R0 게이트 통과 (부모 어림 16.94 ≤ 23 · BASIS 에 R0_SOURCE=parent_estimate)" \
    eval 'grep -q "^NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=.*R0_SOURCE=parent_estimate$" "$JD/r0_gate.txt" && [ "$(wc -l < "$JD/r0_gate.txt")" = 1 ]'
  chk "c14 읽기 전용 pseudo_local (폴더 0500 · 파일 0444)" \
    eval '[ "$(stat -c %a "$JD/pseudo_local")" = 500 ] && [ "$(stat -c %a "$JD/pseudo_local/P.pbe-n-rrkjus_psl.1.0.0.UPF")" = 444 ]'
  chk "c14 실행기 런타임 = 잡이 받은 LD_LIBRARY_PATH 로 ldd → libmpi (fakempi) · mpirun 그 옆 · PW = 기본값 (블록은 PW 를 안 넘김)" \
    eval 'grep -qF "[qe_gpu] MPI 를 바이너리에서 읽었다: $CH/apps/fakempi/lib/$TK_MPI_SO" "$CUR/qrun_61000.log" && grep -qF "mpirun=$CH/apps/fakempi/bin/mpirun" "$CUR/qrun_61000.log" && ! grep -q "PW=" "$CUR/mock/sbatch_calls"'
  run_watch 61000 "$CUR/watch_end.txt"
  chk "c14 감시 (끝) — 머리 KIND · 02_open_relax_r1[끝] · 판정 1/1 ✅ · R0 통과 · 01 안 나옴" \
    eval 'wh "$CUR/watch_end.txt" "══ 입계 이완 R1 · 잡 61000 · " && wh "$CUR/watch_end.txt" "02_open_relax_r1[끝]" && wh "$CUR/watch_end.txt" "판정   단계 수렴 (카드 R1 꼴) 1/1 ✅ · R0 통과" && wh "$CUR/watch_end.txt" "R0     NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과" && ! wh "$CUR/watch_end.txt" "01_gb_relax"'
  # 도는 중 화면 — 같은 폴더를 61010 으로 베껴 출력을 반쯤 · 끝 표지를 뺀다
  cp -r "$JD" "$JR"; chmod -R u+w "$JR"
  rm -f "$JR/done.txt" "$JR/02_open_relax_r1.receipt"; cp "$FX/outs_r1/02_open_relax_r1.part" "$JR/02_open_relax_r1.out"
  MOCK_WQ="gbrlx010r1 RUNNING · 경과 1-02:03:04 / 한도 7-00:00:00 · gpu03" run_watch 61010 "$CUR/watch_run.txt"
  chk "c14 감시 (도는 중) — 02_open_relax_r1[진행] · Slurm 줄 (한도 7-00:00:00) · 01 안 나옴 · 판정 없음" \
    eval 'wh "$CUR/watch_run.txt" "02_open_relax_r1[진행]" && wh "$CUR/watch_run.txt" "Slurm  gbrlx010r1 RUNNING · 경과 1-02:03:04 / 한도 7-00:00:00" && ! wh "$CUR/watch_run.txt" "01_gb_relax" && ! wh "$CUR/watch_run.txt" "✅"'
  if [ -n "${SHOW:-}" ]; then echo "  ── 감시 (도는 중)"; sed 's/^/  │ /' "$CUR/watch_run.txt"; echo "  ── 감시 (끝)"; sed 's/^/  │ /' "$CUR/watch_end.txt"; fi
  # 잡 환경 셋 중 하나가 빠진 꼴 — 실행기가 멈추고 pw.x 0 회 (하네스가 이 셋을 잡에 새지 않는다는 증거이기도 하다)
  run_job 61011 HOME; qh=$?
  chk "c14 음성 (--export 에 HOME 없는 꼴) — 실행기가 HOME unbound 로 바로 멈춤 · 잡 폴더 없음 · pw.x 0 회" \
    eval '[ "$qh" != 0 ] && grep -q "HOME: unbound variable" "$CUR/qrun_61011.log" && [ ! -s "$CUR/qran.txt" ] && [ ! -e "$CH/work/ibb_jobs/gbrlx010r1_61011" ]'
  run_job 61012 PATH; qp=$?
  chk "c14 음성 (PATH 없는 꼴) — 실행기 rc=2 (이 하네스: 가짜 nvidia-smi 를 못 찾아 GPU 0 장) · pw.x 0 회" \
    eval '[ "$qp" = 2 ] && grep -q "보이는 GPU 0 장" "$CH/work/ibb_jobs/gbrlx010r1_61012/STOPPED.txt" && [ ! -s "$CUR/qran.txt" ]'
  run_job 61013 LD_LIBRARY_PATH; ql=$?
  chk "c14 음성 (LD_LIBRARY_PATH 없는 꼴) — 실행기 런타임 (ldd) 이 libmpi 를 못 풀어 rc=2 · pw.x 0 회" \
    eval '[ "$ql" = 2 ] && grep -q "QE GPU 런타임 (ldd)" "$CH/work/ibb_jobs/gbrlx010r1_61013/STOPPED.txt" && [ ! -s "$CUR/qran.txt" ]'
  # 핀 하나 빠짐 → rc=3 · pw.x 0 회
  run_job 61003 EXPECTED_SUMS_SHA256; q3=$?
  chk "c14 음성 (EXPECTED_SUMS_SHA256 빠짐) — 실행기 rc=3 · pw.x 0 회" eval '[ "$q3" = 3 ] && [ ! -s "$CUR/qran.txt" ]'
  run_job 61004 EXPECTED_PP_SUMS_SHA256; q4=$?
  chk "c14 음성 (EXPECTED_PP_SUMS_SHA256 빠짐) — 실행기 rc=3 · pw.x 0 회" eval '[ "$q4" = 3 ] && [ ! -s "$CUR/qran.txt" ]'
  # 대기 중 입력 + SHA256SUMS 다시 봉인 → rc=3 · pw.x 0 회
  printf '! queue wait tamper\n' >> "$(W_of)/$R1/02_open_relax_r1.in"; reseal "$(W_of)/$R1"
  run_job 61001; q1=$?
  chk "c14 음성 (대기 중 입력 + SHA256SUMS 같이 바뀜) — 실행기 rc=3 · pw.x 0 회" \
    eval '[ "$q1" = 3 ] && [ ! -s "$CUR/qran.txt" ] && grep -q "EXPECTED_SUMS_SHA256" "$CH/work/ibb_jobs/gbrlx010r1_61001/STOPPED.txt"'
  # 되돌린 뒤 대기 중 공용 PP + PSEUDO_SHA256 같이 바뀜 → rc=3 · pw.x 0 회
  git -C "$(W_of)" checkout -q -- .
  printf 'queue wait pp\n' > "$CH/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"
  NP=$(sha256sum < "$CH/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF" | cut -c1-64)
  sed -i "s/^[0-9a-f]\{64\}  P\.pbe-n-rrkjus_psl\.1\.0\.0\.UPF$/$NP  P.pbe-n-rrkjus_psl.1.0.0.UPF/" "$(W_of)/$R1/PSEUDO_SHA256"
  run_job 61002; q2=$?
  chk "c14 음성 (대기 중 PP + PSEUDO_SHA256 같이 바뀜) — 실행기 rc=3 · pw.x 0 회" \
    eval '[ "$q2" = 3 ] && [ ! -s "$CUR/qran.txt" ] && grep -q "EXPECTED_PP_SUMS_SHA256" "$CH/work/ibb_jobs/gbrlx010r1_61002/STOPPED.txt"'; }
c15() { mk_case c15; MOCK_SB_OUT=malformed run_block "${1:-$BLOCK}"
  chk "c15 음성 (sbatch 응답 malformed) — ④ 멈춤 · 접수 여부 미확인 ('제출 안 함' 단정 안 함)" eval 'stopped_at "④" && has "sbatch 응답 비정상" && has "접수 여부 미확인" && ! has "제출 안 함"'; }
c16() { mk_case c16; MOCK_SB_OUT="510001;cluster" run_block "${1:-$BLOCK}"
  chk "c16 양성 (--parsable 510001;cluster → 510001) — 냈다 · 클러스터 이름 뺌" eval 'submitted && has "watch_qe_chain_ibb.sh 510001'\''" && ! has "510001;cluster"'; }
c17() { mk_case c17 wt; local b=${1:-$BLOCK}; run_block "$(ph_block "$b")"
  chk "c17 음성 (EXP_SUMS 자리표시 그대로) — ① 멈춤 · 큐도 안 봄 · worktree 옛 판 그대로 · sbatch 0" \
    eval 'stopped_at "①" && has "자리표시" && [ ! -s "$CUR/mock/squeue_calls" ] && head_is "$OLD" && [ "$(nsb)" = 0 ]'; }
c18() { mk_case c18; MOCK_SI_OUT=6-00:00:00 run_block "${1:-$BLOCK}"
  chk "c18 음성 (파티션 한도 6-00:00:00) — ① 멈춤 · worktree 안 만듦 · sbatch 0" eval 'stopped_at "①" && has "한도 '\''6-00:00:00'\'' 가 7-00:00:00 보다 짧거나" && no_wt && [ "$(nsb)" = 0 ]'; }
c19() { mk_case c19; MOCK_SI_RC=1 run_block "${1:-$BLOCK}"
  chk "c19 음성 (sinfo 실패 rc=1) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && has "sinfo 조회 실패" && [ "$(nsb)" = 0 ]'; }
c20() { mk_case c20; MOCK_SI_EMPTY=1 run_block "${1:-$BLOCK}"
  chk "c20 음성 (sinfo 빈 출력 · 파티션 없음) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && has "짧거나 못 읽는다" && [ "$(nsb)" = 0 ]'; }
c21() { mk_case c21; MOCK_SI_OUT=n/a run_block "${1:-$BLOCK}"
  chk "c21 음성 (sinfo n/a) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c21b() { mk_case c21b; MOCK_SI_OUT=10080 run_block "${1:-$BLOCK}"
  chk "c21b 음성 (모르는 꼴 10080 — 분일 수도 · 해석 안 함) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c22() { mk_case c22; MOCK_SI_OUT=infinite run_block "${1:-$BLOCK}"
  chk "c22 양성 (파티션 한도 infinite) — 냈다" submitted; }
c22b() { mk_case c22b; MOCK_SI_OUT=$'14-00:00:00\n6-00:00:00' run_block "${1:-$BLOCK}"
  chk "c22b 음성 (두 줄 중 하나 6 일) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c23() { mk_case c23; MOCK_SI_OUT=7-00:00:00 run_block "${1:-$BLOCK}"
  chk "c23 양성 (경계 7-00:00:00) — 냈다" submitted; }
c23b() { mk_case c23b; MOCK_SI_OUT=6-23:59:59 run_block "${1:-$BLOCK}"
  chk "c23b 음성 (경계 아래 6-23:59:59) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c24() { mk_case c24
  origin_edit c24 'cp "$R1/02_open_relax_r1.in" "$R1/03_extra.in" && printf "%s  03_extra.in\n" "$(sha256sum < "$R1/03_extra.in" | cut -c1-64)" >> "$R1/SHA256SUMS"'
  local b=${1:-$BLOCK}; run_block "${b//"EXP_SUMS=$FIX_SUMS;"/"EXP_SUMS=$NH;"}"
  chk "c24 음성 (봉인 단계 둘 · 핀 맞춤) — ③ 단계 하나 검사 멈춤 · sbatch 0" eval 'stopped_at "③" && has "단계가 02_open_relax_r1.in 하나가 아니다" && [ "$(nsb)" = 0 ]'; }
c24b() { mk_case c24b
  origin_edit c24b 'mv "$R1/02_open_relax_r1.in" "$R1/02_open_relax.in" && sed -i "s/  02_open_relax_r1\.in$/  02_open_relax.in/" "$R1/SHA256SUMS"'
  local b=${1:-$BLOCK}; run_block "${b//"EXP_SUMS=$FIX_SUMS;"/"EXP_SUMS=$NH;"}"
  chk "c24b 음성 (봉인 단계 하나지만 02_open_relax.in · 핀 맞춤) — ③ 멈춤 · sbatch 0" eval 'stopped_at "③" && has "단계가 02_open_relax_r1.in 하나가 아니다" && [ "$(nsb)" = 0 ]'; }
c25() { mk_case c25 wt; CPATH="$CPATH:/opt/a,b"; run_block "${1:-$BLOCK}"
  chk "c25 음성 (PATH 에 쉼표) — ① 멈춤 · 변수 이름 PATH 만 찍음 · sbatch 0 · worktree 안 건드림" eval 'stopped_at "①" && has "잡에 넘길 변수에 쉼표가 있다 ( PATH )" && ! has "/opt/a" && [ "$(nsb)" = 0 ] && head_is "$OLD"'; }
c25b() { mk_case c25b; CLD="$CLD:/opt/x,y"; run_block "${1:-$BLOCK}"
  chk "c25b 음성 (LD_LIBRARY_PATH 에 쉼표) — ① 멈춤 · LD_LIBRARY_PATH · sbatch 0 · worktree 안 만듦" eval 'stopped_at "①" && has "쉼표가 있다 ( LD_LIBRARY_PATH )" && [ "$(nsb)" = 0 ] && no_wt'; }
c25c() { mk_case c25c "" "ho,me"; CLD=$TK_DIR/lib; run_block "${1:-$BLOCK}"   # LD 는 쉼표 없는 곳 (빌드 폴더) — HOME 하나만 쉼표
  chk "c25c 음성 (HOME 에만 쉼표) — ① 멈춤 · HOME 만 찍음 · sbatch 0 · worktree 안 만듦" eval 'stopped_at "①" && has "쉼표가 있다 ( HOME )" && [ "$(nsb)" = 0 ] && no_wt'; }
c26() { mk_case c26 wt; CLD=$CH/apps/fakempi/lib; run_block "${1:-$BLOCK}"
  chk "c26 음성 (LD 에 cudart 폴더 없음 · 진짜 ldd 'not found') — ① 멈춤 · 라이브러리 이름 $TK_CUDART_SO · sbatch 0 · worktree 안 건드림" \
    eval 'stopped_at "①" && has "pw.x 라이브러리를 못 찾는다: $TK_CUDART_SO —" && [ "$(nsb)" = 0 ] && head_is "$OLD"'; }
c26b() { mk_case c26b; CLD=unset; run_block "${1:-$BLOCK}"
  chk "c26b 음성 (LD_LIBRARY_PATH 없음) — ① 멈춤 · $TK_MPI_SO $TK_CUDART_SO 둘 다 · sbatch 0" \
    eval 'stopped_at "①" && has "pw.x 라이브러리를 못 찾는다: $TK_MPI_SO $TK_CUDART_SO —" && [ "$(nsb)" = 0 ]'; }
c26c() { mk_case c26c; rm -f "$CH/apps/qe-7.4.1-gpu/bin/pw.x"; run_block "${1:-$BLOCK}"
  chk "c26c 음성 (pw.x 없음) — ① 멈춤 · ldd 가 못 읽는다 · sbatch 0" eval 'stopped_at "①" && has "ldd 가 pw.x 를 못 읽는다" && [ "$(nsb)" = 0 ]'; }
c26d() { mk_case c26d; cp "$TK_DIR/pw_nompi.x" "$CH/apps/qe-7.4.1-gpu/bin/pw.x"; run_block "${1:-$BLOCK}"
  chk "c26d 음성 (libmpi 에 링크 안 된 pw.x) — ① 멈춤 · libmpi 가 안 풀린다 · sbatch 0" eval 'stopped_at "①" && has "ldd 에 libmpi 가 안 풀린다" && [ "$(nsb)" = 0 ]'; }
c26f() { mk_case c26f; CLD=$CH/apps/fakempi/lib; XENV="LD_PRELOAD=$CH/apps/fakecuda/lib/$TK_CUDART_SO" run_block "${1:-$BLOCK}"
  chk "c26f 음성 (블록 셸에만 있는 LD_PRELOAD 가 cudart 를 채워 줌 — 잡에는 안 넘어감) — env -i 라서 ① 멈춤 · sbatch 0" \
    eval 'stopped_at "①" && has "pw.x 라이브러리를 못 찾는다: $TK_CUDART_SO —" && [ "$(nsb)" = 0 ]'; }
# libcuda.so.1 (GPU 드라이버) 예외 — 111 · 110 블록 v2 와 같은 줄 · 같은 경우 (test_stage2_submit_blocks_v2.sh c26g–i)
c26g() { mk_case c26g; cp "$TK_DIR/pw_drv.x" "$CH/apps/qe-7.4.1-gpu/bin/pw.x"; run_block "${1:-$BLOCK}"
  chk "c26g 양성 (드라이버에도 링크된 pw.x · 로그인 노드에 libcuda.so.1 없음 — 진짜 ldd 의 not found 는 그것 하나) — 냈다 · ✓ 줄에 'libcuda.so.1 빼고'" \
    eval 'submitted && has "ldd not found 0 (libcuda.so.1 빼고 — 로그인 노드에 GPU 드라이버가 없다"'; }
c26h() { mk_case c26h wt; cp "$TK_DIR/pw_drv.x" "$CH/apps/qe-7.4.1-gpu/bin/pw.x"; CLD=$CH/apps/fakempi/lib; run_block "${1:-$BLOCK}"
  chk "c26h 음성 (드라이버 pw.x · LD 에 cudart 폴더도 없음) — ① 멈춤 · 멈춤 줄엔 $TK_CUDART_SO 만 (libcuda.so.1 안 찍음) · sbatch 0 · worktree 안 건드림" \
    eval 'stopped_at "①" && has "pw.x 라이브러리를 못 찾는다: $TK_CUDART_SO —" && ! has "libcuda.so.1" && [ "$(nsb)" = 0 ] && head_is "$OLD"'; }
c26i() { mk_case c26i; cp "$TK_DIR/pw_drv.x" "$CH/apps/qe-7.4.1-gpu/bin/pw.x"; CLD="$TK_LD:$TK_DRV_LD"; run_block "${1:-$BLOCK}"
  chk "c26i 양성 (드라이버 pw.x · 드라이버가 풀리는 셸) — 냈다 · ✓ 줄에 '빼고' 없음 (not found 0 그대로)" \
    eval 'submitted && has "ldd not found 0 · libmpi" && ! has "빼고"'; }
# 링크 HOME (ibb 12-15: HOME 이 링크라 111 블록 ① 이 libmpi 를 계정 이름이 든 실제 경로로 찍었다) — ① ✓ 줄은 libmpi 를 파일 이름만 찍는다 (리뷰 GL R15 · A-P3-2:
#   12-15 밤 판은 $HOME 과 실제 경로 (cd ~ && pwd -P) 를 ~ 로 줄였는데, HOME 끝 / (c27d) · 중간 폴더 링크 (c27e) 에서 그대로 찍었다) — 111 · 110 블록 v2 시험 c28 – c28e 와 같은 경우
#   mk_case 는 실제 폴더 (data/zz_acct_…) 에 HOME 을 차리고, 여기서 그 폴더를 가리키는 링크 $CUR/home 을 HOME 으로 쓴다 (블록 · sbatch 인자 · worktree 는 다 논리 경로)
link_home() { PHY=$(cd "$CH" && pwd -P) && ln -s "$PHY" "$CUR/home" && CH=$CUR/home && [ -L "$CH" ] && [ "$(cd "$CH" && pwd -P)" = "$PHY" ] && [ "$CH" != "$PHY" ]; }
no_leak() {  # ① ✓ 줄 전체가 그대로 (libmpi 파일 이름으로 끝남) · 실제 경로 · 그 폴더 이름 · 논리 HOME (끝 / 빼고) · 시험 임시 폴더 경로가 출력 어디에도 없다
  grep -aqxF -- "$ONE_OK" "$CUR/out.txt" && ! grep -aqF -- "$PHY" "$CUR/out.txt" && ! grep -aqF -- zz_acct "$CUR/out.txt" && ! grep -aqF -- "${CH%/}/" "$CUR/out.txt" && ! grep -aqF -- "$T/" "$CUR/out.txt"; }
c27() { mk_case c27 "" data/zz_acct_c27; link_home || { chk "c27 링크 HOME 차림" false; return; }
  CLD="$CH/apps/fakempi/lib:$CH/apps/fakecuda/lib"   # 셸의 LD 는 논리 경로 — 가짜 ldd 가 (시험 ldd 출력의) 논리 HOME 을 실제 경로로 바꾼다
  printf '#!/bin/bash\no=$(%q "$@" 2>&1); r=$?\nprintf "%%s\\n" "$o" | sed "s#%s/#%s/#g"\nexit $r\n' "$TK_LDD" "$CH" "$PHY" > "$CUR/bin/ldd" && chmod +x "$CUR/bin/ldd"
  chk "c27 시험 자체 — 블록 셸 (env -i 셋) 의 ldd 가 libmpi 를 실제 경로로 준다 (가림 전 값 · 논리 경로 없음)" eval '
    o=$(env -i HOME="$CH" PATH="$CPATH" LD_LIBRARY_PATH="$CLD" ldd "$CH/apps/qe-7.4.1-gpu/bin/pw.x" 2>&1) && grep -qF "$TK_MPI_SO => $PHY/apps/fakempi/lib/$TK_MPI_SO" <<< "$o" && ! grep -qF "$CH/" <<< "$o"'
  run_block "${1:-$BLOCK}"
  chk "c27 양성 (링크 HOME · 가짜 ldd 가 libmpi 를 실제 경로로) — 냈다 · ① ✓ 줄 libmpi $TK_MPI_SO · 출력 어디에도 실제 경로 · 그 폴더 이름 · 논리 HOME 없음" \
    eval 'submitted && no_leak'; }
c27b() { mk_case c27b "" data/zz_acct_c27b; link_home || { chk "c27b 링크 HOME 차림" false; return; }
  CLD="$PHY/apps/fakempi/lib:$PHY/apps/fakecuda/lib"   # 셸의 LD 가 실제 경로 (모듈 · 빌드 폴더에서 적은 꼴) — 시험 ldd 가 그 경로를 그대로 찍는다
  run_block "${1:-$BLOCK}"
  chk "c27b 양성 (링크 HOME · LD 가 실제 경로 · 시험 ldd) — 냈다 · ① ✓ 줄 libmpi $TK_MPI_SO · 출력 어디에도 실제 경로 · 그 폴더 이름 · 논리 HOME 없음" \
    eval 'submitted && no_leak'; }
c27c() { mk_case c27c "" data/zz_acct_c27c; link_home || { chk "c27c 링크 HOME 차림" false; return; }
  CLD="$CH/apps/fakempi/lib:$CH/apps/fakecuda/lib"   # 셸의 LD 가 논리 경로 — 시험 ldd 가 논리 경로를 찍는다
  run_block "${1:-$BLOCK}"
  chk "c27c 양성 (링크 HOME · LD 가 논리 경로 · 시험 ldd) — 냈다 · ① ✓ 줄 libmpi $TK_MPI_SO · 출력 어디에도 논리 HOME · 실제 경로 없음" \
    eval 'submitted && no_leak'; }
c27d() { mk_case c27d "" data/zz_acct_c27d; link_home || { chk "c27d 링크 HOME 차림" false; return; }
  CH=$CH/   # HOME 끝에 / (리뷰 GL R15 · A-P3-2) — 셸의 LD 는 / 없는 논리 경로 (모듈 · 프로필이 적은 꼴) · 12-15 밤 판은 "$HOME"/* 가 안 맞아 논리 경로를 그대로 찍었다
  CLD="${CH%/}/apps/fakempi/lib:${CH%/}/apps/fakecuda/lib"
  run_block "${1:-$BLOCK}"
  chk "c27d 양성 (링크 HOME 끝에 / · LD 는 / 없는 논리 경로 · 시험 ldd) — 냈다 · ① ✓ 줄 libmpi $TK_MPI_SO · 출력 어디에도 논리 HOME · 실제 경로 없음" \
    eval 'submitted && no_leak'; }
c27e() { mk_case c27e; mkdir -p "$CUR/data/zz_acct_c27e" && PHY=$(cd "$CUR/data/zz_acct_c27e" && pwd -P) && mv "$CH/apps" "$PHY/apps" && ln -s "$PHY/apps" "$CH/apps" \
    && [ -L "$CH/apps" ] && [ "$(cd "$CH/apps" && pwd -P)" = "$PHY/apps" ] || { chk "c27e 중간 링크 차림" false; return; }
  CLD="$PHY/apps/fakempi/lib:$PHY/apps/fakecuda/lib"   # HOME 은 보통 폴더 · ~/apps 가 다른 곳 (data/zz_acct_…) 을 가리키는 링크 · 셸의 LD 는 실제 경로 — 12-15 밤 판의 가림 ($HOME · pwd -P) 둘 다 안 맞던 꼴 (리뷰 GL R15)
  run_block "${1:-$BLOCK}"
  chk "c27e 양성 (중간 폴더 링크 · LD 가 실제 경로 · 시험 ldd) — 냈다 · ① ✓ 줄 libmpi $TK_MPI_SO · 출력 어디에도 실제 경로 · 그 폴더 이름 · HOME 없음" \
    eval 'submitted && no_leak'; }

fake_fetch_head() {  # $1 = 남의 커밋 — 진짜 fetch 뒤 그 저장소 (worktree) 의 FETCH_HEAD 를 덮는다 (다른 세션이 같은 저장소에서 fetch 한 꼴 · 리뷰 GM P2-b)
  cat > "$CUR/bin/git" <<EOF
#!/bin/bash
case " \$* " in *" fetch "*) "$REAL_GIT" "\$@" || exit \$?; printf '%s\t\tbranch foreign\n' "$1" > "\$("$REAL_GIT" -C "\$2" rev-parse --absolute-git-dir)/FETCH_HEAD"; exit 0;; esac
exec "$REAL_GIT" "\$@"
EOF
  chmod +x "$CUR/bin/git"; }
c01f() { mk_case "c01f"; fake_fetch_head "$OLD"; run_block "${1:-$BLOCK}"
  chk "c01f 양성 (GM P2-b · worktree 새로 · fetch 직후 다른 세션이 FETCH_HEAD 를 옛 판으로 덮음) — 이 세션 전용 ref 의 끝 판으로 냈다" submitted; }
c02f() { mk_case "c02f" wt; fake_fetch_head "$OLD"; run_block "${1:-$BLOCK}"
  chk "c02f 양성 (GM P2-b · 옛 판 worktree · FETCH_HEAD 를 옛 판으로 덮음) — 끝 판으로 옮기고 냈다" submitted; }
c08h() { mk_case "c08h"; echo gbrlx111 > "$CUR/mock/queue"
  printf '#!/bin/bash\ncase "$*" in *"(gbrlx|r0p)"*) exit 2;; esac\nexec %q "$@"\n' "$REAL_GREP" > "$CUR/bin/grep" && chmod +x "$CUR/bin/grep"; run_block "${1:-$BLOCK}"
  chk "c08h 음성 (GM P2-f — 큐에 gbrlx111 · 큐 이름 grep 이 깨짐 rc 2 · 전 판은 '없음' 으로 읽고 냈다) — ① 멈춤 · sbatch 0 · worktree 안 만듦" eval 'stopped_at "①" && has "2단계 잡이 큐에 있다" && [ "$(nsb)" = 0 ] && no_wt'; }

CASES="c01 c02 c03 c04 c05 c05b c06 c07 c08 c08b c08c c08d c08e c08f c08g c08h c01f c02f c09 c10 c11 c11b c11c c12 c13 c14 c15 c16 c17 c18 c19 c20 c21 c21b c22 c22b c23 c23b c24 c24b c25 c25b c25c c26 c26b c26c c26d c26f c26g c26h c26i c27 c27b c27c c27d c27e"

# 12-17 리뷰 GM 변이 · 구조 원문 — P2-f 큐 (bash 무늬 · 조회에 성공한 목록만 · grep 은 이름 찍기에만) · P2-b 판 받기 (이 세션 전용 ref → SHA 고정 · 공용 FETCH_HEAD 안 씀)
IFS= read -r QUEUE_OLD <<'EOF'
 && { ! printf '%s\n' "$SQ" | grep -qE '^(gbrlx|r0p)' || { echo "⛔ 2단계 잡이 큐에 있다 ($(printf '%s\n' "$SQ" | grep -E '^(gbrlx|r0p)' | tr '\n' ' ')) — 한 번에 하나 · 그 잡이 빠진 뒤 다시 붙인다"; false; }; } \
EOF
IFS= read -r FETCH_NOW1 <<'EOF'
 && FR=refs/gbfetch/s$$-$RANDOM && { if git -C "$W" rev-parse --git-dir >/dev/null 2>&1; then GR=$W; else GR=$MAIN; fi; } && git -C "$GR" fetch -q origin "+refs/heads/$B:$FR" && REV=$(git -C "$GR" rev-parse --verify -q "$FR^{commit}") && git -C "$GR" update-ref -d "$FR" \
EOF
IFS= read -r FETCH_NOW2 <<'EOF'
 && { if [ "$GR" = "$W" ]; then git -C "$W" checkout -q --detach "$REV"; else git -C "$MAIN" worktree add -q --detach "$W" "$REV"; fi; } \
EOF
IFS= read -r FETCH_OLD <<'EOF'
 && { if git -C "$W" rev-parse --git-dir >/dev/null 2>&1; then git -C "$W" fetch -q origin "$B" && git -C "$W" checkout -q --detach FETCH_HEAD; else git -C "$MAIN" fetch -q origin "$B" && git -C "$MAIN" worktree add -q --detach "$W" FETCH_HEAD; fi; } \
EOF
IFS= read -r QUEUE_NOW <<'EOF'
 && { case $'\n'"$SQ" in *$'\n'gbrlx*|*$'\n'r0p*) echo "⛔ 2단계 잡이 큐에 있다 ($(printf '%s\n' "$SQ" | grep -E '^(gbrlx|r0p)' | tr '\n' ' ')) — 한 번에 하나 · 그 잡이 빠진 뒤 다시 붙인다"; false;; esac; } \
EOF
NL="\$'\\n'"   # 글자 그대로 $'\n' (큐 줄의 case 무늬)

if [ "$MODE" = --mutate ]; then
  MT=(); MO=(); MN=()
  mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); }
  mut c17 'printf '\''%s\n'\'' "$EXP_SUMS" | grep -qxE '\''[0-9a-f]{64}'\'' ||' 'true ||'
  mut c12 'SQ=$(squeue -u "$USER" -h -o "%j") || { echo "⛔ squeue 조회 실패 — 큐 확인 불가"; false; }; }' 'SQ=$(squeue -u "$USER" -h -o "%j") || true; }'
  # ── 12-17 리뷰 GM P2-f (큐 = bash 무늬) · P2-b (이 세션 전용 ref · SHA 고정) ──
  mut c08 '다시 붙인다"; false;; esac; }' '다시 붙인다"; true;; esac; }'
  mut c08 "*${NL}gbrlx*|*${NL}r0p*)" "*${NL}gbrlx010|*${NL}gbrlx111|*${NL}gbrlx110)"
  mut c08g "|*${NL}r0p*)" ")"
  mut c08c "*${NL}gbrlx*|" "*${NL}gbrlx0*|"
  mut c08f "*${NL}gbrlx*|*${NL}r0p*)" "*${NL}gbrlx010|*${NL}gbrlx010r1|*${NL}gbrlx111|*${NL}gbrlx110)"
  mut c08b "*${NL}gbrlx*|" "*${NL}gbrlx010r*|*${NL}gbrlx1*|"
  mut c08d "*${NL}gbrlx*|" "*${NL}gbrlx0*|*${NL}gbrlx111*|"
  mut c08c "case ${NL}\"\$SQ\" in" 'case "$SQ" in'                                        # 첫 줄 (잡 하나) 을 못 봄
  mut c08h "$QUEUE_NOW" "$QUEUE_OLD"                                                    # 전 판 (! printf | grep -qE — grep 오류 = '없음')
  mut c02 'then git -C "$W" checkout -q --detach "$REV";' 'then true;'
  mut c02f "$FETCH_NOW1"$'\n'"$FETCH_NOW2" "$FETCH_OLD"                                      # 전 판 (공용 FETCH_HEAD)
  mut c01f "$FETCH_NOW1"$'\n'"$FETCH_NOW2" "$FETCH_OLD"
  mut c19 'TL=$(sinfo -h -p rtx3090 -o %l) || { echo "⛔ sinfo 조회 실패 — 파티션 시간 한도 확인 불가"; false; }; }' 'TL=$(sinfo -h -p rtx3090 -o %l) || true; }'
  mut c18 'END { exit !(n > 0 && !bad) }' 'END { exit 0 }'
  mut c23b '< 604800)' '< 518400)'
  mut c20 'exit !(n > 0 && !bad)' 'exit !(!bad)'
  mut c21b 'else if (s !~ /^[0-9]+:[0-9]+:[0-9]+$/) { bad = 1; next }' 'else if (0) { bad = 1; next }'
  mut c22 'if (s == "infinite" || s == "UNLIMITED") next;' ''
  mut c25 '[ -z "$C" ] || { echo "⛔ 잡에 넘길 변수에 쉼표가' 'true || { echo "⛔ 잡에 넘길 변수에 쉼표가'
  mut c25 'case "$PATH" in *,*) C="$C PATH";; esac; ' ''
  mut c25b 'case "${LD_LIBRARY_PATH:-}" in *,*) C="$C LD_LIBRARY_PATH";; esac; ' ''
  mut c25c 'case "$HOME" in *,*) C="$C HOME";; esac; ' ''
  mut c26c '2>&1) || { echo "⛔ ldd 가 pw.x 를 못 읽는다 (없거나 동적 링크 실행 파일이 아니다 · 실행기 기본 PW = ~/apps/qe-7.4.1-gpu/bin/pw.x)"; false; }; }' '2>&1) || true; }'
  mut c26 '[ -z "$NF" ] || { echo "⛔ 잡에 넘길 환경' 'true || { echo "⛔ 잡에 넘길 환경'
  mut c26d '[ -n "$LM" ] || { echo "⛔ 잡에 넘길 환경으로는 ldd 에 libmpi' 'true || { echo "⛔ 잡에 넘길 환경으로는 ldd 에 libmpi'
  mut c26f 'LDO=$(env -i HOME="$HOME"' 'LDO=$(env HOME="$HOME"'
  mut c26 'LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" ldd "$PWX"' 'LD_LIBRARY_PATH="$HOME/apps/fakecuda/lib:${LD_LIBRARY_PATH:-}" ldd "$PWX"'
  mut c26g 'n = ($2 == "=>" ? $1 : $0); if (n != "libcuda.so.1") print n }' 'n = ($2 == "=>" ? $1 : $0); print n }'
  mut c26h 'if (n != "libcuda.so.1") print n' 'if (n !~ /^libcuda/) print n'
  mut c26g "! printf '%s\\n' \"\$LDO\" | grep -qE '^[[:space:]]*libcuda\\.so\\.1 => not found' ||" 'true ||'
  mut c26i "libcuda\\.so\\.1 => not found' ||" "libcuda\\.so\\.1 =>' ||"
  for c in c27 c27b c27c c27d c27e; do mut "$c" ' LM=${LM##*/};' ''; done   # 파일 이름만 찍기를 빼면 (리뷰 GL R15) 링크 홈 경우가 다 빨개진다
  mut c01 'LM=${LM##*/}' 'LM=${LM#*/}'
  OLD_HP=' HP=$(cd "$HOME" 2>/dev/null && pwd -P) || HP=$HOME; case "$LM" in "$HOME"/*) LM="~/${LM#"$HOME"/}";; "$HP"/*) LM="~/${LM#"$HP"/}";; esac;'
  mut c27d ' LM=${LM##*/};' "$OLD_HP"   # 12-15 밤 판 그대로 되돌림 — 끝 / 에서 논리 경로를 찍는다
  mut c27e ' LM=${LM##*/};' "$OLD_HP"   # 12-15 밤 판 그대로 되돌림 — 중간 링크에서 실제 경로를 찍는다
  mut c03 '[ -z "$(git -C "$W" status --porcelain)" ] ||' 'true ||'
  mut c05 '| sha256sum -c --quiet - )' '| true )'
  mut c05b '&& ( cd "$I" && sha256sum -c --quiet SHA256SUMS )' ''
  mut c24 '[ "$(grep -cE '\''^[0-9a-f]{64}  [0-9][0-9]_[^/ ]+\.in$'\'' "$I/SHA256SUMS")" = 1 ] &&' ''
  mut c24b '&& grep -qxE '\''[0-9a-f]{64}  02_open_relax_r1\.in'\'' "$I/SHA256SUMS" ||' '||'
  mut c11 'PER_CARD_GB=16\.94 .* R0_SOURCE' 'PER_CARD_GB=[0-9.]+ .* R0_SOURCE'
  mut c11c ' .* R0_SOURCE=parent_estimate$'\''' ' '\'''
  mut c11b '&& grep -qx '\''LIMIT_GB=23'\'' "$I/R0.txt" ||' '||'
  mut c13 '&& ( cd "$I" && printf '\''%s\n'\'' "$EXP_PP  PSEUDO_SHA256" | sha256sum -c --quiet - )' ''
  mut c06 '&& ( cd "$P" && sha256sum -c --quiet "$I/PSEUDO_SHA256" )' ''
  mut c07 '&& ( cd "$W" && printf '\''%s\n'\'' "'"$REAL_RUNNER_SHA"'  tools/wad/run_gb_relax_ibb.sbatch" | sha256sum -c --quiet - )' ''
  mut c12 '(제출 안 함)"; fi; false; }' '(제출 안 함)"; fi; true; }'
  mut c15 'exit 11; }; }' 'false; }; }'
  mut c10 '[[ "$J_RAW" =~ $JRE ]]' 'true'
  mut c15 '[[ "$J_RAW" =~ $JRE ]]' 'true'
  mut c16 'J=${J_RAW%%;*}' 'J=$J_RAW'
  mut c14 ',HOME="$HOME"' ''
  mut c14 ',PATH="$PATH"' ''
  mut c14 ',LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}"' ''
  mut c14 ',EXPECTED_SUMS_SHA256="$EXP_SUMS"' ''
  mut c14 ',EXPECTED_PP_SUMS_SHA256="$EXP_PP"' ''
  mut c01 ' -t 7-00:00:00 --export' ' --export'
  mut c01 '-J gbrlx010r1 --gres' '-J gbrlx010 --gres'
  mut c01 '--gres=gpu:rtx3090:3 -c 12' '--gres=gpu:rtx3090:1 -c 12'
  red=0; tot=0
  for i in "${!MT[@]}"; do
    tgt=${MT[$i]}; old=${MO[$i]}; new=${MN[$i]}
    want "$tgt" || continue
    tot=$((tot+1))
    MB=${BLOCK/"$old"/"$new"}
    if [ "$MB" = "$BLOCK" ]; then echo "  ⚠ 변이 $tot ($tgt) — 찾을 글이 없다: $old"; continue; fi
    b0=$bad; ok0=$ok; F0=$FAILED
    $tgt "$MB" > "$T/mut_$tot.log" 2>&1
    if [ "$bad" -gt "$b0" ]; then red=$((red+1)); echo "  ✓ 변이 $tot ($tgt) 빨강 — $(printf '%s' "$old" | cut -c1-60)"
    else echo "  ✗ 변이 $tot ($tgt) 초록으로 남음 — $(printf '%s' "$old" | cut -c1-60)"; fi
    bad=$b0; ok=$ok0; FAILED=$F0
  done
  echo "s2-gbrlx010r1 블록 변이 $red/$tot 빨강"; [ "$red" = "$tot" ]; exit $?
fi

# ── 시험 폴더 확인 (실제 prepare --rerun 결과) ───────────────────────────────────────────────────────────────
CUR=""
chk "시험 폴더: 부모 실행기 rc=4 · pw.x 01 → 02 · STOPPED 02_open_relax · 02 사후 증명 있음" bash -c '
  [ "$1" = 4 ] && [ "$(tr "\n" " " < "$2/ran.txt")" = "01_gb_relax 02_open_relax " ] && grep -q "^STOP 02_open_relax rc=4 " "$3/STOPPED.txt" && [ -f "$3/02_open_relax.postcheck" ]' \
  _ "$FX_PARENT_RC" "$FX" "$FX/repo/$RAWD"
chk "시험 폴더: prepare --rerun rc=0 · 봉인 = 02_open_relax_r1.in · manifest.json · R0.txt" bash -c '
  [ "$1" = 0 ] && [ "$(awk "{print \$2}" "$2/SHA256SUMS" | LC_ALL=C sort | tr "\n" " ")" = "02_open_relax_r1.in R0.txt manifest.json " ] && ( cd "$2" && sha256sum -c --quiet SHA256SUMS )' \
  _ "$FX_PREP_RC" "$FX/repo/$R1"
chk "시험 폴더: manifest 01 carried · 02_open_relax_r1 here · R0 parent_estimate · 다시 돌리기 1/1" python3 -B - "$FX/repo/$R1/manifest.json" <<'PY'
import json, sys
m = json.load(open(sys.argv[1]))
st = [(s["tag"], s["run"]) for s in m["states"]]
ok = st == [("01_gb_relax", "carried"), ("02_open_relax_r1", "here")] and m["r0"].get("provenance") == "parent_estimate"
sys.exit(0 if ok and m["rerun"].get("count") == 1 and m["rerun"].get("max") == 1 else 1)
PY
chk "시험 폴더: R0.txt = 부모 R0.txt + 머리 R0_SOURCE 한 줄 + NGPU=3 꼬리 · PSEUDO_SHA256 = 정본" bash -c '
  diff -q <(grep -v "^# R0_SOURCE=parent_estimate " "$1/R0.txt" | sed "s/^\(NGPU=3 .*\) · R0_SOURCE=parent_estimate$/\1/") "$2/R0.txt" >/dev/null &&
  [ "$(grep -c "^# R0_SOURCE=parent_estimate " "$1/R0.txt")" = 1 ] && [ "$(grep -c "R0_SOURCE=parent_estimate$" "$1/R0.txt")" = 1 ] &&
  cmp -s "$1/PSEUDO_SHA256" "$2/PSEUDO_SHA256"' _ "$FX/repo/$R1" "$REPO/$INP/010_0.25"

# ── 구조 ─────────────────────────────────────────────────────────────────────────────────────────────────
IFS= read -r SB_LINE <<'EOF'
 && J_RAW=$(sbatch --parsable ${ACCT:+-A $ACCT} -J gbrlx010r1 --gres=gpu:rtx3090:3 -c 12 -t 7-00:00:00 --export=NGPU=3,SRC="$I",REPO="$W",EXPECTED_SUMS_SHA256="$EXP_SUMS",EXPECTED_PP_SUMS_SHA256="$EXP_PP",HOME="$HOME",PATH="$PATH",LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" "$W/tools/wad/run_gb_relax_ibb.sbatch") \
EOF
IFS= read -r WATCH_LINE <<'EOF'
 && echo "✅ 냈다 (gbrlx010r1 $J) — 감시: watch -n 30 'KIND=\"입계 이완 R1\" VERDICT=gates bash \$HOME/work/wt_gbsep/tools/electronic/watch_qe_chain_ibb.sh $J'" \
EOF
IFS= read -r LINE3 <<'EOF'
B=claude/evac-2026-12-16; MAIN=$HOME/work/Yonghoon-DEM-DFT; W=$HOME/work/wt_gbsep; I=$W/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1; P=$HOME/work/pseudo; PWX=$HOME/apps/qe-7.4.1-gpu/bin/pw.x
EOF
IFS= read -r QUEUE_LINE <<'EOF'
 && { case $'\n'"$SQ" in *$'\n'gbrlx*|*$'\n'r0p*) echo "⛔ 2단계 잡이 큐에 있다 ($(printf '%s\n' "$SQ" | grep -E '^(gbrlx|r0p)' | tr '\n' ' ')) — 한 번에 하나 · 그 잡이 빠진 뒤 다시 붙인다"; false;; esac; } \
EOF
IFS= read -r COMMA_LINE <<'EOF'
 && { C=""; case "$HOME" in *,*) C="$C HOME";; esac; case "$PATH" in *,*) C="$C PATH";; esac; case "${LD_LIBRARY_PATH:-}" in *,*) C="$C LD_LIBRARY_PATH";; esac; [ -z "$C" ] || { echo "⛔ 잡에 넘길 변수에 쉼표가 있다 ($C ) — Slurm 은 --export 를 쉼표로 자른다 · 그 경로를 빼거나 쉼표 없는 경로로 옮긴 셸에서 다시 붙인다"; false; }; } \
EOF
IFS= read -r LDD_HEAD <<'EOF'
 && { LDO=$(env -i HOME="$HOME" PATH="$PATH" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" ldd "$PWX" 2>&1) ||
EOF
DISP_HEAD=' && { LM=${LM##*/}; echo "  ✓ '
DISP_TAIL='· libmpi $LM"; } \'
disp_ok() {  # $1 = 블록 — ① ✓ 줄 하나 (머리 LM=${LM##*/} · 끝 libmpi $LM) · libmpi 를 찍는 곳은 거기 하나 · HOME · pwd -P 가림 없음 (리뷰 GL R15)
  local n=0 l
  while IFS= read -r l; do [[ "$l" == "$DISP_HEAD"* && "$l" == *"$DISP_TAIL" ]] && n=$((n+1)); done <<< "$1"
  [ "$n" = 1 ] && [ "$(grep -c 'libmpi \$LM' <<< "$1")" = 1 ] && ! grep -qE 'HP=|pwd -P' <<< "$1"
}
exp_sums_ok() {
  [ "$EXP0" = "$PH" ] && return 0
  [[ "$EXP0" =~ ^[0-9a-f]{64}$ ]] && [ -f "$REPO/$R1/SHA256SUMS" ] && [ "$(sha256sum < "$REPO/$R1/SHA256SUMS" | cut -c1-64)" = "$EXP0" ] \
    && [ "$(sha256sum < "$REPO/$R1/PSEUDO_SHA256" | cut -c1-64)" = "$REAL_PP_SHA" ]
}
first_line() { grep -nF -- "$1" <<< "$BLOCK0" | head -1 | cut -d: -f1; }
env_lines() {  # $1 = 블록 — 잡 환경 검사 넷 (쉼표 · ldd · not found · libmpi) 줄
  grep -E '^ && \{ (C=""; case|LDO=\$\(env -i|NF=\$\(printf|LM=\$\(printf)' <<< "$1"
}
V2_111=$(awk 'index($0, "## gbrlx111 블록") == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC_V2" 2>/dev/null)
chk "구조: 문서에 bash 울타리는 하나" test "$(grep -c '^```bash$' "$DOC")" = 1
chk "구조: 첫 줄 set +H" test "$(head -1 <<< "$BLOCK0")" = "set +H"
chk "구조: 둘째 줄 결정 D-2026-12-15-dem-req03-gbrlx010-rerun-r1" bash -c 'sed -n 2p <<< "$1" | grep -qF "D-2026-12-15-dem-req03-gbrlx010-rerun-r1"' _ "$BLOCK0"
chk "구조: bash -n 통과" bash -n <(printf '%s\n' "$BLOCK0")
chk "구조: 셋째 줄 (friendly 브랜치 · worktree · r1 입력 폴더 · pseudo · PWX) 그대로" eval '[ "$(sed -n 3p <<< "$BLOCK0")" = "$LINE3" ]'
chk "구조: EXP_SUMS = 자리표시이거나 저장소 010_0.25_r1/SHA256SUMS sha256 (그 폴더 PSEUDO_SHA256 = 정본)" exp_sums_ok
chk "구조: EXP_PP = 정본 PSEUDO_SHA256 (010_0.25) sha256" grep -qF "EXP_PP=$REAL_PP_SHA" <<< "$BLOCK0"
chk "구조: 실행기 sha256 = 검수된 판 a2c302fd… 이고 블록 핀과 같다 · 기본 PW = 블록 PWX 와 같은 길" eval '
  [ "$REAL_RUNNER_SHA" = "$RUNNER_PIN" ] && grep -qF "$RUNNER_PIN  tools/wad/run_gb_relax_ibb.sbatch" <<< "$BLOCK0" && grep -qxF "PW=\${PW:-\$HOME/apps/qe-7.4.1-gpu/bin/pw.x}" "$REPO/tools/wad/run_gb_relax_ibb.sbatch"'
chk "구조: sbatch 줄 그대로 (-J gbrlx010r1 · 3 장 · CPU 12 · -t 7-00:00:00 · 두 핀 + HOME · PATH · LD_LIBRARY_PATH · ALL 없음)" eval 'grep -qxF -- "$SB_LINE" <<< "$BLOCK0"'
chk "구조: ALL · NONE · RUN_DIR · PROBE 없음" bash -c '! grep -qE -- "--export=(ALL|NONE)|RUN_DIR|PROBE" <<< "$1"' _ "$BLOCK0"
chk "구조: 큐 검사 (앞머리 gbrlx · r0p) · 쉼표 검사 · ldd (env -i 셋) 줄 그대로 · sinfo 한도" eval '
  grep -qxF -- "$QUEUE_LINE" <<< "$BLOCK0" && grep -qxF -- "$COMMA_LINE" <<< "$BLOCK0" && grep -qF -- "$LDD_HEAD" <<< "$BLOCK0" && grep -qF "TL=\$(sinfo -h -p rtx3090 -o %l)" <<< "$BLOCK0"'
chk "구조 (GM P2-b): 공용 FETCH_HEAD 안 씀 · 이 세션 전용 ref 로 받아 SHA (REV) 고정 · worktree = REV (두 줄 그대로)" eval '
  ! grep -q FETCH_HEAD <<< "$BLOCK0" && grep -qxF -- "$FETCH_NOW1" <<< "$BLOCK0" && grep -qxF -- "$FETCH_NOW2" <<< "$BLOCK0"'
if [ -n "$V2_111" ]; then
  chk "구조: 큐 줄 · 잡 환경 검사 넷 (쉼표 · ldd · not found · libmpi) = 111 · 110 블록 v2 와 글자 그대로" eval '
    [ "$(env_lines "$BLOCK0" | wc -l)" = 4 ] && [ "$(env_lines "$BLOCK0")" = "$(env_lines "$V2_111")" ] && grep -qxF -- "$QUEUE_LINE" <<< "$V2_111"'
else echo "  (111 · 110 블록 v2 문서를 못 읽어 줄 대조는 건너뜀)"; fi
chk "구조: ① 검사 전부 (자리표시 · 큐 · 한도 · 쉼표 · ldd · libmpi) 가 worktree 손대기 (git -C \"\$W\") 보다 먼저" eval '
  g=$(first_line "git -C \"\$W\""); [ -n "$g" ] && for p in "grep -qxE '\''[0-9a-f]{64}'\''" "squeue -u" "sinfo -h" "case \"\$PATH\" in" "ldd \"\$PWX\"" "[ -n \"\$LM\" ]"; do
    l=$(first_line "$p"); [ -n "$l" ] && [ "$l" -lt "$g" ] || exit 1; done'
chk "구조: ① ✓ 줄은 하나 · libmpi 는 파일 이름만 (LM=\${LM##*/} · HOME · pwd -P 가림 없음 — 리뷰 GL R15)" disp_ok "$BLOCK0"
chk "구조: git --no-pager · 실패하면 비-0 (false) · 접수 미확인 따로 (exit 11)" eval 'grep -qF "git --no-pager" <<< "$BLOCK0" && grep -qF "; false; }" <<< "$BLOCK0" && grep -qF "exit 11" <<< "$BLOCK0"'
chk "구조: 끝 줄 = 감시 명령 (watch -n 30 '…' · \$HOME · VERDICT=gates · watch_qe_chain_ibb.sh)" eval 'grep -qxF -- "$WATCH_LINE" <<< "$BLOCK0"'
chk "구조: θ V1 worktree (wt_gbth) 안 건드림" bash -c '! grep -qF wt_gbth <<< "$1"' _ "$BLOCK0"
chk "구조: 문서에 홈 경로 · IP 주소 · 계정 꼴 없음" bash -c '! grep -nE "/home/|/root/|/Users/|[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}|[A-Za-z0-9._-]+@[A-Za-z0-9.-]+" "$1"' _ "$DOC"
if [ "$EXP0" = "$PH" ]; then
  if [ -f "$REPO/$R1/SHA256SUMS" ]; then echo "  ⚠ EXP_SUMS 는 자리표시인데 저장소에 010_0.25_r1 이 있다 — 채울 값: $(sha256sum < "$REPO/$R1/SHA256SUMS" | cut -c1-64)"
  else echo "  (EXP_SUMS 자리표시 — 010_0.25_r1 이 아직 없다 · 블록은 ① 에서 멈춘다)"; fi
fi

for c in $CASES; do want "$c" && "$c"; done
echo "s2-gbrlx010r1 블록 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
