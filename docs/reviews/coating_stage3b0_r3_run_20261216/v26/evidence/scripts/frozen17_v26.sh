#!/bin/bash
# coating r3 v2.6 evidence: the 17 frozen / dependency files of v23/checks/frozen_blob_compare_v23.txt (registration
# draft included), then the v2.5 registration addendum and the registration file sha256.
# Per frozen file: git blob at 7aa3fb519 (v2.3) = blob at 44bd559f3 (v2.5 base) = blob at HEAD (v2.6) = blob of the
# working file = blob listed in the v2.3 file.
# usage (from the work-tree root): bash docs/reviews/coating_stage3b0_r3_run_20261216/v26/evidence/scripts/frozen17_v26.sh
set -u
F=docs/reviews/coating_stage3b0_r3_run_20261216/v23/checks/frozen_blob_compare_v23.txt
echo "# v2.6 frozen / dependency files of v23/checks/frozen_blob_compare_v23.txt: git blob at 7aa3fb519 (v2.3) vs 44bd559f3 (v2.5 base) vs HEAD (v2.6) vs the working file vs the blob listed in the v2.3 file (sha256 prefix 16)"
echo "# HEAD = $(git rev-parse --short=9 HEAD)"
n=0; same=0
while read -r line; do
  tag=${line%% *}; [ "$tag" = "SAME" ] || continue
  rest=${line#* }; blob=${rest%% *}; path=${line##* }
  n=$((n+1))
  a=$(git rev-parse "7aa3fb519:$path" 2>/dev/null); v=$(git rev-parse "44bd559f3:$path" 2>/dev/null)
  b=$(git rev-parse "HEAD:$path" 2>/dev/null); c=$(git hash-object "$path")
  s=$(sha256sum "$path" | cut -c1-16)
  if [ "$a" = "$blob" ] && [ "$v" = "$blob" ] && [ "$b" = "$blob" ] && [ "$c" = "$blob" ]; then
    same=$((same+1)); echo "SAME $blob sha256:$s $path"
  else
    echo "DIFF listed=$blob v23=$a v25=$v head=$b work=$c $path"
  fi
done < "$F"
echo "# result: $same / $n SAME"
paths=$(awk '$1=="SAME"{print $NF}' "$F")
# shellcheck disable=SC2086
echo "# git diff --stat 44bd559f3 HEAD over these $n paths = $(git diff --stat 44bd559f3 HEAD -- $paths | wc -l) lines"
A=docs/reviews/coating_stage3b0_r3_registration_addendum_v25_20261221.md
a=$(git rev-parse "44bd559f3:$A" 2>/dev/null); b=$(git rev-parse "HEAD:$A" 2>/dev/null); c=$(git hash-object "$A")
if [ "$a" = "$b" ] && [ "$b" = "$c" ]; then echo "SAME $a sha256:$(sha256sum "$A" | cut -c1-16) $A (v2.5 registration addendum: 44bd559f3 = HEAD = working file)"; else echo "DIFF base=$a head=$b work=$c $A"; fi
R=docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md
echo "# registration file sha256 = $(sha256sum "$R" | cut -c1-64) (expected prefix e75a0ef7)"
