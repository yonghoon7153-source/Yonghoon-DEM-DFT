#!/bin/bash
# Coating 2D MPM Stage 3B-0 r2 (v3.2 ratified, R2-A) — 7-Disk Cluster W_ad=0 Baseline (7 arms)
# De-identified host-agnostic runner: supports RUN_MODE=local (cpu_workstation) or RUN_MODE=slurm (cpu_cluster).
# Enforces 21-file SHA-256 pins in check/bundle/bundle-partial (RI-10), fail-closed Slurm rc/format/overflow/CPU>=workers checks (RI-09),
# dry-bench failure blocking before start (RI-09), external pre-archive manifest & verdict binding (RI-05),
# strict unpack/promotion/sha256 exit-code checks (RI-06), neutral numeric tar owner (0:0), and separate partial recovery archive.
# Never embeds host aliases, hostnames, IPs, accounts, or private home paths.
# Usage:
#   PY_VENV=/path/to/venv/bin/python bash ~/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh check
#   PY_VENV=/path/to/venv/bin/python bash ~/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh dry-bench
#   PY_VENV=/path/to/venv/bin/python bash ~/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh start --confirm-first-author-go --confirm-dft-notified
#   bash ~/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh status
#   PY_VENV=/path/to/venv/bin/python bash ~/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh bundle

set -u

RUN="${RUN_DIR:-$HOME/coating_stage3b0_r2_run_20261213}"
CODE_ROOT="${CODE_ROOT:-$RUN/code}"
OUT_DIR="${OUT_DIR:-$RUN/out}"
RUN_MODE="${RUN_MODE:-local}"
HOST_ROLE="${HOST_ROLE:-cpu_workstation}"
WORKERS="${WORKERS:-7}"
LIMIT_S="${LIMIT_S:-129600}"
MIN_FREE_GB="${MIN_FREE_GB:-20}"
PY_VENV="${PY_VENV:-}"

SLURM_PARTITION="${SLURM_PARTITION:-cpu}"
SLURM_QOS="${SLURM_QOS:-cpu-60}"
SLURM_TIME="${SLURM_TIME:-36:00:00}"
SLURM_CPUS="${SLURM_CPUS:-7}"
SLURM_CPU_CAP="${SLURM_CPU_CAP:-60}"
SLURM_MEM="${SLURM_MEM:-32G}"
JOB_NAME="${JOB_NAME:-s3b0r2_7d}"

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export BLIS_NUM_THREADS=1

EXPECTED_ARMS="S3B0R2_C36_MU50_DT36H_S202 S3B0R2_C36_MU50_DT36_S202 S3B0R2_C36_MU50_DT36_S101 S3B0R2_C24_MU50_DT24H_S202 S3B0R2_C24_MU50_DT36_S202 S3B0R2_C24_MU50_DT24_S202 S3B0R2_C18_MU50_DT36_S202"

PINNED_SHA256="
7e206f0ce83c2dc5d63b290049a7ef45b97447f1b9b7abec783a1a2f153f35b1  docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md
43fbf80ab94186aa9c76ae979e6153e4156df042d5776785837d897fd39b450c  docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md
4b64bcfe6d0975e3bb18d450cfab77c8c3db750dc06f17965c21c5057f3dd72b  docs/reviews/suyoung_floor_contact_20261123/material_floor.py
d45c53f5d8dd43e629fa97eb322cb97446ba894d96c900c4e8976514217d3179  docs/reviews/suyoung_next_registrations_20261125/driver/driver.py
95036c52c76fd468ec6f72f586f86fa7a4b4b1bdf2f5c49d55faa56d8c3a4297  docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py
8b25718d07a8e3dd676cee286a14fac4312ab74e1514ea29f73ea853f7268e08  docs/reviews/suyoung_u6b_setting2_20261123/setting2_u6b.py
b11b4d57306b8f59a35e4e2dbe990f0389c38f03d2a308d349845af87bd38a09  scripts/coating_mpm_cluster_pilot.py
55a8a084b67f3cc7e2c52cf9ef89d0009f3f678dad46acf037b5adde11b3e591  scripts/coating_mpm_cluster_stage2b.py
d2824f1260900082f7482e7460023ec747e0d155341259f306c9cb60bd8e6742  scripts/coating_mpm_cluster_stage2c.py
793931b45c6ba1d7ec987e4b3ce44228186cd9fed32815ad7b85062ec440a4e8  scripts/coating_mpm_impact_pilot.py
4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2  scripts/coating_mpm_stage3a.py
b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31  scripts/coating_mpm_stage3b.py
ab689901ba368029b46a0361c4f23953e4b2e87e43859efc3e6432331de84c33  scripts/coating_mpm_stage3b_r2.py
6e8073230f14142f3f802e1fed316bea22610502a98292e2ef794a123ea7e5f4  scripts/dem_suyoung_sf2d_dev.py
acf5c061032672adb8301fc6b45750c188f8fdc2892350cb7956b64c433f2645  scripts/suyoung_multicontact_dev.py
5db0f1bda90c824a23479401b7744cf8d31fc64f373441abca692dce6717bda5  scripts/suyoung_u6_first_dev.py
50f1a3aec71b750105852dfec281fc7ca9b84f5d4a594ee8fcc10073d4dba762  scripts/suyoung_u6b_dev.py
38c8abeb57ced5c594bbb6cba86192436330a298ff6fe01c2b903bcb4faecb22  scripts/test_coating_mpm_stage3a.py
d5420c356c7d8ba2b2ca12486859e7069b6ae4c6d32b31ca3b889e89c8b896e6  scripts/test_coating_mpm_stage3b.py
df5ba6c5e3fec0a5222330636c6e4405474e9ceef32653d376ab002314b0d518  scripts/test_coating_mpm_stage3b_r2.py
e5cc39a405efa4afb53f06a9d5d4680cb7138f34d86d4a253ca2c3ef571a0a6c  scripts/test_coating_stage3a0_amendment_and_contact.py
"

is_safe_uint() {
    local v="$1"
    local max_v="$2"
    printf '%sX' "$v" | awk -v mx="$max_v" '
        NR == 1 && /^(0|[1-9][0-9]*)X$/ && length($0) <= 8 { sub(/X$/, ""); if (($0 + 0) <= mx) { ok = 1 } }
        NR > 1 { ok = 0; exit 1 }
        END { exit (ok ? 0 : 1) }
    '
}

