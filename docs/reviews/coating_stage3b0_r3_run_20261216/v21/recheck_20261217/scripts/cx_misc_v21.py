"""PA-P3-01 (line ends), PA-P3-03 (row ints) and PA-P3-06 (--arms repeats): small variants beyond the v2.1 tests."""
import copy, contextlib, io, tempfile
from pathlib import Path
from unittest import mock
from _common import T, drv, short, emit

nf, make_receipt, classify, run_record = T.nf, T.make_receipt, T.classify, T.run_record
rec = make_receipt(drv, "R7")
# --- PA-P3-01: the five fixed patterns, other trailing characters ---
emit("P301_patterns", {s: {"job": bool(drv._JOB_ID_RE.match("123" + s)), "reason": bool(drv._REASON_RE.match("module_upgrade" + s)),
                           "site": bool(drv._SITE_RE.match("core_return" + s)), "hex": drv._is_hex64("a" * 64 + s),
                           "attempt_dir": bool(drv.ATTEMPT_DIR_RE.match("attempt_1" + s))}
                       for s in ("", "\n", "\r", "\r\n", " ", "\u2028")})
emit("P301_unicode_digits", {"attempt_dir_fullwidth": bool(drv.ATTEMPT_DIR_RE.match("attempt_\uff11")),
                             "job_arabic_indic": bool(drv._JOB_ID_RE.match("\u0661\u0662"))})
# remaining '$' patterns that read receipt text: the normal-null paths and the post-loop message patterns
emit("P301_normal_null_with_newline", [bool(p.match("domain_exit_info\n")) for p in drv._NORMAL_NULL_RE][:1])
emit("P301_per_disk_msg_with_newline", bool(drv._PER_DISK_MSG.match("invalid per-disk input at disk 3\n")))
r_extra = make_receipt(drv, "R7", core_mut=lambda c: c.__setitem__("domain_exit_info\n", None))
emit("P301_receipt_with_extra_null_key_domain_exit_info_NL", short(classify(drv, "R7", r_extra)))
r_extra2 = make_receipt(drv, "R7", core_mut=lambda c: c.__setitem__("no_such_null_key", None))
emit("P301_control_extra_null_key_unknown", short(classify(drv, "R7", r_extra2)))
case = T.TestR3V04PostLoop()
d2, er = case._run(T._fake_core_factory(nan_field="u_el_release_start_per_disk"))
ex = er.get("exception") or {}
emit("P301_postloop_exception_base", {"status": er["status"], "message": ex.get("message"),
                                      "derived": ex.get("derived_from_nonfinite"), "res": short(case._classify(d2, er))})
er2 = copy.deepcopy(er)
if isinstance(er2.get("exception"), dict) and isinstance(er2["exception"].get("message"), str):
    er2["exception"]["message"] += "\n"
    emit("P301_postloop_message_with_trailing_newline", short(case._classify(d2, er2)))
# --- PA-P3-03: row ints and their siblings ---
for key, val in (("n_mass_nodes", -1), ("n_mass_nodes", 2 ** 63), ("phase_step", 0)):
    r = make_receipt(drv, "R7", obs_mut=lambda o, k=key, v=val: o["positive_rows"][0].__setitem__(k, v))
    emit(f"P303_row_{key}={val}", short(classify(drv, "R7", r)))


def pos_rows_with_max(o, val):
    o["per_phase"]["PINCH"]["max_at_phase_step"] = val


def core_pos(c):
    T.set_ledger_positive(c, blade=2.0 ** -80)


for val in (7, 7.0, True):
    r = make_receipt(drv, "R7", core_mut=core_pos, obs_mut=lambda o, v=val: pos_rows_with_max(o, v))
    emit(f"P303_sibling_per_phase_max_at_phase_step={val!r}", short(classify(drv, "R7", r)))
# --- PA-P3-06: --arms forms (worker stubbed, nothing runs) ---
aid = drv.spec_by_tag()["R7"]["arm_id"]
aid8 = drv.spec_by_tag()["R8"]["arm_id"]
for arms in (f"{aid}, {aid}", f"{aid},,{aid}", f" {aid} ,{aid}", aid.lower(), f"{aid},{aid8}"):
    calls = []
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "out"
        with mock.patch.object(drv, "_run_one_worker", lambda t: calls.append(t[0]["arm_id"]) or (t[0]["arm_id"], "STUB")), \
                mock.patch.object(drv, "make_summary", lambda *a, **k: {}), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
            rc = drv.main(["--run", "--out", str(out), "--workers", "1", "--limit-s", "1", "--arms", arms])
        emit(f"P306_arms={arms!r}", {"rc": rc, "stub_calls": calls, "stderr": err.getvalue().strip()[:80]})
