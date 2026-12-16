#!/usr/bin/env bash
# =============================================================================
# test_stage2_fetch_block_v2.sh — DEM 03 2 단계 회수 블록 v2 (현행 실행기 잡 · 가린 회수 증명) 가짜 HOME 시험 (2026-12-15)
#
#   bash tools/wad/test_stage2_fetch_block_v2.sh           # 구조 + 양성 16 + 음성 49
#   bash tools/wad/test_stage2_fetch_block_v2.sh --mutate  # 블록 검사를 한 줄씩 끄고 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="c01 n17" · VERBOSE=1 · S2_FETCH_DOC=<옛 판 문서> (새 칸이 옛 판에서 빨간지)
#
# 블록 원문 = kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md 의 첫 ```bash 울타리 (셋째 줄 'N=… ; J=…' 만 칸마다 바꿔 끼운다).
# 잡 폴더 = 실제 현행 실행기 tools/wad/run_gb_relax_ibb.sbatch 를 가짜 홈에서 돌려 만든다 (영수증 · 사후 검사 · pseudo_local 은 실행기가 쓴다 ·
#   가짜 pw.x 는 진짜 QE 처럼 PP 줄에 $ESPRESSO_PSEUDO (= <잡 폴더 실제 경로>/pseudo_local) 를 찍는다):
#   gbrlx111_510111 = 111_0.45 네 단계 다 수렴 (영수증 4) · gbrlx110_510110 = 110_0.47 04 실패 (영수증 3 + 사후 검사 1 · STOPPED) ·
#   gbrlx111_510112 = HOME 이 심볼릭 링크인 집에서 111 (PP 줄에 실제 경로) · gbrlx110_510114 = 같은 집에서 110 (04 실패 · 사후 검사) +
#   EXIT 도우미 꼴 exit_stop.log (논리 경로 $HOME 줄) — 한 잡 폴더에 두 꼴이 다 있다. 실제 경로 = $T/data$T/symhome 라 논리 경로 글자를
#   품는다 (ibb 처럼 /home/<계정> → /<다른 뿌리>/home/<계정> 꼴 · 12-15 ibb 실측: HOME 이 링크) → 논리 경로를 먼저 가리면 실제 경로가 '$T/data~' 로
#   새고 시험이 잡는다 (변이 '긴 것부터' 끄기).
#   가짜 UPF 라 실행기는 가짜 PP 목록으로 돈다 → 돈 뒤 PSEUDO_SHA256 · 영수증 PP_SHA256 을 정본 목록으로 바꿔 끼운다 (ibb 에서는 처음부터 정본).
#   칸마다 같은 집 경로 ($T/home · $T/symhome → $PHY) 를 새로 만들고 잡 폴더를 그대로 되돌린다 (출력 안 절대 경로가 영수증과 맞게).
#   12-16 리뷰 GL 칸 — 집 꼴 다섯 (보통 잡 폴더 글을 그 자리 실제 경로로 옮기고 영수증을 맞춘다): '#' 든 집 · ~/work 가 <계정>_work 링크 ·
#   링크 세 단 (논리 → 중간 → 실제 · 중간 경로가 exit_stop.log 에) · 링크 대상에 '..' (realpath 만 맞힌다) · 잡 폴더가 집 아래 다른 곳 (RUN_DIR 꼴) ·
#   회수 도중 바꿔치기 (가짜 git 이 fetch 때 · 가짜 python3 가 가림 직후 잡 폴더를 바꾸고 가짜 sacct 가 되돌린다) · 상속된 GIT_AUTHOR_* · git 설정 author.* ·
#   누출 (홈 경로로 시작하는 다른 경로 · <계정>_… · 파일 이름의 계정 · 호스트 이름 · 짧은 호스트 이름) · 누출 검사 깨짐 · 호스트 이름 없음 ·
#   홈 별칭이 두 자리로 풀림 (passwd 홈 = ~/work 링크 대상) · 남은 wt_fetch worktree · 다른 잡의 pseudo_local.
#
# 가짜: HOME · bare origin (claude/friendly-meitner-lldvar) · squeue · sacct · getent · hostname (· uname) · pw.x · mpirun · ldd · nvidia-smi · UPF 넷 ·
#   git · python3 · cp 는 진짜를 감싼 것 (바꿔치기 · 검사 깨짐 · 복사 흉내 때만 끼어든다)
# 진짜: bash · coreutils · git · sha256sum · awk · sed · find · python3 · 실행기 · 런타임 lib · gb_relax_parent_proofs.py (push 된 폴더 판독)
#
# ⛔ 못 하는 것: 진짜 ibb (Slurm squeue/sacct 출력 · 인증 · git 판) · 진짜 QE 출력 (PP 줄은 R0 탐침 실물 출력과 같은 꼴로 흉내) ·
#   실행기가 정말 영수증을 썼는지 (블록 ③ 도 못 가린다 — 문서 '못 하는 것') · root 로 돌리면 실행기를 setpriv 로 DAC 우회 권한을 빼고 돌린다
#   (안 빼면 pseudo_local 읽기 전용 검사가 root 에게 안 걸린다 · setpriv 없으면 멈춘다).
# =============================================================================
set -u
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=${S2_FETCH_DOC:-$REPO/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md}   # S2_FETCH_DOC = 다른 판 문서로 (옛 판에 새 칸을 돌려 빨강을 확인할 때)
INP=db/inputs/dem_req03_gb_relax_2026_12_08
RAWP=db/raw/dem_req03_gb_relax_stage2_2026_12_15
R1P=db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1
BR=claude/friendly-meitner-lldvar
TUSER=ibbtestuser
MODE=${1:-test}
NJ0='N=FILL_JOB_NAME; J=FILL_JOBID'
REAL_GIT=$(command -v git); REAL_PY=$(command -v python3); REAL_CP=$(command -v cp)
[ -x "$REAL_GIT" ] && [ -x "$REAL_PY" ] && [ -x "$REAL_CP" ] || { echo "⛔ git · python3 · cp 를 못 찾는다"; exit 2; }

BLOCK0=$(awk '/^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 찾았다: $DOC (첫 bash 울타리)"; exit 2; }
grep -qxF "$NJ0" <<< "$BLOCK0" || { echo "⛔ 블록에 '$NJ0' 줄이 없다"; exit 2; }
BLOCK=$BLOCK0

PRIV=()
if [ "$(id -u)" = 0 ]; then
  command -v setpriv >/dev/null 2>&1 || { echo "⛔ root 인데 setpriv 가 없다 — 실행기 pseudo_local 읽기 전용 검사를 재현 못 한다 (root 아닌 계정으로 돌린다)"; exit 2; }
  PRIV=(setpriv --bounding-set -dac_override,-dac_read_search,-fowner)
fi

T=$(mktemp -d "${TMPDIR:-/tmp}/s2fetchv2.XXXXXX") && [ -d "$T" ] || { echo "⛔ 임시 폴더를 못 만든다"; exit 2; }
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || { chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"; }' EXIT
die() { echo "⛔ $*"; exit 2; }

# ── 시험 잡 폴더: 실제 현행 실행기 (가짜 pw.x · 가짜 UPF) ───────────────────────────────────────────────
FX=$T/fx
PPN=$(awk '{print $2}' "$REPO/$INP/111_0.45/PSEUDO_SHA256" | tr '\n' ' ')
mkdir -p "$FX/repo/tools/wad" "$FX/repo/tools/lib" "$FX/bin" "$FX/mpi/lib" "$FX/mpi/bin" "$FX/outs_111" "$FX/outs_110" "$FX/jobs/plain" "$FX/jobs/sym" \
  && cp "$REPO/tools/wad/run_gb_relax_ibb.sbatch" "$FX/repo/tools/wad/" && cp "$REPO/tools/lib/qe_gpu_runtime.sh" "$FX/repo/tools/lib/" || die "시험 폴더 준비 실패"
# 가짜 출력 — 면마다 실제 입력에서 (원자 · 격자 · 입력 이름 · 열린 면 전기장 줄) · 111 = 넷 다 수렴 · 110 = 04 만 BFGS 미수렴 (JOB DONE 은 있다)
python3 -B - "$REPO/tools/wad" "$REPO/$INP" "$FX" <<'PY' || die "가짜 출력을 못 만든다"
import os, sys
sys.path.insert(0, sys.argv[1])
import gb_rigid_separation as g
inp, fx = sys.argv[2], sys.argv[3]
PP = "".join(f"     PseudoPot. # {i + 1} for {e:<2s} read from file:\n     @PP@/{u}\n     MD5 check sum: {m}\n     Pseudo is Ultrasoft, Zval =  7.0\n\n"
             for i, (e, u, m) in enumerate([("Cl", "cl_pbe_v1.4.uspp.F.UPF", "fc6f6913ecf08c9257cb748ef0700058"),
                                            ("Li", "li_pbe_v1.4.uspp.F.UPF", "e912e257baa3777c20ea3d68f190483c"),
                                            ("P", "P.pbe-n-rrkjus_psl.1.0.0.UPF", "8b930f418f0a4573dca56cd030ffe088"),
                                            ("S", "s_pbe_v1.4.uspp.F.UPF", "88d86576ff6df21479756cfb9bdac1df")]))


def with_pp(t):  # PP 줄은 머리 (프로그램 줄 · 입력 이름 · 격자) 뒤
    k = t.index("\n\n", t.index("Program PWSCF")) + 2
    return t[:k] + PP + t[k:]


def one(face, n, good):
    txt = open(os.path.join(inp, face, n + ".in")).read()
    cell, rows = g._input_cell(txt), g._input_rows(txt)
    els, p0 = [e for e, _ in rows], [list(p) for _, p in rows]
    p1 = [[x + (0.004 if i == 0 and k == 2 else 0.0) for k, x in enumerate(p)] for i, p in enumerate(p0)]
    kw = dict(stress=False, cell=cell, init_pos=p0, input_name=n + ".in")
    st = [(-3060.10, 0.20, 0.0), (-3060.12, 0.05, 0.0), (-3060.13, 0.01, 0.0)]
    if "tefield" in txt:
        kw.update(efield=[-0.0011, -0.0012, -0.0012], dipole=[0.0421, 0.0425, 0.0426])
    if "'scf'" in txt:
        t = g._fake_relax_out(els, st[:1], bfgs=False, **{k: (v[:1] if k in ("efield", "dipole") else v) for k, v in kw.items()})
    elif good:
        t = g._fake_relax_out(els, st, mid_pos=p1, final_pos=p1, **kw)
    else:
        t = g._fake_relax_out(els, st, bfgs=False, mid_pos=p1, **kw)
    t = t.replace("     Writing all to output data dir ./tmp/\n", f"     Writing all to output data dir ./tmp_{n}/{n}.save/\n")
    return with_pp(t)


for face, d, bad in (("111_0.45", "outs_111", ""), ("110_0.47", "outs_110", "04_open_relax")):
    for n in ("01_rigid_d08p00", "02_rigid_d10p00", "03_gb_relax", "04_open_relax"):
        open(os.path.join(fx, d, n + ".out.tpl"), "w").write(one(face, n, n != bad))
PY
printf '#!/bin/bash\nshift 3\nexec "$@"\n' > "$FX/mpi/bin/mpirun"
: > "$FX/mpi/lib/libmpi.so.40"
printf '#!/bin/bash\necho "\tlibmpi.so.40 => %s/mpi/lib/libmpi.so.40 (0x1)"\n' "$FX" > "$FX/bin/ldd"
cat > "$FX/bin/nvidia-smi" <<'EOF'
#!/bin/bash
case "$*" in *memory.used*) exit 0;; *index,name*) for i in $(seq 0 $((NGPU - 1))); do echo "$i, FAKE 3090, 0, 24576 MiB"; done;; *) seq 0 $((NGPU - 1));; esac
EOF
printf '#!/bin/bash\nexit 0\n' > "$FX/bin/squeue"
printf '#!/bin/bash\necho fakenode\n' > "$FX/bin/hostname"
cat > "$FX/bin/pw.x" <<'EOF'
#!/bin/bash
n=$(basename "$4" .in); mkdir -p "tmp_$n"; echo x > "tmp_$n/wfc"
for i in $(seq 0 $((NGPU - 1))); do echo "$i, 15900"; done >> gpumem.csv
[ -f "$FAKE_OUTS/$n.out.tpl" ] || exit 1
sed "s#@PP@#$ESPRESSO_PSEUDO#g" "$FAKE_OUTS/$n.out.tpl"
EOF
chmod +x "$FX/bin/"* "$FX/mpi/bin/mpirun"
mkupf() { mkdir -p "$1"; for u in $PPN; do printf 'fake UPF %s\n' "$u" > "$1/$u"; done; }
mksrc() {  # $1 = 면 (111_0.45 …) → $FX/src_$1 (PP 목록만 가짜 UPF 지문 · 봉인 밖이라 SHA256SUMS 는 그대로)
  local S=$FX/src_$1; rm -rf "$S"; cp -r "$REPO/$INP/$1" "$S" || return 1
  mkupf "$FX/upf"; ( cd "$FX/upf" && awk '{print $2}' "$REPO/$INP/$1/PSEUDO_SHA256" | xargs sha256sum ) > "$S/PSEUDO_SHA256"
}
run_runner() {  # $1 = 집 · $2 = 잡 이름 · $3 = 잡 번호 · $4 = 면 · $5 = 가짜 출력 폴더 · $6 = 장 수 (그 면 R0.txt 가 통과로 적은 장 수 · CPU 장마다 4)
  local S=$FX/src_$4 sums pps
  mkupf "$1/work/pseudo"; mksrc "$4" || return 1
  sums=$(sha256sum < "$S/SHA256SUMS" | cut -c1-64); pps=$(sha256sum < "$S/PSEUDO_SHA256" | cut -c1-64)
  ( cd "$1" && env -i PATH="$FX/bin:/usr/bin:/bin" HOME="$1" SLURM_JOB_NAME="$2" SLURM_JOB_ID="$3" SLURM_CPUS_PER_TASK=$(( $6 * 4 )) NGPU="$6" \
      SRC="$S" REPO="$FX/repo" PW="$FX/bin/pw.x" EXPECTED_SUMS_SHA256="$sums" EXPECTED_PP_SUMS_SHA256="$pps" FAKE_OUTS="$5" \
      ${PRIV[@]+"${PRIV[@]}"} bash "$FX/repo/tools/wad/run_gb_relax_ibb.sbatch" ) > "$FX/run_$3.log" 2>&1
}
fixrc() {  # $1 = 영수증 · 사후 검사 — OUT_SHA256 · PP_SHA256 를 지금 파일로 (손으로 다시 쓴 꼴 — 블록 ③ 은 이것을 못 가린다)
  local d n; d=$(dirname "$1"); n=$(basename "$1"); n=${n%.*}
  sed -i -e "s/^OUT_SHA256=.*/OUT_SHA256=$(sha256sum < "$d/$n.out" | cut -c1-64)/" -e "s/^PP_SHA256=.*/PP_SHA256=$(sha256sum < "$d/PSEUDO_SHA256" | cut -c1-64)/" "$1"; }
