#!/bin/bash
# Coating 2D MPM Stage 3B-0 r3 runner (cluster CPU partition, Slurm).  DEVELOPMENT_DATA_ONLY - registered runs.
# Registration: docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md v0.4 (section 4 arms / probe, section 6-4).
# Launch = first author only, after the r2 HOLD seal (Q13).  Reads ONLY S3R3_* variables: generic RUN_DIR / OUT_DIR /
# CODE_ROOT / PY_VENV and other stages' C0D_* left in the shell are ignored (C3R2A-P202).  Every command except check
# refuses a folder without the exact stage marker; status prints the active paths (C3R2C-P203) and never a gate value.
# status separates 'left the queue' from a squeue error through the error text and accounting (SELF-241); an
# accounting query is recorded only when it succeeds with exactly one known state (tool v2, R3T-P109).  Every status
# round replaces the recorded accounting as a whole and rerun / rerun-env ask first (tool v2.7, R3V6C-P107).
# Tool v2.8 (CA27-01 / 02 / 03 / 07 / 10): a submission is judged on the answers its own command got and takes them along for
# the job's guard; a submission whose job is over and that recorded no attempt can be made again with the same command;
# rerun --arm also makes the first run of an arm that never started; Slurm never runs a job again by itself; summary
# writes r3_summary.json again from the stored records.
# Tool v2.9 (R3V8C-P101 / P202): one submission at a time in this folder, each under a job name of its own; when sbatch gives no
# answer the queue is asked by that name, and while that is open nothing more is submitted (release asks again); status fails
# when it can store neither the new accounting round nor put the older one away.
# Tool v2.9.1 (CA29-01 ... 08): a submitted job writes its own number into the marker of its submission before it does anything
# else, or computes nothing (--mark): a marker without a number is none, whatever was computed has its number here, and a job
# that is over before anyone asked is found by it.  release leaves what is another command's by now.
# Tool v2.9.2 (CK291-01 / 02): start looks for attempts again after the queue and the accounting have answered; an older job's
# number is set aside only while the marker still holds it: the number of a job that has started stays where it is asked for.
# Tool v2.9.3 (R3V9C-P101, R3V9A-P201): every command keeps its queries and answers in a folder of its own, not under its process
# number; an accounting row counts only with the job number that was asked for; a batch file is read again before it is submitted.
# Tool v2 (R3T-P108 / P302): start re-applies the probe rule with this launch's workers and job memory (200 probe steps,
# s202, this registration); rerun passes the same pre-submit checks as start; the driver runs in isolated mode (-I);
# only the job number of a multi-cluster sbatch answer is kept.
# Never embeds host aliases, host names, addresses, accounts or private home paths.
# Usage (after the block installed this file and the code bundle was unpacked into the code folder):
#   S3R3_PY=<venv_python> bash ~/coating_r3_20261216/r3_run.sh check
#   S3R3_PY=<venv_python> bash ~/coating_r3_20261216/r3_run.sh probe
#   S3R3_PY=<venv_python> bash ~/coating_r3_20261216/r3_run.sh start --confirm-first-author-go --confirm-dft-notified --confirm-r2-hold-sealed
#   bash ~/coating_r3_20261216/r3_run.sh status
#   S3R3_PY=<venv_python> bash ~/coating_r3_20261216/r3_run.sh rerun --arm <ARM_ID> --confirm-first-author-go --confirm-dft-notified
#   S3R3_PY=<venv_python> bash ~/coating_r3_20261216/r3_run.sh rerun-env --reason <WORD> --confirm-first-author-go --confirm-dft-notified --confirm-env-change
#   bash ~/coating_r3_20261216/r3_run.sh release         (only when a STOP line names it: a submission was cut before its answer)
#   S3R3_PY=<venv_python> bash ~/coating_r3_20261216/r3_run.sh summary
#   S3R3_PY=<venv_python> bash ~/coating_r3_20261216/r3_run.sh bundle            (or bundle-partial)

set -u

STAGE_MARKER_TEXT="coating_stage3b0_r3_7disk_baseline_20261216_v1"
RUN="${S3R3_RUN_DIR:-$HOME/coating_r3_20261216}"
CODE="${S3R3_CODE_DIR:-$RUN/code}"
OUT="${S3R3_OUT_DIR:-$RUN/out}"
PY="${S3R3_PY:-}"
LIMIT_S="${S3R3_LIMIT_S:-128700}"
SLURM_PARTITION="${S3R3_SLURM_PARTITION:-cpu}"
SLURM_QOS="${S3R3_SLURM_QOS:-cpu-60}"
SLURM_TIME="${S3R3_SLURM_TIME:-36:00:00}"
SLURM_CPU_CAP="${S3R3_SLURM_CPU_CAP:-60}"
SLURM_RESERVE="${S3R3_SLURM_RESERVE:-20}"
SLURM_MEM_GB="${S3R3_SLURM_MEM_GB:-32}"
JOB_NAME="${S3R3_JOB_NAME:-s3b0r3}"
PROBE_STEPS="${S3R3_PROBE_STEPS:-200}"
DENYLIST="${S3R3_DENYLIST_FILE:-}"
WORKERS="${S3R3_WORKERS:-9}"
CPUS="${S3R3_SLURM_CPUS:-$WORKERS}"
USER_NAME="${USER:-$(id -un 2>/dev/null)}"
DRIVER="$CODE/scripts/coating_mpm_stage3b0_r3.py"

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export BLIS_NUM_THREADS=1

ARMS="S3B0R3_C48_MU50_DT48H_S404 S3B0R3_C36_MU50_DT36Q_S404 S3B0R3_C36_MU50_DT36H_S404 S3B0R3_C36_MU50_DT36H_S202 S3B0R3_C36_MU50_DT36H_S101 S3B0R3_C24_MU50_DT24Q_S404 S3B0R3_C24_MU50_DT24H_S404 S3B0R3_C18_MU50_DT36H_S404 S3B0R3_C18_MU50_DT36_S404"

PINNED_SHA256="
c4f7230f359fba920e7c2145d74eb43759289c9ba699587e07feb2bdc5edda69  scripts/coating_mpm_stage3b0_r3.py
4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2  scripts/coating_mpm_stage3a.py
b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31  scripts/coating_mpm_stage3b.py
ab689901ba368029b46a0361c4f23953e4b2e87e43859efc3e6432331de84c33  scripts/coating_mpm_stage3b_r2.py
793931b45c6ba1d7ec987e4b3ce44228186cd9fed32815ad7b85062ec440a4e8  scripts/coating_mpm_impact_pilot.py
b11b4d57306b8f59a35e4e2dbe990f0389c38f03d2a308d349845af87bd38a09  scripts/coating_mpm_cluster_pilot.py
55a8a084b67f3cc7e2c52cf9ef89d0009f3f678dad46acf037b5adde11b3e591  scripts/coating_mpm_cluster_stage2b.py
d2824f1260900082f7482e7460023ec747e0d155341259f306c9cb60bd8e6742  scripts/coating_mpm_cluster_stage2c.py
5db0f1bda90c824a23479401b7744cf8d31fc64f373441abca692dce6717bda5  scripts/suyoung_u6_first_dev.py
6e8073230f14142f3f802e1fed316bea22610502a98292e2ef794a123ea7e5f4  scripts/dem_suyoung_sf2d_dev.py
acf5c061032672adb8301fc6b45750c188f8fdc2892350cb7956b64c433f2645  scripts/suyoung_multicontact_dev.py
50f1a3aec71b750105852dfec281fc7ca9b84f5d4a594ee8fcc10073d4dba762  scripts/suyoung_u6b_dev.py
d45c53f5d8dd43e629fa97eb322cb97446ba894d96c900c4e8976514217d3179  docs/reviews/suyoung_next_registrations_20261125/driver/driver.py
4b64bcfe6d0975e3bb18d450cfab77c8c3db750dc06f17965c21c5057f3dd72b  docs/reviews/suyoung_floor_contact_20261123/material_floor.py
95036c52c76fd468ec6f72f586f86fa7a4b4b1bdf2f5c49d55faa56d8c3a4297  docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py
8b25718d07a8e3dd676cee286a14fac4312ab74e1514ea29f73ea853f7268e08  docs/reviews/suyoung_u6b_setting2_20261123/setting2_u6b.py
d3bd6cedc796262d6ee365cca4f9ed2395be06b94a62eb4ff159510a667a83df  scripts/coating_mpm_stage3b0_c0_diag.py
ec23b080cfdfc30c67b8e1953dc7e6e6c5c59df31918ae4d9064befac0aaa6a2  docs/reviews/coating_stage3b0_c0_diag_20261215/geom_s404_20261216.json
fffdd0ad139c762dbd53df94c43cbbc3194ad072bbfdaabfe62b4445bb76a699  docs/data/coating_stage3b0_r2_20261214/return_406840/S3B0R2_C36_MU50_DT36H_S202/arm_receipt.json
8024d0543fee122924762ed5b93b59bf23c3d5c68fa50ed81e1576f590362ca8  docs/data/coating_stage3b0_c0_diag_20261215/return_412184/C0D_D7_C36_DT36H_S101/diag_receipt.json
"

