"""GT-A. Linux, Python 3 + markdown-it-py 3.0.0.
Run python3 -IB A/gt_stage2.py SOURCE. Requires an LF read-only copy at bd8e7d0cf.
The harness creates a fake HOME, scheduler and QE commands, and file-only Git.
Only synthetic data, and a local bare origin, are used.
"""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import markdown_it

ROOT = Path(sys.argv[1]).resolve()
DOC = ROOT / "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md"
TEST = ROOT / "tools/wad/test_stage2_fetch_block_v2.sh"
BLOCK = DOC.read_bytes().split(b"```bash\n", 1)[1].split(b"```", 1)[0]
BLOCK_SHA = hashlib.sha256(BLOCK).hexdigest()
TEST_SHA = hashlib.sha256(TEST.read_bytes()).hexdigest()
assert BLOCK_SHA == "7564d9a0867180643fce84dce58b679e2a1c14ca00cf8274e50081dcb4377dab"
assert TEST_SHA == "8f98a0ee3f02c47ba3f696641413128a00125ede3b3c92fe60f2402874fdc5f6"

# Six failing GR examples, the two clean GR controls and new cases.
GR = {
    "break_prefix": "111<br><b>192.0.</b>2.8",
    "table_bold": "<table><tr><td>111</td><td>192.0.<b>2.8</b></td></tr></table>",
    "table_user": "<table><tr><td>111</td><td>IBB<b>TEST</b>USER</td></tr></table>",
    "table_host": "<table><tr><td>111</td><td>IBB<b>TEST</b>LOGIN</td></tr></table>",
    "tag_break": "<span>111</span><br>192.0.<strong>2.8</strong>",
    "md_full_v6": "job_111_2001:d**b**8:0:0:0:0:0:_7_",
}
CLEAN = {
    "table_clean": "<table><tr><td>111</td><td>ready <b>now</b></td></tr></table>",
    "break_clean": "111<br><b>done</b>",
    "clean_r1": "111<br><b>192.0.</b><br>2.8",
    "inline_name": "111<pre-x><b>192.0.</b>2.8",
}
WITH_BASE = "job_111_<b>192.</b>0._2_.8<br><b>111</b>"
CODE = "job_111_`2001:d`b8:0:0:0:0:0:_7_"
CASES = {
    **GR, **CLEAN,
    "padded_code": "peer 192.0.` 2.8 `",
    "padded_code_110": "peer 192.0.` 2 `.8",
    "padded_code_r1": "user IBB` TEST `USER",
    "padded_login": "login IBB` TEST `LOGIN",
    "padded_v6":"peer 2001:db8:` :7 `",
    "padded_control": "peer 192.0.`2.8`",
    "visible_spacer": "peer 192.0.` 2.8`",
    "hidden_user":"user I<span hidden>x</span>BBTESTUSER",
    "hidden_host":"login I<span hidden>x</span>BBTESTLOGIN",
    "hidden_v4":"peer 192.<span hidden>x</span>0.<span hidden>x</span>2.<span hidden>x</span>8",
    "simple_nested_title":'peer [192.0.](v "[x](a(b)")2.8',
    "long_title":'peer [192.0.](v "'+'a'*2000+') b")2.8',
    "ansi_link":'peer [192.0.]\x1b[0m(https://example.invalid/v(1))2.8',
    "normal_qe":"     iteration #  7     ecut=    80.00 Ry     beta= 0.50",
    "normal_iso":"started 2026-12-21T12:34:56",
    "normal_warn":"estimated scf accuracy    <          0.00000100 Ry",
    "normal_footer":"     PWSCF        :      2h 0m CPU      2h 3m WALL",
    "normal_ansi":"started \x1b[32m12:34:56\x1b[0m",
    "marked_time":"started <b>12:34:56</b>",
    "dash_filename":"-note.txt",
    "valid_filename":"notes_1.log",
    "cells_110": '111</div><DIV class="row"><b>192.0.</b>2.8</DIV>',
    "cells_r1": "111<br><!--9--><b>192.0.</b>2.8",
    "inline_wbr": "111<br><b>192.0.</b><wbr>2.8",
    "base_present": WITH_BASE,
    "code_label": CODE,
    "code_filename": CODE + ".log",
    "clean_filename": "notes(1).log",
    "strike_label": "job_111_~~2001:d~~b8:0:0:0:0:0:_7_",
    "metadata": '111<br><b>192.0.</b><link rel="preload" href="https://example.invalid/">2.8',
    "hgroup": "<hgroup>111</hgroup><hgroup>192.0.<b>2.8</b></hgroup>",
    "entity": "111<br>192.0.<b>2&period;8</b>",
    "plain_link": "111<br>[192.0.](https://example.invalid)2.8",
    "split_numbers": "111<br>192.0.<br>2.8",
    "literal_underscore": "111<br><b>192.0.</b>_2.8",
}
CM6 = """address article aside base basefont blockquote body caption center col colgroup
dd details dialog dir div dl dt fieldset figcaption figure footer form frame frameset
h1 h2 h3 h4 h5 h6 head header hr html iframe legend li link main menu menuitem nav
noframes ol optgroup option p param search section summary table tbody td tfoot th
thead title tr track ul""".split()
NAMES = sorted(CM6 + ["br", "pre"])


