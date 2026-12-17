"""Pre-attack API battery for Wave 1H v0.7 / v0.8 (direct Python API only).  Usage: python3 -B attack_api.py [group..]
Run with cwd = a copy tree root.  Synthetic fixtures only."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pa_common as c
from pa_common import (h, g, t, np, Decimal, Fraction, deepcopy, patch, CALLS, TextCount, ReadCount, TextMap, Record,
                       record, SpyMap, Spy, KeyText, FmtText, MroText, MroDict, DictSub, ListSub, Root, GA, log,
                       run_eval, run_binding)

GROUPS = sys.argv[1:] or ["V", "B", "C", "D", "E", "F"]
root, av, pins, paths, ARGS, KW, BCALLS = c.capture()
P1 = patch.object(h, "WAVE1H_REUSE_12C", pins)
print(json.dumps({"tool_version": h.WAVE1H_TOOL_VERSION, "has_norm": hasattr(h, "_normalized_record_w1h")}))


def fresh():
    return list(deepcopy(ARGS)), dict(KW)


def with_h1(name, fn, **extra):
    a, k = fresh()
    a[1] = fn(a[1]) or a[1]
    return run_eval(name, a, k, **extra)


if "V" in GROUPS:
    log("vocab", scopes=len(h.WAVE1H_REASON_SCOPES), codes=len(h.WAVE1H_REASON_CODES),
        codes_sha=__import__("hashlib").sha256("\n".join(sorted(h.WAVE1H_REASON_CODES)).encode()).hexdigest()[:16],
        scopes_sha=__import__("hashlib").sha256("\n".join(sorted(h.WAVE1H_REASON_SCOPES)).encode()).hexdigest()[:16])
    run_eval("ok", *fresh())

if "B" in GROUPS:
    # B: values whose own class attribute or methods disagree with type(), at places other than Codex's
    def b1(x):
        x["voxel_load"]["downsample_used"] = ReadCount("1")
    with_h1("B1-int-field-text-1-voxel_load.downsample_used", b1)

    def b2(x):
        off = x["tau2_geom16"]["offsets"][1]
        off["tau2_bulk_fv"] = Decimal("-1e-400")
        x["tau2_geom16"]["offsets"][1] = record(off)
    with_h1("B2-offset-as-record-text-with-tiny", b2)

    def b3(x):
        vl = x["voxel_load"]
        vl["downsample_used"] = 3
        x["voxel_load"] = record(vl)
    with_h1("B3-voxel_load-as-record-text-ds3", b3)

    def b4(x):
        x["tau2_geom16"]["w1h_provenance"] = record(x["tau2_geom16"]["w1h_provenance"])
    with_h1("B4-provenance-as-record-text", b4)

    def b5(x):
        x["tau2_geom16"]["w1h_run"] = record(x["tau2_geom16"]["w1h_run"])
    with_h1("B5-run-stamp-as-record-text", b5)

    def b6(x):
        x["tau2_geom16"] = record(x["tau2_geom16"])
    with_h1("B6-t16-as-record-text", b6)

    def b7(x):
        x[KeyText("CANARY_key")] = 1
    with_h1("B7-top-key-text-subclass", b7)

    def b7b(x):
        x["voxel_load"][KeyText("CANARY_key")] = TextMap("u")
        x["voxel_load"]["downsample_used"] = ReadCount("1")
    with_h1("B7b-nested-key-text-subclass-plus-textmap", b7b)

    def b8(x):
        return DictSub(x)
    with_h1("B8-top-dict-subclass", b8)

    def b8b(x):
        return MroDict(x)
    with_h1("B8b-top-dict-subclass-mro-without-dict", b8b)

    def b9(x):
        return Root()
    with_h1("B9-top-class-property", b9)

    def b10(x):
        return GA()
    with_h1("B10-top-getattribute-counter", b10)

    def b11(x):
        x["voxel_load"] = SpyMap("u")
    with_h1("B11-voxel_load-class-property-text", b11)

    def b12(x):
        x["voxel_load"] = Spy("u")
    with_h1("B12-voxel_load-getattribute-text", b12)

    def b13(x):
        x["name"] = FmtText(x["name"])
        x["pack_sha256"] = FmtText(x["pack_sha256"])
    with_h1("B13-name-pack-own-str-format-repr", b13)

    def b14(x):
        x["name"] = MroText(x["name"])
    with_h1("B14-name-text-mro-without-str", b14)

    def b15(x):
        x["window_box_CANARY"] = 1
        x["tau2_geom16"]["window_box"] = (ReadCount(str(x["tau2_geom16"]["window_box"][0])),
                                          ReadCount(str(x["tau2_geom16"]["window_box"][1])))
    with_h1("B15-window_box-tuple-of-int-claiming-text", b15)

    def b16(x):
        x["voxel_load"]["CANARY_list"] = ListSub([TextMap("u")])
    with_h1("B16-list-subclass-holding-textmap", b16)

    def b17(x):
        x["nonfinite_count"] = np.str_("0")
    with_h1("B17-count-np-str", b17)

    class NpText(np.str_):
        __class__ = int
    def b18(x):
        x["nonfinite_count"] = NpText("0")
    with_h1("B18-count-np-str-subclass-class-int", b18)

    def b19(x):
        x["reached_target"] = TextCount("True")
    with_h1("B19-bool-field-text-class-int", b19)

    def b20(x):
        x["seed"] = ReadCount(str(x["seed"]))
    with_h1("B20-seed-text-class-int", b20)

    def b21(x):
        x["tau2_geom16"]["c1r_roll"] = record(x["tau2_geom16"]["c1r_roll"])
    with_h1("B21-14c-t16-c1r-as-record-text", b21)

    def b22(x):
        x["voxel_unload"] = record({"fv_converged": True, "se_percolating": True})
    with_h1("B22-voxel_unload-record-text-get", b22)

if "C" in GROUPS:
    def c1(x):
        s = {"CANARY_t": TextMap("u")}
        x["voxel_load"]["CANARY_a"] = s
        x["voxel_unload"]["CANARY_b"] = s
    y, sink = with_h1("C1-shared-subdict-with-text", c1)

    def c2(x):
        s = {"CANARY_t": TextMap("u")}
        s["self"] = s
        x["voxel_load"]["CANARY_loop"] = s
    with_h1("C2-self-loop-with-text", c2)

    def c3(x):
        A, M = {}, {}
        A["m"] = M
        M["back"] = A
        M["CANARY_t"] = np.str_("u")
        x["CANARY_p"] = A
        x["CANARY_q"] = M
    with_h1("C3-path-dependent-loop", c3)

    def c3b(x):  # same without the text subclass (v0.8 keeps identity)
        A, M = {}, {}
        A["m"] = M
        M["back"] = A
        x["CANARY_p"] = A
        x["CANARY_q"] = M
    with_h1("C3b-path-dependent-loop-plain", c3b)

    def c4(x):
        deep = TextMap("u")
        for _ in range(50000):
            deep = {"d": deep}
        x["CANARY_deep"] = deep
    t0 = time.time()
    with_h1("C4-deep-50000-text-at-bottom", c4)
    log("C4-time", seconds_over_2=(time.time() - t0) > 2.0)

    def c5(x):
        L = [TextMap("u")]
        L.append(L)
        x["CANARY_a"] = L
        x["CANARY_b"] = L
    with_h1("C5-shared-looped-list", c5)

    a, k = fresh()
    a[3] = a[1]
    run_eval("C6-same-object-h1-h2", a, k)

    a, k = fresh()
    a[1]["voxel_load"]["CANARY_np"] = np.str_("x")
    a[3] = a[1]
    run_eval("C7-same-object-h1-h2-with-np-str", a, k)

if "D" in GROUPS:
    seen = []
    real = g.classify_unload_fv_status

    def spy(v):
        seen.append(type(v).__name__)
        return real(v)
    vals = [
        ("dict-ok", lambda: {"fv_converged": True, "se_percolating": True}),
        ("dict-nonconv", lambda: {"fv_converged": False}),
        ("dict-none", lambda: {"fv_converged": None}),
        ("dict-int1", lambda: {"fv_converged": 1, "se_percolating": 1}),
        ("dict-empty", lambda: {}),
        ("dict-int-key", lambda: {1: 2, "fv_converged": True, "se_percolating": True}),
        ("dict-keytext", lambda: {KeyText("fv_converged"): True, "se_percolating": True}),
        ("dictsub", lambda: DictSub(fv_converged=True, se_percolating=True)),
        ("mrodict", lambda: MroDict(fv_converged=True, se_percolating=True)),
        ("list", lambda: []), ("tuple", lambda: ()), ("text-empty", lambda: ""), ("text", lambda: "x"),
        ("np-str", lambda: np.str_("x")), ("textmap", lambda: TextMap("u")),
        ("record-ok", lambda: record({"fv_converged": True, "se_percolating": True})),
        ("record-nonconv", lambda: record({"fv_converged": False})),
        ("spymap", lambda: SpyMap("u")), ("none", lambda: None), ("int0", lambda: 0), ("decimal", lambda: Decimal("1")),
        ("float", lambda: 1.5), ("np-float64", lambda: np.float64(1.5)), ("fraction", lambda: Fraction(1, 2)),
        ("np-array", lambda: np.array([1, 2])), ("root", lambda: Root()), ("ga", lambda: GA()),
        ("mrotext", lambda: MroText("x")), ("bool", lambda: True),
    ]
    with patch.object(g, "classify_unload_fv_status", side_effect=spy):
        for nm, mk in vals:
            seen.clear()
            a, k = fresh()
            a[1]["voxel_unload"] = mk()
            y, sink = run_eval("D-unload-" + nm, a, k)
            log("D-unload-" + nm + "-classifier-arg-types", types=list(seen))
        seen.clear()
        a, k = fresh()
        del a[1]["voxel_unload"]
        run_eval("D-unload-missing", a, k)
        log("D-unload-missing-classifier-arg-types", types=list(seen))

if "E" in GROUPS:
    (s0, r0), bk = BCALLS[0]
    def fb():
        return deepcopy(s0), deepcopy(r0), dict(bk)
    s, r, k = fb(); run_binding("E0-ok", (s, r), k)
    s, r, k = fb(); run_binding("E1-recomputed-as-record-text", (s, record(r)), k)
    s, r, k = fb(); run_binding("E2-sealed-as-record-text", (record(s), r), k)
    s, r, k = fb(); r["w1h_provenance"] = record(r["w1h_provenance"]); run_binding("E3-provenance-record-text", (s, r), k)
    s, r, k = fb(); r["offsets"][3] = record(r["offsets"][3]); s["offsets"][3] = record(s["offsets"][3])
    run_binding("E4-offset3-both-record-text", (s, r), k)
    s, r, k = fb(); r["w1h_run"] = record(r["w1h_run"]); run_binding("E5-run-stamp-record-text", (s, r), k)
    s, r, k = fb(); r["c1r_roll"]["rel_tau2_raw"] = ReadCount("1e-400"); r["c1r_roll"]["status"] = "EXACT_FULL_F64"
    r["c1r_roll"]["abs_phi_raw"] = 0
    run_binding("E6-c1r-rel-text-class-int-tiny", (s, r), k)
    s, r, k = fb(); run_binding("E7-recomputed-dict-subclass", (s, DictSub(r)), k)
    s, r, k = fb(); run_binding("E8-recomputed-class-property", (s, Root()), k)
    s, r, k = fb(); r["offsets"][0][KeyText("CANARY")] = 1; run_binding("E10-offset-key-text-subclass", (s, r), k)
    s, r, k = fb(); r["rc"] = ReadCount("0"); run_binding("E11-rc-text-class-int", (s, r), k)
    s, r, k = fb(); r["w1h_provenance"]["input_npz"]["bytes"] = ReadCount(str(r["w1h_provenance"]["input_npz"]["bytes"]))
    run_binding("E12-bytes-text-class-int", (s, r), k)
    s, r, k = fb(); r["w1h_window"] = record({"rule": h.WAVE1H_WINDOW_RULE}); run_binding("E13-window-record-text", (s, r), k)
    s, r, k = fb(); r["c1r_roll"]["status"] = np.str_(r["c1r_roll"]["status"]); run_binding("E14-c1r-status-np-str", (s, r), k)
    s, r, k = fb(); r["CANARY_t"] = np.str_("x")
    rn = h._normalized_record_w1h(r) if hasattr(h, "_normalized_record_w1h") else None
    log("E15-copy-shares-unchanged-parts", top_new=(rn is not r) if rn is not None else None,
        offsets_shared=(rn["offsets"] is r["offsets"]) if rn is not None else None,
        prov_shared=(rn["w1h_provenance"] is r["w1h_provenance"]) if rn is not None else None)

if "F" in GROUPS:
    # caller-argument code that runs after the pair's walk (A-10: caller's own objects) - is the copy a snapshot?
    class MutPath(os.PathLike):
        def __init__(self, p, fn):
            self.p, self.fn, self.n = str(p), fn, 0

        def __fspath__(self):
            self.n += 1
            if self.n == 1:
                CALLS.append("fspath-mutate")
                self.fn()
            return self.p

    a, k = fresh()
    orig = a[1]
    k["npz_h1"] = MutPath(k["npz_h1"], lambda: orig.__setitem__("ke_am_over_wext_target", Decimal("-1e-400")))
    run_eval("F1-fspath-mutates-top-KE-after-walk", a, k)

    a, k = fresh()
    a[1]["ke_am_over_wext_target"] = Decimal("-1e-400")
    run_eval("F1-control-KE-tiny-given", a, k)

    a, k = fresh()
    orig = a[1]
    orig["CANARY_np"] = np.str_("x")    # v0.8: the top dict is rebuilt, the nested dicts keep identity
    k["npz_h1"] = MutPath(k["npz_h1"], lambda: orig.__setitem__("ke_am_over_wext_target", Decimal("-1e-400")))
    run_eval("F2-fspath-mutates-top-KE-record-with-np-str", a, k)

    a, k = fresh()
    orig = a[1]
    orig["CANARY_np"] = np.str_("x")
    k["npz_h1"] = MutPath(k["npz_h1"], lambda: orig["voxel_load"].__setitem__("downsample_used", Decimal("1E-400")))
    run_eval("F3-fspath-mutates-shared-nested-record-with-np-str", a, k)

    a, k = fresh()
    a[1]["voxel_load"]["downsample_used"] = Decimal("1E-400")
    run_eval("F3-control-ds-tiny-given", a, k)

    class MutAdopted(dict):
        def get(self, key, d=None):
            if key == "producer_sha256" and not CALLS.count("adopted-mutate"):
                CALLS.append("adopted-mutate")
                self.target["c1r_roll"]["rel_tau2_raw"] = Decimal("1E-400")
            return dict.get(self, key, d)
    (s0, r0), bk = BCALLS[0]
    s, r = deepcopy(s0), deepcopy(r0)
    ad = MutAdopted(bk["adopted_tools"])
    ad.target = r
    run_binding("F4-adopted-get-mutates-recompute-after-walk", (s, r), dict(bk, adopted_tools=ad))
    s, r = deepcopy(s0), deepcopy(r0)
    r["c1r_roll"]["rel_tau2_raw"] = Decimal("1E-400")
    run_binding("F4-control-c1r-tiny-given", (s, r), dict(bk))