is_safe_uint() {
    local v="$1"
    local max_v="$2"
    printf '%sX' "$v" | awk -v mx="$max_v" '
        NR == 1 && /^(0|[1-9][0-9]*)X$/ && length($0) <= 9 { sub(/X$/, ""); if (($0 + 0) <= mx) { ok = 1 } }
        NR > 1 { ok = 0; exit 1 }
        END { exit (ok ? 0 : 1) }
    '
}

note_ignored_generic() {
    local v
    for v in RUN_DIR OUT_DIR CODE_ROOT PY_VENV RUN_MODE HOST_ROLE LIMIT_S C0D_RUN_DIR C0D_OUT_DIR C0D_CODE_DIR C0D_PY; do
        if [ -n "$(printenv "$v" 2>/dev/null)" ]; then
            echo "  NOTE variable ${v} is set in this shell - ignored (this runner reads only S3R3_* variables)"
        fi
    done
}

marker_state() {
    local mk="$RUN/.s3r3_stage_marker"
    if [ -f "$mk" ]; then
        local want_bytes got_bytes
        want_bytes=$(( ${#STAGE_MARKER_TEXT} + 1 ))
        got_bytes="$(wc -c < "$mk" 2>/dev/null | tr -d '[:space:]')"
        if [ "$got_bytes" = "$want_bytes" ] && awk -v m="$STAGE_MARKER_TEXT" 'NR == 1 && $0 == m { ok = 1; next } { ok = 0; exit 1 } END { exit (ok ? 0 : 1) }' "$mk" 2>/dev/null; then
            echo "OK"
        else
            echo "BAD"
        fi
    else
        echo "MISSING"
    fi
}

require_marker() {
    local st
    st="$(marker_state)"
    if [ "$st" = "OK" ]; then
        return 0
    fi
    echo "STOP stage marker ${st} in active run_dir=${RUN} - not an r3 folder (run check in a fresh folder first)"
    return 2
}

require_py() {
    if [ -z "$PY" ]; then
        echo "STOP S3R3_PY unset - pass the venv python path explicitly"
        return 2
    fi
    if [ -x "$PY" ]; then
        return 0
    fi
    echo "STOP S3R3_PY is not executable"
    return 2
}

verify_code_pins() {
    local bad=0 total=0
    local expect_sha rel_path got_sha
    if [ -d "$CODE" ]; then
        :
    else
        echo "  FAIL code folder missing (unpack r3_code.tgz into the code folder first)"
        return 1
    fi
    while read -r expect_sha rel_path; do
        [ -z "$expect_sha" ] && continue
        total=$((total + 1))
        if [ -f "$CODE/$rel_path" ]; then
            got_sha="$(sha256sum "$CODE/$rel_path" 2>/dev/null | awk '{print $1}')"
            if [ "$got_sha" = "$expect_sha" ]; then
                :
            else
                echo "  FAIL sha256 mismatch: $rel_path"
                bad=$((bad + 1))
            fi
        else
            echo "  FAIL missing pinned file: $rel_path"
            bad=$((bad + 1))
        fi
    done <<SHA_LIST
$PINNED_SHA256
SHA_LIST
    if [ "$bad" -eq 0 ]; then
        echo "  OK code sha256 pins: ${total}/${total} matched (locked 3A 4a06dcd7... 3B b31cb64b... r2 ab689901... C-0 d3bd6ced...)"
        return 0
    fi
    return 1
}

clean_job_id() {
    local jid="${1%%;*}"
    if printf '%s\n' "$jid" | awk 'NR == 1 { ok = ($0 ~ /^[0-9]+$/ && length($0) <= 12) } NR > 1 { ok = 0 } END { exit (ok ? 0 : 1) }'; then
        printf '%s' "$jid"
        return 0
    fi
    return 1
}

# v2.9.1 (CA29-03): the job number a marker holds, or nothing (no marker, or one without a number).  The folder is listed first, so
# that a network file system looks again.  The tool reads a marker the same way (marker_number).
marker_number() {
    ls "${1%/*}" > /dev/null 2>&1
    awk 'NR == 1 { gsub(/^[ \t\r]+|[ \t\r]+$/, ""); if ($0 ~ /^[0-9]+$/ && length($0) <= 12) { print } } { exit }' 2>/dev/null < "$1"
}

known_state() {
    case "$1" in
        COMPLETED|FAILED|TIMEOUT|CANCELLED|OUT_OF_MEMORY|NODE_FAIL|PREEMPTED|BOOT_FAIL|DEADLINE|RUNNING|PENDING|REQUEUED|RESIZING|SUSPENDED|COMPLETING|REVOKED|SPECIAL_EXIT)
            return 0
            ;;
    esac
    return 1
}

# v2.4 (R3V23-P106): one queue / accounting state field, read whole and exactly.  Honest forms: STATE or STATE| with
# STATE in known_state, and the accounting's 'CANCELLED by <digits>' (with or without the trailing |) = CANCELLED.
# The real Slurm output form is unconfirmed here, so both trailing forms are accepted.  Anything else (a look-alike
# such as TIMEOUT2| / TIMEOUT|9 / T1IMEOUT / 'TIMEOUT OTHER', spaces, lower case) is no state: prints nothing, rc 1.
exact_state() {
    local s="$1" uid
    s="${s%|}"
    case "$s" in
        "CANCELLED by "*)
            uid="${s#CANCELLED by }"
            case "$uid" in
                ""|*[^0123456789]*)
                    return 1
                    ;;
            esac
            printf '%s' "CANCELLED"
            return 0
            ;;
    esac
    if known_state "$s"; then
        printf '%s' "$s"
        return 0
    fi
    return 1
}

in_arms() {
    local a
    for a in $ARMS; do
        if [ "$a" = "$1" ]; then
            return 0
        fi
    done
    return 1
}

