#!/usr/bin/env python3
"""Probe 07: Verify html.unescape edge cases, h64 under nocasematch, extra TAG ReDoS patterns,
exact VCAP 512 / e2e_step2_early_crash outputs, and check available Markdown/HTML parsers.
"""
import html, json, os, subprocess, sys, tempfile, time

RD_PATH = "/tmp/gt_probe_A/rd_bd8e7d0cf.py"
OUT_JSON = "/tmp/gt_probe_A/probe_07_verify_details.json"

def main():
    out = {}

    # 1. Check html.unescape behavior on entity edge cases
    ent_samples = [
        "192.0.&#x200b;2.8",
        "192.0.&ZeroWidthSpace;2.8",
        "192.0.&shy;2.8",
        "192.0.&shy2.8",
        "192.0.&#x034f;2.8",
        "192.0.&#00008203;2.8",
        "192.0&#000000000046;2.8",
        "192.0&#46;2.8",
        "192.0&#462.8",
        "192.0.&zwnj;2.8",
        "192.0.&zwj;2.8",
        "192.0.&#xfeff;2.8",
        "192.0.&#x2060;2.8",
        "192.0.&#xfe0f;2.8",
        "192.0.&#xe0100;2.8",
        "foo&param=1.2.3",
    ]
    out["html_unescape_check"] = {s: repr(html.unescape(s)) for s in ent_samples}

    # 2. Check available markdown parsers in python/system
    parsers = {}
    for mod in ("markdown_it", "cmarkgfm", "mistune", "commonmark", "markdown", "bs4", "lxml", "html5lib"):
        try:
            __import__(mod)
            parsers[mod] = True
        except Exception:
            parsers[mod] = False
    out["available_parsers"] = parsers

    # If markdown_it or mistune or commonmark or cmarkgfm is available, render our MD payloads!
    md_samples = {
        "C1_bt_backslash_ipv4": "111``192\\.0.2.8```999",
        "C3_bt_codespan_testnet2": "111``198.51.1`0`0.8```999",
        "C4_tilde_backslash_ipv4": "111~~~192\\.0.2.8~~~~999",
        "D1_ml_tag_ipv4": '192.<b\nclass="x">0.2.8 ok</b>',
        "D3_ml_tag_user": 'al<b\nclass="x">ice ok</b>',
        "F1_ml_refdef_ipv4": "[192.0.\n]: https://example.invalid\n\n[192.0.]2.8",
        "X1_bq_1oct_refdef_ipv4": "> [192.]: https://example.invalid\n\n[192.]0.2.8",
        "X2_list_1oct_refdef_ipv4": "- [192.]: https://example.invalid\n\n[192.]0.2.8",
        "X3_bq_refdef_user": "> [ali]: https://example.invalid\n\n[ali]ce",
        "A1_ent_zwsp_ipv4": "192.0.&#x200b;2.8",
        "A2_ent_named_zwsp_ipv4": "192.0.&ZeroWidthSpace;2.8",
    }
    rendered = {}
    if parsers.get("markdown_it"):
        from markdown_it import MarkdownIt
        md = MarkdownIt("commonmark")
        rendered["markdown_it_commonmark"] = {k: md.render(v) for k, v in md_samples.items()}
    if parsers.get("cmarkgfm"):
        import cmarkgfm
        rendered["cmarkgfm"] = {k: cmarkgfm.github_flavored_markdown_to_html(v) for k, v in md_samples.items()}
    if parsers.get("mistune"):
        import mistune
        rendered["mistune"] = {k: mistune.html(v) for k, v in md_samples.items()}
    if parsers.get("markdown"):
        import markdown
        rendered["python_markdown"] = {k: markdown.markdown(v) for k, v in md_samples.items()}
    out["rendered_md"] = rendered

    # 3. Test h64 under shopt -s nocasematch with uppercase hex
    p_h64 = subprocess.run(
        ["bash", "-c",
         'shopt -s nocasematch; '
         'sha256sum() { printf "%s  -\n" "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"; }; '
         'h64() { local x; [ -f "$1" ] && [ ! -L "$1" ] && x=$(sha256sum < "$1") && x=${x%% *} && [ ${#x} = 64 ] && case $x in *[!0-9a-f]*) false;; esac && printf "%s" "$x"; }; '
         'f=$(mktemp /tmp/gt_probe_A/h64test.XXXXXX); trap "rm -f $f" EXIT; h64 "$f"'],
        capture_output=True, text=True,
    )
    out["h64_nocasematch_upperhex"] = {"rc": p_h64.returncode, "stdout": p_h64.stdout}

    # 4. Extra TAG ReDoS patterns
    redos_extra = {}
    for name, payload in [
        ("tag_quoted_nospace_5000", "<a " + 'a="b"' * 5000 + "\n"),
        ("tag_kv_slash_5000", "<a " + "a=1/" * 5000 + "\n"),
        ("tag_slash_only_5000", "<a" + "/" * 5000 + "\n"),
        ("tag_eq_repeat_5000", "<a " + "x=y " * 5000 + "\n"),
    ]:
        with tempfile.TemporaryDirectory(dir="/tmp/gt_probe_A") as d:
            g = os.path.join(d, "g")
            os.mkdir(g)
            open(os.path.join(g, "03_gb_relax.err"), "w").write(payload)
            env = dict(os.environ, HOME="/home/alice")
            t0 = time.monotonic()
            p = subprocess.run([sys.executable, "-I", RD_PATH, "check", "gbrlx111_510111", g, "alice", "/home/alice", "login01.example.invalid"],
                               capture_output=True, text=True, env=env, timeout=15)
            redos_extra[name] = {"rc": p.returncode, "elapsed_s": round(time.monotonic() - t0, 4)}
    out["redos_extra"] = redos_extra

    # 5. Pull exact stdout of vcap_512_synthetic and e2e_step2_early_crash_raw_eq_red from probe 04 & 05 JSONs
    p4 = json.load(open("/tmp/gt_probe_A/probe_04_proof_ifs_shell.json"))
    p5 = json.load(open("/tmp/gt_probe_A/probe_05_redos_scaling.json"))
    out["vcap_512_exact"] = [r for r in p5["results"] if "vcap" in r["name"]]
    out["e2e_step2_early_crash_exact"] = [r for r in p4["e2e_shell_tests"] if "early_crash" in r["variant"] or "nocasematch" in r["variant"] or "nullglob_glob" in r["variant"]]

    # 6. Check if a file named `.git` inside JD fails or succeeds
    # And verify how many total views VCAP hits before stopping
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)

    print("Parsers available:", parsers)
    print("h64 under nocasematch with uppercase hex:", out["h64_nocasematch_upperhex"])
    print("redos_extra:", redos_extra)
    print("vcap_512_exact:", json.dumps(out["vcap_512_exact"], ensure_ascii=False))
    print("e2e_step2_early_crash_exact:", json.dumps(out["e2e_step2_early_crash_exact"], ensure_ascii=False, indent=2))
    if rendered:
        for eng, d in rendered.items():
            print(f"\n=== RENDERED BY {eng} ===")
            for k, v in d.items():
                print(f"  {k:28s}: {v.strip()!r}")

if __name__ == "__main__":
    main()
