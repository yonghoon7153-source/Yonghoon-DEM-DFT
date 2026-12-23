import hashlib, re, subprocess

NEW = "/tmp/gv_agy_1957613ef"
OLD = "/tmp/gv_agy_old_39c993af3"
DOC = "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"

print("=== 1. Find commit with §2 fingerprint c382d2de11c1db4e (or PIN_CODE with e26c1da7...) ===")
log = subprocess.check_output(["git", "-C", NEW, "log", "--format=%H %s", "220390aeb23476227c0c86df8cc9e170413b95c6", "--", DOC], text=True)
for line in log.splitlines()[:15]:
    h = line.split()[0]
    t = subprocess.check_output(["git", "-C", NEW, "cat-file", "blob", f"{h}:{DOC}"], text=True)
    secs = re.split(r"(?m)^(?=## )", t)
    s2 = [s for s in secs if s.startswith("## 2. ")]
    fp = ""
    if s2:
        m = re.search(r"```bash\n(.*?)\n```", s2[0], re.S)
        if m:
            fp = hashlib.sha256((m.group(1)+"\n").encode()).hexdigest()[:16]
    m_pc = re.search(r"^PIN_CODE='(.*?)'$", t, re.M | re.S)
    rsha = m_pc.group(1).splitlines()[0].split()[0][:16] if m_pc else "NONE"
    print(f"  {h[:10]} | §2={fp} | run_sha={rsha} | {line[41:100]}")

print("\n=== 2. Check OLD 39c993af3 ## 4. files copied & RX JSON handling ===")
old_t = open(f"{OLD}/{DOC}", encoding="utf-8").read()
secs = re.split(r"(?m)^(?=## )", old_t)
old4 = re.search(r"```bash\n(.*?)\n```", [s for s in secs if s.startswith("## 4. ")][0], re.S).group(1)
for i, l in enumerate(old4.splitlines(), 1):
    if any(k in l for k in ("for f in ", "jstrs", "strs(", "object_pairs_hook", "RAW_SHA256SUMS", "MANIFEST", "proof", "update-ref", "B=", "M1=", "ok_name")):
        print(f"  OLD4 L{i}: {l[:150]}")

print("\n=== 3. Check runner L160-285 for printed strings / 'kgy' ===")
rl = open(f"{NEW}/tools/wad/run_gb_theta_uma_kgy.sh", encoding="utf-8").read().splitlines()
for i in range(160, 286):
    if any(k in rl[i-1] for k in ("say ", "echo ", "printf ", "kgy")):
        print(f"  runner L{i}: {rl[i-1].strip()[:140]}")