"""EVERY order of the storage steps with which up to four workers start one attempt, take it back or finish it (_run_one_worker, _undo_start), as a small model.

State: what stands under the attempt's name (nothing / an empty folder / a folder with worker k's mark, its start record, its receipt), whose hash note
is there, and per worker its own folder, the file its note is written to and its place in the program.  Any worker may be killed before any step.  Up to F
steps report an error: nothing was done (err), it was done all the same (done), or it is done at any later moment (late).  A look can fail as well.
Asked in every state: does more than one worker compute; is a finished attempt's folder or note ever another one's or gone; does a worker compute while
the folder or the note is not its own; does a folder without a mark stand under the name (not asked for v2.9.2, whose folders have none); and at the
end of a run with at most one error and no death: if nobody computed, is the name free?

    python3 -B m1_start_model.py [-v]
WAY 0 is the tool; the others leave out one part of it and have to be found.  The last line is a limit of the tool, not a variant: a storage that does
the same request a second time at some later moment (after its answer) may take a name away from the next worker."""
import itertools, sys, time

WAYS = {0: "as written (v2.9.3)",
        1: "v2.9.2: the folder is made by mkdir and is empty; after an unclear error an empty folder is removed",
        2: "the attempt's folder is given back before the note is removed",
        3: "whose folder it is, is looked at before the worker's own folder is destroyed",
        4: "the folder is given back although the note could not be removed",
        5: "the note's removal is asked for without looking whether there is one",
        6: "the file the note was written to is not looked at",
        7: "what stands under the name is taken back without looking for the mark",
        8: "what could not be looked at counts as gone (os.path.lexists; the first draft of v2.9.3)",
        9: "what could not be looked at is asked to be removed",
        10: "the worker's own folder is emptied under its first name (the second draft of v2.9.3)"}
ENDS = ("DONE", "REFUSED", "GAVE_UP", "KILLED")
# worker = (pc, own folder: 0 none / 1 under its first name, with the mark / 2 the same, emptied / 3 under its second name, file of the note, has computed, met an error)
PC, OWN, TMP, RAN, ERR = range(5)


def late(req, S, N, W):
    """a request that reported an error is done now, whatever stands there"""
    k, what = req
    w = list(W[k])
    if what == "name" and w[OWN] in (1, 2) and (S is None or S[0] is None):
        S, w[OWN] = (k if w[OWN] == 1 else None, 0, 0), 0
    elif what == "aside" and w[OWN] == 1:
        w[OWN] = 3
    elif what == "mkdir" and S is None:
        S = (None, 0, 0)
    elif what == "note" and w[TMP]:
        N, w[TMP] = k, 0
    elif what == "unlink":
        N = None
    elif what == "back" and S is not None and not w[OWN]:
        S, w[OWN] = None, 3
    elif what == "rmdir" and S is not None and S[0] is None and not S[1]:
        S = None
    return S, N, W[:k] + (tuple(w),) + W[k + 1:]


