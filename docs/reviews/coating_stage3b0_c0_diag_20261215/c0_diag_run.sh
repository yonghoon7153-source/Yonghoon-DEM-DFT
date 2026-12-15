#!/bin/bash
# Coating 2D MPM Stage 3B-0 r2 HOLD disposition, step 1 - C-0 diagnostic block runner (cluster CPU partition, Slurm).
# DEVELOPMENT_DATA_ONLY - diagnostic only, no gate, no verdict.  Plan: docs/reviews/coating_3b0r2_hold_disposition_plan_20261215.md
# Reads ONLY C0D_* variables: generic RUN_DIR / OUT_DIR / CODE_ROOT / PY_VENV left in the shell are ignored (C3R2A-P202).
# Every command except check refuses a folder without the exact stage marker; status prints the active paths (C3R2C-P203).
# Never embeds host aliases, host names, addresses, accounts or private home paths.
# Usage (after the block installed this file and the code bundle was unpacked into the code folder):
#   C0D_PY=<venv_python> bash ~/coating_c0_diag_20261215/c0_diag_run.sh check
#   C0D_PY=<venv_python> bash ~/coating_c0_diag_20261215/c0_diag_run.sh dry-bench
#   C0D_PY=<venv_python> bash ~/coating_c0_diag_20261215/c0_diag_run.sh start --confirm-first-author-go --confirm-dft-notified
#   bash ~/coating_c0_diag_20261215/c0_diag_run.sh status
#   C0D_PY=<venv_python> bash ~/coating_c0_diag_20261215/c0_diag_run.sh bundle            (or bundle-partial)

set -u

STAGE_MARKER_TEXT="coating_stage3b0_c0_diag_20261215"
RUN="${C0D_RUN_DIR:-$HOME/coating_c0_diag_20261215}"
CODE="${C0D_CODE_DIR:-$RUN/code}"
OUT="${C0D_OUT_DIR:-$RUN/out}"
PY="${C0D_PY:-}"
LIMIT_S="${C0D_LIMIT_S:-128700}"
SLURM_PARTITION="${C0D_SLURM_PARTITION:-cpu}"
SLURM_QOS="${C0D_SLURM_QOS:-cpu-60}"
SLURM_TIME="${C0D_SLURM_TIME:-36:00:00}"
SLURM_CPU_CAP="${C0D_SLURM_CPU_CAP:-60}"
SLURM_RESERVE="${C0D_SLURM_RESERVE:-20}"
SLURM_MEM_GB="${C0D_SLURM_MEM_GB:-32}"
JOB_NAME="${C0D_JOB_NAME:-s3b0c0dg}"
DRY_BENCH_STEPS="${C0D_DRY_BENCH_STEPS:-200}"
DENYLIST="${C0D_DENYLIST_FILE:-}"
WORKERS="${C0D_WORKERS:-8}"
CPUS="${C0D_SLURM_CPUS:-$WORKERS}"
USER_NAME="${USER:-$(id -un 2>/dev/null)}"
DRIVER="$CODE/scripts/coating_mpm_stage3b0_c0_diag.py"

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export BLIS_NUM_THREADS=1

ARMS_WITH_D4="C0D_D0_C18_DT36_S202 C0D_D1_C18_DT36H_S202 C0D_D2_C24_DT24Q_S202 C0D_D3_C36_DT36Q_S202 C0D_D4_C48_DT48H_S202 C0D_D5_C18_DT36_S101 C0D_D6_C24_DT24H_S101 C0D_D7_C36_DT36H_S101"
ARMS_WITHOUT_D4="C0D_D0_C18_DT36_S202 C0D_D1_C18_DT36H_S202 C0D_D2_C24_DT24Q_S202 C0D_D3_C36_DT36Q_S202 C0D_D5_C18_DT36_S101 C0D_D6_C24_DT24H_S101 C0D_D7_C36_DT36H_S101"