relocate() {  # $1 = 잡 폴더들 위 · $2 = 옛 앞부분 · $3 = 새 앞부분 — 맨 위 보통 파일 글을 그대로 바꾸고 (실행기가 새 자리에서 돈 꼴) 영수증 · 사후 검사를 맞춘다
  python3 -B - "$1" "$2" "$3" <<'PY' || return 1
import os, sys
root, old, new = sys.argv[1], os.fsencode(sys.argv[2]), os.fsencode(sys.argv[3])
for j in sorted(os.listdir(root)):
    for n in sorted(os.listdir(os.path.join(root, j))):
        p = os.path.join(root, j, n)
        if os.path.isfile(p) and not os.path.islink(p):
            b = open(p, "rb").read()
            if old in b:
                open(p + ".tmp", "wb").write(b.replace(old, new))
                os.replace(p + ".tmp", p)
            if old in open(p, "rb").read():
                sys.exit(1)
PY
  local x; for x in "$1"/*/*.receipt "$1"/*/*.postcheck; do [ -e "$x" ] || continue; fixrc "$x" || return 1; done; }
canon() {  # $1 = 잡 폴더 — 정본 PP 목록 + 영수증 · 사후 검사 PP_SHA256 (ibb 꼴)
  local c x
  chmod u+w "$1/PSEUDO_SHA256" 2>/dev/null; cp -f "$REPO/$INP/111_0.45/PSEUDO_SHA256" "$1/PSEUDO_SHA256" || return 1
  c=$(sha256sum < "$1/PSEUDO_SHA256" | cut -c1-64)
  for x in "$1"/*.receipt "$1"/*.postcheck; do [ -e "$x" ] && { sed -i "s/^PP_SHA256=[0-9a-f]\{64\}$/PP_SHA256=$c/" "$x" || return 1; }; done
  return 0
}
PHY=$T/data$T/symhome   # 링크 집의 실제 경로 — 논리 경로 ($T/symhome) 글자를 품는다 (가림 차례 '긴 것부터' 가 필요한 꼴)
mkdir -p "$T/home/work/ibb_jobs" "$PHY/work/ibb_jobs" && ln -s "$PHY" "$T/symhome" || die "집 폴더 준비 실패"
case "$PHY" in *"$T/symhome"*) ;; *) die "실제 경로가 논리 경로를 품지 않는다";; esac
run_runner "$T/home" gbrlx111 510111 111_0.45 "$FX/outs_111" 3; RC1=$?
run_runner "$T/home" gbrlx110 510110 110_0.47 "$FX/outs_110" 4; RC2=$?
run_runner "$T/symhome" gbrlx111 510112 111_0.45 "$FX/outs_111" 3; RC3=$?
run_runner "$T/symhome" gbrlx110 510114 110_0.47 "$FX/outs_110" 4; RC4=$?
J1=$T/home/work/ibb_jobs/gbrlx111_510111; J2=$T/home/work/ibb_jobs/gbrlx110_510110; J3=$PHY/work/ibb_jobs/gbrlx111_510112; J4=$PHY/work/ibb_jobs/gbrlx110_510114
[ "$RC1" = 0 ] && [ "$RC3" = 0 ] && [ "$RC2" = 4 ] && [ "$RC4" = 4 ] || { tail -n 5 "$FX"/run_*.log; die "실행기 rc 111=$RC1 · 110=$RC2 · 111(링크)=$RC3 · 110(링크)=$RC4 (0 · 4 · 0 · 4 이어야)"; }
# EXIT 도우미 꼴 기록 — 도우미는 $HOME (논리 경로) 로 적는다 (402147 실물 exit_stop.log 꼴) · 실행기 PP 줄은 실제 경로 (readlink -f .)
printf '%s\n' "[2026-12-17 09:00:00 KST] 시작 — 잡 510114 · $T/symhome/work/ibb_jobs/gbrlx110_510114 · 04_open_relax · prefix 04_open_relax" \
  "[2026-12-17 09:40:10 KST] EXIT 생성 $T/symhome/work/ibb_jobs/gbrlx110_510114/04_open_relax.EXIT · BFGS 줄 3" > "$J4/exit_stop.log" || die "exit_stop.log 실패"
[ "$(ls "$J1"/*.receipt | wc -l)" = 4 ] && [ ! -e "$J1/STOPPED.txt" ] && grep -qx 'RC=0 WALL_S=[0-9]*' "$J1/done.txt" \
  && [ "$(ls "$J2"/*.receipt | wc -l)" = 3 ] && [ -f "$J2/04_open_relax.postcheck" ] && grep -q '^STOP 04_open_relax rc=4 (' "$J2/STOPPED.txt" \
  && [ "$(ls "$J4"/*.receipt | wc -l)" = 3 ] && [ -f "$J4/04_open_relax.postcheck" ] && grep -q '^STOP 04_open_relax rc=4 (' "$J4/STOPPED.txt" \
  && grep -qF "$J1/pseudo_local/cl_pbe_v1.4.uspp.F.UPF" "$J1/01_rigid_d08p00.out" && grep -qF "$J3/pseudo_local/s_pbe_v1.4.uspp.F.UPF" "$J3/04_open_relax.out" \
  && grep -qF "$J4/pseudo_local/s_pbe_v1.4.uspp.F.UPF" "$J4/04_open_relax.out" && ! grep -qF "     $T/symhome/work" "$J4/04_open_relax.out" \
  && grep -qF "$T/symhome/work/ibb_jobs/gbrlx110_510114 " "$J4/exit_stop.log" \
  || die "실행기가 만든 잡 폴더 꼴이 예상과 다르다 (영수증 4 · 3+사후 검사 · PP 줄 실제 경로 · 링크 집 110 은 PP 실제 경로 + exit_stop.log 논리 경로)"
for j in "$J1" "$J2" "$J3" "$J4"; do canon "$j" || die "정본 목록 바꿔 끼우기 실패 $j"; done
cp -a "$J1" "$J2" "$FX/jobs/plain/" && cp -a "$J3" "$J4" "$FX/jobs/sym/" || die "잡 폴더 보관 실패"
# 집 꼴 다섯 (12-16 리뷰 GL) — 실행기 PP 줄은 잡 폴더 실제 경로 (readlink -f .) 라 그 자리 실제 경로로 옮긴다
WL=$T/scratch/${TUSER}_work   # ~/work 링크가 가는 곳 (계정 이름 + '_' — grep -w 가 못 잡던 꼴)
for k in hash wlink hops dotdot rundir; do mkdir -p "$FX/jobs/$k" && cp -a "$FX/jobs/plain/." "$FX/jobs/$k/" || die "잡 폴더 복사 실패 $k"; done
relocate "$FX/jobs/hash" "$T/home/" "$T/ho#me/" && relocate "$FX/jobs/wlink" "$T/home/work/" "$WL/" && relocate "$FX/jobs/hops" "$T/home/" "$T/hopreal/h/" \
  && relocate "$FX/jobs/dotdot" "$T/home/" "$T/dd/z/h/" && relocate "$FX/jobs/rundir" "$T/home/work/ibb_jobs/" "$T/home/runs/" || die "잡 폴더 옮기기 실패"
printf '%s\n' "[2026-12-17 09:00:00 KST] 시작 — 잡 510111 · $T/hop1/work/ibb_jobs/gbrlx111_510111 · 04_open_relax" \
  "[2026-12-17 09:40:10 KST] EXIT 생성 $T/hop2/h/work/ibb_jobs/gbrlx111_510111/04_open_relax.EXIT · BFGS 줄 3" > "$FX/jobs/hops/gbrlx111_510111/exit_stop.log" \
  && echo "cp $WL/pseudo/cl_pbe_v1.4.uspp.F.UPF (~/work 아래 · 잡 폴더 밖 실제 경로)" >> "$FX/jobs/wlink/gbrlx111_510111/03_gb_relax.err" || die "기록 꼴 쓰기 실패"

# ── 가짜 origin — 실제 111 · 110 입력 + 회수와 상관없는 파일 둘 ──
mkorigin() {
  local S=$T/src; rm -rf "$S"; mkdir -p "$S/$INP" "$S/litdb/figures/x" "$S/kb"
  cp -r "$REPO/$INP/111_0.45" "$REPO/$INP/110_0.47" "$S/$INP/"
  echo "keep me" > "$S/kb/README_fake.md"; printf 'PNG\0fake' > "$S/litdb/figures/x/fig.png"
  git -C "$S" init -q -b "$BR" && git -C "$S" -c user.name=t -c user.email=t@t add -A && git -C "$S" -c user.name=t -c user.email=t@t commit -q -m "fake base" \
    && git clone -q --bare "$S" "$T/origin.git"
}
mkorigin || die "가짜 origin 생성 실패"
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

mk_case() {  # $1 = 칸 · $2 = 잡 이름 · $3 = 잡 번호 · [$4 = 집 꼴: (빈칸) 보통 · sym · hash · wlink · hops · dotdot · rundir]
  CUR=${T:?}/c/$1; CN=$2; CJ=$3; HSUF=""; XENV=(); JS=${4:-plain}
  chmod -R u+w "$CUR" "${T:?}/home" "$PHY" "${T:?}/ho#me" "${T:?}/scratch" "${T:?}/hopreal" "${T:?}/dd" 2>/dev/null
  rm -rf -- "$CUR" "${T:?}/home" "${PHY:?}" "${T:?}/ho#me" "${T:?}/scratch" "${T:?}/hopreal" "${T:?}/hop1" "${T:?}/hop2" "${T:?}/dd" "${T:?}/ddh"
  mkdir -p "$CUR/bin" "$CUR/mock" "$T/home" "$PHY"
  case "$JS" in
    sym) CH=$T/symhome; CHP=$PHY;;
    hash) CH="$T/ho#me"; CHP=$CH; mkdir -p "$CH";;
    wlink) CH=$T/home; CHP=$T/home; mkdir -p "$WL" && ln -s "$WL" "$CH/work";;
    hops) CH=$T/hop1; CHP=$T/hopreal/h; mkdir -p "$CHP" && ln -s "$T/hopreal" "$T/hop2" && ln -s "$T/hop2/h" "$CH";;
    dotdot) CH=$T/ddh; CHP=$T/dd/z/h; mkdir -p "$CHP" "$T/dd/z/q" "$T/dd/b" && ln -s "$T/dd/z/q" "$T/dd/b/c" && ln -s "$T/dd/b/c/../h" "$CH";;
    *) CH=$T/home; CHP=$T/home;;
  esac
  [ "$(cd "$CH" && pwd -P)" = "$CHP" ] || { echo "      집 꼴 $JS 차림 실패"; return 1; }
  mkdir -p "$CH/work/ibb_jobs" "$CH/work/pseudo"
  cp -r "$T/origin.git" "$CUR/origin.git"
  git clone -q "$CUR/origin.git" "$CH/work/Yonghoon-DEM-DFT" 2>/dev/null
  git -C "$CH/work/Yonghoon-DEM-DFT" worktree add -q --detach "$CH/work/wt_gbsep" HEAD
  if [ "$JS" = rundir ]; then   # 실행기 RUN_DIR 꼴 — 잡 폴더는 집 아래 runs/ 에 있고 ~/work/ibb_jobs/<잡> 은 그 링크
    mkdir -p "$CH/runs" && cp -a "$FX/jobs/rundir/." "$CH/runs/" && for x in "$CH/runs"/*; do ln -s "$x" "$CH/work/ibb_jobs/${x##*/}"; done
  else cp -a "$FX/jobs/$JS/." "$CH/work/ibb_jobs/"; fi
  mkupf "$CH/work/pseudo"
  : > "$CUR/mock/queue"; echo 0 > "$CUR/mock/sq_rc"; echo "$CH" > "$CUR/mock/pwhome"; echo ibbtestlogin > "$CUR/mock/hostname"
  cat > "$CUR/bin/squeue" <<EOF
