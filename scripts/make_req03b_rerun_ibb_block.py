#!/usr/bin/env python3
"""Build the ibb cpu-60 paste block of the REQ03B rerun (W_ad request 3 track B · stage 1 = record-only rerun).

    python3 scripts/make_req03b_rerun_ibb_block.py            # write the block
    python3 scripts/make_req03b_rerun_ibb_block.py --check    # exit 1 if the committed block is stale or fails lint

  docs/reviews/req03b_rerun_20261209/ibb_block.txt   ibb login shell paste block

Registration: docs/reviews/req03b_rerun_registration_20261209.md (draft · result 0 · start only after the first
author's GO).  House style (same as scripts/make_suyoung_3d_wave1e_stage0_blocks.py): first line `set +H` · no bang
character anywhere · printf'd shebang (octal) · heredoc job script · base64 heredocs of the runner, the mapping
module and the pinned dt JSON · one md5 gate line that runs `check` only when all four files are byte-identical to
these sources.  The block never submits; submission = the separate `start` line.  No address, port, account, node
name or absolute home path: the job lives under $HOME/req03b_rerun_20261209 and the first author places the LAMMPS
binary (bin/lmp_serial) and the agy ZIP (in/AGY_REQ03B-TRACES-1208.zip) there.

Lint (fail-closed, nothing written on failure): no bang character in the block or after the job shebang, no tab,
no CR, final newline, no line containing a heredoc delimiter inside a heredoc body, `bash -n` passes, payloads decode
to the sources, no IPv4 / e-mail / URL / absolute home path.

test_overrides (tests only, never written to the committed block): lmp_sha · zip_sha · dt_path · exp_python_prefix ·
exp_numpy · extra (runner args, e.g. "--smoke-test") · need_cpu · min_free_gb.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOCK_PATH = ROOT / "docs" / "reviews" / "req03b_rerun_20261209" / "ibb_block.txt"
RUNNER = ROOT / "scripts" / "req03_trackb_pellet_runner.py"
MAPPING = ROOT / "scripts" / "req03_trackb_bpm_mapping.py"
DT_PIN = ROOT / "docs" / "data" / "req03_trackb_pellet_20261207" / "dt_energy_precheck.json"
REG = "docs/reviews/req03b_rerun_registration_20261209.md"
RUN_DIR = "~/req03b_rerun_20261209"
JOB_NAME = "rr_job.sh"
DELIMS = ("RR_JOB_EOF", "RR_RUNNER_EOF", "RR_MAP_EOF", "RR_DT_EOF")
SHA_DELIM = "RR_SHA_EOF"
BANG = chr(33)
SHEBANG = "#" + BANG + "/bin/bash"
# registered pins (registration §1) — the LAMMPS binary of the 12-07 runs and the agy raw-output ZIP
LMP_SHA = "228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67"
ZIP_SHA = "0d66f1cc509561d263e165d12f8be0ebbbb78b8a6aa7c0d263d9f218c9a065d7"
DEFAULTS = dict(lmp_sha=LMP_SHA, zip_sha=ZIP_SHA, dt_path=None, exp_python_prefix="3.10.", exp_numpy="1.26.4",
                extra="", need_cpu=16, min_free_gb=60)

JOB_TEMPLATE = """{shebang}
#SBATCH --job-name=rr_req03b
#SBATCH --partition=cpu
#SBATCH --qos=cpu-60
#SBATCH -N 1
#SBATCH -n 1
#SBATCH --cpus-per-task={need_cpu}
#SBATCH --mem=48G
#SBATCH --time=1-00:00:00
#SBATCH --output=logs/%x_%j.out
# rr_job.sh — W_ad 요청3 트랙 B 재실행 1 단계 (기록만 바꿈 · 동역학 = d94c55861) · ibb (partition cpu · qos cpu-60 · CPU {need_cpu} · GPU 0) · 개발 자료 · 판정 아님
#   등록    {reg} (결과 0 건 · start = 1저자 GO 뒤에만)
#   check   bash ~/req03b_rerun_20261209/rr_job.sh check    점검만 (제출 안 함)
#   start   bash ~/req03b_rerun_20261209/rr_job.sh start    점검을 다시 하고 다 통과할 때만 sbatch 한 번
#   status  bash ~/req03b_rerun_20261209/rr_job.sh status   잡 상태 · 끝 표지 · 완료 수 · 가져올 줄
#   bundle  bash ~/req03b_rerun_20261209/rr_job.sh bundle   돌려받을 작은 묶음 (원 덤프 제외) · sha256
#   1저자가 놓을 것 = bin/lmp_serial · in/AGY_REQ03B-TRACES-1208.zip (sha256 은 아래 고정 · 다르면 아무것도 안 돈다)
#   화면 = 완료 줄 · 수 · sha256 만 (측정값은 찍지 않는다)
set -u
RUN=$HOME/req03b_rerun_20261209
OUT=$RUN/out
RUNNER=$RUN/code/scripts/req03_trackb_pellet_runner.py
LMP=$RUN/bin/lmp_serial
ZIP=$RUN/in/AGY_REQ03B-TRACES-1208.zip
DTPIN=$RUN/in/dt_energy_precheck_20261207.json
PY=$HOME/gpu-venv/bin/python
JOBNAME=rr_req03b
QOS=cpu-60
NEED_CPU={need_cpu}
QOS_CPU_MAX=60
MIN_FREE_GB={min_free_gb}
LMP_SHA={lmp_sha}
ZIP_SHA={zip_sha}
DT_SHA={dt_sha}
EXP_PY={exp_py}
EXP_NUMPY={exp_numpy}
EXTRA="{extra}"
ARGS=(--lmp "$LMP" --out-dir "$OUT" --lmp-sha256 "$LMP_SHA" --geom-zip "$ZIP" --geom-zip-sha256 "$ZIP_SHA" --dt-pin "$DTPIN" --dt-pin-sha256 "$DT_SHA" --min-free-gb "$MIN_FREE_GB")
BAD=0
ok(){{ echo "  ✅ $*"; }}
bad(){{ echo "  ⛔ $*"; BAD=$((BAD + 1)); }}

