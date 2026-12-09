#!/usr/bin/env bash
# =============================================================================
# test_k1g8_choose_block.sh — K1 G8 탐침 10점 완료 · 표 만들기 · M 고르기 블록 (kgy · 2026-12-09) 가짜 HOME 시험
#
#   bash tools/space/test_k1g8_choose_block.sh           # 구조 + 양성 2 + 음성 13 → 'k1g8-choose 블록 시험 N/N'
#   bash tools/space/test_k1g8_choose_block.sh --mutate  # 검사 한 줄씩 끄고 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="c01 c08" · VERBOSE=1 · PY_TEST=/path/to/python
#
# 블록 원문은 kb/projects/space_k1_alpha_T_tools_2026_12_01.md 의
# '## kgy G8 DFT 탐침 10점 완료 · 표 만들기 · M 고르기 블록' 절 첫 ```bash 울타리에서 그대로 읽는다.
# 시험에서 바꾸는 것은 하나뿐이다 — kgy 전용 PY 경로를 로컬 numpy 있는 python 으로.
#
# 가짜: HOME · g8_uma_* run.json/run_summary.json · g8_dft 10점 scf.out (진짜 형식)
# 진짜: bash · coreutils · git (봉인 커밋 2b87799e sparse clone) · tmux (전용 서버) ·
#       봉인 판 k1_alpha.py · watch_force_check.sh · generate_dft_inputs.py · runs/static_ab/a/scf.in
#
# ⛔ 못 하는 것: 진짜 kgy 파일 시스템 · 진짜 UMA 궤적 · 진짜 pw.x 출력 물리 타당성.
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/space_k1_alpha_T_tools_2026_12_01.md
HEADING='## kgy G8 DFT 탐침 10점 완료 · 표 만들기 · M 고르기 블록'
SEALED=2b87799e05f312e31b0a8b150bf2de1057e4a8a5
KGY_PY='PY=/home/kgy/apps/miniforge3/envs/uma/bin/python'
MODE=${1:-test}

# 로컬 numpy 있는 python 찾기
PY_BIN=""
for cand in "${PY_TEST:-}" /tmp/venv_agy_theta/bin/python "$(command -v python3 2>/dev/null || true)"; do
  [ -n "$cand" ] && [ -x "$cand" ] && "$cand" -c "import numpy" >/dev/null 2>&1 && { PY_BIN=$cand; break; }
done
[ -n "$PY_BIN" ] || { echo "⛔ numpy 있는 python 을 못 찾았다 (PY_TEST=... 지정)"; exit 2; }

