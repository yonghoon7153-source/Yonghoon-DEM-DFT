import time
import numpy as np, scipy, cupy as cp
print("SUMMARY numpy", np.__version__, "scipy", scipy.__version__, "cupy", cp.__version__)
p = cp.cuda.runtime.getDeviceProperties(0)
nm = p["name"].decode() if isinstance(p["name"], bytes) else p["name"]
print("SUMMARY gpu", nm, "mem_GB", round(cp.cuda.runtime.memGetInfo()[1] / 2**30, 1))
a = cp.random.random((4096, 4096))
b = a @ a
cp.cuda.Device(0).synchronize()
t = time.time()
b = a @ a
cp.cuda.Device(0).synchronize()
print("SUMMARY fp64_matmul_4096_s", round(time.time() - t, 3))
import cupyx.scipy.sparse as csp
import cupyx.scipy.sparse.linalg as cla
n = 200000
A = csp.diags([cp.full(n - 1, -1.0), cp.full(n, 4.0), cp.full(n - 1, -1.0)], [-1, 0, 1], format="csr")
rhs = cp.ones(n)
x, info = cla.cg(A, rhs, maxiter=5000)
print("SUMMARY cg_info", int(info), "rel_resid", float(cp.linalg.norm(A @ x - rhs) / cp.linalg.norm(rhs)))
import taichi as ti
ti.init(arch=ti.cuda)
f = ti.field(ti.f32, shape=1000)
@ti.kernel
def k():
    for i in f:
        f[i] = i * 2.0
k()
try:
    arch = ti.lang.impl.current_cfg().arch
except Exception:
    arch = "unknown"
print("SUMMARY taichi", ti.__version__, "arch", arch, "f999", float(f[999]))
