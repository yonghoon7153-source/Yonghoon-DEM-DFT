"""Integer replay of the 16th-power sign. Read the sealed G1 and boundary records."""
from pathlib import Path
import json

base = Path(__file__).parent
by_case = [json.loads(x) for x in (base/"posix"/"boundary.stdout").read_bytes().splitlines()]
g1 = Path("docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/post_stage1/t16_w1g_m3_mu25_v0025_12c_s101.json")
rows = json.loads(g1.read_bytes(), parse_float=str)["offsets"]


def integer(token, places):
    main, _, fract = str(token).partition(".")
    assert len(fract) <= places and main.isdigit()
    return int(main + fract.ljust(places, "0"))


def product(seq):
    out = 1
    for n in seq:
        out *= n
    return out


a = product(integer(r["tau2_bulk_fv"], 4) for r in rows)
v = next(x["h1_four_digit_units"] for x in by_case if x["case"] == "recipe")
assert len(rows) == len(v) == 16
del v[1]
def compare(tok):
    b = product(v)*integer(tok, 16)
    assert 0 < b < a*10**12
    return b*10**16 - a*10**12*9**16


for lit in ("4.5899999999999990", "4.5899999999999998", "4.5900"):
    rec = next(x for x in by_case if x.get("token")==lit)
    raw = compare(lit)
    parsed = compare(str(rec["parsed"]))
    print(lit, "4dp_remainder",integer(lit,16)%10**12, "raw_gap",raw,"parsed_gap",parsed,"reported",rec["result"][1])
    if lit.endswith("9998"):
        assert raw < 0 < parsed and not rec["combined"] and rec["result"] == ["TECH_ERROR"] * 2
