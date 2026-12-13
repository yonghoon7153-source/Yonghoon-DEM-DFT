"""Replay R5 on POSIX. Run with python -B r5.py <clean-review-root> and capture stdout.
Only the test fixture factory is reused. Scheduler and local spawn are inert.
No solver, network, or actual scheduler work is performed.
"""
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n"


def snapshot(root):
    return {str(f.relative_to(root)): sha(f) for f in root.rglob("*") if f.is_file()}


def probe(name, ok, group="required", **facts):
    rows.append(dict(case=name, group=group, passed=bool(ok), **facts))
    if not ok and group == "required":
        raise AssertionError(name)


def mock(name, body):
    path = tools / name
    path.write_text("#!/bin/bash\nset -u\n" + body + "\n")
    path.chmod(0o700)
    return str(path)


def invoke(*args, block=False, **updates):
    log.write_text("")
    target = install if block else runner
    env = {**base, **updates}
    result = subprocess.run(["/bin/bash", target, *args], env=env, cwd=temp,
                            text=True, capture_output=True, timeout=90)
    return result.returncode, result.stdout, log.read_text().splitlines()


def gate(name, flags=None, local=False, permit=False, group="required", **updates):
    if flags is None:
        flags = both
    rc, out, calls = invoke("start", *flags, RUN_MODE="local" if local else "slurm",
                            HOST_ROLE="cpu_workstation" if local else "cpu_cluster", **updates)
    expected = (["spawn_mock"] if local else ["sbatch_mock"]) if permit else []
    ok = rc == (0 if permit else 2) and calls == expected
    if permit:
        ok &= ("LAUNCHED" if local else "SUBMITTED") in out and "CHECK_OK" in out
    probe(name, ok, group, rc=rc, sbatch_mock=calls.count("sbatch_mock"),
          spawn_mock=calls.count("spawn_mock"))


def archive_report(path):
    with tarfile.open(path, "r:gz") as tf:
        members = tf.getmembers()
        files = {m.name.removeprefix("./"): tf.extractfile(m).read() for m in members if m.isfile()}
        neutral = all((m.uid, m.gid) == (0, 0) and not m.uname and not m.gname for m in members)
    expected = {k: hashlib.sha256(v).hexdigest() for k, v in files.items() if k != manifest}
    listed = {line[66:]: line[:64] for line in files[manifest].decode().splitlines()}
    with tempfile.TemporaryDirectory(dir=temp) as d:
        for key, val in files.items():
            assert not Path(key).is_absolute() and ".." not in Path(key).parts
            f = Path(d) / key
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(val)
        checked = subprocess.run(["sha256sum", "-c", manifest], cwd=d,
                                 capture_output=True, env=base, text=True)
    env = json.loads(files["env_host.json"])
    obs = dict(files=len(files), neutral=neutral, manifest_rows=len(listed),
               manifest_exact=listed == expected, sha256sum_rc=checked.returncode,
               bundle_class=env["bundle_class"], env_verdict=env["recomputed_verdict"],
               summary_verdict=json.loads(files[summary.name])["verdict"])
    return obs, files