code_sha(){{
  cat <<'{sha_delim}'
{runner_sha}  code/scripts/req03_trackb_pellet_runner.py
{map_sha}  code/scripts/req03_trackb_bpm_mapping.py
{dt_sha}  in/dt_energy_precheck_20261207.json
{sha_delim}
}}

chk_code(){{
  mkdir -p "$RUN/code/scripts" "$RUN/in" "$RUN/bin" "$RUN/logs" || {{ bad "폴더를 못 만듦"; return; }}
  if (cd "$RUN" && code_sha | sha256sum -c --quiet - > /dev/null 2>&1); then
    ok "코드 · dt 핀 sha256 3/3 (러너 · 매핑 · 12-07 dt 점검)"
  else
    bad "코드 · dt 핀 sha256 다름 — 바꾸지 말고 1저자에게"
  fi
}}

chk_venv(){{
  local V T PYV NPV
  if [ -x "$PY" ]; then :; else bad "~/gpu-venv/bin/python 없음"; return; fi
  V=$("$PY" -c 'import sys, numpy; print("RR_VERSION_PROBE %d.%d.%d %s" % (sys.version_info[0], sys.version_info[1], sys.version_info[2], numpy.__version__))' 2> /dev/null | grep '^RR_VERSION_PROBE ' | tail -1)
  read -r T PYV NPV <<< "$V"
  case "${{PYV:-}}" in "$EXP_PY"*) ;; *) bad "python 판 다름 (${{PYV:-없음}} · 기대 ${{EXP_PY}}x)"; return;; esac
  if [ "${{NPV:-}}" = "$EXP_NUMPY" ]; then
    ok "python $PYV · numpy $NPV"
  else
    bad "numpy 판 다름 (${{NPV:-없음}} · 기대 $EXP_NUMPY)"
  fi
}}

