#!/usr/bin/env bash
# =============================================================================
# test_submit_gbxslab.sh — Xie 판 대조 계산 제출 스크립트 (tools/wad/submit_gbxslab_ibb.sh) 를 가짜 HOME 에서 돌려 본다
#
#   bash tools/wad/test_submit_gbxslab.sh            # 양성 · 음성 · 실제 실행기와 판독 도구까지
#   bash tools/wad/test_submit_gbxslab.sh --mutate   # 스크립트 검사를 하나씩 끄고 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="c01 c12" · VERBOSE=1
#
# 진짜: 제출 스크립트 · 실행기 run_gb_sep_ibb.sbatch · 런타임 lib · 감시 도구 · 봉인 입력 · 판독 도구 · 결정 원장의 그 항목 · git · ldd · sha256sum
# 가짜: HOME · bare origin · squeue · sinfo · scontrol · sbatch · pw.x (진짜 ELF — stage2_submit_testkit.sh) · mpirun · nvidia-smi · P/Cl UPF
# 못 하는 것: ibb 의 진짜 Slurm (자리가 언제 나는지) · 진짜 pw.x 의 메모리와 수렴 ·
#   정본 P/Cl UPF (저장소에 없다 — PP 목록 지문만 가짜 값으로 바꿔 끼운다)
# =============================================================================
set -u
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 PYTHONDONTWRITEBYTECODE=1
for k in $(env | sed -n 's/^\(GIT_CONFIG_\(COUNT\|KEY_[0-9]*\|VALUE_[0-9]*\)\)=.*/\1/p'); do unset "$k"; done
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
SCR=$REPO/tools/wad/submit_gbxslab_ibb.sh
DOC=$REPO/kb/projects/dem_req03_xie_slab_control_2026_12_23.md
I=db/inputs/dem_req03_gb_xslab_2026_12_23/run
PPSRC=$REPO/db/inputs/li2s_neb_cellconv_2026_10_09/pseudo
BR=claude/friendly-meitner-lldvar
DEC=D-2026-12-23-dem-req03-xie-slab-control
. "$REPO/tools/wad/stage2_submit_testkit.sh"
T=$(mktemp -d "${TMPDIR:-/tmp}/s2xs.XXXXXX") && [ -d "$T" ] || { echo "⛔ 임시 폴더를 못 만든다"; exit 2; }
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || { chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"; }' EXIT
tk_init "$T" || exit 2

# ── 밑그림: 가짜 PP · origin (한 번만 만들고 경우마다 베낀다) ─────────────────────────────────────────────
B0=$T/base; mkdir -p "$B0/pseudo" "$B0/src"/{tools/wad,tools/lib,tools/electronic,db/governance,"$I"}
cp "$PPSRC/li_pbe_v1.4.uspp.F.UPF" "$PPSRC/s_pbe_v1.4.uspp.F.UPF" "$B0/pseudo/"
printf 'fake P UPF\n' > "$B0/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"; printf 'fake Cl UPF\n' > "$B0/pseudo/cl_pbe_v1.4.uspp.F.UPF"
cp "$REPO/$I"/* "$B0/src/$I/"; REAL_PP=$(sha256sum < "$REPO/$I/PSEUDO_SHA256" | cut -c1-64)
sed -i -e "s/^[0-9a-f]\{64\}  P\.pbe/$(sha256sum < "$B0/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF" | cut -c1-64)  P.pbe/" \
       -e "s/^[0-9a-f]\{64\}  cl_pbe/$(sha256sum < "$B0/pseudo/cl_pbe_v1.4.uspp.F.UPF" | cut -c1-64)  cl_pbe/" "$B0/src/$I/PSEUDO_SHA256"
MOCK_PP=$(sha256sum < "$B0/src/$I/PSEUDO_SHA256" | cut -c1-64)
cp "$REPO/tools/wad/run_gb_sep_ibb.sbatch" "$B0/src/tools/wad/"; cp "$REPO/tools/lib/qe_gpu_runtime.sh" "$REPO/tools/lib/job_collect.py" "$B0/src/tools/lib/"; cp "$REPO/tools/electronic/watch_qe_chain_ibb.sh" "$B0/src/tools/electronic/"
python3 -B - "$REPO/db/governance/decisions.json" "$DEC" > "$B0/src/db/governance/decisions.json" <<'PY' || { echo "⛔ 진짜 원장에 이 결정이 하나로 있지 않다"; exit 2; }
import json, sys                                                  # 진짜 원장의 그 항목 그대로 (열쇠 이름이 바뀌면 여기서 안다)
d = [x for x in json.load(open(sys.argv[1], encoding="utf-8"))["decisions"] if sys.argv[2] in x.values()]
assert len(d) == 1
json.dump({"decisions": [{"id": "D-other", "decision_state": "active"}, *d]}, sys.stdout, ensure_ascii=False)
PY
python3 -B - "$REPO" "$B0" <<'PY' || exit 2
import os, sys                                                    # 가짜 pw.x 가 뱉을 출력 — W_ctrl 이 저자 값 + 0.02 · − 0.03 이 되는 에너지 (판독까지 이어 본다)
sys.path.insert(0, os.path.join(sys.argv[1], "tools", "wad"))
import json, gb_xie_slab_control as x
g = x.g; man = json.load(open(os.path.join(sys.argv[1], "db/inputs/dem_req03_gb_xslab_2026_12_23/run/manifest.json"), encoding="utf-8"))
for p, dd in zip(man["points"], (0.02, -0.03)):
    w = p["w_ad_authors_J_m2"] + dd; e = (w * 2 * p["area_A2"] / g.EV_A2_TO_J_M2 / g.RY_EV + x.gb_energy(x.FACES[p["face"]])) / 2
    open(os.path.join(sys.argv[2], p["tag"] + ".fake"), "w").write(f"     number of atoms/cell      =           78\n     number of k points=     4  Gaussian smearing\n     iteration #  1\n     convergence has been achieved in  12 iterations\n!    total energy              =   {e:.8f} Ry\n   JOB DONE.\n")
PY
gc() { git -C "$1" -c user.name=t -c user.email=t@t add -A && git -C "$1" -c user.name=t -c user.email=t@t commit -q -m "$2"; }
echo old > "$B0/src/OLD"; git -C "$B0/src" init -q -b "$BR" && gc "$B0/src" old && rm "$B0/src/OLD" && gc "$B0/src" tip && git clone -q --bare "$B0/src" "$B0/origin.git" || exit 2
git -C "$B0/origin.git" config uploadpack.allowFilter true && git -C "$B0/origin.git" config uploadpack.allowAnySHA1InWant true || exit 2      # ibb 의 복제본은 파일 내용을 그때그때 받는다 (--filter=blob:none)
OLD=$(git -C "$B0/src" rev-parse HEAD~1)
BLOCK=$(cat "$SCR"); BLOCK=${BLOCK//"$REAL_PP"/"$MOCK_PP"}; [ "$BLOCK" != "$(cat "$SCR")" ] || { echo "⛔ PP 지문을 못 바꿔 끼웠다"; exit 2; }

ok=0; bad=0; FAILED=""
want() { [ -z "${ONLY:-}" ] || grep -qw -- "$1" <<< "$ONLY"; }
chk() {
  local n=$1; shift
  if "$@"; then ok=$((ok+1)); [ -z "${VERBOSE:-}" ] || echo "  ✓ $n"; else
    bad=$((bad+1)); FAILED="$FAILED · $n"; echo "  ✗ $n"
    [ -z "${VERBOSE:-}" ] || tail -14 "$CUR/out.txt" | sed 's/^/      │ /'
  fi
}
Q110='436457 rtx3090 RUNNING gbrlx110'; QDEM='437001 rtx3090 RUNNING w1h h9'
mk_case() {  # $1 = 이름 · $2 = HOME 폴더 이름
  CUR=$T/$1; H=$CUR/${2:-home}; chmod -R u+w "$CUR" 2>/dev/null; rm -rf "$CUR"; mkdir -p "$H/work/ibb_jobs"
  cp -r "$B0/origin.git" "$CUR/origin.git"; git clone -q --filter=blob:none --no-checkout "file://$CUR/origin.git" "$H/work/Yonghoon-DEM-DFT" 2>/dev/null
  git -C "$H/work/Yonghoon-DEM-DFT" worktree add -q --detach "$H/work/wt_gbsep" "$OLD"      # 110 이 쓰는 폴더
  cp -r "$B0/pseudo" "$H/work/pseudo"; mkdir "$H/work/ibb_jobs/gbrlx110_436457"
  tk_install_qe "$H" "$CUR/bin" && tk_mock_slurm "$CUR/bin" "$CUR/mock"
  cat > "$CUR/bin/squeue" <<X
#!/bin/bash
[ -n "\${MOCK_SQ_RC:-}" ] && { echo "squeue: error" >&2; exit "\$MOCK_SQ_RC"; }
case " \$* " in *" -j "*) [ -n "\${MOCK_NOW:-}" ] && printf '%s\n' "\$MOCK_NOW";; *"%i %P %T %j"*) cat "$CUR/mock/queue";; *) echo "모르는 꼴" >&2; exit 9;; esac
exit 0
X
  printf '#!/bin/bash\n[ -n "${MOCK_RES:-}" ] && printf "%%s\\n" "$MOCK_RES" || echo "No reservations in the system"\n' > "$CUR/bin/scontrol"
  chmod +x "$CUR/bin/squeue" "$CUR/bin/scontrol"
  printf '%s\n' "$Q110" "$QDEM" > "$CUR/mock/queue"
  PTH="$CUR/bin:/usr/local/bin:/usr/bin:/bin"; LD=$TK_LD; W=$H/work/gbxslab_tools
  cat > "$H/apps/qe-7.4.1-gpu/bin/pw.x.sh" <<X
f=\$4; n=\$(basename "\$f" .in); echo "\$n \$ESPRESSO_PSEUDO \$OMP_NUM_THREADS" >> "$CUR/pw.log"; o=\$(sed -n "s/^    outdir      = '\(.*\)'\$/\1/p" "\$f"); mkdir -p "\$o"; echo x > "\$o/wfc"
printf '0, 9100\n' >> gpumem.csv; cat "$B0/\$n.fake"
X
}
paste() {  # $1 = 스크립트 글 (기본 = 진짜)
  printf '%s\n' "${1:-$BLOCK}" > "$CUR/s.sh"
  local -a xe=(); [ "$LD" = unset ] || xe+=(LD_LIBRARY_PATH="$LD")
  ( cd "$H" && env -i HOME="$H" USER=tester PATH="$PTH" LANG=C.UTF-8 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 PYTHONDONTWRITEBYTECODE=1 SQ_WAIT=0 \
      MOCK_SQ_RC="${MOCK_SQ_RC:-}" MOCK_SI_RC="${MOCK_SI_RC:-}" MOCK_SI_EMPTY="${MOCK_SI_EMPTY:-0}" MOCK_SI_OUT="${MOCK_SI_OUT:-}" MOCK_RES="${MOCK_RES:-}" \
      MOCK_NOW="${MOCK_NOW-PENDING · 까닭 Dependency · 시간 한도 14-00:00:00}" MOCK_SB_FAIL="${MOCK_SB_FAIL:-0}" MOCK_SB_OUT="${MOCK_SB_OUT:-}" MOCK_SB_EMPTY="${MOCK_SB_EMPTY:-0}" \
      ${xe[@]+"${xe[@]}"} ${ACCTV:+ACCT="$ACCTV"} bash --norc --noprofile "$CUR/s.sh" ) > "$CUR/out.txt" 2>&1
  RC=$?
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
nsb() { wc -l < "$CUR/mock/sbatch_calls" | tr -d ' '; }
refused() { [ "$RC" -ne 0 ] && has "⛔ 멈췄다 — 내지 않았다" && ! has "✅" && [ "$(nsb)" = 0 ] && has "$1"; }
good() {  # $1 = 시간 · $2 = -A 조각 — 인자를 글자 그대로 본다 (앞 잡 --dependency 가 붙으면 빨강)
  [ "$RC" = 0 ] && has "✅ 냈다 (gbxslab = 잡 510001)" && ! has "⛔" && [ "$(nsb)" = 1 ] \
    && [ "$(tail -1 "$CUR/mock/sbatch_calls")" = "--parsable ${2:-}-J gbxslab --no-requeue --output=$H/work/ibb_jobs/%x_%j.log --gres=gpu:rtx3090:1 -c 4 -t $1 --export=NGPU=1,SRC=$W/$I,REPO=$W,HOME=$H,PATH=$PTH,LD_LIBRARY_PATH=$LD $W/tools/wad/run_gb_sep_ibb.sbatch" ]
}
edit_origin() {  # $1 = 사본에서 돌릴 명령 — origin 끝 판을 고친다
  git clone -q "$CUR/origin.git" "$CUR/ed" && ( cd "$CUR/ed" && eval "$1" ) && gc "$CUR/ed" ed && git -C "$CUR/ed" push -q origin "$BR"
}

c01() { mk_case c01; local b; b=$(git -C "$H/work/wt_gbsep" rev-parse HEAD); paste "${1:-}"
  chk "c01 다른 잡이 돌고 있어도 기다리지 않는다 — 인자 그대로 (앞 잡 없음 · 한 장 · CPU 4 · 14 일)" good 14-00:00:00
  chk "c01 받은 파일은 아홉 · 110 폴더와 임시 가지는 그대로" bash -c '[ "$(cd "$1" && find . -type f | wc -l)" = 9 ] && [ "$(git -C "$2" rev-parse HEAD)" = "$3" ] && [ -z "$(git -C "$2" status --porcelain)" ] && [ -z "$(git -C "$2" for-each-ref refs/gbfetch)" ]' _ "$W" "$H/work/wt_gbsep" "$b"
  chk "c01 화면 — 도는 잡 이름 · 결정 · 감시 줄 · 큐 상태" bash -c 'grep -qF "gbrlx110(436457)" "$1" && grep -qF "w1h h9(437001)" "$1" && grep -qF "결정 active" "$1" && grep -qF "watch_qe_chain_ibb.sh 510001" "$1" && grep -qF "까닭 Dependency" "$1" && ! grep -qF "$2" "$1"' _ "$CUR/out.txt" "$H"; }
c02() { mk_case c02; : > "$CUR/mock/queue"; paste "${1:-}"; chk "c02 도는 GPU 잡이 없어도 같다" good 14-00:00:00; chk "c02 그 말을 화면에" has "지금 도는 GPU 잡: 없음"; }
c03() { mk_case c03; printf '%s\n' "$QDEM" "436627 rtx3090 PENDING gbrlx010r2" "412127 cpu RUNNING w1h_t16" "5 rtx3090 COMPLETING old" "88_[1-9] rtx3090 PENDING arr" > "$CUR/mock/queue"; paste "${1:-}"
  chk "c03 대기 · CPU · 끝나는 중 · 배열 잡이 섞여 있어도 낸다" good 14-00:00:00
  chk "c03 도는 GPU 잡과 기다리는 GPU 잡을 나눠 보여 준다" bash -c 'grep -qF "지금 도는 GPU 잡: w1h h9(437001) —" "$1" && grep -qxF "  · 기다리는 다른 GPU 잡: gbrlx010r2(436627) arr(88_[1-9])" "$1"' _ "$CUR/out.txt"; }
c04() { mk_case c04; printf '%s\n' "$Q110" "510000 rtx3090 PENDING gbxslab" > "$CUR/mock/queue"; paste "${1:-}"; chk "c04 이미 걸려 있으면 안 낸다" refused "gbxslab 이 이미 큐에 있다 (잡 510000 · PENDING)"; }
c05() { mk_case c05; mkdir "$H/work/ibb_jobs/gbxslab_5"; paste "${1:-}"; chk "c05 이미 돈 폴더가 있으면 안 낸다" refused "이미 돈 폴더가 있다"; }
c06() { mk_case c06; MOCK_SQ_RC=1 paste "${1:-}"; chk "c06 squeue 실패" refused "squeue 조회 실패"; chk "c06 아무것도 안 만듦" [ ! -e "$W" ]; }
c07() { mk_case c07; MOCK_SI_OUT=infinite paste "${1:-}"; chk "c07 한도 없는 파티션이면 UNLIMITED" good UNLIMITED
  mk_case c07b; MOCK_SI_OUT=23:59:59 paste "${1:-}"; chk "c07b 하루보다 짧은 파티션" refused "하루보다 짧다"
  mk_case c07c; MOCK_SI_OUT=$'14-00:00:00\n7-00:00:00' paste "${1:-}"; chk "c07c 한도가 두 가지" refused "시간 한도를 못 읽거나"
  mk_case c07d; MOCK_SI_EMPTY=1 paste "${1:-}"; chk "c07d 한도가 빈칸" refused "시간 한도를 못 읽거나"
  mk_case c07e; MOCK_SI_RC=1 paste "${1:-}"; chk "c07e sinfo 실패" refused "시간 한도를 못"; }
c08() { mk_case c08 "ho,me"; paste "${1:-}"; chk "c08 HOME 에 쉼표" refused "쉼표가 있다 ( HOME"
  mk_case c08b; PTH="$PTH:/a,b"; paste "${1:-}"; chk "c08b PATH 에 쉼표" refused "쉼표가 있다 ( PATH )"
  mk_case c08c; LD="$LD:/a,b"; paste "${1:-}"; chk "c08c LD_LIBRARY_PATH 에 쉼표" refused "쉼표가 있다 ( LD_LIBRARY_PATH )"; }
c09() { mk_case c09; LD="$H/apps/fakecuda/lib"; paste "${1:-}"; chk "c09 MPI 라이브러리를 못 찾음" refused "$TK_MPI_SO"
  mk_case c09b; rm "$H/apps/qe-7.4.1-gpu/bin/pw.x"; paste "${1:-}"; chk "c09b pw.x 없음" refused "ldd 가 pw.x 를 못 읽는다"
  mk_case c09c; tk_install_qe "$H" "$CUR/bin" drv; paste "${1:-}"; chk "c09c GPU 드라이버만 없는 것은 봐준다 (로그인 노드)" good 14-00:00:00
  mk_case c09d; tk_install_qe "$H" "$CUR/bin" nompi; paste "${1:-}"; chk "c09d libmpi 가 링크 안 된 pw.x" refused "libmpi 가 안 풀린다"; }
c10() { mk_case c10; mkdir -p "$W/tools/wad"; echo old > "$W/tools/wad/run_gb_sep_ibb.sbatch"; paste "${1:-}"; chk "c10 옛 파일이 있으면 새 판으로 덮는다" good 14-00:00:00
  mk_case c10b; echo x > "$W"; paste "${1:-}"; chk "c10b 그 자리에 파일이 있다" refused "폴더가 아니다"
  mk_case c10c; rm -rf "$CUR/origin.git"; paste "${1:-}"; chk "c10c 가져오기 실패" refused "못 받았다"
  mk_case c10d; edit_origin 'git rm -q tools/electronic/watch_qe_chain_ibb.sh'; paste "${1:-}"; chk "c10d 가지에 파일이 없다" refused "파일을 못 풀었다"
  mk_case c10e; mkdir "$CUR/gb"; printf '#!/bin/bash\ncase " $* " in *" archive "*) "%s" "$@"; exit 1;; esac\nexec "%s" "$@"\n' "$(command -v git)" "$(command -v git)" > "$CUR/gb/git"; chmod +x "$CUR/gb/git"; PTH="$CUR/gb:$PTH"; paste "${1:-}"
  chk "c10e 받는 도중 git 이 실패 (받은 글은 온전해 보여도)" refused "파일을 못 풀었다"; }
c11() { local f; for f in tools/wad/run_gb_sep_ibb.sbatch tools/lib/qe_gpu_runtime.sh "$I/SHA256SUMS" "$I/PSEUDO_SHA256"; do
    mk_case c11; edit_origin "echo '# x' >> $f"; paste "${1:-}"; chk "c11 검토한 판이 아니다 — ${f##*/}" refused "sha256 이 다르다"; done
  mk_case c11b; edit_origin "echo '! x' >> $I/02_xie_slab_010.in"; paste "${1:-}"; chk "c11b 입력 하나가 봉인과 다르다" refused "입력이 봉인과 다르다"
  mk_case c11c; mkdir -p "$W/$I"; echo x > "$W/$I/03_other.in"; paste "${1:-}"; chk "c11c 입력 폴더에 다른 단계가 남아 있다" refused "다른 단계가 섞여 있다"
  mk_case c11d; echo x >> "$H/work/pseudo/s_pbe_v1.4.uspp.F.UPF"; paste "${1:-}"; chk "c11d 공용 UPF 가 바뀌었다" refused "UPF 가 목록과 다르다"
  mk_case c11e; edit_origin 'sed -i "s/\"decision_state\": \"active\", \"status\"/\"decision_state\": \"proposed\", \"status\"/" db/governance/decisions.json && grep -q proposed\", db/governance/decisions.json'; paste "${1:-}"; chk "c11e 결정이 active 가 아니다" refused "active 가 아니다 (proposed)"
  mk_case c11f; edit_origin 'printf "{}" > db/governance/decisions.json'; paste "${1:-}"; chk "c11f 원장을 못 읽는다" refused "active 가 아니다 (?)"; }