def invalid(name, file=None, payload=None, group="required", **updates):
    if file is not None:
        previous = file.read_bytes()
        if payload is None:
            file.unlink()
        else:
            file.write_text(payload)
    before = snapshot(results)
    rc, out, calls = invoke("bundle", **updates)
    present = archive.is_file()
    facts = dict(rc=rc, promoted=present, temp_exists=tmp_archive.exists(),
                 originals_unchanged=snapshot(results) == before, verified="class=verified_complete" in out)
    if updates.get("FAIL_MV"):
        facts["mv_failure_injected"] = "mv_failure" in calls
        assert facts["mv_failure_injected"]
    if updates.get("MUTATE"):
        facts["archive_hook_ran"] = "archive_hook" in calls
        facts["post_verification_rejection"] = "STOP post-archive verification failed" in out
        if group == "required":
            assert facts["archive_hook_ran"] and facts["post_verification_rejection"]
    if updates.get("MUTATE") == "paired_hold":
        facts["printed_pass"] = "verdict=3B0_R2_PASS" in out
    if present:
        report, files = archive_report(archive)
        facts.update(report)
        if name == "post_archive_pass_to_hold":
            receipts = {aid: json.loads(files[aid + "/arm_receipt.json"]) for aid in suite}
            facts["archived_recomputation"] = r2.evaluate_stage3b0_r2_suite(receipts)["verdict"]
        if name == "stale_required_diagnostic":
            diagnostic = json.loads(files[summary.name])["details"]["G3B0-R2-C"]["I_pinch_collapse_diag"]
            facts["recorded_grid_reason"] = diagnostic["grid_18_24_36"].get("reason")
            facts["actual_grid_reason"] = recomputed_reason
        archive.unlink()
    if tmp_archive.exists():
        tmp_archive.unlink()
    if file is not None:
        file.write_bytes(previous)
    ok = rc == 2 and not present and not facts["temp_exists"] and facts["originals_unchanged"]
    probe(name, ok and not facts["verified"], group, **facts)


if not __debug__:
    raise RuntimeError("Run without Python optimization.")
repo = Path(sys.argv[1]).resolve()
folder = "coating_stage3b0_r2_run_20261213"
runner = repo / "docs/reviews" / folder / "s3b0_r2_run.sh"
install = runner.with_name("s3b0_r2_block.txt")
src = runner.read_bytes()
blk = install.read_bytes()
test_src = (repo / "scripts/test_coating_mpm_stage3b_r2.py").read_text()
patterns = [n.value for n in ast.walk(ast.parse(test_src)) if isinstance(n, ast.Constant)
            and isinstance(n.value, str) and n.value.startswith("(?i)(")]
assert patterns
rows = []
for file, raw in ((runner, src), (install, blk)):
    body = raw.split(b"\n", 1)[1] if file == runner else raw
    leak = r"(?i)(?:\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b|\b[a-z]:[\\/]|/(?:home|Users)/\w+|[\w.-]+@[\w.-]+)"
    hits = dict(CR=raw.count(b"\r"), BOM=raw.count(b"\xef\xbb\xbf"), TAB=raw.count(b"\t"),
                body_bang=body.count(b"!"), official_alias_regex=sum(len(re.findall(r, raw.decode())) for r in patterns),
                ip_user_path=len(re.findall(leak, raw.decode())))
    probe("hygiene_" + file.suffix[1:], not any(hits.values()), **hits)
body = blk.split(b"<<'S3B0_R2_RUN_EOF'\n", 1)[1].split(b"S3B0_R2_RUN_EOF\n", 1)[0]
md5 = hashlib.md5(src).hexdigest()
probe("SYNC_OK", src == b"#!/bin/bash\n" + body and ("= " + md5 + " ]").encode() in blk,
      embedded_md5=md5, runner_sha256=sha(runner), block_sha256=sha(install))
pairs = re.findall(r"^([0-9a-f]{64})  ([\w/.-]+)$", src.decode(), re.M)
pins = {p: h for h, p in pairs}
assert all(not Path(p).is_absolute() and ".." not in Path(p).parts for p in pins)
matched = sum(sha(repo / key) == h for key, h in pins.items())
probe("pin_list", len(pairs) == len(pins) == matched == 21, matched=matched)