chk_queue(){{  # 파티션 sinfo · 같은 이름 잡 · qos cpu-60 의 CPU — 실패 = 빈 큐가 아니다
  local SI Q rc UC
  SI=$(sinfo -p cpu -h -o '%P|%a|%l|%D|%t|%C' 2> /dev/null)
  rc=$?
  if [ "$rc" = 0 ] && [ -n "$SI" ]; then
    ok "sinfo (cpu): $(printf '%s\\n' "$SI" | head -1)"
  else
    bad "sinfo 실패 (rc $rc) — 파티션 상태를 빈 것으로 읽지 않음"
  fi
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
  if [ -s "$OUT/registered/RERUN_DONE.json" ]; then
    bad "끝 표지 (RERUN_DONE.json) 가 이미 있음 — out 은 그대로 둔다 · 다시 돌릴지 = 1저자"
  else
    ok "out = 비었거나 끝나지 않음 (끝난 런은 원 출력 sha256 까지 있을 때만 건너뛴다)"
  fi
}}

chk_inputs(){{  # 러너 preflight: 바이너리 · ZIP · dt 핀 sha256 · BPM 패키지 · 디스크 (쓰기 없음 · 런 없음)
  local PF rc
  if [ -x "$PY" ] && [ -s "$RUNNER" ]; then :; else bad "러너 또는 python 없음 — 입력 대조를 못 함"; return; fi
  if [ -x "$LMP" ]; then :; else bad "bin/lmp_serial 없음 (또는 실행 권한 없음) — 1저자가 놓는다"; fi
  if [ -s "$ZIP" ]; then :; else bad "in/AGY_REQ03B-TRACES-1208.zip 없음 — 1저자가 놓는다"; fi
  PF=$("$PY" -B "$RUNNER" "${{ARGS[@]}}" --preflight 2>&1)
  rc=$?
  printf '%s\n' "$PF" | grep '^PREFLIGHT' | sed 's/^/    /'
  if [ "$rc" = 0 ]; then
    ok "preflight = 바이너리 · ZIP · dt 핀 · BPM · 디스크 ≥ $MIN_FREE_GB GB"
  else
    bad "preflight 실패 (rc $rc · 위 PREFLIGHT STOP 줄)"
  fi
}}

do_check(){{
  echo "W_ad 요청3 트랙 B 재실행 · ibb 점검 (제출 안 함)"
  BAD=0
  chk_code
  chk_venv
  chk_queue
  chk_out
  chk_inputs
  if [ "$BAD" = 0 ]; then
    echo "✅ 점검 통과 — 제출 (1저자 GO 뒤) = bash ~/req03b_rerun_20261209/rr_job.sh start"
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
    echo "✅ 제출됨 · 잡 번호 $J · 상태 = bash ~/req03b_rerun_20261209/rr_job.sh status"
    echo "감시 (30초 간격) = watch -n 30 'squeue -u \"\\$USER\"; bash ~/req03b_rerun_20261209/rr_job.sh status'"
  else
    echo "⛔ sbatch 가 잡 번호를 주지 않음"
    exit 1
  fi
}}

do_job(){{
  local rc
  if [ -n "${{SLURM_JOB_ID:-}}" ]; then :; else echo "⛔ job 은 Slurm 안에서만 (start 로 제출)"; exit 2; fi
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
  mkdir -p "$OUT/registered"
  BAD=0
  chk_code
  if [ "$BAD" = 0 ]; then :; else echo "⛔ 계산 노드 코드 sha256 불일치 — 중단"; exit 2; fi
  if "$LMP" -h 2> /dev/null | grep -q 'BPM'; then :; else echo "⛔ 계산 노드 LAMMPS BPM 확인 실패 — 중단"; exit 2; fi
  "$PY" -c 'import json, os, platform, subprocess, sys
lmp, outp = sys.argv[1], sys.argv[2]
libs = []
try:
  p = subprocess.run(["ldd", lmp], capture_output=True, text=True, timeout=30)
  for ln in p.stdout.splitlines():
    tok = ln.strip().split()
    if tok: libs.append(os.path.basename(tok[0]))
except Exception:
  pass
cpu = ""
try:
  with open("/proc/cpuinfo", encoding="utf-8", errors="ignore") as fh:
    for ln in fh:
      if ln.lower().startswith("model name"):
        cpu = ln.split(":", 1)[1].strip(); break
except Exception:
  pass
with open(outp, "w", encoding="utf-8", newline="\\n") as fh:
  json.dump({{"arch": platform.machine(), "python": sys.version.split()[0], "cpu_model": cpu, "ldd_sonames": sorted(set(libs))}}, fh, indent=2)
  fh.write("\\n")
' "$LMP" "$OUT/registered/node_env.json"
  # shellcheck disable=SC2086
  "$PY" -B "$RUNNER" "${{ARGS[@]}}" --rerun-record --workers "$NEED_CPU" --aux-zeta0 --grammar-fixture $EXTRA
  rc=$?
  echo "$SLURM_JOB_ID rc=$rc" > "$OUT/JOB_FINISHED"
  echo "=== RR_REQ03B_RC=$rc ==="
  exit "$rc"
}}

