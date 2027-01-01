"""오프라인 검토 자료를 README 의 확인 1–4 대로 다시 확인 (검토자 절차 재현 · 저장소 밖 · 쓰기 = 새 빈 폴더만).
usage: python3 -I verify_offline.py PACKAGE.zip WORKDIR(없어야 함)"""
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path, PurePosixPath

zp, work = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
assert not work.exists(), "WORKDIR 가 이미 있다"
unz, cwd = work / "unz", work / "cwd"
unz.mkdir(parents=True)
cwd.mkdir()
with zipfile.ZipFile(zp) as z:
    for zi in z.infolist():
        pp = PurePosixPath(zi.filename)
        assert not pp.is_absolute() and ".." not in pp.parts and not zi.is_dir(), zi.filename
        dst = unz / pp
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(z.read(zi))


def gho(*a) -> str:
    r = subprocess.run(["git", "hash-object", *a], cwd=cwd, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def entries(raw: bytes) -> dict:
    out, i = {}, 0
    while i < len(raw):
        sp = raw.index(b" ", i)
        nul = raw.index(b"\0", sp)
        out[raw[sp + 1:nul].decode("utf-8")] = (raw[i:sp].decode(), raw[nul + 1:nul + 21].hex())
        i = nul + 21
    return out


man = json.loads((unz / "MANIFEST.json").read_text(encoding="utf-8"))
T, root = man["target_commit"], man["target_root_tree"]
# 1. 커밋
c = unz / "objects" / f"{T}.commit"
assert gho("--literally", "-t", "commit", "--no-filters", str(c)) == T
assert c.read_bytes().split(b"\n", 1)[0] == f"tree {root}".encode()
print("1 commit ok", T)
# 2. 트리
trees = {}
for t in sorted((unz / "objects").glob("*.tree")):
    assert gho("--literally", "-t", "tree", "--no-filters", str(t)) == t.stem, t.name
    trees[t.stem] = t.read_bytes()
assert sorted(trees) == man["objects"]["trees"]
print("2 trees ok", len(trees))
# 3. 파일
on_disk = sorted(str(p.relative_to(unz / "files")) for p in (unz / "files").rglob("*") if p.is_file())
assert on_disk == sorted(f["path"] for f in man["files"]), "files/ 와 MANIFEST 의 목록이 다르다"
for f in man["files"]:
    p = unz / "files" / f["path"]
    b = p.read_bytes()
    assert len(b) == f["bytes"] and hashlib.sha256(b).hexdigest() == f["sha256"], f["path"]
    assert gho("--no-filters", str(p)) == f["git_blob_sha1"], f["path"]
print("3 files ok", len(man["files"]))
# 4. 사슬
for f in man["files"]:
    parts = f["path"].split("/")
    cur = root
    assert f["chain"][0] == {"tree_path": "", "tree": root}
    for k, name in enumerate(parts):
        mode, h = entries(trees[cur])[name]
        if k < len(parts) - 1:
            assert mode == "40000" and f["chain"][k + 1] == {"tree_path": "/".join(parts[:k + 1]), "tree": h}, f["path"]
            cur = h
        else:
            assert mode == f["mode"] and h == f["git_blob_sha1"], f["path"]
print("4 chains ok")
# 4' git 으로 보기 (새 빈 임시 저장소에서만)
tmp = work / "tmp_repo"
subprocess.run(["git", "init", "-q", str(tmp)], check=True)
for sha, raw in trees.items():
    r = subprocess.run(["git", "-C", str(tmp), "hash-object", "-w", "--literally", "-t", "tree", "--no-filters", "--stdin"],
                       input=raw, capture_output=True, check=True)
    assert r.stdout.decode().strip() == sha
ls = subprocess.run(["git", "-C", str(tmp), "ls-tree", root], capture_output=True, text=True, check=True).stdout
print("4' ls-tree root lines", len(ls.splitlines()))
zb = zp.read_bytes()
print("package", len(zb), hashlib.sha256(zb).hexdigest())
