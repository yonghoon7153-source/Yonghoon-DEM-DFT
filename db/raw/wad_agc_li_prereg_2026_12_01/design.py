"""Design-space scan: lattice match + atom count + QE-GPU memory model for every pair (scratch, no DFT).

Memory model (calibrated on our own probe ledger, 52/520 Ry, GBRV/pslibrary USPP + Ag ONCV):
  M_CPU = 16 B * [ ngm * (max_t(nij_t + nab_t) + 137) + N_pw * (N_beta + nbnd) ]
  ngm = 1351 * V[A^3] (ecutrho 520), N_pw = 42.7 * V (ecutwfc 52)
  calibration points: V4 (122 at, 33.55 GB = exact by c0=137) · v5lite A/B/C (62.25/61.21/79.9 GB → model -8/-6/-13 %)
                      · V5 e70 (109 GB → -6 %)  ⇒ use M_CPU_safe = 1.15 * model ; GPU(gabia A6000) = 1.15 * CPU (V4 trial 1.142/1.147)
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from match import match, sq, hexl, rect, li110, li100, li111

ZV = {"Li": 3, "P": 5, "S": 6, "Cl": 7, "C": 4, "H": 1, "Ag": 19}
NH = {"Li": 13, "P": 18, "S": 18, "Cl": 18, "C": 8, "H": 2, "Ag": 18}
US = {"Li", "P", "S", "Cl", "C", "H"}          # Ag ONCV = norm-conserving (no Q(r))


def mem_GB(comp, V_A3, ecut=52.0):
    s = (ecut / 52.0) ** 1.5
    ngm = 1351.0 * V_A3 * s
    npw = 42.7 * V_A3 * s
    nel = sum(ZV[e] * n for e, n in comp.items())
    nbnd = int(max(1.2 * nel / 2, nel / 2 + 4))
    nbeta = sum(NH[e] * n for e, n in comp.items())
    dense = max([(NH[e] * (NH[e] + 1) // 2 + n) for e, n in comp.items() if e in US] or [0])
    model = 16.0 * (ngm * (dense + 137) + npw * (nbeta + nbnd)) / 1e9
    cpu = 1.15 * model
    return {"nat": sum(comp.values()), "nelec": nel, "nbnd": nbnd, "V_A3": round(V_A3, 1), "model_GB": round(model, 1),
            "cpu_est_GB": round(cpu, 1), "gpu_gabia_GB": round(1.15 * cpu, 1)}


def calib():
    # V4 s_outer A bound: SE4L s_outer 1x1 (Li52 P8 S42 Cl8) + C6H6, V 3728.6 A3 -> CPU est 33.55
    v4 = mem_GB({"Li": 52, "P": 8, "S": 42, "Cl": 8, "C": 6, "H": 6}, 3728.6)
    return v4


if __name__ == "__main__":
    print(calib())
