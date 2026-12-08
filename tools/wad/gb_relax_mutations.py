#!/usr/bin/env python3
"""gb_relax_mutations.py — 입계 2 단계 이완 길 (DEM 요청 03 갈래 A · 개정 3) 의 깨기 (변이) 시험 — 검사 한 줄씩 끄거나 뒤집고 시험이 빨개지는지 본다.

  대상 셋:
    py     tools/wad/gb_rigid_separation.py 의 이완 길 (prepare --relax · read --relax · 입력 꼴 load_structure · 새 상수 · CLI)
    runner tools/wad/run_gb_relax_ibb.sbatch (가드 · 봉인 · 장 수 · R0 · 런타임 · 단계 고리 · 이어 돌리기)
    watch  tools/electronic/watch_qe_chain_ibb.sh 의 이완 줄 (힘 · stress · 쌍극자 · R0 · VERDICT=gates · 줄 자르기)

  python3 tools/wad/gb_relax_mutations.py --selftest              # 정적 검사 + 음성 (몇 초) — 손 변이 대상이 정확히 한 번 · 바꾼 소스 문법 (ast · bash -n) ·
                                                                  #   자동 변이가 새 함수 안에만 · 메시지는 안 건드림 · 재현 대조가 한 바이트를 잡는지 · 결과 읽기
  python3 tools/wad/gb_relax_mutations.py --list [--target py]    # 변이 목록 (종류별 수) — 돌리지 않는다
  python3 tools/wad/gb_relax_mutations.py [-j 4] [--target py|runner|watch] [--only 번호 …] [--py2 <다른 python>]
                                                                  # 변이 전부 → '깨기 N/N 빨강' + 초록으로 남은 것 목록

변이마다 임시 나무 (TMPDIR 아래) 에 다섯 파일 (대상 셋 · test_run_gb_relax_ibb.sh · tools/lib/qe_gpu_runtime.sh) 을 옮기고 db 는 저장소 db 로
링크한 뒤 대상 하나만 바꿔 그 대상의 시험을 차례로 돌리고 처음 빨강에서 멈춘다:
  py     → gb_rigid_separation.py --selftest (이 python) → 봉인 입력 재현 (db/inputs/dem_req03_gb_relax_2026_12_08 세 폴더 · 바이트 대조 ·
           명령 인자는 각 폴더 manifest 에서) → test_run_gb_relax_ibb.sh → --py2 를 주면 그 python 으로 --selftest (simple-dftd3 실제 호출)
  runner → test_run_gb_relax_ibb.sh
  watch  → watch_qe_chain_ibb.sh --selftest → test_run_gb_relax_ibb.sh (실행기 ↔ 감시 R1 맞대기)
빨강 = 시험 하나라도 'N/N' 이 아님 · 끝 코드 ≠ 0 · 시간 초과 (crash 포함). 줄마다 어느 시험이 빨갛게 했는지와 처음 실패 줄을 찍는다.

변이 (py) = 손 목록 (상수 · W 식 · D3 기하 · CLI) + 자동 목록 (ast — NEW_FUNCS 안의 조건마다 하나씩):
  guard   raise 로 끝나는 if 를 끈다 (False)        neg     다른 if · 조건식 (x if c else y) 을 뒤집는다
  cmp     비교 하나를 뒤집는다 (< ↔ >= · == ↔ != · in ↔ not in · is ↔ is not)
  bool    and ↔ or                                not     not 을 뺀다
  minmax  min ↔ max                               last    [-1] → [0] (마지막 → 처음)
  abs     abs(x) → x                              thr     비교에 쓴 수 상수 × 10
  메시지 (print · ValueError(…) 같은 예외 인자 · f-글) 안은 바꾸지 않는다.

⛔ 이 도구가 못 하는 것
  · '모든' 결함을 잡는다고 보증하지 않는다 — 위 연산자 변이와 손 목록만 바꾼다 (좌표 · 글 · 산술 식은 재현 대조가 바이트로 보지만
    산술 변이는 손 목록의 몇 개뿐이다 · bash 대상은 손 목록뿐이다).
  · 초록으로 남은 변이가 같은 뜻 (equivalent) 인지 판정하지 않는다 — 목록만 준다 (판정은 사람이 하고 보고에 적는다).
  · 실제 QE · Slurm · GPU 가 아니다 — 시험들의 가짜 출력 · 가짜 홈 위에서 돈다 (그 시험들이 못 하는 것은 이 도구도 못 한다).
  · 변이 번호 · 줄 번호는 대상 파일이 바뀌면 바뀐다 (--only 는 같은 판에서만 쓴다).
  · --py2 를 안 주면 simple-dftd3 실제 호출 시험은 빠진다 (저장소 기본 python 에는 dftd3 가 없을 수 있다 — 빠졌다고 찍는다).

알려진 초록 (2026-12-08 판 · 502 개 중 12 · 사람이 본 판정) — 새 초록이 나오면 이 목록과 이름으로 대조한다 (번호는 판마다 바뀐다):
  같은 뜻 (7) — thr load_structure occu 1e-9 · thr _frac_inplane det 1e-12 (엡실론 자체 · 실제 입력은 1 · 0 아니면 뚜렷이 다르다) ·
    bool _force_blocks 'started or ln.strip()' · bool _positions_after 'not rows and not ln.strip()' (QE 줄 꼴 — 원자 줄 뒤 빈 줄 다음엔
    머리 줄 · 'End final coordinates' 가 온다) · minmax dip_region min(clear) (가운데 배치라 두 틈 차 ≤ 1.5e-5·c — 문턱 ± 그 띠 밖에선 같다) ·
    last read_relax g2m["tags"][-1] (prepare 가 δ 8 꼬리표를 하나만 쓴다) · abs reduce_by_translation |Δz| (짝이 서로라 두 방향을 다 본다)
  도달 못 함 · 지킴 줄 (5) — reduce_by_translation: '두 번 옮겨 제자리' (2t ≡ 0 이라 거리표가 대칭 → 1:1 최근접 짝은 동률에서
    낮은 번호를 고르므로 길이 3 이상 순환이 없다 · 부동소수 끝자리 동률만 예외) · 'best is None' (자기 자신이 늘 후보) ·
    '새 넓이 반' guard · abs (기저 식이 반을 만든다) · minmax dip_region '구간 안 핵' (틈 검사가 먼저 잡는다)
"""
from __future__ import annotations

import argparse
import ast
import concurrent.futures as cf
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
FILES = {"py": "tools/wad/gb_rigid_separation.py", "runner": "tools/wad/run_gb_relax_ibb.sbatch",
         "watch": "tools/electronic/watch_qe_chain_ibb.sh"}
