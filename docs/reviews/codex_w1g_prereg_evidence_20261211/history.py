"""Run outside the isolated checkout, after intake.py. Supply the previous and current input ZIPs and the preceding review ZIP."""
import json
import sys
import zipfile
from pathlib import Path

def ids(path):
    with zipfile.ZipFile(path) as bundle:
        return [line.split()[0] for line in bundle.read("PATCH_IDS.txt").decode().splitlines() if line.strip()]

old,new,review=map(ids,sys.argv[1:4])
assert len(old)==109 and len(new)==113 and new[:109]==old and len(review)==1
prior=Path("iso/docs/reviews/codex_w1f_res2_evidence_20261211/history.json")
review_ids=json.loads(prior.read_bytes())["review_patch_ids"]
assert len(review_ids)==23 and review[0]==new[109]
review_ids["110"]=review[0]
assert all(new[int(n)-1]==v for n,v in review_ids.items())
assert new==[row[2] for row in json.loads(Path("intake.json").read_bytes())["stack_to_source_and_patch_id"]]
print(json.dumps({"previous_patches_checked":len(old),"preserved_review_ids":review_ids,"verified":len(review_ids)},indent=2))
