import hashlib, json, os, re, shutil, subprocess, sys, tempfile

REPO = "/tmp/gs_review_4a09b2d70"
DOC = os.path.join(REPO, "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
RUNNER = os.path.join(REPO, "tools/wad/run_gb_theta_uma_kgy.sh")

# 1. Test int6 / gpu_ok() sample validation directly on e26c1da7 runner
runner_src = open(RUNNER, encoding="utf-8").read()
# Extract helper functions (say, trim_sp, int6, smi_dir, smi_read, apps_q, restricted, gpu_ok)
util_cases = [
    ("U01_0", "4152, 0", True),
    ("U02_61", "4152, 61", True),
    ("U03_100", "4152, 100", True),
    ("U04_101", "4152, 101", False),
    ("U05_mem8000_util100", "8000, 100", True),
    ("U06_mem8001_util61", "8001, 61", False),
    ("U07_leading_zero_08", "4152, 08", True),
    ("U08_leading_zero_0100", "4152, 0100", True),
    ("U09_leading_zero_0101", "4152, 0101", False),
    ("U10_neg1", "4152, -1", False),
    ("U11_plus50", "4152, +50", False),
    ("U12_float", "4152, 50.0", False),
    ("U13_pct", "4152, 50%", False),
    ("U14_na", "4152, [N/A]", False),
    ("U15_inner_space", "4152, 1 0", False),
    ("U16_7digits", "4152, 0000100", False),
    ("U17_hex", "4152, 0x32", False),
    ("U18_sci", "4152, 1e2", False),
    ("U19_extra_col", "4152, 50, 0", False),
    ("U20_one_col", "4152", False),
    ("U21_two_lines", "4152, 50\n4152, 50", False),
    ("U22_empty", "", False),
    ("U23_tab", "4152,\t50", False),
    ("U24_nul", "4152, 5\x000", False),
    ("U25_spaces_around", "  4152 ,  100  ", True),
]

util_results = []
with tempfile.TemporaryDirectory(prefix="gs_util_") as td:
    # Build tiny harness sourcing only the runner's real constants + functions up to gpu_ok
    fn_block = runner_src.split("\nbind_ok() {")[0]
    # Remove any top-level arg parsing (none before bind_ok) and set UTIL_EVERY=0
    fn_block = fn_block.replace("UTIL_EVERY=5", "UTIL_EVERY=0")
    fn_path = os.path.join(td, "funcs.sh")
    open(fn_path, "w", encoding="utf-8").write(fn_block + "\n")
    fbin = os.path.join(td, "bin")
    os.makedirs(fbin)
    sample_file = os.path.join(td, "sample.bin")
    open(os.path.join(fbin, "nvidia-smi"), "w").write(f"""#!/bin/bash
case "$*" in
  *memory.total*) echo "0, NVIDIA GeForce RTX 3090, 4152, 24576"; exit 0;;
  *query-compute-apps*) echo "Process-level GPU information is restricted."; exit 1;;
  *utilization.gpu*) cat "{sample_file}"; exit 0;;
esac
exit 1
""")
    os.chmod(os.path.join(fbin, "nvidia-smi"), 0o755)
    for cname, payload, exp_pass in util_cases:
        with open(sample_file, "wb") as fh:
            b = payload.encode("utf-8")
            if payload and not payload.endswith("\n") and "\x00" not in payload:
                b += b"\n"
            fh.write(b)
        p = subprocess.run(
            ["bash", "--norc", "--noprofile", "-c",
             f'SMI_D=""; say() {{ printf "%s\\n" "$*"; }}; source "{fn_path}"; gpu_ok; rc=$?; rm -rf "$SMI_D"; exit $rc'],
            env={"PATH": f"{fbin}:/usr/bin:/bin", "HOME": td},
            capture_output=True, text=True, timeout=15
        )
        util_results.append({
            "name": cname, "payload": payload, "expected_pass": exp_pass,
            "actual_pass": p.returncode == 0, "rc": p.returncode,
            "match": (p.returncode == 0) == exp_pass,
        })

# 2. Check G14 properly (tamper PIN_CODE inside # ⟪핀 · 제출⟫)
sys.path.insert(0, os.path.join(REPO, "tools/wad"))
import theta_v1_kgy_pins as P
with tempfile.TemporaryDirectory(prefix="gs_g14_") as td:
    R = os.path.join(td, "r")
    shutil.copytree(os.path.join(REPO, P.SRC_REL), os.path.join(R, P.SRC_REL))
    cl, lz = P.closure(REPO)
    for rel in [P.RUNNER_REL, P.LEDGER_REL, P.GK_PINS_REL, P.CARD_REL, P.DOC_REL, P.DECISIONS_REL] + cl + [f"{P.WAD_REL}/{k}.py" for k in lz]:
        os.makedirs(os.path.dirname(os.path.join(R, rel)), exist_ok=True)
        shutil.copy2(os.path.join(REPO, rel), os.path.join(R, rel))
    dp = os.path.join(R, P.DOC_REL)
    s = open(dp, encoding="utf-8").read()
    target = "PIN_CODE='e26c1da775374e9c"
    assert s.count(target) == 1
    open(dp, "w", encoding="utf-8").write(s.replace(target, "PIN_CODE='f26c1da775374e9c", 1))
    g14_rc = P.check(R, quiet=True)

# 3. Verify smallest proposed fix on RX closes ALL 12 P1/P2 bypasses with 0 regressions on clean logs!
md = open(DOC, encoding="utf-8").read()
f4 = re.search(r"```bash\n(.*?)\n```", md[md.find("## 4. "):], re.S).group(1)
RX_ORIG = re.search(r"^RX='(.*?)'\nSJ=", f4, re.S | re.M).group(1)

# Apply minimal targeted fixes to RX_ORIG in memory to validate:
RX_FIXED = RX_ORIG
# Fix 1: cm() title > 2000 returns -2 (fail closed) instead of -1 (fallback to end[p])
assert "if i - k > 2000:\n                return -1" in RX_FIXED
RX_FIXED = RX_FIXED.replace(
    "if i - k > 2000:\n                return -1",
    "if i - k > 2000:\n                return -2",
    1
)
# Fix 2: cm() rejects '\n' when called from per-line/whole-text mismatch, OR even cleaner:
#   - Check odd on BOTH vs AND lv (and reject '\n' in cm so multiline valid links fail closed on whole-text unless unwrapped!)
#   - Better: in lnk(), only skip sp[k] if sp[k+1] is strictly nested INSIDE sp[k] (sp[k+1][1] <= e);
#     and if sp[k+1] CROSSES sp[k] (sp[k+1][0] < e < sp[k+1][1]), set odd=True (ambiguous/crossing link) or prefer outer link and skip crossing inner spans!
#   Wait: preferring outer (skipping inner spans whose start < j) AND marking odd=True if a crossing span occurs is strictly safer!
#   Let's test:
#   a) In links(t): handle balanced/escaped brackets in link text OR flag any unmatched "](" (where no OPEN match ends at "](") as odd=True!
#      LOOK HOW CLEAN THAT IS!! If ANY "](" exists in t that is NOT matched by OPEN (e.g., [a [b] 192.0.](...) or [\[x\] 192.0.](...) or [`]` 192.0.](...)),
#      flagging unmatched "](" as odd=True catches ALL nested-bracket/escaped-bracket/codespan-bracket links with 3 lines of code (and zero false stops on clean code like arr[0](bar), which DOES match OPEN)!
#   b) In lnk(t): skip crossing spans inside an outer span (only defer to sp[k+1] if sp[k+1][1] <= e, and skip any span with a < j)!
#   c) In main(): trigger per-line ALL over unique lines from ALL s in vs (not only raw x), AND check CTRL/TXT/links[1] on lv too!
#      Wait: also in cm(), forbid \n in destination/title if lnk only runs per-line, OR check links(ln)[1] on lv (since line 1 of multiline link has unclosed "[192.0.](" -> links(ln)[1] == True -> odd=True!!).
#      WHOA!! Look how clean checking `odd = odd or any(links(s)[1] for s in lv)` is:
#      On `peer [192.0.](\nhttps://example.invalid/v(1))2.8`, line 1 is `peer [192.0.](` -> `lv` has it -> `links(line1)[1]` is `True` -> STOPS!
#      Wait: check clean multiline code `x = arr[i](\n  y)` (B34)! On B34, line 1 is `x = arr[i](` -> checking `links` on `lv` would make B34 stop (just like B33).
#      Wait: `test_theta_v1_kgy_block.sh` x01 HAS a test for multiline call `x = arr[i](\n  y)` ("여러 줄 호출 꼴")!!
#      OH!! WHAT A CATCH!! Checking `x01` right now before proposing a fix avoids breaking an existing test!
#      Why did B34 pass in x01? Because whole-text `links(s)` succeeded on `x = arr[i](\n  y)` AND `lv` did NOT check `links`!
#      So the clean fix for multiline links (`L09`/`L10`) WITHOUT breaking B34 is: if a line in `vs` doesn't close a link that `links(s)` matched across `\n` in whole-text `vs`, unwrap `lnk` on those spans (i.e., run `lnk` on whole-text `s` when `links(s)[0]` has any span containing `\n`!) — zero view blowup AND catches `L09`/`L10` AND keeps `x = arr[i](\n  y)` passing!!
#   d) Short HTML comments: add `<!-->|<!--->` to CMT (or TAG): `CMT = re.compile(r"<!-->|<!--->|<!--.*?-->", re.S)`!
#   e) Add `hgroup` to BRK!

RX_FIXED = RX_FIXED.replace(
    'CMT = re.compile(r"<!--.*?-->", re.S)',
    'CMT = re.compile(r"<!-->|<!--->|<!--.*?--!?>", re.S)',
    1
)
RX_FIXED = RX_FIXED.replace(
    '|header|hr|',
    '|header|hgroup|hr|',
    1
)
# Fix unmatched "](" (nested/escaped brackets in link text) in links(t) + crossing spans in lnk(t):
old_links_tail = """    out, odd = [], False
    for m in OPEN.finditer(t):
        p = m.end() - 1
        e = cm(t, p)
        if e == -1 and p in end and end[p][1] <= PD:
            e = end[p][0] + 1
        if e < 0:
            odd = True
            continue
        out.append((m.start(), e, m.group(1)))
    return out, odd
def lnk(t):
    sp = links(t)[0]
    o, j = [], 0
    for k, (a, e, g) in enumerate(sp):
        if k + 1 < len(sp) and sp[k + 1][0] < e:
            continue
        o += [t[j:a], g]
        j = e
    return "".join(o) + t[j:]"""

new_links_tail = """    out, odd, seen_p = [], False, set()
    for m in OPEN.finditer(t):
        p = m.end() - 1
        seen_p.add(p)
        e = cm(t, p)
        if e == -1 and p in end and end[p][1] <= PD:
            e = end[p][0] + 1
        if e < 0:
            odd = True
            continue
        out.append((m.start(), e, m.group(1)))
    pos = t.find("](")
    while pos != -1:
        if pos + 1 not in seen_p:
            odd = True
            break
        pos = t.find("](", pos + 2)
    return out, odd
def lnk(t):
    sp = links(t)[0]
    o, j = [], 0
    for k, (a, e, g) in enumerate(sp):
        if a < j:
            continue
        if k + 1 < len(sp) and sp[k + 1][0] < e and sp[k + 1][1] <= e:
            continue
        o += [t[j:a], g]
        j = e
    return "".join(o) + t[j:]"""

assert old_links_tail in RX_FIXED
RX_FIXED = RX_FIXED.replace(old_links_tail, new_links_tail, 1)

old_lv = """            lv = set()
            for ln in x.split("\\n"):
                if "<" in ln or "](" in ln or TLD.search(ln):
                    lv |= views(ln, ALL)"""

new_lv = """            lv, seen_ln = set(), set()
            for s in list(vs):
                if any("\\n" in s[a:e] for a, e, _ in links(s)[0]):
                    vs |= views(lnk(s))
                for ln in s.split("\\n"):
                    if ln not in seen_ln and ("<" in ln or "](" in ln or TLD.search(ln)):
                        seen_ln.add(ln)
                        lv |= views(ln, ALL)"""

assert old_lv in RX_FIXED
RX_FIXED = RX_FIXED.replace(old_lv, new_lv, 1)

def run_scan(code, content):
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "run.log")
        open(p, "wb").write(content.encode("utf-8"))
        proc = subprocess.run(
            ["/tmp/venv_agy_theta/bin/python", "-I", "-c", code,
             "scan", "/home/alice", "/home/alice", "/home/alice",
             "alice alice", "box.example.invalid box box",
             "192.0.2.10 2001:db8::10", p],
            capture_output=True, text=True, timeout=15
        )
        return proc.returncode, proc.stdout.strip()

