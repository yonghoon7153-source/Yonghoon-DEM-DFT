#!/usr/bin/env python3
"""F1: a fault that must hold the whole bed is lost when the run that carries it has a second defect (or is in the input twice).

Bed 100 MPa / seed 311, three main runs + comparison run, two holds = 8 cells.  W 0.28 and W 0.56 have no break in either hold.
Text: L485 (1) "어느 항이든 넘으면 fail - 그 침대의 S4 칸을 모두 HOLD (주 팔 세 런과 비교 팔 · 두 유지)" and the condition for a pair (no break, dump there, force source pass,
forces read) · reason table wcheck_tech_hold "그 침대의 W 세 런이 실행본 · MPI 분할 · dt · 결합 목록 가운데 하나라도 다르거나 비유한 힘이 있다".
"""
from atk import *

X, Y = KM["0.28"], KM["0.56"]


def show(name, change_x, expect="HOLD 8 · files 0"):
    runs = bed()
    r = change_x(runs[X])
    rows = [y for k, x in runs.items() for y in ((r if isinstance(r, list) else [r]) if k == X else [x])]
    got = look(rows)
    p = pack(rows)
    n = {v: sum(1 for x in got.values() if x[0] == v) for v in ("GO", "HOLD", "N/A")}
    files = len(p.files) - 1
    print(f"{name:88s} GO {n['GO']} HOLD {n['HOLD']} N/A {n['N/A']} · files {files:2d} · W0.28: {'+'.join(sorted(set().union(*(set(got[X, s][1]) for s in HOLDS))))}")
    return p


EXC = lambda s: (lambda r: fset(r, s, 36, 1, "1.9"))           # noqa: E731    F_s of bond 36: 1.9 against 0.90009, limit 0.005 x 0.90009 = 0.0045
NANF = lambda s: (lambda r: fset(r, s, 36, 1, "nan"))          # noqa: E731
CUT = lambda s: (lambda r: hold(r, s, forces={b: (v[:3] if b == 37 else v) for b, v in r.holds[s].forces.items()}))      # noqa: E731  one row of the dump is cut short (last number lost)
NOR = lambda r: r._replace(particles=rep(r.particles, 7, R_um=None))                                                    # noqa: E731
EXE = lambda r: r._replace(setup=(t.sha("another build"),) + r.setup[1:])                                               # noqa: E731
A, B = HOLDS

if __name__ == "__main__":
    print("one fault alone (all right):")
    show("excess of F_s at 2.5", EXC(A))
    show("excess of F_s at 3.0", EXC(B))
    show("non-finite force at 3.0", NANF(B))
    show("another executable", EXE)
    print("the same fault, and a second one in the same run:")
    show("excess at 2.5 · the run is in the input twice", lambda r: [EXC(A)(r)] * 2)
    show("non-finite force at 3.0 · the run is in the input twice", lambda r: [NANF(B)(r)] * 2)
    show("another executable · the run is in the input twice", lambda r: [EXE(r)] * 2)
    show("two results of the same run, old build (excess) and new build (clean), both handed in", lambda r: [EXC(A)(EXE(r)), r])
    show("excess at 3.0 · one row of the 2.5 dump cut short", lambda r: CUT(A)(EXC(B)(r)))
    show("non-finite force at 3.0 · one row of the 2.5 dump cut short", lambda r: CUT(A)(NANF(B)(r)))
    show("excess at 2.5 · another row of the same dump cut short", lambda r: CUT(A)(EXC(A)(r)))
    show("excess at 2.5 · radius of particle 8 missing", lambda r: NOR(EXC(A)(r)))
    show("non-finite force at 2.5 · radius of particle 8 missing", lambda r: NOR(NANF(A)(r)))
    show("excess at 2.5 · S3 step missing (None)", lambda r: EXC(A)(r)._replace(S3_step=None))
    print("same second defect, order of the holds exchanged (shows that the order in the code decides):")
    show("excess at 2.5 · one row of the 3.0 dump cut short", lambda r: CUT(B)(EXC(A)(r)))
