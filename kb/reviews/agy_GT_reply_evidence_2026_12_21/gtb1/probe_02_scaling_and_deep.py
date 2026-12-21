#!/usr/bin/env python3
"""Deep red-team probe 02 for GT-B1:
1. Additional bypasses (greedy RFL swallowing inner shortcut/collapsed ref, IPv6/home splits, HTML5 < in unquoted attr, <audio> hidden, etc.)
2. ReDoS / super-linear scaling benchmarks (TAG catastrophic backtracking, OPEN/RFL/hz/views/ext)
3. Comparison of Stage-2 guard vs theta §4 hz guard
4. Check available HTML5/CommonMark parsers in env for ground-truth rendering verification
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

DOC = pathlib.Path("/tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
STAGE2 = pathlib.Path("/tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md")
PY = "/tmp/venv_agy_theta/bin/python"


def extract_block(md_text: str, heading: str) -> str:
    i = md_text.index("\n" + heading)
    a = md_text.index("\n```bash\n", i) + len("\n```bash\n")
    b = md_text.index("\n```\n", a) + 1
    return md_text[a:b]


def extract_rx(sec4_block: str) -> str:
    marker = "RX='"
    i = sec4_block.index(marker) + len(marker)
    end_marker = "sys.exit(2)'\nSJ='"
    j = sec4_block.index(end_marker, i) + len("sys.exit(2)")
    return sec4_block[i:j]


def run_rx(rx_code: str, content: str, filename: str = "run.log",
           home="/home/alice", hp="/home/alice", gh="/home/alice",
           names="alice alice", hosts="synth-node-07.example.invalid synth-node-07 synth-node-07",
           ips="192.0.2.10 2001:db8::10", timeout: float = 5.0):
    with tempfile.TemporaryDirectory(prefix="gtb1p2_") as td:
        fp = os.path.join(td, filename)
        with open(fp, "wb") as fh:
            fh.write(content.encode("utf-8", "surrogateescape"))
        t0 = time.perf_counter()
        try:
            p = subprocess.run(
                [PY, "-I", "-c", rx_code, "scan", home, hp, gh, names, hosts, ips, fp],
                capture_output=True, text=True, timeout=timeout
            )
            dt = time.perf_counter() - t0
            return {"rc": p.returncode, "out": p.stdout.strip(), "err": p.stderr.strip(), "dt_ms": round(dt * 1000, 2), "timeout": False}
        except subprocess.TimeoutExpired:
            dt = time.perf_counter() - t0
            return {"rc": -999, "out": "", "err": "TIMEOUT", "dt_ms": round(dt * 1000, 2), "timeout": True}


def main():
    md = DOC.read_text(encoding="utf-8")
    sec4 = extract_block(md, "## 4.")
    rx = extract_rx(sec4)

    # --- 1. New deep bypasses ---
    deep_attacks = [
        # Greedy RFL outer bracket swallowing inner shortcut/collapsed ref
        ("RFL1_outer_swallows_shortcut_v4", "peer [x [192.0.]2.8]\n\n[192.0.]: https://example.invalid"),
        ("RFL2_outer_swallows_shortcut_v6", "peer [x [2001:db8:]:7]\n\n[2001:db8:]: https://example.invalid"),
        ("RFL3_outer_swallows_shortcut_acct", "peer [x [al]gy]\n\n[al]: https://example.invalid"),
        ("RFL4_outer_swallows_shortcut_host", "peer [x [synth-]node-07]\n\n[synth-]: https://example.invalid"),
        ("RFL5_outer_swallows_shortcut_home", "path [x [/home/al]gy]\n\n[/home/al]: https://example.invalid"),
        ("RFL6_outer_swallows_collapsed_v4", "peer [x [192.0.][]2.8]\n\n[192.0.]: https://example.invalid"),
        ("RFL7_outer_swallows_full_nested_v4", "peer [x [a [b] 192.0.][r]2.8]\n\n[r]: https://example.invalid"),

        # HTML5 unquoted attr containing '<' (pure HTML5, single line, zero markdown, zero quotes)
        ("HTML1_unquoted_lt_attr_v4", "peer 192.<b title=a<c>0.2.8</b>"),
        ("HTML2_unquoted_lt_attr_v6", "peer 2001:<b title=a<c>db8:0:0:0:0:0:7</b>"),
        ("HTML3_unquoted_lt_attr_acct", "peer al<b title=a<c>ice</b>"),
        ("HTML4_unquoted_lt_attr_host", "peer sy<b title=a<c>nth-node-07</b>"),
        ("HTML5_unquoted_lt_attr_home", "path /h<b title=a<c>ome/kgy</b>"),

        # Audio without controls (display: none in HTML Living Standard §15.3.1)
        ("HTML6_audio_hidden_v4", "192.0.<audio>x</audio>2.8"),
        ("HTML7_audio_hidden_acct", "peer k<audio>x</audio>gy"),

        # Full IPv6 8-group splits for hz (only 1 colon on left!)
        ("HZ1_multiline_v6_8group", "111<br>2001:<b\nclass=x>db8:0:0:0:0:0:7</b>"),
        ("HZ2_gt_in_attr_v6_8group", 'peer 2001:<b title=">" x=a"b>db8:0:0:0:0:0:7</b>'),
        ("HZ3_home_split_inside_acct_style", "path /home/al<style>x</style/>gy/work"),
        ("HZ4_home_split_inside_acct_bogus", "path /home/al</>gy/work"),
        ("HZ5_home_split_inside_acct_bold", 'path /home/al**<b title=a"b>**gy/work'),
        ("HZ6_home_split_inside_acct_3span", '`[x](u` "[y](( [/home/al](https://example.invalid/v(1))ice") ))'),
        ("HZ7_2char_account_short_pcs", 'peer a<b title=a"b>b'),  # tested with names="ab ab" below too!
        ("HZ8_multiline_quoted_attr_v4", '111<br>192.<b title="x\ny">0.2.8</b>'),

        # JSON string value hiding bypasses!
        ("JSON1_3span_in_json", json.dumps({"msg": '`[x](u` "[y](( [192.0.](https://example.invalid/v(1))2.8") ))'})),
        ("JSON2_rfl_in_json", json.dumps({"msg": "peer [x [192.0.]2.8]\n\n[192.0.]: https://example.invalid"})),
        ("JSON3_bogus_end_in_json", json.dumps({"msg": "peer 192.0.</>2.8"})),
        ("JSON4_style_slash_in_json", json.dumps({"msg": "192.0.<style>x</style/>2.8"})),

        # Filename hiding bypasses (RX scans basename too!)
        ("FNAME1_bogus_end_in_filename", "clean body"),  # filename tested separately
    ]

    deep_results = {}
    print("=== 1. DEEP BYPASSES ===")
    for name, txt in deep_attacks:
        fn = "run.json" if name.startswith("JSON") else "run.log"
        if name == "HZ7_2char_account_short_pcs":
            r = run_rx(rx, txt, filename=fn, home="/home/ab", hp="/home/ab", gh="/home/ab", names="ab ab")
        elif name == "FNAME1_bogus_end_in_filename":
            r = run_rx(rx, txt, filename="192.0.</>2.8".replace("/", "_"))  # can't have / in filename
            # use unquoted attr in filename instead!
            r = run_rx(rx, txt, filename='192.<b title=a<c>0.2.8')
        else:
            r = run_rx(rx, txt, filename=fn)
        deep_results[name] = {"input": txt, **r}
        tag = "BYPASS rc=0!" if r["rc"] == 0 else f"stopped rc={r['rc']}"
        print(f"  [{tag}] {name}: {r['out']}")

    # Also test 2-char account with host/home not containing it on multiline or malformed
    r_2char_only = run_rx(rx, 'peer a<b title=a"b>b', home="/opt/work", hp="/opt/work", gh="/opt/work", names="ab ab")
    deep_results["HZ7b_2char_acct_no_home_overlap"] = r_2char_only
    print(f"  [{'BYPASS rc=0!' if r_2char_only['rc']==0 else 'stopped'}] HZ7b_2char_acct_no_home_overlap: {r_2char_only}")

    # --- 2. ReDoS & Super-linear Scaling Benchmarks ---
    print("\n=== 2. ReDoS & SCALING BENCHMARKS ===")
    scaling = {}

    # 2a. TAG catastrophic backtracking: "<a" + " "*N (no closing '>')
    tag_bench = []
    for n in (14, 16, 18, 20, 22, 24, 26):
        payload = "<a" + " " * n
        r = run_rx(rx, payload, timeout=4.0)
        tag_bench.append({"n_spaces": n, "len": len(payload), **r})
        print(f"  TAG ReDoS '<a' + ' '*{n}: rc={r['rc']} dt={r['dt_ms']}ms timeout={r['timeout']}")
        if r["timeout"]:
            break
    scaling["TAG_redos_spaces"] = tag_bench

    # 2b. TAG with realistic log line (unclosed '<' + spaces)
    r_tag_real = run_rx(rx, "warn: threshold <eps" + " " * 25 + "failed", timeout=4.0)
    scaling["TAG_redos_realistic_25spaces"] = r_tag_real
    print(f"  TAG ReDoS realistic 25 spaces: rc={r_tag_real['rc']} dt={r_tag_real['dt_ms']}ms timeout={r_tag_real['timeout']}")

    # 2c. CMT / HID / OPEN / RFL / hz scaling
    other_bench = {}
    for label, payload in [
        ("OPEN_many_lbrack_2000", "[" * 2000 + "]("),
        ("RFL_many_lbrack_2000", "[" * 2000 + "\n\n[r]: https://example.invalid"),
        ("CMT_many_open_2000", "<!--" * 2000),
        ("CMT_many_style_2000", "<style>" * 2000),
        ("HID_many_style_2000", "<style>" * 2000 + "a"),
        ("HZ_long_line_2000_lt", "<a " * 500),
        ("VIEWS_512_cap_hit", "a\x1b[0m<b><!--x-->[y](z)*u*_v_~w~\uff5e<link><div><style>q</style>\u200b\u0301\r"),
        ("EXT_512_cap_hit", "\n".join(f"[a{i}](\nu{i}(1))" for i in range(12))),
    ]:
        r = run_rx(rx, payload, timeout=4.0)
        other_bench[label] = {"len": len(payload), **r}
        print(f"  {label} (len={len(payload)}): rc={r['rc']} dt={r['dt_ms']}ms timeout={r['timeout']} out={r['out'][:80]}")
    scaling["other"] = other_bench

    # --- 3. Stage-2 guard extraction for side-by-side comparison ---
    s2_text = STAGE2.read_text(encoding="utf-8")
    s2_lines = s2_text.splitlines()
    s2_guard_snippet = []
    for idx, ln in enumerate(s2_lines, 1):
        if any(tok in ln for tok in ("def hz", "OPN =", "WCH =", "V4F =", "V6F =", "def near", "다 못 푼", "가드")):
            s2_guard_snippet.append((idx, ln))

    # Extract full guard block from stage2 around OPN/hz
    s2_hz_block = ""
    for idx, ln in enumerate(s2_lines):
        if "OPN =" in ln or "def hz(" in ln or "def _hz(" in ln:
            s2_hz_block = "\n".join(f"{k}: {s2_lines[k-1]}" for k in range(max(1, idx - 3), min(len(s2_lines), idx + 45)))
            break
    print("\n=== 3. STAGE-2 GUARD CHECK ===")
    print("Stage-2 matching lines:", len(s2_guard_snippet))
    for idx, ln in s2_guard_snippet[:15]:
        print(f"  L{idx}: {ln[:140]}")

    # --- 4. Check installed parsers in WSL ---
    parsers = {}
    for mod in ("markdown_it", "commonmark", "cmarkgfm", "mistune", "markdown", "bs4", "html5lib", "lxml", "bleach"):
        try:
            __import__(mod)
            parsers[mod] = True
        except ImportError:
            parsers[mod] = False
    print("\n=== 4. AVAILABLE PARSERS IN VENV ===")
    print(parsers)

    out = {
        "deep_attacks": deep_results,
        "scaling": scaling,
        "stage2_guard_line_numbers": [idx for idx, _ in s2_guard_snippet[:25]],
        "stage2_hz_block": s2_hz_block,
        "parsers": parsers,
    }
    out_path = pathlib.Path("/tmp/gt_clean_run/gtb1/probe_02_scaling_and_deep.json")
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved {out_path}")


if __name__ == "__main__":
    main()
