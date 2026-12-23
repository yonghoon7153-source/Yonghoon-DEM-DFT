"""Where could a drift of -1.0e-8 per step come from?  Sum of the 27 weights as float32 makes it, with and without fused multiply-add (one rounding), at random places."""
import numpy as np
f = np.float32; rng = np.random.default_rng(1); n = 4_000_000
r = lambda x: np.asarray(x, np.float64).astype(f)                                  # one rounding of an exact (double) result
def weights(fx, fma):
    fx = fx.astype(f); d = np.float64
    a, b, c = f(1.5) - fx, fx - f(1.0), fx - f(0.5)
    w0, w2 = f(0.5) * (a * a), f(0.5) * (c * c)
    w1 = r(0.75 - d(b) * d(b)) if fma else f(0.75) - b * b
    return [w0, w1, w2]
def total(fx, fma, gather_fma):
    d = np.float64; w = [weights(fx[:, k], fma) for k in range(3)]; s = np.zeros(len(fx), f)
    for i in range(3):
        for j in range(3):
            for k in range(3):
                q = w[0][i] * w[1][j]                                              # float32 product
                s = r(d(q) * d(w[2][k]) + d(s)) if gather_fma else s + q * w[2][k]
    return s
fx = rng.uniform(0.5, 1.5, (n, 3))
for name, a, b in (("no fused operations", False, False), ("fused in the weights only", True, False), ("fused in the sum only", False, True), ("fused in both", True, True)):
    e = total(fx, a, b).astype(np.float64) - 1
    one = sum(x.astype(np.float64) for x in weights(fx[:, 0], a)) - 1
    print(f"{name:28s} mean of (sum of weights - 1) = {e.mean():+.2e}  (+- {e.std() / n ** 0.5:.0e})   one axis {one.mean():+.2e}")
