#!/usr/bin/env bash
# =============================================================================
# test_k1g8_m20_block.sh — K1 G8 본 런 블록 (M=20 · 추가 30점 · 전체 40점) 가짜 HOME 시험
#
#   bash tools/space/test_k1g8_m20_block.sh           # 구조 + 양성 1 + 음성 14
#   bash tools/space/test_k1g8_m20_block.sh --mutate  # 검사 한 줄씩 끄고 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="c01 c10" · VERBOSE=1 · PY_TEST=/path/to/python
#
# 블록 원문은 kb/projects/space_k1_alpha_T_tools_2026_12_01.md 의
# '## kgy G8 DFT 본 런 블록 (M = 20' 절 첫 ```bash 울타리에서 그대로 읽는다.
# 시험에서 바꾸는 것:
#   · kgy 전용 PY → 로컬 numpy+ase 있는 python
#   · 가짜 P · Cl UPF 해시 둘 (li · s 는 저장소 진짜 UPF + 진짜 기준 해시 그대로)
#   · 가짜 HOME 용 pseudo_dir 심볼릭 링크 ($T/case_pseudo) 를 쓰는 테스트 clone 커밋/scf.in 해시
#     (원문 블록의 진짜 봉인 커밋 2b87799e · 지문 다섯 · PP 해시 넷은 구조 검사에서 원본 그대로 검증)
#
# 가짜: HOME · nvidia-smi · ldd · pw.x · mpirun · sleep (3 초 상한) · 40프레임 traj.xyz/thermo.csv
# 진짜: bash · coreutils · git · tmux (전용 서버) · 봉인 판 k1_alpha.py · run_force_check_scf.sh · watch_force_check.sh
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/space_k1_alpha_T_tools_2026_12_01.md
HEADING='## kgy G8 DFT 본 런 블록 (M = 20'
SEALED=2b87799e05f312e31b0a8b150bf2de1057e4a8a5
PPSRC=$REPO/db/inputs/li2s_neb_cellconv_2026_10_09/pseudo
REAL_LI=02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5
REAL_P=2d112dfec2e2d9b75a971574d9116aa92249988177791659bbcd2ba15f23c20c
REAL_S=84ad731864187f416f714e961c3ad2f04dcbf811618e724d277885c18cb470df
REAL_CL=5b1ebdea1e5ba743fba0100806206287e1f7f00460c7e6f19791446beaee0655
REAL_SCFIN=bfcc640cbe4de4b46c10223025ff02522f7e56e532118bbb8757aa5ed7fcc141
KGY_PY='PY=/home/kgy/apps/miniforge3/envs/uma/bin/python'
MODE=${1:-test}

PY_BIN=""
for cand in "${PY_TEST:-}" /tmp/venv_agy_theta/bin/python "$(command -v python3 2>/dev/null || true)"; do
  [ -n "$cand" ] && [ -x "$cand" ] && "$cand" -c "import numpy, ase" >/dev/null 2>&1 && { PY_BIN=$cand; break; }
done
[ -n "$PY_BIN" ] || { echo "⛔ numpy+ase 있는 python 을 못 찾았다 (PY_TEST=... 지정)"; exit 2; }

