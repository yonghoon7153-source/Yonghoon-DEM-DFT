import sys,zipfile,json
from pathlib import Path
def ids(p):
    with zipfile.ZipFile(p) as z:
        return [r.split()[0] for r in z.read("PATCH_IDS.txt").decode().splitlines() if r.strip()]
old,new=map(ids,sys.argv[1:3])
assert len(old)==101 and new[:101]==old
assert new==[row[2] for row in json.loads(Path('intake.json').read_bytes())['stack_to_source_and_patch_id']]
review_indices=[4,5,13,15,17,27,29,36,40,43,47,48,58,59,63,70,76,80,85,90,98]
assert new[84]=='c0caf60b4a3943faaa3a1acac196f91519d0c51c'
assert new[89]=='482665d4d89903af5417326e240e0f2121b721d5'
assert new[97]=='dae2785b7d6224ae679eb4a3cfc7215b28a8d2b4'
print(json.dumps(dict(prefix_match=len(old),review_patch_ids={k:new[k-1] for k in review_indices}),indent=2))

