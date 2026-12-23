#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_coat3b0r3_v291.py of the Antigravity verdict (docs/reviews/agy_coat3b0r3_tool_v291_evidence_20261222/) for v2.9.3.
Changed, three places: CA29-01 (its line gets the last word --line-end), CA29-05 / 07 (the undo of a start is asked with the worker's own
folder instead of None / True: an empty folder without a mark, a folder of another worker, the worker's own folder), R3V291A-P201 (a)
(it also says whether the batch file that was submitted is the stale one).  Python 3.12 or newer.

Deterministic read-only adversarial verification for COAT3B0R3-TOOL-V291-1222.

Synthetic records, stand-in arm (_v27_arm, explicit fork), and fake Slurm only.
Zero MPM steps, zero s404 integration, zero real batch execution, zero server
access, zero forbidden paths, zero non-deterministic timestamps or temp paths.
"""
from __future__ import annotations

import contextlib
import copy
import errno
import hashlib
import io
import json
import multiprocessing
import os
import shlex
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(REPO / "scripts"))

import coating_mpm_stage3a as cm
import coating_mpm_stage3b_r2 as r2
import coating_mpm_stage3b0_r3 as drv
import test_coating_mpm_stage3b0_r3 as T


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def mk_v29_folder(root: Path, suite: dict | None) -> tuple:
    root.mkdir(parents=True, exist_ok=True)
    return T._v29_folder(drv, root, suite)


def cli(*argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = drv.main(list(argv))
    return int(rc), out.getvalue(), err.getvalue()


def main() -> int:
    print("=== [SECTION 1] Target Fingerprints, Block Check, and Frozen Assets ===")
    targets = (
        "scripts/coating_mpm_stage3b0_r3.py",
        "docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh",
        "docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt",
        "scripts/test_coating_mpm_stage3b0_r3.py",
        "docs/reviews/coating_stage3b0_r3_registration_addendum_v27_20261222.md",
        "docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md",
        "docs/reviews/coating_stage3b0_r3_registration_addendum_v25_20261221.md",
    )
    nl = b"\n"
    for rel in targets:
        raw = (REPO / rel).read_bytes()
        print(f"  {rel}: lines={raw.count(nl)} bytes={len(raw)} sha256={sha256_bytes(raw)}")

    rsh_md5 = hashlib.md5((REPO / "docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh").read_bytes()).hexdigest()
    blk = subprocess.run(
        [sys.executable, "-B", str(REPO / "scripts/make_coating_stage3b0_r3_block.py"), "--check"],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    locks_ok, lock_errs = r2._verify_locked_upstream_hashes(REPO)
    frozen_ok, frozen_errs = drv.verify_frozen_pins(REPO)
    print(f"  r3_run.sh_md5={rsh_md5} block_check_rc={blk.returncode} block_check_out={blk.stdout.strip()}")
    print(f"  locked_upstream_ok={locks_ok} errs={len(lock_errs)} frozen_pins_ok={frozen_ok} errs={len(frozen_errs)}")

    specs = drv.spec_by_tag()
    aid = {t: specs[t]["arm_id"] for t in T.TAGS}
    vals = T.s202_values()
    cur_env = drv.env_record()
    cur_code = drv.code_sha256_record()
    cur_pin = drv.code_pin()
    old_env = copy.deepcopy(T._V2_OLD_ENV)
    new_env = copy.deepcopy(T._V2_NEW_ENV)
    r9 = aid["R9"]
    r1 = aid["R1"]
    rest8 = [t for t in T.TAGS if t != "R9"]

    def fast_done(tags, *, env=None, job: str = "600001") -> dict:
        with mock.patch.object(drv, "code_sha256_record", lambda *_a, **_kw: copy.deepcopy(cur_code)), \
                mock.patch.object(drv, "code_pin", lambda *_a, **_kw: cur_pin):
            return T._v28_done(drv, tags, env=env if env is not None else cur_env, job=job, vals=vals)

    def fast_cut(tags, *, env=None, job: str = "600001") -> dict:
        with mock.patch.object(drv, "code_pin", lambda *_a, **_kw: cur_pin):
            return T._v28_cut(drv, tags, env=env if env is not None else cur_env, job=job)

    def fast_make_receipt(tag: str, *, attempt: int = 1, env=None) -> dict:
        with mock.patch.object(drv, "code_sha256_record", lambda *_a, **_kw: copy.deepcopy(cur_code)), \
                mock.patch.object(drv, "code_pin", lambda *_a, **_kw: cur_pin):
            return T.make_receipt(drv, tag, vals=vals[tag], attempt=attempt, env=env if env is not None else cur_env)

    print("\n=== [SECTION 2] Q1 Direct Closure Verification (agy v2.8: R3V8A-P101..P301) ===")

    # R3V8A-P101: all 7 counterexamples from v2.8 now blocked
    with tempfile.TemporaryDirectory() as td_s:
        td = Path(td_s)

        # 2A: running launch (job 100), edited job_id -> 999 (hash untouched)
        o2a = td / "p101_2a"
        T._v2_write(drv, o2a, fast_cut(rest8, env=cur_env, job="100"))
        for t in rest8:
            rr_p = o2a / aid[t] / "attempt_1" / drv.RUN_RECORD_NAME
            obj = json.loads(rr_p.read_text(encoding="utf-8"))
            obj["job_id"] = "999"
            rr_p.write_text(json.dumps(obj) + "\n", encoding="utf-8")
        ref_2a = drv.first_run_refusal(drv.load_out(o2a), accounting={"999": "COMPLETED"})
        probs_2a = drv.run_attempt_problems(drv.load_out(o2a), [specs["R9"]], 1, None, accounting={"999": "COMPLETED"})

        # 2B1: closed arm0 run_record deleted
        o2b1 = td / "p101_2b1"
        T._v2_write(drv, o2b1, {
            "R1": [{"attempt": 1, "receipt": fast_make_receipt("R1", attempt=1, env=cur_env),
                    "run_record": T.run_record(drv, "R1", env=cur_env, cause="COMPLETE", job_id="100", pin=cur_pin)}],
            "R2": [{"attempt": 1, "receipt": fast_make_receipt("R2", attempt=1, env=cur_env),
                    "run_record": T.run_record(drv, "R2", env=cur_env, cause="COMPLETE", job_id="200", pin=cur_pin)}],
        })
        (o2b1 / r1 / "attempt_1" / drv.RUN_RECORD_NAME).unlink()
        ref_2b1 = drv.first_run_refusal(drv.load_out(o2b1), accounting={"200": "COMPLETED"})

        # 2B2: unclosed STARTED arm0 run_record deleted (faults=[], run_record=None)
        o2b2 = td / "p101_2b2"
        at_r1 = o2b2 / r1 / "attempt_1"
        at_r1.mkdir(parents=True)
        w1 = drv.AttemptWriter(at_r1)
        w1.write(drv.RUN_RECORD_NAME, T.run_record(drv, "R1", env=cur_env, cause="STARTED", job_id="100", pin=cur_pin))
        (at_r1 / drv.RUN_RECORD_NAME).unlink()
        T._v2_write(drv, o2b2, {
            "R2": [{"attempt": 1, "receipt": fast_make_receipt("R2", attempt=1, env=cur_env),
                    "run_record": T.run_record(drv, "R2", env=cur_env, cause="COMPLETE", job_id="200", pin=cur_pin)}],
        })
        ref_2b2 = drv.first_run_refusal(drv.load_out(o2b2), accounting={"200": "COMPLETED"})

        # 2C: E2E runner with edited old pin + old env + env_change_reason (hash untouched)
        slurm, run, out_2c, env_2c = mk_v29_folder(td / "p101_2c", {})
        (run / "jobid.txt").write_text("600100\n", encoding="utf-8")
        slurm.over("600100", "COMPLETED")
        T._v2_write(drv, out_2c, {
            t: [{"attempt": 1,
                 "receipt": fast_make_receipt(t, attempt=1, env=old_env),
                 "run_record": T.run_record(drv, t, env=old_env, cause="COMPLETE", job_id="600100",
                                            pin="1" * 64, env_change_reason="env_up")}]
            for t in rest8
        })
        for t in rest8:
            rr_p = out_2c / aid[t] / "attempt_1" / drv.RUN_RECORD_NAME
            obj = json.loads(rr_p.read_text(encoding="utf-8"))
            obj["input_pin"] = cur_pin
            obj["env_key"] = drv.env_key(cur_env)
            obj["env_change_reason"] = None
            rr_p.write_text(json.dumps(obj) + "\n", encoding="utf-8")
        p_2c = T._rsh(env_2c, "rerun", "--arm", r9, "--confirm-first-author-go", "--confirm-dft-notified")
        ref_2c = drv.first_run_refusal(drv.load_out(out_2c), accounting={"600100": "COMPLETED"})

        # 2D: hash note deleted
        o2d = td / "p101_2d"
        T._v2_write(drv, o2d, fast_done(rest8, env=cur_env, job="100"))
        drv.record_hashes_path(o2d / r1 / "attempt_1").unlink()
        ref_2d = drv.first_run_refusal(drv.load_out(o2d), accounting={"100": "COMPLETED"})

        # 2E: corrupt JSON run_record
        o2e = td / "p101_2e"
        T._v2_write(drv, o2e, fast_done(rest8, env=cur_env, job="100"))
        (o2e / r1 / "attempt_1" / drv.RUN_RECORD_NAME).write_text("{corrupt\n", encoding="utf-8")
        ref_2e = drv.first_run_refusal(drv.load_out(o2e), accounting={"100": "COMPLETED"})

        # 2F: unexpected folder only
        o2f = td / "p101_2f"
        (o2f / "UNREGISTERED_FAKE_ARM" / "attempt_1").mkdir(parents=True)
        ref_2f = drv.first_run_refusal(drv.load_out(o2f), accounting={"100": "COMPLETED"})

        print(
            f"  R3V8A-P101: 2A={ref_2a}(probs={len(probs_2a)}) 2B1={ref_2b1} 2B2={ref_2b2}"
            f" 2C=(ref={ref_2c},rsh_rc={p_2c.returncode},sbatch={len(slurm.submitted())})"
            f" 2D={ref_2d} 2E={ref_2e} 2F={ref_2f}"
        )

    # R3V8A-P102: forkserver -> explicit fork in _v27_arm & cx/common.py
    cx_src = (REPO / "docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/cx/common.py").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as td_s:
        out_p102 = Path(td_s) / "out"
        real_engine_called = []
        orig_load = cm.load_engine
        def spy_load(*a, **kw):
            real_engine_called.append(1)
            return orig_load(*a, **kw)
        with mock.patch.object(cm, "load_engine", spy_load):
            with T._v27_arm(drv, job="700102"):
                rc_102, stdout_102, _ = cli("--run", "--out", str(out_p102), "--workers", "9", "--attempt", "1", "--arms", "all")
        n_rec_102 = sum(1 for t in T.TAGS if (out_p102 / aid[t] / "attempt_1" / drv.RECEIPT_NAME).is_file())
        print(
            f"  R3V8A-P102: default_start_method={multiprocessing.get_start_method()}"
            f" cx_common_uses_fork={'get_context(\"fork\")' in cx_src}"
            f" v27_arm_9workers=(rc={rc_102},receipts={n_rec_102},real_engine_calls={len(real_engine_called)})"
        )

    # R3V8A-P201: tampered attempt_2 earlier_job_states does not propagate
    with tempfile.TemporaryDirectory() as td_s:
        out_201 = Path(td_s) / "out"
        T._v2_write(drv, out_201, fast_cut(T.TAGS, env=old_env, job="100"))
        T._v2_write(drv, out_201, {
            "R1": [{"attempt": 2, "receipt": None,
                    "run_record": T.run_record(drv, "R1", env=old_env, cause="STARTED", job_id="200", pin=cur_pin, earlier_job_states={})}]
        })
        rr2 = out_201 / r1 / "attempt_2" / drv.RUN_RECORD_NAME
        o2 = json.loads(rr2.read_text(encoding="utf-8"))
        o2["earlier_job_states"] = {"100": "TIMEOUT"}
        rr2.write_text(json.dumps(o2) + "\n", encoding="utf-8")
        inp_201 = drv.load_out(out_201)
        a1_states = inp_201[r1][0]["job_states"]
        ev_201 = drv.evaluate_r3(inp_201, accounting={"100": "COMPLETED", "200": "COMPLETED"})
        ec_201 = drv.env_change_allowed_now(inp_201, accounting={"100": "COMPLETED"}, current_key=drv.env_key(new_env))
        print(
            f"  R3V8A-P201: a1_job_states={a1_states}"
            f" verdict={ev_201['verdict']} env_change_allowed={ec_201['allowed']}"
        )

    # R3V8A-P202: truncated r3_summary.json -> --verify-out clean rc=2, JSON summary_unreadable
    with tempfile.TemporaryDirectory() as td_s:
        out_202 = Path(td_s) / "out"
        T._v2_write(drv, out_202, fast_done(T.TAGS, env=cur_env, job="100"))
        (out_202 / drv.SUMMARY_NAME).write_text("{truncated json\n", encoding="utf-8")
        rc_202, so_202, se_202 = cli("--verify-out", "--out", str(out_202))
        parsed_202 = json.loads(so_202)
        print(
            f"  R3V8A-P202: rc={rc_202} stderr_len={len(se_202)} pass={parsed_202['pass']}"
            f" errors={parsed_202['errors']}"
        )

    # R3V8A-P203: empty attempt_1/ dir in partial bundle preserved via no_record.txt
    with tempfile.TemporaryDirectory() as td_s:
        td = Path(td_s)
        run_203 = td / "run"
        out_203 = run_203 / "out"
        run_203.mkdir()
        T._v2_write(drv, out_203, fast_done(rest8, env=cur_env, job="100"))
        (out_203 / r9 / "attempt_1").mkdir(parents=True)
        dest1 = td / "part1.tgz"
        rc_b1, line_b1 = drv.make_bundle(out_dir=out_203, run_dir=run_203, dest=dest1, partial=True, extra_paths=[], deny_tokens=[])
        restored = td / "restored"
        restored.mkdir()
        with tarfile.open(dest1, "r:gz") as tf:
            names_b1 = tf.getnames()
            tf.extractall(restored)
        ra_src = drv.rerun_allowed(drv.load_out(out_203), r9, accounting={"100": "COMPLETED"})
        ra_res = drv.rerun_allowed(drv.load_out(restored), r9, accounting={"100": "COMPLETED"})
        ev_src = drv.evaluate_r3(drv.load_out(out_203), accounting={"100": "COMPLETED"})
        ev_res = drv.evaluate_r3(drv.load_out(restored), accounting={"100": "COMPLETED"})
        dest2 = td / "part2.tgz"
        rc_b2, _ = drv.make_bundle(out_dir=restored, run_dir=run_203, dest=dest2, partial=True, extra_paths=[], deny_tokens=[])
        print(
            f"  R3V8A-P203: rc1={rc_b1} has_no_record={f'{r9}/attempt_1/{drv.NO_RECORD_NAME}' in names_b1}"
            f" src_rerun={ra_src['allowed']}({ra_src['reason']}) res_rerun={ra_res['allowed']}({ra_res['reason']})"
            f" verdict_eq={ev_src['verdict']==ev_res['verdict']} rebundle_rc={rc_b2}"
            f" rebundle_bytes_eq={dest1.read_bytes()==dest2.read_bytes()}"
        )

    # R3V8A-P301: rerun refusal line reports evaluator rc=2
    with tempfile.TemporaryDirectory() as td_s:
        slurm, run, out_301, env_301 = mk_v29_folder(Path(td_s), fast_done(T.TAGS, env=cur_env, job="600301"))
        (run / "jobid.txt").write_text("600301\n", encoding="utf-8")
        slurm.over("600301", "COMPLETED")
        p_301 = T._rsh(env_301, "rerun", "--arm", r1, "--confirm-first-author-go", "--confirm-dft-notified")
        last_301 = p_301.stdout.strip().splitlines()[-1]
        print(f"  R3V8A-P301: rsh_rc={p_301.returncode} has_rc2={'(rc=2)' in last_301} has_rc0={'(rc=0)' in last_301}")

    print("\n=== [SECTION 3] Q1 Direct Closure Verification (CA29-01..08 & CK291-01..02) ===")

    # CA29-01 / 02 / 03: claim_submission & marker_number & lost launch recovery
    with tempfile.TemporaryDirectory() as td_s:
        td = Path(td_s)
        mk_empty = td / "m1.jobid"
        mk_empty.write_bytes(b"")
        c_ok = drv.claim_submission(mk_empty, "700001")
        c_dup = drv.claim_submission(mk_empty, "700002")
        c_bad = drv.claim_submission(td / "m2.jobid", None)
        mk_garb = td / "m3.jobid"
        mk_garb.write_text("garbage\n", encoding="utf-8")
        m_garb_before = drv.marker_number(mk_garb)
        c_garb = drv.claim_submission(mk_garb, "700003")
        print(
            f"  CA29-01_03_claim: empty_claimed={c_ok is None} dup_refused={c_dup is not None}"
            f" no_job_refused={c_bad is not None} garb_before={m_garb_before} garb_claimed={c_garb is None}"
            f" garb_after={drv.marker_number(mk_garb)}"
        )

        # Lost launch (no jobid.txt, lock open), job 700001 runs with --mark and is over before release
        slurm, run, out_l, env_l = mk_v29_folder(td / "lost_launch", None)
        lock = run / ".s3r3_submitting"
        lock.mkdir()
        (lock / "what").write_text("s3b0r3\njobid.txt\n999999\n999999.1.1\nhad=\n", encoding="utf-8")
        with T._v27_arm(drv, job="700001"):
            rc_j, _, _ = cli("--run", "--mark", str(run / "jobid.txt"), "--out", str(out_l), "--workers", "1", "--attempt", "1", "--arms", "all", "--line-end")
        slurm.over("700001", "COMPLETED")
        p_rel = T._rsh(env_l, "release")
        p_bun = T._rsh(env_l, "bundle")
        print(
            f"  CA29-01_lost_launch: job_rc={rc_j} marker_now={drv.marker_number(run / 'jobid.txt')}"
            f" release_rc={p_rel.returncode} release_line={p_rel.stdout.strip().splitlines()[-1]}"
            f" bundle_rc={p_bun.returncode} bundle_ok={'BUNDLED ' in p_bun.stdout}"
        )

    # CA29-04: _just_starting (empty & open hash before run_record) + retry loop
    with tempfile.TemporaryDirectory() as td_s:
        td = Path(td_s)
        out_js = td / "out"
        T._v2_write(drv, out_js, fast_done([t for t in T.TAGS if t not in ("R8", "R9")], env=cur_env, job="100"))
        # R8 has open hash note only (between _note and run_record write)
        at_r8 = out_js / aid["R8"] / "attempt_1"
        at_r8.mkdir(parents=True)
        w8 = drv.AttemptWriter(at_r8)
        rr8 = T.run_record(drv, "R8", env=cur_env, cause="STARTED", job_id="100", pin=cur_pin)
        w8.write(drv.RUN_RECORD_NAME, rr8)
        (at_r8 / drv.RUN_RECORD_NAME).unlink()
        ent_r8 = drv.load_out(out_js)[aid["R8"]][0]
        js_open_hash = drv._just_starting(ent_r8)

        # Retry loop: land R8 run_record after 1 sleep, verify R9 proceeds
        def land_r8():
            time.sleep(0.05)
            drv._atomic_write_json(at_r8 / drv.RUN_RECORD_NAME, rr8)

        thr = threading.Thread(target=land_r8)
        thr.start()
        acc_f = td / "acc.txt"
        acc_f.write_text("100 COMPLETED\n", encoding="utf-8")
        with mock.patch.object(drv, "START_WAIT_S", 1.0), mock.patch.object(drv, "START_LOOK_S", 0.02):
            with T._v27_arm(drv, job="700002"):
                rc_js, _, _ = cli("--run", "--out", str(out_js), "--workers", "1", "--attempt", "1", "--arms", r9, "--accounting", str(acc_f))
        thr.join()
        print(f"  CA29-04_just_starting: open_hash_is_just_starting={js_open_hash} sibling_wait_rc={rc_js} r9_receipt={(out_js / r9 / 'attempt_1' / drv.RECEIPT_NAME).is_file()}")

    # CA29-05 & CA29-07: _undo_start made=None (empty vs non-empty) & made=True (note first, folder last)
    with tempfile.TemporaryDirectory() as td_s:
        td = Path(td_s)
        d_emp = td / "a1" / "attempt_1"
        d_emp.mkdir(parents=True)
        res_emp = d_emp.with_name(".attempt_1.reserve.x")
        res_emp.write_bytes(b"x")
        l_emp, r_emp = drv._undo_start(d_emp, res_emp, d_emp.with_name(".attempt_1.own.x"))

        d_non = td / "a2" / "attempt_1"
        d_non.mkdir(parents=True)
        (d_non / "keep.txt").write_text("hi\n", encoding="utf-8")
        res_non = d_non.with_name(".attempt_1.reserve.y")
        res_non.write_bytes(b"y")
        l_non, r_non = drv._undo_start(d_non, res_non, d_non.with_name(".attempt_1.own.y"))

        d_ord = td / "a3" / "attempt_1"
        d_ord.mkdir(parents=True)
        h_ord = drv.record_hashes_path(d_ord)
        h_ord.write_text("{}\n", encoding="utf-8")
        res_ord = d_ord.with_name(".attempt_1.reserve.z")
        res_ord.write_bytes(b"z")
        (d_ord / drv.OWNER_NAME).write_text(".attempt_1.own.z", encoding="ascii")
        order = []
        orig_unlink = Path.unlink
        orig_rmtree = shutil.rmtree
        orig_rename = os.rename
        def spy_unlink(self_p, *a, **kw):
            order.append(("unlink", self_p.name))
            return orig_unlink(self_p, *a, **kw)
        def spy_rmtree(p, *a, **kw):
            order.append(("rmtree", Path(p).name))
            return orig_rmtree(p, *a, **kw)
        def spy_rename(a, b, *x, **kw):
            order.append(("rename", Path(a).name, Path(b).name))
            return orig_rename(a, b, *x, **kw)
        with mock.patch.object(Path, "unlink", spy_unlink), mock.patch.object(shutil, "rmtree", spy_rmtree), mock.patch.object(os, "rename", spy_rename):
            l_ord, r_ord = drv._undo_start(d_ord, res_ord, d_ord.with_name(".attempt_1.own.z"))
        print(
            f"  CA29-05_07_undo: none_empty=(left={l_emp},exists={d_emp.exists()})"
            f" none_nonempty=(left={l_non},kept={(d_non/'keep.txt').exists()})"
            f" made_true_order={order}"
        )

    # CA29-08: _shown_name preserves digits & dots; read-only out status rc=2 (both branches)
    shown = drv._shown_name("copy_2026.12.22_of_R1")
    with tempfile.TemporaryDirectory() as td_s:
        slurm, run, out_ro, env_ro = mk_v29_folder(Path(td_s), fast_done(T.TAGS, env=cur_env, job="600208"))
        (run / "jobid.txt").write_text("600208\n", encoding="utf-8")
        acc_ro = out_ro / drv.ACCOUNTING_NAME
        acc_ro.write_text("600208 TIMEOUT\n", encoding="utf-8")
        slurm.over("600208", "COMPLETED")
        os.chmod(out_ro, stat.S_IRUSR | stat.S_IXUSR)
        try:
            p_ro_dir = T._rsh(env_ro, "status")
        finally:
            os.chmod(out_ro, stat.S_IRWXU)
        acc_ro.write_text("600208 TIMEOUT\n", encoding="utf-8")
        os.chmod(acc_ro, stat.S_IRUSR)
        os.chmod(out_ro, stat.S_IRUSR | stat.S_IXUSR)
        try:
            p_ro_both = T._rsh(env_ro, "status")
        finally:
            os.chmod(out_ro, stat.S_IRWXU)
            os.chmod(acc_ro, stat.S_IRUSR | stat.S_IWUSR)
        print(
            f"  CA29-08: shown_name={shown}"
            f" ro_dir=(rc={p_ro_dir.returncode},no_longer_count={'no longer count' in p_ro_dir.stdout})"
            f" ro_file=(rc={p_ro_both.returncode},still_stand={'still stand there' in p_ro_both.stdout})"
        )

    # CK291-01 & CK291-02 direct check via r3_run.sh
    with tempfile.TemporaryDirectory() as td_s:
        td = Path(td_s)
        # CK291-01: job 700001 starts & ends NODE_FAIL during own_answers inside start
        slurm, run, out_c1, env_c1 = mk_v29_folder(td / "ck1", None)
        p_st1 = T._rsh(env_c1, *T._V28_START)
        T._v292_waits(slurm, "squeue", '*"-j "*')
        told1: list[tuple[int, str]] = []
        with T._v292_meanwhile(slurm, env_c1, T._V28_START, told1):
            T._v291_node_lost(drv, slurm, "700001")
            slurm.over("700001", "NODE_FAIL")
        p_rr1 = T._rsh(env_c1, "rerun", "--arm", r1, "--confirm-first-author-go", "--confirm-dft-notified")
        print(
            f"  CK291-01: first_start_rc={p_st1.returncode} second_start_rc={told1[0]}"
            f" jobid_kept={drv.marker_number(run / 'jobid.txt')}"
            f" over_files={len(list(run.glob('jobid.txt.over_*')))}"
            f" rerun_after_rc={p_rr1.returncode}"
        )

        # CK291-02: node1 hangs after LOCK_HAD=700001, node2 releases + launches 700002, node1 resumes
        slurm2, run2, out_c2, env_c2 = mk_v29_folder(td / "ck2", None)
        T._rsh(env_c2, *T._V28_START)
        slurm2.over("700001", "CANCELLED")
        node2_bin = td / "node2_bin"
        node2_bin.mkdir()
        T._mkexe(node2_bin / "ps", "exit 1\n")
        env2 = dict(env_c2, PATH=f"{node2_bin}:{env_c2['PATH']}")
        T._v292_waits(slurm2, "squeue", '*" -n "*"%i"*', old_answer=True)
        told2: list[tuple[int, str]] = []
        with T._v292_meanwhile(slurm2, env_c2, T._V28_START, told2):
            T._rsh(env2, "release")
            q2 = T._rsh(env2, *T._V28_START)
            T._v291_node_lost(drv, slurm2, "700002")
            slurm2.queued("700002", "RUNNING")
        # If late job 700003 was submitted, run it through _v28_job and assert rc=2 and 0 changes
        late_rcs = []
        snap_before = T._v28_snap(out_c2)
        for jid in slurm2.submitted()[2:]:
            rc_late, _ = T._v28_job(drv, slurm2, jid)
            late_rcs.append(rc_late)
            slurm2.over(jid, "FAILED")
        snap_after = T._v28_snap(out_c2)
        slurm2.over("700002", "TIMEOUT")
        p_rr2 = T._rsh(env2, "rerun", "--arm", r1, "--confirm-first-author-go", "--confirm-dft-notified")
        print(
            f"  CK291-02: node2_rc={q2.returncode} node1_rc={told2[0]}"
            f" jobid_kept={drv.marker_number(run2 / 'jobid.txt')}"
            f" over_700001={drv.marker_number(run2 / 'jobid.txt.over_700001')}"
            f" late_job_rcs={late_rcs} out_unchanged={snap_before==snap_after}"
            f" rerun_700002_rc={p_rr2.returncode}"
        )

    print("\n=== [SECTION 4] Q2/Q3 Stress & New Findings Direct Reproductions ===")

    # _json_float / _json_int bounds & pinned real JSON files
    bad_nums = {}
    for k, raw_j in (
        ("1e400", b'{"x": 1e400}'),
        ("-1e400", b'{"x": -1e400}'),
        ("2**63", f'{{"x": {2**63}}}'.encode()),
        ("-2**63-1", f'{{"x": {-2**63 - 1}}}'.encode()),
        ("5000_digits", ('{"x": ' + "9" * 5000 + '}').encode()),
    ):
        try:
            drv._loads_json_strict(raw_j)
            bad_nums[k] = "ACCEPTED"
        except ValueError:
            bad_nums[k] = "REJECTED"
    ok_bounds = (
        drv._loads_json_strict(f'{{"a": {2**63 - 1}, "b": {-2**63}}}'.encode()) == {"a": 2**63 - 1, "b": -2**63}
    )
    pinned_json_ok = all(
        isinstance(drv._load_json_strict(REPO / p), dict)
        for p in (
            "docs/reviews/coating_stage3b0_c0_diag_20261215/geom_s404_20261216.json",
            "docs/data/coating_stage3b0_r2_20261214/return_406840/S3B0R2_C36_MU50_DT36H_S202/arm_receipt.json",
            "docs/data/coating_stage3b0_c0_diag_20261215/return_412184/C0D_D7_C36_DT36H_S101/diag_receipt.json",
        )
    )
    print(f"  Q2_json_strict: bad={bad_nums} int64_bounds_ok={ok_bounds} pinned_jsons_ok={pinned_json_ok}")

    # R3V291A-P201: write_sbatch unchecked failure + mid-line truncation after --attempt 2 defaults --arms="all"
    with tempfile.TemporaryDirectory() as td_s:
        td = Path(td_s)
        # (a) write_sbatch fails (read-only existing sbatch file), yet do_rerun still calls sbatch!
        slurm_a, run_a, out_a, env_a = mk_v29_folder(td / "p201_ro", fast_cut(T.TAGS, env=cur_env, job="600001"))
        (run_a / "jobid.txt").write_text("600001\n", encoding="utf-8")
        slurm_a.over("600001", "TIMEOUT")
        sb_path = run_a / f"r3_rerun_{r1}_attempt_2.sbatch"
        sb_path.write_text("#!/bin/bash\n# stale script\n", encoding="utf-8")
        os.chmod(sb_path, stat.S_IRUSR)
        try:
            p_p201a = T._rsh(env_a, "rerun", "--arm", r1, "--confirm-first-author-go", "--confirm-dft-notified")
        finally:
            os.chmod(sb_path, stat.S_IRWXU)

        # (b) Mid-line truncation right after "--attempt 2" on single-arm rerun (--arm R1) -> runs ALL 9 arms!
        slurm_b, run_b, out_b, env_b = mk_v29_folder(td / "p201_cut", fast_cut(T.TAGS, env=cur_env, job="600001"))
        (run_b / "jobid.txt").write_text("600001\n", encoding="utf-8")
        slurm_b.over("600001", "TIMEOUT")
        p_p201b = T._rsh(env_b, "rerun", "--arm", r1, "--confirm-first-author-go", "--confirm-dft-notified")
        sb_b = (run_b / f"r3_rerun_{r1}_attempt_2.sbatch").read_text(encoding="utf-8")
        run_line = next(ln for ln in sb_b.splitlines() if " --run " in ln)
        cut_line = run_line.split(" --arms ", 1)[0]
        cut_argv = shlex.split(cut_line.split(" --run ", 1)[1])
        # Verify truncated command runs ALL 9 arms under stand-in _v27_arm (0 MPM steps!)
        with T._v27_arm(drv, make=lambda sp, att: fast_make_receipt(sp["tag"], attempt=att, env=cur_env), job="700001"):
            rc_cut, out_cut, _ = cli("--run", *cut_argv)
        att2_arms = sorted(t for t in T.TAGS if (out_b / aid[t] / "attempt_2" / drv.RECEIPT_NAME).is_file())

        # (c) Mid-word truncation of rerun-env --reason upgrade_20261222 -> "upg"
        slurm_c, run_c, out_c, env_c = mk_v29_folder(td / "p201_env", fast_cut(T.TAGS, env=old_env, job="600001"))
        (run_c / "jobid.txt").write_text("600001\n", encoding="utf-8")
        slurm_c.over("600001", "TIMEOUT")
        sb_c_text = (
            f"--mark {run_c / 'rerun_env.jobid'} --out {out_c} --workers 1 --limit-s 128700"
            f" --attempt 2 --arms all --env-change-reason upg"
        )
        (out_c / drv.ACCOUNTING_NAME).write_text("600001 TIMEOUT\n", encoding="utf-8")
        with T._v27_arm(drv, make=lambda sp, att: fast_make_receipt(sp["tag"], attempt=att, env=new_env), job="700003"), \
                mock.patch.object(drv, "env_record", lambda: copy.deepcopy(new_env)):
            rc_env_cut, _, _ = cli("--run", *shlex.split(sb_c_text))
        ev_c = drv.evaluate_r3(drv.load_out(out_c), accounting={"600001": "TIMEOUT"})
        print(
            f"  R3V291A-P201: a_ro_sbatch_rc={p_p201a.returncode}(sbatch_calls={len(slurm_a.submitted())},"
            f"stale_file_submitted={any('stale script' in slurm_a.script(j) for j in slurm_a.submitted())})"
            f" b_cut_rerun_R1=(submit_rc={p_p201b.returncode},job_rc={rc_cut},computed_arms={len(att2_arms)}/9)"
            f" c_cut_env_reason=(job_rc={rc_env_cut},verdict={ev_c['verdict']},reason={ev_c.get('environment_change',{}).get('reason')})"
        )

    # R3V291A-P301: clean_job_id ${1%%;*} strips across newlines
    rsh_path = REPO / "docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh"
    bash_test = (
        f"eval \"$(sed -n '/^clean_job_id()/,/^}}/p' {shlex.quote(str(rsh_path))})\"\n"
        "o1=$(clean_job_id $'700001\\n700002'); r1=$?\n"
        "o2=$(clean_job_id $'700001;c1\\n700002;c2'); r2=$?\n"
        "printf 'plain_2lines=(rc=%s,out=%s) cluster_2lines=(rc=%s,out=%s)\\n' \"$r1\" \"$o1\" \"$r2\" \"$o2\"\n"
    )
    p_cj = subprocess.run(["bash", "-c", bash_test], capture_output=True, text=True)
    print(f"  R3V291A-P301_clean_job_id: {p_cj.stdout.strip()}")

    # R3V291A-P302: do_rerun (PENDING) + do_rerun_env concurrent queue submission & evaluate_r3 safety
    with tempfile.TemporaryDirectory() as td_s:
        td = Path(td_s)
        slurm_m, run_m, out_m, env_m = mk_v29_folder(td / "mix", fast_cut(T.TAGS, env=cur_env, job="600001"))
        (run_m / "jobid.txt").write_text("600001\n", encoding="utf-8")
        slurm_m.over("600001", "TIMEOUT")
        p_m1 = T._rsh(env_m, "rerun", "--arm", r1, "--confirm-first-author-go", "--confirm-dft-notified")
        # Now simulate another venv (different software key) calling rerun-env while 700001 is PENDING
        base_py = env_m["S3R3_PY"]
        py_new = td / "py_new.sh"
        T._mkexe(
            py_new,
            f'if [ "${{1:-}}" = "-I" ]; then shift; fi\n'
            f'if [ "${{1:-}}" = "-c" ]; then exec {shlex.quote(base_py)} -B "$@"; fi\n'
            f'shift\n'
            f'exec {shlex.quote(base_py)} -B -c '
            f'\'import sys; sys.path.insert(0, {json.dumps(str(REPO / "scripts"))}); '
            f'import coating_mpm_stage3b0_r3 as d; '
            f'_orig = d.env_record; d.env_record = lambda: dict(_orig(), numpy_version="9.9.9"); '
            f'raise SystemExit(d.main(sys.argv[1:]))\' "$@"\n',
        )
        env_m2 = dict(env_m, S3R3_PY=str(py_new))
        p_m2 = T._rsh(env_m2, "rerun-env", "--reason", "env_up", "--confirm-first-author-go", "--confirm-dft-notified", "--confirm-env-change")
        # Even if both run and produce mixed attempt_2 (R1 old env, R2..R9 new env), verify evaluate_r3 refuses PASS!
        T._v2_write(drv, out_m, {
            "R1": [{"attempt": 2, "receipt": fast_make_receipt("R1", attempt=2, env=cur_env),
                    "run_record": T.run_record(drv, "R1", env=cur_env, cause="COMPLETE", job_id="700001", pin=cur_pin, earlier_job_states={"600001": "TIMEOUT"})}],
            **{t: [{"attempt": 2, "receipt": fast_make_receipt(t, attempt=2, env=new_env),
                    "run_record": T.run_record(drv, t, env=new_env, cause="COMPLETE", job_id="700002", pin=cur_pin,
                                               env_change_reason="env_up", earlier_job_states={"600001": "TIMEOUT"})}]
               for t in T.TAGS if t != "R1"},
        })
        ev_mix = drv.evaluate_r3(drv.load_out(out_m), accounting={"600001": "TIMEOUT"})
        print(
            f"  R3V291A-P302_concurrent_rerun_env: rerun_rc={p_m1.returncode} rerun_env_rc={p_m2.returncode}"
            f" queued_jobs={slurm_m.submitted()} mixed_eval_verdict={ev_mix['verdict']}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
