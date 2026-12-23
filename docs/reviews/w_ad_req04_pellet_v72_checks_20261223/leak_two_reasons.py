"""What do the outside reasons of a held cell say about its breaks, taken two at a time?  (R471C-P104; the check of PA71-05 / PA71-13 with two faults of one run instead of one)

    python3 leak_two_reasons.py SCRIPTS_DIR WHO BED [seconds] [merged | third]
                                                                   SCRIPTS_DIR = scripts/ of a tree with the module and its tests
                                                                   merged = what if wcheck_fail and wcheck_tech_hold were one word outside as well (not in the module; W 0.11 then gets a fault
                                                                            too, because a fault of any main run gives that word)
                                                                   third = every fault of the run with every fault of W 0.11 (the main run that is not the partner) · part A only
                                                                   WHO = 0.11 · 0.28 · 0.56 · comp      BED = usual (W 0.11 has lost a bond) · whole (it has not)

A small bed with three bonds (31 and 34 inside, 36 at a plate, each on a face of its own), so that the copy of a cell shows every living bond and the 27 break histories (each bond:
never · before the end of 2.5 · before the end of 3.0) run from 'all alive' to 'all gone'.  One run (WHO) gets every single fault and every pair of faults of the list below, in every history.

 A  bytes      For one fixed pair of faults: two histories whose own copies and own outside reasons are the same must look the same in everything else that leaves (copies, tables, words of the other runs).
 B  reasons    For what is seen of the run itself (its copy of the hold that left, the outside reasons of its two cells): which histories can it be?
               'together' = histories that can give exactly these reasons · 'each alone' = histories that can give a cell with that one reason and no other, for every reason seen, intersected
               (a reason that never stands alone: histories that can give it at all).  A list that is shorter together is printed.
               Three and more reasons: a history can give them if it has faults, each within the set, that add up to it and of which every two were seen to go together
               (the enumerated pair gives the reasons of both; the same bond cannot be unread and without a row).
 The case of the review has to be found in v7.1 (fewest alive 1 → 2 for `exclusion_source;bond_missing_in_dump`): that is the check of this tool.
"""
import copy
import itertools
import sys
import time
from collections import defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import req04_weak_boundary as wb  # noqa: E402
import test_req04_weak_boundary as t  # noqa: E402

WHO, KIND = sys.argv[2:4]
MERGED, THIRD = ("merged" in sys.argv[4:]), ("third" in sys.argv[4:])
LIMIT = float(next((x for x in sys.argv[4:] if x not in ("merged", "third")), 1e9))
BED, IDS = t.BED, (31, 34, 36)
MAIN = {W: ("main",) + BED + (W,) for W in ("0.11", "0.28", "0.56")}
COMP = ("comp_fixed025",) + BED + ("0.11",)
KEY = COMP if WHO == "comp" else MAIN[WHO]
PARTNER = MAIN["0.28"] if WHO == "0.56" else MAIN["0.56"]
two, three = wb.HOLDS
END, H, sha = t.END, t.with_hold, t.sha
FULL = {s: {b: v for b, v in t.campaign()[MAIN["0.56"]].holds[s].forces.items() if b in IDS} for s in wb.HOLDS}


def small(r):
    """The run with the three bonds only: radii and forces of the rule, nothing broken."""
    bonds = [b for b in r.bonds if b.bond_id in IDS]
    used = t.Text.bins([b.a_req_um for b in bonds])
    return r._replace(bonds=tuple(b._replace(a_used_um=u, F_rc_nN=t.Text.F_rc(u, r.W_Jm2)) for b, u in zip(bonds, used)), breaks=(),
                      holds={s: h._replace(forces=dict(FULL[s])) for s, h in r.holds.items()})


def history(r, when):
    r = r._replace(breaks=tuple(sorted(when.items())))
    for s in wb.HOLDS:
        r = H(r, s, forces={b: v for b, v in FULL[s].items() if when.get(b, 10 ** 9) > END[s]})
    return r


