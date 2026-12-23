#!/usr/bin/env bash
# =============================================================================
# test_gbrlx010_rerun_e2e.sh — 402147 (gbrlx010 · 010_0.25) 꼴 잡 폴더 → 회수 블록 → read --relax → prepare --rerun 끝-끝 시험 (2026-12-15) ·
#   같은 날 고침 둘 (구 러너 부모 증명 legacy_parent_proof.json · 회수 블록 v2 의 가린 회수 증명 redaction_proof.txt) 의 끝-끝
#
#   bash tools/wad/test_gbrlx010_rerun_e2e.sh            # 'gbrlx010 끝-끝 시험 N/N' + 실물 꼴 거부 문구 원문
#   bash tools/wad/test_gbrlx010_rerun_e2e.sh --mutate   # 새 가드 · 고리를 하나씩 끄고 빨개지는지 → 'M1 … k/K 빨강' · 'M2 … k/K 빨강'
#   E2E_M2_ONLY='<정규식>' bash … --mutate                # M2 변이 중 이름이 맞는 것만 (M1 은 건너뜀 — 바뀐 고리만 다시 볼 때 · 전수는 비운다)
#                                                         #   M1 = gb_relax_parent_proofs.py 의 가드 (# LG · RD · RS 표지가 붙은 if) → 모듈 selftest
#                                                         #   M2 = gb_rigid_separation.py 의 2026-12-15 고리 → 이 시험의 판독 칸 ③'–⑧ (시험 폴더는 한 번만 만든다)
#   KEEP=1 이면 임시 폴더를 남긴다 · VERBOSE=1 이면 실패 칸의 출력 끝을 보인다
#   E2E_GT=<판독 도구 파일> · E2E_PM=<증명 모듈 파일> 이면 판독 칸 ③'–⑧ 을 그 판으로 돌린다 (시험 폴더는 이 판 도구로 만든다 — 고치기 전 판으로 빨강 전 확인)
#
# 흐름 (돈 · GPU · 네트워크 없음):
#   ① 402147 이 실제로 돈 실행기 = 74c1bb9c2 판 tools/wad/run_gb_relax_ibb.sbatch (sha256 f39bac4b… · 제출 블록이 고정한 판) 를
#      git 이력에서 꺼내 가짜 홈에서 진짜로 돌린다 — 입력 = 실제 봉인 폴더 db/inputs/dem_req03_gb_relax_2026_12_08/010_0.25 의 사본 (봉인 efee2118…) ·
#      가짜 pw.x · mpirun · ldd · nvidia-smi 는 test_run_gb_relax_ibb.sh 와 같은 꼴 · 런타임은 진짜 tools/lib/qe_gpu_runtime.sh.
#      가짜 QE 출력 = 실제 입력의 셀 · 156 원자 + gb_rigid_separation._fake_relax_out — 01 은 bfgs 수렴 · 02 는 BFGS 3 블록 뒤 SCF 중간에
#      EXIT 로 선 꼴 (test_rerun_exit_stopped.py 와 같은 QE 7.4.1 꼬리) · PP 줄에 $ESPRESSO_PSEUDO 를 진짜 QE 처럼 찍는다 (MD5 = 정본 MD5 표).
#   ② exit_stop_relax_ibb.sh 가 남길 exit_stop.log 꼴을 더하고, kb/projects/dem_req03_gbrlx010_fetch_block_2026_12_15.md 의 회수 블록을
#      그대로 (첫 ```bash 울타리) 가짜 홈에서 돌린다 → 가짜 origin 에 push.
#   ③ push 된 판을 받아 (도구의 저장소 뿌리 = 그 판) read --relax · prepare --rerun 을 실제 CLI 로 — 증명이 없으면 오늘과 같은 거부 문구 원문.
#   ④ 손 증명 (임시 사본 · 실물에 쓰지 않는다): 구 러너 회수 폴더 (collect_402147.txt 또는 증명 파일이 있다) 의 손 .postcheck → 거부 ·
#      collect 를 빼서 현행 실행기 폴더인 척해도 PP 를 pseudo_local 밖에서 읽은 출력의 사후 검사 · 영수증 · 옮겨 온 영수증은 거부 ·
#      OUT_SHA256 이 틀리거나 가림 전 값 (현행 실행기 꼴) 이면 가린 회수 증명 없이는 거부.
#   ④' PP 줄 꼴 (2026-12-16 리뷰 GL R7 · 재현 꼴): 실물 사본 (collect 뺌) 의 02 출력을 바꾸고 손 사후 검사 — PP 블록 지움 · 한 줄 PP ·
#      'PseudoPot.#' · 'PseudoPot.  #' · ~/work/pseudo_local · '..' · 상대 경로 · 남의 잡 pseudo_local · 원소 수 줄까지 지움 · 블록 하나 지움 → 그 까닭 · rc 2 · 쓴 것 없음.
#   ⑤ 구 러너 부모 증명: 실물 꼴 회수 폴더는 PSEUDO_NOW=bad (가짜 UPF — 저장소에 Cl · P UPF 가 없다) 라 증명 거부 →
#      collect 의 PSEUDO_NOW 한 줄만 ok 로 바꾸고 RAW_SHA256SUMS 를 다시 만든 흉내 폴더 (시험 안에서만) 에서 legacy --dir → prepare --rerun rc 0 ·
#      새 입력 = 카드 R1 (02_open_relax_r1 하나 · mixing_beta 0.1 · 좌표 = 다 쓰인 마지막 블록 p3 · prefix/outdir 02_open_relax_r1 · 01 옮겨 옴 · 1/1) ·
#      음성 (사본마다 증명을 먼저 내고 폴더를 바꾼다): 고친 증명 · 잡 번호 · 봉인 줄 · 봉인 · PSEUDO_NOW=bad · VERDICT · collect 없음 · sacct 없음 ·
#      모듈 파일 없음 → 증명 거부 · prepare rc 2 · 쓴 것 없음 · (12-17 리뷰 GM P2-g) 공식 prepare 에 GB_RELAX_LEDGER (시험 스위치 없음) → rc 2 · 쓴 것 없음
#      (이 시험의 다른 GB_RELAX_LEDGER 는 다 GB_RELAX_LEDGER_TEST_ONLY=1 과 같이 준다).
#   ⑥ 사슬 A (오늘 밤 길): ⑤ 의 r1 을 push → 현행 실행기 (지금 판) 가 gbrlx010r1 을 가짜 홈에서 → 회수 블록 v2 (문서 원문 · r1 봉인 칸만 채움 · push 안 함 —
#      로컬 회수 ref · 내용 지문 D) → push 블록 (문서 둘째 bash 울타리 · D · 로그 보기 + 여덟 글자) →
#      read --relax: 영수증 (가린 회수 증명) · 옮겨 온 01 (구 러너 부모 증명) · first_scf_from 통과 ·
#      음성: 부모 증명 없음 · 고친 증명 · 부모에 손 영수증 (--legacy_proof /dev/null 을 줘도 · 2026-12-16 R8) · 자식 가린 회수 증명 없음 · raw · red 틀림 ·
#      손 영수증 (PP ~/work/pseudo) · 부모를 현행 실행기인 척 · ⑥' 구 러너 회수 폴더 자체에 손 영수증 둘 (STOPPED 빼고 RC=0 · 2026-12-16 R8) ·
#      (12-17 리뷰 GM P2-e) 손 증명 (--legacy_proof · 값이 다 맞는 manual.json) 대조 → legacy_ok · 부모에 01_gb_relax.postcheck · 표지를 뺀 부모에 02 사후 검사 → 손 증명 길 전에 legacy_hand_receipt.
#   ⑦ 사슬 B (현행 실행기 부모): 010_0.25 를 현행 실행기로 (02 EXIT 정지 → 사후 검사) → 회수 블록 v2 (시험만 gbrlx010 칸을 더한다) →
#      prepare --rerun 이 가린 회수 증명으로 받음 · 음성: 증명 없음 (오늘 거부 문구 원문) · raw · red 틀림 · 증명이 RAW 와 안 맞음 · 출력이 심볼릭 링크 →
#      rc 2 · 쓴 것 없음 · 자식 (gbrlx010r1 · 회수 블록 v2) read --relax: 옮겨 온 01 영수증 · first_scf_from 이 부모의 가린 회수 증명으로 통과 ·
#      부모 증명을 빼거나 raw 가 틀리면 거부.
#   ⑦' 영수증 기존 가드 음성 (12-15 하네스에서 초록으로 남은 _check_runner_status 변이를 잡는다): 자식 영수증 IN 틀림 · 부모 (옮겨 온) 영수증 IN · PP 틀림 ·
#      부모 PP 목록 ≠ 자식 PP 목록 · 부모 오염 표지 → 그 까닭 · 실행기 불통.
#   ⑧ 실물 부모: 저장소에 회수된 진짜 402147 폴더 (회수 커밋 0be078d00 · 회수 뒤 도구가 쓰는 증명 · 장부는 빼고 RAW_SHA256SUMS 로 확인한 스냅숏) —
#      증명 없음 → 오늘과 같은 거부 원문 · 손 사후 검사 → 거부 · 실제 자리 (작은 나무) 에서 read --relax JSON · 화면 = 저장소 판독 기록 gbrlx010_402147_read_2026_12_15 과 바이트 같음
#      (python 3.11 · 3.12 둘 다 — 12-17 리뷰 GM P1-3 math.fsum) · 고치기 전 도구 (8d571669c 판 d9fd…) 와는 화면 · 오류 줄 바이트 같음 · JSON 은 rmsd_A 끝자리만 (그 판은 내장 sum 이라 python 판마다 갈린다) ·
#      legacy --dir · --check rc 0 · prepare --rerun rc 0 · 새 입력 좌표 = 실물 02 .out 의 마지막 다 쓰인 블록 (이 시험이 따로 읽는다) ·
#      증명 · 새 입력 봉인 sha256 = 2026-12-15 미리 낸 값 (저장소에 증명 · 새 입력이 들어오면 그것과도 바이트 대조).
#
# ⛔ 못 하는 것: 진짜 QE · Slurm · GPU · ibb 를 시험하지 않는다 · 가짜 출력 (①–⑦) 에 없는 QE 줄 꼴은 ⑧ 의 실물 한 폴더 (402147) 만큼만 본다 ·
#   실물 폴더가 저장소에 없으면 (회수 커밋 전 판) 멈춘다 · 미리 낸 sha256 은 회귀 고정이다 (증명 · 새 입력 꼴을 일부러 바꾸면 같이 고친다) ·
#   ~/work/pseudo 의 실제 UPF 넷 중 Cl · P 가 저장소에 없어 회수 블록은 PSEUDO_NOW=bad 를 적는다 — ⑤ 의 증명 양성은 그 한 줄을 ok 로 바꾼 흉내다 (진짜 양성은 ⑧)
#   (실물에서 PSEUDO_NOW 가 bad 면 증명이 안 나온다 = 길이 막힌다) · 현행 실행기는 가짜 UPF 라 가짜 PP 목록으로 돌리고 돈 뒤 정본 목록으로 바꿔 끼운다
#   (ibb 에서는 처음부터 정본) · 사슬 B 의 gbrlx010 칸은 회수 블록 v2 원문에 없다 (시험이 더한다 — 원문 칸 셋은 사슬 A 와
#   test_stage2_fetch_block_v2.sh 가 본다) · root 로 돌리면 현행 실행기를 setpriv 로 DAC 우회 권한을 빼고 돌린다 (pseudo_local 읽기 전용 검사) ·
#   M2 변이는 판독 도구만 바꾼다 (시험 폴더는 바뀌지 않은 도구로 한 번 만든다) · ⑦' 는 하네스 초록 가운데 영수증 IN · PP · 오염 표지만 메운다
#   (--legacy_proof 손 증명 길 (FO P0-2) · 실행기 상태 note 글은 이 시험도 안 본다).
# =============================================================================
set -u
export PYTHONDONTWRITEBYTECODE=1
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/dem_req03_gbrlx010_fetch_block_2026_12_15.md
DOC2=$REPO/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md
INP=db/inputs/dem_req03_gb_relax_2026_12_08/010_0.25
RAWP=db/raw/dem_req03_gb_relax_stage2_2026_12_15
DST=$RAWP/gbrlx010_402147
OUTR1=db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1
R1B=db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1b
CA=$RAWP/gbrlx010r1_510001; PB=$RAWP/gbrlx010_510002; CB=$RAWP/gbrlx010r1_510003
BR=claude/friendly-meitner-lldvar
OLD_COMMIT=74c1bb9c2; OLD_SHA=f39bac4b637808da5c663826e1ce1f3c327d90a8587b194a8de956dd2cf79f79
OLD_TOOL_COMMIT=8d571669c; OLD_TOOL_SHA=d9fd46993542d118e6a1949028903438d1ac46bc38e25393daed5cf2c1697f13   # 회수 커밋 0be078d00 때 판독 도구 (고치기 전)
REAL_PROOF_SHA=1b51c8cdcfefe4ff423790ff49dbde398dbbf28f9a0e75421d6cb7b41bb4873c   # ⑧ 실물 부모 증명 — 2026-12-15 미리 낸 값 (회귀 고정)
REAL_R1_SUMS=035ad11242b22c899ec6e319ca334e3b6ede6a2359d1aa3ff492663605aa0835     # ⑧ 실물 부모 → 새 입력 SHA256SUMS — 같은 날 미리 낸 값
EXP=efee2118a967ad469458b16ddb2471f75319c78e24861f177ad49c0f100afe8a
TUSER=ibbtestuser
NJ0='N=FILL_JOB_NAME; J=FILL_JOBID'
PH=FILL_AFTER_PREPARE_RERUN
MODE=${1:-test}
case $MODE in test|--mutate) ;; *) echo "쓰는 법: bash $0 [--mutate]"; exit 2;; esac

