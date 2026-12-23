import os, re, glob

SYM = "§°±²³¹½·Å×÷ΔΣαβδεθστ–—…′⁻₀₁₂₄₅₆ℹ→↔∈−∓√∥≈≠≡≤≥⏩①②③④⑤⑥⑦⑧⑨⑩⑫⑬ⓐ─▏▎▍▌▋▊▉█⚠⛔✅✓✗⟂⟨⟩"
def odd_chars(t):
    return sorted(set(c for c in t if not (" " <= c <= "~" or c in "\t\r\n" or "\uac00" <= c <= "\ud7a3" or c in SYM)))

base = "/tmp/gv_agy_1957613ef"

# 1. Scan ALL source files of stage-2 runtime/tools for non-allowed characters
sources = [
    "tools/wad/run_gb_relax_ibb.sbatch",
    "tools/wad/exit_stop_relax_ibb.sh",
    "tools/lib/qe_gpu_runtime.sh",
    "tools/electronic/watch_qe_chain_ibb.sh",
    "tools/wad/gb_rigid_separation.py",
    "tools/wad/gb_relax_parent_proofs.py",
    "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md",
]
print("=== 1. ODD CHARS IN STAGE-2 SCRIPTS/TOOLS ===")
for rel in sources:
    p = os.path.join(base, rel)
    if not os.path.exists(p):
        print(f"MISSING: {rel}")
        continue
    txt = open(p, encoding="utf-8", errors="replace").read()
    oc = odd_chars(txt)
    print(f"{rel}: {len(oc)} odd chars -> {['U+%04X(%s)' % (ord(c), c) for c in oc]}")
    for c in oc:
        # find sample lines
        hits = [(i, l.strip()[:120]) for i, l in enumerate(txt.splitlines(), 1) if c in l]
        print(f"   U+{ord(c):04X} ({repr(c)}) count={len(hits)} sample: L{hits[0][0]}: {hits[0][1]}")

# 2. Scan ALL existing dem_req03 raw and input files against SYM and NMR
NMR = r'(?:[0-9]{2}_[A-Za-z0-9_.-]+\.(?:in|out|err|receipt|postcheck|tainted)(?:\.incomplete_[0-9]{8}_[0-9]{6})?|[A-Za-z0-9_][A-Za-z0-9_-]*\.(?:txt|log|json|csv|tainted)|SHA256SUMS|PSEUDO_SHA256|RAW_SHA256SUMS)'
print("\n=== 2. EXISTING DEM_REQ03 RAW & INPUT FILES ===")
for pat in ["db/raw/dem_req03_*", "db/inputs/dem_req03_*"]:
    for d in sorted(glob.glob(os.path.join(base, pat))):
        for root, dirs, files in os.walk(d):
            for f in sorted(files):
                fp = os.path.join(root, f)
                rel = os.path.relpath(fp, base)
                b = open(fp, "rb").read()
                try:
                    t = b.decode("utf-8")
                    oc = odd_chars(t)
                except UnicodeDecodeError as e:
                    oc = [f"NON-UTF8@{e.start}"]
                nm_ok = bool(re.fullmatch(NMR, f))
                if oc or not nm_ok:
                    print(f"  {rel}: nm_ok={nm_ok}, odd={oc if isinstance(oc, list) and oc and isinstance(oc[0], str) and oc[0].startswith('NON') else ['U+%04X(%s)' % (ord(c), c) for c in oc]}")
                    if oc and not (isinstance(oc[0], str) and oc[0].startswith("NON")):
                        for c in oc[:5]:
                            for i, l in enumerate(t.splitlines(), 1):
                                if c in l:
                                    print(f"      L{i}: {l[:120]}")
                                    break

# 3. Also scan ALL QE .out/.err/.log files across the entire repo db/raw for any char outside SYM!
print("\n=== 3. ALL QE/SLURM/RAW FILES IN REPO db/raw ===")
odd_global = {}
for root, dirs, files in os.walk(os.path.join(base, "db/raw")):
    for f in files:
        if f.endswith((".out", ".err", ".log", ".txt", ".in", ".csv", ".receipt", ".postcheck", ".tainted")) or f in ("SHA256SUMS", "PSEUDO_SHA256", "RAW_SHA256SUMS"):
            fp = os.path.join(root, f)
            rel = os.path.relpath(fp, base)
            b = open(fp, "rb").read()
            try:
                t = b.decode("utf-8")
            except UnicodeDecodeError:
                odd_global.setdefault("NON-UTF8", []).append(rel)
                continue
            for c in odd_chars(t):
                k = "U+%04X(%s)" % (ord(c), repr(c))
                if k not in odd_global:
                    # find line
                    ln = next((f"L{i}: {l[:100]}" for i, l in enumerate(t.splitlines(), 1) if c in l), "")
                    odd_global[k] = [(rel, ln)]
                elif len(odd_global[k]) < 3:
                    ln = next((f"L{i}: {l[:100]}" for i, l in enumerate(t.splitlines(), 1) if c in l), "")
                    odd_global[k].append((rel, ln))
for k, v in sorted(odd_global.items()):
    print(f"  {k}: {v}")
