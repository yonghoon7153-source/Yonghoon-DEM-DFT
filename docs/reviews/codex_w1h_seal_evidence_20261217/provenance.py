"""Pinned bytes only. Never extract archives or print identifying header values."""
import hashlib, json, re, sys, subprocess, os, tarfile, io
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8",newline="\n")
os.environ.update(GIT_NO_LAZY_FETCH="1",GIT_ALLOW_PROTOCOL="file")
pin="285a1297146829d81245a260f265dd59b8903ab1"
H=Path("docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783")
G=Path("docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783")
P=H/"post_v07"
R=Path("docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md")
W=Path(sys.argv[1]).resolve()
assert Path.cwd().resolve() not in (W,*W.parents)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def git(*args,**kw):
    return subprocess.check_output(["git","-c","safe.directory="+Path.cwd().as_posix(),*args],**kw)
def listed(p):
    rows={}
    for line in p.read_text(encoding="utf-8").splitlines():
        d,n=line.split("  ",1)
        n=n.removeprefix("./")
        assert n not in rows and n==Path(n).as_posix() and ".." not in n and not n.startswith("/")
        rows[n]=d
    return rows
pub=read(P/"eval_w1h.json")
actual={p.relative_to(H).as_posix():p.read_bytes() for p in H.rglob("*") if p.is_file()}
expected=listed(H/"SHA256SUMS.txt")
assert len(expected)==67 and set(expected)==set(actual)-{"SHA256SUMS.txt"}
assert all(sha(actual[k])==v for k,v in expected.items())
print("inside",len(expected),"distinct paths; no extras; SHA256SUMS",sha(actual["SHA256SUMS.txt"]))
# Prove that all checks are on the named Git objects, including the README and registration.
names=[(H/name).as_posix() for name in sorted(actual)]+[(H.parent/"README.md").as_posix(),R.as_posix()]
buf=io.BytesIO(git("cat-file","--batch",input="".join(pin+":"+n+"\n" for n in names).encode()))
for n in names:
    hdr=buf.readline().split()
    assert hdr[1]==b"blob" and buf.read(int(hdr[2]))==Path(n).read_bytes() and buf.read(1)==b"\n"
print("pin",pin,"working bytes = git",len(names))
tools=pub["adopted_tools"]
manifest=listed(H/"w1h_manifest_v07.sha256")
assert len(manifest)==7
scripts=W/"scripts"
scripts.mkdir(parents=True,exist_ok=True)
for name,d in {**tools["producer_sha256"],"suyoung_3d_wave1h.py":tools["wave1h_tool_sha256"],
               "suyoung_3d_wave1g.py":tools["wave1g_tool_sha256"]}.items():
    assert name in {"suyoung_3d_am_benchmark.py","suyoung_3d_stage4_dev.py","additives.py","suyoung_3d_wave1h.py","suyoung_3d_wave1g.py"}
    n="scripts/"+name
    src=git("show","55fb4ba53:"+n)
    if name!="suyoung_3d_wave1h.py":
        assert git("show",pin+":"+n)==src==Path(n).read_bytes()
    else:
        assert sha(src).startswith("fcfa559f") and sha(git("show",pin+":"+n)).startswith("62ed52e1")
    assert sha(src)==d==manifest["code_v07/"+n]
    (scripts/name).write_bytes(src)
    print(name,d)
assert git("rev-parse",pin+":"+G.as_posix())==git("rev-parse","55fb4ba53:"+G.as_posix())
gl=listed(G/"SHA256SUMS.txt")
prereg=R.read_bytes()
raw={x.split()[1]:x.split()[0] for x in (G/"RAW_SHA256_BEFORE_MASK.txt").read_text(encoding="utf-8").splitlines() if "12c_s" in x}
for seed in (101,202):
    n=f"w1g_m3_mu25_v0025_12c_s{seed}"
    z="t16_"+n+".json"
    a,b=G/"post_stage1"/z,H/"inputs"/z
    assert a.read_bytes()==b.read_bytes()
    assert sha(b.read_bytes())==manifest["inputs/"+z]
    marker="out_wave1g/done/"+n+".done"
    receipt="out_wave1g/"+n+".json"
    assert sha((G/marker).read_bytes())==gl[marker]==raw[marker]
    done=dict(l.split("=",1) for l in (G/marker).read_text(encoding="utf-8").splitlines())
    assert raw[receipt]==done["json_sha256"]!=gl[receipt]
    assert done["npz_sha256"]==read(G/receipt)["state_npz_sha256"]
    recomputed=read(P/("t16_recompute_"+n+".json"))["w1h_provenance"]["input_npz"]
    assert done["npz_sha256"]==recomputed["sha256"] and int(done["npz_bytes"])==recomputed["bytes"]
    for digest in (raw[receipt],gl[receipt],sha(b.read_bytes()),done["npz_sha256"]):
        assert digest.encode() in prereg
    print(seed,"registered raw receipt record, masked bytes, t16 bytes, NPZ record and size match")
