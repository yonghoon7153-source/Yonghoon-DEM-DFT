#!/usr/bin/env python3
"""Build the two run blocks of the Suyoung 3D Wave 1E extended stage 0 (lab PC · ibb cpu-60).

    python3 scripts/make_suyoung_3d_wave1e_stage0_blocks.py            # write both blocks
    python3 scripts/make_suyoung_3d_wave1e_stage0_blocks.py --check    # exit 1 if a committed block is stale

  docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_labpc_block.sh   lab PC (WSL) · npz 1-4 · run as a file
  docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_ibb_block.txt    ibb login shell paste block · npz 5-8

Both blocks pin the analyser and the producer by sha256 (content pin: the repo commit number changes when the
commit is brought into another branch, the file bytes do not).  The ibb block = house md5-gated paste block:
set +H -> mkdir -> printf the job script's shebang (octal, no literal bang) -> heredoc the job script ->
base64 heredoc of the analyser -> one md5 gate line that runs `check` only when both files are byte-identical
to these sources.  The block never submits; submission = the separate `start` line.

Lint (fail-closed, nothing written on failure): no bang character after the shebang, no tab, no CR, final
newline, no line containing a heredoc delimiter inside a heredoc body, `bash -n` passes.

test_overrides (tests only, never written to the committed files): registry_json (synthetic registry),
exp_python_prefix / exp_numpy (the container's versions instead of the ibb venv's).
"""
from __future__ import annotations

import argparse
import base64
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "docs" / "reviews" / "suyoung_3d_wave1e_m3_8c_qual_20261208"
LABPC_PATH = D / "stage0_labpc_block.sh"
IBB_PATH = D / "stage0_ibb_block.txt"
TOOL_PATH = ROOT / "scripts" / "suyoung_3d_wave1e_stage0.py"
PRODUCERS = ("suyoung_3d_am_benchmark.py", "suyoung_3d_stage4_dev.py")
RUN_DIR = "~/suyoung3d_w1e_20261208/stage0"
JOB_NAME = "w1e_stage0_ibb.sh"
DELIMS = ("W1E_S0_JOB_EOF", "W1E_S0_TOOL_EOF")
SHA_DELIM = "W1E_S0_SHA_EOF"
BANG = chr(33)
SHEBANG = "#" + BANG + "/bin/bash"
IBB_DEFAULTS = dict(exp_python_prefix="3.10.", exp_numpy="1.26.4", registry_json=None)
REG = "docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_registration_20261208.md"


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _extra(test_overrides) -> str:
    rj = (test_overrides or {}).get("registry_json")
    return "" if not rj else f'"--registry-json {rj}"'


LABPC_TEMPLATE = """{shebang}
# stage0_labpc_block.sh — 수영 3D Wave 1E 단계 0 · 연구실 PC (WSL · CPU · GPU 0) · npz ①–④ · 개발 자료 · 판정 아님
#   등록    {reg} (결과 0 건)
#   쓰는 법 (리포 맨 위 폴더에서):
#     bash docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_labpc_block.sh <npz 폴더> [<출력 폴더>]
#   npz 폴더  = ①–④ npz 가 있는 폴더 (깊이 6 까지 이름 + sha256 으로 찾는다 · 다른 파일은 열지 않는다)
#   출력 폴더 = 기본 ~/w1e_stage0_labpc (끊기면 같은 명령으로 다시 — 끝난 차례는 sha256 결속을 확인하고 건너뛴다)
#   핀      = 아래 sha256 (도구 · 생산자 둘) — 다르면 아무것도 돌리지 않는다
#   화면    = 완료 줄 · 끝 줄 (rc · 파일 이름 · sha256) 만 — 값은 찍지 않는다
#   돌려줄 것 = 출력 폴더의 stage0_labpc_receipt.json 하나
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../../.." && pwd)
NPZ_DIR=${{1:-}}
OUT_DIR=${{2:-$HOME/w1e_stage0_labpc}}
PY=${{STAGE0_PYTHON:-python3}}
EXTRA={extra}
stop(){{ echo "STAGE0 STOP rc=2 code=$1"; exit 2; }}
if [ -n "$NPZ_DIR" ] && [ -d "$NPZ_DIR" ]; then :; else stop bad_args; fi
cd "$REPO" || stop no_repo
want(){{ [ "$(sha256sum < "$1" 2> /dev/null | cut -c1-64)" = "$2" ]; }}
want scripts/suyoung_3d_wave1e_stage0.py {tool_sha} || stop tool_sha256_mismatch
want scripts/suyoung_3d_am_benchmark.py {am_sha} || stop producer_sha256_mismatch
want scripts/suyoung_3d_stage4_dev.py {s4_sha} || stop producer_sha256_mismatch
command -v "$PY" > /dev/null 2>&1 || stop no_python
"$PY" -c 'import numpy' > /dev/null 2>&1 || stop no_numpy
# shellcheck disable=SC2086
exec "$PY" -B scripts/suyoung_3d_wave1e_stage0.py RUN --site labpc --npz-search "$NPZ_DIR" --out-dir "$OUT_DIR" $EXTRA
"""