BASE = {k: small(r) for k, r in t.campaign().items() if k[1:3] == BED}
if KIND == "usual" and WHO != "0.11":
    BASE[MAIN["0.11"]] = history(BASE[MAIN["0.11"]], {34: 9000})
gone = lambda r, s: {b for b, x in r.breaks if b in IDS and isinstance(x, int) and x <= END[s]}      # noqa: E731


# ── faults of the run: {name: run → run}; None = the fault does not apply to what is there ──
def table(s, f):
    def go(r):
        rows = r.holds[s].forces if s in r.holds else None
        if not isinstance(rows, dict):
            return None
        new = f(dict(rows), r)
        return None if new is None else H(r, s, forces=new)
    return go


def cell(s, b, k, x):
    return table(s, lambda f, r: {**f, b: f[b][:k] + (x,) + f[b][k + 1:]} if len(f.get(b, ())) == 4 else None)


def every(s, k, x):
    return table(s, lambda f, r: {b: v[:k] + (x,) + v[k + 1:] if b in IDS and len(v) == 4 else v for b, v in f.items()} if f else None)


def dead_rows(s, ids):
    return table(s, lambda f, r: {**f, **{b: FULL[s][b] for b in ids if b in gone(r, s)}} if set(ids) & gone(r, s) else None)


def records(s, f):
    return lambda r: H(r, s, records=f(r.holds[s].records)) if r.holds[s].records else None


F = {}
for s, tag in ((two, "2.5"), (three, "3.0")):
    for b in IDS:
        F[f"{tag} normal of {b} not read"] = cell(s, b, 0, None)
        F[f"{tag} no row of {b}"] = table(s, lambda f, r, b=b: {q: v for q, v in f.items() if q != b} if b in f else None)
        F[f"{tag} {b} broke, its forces are still there"] = dead_rows(s, (b,))
    F[f"{tag} no normal read"] = every(s, 0, None)
    F[f"{tag} shear of 31 not read"] = cell(s, 31, 1, None)
    F[f"{tag} no shear read"] = every(s, 1, None)
    F[f"{tag} empty table"] = table(s, lambda f, r: {} if f else None)
    F[f"{tag} a bond nobody made"] = table(s, lambda f, r: {**f, 77: ("1.0",) * 4})
    F[f"{tag} all that broke are still there"] = dead_rows(s, IDS)
    F[f"{tag} text for the normal of 31"] = cell(s, 31, 0, "-")
    F[f"{tag} text for every normal"] = every(s, 0, "-")
    F[f"{tag} nan in 31"] = cell(s, 31, 0, "nan")
    F[f"{tag} short row of 31"] = table(s, lambda f, r: {**f, 31: f[31][:3]} if len(f.get(31, ())) == 4 else None)
    F[f"{tag} no table"] = lambda r, s=s: H(r, s, forces=None)
    F[f"{tag} no dump"] = lambda r, s=s: H(r, s, dump_sha256=None)
    F[f"{tag} dump of another step"] = lambda r, s=s: H(r, s, dump_step=1)
    F[f"{tag} dump step as a float"] = lambda r, s=s: H(r, s, dump_step=float(r.holds[s].dump_step) + 0.5)
    F[f"{tag} a record step that is no step"] = records(s, lambda x: ((None,) + x[0][1:],) + x[1:])
    F[f"{tag} unsettled"] = records(s, lambda x: x[:-1])
    F[f"{tag} unknown word for the repulsion"] = lambda r, s=s: H(r, s, rho_class="?")
