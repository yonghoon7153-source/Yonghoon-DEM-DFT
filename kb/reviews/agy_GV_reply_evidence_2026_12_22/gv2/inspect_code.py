import os, re, json

NEW = "/tmp/gv_agy_1957613ef"
OLD = "/tmp/gv_agy_old_39c993af3"

print("=== 1. OLD 39c993af3 headings ===")
with open(f"{OLD}/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md", encoding="utf-8") as f:
    for i, line in enumerate(f, 1):
        if line.startswith("## "):
            print(f"L{i}: {line.rstrip()}")

print("\n=== 2. gb_theta_uma.py defs & V1 symbols ===")
with open(f"{NEW}/tools/wad/gb_theta_uma.py", encoding="utf-8") as f:
    lines = f.readlines()
for i, line in enumerate(lines, 1):
    if re.match(r"^(def |class )", line) and any(k in line.lower() for k in ("v1", "judge", "seal", "progress", "home", "scrub", "main", "ckpt", "checkpoint", "gate", "run")):
        print(f"L{i}: {line.rstrip()}")

print("\n=== 3. theta_v1_kgy_pins.py defs ===")
with open(f"{NEW}/tools/wad/theta_v1_kgy_pins.py", encoding="utf-8") as f:
    for i, line in enumerate(f, 1):
        if re.match(r"^(def |class )", line):
            print(f"L{i}: {line.rstrip()}")

print("\n=== 4. Non-ASCII chars in runner & gb_theta_uma.py & theta_v1_kgy_pins.py ===")
SYM = "§°±²³¹½·Å×÷ΔΣαβδεθστ–—…′⁻₀₁₂₄₅₆ℹ→↔∈−∓√∥≈≠≡≤≥⏩①②③④⑤⑥⑦⑧⑨⑩⑫⑬ⓐ─▏▎▍▌▋▊▉█⚠⛔✅✓✗⟂⟨⟩"
def odd(t):
    return sorted({c for c in t if not (" " <= c <= "~" or c in "\t\r\n" or "\uac00" <= c <= "\ud7a3" or c in SYM)})

for rel in [
    "tools/wad/run_gb_theta_uma_kgy.sh",
    "tools/wad/gb_theta_uma.py",
    "tools/wad/theta_v1_kgy_pins.py",
    "tools/wad/gb_csl_bicrystal.py",
    "tools/wad/gb_rigid_separation.py",
    "tools/wad/relax_uma_d3.py",
    "tools/wad/se_sym_slab.py",
]:
    p = f"{NEW}/{rel}"
    if not os.path.exists(p):
        continue
    t = open(p, encoding="utf-8").read()
    t_prod = t.split("selftest() {")[0] if rel.endswith("run_gb_theta_uma_kgy.sh") else t
    o = odd(t_prod)
    print(f"  {rel}: {len(o)} odd chars ->", [(f"U+{ord(c):04X}", repr(c)) for c in o])