IBB_JOB_TEMPLATE = """{shebang}
#SBATCH --job-name=w1e_stage0
#SBATCH --partition=cpu
#SBATCH --qos=cpu-60
#SBATCH -N 1
#SBATCH -n 1
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=03:00:00
#SBATCH --output=logs/%x_%j.out
# w1e_stage0_ibb.sh — 수영 3D Wave 1E 단계 0 · ibb (partition cpu · qos cpu-60 · CPU 2 · GPU 0) · npz ⑤–⑧ · 개발 자료 · 판정 아님
#   등록    {reg} (결과 0 건)
#   check   bash ~/suyoung3d_w1e_20261208/stage0/w1e_stage0_ibb.sh check    점검만 (제출 안 함)
#   start   bash ~/suyoung3d_w1e_20261208/stage0/w1e_stage0_ibb.sh start    점검을 다시 하고 다 통과할 때만 sbatch 한 번
#   status  bash ~/suyoung3d_w1e_20261208/stage0/w1e_stage0_ibb.sh status   잡 상태 · 영수증 sha256 · 가져올 줄
#   쓰는 곳 = ~/suyoung3d_w1e_20261208/stage0/ 아래뿐 (Wave 1E 출력 폴더 · npz 는 읽기만)
#   화면    = 완료 줄과 영수증 sha256 만 (값은 찍지 않는다) · 돌려줄 것 = stage0/out/stage0_ibb_receipt.json 하나
set -u
RUN=$HOME/suyoung3d_w1e_20261208/stage0
W1E=$HOME/suyoung3d_w1e_20261208
NPZ_DIR=$W1E/out_wave1e_d84db0237_ibb
OUT=$RUN/out
TOOL=$RUN/code/scripts/suyoung_3d_wave1e_stage0.py
PY=$HOME/gpu-venv/bin/python
JOBNAME=w1e_stage0
QOS=cpu-60
NEED_CPU=2
QOS_CPU_MAX=60
EXP_PY={exp_py}
EXP_NUMPY={exp_numpy}
EXTRA={extra}
BAD=0
ok(){{ echo "  ✅ $*"; }}
bad(){{ echo "  ⛔ $*"; BAD=$((BAD + 1)); }}

code_sha(){{
  cat <<'{sha_delim}'
{tool_sha}  code/scripts/suyoung_3d_wave1e_stage0.py
{am_sha}  code/scripts/suyoung_3d_am_benchmark.py
{s4_sha}  code/scripts/suyoung_3d_stage4_dev.py
{sha_delim}
}}

chk_code(){{
  mkdir -p "$RUN/code/scripts" "$RUN/logs" || {{ bad "stage0 폴더를 못 만듦"; return; }}
  for f in suyoung_3d_am_benchmark.py suyoung_3d_stage4_dev.py; do
    if [ -s "$RUN/code/scripts/$f" ]; then :; elif [ -s "$W1E/code/scripts/$f" ]; then cp "$W1E/code/scripts/$f" "$RUN/code/scripts/$f"; fi
  done
  if (cd "$RUN" && code_sha | sha256sum -c --quiet - > /dev/null 2>&1); then
    ok "코드 sha256 3/3 (도구 · 생산자 둘 = Wave 1E 생산자와 같은 내용)"
  else
    bad "코드 sha256 다름 — 바꾸지 말고 1저자에게"
  fi
}}

chk_venv(){{
  local V T PYV NPV
  if [ -x "$PY" ]; then :; else bad "~/gpu-venv/bin/python 없음"; return; fi
  V=$("$PY" -c 'import sys, numpy; print("W1E_S0_VERSION_PROBE %d.%d.%d %s" % (sys.version_info[0], sys.version_info[1], sys.version_info[2], numpy.__version__))' 2> /dev/null | grep '^W1E_S0_VERSION_PROBE ' | tail -1)
  read -r T PYV NPV <<< "$V"
  case "${{PYV:-}}" in "$EXP_PY"*) ;; *) bad "gpu-venv python 판 다름 (${{PYV:-없음}} · 기대 ${{EXP_PY}}x)"; return;; esac
  if [ "${{NPV:-}}" = "$EXP_NUMPY" ]; then
    ok "gpu-venv python $PYV · numpy $NPV (Wave 1E 와 같은 판)"
  else
    bad "gpu-venv numpy 판 다름 (${{NPV:-없음}} · 기대 $EXP_NUMPY)"
  fi
}}

chk_queue(){{  # 같은 이름 잡 · qos cpu-60 의 CPU — squeue 실패 = 빈 큐가 아니다
  local Q rc UC
  Q=$(squeue -h -u "$USER" -o '%i|%j|%T|%q|%C' 2> /dev/null)
  rc=$?
  if [ "$rc" = 0 ]; then :; else bad "squeue 실패 (rc $rc) — 큐를 빈 것으로 읽지 않음"; return; fi
  if printf '%s\\n' "$Q" | awk -F'|' -v n="$JOBNAME" '$2 == n {{f = 1}} END {{exit f ? 0 : 1}}'; then
    bad "같은 이름 잡 ($JOBNAME) 이 큐에 있음"
  else
    ok "같은 이름 잡 ($JOBNAME) 없음"
  fi
  UC=$(printf '%s\\n' "$Q" | awk -F'|' -v q="$QOS" 'NF >= 5 && $4 == q {{C += $5}} END {{print C + 0}}')
  if [ $((UC + NEED_CPU)) -le "$QOS_CPU_MAX" ]; then
    ok "계정 CPU (qos $QOS): 큐에 $UC + 이 잡 $NEED_CPU ≤ $QOS_CPU_MAX"
  else
    bad "계정 CPU 자리 없음 (qos $QOS): 큐에 $UC + 이 잡 $NEED_CPU > $QOS_CPU_MAX"
  fi
}}

chk_out(){{
  if [ -s "$OUT/stage0_ibb_receipt.json" ] && grep -q '"status": "DONE"' "$OUT/stage0_ibb_receipt.json"; then
    bad "끝난 영수증이 이미 있음 (stage0/out 은 그대로 둔다 · 다시 돌릴지 = 1저자)"
  else
    ok "stage0/out = 비었거나 끝나지 않은 차례 (끝난 차례는 sha256 결속을 확인하고 건너뛴다)"
  fi
}}

chk_inputs(){{  # 도구가 npz ⑤–⑧ 을 이름 + sha256 + 메타로 대조 (값 계산 없음 · 쓰기 없음)
  if [ -x "$PY" ] && [ -s "$TOOL" ]; then :; else bad "도구 또는 python 없음 — 입력 대조를 못 함"; return; fi
  # shellcheck disable=SC2086
  if "$PY" -B "$TOOL" RUN --site ibb --npz-search "$NPZ_DIR" --out-dir "$OUT" --check-only $EXTRA; then
    ok "npz ⑤–⑧ 이름 · sha256 · 메타 = 등록"
  else
    bad "npz 대조 실패 (위 STAGE0 STOP 줄)"
  fi
}}

do_check(){{
  echo "수영 3D Wave 1E 단계 0 · ibb 점검 (제출 안 함)"
  BAD=0
  chk_code
  chk_venv
  chk_queue
  chk_out
  chk_inputs
  if [ "$BAD" = 0 ]; then
    echo "✅ 점검 통과 — 제출 = bash ~/suyoung3d_w1e_20261208/stage0/w1e_stage0_ibb.sh start"
    return 0
  fi
  echo "⛔ 점검 실패 $BAD 개 — 제출 안 함"
  return 1
}}

do_start(){{
  local J
  do_check || {{ echo "⛔ 제출 안 함"; exit 1; }}
  J=$(cd "$RUN" && sbatch --parsable "{job_name}" job)
  if [ -n "$J" ]; then
    echo "$J" > "$RUN/jobid.txt"
    echo "✅ 제출됨 · 잡 번호 $J · 상태 = bash ~/suyoung3d_w1e_20261208/stage0/w1e_stage0_ibb.sh status"
  else
    echo "⛔ sbatch 가 잡 번호를 주지 않음"
    exit 1
  fi
}}

do_job(){{
  local rc
  if [ -n "${{SLURM_JOB_ID:-}}" ]; then :; else echo "⛔ job 은 Slurm 안에서만 (start 로 제출)"; exit 2; fi
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
  mkdir -p "$OUT"
  # shellcheck disable=SC2086
  "$PY" -B "$TOOL" RUN --site ibb --npz-search "$NPZ_DIR" --out-dir "$OUT" $EXTRA
  rc=$?
  echo "$SLURM_JOB_ID rc=$rc" > "$OUT/JOB_FINISHED"
  echo "=== W1E_STAGE0_RC=$rc ==="
  exit "$rc"
}}

do_status(){{
  local J
  if [ -s "$RUN/jobid.txt" ]; then
    J=$(cat "$RUN/jobid.txt")
    sacct -j "$J" -X -n -P -o JobID,State,ExitCode,Elapsed 2> /dev/null | head -3
  else
    echo "잡 번호 없음 (start 전)"
  fi
  if [ -s "$OUT/stage0_ibb_receipt.json" ]; then
    echo "영수증 stage0_ibb_receipt.json sha256 $(sha256sum < "$OUT/stage0_ibb_receipt.json" | cut -c1-64)"
    echo "연구실 PC (WSL) 에서 — <PORT> · <USER> · <IBB_HOST> · <DL> 는 1저자가 채운다 (리포 · 쪽지에 쓰지 않는다):"
    echo "  scp -P <PORT> <USER>@<IBB_HOST>:suyoung3d_w1e_20261208/stage0/out/stage0_ibb_receipt.json <DL>/"
  fi
}}

case "${{1:-}}" in
  check) do_check;;
  start) do_start;;
  status) do_status;;
  job) do_job;;
  *) echo "사용법: bash ~/suyoung3d_w1e_20261208/stage0/w1e_stage0_ibb.sh check | start | status"; exit 2;;
esac
"""


