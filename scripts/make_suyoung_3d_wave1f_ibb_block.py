#!/usr/bin/env python3
"""Build the ibb RTX 3090 md5-gated paste block for Suyoung 3D Wave 1F (0 GPU runs launched here).

    python3 scripts/make_suyoung_3d_wave1f_ibb_block.py           # write block
    python3 scripts/make_suyoung_3d_wave1f_ibb_block.py --check   # exit 1 if stale or lint fails
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_wave1f as w1f  # noqa: E402

BLOCK_PATH = ROOT / "docs" / "reviews" / "suyoung_3d_wave1f_m3_qual_20261209" / "w1f_ibb_block.txt"
TOOL_PATH = SCRIPTS / "suyoung_3d_wave1f.py"
RUN_DIR = "~/suyoung3d_w1f_20261209"
BANG = chr(33)
SHEBANG = "#" + BANG + "/bin/bash"

JOB_TEMPLATE = r"""{shebang}
#SBATCH --job-name=w1f_m3_8c
#SBATCH --partition=rtx3090
#SBATCH --gres=gpu:1
#SBATCH -N 1
#SBATCH -n 1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=12:00:00
#SBATCH --output=logs/%x_%j.out
# w1f_job.sh — Suyoung 3D Wave 1F (ibb rtx3090 · producer w1f_route_ii_bc_v2 pinned · 1st-author GO required)
#   check   bash ~/suyoung3d_w1f_20261209/w1f_job.sh check    preflight only (no submission)
#   start   bash ~/suyoung3d_w1f_20261209/w1f_job.sh start    re-check and submit only when all pass
#   status  bash ~/suyoung3d_w1f_20261209/w1f_job.sh status   job state and counts only (zero values)
#   bundle  bash ~/suyoung3d_w1f_20261209/w1f_job.sh bundle   pack small receipt bundle (no raw npz)
set -u
RUN=$HOME/suyoung3d_w1f_20261209
OUT=$RUN/out
PY=$HOME/gpu-venv/bin/python
JOBNAME=w1f_m3_8c
MIN_FREE_GB=60
BAD=0
ok(){{ echo "  OK: $*"; }}
bad(){{ echo "  STOP: $*"; BAD=$((BAD + 1)); }}

code_sha(){{
  cat <<'W1F_SHA_EOF'
{am_sha}  code/scripts/suyoung_3d_am_benchmark.py
{s4_sha}  code/scripts/suyoung_3d_stage4_dev.py
{ad_sha}  code/scripts/additives.py
{tool_sha}  code/scripts/suyoung_3d_wave1f.py
W1F_SHA_EOF
}}

chk_code(){{
  mkdir -p "$RUN/code/scripts" "$RUN/logs" "$OUT" || {{ bad "mkdir failed"; return; }}
  if (cd "$RUN" && code_sha | sha256sum -c --quiet - > /dev/null 2>&1); then
    ok "producer 3 files + wave1f tool sha256 4/4"
  else
    bad "producer or tool sha256 mismatch"
  fi
}}

chk_env(){{
  if [ -x "$PY" ]; then :; else bad "gpu-venv python missing"; return; fi
  if "$PY" -c 'import numpy, taichi' > /dev/null 2>&1; then
    ok "python + numpy + taichi available"
  else
    bad "python numpy/taichi import failed"
  fi
}}

chk_queue(){{
  local SI Q rc
  SI=$(sinfo -p rtx3090 -h -o '%P|%a|%l|%D|%t|%G' 2> /dev/null)
  rc=$?
  if [ "$rc" = 0 ] && [ -n "$SI" ]; then
    ok "sinfo (rtx3090): $(printf '%s\n' "$SI" | head -1)"
  else
    bad "sinfo failed (rc $rc)"
  fi
  Q=$(squeue -h -u "$USER" -o '%i|%j|%T|%P' 2> /dev/null)
  rc=$?
  if [ "$rc" = 0 ]; then :; else bad "squeue failed (rc $rc)"; return; fi
  if printf '%s\n' "$Q" | awk -F'|' -v n="$JOBNAME" '$2 == n {{f = 1}} END {{exit f ? 0 : 1}}'; then
    bad "same job name ($JOBNAME) already queued or running"
  else
    ok "no duplicate job ($JOBNAME) in queue"
  fi
}}

chk_disk(){{
  local FREE_GB
  FREE_GB=$(df -BG "$RUN" | awk 'NR==2 {{gsub(/G/,"",$4); print $4}}')
  if [ -n "$FREE_GB" ] && [ "$FREE_GB" -ge "$MIN_FREE_GB" ]; then
    ok "free disk ${{FREE_GB}}G >= ${{MIN_FREE_GB}}G"
  else
    bad "free disk ${{FREE_GB:-0}}G < ${{MIN_FREE_GB}}G"
  fi
}}

