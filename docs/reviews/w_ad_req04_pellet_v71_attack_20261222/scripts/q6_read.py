#!/usr/bin/env python3
"""Reads out/q6_input.json with whatever Python this is and prints the digest of every package.  argv: module dir, mode (plain | order | inside | extras)"""
import hashlib, json, random, sys
sys.path.insert(0, sys.argv[1])
import req04_weak_boundary as wb
J=json.load(open("out/q6_input.json",encoding="utf-8")); mode=sys.argv[2] if len(sys.argv)>2 else "plain"; rng=random.Random(int(sys.argv[3]) if len(sys.argv)>3 else 0)
def load(d,mix):
    sh=(lambda x:(rng.shuffle(x),x)[1]) if mix else (lambda x:x)
    return wb.RunInput(d["arm"],d["P"],d["seed"],d["W"],tuple(wb.Particle(*p) for p in sh(d["particles"])),tuple(wb.RawFace(*f[:5],tuple(f[5]),tuple(f[6])) for f in sh(d["faces"])),tuple(wb.RawBond(*b) for b in sh(d["bonds"])),
        tuple((b,s) for b,s in sh(d["breaks"])),d["S3"],d["sha"],{s:wb.Hold(tuple((m,p,v) for m,p,v in h[0]),h[1],h[2],{b:tuple(v) for b,v in sh(h[3])},h[4]) for s,h in d["holds"].items()},tuple(d["setup"]),d["src"],d["hist"],tuple(d["fl"]))
tests=wb.Tests({k:tuple(map(tuple,v)) for k,v in J["force"].items()},tuple(J["lag"]))
def digest(files): return hashlib.sha256(b"".join(n.encode()+b"\0"+hashlib.sha256(b).digest() for n,b in sorted(files.items()))).hexdigest()[:16]
out=[]
for key in ("mixed","own"):
    n,rows=J[key]; runs=[load(d,mode=="inside") for d in rows]
    if mode in ("order","extras"): rng.shuffle(runs)
    if mode=="extras":
        ex=[runs[0]._replace(arm="D2",W_Jm2="0.28",P_fab_MPa=P,seed=s) for P,s in (("10","211"),("100","307"),("400","401"))]+[runs[0]._replace(arm="D3",W_Jm2="0.28",P_fab_MPa="100",seed="307")]
        rng.shuffle(ex); runs+=ex
    p=wb.package(wb.Plan({k:tuple(v) for k,v in J["seeds"].items()},n),runs,tests)
    out.append(f"{key} {len(p.files)} files {digest(p.files)} inside {hashlib.sha256(p.inside).hexdigest()[:10]} {hashlib.sha256(p.inside_verdicts).hexdigest()[:10]}")
print(sys.version.split()[0],mode," | ".join(out))