def _shas():
    return dict(tool_sha=_sha(TOOL_PATH), am_sha=_sha(ROOT / "scripts" / PRODUCERS[0]), s4_sha=_sha(ROOT / "scripts" / PRODUCERS[1]))


def build_labpc_block(test_overrides=None) -> str:
    return LABPC_TEMPLATE.format(shebang=SHEBANG, reg=REG, extra=_extra(test_overrides), **_shas())


def build_ibb_job(test_overrides=None) -> str:
    o = dict(IBB_DEFAULTS)
    o.update(test_overrides or {})
    return IBB_JOB_TEMPLATE.format(shebang=SHEBANG, reg=REG, extra=_extra(test_overrides), exp_py=o["exp_python_prefix"],
                                   exp_numpy=o["exp_numpy"], sha_delim=SHA_DELIM, job_name=JOB_NAME, **_shas())


def build_ibb_block(test_overrides=None) -> str:
    job = build_ibb_job(test_overrides)
    tool = TOOL_PATH.read_bytes()
    md5_job = hashlib.md5(job.encode("utf-8")).hexdigest()
    md5_tool = hashlib.md5(tool).hexdigest()
    b64 = base64.encodebytes(tool).decode("ascii")
    head = [
        "set +H",
        "# 수영 3D Wave 1E 단계 0 · ibb 붙여넣기 블록 — 파일 둘 (잡 · 도구) 을 쓰고 md5 가 맞을 때만 점검 (제출 안 함 · 제출 = start 줄 따로)",
        f"mkdir -p {RUN_DIR}/code/scripts {RUN_DIR}/logs",
        f"printf '#\\041/bin/bash\\n' > {RUN_DIR}/{JOB_NAME}",
        f"cat >> {RUN_DIR}/{JOB_NAME} <<'{DELIMS[0]}'",
    ]
    gate = (
        f'if [ "$(md5sum < {RUN_DIR}/{JOB_NAME} | cut -c1-32)" = {md5_job} ] && '
        f'[ "$(md5sum < {RUN_DIR}/code/scripts/suyoung_3d_wave1e_stage0.py | cut -c1-32)" = {md5_tool} ]; '
        f"then bash {RUN_DIR}/{JOB_NAME} check; "
        'else echo "⛔ 붙여넣기가 깨짐 (md5 다름) — 아무것도 안 함"; fi'
    )
    return ("\n".join(head) + "\n" + job.split("\n", 1)[1] + DELIMS[0] + "\n"
            + f"base64 -d > {RUN_DIR}/code/scripts/suyoung_3d_wave1e_stage0.py <<'{DELIMS[1]}'\n" + b64 + DELIMS[1] + "\n"
            + gate + "\n")