BLOCK0=$(awk -v h="$HEADING" 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 찾았다: $DOC '$HEADING'"; exit 2; }
NPY=$(grep -Fc "$KGY_PY" <<< "$BLOCK0")
[ "$NPY" = 1 ] || { echo "⛔ 블록의 kgy PY 경로가 1 회가 아니다 ($NPY)"; exit 2; }
BLOCK=${BLOCK0/"$KGY_PY"/"PY=$PY_BIN"}

T=$(mktemp -d "${TMPDIR:-/tmp}/k1g8ch.XXXXXX")
cleanup() {
  local s
  for s in "$T"/c*/tmux; do [ -d "$s" ] && TMUX_TMPDIR=$s tmux kill-server >/dev/null 2>&1; done
  if [ "${KEEP:-0}" = 1 ]; then echo "  (임시 폴더 남김: $T)"; else rm -rf "$T"; fi
}
trap cleanup EXIT

mkclone() {
  git clone -q --shared --no-checkout "$REPO" "$1" \
    && git -C "$1" sparse-checkout set --cone tools runs/static_ab db/properties db/governance \
    && git -C "$1" -c advice.detachedHead=false checkout -q --detach "$2"
}
mkclone "$T/wt_sealed" "$SEALED" || { echo "⛔ 봉인 커밋 clone 실패"; exit 2; }
mkclone "$T/wt_other" "$SEALED" || { echo "⛔ 다른 커밋 clone 실패"; exit 2; }
echo "# other commit" >> "$T/wt_other/tools/convention_check.py" && git -C "$T/wt_other" -c user.name=t -c user.email=t@t commit -q -am "other commit"
mkclone "$T/wt_dirty" "$SEALED" && echo "# dirty" >> "$T/wt_dirty/tools/convention_check.py"

ok=0; bad=0; FAILED=""
want() { [ -z "${ONLY:-}" ] || grep -qw -- "$1" <<< "$ONLY"; }
chk() {
  local n=$1; shift
  if "$@"; then ok=$((ok+1)); else
    bad=$((bad+1)); FAILED="$FAILED $n"; echo "  ✗ $n"
    [ -n "${VERBOSE:-}" ] && [ -f "${CUR:-/x}/out.txt" ] && tail -12 "$CUR/out.txt" | sed 's/^/      │ /'
  fi
}

# mk_case <번호> [scatter=small|large] [prod_ps=210.0]
mk_case() {
  CUR=$T/$1; local sc=${2:-small} prod=${3:-210.0}
  local H=$CUR/home C=$T/$1
  local R=$H/work/runs/k1_alpha_kgy_2026_12_07; local D=$R/g8_dft
  mkdir -p "$C/tmux" "$R/runs" "$D" "$H/work"
  chmod 700 "$C/tmux"
  ln -s "$T/wt_sealed" "$H/work/k1_wt"
  ( cd "$T/wt_sealed" && "$PY_BIN" tools/space/k1_alpha.py plan seal --root "$R" >/dev/null )
  "$PY_BIN" - "$T/wt_sealed/runs/static_ab/a/scf.in" "$R" "$D" "$sc" "$prod" <<'PYEOF'
import json, pathlib, re, sys
import numpy as np

tmpl = pathlib.Path(sys.argv[1]).read_text()
R, D = pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
sc, prod = sys.argv[4], float(sys.argv[5])

# 템플릿에서 셀 · 52원자 분수좌표 읽기
cell_lines = tmpl.split("CELL_PARAMETERS angstrom")[1].strip().splitlines()[:3]
cell = np.array([[float(x) for x in ln.split()] for ln in cell_lines])
pos_lines = re.findall(r"^\s*([A-Z][a-z]?)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*$",
                       tmpl.split("ATOMIC_POSITIONS crystal")[1], re.M)
frac = np.array([[float(a), float(b), float(c)] for _, a, b, c in pos_lines])
cart = frac @ cell
nat = len(pos_lines)

# g8_uma 두 런 (run.json + run_summary.json)
for T in (253.15, 333.15):
    rd = R / "runs" / f"g8_uma_T{T:.2f}"
    rd.mkdir(parents=True, exist_ok=True)
    (rd / "run.json").write_text(json.dumps({"run_id": f"g8_uma_T{T:.2f}",
        "spec": {"eq_ps": 5.0, "prod_ps": prod, "dt_fs": 2.0}}))
    (rd / "run_summary.json").write_text(json.dumps({"run_id": f"g8_uma_T{T:.2f}",
        "attempt": 1, "usable": True, "tau_V_ps": 1.0}))

# 10개 탐침 점 생성 (small scatter -> M=20, large scatter -> M=40)
dP_map = {
    "small": [0.000, 0.001, -0.001, 0.0005, -0.0005],
    "large": [0.000, 0.050, -0.050, 0.025, -0.025],
}[sc]
walls = ["30m 0.00s", "30m 0.00s", "30m 0.00s", "30m 0.00s", "1h 0m"]
fblock = "\n".join(f"     atom {i+1:4d} type  1   force =     0.00010000    0.00020000    0.00030000" for i in range(nat))

for T in (253.15, 333.15):
    for k_, (st, dp, w) in enumerate(zip([12500, 32500, 52500, 72500, 92500], dP_map, walls)):
        name = f"k1g8_T{T:.2f}_s{st}"
        pd = D / name
        pd.mkdir(parents=True, exist_ok=True)
        sin = re.sub(r"(^\s*prefix\s*=\s*)'[^']*'", rf"\1'{name}'", tmpl, flags=re.M)
        (pd / "scf.in").write_text(sin)
        p_uma = 0.10
        p_dft = p_uma + dp
        (pd / "frame.json").write_text(json.dumps({
            "T_K": T, "step": st, "t_ps": st * 0.002,
            "positions": cart.tolist(), "cell": cell.tolist(),
            "P_pot_GPa": p_uma, "E_pot_eV": -1000.0,
            "uma_run": f"g8_uma_T{T:.2f}", "uma_run_traj_sha256": "0"*64,
        }))
        pkbar = p_dft * 10.0
        sout = (
            "     Program PWSCF v.7.4.1 starts on  9Dec2026 at 12:56:00\n"
            "     iteration #  1     ecut=    60.00 Ry     beta= 0.30\n"
            "     convergence has been achieved in  16 iterations\n"
            "!    total energy              =  -1234.56789012 Ry\n"
            "     Forces acting on atoms (cartesian axes, Ry/au):\n\n"
            f"{fblock}\n\n"
            f"     total   stress  (Ry/bohr**3)                   (kbar)     P= {pkbar:10.4f}\n"
            f"   0.00010000   0.00000000   0.00000000  {pkbar:10.4f}   0.0000   0.0000\n"
            f"   0.00000000   0.00010000   0.00000000   0.0000  {pkbar:10.4f}   0.0000\n"
            f"   0.00000000   0.00000000   0.00010000   0.0000   0.0000  {pkbar:10.4f}\n"
            f"     PWSCF        :  29m10.00s CPU  {w} WALL\n"
            "   JOB DONE.\n"
        )
        (pd / "scf.out").write_text(sout)
PYEOF
}

D_of() { echo "$CUR/home/work/runs/k1_alpha_kgy_2026_12_07/g8_dft"; }
R_of() { echo "$CUR/home/work/runs/k1_alpha_kgy_2026_12_07"; }
run_block() {
  local b=${1:-$BLOCK}
  ( cd "$CUR/home" && env -i HOME="$CUR/home" USER=tester PATH="/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 \
      TMUX_TMPDIR="$CUR/tmux" GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 \
      bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
last_stage() { [ "$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }
stopped_at() { has "⛔ 멈췄다" && ! has "✅ 확인 끝" && last_stage "$1"; }

c01() { mk_case c01 small 210.0; run_block "${1:-}"
  chk "c01 양성 (산포 작음 → M=20) — 확인 끝" has "✅ 확인 끝 (M=20)"
  chk "c01 g8_table.json 생성 (10 행)" test -s "$(R_of)/g8_table.json"
  chk "c01 탐침 WALL 합 6.00 GPU-h (4×30m + 1×1h × 2온도)" has "탐침 PWSCF WALL 합 = 6.00 GPU-h (10/10 점"
  chk "c01 추가 30 점 · 전체 40 점" has "본 런 추가 30 점 (전체 40 점"
  chk "c01 원시 에너지/압력 값 미노출" bash -c "! grep -aqE 'total energy|P_dft_GPa|-1234\.5678' '$CUR/out.txt'"; }
c02() { mk_case c02 large 210.0; run_block "${1:-}"
  chk "c02 양성 (산포 큼 → M=40) — 확인 끝" has "✅ 확인 끝 (M=40)"
  chk "c02 추가 70 점 · 전체 80 점" has "본 런 추가 70 점 (전체 80 점"; }
c03() { mk_case c03; TMUX_TMPDIR="$CUR/tmux" tmux new -d -s k1_q "sleep 60"; run_block "${1:-}"
  chk "c03 음성 (tmux k1_q 살아 있음) — ① 에서 멈춤" stopped_at "①"; }
c04() { mk_case c04; TMUX_TMPDIR="$CUR/tmux" tmux new -d -s k1g8 "sleep 60"; run_block "${1:-}"
  chk "c04 음성 (tmux k1g8 살아 있음) — ① 에서 멈춤" stopped_at "①"; }
c05() { mk_case c05; rm -rf "$(D_of)"; run_block "${1:-}"
  chk "c05 음성 (\$D 없음) — ① 에서 멈춤" stopped_at "①"; chk "c05 폴더 없음 문구" has "폴더가 없다"; }
c06() { mk_case c06; rm -f "$(D_of)/k1g8_T253.15_s12500/scf.out"; run_block "${1:-}"
  chk "c06 음성 (scf.out 9개) — ① 에서 멈춤" stopped_at "①"; chk "c06 10/10 문구" has "10/10/10/10/10 이 아니다"; }
c07() { mk_case c07; mkdir -p "$(D_of)/extra_dir"; run_block "${1:-}"
  chk "c07 음성 (여분 폴더) — ① 에서 멈춤" stopped_at "①"; chk "c07 10/10 문구" has "10/10/10/10/10 이 아니다"; }
c08() { mk_case c08; echo "     Error in routine c_bands (1): too many bands" > "$(D_of)/k1g8_T333.15_s92500/scf.out"; run_block "${1:-}"
  chk "c08 음성 (한 점 오류 · 문제 1) — ① 에서 멈춤" stopped_at "①"; }
c09() { mk_case c09; rm "$CUR/home/work/k1_wt"; ln -s "$T/wt_other" "$CUR/home/work/k1_wt"; run_block "${1:-}"
  chk "c09 음성 (worktree 다른 커밋) — ② 에서 멈춤" stopped_at "②"; }
c10() { mk_case c10; rm "$CUR/home/work/k1_wt"; ln -s "$T/wt_dirty" "$CUR/home/work/k1_wt"; run_block "${1:-}"
  chk "c10 음성 (worktree 더러움) — ② 에서 멈춤" stopped_at "②"; }
c11() { mk_case c11; sed -i 's/"calc": "uma"/"calc": "tampered"/' "$(R_of)/k1_plan.json"; run_block "${1:-}"
  chk "c11 음성 (k1_plan.json 변조 → plan check 실패) — ② 에서 멈춤" stopped_at "②"; }
c12() { mk_case c12; sed -i 's/mixing_beta  = 0.3/mixing_beta  = 0.2/' "$(D_of)/k1g8_T253.15_s12500/scf.in"; run_block "${1:-}"
  chk "c12 음성 (한 점 scf.in 설정 다름) — ③ 에서 멈춤" stopped_at "③"; }
c13() { mk_case c13; "$PY_BIN" - "$(D_of)/k1g8_T253.15_s12500/frame.json" <<'PY'
import json, pathlib, sys
p = pathlib.Path(sys.argv[1]); d = json.loads(p.read_text()); d["positions"][0][0] += 0.05; p.write_text(json.dumps(d))
PY
  run_block "${1:-}"
  chk "c13 음성 (좌표 0.05 Å 어긋남) — ③ 에서 멈춤" stopped_at "③"; }
c14() { mk_case c14 small 100.0; run_block "${1:-}"
  chk "c14 음성 (prod_ps=100 → enough=False) — ④ 에서 멈춤" stopped_at "④"; }
c15() { mk_case c15; "$PY_BIN" - "$(D_of)/k1g8_T333.15_s12500/frame.json" <<'PY'
import json, pathlib, sys
p = pathlib.Path(sys.argv[1]); d = json.loads(p.read_text()); d["T_K"] = 253.15; p.write_text(json.dumps(d))
PY
  run_block "${1:-}"
  chk "c15 음성 (온도별 행수 6/4 불균형) — ③ 에서 멈춤" stopped_at "③"; }

CASES="c01 c02 c03 c04 c05 c06 c07 c08 c09 c10 c11 c12 c13 c14 c15"

if [ "$MODE" = --mutate ]; then
  MT=(); MO=(); MN=()
  mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); }
  mut c03 '! tmux has-session -t k1_q 2>/dev/null ||' 'true ||'
  mut c04 '! tmux has-session -t k1g8 2>/dev/null ||' 'true ||'
  mut c05 '[ -d $D ] ||' 'true ||'
  mut c06 '&& [ "$NO" = 10 ]' ''
  mut c07 '&& [ "$NA" = 10 ]' ''
  mut c08 'grep -aq "완료 10 / 10 · 진행 0 · 문제 0" <<< "$WO" ||' 'true ||'
  mut c09 '[ "$(git -C $W rev-parse HEAD)" = 2b87799e05f312e31b0a8b150bf2de1057e4a8a5 ]' 'true'
  mut c10 '[ -z "$(git -C $W status --porcelain --untracked-files=no -- tools db runs/static_ab)" ]' 'true'
  mut c11 '( cd $W && $PY tools/space/k1_alpha.py plan check --root $R )' 'true'
  mut c14 'ok = ok and bool(g["enough"]) and ov == 5' 'ok = True'
  mut c15 'and c=={253.15:5,333.15:5}' ''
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
  echo "k1g8-choose 블록 변이 $red/$tot 빨강"; [ "$red" = "$tot" ]; exit $?
fi

CUR=""
chk "구조: 첫 줄 set +H" test "$(head -1 <<< "$BLOCK0")" = "set +H"
chk "구조: 둘째 줄 '검사용 · run 아님'" bash -c 'sed -n 2p <<< "$1" | grep -q "검사용 · run 아님"' _ "$BLOCK0"
chk "구조: bash -n 통과" bash -n <(printf '%s\n' "$BLOCK0")
chk "구조: 블록 안 Python 스니펫 Python 3.8+ 문법 (f-string 백슬래시 없음)" "$PY_BIN" - "$BLOCK0" <<'PY'
import ast, re, sys
blk = sys.argv[1]
snips = re.findall(r"\$PY -c '([^']+)'", blk, re.S)
assert len(snips) == 2, f"expected 2 python -c snippets, got {len(snips)}"
for s in snips:
    ast.parse(s)
    # Python <3.12 compatibility: no backslash inside f-string {...}
    for m in re.finditer(r'f"([^"]*)"', s):
        for expr in re.findall(r'\{([^}]*)\}', m.group(1)):
            assert '\\' not in expr, f"backslash in f-string expr: {expr}"
PY
chk "구조: 지문 다섯 = 봉인 커밋 2b87799e 파일의 sha256" bash -c '
  for p in tools/space/k1_alpha.py tools/doping/run_force_check_scf.sh tools/doping/watch_force_check.sh tools/doping/generate_dft_inputs.py runs/static_ab/a/scf.in; do
    h=$(git -C "$1" show "$2:$p" | sha256sum | cut -c1-64); grep -qF "$h  $p" <<< "$3" || exit 1; done' _ "$REPO" "$SEALED" "$BLOCK0"

for c in $CASES; do want "$c" && "$c"; done
echo "k1g8-choose 블록 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
