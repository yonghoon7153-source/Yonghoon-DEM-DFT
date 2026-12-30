import sys, json, os
import types as _types
try:
    import ase.calculators.calculator  # noqa: F401
except ImportError:
    _ase = _types.ModuleType("ase")
    _calc = _types.ModuleType("ase.calculators")
    _cc = _types.ModuleType("ase.calculators.calculator")
    class _DummyCalc:
        pass
    _cc.Calculator = _DummyCalc
    _cc.all_changes = []
    sys.modules.setdefault("ase", _ase)
    sys.modules.setdefault("ase.calculators", _calc)
    sys.modules.setdefault("ase.calculators.calculator", _cc)
try:
    import build_neb_inputs  # noqa: F401
except ImportError:
    _bni = _types.ModuleType("build_neb_inputs")
    def _last_pwscf_segment(text):
        marker = "Program PWSCF"
        idx = text.rfind(marker)
        return text[idx:] if idx >= 0 else text
    _bni._last_pwscf_segment = _last_pwscf_segment
    sys.modules.setdefault("build_neb_inputs", _bni)
REPO = os.environ.get("REPO_ROOT", ".")
sys.path.insert(0, os.path.join(REPO, "tools/doping"))
import metal_site as MS

INP = os.path.join(REPO, "db/inputs/cascade_metal_site_2026_12_29")
RAW = os.path.join(REPO, "db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901")
inp = MS.load_inp(INP)

# 1. Confirm gauge W > 0.47 does NOT add a stop in gauge() or before Zn/Ge if allow=['gauge']
w_bigw = MS._World(inp, ex=dict(MS._BASE, host=+1.60))
r_bw, k_bw, wh_bw, st_bw, _ = MS._simulate(w_bigw, dict(gens=2, hop_moves=5, allow=[]))
g_bw = MS.gauge(r_bw)
print(f"B5a (allow=[]): W_gauge={MS.W_REST + g_bw['add_W']:.4f} (eps_823_lo={g_bw['eps'][823]['lo']:.4f}), gauge.stop={g_bw['stop']}, next_step=({k_bw}, {st_bw}, {wh_bw})")

# Now with allow=['gauge'], see if it proceeds to run Zn and Ge BEFORE stopping on W > 0.47!
r_bw2, k_bw2, wh_bw2, st_bw2, seq = MS._simulate(w_bigw, dict(gens=2, hop_moves=5, allow=["gauge"]))
zn_jobs = [x for x in seq if x.startswith("Zn_") or x.startswith("Ge_")]
print(f"B5b (allow=['gauge']): ran {len(zn_jobs)} Zn/Ge UMA+DFT tasks BEFORE stopping at ({k_bw2}, {st_bw2}, {wh_bw2})!")

# 2. Confirm exact NaN output of Test 07
import gzip, shutil, tempfile
_td = tempfile.mkdtemp(prefix="hb_b5_")
try:
    _inp07, _raw07 = os.path.join(_td, "inp"), os.path.join(_td, "raw")
    shutil.copytree(INP, _inp07); shutil.copytree(RAW, _raw07)
    _u = os.path.join(_raw07, "uma.jsonl.gz")
    _recs = [json.loads(l) for l in gzip.open(_u, "rt", encoding="utf-8") if l.strip()]
    for _r in _recs:
        if _r.get("c") == "Li7" and _r.get("t") == "v0":
            _r["freq_THz"][0][0] = float("nan")
    with gzip.open(_u, "wt", encoding="utf-8") as _f:
        for _r in _recs: _f.write(json.dumps(_r) + "\n")
    import hashlib
    _s = os.path.join(_raw07, "SHA256SUMS")
    _lines = []
    for _line in open(_s, encoding="utf-8"):
        _h, _fn = _line.strip().split(None, 1)
        if _fn.strip("*") == "uma.jsonl.gz":
            _h = hashlib.sha256(open(_u, "rb").read()).hexdigest()
        _lines.append(f"{_h}  {_fn}\n")
    open(_s, "w", encoding="utf-8").writelines(_lines)
    res07 = MS.read_raw(_inp07, _raw07)
finally:
    shutil.rmtree(_td, ignore_errors=True)
g07 = res07["gauge"]
print("Test 07 gauge output with NaN freq:", {k: g07[k] for k in ("X_eV_per_fu", "shift", "dvib_0_823", "eps_host", "add_W", "needs_host", "stop")})

# 3. Confirm Test 09 (NaN cost) bypasses CAP_ALL even if real cost = 999 h!
r_nan = MS.Run({}, {}, dict(gens=2, hop_moves=5, allow=[]), {"G": float("nan"), "A": 999.0}, inp["cells"])
print("Test 09b (NaN cost + 999h A):", MS.next_step(r_nan))