for n in ["post_stage1/eval_stage1.json"]+[prefix+f"w1g_m3_mu25_v0025_{grid}c_s{seed}.json" for grid,seed in
    [(12,101),(12,202),(10,202)] for prefix in ("out_wave1g/","post_stage1/t16_")]:
    assert sha((G/n).read_bytes())==gl[n]
assert (P/"logs/manifest_check.txt").read_text().splitlines()==[k+": OK" for k in manifest]
print("code 5 + t16 2 = 7/7, stage1 used files 7/7")
# Only the one-line change and its CL-33 block are relevant.
claims="docs/reviews/claims.json"
base=git("show","019ec35f7^:"+claims)
cur=git("show","019ec35f7:"+claims)
assert git("show",pin+":"+claims)==cur==Path(claims).read_bytes()
path=(H/"out_w1h/w1h_m3_mu25_v0025_14c_s202.json")
line=('    "' + path.as_posix()+'",\n').encode()
assert cur.count(line)==1 and cur.replace(line,b"")==base
i=cur.index(line)
section=cur[cur.rfind(b'"pattern"',0,i):i]
assert b'"claim": "CL-33"' in section and b'"allowed_in": [' in section
pattern=json.loads(section.split(b":",1)[1].split(b",",1)[0])
val=read(path)["trace"][133]["max_vam_over_vw"]
assert pattern==str(val)
assert path.read_bytes().count(pattern.encode())==sum(b.count(pattern.encode()) for b in actual.values())==1
print("CL-33 allowed_in: exact path only; single trace[133].max_vam_over_vw token; receipt unchanged")
# Separate content checks from outer archive metadata. No real tokens in output.
rules=[r"(?i)(?:[a-z]:[\\/]|/(?:home|Users|root|mnt|scratch)/|\\\x55sers\\)",r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
       r"(?i)(?:GPU|MIG)-[a-f0-9]{8}",r"(?i)\b(?:NodeList|NodeName|SLURMD_NODENAME|SLURM_NODELIST|hostname|user|account)\b\s*[:=]\s*['\x22]?[A-Za-z0-9]",
       r"(?i)\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b",r"(?i)\b(?:\x6bgy|g\x61bia|i\x62b|hi\x742)\b",r"\r|\ufeff"]
scanned={**actual,"../README.md":(H.parent/"README.md").read_bytes()}
hits=[sum(bool(re.search(rule,k+"\n"+v.decode("utf8"))) for k,v in scanned.items()) for rule in rules]
print("content/files",len(scanned),"path ip uuid node_or_account mail alias formatting",hits)
assert not any(hits)
assert read(P/"hygiene_w1h_v07.json")["violations"]==[]
if len(sys.argv)>2:
    payload=Path(sys.argv[2]).read_bytes()
    assert len(payload)==121714 and sha(payload)=="95b47e28e0b52c45dce5ad8f08e8b46c3eeff880cf7256303ad1efc109ddb5a5"
    print("local download",len(payload),sha(payload))
    with tarfile.open(fileobj=io.BytesIO(payload),mode="r:gz") as ar:
        ms=ar.getmembers()
        assert len(ms)==len(set(m.name for m in ms))==78 and all(m.isfile() or m.isdir() for m in ms)
        assert all(m.name.split("/")[0]=="return_w1h_v07" and ".." not in m.name for m in ms)
        assert {m.name.split("/",1)[1] for m in ms if m.isfile()}==set(actual)
        assert all(actual[m.name.split("/",1)[1]]==ar.extractfile(m).read() for m in ms if m.isfile())
        print("tgz vs git: 68/68, directories",sum(m.isdir() for m in ms))
        print("non-neutral headers: owner,group,uid,gid",*[sum(getattr(m,k) not in ("","root",0) for m in ms) for k in ("uname","gname","uid","gid")])
        # Compare only in memory and never expose header identity.
        tokens={t for m in ms for t in (m.uname,m.gname) if t not in ("","root")}
        print("owner/group complete-token matches in files",sum(any(re.search(r"(?<!\w)"+re.escape(t)+r"(?!\w)",n+"\n"+b.decode()) for t in tokens) for n,b in scanned.items()))
else:print("external tgz not supplied")
print("OK")