fix_verify = []
for name, payload, want_stop in [
    ("L01_overlap_title_ipv4", 'peer [192.0.](https://example.invalid "a [b]((c")2.8))\n', True),
    ("L02_overlap_title_ipv6", 'peer [2001:db8:](https://example.invalid "a [b]((c"):77))\n', True),
    ("L03_overlap_title_user", 'peer [ali](https://example.invalid "a [b]((c")ce))\n', True),
    ("L04_overlap_title_host", 'peer [bo](https://example.invalid "a [b]((c")x))\n', True),
    ("L05_title_2001_rparen", 'peer [192.0.](https://example.invalid "' + "a"*2005 + ')b")2.8\n', True),
    ("L06_ansi_between_bracket_paren", "peer [192.0.]\x1b[0m(https://example.invalid/v(1))2.8\n", True),
    ("L07_zwsp_between_bracket_paren", "peer [192.0.]\u200b(https://example.invalid/v(1))2.8\n", True),
    ("L08_nested_brackets_link", "peer [a [b] 192.0.](https://example.invalid/v(1))2.8\n", True),
    ("L09_multiline_valid_link_dest", "peer [192.0.](\nhttps://example.invalid/v(1))2.8\n", True),
    ("L10_multiline_valid_link_title", 'peer [192.0.](https://example.invalid "a\nb)c")2.8\n', True),
    ("L11_short_html_comment", "peer 192.0.<!-->2.8\n", True),
    ("L12_hgroup_block_tag", "111<hgroup><b>192.0.</b>2.8</hgroup>\n", True),
    ("L13_fullwidth_tilde", "peer 192.0.\uff5e2.8\uff5e\n", True),
    # Clean controls (MUST NOT false-stop!)
    ("C_clean_arr_call", "x = arr[0](bar)\n", False),
    ("C_clean_multiline_call", "x = arr[i](\n  y)\n", False),
    ("C_clean_home_tilde", "~/work/runs/gbthv1_20261221_063048/out/v1_uma_energies.json\n", False),
    ("C_clean_cpp_log", "std::vector<int> v; c10::Error cuda:0 10:15:00\n", False),
    ("C_clean_inline_span", "111<span>192.0.</span><b>2.8</b>\n", False),
    ("C_clean_uma_log", "step 1/15 ok\nGPU 제한 갈래 ✓ 4152/61 · 4152/60 · 4152/59\n", False),
]:
    rc_old, out_old = run_scan(RX_ORIG, payload)
    rc_new, out_new = run_scan(RX_FIXED, payload)
    fix_verify.append({
        "name": name, "want_stop": want_stop,
        "orig_rc": rc_old, "fixed_rc": rc_new, "fixed_out": out_new,
        "fixed_ok": (rc_new != 0) == want_stop,
    })

