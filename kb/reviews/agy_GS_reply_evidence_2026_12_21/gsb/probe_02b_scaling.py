import json, os, re, time

REPO = "/tmp/gs_review_4a09b2d70"
DOC = os.path.join(REPO, "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
md = open(DOC, encoding="utf-8").read()
idx = md.find("## 4. ")
f4 = re.search(r"```bash\n(.*?)\n```", md[idx:], re.S).group(1)
RX_CODE = re.search(r"^RX='(.*?)'\nSJ=", f4, re.S | re.M).group(1)
ns = {}
exec(RX_CODE.split("\ntry:\n    sys.exit")[0], ns)

# Test scaling of links(), lnk(), and views(ln, ALL) on adversarial inputs
scaling = []
for n in (100, 200, 400, 800, 1600):
    # Pattern 1: nested valid links up to depth 32 + many outer unclosed: '[a](x "'*n + '")'*n
    s1 = '[a](x "' * n + '")' * n
    t0 = time.perf_counter()
    sp, odd = ns["links"](s1)
    t1 = time.perf_counter()
    try:
        v = ns["views"](s1, ns["ALL"])
        vc = len(v)
        err = None
    except Exception as e:
        vc = -1
        err = f"{type(e).__name__}: {e}"
    t2 = time.perf_counter()
    scaling.append({
        "pattern": "title_chain", "n": n, "len": len(s1),
        "links_ms": round((t1 - t0) * 1000, 2),
        "views_ALL_ms": round((t2 - t1) * 1000, 2),
        "views_count": vc, "odd": odd, "err": err,
    })

for n in (50, 100, 200, 400, 800):
    # Pattern 2: '[a](' * n + 'x' * (n * 10)  -- does cm() do O(n^2)?
    # Note: '(' inside [a]( hits d>32 after 33 steps!
    # What if NO '(' after [a](? Put [a]( followed by 2000-char title? No, each [a]( has '('.
    # Wait: what about '[a](x ' * n + '"' + 'a'*1999? Each [a]( sees 'x', then space, then '"', scans 2000 chars -> O(n * 2000)!
    # What about '[a](<' + 'a'*10000 + ' [a](<' ...? '<' stops '<...>' scan at next '<'!
    # What about '[a](https://example.invalid "' + 'a'*1990 + '")' repeated n times?
    # What about 31 nested '[a](a' + 'x'*10000?
    s2 = '[a](x "' + ' [b](y' * n + '")'
    t0 = time.perf_counter()
    sp, odd = ns["links"](s2)
    t1 = time.perf_counter()
    try:
        v = ns["views"](s2, ns["ALL"])
        vc = len(v)
        err = None
    except Exception as e:
        vc = -1
        err = f"{type(e).__name__}: {e}"
    t2 = time.perf_counter()
    scaling.append({
        "pattern": "title_with_inner_opens", "n": n, "len": len(s2),
        "links_ms": round((t1 - t0) * 1000, 2),
        "views_ALL_ms": round((t2 - t1) * 1000, 2),
        "views_count": vc, "odd": odd, "err": err,
    })

for n in (5, 10, 20, 30, 32, 33, 64, 128):
    # Pattern 3: nested valid links with balanced parens: '[[...' or '[a](http://x/' + '[b](y)' ...
    # Actually nested links: '['*n + 'x' + '](https://example.invalid)'*n
    s3 = '[' * n + 'x' + '](https://example.invalid)' * n
    t0 = time.perf_counter()
    sp, odd = ns["links"](s3)
    t1 = time.perf_counter()
    try:
        v = ns["views"](s3, ns["ALL"])
        vc = len(v)
        err = None
    except Exception as e:
        vc = -1
        err = f"{type(e).__name__}: {e}"
    t2 = time.perf_counter()
    scaling.append({
        "pattern": "nested_link_brackets", "n": n, "len": len(s3),
        "links_ms": round((t1 - t0) * 1000, 2),
        "views_ALL_ms": round((t2 - t1) * 1000, 2),
        "views_count": vc, "odd": odd, "err": err,
    })

# Pattern 4: Check 512-view cap explosion on a single line with nested links + other markup!
cap_tests = []
for depth in (5, 10, 15, 20):
    s = "<div><b>*a* _b_ ~c~ `d` <!--e--> \x1b[31mf\x1b[0m &#65; __g__ " + "[" * depth + "x" + "](https://example.invalid/v(1))" * depth + "</div>"
    t0 = time.perf_counter()
    try:
        v = ns["views"](s, ns["ALL"])
        vc, err = len(v), None
    except Exception as e:
        vc, err = -1, f"{type(e).__name__}: {e}"
    t1 = time.perf_counter()
    cap_tests.append({"depth": depth, "len": len(s), "views": vc, "err": err, "ms": round((t1 - t0) * 1000, 2)})

# Pattern 5: Check nested links inside parentheses with depth=31 + length scaling (cm O(n^2) test)
# Suppose s = '[a]( ' * 500 + '"' + 'a'*1999 (all 500 open links see space -> skip -> no, space ends dest, then next char is '[' which is not quote!)
# Wait: what if s = '[a](x ' + ' ' * k + '"t")' ? Multiple '[a](' in front won't cross '['.
# What about '[a](x)' inside a single line? Wait: what about '[a](<https://example.invalid/' + 'a'*50000 + '>)'?
# Wait: what if '[a](' has NO '(' inside the rest of the string? Only 1 '[a]('.
# What if s = '[a](' + 'x' * m + ')' repeated? No, ')' closes it.
# What if s = '[a](x' * m where m <= 32, followed by 'y' * 50000? 32 * 50000 = 1.6M steps.
# What if s = '[a](' + 'a' * 5000 + ')' ... wait what about '([a](x)' * 500?
# Wait: what about '[a](https://example.invalid "' + 'a'*1500 + ' [b](x "' + 'a'*1500 ... -> EACH [b](x " scans 2000 chars!
for n in (50, 100, 200, 400):
    s5 = '[a](x "' * n + 'b' * 2000 + '")' * n
    t0 = time.perf_counter()
    sp, odd = ns["links"](s5)
    t1 = time.perf_counter()
    scaling.append({
        "pattern": "title_2k_chain", "n": n, "len": len(s5),
        "links_ms": round((t1 - t0) * 1000, 2),
        "spans": len(sp), "odd": odd,
    })

out = {"scaling": scaling, "cap_tests": cap_tests}
open("/tmp/gs_probe_B/probe_02b_scaling.json", "w", encoding="utf-8").write(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
print("=== SCALING ===")
for r in scaling:
    print(f"  {r['pattern']:24s} n={r['n']:4d} len={r['len']:6d} links={r['links_ms']:7.2f}ms views_ALL={r.get('views_ALL_ms', '-'):>7} views={r.get('views_count', '-'):>4} err={r.get('err')}")
print("=== 512 VIEW CAP TESTS ===")
for r in cap_tests:
    print(f"  depth={r['depth']:2d} len={r['len']:4d} views={r['views']:4d} ms={r['ms']:7.2f} err={r['err']}")