def helpers(block=BLOCK):
    scope = {}
    text = block.decode().split('cat > "$TMP/rd.py"', 1)[1].split("\n", 1)[1]
    exec(text.split("def species(", 1)[0], scope)
    return scope


def scan(q, line):
    b = line.encode()
    words, bad = q["forms"](b)
    views = [b] + list(words)
    hits = [v.decode() for v in views if q["ip_hits"](v, [])]
    assert not bad
    return views, hits


def matrix(q):
    """These are lexical checks of the pinned views, not HTML validity tests."""
    assert len(set(NAMES)) == 64
    actual = q["BRK"].pattern.split("(?:")[1].split(")")[0].split("|")
    assert sorted(actual) == NAMES
    tests = 0
    for name in NAMES:
        variants = ["<%s>" % name, "</%s>" % name.upper(), "<%s/>" % name,
                    '<%s title="x > y">' % name.upper()]
        for tag in variants:
            line = "111" + tag + "<b>192.0.</b>2.8"
            assert q["cells"](line) == "111 192.0.2.8"
            assert scan(q, line)[1]
            tests += 1
        for tail in ("x", "0x", ":x", ".x", "_x", "-x"):
            assert q["cells"]("a<" + name + tail + ">b") == "ab"
            tests += 1
    return {"names": NAMES, "positive_and_near_name_checks_passed": tests}


def trace(q):
    md = markdown_it.MarkdownIt("commonmark")
    records = {}
    for key,line in CASES.items():
        if key.endswith("_filename"): continue
        views,bad=q["forms"](line.encode())
        vv=[line.encode(),*views]
        g3=q["grams"](["IBBTESTUSER","IBBTESTLOGIN","synthetichome"])
        guard=q["guard"](line,g3)
        hits=[v.decode() for v in vv if q["ip_hits"](v,[]) or re.search(rb"(?<![a-z0-9])IBBTEST(?:USER|LOGIN)(?![A-Za-z0-9])",v,re.I)]
        row=dict(hits=hits[:1], unparsed=bad,guard=guard,views=len(vv))
        if key.startswith(('padded','hidden','visible')):
            rendered=md.render(line)
            row['html']=rendered.strip()
            row['inline_text_excluding_hidden_spans']=re.sub('<[^>]+>', '', re.sub('<span hidden>.*?</span>', '', rendered)).strip()
        records[key]=row
    return records


