"""Every interleaving of the file operations of claim_submission (up to three jobs) and record_submission (the runner of one of them), step by step.
Any process may be killed before any step; up to F storage operations report an error, each either not done or done all the same.
State of the folder: the marker (None = no file, '' = no number, else the number) and the turn folder.
Asked: does more than one job go on; does a job go on without its number in the marker; is a number in the marker ever replaced or removed?
The wrong ways have to be found: 1 = no turn (the plan to the letter: replace a marker without a number, rename where there are no links);
2 = the turn is taken away while its owner is alive; 3 = in the turn, but the marker is not made first (the first version of this tool);
4 = the runner goes on although it could not make the marker."""
import itertools, sys

WAYS = {0: "as written", 1: "without the turn", 2: "the turn taken away from a living owner", 3: "the marker not made first", 4: "the runner goes on without a marker"}

def acts(kind, me, links, way):
    """pc, marker, turn -> (what an undisturbed step does, what a step that reports an error does), each (next pc, marker, turn)"""
    job = kind == "job"
    end = "STOP" if job else "END"
    done = "back" if job else "END"
    def step(pc, m, t):
        num = m or None
        if pc == "read":
            return ([("GO" if num == me else "STOP") if job and num else "END" if num else "link", m, t],), ()
        if pc == "link":
            other = "look" if job else ("place" if way == 1 else "turn")
            can = links and m is None
            return ([done, me, t] if can else [other, m, t],), ([other, m, t], *([[other, me, t]] if can else []))
        if pc == "look":
            return ([done if num else "place" if way == 1 else "turn", m, t],), ()
        if pc == "turn":
            return ([end, m, t] if t else ["check" if way == 3 else "make", m, True],), ([end, m, t], [end, m, True])
        if pc == "make":   # an empty marker, only if there is none
            after = "check" if job else "there"
            wrong = "tidy_stop" if job else "there"
            return ([after, "" if m is None else m, t],), ([wrong, m, t], [wrong, "" if m is None else m, t])
        if pc == "there":   # the runner goes on only beside a marker
            return ([("tidy" if m is None and way != 4 else "check"), m, t],), ()
        if pc == "check":
            return (["tidy" if num else "place", m, t],), ()
        if pc == "place":
            if way == 1:
                return ([done, me, t],), ([end, m, t], [end, me, t])
            wrong = "tidy_stop" if job else "tidy"
            return (["tidy", me, t],), ([wrong, m, t], [wrong, me, t])
        if pc in ("tidy", "tidy_stop"):   # one look: an empty marker is taken away in the next step
            s = pc[4:]
            return ([("rm" if m == "" else "leave") + s, m, t],), ()
        if pc in ("rm", "rm_stop"):
            s = pc[2:]
            return (["leave" + s, None, t],), (["leave" + s, m, t], ["leave" + s, None, t])
        if pc in ("leave", "leave_stop"):
            to = end if pc == "leave_stop" else done
            return ([to, m, False],), ([to, m, t], [to, m, False])
        if pc == "back":
            return (["GO" if num == me else "STOP", m, t],), ()
    return step

ENDS = ("GO", "STOP", "END", "KILLED")

def search(procs, m0, t0, way, faults):
    start = (("read",) * len(procs), m0, t0, faults)
    seen, todo, bad = {start}, [start], {}
    jobs = [i for i, p in enumerate(procs) if p[0] == "job"]
    while todo:
        pcs, m, t, f = todo.pop()
        go = [i for i in jobs if pcs[i] == "GO"]
        if len(go) > 1: bad.setdefault("two jobs go on", (pcs, m, t, f))
        if go and any(m != procs[i][1] for i in go): bad.setdefault("a job goes on without its number in the marker", (pcs, m, t, f))
        nxt = []
        for i, pc in enumerate(pcs):
            if pc in ENDS: continue
            right, wrong = procs[i][2](pc, m, t)
            for k, (npc, nm, nt) in [(0, r) for r in right] + ([(1, w) for w in wrong] if f else []):
                if m and nm != m: bad.setdefault("a number in the marker was replaced or removed", (pcs, m, t, f, i, pc))
                nxt.append((pcs[:i] + (npc,) + pcs[i + 1:], nm, nt, f - k))
            nxt.append((pcs[:i] + ("KILLED",) + pcs[i + 1:], m, t, f))
        if way == 2 and t: nxt.append((pcs, m, False, f))
        for s in nxt:
            if s not in seen: seen.add(s); todo.append(s)
    return len(seen), bad

for way, faults, most in ((0, 0, 3), (0, 1, 3), (0, 2, 3), (0, 3, 2), (1, 0, 2), (2, 0, 2), (3, 0, 3), (3, 1, 2), (4, 1, 2), (4, 2, 2)):
    total, found = 0, {}
    for links, m0, t0, n, rec in itertools.product((True, False), (None, ""), (False, True), range(1, most + 1), (None, "1", "2")):
        if rec and int(rec) > n: continue
        procs = [("job", str(k), acts("job", str(k), links, way)) for k in range(1, n + 1)]
        if rec: procs.append(("runner", rec, acts("runner", rec, links, way)))
        c, bad = search(procs, m0, t0, way, faults); total += c
        for k, v in bad.items(): found.setdefault(k, (f"links {links}, marker {m0!r}, turn {t0}, jobs {n}, runner of {rec}", v))
    print(f"{WAYS[way]}, up to {faults} storage error(s), up to {most} jobs and a runner: {total} states;", "nothing wrong" if not found else "FOUND: " + "; ".join(sorted(found)), flush=True)
    if "-v" in sys.argv:
        for k, v in found.items(): print("   ", k, "|", *v)
