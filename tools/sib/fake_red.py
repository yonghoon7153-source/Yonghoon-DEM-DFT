#!/usr/bin/env python3
"""fake_red.py — 시험용 가짜 ORCA (SIB 환원 차례). 계산하지 않는다: 에너지 · 스핀 · 진동은 시험하려고 지어낸 수다. 진짜 기계에 두지 않는다.

  `fake_red.py <잡>.inp` 로 불려 ORCA 6.1.1 꼴의 출력을 낸다 (스핀 절 · 유전율 줄 · 진동 · 떨림 표 · 열화학).
  FAKE_RED = JSON 파일: {"잡 이름이나 그 앞부분": {"E": 시작에서의 차 (Eh), "모드": …, "떨림": [i, j], "꼴": 다른 구조의 xyz 파일, "스핀": [..]}}
  모드 = ok · syntax · scf · noopt · imag (극소가 아님) · noimag (고비인데 허수가 없음) · two (허수 둘) · nospin · eps (유전율을 모른 척) · nosolv · mpi · oldver · noend · kill · hang · slow · cpscf (해석적 진동의 식이 안 풀려 꺼짐 — 수치 진동이면 된다) · cpscf2 (수치 진동이어도 거기서 꺼짐) · abort (어디서나 스스로 꺼짐)
"""
import json
import math
import os
import re
import signal
import sys
import time

ATOM = {"H": -0.5, "Li": -7.4, "C": -38.0, "O": -75.0, "F": -99.7, "Na": -162.1, "P": -341.1}
LEVEL = {"g": 0.0, "t": 0.0, "z": 0.3, "gn": 0.0, "tn": 0.0, "zn": 0.3, "v": -0.2, "m": -0.3, "vf": -0.2, "v10": -0.2, "v65": -0.2, "vg": -0.2, "mg": -0.3, "lam": -0.2, "x3": -0.1, "x4": -0.15, "c3": -0.12,
         "m10": -0.3, "m65": -0.3, "mf": -0.3, "vr": -0.2, "mr": -0.3, "vr_a": -0.2, "mr_a": -0.3, "c3t": -0.12}


def look(name):
    P = json.load(open(os.environ["FAKE_RED"], encoding="utf-8")) if os.environ.get("FAKE_RED") else {}
    k = max((k for k in P if name.startswith(k)), key=len, default=None)
    return P[k] if k else {}


