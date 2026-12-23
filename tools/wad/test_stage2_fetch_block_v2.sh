#!/usr/bin/env bash
# =============================================================================
# test_stage2_fetch_block_v2.sh — DEM 03 2 단계 회수 블록 · push 블록 가짜 HOME 시험 (현행 실행기 잡 · 가린 회수 증명 · 12-22 회수 검사 계약)
#
#   bash tools/wad/test_stage2_fetch_block_v2.sh           # 구조 · 양성 · 음성 칸 (수는 끝 줄 · 문서 '시험' 절)
#   bash tools/wad/test_stage2_fetch_block_v2.sh --mutate  # 블록 검사를 한 줄씩 끄고 빨개지는지 → '변이 k/K 빨강' (회수 블록 mut · push 블록 pmut)
#   KEEP=1 · ONLY="c01 n17" · VERBOSE=1 · S2_FETCH_DOC=<다른 판 문서> · S2_PY=<블록이 부를 python3 — 예: 진짜 3.6> · S2_LC=LC_ALL=C (블록이 도는 로캘 · 기본 LANG=C.UTF-8)
#
# 블록 원문 = kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md 의 첫 ```bash 울타리 = 회수 블록 (셋째 줄 'N=… ; J=…' 만 칸마다 바꿔 끼운다) ·
#   둘째 ```bash 울타리 = push 블록 (셋째 줄 'N=… ; J=… ; D=…' — D 는 회수 블록이 찍은 내용 지문 · 두 번 돌린다: 표준 입력 끝 (push 0) → 화면의 여덟 글자).
#
# 계약 (문서 '회수 검사 계약') — 자동으로 막는 것은 글자 그대로의 홈 경로 · 계정 · 호스트 · IPv4 · IPv6 (⑤) 와 정한 파일 이름 · 정한 글자 · JSON · RAW_SHA256SUMS (마지막 문 — 회수 블록 ⑥ · push 블록 ②) 뿐이고
#   화면이 만드는 서식 (태그 · 강조 · 링크) 은 안 푼다 → 자유 형식 로그를 push 블록이 다 보여 주고 사람이 읽는다. n77 · n83e 가 그 '안 잡는' 꼴을 적어 둔 칸이다.
#
# 칸: c = 양성 · n · u · v = 회수 블록 음성 (까닭은 칸 설명) · pn · pp = push 블록 · gv = 12-22 GV (문 · 여덟 글자 · 새 끝 · 옛 블록 회수본 · 싼 고침 · gv20 부터 = Codex GV 회신: 보내는 곳 · 다시 읽기 · push 직전 글자 그대로 검사 · 보기 · 목록 실패) · gv30 부터 = 12-23 agy (⚑보조) GV 회신 · gvurl = 보내는 곳 대조 함수만 · pc = 저장소가 부분 사본 (ibb 꼴 · 다른 세션 파일의 내용을 안 받아 오는가) · gunit = 마지막 문만 · s01 · p00 · '구조' = 글자 대조.
#   옛 판의 칸 이름을 이어 쓴다 (12-21 '서식 목록' 판에서 서식 벗김 · 가드 · 목록만 보던 칸은 그 코드와 함께 뺐다 — 옛 글 = git 39c993af3).
#
# 가짜: HOME · bare origin (claude/friendly-meitner-lldvar · 옛 블록 칸은 evac 가지도) · squeue · sacct · getent · hostname (· uname) · pw.x · mpirun · ldd · nvidia-smi · UPF 넷 ·
#   git · python3 · cp · find · sha256sum · cat · id 는 진짜를 감싼 것 (바꿔치기 · 검사 깨짐 · 복사 · 목록 · sha256 이상 출력 · push 앞뒤 원격 움직임 · 옛 python 흉내 때만 끼어든다 ·
#   git 은 하나 더: 'remote get-url' 이 찍는 이 칸의 원격 경로를 우리 GitHub 주소로 바꿔 찍는다 — 그 밖의 주소는 진짜 git 이 찍은 그대로라 블록이 멈춘다)
# 진짜: bash · coreutils · git · sha256sum · awk · sed · find · python3 · 실행기 · 런타임 lib · gb_relax_parent_proofs.py (push 된 폴더 판독)
#
# ⛔ 못 하는 것: 진짜 ibb (Slurm squeue/sacct 출력 · 인증 · git 판) · 진짜 QE 출력 (PP 줄은 R0 탐침 실물 출력과 같은 꼴로 흉내) ·
#   실행기가 정말 영수증을 썼는지 (블록 ③ 도 못 가린다 — 문서 '못 하는 것') · 진짜 옛 python (gv19 는 지금 python 에서 UTF-8 모드를 끈 흉내 · 진짜는 S2_PY 로 따로 돌린다) · 옛 블록 칸 (gv04 · gv12 · pc02) 은 이 저장소에 커밋 39c993af3 이 있어야 돈다 ·
#   root 로 돌리면 실행기를 setpriv 로 DAC 우회 권한을 빼고 돌린다 (안 빼면 pseudo_local 읽기 전용 검사가 root 에게 안 걸린다 · setpriv 없으면 멈춘다).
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
GHU=https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git   # 가짜 원격이 찍는 주소 (우리 저장소 · 칸마다 mock 으로 바꾼다)
REAL_GIT=$(command -v git); REAL_PY=$(command -v "${S2_PY:-python3}"); BLC=${S2_LC:-LANG=C.UTF-8}; REAL_CP=$(command -v cp); REAL_SHA=$(command -v sha256sum); REAL_FIND=$(command -v find); REAL_CAT=$(command -v cat); REAL_ID=$(command -v id)
[ -x "$REAL_GIT" ] && [ -x "$REAL_PY" ] && [ -x "$REAL_CP" ] && [ -x "$REAL_SHA" ] && [ -x "$REAL_FIND" ] && [ -x "$REAL_CAT" ] && [ -x "$REAL_ID" ] || { echo "⛔ git · python3 (S2_PY) · cp · sha256sum · find · cat · id 를 못 찾는다"; exit 2; }

BLOCK0=$(awk '/^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 찾았다: $DOC (첫 bash 울타리)"; exit 2; }
grep -qxF "$NJ0" <<< "$BLOCK0" || { echo "⛔ 블록에 '$NJ0' 줄이 없다"; exit 2; }
BLOCK=$BLOCK0
NJD0='N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST'
PBLOCK0=$(awk '/^```bash$/ {n++; if (n == 2) {b=1; next}} b && /^```$/ {exit} b {print}' "$DOC")   # push 블록
[ -z "$PBLOCK0" ] || grep -qxF "$NJD0" <<< "$PBLOCK0" || { echo "⛔ push 블록에 '$NJD0' 줄이 없다"; exit 2; }
PBLOCK=$PBLOCK0
HEAD0='{ ( set +f +C && IFS=$'"'"' \t\n'"'"' && shopt -u nocasematch nullglob failglob nocaseglob && { unset -v GLOBIGNORE GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG_NOSYSTEM 2>/dev/null && LEV=$(git rev-parse --local-env-vars 2>/dev/null) && [ -n "$LEV" ] && unset -v $LEV 2>/dev/null || { echo "⛔ 부른 셸의 GLOBIGNORE · GIT_* 를 못 풀었다 (읽기 전용 · git 이 안 돎) — 새 셸에서 다시"; false; }; }'   # 두 블록 서브셸 머리 (글자 그대로)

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
mkdir -p "$FX/repo/tools/wad" "$FX/repo/tools/lib" "$FX/bin" "$FX/mpi/lib" "$FX/mpi/bin" "$FX/outs_111" "$FX/outs_110" "$FX/outs_r1" "$FX/jobs/plain" "$FX/jobs/sym" \
  && cp "$REPO/tools/wad/run_gb_relax_ibb.sbatch" "$FX/repo/tools/wad/" && cp "$REPO/tools/lib/qe_gpu_runtime.sh" "$FX/repo/tools/lib/" || die "시험 폴더 준비 실패"
# 가짜 출력 — 면마다 실제 입력에서 (원자 · 격자 · 입력 이름 · 열린 면 전기장 줄) · 111 = 넷 다 수렴 · 110 = 04 만 BFGS 미수렴 (JOB DONE 은 있다)
python3 -B - "$REPO/tools/wad" "$REPO/$INP" "$FX" "$REPO/$R1P" <<'PY' || die "가짜 출력을 못 만든다"
import os, sys
sys.path.insert(0, sys.argv[1])
import gb_rigid_separation as g
inp, fx, r1 = sys.argv[2], sys.argv[3], sys.argv[4]
PP = "".join(f"     PseudoPot. # {i + 1} for {e:<2s} read from file:\n     @PP@/{u}\n     MD5 check sum: {m}\n     Pseudo is Ultrasoft, Zval =  7.0\n\n"
             for i, (e, u, m) in enumerate([("Cl", "cl_pbe_v1.4.uspp.F.UPF", "fc6f6913ecf08c9257cb748ef0700058"),
                                            ("Li", "li_pbe_v1.4.uspp.F.UPF", "e912e257baa3777c20ea3d68f190483c"),
                                            ("P", "P.pbe-n-rrkjus_psl.1.0.0.UPF", "8b930f418f0a4573dca56cd030ffe088"),
                                            ("S", "s_pbe_v1.4.uspp.F.UPF", "88d86576ff6df21479756cfb9bdac1df")]))


def with_pp(t):  # PP 줄은 머리 (프로그램 줄 · 입력 이름 · 격자) 뒤
    k = t.index("\n\n", t.index("Program PWSCF")) + 2
    return t[:k] + PP + t[k:]


def one(face, n, good, base=inp):
    txt = open(os.path.join(base, face, n + ".in")).read()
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
# r1 (발급한 010_0.25_r1 · 단계 02_open_relax_r1 하나 · 수렴 — 12-17 리뷰 GM P3 · 010r1 회수 칸)
open(os.path.join(fx, "outs_r1", "02_open_relax_r1.out.tpl"), "w").write(one(os.path.basename(r1), "02_open_relax_r1", True, base=os.path.dirname(r1)))
PY
# r2 (12-23 · 010r2 회수 칸): 저장소의 r1 회수본 + 가짜 임시 폴더 → gb_relax_rerun2.prepare (ibb 에서 쓴 그 함수) → 새 입력 · 이어받기 자리 · 이어받은 꼴의 출력
mkdir -p "$FX/r2" "$FX/outs_r2" && python3 -B - "$REPO" "$FX" <<'PY' || die "010r2 입력을 못 만든다"
import os, re, shutil, sys
repo, fx = sys.argv[1:3]
sys.path.insert(0, os.path.join(repo, "tools", "wad"))
import gb_relax_rerun2 as r2
import test_gb_second_rerun_read as t2
R1 = os.path.join(repo, r2.R1_REPO_DIR)
j1 = os.path.join(fx, "r2", os.path.basename(R1))
shutil.copytree(R1, j1)
src = r2.read_r1(j1)
t2.scratch(j1, src)
raw = re.search(r"(?m)^OUT_SHA256=([0-9a-f]{64})$", open(os.path.join(R1, r2.TAG_OLD + ".postcheck")).read()).group(1)   # ibb 원본 출력의 지문 (저장소 것은 가린 회수본)
sha, r2.MIN_FREE_GB = r2.sha_file, 0.0
r2.sha_file = lambda p: raw if p.endswith(r2.TAG_OLD + ".out") else sha(p)
r2.prepare(j1, os.path.join(fx, "r2", "input_gbrlx010r2"), os.path.join(fx, "r2", r2.STATE_NAME), say=lambda *a: None)
PP = "".join(f"     PseudoPot. # {i + 1} for {e:<2s} read from file:\n     @PP@/{u}\n     MD5 check sum: {m}\n     Pseudo is Ultrasoft, Zval =  7.0\n\n"
             for i, (e, u, m) in enumerate([("Cl", "cl_pbe_v1.4.uspp.F.UPF", "fc6f6913ecf08c9257cb748ef0700058"),
                                            ("Li", "li_pbe_v1.4.uspp.F.UPF", "e912e257baa3777c20ea3d68f190483c"),
                                            ("P", "P.pbe-n-rrkjus_psl.1.0.0.UPF", "8b930f418f0a4573dca56cd030ffe088"),
                                            ("S", "s_pbe_v1.4.uspp.F.UPF", "88d86576ff6df21479756cfb9bdac1df")]))
o = t2.fake_out(src)
k = o.index("\n\n", o.index("Program PWSCF")) + 2
open(os.path.join(fx, "outs_r2", r2.TAG_NEW + ".out.tpl"), "w").write(o[:k] + PP + o[k:])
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
mksrc() {  # $1 = 입력 폴더 (저장소 상대 · $INP/111_0.45 · $R1P) → $FX/src_<이름> (PP 목록만 가짜 UPF 지문 · 봉인 밖이라 SHA256SUMS 는 그대로)
  local S=$FX/src_${1##*/} I=$REPO/$1; [[ $1 = /* ]] && I=$1   # 절대 경로 = 저장소 밖 (010r2 의 새 입력)
  rm -rf "$S"; cp -r "$I" "$S" || return 1
  mkupf "$FX/upf"; ( cd "$FX/upf" && awk '{print $2}' "$I/PSEUDO_SHA256" | xargs sha256sum ) > "$S/PSEUDO_SHA256"
}
run_runner() {  # $1 = 집 · $2 = 잡 이름 · $3 = 잡 번호 · $4 = 입력 폴더 (저장소 상대) · $5 = 가짜 출력 폴더 · $6 = 장 수 (그 폴더 R0.txt 가 통과로 적은 장 수 · CPU 장마다 4)
  local S=$FX/src_${4##*/} sums pps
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
run_runner "$T/home" gbrlx111 510111 "$INP/111_0.45" "$FX/outs_111" 3; RC1=$?
run_runner "$T/home" gbrlx110 510110 "$INP/110_0.47" "$FX/outs_110" 4; RC2=$?
run_runner "$T/symhome" gbrlx111 510112 "$INP/111_0.45" "$FX/outs_111" 3; RC3=$?
run_runner "$T/symhome" gbrlx110 510114 "$INP/110_0.47" "$FX/outs_110" 4; RC4=$?
run_runner "$T/home" gbrlx010r1 510113 "$R1P" "$FX/outs_r1" 3; RC5=$?   # 12-17 리뷰 GM P3 — 발급한 r1 입력 그대로 (회수 칸 봉인 035ad112…)
J1=$T/home/work/ibb_jobs/gbrlx111_510111; J2=$T/home/work/ibb_jobs/gbrlx110_510110; J3=$PHY/work/ibb_jobs/gbrlx111_510112; J4=$PHY/work/ibb_jobs/gbrlx110_510114
J5=$T/home/work/ibb_jobs/gbrlx010r1_510113
run_runner "$T/home" gbrlx010r2 510115 "$FX/r2/input_gbrlx010r2" "$FX/outs_r2" 3; RC6=$?   # 12-23 — 010 두 번째 잇기 (새 입력은 저장소 밖)
J6=$T/home/work/ibb_jobs/gbrlx010r2_510115
[ "$RC6" = 0 ] && [ "$(ls "$J6"/*.receipt | wc -l)" = 1 ] && [ -f "$J6/02_open_relax_r2.receipt" ] && [ ! -e "$J6/STATE.txt" ] || { tail -n 5 "$FX/run_510115.log"; die "010r2 잡 폴더 꼴이 예상과 다르다 (rc $RC6)"; }
[ "$RC1" = 0 ] && [ "$RC3" = 0 ] && [ "$RC2" = 4 ] && [ "$RC4" = 4 ] && [ "$RC5" = 0 ] || { tail -n 5 "$FX"/run_*.log; die "실행기 rc 111=$RC1 · 110=$RC2 · 111(링크)=$RC3 · 110(링크)=$RC4 · r1=$RC5 (0 · 4 · 0 · 4 · 0 이어야)"; }
# EXIT 도우미 꼴 기록 — 도우미는 $HOME (논리 경로) 로 적는다 (402147 실물 exit_stop.log 꼴) · 실행기 PP 줄은 실제 경로 (readlink -f .)
printf '%s\n' "[2026-12-17 09:00:00 KST] 시작 — 잡 510114 · $T/symhome/work/ibb_jobs/gbrlx110_510114 · 04_open_relax · prefix 04_open_relax" \
  "[2026-12-17 09:40:10 KST] EXIT 생성 $T/symhome/work/ibb_jobs/gbrlx110_510114/04_open_relax.EXIT · BFGS 줄 3" > "$J4/exit_stop.log" || die "exit_stop.log 실패"
[ "$(ls "$J1"/*.receipt | wc -l)" = 4 ] && [ ! -e "$J1/STOPPED.txt" ] && grep -qx 'RC=0 WALL_S=[0-9]*' "$J1/done.txt" \
  && [ "$(ls "$J2"/*.receipt | wc -l)" = 3 ] && [ -f "$J2/04_open_relax.postcheck" ] && grep -q '^STOP 04_open_relax rc=4 (' "$J2/STOPPED.txt" \
  && [ "$(ls "$J4"/*.receipt | wc -l)" = 3 ] && [ -f "$J4/04_open_relax.postcheck" ] && grep -q '^STOP 04_open_relax rc=4 (' "$J4/STOPPED.txt" \
  && grep -qF "$J1/pseudo_local/cl_pbe_v1.4.uspp.F.UPF" "$J1/01_rigid_d08p00.out" && grep -qF "$J3/pseudo_local/s_pbe_v1.4.uspp.F.UPF" "$J3/04_open_relax.out" \
  && grep -qF "$J4/pseudo_local/s_pbe_v1.4.uspp.F.UPF" "$J4/04_open_relax.out" && ! grep -qF "     $T/symhome/work" "$J4/04_open_relax.out" \
  && grep -qF "$T/symhome/work/ibb_jobs/gbrlx110_510114 " "$J4/exit_stop.log" \
  && [ "$(ls "$J5"/*.receipt | wc -l)" = 1 ] && [ -f "$J5/02_open_relax_r1.receipt" ] && grep -qF "$J5/pseudo_local/s_pbe_v1.4.uspp.F.UPF" "$J5/02_open_relax_r1.out" \
  || die "실행기가 만든 잡 폴더 꼴이 예상과 다르다 (영수증 4 · 3+사후 검사 · PP 줄 실제 경로 · 링크 집 110 은 PP 실제 경로 + exit_stop.log 논리 경로 · r1 영수증 1)"
for j in "$J1" "$J2" "$J3" "$J4" "$J5" "$J6"; do canon "$j" || die "정본 목록 바꿔 끼우기 실패 $j"; done
mkdir -p "$FX/jobs/plain/state_gbrlx010r2" && cp -a "$J1" "$J2" "$J5" "$J6" "$FX/r2/input_gbrlx010r2" "$FX/jobs/plain/" && cp -a "$FX/r2/state_gbrlx010r2/STATE.txt" "$FX/jobs/plain/state_gbrlx010r2/" && cp -a "$J3" "$J4" "$FX/jobs/sym/" || die "잡 폴더 보관 실패"
# 집 꼴 다섯 (12-16 리뷰 GL) — 실행기 PP 줄은 잡 폴더 실제 경로 (readlink -f .) 라 그 자리 실제 경로로 옮긴다
WL=$T/scratch/${TUSER}_work   # ~/work 링크가 가는 곳 (계정 이름 + '_' — grep -w 가 못 잡던 꼴)
for k in hash wlink hops dotdot rundir fakealias under; do mkdir -p "$FX/jobs/$k" && cp -a "$FX/jobs/plain/." "$FX/jobs/$k/" || die "잡 폴더 복사 실패 $k"; done
relocate "$FX/jobs/hash" "$T/home/" "$T/ho#me/" && relocate "$FX/jobs/wlink" "$T/home/work/" "$WL/" && relocate "$FX/jobs/hops" "$T/home/" "$T/hopreal/h/" \
  && relocate "$FX/jobs/dotdot" "$T/home/" "$T/dd/z/h/" && relocate "$FX/jobs/rundir" "$T/home/work/ibb_jobs/" "$T/home/runs/" \
  && relocate "$FX/jobs/fakealias" "$T/home/" "$T/fa/z/home/" && relocate "$FX/jobs/under" "$T/home/" "$T/ho_me/" || die "잡 폴더 옮기기 실패"   # under = '_' 든 집 (12-18 GQ P1-2)
printf '%s\n' "[2026-12-17 09:00:00 KST] 시작 — 잡 510111 · $T/hop1/work/ibb_jobs/gbrlx111_510111 · 04_open_relax" \
  "[2026-12-17 09:40:10 KST] EXIT 생성 $T/hop2/h/work/ibb_jobs/gbrlx111_510111/04_open_relax.EXIT · BFGS 줄 3" > "$FX/jobs/hops/gbrlx111_510111/exit_stop.log" \
  && echo "cp $WL/pseudo/cl_pbe_v1.4.uspp.F.UPF (~/work 아래 · 잡 폴더 밖 실제 경로)" >> "$FX/jobs/wlink/gbrlx111_510111/03_gb_relax.err" || die "기록 꼴 쓰기 실패"

# ── 가짜 origin — 실제 111 · 110 입력 + 회수와 상관없는 파일 둘 ──
mkorigin() {
  local S=$T/src; rm -rf "$S"; mkdir -p "$S/$INP" "$S/litdb/figures/x" "$S/kb"
  cp -r "$REPO/$INP/111_0.45" "$REPO/$INP/110_0.47" "$S/$INP/" && mkdir -p "$S/${R1P%/*}" && cp -r "$REPO/$R1P" "$S/$R1P"
  echo "keep me" > "$S/kb/README_fake.md"; printf 'PNG\0fake' > "$S/litdb/figures/x/fig.png"
  git -C "$S" init -q -b "$BR" && git -C "$S" -c user.name=t -c user.email=t@t add -A && git -C "$S" -c user.name=t -c user.email=t@t commit -q -m "fake base" \
    && git clone -q --bare "$S" "$T/origin.git" \
    && printf '#!/bin/sh\ncat >> ../mock/received\n' > "$T/origin.git/hooks/pre-receive" && chmod +x "$T/origin.git/hooks/pre-receive"   # 12-21 GT — 받은 push 를 칸의 mock/received 에 적는다 (회수 블록 0 번 · push 블록 1 번)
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

mk_case() {  # $1 = 칸 · $2 = 잡 이름 · $3 = 잡 번호 · [$4 = 집 꼴: (빈칸) 보통 · sym · hash · wlink · hops · dotdot · rundir · fakealias · under · partial (보통 집 + 부분 사본 저장소)]
  CUR=${T:?}/c/$1; CN=$2; CJ=$3; HSUF=""; XENV=(); PPRE=""; EOFPUSH=""; CREF0=""; JS=${4:-plain}
  chmod -R u+w "$CUR" "${T:?}/home" "$PHY" "${T:?}/ho#me" "${T:?}/ho_me" "${T:?}/scratch" "${T:?}/hopreal" "${T:?}/dd" "${T:?}/fa" "${T:?}/pwhome2" "${T:?}/alt" 2>/dev/null
  rm -rf -- "$CUR" "${T:?}/home" "${PHY:?}" "${T:?}/ho#me" "${T:?}/ho_me" "${T:?}/scratch" "${T:?}/hopreal" "${T:?}/hop1" "${T:?}/hop2" "${T:?}/dd" "${T:?}/ddh" \
    "${T:?}/fa" "${T:?}/fah" "${T:?}/pwhome2" "${T:?}/alt"
  mkdir -p "$CUR/bin" "$CUR/mock" "$T/home" "$PHY"
  case "$JS" in
    sym) CH=$T/symhome; CHP=$PHY;;
    hash) CH="$T/ho#me"; CHP=$CH; mkdir -p "$CH";;
    under) CH="$T/ho_me"; CHP=$CH; mkdir -p "$CH";;   # '_' 든 집 (12-18 GQ P1-2 — 'ho_**me**' 처럼 밑줄 라벨 + 강조로 갈린 홈 경로)
    wlink) CH=$T/home; CHP=$T/home; mkdir -p "$WL" && ln -s "$WL" "$CH/work";;
    hops) CH=$T/hop1; CHP=$T/hopreal/h; mkdir -p "$CHP" && ln -s "$T/hopreal" "$T/hop2" && ln -s "$T/hop2/h" "$CH";;
    dotdot) CH=$T/ddh; CHP=$T/dd/z/h; mkdir -p "$CHP" "$T/dd/z/q" "$T/dd/b" && ln -s "$T/dd/z/q" "$T/dd/b/c" && ln -s "$T/dd/b/c/../h" "$CH";;
    fakealias) CH=$T/fah; CHP=$T/fa/z/home; mkdir -p "$CHP" "$T/fa/z/sub" "$T/fa/b/home" && ln -s "$T/fa/z/sub" "$T/fa/b/c" && ln -s "$T/fa/b/c/../home" "$CH";;   # base/b/home = 다른 실제 폴더
    *) CH=$T/home; CHP=$T/home;;
  esac
  [ "$(cd "$CH" && pwd -P)" = "$CHP" ] || { echo "      집 꼴 $JS 차림 실패"; return 1; }
  mkdir -p "$CH/work/ibb_jobs" "$CH/work/pseudo"
  cp -r "$T/origin.git" "$CUR/origin.git"
  if [ "$JS" = partial ]; then   # 12-22 GV — ibb 저장소 꼴 (git clone --filter=blob:none --no-checkout): 로컬에 없는 파일 내용은 쓰는 순간 origin 에서 받아 온다
    git --git-dir="$CUR/origin.git" config uploadpack.allowFilter true && git --git-dir="$CUR/origin.git" config uploadpack.allowAnySHA1InWant true \
      && git clone -q --no-checkout --filter=blob:none "file://$CUR/origin.git" "$CH/work/Yonghoon-DEM-DFT" || { echo "      부분 사본 차림 실패"; return 1; }
  else git clone -q "$CUR/origin.git" "$CH/work/Yonghoon-DEM-DFT" 2>/dev/null; fi
  git -C "$CH/work/Yonghoon-DEM-DFT" worktree add -q --detach "$CH/work/wt_gbsep" HEAD
  if [ "$JS" = rundir ]; then   # 실행기 RUN_DIR 꼴 — 잡 폴더는 집 아래 runs/ 에 있고 ~/work/ibb_jobs/<잡> 은 그 링크
    mkdir -p "$CH/runs" && cp -a "$FX/jobs/rundir/." "$CH/runs/" && for x in "$CH/runs"/*; do ln -s "$x" "$CH/work/ibb_jobs/${x##*/}"; done
  else cp -a "$FX/jobs/${JS/partial/plain}/." "$CH/work/ibb_jobs/"; fi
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
[ -e "$CUR/mock/getent_none" ] && exit 2   # 12-22 GV P1-1 — 계정 줄을 못 찾음
[ "\$1" = passwd ] && [ "\$2" = "$TUSER" ] && { echo "$TUSER:x:1000:1000::\$(cat "$CUR/mock/pwhome"):/bin/bash"; exit 0; }
[ "\$1" = passwd ] && [ -s "$CUR/mock/getent_also" ] && [ "\$2" = "\$(cat "$CUR/mock/getent_also")" ] && { echo "\$2:x:1001:1001::\$(cat "$CUR/mock/pwhome"):/bin/bash"; exit 0; }   # 12-23 agy P2-4 — 옛 USER 이름도 있는 계정
exit 2
EOF
  printf '#!/bin/bash\n[ -s "%s" ] && exec cat "%s"\nexit 1\n' "$CUR/mock/hostname" "$CUR/mock/hostname" > "$CUR/bin/hostname"
  cat > "$CUR/mock/swap.sh" <<EOF
#!/bin/bash
# 회수 도중 바꿔치기 — .out · .in · done.txt 를 바꾼다 (원본은 mock/orig · sacct 가 swap_back 이면 되돌린다)
J0="$(JDOF)"; [ -e "$CUR/mock/swapped" ] && exit 0; : > "$CUR/mock/swapped"; mkdir -p "$CUR/mock/orig"   # 한 번만 (12-21 GT — push 블록의 fetch 에서 다시 안 바꾼다)
for f in 01_rigid_d08p00.out 03_gb_relax.in done.txt; do cp -p "\$J0/\$f" "$CUR/mock/orig/\$f"; done
echo "     SWAPPED_MARKER" >> "\$J0/01_rigid_d08p00.out"; echo "! swapped" >> "\$J0/03_gb_relax.in"; printf 'RC=7 WALL_S=1\nswapped\n' > "\$J0/done.txt"
EOF
  cat > "$CUR/mock/pmove.sh" <<EOF
#!/bin/bash
# 12-22 GV — push 직전에 원격 끝이 움직임: forward = 다른 세션이 커밋을 올림 · back = 한 커밋 뒤로 돌아감 (한 번만 · 새 끝은 mock/pnew)
g() { "$REAL_GIT" --git-dir="$CUR/origin.git" "\$@"; }
h=\$(g rev-parse "refs/heads/$BR"); w=\$(cat "$CUR/mock/push_move"); rm -f "$CUR/mock/push_move"
if [ "\$w" = back ]; then n=\$(g rev-parse "\$h^"); else n=\$(g -c user.name=other -c user.email=other@example.invalid commit-tree "\$h^{tree}" -p "\$h" -m "other session just before push"); fi
g update-ref "refs/heads/$BR" "\$n" && echo "\$n" > "$CUR/mock/pnew"
EOF
  cat > "$CUR/bin/git" <<EOF
#!/bin/bash
case " \$* " in *" push "*) printf '%s\n' "\$*" >> "$CUR/mock/pushlog"; [ -s "$CUR/mock/push_move" ] && bash "$CUR/mock/pmove.sh";; esac   # push 시도를 다 적는다 (회수 블록은 0 번이어야) · push_move = 그 직전에 원격 끝이 움직임
case " \$* " in *" fetch "*) [ -e "$CUR/mock/swap_on_fetch" ] && bash "$CUR/mock/swap.sh";; esac
case " \$* " in *" commit "*) [ -e "$CUR/mock/id_sneak" ] && export GIT_AUTHOR_NAME="Sneaky Name";; esac
# 12-17 GM P2-b — 다른 세션이 같은 저장소의 FETCH_HEAD 를 덮은 꼴 (진짜 fetch 뒤 남의 후손 커밋을 적는다)
case " \$* " in *" fetch "*) if [ -e "$CUR/mock/foreign_sha" ]; then "$REAL_GIT" "\$@" || exit \$?
  printf '%s\t\tbranch foreign\n' "\$(cat "$CUR/mock/foreign_sha")" > "\$("$REAL_GIT" -C "\$2" rev-parse --absolute-git-dir)/FETCH_HEAD"; exit 0; fi;; esac
# 12-17 GM P2-a — push 직전 worktree HEAD 가 움직인 꼴 (다른 커밋이 붙음)
case " \$* " in *" push "*) [ -e "$CUR/mock/move_head" ] && "$REAL_GIT" -C "\$2" -c user.name=t -c user.email=t@t commit -q --allow-empty -m sneaky;; esac
# 12-17 GN P2-2 — 이 세션 ref 지우기 실패 (늘 · 한 번) · ^{commit} 을 읽은 바로 뒤 다른 프로세스가 그 ref 를 옮김 · fetch 가 ref 를 쓴 뒤 실패 끝 코드
case " \$* " in *" update-ref -d refs/gbfetch/"*) [ -e "$CUR/mock/urd_fail" ] && exit 1
  [ -e "$CUR/mock/urd_fail_once" ] && [ ! -e "$CUR/mock/urd_failed" ] && { : > "$CUR/mock/urd_failed"; exit 1; };; esac
case " \$* " in *" rev-parse --verify -q refs/gbfetch/"*"^{commit} "*) if [ -e "$CUR/mock/ref_move" ]; then "$REAL_GIT" "\$@"; rc=\$?
  "$REAL_GIT" -C "\$2" update-ref "\${6%"^{commit}"}" "\$(cat "$CUR/mock/ref_move")"; exit \$rc; fi;; esac
case " \$* " in *" fetch "*) [ -e "$CUR/mock/fetch_fail_after" ] && { "$REAL_GIT" "\$@"; exit 1; };; esac
# 12-17 GP P2-2 — fetch 가 이 세션 ref 를 쓴 바로 뒤 (첫 SHA 를 읽기 전) 다른 것이 그 ref 를 이 저장소의 다른 커밋으로 옮김 (끝 코드 = fetch 그대로 · early_ref_err 면 1 · Codex ref_before_read · ref_before_err)
case " \$* " in *" fetch "*) if [ -e "$CUR/mock/early_ref" ]; then "$REAL_GIT" "\$@"; rc=\$?; f="\${!#}"; f="\${f#*:}"
  "$REAL_GIT" -C "\$2" update-ref "\$f" "\$(cat "$CUR/mock/early_ref")" || exit 44
  [ -e "$CUR/mock/early_ref_err" ] && exit 1; exit \$rc; fi;; esac
# 12-17 GP P2-2 — ls-remote 실패 (원격 가지를 못 읽음) · 꼬리가 같은 다른 ref 줄을 하나 더 줌 (이름이 정확히 같은 줄만 읽는지)
case " \$* " in *" ls-remote "*) [ -e "$CUR/mock/lsr_fail" ] && exit 128
  if [ -e "$CUR/mock/lsr_extra" ]; then "$REAL_GIT" "\$@" || exit \$?; printf '%s\trefs/heads/x/refs/heads/%s\n' "\$(cat "$CUR/mock/lsr_extra")" "$BR"; exit 0; fi;; esac
# 12-18 GQ P2 — ls-remote 가 맞는 줄을 찍은 뒤 끝 코드 128 · 줄 끝에 여분 칸 · 같은 줄 둘 · 탭 대신 빈칸 (Codex lsr_*) / 묻지 않게 (GIT_TERMINAL_PROMPT=0) 부르지 않으면 실패 (Codex lsr_ok 의 47)
case " \$* " in *" ls-remote "*) [ -e "$CUR/mock/lsr_noprompt" ] && [ "\${GIT_TERMINAL_PROMPT:-}" != 0 ] && exit 47
  [ -e "$CUR/mock/lsr_late" ] && { "$REAL_GIT" "\$@" || exit \$?; exit 128; }
  [ -e "$CUR/mock/lsr_broken" ] && { "$REAL_GIT" "\$@" | sed 's/\$/ extra/'; exit 0; }
  [ -e "$CUR/mock/lsr_twin" ] && { "$REAL_GIT" "\$@" || exit \$?; "$REAL_GIT" "\$@"; exit \$?; }
  [ -e "$CUR/mock/lsr_space" ] && { "$REAL_GIT" "\$@" | tr '\t' ' '; exit 0; };; esac
# 12-22 GV P0-1 — 보내는 곳: 이 칸의 원격 (origin.git) 만 우리 GitHub 주소로 찍는다 (url.*.insteadOf · pushurl 은 진짜 git 이 푼 뒤) · url_rc_fetch · url_rc_push = 맞게 찍고 그 끝 코드
case " \$* " in *" remote get-url "*) k=fetch; case " \$* " in *" --push "*) k=push;; esac
  o=\$("$REAL_GIT" "\$@"); rc=\$?
  while IFS= read -r l; do case \$l in "$CUR/origin.git"|"file://$CUR/origin.git") echo "$GHU";; *) printf '%s\n' "\$l";; esac; done <<< "\$o"
  [ ! -e "$CUR/mock/url_rc_\$k" ] || exit "\$(cat "$CUR/mock/url_rc_\$k")"; exit \$rc;; esac
# 12-22 GV P0-1 — push 가 받아들여진 바로 뒤: move = 다른 세션이 그 위에 커밋을 올림 · lsr = 그 뒤 ls-remote 실패
case " \$* " in *" push "*) if [ -s "$CUR/mock/push_after" ]; then "$REAL_GIT" "\$@"; rc=\$?
  case "\$(cat "$CUR/mock/push_after")" in move) echo forward > "$CUR/mock/push_move"; bash "$CUR/mock/pmove.sh";; lsr) : > "$CUR/mock/lsr_fail";; esac; exit \$rc; fi;; esac
# 12-22 GV P1-1 · P2-1 — push 블록 글자 그대로 검사 때 커밋에서 파일을 못 꺼냄 · ④ 색인 목록 (ls-files -z) 이 첫 칸만 내고 끝 코드 1
case " \$* " in *" cat-file blob "*) [ -e "$CUR/mock/blob_fail_now" ] && exit 1;; *" ls-files -z "*) [ -e "$CUR/mock/lsf_fail" ] && { "$REAL_GIT" "\$@" | head -z -n 1; exit 1; };; esac
exec "$REAL_GIT" "\$@"
EOF
  cat > "$CUR/bin/python3" <<EOF
#!/bin/bash
[ "\$3" = proof ] && [ -s "$CUR/mock/bound_sed" ] && sed -i -f "$CUR/mock/bound_sed" "\$5"   # 12-21 GT V8 — 증명 다시 대조 직전에 결속 목록을 바꿈
[ "\$3" = one ] && [ -s "$CUR/mock/bound_sed1" ] && sed -i -f "$CUR/mock/bound_sed1" "\$7"   # 12-21 GT U1 — 일대일 대조 직전에 결속 목록을 바꿈
O=(); [ -e "$CUR/mock/pyold" ] && O=(-X utf8=0)   # 12-22 GV — UTF-8 모드가 없는 python (3.6 이하 꼴)
case "\${2:-}" in */lc.py) [ -e "$CUR/mock/blob_fail" ] && : > "$CUR/mock/blob_fail_now";; esac   # 12-22 GV P1-1 — push 블록의 글자 그대로 검사 동안만
"$REAL_PY" "\${O[@]}" "\$@"; rc=\$?
[ "\$3" = redact ] && [ -e "$CUR/mock/g_drop" ] && rm -f "\$6/02_rigid_d10p00.receipt"   # 12-21 GT U1 — 가린 사본에서 영수증 하나 빠짐
[ "\$3" = redact ] && [ -e "$CUR/mock/g_extra" ] && "$REAL_CP" "\$6/01_rigid_d08p00.receipt" "\$6/09_extra.receipt"   # 가린 사본에만 영수증 하나 더
[ "\$3" = final ] && [ -e "$CUR/mock/cref_race" ] && "$REAL_GIT" -C "$CH/work/Yonghoon-DEM-DFT" update-ref "refs/gbrlx/collect/${CN}_$CJ" "$BASE_SHA"   # 12-21 GT — 대조 뒤 로컬 ref 가 그사이 생김
[ "\$3" = redact ] && [ -e "$CUR/mock/swap_on_redact" ] && bash "$CUR/mock/swap.sh"
[ "\$3" = redact ] && [ -e "$CUR/mock/g_link" ] && "$REAL_CP" "\$6/01_rigid_d08p00.out" "$CUR/mock/gcopy" && ln -sfn "$CUR/mock/gcopy" "\$6/01_rigid_d08p00.out"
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
  cat > "$CUR/bin/find" <<EOF
#!/bin/bash
# 12-21 GT U1 — ③ 의 영수증 · 사후 검사 목록 find (-printf · *.receipt) 때만 끼어든다: find_fail = 첫 칸만 내고 끝 코드 1 (Codex J/proof partial) · find_zero = 아무것도 안 내고 0 ·
#   find_dup = 칸마다 두 번 · find_err0 = 아무것도 안 내고 끝 코드 1 (Codex error)
case " \$* " in *"*.receipt"*"-printf"*)
  [ -e "$CUR/mock/find_fail" ] && { "$REAL_FIND" "\$@" | head -z -n 1; exit 1; }
  [ -e "$CUR/mock/find_err0" ] && exit 1
  [ -e "$CUR/mock/find_zero" ] && exit 0
  [ -e "$CUR/mock/find_dup" ] && { "$REAL_FIND" "\$@" | sed -z p; exit 0; };; esac
# 12-22 GV — ① 이름 목록 find (맨 위 + 한 단 아래 .EXIT) · ⑤ RAW 목록 find: nm_fail · raw_fail = 다 내고 끝 코드 1 · raw_short = 파일 하나를 빼고 0
case " \$* " in *" -maxdepth 2 ( "*) [ -e "$CUR/mock/nm_fail" ] && { "$REAL_FIND" "\$@"; exit 1; };; " . -maxdepth 1 -type f -printf "*)
  [ -e "$CUR/mock/raw_fail" ] && { "$REAL_FIND" "\$@"; exit 1; }
  [ -e "$CUR/mock/raw_short" ] && { "$REAL_FIND" "\$@" | head -z -n -1; exit 0; };; esac
# 12-22 GV P2-1 — ① 의 목록 넷: 뺀 것 (다 내고 1) · 남은 EXIT (다 내고 1) · 스냅숏에 보통 파일 아닌 것 (안 내고 1) · 큰 파일 (안 내고 1)
case " \$* " in *" . -mindepth 1 -maxdepth 1 ( "*) [ -e "$CUR/mock/skip_fail" ] && { "$REAL_FIND" "\$@"; exit 1; };; " . -maxdepth 2 -name *.EXIT "*) [ -e "$CUR/mock/exit_fail" ] && { "$REAL_FIND" "\$@"; exit 1; };;
  *"/s -mindepth 1 ! -type f "*) [ -e "$CUR/mock/reg_fail" ] && exit 1;; " . -maxdepth 1 -type f -size +"*) [ -e "$CUR/mock/big_fail" ] && exit 1;; esac
exec "$REAL_FIND" "\$@"
EOF
  cat > "$CUR/bin/sha256sum" <<EOF
#!/bin/bash
# 12-21 GS S9 — 인자 없이 'sha256sum < 파일' 로 부를 때만 끼어든다: 그 파일 경로가 mock/sha_pat 꼴이면 mock/sha_out 을 찍고 (REAL = 진짜 값) mock/sha_rc 로 끝남
if [ \$# = 0 ] && [ -s "$CUR/mock/sha_pat" ]; then
  f=\$(readlink -f /proc/self/fd/0 2>/dev/null)
  case "\$f" in \$(cat "$CUR/mock/sha_pat")) if [ "\$(cat "$CUR/mock/sha_out")" = REAL ]; then "$REAL_SHA"; else cat "$CUR/mock/sha_out"; fi; exit \$(cat "$CUR/mock/sha_rc" 2>/dev/null || echo 0);; esac
fi
exec "$REAL_SHA" "\$@"
EOF
  cat > "$CUR/bin/cat" <<EOF
#!/bin/bash
# 12-22 GV P1-2 — 보기 글 (<임시 폴더>/view) 을 찍을 때만: cat_view = 그 줄 수만 찍고 끝 코드 1
case "\${!#}" in */view) [ -s "$CUR/mock/cat_view" ] && { head -n "\$(<"$CUR/mock/cat_view")" "\${!#}"; exit 1; };; esac
exec "$REAL_CAT" "\$@"
EOF
  printf '#!/bin/bash\n[ -e "%s" ] && exit 1\n[ "$*" = -un ] && { echo "%s"; exit 0; }\nexec "%s" "$@"\n' "$CUR/mock/id_fail" "$TUSER" "$REAL_ID" > "$CUR/bin/id"   # 이 칸의 진짜 계정 = $TUSER (12-23 agy P2-4 — 부른 셸의 USER 는 XENV 로 따로) · id_fail = 계정 이름을 못 읽음 (12-22 GV P1-1)
  chmod +x "$CUR/bin/"* "$CUR/mock/swap.sh"
}
JDOF() { echo "$CH/work/ibb_jobs/${CN}_$CJ"; }
fp_tree() { ( cd "$1" 2>/dev/null && find . -printf '%P %y %s %m\n' | LC_ALL=C sort && find . -type f -exec sha256sum {} + 2>/dev/null | LC_ALL=C sort ) | sha256sum | cut -c1-64; }
wt_fp() { echo "$(git -C "$CH/work/wt_gbsep" rev-parse HEAD) $(git -C "$CH/work/wt_gbsep" status --porcelain | sha256sum | cut -c1-16) $(cat "$CH/work/wt_gbsep/kb/README_fake.md" | sha256sum | cut -c1-16)"; }
main_fp() { echo "$(git -C "$CH/work/Yonghoon-DEM-DFT" rev-parse HEAD) $(git -C "$CH/work/Yonghoon-DEM-DFT" status --porcelain | sha256sum | cut -c1-16)"; }
origin_refs() { git --git-dir="$CUR/origin.git" for-each-ref --format='%(refname) %(objectname)' | LC_ALL=C sort; }
cnt() { if [ -f "$1" ]; then wc -l < "$1"; else echo 0; fi; }
snap() { JD_FP=$(fp_tree "$(JDOF)"); WT_FP=$(wt_fp); MAIN_FP=$(main_fp); ORG_FP=$(fp_tree "$CUR/origin.git"); ORG_REFS=$(origin_refs); PUSH0=$(cnt "$CUR/mock/pushlog"); RECV0=$(cnt "$CUR/mock/received"); }
untouched() {
  [ "$(fp_tree "$(JDOF)")" = "$JD_FP" ] || { echo "      잡 폴더가 바뀌었다"; return 1; }
  [ "$(wt_fp)" = "$WT_FP" ] || { echo "      wt_gbsep 이 바뀌었다"; return 1; }
  [ -n "${SKIP_MAIN_FP:-}" ] || [ "$(main_fp)" = "$MAIN_FP" ] || { echo "      메인 작업 폴더가 바뀌었다"; return 1; }
}
run_block() {
  local b=${1:-$BLOCK}
  b=${b/"$NJ0"/"N=$CN; J=$CJ"}
  snap
  ( cd "$CH" && env -i HOME="$CH$HSUF" USER=$TUSER PATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin" "$BLC" \
      ${XENV[@]+"${XENV[@]}"} bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
last_stage() { [ "$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }
origin_sha() { git --git-dir="$CUR/origin.git" rev-parse "refs/heads/$BR"; }
origin_unchanged() { [ "$(origin_sha)" = "${CASE_BASE:-$BASE_SHA}" ]; }
remote_same() { [ "$(fp_tree "$CUR/origin.git")" = "$ORG_FP" ] || { echo "      원격 (origin.git) 바이트가 바뀌었다"; return 1; }; }   # 12-17 GN P1-1 — 멈춤은 원격을 바꾸기 전
sref_list() { git -C "$CH/work/Yonghoon-DEM-DFT" for-each-ref --format='%(refname) %(objectname)' refs/gbfetch/; }
no_sref() { [ -n "${REF_LEFT:-}" ] || [ -z "$(sref_list)" ] || { echo "      이 세션 ref 가 남았다: $(sref_list | tr '\n' ' ')"; return 1; }; }   # 12-17 GN P2-2 (REF_LEFT=1 = 남는 것이 맞는 칸)
no_push() { [ "$(cnt "$CUR/mock/pushlog")" = "$PUSH0" ] && [ "$(cnt "$CUR/mock/received")" = "$RECV0" ] || { echo "      push 를 했다 (git push $(cnt "$CUR/mock/pushlog") · 받음 $(cnt "$CUR/mock/received") — 회수 블록은 push 를 안 한다)"; return 1; }; }   # 12-21 GT
cref_list() { git -C "$CH/work/Yonghoon-DEM-DFT" for-each-ref --format='%(refname) %(objectname)' refs/gbrlx/; }
no_cref() { [ -n "${CREF_LEFT:-}" ] || [ -z "$(cref_list)" ] || { echo "      로컬 회수 ref 가 남았다: $(cref_list | tr '\n' ' ')"; return 1; }; }
stopped_at() { has "⛔ 멈췄다" && has "$2" && origin_unchanged && remote_same && no_sref && no_push && no_cref && last_stage "$1" && ! has "✅ 회수 커밋 끝" && ! has "✅ 회수 push 끝" && untouched; }
dgst() { sed -n 's/^  push 블록 셋째 줄: N=[^;]*; J=[^;]*; D=\([0-9a-f]\{64\}\)$/\1/p' "$CUR/out.txt" | tail -1; }
collected_ok() {  # 회수 블록 끝 (push 안 함): '✅ 회수 커밋 끝' · push 시도 0 · 원격 그대로 · 이 세션 ref 0 · 로컬 회수 ref = 커밋 하나 · 임시 worktree 지움 · 내용 지문 = ls-tree sha256 · 마지막 문 통과 (로그는 안 찍음) · 끝 줄 = 이름 · 번호 · D · 손대지 않음 (OLDB=1 = 옛 블록 — 문 · 끝 줄 꼴이 없다)
  local M=$CH/work/Yonghoon-DEM-DFT DL=$RAWP/${CN}_$CJ c d
  has "✅ 회수 커밋 끝 (push 안 함" || { echo "      '✅ 회수 커밋 끝' 줄 없음"; return 1; }
  no_push && origin_unchanged && remote_same && no_sref || return 1
  c=$(git -C "$M" rev-parse --verify -q "refs/gbrlx/collect/${CN}_$CJ^{commit}") && [ "$(cref_list | wc -l)" = 1 ] || { echo "      로컬 회수 ref 가 하나가 아니다: $(cref_list | tr '\n' ' ')"; return 1; }
  d=$(git -C "$M" ls-tree -r --full-tree "$c" -- "$DL" | sha256sum | cut -c1-64)
  [ -n "$(dgst)" ] && [ "$(dgst)" = "$d" ] && has "  커밋 $c · 로컬 ref refs/gbrlx/collect/${CN}_$CJ" || { echo "      내용 지문 · 커밋 줄이 다르다 (찍은 $(dgst) · ls-tree $d)"; return 1; }
  [ "$(git -C "$M" rev-parse "$c^")" = "${CASE_BASE:-$BASE_SHA}" ] || { echo "      로컬 회수 커밋의 부모 ≠ 받은 판"; return 1; }
  no_wt || { echo "      임시 worktree 남음"; return 1; }
  [ -n "${OLDB:-}" ] || { has "  ✓ 마지막 문 통과 (" && ! has "== 안 보인 파일" && tail -1 "$CUR/out.txt" | grep -qF "'회수 커밋 끝 $CN $CJ D=$d'"; } || { echo "      마지막 문 통과 줄이 없거나 로그를 찍었거나 끝 줄이 다르다"; return 1; }
  untouched
}
no_wt() { [ ! -e "$CH/work/wt_fetch$CJ" ] && ! git -C "$CH/work/Yonghoon-DEM-DFT" worktree list | grep -q "wt_fetch$CJ"; }
run_push() {  # $1 = push 블록 (빈칸 = 문서 원문 · 변이 MPB) · $2 = D (빈칸 = 회수 블록이 찍은 값) — 같은 가짜 홈 · 셸 (PPRE = 부른 셸 머리) · 두 번 돌린다: ① 표준 입력 끝 (EOF) → pout0.txt (보여 준 뒤 멈추고 push 0 이어야 한다) ②
  local b=${1:-${MPB:-$PBLOCK}} d=${2:-$(dgst)} i   #   화면에 찍힌 여덟 글자를 넣고 → pout.txt (VIN = 넣을 글 · '@' = 그 여덟 글자 · 앞 빈 줄 · 앞뒤 빈칸은 기본으로 넣어 본다)
  b=${b/"$NJD0"/"N=$CN; J=$CJ; D=$d"}; VCODE=""; EOFPUSH=""
  _psh() { ( cd "$CH" && env -i HOME="$CH$HSUF" USER=$TUSER PATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin" "$BLC" \
      ${XENV[@]+"${XENV[@]}"} bash --norc --noprofile -c "${PPRE:-}$b" ); }
  _psh < /dev/null > "$CUR/pout0.txt" 2>&1; PRC=$?   # PRC = 화면 (pout.txt) 에 남긴 그 회의 끝 코드 (0 = push 가 받아들여짐)
  VCODE=$(sed -nE 's/^── 위 로그를 .* 여덟 글자 ([0-9a-f]{8}) 를 치고.*/\1/p' "$CUR/pout0.txt")
  if [ -z "$VCODE" ]; then cp "$CUR/pout0.txt" "$CUR/pout.txt"; return 0; fi   # 확인 자리 앞에서 멈췄다 (그 화면을 본다)
  [ "$(cnt "$CUR/mock/pushlog")" = "$PUSH0" ] && grep -aqF "⛔ 확인 글자가 아니다 — push 안 함" "$CUR/pout0.txt" || EOFPUSH=1
  i=${VIN:-'\n  @ \n'}; printf '%b' "${i//@/$VCODE}" | _psh > "$CUR/pout.txt" 2>&1; PRC=${PIPESTATUS[1]}
}
phas() { grep -aqF -- "$1" "$CUR/pout.txt"; }
pushed_ok() {  # $1 = 결속 수 (영수증 + 사후 검사) · $2 = 가린 회수 증명 줄 수 (빈칸 = 결속 수 · 12-21 GT V1 — 안 바뀐 출력은 줄 없음) — 양성 공통: 회수 블록 (push 없음) → push 블록 → 원격 대조
  local V=$CUR/verify DST=$RAWP/${CN}_$CJ JD want_files nb=$1 np=${2:-$1} x rec out raw red   # rec · out · raw · red 는 아래 while read 가 쓴다 (전역이면 변이 셈 red 를 덮는다)
  JD=$(JDOF)
  [ -n "${PSKIPC:-}" ] || collected_ok || return 1
  run_push
  [ -z "$EOFPUSH" ] && [ -n "$VCODE" ] || { echo "      여덟 글자 확인 자리가 없거나 확인 없이 push 했다"; return 1; }
  [ "$(cnt "$CUR/mock/pushlog")" = $((PUSH0 + 1)) ] && [ "$(cnt "$CUR/mock/received")" = $((RECV0 + 1)) ] || { echo "      push 가 한 번이 아니다 (git push $(cnt "$CUR/mock/pushlog") · 받음 $(cnt "$CUR/mock/received"))"; tail -4 "$CUR/pout.txt"; return 1; }
  phas "✅ 회수 push 끝" && [ "$PRC" = 0 ] && ! phas "⚠ push 는 받아들여졌다" && ! phas "⚠ 로컬 회수 ref" || { echo "      push 블록 '✅ 회수 push 끝' 줄 없음 · 끝 코드 $PRC ≠ 0 · ⚠ 줄이 있음"; tail -4 "$CUR/pout.txt"; return 1; }
  [ -z "$(cref_list)" ] || { echo "      push 뒤 로컬 회수 ref 가 남았다"; return 1; }
  [ "$(git --git-dir="$CUR/origin.git" ls-tree -r --full-tree "refs/heads/$BR" -- "$DST" | sha256sum | cut -c1-64)" = "$(dgst)" ] || { echo "      push 된 회수 폴더 내용 지문 ≠ 회수 블록이 찍은 D"; return 1; }
  [ "$(origin_sha)" != "$BASE_SHA" ] || { echo "      push 안 됨"; return 1; }
  [ "$(origin_refs | grep -v "^refs/heads/$BR ")" = "$(grep -v "^refs/heads/$BR " <<< "$ORG_REFS")" ] \
    || { echo "      원격 ref 가 대상 가지 말고도 바뀌었다 (12-17 GN P2-1): $(origin_refs | grep -v "^refs/heads/$BR " | tr '\n' ' ')"; return 1; }
  rm -rf "$V"; git clone -q -b "$BR" "$CUR/origin.git" "$V" || return 1
  [ -z "$(git -C "$V" diff --name-status "${PBASE:-$BASE_SHA}" HEAD | awk -v d="$DST/" '!($1 == "A" && index($2, d) == 1)')" ] && [ "$(git -C "$V" rev-parse HEAD^)" = "${PBASE:-$BASE_SHA}" ] || { echo "      회수 폴더 밖 변경 · 부모 ≠ origin 끝"; return 1; }
  [ -f "$V/kb/README_fake.md" ] && [ -f "$V/litdb/figures/x/fig.png" ] && [ -f "$V/$INP/111_0.45/SHA256SUMS" ] || { echo "      다른 파일이 지워졌다"; return 1; }
  ( cd "$V/$DST" && sha256sum -c --quiet RAW_SHA256SUMS && sha256sum -c --quiet SHA256SUMS ) || { echo "      RAW_SHA256SUMS · SHA256SUMS 실패"; return 1; }
  [ "$(git -C "$V" log -1 --format='%an <%ae>|%cn <%ce>')" = "ibb <ibb@localhost>|ibb <ibb@localhost>" ] || { echo "      커밋 작성자 · 커미터 ≠ ibb: $(git -C "$V" log -1 --format='%an <%ae>|%cn <%ce>')"; return 1; }
  ! grep -rqF -e SWAPPED_MARKER -e "! swapped" "$V/$DST" && ! grep -qx -e swapped -e 'RC=7 WALL_S=1' "$V/$DST/done.txt" || { echo "      회수본에 바꿔치기 글이 있다 (스냅숏이 아니다)"; return 1; }
  want_files=$( { cd "$JD" && find . -maxdepth 1 -type f ! -name '*.EXIT' -printf '%f\n'; echo "collect_$CJ.txt"; echo RAW_SHA256SUMS
                  [ "$CN" != gbrlx010r2 ] || echo STATE.txt; [ -e "$CUR/mock/sacct_fail" ] || echo "sacct_$CJ.txt"; [ "$np" -gt 0 ] && echo redaction_proof.txt; } | LC_ALL=C sort | tr '\n' ' ')
  [ "$(cd "$V/$DST" && ls -A | LC_ALL=C sort | tr '\n' ' ')" = "$want_files" ] || { echo "      파일 목록 다름: $(cd "$V/$DST" && ls -A | LC_ALL=C sort | tr '\n' ' ') ≠ $want_files"; return 1; }
  ! grep -rqF -e "$CH" -e "$CHP" "$V/$DST" && { [ -n "${ALLOW_T:-}" ] || ! grep -rqF -e "$T" "$V/$DST"; } || { echo "      홈 · 실제 경로 · 임시 경로 남음"; return 1; }
  ! grep -rqwF "$TUSER" "$V/$DST" || { echo "      계정 남음"; return 1; }
  for x in "$V/$DST"/*.out; do
    [ -z "$(awk 'p { if ($1 !~ /^~\/work\/ibb_jobs\/[^\/]+\/pseudo_local\/[^\/]+$/) print FILENAME; p = 0 } /PseudoPot\. #.*read from file:/ { p = 1 }' "$x")" ] || { echo "      PP 줄 가림 꼴 다름 ($x)"; return 1; }
  done
  local po=03_gb_relax.out; [ "$CN" = gbrlx010r1 ] && po=02_open_relax_r1.out; [ "$CN" = gbrlx010r2 ] && po=02_open_relax_r2.out   # r1 = 단계 하나 (12-17 GM P3)
  ! grep -q "PseudoPot" "$JD/$po" || grep -q "^     ~/work/ibb_jobs/${CN}_$CJ/pseudo_local/cl_pbe_v1.4.uspp.F.UPF$" "$V/$DST/$po" || { echo "      PP 줄이 ~/work/ibb_jobs/${CN}_$CJ/pseudo_local 이 아니다"; return 1; }   # v02 = PP 전에 죽은 꼴 (PP 줄 없음)
  python3 -B "$REPO/tools/wad/gb_relax_parent_proofs.py" redaction --dir "$V/$DST" > "$CUR/redaction.txt" 2>&1; local rrc=$? nrc
  nrc=$(cd "$V/$DST" && ls -A | grep -cE '\.(receipt|postcheck)$')   # 볼 영수증 · 사후 검사 0 개면 끝 코드 3 (판정 아님 · 2026-12-16 리뷰 GL R10)
  if [ "$nrc" = 0 ]; then [ "$rrc" = 3 ] || { echo "      판독 (redaction --dir) — 볼 영수증 0 개인데 끝 코드 $rrc ≠ 3"; cat "$CUR/redaction.txt"; return 1; }
  else [ "$rrc" = 0 ] || { echo "      판독 (redaction --dir) 이 거부 (끝 코드 $rrc)"; cat "$CUR/redaction.txt"; return 1; }; fi
  [ "$(grep -c ': 가림 증명$' "$CUR/redaction.txt")" = "$np" ] && [ "$(grep -c ': 직접 일치$' "$CUR/redaction.txt")" = $((nrc - np)) ] || { echo "      가림 증명 수 ≠ $np 또는 직접 일치 ≠ $((nrc - np))"; cat "$CUR/redaction.txt"; return 1; }
  [ "$(git --git-dir="$CUR/origin.git" log -1 --format=%s "refs/heads/$BR")" = "DEM 03 stage 2: $CJ $CN job folder raw (RC=$(sed -n 's/^RC=\([0-9]*\) .*/\1/p' "$V/$DST/done.txt"), home path redacted, redaction proof $np)" ] || { echo "      커밋 메시지 다름"; return 1; }
  if [ "$np" -gt 0 ]; then
    [ "$(sed -n 1p "$V/$DST/redaction_proof.txt")" = "SCHEMA=gb_relax redaction-proof v1" ] && [ "$(sed -n 2p "$V/$DST/redaction_proof.txt")" = "JOB=$CJ $CN" ] \
      && [ "$(grep -c '^BOUND ' "$V/$DST/redaction_proof.txt")" = "$np" ] || { echo "      증명 머리 · 줄 수 다름"; return 1; }
    while read -r _ rec _ out raw red; do   # raw = 실행기가 적은 OUT_SHA256 · red = 회수 .out · raw = 원 잡 폴더 .out
      [ "${raw#raw=}" = "$(sed -n 's/^OUT_SHA256=//p' "$V/$DST/$rec")" ] && [ "${raw#raw=}" = "$(sha256sum < "$JD/$out" | cut -c1-64)" ] \
        && [ "${red#red=}" = "$(sha256sum < "$V/$DST/$out" | cut -c1-64)" ] && [ "${raw#raw=}" != "${red#red=}" ] || { echo "      증명 줄 값 다름 ($rec)"; return 1; }
    done < <(grep '^BOUND ' "$V/$DST/redaction_proof.txt")
  fi
  grep -qx "BOUND=$nb (영수증 $(ls "$JD"/*.receipt 2>/dev/null | wc -l) · 사후 검사 $(ls "$JD"/*.postcheck 2>/dev/null | wc -l) · 가리기 전 결속 확인 · redaction_proof.txt $np 줄 = 가림이 바꾼 출력 · 안 바뀐 출력은 OUT_SHA256 직접 일치)" "$V/$DST/collect_$CJ.txt" \
    || { echo "      collect BOUND 줄 다름"; return 1; }
  [ ! -e "$CH/work/wt_fetch$CJ" ] && ! git -C "$CH/work/Yonghoon-DEM-DFT" worktree list | grep -q "wt_fetch$CJ" || { echo "      임시 worktree 남음"; return 1; }
  untouched
}

view_full() { python3 -I - "$CUR/pout.txt" "$CUR/verify/$RAWP/${CN}_$CJ" <<'PY'
import os, re, sys
o, d = open(sys.argv[1], encoding="utf-8").read().split("\n"), sys.argv[2]
w, hid = [], []
for n in sorted(os.listdir(d)):
    if not re.search(r"\.(txt|log|err|tainted)$", n):
        hid.append(n)
        continue
    x = open(os.path.join(d, n), encoding="utf-8", newline="").read().split("\n")
    x = x[:-1] if x[-1] == "" else x
    w += ["== %s (%d 줄)" % (n, len(x))] + ["%s:%d  %s" % (n, k, y.replace("\\", "\\\\").replace("\r", "\\r").replace("\t", "\\t")) for k, y in enumerate(x, 1)]
w.append("== 안 보인 파일 %d 개 (기계가 쓴 정한 꼴 — 글자 그대로 검사만 했다): %s" % (len(hid), " ".join(hid)))
i = o.index(w[0]) if w[0] in o else -1
ok = i >= 0 and o[i:i + len(w)] == w and len(w) > 20 and len(hid) > 4
print("" if ok else "      화면이 회수 폴더 로그와 다르다 (기대 %d 줄)" % len(w), end="" if ok else "\n")
sys.exit(0 if ok else 1)
PY
}
c01() { mk_case c01 gbrlx111 510111; run_block "${1:-}"
  chk "c01 양성 (111 · 영수증 4 · 다 수렴): 회수 블록 push 0 · push 블록 push 1 · 회수 폴더만 · 가린 회수 증명 4 줄 · 판독 4/4 가림 증명 · 누출 0 · 손대지 않음" pushed_ok 4
  chk "c01 push 블록 화면 = 회수 폴더의 자유 형식 로그 (.txt · .log · .err · .tainted) 전부 — 파일:줄 · 자르지 않음 · 나머지 파일은 이름만" view_full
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
  printf '[user]\n\tname = Real Person\n\temail = real@example.org\n[author]\n\tname = Real Author\n\temail = author@example.org\n[committer]\n\tname = Real Committer\n\temail = committer@example.org\n' > "$CH/.gitconfig"
  XENV=(GIT_AUTHOR_NAME="Real Person" GIT_AUTHOR_EMAIL=real@example.org GIT_COMMITTER_NAME="Real Person" GIT_COMMITTER_EMAIL=real@example.org); run_block "${1:-}"
  chk "c14 양성 (R3 · 셸에 GIT_AUTHOR_* · GIT_COMMITTER_* · 집의 git 설정 user.* · author.* · committer.*) — 커밋 작성자 · 커미터 = ibb" pushed_ok 4; }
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
n03() { local b=${1:-$BLOCK}; MB=${b/"EXP=035ad11242b22c899ec6e319ca334e3b6ede6a2359d1aa3ff492663605aa0835;;"/"EXP=FILL_AFTER_PREPARE_RERUN;;"} \
  neg n03 gbrlx010r1 510113 "①" "봉인 sha256 이 아직 자리표시다" "gbrlx010r1 봉인 칸을 자리표시로 되돌림 (12-17 GM P3 전 꼴 · 잡 폴더는 있다)" true; }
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

# ── 12-17 리뷰 GM (Codex 한 곳) — P1-1 누출 · P1-2 가리기 전 PP 신원 · P2-a 보낼 커밋 대조 · P2-b 세션 전용 ref · P3 010r1 봉인 · 버전 칸 ──
QV4() { local b=${1:-$BLOCK} o='QE_V = b"7.4.1"' n='QE_V = b"7.4.1.2"'; printf '%s' "${b/"$o"/"$n"}"; }   # 12-17 GP P1-1 — 확인한 빌드 판을 네 토막으로 바꿔 끼운 블록 (예외 길 자체를 시험 · 블록 원문은 7.4.1)
c17() { mk_case c17 gbrlx111 510111; local J0; J0=$(JDOF)
  sed -i 's/Program PWSCF v\.7\.4\.1 starts on/Program PWSCF v.7.4.1.2 starts on/' "$J0/01_rigid_d08p00.out"; fixrc "$J0/01_rigid_d08p00.receipt"; run_block "$(QV4 "${1:-}")"
  chk "c17 양성 (GM P3 · GP P1-1 · 검증한 버전 칸 — 확인한 빌드 판을 네 토막 (7.4.1.2) 으로 바꿔 끼운 블록에서 이 잡 단계 출력 맨 앞 머리 줄 'Program PWSCF v.<그 판> starts on' 은 IPv4 로 안 본다 · 회수 · push 두 블록 다) — 회수 · 증명 4 줄" eval 'MPB=$(QV4 "${MPB:-$PBLOCK}") pushed_ok 4'
  chk "c17 회수본 01 .out 머리 줄 = 'Program PWSCF v.7.4.1.2 starts on' (그대로)" bash -c 'grep -q "^     Program PWSCF v\.7\.4\.1\.2 starts on " "$1/verify/$2/01_rigid_d08p00.out"' _ "$CUR" "$RAWP/gbrlx111_510111"; }
c18() { mk_case c18 gbrlx111 510111
  printf '%s\n' "terminate called after throwing an instance of 'std::bad_alloc'" "  integer :: n" "Elapsed 12:34:56 · step 1-02:03:04" "MAC 00:1a:2b:3c:4d:5e" "mpirun (Open MPI) 4.1.6 · cuda 12.4.1" \
    "range 1.2.3 · coordinate -3060.10000000" "build 2026.12.17.1 · id 300.200.100.50" >> "$(JDOF)/03_gb_relax.err"; run_block "${1:-}"
  chk "c18 양성 (GM P1-1 오탐 막기 — C++ 'std::bad_alloc' · Fortran ':: n' · 시각 12:34:56 · MAC · 세 토막 버전 · 좌표 · 날짜 판 · 255 넘는 토막) — 회수 (주소로 안 본다)" pushed_ok 4; }
c19() { mk_case c19 gbrlx111 510111 fakealias; echo "note $T/fa/b/home/scratch/x" >> "$(JDOF)/03_gb_relax.err"; run_block "${1:-}"
  ALLOW_T=1 chk "c19 양성 (GM P1-2 · Codex alias 집 — HOME → base/b/c/../home · c → base/z/sub) — 회수 · 증명 4 줄 (PP 줄 = 실제 집 경로)" pushed_ok 4
  chk "c19 '..' 을 글자로 줄인 다른 폴더 (base/b/home) 는 별칭이 아니다 — 그 글은 ~ 로 안 바뀌고 그대로 (전 판은 '~/scratch/x' 로 바꿨다)" bash -c '
    grep -qxF "note $3/fa/b/home/scratch/x" "$1/verify/$2/03_gb_relax.err" && ! grep -qxF "note ~/scratch/x" "$1/verify/$2/03_gb_relax.err"' _ "$CUR" "$RAWP/gbrlx111_510111" "$T"; }
c20() { mk_case c20 gbrlx111 510111; printf '[core]\n\tautocrlf = input\n' > "$CH/.gitconfig"; run_block "${1:-}"
  chk "c20 양성 (GM P2-a 대조 — core.autocrlf=input 이어도 CRLF 가 없으면 blob = 가린 사본) — 회수" pushed_ok 4; }
c21() { mk_case c21 gbrlx111 510111; local M=$CH/work/Yonghoon-DEM-DFT
  git -C "$M" checkout -q -b foreign && echo foreign > "$M/kb/foreign.txt" && git -C "$M" add kb/foreign.txt && git -C "$M" -c user.name=t -c user.email=t@t commit -qm "foreign (same seal)" \
    && git -C "$M" rev-parse HEAD > "$CUR/mock/foreign_sha" && git -C "$M" checkout -q "$BR" || { echo "      남의 커밋 준비 실패"; return 1; }
  run_block "${1:-}"
  chk "c21 양성 (GM P2-b · Codex race — 다른 세션이 같은 저장소 FETCH_HEAD 를 같은 봉인의 남의 후손 커밋으로 덮음) — 이 세션 전용 ref 로 받은 판 위에만 커밋 · 남의 커밋 안 올라감" pushed_ok 4
  chk "c21 origin 끝 커밋의 부모 = 원래 origin 끝 (받은 판) · kb/foreign.txt 없음" bash -c '[ "$(git --git-dir="$1/origin.git" rev-parse "refs/heads/$2^")" = "$3" ] && ! git --git-dir="$1/origin.git" cat-file -e "refs/heads/$2:kb/foreign.txt" 2>/dev/null' _ "$CUR" "$BR" "$BASE_SHA"; }
c22() { mk_case c22 gbrlx010r1 510113; run_block "${1:-}"
  chk "c22 양성 (GM P3 · 010r1 — 발급한 010_0.25_r1 (봉인 035ad112…) 을 현행 실행기로 돈 잡 · 문서 블록 그대로) — 회수 · 증명 1 줄 · 판독 1/1" pushed_ok 1; }
c23() { mk_case c23 gbrlx111 510111; touch "$CUR/mock/move_head"; run_block "${1:-}"
  SKIP_MAIN_FP=1 chk "c23 양성 (GM P2-a → GT — push 직전 메인 저장소 HEAD 에 다른 커밋이 붙음 (push 블록은 메인 저장소에서 push)) — 대조한 SHA 만 push · 그 커밋은 안 올라감" pushed_ok 4
  chk "c23 origin 끝 = ibb 커밋 · 'sneaky' 커밋 없음" bash -c '[ "$(git --git-dir="$1/origin.git" log -1 --format=%s "refs/heads/$2")" != sneaky ]' _ "$CUR" "$BR"; }
n49() { MB=${1:-} neg n49 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P1-1 · IPv6 축약 (문서용 2001:db8::/32)" eval 'echo "btl_tcp: connect to 2001:db8::cd:33 failed" >> "$(JDOF)/03_gb_relax.err"'; }
n50() { MB=${1:-} neg n50 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 대괄호 + 포트 IPv6 (Codex ip6 꼴)" eval 'echo "peer [2001:db8::cd:33]:22 closed" >> "$(JDOF)/03_gb_relax.err"'; }
n51() { MB=${1:-} neg n51 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 확장형 대문자 IPv6" eval 'echo "addr 2001:0DB8:0000:0000:0000:0000:00CD:0033" >> "$(JDOF)/03_gb_relax.err"'; }
n52() { MB=${1:-} neg n52 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 문장 끝 마침표가 붙은 IPv4 (Codex dot_ip 꼴)" eval 'echo "connect to 192.0.2.91." >> "$(JDOF)/03_gb_relax.err"'; }
n53() { MB=${1:-} neg n53 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 2001:db8:33::ac:123.txt(파일 이름))" "GM P1-1 · 파일 이름에 IPv6 (Codex ip6file 꼴)" eval 'echo hello > "$(JDOF)/2001:db8:33::ac:123.txt"'; }
n54() { MB=${1:-} neg n54 gbrlx111 510111 "⑤" "호스트 이름이 남았다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 대문자 로그인 호스트 이름 (Codex upper 꼴)" eval 'echo "connected to IBBTESTLOGIN port 22" >> "$(JDOF)/03_gb_relax.err"'; }
n55() { MB=${1:-} neg n55 gbrlx111 510111 "⑤" "호스트 이름이 남았다 (파일:줄 03_gb_relax.err:" "GM P1-1 · FQDN 호스트 · 대소문자 섞인 짧은 이름" \
  eval 'echo ibbtestlogin.cluster.example > "$CUR/mock/hostname"; echo "connected to IbbTestLogin port 22" >> "$(JDOF)/03_gb_relax.err"'; }
n56() { MB=${1:-} neg n56 gbrlx111 510111 "⑤" "계정 이름이 남았다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 대문자 계정 이름" eval 'echo "scratch /scratch/IBBTESTUSER/run1" >> "$(JDOF)/03_gb_relax.err"'; }
n57() { MB=${1:-} neg n57 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P3 · 네 토막 버전이 검증한 칸 밖 (Codex four_part 꼴 — 일반 검사는 그대로)" eval 'echo "Open MPI v4.1.6.0" >> "$(JDOF)/03_gb_relax.err"'; }
n58() { MB=${1:-} neg n58 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 앞에 홑 콜론이 붙은 IPv6 (':2001:db8::5')" eval 'echo "peer :2001:db8::5 down" >> "$(JDOF)/03_gb_relax.err"'; }
n58b() { MB=${1:-} neg n58b gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 뒤에 홑 콜론 + 글이 붙은 IPv6 ('2001:db8::7:zz')" eval 'echo "addr 2001:db8::7:zz" >> "$(JDOF)/03_gb_relax.err"'; }
n58c() { MB=${1:-} neg n58c gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 영문자 뒤 콜론으로 붙은 IPv6 (ifconfig 'inet6 addr:2001:db8::5/64')" eval 'echo "inet6 addr:2001:db8::5/64 Scope:Global" >> "$(JDOF)/03_gb_relax.err"'; }
n59() { MB=${1:-} neg n59 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P3 · 버전 칸 꼴이어도 .out 머리 줄 밖 (.err) 이면 멈춤" eval 'echo "     Program PWSCF v.7.4.1.2 starts on  8Dec2026" >> "$(JDOF)/03_gb_relax.err"'; }
n59b() { MB=${1:-} neg n59b gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 01_rigid_d08p00.out:" "GM P3 · .out 의 머리 줄 밖 네 토막 (영수증 맞춤)" \
  eval 'J0=$(JDOF); echo "     note 10.20.30.40" >> "$J0/01_rigid_d08p00.out"; fixrc "$J0/01_rigid_d08p00.receipt"'; }
n60() { MB=${1:-} neg n60 gbrlx110 510110 "⑤" "IP 주소 꼴이 있다 (파일:줄 04_open_relax.err:" "GM P1-1 · 110 잡에도 IPv6 (Codex targets 110)" eval 'echo "peer [2001:db8::cd:33]:22" >> "$(JDOF)/04_open_relax.err"'; }
# ── 12-23 — gbrlx010r2 (010 두 번째 잇기): 새 입력은 ibb 에만 있다 → 봉인 = 그 폴더 · 입력 파일 = 저장소의 r1 회수본에서 다시 만든 지문 · 이어받기 기록 (STATE.txt) 도 담는다
r2_read_ok() {  # 회수한 폴더를 판독기의 두 번째 다시 돌리기 길이 받는가 (출처 · 첫 SCF — 값은 안 찍는다)
  python3 -B - "$REPO/tools/wad" "$CUR/verify/$RAWP/${CN}_$CJ" <<'PY'
import sys
sys.path.insert(0, sys.argv[1])
import gb_rigid_separation as g
r = g.read_relax(sys.argv[2])["gates"]
bad = [k for k in ("rerun_provenance", "first_scf_from_02_open_relax_r2", "runner_status", "inputs_sha256", "R1_converged_open") if (r.get(k) or {}).get("pass") is not True]
print("" if not bad else "      판독기가 안 받는다: %s" % {k: r.get(k) for k in bad}, end="" if not bad else "\n")
sys.exit(1 if bad else 0)
PY
}
R2IN() { echo "$CH/work/ibb_jobs/input_gbrlx010r2"; }; R2ST() { echo "$CH/work/ibb_jobs/state_gbrlx010r2/STATE.txt"; }
reseal2() {  # 새 입력 폴더 · 잡 폴더의 입력 파일을 둘 다 고치고 봉인 · 영수증 · STATE.txt 까지 다시 맞춘 꼴 — 지문 고정만 막을 수 있다
  local d n; for d in "$(R2IN)" "$(JDOF)"; do echo "! x" >> "$d/02_open_relax_r2.in"; ( cd "$d" && n=$(awk '{print $2}' SHA256SUMS) && sha256sum $n > S.n && mv S.n SHA256SUMS ) || return 1; done
  sed -i "s/^IN_SHA256=.*/IN_SHA256=$(sha256sum < "$(JDOF)/02_open_relax_r2.in" | cut -c1-64)/" "$(JDOF)/02_open_relax_r2.receipt"
  sed -i "s/^INPUT_SUMS_SHA256=.*/INPUT_SUMS_SHA256=$(sha256sum < "$(R2IN)/SHA256SUMS" | cut -c1-64)/" "$(R2ST)"; }
r200() { mk_case r200 gbrlx010r2 510115; run_block "${1:-}"
  chk "r200 양성 (12-23 · 010r2 — 새 입력을 현행 실행기로 돈 잡 · 문서 블록 그대로) — 회수 · 증명 1 줄 · 판독 1/1 · STATE.txt 도" pushed_ok 1
  chk "r200 STATE.txt = 이어받기 자리의 기록 그대로 · 봉인 줄 = 새 입력 폴더의 봉인" bash -c 'cmp -s "$1/STATE.txt" "$2" && grep -qx "SEAL=SHA256SUMS sha256 $(sha256sum < "$3/SHA256SUMS" | cut -c1-64) · sha256sum -c 통과" "$1/collect_510115.txt"' _ "$CUR/verify/$RAWP/${CN}_$CJ" "$(R2ST)" "$(R2IN)"
  [ -n "${1:-}${MPB:-}" ] || chk "r200 회수한 폴더를 판독기가 받는다 (두 번째 다시 돌리기의 출처 · 첫 SCF)" r2_read_ok; }
r201() { MB=${1:-} neg r201 gbrlx010r2 510115 "①" "010r2 의 새 입력 봉인 (~/work/ibb_jobs/input_gbrlx010r2/SHA256SUMS) 을 못 읽는다" "새 입력 폴더가 없다" eval 'rm -rf "$(R2IN)"'; }
r202() { MB=${1:-} neg r202 gbrlx010r2 510115 "①" "SHA256SUMS ≠ gbrlx010r2 봉인" "새 입력 폴더의 봉인이 잡 폴더 것과 다르다" eval 'echo "# x" >> "$(R2IN)/SHA256SUMS"'; }
r203() { MB=${1:-} neg r203 gbrlx010r2 510115 "①" "010r2 의 입력 파일이 저장소의 r1 회수본에서 다시 만든 것과 다르다" "입력 파일을 바꾸고 봉인 · 영수증 · 이어받기 기록까지 다시 맞춤" reseal2; }
r204() { MB=${1:-} neg r204 gbrlx010r2 510115 "①" "이어받기 기록 (~/work/ibb_jobs/state_gbrlx010r2/STATE.txt) 이 없거나 이 입력의 것이 아니다" "이어받기 기록이 없다" eval 'rm -f "$(R2ST)"'; }
r205() { MB=${1:-} neg r205 gbrlx010r2 510115 "①" "이어받기 기록 (~/work/ibb_jobs/state_gbrlx010r2/STATE.txt) 이 없거나 이 입력의 것이 아니다" "다른 입력의 이어받기 기록" eval 'sed -i "s/^INPUT_SUMS_SHA256=.*/INPUT_SUMS_SHA256=$(printf "%064d" 0)/" "$(R2ST)"'; }
r206() { MB=${1:-} neg r206 gbrlx010r2 510115 "①" "이어받기 기록 (~/work/ibb_jobs/state_gbrlx010r2/STATE.txt) 이 없거나 이 입력의 것이 아니다" "이어받기 기록이 링크다" eval 'mv "$(R2ST)" "$(R2ST).x" && ln -s STATE.txt.x "$(R2ST)"'; }
r207() { MB=${1:-} neg r207 gbrlx010r2 510115 "①" "이어받기 기록 (~/work/ibb_jobs/state_gbrlx010r2/STATE.txt) 이 없거나 이 입력의 것이 아니다" "잡 폴더에 이미 STATE.txt 가 있다 (덮지 않는다)" eval 'cp "$(R2ST)" "$(JDOF)/STATE.txt"'; }
r208() {  # push 블록 — 회수본의 입력 줄이 고정한 지문이 아님 (봉인 목록을 바꾼 커밋 · 지문 D 도 그 커밋 것)
  local c n; mk_case r208 gbrlx010r2 510115; run_block; chk "r208 회수 (push 블록 전 · 양성)" collected_ok
  c=$(cref_c); n=$(ibbct "$(sums_swapped "$c")" "$(cmsg "$c")" -p "$(git -C "$(MAINR)" rev-parse "$c^")"); cref_set "$n"
  PUSH0=$(cnt "$CUR/mock/pushlog"); RECV0=$(cnt "$CUR/mock/received"); PORG=$(origin_sha); CREF0=$(cref_list)
  run_push "${MPB:-}" "$(git -C "$(MAINR)" ls-tree -r --full-tree "$n" -- "$RAWP/${CN}_$CJ" | sha256sum | cut -c1-64)"
  chk "r208 음성 (push 블록 · 010r2 회수본의 입력 줄이 고정한 지문과 다름) — ③ 에서 멈춤 · push 0" pblock_stop "③" "회수본의 010r2 입력이 저장소의 r1 회수본에서 다시 만든 것과 다르다 — push 안 함"; }
sums_swapped() {  # 커밋 → 봉인 목록의 입력 지문 한 글자를 바꾸고 RAW_SHA256SUMS 도 맞춘 트리
  local M; M=$(MAINR); local d=$RAWP/${CN}_$CJ s r o h
  s=$(git -C "$M" show "$1:$d/SHA256SUMS" | sed 's/^3640e3a6/0640e3a6/'; echo x); s=${s%x}
  o=$(git -C "$M" show "$1:$d/SHA256SUMS" | sha256sum | cut -c1-64); h=$(printf '%s' "$s" | sha256sum | cut -c1-64)
  r=$(git -C "$M" show "$1:$d/RAW_SHA256SUMS" | sed "s/^$o  SHA256SUMS\$/$h  SHA256SUMS/"; echo x); r=${r%x}
  local ix=$CUR/ix20; rm -f "$ix"
  GIT_INDEX_FILE=$ix git -C "$M" read-tree "$1" \
    && GIT_INDEX_FILE=$ix git -C "$M" update-index --cacheinfo "100644,$(printf '%s' "$s" | git -C "$M" hash-object -w --stdin),$d/SHA256SUMS" \
    && GIT_INDEX_FILE=$ix git -C "$M" update-index --cacheinfo "100644,$(printf '%s' "$r" | git -C "$M" hash-object -w --stdin),$d/RAW_SHA256SUMS" \
    && GIT_INDEX_FILE=$ix git -C "$M" write-tree --missing-ok; }
n61() { MB=${1:-} neg n61 gbrlx010r1 510113 "⑤" "IP 주소 꼴이 있다 (파일:줄 02_open_relax_r1.err:" "GM P1-1 · 010r1 잡에도 IPv6 (Codex targets 010r1 filled)" eval 'echo "peer [2001:db8::cd:33]:22" >> "$(JDOF)/02_open_relax_r1.err"'; }
n60b() { MB=${1:-} neg n60b gbrlx110 510110 "⑤" "IP 주소 꼴이 있다 (파일:줄 04_open_relax.err:" "GM P1-1 · 110 잡에도 문장 끝 점 IPv4" eval 'echo "connect to 192.0.2.91." >> "$(JDOF)/04_open_relax.err"'; }
n61b() { MB=${1:-} neg n61b gbrlx010r1 510113 "⑤" "IP 주소 꼴이 있다 (파일:줄 02_open_relax_r1.err:" "GM P1-1 · 010r1 잡에도 문장 끝 점 IPv4" eval 'echo "connect to 192.0.2.91." >> "$(JDOF)/02_open_relax_r1.err"'; }
n62() { mk_case n62 gbrlx111 510111 fakealias; local J0 A; J0=$(JDOF); A=$T/fa/b/home/work/ibb_jobs/gbrlx111_510111/pseudo_local
  mkupf "$A"; sed -i "s#$CHP/work/ibb_jobs/gbrlx111_510111/pseudo_local/#$A/#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"; run_block "${1:-}"
  chk "n62 음성 (GM P1-2 · Codex fakealias — 다른 실제 폴더 base/b/home 의 같은 이름 잡 pseudo_local 에서 읽은 출력 · 전 판은 가린 뒤 같은 글이 되어 push) — ② 에서 멈춤 · push 안 함 · 손대지 않음" \
    stopped_at "②" "출력: 03_gb_relax.out"; }
n63() { mk_case n63 gbrlx111 510111; local J0 A; J0=$(JDOF); A=$T/pwhome2/work/ibb_jobs/gbrlx111_510111/pseudo_local
  echo "$T/pwhome2" > "$CUR/mock/pwhome"; mkupf "$A"; sed -i "s#$J0/pseudo_local/#$A/#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"; run_block "${1:-}"
  chk "n63 음성 (GM P1-2 · Codex passwd_other — passwd 홈 ≠ 실제 홈 · 그 홈의 같은 이름 잡 pseudo_local 에서 읽음 · 가리면 같은 글) — ② 가리기 전 PP 신원에서 멈춤" \
    stopped_at "②" "가리기 전 PP 신원이 이 잡의 pseudo_local · 입력 원소 · PP 목록과 안 맞는 출력: 03_gb_relax.out(Cl 폴더)"; }
n63b() { mk_case n63b gbrlx111 510111; local J0 A; J0=$(JDOF); A=$T/pwhome2/work/ibb_jobs/gbrlx111_510111/pseudo_local
  echo "$T/pwhome2" > "$CUR/mock/pwhome"; mkupf "$A"
  python3 -B - "$J0/03_gb_relax.out" "$J0/pseudo_local/" "$A/" <<'PY'
import sys
p, old, new = sys.argv[1:]
s = open(p).read()
open(p, "w").write(s.replace("PseudoPot. #", "PseudoPot.  #", 1).replace(old, new, 1))   # 첫 블록 (Cl) 만 — 머리 빈칸 둘 · 다른 집 경로
PY
  fixrc "$J0/03_gb_relax.receipt"; run_block "${1:-}"
  chk "n63b 음성 (GM P1-2 · n63 꼴을 Cl 블록 하나만 · 그 머리는 'PseudoPot.  #' (빈칸 둘)) — ② 가리기 전 PP 신원에서 멈춤" stopped_at "②" "안 맞는 출력: 03_gb_relax.out(Cl 폴더)"; }
n64() { MB=${1:-} neg n64 gbrlx111 510111 "②" "안 맞는 출력: 03_gb_relax.out(S 파일)" "GM P1-2 · S 블록이 Cl 파일을 읽은 출력 (폴더는 맞음 · 영수증 맞춤)" \
  eval 'J0=$(JDOF); sed -i "s#pseudo_local/s_pbe_v1.4.uspp.F.UPF#pseudo_local/cl_pbe_v1.4.uspp.F.UPF#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
dup_pp() {  # $1 = .out — 첫 PP 블록 (Cl) 을 한 번 더 (머리 수 = 읽은 수 그대로)
  python3 -B - "$1" <<'PY'
import sys
p = sys.argv[1]; s = open(p).read()
i = s.index("     PseudoPot. # 1 for"); j = s.index("     PseudoPot. # 2 for")
open(p, "w").write(s[:j] + s[i:j] + s[j:])
PY
}
n64b() { MB=${1:-} neg n64b gbrlx111 510111 "②" "안 맞는 출력: 03_gb_relax.out(Cl 파일)" "GM P1-2 · 같은 원소 (Cl) 블록 둘 · 같은 파일 (영수증 맞춤)" \
  eval 'J0=$(JDOF); dup_pp "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n64c() { MB=${1:-} neg n64c gbrlx111 510111 "②" "안 맞는 출력: 01_rigid_d08p00.out(S 파일)" "GM P1-2 · PP 목록 (PSEUDO_SHA256) 에서 S 줄을 뺌 (영수증 PP_SHA256 은 맞춤)" \
  eval 'J0=$(JDOF); chmod u+w "$J0/PSEUDO_SHA256"; sed -i "/  s_pbe_v1.4.uspp.F.UPF$/d" "$J0/PSEUDO_SHA256"; for x in "$J0"/*.receipt; do fixrc "$x"; done'; }
n65() { MB=${1:-} neg n65 gbrlx111 510111 "②" "가리기 전 PP 신원을 못 정한다 — 잡 폴더에 pseudo_local (보통 폴더) 이 없다" "GM P1-2 · 잡 폴더 pseudo_local 이 없음 (원본 보존 · 자동 인계 보류)" \
  eval 'chmod -R u+w "$(JDOF)/pseudo_local"; rm -rf "$(JDOF)/pseudo_local"'; }
n66() { MB=${1:-} neg n66 gbrlx111 510111 "②" "가리기 전 PP 신원을 못 정한다 — 잡 폴더에 pseudo_local (보통 폴더) 이 없다" "GM P1-2 · pseudo_local 이 다른 곳의 링크" \
  eval 'J0=$(JDOF); mkdir -p "$T/alt"; chmod u+w "$J0/pseudo_local"; mv "$J0/pseudo_local" "$T/alt/pl"; chmod u-w "$T/alt/pl"; ln -s "$T/alt/pl" "$J0/pseudo_local"'; }
n67() { mk_case n67 gbrlx111 510112 sym; local J0; J0=$(JDOF); sed -i "s#$PHY/work/ibb_jobs/gbrlx111_510112/pseudo_local/#$T/symhome/work/ibb_jobs/gbrlx111_510112/pseudo_local/#" "$J0/03_gb_relax.out"
  fixrc "$J0/03_gb_relax.receipt"; run_block "${1:-}"
  chk "n67 음성 (GM P1-2 · 링크 집에서 PP 줄이 실제 경로가 아니라 논리 경로 — 실행기는 실제 경로를 적는다 · 별칭으로 맞추지 않는다) — ② 가리기 전 PP 신원에서 멈춤" \
    stopped_at "②" "안 맞는 출력: 03_gb_relax.out(Cl 폴더)"; }
n68() { MB=${1:-} neg n68 gbrlx111 510111 "②" "안 맞는 출력: 99_extra.out(입력 ATOMIC_SPECIES)" "GM P1-2 · 입력 (.in) 없는 출력에 PP 블록 (원소별 파일을 못 정한다)" \
  eval 'J0=$(JDOF); grep -A1 "PseudoPot. # 1 for" "$J0/03_gb_relax.out" > "$J0/99_extra.out"'; }
n68b() { MB=${1:-} neg n68b gbrlx111 510111 "②" "안 맞는 출력: 99_extra.out(입력 ATOMIC_SPECIES)" "GM P1-2 · 입력 ATOMIC_SPECIES 카드가 둘 (원소별 파일을 못 정한다)" \
  eval 'J0=$(JDOF); cat "$J0/03_gb_relax.in" "$J0/03_gb_relax.in" > "$J0/99_extra.in"; grep -A1 "PseudoPot. #" "$J0/03_gb_relax.out" | grep -v "^--$" > "$J0/99_extra.out"'; }
n68c() { MB=${1:-} neg n68c gbrlx111 510111 "②" "안 맞는 출력: 99_extra.out(입력 ATOMIC_SPECIES)" "GM P1-2 · 입력 ATOMIC_SPECIES 에 같은 원소 (Cl) 가 둘" \
  eval 'J0=$(JDOF); sed "/^  Cl  35.4530  cl_pbe/p" "$J0/03_gb_relax.in" > "$J0/99_extra.in"; grep -A1 "PseudoPot. #" "$J0/03_gb_relax.out" | grep -v "^--$" > "$J0/99_extra.out"'; }
n69() { mk_case n69 gbrlx111 510111; printf '[core]\n\tautocrlf = input\n' > "$CH/.gitconfig"
  printf 'win line 1\r\nwin line 2\r\n' >> "$(JDOF)/03_gb_relax.err"; run_block "${1:-}"
  chk "n69 음성 (GM P2-a · Codex git_norm — CRLF 줄 + core.autocrlf=input: RAW 는 통과 · git blob 이 바뀜) — ⑥ 'blob ≠ 가린 사본' 로 멈춤 · push 안 함 · 손대지 않음" \
    stopped_at "⑥" "blob ≠ 가린 사본 (03_gb_relax.err)"; }
hook() {  # $1 = 훅 이름 · $2 = 몸 — 메인 저장소 훅 (worktree 도 쓴다)
  printf '#!/bin/bash\n%s\n' "$2" > "$CH/work/Yonghoon-DEM-DFT/.git/hooks/$1" && chmod +x "$CH/work/Yonghoon-DEM-DFT/.git/hooks/$1"; }
n70() { mk_case n70 gbrlx111 510111; hook pre-commit "h=\$(echo tampered | git hash-object -w --stdin) && git update-index --cacheinfo 100644,\$h,$RAWP/gbrlx111_510111/collect_510111.txt"
  run_block "${1:-}"; chk "n70 음성 (GM P2-a — commit 훅이 색인의 blob 하나를 바꿈) — ⑥ 'blob ≠ 가린 사본 (collect_510111.txt)' 로 멈춤 · push 안 함" stopped_at "⑥" "blob ≠ 가린 사본 (collect_510111.txt)"; }
n70b() { mk_case n70b gbrlx111 510111; hook pre-commit "h=\$(echo extra | git hash-object -w --stdin) && git update-index --add --cacheinfo 100644,\$h,kb/extra.txt"
  run_block "${1:-}"; chk "n70b 음성 (GM P2-a — commit 훅이 회수 폴더 밖 파일을 더함) — ⑥ '파일 집합' 로 멈춤 · push 안 함" stopped_at "⑥" "파일 집합 (회수 폴더에 더한 것 = 가린 사본)"; }
n70c() { mk_case n70c gbrlx111 510111; hook pre-commit "h=\$(echo extra | git hash-object -w --stdin) && git update-index --add --cacheinfo 100644,\$h,$RAWP/gbrlx111_510111/extra.txt"
  run_block "${1:-}"; chk "n70c 음성 (GM P2-a — commit 훅이 회수 폴더 안에 파일을 더함) — ⑥ '파일 집합' 로 멈춤 · push 안 함" stopped_at "⑥" "파일 집합 (회수 폴더에 더한 것 = 가린 사본)"; }
n71() { mk_case n71 gbrlx111 510111; hook commit-msg 'echo "appended by hook" >> "$1"'
  run_block "${1:-}"; chk "n71 음성 (GM P2-a — commit-msg 훅이 메시지를 바꿈) — ⑥ '메시지' 로 멈춤 · push 안 함" stopped_at "⑥" "보낼 커밋이 대조한 것과 다르다: 메시지"; }
n72() { mk_case n72 gbrlx111 510111; hook post-commit '[ -n "${IN_HOOK:-}" ] && exit 0; IN_HOOK=1 git commit -q --allow-empty -C HEAD'
  run_block "${1:-}"; chk "n72 음성 (GM P2-a — commit 뒤 같은 메시지 · 작성자 · 트리의 커밋이 하나 더 붙음 (받은 판 + 커밋 둘)) — ⑥ '부모' 하나로 멈춤 · push 안 함" \
    stopped_at "⑥" "보낼 커밋이 대조한 것과 다르다: 부모 (받은 판 + 커밋 하나) — push 안 함"; }
n70d() { mk_case n70d gbrlx111 510111; hook pre-commit "h=\$(git rev-parse :$RAWP/gbrlx111_510111/03_gb_relax.err) && git update-index --force-remove $RAWP/gbrlx111_510111/03_gb_relax.err && git update-index --add --cacheinfo 100644,\$h,$RAWP/gbrlx111_510119/03_gb_relax.err"
  run_block "${1:-}"; chk "n70d 음성 (GM P2-a — commit 훅이 파일 하나를 같은 길이 이름의 옆 폴더로 옮김 (이름 목록만 보면 같다)) — ⑥ '파일 집합' 로 멈춤 · push 안 함" stopped_at "⑥" "보낼 커밋이 대조한 것과 다르다: 파일 집합"; }
n70e() { mk_case n70e gbrlx111 510111; hook pre-commit "h=\$(git rev-parse :$RAWP/gbrlx111_510111/03_gb_relax.err) && git update-index --cacheinfo 120000,\$h,$RAWP/gbrlx111_510111/03_gb_relax.err"
  run_block "${1:-}"; chk "n70e 음성 (GM P2-a — commit 훅이 같은 blob 을 링크 (120000) 로 바꿈) — ⑥ 'blob ≠ 가린 사본 (03_gb_relax.err)' 로 멈춤 · push 안 함" stopped_at "⑥" "blob ≠ 가린 사본 (03_gb_relax.err)"; }

# ── 12-17 리뷰 GN (Codex) — P1-1 주소 (라벨 · 확장자 · 머리 줄 칸 · 밑줄) · P2-1 태그 · P2-2 이 세션 ref — 음성은 다 원격 바이트 그대로 (remote_same) · 이 세션 ref 0 (no_sref) · 서식으로 갈린 꼴은 12-22 부터 마지막 문 (정한 글자 밖) 이나 사람이 본다 ──
sref_struct() {  # $1 = 블록 — 이 세션 ref: 이름 = 임시 폴더 이름 ($$ · $RANDOM · 시각 아님) · 서브셸 처음에 FR · FS · FOK 비움 · 받은 SHA = 원격 가지 (ls-remote · 묻지 않음 · 끝 코드 0 · 이름이 같은 줄 하나 · 그 줄이 '<40 자 16 진><탭><ref>' 그대로) 일 때만 FOK ·
  local b=$1      #   끝 정리 (EXIT) 는 FOK 이고 받은 SHA 그대로일 때만 지움 · 실패 알림 · update-ref -d 둘 다 받은 SHA 조건 · BASE = 대조한 SHA
  grep -qF "FR=refs/gbfetch/w\$J-\$(printf '%s' \"\${TMP##*/}\" | tr -c 'A-Za-z0-9' '-')" <<< "$b" && ! grep -E 'FR=refs/gbfetch/[^ ]*(\$\$|\$RANDOM|date)' <<< "$b" > /dev/null \
    && grep -qF ' && FR= && FS= && FOK= && TMP=$(mktemp -d) && trap '"'"'rm -rf "$TMP"; [ -n "$FR" ] && Y=$(git -C "$MAIN" rev-parse --verify -q "$FR" 2>/dev/null) && if [ -n "$FOK" ] && git -C "$MAIN" update-ref -d "$FR" "$FS" 2>/dev/null; then' <<< "$b" \
    && grep -qF 'else echo "⛔ 이 세션 ref 정리 실패 — $FR 가 남았다' <<< "$b" && [ "$(grep -o 'update-ref -d "$FR" "$FS"' <<< "$b" | wc -l)" = 2 ] && [ "$(grep -o 'update-ref -d' <<< "$b" | wc -l)" = 2 ] \
    && grep -qF 'RS=; LR=$(GIT_TERMINAL_PROMPT=0 git -C "$MAIN" ls-remote origin "refs/heads/$B" 2>/dev/null); LRC=$?; [ "$LRC" = 0 ] && RS=$(printf '"'"'%s\n'"'"' "$LR" | awk -v r="refs/heads/$B" '"'"'$2 == r { n++; s = $1; if ($0 != s "\t" r || length(s) != 40 || s ~ /[^0-9a-f]/) bad = 1 } END { if (n == 1 && !bad) print s }'"'"'); [ -n "$FS" ] && [ "$FS" = "$RS" ] && FOK=1;' <<< "$b" \
    && [ "$(grep -o 'FOK=1' <<< "$b" | wc -l)" = 1 ] && [ "$(grep -o 'git -C "$MAIN" ls-remote' <<< "$b" | wc -l)" = 1 ] && grep -qF ' && BASE=$FS && { git -C "$MAIN" update-ref -d "$FR" "$FS" ||' <<< "$b"
}
s01() { chk "s01 구조 (GN · GP P2-2 · GQ P2): 이 세션 ref 이름 = 임시 폴더 이름 (\$\$ · \$RANDOM · 시각 아님) · 서브셸 처음 FR · FS · FOK 비움 · 받은 SHA = 원격 가지 (ls-remote · 묻지 않음 · 끝 코드 0 · 정확한 이름 하나 · 줄 꼴 그대로) 일 때만 쓰고 지움 · 끝 정리는 그때만 · 실패를 알림 · update-ref -d 둘 다 받은 SHA 조건" sref_struct "${1:-$BLOCK}"; }
n73() { MB=${1:-} neg n73 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · 라벨 + 확장자 'peer=2001:db8::7.conf' (Codex ip6prefix)" eval 'echo "peer=2001:db8::7.conf" >> "$(JDOF)/03_gb_relax.err"'; }
n73b() { MB=${1:-} neg n73b gbrlx110 510110 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · 110 잡에도 'peer=2001:db8::7.conf' (Codex ip6prefix110)" eval 'echo "peer=2001:db8::7.conf" >> "$(JDOF)/03_gb_relax.err"'; }
n73c() { MB=${1:-} neg n73c gbrlx010r1 510113 "⑤" "IP 주소 꼴이 있다 (파일:줄 02_open_relax_r1.err:" "GN P1-1 · 010r1 잡에도 'peer=2001:db8::7.conf' (Codex ip6prefixr1)" eval 'echo "peer=2001:db8::7.conf" >> "$(JDOF)/02_open_relax_r1.err"'; }
n74() { MB=${1:-} neg n74 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · 확장자가 붙은 IPv6 'see 2001:db8::7.conf' (Codex ipv6suffix)" eval 'echo "see 2001:db8::7.conf" >> "$(JDOF)/03_gb_relax.err"'; }
n75() { MB=${1:-} neg n75 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 2001:db8::7.csv(파일 이름))" "GN P1-1 · 파일 이름 '2001:db8::7.csv' (Codex ipv6file — 전 판은 전송 뒤에야 판독이 막았다)" eval 'echo peer > "$(JDOF)/2001:db8::7.csv"'; }
n76() { MB=${1:-} neg n76 gbrlx111 510111 "⑥" "03_gb_relax.err:1 — 정한 글자 밖 U+001B" "ANSI 색으로 갈린 IPv4 (Codex ipv4ansi) — 서식은 안 푼다 · ESC 가 정한 글자 밖이라 마지막 문에서" eval 'printf "peer 192.0.\033[1m2.8\033[0m\n" >> "$(JDOF)/03_gb_relax.err"'
  chk "n76 화면 — 마지막 문 까닭 줄 '⛔ 회수 폴더가 정한 꼴 밖이다 (1 곳)' · 로컬 회수 ref 안 만듦 · 임시 worktree 지움" eval 'has "⛔ 회수 폴더가 정한 꼴 밖이다 (1 곳)" && has "로컬 회수 ref 안 만듦 · 임시 worktree 지움" && no_wt'; }
n76b() { MB=${1:-} neg n76b gbrlx111 510111 "⑥" "03_gb_relax.err:1 — 정한 글자 밖 U+0007 U+001B" "OSC 제목 줄 + 글자판 이스케이프로 갈린 IPv4" eval 'printf "peer 192.0.\033]0;t\a\033(B2.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
contract() {  # $1 칸 · $2 .err 에 더할 줄 · $3 설명 · $4 블록 — 계약이 '자동으로 안 잡는다' 고 적은 꼴: 회수 커밋까지 가고 · push 블록 화면에 그 줄이 그대로 뜨고 · 여덟 글자를 안 치면 push 0
  KL=$2; mk_case "$1" gbrlx111 510111; printf '%s\n' "$KL" >> "$(JDOF)/03_gb_relax.err"; run_block "$4"
  chk "$1 계약: 안 잡음 ($3) — 회수 커밋까지 감 (화면에 만드는 서식은 안 푼다)" collected_ok
  PORG=$(origin_sha); CREF0=$(cref_list); VIN='이상\n' run_push
  chk "$1 계약: 사람이 본다 — push 블록 화면에 '03_gb_relax.err:1  $2' 그대로 · 다른 글자를 치면 push 0" eval 'grep -aqxF -- "03_gb_relax.err:1  $KL" "$CUR/pout.txt" && pblock_stop "②" "⛔ 확인 글자가 아니다 — push 안 함"'; }
n77() { contract n77 'peer 192.0.<b>2.8</b>' "HTML 태그로 갈린 IPv4 (Codex ipv4html)" "${1:-}"; }
n77c() { MB=${1:-} neg n77c gbrlx111 510111 "⑥" "03_gb_relax.err:1 — 정한 글자 밖 U+0000" "NUL 로 갈린 IPv4 (제어 글자)" eval 'printf "peer 192.0.\0002.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
n78() { MB=${1:-} neg n78 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.out:" "GN P1-1 · 머리 줄 꼴을 .out 끝에 덧붙임 'Program PWSCF v.<IPv4> starts on' (Codex version_qe — 버전 칸은 파일 맨 앞 머리 줄 하나만 · 영수증 맞춤)" \
  eval 'J0=$(JDOF); printf "     Program PWSCF v.%s starts on 17\n" "192.0.2.8" >> "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n78b() { MB=${1:-} neg n78b gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 01_rigid_d08p00.out:" "GN P1-1 · 맨 앞 머리 줄이 없고 가운데에 머리 줄 꼴 'Program PWSCF v.<IPv4> starts on' (영수증 맞춤)" \
  eval 'J0=$(JDOF); sed -i -e "s/^     Program PWSCF v\.7\.4\.1 starts on .*/     (no header)/" -e "6a\\     Program PWSCF v.192.0.2.8 starts on 17" "$J0/01_rigid_d08p00.out"; fixrc "$J0/01_rigid_d08p00.receipt"'; }
n79() { MB=${1:-} neg n79 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · 밑줄 라벨에 붙은 콜론 둘 IPv6 'peer_fe80::7' ('_' 는 라벨 구분자 — 전 판은 C++ 이름으로 뺐다)" eval 'echo "peer_fe80::7 up" >> "$(JDOF)/03_gb_relax.err"'; }
n79b() { MB=${1:-} neg n79b gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · 밑줄 라벨 + 영역 이름 'peer_fe80::7%eth0'" eval 'echo "peer_fe80::7%eth0 up" >> "$(JDOF)/03_gb_relax.err"'; }
n79c() { MB=${1:-} neg n79c gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · '<주소>.<포트>' (BSD netstat 꼴 '2001:db8::7.22')" eval 'echo "tcp6 2001:db8::7.22 ESTABLISHED" >> "$(JDOF)/03_gb_relax.err"'; }
n79d() { MB=${1:-} neg n79d gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · 라벨 뒤 점 'peer.fe80::7' (점이 오면 앞 글자에 안 붙은 것)" eval 'echo "peer.fe80::7 up" >> "$(JDOF)/03_gb_relax.err"'; }
n80() { MB=${1:-} neg n80 gbrlx111 510111 "⑥" "03_gb_relax.err:1 — 정한 글자 밖 U+001B" "ANSI 로 갈린 로그인 호스트 이름" eval 'printf "connected to ibbtest\033[0mlogin port 22\n" >> "$(JDOF)/03_gb_relax.err"'; }
n80c() { MB=${1:-} neg n80c gbrlx111 510111 "⑥" "'192.0.<b>2.8.txt' — 정한 파일 이름 · 꼴이 아니다" "파일 이름의 태그로 갈린 IPv4 (파일 이름 규칙 밖)" eval 'echo x > "$(JDOF)/192.0.<b>2.8.txt"'; }
c24() { mk_case c24 gbrlx111 510111; local M=$CH/work/Yonghoon-DEM-DFT
  git -C "$M" config push.followTags true && git -C "$M" -c user.name=t -c user.email=t@t tag -a local-audit -m "private test tag" HEAD && git -C "$M" tag light-audit HEAD \
    || { echo "      태그 준비 실패"; return 1; }
  run_block "${1:-}"
  chk "c24 양성 (GN P2-1 · Codex tag — push.followTags=true + 받은 판에 주석 태그 · 가벼운 태그) — 회수 · 원격 ref 변화 = 대상 가지 하나 (태그 안 감)" pushed_ok 4
  chk "c24 원격에 태그 없음" test -z "$(git --git-dir="$CUR/origin.git" tag)"; }
n81() { mk_case n81 gbrlx111 510111; touch "$CUR/mock/urd_fail_once"; run_block "${1:-}"
  chk "n81 음성 (GN P2-2 · ④ 에서 이 세션 ref 지우기가 한 번 실패) — ④ 에서 멈춤 · 끝날 때 받은 SHA 그대로인 그 ref 를 지움 (남은 ref 0) · push 안 함 · 원격 바이트 그대로" \
    stopped_at "④" "✓ 이 세션 ref 지움 (refs/gbfetch/w510111-"; }
n81b() { mk_case n81b gbrlx111 510111; touch "$CUR/mock/urd_fail"; run_block "${1:-}"
  REF_LEFT=1 chk "n81b 음성 (GN P2-2 · 지우기가 늘 실패 — Codex orphan) — ④ 에서 멈춤 · '이 세션 ref 정리 실패' 를 ref 이름과 알림 · push 안 함" \
    stopped_at "④" "⛔ 이 세션 ref 정리 실패 — refs/gbfetch/w510111-"
  chk "n81b 남은 ref 하나 = 받은 SHA (origin 끝)" test "$(sref_list | awk '{print $2}')" = "$BASE_SHA"; }
n81c() { mk_case n81c gbrlx111 510111; local M=$CH/work/Yonghoon-DEM-DFT
  git -C "$M" checkout -q -b other && echo other > "$M/kb/other.txt" && git -C "$M" add kb/other.txt && git -C "$M" -c user.name=t -c user.email=t@t commit -qm other \
    && git -C "$M" rev-parse HEAD > "$CUR/mock/ref_move" && git -C "$M" checkout -q "$BR" || { echo "      다른 커밋 준비 실패"; return 1; }
  run_block "${1:-}"
  REF_LEFT=1 chk "n81c 음성 (GN P2-2 · 받은 SHA 를 읽은 바로 뒤 다른 프로세스가 이 세션 ref 를 옮김) — ④ 에서 멈춤 (받은 SHA 와 다르면 안 지운다) · 정리 실패를 알림 · push 안 함" \
    stopped_at "④" "⛔ 이 세션 ref 정리 실패 — refs/gbfetch/w510111-"
  chk "n81c 남은 ref = 옮긴 SHA 그대로 (안 지웠다)" test "$(sref_list | awk '{print $2}')" = "$(cat "$CUR/mock/ref_move")"; }
n81d() { MB=${1:-} neg n81d gbrlx111 510111 "④" "이 세션 ref 로 못 받았다 (fetch 끝 코드 1)" "GN P2-2 · fetch 가 이 세션 ref 를 쓴 뒤 실패 끝 코드 (끝날 때 받은 SHA 그대로인 ref 를 지움 · 남은 ref 0)" eval 'touch "$CUR/mock/fetch_fail_after"'; }
n82() { mk_case n82 gbrlx111 510111; XENV=(FR="refs/heads/$BR" FS="$BASE_SHA" FOK=1); printf '510111\n' > "$CUR/mock/queue"; run_block "${1:-}"
  chk "n82 음성 (GN P2-2 새 길 · GP P2-2 · 붙여 넣는 셸에 앞 블록의 FR · FS · FOK=1 이 남아 있어도 끝 정리가 그 ref (메인 가지) 를 안 건드림) — ① 에서 멈춤 · 메인 저장소 그대로" \
    stopped_at "①" "이 아직 큐에 있다"
  chk "n82 끝 정리 줄 없음 (FR 을 비워 끝 정리가 아무것도 안 본다 — 남의 ref 이름으로 '정리 실패' 도 안 찍음)" bash -c '! grep -aqF "이 세션 ref" "$1/out.txt"' _ "$CUR"; }

# ── 12-17 리뷰 GP (Codex 한 곳) — P1-1 QE 판 예외 (이 잡 단계 · 확인한 빌드 판) · P2-2 이 세션 ref (원격 가지 대조) ──
IPF='IP 주소 꼴이 있다 (파일:줄 '
n83e() { contract n83e 'peer 192.0.**2.8**' "마크다운 강조로 갈린 IPv4 (Codex md_style)" "${1:-}"; }
qe_first() {  # $1 = 잡 폴더 · $2 = 단계 — 맨 앞 머리 줄의 판을 주소로 (Codex qe_first*) · 영수증 맞춤
  sed -i -E 's/^([[:space:]]*Program PWSCF v\.)[0-9.]+ starts on /\1192.0.2.8 starts on /' "$1/$2.out" && grep -Fq 'v.192.0.2.8 starts on ' "$1/$2.out" && fixrc "$1/$2.receipt"; }
n85() { MB=${1:-} neg n85 gbrlx111 510111 "⑤" "${IPF}99_sample.out:1" "GP P1-1 · 단계 밖 99_sample.out 맨 앞 'Program PWSCF v.<IPv4> starts on' (Codex qe_madeup · first_stamp — 영수증 그대로)" \
  eval 'printf "Program PWSCF v.192.0.2.8 starts on report\n" > "$(JDOF)/99_sample.out"'; }
n85b() { MB=${1:-} neg n85b gbrlx111 510111 "⑤" "${IPF}03_gb_relax.out:" "GP P1-1 · 단계 출력 맨 앞 머리 줄의 판 = 주소 (Codex qe_first · 영수증 맞춤)" eval 'qe_first "$(JDOF)" 03_gb_relax'; }
n85c() { MB=${1:-} neg n85c gbrlx110 510110 "⑤" "${IPF}03_gb_relax.out:" "GP P1-1 · 110 잡에도 (Codex qe_first_110)" eval 'qe_first "$(JDOF)" 03_gb_relax'; }
n85d() { MB=${1:-} neg n85d gbrlx010r1 510113 "⑤" "${IPF}02_open_relax_r1.out:" "GP P1-1 · 010r1 잡에도 (Codex qe_first_r1)" eval 'qe_first "$(JDOF)" 02_open_relax_r1'; }
n85e() { MB=${1:-} neg n85e gbrlx111 510111 "⑤" "${IPF}99_sample.out:1" "GP P1-1 · 다섯 토막 판 'v.7.<IPv4>' (Codex qe5)" eval 'printf "Program PWSCF v.7.192.0.2.8 starts on 17\n" > "$(JDOF)/99_sample.out"'; }
n85g() { MB=${1:-} neg n85g gbrlx111 510111 "⑤" "${IPF}01_rigid_d08p00.out:" "GP P1-1 · 단계 출력 맨 앞 머리 줄의 판이 확인한 빌드 판 (7.4.1) 이 아닌 네 토막 (전 판 c17 양성 · 영수증 맞춤)" \
  eval 'J0=$(JDOF); sed -i "s/Program PWSCF v\.7\.4\.1 starts on/Program PWSCF v.7.4.1.2 starts on/" "$J0/01_rigid_d08p00.out"; fixrc "$J0/01_rigid_d08p00.receipt"'; }
n85h() { MB=$(QV4 "${1:-}") neg n85h gbrlx111 510111 "⑤" "${IPF}99_sample.out:1" "GP P1-1 · 판을 7.4.1.2 로 바꿔 끼운 블록이어도 단계 밖 99_sample.out 의 그 판 머리 줄은 멈춤 (단계 = 봉인 SHA256SUMS 의 .in)" \
  eval 'printf "Program PWSCF v.7.4.1.2 starts on 17\n" > "$(JDOF)/99_sample.out"'; }
n85i() { MB=$(QV4 "${1:-}") neg n85i gbrlx111 510111 "⑤" "${IPF}05_open_relax.out:1" "GP P1-1 · 판을 바꿔 끼운 블록 · 'NN_' 꼴이지만 봉인에 없는 05_open_relax.out (파일 목록이 아니라 봉인 기록으로 단계를 정한다)" \
  eval 'printf "Program PWSCF v.7.4.1.2 starts on 17\n" > "$(JDOF)/05_open_relax.out"'; }
early_move() {  # $1 = 칸 — 이 저장소에 다른 로컬 커밋 (원격에 없음) 을 만들고 fetch 뒤 첫 읽기 전에 이 세션 ref 를 그리로 옮기게 한다 (Codex ref_before_read · ref_before_err)
  local M=$CH/work/Yonghoon-DEM-DFT
  git -C "$M" -c user.name=synthetic -c user.email=synthetic@example.invalid commit -q --allow-empty -m 'local synthetic unrelated' && git -C "$M" rev-parse HEAD > "$CUR/mock/early_ref"; }
kept_ref() {  # $1 = 남아야 할 SHA — 이 세션 ref 하나가 그 SHA 로 남았고 '정리 실패' 를 알렸고 · 옮긴 커밋은 원격에 없다
  [ "$(sref_list | awk '{print $2}')" = "$1" ] && has "⛔ 이 세션 ref 정리 실패 — refs/gbfetch/w510111-" \
    && { [ ! -s "$CUR/mock/early_ref" ] || ! git --git-dir="$CUR/origin.git" cat-file -e "$(cat "$CUR/mock/early_ref")" 2>/dev/null; } || { echo "      남은 ref: $(sref_list | tr '\n' ' ')"; return 1; }; }
n86() { mk_case n86 gbrlx111 510111; early_move || { echo "      다른 커밋 준비 실패"; return 1; }; XENV=(FOK=1); run_block "${1:-}"
  REF_LEFT=1 chk "n86 음성 (GP P2-2 · Codex ref_before_read — fetch 가 쓴 이 세션 ref 를 첫 SHA 읽기 전에 다른 것이 이 저장소의 다른 커밋으로 옮김 · 셸에 앞 블록 FOK=1) — ④ 에서 '원격 가지와 다르다' 로 멈춤 · push 안 함 · 원격 바이트 그대로" \
    stopped_at "④" "와 다르다 — 받은 뒤 다른 것이 그 ref 를 옮겼거나 원격이 움직였다"
  chk "n86 그 ref 는 안 지움 (옮긴 SHA 그대로 · 정리 실패 알림) · 옮긴 커밋은 원격에 없음 (전 판은 받은 판으로 오인해 지우고 부모로 보냈다)" kept_ref "$(cat "$CUR/mock/early_ref")"; }
n86b() { mk_case n86b gbrlx111 510111; early_move || { echo "      다른 커밋 준비 실패"; return 1; }; touch "$CUR/mock/early_ref_err"; run_block "${1:-}"
  REF_LEFT=1 chk "n86b 음성 (GP P2-2 · Codex ref_before_err — 같은 옮김 + fetch 끝 코드 1) — ④ 에서 멈춤 · push 안 함" stopped_at "④" "이 세션 ref 로 못 받았다 (fetch 끝 코드 1)"
  chk "n86b 옮겨진 그 ref 를 안 지움 (원격 가지와 안 맞아 · 정리 실패 알림 — 전 판은 fetch 실패 때도 지웠다)" kept_ref "$(cat "$CUR/mock/early_ref")"; }
n86c() { mk_case n86c gbrlx111 510111; touch "$CUR/mock/lsr_fail"; run_block "${1:-}"
  REF_LEFT=1 chk "n86c 음성 (GP P2-2 · ls-remote 실패 — 원격 가지를 못 읽음 = 대조 불명) — ④ 에서 멈춤 · push 안 함" stopped_at "④" "(ls-remote 못 읽음) 와 다르다"
  chk "n86c 그 ref 를 안 지움 (받은 SHA 그대로 · 정리 실패 알림 — 모르면 남긴다)" kept_ref "$BASE_SHA"; }
c25() { mk_case c25 gbrlx111 510111; echo 1111111111111111111111111111111111111111 > "$CUR/mock/lsr_extra"; run_block "${1:-}"
  chk "c25 양성 (GP P2-2 · ls-remote 가 꼬리가 같은 다른 ref 줄 (refs/heads/x/refs/heads/<가지>) 을 더 줘도 이름이 정확히 같은 줄만 읽음) — 회수 · 이 세션 ref 지움" pushed_ok 4
  chk "c25 이 세션 ref 0 (④ 에서 지움) · 정리 실패 알림 없음" bash -c '[ -z "$(git -C "$1" for-each-ref refs/gbfetch/)" ] && ! grep -aqF "정리 실패" "$2/out.txt"' _ "$CH/work/Yonghoon-DEM-DFT" "$CUR"; }

# ── 12-18 리뷰 GQ (Codex 한 곳) — '_' 든 집 · 보통 글 오탐 막기 · P2 ls-remote (끝 코드 · 줄 꼴 · 묻지 않기) ──
ACF='계정 이름이 남았다 (파일:줄 '
HSF='호스트 이름이 남았다 (파일:줄 '
HMF='홈 경로가 남았다 (파일:줄 '
n87p() { MB=${1:-} neg n87p gbrlx111 510111 "⑥" "03_gb_relax.err:1 — UTF-8 글이 아니다" "못 푼 바이트 0xFF 로 갈린 IPv4 (Codex wrong_utf8)" eval 'printf "peer 192.0.\3772.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
c26() { mk_case c26 gbrlx111 510111
  printf '%s\n' "rank_0_of_4 · job_111_510111 · tmp_04_open_relax/04_open_relax.save · var__init__ · a_b_c_1.2.3 · v_7.4.1" \
    "std::bad_alloc · std::__cxx11::basic_string<char> · integer :: n" \
    "**bold note** 12 · _under_ 3.14 · ~~old~~ 2.0 · \`code\` 1.2.3 · 1_2_3 · 4*5*6 · q~~7.8~~9 · [a](b) · a\\b" \
    "<b>bold</b> 1.2.3 · 10<br>20 · <i>x</i>_7.4.1 · 한글 줄 · 완료 — 잡 510111" >> "$(JDOF)/03_gb_relax.err"
  printf 'a\tb\r\n' > "$(JDOF)/run_1_of_4.log"; run_block "${1:-}"
  chk "c26 양성 (오탐 막기 — '_' 라벨 · C++ 'std::bad_alloc' · 강조 · 백틱 · 태그 · 링크 꼴 · 역슬래시 · 탭 · CR · 한글이 든 보통 글 · 파일 이름 'run_1_of_4.log') — 회수 · push" pushed_ok 4
  chk "c26 push 블록 화면 = 로그 전부 (탭 \\t · CR \\r · 역슬래시 두 개로)" eval 'view_full && phas "run_1_of_4.log:1  a\\tb\\r"'; }
c27() { mk_case c27 gbrlx111 510111; touch "$CUR/mock/lsr_noprompt"; run_block "${1:-}"
  chk "c27 양성 (GQ P2 · Codex lsr_ok — ls-remote 를 묻지 않게 (GIT_TERMINAL_PROMPT=0) 부른다 · 아니면 가짜 git 이 끝 코드 47) — 회수" pushed_ok 4; }
c28() { mk_case c28 gbrlx111 510111 under; run_block "${1:-}"
  chk "c28 양성 (GQ P1-2 · '_' 든 집 (ho_me) — 가림 · 누출 검사가 강조 꼴 검사본을 다 봐도 회수 · PP 줄 ~/work/ibb_jobs/…)" pushed_ok 4; }
lsr_neg() {  # $1 = 칸 · $2 = 가짜 git 표지 · $3 = 끝 코드 · $4 = 설명 — ④ 에서 멈춤 · ref 는 받은 SHA 그대로 남기고 알림 (12-18 GQ P2)
  mk_case "$1" gbrlx111 510111; touch "$CUR/mock/$2"; run_block "${MB:-}"
  REF_LEFT=1 chk "$1 음성 (GQ P2 · $4) — ④ 에서 멈춤 · push 안 함 · 원격 바이트 그대로" stopped_at "④" "(ls-remote 못 읽음) 와 다르다"
  chk "$1 그 ref 를 안 지움 (받은 SHA 그대로 · 정리 실패 알림) · 'ls-remote 끝 코드 $3' 을 찍음" eval 'kept_ref "$BASE_SHA" && has "ls-remote 끝 코드 '"$3"'"'; }
n88() { MB=${1:-} lsr_neg n88 lsr_late 128 "Codex lsr_late_err — 맞는 줄을 찍고 끝 코드 128 · 전 판은 파이프 끝 awk 의 종료만 봐 FOK → push"; }
n88b() { MB=${1:-} lsr_neg n88b lsr_broken 0 "Codex lsr_broken_line — 줄 끝에 여분 칸 ' extra' · 전 판은 둘째 칸만 봐 FOK → push"; }
n88c() { MB=${1:-} lsr_neg n88c lsr_twin 0 "Codex lsr_twin — 같은 줄 둘"; }
n88d() { MB=${1:-} lsr_neg n88d lsr_space 0 "탭 대신 빈칸 ('<SHA> refs/heads/…' — 꼴이 다르면 안 읽는다)"; }

FW() { printf '%s\n' "$1" > "$(JDOF)/$2"; }   # 파일 하나 더 (이름 칸)
# S16 — 파일 이름 인계 꼴 (Codex P2-3 · agy P3-1)
n99d() { MB=${1:-} neg n99d gbrlx111 510111 "⑥" "'notes(1).log' — 정한 파일 이름 · 꼴이 아니다" "S16 Codex clean_filename 'notes(1).log' (판독이 거부하던 이름)" FW x 'notes(1).log'; }
n99e() { MB=${1:-} neg n99e gbrlx111 510111 "⑥" "'-note.txt' — 정한 파일 이름 · 꼴이 아니다" "S16 agy dash_filename '-note.txt' (앞 '-')" FW x '-note.txt'; }
# S9 — 부른 셸 IFS (agy P1-2) · sha256 검사 (h64) · 증명 다시 대조 (proof)
ifs_ok() {  # ① 줄 숫자 칸 (스냅숏 파일 N 개 · 홈 경로 가린 파일 K 개 — 'read -r NF K' 가 IFS 로 안 갈림)
  grep -aqE "스냅숏 파일 [0-9]+ 개 \(홈 경로 가린 파일 [0-9]+ 개\)" "$CUR/out.txt" || { echo "      ① 줄 숫자 칸이 깨졌다"; return 1; }; }
c31() { mk_case c31 gbrlx111 510111; run_block "IFS=\$'\\n\\t'"$'\n'"${1:-$BLOCK}"; PPRE="IFS=\$'\\n\\t'"$'\n'
  chk "c31 양성 (GS S9 · agy P1-2 — 부른 셸 IFS=\$'\\n\\t' · 서브셸 머리에서 되돌림 · 명시 read · 증명 4 줄 · 판독 4/4 (전 판은 'OUT_SHA256  raw= red=' 를 push))" pushed_ok 4
  chk "c31 ① 줄 숫자 칸" ifs_ok; }
c32() { mk_case c32 gbrlx111 510111; run_block "IFS=:"$'\n'"${1:-$BLOCK}"; PPRE="IFS=:"$'\n'
  chk "c32 양성 (GS S9 — 부른 셸 IFS=: (전 판은 ③ 에서 멈춤))" pushed_ok 4; chk "c32 ① 줄 숫자 칸" ifs_ok; }
c33() { mk_case c33 gbrlx111 510111; run_block "IFS="$'\n'"${1:-$BLOCK}"; PPRE="IFS="$'\n'
  chk "c33 양성 (GS S9 — 부른 셸 IFS= (빈 값))" pushed_ok 4; chk "c33 ① 줄 숫자 칸" ifs_ok; }
shaf() { echo "$1" > "$CUR/mock/sha_pat"; printf '%s\n' "$2" > "$CUR/mock/sha_out"; echo "${3:-0}" > "$CUR/mock/sha_rc"; }   # 가짜 sha256sum — 그 경로 꼴 · 찍을 글 · 끝 코드
n99f() { MB=${1:-} neg n99f gbrlx111 510111 "⑤" "가린 회수 증명 (redaction_proof.txt) 이 결속 목록 · 가린 사본과 다르다" "S9 — sha256sum 이 가린 사본에 꼴은 맞는 다른 값을 찍음 (증명 다시 대조가 세운다)" \
  shaf '*/g/01_rigid_d08p00.out' "$(printf '%064d' 0)  -"; }
n99g() { mk_case n99g gbrlx111 510111; shaf '*/s/PSEUDO_SHA256' "$(printf '%063d' 0)  -"; run_block "${1:-}"
  chk "n99g 음성 (GS S9 h64 — sha256 63 자 (전 판은 '| cut' 로 받아 비교 쪽으로 넘겼다)) — ③ 에서 멈춤" stopped_at "③" "PSEUDO_SHA256 의 sha256 을 못 셌다"; }
n99h() { MB=${1:-} neg n99h gbrlx111 510111 "⑤" "가린 사본 01_rigid_d08p00.out 의 sha256 을 못 셌다" "S9 h64 — sha256sum 끝 코드 1 (값은 맞게 찍음)" \
  shaf '*/g/01_rigid_d08p00.out' REAL 1; }
n99i() { mk_case n99i gbrlx111 510111; shaf '*/s/01_rigid_d08p00.in' "$(printf '%063d' 0)g  -"; run_block "${1:-}"
  chk "n99i 음성 (GS S9 h64 — 64 자인데 16 진 밖 글자) — ③ 에서 멈춤" stopped_at "③" "01_rigid_d08p00.in · 01_rigid_d08p00.out 의 sha256 을 못 셌다"; }
n99j() { MB=${1:-} neg n99j gbrlx111 510111 "⑤" "가린 사본 01_rigid_d08p00.out 의 sha256 을 못 셌다" "S9 h64 — 가린 사본 .out 이 링크 (보통 파일 아님)" eval 'touch "$CUR/mock/g_link"'; }

# ── 12-21 GT (GU-A · 사용자 '셋 다 권고대로' · 처분표 claude_GT_reconcile_…) — 회수 블록은 push 안 함 · push 블록 따로 · U1 일대일 · V1 안 바뀐 출력 · V4 부른 셸 옵션 · V8 이름 · 서식 목록 ──
# U1 — 영수증 · 사후 검사 목록 (find 끝 코드 · 가린 사본 따로 열거 · 결속 목록 = 스냅숏 목록 = 가린 사본 목록 · 같은 이름 둘 없음) — Codex J/proof.json partial · error · zero
u01() { MB=${1:-} neg u01 gbrlx111 510111 "③" "영수증 · 사후 검사 목록을 못 읽었다 (find · sort 끝 코드)" "GT U1 Codex P1-1 partial — 목록 find 가 첫 칸만 내고 끝 코드 1 (전 판은 1 개만 묶고 push · 판독이 나머지 셋을 거부)" eval 'touch "$CUR/mock/find_fail"'; }
u01b() { MB=${1:-} neg u01b gbrlx111 510111 "③" "영수증 · 사후 검사 목록을 못 읽었다 (find · sort 끝 코드)" "GT U1 Codex P1-1 error — 목록 find 가 아무것도 안 내고 끝 코드 1" eval 'touch "$CUR/mock/find_err0"'; }
u02() { MB=${1:-} neg u02 gbrlx111 510111 "③" "영수증 · 사후 검사가 결속 목록 · 스냅숏 · 가린 사본에서 일대일이 아니다 (결속 4 · 목록 4 · 스냅숏 4 · 가린 사본 3)" "GT U1 — 가린 사본에서 영수증 하나가 빠짐 (가린 사본을 따로 연다)" eval 'touch "$CUR/mock/g_drop"'; }
u03() { MB=${1:-} neg u03 gbrlx111 510111 "③" "일대일이 아니다 (결속 4 · 목록 4 · 스냅숏 4 · 가린 사본 5)" "GT U1 — 가린 사본에만 영수증 하나 더" eval 'touch "$CUR/mock/g_extra"'; }
u04() { MB=${1:-} neg u04 gbrlx111 510111 "③" "일대일이 아니다 (결속 8 · 목록 8 · 스냅숏 4 · 가린 사본 4)" "GT U1 — 목록 find 가 칸마다 두 번 (같은 이름 둘 · 끝 코드 0)" eval 'touch "$CUR/mock/find_dup"'; }
u05() { MB=${1:-} neg u05 gbrlx111 510111 "③" "일대일이 아니다 (결속 0 · 목록 0 · 스냅숏 4 · 가린 사본 4)" "GT U1 Codex P1-1 zero — 목록 find 가 아무것도 안 내고 끝 코드 0" eval 'touch "$CUR/mock/find_zero"'; }
u06() { MB=${1:-} neg u06 gbrlx111 510111 "③" "일대일이 아니다 (결속 3 · 목록 4 · 스냅숏 4 · 가린 사본 4)" "GT U1 — 결속 목록에서 끝 칸 하나가 빠짐 (일대일 대조 직전 · 묶는 고리가 칸을 흘린 꼴)" eval 'printf "\$d\n" > "$CUR/mock/bound_sed1"'; }
u07() { mk_case u07 gbrlx110 510110; touch "$CUR/mock/find_fail"; run_block "${1:-}"
  chk "u07 음성 (GT U1 — 110 (영수증 3 + 사후 검사 1) 에도 목록 find 가 첫 칸만 내고 끝 코드 1) — ③ 에서 멈춤" stopped_at "③" "영수증 · 사후 검사 목록을 못 읽었다"; }
# V1 — 가림이 안 바꾼 출력 (agy P2-1 — '$HOME' 을 찍기 전에 죽은 단계 · 판독은 OUT_SHA256 직접 일치로 받는다 · 증명 줄은 바뀐 출력만)
early_crash() {  # $1 = 잡 폴더 · $2 = 단계 — 그 출력에서 PP 블록 (홈 경로가 찍히는 곳) 을 뺀다 (PP 를 읽기 전에 죽은 꼴 · 영수증 · 사후 검사 맞춤)
  python3 -B - "$1/$2.out" <<'PY' || return 1
import re, sys
p = sys.argv[1]; s = open(p).read()
t = re.sub(r"     PseudoPot\. #.*?\n\n", "", s, flags=re.S)
assert t != s and "PseudoPot" not in t and "pseudo_local" not in t
open(p, "w").write(t)
PY
  local x; for x in "$1/$2.receipt" "$1/$2.postcheck"; do [ ! -e "$x" ] || fixrc "$x" || return 1; done; }
v01() { mk_case v01 gbrlx110 510110; early_crash "$(JDOF)" 04_open_relax || { echo "      출력 고치기 실패"; return 1; }; run_block "${1:-}"
  chk "v01 양성 (GT V1 agy P2-1 — 110 의 04 (사후 검사) 출력에 홈 경로가 없음 (PP 전에 죽은 꼴) · 안 바뀐 출력은 증명 줄 없이 직접 일치 · 전 판은 ⑤ 'raw = red' 로 멈췄다) — 회수 · push · 증명 3 줄 · 판독 가림 증명 3 + 직접 일치 1" pushed_ok 4 3
  chk "v01 증명에 04 줄 없음 · collect BOUND 줄 '3 줄'" bash -c '! grep -q "^BOUND 04_open_relax" "$1/verify/$2/redaction_proof.txt" && grep -q "redaction_proof.txt 3 줄 = 가림이 바꾼 출력" "$1/verify/$2/collect_510110.txt"' _ "$CUR" "$RAWP/gbrlx110_510110"; }
v02() { mk_case v02 gbrlx111 510111; local J0 x; J0=$(JDOF); for x in 01_rigid_d08p00 02_rigid_d10p00 03_gb_relax 04_open_relax; do early_crash "$J0" "$x" || { echo "      출력 고치기 실패"; return 1; }; done; run_block "${1:-}"
  chk "v02 양성 (GT V1 — 결속 4 출력 다 가림이 안 바꿈 → 증명 파일 없음 · 판독 직접 일치 4)" pushed_ok 4 0; }
# V4 — 부른 셸 옵션 (agy P2-4 — 두 블록 서브셸 머리에서 set +f · shopt -u nocasematch nullglob failglob nocaseglob · unset GLOBIGNORE)
c37() { mk_case c37 gbrlx111 510111; PPRE="shopt -s nocasematch nullglob failglob nocaseglob"$'\n'; run_block "$PPRE${1:-$BLOCK}"
  chk "c37 양성 (GT V4 — 부른 셸 shopt -s nocasematch nullglob failglob nocaseglob · 회수 · push 두 블록 다)" pushed_ok 4; }
c38() { mk_case c38 gbrlx111 510111; PPRE="set -f"$'\n'; run_block "$PPRE${1:-$BLOCK}"; chk "c38 양성 (GT V4 — 부른 셸 set -f · 두 블록 다)" pushed_ok 4; }
c39() { mk_case c39 gbrlx111 510111; PPRE="GLOBIGNORE='*'"$'\n'; run_block "$PPRE${1:-$BLOCK}"; chk "c39 양성 (GT V4 — 부른 셸 GLOBIGNORE='*' · 두 블록 다)" pushed_ok 4; }
n99m() { mk_case n99m gbrlx111 510111; shaf '*/s/PSEUDO_SHA256' "$(printf 'A%.0s' $(seq 64))  -"; run_block "shopt -s nocasematch"$'\n'"${1:-$BLOCK}"
  chk "n99m 음성 (GT V4 agy h64_nocasematch_upperhex — 부른 셸 nocasematch + sha256sum 이 대문자 64 자 · 전 판 h64 의 '[!0-9a-f]' 는 대소문자를 안 가려 받았다) — ③ 에서 '못 셌다' 로 멈춤" \
    stopped_at "③" "PSEUDO_SHA256 의 sha256 을 못 셌다"; }
n99n() { mk_case n99n gbrlx111 510111; run_block "readonly GLOBIGNORE='*'"$'\n'"${1:-$BLOCK}"
  chk "n99n 음성 (부른 셸의 GLOBIGNORE 가 읽기 전용이면 못 풀어 멈춤 (실패로 닫힘)) — 처음에 멈춤 · push 0 · 원격 그대로 · 손대지 않음" \
    eval 'has "⛔ 부른 셸의 GLOBIGNORE · GIT_* 를 못 풀었다" && has "⛔ 멈췄다" && ! grep -aq "^== " "$CUR/out.txt" && no_push && no_cref && remote_same && untouched'; }
# V8 — 증명 다시 대조의 결속 이름 (agy P3-1 — 같은 영수증 둘 · 줄기 다름 · 앞 '-') · 점 파일 (agy P3-2)
n99l() { MB=${1:-} neg n99l gbrlx111 510111 "⑥" "'.env' — 정한 파일 이름 · 꼴이 아니다" "agy P3-2 — 점 파일 '.env'" FW x '.env'; }
v8a() { MB=${1:-} neg v8a gbrlx111 510111 "⑤" "결속 목록 줄 꼴이 틀렸다" "GT V8 agy P3-1 — 결속 목록의 영수증 · 출력 이름이 '-' 로 시작 (증명 다시 대조 직전에 바꿈 · 판독이 거부하는 꼴)" eval 'printf "1s/^/-/\n1s/ / -/\n" > "$CUR/mock/bound_sed"'; }
v8b() { MB=${1:-} neg v8b gbrlx111 510111 "⑤" "영수증 · 사후 검사 줄기 ≠ 출력 줄기 (01_rigid_d08p00.receipt)" "GT V8 agy P3-1 — 영수증 줄기 ≠ 출력 줄기" eval 'printf "1s/ 01_rigid_d08p00.out / 02_rigid_d10p00.out /\n" > "$CUR/mock/bound_sed"'; }
v8c() { MB=${1:-} neg v8c gbrlx111 510111 "⑤" "결속 목록에 같은 영수증이 둘" "GT V8 agy P3-1 — 같은 영수증 줄 둘" eval 'printf "1p\n" > "$CUR/mock/bound_sed"'; }
# 로컬 회수 ref (refs/gbrlx/collect/<이름>_<번호>) — 있으면 ④ 에서 멈춤 · ⑥ 은 없을 때만 만든다 (update-ref 의 옛 값 빈칸)
n101() { mk_case n101 gbrlx111 510111; git -C "$CH/work/Yonghoon-DEM-DFT" update-ref refs/gbrlx/collect/gbrlx111_510111 "$BASE_SHA"; run_block "${1:-}"
  CREF_LEFT=1 chk "n101 음성 (GT — 앞 회 로컬 회수 ref 가 남아 있음) — ④ 에서 멈춤 · 그 ref 를 안 건드림 · push 0" stopped_at "④" "로컬 회수 ref refs/gbrlx/collect/gbrlx111_510111 가 이미 있다 — 지우지 않는다"
  chk "n101 그 ref = 그대로 (받은 판)" test "$(cref_list)" = "refs/gbrlx/collect/gbrlx111_510111 $BASE_SHA"; }
n100() { mk_case n100 gbrlx111 510111; touch "$CUR/mock/cref_race"; run_block "${1:-}"
  CREF_LEFT=1 chk "n100 음성 (GT — ⑥ 대조 뒤 로컬 회수 ref 가 그사이 생김) — ⑥ 에서 '못 만들었다' 로 멈춤 · 덮지 않음 · push 0" stopped_at "⑥" "로컬 회수 ref refs/gbrlx/collect/gbrlx111_510111 를 못 만들었다"
  chk "n100 그 ref = 그사이 생긴 값 그대로 (덮지 않음)" test "$(cref_list)" = "refs/gbrlx/collect/gbrlx111_510111 $BASE_SHA"; }

# ── push 블록 (12-21 GT) — 로컬 회수 커밋 다시 대조 · 내용 지문 D · origin 이 움직였으면 새 끝 위에 같은 회수 폴더로 다시 · 그 SHA 만 ──
MAINR() { echo "$CH/work/Yonghoon-DEM-DFT"; }
cref_c() { git -C "$(MAINR)" rev-parse "refs/gbrlx/collect/${CN}_$CJ"; }
cref_set() { git -C "$(MAINR)" update-ref "refs/gbrlx/collect/${CN}_$CJ" "$1"; }
cmsg() { git -C "$(MAINR)" cat-file commit "$1" | sed '1,/^$/d'; }
ibbct() {  # $1 = tree · $2 = 메시지 · 나머지 = -p 부모 … — ibb 신원 (AN = 작성자 이름 바꿈) 커밋 (시험이 손댄 꼴)
  local t=$1 m=$2; shift 2
  printf '%s\n' "$m" | GIT_AUTHOR_NAME=${AN:-ibb} GIT_AUTHOR_EMAIL=ibb@localhost GIT_COMMITTER_NAME=ibb GIT_COMMITTER_EMAIL=ibb@localhost git -C "$(MAINR)" commit-tree "$t" "$@"; }
tree_with() {  # $1 = 커밋 · $2 = 경로 · $3 = 글 (빈칸 = 그 경로 지움) → 바꾼 tree
  local I=$CUR/tidx
  rm -f "$I"; GIT_INDEX_FILE=$I git -C "$(MAINR)" read-tree "$1" || return 1
  if [ -n "$3" ]; then GIT_INDEX_FILE=$I git -C "$(MAINR)" update-index --add --cacheinfo "100644,$(printf '%s\n' "$3" | git -C "$(MAINR)" hash-object -w --stdin),$2" || return 1
  else GIT_INDEX_FILE=$I git -C "$(MAINR)" update-index --force-remove "$2" || return 1; fi
  GIT_INDEX_FILE=$I git -C "$(MAINR)" write-tree; }
origin_add() {  # $1 = 경로 · $2 = 글 — 다른 세션이 origin 가지에 커밋 하나를 올린 꼴 (회수 뒤 · push 블록 전)
  local P=$CUR/other; rm -rf "$P"; git clone -q -b "$BR" "$CUR/origin.git" "$P" && mkdir -p "$P/$(dirname "$1")" && printf '%s\n' "$2" > "$P/$1" \
    && git -C "$P" add -A && git -C "$P" -c user.name=other -c user.email=other@example.invalid commit -qm "other session: $1" && git -C "$P" push -q origin "$BR"; }
pblock_stop() {  # $1 = 단계 · $2 = ⛔ 문구 조각 — push 블록이 멈춤: push 0 (git push · 받음) · origin 끝 그대로 · 로컬 회수 ref 그대로 · 이 세션 ref 0 (REF_LEFT 면 남아도 됨)
  [ "$PRC" != 0 ] && grep -aqF "⛔ 멈췄다" "$CUR/pout.txt" && phas "$2" || { echo "      push 블록 멈춤 줄 · '$2' 없음"; tail -3 "$CUR/pout.txt" | sed 's/^/      │ /'; return 1; }
  [ "$(grep -aE '^== (①|②|③|④) ' "$CUR/pout.txt" | tail -1 | cut -c1-6)" = "== $1" ] && ! phas "✅ 회수 push 끝" || { echo "      멈춘 단계 ≠ $1"; return 1; }
  [ -z "$EOFPUSH" ] && [ "$(cnt "$CUR/mock/pushlog")" = "$PUSH0" ] && [ "$(cnt "$CUR/mock/received")" = "$RECV0" ] || { echo "      push 를 했다"; return 1; }
  [ "$(cref_list)" = "$CREF0" ] || { echo "      로컬 회수 ref 가 바뀌었다"; return 1; }
  [ "$(origin_sha)" = "$PORG" ] && no_sref; }
pcase() {  # $1 칸 · $2 단계 · $3 문구 · $4 설명 · 나머지 = 회수 뒤 · push 전에 손댈 명령 — 회수 (양성) → 손댐 → push 블록 → 멈춤
  local id=$1 st=$2 frag=$3 msg=$4; shift 4
  mk_case "$id" gbrlx111 510111; run_block; chk "$id 회수 (push 블록 전 · 양성)" collected_ok
  "$@"; PUSH0=$(cnt "$CUR/mock/pushlog"); RECV0=$(cnt "$CUR/mock/received"); PORG=$(origin_sha); CREF0=$(cref_list)
  run_push "${PB:-${MPB:-}}" "${PD:-}"
  chk "$id 음성 (push 블록 · $msg) — $st 에서 '$frag' 로 멈춤 · push 0 · origin · 로컬 회수 ref 그대로" pblock_stop "$st" "$frag"; }
pn01() { pcase pn01 "①" "이 회수 꼴이 아니다" "로컬 회수 커밋의 메시지를 바꿔 ref 를 옮김 (내용 지문은 같다)" eval 'c=$(cref_c); cref_set "$(ibbct "$(git -C "$(MAINR)" rev-parse "$c^{tree}")" "tampered message" -p "$(git -C "$(MAINR)" rev-parse "$c^")")"'; }
pn02() { pcase pn02 "①" "로컬 회수 커밋의 내용 지문이 D 와 다르다" "회수 폴더 파일 하나를 바꾼 커밋으로 ref 를 옮김" \
  eval 'c=$(cref_c); cref_set "$(ibbct "$(tree_with "$c" "$RAWP/${CN}_$CJ/03_gb_relax.err" tampered)" "$(cmsg "$c")" -p "$(git -C "$(MAINR)" rev-parse "$c^")")"'; }
pn03() { pcase pn03 "①" "이 회수 꼴이 아니다" "회수 폴더 밖 파일 하나를 더한 커밋으로 ref 를 옮김 (내용 지문은 같다)" \
  eval 'c=$(cref_c); cref_set "$(ibbct "$(tree_with "$c" kb/extra.txt extra)" "$(cmsg "$c")" -p "$(git -C "$(MAINR)" rev-parse "$c^")")"'; }
pn04() { local PD; PD=$(printf '%064d' 0); pcase pn04 "①" "로컬 회수 커밋의 내용 지문이 D 와 다르다" "다른 D (64 자 16 진 · 회수 블록이 찍은 값 아님)" true; }
pn05() { pcase pn05 "①" "로컬 회수 커밋이 없다" "로컬 회수 ref 가 없음 (회수 블록 전 · 이미 push 함)" eval 'git -C "$(MAINR)" update-ref -d "refs/gbrlx/collect/${CN}_$CJ"'; }
pn06() { pcase pn06 "③" "가 origin 에 이미 있다 — 덮지 않는다" "회수 뒤 다른 세션이 같은 회수 폴더를 origin 에 올림" eval 'origin_add "$RAWP/${CN}_$CJ/old.txt" other'; }
pn07() { local PD=FILL_DIGEST; pcase pn07 "①" "내용 지문 D 가 64 자 16 진이 아니다" "셋째 줄 D 자리표시 그대로" true; }
pn08() { local PB=${MPB:-$PBLOCK}; PB=${PB/"$NJD0"/"N=gbrlx999; J=510111; D=FILL_DIGEST"}; pcase pn08 "①" "잡 이름 'gbrlx999' 은 이 블록 대상이 아니다" "이름이 셋 밖" true; }
pn09() { pcase pn09 "①" "이 회수 꼴이 아니다" "작성자만 바꾼 커밋으로 ref 를 옮김 (트리 · 부모 · 메시지 같음)" \
  eval 'c=$(cref_c); cref_set "$(AN=mallory ibbct "$(git -C "$(MAINR)" rev-parse "$c^{tree}")" "$(cmsg "$c")" -p "$(git -C "$(MAINR)" rev-parse "$c^")")"'; }
pn10() { local REF_LEFT=1; pcase pn10 "③" "(ls-remote 못 읽음) 와 다르다" "push 블록의 ls-remote 실패 (원격 가지를 못 읽음 · 받은 ref 는 남기고 알림)" eval 'touch "$CUR/mock/lsr_fail"'
  chk "pn10 push 블록 이 세션 ref 하나 (refs/gbfetch/p510111-…) = 받은 SHA · 정리 실패 알림" pkept_ref; }
pkept_ref() { [ "$(sref_list | wc -l)" = 1 ] && [ "$(sref_list | awk '{print $2}')" = "$BASE_SHA" ] && sref_list | grep -q "^refs/gbfetch/p510111-" && phas "⛔ 이 세션 ref 정리 실패 — refs/gbfetch/p510111-" || { echo "      남은 ref: $(sref_list | tr '\n' ' ')"; return 1; }; }
pn12() { pcase pn12 "①" "로컬 회수 커밋에 부모가 없다" "회수 폴더만 든 뿌리 커밋 (부모 없음 · 내용 지문 같음) 으로 ref 를 옮김" \
  eval 'c=$(cref_c); rm -f "$CUR/tidx2"; GIT_INDEX_FILE=$CUR/tidx2 git -C "$(MAINR)" read-tree --prefix="$RAWP/${CN}_$CJ/" "$c:$RAWP/${CN}_$CJ" && cref_set "$(ibbct "$(GIT_INDEX_FILE=$CUR/tidx2 git -C "$(MAINR)" write-tree)" "$(cmsg "$c")")"'; }
pn14() { pcase pn14 "①" "이 회수 꼴이 아니다" "부모 둘 (병합 · 둘째 부모 = 이 저장소의 남의 커밋) 커밋으로 ref 를 옮김 (트리 · 메시지 같음)" \
  eval 'c=$(cref_c); x=$(ibbct "$(git -C "$(MAINR)" rev-parse "$c^^{tree}")" "foreign local"); cref_set "$(ibbct "$(git -C "$(MAINR)" rev-parse "$c^{tree}")" "$(cmsg "$c")" -p "$(git -C "$(MAINR)" rev-parse "$c^")" -p "$x")"'; }
pp01() { mk_case pp01 gbrlx111 510111; run_block "${1:-}"; local O
  chk "pp01 회수 (push 블록 전 · 양성)" collected_ok
  origin_add litdb/other_session.txt "litdb note" || { chk "pp01 origin 커밋 준비" false; return; }; O=$(origin_sha); RECV0=$(cnt "$CUR/mock/received")
  PBASE=$O PSKIPC=1 chk "pp01 양성 (GT — 회수 뒤 다른 세션이 origin 가지에 커밋을 올림 → push 블록이 새 끝 위에 같은 회수 폴더로 커밋 하나 다시 (내용 지문 같음) → push 한 번)" pushed_ok 4
  chk "pp01 origin 끝의 부모 = 다른 세션 커밋 · 그 파일 그대로 · 끝 ≠ 로컬 회수 커밋 (다시 만든 커밋) · 작성자 ibb · 회수 폴더 = 내용 지문 D" bash -c '
    [ "$(git --git-dir="$1/origin.git" rev-parse "refs/heads/$2^")" = "$3" ] && git --git-dir="$1/origin.git" cat-file -e "refs/heads/$2:litdb/other_session.txt" &&
    grep -aq "origin 이 움직였다" "$1/pout.txt"' _ "$CUR" "$BR" "$O"; }
pp03() { mk_case pp03 gbrlx111 510111; run_block "${1:-}"; local O
  chk "pp03 회수 (push 블록 전 · 양성)" collected_ok
  origin_add litdb/other_session.txt "litdb note" || { chk "pp03 origin 커밋 준비" false; return; }; O=$(origin_sha); RECV0=$(cnt "$CUR/mock/received")
  printf '[user]\n\tname = Real Person\n\temail = real@example.invalid\n[author]\n\tname = Real Author\n\temail = author@example.invalid\n[committer]\n\tname = Real Committer\n\temail = committer@example.invalid\n' > "$CH/.gitconfig"
  XENV=(GIT_AUTHOR_NAME="Real Person" GIT_AUTHOR_EMAIL=real@example.invalid GIT_COMMITTER_NAME="Real Person" GIT_COMMITTER_EMAIL=real@example.invalid)
  PBASE=$O PSKIPC=1 chk "pp03 양성 (GT — origin 이 움직였고 부른 셸 GIT_AUTHOR_* · GIT_COMMITTER_* · git 설정 user · author · committer 가 있어도 다시 만든 커밋 작성자 · 커미터 = ibb)" pushed_ok 4; }
p00() {  # push 블록 구조 — 첫 줄 set +H · 둘째 줄 '검사용 · run 아님' · 셋째 줄 자리표시 · bash -n · push 한 번 마지막 줄 · 그 SHA 만 · lease · 태그 안 보냄 · 정리 = push 성공에 && · 그 줄 뒤 없음
  local b=$PBLOCK0
  chk "p00 push 블록 구조: 첫 줄 set +H · 둘째 줄 '# 검사용 · run 아님' · 셋째 줄 = '$NJD0' · bash -n 통과" bash -c '[ "$(head -1 <<< "$1")" = "set +H" ] && sed -n 2p <<< "$1" | grep -q "^# 검사용 · run 아님" && [ "$(sed -n 3p <<< "$1")" = "$2" ] && bash -n <(printf "%s\n" "$1")' _ "$b" "$NJD0"
  chk "p00 push 블록 구조: git push 는 마지막 줄에 한 번 · 다시 대조한 SHA (\$PS) 만 · --no-follow-tags · lease = 받은 끝 (\$T) · --force 없음 · push 성공에 && 원격 끝을 다시 읽어 (rb) 같을 때만 로컬 회수 ref 를 지움 · 못 지운 것은 ⚠ 로 따로 · 그 줄 뒤 없음" bash -c '
    [ "$(grep -c "git -C \"\$MAIN\" push" <<< "$1")" = 1 ] && ! grep -qE -- "--force( |\"|$)|push -f|\+\\\$PS" <<< "$1" && tail -1 <<< "$1" | grep -qE "^ && git -C \"\\\$MAIN\" push --no-follow-tags --force-with-lease=\"refs/heads/\\\$B:\\\$T\" origin \"\\\$PS:refs/heads/\\\$B\" && \{ RB=\\\$\(rb \"\\\$MAIN\"\); if \[ \"\\\$RB\" != \"\\\$PS\" \]; then echo \"⚠ push 는 받아들여졌다 [^\"]*\"; elif git -C \"\\\$MAIN\" update-ref -d \"\\\$CR\" \"\\\$C\" 2>/dev/null; then echo \"✅ 회수 push 끝 [^\"]*\"; else echo \"✅ 회수 push 끝 [^\"]*\"; echo \"⚠ 로컬 회수 ref [^\"]*\"; fi; \} \) \|\| \{ echo \"⛔ 멈췄다 — [^\"]*\"; false; \}; \}$"' _ "$b"
  chk "p00 push 블록 구조: 서브셸 머리 (set +f +C · IFS · shopt -u nocasematch nullglob failglob nocaseglob · GLOBIGNORE · GIT_*) · 이 세션 ref (refs/gbfetch/p\$J-<임시 폴더>) · 받은 SHA = ls-remote 일 때만 · update-ref -d 셋 (끝 정리 · 받은 뒤 · push 뒤 로컬 회수 ref)" bash -c '
    grep -qF "$2" <<< "$1" && grep -qF "FR=refs/gbfetch/p\$J-\$(printf '"'"'%s'"'"' \"\${TMP##*/}\" | tr -c '"'"'A-Za-z0-9'"'"' '"'"'-'"'"')" <<< "$1" &&
    [ "$(grep -o "update-ref -d" <<< "$1" | wc -l)" = 3 ] && [ "$(grep -o "FOK=1" <<< "$1" | wc -l)" = 1 ] && grep -qF "GIT_TERMINAL_PROMPT=0 git -C \"\$MAIN\" ls-remote origin \"refs/heads/\$B\"" <<< "$1"' _ "$b" "$HEAD0"
  chk "p00 push 블록 구조 (Codex GV P0-1): 보내는 곳 대조 (ours — 받는 주소 · 보내는 주소) 는 push 바로 앞 줄 · 그 밖에서 origin 주소를 안 찍는다 · 다시 읽기 (rb) 는 ③ 과 같은 엄격한 awk" bash -c '
    n=$(wc -l <<< "$1"); [ "$(sed -n "$((n - 1))p" <<< "$1" | grep -cF " && { ours \"\$MAIN\" && ours \"\$MAIN\" --push || { echo \"⛔ ")" = 1 ] && [ "$(grep -c "get-url" <<< "$1")" = 1 ] &&
    [ "$(grep -oF "awk -v r=\"refs/heads/\$B\" '"'"'\$2 == r { n++; s = \$1; if (\$0 != s \"\\t\" r || length(s) != 40 || s ~ /[^0-9a-f]/) bad = 1 } END { if (n == 1 && !bad) print s }'"'"'" <<< "$1" | wc -l)" = 2 ]' _ "$b"
  chk "p00 push 블록 구조: 내용 지문 = 'git ls-tree -r --full-tree <커밋> -- \$DST' 의 sha256 (h64) — 회수 블록 ⑥ 과 같은 명령 · 같은 가지 · 회수 폴더 · 로컬 ref 이름" bash -c '
    grep -qF "git -C \"\$MAIN\" ls-tree -r --full-tree \"\$C\" -- \"\$DST\" > \"\$TMP/lt\"" <<< "$1" && grep -qF "git -C \"\$MAIN\" ls-tree -r --full-tree \"\$NC\" -- \"\$DST\" > \"\$TMP/lt\" && [ -s \"\$TMP/lt\" ] && DG=\$(h64 \"\$TMP/lt\")" <<< "$2" &&
    grep -qF "B=claude/friendly-meitner-lldvar; MAIN=\$HOME/work/Yonghoon-DEM-DFT; DST=db/raw/dem_req03_gb_relax_stage2_2026_12_15/\${N}_\$J; CR=refs/gbrlx/collect/\${N}_\$J" <<< "$1" && grep -qF "CR=refs/gbrlx/collect/\${N}_\$J" <<< "$2"' _ "$b" "$BLOCK0"; }

# ── 12-22 GV — 마지막 문 (두 블록 같은 글) · 로그 보기 + 여덟 글자 · 새 끝 대조 (부모 · 봉인 · lease) · 옛 블록 회수본 · 싼 고침 (F5 · F12 · F13 · F14 · F15 · F21) · 옛 python ──
OLDREV=39c993af3   # 사용자가 12-22 에 받아 간 옛 회수 블록의 판 (evac 가지로 받음 · 서식 목록은 정보) — 그 로컬 커밋을 새 push 블록이 보내야 한다
old_block() { git -C "$REPO" show "$OLDREV:kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md" 2>/dev/null | awk '/^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}'; }
old_collect() {  # $1 = 칸 · 나머지 = 손댈 명령 — 옛 블록으로 회수 (origin 에 evac 가지 = 회수 때의 판) → OLDOK
  local o; mk_case "$1" gbrlx111 510111 "${OJS:-}"; shift; "$@"; o=$(old_block); OLDOK=""   # OJS = 집 꼴 (partial)
  [ "$(printf '%s\n' "$o" | sed -n 3p)" = "$NJ0" ] && grep -q '^B=claude/evac-2026-12-16;' <<< "$o" || { echo "      옛 블록을 못 읽었다 — 커밋 $OLDREV 이 이 저장소에 없으면 (얕은 복제) 'git fetch --unshallow' 뒤 다시"; return 1; }
  git --git-dir="$CUR/origin.git" update-ref refs/heads/claude/evac-2026-12-16 "$BASE_SHA"; run_block "$o"; OLDB=1 collected_ok && OLDOK=1; }
gv01() { MB=${1:-} neg gv01 gbrlx111 510111 "⑥" "03_gb_relax.err:2 — 정한 글자 밖 U+00E9 U+200B" "회수 블록 마지막 문 — 정한 글자 밖 (라틴 é · 폭 없는 공백)" eval 'printf "ok\ncaf\303\251\342\200\213\n" > "$(JDOF)/03_gb_relax.err"'
  chk "gv01 로컬 회수 ref 안 만듦 · 임시 worktree 지움 (메인 저장소 worktree 목록에도 없음)" eval 'no_wt && no_cref && has "로컬 회수 ref 안 만듦 · 임시 worktree 지움"'
  printf 'ok\n' > "$(JDOF)/03_gb_relax.err"; run_block "${1:-}"; chk "gv01 그 뒤 같은 블록이 다시 돈다 (남은 것이 길을 안 막음)" collected_ok; }
gv02() { MB=${1:-} neg gv02 gbrlx111 510111 "⑥" "'extra.json' — 정한 파일 이름 · 꼴이 아니다" "회수 블록 마지막 문 — 정한 이름 밖 JSON (12-23 agy P2-3 — JSON 은 manifest.json 하나 · 그 글은 봉인에 들어 있어 깨지면 ① 에서 멈춘다)" FW '{"a": 1}' extra.json; }
gv02b() { local PD=; pcase gv02b "②" "manifest.json — JSON 으로 안 읽힌다" "마지막 문 — 깨진 JSON (회수 뒤 바뀐 커밋 + 그 커밋의 D)" tamper_raw manifest.json '{"a": '; }
tamper_err() { local c; c=$(cref_c); cref_set "$(ibbct "$(tree_with "$c" "$RAWP/${CN}_$CJ/03_gb_relax.err" "$1")" "$(cmsg "$c")" -p "$(git -C "$(MAINR)" rev-parse "$c^")")"
  PD=$(git -C "$(MAINR)" ls-tree -r --full-tree "$(cref_c)" -- "$RAWP/${CN}_$CJ" | sha256sum | cut -c1-64); }   # 회수본 한 파일을 바꾸고 D 도 새로 (사람이 그 D 를 붙인 꼴)
gv03() { local PD=; pcase gv03 "②" "03_gb_relax.err:1 — 정한 글자 밖 U+001B" "마지막 문 — 정한 글자 밖 (회수 뒤 바뀐 커밋 + 그 커밋의 D) · 로그 안 보여 줌" tamper_err $'x\033[1m'
  chk "gv03 RAW_SHA256SUMS 와 안 맞는 것도 적음 · 확인 글자를 묻지 않음" eval 'phas "RAW_SHA256SUMS — 회수 폴더의 다른 파일 다와 하나씩 맞지 않는다" && ! phas "여덟 글자"'; }
gv04() { old_collect gv04 eval 'printf "caf\303\251\n" >> "$(JDOF)/03_gb_relax.err"'; chk "gv04 옛 블록 회수 (é 는 옛 블록에서 정보라 로컬 커밋까지 감)" test -n "$OLDOK"
  PORG=$(origin_sha); CREF0=$(cref_list); run_push "${MPB:-}"
  chk "gv04 음성 (옛 블록 회수본 · 정한 글자 밖) — 새 push 블록 ② 에서 '정한 글자 밖 U+00E9' 로 멈춤 · push 0 · 로컬 회수 ref 그대로" pblock_stop "②" "03_gb_relax.err:1 — 정한 글자 밖 U+00E9"; }
typed() {  # $1 칸 · $2 넣을 글 (printf %b · '@' = 화면의 여덟 글자) · $3 설명 — 확인 글자가 아니면 ② 에서 멈춤
  mk_case "$1" gbrlx111 510111; run_block; chk "$1 회수 (push 블록 전 · 양성)" collected_ok
  PORG=$(origin_sha); CREF0=$(cref_list); VIN=$2 run_push "${MPB:-}"
  chk "$1 음성 ($3) — ② 에서 '확인 글자가 아니다' 로 멈춤 · push 0 · 로컬 회수 ref 그대로" pblock_stop "②" "⛔ 확인 글자가 아니다 — push 안 함"; }
gv05() { typed gv05 'deadbeef\n@\n' "틀린 여덟 글자 (다음 줄에 맞는 글자가 와도 다시 안 받음)"; }
gv05b() { typed gv05b '@0\n' "맞는 글자 뒤에 글자 하나 더"; }
gv06() { typed gv06 '\c' "표준 입력 끝 (EOF)"; }
gv07() { typed gv07 '\n\n   \n\t\n' "빈 줄 · 빈칸 줄만 있고 끝"; }
gv08() { mk_case gv08 gbrlx111 510111; run_block
  VIN='\n\n \t\n\r\n@\r\n' chk "gv08 양성 (빈 줄 · 빈칸 줄 · CR 줄 뒤에 여덟 글자 · 끝 CR — 붙여넣기 뒤에 남은 줄) — push" pushed_ok 4; }
gv09() { pcase gv09 "③" "를 품지 않는다 — 가지가 다시 쓰였거나 다른 가지다" "origin 가지가 다시 쓰임 (끝이 회수 커밋의 부모를 안 품음)" eval '
    git --git-dir="$CUR/origin.git" update-ref "refs/heads/$BR" "$(git -c user.name=other -c user.email=other@example.invalid --git-dir="$CUR/origin.git" commit-tree "$BASE_SHA^{tree}" -m rewritten)"'; }
gv10() { pcase gv10 "③" "이 회수본과 다르다 — push 안 함" "회수 뒤 origin 끝의 입력 봉인 (SHA256SUMS) 이 바뀜" eval 'origin_add "$INP/111_0.45/SHA256SUMS" "0000  other"'; }
lease_lost() {  # push 는 불렀지만 원격이 안 받음 · ④ · 로컬 회수 ref 그대로 · origin = 그사이 옮겨진 끝 (PNEW)
  phas "⛔ 멈췄다" && ! phas "✅ 회수 push 끝" && [ "$(grep -aE '^== (①|②|③|④) ' "$CUR/pout.txt" | tail -1 | cut -c1-6)" = "== ④" ] || { echo "      ④ 에서 멈추지 않았다"; tail -3 "$CUR/pout.txt"; return 1; }
  [ "$(cnt "$CUR/mock/pushlog")" = $((PUSH0 + 1)) ] && [ "$(cnt "$CUR/mock/received")" = "$RECV0" ] && [ "$(origin_sha)" = "$(cat "$CUR/mock/pnew")" ] || { echo "      원격이 받았거나 끝이 바뀌었다"; return 1; }
  [ "$(cref_list)" = "$CREF0" ] && no_sref; }
gv11() { mk_case gv11 gbrlx111 510111; run_block; chk "gv11 회수 (push 블록 전 · 양성)" collected_ok; local O
  CREF0=$(cref_list); echo forward > "$CUR/mock/push_move"; run_push "${MPB:-}"; O=$(origin_sha)
  chk "gv11 음성 (③ 뒤 push 직전에 다른 세션이 origin 에 커밋을 올림) — 원격이 안 받음 (lease) · 그 커밋 그대로 · 로컬 회수 ref 그대로" lease_lost
  PUSH0=$(cnt "$CUR/mock/pushlog"); RECV0=$(cnt "$CUR/mock/received")
  PBASE=$O PSKIPC=1 chk "gv11 같은 블록을 다시 붙이면 새 끝 위에 다시 만들어 push" pushed_ok 4; }
gv11b() { mk_case gv11b gbrlx111 510111; run_block; chk "gv11b 회수 (push 블록 전 · 양성)" collected_ok
  origin_add litdb/other_session.txt "litdb note" || { chk "gv11b origin 커밋 준비" false; return; }; RECV0=$(cnt "$CUR/mock/received"); CREF0=$(cref_list)
  echo back > "$CUR/mock/push_move"; run_push "${MPB:-}"
  chk "gv11b 음성 (③ 뒤 push 직전에 origin 끝이 한 커밋 뒤로 돌아감 — 보통 push 면 빨리 감기라 받아서 지운 커밋을 되살린다) — 원격이 안 받음 (lease)" lease_lost; }
gv12() { old_collect gv12 true; chk "gv12 옛 블록 ($OLDREV · evac 가지) 로 회수 — 로컬 커밋 · 부모 = evac 끝" test -n "$OLDOK"; local O
  origin_add litdb/other_session.txt "litdb note" || { chk "gv12 origin 커밋 준비" false; return; }; O=$(origin_sha); RECV0=$(cnt "$CUR/mock/received"); ORG_REFS=$(origin_refs)
  PBASE=$O PSKIPC=1 chk "gv12 양성 (옛 블록 회수본 + friendly 가 앞서 있음) — 새 push 블록이 그 D 그대로 friendly 새 끝 위에 push · evac 가지 그대로" pushed_ok 4; }
# ibb 저장소는 부분 사본 — 커밋 · 다시 만들기 때 다른 세션 파일의 내용을 받아 오지 않는다 (12-22 사용자의 첫 회수가 ⑥ 에서 816 MB · 약 7 분 받았다)
miss() { git -C "$(MAINR)" rev-list --objects --all --missing=print | grep -c '^?'; }   # 로컬에 없는 파일 내용 수 (이 명령은 안 받아 온다)
origin_many() {  # $1 = 폴더 — 다른 세션이 origin 가지에 서로 다른 파일 다섯을 커밋 하나로 올린 꼴
  local P=$CUR/other i; rm -rf "$P"; git clone -q -b "$BR" "$CUR/origin.git" "$P" && mkdir -p "$P/$1" || return 1
  for i in 1 2 3 4 5; do printf '%s %s\n' "$1" "$i" > "$P/$1/f$i.txt"; done
  git -C "$P" add -A && git -C "$P" -c user.name=other -c user.email=other@example.invalid commit -qm "other session: $1" && git -C "$P" push -q origin "$BR"; }
pc01() { local CASE_BASE m0 m1 m2 O; mk_case pc01 gbrlx111 510111 partial && origin_many litdb/a && git -C "$(MAINR)" fetch -q origin || { chk "pc01 차림" false; return; }
  CASE_BASE=$(origin_sha); m0=$(miss); run_block "${1:-}"; m1=$(miss)
  chk "pc01 회수 (저장소 = 부분 사본 · 양성)" collected_ok
  chk "pc01 회수 블록이 다른 세션 파일의 내용을 안 받아 온다 (로컬에 없는 것 5 → 5 · 지금 $m0 → $m1)" test "$m0 $m1" = "5 5"
  origin_many litdb/b || { chk "pc01 origin 커밋 준비" false; return; }; O=$(origin_sha); RECV0=$(cnt "$CUR/mock/received")
  PBASE=$O PSKIPC=1 chk "pc01 양성 (부분 사본 + 회수 뒤 origin 이 움직임) — 새 끝 위에 다시 만들어 push" pushed_ok 4; m2=$(miss)
  chk "pc01 push 블록도 안 받아 온다 (새 끝의 다섯까지 로컬에 없는 것 10 · 지금 $m2)" test "$m2" = 10; }
pc02() { local m1 m2 O; OJS=partial old_collect pc02 true; chk "pc02 옛 블록 ($OLDREV · evac 가지) 로 회수 (저장소 = 부분 사본) — 영수증 4 · 사후 검사 0 · 가린 회수 증명 4 줄 (12-22 사용자의 111 꼴)" \
    eval 'test -n "$OLDOK" && has "✓ 결속 4 개 (영수증 4 · 사후 검사 0)" && [ "$(cmsg "$(cref_c)")" = "DEM 03 stage 2: 510111 gbrlx111 job folder raw (RC=0, home path redacted, redaction proof 4)" ] && [ "$(git -C "$(MAINR)" ls-tree -r --name-only "$(cref_c)" -- "$RAWP/${CN}_$CJ" | wc -l)" = 29 ]'
  origin_many litdb/b && git -C "$(MAINR)" fetch -q origin || { chk "pc02 origin 커밋 준비" false; return; }; m1=$(miss); O=$(origin_sha); RECV0=$(cnt "$CUR/mock/received"); ORG_REFS=$(origin_refs)
  PBASE=$O PSKIPC=1 chk "pc02 양성 (그 옛 커밋 + friendly 가 앞서 있음) — 새 push 블록이 그 D 그대로 friendly 새 끝 위에 push" pushed_ok 4; m2=$(miss)
  chk "pc02 push 블록이 friendly 새 파일의 내용을 안 받아 온다 (로컬에 없는 것 5 → 5 · 지금 $m1 → $m2)" test "$m1 $m2" = "5 5"; }
gv13() { MB=${1:-} neg gv13 gbrlx111 510111 "①" "잡 폴더 이름에 줄바꿈 · 제어 글자가 있다: 04_open?relax.EXIT" "F5 — EXIT 이름에 줄바꿈 (collect_<번호>.txt 에 한 줄로 들어간다)" eval ': > "$(JDOF)/04_open"$'"'\\n'"'"relax.EXIT"'; }
gv13b() { MB=${1:-} neg gv13b gbrlx111 510111 "①" "잡 폴더 이름에 줄바꿈 · 제어 글자가 있다: sub/a?b.EXIT" "F5 — 한 단 아래 EXIT 이름에 ESC" eval 'mkdir -p "$(JDOF)/sub" && : > "$(JDOF)/sub/a"$'"'\\033'"'"b.EXIT"'; }
gv13c() { MB=${1:-} neg gv13c gbrlx111 510111 "①" "잡 폴더 이름에 줄바꿈 · 제어 글자가 있다: tmp?x" "F5 — 회수에서 빼는 폴더 이름 (뺀 것 목록에 들어간다) 에 못 푼 바이트" eval 'mkdir -p "$(JDOF)/tmp"$'"'\\377'"'"x"'; }
gv13d() { MB=${1:-} neg gv13d gbrlx111 510111 "①" "잡 폴더 이름 목록을 못 읽었다 (find 끝 코드)" "F5 — 이름 목록 find 가 실패" touch_mock nm_fail; }
touch_mock() { touch "$CUR/mock/$1"; }
gv14() { MB=${1:-} neg gv14 gbrlx111 510111 "⑤" "RAW_SHA256SUMS 를 못 만들었다 (find · sha256sum 끝 코드 · 줄 수 ≠ 파일 수)" "F12 — RAW 목록 find 가 다 내고 끝 코드 1" touch_mock raw_fail; }
gv14b() { MB=${1:-} neg gv14b gbrlx111 510111 "⑤" "RAW_SHA256SUMS 를 못 만들었다 (find · sha256sum 끝 코드 · 줄 수 ≠ 파일 수)" "F12 — RAW 목록에서 파일 하나가 빠지고 끝 코드 0" touch_mock raw_short; }
gv15() { mk_case gv15 gbrlx111 510111; mkdir -p "$CUR/foreign"; git init -q --bare "$CUR/foreign/x.git"
  XENV=(GIT_DIR="$CUR/foreign/x.git" GIT_WORK_TREE="$CUR/foreign" GIT_INDEX_FILE="$CUR/foreign/idx" GIT_OBJECT_DIRECTORY="$CUR/foreign/x.git/objects" GIT_COMMON_DIR="$CUR/foreign/x.git"); run_block "${1:-}"
  chk "gv15 양성 (F13 — 부른 셸에 GIT_DIR · GIT_WORK_TREE · GIT_INDEX_FILE · GIT_OBJECT_DIRECTORY · GIT_COMMON_DIR 이 export 돼 있음 · 두 블록 다)" pushed_ok 4
  chk "gv15 그 남의 저장소는 비어 있는 그대로" bash -c '[ -z "$(git --git-dir="$1/foreign/x.git" for-each-ref)" ] && [ ! -e "$1/foreign/idx" ] && [ -z "$(find "$1/foreign/x.git/objects" -type f)" ]' _ "$CUR"; }
gv15b() { mk_case gv15b gbrlx111 510111; mkdir -p "$CUR/foreign"; git init -q --bare "$CUR/foreign/x.git"
  XENV=(GIT_DIR="$CUR/foreign/x.git" GIT_WORK_TREE="$CUR/foreign" GIT_INDEX_FILE="$CUR/foreign/idx"); PPRE="IFS=:"$'\n'; run_block "$PPRE${1:-$BLOCK}"
  chk "gv15b 양성 (F13 + 부른 셸 IFS=: — 머리에서 IFS 를 먼저 되돌려야 GIT_* 이름 목록이 갈린다 · bash unset 은 줄바꿈 든 이름 하나에 끝 코드 0 을 주고 아무것도 안 푼다)" pushed_ok 4; }
gv16() { mk_case gv16 gbrlx111 510111; PPRE="set -C"$'\n'; run_block "$PPRE${1:-$BLOCK}"; chk "gv16 양성 (F14 — 부른 셸 set -C (noclobber) · 두 블록 다)" pushed_ok 4; }
gv17() { local b=${1:-$BLOCK}; MB="shopt -s nocasematch"$'\n'"${b/"$NJ0"/"N=GBRLX111; J=510111"}" neg gv17 gbrlx111 510111 "①" "잡 이름 'GBRLX111' 은 이 블록 대상이 아니다" "F15 — 부른 셸 nocasematch + 대문자 이름 (전 판은 case 가 서브셸 머리 앞이라 받았다)" true; }
gv17b() { local PB=${MPB:-$PBLOCK}; PB="shopt -s nocasematch"$'\n'"${PB/"$NJD0"/"N=GBRLX111; J=510111; D=FILL_DIGEST"}"; pcase gv17b "①" "잡 이름 'GBRLX111' 은 이 블록 대상이 아니다" "F15 — push 블록도 부른 셸 nocasematch + 대문자 이름" true; }
gv19() { mk_case gv19 gbrlx111 510111; touch "$CUR/mock/pyold"; XENV=(LC_ALL=C); run_block "${1:-}"
  chk "gv19 양성 (부른 셸 LC_ALL=C + UTF-8 모드 없는 python (Python 3.6 이하 꼴) — '-c' 에 한글 글을 주면 시작도 못 하고 print 는 죽는 자리 · 두 블록 다)" pushed_ok 4
  chk "gv19 화면 로그가 안 깨짐" view_full; }
# ── 12-22 Codex GV 회신 — P0-1 보내는 곳 · 다시 읽기 · P2-3 정리를 따로 · P1-1 push 직전 글자 그대로 검사 · P1-2 다 보여 줬을 때만 여덟 글자 · P2-1 목록 실패 ──
rd_src() { sed -n "/<<'PY' &&\$/,/^PY\$/p" <<< "$1" | sed '1d;$d'; }   # 블록 안 python 글 (<<'PY' 와 PY 사이)
mcfg() { git -C "$(MAINR)" config "$@"; }
othr() { cp -r "$CUR/origin.git" "$CUR/other.git" && "$@" && OTH=$(git --git-dir="$CUR/other.git" for-each-ref); }   # 다른 저장소 (origin 의 사본) + 이 저장소의 원격 설정을 바꿈
dest() {  # $1 칸 · $2 설명 · 나머지 = 원격 설정을 바꿀 명령 — ④ 에서 '우리 저장소 하나로 안 읽힌다' 로 멈춤 · 두 저장소 다 그대로 · 화면에 주소 없음
  local id=$1 msg=$2; shift 2
  pcase "$id" "④" "⛔ 보낼 곳이 우리 GitHub 저장소 하나로 안 읽힌다" "$msg" othr "$@"
  chk "$id 다른 저장소도 그대로 · 화면에 주소를 안 찍음" eval '[ -n "$OTH" ] && [ "$(git --git-dir="$CUR/other.git" for-each-ref)" = "$OTH" ] && ! grep -aqiE "other\.git|origin\.git|github\.com" "$CUR/pout.txt"'; }
gv20() { dest gv20 "보내는 주소 (pushurl) 가 다른 저장소 — 받는 주소는 그대로" eval 'mcfg remote.origin.pushurl "$CUR/other.git"'; }
gv20b() { dest gv20b "보내는 주소 둘 (우리 저장소 + 다른 저장소)" eval 'mcfg remote.origin.pushurl "$CUR/origin.git" && mcfg --add remote.origin.pushurl "$CUR/other.git"'; }
gv20c() { dest gv20c "받는 주소 둘 (둘째 = 다른 저장소 · 보내는 주소는 우리 저장소 하나)" eval 'mcfg --add remote.origin.url "$CUR/other.git" && mcfg remote.origin.pushurl "$CUR/origin.git"'; }
gv20d() { dest gv20d "받는 주소가 다른 저장소 · 보내는 주소는 우리 저장소" eval 'mcfg remote.origin.url "$CUR/other.git" && mcfg remote.origin.pushurl "$CUR/origin.git"'; }
gv20e() { dest gv20e "받는 주소 조회가 끝 코드 1 (글은 맞게 나옴)" eval 'echo 1 > "$CUR/mock/url_rc_fetch"'; }
gv20f() { dest gv20f "보내는 주소 조회가 끝 코드 1 (글은 맞게 나옴)" eval 'echo 1 > "$CUR/mock/url_rc_push"'; }
gv20g() { dest gv20g "진짜 git 의 url.<다른 곳>.insteadOf 가 origin 주소를 바꿈" eval 'mcfg "url.$CUR/other.git.insteadOf" "$CUR/origin.git"'; }
gv20h() { dest gv20h "진짜 git 의 url.<다른 곳>.pushInsteadOf 가 보내는 주소만 바꿈" eval 'mcfg "url.$CUR/other.git.pushInsteadOf" "$CUR/origin.git"'; }
gv20i() { dest gv20i "url 둘 (둘째 = 다른 저장소 · pushurl 없음 — git push 는 둘 다에 보낸다)" eval 'mcfg --add remote.origin.url "$CUR/other.git"'; }
gvurl() {  # 보내는 곳 대조 함수 ours() 만 — push 블록의 그 줄을 그대로 꺼내 가짜 git 이 찍는 주소로 (양성 = 우리 저장소의 주소 꼴 · 음성 = 닮은 주소 · 두 줄 · 빈 줄 · 끝 코드)
  local f u w; f=$(grep -m1 '^ && ours() {' <<< "${MPB:-$PBLOCK}"); f=${f# && }; f=${f% \\}
  [ -n "$f" ] || { chk "gvurl push 블록에 ours() 줄이 있다" false; return; }
  _ou() { ( git() { printf "$u\n"; return "${URC:-0}"; }; eval "$f"; ours x ${w:-} ) > /dev/null 2>&1; }
  for u in https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git https://github.com/yonghoon7153-source/yonghoon-dem-dft https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/ \
      https://someone@github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git https://x-access-token:tok_1-a@github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git HTTPS://GitHub.com/Yonghoon7153-Source/YONGHOON-DEM-DFT.git \
      git@github.com:yonghoon7153-source/Yonghoon-DEM-DFT.git github.com:yonghoon7153-source/Yonghoon-DEM-DFT ssh://git@github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git ssh://git@github.com:22/yonghoon7153-source/Yonghoon-DEM-DFT.git; do
    for w in "" --push; do chk "gvurl 양성 ($u${w:+ · $w})" _ou; done; done
  w=
  for u in https://github.com/someone-else/Yonghoon-DEM-DFT.git https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT-fork.git https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git.example.invalid https://github.com/x-yonghoon7153-source/Yonghoon-DEM-DFT.git \
      https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/x https://example.invalid/github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git https://github.com.example.invalid/yonghoon7153-source/Yonghoon-DEM-DFT.git https://xgithub.com/yonghoon7153-source/Yonghoon-DEM-DFT.git \
      https://githubxcom/yonghoon7153-source/Yonghoon-DEM-DFT.git https://github.com@example.invalid/yonghoon7153-source/Yonghoon-DEM-DFT.git 'https://example.invalid#@github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git' 'https://example.invalid?@github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git' \
      'https://example.invalid\\@github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git' https://example.invalid/@github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git http://github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git git@example.invalid:yonghoon7153-source/Yonghoon-DEM-DFT.git \
      git@github.com.example.invalid:yonghoon7153-source/Yonghoon-DEM-DFT.git ext::https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git /srv/github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git "" \
      "$GHU\\n$GHU" "https://example.invalid/x.git\\n$GHU" "$GHU\\nhttps://example.invalid/x.git"; do
    chk "gvurl 음성 ('$u')" eval '! _ou'; done
  u=$GHU; URC=1 chk "gvurl 음성 (글은 맞는데 git 끝 코드 1)" eval '! _ou'; }
nopin() {  # push 는 받아들여졌는데 원격 끝을 확인하지 못함 — ⚠ 한 줄 · 끝 코드 0 · '✅ 회수 push 끝' · '⛔' 없음 · push 한 번 · 로컬 회수 ref 그대로
  [ "$PRC" = 0 ] && phas "⚠ push 는 받아들여졌다" && ! phas "✅ 회수 push 끝" && ! phas "⛔" || { echo "      ⚠ 줄이 아니다 (끝 코드 $PRC)"; tail -3 "$CUR/pout.txt" | sed 's/^/      │ /'; return 1; }
  [ "$(cnt "$CUR/mock/pushlog")" = $((PUSH0 + 1)) ] && [ "$(cnt "$CUR/mock/received")" = $((RECV0 + 1)) ] && git --git-dir="$CUR/origin.git" cat-file -e "refs/heads/$BR:$RAWP/${CN}_$CJ/done.txt" || { echo "      push 가 한 번이 아니다"; return 1; }
  [ "$(cref_list)" = "$CREF0" ] && no_sref || { echo "      로컬 회수 ref 가 남지 않았다: $(cref_list | tr '\n' ' ')"; return 1; }; }
gv21() { mk_case gv21 gbrlx111 510111; run_block; chk "gv21 회수 (push 블록 전 · 양성)" collected_ok
  CREF0=$(cref_list); echo move > "$CUR/mock/push_after"; run_push "${MPB:-}"
  chk "gv21 음성 (Codex GV P0-1 — push 직후 다른 세션이 그 위에 커밋을 올림 → 원격 끝 ≠ 보낸 SHA) — '받아들여졌다 · 확인 못 함' · 로컬 회수 ref 남김" nopin
  PUSH0=$(cnt "$CUR/mock/pushlog"); RECV0=$(cnt "$CUR/mock/received"); PORG=$(origin_sha); rm -f "$CUR/mock/push_after"; run_push "${MPB:-}"
  chk "gv21 같은 블록을 다시 붙이면 ③ 에서 '이미 있다' 로 멈춤 (두 번 안 올림)" pblock_stop "③" "가 origin 에 이미 있다 — 덮지 않는다"; }
gv21b() { mk_case gv21b gbrlx111 510111; run_block; chk "gv21b 회수 (push 블록 전 · 양성)" collected_ok
  CREF0=$(cref_list); echo lsr > "$CUR/mock/push_after"; run_push "${MPB:-}"
  chk "gv21b 음성 (Codex GV P0-1 — push 뒤 ls-remote 실패) — '받아들여졌다 · 확인 못 함' · 로컬 회수 ref 남김" nopin; }
gv22() { mk_case gv22 gbrlx111 510111; run_block; chk "gv22 회수 (push 블록 전 · 양성)" collected_ok
  CREF0=$(cref_list); : > "$(MAINR)/.git/refs/gbrlx/collect/${CN}_$CJ.lock"; run_push "${MPB:-}"
  chk "gv22 음성 (Codex GV P2-3 — push 확인 뒤 로컬 회수 ref 를 못 지움 (진짜 git · 잠금 파일)) — '✅ 회수 push 끝' + ⚠ 따로 · 끝 코드 0 · '⛔ 멈췄다' 없음 · ref 그대로 · 화면에 홈 경로 없음" eval '[ "$PRC" = 0 ] && phas "✅ 회수 push 끝 (" &&
    phas "⚠ 로컬 회수 ref (refs/gbrlx/collect/gbrlx111_510111) 만 못 지웠다" && ! phas "⛔" && [ "$(cref_list)" = "$CREF0" ] && [ "$(cnt "$CUR/mock/received")" = $((RECV0 + 1)) ] && ! phas "$CH"'; }
tamper_raw() {  # $1 = 파일 이름 · $2 = 글 — 회수본에 파일 하나를 더하거나 바꾸고 그 RAW_SHA256SUMS 줄 · D 도 새로 (마지막 문은 통과하는 꼴 — 사람이 그 D 를 붙임)
  local c d t r; c=$(cref_c); d=$RAWP/${CN}_$CJ
  r=$( { git -C "$(MAINR)" show "$c:$d/RAW_SHA256SUMS" | awk -v n="$1" 'substr($0, 67) != n'; printf '%s  %s\n' "$(printf '%s\n' "$2" | sha256sum | cut -c1-64)" "$1"; } )
  t=$(tree_with "$c" "$d/$1" "$2") && t=$(tree_with "$t" "$d/RAW_SHA256SUMS" "$r") && cref_set "$(ibbct "$t" "$(cmsg "$c")" -p "$(git -C "$(MAINR)" rev-parse "$c^")")"
  PD=$(git -C "$(MAINR)" ls-tree -r --full-tree "$(cref_c)" -- "$d" | sha256sum | cut -c1-64); }
lit() {  # $1 칸 · $2 문구 · $3 설명 · $4 파일 · $5 글 — push 직전 글자 그대로 검사에 걸림 · 로그 · 확인 글자 없음
  local PD=; pcase "$1" "②" "$2" "Codex GV P1-1 — $3" tamper_raw "$4" "$5"
  chk "$1 로그를 안 보여 주고 확인 글자를 묻지 않음 · 걸린 글을 화면에 안 찍음" eval '! phas "여덟 글자" && ! grep -aq "^== done.txt (" "$CUR/pout.txt" && { [ -z "'"${6:-}"'" ] || ! phas "'"${6:-}"'"; }'; }
gv23() { lit gv23 "IP 주소 꼴이 있다 (파일:줄 05_extra.out:1)" "안 보이는 .out 에 IPv4 (회수 뒤 바뀐 커밋 + 그 커밋의 D)" 05_extra.out "peer 192.0.2.17 up" 192.0.2.17; }
gv23b() { lit gv23b "IP 주소 꼴이 있다 (파일:줄 manifest.json:1)" "안 보이는 JSON 에 IPv6" manifest.json '{"peer": "2001:db8::17"}' 2001:db8::17; }
gv23c() { lit gv23c "홈 경로가 남았다 (파일:줄 05_extra.out:1)" "안 보이는 .out 에 홈 경로" 05_extra.out "wfc in $T/home/work/x" "$T/home/work"; }
gv23d() { lit gv23d "계정 이름이 남았다 (파일:줄 05_extra.out:1)" "안 보이는 .out 에 계정 이름" 05_extra.out "owner=${TUSER}_grp" "${TUSER}_grp"; }
gv23e() { lit gv23e "호스트 이름이 남았다 (파일:줄 05_extra.out:1)" "안 보이는 .out 에 호스트 이름 (대소문자 다름)" 05_extra.out "running on IBBtestLOGIN" IBBtestLOGIN; }
gv23f() { lit gv23f "05_$TUSER.out(파일 이름)" "파일 이름에 계정" "05_$TUSER.out" ok; }
gv23g() { lit gv23g "05_192.0.2.17.out(파일 이름)" "파일 이름에 IPv4 (정한 이름 규칙은 통과)" 05_192.0.2.17.out "ok"; }
gv23h() { lit gv23h "05_ibbtestlogin.out(파일 이름)" "파일 이름에 호스트 이름" 05_ibbtestlogin.out ok; }
gv23i() { pcase gv23i "②" "⛔ 글자 그대로 검사에 쓸 것을 못 읽었다: 계정" "Codex GV P1-1 — 계정 이름을 못 읽음 (USER 빔 · id 실패)" eval 'XENV=(USER=); touch "$CUR/mock/id_fail"'; }
gv23j() { pcase gv23j "②" "⛔ 글자 그대로 검사에 쓸 것을 못 읽었다: 호스트" "Codex GV P1-1 — 호스트 이름을 못 읽음 (hostname · uname 실패)" \
  eval ': > "$CUR/mock/hostname"; printf "#!/bin/bash\nexit 1\n" > "$CUR/bin/uname"; chmod +x "$CUR/bin/uname"'; }
gv23k() { pcase gv23k "②" "⛔ 글자 그대로 검사에 쓸 것을 못 읽었다: passwd" "Codex GV P1-1 — passwd 줄 (홈 별칭) 을 못 읽음 (getent 가 계정을 못 찾음)" touch_mock getent_none; }
gv23l() { pcase gv23l "②" "⛔ 글자 그대로 검사에 쓸 것을 못 읽었다: HOME" "Codex GV P1-1 — HOME 이 절대 경로가 아님 (홈 별칭을 못 정한다)" eval 'XENV=(HOME=.)'; }
gv23m() { pcase gv23m "②" "⛔ 커밋에서 파일을 못 꺼냈다" "Codex GV P1-1 — 검사할 파일을 커밋에서 못 꺼냄 (git cat-file 실패)" touch_mock blob_fail; }
gv23n() { mk_case gv23n gbrlx111 510111; run_block; chk "gv23n 회수 (push 블록 전 · 양성)" collected_ok; PORG=$(origin_sha); CREF0=$(cref_list)
  local o; o=$(cref_c); git -C "$(MAINR)" update-ref refs/heads/moved "$(ibbct "$(tree_with "$o" "$RAWP/${CN}_$CJ/05_extra.out" "peer 192.0.2.17")" x -p "$o")"
  chk "gv23n 양성 (글자 그대로 검사는 ① 이 고정한 커밋의 목록만 본다 — 저장소의 다른 커밋에 주소가 있어도 그대로 push)" pushed_ok 4; }
gv24() { pcase gv24 "②" "⛔ 로그를 끝까지 못 보여 줬다" "Codex GV P1-2 — 로그 보기 (cat) 가 한 줄도 못 찍고 실패" eval 'echo 0 > "$CUR/mock/cat_view"'
  chk "gv24 확인 글자를 안 냄" eval '! phas "── 위 로그를"'; }
gv24b() { pcase gv24b "②" "⛔ 로그를 끝까지 못 보여 줬다" "Codex GV P1-2 — 로그 보기 (cat) 가 한 줄만 찍고 실패" eval 'echo 1 > "$CUR/mock/cat_view"'
  chk "gv24b 한 줄은 찍혔고 확인 글자를 안 냄" eval 'phas "== PSEUDO" || grep -aqE "^== [^①②③④].* 줄\)$" "$CUR/pout.txt" && ! phas "── 위 로그를"'; }
gv25() {  # push 블록의 글자 그대로 검사를 이 저장소에 있는 402147 실물 회수 폴더에 — 진짜 QE 머리 줄 (v.7.4.1) · 증명 · sacct 를 주소로 안 본다 (가짜 계정 · 홈 · 호스트) / 자기 음성: 그 폴더에 있는 말을 계정으로 주면 걸린다
  local d=$RAWP/gbrlx010_402147 R=$T/gv25 s; rm -rf "$R"; mkdir -p "$R/a" "$R/b"; s=$(rd_src "${MPB:-$PBLOCK}"); printf '%s\n' "$s" > "$R/lc.py"
  git -C "$REPO" ls-tree -r --full-tree HEAD -- "$d" > "$R/lt"; [ "$(wc -l < "$R/lt")" -gt 10 ] && [ "$(wc -l <<< "$s")" -gt 80 ] || { chk "gv25 실물 폴더 목록 · push 블록의 검사 글" false; return; }
  chk "gv25 양성 (Codex GV P1-1 — 402147 실물 회수 폴더 ($(wc -l < "$R/lt") 파일) 가 push 블록의 글자 그대로 검사를 그대로 통과)" env HOME=/nonexistent/h "$REAL_PY" -I "$R/lc.py" "$REPO" "$R/lt" "$d" gbrlx010_402147 "$R/a" nosuchuser /nonexistent/p nosuchhost
  chk "gv25 꺼낸 파일 = 목록 (이름 · 내용)" eval '[ "$(ls -A "$R/a" | wc -l)" = "$(wc -l < "$R/lt")" ] && ( cd "$R/a" && for f in *; do [ "$(git hash-object --no-filters -- "$f")" = "$(git -C "$REPO" rev-parse "HEAD:$d/$f")" ] || exit 1; done )'
  chk "gv25 자기 음성 (계정 이름을 그 폴더에 있는 말 'PWSCF' 로 주면 1 로 멈춘다 — 실물 내용을 정말 읽는다)" eval 'env HOME=/nonexistent/h "$REAL_PY" -I "$R/lc.py" "$REPO" "$R/lt" "$d" gbrlx010_402147 "$R/b" PWSCF /nonexistent/p nosuchhost > "$R/o"; [ $? = 1 ] && grep -q "계정 이름이 남았다" "$R/o"'; }
gv26() { MB=${1:-} neg gv26 gbrlx111 510111 "①" "⛔ 뺀 것 (폴더 · EXIT) 목록을 못 읽었다" "Codex GV P2-1 — 뺀 것 목록 find 가 다 내고 끝 코드 1 (전 판은 파이프 뒤라 그냥 지나갔다)" touch_mock skip_fail; }
gv26b() { MB=${1:-} neg gv26b gbrlx111 510111 "①" "⛔ 뺀 것 (폴더 · EXIT) 목록을 못 읽었다" "Codex GV P2-1 — 남은 EXIT 목록 find 가 끝 코드 1 (전 판은 까닭 없이 멈췄다)" touch_mock exit_fail; }
gv26c() { MB=${1:-} neg gv26c gbrlx111 510111 "①" "⛔ 잡 폴더를 스냅숏으로 복사하지 못했다" "Codex GV P2-1 — 스냅숏의 '보통 파일만' find 가 아무것도 안 내고 끝 코드 1" touch_mock reg_fail; }
gv26d() { MB=${1:-} neg gv26d gbrlx111 510111 "①" "⛔ 큰 파일 목록을 못 읽었다" "Codex GV P2-1 — 한 파일 상한 find 가 아무것도 안 내고 끝 코드 1" touch_mock big_fail; }
gv26e() { MB=${1:-} neg gv26e gbrlx111 510111 "④" "⛔ 새 worktree 의 색인 목록을 못 읽었다" "Codex GV P2-1 — git ls-files 가 첫 칸만 내고 끝 코드 1" touch_mock lsf_fail; }
# ── 12-23 agy (⚑보조) GV 회신 — P1-1 · P2-2 콜론 둘 · 글이 바로 붙은 IPv6 · P2-1 물려받은 git 설정 · P2-3 JSON · 이름 · P2-4 옛 $USER · P2-6 서명 설정 · P3-1 여러 줄 값 ──
scanu() {  # $1 칸 · $2 블록 · $3 이름 — 그 블록 안 python 글의 주소 찾기 (ip_hits) 만: 걸려야 할 글 · 안 걸려야 할 글 (이름 · 시각 · MAC) · 적어 둔 한계 (이름과 못 가르는 꼴은 지나간다)
  local r; rd_src "$2" > "$T/scanu.py"
  r=$(timeout 120 "$REAL_PY" -I - "$T/scanu.py" 2>&1 <<'PY'
import sys
src = open(sys.argv[1], encoding="utf-8").read()
ns = {}
exec(compile(src[:src.index("# ── 공통 끝")], "scan", "exec"), ns)
A = "2001:0db8:0000:0000:0000:0000:0000:0001"
hit = ["node1.2001:db8::7", "node1.2001::7", "hosta.2001::7", "server0.fe80::1", "v6.::1", "x.::1", "2001:db8::1234cpu", "2001:db8::1234end", "2001:db8::1234err", "2001:db8::1234a", "2001:0db8:0:0:0:0:0:1234abc",
       A, "node" + A, "cafe" + A, "ip" + A, A + "z", "2001:db8::1z", "2001:db8::1node", "2001:db8::deadbeef", "host::ffff:c000:0201", "addrfe80::7", "x2001::7", "std::1", "cub::0", "7fe80::abcd",
       "peer_fe80::7", "peer_fe80::abcd", "peer.fe80::abcd", "xfe80::abcd:beef", "[2001:db8::7]:22", "peer=2001:db8::7.conf", "FE80::1%eth0", ":2001:db8::5", "addr:2001:db8::5/64", "2001:db8::7:zz", "peer c10:: up",
       "1:2:3:4:5:6:7:8", "a::b::", "::1"]
ok = ["std::vector", "std::bad_alloc", "std::__cxx11::basic_string", "obj::add", "torch::jit::decode", "at::cuda::Device", "c10::Error", "c10d::TCPStore", "integer :: n", "12:34:56", "2026-12-23T01:05:47+0900", "1-02:03:04",
      "f.f90:12:34: error", "00:1a:2b:3c:4d:5e", "10:20:30:40", "v.7.4.1 starts", "1.0E-02: 3",
      "xfe80::abcd", "x_2fe80::abcd", "bF0x2::"]   # 끝 셋 = 적어 둔 한계 — 두 낱말이 다 숫자로 시작하지 않고 앞 글자에 붙은 콜론 둘 (C++ 이름과 같은 꼴)
f = ns["ip_hits"]
print(" · ".join(["놓침 %r" % x for x in hit if not f(x.encode(), [])] + ["잘못 걸림 %r" % x for x in ok if f(x.encode(), [])]))
PY
  ) || r="읽지 못함: $(tail -1 <<< "$r")"
  [ -z "$r" ] || echo "      $r"
  chk "$1 주소 찾기만 ($3) — 콜론 둘 · 글이 바로 붙은 IPv6 까지 걸리고 C++ · Fortran 이름 · 시각 · MAC 은 안 걸린다 (agy P1-1 · P2-2)" test -z "$r"; }
gv30() { scanu gv30 "${1:-$BLOCK}" "회수 블록 rd.py"; }
gv30b() { scanu gv30b "${MPB:-$PBLOCK}" "push 블록 lc.py"; }
gv31() { MB=${1:-} neg gv31 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:1)" "agy P1-1 — 점 앞 낱말이 숫자로 끝나는 콜론 둘 IPv6 'node1.2001::7'" FW "peer node1.2001::7 up" 03_gb_relax.err; }
gv31b() { MB=${1:-} neg gv31b gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:1)" "agy P1-1 — 끝에 16 진 글자로 시작하는 말이 바로 붙은 IPv6 '2001:db8::1234cpu'" FW "from 2001:db8::1234cpu 3" 03_gb_relax.err; }
gv31c() { lit gv31c "IP 주소 꼴이 있다 (파일:줄 05_extra.out:1)" "안 보이는 .out 에 끝에 글이 바로 붙은 긴 IPv6 (agy P1-1)" 05_extra.out "peer 2001:0db8:0:0:0:0:0:1234abc up" 2001:0db8; }
gv31d() { lit gv31d "IP 주소 꼴이 있다 (파일:줄 manifest.json:1)" "안 보이는 JSON 에 'hosta.2001::7' (agy P1-1)" manifest.json '{"peer": "hosta.2001::7"}' 2001::7; }
crlf_err() { printf 'win line 1\r\nwin line 2\r\n' >> "$(JDOF)/03_gb_relax.err"; printf '[core]\n\tautocrlf = input\n' > "$CUR/evil.cfg"; }
gv32() { mk_case gv32 gbrlx111 510111; crlf_err; XENV=(GIT_CONFIG_GLOBAL="$CUR/evil.cfg"); run_block "${1:-}"
  chk "gv32 양성 (agy P2-1 — 부른 셸이 GIT_CONFIG_GLOBAL 로 남의 설정 (autocrlf=input) 을 물려줌 + CRLF 로그 · 안 풀면 ⑥ 에서 blob 이 달라진다 (n69) · 두 블록 다)" pushed_ok 4; }
gv32b() { mk_case gv32b gbrlx111 510111; crlf_err; XENV=(GIT_CONFIG_NOSYSTEM=0 GIT_CONFIG_SYSTEM="$CUR/evil.cfg"); run_block "${1:-}"
  chk "gv32b 양성 (agy P2-1 — 같은 설정을 GIT_CONFIG_SYSTEM 으로 물려줌 · 두 블록 다)" pushed_ok 4; }
to_other() { printf '[url "%s"]\n\tinsteadOf = %s\n' "$CUR/other.git" "$CUR/origin.git" > "$1"; }
gv32c() { mk_case gv32c gbrlx111 510111; run_block; chk "gv32c 회수 (push 블록 전 · 양성)" collected_ok; local o
  cp -r "$CUR/origin.git" "$CUR/other.git"; o=$(git --git-dir="$CUR/other.git" for-each-ref); to_other "$CUR/evil.cfg"; XENV=(GIT_CONFIG_GLOBAL="$CUR/evil.cfg")
  PSKIPC=1 chk "gv32c 양성 (agy P2-1 — push 때 부른 셸의 GIT_CONFIG_GLOBAL 이 origin 주소를 다른 저장소로 바꿈 · 블록이 풀어서 우리 저장소로 간다)" pushed_ok 4
  chk "gv32c 다른 저장소는 그대로" test "$(git --git-dir="$CUR/other.git" for-each-ref)" = "$o"; }
gv32d() { dest gv32d "집의 ~/.gitconfig 가 origin 주소를 다른 저장소로 바꿈 (푸는 환경 변수가 아니라 설정 파일 — 보내는 곳 대조가 잡는다 · agy P2-1)" eval 'to_other "$CH/.gitconfig"'; }
gv32e() { mk_case gv32e gbrlx111 510111; mkdir -p "$CUR/foreign"; git init -q --bare "$CUR/foreign/x.git"; printf '[bad\nx = \n' > "$CUR/bad.cfg"
  XENV=(GIT_CONFIG_GLOBAL="$CUR/bad.cfg" GIT_DIR="$CUR/foreign/x.git" GIT_WORK_TREE="$CUR/foreign" GIT_INDEX_FILE="$CUR/foreign/idx"); run_block "${1:-}"
  chk "gv32e 양성 (물려받은 git 설정 파일이 깨져 있어 'git rev-parse' 가 실패하는 셸 + GIT_DIR — 설정 변수를 먼저 풀어야 GIT_* 이름을 읽는다 · 두 블록 다)" pushed_ok 4
  chk "gv32e 그 남의 저장소는 비어 있는 그대로" bash -c '[ -z "$(git --git-dir="$1/foreign/x.git" for-each-ref)" ] && [ ! -e "$1/foreign/idx" ] && [ -z "$(find "$1/foreign/x.git/objects" -type f)" ]' _ "$CUR"; }
gv32f() { mk_case gv32f gbrlx111 510111; printf '[bad\nx = \n' > "$CH/.gitconfig"; run_block "${1:-}"
  chk "gv32f 음성 (집의 ~/.gitconfig 가 깨져 git 이 안 돎 — GIT_* 이름을 못 읽으면 처음에 멈춘다 (조용히 안 넘어간다)) — push 0 · 원격 그대로 · 손대지 않음" \
    eval 'has "⛔ 부른 셸의 GLOBIGNORE · GIT_* 를 못 풀었다 (읽기 전용 · git 이 안 돎)" && has "⛔ 멈췄다" && ! grep -aq "^== " "$CUR/out.txt" && no_push && no_cref && remote_same && untouched'; }
gv32g() { mk_case gv32g gbrlx111 510111; run_block; chk "gv32g 회수 (push 블록 전 · 양성)" collected_ok; PORG=$(origin_sha); CREF0=$(cref_list); printf '[bad\nx = \n' > "$CH/.gitconfig"; run_push "${MPB:-}"
  chk "gv32g 음성 (push 블록 · 집의 ~/.gitconfig 가 깨짐) — 처음에 멈춤 · push 0 · 로컬 회수 ref 그대로" \
    eval '[ "$PRC" != 0 ] && phas "⛔ 부른 셸의 GLOBIGNORE · GIT_* 를 못 풀었다 (읽기 전용 · git 이 안 돎)" && ! grep -aq "^== " "$CUR/pout.txt" && [ "$(cnt "$CUR/mock/pushlog")" = "$PUSH0" ] && [ "$(cref_list)" = "$CREF0" ] && [ "$(origin_sha)" = "$PORG" ]'; }
gv33() { MB=${1:-} neg gv33 gbrlx111 510111 "⑥" "'notes.json' — 정한 파일 이름 · 꼴이 아니다" "agy P2-3 — 안 보이는 쪽으로 가던 정한 이름 밖 JSON" FW '{"memo": "x"}' notes.json; }
gv33b() { MB=${1:-} neg gv33b gbrlx111 510111 "⑥" "'people.csv' — 정한 파일 이름 · 꼴이 아니다" "agy P2-3 — 정한 이름 밖 CSV" FW 'a,b' people.csv; }
gv33c() { MB=${1:-} neg gv33c gbrlx111 510111 "⑥" "'05_x.in.incomplete_20261223_010101' — 정한 파일 이름 · 꼴이 아니다" "agy P2-3 — 실행기가 안 만드는 이름 (.in 의 .incomplete_)" FW x 05_x.in.incomplete_20261223_010101; }
gv33d() { local PD=; pcase gv33d "②" "manifest.json — JSON 으로 안 읽힌다 (같은 키 두 번 · 묶음이 아닌 글도)" "agy P2-3 — JSON 에 같은 키 두 번 (앞 값이 조용히 버려진다)" tamper_raw manifest.json '{"a": 1, "a": 2}'; }
gv33e() { local PD=; pcase gv33e "②" "manifest.json — JSON 으로 안 읽힌다 (같은 키 두 번 · 묶음이 아닌 글도)" "agy P2-3 — JSON 이 글 하나" tamper_raw manifest.json '"free text"'; }
gv34() { MB=${1:-} neg gv34 gbrlx111 510111 "⑤" "계정 이름이 남았다 (파일:줄 03_gb_relax.err:1)" "agy P2-4 — 부른 셸의 USER 가 옛 이름 (진짜 계정 = id -un) · 로그에 진짜 계정" eval 'XENV=(USER=olduser9); FW "owner=${TUSER}_grp" 03_gb_relax.err'; }
gv34b() { MB=${1:-} neg gv34b gbrlx111 510111 "⑤" "계정 이름이 남았다 (파일:줄 03_gb_relax.err:1)" "agy P2-4 — 로그에 그 옛 이름 (USER 도 같이 본다)" eval 'XENV=(USER=olduser9); FW "scratch/olduser9/run" 03_gb_relax.err'; }
gv34c() { local PD=; pcase gv34c "②" "계정 이름이 남았다 (파일:줄 05_extra.out:1)" "agy P2-4 — push 때 USER 가 옛 이름 (그 이름도 있는 계정) · 안 보이는 .out 에 진짜 계정" \
  eval 'tamper_raw 05_extra.out "owner=${TUSER}_grp"; XENV=(USER=olduser9); echo olduser9 > "$CUR/mock/getent_also"'; }
gv34d() { mk_case gv34d gbrlx111 510111; touch "$CUR/mock/id_fail"; run_block "${1:-}"
  chk "gv34d 양성 (agy P2-4 — id 가 안 되면 부른 셸의 USER 로 · 두 블록 다)" pushed_ok 4; }
gv34e() { local PD=; pcase gv34e "②" "계정 이름이 남았다 (파일:줄 05_extra.out:1)" "agy P2-4 — push 때 USER 가 옛 이름 · 안 보이는 .out 에 그 옛 이름" eval 'tamper_raw 05_extra.out "scratch/olduser9/run"; XENV=(USER=olduser9)'; }
gv35() { mk_case gv35 gbrlx111 510111; mcfg commit.gpgsign true; mcfg gpg.program /bin/false; run_block "${1:-}"; local O
  chk "gv35 양성 (agy P2-6 — git 설정이 커밋 서명을 켜 뒀고 서명 도구가 안 됨 — 서명 없이 회수 커밋) — 회수" collected_ok
  origin_add litdb/other_session.txt "litdb note" || { chk "gv35 origin 커밋 준비" false; return; }; O=$(origin_sha); RECV0=$(cnt "$CUR/mock/received")
  PBASE=$O PSKIPC=1 chk "gv35 양성 (그 설정 그대로 · origin 이 움직여 다시 만든 커밋도) — push" pushed_ok 4; }
gv36() { local b=${1:-$BLOCK}; MB=${b/"$NJ0"/"N=gbrlx111; J=\$'510111\\nfoo'"} neg gv36 gbrlx111 510111 "①" "가 숫자가 아니다" "agy P3-1 — 잡 번호가 두 줄 (첫 줄만 숫자)" true; }
gv36b() { local PB=${MPB:-$PBLOCK}; PB=${PB/"$NJD0"/"N=gbrlx111; J=\$'510111\\nfoo'; D=FILL_DIGEST"}; pcase gv36b "①" "가 숫자가 아니다" "agy P3-1 — 잡 번호가 두 줄" true; }
gv36c() { local PD=; pcase gv36c "①" "내용 지문 D 가 64 자 16 진이 아니다" "agy P3-1 — D 가 두 줄 (첫 줄은 맞는 지문)" eval 'PD="\$'"'"'$(dgst)\\nfoo'"'"'"'; }
scan4_ok() {  # agy P1-1 · P2-2 — IPv6 찾는 글이 네 자리 (회수 rd.py · push lc.py · θ §4 · §4-1 의 RX) 에서 바이트까지 같다
  python3 -I - "$DOC" "${S2_THETA_DOC:-$REPO/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md}" <<'PY'
import re, sys
a = [re.findall(r"(?s)# ── IPv6 꼴 찾기.*?# ── IPv6 끝\n", open(p, encoding="utf-8").read()) for p in sys.argv[1:]]
ok = [len(x) for x in a] == [2, 2] and len(set(a[0] + a[1])) == 1 and a[0][0].count("\n") > 40
sys.stdout.write("" if ok else "      IPv6 찾는 글: 자리 %s · 서로 다른 글 %d\n" % ([len(x) for x in a], len(set(a[0] + a[1]))))
sys.exit(0 if ok else 1)
PY
}
gv_text() {  # $1 = 블록 → GV · NMR · VWR — 따옴표 안의 글만 꺼낸다 (eval 하지 않는다 · 꼴이 다르면 1)
  local x; x=$(grep -m1 "^NMR='[^']*'; VWR='[^']*'\$" <<< "$1") || return 1; NMR=${x#"NMR='"}; NMR=${NMR%%"'"*}; VWR=${x##*"VWR='"}; VWR=${VWR%"'"}
  x=$(sed -n "/^GV='/,/'\$/p" <<< "$1"); [ "$(tr -cd "'" <<< "$x" | wc -c)" = 2 ] || return 1; GV=${x#"GV='"}; GV=${GV%"'"}; [ "$(wc -l <<< "$GV")" -gt 20 ]; }
gunit() {  # 마지막 문 (블록의 GV 글 · NMR · VWR) 을 가짜 회수 폴더에 — 양성 둘 · 하나씩 어긋난 것 (칸마다 끝 코드 · 문구)
  local b=${1:-$BLOCK} R=$T/gunit D=db/raw/x/job_1 GV="" NMR="" VWR="" rc g
  gv_text "$b" || { chk "gunit 블록에서 GV · NMR · VWR 글을 꺼냄" false; return; }; rm -rf "$R"; mkdir -p "$R"; git init -q "$R/r"; g="git -C $R/r -c user.name=t -c user.email=t@t"
  _gb() { rm -rf "$R/r/db"; mkdir -p "$R/r/$D"; ( cd "$R/r/$D" && printf 'RC=0 WALL_S=10\n' > done.txt && printf 'line 1\nline §2 → 끝 ⚠\n' > chain.log && printf '{"a": 1}\n' > manifest.json && printf 'JOB DONE.\n' > 01_a.out && printf 'e\n' > 02_b.err.incomplete_20261221_010203 ); }
  _gs() { ( cd "$R/r/$D" && find . -type f ! -name RAW_SHA256SUMS -printf '%P\0' | LC_ALL=C sort -z | xargs -0 sha256sum > RAW_SHA256SUMS ); }
  _gt() { local w=$1 f=$2 m=$3; shift 3; _gb; ( cd "$R/r/$D" && eval "$1" ); [ -n "${NOSUM:-}" ] || _gs; [ -z "${2:-}" ] || ( cd "$R/r/$D" && eval "$2" ); GRC=$w; GFR=$f; _gx "$m"; }
  _gx() { $g add -A > /dev/null 2>&1; $g commit -qm x --allow-empty; printf '%s\n' "$GV" > "$R/gv.py"; python3 -I "$R/gv.py" "$R/r" "${GCO:-HEAD}" "$D" "$NMR" "$VWR" > "$R/o" 2>&1; GOT=$?; GO=$R/o; chk "gunit 마지막 문 — $1" eval '[ "$GOT" = "$GRC" ] && grep -qF -- "$GFR" "$GO"'; }
  _gt 0 'chain.log:2  line §2 → 끝 ⚠' "양성 — 로그를 파일:줄로 다 찍음" true
  _gt 0 '== 안 보인 파일 3 개 (기계가 쓴 정한 꼴 — 글자 그대로 검사만 했다): 01_a.out RAW_SHA256SUMS manifest.json' "양성 — 나머지 파일은 이름만" true
  _gt 0 'chain.log:1  a\rb\tc\\d' "양성 — CR · 탭 · 역슬래시는 보이게" "printf 'a\\rb\\tc\\\\d\\n' > chain.log"
  _gt 1 "'notes(1).log' — 정한 파일 이름 · 꼴이 아니다" "파일 이름 밖" "echo x > 'notes(1).log'"
  _gt 1 "'sub/a.log' — 정한 파일 이름 · 꼴이 아니다" "아래 폴더" "mkdir sub && echo x > sub/a.log"
  _gt 1 "'l.log' — 정한 파일 이름 · 꼴이 아니다" "링크" "ln -s done.txt l.log"
  _gt 1 "'chain.log' — 정한 파일 이름 · 꼴이 아니다" "실행 모드 (100755)" "chmod +x chain.log"
  _gt 1 'chain.log:1 — 정한 글자 밖 U+200B' "폭 없는 공백" "printf 'a\\342\\200\\213b\\n' > chain.log"
  _gt 1 '01_a.out:1 — 정한 글자 밖 U+001B' "ESC — 화면에 안 보이는 파일도" "printf 'a\\033[1mb\\n' > 01_a.out"
  _gt 1 'chain.log:1 — 정한 글자 밖 U+0000' "NUL" "printf 'a\\000b\\n' > chain.log"
  _gt 1 'chain.log:1 — 정한 글자 밖 U+000C' "FF" "printf 'a\\014b\\n' > chain.log"
  _gt 1 'chain.log:1 — 정한 글자 밖 U+0085' "NEL" "printf 'a\\302\\205b\\n' > chain.log"
  _gt 1 'chain.log:2 — UTF-8 글이 아니다' "못 푼 바이트 (줄 번호)" "printf 'ok\\n\\377\\n' > chain.log"
  _gt 1 'manifest.json — JSON 으로 안 읽힌다' "깨진 JSON" "printf '{\"a\": \\n' > manifest.json"
  _gt 1 'manifest.json — JSON 으로 안 읽힌다' "JSON 에 NaN (python 은 그냥 읽는다 · Codex GV P3)" "printf '{\"a\": NaN}\n' > manifest.json"
  _gt 1 'manifest.json — JSON 으로 안 읽힌다' "JSON 에 -Infinity" "printf '[1, -Infinity]\n' > manifest.json"
  _gt 0 'chain.log:1  line 1' "양성 — JSON 문자열 안의 NaN · Infinity 글자는 그대로" "printf '{\"a\": \"NaN Infinity\"}\n' > manifest.json"
  _gt 1 'manifest.json — JSON 으로 안 읽힌다' "JSON 에 같은 키 두 번 (python 은 뒤의 것만 읽는다 · agy P2-3)" "printf '{\"a\": 1, \"a\": 2}\n' > manifest.json"
  _gt 1 'manifest.json — JSON 으로 안 읽힌다' "JSON 안쪽 묶음에 같은 키 두 번" "printf '{\"x\": [{\"k\": 1, \"k\": 1}]}\n' > manifest.json"
  _gt 1 'manifest.json — JSON 으로 안 읽힌다' "묶음이 아닌 JSON — 글 하나" "printf '\"free text\"\n' > manifest.json"
  _gt 1 'manifest.json — JSON 으로 안 읽힌다' "묶음이 아닌 JSON — 수 하나" "printf '3\n' > manifest.json"
  _gt 1 'manifest.json — JSON 으로 안 읽힌다' "묶음이 아닌 JSON — null" "printf 'null\n' > manifest.json"
  _gt 0 'chain.log:1  line 1' "양성 — 다른 묶음의 같은 키 · 목록은 그대로" "printf '[{\"a\": 1}, {\"a\": {\"a\": 2}}]\n' > manifest.json"
  _gt 1 "'notes.json' — 정한 파일 이름 · 꼴이 아니다" "정한 이름 밖 JSON" "echo '{}' > notes.json"
  _gt 1 "'people.csv' — 정한 파일 이름 · 꼴이 아니다" "정한 이름 밖 CSV" "echo a,b > people.csv"
  _gt 1 "'01_a.in.incomplete_20261223_010101' — 정한 파일 이름 · 꼴이 아니다" "실행기가 안 만드는 이름 (.in 의 .incomplete_)" "echo x > 01_a.in.incomplete_20261223_010101"
  _gt 0 'gpumem.csv' "양성 — gpumem.csv · 03_x.in · 03_x.out.incomplete_ 는 쓰는 이름" "echo 0,1 > gpumem.csv; echo x > 03_x.in; echo x > 03_x.out.incomplete_20261223_010101"
  _gt 1 'RAW_SHA256SUMS — 회수 폴더의 다른 파일 다와 하나씩 맞지 않는다' "RAW 와 다른 내용" true "echo more >> chain.log"
  _gt 1 'RAW_SHA256SUMS — 회수 폴더의 다른 파일 다와 하나씩 맞지 않는다' "RAW 한 줄 빠짐" true "sed -i 1d RAW_SHA256SUMS"
  _gt 1 'RAW_SHA256SUMS — 회수 폴더의 다른 파일 다와 하나씩 맞지 않는다' "RAW 한 줄 더" true "printf '%064d  gone.txt\\n' 0 >> RAW_SHA256SUMS"
  NOSUM=1 _gt 1 'RAW_SHA256SUMS — 회수 폴더의 다른 파일 다와 하나씩 맞지 않는다' "RAW 없음" true
  _gt 1 '보일 로그가 하나도 없다' "보일 로그 0" "rm -f -- *.txt *.log *.err*"
  _gt 1 '  … +20' "까닭 줄은 40 까지 (+ 남은 수)" "for i in \$(seq 1 60); do printf '\\001\\n'; done > chain.log"
  chk "gunit 마지막 문 — 까닭 줄 수 = 40 (나머지는 수만)" test "$(grep -c '정한 글자 밖 U+0001' "$R/o")" = 40
  GCO=nope _gt 2 '⛔ 마지막 문 오류 (CalledProcessError)' "커밋이 없으면 끝 코드 2 (실패로 닫힘)" true; }

py36() {  # 표준입력 python 글이 python 3.6 문법으로 읽히고 f-문자열이 없나 (ibb 의 python3 판을 모른다 · 7 월 conda)
  python3 -I -c '
import ast, io, re, sys, tokenize
s = sys.stdin.read()
ast.parse(s, feature_version=(3, 6))
fs = getattr(tokenize, "FSTRING_START", -1)
bad = [t for t in tokenize.generate_tokens(io.StringIO(s).readline)
       if t.type == fs or (t.type == tokenize.STRING and "f" in re.match(r"[A-Za-z]*", t.string).group(0).lower())]
sys.exit(1 if bad else 0)' 2>/dev/null; }
gv_place_ok() {  # 회수 블록 — 커밋 대조 (final) 뒤 · 로컬 ref 앞 · 화면엔 멈출 때만 / push 블록 — 로컬 커밋 대조 뒤 · 문 → 글자 그대로 검사 → 화면에 다 → 여덟 글자 · fetch 앞
  local a b c l v h
  a=$(grep -nF 'rd.py" final "$W"' <<< "$BLOCK0" | cut -d: -f1); b=$(grep -nF ' && { gv "$NC" || { cat "$TMP/view"; ' <<< "$BLOCK0" | cut -d: -f1); c=$(grep -nF 'update-ref "$CR" "$NC" ""' <<< "$BLOCK0" | cut -d: -f1)
  [ -n "$a" ] && [ -n "$b" ] && [ -n "$c" ] && [ "$a" -lt "$b" ] && [ "$b" -lt "$c" ] && [ "$(grep -o 'TMP/view' <<< "$BLOCK0" | wc -l)" = 2 ] || { echo "      회수 블록 자리 ${a:-—} · ${b:-—} · ${c:-—}"; return 1; }
  a=$(grep -nF ' && ck "$C" "$P"' <<< "$PBLOCK0" | head -1 | cut -d: -f1); b=$(grep -nF ' && { gv "$C" || { cat "$TMP/view"; false; }; }' <<< "$PBLOCK0" | cut -d: -f1); c=$(grep -nF ' fetch -q origin ' <<< "$PBLOCK0" | cut -d: -f1)
  l=$(grep -nF ' && { python3 -I "$TMP/lc.py" "$MAIN" "$TMP/lt" "$DST" "${N}_$J" "$TMP/c" "$UN" ' <<< "$PBLOCK0" | cut -d: -f1); v=$(grep -nF ' && { cat "$TMP/view" || { echo "⛔ ' <<< "$PBLOCK0" | cut -d: -f1); h=$(grep -nF ' && VH=$(h64 "$TMP/view")' <<< "$PBLOCK0" | cut -d: -f1)
  [ -n "$a" ] && [ -n "$b" ] && [ -n "$c" ] && [ -n "$l" ] && [ -n "$v" ] && [ -n "$h" ] && [ "$a" -lt "$b" ] && [ "$b" -lt "$l" ] && [ "$l" -lt "$v" ] && [ "$v" -lt "$h" ] && [ "$h" -lt "$c" ] || { echo "      push 블록 자리 ${a:-—} · ${b:-—} · ${l:-—} · ${v:-—} · ${h:-—} · ${c:-—}"; return 1; }; }
lc_same_ok() {  # Codex GV P1-1 — 글자 그대로 검사 글 (처음 줄 ~ '# ── 공통 끝') 이 회수 블록 rd.py 와 push 블록 lc.py 에서 바이트까지 같다 · push 쪽도 python 3.6 문법 · 회수 블록은 그 함수를 ⑤ 에서 한 번 부른다
  local a b; a=$(rd_src "$BLOCK0" | sed '/^# ── 공통 끝/q'); b=$(rd_src "$PBLOCK0" | sed '/^# ── 공통 끝/q')
  [ -n "$a" ] && [ "$a" = "$b" ] && [[ $(tail -1 <<< "$a") = "# ── 공통 끝 — "* ]] && grep -q '^def check(nj, g, u, ph, hn):' <<< "$a" && grep -q '^def ip_hits(' <<< "$a" && grep -q '^def table(' <<< "$a" || { echo "      두 블록의 공통 글이 다르다 (또는 끝 표시 · check 가 없다)"; return 1; }
  rd_src "$PBLOCK0" | py36 && [ "$(rd_src "$BLOCK0" | grep -c '^    check(\*a)$')" = 1 ] && [ "$(rd_src "$PBLOCK0" | grep -c '^check(\*a)$')" = 1 ] && [ "$(rd_src "$PBLOCK0" | tail -1)" = 'check(*a)' ]; }
ppy_calls_ok() { local b=${PBLOCK0//'python3 -I "$TMP/lc.py" '/}; b=${b//"python3 -I -c 'import io, sys;"/}; ! grep -q python3 <<< "$b" && [ "$(grep -c 'python3 -I "$TMP/lc.py" ' <<< "$PBLOCK0")" = 1 ]; }   # push 블록의 python3 = 마지막 문 gv() · 글자 그대로 검사 뿐
gvlc() {  # 변이에서만 — 위 구조 검사 셋을 고친 블록에 (글자 그대로 검사가 두 블록에서 갈라짐 · 문 → 검사 → 로그 → 여덟 글자의 차례 · push 블록의 python3)
  local BLOCK0=${1:-$BLOCK0} PBLOCK0=${MPB:-$PBLOCK0}; chk "gvlc 두 블록의 글자 그대로 검사 글 · 부르는 자리 · 차례" eval 'lc_same_ok && ppy_calls_ok && gv_place_ok'; }

CASES="c01 c02 c03 c04 c05 c06 c07 c08 c09 c10 c11 c12 c13 c14 c15 c16 n01 n02 n03 n04 n05 n06 n07 n08 n09 n10 n11 n12 n13 n14 n15 n16 n17 n18 n19 n20 n21 n22 n23 n24 n25 n26 n27 n28 n29 n30 n31 n32 n33 n34 n35 n36 n37 n38 n39 n39b n40 n41 n42 n43 n44 n45 n46 n47 n48 c17 c18 c19 c20 c21 c22 c23 n49 n50 n51 n52 n53 n54 n55 n56 n57 n58 n58b n58c n59 n59b n60 n60b n61 n61b n62 n63 n63b n64 n64b n64c n65 n66 n67 n68 n68b n68c n69 n70 n70b n70c n70d n70e n71 n72 n73 n73b n73c n74 n75 n76 n76b n77 n77c n78 n78b n79 n79b n79c n79d n80 n80c c24 n81 n81b n81c n81d n82 s01 n83e n85 n85b n85c n85d n85e n85g n85h n85i n86 n86b n86c c25 n87p c26 c27 c28 n88 n88b n88c n88d n99d n99e c31 c32 c33 n99f n99g n99h n99i n99j u01 u01b u02 u03 u04 u05 u06 u07 v01 v02 c37 c38 c39 n99m n99n n99l v8a v8b v8c n101 n100 p00 pn01 pn02 pn03 pn04 pn05 pn06 pn07 pn08 pn09 pn10 pn12 pn14 pp01 pp03 gv01 gv02 gv03 gv04 gv05 gv05b gv06 gv07 gv08 gv09 gv10 gv11 gv11b gv12 gv13 gv13b gv13c gv13d gv14 gv14b gv15 gv15b gv16 gv17 gv17b gv19 gvurl gv20 gv20b gv20c gv20d gv20e gv20f gv20g gv20h gv20i gv21 gv21b gv22 gv23 gv23b gv23c gv23d gv23e gv23f gv23g gv23h gv23i gv23j gv23k gv23l gv23m gv23n gv24 gv24b gv25 gv26 gv26b gv26c gv26d gv26e gv02b gv30 gv30b gv31 gv31b gv31c gv31d gv32 gv32b gv32c gv32d gv32e gv32f gv32g gv33 gv33b gv33c gv33d gv33e gv34 gv34b gv34c gv34d gv34e gv35 gv36 gv36b gv36c r200 r201 r202 r203 r204 r205 r206 r207 r208 pc01 pc02 gunit"

if [ "$MODE" = --mutate ]; then
  MT=(); MO=(); MN=(); MO2=(); MN2=(); MO3=(); MN3=(); MK=()
  mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); MO2+=("${4:-}"); MN2+=("${5:-}"); MO3+=("${6:-}"); MN3+=("${7:-}"); MK+=(c); }
  pmut() { mut "$@"; MK[${#MK[@]}-1]=p; }   # push 블록 변이 (칸은 회수 블록 원문 · push 블록만 바꿔 MPB 로) · 바꿀 글 짝은 셋까지 (검사가 겹치는 자리는 함께 끈다)
  HU='unset -v GLOBIGNORE GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG_NOSYSTEM 2>/dev/null && LEV=$(git rev-parse --local-env-vars 2>/dev/null) && [ -n "$LEV" ] && unset -v $LEV 2>/dev/null || {'
  # ① 이름 · 번호 · 봉인 자리 · 계정/호스트/python3 · 큐 · 잡 폴더
  mut n01 '{ [ -n "$I" ] ||' '{ true ||'
  mut n02 '{ [[ $J =~ ^[0-9]+$ ]] ||' '{ true ||'
  mut n03 '{ [[ $EXP =~ ^[0-9a-f]{64}$ ]] ||' '{ true ||'
  mut n46 '{ [ -n "$U" ] && [ -n "$HN" ] && command -v python3 >/dev/null ||' '{ true ||'
  mut n46 '[ -n "$U" ] && [ -n "$HN" ] && command' '[ -n "$U" ] && command'                                     # 호스트 이름 빈칸을 안 보면 (누출 검사가 호스트 이름 없이 돈다)
  mut n04 '큐에서 빠진 뒤 다시"; false;; esac' '큐에서 빠진 뒤 다시"; true;; esac'
  mut n05 '{ SQ=$(squeue -u "$U" -h -o "%i") ||' '{ SQ=$(squeue -u "$U" -h -o "%i"; true) ||'
  mut n06 '{ [ -d "$JD" ] ||' '{ true ||'
  # ① 스냅숏 (R1) — 한 번 복사 · 보통 파일만 · EXIT 빼고
  mut n39 ' && NF0=$(find "$S" -mindepth 1 ! -type f) && [ -z "$NF0" ] ||' ' ||'                                              # 복사본에 링크가 섞여도 지나감
  mut n39b '-exec cp -P -t "$S" -- {} + )' '-exec cp -P -t "$S" -- {} + ; true )'                                 # 복사 실패 코드를 버림
  mut c03 'find . -maxdepth 1 -type f ! -name '\''*.EXIT'\'' -exec cp' 'find . -maxdepth 1 -type f -exec cp'      # EXIT 도 복사 (회수에 섞임)
  mut n25 '[ -z "$BIG" ] ||' 'true ||'
  # ① 가림 (R3) — 별칭 · 경계 · 긴 것부터 · 예약 이름 · 봉인 파일
  mut c01 'o = rx.sub(lambda m: tb[m.group(1)], b)' 'o = b'                                                      # 가림을 끄면 ② PP 검사 · ⑤ 누출 검사가 잡는다
  mut c06 'o = rx.sub(lambda m: tb[m.group(1)], b)' 'o = rx.sub(lambda m: tb[m.group(1)], b) if n.endswith(".out") else b' 'sys.exit(1 if hit else 0)' 'sys.exit(0)'   # .out 만 가리고 누출 검사도 끄면 시험이 잡는다 (exit_stop.log)
  mut c10 'h = os.environ.get("HOME", "").rstrip("/")' 'h = os.environ.get("HOME", "")'                           # 끝 '/' 를 남기면 '~scratch' 꼴
  mut c12 'for _ in range(40):' 'for _ in range(0):'                                                             # 링크 중간 경로를 안 셈
  mut c15 'v = {p, rp}' 'v = {p}'                                                                # realpath 를 안 셈 ('..' 링크는 글자로 풀면 틀림)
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
  mut n14 '{ [ "$(h64 "$S/SHA256SUMS")" = "$EXP" ] ||' '{ true ||'
  mut n15 '{ [ -s "$S/PSEUDO_SHA256" ] ||' '{ true ||'
  # R1 — 스냅숏 대신 잡 폴더를 다시 읽으면 (가림 직후 바꿔치기 = c08 이 잡는다)
  mut c08 'DRC=$(sed -nE '\''s/^RC=([0-9]+) WALL_S=[0-9]+$/\1/p'\'' "$S/done.txt")' 'DRC=$(sed -nE '\''s/^RC=([0-9]+) WALL_S=[0-9]+$/\1/p'\'' "$JD/done.txt")'
  mut c08 '[ "$(grep -c . "$S/done.txt")" = 1 ]' '[ "$(grep -c . "$JD/done.txt")" = 1 ]'
  mut c08 '{ ( cd "$S" && sha256sum -c --quiet SHA256SUMS ) ||' '{ ( cd "$JD" && sha256sum -c --quiet SHA256SUMS ) ||'
  mut c08 'HI=$(h64 "$S/$n.in")' 'HI=$(h64 "$JD/$n.in")'
  mut c08 'HO=$(h64 "$S/$n.out")' 'HO=$(h64 "$JD/$n.out")'
  # ② PP 줄 (R7 블록 쪽)
  mut n16 'bad.append(n)' 'pass'
  mut n37 'ok = ok and p.startswith(w) and' 'ok = ok and'                                                         # 이 잡 폴더 이름을 안 봄 (다른 잡의 pseudo_local 통과)
  mut n43 ' and "/" not in p[len(w):]' ''                                                                         # 한 단 더 들어간 경로 통과
  mut n42 ' and p[len(w):] not in ("", ".", "..")' ''                                                             # pseudo_local/.. 통과
  mut n41 'ok = len(re.findall(rb"PseudoPot\.\s*#", b)) == len(ps)' 'ok = True'                                    # PP 줄 수 대조 끄기
  mut n38 'ps = re.findall(rb"PseudoPot\.[ \t]*#[ \t]*[0-9]+' 'ps = re.findall(rb"PseudoPot\. #[ \t]*[0-9]+' 'rb"PseudoPot\.\s*#"' 'rb"PseudoPot\. #"'   # 빈칸 하나만 읽으면 (둘 다) 'PseudoPot.  #' 줄을 놓친다
  mut n63b 'bl = re.findall(rb"PseudoPot\.[ \t]*#[ \t]*[0-9]+' 'bl = re.findall(rb"PseudoPot\. #[ \t]*[0-9]+'   # 가리기 전 PP 신원도 빈칸 둘 머리를 읽어야 (12-17 GM P1-2)
  # ③ 결속 (스냅숏)
  mut n17 'cmp -s "$TMP/want" "$S/$r" ||' 'true ||'
  mut n19 '"$n" "$DRC" "$HI" "$HPP" "$HO" "$RT"' '"$n" "$(sed -n '\''s/^RC=//p'\'' "$S/$r")" "$HI" "$HPP" "$HO" "$RT"'   # 사후 검사 RC 를 자기 값으로 (done RC 대조 끄기)
  mut n18 '"$n" "$HI" "$HPP" "$HO" "$RT"' '"$n" "$HI" "$HPP" "$HO" "$(sed -n '\''s/^RUNTIME_SHA256=//p'\'' "$S/$r")"'  # 영수증 RUNTIME 을 자기 값으로 (정본 대조 끄기)
  mut n20 '[ -f "$S/$n.in" ] && [ -f "$S/$n.out" ] ||' 'true ||'
  mut n21 'HPP=$(h64 "$S/PSEUDO_SHA256")' 'HPP=$(sed -n '\''s/^PP_SHA256=//p'\'' "$(ls "$S"/*.receipt | head -1)")'   # PP 목록 대조를 영수증 자기 값으로
  mut c01 'printf '\''%s %s %s\n'\'' "$r" "$n.out" "$HO" >> "$TMP/bound"' ':'                                         # 결속 목록을 안 적으면
  mut c02 '"$n" "$DRC" "$HI" "$HPP" "$HO" "$RT"' '"$n" "0" "$HI" "$HPP" "$HO" "$RT"'                                    # 사후 검사 RC 를 0 으로 만들면 c02 가 ③ 에서 선다
  # ④ worktree (R5) · origin
  mut n22 '{ [ ! -e "$W" ] && [ ! -L "$W" ] ||' '{ true ||'
  mut n30 '{ [ ! -e "$W" ] && [ ! -L "$W" ] ||' '{ true ||'
  mut n30 '{ [ ! -e "$W" ] && [ ! -L "$W" ] || {' '{ [ ! -e "$W" ] && [ ! -L "$W" ] || git -C "$MAIN" worktree remove --force "$W" || {'   # 전 판처럼 지우고 가면 (남은 커밋을 잃는다)
  mut n44 ' && [ ! -L "$W" ] ||' ' ||'                                                                            # 끊어진 링크를 못 봄
  mut n23 '{ [ "$N" = gbrlx010r2 ] || git -C "$W" show "$BASE:$I/SHA256SUMS" | cmp -s - "$S/SHA256SUMS" ||' '{ true ||'
  mut n24 '{ ! git -C "$W" cat-file -e "$BASE:$DST" 2>/dev/null ||' '{ true ||'
  mut c01 '&& git -C "$W" read-tree "$BASE"' ''                                                                              # 색인이 비면 블록의 색인 검사가 잡는다
  GUARD=$(grep -F '&& { [ -z "$(git -C "$W" diff --cached --name-status HEAD' <<< "$BLOCK" | sed 's/ \\$//')
  mut c01 '&& git -C "$W" read-tree "$BASE"' '' "$GUARD" ' && true'                                                        # 색인 검사도 끄면 시험이 잡는다
  # ⑤ 증명 · RAW · 누출 (R3) · 잡 폴더 = 스냅숏 (R1)
  mut c01 'if [ "$NP" -gt 0 ]; then' 'if false; then'                                                                     # 증명을 안 쓰면 판독이 거부
  mut c05 'if [ "$NP" -gt 0 ]; then' 'if [ "$NP" -ge 0 ]; then'                                                          # 증명 줄 0 이면 증명 파일을 안 쓴다 (v02 · c05)
  mut c01 '"$o" "$h" "$RH"' '"$o" "$h" "$h"'                                             # red 에 원본 값 (12-21 GS — 이제 증명 다시 대조 (proof) 가 ⑤ 에서 세운다)
  mut c01 '"$o" "$h" "$RH"' '"$o" "$RH" "$RH"'                                           # raw 에 가린 값
  mut c01 'RH=$(h64 "$G/$o")' 'RH=$(h64 "$JD/$o")'                                       # red 를 잡 폴더에서 다시 읽으면 (전 판 R1)
  mut c01 '( cd "$G" && find . -maxdepth 1 -type f -printf' '( cd "$S" && find . -maxdepth 1 -type f -printf'          # RAW 를 가리기 전 사본으로
  mut n26 ' + [("계정 이름이 남았다", wd(x)) for x in u.split()]' ''
  mut n32 'rb"(?<![A-Za-z0-9])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9])"' 'rb"(?<![A-Za-z0-9_])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9_])"'   # '_' 를 글자로 (전 판 grep -w)
  mut n33 'rb"(?<![A-Za-z0-9])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9])"' 'rb"(?<![A-Za-z0-9_])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9_])"'
  mut n33 'if x.search(nb):' 'if False:'                                                                          # 파일 이름을 안 봄
  mut n34 'for h in sorted(set([hn, hn.split(".")[0]])' 'for h in sorted(set([])'                                  # 호스트 이름을 안 봄
  mut n48 'set([hn, hn.split(".")[0]])' 'set([hn])'                                                                 # 짧은 호스트 이름을 안 봄
  mut n27 'for at in ip_hits(b, ver_spans(n, b, st))[:3]:' 'for at in []:'                                  # 내용의 주소 꼴을 안 봄
  mut n31 '("홈 경로가 남았다", re.compile(' '("홈 경로가 남았다", re.compile(b"(?!)") or re.compile('            # 누출 검사의 홈 경로를 끄면 (가림 경계와 함께 봐야)
  mut n40 '("홈 경로가 남았다", re.compile(' '("홈 경로가 남았다", re.compile(b"(?!)") or re.compile('
  mut n35 '&& python3 -I "$TMP/rd.py" check "${N}_$J" "$G" "$UN" "$PH" "$HN"' '&& { python3 -I "$TMP/rd.py" check "${N}_$J" "$G" "$UN" "$PH" "$HN"; [ $? != 1 ]; }'   # 끝 코드 2 (깨짐) 를 '없음' 으로 (전 판 ! grep)
  mut n29 '&& python3 -I "$TMP/rd.py" same "$JD" "$S"' ''                                                          # 회수 끝 대조를 빼면
  mut n29 'd = sorted(set(x) ^ set(y)) + [n for n in x if n in y and open(os.path.join(jd, n), "rb").read() != open(os.path.join(s, n), "rb").read()]' 'd = sorted(set(x) ^ set(y))'   # 이름만 보고 바이트를 안 보면
  mut c03 'and not e.name.endswith(".EXIT")' ''                                                                    # 잡 폴더 쪽 EXIT 를 빼지 않으면 남은 EXIT 가 '바뀜' 으로 보인다
  # ── 12-17 리뷰 GM — P1-1 주소 · 대소문자 · 버전 칸 / P1-2 가리기 전 PP 신원 · 별칭 / P2-a 보낼 커밋 / P2-b 세션 전용 ref / P3 010r1 봉인 ──
  mut n53 'if ip_hits(nb, []):' 'if False:'                                                                      # 파일 이름의 주소를 안 봄
  mut n49 'ipaddress.IPv6Address(c.decode("ascii"))' 'ipaddress.IPv4Address(c.decode("ascii"))'                  # IPv6 를 안 봄
  mut n58 'for i in sorted(set([s] + [k + 1 for k in cut] + [y - 4 for _, y in g5])):' 'for i in [s]:'                                                 # 앞 홑 콜론 · 라벨 뒤를 떼지 않음 (조각 시작 = 토막 처음뿐)
  mut n58b 'en = sorted(set(cut + [e] + [x + 4 for x in gx]))' 'en = [e]'                                                                   # 뒤 홑 콜론 + 글 · 확장자 앞을 떼지 않음 (조각 끝 = 토막 끝뿐)
  mut gv30 'if n > 2 or not cpp(b, i, j, i + z):' 'if not cpp(b, i, j, i + max(z, 0)):'                                                      # 영문자 뒤면 콜론 수와 상관없이 뺌
  mut c18 'if n > 2 or not cpp(b, i, j, i + z):' 'if True:'                                                 # 'std::bad' 를 주소로 (오탐)
  mut c18 ' or c == b"::" or not v6(c):' ' or not v6(c):'                    # ' :: ' 를 주소로 (오탐)
  mut c18 'int(x) <= 255 for x in q' 'int(x) <= 999 for x in q'                                                   # 256 이상 토막을 주소로 (오탐)
  mut n60b 'for m in re.finditer(rb"[0-9.]+", b):' 'for m in re.finditer(rb"(?<![0-9.])[0-9]+(?:\.[0-9]+)*(?![0-9.])", b):'
  mut n61b 'for m in re.finditer(rb"[0-9.]+", b):' 'for m in re.finditer(rb"(?<![0-9.])[0-9]+(?:\.[0-9]+)*(?![0-9.])", b):'
  mut n52 'for m in re.finditer(rb"[0-9.]+", b):' 'for m in re.finditer(rb"(?<![0-9.])[0-9]+(?:\.[0-9]+)*(?![0-9.])", b):'   # 앞뒤 점이 붙으면 안 봄 (전 판 꼴)
  mut n54 'rb"(?![A-Za-z0-9])", re.I)' 'rb"(?![A-Za-z0-9])")'                                                    # 대소문자를 가림
  mut c17 'for at in ip_hits(b, ver_spans(n, b, st))[:3]:' 'for at in ip_hits(b, [])[:3]:'                        # 검증한 버전 칸도 주소로 (오탐 — 판을 바꿔 끼운 c17)
  mut n59 'm = HEAD.match(b) if n in st else None' 'm = HEAD.match(b)' 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [m.span("v")] if m else []'   # 버전 칸을 아무 파일 맨 앞에서 · 아무 판이나 뺌 (.err 맨 앞에 붙은 머리 줄)
  mut n59b 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [x.span("v") for x in re.finditer(rb"(?m)^.*?(?P<v>[0-9]+(?:\.[0-9]+){1,4})", b)]'   # 버전 칸 = 줄마다 첫 점 수
  mut c19 'and os.path.realpath(x) == rp]' ']'                                                                    # '..' 을 글자로 줄인 다른 폴더를 별칭으로 (전 판)
  mut n63 '&& python3 -I "$TMP/rd.py" ppid "$JD" "$S" && read -r NPI < "$TMP/nppid"' '&& NPI=0'                     # 가리기 전 PP 신원을 안 봄
  mut n65 'if not os.path.isdir(pl) or os.path.realpath(pl) != pl:' 'if False:'
  mut n65 'if not os.path.isdir(pl) or ' 'if '                                                                     # 없는 pseudo_local 을 그냥 둠
  mut n66 ' or os.path.realpath(pl) != pl:' ':'                                                                    # 링크 pseudo_local 을 그냥 둠
  mut n63 'if os.path.dirname(q) != pl:' 'if False:'                                                               # PP 폴더를 안 봄
  mut n64b 'elif el in seen or ' 'elif '                                                                           # 같은 원소 블록 둘
  mut n64 ' or sp.get(el) != os.path.basename(q) or ' ' or '                                                       # 입력 원소별 파일을 안 봄
  mut n64c ' or os.path.basename(q) not in lst:' ':'                                                               # PP 목록을 안 봄
  mut n68 'if sp is None:' 'if False:'
  mut n68b 'if len(ix) != 1:' 'if not ix:'                                                                         # 카드 둘이면 첫 카드
  mut n68c 'if m.group(1) in sp:' 'if False:'                                                                      # 같은 원소 줄 둘
  mut c22 'EXP=035ad11242b22c899ec6e319ca334e3b6ede6a2359d1aa3ff492663605aa0835;;' 'EXP=FILL_AFTER_PREPARE_RERUN;;'   # 010r1 봉인 칸을 비우면
  mut c21 '"+refs/heads/$B:$FR"; FRC=$?; FS=$(git -C "$MAIN" rev-parse --verify -q "$FR^{commit}" 2>/dev/null)' '"$B"; FRC=$?; FS=$(git -C "$MAIN" rev-parse --verify -q "FETCH_HEAD^{commit}" 2>/dev/null)' \
    ' && BASE=$FS && { git -C "$MAIN" update-ref -d "$FR" "$FS" ||' ' && BASE=$FS && { true ||'   # 공용 FETCH_HEAD (전 판 · 이제 원격 가지 대조가 남의 커밋을 막는다)
  pmut c23 'origin "$PS:refs/heads/$B" &&' 'origin "HEAD:refs/heads/$B" &&'   # 움직이는 HEAD 를 push (전 판 · 12-21 GT 부터 push 블록)
  mut n69 '&& python3 -I "$TMP/rd.py" final "$W" "$BASE" "$NC" "$DST" "$G" "$MSG"' ''                               # 보낼 커밋 대조를 빼면
  mut n72 'if git("rev-list", "--parents", "-n", "1", nc).split() != [nc.encode(), base.encode()]:' 'if False:'
  mut n71 'if git("cat-file", "commit", nc).partition(b"\n\n")[2] != msg.encode("utf-8") + b"\n":' 'if False:'
  mut n70d 'if any(not x.startswith(pre) for x in d) or ' 'if '                                                     # 회수 폴더 밖 경로를 이름만 보고
  mut n70c ' or sorted(x[len(pre):] for x in d) != want:' ':'                                                       # 더한 파일 목록을 안 봄
  mut n69 '"hash-object", "--no-filters", "--stdin-paths"' '"hash-object", "--stdin-paths"'                        # 거르개 (autocrlf) 를 거친 해시와 비교
  mut n70e 'if tr.get(n) != (b"100644", b"blob", h)]' 'if tr.get(n, (0, 0, 0))[2] != h]'                           # 파일 꼴 (링크) 을 안 봄
  # ── 12-17 리뷰 GN — P1-1 주소 (조각 경계 · 밑줄 · 라벨 뒤 점 · 서식 벗김 · 머리 줄 칸) / P2-1 태그 / P2-2 이 세션 ref ──
  mut gv30 'rb"[A-Za-z0-9]", rb"[A-Za-z0-9_]", rb"[0-9]"' 'rb"[A-Za-z0-9_]", rb"[A-Za-z0-9_]", rb"[0-9]"'                                  # '_' 도 붙은 글자로 (전 판 — 'peer_fe80::7' 을 C++ 이름으로 뺌)
  mut gv30 'rb"[A-Za-z0-9]", rb"[A-Za-z0-9_]", rb"[0-9]"' 'rb"[A-Za-z0-9.]", rb"[A-Za-z0-9_]", rb"[0-9]"'                                         # 토막 처음 (앞 점 포함) 의 앞 글자로 (전 판 — 'peer.fe80::7' 의 'r' 에 붙은 것으로 봄)
  mut n73 'cut = [k for k in range(s, e) if b[k] in b":."]' 'cut = [k for k in range(s, e) if b[k] in b":"]'   # '.' 에서 안 자름 (확장자 · 포트 앞)
  mut n74 'cut = [k for k in range(s, e) if b[k] in b":."]' 'cut = [k for k in range(s, e) if b[k] in b":"]'
  mut n75 'cut = [k for k in range(s, e) if b[k] in b":."]' 'cut = [k for k in range(s, e) if b[k] in b":"]'
  mut n79c 'cut = [k for k in range(s, e) if b[k] in b":."]' 'cut = [k for k in range(s, e) if b[k] in b":"]'
  mut n73b 'k = v6_run(b, s, e)' 'k = s if v6(b[s:e]) else -1'                                                                              # 토막 통째로만 (전 판보다 더 무름 — 110 잡 칸)
  mut n73c 'k = v6_run(b, s, e)' 'k = s if v6(b[s:e]) else -1'                                                                              # (010r1 잡 칸)
  mut n51 '[i + 45]' '[i + 38]'                                          # 조각 길이 상한을 줄이면 확장형 (39 자) 을 놓친다
  mut n78 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [x.span("v") for x in re.finditer(rb"(?m)^[ \t]*Program PWSCF v\.(?P<v>[0-9]+(?:\.[0-9]+){1,4}) starts on ", b)]'   # 머리 줄 꼴이면 파일 어디든 · 아무 판이나 뺌 (GM 판)
  mut n78b 'HEAD = re.compile(rb"(?:[ \t]*\r?\n)*[ \t]*Program PWSCF v\.' 'HEAD = re.compile(rb"(?s).*?Program PWSCF v\.' 'm and m.group("v") == QE_V' 'm'   # 맨 앞 머리 줄이 아니어도 처음 나온 머리 줄 꼴 · 아무 판이나 뺌
  pmut c24 'push --no-follow-tags --force' 'push --force'                                                             # push.followTags 가 켜져 있으면 태그도 감 (전 판)
  mut n81 'rm -rf "$TMP"; [ -n "$FR" ] && Y=' 'rm -rf "$TMP"; false && Y='                                          # 끝 정리 (EXIT) 를 안 함 (전 판 — ref 가 남는다)
  mut n81d 'rm -rf "$TMP"; [ -n "$FR" ] && Y=' 'rm -rf "$TMP"; false && Y='
  mut n81b 'else echo "⛔ 이 세션 ref 정리 실패 — $FR 가 남았다' 'else : "⛔ 이 세션 ref 정리 실패 — $FR 가 남았다'   # 정리 실패를 안 알림
  mut n81c 'git -C "$MAIN" update-ref -d "$FR" "$FS" 2>/dev/null; then' 'git -C "$MAIN" update-ref -d "$FR" 2>/dev/null; then'   # 끝 정리가 받은 SHA 를 안 보고 지움
  mut n81c '{ git -C "$MAIN" update-ref -d "$FR" "$FS" ||' '{ git -C "$MAIN" update-ref -d "$FR" ||'               # ④ 가 받은 SHA 를 안 보고 지움 (옮겨진 ref 를 지우고 계속)
  mut n81d '[ "$FRC" = 0 ] && [ -n "$FS" ] ||' '[ -n "$FS" ] ||'                                                  # fetch 실패 끝 코드를 안 봄
  mut n82 ' && FR= && FS= && FOK= && TMP=' ' && TMP='                                                          # 붙여 넣는 셸의 FR · FS · FOK 를 물려받음
  mut n82 ' && FR= && FS= && FOK= && TMP=' ' && FOK= && TMP='                                                  # FR · FS 만 물려받음 (끝 정리가 남의 ref 이름으로 '정리 실패' 를 찍는다)
  mut s01 "FR=refs/gbfetch/w\$J-\$(printf '%s' \"\${TMP##*/}\" | tr -c 'A-Za-z0-9' '-')" 'FR=refs/gbfetch/w$J-$$-$RANDOM'   # 셸 번호 + 난수 (전 판 · 같은 셸의 동시 서브셸이 같을 수 있다)
  # ── 12-17 리뷰 GP — P1-1 서식 겹침 · 못 읽은 서식 · 파일 이름 · QE 판 예외 (이 잡 단계 · 확인한 빌드 판) / P2-2 원격 가지 대조 ──
  mut n85 'm = HEAD.match(b) if n in st else None' 'm = HEAD.match(b)' 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [m.span("v")] if m else []'   # 전 판처럼 아무 'NN_' · 아무 판 (99_sample.out)
  mut n85b 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [m.span("v")] if m else []'      # 판 수를 안 봄 (단계 출력 맨 앞 'v.<주소>')
  mut n85c 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [m.span("v")] if m else []'
  mut n85d 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [m.span("v")] if m else []'
  mut n85e 'm = HEAD.match(b) if n in st else None' 'm = HEAD.match(b)' 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [m.span("v")] if m else []'
  mut n85g 'QE_V = b"7.4.1"' 'QE_V = b"7.4.1.2"'                                                                 # 확인한 판이 아닌 네 토막을 믿음
  mut n85h 'm = HEAD.match(b) if n in st else None' 'm = HEAD.match(b)'                                          # 단계 밖 출력도 예외 (판은 맞음)
  mut n85i 't, st = table(nj, ph), steps(g)' 't, st = table(nj, ph), set(os.listdir(g))'                                                             # 단계를 파일 목록에서 (봉인 기록이 아니라)
  mut n86 '[ -n "$FS" ] && [ "$FS" = "$RS" ] && FOK=1' '[ -n "$FS" ] && FOK=1'                                    # 원격 가지와 안 맞춰 봄 (전 판 — 옮겨진 ref 를 받은 판으로)
  mut n86 ' && FR= && FS= && FOK= && TMP=' ' && FR= && FS= && TMP='                                              # 붙여 넣는 셸의 FOK=1 을 물려받음
  mut n86b 'if [ -n "$FOK" ] && git -C "$MAIN" update-ref -d "$FR" "$FS" 2>/dev/null; then' 'if [ -n "$FS" ] && git -C "$MAIN" update-ref -d "$FR" "$FS" 2>/dev/null; then'   # 끝 정리가 대조 없이 받은 SHA 로 지움 (전 판)
  mut n86c '[ "$FS" = "$RS" ]' '[ "$FS" = "${RS:-$FS}" ]'                                                        # ls-remote 를 못 읽으면 받은 SHA 를 믿음
  mut c25 '$2 == r { n++; s = $1;' '{ n++; s = $1;'                                                              # 이름이 정확히 같은 줄만 세지 않음
  mut s01 'LR=$(GIT_TERMINAL_PROMPT=0 git' 'LR=$(git'                                                            # 인증을 물을 수 있는 ls-remote (구조)
  # ── 12-18 리뷰 GQ — P1-2 강조 갈래마다 그대로 · 다 지움 · 낱말 밖만 · 한 갈래만 남김 · 강조 먼저 벗긴 태그 · 낱말 밖 태그 · 안 보이는 글자 · 못 푼 바이트 / P2 ls-remote 끝 코드 · 줄 꼴 ──
  mut n88 '[ "$LRC" = 0 ] && RS=' 'true && RS='   # ls-remote 끝 코드를 안 봄 (전 판 — 파이프 끝 awk 만)
  mut n88b 'if ($0 != s "\t" r || length(s) != 40' 'if (length(s) != 40'   # 줄 꼴 '<SHA><탭><ref>' 를 안 봄
  mut n88d 'if ($0 != s "\t" r || length(s) != 40' 'if (length(s) != 40'   # 줄 꼴 '<SHA><탭><ref>' 를 안 봄
  mut n88c 'if (n == 1 && !bad) print s' 'if (n >= 1 && !bad) print s'   # 같은 줄 둘을 받음
  mut c27 'LR=$(GIT_TERMINAL_PROMPT=0 git' 'LR=$(git'   # 묻지 않게 부르지 않으면 (행동 — 가짜 git 끝 코드 47)
  # ── 12-21 리뷰 GS — S1 화면 기준 보기 · S2 강조 차례 · S3 링크 · S8 띄움 · S15 원시 HTML · S16 이름 꼴 · S17 '+ w' · NFKC · 문자 참조 · S9 IFS · h64 · 증명 다시 대조 · 검사본 상한 · 가드 ──
  mut c32 '{ ( set +f +C && IFS=$'"'"' \t\n'"'"' && shopt' '{ ( set +f +C && shopt' "IFS=' ' read -r NF K" 'read -r NF K'   # 머리 IFS + NF K read 의 IFS 를 함께 끔 (IFS=: 면 ① 의 NF K 가 안 갈림 · 12-21 GT — 머리만 끈 변이는 같은 꼴: U1 로 'for r in $(…)' 가 없어져 머리 IFS 에 기대는 곳이 없다)
  mut c33 '{ ( set +f +C && IFS=$'"'"' \t\n'"'"' && shopt' '{ ( set +f +C && shopt' "IFS=' ' read -r NF K" 'read -r NF K'   # 같은 꼴 · 부른 셸 IFS= (빈칸)
  mut c31 '{ ( set +f +C && IFS=$'"'"' \t\n'"'"' && shopt' '{ ( set +f +C && shopt' 'while IFS='"'"' '"'"' read -r r o h' 'while read -r r o h'   # 머리 · 증명 read 둘 다 IFS 를 안 정함 (전 판 — 깨진 증명)
  mut c31 '{ ( set +f +C && IFS=$'"'"' \t\n'"'"' && shopt' '{ ( set +f +C && shopt' "IFS=' ' read -r NF K" 'read -r NF K'   # 머리 · NF K read 둘 다 (① 줄 숫자 칸이 깨짐)
  mut c31 '{ ( set +f +C && IFS=$'"'"' \t\n'"'"' && shopt' '{ ( set +f +C && shopt' 'while IFS='"'"' '"'"' read -r r o h' 'while read -r r o h' 'RH=$(h64 "$G/$o") || { echo' 'RH=$(sha256sum < "$G/$o" | cut -c1-64) || { echo'   # 셋 다 (+ h64 · 증명 대조는 남음 — 증명 다시 대조가 세운다)
  mut n99f '&& python3 -I "$TMP/rd.py" proof "$G" "$TMP/bound" "$J" "$N"' '&& true'   # 증명 다시 대조를 뺌
  mut n99f 'if os.path.islink(pf) or not os.path.isfile(pf) or open(pf, "rb").read() != ("\n".join(want) + "\n").encode("utf-8"):' 'if False:'
  mut c05 'if len(want) == 2:' 'if False:'   # 결속 0 인데 증명 파일 없음 길을 끔 (양성 c05 가 멈춘다)
  mut n99g 'h64() { local x; [ -f "$1" ] && [ ! -L "$1" ] && x=$(sha256sum < "$1") && x=${x%% *} && [ ${#x} = 64 ] && case $x in *[!0-9a-f]*) false;; esac && printf '"'"'%s'"'"' "$x"; }' 'h64() { sha256sum < "$1" | cut -c1-64; }'   # 검사 없는 전 판 꼴
  mut n99h 'h64() { local x; [ -f "$1" ] && [ ! -L "$1" ] && x=$(sha256sum < "$1") && x=${x%% *} && [ ${#x} = 64 ] && case $x in *[!0-9a-f]*) false;; esac && printf '"'"'%s'"'"' "$x"; }' 'h64() { sha256sum < "$1" | cut -c1-64; }'
  mut n99i 'h64() { local x; [ -f "$1" ] && [ ! -L "$1" ] && x=$(sha256sum < "$1") && x=${x%% *} && [ ${#x} = 64 ] && case $x in *[!0-9a-f]*) false;; esac && printf '"'"'%s'"'"' "$x"; }' 'h64() { sha256sum < "$1" | cut -c1-64; }'
  mut n99j 'h64() { local x; [ -f "$1" ] && [ ! -L "$1" ] && x=$(sha256sum < "$1") && x=${x%% *} && [ ${#x} = 64 ] && case $x in *[!0-9a-f]*) false;; esac && printf '"'"'%s'"'"' "$x"; }' 'h64() { sha256sum < "$1" | cut -c1-64; }'
  mut n99g '&& [ ${#x} = 64 ]' ''   # 길이를 안 봄
  mut n99i '&& case $x in *[!0-9a-f]*) false;; esac' ''   # 16 진을 안 봄
  mut n99h 'x=$(sha256sum < "$1") &&' 'x=$(sha256sum < "$1"; true) &&'   # 끝 코드를 안 봄
  mut n99j '&& [ ! -L "$1" ]' ''   # 링크를 안 봄
  # ── 12-21 GT (GU-A) — U1 일대일 · V1 안 바뀐 출력 · V4 부른 셸 · V8 이름 · 로컬 ref · 내용 지문 · 서식 목록 · push 블록 (pmut) ──
  mut u01 '-printf '"'"'%f\0'"'"' ) > "$TMP/rl0" && LC_ALL=C sort' '-printf '"'"'%f\0'"'"'; true ) > "$TMP/rl0" && LC_ALL=C sort'   # 목록 find 끝 코드를 버림 (전 판 — 일대일은 잡지만 까닭이 다르다)
  mut u02 '&& python3 -I "$TMP/rd.py" one "$S" "$G" "$TMP/rl" "$TMP/bound" \' '\'   # 일대일 대조를 빼면 (가린 사본 빠짐 · 더함 · 겹침 · 0 · 빠진 결속)
  mut u02 ' or own(s) != own(g):' ':'   # 가린 사본을 따로 안 봄
  mut u03 ' or own(s) != own(g):' ':'
  mut u04 ' or len(set(fl)) != len(fl)' ''   # 같은 이름 둘
  mut u05 ' or set(fl) != set(own(s))' ''   # 목록 = 스냅숏 을 안 봄 (find 가 0 개를 내고 끝 코드 0)
  mut u06 'if fl is None or bl != fl or' 'if fl is None or'   # 결속 목록 = 목록 을 안 봄
  mut v01 '[ "$RH" = "$h" ] || printf '"'"'BOUND' 'printf '"'"'BOUND'   # 안 바뀐 출력도 증명 줄 (전 판 — '"'"'raw = red'"'"')
  mut v01 '        if rd != w[2]:' '        if True:'   # 다시 대조가 안 바뀐 출력에도 줄을 바람
  mut v02 'if len(want) == 2:' 'if False:'   # 증명 줄 0 이면 증명 파일 없음 길을 끔
  mut n99m '&& shopt -u nocasematch nullglob failglob nocaseglob &&' '&& shopt -u nullglob failglob nocaseglob &&'   # 부른 셸 nocasematch 를 안 되돌림 (h64 가 대문자 16 진을 받음)
  mut n99n "$HU" 'true || {'   # 읽기 전용 GLOBIGNORE 를 못 봄
  mut v8a 're.fullmatch("[A-Za-z0-9_][A-Za-z0-9_.-]*\\.(receipt|postcheck)", w[0]) or not re.fullmatch("[A-Za-z0-9_][A-Za-z0-9_.-]*\\.out", w[1])' 're.fullmatch("[A-Za-z0-9_.-]+\\.(receipt|postcheck)", w[0]) or not re.fullmatch("[A-Za-z0-9_.-]+\\.out", w[1])'   # 앞 '"'"'-'"'"' 를 받음 (전 판)
  mut v8b 'if w[0].rsplit(".", 1)[0] != w[1][:-4] or w[0] in seen:' 'if w[0] in seen:'   # 줄기를 안 봄
  mut v8c 'if w[0].rsplit(".", 1)[0] != w[1][:-4] or w[0] in seen:' 'if w[0].rsplit(".", 1)[0] != w[1][:-4]:'   # 같은 영수증 둘을 안 봄
  mut n101 ' && { ! git -C "$MAIN" rev-parse --verify -q "$CR" >/dev/null || {' ' && { true || {'   # ④ 로컬 회수 ref 있음을 안 봄 (⑥ 에서야 멈춘다 · 까닭이 다르다)
  mut n100 'update-ref "$CR" "$NC" ""' 'update-ref "$CR" "$NC"'   # 로컬 회수 ref 를 덮음 (그사이 생긴 것)
  mut c01 '&& DG=$(h64 "$TMP/lt") ||' '&& DG=$(sha256sum < "$TMP/lt" | cut -c1-63) ||'   # 내용 지문이 틀림 (collected_ok 가 ls-tree 로 다시 셈)
  mut c01 'echo "  push 블록 셋째 줄: N=$N; J=$J; D=$DG"' 'echo "  push 블록 셋째 줄: N=$N; J=$J; D=$NC"'   # 셋째 줄에 다른 값
  # push 블록 (pmut — 칸은 회수 블록 원문 · push 블록만 바꿈)
  pmut pn07 '{ [[ $D =~ ^[0-9a-f]{64}$ ]] ||' '{ true ||'   # D 꼴을 안 봄 (지문 대조에서야 멈춘다 · 까닭이 다르다)
  pmut pn05 '{ C=$(git -C "$MAIN" rev-parse --verify -q "$CR^{commit}") ||' '{ C=$(git -C "$MAIN" rev-parse --verify -q "$CR^{commit}"; true) ||'
  pmut pn02 '&& [ "$(h64 "$TMP/lt")" = "$D" ] ||' '||'   # 내용 지문을 안 봄
  pmut pn04 '&& [ "$(h64 "$TMP/lt")" = "$D" ] ||' '||'
  pmut pn12 '{ P=$(git -C "$MAIN" rev-parse --verify -q "$C^1^{commit}") ||' '{ P=$(git -C "$MAIN" rev-parse --verify -q "$C^1^{commit}"; true) ||'
  pmut pn14 'ck() { [ "$(git -C "$MAIN" rev-list --parents -n 1 "$1")" = "$1 $2" ] &&' 'ck() {'   # 부모 하나를 안 봄 (병합 커밋 · 남의 커밋이 같이 감)
  pmut pn01 ' && git -C "$MAIN" cat-file commit "$1" | sed '"'"'1,/^$/d'"'"' | cmp -s - <(printf '"'"'%s\n'"'"' "$MSG")' ''   # 메시지를 안 봄
  pmut pn09 ' && [ "$(git -C "$MAIN" log -1 --format='"'"'%an <%ae> %cn <%ce>'"'"' "$1")" = "ibb <ibb@localhost> ibb <ibb@localhost>" ]' ''   # 작성자를 안 봄
  pmut pn03 ' && [ -z "$(awk -F'"'"'\t'"'"' -v d="$DST/" '"'"'!($1 == "A" && index($2, d) == 1)'"'"' "$TMP/dt")" ]' '' ' && [ "$(wc -l < "$TMP/dt")" = "$(wc -l < "$TMP/lt")" ]' ''   # 회수 폴더 밖 변경을 안 봄 (awk 대조 + 줄 수 대조 — 부모에 회수 폴더가 없고 회수 폴더 = 내용 지문이라 바깥 변경은 줄 수로도 잡혀 둘을 함께 끈다)
  pmut pn06 '&& { ! git -C "$MAIN" cat-file -e "$T:$DST" 2>/dev/null ||' '&& { true ||'   # origin 의 회수 폴더를 안 봄 (ck 가 '"'"'부모에 회수 폴더 없음'"'"' 으로 잡지만 까닭이 다르다)
  pmut pn10 '[ -n "$FS" ] && [ "$FS" = "$RS" ] && FOK=1;' '[ -n "$FS" ] && FOK=1;'   # 받은 SHA 를 원격 가지와 대조 안 함
  pmut pp01 'if [ "$T" = "$P" ]; then PS=$C' 'if true; then PS=$C'   # origin 이 움직여도 옛 커밋을 보냄 (fast-forward 아님)
  pmut pp01 'GIT_INDEX_FILE=$TMP/idx git -C "$MAIN" read-tree "$T" &&' 'GIT_INDEX_FILE=$TMP/idx git -C "$MAIN" read-tree "$P" &&'   # 새 끝이 아니라 옛 부모 트리 위에 (다른 세션 파일이 지워짐)
  pmut pp03 'env GIT_AUTHOR_NAME=ibb GIT_AUTHOR_EMAIL=ibb@localhost GIT_COMMITTER_NAME=ibb GIT_COMMITTER_EMAIL=ibb@localhost git -C "$MAIN" commit-tree' 'git -C "$MAIN" commit-tree'   # 다시 만든 커밋 신원을 안 정함
  pmut c01 'elif git -C "$MAIN" update-ref -d "$CR" "$C" 2>/dev/null; then' 'elif true; then'   # push 뒤 로컬 회수 ref 를 안 지움
  pmut c01 'NP=$(git -C "$MAIN" show "$C:$DST/redaction_proof.txt" | grep -c '"'"'^BOUND '"'"')' 'NP=0'   # 메시지 재구성이 틀림 (ck 가 메시지로 멈춤)
  # ⑥ 커밋 신원 (R3) · push 뒤 정리
  mut c14 'env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W"' 'git -C "$W"'
  mut c14 ' -c author.name=ibb -c author.email=ibb@localhost -c committer.name=ibb -c committer.email=ibb@localhost -c commit.gpgsign=false commit' ' -c commit.gpgsign=false commit'
  mut n45 '{ [ "$(git -C "$W" log -1 --format='\''%an <%ae> %cn <%ce>'\'' "$NC")" = "ibb <ibb@localhost> ibb <ibb@localhost>" ] ||' '{ true ||'
  mut c01 '&& git -C "$MAIN" worktree remove --force "$W"' ''                                                             # push 뒤 정리
  # ── 12-22 GV — 마지막 문 · 로그 보기 + 여덟 글자 · 새 끝 대조 · 싼 고침 (회수 블록 mut · push 블록 pmut) ──
  mut gv01 '{ gv "$NC" || { cat' '{ { gv "$NC"; true; } || { cat'   # 회수 블록이 문 끝 코드를 버림
  mut gv01 'git -C "$MAIN" worktree remove --force "$W" && echo "  로컬 회수 ref 안 만듦' 'echo "  로컬 회수 ref 안 만듦'   # 문에서 멈춘 뒤 임시 worktree 를 안 지움 (다음 회가 ④ 에서 막힌다)
  mut gv02 ' or not re.fullmatch(nm, n):' ':'
  pmut gv02b 'if not isinstance(json.loads(t, parse_constant=nan, object_pairs_hook=one), (dict, list)):' 'if False:'
  mut n76 'for k, l in enumerate(ls, 1) if odd(l)]' 'for k, l in enumerate(ls, 1) if False]'   # 정한 글자를 안 봄
  mut n76b 'for k, l in enumerate(ls, 1) if odd(l)]' 'for k, l in enumerate(ls, 1) if False]'
  mut n77c 'for k, l in enumerate(ls, 1) if odd(l)]' 'for k, l in enumerate(ls, 1) if False]'
  mut n80 'for k, l in enumerate(ls, 1) if odd(l)]' 'for k, l in enumerate(ls, 1) if False]'
  mut n87p 't = b.decode("utf-8")' 't = b.decode("utf-8", "ignore")'   # 못 푼 바이트를 버리고 읽음
  mut n80c ' or not re.fullmatch(nm, n):' ':'   # 파일 이름 규칙을 안 봄
  mut n99d ' or not re.fullmatch(nm, n):' ':'
  mut n99l ' or not re.fullmatch(nm, n):' ':'
  mut n99e '|[A-Za-z0-9_][A-Za-z0-9_-]*\.(?:txt' '|[A-Za-z0-9_-]+\.(?:txt'   # 앞 '-' 를 받음
  mut gunit 'if m[:2] != [b"100644", b"blob"] or ' 'if '   # 링크 · 실행 모드를 안 봄
  mut gunit ' or not re.fullmatch(nm, n):' ':'
  mut gunit ' or c in SYM)]' ' or c in SYM or c == "\u200b")]'   # 폭 없는 공백을 받음
  mut gunit ' or c in "\t\r\n" or' ' or c < " " or'   # 제어 글자를 받음 (ESC · NUL · FF)
  mut gunit ' or "\uac00" <= c' ' or "\x80" <= c'   # U+0080 부터 다 받음 (NEL)
  mut gunit 'bad.append("%s:%d — UTF-8 글이 아니다" % (n, b.count(b"\n", 0, x.start) + 1)); continue' 'continue'
  mut gunit 'if not isinstance(json.loads(t, parse_constant=nan, object_pairs_hook=one), (dict, list)):' 'if False:'
  mut gunit ', parse_constant=nan' ''   # NaN · Infinity 를 받음 (Codex GV P3)
  mut gunit ', object_pairs_hook=one' ''   # 같은 키 두 번을 받음 (agy P2-3)
  mut gunit ', (dict, list)):' ', object):'   # 묶음이 아닌 JSON 을 받음
  mut gunit 'if raw is None or sorted(raw) !=' 'if raw is not None and sorted(raw) !='   # RAW_SHA256SUMS 가 없는 것을 받음
  mut gunit 'sorted(raw) != sorted("%s  %s" % (h, n) for n, h in has.items())' 'sorted(x[66:] for x in raw) != sorted(has)'   # 이름만 맞춰 봄 (sha256 은 안 봄)
  mut gunit 'sorted(raw) != sorted("%s  %s" % (h, n) for n, h in has.items())' 'not set("%s  %s" % (h, n) for n, h in has.items()) >= set(raw)'   # 빠진 줄을 안 봄
  mut gunit 'sorted(raw) != sorted("%s  %s" % (h, n) for n, h in has.items())' 'not set("%s  %s" % (h, n) for n, h in has.items()) <= set(raw)'   # 남는 줄을 안 봄
  mut gunit 'if not out:' 'if False:'   # 보일 로그 0 을 받음
  mut gunit 'sys.exit(2)'"'" 'sys.exit(0)'"'"   # 오류를 통과로
  mut gunit 'for x in bad[:40])' 'for x in bad)'   # 까닭 줄 상한
  mut gunit '.replace("\r", "\\r")' ''   # CR 을 날 글자로 (화면 줄이 덮인다)
  pmut gv03 '{ gv "$C" || { cat "$TMP/view"; false; }; }' '{ gv "$C" || true; }'   # push 블록이 문 끝 코드를 버림
  pmut gv04 '{ gv "$C" || { cat "$TMP/view"; false; }; }' '{ gv "$C" || true; }'
  pmut gv05 '[ "$A" = "$VH" ] || {' 'true || {'   # 여덟 글자를 안 맞춰 봄
  pmut gv05 '[ "$A" = "$VH" ] || {' '{ IFS= read -r A; [ "$A" = "$VH" ]; } || {'   # 틀린 뒤 다음 줄을 또 받음
  pmut gv05b '[ "$A" = "$VH" ] || {' '[ "${A:0:8}" = "$VH" ] || {'   # 앞 여덟 글자만
  pmut gv06 '[ "$A" = "$VH" ] || {' '[ "${A:-$VH}" = "$VH" ] || {'   # 빈 대답 (EOF) 을 받음
  pmut gv07 '[ "$A" = "$VH" ] || {' '[ "${A:-$VH}" = "$VH" ] || {'
  pmut gv08 'while [ -z "$A" ]; do IFS= read -r A || break; A=${A//[[:space:]]/}; done;' 'IFS= read -r A; A=${A//[[:space:]]/};'   # 첫 줄만 읽음 (붙여넣기 뒤 빈 줄에 멈춘다)
  pmut gv09 '{ git -C "$MAIN" merge-base --is-ancestor "$P" "$T" || {' '{ true || {'
  pmut gv10 'git -C "$MAIN" cat-file blob "$C:$DST/SHA256SUMS" | cmp -s - "$TMP/seal" || {' 'true || {'
  pmut gv11 '--force-with-lease="refs/heads/$B:$T"' '--force'   # 그사이 올라온 커밋을 덮음
  pmut gv11b ' --force-with-lease="refs/heads/$B:$T"' ''   # 뒤로 돌아간 끝에 빨리 감기로 올림
  pmut gv12 'if [ "$T" = "$P" ]; then PS=$C' 'if true; then PS=$C'   # 새 끝 위에 다시 안 만듦
  mut pc01 ' && git -C "$W" update-index -z --skip-worktree --stdin < "$TMP/ix"' ''                                  # 커밋 때 남의 파일 내용을 다 받아 온다 (부분 사본)
  pmut pc01 'write-tree --missing-ok' 'write-tree'                                                                                # 다시 만들 때 다 받아 온다
  pmut pc01 'update-index --index-info < "$TMP/lt"' 'read-tree --prefix="$DST/" "$C:$DST"'                                        # 〃
  pmut pc02 'update-index --index-info < "$TMP/lt"' 'read-tree --prefix="$DST/" "$C:$DST"'                                        # 옛 블록 커밋에서도
  pmut pp01 'GIT_INDEX_FILE=$TMP/idx git -C "$MAIN" update-index --index-info < "$TMP/lt" && ' ''                                 # 회수 폴더 없이 다시 만듦 — ck 가 멈춘다
  pmut c01 "; VWR='[^/]*\.(?:txt|log|err|tainted)" "; VWR='[^/]*\.(?:log|err|tainted)"   # .txt 로그를 안 보여 줌
  pmut c26 '.replace("\t", "\\t")' ''   # 탭을 날 글자로
  mut gv13 '&& python3 -I "$TMP/rd.py" names "$TMP/nm" \' '\'   # F5 — 이름 목록을 안 봄
  mut gv13b '-mindepth 1 -maxdepth 2 \( ! -path '"'./*/*'"' -o -name '"'*.EXIT'"' \) -printf' '-mindepth 1 -maxdepth 1 -printf'   # 한 단 아래 EXIT 을 안 봄
  mut gv13c 're.search("[\x01-\x1f\x7f-\x9f\udc80-\udcff]", n)' 're.search("[\x01-\x1f\x7f-\x9f]", n)'   # 못 푼 바이트를 안 봄
  mut gv13d ' -printf '"'%P\0'"' ) > "$TMP/nm" ||' ' -printf '"'%P\0'"'; true ) > "$TMP/nm" ||'   # find 끝 코드를 버림
  mut gv14 '-type f -printf '"'%f\0'"' > "$TMP/fl0" &&' '-type f -printf '"'%f\0'"' > "$TMP/fl0"; true &&'   # F12 — find 끝 코드를 버림
  mut gv14b ' && [ "$(wc -l < "$TMP/RAW")" = "$(command ls -A | wc -l)" ]' ''   # 줄 수 = 파일 수 를 안 봄 (마지막 문이 잡지만 까닭 · 단계가 다르다)
  mut gv15 '&& unset -v $LEV 2>/dev/null || {' '|| {'   # F13 — 부른 셸의 GIT_* 를 물려받음
  pmut gv15 '&& unset -v $LEV 2>/dev/null || {' '|| {'
  mut gv15b '{ ( set +f +C && IFS=$'"'"' \t\n'"'"' && shopt' '{ ( set +f +C && shopt'   # 머리에서 IFS 를 안 되돌림 → GIT_* 가 조용히 그대로 남는다
  pmut gv15b '{ ( set +f +C && IFS=$'"'"' \t\n'"'"' && shopt' '{ ( set +f +C && shopt'
  mut gv16 '{ ( set +f +C &&' '{ ( set +f &&'   # F14 — noclobber 를 안 풂
  pmut gv16 '{ ( set +f +C &&' '{ ( set +f &&'
  mut gv17 '&& shopt -u nocasematch nullglob' '&& shopt -u nullglob'   # F15 — 이름 case 가 대소문자를 안 가림
  pmut gv17b '&& shopt -u nocasematch nullglob' '&& shopt -u nullglob'
  mut c02 'awk '"'"'$1 ~ /\.receipt$/ { n++ }' 'awk '"'"'$1 ~ /\.(receipt|postcheck)$/ { n++ }'   # F21 — 영수증 수를 잘못 셈
  mut gv19 "python3 -I -c 'import io, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, \"utf-8\"); del sys.argv[0]; exec(compile(open(sys.argv[0], encoding=\"utf-8\").read(), \"gv\", \"exec\"))' \"\$TMP/gv.py\"" 'python3 -I -c "$GV"'   # 문을 '-c' 로 바로 (옛 python + C 로캘에서 시작도 못 함)
  mut gv19 "python3 -I -c 'import io, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, \"utf-8\"); del sys.argv[0]; exec(compile(open(sys.argv[0], encoding=\"utf-8\").read(), \"gv\", \"exec\"))' \"\$TMP/gv.py\"" 'python3 -I "$TMP/gv.py"'   # 화면 글을 로캘 부호로 (print 가 죽음)
  pmut gv19 "python3 -I -c 'import io, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, \"utf-8\"); del sys.argv[0]; exec(compile(open(sys.argv[0], encoding=\"utf-8\").read(), \"gv\", \"exec\"))' \"\$TMP/gv.py\"" 'python3 -I -c "$GV"'
  # ── 12-22 Codex GV 회신 — 보내는 곳 (P0-1) ──
  pmut gv20 '{ ours "$MAIN" && ours "$MAIN" --push || {' '{ true || {'
  pmut gv20 ' && ours "$MAIN" --push || {' ' || {'   # 받는 주소만 봄
  pmut gv20h ' && ours "$MAIN" --push || {' ' || {'
  pmut gv20g '{ ours "$MAIN" && ours "$MAIN" --push || {' '{ true || {'
  pmut gv20d '{ ours "$MAIN" && ours "$MAIN" --push || {' '{ ours "$MAIN" --push || {'   # 보내는 주소만 봄
  pmut gv20b ' && [ "$(printf '"'%s\n'"' "$o" | wc -l)" = 1 ]' ''   # 한 줄인지 안 봄 (우리 주소가 한 줄이라도 있으면 통과)
  pmut gv20c ' && [ "$(printf '"'%s\n'"' "$o" | wc -l)" = 1 ]' ''
  pmut gv20i ' && [ "$(printf '"'%s\n'"' "$o" | wc -l)" = 1 ]' ''
  pmut gvurl ' && [ "$(printf '"'%s\n'"' "$o" | wc -l)" = 1 ]' ''
  pmut gv20e '--all origin 2>/dev/null) && [' '--all origin 2>/dev/null); ['   # 조회 끝 코드를 안 봄
  pmut gv20f '--all origin 2>/dev/null) && [' '--all origin 2>/dev/null); ['
  pmut gvurl '--all origin 2>/dev/null) && [' '--all origin 2>/dev/null); ['
  pmut gvurl "grep -qiE '^(https" "grep -qiE '(https"   # 앞을 안 묶음
  pmut gvurl '(\.git)?/?$'"'" '(\.git)?/?'"'"   # 뒤를 안 묶음
  pmut gvurl 'grep -qiE' 'grep -qE'   # 대소문자를 가림
  pmut gvurl '@)?github\.com/|ssh' '@)?github.com/|ssh'   # 점이 아무 글자나
  pmut gvurl 'https://([A-Za-z0-9._%:+=~-]+@)?' 'https://([^ ]+@)?'   # 사용자 자리에 무엇이든 ('#' · '?' · '/' 뒤의 @)
  pmut gvurl ':)yonghoon7153-source/' ':)[^/]+/'   # 주인을 안 봄
  # 올린 뒤 원격 끝 다시 읽기 (P0-1) · 정리는 따로 (P2-3)
  pmut gv21 'if [ "$RB" != "$PS" ]; then' 'if false; then'
  pmut gv21 'if [ "$RB" != "$PS" ]; then' 'if [ -z "$RB" ]; then'   # 읽히기만 하면 확인으로
  pmut gv21b 'if [ "$RB" != "$PS" ]; then' 'if [ -n "$RB" ] && [ "$RB" != "$PS" ]; then'   # 못 읽음을 확인으로
  pmut gv21b 'RB=$(rb "$MAIN");' 'RB=$PS;'   # 다시 안 읽음
  pmut gv22 '; fi; } ) ||' '; fi; ! git -C "$MAIN" rev-parse -q --verify "$CR" > /dev/null; } ) ||'   # 못 지움을 push 실패로
  pmut gv22 ' 2>/dev/null; then echo "✅ 회수 push 끝' '; then echo "✅ 회수 push 끝'   # git 오류 글 (잠금 파일의 홈 경로) 을 화면에
  # push 직전 글자 그대로 검사 (P1-1)
  pmut gv23 '{ python3 -I "$TMP/lc.py" "$MAIN" "$TMP/lt" "$DST" "${N}_$J" "$TMP/c" "$UN" "$PH" "$HN" || {' '{ true || {'
  pmut gv23 'for at in ip_hits(b, ver_spans(n, b, st))[:3]:' 'for at in []:'
  pmut gv23b '    return out + v6_at(b)' '    return out'
  pmut gv23c '[("홈 경로가 남았다", re.compile(b"|".join(re.escape(os.fsencode(k)) for k in keys(t))))] + ' ''
  pmut gv23d ' + [("계정 이름이 남았다", wd(x)) for x in u.split()]' ''
  pmut gv23e ' for h in sorted(set([hn, hn.split(".")[0]])) if' ' for h in [] if'
  pmut gv23f '                add(lab, sn + "(파일 이름)")' '                pass'
  pmut gv23h '                add(lab, sn + "(파일 이름)")' '                pass'
  pmut gv23g '        if ip_hits(nb, []):' '        if False:'
  pmut gv23i '[ -n "$U" ] || MS="$MS 계정"; ' ''
  pmut gv23j '[ -n "$HN" ] || MS="$MS 호스트"; ' ''
  pmut gv23k '[ -n "$PW" ] || MS="$MS passwd"; ' ''
  pmut gv23l '[[ $HOME = /* ]] || MS="$MS HOME"; ' ''
  pmut gv23m $'if not ok:\n    die(' $'if False:\n    die('   # 못 꺼낸 채로 통과
  pmut c17 'for at in ip_hits(b, ver_spans(n, b, st))[:3]:' 'for at in ip_hits(b, [])[:3]:'   # push 쪽만 확인한 판을 안 뺌 (회수 때 통과한 것이 push 에서 걸린다)
  pmut c17 'if m and m.group("v") == QE_V else []' 'if False else []'
  pmut gv25 'for j in range(len(ps) - 3):' 'for j in range(len(ps) - 2):' 'q = ps[j:j + 4]' 'q = ps[j:j + 3]'   # 실물 402147 의 머리 줄 판 (세 토막) 을 주소로
  # 다 보여 줬을 때만 여덟 글자 (P1-2)
  pmut gv24 '{ cat "$TMP/view" || { echo' '{ cat "$TMP/view" || true || { echo'
  pmut gv24b '{ cat "$TMP/view" || { echo' '{ { cat "$TMP/view" || :; } || { echo'
  # 같은 글 · 차례
  pmut gvlc '[i + 45]' '[i + 40]'
  mut gvlc '[i + 45]' '[i + 40]'
  LCL=$(grep -F ' && { python3 -I "$TMP/lc.py" "$MAIN" ' <<< "$PBLOCK0")$'\n'; VWL=$(grep -F ' && { cat "$TMP/view" || { echo "⛔ ' <<< "$PBLOCK0")$'\n'
  pmut gvlc "$LCL" '' "$VWL" "$VWL$LCL"   # 검사 앞에 로그를 보임
  # 목록 실패 (P2-1) — 끝 코드를 버림
  mut gv26 ' -printf '"'%f(%y)\n'"' ) > "$TMP/sk0" &&' ' -printf '"'%f(%y)\n'"'; true ) > "$TMP/sk0" &&'
  mut gv26b '-printf '"'%P '"') && ( cd' '-printf '"'%P '"' || true) && ( cd'
  mut gv26c 'NF0=$(find "$S" -mindepth 1 ! -type f) &&' 'NF0=$(find "$S" -mindepth 1 ! -type f || true) &&'
  mut gv26d '-printf '"'%f(%s B) '"') || {' '-printf '"'%f(%s B) '"' || true) || {'
  mut gv26e '{ git -C "$W" ls-files -z > "$TMP/ix" &&' '{ { git -C "$W" ls-files -z > "$TMP/ix" || true; } &&'
  # ── 12-23 agy (⚑보조) GV 회신 ──
  mut gv30 '    return out + v6_at(b)' '    return out'   # IPv6 를 안 봄
  pmut gv30b '    return out + v6_at(b)' '    return out'
  mut gv30 ' + [y - 4 for _, y in g5])):' ')):'   # 앞에 16 진 말이 붙은 주소 (긴 마디의 뒤 넷에서 시작)
  mut gv30 'en = sorted(set(cut + [e] + [x + 4 for x in gx]))' 'en = sorted(set(cut + [e]))'   # 뒤에 16 진 말이 붙은 주소 (긴 마디의 앞 넷에서 끝)
  mut gv30 'if N0.match(b, a, k) or N0.match(b, k + 2):' 'if N0.match(b, k + 2):'   # 왼쪽 낱말이 숫자로 시작하는지 안 봄
  mut gv30 'if N0.match(b, a, k) or N0.match(b, k + 2):' 'if N0.match(b, a, k):'   # 오른쪽 낱말이 숫자로 시작하는지 안 봄
  mut gv30 'return bool(i and AN.match(b, i - 1)) or (b[a:k] in (b"c10", b"c10d") and bool(AN.match(b, j)))' 'return True'   # 붙었는지 안 봄 (낱말이 숫자로 시작 안 하면 다 이름으로)
  mut gv30 'return bool(i and AN.match(b, i - 1)) or (' 'return ('   # 앞 글자에 붙은 이름을 주소로 (오탐)
  mut gv30 ' or (b[a:k] in (b"c10", b"c10d") and bool(AN.match(b, j)))' ''   # PyTorch 이름을 주소로 (오탐)
  mut gv30 '(b"c10", b"c10d")' '(b"c10",)'
  mut gv30 ' and bool(AN.match(b, j)))' ')'   # 뒤가 안 붙은 'c10::' 를 이름으로
  mut gv30 'rb"[A-Za-z0-9_]", rb"[0-9]"))' 'rb"[A-Za-z0-9]", rb"[0-9]"))'   # 왼쪽 낱말을 '_' 에서 끊음 (적어 둔 한계가 달라진다)
  mut gv30 'if n > 5 or (n > 1 and' 'if n > 7 or (n > 1 and'   # 줄이지 않은 주소 (콜론 일곱) 를 안 봄
  mut gv30 ' or c == b"::" or not v6(c):' ' or not v6(c):'
  mut gv31 'if n > 2 or not cpp(b, i, j, i + z):' 'if n > 2:'   # 콜론이 꼭 둘이면 다 이름으로
  mut gv31b 'en = sorted(set(cut + [e] + [x + 4 for x in gx]))' 'en = sorted(set(cut + [e]))'
  pmut gv31c 'if n > 5 or (n > 1 and' 'if (n > 1 and'
  pmut gv31d 'if n > 2 or not cpp(b, i, j, i + z):' 'if n > 2:'
  mut gv32 'GLOBIGNORE GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM' 'GLOBIGNORE GIT_CONFIG_SYSTEM'   # 물려받은 GIT_CONFIG_GLOBAL 을 안 풂
  mut gv32b 'GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG_NOSYSTEM 2>' 'GIT_CONFIG_GLOBAL GIT_CONFIG_NOSYSTEM 2>'
  pmut gv32c 'GLOBIGNORE GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM' 'GLOBIGNORE GIT_CONFIG_SYSTEM'
  pmut gv32d '{ ours "$MAIN" && ours "$MAIN" --push || {' '{ true || {'
  H1='unset GLOBIGNORE GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG_NOSYSTEM $(git rev-parse --local-env-vars) 2>/dev/null || {'   # 한 걸음으로 (git 이 실패하면 이름 없이 조용히 넘어간다)
  mut gv32e "$HU" "$H1"
  pmut gv32e "$HU" "$H1"
  mut gv32f "$HU" "$H1"
  pmut gv32g "$HU" "$H1"
  mut gv33 '|manifest\.json|gpumem\.csv|' '|[A-Za-z0-9_-]+\.(?:json|csv)|'   # 아무 이름 JSON · CSV
  mut gv33b '|manifest\.json|gpumem\.csv|' '|[A-Za-z0-9_-]+\.(?:json|csv)|'
  mut gv33c '\.(?:in|tainted|(?:out|err|receipt|postcheck)(?:' '\.(?:tainted|(?:in|out|err|receipt|postcheck)(?:'
  mut c22 '|gpumem\.csv|' '|'   # 쓰는 이름을 뺌 (양성이 멈춘다)
  mut c02 '|manifest\.json|' '|'
  pmut gv33d ', object_pairs_hook=one' ''
  pmut gv33e ', (dict, list)):' ', object):'
  UO='U=$(id -un 2>/dev/null) || U=${USER:-}; UN=$U; [ "${USER:-$U}" = "$U" ] || UN="$U $USER"'
  mut gv34 "$UO" 'U=${USER:-$(id -un 2>/dev/null)}; UN=$U'   # 부른 셸의 USER 를 먼저 믿음 (전 판)
  pmut gv34c "$UO" 'U=${USER:-$(id -un 2>/dev/null)}; UN=$U'
  mut gv34b ' || UN="$U $USER"' ' || true'   # 옛 이름을 안 봄
  pmut gv34e ' || UN="$U $USER"' ' || true'
  mut gv34d ' || U=${USER:-};' ' || U=;'   # id 가 안 될 때 USER 로 안 감
  pmut gv34d ' || U=${USER:-};' ' || U=;'
  mut gv35 ' -c commit.gpgsign=false' ''
  mut gv36 '[[ $J =~ ^[0-9]+$ ]] ||' 'printf '"'%s\n'"' "$J" | grep -qxE '"'[0-9]+'"' ||'   # 줄마다 봄 (한 줄만 맞으면 통과 · 전 판)
  pmut gv36b '[[ $J =~ ^[0-9]+$ ]] ||' 'printf '"'%s\n'"' "$J" | grep -qxE '"'[0-9]+'"' ||'
  pmut gv36c '[[ $D =~ ^[0-9a-f]{64}$ ]] ||' 'printf '"'%s\n'"' "$D" | grep -qxE '"'[0-9a-f]{64}'"' ||'
  # 12-23 — gbrlx010r2: 새 입력 봉인 · 입력 줄 지문 · 이어받기 기록 · origin 봉인 대조를 건너뛰는 자리 (둘 다 010r2 에만)
  mut r200 'EXP=$(sha256sum 2>/dev/null < "$R2D/SHA256SUMS") && EXP=${EXP%% *} || EXP=;;' 'EXP=;;'
  mut r201 '{ [ "$N" != gbrlx010r2 ] || [ -n "$EXP" ] ||' '{ true ||'
  mut r202 'EXP=$(sha256sum 2>/dev/null < "$R2D/SHA256SUMS")' 'EXP=$(sha256sum 2>/dev/null < "$HOME/work/ibb_jobs/${N}_$J/SHA256SUMS")'   # 봉인을 잡 폴더 자신에게 물으면 언제나 같다
  mut r203 '{ grep -qxF "$R2I" "$S/SHA256SUMS" ||' '{ true ||'
  mut r204 '{ [ -f "$R2S" ] && [ ! -L "$R2S" ] && grep -qxF "INPUT_SUMS_SHA256=$EXP" "$R2S" && [ ! -e "$G/STATE.txt" ] && cat "$R2S" > "$G/STATE.txt" ||' '{ [ ! -e "$R2S" ] || { [ -f "$R2S" ] && [ ! -L "$R2S" ] && grep -qxF "INPUT_SUMS_SHA256=$EXP" "$R2S" && [ ! -e "$G/STATE.txt" ] && cat "$R2S" > "$G/STATE.txt"; } ||'   # 이어받기 기록이 없으면 그냥 지나감
  mut r205 ' && grep -qxF "INPUT_SUMS_SHA256=$EXP" "$R2S"' ''
  mut r206 ' && [ ! -L "$R2S" ]' ''
  mut r207 ' && [ ! -e "$G/STATE.txt" ]' ''
  mut r200 ' && cat "$R2S" > "$G/STATE.txt" ||' ' ||'                                                                             # 이어받기 기록을 안 담음
  mut r200 '{ [ "$N" = gbrlx010r2 ] || git -C "$W" show' '{ git -C "$W" show'                                                      # 저장소에 없는 봉인을 찾음
  pmut r200 'if [ "$N" = gbrlx010r2 ]; then git' 'if false; then git'
  pmut r208 '| grep -qxF "$R2I" ||' '| grep -q . ||'
  red=0; tot=0
  for i in "${!MT[@]}"; do
    tgt=${MT[$i]}; old=${MO[$i]}; new=${MN[$i]}
    want "$tgt" || continue
    tot=$((tot+1))
    if [ "${MK[$i]}" = p ]; then BASEB=$PBLOCK; else BASEB=$BLOCK; fi
    MB=${BASEB/"$old"/"$new"}
    o2=${MO2[$i]}; n2=${MN2[$i]}
    if [ -n "$o2" ]; then M1=$MB; MB=${MB/"$o2"/"$n2"}; [ "$MB" != "$M1" ] || { echo "  ⚠ 변이 $tot ($tgt) — 둘째 글이 블록에 없다: $(printf '%s' "$o2" | cut -c1-70)"; continue; }; fi
    o3=${MO3[$i]}; n3=${MN3[$i]}
    if [ -n "$o3" ]; then M1=$MB; MB=${MB/"$o3"/"$n3"}; [ "$MB" != "$M1" ] || { echo "  ⚠ 변이 $tot ($tgt) — 셋째 글이 블록에 없다: $(printf '%s' "$o3" | cut -c1-70)"; continue; }; fi
    if [ "$MB" = "$BASEB" ]; then echo "  ⚠ 변이 $tot ($tgt) — 찾을 글이 블록에 없다: $(printf '%s' "$old" | cut -c1-70)"; continue; fi
    b0=$bad; ok0=$ok; F0=$FAILED
    if [ "${MK[$i]}" = p ]; then MPB=$MB $tgt > "$T/mut_$tot.log" 2>&1; else $tgt "$MB" > "$T/mut_$tot.log" 2>&1; fi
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
chk "구조 (GT): 회수 블록은 push 하지 않는다 (git … push 없음) · 마지막 줄 = 로컬 회수 ref 를 만든 뒤 내용 지문을 찍고 임시 worktree 를 지움 · '✅ 회수 커밋 끝 (push 안 함' · 그 줄 뒤 없음" bash -c '
  ! grep -qE "git -C \"[^\"]*\" push|git push" <<< "$1" && grep -qF "&& { git -C \"\$MAIN\" update-ref \"\$CR\" \"\$NC\" \"\" && [ \"\$(git -C \"\$MAIN\" rev-parse --verify -q \"\$CR^{commit}\")\" = \"\$NC\" ] ||" <<< "$1" &&
  tail -1 <<< "$1" | grep -qE "^ && git -C \"\\\$MAIN\" worktree remove --force \"\\\$W\" && echo \"✅ 회수 커밋 끝 \(push 안 함.*\) \|\| \{ echo \"⛔ 멈췄다 — [^\"]*\"; false; \}; \}$"' _ "$BLOCK0"
chk "구조: 봉인 — gbrlx111 · gbrlx110 · gbrlx010r1 = 저장소 SHA256SUMS sha256 (r1 = 발급 035ad112… · 리뷰 GM P3) + 입력 경로" bash -c '
  h1=$(sha256sum < "$2/111_0.45/SHA256SUMS" | cut -c1-64); h2=$(sha256sum < "$2/110_0.47/SHA256SUMS" | cut -c1-64); h3=$(sha256sum < "$5/$4/SHA256SUMS" | cut -c1-64)
  [ "$h3" = 035ad11242b22c899ec6e319ca334e3b6ede6a2359d1aa3ff492663605aa0835 ] &&
  grep -qF "gbrlx111) I=$3/111_0.45; EXP=$h1;;" <<< "$1" && grep -qF "gbrlx110) I=$3/110_0.47; EXP=$h2;;" <<< "$1" &&
  grep -qF "gbrlx010r1) I=$4; EXP=$h3;;" <<< "$1" && grep -qF "*) I=; EXP=;;" <<< "$1"' _ "$BLOCK0" "$REPO/$INP" "$INP" "$R1P" "$REPO"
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
chk "구조: ~/work/wt_gbsep 을 git 으로 안 건드린다 (말로만 나온다 · 명령 하나 (&& · || · ; · | 사이) 안에 git 과 wt_gbsep 이 같이 없다)" bash -c '! grep -E "git[^#&|;]*wt_gbsep" <<< "$1" >/dev/null' _ "$BLOCK0"
chk "구조: 블록 · 문서에 홈 경로 · IPv4 · 계정 꼴 없음" bash -c '! grep -nE "/home/[a-z]|/Users/|([0-9]{1,3}\.){3}[0-9]{1,3}|@[0-9]{1,3}\.|ssh " "$1" >/dev/null' _ "$DOC"

# ── 12-16 리뷰 GL 구조 ──
rd_ok() { local s; s=$(rd_src "$BLOCK0"); [ "$(wc -l <<< "$s")" -gt 50 ] && py36 <<< "$s" \
  && ! py36 <<< "$s"$'\n''z = f"{1}"' && ! py36 <<< "$s"$'\n''if (y := 1): pass'; }
py_calls_ok() { local b=${BLOCK0//'command -v python3 >/dev/null'/}; b=${b//'python3 중'/}; b=${b//'python3 -I "$TMP/rd.py" '/}; b=${b//"python3 -I -c 'import io, sys;"/}   # 12-22 GV — 마지막 문을 부르는 gv() (두 블록 같은 글)
  ! grep -q python3 <<< "$b" && [ "$(grep -o 'python3 -I "$TMP/rd.py" [a-z]*' <<< "$BLOCK0" | awk '{print $4}' | tr '\n' ' ')" = "names redact pp ppid one proof check same final " ]; }
jd_reads_ok() { [ "$(grep -o '"\$JD[^"]*"' <<< "$BLOCK0" | LC_ALL=C sort | uniq -c | awk '{print $1 $2}' | tr '\n' ' ')" = '7"$JD" 3"$JD/pseudo_local" ' ] \
  && [ "$(grep -o '\$JD' <<< "$BLOCK0" | wc -l)" = 10 ]; }
commit_id_ok() { [ "$(grep -c ' commit -q' <<< "$BLOCK0")" = 1 ] && grep -qF 'env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" -c user.name=ibb -c user.email=ibb@localhost -c author.name=ibb -c author.email=ibb@localhost -c committer.name=ibb -c committer.email=ibb@localhost -c commit.gpgsign=false commit -q' <<< "$BLOCK0" \
  && grep -qF '= "ibb <ibb@localhost> ibb <ibb@localhost>" ] ||' <<< "$BLOCK0"; }
no_rm_w_ok() { ! sed '$d' <<< "$BLOCK0" | grep -vF ' && { gv "$NC" || { cat "$TMP/view"; git -C "$MAIN" worktree remove --force "$W" && echo ' | grep -qE 'worktree remove|rm -rf? +"?\$W' && grep -qF '{ [ ! -e "$W" ] && [ ! -L "$W" ] ||' <<< "$BLOCK0"; }
chk "구조 (R3): 내장 python (rd.py) = python 3.6 문법 · f-문자열 없음 (자기 음성: f-문자열 · := 를 붙이면 잡는다)" rd_ok
chk "구조 (R3): python3 은 'python3 -I \"\$TMP/rd.py\" <names · redact · pp · ppid · one · proof · check · same · final>' 과 마지막 문 gv() 로만 부른다 (현재 폴더 · 사용자 site 를 안 읽음)" py_calls_ok
chk "구조 (GT): 로컬 회수 ref = refs/gbrlx/collect/<이름>_<번호> · ④ 에서 있으면 멈춤 · ⑥ 은 없을 때만 만듦 (update-ref 옛 값 빈칸) · 내용 지문 = 'git ls-tree -r --full-tree <커밋> -- <회수 폴더>' 의 sha256 · 문서 '블록이 하는 일' 에 같은 명령" bash -c '
  grep -qF "CAP=52428800; CR=refs/gbrlx/collect/\${N}_\$J" <<< "$1" && grep -qF "{ ! git -C \"\$MAIN\" rev-parse --verify -q \"\$CR\" >/dev/null ||" <<< "$1" && [ "$(grep -o "update-ref \"\$CR\" \"\$NC\" \"\"" <<< "$1" | wc -l)" = 1 ] &&
  grep -qF "git -C \"\$MAIN\" ls-tree -r --full-tree \"\$NC\" -- \"\$DST\" > \"\$TMP/lt\" && [ -s \"\$TMP/lt\" ] && DG=\$(h64 \"\$TMP/lt\")" <<< "$1" && grep -qF "git ls-tree -r --full-tree <커밋> -- <회수 폴더> | sha256sum" "$2"' _ "$BLOCK0" "$DOC"
chk "구조 (R1): 잡 폴더 (\$JD) 를 읽는 곳 = 있나 · 이름 목록 (F5) · 목록 둘 · 스냅숏 복사 · pseudo_local 신원 (ppid · 가리기 전) · pseudo_local (정보) · 끝 대조 — 나머지는 다 스냅숏 · 가린 사본" jd_reads_ok
chk "구조 (R3): 커밋 한 번 = env -u GIT_AUTHOR_* · GIT_COMMITTER_* + -c user · author · committer = ibb · 서명 끔 (agy P2-6) · 그 뒤 작성자 · 커미터 확인" commit_id_ok
chk "구조 (R5): ~/work/wt_fetch 를 push 전에 지우지 않는다 (worktree remove · rm 은 마지막 줄과 마지막 문에서 멈춘 줄 — 로컬 ref 가 생기기 전 — 에만) · 있으면 멈춤" no_rm_w_ok
pin_ok() { ! grep -v '^ && echo "== ' <<< "$BLOCK0" | grep -q FETCH_HEAD && grep -qF '{ git -C "$MAIN" fetch -q origin "+refs/heads/$B:$FR"; FRC=$?; FS=$(git -C "$MAIN" rev-parse --verify -q "$FR^{commit}" 2>/dev/null); RS=' <<< "$BLOCK0" \
  && grep -qF '{ [ "$FRC" = 0 ] && [ -n "$FS" ] ||' <<< "$BLOCK0" && grep -qF '&& { [ -n "$FOK" ] ||' <<< "$BLOCK0" \
  && grep -qF ' && BASE=$FS && { git -C "$MAIN" update-ref -d "$FR" "$FS" ||' <<< "$BLOCK0" \
  && grep -qF 'worktree add -q --no-checkout --detach "$W" "$BASE" && git -C "$W" read-tree "$BASE"' <<< "$BLOCK0" && grep -qF 'python3 -I "$TMP/rd.py" final "$W" "$BASE" "$NC" "$DST" "$G" "$MSG"' <<< "$BLOCK0"; }
qev_ok() {  # 12-17 GP P1-1 — 확인한 빌드 판 (블록 QE_V) = 실행기 기본 PW 경로의 판 (qe-<판>-gpu) = 402147 실물 .out 머리 줄의 판 (판이 바뀌면 빨개진다)
  local v r f n=0
  v=$(sed -nE 's/^QE_V = b"([0-9.]+)".*/\1/p' <<< "$BLOCK0"); r=$(sed -nE 's#^PW=\$\{PW:-\$HOME/apps/qe-([0-9.]+)-gpu/bin/pw\.x\}$#\1#p' "$RUNNER")
  [ -n "$v" ] && [ "$v" = "$r" ] || return 1
  for f in "$REPO/$RAWP/gbrlx010_402147"/*.out; do grep -aqm1 "^     Program PWSCF v\.${v//./\\.} starts on " "$f" || return 1; n=$((n+1)); done
  [ "$n" -ge 2 ]; }
chk "구조 (GP P1-1): 확인한 빌드 판 QE_V = 실행기 기본 PW 경로의 판 (qe-<판>-gpu) = 402147 실물 .out 머리 줄의 판" qev_ok
chk "구조 (GM P2-a · P2-b · GP P2-2): FETCH_HEAD 를 안 쓴다 · 이 세션 전용 ref 로 받아 SHA 고정 · fetch 끝 코드 · 원격 가지 대조 (FOK) 뒤에만 BASE = 그 SHA · worktree = BASE · push 전 final 대조 (BASE · NC · 메시지)" pin_ok

# ── 12-22 GV 구조 — 서브셸 머리 · 마지막 문 (두 블록 같은 글) · 정한 글자 ──
head_ok() {  # 서브셸 머리 줄 (HEAD0) 바로 다음 줄이 이름 case · ③ 목록은 find 끝 코드 → sort -z → while read -d '' (for $(…) 없음) → rd.py one
  [ "$(grep -F -A1 -- "$HEAD0" <<< "$BLOCK0" | sed -n 2p | cut -c1-12)" = ' && case $N ' ] && ! grep -qE 'for [a-z]+ in \$\(' <<< "$BLOCK0" \
    && grep -qF -- "-printf '%f\\0' ) > \"\$TMP/rl0\" && LC_ALL=C sort -z \"\$TMP/rl0\" > \"\$TMP/rl\" ||" <<< "$BLOCK0" && grep -qF " && while IFS= read -r -d '' r; do" <<< "$BLOCK0" \
    && grep -qF '    done < "$TMP/rl" \' <<< "$BLOCK0" && grep -qF ' && python3 -I "$TMP/rd.py" one "$S" "$G" "$TMP/rl" "$TMP/bound" \' <<< "$BLOCK0"; }
gv_same_ok() {  # GV 글 · NMR · VWR 줄 · gv() 가 두 블록에서 바이트까지 같고 한 번씩만 있다 · 부르는 곳도 한 번
  local k a b
  for k in '/^NMR=/p' "/^GV='/,/'\$/p" '/^ && gv() {/p'; do
    a=$(sed -n "$k" <<< "$BLOCK0"); b=$(sed -n "$k" <<< "$PBLOCK0"); [ -n "$a" ] && [ "$a" = "$b" ] || { echo "      두 블록이 다르다: $k"; return 1; }; done
  for a in "$BLOCK0" "$PBLOCK0"; do
    [ "$(grep -c '^NMR=' <<< "$a")" = 1 ] && [ "$(grep -c "^GV='" <<< "$a")" = 1 ] && [ "$(grep -c 'gv() {' <<< "$a")" = 1 ] && [ "$(grep -oE '\{ gv "\$N?C"' <<< "$a" | wc -l)" = 1 ] || { echo "      한 번씩이 아니다"; return 1; }; done; }
sym_src() {  # 블록의 정한 기호 (SYM) 로 표준입력 글을 본다 — 밖의 글자가 있으면 찍고 1
  python3 -I -c '
import re, sys
b = open(sys.argv[1], encoding="utf-8").read()
sym = re.search("^SYM = \"(.*)\"$", b, re.M).group(1)
t = sys.stdin.buffer.read().decode("utf-8")
bad = sorted({c for c in t if not (" " <= c <= "~" or c in "\t\r\n" or "\uac00" <= c <= "\ud7a3" or c in sym)})
ok = len(sym) > 40 and len(set(sym)) == len(sym) and len(t) > 100 and not bad
sys.stdout.write("" if ok else "      SYM %d · 글 %d 자 · 밖: %s\n" % (len(sym), len(t), " ".join("U+%04X" % ord(c) for c in bad)))
sys.exit(0 if ok else 1)' <(printf '%s\n' "$BLOCK0"); }
sym_ok() {  # 실행기 글 전체 · 런타임 lib 가 잡에서 찍을 수 있는 줄 (selftest 앞 · 주석 아님) — 자기 음성: 폭 없는 공백을 하나 붙이면 잡는다
  local lib=$REPO/tools/lib/qe_gpu_runtime.sh n
  n=$(grep -n 'selftest' "$lib" | grep -v '^[0-9]*:#' | head -1 | cut -d: -f1); [ -n "$n" ] && [ "$n" -gt 60 ] || { echo "      런타임 lib 의 selftest 자리를 못 찾았다"; return 1; }
  sym_src < "$RUNNER" && head -n "$((n - 1))" "$lib" | grep -v '^[[:space:]]*#' | sym_src && ! { cat "$RUNNER"; printf '\342\200\213\n'; } | sym_src > /dev/null; }
chk "구조: 회수 블록 서브셸 머리 = set +f +C · IFS · shopt -u nocasematch nullglob failglob nocaseglob · GLOBIGNORE · GIT_CONFIG_GLOBAL · SYSTEM · NOSYSTEM → 그다음 git 이 알려 주는 GIT_* 풀기 (못 풀면 멈춤) → 바로 뒤가 이름 case · ③ 목록 = find -printf '%f\\0' (끝 코드) → sort -z → while read -d '' (for \$(…) 없음) → rd.py one" head_ok
chk "구조 (GV): 마지막 문 글 (GV) · 파일 이름 규칙 줄 (NMR · VWR) · 부르는 함수 gv() 가 두 블록에서 바이트까지 같고 한 번씩만 부른다" gv_same_ok
chk "구조 (GV): 마지막 문 자리 — 회수 블록 = 커밋 대조 (final) 뒤 · 로컬 회수 ref 앞 (로그는 임시 파일로만) · push 블록 = 로컬 커밋 대조 뒤 · 문 → 글자 그대로 검사 → 로그 → 여덟 글자 · fetch 앞" gv_place_ok
chk "구조 (Codex GV P1-1): 글자 그대로 검사 글이 회수 블록 (rd.py) 과 push 블록 (lc.py) 에서 바이트까지 같다 · 둘 다 그 check 를 한 번 부른다 · push 쪽도 python 3.6 문법" lc_same_ok
chk "구조 (agy P1-1 · P2-2): IPv6 찾는 글이 네 자리 (2 단계 회수 · push · θ §4 · §4-1) 에서 바이트까지 같다" scan4_ok
chk "구조 (Codex GV P1-1): push 블록의 python3 은 'python3 -I \"\$TMP/lc.py\"' 와 마지막 문 gv() 뿐" ppy_calls_ok
chk "구조 (GV): 실행기 run_gb_relax_ibb.sbatch 의 글자 (+ 런타임 lib 가 찍는 줄) 가 다 정한 글자 안 (실행기에 새 기호를 쓰면 여기서 빨개진다)" sym_ok

for c in $CASES; do want "$c" && "$c"; done
echo "회수 블록 v2 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
