"""Use after intake.py. Arguments: preceding input ZIP, current input ZIP, preceding review ZIP."""
import json
import sys
import zipfile
from pathlib import Path

def ids(path):
    with zipfile.ZipFile(path) as archive:
        return [r.split()[0] for r in archive.read("PATCH_IDS.txt").decode().splitlines() if r.strip()]

previous, current, last_review = map(ids, sys.argv[1:4])
assert len(previous) == 154 and len(current) == 159 and current[:154] == previous
assert last_review == ["2f714026729ed2e54f8b56e9a5a5c7ab9b8d0dbd"] == current[154:155]
prior = Path("iso/docs/reviews/codex_coat3b0_r2impl2_evidence_20261213/history.json")
review_ids = json.loads(prior.read_bytes())["preserved_review_ids"]
assert len(review_ids) == 36
review_ids["155"] = last_review[0]
assert all(current[int(n)-1] == v for n, v in review_ids.items())
rows = json.loads(Path("intake.json").read_bytes())["stack_to_source_and_patch_id"]
assert current == [row[2] for row in rows]
print(json.dumps(dict(previous_patches_checked=len(previous), preserved_review_ids=review_ids, verified=len(review_ids)), indent=2))
