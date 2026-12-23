import re

NEW = "/tmp/gv_agy_1957613ef"
SYM = "§°±²³¹½·Å×÷ΔΣαβδεθστ–—…′⁻₀₁₂₄₅₆ℹ→↔∈−∓√∥≈≠≡≤≥⏩①②③④⑤⑥⑦⑧⑨⑩⑫⑬ⓐ─▏▎▍▌▋▊▉█⚠⛔✅✓✗⟂⟨⟩"
def odd(t):
    return sorted({c for c in t if not (" " <= c <= "~" or c in "\t\r\n" or "\uac00" <= c <= "\ud7a3" or c in SYM)})

for rel in ["tools/wad/gb_theta_uma.py", "tools/wad/gb_csl_bicrystal.py", "tools/wad/relax_uma_d3.py", "tools/wad/se_sym_slab.py"]:
    print(f"=== ODD LINES IN {rel} ===")
    for i, line in enumerate(open(f"{NEW}/{rel}", encoding="utf-8"), 1):
        o = odd(line)
        if o:
            print(f"  L{i}: {[f'U+{ord(c):04X}' for c in o]} | {line.rstrip()[:120]}")

print("\n=== ALL FILES WRITTEN BY run_gb_theta_uma_kgy.sh (prod) ===")
t = open(f"{NEW}/tools/wad/run_gb_theta_uma_kgy.sh", encoding="utf-8").read().split("selftest() {")[0]
for i, line in enumerate(t.splitlines(), 1):
    if any(k in line for k in ("R/", "> ", ">>", "tee ", "progress", "gpumem", "gpu_ours", "gpu_util", "done.txt", "node.txt", "gates.txt", "chain.log", "run.log", "preflight.log", "STOPPED", "manifest", "MANIFEST", "proof")):
        print(f"  L{i}: {line.rstrip()}")