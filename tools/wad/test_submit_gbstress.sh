#!/usr/bin/env bash
# =============================================================================
# test_submit_gbstress.sh — R4 응력 계산 셋의 제출 스크립트 (submit_gbstress_ibb.sh) · 110 몫의 '입력을 스스로 만드는' 잡 (run_gb_stress_after_ibb.sbatch) · 끝난 셋을 올리는 줄 (lib/job_collect.py --proof) 을 가짜 HOME 에서 돌려 본다
#
#   bash tools/wad/test_submit_gbstress.sh            # 양성 · 음성 · 실제 실행기 · 판독 도구까지
#   bash tools/wad/test_submit_gbstress.sh --mutate   # 두 스크립트의 검사를 하나씩 끄고 빨개지는지 → '변이 k/K 빨강' (ONLY="c01 c07" 를 앞에 주면 그 경우의 변이만)
#   KEEP=1 · ONLY="c01 c12" · VERBOSE=1 · S2_PY=<python3.6> · S2_LC=LC_ALL=C (로그인 노드의 옛 파이썬 · 글자판으로 보기)
#
# 진짜: 두 스크립트 · 실행기 run_gb_relax_ibb.sbatch · 런타임 lib · 감시 도구 · 봉인 입력 (111 · 010) · 회수된 111 이완 (412183) · 입력 만들기와 판독 도구 · git · ldd
# 가짜: HOME · bare origin · squeue · sinfo · scontrol · sbatch · pw.x (진짜 ELF — stage2_submit_testkit.sh) · mpirun · nvidia-smi · P/Cl UPF · 결정 상태 (active 로)
# 못 하는 것: ibb 의 진짜 Slurm (의존 관계를 어떻게 푸는지 · 자리가 언제 나는지) · 진짜 pw.x 의 메모리와 수렴 · 진짜 110 의 출력 (아직 도는 중 — 진짜 110 입력에 가짜 출력을 붙인다 · 진짜 출력으로는 111 을 본다)
# =============================================================================
set -u
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 PYTHONDONTWRITEBYTECODE=1
for k in $(env | sed -n 's/^\(GIT_CONFIG_\(COUNT\|KEY_[0-9]*\|VALUE_[0-9]*\)\)=.*/\1/p'); do unset "$k"; done
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
SCR=$REPO/tools/wad/submit_gbstress_ibb.sh; WRP=$REPO/tools/wad/run_gb_stress_after_ibb.sbatch; COL=$REPO/tools/lib/job_collect.py
DOC=$REPO/kb/projects/dem_req03_stress_jobs_2026_12_23.md
I=db/inputs/dem_req03_gb_stress_2026_12_23
Q=db/raw/dem_req03_gb_relax_stage2_2026_12_15; RAW=$REPO/$Q/gbrlx111_412183
R110=$REPO/db/inputs/dem_req03_gb_relax_2026_12_08/110_0.47
PPSRC=$REPO/db/inputs/li2s_neb_cellconv_2026_10_09/pseudo
BR=claude/friendly-meitner-lldvar
DEC=D-2026-12-23-dem-req03-stress-before-010r2
. "$REPO/tools/wad/stage2_submit_testkit.sh"
T=$(mktemp -d "${TMPDIR:-/tmp}/s2st.XXXXXX") && [ -d "$T" ] || { echo "⛔ 임시 폴더를 못 만든다"; exit 2; }
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || { chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"; }' EXIT
tk_init "$T" || exit 2

# ── 밑그림: 가짜 PP · origin · 가짜 pw.x 출력 (한 번만 만들고 경우마다 베낀다) ───────────────────────────────
B0=$T/base; mkdir -p "$B0/pseudo" "$B0/src"/{tools/wad,tools/lib,tools/electronic,db/governance,"$I"}
cp "$PPSRC/li_pbe_v1.4.uspp.F.UPF" "$PPSRC/s_pbe_v1.4.uspp.F.UPF" "$B0/pseudo/"
printf 'fake P UPF\n' > "$B0/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"; printf 'fake Cl UPF\n' > "$B0/pseudo/cl_pbe_v1.4.uspp.F.UPF"
cp -r "$REPO/$I"/* "$B0/src/$I/"; REAL_PP=$(sha256sum < "$REPO/$I/111_0.45/PSEUDO_SHA256" | cut -c1-64)
sed -e "s/^[0-9a-f]\{64\}  P\.pbe/$(sha256sum < "$B0/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF" | cut -c1-64)  P.pbe/" \
    -e "s/^[0-9a-f]\{64\}  cl_pbe/$(sha256sum < "$B0/pseudo/cl_pbe_v1.4.uspp.F.UPF" | cut -c1-64)  cl_pbe/" "$REPO/$I/111_0.45/PSEUDO_SHA256" > "$B0/pp"
cp "$B0/pp" "$B0/src/$I/111_0.45/PSEUDO_SHA256"; cp "$B0/pp" "$B0/src/$I/010_0.25/PSEUDO_SHA256"
MOCK_PP=$(sha256sum < "$B0/pp" | cut -c1-64)
cp "$REPO"/tools/wad/{run_gb_relax_ibb.sbatch,run_gb_stress_after_ibb.sbatch,gb_rigid_separation.py} "$B0/src/tools/wad/"; cp "$REPO/tools/lib/qe_gpu_runtime.sh" "$COL" "$B0/src/tools/lib/"; cp "$REPO/tools/electronic/watch_qe_chain_ibb.sh" "$B0/src/tools/electronic/"
python3 -B - "$REPO/db/governance/decisions.json" "$DEC" > "$B0/src/db/governance/decisions.json" <<'PY' || { echo "⛔ 진짜 원장에 이 결정이 하나로 있지 않다"; exit 2; }
import json, sys                                                  # 진짜 원장의 그 항목 (열쇠 이름이 바뀌면 여기서 안다) — 상태만 active 로
d = [x for x in json.load(open(sys.argv[1], encoding="utf-8"))["decisions"] if sys.argv[2] in x.values()]
assert len(d) == 1 and "decision_state" in d[0]
json.dump({"decisions": [{"id": "D-other", "decision_state": "active"}, dict(d[0], decision_state="active")]}, sys.stdout, ensure_ascii=False)
PY
python3 -B - "$REPO" "$R110" "$B0" <<'PY' || exit 2
import os, sys                                                    # 가짜 pw.x 가 뱉을 stress SCF 출력 둘 (111 · 110) 과 110 입계 이완의 출력 (진짜 입력 · 끝 좌표만 조금 옮김)
sys.path.insert(0, os.path.join(sys.argv[1], "tools", "wad"))
import gb_rigid_separation as g
repo, r110, base = sys.argv[1:4]
PP = "".join("     PseudoPot. # %d for %s read from file:\n     @PP@/%s\n" % (i + 1, el, f) for i, (el, f) in enumerate(
    [("Cl", "cl_pbe_v1.4.uspp.F.UPF"), ("Li", "li_pbe_v1.4.uspp.F.UPF"), ("P", "P.pbe-n-rrkjus_psl.1.0.0.UPF"), ("S", "s_pbe_v1.4.uspp.F.UPF")]))


def put(name, t, rows, **kw):
    o = g._fake_relax_out([e for e, _ in rows], cell=g._input_cell(t), init_pos=[p for _, p in rows], **kw)
    open(os.path.join(base, name), "w").write(o.replace("     Estimated max dynamical", PP + "     Estimated max dynamical", 1))


t = open(os.path.join(repo, "db/inputs/dem_req03_gb_stress_2026_12_23/111_0.45/01_stress_scf.in")).read()
put("stress111.fake", t, g._input_rows(t), steps=[(-3068.97, 0.001, 0.5)], bfgs=False, input_name="01_stress_scf.in")
t = open(os.path.join(repo, "db/inputs/dem_req03_gb_stress_2026_12_23/010_0.25/01_stress_scf.in")).read()
put("stress010.fake", t, g._input_rows(t), steps=[(-3068.95, 0.001, 0.5)], bfgs=False, input_name="01_stress_scf.in")
t = open(os.path.join(r110, "03_gb_relax.in")).read()
rows = g._input_rows(t)
fin = [(e, (p[0] + 0.004 * ((i % 5) - 2), p[1] - 0.003 * ((i % 3) - 1), p[2] + 0.002 * ((i % 7) - 3))) for i, (e, p) in enumerate(rows)]
put("gb110.fake", t, rows, steps=[(-4091.9, 0.03, 0.0), (-4092.0, 0.001, 0.0)], final_pos=[p for _, p in fin], mid_pos=[p for _, p in fin], input_name="03_gb_relax.in", stress=False)
put("stress110.fake", t, fin, steps=[(-4092.0, 0.001, 0.5)], bfgs=False, input_name="01_stress_scf.in")
PY
gc() { git -C "$1" -c user.name=t -c user.email=t@t add -A && git -C "$1" -c user.name=t -c user.email=t@t commit -q -m "$2"; }
SCR0=$(cat "$SCR"); WRP0=$(cat "$WRP"); COL0=$(cat "$COL"); WSHA=$(sha256sum < "$WRP" | cut -c1-64)
BLOCK=${SCR0//"$REAL_PP"/"$MOCK_PP"}; [ "$BLOCK" != "$SCR0" ] || { echo "⛔ PP 지문을 못 바꿔 끼웠다"; exit 2; }
grep -qF "$WSHA  tools/wad/run_gb_stress_after_ibb.sbatch" <<< "$SCR0" || { echo "⛔ 제출 스크립트의 핀이 지금 run_gb_stress_after_ibb.sbatch 와 다르다"; exit 2; }
echo old > "$B0/src/OLD"; git -C "$B0/src" init -q -b "$BR" && gc "$B0/src" old && rm "$B0/src/OLD" && gc "$B0/src" tip && git clone -q --bare "$B0/src" "$B0/origin.git" || exit 2
git -C "$B0/origin.git" config uploadpack.allowFilter true && git -C "$B0/origin.git" config uploadpack.allowAnySHA1InWant true || exit 2
OLD=$(git -C "$B0/src" rev-parse HEAD~1)

ok=0; bad=0; FAILED=""
want() { [ -z "${ONLY:-}" ] || grep -qw -- "$1" <<< "$ONLY"; }
chk() {
  local n=$1; shift
  if "$@"; then ok=$((ok+1)); [ -z "${VERBOSE:-}" ] || echo "  ✓ $n"; else
    bad=$((bad+1)); FAILED="$FAILED · $n"; echo "  ✗ $n"
    [ -z "${VERBOSE:-}" ] || tail -14 "$CUR/out.txt" | sed 's/^/      │ /'
  fi
}
relax_dir() {  # $1 = 만들 폴더 (…/ibb_jobs/<이름>) · $2 = PP 목록 — 회수된 111 이완을 '가리기 전' 꼴로 되돌린다 (홈 경로 · 영수증의 출력 지문)
  local d=$1 f; mkdir -p "$d"
  for f in 01_rigid_d08p00.in 02_rigid_d10p00.in 03_gb_relax.in 04_open_relax.in manifest.json R0.txt SHA256SUMS done.txt; do cp "$RAW/$f" "$d/"; done; cp "$2" "$d/PSEUDO_SHA256"
  sed "s#~/work/ibb_jobs/gbrlx111_412183/pseudo_local/#$(readlink -f "$d")/pseudo_local/#" "$RAW/03_gb_relax.out" > "$d/03_gb_relax.out"
  sed "s/^OUT_SHA256=.*/OUT_SHA256=$(sha256sum < "$d/03_gb_relax.out" | cut -c1-64)/" "$RAW/03_gb_relax.receipt" > "$d/03_gb_relax.receipt"
}
relax110() {  # 끝난 110 (ibb 의 꼴): 진짜 입력 · R0 · 봉인 + 가짜 입계 이완 출력과 영수증 · 열린 이완은 메모리로 죽었다고 둔다 (입계 이완만 끝났으면 되므로)
  local d=$JB/gbrlx110_436457 f; for f in 01_rigid_d08p00.in 02_rigid_d10p00.in 03_gb_relax.in 04_open_relax.in manifest.json R0.txt SHA256SUMS; do cp "$R110/$f" "$d/"; done; cp "$B0/pp" "$d/PSEUDO_SHA256"
  sed "s#@PP@#$(readlink -f "$d")/pseudo_local#" "$B0/gb110.fake" > "$d/03_gb_relax.out"; echo "RC=4 WALL_S=5" > "$d/done.txt"
  printf 'STEP=03_gb_relax\nRC=0\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' "$(sha256sum < "$d/03_gb_relax.in" | cut -c1-64)" "$MOCK_PP" "$(sha256sum < "$d/03_gb_relax.out" | cut -c1-64)" "$MOCK_PP" > "$d/03_gb_relax.receipt"
}
Q110='436457 rtx3090 RUNNING gbrlx110'; QR2='436627 rtx3090 PENDING gbrlx010r2'; QDEM='437001 rtx3090 RUNNING w1h h9'; QCPU='437002 cpu RUNNING dem_cpu'
mk_case() {  # $1 = 이름 · $2 = HOME 폴더 이름
  CUR=$T/$1; H=$CUR/${2:-home}; chmod -R u+w "$CUR" 2>/dev/null; rm -rf "$CUR"; mkdir -p "$H/work/ibb_jobs"
  cp -r "$B0/origin.git" "$CUR/origin.git"; git clone -q --filter=blob:none --no-checkout "file://$CUR/origin.git" "$H/work/Yonghoon-DEM-DFT" 2>/dev/null
  git -C "$H/work/Yonghoon-DEM-DFT" worktree add -q --detach "$H/work/wt_gbsep" "$OLD"      # 110 이 쓰는 폴더
  cp -r "$B0/pseudo" "$H/work/pseudo"; mkdir "$H/work/ibb_jobs/gbrlx110_436457"
  tk_install_qe "$H" "$CUR/bin" && tk_mock_slurm "$CUR/bin" "$CUR/mock"
  mkdir -p "$H/apps/miniforge3/envs/uma/bin"; printf '#!/bin/bash\nexec "%s" "$@"\n' "$(command -v python3)" > "$H/apps/miniforge3/envs/uma/bin/python"
  cat > "$CUR/bin/squeue" <<X
#!/bin/bash
[ -n "\${MOCK_SQ_RC:-}" ] && { echo "squeue: error" >&2; exit "\$MOCK_SQ_RC"; }
case " \$* " in *"%T %E"*) cat "$CUR/mock/dep" 2>/dev/null;; *" -o %T "*) cat "$CUR/mock/st" 2>/dev/null;; *) cat "$CUR/mock/queue";; esac
exit 0
X
  cat > "$CUR/bin/scontrol" <<X
