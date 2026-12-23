import ipaddress, json, re, subprocess, unicodedata

NEW = "/tmp/gv_agy_1957613ef"

print("=== 1. Inspect every char in SYM ===")
SYM = "§°±²³¹½·Å×÷ΔΣαβδεθστ–—…′⁻₀₁₂₄₅₆ℹ→↔∈−∓√∥≈≠≡≤≥⏩①②③④⑤⑥⑦⑧⑨⑩⑫⑬ⓐ─▏▎▍▌▋▊▉█⚠⛔✅✓✗⟂⟨⟩"
print("SYM len:", len(SYM), "unique:", len(set(SYM)))
for c in SYM:
    cat = unicodedata.category(c)
    if cat.startswith(("C", "Z", "M")):
        print("  SUSPICIOUS:", f"U+{ord(c):04X}", cat, unicodedata.name(c, "?"))
print("  (suspicious check done)")

print("\n=== 2. git rev-parse --local-env-vars ===")
out = subprocess.check_output(["git", "rev-parse", "--local-env-vars"], text=True)
print(out.strip())

print("\n=== 3. Test ips_in on tricky IPv6 strings ===")
RUN = re.compile(r"[0-9A-Za-z_.:%-]+")
def addr(w):
    try: return ipaddress.ip_address(w)
    except ValueError: return None
def ips_in(t):
    out = set()
    for m in RUN.finditer(t):
        w = m.group(0)
        if ":" not in w: continue
        cut = [i for i, c in enumerate(w) if c in "_.:%-"]
        for a in [0] + [i + 1 for i in cut]:
            for b in cut + [len(w)]:
                if a < b <= a + 64:
                    x = addr(w[a:b])
                    if isinstance(x, ipaddress.IPv6Address):
                        out.add(x)
    return out

for s in [
    "2001:db8::1",
    "[2001:db8::1]:443",
    "fe80::1%eth0",
    "ip2001:0db8:0000:0000:0000:0000:0000:0001",
    "2001:0db8:0000:0000:0000:0000:0000:0001z",
    "ip2001:0db8:85a3:0000:0000:8a2e:0370:7334",
    "host::1",
    "addr::ffff:c000:0201",
    "x2001:db8::1",
    "2001:db8::1z",
    "v6=2001:0db8:0000:0000:0000:0000:0000:0001",
    "06:30:48",
    "2026-12-21T06:30:48+0900",
    "torch::jit",
    "c10::add",
]:
    print(f"  {s!r:48s} -> {ips_in(s)}")

print("\n=== 4. Card status keys in all top-level entries ===")
d = json.load(open(f"{NEW}/db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json", encoding="utf-8"))
print("top-level status:", repr(d.get("status")))
for k, v in d.items():
    if isinstance(v, dict) and any(sk in v for sk in ("status", "상태")):
        print(f"  {k}: status={v.get('status')!r}, 상태={v.get('상태')!r}")

print("\n=== 5. Check gb_theta_uma.py REPO and default paths ===")
lines = open(f"{NEW}/tools/wad/gb_theta_uma.py", encoding="utf-8").readlines()
for i, l in enumerate(lines[:250], 1):
    if any(k in l for k in ("REPO", "DEFAULT", "LEDGER", "sys.path", "import ")):
        print(f"  L{i}: {l.rstrip()}")

print("\n=== 6. Check V1R files in 1957613ef ===")
v1r = subprocess.check_output(["git", "-C", NEW, "ls-tree", "--name-only", "HEAD", "--", "db/raw/dem_req03_gb_sep_010_398866/"], text=True)
print(v1r.strip())