#!/bin/bash
cat "$CUR/mock/queue"; exit \$(cat "$CUR/mock/sq_rc")
EOF
  cat > "$CUR/bin/sacct" <<EOF
#!/bin/bash
[ -e "$CUR/mock/swap_back" ] && [ -d "$CUR/mock/orig" ] && cp -p "$CUR/mock/orig/"* "$(JDOF)/"
[ -e "$CUR/mock/sacct_fail" ] && exit 1
printf '%s\n' 'JobID|JobName|State|ExitCode|Elapsed|Start|End' '$CJ|$CN|COMPLETED|0:0|1-02:03:04|2026-12-16T10:00:00|2026-12-17T12:03:04' '$CJ.batch|batch|COMPLETED|0:0|1-02:03:04|2026-12-16T10:00:00|2026-12-17T12:03:04'
EOF
  cat > "$CUR/bin/getent" <<EOF
#!/bin/bash
[ "\$1" = passwd ] && [ "\$2" = "$TUSER" ] && { echo "$TUSER:x:1000:1000::\$(cat "$CUR/mock/pwhome"):/bin/bash"; exit 0; }
exit 2
EOF
  printf '#!/bin/bash\n[ -s "%s" ] && exec cat "%s"\nexit 1\n' "$CUR/mock/hostname" "$CUR/mock/hostname" > "$CUR/bin/hostname"
  cat > "$CUR/mock/swap.sh" <<EOF
#!/bin/bash
# 회수 도중 바꿔치기 — .out · .in · done.txt 를 바꾼다 (원본은 mock/orig · sacct 가 swap_back 이면 되돌린다)
J0="$(JDOF)"; mkdir -p "$CUR/mock/orig"
for f in 01_rigid_d08p00.out 03_gb_relax.in done.txt; do cp -p "\$J0/\$f" "$CUR/mock/orig/\$f"; done
echo "     SWAPPED_MARKER" >> "\$J0/01_rigid_d08p00.out"; echo "! swapped" >> "\$J0/03_gb_relax.in"; printf 'RC=7 WALL_S=1\nswapped\n' > "\$J0/done.txt"
EOF
  cat > "$CUR/bin/git" <<EOF
#!/bin/bash
case " \$* " in *" fetch "*) [ -e "$CUR/mock/swap_on_fetch" ] && bash "$CUR/mock/swap.sh";; esac
case " \$* " in *" commit "*) [ -e "$CUR/mock/id_sneak" ] && export GIT_AUTHOR_NAME="Sneaky Name";; esac
exec "$REAL_GIT" "\$@"
EOF
  cat > "$CUR/bin/python3" <<EOF
#!/bin/bash
"$REAL_PY" "\$@"; rc=\$?
[ "\$3" = redact ] && [ -e "$CUR/mock/swap_on_redact" ] && bash "$CUR/mock/swap.sh"
[ "\$3" = check ] && [ -e "$CUR/mock/check_fail" ] && exit 2
exit \$rc
EOF
  cat > "$CUR/bin/cp" <<EOF
#!/bin/bash
# 블록의 스냅숏 복사 (cp -P -t <스냅숏> -- …) 때만 끼어든다: cp_link = 복사 뒤 한 파일을 링크로 (복사 중 바꿔치기 흉내) · cp_fail = 복사 뒤 실패 코드
"$REAL_CP" "\$@"; rc=\$?
if [ "\$1" = -P ] && [ "\$2" = -t ]; then
  [ -e "$CUR/mock/cp_link" ] && [ -f "\$3/03_gb_relax.err" ] && ln -sfn "$CUR/mock/queue" "\$3/03_gb_relax.err"
  [ -e "$CUR/mock/cp_fail" ] && exit 1