COPY = (*FILES.values(), "tools/wad/test_run_gb_relax_ibb.sh", "tools/lib/qe_gpu_runtime.sh")
GOLD = "db/inputs/dem_req03_gb_relax_2026_12_08"
TIMEOUT = 600
# 이완 길 (개정 3) 에서 새로 쓰거나 바꾼 함수 — 자동 변이는 이 안에서만 (1 단계 강체 길 · 시험 함수는 빼고)
NEW_FUNCS = ("load_structure", "_frac_inplane", "_min_image", "reduce_by_translation", "ps_bonds_check", "dip_region",
             "write_relax_input", "strip_to_rigid", "_rel", "r0_lines", "prepare_relax", "_force_blocks", "_positions_after",
             "parse_relax_out", "_input_geom", "d3_geoms", "_rmsd", "_check_sums", "_gpumem_peaks", "_r0_state", "r1_check",
             "_jm2", "read_relax", "write_relax_summary_csv")
SKIP_CALLS = {"print", "ValueError", "RuntimeError", "SystemExit", "KeyError", "TypeError"}

M_PY = [
    # ── 상수 (카드 값 — 재현 대조가 manifest · 입력에서 본다 · 시험이 경계로도 본다) ──
    ("R2 힘 문턱 0.026 → 0.26", '"R2_force_eVA": 0.026,', '"R2_force_eVA": 0.26,'),
    ("R0 문턱 23 → 24 GB", '{"R0_mem_per_card_GB": 23.0,', '{"R0_mem_per_card_GB": 24.0,'),
    ("R3 허용 0.01 → 0.1", '"R3_tol_J_m2": 0.01,', '"R3_tol_J_m2": 0.1,'),
    ("R4 B 21.7 → 32.5 GPa", '"R4_B_GPa": 21.7,', '"R4_B_GPa": 32.5,'),
    ("R4 허용 0.01 → 0.1", '"R4_tol_J_m2": 0.01,', '"R4_tol_J_m2": 0.1,'),
    ("R5 알림 0.005 → 0.05", '"R5_flag_J_m2": 0.005,', '"R5_flag_J_m2": 0.05,'),
    ("설정 허용 0.10 → 1.0", '"setting_tol_J_m2": 0.10,', '"setting_tol_J_m2": 1.0,'),
    ("대조 잡 허용 2 → 20 meV", '"control_tol_meV": 2.0,', '"control_tol_meV": 20.0,'),
    ("열린 상태 δ 10 → 8 Å", "OPEN_DELTA_A = 10.0", "OPEN_DELTA_A = 8.0"),
    ("쌍극자 핵까지 4 → 3 Å", "DIP_WIDTH_A, DIP_MIN_CLEAR_A = 1.0, 4.0", "DIP_WIDTH_A, DIP_MIN_CLEAR_A = 1.0, 3.0"),
    ("쌍극자 폭 1 → 2 Å", "DIP_WIDTH_A, DIP_MIN_CLEAR_A = 1.0, 4.0", "DIP_WIDTH_A, DIP_MIN_CLEAR_A = 2.0, 4.0"),
    ("R0 한 장 기준 27.4 → 24 GB", "R0_BASES = {1: (27.4,", "R0_BASES = {1: (24.0,"),
    ("R0 두 장 MiB → GB (1024 → 1000)", "2: (23922 / 1024.0,", "2: (23922 / 1000.0,"),
    ("반 이동 허용 0.05 → 0.5 Å", "REDUCE_TOL_A = 0.05", "REDUCE_TOL_A = 0.5"),
    ("P–S 결합 2.6 → 2.0 Å", "PS_BOND_A = 2.6", "PS_BOND_A = 2.0"),
    ("반 이동 a2 → (0.5, 0.5)", '"a2": (0.5, 0.0, 0.0)', '"a2": (0.5, 0.5, 0.0)'),
    # ── 이완 입력 (카드: 셀 고정 · forc_conv_thr 1.0d-3 · tstress · dipfield 는 열린 상태만) ──
    ("입력: forc_conv_thr 1.0d-3 → 1.0d-2", '"    tstress     = .true.", "    forc_conv_thr = 1.0d-3", "    etot_conv_thr = 1.0d-5"]',
     '"    tstress     = .true.", "    forc_conv_thr = 1.0d-2", "    etot_conv_thr = 1.0d-5"]'),
    ("입력: tstress 빼기", '                out += ["    tstress     = .true.", "    forc_conv_thr',
     '                out += ["    forc_conv_thr'),
    ("입력: vc-relax (셀 풀기)", '            out.append("    calculation = \'relax\'")', '            out.append("    calculation = \'vc-relax\'")'),
    ("입력: dipfield 줄 빼기 (tefield 만)", 'out += ["    tefield     = .true.", "    dipfield    = .true."]', 'out += ["    tefield     = .true."]'),
    ("입력: emaxpos 소수 5 → 3 자리", "f\"    emaxpos     = {dip['emaxpos']:.5f}\"", "f\"    emaxpos     = {dip['emaxpos']:.3f}\""),
    # ── W 식 · 어느 에너지 · 어느 기하 (1 단계 판독과 같은 넓이 · 에너지 정의 · D3 는 마지막 PBE 기하) ──
    ("W 식: E1 − E0 뒤집기", "return (e1 - e0) * RY_EV / A * EV_A2_TO_J_M2", "return (e0 - e1) * RY_EV / A * EV_A2_TO_J_M2"),
    ("W 식: 넓이 2A", "return (e1 - e0) * RY_EV / A * EV_A2_TO_J_M2", "return (e1 - e0) * RY_EV / (2 * A) * EV_A2_TO_J_M2"),
    ("강체 W: 입계 쪽을 마지막 에너지로", 'wr = _jm2(E[(op, "first")], E[(gb, "first")], A)', 'wr = _jm2(E[(op, "first")], E[(gb, "final")], A)'),
    ("이완 W: 열린 쪽을 처음 에너지로", 'wx = _jm2(E[(op, "final")], E[(gb, "final")], A)', 'wx = _jm2(E[(op, "first")], E[(gb, "final")], A)'),
    ("D3 이완: 열린 쪽을 시작 기하로", 'wx + _jm2(e3[(op, "final")], e3[(gb, "final")], A)', 'wx + _jm2(e3[(op, "start")], e3[(gb, "final")], A)'),
    ("D3 강체: 입계 쪽을 마지막 기하로", 'wr + _jm2(e3[(op, "start")], e3[(gb, "start")], A)', 'wr + _jm2(e3[(op, "start")], e3[(gb, "final")], A)'),
    # ── CLI (봉인 입력은 CLI 로 만든다 · 판독도 CLI 로 부른다) ──
    ("CLI read --relax → 강체 판독", 'if a.cmd == "read" and a.relax:', 'if a.cmd == "read" and a.relax and False:'),
    ("CLI prepare --relax 가 --reduce 를 버린다", "ref_wad=a.ref_wad, reduce=a.reduce,", "ref_wad=a.ref_wad, reduce=None,"),
    ("CLI prepare --relax 가 대조 기준을 버린다", "control_ref=a.control_ref, g2_borrow=a.g2_borrow,", "control_ref=None, g2_borrow=a.g2_borrow,"),
    ("CLI prepare --relax 가 G2 빌림을 버린다", "control_ref=a.control_ref, g2_borrow=a.g2_borrow,", "control_ref=a.control_ref, g2_borrow=None,"),
    ("CLI prepare --relax 가 --gb_type 을 버린다", "gb_type=a.gb_type, nstep=a.nstep)", "gb_type=None, nstep=a.nstep)"),
]