marker_counts(){{  # 끝 표지에서 완료 수만 (측정값 없음)
  "$PY" -c 'import json, sys; m = json.load(open(sys.argv[1])); print("완료 주 %d/%d · 보조 %d/%d · 실패 %d · 결정성 %s · engpot %s (%s)" % (m["n_main_done"], m["n_main_specs"], m["n_aux_done"], m["n_aux_specs"], len(m["failed"]), m["determinism_all_identical"], m["engpot_recorded"], m.get("engpot_omitted_reason", "") or "ok"))' "$1"
}}

do_status(){{
  local J M NSHA
  if [ -s "$RUN/jobid.txt" ]; then
    J=$(cat "$RUN/jobid.txt")
    sacct -j "$J" -X -n -P -o JobID,State,ExitCode,Elapsed 2> /dev/null | head -3
  else
    echo "잡 번호 없음 (start 전)"
  fi
  for M in RERUN_DONE.json RERUN_PARTIAL.json; do
    if [ -s "$OUT/registered/$M" ]; then
      echo "끝 표지 $M sha256 $(sha256sum < "$OUT/registered/$M" | cut -c1-64)"
      marker_counts "$OUT/registered/$M"
    fi
  done
  if [ -s "$OUT/registered/dt_pin_check.json" ]; then
    "$PY" -c 'import json, sys; d = json.load(open(sys.argv[1])); print("dt_pin_check: " + " · ".join("%s ok=%s" % (k, v.get("ok")) for k, v in sorted(d.items())))' "$OUT/registered/dt_pin_check.json"
  fi
  for M in fixture fixture_no_engpot; do
    if [ -s "$OUT/$M/grammar_fixture_result.json" ]; then
      "$PY" -c 'import json, sys; d = json.load(open(sys.argv[1])); print("grammar_fixture(%s): status=%s engpot=%s eeff=%s lat=%s" % (sys.argv[2], d.get("status"), d.get("engpot_status"), d.get("eeff_window_status"), d.get("lateral_reg_status")))' "$OUT/$M/grammar_fixture_result.json" "$M"
    fi
  done
  if [ -d "$OUT/raw" ]; then
    NSHA=$(find "$OUT/raw" -mindepth 2 -maxdepth 2 -type f -name SHA256SUMS 2> /dev/null | wc -l)
    echo "런별 SHA256SUMS 파일 수: $NSHA"
  fi
  if [ -s "$OUT/registered/legacy_compare_counts.json" ]; then
    "$PY" -c 'import json, sys; d = json.load(open(sys.argv[1])); print("legacy_compare_counts: all_same=%s runs=%s diff_runs=%s" % (d.get("all_same"), d.get("n_runs"), d.get("runs_with_diff")))' "$OUT/registered/legacy_compare_counts.json"
  fi
  echo "감시 (30초 간격) = watch -n 30 'squeue -u \"\\$USER\"; bash ~/req03b_rerun_20261209/rr_job.sh status'"
  if [ -s "$RUN/rr_receipt.tgz" ]; then
    echo "묶음 rr_receipt.tgz sha256 $(sha256sum < "$RUN/rr_receipt.tgz" | cut -c1-64)"
    echo "연구실 PC (WSL) 에서 — <PORT> · <USER> · <IBB_HOST> · <DL> 는 1저자가 채운다 (리포 · 쪽지에 쓰지 않는다):"
    echo "  scp -P <PORT> <USER>@<IBB_HOST>:req03b_rerun_20261209/rr_receipt.tgz <DL>/"
  fi
}}

