#!/usr/bin/env python3
"""Probe 01: Verify exact pins/hashes and replay ALL GS-A findings against bd8e7d0cf rd.py."""
import hashlib, json, os, re, subprocess, sys, tempfile

DOC = "/tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md"
TEST_SH = "/tmp/gt_review_bd8e7d0cf/tools/wad/test_stage2_fetch_block_v2.sh"
OUT_JSON = "/tmp/gt_probe_A/probe_01_gs_closure.json"

def extract_block_and_rd():
    txt = open(DOC, encoding="utf-8").read()
    m = re.search(r"```bash\n(.*?)\n```", txt, re.S)
    assert m, "bash block not found"
    block = m.group(1) + "\n"
    bfp = hashlib.sha256(block.encode("utf-8")).hexdigest()[:16]
    m2 = re.search(r"cat > \"\$TMP/rd\.py\" <<'PY' &&\n(.*?)\nPY\n", block, re.S)
    assert m2, "rd.py heredoc not found"
    rd_src = m2.group(1) + "\n"
    tsh_sha = hashlib.sha256(open(TEST_SH, "rb").read()).hexdigest()[:16]
    return block, bfp, rd_src, tsh_sha

def run_rd_check(rd_path, files, user="alice", host="login01.example.invalid", home="/home/alice"):
    with tempfile.TemporaryDirectory(dir="/tmp/gt_probe_A") as d:
        g = os.path.join(d, "g")
        os.mkdir(g)
        for name, data in files.items():
            if isinstance(data, str):
                data = data.encode("utf-8", "surrogateescape")
            with open(os.path.join(g, name), "wb") as f:
                f.write(data)
        env = dict(os.environ, HOME=home)
        p = subprocess.run(
            [sys.executable, "-I", rd_path, "check", "gbrlx111_510111", g, user, home, host],
            capture_output=True, env=env, text=False,
        )
        out = p.stdout.decode("utf-8", "replace")
        err = p.stderr.decode("utf-8", "replace")
        return p.returncode, out, err

