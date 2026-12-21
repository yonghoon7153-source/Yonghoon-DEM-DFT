"""Run from repo root. Reads only the listed registration files."""
from pathlib import Path
from contextlib import redirect_stdout
from collections import Counter
from difflib import SequenceMatcher
from hashlib import sha256
from io import StringIO
import subprocess
import re
import sys

D = Path("docs/reviews")
MAP = D / "w_ad_req04_pellet_v6_changes_20261221.md"
V = {k: D / f"w_ad_req04_pellet_prereg_draft_v{k}_20261221.md" for k in (3,4,5,6)}
def git(*args):
    return subprocess.check_output(["git","--no-lazy-fetch", *args])

def arithmetic():
    data = MAP.read_bytes().splitlines(keepends=True)
    src = b"".join(data[134:229])
    assert sha256(src).hexdigest() == "363e52a3494e87df95040bab1597952a37784a28d1bd6e4c895938b0de883ad2"
    ns = {}
    with redirect_stdout(StringIO()) as out:
        exec(compile(src, "v6-map-sec4", "exec"), ns)
    b = out.getvalue().encode("utf-8")
    assert b == b"".join(data[232:267])
    return b, ns

def main():
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    print("Python", sys.version.split()[0])
    b, _ = arithmetic()
    assert b == arithmetic()[0]
    print("map arithmetic x2 equals printed output",len(b.splitlines()),sha256(b).hexdigest())
    Path(__file__).with_name("arithmetic.txt").write_bytes(b)
    for k, ref in [(3,"c56802b8e"),(4,"33ae9d963"),(4,"ca4d1ec89"),(5,"33d462f53"),(5,"ca28522fa"),(6,"8005a515f")]:
        blob = git("rev-parse",ref+":"+V[k].as_posix()).decode().strip()
        now = git("hash-object", "--no-filters", V[k].as_posix()).decode().strip()
        print("v",k,ref,blob,"same as review copy",blob==now)
        if (k,ref) in ((4,"33ae9d963"),(5,"33d462f53")):
            # Compare current text minus the two explicit approval marks or one banner
            # to the original local tree ID. Does not fetch historical blobs.
            draft=V[k].read_bytes().decode()
            if k==4:
                draft=draft.replace(' · ✅ 1저자 12-21 15:45 비준)',')')
                draft=re.sub(r' · ✅ 1저자 12-21 15:45 [^\n]+ \|',' |',draft)
            else:
                draft=re.sub(r' — ⛔ 12-21 목적 정정 [^\n]+','',draft,count=1)
            h=subprocess.check_output(["git","hash-object","--stdin"],input=draft.encode()).decode().strip()
            print("local text without annotations matches original tree ID",h==blob)
    d=git("diff","-U0","3075e5f14","c56802b8e","--",V[3].as_posix())
    print("v3 approval history hunks",re.findall(rb"^@@ [^@]+@@",d,re.M))
    for k in (4,5,6):
        s=V[k].read_bytes().decode()
        print(k,len(s.splitlines()),sha256(s.encode()).hexdigest(),"H1..13",[len(re.findall(r"\bH"+str(n)+r"\b",s)) for n in range(1,14)])
        print("H4 lines",[n for n,r in enumerate(s.splitlines(),1) if re.search(r"\bH4\b",r)])
    lines = MAP.read_bytes().decode().splitlines()
    print("map",len(lines),sha256(MAP.read_bytes()).hexdigest())
    a,c = [V[k].read_bytes().splitlines(keepends=True) for k in (5,6)]
    rows = re.findall(r"L(\d+)→L(\d+)([=SR])","\n".join(lines[46:72]))
    print("line mappings",len(rows),Counter(t for i,j,t in rows))
    sim = []
    for i,j,t in rows:
        x,y = a[int(i)-1], c[int(j)-1]
        assert (x==y) == (t=="="),(i,j,t)
        if t=="S":
            sim.append((SequenceMatcher(None,x.decode().rstrip(),y.decode().rstrip()).ratio(),i,j))
    print("S smallest",[(round(r,4),i,j) for r,i,j in sorted(sim)[:5]])
    for kw in ("버팀","M_f","여유","버티","버틴","안전","열리기","10–54","9.91–53.46","phase-field"):
        print(kw,s.count(kw),[n for n,v in enumerate(s.splitlines(),1) if kw in v])
    for kw in ("v6 · 목적 정정","v6 · D1 주 팔","v6 · 이름"):
        print(kw,s.count("["+kw+"]"),s.count(kw))
    for p in (V[6],MAP):
        t=p.read_bytes().decode()
        print(p.name, "IPv4/email/home-path/CR", [len(re.findall(rx,t)) for rx in
              (r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])",r"\w+@[\w.-]+\.\w+",r"(?i)(?:[a-z]:[\\/]|/(?:home|users|root)/|~/)",r"\r")])

if __name__=="__main__":
    main()