PINNED_SHA256="
d3bd6cedc796262d6ee365cca4f9ed2395be06b94a62eb4ff159510a667a83df  scripts/coating_mpm_stage3b0_c0_diag.py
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
    for v in RUN_DIR OUT_DIR CODE_ROOT PY_VENV RUN_MODE HOST_ROLE LIMIT_S; do
        if [ -n "$(printenv "$v" 2>/dev/null)" ]; then
            echo "  NOTE generic variable ${v} is set in this shell - ignored (this runner reads only C0D_* variables)"
        fi
    done
}

marker_state() {
    local mk="$RUN/.c0d_stage_marker"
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
    echo "STOP stage marker ${st} in active run_dir=${RUN} - not a C-0 diagnostic folder (run check in a fresh folder first)"
    return 2
}

require_py() {
    if [ -z "$PY" ]; then
        echo "STOP C0D_PY unset - pass the venv python path explicitly"
        return 2
    fi
    if [ -x "$PY" ]; then
        return 0
    fi
    echo "STOP C0D_PY is not executable"
    return 2
}

verify_code_pins() {
    local bad=0 total=0
    local expect_sha rel_path got_sha
    if [ -d "$CODE" ]; then
        :
    else
        echo "  FAIL code folder missing (unpack c0_diag_code.tgz into the code folder first)"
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
        echo "  OK code sha256 pins: ${total}/${total} matched (locked 3A 4a06dcd7... 3B b31cb64b... r2 ab689901...)"
        return 0
    fi
    return 1
}

expected_arms() {
    case "$1" in
        with_d4) echo "$ARMS_WITH_D4" ;;
        without_d4) echo "$ARMS_WITHOUT_D4" ;;
        *) echo "" ;;
    esac
}

