#!/usr/bin/env python3
"""Every pair of defects in one bed (after the fix).  A cell that defect A alone or defect B alone holds back must not leave when both are there.

Pairs: same run - every ordered pair (B is applied to the run that already has A) · other run - every A that reaches beyond its own run (or whose own cells hang on a pair) with every B.
A released cell is sorted by the attacker's own reader of the text (`oracle.Run`, no function of the module):
  gone      the two changes together leave the input of A alone, of B alone, or the clean one (B rewrote what A had changed, or undid it)
  text      the hold rested on forces that were compared or should have been (an excess · a dump nobody could compare · events against the dump), and the text takes that run,
            or its partner, out of the pairs of that hold: run absent · no dump of the end of the hold · a valid break · the source test · no bond
  scale     an excess, and an inner bond of that component is not read: the scale D_c is not known, the component is N/A (G-S4-4, C-P101)
  same      A and B made the same change in the two runs of the pair: there is no difference between them
  OPEN      not placed by these rules: `judge71.py released` decides (it looks at all of them).  When the text says GO as well, the two changes together leave nothing to see:
            a row taken out and an empty one put in, S3 step 5101 and a first record at 5200, one of two equal fingerprints lost

    pairs71.py part n_parts seconds        → out/pairs_<part>.json
"""
import copy, itertools, json, sys, time
from collections import Counter
from atk import *
import oracle
from q1_defects import catalogue
from q1c_pairs import extra
real = __import__("q1c_pairs")._real
wb.check_run = real
OTHER_BED = t.campaign()["main", "100", "313", "0.28"]
FULL = {s: bed()[KM["0.56"]].holds[s].forces for s in HOLDS}


def more():
    D = {"S3step_inf": lambda r: r._replace(S3_step=float("inf")), "S3step_float": lambda r: r._replace(S3_step=5000.0), "S3step_zero": lambda r: r._replace(S3_step=0)}
    for s, tag, other in ((HOLDS[0], "25", HOLDS[1]), (HOLDS[1], "30", HOLDS[0])):
        D[f"dsha{tag}_of_other_hold"] = lambda r, s=s, o=other: hold(r, s, dump_sha256=r.holds[o].dump_sha256)
        D[f"dsha{tag}_of_S3"] = lambda r, s=s: hold(r, s, dump_sha256=r.S3_dump_sha256)
        D[f"dsha{tag}_of_W0.28"] = lambda r, s=s: hold(r, s, dump_sha256=bed()[KM["0.28"]].holds[s].dump_sha256)
        D[f"f{tag}_dash"] = lambda r, s=s: fset(r, s, EDGE, 0, "-")
        D[f"f{tag}_1e400"] = lambda r, s=s: fset(r, s, EDGE, 2, "1e400")
        D[f"f{tag}_row_none"] = lambda r, s=s: hold(r, s, forces={**r.holds[s].forces, EDGE: None})
        D[f"f{tag}_row_text"] = lambda r, s=s: hold(r, s, forces={**r.holds[s].forces, EDGE: "abcd"})
        D[f"f{tag}_all_S3_rows"] = lambda r, s=s: hold(r, s, forces={**{b.bond_id: (None,) * 4 for b in r.bonds}, **r.holds[s].forces})
        D[f"f{tag}_undead"] = lambda r, s=s: hold(r, s, forces=dict(FULL[s]))
        D[f"f{tag}_stranger_empty"] = lambda r, s=s: hold(r, s, forces={**r.holds[s].forces, 99: (None,) * 4})
        D[f"f{tag}_zero_normals"] = lambda r, s=s: all_forces(r, s, lambda b, v: ("0.0",) + v[1:])
    D["break_consistent_37@9000"] = lambda r: r._replace(breaks=tuple(b for b in r.breaks if b[0] != 37) + ((37, 9000),), holds={s: h._replace(forces={b: v for b, v in h.forces.items() if b != 37}) for s, h in r.holds.items()})
    D["break_consistent_37@20000"] = lambda r: hold(r._replace(breaks=tuple(b for b in r.breaks if b[0] != 37) + ((37, 20000),)), HOLDS[1], forces={b: v for b, v in r.holds[HOLDS[1]].forces.items() if b != 37})
    D["breaks_not_a_pair"] = lambda r: r._replace(breaks=r.breaks + (37,))
    D["bond_twice"] = lambda r: r._replace(bonds=r.bonds + (r.bonds[6]._replace(bond_id=40),), holds={s: h._replace(forces={**h.forces, 40: h.forces[37]}) for s, h in r.holds.items()})
    D["bond_id_1e18"] = lambda r: r._replace(bonds=rep(r.bonds, 7, bond_id=10 ** 18))
    D["face_id_1e18"] = lambda r: r._replace(faces=rep(r.faces, 0, face_id=10 ** 18))
    D["part_pid_1e18"] = lambda r: r._replace(particles=rep(r.particles, 7, pid=10 ** 18))
    D["face_A_1e-300"] = lambda r: r._replace(faces=rep(r.faces, 0, A_GB_um2="1e-300"))
    D["part_plate"] = lambda r: r._replace(particles=rep(r.particles, 3, boundary=True))
    D["part_R_digit"] = lambda r: r._replace(particles=rep(r.particles, 3, R_um=repr(float(r.particles[3].R_um) * (1 + 1e-15))))
    D["faces_of_seed_313"] = lambda r: r._replace(faces=OTHER_BED.faces, face_list=OTHER_BED.face_list)
    D["flist_of_seed_313"] = lambda r: r._replace(face_list=OTHER_BED.face_list)
    D["bond_req_digit"] = lambda r: r._replace(bonds=rep(r.bonds, 6, a_req_um=repr(float(r.bonds[6].a_req_um) * (1 + 1e-15))))
    return D


