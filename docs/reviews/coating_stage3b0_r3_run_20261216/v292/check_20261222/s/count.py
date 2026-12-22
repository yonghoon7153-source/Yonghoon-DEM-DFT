"""Adds up the outputs."""
import re, glob, os
O = "<scratch>/check291/out/"
def lines(pat): return [(os.path.basename(f), l) for f in sorted(glob.glob(O + pat)) for l in open(f, errors="replace").read().splitlines()]
for pat in ("e2_*.txt", "e2b_[012]*.txt", "e12_*.txt"):
    t = {}
    for f, l in lines(pat):
        m = re.search(r"^(.*?): (\d+) places, wrong (\d+)", l)
        if m: k = (m.group(1).split(",")[0], f.split("_")[1] if pat.startswith("e12") else ""); a = t.setdefault(k, [0, 0]); a[0] += int(m.group(2)); a[1] += int(m.group(3))
    print(pat, t, "all", [sum(v[i] for v in t.values()) for i in (0, 1)])
for pat in ("e14_fixed*.txt", "e14_asis*.txt", "e11*.txt"):
    r = w = s = h = k = 0
    for f, l in lines(pat):
        m = re.search(r"(\d+) rounds, (\{.*\}), wrong (\d+)", l)
        if m: d = eval(m.group(2)); r += int(m.group(1)); w += int(m.group(3)); s += d.get("steps", 0); h += d.get("hangs", 0); k += d.get("killed", 0)
    print(pat, "rounds", r, "wrong", w, "steps", s, "hangs", h, "killed", k)
n = c = j = b = 0
for f, l in lines("e9_*.txt"):
    m = re.search(r"^seed \d+: (\d+) walks of \d+ actions: (\{.*\})", l)
    if m: d = eval(m.group(2)); n += int(m.group(1)); c += d["commands"]; j += d["jobs"]; b += sum(v for k, v in d.items() if k.startswith("BROKEN")); print("  ", f, l[:200])
print("e9 walks", n, "commands", c, "jobs", j, "broken", b)
print("e3", sum(int(re.search(r"'rounds': (\d+)", l).group(1)) for f, l in lines("e3_claims.txt")), [re.search(r"WRONG \d+", l).group(0) for f, l in lines("e3_claims.txt")])
