"""Shared loader (v2.2 recheck): the tool and the test helpers of one scratch copy (RC_VER = v22 | v23, default v23; v2.3 recheck copy of the v2.2 recheck loader).
Read only, no bytecode.  setUpModule of the test module is NOT run (no s404 guard needed: no real core here unless a
script says so)."""
import sys, os, json
sys.dont_write_bytecode = True
BASE = "/tmp/claude-0/s/185331330936/scratchpad/coat_v23_recheck_out/copies"
VER = os.environ.get("RC_VER", "v23")
assert VER in ("v22", "v23"), VER
CK = f"{BASE}/{VER}"
for p in (CK + "/scripts", CK):
    if p not in sys.path:
        sys.path.insert(0, p)
os.chdir(CK)
import scripts.test_coating_mpm_stage3b0_r3 as T  # noqa: E402  (test helpers)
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
