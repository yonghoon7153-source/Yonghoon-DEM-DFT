"""Compare lexical boundary and visible-tag sets in the two frozen documents."""
from pathlib import Path
import sys,re,json,hashlib
root=Path(sys.argv[1])/'kb/projects'
defs={'A':'dem_req03_stage2_fetch_block_v2_2026_12_15.md','T':'dem_req03_theta_v1_kgy_blocks_2026_12_16.md'}
out={}
for k,path in defs.items():
    s=(root/path).read_text(encoding='utf8')
    def get(which):
        names=re.search('^'+which+r' = re.compile\(r?"</\?\(\?:([^)]*)\)',s,re.M)[1].split('|')
        assert len(names)==len(set(names))
        return set(names)
    brk=get('BRK')
    vis=get('VIS')
    assert len(brk)==64 and len(vis)==57
    out[k]=dict(brk=sorted(brk),vis=sorted(vis),brk_only=sorted(brk-vis),vis_only=sorted(vis-brk))
assert out['A']==out['T']
assert len(out['A']['brk_only'])==17
print(json.dumps(out,indent=2))