chk_done(){{
  if [ -s "$OUT/W1F_DONE.json" ]; then
    bad "W1F_DONE.json already present — refuse duplicate start"
  else
    ok "output marker not finalized"
  fi
}}

run_checks(){{
  BAD=0
  chk_code
  chk_env
  chk_queue
  chk_disk
  chk_done
}}

do_check(){{
  echo "Suyoung 3D Wave 1F ibb preflight check (no submission)"
  run_checks
  if [ "$BAD" = 0 ]; then
    echo "CHECK_OK — launch after 1st-author GO: bash ~/suyoung3d_w1f_20261209/w1f_job.sh start"
    exit 0
  else
    echo "CHECK_STOP failures=$BAD"
    exit 1
  fi
}}

do_start(){{
  run_checks
  if [ "$BAD" = 0 ]; then :; else echo "START_STOP failures=$BAD"; exit 1; fi
  local JID
  JID=$(sbatch --parsable "$RUN/w1f_job.sh" job)
  if [ -n "$JID" ]; then
    echo "$JID" > "$RUN/jobid.txt"
    echo "SUBMITTED job=$JID"
    echo "watch -n 30 'squeue -u \"\$USER\"; bash ~/suyoung3d_w1f_20261209/w1f_job.sh status'"
  else
    echo "START_STOP sbatch returned empty jobid"
    exit 1
  fi
}}

do_job(){{
  if [ -n "${{SLURM_JOB_ID:-}}" ]; then :; else echo "STOP: job runs inside Slurm only"; exit 2; fi
  chk_code
  if [ "$BAD" = 0 ]; then :; else echo "STOP: compute node sha256 mismatch"; exit 2; fi
  # Registered Wave 1F arm execution driver (arm 0 legacy + arms 1..8 two_stage_servo, arm 4 shift 0.125 0.125 0.0)
  "$PY" -B "$RUN/code/scripts/suyoung_3d_wave1f.py" --check-plan > "$OUT/plan_check.json"
  "$PY" -B -c 'import json, subprocess, sys; from pathlib import Path; sys.path.insert(0, str(Path(sys.argv[1]))); import suyoung_3d_wave1f as w1f; out = Path(sys.argv[2]); prod = Path(sys.argv[1]) / "suyoung_3d_am_benchmark.py"; [subprocess.run([sys.executable, "-B", str(prod)] + w1f.build_arm_cli_args(n, out_dir=out, arch="cuda"), check=True) for n in w1f.WAVE1F_REGISTERED_ARMS if not (out / (n + ".json")).is_file()]' "$RUN/code/scripts" "$OUT"
  echo "SLURM_JOB_ID=$SLURM_JOB_ID" > "$OUT/W1F_JOB_FINISHED"
}}

do_status(){{
  if [ -s "$RUN/jobid.txt" ]; then
    local J
    J=$(cat "$RUN/jobid.txt")
    sacct -j "$J" -X -n -P -o JobID,State,ExitCode,Elapsed 2> /dev/null | head -3
  else
    echo "no jobid.txt (not started)"
  fi
  echo "receipt_json_count=$(find "$OUT" -maxdepth 2 -type f -name '*.json' 2> /dev/null | wc -l)"
  echo "watch -n 30 'squeue -u \"\$USER\"; bash ~/suyoung3d_w1f_20261209/w1f_job.sh status'"
}}

do_bundle(){{
  if [ -d "$OUT" ]; then :; else echo "STOP: no out dir"; exit 1; fi
  (cd "$OUT" && find . -maxdepth 2 -type f \( -name '*.json' -o -name '*.csv' -o -name 'SHA256SUMS' \) > "$RUN/bundle_list.txt")
  (cd "$OUT" && tar -czf "$RUN/w1f_receipt.tgz" -T "$RUN/bundle_list.txt")
  echo "w1f_receipt.tgz sha256=$(sha256sum < "$RUN/w1f_receipt.tgz" | cut -c1-64)"
}}

case "${{1:-}}" in
  check) do_check ;;
  start) do_start ;;
  job) do_job ;;
  status) do_status ;;
  bundle) do_bundle ;;
  *) echo "usage: bash ~/suyoung3d_w1f_20261209/w1f_job.sh {{check|start|status|bundle}}"; exit 2 ;;
