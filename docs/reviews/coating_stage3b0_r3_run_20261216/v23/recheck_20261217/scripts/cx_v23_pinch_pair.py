"""v2.3 recheck - a signal between the two PINCH appends of one observer call (RC2-01 family, observer unchanged since
v2.1), RC_VER = v22 | v23.

on_step appends dt to pinch_dts and then p_bn to pinch_ps (two list calls).  The worker's SIGTERM handler raises
TerminationSignal at the next eval-breaker check after a call returns, which can be right after pinch_dts.append
(interpreter dependent [inference]).  Here the signal is raised in-process from a list subclass's append (after the
element was added = the handler running right after that call).  Then run_r3_arm's own order: catch the signal, then
obs.report() OUTSIDE the try.  If report() raises, the worker's 'except Exception' branch writes a receipt with no core,
no observer and that exception, run record cause EXCEPTION.  Control: the same signal right after pinch_ps.append."""
import copy
from unittest import mock
from _common import T, drv, emit, VER

cm = T.cm
spec7 = drv.spec_by_tag()["R7"]
OLD = T._V2_OLD_ENV
PH = [("PINCH", 4, 0.1, 0.0, -cm.V_B), ("DWELL", 2, 0.1, 0.0, 0.0), ("RELEASE", 2, 0.1, 0.0, cm.V_B),
      ("HOLD_FREE", 2, 0.1, 0.0, 0.0)]


class SigList(list):
    trip = None

    def append(self, x):
        super().append(x)
        if SigList.trip is not None and len(self) == SigList.trip:
            SigList.trip = None
            raise drv.TerminationSignal("SIGTERM")


def run(which, at=3):
    obs = drv.R3Observer(PH, sigma_y=cm.SIGMA_Y)
    obs.e_scale, obs.e_scale_status = 7.0 * cm.U_REF, "OK"
    if which == "dts":
        obs.pinch_dts = SigList()
    else:
        obs.pinch_ps = SigList()
    SigList.trip = at
    wrapped = obs.wrap(lambda *a, **k: (0.5, 0.0))
    sig = None
    with mock.patch.object(cm, "grid_ke", side_effect=[1.0, 1.5] * 20):
        try:
            for _name, n, dt, vx, vy in PH:
                for _ in range(n):
                    wrapped(T.np.zeros((1, 2)), T.np.ones(100), T.np.zeros((1, 2)), 0.0, vx, vy, dt, 600)
        except drv.TerminationSignal as exc:
            sig = drv.attribute_exception(exc, core_returned=False)
    lens = (len(obs.pinch_dts), len(obs.pinch_ps), obs.real_calls)
    try:
        rep = obs.report()
        err = None
    except Exception as exc:  # noqa: BLE001 - what the worker's 'except Exception' would catch
        rep, err = None, exc
    return sig, rep, err, lens


for which in ("dts", "ps"):
    sig, rep, err, lens = run(which)
    label = ("signal right after pinch_dts.append (call 3)" if which == "dts"
             else "control: signal right after pinch_ps.append (call 3)")
    out = {"signal_caught": sig is not None, "len_dts_ps_calls": lens,
           "report": "OK" if rep is not None else f"RAISES {type(err).__name__}: {str(err)[:80]}"}
    if err is not None:
        exc_rec = drv.attribute_exception(err, core_returned=False)
        rec = drv.build_receipt(spec7, None, None, attempt=1, env=OLD, code=drv.code_sha256_record(), nonfinite_records=[],
                                exception=exc_rec, smoke=False)
        rr = T.run_record(drv, "R7", cause="EXCEPTION", exception=exc_rec, env=OLD)
        res = drv.classify_attempt(rec, rr, spec7)
        out.update(worker_receipt_class=res["class"], tool=(res.get("tech_reasons_tool") or [])[:4],
                   next=drv.resolve_arm([res]).get("next_action"), exc_first_repo=exc_rec.get("first_repo_module"),
                   python_cause=exc_rec.get("python_cause_type"))
    else:
        rec = drv.build_receipt(spec7, None, rep, attempt=1, env=OLD, code=drv.code_sha256_record(),
                                nonfinite_records=drv.nonfinite_walk(rep, site="observer", reason="NONFINITE_OBSERVER"),
                                exception=sig, smoke=False)
        rr = T.run_record(drv, "R7", cause=drv.cause_from_status(rec["status"]), exception=sig, env=OLD)
        res = drv.classify_attempt(rec, rr, spec7)
        out.update(receipt_class=res["class"], tool=(res.get("tech_reasons_tool") or [])[:4],
                   next=drv.resolve_arm([res]).get("next_action"))
    emit(f"P {label}", out)
print(f"VER {VER}")