slurm_checks() {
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
            echo "  FAIL queue: ${same_cnt} job(s) named ${JOB_NAME} already queued or running"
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
        if is_safe_uint "$used" 1000000 && is_safe_uint "$CPUS" 1000 && is_safe_uint "$SLURM_CPU_CAP" 1000 && is_safe_uint "$SLURM_RESERVE" 1000 && [ "$CPUS" -gt 0 ]; then
            if [ "$CPUS" -lt "$WORKERS" ]; then
                echo "  FAIL cpus=${CPUS} < workers=${WORKERS}"
                fail=$((fail + 1))
            elif [ $((10#$used + 10#$CPUS)) -gt "$SLURM_CPU_CAP" ]; then
                echo "  FAIL qos ${SLURM_QOS}: used=${used} + req=${CPUS} > cap=${SLURM_CPU_CAP}"
                fail=$((fail + 1))
            elif [ $((10#$CPUS + 10#$SLURM_RESERVE)) -gt "$SLURM_CPU_CAP" ]; then
                echo "  FAIL qos ${SLURM_QOS}: req=${CPUS} + reserved share of the other wave=${SLURM_RESERVE} > cap=${SLURM_CPU_CAP}"
                fail=$((fail + 1))
            else
                echo "  OK qos ${SLURM_QOS}: used=${used} + req=${CPUS} <= cap=${SLURM_CPU_CAP} (req + reserve ${SLURM_RESERVE} <= cap)"
            fi
        else
            echo "  FAIL invalid numeric cpu values: used=${used} req=${CPUS} cap=${SLURM_CPU_CAP} reserve=${SLURM_RESERVE}"
            fail=$((fail + 1))
        fi
    fi
    return "$fail"
}

do_check() {
    local mode="${1:-normal}"
    local fail=0
    echo "=== Coating 3B-0 r2 HOLD disposition step 1 - C-0 diagnostic block check (DEVELOPMENT_DATA_ONLY, no verdict) ==="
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
            others="$(ls -A "$RUN" 2>/dev/null | awk '$0 == "c0_diag_run.sh" || $0 == "code" {next} {c++} END {print c+0}')"
            if [ "$mode" = "normal" ] && [ "${others:-1}" -eq 0 ]; then
                printf '%s\n' "$STAGE_MARKER_TEXT" > "$RUN/.c0d_stage_marker"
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
        echo "  OK per-arm limit_s=${LIMIT_S} (36 h job: each arm stops itself before the job limit)"
    else
        echo "  FAIL limit_s=${LIMIT_S} must be a positive integer <= 129600"
        fail=$((fail + 1))
    fi
    if is_safe_uint "$WORKERS" 16 && [ "$WORKERS" -gt 0 ] && is_safe_uint "$SLURM_MEM_GB" 4096 && [ "$SLURM_MEM_GB" -gt 0 ] && is_safe_uint "$DRY_BENCH_STEPS" 100000 && [ "$DRY_BENCH_STEPS" -gt 0 ]; then
        echo "  OK workers=${WORKERS} cpus=${CPUS} mem=${SLURM_MEM_GB}G dry_bench_steps=${DRY_BENCH_STEPS}"
    else
        echo "  FAIL workers / mem / dry-bench steps out of range"
        fail=$((fail + 1))
    fi
    if require_py; then
        local py_info
        py_info="$("$PY" -c 'import platform, numpy; print(platform.python_version(), numpy.__version__)' 2>/dev/null || true)"
        if [ -n "$py_info" ]; then
            echo "  OK python/numpy = ${py_info} (r2 ran on 3.10.20 / 1.26.4 - if different, D0 may not replay bit for bit and then diagnostic cells are not mixed with r2 cells)"
        else
            echo "  FAIL C0D_PY cannot import numpy"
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
    if slurm_checks; then
        :
    else
        fail=$((fail + 1))
    fi
    if [ "$fail" -eq 0 ]; then
        local chk_out chk_rc chk_ok
        chk_out="$("$PY" "$DRIVER" --check 2>&1)"
        chk_rc=$?
        chk_ok="$("$PY" -c 'import json, sys; d=json.loads(sys.stdin.read()); print("OK" if d.get("status")=="CHECK_C0_DIAG_OK" and d.get("physics_result") is False and d.get("diagnostic_only") is True and d.get("n_arms_with_d4")==8 else "BAD")' <<< "$chk_out" 2>/dev/null || echo "BAD")"
        if [ "$chk_rc" -eq 0 ] && [ "$chk_ok" = "OK" ]; then
            echo "  OK driver --check: CHECK_C0_DIAG_OK (pins, engine sources, 8-arm table, geometry incl. 48c)"
        else
            echo "  FAIL driver --check (rc=${chk_rc})"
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

do_dry_bench() {
    require_marker || return 2
    require_py || return 2
    verify_code_pins || { echo "STOP code pins"; return 2; }
    echo "=== dry-bench: 36c and 48c contact-active probes (${DRY_BENCH_STEPS} steps each, observer included), then the fixed D4 rule ==="
    local db_rc dec
    "$PY" "$DRIVER" --dry-bench --dry-bench-steps "$DRY_BENCH_STEPS" --workers "$WORKERS" --slurm-mem-gb "$SLURM_MEM_GB" --out "$RUN/c0d_dry_bench.json"
    db_rc=$?
    dec="$("$PY" "$DRIVER" --read-dry-bench "$RUN/c0d_dry_bench.json" 2>/dev/null | head -n 1)"
    case "$dec" in
        OK_D4_IN|OK_D4_OUT)
            printf '%s\n' "$dec" > "$RUN/.c0d_dry_bench_status"
            echo "DRY_BENCH_DONE decision=${dec} (rc=${db_rc})"
            return 0
            ;;
        *)
            printf 'FAIL\n' > "$RUN/.c0d_dry_bench_status"
            echo "DRY_BENCH_FAIL - start stays blocked (rc=${db_rc})"
            return 2
            ;;
    esac
}

do_start() {
    local go_flag=0 dft_flag=0
    shift || true
    while [ $# -gt 0 ]; do
        case "$1" in
            --confirm-first-author-go) go_flag=1 ;;
            --confirm-dft-notified) dft_flag=1 ;;
            *)
                echo "STOP unknown start option: $1"
                return 2
                ;;
        esac
        shift
    done
    if [ "$go_flag" -ne 1 ] || [ "$dft_flag" -ne 1 ]; then
        echo "STOP launch refused: requires BOTH --confirm-first-author-go AND --confirm-dft-notified"
        return 2
    fi
    require_marker || return 2
    require_py || return 2
    if [ -f "$RUN/jobid.txt" ]; then
        echo "STOP a job id is already recorded in this folder (one submission per folder) - use status"
        return 2
    fi
    local mk dec arm_set n_arms
    if [ -f "$RUN/.c0d_dry_bench_status" ]; then
        mk="$(head -n 1 "$RUN/.c0d_dry_bench_status" 2>/dev/null)"
    else
        echo "STOP dry-bench result missing - run dry-bench first (it decides whether D4 48c is included)"
        return 2
    fi
    dec="$("$PY" "$DRIVER" --read-dry-bench "$RUN/c0d_dry_bench.json" 2>/dev/null | head -n 1)"
    if [ "$mk" = "$dec" ]; then
        :
    else
        echo "STOP dry-bench marker (${mk}) does not match the reproduced dry-bench decision (${dec}) - rerun dry-bench"
        return 2
    fi
    case "$dec" in
        OK_D4_IN) arm_set="with_d4"; n_arms=8 ;;
        OK_D4_OUT) arm_set="without_d4"; n_arms=7 ;;
        *)
            echo "STOP dry-bench decision ${dec} - launch refused"
            return 2
            ;;
    esac
    WORKERS="${C0D_WORKERS:-$n_arms}"
    CPUS="${C0D_SLURM_CPUS:-$WORKERS}"
    do_check "start" || return 2
    mkdir -p "$OUT"
    local sb="$RUN/c0_diag_slurm.sbatch"
    printf '#\041/bin/bash\n' > "$sb"
    cat >> "$sb" <<SBATCH_EOF
#SBATCH --job-name=${JOB_NAME}
#SBATCH --partition=${SLURM_PARTITION}
#SBATCH --qos=${SLURM_QOS}
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=${CPUS}
#SBATCH --mem=${SLURM_MEM_GB}G
#SBATCH --time=${SLURM_TIME}
#SBATCH --output=${OUT}/slurm_%j.out
#SBATCH --error=${OUT}/slurm_%j.err

set -u
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export BLIS_NUM_THREADS=1

"${PY}" "${DRIVER}" --run --out "${OUT}" --workers ${WORKERS} --limit-s ${LIMIT_S} --arm-set ${arm_set}
SBATCH_EOF
    local jid sb_rc
    jid="$(sbatch --parsable "$sb")"
    sb_rc=$?
    if [ "$sb_rc" -eq 0 ] && [ -n "$jid" ]; then
        printf '%s\n' "$jid" > "$RUN/jobid.txt"
        printf '%s\n' "$arm_set" > "$RUN/arm_set.txt"
        echo "SUBMITTED job_id=${jid} arm_set=${arm_set} arms=${n_arms} workers=${WORKERS} cpus=${CPUS} time=${SLURM_TIME} qos=${SLURM_QOS}"
        echo "watch: watch -n 30 'squeue -u \"\$USER\"; bash ${RUN}/c0_diag_run.sh status'"
        return 0
    fi
    echo "STOP sbatch submission failed (rc=${sb_rc})"
    return 2
}

