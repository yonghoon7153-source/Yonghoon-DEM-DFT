#!/bin/bash
# Coating 2D MPM Stage 3B-0 (v2.1 ratified) — 7-Disk Cluster W_ad=0 Baseline (7 arms)
# De-identified host-agnostic runner (Codex V2-A02): supports RUN_MODE=local (cpu_workstation) or RUN_MODE=slurm (cpu_cluster).
# Closes COAT3A1-RES-P3-02 (SHA256SUMS.txt excludes self) and P3-03 (os_cpu_count + nproc --all).
# Never embeds host aliases, hostnames, IPs, accounts, or private home paths.
# Usage:
#   PY_VENV=/path/to/venv/bin/python bash ~/coating_stage3b0_run_20261210/s3b0_run.sh check
#   PY_VENV=/path/to/venv/bin/python bash ~/coating_stage3b0_run_20261210/s3b0_run.sh dry-bench
#   PY_VENV=/path/to/venv/bin/python bash ~/coating_stage3b0_run_20261210/s3b0_run.sh start --confirm-first-author-go --confirm-dft-notified
#   bash ~/coating_stage3b0_run_20261210/s3b0_run.sh status
#   PY_VENV=/path/to/venv/bin/python bash ~/coating_stage3b0_run_20261210/s3b0_run.sh bundle

set -u

RUN="${RUN_DIR:-$HOME/coating_stage3b0_run_20261210}"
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
JOB_NAME="${JOB_NAME:-s3b0_7d}"

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export BLIS_NUM_THREADS=1

PINNED_SHA256="
4c6da8a92ecc067e484c6bd8c914aa8ad7b8c7289b3b2493cf7ce1142efdb9e1  docs/reviews/coating_stage3a0_prereg_draft_20261206.md
30aa060d9703ba19634f8b19e0024d7aa56d27c594c469bf03f9e72c72f56968  docs/reviews/coating_stage3a1_prereg_draft_20261209.md
10fb4e48ba3eba74d015b5117e589b00b761d0fc464454f3023b1d4a5ecc0f3a  docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md
4b64bcfe6d0975e3bb18d450cfab77c8c3db750dc06f17965c21c5057f3dd72b  docs/reviews/suyoung_floor_contact_20261123/material_floor.py
d45c53f5d8dd43e629fa97eb322cb97446ba894d96c900c4e8976514217d3179  docs/reviews/suyoung_next_registrations_20261125/driver/driver.py
95036c52c76fd468ec6f72f586f86fa7a4b4b1bdf2f5c49d55faa56d8c3a4297  docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py
8b25718d07a8e3dd676cee286a14fac4312ab74e1514ea29f73ea853f7268e08  docs/reviews/suyoung_u6b_setting2_20261123/setting2_u6b.py
b11b4d57306b8f59a35e4e2dbe990f0389c38f03d2a308d349845af87bd38a09  scripts/coating_mpm_cluster_pilot.py
55a8a084b67f3cc7e2c52cf9ef89d0009f3f678dad46acf037b5adde11b3e591  scripts/coating_mpm_cluster_stage2b.py
d2824f1260900082f7482e7460023ec747e0d155341259f306c9cb60bd8e6742  scripts/coating_mpm_cluster_stage2c.py
793931b45c6ba1d7ec987e4b3ce44228186cd9fed32815ad7b85062ec440a4e8  scripts/coating_mpm_impact_pilot.py
4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2  scripts/coating_mpm_stage3a.py
0aaa57076e54dd5296d0c3dcb64935c00b0c3fc6ae4c5821a5c2be5beebbc2e7  scripts/coating_mpm_stage3b.py
6e8073230f14142f3f802e1fed316bea22610502a98292e2ef794a123ea7e5f4  scripts/dem_suyoung_sf2d_dev.py
acf5c061032672adb8301fc6b45750c188f8fdc2892350cb7956b64c433f2645  scripts/suyoung_multicontact_dev.py
5db0f1bda90c824a23479401b7744cf8d31fc64f373441abca692dce6717bda5  scripts/suyoung_u6_first_dev.py
50f1a3aec71b750105852dfec281fc7ca9b84f5d4a594ee8fcc10073d4dba762  scripts/suyoung_u6b_dev.py
38c8abeb57ced5c594bbb6cba86192436330a298ff6fe01c2b903bcb4faecb22  scripts/test_coating_mpm_stage3a.py
a067259ca225acb5843ed4ec1958032aadfb7f358593914d829ce1436b53e23e  scripts/test_coating_mpm_stage3b.py
e5cc39a405efa4afb53f06a9d5d4680cb7138f34d86d4a253ca2c3ef571a0a6c  scripts/test_coating_stage3a0_amendment_and_contact.py
939bcc3bb66a977d61d580ed65a8b3f3a3d285b3388bc12f73c1cf7d67b3cb72  scripts/test_coating_stage3a1_adhesion.py
"