M_RUNNER = [
    # ⑥ 중복 실행 가드
    ("가드: 이 폴더 pw.x 끄기", 'if [ "$(readlink -f "/proc/$p/cwd" 2>/dev/null)" = "$RR" ]; then', "if false; then"),
    ("가드: 다른 폴더 pw.x 도 막기", 'if [ "$(readlink -f "/proc/$p/cwd" 2>/dev/null)" = "$RR" ]; then',
     'if [ "$(readlink -f "/proc/$p/cwd" 2>/dev/null)" != "$RR" ]; then'),
    ("가드: pw.x 끝 코드 6 → 0", "(PID $p · 중복 실행 가드 · 폴더는 안 건드림)\"; exit 6; fi", "(PID $p · 중복 실행 가드 · 폴더는 안 건드림)\"; exit 0; fi"),
    ("가드: running.txt 끄기", "if [ -s running.txt ]; then", "if false; then"),
    ("가드: 제 잡 번호도 막기", 'if [ "$OJ" != "${SLURM_JOB_ID:-0}" ] && squeue', "if squeue"),
    ("가드: RUNNING 뒤집기", "squeue -h -j \"$OJ\" -o %T 2>/dev/null | grep -q RUNNING; then", "! { squeue -h -j \"$OJ\" -o %T 2>/dev/null | grep -q RUNNING; }; then"),
    ("가드: 쓰기 전 가드 → 쓴 뒤 (running.txt 먼저)", "RR=$(readlink -f .)", 'echo "x $(hostname) 0" > running.txt; RR=$(readlink -f .)'),
    # 멈춤 · 기록
    ("stop: STOPPED.txt 안 씀", 'stop() { echo "$2" > STOPPED.txt;', "stop() { :;"),
    ("stop: 끝 코드 0", 'echo "$2"; exit "$1"; }', 'echo "$2"; exit 0; }'),
    ("시작: 옛 done · STOPPED 안 지움", "rm -f done.txt STOPPED.txt", ":"),
    ("running.txt: 잡 번호만", 'echo "${SLURM_JOB_ID:-0} $(hostname) $$" > running.txt', 'echo "${SLURM_JOB_ID:-0}" > running.txt'),
    ("끝: running.txt 안 지움", "trap 'rm -f running.txt; [ -n", "trap ': ; [ -n"),
    # ③ 봉인
    ("봉인: SRC SHA256SUMS 없음 통과", '[ -s "$SRC/SHA256SUMS" ] || stop 3', 'true || stop 3'),
    ("봉인: 복사 실패 통과", '[ -e "$f" ] || cp "$SRC/$f" . || stop 2 "STOP: 복사 실패 $f"', '[ -e "$f" ] || cp "$SRC/$f" . || true'),
    ("봉인: PSEUDO_SHA256 안 옮김", '[ -e PSEUDO_SHA256 ] || [ ! -e "$SRC/PSEUDO_SHA256" ] || cp "$SRC/PSEUDO_SHA256" .', ":"),
    ("봉인: SRC ↔ 폴더 SHA256SUMS 대조 끄기", 'cmp -s "$SRC/SHA256SUMS" SHA256SUMS || stop 3', "true || stop 3"),
    ("봉인: sha256sum -c 끄기", "sha256sum -c --quiet SHA256SUMS >/dev/null 2>&1 || stop 3", "true || stop 3"),
    ("봉인: 빈 단계 통과", '[ -n "$STEPS" ] || stop 3', "true || stop 3"),
    ("봉인: 봉인 밖 입력 통과", 'echo "$STEPS" | grep -qxF "$f" || stop 3', "true || stop 3"),
    ("봉인: 단계 차례 뒤집기", "grep -E '^[0-9][0-9]_.+\\.in$' | sort)", "grep -E '^[0-9][0-9]_.+\\.in$' | sort -r)"),
    # ② 장 수 · GPU · CPU
    ("장 수: 5 장 허용", 'case "$NGPU" in 1|2|3|4) ;;', 'case "$NGPU" in 1|2|3|4|5) ;;'),
    ("장 수: 아무 값 허용", 'case "$NGPU" in 1|2|3|4) ;;', 'case "$NGPU" in *) ;;'),
    ("GPU 수 대조 끄기", '[ "$NV" = "$NGPU" ] || stop 2', "true || stop 2"),
    ("CPU 아래 경계 ≥ → >", '[ "$SLURM_CPUS_PER_TASK" -ge $((4 * NGPU)) ]', '[ "$SLURM_CPUS_PER_TASK" -gt $((4 * NGPU)) ]'),
    ("CPU 위 경계 ≤ → <", '[ "$SLURM_CPUS_PER_TASK" -le $((8 * NGPU)) ]', '[ "$SLURM_CPUS_PER_TASK" -lt $((8 * NGPU)) ]'),
    ("CPU 검사 끄기", 'if [ -n "${SLURM_CPUS_PER_TASK:-}" ]; then', "if false; then"),
    # ⑤ R0
    ("R0: LIMIT_GB 없음을 못 읽음으로 안 봄", 'if [ -z "$LIM" ] || [ -z "$EST" ]; then RES=못읽음', 'if [ -z "$EST" ]; then RES=못읽음'),
    ("R0: 줄 없음을 못 읽음으로 안 봄", 'if [ -z "$LIM" ] || [ -z "$EST" ]; then RES=못읽음', 'if [ -z "$LIM" ]; then RES=못읽음'),
    ("R0: none 을 식없음으로 안 봄", 'elif [ "$EST" = none ]; then RES=식없음', "elif false; then RES=식없음"),
    ("R0: 경계 ≤ → <", "'BEGIN{exit !(e <= l)}'", "'BEGIN{exit !(e < l)}'"),
    ("R0: 문턱 대조 끄기", "'BEGIN{exit !(e <= l)}'", "'BEGIN{exit 0}'"),
    ("R0: 멈춤 끄기", '[ "$RES" = 통과 ] || stop 5', "true || stop 5"),
    ("R0: 끝 코드 5 → 2", '|| stop 5 "STOP: R0', '|| stop 2 "STOP: R0'),
    ("R0: 장 수 줄을 NGPU 없이 찾기", 'LINE=$(grep -E "^NGPU=$NGPU PER_CARD_GB=" R0.txt | head -1)', 'LINE=$(grep -E "^NGPU=[0-9]+ PER_CARD_GB=" R0.txt | head -1)'),
    ("R0: r0_gate.txt 에 BASIS 빼기", "RESULT=$RES BASIS=$B\" > r0_gate.txt", "RESULT=$RES\" > r0_gate.txt"),
    ("R0: r0_gate.txt 안 씀", 'echo "NGPU=$NGPU PER_CARD_GB=${EST:-none} LIMIT_GB=${LIM:-?} RESULT=$RES BASIS=$B" > r0_gate.txt', ":"),
    # ② 런타임 · 환경
    ("런타임: ldd 유도 실패 통과", 'qe_gpu_setup "$PW" || stop 2', 'qe_gpu_setup "$PW" || true'),
    ("환경: OMP_NUM_THREADS 빼기", "export OMP_NUM_THREADS=1 ESPRESSO_PSEUDO=$HOME/work/pseudo", "export ESPRESSO_PSEUDO=$HOME/work/pseudo"),
    ("환경: pseudo 경로 바꾸기", "export OMP_NUM_THREADS=1 ESPRESSO_PSEUDO=$HOME/work/pseudo", "export OMP_NUM_THREADS=1 ESPRESSO_PSEUDO=$HOME/pseudo"),
    ("pw.x: -nk 1 → 2", '"$PW" -nk 1 -in "$f"', '"$PW" -nk 2 -in "$f"'),
    ("mpirun: -np NGPU → 1", '--oversubscribe -np "$NGPU" "$PW"', '--oversubscribe -np 1 "$PW"'),
    # 단계 고리 · 이어 돌리기 (카드 R1 · 한 상태라도 못 넘으면 멈춘다)
    ("이어: 성공 단계 건너뛰기 끄기", 'if ok_out "$n.out" "$c"; then echo "[$(date \'+%F %T\')] 건너뜀', 'if false; then echo "[$(date \'+%F %T\')] 건너뜀'),
    ("이어: 끝난 실패 거부 끄기", 'if finished "$n.out"; then', "if false; then"),
    ("이어: 끝난 실패 rc 4 → 0", 'rc=4; echo "STOP $n — 이미', 'rc=0; echo "STOP $n — 이미'),
    ("이어: 끝난 실패 뒤 다음 단계로", "(옛 실패 · 다시 안 돎)\" >> chain.log; break", "(옛 실패 · 다시 안 돎)\" >> chain.log; continue"),
    ("이어: finished 가 NOT achieved 를 안 봄", 'finished() { grep -aqE "JOB DONE|convergence NOT achieved|maximum', 'finished() { grep -aqE "JOB DONE|maximum'),
    ("이어: 덜 끝난 파일 안 옮김", 'if [ -e "$x" ]; then mv "$x" "$x.incomplete_$ts"', 'if false; then mv "$x" "$x.incomplete_$ts"'),
    ("이어: tmp_ 는 안 옮김", 'for x in "$n.out" "$n.err" "tmp_$n"; do', 'for x in "$n.out" "$n.err"; do'),
    ("gpumem 표지: 줄 번호 0", '시작 $n (gpumem 줄 $(( $(wc -l < gpumem.csv) )))" >> chain.log', '시작 $n (gpumem 줄 0)" >> chain.log'),
    ("pw.x 끝 코드 무시", 'if [ $prc -ne 0 ] || ! ok_out "$n.out" "$c"; then', 'if ! ok_out "$n.out" "$c"; then'),
    ("R1 무시 (끝 코드만)", 'if [ $prc -ne 0 ] || ! ok_out "$n.out" "$c"; then', "if [ $prc -ne 0 ]; then"),
    ("실패 rc 0 → 4 끄기", "rc=$prc; [ $rc -eq 0 ] && rc=4", "rc=$prc"),
    ("실패 뒤 다음 단계로", 'echo "[$(date \'+%F %T\')] 멈춤 $n rc=$rc" >> chain.log; break', 'echo "[$(date \'+%F %T\')] 멈춤 $n rc=$rc" >> chain.log; continue'),
    ("성공 뒤 tmp_ 안 지움", 'rm -rf "./tmp_$n"', ":"),
    ("done.txt RC 0 고정", 'echo "RC=$rc WALL_S=$(( $(date +%s) - T0 ))" > done.txt', 'echo "RC=0 WALL_S=$(( $(date +%s) - T0 ))" > done.txt'),
    ("끝 코드 0 고정", "\nexit $rc", "\nexit 0"),
    # ok_out (카드 R1 · 파이썬 r1_check 와 같은 규칙)
    ("R1: NOT achieved 안 봄", '"$1" && ! grep -aq "convergence NOT achieved" "$1" && grep -aq "convergence has been achieved" "$1" || return 1',
     '"$1" && grep -aq "convergence has been achieved" "$1" || return 1'),
    ("R1: JOB DONE 안 봄", '[ -s "$1" ] && grep -aq "JOB DONE" "$1" && ! grep -aq', '[ -s "$1" ] && ! grep -aq'),
    ("R1: 수렴 줄 안 봄", '"convergence NOT achieved" "$1" && grep -aq "convergence has been achieved" "$1" || return 1',
     '"convergence NOT achieved" "$1" || return 1'),
    ("R1: bfgs converged 안 봄", 'relax|vc-relax) grep -aq "bfgs converged" "$1" && ! grep -aq', 'relax|vc-relax) ! grep -aq'),
    ("R1: 최대 스텝 안 봄", '"bfgs converged" "$1" && ! grep -aq "maximum number of steps has been reached" "$1" || return 1;; esac',
     '"bfgs converged" "$1" || return 1;; esac'),
    ("R1: relax 를 scf 규칙으로", "  case $2 in relax|vc-relax) grep -aq \"bfgs converged\"", "  case $2 in vc-relax) grep -aq \"bfgs converged\""),
    ("calc_of: 계산 종류 못 읽음 (scf 로 떨어짐)", 'c=$(grep -aoE "calculation *= *\'[a-z-]+\'" "$1" | head -1', 'c=$(grep -aoE "calculation *= *\'[A-Z]+\'" "$1" | head -1'),
    ("why_bad: bfgs 까닭 빼기", 'grep -aq "bfgs converged" "$1" || w="$w · bfgs converged 없음"', "true"),
]

