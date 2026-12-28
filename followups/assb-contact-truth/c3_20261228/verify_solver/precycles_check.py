"""Independent check of the post-hoc finding 'four pre-cycles instead of three': the slow-particle truths (N2 · N3, t1 10 h) are solved with the
independent solver for another number of pre-cycles, another starting composition of the body, or the nominal test SOC, and r_P / f_P are read with
the closed-form claim probability of verify_solver.py. Nothing here changes a verdict. Use: precycles_check.py [--quick]"""
import sys
from multiprocessing import Pool

import verify_solver as V

R_, F_ = ("rw1", "rw3", "rw10", "rw30", "rw100"), ("fw0.01", "fw0.001", "fw0.0001", "fw1e-06")
CASES = {"n3_x0": (3, V.X0, False), "n3_top": (3, V.X_TOP, False), "n3_name": (3, V.X0, True), "n4_x0": (4, V.X0, False), "n4_top": (4, V.X_TOP, False),
         "n4_name": (4, V.X0, True), "n10_x0": (10, V.X0, False), "n10_top": (10, V.X_TOP, False)}


class ReadoutN(V.Readout):
    """the same procedure with ncyc pre-cycles instead of 3 (one-group body only)"""

    def __init__(self, ncyc, **kw):
        super().__init__(**kw)
        self.ncyc = ncyc

    def prefix_ab(self, s):
        key = (s["app"], s["qb"], s["D"], s["body"], s["slow"])
        if key not in self.mem_ab:
            assert s["body"] == "one"
            gr = [dict(w=s["qb"] - (0.05 if s["slow"] else 0.0), x=self.xinit, D=s["D"], name="body")]
            if s["slow"]:
                k, v = s["slow"]
                gr.append(dict(w=0.05, x=V.X_TOP if s["app"] == "chg" else V.X0, D=s["D"], f=v if k == "fw" else 1.0, r=v if k == "rw" else 0.0, name="slow"))
            c, info = self.engine(gr, **self.kw), {}
            for _ in range(self.ncyc):
                c.charge(0.1, icut=V.CUT, cap_h=self.cv_cap)
                d = c.seg(("C", -0.05), vlim=3.0, mark=3.57)
            info["Qb"], info["Qb357"] = -d["q"], -d["q_mark"]
            if s["app"] == "dis":
                c.charge(0.1, icut=V.CUT, cap_h=self.cv_cap)
            c.seg(("V", 3.0 if s["app"] == "chg" else 4.3), dur=36000.0)
            info["hold_means"], info["hold_total"] = c.mean().tolist(), c.total()
            self.mem_ab[key] = (c, info)
        return self.mem_ab[key]


def job(a):
    case, app, soc, k = a
    n, x, name = CASES[case]
    keep = V.z_of
    try:
        if name:
            V.z_of = float
        r = ReadoutN(n, xinit=x).run(f"{'N3' if k.startswith('3') else 'N2'}|{app}|{soc}|t10|{k.lstrip('3') if k.startswith('3') else k}")
    finally:
        V.z_of = keep
    return a, {q: r[q] for q in ("D10", "G", "xc", "Qa", "Qb", "time_s")}


def main():
    quick = "--quick" in sys.argv
    cells = [("chg", "0.5")] if quick else [(a, s) for a in ("chg", "dis") for s in ("0.8", "0.5", "0.2")]
    keys = ("rw30",) if quick else R_ + F_ + ("3rw10", "3fw0.0001")
    with Pool(4) as p:
        res = dict(p.imap_unordered(job, [(c, a, s, k) for c in CASES for a, s in cells for k in keys], chunksize=2))
    for c in CASES:
        r = res[(c, "chg", "0.5", "rw30")]
        print(f"{c:8s} chg 0.5 normal r_w 30: D {r['D10']:+.3f} mV · P(false claim) {V.p_claim(r['D10'], r['G'], r['xc'], 'chg', 'normal'):.4f}", end="")
        if quick:
            print()
            continue
        out = []
        for a, s in cells:
            for noise in V.NOISE:
                P = {k: V.p_claim(res[(c, a, s, k)]["D10"], res[(c, a, s, k)]["G"], res[(c, a, s, k)]["xc"], a, noise) for k in keys}
                last = []
                for ks in (R_, F_):
                    good = "none"
                    for k in ks:
                        if P[k] > 0.05 or P.get("3" + k, 0.0) > 0.05:
                            break
                        good = k[2:]
                    last.append(good)
                out.append(f"{a} {s} {noise} {last[0]}/{last[1]}")
        print(" | " + " ; ".join(out))


if __name__ == "__main__":
    main()
