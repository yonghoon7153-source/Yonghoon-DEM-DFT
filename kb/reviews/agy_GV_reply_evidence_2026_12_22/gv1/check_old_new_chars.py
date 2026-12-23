import os, re

# Check ALL non-comment strings in stage2 old collect block for chars outside SYM
SYM = "§°±²³¹½·Å×÷ΔΣαβδεθστ–—…′⁻₀₁₂₄₅₆ℹ→↔∈−∓√∥≈≠≡≤≥⏩①②③④⑤⑥⑦⑧⑨⑩⑫⑬ⓐ─▏▎▍▌▋▊▉█⚠⛔✅✓✗⟂⟨⟩"
def odd(t):
    return sorted(set("U+%04X(%s)" % (ord(c), c) for c in t if not (" " <= c <= "~" or c in "\t\r\n" or "\uac00" <= c <= "\ud7a3" or c in SYM)))

old_md = open("/tmp/gv_agy_old_39c993af3/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md", encoding="utf-8").read()
lines = old_md.splitlines()
old_blk = "\n".join(lines[438:1312])
print("OLD collect block odd chars:", odd(old_blk))
for ch_desc in odd(old_blk):
    cp = int(ch_desc[2:6], 16)
    ch = chr(cp)
    for i in range(438, 1312):
        if ch in lines[i]:
            print(f"  OLD L{i+1}: {lines[i][:140]}")
            break

new_md = open("/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md", encoding="utf-8").read()
nlines = new_md.splitlines()
new_blk = "\n".join(nlines[249:686])
print("NEW collect block odd chars:", odd(new_blk))
for ch_desc in odd(new_blk):
    cp = int(ch_desc[2:6], 16)
    ch = chr(cp)
    for i in range(249, 686):
        if ch in nlines[i]:
            print(f"  NEW L{i+1}: {nlines[i][:140]}")
            break

# Also check if watch_qe_chain_ibb.sh writes any files to job dir
w = open("/tmp/gv_agy_1957613ef/tools/electronic/watch_qe_chain_ibb.sh", encoding="utf-8").read()
print("watch_qe_chain_ibb.sh file redirects:", re.findall(r'(?<!2)>{1,2}\s*\S+', w)[:30])