F.update({"F_rc of one bond": lambda r: r._replace(bonds=r.bonds[:-1] + (r.bonds[-1]._replace(F_rc_nN="1.0"),)), "unknown word for the history": lambda r: r._replace(pressure_history="?"),
          "no S3 dump": lambda r: r._replace(S3_dump_sha256=None), "the source fails its test": lambda r: r._replace(force_source="bond_local_force"),
          "the source fails and gives no force": lambda r: H(H(r._replace(force_source="bond_local_force"), two, forces=None), three, forces=None),
          "an event of a bond nobody made": lambda r: r._replace(breaks=r.breaks + ((77, 9000),)), "an event before S3": lambda r: r._replace(breaks=r.breaks + ((31, 4000),)),
          "31 broke twice at one step": lambda r: r._replace(breaks=r.breaks + tuple(e for e in r.breaks if e[0] == 31)) if 31 in dict(r.breaks) else None,
          "31 broke at two steps": lambda r: r._replace(breaks=r.breaks + tuple((b, x + 1) for b, x in r.breaks if b == 31)) if 31 in dict(r.breaks) else None,
          "S3 step missing": lambda r: r._replace(S3_step=None), "a used radius that is not the rule": lambda r: r._replace(bonds=r.bonds[:-1] + (r.bonds[-1]._replace(a_used_um="0.2"),)),
          "no record of the face list": lambda r: r._replace(face_list=None), "2.5 read again as 3.0": lambda r: H(r, three, dump_sha256=r.holds[two].dump_sha256),
          "no 3.0 hold": lambda r: r._replace(holds={two: r.holds[two]})})
# faults of the other runs of the bed: {name: runs → runs}
zero = lambda s: lambda runs: {k: table(s, lambda f, r: {b: ("0.0",) + v[1:] if b in (31, 34) and len(v) == 4 else v for b, v in f.items()})(r) or r if k[0] == "main" else r for k, r in runs.items()}      # noqa: E731
G = {**{f"{tag} all inner normals of the bed are 0": zero(s) for s, tag in ((two, "2.5"), (three, "3.0"))},
     **{f"{tag} excess in the partner": lambda runs, s=s: {**runs, PARTNER: cell(s, 36, 1, "9.9")(runs[PARTNER])} if PARTNER in runs else None for s, tag in ((two, "2.5"), (three, "3.0"))},
     "the partner is not there": lambda runs: {k: r for k, r in runs.items() if k != PARTNER}, "nan in the partner": lambda runs: {**runs, PARTNER: cell(two, 34, 0, "nan")(runs[PARTNER])} if PARTNER in runs else None}

if MERGED:
    G["3.0 nan in W 0.11"] = lambda runs: {**runs, MAIN["0.11"]: cell(three, 31, 0, "nan")(runs[MAIN["0.11"]])}

if THIRD:
    def of(f):
        def go(runs):
            r = f(runs[MAIN["0.11"]])
            return None if r is None else {**runs, MAIN["0.11"]: r}
        return go
    G = {"W 0.11 is not there": lambda runs: {k: r for k, r in runs.items() if k != MAIN["0.11"]}, "the source of W 0.11 fails": of(lambda r: r._replace(force_source="bond_local_force"))}
    for s, tag in ((two, "2.5"), (three, "3.0")):
        G.update({f"{tag} W 0.11: nan": of(cell(s, 31, 0, "nan")), f"{tag} W 0.11: excess": of(cell(s, 36, 1, "9.9")), f"{tag} W 0.11: no dump": of(lambda r, s=s: H(r, s, dump_sha256=None)),
                  f"{tag} W 0.11: unsettled": of(records(s, lambda x: x[:-1])), f"{tag} W 0.11: no normal": of(every(s, 0, None)), f"{tag} W 0.11: normal of 31 not read": of(cell(s, 31, 0, None))})

# ── one world ──
_real, _memo = wb.check_run, {}


def checked(ri, tests, n):
    """`check_run`, once per input: the bed check only adds to `why`, `qual` and `bed`, so these are copied."""
    if id(ri) not in _memo:
        _memo[id(ri)] = (ri, _real(ri, tests, n))
    c = copy.copy(_memo[id(ri)][1])
    c.why = {s: {r: dict(b) for r, b in v.items()} for s, v in c.why.items()}
    c.qual, c.bed = {s: dict(q) for s, q in c.qual.items()}, dict(c.bed)
    return c


