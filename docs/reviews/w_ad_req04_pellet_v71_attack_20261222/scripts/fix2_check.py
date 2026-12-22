from atk import *
import hashlib, random
h=lambda f:hashlib.sha256(b"".join(n.encode()+hashlib.sha256(b).digest() for n,b in sorted(f.items()))).hexdigest()[:16]
print("clean",h(pack(t.campaign()).files),"mixed",h(pack(t.mixed_campaign()).files))
C=list(t.campaign().values()); ex=[C[0]._replace(arm="D2",W_Jm2="0.28",P_fab_MPa=P,seed=s) for P,s in (("10","211"),("100","307"),("400","401"))]+[C[0]._replace(arm="D3",W_Jm2="0.28",P_fab_MPa="100",seed="307")]
o=[]
for k in range(3):
    random.Random(k).shuffle(ex); o.append(h(wb.package(PLAN,C+ex,TESTS).files))
print("verdict list with D2/D3 in three orders:",len(set(o)),"digest(s)")