def steps(k, S, N, w, way):
    """-> [(name of the request if it can be late, state if it is done, state if it reports an error)], a state = (S, N, worker)"""
    pc, own, tmp, ran, err = w
    def to(pc, S=S, N=N, own=own, tmp=tmp, ran=ran): return (S, N, (pc, own, tmp, ran, err))
    mine = S is not None and S[0] == k
    old = way == 1
    if pc == "look":
        return [(None, to("REFUSED" if S is not None or N is not None else "mkdir" if old else "own"), None)]
    if pc == "own":        # a folder of its own, its mark in it
        return [("own", to("name", own=1), to("u_own"))]
    if pc == "name":       # rename to attempt_n: refused if anything is in a folder there
        if S is None or S[0] is None:
            return [("name", to("whose", S=(k, 0, 0), own=0), to("u_own"))]
        return [(None, to("u_own"), None)]
    if pc == "whose":      # the mark is read
        return [(None, to("tmp" if mine else "u_own"), to("u_own"))]
    if pc == "tmp":
        return [("tmp", to("note", tmp=1), to("t_rm"))]
    if pc == "note":       # the note takes its name
        return [("note", to("record", N=k, tmp=0), to("t_rm"))]
    if pc == "t_rm":       # the failed write takes its file away
        return [("t_rm", to("u_own" if not old else "o_note", tmp=0), to("u_own" if not old else "o_note"))]
    if pc == "record":     # into the folder under the attempt's name, whoever's it is by now
        S2 = (k, 1, 0) if S is None or S[0] is None else (S[0], 1, S[2])
        return [(None, to("print", S=S2), to("u_own" if not old else "o_note"))]
    if pc == "print":
        return [(None, to("compute"), to("u_own" if not old else "o_note"))]
    if pc == "compute":
        return [(None, to("finish", ran=1), None)]
    if pc == "finish":
        return [(None, to("DONE", S=(k, 1, 1), N=k), None)]
    # --- the way back of v2.9.3
    if pc == "u_own" and way == 3:
        return [(None, to("u_own3" if not mine else "u_tmp"), to("u_own3"))]
    if pc in ("u_own", "u_own3"):    # one rename to its second name; way 10: emptied, then removed
        nxt = "u_whose" if pc == "u_own" else "GAVE_UP"
        if way == 10 and own == 1:
            return [(None, to("u_own", own=2), to(nxt))]
        return [("aside", to(nxt, own=3 if own == 1 else 0), to(nxt))] if own in (1, 2) else [(None, to(nxt), None)]
    if pc == "u_whose":
        yes = mine or (way == 7 and S is not None)
        first = "u_back" if way == 2 else "u_tmp"
        return [(None, to(first if yes else "GAVE_UP"), to("GAVE_UP"))]
    # a file is looked at, asked to be removed if it is there, and looked at again; if it stays, or a look fails, the folder stays
    if pc in ("u_tmp", "u_tmp3"):
        if way == 6:
            return [(None, to("u_note"), None)]
        unknown = "u_note" if way == 8 else "u_tmp2" if way == 9 and pc == "u_tmp" else "GAVE_UP"
        return [(None, to("u_note" if not tmp else "u_tmp2" if pc == "u_tmp" else "GAVE_UP"), to(unknown))]
    if pc == "u_tmp2":
        return [("u_tmp", to("u_tmp3", tmp=0), to("u_tmp3"))]
    if pc in ("u_note", "u_note3"):
        gone = "u_back" if way != 2 else "u_rm"
        if way == 5 and pc == "u_note":
            return [(None, to("u_note2"), None)]
        if way == 4 and pc == "u_note3":
            return [(None, to(gone), None)]
        unknown = gone if way == 8 else "u_note2" if way == 9 and pc == "u_note" else "GAVE_UP"
        return [(None, to(gone if N is None else "u_note2" if pc == "u_note" else "GAVE_UP"), to(unknown))]
    if pc == "u_note2":
        return [("unlink", to("u_note3", N=None), to("u_note3"))]
    if pc == "u_back":     # one rename
        nxt = "u_rm" if way != 2 else "u_note"
        if S is None:
            return [(None, to(nxt), None)]
        return [("back", to(nxt, S=None, own=3), to("u_look2"))]
    if pc == "u_look2":    # not known whose it is by now: nothing more is asked for under that name
        return [(None, to("GAVE_UP" if mine else ("u_rm" if way != 2 else "u_note")), to("u_rm" if way != 2 else "GAVE_UP"))]
    if pc == "u_rm":
        return [("u_rm", to("GAVE_UP", own=0), to("GAVE_UP"))]
    # --- v2.9.2
    if pc == "mkdir":      # own = 1: it believes that the folder is its own; 2: it does not know
        if S is None:
            return [("mkdir", to("tmp", S=(None, 0, 0), own=1), to("o_note", own=2))]
        return [(None, to("GAVE_UP"), to("o_note", own=2))]
    if pc == "o_note":     # its own folder: note, then the folder with everything in it; unclear: an empty folder only
        if own == 1:
            return [(None, to("o_rm", N=None), to("GAVE_UP"))]
        if S is not None and S[0] is None and not S[1]:
            return [("rmdir", to("GAVE_UP", S=None), to("GAVE_UP"))]
        return [(None, to("GAVE_UP"), None)]
    if pc == "o_rm":
        return [(None, to("GAVE_UP", S=None), to("GAVE_UP"))]
    raise AssertionError(pc)


