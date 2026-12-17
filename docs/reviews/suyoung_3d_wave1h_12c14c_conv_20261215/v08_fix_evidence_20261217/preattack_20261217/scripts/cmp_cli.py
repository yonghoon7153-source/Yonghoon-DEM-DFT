"""Compare CLI case outputs of two copy trees after normalizing version text, tool sha and root path."""
import json, re, sys
from pathlib import Path
B = Path("/tmp/claude-0/s/185331330936/scratchpad/w1h_v08_preattack_out/out/cli_cases")
cases = (B / "_case_list.txt").read_text().split()


def norm(tree, case, name):
    p = B / tree / case / name
    if not p.exists():
        return None
    info = json.loads((B / tree / case / "info.json").read_text())
    s = p.read_text()
    s = s.replace(info["root"], "<ROOT>").replace(info["w1h_sha"], "<W1H_SHA>")
    s = re.sub(r'("(?:w1h_)?tool_version": )"v0\.[78]"', r'\1"<VER>"', s)
    return s


rows = []
diff_cases = []
for c in cases:
    same = True
    detail = {}
    for n in ("rc.txt", "stdout.txt", "stderr.txt", "out.json", "detail.json"):
        a, b = norm("v07", c, n), norm("v08", c, n)
        detail[n] = (a == b)
        same &= (a == b)
    o = json.loads((B / "v08" / c / "out.json").read_text()) if (B / "v08" / c / "out.json").exists() else {}
    rows.append((c, same, o.get("mechanical_verdict"), o.get("transport_verdict"), o.get("tech_reasons", [])[:3]))
    if not same:
        diff_cases.append((c, detail))
for r in rows:
    print(("SAME " if r[1] else "DIFF ") + r[0], r[2], r[3], r[4])
print("cases", len(rows), "byte-same", sum(r[1] for r in rows))
for c, d in diff_cases:
    print("DIFF detail", c, d)
