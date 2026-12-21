"""usage: t6_repeat.py cells seed n_se amplitude_um rep - the same toy bed with starting points moved by a tiny random amount (stand-in for a repeat run / summation order)."""
import sys, time, numpy as np, toy2d as T
c, sd, nse, amp, k = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]); t = time.time()
s = T.Toy(c, sd, Lx=11.0, n_am=2, n_se=nse, dens=.45); s.x += np.random.default_rng(1000 + k).normal(0, amp, s.x.shape)
s.load(); s.hold({6: 495, 7: 578}[c]); h = np.array([a[4] for a in s.hist if a[0] == "hold"])
print("c %d seed %d start moved by %.0e um, repeat %d | f_end %.4f mean f %.4f | lid %.4f p %.3f | %.0f s" % (c, sd, amp, k, h[-1], h[len(h) // 3:].mean(), s.zl - s.zf, s.p, time.time() - t), flush=True)