M_WATCH = [
    ("cutu: 반쪽 글자 안 뺌", 'cutu() { cut -c1-"$1" | LC_ALL=C sed -E ', 'cutu() { cut -c1-"$1"; : | LC_ALL=C sed -E '),
    ("ok_out: NOT achieved 안 봄", '"$1" && ! grep -aq "convergence NOT achieved" "$1" && grep -aq "convergence has been achieved" "$1" || return 1',
     '"$1" && grep -aq "convergence has been achieved" "$1" || return 1'),
    ("ok_out: JOB DONE 안 봄", '[ -s "$1" ] && grep -aq "JOB DONE" "$1" && ! grep -aq', '[ -s "$1" ] && ! grep -aq'),
    ("ok_out: bfgs converged 안 봄", 'relax|vc-relax) grep -aq "bfgs converged" "$1" && ! grep -aq', 'relax|vc-relax) ! grep -aq'),
    ("ok_out: 최대 스텝 안 봄", '"bfgs converged" "$1" && ! grep -aq "maximum number of steps has been reached" "$1" || return 1;; esac',
     '"bfgs converged" "$1" || return 1;; esac'),
    ("relax_bad: scf 도 이완으로", "  case $2 in relax|vc-relax) ;; *) return 1;; esac", "  case $2 in *) ;; esac"),
    ("relax_bad: 최대 스텝 안 봄", '  grep -aq "maximum number of steps has been reached" "$1" && return 0\n', "\n"),
    ("relax_bad: bfgs 없음 안 봄", '  grep -aq "JOB DONE" "$1" && ! grep -aq "bfgs converged" "$1"\n}', "  false\n}"),
    ("힘: 크기 최대 → 최소", "if (n2 > mn) mn = n2", "if (n2 < mn) mn = n2"),
    ("힘: 성분 절대값 빼기 (z)", "if (ab(fz) > mc) mc = ab(fz)", "if (fz > mc) mc = fz"),
    ("힘: 원자 줄 수 대조 끄기", '(nat == "" || k == nat + 0)', '(nat == "" || k > 0)'),
    ("힘: 기여 블록도 셈", "else if (st || $0 ~ /[^ \\t]/) inb = 2 }", "else if (st || $0 ~ /[^ \\t]/) inb = 1 }"),
    ("힘: 블록마다 줄 수 안 지움", "inb = 1; st = 0; k = 0; mn = 0; mc = 0; next }", "inb = 1; st = 0; mn = 0; mc = 0; next }"),
    ("힘: 블록마다 최대 안 지움", "inb = 1; st = 0; k = 0; mn = 0; mc = 0; next }", "inb = 1; st = 0; k = 0; next }"),
    ("힘: 단위 Ry/Bohr → eV/Å 두 배", 'printf "%.4f · %.4f", N * 25.71104309541616,', 'printf "%.4f · %.4f", N * 51.42208619083232,'),
    ("문턱: 기본 1.0d-3 → 1.0d-4", 'awk -v x="${x:-1.0d-3}"', 'awk -v x="${x:-1.0d-4}"'),
    ("문턱: d 지수 안 읽음", 'BEGIN { gsub(/[dD]/, "e", x); printf "%.4f"', 'BEGIN { printf "%.4f"'),
    ("stress: 6 칸 검사 끄기", "{ if (NF != 6) good = 0; if (NR == s + 3) z = $6 }", "{ if (NR == s + 3) z = $6 }"),
    ("stress: σzz 줄 3 → 1", "{ if (NF != 6) good = 0; if (NR == s + 3) z = $6 }", "{ if (NF != 6) good = 0; if (NR == s + 1) z = $6 }"),
    ("stress: P 칸 바꾸기", "{ s = NR; p = $NF; z = \"\"; good = 1; next }", "{ s = NR; p = $(NF-1); z = \"\"; good = 1; next }"),
    ("stress: 블록마다 good 안 되돌림", "{ s = NR; p = $NF; z = \"\"; good = 1; next }", "{ s = NR; p = $NF; z = \"\"; next }"),
    ("단계: 이완 미수렴 안 봄", 'elif relax_bad "$n.out" "$(calc_of "$f")"; then m="미수렴"', 'elif false; then m="미수렴"'),
    ("단계: SCF 미수렴 안 봄", 'elif grep -aq "convergence NOT achieved" "$n.out"; then m="미수렴"', 'elif false; then m="미수렴"'),
    ("이완 줄: relax 빼기", "      vc-relax|relax)\n", "      vc-relax)\n"),
    ("이완 줄: 부피를 relax 에도", '[ "$calc" = vc-relax ] && v=" · V', 'true && v=" · V'),
    ("이완 줄: BFGS 스텝 처음 값", "bs=$(grep -a 'number of bfgs steps' \"$o\" | tail -1", "bs=$(grep -a 'number of bfgs steps' \"$o\" | head -1"),
    ("이완 줄: E 처음 값", "e1=$(grep -a '^!' \"$o\" | tail -1", "e1=$(grep -a '^!' \"$o\" | head -1"),
    ("쌍극자 줄 끄기", 'if grep -aqiE "dipfield *= *\\.true\\." "$cur.in"; then', "if false; then"),
    ("bfgs 줄 끄기", '        if grep -aq "bfgs converged" "$o"; then', "        if false; then"),
    ("R0 줄 끄기", "  if [ -s r0_gate.txt ]; then", "  if false; then"),
    ("R0 문턱 안 읽음", "r0lim=$(sed -nE 's/.*LIMIT_GB=([0-9]+(\\.[0-9]+)?).*/\\1/p' r0_gate.txt | head -1)", 'r0lim=""'),
    ("GPU 경고 뒤집기", "'BEGIN{exit !(m/1024 > l)}'", "'BEGIN{exit !(m/1024 < l)}'"),
    ("GPU 경고: R0 없음도 비교", '[ -n "$r0lim" ] && awk -v m="$mx"', 'true && awk -v m="$mx"'),
    ("경고: 줄 자르기 빼기", "| head -3 | cutu 110 | sed 's/^/⚠ 경고 /'", "| head -3 | sed 's/^/⚠ 경고 /'"),
    ("경고: bfgs 없음 경고 끄기", "  for n in $nobfgs; do grep -aq", "  for n in; do grep -aq"),
    ("멈춤 줄 끄기", '[ -s STOPPED.txt ] && echo "⚠ 멈춤', 'false && echo "⚠ 멈춤'),
    ("판정 gates 끄기", 'elif [ "${VERDICT:-}" = gates ]; then', "elif false; then"),
    ("판정: 단계 모두 통과로", 'elif ok_out "$n.out" "$(calc_of "$f")"; then k=$((k+1))', "elif true; then k=$((k+1))"),
    ("판정: 안 돎을 걸림으로", 'if [ ! -s "$n.out" ]; then nol="$nol $n"', 'if false; then nol="$nol $n"'),
    ("판정: ✅ 늘", '$([ "$k" = "$kt" ] && echo " ✅")', '$([ "$k" -ge 0 ] && echo " ✅")'),
    ("판정: R0 결과 빼기", '$([ -s r0_gate.txt ] && echo " · R0 $(sed -nE \'s/.*RESULT=([^ ]+).*/\\1/p\' r0_gate.txt)")', ""),
]
HAND = {"py": M_PY, "runner": M_RUNNER, "watch": M_WATCH}