esac
"""


def _md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def render_ibb_block() -> str:
    tool_bytes = TOOL_PATH.read_bytes()
    tool_sha = hashlib.sha256(tool_bytes).hexdigest()
    plan_bytes = (json.dumps(w1f.build_wave1f_plan(), indent=2, ensure_ascii=False) + "\n").encode("utf-8")

    job_text = JOB_TEMPLATE.format(
        shebang=SHEBANG,
        am_sha=w1f.WAVE1F_PRODUCER_SHA256["suyoung_3d_am_benchmark.py"],
        s4_sha=w1f.WAVE1F_PRODUCER_SHA256["suyoung_3d_stage4_dev.py"],
        ad_sha=w1f.WAVE1F_PRODUCER_SHA256["additives.py"],
        tool_sha=tool_sha,
    )
    job_bytes = job_text.encode("utf-8")
    job_body = "\n".join(job_text.splitlines()[1:]) + "\n"

    tool_b64 = base64.encodebytes(tool_bytes).decode("ascii")
    plan_b64 = base64.encodebytes(plan_bytes).decode("ascii")

    md5_job = _md5_bytes(job_bytes)
    md5_tool = _md5_bytes(tool_bytes)
    md5_plan = _md5_bytes(plan_bytes)

    lines = [
        "set +H",
        f"# Suyoung 3D Wave 1F ibb RTX 3090 paste block — producer w1f_route_ii_bc_v2 ({w1f.WAVE1F_PRODUCER_SHA256['suyoung_3d_am_benchmark.py'][:12]})",
        f"# Registration: {w1f.WAVE1F_PREREG_PATH} (two_stage_servo, arm 4 shift 0.125 0.125 0.0, 0 GPU runs until 1st-author GO)",
        f"mkdir -p {RUN_DIR}/code/scripts {RUN_DIR}/logs {RUN_DIR}/out",
        f"printf '#\\041/bin/bash\\n' > {RUN_DIR}/w1f_job.sh",
        f"cat >> {RUN_DIR}/w1f_job.sh <<'W1F_JOB_EOF'",
        job_body.rstrip("\n"),
        "W1F_JOB_EOF",
        f"base64 -d > {RUN_DIR}/code/scripts/suyoung_3d_wave1f.py <<'W1F_TOOL_EOF'",
        tool_b64.rstrip("\n"),
        "W1F_TOOL_EOF",
        f"base64 -d > {RUN_DIR}/plan.json <<'W1F_PLAN_EOF'",
        plan_b64.rstrip("\n"),
        "W1F_PLAN_EOF",
        (
            f'if [ "$(md5sum < {RUN_DIR}/w1f_job.sh | cut -c1-32)" = {md5_job} ] '
            f'&& [ "$(md5sum < {RUN_DIR}/code/scripts/suyoung_3d_wave1f.py | cut -c1-32)" = {md5_tool} ] '
            f'&& [ "$(md5sum < {RUN_DIR}/plan.json | cut -c1-32)" = {md5_plan} ]; '
            f'then bash {RUN_DIR}/w1f_job.sh check; '
            f'else echo "STOP: paste corrupted (md5 mismatch) — no action taken"; fi'
        ),
        "",
    ]
    out = "\n".join(lines)
    _lint_block(out)
    return out


def _lint_block(text: str) -> None:
    if "\r" in text:
        raise ValueError("CR found in ibb block")
    if "\t" in text:
        raise ValueError("TAB found in ibb block")
    if BANG in text:
        raise ValueError("Literal bang character found in ibb block")
    if not text.startswith("set +H\n") or not text.endswith("\n"):
        raise ValueError("Block must start with 'set +H' and end with newline")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build or check Suyoung 3D Wave 1F ibb block")
    ap.add_argument("--check", action="store_true", help="Exit 1 if committed block is missing, stale, or fails lint")
    args = ap.parse_args(argv)
    rendered = render_ibb_block()
    if args.check:
        if not BLOCK_PATH.is_file():
            print(f"MISSING: {BLOCK_PATH}", file=sys.stderr)
            return 1
        cur = BLOCK_PATH.read_text(encoding="utf-8")
        if cur != rendered:
            print(f"STALE: {BLOCK_PATH}", file=sys.stderr)
            return 1
        print(f"OK block in sync ({len(rendered.encode('utf-8'))} B, md5 {_md5_bytes(rendered.encode('utf-8'))})")
        return 0
    BLOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    w1f.write_text_atomic(BLOCK_PATH, rendered)
    raw = BLOCK_PATH.read_bytes()
    print(f"WROTE {BLOCK_PATH} ({len(raw)} B, md5 {_md5_bytes(raw)}, sha256 {hashlib.sha256(raw).hexdigest()})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
