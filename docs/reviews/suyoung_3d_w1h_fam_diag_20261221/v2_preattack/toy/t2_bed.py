"""usage: t2_bed.py cells seed Lx n_am out.npz [n_se]  - full toy run (load + hold) and saved end state + every hold frame."""
import sys, time, numpy as np, toy2d as T
c, seed, Lx, nam, out = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
t = time.time(); nse = int(sys.argv[6]) if len(sys.argv) > 6 else None; s = T.Toy(c, seed, Lx=Lx, n_am=nam, n_se=nse, dens=.45)
s.load(); n1 = s.nstep; tl = time.time() - t
s.hold({6: 495, 7: 578, 10: 825, 12: 990, 14: 1155}[c])
h = np.array([(b, l, p, f) for k, b, l, p, f in s.hist if k == "hold"]); q = np.array([(b, l, p, f) for k, b, l, p, f in s.hist if k == "load"])
np.savez_compressed(out, x=s.x, v=s.v, C=s.C, F=s.F, e3=s.e3, fid=s.fid, gid=s.gid, am=s.am, m=s.m, vol=s.vol, zl=s.zl, zf=s.zf, c=c, seed=seed, Lx=Lx, nam=nam, hold=h, load=q,
                    gaps=s.top_gaps(), por=s.por(), k_am=s.k_am, damp=s.damp, vslow=s.vslow)
print("c %d seed %d pts %d nf %d | load %d steps %.0f s | por %.3f lid %.4f um phase %.3f | f_end %.4f p_end %.4f | hold f min %.4f max %.4f sd(last 40) %.4f | AM gaps %s" % (
    c, seed, len(s.x), s.nf, n1, tl, s.por(), s.zl - s.zf, (s.zl / s.dx) % 1, h[-1, 3], h[-1, 2], h[:, 3].min(), h[:, 3].max(), h[-40:, 3].std(), np.round(s.top_gaps(), 3)), flush=True)
