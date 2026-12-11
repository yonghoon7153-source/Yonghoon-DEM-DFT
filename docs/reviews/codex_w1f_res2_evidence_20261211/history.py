"""Usage in the intake directory: history.py PRACTICE19 PRACTICE20 ORIGINAL_REVIEW22 ORIGINAL_REVIEW23."""
import json, sys, zipfile
from pathlib import Path

def patch_ids(archive):
    with zipfile.ZipFile(archive) as bundle:
        return [row.split()[0] for row in bundle.read("PATCH_IDS.txt").decode().splitlines() if row.strip()]

old, new, review22, review23 = map(patch_ids, sys.argv[1:])
assert len(old) == 103 and len(new) == 109 and new[:103] == old
prior_evidence = Path("iso/docs/reviews/codex_w1f_res_evidence_20261211")
earlier = json.loads((prior_evidence/"history.json").read_bytes())["review_patch_ids"]
assert len(earlier) == 21
assert len(review22) == len(review23) == 1
earlier.update({"105": review22[0], "107": review23[0]})
assert all(new[int(i)-1] == expected for i,expected in earlier.items())
assert new == [c[2] for c in json.loads(Path("intake.json").read_bytes())["stack_to_source_and_patch_id"]]
print(json.dumps({"previous_prefix":103, "review_patch_ids_verified":23, "review_patch_ids":earlier}, indent=2))