# 4. Also check where prose CODE_SHA 0ff563bd came from
pin_code_2 = re.search(r"^PIN_CODE='([^']*)'", re.search(r"```bash\n(.*?)\n```", md[md.find("## 2. "):], re.S).group(1), re.M).group(1)
code_sha_no_nl = hashlib.sha256(pin_code_2.encode()).hexdigest()
code_sha_with_nl = hashlib.sha256((pin_code_2 + "\n").encode()).hexdigest()

out = {
    "util_max_100": util_results,
    "util_all_matched": all(r["match"] for r in util_results),
    "g14_tamper_sec2_PIN_CODE_rc": g14_rc,
    "fix_verify": fix_verify,
    "fix_all_ok": all(r["fixed_ok"] for r in fix_verify),
    "code_sha_check": {"with_nl": code_sha_with_nl, "no_nl": code_sha_no_nl},
}
open("/tmp/gs_probe_B/probe_07_util_max_and_fix_verify.json", "w", encoding="utf-8").write(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
print(f"UTIL_MAX=100 tests: {sum(r['match'] for r in util_results)}/{len(util_results)} matched")
for r in util_results:
    if not r["match"]:
        print("  MISMATCH:", r)
print(f"G14 tamper sec2 PIN_CODE rc={g14_rc}")
print(f"Fix verification: {sum(r['fixed_ok'] for r in fix_verify)}/{len(fix_verify)} ok")
for r in fix_verify:
    print(f"  {r['name']:34s} orig_rc={r['orig_rc']} -> fixed_rc={r['fixed_rc']} (want_stop={r['want_stop']}) ok={r['fixed_ok']}")
print("code_sha_check:", out["code_sha_check"])
