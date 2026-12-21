"""Recheck 12-21 (v2.5 RC4-02 closure): the nine-arm environment change with keys env_record cannot write.
First run: R1 TECH_ARM (NaN load), R3 FAIL (P_dwell 0), seven OK.  Second run (reason given): nine OK arms.
Three answers per case: before (env_change_allowed_now with the second-run key), the runner's --run guard
(run_attempt_problems with env_record stubbed to the second-run environment) and after (make_summary + verify).
Synthetic receipts only; run at a copy root (run_in.sh)."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json, tempfile
from pathlib import Path

d = t._drv()
t.setUpModule()
vals = t.s202_values()
old = t._V2_OLD_ENV


def show(tag, **kw):
    print(tag, json.dumps(kw, sort_keys=True, ensure_ascii=True))


def with_blas(env, name=None, parts=None):
    e = json.loads(json.dumps(env))
    b = e["blas_lapack"]["blas"]
    if name is not None:
        b["name"] = name
    if parts is not None:
        b["version_parts"] = parts
    return e


def case(label, env2, env1=None):
    env1 = old if env1 is None else env1
    s = {u: [t._v2_att(d, u, 1, vals=vals, env=env1), t._v2_att(d, u, 2, vals=vals, env=env2, reason="synthetic_change")]
         for u in t.TAGS}
    s["R1"][0] = t._v2_nan_load(d, "R1", 1, env=env1)
    s["R3"][0] = t._v2_att(d, "R3", 1, vals={**vals, "R3": {**vals["R3"], "P_dwell": 0.0}}, env=env1)
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        t._v2_write(d, p, {k: v[:1] for k, v in s.items()})
        one = d.load_out(p)
        before = d.evaluate_r3(one)["verdict"]
        try:
            pre = d.env_change_allowed_now(one, current_key=d.env_key(env2))
            pre = [pre.get("allowed"), (pre.get("errors") or [])[:2]]
        except Exception as exc:  # noqa: BLE001
            pre = "ERROR:" + type(exc).__name__
        real_env_record = d.env_record
        try:
            d.env_record = lambda: json.loads(json.dumps(env2))
            guard = d.run_attempt_problems(one, d.arm_specs(), 2, "synthetic_change")
            guard = guard[:3]
        except Exception as exc:  # noqa: BLE001
            guard = "ERROR:" + type(exc).__name__
        finally:
            d.env_record = real_env_record
        t._v2_write(d, p, {k: v[1:] for k, v in s.items()})
        two = d.load_out(p)
        try:
            sm = d.make_summary(p, wall_s=0)
            post = [sm["verdict"], (sm.get("reasons") or [])[:2], d.verify_summary(sm, two)["pass"]]
        except Exception as exc:  # noqa: BLE001
            post = "ERROR:" + type(exc).__name__
        show(label, first_run=before, pre_check=pre, run_guard=guard, post=post)


py = str(old["python_version"])
# --- controls
case("C1 genuine new environment (python 3.11.0)", t._V2_NEW_ENV)
case("C2 same environment", old)
# --- A: whitespace Python recognises (str.isspace) on the new key
for nm, ch in (("TAB", "\t"), ("LF", "\n"), ("VT", "\x0b"), ("FF", "\x0c"), ("FS", "\x1c"), ("US", "\x1f"),
               ("NEL", "\x85"), ("NBSP", "\xa0"), ("IDEOGRAPHIC_SPACE", "\u3000"), ("LINE_SEP", "\u2028"),
               ("THIN_SPACE", "\u2009"), ("OGHAM", "\u1680")):
    case(f"A new python + {nm}", dict(old, python_version=py + ch))
case("A new python interior space '3.10 .0'", dict(old, python_version="3.10 .0"))
case("A new python interior tab '3.10\\t.0'", dict(old, python_version="3.10\t.0"))
case("A new blas part '1 ' (trailing space)", with_blas(old, parts=["1 "]))
case("A new blas name 'syn thetic'", with_blas(old, name="syn thetic"))
# --- B: invisible / format characters (not str.isspace)
for nm, ch in (("ZWSP U+200B", "\u200b"), ("BOM U+FEFF", "\ufeff"), ("WJ U+2060", "\u2060"), ("ZWNJ U+200C", "\u200c"),
               ("ZWJ U+200D", "\u200d"), ("SHY U+00AD", "\u00ad"), ("MVS U+180E", "\u180e")):
    case(f"B new python + {nm}", dict(old, python_version=py + ch))
case("B new blas part '1'+ZWSP", with_blas(old, parts=["1\u200b"]))
# --- C: digits / case / grouping that env_record does not write
case("C new python fullwidth '\\uff13.\\uff11\\uff10.\\uff10'", dict(old, python_version="\uff13.\uff11\uff10.\uff10"))
case("C new python arabic-indic digits", dict(old, python_version="\u0663.\u0661\u0660.\u0660"))
case("C new blas name case 'Synthetic'", with_blas(old, name="Synthetic"))
case("C new blas parts ['1','']", with_blas(old, parts=["1", ""]))
case("C new blas parts ['1','0'] (a real change)", with_blas(old, parts=["1", "0"]))
case("C new blas parts ['1.0'] (env_record splits on '.')", with_blas(old, parts=["1.0"]))
# --- D: other types / missing on the new key
case("D new python None", dict(old, python_version=None))
case("D new python float 3.11", dict(old, python_version=3.11))
case("D new numpy list", dict(old, numpy_version=["1", "26"]))
case("D new blas parts str '1'", with_blas(old, parts="1"))
case("D new blas parts [1] (int)", with_blas(old, parts=[1]))
# --- E: old key (first run) forms with a genuine new environment
case("E old python '   ' + genuine new", t._V2_NEW_ENV, env1=dict(old, python_version="   "))
case("E old python '미기록' + genuine new", t._V2_NEW_ENV, env1=dict(old, python_version="미기록"))
case("E old python trailing space + genuine new", t._V2_NEW_ENV, env1=dict(old, python_version=py + " "))
case("E old python None + genuine new", t._V2_NEW_ENV, env1=dict(old, python_version=None))
# --- F: old key forged with an invisible character, the machine unchanged (same-machine route)
case("F old python +ZWSP, new = honest old", old, env1=dict(old, python_version=py + "\u200b"))
case("F old python +NBSP, new = honest old", old, env1=dict(old, python_version=py + "\xa0"))
t.tearDownModule()