#!/bin/bash
if [ "\$1" = update ]; then
  printf '%s\n' "\$*" >> "$CUR/mock/scontrol_calls"; [ "\${MOCK_SC_FAIL:-0}" = 1 ] && { echo "scontrol: error: Job dependency problem" >&2; exit 1; }
  d=\${3#Dependency=afterany:}; [ "\${MOCK_SC_KEEP:-0}" = 1 ] && d=436457; o=""; for j in \${d//:/ }; do o="\$o,afterany:\$j(unfulfilled)"; done; echo "PENDING \${o#,}" > "$CUR/mock/dep"; exit 0
fi
[ -n "\${MOCK_RES:-}" ] && printf "%s\\n" "\$MOCK_RES" || echo "No reservations in the system"
X
  cat > "$CUR/bin/sbatch" <<X
#!/bin/bash
n=\$(( \$(wc -l < "$CUR/mock/sbatch_calls") + 1 ))
[ "\${MOCK_SB_FAIL_AT:-0}" = "\$n" ] && { echo "sbatch: error: fake failure" >&2; exit 1; }
printf '%s\n' "\$*" >> "$CUR/mock/sbatch_calls"; printf '%s\0' "\$@" > "$CUR/mock/sbatch_argv.\$n"
[ "\${MOCK_SB_BAD_AT:-0}" = "\$n" ] && { echo "Submitted batch job 5"; exit 0; }
echo "\$((510000 + n))\${MOCK_SB_TAIL:-}"
X
  [ -z "${S2_PY:-}" ] || ln -s "$S2_PY" "$CUR/bin/python3"      # 로그인 노드의 옛 파이썬으로 보기 (S2_PY=<python3.6> · S2_LC=LC_ALL=C)
  chmod +x "$CUR/bin"/{squeue,scontrol,sbatch} "$H/apps/miniforge3/envs/uma/bin/python"; : > "$CUR/mock/scontrol_calls"
  printf '%s\n' "$Q110" "$QR2" "$QCPU" "$QDEM" > "$CUR/mock/queue"
  PTH="$CUR/bin:/usr/local/bin:/usr/bin:/bin"; LD=$TK_LD; W=$H/work/gbstress_tools; JB=$H/work/ibb_jobs
  cat > "$H/apps/qe-7.4.1-gpu/bin/pw.x.sh" <<X
f=\$4; n=\$(basename "\$f" .in); echo "\$n \$ESPRESSO_PSEUDO \$OMP_NUM_THREADS" >> "$CUR/pw.log"; o=\$(sed -n "s/^    outdir      = '\(.*\)'\$/\1/p" "\$f"); mkdir -p "\$o"; echo x > "\$o/wfc"
printf '0, 9100\n' >> gpumem.csv; k=111; grep -qE "nat *= *208" "\$f" && k=110; cmp -s "\$f" "$REPO/$I/010_0.25/01_stress_scf.in" && k=010; sed "s#@PP@#\$ESPRESSO_PSEUDO#" "$B0/stress\$k.fake"
X
}
paste() {  # $1 = 스크립트 글 (기본 = 진짜)
  printf '%s\n' "${1:-$BLOCK}" > "$CUR/s.sh"
  local -a xe=(); [ "$LD" = unset ] || xe+=(LD_LIBRARY_PATH="$LD")
  ( cd "$H" && env -i HOME="$H" USER=tester PATH="$PTH" LANG=C.UTF-8 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 PYTHONDONTWRITEBYTECODE=1 SQ_WAIT=0 \
      MOCK_SQ_RC="${MOCK_SQ_RC:-}" MOCK_SI_RC="${MOCK_SI_RC:-}" MOCK_SI_EMPTY="${MOCK_SI_EMPTY:-0}" MOCK_SI_OUT="${MOCK_SI_OUT:-}" MOCK_RES="${MOCK_RES:-}" MOCK_SC_FAIL="${MOCK_SC_FAIL:-0}" MOCK_SC_KEEP="${MOCK_SC_KEEP:-0}" \
      MOCK_SB_FAIL_AT="${MOCK_SB_FAIL_AT:-0}" MOCK_SB_BAD_AT="${MOCK_SB_BAD_AT:-0}" MOCK_SB_TAIL="${MOCK_SB_TAIL:-}" \
      ${xe[@]+"${xe[@]}"} ${S2_LC:+"$S2_LC"} ${ACCTV:+ACCT="$ACCTV"} bash --norc --noprofile "$CUR/s.sh" ) > "$CUR/out.txt" 2>&1
  RC=$?
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
nsb() { wc -l < "$CUR/mock/sbatch_calls" | tr -d ' '; }
nsc() { wc -l < "$CUR/mock/scontrol_calls" | tr -d ' '; }
refused() { [ "$RC" -ne 0 ] && has "⛔ 멈췄다 — 내지 않았다" && ! has "✅" && [ "$(nsb)" = 0 ] && [ "$(nsc)" = 0 ] && has "$1"; }
part() { [ "$RC" = 12 ] && has "이미 낸 잡이 있다: $2 ·" && has "다시 붙여넣지 말고" && ! has "✅" && [ "$(nsb)" = "$3" ] && has "$1"; }   # 일부만 낸 꼴 — $1 = 까닭 · $2 = 낸 잡 · $3 = sbatch 수
good() {  # $1 = 시간 · $2 = 앞 잡 조각 (빈칸 = 없음) · $3 = 010r2 의 새 앞 잡 (빈칸 = 안 옮김) · $4 = -A 조각 — 인자를 글자 그대로 본다
  local E="REPO=$W,HOME=$H,PATH=$PTH,LD_LIBRARY_PATH=$LD,EXPECTED_PP_SUMS_SHA256=$MOCK_PP" a="--parsable ${4:-}-J" b; b="--no-requeue --output=$JB/%x_%j.log --gres=gpu:rtx3090:"
  printf '%s\n' "$a gbstr110 ${b}4 -c 16 --mem=64G -t $1 ${2:+--dependency=$2 }--export=NGPU=4,FROM=$JB/gbrlx110_436457,KEY=110_0.47,PYX=$H/apps/miniforge3/envs/uma/bin/python,$E $W/tools/wad/run_gb_stress_after_ibb.sbatch" \
    "$a gbstr111 ${b}3 -c 12 --mem=64G -t $1 ${2:+--dependency=$2 }--export=NGPU=3,SRC=$W/$I/111_0.45,EXPECTED_SUMS_SHA256=$(sha256sum < "$REPO/$I/111_0.45/SHA256SUMS" | cut -c1-64),$E $W/tools/wad/run_gb_relax_ibb.sbatch" \
    "$a gbstr010 ${b}3 -c 12 --mem=64G -t $1 ${2:+--dependency=$2 }--export=NGPU=3,SRC=$W/$I/010_0.25,EXPECTED_SUMS_SHA256=$(sha256sum < "$REPO/$I/010_0.25/SHA256SUMS" | cut -c1-64),$E $W/tools/wad/run_gb_relax_ibb.sbatch" > "$CUR/want"
  { [ -z "${3:-}" ] || echo "update JobId=436627 Dependency=$3"; } > "$CUR/want_sc"
  [ "$RC" = 0 ] && has "✅ 냈다 — gbstr110(510001) gbstr111(510002) gbstr010(510003)." && ! has "⛔" && cmp -s "$CUR/want" "$CUR/mock/sbatch_calls" && cmp -s "$CUR/want_sc" "$CUR/mock/scontrol_calls"
}
D7=7-00:00:00; A110=afterany:436457; N3=510001:510002:510003
edit_origin() {  # $1 = 사본에서 돌릴 명령 — origin 끝 판을 고친다
  git clone -q "$CUR/origin.git" "$CUR/ed" && ( cd "$CUR/ed" && eval "$1" ) && gc "$CUR/ed" ed && git -C "$CUR/ed" push -q origin "$BR"
}

c01() { mk_case c01; local b; b=$(git -C "$H/work/wt_gbsep" rev-parse HEAD); paste "${1:-}"
  chk "c01 110 이 돌고 010r2 가 기다린다 — 셋 다 110 뒤 (인자 그대로 · 네 장 · 세 장 · 세 장) · 010r2 는 넷 다음" good $D7 $A110 $A110:$N3
  chk "c01 받은 파일 수 · 110 폴더와 임시 가지는 그대로" bash -c '[ "$(cd "$1" && find . -type f | wc -l)" = 16 ] && [ "$(git -C "$2" rev-parse HEAD)" = "$3" ] && [ -z "$(git -C "$2" status --porcelain)" ] && [ -z "$(git -C "$2" for-each-ref refs/gbfetch)" ]' _ "$W" "$H/work/wt_gbsep" "$b"
  chk "c01 화면 — 도는 GPU 잡 (CPU 잡은 안 센다) · 기다리는 잡 · 차례 · 감시 줄 · 홈 경로 없음" bash -c 'grep -qxF "  · 지금 도는 GPU 잡: gbrlx110(436457) w1h h9(437001)" "$1" && grep -qxF "  · 기다리는 GPU 잡: gbrlx010r2(436627)" "$1" && grep -qF "결정 active" "$1" && grep -qF "010r2 (잡 436627) 는 이제 gbstr110(510001) gbstr111(510002) gbstr010(510003) 다음이다" "$1" && grep -qF "watch_qe_chain_ibb.sh 510001" "$1" && ! grep -qF "$2" "$1"' _ "$CUR/out.txt" "$H"; }
c02() { mk_case c02; printf '%s\n' "$QR2" "$QDEM" > "$CUR/mock/queue"; echo "RC=0 WALL_S=5" > "$JB/gbrlx110_436457/done.txt"; paste "${1:-}"
  chk "c02 110 이 끝났으면 앞 잡 없이 낸다 · 010r2 는 셋 다음" good $D7 "" afterany:$N3
  mk_case c02b; printf '%s\n' "$QR2" > "$CUR/mock/queue"; paste "${1:-}"; chk "c02b 110 이 큐에도 없고 끝난 기록도 없다" refused "끝난 기록 (done.txt) 도 없다"
  mk_case c02c; rmdir "$JB/gbrlx110_436457"; paste "${1:-}"; chk "c02c 110 의 잡 폴더가 없다" refused "110 의 잡 폴더"
  mk_case c02d; printf '%s\n' "436457 rtx3090 COMPLETING gbrlx110" "$QR2" > "$CUR/mock/queue"; paste "${1:-}"; chk "c02d 110 이 끝나는 중이면 아직 앞 잡으로 건다" good $D7 $A110 $A110:$N3; }
c03() { mk_case c03; printf '%s\n' "$Q110" > "$CUR/mock/queue"; paste "${1:-}"; chk "c03 010r2 가 큐에 없으면 옮기지 않고 낸다" good $D7 $A110 ""
  mk_case c03b; printf '%s\n' "$QDEM" "436627 rtx3090 RUNNING gbrlx010r2" > "$CUR/mock/queue"; echo "RC=0 WALL_S=5" > "$JB/gbrlx110_436457/done.txt"; paste "${1:-}"; chk "c03b 010r2 가 이미 돌면 안 낸다" refused "010r2 (잡 436627) 가 이미 RUNNING 다"; }
c04() { mk_case c04; printf '%s\n' "$Q110" "$QR2" "510000 rtx3090 PENDING gbstr111" > "$CUR/mock/queue"; paste "${1:-}"; chk "c04 하나라도 이미 걸려 있으면 안 낸다" refused "gbstr111 이 이미 큐에 있다 (잡 510000 · PENDING)"; }
c05() { mk_case c05; mkdir "$JB/gbstr010_5"; paste "${1:-}"; chk "c05 이미 돈 폴더가 있으면 안 낸다" refused "이미 돈 폴더가 있다"; }
c06() { mk_case c06; MOCK_SQ_RC=1 paste "${1:-}"; chk "c06 squeue 실패" refused "squeue 조회 실패"; chk "c06 아무것도 안 만듦" [ ! -e "$W" ]; }
c07() { mk_case c07; MOCK_SI_OUT=infinite paste "${1:-}"; chk "c07 한도 없는 파티션이어도 7 일" good $D7 $A110 $A110:$N3
  mk_case c07d; MOCK_SI_OUT=3-00:00:00 paste "${1:-}"; chk "c07d 파티션이 7 일보다 짧으면 파티션 한도" good 3-00:00:00 $A110 $A110:$N3
  mk_case c07f; MOCK_SI_OUT=7-00:00:00 paste "${1:-}"; chk "c07f 파티션이 꼭 7 일" good $D7 $A110 $A110:$N3
  mk_case c07b; MOCK_SI_OUT=23:59:59 paste "${1:-}"; chk "c07b 하루보다 짧은 파티션" refused "하루보다 짧다"
  mk_case c07c; MOCK_SI_OUT=$'14-00:00:00\n7-00:00:00' paste "${1:-}"; chk "c07c 한도가 두 가지" refused "시간 한도를 못 읽거나"
  mk_case c07e; MOCK_SI_RC=1 paste "${1:-}"; chk "c07e sinfo 실패" refused "시간 한도를 못"; }
c08() { mk_case c08 "ho,me"; paste "${1:-}"; chk "c08 HOME 에 쉼표" refused "쉼표가 있다 ( HOME"
  mk_case c08c; LD="$LD:/a,b"; paste "${1:-}"; chk "c08c LD_LIBRARY_PATH 에 쉼표" refused "쉼표가 있다 ( LD_LIBRARY_PATH )"; }
c09() { mk_case c09; LD="$H/apps/fakecuda/lib"; paste "${1:-}"; chk "c09 MPI 라이브러리를 못 찾음" refused "$TK_MPI_SO"
  mk_case c09b; rm "$H/apps/qe-7.4.1-gpu/bin/pw.x"; paste "${1:-}"; chk "c09b pw.x 없음" refused "ldd 가 pw.x 를 못 읽는다"
  mk_case c09c; tk_install_qe "$H" "$CUR/bin" drv; paste "${1:-}"; chk "c09c GPU 드라이버만 없는 것은 봐준다 (로그인 노드)" good $D7 $A110 $A110:$N3
  mk_case c09d; tk_install_qe "$H" "$CUR/bin" nompi; paste "${1:-}"; chk "c09d libmpi 가 링크 안 된 pw.x" refused "libmpi 가 안 풀린다"
  mk_case c09e; rm "$H/apps/miniforge3/envs/uma/bin/python"; paste "${1:-}"; chk "c09e 입력을 만들 python 이 없다" refused "python (3.8 이상"
  mk_case c09f; printf '#!/bin/bash\nexit 1\n' > "$H/apps/miniforge3/envs/uma/bin/python"; paste "${1:-}"; chk "c09f python 이 옛 판이다" refused "python (3.8 이상"; }
c10() { mk_case c10; mkdir -p "$W/tools/wad"; echo old > "$W/tools/wad/run_gb_relax_ibb.sbatch"; paste "${1:-}"; chk "c10 옛 파일이 있으면 새 판으로 덮는다" good $D7 $A110 $A110:$N3
  mk_case c10b; echo x > "$W"; paste "${1:-}"; chk "c10b 그 자리에 파일이 있다" refused "폴더가 아니다"
  mk_case c10c; rm -rf "$CUR/origin.git"; paste "${1:-}"; chk "c10c 가져오기 실패" refused "못 받았다"
  mk_case c10d; edit_origin 'git rm -q tools/electronic/watch_qe_chain_ibb.sh'; paste "${1:-}"; chk "c10d 가지에 파일이 없다" refused "파일을 못 풀었다"
  mk_case c10e; mkdir "$CUR/gb"; printf '#!/bin/bash\ncase " $* " in *" archive "*) "%s" "$@"; exit 1;; esac\nexec "%s" "$@"\n' "$(command -v git)" "$(command -v git)" > "$CUR/gb/git"; chmod +x "$CUR/gb/git"; PTH="$CUR/gb:$PTH"; paste "${1:-}"
  chk "c10e 받는 도중 git 이 실패 (받은 글은 온전해 보여도)" refused "파일을 못 풀었다"; }
c11() { local f; for f in tools/wad/run_gb_relax_ibb.sbatch tools/wad/run_gb_stress_after_ibb.sbatch tools/wad/gb_rigid_separation.py tools/lib/qe_gpu_runtime.sh "$I"/{111_0.45,010_0.25}/{SHA256SUMS,PSEUDO_SHA256}; do
    mk_case c11; edit_origin "echo '# x' >> $f"; paste "${1:-}"; chk "c11 검토한 판이 아니다 — ${f##*/wad/}" refused "sha256 이 다르다"; done
  mk_case c11b; edit_origin "echo '! x' >> $I/010_0.25/01_stress_scf.in"; paste "${1:-}"; chk "c11b 입력 하나가 봉인과 다르다" refused "입력 010_0.25 이 봉인과 다르다"
  mk_case c11c; mkdir -p "$W/$I/111_0.45"; echo x > "$W/$I/111_0.45/02_other.in"; paste "${1:-}"; chk "c11c 입력 폴더에 다른 단계가 남아 있다" refused "다른 단계가 섞여 있다"
  mk_case c11d; echo x >> "$H/work/pseudo/s_pbe_v1.4.uspp.F.UPF"; paste "${1:-}"; chk "c11d 공용 UPF 가 바뀌었다" refused "UPF 가 목록과 다르다"
  mk_case c11e; edit_origin 'python3 - db/governance/decisions.json <<"P"
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8")); d["decisions"][1]["decision_state"] = "proposed"; json.dump(d, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False)
P'; paste "${1:-}"; chk "c11e 결정이 active 가 아니다" refused "active 가 아니다 (proposed)"
  mk_case c11f; edit_origin 'printf "{}" > db/governance/decisions.json'; paste "${1:-}"; chk "c11f 원장을 못 읽는다" refused "active 가 아니다 (?)"; }
c12() { mk_case c12; MOCK_SB_FAIL_AT=1 paste "${1:-}"; chk "c12 첫 잡부터 거절" refused "gbstr110 — sbatch 가 거절했다"; paste "${1:-}"; chk "c12 그 뒤 다시 붙이면 낸다" good $D7 $A110 $A110:$N3
  mk_case c12b; MOCK_SB_FAIL_AT=2 paste "${1:-}"; chk "c12b 둘째에서 거절 — 이미 낸 것을 말하고 다시 붙이지 말라 · 010r2 는 안 건드림" part "gbstr111 — sbatch 가 거절했다" "gbstr110(510001)" 1; chk "c12b 010r2 그대로" [ "$(nsc)" = 0 ]
  mk_case c12c; MOCK_SB_BAD_AT=3 paste "${1:-}"; chk "c12c 셋째 응답이 이상하다 — 모른다고 말한다" part "접수됐는지 모른다" "gbstr110(510001) gbstr111(510002) gbstr010(?)" 3
  mk_case c12d; MOCK_SB_TAIL=";ibb" paste "${1:-}"; chk "c12d '번호;클러스터' 꼴은 번호만" good $D7 $A110 $A110:$N3; }
c13() { mk_case c13; MOCK_SC_FAIL=1 paste "${1:-}"; chk "c13 010r2 의 차례를 못 바꿨다" part "010r2 의 차례를 못 바꿨다" "gbstr110(510001) gbstr111(510002) gbstr010(510003)" 3
  mk_case c13b; MOCK_SC_KEEP=1 paste "${1:-}"; chk "c13b 바꿨다는데 큐에 안 보인다" part "앞 잡에 이 셋이 안 보인다" "gbstr110(510001) gbstr111(510002) gbstr010(510003)" 3
  mk_case c13c; MOCK_RES="ReservationName=maint StartTime=2027-01-02T09:00:00 EndTime=2027-01-03T09:00:00 Duration=1-00:00:00 Nodes=gpu[02-03] NodeCnt=2" paste "${1:-}"; chk "c13c 예약이 있으면 보여 준다 (그래도 낸다)" bash -c 'grep -qF "예약이 있다" "$1" && grep -qF "StartTime=2027-01-02" "$1" && grep -q "✅" "$1"' _ "$CUR/out.txt"; }
c14() { mk_case c14; ACCTV=proj paste "${1:-}"; chk "c14 ACCT 를 주면 셋 다 -A 로 넘긴다" good $D7 $A110 $A110:$N3 "-A proj "; }
c15() { mk_case c15; mkdir -p "$CUR/nb"; for x in "$CUR/bin"/*; do ln -s "$x" "$CUR/nb/"; done; rm "$CUR/nb/sbatch"; PTH="$CUR/nb:/usr/bin:/bin"; paste "${1:-}"; chk "c15 sbatch 가 없는 곳 (다른 기계) 이면 바로 멈춤" refused "sbatch 가 없다"; }

# ── 실제로 돌려 본다 ─────────────────────────────────────────────────────────────────────────────────
jobrun() { ( cd "$H" && tk_run_job "$CUR/mock/sbatch_argv.$1" "$2" "$CUR/run.log" ); RC=$?; }   # $1 = 몇째 제출 · $2 = 잡 번호
halted() { [ "$RC" = "$2" ] && [ ! -e "$CUR/pw.log" ] && grep -qF -- "$1" "$3/STOPPED.txt" && grep -qx "RC=$2 WALL_S=0" "$3/done.txt" && { [ -z "${4:-}" ] || grep -qF -- "$4" "$CUR/run.log"; }; }   # $1 = 까닭 · $2 = 끝 코드 · $3 = 잡 폴더 · $4 = 잡 로그의 말
c16() {  # 110 몫: 끝난 110 (진짜 입력 · 가짜 출력) → 스스로 입력을 만들고 → 실제 실행기 네 장
  mk_case c16; paste "${1:-}"; [ "$RC" = 0 ] || { chk "c16 제출" false; return; }
  relax110; jobrun 1 510001; local J=$JB/gbstr110_510001 X=$JB/input_gbstr110_510001/$I/110_0.47 V=$CUR/v
  chk "c16 끝까지 — rc 0 · SCF 하나 · 네 장 · 임시 폴더 정리" bash -c '[ "$1" = 0 ] && grep -q "^RC=0 " "$2/done.txt" && [ ! -e "$2/STOPPED.txt" ] && [ "$(cut -d" " -f1 "$3")" = 01_stress_scf ] && [ "$(cut -d" " -f2 "$3")" = "$(readlink -f "$2")/pseudo_local" ] && grep -q "^NGPU=4 " "$2/node.txt" && grep -q "^NGPU=4 PER_CARD_GB=19.76 LIMIT_GB=23 RESULT=통과" "$2/r0_gate.txt" && ! ls -d "$2"/tmp_* 2>/dev/null' _ "$RC" "$J" "$CUR/pw.log"
  mkdir -p "$V/tools/wad" "$V/$Q"; cp "$REPO/tools/wad/gb_rigid_separation.py" "$V/tools/wad/"; cp -r "$JB/gbrlx110_436457" "$V/$Q/"; sed -i "s#$(readlink -f "$H")/#~/#" "$V/$Q/gbrlx110_436457/03_gb_relax.out"   # 회수된 뒤의 저장소
  python3 -B "$V/tools/wad/gb_rigid_separation.py" prepare --stress --from "$V/$Q/gbrlx110_436457" --out "$V/$I/110_0.47" > "$CUR/prep.txt" 2>&1
  chk "c16 만든 입력 폴더 = 회수한 뒤 저장소에서 만드는 폴더 (다섯 파일 다 글자까지)" bash -c 'diff -r "$1" "$2" && [ "$(ls "$1" | wc -l)" = 5 ] && grep -q "nat *= *208" "$1/01_stress_scf.in"' _ "$X" "$V/$I/110_0.47"
  chk "c16 잡 폴더의 봉인 = 만든 봉인 · 앞 잡 폴더는 그대로" bash -c 'cmp -s "$1/SHA256SUMS" "$2/SHA256SUMS" && [ "$(ls "$3" | wc -l)" = 11 ]' _ "$J" "$X" "$JB/gbrlx110_436457"
  mkdir -p "$CUR/w"; printf '#!/bin/bash\nexit 0\n' > "$CUR/w/squeue"; printf '#!/bin/bash\necho "COMPLETED 0-01:12:34 0:0"\n' > "$CUR/w/sacct"; chmod +x "$CUR/w/"*
  env -i PATH="$CUR/w:/usr/bin:/bin" HOME="$H" LANG=C.UTF-8 KIND="R4 응력" VERDICT=none bash "$W/tools/electronic/watch_qe_chain_ibb.sh" 510001 > "$CUR/watch.txt" 2>&1
  chk "c16 감시 화면이 이 잡을 읽는다" bash -c 'grep -q "잡 510001" "$1" && grep -q "01_stress_scf" "$1" && grep -q "판정   없음" "$1" && ! grep -q "⛔" "$1"' _ "$CUR/watch.txt"
  [ "${SHOW:-0}" = 1 ] && sed 's/^/    │ /' "$CUR/watch.txt"
  : > "$CUR/mock/sbatch_calls"; printf '%s\n' "$QR2" > "$CUR/mock/queue"; : > "$CUR/mock/scontrol_calls"; paste "${1:-}"; chk "c16 돌고 난 뒤 또 붙이면 안 낸다" refused "이미 돈 폴더가 있다"; }
c17() {  # 111 몫: 봉인 입력 → 실제 실행기 → 회수 꼴 (홈 가림 · 증명) → 판독 도구의 R4 관문 (값은 안 찍는다)
  mk_case c17; paste "${1:-}"; [ "$RC" = 0 ] || { chk "c17 제출" false; return; }
  jobrun 2 510002; local J=$JB/gbstr111_510002 V=$CUR/v
  chk "c17 끝까지 — rc 0 · SCF 하나" bash -c '[ "$1" = 0 ] && grep -q "^RC=0 " "$2/done.txt" && [ "$(cut -d" " -f1 "$3")" = 01_stress_scf ]' _ "$RC" "$J" "$CUR/pw.log"
  mkdir -p "$V/tools/wad" "$V/$Q"; cp "$REPO"/tools/wad/gb_*.py "$V/tools/wad/"; cp -r "$RAW" "$V/$Q/"; mkdir "$V/$Q/gbstr111_510002"
  python3 -B - "$J" "$V/$Q/gbstr111_510002" "$H" "$REPO/$I/111_0.45/PSEUDO_SHA256" "$V/$Q/gbrlx111_412183" > "$CUR/read.txt" 2>&1 <<'PY'
import hashlib, os, re, sys
j, d, home, realpp, rx = sys.argv[1:6]
h = lambda b: hashlib.sha256(b).hexdigest()
pp = open(realpp, "rb").read()                                    # 가짜 PP 목록을 정본으로 되돌린다 (시험용 UPF 라 목록만 다르다)
for n in os.listdir(j):
    p = os.path.join(j, n)
    if os.path.isfile(p):
        b = open(p, "rb").read().replace(os.path.realpath(home).encode(), b"~").replace(home.encode(), b"~")
        open(os.path.join(d, n), "wb").write(pp if n == "PSEUDO_SHA256" else b)
raw, red = open(os.path.join(j, "01_stress_scf.out"), "rb").read(), open(os.path.join(d, "01_stress_scf.out"), "rb").read()
r = open(os.path.join(d, "01_stress_scf.receipt")).read(); assert "OUT_SHA256=" + h(raw) in r
open(os.path.join(d, "01_stress_scf.receipt"), "w").write(re.sub("PP_SHA256=.*", "PP_SHA256=" + h(pp), r))
open(os.path.join(d, "redaction_proof.txt"), "w").write("SCHEMA=gb_relax redaction-proof v1\nJOB=510002 gbstr111\nBOUND 01_stress_scf.receipt OUT_SHA256 01_stress_scf.out raw=%s red=%s\n" % (h(raw), h(red)))
raws = "".join("%s  %s\n" % (h(open(os.path.join(d, n), "rb").read()), n) for n in sorted(os.listdir(d)))
open(os.path.join(d, "RAW_SHA256SUMS"), "w").write(raws)
sys.path.insert(0, os.path.join(os.path.dirname(d), "../../../tools/wad"))
import gb_rigid_separation as g
rep = g.read_relax(rx, stress_dir=d)
q = rep["gates"]["R4_pressure"]
print("R4", q.get("pass"), q.get("state"), q.get("note", ""), (q.get("runner_receipt") or {}).get("note", ""))
PY
  chk "c17 판독 도구의 R4 관문이 이 폴더를 받는다 (통과)" bash -c 'grep -q "^R4 True 통과" "$1"' _ "$CUR/read.txt"; [ -z "${VERBOSE:-}" ] || tail -3 "$CUR/read.txt" | cut -c1-300; }
wrap() {  # $1 = 스크립트 글 · $2 = 앞 잡 폴더 이름 · $3 = KEY — 제출 스크립트 없이 110 몫의 잡만 돌린다
  mkdir -p "$W/tools/wad" "$W/tools/lib"; cp "$REPO"/tools/wad/{run_gb_relax_ibb.sbatch,gb_rigid_separation.py} "$W/tools/wad/"; cp "$REPO/tools/lib/qe_gpu_runtime.sh" "$W/tools/lib/"; printf '%s\n' "${1:-$WRP0}" > "$W/tools/wad/w.sbatch"; ${PRE:-true}
  ( cd "$H" && env -i HOME="$H" PATH="$PTH" LD_LIBRARY_PATH="$LD" SLURM_JOB_NAME=gbstr110 SLURM_JOB_ID=510001 SLURM_JOB_GPUS="$(seq -s, 1 "${NG:-4}")" SLURM_CPUS_PER_TASK=16 NGPU="${NG:-4}" FROM="$JB/$2" KEY="$3" REPO="$W" EXPECTED_PP_SUMS_SHA256="$MOCK_PP" ${PYV:+PYX="$PYV"} \
      bash "$W/tools/wad/w.sbatch" ) > "$CUR/run.log" 2>&1; RC=$?; JJ=$JB/gbstr110_510001; }
c18() {  # 답을 아는 시험: 진짜 111 이완에서 만든 폴더 = 저장소의 봉인된 폴더 (진짜 PP 목록으로 · 실행은 시험용 UPF 라 PP 검사에서 멈춘다)
  mk_case c18; relax_dir "$JB/gbrlx111_412183" "$RAW/PSEUDO_SHA256"; NG=3 wrap "${1:-}" gbrlx111_412183 111_0.45
  chk "c18 잡이 만든 입력 폴더 = 저장소의 봉인된 폴더 (다섯 파일 다 글자까지)" diff -r "$JB/input_gbstr110_510001/$I/111_0.45" "$REPO/$I/111_0.45"
  chk "c18 PP 목록이 검토한 것과 다르면 실행기가 멈춘다" bash -c '[ "$1" = 3 ] && grep -q "PSEUDO_SHA256" "$2/STOPPED.txt" && [ ! -e "$3" ]' _ "$RC" "$JJ" "$CUR/pw.log"
  mk_case c18b; relax_dir "$JB/gbrlx111_412183" "$B0/pp"; wrap "${1:-}" gbrlx111_412183 111_0.45
  chk "c18b 그 장 수의 메모리 어림이 없으면 실행기가 시작하지 않는다" bash -c '[ "$1" = 5 ] && grep -q "R0 식없음 — NGPU=4" "$2/STOPPED.txt" && [ ! -e "$3" ]' _ "$RC" "$JJ" "$CUR/pw.log"; }
c19() {  # 앞 잡이 쓸 수 없는 꼴 — 몇 초 만에 끝나고 까닭을 남긴다 (SUB = 그 줄만)
  local d w=${1:-} n X="gbrlx110_436457 110_0.47" bad3="영수증이 입력 · 출력과 안 맞는다"
  s1() { [ -z "${SUB:-}" ] || [ "$SUB" = "$1" ] || return 1; mk_case "$1"; relax_dir "$JB/gbrlx110_436457" "$B0/pp"; d=$JB/gbrlx110_436457; }
  reseal() { sed -i "s/^OUT_SHA256=.*/OUT_SHA256=$(sha256sum < "$d/03_gb_relax.out" | cut -c1-64)/" "$d/03_gb_relax.receipt"; }
  s1 c19a && { rm "$d/done.txt"; wrap "$w" $X; chk "c19a 앞 잡이 끝난 기록이 없다" halted "앞 잡이 끝난 기록이 없다" 4 "$JJ"; }
  s1 c19b && { rm "$d/03_gb_relax.receipt"; wrap "$w" $X; chk "c19b 입계 이완의 영수증이 없다 (안 끝났다)" halted "만들 수 없다" 4 "$JJ" "⛔ 03_gb_relax.receipt 이 없다"; }
  s1 c19c && { echo "     x" >> "$d/03_gb_relax.out"; wrap "$w" $X; chk "c19c 출력이 영수증과 다르다" halted "만들 수 없다" 4 "$JJ" "$bad3"; }
  s1 c19d && { sed -i 's/^RC=0/RC=4/' "$d/03_gb_relax.receipt"; wrap "$w" $X; chk "c19d 영수증이 실패로 적혔다" halted "만들 수 없다" 4 "$JJ" "$bad3"; }
  s1 c19e && { echo x > "$d/03_gb_relax.tainted"; wrap "$w" $X; chk "c19e 오염 표지가 있다" halted "만들 수 없다" 4 "$JJ" "오염 표지가 있다"; }
  s1 c19f && { echo "     read ~ from $H/work" >> "$d/03_gb_relax.out"; reseal; wrap "$w" $X; chk "c19f PP 말고 다른 자리에 홈 경로" halted "만들 수 없다" 4 "$JJ" "다른 자리에도 홈 경로가 있다"; }
  s1 c19g && { sed -i 's#^     .*pseudo_local/li_pbe#     /else/pseudo_local/li_pbe#' "$d/03_gb_relax.out"; reseal; wrap "$w" $X; chk "c19g PP 하나를 다른 폴더에서 읽었다" halted "만들 수 없다" 4 "$JJ" "PP 경로 3 곳 ≠ PP 4 개"; }
  s1 c19h && { sed -i 's/^ATOMIC_SPECIES/ATOMIC_SPECIES /' "$d/03_gb_relax.in"; wrap "$w" $X; chk "c19h 입력이 영수증과 다르다" halted "만들 수 없다" 4 "$JJ" "$bad3"; }
  s1 c19i && { echo "# x" >> "$d/R0.txt"; wrap "$w" $X; chk "c19i 앞 잡의 봉인이 깨졌다 — 입력 만들기 도구가 거부" halted "prepare --stress 가 거부했다" 4 "$JJ" "봉인 불일치"; }
  s1 c19j && { mkdir "$JB/input_gbstr110_510001"; wrap "$w" $X; chk "c19j 입력을 만들 자리가 이미 있다" halted "이미 있다" 2 "$JJ"; }
  s1 c19k && { PYV=/bin/false wrap "$w" $X; chk "c19k python 이 없다" halted "python 3.8 이상이 없다" 2 "$JJ"; }
  ed1() { echo "# x" >> "$W/tools/wad/gb_rigid_separation.py"; }; ed2() { echo "# x" >> "$W/tools/wad/run_gb_relax_ibb.sbatch"; }
  s1 c19l && { PRE=ed1 wrap "$w" $X; chk "c19l 기다리는 사이 도구가 바뀌었다" halted "도구가 검토한 판이 아니다" 3 "$JJ"; }
  s1 c19m && { PRE=ed2 wrap "$w" $X; chk "c19m 기다리는 사이 실행기가 바뀌었다" halted "실행기가 검토한 판이 아니다" 3 "$JJ"; }
  s1 c19n && { d=$JB/gbrlx010r1_433743; mkdir -p "$d"; cp "$REPO/$Q/gbrlx010r1_433743"/{manifest.json,done.txt,SHA256SUMS,PSEUDO_SHA256} "$d/"; wrap "$w" gbrlx010r1_433743 010_0.25; chk "c19n 입계 이완이 그 잡에서 돌지 않았다 (이어받은 폴더)" halted "만들 수 없다" 4 "$JJ" "이 잡에서 돌지 않았다"; }
  s1 c19o && { sed -i 's/^STEP=.*/STEP=04_open_relax/' "$d/03_gb_relax.receipt"; wrap "$w" $X; chk "c19o 다른 단계의 영수증이다" halted "만들 수 없다" 4 "$JJ" "$bad3"; }
  return 0; }
c20() {  # 문서의 '붙일 줄' 그대로 — 스크립트를 가지에서 받아 지문을 보고 돌린다 (지문만 시험판 것으로 바꿔 끼운다)
  local L N S; L=$(awk '/^```bash$/ { f = 1; next } /^```$/ { exit } f' "$DOC"); mk_case c20; printf '%s\n' "${1:-$BLOCK}" > "$CUR/v.sh"; export CUR_S=$CUR/v.sh; edit_origin 'cp "$CUR_S" tools/wad/submit_gbstress_ibb.sh'; N=$(sha256sum < "$CUR_S" | cut -c1-64); S=$(sha256sum < "$SCR" | cut -c1-64)
  [ "$(printf '%s\n' "$L" | wc -l)" = 1 ] && [ "$(grep -o "$S" <<< "$L" | wc -l)" = 1 ] || { chk "c20 붙일 줄이 한 줄이고 지금 스크립트의 지문을 담고 있다" false; return; }
  line() { ( cd "$H" && env -i HOME="$H" USER=tester PATH="$PTH" LD_LIBRARY_PATH="$LD" LANG=C.UTF-8 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 PYTHONDONTWRITEBYTECODE=1 SQ_WAIT=0 bash --norc --noprofile -c "$1" ) > "$CUR/out.txt" 2>&1; RC=$?; }
  line "$L"; chk "c20 지문이 다르면 내지 않는다" bash -c '[ "$1" -ne 0 ] && [ "$2" = 0 ] && grep -qF "지문이 다르다 — 내지 않았다" "$3" && ! grep -q "== ①" "$3"' _ "$RC" "$(nsb)" "$CUR/out.txt"
  line "${L/$S/$N}"; chk "c20 문서의 붙일 줄로 제출까지" good $D7 $A110 $A110:$N3; }
c21() {  # 셋을 다 돌린 뒤 문서의 '결과 올리기' 줄 그대로 → 원격에서 받아 판독 도구의 R4 관문까지 ($1 = 올리는 도구의 글 · 기본 = 진짜)
  local L S N V j; L=$(awk '/^```bash$/ { f = 1; next } /^```$/ { f = 0 } f' "$DOC" | grep job_collect.py); S=$(sha256sum < "$COL" | cut -c1-64); mk_case c21
  [ "$(printf '%s\n' "$L" | wc -l)" = 1 ] && [ "$(grep -o "$S" <<< "$L" | wc -l)" = 1 ] || { chk "c21 결과 올리기 줄이 하나고 지금 도구의 지문을 담고 있다" false; return; }
  printf '%s\n' "${1:-$COL0}" > "$CUR/v.py"; export CUR_C=$CUR/v.py; cmp -s "$CUR_C" "$COL" || { edit_origin 'cp "$CUR_C" tools/lib/job_collect.py'; L=${L/$S/$(sha256sum < "$CUR_C" | cut -c1-64)}; }
  paste; [ "$RC" = 0 ] || { chk "c21 제출" false; return; }
  up() { ( cd "$H" && env -i HOME="$H" USER=tester PATH="$PTH" LANG="${2:-C.UTF-8}" GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 PYTHONDONTWRITEBYTECODE=1 bash --norc --noprofile -c "$1" ) > "$CUR/out.txt" 2>&1; }
  up "$L"; chk "c21 아직 안 돌았으면 멈춘다" bash -c 'grep -qF "잡 폴더가 하나여야 한다 (gbstr110_*) — 지금 없음" "$1" && grep -qF "화면을 그대로 보내" "$1"' _ "$CUR/out.txt"
  relax110; jobrun 1 510001; jobrun 2 510002; jobrun 3 510003; for j in gbstr110_510001 gbstr111_510002 gbstr010_510003; do printf 'log\n' > "$JB/$j.log"; [ -s "$JB/$j/01_stress_scf.receipt" ] || { chk "c21 $j 가 끝까지 돌았다" false; return; }
    cp "$REPO/$I/111_0.45/PSEUDO_SHA256" "$JB/$j/"; sed -i "s/^PP_SHA256=.*/PP_SHA256=$REAL_PP/" "$JB/$j/01_stress_scf.receipt"; done      # 가짜 PP 목록을 정본으로 되돌린다 (시험용 UPF 라 목록만 다르다)
  N=$(git -C "$CUR/origin.git" rev-parse "$BR"); echo RUNNING > "$CUR/mock/st"; up "$L"; chk "c21 하나라도 큐에 있으면 아무것도 안 올린다" bash -c 'grep -qF "아직 큐에 있다 (RUNNING)" "$1" && [ "$(git -C "$2" rev-parse "$3")" = "$4" ]' _ "$CUR/out.txt" "$CUR/origin.git" "$BR" "$N"; rm "$CUR/mock/st"
  up "$L" C; chk "c21 셋을 커밋 하나로 올렸다 (글자판 C · 홈 경로 안 보임)" bash -c 'grep -qF "✅ 올렸다" "$1" && ! grep -q "⛔\|⚠" "$1" && ! grep -qF "$2" "$1" && [ "$(git -C "$3" rev-list --count "$5..$4")" = 1 ]' _ "$CUR/out.txt" "$H" "$CUR/origin.git" "$BR" "$N"
  V=$CUR/got; git clone -q "file://$CUR/origin.git" "$V"; mkdir -p "$V/$Q"; cp "$REPO"/tools/wad/gb_*.py "$V/tools/wad/"; cp -r "$RAW" "$REPO/$Q/gbrlx010_402147" "$JB/gbrlx110_436457" "$V/$Q/"; sed -i "s#$(readlink -f "$H")/#~/#" "$V/$Q/gbrlx110_436457/03_gb_relax.out"
  python3 -B - "$V" "$Q" "$REAL_PP" > "$CUR/read.txt" 2>&1 <<'PY'
import os, sys
v, q, pp = sys.argv[1:4]
sys.path.insert(0, os.path.join(v, "tools/wad"))
import gb_rigid_separation as g, gb_relax_parent_proofs as p
s = os.path.join(v, "db/raw/dem_req03_gb_stress_2026_12_23")
for job, rx in (("gbstr110_510001", "gbrlx110_436457"), ("gbstr111_510002", "gbrlx111_412183"), ("gbstr010_510003", "gbrlx010_402147")):
    d, f = os.path.join(s, job), os.path.join(v, q, rx)
    man, _, t, rows, src = g._gb_source(f)
    r = g._read_stress(d, src["gb_out_sha256"], man, main_pp_sha=pp, ref_gb=(g._input_cell(t), rows), gb_in_txt=t)
    print(job, r.get("pass"), r.get("state"), p.check_redaction_folder(g, d), r.get("note", ""), (r.get("runner_receipt") or {}).get("note", ""))
print("이완 판독 안에서", g.read_relax(os.path.join(v, q, "gbrlx111_412183"), stress_dir=os.path.join(s, "gbstr111_510002"))["gates"]["R4_pressure"].get("pass"))
PY
  chk "c21 올라간 폴더 셋을 판독 도구의 R4 관문이 받는다 (영수증 = 가림 증명)" bash -c '[ "$(grep -c "^gbstr[01]*_[0-9]* True 통과 \[(.01_stress_scf.receipt., .가림 증명.)\]" "$1")" = 3 ] && grep -qx "이완 판독 안에서 True" "$1"' _ "$CUR/read.txt"; [ -z "${VERBOSE:-}" ] || cut -c1-300 "$CUR/read.txt" | tail -5
  N=$(git -C "$CUR/origin.git" rev-parse "$BR"); up "$L"; chk "c21 다시 붙이면 아무것도 안 한다" bash -c 'grep -qF "✅ 같은 내용이 이미 올라가 있다" "$1" && [ "$(git -C "$2" rev-parse "$3")" = "$4" ]' _ "$CUR/out.txt" "$CUR/origin.git" "$BR" "$N"; }
c22() {  # 110 의 입계 이완을 사람이 세웠을 때 (12-29 의 실제 꼴): 110 몫은 입력 없이 멈춘 기록만 · 111 과 010 은 끝 → 올리는 줄이 그 기록까지 셋을 커밋 하나로 올린다
  local L N j d; L=$(awk '/^```bash$/ { f = 1; next } /^```$/ { f = 0 } f' "$DOC" | grep job_collect.py); mk_case c22; paste; [ "$RC" = 0 ] || { chk "c22 제출" false; return; }
  relax110; d=$JB/gbrlx110_436457; rm -f "$d/03_gb_relax.receipt" "$d"/04_*; echo "STOP 03_gb_relax rc=4 (미수렴 — 카드 R1 · 뒤 단계는 안 돌린다)" > "$d/STOPPED.txt"; echo "RC=4 WALL_S=360000" > "$d/done.txt"
  jobrun 1 510001; chk "c22 110 몫은 계산 없이 까닭을 남기고 끝난다" bash -c '[ "$1" = 4 ] && [ "$(ls "$2" | tr "\n" " ")" = "STOPPED.txt done.txt " ]' _ "$RC" "$JB/gbstr110_510001"
  jobrun 2 510002; jobrun 3 510003; for j in gbstr110_510001 gbstr111_510002 gbstr010_510003; do printf 'log\n' > "$JB/$j.log"; done
  up() { ( cd "$H" && env -i HOME="$H" USER=tester PATH="$PTH" LANG="${2:-C.UTF-8}" GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 PYTHONDONTWRITEBYTECODE=1 bash --norc --noprofile -c "$1" ) > "$CUR/out.txt" 2>&1; }
  N=$(git -C "$CUR/origin.git" rev-parse "$BR"); up "$L" C; [ -z "${VERBOSE:-}" ] || sed 's/^/    │ /' "$CUR/out.txt"
  chk "c22 셋을 커밋 하나로 올렸다 (110 = 멈춘 기록과 Slurm 기록)" bash -c 'grep -qF "✅ 올렸다" "$1" && ! grep -q "^⛔" "$1" && ! grep -qF "$2" "$1" && [ "$(git -C "$3" rev-list --count "$5..$4")" = 1 ] && [ "$(git -C "$3" ls-tree --name-only "$4" db/raw/dem_req03_gb_stress_2026_12_23/gbstr110_510001/ | sed "s#.*/##" | tr "\n" " ")" = "COLLECT.json RAW_SHA256SUMS STOPPED.txt done.txt slurm.log " ] && [ "$(git -C "$3" ls-tree --name-only "$4" db/raw/dem_req03_gb_stress_2026_12_23/ | wc -l)" = 3 ]' _ "$CUR/out.txt" "$H" "$CUR/origin.git" "$BR" "$N"
  N=$(git -C "$CUR/origin.git" rev-parse "$BR"); up "$L"; chk "c22 다시 붙이면 아무것도 안 한다" bash -c 'grep -qF "✅ 같은 내용이 이미 올라가 있다" "$1" && [ "$(git -C "$2" rev-parse "$3")" = "$4" ]' _ "$CUR/out.txt" "$CUR/origin.git" "$BR" "$N"; }
ALL="c01 c02 c03 c04 c05 c06 c07 c08 c09 c10 c11 c12 c13 c14 c15 c16 c17 c18 c19 c20 c21 c22"

if [ "${1:-}" = --mutate ]; then
  MT=(); MO=(); MN=(); MW=(); mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); MW+=(0); }; mutw() { MT+=("$1"); MO+=("$2"); MN+=("$3"); MW+=(1); }; mutc() { MT+=("$1"); MO+=("$2"); MN+=("$3"); MW+=(2); }
  # 제출 스크립트
  mut c01 ' --no-requeue' ''
  mut c01 '-t "$LIMIT" ' '-t 1-00:00:00 '
  mut c01 'W=$HOME/work/gbstress_tools;' 'W=$HOME/work/wt_gbsep;'
  mut c01 ' && git -C "$MAIN" update-ref -d "$FR" ||' ' ||'
  mut c01 '--gres=gpu:rtx3090:"$2"' '--gres=gpu:rtx3090:3'
  mut c01 '-c $((4 * $2))' '-c 4'
  mut c01 '${DEP:+--dependency="$DEP"} ' ''
  mut c01 'sub gbstr110 4 ' 'sub gbstr110 3 '
  mut c01 'KEY=110_0.47' 'KEY=111_0.45'
  mut c01 'EXPECTED_SUMS_SHA256=$S010' 'EXPECTED_SUMS_SHA256=$S111'
  mut c01 'SRC=$W/$I/010_0.25' 'SRC=$W/$I/111_0.45'
  mut c01 '"${DEP:-afterany}$IDS"' '"${DEP:-afterany}"'
  mut c01 '[ "$part" = rtx3090 ] || continue' 'true'
  mut c01 'PENDING) WAITS="$WAITS $name($id)"; continue;;' ''
  mut c02 '${DEP:-afterany}$IDS' '$DEP$IDS'
  mut c02 '${DEP:+--dependency="$DEP"} ' '--dependency="$DEP" '
  mut c02 '[ -s "$JOBS/gbrlx110_$J110/done.txt" ] || stop' 'true || stop'
  mut c02 '[ -d "$JOBS/gbrlx110_$J110" ] || stop' 'true || stop'
  mut c03 '*) stop "010r2' '*) true "010r2'
  mut c03 '"") say "  · 010r2' 'zzz) say "  · 010r2'
  mut c04 'gbstr*) stop' 'nomatch*) stop'
  mut c05 '[ -z "$OLD" ] || stop' 'true || stop'
  mut c06 'stop "squeue 조회 실패 — 큐를 못 본다"' 'true'
  mut c07 'infinite|UNLIMITED) ;;' 'zzz) ;;'
  mut c01 'LIMIT=7-00:00:00;' 'LIMIT=$TL;'
  mut c01 'LIMIT=7-00:00:00;' 'LIMIT=14-00:00:00;'
  mut c07 '[ "${TL%%-*}" -ge 7 ] || LIMIT=$TL' 'true'
  mut c01 '[ "${TL%%-*}" -ge 7 ] || LIMIT=$TL' 'LIMIT=$TL'
  mut c01 '--mem="$MEM" ' ''
  mut c01 'MEM=64G' 'MEM=0'
  mut c07 "grep -qxE '[0-9]+-[0-9]+:[0-9]+:[0-9]+\\|' ||" 'true ||'
  mut c08 '[ -z "$C" ] || stop' 'true || stop'
  mut c09 '[ -z "$NF" ] || stop' 'true || stop'
  mut c09 'if (n != "libcuda.so.1") print n' 'print n'
  mut c09 'stop "ldd 에 libmpi 가' 'true "ldd 에 libmpi 가'
  mut c09 'stop "ldd 가 pw.x' 'true "ldd 가 pw.x'
  mut c09 'stop "110 몫의 입력을' 'true "110 몫의 입력을'
  mut c10 '[ ! -e "$W" ] || [ -d "$W" ] || stop' 'true || stop'
  mut c10 '|| stop "파일을 못 풀었다"' '|| true'
  mut c10 'set -o pipefail; ' ''
  mut c10 '|| stop "GitHub' '|| true "GitHub'
  mut c11 '|| stop "실행기 · 도구' '|| true "실행기 · 도구'
  while IFS= read -r x; do mut c11 "$x"$'\n' ''; done <<< "$(grep -E '^([0-9a-f]{64}|\$S111|\$PP|\$S010)  (tools|\$I)/' <<< "$BLOCK" | grep -v '"$')"
  mut c11 "a2c302fdae8c3c436003d6e0a587763b05f3c9c079e309bc1f8814563b9fd0f3  tools/wad/run_gb_relax_ibb.sbatch"$'\n' ''
  mut c11 $'\n$PP  $I/010_0.25/PSEUDO_SHA256"' '"'
  mut c11 '|| stop "입력 $k 이 봉인과' '|| true "입력 $k 이 봉인과'
  mut c11 '[ "$n" = "01_stress_scf.in " ] || stop' 'true || stop'
  mut c11 'sha256sum -c --quiet "$W/$I/111_0.45/PSEUDO_SHA256" ) || stop' 'true ) || stop'
  mut c11 '[ "$LED" = active ] || stop' 'true || stop'
  mut c12 '|| stop "$1 — sbatch 가 거절했다 (위 줄)"' '|| true'
  mut c12 "printf '%s\\n' \"\$j\" | grep -qxE '[0-9]+' ||" 'true ||'
  mut c12 'j=${raw%%;*}' 'j=$raw'
  mut c12 'SENT="$SENT $1(?)"; ' ''
  mut c12 'if [ -z "$SENT" ]; then' 'if true; then'
  mut c13 '|| stop "010r2 의 차례를 못' '|| true "010r2 의 차례를 못'
  mut c13 '[ "$ok" = 1 ] || stop' 'true || stop'
  mut c13 '[ -z "$RSV" ] || say' 'true || say'
  mut c14 '${ACCT:+-A "$ACCT"} ' ''
  mut c15 'stop "$x 가 없다' 'true "$x 가 없다'
  mut c16 ',LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}"' ''
  mut c17 'EXPECTED_SUMS_SHA256=$S111' 'EXPECTED_SUMS_SHA256=$S010'
  # 110 몫의 잡
  mutw c19a '[ -s "$FROM/done.txt" ] || stop 4' 'true || stop 4'
  mutw c19a 'echo "RC=$1 WALL_S=0" > "$R/done.txt"; ' ''
  mutw c19a ' | tee "$R/STOPPED.txt"' ''
  mutw c19c ', kv.get("OUT_SHA256")) != (tag, "0", h(rd(tag + ".in")), h(out)):' ') != (tag, "0", h(rd(tag + ".in"))):'
  mutw c19d 'kv.get("RC"), kv.get("IN_SHA256"), kv.get("OUT_SHA256")) != (tag, "0", ' 'kv.get("IN_SHA256"), kv.get("OUT_SHA256")) != (tag, '
  mutw c19e 'if bad:' 'if False:'
  mutw c19f 'if home.encode() in red:' 'if False:'
  mutw c19g 'if heads < 1 or out.count(real) != heads:' 'if False:'
  mutw c19h 'kv.get("IN_SHA256"), kv.get("OUT_SHA256")) != (tag, "0", h(rd(tag + ".in")), h(out)):' 'kv.get("OUT_SHA256")) != (tag, "0", h(out)):'
  mutw c19i '|| stop 4 "prepare --stress' '|| true "prepare --stress'
  mutw c19j '[ ! -e "$M" ] || stop 2' 'true || stop 2'
  mutw c19k '|| stop 2 "python' '|| true "python'
  mutw c19l '= "$TOOL_SHA256" ] || stop 3' '= "$TOOL_SHA256" ] || true'
  mutw c19m '= "$RUNNER_SHA256" ] || stop 3' '= "$RUNNER_SHA256" ] || true'
  mutw c19n 'gb[0].get("run", "here") != "here"' 'False'
  mutw c19o '(kv.get("STEP"), kv.get("RC")' '(tag, kv.get("RC")'
  mutw c18 'b"~/work/ibb_jobs/" + job' 'b"~/work/jobs/" + job'
  mutw c18 'RAW=db/raw/dem_req03_gb_relax_stage2_2026_12_15/$J' 'RAW=db/raw/other/$J'
  mutw c18 'f.write(red)' 'f.write(out)'
  mutw c18 'EXPECTED_SUMS_SHA256=$S ' 'EXPECTED_SUMS_SHA256=x '
  mutw c18 'export SRC=$M/$IN' 'export SRC=$M/$RAW'
  # 끝난 셋을 올리는 도구 — 판독 도구가 받는 꼴 (나머지는 그 도구의 --selftest 가 본다)
  mutc c21 'f"JOB={num} {job}"' 'f"JOB={job} {num}"'
  mutc c21 'raw={raw[o]} red={sha(files[o])}' 'raw={sha(files[o])} red={raw[o]}'
  mutc c21 '"".join(f"{sha(files[k])}  {k}\n" for k in sorted(files))' '"".join(f"{h}  {k}\n" for k, h in s["raw"].items())'
  mutc c21 '(in|out|err|receipt|postcheck|tainted)' '(in|out|err)'
  red=0; n=${#MT[@]}
  one() {  # $1 = 번호 — 한 곳을 바꾸고 그 경우만 돌린다
    local o=${MO[$1]} src=$BLOCK b c=${MT[$1]}; case ${MW[$1]} in 1) src=$WRP0;; 2) src=$COL0;; esac
    want "$c" || { echo "건너뜀 #$1"; return; }
    b=${src/"$o"/"${MN[$1]}"}; [ "$b" != "$src" ] || { echo "낱말 없음 #$1 ${o:0:70}"; return; }
    ok=0; bad=0; FAILED=""; SUB=""; case "$c" in c19?) SUB=$c; c=c19;; esac; "$c" "$b" > /dev/null 2>&1
    [ "$bad" -gt 0 ] && echo "빨강 #$1" || echo "⚠ 초록 #$1 ${MT[$1]} ${o:0:80}"
  }
  J=${JOBS_N:-4}; mkdir "$T/mr"
  for ((s = 0; s < J; s++)); do ( T=$T/mut$s; mkdir "$T"; for ((i = s; i < n; i += J)); do one "$i"; done > "$T/../mr/$s" 2>&1 ) & done; wait
  n=$((n - $(cat "$T/mr/"* | grep -c '^건너뜀'))); cat "$T/mr/"* | grep -v '^빨강\|^건너뜀' ; red=$(cat "$T/mr/"* | grep -c '^빨강'); echo "변이 $red/$n 빨강"; [ "$red" = "$n" ]; exit
fi
for c in $ALL; do want "$c" && "$c"; done
echo "제출 스크립트 시험 $ok/$((ok + bad))${FAILED:+ · 실패$FAILED}"; [ "$bad" = 0 ]