T=$(mktemp -d "${TMPDIR:-/tmp}/gbrlx010e2e.XXXXXX")
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || { chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"; }' EXIT
ok=0; bad=0
chk() { local n=$1; shift; if "$@"; then ok=$((ok+1)); else bad=$((bad+1)); echo "  ✗ $n"; [ -n "${VERBOSE:-}" ] && [ -n "${LAST:-}" ] && [ -f "$LAST" ] && tail -15 "$LAST" | sed 's/^/      │ /'; fi; }
die() { echo "⛔ $*"; exit 2; }
sha() { sha256sum < "$1" | cut -c1-64; }

PRIV=()
if [ "$(id -u)" = 0 ]; then
  command -v setpriv >/dev/null 2>&1 || die "root 인데 setpriv 가 없다 — 현행 실행기 pseudo_local 읽기 전용 검사를 재현 못 한다 (root 아닌 계정으로 돌린다)"
  PRIV=(setpriv --bounding-set -dac_override,-dac_read_search,-fowner)
fi

# ── 0. 402147 의 실행기 (git 이력) · 회수 블록 둘 (문서) ──
git -C "$REPO" show "$OLD_COMMIT:tools/wad/run_gb_relax_ibb.sbatch" > "$T/old_runner.sbatch" 2>/dev/null || die "git 이력에서 $OLD_COMMIT 실행기를 못 꺼낸다 (얕은 clone?)"
[ "$(sha "$T/old_runner.sbatch")" = "$OLD_SHA" ] || die "꺼낸 실행기 sha256 ≠ f39bac4b… (402147 제출 판)"
BLOCK=$(awk '/^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC"); [ -n "$BLOCK" ] || die "회수 블록을 못 찾았다: $DOC"
# 402147 회수 블록 (12-15 · 이미 씀) 은 상태 만들기 (고정물) 로만 다시 돌린다 — 블록 글 자체의 시험은 test_gbrlx010_fetch_block.sh 몫 · 12-22 GV 부터 회수 v2 (DOC2) 도 같은 가지다
grep -q "^B=$BR;" <<< "$BLOCK" || die "402147 회수 블록의 가지가 $BR 가 아니다"
BLOCK2=$(awk '/^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC2"); [ -n "$BLOCK2" ] || die "회수 블록 v2 를 못 찾았다: $DOC2"
NJD0='N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST'   # push 블록 (회수 블록은 push 안 함 · 로컬 회수 ref · 내용 지문 D)
PBLOCK2=$(awk '/^```bash$/ {n++; if (n == 2) {b=1; next}} b && /^```$/ {exit} b {print}' "$DOC2"); grep -qxF "$NJD0" <<< "$PBLOCK2" || die "push 블록 (둘째 bash 울타리 · '$NJD0') 을 못 찾았다: $DOC2"
grep -qxF "$NJ0" <<< "$BLOCK2" && grep -qF "gbrlx010r1) I=db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1; EXP=$REAL_R1_SUMS;;" <<< "$BLOCK2" \
  && grep -qF '*) I=; EXP=;;' <<< "$BLOCK2" || die "회수 블록 v2 의 칸 (N/J 줄 · gbrlx010r1 봉인 035ad112… (12-17 GM P3) · 나머지 칸) 이 예상 꼴이 아니다"
[ "$(sha "$REPO/$INP/SHA256SUMS")" = "$EXP" ] || die "저장소 $INP/SHA256SUMS ≠ 봉인 efee2118…"

# ── 1. 가짜 origin = 도구가 읽는 것만 담은 저장소 (도구 · 증명 모듈 · 현행 실행기 · 런타임 · 입력 · manifest 가 가리키는 1 단계 자료) ──
S=$T/src_repo; mkdir -p "$S"
for p in tools/wad/gb_rigid_separation.py tools/wad/gb_relax_parent_proofs.py tools/wad/run_gb_relax_ibb.sbatch tools/lib/qe_gpu_runtime.sh "$INP" \
         $(grep -oE '"(db|tools)/[^"]+"' "$REPO/$INP/manifest.json" | tr -d '"' | sort -u); do
  [ -e "$REPO/$p" ] || die "manifest 가 가리키는 $p 가 저장소에 없다"
  mkdir -p "$S/$(dirname "$p")"; cp -r "$REPO/$p" "$S/$(dirname "$p")/"
done
echo "keep me" > "$S/README_fake.md"
git -C "$S" init -q -b "$BR" && git -C "$S" -c user.name=t -c user.email=t@t add -A && git -C "$S" -c user.name=t -c user.email=t@t commit -q -m base \
  && git clone -q --bare "$S" "$T/origin.git" || die "가짜 origin 실패"
BASE=$(git --git-dir="$T/origin.git" rev-parse "refs/heads/$BR")

# ── 2. 가짜 홈 — 메인 clone · 실행기 worktree (REPO) · ~/work/pseudo (가짜 UPF 넷 · 이름만 같다) ──
H=$T/home; mkdir -p "$H/work/ibb_jobs" "$H/work/pseudo" "$T/bin" "$T/mpi/lib" "$T/mpi/bin" "$T/mock" "$T/outs" "$T/snap"
git clone -q "$T/origin.git" "$H/work/Yonghoon-DEM-DFT" && git -C "$H/work/Yonghoon-DEM-DFT" worktree add -q --detach "$H/work/wt_gbsep" HEAD || die "가짜 홈 clone 실패"
for u in $(awk '{print $2}' "$REPO/$INP/PSEUDO_SHA256"); do echo "fake $u" > "$H/work/pseudo/$u"; done

# ── 3. 가짜 QE 출력 (실제 입력의 셀 · 원자) — 01 수렴 · 02 EXIT 정지 · 파이썬 판정을 먼저 확인 ──
python3 - "$REPO/tools/wad" "$REPO/$INP" "$T/outs" <<'PY' || die "가짜 출력을 못 만든다 (위 줄)"
import json, os, re, sys
sys.path.insert(0, sys.argv[1]); import gb_rigid_separation as g
src, out = sys.argv[2], sys.argv[3]
MD5 = {"cl_pbe_v1.4.uspp.F.UPF": "fc6f6913ecf08c9257cb748ef0700058", "li_pbe_v1.4.uspp.F.UPF": "e912e257baa3777c20ea3d68f190483c",
       "P.pbe-n-rrkjus_psl.1.0.0.UPF": "8b930f418f0a4573dca56cd030ffe088", "s_pbe_v1.4.uspp.F.UPF": "88d86576ff6df21479756cfb9bdac1df"}   # 정본 MD5 표 (gb_relax_parent_proofs)
PP = "".join(f"     PseudoPot. # {i + 1} for {e:<2s} read from file:\n     @PP@/{u}\n     MD5 check sum: {MD5[u]}\n"
             f"     Pseudo is Ultrasoft, Zval =  7.0\n\n" for i, (e, u) in enumerate([("Cl", "cl_pbe_v1.4.uspp.F.UPF"), ("Li", "li_pbe_v1.4.uspp.F.UPF"),
                                                                                 ("P", "P.pbe-n-rrkjus_psl.1.0.0.UPF"), ("S", "s_pbe_v1.4.uspp.F.UPF")]))
open(os.path.join(out, "pp.txt"), "w").write(PP)
fmt = lambda els, ps: "\n".join(f"{e:3s}   {p[0]:20.10f}{p[1]:20.10f}{p[2]:20.10f}" for e, p in zip(els, ps))  # noqa: E731


def geo(name):
    t = open(os.path.join(src, name + ".in")).read()
    rows = g._input_rows(t)
    return t, g._input_cell(t), [e for e, _ in rows], [list(p) for _, p in rows]


def shift(p0, d):
    return [[x + (d if i == 0 and k == 2 else 0.0) for k, x in enumerate(p)] for i, p in enumerate(p0)]


def with_pp(t, name):
    a = f"     Reading input from {name}.in\n"
    assert t.count(a) == 1
    return t.replace(a, a + "\n" + PP, 1)


# 01 — 입계 이완 · bfgs 수렴 (3 SCF · 2 BFGS)
t1, c1, e1, q0 = geo("01_gb_relax")
o1 = g._fake_relax_out(e1, [(-3070.10, 0.20, 0.0), (-3070.12, 0.05, 0.0), (-3070.13, 0.01, 0.0)], mid_pos=shift(q0, 0.01), final_pos=shift(q0, 0.01),
                       stress=False, cell=c1, init_pos=q0, input_name="01_gb_relax.in").replace("./tmp/", "./tmp_01_gb_relax/01_gb_relax.save/")
# 02 — 열린 이완 · BFGS 블록 셋 뒤 SCF 둘째 반복에서 EXIT (test_rerun_exit_stopped.py 와 같은 꼴)
t2, c2, e2, p0 = geo("02_open_relax")
p1, p2, p3 = shift(p0, 0.010), shift(p0, 0.020), shift(p0, 0.030)
o2 = g._fake_relax_out(e2, [(-3068.80, 0.10, 0.0), (-3068.82, 0.08, 0.0), (-3068.84, 0.06, 0.0)], mid_pos=p1, bfgs=False, done=False, stress=False,
                       cell=c2, init_pos=p0, input_name="02_open_relax.in", efield=[1e-5, 2e-5, 3e-5], dipole=[0.51, 0.52, 0.53])   # dipfield 줄
bl = [m.start() for m in re.finditer(r"^ATOMIC_POSITIONS", o2, re.M)]
b1 = "ATOMIC_POSITIONS (angstrom)\n" + fmt(e2, p1)
i2 = o2.index(b1, bl[1])
o2 = o2[:i2] + "ATOMIC_POSITIONS (angstrom)\n" + fmt(e2, p2) + o2[i2 + len(b1):]
o2 = o2.replace("     Writing all to output data dir ./tmp/\n", "")
o2 += ("\n     BFGS Geometry Optimization\n\n     number of scf cycles    =   3\n     number of bfgs steps    =   2\n\n"
       "ATOMIC_POSITIONS (angstrom)\n" + fmt(e2, p3) + "\n\n"
       "     Writing config-only to output data dir ./tmp_02_open_relax/02_open_relax.save/\n\n"
       "     Self-consistent Calculation\n\n     iteration #  1     ecut=    52.00 Ry     beta= 0.20\n\n"
       "     total energy              =   -3068.85000000 Ry\n     estimated scf accuracy    <       0.00100000 Ry\n\n"
       "     iteration #  2     ecut=    52.00 Ry     beta= 0.20\n\n     total energy              =   -3068.85100000 Ry\n"
       "     estimated scf accuracy    <       0.00010000 Ry\n"
       "\n     Program stopped by user request\n\n     Writing config to output data dir ./tmp_02_open_relax/02_open_relax.save/\n\n"
       "     PWSCF        :   4d 11h CPU   4d 11h WALL\n\n   This run was terminated on:  19:17:42  15Dec2026            \n\n"
       "=------------------------------------------------------------------------------=\n   JOB DONE.\n"
       "=------------------------------------------------------------------------------=\n")
o1, o2 = with_pp(o1, "01_gb_relax"), with_pp(o2, "02_open_relax")
# 파이썬 판정을 먼저 — 01 R1 통과 · 02 R1 못 넘음 (까닭 둘) · 02 신원 통과 · 승계 = 3 번째 블록 (p3)
for nm, txt in (("01_gb_relax", o1), ("02_open_relax", o2)):
    open(os.path.join(out, nm + ".out.tpl"), "w").write(txt)
r1 = g.r1_check(g.parse_relax_out(os.path.join(out, "01_gb_relax.out.tpl"), len(e1), in_path=os.path.join(src, "01_gb_relax.in")), "relax")
r2 = g.r1_check(g.parse_relax_out(os.path.join(out, "02_open_relax.out.tpl"), len(e2), in_path=os.path.join(src, "02_open_relax.in")), "relax")
io2 = g._validate_raw_step_io(t2, o2, "02_open_relax")
rows, info = g.verified_carry(o2, t2)
assert r1[0], r1
assert (not r2[0]) and r2[1] == ["bfgs converged 없음", "마지막 SCF 미수렴"], r2
assert io2[0], io2
assert info.get("carried_block") == 3 and max(abs(a - b) for (_, pa), pb in zip(rows, p3) for a, b in zip(pa, pb)) < 1e-9, info
json.dump({"p3": p3, "els": e2}, open(os.path.join(out, "p3.json"), "w"))
print("  가짜 출력: 01 R1 통과 · 02 R1 못 넘음", r2[1], "· 02 신원 통과 · 승계 블록", info.get("carried_block"))
PY

# ── 4. 가짜 실행 환경 (test_run_gb_relax_ibb.sh 와 같은 꼴 · sacct 는 잡 번호마다) ──
cat > "$T/bin/pw.x" <<EOF
#!/bin/bash
f=\$4; n=\$(basename "\$f" .in); mkdir -p "tmp_\$n/\$n.save"; echo wfc > "tmp_\$n/\$n.save/wfc1.dat"
case \$n in 02_*) echo bfgs > "tmp_\$n/\$n.bfgs";; esac
for i in 0 1 2; do echo "\$i, \$((15800 + 40 * i))" >> gpumem.csv; done
sed "s#@PP@#\$ESPRESSO_PSEUDO#g" "$T/outs/\$n.out.tpl"
printf 'Warning: ieee_inexact is signaling\nFORTRAN STOP\n' >&2
exit 0
EOF
printf '#!/bin/bash\nshift 3\nexec "$@"\n' > "$T/mpi/bin/mpirun"
: > "$T/mpi/lib/libmpi.so.40"
printf '#!/bin/bash\necho "	libmpi.so.40 => %s/mpi/lib/libmpi.so.40 (0x1)"\n' "$T" > "$T/bin/ldd"
cat > "$T/bin/nvidia-smi" <<'EOF'
#!/bin/bash
case "$*" in *memory.used*) exit 0;; *index,name*) for i in 0 1 2; do echo "$i, NVIDIA GeForce RTX 3090, 570.124.06, 24576 MiB"; done;; *) echo 0; echo 1; echo 2;; esac
EOF
printf '#!/bin/bash\ncat "%s/mock/queue"\n' "$T" > "$T/bin/squeue"; : > "$T/mock/queue"
cat > "$T/bin/sacct" <<'EOF'
#!/bin/bash
j=; while [ $# -gt 0 ]; do [ "$1" = -j ] && j=$2; shift; done
echo 'JobID|JobName|State|ExitCode|Elapsed|Start|End'
case $j in
  402147) printf '%s\n' '402147|gbrlx010|FAILED|4:0|5-23:22:20|2026-12-09T19:55:22|2026-12-15T19:17:42' '402147.batch|batch|FAILED|4:0|5-23:22:20|2026-12-09T19:55:22|2026-12-15T19:17:42' '402147.extern|extern|COMPLETED|0:0|5-23:22:20|2026-12-09T19:55:22|2026-12-15T19:17:42';;
  *) printf '%s\n' "$j|gbrlx|COMPLETED|0:0|1-02:03:04|2026-12-16T10:00:00|2026-12-17T12:03:04" "$j.batch|batch|COMPLETED|0:0|1-02:03:04|2026-12-16T10:00:00|2026-12-17T12:03:04";;
esac
EOF
printf '#!/bin/bash\necho gpu03\n' > "$T/bin/hostname"
mkdir -p "$T/binlogin" && printf '#!/bin/bash\necho ibbtestlogin\n' > "$T/binlogin/hostname" && chmod +x "$T/binlogin/hostname"   # 회수 블록 v2 는 로그인 노드에서 (계산 노드 gpu03 ≠ — v2 는 로그인 노드 호스트 이름 누출을 본다)
chmod +x "$T/bin/"* "$T/mpi/bin/mpirun"
cat > "$T/binlogin/getent" <<EOF   # 12-22 Codex GV 회신 — push 블록이 passwd 의 홈을 읽는다 (못 읽으면 멈춘다): 가짜 계정 한 줄 · 그 밖은 진짜
#!/bin/bash
[ "\$1 \$2" = "passwd $TUSER" ] || exec $(command -v getent) "\$@"
echo "$TUSER:x:1000:1000::$H:/bin/bash"
EOF
cat > "$T/binlogin/id" <<EOF   # 12-23 agy GV 회신 (P2-4) — 두 블록이 계정을 셸의 USER 보다 id -un 에서 먼저 읽는다: 'id -un' 만 가짜 계정 · 그 밖은 진짜
#!/bin/bash
[ "\$*" = "-un" ] || exec $(command -v id) "\$@"
echo "$TUSER"
EOF
cat > "$T/binlogin/git" <<EOF   # 12-22 Codex GV 회신 — push 블록이 보내기 직전에 origin 주소가 우리 GitHub 저장소 하나인지 본다: 'remote get-url' 이 찍는 가짜 원격 경로만 그 주소로 바꿔 찍는다 (그 밖은 진짜 git)
#!/bin/bash
case " \$* " in *" remote get-url "*) o=\$($(command -v git) "\$@") || exit; printf '%s\n' "\${o//"$T/origin.git"/https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git}"; exit 0;; esac
exec $(command -v git) "\$@"
EOF
chmod +x "$T/binlogin/"*

# ── 5. 402147 의 실행기를 그대로 (NGPU 3 · CPU 12 · 입력 = 실제 봉인 폴더 사본) ──
cp -r "$REPO/$INP" "$T/src010"
JD=$H/work/ibb_jobs/gbrlx010_402147
( cd "$H/work" && env -i PATH="$T/bin:/usr/bin:/bin" HOME="$H" SLURM_JOB_NAME=gbrlx010 SLURM_JOB_ID=402147 SLURM_CPUS_PER_TASK=12 \
    NGPU=3 SRC="$T/src010" REPO="$H/work/wt_gbsep" PW="$T/bin/pw.x" bash "$T/old_runner.sbatch" > "$T/runner.log" 2>&1 ); RRC=$?