fi
exit \$rc
EOF
  chmod +x "$CUR/bin/"* "$CUR/mock/swap.sh"
}
JDOF() { echo "$CH/work/ibb_jobs/${CN}_$CJ"; }
fp_tree() { ( cd "$1" 2>/dev/null && find . -printf '%P %y %s %m\n' | LC_ALL=C sort && find . -type f -exec sha256sum {} + 2>/dev/null | LC_ALL=C sort ) | sha256sum | cut -c1-64; }
wt_fp() { echo "$(git -C "$CH/work/wt_gbsep" rev-parse HEAD) $(git -C "$CH/work/wt_gbsep" status --porcelain | sha256sum | cut -c1-16) $(cat "$CH/work/wt_gbsep/kb/README_fake.md" | sha256sum | cut -c1-16)"; }
main_fp() { echo "$(git -C "$CH/work/Yonghoon-DEM-DFT" rev-parse HEAD) $(git -C "$CH/work/Yonghoon-DEM-DFT" status --porcelain | sha256sum | cut -c1-16)"; }
snap() { JD_FP=$(fp_tree "$(JDOF)"); WT_FP=$(wt_fp); MAIN_FP=$(main_fp); }
untouched() {
  [ "$(fp_tree "$(JDOF)")" = "$JD_FP" ] || { echo "      잡 폴더가 바뀌었다"; return 1; }
  [ "$(wt_fp)" = "$WT_FP" ] || { echo "      wt_gbsep 이 바뀌었다"; return 1; }
  [ "$(main_fp)" = "$MAIN_FP" ] || { echo "      메인 작업 폴더가 바뀌었다"; return 1; }
}
run_block() {
  local b=${1:-$BLOCK}
  b=${b/"$NJ0"/"N=$CN; J=$CJ"}
  snap
  ( cd "$CH" && env -i HOME="$CH$HSUF" USER=$TUSER PATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 \
      GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 ${XENV[@]+"${XENV[@]}"} bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
last_stage() { [ "$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }
origin_sha() { git --git-dir="$CUR/origin.git" rev-parse "refs/heads/$BR"; }
origin_unchanged() { [ "$(origin_sha)" = "${CASE_BASE:-$BASE_SHA}" ]; }
stopped_at() { has "⛔ 멈췄다" && has "$2" && origin_unchanged && last_stage "$1" && ! has "✅ 회수 push 끝" && untouched; }
pushed_ok() {  # $1 = 결속 수 (영수증 + 사후 검사) — 양성 공통
  local V=$CUR/verify DST=$RAWP/${CN}_$CJ JD want_files nb=$1 x rec out raw red   # rec · out · raw · red 는 아래 while read 가 쓴다 (전역이면 변이 셈 red 를 덮는다)
  JD=$(JDOF)
  [ "$(origin_sha)" != "$BASE_SHA" ] || { echo "      push 안 됨"; return 1; }
  rm -rf "$V"; git clone -q -b "$BR" "$CUR/origin.git" "$V" || return 1
  [ -z "$(git -C "$V" diff --name-status "$BASE_SHA" HEAD | awk -v d="$DST/" '!($1 == "A" && index($2, d) == 1)')" ] || { echo "      회수 폴더 밖 변경"; return 1; }
  [ -f "$V/kb/README_fake.md" ] && [ -f "$V/litdb/figures/x/fig.png" ] && [ -f "$V/$INP/111_0.45/SHA256SUMS" ] || { echo "      다른 파일이 지워졌다"; return 1; }
  ( cd "$V/$DST" && sha256sum -c --quiet RAW_SHA256SUMS && sha256sum -c --quiet SHA256SUMS ) || { echo "      RAW_SHA256SUMS · SHA256SUMS 실패"; return 1; }
  [ "$(git -C "$V" log -1 --format='%an <%ae>|%cn <%ce>')" = "ibb <ibb@localhost>|ibb <ibb@localhost>" ] || { echo "      커밋 작성자 · 커미터 ≠ ibb: $(git -C "$V" log -1 --format='%an <%ae>|%cn <%ce>')"; return 1; }
  ! grep -rqF -e SWAPPED_MARKER -e "! swapped" "$V/$DST" && ! grep -qx -e swapped -e 'RC=7 WALL_S=1' "$V/$DST/done.txt" || { echo "      회수본에 바꿔치기 글이 있다 (스냅숏이 아니다)"; return 1; }
  want_files=$( { cd "$JD" && find . -maxdepth 1 -type f ! -name '*.EXIT' -printf '%f\n'; echo "collect_$CJ.txt"; echo RAW_SHA256SUMS
                  [ -e "$CUR/mock/sacct_fail" ] || echo "sacct_$CJ.txt"; [ "$nb" -gt 0 ] && echo redaction_proof.txt; } | LC_ALL=C sort | tr '\n' ' ')
  [ "$(cd "$V/$DST" && ls -A | LC_ALL=C sort | tr '\n' ' ')" = "$want_files" ] || { echo "      파일 목록 다름: $(cd "$V/$DST" && ls -A | LC_ALL=C sort | tr '\n' ' ') ≠ $want_files"; return 1; }
  ! grep -rqF -e "$CH" -e "$CHP" -e "$T" "$V/$DST" || { echo "      홈 · 실제 경로 · 임시 경로 남음"; return 1; }
  ! grep -rqwF "$TUSER" "$V/$DST" || { echo "      계정 남음"; return 1; }
  for x in "$V/$DST"/*.out; do
    [ -z "$(awk 'p { if ($1 !~ /^~\/work\/ibb_jobs\/[^\/]+\/pseudo_local\/[^\/]+$/) print FILENAME; p = 0 } /PseudoPot\. #.*read from file:/ { p = 1 }' "$x")" ] || { echo "      PP 줄 가림 꼴 다름 ($x)"; return 1; }
  done
  grep -q "^     ~/work/ibb_jobs/${CN}_$CJ/pseudo_local/cl_pbe_v1.4.uspp.F.UPF$" "$V/$DST/03_gb_relax.out" || { echo "      PP 줄이 ~/work/ibb_jobs/${CN}_$CJ/pseudo_local 이 아니다"; return 1; }
  python3 -B "$REPO/tools/wad/gb_relax_parent_proofs.py" redaction --dir "$V/$DST" > "$CUR/redaction.txt" 2>&1; local rrc=$? nrc
  nrc=$(cd "$V/$DST" && ls -A | grep -cE '\.(receipt|postcheck)$')   # 볼 영수증 · 사후 검사 0 개면 끝 코드 3 (판정 아님 · 2026-12-16 리뷰 GL R10)
  if [ "$nrc" = 0 ]; then [ "$rrc" = 3 ] || { echo "      판독 (redaction --dir) — 볼 영수증 0 개인데 끝 코드 $rrc ≠ 3"; cat "$CUR/redaction.txt"; return 1; }
  else [ "$rrc" = 0 ] || { echo "      판독 (redaction --dir) 이 거부 (끝 코드 $rrc)"; cat "$CUR/redaction.txt"; return 1; }; fi
  [ "$(grep -c ': 가림 증명$' "$CUR/redaction.txt")" = "$nb" ] || { echo "      가림 증명 수 ≠ $nb"; cat "$CUR/redaction.txt"; return 1; }
  if [ "$nb" -gt 0 ]; then
    [ "$(sed -n 1p "$V/$DST/redaction_proof.txt")" = "SCHEMA=gb_relax redaction-proof v1" ] && [ "$(sed -n 2p "$V/$DST/redaction_proof.txt")" = "JOB=$CJ $CN" ] \
      && [ "$(grep -c '^BOUND ' "$V/$DST/redaction_proof.txt")" = "$nb" ] || { echo "      증명 머리 · 줄 수 다름"; return 1; }
    while read -r _ rec _ out raw red; do   # raw = 실행기가 적은 OUT_SHA256 · red = 회수 .out · raw = 원 잡 폴더 .out
      [ "${raw#raw=}" = "$(sed -n 's/^OUT_SHA256=//p' "$V/$DST/$rec")" ] && [ "${raw#raw=}" = "$(sha256sum < "$JD/$out" | cut -c1-64)" ] \
        && [ "${red#red=}" = "$(sha256sum < "$V/$DST/$out" | cut -c1-64)" ] && [ "${raw#raw=}" != "${red#red=}" ] || { echo "      증명 줄 값 다름 ($rec)"; return 1; }
    done < <(grep '^BOUND ' "$V/$DST/redaction_proof.txt")
  fi
  grep -qx "BOUND=$nb (영수증 $(ls "$JD"/*.receipt 2>/dev/null | wc -l) · 사후 검사 $(ls "$JD"/*.postcheck 2>/dev/null | wc -l) · 가리기 전 결속 확인 · redaction_proof.txt)" "$V/$DST/collect_$CJ.txt" \
    || { echo "      collect BOUND 줄 다름"; return 1; }
  [ ! -e "$CH/work/wt_fetch$CJ" ] && ! git -C "$CH/work/Yonghoon-DEM-DFT" worktree list | grep -q "wt_fetch$CJ" || { echo "      임시 worktree 남음"; return 1; }
  has "✅ 회수 push 끝" || return 1
  untouched
}

c01() { mk_case c01 gbrlx111 510111; run_block "${1:-}"
  chk "c01 양성 (111 · 영수증 4 · 다 수렴): push · 회수 폴더만 · 가린 회수 증명 4 줄 · 판독 4/4 가림 증명 · 누출 0 · 손대지 않음" pushed_ok 4
  chk "c01 collect — DONE RC=0 · STOPPED 없음 · 봉인 42f4aa1e · PP_LOCAL=bad (가짜 UPF) · 뺀 것 pseudo_local(d)" bash -c '
    c="$1/verify/$2/collect_510111.txt"; grep -qx "DONE=RC=0 WALL_S=[0-9]*" "$c" && grep -qx "STOPPED=없음" "$c" && grep -q "^SEAL=SHA256SUMS sha256 42f4aa1e" "$c" &&
    grep -q "^PP_LOCAL=bad " "$c" && grep -qx "SKIPPED=pseudo_local(d) " "$c" && grep -q "^510111|gbrlx111|COMPLETED|0:0|" "$1/verify/$2/sacct_510111.txt"' _ "$CUR" "$RAWP/gbrlx111_510111"; }
c02() { mk_case c02 gbrlx110 510110; run_block "${1:-}"
  chk "c02 양성 (110 · 04 실패 · 영수증 3 + 사후 검사 1 · STOPPED): push · 증명 4 줄 · 판독 4/4" pushed_ok 4
  chk "c02 collect DONE RC=4 · STOPPED 줄 · 증명에 04_open_relax.postcheck · 뺀 것에 tmp_04_open_relax(d)" bash -c '
    c="$1/verify/$2/collect_510110.txt"; grep -qx "DONE=RC=4 WALL_S=[0-9]*" "$c" && grep -q "^STOPPED=STOP 04_open_relax rc=4 (" "$c" &&
    grep -q "^BOUND 04_open_relax.postcheck OUT_SHA256 04_open_relax.out raw=" "$1/verify/$2/redaction_proof.txt" && grep -qx "SKIPPED=pseudo_local(d) tmp_04_open_relax(d) " "$c" &&
    grep -q "STOPPED STOP 04_open_relax rc=4" "$1/out.txt"' _ "$CUR" "$RAWP/gbrlx110_510110"; }
c03() { mk_case c03 gbrlx111 510111; local H=$CH JD; JD=$(JDOF)
  : > "$JD/04_open_relax.EXIT"; mkdir -p "$JD/exit_stop.lock"; echo "TAINTED 04_open_relax — 시험 (오염 표지 꼴)" > "$JD/04_open_relax.tainted"
  echo "[2026-12-17 12:00:00] 재개 거부 (rc=3 · 기존 done/STOP 보존): STOP: 시험 $H/work/ibb_jobs/x" > "$JD/resume_refused.log"; touch "$CUR/mock/sacct_fail"
  echo "# dirty" >> "$H/work/wt_gbsep/kb/README_fake.md"
  run_block "${1:-}"
  chk "c03 양성 (남은 EXIT · lock · 오염 표지 · 재개 거부 기록 · sacct 실패 · wt_gbsep 더러움) — 회수 (남은 wt_fetch worktree 는 12-16 부터 멈춤 = n30)" pushed_ok 4
  chk "c03 경고 줄 (오염 · EXIT · 재개 거부 끝 줄 가림 · sacct) · collect TAINTED · SKIPPED" bash -c '
    grep -q "⚠ 오염 표지" "$1/out.txt" && grep -q "⚠ 남은 EXIT 파일: 04_open_relax.EXIT" "$1/out.txt" && grep -q "⚠ 재개 거부 기록 (resume_refused.log) — 끝 줄: .*STOP: 시험 ~/work/ibb_jobs/x$" "$1/out.txt" &&
    grep -q "⚠ sacct 못 읽음" "$1/out.txt" && c="$1/verify/$2/collect_510111.txt" && grep -qx "TAINTED=04_open_relax.tainted " "$c" &&
    grep -qx "SKIPPED=04_open_relax.EXIT(f) exit_stop.lock(d) pseudo_local(d) " "$c" && grep -qx "EXIT_LEFT=04_open_relax.EXIT " "$c"' _ "$CUR" "$RAWP/gbrlx111_510111"; }
c04() { mk_case c04 gbrlx111 510112 sym; run_block "${1:-}"
  chk "c04 양성 (HOME 이 심볼릭 링크 · PP 줄에 실제 경로) — 실제 경로도 ~ 로 · 증명 4 줄 · 판독 4/4" pushed_ok 4; }
c05() { mk_case c05 gbrlx111 510111; local JD; JD=$(JDOF); rm -f "$JD"/*.receipt; run_block "${1:-}"
  chk "c05 양성 (영수증 · 사후 검사 0 — 증명 파일 안 씀 · BOUND=0)" pushed_ok 0
  chk "c05 증명 파일 없음 · 화면 '결속 0 개'" bash -c '[ ! -e "$1/verify/$2/redaction_proof.txt" ] && grep -q "결속 0 개" "$1/out.txt"' _ "$CUR" "$RAWP/gbrlx111_510111"; }
c06() { mk_case c06 gbrlx110 510114 sym; run_block "${1:-}"
  chk "c06 양성 (HOME 링크 · 실제 경로가 논리 경로 글자를 품음 · 110 실패 · 영수증 3 + 사후 검사 1 · PP 줄 = 실제 경로 · exit_stop.log = 논리 경로) — 둘 다 ~ 로 · 증명 4 줄 · 판독 4/4" pushed_ok 4
  chk "c06 회수 exit_stop.log 두 줄 다 '~/work/ibb_jobs/gbrlx110_510114' (논리 경로 가림) · 04 .out PP 줄 '~/work/ibb_jobs/…/pseudo_local' (실제 경로 가림) · 'data' 조각 없음" bash -c '
    d="$1/verify/$2"; [ "$(grep -c "~/work/ibb_jobs/gbrlx110_510114" "$d/exit_stop.log")" = 2 ] &&
    grep -qx "     ~/work/ibb_jobs/gbrlx110_510114/pseudo_local/s_pbe_v1.4.uspp.F.UPF" "$d/04_open_relax.out" && ! grep -rqF "data~" "$d" &&
    grep -q "^BOUND 04_open_relax.postcheck OUT_SHA256 04_open_relax.out raw=" "$d/redaction_proof.txt"' _ "$CUR" "$RAWP/gbrlx110_510114"; }

# ── 12-16 리뷰 GL 양성 (R1 스냅숏 · R3 별칭 가림 · git 신원) ──
c07() { mk_case c07 gbrlx111 510111; touch "$CUR/mock/swap_on_fetch" "$CUR/mock/swap_back"; run_block "${1:-}"
  chk "c07 양성 (R1 · fetch 때 잡 폴더 .out · .in · done.txt 를 바꿨다가 sacct 때 되돌림) — 스냅숏대로 회수 · 증명 raw = 영수증 · red = 회수 .out · 바꾼 글 없음" pushed_ok 4
  chk "c07 바꿔치기가 정말 일어났다 (원본 보관 셋)" test "$(ls "$CUR/mock/orig" 2>/dev/null | wc -l)" = 3; }
c08() { mk_case c08 gbrlx111 510111; touch "$CUR/mock/swap_on_redact" "$CUR/mock/swap_back"; run_block "${1:-}"
  chk "c08 양성 (R1 · 가림 직후 잡 폴더 .out · .in · done.txt 를 바꿨다가 sacct 때 되돌림 — 봉인 · done · 결속이 다 그 사이) — 스냅숏대로 회수" pushed_ok 4
  chk "c08 바꿔치기가 정말 일어났다 (원본 보관 셋)" test "$(ls "$CUR/mock/orig" 2>/dev/null | wc -l)" = 3; }
c09() { mk_case c09 gbrlx111 510111 hash; run_block "${1:-}"
  chk "c09 양성 (R3 · HOME 에 '#' — 전 판 sed 구분자) — 회수 · PP 줄 ~/work/ibb_jobs/…" pushed_ok 4; }
c10() { mk_case c10 gbrlx111 510112 sym; HSUF=/; : > "$CUR/mock/pwhome"   # passwd 홈 칸이 빔 (getent 가 홈을 못 줌) — 끝 '/' 를 passwd 홈이 덮지 못하게
  printf '%s\n' "note $PHY/scratch/run1" "note $T/symhome/scratch/run2" >> "$(JDOF)/03_gb_relax.err"; run_block "${1:-}"
  chk "c10 양성 (R3 · HOME 끝에 '/' · 링크 집 · passwd 홈 모름 · ~/work 밖 경로 (실제 · 논리)) — 회수 · PP 줄 ~/work/ibb_jobs/… ('~work' 아님)" pushed_ok 4
  chk "c10 회수본에 '~work' · '~scratch' 없음 · .err 두 줄 'note ~/scratch/run1' · 'note ~/scratch/run2'" bash -c '! grep -rqF -e "~work" -e "~scratch" "$1/verify/$2" &&
    grep -qx "note ~/scratch/run1" "$1/verify/$2/03_gb_relax.err" && grep -qx "note ~/scratch/run2" "$1/verify/$2/03_gb_relax.err"' _ "$CUR" "$RAWP/gbrlx111_510112"; }
c11() { mk_case c11 gbrlx111 510111 wlink; run_block "${1:-}"
  chk "c11 양성 (R3 · ~/work 가 <계정>_work 로 가는 링크 · PP 줄 = 그 실제 경로) — 회수 · 누출 0" pushed_ok 4
  chk "c11 ~/work 아래 잡 폴더 밖 실제 경로도 ~/work 로 (.err 줄)" bash -c 'grep -qx "cp ~/work/pseudo/cl_pbe_v1.4.uspp.F.UPF (~/work 아래 · 잡 폴더 밖 실제 경로)" "$1/verify/$2/03_gb_relax.err"' _ "$CUR" "$RAWP/gbrlx111_510111"; }
c12() { mk_case c12 gbrlx111 510111 hops; run_block "${1:-}"
  chk "c12 양성 (R3 · 링크 세 단 HOME · exit_stop.log 에 논리 · 중간 경로) — 회수 · 누출 0" pushed_ok 4
  chk "c12 exit_stop.log 두 줄 다 ~/work/ibb_jobs/gbrlx111_510111 (중간 경로도 가림)" bash -c '[ "$(grep -c "~/work/ibb_jobs/gbrlx111_510111" "$1/verify/$2/exit_stop.log")" = 2 ]' _ "$CUR" "$RAWP/gbrlx111_510111"; }
c13() { mk_case c13 gbrlx111 510111; echo "$T/pwhome" > "$CUR/mock/pwhome"; echo "note $T/pwhome/scratch/run1" >> "$(JDOF)/03_gb_relax.err"; run_block "${1:-}"
  chk "c13 양성 (R3 · passwd 홈이 HOME 과 다르고 기록에 그 경로) — 회수 · 그 경로도 ~ 로" pushed_ok 4
  chk "c13 .err 줄 'note ~/scratch/run1'" bash -c 'grep -qx "note ~/scratch/run1" "$1/verify/$2/03_gb_relax.err"' _ "$CUR" "$RAWP/gbrlx111_510111"; }
c14() { mk_case c14 gbrlx111 510111
  printf '[user]\n\tname = Real Person\n\temail = real@example.org\n[author]\n\tname = Real Author\n\temail = author@example.org\n[committer]\n\tname = Real Committer\n\temail = committer@example.org\n' > "$CUR/gitconfig"
  XENV=(GIT_CONFIG_GLOBAL="$CUR/gitconfig" GIT_AUTHOR_NAME="Real Person" GIT_AUTHOR_EMAIL=real@example.org GIT_COMMITTER_NAME="Real Person" GIT_COMMITTER_EMAIL=real@example.org); run_block "${1:-}"
  chk "c14 양성 (R3 · 셸에 GIT_AUTHOR_* · GIT_COMMITTER_* · git 설정 user.* · author.* · committer.*) — 커밋 작성자 · 커미터 = ibb" pushed_ok 4; }
c15() { mk_case c15 gbrlx111 510111 dotdot; run_block "${1:-}"
  chk "c15 양성 (R3 · HOME 링크 대상에 '..' — 링크를 글자로 풀면 틀리고 realpath 만 맞는 꼴) — 회수 · 누출 0" pushed_ok 4; }
c16() { mk_case c16 gbrlx111 510111 rundir; run_block "${1:-}"
  chk "c16 양성 (R3 · 잡 폴더가 집 아래 runs/ · ~/work/ibb_jobs/<잡> 은 링크 (실행기 RUN_DIR 꼴)) — PP 줄 ~/work/ibb_jobs/… (잡 폴더 별칭이 홈 별칭보다 먼저)" pushed_ok 4; }

neg() {  # $1 칸 · $2 이름 · $3 번호 · $4 단계 · $5 ⛔ 문구 조각 · $6 설명 · 나머지 = 손댈 명령
  local id=$1 nm=$2 jb=$3 st=$4 frag=$5 msg=$6; shift 6
  mk_case "$id" "$nm" "$jb"; "$@"; run_block "${MB:-}"
  chk "$id 음성 ($msg) — $st 에서 '$frag' 로 멈춤 · push 안 함 · 손대지 않음" stopped_at "$st" "$frag"; }
n01() { MB=${1:-} neg n01 gbrlx999 510111 "①" "은 이 블록 대상이 아니다" "이름이 셋 밖" true; }
n02() { MB=${1:-} neg n02 gbrlx111 FILL_JOBID "①" "가 숫자가 아니다" "잡 번호 자리표시" true; }
n03() { MB=${1:-} neg n03 gbrlx010r1 510113 "①" "봉인 sha256 이 아직 자리표시다" "gbrlx010r1 봉인 자리표시 (폴더는 있어도)" eval 'cp -a "$CH/work/ibb_jobs/gbrlx110_510110" "$(JDOF)"'; }
n04() { MB=${1:-} neg n04 gbrlx111 510111 "①" "이 아직 큐에 있다" "잡이 큐에 있음" eval 'printf "510110\n510111\n" > "$CUR/mock/queue"'; }
n05() { MB=${1:-} neg n05 gbrlx111 510111 "①" "squeue 조회 실패" "squeue 실패" eval 'echo 1 > "$CUR/mock/sq_rc"'; }
n06() { MB=${1:-} neg n06 gbrlx111 510111 "①" "잡 폴더 없음" "잡 폴더 없음" eval 'chmod -R u+w "$(JDOF)"; rm -rf "$(JDOF)"'; }
n07() { MB=${1:-} neg n07 gbrlx111 510111 "①" "done.txt 없음" "done.txt 없음" eval 'rm -f "$(JDOF)/done.txt"'; }
n08() { MB=${1:-} neg n08 gbrlx111 510111 "①" "'RC=N WALL_S=S' 한 줄이 아니다" "done.txt 두 줄" eval 'echo junk >> "$(JDOF)/done.txt"'; }
n09() { MB=${1:-} neg n09 gbrlx111 510111 "①" "done RC=0 인데 STOPPED.txt 가 있다" "RC=0 인데 STOPPED" eval 'echo "STOP 04_open_relax rc=4 (x)" > "$(JDOF)/STOPPED.txt"'; }
n10() { MB=${1:-} neg n10 gbrlx110 510110 "①" "인데 STOPPED.txt 가 'STOP …' 한 줄이 아니다" "RC=4 인데 STOPPED 없음" eval 'rm -f "$(JDOF)/STOPPED.txt"'; }
n11() { MB=${1:-} neg n11 gbrlx110 510110 "①" "인데 STOPPED.txt 가 'STOP …' 한 줄이 아니다" "STOPPED 두 줄" eval 'echo "STOP again" >> "$(JDOF)/STOPPED.txt"'; }
n12() { MB=${1:-} neg n12 gbrlx110 510110 "①" "인데 STOPPED.txt 가 'STOP …' 한 줄이 아니다" "STOPPED 머리가 STOP 아님" eval 'sed -i "s/^STOP/HALT/" "$(JDOF)/STOPPED.txt"'; }
n13() { MB=${1:-} neg n13 gbrlx111 510111 "①" "봉인 (SHA256SUMS) 과 다르다" "봉인 입력 바뀜" eval 'echo "! x" >> "$(JDOF)/03_gb_relax.in"'; }
n14() { MB=${1:-} neg n14 gbrlx111 510111 "①" "SHA256SUMS ≠ gbrlx111 봉인" "다시 봉인한 SHA256SUMS" eval 'J0=$(JDOF); echo "! x" >> "$J0/03_gb_relax.in"; ( cd "$J0" && L=$(awk "{print \$2}" SHA256SUMS) && sha256sum $L > S.n && mv S.n SHA256SUMS )'; }
n15() { MB=${1:-} neg n15 gbrlx111 510111 "①" "PSEUDO_SHA256 없음" "PP 목록 없음" eval 'rm -f "$(JDOF)/PSEUDO_SHA256"'; }
n16() { MB=${1:-} neg n16 gbrlx111 510111 "②" "PP 를 이 잡의 pseudo_local 밖에서 읽은 출력: 03_gb_relax.out" "PP 를 ~/work/pseudo 에서 읽은 출력 (영수증도 손으로 맞춤)" \
  eval 'J0=$(JDOF); sed -i "s#$J0/pseudo_local/#$CH/work/pseudo/#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n17() { MB=${1:-} neg n17 gbrlx111 510111 "③" "01_rigid_d08p00.receipt 가 가리기 전 잡 폴더 파일과 안 묶인다 (다른 줄: OUT_SHA256 )" "출력이 영수증 뒤에 바뀜" eval 'echo "     tail" >> "$(JDOF)/01_rigid_d08p00.out"'; }
n18() { MB=${1:-} neg n18 gbrlx111 510111 "③" "03_gb_relax.receipt 가 가리기 전 잡 폴더 파일과 안 묶인다 (다른 줄: RUNTIME_SHA256 )" "영수증 RUNTIME 다름" eval 'sed -i "s/^RUNTIME_SHA256=.*/RUNTIME_SHA256=$(printf "%064d" 0)/" "$(JDOF)/03_gb_relax.receipt"'; }
n19() { MB=${1:-} neg n19 gbrlx110 510110 "③" "04_open_relax.postcheck 가 가리기 전 잡 폴더 파일과 안 묶인다 (다른 줄: RC )" "사후 검사 RC ≠ done RC" eval 'echo "RC=5 WALL_S=100" > "$(JDOF)/done.txt"'; }
n20() { MB=${1:-} neg n20 gbrlx111 510111 "③" "02_rigid_d10p00.receipt — 02_rigid_d10p00.in 또는 02_rigid_d10p00.out 이 없다" "영수증의 출력 없음" eval 'rm -f "$(JDOF)/02_rigid_d10p00.out"'; }
n21() { MB=${1:-} neg n21 gbrlx111 510111 "③" "다른 줄: PP_SHA256 )" "PP 목록이 영수증 뒤에 바뀜" eval 'echo "# 시험 줄" >> "$(JDOF)/PSEUDO_SHA256"'; }
n22() { MB=${1:-} neg n22 gbrlx111 510111 "④" "~/work/wt_fetch510111 가 이미 있다 — 지우지 않는다" "~/work/wt_fetch510111 자리에 남의 폴더" eval 'mkdir -p "$CH/work/wt_fetch510111" && echo mine > "$CH/work/wt_fetch510111/notes.txt"'
  chk "n22 남의 폴더 그대로 (notes.txt)" bash -c '[ "$(cat "$1/work/wt_fetch510111/notes.txt" 2>/dev/null)" = mine ]' _ "$CH"; }
n23() { mk_case n23 gbrlx111 510111; local P=$CUR/pre; git clone -q -b "$BR" "$CUR/origin.git" "$P"
  echo "# changed" >> "$P/$INP/111_0.45/SHA256SUMS"; git -C "$P" -c user.name=t -c user.email=t@t commit -qam pre && git -C "$P" push -q origin "$BR"
  CASE_BASE=$(origin_sha); run_block "${1:-}"; chk "n23 음성 (origin 봉인 ≠ 잡 폴더 봉인) — ④ 에서 멈춤 · push 안 함" stopped_at "④" "SHA256SUMS 가 잡 폴더 것과 다르다"; CASE_BASE=""; }
n24() { mk_case n24 gbrlx111 510111; local P=$CUR/pre; git clone -q -b "$BR" "$CUR/origin.git" "$P"
  mkdir -p "$P/$RAWP/gbrlx111_510111"; echo x > "$P/$RAWP/gbrlx111_510111/old.txt"; git -C "$P" add -A && git -C "$P" -c user.name=t -c user.email=t@t commit -qm pre && git -C "$P" push -q origin "$BR"
  CASE_BASE=$(origin_sha); run_block "${1:-}"; chk "n24 음성 (목적 폴더가 origin 에 이미 있음) — ④ 에서 멈춤 · push 안 함" stopped_at "④" "가 origin 에 이미 있다"; CASE_BASE=""; }
n25() { MB=${1:-} neg n25 gbrlx111 510111 "①" "B 를 넘는 파일" "한 파일 60 MiB" eval 'truncate -s 60M "$(JDOF)/03_gb_relax.err"'; }
n26() { MB=${1:-} neg n26 gbrlx111 510111 "⑤" "계정 이름이 남았다 (파일:줄 03_gb_relax.err:" "계정 이름이 든 다른 경로" eval 'echo "scratch /scratch/$TUSER/run1" >> "$(JDOF)/03_gb_relax.err"'; }
n27() { MB=${1:-} neg n27 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "IPv4 주소" eval 'echo "btl_tcp: connect to 192.0.2.10 failed (RFC 5737 문서용 주소)" >> "$(JDOF)/03_gb_relax.err"'; }
n28() { MB=${1:-} neg n28 gbrlx111 510111 "①" "가림이 봉인 · 영수증 파일을 바꿨다: PSEUDO_SHA256" "PP 목록에 홈 경로 (영수증은 맞춤)" \
  eval 'J0=$(JDOF); echo "# $CH/work/pseudo" >> "$J0/PSEUDO_SHA256"; for x in "$J0"/*.receipt; do fixrc "$x"; done'; }
# ── 12-16 리뷰 GL 음성 ──
n29() { mk_case n29 gbrlx111 510111; touch "$CUR/mock/swap_on_fetch"; run_block "${1:-}"
  [ -d "$CUR/mock/orig" ] && cp -p "$CUR/mock/orig/"* "$(JDOF)/"   # 시험이 바꾼 것을 되돌린 뒤 '손대지 않음' 을 본다
  chk "n29 음성 (R1 · fetch 때 잡 폴더 .out · .in · done.txt 를 바꾸고 그대로) — ⑤ 에서 '회수 중에 바뀌었다' 로 멈춤 · push 안 함 · 손대지 않음" \
    stopped_at "⑤" "잡 폴더가 회수 중에 바뀌었다 (스냅숏과 다름: 01_rigid_d08p00.out 03_gb_relax.in done.txt)"; }
n30() { mk_case n30 gbrlx111 510111; local H=$CH
  git -C "$H/work/Yonghoon-DEM-DFT" worktree add -q --detach "$H/work/wt_fetch510111" HEAD && echo junk > "$H/work/wt_fetch510111/junk.txt"
  run_block "${1:-}"
  chk "n30 음성 (R5 · 앞 회가 남긴 이 저장소 worktree ~/work/wt_fetch510111) — ④ 에서 멈춤 · push 안 함 · 손대지 않음" stopped_at "④" "~/work/wt_fetch510111 가 이미 있다 — 지우지 않는다"
  chk "n30 남은 worktree 그대로 (junk.txt · 등록)" bash -c '[ "$(cat "$1/work/wt_fetch510111/junk.txt" 2>/dev/null)" = junk ] && git -C "$1/work/Yonghoon-DEM-DFT" worktree list | grep -q "wt_fetch510111"' _ "$H"; }
n31() { MB=${1:-} neg n31 gbrlx111 510111 "⑤" "홈 경로가 남았다 (파일:줄 03_gb_relax.err:" "R3 · 홈 경로로 시작하는 다른 경로 (<홈>_other — 전 판은 '~_other' 로 바꿔 올렸다)" eval 'echo "cp ${CH}_other/notes.txt" >> "$(JDOF)/03_gb_relax.err"'; }
n32() { MB=${1:-} neg n32 gbrlx111 510111 "⑤" "계정 이름이 남았다 (파일:줄 03_gb_relax.err:" "R3 · <계정>_tmp 경로 ('_' 도 경계 — grep -w 는 못 잡았다)" eval 'echo "scratch /scratch/${TUSER}_tmp/run1" >> "$(JDOF)/03_gb_relax.err"'; }
n33() { MB=${1:-} neg n33 gbrlx111 510111 "⑤" "계정 이름이 남았다 (파일:줄 ${TUSER}_notes.txt(파일 이름))" "R3 · 파일 이름에 계정" eval 'echo x > "$(JDOF)/${TUSER}_notes.txt"'; }
n34() { MB=${1:-} neg n34 gbrlx111 510111 "⑤" "호스트 이름이 남았다 (파일:줄 03_gb_relax.err:" "R3 · 로그인 노드 호스트 이름" eval 'echo "connected to ibbtestlogin port 22" >> "$(JDOF)/03_gb_relax.err"'; }
n35() { MB=${1:-} neg n35 gbrlx111 510111 "⑤" "⛔ 멈췄다 — 마지막" "R3 · 누출 검사가 깨짐 (끝 코드 2 · 아무 말 없음)" eval 'touch "$CUR/mock/check_fail"'; }
n36() { MB=${1:-} neg n36 gbrlx111 510111 "①" "잡 폴더에 회수가 쓰는 이름이 이미 있다: redaction_proof.txt" "잡 폴더에 심은 증명 파일" eval 'echo "SCHEMA=gb_relax redaction-proof v1" > "$(JDOF)/redaction_proof.txt"'; }
n37() { MB=${1:-} neg n37 gbrlx111 510111 "②" "PP 를 이 잡의 pseudo_local 밖에서 읽은 출력: 03_gb_relax.out" "다른 잡 (gbrlx110_510110) 의 pseudo_local (영수증은 맞춤)" \
  eval 'J0=$(JDOF); sed -i "s#$J0/pseudo_local/#$CH/work/ibb_jobs/gbrlx110_510110/pseudo_local/#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n38() { MB=${1:-} neg n38 gbrlx111 510111 "②" "PP 를 이 잡의 pseudo_local 밖에서 읽은 출력: 03_gb_relax.out" "'PseudoPot.  #' (빈칸 둘) + ~/work/pseudo (영수증은 맞춤)" \
  eval 'J0=$(JDOF); sed -i -e "s|PseudoPot\. #|PseudoPot.  #|" -e "s#$J0/pseudo_local/#$CH/work/pseudo/#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n39() { MB=${1:-} neg n39 gbrlx111 510111 "①" "잡 폴더를 스냅숏으로 복사하지 못했다" "R1 · 복사 중 한 파일이 링크로 바뀜 (흉내)" eval 'touch "$CUR/mock/cp_link"'; }
n39b() { MB=${1:-} neg n39b gbrlx111 510111 "①" "잡 폴더를 스냅숏으로 복사하지 못했다" "R1 · 복사 실패 코드" eval 'touch "$CUR/mock/cp_fail"'; }
n40() { MB=${1:-} neg n40 gbrlx111 510111 "⑤" "홈 경로가 남았다 (파일:줄 03_gb_relax.err:" "R3 · 홈 경로를 뒤에 품은 다른 경로 (/mirror<홈>/…)" eval 'echo "cp /mirror$CH/x" >> "$(JDOF)/03_gb_relax.err"'; }
n41() { MB=${1:-} neg n41 gbrlx111 510111 "②" "PP 를 이 잡의 pseudo_local 밖에서 읽은 출력: 03_gb_relax.out" "PP 줄 하나의 경로가 빈 줄 뒤 (PseudoPot 수 ≠ 읽은 PP 수)" \
  eval 'J0=$(JDOF); python3 -c "import sys; p=sys.argv[1]; s=open(p).read(); s=s.replace(\"read from file:\n\", \"read from file:\n\n\", 1); open(p, \"w\").write(s)" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n42() { MB=${1:-} neg n42 gbrlx111 510111 "②" "PP 를 이 잡의 pseudo_local 밖에서 읽은 출력: 03_gb_relax.out" "PP 경로 = pseudo_local/.. (폴더)" \
  eval 'J0=$(JDOF); sed -i "0,\#$J0/pseudo_local/cl_pbe_v1.4.uspp.F.UPF#s##$J0/pseudo_local/..#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n43() { MB=${1:-} neg n43 gbrlx111 510111 "②" "PP 를 이 잡의 pseudo_local 밖에서 읽은 출력: 03_gb_relax.out" "PP 경로 = pseudo_local/sub/<파일> (한 단 더)" \
  eval 'J0=$(JDOF); sed -i "s#$J0/pseudo_local/cl_#$J0/pseudo_local/sub/cl_#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n44() { MB=${1:-} neg n44 gbrlx111 510111 "④" "~/work/wt_fetch510111 가 이미 있다 — 지우지 않는다" "R5 · wt_fetch 자리에 끊어진 링크" eval 'ln -s "$T/nowhere" "$CH/work/wt_fetch510111"'; }
n45() { MB=${1:-} neg n45 gbrlx111 510111 "⑥" "커밋 작성자 · 커미터가 ibb 가 아니다" "R3 · 커밋 때 다른 작성자가 끼어듦 (가짜 git 이 GIT_AUTHOR_NAME 을 다시 넣음)" eval 'touch "$CUR/mock/id_sneak"'; }
n46() { MB=${1:-} neg n46 gbrlx111 510111 "①" "계정 이름 · 호스트 이름 · python3 중 없는 것이 있다" "R3 · 호스트 이름을 못 얻음 (hostname · uname 실패 — 호스트 이름 누출 검사가 빈 채로 돌면 안 된다)" \
  eval ': > "$CUR/mock/hostname"; printf "#!/bin/bash\nexit 1\n" > "$CUR/bin/uname"; chmod +x "$CUR/bin/uname"'; }
n47() { mk_case n47 gbrlx111 510111 wlink; echo "$WL" > "$CUR/mock/pwhome"; run_block "${1:-}"
  chk "n47 음성 (R3 · passwd 홈 = ~/work 링크 대상 — 한 별칭이 '~' 와 '~/work' 두 자리로 풀림) — ① 에서 멈춤 · push 안 함 · 손대지 않음" stopped_at "①" "홈 경로 별칭 하나가 두 자리로 풀린다"; }
n48() { MB=${1:-} neg n48 gbrlx111 510111 "⑤" "호스트 이름이 남았다 (파일:줄 03_gb_relax.err:" "R3 · 호스트 이름이 FQDN 이고 기록에 짧은 이름" \
  eval 'echo ibbtestlogin.cluster.example > "$CUR/mock/hostname"; echo "connected to ibbtestlogin port 22" >> "$(JDOF)/03_gb_relax.err"'; }

CASES="c01 c02 c03 c04 c05 c06 c07 c08 c09 c10 c11 c12 c13 c14 c15 c16 n01 n02 n03 n04 n05 n06 n07 n08 n09 n10 n11 n12 n13 n14 n15 n16 n17 n18 n19 n20 n21 n22 n23 n24 n25 n26 n27 n28 n29 n30 n31 n32 n33 n34 n35 n36 n37 n38 n39 n39b n40 n41 n42 n43 n44 n45 n46 n47 n48"

if [ "$MODE" = --mutate ]; then
  MT=(); MO=(); MN=(); MO2=(); MN2=()
  mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); MO2+=("${4:-}"); MN2+=("${5:-}"); }
  # ① 이름 · 번호 · 봉인 자리 · 계정/호스트/python3 · 큐 · 잡 폴더
  mut n01 '{ [ -n "$I" ] ||' '{ true ||'
  mut n02 '{ printf '\''%s\n'\'' "$J" | grep -qxE '\''[0-9]+'\'' ||' '{ true ||'
  mut n03 '{ printf '\''%s\n'\'' "$EXP" | grep -qxE '\''[0-9a-f]{64}'\'' ||' '{ true ||'
  mut n46 '{ [ -n "$U" ] && [ -n "$HN" ] && command -v python3 >/dev/null ||' '{ true ||'
  mut n46 '[ -n "$U" ] && [ -n "$HN" ] && command' '[ -n "$U" ] && command'                                     # 호스트 이름 빈칸을 안 보면 (누출 검사가 호스트 이름 없이 돈다)
  mut n04 '큐에서 빠진 뒤 다시"; false;; esac' '큐에서 빠진 뒤 다시"; true;; esac'
  mut n05 '{ SQ=$(squeue -u "$U" -h -o "%i") ||' '{ SQ=$(squeue -u "$U" -h -o "%i"; true) ||'
  mut n06 '{ [ -d "$JD" ] ||' '{ true ||'
  # ① 스냅숏 (R1) — 한 번 복사 · 보통 파일만 · EXIT 빼고
  mut n39 ' && [ -z "$(find "$S" -mindepth 1 ! -type f)" ] ||' ' ||'                                              # 복사본에 링크가 섞여도 지나감
  mut n39b '-exec cp -P -t "$S" -- {} + )' '-exec cp -P -t "$S" -- {} + ; true )'                                 # 복사 실패 코드를 버림
  mut c03 'find . -maxdepth 1 -type f ! -name '\''*.EXIT'\'' -exec cp' 'find . -maxdepth 1 -type f -exec cp'      # EXIT 도 복사 (회수에 섞임)
  mut n25 '[ -z "$BIG" ] ||' 'true ||'
  # ① 가림 (R3) — 별칭 · 경계 · 긴 것부터 · 예약 이름 · 봉인 파일
  mut c01 'o = rx.sub(lambda m: tb[m.group(1)], b)' 'o = b'                                                      # 가림을 끄면 ② PP 검사 · ⑤ 누출 검사가 잡는다
  mut c06 'o = rx.sub(lambda m: tb[m.group(1)], b)' 'o = rx.sub(lambda m: tb[m.group(1)], b) if n.endswith(".out") else b' 'sys.exit(1 if hit else 0)' 'sys.exit(0)'   # .out 만 가리고 누출 검사도 끄면 시험이 잡는다 (exit_stop.log)
  mut c10 'h = os.environ.get("HOME", "").rstrip("/")' 'h = os.environ.get("HOME", "")'                           # 끝 '/' 를 남기면 '~scratch' 꼴
  mut c12 'for _ in range(40):' 'for _ in range(0):'                                                             # 링크 중간 경로를 안 셈
  mut c15 'v = {p, os.path.realpath(p)}' 'v = {p}'                                                                # realpath 를 안 셈 ('..' 링크는 글자로 풀면 틀림)
  mut c13 'for home in [h] + ([ph.rstrip("/")] if ph.rstrip("/").startswith("/") else []):' 'for home in [h]:'   # passwd 홈을 안 셈
  mut c11 '(("", "~"), ("/work", "~/work"), ("/work/ibb_jobs/" + nj, "~/work/ibb_jobs/" + nj))' '(("", "~"), ("/work/ibb_jobs/" + nj, "~/work/ibb_jobs/" + nj))'   # ~/work 링크를 안 셈
  mut c16 '(("", "~"), ("/work", "~/work"), ("/work/ibb_jobs/" + nj, "~/work/ibb_jobs/" + nj))' '(("", "~"), ("/work", "~/work"))'   # 잡 폴더 링크 (RUN_DIR) 를 안 셈
  mut c16 'return sorted(t, key=lambda k: (-len(k), k))' 'return sorted(t)'                                       # 긴 것부터 끄기 (홈 별칭이 잡 폴더 별칭보다 먼저)
  mut n47 'if t.setdefault(x, rep) != rep:' 'if t.setdefault(x, rep) != rep and False:'                            # 두 자리로 풀리는 별칭을 그냥 둠
  mut n31 '+ rb")(?![" + NC + rb"])")' '+ rb")")'                                                                  # 뒤 경계 끄기 (<홈>_other → ~_other)
  mut n40 'rx = re.compile(rb"(?<![" + NC + rb"])(" +' 'rx = re.compile(rb"(" +'                                  # 앞 경계 끄기 (/mirror<홈> → /mirror~)
  mut n36 'r = [n for n in names if re.fullmatch(' 'r = [n for n in [] if re.fullmatch('                          # 예약 이름을 안 봄
  mut n28 'bad = [n for n in ch if re.search(' 'bad = [n for n in [] if re.search('                               # 봉인 · 영수증 파일이 바뀌어도 지나감
  # ① done · STOPPED · 봉인 · PP 목록 (스냅숏에서)
  mut n07 '{ [ -s "$S/done.txt" ] ||' '{ true ||'
  mut n08 '{ [ "$(grep -c . "$S/done.txt")" = 1 ] && [ -n "$DRC" ] ||' '{ true ||'
  mut n09 '{ [ ! -e "$S/STOPPED.txt" ] ||' '{ true ||'
  mut n10 '{ [ "$(grep -c . "$S/STOPPED.txt" 2>/dev/null)" = 1 ] && grep -q '\''^STOP'\'' "$S/STOPPED.txt" ||' '{ true ||'
  mut n11 '[ "$(grep -c . "$S/STOPPED.txt" 2>/dev/null)" = 1 ] && grep' 'true && grep'
  mut n12 'grep -q '\''^STOP'\'' "$S/STOPPED.txt" ||' 'true ||'
  mut n13 '{ ( cd "$S" && sha256sum -c --quiet SHA256SUMS ) ||' '{ true ||'
  mut n14 '{ [ "$(sha256sum < "$S/SHA256SUMS" | cut -c1-64)" = "$EXP" ] ||' '{ true ||'
  mut n15 '{ [ -s "$S/PSEUDO_SHA256" ] ||' '{ true ||'
  # R1 — 스냅숏 대신 잡 폴더를 다시 읽으면 (가림 직후 바꿔치기 = c08 이 잡는다)
  mut c08 'DRC=$(sed -nE '\''s/^RC=([0-9]+) WALL_S=[0-9]+$/\1/p'\'' "$S/done.txt")' 'DRC=$(sed -nE '\''s/^RC=([0-9]+) WALL_S=[0-9]+$/\1/p'\'' "$JD/done.txt")'
  mut c08 '[ "$(grep -c . "$S/done.txt")" = 1 ]' '[ "$(grep -c . "$JD/done.txt")" = 1 ]'
  mut c08 '{ ( cd "$S" && sha256sum -c --quiet SHA256SUMS ) ||' '{ ( cd "$JD" && sha256sum -c --quiet SHA256SUMS ) ||'
  mut c08 'HI=$(sha256sum < "$S/$n.in" | cut -c1-64)' 'HI=$(sha256sum < "$JD/$n.in" | cut -c1-64)'
  mut c08 'HO=$(sha256sum < "$S/$n.out" | cut -c1-64)' 'HO=$(sha256sum < "$JD/$n.out" | cut -c1-64)'
  # ② PP 줄 (R7 블록 쪽)
  mut n16 'bad.append(n)' 'pass'
  mut n37 'ok = ok and p.startswith(w) and' 'ok = ok and'                                                         # 이 잡 폴더 이름을 안 봄 (다른 잡의 pseudo_local 통과)
  mut n43 ' and "/" not in p[len(w):]' ''                                                                         # 한 단 더 들어간 경로 통과
  mut n42 ' and p[len(w):] not in ("", ".", "..")' ''                                                             # pseudo_local/.. 통과
  mut n41 'ok = len(re.findall(rb"PseudoPot\.\s*#", b)) == len(ps)' 'ok = True'                                    # PP 줄 수 대조 끄기
  mut n38 'PseudoPot\.[ \t]*#[ \t]*[0-9]+' 'PseudoPot\. #[ \t]*[0-9]+' 'rb"PseudoPot\.\s*#"' 'rb"PseudoPot\. #"'   # 빈칸 하나만 읽으면 (둘 다) 'PseudoPot.  #' 줄을 놓친다
  # ③ 결속 (스냅숏)
  mut n17 'cmp -s "$TMP/want" "$S/$r" ||' 'true ||'
  mut n19 '"$n" "$DRC" "$HI" "$HPP" "$HO" "$RT"' '"$n" "$(sed -n '\''s/^RC=//p'\'' "$S/$r")" "$HI" "$HPP" "$HO" "$RT"'   # 사후 검사 RC 를 자기 값으로 (done RC 대조 끄기)
  mut n18 '"$n" "$HI" "$HPP" "$HO" "$RT"' '"$n" "$HI" "$HPP" "$HO" "$(sed -n '\''s/^RUNTIME_SHA256=//p'\'' "$S/$r")"'  # 영수증 RUNTIME 을 자기 값으로 (정본 대조 끄기)
  mut n20 '[ -f "$S/$n.in" ] && [ -f "$S/$n.out" ] ||' 'true ||'
  mut n21 'HPP=$(sha256sum < "$S/PSEUDO_SHA256" | cut -c1-64)' 'HPP=$(sed -n '\''s/^PP_SHA256=//p'\'' "$(ls "$S"/*.receipt | head -1)")'   # PP 목록 대조를 영수증 자기 값으로
  mut c01 'printf '\''%s %s %s\n'\'' "$r" "$n.out" "$HO" >> "$TMP/bound"' ':'                                         # 결속 목록을 안 적으면
  mut c02 '"$n" "$DRC" "$HI" "$HPP" "$HO" "$RT"' '"$n" "0" "$HI" "$HPP" "$HO" "$RT"'                                    # 사후 검사 RC 를 0 으로 만들면 c02 가 ③ 에서 선다
  # ④ worktree (R5) · origin
  mut n22 '{ [ ! -e "$W" ] && [ ! -L "$W" ] ||' '{ true ||'
  mut n30 '{ [ ! -e "$W" ] && [ ! -L "$W" ] ||' '{ true ||'
  mut n30 '{ [ ! -e "$W" ] && [ ! -L "$W" ] || {' '{ [ ! -e "$W" ] && [ ! -L "$W" ] || git -C "$MAIN" worktree remove --force "$W" || {'   # 전 판처럼 지우고 가면 (남은 커밋을 잃는다)
  mut n44 ' && [ ! -L "$W" ] ||' ' ||'                                                                            # 끊어진 링크를 못 봄
  mut n23 '{ git -C "$W" show "HEAD:$I/SHA256SUMS" | cmp -s - "$S/SHA256SUMS" ||' '{ true ||'
  mut n24 '{ ! git -C "$W" cat-file -e "HEAD:$DST" 2>/dev/null ||' '{ true ||'
  mut c01 '&& git -C "$W" read-tree HEAD' ''                                                                              # 색인이 비면 블록의 색인 검사가 잡는다
  GUARD=$(grep -F '&& { [ -z "$(git -C "$W" diff --cached --name-status HEAD' <<< "$BLOCK" | sed 's/ \\$//')
  mut c01 '&& git -C "$W" read-tree HEAD' '' "$GUARD" ' && true'                                                        # 색인 검사도 끄면 시험이 잡는다
  # ⑤ 증명 · RAW · 누출 (R3) · 잡 폴더 = 스냅숏 (R1)
  mut c01 'if [ "$NB" -gt 0 ]; then' 'if false; then'                                                                     # 증명을 안 쓰면 판독이 거부
  mut c05 'if [ "$NB" -gt 0 ]; then' 'if [ "$NB" -ge 0 ]; then'                                                          # 결속 0 이면 증명 파일을 안 쓴다
  mut c01 '"$o" "$h" "$(sha256sum < "$G/$o" | cut -c1-64)"' '"$o" "$h" "$h"'                                             # red 에 원본 값
  mut c01 '"$o" "$h" "$(sha256sum < "$G/$o" | cut -c1-64)"' '"$o" "$(sha256sum < "$G/$o" | cut -c1-64)" "$(sha256sum < "$G/$o" | cut -c1-64)"'   # raw 에 가린 값
  mut c01 '"$o" "$h" "$(sha256sum < "$G/$o" | cut -c1-64)"' '"$o" "$h" "$(sha256sum < "$JD/$o" | cut -c1-64)"'         # red 를 잡 폴더에서 다시 읽으면 (전 판 R1)
  mut c01 '( cd "$G" && find . -maxdepth 1 -type f -printf' '( cd "$S" && find . -maxdepth 1 -type f -printf'          # RAW 를 가리기 전 사본으로
  mut n26 ', ("계정 이름이 남았다", wd(u))]' ']'
  mut n32 'rb"(?<![A-Za-z0-9])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9])"' 'rb"(?<![A-Za-z0-9_])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9_])"'   # '_' 를 글자로 (전 판 grep -w)
  mut n33 'rb"(?<![A-Za-z0-9])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9])"' 'rb"(?<![A-Za-z0-9_])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9_])"'
  mut n33 'if x.search(os.fsencode(n)):' 'if False:'                                                              # 파일 이름을 안 봄
  mut n34 'for h in sorted(set([hn, hn.split(".")[0]])' 'for h in sorted(set([])'                                  # 호스트 이름을 안 봄
  mut n48 'set([hn, hn.split(".")[0]])' 'set([hn])'                                                                 # 짧은 호스트 이름을 안 봄
  mut n27 'pats.append(("IP 주소 꼴이 있다", re.compile(IPRE)))' 'pats.append(("IP 주소 꼴이 있다", re.compile(b"(?!)")))'
  mut n31 '("홈 경로가 남았다", re.compile(' '("홈 경로가 남았다", re.compile(b"(?!)") or re.compile('            # 누출 검사의 홈 경로를 끄면 (가림 경계와 함께 봐야)
  mut n40 '("홈 경로가 남았다", re.compile(' '("홈 경로가 남았다", re.compile(b"(?!)") or re.compile('
  mut n35 '&& python3 -I "$TMP/rd.py" check "${N}_$J" "$G" "$U" "$PH" "$HN"' '&& { python3 -I "$TMP/rd.py" check "${N}_$J" "$G" "$U" "$PH" "$HN"; [ $? != 1 ]; }'   # 끝 코드 2 (깨짐) 를 '없음' 으로 (전 판 ! grep)
  mut n29 '&& python3 -I "$TMP/rd.py" same "$JD" "$S"' ''                                                          # 회수 끝 대조를 빼면
  mut n29 'd = sorted(set(x) ^ set(y)) + [n for n in x if n in y and open(os.path.join(jd, n), "rb").read() != open(os.path.join(s, n), "rb").read()]' 'd = sorted(set(x) ^ set(y))'   # 이름만 보고 바이트를 안 보면
  mut c03 'and not e.name.endswith(".EXIT")' ''                                                                    # 잡 폴더 쪽 EXIT 를 빼지 않으면 남은 EXIT 가 '바뀜' 으로 보인다
  # ⑥ 커밋 신원 (R3) · push 뒤 정리
  mut c14 'env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W"' 'git -C "$W"'
  mut c14 ' -c author.name=ibb -c author.email=ibb@localhost -c committer.name=ibb -c committer.email=ibb@localhost commit' ' commit'
  mut n45 '{ [ "$(git -C "$W" log -1 --format='\''%an <%ae> %cn <%ce>'\'')" = "ibb <ibb@localhost> ibb <ibb@localhost>" ] ||' '{ true ||'
  mut c01 '&& git -C "$MAIN" worktree remove --force "$W"' ''                                                             # push 뒤 정리
  red=0; tot=0
  for i in "${!MT[@]}"; do
    tgt=${MT[$i]}; old=${MO[$i]}; new=${MN[$i]}
    want "$tgt" || continue
    tot=$((tot+1))
    MB=${BLOCK/"$old"/"$new"}
    o2=${MO2[$i]}; n2=${MN2[$i]}
    if [ -n "$o2" ]; then M1=$MB; MB=${MB/"$o2"/"$n2"}; [ "$MB" != "$M1" ] || { echo "  ⚠ 변이 $tot ($tgt) — 둘째 글이 블록에 없다: $(printf '%s' "$o2" | cut -c1-70)"; continue; }; fi
    if [ "$MB" = "$BLOCK" ]; then echo "  ⚠ 변이 $tot ($tgt) — 찾을 글이 블록에 없다: $(printf '%s' "$old" | cut -c1-70)"; continue; fi
    b0=$bad; ok0=$ok; F0=$FAILED
    $tgt "$MB" > "$T/mut_$tot.log" 2>&1
    if [ "$bad" -gt "$b0" ]; then red=$((red+1)); echo "  ✓ 변이 $tot ($tgt) 빨강 — $(printf '%s' "$old" | cut -c1-70)"
    else echo "  ✗ 변이 $tot ($tgt) 초록으로 남음 — $(printf '%s' "$old" | cut -c1-70)"; fi
    bad=$b0; ok=$ok0; FAILED=$F0
  done
  echo "회수 블록 v2 변이 $red/$tot 빨강"; [ "$red" = "$tot" ]; exit $?
fi

CUR=""
RUNNER=$REPO/tools/wad/run_gb_relax_ibb.sbatch
chk "구조: 첫 줄 set +H" test "$(head -1 <<< "$BLOCK0")" = "set +H"
chk "구조: 둘째 줄 '검사용 · run 아님'" bash -c 'sed -n 2p <<< "$1" | grep -q "^# 검사용 · run 아님"' _ "$BLOCK0"
chk "구조: 셋째 줄 = '$NJ0' (잡마다 채우는 자리)" test "$(sed -n 3p <<< "$BLOCK0")" = "$NJ0"
chk "구조: bash -n 통과" bash -n <(printf '%s\n' "$BLOCK0")
chk "구조: 대상 브랜치 · 목적 폴더 · 잡 폴더 · worktree 꼴" bash -c 'grep -q "^B=claude/friendly-meitner-lldvar;" <<< "$1" && grep -qF "DST=$2/\${N}_\$J;" <<< "$1" &&
  grep -qF "JD=\$HOME/work/ibb_jobs/\${N}_\$J;" <<< "$1" && grep -qF "W=\$HOME/work/wt_fetch\$J;" <<< "$1"' _ "$BLOCK0" "$RAWP"
chk "구조: git push 는 마지막 줄에만 (인증 줄 뒤 없음 · 정리는 push 성공에 &&)" bash -c '
  [ "$(grep -c "git -C \"\$W\" push" <<< "$1")" = 1 ] &&
  tail -1 <<< "$1" | grep -qE "&& git -C \"\\\$W\" push origin HEAD:refs/heads/\\\$B && git -C \"\\\$MAIN\" worktree remove --force \"\\\$W\" && echo \"✅ 회수 push 끝"' _ "$BLOCK0"
chk "구조: 봉인 — gbrlx111 · gbrlx110 = 저장소 SHA256SUMS sha256 · gbrlx010r1 = 자리표시 + r1 입력 경로" bash -c '
  h1=$(sha256sum < "$2/111_0.45/SHA256SUMS" | cut -c1-64); h2=$(sha256sum < "$2/110_0.47/SHA256SUMS" | cut -c1-64)
  grep -qF "gbrlx111) I=$3/111_0.45; EXP=$h1;;" <<< "$1" && grep -qF "gbrlx110) I=$3/110_0.47; EXP=$h2;;" <<< "$1" &&
  grep -qF "gbrlx010r1) I=$4; EXP=FILL_AFTER_PREPARE_RERUN;;" <<< "$1" && grep -qF "*) I=; EXP=;;" <<< "$1"' _ "$BLOCK0" "$REPO/$INP" "$INP" "$R1P"
chk "구조: RT = 실행기 기본 RUNTIME_SHA256 = gb_rigid_separation.RUNTIME_LIB_SHA256 = 런타임 lib sha256" bash -c '
  rt=$(sed -nE "s/^RUNTIME_SHA256=\\\$\{RUNTIME_SHA256:-([0-9a-f]{64})\}$/\1/p" "$2"); lib=$(sha256sum < "$3/tools/lib/qe_gpu_runtime.sh" | cut -c1-64)
  py=$(sed -nE "s/^RUNTIME_LIB_SHA256 = \"([0-9a-f]{64})\".*/\1/p" "$3/tools/wad/gb_rigid_separation.py")
  [ -n "$rt" ] && [ "$rt" = "$lib" ] && [ "$rt" = "$py" ] && grep -qF "RT=$rt;" <<< "$1"' _ "$BLOCK0" "$RUNNER" "$REPO"
chk "구조: 영수증 · 사후 검사 printf 꼴 = 실행기 write_step_receipt · write_step_postcheck 꼴 (글자 그대로)" bash -c '
  r=$(grep -oF "printf '"'"'STEP=%s\nRC=0\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n'"'"'" "$2" | head -1)
  p=$(grep -oF "printf '"'"'STEP=%s\nRC=%s\nPOSTCHECK=ok\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n'"'"'" "$2" | head -1)
  [ -n "$r" ] && [ -n "$p" ] && grep -qF "$r" <<< "$1" && grep -qF "$p" <<< "$1"' _ "$BLOCK0" "$RUNNER"
chk "구조: 증명 SCHEMA 줄 = gb_relax_parent_proofs.REDACTION_SCHEMA · BOUND 꼴 = 그 모듈의 BOUND_RE" bash -c '
  s=$(sed -nE "s/^REDACTION_SCHEMA = \"(.*)\"$/\1/p" "$2"); [ -n "$s" ] && grep -qF "printf '"'"'SCHEMA=$s\nJOB=%s %s\n'"'"'" <<< "$1" &&
  grep -qF "printf '"'"'BOUND %s OUT_SHA256 %s raw=%s red=%s\n'"'"'" <<< "$1"' _ "$BLOCK0" "$REPO/tools/wad/gb_relax_parent_proofs.py"
chk "구조: ~/work/wt_gbsep 을 git 으로 안 건드린다 (말로만 나온다)" bash -c '! grep -E "git[^#]*wt_gbsep" <<< "$1" >/dev/null' _ "$BLOCK0"
chk "구조: 블록 · 문서에 홈 경로 · IPv4 · 계정 꼴 없음" bash -c '! grep -nE "/home/[a-z]|/Users/|([0-9]{1,3}\.){3}[0-9]{1,3}|@[0-9]{1,3}\.|ssh " "$1" >/dev/null' _ "$DOC"

# ── 12-16 리뷰 GL 구조 ──
rd_src() { sed -n "/<<'PY' &&\$/,/^PY\$/p" <<< "$1" | sed '1d;$d'; }
py36() {  # 표준입력 python 글이 python 3.6 문법으로 읽히고 f-문자열이 없나 (ibb 의 python3 판을 모른다 · 7 월 conda)
  python3 -I -c '
import ast, io, re, sys, tokenize
s = sys.stdin.read()
ast.parse(s, feature_version=(3, 6))
fs = getattr(tokenize, "FSTRING_START", -1)
bad = [t for t in tokenize.generate_tokens(io.StringIO(s).readline)
       if t.type == fs or (t.type == tokenize.STRING and "f" in re.match(r"[A-Za-z]*", t.string).group(0).lower())]
sys.exit(1 if bad else 0)' 2>/dev/null; }
rd_ok() { local s; s=$(rd_src "$BLOCK0"); [ "$(wc -l <<< "$s")" -gt 50 ] && py36 <<< "$s" \
  && ! py36 <<< "$s"$'\n''z = f"{1}"' && ! py36 <<< "$s"$'\n''if (y := 1): pass'; }
py_calls_ok() { local b=${BLOCK0//'command -v python3 >/dev/null'/}; b=${b//'python3 중'/}; b=${b//'python3 -I "$TMP/rd.py" '/}
  ! grep -q python3 <<< "$b" && [ "$(grep -o 'python3 -I "$TMP/rd.py" [a-z]*' <<< "$BLOCK0" | awk '{print $4}' | tr '\n' ' ')" = "redact pp check same " ]; }
jd_reads_ok() { [ "$(grep -o '"\$JD[^"]*"' <<< "$BLOCK0" | LC_ALL=C sort | uniq -c | awk '{print $1 $2}' | tr '\n' ' ')" = '5"$JD" 3"$JD/pseudo_local" ' ] \
  && [ "$(grep -o '\$JD' <<< "$BLOCK0" | wc -l)" = 8 ]; }
commit_id_ok() { [ "$(grep -c ' commit -q' <<< "$BLOCK0")" = 1 ] && grep -qF 'env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" -c user.name=ibb -c user.email=ibb@localhost -c author.name=ibb -c author.email=ibb@localhost -c committer.name=ibb -c committer.email=ibb@localhost commit -q' <<< "$BLOCK0" \
  && grep -qF '= "ibb <ibb@localhost> ibb <ibb@localhost>" ] ||' <<< "$BLOCK0"; }
no_rm_w_ok() { ! sed '$d' <<< "$BLOCK0" | grep -qE 'worktree remove|rm -rf? +"?\$W' && grep -qF '{ [ ! -e "$W" ] && [ ! -L "$W" ] ||' <<< "$BLOCK0"; }
chk "구조 (R3): 내장 python (rd.py) = python 3.6 문법 · f-문자열 없음 (자기 음성: f-문자열 · := 를 붙이면 잡는다)" rd_ok
chk "구조 (R3): python3 은 'python3 -I \"\$TMP/rd.py\" <redact · pp · check · same>' 로만 부른다 (현재 폴더 · 사용자 site 를 안 읽음)" py_calls_ok
chk "구조 (R1): 잡 폴더 (\$JD) 를 읽는 곳 = 있나 · 목록 둘 · 스냅숏 복사 · pseudo_local (정보) · 끝 대조 — 나머지는 다 스냅숏 · 가린 사본" jd_reads_ok
chk "구조 (R3): 커밋 한 번 = env -u GIT_AUTHOR_* · GIT_COMMITTER_* + -c user · author · committer = ibb · 그 뒤 작성자 · 커미터 확인" commit_id_ok
chk "구조 (R5): ~/work/wt_fetch 를 push 전에 지우지 않는다 (worktree remove · rm 은 마지막 줄 push 성공 뒤에만) · 있으면 멈춤" no_rm_w_ok

for c in $CASES; do want "$c" && "$c"; done
echo "회수 블록 v2 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
