#!/bin/bash
# w1h_watch_v07.sh - queue and markers only: no result file is opened, no producer log is shown, no verdict or number
# is printed (registration 8-A A-1 / A-10).  Use: watch -n 30 bash w1h_watch_v07.sh
cd "$(dirname "$0")" || exit 1
. ./w1h_env_v07.sh
echo "== Wave 1H jobs in the queue (v0.7, the v0.1 GPU arm, any left from earlier blocks)"
squeue -h -u "$ME" -n "$ALL_W1H_NAMES" -o '%.10i %.12j %.9T %.11M %.11l %r' 2> /dev/null
echo "== GPU arms (marker files only)"
for a in "$H1" "$H2"; do
  if [ -f "done/$a.done" ]; then echo "  $a DONE marker"
  elif ls failed/"$a".* > /dev/null 2>&1; then echo "  $a FAILED/NOTRUN marker: $(cd failed && ls "$a".* | tr '\n' ' ')"
  else echo "  $a no marker yet"; fi
done
echo "== v0.7 steps (start / end marker files and the TASK / RC line of the .out only)"
for t in r101 r202 h1 h2 eval; do
  if [ -f "$POST/$t.utc_end" ]; then echo "  $t ended: $(grep -h "^TASK=$t RC=" logs/w1h7_*.out 2> /dev/null | tail -1 | cut -d' ' -f1-2)"
  elif [ -f "$POST/$t.utc_start" ]; then echo "  $t running"
  else echo "  $t waiting"; fi
done
