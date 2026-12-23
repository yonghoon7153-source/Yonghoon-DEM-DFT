"""N1: the author's own search over step orders (v293/evidence/scripts/w1_workers.py) with the one request that its list of storage steps
leaves out: the system call mkdir(attempt_<n>) that _atomic_write_bytes makes before every record although the folder is there -

    if me.arm not in Path(self).parents or (name == "mkdir" and kw.get("exist_ok") and REAL["exists"](self)):  return do()

Leaving it out is right as long as one error is meant (pathlib swallows it: exist_ok, and the folder is there).  Here it is a step like the
others: it may report an error, which is swallowed, and be done later.  Everything else, the questions included, is the author's.

    python3 n1_their_search.py <tree> <MODE> <ORDERS> <SEED> [WORKERS] [same_pid] [-v]      (the same words as w1_workers.py)
"""
import sys
from pathlib import Path

src = Path(__file__).resolve().parent.parent / "evidence" / "scripts" / "w1_workers.py"
text = src.read_text(encoding="utf-8")
old = """                if me.arm not in Path(self).parents or (name == "mkdir" and kw.get("exist_ok") and REAL["exists"](self)):
                    return do()
"""
new = """                if name == "mkdir" and kw.get("exist_ok") and Path(self) == me.at and REAL["exists"](self):
                    def syscall():
                        with contextlib.suppress(FileExistsError):
                            os.mkdir(self)
                    try:
                        return me.step("mkdir of attempt_2 (it is there)", syscall, True, True)
                    except OSError:
                        return None          # pathlib: exist_ok, and the folder is there
""" + old
assert text.count(old) == 1
exec(compile(text.replace(old, new), str(src), "exec"))   # noqa: S102 - the author's script with one more step
