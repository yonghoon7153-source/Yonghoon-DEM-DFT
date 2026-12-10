#!/bin/bash
# Coating 2D MPM Stage 3A-1 36c 3-arm supplement (W5e4, W7e4, C36_W3e3_DT2) — hit2 runner
# Closes COAT3A1-RES-P2-01 (36c DT2 check), P3-02 (SHA256SUMS.txt excludes self), P3-03 (os_cpu_count + nproc_count).
# Rules: 12-08 hit2 upgrade (96 GB RAM / 88 GB WSL / target <= 80 GB / Windows 8 GB reserve).
# Never embeds hostnames, IPs, accounts, or private home paths.
# Usage:
#   PY_VENV=/path/to/venv/bin/python bash ~/coating_stage3a1_supp_hit2_20261210/s3a1_supp_hit2.sh check
#   PY_VENV=/path/to/venv/bin/python bash ~/coating_stage3a1_supp_hit2_20261210/s3a1_supp_hit2.sh start --confirm-first-author-go --confirm-dft-notified
#   bash ~/coating_stage3a1_supp_hit2_20261210/s3a1_supp_hit2.sh status
#   PY_VENV=/path/to/venv/bin/python bash ~/coating_stage3a1_supp_hit2_20261210/s3a1_supp_hit2.sh bundle

set -u

RUN="${RUN_DIR:-$HOME/coating_stage3a1_supp_hit2_20261210}"
CODE_ROOT="${CODE_ROOT:-$RUN/code}"
OUT_DIR="${OUT_DIR:-$RUN/out}"
WORKERS="${WORKERS:-3}"
LIMIT_S="${LIMIT_S:-14400}"
MIN_FREE_GB="${MIN_FREE_GB:-20}"
PY_VENV="${PY_VENV:-}"

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export BLIS_NUM_THREADS=1

PINNED_SHA256="
4c6da8a92ecc067e484c6bd8c914aa8ad7b8c7289b3b2493cf7ce1142efdb9e1  docs/reviews/coating_stage3a0_prereg_draft_20261206.md
30aa060d9703ba19634f8b19e0024d7aa56d27c594c469bf03f9e72c72f56968  docs/reviews/coating_stage3a1_prereg_draft_20261209.md
4b64bcfe6d0975e3bb18d450cfab77c8c3db750dc06f17965c21c5057f3dd72b  docs/reviews/suyoung_floor_contact_20261123/material_floor.py
d45c53f5d8dd43e629fa97eb322cb97446ba894d96c900c4e8976514217d3179  docs/reviews/suyoung_next_registrations_20261125/driver/driver.py
95036c52c76fd468ec6f72f586f86fa7a4b4b1bdf2f5c49d55faa56d8c3a4297  docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py
8b25718d07a8e3dd676cee286a14fac4312ab74e1514ea29f73ea853f7268e08  docs/reviews/suyoung_u6b_setting2_20261123/setting2_u6b.py
b11b4d57306b8f59a35e4e2dbe990f0389c38f03d2a308d349845af87bd38a09  scripts/coating_mpm_cluster_pilot.py
55a8a084b67f3cc7e2c52cf9ef89d0009f3f678dad46acf037b5adde11b3e591  scripts/coating_mpm_cluster_stage2b.py
d2824f1260900082f7482e7460023ec747e0d155341259f306c9cb60bd8e6742  scripts/coating_mpm_cluster_stage2c.py
793931b45c6ba1d7ec987e4b3ce44228186cd9fed32815ad7b85062ec440a4e8  scripts/coating_mpm_impact_pilot.py
4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2  scripts/coating_mpm_stage3a.py
c8ef673aeea6822fac4447863dde68993a4e631bfced8d92bd1ff8dd7944ac97  scripts/coating_stage3a1_supp_runner.py
6e8073230f14142f3f802e1fed316bea22610502a98292e2ef794a123ea7e5f4  scripts/dem_suyoung_sf2d_dev.py
acf5c061032672adb8301fc6b45750c188f8fdc2892350cb7956b64c433f2645  scripts/suyoung_multicontact_dev.py
5db0f1bda90c824a23479401b7744cf8d31fc64f373441abca692dce6717bda5  scripts/suyoung_u6_first_dev.py
50f1a3aec71b750105852dfec281fc7ca9b84f5d4a594ee8fcc10073d4dba762  scripts/suyoung_u6b_dev.py
38c8abeb57ced5c594bbb6cba86192436330a298ff6fe01c2b903bcb4faecb22  scripts/test_coating_mpm_stage3a.py
e5cc39a405efa4afb53f06a9d5d4680cb7138f34d86d4a253ca2c3ef571a0a6c  scripts/test_coating_stage3a0_amendment_and_contact.py
939bcc3bb66a977d61d580ed65a8b3f3a3d285b3388bc12f73c1cf7d67b3cb72  scripts/test_coating_stage3a1_adhesion.py
4339ee0fa3a88e5503b01d60ee051e93c3aaaceb1861e975b1be2406e607aaf8  scripts/test_coating_stage3a1_supp.py
"

