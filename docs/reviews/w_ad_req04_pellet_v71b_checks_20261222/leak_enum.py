"""What do the outgoing bytes say about a held-back cell?  One bed, one run held for one own reason, every break history of three bonds
(never / before the end of 2.5 / before the end of 3.0 = 27).  Histories with the same outgoing files are one group; the group is compared with what
the run's own outgoing files say (the bonds gone at the end of each hold that left).

    leak_enum.py MODDIR WHO BED [names…]      WHO = 0.11 · 0.28 · 0.56 · comp    BED = usual (W 0.11 has lost bonds) · whole (it has not)
"""
import hashlib, itertools, sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import req04_weak_boundary as wb, test_req04_weak_boundary as t
BED = t.BED
WHO, KIND = sys.argv[2:4]
RUN = ("comp_fixed025",) + BED + ("0.11",) if WHO == "comp" else ("main",) + BED + (WHO,)
two, three = wb.HOLDS
base = {k: r for k, r in t.campaign().items() if k[1:3] == BED}
full = {s: base[("main",) + BED + ("0.56",)].holds[s].forces for s in wb.HOLDS}
if KIND == "whole":
    k = ("main",) + BED + ("0.11",)
    base[k] = base[k]._replace(breaks=(), holds={s: h._replace(forces=full[s]) for s, h in base[k].holds.items()})
H = t.with_hold
def history(r, when):
    """when = {bond: step}; the dumps list the living bonds with their values."""
    r = r._replace(breaks=tuple(sorted(when.items())))
    for s in wb.HOLDS:
        r = H(r, s, forces={b: v for b, v in full[s].items() if when.get(b, 10 ** 9) > t.END[s]})
    return r
none = lambda r, s: H(r, s, forces={b: (None,) + v[1:] for b, v in r.holds[s].forces.items()})
one = lambda r, s: H(r, s, forces={b: ((None,) + v[1:] if b == 38 else v) for b, v in r.holds[s].forces.items()})
every_row = lambda r, s: H(r, s, forces={b.bond_id: ((None,) + tuple(r.holds[s].forces[b.bond_id][1:]) if b.bond_id in r.holds[s].forces else (None,) * 4) for b in r.bonds})
stranger = lambda r, s: H(r, s, forces={**r.holds[s].forces, 77: ("1.0",) * 4})
less = lambda r, s: H(r, s, forces={b: v for b, v in r.holds[s].forces.items() if b != 38})
undead = lambda r, s: H(r, s, forces={**full[s]})
CASES = {"clean": lambda r: r}
for s, tag in ((two, "2.5"), (three, "3.0")):
    CASES.update({f"normals unread {tag}": lambda r, s=s: none(r, s), f"one normal unread {tag}": lambda r, s=s: one(r, s), f"dump lists all bonds, normals unread {tag}": lambda r, s=s: every_row(r, s),
                  f"no dump {tag}": lambda r, s=s: H(r, s, dump_sha256=None), f"dump of another step {tag}": lambda r, s=s: H(r, s, dump_step=1), f"stranger {tag}": lambda r, s=s: stranger(r, s),
                  f"a living bond not in the dump {tag}": lambda r, s=s: less(r, s), f"dump lists all bonds with values {tag}": lambda r, s=s: undead(r, s),
                  f"unsettled {tag}": lambda r, s=s: H(r, s, records=r.holds[s].records[:-1]), f"text for a number {tag}": lambda r, s=s: H(r, s, forces={b: (("-",) + v[1:] if b == 38 else v) for b, v in r.holds[s].forces.items()}),
                  f"cut row {tag}": lambda r, s=s: H(r, s, forces={b: (v[:3] if b == 38 else v) for b, v in r.holds[s].forces.items()})})
CASES.update({"coefficient": lambda r: r._replace(bonds=r.bonds[:-1] + (r.bonds[-1]._replace(F_rc_nN="1.0"),)), "history word": lambda r: r._replace(pressure_history="?"),
              "no S3 dump": lambda r: r._replace(S3_dump_sha256=None), "force test": lambda r: r._replace(force_source="bond_local_force"), "bad event": lambda r: r._replace(breaks=r.breaks + ((77, 9000),)),
              "all normals zero": lambda r: H(H(r, two, forces={b: ("0.0",) + v[1:] for b, v in r.holds[two].forces.items()}), three, forces={b: ("0.0",) + v[1:] for b, v in r.holds[three].forces.items()})})
BED_CASES = {"inner normals zero in the whole bed": lambda runs: {k: (r if k[0] != "main" else H(H(r, two, forces={b: ("0.0",) + v[1:] for b, v in r.holds[two].forces.items()}), three, forces={b: ("0.0",) + v[1:] for b, v in r.holds[three].forces.items()})) for k, r in runs.items()}}
pick = sys.argv[4:] or list(CASES) + list(BED_CASES)
total = [0, 0]
bonds = (34, 36, 38)
for name in pick:
    groups = {}
    for steps in itertools.product((None, 9000, 20000), repeat=3):
        when = {b: s for b, s in zip(bonds, steps) if s}
        runs = dict(base); runs[RUN] = CASES.get(name, lambda r: r)(history(base[RUN], when))
        runs = BED_CASES.get(name, lambda x: x)(runs)
        pack = wb.package(t.PLAN, list(runs.values()), t.TESTS)
        h = hashlib.sha256(b"".join(k.encode() + b"\0" + pack.files[k] for k in sorted(pack.files))).hexdigest()[:8]
        lines = [x for x in t.read_csv(pack.files["verdicts.csv"])[1] if (x["arm"], x["P_fab_MPa"], x["seed"]) == RUN[:3]]
        mine = tuple((x["verdict"], x["reasons"]) for x in lines if x["W_Jm2"] == RUN[3])
        gone = tuple(frozenset(b for b, s in when.items() if s <= t.END[h_]) for h_ in wb.HOLDS)
        groups.setdefault(h, []).append((mine, gone, len(pack.files) - 1))
    rows = []
    for h, g in groups.items():
        mine = {m for m, _g, _n in g}
        seen = {tuple(tuple(sorted(x)) if m[k][0] == "GO" else "?" for k, x in enumerate(gg)) for m, gg, _n in g}              # what the run's own files say
        rows.append((sorted(mine), seen, len(g), sorted({n for *_x, n in g})))
    own = {}
    for (mine, seen, n, files) in rows:
        own.setdefault(str(sorted(map(str, seen))), []).append((mine, n, files))
    finer = {k: v for k, v in own.items() if len(v) > 1}
    total = [total[0] + 1, total[1] + bool(finer)]
    print(f"## {name}: 27 histories -> {len(groups)} groups of outgoing bytes; by the run's own files alone {len(own)}")
    for k, v in list(finer.items())[:4]:
        print("   finer than its own files say:", k, "->", [(str(m), n, f) for m, n, f in v])
    if not finer:
        print("   its verdicts:", sorted({str(m) for m, *_ in [x for v in own.values() for x in v]})[:3], "| files", sorted({f for v in own.values() for _m, _n, ff in v for f in ff}))
print(f"== {WHO} · {KIND} bed: {total[0]} cases x 27 histories · cases where the outgoing bytes say more than the run's own files and reasons: {total[1]}")
