#!/usr/bin/env python3
"""fake_orca.py — 시험용 가짜 ORCA. **계산하지 않는다** (에너지는 판정 갈래를 시험하려고 지어낸 수다).

  진짜처럼 `orca <잡>.inp` 로 불려서 그 폴더에 `<잡>.xyz` 를 쓰고 ORCA 6.1.1 꼴의 출력을 표준출력으로 낸다.
  이완 낱말 (Opt) 이 없는 입력은 단일점 (+ 진동) 만 낸다 — 진짜처럼 수렴 줄 · 정류점 줄 · xyz 파일이 없다.
  zn_orca.py · zn_funnel.py 의 --selftest 와 test_zn_day1_block.py 가 쓴다. 진짜 기계에 두지 않는다.

  환경
    FAKE_ORCA_PLAN   '잡이름=모드,잡이름=모드' (안 적은 잡은 ok · '*=모드' 는 전부)
    FAKE_ORCA_SLEEP  이완 한 바퀴마다 쉬는 초 (기본 0) · FAKE_ORCA_CYCLES 이완 바퀴 수 (기본 3)
    FAKE_ORCA_SHIFT  '식=eV,식=eV' — 반응 에너지를 그만큼 옮긴다 (식 = d1_gas · d1_smd · d1_cpcm · ss_gas · ss_smd · pr · ac)
    FAKE_ORCA_E      '잡이름=Eh,잡이름=Eh' — 그 잡의 에너지를 그 수로 낸다 (다른 기계의 값과 맞대는 시험)
    FAKE_ORCA_LOG    부른 잡 이름을 이어 적을 파일

  모드  ok · syntax (모르는 낱말) · nohess (이완 뒤 진동수 절에서 죽음) · numhess (수치 헤시안 꼴 — 뒤에 어긋난 기하의 에너지 줄이 이어진다) ·
        smallimag (−11 cm-1) · imag (−45 cm-1) · ptransfer (양성자 하나가 옮겨 간다) · dropatom (원자 하나가 빠진다) · cn5 (물 하나가 멀어진다) · outlast (마지막 물이 멀어진다) · iaway (요오드가 토막에서 떨어진다) · nudge (이완이 마지막 원자를 조금 옮긴다) ·
        nothermo (진동수만 있고 열화학 절이 없다 — 진짜 I2 가 그랬다) · noend (정상 종료 줄 없음) · scf (SCF 미수렴) · noopt (이완 미수렴) · mpi (전송층 오류) · oldver (6.0.0) · nosolv (용매 절이 없다) ·
        noradius (%cpcm 의 반지름을 모른 척한다) · killself (중간에 SIGKILL) · hang (첫 이완 바퀴 뒤 오래 쉼)

⛔ 못 하는 것: 진짜 ORCA 의 문구 · 속도 · 메모리를 보증하지 않는다. 출력 꼴은 ORCA 6.1.1 실행 기록 (SDCP Stage A 요약) · 5.0.3 출력 · 공개 파서의
   문자열에서 옮겼다 — 진동수 · 열화학 · SMD 절은 이 프로젝트에 진짜 6.1.1 출력이 없어서 첫 프로브가 확인해야 한다.
"""
import math
import os
import re
import signal
import sys
import time

BASE = {"H": -0.5, "C": -38.0, "O": -75.0, "F": -99.7, "Zn": -1779.0, "I": -297.8, "S": -398.0}
EV = 27.211386245988
# 지어낸 반응 에너지 (eV) — 판정이 통과하는 자리. 계산값이 아니다.
RX = {"d1_gas": 1.10, "d1_smd": 0.05, "d1_cpcm": -0.05, "ss_gas": 0.14, "ss_smd": 0.02, "pr": -0.42, "ac": -0.52}


def plan(name):
    out = "ok"
    for part in filter(None, os.environ.get("FAKE_ORCA_PLAN", "").split(",")):
        k, _, v = part.partition("=")
        if k in (name, "*"):
            out = v
    return out


