import json, re

NEW = "/tmp/gv_agy_1957613ef"
SYM = "§°±²³¹½·Å×÷ΔΣαβδεθστ–—…′⁻₀₁₂₄₅₆ℹ→↔∈−∓√∥≈≠≡≤≥⏩①②③④⑤⑥⑦⑧⑨⑩⑫⑬ⓐ─▏▎▍▌▋▊▉█⚠⛔✅✓✗⟂⟨⟩"
def odd(t):
    return [(f"U+{ord(c):04X}", repr(c)) for c in sorted(set(t)) if not (" " <= c <= "~" or c in "\t\r\n" or "\uac00" <= c <= "\ud7a3" or c in SYM)]

print("=== 1. 010_0.25/manifest.json ===")
man_p = f"{NEW}/db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/manifest.json"
man_t = open(man_p, encoding="utf-8").read()
print("manifest odd chars:", odd(man_t))
man = json.loads(man_t)
print("manifest name:", repr(man.get("name")), "keys:", list(man.keys()))

print("\n=== 2. gb_theta_uma.py constants (L130-240) ===")
lines = open(f"{NEW}/tools/wad/gb_theta_uma.py", encoding="utf-8").readlines()
for i in range(130, 240):
    l = lines[i-1]
    if any(k in l for k in ("V1_", "CARD", "SEAL", "STAGES", "SCHEMA", "CKPT")):
        print(f"L{i}: {l.rstrip()}")
        o = odd(l)
        if o: print("   ODD:", o)

print("\n=== 3. gb_theta_uma.py make_calc_bound (L540-630) ===")
for i in range(540, 635):
    l = lines[i-1]
    o = odd(l)
    if o:
        print(f"L{i} ODD {o}: {l.rstrip()}")

print("\n=== 4. run_gb_theta_uma_kgy.sh node.txt & gates.txt lines (L390-480) ===")
rlines = open(f"{NEW}/tools/wad/run_gb_theta_uma_kgy.sh", encoding="utf-8").readlines()
for i in range(390, 480):
    print(f"L{i}: {rlines[i-1].rstrip()}")

print("\n=== 5. Check real relax_uma_d3.py UMA proof/calc info dicts for odd chars or 'kgy' ===")
ulines = open(f"{NEW}/tools/wad/relax_uma_d3.py", encoding="utf-8").readlines()
for i, l in enumerate(ulines, 1):
    o = odd(l)
    if o:
        print(f"relax_uma_d3.py L{i} ODD {o}: {l.rstrip()[:120]}")