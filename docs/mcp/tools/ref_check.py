#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ref_check.py -- local reference-existence checker for litdb cards (Crossref only).

Report only: it never edits a card and never writes anything into the repository.

  * reads litdb/papers/*.md from a git ref with `git show` (read-only),
  * takes the card's own DOI from its "> slug ... . DOI ..." metadata block
    (fallback: first DOI in the first ~40 lines outside HTML comments),
  * asks https://api.crossref.org/works/<doi> (at most 1 request per second) and
    compares the Crossref first-author family name and year with the card slug
    <firstauthor><year>[letter]_<topic>,
  * cards without a DOI: up to 3 Crossref candidates for the card's English
    title are listed as text only (never filled into a card).

Statuses: MATCH, PARTIAL, MISMATCH, NOT_FOUND, NO_DOI, MALFORMED_DOI,
SLUG_UNPARSED, NET_ERROR (never counted as a pass).

Network: only https://api.crossref.org/works/<doi> and
https://api.crossref.org/works?query.bibliographic=<title>&rows=3 .
User-Agent "litdb-ref-check/0.1 (research tool)" -- no e-mail, no names.
Only a DOI or a short public paper title is ever sent.

Standard library only; Python 3.8 compatible.
"""
import argparse
import collections
import gzip
import hashlib
import http.client
import json
import os
import re
import socket
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

VERSION = "0.1.2"
USER_AGENT = "litdb-ref-check/0.1 (research tool)"
CROSSREF_WORK_PREFIX = "https://api.crossref.org/works/"
CROSSREF_QUERY_PREFIX = "https://api.crossref.org/works?query.bibliographic="
CROSSREF_QUERY_SUFFIX = "&rows=3"
DEFAULT_REF = "origin/claude/friendly-meitner-lldvar"
DEFAULT_REPO = "/home/user/Yonghoon-DEM-DFT"
CARD_DIR = "litdb/papers/"
HEADER_LINES = 40          # "roughly the first 40 lines"
META_LABEL_WINDOW = 80     # a DOI must start within this many characters after a "DOI" label
MIN_INTERVAL_S = 1.0       # never more than 1 request per second
DEFAULT_TIMEOUT_S = 20.0
MAX_RETRIES = 2            # retries on timeouts / 5xx / 429 only
BACKOFF_S = 2.0
MAX_QUERY_TITLE_CHARS = 200
TITLE_OVERLAP_MIN = 0.5
MAX_CANDIDATES = 3

STATUSES = ("MATCH", "PARTIAL", "MISMATCH", "NOT_FOUND", "NO_DOI", "MALFORMED_DOI",
            "SLUG_UNPARSED", "NET_ERROR")
REPORT_ORDER = ("MISMATCH", "NOT_FOUND", "MALFORMED_DOI", "NET_ERROR", "PARTIAL",
                "SLUG_UNPARSED", "NO_DOI", "MATCH")

# Well-known DataCite registrants: their DOIs are real but Crossref answers 404.
DATACITE_PREFIXES = {"10.5281": "Zenodo", "10.48550": "arXiv", "10.6084": "figshare",
                     "10.5061": "Dryad", "10.17632": "Mendeley Data"}

FetchResult = collections.namedtuple("FetchResult", ["status", "body", "error", "attempts"])

# --- IMPLEMENTATION BEGIN ---
# ------------------------------------------------------------------ DOI text
# Crossref's recommended modern-DOI character class (covers ~99 % of registered DOIs).
# optional single <...> group: old Wiley SICI DOIs such as 10.1002/1361-6374(199303)1:1<6::AID-BIO3>3.0.CO;2-3
DOI_STRICT_RE = re.compile(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+(?:<[^\s`<>]*>[-._;()/:A-Za-z0-9]+)?")
DOI_FULL_RE = re.compile(r"^10\.\d{4,9}/[-._;()/:a-z0-9<>]*[a-z0-9][-._;()/:a-z0-9<>]*$")
_SICI_BRACKETS_RE = re.compile(r"^[^<>]*<[^<>]*>[^<>]*$")
_DOI_PREFIX_RE = re.compile(r"^(?:(?:https?://)?(?:dx\.)?doi\.org/|doi\s*[:=]?\s*)", re.I)
_DOI_LIKE_VALUE_RE = re.compile(r"^(?:https?://)?(?:dx\.)?(?:doi\.org/)?10\.", re.I)
_TAIL_CHARS = ".,;:|`'\"*>!?"


def strip_doi_tail(s):
    """Remove trailing markdown / sentence punctuation; keep balanced brackets."""
    while s:
        c = s[-1]
        if c in _TAIL_CHARS:
            s = s[:-1]
        elif c == ")" and s.count(")") > s.count("("):
            s = s[:-1]
        elif c == "]" and s.count("]") > s.count("["):
            s = s[:-1]
        else:
            break
    return s


def normalize_doi(raw):
    """(doi, None) for a valid DOI -- lower-case, no doi.org prefix -- or (None, problem)."""
    if raw is None or not str(raw).strip():
        return None, "empty DOI"
    s = str(raw).strip().lstrip("`'\"<([{").strip()
    for _ in range(2):
        s = _DOI_PREFIX_RE.sub("", s).strip()
    before = s
    s = strip_doi_tail(s).strip()
    removed = before[len(s):]
    s = s.lower()
    if ".." in removed or u"…" in before:
        return None, "truncated DOI (ellipsis): %r" % str(raw)[:80]
    if not DOI_FULL_RE.match(s):
        return None, "not a valid DOI: %r" % str(raw)[:80]
    if ("<" in s or ">" in s) and not _SICI_BRACKETS_RE.match(s):
        return None, "unpaired angle bracket in DOI: %r" % str(raw)[:80]
    return s, None


def find_dois(text):
    """All DOI-pattern hits in text, in order: dicts {doi, start, raw, truncated}."""
    out = []
    for m in DOI_STRICT_RE.finditer(text or ""):
        raw = m.group(0)
        doi = strip_doi_tail(raw)
        follow = raw[len(doi):] + text[m.end():m.end() + 2]
        truncated = follow.startswith("..") or follow.startswith(u"…")
        out.append({"doi": doi.lower(), "start": m.start(), "raw": raw, "truncated": truncated})
    return out


# ------------------------------------------------------------------ names
_TRANSLIT = {u"ø": "o", u"Ø": "O", u"ł": "l", u"Ł": "L", u"ß": "ss",
             u"æ": "ae", u"Æ": "AE", u"œ": "oe", u"Œ": "OE", u"đ": "d",
             u"Đ": "D", u"ð": "d", u"Ð": "D", u"þ": "th", u"Þ": "TH",
             u"ı": "i"}
_UMLAUT = {u"ä": "ae", u"ö": "oe", u"ü": "ue", u"Ä": "Ae", u"Ö": "Oe", u"Ü": "Ue"}
_PARTICLES = frozenset("van von der den de del della di da du dos das la le ten ter vom zu zur el al bin ibn".split())
_NAME_SPLIT_RE = re.compile(u"[\\s\\-‐‑'’.]+")


def norm_name(s):
    """NFKD, strip diacritics, lower-case, letters a-z only ('van der Waals' -> 'vanderwaals')."""
    s = "".join(_TRANSLIT.get(ch, ch) for ch in unicodedata.normalize("NFC", s or ""))
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^a-z]", "", s.lower())


def name_variants(s):
    """Normalised spellings of one name (plain, and German umlaut as ae/oe/ue)."""
    nfc = unicodedata.normalize("NFC", s or "")
    out = set([norm_name(nfc), norm_name("".join(_UMLAUT.get(ch, ch) for ch in nfc))])
    out.discard("")
    return out


def name_parts(s):
    """Parts of a compound name: non-particle tokens and the name without leading particles."""
    toks = [t for t in _NAME_SPLIT_RE.split(s or "") if t]
    parts = set()
    for t in toks:
        if t.lower() not in _PARTICLES:
            parts |= name_variants(t)
    core = list(toks)
    while core and core[0].lower() in _PARTICLES:
        core = core[1:]
    if core:
        parts |= name_variants(" ".join(core))
    return set(p for p in parts if len(p) >= 2)


_SLUG_RE = re.compile(r"^([a-z](?:[a-z\-]*[a-z])?)(1[6-9]\d\d|20\d\d)([a-z]?)_(.+)$")


def parse_slug(slug):
    """<firstauthor><year>[letter]_<topic> -> dict, or None (no guessing)."""
    m = _SLUG_RE.match(slug or "")
    if not m:
        return None
    return {"author": m.group(1).replace("-", ""), "year": int(m.group(2)), "suffix": m.group(3),
            "topic": m.group(4)}


# ------------------------------------------------------------------ card text
_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
_META_START_RE = re.compile(r"^\s*>\s*\**\s*slug\b", re.I)
_META_SLUG_RE = re.compile(r"slug\s*\**\s*`([^`]+)`", re.I)
_DOI_LABEL_RE = re.compile(r"\bdoi\b", re.I)
_LABEL_VALUE_RE = re.compile(r"\s*\**\s*[:=]?\s*(?:`([^`]*)`|(\S+))")
# "<Name(s)> <year>" at the start, "et al", "DOI" or a DOI inside: a citation line, not a paper title
_CITATION_LIKE_RE = re.compile(r"^(?:\S+\s+){1,4}\(?(?:1[6-9]|20)\d{2}[a-z]?\b|\bet\s+al\b|\bDOI\b|10\.\d{4,9}/", re.I)
# words that, written between a "DOI" label and a DOI-like string, mean "this card has no DOI"
_NEGATIVE_RE = re.compile(u"\\bn/a\\b|\\bnone\\b|placeholder|not\\s+(?:yet\\s+)?assigned|\\bno\\s+doi\\b|없음|미확인|미인쇄|미부여|미기재|미발급|자리표시자", re.I)
_CJK_RE = re.compile(u"[ᄀ-ᇿ぀-ヿ㄰-㆏㐀-䶿一-鿿가-힯]")


def _mask_comments(text):
    """Blank out HTML comments (keep newlines so line numbers stay the same)."""
    def blank(m):
        return re.sub(r"[^\n]", " ", m.group(0))
    masked = _COMMENT_RE.sub(blank, text)
    i = masked.find("<!--")
    if i >= 0:  # unclosed comment: hidden to the end, as a renderer would
        masked = masked[:i] + re.sub(r"[^\n]", " ", masked[i:])
    return masked


def _dedup(seq):
    seen = set()
    out = []
    for x in seq:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def clear_english_title(line):
    """Title part of '# <title> -- <author> (...)' if it is plainly English, else None."""
    raw = line[2:].strip()
    if u" — " not in raw:
        return None
    t = raw.split(u" — ", 1)[0]  # template: "# <title> — <author> (<journal> <year>)"
    t = re.sub(r"[*_`]+", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    if not t or _CJK_RE.search(t):
        return None
    if _CITATION_LIKE_RE.search(t):
        return None
    letters = [c for c in t if c.isalpha()]
    if not letters:
        return None
    ascii_share = sum(1 for c in letters if ord(c) < 128) / float(len(letters))
    if ascii_share < 0.9 or len(re.findall(r"[A-Za-z]{2,}", t)) < 4:
        return None
    return t


def _label_value(text, pos):
    m = _LABEL_VALUE_RE.match(text, pos)
    if not m:
        return ""
    return (m.group(1) if m.group(1) is not None else m.group(2)).strip()


def extract_card_meta(text):
    """Find the card's own DOI, extra DOIs, and a clear English title.  Never changes the text."""
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    mlines = _mask_comments(text).split("\n")
    res = {"doi": None, "doi_source": None, "extra_dois": [], "malformed": None, "label_value": None,
           "title_en": None, "meta_slug": None, "notes": []}
    meta_i = None
    for i in range(min(HEADER_LINES, len(mlines))):
        if _META_START_RE.match(mlines[i]):
            meta_i = i
            break
    head_n = min(HEADER_LINES, len(lines))
    pick = None
    explicit_none = False
    if meta_i is not None:
        j = meta_i + 1
        while j < len(mlines) and j < meta_i + 40 and mlines[j].lstrip().startswith(">") and mlines[j].strip() != ">":
            j += 1
        head_n = max(head_n, j)
        meta_text = "\n".join(mlines[meta_i:j])
        ms = _META_SLUG_RE.search(meta_text)
        if ms:
            res["meta_slug"] = ms.group(1).strip()
        hits = find_dois(meta_text)
        labels = list(_DOI_LABEL_RE.finditer(meta_text))
        if labels:
            lab0 = labels[0]
            hit0 = next((h for h in hits if h["start"] >= lab0.end()), None)
            if hit0 is not None and hit0["start"] - lab0.end() <= META_LABEL_WINDOW:
                lead = meta_text[lab0.end():hit0["start"]]
            else:
                lead = meta_text[lab0.end():lab0.end() + META_LABEL_WINDOW]
            if _NEGATIVE_RE.search(lead):
                explicit_none = True  # e.g. 'DOI n/a (placeholder `10.1039/x0xx00000x`)': quoted text, not the DOI
            for lab in ([] if explicit_none else labels):
                after = [h for h in hits if lab.end() <= h["start"] <= lab.end() + META_LABEL_WINDOW]
                if after:
                    pick = after[0]
                    res["doi_source"] = "meta"
                    break
            if pick is None and not explicit_none:
                vals = [_label_value(meta_text, lab.end()) for lab in labels]
                bad = [v for v in vals if _DOI_LIKE_VALUE_RE.match(v)]
                if bad:
                    res["malformed"] = bad[0]
                else:
                    explicit_none = True
            if explicit_none:
                snippet = meta_text[labels[0].end():labels[0].end() + 120].split(u" · ", 1)[0]
                res["label_value"] = re.sub(r"\s+", " ", snippet).strip(u" ·:`*")[:60]
        elif hits:
            pick = hits[0]
            res["doi_source"] = "meta"
    if pick is None and not explicit_none and res["malformed"] is None:
        hits = find_dois("\n".join(mlines[:head_n]))
        if hits:
            pick = hits[0]
            res["doi_source"] = "header"
    if pick is not None:
        doi, _problem = normalize_doi(pick["doi"])
        if pick["truncated"] or doi is None:
            res["malformed"] = pick["raw"] + (" [truncated]" if pick["truncated"] else "")
            res["doi_source"] = None
        else:
            res["doi"] = doi
    all_hits = _dedup([h["doi"] for h in find_dois("\n".join(lines[:head_n]))])
    res["extra_dois"] = [d for d in all_hits if d != res["doi"]][:10]
    if res["doi"] and all_hits and all_hits[0] != res["doi"]:
        res["notes"].append("a plain first-DOI rule would have picked %s (not the card's DOI field)" % all_hits[0])
    if res["doi"] is None and res["malformed"] is None and all_hits:
        res["notes"].append("DOI-like strings in the header are not in the card's DOI field (not checked): %s"
                            % ", ".join(all_hits[:3]))
    for ln in mlines[:head_n]:
        if ln.startswith("# "):
            res["title_en"] = clear_english_title(ln)
            break
    return res


# ------------------------------------------------------------------ Crossref record
_YEAR_FIELDS = ("issued", "published-print", "published-online", "published")
_YEAR_SHORT = {"issued": "issued", "published-print": "print", "published-online": "online",
               "published": "published"}


def crossref_years(msg):
    out = collections.OrderedDict()
    for key in _YEAR_FIELDS:
        try:
            y = int(msg[key]["date-parts"][0][0])
        except (TypeError, KeyError, IndexError, ValueError):
            continue
        if 1000 < y < 3000:
            out[key] = y
    return out


def _fmt_years(ys):
    return ", ".join("%s %d" % (_YEAR_SHORT.get(k, k), v) for k, v in ys.items()) or "none"


def _family(p):
    return ((p.get("family") or p.get("name") or "") if isinstance(p, dict) else "").strip()


def _given(p):
    return ((p.get("given") or "") if isinstance(p, dict) else "").strip()


def _first_index(authors):
    if not authors:
        return None
    if authors[0].get("sequence") == "first":
        return 0
    for i, a in enumerate(authors):
        if a.get("sequence") == "first":
            return i
    return 0


def _first_str(v):
    if isinstance(v, list):
        for x in v:
            if isinstance(x, str) and x.strip():
                return x.strip()
        return ""
    return v.strip() if isinstance(v, str) else ""


def crossref_summary(msg):
    authors = [a for a in (msg.get("author") or []) if isinstance(a, dict)]
    fi = _first_index(authors)
    first = authors[fi] if fi is not None else {}
    title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", _first_str(msg.get("title")))).strip()
    return {"doi": (msg.get("DOI") or "").lower(), "type": msg.get("type") or "",
            "first_author_family": _family(first), "first_author_given": _given(first),
            "n_authors": len(authors), "years": dict(crossref_years(msg)), "title": title[:300],
            "container_title": _first_str(msg.get("container-title"))[:200],
            "publisher": (msg.get("publisher") or "")[:120]}


# ------------------------------------------------------------------ comparisons
def _match_kind(s_vars, person, allow_given):
    fam = _family(person)
    if s_vars & name_variants(fam):
        return "exact"
    if s_vars & name_parts(fam):
        return "part"
    if allow_given and s_vars & (name_variants(_given(person)) | name_parts(_given(person))):
        return "given"
    return None


def compare_author(slug_author, msg):
    """(verdict, reason) with verdict ok / partial / mismatch."""
    s_vars = name_variants(slug_author)
    if not s_vars:
        return "partial", "no first-author name to compare"
    authors = [a for a in (msg.get("author") or []) if isinstance(a, dict)]
    if not authors:
        for e in [e for e in (msg.get("editor") or []) if isinstance(e, dict)]:
            if _match_kind(s_vars, e, False):
                return "partial", "Crossref lists no authors; '%s' matches an editor (%s)" % (slug_author, _family(e))
        return "partial", "Crossref lists no authors; first author not checkable"
    fi = _first_index(authors)
    first = authors[fi]
    fam = _family(first)
    if not name_variants(fam):
        return "partial", "Crossref first-author name has no Latin letters (%r); not compared" % fam
    kind = _match_kind(s_vars, first, True)
    if kind == "exact":
        return "ok", ""
    if kind == "part":
        return "partial", ("slug '%s' matches only part of the first author's compound name '%s'"
                           % (slug_author, fam))
    gtoks = [t for t in _NAME_SPLIT_RE.split(_given(first)) if t]
    for k in (1, 2, 3):
        if len(gtoks) >= k:
            tail = " ".join(gtoks[-k:])
            if s_vars & set(a + b for a in name_variants(tail) for b in name_variants(fam)):
                return "partial", ("slug '%s' matches the first author's name split across Crossref given/family "
                                   "fields ('%s' + '%s')" % (slug_author, tail, fam))
    if fi + 1 < len(authors):
        fam2 = _family(authors[fi + 1])
        joined = set(a + b for a in name_variants(fam) for b in name_variants(fam2))
        if s_vars & joined:
            return "partial", "slug key '%s' joins the first two authors (%s + %s)" % (slug_author, fam, fam2)
    if kind == "given":
        return "partial", ("slug '%s' matches the first author's given name '%s' (family '%s'; given/family "
                           "swapped in Crossref?)" % (slug_author, _given(first), fam))
    for i, a in enumerate(authors):
        if i != fi and _match_kind(s_vars, a, False):
            return "partial", ("'%s' is author %d of %d, not first author (Crossref first author: %s)"
                               % (_family(a), i + 1, len(authors), fam))
    return "mismatch", "first author: slug '%s' vs Crossref '%s'" % (slug_author, fam)


def compare_year(slug_year, msg):
    ys = crossref_years(msg)
    vals = set(ys.values())
    if not vals:
        return "partial", "Crossref record has no publication year"
    if slug_year in vals:
        return "ok", ""
    if any(abs(slug_year - v) == 1 for v in vals):
        return "partial", u"year ±1 (online vs print?): card %d vs Crossref %s" % (slug_year, _fmt_years(ys))
    return "mismatch", "year: card %d vs Crossref %s" % (slug_year, _fmt_years(ys))


_STOP = frozenset(("a an the of on in for and or to with by from at as via into under over between among "
                   "its their our is are be using based toward towards new").split())


def title_tokens(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    return set(t for t in re.findall(r"[a-z0-9]+", s) if len(t) >= 3 and t not in _STOP and not t.isdigit())


def title_overlap(a, b):
    """Share of content words in common (relative to the shorter title); None if too short."""
    ta, tb = title_tokens(a), title_tokens(b)
    if len(ta) < 3 or len(tb) < 3:
        return None
    return len(ta & tb) / float(min(len(ta), len(tb)))


def compare_title(card_title, msg):
    cr = " ".join([t for t in (msg.get("title") or []) if isinstance(t, str)]
                  + [t for t in (msg.get("subtitle") or []) if isinstance(t, str)])
    ov = title_overlap(card_title, cr)
    if ov is None:
        return "ok", "", None
    if ov < TITLE_OVERLAP_MIN:
        return "partial", "title differs from Crossref (word overlap %.2f)" % ov, ov
    return "ok", "", ov


def decide(verdicts):
    reasons = [r for v, r in verdicts if v != "ok" and r]
    if any(v == "mismatch" for v, _ in verdicts):
        return "MISMATCH", reasons
    if any(v == "partial" for v, _ in verdicts):
        return "PARTIAL", reasons
    return "MATCH", reasons


# ------------------------------------------------------------------ network
def crossref_work_url(doi):
    return CROSSREF_WORK_PREFIX + urllib.parse.quote(doi, safe="/")


def crossref_query_url(title):
    t = re.sub(r"\s+", " ", title or "").strip()[:MAX_QUERY_TITLE_CHARS].strip()
    return CROSSREF_QUERY_PREFIX + urllib.parse.quote_plus(t) + CROSSREF_QUERY_SUFFIX


def _assert_allowed_url(url):
    if url.startswith(CROSSREF_WORK_PREFIX) and "?" not in url and len(url) > len(CROSSREF_WORK_PREFIX):
        return
    if url.startswith(CROSSREF_QUERY_PREFIX) and url.endswith(CROSSREF_QUERY_SUFFIX):
        q = url[len(CROSSREF_QUERY_PREFIX):-len(CROSSREF_QUERY_SUFFIX)]
        if "&" not in q and len(urllib.parse.unquote_plus(q)) <= MAX_QUERY_TITLE_CHARS:
            return
    raise ValueError("refusing a URL outside the Crossref allow-list: %r" % url[:120])


class RateLimiter(object):
    """At most one request per min_interval seconds (min_interval is never below 1.0)."""

    def __init__(self, min_interval=MIN_INTERVAL_S, clock=None, sleeper=None):
        self.min_interval = max(float(min_interval), MIN_INTERVAL_S)
        self.clock = clock or time.monotonic
        self.sleeper = sleeper or time.sleep
        self._last = None

    def wait(self):
        now = self.clock()
        if self._last is not None:
            gap = self._last + self.min_interval - now
            if gap > 0:
                self.sleeper(gap)
                now = self.clock()
        self._last = now


def _urllib_opener(url, headers, timeout):
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        resp = urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        try:
            body = e.read()
        except Exception:
            body = b""
        return e.code, body
    try:
        body = resp.read()
        enc = (resp.headers.get("Content-Encoding") or "").lower()
        code = resp.getcode()
    finally:
        resp.close()
    if enc == "gzip":
        try:
            body = gzip.decompress(body)
        except (OSError, EOFError) as e:
            raise ConnectionError("bad gzip body: %s" % e)
    return code, body


class HttpFetcher(object):
    """GET with the fixed User-Agent, <= 1 request/s, a timeout, <= 2 retries on timeouts / 5xx / 429."""
    RETRY_EXC = (OSError, http.client.HTTPException, EOFError)

    def __init__(self, opener=None, limiter=None, timeout=DEFAULT_TIMEOUT_S, retries=MAX_RETRIES, sleeper=None):
        self.opener = opener or _urllib_opener
        self.limiter = limiter or RateLimiter(MIN_INTERVAL_S)
        self.timeout = float(timeout)
        self.retries = max(0, min(int(retries), MAX_RETRIES))
        self.sleeper = sleeper or time.sleep
        self.headers = {"User-Agent": USER_AGENT, "Accept": "application/json", "Accept-Encoding": "gzip"}
        self.n_requests = 0

    def __call__(self, url):
        _assert_allowed_url(url)
        attempts = 0
        status = None
        error = None
        while attempts <= self.retries:
            if attempts:
                self.sleeper(BACKOFF_S * attempts)
            attempts += 1
            self.limiter.wait()
            self.n_requests += 1
            try:
                status, body = self.opener(url, dict(self.headers), self.timeout)
            except self.RETRY_EXC as e:
                status, error = None, "%s: %s" % (e.__class__.__name__, str(e)[:160])
                continue
            if status == 200:
                return FetchResult(200, body, None, attempts)
            if status == 404:
                return FetchResult(404, None, None, attempts)
            error = "HTTP %s" % status
            if status == 429 or (isinstance(status, int) and 500 <= status <= 599):
                continue
            return FetchResult(status, None, error, attempts)
        return FetchResult(status, None, error or "request failed", attempts)


def lookup_doi(doi, fetcher):
    r = fetcher(crossref_work_url(doi))
    out = {"http": r.status, "attempts": r.attempts}
    if r.status == 404:
        out["kind"] = "not_found"
        return out
    if r.status != 200 or not r.body:
        out["kind"] = "net_error"
        out["error"] = r.error or ("HTTP %s with an empty body" % r.status)
        return out
    try:
        obj = json.loads(r.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as e:
        out["kind"] = "net_error"
        out["error"] = "Crossref reply is not JSON (%s)" % e.__class__.__name__
        return out
    msg = obj.get("message") if isinstance(obj, dict) else None
    if not isinstance(msg, dict):
        out["kind"] = "net_error"
        out["error"] = "unexpected Crossref reply (no message object)"
        return out
    out["kind"] = "found"
    out["msg"] = msg
    return out


def search_candidates(title, fetcher):
    """Up to 3 Crossref title-search hits, as text only.  Returns (candidates, error)."""
    r = fetcher(crossref_query_url(title))
    if r.status != 200 or not r.body:
        return [], (r.error or "HTTP %s" % r.status)
    try:
        items = json.loads(r.body.decode("utf-8"))["message"]["items"]
        items = list(items)[:MAX_CANDIDATES]
    except (ValueError, KeyError, TypeError, UnicodeDecodeError) as e:
        return [], "unexpected Crossref reply (%s)" % e.__class__.__name__
    out = []
    for it in items:
        if not isinstance(it, dict):
            continue
        s = crossref_summary(it)
        ys = s["years"]
        out.append({"doi": s["doi"], "first_author": s["first_author_family"],
                    "year": ys.get("issued") or (min(ys.values()) if ys else None), "title": s["title"][:200],
                    "container_title": s["container_title"], "score": it.get("score"),
                    "title_overlap": title_overlap(title, s["title"])})
    return out, None


# ------------------------------------------------------------------ checks
def _new_row(slug):
    return {"slug": slug, "path": None, "status": None, "reasons": [], "notes": [], "slug_author": None,
            "slug_year": None, "slug_suffix": None, "card_doi": None, "doi_source": None, "extra_dois": [],
            "card_title_en": None, "crossref": None, "title_overlap": None, "candidates": [], "lookup": None,
            "requests": 0, "tool_version": VERSION}


def _agency_hint(doi):
    prefix = doi.split("/", 1)[0]
    if prefix in DATACITE_PREFIXES:
        return (" -- prefix %s is %s (DataCite), which Crossref does not hold; this is not evidence of a "
                "fake DOI" % (prefix, DATACITE_PREFIXES[prefix]))
    return " -- it may be registered with another agency (e.g. DataCite); doi.org could not be checked here"


def _lookup_brief(lk):
    return dict((k, v) for k, v in lk.items() if k != "msg")


def _apply_lookup(row, lk, doi):
    """Record a Crossref lookup on the row.  Returns the Crossref message, or None (status already set)."""
    row["lookup"] = _lookup_brief(lk)
    if lk["kind"] == "found":
        row["crossref"] = crossref_summary(lk["msg"])
        return lk["msg"]
    if lk["kind"] == "not_found":
        row["status"] = "NOT_FOUND"
        row["reasons"].append("Crossref 404: DOI not found in Crossref" + _agency_hint(doi))
    else:
        row["status"] = "NET_ERROR"
        row["reasons"].append("network error: %s" % lk.get("error"))
    return None


def _label_hint(meta):
    return (" (card says: %s)" % meta["label_value"][:60]) if meta.get("label_value") else ""


def _check_card(row, slug, text, fetcher):
    meta = extract_card_meta(text)
    row["card_doi"] = meta["doi"]
    row["doi_source"] = meta["doi_source"]
    row["extra_dois"] = meta["extra_dois"]
    row["card_title_en"] = meta["title_en"]
    row["notes"].extend(meta["notes"])
    if slug.startswith("_"):
        row["notes"].append("template file, not a paper card")
    if "__" in slug:
        row["notes"].append("companion file (e.g. a seminar script), not a paper card")
    if meta["meta_slug"] and meta["meta_slug"] != slug and not meta["meta_slug"].startswith("<"):
        row["notes"].append("metadata line says slug `%s` (file name differs)" % meta["meta_slug"])
    ps = parse_slug(slug)
    if ps is None:
        row["status"] = "SLUG_UNPARSED"
        row["reasons"].append("slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared")
        if meta["malformed"]:
            row["reasons"].append("card DOI is malformed: %r" % meta["malformed"])
        elif meta["doi"]:
            lk = lookup_doi(meta["doi"], fetcher)
            row["lookup"] = _lookup_brief(lk)
            if lk["kind"] == "found":
                row["crossref"] = crossref_summary(lk["msg"])
                row["reasons"].append("DOI lookup: found in Crossref")
            elif lk["kind"] == "not_found":
                row["reasons"].append("DOI lookup: not found in Crossref (404)" + _agency_hint(meta["doi"]))
            else:
                row["reasons"].append("DOI lookup: network error (%s)" % lk.get("error"))
        else:
            row["reasons"].append("no DOI on card" + _label_hint(meta))
        return
    row["slug_author"], row["slug_year"], row["slug_suffix"] = ps["author"], ps["year"], ps["suffix"]
    if meta["malformed"]:
        row["status"] = "MALFORMED_DOI"
        row["reasons"].append("card DOI is malformed: %r" % meta["malformed"])
        return
    if not meta["doi"]:
        row["status"] = "NO_DOI"
        row["reasons"].append("no DOI on card" + _label_hint(meta))
        if meta["title_en"]:
            cands, err = search_candidates(meta["title_en"], fetcher)
            row["candidates"] = cands
            if err:
                row["notes"].append("candidate search failed: %s" % err)
            else:
                row["notes"].append("candidates = Crossref title search (unverified, text only; nothing was "
                                    "written into the card)")
        else:
            row["notes"].append("no clear English title on the card; candidate search not run")
        return
    msg = _apply_lookup(row, lookup_doi(meta["doi"], fetcher), meta["doi"])
    if msg is None:
        return
    verdicts = [compare_author(ps["author"], msg), compare_year(ps["year"], msg)]
    if meta["title_en"]:
        tv, tr, ov = compare_title(meta["title_en"], msg)
        row["title_overlap"] = ov
        verdicts.append((tv, tr))
    row["status"], reasons = decide(verdicts)
    row["reasons"].extend(reasons)
    crdoi = row["crossref"]["doi"]
    if crdoi and crdoi != meta["doi"]:
        row["notes"].append("Crossref returned DOI %s for the card DOI %s" % (crdoi, meta["doi"]))


def check_card(slug, text, fetcher):
    """Check one card.  Read-only: returns a report row and never changes the card."""
    row = _new_row(slug)
    n0 = getattr(fetcher, "n_requests", None)
    try:
        _check_card(row, slug, text, fetcher)
    finally:
        n1 = getattr(fetcher, "n_requests", None)
        if n0 is not None and n1 is not None:
            row["requests"] = n1 - n0
    return row


def check_doi_cli(doi_raw, fetcher, first_author=None, year=None, title=None):
    row = _new_row(None)
    row["input_doi"] = doi_raw
    doi, problem = normalize_doi(doi_raw)
    if doi is None:
        row["status"] = "MALFORMED_DOI"
        row["reasons"].append(problem)
        return row
    row["card_doi"] = doi
    msg = _apply_lookup(row, lookup_doi(doi, fetcher), doi)
    if msg is None:
        return row
    verdicts = []
    if first_author:
        verdicts.append(compare_author(first_author, msg))
    else:
        verdicts.append(("partial", "first author not given (--first-author); not checked"))
    y = None
    if year is not None and str(year).strip():
        try:
            y = int(str(year).strip())
        except ValueError:
            verdicts.append(("partial", "year %r is not a number; not checked" % year))
    else:
        verdicts.append(("partial", "year not given (--year); not checked"))
    if y is not None:
        verdicts.append(compare_year(y, msg))
    if title:
        tv, tr, ov = compare_title(title, msg)
        row["title_overlap"] = ov
        verdicts.append((tv, tr))
    row["status"], reasons = decide(verdicts)
    row["reasons"].extend(reasons)
    return row


# ------------------------------------------------------------------ report
def summarize(rows):
    counts = collections.OrderedDict((s, 0) for s in STATUSES)
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return {"counts": counts, "n_rows": len(rows), "n_pass": counts.get("MATCH", 0),
            "pass_rule": "only MATCH is a pass; NET_ERROR is never counted as a pass"}


def build_report(rows, meta):
    rep = collections.OrderedDict()
    rep["tool"] = "ref_check.py"
    rep["version"] = VERSION
    for k, v in meta.items():
        rep[k] = v
    s = summarize(rows)
    rep["counts"] = s["counts"]
    rep["n_rows"] = s["n_rows"]
    rep["n_pass"] = s["n_pass"]
    rep["pass_rule"] = s["pass_rule"]
    rep["rows"] = rows
    return rep


def _md_cell(s, n=None):
    s = re.sub(r"\s+", " ", u"%s" % ("" if s is None else s)).strip()
    if n and len(s) > n:
        s = s[:n - 1] + u"…"
    return s.replace("|", "\\|")


def _cr_cell(row):
    c = row.get("crossref")
    if not c:
        return u"— (candidates below)" if row.get("candidates") else u"—"
    ys = c.get("years") or {}
    yt = ", ".join("%s %s" % (_YEAR_SHORT.get(k, k), v) for k, v in ys.items()) or "no year"
    return "%s / %s / %s (%s)" % (c.get("first_author_family") or "?", yt, c.get("title") or "?",
                                  c.get("container_title") or "?")


# PARTIAL rows: reasons that only concern the name form or a one-year shift are listed after the rest
_PARTIAL_LATER = (("split across", 1), ("only part of", 1), ("joins the first two", 1), (u"year \u00b11", 2))


def _partial_rank(row):
    """0 = look first (title, missing authors / year, author not first); 1 = name form; 2 = year off by one."""
    if row.get("status") != "PARTIAL":
        return 0
    ranks = []
    for reason in row.get("reasons") or []:
        rank = 0
        for marker, value in _PARTIAL_LATER:
            if marker in reason:
                rank = value
                break
        ranks.append(rank)
    return min(ranks) if ranks else 0


def render_md(rep):
    L = []
    counts = rep.get("counts") or {}
    rows = rep.get("rows") or []
    net = rep.get("network") or {}
    L.append("# litdb reference-existence check (Crossref, local)")
    L.append("")
    L.append("- generated: %s (UTC) by ref_check.py %s" % (rep.get("generated_utc", "?"), rep.get("version", "?")))
    if rep.get("mode") == "litdb-cards":
        L.append("- cards: `%s` at commit `%s`; %s listed, %s selected, %s rows; complete: %s"
                 % (rep.get("litdb_ref"), rep.get("litdb_commit"), rep.get("n_cards_listed"),
                    rep.get("n_cards_selected"), rep.get("n_rows"), rep.get("complete")))
    if net:
        L.append(u"- network: only %s; User-Agent `%s`; ≥ %.1f s between requests; timeout %s s; at most %s "
                 u"retries (timeouts / 5xx / 429); requests this run %s, total over all rows %s"
                 % (", ".join(net.get("hosts", [])), net.get("user_agent"), net.get("min_interval_s", 0),
                    net.get("timeout_s"), net.get("max_retries"), net.get("requests_this_run"),
                    net.get("requests_total")))
    L.append("- cards were read with `git show` (read-only); nothing was written into any card.")
    L.append("")
    L.append("## Counts")
    L.append("")
    L.append("| status | n |")
    L.append("|---|---|")
    for s in STATUSES:
        L.append("| %s | %d |" % (s, counts.get(s, 0)))
    L.append("")
    L.append("Pass = MATCH only (%s of %s). NET_ERROR is never counted as a pass."
             % (rep.get("n_pass"), rep.get("n_rows")))
    L.append("")
    L.append("## How to read")
    L.append("")
    L.append("- **MISMATCH**: the DOI exists in Crossref, but its first author or year disagrees with the card slug.")
    L.append("- **NOT_FOUND**: Crossref answered 404. Not proof of a fake DOI: DOIs registered with another agency "
             "(DataCite: Zenodo, arXiv, figshare ...) are not in Crossref, and doi.org could not be checked here.")
    L.append(u"- **PARTIAL**: the DOI exists; see the reason (year ±1, part of a compound name, author not "
             u"first, title wording ...).")
    L.append("- **NO_DOI**: the card has no DOI. Candidates are Crossref title-search hits: unverified, text only, "
             "nothing was filled into any card.")
    L.append("- **SLUG_UNPARSED**: the file name does not follow <firstauthor><year>[letter]_<topic>; its DOI (if any) "
             "was still looked up, but author/year were not compared.")
    L.append("")
    order = dict((s, i) for i, s in enumerate(REPORT_ORDER))
    bad = sorted([r for r in rows if r.get("status") != "MATCH"],
                 key=lambda r: (order.get(r.get("status"), 99), _partial_rank(r), r.get("slug") or ""))
    L.append("## Non-MATCH rows (%d)" % len(bad))
    L.append("")
    L.append("| # | status | slug | card DOI | Crossref first author / year / title | reason |")
    L.append("|---|---|---|---|---|---|")
    for i, r in enumerate(bad, 1):
        reason = "; ".join(list(r.get("reasons") or []) + ["note: " + n for n in (r.get("notes") or [])])
        L.append("| %d | %s | %s | %s | %s | %s |"
                 % (i, r.get("status"), _md_cell(r.get("slug")), _md_cell(r.get("card_doi") or u"—"),
                    _md_cell(_cr_cell(r), 200), _md_cell(reason, 420)))
    cand_rows = [r for r in bad if r.get("candidates")]
    if cand_rows:
        L.append("")
        L.append("## NO_DOI candidates (Crossref title search; unverified, text only)")
        for r in cand_rows:
            L.append("")
            L.append("- **%s** -- card title: %s" % (_md_cell(r.get("slug")), _md_cell(r.get("card_title_en"), 200)))
            for c in r["candidates"]:
                ov = c.get("title_overlap")
                L.append("  - %s; %s %s; %s (%s); Crossref score %s; title overlap %s"
                         % (_md_cell(c.get("doi")), _md_cell(c.get("first_author") or "?"), c.get("year") or "?",
                            _md_cell(c.get("title"), 160), _md_cell(c.get("container_title"), 80),
                            c.get("score"), ("%.2f" % ov) if isinstance(ov, float) else "n/a"))
    return "\n".join(L) + "\n"


def write_outputs(rep, out_json, out_md):
    if out_json:
        with open(out_json, "w", encoding="utf-8") as fh:
            json.dump(rep, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
    if out_md:
        with open(out_md, "w", encoding="utf-8") as fh:
            fh.write(render_md(rep))


def utcnow():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def network_meta(fetcher, rows=None):
    lim = getattr(fetcher, "limiter", None)
    return {"hosts": ["api.crossref.org"],
            "endpoints": [CROSSREF_WORK_PREFIX + "<doi>",
                          CROSSREF_QUERY_PREFIX + "<short public title>" + CROSSREF_QUERY_SUFFIX],
            "user_agent": USER_AGENT, "min_interval_s": getattr(lim, "min_interval", MIN_INTERVAL_S),
            "timeout_s": getattr(fetcher, "timeout", None), "max_retries": getattr(fetcher, "retries", None),
            "requests_this_run": getattr(fetcher, "n_requests", None),
            "requests_total": (sum(int(r.get("requests") or 0) for r in rows) if rows is not None else
                               getattr(fetcher, "n_requests", None))}


# ------------------------------------------------------------------ git (read-only)
def _git_env():
    env = dict(os.environ)
    for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(k, None)
    return env


def _git(repo, args, timeout=120):
    p = subprocess.run(["git", "-C", repo] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       env=_git_env(), timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(args[:2]), p.stderr.decode("utf-8", "replace")[:300]))
    return p.stdout


def resolve_ref(repo, ref):
    return _git(repo, ["show", "-s", "--format=%H", ref]).decode("ascii", "replace").strip()


def list_cards(repo, sha):
    out = _git(repo, ["ls-tree", "-z", sha, CARD_DIR, "--name-only"]).decode("utf-8", "replace")
    return sorted(n for n in out.split("\0") if n.endswith(".md"))


def read_card(repo, sha, path):
    return _git(repo, ["show", "%s:%s" % (sha, path)]).decode("utf-8", "replace")


def _slug_of(path):
    return path.rsplit("/", 1)[-1][:-3]


def _select_paths(paths, limit, only):
    if only:
        want = set(only)
        paths = [p for p in paths if _slug_of(p) in want]
    if limit is not None:
        paths = paths[:max(0, limit)]
    return paths


def run_cards(repo, ref, fetcher, limit=None, only=None, checkpoint=None, max_seconds=None,
              retry_net_errors=False, log=None):
    t0 = time.time()
    sha = resolve_ref(repo, ref)
    all_paths = list_cards(repo, sha)
    paths = _select_paths(all_paths, limit, only)
    done = {}
    if checkpoint and os.path.exists(checkpoint):
        with open(checkpoint, "r", encoding="utf-8") as fh:
            for ln in fh:
                ln = ln.strip()
                if not ln:
                    continue
                obj = json.loads(ln)
                if "_header" in obj:
                    if obj["_header"].get("sha") != sha:
                        raise RuntimeError("checkpoint was made at %s, not %s; refusing to mix"
                                           % (obj["_header"].get("sha"), sha))
                    continue
                done[obj["path"]] = obj
        if retry_net_errors:
            for k in [k for k, v in done.items() if v.get("status") == "NET_ERROR"]:
                del done[k]
    ck = None
    if checkpoint:
        fresh = not os.path.exists(checkpoint)
        ck = open(checkpoint, "a", encoding="utf-8")
        if fresh:
            ck.write(json.dumps({"_header": {"sha": sha, "ref": ref, "tool_version": VERSION}}) + "\n")
            ck.flush()
    rows = []
    stopped = False
    n_new = 0
    try:
        for path in paths:
            if path in done:
                rows.append(done[path])
                continue
            if max_seconds is not None and time.time() - t0 > max_seconds:
                stopped = True
                break
            slug = _slug_of(path)
            text = read_card(repo, sha, path)
            try:
                row = check_card(slug, text, fetcher)
            except Exception as e:  # a tool bug must be visible and is never a pass
                row = _new_row(slug)
                row["status"] = "NET_ERROR"
                row["reasons"].append("TOOL ERROR (not a network problem): %s: %s"
                                      % (e.__class__.__name__, str(e)[:200]))
            row["path"] = path
            rows.append(row)
            n_new += 1
            if ck:
                ck.write(json.dumps(row, ensure_ascii=False) + "\n")
                ck.flush()
            if log and n_new % 25 == 0:
                log("[%d/%d] %.0f s, requests %d, last %s %s"
                    % (len(rows), len(paths), time.time() - t0, getattr(fetcher, "n_requests", -1),
                       row["status"], slug))
    finally:
        if ck:
            ck.close()
    meta = collections.OrderedDict()
    meta["mode"] = "litdb-cards"
    meta["generated_utc"] = utcnow()
    meta["litdb_ref"] = ref
    meta["litdb_commit"] = sha
    meta["repo"] = repo
    meta["n_cards_listed"] = len(all_paths)
    meta["n_cards_selected"] = len(paths)
    meta["limit"] = limit
    meta["only"] = only
    meta["complete"] = (not stopped) and len(rows) == len(paths)
    meta["elapsed_s_this_run"] = round(time.time() - t0, 1)
    meta["network"] = network_meta(fetcher, rows)
    return rows, meta


def parse_only_rows(repo, ref, limit=None, only=None):
    sha = resolve_ref(repo, ref)
    rows = []
    for p in _select_paths(list_cards(repo, sha), limit, only):
        slug = _slug_of(p)
        meta = extract_card_meta(read_card(repo, sha, p))
        rows.append({"slug": slug, "path": p, "slug_parsed": parse_slug(slug) is not None,
                     "card_doi": meta["doi"], "doi_source": meta["doi_source"], "malformed": meta["malformed"],
                     "label_value": meta["label_value"], "extra_dois": meta["extra_dois"],
                     "title_en": meta["title_en"], "meta_slug": meta["meta_slug"], "notes": meta["notes"]})
    return rows, sha


def print_parse_summary(rows, sha):
    c = collections.Counter()
    for r in rows:
        c["slug_parsed" if r["slug_parsed"] else "slug_unparsed"] += 1
        c["doi_" + (r["doi_source"] or ("malformed" if r["malformed"] else "none"))] += 1
        c["title_en"] += bool(r["title_en"])
        c["notes"] += bool(r["notes"])
    print("parse-only at %s: %d cards; %s" % (sha, len(rows), ", ".join("%s %d" % kv for kv in sorted(c.items()))))
    for r in rows:
        if r["malformed"]:
            print("  MALFORMED %s: %r" % (r["slug"], r["malformed"]))
    for r in rows:
        for n in r["notes"]:
            print("  note %s: %s" % (r["slug"], n))
# --- IMPLEMENTATION END ---

# --- SELFTEST BEGIN ---
# Offline selftest: canned Crossref JSON, injected fetch / clock / sleep.  No network, no git.
_T_TITLE = "Compaction Of Bimodal Cathode Powders Under Uniaxial Pressure"
_T_W = "https://api.crossref.org/works/"


class _FakeFetcher(object):
    """Stands in for HttpFetcher: url -> (status, body, error).  Records every URL asked for."""

    def __init__(self, table=None, default=None):
        self.table = dict(table or {})
        self.default = default if default is not None else (404, None, None)
        self.calls = []

    def __call__(self, url):
        self.calls.append(url)
        status, body, error = self.table.get(url, self.default)
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode("utf-8")
        return FetchResult(status, body, error, 1)


def _t_au(family, given="A.", seq="additional", name=None):
    if name is not None:
        return {"name": name, "sequence": seq}
    return {"family": family, "given": given, "sequence": seq}


def _t_cr(authors, issued=None, pprint=None, ponline=None, title=_T_TITLE, container="J. Test.",
          doi="10.1000/abc", editors=None):
    m = {"DOI": doi, "type": "journal-article", "title": [title], "container-title": [container]}
    if authors is not None:
        m["author"] = authors
    if editors is not None:
        m["editor"] = editors
    for key, y in (("issued", issued), ("published-print", pprint), ("published-online", ponline)):
        if y is not None:
            m[key] = {"date-parts": [[y, 5, 1]]}
    return {"status": "ok", "message-type": "work", "message": m}


def _t_card(slug, doi_field, title=_T_TITLE, nl="\n", pre=None, meta_lines=None):
    lines = ["<!-- digest test card -->"]
    lines.extend(pre or [])
    lines.extend(["# " + title + u" — Someone et al. (J. Test 2020)", ""])
    if meta_lines is not None:
        lines.extend(meta_lines)
    else:
        lines.append("> slug `" + slug + u"` · DOI " + doi_field + u" · type `exp` · digested `2026-01-01`")
    lines.extend(["", "## 1. summary", "SECRET_BODY_MARKER this card body must never be sent anywhere.", ""])
    return nl.join(lines)


def _t_ok(table, slug, doi_field="`10.1000/abc`", **kw):
    f = _FakeFetcher(table)
    return check_card(slug, _t_card(slug, doi_field, **kw), f), f


def _eq(got, want, what):
    if got != want:
        raise AssertionError("%s: expected %r, got %r" % (what, want, got))


def _true(cond, what):
    if not cond:
        raise AssertionError(what)


def _has(texts, sub, what="reasons"):
    joined = " | ".join(texts)
    if sub.lower() not in joined.lower():
        raise AssertionError("%s: %r not in %r" % (what, sub, joined))


_TESTS = []


def _test(fn):
    _TESTS.append(fn)
    return fn


@_test
def t01_exact_match():
    url = _T_W + "10.1000/abc"
    row, f = _t_ok({url: (200, _t_cr([_t_au("Smith", seq="first"), _t_au("Lee")], issued=2020), None)},
                   "smith2020_powder_compaction")
    _eq(row["status"], "MATCH", "status")
    _eq(f.calls, [url], "requests")
    _eq(row["card_doi"], "10.1000/abc", "card DOI")
    _eq(row["crossref"]["first_author_family"], "Smith", "Crossref first author")
    _eq((row["slug_author"], row["slug_year"]), ("smith", 2020), "slug parse")


@_test
def t02_diacritics():
    _eq(norm_name(u"Müller"), "muller", "norm Mueller")
    for slug_author, family in (("muller", u"Müller"), ("mueller", u"Müller"),
                                ("mueller", u"Müller"), ("sorensen", u"Sørensen"),
                                ("nunez", u"Núñez")):
        slug = slug_author + "2019_x_topic"
        row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([_t_au(family, seq="first")], issued=2019), None)}, slug)
        _eq(row["status"], "MATCH", "%s vs %r" % (slug_author, family))


@_test
def t03_compound_surname():
    _eq(norm_name("van der Waals"), "vanderwaals", "norm compound")
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([_t_au("van der Waals", seq="first")], issued=2018), None)},
                   "vanderwaals2018_gas_equation")
    _eq(row["status"], "MATCH", "van der Waals")
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([_t_au(u"García-López", seq="first")], issued=2021), None)},
                   "garcia2021_topic")
    _eq(row["status"], "PARTIAL", "Garcia-Lopez vs garcia")
    _has(row["reasons"], "part of")


@_test
def t04_letter_suffix():
    ps = parse_slug("kim2025a_dry_electrode")
    _eq((ps["author"], ps["year"], ps["suffix"]), ("kim", 2025, "a"), "parse kim2025a")
    _eq(parse_slug("lee2024_topic")["suffix"], "", "no suffix")
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([_t_au("Kim", seq="first")], issued=2025), None)},
                   "kim2025a_dry_electrode")
    _eq(row["status"], "MATCH", "status")


@_test
def t05_year_plus_minus_one():
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([_t_au("Smith", seq="first")], issued=2022, pprint=2022,
                                                       ponline=2022), None)}, "smith2021_topic")
    _eq(row["status"], "PARTIAL", "year +1")
    _has(row["reasons"], u"±1")
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([_t_au("Smith", seq="first")], issued=2021, pprint=2022,
                                                       ponline=2021), None)}, "smith2022_topic")
    _eq(row["status"], "MATCH", "print year counts")
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([_t_au("Smith", seq="first")], issued=2018), None)},
                   "smith2020_topic")
    _eq(row["status"], "MISMATCH", "year -2")
    _has(row["reasons"], "year")


@_test
def t06_wrong_first_author():
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([_t_au("Jones", seq="first"), _t_au("Lee")], issued=2020), None)},
                   "smith2020_topic")
    _eq(row["status"], "MISMATCH", "status")
    _has(row["reasons"], "first author")


@_test
def t07_author_present_not_first():
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([_t_au("Jones", seq="first"), _t_au("Lee"), _t_au("Smith")],
                                                       issued=2020), None)}, "smith2020_topic")
    _eq(row["status"], "PARTIAL", "status")
    _has(row["reasons"], "not first")


@_test
def t08_not_found_404():
    row, f = _t_ok({_T_W + "10.1000/abc": (404, None, None)}, "smith2020_topic")
    _eq(row["status"], "NOT_FOUND", "status")
    _eq(len(f.calls), 1, "one request")
    row, _ = _t_ok({_T_W + "10.5281/zenodo.123": (404, None, None)}, "smith2020_topic", "`10.5281/zenodo.123`")
    _eq(row["status"], "NOT_FOUND", "zenodo status")
    _has(row["reasons"], "Zenodo")


@_test
def t09_malformed_doi():
    for field in ("`10.12/abc`", u"`10.1016/j.jpowsour.2025…`", "`10.1016/j.jpowsour.2025...`", "`10.1016`"):
        row, f = _t_ok({}, "smith2020_topic", field)
        _eq(row["status"], "MALFORMED_DOI", field)
        _eq(f.calls, [], "no request for " + field)
    for raw in ("10.1016", "10.1016/", "not a doi", "10.12/abc", "", "10.1016/j.x..."):
        _eq(normalize_doi(raw)[0], None, "normalize %r" % raw)
    f = _FakeFetcher()
    row = check_doi_cli("10.12/abc", f)
    _eq(row["status"], "MALFORMED_DOI", "cli malformed")
    _eq(f.calls, [], "cli no request")


@_test
def t10_wrapped_doi():
    for field, want in (("(`10.1000/ABC.123`).", "10.1000/abc.123"),
                        ("[10.1000/x.y](https://doi.org/10.1000/x.y).", "10.1000/x.y"),
                        ("`10.1016/S0045-7825(99)00338-2`.", "10.1016/s0045-7825(99)00338-2"),
                        ("(10.1021/acs.jpca.5c07061).", "10.1021/acs.jpca.5c07061"),
                        ("10.1000/abc;", "10.1000/abc")):
        _eq(extract_card_meta(_t_card("smith2020_topic", field))["doi"], want, "card field " + field)
    for raw, want in (("`10.1000/ABC.123`.", "10.1000/abc.123"), ("(10.1000/x)", "10.1000/x"),
                      ("10.1000/x|", "10.1000/x"),
                      ("10.1016/S0045-7825(99)00338-2", "10.1016/s0045-7825(99)00338-2")):
        _eq(normalize_doi(raw)[0], want, "normalize " + raw)
    _eq(crossref_work_url("10.1016/s0045-7825(99)00338-2"), _T_W + "10.1016/s0045-7825%2899%2900338-2",
        "URL encoding")


@_test
def t11_prefix_and_uppercase():
    for raw in ("https://doi.org/10.1002/ANIE.202213228", "http://dx.doi.org/10.1002/anie.202213228",
                "doi:10.1002/ANIE.202213228", " DOI: 10.1002/anie.202213228 ", "doi.org/10.1002/Anie.202213228"):
        _eq(normalize_doi(raw)[0], "10.1002/anie.202213228", "normalize " + raw)
    _eq(extract_card_meta(_t_card("zuo2022_topic", "https://doi.org/10.1002/ANIE.202213228"))["doi"],
        "10.1002/anie.202213228", "card doi.org URL")
    url = _T_W + "10.1002/anie.202213228"
    f = _FakeFetcher({url: (200, _t_cr([_t_au("Zuo", seq="first")], issued=2022), None)})
    row = check_doi_cli("https://doi.org/10.1002/ANIE.202213228", f, first_author="Zuo", year=2022)
    _eq(row["status"], "MATCH", "cli status")
    _eq(f.calls, [url], "cli request")


@_test
def t12_crlf():
    text = _t_card("smith2020_topic", "`10.1000/abc`", nl="\r\n")
    meta = extract_card_meta(text)
    _eq(meta["doi"], "10.1000/abc", "doi")
    _eq(meta["title_en"], _T_TITLE, "title without CR")
    f = _FakeFetcher({_T_W + "10.1000/abc": (200, _t_cr([_t_au("Smith", seq="first")], issued=2020), None)})
    _eq(check_card("smith2020_topic", text, f)["status"], "MATCH", "status")


@_test
def t13_two_dois():
    field = u"`10.1002/anie.202213228` (독일판 `10.1002/ange.202213228`)"
    url = _T_W + "10.1002/anie.202213228"
    row, f = _t_ok({url: (200, _t_cr([_t_au("Smith", seq="first")], issued=2020), None)}, "smith2020_topic", field)
    _eq(row["card_doi"], "10.1002/anie.202213228", "first DOI")
    _true("10.1002/ange.202213228" in row["extra_dois"], "second DOI kept as extra")
    _eq(f.calls, [url], "only the first DOI is checked")
    _eq(row["status"], "MATCH", "status")


@_test
def t14_no_doi_candidates_only():
    q = crossref_query_url(_T_TITLE)
    _eq(q, "https://api.crossref.org/works?query.bibliographic="
           "Compaction+Of+Bimodal+Cathode+Powders+Under+Uniaxial+Pressure&rows=3", "query URL")
    items = [{"DOI": "10.1000/cand%d" % i, "title": ["Candidate %d" % i], "container-title": ["J"],
              "author": [{"family": "Fam%d" % i, "given": "G", "sequence": "first"}],
              "issued": {"date-parts": [[2020]]}, "score": 50 - i} for i in range(4)]
    text = _t_card("smith2020_topic", u"`[미확인]`")
    f = _FakeFetcher({q: (200, {"status": "ok", "message": {"items": items}}, None)})
    row = check_card("smith2020_topic", text, f)
    _eq(row["status"], "NO_DOI", "status")
    _eq(row["card_doi"], None, "nothing filled in")
    _eq(len(row["candidates"]), 3, "at most 3 candidates")
    _eq(row["candidates"][0]["doi"], "10.1000/cand0", "candidate DOI shown as text")
    _eq(f.calls, [q], "only the title query was sent")
    _true(all("SECRET_BODY_MARKER" not in u for u in f.calls), "card body never sent")
    f2 = _FakeFetcher()
    row2 = check_card("smith2020_topic", _t_card("smith2020_topic", "`n/a`",
                                                 title=u"한국어 카드 제목"), f2)
    _eq(row2["status"], "NO_DOI", "korean title status")
    _eq(f2.calls, [], "no query without an English title")
    _has(row2["notes"], "not run", "notes")


@_test
def t15_network_error_not_pass():
    row, _ = _t_ok({_T_W + "10.1000/abc": (None, None, "timeout")}, "smith2020_topic")
    _eq(row["status"], "NET_ERROR", "status")
    s = summarize([row])
    _eq(s["n_pass"], 0, "NET_ERROR is not a pass")
    _eq(s["counts"]["NET_ERROR"], 1, "counted")
    s2 = summarize([dict(row, status="PARTIAL"), dict(row, status="MATCH")])
    _eq(s2["n_pass"], 1, "only MATCH is a pass")


@_test
def t16_http_fetcher_retries():
    clock = [0.0]
    sleeps = []

    def sleeper(d):
        sleeps.append(d)
        clock[0] += d

    def make(seq):
        calls = []

        def opener(url, headers, timeout):
            calls.append((url, dict(headers), timeout))
            clock[0] += 0.1
            item = seq[min(len(calls), len(seq)) - 1]
            if isinstance(item, Exception):
                raise item
            return item
        return opener, calls

    def fetcher(opener, retries=2):
        return HttpFetcher(opener=opener, limiter=RateLimiter(1.0, clock=lambda: clock[0], sleeper=sleeper),
                           retries=retries, sleeper=sleeper)
    url = _T_W + "10.1000/abc"
    op, calls = make([socket.timeout("t"), socket.timeout("t"), (200, b'{"message": {}}')])
    r = fetcher(op)(url)
    _eq((r.status, r.attempts, len(calls)), (200, 3, 3), "two timeouts then success")
    _eq(calls[0][1].get("User-Agent"), "litdb-ref-check/0.1 (research tool)", "User-Agent")
    _eq(calls[0][2], 20.0, "timeout")
    op, calls = make([socket.timeout("t")])
    r = fetcher(op)(url)
    _eq((r.status, r.attempts, len(calls)), (None, 3, 3), "at most 2 retries on timeouts")
    _true(bool(r.error), "error text kept")
    op, calls = make([(503, b"")])
    r = fetcher(op)(url)
    _eq((r.status, r.attempts, len(calls)), (503, 3, 3), "at most 2 retries on 5xx")
    op, calls = make([(404, b"")])
    r = fetcher(op)(url)
    _eq((r.status, r.attempts, len(calls)), (404, 1, 1), "404 is not retried")
    op, calls = make([(400, b"")])
    r = fetcher(op)(url)
    _eq((r.status, r.attempts), (400, 1), "400 is not retried")
    _eq(fetcher(op, retries=9).retries, 2, "retries capped at 2")
    for bad in ("https://doi.org/10.1000/abc", "https://api.openalex.org/works/doi:10.1000/abc",
                "https://api.crossref.org/works?query.bibliographic=x&rows=50"):
        try:
            fetcher(op)(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("URL outside the allow-list was accepted: " + bad)
    op, calls = make([urllib.error.URLError("down")])
    row = check_card("smith2020_topic", _t_card("smith2020_topic", "`10.1000/abc`"), fetcher(op))
    _eq(row["status"], "NET_ERROR", "URLError -> NET_ERROR")
    _eq(len(calls), 3, "URLError retried twice")


@_test
def t17_rate_limit():
    clock = [100.0]
    sleeps = []

    def sleeper(d):
        sleeps.append(d)
        clock[0] += d
    lim = RateLimiter(0.2, clock=lambda: clock[0], sleeper=sleeper)
    _eq(lim.min_interval, 1.0, "interval never below 1 s")
    lim.wait()
    clock[0] += 0.3
    lim.wait()
    _true(len(sleeps) == 1 and abs(sleeps[0] - 0.7) < 1e-9, "slept 0.7 s, got %r" % sleeps)
    clock[0] += 5.0
    lim.wait()
    _eq(len(sleeps), 1, "no sleep after a long gap")
    times = []

    def opener(url, headers, timeout):
        times.append(clock[0])
        return 200, b"{}"
    hf = HttpFetcher(opener=opener, limiter=RateLimiter(1.0, clock=lambda: clock[0], sleeper=sleeper),
                     sleeper=sleeper)
    for _ in range(4):
        hf(_T_W + "10.1000/abc")
    gaps = [b - a for a, b in zip(times, times[1:])]
    _true(len(gaps) == 3 and all(g >= 1.0 - 1e-9 for g in gaps), "request gaps %r" % gaps)


@_test
def t18_comment_doi_not_used():
    pre = ["<!-- raw data: Oxford Research Archive DOI 10.5287/bodleian:wVPOBgJBd (not downloaded) -->"]
    url = _T_W + "10.1021/acsami.1c06706"
    f = _FakeFetcher({url: (200, _t_cr([_t_au("Spencer Jolly", seq="first")], issued=2021), None)})
    row = check_card("spencerjolly2021_li_anode_voiding",
                     _t_card("spencerjolly2021_li_anode_voiding", "`10.1021/acsami.1c06706`", pre=pre), f)
    _eq(row["card_doi"], "10.1021/acsami.1c06706", "card DOI field wins over a DOI in a comment")
    _eq(f.calls, [url], "only the card DOI was looked up")
    _eq(row["status"], "MATCH", "status")
    _true("10.5287/bodleian:wvpobgjbd" in row["extra_dois"], "comment DOI kept as extra")


@_test
def t19_explicit_no_doi_no_fallback():
    meta_lines = [u"> slug `smith2020_topic` · DOI `[미확인]` (PDF DOI not printed) · type `exp`",
                  "", "> related paper: 10.1038/s41586-024-08328-6"]
    text = _t_card("smith2020_topic", None, meta_lines=meta_lines)
    meta = extract_card_meta(text)
    _eq((meta["doi"], meta["malformed"]), (None, None), "explicit no-DOI")
    _true("10.1038/s41586-024-08328-6" in meta["extra_dois"], "other DOI noted")
    q = crossref_query_url(_T_TITLE)
    f = _FakeFetcher({q: (200, {"message": {"items": []}}, None)})
    row = check_card("smith2020_topic", text, f)
    _eq(row["status"], "NO_DOI", "status")
    _true(all("/works/" not in u for u in f.calls), "no DOI lookup")


@_test
def t20_multiline_meta_block():
    meta_lines = [u"> slug `han2025_binder_topic` ·",
                  u"> DOI `10.1002/adma.202506266` · *Adv. Mater.* **2025, 37, 2506266** ·",
                  "> type `exp`"]
    meta = extract_card_meta(_t_card("han2025_binder_topic", None, meta_lines=meta_lines))
    _eq((meta["doi"], meta["doi_source"]), ("10.1002/adma.202506266", "meta"), "multi-line metadata block")


@_test
def t21_no_meta_header_fallback():
    text = (u"# Hollmann 2025 — TabPFN 소데이터 (Nature)\n\n"
            u"(2025-01-08), DOI 10.1038/s41586-024-08328-6.  Open access.\n")
    meta = extract_card_meta(text)
    _eq((meta["doi"], meta["doi_source"]), ("10.1038/s41586-024-08328-6", "header"), "header fallback")


@_test
def t22_given_family_swapped():
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([{"family": "Wei", "given": "Zhang", "sequence": "first"}],
                                                       issued=2020), None)}, "zhang2020_topic")
    _eq(row["status"], "PARTIAL", "status")
    _has(row["reasons"], "given name")


@_test
def t23_two_author_slug_key():
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([_t_au("Thornton", seq="first"), _t_au("Yin")], issued=1991),
                                           None)}, "thorntonyin1991_oblique_impact")
    _eq(row["status"], "PARTIAL", "status")
    _has(row["reasons"], "first two authors")


@_test
def t24_no_authors_or_editor():
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr(None, issued=2020), None)}, "smith2020_topic")
    _eq(row["status"], "PARTIAL", "no authors")
    _has(row["reasons"], "no author")
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr(None, issued=2020, editors=[_t_au("Smith")]), None)},
                   "smith2020_topic")
    _eq(row["status"], "PARTIAL", "editor only")
    _has(row["reasons"], "editor")


@_test
def t25_no_year_in_crossref():
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([_t_au("Smith", seq="first")]), None)}, "smith2020_topic")
    _eq(row["status"], "PARTIAL", "status")
    _has(row["reasons"], "no publication year")


@_test
def t26_organisation_author():
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([_t_au(None, name="NASA", seq="first")], issued=2020), None)},
                   "nasa2020_battery_report")
    _eq(row["status"], "MATCH", "status")


@_test
def t27_cli_single_doi():
    url = _T_W + "10.1000/abc"
    f = _FakeFetcher({url: (200, _t_cr([_t_au("Mueller", seq="first")], issued=2019), None)})
    row = check_doi_cli("10.1000/abc", f)
    _eq(row["status"], "PARTIAL", "nothing to compare is not a MATCH")
    _has(row["reasons"], "not given")
    row = check_doi_cli("10.1000/ABC", f, first_author=u"Müller", year="2019")
    _eq(row["status"], "MATCH", "umlaut both ways")
    row = check_doi_cli("10.1000/abc", f, first_author="Jones", year="2019")
    _eq(row["status"], "MISMATCH", "wrong author")


@_test
def t28_title_judgment():
    other = "Thermal Runaway Of Graphite Foam Heat Sinks In Orbit"
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([_t_au("Smith", seq="first")], issued=2020, title=other),
                                           None)}, "smith2020_topic")
    _eq(row["status"], "PARTIAL", "different title")
    _has(row["reasons"], "title")
    marked = "Li<sub>6</sub>PS<sub>5</sub>Cl argyrodite pellet densification under cold pressing"
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([_t_au("Smith", seq="first")], issued=2020, title=marked),
                                           None)}, "smith2020_topic",
                   title=u"Li₆PS₅Cl Argyrodite Pellet Densification Under Cold Pressing")
    _eq(row["status"], "MATCH", "same title with markup")
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([_t_au("Smith", seq="first")], issued=2020, title=other),
                                           None)}, "smith2020_topic", title=u"한국어 카드 제목")
    _eq(row["status"], "MATCH", "no title judgment for a non-English card title")


@_test
def t29_slug_unparsed():
    for slug in ("_TEMPLATE", "ascend_horizon", "dem_mechanical_stresses_ssb_electrode_cycling", "nasa_jsc20793_revD"):
        _eq(parse_slug(slug), None, "unparsed " + slug)
    url = _T_W + "10.1000/abc"
    row, f = _t_ok({url: (200, _t_cr([_t_au("Smith", seq="first")], issued=2020), None)},
                   "dem_mechanical_stresses_ssb_electrode_cycling")
    _eq(row["status"], "SLUG_UNPARSED", "status")
    _eq(f.calls, [url], "DOI still looked up")
    _has(row["reasons"], "found in Crossref")
    f2 = _FakeFetcher()
    row2 = check_card("_TEMPLATE", u"# <title> — <author> (<journal> <year>)\n\n"
                                   u"> slug `<slug>` · DOI `<doi>` · type `exp`\n", f2)
    _eq(row2["status"], "SLUG_UNPARSED", "template")
    _eq(f2.calls, [], "no request for the template")


@_test
def t30_bad_json_is_net_error():
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, b"<html>not json</html>", None)}, "smith2020_topic")
    _eq(row["status"], "NET_ERROR", "status")


@_test
def t31_fixed_literals():
    _eq(USER_AGENT, "litdb-ref-check/0.1 (research tool)", "User-Agent")
    _eq(crossref_work_url("10.1000/abc"), "https://api.crossref.org/works/10.1000/abc", "work URL")
    _eq(crossref_query_url("A b"), "https://api.crossref.org/works?query.bibliographic=A+b&rows=3", "query URL")
    long_q = crossref_query_url("word " * 100)
    _true(len(urllib.parse.unquote_plus(long_q.split("=", 1)[1].rsplit("&", 1)[0])) <= 200, "query title capped")


@_test
def t32_report_rendering():
    row = check_card("smith2020_topic", _t_card("smith2020_topic", "`10.1000/abc`"),
                     _FakeFetcher({_T_W + "10.1000/abc": (200, _t_cr([_t_au("Jones", seq="first")], issued=2020),
                                                          None)}))
    row["reasons"].append("pipe a|b inside")
    rep = build_report([row], {"mode": "test"})
    md = render_md(rep)
    _true("a\\|b" in md, "pipe escaped in the Markdown table")
    _true("| MISMATCH | 1 |" in md, "counts table")
    json.dumps(rep)


# ---- added after the first live pass (each one reproduces a false result seen on real cards) ----
@_test
def t33_citation_line_is_not_a_title():
    for line in (u"# Cronau 2021 (ACS Energy Lett. 6, 3072−3077) — 적층압 딜레마",
                 u"# Choi 2026 (Advanced Energy Materials, DOI 10.1002/aenm.71104) — 설명",
                 u"# Spencer Jolly 2021 (ACS Appl. Mater. Interfaces 13) — 설명",
                 u"# Smith et al. Interface Study Of Things — 설명"):
        _eq(clear_english_title(line), None, "citation-like: " + line)
    _eq(clear_english_title(u"# Temperature Dependence of Lithium Anode Voiding in Argyrodite Solid-State Batteries"
                            u" — Spencer Jolly et al. (ACS Appl. Mater. Interfaces 2021)"),
        "Temperature Dependence of Lithium Anode Voiding in Argyrodite Solid-State Batteries", "real title kept")
    text = (u"# Cronau 2021 (ACS Energy Lett. 6, 3072−3077) — 적층압 딜레마\n\n"
            u"> slug `cronau2021_stack_pressure` · DOI `10.1000/abc` · type `exp`\n")
    f = _FakeFetcher({_T_W + "10.1000/abc": (200, _t_cr([_t_au("Cronau", seq="first")], issued=2021,
                                                        title="How to Measure a Reliable Ionic Conductivity?"), None)})
    _eq(check_card("cronau2021_stack_pressure", text, f)["status"], "MATCH", "no title judgment on a citation line")
    f2 = _FakeFetcher()
    row2 = check_card("cronau2021_stack_pressure", text.replace("DOI `10.1000/abc`", u"DOI `[미확인]`"), f2)
    _eq((row2["status"], f2.calls), ("NO_DOI", []), "no title query built from a citation line")


@_test
def t34_explicit_none_with_quoted_doi_like_text():
    for field in (u"**없음(미출판; draft 내 placeholder \"10.1002/((please add manuscript number))\")**",
                  u"⛔ `n/a` (AM 자리표시자 `10.1039/x0xx00000x` — 확정 DOI 미발급)",
                  u"n/a (자료 DOI `10.18126/gfpd-mm33`)"):
        text = _t_card("smith2020_topic", field)
        meta = extract_card_meta(text)
        _eq((meta["doi"], meta["malformed"]), (None, None), "explicit none: " + field)
        f = _FakeFetcher({crossref_query_url(_T_TITLE): (200, {"message": {"items": []}}, None)})
        row = check_card("smith2020_topic", text, f)
        _eq(row["status"], "NO_DOI", "status: " + field)
        _true(all("/works/" not in u for u in f.calls), "quoted DOI-like text was looked up: " + field)
    _eq(extract_card_meta(_t_card("smith2020_topic", u"`10.1000/abc` (미확인 — publisher page)"))["doi"],
        "10.1000/abc", "a note after the DOI does not hide it")


@_test
def t35_sici_doi_with_angle_brackets():
    want = "10.1002/1361-6374(199303)1:1<6::aid-bio3>3.0.co;2-3"
    meta = extract_card_meta(_t_card("mullikin1993_surface_area", "`10.1002/1361-6374(199303)1:1<6::AID-BIO3>3.0.CO;2-3`"))
    _eq(meta["doi"], want, "SICI DOI kept whole")
    _eq(normalize_doi("10.1002/1361-6374(199303)1:1<6::AID-BIO3>3.0.CO;2-3")[0], want, "normalize SICI")
    _eq(crossref_work_url(want), _T_W + "10.1002/1361-6374%28199303%291%3A1%3C6%3A%3Aaid-bio3%3E3.0.co%3B2-3",
        "SICI URL encoding")
    _eq(extract_card_meta(_t_card("smith2020_topic", "`10.1000/abc` -> next"))["doi"], "10.1000/abc", "arrow is not SICI")
    _eq(normalize_doi("10.1000/a<b")[0], None, "unpaired angle bracket")


@_test
def t36_compound_name_split_across_given_and_family():
    for slug, year, given, family in (("devasconcelos2016_grid_indentation", 2016, "Luize Scalco de", "Vasconcelos"),
                                      ("benhadjali2026_wip_vs_cup", 2026, "Siwar Ben Hadj", "Ali")):
        row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([{"given": given, "family": family, "sequence": "first"}],
                                                           issued=year), None)}, slug)
        _eq(row["status"], "PARTIAL", slug)
        _has(row["reasons"], "split across")
    row, _ = _t_ok({_T_W + "10.1000/abc": (200, _t_cr([{"given": "Luize Scalco", "family": "Vasconcelos",
                                                        "sequence": "first"}], issued=2016), None)},
                   "devasconcelos2016_grid_indentation")
    _eq(row["status"], "MISMATCH", "without the particle in the given name it stays a mismatch")


@_test
def t37_title_is_the_text_before_the_first_dash():
    line = (u"# Stabilizing the interface between high-Ni oxide cathode and Li₆PS₅Cl via dual-compatible halides"
            u" — Cha et al. (J. Power Sources 2024) — **[우리 그룹]**")
    _eq(clear_english_title(line), u"Stabilizing the interface between high-Ni oxide cathode and Li₆PS₅Cl via "
                                   u"dual-compatible halides", "title, then author, then a tag")
    _eq(clear_english_title(u"# English Title Of A Paper Here — 한국어 설명 — Kim (J. Test 2020)"),
        "English Title Of A Paper Here", "English title, then Korean")
    _eq(clear_english_title(u"# 한국어 제목 — English Words Only Here Now — Kim (J. Test 2020)"), None,
        "Korean first part is not an English title")


@_test
def t38_report_lists_suspicious_partials_first():
    def mk(slug, reason):
        return dict(_t_ok({}, "smith2020_topic")[0], slug=slug, status="PARTIAL", reasons=[reason])
    rows = [mk("aaa2020_x", u"year ±1 (online vs print?): card 2020 vs Crossref issued 2021"),
            mk("bbb2020_x", "slug 'bbb' matches only part of the first author's compound name 'Bbb Ccc'"),
            mk("zzz2020_x", "Crossref lists no authors; first author not checkable"),
            mk("yyy2020_x", "title differs from Crossref (word overlap 0.00)")]
    md = render_md(build_report(rows, {"mode": "test"}))
    pos = [md.index(s) for s in ("yyy2020_x", "zzz2020_x", "bbb2020_x", "aaa2020_x")]
    _true(pos == sorted(pos), "PARTIAL order: title / no-author first, then compound name, then year +-1: %r" % pos)


_SELFTEST_MARK_A = "# --- SELFTEST " + "BEGIN ---"
_SELFTEST_MARK_B = "# --- SELFTEST " + "END ---"


def _selftest_section_sha():
    try:
        with open(os.path.abspath(__file__), "r", encoding="utf-8") as fh:
            src = fh.read()
        a = src.index(_SELFTEST_MARK_A)
        b = src.index(_SELFTEST_MARK_B)
        return hashlib.sha256(src[a:b].encode("utf-8")).hexdigest()
    except (OSError, ValueError):
        return "unknown"


def run_selftest():
    print("selftest section sha256: %s" % _selftest_section_sha())
    n_ok = 0
    fails = []
    for fn in _TESTS:
        try:
            fn()
        except Exception as e:  # a stub's NotImplementedError counts as a failure, like an AssertionError
            fails.append(fn.__name__)
            print("FAIL %s: %s: %s" % (fn.__name__, e.__class__.__name__, str(e)[:300]))
        else:
            n_ok += 1
            print("ok   %s" % fn.__name__)
    print("selftest: %d passed, %d failed (of %d)" % (n_ok, len(fails), len(_TESTS)))
    return 0 if not fails else 1
# --- SELFTEST END ---



def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Local reference-existence checker for litdb cards (Crossref only; report only, "
                    "never edits a card).")
    ap.add_argument("--selftest", action="store_true", help="run the offline selftest (no network) and exit")
    ap.add_argument("--doi", help="check one DOI instead of the litdb cards")
    ap.add_argument("--first-author", help="with --doi: expected first-author family name")
    ap.add_argument("--year", help="with --doi: expected publication year")
    ap.add_argument("--title", help="with --doi: expected English title (optional)")
    ap.add_argument("--litdb-ref", default=DEFAULT_REF,
                    help="git ref that holds litdb/papers (default origin/claude/friendly-meitner-lldvar)")
    ap.add_argument("--repo", default=DEFAULT_REPO, help="repository read with git -C (read-only)")
    ap.add_argument("--limit", type=int, help="only the first N cards (trial runs)")
    ap.add_argument("--only", action="append", help="only this slug (repeatable)")
    ap.add_argument("--out-json", help="write the JSON report here")
    ap.add_argument("--out-md", help="write the Markdown report here")
    ap.add_argument("--checkpoint", help="JSONL file: rows already in it are reused, new rows are appended")
    ap.add_argument("--max-seconds", type=float,
                    help="stop starting new cards after this many seconds (exit code 3; resume with --checkpoint)")
    ap.add_argument("--retry-net-errors", action="store_true",
                    help="with --checkpoint: redo rows that ended in NET_ERROR")
    ap.add_argument("--interval", type=float, default=MIN_INTERVAL_S,
                    help="seconds between requests (never below 1.0)")
    ap.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT_S, help="seconds per request (default 20)")
    ap.add_argument("--retries", type=int, default=MAX_RETRIES,
                    help="retries on timeouts, 5xx and 429 (at most 2)")
    ap.add_argument("--parse-only", action="store_true", help="parse the cards only; no network")
    args = ap.parse_args(argv)

    if args.selftest:
        return run_selftest()
    if args.parse_only:
        rows, sha = parse_only_rows(args.repo, args.litdb_ref, limit=args.limit, only=args.only)
        print_parse_summary(rows, sha)
        if args.out_json:
            with open(args.out_json, "w", encoding="utf-8") as fh:
                json.dump({"litdb_commit": sha, "rows": rows}, fh, ensure_ascii=False, indent=1)
        return 0
    fetcher = HttpFetcher(limiter=RateLimiter(args.interval), timeout=args.timeout, retries=args.retries)
    if args.doi:
        row = check_doi_cli(args.doi, fetcher, first_author=args.first_author, year=args.year, title=args.title)
        rep = build_report([row], {"mode": "single-doi", "generated_utc": utcnow(),
                                   "network": network_meta(fetcher)})
        write_outputs(rep, args.out_json, args.out_md)
        print(json.dumps(row, ensure_ascii=False, indent=1))
        return 0 if row["status"] == "MATCH" else 1
    rows, meta = run_cards(args.repo, args.litdb_ref, fetcher, limit=args.limit, only=args.only,
                           checkpoint=args.checkpoint, max_seconds=args.max_seconds,
                           retry_net_errors=args.retry_net_errors,
                           log=lambda s: sys.stderr.write(s + "\n"))
    rep = build_report(rows, meta)
    write_outputs(rep, args.out_json, args.out_md)
    print("rows %d of %d selected cards; complete=%s; requests this run %d; elapsed %.0f s"
          % (len(rows), meta["n_cards_selected"], meta["complete"], meta["network"]["requests_this_run"],
             meta["elapsed_s_this_run"]))
    print("counts: " + ", ".join("%s %d" % (k, v) for k, v in rep["counts"].items()))
    return 0 if meta["complete"] else 3


if __name__ == "__main__":
    sys.exit(main())
