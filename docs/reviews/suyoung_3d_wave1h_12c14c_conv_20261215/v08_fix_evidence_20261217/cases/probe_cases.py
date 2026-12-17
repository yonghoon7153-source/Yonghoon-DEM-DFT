"""v0.8 evidence section 3: replay the test_70 / test_71 sub-cases on one tree and print every outcome (no assertion
stops it).  argv[1] = the tree root; run from <tree>/scripts with python3 -B.  The helpers come from the v0.8 test file,
so the v0.7 tree is the v0.7 tool beside the v0.8 commit's test file."""
import copy
import json
import sys
from decimal import Decimal
from pathlib import Path
from unittest import mock

root = Path(sys.argv[1])
sys.path.insert(0, str(root / "scripts"))
import numpy as np  # noqa: E402
import test_suyoung_3d_wave1h as t  # noqa: E402

w1h = t._import_w1h()
w1g = t.w1g
print("tool", w1h.WAVE1H_TOOL_VERSION)


def short(res):
    if "mechanical_verdict" in res:
        return dict(m=res["mechanical_verdict"], t=res["transport_verdict"], code=res["tech_reasons"][:3],
                    scope=res["check_scope"], withheld=res["numbers_withheld"])
    return dict(status=res["status"], reasons=res["reasons"][:3])


def show(tag, fn):
    try:
        out = fn()
        print(tag, json.dumps(out, default=str))
    except Exception as e:  # noqa: BLE001
        print(tag, "EXC", type(e).__name__, str(e)[:80])


tc = t.TestV08ApiEntryCopy("test_70_api_records_are_read_through_one_plain_copy")
with tc._cli_call(w1h) as (args, kw):

    def replay(change, patches=()):
        a = list(copy.deepcopy(args))
        change(a)
        sink = {}
        with mock.patch.object(w1h, "read_npz_identity_w1h", wraps=w1h.read_npz_identity_w1h) as npz:
            res = w1h.evaluate_w1h_refine_12c_14c(*a, **dict(kw, detail_sink=sink))
        d = short(res)
        d["npz"] = npz.call_count
        d["comp_h1"] = res["completion_class"]["h1"]
        d["unload_h1"] = res.get("unload_fv_status", {}).get("h1")
        return d

    def tiny(old):
        old["ke_am_over_wext_target"] = Decimal("-1e-400")
        return t._record_text(old)

    show("control", lambda: replay(lambda a: None))
    for i, name in ((1, "h1"), (0, "r101")):
        show(f"record-tiny-{name}", lambda: replay(t._set_at((i,), tiny)))
        show(f"carrier-{name}", lambda: replay(t._set_at((i,), "carrier")))
    for i, name in ((1, "h1"), (0, "r101"), (2, "r202"), (3, "h2")):
        show(f"t16-record-{name}", lambda: replay(t._set_at((i, "tau2_geom16"), lambda old: t._record_text(old))))
        show(f"t16-carrier-{name}", lambda: replay(t._set_at((i, "tau2_geom16"), "carrier")))
    for path, val, tag in ((("nonfinite_count",), t._TextCount("0"), "nf-TextCount0"),
                           (("nonfinite_count",), t._ReadCount("0.9"), "nf-ReadCount0.9"),
                           (("nonfinite_count",), t._ReadCount("-1e-400"), "nf-ReadCount-1e-400"),
                           (("voxel_load", "downsample_used"), t._ReadCount("1.9"), "ds-ReadCount1.9")):
        t._ReadCount.calls = []
        show(tag, lambda: dict(replay(t._set_at((1,) + path, val)), int_calls=len(t._ReadCount.calls)))
    show("status-np-str", lambda: replay(t._set_at((1, "status"), lambda old: np.str_(old))))
    show("unload-map", lambda: replay(t._set_at((1, "voxel_unload"), t._TextMap("u"))))
    show("unload-text", lambda: replay(t._set_at((1, "voxel_unload"), "u")))

    a = list(copy.deepcopy(args))
    target = a[1]["voxel_unload"]
    real = w1g.classify_unload_fv_status

    def fails_on_h1(v):
        if v is target:
            raise RuntimeError("frozen check")
        return real(v)

    def inject():
        with mock.patch.object(w1g, "classify_unload_fv_status", side_effect=fails_on_h1):
            res = w1h.evaluate_w1h_refine_12c_14c(*a, **dict(kw, detail_sink={}))
        return dict(short(res), s202=res["seeds"]["s202"]["tech_reasons"])

    show("unload-raises", inject)
    for i, name in ((1, "h1"), (0, "r101")):
        t._RootLookup.lookups = []
        show(f"bad-root-{name}", lambda: dict(replay(t._set_at((i,), t._RootLookup())),
                                              lookups=list(t._RootLookup.lookups)))

sealed = json.loads((t.STAGE1_DIR / "post_stage1" / f"t16_{t.G1}.json").read_text(encoding="utf-8"))


def bind(s, y):
    return short(w1h.check_reuse_binding_w1h(s, y, arm_name=t.G1))


show("bind-control", lambda: bind(sealed, t._w1h_recompute(w1h, sealed)))
y = t._w1h_recompute(w1h, sealed, Decimal("1e-400"))
wrapper = t._TextMap("carrier")
wrapper.get, wrapper.items = y["c1r_roll"].get, y["c1r_roll"].items
y["c1r_roll"] = wrapper
show("bind-recomputed-c1r-textmap", lambda: bind(sealed, y))
s = copy.deepcopy(sealed)
s["c1r_roll"].update(status="EXACT_FULL_F64", rel_tau2_raw=Decimal("1e-400"), abs_phi_raw=0.0)
wrapper = t._TextMap("carrier")
wrapper.get, wrapper.items = s["c1r_roll"].get, s["c1r_roll"].items
s["c1r_roll"] = wrapper
show("bind-sealed-c1r-textmap", lambda: bind(s, t._w1h_recompute(w1h, sealed)))
show("bind-recomputed-whole-record",
     lambda: bind(sealed, t._record_text(t._w1h_recompute(w1h, sealed, Decimal("1e-400")))))
show("bind-sealed-whole-record", lambda: bind(t._record_text(copy.deepcopy(sealed)), t._w1h_recompute(w1h, sealed)))
pin_bytes = str(w1h.WAVE1H_REUSE_12C[t.G1]["npz_bytes"])
y = t._w1h_recompute(w1h, sealed)
y["w1h_provenance"]["input_npz"]["bytes_after"] = t._TextCount(pin_bytes)
show("bind-bytes_after-TextCount", lambda: bind(sealed, y))
for s_, y_, tag in ((sealed, t._RootLookup(), "bind-badroot-recomputed"),
                    (t._RootLookup(), t._w1h_recompute(w1h, sealed), "bind-badroot-sealed")):
    t._RootLookup.lookups = []
    show(tag, lambda: dict(bind(s_, y_), lookups=list(t._RootLookup.lookups)))
