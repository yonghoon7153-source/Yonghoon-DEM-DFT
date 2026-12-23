#!/usr/bin/env python3
"""gb_relax_mutations.py — 입계 2 단계 이완 길 (DEM 요청 03 갈래 A · 개정 3 · 개정 5 · θ 개정 1 B) 의 깨기 (변이) 시험 — 검사 한 줄씩 끄거나 뒤집고 시험이 빨개지는지 본다.

  대상 셋:
    py     tools/wad/gb_rigid_separation.py 의 이완 길 (prepare --relax · read --relax · 입력 꼴 load_structure · 새 상수 · CLI) +
           개정 5 · θ 개정 1 B 새 길 (강체 점 δ 8 · 10 · QE 대칭 기대 · verified-carry · 다시 돌리기 · stress SCF · c 두 점 · r0-fill · 판독 R2 · R4 · 대조 쌍)
    runner tools/wad/run_gb_relax_ibb.sbatch (가드 · 봉인 · 장 수 · R0 · 런타임 · 단계 고리 · 이어 돌리기)
    watch  tools/electronic/watch_qe_chain_ibb.sh 의 이완 줄 (힘 · stress · 쌍극자 · R0 · VERDICT=gates · 줄 자르기)

  python3 tools/wad/gb_relax_mutations.py --selftest              # 정적 검사 + 음성 (몇 초) — 손 변이 대상이 정확히 한 번 · 바꾼 소스 문법 (ast · bash -n) ·
                                                                  #   자동 변이가 새 함수 안에만 · 메시지는 안 건드림 · 재현 대조가 한 바이트를 잡는지 · 결과 읽기
  python3 tools/wad/gb_relax_mutations.py --list [--target py]    # 변이 목록 (종류별 수) — 돌리지 않는다
  python3 tools/wad/gb_relax_mutations.py [-j 4] [--target py|runner|watch] [--only 번호 …] [--py2 <다른 python>]
                                                                  # 변이 전부 → '깨기 N/N 빨강' + 초록으로 남은 것 목록

변이마다 임시 나무 (TMPDIR 아래) 에 다섯 파일 (대상 셋 · test_run_gb_relax_ibb.sh · tools/lib/qe_gpu_runtime.sh) 을 옮기고 db 는 저장소 db 로
링크한 뒤 대상 하나만 바꿔 그 대상의 시험을 차례로 돌리고 처음 빨강에서 멈춘다 (시험의 TMPDIR = 그 나무 안 .tmp — 변이가 끝나면 나무와 같이 지운다 ·
2026-12-16: selftest 가 남기는 임시 폴더 (돌 때마다 다섯 · ≈ 8 MB) 가 바깥 TMPDIR 에 쌓여 전수 변이 한 번에 수 GB 를 채웠다):
  py     → gb_rigid_separation.py --selftest (이 python · 'selftest · selftest_relax · selftest_relax5' 세 줄이 다 N/N) → 봉인 입력 재현
           (db/inputs/dem_req03_gb_relax_2026_12_08 세 폴더 · 바이트 대조 · 명령 인자는 각 폴더 manifest 에서 · r0-fill 이 채운 R0.txt 의 NGPU 줄
           (표지 'r0-fill:') 은 장 수 · 'PER_CARD_GB=' 머리만 보고 SHA256SUMS 의 R0.txt 줄은 건너뛴다 — 다른 줄 · 파일은 바이트로)
           → test_run_gb_relax_ibb.sh → --py2 를 주면 그 python 으로 --selftest (simple-dftd3 실제 호출)
  runner → test_run_gb_relax_ibb.sh
  watch  → watch_qe_chain_ibb.sh --selftest → test_run_gb_relax_ibb.sh (실행기 ↔ 감시 R1 맞대기)
빨강 = 시험 하나라도 'N/N' 이 아님 · 끝 코드 ≠ 0 · 시간 초과 (crash 포함). 줄마다 어느 시험이 빨갛게 했는지와 처음 실패 줄을 찍는다.
변이 전에 변이 없는 나무로 같은 시험 차례를 한 번 돌린다 — 초록이 아니면 '⛔ 변이 없는 기준이 초록이 아니다' 로 끝 코드 2 (2026-12-16:
root 계정에서는 실행기 시험이 pseudo_local 읽기 전용 검사에 걸려 107/312 — 모든 변이가 가짜 빨강이 된다 · root 면
'setpriv --bounding-set -dac_override,-dac_read_search,-fowner python3 tools/wad/gb_relax_mutations.py …' 로 돌린다).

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

알려진 초록 (2026-12-09 판 · 892 개 중 17 · 875 빨강 · 판정은 만든 쪽 (Claude) 것 — 사람이 다시 본다) — 새 초록이 나오면 이 목록과 이름으로
대조한다 (번호는 판마다 바뀐다):
  같은 뜻 (12) — thr load_structure occu 1e-9 · thr _frac_inplane det 1e-12 · thr _inv3 det 1e-12 (엡실론 자체 · 실제 입력은 1 · 0 이거나
    행렬식 ~10³ Å³ 로 뚜렷이 다르다) · thr prepare_cscan 면내 · c 기울기 1e-9 넷 (a_z · b_z · c_x · c_y — 입력은 소수 10 자리라 0 이거나
    1e-8 보다 뚜렷이 크다 · 음수 기울기 시험이 abs 넷을 잡는다) · bool _force_blocks 'started or ln.strip()' · bool _positions_after
    'not rows and not ln.strip()' (QE 줄 꼴 — 원자 줄 뒤 빈 줄 다음엔 머리 줄 · 'End final coordinates' 가 온다) · minmax dip_region
    min(clear) (가운데 배치라 두 틈 차 ≤ 1.5e-5·c — 문턱 ± 그 띠 밖에선 같다) · abs reduce_by_translation |Δz| (짝이 서로라 두 방향을 다 본다) ·
    bool prepare_relax '0.0 in s1 and OPEN_DELTA_A in s1' (1 단계 기준에서 δ 0 · δ 10 은 같이 들어간다 — 하나가 없으면 앞에서 거부)
  도달 못 함 · 지킴 줄 (5) — reduce_by_translation: '두 번 옮겨 제자리' (2t ≡ 0 이라 거리표가 대칭 → 1:1 최근접 짝은 동률에서
    낮은 번호를 고르므로 길이 3 이상 순환이 없다 · 부동소수 끝자리 동률만 예외) · 'best is None' (자기 자신이 늘 후보) ·
    '새 넓이 반' guard · abs (기저 식이 반을 만든다) · minmax dip_region '구간 안 핵' (틈 검사가 먼저 잡는다)
  (2026-12-08 판의 'last read_relax g2m["tags"][-1]' 은 없어졌다 — G2 가 두 꼬리표를 풀어 쓴다 · 자기 대조 · 지킴 줄 (prepare_relax ·
   prepare_rerun · prepare_cscan · prepare_stress) 은 시험이 함수를 잠시 바꿔 끼우거나 manifest 를 손으로 고쳐 실제로 막는지 본다)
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
COPY = (*FILES.values(), "tools/wad/test_run_gb_relax_ibb.sh", "tools/lib/qe_gpu_runtime.sh",
        "tools/wad/test_gb_second_rerun_read.py", "tools/wad/gb_relax_rerun2.py", "tools/wad/gb_relax_parent_proofs.py")   # 두 번째 다시 돌리기 판독 (개정 7)
GOLD = "db/inputs/dem_req03_gb_relax_2026_12_08"
TIMEOUT = 600
# 이완 길 (개정 3) 에서 새로 쓰거나 바꾼 함수 — 자동 변이는 이 안에서만 (1 단계 강체 길 · 시험 함수는 빼고)
NEW_FUNCS = ("load_structure", "_frac_inplane", "_min_image", "reduce_by_translation", "ps_bonds_check", "dip_region",
             "write_relax_input", "strip_to_rigid", "_rel", "r0_lines", "prepare_relax", "_force_blocks", "_positions_after",
             "parse_relax_out", "_input_geom", "d3_geoms", "_rmsd", "_check_sums", "_gpumem_peaks", "_r0_state", "r1_check",
             "_jm2", "read_relax", "write_relax_summary_csv",
             # 개정 5 · θ 개정 1 B (2026-12-09) — QE 대칭 기대 · verified-carry · 다시 돌리기 · stress · c 두 점 · r0-fill · 판독 새 길
             "_rot48", "_inv3", "_qe_frac_ok", "qe_symmetry", "_pos_line", "_pos_blocks", "_input_cell", "_input_rows", "_out_header",
             "verified_carry", "_replace_positions", "_set_line", "_retag", "_outside", "_empty_out", "_sums", "_write_sealed",
             "_pseudo_text", "_state_files", "_carried_ok", "_load_finished", "prepare_rerun", "_gb_source", "_derived_manifest",
             "prepare_stress", "prepare_cscan", "_parse_probe", "_sym_count", "r0_fill", "_stage1_energy", "_ngpu_of", "_derived_dir",
             "_read_stress", "_read_cscan", "_rmsd_of",
             # FF 수정 (2026-12-11) — Q2 끝 쌍극자 여유 · 부모 추정 R0 · 후기 이온 스텝 흔적
             "_dip_clearance_check", "_parent_r0_text", "_has_later_ionic_trace",
             # FI R2 수정 (2026-12-11) — 영수증 · 구 러너 검증 · 같은 구조 가지 · 공용 지문 장부
             "_ps_bond_graph", "_stage2_ledger_path", "_read_stage2_ledger", "_write_stage2_ledger",
             "_parent_fingerprint", "_record_stress_failure", "_parse_receipt", "_verify_legacy_proof",
             "_check_runner_status", "_cscan_branch_check",
             # GL R7 · R8 (2026-12-16) — PP 줄 꼴 · 출처 · 구 러너 회수 폴더 손 영수증
             "_pp_path_label", "_pp_source_reasons", "_legacy_parent_carried",
             # GM (2026-12-17) — PP 파일 이름 = 입력 원소 · PP 목록 · 손 증명 길 앞 실행기 기록 · 장부 경로 시험 스위치
             "_input_species", "_pp_list_names", "_runner_records",
             # 카드 개정 7 (2026-12-23) — 정상으로 끝난 잡의 실측 메모리는 기록만 · 두 번째 다시 돌리기 (010r2) 의 출처
             "_ended_normally", "_second_rerun")
FILL_MARK = "r0-fill:"   # gb_rigid_separation.R0_FILL_MARK — r0-fill 이 채운 NGPU 줄 (봉인 재현 대조가 그 줄만 건너뛴다)
SKIP_CALLS = {"print", "ValueError", "RuntimeError", "SystemExit", "KeyError", "TypeError"}
PY_PATS = ("selftest", "selftest_relax", "selftest_relax5")   # gb_rigid_separation.py --selftest 의 'N/M' 줄 셋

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
    ("R1 다시 돌리기 β 0.1 → 0.2", '"R1_rerun_beta": 0.1,', '"R1_rerun_beta": 0.2,'),
    ("R1 다시 돌리기 한 번 → 두 번", '"R1_rerun_max": 1,', '"R1_rerun_max": 2,'),
    ("R4 c 두 점 ± 0.01 → 0.02", '"R4_dc_frac": 0.01,', '"R4_dc_frac": 0.02,'),
    ("R4 메모리 다시 N = 4 → 3", '"R4_retry_ngpu": 4}', '"R4_retry_ngpu": 3}'),
    ("nstep 200 → 50 (QE 기본)", "RELAX_NSTEP = 200", "RELAX_NSTEP = 50"),
    ("열린 상태 δ 10 → 8 Å", "OPEN_DELTA_A = 10.0", "OPEN_DELTA_A = 8.0"),
    ("쌍극자 핵까지 4 → 3 Å", "DIP_WIDTH_A, DIP_MIN_CLEAR_A = 1.0, 4.0", "DIP_WIDTH_A, DIP_MIN_CLEAR_A = 1.0, 3.0"),
    ("쌍극자 폭 1 → 2 Å", "DIP_WIDTH_A, DIP_MIN_CLEAR_A = 1.0, 4.0", "DIP_WIDTH_A, DIP_MIN_CLEAR_A = 2.0, 4.0"),
    ("반 이동 허용 0.05 → 0.5 Å", "REDUCE_TOL_A = 0.05", "REDUCE_TOL_A = 0.5"),
    ("P–S 결합 2.6 → 2.0 Å", "PS_BOND_A = 2.6", "PS_BOND_A = 2.0"),
    ("반 이동 a2 → (0.5, 0.5)", '"a2": (0.5, 0.0, 0.0)', '"a2": (0.5, 0.5, 0.0)'),
    ("QE 대칭 문턱 1e-5 → 1e-1 (분율)", "SYM_ACCEP = 1.0e-5", "SYM_ACCEP = 1.0e-1"),
    ("QE 분율 이동 1/5 도 받음", "SYM_FRAC_N = (2, 3, 4, 6)", "SYM_FRAC_N = (2, 3, 4, 5, 6)"),
    ("verified-carry 셀 여유 2e-3 → 1 Å", "CARRY_CELL_TOL_A = 2e-3", "CARRY_CELL_TOL_A = 1.0"),
    ("r0-fill 표지 글 바꾸기", 'R0_FILL_MARK = "r0-fill:"', 'R0_FILL_MARK = "r0fill"'),
    # ── 이완 입력 (카드: 셀 고정 · forc_conv_thr 1.0d-3 · nstep 200 · tstress 없음 (개정 5) · dipfield 는 열린 상태만) ──
    ("입력: forc_conv_thr 1.0d-3 → 1.0d-2", 'out += ["    forc_conv_thr = 1.0d-3", "    etot_conv_thr = 1.0d-5", f"    nstep       = {nstep}"]',
     'out += ["    forc_conv_thr = 1.0d-2", "    etot_conv_thr = 1.0d-5", f"    nstep       = {nstep}"]'),
    ("입력: nstep 줄 빼기", 'out += ["    forc_conv_thr = 1.0d-3", "    etot_conv_thr = 1.0d-5", f"    nstep       = {nstep}"]',
     'out += ["    forc_conv_thr = 1.0d-3", "    etot_conv_thr = 1.0d-5"]'),
    ("입력: tstress 를 이완에 다시 (개정 5 이전)", "            if tstress:\n                out.append(\"    tstress     = .true.\")",
     "            if tstress or calc == \"relax\":\n                out.append(\"    tstress     = .true.\")"),
    ("입력: vc-relax (셀 풀기)", '            out.append("    calculation = \'relax\'")', '            out.append("    calculation = \'vc-relax\'")'),
    ("입력: dipfield 줄 빼기 (tefield 만)", 'out += ["    tefield     = .true.", "    dipfield    = .true."]', 'out += ["    tefield     = .true."]'),
    ("입력: emaxpos 소수 5 → 3 자리", "f\"    emaxpos     = {dip['emaxpos']:.5f}\"", "f\"    emaxpos     = {dip['emaxpos']:.3f}\""),
    ("강체 점에 dipfield (개정 5 ② 이전 open_rule 꼴)", '(f"{i:02d}_rigid_d{d:05.2f}".replace(".", "p"), "rigid", d, "scf", None)',
     '(f"{i:02d}_rigid_d{d:05.2f}".replace(".", "p"), "rigid", d, "scf", dip_region(zs, c0 + d))'),
    ("강체 점 δ 10 없이도 받음", "or rd[-1] != OPEN_DELTA_A or len(rd) < 2)", "or len(rd) < 2)"),
    # ── W 식 · 어느 에너지 · 어느 기하 (개정 5 ② W^rigid = ΔE(10, dipfield 없음)/A · D3 는 마지막 PBE 기하) ──
    ("W 식: E1 − E0 뒤집기", "return (e1 - e0) * RY_EV / A * EV_A2_TO_J_M2", "return (e0 - e1) * RY_EV / A * EV_A2_TO_J_M2"),
    ("W 식: 넓이 2A", "return (e1 - e0) * RY_EV / A * EV_A2_TO_J_M2", "return (e1 - e0) * RY_EV / (2 * A) * EV_A2_TO_J_M2"),
    ("W^rigid (강체 점): δ 10 강체 대신 열린 이완 첫 SCF (dipfield)",
     'e10, e0_ = E.get((wrm["delta10_tag"], "final")), (first.get(wrm["delta0_tag"]) or {}).get("E")',
     'e10, e0_ = (first.get(op) or {}).get("E"), (first.get(wrm["delta0_tag"]) or {}).get("E")'),
    ("W^rigid (1 단계): δ 0 을 입계 이완 첫 SCF 로", '(e10, w1), (e0_, w0) = _stage1_energy(wrm["d10"]), _stage1_energy(wrm["d0"])',
     '(e10, w1), (e0_, w0) = _stage1_energy(wrm["d10"]), ((first.get(gb) or {}).get("E"), None)'),
    ("이완 W: 열린 쪽을 처음 에너지로", 'wx = _jm2(E[(op, "final")], E[(gb, "final")], A)', 'wx = _jm2(E[(op, "first")], E[(gb, "final")], A)'),
    ("D3 이완: 열린 쪽을 시작 기하로", 'wx + _jm2(e3[(op, "final")], e3[(gb, "final")], A)', 'wx + _jm2(e3[(op, "start")], e3[(gb, "final")], A)'),
    ("D3 강체: 입계 쪽을 마지막 기하로", 'wr + _jm2(e3[(op, "start")], e3[(gb, "start")], A)', 'wr + _jm2(e3[(op, "start")], e3[(gb, "final")], A)'),
    ("RMSD 시작: 원 입력 대신 이어 붙인 입력", '        ip = os.path.join(_repo_root(), si["in"]) if si else files[t]["in"]',
     '        ip = files[t]["in"]'),
    # ── R2 (θ 개정 1 B: QE 성분 기준 · 크기는 기록) ──
    ("R2: 성분 → 크기 (옛 정의)", '            ok2 = c2 is not None and c2 <= G["R2_force_eVA"]\n            g2 = {',
     '            ok2 = f2 is not None and f2 <= G["R2_force_eVA"]\n            g2 = {'),
    ("R2 c 두 점: 성분 → 크기", '        c2 = r.get("Fmax_comp_last_eVA")\n        ok2 =', '        c2 = r.get("Fmax_norm_last_eVA")\n        ok2 ='),
    # ── 대조 잡 (개정 5 ⑨ — 총에너지끼리 · dipfield 보정은 R5 칸에 따로 · 빼지 않는다) · G2 (δ 8 · δ 10) ──
    ("대조 쌍: dipfield 보정을 뺀다", 'row["dE_meV"] = (fi["E"] - eref) * RY_EV * 1000.0',
     'row["dE_meV"] = (fi["E"] - (fi.get("efield") or 0.0) - eref) * RY_EV * 1000.0'),
    ("대조 쌍: 1 단계 기준 출력 수렴 확인 끔", '    if o.get("status") != "끝" or "E_Ry" not in o:', '    if "E_Ry" not in o:'),
    ("G2 강체 점: δ 8 대신 δ 10 자신", "dpl = abs(_jm2(e10, e8, A))", "dpl = abs(_jm2(e10, e10, A))"),
    # ── R4 (이완 뒤 stress SCF · c 두 점) ──
    ("R4: σ_zz 대신 P", '    sz, pk = r["sigma_zz_kbar"], r["P_kbar"]', '    sz, pk = r["P_kbar"], r["P_kbar"]'),
    ("R4: c 대신 열린 셀 c + 10", 'corr = (sz / 10.0) ** 2 * man["c0_A"] / (2.0 * G["R4_B_GPa"]) * 0.1   # GPa²',
     'corr = (sz / 10.0) ** 2 * (man["c0_A"] + OPEN_DELTA_A) / (2.0 * G["R4_B_GPa"]) * 0.1   # GPa²'),
    ("stress 입력: tstress 줄 안 넣음", '            out_l.append("    tstress     = .true.")', "            pass"),
    ("stress 입력: 끝 좌표 대신 입력 좌표", '    txt = _replace_positions(in_txt, rows)\n    txt = _set_line(txt, "    calculation = ", "    calculation = \'scf\'")', '    txt = in_txt\n    txt = _set_line(txt, "    calculation = ", "    calculation = \'scf\'")'),
    ("c 두 점: x 도 늘림", "rows_f = [(e, [p[0], p[1], p[2] * f]) for e, p in rows]", "rows_f = [(e, [p[0] * f, p[1], p[2] * f]) for e, p in rows]"),
    ("c 두 점: 셀 c 줄 그대로", '    Lc[ic] = "  " + "  ".join(f"{x:.10f}" for x in (cell[2][0], cell[2][1], cell[2][2] * f))',
     '    Lc[ic] = "  " + "  ".join(f"{x:.10f}" for x in (cell[2][0], cell[2][1], cell[2][2]))'),
    ("c 두 점 맞춤: 최저 식 부호", "    emin = E0 - b * b / (4.0 * a)", "    emin = E0 + b * b / (4.0 * a)"),
    ("c 두 점 맞춤: 보정 뒤 W 가 E_min 대신 가운데", '"W_after_J_m2": None if E_open is None else _jm2(E_open, emin, A)',
     '"W_after_J_m2": None if E_open is None else _jm2(E_open, E0, A)'),
    ("c 두 점: stress 표지 없이도 만든다", '    if st.get("state") != "표지":', '    if st.get("state") not in ("표지", "통과"):'),
    ("개정 6 B4: R4 표지여도 DEM 입력 칸을 W_sep_relax 그대로", "    if r4_flagged:   # 개정 6 (B 결정 4)", "    if False:   # 개정 6 (B 결정 4)"),
    ("개정 6 B9: prepare_relax 비어 있지 않은 폴더 허용", "    _empty_out(out)   # 개정 6 (B 결정 9)", "    pass   # 개정 6 (B 결정 9)"),
    # ── R1 다시 돌리기 (θ 개정 1 B) · verified-carry ──
    ("다시 돌리기: 첫 SCF 를 다시 돌린 출력에서 (원 출력 아님)", "            if rows:   # 이어 붙인 이완의 첫 SCF", "            if False:   # 이어 붙인 이완의 첫 SCF"),
    ("다시 돌리기: 앞 상태를 옮겨 오지 않음 (그 폴더에서 다시)", '        if j < i0 and s.get("run", "here") == "here":', '        if False and j < i0:'),
    ("verified-carry: 출력 머리 alat 단위 (Bohr → Å 빼기)", "            al = float(alat_m[0]) * BOHR_A", "            al = float(alat_m[0])"),
    ("verified-carry: 좌표 토큰 앞부분만 읽기", "not all(_NUMF.fullmatch(x) for x in t[1:])", "not all(_NUMF.match(x) for x in t[1:])"),
    ("verified-carry: CELL_PARAMETERS 블록 허용", '    if "CELL_PARAMETERS" in out_txt:\n        raise', '    if False:\n        raise'),
    # ── R0.txt 채우기 (r0-fill) ──
    ("r0-fill: 표지 · 탐침 sha256 빼기", 'new = lines[idx[0]], f"{final} · {R0_FILL_MARK} r0_probe.txt sha256 {sha256_text(pt)[:12]}"',
     'new = lines[idx[0]], final'),
    ("r0-fill: 봉인 다시 안 함", '    sl[ir[0]] = f"{sha256_text(r0n)}  R0.txt"', "    sl[ir[0]] = sl[ir[0]]"),
    ("r0-fill: .in 줄 대신 R0.txt 줄 대조", 'ins_in = {f: h for f, h in s_in.items() if _IN_RE.match(f)}', 'ins_in = {f: h for f, h in s_in.items() if f == "R0.txt"}'),
    ("r0-fill: 대칭 점검 끔 (개정 5 ⑧)", '    if man.get("symmetry_check"):   # 개정 5 ⑧', "    if False:   # 개정 5 ⑧"),
    ("r0-fill: 짓기 대칭 기대 manifest 에 안 적음", '        sym = {tag: qe_symmetry([list(m[0]), list(m[1]), [x * (c0 + d) / c0 for x in m[2]]], cart) for tag, _, d, *_ in states}',
     '        sym = {tag: qe_symmetry([list(m[0]), list(m[1]), list(m[2])], cart) for tag, _, d, *_ in states}'),
    # ── CLI (봉인 입력은 CLI 로 만든다 · 판독도 CLI 로 부른다) ──
    ("CLI read --relax → 강체 판독", '    if a.cmd == "read" and a.relax:\n        prot_args =', '    if a.cmd == "read" and a.relax and False:\n        prot_args ='),
    ("CLI read --relax 가 --stress_dir 를 버린다", "rep = read_relax(a.dir, a.d3, stress_dir=a.stress_dir, cscan_dir=a.cscan_dir, legacy_proof=a.legacy_proof)",
     "rep = read_relax(a.dir, a.d3, stress_dir=None, cscan_dir=a.cscan_dir, legacy_proof=a.legacy_proof)"),
    ("CLI prepare --relax 가 --reduce 를 버린다", "ref_wad=a.ref_wad, reduce=a.reduce,", "ref_wad=a.ref_wad, reduce=None,"),
    ("CLI prepare --relax 가 대조 기준을 버린다", "control_ref=a.control_ref, g2_borrow=a.g2_borrow,", "control_ref=None, g2_borrow=a.g2_borrow,"),
    ("CLI prepare --relax 가 G2 빌림을 버린다", "control_ref=a.control_ref, g2_borrow=a.g2_borrow,", "control_ref=a.control_ref, g2_borrow=None,"),
    ("CLI prepare --relax 가 --rigid_deltas 를 버린다", "rigid_deltas=tuple(a.rigid_deltas), gb_type=a.gb_type)", "rigid_deltas=(), gb_type=a.gb_type)"),
    ("CLI prepare --relax 가 --gb_type 을 버린다", "rigid_deltas=tuple(a.rigid_deltas), gb_type=a.gb_type)", "rigid_deltas=tuple(a.rigid_deltas), gb_type=None)"),
    ("CLI r0-fill 이 --ngpu 를 무시 (3 고정)", "rep = r0_fill(a.probe, a.dir, a.ngpu)", "rep = r0_fill(a.probe, a.dir, 3)"),
    # ── FF P0-1 · P0-2 · P0-3 · P0-4 · P1 손 변이 ──
    ("FF P0-1 DEM: 미결 게이트(unseen) 무시", "        not stops and not unseen\n", "        not stops\n"),
    ("FF P0-1 CSV: 실패 시 낡은 CSV 미삭제", "        if path and os.path.lexists(path):\n            os.unlink(path)", "        pass"),
    ("FF P0-1 CSV: eligible 무시하고 기본 W_sep_relax", '    dem_qs = set(di.get("quantities") or ()) if di.get("eligible") is True else set()', '    dem_qs = set(di.get("quantities") or ("W_sep_relax",))'),
    ("FF P0-1 c-scan: 경계 x=±1% 허용 (< → <=)", "    inside = abs(x) < h - 1e-9\n", "    inside = abs(x) <= h + 1e-12\n"),
    ("FF P0-2 힘: 원자 번호 1..N 연속 검사 끄기", "        if [idx for idx, _ in primary_rows] != list(range(1, len(primary_rows) + 1)):\n            continue", "        if False:\n            continue"),
    ("FF P0-2 힘: 마지막 스텝 대신 앞 스텝 폴백", "    blk_last = fb_last[0] if (len(fb_last) == 1 and not fb_last_anomalous and not has_post_final_force) else None\n", "    blk_last = fb[-1] if fb else None\n"),
    ("FF P0-2 Q2: 끝 쌍극자 구간 안 핵 검사 끄기", "    ok = (not inside) and min(to_top, to_bot) >= min_clear - 1e-3", "    ok = min(to_top, to_bot) >= min_clear - 1e-3"),
    ("FF P0-2 Q2: R5 끝 쌍극자 실패 무시", '                r5["pass"] = dc["pass"]\n', '                r5["pass"] = True\n'),
    ("FF P0-3 c-scan: stress out_sha256 대조 끄기", "    if stress_out_sha is not None and (not exp_s_sha or exp_s_sha != stress_out_sha):", "    if False:"),
    ("FF P0-3 c-scan: 출력 셀/부피 신원 대조 끄기", "        if ok1 and ok2 and okf and cell_ok and branch_ok:", "        if ok1 and ok2 and okf and branch_ok:"),
    ("FF P0-4 r0-fill: footer ≠ 단계 최댓값 검사 끄기", "        if abs(per_v - exp_max) > 0.005001:", "        if False:"),
    ("FF P0-4 r0-fill: 단계 R0_GB 계산식 검사 끄기", "        if abs(r0_v - calc_r0) > 0.005001:", "        if False:"),
    ("FF P0-4 r0-fill: SCF ITER=0 검사 끄기", "        if it_v < 1:", "        if False:"),
    ("FF P0-4 r0-fill: SMI_MAX_MIB=0 검사 끄기", "        if smi_v <= 0.0:", "        if False:"),
    ("FF P0-4 부모 R0: parent_estimate 표지 제거", '    hdr = f"# R0_SOURCE={R0_PARENT_MARK} (부모 {parent_dir} 에서 복사 · {mode} 입력 직접 탐침 아님)"', '    hdr = "# copied"'),
    ("FF P0-4 stress OOM 뒤 4장 직접 탐침 검사 끄기", '    if (dm.get("r0") or {}).get("after_stress_oom"):', "    if False:"),
    ("FF P1 형제 재시도: 부모 장부를 목적지별로 분리 (형제 허용)", "    ledger_path = os.path.join(finished, RERUN_LEDGER_FILE)", "    ledger_path = os.path.join(finished, os.path.basename(out) + '_' + RERUN_LEDGER_FILE)"),
    ("FF P1 후기 좌표 손상: 첫 SCF 초기화 폴백 허용", "            if blocks or _has_later_ionic_trace(out_txt):", "            if False:"),
    # ── FI R2 P0-1 · P0-2 · P0-3 · P1-5 · P2-7 손 변이 ──
    ("FI P0-1 작업실패: STOPPED.txt 무시", "    if os.path.exists(stop_p):\n        out[\"stopped\"] = True", "    if False:\n        out[\"stopped\"] = True"),
    ("FI P0-1 작업실패: done.txt RC≠0 무시", "    if drc != 0:", "    if False:"),
    ("FI P0-1 영수증: OUT_SHA256 불일치 무시", '        if not os.path.exists(op) or rcp.get("OUT_SHA256") != _sha_file(op):', "        if False:"),
    ("FI P0-1 영수증: 구 러너(영수증 전무) 를 통과로 승격", '        out["pass"] = None\n        out["mode"] = "missing_receipt_legacy"', '        out["pass"] = True\n        out["mode"] = "missing_receipt_legacy"'),
    ("FI P0-1 DEM: read_relax runner_status 검증 끄기", '    gates["runner_status"] = _check_runner_status(dirpath, here_tags, legacy_proof=legacy_proof, carried_checks=carried_checks,\n                                                  man=(sec and sec["man1"]) or man)', '    gates["runner_status"] = {"pass": True}'),
    ("FI P0-2 응력: NaN/비유한 검사 끄기", "                if math.isfinite(p_val) and all(math.isfinite(x) for row in mat for x in row):", "                if True:"),
    ("FI P0-2 응력: 다른 격자(cell_ok) 거부 끄기", '    if not cell_ok:\n        return dict(base, **{"pass": False, "state": "걸림", "cell_ok": False,', '    if False:\n        return dict(base, **{"pass": False, "state": "걸림", "cell_ok": False,'),
    ("FI P0-2 응력: 다른 초기 좌표(sites_ok) 거부 끄기", '    if not sites_ok:\n        return dict(base, **{"pass": False, "state": "걸림", "cell_ok": True, "sites_ok": False,', '    if False:\n        return dict(base, **{"pass": False, "state": "걸림", "cell_ok": True, "sites_ok": False,'),
    ("FI P0-2 CLI: allow_nan=False 실패 시 낡은 CSV/JSON 미삭제", '            vtxt = json.dumps({"verdict": rep["verdict"], "gates": rep["gates"]}, ensure_ascii=False, indent=1, allow_nan=False)\n        except Exception as e:  # noqa: BLE001\n            _safe_unlink_outputs((a.summary_csv, a.json), extra_protected=prot_args, protected_dirs=prot_dirs)', '            vtxt = json.dumps({"verdict": rep["verdict"], "gates": rep["gates"]}, ensure_ascii=False, indent=1, allow_nan=False)\n        except Exception as e:  # noqa: BLE001\n            _safe_unlink_outputs((), extra_protected=prot_args, protected_dirs=prot_dirs)'),
    ("FI P0-3 c-scan: 같은 구조 가지(branch_ok) 검사 끄기", "        if ok1 and ok2 and okf and cell_ok and branch_ok:", "        if ok1 and ok2 and okf and cell_ok:"),
    ("FI P0-3 c-scan: PS₄ 결합 그래프 토폴로지 검사 끄기", "        and same_graph and max_d <= CSCAN_BRANCH_MAX_DISP_A", "        and True and max_d <= CSCAN_BRANCH_MAX_DISP_A"),
    ("FI P0-3 c-scan: 최대 원자 변위/RMSD 상한 끄기", "and max_d <= CSCAN_BRANCH_MAX_DISP_A and rmsd_d <= CSCAN_BRANCH_RMSD_A", "and True and True"),
    ("FI P1-5 전기장: 마지막 SCF 대신 전체 출력에서 승계", "        ef_last = _EFIELD.findall(seg_last)\n", "        ef_last = _EFIELD.findall(t)\n"),
    ("FI P1-5 CSV: dipfield 열 빼기", 'RELAX_SUMMARY_COLS = ("quantity", "value", "unit", "definition", "dipfield", "dem_input")', 'RELAX_SUMMARY_COLS = ("quantity", "value", "unit", "definition", "dem_input")'),
    ("FI P2-7 재시도: 공용 부모 봉인 지문 검사 끄기", '    if pfp in shared["reruns"]:', "    if False:"),
    ("FI P2-7 stress: OOM 뒤 일반 재발급 차단 끄기", '        if st_prev == "oom" and not after_oom:', "        if False:"),
    ("FI P2-7 stress: 비-OOM 실패 뒤 재발급 차단 끄기", '        if st_prev == "non_oom":', "        if False:"),
    # ── FL R3 P0-1 · P0-2 · P0-3 · P1-5 · P1-6 · P1-7 · P2-9 손 변이 ──
    ("FL P0-1 legacy_proof: 단일 부모 행 JobName/State/ExitCode 대조 끄기", '    if r_name != LEGACY_010_JOB_NAME or r_state != "COMPLETED" or r_exit != "0:0":', "    if False:"),
    ("FL P0-1 legacy_proof: 탐침 전용 chain.log 거부 끄기", '    if any("탐침" in ln for ln in cl_lines):\n        return False, "legacy_proof chain.log 에 탐침 기록 포함 — 본 계산 완주 로그 아님"', '    if False:\n        return False, "legacy_proof chain.log 에 탐침 기록 포함 — 본 계산 완주 로그 아님"'),
    ("FL P0-1 legacy_proof: PSEUDO_SHA256 정본 필수 검사 끄기", '    ok_pp, why_pp = _check_pseudo_file(pp_path, exact_canonical=True)', "    ok_pp, why_pp = True, None"),
    ("FL P0-1 legacy_proof: 승인 010_0.25 SHA256SUMS 핀 끄기", '    if not os.path.exists(sums_p) or _sha_file(sums_p) != APPROVED_STAGE2_010_SUMS_SHA256:', "    if False:"),
    ("FL P0-2 본계산: output_geom(verified_carry) 검증 끄기", '            if ok1 and ok2 and fe_ok and geom_ok and t not in bad_ref:', "            if ok1 and ok2 and fe_ok and t not in bad_ref:"),
    ("FL P0-2 본계산: R5 에 검증 끝 좌표 대신 raw final_positions 사용", '            fin_op = verified_fin.get(op)', '            fin_op = ro.get("final_positions")'),
    ("FL P0-2 parse_relax_out: 중복 Begin final coordinates 차단 끄기", '    if t.count("Begin final coordinates") == 1 and t.count("End final coordinates") == 1:', '    if "Begin final coordinates" in t and "End final coordinates" in t:'),
    ("FL P0-3 stress: 단일 고정 구조 SCF 검사(single_scf_ok) 끄기", '    if not single_scf_ok:', "    if False:"),
    ("FL P0-3 stress: 표시 입력명(Reading input from) 검사 끄기", '    if not input_tag_ok:', "    if False:"),
    ("FL P1-5 done.txt: 다중 줄 중복 RC 거부 끄기", '    if len(lines) != 1:', "    if False:"),
    ("FL P1-5 영수증: 중복 키 거부 끄기", '        if k in d:\n            return {"_error": f"영수증중복키({k})"}', '        if False:\n            return {"_error": f"영수증중복키({k})"}'),
    ("FL P1-5 PP 지문: 정본 PSEUDO_SHA256 대조 끄기", '    if seen != PSEUDO_SHA256:', "    if False:"),
    ("FL P1-6 c-scan: 초기 원자 종/좌표(init_sites_ok) 검사 끄기", '        info["init_sites_ok"] and info["final_coords_ok"] and info["ps4_ok"]', '        True and info["final_coords_ok"] and info["ps4_ok"]'),
    ("FL P1-7 CLI: JSON 쓰기 OSError 시 낡은 CSV 미삭제", '                _safe_unlink_outputs((a.summary_csv, a.json), extra_protected=prot_args, protected_dirs=prot_dirs)', '                _safe_unlink_outputs((), extra_protected=prot_args, protected_dirs=prot_dirs)'),
    ("FL P2-9 공용장부: 손상 JSON 읽기를 빈 장부로 삼키기", '        raise ValueError(f"공용 재시도 장부 손상/읽기 실패 ({p}: {e}) — 빈 장부로 대체하지 않고 발급 중단") from e', '        return {"reruns": {}, "stress": {}}'),
    ("FL P2-9 공용장부: 쓰기 실패(OSError) 무시", '        raise ValueError(f"공용 재시도 장부 쓰기 실패 ({p}: {e}) — 발급 중단") from e', "        return"),
    # ── FO R4 P0-1 · P0-2 · P1-1 · P1-2 · P1-4 · P2 손 변이 ──
    ("FO P0-1 _E: 앞 공백 허용(\\s*) 끄기", '_E = re.compile(r"^\\s*!\\s+total energy\\s+=\\s+(-?\\d+\\.\\d+)\\s+Ry", re.M)', '_E = re.compile(r"^!\\s+total energy\\s+=\\s+(-?\\d+\\.\\d+)\\s+Ry", re.M)'),
    ("FO P0-1 _pos_blocks: 앞 공백 허용(\\s*) 끄기", '        mm = re.fullmatch(r"\\s*ATOMIC_POSITIONS\\s*\\(?\\s*(\\w+)\\s*\\)?\\s*", ln)', '        mm = re.fullmatch(r"ATOMIC_POSITIONS\\s*\\(?\\s*(\\w+)\\s*\\)?\\s*", ln)'),
    ("FO P0-1 verified_carry: End final coordinates 뒤 좌표 거부 끄기", '        if (any(b[3] > b1 for b in blocks) or _POS_HDR_ANY.search(after_end)\n                or any(_pos_line(ln) is not None for ln in after_end.splitlines())):', '        if False:'),
    ("FO P0-1 _out_header: 중복 초기 좌표표(n_init_tables == 1) 검사 끄기", '    if al is not None and n_init_tables == 1 and ci >= 0:', '    if al is not None and ci >= 0:'),
    ("FO P0-1 r1_check: 비유한 총에너지(energy_nonfinite) 거부 끄기", '                ("비유한 총에너지 줄", bool(r.get("energy_nonfinite"))),', '                ("비유한 총에너지 줄", False),'),
    ("FO P0-2 legacy_proof: 정확한 010_0.25 이름 핀 끄기", '    if mname != LEGACY_010_FACE_NAME:', '    if mname in ("111_0.45", "110_0.47"):'),
    ("FO P0-2 carried: 구 러너 부모 독립 검증 끄기", '                ok_c, why_c = _verify_legacy_carried_step(ct, cdir, cin, cout, legacy_proof, pp_sha=pp_sha, man=man)', '                ok_c, why_c = True, None'),
    ("FO P1-1 _check_sums: 필수 파일 집합 누락 검사 끄기", '            for rf in sorted(req - set(seen)):\n                bad.append(f"봉인누락:{rf}")', '            for rf in ():\n                bad.append(f"봉인누락:{rf}")'),
    ("FO P1-2 stress: 부모 입계 이완 끝 구조 대조(parent_geom_ok) 끄기", '    if (cell_ok and parent_geom_ok and exp_rows is not None', '    if (cell_ok and True and exp_rows is not None'),
    ("FO P1-2 c-scan: 부모 c축 변형 입력 대조(parent_input_ok) 끄기", '    info["init_sites_ok"] = bool(out_init_ok and parent_in_ok)', '    info["init_sites_ok"] = bool(out_init_ok)'),
    ("FO P1-4 강체 d08/d10: 출력 신원/셀/좌표(geom_ok) 검사 끄기", '            if ok1 and geom_ok and "E_last_Ry" in r and t not in bad_ref:', '            if ok1 and "E_last_Ry" in r and t not in bad_ref:'),
    ("FO P2 공용장부: 필수 키(reruns/stress) 누락 검사 끄기", '    if (not isinstance(d, dict) or "reruns" not in d or "stress" not in d\n            or not isinstance(d["reruns"], dict) or not isinstance(d["stress"], dict)):', '    if (not isinstance(d, dict) or not isinstance(d.get("reruns", {}), dict) or not isinstance(d.get("stress", {}), dict)):'),
    ("FO P2 응력: 단위열/대각합(stress_inconsistent) 검사 끄기", '                    if unit_ok and trace_ok:', '                    if True:'),
    ("FO P2 R0: 단일 행/봉인 R0.txt 일치(sealed_ok) 검사 끄기", '    g["pass"] = (est is not None and math.isfinite(est) and est <= lim and not over_stops\n                 and res_ok and lim_ok and sealed_ok)', '    g["pass"] = (est is not None and math.isfinite(est) and est <= lim and not over_stops)'),
    ("FO P2 chain.log: 단계 순서 역전/중첩 검사 끄기", '        if st_idx <= prev_en:', '        if False:'),
    # ── FR R5 P0 · P1 · P2 손 변이 ──
    ("FR P0 parse_relax_out: 마지막 이온 단계 SCF 수렴 결속 끄기 (전체 마지막 수렴으로 후퇴)", '    r["last_scf_converged"] = bool(step_convs and step_convs[-1] and not new_step_after_e)', '    r["last_scf_converged"] = bool(cv) and cv[-1] == "has been achieved"'),
    ("FR P1 verified_carry: Begin..End 빈 줄 뒤 여분 행 거부 끄기", '            if seen_blank_after:\n                raise ValueError("끝 좌표 구간(Begin..End) 빈 줄 뒤에 여분의 행이 있다")', '            if False:\n                raise ValueError("끝 좌표 구간(Begin..End) 빈 줄 뒤에 여분의 행이 있다")'),
    ("FR P1 verified_carry: 끝 좌표와 마지막 평가 SCF 구조 동등성 대조 끄기", '        if not _coords_equiv(cell, rows, eval_rows, CARRY_CELL_TOL_A):', '        if False:'),
    ("FR P1 stress: 부모 입력 전체 변환(_make_stress_input) 대조 끄기", '                        stress_full_in_ok = (in_txt == _make_stress_input(gb_in_txt, ref_rows_p, tag))', '                        stress_full_in_ok = True'),
    ("FR P1 c-scan: 부모 입력 전체 변환(_make_cscan_input) 대조 끄기", '                    full_in_ok = (in_txt == _make_cscan_input(gb_in_txt, ref_rows_p, c_scale, tag))', '                    full_in_ok = True'),
    ("FR P1 read_relax: 기형 manifest states 필수 개수 검사 끄기", '    if len(gb_list) != 1 or len(op_list) != 1:', '    if False:'),
    ("FR P1 legacy_carried: carried_outputs_sha256 dict 자료형 검사 끄기", '    co_map = lpr.get("carried_outputs_sha256")\n    if not isinstance(co_map, dict):', '    co_map = lpr.get("carried_outputs_sha256")\n    if False:'),
    ("FR P1 chain.log: 동일 단계 중복 시작(double start) 거부 끄기", '        if len(st_idxs) != 1 or len(en_idxs) != 1:', '        if not st_idxs or not en_idxs:'),
    ("FR P1 carried 영수증: 부모 STOP 승계단계 검사 끄기", '            ok_st_r, why_st_r = _verify_parent_stopped(c_stop_p, ct, cdir, cman_r, child_man=man)', '            ok_st_r, why_st_r = True, None'),
    ("FR P1 first_scf_from: 부모 오염표지(.tainted) 검사 끄기", '                if ptaints:\n                    fs_why = f"first_scf_from 부모 오염 표지 존재', '                if False:\n                    fs_why = f"first_scf_from 부모 오염 표지 존재'),
    ("FR P2 _parse_probe: 단계 줄 중복 키 거부 끄기", '                if k in kv:\n                    raise ValueError(f"r0_probe.txt 단계 줄에 중복 키', '                if False:\n                    raise ValueError(f"r0_probe.txt 단계 줄에 중복 키'),
    ("FR P2 _parse_probe: 요약 줄(NGPU=) 2개 이상 거부 끄기", '    if len(summaries) > 1:', '    if False:'),
    # ── FU R6 회귀 변이 ──
    ("FU P0 parse_relax_out: 첫 SCF 힘(blk_first) 첫 주기 결속 끄기 (전체 첫 힘으로 폴백)", '    blk_first = fb0[0] if (len(fb0) == 1 and not fb0_anomalous) else None\n', '    blk_first = fb[0] if fb else None\n'),
    ("FU P0 r1_check: BFGS SCF cycles 대응(scf_cycles_ok) 검사 끄기", '            and (r.get("scf_cycles_ok") is False or post_final_bad)', '            and False'),
    ("FU P1-1 read_relax: 좌표 승계 자식 first_scf_from 누락(missing_source) 거부 끄기", '        elif needs_fs and not fs:', '        elif False:'),
    ("FU P1-1 read_relax: 재시도 폴더 rerun_provenance(rerun_of 누락) 검사 끄기", '    elif isinstance(rr_meta, dict) and rr_meta.get("count", 0) >= 1:', '    elif False:'),
    ("FU P1-1 read_relax: first_scf_from 부모 첫 SCF 완전성 검사 끄기", '                elif not (rf_cand.get("first_scf_converged") and "E_first_Ry" in rf_cand and rf_cand.get("first_scf_force_ok")):', '                elif False:'),
    ("FU P1-2 prepare_rerun: 실패 단계 .postcheck 사후검사 필수화 끄기", '            ok_pc, why_pc = _verify_step_postcheck(finished, tag, f0["in"], f0["out"], done_rc=parent_drc)', '            ok_pc, why_pc = True, None'),
    ("FU P1-2 _load_finished: pseudo_local 권한/해시 검사 끄기", '    ok_pl, why_pl = _check_pseudo_local_dir(d)', '    ok_pl, why_pl = True, None'),
    ("FU P1-2 read_relax: first_scf_from 실패 단계 .postcheck 검사 끄기", '                        ok_pc_f, why_pc_f = _verify_step_postcheck(', '                        ok_pc_f, why_pc_f = (True, None) if True else _verify_step_postcheck('),
    ("FU P1-3 _verify_parent_stopped: 다중 줄 충돌 거부 끄기", '    if len(stop_lines) != 1:', '    if len(stop_lines) == 0:'),
    ("FU P1-3 _verify_parent_stopped: 알 수 없는 후속 단계(later_tags) 거부 끄기", '    if st_tag not in later_tags:', '    if False:'),
    ("FU P2-2 stress: 부모 gb_in_sha256 누락 허용으로 후퇴", '                if not isinstance(src_in_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", src_in_sha) or sha256_text(gb_in_txt) != src_in_sha:', '                if src_in_sha is not None and sha256_text(gb_in_txt) != src_in_sha:'),
    ("FU P2-2 c-scan: 표시 입력명(Reading input from) 누락 허용으로 후퇴", '        if not (len(c_inps) == 1 and c_inps[0] in (f"{s[\'tag\']}.in", f"./{s[\'tag\']}.in")):', '        if c_inps and not (len(c_inps) == 1 and c_inps[0] in (f"{s[\'tag\']}.in", f"./{s[\'tag\']}.in")):'),
    ("FU P2-3 CLI: read --relax --csv 잘못된 조합 시 낡은 CSV/JSON 미삭제", '        if not a.dir or a.csv:\n            _safe_unlink_outputs((a.summary_csv, a.json), extra_protected=prot_args, protected_dirs=prot_dirs)', '        if not a.dir or a.csv:\n            pass'),
    ("FU P2-4 r0_fill: 실패 증거(STOPPED.txt) 거부 끄기", '    if os.path.exists(os.path.join(probe_dir, "STOPPED.txt")):', '    if False:'),
    ("FU P2-4 r0_fill: 실패 종료(done.txt RC!=0) 거부 끄기", '        if pdrc != 0:', '        if False:'),
    ("FU P2-4 prepare_rerun: 발급 전 부모 R0 게이트 검사 끄기", '    if r0_parent.get("pass") is not True:', '    if False:'),
    # ── FX R7 회귀 변이 ──
    ("FX P0-1 parse_relax_out: 최종좌표 뒤 힘 블록(fb_after_fin) 우선으로 후퇴",
     '    blk_last = fb_last[0] if (len(fb_last) == 1 and not fb_last_anomalous and not has_post_final_force) else None',
     '    blk_last = fb_after_fin[-1] if fb_after_fin else (fb_last[-1] if len(fb_last) == 1 else None)'),
    ("FX P0-1 r1_check: 고정셀 relax 최종좌표 뒤 힘 블록 거부(post_final_force) 끄기",
     '                or r.get("post_final_force_headers", 0) > 0\n                or r.get("post_final_force_blocks", 0) > 0',
     '                or False\n                or False'),
    ("FX P0-2 parse_relax_out: 실패 부모 SCF 카운터 연속(cnums == 1..m) 검사 끄기",
     '                and cnums == list(range(1, len(cnums) + 1))',
     '                and True'),
    ("FX P0-2 prepare_rerun: 실패 부모 SCF 카운터 연속(scf_counter_seq_ok) 검사 끄기",
     '        if not r.get("scf_counter_seq_ok"):',
     '        if False:'),
    ("FX P0-2 read_relax: first_scf_from 부모 SCF 카운터 연속(scf_counter_seq_ok) 검사 끄기",
     '                if not rf_cand.get("scf_counter_seq_ok"):',
     '                if False:'),
    ("FX P1-2 prepare_rerun: 실패 부모 STOPPED.txt/영수증 부재 검사 끄기",
     '    ok_st_p, why_st_p = _verify_parent_stopped(\n        os.path.join(finished, "STOPPED.txt"), None, finished, man, failed_tag=tag\n    )',
     '    ok_st_p, why_st_p = True, None'),
    ("FX P1-2 read_relax: first_scf_from 부모 STOPPED.txt 검사 끄기",
     '                                    ok_st_f, why_st_f = _verify_parent_stopped(\n                                        os.path.join(pdir, "STOPPED.txt"), None, pdir, pman_f, child_man=man, failed_tag=fs_tag\n                                    )',
     '                                    ok_st_f, why_st_f = True, None'),
    ("FX P2-1 CLI: 출력↔증명/입력 충돌 검사(_output_collision) 끄기",
     '        col_why = _output_collision(out_check_pairs, extra_protected=prot_args, protected_dirs=prot_dirs)',
     '        col_why = None'),
    ("FX P2-1 CLI: 미등록 옵션 SystemExit 시 낡은 CSV/JSON 정리 끄기",
     '            if "read" in raw_av and "--relax" in raw_av:',
     '            if False:'),
    ("FX P2-2 read_relax: 재봉인 자식 시작 좌표↔부모 verified_carry 재대조 끄기",
     '                                elif not _coords_equiv(c_cell_f, _input_rows(c_in_txt_f), carry_rows_f, CARRY_CELL_TOL_A):',
     '                                elif False:'),
    ("FX P2-4 _parse_scf_cycles: 단일 SCF BFGS 제목 단독을 이온 이동으로 오계수",
     '            if cur is not None:\n                close_cur(ln_start)\n                in_ionic_break = True\n                break_has_pos = is_pos_hdr\n                if is_ionic_move_marker:',
     '            if cur is not None:\n                close_cur(ln_start)\n                in_ionic_break = True\n                break_has_pos = is_pos_hdr\n                if True:'),
    # ── GA R8 회귀 변이 ──
    ("GA P0-1 _inspect_force_blocks: 빈 줄에서 첫 묶음만 읽고 조기 break (구 R8 결함 회귀)",
     '                    else:\n                        if primary_rows:\n                            primary_seen_blank = True',
     '                    else:\n                        if primary_rows:\n                            seen_total = 1; break'),
    ("GA P0-1 _inspect_force_blocks: 복수 Total force 줄 거부(seen_total > 1) 끄기",
     '                if seen_total > 1:\n                    anomalous = True\n                    corrupt = True',
     '                if False:\n                    anomalous = True\n                    corrupt = True'),
    ("GA P0-1 r1_check: 힘 블록 중복/비정상 구조(force_block_anomalous) 거부 끄기",
     '               ("출력 머리 원자 수(number of atoms/cell) 누락/불일치", r.get("nat_header_ok") is False),\n               ("힘 블록 중복/비정상 구조", bool(r.get("force_block_anomalous"))),',
     '               ("출력 머리 원자 수(number of atoms/cell) 누락/불일치", r.get("nat_header_ok") is False),\n               ("힘 블록 중복/비정상 구조", False),'),
    ("GA P0-2 parse_relax_out: 실패 부모 BFGS 요약 SCF 수 대조(bfgs_seq_ok) 끄기",
     '        and bfgs_seq_ok',
     '        and True'),
    ("GA P0-2 parse_relax_out: 비-BFGS 다중 SCF 빈 카운터 허용(len(cycles) <= 1 끄기)",
     '            (not cnums and ib == 0 and pp_cnt == 0 and len(cycles) <= 1)',
     '            (not cnums and ib == 0 and pp_cnt == 0)'),
    ("GA P1-1 parse_relax_out: 다중 SCF 중간 좌표 필수화(pp_cnt == bc - 1) 끄기",
     '        ionic_ok = (ib == bc - 1 and pp_cnt == bc - 1) if bc is not None else False',
     '        ionic_ok = (ib == bc - 1) if bc is not None else False'),
    ("GA P1-2 _CYC_FORCE_HDR: re.M 제거(최종좌표 뒤 힘 헤더 미검출로 후퇴)",
     '_CYC_FORCE_HDR = re.compile(r"^\\s*Forces acting on atoms\\b", re.M)',
     '_CYC_FORCE_HDR = re.compile(r"^\\s*Forces acting on atoms\\b")'),
    ("GA P1-2 r1_check: 최종좌표 뒤 수렴문(post_final_conv_lines) 거부 끄기",
     '                or r.get("post_final_conv_lines", 0) > 0',
     '                or False'),
    ("GA P2-2 _verify_parent_stopped: 명시 rc=0/불일치 검사 끄기",
     '    if len(rc_toks) == 1:',
     '    if False:'),
    ("GA P2-2 _check_rerun_child_input: 자식 입력 mixing_beta 대조 끄기",
     '    if not math.isfinite(mb_in) or abs(mb_in - float(mb_decl)) > 1e-12:',
     '    if False:'),
    ("GA P2-3 CLI: allow_abbrev=False 끄기(축약 옵션 허용으로 후퇴)",
     r'    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], allow_abbrev=False)',
     r'    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])'),
    ("GA P2-3 CLI: 누락 인수 다음 옵션 오소비 방지(_looks_like_opt) 끄기",
     '                if i + 1 < n and not _looks_like_opt(argv[i + 1]):',
     '                if i + 1 < n:'),
    ("GA P2-3 CLI: JSON 배타 임시파일(mkstemp) 대신 고정 .tmp_json 쓰기로 후퇴",
     '                _atomic_write_text(a.json, jtxt, encoding="utf-8")',
     '                jtmp_b = a.json + ".tmp_json"; open(jtmp_b, "w", encoding="utf-8").write(jtxt); os.replace(jtmp_b, a.json)'),
    # ── GD R9 회귀 변이 ──
    ("GD P0-1 _inspect_force_blocks: Writing/BFGS 조기 break 복원(구 R8 결함 회귀)",
     '            if _F_BLOCK_END.match(ln):',
     '            if _F_BLOCK_END.match(ln) or "Writing all to output data dir" in ln:\n                break\n            if False:'),
    ("GD P0-1 _inspect_force_blocks: Total force 1차 힘 유클리드 노름 일치 검사 끄기",
     '                        if abs(math.hypot(*vecs) - total_val) > tol:',
     '                        if False:'),
    ("GD P1-1 r1_check: 전 주기 힘 블록 완결성(힘 블록 누락/불완전) 거부 끄기",
     '               ("힘 블록 누락/불완전", bool(r.get("bfgs_scf_cycles") is not None and has_f_counts and r.get("n_force_blocks_pre", r.get("n_force_blocks", 0)) != r.get("bfgs_scf_cycles"))),',
     '               ("힘 블록 누락/불완전", False),'),
    ("GD P1-1 _inspect_force_blocks: Total force 유한값(_F_TOTAL_VAL) 검사 끄기",
     '                    mt = _F_TOTAL_VAL.match(ln)\n                    if not mt:\n                        anomalous = True\n                        corrupt = True',
     '                    mt = _F_TOTAL_VAL.match(ln)\n                    if not mt:\n                        total_val = None'),
    ("GD P1-2 parse_relax_out: bfgs failed 요약 계수(bfgs_fail_lines) 끄기",
     '    bfgs_fail_lines = len(_BFGS_FAIL_ANY.findall(t))',
     '    bfgs_fail_lines = 0'),
    ("GD P1-2 parse_relax_out: bfail 에너지 수 대조(pre_e_valid == bf_k) 끄기",
     '            and pre_e_valid == bf_k and pre_e_raw == bf_k',
     '            and True'),
    ("GD P1-2 _has_later_ionic_trace: bfgs failed 흔적 검출 끄기",
     '                   "bfgs converged", "bfgs failed", "maximum number of steps has been reached"):\n        if marker in out_txt:\n            return True\n    if re.search(r"\\bbfgs\\s+(?:converged|failed)\\b", out_txt, re.I):\n        return True',
     '                   "bfgs converged", "maximum number of steps has been reached"):\n        if marker in out_txt:\n            return True'),
    ("GD P0-1 _inspect_force_blocks: 블록 종료(closed) 뒤 여분 힘행/합계 거부 끄기",
     '            if closed:\n                if _F_ATOM_HDR.match(ln) or _CYC_TOTAL_FORCE.match(ln) or _F_CONTRIB_HDR.match(ln):\n                    anomalous = True\n                    corrupt = True\n                continue',
     '            if closed:\n                break'),
    ("GD P1-3 _check_rerun_child_input: mixing_beta 같은 줄 추가 키워드 거부(fullmatch) 끄기",
     '    m_mb = re.fullmatch(r"    mixing_beta  =\\s*([+-]?\\d+(?:\\.\\d+)?(?:[eEdD][+-]?\\d+)?)\\s*,?\\s*(?:!.*)?", mb_lines[0], flags=re.I)',
     '    m_mb = re.match(r"    mixing_beta  =\\s*([+-]?\\d+(?:\\.\\d+)?(?:[eEdD][+-]?\\d+)?)", mb_lines[0], flags=re.I)'),
    ("GD P1-3 _check_rerun_child_input: prefix 같은 줄 추가 키워드 거부(fullmatch) 끄기",
     '    m_pref = re.fullmatch(r"    prefix      =\\s*\'([^\']*)\'\\s*,?\\s*(?:!.*)?", pref_lines[0], flags=re.I)',
     '    m_pref = re.match(r"    prefix      =\\s*\'([^\']*)\'", pref_lines[0], flags=re.I)'),
    ("GD P1-3 _check_rerun_child_input: outdir 같은 줄 추가 키워드 거부(fullmatch) 끄기",
     '    m_outd = re.fullmatch(r"    outdir      =\\s*\'([^\']*)\'\\s*,?\\s*(?:!.*)?", outd_lines[0], flags=re.I)',
     '    m_outd = re.match(r"    outdir      =\\s*\'([^\']*)\'", outd_lines[0], flags=re.I)'),
    ("GD P1-3 _input_rows: 고정 원자 플래그(0 0 0) 등 허용 외 토큰 거부 끄기",
     '        row = _pos_line(ln)\n        if row is None:\n            raise ValueError(f"입력 ATOMIC_POSITIONS 좌표 줄 형식 오류 (허용 외 토큰/고정 플래그 금지: {ln.strip()[:60]})")',
     '        t_ir = ln.split(); row = (t_ir[0], [float(x) for x in t_ir[1:4]])'),
    ("GD P2 _verify_parent_stopped: 빈 rc= / 공백 rc= 0 엄격 매칭 끄기",
     '    rc_toks = list(re.finditer(r"(?<![A-Za-z0-9_])rc\\s*=", tail_st, flags=re.I))',
     '    rc_toks = list(re.finditer(r"(?:^|\\s)rc=[^\\s()]+", tail_st))'),
    # ── GG R10 회귀 변이 ──
    ("GG P1-1 parse_relax_out: force_hdr_ok 힘 헤더 전무 허용 우회 복원",
     '        force_hdr_ok = all(c["n_force_hdr"] == 1 for c in cycles)',
     '        force_hdr_ok = (not any(c["has_force_hdr"] for c in cycles)) or all(c["n_force_hdr"] == 1 for c in cycles)'),
    ("GG P1-1 parse_relax_out: nat_header_ok 헤더 원자 수 대조 끄기",
     '    r["nat_header_ok"] = bool(hdr_p["nat"] is not None and hdr_p["nat"] >= 1 and (exp_nat is None or hdr_p["nat"] == exp_nat))',
     '    r["nat_header_ok"] = True'),
    ("GG P1-1 r1_check: relax 헤더 원자 수(nat_header_ok) 거부 끄기",
     '               ("출력 머리 원자 수(number of atoms/cell) 누락/불일치", r.get("nat_header_ok") is False),',
     '               ("출력 머리 원자 수(number of atoms/cell) 누락/불일치", False),'),
    ("GG P1-1 r1_check: relax 전 주기 힘 블록 필수화 끄기 (pre_force_headers > 0 우회 복원)",
     '               ("힘 블록 누락/불완전", bool(r.get("bfgs_scf_cycles") is not None and has_f_counts and r.get("n_force_blocks_pre", r.get("n_force_blocks", 0)) != r.get("bfgs_scf_cycles"))),',
     '               ("힘 블록 누락/불완전", bool(r.get("pre_force_headers", 0) > 0 and r.get("bfgs_scf_cycles") is not None and has_f_counts and r.get("n_force_blocks_pre", r.get("n_force_blocks", 0)) != r.get("bfgs_scf_cycles"))),'),
    ("GG P1-1 r1_check: scf tprnfor=.true. 힘 블록 필수화 끄기 (pre_force_headers > 0 우회 복원)",
     '            (want_f or r.get("pre_force_headers", 0) > 0)',
     '            (r.get("pre_force_headers", 0) > 0)'),
    ("GG P1-1 r1_check: scf 헤더 원자 수(nat_header_ok) 거부 끄기",
     '            ("SCF 미수렴", scf_unconv),\n            ("출력 머리 원자 수(number of atoms/cell) 누락/불일치", r.get("nat_header_ok") is False),',
     '            ("SCF 미수렴", scf_unconv),\n            ("출력 머리 원자 수(number of atoms/cell) 누락/불일치", False),'),
    ("GG P1-1 _read_stress: stress SCF tprnfor=.true. 힘 블록 필수화(stress_expect_forces) 끄기",
     '    stress_expect_forces = bool(_input_meta(in_txt).get("tprnfor")) if in_txt else True',
     '    stress_expect_forces = False'),
    ("GG P1-2 _scan_rerun_namelist: namelist 소속 검사 끄기 (위치 이동 허용으로 후퇴)",
     '            if cur_nl == req_nl[k] and ln.startswith(req_pfx[k]):',
     '            if ln.startswith(req_pfx[k]):'),
    ("GG P1-2 _check_rerun_child_input: 제자리(같은 줄·순서) 정규화 대조 끄기",
     '    if c_scan["norm"] != p_scan["norm"]:',
     '    if [x for x in c_scan["norm"] if not x.startswith("__RERUN_NORM_")] != [x for x in p_scan["norm"] if not x.startswith("__RERUN_NORM_")]:'),
    ("GG P2 parse_relax_out: 통합 대소문자/공백 BFGS 실패 후보 탐지(_BFGS_FAIL_ANY) 끄기",
     r'_BFGS_FAIL_ANY = re.compile(r"\bbfgs\s+failed\b", re.I)',
     r'_BFGS_FAIL_ANY = re.compile(r"bfgs failed")'),
    ("GG P2 parse_relax_out: bfgs_steps <= bfgs_scf_cycles 상한 검사 끄기",
     '        bfgs_steps_ok = (0 <= r["bfgs_steps"] <= r["bfgs_scf_cycles"]',
     '        bfgs_steps_ok = (0 <= r["bfgs_steps"]'),
    ("GG P2 parse_relax_out: bfgs_steps <= nstep_lim 상한 검사 끄기",
     '                         and (nstep_lim is None or r["bfgs_steps"] <= nstep_lim))',
     '                         and True)'),
    ("GG P2 parse_relax_out: bfail bfgs_steps <= bf_k 상한 검사 끄기",
     '        bfgs_steps_ok = (0 <= bf_s_i <= bf_k_i',
     '        bfgs_steps_ok = (0 <= bf_s_i'),
    ("GG P2 parse_relax_out: bfail bfgs_steps <= nstep_lim 상한 검사 끄기",
     '                         and (nstep_lim is None or bf_s_i <= nstep_lim))',
     '                         and True)'),
    # ── GL R7 · R8 (2026-12-16) — PP 줄 꼴 · 출처 · 구 러너 회수 폴더 손 영수증 ──
    ("GL R7 _PP_SRC_RE: 머리 빈칸을 한 칸으로 (전 판 꼴)",
     r'_PP_SRC_RE = re.compile(r"PseudoPot\.[ \t]*#[ \t]*\d+',
     r'_PP_SRC_RE = re.compile(r"PseudoPot\. # \d+'),
    # (12-16 전수: 'CR 못 읽음' 변이는 같은 뜻 — 출력을 글 꼴로 열어 \r\n · \r 이 \n 으로 바뀐 뒤 정규식에 온다 · CRLF 양성 칸은 selftest 에 있다 → 아래로 바꿈)
    ("GL R7 _PP_SRC_RE: 경로가 머리 다음 줄이 아니어도 읽음 (같은 줄 · 빈 줄 끼움)",
     r'read from file:[ \t]*\r?\n[ \t]*(\S+)',
     r'read from file:\s*(\S+)'),
    ("GL R7 _PP_SRC_RE: 빈 경로 허용 (\\S*)",
     r'[ \t]*(\S+)[ \t]*(?:\r?\n|$)")',
     r'[ \t]*(\S*)[ \t]*(?:\r?\n|$)")'),
    ("GL R7 _PP_SRC_RE: 경로 뒤 줄 끝 안 봄",
     r'[ \t]*(\S+)[ \t]*(?:\r?\n|$)")',
     r'[ \t]*(\S+)[ \t]*")'),
    ("GL R7 _PP_HEAD_RE: 머리 빈칸 한 칸만 셈",
     r'_PP_HEAD_RE = re.compile(r"PseudoPot\.\s*#")',
     r'_PP_HEAD_RE = re.compile(r"PseudoPot\. #")'),
    ("GL R7 _NTYP_OUT_RE: 출력 원소 수 줄 못 읽음",
     r'_NTYP_OUT_RE = re.compile(r"(?m)^[ \t]*number of atomic types',
     r'_NTYP_OUT_RE = re.compile(r"(?m)^[ \t]*number of atomic typez'),
    ("GL R7 _NTYP_IN_RE: 주석 '!' 뒤도 읽음",
     r'_NTYP_IN_RE = re.compile(r"(?im)^[^!\n]*?',
     r'_NTYP_IN_RE = re.compile(r"(?im)^.*?'),
    ("GL R7 _NTYP_IN_RE: 앞 글자 경계 빼기 (xntyp 도 읽음)",
     r'(?<![A-Za-z0-9_])ntyp[ \t]*=',
     r'ntyp[ \t]*='),
    ("GL R7 _QE_SUMMARY_RE: 원소 수 줄 하나로 줄임 (전자 수 · 컷오프 줄로 QE 출력을 못 가림)",
     r'(?:number of atomic types|number of electrons|number of Kohn-Sham states|kinetic-energy cutoff|"',
     r'(?:number of atomic types)|(?:never-matches|"'),
    ("GL R7 _pp_source_reasons: 머리 수 ≠ 읽은 수 검사 끄기",
     '    if n_head != len(paths):',
     '    if False:'),
    ("GL R7 _pp_source_reasons: QE 출력 가림을 PP 머리로만",
     '    if n_head or _QE_SUMMARY_RE.search(txt):',
     '    if n_head:'),
    ("GL R7 _pp_source_reasons: 원소 수 없는데 PP 0 거부 끄기 (or not paths)",
     '        if len(want) > 1 or (want and len(paths) not in want) or not paths:',
     '        if len(want) > 1 or (want and len(paths) not in want):'),
    ("GL R7 _pp_source_reasons: 원소 수 갈림 거부 끄기",
     '        if len(want) > 1 or (want and len(paths) not in want) or not paths:',
     '        if (want and len(paths) not in want) or not paths:'),
    ("GL R7 _pp_source_reasons: PP 수 ≠ 원소 수 거부 끄기",
     '        if len(want) > 1 or (want and len(paths) not in want) or not paths:',
     '        if len(want) > 1 or not paths:'),
    # (12-16 전수: 전 판 바꿈 '[] or findall("") or findall(…)' 은 원래 식과 같은 값이라 같은 뜻 변이였다 → 정말 안 읽게 바꿈)
    ("GL R7 _pp_source_reasons: 입력 ntyp 안 읽음",
     '                want.update(int(x) for x in _NTYP_IN_RE.findall(',
     '                0 and want.update(int(x) for x in _NTYP_IN_RE.findall('),
    ("GL R7 _pp_source_reasons: 잡 이름에서 실제 경로 이름 빼기 (이어 돌리기 링크)",
     '    names = {os.path.basename(os.path.normpath(os.path.abspath(job_dir))), os.path.basename(os.path.realpath(job_dir))}',
     '    names = {os.path.basename(os.path.normpath(os.path.abspath(job_dir)))}'),
    ("GL R7 _pp_source_reasons: 잡 이름에서 주어진 경로 이름 빼기",
     '    names = {os.path.basename(os.path.normpath(os.path.abspath(job_dir))), os.path.basename(os.path.realpath(job_dir))}',
     '    names = {os.path.basename(os.path.realpath(job_dir))}'),
    ("GL R7 _pp_path_label: ~user/ 도 받음",
     '    if not (p.startswith("/") or p.startswith("~/")):',
     '    if not (p.startswith("/") or p.startswith("~")):'),
    ("GL R7 _pp_path_label: '.' 칸 받음",
     '    if any(x in ("", ".", "..") for x in parts):',
     '    if any(x in ("", "..") for x in parts):'),
    ("GL R7 _pp_path_label: 빈 칸 ('//') 받음",
     '    if any(x in ("", ".", "..") for x in parts):',
     '    if any(x in (".", "..") for x in parts):'),
    ("GL R7 사후 검사: PP 까닭 끄기",
     '    if why_ps:\n        head = ',
     '    if False:\n        head = '),
    ("GL R7 사후 검사: 머리말 늘 'pseudo_local 밖' (꼴 깨짐과 안 가름)",
     ' if all(w.startswith("PP출처") for w in why_ps) else',
     ' if True else'),
    ("GL R7 사후 검사: 입력 ntyp 안 넘김",
     '    why_ps = _pp_source_reasons(out_path, dirpath, in_path)',
     '    why_ps = _pp_source_reasons(out_path, dirpath)'),
    ("GL R7 영수증 (여기): 입력 ntyp 안 넘김",
     '_pp_source_reasons(op, dirpath, ip)',
     '_pp_source_reasons(op, dirpath)'),
    ("GL R8 _legacy_parent_carried: 전 판 순서 (--legacy_proof 면 먼저 None)",   # (12-17 GM: 이 단계 영수증 검사가 _runner_records 줄로 합쳐져 그 줄 앞을 본다)
     '    if not _legacy_mode(cdir):\n        return None\n    # 그 단계 영수증 (GL R8)',
     '    if legacy_proof or not _legacy_mode(cdir):\n        return None\n    # 그 단계 영수증 (GL R8)'),
    ("GL R8 _legacy_parent_carried: 구 러너 폴더 손 영수증 거부 끄기 (12-17 GM: 합친 줄에서 이 단계 기록만 빼고 봄)",
     '    if _runner_records(cdir):   # 2026-12-17 리뷰 GM P2-e',
     '    if [x for x in _runner_records(cdir) if not x.startswith(ct + ".")]:   # 2026-12-17 리뷰 GM P2-e'),
    ("GL R8 _legacy_parent_carried: --legacy_proof 면 증명 길 안 감 끄기",
     '    if legacy_proof or not os.path.lexists(os.path.join(cdir, LEGACY_PROOF_FILE)):',
     '    if not os.path.lexists(os.path.join(cdir, LEGACY_PROOF_FILE)):'),
    ("GL R8 _check_runner_status: 구 러너 폴더 손 영수증 거부 끄기",
     '    if hand:   # 2026-12-16 리뷰 GL R8',
     '    if False:   # 2026-12-16 리뷰 GL R8'),
    ("GL R8 _check_runner_status: 손 사후 검사 (.postcheck) 는 안 셈",   # (12-17 GM: _runner_records 가 같은 글을 써서 줄 앞을 더 넣는다)
     'os.listdir(dirpath) if fn.endswith((".receipt", ".postcheck"))',
     'os.listdir(dirpath) if fn.endswith(".receipt")'),
    ("GL R8 _check_runner_status: 현행 폴더 영수증도 손 영수증으로",
     'if _legacy_mode(dirpath) else []',
     'if True else []'),
    # ── GM (2026-12-17) — P1-3 합 · P1-2 PP 파일 이름 · P2-e 손 증명 길 · P2-g 장부 경로 ──
    # (P1-3 셋과 GN P1-3 _dot 하나는 python 3.11 에서만 빨개진다 — 3.12 내장 sum 은 보정 합이라 이 시험 값에서 fsum 과 같다 · 변이 하네스를 3.11 로 돌린다)
    ("GM P1-3 _rmsd: 제곱합 math.fsum → sum",
     'return math.sqrt(math.fsum(d * d for d in ds) / len(ds)), max(ds)',
     'return math.sqrt(sum(d * d for d in ds) / len(ds)), max(ds)'),
    ("GM P1-3 c-scan: 변위 평균 math.fsum → sum",
     'mean_dv = [math.fsum(v[q] for v in dvs) / n_at for q in range(3)]',
     'mean_dv = [sum(v[q] for v in dvs) / n_at for q in range(3)]'),
    ("GM P1-3 c-scan: 제곱합 math.fsum → sum",
     'rmsd_d = math.sqrt(math.fsum(d * d for d in ds) / n_at)',
     'rmsd_d = math.sqrt(sum(d * d for d in ds) / n_at)'),
    ("GN P1-3 _dot: 3 성분 합 math.fsum → sum (3 축 c-scan 경계 '같음' 이 3.11 에서 탈락)",
     '    return math.fsum(x * y for x, y in zip(a, b))',
     '    return sum(x * y for x, y in zip(a, b))'),
    ("GM P1-2 _pp_source_reasons: PP 파일 이름 대조 통째로 끔",
     '    if blocks:   # 2026-12-17 리뷰 GM P1-2',
     '    if False:   # 2026-12-17 리뷰 GM P1-2'),
    ("GM P1-2 _pp_source_reasons: 입력 원소 ≠ 파일 거부 끔",
     '            if odd:\n                why.append(f"PP파일≠입력원소',
     '            if False:\n                why.append(f"PP파일≠입력원소'),
    ("GM P1-2 _pp_source_reasons: 같은 원소 블록 둘 허용",
     '                if el in seen or sp.get(el) != os.path.basename(p):',
     '                if sp.get(el) != os.path.basename(p):'),
    ("GM P1-2 _pp_source_reasons: 입력 원소를 못 읽으면 통과",
     '        if sp is None:\n            why.append("PP원소대조불가',
     '        if False:\n            why.append("PP원소대조불가'),
    ("GM P1-2 _pp_source_reasons: PSEUDO_SHA256 목록 밖 거부 끔",
     '        elif any(os.path.basename(p) not in lst for p in paths):',
     '        elif False:'),
    ("GM P1-2 _pp_source_reasons: 목록을 못 읽으면 통과",
     '        if lst is None:\n            why.append("PP목록못읽음")',
     '        if False:\n            why.append("PP목록못읽음")'),
    ("GM P1-2 _input_species: ATOMIC_SPECIES 카드 둘 허용",
     '    if len(idx) != 1:\n        return None\n    sp = {}',
     '    if not idx:\n        return None\n    sp = {}'),
    ("GM P1-2 _input_species: 원소 겹침 허용",
     '        if m.group(1) in sp:\n            return None\n        sp[m.group(1)] = m.group(2)',
     '        sp[m.group(1)] = m.group(2)'),
    ("GM P1-2 _pp_list_names: 꼴 깨진 줄 건너뜀",
     '        if not m:\n            return None\n        names.add(m.group(1))',
     '        if not m:\n            continue\n        names.add(m.group(1))'),
    ("GM P2-e _legacy_parent_carried: 다른 단계 영수증 · 사후 검사 거부 끔",
     '    if _runner_records(cdir):   # 2026-12-17 리뷰 GM P2-e',
     '    if False:   # 2026-12-17 리뷰 GM P2-e'),
    ("GM P2-e 옮겨 온 부모 손 증명 길: 부모 실행기 기록 거부 끔",
     'if legacy_proof and os.path.exists(legacy_proof) and _runner_records(cdir):',
     'if False:'),
    ("GM P2-e 여기 손 증명 길: 이 폴더 실행기 기록 거부 끔",
     '        if legacy_proof and _runner_records(dirpath):',
     '        if False:'),
    ("GM P2-e _runner_records: 못 읽으면 없음으로",
     '    except OSError:\n        return ["?"]',
     '    except OSError:\n        return []'),
    ("GM P2-e _runner_records: .postcheck 안 셈",
     '        return sorted(fn for fn in os.listdir(d) if fn.endswith((".receipt", ".postcheck")))',
     '        return sorted(fn for fn in os.listdir(d) if fn.endswith(".receipt"))'),
    ("GM P2-g _stage2_ledger_path: 시험 스위치 없이도 GB_RELAX_LEDGER 받음",
     '        if os.environ.get(LEDGER_TEST_SWITCH) != "1":',
     '        if False:'),
    ("GM P2-g _stage2_ledger_path: 시험 스위치 값 아무거나 받음 ('0' 도)",
     '        if os.environ.get(LEDGER_TEST_SWITCH) != "1":',
     '        if not os.environ.get(LEDGER_TEST_SWITCH):'),
    # ── 카드 개정 7 (2026-12-23) — 정상 종료의 실측 메모리는 기록만 · 두 번째 다시 돌리기 (010r2) 판독 ──
    ("개정 7 R0: 옛 규칙 (정상으로 끝나도 실측이 걸림)", "    over_stops = over and not ended", "    over_stops = over"),
    ("개정 7 R0: 실측이 늘 기록만", "    over_stops = over and not ended", "    over_stops = False"),
    ("개정 7 R0: 결정 번호 빼기", 'if over_stops else f"정상으로 끝난 잡이라 기록만 (판정에 안 쓴다 · {R0_PEAK_DECISION})"', 'if over_stops else "정상으로 끝난 잡이라 기록만"'),
    ("개정 7 두 번째: r1 에서 걸려도 되는 게이트 넓히기", 'SECOND_R1_STOPS = {"runner_status", ', 'SECOND_R1_STOPS = {"output_geom_gb", "runner_status", '),
    ("개정 7 두 번째: r1 의 전제 게이트 하나 빼기", 'SECOND_R1_PASS = ("inputs_sha256", "carried_sha256", ', 'SECOND_R1_PASS = ("inputs_sha256", '),
    ("개정 7 두 번째: r1 첫 SCF 출처를 전제에서 빼기", 'for k in SECOND_R1_PASS + (f"first_scf_from_{O}",)', "for k in SECOND_R1_PASS"),
    ("개정 7 두 번째: PP 목록이 같은지 안 봄", '                                             expected_pp_sha=_sha_file(os.path.join(dirpath, "PSEUDO_SHA256")))', "                                             expected_pp_sha=None)"),
    ("개정 7 두 번째: r1 끝 코드 안 봄", 'os.path.join(d1, O + ".out"), done_rc=4,', 'os.path.join(d1, O + ".out"), done_rc=None,'),
    ("개정 7 두 번째: ibb 원본 지문 대신 가린 회수본 지문", '        src["out_sha"] = re.search(', '        src["out_sha_"] = re.search('),
    ("개정 7 두 번째: STATE.txt 대조 빼기", '        texts["STATE.txt"] = r2.state_txt(', '        _ = r2.state_txt('),
    ("개정 7 두 번째: 줄 끝 (CRLF) 을 안 가림", 'encoding="utf-8", newline="").read()   # noqa: E731\n    try:\n        led', 'encoding="utf-8").read()   # noqa: E731\n    try:\n        led'),
    ("개정 7 두 번째: 구조를 읽은 자리만 보고 전하밀도는 안 봄", '("The initial density is read from file :", sv + "charge-density")):', "):"),
    ("개정 7 판독: 옮겨 온 입계 이완을 r1 이 아니라 r2 의 부모로 봄", 'man=(sec and sec["man1"]) or man)', "man=man)"),
    ("개정 7 판독: r1 의 첫 SCF 를 안 이음", '                first[t] = dict(sec["first"])', "                pass"),
    ("개정 7 판독: 출처가 틀려도 첫 SCF 게이트를 통과로", 'gates[f"first_scf_from_{t}"] = {"pass": sec["pass"], "tag"', 'gates[f"first_scf_from_{t}"] = {"pass": True, "tag"'),
    ("개정 7 판독: count 3 이상만 새 길로", 'rr_meta.get("count", 0) >= 2 else None', 'rr_meta.get("count", 0) >= 3 else None'),
]

M_RUNNER = [
    # ⑥ 중복 실행 가드
    ("가드: 이 폴더 pw.x 끄기", 'if [ "$(readlink -f "/proc/$p/cwd" 2>/dev/null)" = "$RR" ]; then', "if false; then"),
    ("가드: 다른 폴더 pw.x 도 막기", 'if [ "$(readlink -f "/proc/$p/cwd" 2>/dev/null)" = "$RR" ]; then',
     'if [ "$(readlink -f "/proc/$p/cwd" 2>/dev/null)" != "$RR" ]; then'),
    ("가드: pw.x 끝 코드 6 → 0", "(PID $p · 중복 실행 가드 · 폴더는 안 건드림)\"; exit 6; fi", "(PID $p · 중복 실행 가드 · 폴더는 안 건드림)\"; exit 0; fi"),
    ("가드: running.txt 끄기", "if [ -s running.txt ]; then", "if false; then"),
    ("가드: 제 잡 번호도 막기", '  if [ "$OJ" != "${SLURM_JOB_ID:-0}" ]; then', "  if true; then"),
    ("가드: RUNNING 뒤집기", '    if echo "$SQO" | grep -q RUNNING; then', '    if ! echo "$SQO" | grep -q RUNNING; then'),
    ("가드: 쓰기 전 가드 → 쓴 뒤 (running.txt 먼저)", "RR=$(readlink -f .)", 'echo "x $(hostname) 0" > running.txt; RR=$(readlink -f .)'),
    # 멈춤 · 기록
    ("stop: STOPPED.txt 안 씀", '    echo "$2" > STOPPED.txt\n    echo "RC=$1 WALL_S=0" > done.txt', '    :\n    echo "RC=$1 WALL_S=0" > done.txt'),
    ("stop: 끝 코드 0", '  echo "$2"\n  exit "$1"\n}', '  echo "$2"\n  exit 0\n}'),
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
    # 본 런 자리 (탐침 모드 74c1bb9c 가 같은 글을 탐침 줄에 하나 더 써서 '정확히 한 번' 이 깨졌다 — 줄 머리까지 넣어 본 런 줄만 가리킨다)
    ("pw.x: -nk 1 → 2 (본 런)", '\n  "$QE_GPU_MPIRUN" --oversubscribe -np "$NGPU" "$PW" -nk 1 -in "$f"',
     '\n  "$QE_GPU_MPIRUN" --oversubscribe -np "$NGPU" "$PW" -nk 2 -in "$f"'),
    ("mpirun: -np NGPU → 1 (본 런)", '\n  "$QE_GPU_MPIRUN" --oversubscribe -np "$NGPU" "$PW"', '\n  "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$PW"'),
    # 단계 고리 · 이어 돌리기 (카드 R1 · 한 상태라도 못 넘으면 멈춘다)
    ("이어: 성공 단계 건너뛰기 끄기", 'if step_receipt_ok "$n" "$f" && ok_out "$n.out" "$c"; then echo "[$(date \'+%F %T\')] 건너뜀', 'if false; then echo "[$(date \'+%F %T\')] 건너뜀'),
    ("이어: 끝난 실패 거부 끄기", 'if finished "$n.out"; then', "if false; then"),
    ("이어: 끝난 실패 rc 4 → 0", '    if finished "$n.out"; then\n      rc=4', '    if finished "$n.out"; then\n      rc=0'),
    ("이어: 끝난 실패 뒤 다음 단계로", "(옛 실패 · 다시 안 돎)\" >> chain.log; break", "(옛 실패 · 다시 안 돎)\" >> chain.log; continue"),
    ("이어: finished 가 NOT achieved 를 안 봄", 'finished() { grep -aqE "JOB DONE|convergence NOT achieved|maximum', 'finished() { grep -aqE "JOB DONE|maximum'),
    ("이어: 덜 끝난 파일 안 옮김", '    if [ -e "$x" ]; then\n      bk="$x.incomplete_$ts"', '    if false; then\n      bk="$x.incomplete_$ts"'),
    ("이어: tmp_ 는 안 옮김", 'for x in "$n.out" "$n.err" "tmp_$n" "$n.receipt" "$n.postcheck"; do', 'for x in "$n.out" "$n.err" "$n.receipt" "$n.postcheck"; do'),
    ("gpumem 표지: 줄 번호 0", '시작 $n (gpumem 줄 $(( $(wc -l < gpumem.csv) )))" >> chain.log', '시작 $n (gpumem 줄 0)" >> chain.log'),
    ("pw.x 끝 코드 무시", 'if [ $prc -ne 0 ] || ! ok_out "$n.out" "$c"; then', 'if ! ok_out "$n.out" "$c"; then'),
    ("R1 무시 (끝 코드만)", 'if [ $prc -ne 0 ] || ! ok_out "$n.out" "$c"; then', "if [ $prc -ne 0 ]; then"),
    ("실패 rc 0 → 4 끄기", "rc=$prc; [ $rc -eq 0 ] && rc=4", "rc=$prc"),
    ("실패 뒤 다음 단계로", 'echo "[$(date \'+%F %T\')] 멈춤 $n rc=$rc" >> chain.log; break', 'echo "[$(date \'+%F %T\')] 멈춤 $n rc=$rc" >> chain.log; continue'),
    ("성공 뒤 tmp_ 안 지움 (본 런)", '\n  rm -rf "./tmp_$n"\n', "\n  :\n"),
    ("done.txt RC 0 고정 (본 런)", '\necho "RC=$rc WALL_S=$(( $(date +%s) - T0 ))" > done.txt', '\necho "RC=0 WALL_S=$(( $(date +%s) - T0 ))" > done.txt'),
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
    ("why_bad: bfgs 까닭 빼기", 'grep -aq "bfgs converged" "$1" || { w="$w · bfgs converged 없음"; c_chk="scf"; }', "true"),
    # ── FF P0-3 · P0-4 · P0-5 손 변이 ──
    ("FF P0-3 재개: 영수증 검사 끄기 (ok_out 만)", 'if step_receipt_ok "$n" "$f" && ok_out "$n.out" "$c"; then', 'if ok_out "$n.out" "$c"; then'),
    ("FF P0-3 영수증: RC=0 대조 끄기", '[ "$r_st" = "$n" ] && [ "$r_rc" = "0" ] &&', '[ "$r_st" = "$n" ] && true &&'),
    ("FF P0-3 영수증: OUT_SHA256 대조 끄기", '&& [ "$r_out" = "$cur_out" ] &&', "&& true &&"),
    ("FF P0-4 탐침: PROBE_S 상한 360 → 900", 'intin PROBE_S "$PROBE_S" 1 360', 'intin PROBE_S "$PROBE_S" 1 900'),
    ("FF P0-4 탐침: 표본0·반복0 차단 끄기", 'elif [ "${nsmp:-0}" -lt 1 ] || ! awk -v m="$smx" \'BEGIN { exit !(m > 0) }\' || [ "${it:-0}" -lt 1 ]; then', "elif false; then"),
    ("FF P0-5 경계: RUN_DIR == SRC 차단 끄기", 'case "$R_REAL/" in "$SRC_REAL/"*) echo "STOP: RUN_DIR ($R_REAL) 이 봉인 입력 폴더 SRC ($SRC_REAL) 와 같거나 그 안이다 — 봉인 폴더에 쓰지 않는다"; exit 2;; esac', ":"),
    ("FF P0-5 가드: squeue 실패 rc 체크 끄기", 'if [ "$sqrc" -ne 0 ]; then', "if false; then"),
    ("FF P0-5 백업: mv 실패 중단 끄기", 'if [ -e "$bk" ] || ! mv "$x" "$bk" || [ -e "$x" ]; then', "if false; then"),
    ("FF P0-5 대기 뒤 보조 스크립트 SHA 검사 끄기", '[ "$(sha256sum "$RUNTIME_LIB" | awk \'{print $1}\')" = "$RUNTIME_SHA256" ] || stop 3', "true || stop 3"),
    ("FF P0-5 대기 뒤 공용 PP SHA 검사 끄기", '( cd "$ESPRESSO_PSEUDO" && sha256sum -c --quiet "$RR/PSEUDO_SHA256" ) >/dev/null 2>&1 || stop 3', "true || stop 3"),
    # ── FI R2 P1-4 + FL R3 P1-4 · P1-5 대기 뒤 핀 필수화 · 실행 중 입력 재대조 · 영수증 유일 키 손 변이 ──
    ("FI P1-4 러너: EXPECTED_SUMS_SHA256 대기 뒤 검증 끄기", 'if [ "$PROBE" != 1 ] || [ "${EXPECTED_SUMS_SHA256+x}" = x ]; then', "if false; then"),
    ("FI P1-4 러너: EXPECTED_PP_SUMS_SHA256 대기 뒤 검증 끄기", 'if [ "$PROBE" != 1 ] || [ "${EXPECTED_PP_SUMS_SHA256+x}" = x ]; then', "if false; then"),
    ("FL P1-4 러너: 비탐침 EXPECTED_SUMS_SHA256 필수화 끄기 (선택으로 후퇴)", 'if [ "$PROBE" != 1 ] || [ "${EXPECTED_SUMS_SHA256+x}" = x ]; then', 'if [ "${EXPECTED_SUMS_SHA256+x}" = x ]; then'),
    ("FL P1-4 러너: 비탐침 EXPECTED_PP_SUMS_SHA256 필수화 끄기 (선택으로 후퇴)", 'if [ "$PROBE" != 1 ] || [ "${EXPECTED_PP_SUMS_SHA256+x}" = x ]; then', 'if [ "${EXPECTED_PP_SUMS_SHA256+x}" = x ]; then'),
    ("FL P1-4 러너: 단계 직전 입력/SHA256SUMS 재대조 끄기", '  [ "$(sha256sum "$RR/SHA256SUMS" | awk \'{print $1}\')" = "$SUMS_FILE_SHA" ] &&\n    [ "$SUMS_FILE_SHA" = "$EXPECTED_SUMS_SHA256" ] &&\n    sha256sum -c --quiet "$RR/SHA256SUMS" >/dev/null 2>&1 || {\n    rc=3\n    if [ "$RESUMED_RAN" = 0 ] && [ "$HAS_PREV_STATE" = 1 ]; then\n      PRESERVE_DONE=1\n      echo "[$(date \'+%F %T\')] 재개 거부 $n (단계 시작 전 입력/SHA256SUMS', '  true || {\n    rc=3\n    if [ "$RESUMED_RAN" = 0 ] && [ "$HAS_PREV_STATE" = 1 ]; then\n      PRESERVE_DONE=1\n      echo "[$(date \'+%F %T\')] 재개 거부 $n (단계 시작 전 입력/SHA256SUMS'),
    ("FL P1-5 러너: 영수증 6줄 유일 키 검사 끄기", '  [ "$(grep -c \'[^[:space:]]\' "$rp")" = 6 ] || return 1', "  true"),
    # ── FO R4 P1-3 작업 전용 불변 pseudo_local · 사후 재검증 · 오염 이력 재개 차단 손 변이 ──
    ("FO P1-3 러너: ESPRESSO_PSEUDO=$PP_LOCAL 격리 끄기", 'export ESPRESSO_PSEUDO="$PP_LOCAL"', 'export ESPRESSO_PSEUDO="$SHARED_PSEUDO"'),
    ("FO P1-3 러너: 단계 종료 뒤 pseudo_local 재검증 끄기", '  [ "$(sha256sum "$RR/PSEUDO_SHA256" | awk \'{print $1}\')" = "$PP_LIST_SHA" ] &&\n    [ "$PP_LIST_SHA" = "$EXPECTED_PP_SUMS_SHA256" ] &&\n    [ "$ESPRESSO_PSEUDO" = "$PP_LOCAL" ] &&\n    pp_files_ok "$ESPRESSO_PSEUDO" || {\n    echo "TAINTED $n — 단계 종료 뒤 pseudo_local', '  true || {\n    echo "TAINTED $n — 단계 종료 뒤 pseudo_local'),
    ("FO P1-3 러너: 오염 이력(.tainted) 재개 차단 끄기", '  if [ -e "$n.tainted" ]; then', '  if false; then'),
    # ── FR R5 P0 · P1 러너 손 변이 ──
    ("FR P1 러너: 게시 전 pseudo_local chmod 0500 끄기", '  chmod 0500 "$PP_TMP" && pp_files_ok "$PP_TMP" && mv "$PP_TMP" "$PP_LOCAL"', '  chmod 0700 "$PP_TMP" && mv "$PP_TMP" "$PP_LOCAL"'),
    ("FR P1 러너: pp_mode_ro 8진 쓰기비트(stat) 검사 끄기", """    dir)  printf '%s\\n' "$m" | grep -qxE '([012])?5[0145][0145]' ;;""", '    dir)  true ;;'),
    ("FR P1 러너: pseudo_local.tainted 재개 차단 끄기", 'if [ -e pseudo_local.tainted ]; then', 'if false; then'),
    ("FR P0 러너: ok_out 마지막 이온 단계 SCF 수렴(last_scf_conv_ok) 끄기", '  last_scf_conv_ok "$1" "$2" "${3:-}" || return 1', '  true'),
    # ── FU R6 회귀 변이 ──
    ("FU P2-1 러너: last_scf_conv_ok 에너지 0개(ne == 0) 통과로 후퇴", '      if (ne == 0 || n_bad_e > 0 || missing_e || new_step_after_e || missing_prev || dup_conv || after_post_bfgs || cnum_bad || f_bad) exit 1', '      if (ne == 0) exit 0; if (n_bad_e > 0 || missing_e || new_step_after_e || missing_prev || dup_conv || after_post_bfgs || cnum_bad || f_bad) exit 1'),
    ("FU P0 러너: last_scf_conv_ok BFGS SCF cycles 수 대조 끄기", '        if (bfgs_seen != 1 || bfgs_bad || bfgs_cyc < 1 || ne != bfgs_cyc) exit 1', '        if (bfgs_seen != 1 || bfgs_bad || bfgs_cyc < 1) exit 1'),
    ("FU P1-2 러너: 실패 단계 사후 무결성 증명(write_step_postcheck) 기록 끄기", '    write_step_postcheck "$n" "$f" "$rc" || rm -f "$n.postcheck"', '    rm -f "$n.postcheck"'),
    # ── FX R7 회귀 변이 ──
    ("FX P1-1 러너: last_scf_conv_ok 최종좌표 뒤 에너지/힘 차단 끄기", '        if (calc == "relax" && (post_fin_e > 0 || post_fin_f > 0 || post_fin_conv > 0)) exit 1', '        if (0) exit 1'),
    ("FX P1-1 러너: last_scf_conv_ok BFGS 총계 누락/0 거부(bfgs_bad) 끄기", '        if (bfgs_seen != 1 || bfgs_bad || bfgs_cyc < 1 || ne != bfgs_cyc) exit 1\n        if (pre_pos != ne - 1', '        if (bfgs_cyc > 0 && ne != bfgs_cyc) exit 1\n        if (pre_pos != ne - 1'),
    ("FX P1-1 러너: last_scf_conv_ok 중복 수렴문 차단 끄기", '      if (n_conv_total != ne) exit 1', '      if (0) exit 1'),
    ("FX P1-1 러너: last_scf_conv_ok 중간 카운터 불일치(cnum_bad) 차단 끄기", '        if ((v + 0) != cnum_cnt) cnum_bad = 1', '        if (0) cnum_bad = 1'),
    ("FX P2-3 러너: 재개 거부 시 이전 done.txt 보존 끄기", '[ "$PRESERVE_DONE" = 1 ] && [ -n "$PREV_DONE" ] && printf \'%s\\n\' "$PREV_DONE" > done.txt ||', 'false ||'),
    # ── GA R8 회귀 변이 ──
    ("GA P1-1 러너: last_scf_conv_ok 다중 SCF 중간 좌표 필수(pre_pos != ne - 1) 끄기", '        if (pre_pos != ne - 1 || missing_mid_pos) exit 1', '        if (pre_pos > 0 && pre_pos != ne - 1) exit 1'),
    ("GA P1-1 러너: last_scf_conv_ok 다중 SCF 경계 카운터 필수(cnum_cnt != ne - 1) 끄기", '        if (cnum_cnt != ne - 1 || missing_mid_cnum) exit 1', '        if (cnum_cnt > 0 && cnum_cnt != ne - 1) exit 1'),
    ("GA P0-1 러너: last_scf_conv_ok 단일 헤더 중복 원자힘행/복수 합계(f_bad) 차단 끄기", '      if (ne == 0 || n_bad_e > 0 || missing_e || new_step_after_e || missing_prev || dup_conv || after_post_bfgs || cnum_bad || f_bad) exit 1', '      if (ne == 0 || n_bad_e > 0 || missing_e || new_step_after_e || missing_prev || dup_conv || after_post_bfgs || cnum_bad) exit 1'),
    ("GA P2-1 러너: 조기 재개 거부(stop) 시 기존 done/STOP 보존 끄기", '  if [ "$RESUMED_RAN" = 0 ] && [ "$HAS_PREV_STATE" = 1 ]; then\n    echo "[$(date \'+%F %T\')] 재개 거부 (rc=$1 · 기존 done/STOP 보존): $2" >> resume_refused.log', '  if false; then\n    echo "[$(date \'+%F %T\')] 재개 거부 (rc=$1 · 기존 done/STOP 보존): $2" >> resume_refused.log'),
    # ── GD R9 회귀 변이 ──
    ("GD P1-1 러너: last_scf_conv_ok close_force_blk 합계/원자수 완결성 검사 끄기", '      if (f_tot_in_blk != 1) f_bad = 1\n      if (!f_atom_seen || f_last_idx < 1) f_bad = 1\n      if (nat > 0 && f_last_idx != nat) f_bad = 1', '      if (0) f_bad = 1'),
    ("GD P1-1 러너: last_scf_conv_ok number of atoms/cell(nat) 원자 수 대조 끄기", '        else nat = nv', '        else nat = 0'),
    ("GD P1-1 러너: last_scf_conv_ok Total force 노름 불일치 거부 끄기", '              if (fdiff > ftol) f_bad = 1', '              if (0) f_bad = 1'),
    ("GD P1-2 러너: last_scf_conv_ok 이중 bfgs failed 거부 끄기", '    tolower($0) ~ /bfgs[ \\t]+failed/ {\n      close_force_blk()\n      bfgs_bad = 1\n      next\n    }', '    tolower($0) ~ /bfgs[ \\t]+failed/ { next }'),
    ("GD P2 러너: 조기 재개 백업 mv 실패 시 기존 done/STOP 보존 끄기", '        if [ "$RESUMED_RAN" = 0 ] && [ "$HAS_PREV_STATE" = 1 ]; then\n          PRESERVE_DONE=1\n          echo "[$(date \'+%F %T\')] 재개 거부 $n (덜 끝난 $x 백업 이동 실패 · 원본/기존 done·STOP 보존: ${PREV_DONE:-없음})" >> resume_refused.log', '        if false; then\n          PRESERVE_DONE=1\n          echo "[$(date \'+%F %T\')] 재개 거부 $n (덜 끝난 $x 백업 이동 실패 · 원본/기존 done·STOP 보존: ${PREV_DONE:-없음})" >> resume_refused.log'),
    # ── GG R10 회귀 변이 ──
    ("GG P1-1 러너: last_scf_conv_ok nat < 1(헤더 누락) 차단 끄기", '      if (nat_bad || nat < 1) exit 1', '      if (nat_bad) exit 1'),
    ("GG P1-1 러너: last_scf_conv_ok exp_nat 대조 차단 끄기", '      if (exp_nat > 0 && nat != exp_nat) exit 1', '      if (0) exit 1'),
    ("GG P1-1 러너: last_scf_conv_ok exp_f==1 힘 블록 필수화 끄기 (n_f > 0 우회 복원)", '      if ((exp_f == 1 || n_f > 0) && n_f != ne) exit 1', '      if (n_f > 0 && n_f != ne) exit 1'),
    ("GG P2 러너: last_scf_conv_ok 대소문자/다중공백 bfgs failed 통합 차단 끄기", '    tolower($0) ~ /bfgs[ \\t]+failed/ {', '    /bfgs failed/ {'),
    ("GG P2 러너: last_scf_conv_ok bfgs steps > scf cycles 상한 차단 끄기", '        if (bc < 1 || bsv < 0 || bsv > bc || (exp_nstep > 0 && bsv > exp_nstep)) bfgs_bad = 1', '        if (bc < 1 || (exp_nstep > 0 && bsv > exp_nstep)) bfgs_bad = 1'),
    ("GG P2 러너: last_scf_conv_ok bfgs steps > exp_nstep 상한 차단 끄기", '        if (bc < 1 || bsv < 0 || bsv > bc || (exp_nstep > 0 && bsv > exp_nstep)) bfgs_bad = 1', '        if (bc < 1 || bsv < 0 || bsv > bc) bfgs_bad = 1'),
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
    ("멈춤 줄 끄기", '[ -e STOPPED.txt ] && echo "⚠ 멈춤', 'false && echo "⚠ 멈춤'),
    ("판정 gates 끄기", 'elif [ "${VERDICT:-}" = gates ]; then', "elif false; then"),
    ("판정: 단계 모두 통과로", 'elif ok_out "$n.out" "$(calc_of "$f")"; then k=$((k+1))', "elif true; then k=$((k+1))"),
    ("판정: 안 돎을 걸림으로", 'if [ ! -s "$n.out" ]; then nol="$nol $n"', 'if false; then nol="$nol $n"'),
    ("판정: ✅ 늘", '$([ "$k" = "$kt" ] && echo " ✅")', '$([ "$k" -ge 0 ] && echo " ✅")'),
    ("판정: R0 결과 빼기", '$([ -s r0_gate.txt ] && echo " · R0 $(sed -nE \'s/.*RESULT=([^ ]+).*/\\1/p\' r0_gate.txt)") · 값 · 나머지 게이트는', ' · 값 · 나머지 게이트는'),
    # ── FF P0-4 감시 탐침 일관성 손 변이 ──
    ("FF P0-4 감시: 단계 오류/멈춤 검사 끄기", 'elif [ "${kt2:-0}" -eq 0 ] || [ "${kbad:-0}" -gt 0 ] || [ "${badstep:-0}" -gt 0 ]; then', "elif false; then"),
    ("FF P0-4 감시: 끝 줄 ≠ 단계 최대 검사 끄기", 'elif ! printf \'%s\\n\' "$per" | grep -qxE \'[0-9]+(\\.[0-9]+)?\' || ! awk -v p="$per" -v s="$smax" \'BEGIN { d = p - s; if (d < 0) d = -d; exit !(d <= 0.005001) }\'; then', "elif false; then"),
    ("FF P0-4 감시: 단계 R0_GB 계산식 검사 끄기", 'if (diff > 0.005001) { bads++; next }', "if (0) { bads++; next }"),
    ("FF P0-4 감시: ITER=0·SMI=0 검사 끄기", 'if (v["ERR"] != "" || (v["END"] != "시간끝" && v["END"] != "스스로끝") || ldiff > 1e-6 || it < 1 || smi <= 0 || est <= 0 || r0 <= 0) { bads++; next }', "if (0) { bads++; next }"),
    # ── FI R2 P1-6 감시 탐침/본계산 손 변이 ──
    ("FI P1-6 감시 탐침: 기대 STEP 집합 대조 끄기", '      elif [ "$step_mismatch" -ne 0 ]; then', "      elif false; then"),
    ("FI P1-6 감시 탐침: STEP NGPU ↔ 끝 줄 NGPU 대조 끄기", '      elif [ -z "$fngpu" ] || [ "${ngbad:-0}" -gt 0 ]; then', "      elif false; then"),
    ("FI P1-6 감시 본계산: STOPPED/done RC≠0/영수증 보류 끄기", '      if [ -n "$hold_why" ]; then', "      if false; then"),
    ("FI P1-6 감시 본계산: 영수증 OUT_SHA256 대조 끄기", '  [ "$r_st" = "$n" ] && [ "$r_rc" = "0" ] && [ "$r_in" = "$cur_in" ] && [ "$r_out" = "$cur_out" ]', '  [ "$r_st" = "$n" ] && [ "$r_rc" = "0" ] && [ "$r_in" = "$cur_in" ]'),
    ("FI P1-6 감시 본계산: done.txt 없음 보류 끄기", '  elif [ "$alive" = 0 ] && { [ "${VERDICT:-}" = gates ] || [ -e STOPPED.txt ]; }; then', "  elif false; then"),
    # ── FL R3 P2-8 감시 6키 영수증 · SHA256SUMS 기대 입력 · 빈 STOPPED · 중복 RC · 자동 gates 손 변이 ──
    ("FL P2-8 감시: 영수증 PP_SHA256 64hex 검사 끄기", "  printf '%s' \"$r_pp\" | grep -qxE '[0-9a-f]{64}' || return 1", "  true"),
    ("FL P2-8 감시: SHA256SUMS 기대 단계 집합 검사 끄기", '      if [ -e SHA256SUMS ] || [ -e r0_gate.txt ] || [ -e manifest.json ]; then', '      if false; then'),
    ("FL P2-8 감시: 빈 STOPPED.txt (-e) 보류 끄기 (-s 로 후퇴)", '      [ -e STOPPED.txt ] && hold_why=', '      [ -s STOPPED.txt ] && hold_why='),
    ("FL P2-8 감시: done.txt 중복 RC 차단 끄기", '      if [ "$(grep -c \'[^[:space:]]\' done.txt)" = 1 ] && [ "$(grep -oE \'(^|[[:space:]])RC=\' done.txt | wc -l)" = 1 ]; then\n        drc=$(awk', '      if true; then\n        drc=$(awk'),
    ("FL P2-8 감시: r0_gate.txt 자동 VERDICT=gates 끄기", '  [ -z "$VERDICT" ] && [ -z "${E_REF:-}" ] && [ -s r0_gate.txt ] && VERDICT=gates', "  :"),
    # ── FO R4 P1-3/P2 감시 빈 SHA256SUMS · 오염 표지(.tainted) 손 변이 ──
    ("FO P2 감시: 빈 SHA256SUMS 보류 끄기", '          hold_why="${hold_why:+$hold_why · }SHA256SUMS 없음/비어 있음"', '          :'),
    ("FO P1-3 감시: 오염 표지(*.tainted) 보류 끄기", '        hold_why="${hold_why:+$hold_why · }PP/입력 변조 이력:$tf"', '        :'),
    # ── FR R5 P0 · P2 감시 손 변이 ──
    ("FR P0 감시: ok_out 마지막 이온 단계 SCF 수렴(last_scf_conv_ok) 끄기", '  last_scf_conv_ok "$1" "$2" "${3:-}" || return 1', '  true'),
    ("FR P2 감시 탐침: 실패 done RC!=0 보류 끄기", '      if [ "$p_bad_done" -ne 0 ]; then', '      if false; then'),
    ("FR P2 감시 탐침: 요약 줄(NGPU=) 중복 보류 끄기", '      elif [ "$badline" -ne 0 ]; then', '      elif false; then'),
    ("FR P2 감시 탐침: STEP 줄 중복 키 거부 끄기", '      if (kk in v) { dupk = 1; break }', '      if (0) { dupk = 1; break }'),
    ("FR P2 감시 본계산: manifest 기대 단계 집합 대조 끄기", '            elif [ "$man_steps" != "$step_files" ]; then', '            elif false; then'),
    # ── FU R6 회귀 변이 ──
    ("FU P2-1 감시: last_scf_conv_ok 에너지 0개(ne == 0) 통과로 후퇴", '      if (ne == 0 || n_bad_e > 0 || missing_e || new_step_after_e || missing_prev || dup_conv || after_post_bfgs || cnum_bad || f_bad) exit 1', '      if (ne == 0) exit 0; if (n_bad_e > 0 || missing_e || new_step_after_e || missing_prev || dup_conv || after_post_bfgs || cnum_bad || f_bad) exit 1'),
    ("FU P0 감시: last_scf_conv_ok BFGS SCF cycles 수 대조 끄기", '        if (bfgs_seen != 1 || bfgs_bad || bfgs_cyc < 1 || ne != bfgs_cyc) exit 1', '        if (bfgs_seen != 1 || bfgs_bad || bfgs_cyc < 1) exit 1'),
    ("FU P2-4 감시 탐침: ITER/수치 엄격 정규식 검사 끄기", '    if (v["NGPU"] !~ /^[0-9]+$/ || v["ITER"] !~ /^[0-9]+$/ || v["SMI_MAX_MIB"] !~ /^[0-9]+(\\.[0-9]+)?$/ || v["EST_GB"] !~ /^[0-9]+(\\.[0-9]+)?$/ || v["R0_GB"] !~ /^[0-9]+(\\.[0-9]+)?$/ || v["LIMIT_GB"] !~ /^[0-9]+(\\.[0-9]+)?$/) { bads++; next }', '    if (0) { bads++; next }'),
    # ── FX R7 회귀 변이 ──
    ("FX P1-1 감시: last_scf_conv_ok 최종좌표 뒤 에너지/힘 차단 끄기", '        if (calc == "relax" && (post_fin_e > 0 || post_fin_f > 0 || post_fin_conv > 0)) exit 1', '        if (0) exit 1'),
    ("FX P1-1 감시: last_scf_conv_ok BFGS 총계 누락/0 거부(bfgs_bad) 끄기", '        if (bfgs_seen != 1 || bfgs_bad || bfgs_cyc < 1 || ne != bfgs_cyc) exit 1\n        if (pre_pos != ne - 1', '        if (bfgs_cyc > 0 && ne != bfgs_cyc) exit 1\n        if (pre_pos != ne - 1'),
    ("FX P1-1 감시: last_scf_conv_ok 중복 수렴문 차단 끄기", '      if (n_conv_total != ne) exit 1', '      if (0) exit 1'),
    ("FX P1-1 감시: last_scf_conv_ok 중간 카운터 불일치(cnum_bad) 차단 끄기", '        if ((v + 0) != cnum_cnt) cnum_bad = 1', '        if (0) cnum_bad = 1'),
    # ── GA R8 회귀 변이 ──
    ("GA P1-1 감시: last_scf_conv_ok 다중 SCF 중간 좌표 필수(pre_pos != ne - 1) 끄기", '        if (pre_pos != ne - 1 || missing_mid_pos) exit 1', '        if (pre_pos > 0 && pre_pos != ne - 1) exit 1'),
    ("GA P1-1 감시: last_scf_conv_ok 다중 SCF 경계 카운터 필수(cnum_cnt != ne - 1) 끄기", '        if (cnum_cnt != ne - 1 || missing_mid_cnum) exit 1', '        if (cnum_cnt > 0 && cnum_cnt != ne - 1) exit 1'),
    ("GA P0-1 감시: last_scf_conv_ok 단일 헤더 중복 원자힘행/복수 합계(f_bad) 차단 끄기", '      if (ne == 0 || n_bad_e > 0 || missing_e || new_step_after_e || missing_prev || dup_conv || after_post_bfgs || cnum_bad || f_bad) exit 1', '      if (ne == 0 || n_bad_e > 0 || missing_e || new_step_after_e || missing_prev || dup_conv || after_post_bfgs || cnum_bad) exit 1'),
    # ── GD R9 회귀 변이 ──
    ("GD P1-1 감시: last_scf_conv_ok close_force_blk 합계/원자수 완결성 검사 끄기", '      if (f_tot_in_blk != 1) f_bad = 1\n      if (!f_atom_seen || f_last_idx < 1) f_bad = 1\n      if (nat > 0 && f_last_idx != nat) f_bad = 1', '      if (0) f_bad = 1'),
    ("GD P1-1 감시: last_scf_conv_ok number of atoms/cell(nat) 원자 수 대조 끄기", '        else nat = nv', '        else nat = 0'),
    ("GD P1-1 감시: last_scf_conv_ok Total force 노름 불일치 거부 끄기", '              if (fdiff > ftol) f_bad = 1', '              if (0) f_bad = 1'),
    ("GD P1-2 감시: last_scf_conv_ok 이중 bfgs failed 거부 끄기", '    tolower($0) ~ /bfgs[ \\t]+failed/ {\n      close_force_blk()\n      bfgs_bad = 1\n      next\n    }', '    tolower($0) ~ /bfgs[ \\t]+failed/ { next }'),
    # ── GG R10 회귀 변이 ──
    ("GG P1-1 감시: last_scf_conv_ok nat < 1(헤더 누락) 차단 끄기", '      if (nat_bad || nat < 1) exit 1', '      if (nat_bad) exit 1'),
    ("GG P1-1 감시: last_scf_conv_ok exp_nat 대조 차단 끄기", '      if (exp_nat > 0 && nat != exp_nat) exit 1', '      if (0) exit 1'),
    ("GG P1-1 감시: last_scf_conv_ok exp_f==1 힘 블록 필수화 끄기 (n_f > 0 우회 복원)", '      if ((exp_f == 1 || n_f > 0) && n_f != ne) exit 1', '      if (n_f > 0 && n_f != ne) exit 1'),
    ("GG P2 감시: last_scf_conv_ok 대소문자/다중공백 bfgs failed 통합 차단 끄기", '    tolower($0) ~ /bfgs[ \\t]+failed/ {', '    /bfgs failed/ {'),
    ("GG P2 감시: last_scf_conv_ok bfgs steps > scf cycles 상한 차단 끄기", '        if (bc < 1 || bsv < 0 || bsv > bc || (exp_nstep > 0 && bsv > exp_nstep)) bfgs_bad = 1', '        if (bc < 1 || (exp_nstep > 0 && bsv > exp_nstep)) bfgs_bad = 1'),
    ("GG P2 감시: last_scf_conv_ok bfgs steps > exp_nstep 상한 차단 끄기", '        if (bc < 1 || bsv < 0 || bsv > bc || (exp_nstep > 0 && bsv > exp_nstep)) bfgs_bad = 1', '        if (bc < 1 || bsv < 0 || bsv > bc) bfgs_bad = 1'),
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
        if (any(s["calc"] not in ("relax", "scf") or s.get("run", "here") != "here" for s in m["states"])
                or m["settings"].get("nstep") != g.RELAX_NSTEP or (m.get("rerun") or {}).get("count")):
            raise ValueError(f"{d.name}: 모르는 상태 · nstep · 다시 돌리기 폴더 — 재현 명령을 모른다 (이 도구에 인자를 더한다)")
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
        rig = [s["delta_A"] for s in m["states"] if s["state"] == "rigid"]
        if rig:
            a += ["--rigid_deltas", *[repr(x) for x in rig]]
        if (m.get("control") or {}).get("ref_dir"):
            a += ["--control_ref", m["control"]["ref_dir"]]
        if (m.get("g2") or {}).get("path"):
            a += ["--g2_borrow", m["g2"]["path"]]
        cmds.append((d.name, a))
    if not cmds:
        raise ValueError(f"{gold}: 봉인 폴더가 없다")
    return cmds


def _r0_filled_same(ta: str, tb: str) -> bool:
    """봉인 R0.txt (r0-fill 로 채운 NGPU 줄 = FILL_MARK 가 든 줄) 대 다시 만든 R0.txt — 채운 줄은 같은 'NGPU=<N> ' 머리만 보고 나머지 줄은 글자까지."""
    la, lb = ta.split("\n"), tb.split("\n")
    if len(la) != len(lb):
        return False
    for x, y in zip(la, lb):
        if FILL_MARK in x and x.startswith("NGPU="):
            if y.split(" ", 1)[0] != x.split(" ", 1)[0] or not y.startswith(x.split(" ", 1)[0] + " PER_CARD_GB="):
                return False
        elif x != y:
            return False
    return True


def same_tree(a: Path, b: Path) -> list:
    """두 폴더의 파일 이름 · 바이트 대조 → 다른 것 목록 (빈 목록 = 같음). a = 봉인 · b = 다시 만든 것.
    r0-fill 이 봉인의 R0.txt 를 채웠으면 (FILL_MARK) 그 NGPU 줄과 SHA256SUMS 의 R0.txt 줄만 건너뛴다 — 다른 줄 · 파일은 바이트로."""
    fa = {p.name for p in a.iterdir() if p.is_file()}
    fb = {p.name for p in b.iterdir() if p.is_file()} if b.is_dir() else set()
    diff = [f"없음 {x}" for x in sorted(fa - fb)] + [f"더 있음 {x}" for x in sorted(fb - fa)]
    filled = "R0.txt" in fa and FILL_MARK in (a / "R0.txt").read_text(encoding="utf-8")

    def drop_r0(t):
        return [ln for ln in t.split("\n") if not ln.endswith("  R0.txt")]
    for x in sorted(fa & fb):
        ba, bb = (a / x).read_bytes(), (b / x).read_bytes()
        if ba == bb:
            continue
        if filled and x == "R0.txt" and _r0_filled_same(ba.decode("utf-8"), bb.decode("utf-8")):
            continue
        if filled and x == "SHA256SUMS" and drop_r0(ba.decode("utf-8")) == drop_r0(bb.decode("utf-8")):
            continue
        diff.append(f"바이트 {x}")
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
                           capture_output=True, text=True, timeout=TIMEOUT, env=tree_env(tree))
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


def is_crash_msg(msg: str) -> bool:
    """변이 검출 사유가 정상 시험 실패가 아닌 예외/크래시 종료인지 판별 (FO P2)."""
    return msg.startswith("[예외크래시]")


def run_cmd(argv, cwd, pats, env=None) -> tuple:
    try:
        r = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=TIMEOUT, env=env)
    except subprocess.TimeoutExpired:
        return False, f"[예외크래시] 시간 초과 {TIMEOUT} s"
    ok, summ = _counts(r.stdout, pats)
    if ok and r.returncode == 0:
        return True, summ
    has_tb = ("Traceback (most recent call last):" in r.stderr) or ("Traceback (most recent call last):" in r.stdout)
    missing_counts = "줄 없음" in summ
    tail = _first_fail(r.stdout) or (r.stderr.strip().splitlines() or [""])[-1][:120]
    if r.returncode != 0 and missing_counts:
        return False, f"[예외크래시] {summ} rc={r.returncode} {tail}"
    return False, f"{summ} rc={r.returncode} {tail}"


def tree_env(t: Path, base=None) -> dict:
    """시험 환경 — 스레드 하나 · TMPDIR = 나무 안 .tmp (selftest 가 남기는 임시 폴더를 나무와 같이 지운다 · 2026-12-16)."""
    d = t / ".tmp"
    d.mkdir(exist_ok=True)
    return dict(os.environ if base is None else base, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", TMPDIR=str(d))


def tests_for(target: str, py2=None) -> list:
    """대상마다 시험 차례 — [(이름, 함수(나무) → (통과, 글))]."""
    pyt = ("파이썬 selftest", lambda t: run_cmd([sys.executable, str(t / FILES["py"]), "--selftest"], t, PY_PATS, tree_env(t)))
    gold = ("봉인 재현", lambda t: t_golden(t))
    rt = ("실행기 시험", lambda t: run_cmd(["bash", str(t / "tools/wad/test_run_gb_relax_ibb.sh")], t, ("시험",), tree_env(t)))
    wt = ("감시 selftest", lambda t: run_cmd(["bash", str(t / FILES["watch"]), "--selftest"], t, ("selftest",), tree_env(t)))
    sec = ("두 번째 잇기 판독", lambda t: run_cmd([sys.executable, str(t / "tools/wad/test_gb_second_rerun_read.py"), "-x"], t, ("두 번째",), tree_env(t)))
    seq = {"py": [pyt, gold, sec, rt], "runner": [rt], "watch": [wt, rt]}[target]
    if target == "py" and py2:
        seq.append(("파이썬 selftest (--py2 · D3)", lambda t: run_cmd([py2, str(t / FILES["py"]), "--selftest"], t, PY_PATS, tree_env(t))))
    return seq


def baseline_fail(targets, py2=None, seq=tests_for) -> list:
    """변이 없는 나무에서 대상마다 시험 차례가 다 초록인가 — [(대상, 시험 이름, 글)] (빈 목록 = 기준 초록).
    기준이 빨가면 모든 변이가 가짜 빨강이 된다 (2026-12-16: root 계정에서 실행기 시험 107/312 — root 는 pseudo_local 읽기 전용 검사를
    못 받는다 · 그대로 돌렸으면 '깨기 N/N' 이 아무것도 안 잰다)."""
    bad = []
    for k in targets:
        tree = make_tree()
        try:
            for tname, fn in seq(k, py2):
                ok, msg = fn(tree)
                if not ok:
                    bad.append((k, tname, msg))
                    break
        finally:
            shutil.rmtree(tree, ignore_errors=True)
    return bad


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
    # 시험의 임시 폴더가 나무 안으로 가고 나무와 같이 지워지는가 (2026-12-16 — 바깥 TMPDIR 에 selftest 임시 폴더가 쌓이던 것)
    probe = [sys.executable, "-c", "import tempfile; print(tempfile.mkdtemp())"]
    tt = make_tree()
    try:
        made = subprocess.run(probe, capture_output=True, text=True, env=tree_env(tt)).stdout.strip()
        old_env = dict(os.environ, OMP_NUM_THREADS="1")
        made_old = subprocess.run(probe, capture_output=True, text=True, env=old_env).stdout.strip()
        chk(bool(made) and Path(made).is_dir() and Path(made).parent == tt / ".tmp", f"[양성] 시험 환경의 임시 폴더는 나무 안 .tmp ({Path(made).parent.name})")
        chk(bool(made_old) and tt not in Path(made_old).parents, "[음성] TMPDIR 을 안 바꾼 환경 (옛 꼴) 이면 임시 폴더가 나무 밖에 생긴다 (그래서 쌓였다)")
        if made_old and tt not in Path(made_old).parents:
            shutil.rmtree(made_old, ignore_errors=True)
    finally:
        shutil.rmtree(tt, ignore_errors=True)
    chk(not Path(made).exists(), "[양성] 나무를 지우면 시험의 임시 폴더도 없다")
    # 기준 검사 (변이 없는 나무가 초록이 아니면 돌리지 않는다 · 2026-12-16 root 실행기 시험 107/312) — 시험 차례를 가짜로 바꿔 본다
    seen = []
    fake_ok = lambda k, py2: [("가짜 초록", lambda t: (seen.append(t) or True, "1/1"))]
    fake_bad = lambda k, py2: [("가짜 초록", lambda t: (True, "1/1")), ("가짜 빨강", lambda t: (False, "0/1 rc=1"))]
    chk(baseline_fail(["py", "runner"], seq=fake_ok) == [], "[양성] 기준이 다 초록이면 빈 목록")
    chk(baseline_fail(["py"], seq=fake_bad) == [("py", "가짜 빨강", "0/1 rc=1")], "[음성] 기준의 시험 하나가 빨가면 그 대상 · 시험 이름 · 글을 돌려준다")
    chk(len(seen) == 2 and not any(Path(t).exists() for t in seen), "[양성] 기준 나무는 대상마다 하나 · 끝나면 지운다")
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
        chk(r[0] is False and not is_crash_msg(r[1]), f"[음성] N/N 이어도 끝 코드 ≠ 0 이면 빨강 ({r[1]})")
        r_fail = run_cmd(["bash", "-c", "echo 'FAIL x'; echo '시험 2/3'; exit 1"], t, ("시험",))
        chk(r_fail[0] is False and not is_crash_msg(r_fail[1]), f"[양성] FO P2 정상 시험 실패(N/M 출력) 는 예외크래시로 세지 않는다 ({r_fail[1]})")
        r_cr = run_cmd([sys.executable, "-c", "raise FileNotFoundError('boom')"], t, ("selftest",))
        chk(r_cr[0] is False and is_crash_msg(r_cr[1]), f"[음성] FO P2 Traceback 예외 종료는 [예외크래시] 로 별도 집계 ({r_cr[1]})")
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
        cmd = {n: a for n, a in cm}
        chk(all(cmd[n][cmd[n].index("--rigid_deltas") + 1:cmd[n].index("--rigid_deltas") + 3] == ["8.0", "10.0"] for n in ("111_0.45", "110_0.47"))
            and "--rigid_deltas" not in cmd["010_0.25"] and "--control_ref" not in cmd["111_0.45"],
            "[양성] 재현 명령 — 111 · 110 은 --rigid_deltas 8 10 (개정 5 ②) · 010 은 강체 점 없이 --control_ref")
        # r0-fill 이 봉인 R0.txt 를 채운 뒤에도 재현 대조가 서는가 (채운 줄 · 그 봉인 줄만 건너뜀) — 다른 바이트는 여전히 잡는가
        ga, gb_ = t / "_fa", t / "_fb"
        for d_ in (ga, gb_):
            shutil.copytree(ROOT / GOLD / gd.name, d_)
        r0a = (ga / "R0.txt").read_text(encoding="utf-8")
        fl = [ln for ln in r0a.split("\n") if ln.startswith("NGPU=3 ")][0]
        (ga / "R0.txt").write_text(r0a.replace(fl, "NGPU=3 PER_CARD_GB=20.36 BASIS=탐침 잡 1 · " + FILL_MARK + " r0_probe.txt sha256 abc"), encoding="utf-8")
        sa = (ga / "SHA256SUMS").read_text(encoding="utf-8").split("\n")
        (ga / "SHA256SUMS").write_text("\n".join(("0" * 64 + "  R0.txt") if ln.endswith("  R0.txt") else ln for ln in sa), encoding="utf-8")
        chk(same_tree(ga, gb_) == [], "[양성] 봉인 R0.txt 를 r0-fill 이 채웠어도 (표지) 다시 만든 폴더와 같다고 본다 (채운 줄 · R0 봉인 줄만 건너뜀)")
        (gb_ / "R0.txt").write_text((gb_ / "R0.txt").read_text(encoding="utf-8").replace("LIMIT_GB=23", "LIMIT_GB=24"), encoding="utf-8")
        chk(same_tree(ga, gb_) == ["바이트 R0.txt"], "[음성] 채운 봉인이어도 R0.txt 의 다른 줄 (LIMIT_GB) 이 다르면 잡는다")
        shutil.copy(ROOT / GOLD / gd.name / "R0.txt", gb_ / "R0.txt")
        sb = (gb_ / "SHA256SUMS").read_text(encoding="utf-8")
        (gb_ / "SHA256SUMS").write_text(sb.replace(sb.split("\n")[0][:64], "f" * 64, 1), encoding="utf-8")
        chk(same_tree(ga, gb_) == ["바이트 SHA256SUMS"], "[음성] 채운 봉인이어도 SHA256SUMS 의 입력 줄이 다르면 잡는다")
        (ga / "R0.txt").write_text(r0a.replace(fl, "NGPU=3 PER_CARD_GB=20.36 BASIS=표지 없는 손 고침"), encoding="utf-8")
        shutil.copy(ROOT / GOLD / gd.name / "SHA256SUMS", gb_ / "SHA256SUMS")
        chk("바이트 R0.txt" in same_tree(ga, gb_), "[음성] 표지 (r0-fill:) 없이 고친 NGPU 줄은 건너뛰지 않는다")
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
    bf = baseline_fail(targets, a.py2)
    if bf:
        for k, tname, msg in bf:
            print(f"⛔ 변이 없는 기준이 초록이 아니다 — 돌리지 않는다 [{k}] {tname} · {msg[:160]}")
        print("   (root 계정이면 'setpriv --bounding-set -dac_override,-dac_read_search,-fowner' 로 돌린다 — 실행기 pseudo_local 읽기 전용 검사)")
        return 2
    print(f"✓ 변이 없는 기준 초록 ({' · '.join(targets)})", flush=True)
    red, green, crashed = 0, [], []
    with cf.ThreadPoolExecutor(max_workers=max(1, a.j)) as ex:
        futs = [ex.submit(run_one, i, tg, name, text, a.py2) for i, tg, name, text in todo]
        for f in cf.as_completed(futs):
            i, tg, name, hit, tname, msg = f.result()
            red += hit
            is_cr = hit and is_crash_msg(msg)
            if is_cr:
                crashed.append((i, tg, name, tname, msg))
            if not hit:
                green.append((i, tg, name))
            tag_s = ("예외크래시" if is_cr else "빨강") if hit else "⛔초록"
            print(f"  #{i:03d} {tag_s} [{tg}] {name}{(' ← ' + tname + ' · ' + msg[:110]) if hit else ''}", flush=True)
    print("초록으로 남은 변이:" if green else "초록으로 남은 변이 없음")
    for i, tg, name in sorted(green):
        print(f"  #{i:03d} [{tg}] {name}")
    if crashed:
        print(f"⚠ 예외크래시로 끝난 변이 ({len(crashed)}건):")
        for i, tg, name, tname, msg in sorted(crashed):
            print(f"  #{i:03d} [{tg}] {name} ← {tname} · {msg[:110]}")
    print(f"깨기 {red}/{len(todo)} 빨강 (정상실패 {red - len(crashed)} · 예외크래시 {len(crashed)} · {' · '.join(targets)})")
    return 0 if red == len(todo) else 1


if __name__ == "__main__":
    sys.exit(main())
