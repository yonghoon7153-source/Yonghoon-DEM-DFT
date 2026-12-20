"""Scratch helper (not Codex's): map a line number of the v2.3 tool to the same line in another copy of the tool.
Only lines inside difflib 'equal' blocks are mapped, so a mapped line has exactly the v2.3 text."""
import difflib, os
from pathlib import Path
OLD = Path(os.environ["S3R3_OLD_TOOL"])
def line_map(new_path):
    a = OLD.read_text(encoding="utf-8").splitlines(True)
    b = Path(new_path).read_text(encoding="utf-8").splitlines(True)
    m = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                m[i1 + k + 1] = j1 + k + 1
    return m, a, b
def mapped(new_path, line):
    m, a, b = line_map(new_path)
    n = m[line]
    assert a[line - 1] == b[n - 1], line
    return n
