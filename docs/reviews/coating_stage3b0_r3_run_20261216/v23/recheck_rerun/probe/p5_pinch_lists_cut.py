import sys
sys.path.insert(0, "<scratch>/coat_v23_out/harness")
from _common import T, drv, emit
from unittest import mock
import numpy as np
cm = T.cm
phases = [("PINCH", 3, 0.1, 0.0, -cm.V_B), ("DWELL", 2, 0.1, 0.0, 0.0), ("RELEASE", 3, 0.1, 0.0, cm.V_B), ("HOLD_FREE", 2, 0.1, 0.0, 0.0)]
class SigList(list):
    armed = False
    def append(self, x):
        super().append(x)
        if SigList.armed:
            SigList.armed = False
            raise drv.TerminationSignal("SIGTERM")
for at_call in (1, 2, 3):
    obs = drv.R3Observer(phases, sigma_y=cm.SIGMA_Y)
    obs.e_scale, obs.e_scale_status = 7.0 * cm.U_REF, "OK"
    obs.pinch_dts = SigList()
    def hook(o, **kw):
        SigList.armed = kw["call"] == at_call
    obs.test_hook = hook
    rets = iter([(0.5, 0.0)] * 10)
    wrapped = obs.wrap(lambda *a, **k: next(rets))
    with mock.patch.object(cm, "grid_ke", side_effect=[1.0] * 20):
        try:
            for _n, n, dt, vx, vy in phases:
                for _ in range(n):
                    wrapped(np.zeros((1, 2)), np.ones(100), np.zeros((1, 2)), 0.0, vx, vy, dt, 600)
        except drv.TerminationSignal:
            pass
    try:
        rep = obs.report()
        emit(f"report_after_cut_at_call{at_call}", {"ok": True, "I_pinch": rep["loads_observed"]["I_pinch"], "lens": (len(obs.pinch_dts), len(obs.pinch_ps))})
    except Exception as exc:
        emit(f"report_after_cut_at_call{at_call}", {"ok": False, "exc": f"{type(exc).__name__}: {exc}"[:200], "lens": (len(obs.pinch_dts), len(obs.pinch_ps))})
