#!/bin/bash
set -u
C=~/wad23_refin_code_1207; B=~/wad_followup_23run_1206; SRC=$B/out_wad_followup_23run; DST=$B/out_wad_followup_23run_refin_w2302b
S=docs/reviews/wad_23run_w2302b_amendment_20261207/server
cd "$C" || exit 2
python3 -I $S/w23_continuity.py "$B" "$SRC" c05d630d > w2302b_continuity.txt 2>&1
tail -n 1 w2302b_continuity.txt | grep -qx CONTINUITY_OK || { echo "STOP: 연속 확인 실패 — 재확정 안 함"; exit 3; }
[ -e "$DST" ] && { echo "STOP: 새 출력 폴더가 이미 있음"; exit 4; }
( cd "$SRC" && find . -type f -print0 | sort -z | xargs -0 sha256sum ) > w2302b_src_before.sha256
rc=0; python3 scripts/carbon_peel_followup_23run_pack.py --mode refinalize-preserved --from-out-dir "$SRC" --out-dir "$DST" --amendment-doc docs/reviews/wad_23run_w2302b_amendment_20261207/registration.md --source-job-id 395821 > w2302b_refin.txt 2>&1 || rc=$?
echo "refin_rc=$rc" >> w2302b_refin.txt
( cd "$SRC" && find . -type f -print0 | sort -z | xargs -0 sha256sum ) > w2302b_src_after.sha256
if cmp -s w2302b_src_before.sha256 w2302b_src_after.sha256; then echo SOURCE_UNCHANGED > w2302b_src_cmp.txt; else echo SOURCE_CHANGED > w2302b_src_cmp.txt; fi
[ "$rc" = 0 ] && python3 -I $S/w23_cond1c.py "$DST/wad_followup_refinalized_summary.json" > w2302b_cond1c.txt 2>&1
echo "job_end rc=$rc"; exit $rc
