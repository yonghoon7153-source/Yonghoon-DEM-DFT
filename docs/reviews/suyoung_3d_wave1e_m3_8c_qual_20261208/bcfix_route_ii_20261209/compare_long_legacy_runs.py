#!/usr/bin/env python3
"""Long-run companion to the bit proof: old-code vs new-code (both fixes off) layer-B runs of the tests.

DEVELOPMENT_DATA_ONLY · 개발 자료 · 판정 아님.  The legacy-mode runs of scripts/test_suyoung_3d_bc_fix.py
(f6 = 6c to 1 GPa · s8_0 / s8_h = 8c sz 0 / 0.5, full load + hold + unload + voxel metrics) are cached under
BCFIX_RUN_DIR keyed by the producer sha256.  The old-code runs were made before the fix (commit 1 evidence);
the new-code runs are the same configs with the fixed producer and both new arguments off.  This prints the
bitproof_bcfix.compare() verdict for each pair (expected IDENTICAL: default off = old behaviour).

    python3 compare_long_legacy_runs.py CACHE_DIR OLD_PRODUCER_SHA256 NEW_PRODUCER_SHA256 [--out FILE]
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bitproof_bcfix as bp  # noqa: E402


def find(cache, run_id, producer_sha):
    for k in sorted(cache.glob(f"legacy_{run_id}_*.key.json")):
        key = json.loads(k.read_text())
        if key.get("producer_sha256") == producer_sha and key.get("mode") == "legacy":
            stem = k.name[: -len(".key.json")]
            return cache / f"{stem}.json", cache / f"{stem}.npz", key
    raise SystemExit(f"no cached legacy run {run_id} for producer {producer_sha[:12]}")


def main(argv):
    cache, old_sha, new_sha = Path(argv[0]), argv[1], argv[2]
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else None
    res = {}
    for run_id in ("f6", "s8_0", "s8_h"):
        ja, na, ka = find(cache, run_id, old_sha)
        jb, nb, kb = find(cache, run_id, new_sha)
        if ka["cfg"] != kb["cfg"] or ka["stage4_sha256"] != kb["stage4_sha256"]:
            raise SystemExit(f"{run_id}: configs or stage-4 module differ between the two runs")
        c = bp.compare(ja, na, jb, nb)
        rec = json.loads(Path(ja).read_text())
        res[run_id] = dict(cfg=ka["cfg"], steps=[rec["steps_load"], rec["steps_hold"], rec["steps_unload"]],
                           old_receipt_sha256=bp.sha256_file(ja), new_receipt_sha256=bp.sha256_file(jb),
                           old_state_npz_sha256=bp.sha256_file(na), new_state_npz_sha256=bp.sha256_file(nb),
                           compare=c)
        print(f"LONG {run_id} steps {res[run_id]['steps']} verdict {c['verdict']} receipt_same={c['receipt_same_except_volatile']} "
              f"npz_file_same={c['npz_file_bytes_same']}")
    summary = dict(label="DEVELOPMENT_DATA_ONLY / WAVE1F_BCFIX_LONG_LEGACY", old_producer_sha256=old_sha,
                   new_producer_sha256=new_sha, runs=res,
                   all_identical=all(v["compare"]["verdict"] == "IDENTICAL" for v in res.values()))
    if out:
        out.write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"LONG end all_identical={summary['all_identical']}")
    return 0 if summary["all_identical"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
