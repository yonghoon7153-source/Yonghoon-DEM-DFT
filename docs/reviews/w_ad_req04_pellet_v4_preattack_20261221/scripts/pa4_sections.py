#!/usr/bin/env python3
"""PA4 (v4 pre-attack) - section-by-section byte comparison of the pellet drafts.

Checks the universal "same text" claims of draft v4 (sec 14-1 last line,
sec 6-2 role line, sec 11-1 title, sec 14-2 title) against v3 / v2.

Reads only the three draft files given on the command line (repo-relative).
No network, no writes.  Output = plain text on stdout.

usage: python3 -B pa4_sections.py <v2.md> <v3.md> <v4.md>
"""
import re
import sys
import hashlib


def load(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read().split("\n")


def sections(lines):
    """Map heading key (e.g. '3-1', '6-3-2', '11') -> list of body lines
    (heading line excluded, up to next heading of same-or-higher level)."""
    heads = []
    for i, ln in enumerate(lines):
        m = re.match(r"^(#{2,4}) (\d+(?:-\d+)*)\.? ", ln)
        if m:
            heads.append((i, len(m.group(1)), m.group(2)))
    out = {}
    for n, (i, lev, key) in enumerate(heads):
        j = len(lines)
        for (i2, lev2, _k2) in heads[n + 1:]:
            if lev2 <= lev:
                j = i2
                break
        out[key] = (i, lines[i], lines[i + 1:j])
    return out


def h(xs):
    return hashlib.sha256("\n".join(xs).encode("utf-8")).hexdigest()[:12]


def own_body(lines_body):
    """Body lines before the first sub-heading."""
    res = []
    for ln in lines_body:
        if re.match(r"^#{2,4} \d", ln):
            break
        res.append(ln)
    return res


def cmp(label, a, b):
    same = a == b
    print(f"{label}: {'SAME' if same else 'DIFF'}  (a {len(a)} lines {h(a)} | b {len(b)} lines {h(b)})")
    if not same:
        import difflib
        for d in difflib.unified_diff(a, b, lineterm="", n=0):
            if d.startswith(("---", "+++")):
                continue
            print("   " + d[:260])
    return same


def main():
    v2p, v3p, v4p = sys.argv[1:4]
    v2, v3, v4 = load(v2p), load(v3p), load(v4p)
    s2, s3, s4 = sections(v2), sections(v3), sections(v4)

    print("== claim (v4 sec 14-1 last line): same text as v3 for")
    print("   sec 3 (except 3-1 rho line), 4-2, 4-3, 6-1, 8-4, 9 table, 11-1, 11-2")
    for key in ["3-2", "3-3", "4-2", "4-3", "6-1", "8-4", "11-1", "11-2"]:
        cmp(f"v3 vs v4 sec {key} body", s3[key][2], s4[key][2])
    # sec 3 own body + 3-1
    cmp("v3 vs v4 sec 3 own body", own_body(s3["3"][2]), own_body(s4["3"][2]))
    cmp("v3 vs v4 sec 3-1 body (rho line expected to differ)", s3["3-1"][2], s4["3-1"][2])
    # sec 9 table only = lines starting with '|'
    t3 = [x for x in s3["9"][2] if x.startswith("|")]
    t4 = [x for x in s4["9"][2] if x.startswith("|")]
    cmp("v3 vs v4 sec 9 table rows", t3, t4)

    print()
    print("== claim (v4 sec 14-2 title): '14-2 = v3 sec 14 as is'")
    cmp("v3 sec 14 body vs v4 sec 14-2 body", s3["14"][2], s4["14-2"][2])

    print()
    print("== claim (v4 sec 6-2 role line): table / area-basis / ledger / E_eff lines")
    print("   same text as v2; v4 adds only the cut-plane reference-set line")
    b2 = s2["6-2"][2]
    b4 = s4["6-2"][2]
    # drop the role line(s) that start with '- [v3]' in v4 and the v2 role/heading text
    def strip_role(xs):
        return [x for x in xs if not x.startswith("- [v3] 역할")]
    cmp("v2 sec 6-2 body vs v4 sec 6-2 body (v4 role line dropped)", strip_role(b2), strip_role(b4))

    print()
    print("== claim (v4 sec 11-1 title): v2 sec 11 as is, only Q12 machine name dropped")
    b2_11 = own_body(s2["11"][2])
    b4_111 = s4["11-1"][2]
    cmp("v2 sec 11 own body vs v4 sec 11-1 body", b2_11, b4_111)

    print()
    print("== claim (v4 sec 6-3-1 title): v2 as is + compression-sign line + v4 lines")
    if "6-3" in s2:
        b2_63 = own_body(s2["6-3"][2])
        cmp("v2 sec 6-3 own body vs v4 sec 6-3-1 body", b2_63, s4["6-3-1"][2])


if __name__ == "__main__":
    main()
