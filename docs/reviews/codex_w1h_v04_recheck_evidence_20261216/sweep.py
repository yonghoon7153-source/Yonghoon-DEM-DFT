"""Q2: exact mechanical predicates, two sealed reference vectors, 44 upper/absolute boundaries."""
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
import json
import math
import sys

sys.path.insert(0, "scripts")
import suyoung_3d_wave1g as g

def encode(v):
    return json.dumps(v, sort_keys=True, allow_nan=False)


def full_gate(x, y, k):
    if k.startswith("ke_"):
        return 0 <= x < F("0.01")
    if k.startswith("p_"):
        return abs(x-F("0.3")) < F("0.045") and abs(x-y) < F("0.03")
    return abs(x-y) < F("0.01" if k.startswith("phi") else "0.05")


def edges(a):
    for k in ("ke_am_over_wext_target","ke_se_over_wext_target"):
        yield k,Decimal("0.01"),6
    for k in ("p_top_at_target_gpa","p_bot_at_target_gpa","p_top_hold_last25_gpa","p_bot_hold_last25_gpa"):
        for sign in (-1,1):
            yield k,Decimal("0.30")+sign*Decimal("0.045"),5
            yield k,a[k]+sign*Decimal("0.03"),5
    for sign in (-1,1):
        yield "phi_deformed_j_load",a["phi_deformed_j_load"]+sign*Decimal("0.01"),5
        yield "f_am_top_hold_end",a["f_am_top_hold_end"]+sign*Decimal("0.05"),4


def outcome(raw, parsed):
    return ("pass" if raw else "fail")+"_to_"+("pass" if parsed else "fail")


if __name__=="__main__":
    root=Path("docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/out_wave1g")
    total, ordinary, lower = Counter(), Counter(), Counter()
    count=0
    for seed in (101,202):
        a=json.loads((root/f"w1g_m3_mu25_v0025_12c_s{seed}.json").read_bytes(), parse_float=Decimal)
        for k,b,digs in edges(a):
            count+=1
            assert Decimal(str(float(b))) == b
            # 4,089 distinct raw JSON texts per edge. Use decimal arithmetic, never a binary increment.
            for i in range(-2044,2045):
                src = str(b + i*Decimal("1e-20"))
                fv = json.loads(src)
                assert g._dec(fv) == Decimal(str(fv))
                total[outcome(full_gate(F(src),F(a[k]),k), full_gate(F(str(fv)),F(a[k]),k))]+=1
            for i in range(-10,11):
                v=b+i*Decimal(1).scaleb(-digs)
                canonical=json.dumps(round(float(v),digs))
                assert F(canonical)==F(v)
                ordinary[outcome(full_gate(F(v),F(a[k]),k),full_gate(F(str(json.loads(canonical))),F(a[k]),k))]+=1
            if k.startswith("ke_"):
                for s in ("-1e-6","-3e-324","-2e-324","-1e-324","-1e-400","-0.0","0","1e-6"):
                    lower[outcome(full_gate(F(s),0,k),full_gate(F(str(float(s))),0,k))]+=1
    assert count == 44
    print(encode(dict(edges=count, ordinary=ordinary, around=total, ke_lower=lower)))
    # The two code paths read the same sealed vectors. No new physical values are estimated.
    for a1 in ("0.01","0.75861","0.8598","0.33018"):
        b=Decimal(a1)
        v=math.nextafter(float(b),0.0)
        print(encode(dict(edge=a1, next_down=str(v), inner_raw=str(b-Decimal("1e-19")),
                          inner_parsed=str(float(b-Decimal("1e-19"))))))
