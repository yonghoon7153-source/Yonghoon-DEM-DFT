"""Test real caller IFS (IFS=$'\\n\\t', IFS='', IFS=':') against unmodified ba381f6618699818,
plus w-in-bs mutant witness and dash_filename inspection.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SRC = Path("/tmp/gs_review_4a09b2d70").resolve()
DOC = SRC / "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md"
TEST = SRC / "tools/wad/test_stage2_fetch_block_v2.sh"
PROOFS_TOOL = SRC / "tools/wad/gb_relax_parent_proofs.py"

body = DOC.read_text(encoding="utf-8").split("```bash\n", 1)[1].split("```", 1)[0]
block_sha = hashlib.sha256(body.encode("utf-8")).hexdigest()
assert block_sha.startswith("ba381f6618699818")

# Part 1: w-in-bs mutant witness
rd_src = body.split("cat > \"$TMP/rd.py\" <<'PY' &&\n", 1)[1].split("\nPY\n", 1)[0]
helper_src = rd_src.split("def species(", 1)[0]
ns_orig, ns_mut = {}, {}
exec(helper_src, ns_orig)
exec(helper_src.replace("for z in [t, c, o] + w:", "for z in [t, c, o]:", 1), ns_mut)

w_witness = b"<td>111</td><td>192.0.<b id=* class=_>2.8</b></td>"
def ip_stopped(ns, raw):
    fb, bad = ns["forms"](raw)
    return bool(bad) or any(ns["ip_hits"](v, []) for v in [raw] + list(fb))

w_check = {
    "witness": w_witness.decode(),
    "orig_stops": ip_stopped(ns_orig, w_witness),
    "mut_without_w_stops": ip_stopped(ns_mut, w_witness),
}

# Part 2: Real caller IFS tests end-to-end against unmodified ba381f6618699818
setup_prefix = TEST.read_text(encoding="utf-8").split("\nCASES=")[0]
setup_prefix = re.sub(r"^REPO=.*$", 'REPO="$GS_SOURCE"', setup_prefix, flags=re.M)
setup_prefix = setup_prefix.replace("env -i HOME=", "env -i GIT_ALLOW_PROTOCOL=file HOME=")

IFS_BASH = r'''
for name in ifs_default ifs_nl_tab ifs_empty ifs_colon dash_filename; do
  mk_case "$name" gbrlx111 510111 plain || exit 5
  j0=$(JDOF)
  M=$CH/work/Yonghoon-DEM-DFT
  dst=$RAWP/gbrlx111_510111
  case "$name" in
    ifs_default)
      run_block
      rc=$?
      ;;
    ifs_nl_tab)
      # Real caller IFS=$'\n\t' (newline + tab, no space!)
      b=$'IFS=$\'\\n\\t\'\n'"$BLOCK"
      run_block "$b"
      rc=$?
      ;;
    ifs_empty)
      b=$'IFS=\'\'\n'"$BLOCK"
      run_block "$b"
      rc=$?
      ;;
    ifs_colon)
      b=$'IFS=:\n'"$BLOCK"
      run_block "$b"
      rc=$?
      ;;
    dash_filename)
      echo note > "$j0/-note.txt"
      run_block
      rc=$?
      ;;
  esac
  push=0; origin_unchanged || push=1
  stage=$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c4-6)
  proof_rc=-1
  proof_body=""
  proof_err=""
  summary=""
  if [ "$push" = 1 ]; then
    rm -rf "$CUR/vcheck"
    git clone -q -b "$BR" "$CUR/origin.git" "$CUR/vcheck" 2>/dev/null
    if [ -f "$CUR/vcheck/$dst/redaction_proof.txt" ]; then
      proof_body=$(tr '\n' '|' < "$CUR/vcheck/$dst/redaction_proof.txt")
      python3 -I "$GS_PROOFS_TOOL" redaction --dir "$CUR/vcheck/$dst" > "$CUR/pout.txt" 2>&1
      proof_rc=$?
      proof_err=$(tr '\n' '|' < "$CUR/pout.txt")
    fi
    summary=$(grep -a '✓ 파일 ' "$CUR/out.txt" | tail -1 || true)
  fi
  tail_out=$(tail -n 6 "$CUR/out.txt" | tr '\n' '|')
  printf 'RESULT\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
    "$name" "$rc" "$push" "${stage:-?}" "$proof_rc" "$proof_body" "$proof_err" "$summary" "$tail_out"
done
'''

with tempfile.TemporaryDirectory(prefix="gs_ifs_") as tmp:
    env = dict(
        PATH="/tmp/venv_agy_theta/bin:" + os.environ["PATH"],
        HOME=tmp,
        TMPDIR=tmp,
        LANG="C.UTF-8",
        PYTHONUTF8="1",
        PYTHONDONTWRITEBYTECODE="1",
        GS_SOURCE=str(SRC),
        GS_PROOFS_TOOL=str(PROOFS_TOOL),
        GIT_ALLOW_PROTOCOL="file",
        GIT_CONFIG_GLOBAL="/dev/null",
        GIT_CONFIG_NOSYSTEM="1",
        HF_HUB_OFFLINE="1",
        OPENBLAS_NUM_THREADS="1",
        CUDA_VISIBLE_DEVICES="",
    )
    run = subprocess.run(
        ["bash", "--noprofile", "--norc", "-s"],
        cwd=tmp,
        input=setup_prefix + "\n" + IFS_BASH,
        env=env,
        capture_output=True,
        text=True,
        errors="replace",
        timeout=180,
    )
    if run.returncode != 0:
        print("STDERR:", run.stderr[-1500:], file=sys.stderr)
        sys.exit(run.returncode)

results = {}
for line in run.stdout.splitlines():
    if line.startswith("RESULT\t"):
        _, name, rc, push, stage, proof_rc, proof_body, proof_err, summary, tail_out = line.split("\t", 9)
        results[name] = {
            "rc": int(rc),
            "pushed_to_origin": push == "1",
            "last_phase": stage,
            "proof_verifier_rc": int(proof_rc),
            "redaction_proof_txt": proof_body.split("|") if proof_body else [],
            "proof_verifier_output": proof_err.split("|") if proof_err else [],
            "summary_line": summary,
            "tail_out": tail_out.split("|"),
        }

out = {
    "block_sha256": block_sha,
    "w_in_bs_mutant_check": w_check,
    "ifs_and_dash_e2e": results,
}
Path("/tmp/gs_probe_A/ifs_and_extras.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=2, ensure_ascii=False))
