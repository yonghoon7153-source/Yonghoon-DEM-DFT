#!/bin/bash
# fix1 test (12-17): the job-state check of the W1H v0.7 server block, old (block 1 as sent) vs fix1, against a fake
# sacct / squeue.  The fake models what the 1st author's server showed at block 2: a time-window sacct (-S) leaves out the
# three held pending jobs, squeue lists them.  Only the check function runs - no job is submitted or cancelled.
# Run from anywhere: bash test_fix1.sh   (rc 0 only when every assertion holds)
set -u
HERE=$(cd "$(dirname "$0")" && pwd); BLK="$HERE/.."
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
ext() { awk '/^cat > w1h_env_v07.sh <<.W1H_V07_FILE_1_EOF.$/ {f = 1; next} /^W1H_V07_FILE_1_EOF$/ {f = 0} f' "$1"; }
ext "$BLK/w1h_v07_block_1_prepare.txt" > "$T/env_old.sh"; ext "$BLK/w1h_v07_block_1_prepare_fix1.txt" > "$T/env_new.sh"
[ "$(md5sum < "$T/env_old.sh" | cut -c1-32)" = efca323bf71267b65412042bfc23f7c8 ] || { echo "FAIL old env md5"; exit 1; }
mkdir -p "$T/bin"
cat > "$T/bin/sacct" <<'F'
#!/bin/bash
for a in "$@"; do [ "$a" = -j ] && { cat "${F_SJ:-/dev/null}"; exit "${RC_SJ:-0}"; }; done
cat "${F_SS:-/dev/null}"; exit "${RC_SS:-0}"
F
cat > "$T/bin/squeue" <<'F'
#!/bin/bash
cat "${F_Q:-/dev/null}"; exit "${RC_Q:-0}"
F
chmod +x "$T/bin/sacct" "$T/bin/squeue"
SS='412123|w1h_h1|COMPLETED|0:0
412124|w1h_h2|COMPLETED|0:0
412125|w1h_r101|COMPLETED|0:0
412126|w1h_r202|COMPLETED|0:0'
SJ="$SS
412127|w1h_t16_h1|PENDING|0:0
412128|w1h_t16_h2|PENDING|0:0
412129|w1h_eval|PENDING|0:0"
Q='412127|w1h_t16_h1|PENDING|JobHeldUser|cpu
412128|w1h_t16_h2|PENDING|JobHeldUser|cpu
412129|w1h_eval|PENDING|JobHeldUser|cpu'
run() {  # env file, ss, sj, q, rc_sj -> output + "RC=n"
  printf '%s\n' "$2" > "$T/ss"; printf '%s\n' "$3" > "$T/sj"; printf '%s\n' "$4" > "$T/q"
  PATH="$T/bin:$PATH" F_SS="$T/ss" F_SJ="$T/sj" F_Q="$T/q" RC_SJ="${5:-0}" bash -c '. "$1"; w1h_expect_check; echo "RC=$?"' _ "$1"
}
pass=0; fail=0
check() {  # name, env, want_rc, want_substring, ss, sj, q, [rc_sj]
  local out; out=$(run "$2" "$5" "$6" "$7" "${8:-0}")
  if printf '%s\n' "$out" | grep -qx "RC=$3" && printf '%s\n' "$out" | grep -qF -- "$4"; then pass=$((pass + 1)); echo "PASS $1"
  else fail=$((fail + 1)); echo "FAIL $1"; printf '%s\n' "$out" | sed 's/^/     /'; fi
}
O="$T/env_old.sh"; N="$T/env_new.sh"
check "A-old reproduces the server STOP"   "$O" 1 "412129 w1h_eval not found in sacct (expected HELD)" "$SS" "$SJ" "$Q"
check "A-new held three read by id"        "$N" 0 "OK   412129 w1h_eval PENDING 0:0 JobHeldUser" "$SS" "$SJ" "$Q"
check "B-new queue fallback"               "$N" 0 "OK   412128 w1h_t16_h2 PENDING - JobHeldUser" "$SS" "$SS" "$Q"
check "C-new held job gone"                "$N" 1 "STOP 412128 w1h_t16_h2 not found in sacct or the queue" "$SS" "$SS" "$(printf '%s\n' "$Q" | grep -v 412128)"
check "D-new pending, not held"            "$N" 1 "STOP 412129 found 'w1h_eval' PENDING 0:0 Dependency" "$SS" "$SJ" "$(printf '%s\n' "$Q" | sed 's/|JobHeldUser|cpu$/|Dependency|cpu/')"
check "E-new extra job only in the queue"  "$N" 1 "STOP other Wave 1H job(s) since 12-15: 412200 w1h2_eval PENDING" "$SS" "$SJ" "$Q
412200|w1h2_eval|PENDING|JobHeldUser|cpu"
check "E-old blind spot: passes with it"   "$O" 0 "OK   412129 w1h_eval PENDING 0:0 JobHeldUser" "$SJ" "$SJ" "$Q
412200|w1h2_eval|PENDING|JobHeldUser|cpu"
check "F-new extra job in sacct"           "$N" 1 "STOP other Wave 1H job(s) since 12-15: 412201 w1h7_r101 COMPLETED" "$SS
412201|w1h7_r101|COMPLETED|0:0" "$SJ" "$Q"
check "G-new no queue fallback for COMPLETED" "$N" 1 "STOP 412125 w1h_r101 not found in sacct or the queue (expected COMPLETED)" "$(printf '%s\n' "$SS" | grep -v 412125)" "$(printf '%s\n' "$SJ" | grep -v 412125)" "$Q
412125|w1h_r101|PENDING|JobHeldUser|cpu"
check "H1-new GPU arm still running"       "$N" 0 "OK   412124 w1h_h2 RUNNING" "$(printf '%s\n' "$SS" | sed 's/412124|w1h_h2|COMPLETED/412124|w1h_h2|RUNNING/')" "$(printf '%s\n' "$SJ" | sed 's/412124|w1h_h2|COMPLETED/412124|w1h_h2|RUNNING/')" "$Q
412124|w1h_h2|RUNNING|None|gpu"
check "H2-new GPU arm failed"              "$N" 1 "STOP 412124 found 'w1h_h2' FAILED 1:0" "$(printf '%s\n' "$SS" | sed 's/412124|w1h_h2|COMPLETED|0:0/412124|w1h_h2|FAILED|1:0/')" "$(printf '%s\n' "$SJ" | sed 's/412124|w1h_h2|COMPLETED|0:0/412124|w1h_h2|FAILED|1:0/')" "$Q"
check "I-new held job already cancelled"   "$N" 0 "OK   412127 w1h_t16_h1 CANCELLED" "$SS" "$(printf '%s\n' "$SJ" | sed 's/412127|w1h_t16_h1|PENDING/412127|w1h_t16_h1|CANCELLED by 1000/')" "$(printf '%s\n' "$Q" | grep -v 412127)"
check "J-new sacct -j fails"               "$N" 1 "STOP sacct -j failed" "$SS" "$SJ" "$Q" 1
check "K-new wrong name in sacct -j"       "$N" 1 "STOP 412127 found 'w1h_eval'" "$SS" "$(printf '%s\n' "$SJ" | sed 's/412127|w1h_t16_h1|/412127|w1h_eval|/')" "$Q"
check "L-new wrong name in the queue row"  "$N" 1 "STOP 412128 found 'w1h_t16_h1' PENDING -" "$SS" "$SS" "$(printf '%s\n' "$Q" | sed 's/412128|w1h_t16_h2|/412128|w1h_t16_h1|/')"
check "M-new time-window sacct lists all"  "$N" 0 "OK   412127 w1h_t16_h1 PENDING 0:0 JobHeldUser" "$SJ" "$SJ" "$Q"
check "M-old time-window sacct lists all"  "$O" 0 "OK   412127 w1h_t16_h1 PENDING 0:0 JobHeldUser" "$SJ" "$SJ" "$Q"
echo "fix1 tests: $pass PASS · $fail FAIL"
[ "$fail" = 0 ]