def shifts():
    d = dict(RX)
    for part in filter(None, os.environ.get("FAKE_ORCA_SHIFT", "").split(",")):
        k, _, v = part.partition("=")
        d[k] += float(v)
    return d


def energy(name, atoms):
    """지어낸 전자 에너지 (Eh): 원소 합 + 반응 에너지가 RX 가 되도록 옮긴 몫."""
    for part in filter(None, os.environ.get("FAKE_ORCA_E", "").split(",")):
        k, _, v = part.partition("=")
        if k == name:
            return float(v)
    e = sum(BASE[a] for a, _ in atoms)
    r = shifts()
    env = name.rsplit("_", 1)[1]
    env = {"smd18": "smd"}.get(env, env)
    if name.startswith("zn_w5_w1_"):
        e += r["ss_" + env] / EV
    elif name.startswith("zn_w5_pr_"):
        e += (r["pr"] + (0.03 if "mono2" in name else 0.0)) / EV
    elif name.startswith("zn_w5_ac_"):
        e += (r["ac"] + {"mono2": 0.02, "chel": 0.05, "mono_out": 0.07}.get(re.sub(r"^zn_w5_ac_|_r2_.*$", "", name), 0.0)) / EV
    elif name.startswith("zn_w5_"):
        e += r["d1_" + env] / EV
    return e


def coords(atoms):
    return "\n".join(f"  {e:<2s} {p[0]:12.6f} {p[1]:12.6f} {p[2]:12.6f}" for e, p in atoms)


def dist(a, b):
    return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))