slurm_checks() {
    local cpus="$1" workers="$2" more="${3:-}"
    local fail=0
    if command -v sinfo >/dev/null 2>&1 && command -v squeue >/dev/null 2>&1 && command -v sbatch >/dev/null 2>&1; then
        :
    else
        echo "  FAIL slurm commands (sinfo/squeue/sbatch) not available"
        return 1
    fi
    local sinfo_out sinfo_rc sinfo_line
    sinfo_out="$(sinfo -h -p "$SLURM_PARTITION" -o '%P|%a|%l|%D|%t|%C' 2>/dev/null)"
    sinfo_rc=$?
    sinfo_line="$(printf '%s\n' "$sinfo_out" | head -n 1)"
    if [ "$sinfo_rc" -eq 0 ] && [ -n "$sinfo_line" ]; then
        echo "  OK sinfo (${SLURM_PARTITION}): ${sinfo_line}"
    else
        echo "  FAIL sinfo failed (rc=${sinfo_rc}) or empty for partition ${SLURM_PARTITION}"
        fail=$((fail + 1))
    fi
    local sq_name_out sq_name_rc same_cnt
    sq_name_out="$(squeue -h -u "$USER_NAME" -n "$JOB_NAME" 2>/dev/null)"
    sq_name_rc=$?
    if [ "$sq_name_rc" -ne 0 ]; then
        echo "  FAIL squeue same-name query failed (rc=${sq_name_rc})"
        fail=$((fail + 1))
    else
        same_cnt="$(printf '%s\n' "$sq_name_out" | awk 'NF {c++} END {print c+0}')"
        if [ "${same_cnt:-0}" -eq 0 ]; then
            echo "  OK queue: no job named ${JOB_NAME}"
        else
            echo "  FAIL queue: ${same_cnt} job(s) named ${JOB_NAME} already queued or running${more}"
            fail=$((fail + 1))
        fi
    fi
    local sq_qos_out sq_qos_rc used
    sq_qos_out="$(squeue -h -u "$USER_NAME" -o '%q %C' 2>/dev/null)"
    sq_qos_rc=$?
    if [ "$sq_qos_rc" -ne 0 ]; then
        echo "  FAIL squeue qos usage query failed (rc=${sq_qos_rc})"
        fail=$((fail + 1))
    else
        used="$(printf '%s\n' "$sq_qos_out" | awk -v q="$SLURM_QOS" '
            NF == 0 { next }
            NF == 2 && $2 ~ /^(0|[1-9][0-9]*)$/ && length($2) <= 7 { if ($1 == q) s += $2; next }
            { bad = 1; exit }
            END { if (bad || s > 1000000) print "INVALID"; else print s + 0 }
        ')"
        if is_safe_uint "$used" 1000000 && is_safe_uint "$cpus" 1000 && is_safe_uint "$workers" 1000 && is_safe_uint "$SLURM_CPU_CAP" 1000 && is_safe_uint "$SLURM_RESERVE" 1000 && [ "$cpus" -gt 0 ]; then
            if [ "$cpus" -lt "$workers" ]; then
                echo "  FAIL cpus=${cpus} < workers=${workers}"
                fail=$((fail + 1))
            elif [ $((10#$used + 10#$cpus)) -gt "$SLURM_CPU_CAP" ]; then
                echo "  FAIL qos ${SLURM_QOS}: used=${used} + req=${cpus} > cap=${SLURM_CPU_CAP}"
                fail=$((fail + 1))
            elif [ $((10#$cpus + 10#$SLURM_RESERVE)) -gt "$SLURM_CPU_CAP" ]; then
                echo "  FAIL qos ${SLURM_QOS}: req=${cpus} + reserved share of the other wave=${SLURM_RESERVE} > cap=${SLURM_CPU_CAP}"
                fail=$((fail + 1))
            else
                echo "  OK qos ${SLURM_QOS}: used=${used} + req=${cpus} <= cap=${SLURM_CPU_CAP} (req + reserve ${SLURM_RESERVE} <= cap)"
            fi
        else
            echo "  FAIL invalid numeric cpu values: used=${used} req=${cpus} cap=${SLURM_CPU_CAP} reserve=${SLURM_RESERVE}"
            fail=$((fail + 1))
        fi
    fi
    return "$fail"
}

driver_check() {
    local chk_out chk_rc chk_ok
    chk_out="$("$PY" -I "$DRIVER" --check 2>&1)"
    chk_rc=$?
    # v2.4 (R3V23-Q701): a refused check names its status and the incomplete environment-key fields (one line)
    chk_ok="$("$PY" -I -c 'import json, re, sys; d=json.loads(sys.stdin.read()); g=d.get("geometry_s404") or {}; ok=d.get("status")=="CHECK_R3_OK" and d.get("physics_result") is False and d.get("n_arms")==9 and g.get("pass") is True; k=[e for e in d.get("errors") or [] if str(e).startswith("ENV_KEY_INCOMPLETE:")]; print("OK" if ok else " ".join(re.sub(r"[^A-Za-z0-9_:,.-]", "", str(t))[:120] for t in ["BAD", d.get("status"), *k[:1]]))' <<< "$chk_out" 2>/dev/null || echo "BAD")"
    if [ "$chk_rc" -eq 0 ] && [ "$chk_ok" = "OK" ]; then
        echo "  OK driver --check: CHECK_R3_OK (pins, engine sources, nine-arm table, s404 geometry 4/4 equal to the record)"
        return 0
    fi
    echo "  FAIL driver --check (rc=${chk_rc} ${chk_ok})"
    return 1
}

do_check() {
    local mode="${1:-normal}" more=""
    local fail=0
    echo "=== Coating 3B-0 r3 runner check (DEVELOPMENT_DATA_ONLY, launch = first author) ==="
    note_ignored_generic
    echo "  ACTIVE run_dir=${RUN} code_dir=${CODE} out_dir=${OUT}"
    if [ -d "$RUN" ]; then
        :
    else
        if mkdir -p "$RUN"; then
            :
        else
            echo "STOP cannot create run_dir"
            return 2
        fi
    fi
    local st
    st="$(marker_state)"
    case "$st" in
        OK)
            echo "  OK stage marker"
            ;;
        MISSING)
            local others
            others="$(ls -A "$RUN" 2>/dev/null | awk '$0 == "r3_run.sh" || $0 == "code" {next} {c++} END {print c+0}')"
            if [ "$mode" = "normal" ] && [ "${others:-1}" -eq 0 ]; then
                printf '%s\n' "$STAGE_MARKER_TEXT" > "$RUN/.s3r3_stage_marker"
                echo "  OK stage marker created in a fresh folder"
            else
                echo "STOP run_dir is not empty and has no stage marker - refusing to use another track's folder"
                return 2
            fi
            ;;
        *)
            echo "STOP stage marker content differs - refusing"
            return 2
            ;;
    esac
    case "$OUT" in
        "$RUN"/*) echo "  OK out_dir is inside run_dir" ;;
        *) echo "  FAIL out_dir must be inside run_dir"; fail=$((fail + 1)) ;;
    esac
    case "$OUT" in
        "$CODE"|"$CODE"/*) echo "  FAIL out_dir must be outside code_dir"; fail=$((fail + 1)) ;;
        *) : ;;
    esac
    if is_safe_uint "$LIMIT_S" 129600 && [ "$LIMIT_S" -gt 0 ]; then
        echo "  OK per-arm limit_s=${LIMIT_S} (36 h job: each arm stops itself at 35.75 h and writes a TIME_LIMIT receipt)"
    else
        echo "  FAIL limit_s=${LIMIT_S} must be a positive integer <= 129600"
        fail=$((fail + 1))
    fi
    if is_safe_uint "$WORKERS" 16 && [ "$WORKERS" -gt 0 ] && is_safe_uint "$SLURM_MEM_GB" 4096 && [ "$SLURM_MEM_GB" -gt 0 ] && is_safe_uint "$PROBE_STEPS" 100000 && [ "$PROBE_STEPS" -gt 0 ]; then
        echo "  OK workers=${WORKERS} cpus=${CPUS} mem=${SLURM_MEM_GB}G probe_steps=${PROBE_STEPS}"
    else
        echo "  FAIL workers / mem / probe steps out of range"
        fail=$((fail + 1))
    fi
    if require_py; then
        local py_info
        py_info="$("$PY" -c 'import platform, numpy; print(platform.python_version(), numpy.__version__)' 2>/dev/null || true)"
        if [ -n "$py_info" ]; then
            echo "  OK python/numpy = ${py_info}"
        else
            echo "  FAIL S3R3_PY cannot import numpy"
            fail=$((fail + 1))
        fi
    else
        fail=$((fail + 1))
    fi
    if verify_code_pins; then
        :
    else
        fail=$((fail + 1))
    fi
    if [ "$mode" = "start" ]; then
        more=" - a launch of this folder writes its own number into jobid.txt when it starts (status shows it from then on)"
    fi
    if slurm_checks "$CPUS" "$WORKERS" "$more"; then
        :
    else
        fail=$((fail + 1))
    fi
    if [ "$fail" -eq 0 ]; then
        if driver_check; then
            :
        else
            fail=$((fail + 1))
        fi
    fi
    if [ "$fail" -eq 0 ]; then
        echo "CHECK_OK run_dir_marker=OK workers=${WORKERS} cpus=${CPUS} limit_s=${LIMIT_S}"
        return 0
    fi
    echo "CHECK_STOP failures=${fail} - nothing launched"
    return 2
}

do_probe() {
    require_marker || return 2
    require_py || return 2
    verify_code_pins || { echo "STOP code pins"; return 2; }
    if [ -f "$RUN/r3_probe.json" ]; then
        echo "STOP a probe is already recorded in this folder - the probe runs once (no re-running for a better value)"
        return 2
    fi
    echo "=== probe: 36c and 48c contact-active probes (${PROBE_STEPS} steps each, s202, observer included), then the fixed rule ==="
    local db_rc dec
    "$PY" -I "$DRIVER" --dry-bench --dry-bench-steps "$PROBE_STEPS" --workers "$WORKERS" --slurm-mem-gb "$SLURM_MEM_GB" --out "$RUN/r3_probe.json"
    db_rc=$?
    dec="$("$PY" -I "$DRIVER" --read-probe "$RUN/r3_probe.json" --workers "$WORKERS" --slurm-mem-gb "$SLURM_MEM_GB" --dry-bench-steps "$PROBE_STEPS" 2>/dev/null | head -n 1)"
    case "$dec" in
        LAUNCH_OK|LAUNCH_BLOCKED)
            printf '%s\n' "$dec" > "$RUN/.s3r3_probe_status"
            echo "PROBE_DONE decision=${dec} (rc=${db_rc}) - LAUNCH_BLOCKED means: do not launch, report to the first author"
            return 0
            ;;
        *)
            printf 'FAIL\n' > "$RUN/.s3r3_probe_status"
            echo "PROBE_FAIL - start stays blocked (rc=${db_rc}); report the reason to the first author"
            return 2
            ;;
    esac
}

# --mark stands first behind --run and --line-end last: with a line that was cut the tool computes nothing (v2.9.3, R3V9A-P201).
# The file is written in this command's own folder, its end is read again, and then it takes its name.  0 = it stands there.
write_sbatch() {
    local sb="$1" cpus="$2" workers="$3" arms_arg="$4" attempt="$5" jname="$6" env_reason="${7:-}" acc="${8:-}"
    local env_arg="" acc_arg="" new="$CALL/batch"
    if [ -n "$env_reason" ]; then
        env_arg=" --env-change-reason ${env_reason}"
    fi
    if [ -n "$acc" ]; then
        acc_arg=" --accounting \"${acc}\""
    fi
    printf '#\041/bin/bash\n' > "$new" && cat >> "$new" <<SBATCH_EOF || rm -f "$new"
#SBATCH --job-name=${jname}
#SBATCH --partition=${SLURM_PARTITION}
#SBATCH --qos=${SLURM_QOS}
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=${cpus}
#SBATCH --mem=${SLURM_MEM_GB}G
#SBATCH --time=${SLURM_TIME}
#SBATCH --no-requeue
#SBATCH --output=${OUT}/slurm_%j.out
#SBATCH --error=${OUT}/slurm_%j.err

set -u
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export BLIS_NUM_THREADS=1

"${PY}" -I "${DRIVER}" --run --mark "${RUN}/${LOCK_MARK}" --out "${OUT}" --workers ${workers} --limit-s ${LIMIT_S} --attempt ${attempt} --arms ${arms_arg}${env_arg}${acc_arg} --line-end
SBATCH_EOF
    if [ "$(tail -c 11 "$new" 2>/dev/null)" = "--line-end" ] && mv -fT "$new" "$sb"; then
        return 0
    fi
    echo "STOP the batch file ${sb##*/} could not be written whole (no room or no permission in ${RUN}) - nothing was submitted"
    return 2
}

# v2.8 (CA27-01): the answers this very command got from the queue and the accounting (do_status writes them here as well).
# The shared file can be replaced by any other status call at any time; a submission is judged on this copy, and its
# job's guard reads the copy kept beside the marker.
# v2.9.3 (R3V9C-P101): these files, those of a round of queries and all others on their way to a name are in a folder that mktemp has
# made for this command alone: a command on another login node may have the same process number.  Until it is made CALL is no folder,
# and nothing can be written there.  It goes with the command (on_exit); one that a killed command left is read by nobody, and is
# removed after a day.
CALL="$RUN/.s3r3_call.none/none"
SUBMIT_ACC="$CALL/answers"
ACC_ROUND="$CALL/job_accounting_round"
SQ_ERR="/dev/null"

own_folder() {
    local made
    if [ -d "$CALL" ]; then
        return 0
    fi
    find "$RUN/" -maxdepth 1 -type d -name '.s3r3_call.*' -mmin +1440 -exec rm -rf {} + 2>/dev/null
    made="$(mktemp -d "$RUN/.s3r3_call.XXXXXXXXXX" 2>/dev/null)" || return 2
    CALL="$made"
    SUBMIT_ACC="$CALL/answers"
    ACC_ROUND="$CALL/job_accounting_round"
    SQ_ERR="$CALL/squeue_err"
}

# This command's own round of queries, into SUBMIT_ACC; its result line is shown, or why there is none.
own_answers() {
    local now
    own_folder || { echo "STOP this command could not make a folder of its own in ${RUN} (no room or no permission there) - nothing was submitted"; return 2; }
    if now="$(do_status "$SUBMIT_ACC")"; then
        printf '%s\n' "$now" | tail -n 1
        return 0
    fi
    printf '%s\n' "$now" | awk '/^STOP/'
    echo "STOP status"
    return 2
}

# A marker file holds the job number of one submission.  0 = it holds none, or its job is over by this command's own
# answers (the caller has made sure that no attempt was recorded): the submission may be made (again).  2 = not yet.
submission_over() {
    local mark="$1" what="$2" jid st
    jid="$(marker_number "$mark")"
    if [ -z "$jid" ]; then
        return 0
    fi
    st="$(awk -v j="$jid" '$1 == j {print $2}' "$SUBMIT_ACC" 2>/dev/null)"
    case "$st" in
        COMPLETED|FAILED|TIMEOUT|CANCELLED|OUT_OF_MEMORY|NODE_FAIL|PREEMPTED|BOOT_FAIL|DEADLINE)
            echo "  NOTE ${what} was submitted as job ${jid}: that job is over (${st}) and recorded no attempt - submitting again"
            return 0
            ;;
    esac
    echo "STOP ${what} was already submitted as job ${jid}, and this command got no end state for that job (${st:-no line}) - when the accounting names its end, run the same command again (it submits again only if the job recorded no attempt)"
    return 2
}

# The job number under the marker's name: whole or not at all (another name first, v2.9.1, CA29-03) and never over another job's (a
# job of this submission may have written its own, --mark).  0 = the marker holds this number, 3 = another job's, 1 = none.
record_submission() {
    local mark="$1" jid="$2" new="$CALL/number" now
    now="$(marker_number "$mark")"
    if [ -z "$now" ]; then
        printf '%s\n' "$jid" 2>/dev/null > "$new"
        if [ "$(marker_number "$new")" = "$jid" ]; then
            if ln -T "$new" "$mark" 2>/dev/null; then
                :
            elif mkdir "$(marker_turn "$mark")" 2>/dev/null; then
                # a marker without a number is in the way, or there are no hard links here: one process at a time.  The marker is
                # made first, empty, if there is none: from then on nobody else's link succeeds.  No empty marker stays
                ( set -C; : > "$mark" ) 2>/dev/null
                if [ -e "$mark" ] && [ -z "$(marker_number "$mark")" ]; then
                    mv -fT "$new" "$mark" 2>/dev/null
                fi
                find "$mark" -maxdepth 0 -type f -size 0 -delete 2>/dev/null
                rmdir "$(marker_turn "$mark")" 2>/dev/null
            fi
        fi
        rm -f "$new"
        now="$(marker_number "$mark")"
    fi
    if [ "$now" = "$jid" ]; then
        return 0
    fi
    if [ -n "$now" ]; then
        return 3
    fi
    return 1
}

# The folder that lets one process at a time replace a marker without a number (the tool's _number_in_turn makes the same one).
marker_turn() {
    printf '%s/.%s.turn' "${1%/*}" "${1##*/}"
}

# v2.9 (R3V8C-P101): one submission at a time.  The lock is a folder: mkdir makes it for exactly one command.  It is taken
# before the marker is looked at and given back when the job number stands in the marker, or when it is certain that no job
# was made.  sbatch may give no answer (an error after the job was accepted, Ctrl-C, a closed connection): then the queue is
# asked by the job's own name, which no other submission of this folder has.  Only when the queue does not answer either,
# or this command is killed at once, does the lock stay, and nothing is submitted until 'release' has asked the queue.
# v2.9.1: so is the marker: a number that was not there when the lock was taken is this submission's (a job writes its own, --mark).
SUBMIT_LOCK="$RUN/.s3r3_submitting"
LOCK_HELD=0
LOCK_SENT=0
LOCK_JOB=""
LOCK_MARK=""
LOCK_HAD=""
LOCK_NOTE=""
SENT_ID=""
NO_JOB="no job of this submission is in the queue and none has started here, so nothing was computed - the same command may be given again"

# 0 = no submission is open in this folder.  start / rerun / rerun-env look here before anything else (v2.9.1, CA29-08).
no_open_submission() {
    if [ -d "$SUBMIT_LOCK" ]; then
        echo "STOP a submission from this folder is open: another command is making it, or was cut before it had the job number.  When no other command is at work: bash ${RUN}/r3_run.sh release"
        return 2
    fi
    return 0
}

# v2.9.1 (CA29-06): while this command waited, a 'release' in another terminal may have given the lock back, and the lock that is
# there now is a new submission's: every note is its own (token).
lock_is_anothers() {
    if [ -d "$SUBMIT_LOCK" ]; then
        if [ "$(cat "$SUBMIT_LOCK/what" 2>/dev/null)" = "$LOCK_NOTE" ]; then
            return 1
        fi
        return 0
    fi
    return 1
}

give_lock_back() {
    if lock_is_anothers; then
        echo "  NOTE the lock in this folder is another command's by now: it is left as it is"
    else
        rm -rf "$SUBMIT_LOCK"
    fi
}

# Who has the open submission?  0 = settled (SENT_ID: the job number in the marker, or empty = NO_JOB) and the lock is given back.
# 2 = open: the lock stays (nothing is known, or it is another command's by now).
settle_submission() {
    local ids="" ids_rc=0 now rec
    if [ "$LOCK_HELD" -eq 1 ]; then
        :
    else
        return 0
    fi
    LOCK_HELD=0
    if [ "$LOCK_SENT" -eq 1 ]; then
        SENT_ID=""
        ids="$(squeue -h -u "$USER_NAME" -n "$LOCK_JOB" -o '%i' 2>/dev/null)"
        ids_rc=$?
        ids="$(printf '%s\n' "$ids" | awk 'NF')"
    fi
    if lock_is_anothers; then
        echo "STOP the open submission in this folder is another command's now: its lock and its marker are left as they are"
        return 2
    fi
    if [ "$LOCK_SENT" -eq 1 ]; then
        # the marker after the queue: a job that has started has written its number there before it could leave the queue
        now="$(marker_number "$RUN/$LOCK_MARK")"
        if [ -n "$now" ] && [ "$now" = "$LOCK_HAD" ]; then
            now=""
        fi
        if [ -n "$now" ]; then
            SENT_ID="$now"
            echo "  NOTE ${LOCK_MARK} holds a new number by now: this submission is job ${SENT_ID}"
        elif [ "$ids_rc" -ne 0 ]; then
            echo "STOP whether the job ${LOCK_JOB} was made is not known: the queue does not answer (rc=${ids_rc}).  Nothing more is submitted from this folder until this command finds out: bash ${RUN}/r3_run.sh release"
            return 2
        elif [ -n "$ids" ]; then
            SENT_ID="$(clean_job_id "$ids" || true)"
            rec=1
            if [ -n "$SENT_ID" ]; then
                record_submission "$RUN/$LOCK_MARK" "$SENT_ID"
                rec=$?
            fi
            case "$rec" in
                0) echo "  NOTE sbatch gave no job number, but the queue has the job ${LOCK_JOB}: recorded as job ${SENT_ID}" ;;
                3)
                    now="$(marker_number "$RUN/$LOCK_MARK")"
                    echo "  NOTE the queue has the job ${SENT_ID}, but ${LOCK_MARK} holds the number of job ${now}: job ${SENT_ID} will compute nothing"
                    SENT_ID="$now"
                    ;;
                *)
                    echo "STOP the queue has the job ${LOCK_JOB} as $(printf '%s' "$ids" | tr '\n' ' ' | tr -cd '0-9_ ' | cut -c1-80), but its number could not be recorded in ${LOCK_MARK}.  Nothing more is submitted from this folder until it is: bash ${RUN}/r3_run.sh release"
                    return 2
                    ;;
            esac
        fi
    fi
    give_lock_back
    return 0
}