do_check() {
    local fail=0
    echo "=== Coating Stage 3B-0 (7-Disk W_ad=0 Baseline · 7 arms · mode=${RUN_MODE} · role=${HOST_ROLE}) check ==="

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
            echo "  FAIL HOST_ROLE=${HOST_ROLE} must be cpu_workstation or cpu_cluster (V2-A02)"
            fail=$((fail + 1))
            ;;
    esac

    # 1. Memory check (local mode) or Slurm partition/quota check (slurm mode)
    if [ "$RUN_MODE" = "local" ]; then
        if command -v free >/dev/null 2>&1; then
            local mem_line mem_total mem_avail
            mem_line="$(free -g | awk '/^Mem:/ {print $2, $7}')"
            mem_total="$(echo "$mem_line" | awk '{print $1}')"
            mem_avail="$(echo "$mem_line" | awk '{print $2}')"
            if [ -n "$mem_avail" ] && [ "$mem_avail" -ge "$MIN_FREE_GB" ] 2>/dev/null; then
                echo "  OK memory: total=${mem_total}G avail=${mem_avail}G (need >= ${MIN_FREE_GB}G)"
            else
                echo "  FAIL memory: total=${mem_total:-?}G avail=${mem_avail:-?}G < ${MIN_FREE_GB}G"
                fail=$((fail + 1))
            fi
        else
            echo "  FAIL free command missing"
            fail=$((fail + 1))
        fi
        local dup_cnt
        dup_cnt="$(ps -eo args 2>/dev/null | grep -F 'coating_mpm_stage3b.py' | grep -v grep | wc -l | tr -d ' ')"
        if [ "${dup_cnt:-0}" -eq 0 ]; then
            echo "  OK running processes: no duplicate coating_mpm_stage3b.py"
        else
            echo "  FAIL running processes: found ${dup_cnt} active Stage 3B runner(s)"
            fail=$((fail + 1))
        fi
    elif [ "$RUN_MODE" = "slurm" ]; then
        if command -v sinfo >/dev/null 2>&1 && command -v squeue >/dev/null 2>&1 && command -v sbatch >/dev/null 2>&1; then
            local sinfo_line same_cnt used_cpus
            sinfo_line="$(sinfo -h -p "$SLURM_PARTITION" -o '%P|%a|%l|%D|%t|%C' 2>/dev/null | head -n 1 || true)"
            if [ -n "$sinfo_line" ]; then
                echo "  OK sinfo (${SLURM_PARTITION}): ${sinfo_line}"
            else
                echo "  FAIL sinfo returned empty for partition ${SLURM_PARTITION}"
                fail=$((fail + 1))
            fi
            same_cnt="$(squeue -h -u "$USER" -n "$JOB_NAME" 2>/dev/null | awk 'NF {c++} END {print c+0}')"
            if [ "${same_cnt:-0}" -eq 0 ]; then
                echo "  OK queue: no duplicate job named ${JOB_NAME}"
            else
                echo "  FAIL queue: found ${same_cnt} existing job(s) named ${JOB_NAME}"
                fail=$((fail + 1))
            fi
            used_cpus="$(squeue -h -u "$USER" -o '%q %C' 2>/dev/null | awk -v q="$SLURM_QOS" '$1==q {s+=$2} END {print s+0}')"
            if [ $((used_cpus + SLURM_CPUS)) -le "$SLURM_CPU_CAP" ]; then
                echo "  OK qos ${SLURM_QOS}: used=${used_cpus} + req=${SLURM_CPUS} <= cap=${SLURM_CPU_CAP}"
            else
                echo "  FAIL qos ${SLURM_QOS}: used=${used_cpus} + req=${SLURM_CPUS} > cap=${SLURM_CPU_CAP}"
                fail=$((fail + 1))
            fi
        else
            echo "  FAIL slurm commands (sinfo/squeue/sbatch) not available"
            fail=$((fail + 1))
        fi
    fi

    # 2. Workers range check
    case "$WORKERS" in
        1|2|3|4|5|6|7|8|9|10|11|12|14|16)
            echo "  OK workers=${WORKERS} (limit_s=${LIMIT_S}; 6 thread vars = 1)"
            ;;
        *)
            echo "  FAIL workers=${WORKERS} out of safe integer range"
            fail=$((fail + 1))
            ;;
    esac

    # 3. Explicit PY_VENV check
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

    # 4. Pinned 21-file code hash verification
    if [ -d "$CODE_ROOT" ]; then
        local code_bad=0
        local expect_sha rel_path got_sha
        while read -r expect_sha rel_path; do
            [ -z "$expect_sha" ] && continue
            if [ -f "$CODE_ROOT/$rel_path" ]; then
                got_sha="$(sha256sum "$CODE_ROOT/$rel_path" | awk '{print $1}')"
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
            echo "  OK code sha256 pins: 21/21 matched (locked Stage 3A solver 4a06dcd7...)"
        else
            fail=$((fail + code_bad))
        fi
    else
        echo "  FAIL CODE_ROOT directory missing (extract stage3b0_code.tgz first)"
        fail=$((fail + 1))
    fi

    # 5. OUT_DIR must be outside CODE_ROOT
    case "$OUT_DIR" in
        "$CODE_ROOT"|"$CODE_ROOT"/*)
            echo "  FAIL OUT_DIR must be outside CODE_ROOT"
            fail=$((fail + 1))
            ;;
        *)
            echo "  OK OUT_DIR is outside CODE_ROOT"
            ;;
    esac

    # 6. Runner self-check (--check-3b0)
    if [ "$fail" -eq 0 ]; then
        local chk_out chk_ok
        chk_out="$("$PY_VENV" "$CODE_ROOT/scripts/coating_mpm_stage3b.py" --check-3b0 2>&1)"
        if [ $? -eq 0 ]; then
            chk_ok="$("$PY_VENV" -c 'import json, sys; d=json.loads(sys.stdin.read()); ok=(d.get("status")=="CHECK_3B0_OK" and d.get("n_arms")==7 and d.get("contact_mode")=="legacy_node" and d.get("zero_t0_halo_all") is True and d.get("locked_stage3a_sha256_ok") is True); print("OK" if ok else "BAD")' <<< "$chk_out" 2>/dev/null || echo "BAD")"
            if [ "$chk_ok" = "OK" ]; then
                echo "  OK --check-3b0: status=CHECK_3B0_OK n_arms=7 legacy_node zero_t0_halo_all=True"
            else
                echo "  FAIL --check-3b0 output contract mismatch"
                fail=$((fail + 1))
            fi
        else
            echo "  FAIL --check-3b0 exited non-zero"
            fail=$((fail + 1))
        fi
    fi

    if [ "$fail" -eq 0 ]; then
        echo "CHECK_OK arms=7 mode=${RUN_MODE} role=${HOST_ROLE} workers=${WORKERS} limit_s=${LIMIT_S}"
        echo "next (run dry-bench first per V2-B02, then start only after first-author GO and DFT notice):"
        echo "  PY_VENV=<venv_python> bash $RUN/s3b0_run.sh dry-bench"
        echo "  PY_VENV=<venv_python> bash $RUN/s3b0_run.sh start --confirm-first-author-go --confirm-dft-notified"
        return 0
    else
        echo "CHECK_STOP failures=${fail} — did NOT launch"
        return 2
    fi
}

do_dry_bench() {
    do_check || return 2
    echo "=== Running V2-B02 2-stage non-contact + contact-active dry timing benchmark ==="
    "$PY_VENV" "$CODE_ROOT/scripts/coating_mpm_stage3b.py" --dry-bench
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
    do_check || return 2
    mkdir -p "$OUT_DIR"

    if [ "$RUN_MODE" = "slurm" ]; then
        local sb="$RUN/s3b0_slurm.sbatch"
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

"${PY_VENV}" "${CODE_ROOT}/scripts/coating_mpm_stage3b.py" --run-3b0 --out "${OUT_DIR}" --workers "${WORKERS}" --limit-s "${LIMIT_S}" --allow-no-git
SBATCH_EOF
        local jid
        jid="$(sbatch --parsable "$sb")"
        if [ $? -eq 0 ] && [ -n "$jid" ]; then
            echo "$jid" > "$RUN/jobid.txt"
            echo "SUBMITTED job_id=${jid} arms=7 workers=${WORKERS} time=${SLURM_TIME} qos=${SLURM_QOS}"
            echo "watch: watch -n 30 'squeue -u \"\$USER\"; RUN_MODE=slurm bash $RUN/s3b0_run.sh status'"
            return 0
        else
            echo "STOP sbatch submission failed"
            return 2
        fi
    fi

    local bg_pid
    bg_pid="$("$PY_VENV" -c 'import subprocess, sys
log_f = open(sys.argv[1], "wb")
p = subprocess.Popen(sys.argv[2:], stdin=subprocess.DEVNULL, stdout=log_f, stderr=subprocess.STDOUT, start_new_session=True)
print(p.pid)
' "$OUT_DIR/run.log" "$PY_VENV" "$CODE_ROOT/scripts/coating_mpm_stage3b.py" --run-3b0 --out "$OUT_DIR" --workers "$WORKERS" --limit-s "$LIMIT_S" --allow-no-git)"
    if [ $? -eq 0 ] && [ -n "$bg_pid" ]; then
        echo "$bg_pid" > "$RUN/pid.txt"
        echo "LAUNCHED pid=${bg_pid} arms=7 workers=${WORKERS} limit_s=${LIMIT_S}"
        echo "watch: watch -n 30 'bash $RUN/s3b0_run.sh status'"
        return 0
    else
        echo "STOP failed to spawn background runner"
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
            local qst
            qst="$(squeue -h -j "$jid" -o '%T' 2>/dev/null | head -n 1 || true)"
            if [ -n "$qst" ]; then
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
    if [ -d "$OUT_DIR" ]; then
        done_cnt="$(find "$OUT_DIR" -maxdepth 2 -name 'arm_receipt.json' 2>/dev/null | wc -l | tr -d ' ')"
    fi
    local summ="no"
    if [ -f "$OUT_DIR/stage3b0_summary.json" ]; then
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
    if [ -f "$OUT_DIR/stage3b0_summary.json" ]; then
        :
    else
        echo "STOP stage3b0_summary.json missing — run not finished"
        return 2
    fi
    local done_cnt
    done_cnt="$(find "$OUT_DIR" -maxdepth 2 -name 'arm_receipt.json' 2>/dev/null | wc -l | tr -d ' ')"
    if [ "$done_cnt" -ne 7 ]; then
        echo "STOP expected 7 arm_receipt.json files, found ${done_cnt}"
        return 2
    fi
    local stage="$RUN/.bundle_stage"
    rm -rf "$stage"
    mkdir -p "$stage"
    cp "$OUT_DIR/stage3b0_summary.json" "$stage/stage3b0_summary.json"
    local d arm
    for d in "$OUT_DIR"/S3B0_*; do
        [ -d "$d" ] || continue
        arm="$(basename "$d")"
        if [ -f "$d/arm_receipt.json" ]; then
            mkdir -p "$stage/$arm"
            cp "$d/arm_receipt.json" "$stage/$arm/arm_receipt.json"
        fi
    done
    local py_ver="unknown" np_ver="unknown" os_cpu="0" nproc_cnt="0" mem_tot="0" mem_av="0"
    if [ -n "$PY_VENV" ] && [ -x "$PY_VENV" ]; then
        py_ver="$("$PY_VENV" -c 'import platform; print(platform.python_version())' 2>/dev/null || echo unknown)"
        np_ver="$("$PY_VENV" -c 'import numpy; print(numpy.__version__)' 2>/dev/null || echo unknown)"
        os_cpu="$("$PY_VENV" -c 'import os; print(os.cpu_count() or 0)' 2>/dev/null || echo 0)"
    fi
    nproc_cnt="$(nproc --all 2>/dev/null || nproc 2>/dev/null || echo 0)"
    if command -v free >/dev/null 2>&1; then
        mem_tot="$(free -g | awk '/^Mem:/ {print $2}')"
        mem_av="$(free -g | awk '/^Mem:/ {print $7}')"
    fi
    cat > "$stage/env_host.json" <<ENV_JSON
{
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
    # COAT3A1-RES-P3-02: exclude SHA256SUMS.txt itself so sha256sum -c passes 100%
    (cd "$stage" && find . -type f -not -name 'SHA256SUMS.txt' | sed 's|^\./||' | sort | xargs sha256sum > SHA256SUMS.txt)
    local tgz="$RUN/stage3b0_receipt.tgz"
    tar -czf "$tgz" -C "$stage" .
    rm -rf "$stage"
    local tgz_sha
    tgz_sha="$(sha256sum "$tgz" | awk '{print $1}')"
    echo "BUNDLED file=stage3b0_receipt.tgz arms=7 sha256=${tgz_sha}"
    return 0
}

cmd="${1:-check}"
case "$cmd" in
    check) do_check ;;
    dry-bench) do_dry_bench ;;
    start) do_start "$@" ;;
    status) do_status ;;
    bundle) do_bundle ;;
    *)
        echo "Usage: s3b0_run.sh <check|dry-bench|start|status|bundle>"
        exit 2
        ;;
esac
