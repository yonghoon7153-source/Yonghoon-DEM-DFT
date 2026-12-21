import time, sys, numpy as np, math, toy2d as T
t = time.time(); s = T.Toy(6, 1, Lx=14.0); print("points", len(s.x), "fields", s.nf, "k_am", s.k_am, "nz", s.nz, "H0 %.2f por %.3f dt %.2e" % (s.H0, s.por(), s.dt), "set-up %.1f s" % (time.time() - t))
s.frame(-0.01 * s.cp_se, 1); t = time.time(); s.frame(-0.04 * s.cp_se, 20); print("per step %.2f ms" % ((time.time() - t) / 20 * 1e3))
