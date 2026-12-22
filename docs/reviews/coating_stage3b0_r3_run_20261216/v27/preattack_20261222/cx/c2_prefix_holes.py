"""C2: every history of up to 4 runs of one arm (class x pin x software environment), classes canned: a run that the tool's OWN permission
refused at its prefix, and yet the final evaluation takes a later run as OK ('a refused run leaves no trace').  Also the reverse:
every step was allowed, but the finished history is closed for another reason than the last run's class."""
from common import *
import itertools, collections
aid = AID["R1"]
specs, by_id = drv.arm_specs(), drv.spec_by_id()
CLS = ("OK", "FAIL", "TECH_ARM", "TECH_RESOURCE", "TECH_TOOL")
def key(e):
    return {"python_version": f"3.10.{'AB'.index(e)}", "numpy_version": "1.26.4", "blas_name": "synthetic", "blas_version": ["1"],
            "blas_core": "synthetic", "cpu_model": "synthetic"}
def canned(receipt, rr, spec, *, folder_attempt=None, **_k):
    ident = {"nonfinite_first": {"reason": "NONFINITE_STEP_VALUE", "site": "step", "path": "j_bn", "phase": "PINCH", "phase_step": 3 + rr["idn"], "step": 3 + rr["idn"], "kind": "nan"}}
    return {"attempt": folder_attempt, "input_pin": rr["input_pin"], "env_key": rr["env_key"], "class": rr["cls"], "pin_verified": True, "receipt_sha256": None,
            "tech_reasons": [], "tech_reasons_tool": [], "fail_reasons": [], "fail_gate": "L", "identity": ident if rr["cls"] == "TECH_ARM" else None, "gates": {}}
def inp(h):
    return {aid: [{"attempt": i, "receipt": None, "receipt_sha256": None, "run_record": {"cls": c, "input_pin": p * 64, "env_key": key(e), "idn": i % 2}}
                  for i, (c, p, e) in enumerate(h, 1)]}
holes, closed, n = collections.Counter(), collections.Counter(), 0
ex = {}
cache = {}
def allowed(h, nxt):
    k = (h, nxt[1], nxt[2])
    if k not in cache:
        with mock.patch.object(drv, "env_record", lambda: key(nxt[2])):
            r = drv.rerun_allowed(inp(h), aid, pin=nxt[1] * 64)
        cache[k] = (bool(r["allowed"]), r.get("reason"))
    return cache[k]
with mock.patch.object(drv, "classify_attempt", canned), mock.patch.object(drv, "arm_specs", lambda **_k: specs), mock.patch.object(drv, "spec_by_id", lambda: by_id), \
        mock.patch.object(drv, "env_change_allowed_now", lambda *_a, **_k: {"allowed": False}), mock.patch.object(drv, "env_key", lambda e: e):
    runs = [(c, p, e) for c in CLS for p in "123" for e in "AB"]
    first = [(c, "1", "A") for c in CLS]
    for L in (2, 3, 4):
        for h in itertools.product(first, *([runs] * (L - 1))):
            if L == 4 and h[-1][0] != "OK":
                continue                      # the last run clean: could it be a PASS?
            pins = [x[1] for x in h]
            if any(p == "3" for p in pins) and "2" not in pins: continue
            n += 1
            steps = [allowed(h[:i], h[i]) for i in range(1, L)]
            fin = drv.resolve_suite(inp(h))["per_arm"][aid]
            good = all(s[0] for s in steps)
            if not good and fin["class"] == "OK":
                pat = " > ".join(f"{c}@{p}{e}" for c, p, e in h)
                k = " > ".join(f"{c}" + ("" if i == 0 else ("(same pin)" if h[i-1][1] == p else "(new pin)")) + ("" if i == 0 or h[i-1][2] == e else "(other env)") for i, (c, p, e) in enumerate(h))
                holes[k] += 1; ex.setdefault(k, (pat, [s for s in steps if not s[0]][:1]))
            if good and h[-1][0] == "OK" and fin["class"] != "OK":
                closed[(tuple(x[0] for x in h), (fin.get("tech_reasons") or [None])[0])] += 1
print(VNAME, "histories", n, "| a refused run without a trace (final class OK):", sum(holes.values()), "in", len(holes), "patterns")
for k, v in sorted(holes.items(), key=lambda x: (len(x[0]), x[0]))[:14]:
    print("   ", v, k, "| e.g.", ex[k][0], "| refused step:", ex[k][1])
print("   allowed at every step but closed after a clean last run:", dict(list(closed.items())[:8]))