from q1_defects import EDGE
_memo = {}


def checked(ri):
    if id(ri) not in _memo:
        _memo[id(ri)] = (ri, real(ri, TESTS, PLAN.n_particles))
    c = copy.copy(_memo[id(ri)][1])
    c.why = {s: {r: dict(b) for r, b in v.items()} for s, v in c.why.items()}
    c.qual = {s: dict(q) for s, q in c.qual.items()}
    c.bed = dict(c.bed)
    return c


def cells(runs):
    """{key: list of runs} → {(key, hold): reasons}, () = GO, None = not in the input.  The inside of `decide` for one bed (compared with `decide` itself on a sample)."""
    got = {k: [checked(r) for r in v] for k, v in runs.items()}
    wb._same_dumps(got)
    wb._check_bed([c for k, cs in got.items() if k[0] == "main" for c in cs], [c for k, cs in got.items() if k[0] != "main" for c in cs])
    out = {}
    for k, cs in got.items():
        for s in HOLDS:
            if len(cs) == 1:
                out[k, s] = tuple(sorted((r, tuple(sorted(d))) for r, d in cs[0].why[s].items()))
            elif cs:
                box = {n: d for c in cs for n, d in c.why[s].items() if n in ("wcheck_fail", "wcheck_tech_hold")}
                out[k, s] = tuple(sorted([("duplicate_run", ("",))] + [(n, tuple(sorted(d))) for n, d in box.items()]))
            else:
                out[k, s] = None
    return out


def by_decide(runs):
    rows = [r for v in runs.values() for r in v]
    here = {k for k, v in runs.items() if v}
    return {(c.key, c.state): (tuple(sorted((r, tuple(sorted(d))) for r, d in c.why.items())) if c.key in here else None) for c in wb.decide(PLAN, rows, TESTS) if c.key[1:3] == BED}


def aslist(x):
    return [] if x is None else x if isinstance(x, list) else [x]


def out_of_pairs(rs, s):
    """Does the text take this run out of the pairs of hold s?  Read by the attacker's oracle; the reason in words, or ''."""
    if not rs:
        return "absent"
    words = set()
    for r in rs:
        o = oracle.Run(r, TESTS, PLAN.n_particles, True)
        words.add("no dump" if "no_hold_end_dump" in o.why[s] else "source test" if o.src != "pass" else "no bond" if not r.bonds else "break" if o.dead[s] else "")
    return "" if "" in words else "+".join(sorted(words))


def unread_inner(rs, s, k):
    """An inner bond (31 … 35) of this run has no number for component k in the dump of hold s."""
    return any(oracle.ok(v[k]) is None for r in rs for b, v in r.holds[s].forces.items() if b in (31, 32, 33, 34, 35))