do_status() {
    local st
    st="$(marker_state)"
    if [ "$st" = "OK" ]; then
        :
    else
        echo "STATUS marker=${st} run_dir=${RUN} - not a C-0 diagnostic folder"
        return 2
    fi
    echo "ACTIVE run_dir=${RUN} code_dir=${CODE} out_dir=${OUT} marker=OK"
    local state="NOT_STARTED" id_tag="job=none"
    if [ -f "$RUN/jobid.txt" ]; then
        local jid
        jid="$(head -n 1 "$RUN/jobid.txt" 2>/dev/null | tr -d '[:space:]')"
        id_tag="job=${jid}"
        if [ -n "$jid" ] && command -v squeue >/dev/null 2>&1; then
            local q_out q_rc q
            q_out="$(squeue -h -j "$jid" -o '%T' 2>/dev/null)"
            q_rc=$?
            q="$(printf '%s\n' "$q_out" | head -n 1)"
            if [ "$q_rc" -ne 0 ]; then
                state="SQUEUE_ERROR_RC_${q_rc}"
            elif [ -n "$q" ]; then
                state="$q"
            else
                state="FINISHED_OR_LEFT_QUEUE"
            fi
        fi
    fi
    local arm_set="unknown" arms="" n_exp="?" done_cnt=0 a
    if [ -f "$RUN/arm_set.txt" ]; then
        arm_set="$(head -n 1 "$RUN/arm_set.txt" 2>/dev/null | tr -d '[:space:]')"
    fi
    arms="$(expected_arms "$arm_set")"
    if [ -n "$arms" ]; then
        n_exp=0
        for a in $arms; do
            n_exp=$((n_exp + 1))
            if [ -f "$OUT/$a/diag_receipt.json" ]; then
                done_cnt=$((done_cnt + 1))
            fi
        done
    fi
    local summ="no" db="none"
    if [ -f "$OUT/c0_diag_summary.json" ]; then
        summ="yes"
    fi
    if [ -f "$RUN/.c0d_dry_bench_status" ]; then
        db="$(head -n 1 "$RUN/.c0d_dry_bench_status" 2>/dev/null)"
    fi
    echo "STATUS state=${state} ${id_tag} arm_set=${arm_set} arms_done=${done_cnt}/${n_exp} summary=${summ} dry_bench=${db}"
    return 0
}