c12() { mk_case c12; MOCK_SB_FAIL=1 paste "${1:-}"; chk "c12 sbatch 가 거절" refused "sbatch 가 거절했다"; paste "${1:-}"; chk "c12 그 뒤 다시 붙이면 낸다" good 14-00:00:00
  mk_case c12b; MOCK_SB_OUT="Submitted batch job 5" paste "${1:-}"; chk "c12b 응답이 이상하면 '모른다' (끝 코드 11 · 다시 붙이지 말라)" bash -c '[ "$1" = 11 ] && grep -qF "다시 붙여넣지 말고" "$2" && ! grep -q "✅" "$2"' _ "$RC" "$CUR/out.txt"
  mk_case c12c; MOCK_SB_OUT="510001;ibb" paste "${1:-}"; chk "c12c '번호;클러스터' 꼴은 번호만" good 14-00:00:00; }
c13() { mk_case c13; MOCK_NOW="PENDING · 까닭 QOSMaxWallDurationPerJobLimit · 시간 한도 14-00:00:00" paste "${1:-}"; chk "c13 시간 한도 때문에 못 도는 대기면 알린다" has "저절로 시작하지 않을 수 있다"
  mk_case c13b; paste "${1:-}"; chk "c13b 보통 대기 (Dependency) 는 안 알린다" bash -c '! grep -q "저절로 시작하지" "$1"' _ "$CUR/out.txt"
  mk_case c13c; MOCK_RES="ReservationName=maint StartTime=2027-01-02T09:00:00 EndTime=2027-01-03T09:00:00 Duration=1-00:00:00 Nodes=gpu[02-03] NodeCnt=2" paste "${1:-}"; chk "c13c 예약이 있으면 보여 준다 (그래도 낸다)" bash -c 'grep -qF "예약이 있다" "$1" && grep -qF "StartTime=2027-01-02" "$1" && grep -q "✅" "$1"' _ "$CUR/out.txt"; }