do_bundle(){{  # 주 JSON · CSV · registered · fixture / fixture_no_engpot 요약만 · 런별 SHA256SUMS · lateral_rows.csv · dt 점검 (원 덤프·로그 제외)
  if [ -s "$OUT/registered/RERUN_DONE.json" ] || [ -s "$OUT/registered/RERUN_PARTIAL.json" ]; then :; else
    echo "⛔ 끝 표지 없음 — 묶지 않음"; exit 1
  fi
  (cd "$OUT" && {{ find . -maxdepth 1 -type f \\( -name '*.json' -o -name '*.csv' -o -name JOB_FINISHED \\) ; \\
      find registered -type f 2> /dev/null ; \\
      find fixture fixture_no_engpot -maxdepth 1 -type f -name 'grammar_fixture_result.json' 2> /dev/null ; \\
      find fixture/registered fixture_no_engpot/registered -type f -name '*.json' 2> /dev/null ; \\
      find fixture/raw fixture_no_engpot/raw -mindepth 2 -maxdepth 2 -type f \\( -name SHA256SUMS -o -name lateral_rows.csv \\) 2> /dev/null ; \\
      find raw -mindepth 2 -maxdepth 2 -type f \\( -name SHA256SUMS -o -name lateral_rows.csv \\) ; \\
      find raw -mindepth 1 -maxdepth 1 -type d -name '_dt_precheck_*' ; }} > "$RUN/bundle_list.txt")
  (cd "$OUT" && tar -czf "$RUN/rr_receipt.tgz" -T "$RUN/bundle_list.txt") || {{ echo "⛔ tar 실패"; exit 1; }}
  echo "묶음 rr_receipt.tgz sha256 $(sha256sum < "$RUN/rr_receipt.tgz" | cut -c1-64) · 파일 $(wc -l < "$RUN/bundle_list.txt") 줄"
}}

case "${{1:-}}" in
  check) do_check;;
  start) do_start;;
  status) do_status;;
  bundle) do_bundle;;
  job) do_job;;
  *) echo "사용법: bash ~/req03b_rerun_20261209/rr_job.sh check | start | status | bundle"; exit 2;;
esac
"""


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _opts(test_overrides=None) -> dict:
    o = dict(DEFAULTS)
    o.update(test_overrides or {})
    return o


def _dt_path(o: dict) -> Path:
    return Path(o["dt_path"]) if o.get("dt_path") else DT_PIN


def build_job(test_overrides=None) -> str:
    o = _opts(test_overrides)
    return JOB_TEMPLATE.format(shebang=SHEBANG, reg=REG, need_cpu=int(o["need_cpu"]), min_free_gb=o["min_free_gb"],
                               lmp_sha=o["lmp_sha"], zip_sha=o["zip_sha"], dt_sha=_sha(_dt_path(o)),
                               exp_py=o["exp_python_prefix"], exp_numpy=o["exp_numpy"], extra=o["extra"],
                               sha_delim=SHA_DELIM, runner_sha=_sha(RUNNER), map_sha=_sha(MAPPING), job_name=JOB_NAME)


def _payloads(test_overrides=None) -> list:
    o = _opts(test_overrides)
    return [("code/scripts/req03_trackb_pellet_runner.py", RUNNER.read_bytes(), DELIMS[1]),
            ("code/scripts/req03_trackb_bpm_mapping.py", MAPPING.read_bytes(), DELIMS[2]),
            ("in/dt_energy_precheck_20261207.json", _dt_path(o).read_bytes(), DELIMS[3])]


def build_block(test_overrides=None) -> str:
    job = build_job(test_overrides)
    head = [
        "set +H",
        "# W_ad 요청3 트랙 B 재실행 (REQ03B) · ibb 붙여넣기 블록 — 파일 넷 (잡 · 러너 · 매핑 · dt 핀) 을 쓰고 md5 넷이 맞을 때만 점검 (제출 안 함 · 제출 = start 줄 따로 · 1저자 GO 뒤)",
        f"mkdir -p {RUN_DIR}/code/scripts {RUN_DIR}/in {RUN_DIR}/bin {RUN_DIR}/logs",
        f"printf '#\\041/bin/bash\\n' > {RUN_DIR}/{JOB_NAME}",
        f"cat >> {RUN_DIR}/{JOB_NAME} <<'{DELIMS[0]}'",
    ]
    parts = ["\n".join(head) + "\n" + job.split("\n", 1)[1] + DELIMS[0] + "\n"]
    gate_terms = [f'[ "$(md5sum < {RUN_DIR}/{JOB_NAME} | cut -c1-32)" = {hashlib.md5(job.encode("utf-8")).hexdigest()} ]']
    for rel, data, dl in _payloads(test_overrides):
        parts.append(f"base64 -d > {RUN_DIR}/{rel} <<'{dl}'\n" + base64.encodebytes(data).decode("ascii") + dl + "\n")
        gate_terms.append(f'[ "$(md5sum < {RUN_DIR}/{rel} | cut -c1-32)" = {hashlib.md5(data).hexdigest()} ]')
    gate = ("if " + " && ".join(gate_terms) + f"; then bash {RUN_DIR}/{JOB_NAME} check; "
            'else echo "⛔ 붙여넣기가 깨짐 (md5 다름) — 아무것도 안 함"; fi')
    return "".join(parts) + gate + "\n"


def _section(block: str, delim: str) -> str:
    lines = block.split("\n")
    start = next(i for i, ln in enumerate(lines) if ln.endswith(f"<<'{delim}'"))
    end = next(i for i in range(start + 1, len(lines)) if lines[i] == delim)
    return "\n".join(lines[start + 1:end]) + "\n"


def extract_job_script(block: str) -> str:
    """The job file the block writes: the printf'd shebang line + the first heredoc body."""
    return SHEBANG + "\n" + _section(block, DELIMS[0])


