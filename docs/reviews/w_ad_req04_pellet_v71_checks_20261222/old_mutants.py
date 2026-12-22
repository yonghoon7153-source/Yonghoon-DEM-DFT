"""The 27 wrong implementations of docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.py, put into the module of v7.1.

    python3 old_mutants.py [first [last]]        # numbers from that list (0 = control), both ends included; nothing = all

The list is read from that file, not copied.  The whole test file runs on each wrong module and stops at the first test that sees it.
"""
import importlib.util, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


if __name__ == "__main__":
    args, sys.argv = sys.argv[1:], sys.argv[:1]                # that script reads a path from argv
    old = load("a18_after_fix", HERE.parent / "w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.py")
    new = load("mutants_v71", HERE / "mutants_v71.py")
    M = [(name, edits) for name, _note, edits in old.M]
    first, last = int(args[0]) if args else 0, min(int(args[1]) if len(args) > 1 else len(M) - 1, len(M) - 1)
    caught = 0
    for k in range(first, last + 1):
        name, edits = M[k]
        code = new.SRC
        for a, b in edits:
            assert code.count(a) == 1, (name, code.count(a), a)
            code = code.replace(a, b)
        rc, bad = new.hits(code, None)
        caught += bool(bad) and bool(edits)
        print(f"{k:2d}", "passes all" if rc == 0 else "caught    ", "|", name, "|", " ".join(bad), flush=True)
    print(f"caught {caught} of {sum(1 for _n, e in M[first:last + 1] if e)} ({first}-{last} of {len(M) - 1})")