# The number of an older job (over, submission_over) goes to <marker>.over_<job number> before sbatch is asked: the new job would take
# it for another job of its own submission.  v2.9.2 (CK291-02): that number only.  A command that waited here for long may find
# the number of a job in the marker that was submitted meanwhile (its lock was given back, 'release' on another login node).
set_marker_aside() {
    local mark="$RUN/$LOCK_MARK" aside="$RUN/${LOCK_MARK}.over_${LOCK_HAD}" got
    # a process is at its turn for milliseconds: a turn of some minutes was left by a killed one
    find "$(marker_turn "$mark")" -maxdepth 0 -mmin +5 -exec rmdir {} \; 2>/dev/null
    if [ -n "$LOCK_HAD" ] && [ "$(marker_number "$mark")" = "$LOCK_HAD" ]; then
        mv -fT "$mark" "$aside" 2>/dev/null
        got="$(marker_number "$aside")"
        if [ -z "$got" ] || [ "$got" = "$LOCK_HAD" ]; then
            :
        else
            mv -nT "$aside" "$mark" 2>/dev/null
            echo "STOP another submission was made while this command waited (${LOCK_MARK}: job ${got}) - nothing was submitted"
            return 2
        fi
    fi
    if [ -n "$LOCK_HAD" ] && [ "$(marker_number "$mark")" = "$LOCK_HAD" ]; then
        echo "STOP the marker of the older job ${LOCK_HAD} could not be renamed (${LOCK_MARK}) - nothing was submitted"
        return 2
    fi
    return 0
}

