"""오프라인 자료의 트리 원본만으로 실행기의 보호 tree 해시를 대조 (실행기 파일은 텍스트로만 읽음 · import 0).
usage: python3 -I check_protected_trees.py UNZIPPED_DIR RUNNER.py"""
import json
import re
import sys
from pathlib import Path

V, runner = Path(sys.argv[1]), Path(sys.argv[2])
src = runner.read_text(encoding="utf-8")
blk = src[src.index('"protected_trees": {'):src.index('"protected_files": {')]
consts = {"NS": re.search(r'\n\s*NS = "([^"]+)"', src).group(1), "NE": re.search(r'\n\s*NE = "([^"]+)"', src).group(1)}
pairs = re.findall(r'"(bms-balancing/[^"]+)":\s*"([0-9a-f]{40})"', blk)
pairs += [(consts[n] + ("_after" if a else ""), sha) for n, a, sha in re.findall(r'\n\s*(NS|NE)( \+ "_after")?:\s*"([0-9a-f]{40})"', blk)]


def entries(raw: bytes) -> dict:
    out, i = {}, 0
    while i < len(raw):
        sp = raw.index(b" ", i)
        nul = raw.index(b"\0", sp)
        out[raw[sp + 1:nul].decode("utf-8")] = (raw[i:sp].decode(), raw[nul + 1:nul + 21].hex())
        i = nul + 21
    return out


root = json.loads((V / "MANIFEST.json").read_text(encoding="utf-8"))["target_root_tree"]
trees = {p.stem: p.read_bytes() for p in (V / "objects").glob("*.tree")}
ng = 0
for path, sha in pairs:
    cur, mode = root, None
    try:
        for nm in path.split("/"):
            mode, cur = entries(trees[cur])[nm]
        res = "ok" if (mode == "40000" and cur == sha) else f"NG got {mode} {cur}"
    except KeyError as e:
        res = f"NG missing {e}"
    ng += res != "ok"
    print(res, path, sha[:12])
print(f"보호 tree {len(pairs) - ng} / {len(pairs)} 대조됨 · NG {ng}")
sys.exit(1 if ng or not pairs else 0)
