"""Reproduce with both tool versions and final test fixtures. Only artificial records."""
from pathlib import Path
import sys, copy, json
from decimal import Decimal
from unittest.mock import patch
sys.path.insert(0, "scripts")
import suyoung_3d_wave1h as h
import suyoung_3d_wave1g as g
import test_suyoung_3d_wave1h as t
new = h.WAVE1H_TOOL_VERSION=="v0.8"
print(h.WAVE1H_TOOL_VERSION)
calls=[]
class Alternate(str):
    def __str__(self):
        calls.append("str")
        return "OTHER"
    def __repr__(self):
        calls.append("repr")
        return "OTHER"
    def __format__(self, spec):
        calls.append("fmt")
        return "OTHER"
class Unload(str):
    __class__=dict
    def get(self,k,default=None):
        calls.append(k)
        return True
class Mask(str):
    __class__=int
    def __int__(self):
        calls.append("int")
        return 0
class Trap(str):
    @property
    def __class__(self):
        calls.append("class")
        raise AssertionError
    def __eq__(self,x):
        calls.append("eq")
        raise AssertionError
    def __hash__(self):
        calls.append("hash")
        raise AssertionError
    def __str__(self):
        calls.append("str")
        raise AssertionError

def show(tag,y):
    print(tag,y["mechanical_verdict"],y["transport_verdict"],"withheld",y["numbers_withheld"],y["tech_reasons"][:2],calls[:6])
    assert y["physics_result"] is y["stage3_go"] is y["three_dimensional_go"] is False
    assert y["contact_area_role"]=="diagnostic_only" and y["contact_area_gated"] is False
    if new:assert not calls
def ev(b):
    calls.clear()
    return h.evaluate_w1h_refine_12c_14c(*b,**dict(kw,detail_sink={}))
with t.TestV08ApiEntryCopy()._cli_call(h) as (args,kw):
    control=ev(args)
    assert control["both_go"] and control["check_scope"]=="FULL"
    show("base",control)
    for key in ("name","pack_sha256"):
        a=copy.deepcopy(args)
        a[1][key]=Alternate(a[1][key])
        r=ev(a)
        show("alt-"+key,r)
        if new:assert r==control
    for j in (1,3):
        for token in ("0.00000000000000000001","-1e-400","0.9","0"):
            a=copy.deepcopy(args)
            a[j]["nonfinite_count"]=Mask(token)
            r=ev(a)
            show("mask-"+str(j)+"-"+token,r)
            a[j]["nonfinite_count"]=token
            if new:assert r==ev(a) and r["numbers_withheld"] and not r["both_go"]
        a=copy.deepcopy(args)
        a[j]["voxel_unload"]=Unload("u")
        r=ev(a)
        show("unload-"+str(j),r)
        print("status",r["unload_fv_status"]["h1" if j==1 else "h2"])
        a[j]["voxel_unload"]="u"
        if new:assert r==ev(a) and r["both_go"]
    if new:
        norm=h._normalized_record_w1h
        assert all(norm(x) is x for x in args)
        for j in range(4):
            a=copy.deepcopy(args)
            a[j]["name"]=Trap(a[j]["name"])
            a[j]["unused"]=[(Trap("abc"),{"x":Trap("xyz")})]
            r=ev(a)
            show("trap-"+str(j),r)
            assert r==control
        a=copy.deepcopy(args)
        a[3]["voxel_unload"]={"custom":"stand-in"}
        orig=g.classify_unload_fv_status
        def fail(v):
            if v is a[3]["voxel_unload"]: raise ArithmeticError
            return orig(v)
        with patch.object(g,"classify_unload_fv_status",side_effect=fail):
            y=ev(a)
            show("unload-throw-h2",y)
            assert y["tech_reasons"]==["s202:unhandled_eval_exception:ArithmeticError"]
            assert not y["seeds"]["s101"]["tech_reasons"] and y["numbers_withheld"]
        with patch.object(h,"_normalized_record_w1h",side_effect=MemoryError):
            for label,fn in [("eval",lambda:ev(args)),("bind",lambda:h.check_reuse_binding_w1h({}, {},arm_name=t.G1))]:
                try:fn()
                except MemoryError:print(label,"entry MemoryError escaped")
                else:raise AssertionError
        for n in (6,10,13):
            for cycle in (False,True):
                x=[Trap("word")]
                if cycle:x.append(x)
                for _ in range(n):x=[x,x]
                y=norm(x)
                ids=set()
                stack=[y]
                while stack:
                    u=stack.pop()
                    if type(u) is list and id(u) not in ids:
                        ids.add(id(u))
                        stack.extend(u)
                print("shared",n,cycle,n+1,len(ids))
                assert len(ids)==(2**(n+1)-1 if cycle else n+1)
                assert h.raw_number_errors_w1h(x,kind="receipt")==h.raw_number_errors_w1h(y,kind="receipt")
        assert not calls
# Number of links visited by the formatter, measured without relying on timings.
format_path=h._path_text_w1h
def count(node):
    global links
    q=node
    while q is not None:
        links+=1
        q=q[0]
    return format_path(node)
for n in (32,128,256):
    for depth in (0,n):
        x=[Decimal("1e-400")]*n
        for _ in range(depth):x={"":x}
        links=0
        with patch.object(h,"_path_text_w1h",count):
            errors=h.raw_number_errors_w1h(x,kind="receipt")
        assert len(errors)==n and links==(depth+1)*n
        if depth==0: ref=errors
        else: assert errors==ref
        print("paths",n,"leading-empty",depth,"links",links,"path-chars",sum(len(s.split(":",1)[1]) for s in errors))