DRIVER = r'''
while IFS=' ' read -r key kind job number log; do
    mk_case "$key" "$job" "$number" || exit 10
    jobdir=$(JDOF)
    line=$(cat "$GT_LINES/$key") || exit 11
    if [ "$kind" = file ]; then
        printf 'note\n' > "$jobdir/$line" || exit 12
        log=$line
    else
        printf '%s\n' "$line" >> "$jobdir/$log" || exit 13
    fi
    block=$BLOCK
    run_block "$block"
    rc=$?
    no_sref && untouched || exit 15
    if origin_unchanged; then
        remote_same && last_stage ⑤ && has '⛔ 멈췄다' && [ "$rc" != 0 ] || exit 16
        if has 'IP 주소 꼴이 있다'; then reason=address
        elif has '계정 이름이 남았다'; then reason=account
        elif has '호스트 이름이 남았다'; then reason=host
        elif has '서식이 주소 꼴'; then reason=guard
        elif has '회수 파일 이름이 인계'; then reason=filename
        elif has '못 읽은 서식'; then reason=unparsed
        else exit 17
        fi
        printf 'GT %s %s %s\n' "$key" "$rc" "$reason"
    else
        n=4
        [ "$job" = gbrlx010r1 ] && n=1
        [ "$rc" = 0 ] && has '✅ 회수 push 끝' || exit 18
        pushed_ok "$n" || exit 23
        dst="$CUR/verify/$RAWP/$job"_"$number/$log"
        if [ "$kind" = file ]; then
            [ -f "$dst" ] || exit 19
        else
            grep -aFxq -- "$line" "$dst" || exit 20
        fi
        printf 'GT %s %s pushed\n' "$key" "$rc"
    fi
done < "$GT_LINES/cases"
'''


def run_cases():
    prefix = TEST.read_text().split("\nCASES=", 1)[0]
    prefix = re.sub(r"^REPO=.*$", 'REPO="$GT_SOURCE"', prefix, flags=re.M)
    prefix = prefix.replace("env -i HOME=", "env -i GIT_ALLOW_PROTOCOL=file HOME=")
    assert BLOCK.count(b"for z in [t, c, o] + w:") == 1
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "fixtures"
        folder.mkdir()
        rows = {}
        with (folder / "cases").open("w") as control:
            for key, line in CASES.items():
                job, number, log = "gbrlx111", 510111, "03_gb_relax.err"
                if key.endswith("_110") or key == "table_clean":
                    job, number = "gbrlx110", 510110
                if key.endswith("_r1"):
                    job, number, log = "gbrlx010r1", 510113, "02_open_relax_r1.err"
                kind = "file" if key.endswith("_filename") else "line"
                rows[key] = dict(job=job, target=log if kind == "line" else "filename", input=line)
                (folder / key).write_text(line)
                print(key, kind, job, number, log, file=control)
        env = dict(PATH="/usr/local/bin:/usr/bin:/bin", LANG="C.UTF-8", HOME=tmp,
                   TMPDIR=tmp, GT_SOURCE=str(ROOT), GT_LINES=str(folder),
                   GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null",
                   GIT_ALLOW_PROTOCOL="file", PYTHONDONTWRITEBYTECODE="1",
                   HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES="", OPENBLAS_NUM_THREADS="1")
        proc = subprocess.run(["bash", "--noprofile", "--norc", "-s"], cwd=tmp, env=env,
                              input=prefix + DRIVER, capture_output=True, text=True, timeout=300)
        if proc.returncode:
            raise RuntimeError(f"fixture failure {proc.returncode}\n{proc.stdout[-320:]} {proc.stderr[-240:]}")
        for msg in proc.stdout.splitlines():
            if msg.startswith("GT "):
                _, key, rc, reason = msg.split()
                rows[key].update(rc=int(rc), result=reason, actual_input_at_local_origin=reason == "pushed")
        assert all("result" in x for x in rows.values())
        assert all(rows[k]["result"] != "pushed" for k in GR)
        assert all(rows[k]["result"] == "pushed" for k in ("table_clean","break_clean","normal_qe","normal_iso","normal_warn","normal_footer","valid_filename"))
        return rows


if __name__ == "__main__":
    q = helpers()
    print(json.dumps(dict(
        block_sha256=BLOCK_SHA, harness_sha256=TEST_SHA,
        python=sys.version.split()[0], markdown_it_py=markdown_it.__version__,
        method=("Fake HOME, synthetic logs, file-only Git. Stops require stage 5 and byte-unchanged "
                "origin. Pushes require reclone, pushed_ok including proof readout, and exact input. "
                "All rows require unchanged source and no session ref. Hidden span semantics in trace "
                "are a model only. The actual Markdown parser was used for padded code."),
        boundary_matrix=matrix(q), traces=trace(q), cases=run_cases()),
        indent=2, ensure_ascii=False))
