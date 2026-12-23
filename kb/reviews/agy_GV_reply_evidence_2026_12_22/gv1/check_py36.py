# Check Python 3.6 syntax & stdlib compatibility of BOTH GV and rd.py using AST inspection!
import ast, re

md = open("/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md", encoding="utf-8").read()
gv_src = re.search(r"^GV='(.*?)'$", md, re.M | re.S).group(1)
rd_src = re.search(r"cat > \"\$TMP/rd\.py\" <<'PY' &&\n(.*?)\nPY\n", md, re.S).group(1)

for name, src in [("GV", gv_src), ("rd.py", rd_src)]:
    print(f"=== Python 3.6 AST check: {name} ===")
    tree = ast.parse(src, feature_version=(3, 6))
    print(f"  ast.parse(feature_version=(3,6)): OK")
    # Check for 3.7+ stdlib methods/kwargs: capture_output, text=, removeprefix, removesuffix, dict |, walrus, etc.
    calls = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = ast.unparse(node.func)
            kws = [k.arg for k in node.keywords]
            if any(k in ("capture_output", "text") for k in kws):
                print(f"  WARN 3.7+ kwarg in {fn}: {kws}")
            if any(s in fn for s in ("removeprefix", "removesuffix", "fromisoformat", "reconfigure")):
                print(f"  WARN 3.7+ method: {fn}")
            calls.append((fn, kws))
        elif isinstance(node, ast.Import):
            print("  imports:", [a.name for a in node.names])
    # Also check regex flags/patterns and open() calls without explicit encoding
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "open":
            args = [ast.unparse(a) for a in node.args]
            kws = [(k.arg, ast.unparse(k.value)) for k in node.keywords]
            print(f"  open({args}, {kws})")