LAST=$T/runner.log
chk "① 옛 실행기 rc 4 · done RC=4 · STOPPED = 'STOP 02_open_relax rc=4 (bfgs converged 없음 — …)'" bash -c '
  [ "$1" = 4 ] && grep -qE "^RC=4 WALL_S=[0-9]+$" "$2/done.txt" && [ "$(grep -c . "$2/STOPPED.txt")" = 1 ] &&
  grep -q "^STOP 02_open_relax rc=4 (bfgs converged 없음 — 카드 R1 · 뒤 단계는 안 돌린다)$" "$2/STOPPED.txt"' _ "$RRC" "$JD"
chk "① 옛 실행기 기록 꼴 — r0_gate 통과 한 줄 · chain.log 시작/끝/멈춤 · tmp_01 지움 · tmp_02 남김 · running.txt 지움" bash -c '
  grep -qE "^NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=" "$1/r0_gate.txt" && [ "$(grep -c . "$1/r0_gate.txt")" = 1 ] &&
  grep -qE "시작 01_gb_relax \(gpumem 줄 0\)$" "$1/chain.log" && grep -qE "끝 01_gb_relax \(relax · gpumem 줄 3\)$" "$1/chain.log" &&
  grep -qE "멈춤 02_open_relax rc=4$" "$1/chain.log" && [ ! -e "$1/tmp_01_gb_relax" ] && [ -s "$1/tmp_02_open_relax/02_open_relax.bfgs" ] && [ ! -e "$1/running.txt" ]' _ "$JD"
chk "① 옛 실행기는 영수증 · 사후 검사 · pseudo_local 을 안 쓴다 (402147 의 실물 꼴)" bash -c '
  [ -z "$(cd "$1" && ls -d -- *.receipt *.postcheck pseudo_local 2>/dev/null)" ] && grep -qF "$2/work/pseudo/cl_pbe_v1.4.uspp.F.UPF" "$1/02_open_relax.out"' _ "$JD" "$H"
# exit_stop_relax_ibb.sh 가 남길 기록 (경로는 ~ 로 줄여 적는다)
printf '[2026-12-15 17:00:12 KST] 시작 — 잡 402147 · ~/work/ibb_jobs/gbrlx010_402147 · 02_open_relax · prefix 02_open_relax · .bfgs 6144005 B\n[2026-12-15 19:15:00 KST] EXIT 생성 ~/work/ibb_jobs/gbrlx010_402147/02_open_relax.EXIT · BFGS 줄 2\n[2026-12-15 19:17:50 KST] 결과: stopped · 멈춤 문구 있음 · EXIT 먹음 · .bfgs 있음 5 B · EXIT 뒤 2 분 · 잡 큐에 없음 · rc 0\n' > "$JD/exit_stop.log"

# ── 6. 회수 블록 (문서 원문) ──
( cd "$H" && env -i HOME="$H" USER=$TUSER PATH="$T/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 \
    bash --norc --noprofile -c "$BLOCK" ) > "$T/block.log" 2>&1
LAST=$T/block.log
chk "② 회수 블록 — ✅ push · '✅ EXIT 정지 확인' · 홈 경로 가린 파일 2 개 (두 .out) · 뺀 것 = tmp_02_open_relax 하나" bash -c '
  grep -q "✅ 회수 push 끝" "$1" && grep -q "✅ EXIT 정지 확인" "$1" && grep -q "홈 경로 가린 파일 2 개" "$1" && grep -q "뺀 것 (d = 폴더): tmp_02_open_relax(d) $" "$1" && [ "$(git --git-dir="$2/origin.git" rev-parse "refs/heads/$3")" != "$4" ]' _ "$T/block.log" "$T" "$BR" "$BASE"
C=$T/check; git clone -q -b "$BR" "$T/origin.git" "$C" || die "push 된 판을 못 받는다"
chk "② push 된 커밋 = 회수 폴더만 더함 · RAW_SHA256SUMS 통과 · 봉인 4 파일 바이트 그대로 · 홈 경로 · 계정 0" bash -c '
  [ -z "$(git -C "$1" diff --name-status "$2" HEAD | awk -v d="$3/" '"'"'!($1 == "A" && index($2, d) == 1)'"'"')" ] &&
  ( cd "$1/$3" && sha256sum -c --quiet RAW_SHA256SUMS && sha256sum -c --quiet SHA256SUMS ) && cmp -s "$1/$3/SHA256SUMS" "$1/$4/SHA256SUMS" &&
  ! grep -rqF "$5" "$1/$3" && ! grep -rqwF ibbtestuser "$1/$3" && grep -q "^     ~/work/pseudo/cl_pbe_v1.4.uspp.F.UPF$" "$1/$3/02_open_relax.out"' _ "$C" "$BASE" "$DST" "$INP" "$H"

# ── 7. 실제 CLI — read --relax · prepare --rerun (저장소 뿌리 = push 된 판 · 장부 = 임시) — 증명이 없는 실물 꼴 ──
cd "$C" || die "받은 판으로 못 간다"
GT=$C/tools/wad/gb_rigid_separation.py; PM=$C/tools/wad/gb_relax_parent_proofs.py
GB_RELAX_LEDGER_TEST_ONLY=1 GB_RELAX_LEDGER=$T/ledger.json python3 "$GT" read --relax --dir "$DST" --json "$T/read.json" > "$T/read.out" 2> "$T/read.err"; RDC=$?
LAST=$T/read.err
python3 - "$T/read.json" > "$T/read.sum" 2>&1 <<'PY'
import json, sys
r = json.load(open(sys.argv[1]))
g = r.get("gates") or {}
rs = g.get("runner_status") or {}
print("R1", (g.get("R1_converged_gb") or {}).get("pass"), (g.get("R1_converged_open") or {}).get("pass"), " · ".join((g.get("R1_converged_open") or {}).get("why") or []))
print("W_RELAX", r.get("W_sep_relax_J_m2"))
print("RUNNER", rs.get("mode"), rs.get("pass"))
print("DEM_INPUT", (r.get("dem_input") or {}).get("eligible"))
print("BLOCKED", " ".join((r.get("dem_input") or {}).get("blocked_by") or []))
PY
chk "③ read --relax — rc 0 · 01 R1 통과 · 02 R1 못 넘음 (까닭 둘) · W_sep_relax 없음 · 실행기 상태 stopped · DEM 입력 안 됨" bash -c '
  [ "$1" = 0 ] && grep -qx "R1 True False bfgs converged 없음 · 마지막 SCF 미수렴" "$2" && grep -qx "W_RELAX None" "$2" &&
  grep -qx "RUNNER stopped False" "$2" && grep -qx "DEM_INPUT False" "$2"' _ "$RDC" "$T/read.sum"
GB_RELAX_LEDGER_TEST_ONLY=1 GB_RELAX_LEDGER=$T/ledger.json python3 "$GT" prepare --rerun --from "$DST" --tag 02_open_relax --out "$OUTR1" > "$T/prep.out" 2> "$T/prep.err"; PRC=$?
LAST=$T/prep.err
WANT_REFUSE="멈춤 — 02_open_relax: 실패 단계 사후 입력/PP 무결성 검증 미확보 (실패 단계 사후 입력/PP 검증 증명(02_open_relax.postcheck) 없음) — 실패 단계 좌표/첫 SCF 승계 보류 (파일 안 씀)"
chk "③ prepare --rerun (실물 꼴 · 증명 없음) — rc 2 · 거부 = postcheck 없음 (오늘과 같은 원문) · 아무것도 안 씀 (새 폴더 · rerun_ledger · 공용 장부 없음)" bash -c '
  [ "$1" = 2 ] && [ "$(cat "$2")" = "$3" ] && [ ! -e "$4/$5" ] && [ ! -e "$4/$6/rerun_ledger.json" ] && [ ! -e "$7" ] && [ -z "$(git -C "$4" status --porcelain)" ]' \
  _ "$PRC" "$T/prep.err" "$WANT_REFUSE" "$C" "$OUTR1" "$DST" "$T/ledger.json"
cp -a "$C/$DST" "$T/snap/L0"   # 실물 꼴 (PSEUDO_NOW=bad · 증명 없음)

# ── 시험 폴더 공통 도구 ──
gcommit() { git -C "$C" -c user.name=t -c user.email=t@t add -A && git -C "$C" -c user.name=t -c user.email=t@t commit -q -m "$1" && git -C "$C" push -q origin "HEAD:refs/heads/$BR"; }
reraw() {  # $1 = 폴더 (저장소 상대) — 회수 블록과 같은 꼴로 RAW_SHA256SUMS 다시 (회수 뒤 도구가 쓰는 셋은 뺀다)
  ( cd "$C/$1" && find . -maxdepth 1 -type f ! -name RAW_SHA256SUMS ! -name legacy_parent_proof.json ! -name rerun_ledger.json ! -name stress_ledger.json \
      -printf '%f\n' | LC_ALL=C sort | xargs -d '\n' sha256sum > "$T/RAW.n" && mv "$T/RAW.n" RAW_SHA256SUMS )
}
canon() {  # $1 = 잡 폴더 — 정본 PP 목록 + 영수증 · 사후 검사 PP_SHA256 (ibb 꼴)
  local c x
  chmod u+w "$1/PSEUDO_SHA256" 2>/dev/null; cp -f "$REPO/$INP/PSEUDO_SHA256" "$1/PSEUDO_SHA256" || return 1
  c=$(sha "$1/PSEUDO_SHA256")
  for x in "$1"/*.receipt "$1"/*.postcheck; do [ -e "$x" ] && { sed -i "s/^PP_SHA256=[0-9a-f]\{64\}$/PP_SHA256=$c/" "$x" || return 1; }; done
  return 0
}
run_cur() {  # $1 잡 이름 · $2 잡 번호 · $3 입력 폴더 (절대) — 현행 실행기 (지금 판 · 가짜 PP 목록 · 가짜 홈) → 끝 코드
  local Sx=$T/src_$2
  rm -rf "$Sx"; cp -r "$3" "$Sx" || return 99
  ( cd "$H/work/pseudo" && awk '{print $2}' "$3/PSEUDO_SHA256" | xargs sha256sum ) > "$Sx/PSEUDO_SHA256" || return 99
  ( cd "$H/work" && env -i PATH="$T/bin:/usr/bin:/bin" HOME="$H" SLURM_JOB_NAME="$1" SLURM_JOB_ID="$2" SLURM_CPUS_PER_TASK=12 NGPU=3 \
      SRC="$Sx" REPO="$H/work/wt_gbsep" PW="$T/bin/pw.x" EXPECTED_SUMS_SHA256="$(sha "$Sx/SHA256SUMS")" EXPECTED_PP_SUMS_SHA256="$(sha "$Sx/PSEUDO_SHA256")" \
      ${PRIV[@]+"${PRIV[@]}"} bash "$H/work/wt_gbsep/tools/wad/run_gb_relax_ibb.sbatch" ) > "$T/runner_$2.log" 2>&1
}
run_v2() {  # $1 잡 이름 · $2 잡 번호 · $3 블록 (칸 바꿔 끼운 것) · $4 push 블록 (빈칸 = 문서 원문) — 회수 블록 v2 (push 안 함) → push 블록 (회수 블록이 찍은 D · 두 번: 표준 입력 끝 = push 0 → 화면의 여덟 글자) → $T/v2_$2.log · push 되면 C 를 당긴다
  local b=${3/"$NJ0"/"N=$1; J=$2"} d pb vh
  _pp() { ( cd "$H" && env -i HOME="$H" USER=$TUSER PATH="$T/binlogin:$T/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 bash --norc --noprofile -c "$pb" ); }
  ( cd "$H" && env -i HOME="$H" USER=$TUSER PATH="$T/binlogin:$T/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 \
      bash --norc --noprofile -c "$b" ) > "$T/v2_$2.log" 2>&1
  grep -q "✅ 회수 커밋 끝 (push 안 함" "$T/v2_$2.log" && [ "$(git --git-dir="$T/origin.git" rev-parse "refs/heads/$BR")" = "$(git -C "$C" rev-parse HEAD)" ] || return 1   # 회수 블록은 origin 을 안 바꾼다
  d=$(sed -n 's/^  push 블록 셋째 줄: N=[^;]*; J=[^;]*; D=\([0-9a-f]\{64\}\)$/\1/p' "$T/v2_$2.log"); pb=${4:-$PBLOCK2}; pb=${pb/"$NJD0"/"N=$1; J=$2; D=$d"}
  _pp < /dev/null > "$T/v2_$2.p0" 2>&1; cat "$T/v2_$2.p0" >> "$T/v2_$2.log"   # 12-22 GV — 로그를 보여 준 뒤 확인 자리에서 멈춘다 (origin 그대로)
  vh=$(sed -nE 's/^── 위 로그를 .* 여덟 글자 ([0-9a-f]{8}) 를 치고.*/\1/p' "$T/v2_$2.p0"); [ -n "$vh" ] && [ "$(git --git-dir="$T/origin.git" rev-parse "refs/heads/$BR")" = "$(git -C "$C" rev-parse HEAD)" ] || return 1
  printf '%s\n' "$vh" | _pp >> "$T/v2_$2.log" 2>&1
  grep -q "✅ 회수 push 끝" "$T/v2_$2.log" && git -C "$C" pull -q --ff-only origin "$BR"
}
r1tpl() {  # $1 = r1 입력 (절대) — 자식 출력 꼴 (수렴 · 쌍극자 줄 · PP 줄 @PP@)
  python3 - "$C/tools/wad" "$1" "$T/outs" <<'PY'
import os, sys
sys.path.insert(0, sys.argv[1]); import gb_rigid_separation as g
txt, out = open(sys.argv[2]).read(), sys.argv[3]
cell, rows = g._input_cell(txt), g._input_rows(txt)
els, p0 = [e for e, _ in rows], [list(p) for _, p in rows]
p1 = [[x + (0.003 if i == 0 and k == 2 else 0.0) for k, x in enumerate(p)] for i, p in enumerate(p0)]
t = g._fake_relax_out(els, [(-3068.86, 0.12, 0.0), (-3068.87, 0.03, 0.0), (-3068.875, 0.008, 0.0)], mid_pos=p1, final_pos=p1, stress=False, cell=cell,
                      init_pos=p0, input_name="02_open_relax_r1.in", efield=[-0.0011, -0.0012, -0.0012], dipole=[0.0421, 0.0425, 0.0426])
t = t.replace("     Writing all to output data dir ./tmp/\n", "     Writing all to output data dir ./tmp_02_open_relax_r1/02_open_relax_r1.save/\n")
a = "     Reading input from 02_open_relax_r1.in\n"
assert t.count(a) == 1
t = t.replace(a, a + "\n" + open(os.path.join(out, "pp.txt")).read(), 1)
open(os.path.join(out, "02_open_relax_r1.out.tpl"), "w").write(t)
PY
}

# ── 시험 폴더 (한 번만 · 바뀌지 않은 도구) — ⑤ 흉내 부모 + 증명 · r1 · 사슬 A · 사슬 B ──
sed -i 's/^PSEUDO_NOW=bad (/PSEUDO_NOW=ok (/' "$C/$DST/collect_402147.txt" && grep -q '^PSEUDO_NOW=ok (' "$C/$DST/collect_402147.txt" || die "collect PSEUDO_NOW 줄을 못 바꾼다"
reraw "$DST" || die "RAW_SHA256SUMS 다시 만들기 실패"
( cd "$C" && python3 "$PM" legacy --dir "$DST" ) > "$T/fx_legacy.log" 2>&1 || { cat "$T/fx_legacy.log"; die "시험 폴더: 흉내 부모에서 증명이 안 나온다"; }
cp -a "$C/$DST" "$T/snap/L1"   # 흉내 부모 + 증명 (prepare 전)
( cd "$C" && GB_RELAX_LEDGER_TEST_ONLY=1 GB_RELAX_LEDGER=$T/ledger_fx.json python3 "$GT" prepare --rerun --from "$DST" --tag 02_open_relax --out "$OUTR1" ) > "$T/fx_prep.log" 2>&1 \
  || { tail -n 5 "$T/fx_prep.log"; die "시험 폴더: 증명이 있는데 prepare --rerun 이 거부"; }
r1tpl "$C/$OUTR1/02_open_relax_r1.in" || die "자식 출력 꼴을 못 만든다"
gcommit "fixture: 402147 legacy proof (PSEUDO_NOW=ok simulated) + r1" || die "시험 폴더 커밋 실패"
# 사슬 A — 현행 실행기 gbrlx010r1 (510001) → 회수 블록 v2 (r1 봉인 칸만 채움)
run_cur gbrlx010r1 510001 "$C/$OUTR1"; RA=$?
JA=$H/work/ibb_jobs/gbrlx010r1_510001
[ "$RA" = 0 ] && [ -f "$JA/02_open_relax_r1.receipt" ] && canon "$JA" || { tail -n 5 "$T/runner_510001.log"; die "사슬 A: 현행 실행기 rc=$RA (0 이어야)"; }
SUMA=$(sha "$C/$OUTR1/SHA256SUMS")
run_v2 gbrlx010r1 510001 "${BLOCK2/"EXP=$REAL_R1_SUMS"/"EXP=$SUMA"}" || { tail -n 8 "$T/v2_510001.log"; die "사슬 A: 회수 블록 v2 실패"; }
[ -f "$C/$CA/redaction_proof.txt" ] || die "사슬 A: 회수 폴더에 가린 회수 증명이 없다"
# 사슬 B — 현행 실행기 gbrlx010 (510002 · 02 EXIT 정지) → 회수 블록 v2 (시험만 gbrlx010 칸) → prepare --rerun → 자식 (510003)
run_cur gbrlx010 510002 "$REPO/$INP"; RB=$?
JB=$H/work/ibb_jobs/gbrlx010_510002
[ "$RB" = 4 ] && [ -f "$JB/01_gb_relax.receipt" ] && [ -f "$JB/02_open_relax.postcheck" ] && canon "$JB" || { tail -n 5 "$T/runner_510002.log"; die "사슬 B: 현행 실행기 rc=$RB (4 이어야 · 01 영수증 · 02 사후 검사)"; }
BLOCKB=${BLOCK2/'*) I=; EXP=;;'/"gbrlx010) I=$INP; EXP=$EXP;; *) I=; EXP=;;"}
run_v2 gbrlx010 510002 "$BLOCKB" "${PBLOCK2/'case $N in gbrlx111) I='/"case \$N in gbrlx010) I=$INP;; gbrlx111) I="}" || { tail -n 8 "$T/v2_510002.log"; die "사슬 B: 회수 블록 v2 실패"; }
cp -a "$C/$PB" "$T/snap/PB"   # 현행 실행기 부모 회수 (prepare 전)
( cd "$C" && GB_RELAX_LEDGER_TEST_ONLY=1 GB_RELAX_LEDGER=$T/ledger_fxb.json python3 "$GT" prepare --rerun --from "$PB" --tag 02_open_relax --out "$R1B" ) > "$T/fx_prepb.log" 2>&1 \
  || { tail -n 5 "$T/fx_prepb.log"; die "사슬 B: 가린 회수 증명이 있는데 prepare --rerun 이 거부"; }
