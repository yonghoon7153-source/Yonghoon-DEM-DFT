"""N2: the author's model of a start (v293/evidence/scripts/m1_start_model.py) with one request it does not have.  Its step "record" (the first
record goes into the folder under the attempt's name) asks for nothing that can be late; the tool asks there for the attempt folder itself
first (_atomic_write_bytes: path.parent.mkdir(parents=True, exist_ok=True)).  Here that step carries the name "mkdir", for which the model
has the late form already (it is v2.9.2's).  Everything else is the author's.

    python3 n2_their_model.py
"""
import sys
from pathlib import Path

src = Path(__file__).resolve().parent.parent / "evidence" / "scripts" / "m1_start_model.py"
text = src.read_text(encoding="utf-8")
old = 'return [(None, to("print", S=S2), to("u_own" if not old else "o_note"))]'
new = 'return [("mkdir" if not old else None, to("print", S=S2), to("u_own" if not old else "o_note"))]'
assert text.count(old) == 1
text = text.replace(old, new)
# the tool as written only, with up to two workers and errors (a few seconds)
runs = text.index("for way, runs in (")
end = text.index("    for n, faults, *twice in runs:")
text = text[:runs] + "for way, runs in ((0, ((2, 0), (2, 1), (2, 2), (3, 1), (3, 2))),):\n" + text[end:]
sys.argv = [sys.argv[0], *sys.argv[1:]]
exec(compile(text, str(src), "exec"))   # noqa: S102 - the author's script, one step given its request
