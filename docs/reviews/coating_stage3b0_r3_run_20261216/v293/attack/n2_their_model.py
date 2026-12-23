"""N2: the author's model of a start (v293/evidence/scripts/m1_start_model.py) with one request it does not have: before the first record goes
into the folder under the attempt's name the tool asks for that folder (mkdir).  An error of it is swallowed (the folder is there), and it
may be done later - the model has the late form of "mkdir" already, for v2.9.2.  Everything else is the author's.

    python3 n2_their_model.py
"""
import sys
from pathlib import Path

src = Path(__file__).resolve().parent.parent / "evidence" / "scripts" / "m1_start_model.py"
text = src.read_text(encoding="utf-8")
old = 'return [(None, to("print", S=S2), to("u_own" if not old else "o_note"))]\n    if pc == "print":'
new = ('return [(None, to("print", S=S2), to("u_own" if not old else "o_note"))] + ([] if old else [("mkdir", to("record2"), to("record2"))])\n'
       '    if pc == "record2":    # the same record, after an mkdir that reported an error nobody heard of\n'
       '        S2 = (k, 1, 0) if S is None or S[0] is None else (S[0], 1, S[2])\n'
       '        return [(None, to("print", S=S2), to("u_own"))]\n'
       '    if pc == "print":')
assert text.count(old) == 1
text = text.replace(old, new)
runs = text.index("for way, runs in (")
end = text.index("    for n, faults, *twice in runs:")
text = text[:runs] + "for way, runs in ((0, ((2, 0), (2, 1), (2, 2), (3, 1), (3, 2))),):\n" + text[end:]
exec(compile(text, str(src), "exec"))   # noqa: S102 - the author's script with one more request