_NEG = {ast.Lt: ">=", ast.LtE: ">", ast.Gt: "<=", ast.GtE: "<", ast.Eq: "!=", ast.NotEq: "==",
        ast.In: "not in", ast.NotIn: "in", ast.Is: "is not", ast.IsNot: "is"}


def _starts(b: bytes) -> list:
    st = [0]
    for i, ch in enumerate(b):
        if ch == 10:
            st.append(i + 1)
    return st


def auto_mutants(src: str, funcs=NEW_FUNCS) -> list:
    """ast 연산자 변이 — funcs 안의 노드만 · 메시지 (SKIP_CALLS 인자 · f-글) 는 빼고 → [(이름, (바이트 시작, 끝), 새 글)].
    ast 의 col_offset 은 UTF-8 바이트라 바이트 위에서 자른다 (한글 줄)."""
    b = src.encode("utf-8")
    st = _starts(b)
    tree = ast.parse(src)
    par = {}
    for n in ast.walk(tree):
        for c in ast.iter_child_nodes(n):
            par[c] = n

    def span(n):
        return st[n.lineno - 1] + n.col_offset, st[n.end_lineno - 1] + n.end_col_offset

    def seg(n):
        a, z = span(n)
        return b[a:z].decode("utf-8")

    def quiet(n):     # 메시지 안 (f-글 · print · 예외 인자) 이면 참
        p = par.get(n)
        while p is not None:
            if isinstance(p, ast.JoinedStr):
                return True
            if isinstance(p, ast.Call) and isinstance(p.func, ast.Name) and p.func.id in SKIP_CALLS:
                return True
            p = par.get(p)
        return False

    def is_test_of(n, kinds):
        p = par.get(n)
        return isinstance(p, kinds) and getattr(p, "test", None) is n

    out = []
    tops = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in funcs]
    for fn in tops:
        for n in ast.walk(fn):
            if quiet(n):
                continue
            where = f"{fn.name}:{getattr(n, 'lineno', 0)}"
            if isinstance(n, ast.If):
                if any(isinstance(s, ast.Raise) for s in n.body):
                    out.append((f"guard {where} if {seg(n.test)[:60]}", span(n.test), "False"))
                else:
                    out.append((f"neg {where} if {seg(n.test)[:60]}", span(n.test), f"not ({seg(n.test)})"))
            elif isinstance(n, ast.IfExp):
                out.append((f"neg {where} ifexp {seg(n.test)[:60]}", span(n.test), f"(not ({seg(n.test)}))"))
            elif isinstance(n, ast.Compare) and not is_test_of(n, (ast.If, ast.IfExp, ast.While)):
                if len(n.ops) == 1 and type(n.ops[0]) in _NEG:
                    out.append((f"cmp {where} {seg(n)[:60]}", span(n), f"({seg(n.left)} {_NEG[type(n.ops[0])]} {seg(n.comparators[0])})"))
                else:
                    out.append((f"cmp {where} {seg(n)[:60]}", span(n), f"(not ({seg(n)}))"))
            elif isinstance(n, ast.BoolOp):
                j = " or " if isinstance(n.op, ast.And) else " and "
                out.append((f"bool {where} {seg(n)[:60]}", span(n), "(" + j.join(f"({seg(v)})" for v in n.values) + ")"))
            elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not) and not is_test_of(n, (ast.If, ast.IfExp, ast.While)):
                out.append((f"not {where} {seg(n)[:60]}", span(n), f"({seg(n.operand)})"))
            elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("min", "max"):
                out.append((f"minmax {where} {seg(n)[:60]}", span(n.func), "max" if n.func.id == "min" else "min"))
            elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "abs" and len(n.args) == 1:
                out.append((f"abs {where} {seg(n)[:60]}", span(n), f"({seg(n.args[0])})"))
            elif (isinstance(n, ast.Subscript) and isinstance(n.slice, ast.UnaryOp) and isinstance(n.slice.op, ast.USub)
                  and isinstance(n.slice.operand, ast.Constant) and n.slice.operand.value == 1):
                out.append((f"last {where} {seg(n)[:60]}", span(n.slice), "0"))
            if isinstance(n, ast.Compare):
                for c in (n.left, *n.comparators):
                    if (isinstance(c, ast.Constant) and type(c.value) in (int, float) and c.value not in (0, 1)):
                        out.append((f"thr {where} {seg(n)[:60]}", span(c), repr(c.value * 10)))
    return out


