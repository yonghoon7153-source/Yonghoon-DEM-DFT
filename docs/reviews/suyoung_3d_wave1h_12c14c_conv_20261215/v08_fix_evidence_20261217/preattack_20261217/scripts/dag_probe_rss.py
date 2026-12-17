"""Looped DAG in a direct-API record: L = [L]; x0 = [L, L]; x_k = [x_{k-1}, x_{k-1}] put at h1['CANARY_dag'].
Usage (cwd = copy tree root): python3 -B dag_probe.py <n> [as_limit_MB]"""
import resource, sys, time, tracemalloc, copy
sys.path.insert(0, "/tmp/claude-0/s/185331330936/scratchpad/w1h_v08_preattack_out/scripts")
n = int(sys.argv[1])
lim = int(sys.argv[2]) if len(sys.argv) > 2 else 0
import pa_common as pc
root, av, pins, paths, args, kw, bcalls = pc.capture()
args, kw = list(args), dict(kw)
h = pc.h
L = []
L.append(L)
x = [L, L]
for _ in range(n):
    x = [x, x]
a = [copy.deepcopy(v) for v in args]
a[1]["CANARY_dag"] = x
if lim:
    resource.setrlimit(resource.RLIMIT_AS, (lim * 2**20, lim * 2**20))
t0 = time.time()
pass
try:
    sink = {}
    res = h.evaluate_w1h_refine_12c_14c(*a, **dict(kw, detail_sink=sink))
    peak = int([l for l in open("/proc/self/status") if l.startswith("VmHWM")][0].split()[1]) * 1024
    tr = sink.get("tech_reasons") or []
    print(f"n={n} RETURNED mech={res['mechanical_verdict']} tech_public={res['tech_reasons'][:2]} n_detail_tech={len(tr)}"
          f" first={tr[:1]} t={time.time()-t0:.2f}s peak_MB={peak/2**20:.0f}")
except BaseException as e:  # noqa
    peak = int([l for l in open("/proc/self/status") if l.startswith("VmHWM")][0].split()[1]) * 1024
    print(f"n={n} RAISED {type(e).__name__} t={time.time()-t0:.2f}s peak_MB={peak/2**20:.0f}")
