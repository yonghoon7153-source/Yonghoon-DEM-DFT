#!/usr/bin/env python3
"""Mutation check for ref_check.py.

Each mutant is a copy of ref_check.py with one deliberate bug in the IMPLEMENTATION section
(the SELFTEST section is never touched).  Every mutant must FAIL `--selftest`; afterwards
the unmodified original must PASS.  Mutant files are written to ../mutants/.
"""
import os
import tempfile
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "ref_check.py")
OUT = os.environ.get("REF_CHECK_MUTANTS_DIR") or tempfile.mkdtemp(prefix="refcheck_mut_")  # 리포 밖 (12-01 · 리포에 변이 파일을 남기지 않음)
IMPL_A = "# --- IMPLEMENTATION " + "BEGIN ---"
IMPL_B = "# --- IMPLEMENTATION " + "END ---"

MUTANTS = [
    ("M01_always_match", "decide() always returns MATCH",
     [('    reasons = [r for v, r in verdicts if v != "ok" and r]',
       '    reasons = [r for v, r in verdicts if v != "ok" and r]; return "MATCH", reasons')]),
    ("M02_ignore_year", "compare_year() always ok",
     [('    vals = set(ys.values())', '    vals = set(ys.values()); return "ok", ""')]),
    ("M03_ignore_author", "compare_author() always ok",
     [('    s_vars = name_variants(slug_author)', '    s_vars = name_variants(slug_author); return "ok", ""')]),
    ("M04_net_error_is_pass", "a network error is recorded as MATCH",
     [('        row["reasons"].append("network error: %s" % lk.get("error"))',
       '        row["reasons"].append("network error: %s" % lk.get("error")); row["status"] = "MATCH"')]),
    ("M05_no_tail_strip", "trailing punctuation is not stripped from DOIs",
     [('    """Remove trailing markdown / sentence punctuation; keep balanced brackets."""',
       '    """Remove trailing markdown / sentence punctuation; keep balanced brackets."""; return s')]),
    ("M06_unbounded_retries", "more than 2 retries",
     [('        while attempts <= self.retries:', '        while attempts <= self.retries + 3:')]),
    # (first version of M07 re-normalised to NFC *after* the combining marks were already removed:
    #  an equivalent mutant that changed nothing and therefore survived.  This version returns
    #  before the NFKD fold, so "Mueller" with an umlaut really becomes "mller".)
    ("M07_no_diacritic_folding", "diacritics are not folded (umlaut-u dropped -> mller)",
     [('    s = "".join(_TRANSLIT.get(ch, ch) for ch in unicodedata.normalize("NFC", s or ""))',
       '    s = "".join(_TRANSLIT.get(ch, ch) for ch in unicodedata.normalize("NFC", s or ""));'
       ' return re.sub(r"[^a-z]", "", s.lower())')]),
    ("M08_no_rate_limit", "rate limiter never sleeps",
     [('            if gap > 0:', '            if gap > 1e9:')]),
    ("M09_naive_first_doi", "metadata DOI field ignored; first DOI anywhere (comments included)",
     [('    if meta_i is not None:', '    if False:'),
      ('        hits = find_dois("\\n".join(mlines[:head_n]))', '        hits = find_dois("\\n".join(lines[:head_n]))')]),
    ("M10_no_lowercase", "DOIs are not lower-cased",
     [('    s = s.lower()', '    s = s')]),
    ("M11_404_as_net_error", "Crossref 404 reported as a network error",
     [('    if r.status == 404:', '    if r.status == 40400:')]),
    ("M12_no_candidate_cap", "more than 3 candidates listed",
     [('        items = list(items)[:MAX_CANDIDATES]', '        items = list(items)')]),
    ("M13_query_sends_card_text", "title search sends card text instead of the title",
     [('            cands, err = search_candidates(meta["title_en"], fetcher)',
       '            cands, err = search_candidates(text, fetcher)')]),
    # added with the v2 fixes (each switches one fix off)
    ("M14_citation_line_as_title", "a citation line 'Name 2021 (Journal)' is used as a title",
     [('    if _CITATION_LIKE_RE.search(t):', '    if False:')]),
    ("M15_ignore_explicit_no_doi", "'DOI n/a (placeholder 10.x/...)' takes the quoted DOI",
     [('            if _NEGATIVE_RE.search(lead):', '            if False:')]),
    ("M16_no_sici_brackets", "SICI DOIs are cut at '<'",
     [(r'DOI_STRICT_RE = re.compile(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+(?:<[^\s`<>]*>[-._;()/:A-Za-z0-9]+)?")',
       r'DOI_STRICT_RE = re.compile(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+")')]),
    ("M17_no_given_family_split", "compound name split across given/family is a MISMATCH",
     [('    for k in (1, 2, 3):', '    for k in ():')]),
    ("M18_title_after_last_dash", "title taken before the last dash (drags in 'Author et al.')",
     [(u'    t = raw.split(u" — ", 1)[0]', u'    t = raw.rsplit(u" — ", 1)[0]')]),
    ("M19_no_partial_ordering", "report lists PARTIAL rows only by slug",
     [('(order.get(r.get("status"), 99), _partial_rank(r), r.get("slug") or "")',
       '(order.get(r.get("status"), 99), 0, r.get("slug") or "")')]),
]


def run_selftest(path):
    p = subprocess.run([sys.executable, "-I", path, "--selftest"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       timeout=300)
    out = p.stdout.decode("utf-8", "replace")
    m = re.search(r"selftest: (\d+) passed, (\d+) failed", out)
    sha = re.search(r"selftest section sha256: (\w+)", out)
    fails = re.findall(r"^FAIL (\w+)", out, re.M)
    return p.returncode, (int(m.group(1)), int(m.group(2))) if m else None, fails, sha.group(1) if sha else None, out


def main():
    src = open(SRC, encoding="utf-8").read()
    os.makedirs(OUT, exist_ok=True)
    rc0, counts0, _, sha0, _ = run_selftest(SRC)
    print("original before mutants: rc=%d %s selftest-sha %s" % (rc0, counts0, sha0))
    killed = 0
    for name, what, edits in MUTANTS:
        mut = src
        for old, new in edits:
            n = mut.count(old)
            if n != 1:
                raise SystemExit("mutant %s: target occurs %d times (must be exactly once): %r" % (name, n, old))
            pos = mut.index(old)
            if not (mut.index(IMPL_A) < pos < mut.index(IMPL_B)):
                raise SystemExit("mutant %s: target is outside the IMPLEMENTATION section" % name)
            mut = mut.replace(old, new, 1)
        path = os.path.join(OUT, name + ".py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(mut)
        rc, counts, fails, sha, out = run_selftest(path)
        ok = rc != 0 and counts is not None and counts[1] >= 1 and sha == sha0
        killed += ok
        print("%-28s %-62s rc=%d %s -> %s; failing: %s"
              % (name, what, rc, "passed/failed=%s" % (counts,), "KILLED" if ok else "SURVIVED",
                 ", ".join(fails) or "-"))
        if sha != sha0:
            print("   !! selftest section differs in mutant (%s vs %s)" % (sha, sha0))
    rc1, counts1, _, sha1, _ = run_selftest(SRC)
    print("original after mutants:  rc=%d %s selftest-sha %s" % (rc1, counts1, sha1))
    print("mutants killed: %d of %d; original passes: %s" % (killed, len(MUTANTS), rc1 == 0))
    return 0 if killed == len(MUTANTS) and rc1 == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
