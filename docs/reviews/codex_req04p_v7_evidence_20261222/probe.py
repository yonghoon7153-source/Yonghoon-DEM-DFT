"""Out-of-sample checks of the public v7 interfaces. No real runs or data."""
import csv
import hashlib
import math
import platform
import sys
from collections import Counter
from decimal import Decimal as D, localcontext, ROUND_HALF_EVEN
from fractions import Fraction as F
from io import StringIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import test_req04_weak_boundary as t
import req04_weak_boundary as w

S, T = "hold_2p5", "hold_3p0"
C = ("comp_fixed025", "10", "211", "0.11")
M = ("main", "10", "211", "0.56")
M2 = M[:3] + ("0.28",)
bed = {k: r for k, r in t.campaign().items() if k[1:3] == ("10", "211")}
sha = lambda b: hashlib.sha256(b).hexdigest()


def rows(b):
    return list(csv.DictReader(StringIO(b.decode("utf8"))))


def files(runs):
    return w.package(t.PLAN, list(runs.values()), t.TESTS)


def bykey(pack, k, s):
    return next(r for r in rows(pack.files["verdicts.csv"])
                if tuple(r[c] for c in ("arm", "P_fab_MPa", "seed", "W_Jm2", "state")) == k + (s,))


def view(p):
    v = [r["verdict"] for r in rows(p.files["verdicts.csv"]) if r["seed"] == "211" and "run_missing" not in r["reasons"]]
    return sorted(Counter(v).items()), len(p.files) - 1


def pct3(x):
    with localcontext() as c:
        c.prec, c.rounding = 3, ROUND_HALF_EVEN
        return format(D(x.numerator * 100) / D(x.denominator), "f")


def assertions():
    # Close the same vector loop in all four runs.  Change the area of a single
    # inner pore face, compensating only via faces touching a boundary cell.
    def shrink(r):
        faces = {(f.i, f.j): f for f in r.faces}
        f = faces[1, 2]
        delta = [(0.00001 - float(f.A_GB_um2)) * float(x) for x in f.n]
        faces[1, 2] = f._replace(A_GB_um2="0.00001")
        for ij, sign in [((2, 6), 1), ((6, 8), 1), ((5, 8), -1), ((1, 5), -1)]:
            f = faces[ij]
            v = [float(f.A_GB_um2) * float(x) + sign * y for x, y in zip(f.n, delta)]
            a = math.hypot(*v)
            faces[ij] = f._replace(A_GB_um2=repr(a), n=tuple(repr(x / a) for x in v))
        return r._replace(faces=tuple(faces.values()))

    print("A export: positive area and count")
    for case, inputs in (("base", bed), ("cycle", {k: shrink(r) for k, r in bed.items()})):
        p = files(inputs)
        line = bykey(p, M, S)
        table, copy, sentences = (p.files[line[k + "_file"]] for k in ("table", "faces", "sentences"))
        z = "nz_ge_0.866"
        a = next(x for x in rows(table) if x["orient_bin"] == z and x["population"] == "inner" and x["rows"] == "all_faces")
        vals = [x for x in rows(copy) if x["orient_bin"] == z and x["population"] == "inner"]
        ratio = sum(F(x["A_GB_um2"]) for x in vals if x["n_alive"] == "0") / sum(F(x["A_GB_um2"]) for x in vals)
        sent = sentences.decode().splitlines()[1].split("결합 없는 면 = 수 ")[1].split(" · 면 기준")[0]
        print(case, view(p), [(x["face_id"], x["A_GB_um2"], x["n_alive"]) for x in vals],
              "table", a["ub_pore_nbr_area_frac"], "expected area %", pct3(ratio), "sentence", sent)
        assert len(vals) == 2 and float(ratio) == float(a["ub_pore_nbr_area_frac"])
        assert view(p) == ([("GO", 8)], 24)
    print("1 unbonded out of 2112 faces: expected %", pct3(F(1, 2112)), "actual", w._percent(F(1), F(2112)))


def wcheck():
    print("B W check: known excess and unavailable component")
    x = bed[M2].holds[S].forces
    for value, absent in [("0.9", False), ("0.9", True), ("0.9040004", False), ("0.904000401", False), ("0.904000401", True), ("1.0", False), ("1.0", True)]:
        r = bed[M]
        f = dict(r.holds[S].forces)
        f[36] = f[36][:1] + (value,) + f[36][2:]
        if absent:
            f[37] = f[37][:1] + (None,) + f[37][2:]
        r = t.with_hold(r, S, forces=f)
        inner = [b.bond_id for b in r.bonds if max(b.i, b.j) <= 4]
        den = max(abs(F(g[i][1])) for i in inner for g in (x, f))
        lower = max(abs(F(x[i][1])-F(f[i][1])) for i in x if f[i][1] is not None)
        inputs = {**bed, M: r}
        p = files(inputs)
        cell = next(c for c in w.decide(t.PLAN, inputs.values(), t.TESTS) if c.key == M and c.state == S)
        q = cell.checked.qual[S]
        print("Fs36", value, "Fs37_missing", absent, "inner", inner, "max_inner", float(den),
              "observed_max_diff", float(lower), "exceed_certain", lower * 200 > den,
              "actual", q["s4_wcheck"], q["s4_wcheck_components"], view(p))
    for why, r in (("setup", bed[M]._replace(setup=bed[M].setup[:2]+("0.0000125",))),
                   ("zero", t.with_hold(bed[M], S, forces={i:("0",)+v[1:] for i,v in bed[M].holds[S].forces.items()}))):
        d = {**bed, M:r}
        if why == "zero":
            d[M2] = t.with_hold(bed[M2], S, forces={i:("0",)+v[1:] for i,v in bed[M2].holds[S].forces.items()})
        p = files(d)
        print(why, bykey(p, M, S)["reasons"], "comp", bykey(p, C, S)["verdict"], view(p))
    print("control Fn exceeds and Fs n/a", w.wcheck_status([dict(Fn="exceed", Fs="na", taub="pass", taut="pass")]))


