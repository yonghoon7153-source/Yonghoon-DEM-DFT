import json, sys
def load(p):
    d = {}
    for line in open(p):
        o = json.loads(line)
        d[o.get("case", "_hdr")] = o
    return d
a = load(sys.argv[1]); b = load(sys.argv[2])
def short(o):
    if o is None: return None
    if "exception" in o: return ("EXC", o["exception"], o["msg"][:80], "calls=", o.get("calls"), (o.get("frames") or [])[-2:])
    if "m" in o:
        return (o["m"], o["t"], o["both"], o.get("scope"), o["tech"][:3], "calls=", o["calls"][:6],
                "unl=", (o.get("unload") or {}).get("h1"), "cmp=", (o.get("completion") or {}).get("h1"))
    if "status" in o: return ("BIND", o["status"], o["reasons"][:4], "calls=", o["calls"][:6])
    return {k: v for k, v in o.items() if k != "case"}
for k in b:
    sa, sb = short(a.get(k)), short(b.get(k))
    mark = "SAME" if sa == sb else "DIFF"
    print("==", mark, k)
    print("  v07:", sa)
    if sa != sb: print("  v08:", sb)