def explain(x, y, cells_, base, single, alone, runs):
    """Why the cells that x alone holds are free although x is still there: a set of words, with OPEN if the text does not say so."""
    words = set()
    for cell in cells_:
        for reason, details in alone[x][cell]:
            if reason == "wcheck_fail":
                for d in details:
                    s, comp, pair = d.split("/")
                    keys = [KM[w[1:]] for w in pair.split("-")]
                    out = [w for w in (out_of_pairs(runs[k], s) for k in keys) if w]
                    if out:
                        words.add("text: " + out[0])
                    elif any(unread_inner(runs[k], s, wb.COMPONENTS.index(comp)) for k in keys):
                        words.add("scale")
                    elif x[0] == y[0] and x[1] != y[1]:
                        words.add("same")
                    else:
                        words.add("OPEN")
            elif reason == "wcheck_tech_hold" and set(details) <= {"forces_not_compared", "events_against_dump"} and len(single[x]) == 1:
                c = checked(single[x][0])                      # the holds whose dump could not be compared, or spoke against the events
                holds = set(c.unseen) | {s for s in HOLDS if "bond_missing_in_dump" in c.why[s] or "broken_bond_in_dump" in c.why[s].get("survivor_mismatch", {})}
                for s in holds:
                    words.add("text: " + (out_of_pairs(runs[x[1]], s) or "OPEN"))
            elif reason == "input_defect" and details == ("forces_not_a_table",) and len(single[x]) == 1:
                for s in [s for s in HOLDS if single[x][0].holds[s].forces is None]:                          # no table and no dump: a hold that was not run
                    words.add("text: " + (out_of_pairs(runs[x[1]], s) or "OPEN"))
            else:
                words.add("OPEN")
    return words


if __name__ == "__main__":
    part, n_parts, seconds = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    D = {**catalogue(), **extra(), **more()}
    base = {k: [r] for k, r in bed().items()}
    single, alone = {}, {}
    for name, d in D.items():
        for key in BEDKEYS:
            single[name, key] = aslist(d(base[key][0]))
            alone[name, key] = cells({**base, key: single[name, key]})
    held = {p: {k for k, v in a.items() if v is None or v} for p, a in alone.items()}
    wide = [p for p in single if any(k != p[1] for k, _s in held[p]) or any(r == "wcheck_normal_na" for v in alone[p].values() for r, _d in v or ())]
    if part == 0:
        print("defects", len(D), "· placements", len(single), "· that hold nothing", len([p for p in held if not held[p]]), "· that reach beyond their own run", len(wide))
    todo = [(p, q) for p in single for q in single if p[1] == q[1] and p != q] + [(p, q) for p in wide for q in single if p[1] != q[1]]
    mine = todo[part::n_parts]
    t0, n, kinds, rows, sample, skipped = time.time(), 0, Counter(), [], 0, 0
    for p, q in mine:
        if time.time() - t0 > seconds:
            break
        n += 1
        if p[1] == q[1]:
            if len(single[p]) != 1:                            # absent or twice: B is applied to each input that is there
                both = [x for r in single[p] for x in aslist(D[q[0]](r))]
            else:
                try:
                    both = aslist(D[q[0]](single[p][0]))
                except Exception:                              # noqa: BLE001   (B needs what A took away: there is no such input)
                    skipped += 1
                    continue
            runs = {**base, p[1]: both}
        else:
            runs = {**base, p[1]: single[p], q[1]: single[q]}
        got = cells(runs)
        if n % 97 == 0:
            sample += 1
            assert got == by_decide(runs), (p, q)
        free = [k for k in held[p] | held[q] if got[k] == ()]
        if free:
            now = str(runs[p[1]]) if p[1] == q[1] else ""
            if now and now in (str(single[p]), str(single[q]), str(base[p[1]])):
                why, words = "gone", set()
            else:
                words = set()
                for x, y in ((p, q), (q, p)):
                    words |= explain(x, y, [k for k in free if k in held[x]], base, single, alone, runs)
                why = "OPEN" if any("OPEN" in w for w in words) else "+".join(sorted({w.split(":")[0] for w in words}))
            kinds[why] += 1
            rows.append((why, p[0], q[0], "same run" if p[1] == q[1] else "other run", short((p[1], HOLDS[0])).split("@")[0], short((q[1], HOLDS[0])).split("@")[0], len(free), " | ".join(sorted(words))))
        if len(_memo) > 6000:
            keep = {id(x) for v in single.values() for x in v}
            for i in [i for i in _memo if i not in keep]:
                del _memo[i]
    json.dump(dict(done=n, of=len(mine), all=len(todo), skipped=skipped, sample=sample, kinds=kinds, rows=rows), open(f"out/pairs_{part}.json", "w"), ensure_ascii=False)
    print(f"part {part}/{n_parts}: {n} of {len(mine)} · not possible {skipped} · released {dict(kinds)} · compared with decide {sample} · {time.time() - t0:.0f} s")
