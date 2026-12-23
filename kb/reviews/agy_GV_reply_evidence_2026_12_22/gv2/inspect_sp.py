import re

NEW = "/tmp/gv_agy_1957613ef"
OLD = "/tmp/gv_agy_old_39c993af3"

print("=== single_points in relax_uma_d3.py ===")
lines = open(f"{NEW}/tools/wad/relax_uma_d3.py", encoding="utf-8").readlines()
for i, l in enumerate(lines, 1):
    if "def single_points" in l:
        print("".join(f"{j}: {lines[j-1]}" for j in range(i, min(len(lines)+1, i+55))))
        break

print("=== progress.json in tools/wad ===")
for fn in ["relax_uma_d3.py", "gb_theta_uma.py", "run_gb_theta_uma_kgy.sh"]:
    for i, l in enumerate(open(f"{NEW}/tools/wad/{fn}", encoding="utf-8"), 1):
        if "progress.json" in l:
            print(f"{fn}:{i}: {l.rstrip()}")

print("\n=== Extract old §4 vs new §4 diff of shell commands (excluding RX/FMT) ===")
def get_fence(path, heading_prefix):
    t = open(path, encoding="utf-8").read()
    secs = re.split(r"(?m)^(?=## )", t)
    for s in secs:
        if s.startswith(heading_prefix):
            return re.search(r"```bash\n(.*?)\n```", s, re.S).group(1)

old4 = get_fence(f"{OLD}/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md", "## 4. ")
new4 = get_fence(f"{NEW}/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md", "## 4. ")
print("OLD §4 lines:", len(old4.splitlines()), "NEW §4 lines:", len(new4.splitlines()))
for i, l in enumerate(old4.splitlines(), 1):
    if l.startswith("B=") or l.startswith("PIN_IN=") or l.startswith("DRV_SHA=") or l.startswith("RUN_SHA=") or l.startswith("CODE_SHA=") or l.startswith("CK=") or l.startswith("VOID=") or l.startswith(" && echo \"=="):
        print(f"OLD4 L{i}: {l[:120]}")
print("---")
for i, l in enumerate(new4.splitlines(), 1):
    if l.startswith("B=") or l.startswith("PIN_IN=") or l.startswith("DRV_SHA=") or l.startswith("RUN_SHA=") or l.startswith("CODE_SHA=") or l.startswith("CK=") or l.startswith("VOID=") or l.startswith(" && echo \"=="):
        print(f"NEW4 L{i}: {l[:120]}")