wb.check_run = checked
one_word = {**getattr(wb, "ONE_WORD", {}), **({"wcheck_fail": "wcheck_hold", "wcheck_tech_hold": "wcheck_hold"} if MERGED else {})}
wb._RANK.setdefault("wcheck_hold", len(wb._RANK))
outside = lambda why: tuple(dict.fromkeys(one_word.get(x, x) for x in sorted(why, key=wb._RANK.get)))                  # noqa: E731


def look(runs):
    """(what leaves about the run itself, everything else that leaves)."""
    own, other = [], []
    for c in wb.decide(t.PLAN, list(runs.values()), t.TESTS):
        if c.key[1:3] != BED:
            continue
        what = (c.verdict, outside(c.why))
        if c.verdict == "GO":                                  # the three files are a function of: the living bonds, the columns of the check, how many beds are GO
            living = tuple(b.bond_id for b in c.checked.run.bonds if wb.alive(b, c.state))
            what += (living, tuple(sorted(c.checked.qual[c.state].items())), c.n_bed_GO, len(c.checked.dead(c.state)))
        (own if c.key == KEY else other).append(what)
    return tuple(own), tuple(other)


def world(when, names):
    r = history(BASE[KEY], when)
    for n in names:
        if n in F:
            r = F[n](r)
            if r is None:
                return None
    runs = {**BASE, KEY: r}
    for n in names:
        if n in G and runs is not None:
            runs = G[n](runs)
    return runs


HIST = [{b: x for b, x in zip(IDS, steps) if x} for steps in itertools.product((None, 9000, 20000), repeat=3)]
state = lambda when: tuple(frozenset(b for b, x in when.items() if x <= END[s]) for s in wb.HOLDS)       # noqa: E731
names = list(F) + list(G)
todo = [(f, g) for f in F for g in G] if THIRD else [()] + [(n,) for n in names] + list(itertools.combinations(names, 2))
start, n_worlds, skipped, finer = time.time(), 0, 0, []
outcome, seen_obs = defaultdict(dict), defaultdict(set)        # history → {faults: outside reasons of the two cells} · observation → histories (from everything that was run)
for picked in todo:
    if time.time() - start > LIMIT:
        print("stopped after", LIMIT, "s at", picked)
        break
    groups = defaultdict(lambda: defaultdict(list))
    for when in HIST:
        runs = world(when, picked)
        if runs is None:
            skipped += 1
            continue
        own, other = look(runs)
        n_worlds += 1
        groups[own][other].append(state(when))
        copies = tuple(x[2] if x[0] == "GO" else None for x in own)
        reasons = tuple(x[1] for x in own)
        seen_obs[copies, reasons].add(state(when))
        outcome[state(when)][picked] = tuple(map(frozenset, reasons))
    for own, rest in groups.items():
        if len(rest) > 1:
            finer.append((picked, own, [v for v in rest.values()]))
    if len(_memo) > 20000:
        _memo.clear()
print(f"== {WHO} · {KIND} bed · {len(F)} faults of the run, {len(G)} of the others · {len(todo)} sets of at most two · {n_worlds} worlds ({skipped} do not apply) · {time.time() - start:.0f} s")
print(f"A  own copies and reasons the same, something else that leaves differs: {len(finer)} sets of faults")
for picked, own, rest in finer[:12]:
    print("     ", " + ".join(picked), "|", [x[:2] for x in own], "|", [sorted(map(str, x))[:2] for x in rest][:3])

if THIRD:
    sys.exit()                                                 # part B needs every single fault of the run

# ── B ──
ALIVE = lambda g: tuple(tuple(sorted(set(IDS) - x)) for x in g)                                         # noqa: E731
fits = lambda g, copies: all(c is None or c == a for c, a in zip(copies, ALIVE(g)))                     # noqa: E731   the copy of a hold that left shows its living bonds