c14() { mk_case c14; ACCTV=proj paste "${1:-}"; chk "c14 ACCT 를 주면 -A 로 넘긴다" good 14-00:00:00 "-A proj "; }
c15() { mk_case c15; mkdir -p "$CUR/nb"; for x in "$CUR/bin"/*; do ln -s "$x" "$CUR/nb/"; done; rm "$CUR/nb/sbatch"; PTH="$CUR/nb:/usr/bin:/bin"; paste "${1:-}"; chk "c15 sbatch 가 없는 곳 (다른 기계) 이면 바로 멈춤" refused "sbatch 가 없다"; }
c16() { mk_case c16; paste "${1:-}"; [ "$RC" = 0 ] || { chk "c16 제출" false; return; }
  local J=$H/work/ibb_jobs/gbxslab_510001 r
  ( cd "$H" && tk_run_job "$CUR/mock/sbatch_argv.1" 510001 "$CUR/run.log" ); r=$?
  chk "c16 실제 실행기 종단 — 두 판이 차례로 · rc 0 · 임시 폴더 정리" bash -c '[ "$1" = 0 ] && grep -q "^RC=0 " "$2/done.txt" && [ ! -e "$2/STOPPED.txt" ] && [ "$(cut -d" " -f1 "$3" | tr "\n" " ")" = "01_xie_slab_111 02_xie_slab_010 " ] && ! ls -d "$2"/tmp_* 2>/dev/null | grep -q .' _ "$r" "$J" "$CUR/pw.log"
  sed -i "s/$MOCK_PP/$REAL_PP/" "$CUR/out.txt"; python3 -B "$REPO/tools/wad/gb_xie_slab_control.py" read --dir "$J" --input "$REPO/$I" --json "$CUR/read.json" > "$CUR/read.txt" 2>&1
  chk "c16 판독 도구가 이 폴더를 읽는다 (둘 다 문턱 안 · 화면에 값 없음)" bash -c '[ "$(grep -c "문턱 안" "$1")" = 2 ] && grep -q "설정은 맞다" "$1" && ! grep -q "J/m" "$1"' _ "$CUR/read.txt"
  mkdir -p "$CUR/w"; printf '#!/bin/bash\nexit 0\n' > "$CUR/w/squeue"; printf '#!/bin/bash\necho "COMPLETED 0-01:12:34 0:0"\n' > "$CUR/w/sacct"; chmod +x "$CUR/w/"*
  env -i PATH="$CUR/w:/usr/bin:/bin" HOME="$H" LANG=C.UTF-8 KIND="Xie 판 대조" VERDICT=none bash "$W/tools/electronic/watch_qe_chain_ibb.sh" 510001 > "$CUR/watch.txt" 2>&1
  chk "c16 감시 화면이 이 잡을 읽는다" bash -c 'grep -q "잡 510001" "$1" && grep -q "02_xie_slab_010" "$1" && grep -q "판정   없음" "$1" && ! grep -q "⛔" "$1"' _ "$CUR/watch.txt"
  [ "${SHOW:-0}" = 1 ] && sed 's/^/    │ /' "$CUR/watch.txt"
  : > "$CUR/mock/queue"; : > "$CUR/mock/sbatch_calls"; paste "${1:-}"; chk "c16 돌고 난 뒤 또 붙이면 안 낸다" refused "이미 돈 폴더가 있다"; }
c17() {  # 문서의 '붙일 줄' 그대로 — 스크립트를 가지에서 받아 지문을 보고 돌린다 (지문만 시험판 것으로 바꿔 끼운다)
  local L N S; L=$(awk '/^```bash$/ { f = 1; next } /^```$/ { exit } f' "$DOC"); mk_case c17; printf '%s\n' "${1:-$BLOCK}" > "$CUR/v.sh"; export CUR_S=$CUR/v.sh; edit_origin 'cp "$CUR_S" tools/wad/submit_gbxslab_ibb.sh'; N=$(sha256sum < "$CUR_S" | cut -c1-64); S=$(sha256sum < "$SCR" | cut -c1-64)
  [ "$(printf '%s\n' "$L" | wc -l)" = 1 ] && [ "$(grep -o "$S" <<< "$L" | wc -l)" = 1 ] || { chk "c17 붙일 줄이 한 줄이고 지금 스크립트의 지문을 담고 있다" false; return; }
  line() { ( cd "$H" && env -i HOME="$H" USER=tester PATH="$PTH" LD_LIBRARY_PATH="$LD" LANG=C.UTF-8 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 PYTHONDONTWRITEBYTECODE=1 SQ_WAIT=0 MOCK_NOW="PENDING · 까닭 Dependency · 시간 한도 14-00:00:00" \
      bash --norc --noprofile -c "$1" ) > "$CUR/out.txt" 2>&1; RC=$?; }
  line "$L"; chk "c17 지문이 다르면 내지 않는다" bash -c '[ "$1" -ne 0 ] && [ "$2" = 0 ] && grep -qF "지문이 다르다 — 내지 않았다" "$3" && ! grep -q "== ①" "$3"' _ "$RC" "$(nsb)" "$CUR/out.txt"
  line "${L/$S/$N}"; chk "c17 문서의 붙일 줄로 제출까지" good 14-00:00:00; }
c18() {  # 돌린 뒤 문서의 '결과 올리기' 줄 그대로 → 원격에서 받아 판독까지
  # 그 줄은 12-23 에 붙이고 끝났다 (문서는 그대로 둔다). 올리는 도구는 그 뒤 여러 폴더용으로 고쳐서 (응력 셋), 문서가 붙든 옛 지문만 지금 도구의 것으로 바꿔 끼운다.
  local L D N P=542c25c817d5858cad9e6c8f452bc69a4185aee3286249c07d1ff6d56f824dcb; L=$(awk '/^```bash$/ { f = 1; next } /^```$/ { f = 0 } f' "$DOC" | grep job_collect.py); L=${L/$P/$(sha256sum < "$REPO/tools/lib/job_collect.py" | cut -c1-64)}; mk_case c18; paste "${1:-}"; [ "$RC" = 0 ] || { chk "c18 제출" false; return; }
  up() { ( cd "$H" && env -i HOME="$H" USER=tester PATH="$PTH" LANG="${2:-C.UTF-8}" GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 PYTHONDONTWRITEBYTECODE=1 MOCK_NOW="${3:-}" bash --norc --noprofile -c "$1" ) > "$CUR/out.txt" 2>&1; }
  [ "$(printf '%s\n' "$L" | wc -l)" = 1 ] || { chk "c18 결과 올리기 줄이 하나" false; return; }
  up "$L"; chk "c18 잡 폴더가 없으면 멈춘다" bash -c 'grep -qF "잡 폴더가 하나여야 한다" "$1" && grep -qF "화면을 그대로 보내" "$1"' _ "$CUR/out.txt"
  ( cd "$H" && tk_run_job "$CUR/mock/sbatch_argv.1" 510001 "$CUR/run.log" ); printf 'log\n' > "$H/work/ibb_jobs/gbxslab_510001.log"
  up "$L" C.UTF-8 RUNNING; chk "c18 아직 큐에 있으면 멈춘다" has "아직 큐에 있다 (RUNNING)"
  up "$L" C; chk "c18 올렸다 (글자판 C · Slurm 기록 폴더 옆 .log 는 안 걸린다)" bash -c 'grep -qF "✅ 올렸다" "$1" && ! grep -q "⛔" "$1" && ! grep -qF "$2" "$1"' _ "$CUR/out.txt" "$H"
  git clone -q "file://$CUR/origin.git" "$CUR/got"; D=$CUR/got/db/raw/dem_req03_gb_xslab_2026_12_23/gbxslab_510001
  python3 -B "$REPO/tools/wad/gb_xie_slab_control.py" read --dir "$D" --input "$REPO/$I" --json "$CUR/read.json" > "$CUR/read.txt" 2>&1; chk "c18 올라간 폴더를 판독 도구가 읽는다" grep -q "설정은 맞다" "$CUR/read.txt"
  N=$(git -C "$CUR/origin.git" rev-parse "$BR"); up "$L"; chk "c18 다시 붙이면 아무것도 안 한다" bash -c 'grep -qF "이미 올라가 있다" "$1" && [ "$(git -C "$2" rev-parse "$3")" = "$4" ]' _ "$CUR/out.txt" "$CUR/origin.git" "$BR" "$N"; }
ALL="c01 c02 c03 c04 c05 c06 c07 c08 c09 c10 c11 c12 c13 c14 c15 c16 c17 c18"

if [ "${1:-}" = --mutate ]; then
  MT=(); MO=(); MN=(); mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); }
  mut c01 '-J gbxslab --no' '-J gbxslab --dependency=afterany:436457 --no'
  mut c01 ' --no-requeue' ''
  mut c01 '-t "$LIMIT" --export' '-t 1-00:00:00 --export'
  mut c01 'W=$HOME/work/gbxslab_tools;' 'W=$HOME/work/wt_gbsep;'
  mut c01 ' && git -C "$MAIN" update-ref -d "$FR" ||' ' ||'
  mut c01 '--gres=gpu:rtx3090:1' '--gres=gpu:rtx3090:2'
  mut c03 '[ "$part" = rtx3090 ] || continue' 'true'
  mut c03 'PENDING) WAITS="$WAITS $name($id)"; continue;;' ''
  mut c03 ' COMPLETING) continue;;' ''
  mut c03 'RUNS="$RUNS $name($id)"' ''
  mut c04 'gbxslab*) stop' 'nomatch*) stop'
  mut c05 '[ -z "$OLD" ] || stop' 'true || stop'
  mut c06 'stop "squeue 조회 실패 — 큐를 못 본다"' 'true'
  mut c07 'infinite|UNLIMITED) LIMIT=UNLIMITED;;' 'zzz) ;;'
  mut c07 "grep -qxE '[0-9]+-[0-9]+:[0-9]+:[0-9]+\\|' ||" 'true ||'
  mut c08 '[ -z "$C" ] || stop' 'true || stop'
  mut c09 '[ -z "$NF" ] || stop' 'true || stop'
  mut c09 'if (n != "libcuda.so.1") print n' 'print n'
  mut c09 'stop "ldd 에 libmpi 가' 'true "ldd 에 libmpi 가'
  mut c09 'stop "ldd 가 pw.x' 'true "ldd 가 pw.x'
  mut c10 '[ ! -e "$W" ] || [ -d "$W" ] || stop' 'true || stop'
  mut c10 '|| stop "파일을 못 풀었다"' '|| true'
  mut c10 'set -o pipefail; ' ''
  mut c10 '|| stop "GitHub' '|| true "GitHub'
  mut c11 '|| stop "실행기 · 런타임' '|| true "실행기 · 런타임'
  mut c11 $'de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53  tools/lib/qe_gpu_runtime.sh\n' ''
  mut c11 'b1bf2a2df76de076b6fc524536adbbb90deb58dcf50adf2780764fa6c3ba1c60  tools/wad/run_gb_sep_ibb.sbatch
' ''
  mut c11 $'4631ab932e916e7cd366229586827c6ed67deab52fd97a01e912927f85386e56  db/inputs/dem_req03_gb_xslab_2026_12_23/run/SHA256SUMS\n' ''
  mut c11 '|| stop "입력이 봉인과' '|| true "입력이 봉인과'
  mut c11 '[ "$N" = "01_xie_slab_111.in 02_xie_slab_010.in " ] || stop' 'true || stop'
  mut c11 'sha256sum -c --quiet "$W/$I/PSEUDO_SHA256" ) || stop' 'true ) || stop'
  mut c11 '[ "$LED" = active ] || stop' 'true || stop'
  mut c12 '|| stop "sbatch 가 거절했다 (위 줄)"' '|| true'
  mut c12 "printf '%s\\n' \"\$J\" | grep -qxE '[0-9]+' ||" 'true ||'
  mut c12 'J=${J_RAW%%;*}' 'J=$J_RAW'
  mut c13 '*Limit*\ ·\ 시간*' '*zzz*'
  mut c13 '*Limit*\ ·\ 시간*' '*'
  mut c13 '[ -z "$RSV" ] || say' 'true || say'
  mut c14 '${ACCT:+-A "$ACCT"} ' ''
  mut c15 'stop "$x 가 없다' 'true "$x 가 없다'
  mut c16 ',LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}"' ''
  mut c16 '--export=NGPU=1,' '--export=NGPU=2,'
  red=0; n=${#MT[@]}
  one() {  # $1 = 번호 — 스크립트 한 곳을 바꾸고 그 경우만 돌린다
    local o=${MO[$1]} b; b=${BLOCK/"$o"/${MN[$1]}}
    [ "$b" != "$BLOCK" ] || { echo "낱말 없음 #$1 ${o:0:70}"; return; }
    ok=0; bad=0; FAILED=""; "${MT[$1]}" "$b" > /dev/null 2>&1
    [ "$bad" -gt 0 ] && echo "빨강 #$1" || echo "⚠ 초록 #$1 ${MT[$1]} ${o:0:80}"
  }
  export -f one 2>/dev/null; J=${JOBS_N:-3}; mkdir "$T/mr"
  for ((s = 0; s < J; s++)); do ( T=$T/mut$s; mkdir "$T"; for ((i = s; i < n; i += J)); do one "$i"; done > "$T/../mr/$s" 2>&1 ) & done; wait
  cat "$T/mr/"* | grep -v '^빨강' ; red=$(cat "$T/mr/"* | grep -c '^빨강'); echo "변이 $red/$n 빨강"; [ "$red" = "$n" ]; exit
fi
for c in $ALL; do want "$c" && "$c"; done
echo "제출 스크립트 시험 $ok/$((ok + bad))${FAILED:+ · 실패$FAILED}"; [ "$bad" = 0 ]