do_bundle() {
    local kind="$1"
    require_marker || return 2
    require_py || return 2
    verify_code_pins || { echo "STOP code pins"; return 2; }
    local arm_set=""
    if [ -f "$RUN/arm_set.txt" ]; then
        arm_set="$(head -n 1 "$RUN/arm_set.txt" 2>/dev/null | tr -d '[:space:]')"
    fi
    case "$arm_set" in
        with_d4|without_d4) : ;;
        *)
            echo "STOP arm_set.txt missing or invalid - nothing was launched from this folder"
            return 2
            ;;
    esac
    local dest="$RUN/c0_diag_receipt.tgz"
    local extra=""
    if [ "$kind" = "partial" ]; then
        dest="$RUN/c0_diag_partial_receipt.tgz"
        extra="--partial"
    fi
    if [ -n "$DENYLIST" ]; then
        "$PY" "$DRIVER" --make-bundle $extra --out "$OUT" --run-dir "$RUN" --arm-set "$arm_set" --dest "$dest" --extra-path "$CODE" --denylist "$DENYLIST"
        return $?
    fi
    "$PY" "$DRIVER" --make-bundle $extra --out "$OUT" --run-dir "$RUN" --arm-set "$arm_set" --dest "$dest" --extra-path "$CODE"
    return $?
}

cmd="${1:-check}"
case "$cmd" in
    check) do_check "normal" ;;
    dry-bench) do_dry_bench ;;
    start) do_start "$@" ;;
    status) do_status ;;
    bundle) do_bundle "full" ;;
    bundle-partial) do_bundle "partial" ;;
    *)
        echo "Usage: c0_diag_run.sh <check|dry-bench|start|status|bundle|bundle-partial>"
        exit 2
        ;;
esac
