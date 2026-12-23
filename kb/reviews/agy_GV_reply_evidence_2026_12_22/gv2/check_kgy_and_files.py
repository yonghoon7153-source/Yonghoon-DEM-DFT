import re, ipaddress

NEW = "/tmp/gv_agy_1957613ef"

print("=== 1. Check 'kgy' (case-insensitive) in runner (prod) and gb_theta_uma.py (v1) ===")
runner = open(f"{NEW}/tools/wad/run_gb_theta_uma_kgy.sh", encoding="utf-8").read().split("selftest() {")[0]
for i, l in enumerate(runner.splitlines(), 1):
    if re.search(r"kgy", l, re.I) and not l.lstrip().startswith("#"):
        print(f"  runner L{i}: {l.strip()}")

driver = open(f"{NEW}/tools/wad/gb_theta_uma.py", encoding="utf-8").read()
for i, l in enumerate(driver.splitlines(), 1):
    if re.search(r"kgy", l, re.I) and not l.lstrip().startswith("#"):
        print(f"  driver L{i}: {l.strip()[:120]}")

print("\n=== 2. Check all files created/written by runner (prod) ===")
for i, l in enumerate(runner.splitlines(), 1):
    if any(k in l for k in (">", "cp ", "mv ", "mkdir", "tee", "touch")):
        s = l.strip()
        if not s.startswith("#") and any(k in s for k in ("out/", ".txt", ".log", ".csv", ".json", ".pid", ".sha256", "RAW", "MANIFEST", "proof", "STOPPED", "err", "tainted")):
            print(f"  runner L{i}: {s[:140]}")

print("\n=== 3. Check all print/write calls in v1_load, v1_run, single_points, make_calc_bound ===")
lines = driver.splitlines()
for start, end, label in [(250, 398, "helpers/Progress"), (450, 840, "bind/v1_load/v1_run")]:
    print(f"--- driver {label} (L{start}-{end}) ---")
    for i in range(start, min(end, len(lines)+1)):
        s = lines[i-1].strip()
        if any(k in s for k in ("print(", "open(", "_seal", "_dump", "_atomic", "Progress", ".set(", ".stage(", ".say(")):
            print(f"  L{i}: {s[:140]}")