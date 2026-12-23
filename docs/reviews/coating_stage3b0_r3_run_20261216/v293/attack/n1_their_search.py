"""N1: the author's own search over step orders (v293/evidence/scripts/w1_workers.py, unchanged but for one condition).  Its list of storage
steps leaves out one request of the worker on purpose: a mkdir of a folder that is there already -

    if me.arm not in Path(self).parents or (name == "mkdir" and kw.get("exist_ok") and REAL["exists"](self)):  return do()

- which is what _atomic_write_bytes asks for the attempt folder itself before every record.  Here that one request is a step like the others
(it may report an error, and be done later).  Everything else, its questions and its idea of a clean run included, is the author's.

    python3 n1_their_search.py <tree> <MODE> <ORDERS> <SEED> [WORKERS] [same_pid] [-v]      (the same words as w1_workers.py)
"""
import sys
from pathlib import Path

src = Path(__file__).resolve().parent.parent / "evidence" / "scripts" / "w1_workers.py"
text = src.read_text(encoding="utf-8")
old = 'if me.arm not in Path(self).parents or (name == "mkdir" and kw.get("exist_ok") and REAL["exists"](self)):'
new = 'if me.arm not in Path(self).parents or (name == "mkdir" and kw.get("exist_ok") and REAL["exists"](self) and Path(self) != me.at):'
assert text.count(old) == 1
exec(compile(text.replace(old, new), str(src), "exec"))   # noqa: S102 - the author's script, one condition changed
