"""Patched frozen unload classifier raising for one arm (v0.8 net).  cwd = copy tree root."""
import sys
from copy import deepcopy
from unittest.mock import patch
sys.path.insert(0, "/tmp/claude-0/s/185331330936/scratchpad/w1h_v08_preattack_out/scripts")
import pa_common as pc
h, g = pc.h, pc.g
root, av, pins, paths, args, kw, bcalls = pc.capture()
real = g.classify_unload_fv_status
for idx, arm in ((0, "r101"), (1, "h1"), (2, "r202"), (3, "h2")):
    a = [deepcopy(x) for x in args]
    target = a[idx]["voxel_unload"]
    def boom(v, target=target):
        if v is target:
            raise RuntimeError("frozen check")
        return real(v)
    sink = {}
    try:
        with patch.object(g, "classify_unload_fv_status", side_effect=boom):
            y = h.evaluate_w1h_refine_12c_14c(*a, **dict(kw, detail_sink=sink))
        s = y["seeds"]
        print(arm, "RETURNED", y["mechanical_verdict"], y["transport_verdict"], y["tech_reasons"], y.get("check_scope"),
              "| s101", s["s101"].get("tech_reasons"), "binding_status", s["s101"].get("reuse_binding_status"),
              "| s202", s["s202"].get("tech_reasons"), "binding_status", s["s202"].get("reuse_binding_status"),
              "| detail unload", sink.get("unload_fv_status"))
    except Exception as e:  # noqa
        print(arm, "RAISED", type(e).__name__, e)
