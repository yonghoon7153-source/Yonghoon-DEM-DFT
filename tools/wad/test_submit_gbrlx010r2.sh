#!/usr/bin/env bash
# =============================================================================
# test_submit_gbrlx010r2.sh — 010 이어 돌리기 (gbrlx010r2) 제출 스크립트 tools/wad/submit_gbrlx010r2_ibb.sh 를 가짜 HOME 에서 돌려 본다
#
#   bash tools/wad/test_submit_gbrlx010r2.sh            # 양성 · 음성 · 실제 실행기 종단
#   bash tools/wad/test_submit_gbrlx010r2.sh --mutate   # 스크립트 검사를 하나씩 끄고 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="c01 c21" · VERBOSE=1
#
# 진짜: 제출 스크립트 · tools/wad/gb_relax_rerun2.py · 실행기 run_gb_relax_ibb.sbatch · 런타임 lib · 감시 도구 · 봉인된 r1 입력 다섯 파일 · git · ldd · sha256sum
# 가짜: HOME · bare origin · squeue · sinfo · scontrol · sbatch · pw.x (진짜 ELF — stage2_submit_testkit.sh) · mpirun · nvidia-smi · P/Cl UPF ·
#       r1 이 남긴 출력 · 이력 · 전하밀도 (gb_relax_rerun2._fake_r1 — 원자 156 · 스텝 48 · QE 7.4 가 쓰는 꼴)
# 못 하는 것: ibb 의 진짜 Slurm (대기 · 시간 한도 · 앞 잡이 끝난 뒤 실제 시작) · 진짜 pw.x 의 이어받기 — 그건 2026-12-23 에 QE 7.4 를 작은 모형으로
#   돌려 따로 봤다 (kb/projects/dem_req03_gbrlx010r2_submit_2026_12_23.md) · 정본 P/Cl UPF (저장소에 없다 — PP 목록 지문만 가짜 값으로 바꿔 끼운다)
# =============================================================================
set -u
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 PYTHONDONTWRITEBYTECODE=1
for k in $(env | sed -n 's/^\(GIT_CONFIG_\(COUNT\|KEY_[0-9]*\|VALUE_[0-9]*\)\)=.*/\1/p'); do unset "$k"; done
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
SCR=$REPO/tools/wad/submit_gbrlx010r2_ibb.sh
DOC=$REPO/kb/projects/dem_req03_gbrlx010r2_submit_2026_12_23.md
R1IN=$REPO/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1
PPSRC=$REPO/db/inputs/li2s_neb_cellconv_2026_10_09/pseudo
BR=claude/friendly-meitner-lldvar
DEC=D-2026-12-23-dem-req03-gbrlx010-rerun-r1-amend3-second-continuation
. "$REPO/tools/wad/stage2_submit_testkit.sh"
T=$(mktemp -d "${TMPDIR:-/tmp}/s2r2.XXXXXX") && [ -d "$T" ] || { echo "⛔ 임시 폴더를 못 만든다"; exit 2; }
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || { chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"; }' EXIT
tk_init "$T" || exit 2

# ── 밑그림: 가짜 PP · 가짜 r1 · origin (한 번만 만들고 경우마다 베낀다) ───────────────────────────────────────
B0=$T/base; mkdir -p "$B0/pseudo" "$B0/jobs" "$B0/src"/{tools/wad,tools/lib,tools/electronic,db/governance}
cp "$PPSRC/li_pbe_v1.4.uspp.F.UPF" "$PPSRC/s_pbe_v1.4.uspp.F.UPF" "$B0/pseudo/"
printf 'fake P UPF\n' > "$B0/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"; printf 'fake Cl UPF\n' > "$B0/pseudo/cl_pbe_v1.4.uspp.F.UPF"
REAL_PP=$(sha256sum < "$R1IN/PSEUDO_SHA256" | cut -c1-64)
python3 -B - "$REPO/tools/wad" "$R1IN" "$B0/jobs" "$B0/r2done.out" <<'PY' || exit 2
import os, sys
sys.path.insert(0, sys.argv[1])
import gb_relax_rerun2 as g2
import gb_rigid_separation as g
d = g2._fake_r1(sys.argv[3], n=48, base=sys.argv[2], name="gbrlx010r1_433743")
rows = g2.read_r1(d)["rows"]; cell = g2.input_cell(open(os.path.join(sys.argv[2], "02_open_relax_r1.in")).read())
els, p0 = [e for e, _ in rows], [list(p) for _, p in rows]
p1 = [[x + (0.003 if i == 0 and k == 2 else 0.0) for k, x in enumerate(p)] for i, p in enumerate(p0)]
o = g._fake_relax_out(els, [(-3068.86, 0.12, 0.0), (-3068.87, 0.03, 0.0), (-3068.875, 0.008, 0.0)], final_pos=p1, mid_pos=p1, stress=False, cell=cell, init_pos=p0,
                      input_name="02_open_relax_r2.in", efield=[-0.0011, -0.0012, -0.0012], dipole=[0.0421, 0.0425, 0.0426])
import re
# 이어받은 이완은 QE 가 (1) 'BFGS Geometry Optimization' 머리를 안 찍고 (이력 파일이 있어서) (2) BFGS 스텝 번호를 1 부터 센다 — 실제 QE 7.4 출력에서 본 꼴
o = o.replace("     BFGS Geometry Optimization\n", "")
o = re.sub(r"(number of bfgs steps +=\s*)(\d+)", lambda m: m.group(1) + f"{int(m.group(2)) + 1:3d}", o)
o = re.sub(r"(bfgs converged in +\d+ scf cycles and +)(\d+)", lambda m: m.group(1) + str(int(m.group(2)) + 1), o)
open(sys.argv[4], "w").write(o)
PY
grep -q "^ *BFGS Geometry" "$B0/r2done.out" && { echo "⛔ 가짜 출력에 BFGS 머리가 남았다"; exit 2; }
sed -i -e "s/^[0-9a-f]\{64\}  P\.pbe/$(sha256sum < "$B0/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF" | cut -c1-64)  P.pbe/" \
       -e "s/^[0-9a-f]\{64\}  cl_pbe/$(sha256sum < "$B0/pseudo/cl_pbe_v1.4.uspp.F.UPF" | cut -c1-64)  cl_pbe/" "$B0/jobs/gbrlx010r1_433743/PSEUDO_SHA256"
MOCK_PP=$(sha256sum < "$B0/jobs/gbrlx010r1_433743/PSEUDO_SHA256" | cut -c1-64)
cp "$REPO"/tools/wad/{run_gb_relax_ibb.sbatch,gb_relax_rerun2.py} "$B0/src/tools/wad/"; cp "$REPO/tools/lib/qe_gpu_runtime.sh" "$B0/src/tools/lib/"
cp "$REPO/tools/electronic/watch_qe_chain_ibb.sh" "$B0/src/tools/electronic/"
sed -i 's/^MIN_FREE_GB = 10\.0 /MIN_FREE_GB = 0.0  /' "$B0/src/tools/wad/gb_relax_rerun2.py"      # 시험 기계의 빈 디스크와 무관하게 (문턱은 도구 selftest 가 본다)
grep -q '^MIN_FREE_GB = 0\.0 ' "$B0/src/tools/wad/gb_relax_rerun2.py" || { echo "⛔ 디스크 문턱 줄을 못 찾았다"; exit 2; }
python3 -B - "$REPO/db/governance/decisions.json" "$DEC" > "$B0/src/db/governance/decisions.json" <<'PY' || { echo "⛔ 진짜 원장에 이 결정이 하나로 있지 않다"; exit 2; }
import json, sys                                                  # 진짜 원장의 그 항목 그대로 (열쇠 이름이 바뀌면 여기서 안다)
d = [x for x in json.load(open(sys.argv[1], encoding="utf-8"))["decisions"] if sys.argv[2] in x.values()]
assert len(d) == 1
json.dump({"decisions": [{"id": "D-other", "decision_state": "active"}, *d]}, sys.stdout, ensure_ascii=False)
PY
LSTATE=$(python3 -B -c 'import json, sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["decisions"][1]["decision_state"])' "$B0/src/db/governance/decisions.json")
gc() { git -C "$1" -c user.name=t -c user.email=t@t add -A && git -C "$1" -c user.name=t -c user.email=t@t commit -q -m "$2"; }
echo old > "$B0/src/OLD"; git -C "$B0/src" init -q -b "$BR" && gc "$B0/src" old && rm "$B0/src/OLD" && gc "$B0/src" tip && git clone -q --bare "$B0/src" "$B0/origin.git" || exit 2
git -C "$B0/origin.git" config uploadpack.allowFilter true && git -C "$B0/origin.git" config uploadpack.allowAnySHA1InWant true || exit 2      # ibb 의 복제본은 파일 내용을 그때그때 받는다 (--filter=blob:none)
OLD=$(git -C "$B0/src" rev-parse HEAD~1); TIP=$(git -C "$B0/src" rev-parse HEAD)
TOOL_SHA=$(sha256sum < "$REPO/tools/wad/gb_relax_rerun2.py" | cut -c1-64); TEST_TOOL_SHA=$(sha256sum < "$B0/src/tools/wad/gb_relax_rerun2.py" | cut -c1-64)
BLOCK=$(cat "$SCR"); BLOCK=${BLOCK//"$REAL_PP"/"$MOCK_PP"}; BLOCK=${BLOCK//@TOOL_SHA@/$TEST_TOOL_SHA}; BLOCK=${BLOCK//$TOOL_SHA/$TEST_TOOL_SHA}
grep -qF "$TEST_TOOL_SHA  tools/wad/gb_relax_rerun2.py" <<< "$BLOCK" || { echo "⛔ 도구 지문을 못 바꿔 끼웠다 (스크립트의 지문이 지금 도구와 다르다)"; exit 2; }
[ "$BLOCK" != "$(cat "$SCR")" ] || { echo "⛔ PP 지문을 못 바꿔 끼웠다"; exit 2; }

ok=0; bad=0; FAILED=""
want() { [ -z "${ONLY:-}" ] || grep -qw -- "$1" <<< "$ONLY"; }
chk() {
  local n=$1; shift
  if "$@"; then ok=$((ok+1)); [ -z "${VERBOSE:-}" ] || echo "  ✓ $n"; else
    bad=$((bad+1)); FAILED="$FAILED · $n"; echo "  ✗ $n"
    [ -z "${VERBOSE:-}" ] || tail -12 "$CUR/out.txt" | sed 's/^/      │ /'
  fi
}
Q110='436457 gbrlx110 RUNNING'
mk_case() {  # $1 = 이름 · $2 = HOME 폴더 이름
  CUR=$T/$1; H=$CUR/${2:-home}; chmod -R u+w "$CUR" 2>/dev/null; rm -rf "$CUR"; mkdir -p "$H/work"
  cp -r "$B0/origin.git" "$CUR/origin.git"; git clone -q --filter=blob:none --no-checkout "file://$CUR/origin.git" "$H/work/Yonghoon-DEM-DFT" 2>/dev/null
  git -C "$H/work/Yonghoon-DEM-DFT" worktree add -q --detach "$H/work/wt_gbsep" "$OLD"      # 110 이 쓰는 폴더
  cp -r "$B0/pseudo" "$H/work/pseudo"; cp -r "$B0/jobs" "$H/work/ibb_jobs"
  tk_install_qe "$H" "$CUR/bin" && tk_mock_slurm "$CUR/bin" "$CUR/mock"
  cat > "$CUR/bin/squeue" <<X
#!/bin/bash
[ -n "\${MOCK_SQ_RC:-}" ] && { echo "squeue: error" >&2; exit "\$MOCK_SQ_RC"; }
case " \$* " in *" -j "*) [ -n "\${MOCK_NOW:-}" ] && printf '%s\n' "\$MOCK_NOW";; *) cat "$CUR/mock/queue";; esac
exit 0
X
  printf '#!/bin/bash\n[ -n "${MOCK_RES:-}" ] && printf "%%s\\n" "$MOCK_RES" || echo "No reservations in the system"\n' > "$CUR/bin/scontrol"
  printf '#!/bin/bash\n[ -n "${MOCK_AW:-}" ] && printf "%%s\\n" "$MOCK_AW" || printf "|\\n"\n' > "$CUR/bin/sacctmgr"
  chmod +x "$CUR/bin/squeue" "$CUR/bin/scontrol" "$CUR/bin/sacctmgr"
  printf '%s\n' "$Q110" > "$CUR/mock/queue"
  PTH="$CUR/bin:/usr/local/bin:/usr/bin:/bin"; LD=$TK_LD; R1=$H/work/ibb_jobs/gbrlx010r1_433743; IN=$H/work/ibb_jobs/input_gbrlx010r2; ST=$H/work/ibb_jobs/state_gbrlx010r2; W=$H/work/gbrlx010r2_tools
  cat > "$H/apps/qe-7.4.1-gpu/bin/pw.x.sh" <<X
f=\$4; n=\$(basename "\$f" .in); o=\$(sed -n "s/^    outdir      = '\(.*\)'\$/\1/p" "\$f")
{ [ -s "\$o/\$n.bfgs" ] && [ -s "\$o/\$n.save/data-file-schema.xml" ] && ls "\$o/\$n.save"/charge-density.* && ! ls "\$o/\$n.save" | grep -i upf; } >> "$CUR/pw.log" 2>&1 || { echo "이어받기 자리가 없다" >&2; exit 1; }
awk 'NF == 1 && \$1 ~ /^[0-9]+\$/ { printf "%s ", \$1; if (++k == 3) exit }' "\$o/\$n.bfgs" >> "$CUR/pw.log"; echo "\$ESPRESSO_PSEUDO" >> "$CUR/pw.log"
echo x > "\$o/\$n.wfc1"; printf '0, 20100\n1, 19900\n2, 20000\n' >> gpumem.csv; cat "$B0/r2done.out"
X
}
paste() {  # $1 = 스크립트 글 (기본 = 진짜)
  printf '%s\n' "${1:-$BLOCK}" > "$CUR/s.sh"
  local -a xe=(); [ "$LD" = unset ] || xe+=(LD_LIBRARY_PATH="$LD")
  ( cd "$H" && env -i HOME="$H" USER=tester PATH="$PTH" LANG=C.UTF-8 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 PYTHONDONTWRITEBYTECODE=1 SQ_WAIT=0 \
      MOCK_SQ_RC="${MOCK_SQ_RC:-}" MOCK_SI_RC="${MOCK_SI_RC:-}" MOCK_SI_EMPTY="${MOCK_SI_EMPTY:-0}" MOCK_SI_OUT="${MOCK_SI_OUT:-}" MOCK_RES="${MOCK_RES:-}" MOCK_AW="${MOCK_AW:-}" \
      MOCK_NOW="${MOCK_NOW-PENDING · 까닭 Dependency · 시간 한도 14-00:00:00}" MOCK_SB_FAIL="${MOCK_SB_FAIL:-0}" MOCK_SB_OUT="${MOCK_SB_OUT:-}" MOCK_SB_EMPTY="${MOCK_SB_EMPTY:-0}" \
      ${xe[@]+"${xe[@]}"} ${ACCTV:+ACCT="$ACCTV"} bash --norc --noprofile "$CUR/s.sh" ) > "$CUR/out.txt" 2>&1
  RC=$?
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
nsb() { wc -l < "$CUR/mock/sbatch_calls" | tr -d ' '; }
refused() { [ "$RC" -ne 0 ] && has "⛔ 멈췄다 — 내지 않았다" && ! has "✅" && [ "$(nsb)" = 0 ] && has "$1"; }
no_made() { [ ! -e "$IN" ] && [ ! -e "$ST" ] && ! ls "$H/work/ibb_jobs" | grep -q '\.part\.'; }
args_are() {  # $1 = 앞 잡 조각 (빈칸이면 없음) · $2 = 시간
  local s; s=$(sha256sum < "$IN/SHA256SUMS" | cut -c1-64)
  [ "$(nsb)" = "${3:-1}" ] && [ "$(tail -1 "$CUR/mock/sbatch_calls")" = "--parsable ${4:-}-J gbrlx010r2 ${1:+$1 }--no-requeue --output=$H/work/ibb_jobs/%x_%j.log --gres=gpu:rtx3090:3 -c 12 -t $2 --export=NGPU=3,SRC=$IN,REPO=$W,EXPECTED_SUMS_SHA256=$s,EXPECTED_PP_SUMS_SHA256=$MOCK_PP,HOME=$H,PATH=$PTH,LD_LIBRARY_PATH=$LD $W/tools/wad/run_gb_relax_ibb.sbatch" ]
}
good() { [ "$RC" = 0 ] && has "✅ 걸어 뒀다 (gbrlx010r2 = 잡 510001)" && ! has "⛔" && args_are "$@"; }
tree() { ( cd "$1" && find . -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum ); }
edit_origin() {  # $1 = 사본에서 돌릴 명령 — origin 끝 판을 고친다
  git clone -q "$CUR/origin.git" "$CUR/ed" && ( cd "$CUR/ed" && eval "$1" ) && gc "$CUR/ed" ed && git -C "$CUR/ed" push -q origin "$BR"
}

c01() { mk_case c01; local a b; a=$(tree "$R1"); b=$(git -C "$H/work/wt_gbsep" rev-parse HEAD); paste "${1:-}"
  chk "c01 110 이 돌고 있으면 그 뒤에 건다 — 인자 그대로 (afterany:436457 · 14 일 · 3 장 · CPU 12)" good "--dependency=afterany:436457" 14-00:00:00
  chk "c01 받은 파일은 다섯 · 끝 판 그대로 · 110 폴더 · 다른 가지는 그대로" bash -c '[ "$(cd "$1" && find . -type f | sort | tr "\n" " ")" = "./db/governance/decisions.json ./tools/electronic/watch_qe_chain_ibb.sh ./tools/lib/qe_gpu_runtime.sh ./tools/wad/gb_relax_rerun2.py ./tools/wad/run_gb_relax_ibb.sbatch " ] &&
    [ "$(cd "$1" && find . -type f | sort | xargs sha256sum)" = "$(cd "$2" && cd "$1" && find . -type f | sort | (cd "$2" && xargs sha256sum))" ] && [ "$(git -C "$3" rev-parse HEAD)" = "$4" ] && [ -z "$(git -C "$3" status --porcelain)" ] && [ -z "$(git -C "$3" for-each-ref refs/gbfetch)" ]' _ "$W" "$B0/src" "$H/work/wt_gbsep" "$b"
  chk "c01 r1 폴더는 한 글자도 안 바뀜" [ "$a" = "$(tree "$R1")" ]
  chk "c01 화면 — 원장 상태 · 바꾼 설정 · 감시 줄 · 대기 까닭" bash -c 'grep -qF "결정 원장의 이 건: $3 " "$1" && grep -qF "upscale 1.0" "$1" && grep -qF "watch_qe_chain_ibb.sh 510001" "$1" && grep -qF "까닭 Dependency" "$1" && ! grep -q "SUMS_SHA256=" "$1" && ! grep -qF "$2/work" "$1"' _ "$CUR/out.txt" "$H" "$LSTATE"
}
c02() { mk_case c02; : > "$CUR/mock/queue"; paste "${1:-}"; chk "c02 110 이 큐에 없으면 기다리지 않고 낸다" good "" 14-00:00:00; chk "c02 그 말을 화면에" has "110 이 큐에 없다"; }
c03() { mk_case c03; printf '%s\n' "$Q110" "77 wave1h RUNNING" "436999 gbrlx110b PENDING" > "$CUR/mock/queue"; paste "${1:-}"; chk "c03 110 잡이 둘이면 둘 다 · 남의 이름은 무시" good "--dependency=afterany:436457:436999" 14-00:00:00; }
c04() { mk_case c04; printf '%s\n' "$Q110" "510000 gbrlx010r2 PENDING" > "$CUR/mock/queue"; paste "${1:-}"; chk "c04 이미 걸려 있으면 안 낸다" refused "gbrlx010r2 가 이미 큐에 있다 (잡 510000 · PENDING)"; }
c05() { mk_case c05; printf '%s\n' "$Q110" "5 r0p110 RUNNING" > "$CUR/mock/queue"; paste "${1:-}"; chk "c05 다른 2 단계 잡이 있으면 안 낸다" refused "r0p110(5)"
  mk_case c05b; printf '%s\n' "9 gbrlx111 PENDING" > "$CUR/mock/queue"; paste "${1:-}"; chk "c05b 111 이 있어도 안 낸다" refused "gbrlx111(9)"; }
c06() { mk_case c06; mkdir "$H/work/ibb_jobs/gbrlx010r2_5"; paste "${1:-}"; chk "c06 이미 돈 폴더가 있으면 안 낸다" refused "이미 돈 폴더가 있다"; }
c07() { mk_case c07; MOCK_SQ_RC=1 paste "${1:-}"; chk "c07 squeue 실패" refused "squeue 조회 실패"; chk "c07 아무것도 안 만듦" no_made; }
c08() { mk_case c08; MOCK_SI_OUT=infinite paste "${1:-}"; chk "c08 한도 없는 파티션이면 UNLIMITED" good "--dependency=afterany:436457" UNLIMITED
  mk_case c08b; MOCK_SI_OUT=6-23:59:59 paste "${1:-}"; chk "c08b 7 일보다 짧은 파티션" refused "7 일보다 짧다"
  mk_case c08c; MOCK_SI_OUT=$'14-00:00:00\n7-00:00:00' paste "${1:-}"; chk "c08c 한도가 두 가지로 읽힘" refused "시간 한도를 못 읽는다"
  mk_case c08d; MOCK_SI_OUT=garbage paste "${1:-}"; chk "c08d 한도 꼴을 모름" refused "시간 한도를 못 읽는다"
  mk_case c08e; MOCK_SI_EMPTY=1 paste "${1:-}"; chk "c08e 한도가 빈칸" refused "시간 한도를 못 읽는다"
  mk_case c08f; MOCK_SI_OUT=$'14-00:00:00\n14-00:00:00' paste "${1:-}"; chk "c08f 같은 줄이 여럿이면 하나로" good "--dependency=afterany:436457" 14-00:00:00; }
c09() { mk_case c09 "ho,me"; paste "${1:-}"; chk "c09 HOME 에 쉼표" refused "쉼표가 있다 ( HOME"
  mk_case c09b; PTH="$PTH:/a,b"; paste "${1:-}"; chk "c09b PATH 에 쉼표" refused "쉼표가 있다 ( PATH )"
  mk_case c09c; LD="$LD:/a,b"; paste "${1:-}"; chk "c09c LD_LIBRARY_PATH 에 쉼표" refused "쉼표가 있다 ( LD_LIBRARY_PATH )"; }
c10() { mk_case c10; LD="$H/apps/fakecuda/lib"; paste "${1:-}"; chk "c10 MPI 라이브러리를 못 찾음" refused "$TK_MPI_SO"
  mk_case c10b; rm "$H/apps/qe-7.4.1-gpu/bin/pw.x"; paste "${1:-}"; chk "c10b pw.x 없음" refused "ldd 가 pw.x 를 못 읽는다"
  mk_case c10c; tk_install_qe "$H" "$CUR/bin" drv; paste "${1:-}"; chk "c10c GPU 드라이버만 없는 것은 봐준다 (로그인 노드)" good "--dependency=afterany:436457" 14-00:00:00
  mk_case c10d; tk_install_qe "$H" "$CUR/bin" nompi; paste "${1:-}"; chk "c10d libmpi 가 링크 안 된 pw.x" refused "libmpi 가 안 풀린다"; }
c11() { mk_case c11; mkdir -p "$W/tools/wad"; echo old > "$W/tools/wad/gb_relax_rerun2.py"; paste "${1:-}"; chk "c11 옛 파일이 있으면 새 판으로 덮는다" good "--dependency=afterany:436457" 14-00:00:00
  mk_case c11b; echo x > "$W"; paste "${1:-}"; chk "c11b 그 자리에 파일이 있다" refused "폴더가 아니다"
  mk_case c11c; mkdir -p "$W/tools/wad/gb_relax_rerun2.py/x"; paste "${1:-}"; chk "c11c 파일을 못 푼다" refused "파일을 못 풀었다"
  mk_case c11d; rm -rf "$CUR/origin.git"; paste "${1:-}"; chk "c11d 가져오기 실패" refused "못 받았다"
  mk_case c11e; edit_origin 'git rm -q tools/electronic/watch_qe_chain_ibb.sh'; paste "${1:-}"; chk "c11e 가지에 파일이 없다" refused "파일을 못 풀었다"
  mk_case c11f; mkdir "$CUR/gb"; printf '#!/bin/bash\ncase " $* " in *" archive "*) "%s" "$@"; exit 1;; esac\nexec "%s" "$@"\n' "$(command -v git)" "$(command -v git)" > "$CUR/gb/git"; chmod +x "$CUR/gb/git"; PTH="$CUR/gb:$PTH"; paste "${1:-}"
  chk "c11f 받는 도중 git 이 실패 (받은 글은 온전해 보여도)" refused "파일을 못 풀었다"; }
c12() { mk_case c12; edit_origin 'echo "# x" >> tools/wad/gb_relax_rerun2.py'; paste "${1:-}"; chk "c12 도구가 검토한 판이 아니다" refused "sha256 이 다르다"
  mk_case c12b; edit_origin 'echo "# x" >> tools/wad/run_gb_relax_ibb.sbatch'; paste "${1:-}"; chk "c12b 실행기가 다르다" refused "sha256 이 다르다"
  mk_case c12c; edit_origin 'echo "# x" >> tools/lib/qe_gpu_runtime.sh'; paste "${1:-}"; chk "c12c 런타임이 다르다" refused "sha256 이 다르다"; chk "c12c 아무것도 안 만듦" no_made; }
c13() { mk_case c13; mv "$R1" "$R1.x"; paste "${1:-}"; chk "c13 r1 폴더 없음" refused "r1 폴더"
  mk_case c13b; echo >> "$R1/SHA256SUMS"; paste "${1:-}"; chk "c13b r1 봉인표가 다르다" refused "봉인 · PP 목록이 낼 때와 다르다"
  mk_case c13c; echo "$(printf a%.0s {1..64})  y.UPF" >> "$R1/PSEUDO_SHA256"; paste "${1:-}"; chk "c13c r1 PP 목록이 다르다" refused "봉인 · PP 목록이 낼 때와 다르다"
  mk_case c13d; echo x >> "$H/work/pseudo/s_pbe_v1.4.uspp.F.UPF"; paste "${1:-}"; chk "c13d 공용 UPF 가 바뀌었다" refused "UPF 가 목록과 다르다"; }
c14() { mk_case c14; truncate -s 90000 "$R1/tmp_02_open_relax_r1/02_open_relax_r1.save/charge-density.dat"; paste "${1:-}"; chk "c14 전하밀도가 잘렸으면 안 낸다 (도구의 까닭이 화면에)" refused "잘렸거나 다른 계산"; chk "c14 자국 없음 · 멈춘 자리 = 만들기" bash -c '[ ! -e "$1" ] && [ ! -e "$2" ] && grep -qF "이어받기를 못 만들었다" "$3"' _ "$IN" "$ST" "$CUR/out.txt"
  mk_case c14b; echo x >> "$R1/02_open_relax_r1.in"; paste "${1:-}"; chk "c14b r1 입력이 봉인과 다르다" refused "이 봉인과 다르다"
  mk_case c14c; rm -r "$R1/tmp_02_open_relax_r1"; paste "${1:-}"; chk "c14c 이어받을 폴더를 이미 지웠다" refused "임시 폴더"; }
c15() { mk_case c15; MOCK_SB_FAIL=1 paste "${1:-}"; chk "c15 sbatch 가 거절" refused "sbatch 가 거절했다"; local a; a=$(tree "$IN")$(tree "$ST"); paste "${1:-}"
  chk "c15 그 뒤 다시 붙이면 만들어 둔 것을 확인하고 낸다" good "--dependency=afterany:436457" 14-00:00:00; chk "c15 다시 만들지 않았다" bash -c '[ "$1" = "$2" ] && grep -qF "그대로 쓴다" "$3"' _ "$a" "$(tree "$IN")$(tree "$ST")" "$CUR/out.txt"; }
c16() { mk_case c16; MOCK_SB_FAIL=1 paste "${1:-}"; echo x > "$ST/02_open_relax_r2.wfc1"; paste "${1:-}"; chk "c16 이어받기 자리가 이미 쓰였으면 안 낸다" refused "이미 한 번 돌았거나"; }
c17() { mk_case c17; MOCK_SB_OUT="Submitted batch job 5" paste "${1:-}"; chk "c17 응답이 이상하면 '모른다' (끝 코드 11 · 다시 붙이지 말라)" bash -c '[ "$1" = 11 ] && grep -qF "다시 붙여넣지 말고" "$2" && ! grep -q "✅" "$2"' _ "$RC" "$CUR/out.txt"
  mk_case c17b; MOCK_SB_OUT="510001;ibb" paste "${1:-}"; chk "c17b '번호;클러스터' 꼴은 번호만" good "--dependency=afterany:436457" 14-00:00:00; }
c18() { mk_case c18; MOCK_NOW="PENDING · 까닭 QOSMaxWallDurationPerJobLimit · 시간 한도 14-00:00:00" paste "${1:-}"; chk "c18 시간 한도 때문에 못 도는 대기면 알린다" has "저절로 시작하지 않을 수 있다"
  mk_case c18b; paste "${1:-}"; chk "c18b 보통 대기 (Dependency) 는 안 알린다" bash -c '! grep -q "저절로 시작하지" "$1"' _ "$CUR/out.txt"; }
c19() { mk_case c19; MOCK_RES="ReservationName=maint StartTime=2027-01-02T09:00:00 EndTime=2027-01-03T09:00:00 Duration=1-00:00:00 Nodes=gpu[02-03] NodeCnt=2" paste "${1:-}"; chk "c19 예약이 있으면 보여 준다 (그래도 낸다)" bash -c 'grep -qF "예약이 있다" "$1" && grep -qF "StartTime=2027-01-02T09:00:00" "$1" && grep -q "✅" "$1"' _ "$CUR/out.txt"; }
c24() { mk_case c24; MOCK_AW=$'7-00:00:00|\n|' paste "${1:-}"; chk "c24 계정에 시간 한도가 있으면 알린다 (그래도 낸다)" bash -c 'grep -qF "계정에 시간 한도가 적혀 있다 (7-00:00:00 )" "$1" && grep -q "✅" "$1"' _ "$CUR/out.txt"
  mk_case c24b; paste "${1:-}"; chk "c24b 없으면 조용하다" bash -c '! grep -q "계정에 시간" "$1"' _ "$CUR/out.txt"; }
c20() { mk_case c20; ACCTV=proj paste "${1:-}"; chk "c20 ACCT 를 주면 -A 로 넘긴다" good "--dependency=afterany:436457" 14-00:00:00 1 "-A proj "; }
c21() { mk_case c21; paste "${1:-}"; [ "$RC" = 0 ] || { chk "c21 제출" false; return; }
  local J=$H/work/ibb_jobs/gbrlx010r2_510001 S
  ( cd "$H" && tk_run_job "$CUR/mock/sbatch_argv.1" 510001 "$CUR/run.log" ); local r=$?
  chk "c21 실제 실행기 종단 — rc 0 · 이완이 카드 R1 을 넘었다고 적음" bash -c '[ "$1" = 0 ] && grep -q "^RC=0 " "$2/done.txt" && [ -s "$2/02_open_relax_r2.receipt" ] && [ ! -e "$2/STOPPED.txt" ]' _ "$r" "$J"
  chk "c21 pw.x 가 이어받기 자리를 봤다 (카운터 0 1 0 · 전하밀도 · 검증된 PP 폴더)" bash -c 'grep -q "^0 1 0 .*pseudo_local$" "$1" && grep -q "charge-density.dat" "$1"' _ "$CUR/pw.log"
  mkdir -p "$CUR/w"; printf '#!/bin/bash\nexit 0\n' > "$CUR/w/squeue"; printf '#!/bin/bash\necho "COMPLETED 0-09:12:34 0:0"\n' > "$CUR/w/sacct"; chmod +x "$CUR/w/"*
  env -i PATH="$CUR/w:/usr/bin:/bin" HOME="$H" LANG=C.UTF-8 KIND="입계 이완" VERDICT=gates bash "$W/tools/electronic/watch_qe_chain_ibb.sh" 510001 > "$CUR/watch.txt" 2>&1
  chk "c21 감시 화면이 이 잡을 읽는다" bash -c 'grep -q "잡 510001" "$1" && grep -q "02_open_relax_r2" "$1" && ! grep -q "⛔" "$1"' _ "$CUR/watch.txt"
  [ "${SHOW:-0}" = 1 ] && sed 's/^/    │ /' "$CUR/watch.txt"
  rm "$CUR/mock/queue"; : > "$CUR/mock/queue"; : > "$CUR/mock/sbatch_calls"; paste "${1:-}"; chk "c21 돌고 난 뒤 또 붙이면 안 낸다" refused "이미 돈 폴더가 있다"; }
c22() { mk_case c22; mkdir -p "$CUR/nb"; for x in "$CUR/bin"/*; do ln -s "$x" "$CUR/nb/"; done; rm "$CUR/nb/sbatch"; PTH="$CUR/nb:/usr/bin:/bin"; paste "${1:-}"; chk "c22 sbatch 가 없는 곳 (다른 기계) 이면 바로 멈춤" refused "sbatch 가 없다"; }
c23() { mk_case c23; edit_origin 'printf "{}" > db/governance/decisions.json'; paste "${1:-}"; chk "c23 원장을 못 읽어도 제출은 하고 '?' 로 적는다" bash -c 'grep -qF "이 건: ?" "$1" && grep -q "✅" "$1"' _ "$CUR/out.txt"; }
c25() {  # 문서의 '붙일 줄' 그대로 — 스크립트를 가지에서 받아 지문을 보고 돌린다 (지문만 시험판 것으로 바꿔 끼운다)
  local L N; L=$(awk '/^```bash$/ { f = 1; next } /^```$/ { exit } f' "$DOC"); mk_case c25; edit_origin 'cp "$CUR_S" tools/wad/submit_gbrlx010r2_ibb.sh'; N=$(sha256sum < "$CUR_S" | cut -c1-64)
  [ "$(printf '%s\n' "$L" | wc -l)" = 1 ] || { chk "c25 붙일 줄이 한 줄" false; return; }
  line() { ( cd "$H" && env -i HOME="$H" USER=tester PATH="$PTH" LD_LIBRARY_PATH="$LD" LANG=C.UTF-8 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 PYTHONDONTWRITEBYTECODE=1 SQ_WAIT=0 MOCK_NOW="PENDING · 까닭 Dependency · 시간 한도 14-00:00:00" \
      bash --norc --noprofile -c "$1" ) > "$CUR/out.txt" 2>&1; RC=$?; }
  line "$L"; chk "c25 지문이 다르면 내지 않는다" bash -c '[ "$1" -ne 0 ] && [ "$2" = 0 ] && grep -qF "지문이 다르다 — 내지 않았다" "$3" && ! grep -q "== ①" "$3"' _ "$RC" "$(nsb)" "$CUR/out.txt"
  line "${L/$(sha256sum < "$SCR" | cut -c1-64)/$N}"; chk "c25 문서의 붙일 줄로 제출까지" good "--dependency=afterany:436457" 14-00:00:00
  line "${L/$(sha256sum < "$SCR" | cut -c1-64)/$N}"; chk "c25 큐에 걸린 뒤 다시 붙여도 하나만 (가짜 큐는 그대로라 만든 것을 다시 쓴다)" bash -c 'grep -qF "그대로 쓴다" "$1"' _ "$CUR/out.txt"; }
ALL="c01 c02 c03 c04 c05 c06 c07 c08 c09 c10 c11 c12 c13 c14 c15 c16 c17 c18 c19 c20 c21 c22 c23 c24 c25"

if [ "${1:-}" = --mutate ]; then
  MT=(); MO=(); MN=(); mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); }
  mut c01 '${DEP:+"--dependency=afterany$DEP"} ' ''
  mut c01 'afterany$DEP' 'afterok$DEP'
  mut c01 ' --no-requeue' ''
  mut c01 '-t "$LIMIT" --export' '-t 7-00:00:00 --export'
  mut c01 'W=$HOME/work/gbrlx010r2_tools;' 'W=$HOME/work/wt_gbsep;'
  mut c01 ' && git -C "$MAIN" update-ref -d "$FR" ||' ' ||'
  mut c01 "| grep -v '^SUMS_SHA256='" ''
  mut c01 'gbrlx110*) printf' 'nomatch*) printf'
  mut c01 'if x.get("id") == sys.argv[2]' 'if x.get("decision_id") == sys.argv[2]'
  mut c24 '[ -z "$AW" ] || say' 'true || say'
  mut c03 'DEP="$DEP:$id"' 'DEP=":$id"'
  mut c03 'gbrlx*|r0p*) OTHER' '*) OTHER'
  mut c04 'gbrlx010r2*) stop' 'gbrlx010r2x*) stop'
  mut c05 'gbrlx*|r0p*) OTHER' 'gbrlx*) OTHER'
  mut c05 '[ -z "$OTHER" ] || stop' 'true || stop'
  mut c06 '[ -z "$OLD" ] || stop' 'true || stop'
  mut c07 'stop "squeue 조회 실패 — 큐를 못 본다"' 'true'
  mut c08 'if [ "$S" = inf ]; then LIMIT=UNLIMITED; else' 'if false; then :; else'
  mut c08 '[ "$S" -ge 604800 ] ||' 'true ||'
  mut c08 '[ -n "$S" ] || stop' 'true || stop'
  mut c08 ' | sort -u) || stop "sinfo' ') || stop "sinfo'
  mut c09 '[ -z "$C" ] || stop' 'true || stop'
  mut c10 '[ -z "$NF" ] || stop' 'true || stop'
  mut c10 'if (n != "libcuda.so.1") print n' 'print n'
  mut c10 'stop "ldd 에 libmpi 가' 'true "ldd 에 libmpi 가'
  mut c10 'stop "ldd 가 pw.x' 'true "ldd 가 pw.x'
  mut c11 '[ ! -e "$W" ] || [ -d "$W" ] || stop' 'true || stop'
  mut c11 '|| stop "파일을 못 풀었다"' '|| true'
  mut c11 'set -o pipefail; ' ''
  mut c11 '|| stop "GitHub' '|| true "GitHub'
  mut c12 '|| stop "실행기 · 런타임' '|| true "실행기 · 런타임'
  mut c12 $'de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53  tools/lib/qe_gpu_runtime.sh\n' ''
  mut c12 $'a2c302fdae8c3c436003d6e0a587763b05f3c9c079e309bc1f8814563b9fd0f3  tools/wad/run_gb_relax_ibb.sbatch\n' ''
  mut c13 '"$R1_SUMS  SHA256SUMS" "$PP_SUMS  PSEUDO_SHA256" | sha256sum -c --quiet - ) || stop "r1' '"$PP_SUMS  PSEUDO_SHA256" | sha256sum -c --quiet - ) || stop "r1'
  mut c13 '"$R1_SUMS  SHA256SUMS" "$PP_SUMS  PSEUDO_SHA256" | sha256sum -c --quiet - ) || stop "r1' '"$R1_SUMS  SHA256SUMS" | sha256sum -c --quiet - ) || stop "r1'
  mut c13 'sha256sum -c --quiet "$R1/PSEUDO_SHA256" ) || stop' 'true ) || stop'
  mut c13 '[ -d "$R1" ] || stop' 'true || stop'
  mut c14 '[ "$RC" = 0 ] || stop' 'true || stop'
  mut c15 '|| stop "sbatch 가 거절했다 (위 줄)"' '|| true'
  mut c17 "printf '%s\\n' \"\$J\" | grep -qxE '[0-9]+' ||" 'true ||'
  mut c17 'J=${J_RAW%%;*}' 'J=$J_RAW'
  mut c18 '*Limit*\ ·\ 시간*' '*zzz*'
  mut c18 '*Limit*\ ·\ 시간*' '*'
  mut c19 '[ -z "$RSV" ] || say' 'true || say'
  mut c20 '${ACCT:+-A "$ACCT"} ' ''
  mut c21 '--gres=gpu:rtx3090:3' '--gres=gpu:rtx3090:2'
  mut c21 ',EXPECTED_SUMS_SHA256="$SUMS"' ''
  mut c21 ',LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}"' ''
  mut c22 'for x in squeue sinfo sbatch' 'for x in squeue sinfo'
  red=0; tot=0
  for i in "${!MT[@]}"; do
    want "${MT[$i]}" || continue
    tot=$((tot+1)); MB=${BLOCK/"${MO[$i]}"/"${MN[$i]}"}
    if [ "$MB" = "$BLOCK" ]; then echo "  ⚠ 변이 $tot (${MT[$i]}) — 찾을 글이 없다: ${MO[$i]}"; continue; fi
    b0=$bad; ${MT[$i]} "$MB" > "$T/m.log" 2>&1
    if [ "$bad" -gt "$b0" ]; then red=$((red+1)); else echo "  ✗ 변이 $tot (${MT[$i]}) 초록으로 남음 — $(printf '%s' "${MO[$i]}" | head -1 | cut -c1-70)"; fi
    bad=$b0
  done
  echo "변이 $red/$tot 빨강"; [ "$red" = "$tot" ]; exit $?
fi
CUR=$B0; : > "$B0/out.txt"; export CUR_S=$B0/script.sh; printf '%s\n' "$BLOCK" > "$CUR_S"
chk "s01 스크립트 문법 (bash -n)" bash -n "$SCR"
chk "s02 도구 지문이 지금 도구와 같다 (또는 아직 자리표시)" bash -c 'grep -qF "$1  tools/wad/gb_relax_rerun2.py" "$2" || grep -qF "@TOOL_SHA@" "$2"' _ "$TOOL_SHA" "$SCR"
chk "s03 실행기 · 런타임 지문이 저장소와 같다" bash -c 'cd "$1" && sed -n "s/^PINS=.//;/^[0-9a-f]\{64\}  tools\//p" tools/wad/submit_gbrlx010r2_ibb.sh | tr -d "\047" | grep -v gb_relax_rerun2 | { cat; sed -n "s/^PINS=\x27//p" tools/wad/submit_gbrlx010r2_ibb.sh; } | sort -u | sha256sum -c --quiet -' _ "$REPO"
chk "s04 봉인된 r1 지문이 저장소와 같다" bash -c 'cd "$1" && grep -qF "R1_SUMS=$(sha256sum < SHA256SUMS | cut -c1-64) " "$2" && grep -qxF "PP_SUMS=$(sha256sum < PSEUDO_SHA256 | cut -c1-64)" "$2"' _ "$R1IN" "$SCR"
chk "s05 문서의 붙일 줄에 지금 스크립트의 지문이 있다" grep -qF "echo \"$(sha256sum < "$SCR" | cut -c1-64)  \$S\"" "$DOC"
for c in $ALL; do want "$c" && $c; done
echo "통과 $ok · 실패 $bad$FAILED"; [ "$bad" = 0 ]