# $1 = the job's own name, $2 = the name of its marker in the run folder, $3 = what it is, for the messages.  0 = this command
# holds the lock and the submission may be made: no job of it is recorded (or that job is over, submission_over) or queued.
take_submission() {
    local ids
    own_folder || { echo "STOP this command could not make a folder of its own in ${RUN} (no room or no permission there) - nothing was submitted"; return 2; }
    if mkdir "$SUBMIT_LOCK" 2>/dev/null; then
        :
    else
        no_open_submission || return 2
        echo "STOP the lock folder of this submission could not be made in ${RUN} (no room or no permission there) - nothing was submitted"
        return 2
    fi
    LOCK_HELD=1
    LOCK_SENT=0
    LOCK_JOB="$1"
    LOCK_MARK="$2"
    LOCK_HAD="$(marker_number "$RUN/$LOCK_MARK")"
    SENT_ID=""
    LOCK_NOTE="$(printf '%s\n%s\n%s\n%s\n%s' "$LOCK_JOB" "$LOCK_MARK" "$$" "$$.$(date '+%s').${RANDOM}${RANDOM}" "had=${LOCK_HAD}")"
    printf '%s\n' "$LOCK_NOTE" 2>/dev/null > "$SUBMIT_LOCK/what"
    if [ "$(cat "$SUBMIT_LOCK/what" 2>/dev/null)" = "$LOCK_NOTE" ]; then
        :
    else
        LOCK_NOTE="$(cat "$SUBMIT_LOCK/what" 2>/dev/null)"    # what it could write: this lock is still its own
        echo "STOP this submission could not be noted in the run folder - nothing was submitted"
        return 2
    fi
    submission_over "$RUN/$LOCK_MARK" "$3" || return 2
    ids="$(squeue -h -u "$USER_NAME" -n "$LOCK_JOB" -o '%i' 2>/dev/null)" || { echo "STOP the queue does not answer - nothing was submitted"; return 2; }
    if [ -n "$ids" ] && [ "$ids" = "$LOCK_HAD" ]; then
        :
    else
        set_marker_aside || return 2
    fi
    if [ -n "$ids" ]; then
        LOCK_SENT=1
        settle_submission || return 2
        echo "STOP this submission is already in the queue (job ${SENT_ID})"
        return 2
    fi
    return 0
}