def apply_auto(src: str, m) -> str:
    _, (a, z), new = m
    b = src.encode("utf-8")
    return (b[:a] + new.encode("utf-8") + b[z:]).decode("utf-8")


def problems(src: str, muts, kind: str) -> list:
    """손 변이 정적 검사 — 대상이 정확히 한 번 · 바꾼 소스 문법 (py = ast · bash = bash -n) → [(이름, 이유)]."""
    bad = []
    for name, old, new in muts:
        n = src.count(old)
        if n != 1:
            bad.append((name, f"대상 문자열 {n} 곳"))
            continue
        if old == new:
            bad.append((name, "old = new (안 바뀐다)"))
            continue
        why = syntax_error(src.replace(old, new), kind)
        if why:
            bad.append((name, why))
    return bad


def syntax_error(text: str, kind: str) -> str:
    if kind == "py":
        try:
            ast.parse(text)
        except SyntaxError as e:
            return f"문법 오류 {e.msg} (줄 {e.lineno})"
        return ""
    r = subprocess.run(["bash", "-n"], input=text, capture_output=True, text=True)
    return "" if r.returncode == 0 else "bash -n: " + (r.stderr.strip().splitlines() or ["?"])[-1][:120]


def mutants(target: str) -> list:
    """[(번호, 대상, 이름, 바꾼 소스)] — 손 목록 다음 자동 목록 (py 만)."""
    src = (ROOT / FILES[target]).read_text(encoding="utf-8")
    out = [(target, f"손 {name}", src.replace(old, new)) for name, old, new in HAND[target]]
    if target == "py":
        out += [(target, f"자동 {m[0]}", apply_auto(src, m)) for m in auto_mutants(src)]
    return out


# ── 시험 (임시 나무 안에서) ──
def make_tree(target=None, text=None) -> Path:
    t = Path(tempfile.mkdtemp(prefix="gbrlx_mut_"))
    for rel in COPY:
        (t / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, t / rel)
    if target:
        (t / FILES[target]).write_text(text, encoding="utf-8")
    (t / "db").symlink_to(ROOT / "db")
    return t


def gold_commands(gold=GOLD) -> list:
    """봉인 입력 폴더마다 prepare --relax 인자 — manifest 에서 (모르는 인자가 봉인에 있으면 ValueError: 재현 명령을 짐작하지 않는다)."""
    sys.path.insert(0, str(HERE))
    import gb_rigid_separation as g     # 원본 (변이 안 된 판) 의 REDUCE_T 로 반 이동 키를 되찾는다
    cmds = []
    for d in sorted((ROOT / gold).iterdir()):
        mf = d / "manifest.json"
        if not mf.is_file():
            continue
        m = json.loads(mf.read_text(encoding="utf-8"))
        if any(s["calc"] != "relax" for s in m["states"]) or not m["settings"]["nstep"].startswith("카드에 없음"):
            raise ValueError(f"{d.name}: 강체 점 · nstep 이 든 봉인 — 재현 명령을 모른다 (이 도구에 인자를 더한다)")
        a = ["--src", m["source_path"], "--name", m["name"], "--source_repo", m["source_repo"], "--boundary", m["boundary"]]
        if m.get("gb_type") is not None:
            a += ["--gb_type", m["gb_type"]]
        if m.get("ref_wad_xie_J_m2") is not None:
            a += ["--ref_wad", repr(m["ref_wad_xie_J_m2"])]
        if m.get("reduction"):
            key = [k for k, v in g.REDUCE_T.items() if list(v) == m["reduction"]["translation_frac"]]
            if len(key) != 1:
                raise ValueError(f"{d.name}: 반 이동 {m['reduction']['translation_frac']} 의 키를 모른다")
            a += ["--reduce", key[0]]
        if m.get("control"):
            a += ["--control_ref", m["control"]["ref_dir"]]
        if (m.get("g2") or {}).get("path"):
            a += ["--g2_borrow", m["g2"]["path"]]
        cmds.append((d.name, a))
    if not cmds:
        raise ValueError(f"{gold}: 봉인 폴더가 없다")
    return cmds