gcommit "fixture: chain B r1b" || die "사슬 B 커밋 실패"
run_cur gbrlx010r1 510003 "$C/$R1B"; RC3=$?
JC=$H/work/ibb_jobs/gbrlx010r1_510003
[ "$RC3" = 0 ] && canon "$JC" || { tail -n 5 "$T/runner_510003.log"; die "사슬 B 자식: 현행 실행기 rc=$RC3"; }
BLOCKC=${BLOCK2/"I=db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1; EXP=$REAL_R1_SUMS"/"I=$R1B; EXP=$(sha "$C/$R1B/SHA256SUMS")"}
run_v2 gbrlx010r1 510003 "$BLOCKC" "${PBLOCK2/"I=db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1;;"/"I=$R1B;;"}" || { tail -n 8 "$T/v2_510003.log"; die "사슬 B 자식: 회수 블록 v2 실패"; }
[ -z "$(git -C "$C" status --porcelain)" ] || gcommit "fixture: leftovers" || die "시험 폴더 마감 커밋 실패"
FIX=$(git -C "$C" rev-parse HEAD)
chk "시험 폴더 — 사슬 A 회수 (가린 회수 증명 1 줄) · 사슬 B 부모 (영수증 1 + 사후 검사 1 → 2 줄) · 자식 (1 줄) · 회수 블록 v2 원문 칸 그대로 (A)" bash -c '
  [ "$(grep -c "^BOUND " "$1/$2/redaction_proof.txt")" = 1 ] && [ "$(grep -c "^BOUND " "$1/$3/redaction_proof.txt")" = 2 ] &&
  [ "$(grep -c "^BOUND " "$1/$4/redaction_proof.txt")" = 1 ] && grep -q "가린 회수 증명 1 줄" "$5"' _ "$C" "$CA" "$PB" "$CB" "$T/v2_510001.log"

# ── 8. 실물 부모 — 저장소에 회수된 402147 폴더 (회수 커밋 0be078d00) · 회수 뒤 도구가 쓰는 셋 (증명 · 장부) 은 빼고 스냅숏 ──
#   작은 나무 $RT = 가짜 origin 과 같은 것 (도구 · 입력 · manifest 가 가리키는 자료) + 실물 부모를 실제 자리에 (증명의 dir 이 실물과 같아야 미리 낸 값과 견준다)
REAL=$REPO/$DST; RT=$T/realtree
[ -f "$REAL/collect_402147.txt" ] || die "실물 부모가 저장소에 없다 ($DST — 회수 커밋 0be078d00 이후 판에서 돌린다)"
mkdir -p "$T/snap/REAL" && find "$REAL" -maxdepth 1 -type f ! -name legacy_parent_proof.json ! -name rerun_ledger.json ! -name stress_ledger.json \
  -exec cp {} "$T/snap/REAL/" \; || die "실물 부모 스냅숏 실패"
( cd "$T/snap/REAL" && sha256sum -c --quiet RAW_SHA256SUMS && [ "$(ls | LC_ALL=C sort)" = "$( { awk '{print $2}' RAW_SHA256SUMS; echo RAW_SHA256SUMS; } | LC_ALL=C sort)" ] ) \
  || die "실물 부모 스냅숏 ≠ RAW_SHA256SUMS (회수 꼴이 아니다)"
python3 - "$T/snap/REAL/02_open_relax.out" "$T/snap/REAL/02_open_relax.in" "$T/outs/real.json" > "$T/outs/real_blk.txt" <<'PY' || die "실물 02 출력에서 마지막 다 쓰인 좌표 블록을 못 읽는다"
# 도구와 따로 읽는다 — 'ATOMIC_POSITIONS (angstrom)' 뒤 원자 줄이 nat 개 다 있는 블록 가운데 마지막 (번호 = .out 안 몇 번째 블록)
import json, re, sys
out, inp, dst = sys.argv[1:4]
nat = int(re.search(r"(?m)^\s*nat\s*=\s*(\d+)\s*$", open(inp).read()).group(1))
row = re.compile(r"^\s*([A-Z][a-z]?)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)(?:\s+[01]\s+[01]\s+[01])?\s*$")
lines = open(out, encoding="utf-8", errors="replace").read().split("\n")
blocks = []
for i, ln in enumerate(lines):
    if ln.strip() == "ATOMIC_POSITIONS (angstrom)":
        rows = []
        for x in lines[i + 1:i + 1 + nat]:
            m = row.match(x)
            if not m:
                break
            rows.append((m.group(1), [float(m.group(k)) for k in (2, 3, 4)]))
        blocks.append(rows)
full = [k for k, b in enumerate(blocks) if len(b) == nat]
if not full:
    sys.exit("다 쓰인 블록 없음")
k = full[-1]
json.dump({"p3": [p for _, p in blocks[k]], "els": [e for e, _ in blocks[k]], "block": k + 1, "nblk": len(blocks)}, open(dst, "w"))
print(k + 1, len(blocks), nat)
PY
read -r RBLK RNBLK RNAT < "$T/outs/real_blk.txt"
[ "$RNAT" = 156 ] && [ "$RBLK" -ge 1 ] || die "실물 02 출력 블록 판독이 이상하다 ($(cat "$T/outs/real_blk.txt"))"
cp -a "$S/." "$RT" && rm -rf "$RT/.git" "$RT/README_fake.md" && mkdir -p "$RT/$RAWP" || die "작은 나무 실패"
git -C "$REPO" show "$OLD_TOOL_COMMIT:tools/wad/gb_rigid_separation.py" > "$T/gt_old.py" 2>/dev/null && [ "$(sha "$T/gt_old.py")" = "$OLD_TOOL_SHA" ] \
  || die "git 이력에서 고치기 전 판독 도구 ($OLD_TOOL_COMMIT · d9fd…) 를 못 꺼낸다"
cp -a "$T/snap/REAL" "$RT/$DST" && cp "$T/gt_old.py" "$RT/tools/wad/gb_rigid_separation.py" || die "작은 나무에 실물 부모 · 옛 도구를 못 넣는다"
( cd "$RT" && GB_RELAX_LEDGER_TEST_ONLY=1 GB_RELAX_LEDGER="$T/rt_old.ledger" python3 tools/wad/gb_rigid_separation.py read --relax --dir "$DST" --json "$T/outs/real_read_old.json" ) \
  > "$T/outs/real_read_old.out" 2> "$T/outs/real_read_old.err" || die "고치기 전 도구 read --relax 가 실물 부모에서 실패"

# ── 판독 칸 (③'–⑧) — 시험 폴더에서 다시 돌릴 수 있게 (변이 M2 가 도구만 바꿔 다시 부른다) ──
restore() { git -C "$C" checkout -q "$FIX" -- "$1" 2>/dev/null; git -C "$C" clean -qfd -- "$1"; }
cpd() { rm -rf "${C:?}/$2"; mkdir -p "$(dirname "$C/$2")" && cp -a "$1" "$C/$2"; }   # $1 스냅숏 (절대) → $2 저장소 상대 새 자리 (윗 폴더는 만든다)
prep() {  # $1 부모 · $2 새 폴더 · $3 이름표 → $T/k/$3.{out,err} · 장부 $T/k/$3.ledger · 끝 코드
  ( cd "$C" && GB_RELAX_LEDGER_TEST_ONLY=1 GB_RELAX_LEDGER="$T/k/$3.ledger" python3 "$GT" prepare --rerun --from "$1" --tag 02_open_relax --out "$2" > "$T/k/$3.out" 2> "$T/k/$3.err" )
}
nowrite() { [ ! -e "$C/$2" ] && [ ! -e "$C/$1/rerun_ledger.json" ] && [ ! -e "$T/k/$3.ledger" ]; }
legacy() { ( cd "$C" && python3 "$PM" legacy --dir "$1" ${3:+"$3"} > "$T/k/$2.leg" 2>&1 ); }   # $1 폴더 · $2 이름표 · [$3 --check]
rd() {  # $1 폴더 · $2 이름표 · [$3… 덧 인자 (예 --legacy_proof)] → $T/k/$2.sum (RUNNER · REC · FSF · BAD)
  ( cd "$C" && GB_RELAX_LEDGER_TEST_ONLY=1 GB_RELAX_LEDGER="$T/k/$2.ledger" python3 "$GT" read --relax --dir "$1" --json "$T/k/$2.json" "${@:3}" > "$T/k/$2.out" 2> "$T/k/$2.err" )
  python3 - "$T/k/$2.json" > "$T/k/$2.sum" 2>&1 <<'PY'
import json, sys
try:
    r = json.load(open(sys.argv[1]))
except (OSError, ValueError) as e:
    print("NOJSON", e)
    sys.exit(0)
g = r.get("gates") or {}
rs = g.get("runner_status") or {}
print("RUNNER", rs.get("mode"), rs.get("pass"))
for k, v in sorted((rs.get("receipts") or {}).items()):
    print("REC", k, v)
for k, v in sorted(g.items()):
    if k.startswith("first_scf_from"):
        print("FSF", k, (v or {}).get("pass"), json.dumps(v, ensure_ascii=False))
print("BAD", " ".join(rs.get("bad") or []))
PY
}
mkpc() {  # $1 폴더 (저장소 상대) · [$2 OUT_SHA256] — 현행 실행기 꼴 손 사후 검사 (위조 — 임시 사본에만)
  local d=$C/$1 o=${2:-}
  [ -n "$o" ] || o=$(sha "$d/02_open_relax.out")
  printf 'STEP=02_open_relax\nRC=4\nPOSTCHECK=ok\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' \
    "$(sha "$d/02_open_relax.in")" "$(sha "$d/PSEUDO_SHA256")" "$o" "$(sha "$C/tools/lib/qe_gpu_runtime.sh")" > "$d/02_open_relax.postcheck"
}
mkrc() {  # $1 폴더 · $2 단계 — 현행 실행기 꼴 손 영수증 (위조 — 임시 사본 · 되돌리는 자리에만)
  local d=$C/$1
  printf 'STEP=%s\nRC=0\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' "$2" "$(sha "$d/$2.in")" "$(sha "$d/PSEUDO_SHA256")" "$(sha "$d/$2.out")" \
    "$(sha "$C/tools/lib/qe_gpu_runtime.sh")" > "$d/$2.receipt"
}
r1sum() {  # $1 새 폴더 · $2 부모 (둘 다 저장소 상대) · [$3 기대 좌표 json (기본 흉내 p3)] · [$4 뿌리 (기본 $C)] → stdout
  local rt=${4:-$C}
  python3 - "$rt/$1" "${3:-$T/outs/p3.json}" "$rt/$2" "$2" <<'PY'
import json, os, re, sys
n, p3f, par, prel = sys.argv[1:5]
t = open(os.path.join(n, "02_open_relax_r1.in")).read()
m = json.load(open(os.path.join(n, "manifest.json")))
ex = json.load(open(p3f))
p3 = ex["p3"]
blk = t.split("ATOMIC_POSITIONS angstrom\n", 1)[1].split("K_POINTS", 1)[0].strip().splitlines()
rows = [[float(x) for x in ln.split()[1:4]] for ln in blk]
dmax = max(abs(a - b) for ra, rb in zip(rows, p3) for a, b in zip(ra, rb)) if len(rows) == len(p3) else None
s0, s1 = m["states"][0], m["states"][1]
ro = s1.get("rerun_of") or {}
print("BETA", re.findall(r"(?m)^    mixing_beta  = (.*)$", t))
print("PREFIX", re.findall(r"(?m)^    prefix      = (.*)$", t), "OUTDIR", re.findall(r"(?m)^    outdir      = (.*)$", t))
print("NAT", len(rows), "DMAX_P3", dmax)
print("S0", s0["tag"], s0.get("run"), (s0.get("carried") or {}).get("from") == prel)
print("S1", s1["tag"], ro.get("tag"), (ro.get("carry") or {}).get("carried_block"), (s1.get("first_scf_from") or {}).get("tag"))
print("RERUN", m["rerun"]["count"], m["rerun"]["max"], m["rerun"]["new_tag"], ((m["rerun"].get("of") or {}).get("dir")) == prel)
print("INS", sorted(f for f in os.listdir(n) if f.endswith(".in")))
print("LEDGER", os.path.exists(os.path.join(par, "rerun_ledger.json")))
if "els" in ex:   # ⑧ 실물 — 원소 순서도 (이 시험이 실물 02 .out 에서 따로 읽은 것)
    print("ELS", [ln.split()[0] for ln in blk] == ex["els"])
PY
}
r1ok() {  # $1 요약 · $2 새 폴더 · [$3 넘긴 블록 번호 (기본 3 = 흉내 p3)] · [$4 뿌리 (기본 $C)] — 카드 R1 꼴 (02_open_relax_r1 하나 · beta 0.1 · prefix/outdir · 좌표 · 01 옮겨 옴 · 1/1 · 봉인)
  grep -qxF "BETA ['0.1']" "$1" && grep -qxF "PREFIX [\"'02_open_relax_r1'\"] OUTDIR [\"'./tmp_02_open_relax_r1'\"]" "$1" &&
  grep -qE "^NAT 156 DMAX_P3 [0-9.e-]+$" "$1" && awk '/^NAT/ {exit !($4 < 1e-9)}' "$1" &&
  grep -qxF "S0 01_gb_relax carried True" "$1" && grep -qxF "S1 02_open_relax_r1 02_open_relax ${3:-3} 02_open_relax" "$1" &&
  grep -qxF "RERUN 1 1 02_open_relax_r1 True" "$1" && grep -qxF "INS ['02_open_relax_r1.in']" "$1" && grep -qxF "LEDGER True" "$1" &&
  ( cd "${4:-$C}/$2" && sha256sum -c --quiet SHA256SUMS )
}
has() { grep -qF -- "$2" "$1"; }
mkman() {  # $1 = 구 러너 부모 (저장소 상대) → $T/k/manual.json — 값이 다 맞는 손 증명 (--legacy_proof · FO P0-2 꼴 · Codex GM P/proof.py 의 manual.json 과 같은 칸)
  python3 -B - "$C/$1" "$T/k/manual.json" "$REPO/tools/wad" <<'PY'
import hashlib, json, os, sys
d, o, w = sys.argv[1:4]
sys.path.insert(0, w)
import gb_rigid_separation as g
sha = lambda f: hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest()
ct = "01_gb_relax"
m = {"job_id": g.LEGACY_010_JOB_ID, "job_name": g.LEGACY_010_JOB_NAME, "parent_inputs_sha256_file_sha256": sha("SHA256SUMS"),
     "parent_pseudo_sha256": sha("PSEUDO_SHA256"), "parent_chain_log_sha256": sha("chain.log"), "parent_done_sha256": sha("done.txt")}
json.dump(dict(m, sacct_line="%s|%s|FAILED|4:0" % (g.LEGACY_010_JOB_ID, g.LEGACY_010_JOB_NAME), carried_outputs_sha256={ct: sha(ct + ".out")},
               carried_step_success={ct: dict(m, step_rc=0, in_sha256=sha(ct + ".in"), out_sha256=sha(ct + ".out"))}), open(o, "w"))
PY
}
json_near() {  # $1 · $2 = JSON — 값이 다 같다 · rmsd_A 만 상대 1e-12 안에서 다를 수 있다 (고치기 전 도구 = 내장 sum — python 3.11 · 3.12 끝자리가 갈린다 · 12-17 리뷰 GM P1-3)
  python3 -B - "$1" "$2" <<'PY'
import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:3])
def eq(x, y, k=None):
    if isinstance(x, dict) and isinstance(y, dict):
        return x.keys() == y.keys() and all(eq(x[q], y[q], q) for q in x)
    if isinstance(x, list) and isinstance(y, list):
        return len(x) == len(y) and all(eq(u, v, k) for u, v in zip(x, y))
    if k == "rmsd_A" and type(x) is float and type(y) is float:
        return abs(x - y) <= 1e-12 * max(1.0, abs(x), abs(y))
    return type(x) is type(y) and x == y