# $1 = the batch file.  0 = submitted: SENT_ID is the job number and it stands in the marker.
send_submission() {
    local raw sb_rc rec now
    LOCK_SENT=1
    raw="$(sbatch --parsable "$1")"
    sb_rc=$?
    SENT_ID="$(clean_job_id "$raw" || true)"
    if [ "$sb_rc" -eq 0 ] && [ -n "$SENT_ID" ]; then
        record_submission "$RUN/$LOCK_MARK" "$SENT_ID"
        rec=$?
        if [ "$rec" -eq 1 ]; then
            LOCK_HELD=0
            echo "STOP job ${SENT_ID} was submitted, but its number could not be recorded in ${LOCK_MARK}: the job writes it there when it starts, or computes nothing.  Nothing more is submitted from this folder until then: bash ${RUN}/r3_run.sh release   (job ${SENT_ID})"
            return 2
        fi
        LOCK_HELD=0
        give_lock_back
        if [ "$rec" -eq 3 ]; then
            now="$(marker_number "$RUN/$LOCK_MARK")"
            echo "STOP job ${SENT_ID} was submitted, but this submission is job ${now}'s by now (${LOCK_MARK}): job ${SENT_ID} will compute nothing when it starts"
            return 2
        fi
        return 0
    fi
    settle_submission || return 2
    if [ -n "$SENT_ID" ]; then
        return 0
    fi
    echo "STOP sbatch submission failed (rc=${sb_rc}): ${NO_JOB}"
    return 2
}

do_release() {
    local pid
    require_marker || return 2
    if [ -d "$SUBMIT_LOCK" ]; then
        :
    else
        echo "OK no submission is open in this folder"
        return 0
    fi
    LOCK_NOTE="$(cat "$SUBMIT_LOCK/what" 2>/dev/null)"
    LOCK_JOB="$(printf '%s\n' "$LOCK_NOTE" | sed -n 1p)"
    LOCK_MARK="$(printf '%s\n' "$LOCK_NOTE" | sed -n 2p)"
    pid="$(printf '%s\n' "$LOCK_NOTE" | sed -n 3p | tr -cd '0-9')"
    LOCK_HAD="$(printf '%s\n' "$LOCK_NOTE" | sed -n 5p | tr -cd '0-9')"
    if [ -n "$pid" ] && ps -p "$pid" -o args= 2>/dev/null | grep -q 'r3_run'; then
        echo "STOP the command that is submitting is still at work (process ${pid}) - wait for it"
        return 2
    fi
    LOCK_HELD=1
    LOCK_SENT=1
    own_folder
    case "$LOCK_MARK" in
        jobid.txt|rerun_env.jobid|rerun_S3B0R3_*_attempt_*.jobid) : ;;
        *) LOCK_SENT=0 ;;    # cut before the note was whole: sbatch comes after it, so nothing was sent
    esac
    settle_submission || return 2
    if [ -n "$SENT_ID" ]; then
        echo "RELEASED the open submission was made: job ${SENT_ID}"
    else
        echo "RELEASED ${NO_JOB}"
    fi
    return 0
}

# A command that was cut while sbatch was at work says how it stands.
on_exit() {
    local cut="$LOCK_HELD$LOCK_SENT"
    if settle_submission && [ "$cut" = "11" ] && [ -z "$SENT_ID" ]; then
        echo "  NOTE ${NO_JOB}"
    fi
    rm -rf "$CALL"
}

