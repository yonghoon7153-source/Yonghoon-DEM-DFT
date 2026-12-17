"""Shared setup for the pre-attack counterexamples (run with cwd = the worktree root; nothing is written there)."""
import os, sys, json, copy, math
from pathlib import Path
WT = Path(os.environ.get("WT", "/tmp/claude-0/s/185331330936/scratchpad/wt_coat_pa"))
sys.path.insert(0, str(WT / "scripts"))
import test_coating_mpm_stage3b0_r3 as T  # noqa: E402
d = T._drv()


def emit(case, **kw):
    print(json.dumps({"case": case, **kw}, sort_keys=True, default=str), flush=True)


def cls(tag, rec, rr="auto", **kw):
    r = T.classify(d, tag, rec, rr, **kw)
    return r


def short(r):
    return {"class": r["class"], "tool": r["tech_reasons_tool"][:4], "res": r["tech_reasons_resource"][:3],
            "arm": r["tech_reasons_arm"][:3], "fail": r["fail_reasons"][:3], "gate": r.get("fail_gate")}