def extract_payload(block: str, delim: str) -> bytes:
    return base64.decodebytes(_section(block, delim).encode("ascii"))


def block_without_payloads(block: str) -> str:
    for dl in DELIMS[1:]:
        block = block.replace(_section(block, dl), "", 1)
    return block


_PRIVATE = (r"\b\d{1,3}(?:\.\d{1,3}){3}\b", r"/home/", r"/Users/", r"/lustre/", r"/root/",
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", r"\bport\s*\d", r"https?://")


def lint(name: str, text: str, *, shebang: bool, delims=()) -> list:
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
    for pat in _PRIVATE:
        if re.search(pat, text, re.I):
            errs.append(f"{name}: private-looking text /{pat}/")
    bash = shutil.which("bash")
    if bash:
        r = subprocess.run([bash, "-n", "-s"], input=text.encode("utf-8"), capture_output=True)
        if r.returncode:
            errs.append(f"{name}: bash -n failed: {r.stderr.decode('utf-8', 'replace').strip()}")
    return errs


def check_block_text(block: str, test_overrides=None) -> list:
    job = build_job(test_overrides)
    errs = lint(JOB_NAME, job, shebang=True, delims=DELIMS)   # the inner RR_SHA_EOF heredoc is part of the job
    plain = block_without_payloads(block)
    errs += lint("ibb_block.txt", plain, shebang=False)
    if BANG in block:
        errs.append("ibb_block.txt: bang character in a payload line")
    if not block.startswith("set +H\n"):
        errs.append("ibb_block.txt: first line must be set +H")
    if extract_job_script(block) != job:
        errs.append("ibb_block.txt: job heredoc does not reproduce the job script")
    for rel, data, dl in _payloads(test_overrides):
        if extract_payload(block, dl) != data:
            errs.append(f"ibb_block.txt: payload {rel} does not decode to its source")
        text = data.decode("utf-8")
        for pat in _PRIVATE:
            if re.search(pat, text, re.I):
                errs.append(f"payload {rel}: private-looking text /{pat}/")
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="REQ03B rerun ibb cpu-60 paste block")
    ap.add_argument("--check", action="store_true", help="exit 1 if the committed block differs from the sources")
    args = ap.parse_args(argv)
    block = build_block()
    errs = check_block_text(block)
    if errs:
        for e in errs:
            print("LINT", e)
        return 1
    if args.check:
        if not BLOCK_PATH.exists() or BLOCK_PATH.read_text(encoding="utf-8") != block:
            print("STALE", BLOCK_PATH.name)
            return 1
        print("OK block in sync")
        return 0
    BLOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    BLOCK_PATH.write_text(block, encoding="utf-8", newline="\n")
    print("WROTE", BLOCK_PATH.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
