import sys,zipfile,json
from pathlib import Path
def ids(p):
    with zipfile.ZipFile(p) as z:
        return [r.split()[0] for r in z.read("PATCH_IDS.txt").decode().splitlines() if r.strip()]
old,new=map(ids,sys.argv[1:3])
assert len(old)==84 and new[:84]==old
assert new==[row[2] for row in json.loads(Path('intake.json').read_bytes())['stack_to_source_and_patch_id']]
review_indices=[4,5,13,15,17,27,29,36,40,43,47,48,58,59,63,70,76,80,85]
assert new[84]=='c0caf60b4a3943faaa3a1acac196f91519d0c51c'
print(json.dumps(dict(prefix_match=len(old),review_patch_ids={k:new[k-1] for k in review_indices}),indent=2))