def same_tree(a: Path, b: Path) -> list:
    """두 폴더의 파일 이름 · 바이트 대조 → 다른 것 목록 (빈 목록 = 같음)."""
    fa = {p.name for p in a.iterdir() if p.is_file()}
    fb = {p.name for p in b.iterdir() if p.is_file()} if b.is_dir() else set()
    diff = [f"없음 {x}" for x in sorted(fa - fb)] + [f"더 있음 {x}" for x in sorted(fb - fa)]
    diff += [f"바이트 {x}" for x in sorted(fa & fb) if (a / x).read_bytes() != (b / x).read_bytes()]
    return diff


_GOLD_CMDS = {}


def t_golden(tree: Path, py=sys.executable, cmds=None, gold=GOLD):
    """봉인 입력 재현 — 나무의 도구로 세 폴더를 다시 만들어 저장소 봉인과 바이트 대조."""
    if cmds is None:
        if gold not in _GOLD_CMDS:
            _GOLD_CMDS[gold] = gold_commands(gold)
        cmds = _GOLD_CMDS[gold]
    for name, a in cmds:
        out = tree / "_gold" / name
        r = subprocess.run([py, str(tree / FILES["py"]), "prepare", "--relax", *a, "--out", str(out)], cwd=tree,
                           capture_output=True, text=True, timeout=TIMEOUT)
        if r.returncode != 0:
            return False, f"재현 {name} rc={r.returncode} {(r.stderr.strip().splitlines() or [''])[-1][:100]}"
        d = same_tree(ROOT / gold / name, out)
        if d:
            return False, f"재현 {name} 다름 {d[:3]}"
    return True, f"재현 {len(cmds)} 폴더 같음"


def _counts(text: str, pats) -> tuple:
    """출력에서 'N/M' 줄들 → (모두 같음, 요약). 줄이 하나라도 없으면 거짓 (crash)."""
    got = []
    for p in pats:
        m = re.search(p + r" (\d+)/(\d+)", text)
        if not m:
            return False, f"'{p} N/M' 줄 없음"
        got.append((int(m.group(1)), int(m.group(2))))
    return all(a == z for a, z in got), " · ".join(f"{p} {a}/{z}" for p, (a, z) in zip(pats, got))


def _first_fail(text: str) -> str:
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith(("✗", "FAIL", "Traceback")) or " ✗ " in s:
            return s[:120]
    return ""


def run_cmd(argv, cwd, pats, env=None) -> tuple:
    try:
        r = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=TIMEOUT, env=env)
    except subprocess.TimeoutExpired:
        return False, f"시간 초과 {TIMEOUT} s"
    ok, summ = _counts(r.stdout, pats)
    if ok and r.returncode == 0:
        return True, summ
    tail = _first_fail(r.stdout) or (r.stderr.strip().splitlines() or [""])[-1][:120]
    return False, f"{summ} rc={r.returncode} {tail}"


def tests_for(target: str, py2=None) -> list:
    """대상마다 시험 차례 — [(이름, 함수(나무) → (통과, 글))]."""
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    pyt = ("파이썬 selftest", lambda t: run_cmd([sys.executable, str(t / FILES["py"]), "--selftest"], t, ("selftest", "selftest_relax"), env))
    gold = ("봉인 재현", lambda t: t_golden(t))
    rt = ("실행기 시험", lambda t: run_cmd(["bash", str(t / "tools/wad/test_run_gb_relax_ibb.sh")], t, ("시험",), env))
    wt = ("감시 selftest", lambda t: run_cmd(["bash", str(t / FILES["watch"]), "--selftest"], t, ("selftest",), env))
    seq = {"py": [pyt, gold, rt], "runner": [rt], "watch": [wt, rt]}[target]
    if target == "py" and py2:
        seq.append(("파이썬 selftest (--py2 · D3)", lambda t: run_cmd([py2, str(t / FILES["py"]), "--selftest"], t, ("selftest", "selftest_relax"), env)))
    return seq


def run_one(i, target, name, text, py2=None):
    tree = make_tree(target, text)
    try:
        why = syntax_error(text, "py" if target == "py" else "bash")
        if why:
            return i, target, name, True, "문법", why
        for tname, fn in tests_for(target, py2):
            ok, msg = fn(tree)
            if not ok:
                return i, target, name, True, tname, msg
        return i, target, name, False, "", "모든 시험 초록"
    finally:
        shutil.rmtree(tree, ignore_errors=True)


