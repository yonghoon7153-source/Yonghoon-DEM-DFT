"""REQ04P-V8-1224 | Synthetic inputs only. Run from repository root."""
import contextlib
import io
import math
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, "scripts")
import req04_v8_faces as F
import req04_v8_table as T
import req04_v8_judge as J
import req04_v8_press as P

R = P.R
pi = math.pi


def extra_geometry():
    z = (.5,1.47,1.75,2.72)
    spheres = {1+i+4*j+16*k: ((i+.5)*1.1,(j+.5)*1.1,z[k],.5)
               for i in range(4) for j in range(4) for k in range(4)}
    contacts = list(intersecting(spheres,4.4))
    with TemporaryDirectory() as tmp:
        P.write_state(Path(tmp),200,spheres,contacts,dict(L_um=4.4,H_um=3.22,n_push=len(contacts)))
        got = P.faces_of(Path(tmp),200,save=False)
    count,cap,n = J.wide_pairs(spheres,contacts)
    print("extra geometry",got["check"]["failed"],"missing",got["info"]["n_contact_without_face"],
          "a95,cap,n",count,cap,n)
    assert not got["check"]["failed"] and (count,n)==(16,48)
    use,reason=T.use_of("extra",True,count,n)
    st = dict(P_MPa=200,kind="extra",bed="synthetic",settled=True,n_pairs=n,n_pairs_a95=count,
              use=use,use_reason=reason,lines=T.lines_of(got["rows"]))
    print("extra use, reason, reference count",use,reason,T.summary_rows([st])[0]["n_reference_only"])
    print("same counts at a registered stop",T.use_of("registered",True,count,n))


def retry_collect():
    import req04_v8_run as run
    with TemporaryDirectory() as tmp:
        base = Path(tmp)
        out = base/"out"
        out.mkdir()
        R.write_json(out/"now.json", {"rehearsal":"200:1"})
        # An exception before the tar is opened leaves the scratch directory in place.
        def interrupt(*args):
            raise InterruptedError("synthetic")
        saved = J.write_result
        try:
            J.write_result = interrupt
            with contextlib.redirect_stdout(io.StringIO()):
                run.collect(out)
        except InterruptedError:
            pass
        finally:
            J.write_result = saved
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            rc = run.main(["collect","--out",str(out)])
        print("collection after interrupt: rc",rc,"dirs",len(list(base.glob("req04_v8_result_*[0-9]"))),
              "archives",len(list(base.glob("req04_v8_result_*.tar.gz"))))


def close(x, y):
    assert math.isclose(x, y, rel_tol=2e-12, abs_tol=2e-14), (x, y)


def strength(a, w, share):
    return math.sqrt(2 * 22060 * w / (pi * a * (1 - .356**2))) * share


def pick(rs, which="all", pop="inner", orient="all", w=.28):
    return next(x for x in rs if x["rows"] == which and x["population"] == pop
                and x["orient"] == orient and x["W_Jm2"] == w)


def lattice(s, radius):
    return {1+x+4*y+16*z: ((x+.5)*s, (y+.5)*s, (z+.5)*s, radius(1+x+4*y+16*z))
            for x in range(4) for y in range(4) for z in range(4)}


def intersecting(spheres, length):
    # All overlapping pairs, independent of the program's neighbour list.
    from itertools import combinations
    for i, j in combinations(spheres, 2):
        p, q = spheres[i], spheres[j]
        d = math.sqrt(sum((math.remainder(p[k]-q[k], length) if k < 2
                           else p[k]-q[k])**2 for k in range(3)))
        if d < p[3] + q[3]:
            h = (d*d+p[3]**2-q[3]**2)/(2*d)
            yield (i, j, d, 1., pi*(p[3]**2-h*h))


def process(spheres, length, cs):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        P.write_state(root, 100, spheres, cs, dict(L_um=length, H_um=length,
                      n_push=sum(f > 0 for _, _, _, f, _ in cs)))
        result = P.faces_of(root, 100, save=False)
    print("geometry failed", result["check"]["failed"], "contact_without_face",
          result["info"]["n_contact_without_face"], "a95,cap,pairs", J.wide_pairs(spheres, cs))
    assert not result["check"]["failed"] and not result["info"]["n_contact_without_face"]
    return result["rows"]


def shadow():
    u = 1.002
    s = lattice(u, lambda i: .51 if i in (22,23) else .50)
    s[65] = (2*u+.02,1.5*u+.47,1.5*u+.08,.60)
    cs = list(intersecting(s,4*u))
    rows = process(s,4*u,cs)
    corrected = []
    excluded = []
    for row in rows:
        i,j = row["i"],row["j"]
        if row["a_um"] > 0 and 65 not in (i,j):
            p,q,b = s[i],s[j],s[65]
            d = math.dist(p[:3],q[:3])
            n = [(q[k]-p[k])/d for k in range(3)]
            h = (d*d+p[3]**2-q[3]**2)/(2*d)
            v = [b[k]-p[k]-h*n[k] for k in range(3)]
            tang = math.sqrt(sum(y*y for y in v)-sum(v[k]*n[k] for k in range(3))**2)
            # On this plane: dot(x, unit_tangent) <= limit is necessary to beat 65.
            limit = (sum(y*y for y in v)-b[3]**2-h*h+p[3]**2)/(2*tang)
            if limit < -row["a_um"]:
                print("separated", i,j, "limit", limit, "radius", row["a_um"],
                      "face", row["area"], "expected 0 actual", row["share"])
                excluded.append((i,j))
                row = dict(row,share=0.)
        corrected.append(row)
    assert excluded == [(22,23),(22,26),(23,27)]
    for name, rs in [("actual", rows), ("only remove proven misses", corrected)]:
        x = pick(T.lines_of(rs), "bonded")
        print(name, "bonded inner all n, area, share_aw_p10, strength_aw_p10_MPa",
              *(T._say(x[k]) for k in ("n_face","A_face_um2","share_aw_p10","strength_aw_p10_MPa")))
        vals = [x for x in rs if x["population"]=="inner" and x["share"]>0]
        total = math.fsum(v["area"] for v in vals)
        part = 0.
        for x in sorted(vals,key=lambda v:strength(v["a_um"],.28,v["share"])):
            part += x["area"]
            if part >= total/10:
                print("independent weighted rank",name,"area goal",total/10,"sum through rank",part,
                      "MPa",strength(x["a_um"],.28,x["share"]))
                break
    h = (u**2+.50**2-.51**2)/(2*u)
    a = math.sqrt(.50**2-h*h)
    print("independent square share, MPa", pi*a*a/u**2, strength(a,.28,pi*a*a/u**2))
    close(pick(T.lines_of(corrected),"bonded")["strength_aw_p10_MPa"], strength(a,.28,pi*a*a/u**2))


if __name__ == "__main__":
    extra_geometry()
    retry_collect()
    shadow()