def main():
    path = sys.argv[1]; name = re.sub(r"\.inp$", "", os.path.basename(path)); text = open(path, encoding="ascii").read(); L = text.rstrip("\n").split("\n"); c = look(name); mode = c.get("모드", "ok"); lev = name.rsplit(".", 1)[1]; num = lev in ("gn", "tn", "zn")
    w = lambda s="": print(s, flush=True)
    if os.environ.get("FAKE_RED_LOG"):
        open(os.environ["FAKE_RED_LOG"], "a").write(name + "\n")
    w(f"                         Program Version {'6.0.0' if mode == 'oldver' else '6.1.1'}  -  RELEASE   -\n" + "=" * 80 + "\n                                       INPUT FILE\n" + "=" * 80 + f"\nNAME = {name}.inp")
    for i, ln in enumerate(L, 1):
        w(f"|{i:3d}> {ln}")
    w(f"|{len(L) + 1:3d}> \n|{len(L) + 2:3d}>                          ****END OF INPUT****\n" + "=" * 80)
    if mode == "syntax":
        w("                              INPUT ERROR\nUNRECOGNIZED OR DUPLICATED KEYWORD(S) IN SIMPLE INPUT LINE"); return 25
    bang, atoms, on, q, m = next(ln for ln in L if ln.startswith("!")).upper().split(), [], False, 0, 1
    for ln in L:
        if ln.startswith("* xyz"):
            q, m = map(int, ln.split()[2:4]); on = True
        elif ln.startswith("*"):
            on = False
        elif on:
            f = ln.split(); atoms.append((f[0], [float(x) for x in f[1:4]]))
    if c.get("꼴") and lev in ("g", "t", "z", "gn", "tn", "zn", "fp", "fm"):
        X = open(c["꼴"]).read().split("\n"); atoms = [(ln.split()[0], [float(v) for v in ln.split()[1:4]]) for ln in X[2:2 + int(X[0])]]
    eps = re.search(r"^%cpcm epsilon ([\d.]+)", text, re.M); eps = float(eps[1]) if eps else None
    solv = eps is not None or any(b.startswith("SMD(") for b in bang)
    e = sum(ATOM[a] for a, _ in atoms) + c.get("E", 0.0) + c.get("수준", {}).get(lev, 0.0) + LEVEL.get(lev, 0.0)
    if eps and mode != "eps":
        e -= 0.05 * (1 - 1 / eps)
    if mode == "kill":
        os.kill(os.getpid(), signal.SIGKILL)
    if mode == "slow":
        time.sleep(0.6)
    if mode == "hang":
        time.sleep(900)
    if solv and mode != "nosolv":
        w(f"--------------------\nCPCM SOLVATION MODEL\n--------------------\nCPCM parameters:\n  Epsilon                                         ... {(eps or 20.49) if mode != 'eps' else 80.4:12.4f}\n  Epsilon function type                           ...         CPCM" + (f"\nSolvent:                                          ... {next(b for b in bang if b.startswith('SMD('))[4:-1]}\nSMD-CDS solvent descriptors:\n  Soln                                            ...       1.3588" if any(b.startswith("SMD(") for b in bang) else ""))
    w("--------------\nSCF ITERATIONS\n--------------")
    if mode == "scf":
        w("       *           SCF NOT CONVERGED AFTER 300 CYCLES      *\nORCA finished by error termination in LEANSCF"); return 55
    mo = re.search(r'^%moinp "([^"]+)"', text, re.M)
    if ("MOREAD" in bang) != bool(mo) or (mo and not os.path.exists(mo[1])):      # 이어받을 궤도 파일이 없으면 ORCA 도 멈춘다
        w("INPUT ERROR\nCannot open the orbital file"); return 25
    if mo:
        w(f"---------------------\nINITIAL GUESS: MOREAD\n---------------------\nGuess MOs are being read from file: {mo[1]}\nInput Geometry matches current geometry (good)")
    open(name + ".gbw", "w").write(f"{name} {e:.6f}")
    if mode == "mpi":
        w("[node][btl_tcp.c:559] recv(23) failed: Connection reset by peer (104)"); return 1
    opt = any("OPT" in b for b in bang)
    if num != ("NUMFREQ" in bang) or (lev == "tn") != ("NumHess true" in text):
        w("UNRECOGNIZED OR DUPLICATED KEYWORD(S) IN SIMPLE INPUT LINE"); return 25      # 수치 진동의 이름과 낱말은 짝이다
    if mode == "abort" or (mode == "cpscf" and "OPTTS" in bang and not num):
        w(f"[file orca_tools/qcmsg.cpp, line 394]:\n  .... aborting the run\n\nORCA finished by error termination in {'GSTEP' if mode == 'abort' else 'SCF RESPONSE'}"); return 1
    if opt and mode == "noopt" and ("FREQ" in bang or num):   # 뒤에 진동이 남아 있으면 거기서 꺼지고, 이완뿐이면 경고만 적고 끝까지 간다
        w("       The optimization did not converge but reached the maximum\nORCA finished by error termination in GSTEP"); return 1
    if opt and mode == "noopt":
        w("       The optimization did not converge but reached the maximum\n       number of optimization cycles. Please check your results very carefully.")
    elif opt:
        w("         *                GEOMETRY OPTIMIZATION CYCLE   1            *\n                    ***        THE OPTIMIZATION HAS CONVERGED     ***\n               *** FINAL ENERGY EVALUATION AT THE STATIONARY POINT ***")
    w("---------------------------------\nCARTESIAN COORDINATES (ANGSTROEM)\n---------------------------------\n" + "\n".join(f"  {a:<2s} {p[0]:12.6f} {p[1]:12.6f} {p[2]:12.6f}" for a, p in atoms) + "\n")
    hf = e - LEVEL.get(lev, 0.0) + c.get("하트리폭", 0.0) + 0.5 - (0.03 if lev == "x4" else 0.0)      # 상관 계산의 하트리–폭은 수준이 달라도 같은 상태면 같다 ("하트리폭" = 다른 상태로 간 척)
    w(f"Total Energy       :  {hf if lev[0] in 'cx' else e:24.14f} Eh            -1000.00000 eV")
    if m > 1:
        w(f"----------------------\nUHF SPIN CONTAMINATION\n----------------------\nExpectation value of <S**2>     :     {c.get('S2', 0.753):.6f}\nIdeal value S*(S+1) for S=0.5   :     0.750000")
    if m > 1 and mode != "nospin":
        sp = c.get("스핀") or [0.0] * (len(atoms) - 1) + [1.0]
        w("------------------------------------------\nLOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS\n------------------------------------------\n" + "\n".join(f"{i:4d} {a:<2s}:   {0.1:9.6f}   {s:9.6f}" for i, ((a, _), s) in enumerate(zip(atoms, sp))) + "\nSum of atomic charges : 0.0\n")
    else:
        w("----------------------\nLOEWDIN ATOMIC CHARGES\n----------------------\n" + "\n".join(f"{i:4d} {a:<2s}:   {0.1:9.6f}" for i, (a, _) in enumerate(atoms)) + "\n")
    w(f"-------------------------   --------------------\nFINAL SINGLE POINT ENERGY {e:22.12f}\n-------------------------   --------------------")
    if mode == "cpscf2" or (mode == "cpscf" and "FREQ" in bang):
        w("Signal: Aborted (6)\nORCA finished by error termination in SCF RESPONSE\n  .... aborting the run"); return 1
    if num:                                                    # 옮긴 구조의 절과 에너지가 뒤에 이어진다 — 판독이 이것을 집으면 안 된다
        w("ORCA NUMERICAL FREQUENCIES\n<< Calculating on displaced geometry 1 (of 6) >>\n------------------------------------------\nLOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS\n------------------------------------------\n" + "\n".join(f"{i:4d} {a:<2s}:   {0.1:9.6f}   {9.0:9.6f}" for i, (a, _) in enumerate(atoms)) + f"\nSum of atomic charges : 0.0\n\nFINAL SINGLE POINT ENERGY {e + 7:22.12f}\n")
    if "FREQ" in bang or num:
        n = len(atoms); neg = {"imag": [-150.0], "two": [-420.0, -160.0], "noimag": []}.get(mode, [-420.0] if "OPTTS" in bang else []); fr = [0.0] * 6 + neg; fr += [60.0 + 3000.0 * k / (3 * n) for k in range(3 * n - len(fr))]
        w("-----------------------\nVIBRATIONAL FREQUENCIES\n-----------------------\n"); [w(f"{k:6d}: {v:11.2f} cm**-1") for k, v in enumerate(fr)]
        V = [[0.0] * (3 * n) for _ in range(3 * n)]; i, j = c.get("떨림", [0, 1]); u = [atoms[i][1][k] - atoms[j][1][k] for k in range(3)]; r = math.hypot(*u)
        for k in range(3 * n):
            V[k][(k + 5) % (3 * n)] = 1.0
        if neg:
            V[6] = [0.0] * (3 * n)
            for k in range(3):
                V[6][3 * i + k] = 0.6 * u[k] / r; V[6][3 * j + k] = -0.6 * u[k] / r
        w("\n------------\nNORMAL MODES\n------------\n\nThese modes are the Cartesian displacements weighted by the diagonal matrix\n")
        for c0 in range(0, 3 * n, 6):
            cols = range(c0, min(c0 + 6, 3 * n)); w("          " + "".join(f"{k:11d}" for k in cols)); [w(f"{a:7d}  " + "".join(f"{V[k][a]:11.6f}" for k in cols)) for a in range(3 * n)]
        z = sum(v for v in fr if v > 0) * 0.5 / 219474.63; h = e + z + 0.0038; rot1 = 0.01; sn = 0.000944 * math.log(2) if "__p" in name else 0.0; rot, ts = rot1 - sn, 0.045 - sn - c.get("dG", 0.0)
        w(f"\n--------------------------\nTHERMOCHEMISTRY AT 298.15K\n--------------------------\nQuasi RRHO          ...     True\nElectronic energy                ... {e:14.8f} Eh\nZero point energy                ... {z:13.8f} Eh\nTotal Enthalpy                    ... {h:14.8f} Eh")
        w(f"Rotational entropy                ... {rot:15.8f} Eh\n|  sn= 1 | S(rot)= {rot1:16.8f} Eh   1.0 kcal/mol|\nFinal Gibbs free energy         ... {h - ts:14.8f} Eh")
    if mode != "noend":
        w("                             ****ORCA TERMINATED NORMALLY****\nTOTAL RUN TIME: 0 days 0 hours 0 minutes 1 seconds 1 msec")
    return 0


if __name__ == "__main__":
    sys.exit(main())
