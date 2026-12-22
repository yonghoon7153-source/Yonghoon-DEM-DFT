"""Attack 3: faces, areas, orientation, bonds - module behaviour on the smallest inputs."""
# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
TREE=__import__('os').environ['V7_TREE']
import sys, math, itertools, random
from fractions import Fraction as F
sys.path.insert(0,TREE+'/scripts')
import req04_weak_boundary as wb, test_req04_weak_boundary as T
GO, HOLD, make_run = T.GO, T.HOLD, T.make_run
def go(label, run, note=''):
    try:
        c = wb.handover_copies(run); r = 'FILES '+','.join(c)
    except wb.WeakBoundaryError as e: r = 'REFUSED '+str(e)[:120]
    except Exception as e: r = 'CRASH '+type(e).__name__+': '+str(e)[:120]
    print(f"{label:<58} {r}   {note}")
r0 = make_run()
f0 = r0.faces
print("--- area")
z = f0[0]._replace(A_GB_um2="0")
go("one unbonded face with A_GB = 0 (whole run)", r0._replace(faces=(z,)+f0[1:]), "text L395: valid faces A_GB>0; zero_area = N/A for a row")
z = f0[0]._replace(A_GB_um2="0.0")
go("same, '0.0'", r0._replace(faces=(z,)+f0[1:]))
go("tiny area 1e-18", r0._replace(faces=(f0[0]._replace(A_GB_um2="1e-18"),)+f0[1:]))
go("tiny area on a bonded face 1e-305", r0._replace(faces=f0[:1]+(f0[1]._replace(A_GB_um2="1e-305"),)+f0[2:]))
go("tiny area on a bonded face 1e-299", r0._replace(faces=f0[:1]+(f0[1]._replace(A_GB_um2="1e-299"),)+f0[2:]))
go("area as 25-digit text", r0._replace(faces=(f0[0]._replace(A_GB_um2="1.000000000000000000000001"),)+f0[1:]), 'text: at most 17 significant digits')
go("area '1.' ", r0._replace(faces=(f0[0]._replace(A_GB_um2="1."),)+f0[1:]))
go("area '+1e0'", r0._replace(faces=(f0[0]._replace(A_GB_um2="+1e0"),)+f0[1:]))
print("--- normals")
for n in (("0","0","0"),("0","0","5"),("9","9","0.9"),("0","0","1.0000001"),("nan","0","1")):
    go(f"normal {n}", r0._replace(faces=(f0[0]._replace(n=n),)+f0[1:]), wb.orient_bin(n[2]) if n[2]!='nan' else '')
print("--- ids")
go("duplicate bond id", r0._replace(bonds=r0.bonds+(r0.bonds[0],)))
go("duplicate bond id on another face", r0._replace(bonds=r0.bonds[:-1]+(r0.bonds[-1]._replace(bond_id=1),)))
go("duplicate face id", r0._replace(faces=f0+(f0[0],)))
go("two faces with the same i,j", r0._replace(faces=(f0[0]._replace(i=1,j=3),)+f0[1:]))
go("i = j", r0._replace(faces=(f0[0]._replace(i=1,j=1),)+f0[1:]))
go("bond on a missing face", r0._replace(faces=f0[:-1]))
print("--- state words")
go("bond broken in S5", r0._replace(bonds=(r0.bonds[0]._replace(broken_in='S5'),)+r0.bonds[1:]))
go("bond broken in S3", r0._replace(bonds=(r0.bonds[0]._replace(broken_in='S3'),)+r0.bonds[1:]))
go("bond broken_in None", r0._replace(bonds=(r0.bonds[0]._replace(broken_in=None),)+r0.bonds[1:]))
print("--- numbers typed as float / text")
r1 = r0._replace(faces=tuple(f._replace(A_GB_um2=float(f.A_GB_um2), n=tuple(map(float,f.n)), c=tuple(map(float,f.c))) for f in f0))
go("geometry as float instead of text", r1)
r1 = r0._replace(bonds=tuple(b._replace(a_req_um=float(b.a_req_um), a_used_um=float(b.a_used_um)) for b in r0.bonds))
go("radii as float instead of text", r1)
r1 = r0._replace(bonds=tuple(b._replace(F_rc_nN=float(b.F_rc_nN)) for b in r0.bonds))
go("F_rc as float", r1)
r1 = r0._replace(bonds=tuple(b._replace(a_req_um=float('nan')) for b in r0.bonds))
go("a_req nan", r1)
r1 = r0._replace(bonds=tuple(b._replace(F_rc_nN='inf') for b in r0.bonds))
go("F_rc inf", r1)
r1 = r0._replace(bonds=tuple(b._replace(F_rc_nN='0') for b in r0.bonds))
go("F_rc 0", r1)