def search(n, way, faults, twice=False):
    first = (None, None, ((("look", 0, 0, 0, 0),) * n), frozenset(), faults, 0, None)
    seen, todo, bad = {first}, [first], {}
    while todo:
        state = todo.pop()
        S, N, W, P, F, dead, fin = state
        nxt = []
        for k, w in enumerate(W):
            if w[PC] in ENDS:
                continue
            nxt.append((S, N, W[:k] + (("KILLED",) + w[1:],) + W[k + 1:], P, F, 1, fin))
            for name, good, wrong in steps(k, S, N, w, way):
                S2, N2, w2 = good
                fin2 = k if w2[PC] == "DONE" else fin
                nxt.append((S2, N2, W[:k] + (w2,) + W[k + 1:], P, F, dead, fin2))
                if twice and F and name in ("name", "note", "unlink", "back"):
                    nxt.append((S2, N2, W[:k] + (w2,) + W[k + 1:], P | {(k, name)}, F - 1, dead, fin2))
                if F and wrong is not None:
                    S3, N3, w3 = wrong
                    w3 = w3[:ERR] + (1,)
                    nxt.append((S3, N3, W[:k] + (w3,) + W[k + 1:], P, F - 1, dead, fin))                          # nothing was done
                    # done all the same: the state of a done step, the place of one that failed
                    nxt.append((S2, N2, W[:k] + ((w3[PC], *w2[1:4], 1),) + W[k + 1:], P, F - 1, dead, fin))
                    if name in ("name", "aside", "mkdir", "note", "unlink", "back", "rmdir"):
                        nxt.append((S3, N3, W[:k] + (w3,) + W[k + 1:], P | {(k, name)}, F - 1, dead, fin))
        for r in P:
            S2, N2, W2 = late(r, S, N, W)
            nxt.append((S2, N2, W2, P - {r}, F, dead, fin))
        for s in nxt:
            if s in seen:
                continue
            seen.add(s)
            todo.append(s)
            S, N, W, P, F, dead, fin = s
            if sum(w[RAN] for w in W) > 1:
                bad.setdefault("more than one worker computes", s)
            if fin is not None and (S != (fin, 1, 1) or N != fin):
                bad.setdefault("a finished attempt's folder or note is gone or another one's", s)
            if way != 1 and S is not None and S[0] is None:
                bad.setdefault("a folder without a mark stands under the name", s)
            for k, w in enumerate(W):
                if w[PC] == "finish" and (N != k or S is None or S[0] not in (k, None)):
                    bad.setdefault("a worker computes while the folder or the note is not its own", s)
            if all(w[PC] in ENDS for w in W) and not P and not dead and faults - F <= 1 and not any(w[RAN] for w in W) and (S is not None or N is not None):
                bad.setdefault("nobody computed, and the name is not free (one error at most, nobody killed)", s)
    return len(seen), bad


t0 = time.time()
for way, runs in ((0, ((3, 0), (3, 1), (3, 2), (3, 3), (4, 2))), (1, ((3, 1),)), (2, ((2, 1),)), (3, ((2, 1),)), (4, ((2, 2),)), (5, ((2, 2),)), (6, ((2, 2),)), (7, ((2, 1),)), (8, ((2, 3),)), (9, ((2, 3),)), (10, ((2, 1),)),
                  (0, ((2, 2, True),))):
    for n, faults, *twice in runs:
        c, bad = search(n, way, faults, bool(twice))
        what = f"{way} {WAYS[way]}" if not twice else "LIMIT: as written, on a storage that may do a request a second time later"
        print(f"{what} | {n} workers, up to {faults} error(s): {c} states: " + ("nothing wrong" if not bad else "FOUND: " + "; ".join(sorted(bad))), flush=True)
        if "-v" in sys.argv:
            for b, s in bad.items():
                print("     ", b, s)
print(f"{time.time() - t0:.0f} s")
