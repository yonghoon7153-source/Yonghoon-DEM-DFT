"""Shared loader for the attack scripts: TREE=<tree|old> picks the tool version; helpers come from that tree's test file."""
import concurrent.futures, contextlib, functools, importlib, io, json, math, multiprocessing, os, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path
from unittest import mock

W = Path(__import__("os").environ["W"])   # the work folder (tree/ = this tool, old/ = v2.6)
VER = os.environ.get("TREE", "tree")
ROOT = W / VER
sys.path.insert(0, str(ROOT / "scripts"))
import coating_mpm_stage3a as cm            # noqa: E402
import coating_mpm_stage3b0_r3 as drv       # noqa: E402
import test_coating_mpm_stage3b0_r3 as T    # noqa: E402
assert Path(drv.__file__).resolve().is_relative_to(ROOT.resolve()), drv.__file__
TAGS = T.TAGS
VALS = T.s202_values()
SPEC = drv.spec_by_tag()
AID = {t: SPEC[t]["arm_id"] for t in TAGS}
VNAME = {"tree": "v2.7", "old": "v2.6"}[VER.replace("_swap", "")]


@contextlib.contextmanager
def fake_arm(make=None, job="900001", quiet=True):
    """the worker / --run path with a stand-in arm function (no MPM step)"""
    make = make or (lambda sp, att: T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att))

    def arm(_engine, spec, *, attempt=1, **_k):
        return make(spec, attempt)
    env = {k: v for k, v in os.environ.items() if k != "SLURM_JOB_ID"}
    if job is not None:
        env["SLURM_JOB_ID"] = job
    # 12-22 (tool v2.9, R3V8A-P102): from Python 3.14 on a pool worker is not forked by default; it would import the tool
    # anew, without the stand-in, and integrate the registered arms (the gate seed among them).  Fork is asked for by name.
    pool = functools.partial(concurrent.futures.ProcessPoolExecutor, mp_context=multiprocessing.get_context("fork"))
    cms = [mock.patch.object(drv, "run_r3_arm", arm), mock.patch.object(cm, "load_engine", lambda *_a, **_k: None),
           mock.patch.object(concurrent.futures, "ProcessPoolExecutor", pool), mock.patch.dict(os.environ, env, clear=True)]
    if quiet:
        cms += [contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO())]
    with contextlib.ExitStack() as st:
        for c in cms:
            st.enter_context(c)
        yield


def cli(*argv):
    buf, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
        try:
            rc = drv.main(list(argv))
        except SystemExit as e:
            rc = e.code
        except BaseException as e:  # noqa: BLE001
            return f"RAISED:{type(e).__name__}", buf.getvalue() + err.getvalue()
    return rc, buf.getvalue() + err.getvalue()


def state(out, tag, accounting=None):
    acc = drv.load_accounting(out) if accounting is None else accounting
    inp = drv.load_out(out)
    fin = drv.resolve_suite(inp, accounting=acc)["per_arm"][AID[tag]]
    ra = drv.rerun_allowed(inp, AID[tag], accounting=acc)
    return {"cls": fin.get("class"), "next": fin.get("next_action"), "why": (fin.get("tech_reasons") or [])[:3],
            "rerun": ra.get("allowed"), "rerun_reason": ra.get("reason")}


def verdict(out, accounting=None):
    acc = drv.load_accounting(out) if accounting is None else accounting
    ev = drv.evaluate_r3(drv.load_out(out), accounting=acc)
    return ev["verdict"], {a["tag"]: a["class"] for a in ev["arms"].values()}
