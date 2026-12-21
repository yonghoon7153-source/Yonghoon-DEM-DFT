#!/bin/bash
# Recheck 12-21: the 17 frozen / dependency files of v23/checks/frozen_blob_compare_v23.txt (registration draft included).
# Per file: git blob at 7aa3fb519 (v2.3) = blob at HEAD = blob of the working file = blob listed in the v2.3 file.
# usage (from the work-tree root): bash <this file>
set -u
F=docs/reviews/coating_stage3b0_r3_run_20261216/v23/checks/frozen_blob_compare_v23.txt
echo "# recheck 12-21: frozen list of v23/checks/frozen_blob_compare_v23.txt; git blob at 7aa3fb519 (v2.3) vs HEAD (v2.4) vs the working file (sha256 prefix 16)"
echo "# HEAD = $(git rev-parse --short=9 HEAD)"
n=0; same=0
while read -r line; do
  tag=${line%% *}; [ "$tag" = "SAME" ] || continue
  rest=${line#* }; blob=${rest%% *}; path=${line##* }
  n=$((n+1))
  a=$(git rev-parse "7aa3fb519:$path" 2>/dev/null); b=$(git rev-parse "HEAD:$path" 2>/dev/null); c=$(git hash-object "$path")
  s=$(sha256sum "$path" | cut -c1-16)
  if [ "$a" = "$blob" ] && [ "$b" = "$blob" ] && [ "$c" = "$blob" ]; then same=$((same+1)); echo "SAME $blob sha256:$s $path"; else echo "DIFF listed=$blob v23=$a head=$b work=$c $path"; fi
done < "$F"
echo "# result: $same / $n SAME"
