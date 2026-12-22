#!/usr/bin/env python3
"""Attack 10: can the step before the composite (pure SE to 300 MPa, choose the yield stress) be run with the tool as it is?  No MPM step is run here."""
import inspect
import json
import signal

from lab import eng, write


def attempt(f, seconds=20):
    def late(*_):
        raise TimeoutError(f"no answer in {seconds} s")
    signal.signal(signal.SIGALRM, late)
    signal.alarm(seconds)
    try:
        return f"works: {f()}"
    except BaseException as exc:
        return f"{type(exc).__name__}: {str(exc)[:160]}"
    finally:
        signal.alarm(0)


def main():
    small = dict(cells_per_d_se=4, seed=101, lx_um=4.0, ly_um=4.0, lz_um=5.0, d_am_um=2.0)
    res = {"bed_from_packing without AM (n_am_target=0)": attempt(lambda: eng.bed_from_packing(n_am_target=0, **small).info),
           "bed_from_packing, am_wt_frac=0": attempt(lambda: eng.bed_from_packing(am_wt_frac=0.0, n_am_target=1, **small).info)}
    bed = eng.bed_from_bodies([eng.Sphere((1.0, 1.0, 0.5), 0.5, 0)], materials=(eng.material_se(),), friction=((0.0,),), box_um=(2.0, 2.0, 1.2), cells_per_um=4, lid_um=1.0)
    res["clock() of a bed made with bed_from_bodies, SE only (run_bed calls it)"] = attempt(lambda: eng.clock(bed, platen_mach=0.0025)["dt"])
    import subprocess, sys
    text = subprocess.run([sys.executable, "-W", "ignore", eng.__file__, "RUN", "--help"], capture_output=True, text=True).stdout
    res["options of RUN with yield, sigma, modulus or material"] = [w for w in text.split() if w.startswith("--") and any(k in w for k in ("yield", "sigma", "e-se", "nu", "material"))]
    res["arguments of bed_from_packing"] = list(inspect.signature(eng.bed_from_packing).parameters)
    for k, q in res.items():
        print(k, "->", q, flush=True)
    write("a13_pure_se", dict(results=res))


if __name__ == "__main__":
    main()
