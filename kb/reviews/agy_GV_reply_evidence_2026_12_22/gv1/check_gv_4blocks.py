import hashlib, re, difflib

def extract_fences(path):
    txt = open(path, encoding='utf-8').read()
    blocks = []
    lines = txt.splitlines(True)
    in_b = False
    start = 0
    buf = []
    heading = ''
    for idx, line in enumerate(lines, 1):
        if line.startswith('##'):
            heading = line.strip()
        if not in_b and line.startswith('```bash'):
            in_b = True
            start = idx + 1
            buf = []
        elif in_b and line.startswith('```'):
            in_b = False
            content = ''.join(buf)
            h = hashlib.sha256(content.encode('utf-8')).hexdigest()[:16]
            gv_m = re.search(r"^GV='(.*?)'$", content, re.M | re.S)
            gv = gv_m.group(1) if gv_m else None
            nmr_m = re.search(r"NMR='([^']*)'", content)
            vwr_m = re.search(r"VWR='([^']*)'", content)
            gvfn_m = re.search(r"gv\(\) \{.*?\}", content)
            blocks.append((heading, start, idx-1, h, gv, nmr_m.group(1) if nmr_m else None, vwr_m.group(1) if vwr_m else None, gvfn_m.group(0) if gvfn_m else None))
        elif in_b:
            buf.append(line)
    return blocks

for label, path in [
    ('stage2_new', '/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md'),
    ('theta_new', '/tmp/gv_agy_1957613ef/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md'),
    ('stage2_old', '/tmp/gv_agy_old_39c993af3/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md'),
]:
    print(f'=== {label} ===')
    for h, s, e, dig, gv, nmr, vwr, gvfn in extract_fences(path):
        gv_dig = hashlib.sha256(gv.encode()).hexdigest()[:16] if gv else None
        print(f'  {h} | L{s}-{e} | sha16={dig} | gv_sha16={gv_dig}')
        if nmr: print(f'    NMR={nmr}')
        if vwr: print(f'    VWR={vwr}')
        if gvfn: print(f'    gv()={gvfn}')

s2 = extract_fences('/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md')
th = extract_fences('/tmp/gv_agy_1957613ef/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md')
gvs = [(f's2:{h}', gv) for h,_,_,_,gv,_,_,_ in s2 if gv] + [(f'th:{h}', gv) for h,_,_,_,gv,_,_,_ in th if gv]
print('=== GV DIFFS ===')
base_name, base_gv = gvs[0]
for name, gv in gvs:
    eq = (gv == base_gv)
    print(f'  {name} == {base_name}: {eq} (len={len(gv)})')
    if not eq:
        print(''.join(difflib.unified_diff(base_gv.splitlines(True), gv.splitlines(True), base_name, name)))