def leak():
    print("C external inference: one hold has no readable normal forces")
    outs = []
    for step in (15400,15500):
        r = bed[C]._replace(breaks=((34,step),(35,25700)))
        f = {b.bond_id:(None,"0.4","0.02","0.01") for b in r.bonds if b.bond_id != 34 or step > 15400}
        p = files({**bed, C:t.with_hold(r,S,forces=f)})
        a, b = bykey(p,C,S), bykey(p,C,T)
        outs.append({k:p.files[b[k+"_file"]] for k in ("faces","table","sentences")})
        assert a["verdict"]=="HOLD" and b["verdict"]=="GO" and not a["faces_file"]
        # Everything up to this 'if' and inference is externally visible.
        faces, table = rows(outs[-1]["faces"]), rows(outs[-1]["table"])
        count = int(a["reason_counts"].split("force_source:")[1].split(";")[0])
        n0 = sum(int(x["n_bond_S3"]) for x in faces)+int(table[0]["exclusion_reasons"].split("no_face:")[1].split(";")[0])
        print("external sum S3 by face",sum(int(x["n_bond_S3"]) for x in faces),table[0]["exclusion_reasons"],
              "n_geom",table[0]["n_excluded_geom"],"frac",table[0]["frac_excluded_geom_S3"])
        print("break step", step, "2.5", a["verdict"], a["reason_counts"], "3.0", b["verdict"], "S3", n0,
              "external upper bound on 2.5 breaks", n0-count)
        if count == n0:
            inner = [x for x in faces if x["population"]=="inner"]
            ratio = math.pi * float(F(1,16)*sum(int(x["n_bond_S3"]) for x in inner)/sum(F(x["A_GB_um2"]) for x in inner))
            print("inner S3", sum(int(x["n_bond_S3"]) for x in inner), "area",sum(F(x["A_GB_um2"]) for x in inner))
            truth = next(x for x in rows(p.inside) if x["run_id"]==a["run_id"] and x["state"]==S and
                         x["population"]=="inner" and x["orient_bin"]=="all" and x["rows"]=="all_faces")
            print("inferred 2.5 inner phi_area_total", ratio, "internal", truth["phi_area_total"])
            assert ratio == float(truth["phi_area_total"])
    print("3.0 three files identical", outs[0]==outs[1])
    assert outs[0]==outs[1]


def edge():
    print("D no valid face for any bond, with and without one raw bond")
    for k in (0,1):
        inputs = {}
        for key, r in bed.items():
            b = r.bonds[-1]
            assert b.bond_id == 38
            b = b._replace(a_used_um=b.a_req_um,F_rc_nN=w.critical_force_nN(b.a_req_um,r.W_Jm2))
            h = {s:v._replace(forces={38:v.forces[38]} if k else {}) for s,v in r.holds.items()}
            inputs[key] = r._replace(bonds=(b,) if k else (),breaks=(),holds=h)
        p = files(inputs)
        row = bykey(p,C,S)
        print("raw",k,"verdict",row["verdict"],row["reasons"],view(p))
        if row["faces_file"]:
            a = rows(p.files[row["faces_file"]])
            print("comp covered S3",sum(int(x["n_bond_S3"]) for x in a),
                  "excluded",rows(p.files[row["table_file"]])[0]["exclusion_reasons"])
    print("E first sample: tamper control")
    r = bed[M2]
    rec = ((5100, "2.5", "2.5"),) + r.holds[S].records[1:]
    for h in (rec,rec[1:]):
        p = files({M2:t.with_hold(r,S,records=h)})
        print("first",h[0][0],"prior",r.S3_step,"end",w.settle(h,"2.5")[0],view(p),bykey(p,M2,S)["reasons"] or "-")


def readings():
    print("F four readings")
    r = bed[M]
    original = r.holds[S].records
    for label, records in (("extra", original+((15500,"2.5","2.5"),)),
                           ("unreadable", ((5100,None,"1.0"),)+original[1:])):
        print(label, w.settle(records, "2.5"))
    for label, group in (("missing setup", [r._replace(setup=None)]), ("duplicate", [r,r])):
        p = w.package(t.PLAN, group, t.TESTS)
        x = bykey(p,M,S)
        print(label,x["verdict"],x["reasons"],view(p))


if __name__=="__main__":
    print("Python", platform.python_version(), "synthetic only, verdicts and number of exported files excluding verdicts.csv")
    assertions()
    wcheck()
    leak()
    edge()

    readings()