strict_sha256_file() {
    local target="$1"
    local raw rc nlines digest
    raw="$(sha256sum "$target" 2>/dev/null)"
    rc=$?
    if [ "$rc" -ne 0 ]; then
        return 1
    fi
    nlines="$(printf '%s\n' "$raw" | awk 'NF {c++} END {print c+0}')"
    digest="$(printf '%s\n' "$raw" | awk 'NR==1 && length($1) == 64 && $1 ~ /^[0-9a-f]+$/ {print $1}')"
    if [ "$nlines" -eq 1 ] && [ -n "$digest" ]; then
        printf '%s\n' "$digest"
        return 0
    fi
    return 1
}

verify_code_pins() {
    if [ -d "$CODE_ROOT" ]; then
        local code_bad=0
        local expect_sha rel_path got_sha
        while read -r expect_sha rel_path; do
            [ -z "$expect_sha" ] && continue
            if [ -f "$CODE_ROOT/$rel_path" ]; then
                got_sha="$(sha256sum "$CODE_ROOT/$rel_path" 2>/dev/null | awk '{print $1}')"
                if [ "$got_sha" = "$expect_sha" ]; then
                    :
                else
                    echo "  FAIL sha256 mismatch: $rel_path"
                    code_bad=$((code_bad + 1))
                fi
            else
                echo "  FAIL missing pinned file: $rel_path"
                code_bad=$((code_bad + 1))
            fi
        done <<SHA_LIST
$PINNED_SHA256
SHA_LIST
        if [ "$code_bad" -eq 0 ]; then
            echo "  OK code sha256 pins: 21/21 matched (locked 3A 4a06dcd7... + 3B b31cb64b...)"
            return 0
        else
            return "$code_bad"
        fi
    else
        echo "  FAIL CODE_ROOT directory missing (extract stage3b0_r2_code.tgz first)"
        return 1
    fi
}

