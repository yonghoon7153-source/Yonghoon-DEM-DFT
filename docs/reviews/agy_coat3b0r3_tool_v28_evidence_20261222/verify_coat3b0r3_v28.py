#!/usr/bin/env python3
"""Independent verification and counterexample script for COAT3B0R3-TOOL-V28-1222.

Read-only with respect to the repository (uses temporary directories only).
Zero MPM steps, zero gate-seed (s404) core integration, zero server access.
Required labels: DEVELOPMENT_DATA_ONLY, physics_result: false, stage3_go: false,
three_dimensional_go: false, posthoc_amendment: true, amendment_id: G3B0-R3-LA-C2,
r2: 3B0_R2_HOLD.
"""
from __future__ import annotations

import concurrent.futures
import hashlib
import json
import multiprocessing
import re
import subprocess
import sys
import tarfile
import tempfile
import unicodedata
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
if str(REPO / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "scripts"))

import scripts.coating_mpm_stage3b0_r3 as r3  # noqa: E402
import scripts.test_coating_mpm_stage3b0_r3 as t3  # noqa: E402

PY = sys.executable


def _sha256(rel: str) -> str:
    return hashlib.sha256((REPO / rel).read_bytes()).hexdigest()


def _md5(rel: str) -> str:
    return hashlib.md5((REPO / rel).read_bytes()).hexdigest()


def _run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PY, "-B", str(REPO / "scripts/coating_mpm_stage3b0_r3.py"), *args],
        cwd=str(REPO),
        capture_output=True,
        text=True,
    )


def _write_clean_suite(
    out_dir: Path,
    *,
    skip_last: bool = False,
    job_id: str = "100",
    pin: str | None = None,
    env_key_override: dict | None = None,
    arm0_started_only: bool = False,
    env_change_reason: str | None = None,
    attempt: int = 1,
    earlier_job_states: dict | None = None,
) -> dict:
    specs = r3.arm_specs()
    env = r3.env_record()
    if env_key_override is not None:
        env = dict(env)
        env["python_version"] = env_key_override["python_version"]
    vals = t3.s202_values()
    use_specs = specs[:-1] if skip_last else specs
    for idx, sp in enumerate(use_specs):
        aid = sp["arm_id"]
        at_dir = out_dir / aid / f"attempt_{attempt}"
        at_dir.mkdir(parents=True, exist_ok=True)
        w = r3.AttemptWriter(at_dir)
        if arm0_started_only and idx == 0:
            ek = env_key_override if env_key_override is not None else r3.env_key(env)
            p = pin if pin is not None else r3.code_pin()
            rr = r3.build_run_record(
                aid,
                attempt=attempt,
                cause="STARTED",
                env_key=ek,
                input_pin=p,
                job_id=job_id,
                env_change_reason=env_change_reason,
                earlier_job_states=earlier_job_states,
            )
            w.write(r3.RUN_RECORD_NAME, rr)
            continue
        att = t3._v2_att(r3, sp["tag"], attempt, vals=vals, env=env)
        rec = att["receipt"]
        rr = att["run_record"]
        if pin is not None:
            rec["input_pin"] = pin
            rr["input_pin"] = pin
        if env_key_override is not None:
            rec["env_key"] = dict(env_key_override)
            rr["env_key"] = dict(env_key_override)
        rr["job_id"] = job_id
        if env_change_reason is not None:
            rr["env_change_reason"] = env_change_reason
        if earlier_job_states is not None:
            rr["earlier_job_states"] = dict(earlier_job_states)
        w.write(r3.RUN_RECORD_NAME, {**rr, "cause": "STARTED", "exception": None})
        w.write(r3.RECEIPT_NAME, rec)
        w.write(r3.RUN_RECORD_NAME, rr)
        w.close()
    return vals


def _forkserver_dummy_target() -> str:
    return "ORIGINAL"


def _forkserver_dummy_caller(_x: int) -> str:
    return _forkserver_dummy_target()