def _section(block: str, delim: str) -> str:
    lines = block.split("\n")
    start = next(i for i, ln in enumerate(lines) if ln.endswith(f"<<'{delim}'"))
    end = next(i for i in range(start + 1, len(lines)) if lines[i] == delim)
    return "\n".join(lines[start + 1:end]) + "\n"


def extract_job_script(block: str) -> str:
    """The job file the block writes: the printf'd shebang line + the first heredoc body."""
    return SHEBANG + "\n" + _section(block, DELIMS[0])


def extract_tool_bytes(block: str) -> bytes:
    return base64.decodebytes(_section(block, DELIMS[1]).encode("ascii"))


def block_without_payload(block: str) -> str:
    payload = _section(block, DELIMS[1])
    return block.replace(payload, "", 1)


def lint(name: str, text: str, *, shebang: bool, delims=()) -> list[str]:
    errs = []
    body = text
    if shebang:
        first, _, body = text.partition("\n")
        if first != SHEBANG:
            errs.append(f"{name}: first line must be the bash shebang")
    if BANG in body:
        errs.append(f"{name}: {body.count(BANG)} bang character(s)")
    if "\t" in text:
        errs.append(f"{name}: tab character")
    if "\r" in text:
        errs.append(f"{name}: CR")
    if not text.endswith("\n"):
        errs.append(f"{name}: no final newline")
    for dl in delims:
        if any(dl in ln for ln in text.splitlines()):
            errs.append(f"{name}: contains heredoc delimiter {dl}")
    bash = shutil.which("bash")
    if bash:
        with tempfile.NamedTemporaryFile("w", suffix=".sh", delete=False, encoding="utf-8") as tf:
            tf.write(text)
            tmp = tf.name
        try:
            r = subprocess.run([bash, "-n", tmp], capture_output=True, text=True)
            if r.returncode:
                errs.append(f"{name}: bash -n failed: {r.stderr.strip()}")
        finally:
            Path(tmp).unlink(missing_ok=True)
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Wave 1E stage-0 run blocks (lab PC · ibb cpu-60)")
    ap.add_argument("--check", action="store_true", help="exit 1 if a committed block differs from the sources")
    args = ap.parse_args(argv)
    labpc = build_labpc_block()
    job = build_ibb_job()
    block = build_ibb_block()
    errs = (lint("stage0_labpc_block.sh", labpc, shebang=True)
            + lint(JOB_NAME, job, shebang=True, delims=DELIMS)
            + lint("stage0_ibb_block.txt", block, shebang=False))
    if extract_tool_bytes(block) != TOOL_PATH.read_bytes():
        errs.append("ibb block: tool payload does not decode to the analyser")
    if errs:
        for e in errs:
            print("LINT", e)
        return 1
    if args.check:
        stale = [p.name for p, t in ((LABPC_PATH, labpc), (IBB_PATH, block))
                 if not p.exists() or p.read_text(encoding="utf-8") != t]
        if stale:
            print("STALE", " ".join(stale))
            return 1
        print("OK blocks in sync")
        return 0
    LABPC_PATH.write_text(labpc, encoding="utf-8")
    IBB_PATH.write_text(block, encoding="utf-8")
    print("WROTE", LABPC_PATH.name, IBB_PATH.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