def main():
    if len(sys.argv) < 2:                                   # 진짜 ORCA 도 인자 없이 부르면 판을 말하지 않는다 (실측 영수증 넷이 null)
        print("This program requires the name of a parameterfile as argument\nFor example ORCA TEST.INP")
        return 0
    path = sys.argv[1]
    name = re.sub(r"\.inp$", "", os.path.basename(path))
    text = open(path, encoding="ascii").read()
    if os.environ.get("FAKE_ORCA_LOG"):
        with open(os.environ["FAKE_ORCA_LOG"], "a") as f:
            f.write(f"{name} OMPI_MCA_btl={os.environ.get('OMPI_MCA_btl', '')} OMP={os.environ.get('OMP_NUM_THREADS', '')}\n")
    mode = plan(name)
    out = sys.stdout
    w = lambda s="": (out.write(s + "\n"), out.flush())
    np_ = re.search(r"%pal nprocs (\d+) end", text)
    if np_ and not sys.argv[0].startswith("/"):
        w("ERROR (ORCA_MAIN): For parallel runs\n                   ORCA has to be called with full pathname")
        return 126
    w("\n                                 *****************\n                                 * O   R   C   A *\n                                 *****************\n")
    w(f"                         Program Version {'6.0.0' if mode == 'oldver' else '6.1.1'}  -  RELEASE   -\n")
    w("   Christopher J. Cramer and Donald G. Truhlar   : smd solvation model")
    w("=" * 80 + "\n                                       INPUT FILE\n" + "=" * 80 + f"\nNAME = {name}.inp")
    L = text.rstrip("\n").split("\n")
    for i, ln in enumerate(L, 1):
        w(f"|{i:3d}> {ln}")
    w(f"|{len(L) + 1:3d}> \n|{len(L) + 2:3d}>                          ****END OF INPUT****\n" + "=" * 80)
    if mode == "syntax":
        w("\n                              INPUT ERROR\nUNRECOGNIZED OR DUPLICATED KEYWORD(S) IN SIMPLE INPUT LINE\n  " + L[1].split()[-1])
        w("ORCA finished by error termination in Startup")
        return 25
    bang = next(ln for ln in L if ln.startswith("!")).upper().split()
    q, atoms, on = 0, [], False
    for ln in L:
        if ln.startswith("* xyz"):
            q = int(ln.split()[2]); on = True
        elif ln.startswith("*"):
            on = False
        elif on:
            f = ln.split(); atoms.append((f[0], [float(x) for x in f[1:4]]))
    solv = any(b.startswith(("SMD(", "CPCM(")) for b in bang)
    smd = any(b.startswith("SMD(") for b in bang)
    user_r = re.search(r"^%cpcm radius\[30\] ([\d.]+) end$", text, re.M)
    e = energy(name, atoms)
    final = [(a, list(p)) for a, p in atoms]
    if mode == "ptransfer":                                 # 물 H 하나를 다른 물 O 옆으로
        Os = [i for i, (a, _) in enumerate(final) if a == "O"]
        h = next(i for i, (a, p) in enumerate(final) if a == "H" and dist(p, final[Os[0]][1]) < 1.25)
        final[h] = ("H", [final[Os[1]][1][0] + 0.55, final[Os[1]][1][1] + 0.55, final[Os[1]][1][2] + 0.55])
    if mode == "dropatom":
        final = final[:-1]
    if mode in ("cn5", "outlast"):                          # 첫 산소 (물만 있는 종) · 마지막 산소 (토막이 앞에 있는 종)
        zn = next(p for a, p in final if a == "Zn")
        o = [i for i, (a, _) in enumerate(final) if a == "O"][0 if mode == "cn5" else -1]
        v = [(final[o][1][k] - zn[k]) / dist(final[o][1], zn) for k in range(3)]
        grp = [i for i, (a, p) in enumerate(atoms) if i == o or (a == "H" and dist(p, atoms[o][1]) < 1.25)]
        for i in grp:
            final[i] = (final[i][0], [final[i][1][k] + 1.6 * v[k] for k in range(3)])
    if mode == "iaway":                                     # 요오드가 토막에서 떨어진다
        final = [(a, [p[0] + 30.0, p[1], p[2]]) if a == "I" else (a, p) for a, p in final]
    if mode == "nudge":
        final[-1] = (final[-1][0], [final[-1][1][0] + 0.02, *final[-1][1][1:]])
    opt = any("OPT" in b for b in bang)
    cyc = int(os.environ.get("FAKE_ORCA_CYCLES", "3")) if opt else 0

    def scf(en, last=False):
        if solv and mode != "nosolv":
            w("--------------------\nCPCM SOLVATION MODEL\n--------------------\nCPCM parameters:")
            w("  Epsilon                                         ...      78.3550\n  Surface type                                    ... GAUSSIAN VDW")
            if smd:
                w("SMD-CDS solvent descriptors:\n  Soln                                            ...    1.3328")
            w("Radii:")
            rad = {"O": 1.52, "H": 1.20, "C": 1.85, "F": 1.73, "Zn": 2.10, "S": 2.49, "I": (2.74 if "SMD18" in bang else 1.98)} if smd else \
                  {"O": 1.824, "H": 1.32, "C": 2.04, "F": 1.764, "Zn": 1.668, "S": 2.16, "I": 2.376}
            if user_r and mode != "noradius":
                rad["Zn"] = float(user_r[1])
            for el in sorted({a for a, _ in final}):
                w(f" Radius for {el:<2s} used is {rad[el] / 0.529177:9.4f} Bohr (= {rad[el]:8.4f} Ang.)")
        w("--------------\nSCF ITERATIONS\n--------------\nITER       Energy         Delta-E        Max-DP      RMS-DP      [F,P]     Damp")
        for k in range(1, 6):
            w(f"{k:3d} {en + 0.01 / 4 ** k:16.10f} {-0.01 / 4 ** k:16.12f} 0.0100  0.0001  0.001 0.0000")
        if mode == "scf":
            w("\n       *****************************************************\n       *                     ERROR                         *"
              "\n       *           SCF NOT CONVERGED AFTER 125 CYCLES      *\n       *****************************************************")
            w("ORCA finished by error termination in LEANSCF"); raise SystemExit(55)
        w("\n               *****************************************************\n               *                     SUCCESS                       *"
          "\n               *           SCF CONVERGED AFTER   5 CYCLES          *\n               *****************************************************")
        if smd and mode != "nosolv":
            w("SMD CDS free energy correction energy :                 1.23456     Kcal/mol")
        w("-------------------------   ----------------\n" + f"Dispersion correction       {-1e-5 * len(atoms) ** 2:16.9f}" + "\n-------------------------   ----------------")
        w("-------------------------   --------------------\n" + f"FINAL SINGLE POINT ENERGY {en:22.12f}" + "\n-------------------------   --------------------")

    for c in range(1, cyc + 1):
        w(f"\n         *************************************************************\n         *                GEOMETRY OPTIMIZATION CYCLE {c:3d}            *"
          "\n         *************************************************************")
        w("---------------------------------\nCARTESIAN COORDINATES (ANGSTROEM)\n---------------------------------\n" + coords(atoms) + "\n")
        scf(e + 0.004 / 3 ** c)
        if mode == "mpi":
            w("[node][[1,1],0][btl_tcp.c:559] recv(23) failed: Connection reset by peer (104)\nORCA finished by error termination in LEANSCF")
            return 1
        g = 0.02 / 5 ** c
        w("          ----------------------|Geometry convergence|-------------------------\n"
          "          Item                Value                   Tolerance       Converged\n"
          "          ---------------------------------------------------------------------\n"
          f"          RMS gradient        {g / 3:.10f}            0.0000300000      {'YES' if c == cyc else 'NO'}\n"
          f"          MAX gradient        {g:.10f}            0.0001000000      {'YES' if c == cyc else 'NO'}")
        if mode == "killself" and c == 2:
            os.kill(os.getpid(), signal.SIGKILL)
        time.sleep(float(os.environ.get("FAKE_ORCA_SLEEP", "0")))
        if mode == "hang":
            time.sleep(600)
    if opt and mode == "noopt":
        w("       The optimization did not converge but reached the maximum\n       number of optimization cycles.\nORCA finished by error termination in GSTEP")
        return 1
    if not opt and mode == "mpi":
        w("[node][[1,1],0][btl_tcp.c:559] recv(23) failed: Connection reset by peer (104)\nORCA finished by error termination in LEANSCF")
        return 1
    if opt:
        w("\n                    ***********************HURRAY********************\n                    ***        THE OPTIMIZATION HAS CONVERGED     ***\n"
          "                    *************************************************\n")
        w("               *******************************************************\n"
          "               *** FINAL ENERGY EVALUATION AT THE STATIONARY POINT ***\n"
          f"               ***               (AFTER {cyc:4d} CYCLES)               ***\n"
          "               *******************************************************")
    w("---------------------------------\nCARTESIAN COORDINATES (ANGSTROEM)\n---------------------------------\n" + coords(final) + "\n")
    scf(e)
    if opt:
        with open(f"{name}.xyz", "w") as f:
            f.write(f"{len(final)}\nCoordinates from ORCA-job {name} E {e:.12f}\n" + "\n".join(f"  {a:<2s} {p[0]:20.14f} {p[1]:20.14f} {p[2]:20.14f}" for a, p in final) + "\n")
    if "FREQ" in bang or "NUMFREQ" in bang:
        if mode == "nohess" and "FREQ" in bang and "NUMFREQ" not in bang:
            w("Error (ORCA_PROPERTIES): the requested analytic second derivatives are not available\nORCA finished by error termination in SCF Hessian")
            return 24
        if mode == "numhess" or "NUMFREQ" in bang:
            w("------------------------------------------------------------------------------\n                         ORCA NUMERICAL FREQUENCIES\n" + "-" * 78)
            for k in range(1, 7):
                w(f"\t<< Calculating gradient on displaced geometry {k:3d} (of {6 * len(final)}) >>")
                scf(e + 1e-4 * k)
        else:
            w("------------------------------------------------------------------------------\n                               ORCA SCF HESSIAN\n" + "-" * 78)
        n = len(final)
        zero = 5 if n == 2 else 6
        fr = [0.0] * zero + [round(60.0 + 3700.0 * k / max(1, 3 * n - zero), 2) for k in range(3 * n - zero)]
        if mode in ("imag", "smallimag"):
            fr[zero] = -45.31 if mode == "imag" else -11.20
        w("-----------------------\nVIBRATIONAL FREQUENCIES\n-----------------------\n\nScaling factor for frequencies =  1.000000000  (already applied!)\n")
        for k, v in enumerate(fr):
            w(f"{k:6d}: {v:11.2f} cm**-1" + (" ***imaginary mode***" if v < 0 else ""))
        w("\n\n------------\nNORMAL MODES\n------------\n\nThese modes are the Cartesian displacements weighted by the diagonal matrix\nM(i,i)=1/sqrt(m[i]) where m[i] is the mass of the displaced atom\n"
          "Thus, these vectors are normalized but *not* orthogonal\n")
        at = lambda i, k: 0.0 if k < zero else float(i == (3 * n - 3 + k - zero) % (3 * n))      # 가장 낮은 모드 = 마지막 원자의 x · 다음은 y …
        for c0 in range(0, 3 * n, 6):
            cols = range(c0, min(c0 + 6, 3 * n))
            w("          " + "".join(f"{k:11d}" for k in cols) + "    ")
            for i in range(3 * n):
                w(f"{i:7d}  " + "".join(f"{at(i, k):11.6f}" for k in cols))
        w("\n")
        if mode == "nothermo":
            w("                             ****ORCA TERMINATED NORMALLY****")
            return 0
        zpe = sum(v for v in fr if v > 0) * 0.5 / 219474.63
        rot1, vib, tr = 0.00559 + 0.0004 * n, 0.0006 * n, 0.0165 + 0.0001 * n
        sn = 2 if name.startswith("h2o_") else 1
        rot = rot1 - 0.000944 * math.log(sn)
        ts = rot + vib + tr
        h = e + zpe + 0.0038
        w("--------------------------\nTHERMOCHEMISTRY AT 298.15K\n--------------------------\n")
        w("Temperature         ...   298.15 K\nPressure            ...     1.00 atm\nTotal Mass          ...    18.02 AMU\nQuasi RRHO          ...     True\nCut-Off Frequency   ...     1.00 cm^-1\n")
        w(f"Electronic energy                ... {e:14.8f} Eh\nZero point energy                ... {zpe:13.8f} Eh   {zpe * 627.51:8.2f} kcal/mol")
        w(f"Total thermal energy                  {h - 0.000944:14.8f} Eh\n\n--------\nENTHALPY\n--------\n")
        w(f"Total Enthalpy                    ... {h:14.8f} Eh\n\nPoint Group:  {'C2v' if sn == 2 else 'C1'}, Symmetry Number:   {sn}\nRotational constants in cm-1:     1.0 1.0 1.0\n")
        w("-------\nENTROPY\n-------\n")
        w(f"Electronic entropy                ...      0.00000000 Eh      0.00 kcal/mol\nVibrational entropy               ... {vib:15.8f} Eh   {vib * 627.51:7.2f} kcal/mol\n"
          f"Rotational entropy                ... {rot:15.8f} Eh   {rot * 627.51:7.2f} kcal/mol\nTranslational entropy             ... {tr:15.8f} Eh   {tr * 627.51:7.2f} kcal/mol")
        w(f"Final entropy term                ... {ts:15.8f} Eh   {ts * 627.51:7.2f} kcal/mol\n")
        w("In case the symmetry of your molecule has not been determined correctly\nor in case you have a reason to use a different symmetry number we print\n"
          "out the resulting rotational entropy values for sn=1,12 :\n --------------------------------------------------------")
        for k in range(1, 13):
            v = rot1 - 0.000944 * math.log(k)
            w(f"|  sn={k:2d} | S(rot)= {v:16.8f} Eh   {v * 627.51:7.2f} kcal/mol|")
        w(" --------------------------------------------------------\n\n-------------------\nGIBBS FREE ENERGY\n-------------------\n")
        w(f"Final Gibbs free energy         ... {h - ts:14.8f} Eh\n")
    if mode == "noend":
        return 0
    w("                             ****ORCA TERMINATED NORMALLY****\nTOTAL RUN TIME: 0 days 0 hours 2 minutes 8 seconds 433 msec")
    return 0


if __name__ == "__main__":
    sys.exit(main())
