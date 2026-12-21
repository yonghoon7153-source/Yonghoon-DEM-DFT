import json, sys
p = sys.argv[1]
n = k1 = k2 = 0
surv = []
for l in open(p):
    l = l.strip()
    if not l:
        continue
    d = json.loads(l)
    if d["id"] in ("ANCHORS", "BASE"):
        print(d["id"], {kk: d[kk] for kk in d if kk != "id"} if d["id"] == "ANCHORS" else d.get("tail"))
        continue
    n += 1
    if d.get("killed"):
        k1 += 1
        st = "KILL1"
        f = d.get("fails")
    elif d.get("full_killed"):
        k2 += 1
        st = "KILL2"
        f = d.get("full_fails")
    else:
        st = "SURV" if "full_rc" in d or d.get("tier") == "full" else "SURV?"
        f = []
        surv.append(d["id"])
    if d.get("maker_rc") not in (0, None):
        st += "(maker_rc=%s)" % d.get("maker_rc")
    print("%-6s %-6s %s | %s" % (d["id"], st, d.get("what", "")[:90], ",".join(x.replace("test_", "t") [:40] for x in (f or []))[:160]))
print("total", n, "tier1-killed", k1, "tier2-killed", k2, "survived", len(surv), surv)
