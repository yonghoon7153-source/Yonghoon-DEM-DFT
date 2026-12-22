"""Clean input: do the files differ from those of the attacked v7.1 by the twelfth label (PA71-11) alone?

    python3 label_only.py INPUT.json OLD_SCRIPTS_DIR       # INPUT.json = same_bytes.py write · OLD_SCRIPTS_DIR = scripts/ of commit 7d24b0bbc

Both modules read the same input.  The label is taken out of the new files and every sha256 is replaced by one word (the files name each other's sha256); then the texts have to be equal.
"""
import json, re, subprocess, sys
from pathlib import Path

DRIVER = '''
import importlib.util, json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
spec = importlib.util.spec_from_file_location("same_bytes", sys.argv[2])
import req04_weak_boundary as wb
src = Path(sys.argv[2]).read_text(encoding="utf-8").replace("sys.path.insert(0, str(Path(__file__).resolve().parents[3] / \\"scripts\\"))", "")
ns = {"__name__": "same_bytes", "__file__": sys.argv[2]}
exec(compile(src, sys.argv[2], "exec"), ns)
D = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
plan = wb.Plan({p: tuple(v) for p, v in D["seeds"].items()}, D["n_particles"])
tests = wb.Tests({k: ns["deep"](v) for k, v in D["force"].items()}, ns["deep"](D["laguerre"]))
out = {}
for name in ("clean", "mixed"):
    pack = wb.package(plan, [ns["read_run"](d) for d in D[name]], tests)
    out.update({f"{name}/{k}": v.decode("utf-8") for k, v in pack.files.items()})
json.dump(out, open(sys.argv[4], "w"))
'''
LABEL = re.compile(r"(;| · )면이 없는 S3 결합 [1-9][0-9]* 개는 φ · σ_face · G_face 와 줄마다의 결합 수 · 파단 수에 들지 않았다")

if __name__ == "__main__":
    import tempfile
    here = Path(__file__).resolve().parent
    same = here.parent / "w_ad_req04_pellet_v71_checks_20261222/same_bytes.py"
    got = []
    with tempfile.TemporaryDirectory() as td:
        for tag, scripts in (("old", sys.argv[2]), ("new", str(here.parents[2] / "scripts"))):
            subprocess.run([sys.executable, "-B", "-c", DRIVER, scripts, str(same), sys.argv[1], f"{td}/{tag}.json"], check=True)
            got.append(json.loads(Path(f"{td}/{tag}.json").read_text()))
    old, new = got
    plain = lambda t: re.sub(r"\b[0-9a-f]{64}\b", "SHA", t)    # noqa: E731
    for name in ("clean", "mixed"):
        a, b = ({k: v for k, v in x.items() if k.startswith(name)} for x in (old, new))
        labelled = sum(bool(LABEL.search(v)) for v in b.values())
        differ = [k for k in b if plain(LABEL.sub("", b[k])) != plain(a.get(k, ""))]
        print(f"{name}: files {len(a)} → {len(b)}, same names {set(a) == set(b)} · with the new label {labelled} of {len(b) - 1} (+ verdicts.csv: only the sha256 of the others) · differ in anything else: {len(differ)}", differ[:6])