sys.exit(0 if eq(a, b) else 1)
PY
}
E64=$(printf 'e%.0s' $(seq 64)); D64=$(printf 'd%.0s' $(seq 64))
WANT_B1="멈춤 — 02_open_relax: 실패 단계 사후 입력/PP 무결성 검증 미확보 (02_open_relax.postcheck OUT_SHA256 불일치) — 실패 단계 좌표/첫 SCF 승계 보류 (파일 안 씀)"
lneg() {  # $1 이름표 · $2 증명 거부 까닭 조각 · $3 바꾸기 (eval · $X = 사본) · [$4 = noraw] — 사본에 증명을 먼저 내고 폴더를 바꾼다
  local X=${DST}_$1 r
  cpd "$T/snap/L1" "$X"; rm -f "$C/$X/legacy_parent_proof.json"; legacy "$X" "$1w" || { echo "      ($1 증명을 못 냈다)"; return 1; }
  eval "$3" || { echo "      ($1 바꾸기 실패)"; return 1; }
  [ "${4:-}" = noraw ] || reraw "$X"
  legacy "$X" "$1c" --check; r=$?
  { [ "$r" = 2 ] && has "$T/k/$1c.leg" "$2"; } || { echo "      ($1 legacy --check rc=$r)"; return 1; }
  prep "$X" "${OUTR1}_$1" "$1"; r=$?
  { [ "$r" = 2 ] && has "$T/k/$1.err" "구 러너 부모 증명 무효" && nowrite "$X" "${OUTR1}_$1" "$1"; } || { echo "      ($1 prepare rc=$r)"; return 1; }
}
bneg() {  # $1 이름표 · $2 거부 원문 (full) 또는 조각 · $3 바꾸기 (eval · $X = 사본) · [$4 = noraw] · [$5 = full]
  local X=$RAWP/pb_$1/${PB##*/} r   # 사본도 잡 폴더 이름 그대로 (PP 줄 = ~/work/ibb_jobs/<이 이름>/pseudo_local · 2026-12-16 R7)
  cpd "$T/snap/PB" "$X"; eval "$3" || { echo "      ($1 바꾸기 실패)"; return 1; }
  [ "${4:-}" = noraw ] || reraw "$X"
  prep "$X" "${R1B}_$1" "$1"; r=$?
  { [ "$r" = 2 ] && nowrite "$X" "${R1B}_$1" "$1"; } || { echo "      ($1 prepare rc=$r)"; return 1; }
  if [ "${5:-}" = full ]; then [ "$(cat "$T/k/$1.err")" = "$2" ]; else has "$T/k/$1.err" "$2"; fi
}
pneg() {  # $1 이름표 · $2 사후 검사 거부의 [ ] 안 (까닭 원문 전부) · $3 02 출력 바꾸기 (eval · $F = 사본 02 출력) — 실물 사본 (collect 뺌 = 현행 실행기 폴더인 척) + 손 사후 검사
  local X=${DST}_$1 F r
  cpd "$T/snap/REAL" "$X"; rm -f "$C/$X/collect_402147.txt"; F=$C/$X/02_open_relax.out
  { eval "$3" && ! cmp -s "$F" "$T/snap/REAL/02_open_relax.out"; } || { echo "      ($1 바꾸기 실패)"; return 1; }
  mkpc "$X"; prep "$X" "${OUTR1}_$1" "$1"; r=$?
  { [ "$r" = 2 ] && has "$T/k/$1.err" "02_open_relax.postcheck — " && has "$T/k/$1.err" "(실행기 사후 검사가 아니다 · 손으로 만든 증명 거부) [$2]) —" &&
    nowrite "$X" "${OUTR1}_$1" "$1"; } || { echo "      ($1 prepare rc=$r)"; return 1; }
}

run_checks() {
  { git -C "$C" reset -q --hard "$FIX" && git -C "$C" clean -qfdx; } || { echo "  ✗ 시험 폴더로 못 돌린다"; bad=$((bad+1)); return; }
  [ -n "${1:-}" ] && cp "$1" "$GT"   # 변이 M2 — 판독 도구만 바꿔 끼운다
  [ -n "${E2E_PM:-}" ] && cp "$E2E_PM" "$PM"   # 증명 모듈 바꿔 끼우기 (빨강 전 확인)
  rm -rf "$T/k"; mkdir -p "$T/k"
  local L=$DST x rc

  # ③' 실물 꼴 (증명 없음) 사본 — 오늘과 같은 거부 원문
  cpd "$T/snap/L0" "${L}_l0"; prep "${L}_l0" "${OUTR1}_l0" l0; rc=$?; LAST=$T/k/l0.err
  chk "③' 실물 꼴 사본 · 증명 없음 — prepare rc 2 · 오늘과 같은 거부 원문 · 쓴 것 없음" eval '[ "$rc" = 2 ] && [ "$(cat "$T/k/l0.err")" = "$WANT_REFUSE" ] && nowrite "${L}_l0" "${OUTR1}_l0" l0'

  # ④ 손 증명 (임시 사본)
  cpd "$T/snap/L0" "${L}_d2"; mkpc "${L}_d2"; prep "${L}_d2" "${OUTR1}_d2" d2; rc=$?; LAST=$T/k/d2.err
  chk "④ 구 러너 회수 폴더 (collect) 에 손 사후 검사 (값은 다 맞음) — rc 2 · '구 러너 회수 폴더의 02_open_relax.postcheck' · 쓴 것 없음" \
    eval '[ "$rc" = 2 ] && has "$T/k/d2.err" "구 러너 회수 폴더의 02_open_relax.postcheck — 옛 실행기는 사후 검사를 쓰지 않는다 (손으로 만든 증명 거부)" && nowrite "${L}_d2" "${OUTR1}_d2" d2'
  cpd "$T/snap/L1" "${L}_d2c"; rm -f "$C/${L}_d2c/collect_402147.txt"; mkpc "${L}_d2c"; prep "${L}_d2c" "${OUTR1}_d2c" d2c; rc=$?; LAST=$T/k/d2c.err
  chk "④ collect 를 빼도 증명 파일이 있으면 구 러너 폴더 — 손 사후 검사 거부 (같은 원문) · 쓴 것 없음" \
    eval '[ "$rc" = 2 ] && has "$T/k/d2c.err" "구 러너 회수 폴더의 02_open_relax.postcheck" && nowrite "${L}_d2c" "${OUTR1}_d2c" d2c'
  cpd "$T/snap/L0" "${L}_d2b"; rm -f "$C/${L}_d2b/collect_402147.txt"; mkpc "${L}_d2b"; prep "${L}_d2b" "${OUTR1}_d2b" d2b; rc=$?; LAST=$T/k/d2b.err
  chk "④ collect 를 빼 현행 실행기 폴더인 척 + 손 사후 검사 — rc 2 · 'PP 를 pseudo_local 밖에서 읽었다' · 쓴 것 없음" \
    eval '[ "$rc" = 2 ] && has "$T/k/d2b.err" "02_open_relax.postcheck — 출력의 PP 를 pseudo_local 밖에서 읽었다 (실행기 사후 검사가 아니다 · 손으로 만든 증명 거부)" && nowrite "${L}_d2b" "${OUTR1}_d2b" d2b'
  cpd "$T/snap/L0" "${L}_d3"; rm -f "$C/${L}_d3/collect_402147.txt"; mkpc "${L}_d3" 0000000000000000000000000000000000000000000000000000000000000000
  prep "${L}_d3" "${OUTR1}_d3" d3; rc=$?; LAST=$T/k/d3.err
  chk "④ OUT_SHA256 이 틀린 사후 검사 — rc 2 · 'OUT_SHA256 불일치' (가린 회수 증명 없음 → 덧말 없음) · 쓴 것 없음" \
    eval '[ "$rc" = 2 ] && has "$T/k/d3.err" "(02_open_relax.postcheck OUT_SHA256 불일치) —" && nowrite "${L}_d3" "${OUTR1}_d3" d3'
  cpd "$T/snap/L0" "${L}_d4"; rm -f "$C/${L}_d4/collect_402147.txt"; mkpc "${L}_d4" "$(sha "$JD/02_open_relax.out")"
  prep "${L}_d4" "${OUTR1}_d4" d4; rc=$?; LAST=$T/k/d4.err
  chk "④ 가림 전 원 출력 sha (현행 실행기가 적는 값) 의 사후 검사 · 가린 회수 증명 없음 — rc 2 · 'OUT_SHA256 불일치' (발견 ② 재현) · 쓴 것 없음" \
    eval '[ "$rc" = 2 ] && has "$T/k/d4.err" "(02_open_relax.postcheck OUT_SHA256 불일치) —" && ! cmp -s "$JD/02_open_relax.out" "$C/${L}_d4/02_open_relax.out" && nowrite "${L}_d4" "${OUTR1}_d4" d4'

  # ④' PP 줄 꼴 — 실물 사본 (collect 뺌) + 02 출력 바꿈 + 손 사후 검사 (값은 다 맞음) · 2026-12-16 리뷰 GL R7 (agy A-P1-1 · Codex 재현 꼴)
  chk "④' 음성 PP 블록 넷을 지움 (원소 수 줄은 남음) — rc 2 · '[PP줄수0≠원소수4]' · 쓴 것 없음" \
    pneg p1 "PP줄수0≠원소수4" 'sed -i "/PseudoPot\. #/,+1d" "$F"'
  chk "④' 음성 한 줄 PP (경로를 머리 줄에 붙임) — '[PP줄꼴깨짐(머리4·읽음0),PP줄수0≠원소수4]'" \
    pneg p2 "PP줄꼴깨짐(머리4·읽음0),PP줄수0≠원소수4" 'sed -i "/PseudoPot\. #/{N;s/\n[ \t]*/ /}" "$F"'
  chk "④' 음성 'PseudoPot.#' (빈칸 없음 · 경로 ~/work/pseudo 그대로) — '[PP출처≠pseudo_local(pseudo)]' (전 판은 통과)" \
    pneg p3 "PP출처≠pseudo_local(pseudo)" 'sed -i "s/PseudoPot\. #/PseudoPot.#/" "$F"'
  chk "④' 음성 'PseudoPot.  #' (빈칸 둘) — '[PP출처≠pseudo_local(pseudo)]' (전 판은 통과)" \
    pneg p4 "PP출처≠pseudo_local(pseudo)" 'sed -i "s/PseudoPot\. #/PseudoPot.  #/" "$F"'
  chk "④' 음성 경로 ~/work/pseudo_local/… — '[PP출처≠pseudo_local(다른잡:work)]' (전 판은 통과)" \
    pneg p5 "PP출처≠pseudo_local(다른잡:work)" 'sed -i "s#~/work/pseudo/#~/work/pseudo_local/#" "$F"'
  chk "④' 음성 경로 ~/work/ibb_jobs/x/../<이 폴더>/pseudo_local/… (펼치면 맞는 자리) — '[PP출처≠pseudo_local(점·빈칸경로)]'" \
    pneg p6 "PP출처≠pseudo_local(점·빈칸경로)" 'sed -i "s#~/work/pseudo/#~/work/ibb_jobs/x/../${X##*/}/pseudo_local/#" "$F"'
  chk "④' 음성 상대 경로 work/ibb_jobs/<이 폴더>/pseudo_local/… — '[PP출처≠pseudo_local(상대경로)]'" \
    pneg p7 "PP출처≠pseudo_local(상대경로)" 'sed -i "s#~/work/pseudo/#work/ibb_jobs/${X##*/}/pseudo_local/#" "$F"'
  chk "④' 음성 남의 잡 pseudo_local (~/work/ibb_jobs/other_1/pseudo_local/…) — '[PP출처≠pseudo_local(다른잡:other_1)]'" \
    pneg p8 "PP출처≠pseudo_local(다른잡:other_1)" 'sed -i "s#~/work/pseudo/#~/work/ibb_jobs/other_1/pseudo_local/#" "$F"'
  chk "④' 음성 PP 블록 + 'number of atomic types' 줄까지 지움 — 입력 ntyp 로 '[PP줄수0≠원소수4]'" \
    pneg p9 "PP줄수0≠원소수4" 'sed -i -e "/PseudoPot\. #/,+1d" -e "/number of atomic types/d" "$F"'
  chk "④' 음성 이 폴더 꼴 경로 + PP 블록 하나 (S) 지움 — '[PP줄수3≠원소수4]' 하나" \
    pneg p10 "PP줄수3≠원소수4" 'sed -i -e "s#~/work/pseudo/#~/work/ibb_jobs/${X##*/}/pseudo_local/#" -e "/PseudoPot\. # 4 for S/,+1d" "$F"'

  # ⑤ 구 러너 부모 증명
  legacy "${L}_l0" l0; rc=$?; LAST=$T/k/l0.leg
  chk "⑤ 실물 꼴 (PSEUDO_NOW=bad) — legacy --dir rc 2 · 까닭 PSEUDO_NOW · 증명 안 씀" \
    eval '[ "$rc" = 2 ] && has "$T/k/l0.leg" "≠ PSEUDO_NOW=ok" && [ ! -e "$C/${L}_l0/legacy_parent_proof.json" ]'
  cpd "$T/snap/L1" "${L}_pos"; rm -f "$C/${L}_pos/legacy_parent_proof.json"
  legacy "${L}_pos" posc --check; rc=$?; LAST=$T/k/posc.leg
  chk "⑤ 흉내 부모 — legacy --check 는 증명 파일이 없으면 rc 2 · 안 씀" eval '[ "$rc" = 2 ] && [ ! -e "$C/${L}_pos/legacy_parent_proof.json" ]'
  legacy "${L}_pos" posw; rc=$?; LAST=$T/k/posw.leg
  chk "⑤ 흉내 부모 — legacy --dir rc 0 · 증명 씀 (잡 402147 · 실패 02 rc=4 · 성공 01 · sacct FAILED 4:0)" \
    eval '[ "$rc" = 0 ] && [ -s "$C/${L}_pos/legacy_parent_proof.json" ] && has "$T/k/posw.leg" "잡 402147 gbrlx010 · 010_0.25 · 실패 단계 02_open_relax rc=4 · 성공 단계 01_gb_relax" && has "$T/k/posw.leg" "sacct 402147|gbrlx010|FAILED|4:0"'
  prep "${L}_pos" "${OUTR1}_pos" pos; rc=$?; LAST=$T/k/pos.err
  chk "⑤ 증명 있음 — prepare --rerun rc 0" test "$rc" = 0
  r1sum "${OUTR1}_pos" "${L}_pos" > "$T/k/pos.sum" 2>&1; LAST=$T/k/pos.sum
  chk "⑤ 새 입력 = 카드 R1 — 02_open_relax_r1 하나 · mixing_beta 0.1 · prefix/outdir 02_open_relax_r1 · 좌표 p3 (1e-9 Å) · 01 옮겨 옴 · 1/1 · 봉인 · 부모 rerun_ledger" \
    r1ok "$T/k/pos.sum" "${OUTR1}_pos"
  legacy "${L}_pos" posc2 --check; rc=$?; LAST=$T/k/posc2.leg
  chk "⑤ prepare 뒤에도 증명 그대로 (rerun_ledger.json 은 회수 뒤 도구가 쓰는 파일 — 목록 밖)" test "$rc" = 0
  LAST=""
  chk "⑤ 음성 고친 증명 (rc 4→5) — --check 거부 · prepare rc 2 · 쓴 것 없음" lneg n1 "다시 낸 것과 다르다" 'sed -i "s/\"rc\": 4/\"rc\": 5/" "$C/$X/legacy_parent_proof.json"' noraw
  chk "⑤ 음성 잡 번호 402148 — collect JOB 줄 거부 · prepare rc 2" lneg n2 "collect JOB 줄" 'sed -i "s/^JOB=402147 /JOB=402148 /" "$C/$X/collect_402147.txt"'
  chk "⑤ 음성 봉인 줄 (다른 봉인 sha) — collect SEAL 줄 거부 · prepare rc 2" lneg n3 "collect SEAL 줄" 'sed -i "s/$EXP/42f4aa1e56ef222b345bfd722c134055554ad23b773718bbd98621d7d7f1f4c2/" "$C/$X/collect_402147.txt"'
  chk "⑤ 음성 봉인 (02 입력 + SHA256SUMS 다시) — 승인 봉인 아님 · prepare rc 2" lneg n4 "SHA256SUMS sha256 ≠ 승인 010_0.25 검수본" \
    'printf "\n" >> "$C/$X/02_open_relax.in" && ( cd "$C/$X" && sha256sum 01_gb_relax.in 02_open_relax.in manifest.json R0.txt > "$T/S.n" && mv "$T/S.n" SHA256SUMS )'
  chk "⑤ 음성 PSEUDO_NOW=bad — 거부 · prepare rc 2" lneg n5 "≠ PSEUDO_NOW=ok" 'sed -i "s/^PSEUDO_NOW=ok (/PSEUDO_NOW=bad (/" "$C/$X/collect_402147.txt"'
  chk "⑤ 음성 VERDICT=NOT_EXIT_STOP — 거부 · prepare rc 2" lneg n6 "≠ VERDICT=EXIT_STOP" 'sed -i "s/^VERDICT=EXIT_STOP$/VERDICT=NOT_EXIT_STOP/" "$C/$X/collect_402147.txt"'
  chk "⑤ 음성 collect 없음 — 필수 파일 없음 · prepare rc 2 (증명 파일이 남아 있어도)" lneg n7 "필수 파일 없음 ['collect_402147.txt']" 'rm "$C/$X/collect_402147.txt"'
  chk "⑤ 음성 sacct 없음 — 필수 파일 없음 (잡 폴더 밖 증인 없음 → 받지 않는다) · prepare rc 2" lneg n8 "필수 파일 없음 ['sacct_402147.txt']" 'rm "$C/$X/sacct_402147.txt"'
  cpd "$T/snap/L1" "${L}_g9"; rm -f "$C/${L}_g9/legacy_parent_proof.json"; legacy "${L}_g9" g9w   # 증명은 이 폴더 이름으로 다시 (⑤ 양성과 같은 꼴 — 전 판 도구면 발급된다)
  ( cd "$C" && GB_RELAX_LEDGER="$T/k/g9.ledger" python3 "$GT" prepare --rerun --from "${L}_g9" --tag 02_open_relax --out "${OUTR1}_g9" > "$T/k/g9.out" 2> "$T/k/g9.err" ); rc=$?; LAST=$T/k/g9.err
  chk "⑤ 음성 (12-17 리뷰 GM P2-g) 공식 prepare --rerun 에 GB_RELAX_LEDGER (시험 스위치 없음 · 부모 장부 없음 = 지운 꼴 · 증명은 맞음) — rc 2 · 'GB_RELAX_LEDGER 가 있다' · 쓴 것 없음 (새 폴더 · 부모 장부 · 그 장부 · 공용 장부)" \
    eval '[ "$rc" = 2 ] && has "$T/k/g9.err" "GB_RELAX_LEDGER 가 있다" && nowrite "${L}_g9" "${OUTR1}_g9" g9 && [ ! -e "$C/.gb_relax_ledger.json" ]'
  cpd "$T/snap/L1" "${L}_nm"; rm -f "$C/${L}_nm/legacy_parent_proof.json"; legacy "${L}_nm" nmw
  mv "$PM" "$T/pm.away"; prep "${L}_nm" "${OUTR1}_nm" nm; rc=$?; mv "$T/pm.away" "$PM"; LAST=$T/k/nm.err
  chk "⑤ 증명 모듈 파일이 없으면 — prepare rc 2 · '못 읽는다' · 쓴 것 없음 (닫힌 쪽)" \
    eval '[ "$rc" = 2 ] && has "$T/k/nm.err" "gb_relax_parent_proofs.py 를 못 읽는다" && nowrite "${L}_nm" "${OUTR1}_nm" nm'

  # ⑥ 사슬 A — 자식 read --relax
  rd "$CA" a0; LAST=$T/k/a0.sum
  chk "⑥ 사슬 A read --relax — 실행기 통과 · 영수증 (가린 회수 증명) ok · 옮겨 온 01 = legacy_parent_proof · first_scf_from 통과 · redaction --dir 통과" \
    eval 'grep -qx "RUNNER receipt True" "$T/k/a0.sum" && grep -qx "REC 02_open_relax_r1 ok" "$T/k/a0.sum" && grep -qx "REC carried:01_gb_relax legacy_parent_proof" "$T/k/a0.sum" && grep -q "^FSF first_scf_from_02_open_relax_r1 True " "$T/k/a0.sum" && ( cd "$C" && python3 "$PM" redaction --dir "$CA" ) | grep -qx "  02_open_relax_r1.receipt: 가림 증명"'
  rm -f "$C/$DST/legacy_parent_proof.json"; rd "$CA" a1; restore "$DST"; LAST=$T/k/a1.sum
  chk "⑥ 음성 부모 증명 없음 — 옮겨 온 01 missing (오늘과 같다) · first_scf_from 거부 (postcheck 없음) · 실행기 불통" \
    eval 'grep -qx "REC carried:01_gb_relax missing" "$T/k/a1.sum" && grep -q "^FSF first_scf_from_02_open_relax_r1 False .*postcheck) 없음" "$T/k/a1.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/a1.sum"'
  sed -i 's/"rc": 4/"rc": 5/' "$C/$DST/legacy_parent_proof.json"; rd "$CA" a2; restore "$DST"; LAST=$T/k/a2.sum
  chk "⑥ 음성 부모 증명 고침 — 옮겨 온 01 legacy_parent_proof_failed · first_scf_from '구 러너 부모 증명 무효' · 실행기 불통" \
    eval 'grep -q "^REC carried:01_gb_relax legacy_parent_proof_failed(" "$T/k/a2.sum" && grep -q "^FSF first_scf_from_02_open_relax_r1 False .*구 러너 부모 증명 무효" "$T/k/a2.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/a2.sum"'
  mkrc "$DST" 01_gb_relax; rd "$CA" a3; restore "$DST"; LAST=$T/k/a3.sum
  chk "⑥ 음성 구 러너 부모에 손 영수증 (01 · 값은 다 맞음) — legacy_hand_receipt · 실행기 불통" \
    eval 'grep -qx "REC carried:01_gb_relax legacy_hand_receipt" "$T/k/a3.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/a3.sum"'
  rm -f "$C/$CA/redaction_proof.txt"; reraw "$CA"; rd "$CA" a4; restore "$CA"; LAST=$T/k/a4.sum
  chk "⑥ 음성 자식 가린 회수 증명 없음 — 영수증 'OUT_SHA256불일치' (덧말 없음 = 오늘과 같다) · 실행기 불통" \
    eval 'grep -qx "REC 02_open_relax_r1 OUT_SHA256불일치" "$T/k/a4.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/a4.sum"'
  sed -i "s/ raw=[0-9a-f]\{64\} / raw=$E64 /" "$C/$CA/redaction_proof.txt"; reraw "$CA"; rd "$CA" a5; restore "$CA"; LAST=$T/k/a5.sum
  chk "⑥ 음성 자식 증명 raw 틀림 — 'OUT_SHA256불일치(가린회수증명거부:증명 원본 sha256 ≠ …)' · 실행기 불통" \
    eval 'grep -qxF "REC 02_open_relax_r1 OUT_SHA256불일치(가린회수증명거부:증명 원본 sha256 ≠ 02_open_relax_r1.receipt 의 OUT_SHA256)" "$T/k/a5.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/a5.sum"'
  sed -i "s/ red=[0-9a-f]\{64\}$/ red=$D64/" "$C/$CA/redaction_proof.txt"; reraw "$CA"; rd "$CA" a6; restore "$CA"; LAST=$T/k/a6.sum
  chk "⑥ 음성 자식 증명 red 틀림 — '가린회수증명거부:증명 가린 본 sha256 ≠ 저장소 …' · 실행기 불통" \
    eval 'grep -qxF "REC 02_open_relax_r1 OUT_SHA256불일치(가린회수증명거부:증명 가린 본 sha256 ≠ 저장소 02_open_relax_r1.out)" "$T/k/a6.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/a6.sum"'
  sed -i "s/^JOB=510001 gbrlx010r1$/JOB=510009 gbrlx010r1/" "$C/$CA/redaction_proof.txt"; reraw "$CA"; rd "$CA" a10; restore "$CA"; LAST=$T/k/a10.sum
  chk "⑥ 음성 자식 증명 JOB 줄 ≠ 폴더 이름 (2026-12-16 GL R10) — '가린회수증명거부:redaction_proof.txt JOB=510009 … ≠ 폴더 이름 gbrlx010r1_510001' · 실행기 불통" \
    eval 'grep -qF "REC 02_open_relax_r1 OUT_SHA256불일치(가린회수증명거부:redaction_proof.txt JOB=510009 gbrlx010r1 ≠ 폴더 이름 gbrlx010r1_510001 " "$T/k/a10.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/a10.sum"'
  printf '{}\n' > "$C/$CA/legacy_parent_proof.json"; rd "$CA" a11; ( cd "$C" && python3 "$PM" redaction --dir "$CA" ) > "$T/k/a11.red" 2>&1; echo "rc=$?" >> "$T/k/a11.red"; restore "$CA"; LAST=$T/k/a11.red
  chk "⑥ 음성 현행 실행기 자식 폴더에 구 러너 증명 파일 (RAW 밖 · 2026-12-16 GL R9 · R8) — redaction --dir 거부 (RAW 목록에 없음 · 끝 코드 2) · read --relax 구 러너 폴더 손 영수증 거부" \
    eval 'grep -q "^  02_open_relax_r1.receipt: 거부: .*legacy_parent_proof.json" "$T/k/a11.red" && grep -qx "rc=2" "$T/k/a11.red" && grep -qx "RUNNER legacy_hand_receipt False" "$T/k/a11.sum"'
  ( cd "$C" && python3 "$PM" redaction --dir "$DST" ) > "$T/k/a12.red" 2>&1; echo "rc=$?" >> "$T/k/a12.red"; LAST=$T/k/a12.red
  chk "⑥ redaction --dir 볼 영수증 0 개 (구 러너 부모 · 2026-12-16 GL R10) — 끝 코드 3 · 판정 아님" \
    eval 'grep -q "영수증 · 사후 검사 0 개 — 볼 것이 없다" "$T/k/a12.red" && grep -qx "rc=3" "$T/k/a12.red"'
  sed -i 's#/work/ibb_jobs/gbrlx010r1_510001/pseudo_local/#/work/pseudo/#' "$C/$CA/02_open_relax_r1.out"; mkrc "$CA" 02_open_relax_r1; rd "$CA" a8; restore "$CA"; LAST=$T/k/a8.sum
  chk "⑥ 음성 손 영수증 (자식 · 출력의 PP 를 ~/work/pseudo 로 · 값은 다 맞음) — 'PP출처≠pseudo_local(pseudo)' · 실행기 불통" \
    eval 'grep -qxF "REC 02_open_relax_r1 PP출처≠pseudo_local(pseudo)" "$T/k/a8.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/a8.sum"'
  rm -f "$C/$DST/legacy_parent_proof.json" "$C/$DST/collect_402147.txt"; mkrc "$DST" 01_gb_relax; rd "$CA" a7; restore "$DST"; LAST=$T/k/a7.sum
  chk "⑥ 음성 부모를 현행 실행기 폴더인 척 (collect · 증명 빼고 손 영수증 01) — 옮겨 온 01 'PP출처≠pseudo_local(pseudo)' · 실행기 불통" \
    eval 'grep -qxF "REC carried:01_gb_relax PP출처≠pseudo_local(pseudo)" "$T/k/a7.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/a7.sum"'
  mkrc "$DST" 01_gb_relax; rd "$CA" a9 --legacy_proof /dev/null; restore "$DST"; LAST=$T/k/a9.sum
  chk "⑥ 음성 구 러너 부모에 손 영수증 + --legacy_proof /dev/null — 그래도 legacy_hand_receipt · 실행기 불통 (2026-12-16 리뷰 GL R8 · 전 판은 손 영수증 길로 넘어감)" \
    eval 'grep -qx "REC carried:01_gb_relax legacy_hand_receipt" "$T/k/a9.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/a9.sum"'
  mkman "$DST"; rd "$CA" a13 --legacy_proof "$T/k/manual.json"; LAST=$T/k/a13.sum
  chk "⑥ 대조 (12-17 리뷰 GM P2-e) 손 증명 (--legacy_proof · 값이 다 맞음 · 부모에 실행기 기록 없음) — 옮겨 온 01 legacy_ok" \
    eval 'grep -qx "REC carried:01_gb_relax legacy_ok" "$T/k/a13.sum"'
  printf 'STEP=01_gb_relax\nRC=4\n' > "$C/$DST/01_gb_relax.postcheck"; rd "$CA" a14 --legacy_proof "$T/k/manual.json"; rd "$CA" a14b; restore "$DST"; LAST=$T/k/a14.sum
  chk "⑥ 음성 (GM P2-e · Codex legacy_carry_.postcheck) 구 러너 부모에 01_gb_relax.postcheck + 손 증명 (값이 다 맞음) — 손 증명 길 전에 legacy_hand_receipt · 실행기 불통 (자동 길도 같다 · 전 판은 손 증명이면 legacy_ok)" \
    eval '( for k in a14 a14b; do grep -qx "REC carried:01_gb_relax legacy_hand_receipt" "$T/k/$k.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/$k.sum" || exit 1; done )'
  rm -f "$C/$DST/legacy_parent_proof.json" "$C/$DST/collect_402147.txt"; printf 'STEP=02_open_relax\nRC=4\n' > "$C/$DST/02_open_relax.postcheck"
  rd "$CA" a15 --legacy_proof "$T/k/manual.json"; restore "$DST"; LAST=$T/k/a15.sum
  chk "⑥ 음성 (GM P2-e) 부모 (구 러너 표지 뺌) 에 다른 단계 (02) 사후 검사 + 손 증명 — legacy_hand_receipt · '부모실행기기록있음(손증명거부)' · 실행기 불통 (전 판은 legacy_ok)" \
    eval 'grep -qx "REC carried:01_gb_relax legacy_hand_receipt" "$T/k/a15.sum" && grep -q "^BAD .*carried:01_gb_relax:부모실행기기록있음(손증명거부)" "$T/k/a15.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/a15.sum"'
  # ⑥' 구 러너 회수 폴더 자체에 손 영수증 둘 — STOPPED 빼고 RC=0 (agy A-P1-2 (a) 꼴 · 2026-12-16 R8)
  x=${L}_h8; cpd "$T/snap/REAL" "$x"; rm -f "$C/$x/STOPPED.txt"; sed -i 's/^RC=4 /RC=0 /' "$C/$x/done.txt"; mkrc "$x" 01_gb_relax; mkrc "$x" 02_open_relax
  rd "$x" h8; rd "$x" h8b --legacy_proof /dev/null; LAST=$T/k/h8.sum
  chk "⑥' 음성 구 러너 회수 폴더 (실물 사본 · collect) 에 손 영수증 둘 · STOPPED 빼고 RC=0 — legacy_hand_receipt 둘 · 실행기 불통 (--legacy_proof /dev/null 을 줘도)" \
    eval '( for k in h8 h8b; do grep -qx "RUNNER legacy_hand_receipt False" "$T/k/$k.sum" && grep -qx "REC 01_gb_relax legacy_hand_receipt" "$T/k/$k.sum" &&
      grep -qx "REC 02_open_relax legacy_hand_receipt" "$T/k/$k.sum" && grep -qx "BAD 01_gb_relax.receipt:구러너폴더영수증(손으로만든증명거부) 02_open_relax.receipt:구러너폴더영수증(손으로만든증명거부)" "$T/k/$k.sum" || exit 1; done )'

  # ⑦ 사슬 B — 현행 실행기 부모 (가린 회수)
  x=$RAWP/pb_pos/${PB##*/}; cpd "$T/snap/PB" "$x"; prep "$x" "${R1B}_pos" bpos; rc=$?; LAST=$T/k/bpos.err
  chk "⑦ 사슬 B — 가린 회수 증명 있음 → prepare --rerun rc 0" test "$rc" = 0
  r1sum "${R1B}_pos" "$x" > "$T/k/bpos.sum" 2>&1; LAST=$T/k/bpos.sum
  chk "⑦ 사슬 B 새 입력 = 카드 R1 꼴 (⑤ 와 같은 줄들)" r1ok "$T/k/bpos.sum" "${R1B}_pos"
  LAST=""
  chk "⑦ 음성 가린 회수 증명 없음 — rc 2 · 오늘과 같은 원문 ('02_open_relax.postcheck OUT_SHA256 불일치') · 쓴 것 없음" \
    bneg b1 "$WANT_B1" 'rm "$C/$X/redaction_proof.txt"' "" full
  chk "⑦ 음성 raw 틀림 — '(가린 회수 증명 거부: 증명 원본 sha256 ≠ 02_open_relax.postcheck 의 OUT_SHA256)'" \
    bneg b2 "(가린 회수 증명 거부: 증명 원본 sha256 ≠ 02_open_relax.postcheck 의 OUT_SHA256)" \
    'sed -i "/^BOUND 02_open_relax.postcheck /s/ raw=[0-9a-f]\{64\} / raw=$E64 /" "$C/$X/redaction_proof.txt"'
  chk "⑦ 음성 red 틀림 — '(가린 회수 증명 거부: 증명 가린 본 sha256 ≠ 저장소 02_open_relax.out)'" \
    bneg b3 "(가린 회수 증명 거부: 증명 가린 본 sha256 ≠ 저장소 02_open_relax.out)" \
    'sed -i "/^BOUND 02_open_relax.postcheck /s/ red=[0-9a-f]\{64\}$/ red=$D64/" "$C/$X/redaction_proof.txt"'
  chk "⑦ 음성 증명을 고치고 RAW 는 그대로 — '(가린 회수 증명 거부: RAW_SHA256SUMS 불일치 …)'" \
    bneg b4 "(가린 회수 증명 거부: RAW_SHA256SUMS 불일치 ['redaction_proof.txt']" \
    'sed -i "/^BOUND 02_open_relax.postcheck /s/ red=[0-9a-f]\{64\}$/ red=$D64/" "$C/$X/redaction_proof.txt"' noraw
  chk "⑦ 음성 02 출력이 폴더 밖 파일의 심볼릭 링크 — '(가린 회수 증명 거부: 출력이 증명 폴더 밖)'" \
    bneg b5 "(가린 회수 증명 거부: 출력이 증명 폴더 밖)" \
    'mkdir -p "$C/$RAWP/b5_outside" && mv "$C/$X/02_open_relax.out" "$C/$RAWP/b5_outside/" && ln -s "../../b5_outside/02_open_relax.out" "$C/$X/02_open_relax.out"' noraw
  rd "$CB" c0; LAST=$T/k/c0.sum
  chk "⑦ 사슬 B 자식 read --relax — 실행기 통과 · 영수증 ok · 옮겨 온 01 영수증 ok (부모 가린 회수 증명) · first_scf_from 통과" \
    eval 'grep -qx "RUNNER receipt True" "$T/k/c0.sum" && grep -qx "REC 02_open_relax_r1 ok" "$T/k/c0.sum" && grep -qx "REC carried:01_gb_relax ok" "$T/k/c0.sum" && grep -q "^FSF first_scf_from_02_open_relax_r1 True " "$T/k/c0.sum"'
  rm -f "$C/$PB/redaction_proof.txt"; reraw "$PB"; rd "$CB" c1; restore "$PB"; LAST=$T/k/c1.sum
  chk "⑦ 음성 부모 가린 회수 증명 없음 — 옮겨 온 01 'OUT_SHA256불일치' · first_scf_from 거부 · 실행기 불통" \
    eval 'grep -qx "REC carried:01_gb_relax OUT_SHA256불일치" "$T/k/c1.sum" && grep -q "^FSF first_scf_from_02_open_relax_r1 False .*02_open_relax.postcheck OUT_SHA256 불일치" "$T/k/c1.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/c1.sum"'
  sed -i "/^BOUND 01_gb_relax.receipt /s/ raw=[0-9a-f]\{64\} / raw=$E64 /" "$C/$PB/redaction_proof.txt"; reraw "$PB"; rd "$CB" c2; restore "$PB"; LAST=$T/k/c2.sum
  chk "⑦ 음성 부모 증명 01 raw 틀림 — 옮겨 온 01 'OUT_SHA256불일치(가린회수증명거부:증명 원본 …)' · first_scf_from 은 통과 (02 줄은 맞다) · 실행기 불통" \
    eval 'grep -qxF "REC carried:01_gb_relax OUT_SHA256불일치(가린회수증명거부:증명 원본 sha256 ≠ 01_gb_relax.receipt 의 OUT_SHA256)" "$T/k/c2.sum" && grep -q "^FSF first_scf_from_02_open_relax_r1 True " "$T/k/c2.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/c2.sum"'

  # ⑦' 영수증 기존 가드 음성 — 2026-12-15 하네스 (gb_relax_mutations.py) 에서 초록으로 남은 _check_runner_status 변이 (IN · PP · 오염 표지) 를 여기서 잡는다
  sed -i "s/^IN_SHA256=[0-9a-f]\{64\}$/IN_SHA256=$E64/" "$C/$CA/02_open_relax_r1.receipt"; reraw "$CA"; rd "$CA" g1; restore "$CA"; LAST=$T/k/g1.sum
  chk "⑦' 음성 자식 영수증 IN_SHA256 틀림 — 'IN_SHA256불일치' 하나 · 실행기 불통" \
    eval 'grep -qxF "REC 02_open_relax_r1 IN_SHA256불일치" "$T/k/g1.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/g1.sum"'
  sed -i "s/^IN_SHA256=[0-9a-f]\{64\}$/IN_SHA256=$E64/" "$C/$PB/01_gb_relax.receipt"; reraw "$PB"; rd "$CB" g2; restore "$PB"; LAST=$T/k/g2.sum
  chk "⑦' 음성 부모 (옮겨 온) 영수증 IN_SHA256 틀림 — 옮겨 온 01 'IN_SHA256불일치' 하나 · 실행기 불통" \
    eval 'grep -qxF "REC carried:01_gb_relax IN_SHA256불일치" "$T/k/g2.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/g2.sum"'
  sed -i "s/^PP_SHA256=[0-9a-f]\{64\}$/PP_SHA256=$E64/" "$C/$PB/01_gb_relax.receipt"; reraw "$PB"; rd "$CB" g3; restore "$PB"; LAST=$T/k/g3.sum
  chk "⑦' 음성 부모 (옮겨 온) 영수증 PP_SHA256 틀림 — 옮겨 온 01 'PP_SHA256불일치' 하나 · 실행기 불통" \
    eval 'grep -qxF "REC carried:01_gb_relax PP_SHA256불일치" "$T/k/g3.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/g3.sum"'
  echo "# x" >> "$C/$PB/PSEUDO_SHA256"; sed -i "s/^PP_SHA256=[0-9a-f]\{64\}$/PP_SHA256=$(sha "$C/$PB/PSEUDO_SHA256")/" "$C/$PB/01_gb_relax.receipt"
  reraw "$PB"; rd "$CB" g4; restore "$PB"; LAST=$T/k/g4.sum
  chk "⑦' 음성 부모 PP 목록 ≠ 자식 PP 목록 (부모 영수증은 부모 목록과 맞춤) — 옮겨 온 01 에 'PP_SHA256불일치' · 실행기 불통" \
    eval 'grep -qE "^REC carried:01_gb_relax (.*,)?PP_SHA256불일치(,.*)?$" "$T/k/g4.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/g4.sum"'
  : > "$C/$PB/01_gb_relax.tainted"; reraw "$PB"; rd "$CB" g5; restore "$PB"; LAST=$T/k/g5.sum
  chk "⑦' 음성 부모에 오염 표지 (01_gb_relax.tainted) — 옮겨 온 01 'tainted' · 실행기 불통" \
    eval 'grep -qx "REC carried:01_gb_relax tainted" "$T/k/g5.sum" && grep -qx "RUNNER receipt_failed False" "$T/k/g5.sum"'

  # ⑧ 실물 부모 — 회수 커밋 0be078d00 의 402147 폴더 (진짜 QE 줄 · 진짜 collect · PSEUDO_NOW=ok) · 증명 · 장부는 뺀 스냅숏
  cpd "$T/snap/REAL" "${L}_r0"; prep "${L}_r0" "${OUTR1}_r0" r0; rc=$?; LAST=$T/k/r0.err
  chk "⑧ 실물 부모 · 증명 없음 — prepare rc 2 · 오늘과 같은 거부 원문 · 쓴 것 없음 · 폴더 그대로" \
    eval '[ "$rc" = 2 ] && [ "$(cat "$T/k/r0.err")" = "$WANT_REFUSE" ] && nowrite "${L}_r0" "${OUTR1}_r0" r0 && diff -rq "$T/snap/REAL" "$C/${L}_r0" > /dev/null'
  cpd "$T/snap/REAL" "${L}_rh"; mkpc "${L}_rh"; prep "${L}_rh" "${OUTR1}_rh" rh; rc=$?; LAST=$T/k/rh.err
  chk "⑧ 실물 부모 + 손 사후 검사 (값은 다 맞음) — rc 2 · '구 러너 회수 폴더의 02_open_relax.postcheck' · 쓴 것 없음" \
    eval '[ "$rc" = 2 ] && has "$T/k/rh.err" "구 러너 회수 폴더의 02_open_relax.postcheck — 옛 실행기는 사후 검사를 쓰지 않는다 (손으로 만든 증명 거부)" && nowrite "${L}_rh" "${OUTR1}_rh" rh'
  # 실제 자리 (작은 나무 · 도구 = 지금 판 · 변이 M2 면 변이본)
  rm -rf "${RT:?}/$DST" "${RT:?}/$OUTR1"; cp -a "$T/snap/REAL" "$RT/$DST" && cp "$GT" "$RT/tools/wad/gb_rigid_separation.py" && cp "$PM" "$RT/tools/wad/gb_relax_parent_proofs.py"
  ( cd "$RT" && GB_RELAX_LEDGER_TEST_ONLY=1 GB_RELAX_LEDGER="$T/k/rr.ledger" python3 tools/wad/gb_rigid_separation.py read --relax --dir "$DST" --json "$T/k/rr.json" > "$T/k/rr.out" 2> "$T/k/rr.err" ); rc=$?; LAST=$T/k/rr.err
  chk "⑧ 실물 부모 read --relax (증명 전) — rc 0 · JSON · 화면 = 저장소 판독 기록 (de0a690c8) 과 바이트 같음 (python 판과 상관없이 — 12-17 리뷰 GM P1-3 math.fsum) · 고치기 전 도구 (d9fd…) 와 화면 · 오류 줄 바이트 같음 · JSON 은 rmsd_A 끝자리만 (상대 ≤ 1e-12)" \
    eval '[ "$rc" = 0 ] && cmp -s "$REPO/$RAWP/gbrlx010_402147_read_2026_12_15/read_relax.json" "$T/k/rr.json" && cmp -s "$REPO/$RAWP/gbrlx010_402147_read_2026_12_15/read_relax_stdout.txt" "$T/k/rr.out" &&
      cmp -s "$T/k/rr.out" "$T/outs/real_read_old.out" && cmp -s "$T/k/rr.err" "$T/outs/real_read_old.err" && json_near "$T/k/rr.json" "$T/outs/real_read_old.json"'
  ( cd "$RT" && python3 tools/wad/gb_relax_parent_proofs.py legacy --dir "$DST" > "$T/k/rw.leg" 2>&1 ); rc=$?; LAST=$T/k/rw.leg
  chk "⑧ 실물 부모 legacy --dir — rc 0 · 증명 sha256 = 미리 낸 값 (1b51c8cd…) · 저장소에 증명이 들어와 있으면 그것과 바이트 같음" \
    eval '[ "$rc" = 0 ] && [ "$(sha "$RT/$DST/legacy_parent_proof.json")" = "$REAL_PROOF_SHA" ] && { [ ! -e "$REAL/legacy_parent_proof.json" ] || cmp -s "$REAL/legacy_parent_proof.json" "$RT/$DST/legacy_parent_proof.json"; }'
  ( cd "$RT" && python3 tools/wad/gb_relax_parent_proofs.py legacy --dir "$DST" --check > "$T/k/rc.leg" 2>&1 ); rc=$?; LAST=$T/k/rc.leg
  chk "⑧ 실물 부모 legacy --check — rc 0 (증명 = 폴더에서 다시 낸 것)" test "$rc" = 0
  ( cd "$RT" && GB_RELAX_LEDGER_TEST_ONLY=1 GB_RELAX_LEDGER="$T/k/rp.ledger" python3 tools/wad/gb_rigid_separation.py prepare --rerun --from "$DST" --tag 02_open_relax --out "$OUTR1" > "$T/k/rp.out" 2> "$T/k/rp.err" ); rc=$?
  r1sum "$OUTR1" "$DST" "$T/outs/real.json" "$RT" > "$T/k/rp.sum" 2>&1; LAST=$T/k/rp.err
  chk "⑧ 실물 부모 prepare --rerun — rc 0 · 새 입력 = 카드 R1 꼴 · 좌표 = 실물 02 .out 마지막 다 쓰인 블록 ($RBLK/$RNBLK · 따로 읽음 · < 1e-9 Å · 원소 순서 같음) · 봉인 sha256sum -c" \
    eval '[ "$rc" = 0 ] && has "$T/k/rp.out" "(블록 $RBLK · 뒤에 안 쓴 블록 $((RNBLK - RBLK)))" && r1ok "$T/k/rp.sum" "$OUTR1" "$RBLK" "$RT" && grep -qx "ELS True" "$T/k/rp.sum"'
  chk "⑧ 실물 부모 → 새 입력 SHA256SUMS sha256 = 미리 낸 값 (035ad112…) · 저장소에 새 입력이 들어와 있으면 그 봉인과 바이트 같음" \
    eval '[ -f "$RT/$OUTR1/SHA256SUMS" ] && [ "$(sha "$RT/$OUTR1/SHA256SUMS")" = "$REAL_R1_SUMS" ] && { [ ! -e "$REPO/$OUTR1/SHA256SUMS" ] || cmp -s "$REPO/$OUTR1/SHA256SUMS" "$RT/$OUTR1/SHA256SUMS"; }'
  LAST=""
}

if [ "$MODE" = --mutate ]; then
  # M1 — 증명 모듈 가드 (# LG · RD · RS 표지가 붙은 if 의 조건 → False) × 모듈 selftest (임시 나무 · db 는 저장소 링크)
  M1=$T/m1; mkdir -p "$M1/muts" "$M1/tree/tools/wad" && ln -s "$REPO/db" "$M1/tree/db" && cp "$REPO/tools/wad/gb_rigid_separation.py" "$M1/tree/tools/wad/" || die "M1 나무 실패"
  N1=$(python3 - "$REPO/tools/wad/gb_relax_parent_proofs.py" "$M1/muts" <<'PY'
import ast, re, sys
src = open(sys.argv[1], "rb").read()
lines = src.split(b"\n")
tag = re.compile(rb"#\s*((?:LG|RD|RS)-\d+)")
off = [0]
for x in lines:
    off.append(off[-1] + len(x) + 1)
n = 0
for node in ast.walk(ast.parse(src)):
    if isinstance(node, ast.If):
        t = node.test
        m = tag.search(lines[t.end_lineno - 1])
        if m:   # 조건식 (UTF-8 바이트 위치) → False
            a, b = off[t.lineno - 1] + t.col_offset, off[t.end_lineno - 1] + t.end_col_offset
            open(f"{sys.argv[2]}/{m.group(1).decode()}_L{t.lineno:04d}.py", "wb").write(src[:a] + b"False" + src[b:])
            n += 1
print(n)
PY
) || die "M1 변이를 못 만든다"
  r1=0; t1=0; g1=""
  for m in "$M1"/muts/*.py; do
    [ -n "${E2E_M2_ONLY:-}" ] && break   # M2 만 골라 돌릴 때 (E2E_M2_ONLY) M1 은 건너뛴다
    t1=$((t1+1)); cp "$m" "$M1/tree/tools/wad/gb_relax_parent_proofs.py"
    if timeout 120 python3 "$M1/tree/tools/wad/gb_relax_parent_proofs.py" --selftest > "$M1/out.txt" 2>&1; then
      g1="$g1 $(basename "$m" .py)"; echo "  ✗ M1 초록 — $(basename "$m" .py) ($(tail -n 1 "$M1/out.txt"))"
    else r1=$((r1+1)); fi
  done
  [ -n "${E2E_M2_ONLY:-}" ] || [ "$t1" = "$N1" ] || g1="$g1 (만든 수 $N1 ≠ 돈 수 $t1)"
  echo "M1 증명 모듈 가드 변이 $r1/$t1 빨강${g1:+ · 초록:$g1}"
  # M2 — 판독 도구 고리 (2026-12-15) → 이 시험 판독 칸 (③'–⑧)
  M2W=(); M2O=(); M2N=()
  m2() { M2W+=("$1"); M2O+=("$2"); M2N+=("$3"); }
  m2 "구 러너 증명 길 끔" $'        if not os.path.lexists(os.path.join(dirpath, LEGACY_PROOF_FILE)):\n            return False, why0' $'        if True:\n            return False, why0'
  m2 "구 러너 증명 결과 무시" '        return (True, None) if ok_l else (False, f"{why0} · 구 러너 부모 증명 무효 ({why_l})")' '        return (True, None)'
  m2 "구 러너 폴더 손 사후 검사 거부 끔" $'    if _legacy_mode(dirpath):\n        return False, f"구 러너 회수 폴더의' $'    if False:\n        return False, f"구 러너 회수 폴더의'
  m2 "_legacy_mode 늘 거짓" '    return os.path.lexists(os.path.join(d, LEGACY_COLLECT_FILE)) or os.path.lexists(os.path.join(d, LEGACY_PROOF_FILE))' '    return False'
  m2 "_legacy_mode collect 표지 뺌" '    return os.path.lexists(os.path.join(d, LEGACY_COLLECT_FILE)) or os.path.lexists(os.path.join(d, LEGACY_PROOF_FILE))' '    return os.path.lexists(os.path.join(d, LEGACY_PROOF_FILE))'
  m2 "_legacy_mode 증명 표지 뺌" '    return os.path.lexists(os.path.join(d, LEGACY_COLLECT_FILE)) or os.path.lexists(os.path.join(d, LEGACY_PROOF_FILE))' '    return os.path.lexists(os.path.join(d, LEGACY_COLLECT_FILE))'
  m2 "가린 회수 증명 없으면 받음" $'    if not os.path.lexists(os.path.join(dirpath, REDACTION_PROOF_FILE)):\n        return False, None' $'    if not os.path.lexists(os.path.join(dirpath, REDACTION_PROOF_FILE)):\n        return True, None'
  m2 "출력이 증명 폴더 밖 검사 끔" '    if os.path.dirname(os.path.realpath(out_path)) != os.path.realpath(dirpath):' '    if False:'
  m2 "영수증 OUT 불일치 다 받음" '    return [] if ok_r else ["OUT_SHA256불일치"' '    return [] if True else ["OUT_SHA256불일치"'
  m2 "영수증 거부 덧말 뺌" '["OUT_SHA256불일치" + (f"(가린회수증명거부:{why_r})" if why_r else "")]' '["OUT_SHA256불일치"]'
  m2 "PP 출처 검사 끔" $'        why.append(f"PP출처≠pseudo_local({\',\'.join(bad)})")' '        pass'
  m2 "PP 머리 수 ≠ 읽은 수 검사 끔 (R7)" '    if n_head != len(paths):' '    if False:'
  m2 "PP 수 = 원소 수 검사 끔 (R7)" '        if len(want) > 1 or (want and len(paths) not in want) or not paths:' '        if False:'
  m2 "QE 출력 판정을 PP 머리로만 (R7)" '    if n_head or _QE_SUMMARY_RE.search(txt):' '    if n_head:'
  m2 "입력 ntyp 안 봄 (R7)" '                want.update(int(x) for x in _NTYP_IN_RE.findall(open(in_path, encoding="utf-8", errors="replace").read()))' '                pass'
  m2 "PP 머리 빈칸 너그러움 끔 — 읽기 (R7)" '_PP_SRC_RE = re.compile(r"PseudoPot\.[ \t]*#[ \t]*\d+' '_PP_SRC_RE = re.compile(r"PseudoPot\. #[ \t]*\d+'
  m2 "PP 머리 빈칸 너그러움 끔 — 머리 셈 (R7)" '_PP_HEAD_RE = re.compile(r"PseudoPot\.\s*#")' '_PP_HEAD_RE = re.compile(r"PseudoPot\. #")'
  m2 "상대 경로 검사 끔 (R7)" $'    if not (p.startswith("/") or p.startswith("~/")):\n        return "상대경로"' $'    if False:\n        return "상대경로"'
  m2 "점 · 빈 칸 경로 검사 끔 (R7)" '    if any(x in ("", ".", "..") for x in parts):' '    if False:'
  m2 "남의 잡 pseudo_local 검사 끔 (R7)" '    if len(parts) < 3 or parts[-3] not in names:' '    if False:'
  m2 "옮겨 온 단계 구 러너 길 끔" $'    if not _legacy_mode(cdir):\n        return None' $'    if True:\n        return None'
  m2 "옮겨 온 단계 — --legacy_proof 를 주면 손 영수증 거부 앞에서 None (R8 되돌림)" $'    if not _legacy_mode(cdir):\n        return None' $'    if legacy_proof or not _legacy_mode(cdir):\n        return None'
  m2 "구 러너 부모 손 영수증 거부 끔 (12-17 GM: 합친 줄에서 이 단계 기록만 빼고 봄)" '    if _runner_records(cdir):   # 2026-12-17 리뷰 GM P2-e — 다른 단계의 영수증 · 사후 검사도' '    if [x for x in _runner_records(cdir) if not x.startswith(ct + ".")]:'
  m2 "구 러너 부모 증명 없으면 오늘 길 — 끔" $'    if legacy_proof or not os.path.lexists(os.path.join(cdir, LEGACY_PROOF_FILE)):\n        return None' $'    if False:\n        return None'
  m2 "구 러너 회수 폴더 자체의 손 영수증 거부 끔 (R8)" '    if hand:   # 2026-12-16 리뷰 GL R8' '    if False:   # 2026-12-16 리뷰 GL R8'
  m2 "옮겨 온 단계 증명 결과 무시" '    return ("legacy_parent_proof", []) if ok_c else' '    return ("legacy_parent_proof", []) if True else'
  m2 "옮겨 온 단계 구 러너 거부를 bad 에 안 넣음" $'            bad.extend(lg[1])\n            continue' $'            continue'
  m2 "영수증 (여기) OUT 을 옛 꼴로" '            reasons.extend(_out_reasons(dirpath, t + ".receipt", op, rcp.get("OUT_SHA256")))' '            reasons.append("OUT_SHA256불일치")'
  m2 "영수증 (여기) PP 출처 끔" '        reasons.extend(_pp_source_reasons(op, dirpath, ip))' '        pass'
  m2 "영수증 (옮겨 옴) OUT 을 옛 꼴로" '            reasons.extend(_out_reasons(cdir, ct + ".receipt", cout, rcp.get("OUT_SHA256")))' '            reasons.append("OUT_SHA256불일치")'
  m2 "영수증 (옮겨 옴) PP 출처 끔" '        reasons.extend(_pp_source_reasons(cout, cdir, cin))' '        pass'
  m2 "사후 검사 OUT 을 옛 꼴로" '        ok_r, why_r = _redaction_ok(dirpath, f"{tag}.postcheck", out_path, kv["OUT_SHA256"])' '        ok_r, why_r = False, None'
  m2 "사후 검사 거부 덧말 뺌" '            return False, f"{tag}.postcheck OUT_SHA256 불일치" + (f" (가린 회수 증명 거부: {why_r})" if why_r else "")' '            return False, f"{tag}.postcheck OUT_SHA256 불일치"'
  m2 "사후 검사 PP 출처 끔" $'    if why_ps:\n        head = ' $'    if False:\n        head = '
  m2 "GM P2-e 구 러너 부모 — 다른 단계 실행기 기록이 있어도 손 증명 길로" '    if _runner_records(cdir):   # 2026-12-17 리뷰 GM P2-e — 다른 단계의 영수증 · 사후 검사도' '    if False:'
  m2 "GM P2-e 부모 — 실행기 기록이 있어도 손 증명 (--legacy_proof) 받음" '            if legacy_proof and os.path.exists(legacy_proof) and _runner_records(cdir):   # 2026-12-17 리뷰 GM P2-e — 부모에 어느 단계든 영수증 · 사후 검사' '            if False:'
  m2 "GM P2-g 시험 스위치 없이도 GB_RELAX_LEDGER 받음" '        if os.environ.get(LEDGER_TEST_SWITCH) != "1":' '        if False:'
  m2 "증명 모듈 못 읽으면 받음" '        return False, f"gb_relax_parent_proofs.py 를 못 읽는다 ({e})"' '        return True, None'
  ORIG=$T/gt.orig; cp "$GT" "$ORIG"
  b0=$bad; run_checks > "$T/m2_base.log" 2>&1
  [ "$bad" = "$b0" ] || { cat "$T/m2_base.log"; die "M2 기준 (변이 없음) 판독 칸이 빨갛다 — 변이를 셀 수 없다"; }
  r2=0; t2=0; g2=""
  for i in "${!M2O[@]}"; do
    [ -z "${E2E_M2_ONLY:-}" ] || [[ "${M2W[$i]}" =~ $E2E_M2_ONLY ]] || continue   # 이름 정규식으로 골라 돌리기 (12-17 · 바뀐 고리만 — 전수는 비우고)
    t2=$((t2+1)); MF=$T/m2_$i.py
    if ! python3 - "$ORIG" "$MF" "${M2O[$i]}" "${M2N[$i]}" <<'PY'
import sys
s = open(sys.argv[1], encoding="utf-8").read()
if s.count(sys.argv[3]) != 1:
    sys.exit(1)
open(sys.argv[2], "w", encoding="utf-8").write(s.replace(sys.argv[3], sys.argv[4]))
PY
    then g2="$g2 [${M2W[$i]} — 바꿀 글이 한 번 있지 않다]"; echo "  ✗ M2 ${M2W[$i]} — 바꿀 글이 도구에 정확히 한 번 있지 않다 (시험이 낡았다)"; continue; fi
    b0=$bad; ok0=$ok; run_checks "$MF" > "$T/m2_$i.log" 2>&1
    if [ "$bad" -gt "$b0" ]; then r2=$((r2+1)); else g2="$g2 [${M2W[$i]}]"; echo "  ✗ M2 초록 — ${M2W[$i]}"; fi
    bad=$b0; ok=$ok0
  done
  git -C "$C" reset -q --hard "$FIX"; cd "$T" || true
  echo "M2 판독 도구 고리 변이 $r2/$t2 빨강${g2:+ · 초록:$g2}"
  [ "$r1" = "$t1" ] && [ -z "$g1" ] && [ "$r2" = "$t2" ]; exit $?
fi

run_checks "${E2E_GT:-}"
cd "$T" || true
echo "── 실물 꼴 (옛 실행기 폴더 · 증명 없음) prepare --rerun 결과 (rc $PRC):"; sed 's/^/   /' "$T/prep.err"
echo "── 실물 꼴 legacy --dir (PSEUDO_NOW=bad):"; sed 's/^/   /' "$T/k/l0.leg"
echo "── 사슬 B 가린 회수 증명 없음 prepare --rerun:"; sed 's/^/   /' "$T/k/b1.err"
echo "gbrlx010 끝-끝 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
