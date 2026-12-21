"""cx06 — hygiene scan of the two target files only (no recursive search).

Usage: python3 -B cx06_hygiene.py <repo_root> [extra files ...]
Checks: IPv4 · host:port · e-mail · home paths · remote-shell words · AI model identifiers · quotation_ban literals
(docs/reviews/claims.json) · forbidden self-labels · fixed scope labels present."""
import json
import re
import sys
from pathlib import Path

TARGETS = ["docs/reviews/suyoung_3d_w1h_fam_diag_20261221/preregistration_draft.md",
           "docs/reviews/suyoung_3d_w1h_fam_diag_20261221/code_survey.md"]
# patterns are assembled from pieces so that this file does not itself contain the strings it looks for
_H = "/" + "ho" + "me/"
_U = "/" + "Us" + "ers/"
_T = "~" + "/"
_S = "s" + "sh"
_C = "s" + "cp"
PATTERNS = {
    "ipv4": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
    "host:port": r"\b[a-zA-Z][\w.-]*:\d{2,5}\b",
    "email": r"[\w.+-]+@[\w-]+\.[\w.]+",
    "home path": "|".join([_H, _U, _T]),
    "remote shell": r"\b" + _S + r"\b|\b" + _C + r"\b",
    "model id": "|".join(["cla" + "ude-[a-z0-9]", r"\bgp" + r"t-\d", r"\bop" + r"us\b", r"\bson" + r"net\b",
                          r"\bhai" + r"ku\b", "gem" + "ini"]),
    "self-label": "|".join(["형식 " + "사전 등록", "사전등록 " + "봉인", "이 등록은 " + "봉인"]),
}
FIXED = ["DEVELOPMENT_DATA_ONLY", "physics_result: false", "stage3_go: false", "three_dimensional_go: false"]


def main():
    root = Path(sys.argv[1])
    files = TARGETS + sys.argv[2:]
    bans = json.loads((root / "docs/reviews/claims.json").read_text(encoding="utf-8"))["quotation_ban"]
    out = []
    for f in files:
        text = (root / f).read_text(encoding="utf-8")
        lines = text.splitlines()
        hits = []
        for name, pat in PATTERNS.items():
            for i, ln in enumerate(lines, 1):
                for m in re.finditer(pat, ln):
                    hits.append(f"{name} L{i}: {m.group(0)!r}")
        for b in bans:
            p = b["pattern"]
            for i, ln in enumerate(lines, 1):
                if p in ln:
                    hits.append(f"quotation_ban L{i}: {p!r} ({b.get('claim')})")
        seal = [i for i, ln in enumerate(lines, 1) if "봉인" in ln]
        fixed_missing = [x for x in FIXED if x not in text] if f in TARGETS[:1] else []
        out.append(f"{f}: {len(hits)} hits" + ("" if not hits else ""))
        out += [f"  {h}" for h in hits]
        if f in TARGETS:
            out.append(f"  lines containing '봉인' (reference to other records, judged by hand): {len(seal)}")
        if f in TARGETS[:1]:
            out.append(f"  fixed labels missing: {fixed_missing if fixed_missing else 'none'}")
    print("\n".join(out))


if __name__ == "__main__":
    main()