any_attempt() {
    local f
    for f in "$OUT"/*/attempt_*; do
        if [ -e "$f" ]; then
            return 0
        fi
    done
    return 1
}

# v2.9.1 (CA29-01): arms on disk and no number of their launch (its marker was removed by hand): where the number stands
WHERE_NUMBER="arms have started in this folder, but jobid.txt holds no job number: it stands in their run records (job_id in ${OUT}/<arm>/attempt_1/run_record.json) and belongs into ${RUN}/jobid.txt; status / rerun go on from there"

launch_number_known() {
    if [ -n "$(marker_number "$RUN/jobid.txt")" ]; then
        return 0
    fi
    if any_attempt; then
        echo "STOP ${WHERE_NUMBER}"
    else
        echo "STOP nothing was launched from this folder"
    fi
    return 2
}

launched() {
    if [ -n "$(marker_number "$RUN/jobid.txt")" ] || any_attempt; then
        return 0
    fi
    echo "STOP nothing was launched from this folder"
    return 2
}

do_start() {
    local go_flag=0 dft_flag=0 seal_flag=0
    shift || true
    while [ $# -gt 0 ]; do
        case "$1" in
            --confirm-first-author-go) go_flag=1 ;;
            --confirm-dft-notified) dft_flag=1 ;;
            --confirm-r2-hold-sealed) seal_flag=1 ;;
            *)
                echo "STOP unknown start option: $1"
                return 2
                ;;
        esac
        shift
    done
    if [ "$go_flag" -ne 1 ] || [ "$dft_flag" -ne 1 ] || [ "$seal_flag" -ne 1 ]; then
        echo "STOP launch refused: requires --confirm-first-author-go AND --confirm-dft-notified AND --confirm-r2-hold-sealed"
        return 2
    fi
    require_marker || return 2
    no_open_submission || return 2
    require_py || return 2
    if any_attempt; then
        if [ -n "$(marker_number "$RUN/jobid.txt")" ]; then
            echo "STOP a job id is already recorded in this folder and arms have started (one launch per folder) - use status / rerun"
        else
            echo "STOP one launch per folder: ${WHERE_NUMBER}"
        fi
        return 2
    fi
    if [ -n "$(marker_number "$RUN/jobid.txt")" ]; then
        own_answers || return 2
        # v2.9.2 (CK291-01): once more after the answers: the job may have started, and be over, since the first look
        if any_attempt; then
            echo "STOP a job id is already recorded in this folder and arms have started (one launch per folder) - use status / rerun"
            return 2
        fi
        submission_over "$RUN/jobid.txt" "the launch (one per folder)" || return 2
    fi
    local mk dec
    if [ -f "$RUN/.s3r3_probe_status" ]; then
        mk="$(head -n 1 "$RUN/.s3r3_probe_status" 2>/dev/null)"
    else
        echo "STOP probe result missing - run probe first (pre-launch rule, section 4-3)"
        return 2
    fi
    dec="$("$PY" -I "$DRIVER" --read-probe "$RUN/r3_probe.json" --workers "$WORKERS" --slurm-mem-gb "$SLURM_MEM_GB" --for-launch 2>/dev/null | head -n 1)"
    if [ "$mk" = "$dec" ]; then
        :
    else
        echo "STOP probe marker (${mk}) does not match the reproduced probe decision (${dec})"
        return 2
    fi
    if [ "$dec" = "LAUNCH_OK" ]; then
        :
    else
        echo "STOP probe decision ${dec} - launch refused (report to the first author; no automatic C-1)"
        return 2
    fi
    do_check "start" || return 2
    mkdir -p "$OUT"
    take_submission "$JOB_NAME" "jobid.txt" "the launch (one per folder)" || return 2
    local sb="$RUN/r3_slurm.sbatch"
    write_sbatch "$sb" "$CPUS" "$WORKERS" "all" 1 "$LOCK_JOB" || return 2
    send_submission "$sb" || return 2
    echo "SUBMITTED job_id=${SENT_ID} arms=9 workers=${WORKERS} cpus=${CPUS} time=${SLURM_TIME} qos=${SLURM_QOS} (largest arms first)"
    echo "watch: watch -n 30 'squeue -u \"\$USER\"; bash ${RUN}/r3_run.sh status'"
    return 0
}

do_rerun() {
    local go_flag=0 dft_flag=0 arm=""
    shift || true
    while [ $# -gt 0 ]; do
        case "$1" in
            --confirm-first-author-go) go_flag=1 ;;
            --confirm-dft-notified) dft_flag=1 ;;
            --arm)
                shift
                arm="${1:-}"
                ;;
            *)
                echo "STOP unknown rerun option: $1"
                return 2
                ;;
        esac
        shift
    done
    require_marker || return 2
    if [ "$go_flag" -ne 1 ] || [ "$dft_flag" -ne 1 ]; then
        echo "STOP rerun refused: requires --confirm-first-author-go AND --confirm-dft-notified"
        return 2
    fi
    no_open_submission || return 2
    require_py || return 2
    if in_arms "$arm"; then
        :
    else
        echo "STOP --arm is not one of the nine registered arm ids"
        return 2
    fi
    launch_number_known || return 2
    verify_code_pins || { echo "STOP code pins"; return 2; }
    slurm_checks 1 1 || { echo "STOP slurm checks (rerun = one cpu, one worker)"; return 2; }
    driver_check || { echo "STOP driver check"; return 2; }
    own_answers || return 2
    local chk chk_rc att
    chk="$("$PY" -I "$DRIVER" --rerun-check --arm "$arm" --out "$OUT" --accounting "$SUBMIT_ACC" 2>/dev/null)"
    chk_rc=$?
    chk="$(printf '%s\n' "$chk" | head -n 1)"
    case "$chk" in
        RERUN_ALLOWED*|FIRST_RUN_ALLOWED*) att="$(printf '%s\n' "$chk" | sed 's/.*attempt=//' | tr -cd '0-9')" ;;
        *)
            echo "STOP evaluator refused the rerun: ${chk} (rc=${chk_rc}) - judged on the answers above; if they do not name the end of the arm's job (or of the launch, for a first run), run the same command again when they do"
            return 2
            ;;
    esac
    if is_safe_uint "$att" 9 && [ "$att" -ge 1 ]; then
        :
    else
        echo "STOP unexpected attempt number from the evaluator"
        return 2
    fi
    local name="rerun_${arm}_attempt_${att}"
    take_submission "${JOB_NAME}r_${arm}_${att}" "${name}.jobid" "attempt ${att} of this arm" || return 2
    local sb="$RUN/r3_${name}.sbatch" acc="$RUN/${name}.${CALL##*.}.accounting.txt"
    mv -f "$SUBMIT_ACC" "$acc" || { echo "STOP the answers of this submission could not be stored"; return 2; }
    write_sbatch "$sb" 1 1 "$arm" "$att" "$LOCK_JOB" "" "$acc" || return 2
    send_submission "$sb" || return 2
    echo "SUBMITTED_RERUN job_id=${SENT_ID} arm=${arm} attempt=${att} (this arm only; the evaluator allowed it)"
    return 0
}

do_rerun_env() {
    local go_flag=0 dft_flag=0 env_flag=0 reason="" clean=""
    shift || true
    while [ $# -gt 0 ]; do
        case "$1" in
            --confirm-first-author-go) go_flag=1 ;;
            --confirm-dft-notified) dft_flag=1 ;;
            --confirm-env-change) env_flag=1 ;;
            --reason)
                shift
                reason="${1:-}"
                ;;
            *)
                echo "STOP unknown rerun-env option: $1"
                return 2
                ;;
        esac
        shift
    done
    require_marker || return 2
    if [ "$go_flag" -ne 1 ] || [ "$dft_flag" -ne 1 ] || [ "$env_flag" -ne 1 ]; then
        echo "STOP environment-change rerun refused: requires --confirm-first-author-go AND --confirm-dft-notified AND --confirm-env-change"
        return 2
    fi
    no_open_submission || return 2
    require_py || return 2
    clean="$(printf '%s' "$reason" | tr -cd 'A-Za-z0-9_.-' | cut -c1-80)"
    if [ -z "$clean" ] || [ "$clean" = "$reason" ]; then
        :
    else
        echo "STOP --reason must be one word of A-Z a-z 0-9 _ . - (at most 80 characters)"
        return 2
    fi
    if [ -z "$clean" ]; then
        echo "STOP --reason is required (written before any value is opened)"
        return 2
    fi
    launch_number_known || return 2
    verify_code_pins || { echo "STOP code pins"; return 2; }
    slurm_checks "$CPUS" "$WORKERS" || { echo "STOP slurm checks"; return 2; }
    driver_check || { echo "STOP driver check"; return 2; }
    own_answers || return 2
    local chk
    chk="$("$PY" -I "$DRIVER" --env-change-check --out "$OUT" --accounting "$SUBMIT_ACC" 2>/dev/null | head -n 1)"
    case "$chk" in
        ENV_CHANGE_ALLOWED*) : ;;
        *)
            echo "STOP evaluator refused the environment change: ${chk} - judged on the answers above; if they do not name the end of the first runs' job, run the same command again when they do"
            return 2
            ;;
    esac
    take_submission "${JOB_NAME}e" "rerun_env.jobid" "the nine-arm environment change (once)" || return 2
    local sb="$RUN/r3_rerun_env.sbatch" acc="$RUN/rerun_env.${CALL##*.}.accounting.txt"
    mv -f "$SUBMIT_ACC" "$acc" || { echo "STOP the answers of this submission could not be stored"; return 2; }
    write_sbatch "$sb" "$CPUS" "$WORKERS" "all" 2 "$LOCK_JOB" "$clean" "$acc" || return 2
    send_submission "$sb" || return 2
    echo "SUBMITTED_ENV_CHANGE job_id=${SENT_ID} arms=9 attempt=2 reason=${clean} (judged by the new runs; first-run receipts kept)"
    return 0
}

# v2.7 (R3V6C-P107): one round of queries = one new accounting file.  Every recorded job is asked again; only a state
# confirmed in this round gets its line, so an empty answer, a failed query, an unknown state or a job seen in the queue
# leaves no older state behind (no rerun permission from a stale TIMEOUT).  The replaced text goes to
# job_accounting_history.txt.  The round is collected in this command's own folder (own_folder)
# and takes the file's name in one step, so two status calls at the same time never mix their answers.
accounting_round_end() {
    local cur="$OUT/job_accounting.txt" copy="${1:-}" now
    if [ -n "$copy" ] && [ -f "$ACC_ROUND" ]; then
        cat "$ACC_ROUND" > "$copy"
    fi
    if [ -d "$OUT" ]; then
        :
    else
        return 0
    fi
    if : 2>/dev/null >> "$ACC_ROUND"; then
        if [ -f "$cur" ]; then
            if [ "$(cat "$cur")" = "$(cat "$ACC_ROUND")" ]; then
                rm -f "$ACC_ROUND"
                return 0
            fi
            now="$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
            awk -v t="$now" 'NF {print t, $0}' "$cur" >> "$OUT/job_accounting_history.txt"
        elif [ -s "$ACC_ROUND" ]; then
            :
        else
            rm -f "$ACC_ROUND"
            return 0
        fi
        if mv -f "$ACC_ROUND" "$cur"; then
            return 0
        fi
    fi
    # this round could not be stored: the older states are set aside, never left as the current answer
    if [ -f "$cur" ]; then
        if mv -f "$cur" "$OUT/job_accounting_set_aside.txt"; then
            return 0
        fi
        # v2.9 (R3V8C-P202): not even that - the file is emptied, and the round has failed whatever it says now
        : 2>/dev/null > "$cur"
        if [ -s "$cur" ]; then
            echo "STOP the accounting answers could not be stored in the results folder, and the older ones could not be removed: they still stand there, and no rerun may be decided from this folder until it can be written"
        else
            echo "STOP the accounting answers could not be stored in the results folder (renaming fails there); the older ones no longer count"
        fi
        return 2
    fi
    return 0
}

job_state() {
    local jid="$1" q_out q_rc q q_line q_n err acc acc_out="" acc_line acc_rc acc_n
    q_out="$(squeue -h -j "$jid" -o '%T' 2>"$SQ_ERR")"
    q_rc=$?
    # v2.4 (R3V23-P106): the queue answer decides whether the accounting is asked, so it is read exactly as well -
    # one non-blank line holding one known state; any other answer is no state (nothing recorded, no permission)
    q_n="$(printf '%s\n' "$q_out" | awk 'NF' | wc -l | tr -d '[:space:]')"
    q_line="$(printf '%s\n' "$q_out" | awk 'NF {print; exit}')"
    if [ "$q_rc" -eq 0 ] && [ -n "$q_line" ]; then
        if [ "${q_n:-0}" -eq 1 ] && q="$(exact_state "$q_line")"; then
            echo "state=${q}"
        else
            echo "state=SQUEUE_UNKNOWN_STATE"
        fi
        return 0
    fi
    err="$(head -n 1 "$SQ_ERR" 2>/dev/null | sed 's/.*error: //' | tr -cd 'A-Za-z0-9 ._-' | cut -c1-80)"
    acc=""
    acc_line=""
    acc_rc=0
    acc_n=0
    if command -v sacct >/dev/null 2>&1; then
        acc_out="$(sacct -n -X -P -j "$jid" -o JobID,State 2>/dev/null)"
        acc_rc=$?
        acc_n="$(printf '%s\n' "$acc_out" | awk 'NF' | wc -l | tr -d '[:space:]')"
        # v2.4 (R3V23-P106): the whole line, not a filtered first word (TIMEOUT2| was read TIMEOUT before)
        acc_line="$(printf '%s\n' "$acc_out" | awk 'NF {print; exit}')"
        # v2.9.3 (R3V9C-P101): a state is this job's only behind this job's number
        case "$acc_line" in
            "${jid}|"*) acc="$(exact_state "${acc_line#"${jid}|"}" || true)" ;;
        esac
    fi
    if [ "$acc_rc" -ne 0 ]; then
        echo "state=ACCOUNTING_QUERY_FAILED_RC_${acc_rc} squeue_error=${err}"
        return 0
    fi
    if [ "${acc_n:-0}" -gt 1 ]; then
        echo "state=ACCOUNTING_AMBIGUOUS_LINES_${acc_n} squeue_error=${err}"
        return 0
    fi
    if [ -n "$acc" ]; then
        mkdir -p "$OUT"
        printf '%s %s\n' "$jid" "$acc" >> "$ACC_ROUND"
        if [ "$q_rc" -ne 0 ]; then
            echo "state=LEFT_QUEUE_ACCOUNTING_${acc} squeue_error=${err}"
        else
            echo "state=LEFT_QUEUE_ACCOUNTING_${acc}"
        fi
        return 0
    fi
    if [ -n "$acc_line" ]; then
        echo "state=ACCOUNTING_UNKNOWN_STATE squeue_error=${err}"
        return 0
    fi
    if [ "$q_rc" -ne 0 ]; then
        echo "state=SQUEUE_ERROR_RC_${q_rc} squeue_error=${err}"
    else
        echo "state=FINISHED_OR_LEFT_QUEUE_NO_ACCOUNTING"
    fi
    return 0
}

# do_status [FILE]: this round's own answers go to FILE as well (v2.8: rerun / rerun-env / start judge on them)
do_status() {
    local st copy="${1:-}"
    st="$(marker_state)"
    if [ "$st" = "OK" ]; then
        :
    else
        echo "STATUS marker=${st} run_dir=${RUN} - not an r3 folder"
        return 2
    fi
    echo "ACTIVE run_dir=${RUN} code_dir=${CODE} out_dir=${OUT} marker=OK"
    # a round starts empty (v2.8, CA27-10): the folder is new.  Without one the answers are shown and cannot be stored
    own_folder
    if [ -n "$copy" ]; then
        : > "$copy"
    fi
    local state="state=NOT_STARTED" id_tag="job=none" jid f asked=0
    jid="$(marker_number "$RUN/jobid.txt")"
    if [ -n "$jid" ]; then
        id_tag="job=${jid}"
        if command -v squeue >/dev/null 2>&1; then
            state="$(job_state "$jid")"
            asked=1
        fi
    fi
    local reruns=0 rr_states=""
    for f in "$RUN"/rerun_*.jobid; do
        jid="$(marker_number "$f")"
        if [ -n "$jid" ]; then
            reruns=$((reruns + 1))
            if command -v squeue >/dev/null 2>&1; then
                rr_states="${rr_states} rerun_$(job_state "$jid" | awk '{print $1}')"
                asked=1
            fi
        fi
    done
    local stored=0
    if [ "$asked" -eq 1 ]; then
        accounting_round_end "$copy" || stored=2
    fi
    local done_cnt=0 a
    for a in $ARMS; do
        if ls "$OUT/$a"/attempt_*/arm_receipt.json >/dev/null 2>&1; then
            done_cnt=$((done_cnt + 1))
        fi
    done
    local summ="no" pr="none"
    if [ -f "$OUT/r3_summary.json" ]; then
        summ="yes"
    fi
    if [ -f "$RUN/.s3r3_probe_status" ]; then
        # display only: start compares the raw marker with the reproduced probe decision, exactly
        pr="$(head -n 1 "$RUN/.s3r3_probe_status" 2>/dev/null | tr -cd 'A-Z_')"
    fi
    if [ -d "$SUBMIT_LOCK" ]; then
        echo "NOTE a submission from this folder is open (rerun / start wait for it; release looks for its job)"
    fi
    echo "STATUS ${state} ${id_tag} arms_done=${done_cnt}/9 reruns=${reruns}${rr_states} summary=${summ} probe=${pr}"
    return "$stored"
}

