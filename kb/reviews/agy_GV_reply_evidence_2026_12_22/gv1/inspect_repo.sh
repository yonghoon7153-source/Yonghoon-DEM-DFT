echo '=== EXISTING STAGE2 RAW ==='
find /tmp/gv_agy_1957613ef/db/raw/dem_req03_gb_relax_stage2_2026_12_15 -maxdepth 3 | sort
echo '=== STAGE2 INPUTS ==='
find /tmp/gv_agy_1957613ef/db/inputs/dem_req03_gb_relax_2026_12_08 /tmp/gv_agy_1957613ef/db/inputs/dem_req03_gb_relax_rerun_2026_12_15 -maxdepth 3 | sort
echo '=== NON-ASCII OR SPECIAL PATHS IN REPO ==='
git -C /tmp/gv_agy_1957613ef ls-tree -r -z HEAD | tr '\0' '\n' | grep -P '[^\x20-\x7e\t]' | head -n 30
echo '=== QUOTED PATHS IN GIT LS-TREE (default quotepath) ==='
git -C /tmp/gv_agy_1957613ef ls-tree -r HEAD | grep -E '	"' | head -n 30
echo '=== NON-100644 MODES IN REPO ==='
git -C /tmp/gv_agy_1957613ef ls-tree -r HEAD | awk '$1 != "100644" {print $1, $2}' | sort | uniq -c
echo '=== CHECK QUOTED PATHS COUNT ==='
git -C /tmp/gv_agy_1957613ef ls-tree -r HEAD | grep -c -E '	"' || true
