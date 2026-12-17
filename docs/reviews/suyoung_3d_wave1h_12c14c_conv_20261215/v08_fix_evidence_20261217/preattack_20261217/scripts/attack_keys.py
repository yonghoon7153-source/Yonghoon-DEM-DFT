"""Group G: a dict that is not 'plain' (one key that is not an exact str) is kept as given by the v0.8 entry copy, so
its whole subtree keeps its own methods.  Does the v0.7 walk still refuse it (TECH) before any record code can matter?
Run with cwd = copy tree root: python3 -B attack_keys.py"""
import sys
from copy import deepcopy
from decimal import Decimal
sys.path.insert(0, "/tmp/claude-0/s/185331330936/scratchpad/w1h_v08_preattack_out/scripts")
import pa_common as pc
from pa_common import CALLS, ReadCount, FmtText, TextCount, h, record, KeyText

root, av, pins, paths, args, kw, bcalls = pc.capture()
base = [deepcopy(a) for a in args]


def go(name, change, i=1):
    a = [deepcopy(x) for x in base]
    change(a[i])
    pc.run_eval(name, a, kw)


class SelfClean(str):
    """A text whose own __int__ / __str__ removes the non-str keys of a dict it was given, then answers."""
    target = None

    def __int__(self):
        CALLS.append("int")
        d = SelfClean.target
        if d is not None:
            for k in [k for k in d if type(k) is not str]:
                del d[k]
        return int(str.__str__(self))

    def __str__(self):
        CALLS.append("str")
        d = SelfClean.target
        if d is not None:
            for k in [k for k in d if type(k) is not str]:
                del d[k]
        return str.__str__(self)


# G0 control: the official record
go("G0-control", lambda r: None)
# G1: int key at the top of h1 alone
go("G1-int-key-top", lambda r: r.__setitem__(1, "x"))
# G2: int key at top + downsample ReadCount "1" (B1 hole of v0.7)
def g2(r):
    r[1] = "x"
    r["voxel_load"]["downsample_used"] = ReadCount("1")
go("G2-int-key-top+ds-ReadCount", g2)
# G3: int key inside voxel_load only + ds ReadCount "1"
def g3(r):
    r["voxel_load"][1] = "x"
    r["voxel_load"]["downsample_used"] = ReadCount("1")
go("G3-int-key-voxel_load+ds-ReadCount", g3)
# G4: None key / bool key / float key / tuple key / bytes key at top
for nm, key in (("None", None), ("True", True), ("float", 1.5), ("tuple", ("a",)), ("bytes", b"a"), ("Decimal", Decimal("1"))):
    go(f"G4-{nm}-key-top", lambda r, key=key: r.__setitem__(key, "x"))
# G5: int key at top + FmtText name (B13 class)
def g5(r):
    r[1] = "x"
    r["name"] = FmtText(r["name"])
go("G5-int-key-top+FmtText-name", g5)
# G6: self-cleaning value: the int key is removed by the value's own __int__ / __str__ if any check calls it
def g6(r):
    r[1] = "x"
    SelfClean.target = r
    r["voxel_load"]["downsample_used"] = SelfClean("1")
go("G6-int-key-top+SelfClean-ds", g6)
def g6b(r):
    r[1] = "x"
    SelfClean.target = r
    r["name"] = SelfClean(r["name"])
go("G6b-int-key-top+SelfClean-name", g6b)
# G7: the same in the 12c receipt (r101, index 0)
def g7(r):
    r[1] = "x"
    SelfClean.target = r
    r["name"] = SelfClean(r["name"])
go("G7-r101-int-key-top+SelfClean-name", g7, i=0)
SelfClean.target = None
# G8: binding: sealed t16 with an int key + offset Record
a0, k0 = bcalls[0]
for nm, which in (("sealed", 0), ("recomputed", 1)):
    a = [deepcopy(x) for x in a0]
    a[which][1] = "x"
    pc.run_binding(f"G8-binding-{nm}-int-key-top", a, dict(k0))
    a = [deepcopy(x) for x in a0]
    a[which][1] = "x"
    SelfClean.target = a[which]
    a[which]["rc"] = SelfClean("0")
    pc.run_binding(f"G8b-binding-{nm}-int-key-top+SelfClean-rc", a, dict(k0))
    SelfClean.target = None