def main():
    block, bfp, rd_src, tsh_sha = extract_block_and_rd()
    rd_path = "/tmp/gt_probe_A/rd_bd8e7d0cf.py"
    with open(rd_path, "w", encoding="utf-8") as f:
        f.write(rd_src)

    # All GS-A counterexamples (RFC test addresses ONLY!)
    cases = [
        # S1: invisible tags in BRK + hidden boxes + HTML5 blocks
        ("S1_codex_br_link", {"03_gb_relax.err": "111<br><b>192.0.</b><link rel=x>2.8\n"}),
        ("S1_div_link", {"03_gb_relax.err": "<div>111</div><div>192.0.<link>2.8</div>\n"}),
        ("S1_div_param", {"03_gb_relax.err": "<div>111</div><div>192.0.<param>2.8</div>\n"}),
        ("S1_div_base", {"03_gb_relax.err": "<div>111</div><div>192.0.<base>2.8</div>\n"}),
        ("S1_div_col", {"03_gb_relax.err": "<div>111</div><div>192.0.<col>2.8</div>\n"}),
        ("S1_style_box", {"03_gb_relax.err": "<style>111</style>192.0.<b>2.8</b>\n"}),
        ("S1_script_box", {"03_gb_relax.err": "<script>111</script>192.0.<b>2.8</b>\n"}),
        ("S1_template_box", {"03_gb_relax.err": "<template>111</template>192.0.<b>2.8</b>\n"}),
        ("S1_title_box", {"03_gb_relax.err": "<title>111</title>192.0.<b>2.8</b>\n"}),
        ("S1_textarea", {"03_gb_relax.err": "<textarea>111</textarea>192.0.<b>2.8</b>\n"}),
        ("S1_hgroup", {"03_gb_relax.err": "<hgroup>111</hgroup>192.0.<b>2.8</b>\n"}),
        ("S1_noscript_block", {"03_gb_relax.err": "<noscript>111</noscript>192.0.<b>2.8</b>\n"}),
        # S2: EMX 'o' / 'p'
        ("S2_codex_code_label", {"03_gb_relax.err": "job_111_`2001:d`b8:0:0:0:0:0:_7_\n"}),
        ("S2_agy_ems_pair_user", {"03_gb_relax.err": "<b>111</b>_<i>IBB</i><b>__TEST__</b>alice\n"}),
        ("S2_agy_ems_pair_v6", {"03_gb_relax.err": "<b>111</b>_<i>2001</i>:d<b>__b__</b>8:0:0:0:0:0:7\n"}),
        # S3: Markdown links + crossing spans + >2k title
        ("S3_codex_plain_link", {"03_gb_relax.err": "111<br>[192.0.](https://example.invalid)2.8\n"}),
        ("S3_md_paren", {"03_gb_relax.err": "[192.0.](https://example.invalid/a(b)c)2.8\n"}),
        ("S3_md_ref", {"03_gb_relax.err": "[r]: https://example.invalid\n[192.0.][r]2.8\n"}),
        ("S3_md_img", {"03_gb_relax.err": "![192.0.](https://example.invalid/x.png)2.8\n"}),
        ("S3_crossing_span", {"03_gb_relax.err": 'peer [192.0.](https://example.invalid "a [b]((c")2.8))\n'}),
        ("S3_over_2k_title", {"03_gb_relax.err": 'peer [192.0.](https://example.invalid "' + "a"*2005 + '")2.8\n'}),
        ("S3_entity_link", {"03_gb_relax.err": "111<br>[192&period;0.](https://example.invalid)2&#46;8\n"}),
        # S8: SPC VT/FF/NEL + NFKC
        ("S8_ff_label", {"03_gb_relax.err": "111\x0c192.0.<b>2.8</b>\n"}),
        ("S8_vt_label", {"03_gb_relax.err": "111\x0b192.0.<b>2.8</b>\n"}),
        ("S8_nel_label", {"03_gb_relax.err": "111\u0085192.0.<b>2.8</b>\n"}),
        ("S8_nfkc_tilde", {"03_gb_relax.err": "peer 192.0.\uff5e2.8\uff5e\n"}),
        # S15: RAWH + HTML5 + short comments
        ("S15_pi", {"03_gb_relax.err": "192.0.<?pi?>2.8\n"}),
        ("S15_decl", {"03_gb_relax.err": "192.0.<!DOCTYPE html>2.8\n"}),
        ("S15_cdata", {"03_gb_relax.err": "192.0.<![CDATA[x]]>2.8\n"}),
        ("S15_short_cmt1", {"03_gb_relax.err": "192.0.<!-->2.8\n"}),
        ("S15_short_cmt2", {"03_gb_relax.err": "192.0.<!--->2.8\n"}),
        ("S15_html5_slash", {"03_gb_relax.err": "192.0.<b/class=x>2.8\n"}),
        ("S15_html5_nospace", {"03_gb_relax.err": '192.0.<b class="x"id="y">2.8\n'}),
        # S16: filename form
        ("S16_dash_file", {"-note.txt": "clean line\n"}),
        ("S16_paren_file", {"notes(1).log": "clean line\n"}),
        # S17: + w witness
        ("S17_plus_w", {"03_gb_relax.err": "111<br><b id=* class=_>192.0.</b>2.8\n"}),
    ]

    results = []
    for name, files in cases:
        rc, out, err = run_rd_check(rd_path, files)
        results.append({
            "case": name,
            "rc": rc,
            "stopped": rc != 0,
            "has_view_hit": ("IP 주소 꼴이 있다" in out) or ("계정 이름이 남았다" in out) or ("호스트 이름이 남았다" in out),
            "has_guard_hit": "서식이 주소 꼴" in out,
            "has_unp_hit": "못 읽은 서식이 있다" in out,
            "has_name_hit": "인계 규약 꼴" in out,
            "stdout": out.strip(),
            "stderr": err.strip(),
        })

    summary = {
        "block_fp16": bfp,
        "block_fp16_expected": "7564d9a086718064",
        "block_fp_match": bfp == "7564d9a086718064",
        "test_sh_fp16": tsh_sha,
        "test_sh_fp16_expected": "8f98a0ee3f02c47b",
        "test_sh_fp_match": tsh_sha == "8f98a0ee3f02c47b",
        "total": len(results),
        "all_stopped": all(r["stopped"] for r in results),
        "results": results,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"block_fp={bfp} (match={summary['block_fp_match']}), test_sh_fp={tsh_sha} (match={summary['test_sh_fp_match']})")
    print(f"GS-A closure: {sum(r['stopped'] for r in results)}/{len(results)} stopped")
    for r in results:
        if not r["stopped"]:
            print("  FAIL TO STOP:", r["case"])
        else:
            flags = [k for k in ("has_view_hit", "has_guard_hit", "has_unp_hit", "has_name_hit") if r[k]]
            print(f"  OK {r['case']:25s} rc={r['rc']} {flags}")

if __name__ == "__main__":
    main()