def main() -> int:
    specs = r3.arm_specs()
    arm0, arm9 = specs[0], specs[-1]
    cur_pin = r3.code_pin()
    other_pin = "1" * 64
    cur_ek = r3.env_key(r3.env_record())
    other_ek = {**cur_ek, "python_version": "3.10.20"}

    # ------------------------------------------------------------------
    # 0. Environment & Fingerprints
    # ------------------------------------------------------------------
    print("=== [0] ENVIRONMENT & FINGERPRINTS ===")
    print(f"python={sys.version.split()[0]} numpy={r3.np.__version__} unicode={unicodedata.unidata_version} mp_start_method={multiprocessing.get_start_method()}")
    for rel in (
        "scripts/coating_mpm_stage3b0_r3.py",
        "docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh",
        "docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt",
        "scripts/test_coating_mpm_stage3b0_r3.py",
        "docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md",
        "docs/reviews/coating_stage3b0_r3_registration_addendum_v25_20261221.md",
        "docs/reviews/coating_stage3b0_r3_registration_addendum_v27_20261222.md",
    ):
        extra = f" md5={_md5(rel)}" if rel.endswith("r3_run.sh") else ""
        print(f"FILE {rel} sha256={_sha256(rel)}{extra}")

    blk = subprocess.run(
        [PY, "-B", str(REPO / "scripts/make_coating_stage3b0_r3_block.py"), "--check"],
        cwd=str(REPO),
        capture_output=True,
        text=True,
    )
    print(f"BLOCK_CHECK rc={blk.returncode} out={blk.stdout.strip()}")

    f17_lines = (REPO / "docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/frozen17_v28.txt").read_text(encoding="utf-8").splitlines()
    f17_ok, f17_bad = 0, []
    for ln in f17_lines:
        m = re.match(r"^SAME\s+[0-9a-f]{40}\s+sha256:([0-9a-f]{16})\s+(\S+)", ln)
        if m:
            pref, rel = m.group(1), m.group(2)
            got = _sha256(rel)
            if got.startswith(pref):
                f17_ok += 1
            else:
                f17_bad.append(rel)
    print(f"FROZEN17_PLUS_V25 matched={f17_ok}/18 bad={f17_bad}")

    # ------------------------------------------------------------------
    # 1. Q1 Closure Checks
    # ------------------------------------------------------------------
    print("\n=== [1] Q1 CLOSURE CHECKS ===")
    # 1.1 Post-write tamper 32/32 (R3V6C-P101,P103-P106, R3V6A-P101-P104)
    nine_total = nine_stopped = 0
    for _fid, _label, suite, edits, _v26 in t3._v27_nine(r3):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            out = root / "out"
            t3._v2_write(r3, out, suite)
            t3._v27_apply(r3, out, edits)
            summ = r3.make_summary(out, wall_s=0)
            vrc = t3._v27_cli(r3, "--verify-out", "--out", str(out))[0]
            brc = r3.make_bundle(out_dir=out, run_dir=root, dest=root / "b.tgz", partial=False, extra_paths=[], deny_tokens=[])[0]
            aid = r3.spec_by_tag()[edits[0][0]]["arm_id"]
            fin = r3.resolve_suite(r3.load_out(out))["per_arm"][aid]
            nine_total += 1
            if summ["verdict"] == r3.VERDICT_TECH and fin["class"] == r3.CLASS_TECH_TOOL and vrc == 2 and brc == 2:
                nine_stopped += 1
    print(f"Q1_NINE_EDITS stopped={nine_stopped}/{nine_total}")

    # 1.2 R3V6A-P203: module_code_names vs compile() on all 15 locked core files
    def _real_co_names(path: Path) -> set[str]:
        co = compile(path.read_text(encoding="utf-8"), str(path), "exec", dont_inherit=True)
        names: set[str] = set()
        stack = [co]
        while stack:
            c = stack.pop()
            names.add(c.co_name)
            for const in c.co_consts:
                if isinstance(const, type(co)):
                    stack.append(const)
        return names

    ann_files = []
    missing_names = {}
    for rel in sorted(r3.LOCKED_CORE_FILES):
        got = r3.module_code_names(rel)
        real = _real_co_names(REPO / rel)
        if "__annotate__" in real:
            ann_files.append(rel)
        diff = sorted(real - got)
        if diff:
            missing_names[rel] = diff
    print(f"Q1_P203_MODULE_CODE_NAMES locked_files={len(r3.LOCKED_CORE_FILES)} annotated_with_dunder={len(ann_files)} missing={missing_names}")

    # 1.3 R3V6A-P301: _name_form
    nf_cases = ["ValueError", "_ok1", "None", "True", "False", "class", "def", "a\u200cb", "a\u200db", "a\u200bb", "Value Error", "123"]
    nf_res = {c: r3._name_form(c) for c in nf_cases}
    print(f"Q1_P301_NAME_FORM results={nf_res}")

    # 1.4 R3V27-P101: open_end=True (receipt landed, run_record ending cut at STARTED)
    with tempfile.TemporaryDirectory() as td:
        run_d = Path(td) / "run"
        out = run_d / "out"
        run_d.mkdir()
        vals = _write_clean_suite(out, skip_last=True, job_id="100")
        at_dir = out / arm9["arm_id"] / "attempt_1"
        at_dir.mkdir(parents=True)
        w = r3.AttemptWriter(at_dir)
        att9 = t3._v2_att(r3, arm9["tag"], 1, vals=vals, env=r3.env_record())
        w.write(r3.RUN_RECORD_NAME, {**att9["run_record"], "cause": "STARTED", "exception": None, "job_id": "100"})
        w.write(r3.RECEIPT_NAME, att9["receipt"])
        (out / r3.ACCOUNTING_NAME).write_text("100 COMPLETED\n", encoding="utf-8")
        r3.make_summary(out, wall_s=0)
        ev = r3.evaluate_r3(r3.load_out(out), accounting=r3.load_accounting(out))
        vo = _run_cli("--verify-out", "--out", str(out))
        bf_rc, bf_msg = r3.make_bundle(out_dir=out, run_dir=run_d, dest=run_d / "full.tgz", partial=False, extra_paths=[], deny_tokens=[])
        print(f"Q1_R3V27_P101_OPEN_END verdict={ev['verdict']} note={ev['arms'][arm9['arm_id']].get('record_note')} verify_rc={vo.returncode} bundle_rc={bf_rc} bundle_tag={bf_msg.split()[0]}")

    # 1.5a CA27-06: old pin [TECH_TOOL, FAIL] -> new pin OK stays CLOSED_TECH_HOLD
    with tempfile.TemporaryDirectory() as td:
        run_d = Path(td) / "run"
        out = run_d / "out"
        run_d.mkdir()
        vals = t3.s202_values()
        old_env = dict(r3.env_record())
        tt1 = t3._v2_att(r3, "R1", 1, vals=vals, env=old_env)
        tt1["receipt"]["physics_result"] = True
        fl2 = t3._v24_fail(r3, "R1", 2, vals=vals, env=old_env)
        for a in (tt1, fl2):
            t3._make_old_pin(r3, a["receipt"], a["run_record"])
        ok3 = t3._v2_att(r3, "R1", 3, vals=vals, env=old_env)
        suite_c6 = {t: [t3._v2_att(r3, t, 1, vals=vals, env=old_env)] for t in t3.TAGS if t != "R1"}
        suite_c6["R1"] = [tt1, fl2, ok3]
        t3._v2_write(r3, out, suite_c6)
        ev_c6 = r3.evaluate_r3(r3.load_out(out))
        r3.make_summary(out, wall_s=0)
        bf_c6, _ = r3.make_bundle(out_dir=out, run_dir=run_d, dest=run_d / "c6.tgz", partial=False, extra_paths=[], deny_tokens=[])
        print(f"Q1_CA27_06_PIN_CLOSE verdict={ev_c6['verdict']} r1_reason={ev_c6['arms'][arm0['arm_id']]['reasons'][0]} bundle_rc={bf_c6}")

    # 1.5b CA27-07: missing summary -> formal bundle auto-rewrites; --rewrite-summary preserves .old_1
    with tempfile.TemporaryDirectory() as td:
        run_d = Path(td) / "run"
        out = run_d / "out"
        run_d.mkdir()
        _write_clean_suite(out, job_id="100")
        (out / r3.ACCOUNTING_NAME).write_text("100 COMPLETED\n", encoding="utf-8")
        bf_rc, bf_msg = r3.make_bundle(out_dir=out, run_dir=run_d, dest=run_d / "full.tgz", partial=False, extra_paths=[], deny_tokens=[])
        rw = _run_cli("--rewrite-summary", "--out", str(out))
        print(f"Q1_CA27_07_SUMMARY auto_bundle_rc={bf_rc} has_written_again={'summary_written_again=yes' in bf_msg} rewrite_rc={rw.returncode} rewrite_out={rw.stdout.strip()} old1_exists={(out / 'r3_summary.json.old_1').is_file()}")

    # 1.6 CA27-13: run_smoke refuses seed=404 before touching engine; honest_sets.py uses control seeds only
    class _SentinelEngine:
        def __getattr__(self, name: str):
            raise AssertionError(f"engine touched: {name}")

    try:
        r3.run_smoke(_SentinelEngine(), cells=12, seed=404, phases=[("PINCH", 1, 1e-6, 0.0, -1.0)], y_blade0=0.0, y_b_end_snap=None)
        smoke_404 = "UNEXPECTED_OK"
    except ValueError as exc:
        smoke_404 = f"ValueError:{exc}"
    hs_txt = (REPO / "docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/honest_sets.py").read_text(encoding="utf-8")
    print(f"Q1_CA27_13_RUN_SMOKE_404={smoke_404} honest_sets_has_control_assert={'assert seed in (101, 202)' in hs_txt}")

    # ------------------------------------------------------------------
    # 2. NEW P1 — R3V8A-P101: first_run_refusal / rerun_allowed / --run Hash-Check Bypass
    # ------------------------------------------------------------------
    print("\n=== [2] NEW P1 (R3V8A-P101): first_run_refusal HASH-CHECK BYPASS ===")
    # 2A: Launch job 100 STILL RUNNING; edit run_record.json (hash notes untouched!) -> job_id="999" (COMPLETED)
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "out"
        for sp in specs[:-1]:
            at_dir = out / sp["arm_id"] / "attempt_1"
            at_dir.mkdir(parents=True)
            w = r3.AttemptWriter(at_dir)
            w.write(r3.RUN_RECORD_NAME, r3.build_run_record(sp["arm_id"], attempt=1, cause="STARTED", env_key=cur_ek, input_pin=cur_pin, job_id="100"))
        (out / r3.ACCOUNTING_NAME).write_text("999 COMPLETED\n", encoding="utf-8")
        p0 = _run_cli("--rerun-check", "--arm", arm9["arm_id"], "--out", str(out))
        for sp in specs[:-1]:
            rr_p = out / sp["arm_id"] / "attempt_1" / r3.RUN_RECORD_NAME
            obj = json.loads(rr_p.read_text(encoding="utf-8"))
            obj["job_id"] = "999"
            rr_p.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")
        inp = r3.load_out(out)
        faults = sum(len(r3._record_faults(a)) for atts in inp.values() for a in atts)
        p1 = _run_cli("--rerun-check", "--arm", arm9["arm_id"], "--out", str(out))
        probs = r3.run_attempt_problems(inp, [arm9], 1, None, accounting=r3.load_accounting(out))
        ev = r3.evaluate_r3(inp, accounting=r3.load_accounting(out))
        print(f"P101_2A_RUNNING_LAUNCH before_rc={p0.returncode} before_out={p0.stdout.strip().split()[0]} -> after_rc={p1.returncode} after_out={p1.stdout.strip()!r} faults={faults} run_probs={probs} eval={ev['verdict']}")

    # 2B-1: Delete run_record.json after 2 writes (RECORD_MISSING_AFTER_WRITE) on running arm0
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "out"
        for sp, jid, done in ((specs[0], "100", False), (specs[1], "200", True)):
            at_dir = out / sp["arm_id"] / "attempt_1"
            at_dir.mkdir(parents=True)
            w = r3.AttemptWriter(at_dir)
            rr_s = r3.build_run_record(sp["arm_id"], attempt=1, cause="STARTED", env_key=cur_ek, input_pin=cur_pin, job_id=jid)
            w.write(r3.RUN_RECORD_NAME, rr_s)
            if done:
                att = t3._v2_att(r3, sp["tag"], 1, vals=t3.s202_values(), env=r3.env_record())
                att["run_record"]["job_id"] = jid
                w.write(r3.RECEIPT_NAME, att["receipt"])
                w.write(r3.RUN_RECORD_NAME, att["run_record"])
                w.close()
            else:
                # second write (e.g. finished run_record or closed attempt) -> deleting run_record triggers RECORD_MISSING_AFTER_WRITE
                w.write(r3.RUN_RECORD_NAME, rr_s)
                w.close()
        (out / r3.ACCOUNTING_NAME).write_text("200 COMPLETED\n", encoding="utf-8")
        p0 = _run_cli("--rerun-check", "--arm", arm9["arm_id"], "--out", str(out))
        (out / specs[0]["arm_id"] / "attempt_1" / r3.RUN_RECORD_NAME).unlink()
        inp = r3.load_out(out)
        p1 = _run_cli("--rerun-check", "--arm", arm9["arm_id"], "--out", str(out))
        probs = r3.run_attempt_problems(inp, [arm9], 1, None, accounting=r3.load_accounting(out))
        print(f"P101_2B1_CLOSED_DELETE_RR before_rc={p0.returncode} -> after_rc={p1.returncode} after_out={p1.stdout.strip()!r} arm0_faults={r3._record_faults(inp[specs[0]['arm_id']][0])} run_probs={probs}")

    # 2B-2: Delete run_record.json on unclosed running STARTED arm0 (record_binding faults=[] cut, launch_runs silently drops arm0)
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "out"
        for sp, jid, done in ((specs[0], "100", False), (specs[1], "200", True)):
            at_dir = out / sp["arm_id"] / "attempt_1"
            at_dir.mkdir(parents=True)
            w = r3.AttemptWriter(at_dir)
            w.write(r3.RUN_RECORD_NAME, r3.build_run_record(sp["arm_id"], attempt=1, cause="STARTED", env_key=cur_ek, input_pin=cur_pin, job_id=jid))
            if done:
                att = t3._v2_att(r3, sp["tag"], 1, vals=t3.s202_values(), env=r3.env_record())
                att["run_record"]["job_id"] = jid
                w.write(r3.RECEIPT_NAME, att["receipt"])
                w.write(r3.RUN_RECORD_NAME, att["run_record"])
                w.close()
        (out / r3.ACCOUNTING_NAME).write_text("200 COMPLETED\n", encoding="utf-8")
        p0 = _run_cli("--rerun-check", "--arm", arm9["arm_id"], "--out", str(out))
        (out / specs[0]["arm_id"] / "attempt_1" / r3.RUN_RECORD_NAME).unlink()
        inp = r3.load_out(out)
        p1 = _run_cli("--rerun-check", "--arm", arm9["arm_id"], "--out", str(out))
        probs = r3.run_attempt_problems(inp, [arm9], 1, None, accounting=r3.load_accounting(out))
        print(f"P101_2B2_UNCLOSED_DELETE_RR before_rc={p0.returncode} -> after_rc={p1.returncode} after_out={p1.stdout.strip()!r} arm0_faults={r3._record_faults(inp[specs[0]['arm_id']][0])} run_probs={probs}")

    # 2C: Old pin + wrong software env + env_change_reason tampered -> E2E r3_run.sh rerun submits sbatch!
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        fake = t3._FakeSlurm(td)
        run = td / "run"
        run.mkdir()
        (run / ".s3r3_stage_marker").write_text(t3.REGISTRATION + "\n", encoding="utf-8")
        (run / "jobid.txt").write_text("999123\n", encoding="utf-8")
        (run / "launched.txt").write_text("all\n", encoding="utf-8")
        fake.set("jrc", "1")
        t3._mkexe(fake.bin / "sacct", 'echo "COMPLETED|"\nexit 0\n')
        out = run / "out"
        _write_clean_suite(out, skip_last=True, job_id="999123", pin=other_pin, env_key_override=other_ek, env_change_reason="env_up")
        env = t3._renv(td, fake, run)
        cmd = ("rerun", "--arm", arm9["arm_id"], "--confirm-first-author-go", "--confirm-dft-notified")
        sh0 = t3._rsh(env, *cmd)
        # Post-write tamper ONLY run_record.json & arm_receipt.json (hash notes untouched!)
        for sp in specs[:-1]:
            for fn in (r3.RUN_RECORD_NAME, r3.RECEIPT_NAME):
                fp = out / sp["arm_id"] / "attempt_1" / fn
                obj = json.loads(fp.read_text(encoding="utf-8"))
                obj["input_pin"] = cur_pin
                obj["env_key"] = cur_ek
                if "env_change_reason" in obj:
                    obj["env_change_reason"] = None
                fp.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")
        sh1 = t3._rsh(env, *cmd)
        acc_f = run / f"rerun_{arm9['arm_id']}_attempt_1.accounting.txt"
        inp = r3.load_out(out)
        faults = sum(len(r3._record_faults(a)) for atts in inp.values() for a in atts)
        probs = r3.run_attempt_problems(inp, [arm9], 1, None, accounting=r3.load_accounting(out, acc_f))
        sbatch_n = len(fake.sbatch_log.read_text(encoding="utf-8").splitlines()) if fake.sbatch_log.is_file() else 0
        print(f"P101_2C_E2E_RUNNER before_rc={sh0.returncode} -> after_rc={sh1.returncode} after_line={sh1.stdout.strip().splitlines()[-1]!r} faults={faults} sbatch_calls={sbatch_n} run_probs={probs}")

    # 2D: Deleted hash note on arm0 -> RECORD_HASH_ABSENT, yet --rerun-check(arm9) & --run allow
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "out"
        _write_clean_suite(out, skip_last=True, job_id="100")
        (out / r3.ACCOUNTING_NAME).write_text("100 COMPLETED\n", encoding="utf-8")
        r3.record_hashes_path(out / arm0["arm_id"] / "attempt_1").unlink()
        inp = r3.load_out(out)
        p1 = _run_cli("--rerun-check", "--arm", arm9["arm_id"], "--out", str(out))
        probs = r3.run_attempt_problems(inp, [arm9], 1, None, accounting=r3.load_accounting(out))
        print(f"P101_2D_HASH_ABSENT cli_rc={p1.returncode} cli_out={p1.stdout.strip()!r} arm0_faults={r3._record_faults(inp[arm0['arm_id']][0])} run_probs={probs}")

    # 2E: Corrupt JSON on old-pin arm0 -> _att_pin=None & _att_key=None skipped by L4471/L4474
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "out"
        for sp, pin_v, ek_v in ((specs[0], other_pin, other_ek), (specs[1], cur_pin, cur_ek)):
            at_dir = out / sp["arm_id"] / "attempt_1"
            at_dir.mkdir(parents=True)
            w = r3.AttemptWriter(at_dir)
            w.write(r3.RUN_RECORD_NAME, r3.build_run_record(sp["arm_id"], attempt=1, cause="NORMAL", env_key=ek_v, input_pin=pin_v, job_id="100"))
            w.close()
        (out / r3.ACCOUNTING_NAME).write_text("100 COMPLETED\n", encoding="utf-8")
        p0 = _run_cli("--rerun-check", "--arm", arm9["arm_id"], "--out", str(out))
        (out / specs[0]["arm_id"] / "attempt_1" / r3.RUN_RECORD_NAME).write_text("{corrupt", encoding="utf-8")
        p1 = _run_cli("--rerun-check", "--arm", arm9["arm_id"], "--out", str(out))
        print(f"P101_2E_CORRUPT_OLD_PIN before_rc={p0.returncode} -> after_rc={p1.returncode} after_out={p1.stdout.strip()!r}")

    # 2F: UNEXPECTED_ARM_FOLDER only (0 registered arms started!)
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "out"
        at_dir = out / "UNREGISTERED_FAKE_ARM" / "attempt_1"
        at_dir.mkdir(parents=True)
        w = r3.AttemptWriter(at_dir)
        w.write(r3.RUN_RECORD_NAME, r3.build_run_record("UNREGISTERED_FAKE_ARM", attempt=1, cause="NORMAL", env_key=cur_ek, input_pin=cur_pin, job_id="100"))
        w.close()
        (out / r3.ACCOUNTING_NAME).write_text("100 COMPLETED\n", encoding="utf-8")
        p1 = _run_cli("--rerun-check", "--arm", arm9["arm_id"], "--out", str(out))
        probs = r3.run_attempt_problems(r3.load_out(out), [arm9], 1, None, accounting=r3.load_accounting(out))
        print(f"P101_2F_UNEXPECTED_FOLDER_ONLY cli_rc={p1.returncode} cli_out={p1.stdout.strip()!r} run_probs={probs}")

    # ------------------------------------------------------------------
    # 3. NEW P1 — R3V8A-P102: Python 3.14+ forkserver in official attack_replay.sh (a4)
    # ------------------------------------------------------------------
    print("\n=== [3] NEW P1 (R3V8A-P102): attack_replay.sh (a4) forkserver s404 RISK ===")
    # 3A: Pure-Python proof (0 MPM steps) that ProcessPoolExecutor drops mock.patch under forkserver
    with mock.patch.object(sys.modules[__name__], "_forkserver_dummy_target", lambda: "MOCKED"):
        parent_val = _forkserver_dummy_caller(0)
        with concurrent.futures.ProcessPoolExecutor(max_workers=2) as ex:
            worker_vals = list(ex.map(_forkserver_dummy_caller, [0, 1]))
    print(f"P102_FORKSERVER_MOCK_DROP start_method={multiprocessing.get_start_method()} parent={parent_val} workers={worker_vals}")

    # 3B: Static verification of attack_replay.sh -> a4_rerunenv_guard_accounting.py -> --workers 9 without workers=1 guard
    ar_txt = (REPO / "docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/attack_replay.sh").read_text(encoding="utf-8")
    a4_txt = (REPO / "docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/cx/a4_rerunenv_guard_accounting.py").read_text(encoding="utf-8")
    r3_txt = (REPO / "scripts/coating_mpm_stage3b0_r3.py").read_text(encoding="utf-8")
    t3_txt = (REPO / "scripts/test_coating_mpm_stage3b0_r3.py").read_text(encoding="utf-8")
    print(
        f"P102_STATIC attack_replay_runs_a4={'a4_rerunenv_guard_accounting' in ar_txt} "
        f"a4_rewrites_workers={'--workers' in a4_txt} "
        f"a4_uses_fake_arm={'fake_arm(' in a4_txt} "
        f"driver_uses_default_pool={'ProcessPoolExecutor(max_workers=w)' in r3_txt} "
        f"test_v28_job_forces_w1={'argv[argv.index(\"--workers\") + 1] = \"1\"' in t3_txt}"
    )

    # ------------------------------------------------------------------
    # 4. Q3 Complete Reading-Path Matrix (existing arm tamper vs absent arm tamper)
    # ------------------------------------------------------------------
    print("\n=== [4] Q3 READING-PATH MATRIX (9-ARM 1-BYTE TAMPER) ===")
    with tempfile.TemporaryDirectory() as td:
        run_d = Path(td) / "run"
        out = run_d / "out"
        run_d.mkdir()
        _write_clean_suite(out, job_id="100")
        (out / r3.ACCOUNTING_NAME).write_text("100 COMPLETED\n", encoding="utf-8")
        r3.make_summary(out, wall_s=0)
        ev0 = r3.evaluate_r3(r3.load_out(out), accounting=r3.load_accounting(out))
        rp = out / arm0["arm_id"] / "attempt_1" / r3.RECEIPT_NAME
        rp.write_bytes(rp.read_bytes() + b" ")
        ev1 = json.loads(_run_cli("--evaluate-only", "--out", str(out)).stdout)
        vo1 = _run_cli("--verify-out", "--out", str(out))
        rr1 = _run_cli("--rerun-check", "--arm", arm0["arm_id"], "--out", str(out))
        ec1 = _run_cli("--env-change-check", "--out", str(out))
        rw1 = _run_cli("--rewrite-summary", "--out", str(out))
        bf_rc, bf_msg = r3.make_bundle(out_dir=out, run_dir=run_d, dest=run_d / "full.tgz", partial=False, extra_paths=[], deny_tokens=[])
        bp_rc, bp_msg = r3.make_bundle(out_dir=out, run_dir=run_d, dest=run_d / "part.tgz", partial=True, extra_paths=[], deny_tokens=[])
        pr1 = r3.run_attempt_problems(r3.load_out(out), [arm0], 2, None, accounting=r3.load_accounting(out))
        print(f"Q3_CLEAN_BASELINE={ev0['verdict']}")
        print(f"  evaluate-only:     verdict={ev1['verdict']} arm0={ev1['arms'][arm0['arm_id']]['reasons'][0]}")
        print(f"  verify-out:        rc={vo1.returncode} pass={json.loads(vo1.stdout)['pass']}")
        print(f"  rerun-check(arm0): rc={rr1.returncode} out={rr1.stdout.strip()}")
        print(f"  env-change-check:  rc={ec1.returncode} token={ec1.stdout.strip().split()[0]}")
        print(f"  rewrite-summary:   rc={rw1.returncode} new_verdict={json.loads((out / r3.SUMMARY_NAME).read_text())['verdict']}")
        print(f"  bundle-full:       rc={bf_rc} tag={bf_msg.split()[0]}")
        print(f"  bundle-partial:    rc={bp_rc} tag={bp_msg.split()[0]} faults_tok={[t for t in bp_msg.split() if t.startswith('record_faults=')][0]}")
        print(f"  run-guard(arm0):   probs={pr1}")

    # ------------------------------------------------------------------
    # 5. NEW P2 / P3 Findings
    # ------------------------------------------------------------------
    print("\n=== [5] NEW P2 / P3 FINDINGS ===")
    # 5.1 R3V8A-P201 (P2): load_out propagates earlier_job_states from tampered attempt_2
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "out"
        _write_clean_suite(out, job_id="100", arm0_started_only=True)
        _write_clean_suite(out, job_id="200", env_key_override=other_ek, env_change_reason="env_up", attempt=2)
        (out / r3.ACCOUNTING_NAME).write_text("100 COMPLETED\n200 COMPLETED\n", encoding="utf-8")
        ev_b = r3.evaluate_r3(r3.load_out(out), accounting=r3.load_accounting(out))
        rr2_p = out / arm0["arm_id"] / "attempt_2" / r3.RUN_RECORD_NAME
        rr2 = json.loads(rr2_p.read_text(encoding="utf-8"))
        rr2["earlier_job_states"] = {"100": "TIMEOUT"}
        rr2_p.write_text(json.dumps(rr2, indent=2) + "\n", encoding="utf-8")
        ev_a = r3.evaluate_r3(r3.load_out(out), accounting=r3.load_accounting(out))
        print(
            f"P201_TAMPERED_EARLIER_STATES before_eligible={ev_b['environment_change']['eligible']} "
            f"before_err={ev_b['environment_change'].get('errors')} -> "
            f"after_eligible={ev_a['environment_change']['eligible']} "
            f"after_old_r1_class={ev_a['environment_change']['old_run'][arm0['arm_id']]['class']} "
            f"after_verdict={ev_a['verdict']}"
        )

    # 5.2 R3V8A-P202 (P2): --verify-out crashes with uncaught JSONDecodeError on corrupt r3_summary.json
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "out"
        _write_clean_suite(out, job_id="100")
        (out / r3.SUMMARY_NAME).write_text("{truncated json", encoding="utf-8")
        p = _run_cli("--verify-out", "--out", str(out))
        err_last = p.stderr.strip().splitlines()[-1] if p.stderr.strip() else ""
        print(f"P202_VERIFY_OUT_CORRUPT_SUMMARY rc={p.returncode} stdout_empty={p.stdout == ''} err_type={err_last.split(':', 1)[0]}")

    # 5.3 R3V8A-P203 (P2): make_bundle(partial=True) omits empty attempt_1/ (SIGKILL during start)
    with tempfile.TemporaryDirectory() as td:
        run_d = Path(td) / "run"
        out = run_d / "out"
        run_d.mkdir()
        _write_clean_suite(out, skip_last=True, job_id="100")
        (out / arm9["arm_id"] / "attempt_1").mkdir(parents=True)
        (out / r3.ACCOUNTING_NAME).write_text("100 COMPLETED\n", encoding="utf-8")
        srv_ev = r3.evaluate_r3(r3.load_out(out), accounting=r3.load_accounting(out))
        srv_rr = r3.rerun_allowed(r3.load_out(out), arm9["arm_id"], accounting=r3.load_accounting(out))
        dest = run_d / "partial.tgz"
        bp_rc, _ = r3.make_bundle(out_dir=out, run_dir=run_d, dest=dest, partial=True, extra_paths=[], deny_tokens=[])
        unp = Path(td) / "unpacked"
        unp.mkdir()
        with tarfile.open(dest, "r:gz") as tf:
            tf.extractall(unp)
        unp_ev = r3.evaluate_r3(r3.load_out(unp), accounting=r3.load_accounting(unp))
        unp_rr = r3.rerun_allowed(r3.load_out(unp), arm9["arm_id"], accounting=r3.load_accounting(unp))
        print(
            f"P203_PARTIAL_EMPTY_DIR bundle_rc={bp_rc} "
            f"server_reason={srv_ev['arms'][arm9['arm_id']]['reasons'][-1]} server_rerun={srv_rr['allowed']} "
            f"unpacked_reason={unp_ev['arms'][arm9['arm_id']]['reasons'][0]} unpacked_rerun={unp_rr['allowed']}"
        )

    # 5.4 R3V8A-P301 (P3): r3_run.sh L624-625 prints (rc=0) on RERUN_REFUSED because head -n 1 masks rc
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        fake = t3._FakeSlurm(td)
        run = td / "run"
        run.mkdir()
        (run / ".s3r3_stage_marker").write_text(t3.REGISTRATION + "\n", encoding="utf-8")
        (run / "jobid.txt").write_text("999123\n", encoding="utf-8")
        fake.set("jrc", "1")
        t3._mkexe(fake.bin / "sacct", 'echo "COMPLETED|"\nexit 0\n')
        _write_clean_suite(run / "out", job_id="999123")
        p = t3._rsh(t3._renv(td, fake, run), "rerun", "--arm", arm0["arm_id"], "--confirm-first-author-go", "--confirm-dft-notified")
        last_line = p.stdout.strip().splitlines()[-1]
        print(f"P301_RERUN_PIPE_RC runner_rc={p.returncode} prints_rc_zero={'(rc=0)' in last_line}")

    # ------------------------------------------------------------------
    # 6. Q4 Registration Draft Line Numbers Cited in Addendum v27
    # ------------------------------------------------------------------
    print("\n=== [6] Q4 ADDENDUM V27 REGISTRATION LINE VERIFICATION ===")
    reg_lines = (REPO / "docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md").read_text(encoding="utf-8").splitlines()
    checks = {
        336: "표에 없는 사유 = TECH-도구",
        341: "같은 입력 · 같은 환경",
        342: "TECH-도구",
        343: "TECH-자원",
        346: "실행 기록으로 중단 원인",
        350: "독립 기록 훼손",
        351: "예외 귀속",
        357: "시도 한도",
        363: "환경을 바꿔 아홉 팔",
        368: "열쇠 = Python",
    }
    q4_ok = 0
    for ln, needle in checks.items():
        hit = needle in reg_lines[ln - 1]
        q4_ok += int(hit)
        print(f"  L{ln} match={hit} needle={needle!r}")
    print(f"Q4_LINES_MATCHED={q4_ok}/{len(checks)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