single = {g: {n[0]: o for n, o in rows.items() if len(n) == 1} for g, rows in outcome.items()}            # history → {fault: outcome}


def can(g, reasons):
    """Has this history faults, each within these reasons and every two of them compatible, that add up to exactly these reasons?"""
    want = {(s, r) for s in (0, 1) for r in reasons[s]}
    of = {n: {(s, r) for s in (0, 1) for r in o[s]} for n, o in single[g].items()}
    of = {n: x for n, x in of.items() if x and x <= want}

    def together(a, b):
        both = outcome[g].get((a, b)) or outcome[g].get((b, a))
        return both is not None and {(s, r) for s in (0, 1) for r in both[s]} == of[a] | of[b]

    def search(chosen, open_):
        if not open_:
            return True
        need = min(open_)
        return any(search(chosen + [n], open_ - x) for n, x in of.items() if need in x and all(together(n, m) for m in chosen))
    return search([], want)


hist = [state(w) for w in HIST]
def alone(s, r):
    """The histories in which this reason can be the only one of that cell."""
    return {g for g in hist if any(o[s] == {r} for o in single[g].values())} or {g for g in hist if any(r in o[s] for o in single[g].values())}


report = []
for (copies, reasons), ran in seen_obs.items():
    if sum(map(len, reasons)) < 2:
        continue
    room = {g for g in hist if fits(g, copies)}
    together = (ran | {g for g in room if can(g, reasons)}) & room
    each = set(room)
    for s in (0, 1):
        for r in reasons[s]:
            each &= alone(s, r)
    if together < each:
        report.append((copies, reasons, together, each))
print(f"B  outside pictures of the run with two reasons or more: {sum(sum(map(len, r)) > 1 for _c, r in seen_obs)} · together shorter than each alone: {len(report)}")
kinds = defaultdict(list)
for copies, reasons, together, each in report:
    kinds[tuple((tag, r) for tag, c, r in zip(("2.5", "3.0"), copies, reasons) if c is None)].append((copies, together, each))
print("   by the reasons of the held cells:")
for held, rows in sorted(kinds.items(), key=lambda x: (sum(len(r) for _t, r in x[0]), str(x[0]))):
    n = lambda gs: "/".join(str(min(len(ALIVE(g)[s]) for g in gs)) for s in (0, 1))                       # noqa: E731
    print("     ", " · ".join(f"{tag} {';'.join(r)}" for tag, r in held), f"| {len(rows)} pictures | fewest alive at 2.5/3.0, each alone → together:", sorted({f"{n(e)} → {n(g)}" for _c, g, e in rows}))
for copies, reasons, together, each in sorted(report, key=lambda x: (sum(map(len, x[1])), str(x)))[:12]:
    show = lambda gs, s: sorted({"".join(str(b)[-1] for b in ALIVE(g)[s]) or "-" for g in gs})          # noqa: E731
    print("     ", "2.5", copies[0] if copies[0] is not None else "held " + ";".join(reasons[0]), "| 3.0", copies[1] if copies[1] is not None else "held " + ";".join(reasons[1]),
          "| alive at 2.5:", show(together, 0), "of", show(each, 0), "| at 3.0:", show(together, 1), "of", show(each, 1))
print("   what one reason alone says (alive at the end of that hold, as last digits; all = nothing):")
for s, tag in ((0, "2.5"), (1, "3.0")):
    for r in sorted({r for (_c, rs) in seen_obs for r in rs[s]}, key=wb._RANK.get):
        sets = {ALIVE(g)[s] for g in alone(s, r)}
        every_ = {ALIVE(g)[s] for g in hist}
        if sets != every_:
            print(f"      {tag} {r}: alive can be", sorted("".join(str(b)[-1] for b in x) or "-" for x in sets), "not", sorted("".join(str(b)[-1] for b in x) or "-" for x in every_ - sets))