# v2.8 (CA27-07): the summary again from the stored records (nothing is run, no record is touched, no verdict is printed)
do_summary() {
    require_marker || return 2
    require_py || return 2
    verify_code_pins || { echo "STOP code pins"; return 2; }
    launched || return 2
    "$PY" -I "$DRIVER" --rewrite-summary --out "$OUT"
    return $?
}

do_bundle() {
    local kind="$1"
    require_marker || return 2
    require_py || return 2
    verify_code_pins || { echo "STOP code pins"; return 2; }
    launched || return 2
    local dest="$RUN/r3_receipt.tgz"
    local extra=""
    if [ "$kind" = "partial" ]; then
        dest="$RUN/r3_partial_receipt.tgz"
        extra="--partial"
    fi
    if [ -n "$DENYLIST" ]; then
        "$PY" -I "$DRIVER" --make-bundle $extra --out "$OUT" --run-dir "$RUN" --dest "$dest" --extra-path "$CODE" --denylist "$DENYLIST"
        return $?
    fi
    "$PY" -I "$DRIVER" --make-bundle $extra --out "$OUT" --run-dir "$RUN" --dest "$dest" --extra-path "$CODE"
    return $?
}

trap on_exit EXIT
cmd="${1:-check}"
case "$cmd" in
    check) do_check "normal" ;;
    probe) do_probe ;;
    start) do_start "$@" ;;
    rerun) do_rerun "$@" ;;
    rerun-env) do_rerun_env "$@" ;;
    release) do_release ;;
    status) do_status ;;
    summary) do_summary ;;
    bundle) do_bundle "full" ;;
    bundle-partial) do_bundle "partial" ;;
    *)
        echo "Usage: r3_run.sh <check|probe|start|rerun|rerun-env|release|status|summary|bundle|bundle-partial>"
        exit 2
        ;;
esac
exit $?