with tempfile.TemporaryDirectory() as temporary:
    temp = Path(temporary)
    code, tools, run, results = (temp / k for k in ("code", "tools", folder, "results"))
    for d in (code, tools, run, results):
        d.mkdir()
    for p in pins:
        (code / p).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(repo / p, code / p)
    log = temp / "events"
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(code / "scripts"))
    import coating_mpm_stage3b_r2 as r2
    from test_coating_mpm_stage3b_r2 import _make_valid_3b0_r2_suite as synthetic
    assert r2.REPO == code
    python = mock("check-python", r'''
for token in "$@"; do
    case "$token" in
        --run-*) echo spawn_mock >> "$EVENTS"; echo 999999; exit 0 ;;
        --dry-bench) echo DRY_BENCH_FAIL; exit 2 ;;
    esac
done
case "$1" in
    -c) exec "$REAL_PY" "$@" ;;
    */coating_mpm_stage3b_r2.py) [ "$2" = --check-3b0-r2 ] && exec "$REAL_PY" "$@" ;;
esac
exit 97
''')
    mock("free", 'echo "Mem: 64 2 61 0 1 $RAM"')
    mock("ps", 'echo "$ACTIVE"; exit "$PS_RC"')
    mock("sinfo", 'echo "cpu|up|36:00:00|4|mix|50/50/0/100"; exit "$INFO_RC"')
    mock("squeue", r'''
case "$*" in
    *"-n "*) echo "$DUP"; exit "$DUP_RC" ;;
    *"%q %C"*) echo "$QUOTA"; exit "$QUOTA_RC" ;;
    *) exit 96 ;;
esac
''')
    mock("sbatch", 'echo sbatch_mock >> "$EVENTS"; echo 123456; exit "$BATCH_RC"')
    mock("mv", 'if [ "$FAIL_MV" = 1 ]; then echo mv_failure >> "$EVENTS"; exit 1; fi\nexec /usr/bin/mv "$@"')
    mock("tar", r'''
if [ "$1" = "--owner=0" ] && [ -n "$MUTATE" ]; then
    stage="$7"
    cd "$stage" || exit 98
    case "$MUTATE" in
        physics|gates) cp "$HOME/$MUTATE" stage3b0_r2_summary.json ;;
        paired_hold) cp "$HOME/revised" "$ARM_REL"; cp "$HOME/hold" stage3b0_r2_summary.json ;;
        truncated_manifest) head -n 1 SHA256SUMS.txt > short; /usr/bin/mv short SHA256SUMS.txt ;;
        *) exit 99 ;;
    esac
    if [ "$MUTATE" != truncated_manifest ]; then
        find . -type f -not -name SHA256SUMS.txt | sed 's|^\./||' | sort | xargs sha256sum > SHA256SUMS.txt
    fi
    sha256sum -c --quiet SHA256SUMS.txt || exit 99
    echo archive_hook >> "$EVENTS"
fi
exec /usr/bin/tar "$@"
''')
    base = dict(PATH=f"{tools}:/usr/bin:/bin", HOME=str(temp), USER="fixture", LC_ALL="C.UTF-8",
                RUN_DIR=str(run), CODE_ROOT=str(code), OUT_DIR=str(results), EVENTS=str(log),
                PY_VENV=python, REAL_PY=sys.executable, PYTHONDONTWRITEBYTECODE="1",
                RUN_MODE="local", HOST_ROLE="cpu_workstation", RAM="61", ACTIVE="", PS_RC="0",
                INFO_RC="0", DUP="", DUP_RC="0", QUOTA="cpu-60 53", QUOTA_RC="0", BATCH_RC="0",
                FAIL_MV="0", MUTATE="")
    for name in ("sbatch", "squeue", "sinfo", "free", "ps", "tar", "mv"):
        assert shutil.which(name, path=base["PATH"]) == str(tools / name)
    rc, out, calls = invoke(block=True)
    probe("block_local_check", rc == 0 and "CHECK_OK" in out and not calls and
          (run / runner.name).read_bytes() == src, rc=rc, dispatches=len(calls))
    both = ["--confirm-first-author-go", "--confirm-dft-notified"]
    for name, q in [("missing", "cpu-60 missing"), ("nan", "cpu-60 NaN"), ("negative", "cpu-60 -1"),
                    ("column_missing", "cpu-60"), ("extra_column", "cpu-60 53 2"),
                    ("54_plus_7", "cpu-60 54"), ("split_54_plus_7", "cpu-60 20\ncpu-60 34")]:
        gate(name, QUOTA=q)
    for name, switches in [("quota_rc1", dict(QUOTA_RC="1")), ("name_rc1", dict(DUP_RC="1")),
                           ("sinfo_rc1", dict(INFO_RC="1")), ("duplicate", dict(DUP="busy"))]:
        gate(name, **switches)
    for name, flags in [("no_flags", []), ("missing_go", both[1:]), ("missing_dft", both[:1]),
                        ("unknown", both + ["--unknown"])]:
        gate(name, flags)
    gate("53_plus_7", permit=True)
    gate("local_duplicate", local=True, ACTIVE="coating_mpm_stage3b_r2.py")
    gate("local_ps_error", local=True, PS_RC="1")
    gate("local_low_ram", local=True, RAM="19")
    gate("local_no_flags", [], local=True)
    gate("local_ready", local=True, permit=True)
    rc, out, calls = invoke("dry-bench")
    probe("simulated_dry_fail", rc == 2 and "DRY_BENCH_FAIL" in out and not calls, rc=rc)
    gate("start_after_failed_dry_bench", local=True, group="adversarial")
    gate("seven_workers_one_cpu", SLURM_CPUS="1", QUOTA="cpu-60 59", group="adversarial")
    gate("cpu_count_arithmetic_overflow", SLURM_CPUS=str(2**63-1), group="adversarial")
    candidate = code / "scripts/coating_mpm_stage3b_r2.py"
    original = candidate.read_bytes()
    candidate.write_bytes(original + b"\n")
    gate("runner_pin_drift")
    candidate.write_bytes(original)

    suite = synthetic()
    summary = results / "stage3b0_r2_summary.json"
    for aid, record in suite.items():
        subdir = results / aid
        subdir.mkdir()
        (subdir / "arm_receipt.json").write_text(dump(record))
    pass_summary = r2.evaluate_stage3b0_r2_suite(suite)
    assert pass_summary["verdict"] == "3B0_R2_PASS"
    pass_summary["arm_statuses"] = {aid: rec["status"] for aid, rec in suite.items()}
    summary.write_text(dump(pass_summary))
    archive = run / "stage3b0_r2_receipt.tgz"
    tmp_archive = run / ".stage3b0_r2_receipt.tmp.tgz"
    partial = run / "stage3b0_r2_partial_receipt.tgz"
    manifest = "SHA256SUMS.txt"
    arm_id = "S3B0R2_C36_MU50_DT36_S202"
    arm = results / arm_id / "arm_receipt.json"
    base["ARM_REL"] = str(arm.relative_to(results))
    changed_gates = {**pass_summary["gates"], "G3B0-R2-C": False}
    (temp / "gates").write_text(dump({**pass_summary, "gates": changed_gates}))
    (temp / "physics").write_text(dump({**pass_summary, "physics_result": True}))
    invalid("empty_python", PY_VENV="")
    invalid("id_mismatch", arm, dump({**suite[arm_id], "arm_id": "wrong"}))
    invalid("summary_physics_true", summary, (temp / "physics").read_text())
    invalid("receipt_physics_true", arm, dump({**suite[arm_id], "physics_result": True}))
    invalid("gates", summary, (temp / "gates").read_text())
    invalid("duplicate_receipt_key", arm, '{"physics_result":false,' + arm.read_text()[1:])
    invalid("duplicate_summary_key", summary, '{"physics_result":false,' + summary.read_text()[1:])
    invalid("missing_arm", arm)
    invalid("corrupt_arm", arm, "{")
    invalid("incomplete_arm", arm, dump({"arm_id": arm_id}))
    invalid("bad_status", arm, dump({**suite[arm_id], "status": []}))
    invalid("post_archive_physics_rehashed", MUTATE="physics")
    invalid("post_archive_gates_rehashed", MUTATE="gates")

    revised = {**suite[arm_id], "P_dwell": 0.8}
    hold_summary = r2.evaluate_stage3b0_r2_suite({**suite, arm_id: revised})
    assert hold_summary["verdict"] == "3B0_R2_HOLD" and hold_summary["gates"] == changed_gates
    hold_summary["arm_statuses"] = pass_summary["arm_statuses"]
    (temp / "revised").write_text(dump(revised))
    (temp / "hold").write_text(dump(hold_summary))
    invalid("post_archive_pass_to_hold", group="adversarial", MUTATE="paired_hold")
    invalid("incomplete_checksum_list", group="adversarial", MUTATE="truncated_manifest")
    changed = {**suite[arm_id], "I_pinch": 0}
    ev = r2.evaluate_stage3b0_r2_suite({**suite, arm_id: changed})
    assert ev["verdict"] == "3B0_R2_PASS"
    recomputed_reason = ev["details"]["G3B0-R2-C"]["I_pinch_collapse_diag"]["grid_18_24_36"]["reason"]
    assert recomputed_reason == "ZERO_DENOMINATOR"
    invalid("stale_required_diagnostic", arm, dump(changed), group="adversarial")
    no_diagnostic = json.loads(summary.read_text())
    del no_diagnostic["details"]["G3B0-R2-C"]["I_pinch_collapse_diag"]
    invalid("deleted_required_diagnostic", summary, dump(no_diagnostic), group="adversarial")
    no_min = json.loads(arm.read_text())
    del no_min["min_am_jn_node_raw"]
    invalid("missing_min_am_jn_node_raw", arm, dump(no_min), group="adversarial")
    bad_steps = json.loads(arm.read_text())
    bad_steps["blade_projection_diag"]["HOLD_FREE"]["steps"] = -1
    invalid("negative_hold_free_steps", arm, dump(bad_steps), group="adversarial")
    bad_statuses = json.loads(summary.read_text())
    assert suite[arm_id]["n_domain_exit"] == 0
    bad_statuses["arm_statuses"][arm_id] = "COMPLETE_ALL_EXITED"
    invalid("false_summary_all_exited", summary, dump(bad_statuses), group="adversarial")
    invalid("failed_publication", group="adversarial", FAIL_MV="1")
    candidate.write_bytes(original + b"\n")
    invalid("bundle_validator_pin_drift", group="adversarial")
    candidate.write_bytes(original)

    before = snapshot(results)
    rc, out, calls = invoke("bundle")
    report, files = archive_report(archive)
    ok = (rc == 0 and "class=verified_complete" in out and report["bundle_class"] == "verified_complete"
          and report["files"] == 10 and report["neutral"] and report["manifest_exact"]
          and report["manifest_rows"] == 9 and report["sha256sum_rc"] == 0
          and all(files[k] == (results / k).read_bytes() for k in before)
          and snapshot(results) == before and not tmp_archive.exists())
    probe("valid_complete", ok, rc=rc, **report)
    saved = sha(archive)
    arm.unlink()
    before = snapshot(results)
    rc, out, calls = invoke("bundle")
    stale = archive.exists() and sha(archive) == saved
    probe("existing_archive_after_missing_arm", rc == 2 and stale and not tmp_archive.exists(),
          group="observation", rc=rc, previous_archive_preserved=stale, temp_exists=tmp_archive.exists())
    rc, out, calls = invoke("bundle-partial")
    report, files = archive_report(partial)
    ok = (rc == 0 and "class=partial_or_unverified" in out and report["bundle_class"] == "partial_or_unverified"
          and report["files"] == 9 and report["neutral"] and report["manifest_exact"]
          and report["manifest_rows"] == 8 and report["sha256sum_rc"] == 0
          and all(files[k] == (results / k).read_bytes() for k in before)
          and snapshot(results) == before and sha(archive) == saved)
    probe("six_arm_partial", ok, rc=rc, **report, previous_archive_preserved=sha(archive) == saved,
          originals_unchanged=snapshot(results) == before)

groups = {}
for category in ("required", "adversarial", "observation"):
    subset = [r for r in rows if r["group"] == category]
    groups[category] = dict(count=len(subset), passed=sum(r["passed"] for r in subset),
                            failed=[r["case"] for r in subset if not r["passed"]])
print(json.dumps(dict(review="COAT3B0-R2IMPL-1213", section="R5", groups=groups,
                      production_runs=0, real_scheduler_calls=0, source="synthetic", cases=rows),
                 ensure_ascii=False, indent=2))