do_check() {
    local fail=0
    echo "=== Coating Stage 3A-1 36c 3-arm Supplement (W5e4, W7e4, C36_W3e3_DT2) · hit2 check ==="

    # 1. Memory check (12-08 hit2 rule: free -g, reserve 8 GB Windows, <= 80 GB budget)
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

    # 2. Running process check (no duplicate supplement runner)
    local dup_cnt
    dup_cnt="$(ps -eo args 2>/dev/null | grep -F 'coating_stage3a1_supp_runner.py' | grep -v grep | wc -l | tr -d ' ')"
    if [ "${dup_cnt:-0}" -eq 0 ]; then
        echo "  OK running processes: no duplicate coating_stage3a1_supp_runner.py"
    else
        echo "  FAIL running processes: found ${dup_cnt} active supplement runner(s)"
        fail=$((fail + 1))
    fi

    # 3. Workers budget check (1..6 within 20 CPUs and 80 GB RAM)
    case "$WORKERS" in
        1|2|3|4|5|6)
            echo "  OK workers=${WORKERS} (cap <= 6; limit_s=${LIMIT_S}; 6 thread vars = 1)"
            ;;
        *)
            echo "  FAIL workers=${WORKERS} out of safe integer range 1..6"
            fail=$((fail + 1))
            ;;
    esac

    # 4. Explicit PY_VENV check (hit2 default python3 has no numpy)
    if [ -z "$PY_VENV" ]; then
        echo "  FAIL PY_VENV unset — pass explicit venv python path from first author"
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

    # 5. Pinned 20-file code hash verification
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
            echo "  OK code sha256 pins: 20/20 matched (locked Stage 3A solver 4a06dcd7...)"
        else
            fail=$((fail + code_bad))
        fi
    else
        echo "  FAIL CODE_ROOT directory missing (extract stage3a1_supp_code.tgz first)"
        fail=$((fail + 1))
    fi

    # 6. OUT_DIR must be outside CODE_ROOT
    case "$OUT_DIR" in
        "$CODE_ROOT"|"$CODE_ROOT"/*)
            echo "  FAIL OUT_DIR must be outside CODE_ROOT"
            fail=$((fail + 1))
            ;;
        *)
            echo "  OK OUT_DIR is outside CODE_ROOT"
            ;;
    esac

    # 7. Runner self-check (--check-supp)
    if [ "$fail" -eq 0 ]; then
        local chk_out chk_ok
        chk_out="$("$PY_VENV" "$CODE_ROOT/scripts/coating_stage3a1_supp_runner.py" --check-supp 2>&1)"
        if [ $? -eq 0 ]; then
            chk_ok="$("$PY_VENV" -c 'import json, sys; d=json.loads(sys.stdin.read()); ok=(d.get("status")=="CHECK_SUPP_OK" and d.get("n_arms")==3 and d.get("contact_mode")=="legacy_node" and d.get("locked_solver_sha256_ok") is True and float(d.get("min_T_coh_over_dt_eff",0))>=20.0); print("OK" if ok else "BAD")' <<< "$chk_out" 2>/dev/null || echo "BAD")"
            if [ "$chk_ok" = "OK" ]; then
                echo "  OK --check-supp: status=CHECK_SUPP_OK n_arms=3 legacy_node min_T_coh/dt>=20"
            else
                echo "  FAIL --check-supp output contract mismatch"
                fail=$((fail + 1))
            fi
        else
            echo "  FAIL --check-supp exited non-zero"
            fail=$((fail + 1))
        fi
    fi

    if [ "$fail" -eq 0 ]; then
        echo "CHECK_OK arms=3 workers=${WORKERS} limit_s=${LIMIT_S}"
        echo "next (after first-author GO and DFT advance notice):"
        echo "  PY_VENV=<venv_python> bash $RUN/s3a1_supp_hit2.sh check && PY_VENV=<venv_python> bash $RUN/s3a1_supp_hit2.sh start --confirm-first-author-go --confirm-dft-notified"
        return 0
    else
        echo "CHECK_STOP failures=${fail} — did NOT launch"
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
    do_check || return 2
    mkdir -p "$OUT_DIR"
    local bg_pid
    bg_pid="$("$PY_VENV" -c 'import subprocess, sys
log_f = open(sys.argv[1], "wb")
p = subprocess.Popen(sys.argv[2:], stdin=subprocess.DEVNULL, stdout=log_f, stderr=subprocess.STDOUT, start_new_session=True)
print(p.pid)
' "$OUT_DIR/run.log" "$PY_VENV" "$CODE_ROOT/scripts/coating_stage3a1_supp_runner.py" --out "$OUT_DIR" --workers "$WORKERS" --limit-s "$LIMIT_S" --allow-no-git)"
    if [ $? -eq 0 ] && [ -n "$bg_pid" ]; then
        echo "$bg_pid" > "$RUN/pid.txt"
        echo "LAUNCHED pid=${bg_pid} arms=3 workers=${WORKERS} limit_s=${LIMIT_S}"
        echo "watch: watch -n 30 'bash $RUN/s3a1_supp_hit2.sh status'"
        return 0
    else
        echo "STOP failed to spawn background runner"
        return 2
    fi
}

do_status() {
    local state="NOT_STARTED"
    local pid=""
    if [ -f "$RUN/pid.txt" ]; then
        pid="$(cat "$RUN/pid.txt" 2>/dev/null | tr -d '[:space:]')"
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
    if [ -f "$OUT_DIR/stage3a1_supp_summary.json" ]; then
        summ="yes"
    fi
    local mem_avail="?"
    if command -v free >/dev/null 2>&1; then
        mem_avail="$(free -g | awk '/^Mem:/ {print $7}')"
    fi
    echo "STATUS state=${state} pid=${pid:-none} arms_done=${done_cnt}/3 summary=${summ} mem_avail_gb=${mem_avail}"
    return 0
}

do_bundle() {
    if [ -f "$OUT_DIR/stage3a1_supp_summary.json" ]; then
        :
    else
        echo "STOP stage3a1_supp_summary.json missing — run not finished"
        return 2
    fi
    local done_cnt
    done_cnt="$(find "$OUT_DIR" -maxdepth 2 -name 'arm_receipt.json' 2>/dev/null | wc -l | tr -d ' ')"
    if [ "$done_cnt" -ne 3 ]; then
        echo "STOP expected 3 arm_receipt.json files, found ${done_cnt}"
        return 2
    fi
    local stage="$RUN/.bundle_stage"
    rm -rf "$stage"
    mkdir -p "$stage"
    cp "$OUT_DIR/stage3a1_supp_summary.json" "$stage/stage3a1_supp_summary.json"
    local d arm
    for d in "$OUT_DIR"/S3A1_*; do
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
    cat > "$stage/env_hit2.json" <<ENV_JSON
{
  "machine": "hit2",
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
    # COAT3A1-RES-P3-02 fix: exclude SHA256SUMS.txt itself so sha256sum -c passes 100%
    (cd "$stage" && find . -type f -not -name 'SHA256SUMS.txt' | sed 's|^\./||' | sort | xargs sha256sum > SHA256SUMS.txt)
    local tgz="$RUN/stage3a1_supp_receipt.tgz"
    tar -czf "$tgz" -C "$stage" .
    rm -rf "$stage"
    local tgz_sha
    tgz_sha="$(sha256sum "$tgz" | awk '{print $1}')"
    echo "BUNDLED file=stage3a1_supp_receipt.tgz arms=3 sha256=${tgz_sha}"
    return 0
}

cmd="${1:-check}"
case "$cmd" in
    check) do_check ;;
    start) do_start "$@" ;;
    status) do_status ;;
    bundle) do_bundle ;;
    *)
        echo "Usage: s3a1_supp_hit2.sh <check|start|status|bundle>"
        exit 2
        ;;
esac
