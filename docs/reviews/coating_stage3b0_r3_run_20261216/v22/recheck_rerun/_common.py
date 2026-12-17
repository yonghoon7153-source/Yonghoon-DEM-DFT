"""Shared loader (v2.2 rerun copy of the 12-17 recheck's _common.py): the tool and the test helpers of this
checkout (read only, no bytecode).  Changed from the recheck copy: only CK = the checkout root found from this
file's place (docs/reviews/coating_stage3b0_r3_run_20261216/v22/recheck_rerun -> five levels up)."""
import sys, os, json
from pathlib import Path
sys.dont_write_bytecode = True
CK = str(Path(__file__).resolve().parents[5])
for p in (CK + "/scripts", CK):
    if p not in sys.path:
        sys.path.insert(0, p)
os.chdir(CK)
import scripts.test_coating_mpm_stage3b0_r3 as T  # noqa: E402  (test helpers; setUpModule is NOT run)
drv = T._drv()
assert drv.__file__.startswith(CK + "/scripts/"), drv.__file__


def short(res, n=6):
    return {"class": res.get("class"), "tool": (res.get("tech_reasons_tool") or [])[:n],
            "resource": (res.get("tech_reasons_resource") or [])[:n], "arm": (res.get("tech_reasons_arm") or [])[:n],
            "fail": (res.get("fail_reasons") or [])[:n], "fail_gate": res.get("fail_gate")}


def fin_short(fin):
    return {k: fin.get(k) for k in ("class", "deterministic_fail", "fail_gate", "next_action", "rerun_env_note", "env_note")
            if fin.get(k) is not None or k in ("class",)} | {"tech_reasons": (fin.get("tech_reasons") or [])[:4]}


def emit(label, obj):
    print(f"{label}: {json.dumps(obj, ensure_ascii=False, default=str)}", flush=True)