BLOCK0=$(awk -v h="$HEADING" 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 찾았다: $DOC '$HEADING'"; exit 2; }

T=$(mktemp -d "${TMPDIR:-/tmp}/k1g8m20.XXXXXX")
cleanup() {
  local s
  for s in "$T"/c*/tmux; do [ -d "$s" ] && TMUX_TMPDIR=$s tmux kill-server >/dev/null 2>&1; done
  if [ "${KEEP:-0}" = 1 ]; then echo "  (임시 폴더 남김: $T)"; else rm -rf "$T"; fi
}
trap cleanup EXIT

# 가짜 P · Cl UPF
printf 'fake P UPF m20\n' > "$T/fakeP"; FAKE_P=$(sha256sum < "$T/fakeP" | cut -c1-64)
printf 'fake Cl UPF m20\n' > "$T/fakeCl"; FAKE_CL=$(sha256sum < "$T/fakeCl" | cut -c1-64)

# 봉인 clone (구조 검사용 원본 + 가짜 HOME pseudo_dir 심볼릭 링크를 가리키는 테스트용 clone 셋)
mkclone() {
  git clone -q --shared --no-checkout "$REPO" "$1" \
    && git -C "$1" sparse-checkout set --cone tools runs/static_ab db/properties db/governance \
    && git -C "$1" -c advice.detachedHead=false checkout -q --detach "$2"
}
mkclone "$T/wt_sealed" "$SEALED" || { echo "⛔ 봉인 clone 실패"; exit 2; }
mkclone "$T/wt_test" "$SEALED" || { echo "⛔ 테스트 clone 실패"; exit 2; }
sed -i "s|/home/kgy/work/pseudo|$T/case_pseudo|" "$T/wt_test/runs/static_ab/a/scf.in"
git -C "$T/wt_test" -c user.name=t -c user.email=t@t commit -q -am "test pseudo_dir"
TEST_SHA=$(git -C "$T/wt_test" rev-parse HEAD)
TEST_SCFIN=$(sha256sum < "$T/wt_test/runs/static_ab/a/scf.in" | cut -c1-64)

cp -r "$T/wt_test" "$T/wt_other"
echo "# other" >> "$T/wt_other/tools/convention_check.py" && git -C "$T/wt_other" -c user.name=t -c user.email=t@t commit -q -am "other"
cp -r "$T/wt_test" "$T/wt_dirty"
echo "# dirty" >> "$T/wt_dirty/tools/convention_check.py"

BLOCK=$BLOCK0
BLOCK=${BLOCK/"$KGY_PY"/"PY=$PY_BIN"}
BLOCK=${BLOCK/"$REAL_P"/"$FAKE_P"}
BLOCK=${BLOCK/"$REAL_CL"/"$FAKE_CL"}
BLOCK=${BLOCK/"$SEALED"/"$TEST_SHA"}
BLOCK=${BLOCK/"$REAL_SCFIN"/"$TEST_SCFIN"}

# 한 번만 40프레임 가짜 g8_uma 궤적 + thermo.csv 를 생성 (각 경우에서 복사해 빠르게 재사용)
mkdir -p "$T/uma_tmpl"
"$PY_BIN" - "$T/wt_test/runs/static_ab/a/scf.in" "$T/uma_tmpl" <<'PYEOF'
import json, pathlib, re, sys
import numpy as np
from ase import Atoms
from ase.io import write

tmpl = pathlib.Path(sys.argv[1]).read_text()
out = pathlib.Path(sys.argv[2])
cell_lines = tmpl.split("CELL_PARAMETERS angstrom")[1].strip().splitlines()[:3]
cell = np.array([[float(x) for x in ln.split()] for ln in cell_lines])
pos_lines = re.findall(r"^\s*([A-Z][a-z]?)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*$",
                       tmpl.split("ATOMIC_POSITIONS crystal")[1], re.M)
syms = [s for s, _, _, _ in pos_lines]
frac = np.array([[float(a), float(b), float(c)] for _, a, b, c in pos_lines])
base_pos = frac @ cell

# eq_ps=20, prod_ps=200, dt_fs=2 -> step 12500..110000 (5 ps = 2500 steps, 40 frames)
steps = [12500 + 2500 * k for k in range(40)]
for T in (253.15, 333.15):
    rd = out / f"g8_uma_T{T:.2f}"
    rd.mkdir(parents=True, exist_ok=True)
    (rd / "run.json").write_text(json.dumps({"run_id": f"g8_uma_T{T:.2f}",
        "spec": {"eq_ps": 20.0, "prod_ps": 200.0, "dt_fs": 2.0}}))
    (rd / "run_summary.json").write_text(json.dumps({"run_id": f"g8_uma_T{T:.2f}",
        "attempt": 1, "usable": True, "tau_V_ps": 0.06}))
    frames = []
    th_lines = ["step,t_ps,phase,T_K,V_A3,P_pot_GPa,P_total_GPa,E_pot_eV,E_kin_eV"]
    for idx, st in enumerate(steps):
        disp = np.zeros_like(base_pos)
        disp[0, 0] = 0.0005 * idx
        at = Atoms(symbols=syms, positions=base_pos + disp, cell=cell, pbc=True)
        at.info["step"] = st
        frames.append(at)
        th_lines.append(f"{st},{st*0.002:.3f},prod,{T:.2f},1016.6,0.1000,0.1200,-1000.0,1.50")
    write(str(rd / "traj.xyz"), frames, format="extxyz")
    (rd / "thermo.csv").write_text("\n".join(th_lines) + "\n")
PYEOF

ok=0; bad=0; FAILED=""
want() { [ -z "${ONLY:-}" ] || grep -qw -- "$1" <<< "$ONLY"; }
chk() {
  local n=$1; shift
  if "$@"; then ok=$((ok+1)); else
    bad=$((bad+1)); FAILED="$FAILED $n"; echo "  ✗ $n"
    [ -n "${VERBOSE:-}" ] && [ -f "${CUR:-/x}/out.txt" ] && tail -14 "$CUR/out.txt" | sed 's/^/      │ /'
  fi
}

# mk_case <번호> [scatter=small|large]
mk_case() {
  CUR=$T/$1; local sc=${2:-small}
  local H=$CUR/home C=$T/$1
  local R=$H/work/runs/k1_alpha_kgy_2026_12_07; local D=$R/g8_dft
  mkdir -p "$C/bin" "$C/mock" "$C/tmux" "$R/runs" "$R/logs" "$H/work/pseudo" \
           "$H/apps/qe-7.4.1-gpu/bin" "$H/apps/openmpi-4.1.6/bin" "$H/apps/openmpi-4.1.6/lib"
  chmod 700 "$C/tmux"
  ln -s "$T/wt_test" "$H/work/k1_wt"
  cp -r "$T/uma_tmpl/." "$R/runs/"
  cp "$PPSRC/li_pbe_v1.4.uspp.F.UPF" "$H/work/pseudo/li_pbe_v1_4_uspp_F.UPF"
  cp "$PPSRC/s_pbe_v1.4.uspp.F.UPF"  "$H/work/pseudo/s_pbe_v1_4_uspp_F.UPF"
  cp "$T/fakeP"  "$H/work/pseudo/P_pbe-n-rrkjus_psl_1_0_0.UPF"
  cp "$T/fakeCl" "$H/work/pseudo/cl_pbe_v1_4_uspp_F.UPF"

  ( cd "$T/wt_test" && "$PY_BIN" tools/space/k1_alpha.py plan seal --root "$R" >/dev/null \
      && "$PY_BIN" tools/space/k1_alpha.py g8-inputs --root "$R" --dft_root "$D" --probe >/dev/null )

  # 탐침 10점 완료 scf.out 작성 후 g8-table 실행
  "$PY_BIN" - "$D" "$sc" <<'PYEOF'
import json, pathlib, sys
D, sc = pathlib.Path(sys.argv[1]), sys.argv[2]
dP_map = {
    "small": [0.000, 0.001, -0.001, 0.0005, -0.0005],
    "large": [0.000, 0.050, -0.050, 0.025, -0.025],
}[sc]
fblock = "\n".join(f"     atom {i+1:4d} type  1   force =     0.00010000    0.00020000    0.00030000" for i in range(52))
byT = {}
for p in sorted(D.glob("k1g8_*")):
    fr = json.loads((p / "frame.json").read_text())
    byT.setdefault(fr["T_K"], []).append((p, fr))
for T, items in byT.items():
    for (p, fr), dp in zip(items, dP_map):
        pkbar = (fr["P_pot_GPa"] + dp) * 10.0
        (p / "scf.out").write_text(
            "     Program PWSCF v.7.4.1 starts on  9Dec2026 at 12:56:00\n"
            "     iteration #  1\n"
            "     convergence has been achieved in  16 iterations\n"
            "!    total energy              =  -1234.56789012 Ry\n"
            "     Forces acting on atoms (cartesian axes, Ry/au):\n\n"
            f"{fblock}\n\n"
            f"     total   stress  (Ry/bohr**3)                   (kbar)     P= {pkbar:10.4f}\n"
            f"   0.0001   0.0000   0.0000  {pkbar:10.4f}   0.0000   0.0000\n"
            f"   0.0000   0.0001   0.0000   0.0000  {pkbar:10.4f}   0.0000\n"
            f"   0.0000   0.0000   0.0001   0.0000   0.0000  {pkbar:10.4f}\n"
            "     PWSCF        :  27m 0.00s CPU  27m12.00s WALL\n"
            "   JOB DONE.\n"
        )
PYEOF
  ( cd "$T/wt_test" && "$PY_BIN" tools/space/k1_alpha.py g8-table --root "$R" --dft_root "$D" >/dev/null )

  echo 3903 > "$C/mock/gpu_used"; echo 20000 > "$C/mock/gpu_free"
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
in=""; while [ $# -gt 0 ]; do case "$1" in -in|-inp|-i) in=$2; shift 2 ;; *) shift ;; esac; done
pd=$(grep -a -m1 pseudo_dir "$in" | sed "s/.*=\s*'\([^']*\)'.*/\1/")
for f in $(awk '/^ATOMIC_SPECIES/{c=1;next} /^(CELL_PARAMETERS|ATOMIC_POSITIONS|K_POINTS)/{c=0} c&&NF==3{print $3}' "$in"); do
  [ -f "$pd/$f" ] || { echo "     Error in routine readpp (1): file $pd/$f not found"; exit 1; }
done
echo "     Program PWSCF v.7.4.1 (fake) starts"; sleep 1
echo "     iteration #  1"
echo "     convergence has been achieved in  16 iterations"
echo "     Forces acting on atoms (cartesian axes, Ry/au):"
echo "     total   stress  (Ry/bohr**3)                   (kbar)     P=        1.00"
echo "JOB DONE."
EOF
  cat > "$C/bin/sleep" <<'EOF'
#!/bin/bash
n=${1%%.*}; case "$n" in ''|*[!0-9]*) n=1 ;; esac; [ "$n" -gt 3 ] && n=3; exec /usr/bin/sleep "$n"
EOF
  chmod +x "$C/bin/"* "$H/apps/openmpi-4.1.6/bin/mpirun" "$H/apps/qe-7.4.1-gpu/bin/pw.x"
}

D_of() { echo "$CUR/home/work/runs/k1_alpha_kgy_2026_12_07/g8_dft"; }
R_of() { echo "$CUR/home/work/runs/k1_alpha_kgy_2026_12_07"; }
run_block() {
  local b=${1:-$BLOCK}
  ln -sfn "$CUR/home/work/pseudo" "$T/case_pseudo"
  ( cd "$CUR/home" && env -i HOME="$CUR/home" USER=tester PATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 \
      TMUX_TMPDIR="$CUR/tmux" GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 \
      bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
last_stage() { [ "$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }
no_run() { [ ! -e "$(R_of)/logs/g8_dft_m20.log" ] && ! TMUX_TMPDIR="$CUR/tmux" tmux has-session -t k1g8 2>/dev/null; }
stopped_at() { has "⛔ 멈췄다" && ! has "✅ 띄움" && last_stage "$1"; }

c01() { mk_case c01 small; run_block "${1:-}"
  chk "c01 양성: 띄움 성공" has "✅ 띄움 (M=20"
  chk "c01 양성: 40개 폴더 생성 (20 + 20)" has "전체 폴더 40 (253.15K=20 · 333.15K=20)"
  chk "c01 양성: DRY_RUN 완료(건너뜀) 10 · 대기 30" has "완료(건너뜀) 10 (10 이어야) · 대기 30 (30 이어야)"
  chk "c01 양성: 실행 로그에 기존 10점 skip 기록" grep -aq "skip k1g8_T253.15_s12500" "$(R_of)/logs/g8_dft_m20.log"; }
c02() { mk_case c02; TMUX_TMPDIR="$CUR/tmux" tmux new -d -s k1_q "sleep 60"; run_block "${1:-}"
  chk "c02 음성 (k1_q 살아 있음) — ① 멈춤" stopped_at "①"; chk "c02 계산 0" no_run; }
c03() { mk_case c03; TMUX_TMPDIR="$CUR/tmux" tmux new -d -s k1g8 "sleep 60"; run_block "${1:-}"
  chk "c03 음성 (k1g8 이미 있음) — ① 멈춤" stopped_at "①"
  chk "c03 로그 0" test ! -e "$(R_of)/logs/g8_dft_m20.log"; }
c04() { mk_case c04; echo 9500 > "$CUR/mock/gpu_used"; run_block "${1:-}"
  chk "c04 음성 (GPU 9500 MiB > 8000) — ① 멈춤" stopped_at "①"; chk "c04 계산 0" no_run; }
c05() { mk_case c05; rm -f "$(R_of)/g8_table.json"; run_block "${1:-}"
  chk "c05 음성 (g8_table.json 없음) — ① 멈춤" stopped_at "①"; chk "c05 계산 0" no_run; }
c06() { mk_case c06; rm -f "$(D_of)/k1g8_T253.15_s12500/scf.out"; run_block "${1:-}"
  chk "c06 음성 (탐침 scf.out 9개) — ① 멈춤" stopped_at "①"
  chk "c06 10/10 문구" has "10/10/10/10/10 이 아니다"; chk "c06 계산 0" no_run; }
c07() { mk_case c07; echo "     Error in routine c_bands (1): fail" > "$(D_of)/k1g8_T333.15_s92500/scf.out"; run_block "${1:-}"
  chk "c07 음성 (탐침 1점 오류) — ① 멈춤" stopped_at "①"; chk "c07 계산 0" no_run; }
c08() { mk_case c08; rm "$CUR/home/work/k1_wt"; ln -s "$T/wt_other" "$CUR/home/work/k1_wt"; run_block "${1:-}"
  chk "c08 음성 (worktree 다른 커밋) — ② 멈춤" stopped_at "②"; chk "c08 계산 0" no_run; }
c09() { mk_case c09; rm "$CUR/home/work/k1_wt"; ln -s "$T/wt_dirty" "$CUR/home/work/k1_wt"; run_block "${1:-}"
  chk "c09 음성 (worktree 더러움) — ② 멈춤" stopped_at "②"; chk "c09 계산 0" no_run; }
c10() { mk_case c10; sed -i 's/"calc": "uma"/"calc": "bad"/' "$(R_of)/k1_plan.json"; echo "x" >> "$CUR/home/work/pseudo/P_pbe-n-rrkjus_psl_1_0_0.UPF"; run_block "${1:-}"
  chk "c10 음성 (plan check 실패 · PP 검사 전 차단) — ② 멈춤" stopped_at "②"
  chk "c10 봉인 해시 불일치 문구" has "봉인 계획의 해시가 맞지 않는다"
  chk "c10 계산 0" no_run; }
c11() { mk_case c11; echo "corrupt" >> "$CUR/home/work/pseudo/P_pbe-n-rrkjus_psl_1_0_0.UPF"; run_block "${1:-}"
  chk "c11 음성 (PP 해시 불일치) — ② 멈춤" stopped_at "②"; chk "c11 계산 0" no_run; }
c12() { mk_case c12 large; run_block "${1:-}"
  chk "c12 음성 (choose_M=40 인데 M=20 블록 실행) — ② 멈춤" stopped_at "②"
  chk "c12 문구" has "M = 20 이 아니다"; chk "c12 계산 0" no_run; }
c13() { mk_case c13; sed -i 's/mixing_beta  = 0.3/mixing_beta  = 0.2/' "$(D_of)/k1g8_T253.15_s12500/scf.in"; run_block "${1:-}"
  chk "c13 음성 (기존 탐침 scf.in 이 g8-inputs 로 덮여 바뀜) — ③ 멈춤" stopped_at "③"
  chk "c13 무변경 문구" has "scf.in 또는 scf.out 이 바뀌었다"; chk "c13 계산 0" no_run; }
c14() { mk_case c14; rm -f "$CUR/home/apps/qe-7.4.1-gpu/bin/pw.x"; run_block "${1:-}"
  chk "c14 음성 (GPU pw.x 없음) — ④ 멈춤" stopped_at "④"; chk "c14 계산 0" no_run; }
c15() { mk_case c15; echo 5000 > "$CUR/mock/gpu_free"; run_block "${1:-}"
  chk "c15 음성 (실행 때 VRAM 여유 5000 < 12000 → 물러남) — ⑤ 멈춤" stopped_at "⑤"
  chk "c15 물러남 문구" has "실행기가 시작하지 않았다"; }

CASES="c01 c02 c03 c04 c05 c06 c07 c08 c09 c10 c11 c12 c13 c14 c15"

if [ "$MODE" = --mutate ]; then
  MT=(); MO=(); MN=()
  mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); }
  mut c02 '! tmux has-session -t k1_q 2>/dev/null ||' 'true ||'
  mut c03 '! tmux has-session -t k1g8 2>/dev/null ||' 'true ||'
  mut c04 '[ "$GU" -le 8000 ] 2>/dev/null ||' 'true ||'
  mut c05 '[ -d $D ] && [ -s $R/g8_table.json ] ||' '[ -d $D ] ||'
  mut c06 '&& [ "$NO" = 10 ]' ''
  mut c07 'grep -aq "완료 10 / 10 · 진행 0 · 문제 0" <<< "$WO" ||' 'true ||'
  mut c08 "[ \"\$(git -C \$W rev-parse HEAD)\" = $TEST_SHA ]" 'true'
  mut c09 '[ -z "$(git -C $W status --porcelain --untracked-files=no -- tools db runs/static_ab)" ]' 'true'
  mut c10 '( cd $W && $PY tools/space/k1_alpha.py plan check --root $R )' 'true'
  mut c11 'sha256sum -c --quiet - ) \' 'cat >/dev/null ) \'
  mut c12 'grep -qx "M = 20 (개정 2 Q3)" <<< "$MOUT" ||' 'true ||'
  mut c13 '( cd $D && sha256sum -c --quiet "$PRE" ) ||' 'true ||'
  mut c15 '! grep -aq "물러난다\|이미 도는 인스턴스" $R/logs/g8_dft_m20.log ||' 'true ||'
  red=0; tot=0
  for i in "${!MT[@]}"; do
    tgt=${MT[$i]}; old=${MO[$i]}; new=${MN[$i]}
    want "$tgt" || continue
    tot=$((tot+1))
    # 주의: c11 은 두 번째 sha256sum -c (PP 검사) 를 꺼야 함 — python 으로 정확한 교체
    MB=$("$PY_BIN" - "$BLOCK" "$old" "$new" "$tgt" <<'PY'
import sys
b, o, n, t = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
if t == "c11":
    idx = b.rfind(o)
    assert idx != -1
    print(b[:idx] + n + b[idx+len(o):], end="")
else:
    assert o in b, f"missing: {o}"
    print(b.replace(o, n, 1), end="")
PY
)
    b0=$bad; ok0=$ok; F0=$FAILED
    $tgt "$MB" > "$T/mut_$tot.log" 2>&1
    if [ "$bad" -gt "$b0" ]; then red=$((red+1)); echo "  ✓ 변이 $tot ($tgt) 빨강 — $(printf '%s' "$old" | cut -c1-60)"
    else echo "  ✗ 변이 $tot ($tgt) 초록으로 남음 — $(printf '%s' "$old" | cut -c1-60)"; fi
    bad=$b0; ok=$ok0; FAILED=$F0
  done
  echo "k1g8-m20 블록 변이 $red/$tot 빨강"; [ "$red" = "$tot" ]; exit $?
fi

CUR=""
chk "구조: 첫 줄 set +H" test "$(head -1 <<< "$BLOCK0")" = "set +H"
chk "구조: bash -n 통과" bash -n <(printf '%s\n' "$BLOCK0")
chk "구조: 지문 다섯 = 봉인 커밋 2b87799e 파일 sha256" bash -c '
  for p in tools/space/k1_alpha.py tools/doping/run_force_check_scf.sh tools/doping/watch_force_check.sh tools/doping/generate_dft_inputs.py runs/static_ab/a/scf.in; do
    h=$(git -C "$1" show "$2:$p" | sha256sum | cut -c1-64); grep -qF "$h  $p" <<< "$3" || exit 1; done' _ "$REPO" "$SEALED" "$BLOCK0"
chk "구조: PP 해시 넷 = runs/static_ab/manifest.json" "$PY_BIN" - "$BLOCK0" "$T/wt_sealed/runs/static_ab/manifest.json" <<'PY'
import json, sys
blk, man = sys.argv[1], json.load(open(sys.argv[2]))["pp_sha256_reference"]["files"]
sys.exit(0 if len(man) == 4 and all(f"{h}  {d.replace('.', '_', d.count('.')-1)}" in blk or h in blk for d, h in man.items()) else 1)
PY
chk "구조: kgy PY 경로 1회 포함" test "$(grep -Fc "$KGY_PY" <<< "$BLOCK0")" = 1

for c in $CASES; do want "$c" && "$c"; done
echo "k1g8-m20 블록 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
