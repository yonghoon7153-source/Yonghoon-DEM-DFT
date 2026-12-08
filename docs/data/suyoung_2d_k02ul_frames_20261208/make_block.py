#!/usr/bin/env python3
"""Build the md5-gated hit2 paste block for the Suyoung 2D K02 video-frames re-run (house DEM1 paste conventions).

  python3 docs/data/suyoung_2d_k02ul_frames_20261208/make_block.py           # sync PY_MD5 in k02f.sh, write block.txt
  python3 docs/data/suyoung_2d_k02ul_frames_20261208/make_block.py --check   # rc 1 if k02f.sh PY_MD5 or block.txt is stale

The block (first line `set +H`; no bang, no tab, no CR; quoted heredoc delimiters) fixes the interpreter as
PY=${PY:-$HOME/mpm_venv/bin/python3}, writes two files into $HOME/k02ul_frames_20261208/ — the tool
scripts/suyoung_2d_k02ul_frames.py (as k02ul_frames.py) and k02f.sh — then, only if both md5 match, runs
`k02f.sh check && k02f.sh start; k02f.sh status`.  check = versions, threads, code pin, disk, 100-step prefix equal to
the 12-07 trace; a failed check never launches.  Development data · video figure only · never used for a verdict.
"""
import argparse
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
WRAPPER = REPO / "scripts" / "suyoung_2d_k02ul_frames.py"
TOOL = HERE / "k02f.sh"
DEST = '"$HOME/k02ul_frames_20261208'
PARTS = (("k02ul_frames.py", WRAPPER, "K02F_PY_EOF"), ("k02f.sh", TOOL, "K02F_SH_EOF"))
BAD = (b"\x21", b"\t", b"\r")
MD5_LINE = re.compile(r"^PY_MD5=[0-9a-f]{32}$", re.M)


def _md5(raw: bytes) -> str:
    return hashlib.md5(raw).hexdigest()


def tool_text_synced() -> str:
    text = TOOL.read_text(encoding="utf-8")
    if len(MD5_LINE.findall(text)) == 1:
        return MD5_LINE.sub("PY_MD5=" + _md5(WRAPPER.read_bytes()), text)
    raise SystemExit("k02f.sh must hold exactly one PY_MD5=<32 hex> line")


def lint(name: str, data: bytes, delim: str) -> None:
    for b in BAD:
        if b in data:
            raise SystemExit("%s holds a forbidden byte %r (no bang, no tab, no CR)" % (name, b))
    text = data.decode("utf-8")
    if not text.endswith("\n") or text.endswith("\n\n"):
        raise SystemExit("%s must end with exactly one newline (heredoc round trip)" % name)
    if delim in text.split("\n"):
        raise SystemExit("%s holds the delimiter line %s" % (name, delim))
    if re.search(r"/home/|/root/|/mnt/", text):
        raise SystemExit("%s holds an absolute home or mount path" % name)


def build(tool_text: str) -> str:
    sources = {"k02ul_frames.py": WRAPPER.read_bytes(), "k02f.sh": tool_text.encode("utf-8")}
    compile(sources["k02ul_frames.py"], "k02ul_frames.py", "exec")
    lines = [
        "set +H",
        "# 수영 2D K02 탈압 한 짝 (s303 · g16 · A05 · F05) 영상용 다시 돌리기 · hit2 — 파일 둘을 쓰고 md5 가 맞을 때만 "
        "check (판 · 코드 핀 · 앞 100 걸음 = 12-07) → 통과하면 start → status · 개발 자료 · 판정에 쓰지 않음",
        "PY=${PY:-$HOME/mpm_venv/bin/python3}",
        "export PY",
        "mkdir -p " + DEST + '"',
    ]
    md5s = []
    for name, _src, delim in PARTS:
        data = sources[name]
        lint(name, data, delim)
        lines += ["cat > %s/%s\" <<'%s'" % (DEST, name, delim), data.decode("utf-8")[:-1], delim]
        md5s.append((name, _md5(data)))
    cond = " && ".join('[ "$(md5sum < %s/%s" | cut -c1-32)" = %s ]' % (DEST, n, h) for n, h in md5s)
    tool = DEST + '/k02f.sh"'
    lines.append("if %s; then bash %s check && bash %s start; bash %s status; "
                 'else echo "⛔ 붙여넣기가 깨짐 (md5 다름) — 아무것도 안 함"; fi' % (cond, tool, tool, tool))
    block = "\n".join(lines) + "\n"
    for b in BAD:
        if b in block.encode("utf-8"):
            raise SystemExit("block holds a forbidden byte %r" % b)
    return block


def bash_n(text: str) -> None:
    bash = shutil.which("bash")
    if bash:
        r = subprocess.run([bash, "-n"], input=text, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit("bash -n failed: " + r.stderr.strip())


def main():
    ap = argparse.ArgumentParser(description="build the md5-gated hit2 paste block (K02 video frames)")
    ap.add_argument("--check", action="store_true", help="compare with the committed k02f.sh and block.txt")
    a = ap.parse_args()
    synced = tool_text_synced()
    bash_n(synced)
    block = build(synced)
    bash_n(block)
    out = HERE / "block.txt"
    if a.check:
        stale = []
        if not TOOL.read_text(encoding="utf-8") == synced:
            stale.append("k02f.sh PY_MD5")
        if not (out.is_file() and out.read_text(encoding="utf-8") == block):
            stale.append("block.txt")
        if stale:
            print("stale: " + ", ".join(stale) + " — run make_block.py")
            return 1
        print("block.txt is fresh (%d lines, %d bytes, md5 %s)" % (
            block.count("\n"), len(block.encode("utf-8")), _md5(block.encode("utf-8"))))
        return 0
    if not TOOL.read_text(encoding="utf-8") == synced:
        TOOL.write_text(synced, encoding="utf-8")
        block = build(TOOL.read_text(encoding="utf-8"))
    out.write_text(block, encoding="utf-8")
    raw = block.encode("utf-8")
    print("wrote %s · %d lines · %d bytes · longest line %d · md5 %s" % (
        out.name, block.count("\n"), len(raw), max(len(x) for x in block.split("\n")), _md5(raw)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