def _selftest() -> int:
    ok = [0, 0]

    def chk(c, m):
        ok[0] += 1
        ok[1] += bool(c)
        print(("  ✓ " if c else "  ✗ ") + m)
    srcs = {k: (ROOT / v).read_text(encoding="utf-8") for k, v in FILES.items()}
    for k, muts in HAND.items():
        kind = "py" if k == "py" else "bash"
        pr = problems(srcs[k], muts, kind)
        chk(pr == [], f"[양성] {k} 손 변이 {len(muts)} 개 — 대상이 정확히 한 번 · 바꾼 소스 문법 맞음 {pr[:3]}")
        chk(len({n for n, _, _ in muts}) == len(muts), f"[양성] {k} 손 변이 이름이 겹치지 않는다")
    am = auto_mutants(srcs["py"])
    tree = ast.parse(srcs["py"])
    rng = {n.name: (n.lineno, n.end_lineno) for n in tree.body if isinstance(n, ast.FunctionDef)}
    chk(set(NEW_FUNCS) <= set(rng), f"[양성] NEW_FUNCS 가 모두 도구에 있다 {sorted(set(NEW_FUNCS) - set(rng))}")
    chk(len(am) > 100, f"[양성] 자동 변이 {len(am)} 개 (> 100)")
    bad_c = [m[0] for m in am if syntax_error(apply_auto(srcs["py"], m), "py")]
    chk(not bad_c, f"[양성] 자동 변이마다 문법 맞음 {bad_c[:3]}")
    chk(all(apply_auto(srcs["py"], m) != srcs["py"] for m in am), "[양성] 자동 변이마다 실제로 바뀐다")
    st = _starts(srcs["py"].encode("utf-8"))
    lines_of = [srcs["py"].encode("utf-8")[:m[1][0]].count(b"\n") + 1 for m in am]
    inside = all(any(a <= ln <= z for f, (a, z) in rng.items() if f in NEW_FUNCS) for ln in lines_of)
    chk(inside and len(st) > 1, "[양성] 자동 변이가 NEW_FUNCS 안에만 (selftest · 1 단계 함수는 안 건드림)")
    kinds = sorted({m[0].split()[0] for m in am})
    chk(set(kinds) >= {"guard", "neg", "cmp", "bool", "not", "minmax", "last", "abs", "thr"}, f"[양성] 자동 변이 종류 {kinds}")
    # 음성 — 낡은 대상 · 겹친 대상 · 문법 깨짐 (py · bash)
    chk(problems(srcs["py"], [("없음", "if 이런_줄은_없다:", "if False:")], "py")[0][1] == "대상 문자열 0 곳", "[음성] 없는 대상을 잡는다 (낡은 변이)")
    chk("곳" in problems(srcs["runner"], [("두 번", "\n", "\n ")], "bash")[0][1], "[음성] 여러 번 있는 대상을 잡는다 (어느 줄을 끄는지 모름)")
    chk("문법" in problems(srcs["py"], [("문법", M_PY[0][1], M_PY[0][1] + " (")], "py")[0][1], "[음성] py 문법이 깨지는 변이를 잡는다")
    chk("bash -n" in problems(srcs["runner"], [("bash 문법", "if [ -s running.txt ]; then", "if [ -s running.txt ]; then (")], "bash")[0][1],
        "[음성] bash 문법이 깨지는 변이를 잡는다 (가짜 빨강)")
    chk(problems(srcs["watch"], [("같음", M_WATCH[0][1], M_WATCH[0][1])], "bash")[0][1].startswith("old = new"), "[음성] 안 바뀌는 변이를 잡는다")
    toy = ('def f(x, y):\n    """글"""\n    if x > 2:\n        raise ValueError(f"x {x > 2}")\n    if not y:\n        return min(x, 3)\n'
           '    print(x == 1)\n    return abs(x) and y[-1] == 5\n\n\ndef g(x):\n    return x < 4\n')
    tm = auto_mutants(toy, ("f",))
    tk = sorted(m[0].split()[0] for m in tm)
    chk(tk == ["abs", "bool", "cmp", "guard", "last", "minmax", "neg", "thr", "thr"], f"[음성] 장난감: 종류 {tk} (g · print · f-글 · 예외 인자는 빠짐)")
    chk(not any(":12" in m[0] or "print" in m[0] for m in tm), "[음성] 장난감: 대상 밖 함수 g · print 인자는 안 바꾼다")
    tg = [m for m in tm if m[0].startswith("guard")][0]
    chk("if False:" in apply_auto(toy, tg) and 'raise ValueError(f"x {x > 2}")' in apply_auto(toy, tg), "[음성] 장난감: guard 는 if 만 끄고 메시지는 그대로")
    hang = "def f(x):\n    if x == '한글 줄' and x > 2:\n        return 1\n"
    hb = [m for m in auto_mutants(hang, ("f",)) if m[0].startswith("bool")][0]
    chk(apply_auto(hang, hb) == "def f(x):\n    if ((x == '한글 줄') or (x > 2)):\n        return 1\n", "[음성] 한글 줄의 바이트 위치를 맞게 자른다")
    # 결과 읽기 · 재현 대조
    chk(_counts("selftest 3/4\nselftest_relax 5/5", ("selftest", "selftest_relax"))[0] is False, "[음성] 'N/M' 하나라도 다르면 빨강")
    chk(_counts("selftest 4/4", ("selftest", "selftest_relax"))[0] is False, "[음성] 'N/M' 줄이 없으면 빨강 (crash)")
    chk(_counts("selftest 4/4\nselftest_relax 5/5", ("selftest", "selftest_relax"))[0] is True, "[양성] 'N/M' 이 다 같으면 초록")
    t = make_tree()
    try:
        r = run_cmd(["bash", "-c", "echo '시험 3/3'; exit 1"], t, ("시험",))
        chk(r[0] is False, f"[음성] N/N 이어도 끝 코드 ≠ 0 이면 빨강 ({r[1]})")
        ok_g, msg = t_golden(t)
        chk(ok_g, f"[양성] 원본 도구로 봉인 입력 재현 ({msg})")
        gd = sorted((t / "_gold").iterdir())[0]
        f0 = gd / "R0.txt"
        f0.write_bytes(f0.read_bytes() + b" ")
        chk(same_tree(ROOT / GOLD / gd.name, gd) == ["바이트 R0.txt"], "[음성] 재현 대조가 한 바이트를 잡는다")
        (gd / "x.in").write_text("x")
        chk("더 있음 x.in" in same_tree(ROOT / GOLD / gd.name, gd), "[음성] 재현 대조가 더 생긴 파일을 잡는다")
        (gd / "manifest.json").unlink()
        chk("없음 manifest.json" in same_tree(ROOT / GOLD / gd.name, gd), "[음성] 재현 대조가 빠진 파일을 잡는다")
        cm = gold_commands()
        bad = [(n, [x if x != "0.28" else "0.29" for x in a]) for n, a in cm]
        chk(t_golden(t, cmds=bad)[0] is False, "[음성] 인자 하나 (ref_wad) 가 다르면 재현 빨강")
        chk(any("--reduce" in a for _, a in cm) and any("--control_ref" in a for _, a in cm), "[양성] 재현 명령이 --reduce · --control_ref 를 manifest 에서 되찾는다")
    finally:
        shutil.rmtree(t, ignore_errors=True)
    print(f"selftest {ok[1]}/{ok[0]}")
    return 0 if ok[0] == ok[1] else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("-j", type=int, default=4)
    ap.add_argument("--target", choices=sorted(FILES), nargs="*")
    ap.add_argument("--only", type=int, nargs="*")
    ap.add_argument("--py2", help="두 번째 python (simple-dftd3 · numpy 가 있는 판) — 파이썬 변이에 D3 실제 호출 시험을 더한다")
    a = ap.parse_args()
    if a.selftest:
        return _selftest()
    targets = a.target or ["py", "runner", "watch"]
    for k in targets:
        kind = "py" if k == "py" else "bash"
        pr = problems((ROOT / FILES[k]).read_text(encoding="utf-8"), HAND[k], kind)
        if pr:
            print(f"⛔ {k} 손 변이 목록이 파일과 맞지 않는다 — 돌리지 않는다:", pr)
            return 2
    allm = [m for k in targets for m in mutants(k)]
    todo = [(i, *m) for i, m in enumerate(allm) if not a.only or i in a.only]
    if a.list:
        from collections import Counter
        c = Counter((m[1], m[2].split()[0] + (" " + m[2].split()[1] if m[2].startswith("자동") else "")) for m in todo)
        for (tg, kd), n in sorted(c.items()):
            print(f"  {tg:6s} {kd:12s} {n}")
        for i, tg, name, _ in todo:
            print(f"  #{i:03d} {tg} {name}")
        print(f"변이 {len(todo)} 개")
        return 0
    if not a.py2 and "py" in targets:
        print("ℹ --py2 없음 — D3 실제 호출 시험은 빠진다 (파이썬 변이)")
    red, green = 0, []
    with cf.ThreadPoolExecutor(max_workers=max(1, a.j)) as ex:
        futs = [ex.submit(run_one, i, tg, name, text, a.py2) for i, tg, name, text in todo]
        for f in cf.as_completed(futs):
            i, tg, name, hit, tname, msg = f.result()
            red += hit
            if not hit:
                green.append((i, tg, name))
            print(f"  #{i:03d} {'빨강' if hit else '⛔초록'} [{tg}] {name}{(' ← ' + tname + ' · ' + msg[:110]) if hit else ''}", flush=True)
    print("초록으로 남은 변이:" if green else "초록으로 남은 변이 없음")
    for i, tg, name in sorted(green):
        print(f"  #{i:03d} [{tg}] {name}")
    print(f"깨기 {red}/{len(todo)} 빨강 ({' · '.join(targets)})")
    return 0 if red == len(todo) else 1


if __name__ == "__main__":
    sys.exit(main())
