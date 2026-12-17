"""PA counterexample: per-arm reruns in a different software environment without the nine-arm environment-change
procedure (reason / approval).  Synthetic receipts / run records only."""
import sys, tempfile, contextlib, io
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import T, d, emit
OLD, NEW = T._V2_OLD_ENV, T._V2_NEW_ENV
emit("env_keys", old_sw=str(d.software_key(d.env_key(OLD)))[:120], new_sw=str(d.software_key(d.env_key(NEW)))[:120])

def run(suite, label, expected, current_env=None):
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        T._v2_write(d, root, suite)
        inp = d.load_out(root)
        summ = d.make_summary(root, wall_s=0)
        cls = {t: (summ.get("arms") or {}).get(d.spec_by_tag()[t]["arm_id"], {}).get("class") for t in T.TAGS}
        with contextlib.redirect_stdout(io.StringIO()):
            vrc = d.main(["--verify-out", "--out", str(root)])
        emit(label, verdict=summ["verdict"], classes=sorted(set(cls.values())), verify_rc=vrc,
             plan=(d.env_change_plan(inp) is not None), expected=expected)

# 1) all nine arms TECH-resource (TIME_LIMIT, no receipt) in OLD, each rerun alone in NEW, no reason recorded
def tl(tag):
    return {"attempt": 1, "receipt": None, "run_record": T.run_record(d, tag, attempt=1, env=OLD, cause="TIME_LIMIT")}
s1 = {t: [tl(t), T._v2_att(d, t, 2, env=NEW)] for t in T.TAGS}
run(s1, "E1_all_nine_time_limit_then_per_arm_rerun_in_new_env_no_reason", "not PASS (env change needs reason + approval, all nine at once)")

# 2) all nine arms TECH-arm (NaN P_bar_W) in OLD, each rerun alone in NEW (finite), no reason
s2 = {t: [T._v2_nan_load(d, t, 1, env=OLD), T._v2_att(d, t, 2, env=NEW)] for t in T.TAGS}
run(s2, "E2_all_nine_tech_arm_then_per_arm_rerun_in_new_env_no_reason", "not PASS (TECH-arm rerun = same input, same environment)")

# 3) control: the registered procedure (reason on every attempt 2)
s3 = {t: [T._v2_nan_load(d, t, 1, env=OLD), T._v2_att(d, t, 2, env=NEW, reason="module_upgrade")] for t in T.TAGS}
run(s3, "E3_control_registered_env_change_with_reason", "PASS (judged by attempt 2) is allowed only after a TECH suite; here all first runs are TECH")

# 4) launch guard: would the --run guard refuse a per-arm attempt 2 when the current environment differs?
with tempfile.TemporaryDirectory() as td:
    root = Path(td)
    T._v2_write(d, root, {t: [tl(t)] for t in T.TAGS})
    inp = d.load_out(root)
    probs = d.run_attempt_problems(inp, [d.spec_by_tag()["R1"]], 2, None)
    emit("E4_run_guard_single_arm_attempt2_after_time_limit", problems=probs,
         note="the guard does not compare the current environment with attempt 1's (env_record() is this container)")
