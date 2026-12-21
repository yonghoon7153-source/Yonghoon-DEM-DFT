"""Recheck 12-21 (after reading the fix notes): receipt <-> run-record binding and other-version receipts.
Brief §3-2 lists 'receipt <-> result binding missing' and 'receipt of another version'.  One clean R7 attempt is
edited in one field (the eight other arms stay clean).  Expected for every line [L350: hash, pin, label, arm ID
mismatch, run record vs receipt contradiction = TECH-tool first]: R7 class TECH_TOOL, verdict 3B0_R3_TECH_HOLD.
Synthetic receipts only; run at a copy root (run_in.sh)."""
import copy, hashlib, json, os, pathlib
from scripts import test_coating_mpm_stage3b0_r3 as t
d = t._drv()
t.setUpModule()
TOOL = "scripts/coating_mpm_stage3b0_r3.py"
CORE = "scripts/coating_mpm_stage3b.py"
ver = os.environ.get("RC_VER", "?")
other = "v23" if ver == "v24" else "v24"
other_tool = hashlib.sha256(pathlib.Path(os.environ["RC_COPIES"], other, TOOL).read_bytes()).hexdigest()
spec = d.spec_by_tag()
r1_id = spec["R1"]["arm_id"]


def show(tag, **kw):
    print(tag, json.dumps(kw, sort_keys=True, ensure_ascii=False, default=str))


def run(tag, att):
    s = {j: [t._v2_att(d, j, 1)] for j in t.TAGS}
    s["R7"] = [att]
    aid = spec["R7"]["arm_id"]
    try:
        inp = {spec[j]["arm_id"]: k for j, k in s.items()}
        res = d.resolve_suite(inp)["results"][aid]
        v = t._v21_suite(d, s)
        end = v["per_arm"]["R7"]
        why = [str(x) for x in (res[0].get("reasons") or res[0].get("why") or [])][:2]
        show(tag, a1=res[0]["class"], final=end["class"], verdict=v["verdict"], verify_rc=v["verify_rc"], why=why)
    except Exception as e:  # report, do not hide
        show(tag, error=type(e).__name__, msg=str(e)[:160])


def flip_hex(h):
    return ("0" if h[0] != "0" else "1") + h[1:]


base = t._v2_att(d, "R7", 1)
edits = []


def edit(tag, fn):
    a = copy.deepcopy(base)
    fn(a)
    edits.append((tag, a))


edit("control: clean", lambda a: None)
edit("receipt schema = arm_receipt_v1", lambda a: a["receipt"].__setitem__("schema", "coating_stage3b0_r3_arm_receipt_v1"))
edit("run_record schema = run_record_v0", lambda a: a["run_record"].__setitem__("schema", "coating_stage3b0_r3_run_record_v0"))
edit("tool hash = other version", lambda a: a["receipt"]["code_sha256"]["files"].__setitem__(TOOL, other_tool))
edit("locked core hash one hex changed", lambda a: a["receipt"]["code_sha256"]["files"].__setitem__(
    CORE, flip_hex(a["receipt"]["code_sha256"]["files"][CORE])))
edit("tool hash entry removed", lambda a: a["receipt"]["code_sha256"]["files"].pop(TOOL))
edit("frozen_pins_ok False", lambda a: a["receipt"]["code_sha256"].__setitem__("frozen_pins_ok", False))
edit("receipt input_pin changed only", lambda a: a["receipt"].__setitem__("input_pin", flip_hex(a["receipt"]["input_pin"])))
def both_pin(a):
    p = flip_hex(a["receipt"]["input_pin"])
    a["receipt"]["input_pin"] = p
    a["run_record"]["input_pin"] = p
edit("receipt + run_record input_pin changed together", both_pin)
edit("run_record arm_id = R1", lambda a: a["run_record"].__setitem__("arm_id", r1_id))
edit("receipt arm_id = R1", lambda a: a["receipt"].__setitem__("arm_id", r1_id))
edit("receipt core_result_raw arm_id = R1", lambda a: a["receipt"]["core_result_raw"].__setitem__("arm_id", r1_id))
edit("receipt arm.arm_id = R1", lambda a: a["receipt"]["arm"].__setitem__("arm_id", r1_id))
edit("run_record attempt 2 (receipt 1)", lambda a: a["run_record"].__setitem__("attempt", 2))
edit("receipt attempt 2 (entry 1)", lambda a: a["receipt"].__setitem__("attempt", 2))
edit("receipt registration other", lambda a: a["receipt"].__setitem__("registration", "coating_stage3b0_r2_7disk_baseline_v1"))
edit("receipt core_result_raw registration other", lambda a: a["receipt"]["core_result_raw"].__setitem__(
    "registration", "coating_stage3b0_r2_7disk_baseline_v1"))
edit("receipt registration_doc other", lambda a: a["receipt"].__setitem__(
    "registration_doc", "docs/reviews/coating_stage3b0_r2_registration_20261209.md"))
edit("receipt label PHYSICS", lambda a: a["receipt"].__setitem__("label", "PHYSICS"))
edit("receipt physics_result True", lambda a: a["receipt"].__setitem__("physics_result", True))
edit("run_record env_key cpu_model other", lambda a: a["run_record"]["env_key"].__setitem__("cpu_model", "other cpu"))
edit("receipt env python 3.11.0 (env_key 3.10.0)", lambda a: a["receipt"]["env"].__setitem__("python_version", "3.11.0"))
edit("run_record cause EXCEPTION (receipt none)", lambda a: a["run_record"].__setitem__("cause", "EXCEPTION"))
edit("run_record missing", lambda a: a.pop("run_record"))
edit("run_record None", lambda a: a.__setitem__("run_record", None))
edit("receipt study_scope other", lambda a: a["receipt"].__setitem__("study_scope", "STAGE3B0_R2_7DISK"))
edit("receipt arm.seed 203", lambda a: a["receipt"]["arm"].__setitem__("seed", 203))
edit("receipt core_result_raw seed 203", lambda a: a["receipt"]["core_result_raw"].__setitem__("seed", 203))
edit("receipt smoke_test True", lambda a: a["receipt"].__setitem__("smoke_test", True))
print("version", ver, "other tool hash", other_tool[:12])
for tag, a in edits:
    run(tag, a)
t.tearDownModule()
