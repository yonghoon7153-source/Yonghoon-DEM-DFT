#!/usr/bin/env python3
"""Readable copy of the damaged B2 multiseed preregistration (ledger MXB2P-01) — re-decoding only, no guessing.

  python3 docs/reviews/mixer_b2_multiseed_20261202/redecode_prereg.py           # write preregistration_redecoded_20261208.md
  python3 docs/reviews/mixer_b2_multiseed_20261202/redecode_prereg.py --check   # rc 1 if the written copy is stale

The damaged file is UTF-8 Korean that was once read as CP949 and written back as UTF-8, with '?' where CP949 could
not read a byte pair.  Re-encoding each line as CP949 and decoding as UTF-8 gives the original bytes back except at
those '?' spots.  Every lost spot is shown as ▯ (lost bytes can not be re-derived; they are not filled in by hand).
Tags: A = ASCII line (never damaged) · R = non-ASCII line fully recovered · P = partly recovered (▯ marks loss).
The decision thresholds, whose symbols (≤ −) fell in lost bytes, are quoted from ladder.md §3 (tag L).
The damaged file itself is never written.
"""
import argparse
import hashlib
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
SRC = HERE / "preregistration.md"
LADDER = HERE.parents[0] / "mixer_b2_prereg_20261124" / "ladder.md"
OUT = HERE / "preregistration_redecoded_20261208.md"
LOST = "▯"


def redecode(line):
    if all(ord(c) < 128 for c in line):
        return "A", line
    try:
        raw = line.encode("cp949")
    except UnicodeEncodeError:
        raw = line.encode("cp949", errors="replace")
    text = raw.decode("utf-8", errors="replace")
    fixed = re.sub("[�?]+", LOST, text)
    return ("R" if LOST not in fixed else "P"), fixed


def ladder_section3():
    lines = LADDER.read_text(encoding="utf-8").split("\n")
    i = next(k for k, ln in enumerate(lines) if ln.startswith("## 3."))
    j = next(k for k in range(i + 1, len(lines)) if lines[k].startswith("## "))
    return [ln for ln in lines[i:j] if ln.strip()]


def build():
    data = SRC.read_bytes()
    text = data.decode("utf-8")
    if text.startswith("﻿"):
        text = text[1:]
    rows = [redecode(ln) for ln in text.rstrip("\n").split("\n")]
    count = {t: sum(1 for x, _ in rows if x == t) for t in "ARP"}
    lost = sum(s.count(LOST) for _, s in rows)
    out = [
        "# B2 다중 시드 사전등록 — 다시 읽을 수 있게 옮긴 사본 (2026-12-08 · 원본은 손대지 않음)",
        "",
        "> **원본** — `docs/reviews/mixer_b2_multiseed_20261202/preregistration.md` (sha256 `%s` · %d 줄 · 한글이 첫 커밋부터 깨져 있다 · 원장 `MXB2P-01`)." % (hashlib.sha256(data).hexdigest(), len(rows)),
        "> **방법** — 줄마다 CP949 로 다시 인코딩 → UTF-8 로 읽기 (`docs/reviews/mixer_b2_multiseed_20261202/redecode_prereg.py`).  잃은 바이트는 되살릴 수 없어 잃은 자리 하나를 `%s` 하나로 둔다 (대개 한 자 · 앞뒤 자의 일부를 함께 잃었을 수 있다) — **손으로 채우지 않았다** (짐작 금지)." % LOST,
        "> **표지** — `A` ASCII 줄 (원래 안 깨짐) · `R` 한글 줄 전부 되살림 · `P` 일부만 되살림 (`%s` = 잃은 곳) · `L` = `docs/reviews/mixer_b2_prereg_20261124/ladder.md` §3 에서 그대로 옮김." % LOST,
        "> **세기** — A %d 줄 · R %d 줄 · P %d 줄 · 잃은 자리 %d 곳.  판정 문턱의 기호 (≤ · −) 는 잃은 바이트에 들어 있어 이 사본만으로 읽지 말고 아래 L 절을 본다." % (count["A"], count["R"], count["P"], lost),
        "> **원본 안의 물음표** — 깨지지 않은 원문에 물음표가 있었더라도 한글 줄에서는 `%s` 로 보인다 (구분 불가) · ASCII 줄의 물음표는 그대로." % LOST,
        "",
        "## 1. 다시 읽은 원문 (줄 번호 = 원본 줄)",
        "",
        "````text",
    ]
    for k, (tag, s) in enumerate(rows, 1):
        out.append("%s %3d | %s" % (tag, k, s))
    out += ["````", "", "## 2. 판정 문턱 · 판독 규칙 원문 (L · `ladder.md` §3 그대로)", ""]
    quoted = ["> " + ln if not ln.startswith("## ") else "> **" + ln[3:] + "**" for ln in ladder_section3()]
    out += "\n>\n".join(quoted).split("\n")
    out += ["", "## 3. 이 사본의 지위", "",
            "- 원본을 대신하는 등록 문서가 아니다 — 원본의 뜻을 읽는 데 돕는 사본이다.  둘이 달라 보이면 원본 + `ladder.md` 가 앞선다.",
            "- 개정 초안 = `docs/reviews/mixer_b2_multiseed_20261202/amendment_resume_draft_20261208.md` (시간초과 세 팔의 체크포인트 재개)."]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description="readable copy of the damaged B2 multiseed preregistration")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    body = build()
    if a.check:
        cur = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        print("fresh" if cur == body else "stale")
        return 0 if cur == body else 1
    OUT.write_text(body, encoding="utf-8")
    print("wrote", OUT.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
