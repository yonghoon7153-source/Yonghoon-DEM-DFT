"""A rerun killed at every rename of its records: does the first attempt keep the accounting state the rerun was allowed on, with the
accounting away afterwards?"""
import h29, os, tempfile, signal
from pathlib import Path
from unittest import mock
from h29 import T, drv, ids
spec = drv.spec_by_tag()["R8"]; aid = ids["R8"]; J = T._V28_LAUNCH; cur = drv.env_record()
for k in range(1, 9):
    for when in ("before", "after"):
        with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
            out = Path(td) / "out"; T._v2_write(drv, out, T._v28_cut(drv, ["R8"], env=cur))
            def child():
                with T._v27_arm(drv, job="700001"), mock.patch.object(os, "replace", T._v27_at_replace(k, when, lambda: os.kill(os.getpid(), signal.SIGKILL))):
                    drv._run_one_worker((spec, str(out), 2, None, {J: "TIMEOUT"}))
                return 0
            T._v27_child(child)
            atts = drv.load_out(out)[aid]; r = drv._arm_results(atts, spec, {})
            print(f"killed {when:6s} rename {k}: attempts {len(atts)} | attempt 1 with the accounting away: state {atts[0]['job_states']} {r[0]['class']} | attempt 2 faults {atts[-1]['binding']['faults'] if len(atts) > 1 else None}")