do_check() {
    local check_mode="${1:-normal}"
    local fail=0
    echo "=== Coating Stage 3B-0 r2 (7-Disk W_ad=0 Baseline v3.2 · 7 arms · mode=${RUN_MODE} · role=${HOST_ROLE}) check ==="

    case "$RUN_MODE" in
        local|slurm)
            echo "  OK run_mode=${RUN_MODE} host_role=${HOST_ROLE}"
            ;;
        *)
            echo "  FAIL unknown RUN_MODE=${RUN_MODE} (expected local or slurm)"
            fail=$((fail + 1))
            ;;
    esac

    case "$HOST_ROLE" in
        cpu_workstation|cpu_cluster)
            ;;
        *)
            echo "  FAIL HOST_ROLE=${HOST_ROLE} must be cpu_workstation or cpu_cluster"
            fail=$((fail + 1))
            ;;
    esac

    # RI-09 & I4-N01: enforce exact raw 3-byte OK-line dry-bench marker before start; allow initial check & dry-bench
    if [ "$check_mode" = "__internal_dry_bench__" ]; then
        :
    elif [ -f "$RUN/.dry_bench_last_status" ]; then
        local db_bytes
        db_bytes="$(wc -c < "$RUN/.dry_bench_last_status" 2>/dev/null | tr -d '[:space:]')"
        if [ "$db_bytes" = "3" ] && awk 'NR == 1 && $0 == "OK" { ok = 1; next } { ok = 0; exit 1 } END { exit (ok ? 0 : 1) }' "$RUN/.dry_bench_last_status" 2>/dev/null; then
            echo "  OK dry-bench marker: last dry-bench passed within 36h budget"
        else
            echo "  FAIL dry-bench marker invalid (expected exact OK line) — rerun dry-bench successfully before start"
            fail=$((fail + 1))
        fi
    elif [ "$check_mode" = "__internal_start__" ]; then
        echo "  FAIL dry-bench marker missing — run dry-bench per V2-B02 before start"
        fail=$((fail + 1))
    else
        echo "  OK dry-bench marker: not yet recorded (run dry-bench before start)"
    fi

    local workers_ok=0
    case "$WORKERS" in
        1|2|3|4|5|6|7|8|9|10|11|12|14|16)
            if is_safe_uint "$LIMIT_S" 10000000 && [ "$LIMIT_S" -gt 0 ] 2>/dev/null; then
                echo "  OK workers=${WORKERS} (limit_s=${LIMIT_S}; 6 thread vars = 1)"
                workers_ok=1
            else
                echo "  FAIL limit_s=${LIMIT_S} must be a safe positive integer"
                fail=$((fail + 1))
            fi
            ;;
        *)
            echo "  FAIL workers=${WORKERS} out of safe integer range"
            fail=$((fail + 1))
            ;;
    esac

    if [ "$RUN_MODE" = "local" ]; then
        if command -v free >/dev/null 2>&1; then
            local mem_line mem_total mem_avail
            mem_line="$(free -g | awk '/^Mem:/ {print $2, $7}')"
            mem_total="$(echo "$mem_line" | awk '{print $1}')"
            mem_avail="$(echo "$mem_line" | awk '{print $2}')"
            if is_safe_uint "$mem_avail" 1000000 && is_safe_uint "$MIN_FREE_GB" 1000000 && [ "$mem_avail" -ge "$MIN_FREE_GB" ]; then
                echo "  OK memory: total=${mem_total}G avail=${mem_avail}G (need >= ${MIN_FREE_GB}G)"
            else
                echo "  FAIL memory: total=${mem_total:-?}G avail=${mem_avail:-?}G < ${MIN_FREE_GB}G"
                fail=$((fail + 1))
            fi
        else
            echo "  FAIL free command missing"
            fail=$((fail + 1))
        fi
        local ps_out ps_rc dup_cnt
        ps_out="$(ps -eo args 2>/dev/null)"
        ps_rc=$?
        if [ "$ps_rc" -ne 0 ]; then
            echo "  FAIL ps command failed (rc=${ps_rc})"
            fail=$((fail + 1))
        else
            dup_cnt="$(printf '%s\n' "$ps_out" | grep -F 'coating_mpm_stage3b_r2.py' | grep -v grep | wc -l | tr -d ' ')"
            if [ "${dup_cnt:-0}" -eq 0 ]; then
                echo "  OK running processes: no duplicate coating_mpm_stage3b_r2.py"
            else
                echo "  FAIL running processes: found ${dup_cnt} active Stage 3B r2 runner(s)"
                fail=$((fail + 1))
            fi
        fi
    elif [ "$RUN_MODE" = "slurm" ]; then
        if command -v sinfo >/dev/null 2>&1 && command -v squeue >/dev/null 2>&1 && command -v sbatch >/dev/null 2>&1; then
            local sinfo_out sinfo_rc sinfo_line
            sinfo_out="$(sinfo -h -p "$SLURM_PARTITION" -o '%P|%a|%l|%D|%t|%C' 2>/dev/null)"
            sinfo_rc=$?
            sinfo_line="$(printf '%s\n' "$sinfo_out" | head -n 1)"
            if [ "$sinfo_rc" -eq 0 ] && [ -n "$sinfo_line" ]; then
                echo "  OK sinfo (${SLURM_PARTITION}): ${sinfo_line}"
            else
                echo "  FAIL sinfo failed (rc=${sinfo_rc}) or returned empty for partition ${SLURM_PARTITION}"
                fail=$((fail + 1))
            fi

            local sq_name_out sq_name_rc same_cnt
            sq_name_out="$(squeue -h -u "$USER" -n "$JOB_NAME" 2>/dev/null)"
            sq_name_rc=$?
            if [ "$sq_name_rc" -ne 0 ]; then
                echo "  FAIL squeue duplicate-job query failed (rc=${sq_name_rc})"
                fail=$((fail + 1))
            else
                same_cnt="$(printf '%s\n' "$sq_name_out" | awk 'NF {c++} END {print c+0}')"
                if [ "${same_cnt:-0}" -eq 0 ]; then
                    echo "  OK queue: no duplicate job named ${JOB_NAME}"
                else
                    echo "  FAIL queue: found ${same_cnt} existing job(s) named ${JOB_NAME}"
                    fail=$((fail + 1))
                fi
            fi

            local sq_qos_out sq_qos_rc used_cpus
            sq_qos_out="$(squeue -h -u "$USER" -o '%q %C' 2>/dev/null)"
            sq_qos_rc=$?
            if [ "$sq_qos_rc" -ne 0 ]; then
                echo "  FAIL squeue qos quota query failed (rc=${sq_qos_rc})"
                fail=$((fail + 1))
            else
                used_cpus="$(printf '%s\n' "$sq_qos_out" | awk -v q="$SLURM_QOS" '
                    NF == 0 { next }
                    NF == 2 && $2 ~ /^(0|[1-9][0-9]*)$/ && length($2) <= 7 { if ($1 == q) s += $2; next }
                    { bad = 1; exit }
                    END { if (bad || s > 1000000) print "INVALID"; else print s + 0 }
                ')"
                if is_safe_uint "$used_cpus" 1000000 && is_safe_uint "$SLURM_CPUS" 1000000 && is_safe_uint "$SLURM_CPU_CAP" 1000000 && [ "$SLURM_CPUS" -gt 0 ] && [ "$SLURM_CPU_CAP" -gt 0 ]; then
                    if [ "$workers_ok" -eq 1 ] && [ "$SLURM_CPUS" -lt "$WORKERS" ]; then
                        echo "  FAIL SLURM_CPUS=${SLURM_CPUS} < WORKERS=${WORKERS} (under-allocated Slurm CPUs)"
                        fail=$((fail + 1))
                    elif [ $((10#$used_cpus + 10#$SLURM_CPUS)) -le "$SLURM_CPU_CAP" ]; then
                        echo "  OK qos ${SLURM_QOS}: used=${used_cpus} + req=${SLURM_CPUS} <= cap=${SLURM_CPU_CAP}"
                    else
                        echo "  FAIL qos ${SLURM_QOS}: used=${used_cpus} + req=${SLURM_CPUS} > cap=${SLURM_CPU_CAP}"
                        fail=$((fail + 1))
                    fi
                else
                    echo "  FAIL invalid numeric cpu quota values: used=${used_cpus} req=${SLURM_CPUS} cap=${SLURM_CPU_CAP}"
                    fail=$((fail + 1))
                fi
            fi
        else
            echo "  FAIL slurm commands (sinfo/squeue/sbatch) not available"
            fail=$((fail + 1))
        fi
    fi

    if [ -z "$PY_VENV" ]; then
        echo "  FAIL PY_VENV unset — pass explicit venv python path"
        fail=$((fail + 1))
    elif [ -x "$PY_VENV" ]; then
        local py_info
        py_info="$("$PY_VENV" -c 'import platform, numpy; print(platform.python_version(), numpy.__version__)' 2>/dev/null || true)"
        if [ -n "$py_info" ]; then
            echo "  OK PY_VENV runtime: python/numpy = ${py_info}"
        else
            echo "  FAIL PY_VENV cannot import numpy"
            fail=$((fail + 1))
        fi
    else
        echo "  FAIL PY_VENV is not executable"
        fail=$((fail + 1))
    fi

    verify_code_pins
    local pin_bad=$?
    if [ "$pin_bad" -ne 0 ]; then
        fail=$((fail + pin_bad))
    fi

    case "$OUT_DIR" in
        "$CODE_ROOT"|"$CODE_ROOT"/*)
            echo "  FAIL OUT_DIR must be outside CODE_ROOT"
            fail=$((fail + 1))
            ;;
        *)
            echo "  OK OUT_DIR is outside CODE_ROOT"
            ;;
    esac

    if [ "$fail" -eq 0 ]; then
        local chk_out chk_rc chk_ok
        chk_out="$("$PY_VENV" "$CODE_ROOT/scripts/coating_mpm_stage3b_r2.py" --check-3b0-r2 2>&1)"
        chk_rc=$?
        if [ "$chk_rc" -eq 0 ]; then
            chk_ok="$("$PY_VENV" -c 'import json, sys; d=json.loads(sys.stdin.read()); ok=(d.get("status")=="CHECK_3B0_R2_OK" and d.get("registration")=="coating_stage3b0_r2_7disk_baseline_20261213_v3_2" and d.get("posthoc_amendment") is True and d.get("amendment_id")=="G3B0-R2-C1" and d.get("n_arms")==7 and d.get("contact_mode")=="legacy_node" and d.get("zero_t0_halo_and_phi_b_all") is True and d.get("locked_stage3a_sha256_ok") is True and d.get("locked_stage3b_sha256_ok") is True); print("OK" if ok else "BAD")' <<< "$chk_out" 2>/dev/null || echo "BAD")"
            if [ "$chk_ok" = "OK" ]; then
                echo "  OK --check-3b0-r2: status=CHECK_3B0_R2_OK n_arms=7 v3_2 legacy_node zero_t0_halo_and_phi_b_all=True"
            else
                echo "  FAIL --check-3b0-r2 output contract mismatch"
                fail=$((fail + 1))
            fi
        else
            echo "  FAIL --check-3b0-r2 exited non-zero (rc=${chk_rc})"
            fail=$((fail + 1))
        fi
    fi

    if [ "$fail" -eq 0 ]; then
        echo "CHECK_OK arms=7 mode=${RUN_MODE} role=${HOST_ROLE} workers=${WORKERS} limit_s=${LIMIT_S}"
        echo "next (run dry-bench first per V2-B02, then start only after first-author GO and DFT notice):"
        echo "  PY_VENV=<venv_python> bash $RUN/s3b0_r2_run.sh dry-bench"
        echo "  PY_VENV=<venv_python> bash $RUN/s3b0_r2_run.sh start --confirm-first-author-go --confirm-dft-notified"
        return 0
    else
        echo "CHECK_STOP failures=${fail} — did NOT launch"
        return 2
    fi
}

do_dry_bench() {
    mkdir -p "$RUN"
    if do_check "__internal_dry_bench__"; then
        :
    else
        echo "FAIL" > "$RUN/.dry_bench_last_status"
        return 2
    fi
    echo "=== Running V2-B02 2-stage non-contact + contact-active dry timing benchmark (r2 52,660 / 105,319 steps) ==="
    local db_out db_rc db_ok
    db_out="$("$PY_VENV" "$CODE_ROOT/scripts/coating_mpm_stage3b_r2.py" --dry-bench)"
    db_rc=$?
    printf '%s\n' "$db_out"
    db_ok="$("$PY_VENV" -c 'import json, sys; d=json.loads(sys.stdin.read()); print("OK" if d.get("status")=="DRY_BENCH_OK" and d.get("fits_36h_budget") is True else "FAIL")' <<< "$db_out" 2>/dev/null || echo "FAIL")"
    if [ "$db_rc" -eq 0 ] && [ "$db_ok" = "OK" ]; then
        echo "OK" > "$RUN/.dry_bench_last_status"
        return 0
    else
        echo "FAIL" > "$RUN/.dry_bench_last_status"
        return 2
    fi
}

do_start() {
    local go_flag=0
    local dft_flag=0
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
    do_check "__internal_start__" || return 2
    mkdir -p "$OUT_DIR"

    if [ "$RUN_MODE" = "slurm" ]; then
        local sb="$RUN/s3b0_r2_slurm.sbatch"
        printf '#\041/bin/bash\n' > "$sb"
        cat >> "$sb" <<SBATCH_EOF
#SBATCH --job-name=${JOB_NAME}
#SBATCH --partition=${SLURM_PARTITION}
#SBATCH --qos=${SLURM_QOS}
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=${SLURM_CPUS}
#SBATCH --mem=${SLURM_MEM}
#SBATCH --time=${SLURM_TIME}
#SBATCH --output=${OUT_DIR}/slurm_%j.out
#SBATCH --error=${OUT_DIR}/slurm_%j.err

set -u
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export BLIS_NUM_THREADS=1

"${PY_VENV}" "${CODE_ROOT}/scripts/coating_mpm_stage3b_r2.py" --run-3b0-r2 --out "${OUT_DIR}" --workers "${WORKERS}" --limit-s "${LIMIT_S}" --allow-no-git
SBATCH_EOF
        local jid sb_rc
        jid="$(sbatch --parsable "$sb")"
        sb_rc=$?
        if [ "$sb_rc" -eq 0 ] && [ -n "$jid" ]; then
            echo "$jid" > "$RUN/jobid.txt"
            echo "SUBMITTED job_id=${jid} arms=7 workers=${WORKERS} time=${SLURM_TIME} qos=${SLURM_QOS}"
            echo "watch: watch -n 30 'squeue -u \"\$USER\"; RUN_MODE=slurm HOST_ROLE=cpu_cluster bash $RUN/s3b0_r2_run.sh status'"
            return 0
        else
            echo "STOP sbatch submission failed (rc=${sb_rc})"
            return 2
        fi
    fi

    local bg_pid bg_rc
    bg_pid="$("$PY_VENV" -c 'import subprocess, sys
log_f = open(sys.argv[1], "wb")
p = subprocess.Popen(sys.argv[2:], stdin=subprocess.DEVNULL, stdout=log_f, stderr=subprocess.STDOUT, start_new_session=True)
print(p.pid)
' "$OUT_DIR/run.log" "$PY_VENV" "$CODE_ROOT/scripts/coating_mpm_stage3b_r2.py" --run-3b0-r2 --out "$OUT_DIR" --workers "$WORKERS" --limit-s "$LIMIT_S" --allow-no-git)"
    bg_rc=$?
    if [ "$bg_rc" -eq 0 ] && [ -n "$bg_pid" ]; then
        echo "$bg_pid" > "$RUN/pid.txt"
        echo "LAUNCHED pid=${bg_pid} arms=7 workers=${WORKERS} limit_s=${LIMIT_S}"
        echo "watch: watch -n 30 'bash $RUN/s3b0_r2_run.sh status'"
        return 0
    else
        echo "STOP failed to spawn background runner (rc=${bg_rc})"
        return 2
    fi
}

do_status() {
    local state="NOT_STARTED"
    local id_tag="none"
    if [ "$RUN_MODE" = "slurm" ] && [ -f "$RUN/jobid.txt" ]; then
        local jid
        jid="$(cat "$RUN/jobid.txt" 2>/dev/null | tr -d '[:space:]')"
        id_tag="job=${jid}"
        if [ -n "$jid" ] && command -v squeue >/dev/null 2>&1; then
            local qst_out qst_rc qst
            qst_out="$(squeue -h -j "$jid" -o '%T' 2>/dev/null)"
            qst_rc=$?
            qst="$(printf '%s\n' "$qst_out" | head -n 1)"
            if [ "$qst_rc" -ne 0 ]; then
                state="SQUEUE_ERROR_RC_${qst_rc}"
            elif [ -n "$qst" ]; then
                state="$qst"
            else
                state="FINISHED_OR_LEFT_QUEUE"
            fi
        fi
    elif [ -f "$RUN/pid.txt" ]; then
        local pid
        pid="$(cat "$RUN/pid.txt" 2>/dev/null | tr -d '[:space:]')"
        id_tag="pid=${pid:-none}"
        if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
            state="RUNNING"
        else
            state="EXITED"
        fi
    fi
    local done_cnt=0
    local arm
    for arm in $EXPECTED_ARMS; do
        if [ -f "$OUT_DIR/$arm/arm_receipt.json" ]; then
            done_cnt=$((done_cnt + 1))
        fi
    done
    local summ="no"
    if [ -f "$OUT_DIR/stage3b0_r2_summary.json" ]; then
        summ="yes"
    fi
    local mem_avail="?"
    if command -v free >/dev/null 2>&1; then
        mem_avail="$(free -g | awk '/^Mem:/ {print $7}')"
    fi
    echo "STATUS mode=${RUN_MODE} role=${HOST_ROLE} state=${state} ${id_tag} arms_done=${done_cnt}/7 summary=${summ} mem_avail_gb=${mem_avail}"
    return 0
}

do_bundle() {
    case "$RUN_MODE" in
        local|slurm) ;;
        *)
            echo "STOP invalid RUN_MODE=${RUN_MODE} (expected local or slurm)"
            return 2
            ;;
    esac
    case "$HOST_ROLE" in
        cpu_workstation|cpu_cluster) ;;
        *)
            echo "STOP invalid HOST_ROLE=${HOST_ROLE} (must be cpu_workstation or cpu_cluster)"
            return 2
            ;;
    esac

    if [ -n "$PY_VENV" ] && [ -x "$PY_VENV" ]; then
        :
    else
        echo "STOP PY_VENV unset or not executable — required for mandatory receipt validation"
        return 2
    fi

    # RI-10: always re-verify all 21 validator & upstream code sha256 pins before importing validator
    verify_code_pins
    if [ $? -ne 0 ]; then
        echo "STOP validator code sha256 pin verification failed"
        return 2
    fi

    if [ -f "$OUT_DIR/stage3b0_r2_summary.json" ]; then
        :
    else
        echo "STOP stage3b0_r2_summary.json missing — run not finished"
        return 2
    fi

    local summ_ok
    summ_ok="$("$PY_VENV" -c '
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import coating_mpm_stage3b_r2 as r2
d = r2._load_json_strict(Path(sys.argv[2]))
print("OK" if isinstance(d, dict) else "BAD")
' "$CODE_ROOT/scripts" "$OUT_DIR/stage3b0_r2_summary.json" 2>/dev/null || echo "BAD")"
    if [ "$summ_ok" = "OK" ]; then
        :
    else
        echo "STOP stage3b0_r2_summary.json is not a valid strict JSON object"
        return 2
    fi

    local stage="$RUN/.bundle_stage"
    local expected_sums="$RUN/.bundle_expected.sha256"
    rm -rf "$stage"
    rm -f "$expected_sums"
    mkdir -p "$stage"
    cp "$OUT_DIR/stage3b0_r2_summary.json" "$stage/stage3b0_r2_summary.json"

    local arm staged_arms=0 id_ok
    for arm in $EXPECTED_ARMS; do
        if [ -f "$OUT_DIR/$arm/arm_receipt.json" ]; then
            id_ok="$("$PY_VENV" -c '
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import coating_mpm_stage3b_r2 as r2
d = r2._load_json_strict(Path(sys.argv[2]))
print("OK" if isinstance(d, dict) and d.get("arm_id") == sys.argv[3] else "BAD")
' "$CODE_ROOT/scripts" "$OUT_DIR/$arm/arm_receipt.json" "$arm" 2>/dev/null || echo "BAD")"
            if [ "$id_ok" = "OK" ]; then
                :
            else
                echo "STOP arm_receipt.json arm_id mismatch or invalid strict JSON for ${arm}"
                rm -rf "$stage"
                return 2
            fi
            mkdir -p "$stage/$arm"
            cp "$OUT_DIR/$arm/arm_receipt.json" "$stage/$arm/arm_receipt.json"
            staged_arms=$((staged_arms + 1))
        else
            echo "STOP missing expected arm_receipt.json for ${arm}"
            rm -rf "$stage"
            return 2
        fi
    done

    if [ "$staged_arms" -ne 7 ]; then
        echo "STOP expected 7 staged arm receipts, got ${staged_arms}"
        rm -rf "$stage"
        return 2
    fi

    local content_chk recomp_verdict
    content_chk="$("$PY_VENV" -c '
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import coating_mpm_stage3b_r2 as r2
root = Path(sys.argv[2])
recs = r2._load_arm_receipts_r2(root, "S3B0R2_")
ev = r2.evaluate_stage3b0_r2_suite(recs)
summ = r2._load_json_strict(root / "stage3b0_r2_summary.json")
chk = r2.verify_stage3b0_r2_summary_consistency(summ, ev)
print(("OK:" + str(chk["verdict"])) if chk.get("pass") is True else ("BAD:" + ",".join(chk.get("errors", []))))
' "$CODE_ROOT/scripts" "$stage" 2>/dev/null || echo "BAD:validator_error")"
    case "$content_chk" in
        OK:3B0_R2_PASS|OK:3B0_R2_HOLD)
            recomp_verdict="${content_chk#OK:}"
            ;;
        *)
            echo "STOP bundle content validation failed (${content_chk}); use bundle-partial for incomplete recovery"
            rm -rf "$stage"
            return 2
            ;;
    esac

    local py_ver="unknown" np_ver="unknown" os_cpu="0" nproc_cnt="0" mem_tot="0" mem_av="0"
    py_ver="$("$PY_VENV" -c 'import platform; print(platform.python_version())' 2>/dev/null || echo unknown)"
    np_ver="$("$PY_VENV" -c 'import numpy; print(numpy.__version__)' 2>/dev/null || echo unknown)"
    os_cpu="$("$PY_VENV" -c 'import os; print(os.cpu_count() or 0)' 2>/dev/null || echo 0)"
    nproc_cnt="$(nproc --all 2>/dev/null || nproc 2>/dev/null || echo 0)"
    if command -v free >/dev/null 2>&1; then
        mem_tot="$(free -g | awk '/^Mem:/ {print $2}')"
        mem_av="$(free -g | awk '/^Mem:/ {print $7}')"
    fi
    cat > "$stage/env_host.json" <<ENV_JSON
{
  "bundle_class": "verified_complete",
  "recomputed_verdict": "${recomp_verdict}",
  "host_role": "${HOST_ROLE}",
  "run_mode": "${RUN_MODE}",
  "python_version": "${py_ver}",
  "numpy_version": "${np_ver}",
  "nproc_count": ${nproc_cnt:-0},
  "os_cpu_count": ${os_cpu:-0},
  "mem_total_gb": ${mem_tot:-0},
  "mem_avail_gb_at_bundle": ${mem_av:-0},
  "workers": ${WORKERS},
  "limit_s": ${LIMIT_S}
}
ENV_JSON
    (cd "$stage" && find . -type f -not -name 'SHA256SUMS.txt' | sed 's|^\./||' | sort | xargs sha256sum > SHA256SUMS.txt)
    local exp_rows
    exp_rows="$(wc -l < "$stage/SHA256SUMS.txt" | tr -d ' ')"
    if [ "$exp_rows" -eq 9 ] && (cd "$stage" && sha256sum -c --quiet SHA256SUMS.txt); then
        # RI-05: pin the pre-archive 9-line manifest outside $stage so archive mutations cannot pass undetected
        cp "$stage/SHA256SUMS.txt" "$expected_sums"
    else
        echo "STOP staged SHA256SUMS.txt self-verification failed (rows=${exp_rows})"
        rm -rf "$stage"
        rm -f "$expected_sums"
        return 2
    fi

    local tgz="$RUN/stage3b0_r2_receipt.tgz"
    local tmp_tgz="$RUN/.stage3b0_r2_receipt.tmp.tgz"
    rm -f "$tmp_tgz"
    tar --owner=0 --group=0 --numeric-owner -czf "$tmp_tgz" -C "$stage" .
    local tar_rc=$?
    rm -rf "$stage"
    if [ "$tar_rc" -ne 0 ]; then
        echo "STOP tar failed (rc=${tar_rc})"
        rm -f "$tmp_tgz" "$expected_sums"
        return 2
    fi

    # RI-05: pre-unpack archive member integrity check (exact 10 unique regular files, neutral 0:0 owner, no duplicate/symlink/unsafe paths)
    local tar_chk
    tar_chk="$("$PY_VENV" -c '
import posixpath, sys, tarfile
tgz = sys.argv[1]
arms = sys.argv[2].split()
want = {"stage3b0_r2_summary.json", "env_host.json", "SHA256SUMS.txt"}
for a in arms:
    want.add(a + "/arm_receipt.json")
regs = []
with tarfile.open(tgz, "r:gz") as tf:
    for m in tf.getmembers():
        if not (m.uid == 0 and m.gid == 0 and not m.uname and not m.gname):
            print("BAD:owner")
            raise SystemExit(0)
        raw = m.name
        if raw.startswith("/"):
            print("BAD:abs_path")
            raise SystemExit(0)
        norm = posixpath.normpath(raw)
        if norm == "..":
            print("BAD:parent_ref")
            raise SystemExit(0)
        if norm.startswith("../") or "/../" in norm:
            print("BAD:parent_ref")
            raise SystemExit(0)
        if m.isfile():
            regs.append(norm)
        elif m.isdir():
            continue
        else:
            print("BAD:non_regular_member")
            raise SystemExit(0)
if len(regs) == len(set(regs)) and set(regs) == want:
    print("OK")
elif len(regs) == len(set(regs)):
    print("BAD:member_set_mismatch")
else:
    print("BAD:duplicate_member")
' "$tmp_tgz" "$EXPECTED_ARMS" 2>/dev/null || echo "BAD:tar_inspect_err")"
    if [ "$tar_chk" = "OK" ]; then
        :
    else
        echo "STOP archive member integrity verification failed (${tar_chk})"
        rm -f "$tmp_tgz" "$expected_sums"
        return 2
    fi

    local vdir="$RUN/.bundle_verify"
    rm -rf "$vdir"
    mkdir -p "$vdir"
    if tar -xzf "$tmp_tgz" -C "$vdir"; then
        :
    else
        echo "STOP post-archive unpack failed"
        rm -rf "$vdir"
        rm -f "$tmp_tgz" "$expected_sums"
        return 2
    fi
    local vcnt vid_ok post_chk manifest_ok
    vcnt="$(find "$vdir" -type f | wc -l | tr -d ' ')"
    manifest_ok="BAD"
    if [ -f "$vdir/SHA256SUMS.txt" ] && cmp -s "$vdir/SHA256SUMS.txt" "$expected_sums"; then
        manifest_ok="OK"
    fi
    vid_ok="OK"
    for arm in $EXPECTED_ARMS; do
        if [ -f "$vdir/$arm/arm_receipt.json" ]; then
            id_ok="$("$PY_VENV" -c '
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import coating_mpm_stage3b_r2 as r2
d = r2._load_json_strict(Path(sys.argv[2]))
print("OK" if isinstance(d, dict) and d.get("arm_id") == sys.argv[3] else "BAD")
' "$CODE_ROOT/scripts" "$vdir/$arm/arm_receipt.json" "$arm" 2>/dev/null || echo "BAD")"
            if [ "$id_ok" = "OK" ]; then
                :
            else
                vid_ok="BAD"
            fi
        else
            vid_ok="BAD"
        fi
    done
    post_chk="$("$PY_VENV" -c '
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import coating_mpm_stage3b_r2 as r2
root = Path(sys.argv[2])
want_v = sys.argv[3]
recs = r2._load_arm_receipts_r2(root, "S3B0R2_")
ev = r2.evaluate_stage3b0_r2_suite(recs)
summ = r2._load_json_strict(root / "stage3b0_r2_summary.json")
env = r2._load_json_strict(root / "env_host.json")
chk = r2.verify_stage3b0_r2_summary_consistency(summ, ev)
ok = (
    chk.get("pass") is True
    and chk.get("verdict") == want_v
    and isinstance(env, dict)
    and env.get("bundle_class") == "verified_complete"
    and env.get("recomputed_verdict") == want_v
)
print("OK" if ok else "BAD")
' "$CODE_ROOT/scripts" "$vdir" "$recomp_verdict" 2>/dev/null || echo "BAD")"
    if [ "$vcnt" -eq 10 ] && [ "$manifest_ok" = "OK" ] && [ "$vid_ok" = "OK" ] && [ "$post_chk" = "OK" ] && (cd "$vdir" && sha256sum -c --quiet SHA256SUMS.txt); then
        :
    else
        echo "STOP post-archive verification failed (files=${vcnt} manifest=${manifest_ok} id_check=${vid_ok} content=${post_chk})"
        rm -rf "$vdir"
        rm -f "$tmp_tgz" "$expected_sums"
        return 2
    fi

    # RI-06: verify strict 64-hex digest before promotion, back up prior archive, promote, and verify final digest (rollback on failure)
    local tmp_sha tmp_sha_rc
    tmp_sha="$(strict_sha256_file "$tmp_tgz")"
    tmp_sha_rc=$?
    if [ "$tmp_sha_rc" -ne 0 ] || [ -z "$tmp_sha" ]; then
        echo "STOP failed to compute pre-promotion sha256 for stage3b0_r2_receipt.tgz"
        rm -rf "$vdir"
        rm -f "$tmp_tgz" "$expected_sums"
        return 2
    fi

    local prev_tgz="$RUN/.stage3b0_r2_receipt.prev.tgz"
    local had_prev=0
    rm -f "$prev_tgz"
    if [ -f "$tgz" ]; then
        if cp -p "$tgz" "$prev_tgz"; then
            had_prev=1
        else
            echo "STOP failed to back up prior stage3b0_r2_receipt.tgz before promotion"
            rm -rf "$vdir"
            rm -f "$tmp_tgz" "$expected_sums" "$prev_tgz"
            return 2
        fi
    fi

    if mv -f "$tmp_tgz" "$tgz"; then
        :
    else
        echo "STOP failed to promote verified archive to stage3b0_r2_receipt.tgz"
        rm -rf "$vdir"
        rm -f "$tmp_tgz" "$expected_sums" "$prev_tgz"
        return 2
    fi
    rm -rf "$vdir"
    rm -f "$expected_sums"

    local tgz_sha sha_rc
    tgz_sha="$(strict_sha256_file "$tgz")"
    sha_rc=$?
    if [ "$sha_rc" -eq 0 ] && [ -f "$tgz" ] && [ "$tgz_sha" = "$tmp_sha" ]; then
        rm -f "$prev_tgz"
        echo "BUNDLED file=stage3b0_r2_receipt.tgz class=verified_complete verdict=${recomp_verdict} arms=7 sha256=${tgz_sha}"
        return 0
    else
        if [ "$had_prev" -eq 1 ] && [ -f "$prev_tgz" ]; then
            mv -f "$prev_tgz" "$tgz" >/dev/null 2>&1 || true
        else
            rm -f "$tgz"
        fi
        echo "STOP failed to verify final archive sha256 for stage3b0_r2_receipt.tgz (rc=${sha_rc})"
        return 2
    fi
}

do_bundle_partial() {
    case "$RUN_MODE" in
        local|slurm) ;;
        *)
            echo "STOP invalid RUN_MODE=${RUN_MODE} (expected local or slurm)"
            return 2
            ;;
    esac
    case "$HOST_ROLE" in
        cpu_workstation|cpu_cluster) ;;
        *)
            echo "STOP invalid HOST_ROLE=${HOST_ROLE} (must be cpu_workstation or cpu_cluster)"
            return 2
            ;;
    esac
    if [ -n "$PY_VENV" ] && [ -x "$PY_VENV" ]; then
        :
    else
        echo "STOP PY_VENV is required for bundle-partial"
        return 2
    fi
    verify_code_pins
    if [ $? -ne 0 ]; then
        echo "STOP validator code sha256 pin verification failed for bundle-partial"
        return 2
    fi

    local stage="$RUN/.bundle_partial_stage"
    rm -rf "$stage"
    mkdir -p "$stage"
    if [ -f "$OUT_DIR/stage3b0_r2_summary.json" ]; then
        cp "$OUT_DIR/stage3b0_r2_summary.json" "$stage/stage3b0_r2_summary.json"
    fi
    local arm found_arms=0
    for arm in $EXPECTED_ARMS; do
        if [ -f "$OUT_DIR/$arm/arm_receipt.json" ]; then
            mkdir -p "$stage/$arm"
            cp "$OUT_DIR/$arm/arm_receipt.json" "$stage/$arm/arm_receipt.json"
            found_arms=$((found_arms + 1))
        fi
    done

    local recomp_v
    recomp_v="$("$PY_VENV" -c '
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import coating_mpm_stage3b_r2 as r2
recs = r2._load_arm_receipts_r2(Path(sys.argv[2]), "S3B0R2_")
print(r2.evaluate_stage3b0_r2_suite(recs).get("verdict", "3B0_R2_HOLD"))
' "$CODE_ROOT/scripts" "$stage" 2>/dev/null || echo "3B0_R2_HOLD")"

    local py_ver="unknown" np_ver="unknown" os_cpu="0" nproc_cnt="0" mem_tot="0" mem_av="0"
    py_ver="$("$PY_VENV" -c 'import platform; print(platform.python_version())' 2>/dev/null || echo unknown)"
    np_ver="$("$PY_VENV" -c 'import numpy; print(numpy.__version__)' 2>/dev/null || echo unknown)"
    os_cpu="$("$PY_VENV" -c 'import os; print(os.cpu_count() or 0)' 2>/dev/null || echo 0)"
    nproc_cnt="$(nproc --all 2>/dev/null || nproc 2>/dev/null || echo 0)"
    if command -v free >/dev/null 2>&1; then
        mem_tot="$(free -g | awk '/^Mem:/ {print $2}')"
        mem_av="$(free -g | awk '/^Mem:/ {print $7}')"
    fi
    cat > "$stage/env_host.json" <<ENV_PART_JSON
{
  "bundle_class": "partial_or_unverified",
  "recomputed_verdict": "${recomp_v}",
  "arms_found": ${found_arms},
  "host_role": "${HOST_ROLE}",
  "run_mode": "${RUN_MODE}",
  "python_version": "${py_ver}",
  "numpy_version": "${np_ver}",
  "nproc_count": ${nproc_cnt:-0},
  "os_cpu_count": ${os_cpu:-0},
  "mem_total_gb": ${mem_tot:-0},
  "mem_avail_gb_at_bundle": ${mem_av:-0},
  "workers": ${WORKERS},
  "limit_s": ${LIMIT_S}
}
ENV_PART_JSON
    local expected_part_sums="$RUN/.bundle_partial_expected.sha256"
    rm -f "$expected_part_sums"
    (cd "$stage" && find . -type f -not -name 'SHA256SUMS.txt' | sed 's|^\./||' | sort | xargs sha256sum > SHA256SUMS.txt)
    if (cd "$stage" && sha256sum -c --quiet SHA256SUMS.txt); then
        cp "$stage/SHA256SUMS.txt" "$expected_part_sums"
    else
        echo "STOP partial staged SHA256SUMS.txt self-verification failed"
        rm -rf "$stage"
        rm -f "$expected_part_sums"
        return 2
    fi

    local ptgz="$RUN/stage3b0_r2_partial_receipt.tgz"
    local tmp_ptgz="$RUN/.stage3b0_r2_partial_receipt.tmp.tgz"
    rm -f "$tmp_ptgz"
    tar --owner=0 --group=0 --numeric-owner -czf "$tmp_ptgz" -C "$stage" .
    local tar_rc=$?
    rm -rf "$stage"
    if [ "$tar_rc" -ne 0 ]; then
        echo "STOP partial tar failed (rc=${tar_rc})"
        rm -f "$tmp_ptgz" "$expected_part_sums"
        return 2
    fi

    # RI-05: partial archive member uniqueness & neutral owner check
    local ptar_chk
    ptar_chk="$("$PY_VENV" -c '
import posixpath, sys, tarfile
tgz, sums = sys.argv[1], sys.argv[2]
want = {"SHA256SUMS.txt"}
with open(sums, "r", encoding="utf-8") as fh:
    for ln in fh:
        ln = ln.strip()
        if ln:
            want.add(ln[66:])
regs = []
with tarfile.open(tgz, "r:gz") as tf:
    for m in tf.getmembers():
        if not (m.uid == 0 and m.gid == 0 and not m.uname and not m.gname):
            print("BAD:owner")
            raise SystemExit(0)
        raw = m.name
        if raw.startswith("/"):
            print("BAD:abs_path")
            raise SystemExit(0)
        norm = posixpath.normpath(raw)
        if norm == ".." or norm.startswith("../") or "/../" in norm:
            print("BAD:parent_ref")
            raise SystemExit(0)
        if m.isfile():
            regs.append(norm)
        elif m.isdir():
            continue
        else:
            print("BAD:non_regular_member")
            raise SystemExit(0)
if len(regs) == len(set(regs)) and set(regs) == want:
    print("OK")
elif len(regs) == len(set(regs)):
    print("BAD:member_set_mismatch")
else:
    print("BAD:duplicate_member")
' "$tmp_ptgz" "$expected_part_sums" 2>/dev/null || echo "BAD:tar_inspect_err")"
    if [ "$ptar_chk" = "OK" ]; then
        :
    else
        echo "STOP partial archive member integrity verification failed (${ptar_chk})"
        rm -f "$tmp_ptgz" "$expected_part_sums"
        return 2
    fi

    # Non-blocking reliability hardening: verify partial archive per-file checksums after tar before promotion
    local pvdir="$RUN/.bundle_partial_verify"
    rm -rf "$pvdir"
    mkdir -p "$pvdir"
    if tar -xzf "$tmp_ptgz" -C "$pvdir"; then
        :
    else
        echo "STOP partial post-archive unpack failed"
        rm -rf "$pvdir"
        rm -f "$tmp_ptgz" "$expected_part_sums"
        return 2
    fi
    if [ -f "$pvdir/SHA256SUMS.txt" ] && cmp -s "$pvdir/SHA256SUMS.txt" "$expected_part_sums" && (cd "$pvdir" && sha256sum -c --quiet SHA256SUMS.txt); then
        rm -rf "$pvdir"
        rm -f "$expected_part_sums"
    else
        echo "STOP partial post-archive verification failed (manifest or payload mismatch)"
        rm -rf "$pvdir"
        rm -f "$tmp_ptgz" "$expected_part_sums"
        return 2
    fi

    # RI-06: pre-promotion & post-promotion strict 64-hex digest with rollback
    local tmp_psha tmp_psha_rc
    tmp_psha="$(strict_sha256_file "$tmp_ptgz")"
    tmp_psha_rc=$?
    if [ "$tmp_psha_rc" -ne 0 ] || [ -z "$tmp_psha" ]; then
        echo "STOP failed to compute pre-promotion sha256 for partial archive"
        rm -f "$tmp_ptgz"
        return 2
    fi
    local prev_ptgz="$RUN/.stage3b0_r2_partial_receipt.prev.tgz"
    local had_pprev=0
    rm -f "$prev_ptgz"
    if [ -f "$ptgz" ]; then
        if cp -p "$ptgz" "$prev_ptgz"; then
            had_pprev=1
        else
            echo "STOP failed to back up prior partial archive"
            rm -f "$tmp_ptgz" "$prev_ptgz"
            return 2
        fi
    fi
    if mv -f "$tmp_ptgz" "$ptgz"; then
        :
    else
        echo "STOP failed to promote partial archive"
        rm -f "$tmp_ptgz" "$prev_ptgz"
        return 2
    fi
    local ptgz_sha psha_rc
    ptgz_sha="$(strict_sha256_file "$ptgz")"
    psha_rc=$?
    if [ "$psha_rc" -eq 0 ] && [ -f "$ptgz" ] && [ "$ptgz_sha" = "$tmp_psha" ]; then
        rm -f "$prev_ptgz"
        echo "BUNDLED_PARTIAL file=stage3b0_r2_partial_receipt.tgz class=partial_or_unverified verdict=${recomp_v} arms=${found_arms}/7 sha256=${ptgz_sha}"
        return 0
    else
        if [ "$had_pprev" -eq 1 ] && [ -f "$prev_ptgz" ]; then
            mv -f "$prev_ptgz" "$ptgz" >/dev/null 2>&1 || true
        else
            rm -f "$ptgz"
        fi
        echo "STOP failed to verify final partial archive sha256 for stage3b0_r2_partial_receipt.tgz (rc=${psha_rc})"
        return 2
    fi
}

cmd="${1:-check}"
case "$cmd" in
    check) do_check ;;
    dry-bench) do_dry_bench ;;
    start) do_start "$@" ;;
    status) do_status ;;
    bundle) do_bundle ;;
    bundle-partial) do_bundle_partial ;;
    *)
        echo "Usage: s3b0_r2_run.sh <check|dry-bench|start|status|bundle|bundle-partial>"
        exit 2
        ;;
esac
