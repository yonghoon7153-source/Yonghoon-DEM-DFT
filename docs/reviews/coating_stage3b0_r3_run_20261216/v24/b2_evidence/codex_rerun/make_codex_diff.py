"""Write the Codex re-run summary (three copies) and the line diffs b1 -> v2.4 for the bundle-2 evidence folder."""
import difflib, hashlib, sys
from pathlib import Path
B = Path(sys.argv[1]); out = Path(sys.argv[2]); scr = sys.argv[3]
cop = {"v2.3": B / "base/v23", "v2.4-b1": B / "base/b1", "v2.4": B / "runs_head"}
names = ["records", "sums", "signals", "cuts", "edges", "environment", "surface", "reeval", "cuts_adapted", "edges_adapted"]
def runs(d):
    r = {}
    for ln in (d / "_runs.txt").read_text().splitlines():
        if " rc=" in ln:
            n, rest = ln.split(" ", 1)
            r[n] = rest.split()[0]
    return r
L = []
L.append("# Codex v2.3 evidence scripts on three copies (12-21 · this container: Python 3.13.18 · NumPy 2.5.3 · threadpoolctl 3.8.0 · numeric threads 1)")
L.append("# copies (outside the repository): v2.3 = git archive 7aa3fb519 · v2.4-b1 = git archive 51ca7f43f (bundle-1 tool, = fbc310f89) · v2.4 = git archive 93f981ee7")
L.append("# command at each copy root: PYTHONPATH=. python3 -B -W default <script>  (scripts = docs/reviews/codex_coat3b0r3_tool_v23_evidence_20261217/*.py;")
L.append("#   cuts_adapted / edges_adapted = docs/reviews/coating_stage3b0_r3_run_20261216/v24/b1_evidence/codex_rerun/adapted/*.py, which find the v2.3 lines by text)")
L.append("# each copy imports its own test module helpers (make_receipt / make_obs ...): v2.4's helpers write the arm runner's record form")
L.append("#   (_auto_records) and the observer's ULP formula (tests-first commit 311d70c5c) - part of what the v2.4 column reads")
L.append("")
L.append("## exit status / output identity (sha256 first 12 hex · lines)")
rr = {k: runs(v) for k, v in cop.items()}
for n in names:
    cells = []
    for k, d in cop.items():
        b = (d / f"{n}.out").read_bytes()
        e = (d / f"{n}.err").read_bytes()
        cells.append(f"{k}: {rr[k].get(n)} out={hashlib.sha256(b).hexdigest()[:12]} ({b.count(b'\n')} lines) err={len(e)} B")
    same_b1 = (cop["v2.4-b1"] / f"{n}.out").read_bytes() == (cop["v2.4"] / f"{n}.out").read_bytes()
    same_23 = (cop["v2.3"] / f"{n}.out").read_bytes() == (cop["v2.4-b1"] / f"{n}.out").read_bytes()
    L.append(f"{n:14s} | " + " | ".join(cells) + f" | v2.3==b1: {'yes' if same_23 else 'no'} · b1==v2.4: {'yes' if same_b1 else 'no'}")
L.append("")
L.append("The v2.3 and v2.4-b1 outputs above are byte-identical to the bundle-1 evidence files: v24/b1_evidence/codex_rerun/v23/*.out (all")
L.append("ten) and v24/b1_evidence/codex_rerun/v24/*.out (nine; b1's edges run writes only edges.err, which differs there only in the")
L.append("scratch path text).  The plain cuts.py / edges.py")
L.append("patch the tool by v2.3 line numbers: on b1 and v2.4 those lines moved (cuts traces other lines; edges stops at its own")
L.append("assert, rc 1) - the adapted scripts are the comparison.")
for n in ["records", "sums", "signals", "cuts", "cuts_adapted"]:
    a = (cop["v2.4-b1"] / f"{n}.out").read_text().splitlines()
    b = (cop["v2.4"] / f"{n}.out").read_text().splitlines()
    L.append("")
    L.append(f"## {n}: v2.4-b1 -> v2.4 (unified diff, all lines)")
    L.extend(difflib.unified_diff(a, b, "b1/" + n + ".out", "v2.4/" + n + ".out", n=0, lineterm=""))
txt = "\n".join(L) + "\n"
txt = txt.replace(scr, "<scratch>")
out.write_text(txt, encoding="utf-8")
print(len(txt))
