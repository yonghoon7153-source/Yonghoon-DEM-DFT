#!/usr/bin/env python3
"""gb_rigid_separation.py — LPSCl 쌍정 입계 (Xie 2024 공개 저장소 구조) 의 강체 분리 곡선: QE 입력 만들기 · 출력 판독 · UBER 맞춤.

카드 = db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json (결과 전 규칙 · 게이트 G0–G5 · k 탐침).

  prepare --src <Xie JSON> --name 010_0.25 --out <dir> [--ref_wad 0.2817]   → NN_<tag>.in · manifest.json · SHA256SUMS · PSEUDO_SHA256
  read    --dir <dir> [--json out.json] [--csv out.csv] [--summary_csv out.csv] [--d3]
                                                                               → 게이트 · W_sep^rigid · UBER (사용자가 판독을 부를 때만)
  --selftest                                                                   → 양성 + 음성 경로

판독 출력 (결과 전 개정 2 · 2026-12-08 · DEM 12-08 답 · D-2026-12-08-dem-req03-gb-sep-amend2-read-outputs):
  · --csv (점마다): delta_A · dE_per_A_J_m2 · dE_uber_J_m2 · resid_J_m2 (= 원자료 − UBER) · in_fit (δ ≤ 6 Å 면 1) · T_num_GPa · T_uber_GPa
  · --summary_csv (한 줄 한 양): quantity · value · unit · definition · dem_input — dem_input 'yes' 는 W_sep_rigid 하나 (DEM 은 W 하나만 받는다)
  · --json: 게이트 · W_sep^rigid · UBER (W · l · R² · RMSE 맞춤 구간 / 전체 · T_n,max^int · K_n^int · δ_c 두 정의) · 구조 메타 · 계산 조건 · k · 정의표
  · G4 (R² ≥ 0.99) 를 못 넘으면 dE_uber · resid · T_uber 칸과 UBER 요약 줄을 비운다 — 원자료 표만 (in_fit 는 맞춤에 쓴 점 표시라 남긴다).
    D3 부 곡선의 UBER 도 같은 문턱으로 비운다 (개정 2 전에는 D3 맞춤을 문턱 없이 냈다).

정의 (카드 §2):
  · 셀 c → c + δ (데카르트 좌표 그대로) — 셀 경계 (z = 0 ≡ c) 의 입계 하나만 δ 만큼 벌어진다 · 셀 가운데 입계는 그대로.
  · ΔE(δ)/A = [E(δ) − E(0)] / A (J/m²) · A = |a × b|.
  · UBER: ΔE/A = W [1 − (1 + δ/l) e^(−δ/l)] → T(δ) = (W/l²) δ e^(−δ/l) · T_max = W/(e l) (δ = l) · K_n = W/l² · δ_c99 = 6.638 l (ΔE/A = 0.99 W).
  · 단위: (J/m²)/Å = 10 GPa · (J/m²)/Å² = 10 GPa/Å = 1e5 MPa/nm.

못 하는 것:
  · 구조를 이완하지 않는다 (강체 곡선만 · 이완 W_sep 은 카드 2 단계) · 전단 (접선) 곡선 없음.
  · 두 입계가 같은지 판정하지 않는다 (카드 §3 의 거울상 확인을 그대로 쓴다).
  · QE 숫자가 옳은지는 모른다 — 수렴 · 잔류 힘 · 고원 · 맞춤 품질 · 부호 게이트만 본다.
  · c 가 a·b 면에 수직이 아닌 셀은 거부한다 (δ 를 법선 방향으로 정의할 수 없다).
  · D3 는 simple-dftd3 (`dftd3`) 가 있을 때만 — 없으면 'D3 없음' 으로 적고 PBE 만.
    D3 = 2 체 (RationalDampingParam(method='pbe') — simple-dftd3 1.6.0 은 이름으로 부르면 ATM 을 끈다 · W_ad 헤드라인 E_D3 2 체와 같은 꼴) · ATM 열은 안 낸다.
  · δ_c 두 정의는 맞춘 l 에서 나온 값이다 — 원자료 곡선에서 0.99 W 지점을 따로 찾지 않는다.
  · RMSE 는 맞춤 품질이지 오차막대가 아니다 (DFT 설정 · 구조 선택에서 오는 차이를 담지 않는다).
  · 구조 메타는 manifest 를 옮겨 적는다 — 원본 구조의 sha256 을 다시 재지 않는다 (prepare 때 잰 값) · 없는 키는 'missing' 에 이름으로 남긴다.
  · dem_input 표시는 DEM 12-08 답 (W 하나만) 을 옮긴 것이다 — 도구가 무엇을 DEM 에 넣을지 판단하지 않는다.

2 단계 이완 (결과 전 개정 3 · 개정 5 · θ 카드 개정 1 B · D-2026-12-08-dem-req03-gb-sep-amend3-stage2 · D-2026-12-09-dem-req03-gb-sep-amend5-relax-path ·
D-2026-12-09-dem-req03-gb-theta-uma-amend1 · 강체 경로 · 출력은 그대로):
  prepare --relax --src <구조 JSON> --name 111_0.45 --out <dir> --source_repo <출처> --boundary <입계 꼴> [--ref_wad 0.11]
          [--reduce a2] [--control_ref <1 단계 원자료 폴더>] [--g2_borrow <1 단계 봉인 판독 JSON>] [--gb_type <글>] [--rigid_deltas 8 10]
                → [01_rigid_d08p00.in · 02_rigid_d10p00.in (강체 scf · dipfield 없음)] → NN_gb_relax.in (입계 상태 · δ 0) → NN_open_relax.in
                  (열린 상태 · δ 10 · dipfield) · manifest.json · R0.txt (NGPU 줄 none — R0 탐침이 채운다) · SHA256SUMS (입력 · manifest · R0.txt) ·
                  PSEUDO_SHA256 — 실행기는 파일 이름 차례로 돈다 (강체 점 → 입계 이완 → 열린 이완)
  r0-fill --probe <R0 탐침 잡 폴더> --dir <입력 폴더> --ngpu N
                → 탐침 끝 줄 ('NGPU=<N> PER_CARD_GB=… BASIS=…' + 'r0-fill: r0_probe.txt sha256 …') 을 R0.txt 의 그 장 수 줄에 옮기고 SHA256SUMS 의
                  R0.txt 줄만 다시 봉인한다 (짝 평균 대칭 폴더 = 111 은 대칭 연산 수 점검 · 개정 5 ⑧)
  prepare --rerun --from <끝난 잡 원자료 폴더 (저장소 안)> --tag <R1 을 못 넘은 상태> --out <새 폴더>
                → 카드 R1 다시 돌리기 (한 번만) — <tag>_r1 (mixing_beta 0.1 · relax 는 마지막 다 쓰인 ATOMIC_POSITIONS 를 verified-carry · scf 는
                  처음부터) + 뒤 상태 그대로 + 앞 상태는 옮겨 옴 (저장소 경로 · sha256) · manifest rerun.count = 1
  prepare --stress --from <끝난 잡 원자료 폴더> --out <새 폴더>      → R4 stress SCF 한 번 (입계 이완 끝 구조 · tstress)
  prepare --cscan --from <끝난 잡 원자료 폴더> --stress_dir <stress 원자료> --out <새 폴더>
                → R4 보정 > 0.01 J/m² 일 때만 c × (1 ± 0.01) 두 점 (끝 구조를 z 로 균일하게 · 분율 그대로 · 이온만 이완)
  read --relax --dir <dir> [--stress_dir <dir>] [--cscan_dir <dir>] [--json out.json] [--summary_csv out.csv] [--d3]
                → 게이트 R0–R5 · G1 · G2 · 설정 점검 · 대조 잡 · W_sep^relax · W_sep^rigid (δ 10 · dipfield 없음) · R4 (σ_zz · 보정 · c 두 점) ·
                  RMSD · D3 사후 · 끝 구조
  · 입계 상태 = 구조 그대로 · 열린 상태 = 셀 경계 입계를 c → c + 10 Å (데카르트 좌표 그대로 · 1 단계 δ 10 과 같은 기하) · 둘 다 이온만 ·
    셀 고정 · relax (BFGS · forc_conv_thr 1.0d-3 · etot_conv_thr 1.0d-5 · nstep 200 · tprnfor · tstress 없음 (개정 5)) · 나머지 줄은 1 단계
    입력과 바이트까지 같다 · 강체 점 (δ 8 · δ 10) 은 1 단계 같은 δ 점과 prefix · outdir 밖 같다 (dipfield 없음 · 개정 5 ②).
  · W_sep^relax = [E(열린 · 이완 끝) − E(입계 · 이완 끝)] / A · W_sep^rigid = ΔE(10, dipfield 없음)/A = [E(δ 10 강체) − E(입계 이완 첫 SCF)] / A
    (111 · 110) 또는 [E(1 단계 δ 10) − E(1 단계 δ 0)] / A (010 · 대조 기준 출력 · sha256) — 1 단계 판독과 같은 넓이 · 같은 식.
  · G2 (111 · 110) = |ΔE(10)/A − ΔE(8)/A| (두 강체 점 · 1 단계 G2 문턱) · 010 은 1 단계 봉인 판독의 G2 를 빌린다.
  · 대조 잡 (개정 5 ⑨ · 총에너지끼리 · |ΔE| ≤ 2 meV/셀 아니면 멈추고 설정 점검): 010 = 입계 이완 첫 SCF ↔ 1 단계 δ 0 · 열린 이완 첫 SCF (dipfield) ↔
    1 단계 δ 10 / 111 · 110 = 열린 이완 첫 SCF (dipfield) ↔ 같은 계 δ 10 강체 — dipfield 보정 에너지는 R5 칸 (R5_efield_corr_first_meV) 에 따로 (빼지 않는다).
  · R2 = QE 기준 — 마지막 힘 블록의 원자 힘 성분 최대 |F_i,α| ≤ 0.026 eV/Å (forc_conv_thr) · 원자마다 벡터 크기 최대는 기록만 (θ 개정 1 B).
  · R4 = 입계 이완이 끝난 뒤 stress SCF 한 번 (prepare --stress) 의 σ_zz → σ_zz² c / (2 B) (B 21.7 GPa) ≤ 0.01 J/m² 면 통과 · 넘으면 표지
    (못 본 게이트) + prepare --cscan → read --cscan_dir: E(c) 2 차 (c × 0.99 · c · c × 1.01) 최저 → W 보정 전 · 후 · stress SCF 가 메모리로 죽으면
    판정 줄에 'N = 4 로 한 번' (N = 4 에서도면 멈추고 묻는다) — 아무것도 다시 내지 않는다.
  · 쌍극자 보정 (열린 상태만 · edir 3 · eamp 0): QE 톱니는 분율 [emaxpos, emaxpos + eopreg] 에서 내려간다 (extfield.f90 saw) →
    그 구간을 진공 [z_top, c + z_bot] 가운데에 폭 1 Å 로 둔다 · emaxpos = lo / c · eopreg = 1 Å / c (소수 5 자리) ·
    양쪽 핵에서 ≥ 4 Å 가 아니면 멈춘다 (선례 db/inputs/wad_aprime_s3v2_2026_09_26 · build_aprime_interfaces.dip_region).
  · --reduce a2 = 면내 a/2 이동이 모든 원자를 같은 원소 원자로 보낼 때만 (0.05 Å 안 · 1:1 · 두 번이면 제자리 · 고정점 없음 ·
    짝이 여는 면 양쪽에 갈리지 않음) 셀을 반으로 — 기저 a/2 · b − round(b·a₁/|a₁|²) a₁ · 짝은 평균 (최소 제곱 대칭 사영) ·
    최악 거리 · 짝 목록을 manifest 에 적는다. 하나라도 어기면 ValueError. 줄인 폴더는 상태마다 QE 가 찾아야 할 대칭 연산 수 (qe_symmetry) 를
    manifest 에 봉인한다 — 건 반 이동은 줄인 셀의 격자 벡터라 QE 연산으로 세지 않는다 (111: 넷 다 'No symmetry found').
  · R0 (θ 개정 1 B) = 장마다 max(E_pw + 1.7, 탐침 실측 최대 + 1.1) GB ≤ 23 — R0.txt 의 NGPU 줄은 none 으로 나가고 R0 탐침 끝 줄을 r0-fill 이 채운다.
  · --ref_wad 와 대조 기준 (1 단계) manifest 의 Xie 값이 둘 다 있으면 반올림 차 0.005 안이어야 하고 1 단계 값을 원 소수로 적는다 (개정 5 ⑩).

못 하는 것 (이완 길):
  · 두 입계가 같은지 · 입계 꼴 (Σ · 법선 · 반전) 을 확인하지 않는다 — --gb_type 은 받은 글을 옮겨 적을 뿐이다 (점검은 θ 도구 몫).
  · 실행기는 좌표를 이어 붙이지 못한다 — 개정 5 '잡_순서' 의 입계 이완 → stress SCF → 열린 이완 대신 [강체 점 →] 입계 이완 → 열린 이완 → (새 폴더)
    stress SCF 로 돈다 · stress · c 두 점 · 다시 돌리기 폴더는 사람이 원자료를 저장소에 받은 뒤 이 도구로 만든다.
  · D3 는 simple-dftd3 가 있을 때만 · 2 체 · 이완 끝 기하에 더할 뿐 D3 로 다시 이완하지 않는다.
  · V3b (UMA 최저 셋의 DFT 단일점) 입력은 만들지 않는다.
  · W 칸을 비우는 것은 R1 · R2 (+ 'Final energy' 무결성 · 옮겨 온 파일 sha256) 뿐이다 — R3 · R4 · 설정 점검 · 대조 잡 · G2 가 걸려도 값은 남기고
    판정 줄에 이름으로 적는다 (1 단계 판독과 같은 꼴 · 쓸지는 판정 줄을 보고 사람이 정한다) · 못 본 게이트 (pass None) 는 따로 적는다.
  · 끝 구조 (final_structures) 의 abc 는 접지 않는다 (z 분율이 0 아래 · 1 위일 수 있다) — load_structure 로 다시 읽으면 mod 1 로 접혀
    셀 경계 원자가 반대 알갱이로 간다 (주기라 같은 기하지만 다시 열 입력으로 쓰지 않는다).
  · R0 는 실행기 기록 (r0_gate.txt · 장 수 · 어림) 과 gpumem.csv 실측만 본다 — pw.x 견적 줄은 판단에 안 쓴다 (기록만) · 다시 돌리기 폴더의 판독은
    그 잡의 GPU 기록만 본다 (옮겨 온 앞 상태의 메모리는 원 잡 판독에서) · 실측 > 23 GB 는 정상으로 끝난 잡이면 기록만 하고 (2026-12-23 개정 7) 그 밖이면 건다.
  · r0-fill: 탐침이 잰 메모리가 맞는지는 모른다 (끝 줄을 옮길 뿐) · 탐침의 .in sha256 줄 = 입력 폴더 · NGPU · 단계 · 문턱 · (111) 대칭 연산 수만 대조한다 ·
    끝 줄이 none · 문턱 넘음이어도 옮긴다 (실행기가 시작하지 않는다) · manifest 는 안 고친다 (R0.txt · SHA256SUMS 두 파일만) ·
    탐침 폴더는 저장소 밖이어도 된다 — 읽는 것은 그 폴더의 SHA256SUMS · r0_probe.txt 둘 (.in 이 있으면 그 봉인과도 대조) · 같은 장 수 줄을
    다시 채우면 새 탐침 줄로 바꾼다 (옛 줄은 결과 JSON 'old' 와 git 이력에만) ·
    QE 대칭 흉내는 데카르트 축 회전 48 개 · 분율 이동 0 · ±1/n (n = 2 · 3 · 4 · 6) · accep 1e-5 · 초격자면 분율 이동 끔 까지다 — 육방 60° · 120°
    회전 · tefield 가 지우는 연산 · QE 판의 다른 규칙은 흉내내지 않는다 (짓기와 QE 가 갈리면 멈추고 묻는다).
  · 다시 돌리기: '한 번' 은 폴더 (그 입계 사슬) 마다 센다 (rerun.count) · 다 쓰인 블록이 없으면 (첫 SCF 에서 멈춤) 원 입력 좌표로 · 좌표가 유한하지
    않거나 F 꼴이 아닌 블록 · 파일 끝에서 잘린 블록은 건너뛰고 그 앞 블록을 쓴다 (건너뛴 수를 manifest 에 적는다) · R0.txt 는 원 폴더 것을 그대로
    옮긴다 (다시 탐침하지 않는다) · 옮겨 온 상태의 원자료는 저장소 경로에 있어야 판독이 sha256 을 대조한다.
  · stress · c 두 점: 입계 이완이 R1 을 넘었는지만 본다 (R2 는 판독 몫) · R0.txt 는 원 폴더 것 그대로 (stress 몫 메모리는 탐침 밖) · c 두 점 맞춤은 세
    점을 정확히 지나는 2 차라 오차막대가 없다 · 최저가 c ± 1 % 밖이면 외삽 (못 본 게이트 · 값은 적음) · 개정 6 (B 결정 4): R4 표지면
    요약 CSV 의 dem_input 'yes' 를 W_sep_relax_cscan 으로 옮긴다 (보정 전 W_sep_relax 는 옆 칸 'no') · stress SCF · c 두 점이 R1 을 못 넘으면
    이 도구에 다시 돌리기 길이 없다 (--rerun 은 이완 폴더 (mode relax) 만 받는다) · 'N = 4 로 한 번' 은 그 폴더 R0.txt 의 NGPU=4 줄이
    채워져야 실행기가 돈다 (그 폴더를 4 장으로 탐침 → r0-fill) · 개정 6 (B 결정 9): prepare --relax 도 비어 있지 않은 폴더 (옛 NN_*.in 포함) 를 거부한다.
  · 열린 상태의 σ 는 판독하지 않는다 — QE 응력에는 톱니 (dipfield) 항이 없다 (stress.f90) · R4 는 입계 상태 (dipfield 없음) 만.
  · 구 러너 부모 (402147) · 가린 회수 (2026-12-15): 판단은 gb_relax_parent_proofs.py 가 한다 (허용 목록 · 못 하는 것은 그 머리말) — 이 도구는
    부모 폴더에 legacy_parent_proof.json · redaction_proof.txt 가 있을 때만 그 모듈을 부른다 (없으면 오늘과 같은 거부) · 구 러너 회수 폴더
    (collect_402147.txt) 의 .postcheck · .receipt 와 PP 를 pseudo_local 밖에서 읽은 출력의 영수증 · 사후 검사는 손으로 만든 것으로 보고 거부한다
    (영수증 · 사후 검사가 실행기 기록인지는 이 둘레까지만 본다 — 서명이 아니다).
  · (2026-12-17 리뷰 GM) PP 출처: 출력의 PP 블록마다 원소 → 파일 이름이 그 단계 입력 ATOMIC_SPECIES 와 같고 PSEUDO_SHA256 목록 안인지까지 본다 —
    가리기 전 원래 폴더 (잡 폴더 실제 경로) 는 회수 폴더에서 다시 못 본다 (회수 블록 v2 ② 의 ppid 몫) · UPF 내용 (MD5 줄) 은 안 본다.
    부모에 어느 단계든 .receipt · .postcheck 가 있으면 --legacy_proof (손 증명) 길로 안 받는다 · 다시 돌리기 장부: 공식 발급은 공용 장부 하나 —
    GB_RELAX_LEDGER 는 GB_RELAX_LEDGER_TEST_ONLY=1 (시험 전용) 과 같이만 받는다 (두 장부를 다 지우면 못 막는 것은 그대로) ·
    rmsd · c 두 점 가지 점검의 평균 · 제곱합과 내적 _dot (_norm · 최소 영상 거리 · 넓이) 은 math.fsum (python 판에 안 묶임 · _dot 은 2026-12-17 리뷰 GN P1-3 —
    3 축 합성 변위에서 c-scan 가지 '같음' 칸이 3.11 · 3.12 로 갈린 것을 봤다) — 그 밖의 합 (UBER 맞춤 · 힘 크기 · 대칭 행렬) 은 내장 sum 그대로라 판마다 끝자리가
    갈릴 수 있다 (근거: 402147 실물 read --relax JSON 이 _dot fsum 뒤에도 3.11 · 3.12 둘 다 12-15 판독 기록과 바이트 같음 · 다른 폴더에서 갈리면 그 칸도 fsum 으로).
"""
import argparse
import csv
import hashlib
import itertools
import json
import math
import os
import re
import sys

RY_EV = 13.605693122994
EV_A2_TO_J_M2 = 16.0217663
RYBOHR_TO_EVA = 25.71104309541616
DELTAS = (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0)
KPROBE_DELTAS = (0.0, 10.0)
KXL_MAIN, KXL_PROBE = 20.0, 30.0
SPECIES = {"Cl": (35.4530, "cl_pbe_v1.4.uspp.F.UPF"), "Li": (6.9410, "li_pbe_v1.4.uspp.F.UPF"),
           "P": (30.9740, "P.pbe-n-rrkjus_psl.1.0.0.UPF"), "S": (32.0650, "s_pbe_v1.4.uspp.F.UPF")}
PSEUDO_SHA256 = {"cl_pbe_v1.4.uspp.F.UPF": "5b1ebdea1e5ba743fba0100806206287e1f7f00460c7e6f19791446beaee0655",
                 "li_pbe_v1.4.uspp.F.UPF": "02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5",
                 "P.pbe-n-rrkjus_psl.1.0.0.UPF": "2d112dfec2e2d9b75a971574d9116aa92249988177791659bbcd2ba15f23c20c",
                 "s_pbe_v1.4.uspp.F.UPF": "84ad731864187f416f714e961c3ad2f04dcbf811618e724d277885c18cb470df"}
SETTINGS = {"functional": "PBE (vdW 없음 · Xie 2024 와 같다)", "ecutwfc_Ry": 52, "ecutrho_Ry": 520,
            "occupations": "smearing gaussian 0.01 Ry", "conv_thr_Ry": 1e-8, "mixing": "local-TF · beta 0.2 · ndim 8",
            "electron_maxstep": 300, "k_rule": f"n_i = ceil({KXL_MAIN} Å / |a_i|) (주) · ceil({KXL_PROBE} Å / |a_i|) (탐침) · c 방향 1",
            "pseudo": "GBRV v1.4 USPP (Cl · Li · S) + pslibrary 1.0.0 (P)"}
GATES = {"G0_mem_GB": 23.0, "G1_force_flag_eVA": 0.10, "G1_force_stop_eVA": 0.30, "G2_plateau_abs_J_m2": 0.005,
         "G2_plateau_rel": 0.02, "G4_fit_dmax_A": 6.0, "G4_R2_min": 0.99, "G5_tol_J_m2": 0.05, "kprobe_tol_J_m2": 0.01}
UBER_C99 = 6.638

# ── 판독 출력 (결과 전 개정 2) — CSV · JSON 이 같은 정의표를 쓴다 ──────────────────────
READ_SCHEMA = "gb_rigid_separation.read v2 (결과 전 개정 2 · 2026-12-08)"
READ_DECISION = "D-2026-12-08-dem-req03-gb-sep-amend2-read-outputs"
BOUNDARY_KIND = "화학량론 쌍정 입계 (Xie 2024 공개 저장소 구조 · 이름 = 논문 셀 지수)"
STRUCT_KEYS = ("name", "source", "source_sha256", "source_repo", "nat", "composition", "area_A2", "c0_A", "open_interface")
POINT_CSV_COLS = ("delta_A", "dE_per_A_J_m2", "dE_uber_J_m2", "resid_J_m2", "in_fit", "T_num_GPa", "T_uber_GPa")
_FD = GATES["G4_fit_dmax_A"]
POINT_COLS_DEF = {  # CSV 는 ASCII 만 (Origin · 뷰어)
    "delta_A": "opening of the cell-boundary interface (c -> c + delta), A",
    "dE_per_A_J_m2": "[E(delta) - E(0)] / A, J/m^2",
    "dE_uber_J_m2": "UBER curve W [1 - (1 + delta/l) exp(-delta/l)] at delta; blank when gate G4 fails",
    "resid_J_m2": "dE_per_A_J_m2 - dE_uber_J_m2; blank when gate G4 fails",
    "in_fit": f"1 if delta <= {_FD:g} A (point used in the UBER fit), else 0",
    "T_num_GPa": "central difference of Delta E/A, 1 (J/m^2)/A = 10 GPa; blank at the two ends",
    "T_uber_GPa": "UBER traction (W/l^2) delta exp(-delta/l); blank when gate G4 fails",
}
SUMMARY_COLS = ("quantity", "value", "unit", "definition", "dem_input")


def _u(k):
    return lambda r: r.get("uber", {}).get(k)


SUMMARY_ROWS = (  # (양 · 단위 · 정의 (ASCII) · DEM 입력 · 값 꺼내기)
    ("W_sep_rigid", "J/m^2", "Delta E/A at delta = 10 A (plateau); a value only when gate G2 passes", "yes",
     lambda r: r.get("W_sep_rigid_J_m2")),
    ("W_sep_rigid_lower_bound", "J/m^2", "Delta E/A at delta = 10 A when gate G2 fails; a lower bound only", "no",
     lambda r: r.get("W_sep_rigid_lower_bound_J_m2")),
    ("UBER_W", "J/m^2", f"UBER amplitude W fitted to the points with delta <= {_FD:g} A; blank when gate G4 fails", "no",
     _u("W_J_m2")),
    ("UBER_l", "A", "UBER length scale l", "no", _u("l_A")),
    ("UBER_R2", "1", f"R^2 of the UBER fit (gate G4 needs >= {GATES['G4_R2_min']:g})", "no", _u("R2")),
    ("UBER_RMSE_fit", "J/m^2", f"RMSE of (Delta E/A - UBER) over the fitted points (delta <= {_FD:g} A)", "no",
     _u("RMSE_fit_J_m2")),
    ("UBER_RMSE_all", "J/m^2", "RMSE of (Delta E/A - UBER) over all main points, including those beyond the fit range", "no",
     _u("RMSE_all_J_m2")),
    ("T_n_max_int", "GPa", "UBER peak normal traction W/(e l); reference only, not a DEM input", "no", _u("T_max_GPa")),
    ("K_n_int", "GPa/A", "UBER initial normal stiffness W/l^2; reference only, not a DEM input", "no", _u("K_n_GPa_per_A")),
    ("K_n_int_MPa_per_nm", "MPa/nm", "K_n_int in MPa/nm (1 GPa/A = 1e4 MPa/nm); not a DEM input", "no",
     _u("K_n_MPa_per_nm")),
    ("delta_c99", "A", "card definition: delta at which the UBER curve reaches 0.99 W (= 6.638 l)", "no",
     _u("delta_c99_A")),
    ("delta_c_lin", "A", "DEM linear-brittle definition: T_n,max / K_n (= l/e); do not mix with delta_c99", "no",
     _u("delta_c_lin_A")),
    ("kprobe_dW", "J/m^2", f"W at delta = 10 A from the denser k probe minus the main-k W (pass if |dW| <= "
     f"{GATES['kprobe_tol_J_m2']:g})", "no", lambda r: r.get("gates", {}).get("kprobe", {}).get("dW_J_m2")),
)


def _vec(m):
    return [[float(x) for x in r] for r in m]


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _dot(a, b):
    # 합 = math.fsum (2026-12-17 리뷰 GN P1-3 — 내장 sum 이면 3 성분 내적 끝자리가 python 판마다 갈려 (3.12 부터 보정 합) c-scan 가지
    # 문턱 '같음' 칸이 3.11 탈락 · 3.12 통과로 갈렸다 (26 원자 합성 셀 ±(0.00960, 0.38912, 0.09216) Å) · fsum 은 정확히 반올림한 합이라 판에 안 묶인다)
    return math.fsum(x * y for x, y in zip(a, b))


def _norm(a):
    return math.sqrt(_dot(a, a))


def load_structure(path):
    """구조 JSON → (격자 · 자리) — 입력 계약 (1 단계 Xie 구조 · 2 단계 · θ V3 의 UMA 고른 상태가 같은 꼴로 쓴다 · 뒤로 호환):

      {"relaxed_structures": {"lattice": {"matrix": [[ax, ay, az], [bx, by, bz], [cx, cy, cz]]},     # Å · 행 = 격자 벡터
                              "sites": [{"species": [{"element": "Li", "occu": 1.0}], "abc": [fa, fb, fc]}, …]}}
      · 겉 키 "relaxed_structures" 가 없으면 최상위를 그 꼴로 읽는다 (pymatgen Structure.as_dict() 의 lattice · sites 와 같은 키).
      · abc = 분율 좌표 (mod 1 로 접는다) · 자리마다 원소 하나 · occu 1 (부분 점유 거부) · 원소 = Li · P · S · Cl 만 (그 밖 거부).
      · 셀 꼴 (geometry 가 본다): c ⟂ a·b · a · b 의 z 성분 0 · 셀 경계 (z = 0 ≡ c) 가 여는 입계다.
      · 다른 키 (에너지 · sigma · bandgap · xyz · label · properties …) 는 읽지 않는다.
    """
    d = json.load(open(path, encoding="utf-8"))
    st = d.get("relaxed_structures", d)
    m = _vec(st["lattice"]["matrix"])
    sites = []
    for s in st["sites"]:
        sp = s["species"]
        if len(sp) != 1 or abs(float(sp[0].get("occu", 1.0)) - 1.0) > 1e-9:
            raise ValueError("부분 점유 자리 — 거부")
        el = sp[0]["element"]
        if el not in SPECIES:
            raise ValueError(f"모르는 원소 {el}")
        sites.append((el, [float(x) % 1.0 for x in s["abc"]]))
    return m, sites


def geometry(m, sites):
    a, b, c = m
    n = _cross(a, b)
    area = _norm(n)
    cosang = abs(_dot(c, n)) / (_norm(c) * area)
    if abs(cosang - 1.0) > 1e-6:
        raise ValueError("c 가 a·b 면에 수직이 아니다 — 거부")
    if abs(a[2]) > 1e-6 or abs(b[2]) > 1e-6:
        raise ValueError("a · b 에 z 성분이 있다 — 거부 (c ∥ z 로 놓인 셀만)")
    cart = [(el, [f[0] * a[i] + f[1] * b[i] + f[2] * c[i] for i in range(3)]) for el, f in sites]
    return area, _norm(c), cart


def kmesh(m, kxl):
    return [max(1, math.ceil(kxl / _norm(m[0]))), max(1, math.ceil(kxl / _norm(m[1]))), 1]


def tag_of(i, delta, probe=False):
    return f"{i:02d}_{'kp_' if probe else ''}d{delta:05.2f}".replace(".", "p")


def write_input(tag, m, cart, delta, k):
    a, b, c = m
    cn = _norm(c)
    c2 = [x * (cn + delta) / cn for x in c]
    present = sorted({el for el, _ in cart})
    L = ["&CONTROL", "    calculation = 'scf'", f"    prefix      = '{tag}'", f"    outdir      = './tmp_{tag}'",
         "    tprnfor     = .true.", "    disk_io     = 'low'", "/", "&SYSTEM", "    ibrav       = 0",
         f"    nat         = {len(cart)}", f"    ntyp        = {len(present)}", "    ecutwfc     = 52",
         "    ecutrho     = 520", "    occupations = 'smearing'", "    smearing    = 'gaussian'", "    degauss     = 0.01",
         "/", "&ELECTRONS", "    conv_thr     = 1.0d-8", "    electron_maxstep = 300", "    mixing_mode  = 'local-TF'",
         "    mixing_beta  = 0.2", "    mixing_ndim  = 8", "/", "ATOMIC_SPECIES"]
    L += [f"  {el}  {SPECIES[el][0]:.4f}  {SPECIES[el][1]}" for el in present]
    L.append("CELL_PARAMETERS angstrom")
    L += ["  " + "  ".join(f"{x:.10f}" for x in v) for v in (a, b, c2)]
    L.append("ATOMIC_POSITIONS angstrom")
    L += [f"  {el}  {p[0]:.10f}  {p[1]:.10f}  {p[2]:.10f}" for el, p in cart]
    L += ["K_POINTS automatic", f"  {k[0]} {k[1]} {k[2]} 0 0 0", ""]
    return "\n".join(L)


def sha256_text(t):
    return hashlib.sha256(t.encode()).hexdigest()


def prepare(src, name, out, ref_wad=None, deltas=DELTAS, probe=KPROBE_DELTAS):
    m, sites = load_structure(src)
    area, c0, cart = geometry(m, sites)
    os.makedirs(out, exist_ok=True)
    km, kp = kmesh(m, KXL_MAIN), kmesh(m, KXL_PROBE)
    pts, sums = [], []
    i = 0
    for d in deltas:
        i += 1
        t = tag_of(i, d)
        txt = write_input(t, m, cart, d, km)
        open(os.path.join(out, t + ".in"), "w").write(txt)
        pts.append({"tag": t, "delta_A": d, "kind": "main", "k": km})
        sums.append(f"{sha256_text(txt)}  {t}.in")
    for d in probe:
        i += 1
        t = tag_of(i, d, probe=True)
        txt = write_input(t, m, cart, d, kp)
        open(os.path.join(out, t + ".in"), "w").write(txt)
        pts.append({"tag": t, "delta_A": d, "kind": "kprobe", "k": kp})
        sums.append(f"{sha256_text(txt)}  {t}.in")
    src_sha = hashlib.sha256(open(src, "rb").read()).hexdigest()
    man = {"tool": "tools/wad/gb_rigid_separation.py", "card": "db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json",
           "decision": "D-2026-12-07-dem-req03-gb-rigid-separation", "name": name, "source": os.path.basename(src),
           "source_sha256": src_sha, "source_repo": "caneparesearch/project_grainboundary @ 1497dd208fdd (MIT)",
           "nat": len(cart), "area_A2": round(area, 6), "c0_A": round(c0, 6),
           "composition": {el: sum(1 for e, _ in cart if e == el) for el in sorted({e for e, _ in cart})},
           "open_interface": "셀 경계 (z = 0 ≡ c) 입계 · 데카르트 좌표 그대로 · c → c + δ", "settings": SETTINGS,
           "gates": GATES, "ref_wad_xie_J_m2": ref_wad, "points": pts}
    open(os.path.join(out, "manifest.json"), "w").write(json.dumps(man, ensure_ascii=False, indent=1) + "\n")
    open(os.path.join(out, "SHA256SUMS"), "w").write("\n".join(sums) + "\n")
    open(os.path.join(out, "PSEUDO_SHA256"), "w").write("".join(f"{v}  {k}\n" for k, v in sorted(PSEUDO_SHA256.items())))
    return man


# ── 판독 ──────────────────────────────────────────────────────────────────────
_E = re.compile(r"^\s*!\s+total energy\s+=\s+(-?\d+\.\d+)\s+Ry", re.M)
_E_RAW = re.compile(r"^\s*!\s+total energy\s*=", re.M)
_F = re.compile(r"atom\s+\d+\s+type\s+\d+\s+force\s+=\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)")
_RAM = re.compile(r"Estimated max dynamical RAM per process\s*>\s*([\d.]+)\s*([GM]B)")


def parse_out(path):
    if not os.path.exists(path):
        return {"status": "없음"}
    t = open(path, errors="replace").read()
    r = {"status": "끝"}
    if "convergence NOT achieved" in t or "convergence has been achieved" not in t:
        r["status"] = "미수렴"
    if "JOB DONE" not in t:
        r["status"] = "미완" if r["status"] == "끝" else r["status"]
    es = _E.findall(t)
    if es:
        r["E_Ry"] = float(es[-1])
    fs = _F.findall(t)
    if fs:
        r["Fmax_eVA"] = max(math.sqrt(sum(float(x) ** 2 for x in f)) for f in fs) * RYBOHR_TO_EVA
    mm = _RAM.search(t)
    if mm:
        r["ram_GB"] = float(mm.group(1)) / (1024.0 if mm.group(2) == "MB" else 1.0)
    return r


def uber_curve(d, w, lv):
    return w * (1.0 - (1.0 + d / lv) * math.exp(-d / lv))


def rmse(ds, ys, w, lv):
    return math.sqrt(sum((y - uber_curve(d, w, lv)) ** 2 for d, y in zip(ds, ys)) / len(ds))


def uber_fit(ds, ys):
    best = None
    sst = sum((y - sum(ys) / len(ys)) ** 2 for y in ys) or 1e-30
    lv = 0.05
    while lv <= 5.0:
        f = [1.0 - (1.0 + d / lv) * math.exp(-d / lv) for d in ds]
        den = sum(x * x for x in f)
        if den > 0:
            w = sum(y * x for y, x in zip(ys, f)) / den
            ssr = sum((y - w * x) ** 2 for y, x in zip(ys, f))
            r2 = 1.0 - ssr / sst
            if best is None or r2 > best[2]:
                best = (w, lv, r2, ssr)
        lv = round(lv + 0.0005, 6)
    w, lv, r2, ssr = best
    # δ_c 두 정의 (DEM 12-08 답 4 · 섞지 않는다): 카드 δ_c99 = 6.638 l · DEM 선형-취성 δ_c = T_max / K_n = l/e
    return {"W_J_m2": w, "l_A": lv, "R2": r2, "RMSE_fit_J_m2": math.sqrt(ssr / len(ds)), "n_fit": len(ds),
            "T_max_GPa": w / (math.e * lv) * 10.0, "K_n_GPa_per_A": w / lv ** 2 * 10.0,
            "K_n_MPa_per_nm": w / lv ** 2 * 1e5, "delta_c99_A": UBER_C99 * lv, "delta_c_lin_A": lv / math.e}


def d3_energies(dirpath, pts):
    try:
        import numpy as np  # dftd3 는 numpy 배열을 요구한다 — 리스트를 넘기면 1.6.0 이 AttributeError (12-08 판독 전 시험)
        from dftd3.interface import DispersionModel, RationalDampingParam
    except Exception as e:  # noqa: BLE001
        return None, f"D3 없음 ({type(e).__name__})"
    num = {"Li": 3, "P": 15, "S": 16, "Cl": 17}
    out = {}
    for p in pts:
        txt = open(os.path.join(dirpath, p["tag"] + ".in")).read()
        cell = [list(map(float, ln.split())) for ln in txt.split("CELL_PARAMETERS angstrom\n")[1].split("\n")[:3]]
        body = txt.split("ATOMIC_POSITIONS angstrom\n")[1].split("K_POINTS")[0].strip().split("\n")
        els = [ln.split()[0] for ln in body]
        pos = [[float(x) / 0.529177210903 for x in ln.split()[1:4]] for ln in body]
        lat = [[x / 0.529177210903 for x in v] for v in cell]
        model = DispersionModel(np.asarray([num[e] for e in els], dtype=int), np.asarray(pos, dtype=float),
                                np.asarray(lat, dtype=float), periodic=np.array([True, True, True]))
        out[p["tag"]] = model.get_dispersion(RationalDampingParam(method="pbe"), grad=False)["energy"] * 2.0  # Ha → Ry
    return out, "D3(BJ) · simple-dftd3 · PBE 매개변수 · 같은 기하에 더함 (사후)"


def structure_meta(man):
    """manifest 의 구조 메타를 옮긴다 — 없는 키는 값 None 과 함께 'missing' 에 이름으로 남긴다 (못 찾음 ≠ 없음)."""
    meta = {k: man.get(k) for k in STRUCT_KEYS}
    meta["boundary"] = BOUNDARY_KIND
    miss = [k for k in STRUCT_KEYS if k not in man]
    if miss:
        meta["missing"] = miss
    return meta


def read(dirpath, want_d3=False):
    man = json.load(open(os.path.join(dirpath, "manifest.json"), encoding="utf-8"))
    A = man["area_A2"]
    pts = man["points"]
    res = {p["tag"]: parse_out(os.path.join(dirpath, p["tag"] + ".out")) for p in pts}
    main = [p for p in pts if p["kind"] == "main"]
    kp = [p for p in pts if p["kind"] == "kprobe"]
    rep = {"report_schema": READ_SCHEMA, "read_decision": READ_DECISION, "name": man["name"], "area_A2": A,
           "card": man.get("card"), "decision": man.get("decision"), "structure": structure_meta(man),
           "settings": man.get("settings"), "k": {"main": main[0]["k"] if main else None, "probe": kp[0]["k"] if kp else None},
           "dem_input": {"quantities": ["W_sep_rigid"],
                         "note": "DEM 12-08 답 2 — DEM 은 W 하나만 받는다 (W_sep^rigid) · T_n,max^int · K_n^int 는 DEM 입력이 "
                                 "아니다 (참고 값) · δ_c 는 두 정의를 따로 적는다 (답 4)"},
           "definitions": {q: {"unit": u, "definition": dfn, "dem_input": di} for q, u, dfn, di, _ in SUMMARY_ROWS},
           "definitions_points_csv": dict(POINT_COLS_DEF), "points": [], "gates": {}, "verdict": None}
    bad = [p["tag"] for p in main if res[p["tag"]]["status"] != "끝" or "E_Ry" not in res[p["tag"]]]
    rams = [r["ram_GB"] for r in res.values() if "ram_GB" in r]
    rep["gates"]["G0_mem"] = {"ram_est_max_GB": max(rams) if rams else None,
                              "pass": (max(rams) <= GATES["G0_mem_GB"]) if rams else None}
    if bad:
        rep["gates"]["G3_converged"] = {"pass": False, "bad": bad}
        rep["verdict"] = "불완전 — 수렴 · 완료 안 된 점이 있다 (G3) · 곡선을 내지 않는다"
        return rep
    rep["gates"]["G3_converged"] = {"pass": True}
    e0 = res[main[0]["tag"]]["E_Ry"]
    if main[0]["delta_A"] != 0.0:
        raise ValueError("첫 주 점이 δ = 0 이 아니다")
    ds, ys = [], []
    for p in main:
        y = (res[p["tag"]]["E_Ry"] - e0) * RY_EV / A * EV_A2_TO_J_M2
        ds.append(p["delta_A"])
        ys.append(y)
    tnum = [None] * len(ds)
    for i in range(1, len(ds) - 1):
        tnum[i] = (ys[i + 1] - ys[i - 1]) / (ds[i + 1] - ds[i - 1]) * 10.0
    f0 = res[main[0]["tag"]].get("Fmax_eVA")
    g1 = "통과" if f0 is not None and f0 <= GATES["G1_force_flag_eVA"] else (
        "표지" if f0 is not None and f0 <= GATES["G1_force_stop_eVA"] else "멈춤")
    rep["gates"]["G1_force_delta0"] = {"Fmax_eVA": f0, "state": g1}
    wr = ys[-1]
    dpl = abs(ys[-1] - ys[-2])
    g2 = dpl <= GATES["G2_plateau_abs_J_m2"] and dpl <= GATES["G2_plateau_rel"] * abs(wr)
    rep["gates"]["G2_plateau"] = {"diff_last_two_J_m2": dpl, "pass": g2}
    fd = GATES["G4_fit_dmax_A"]
    sel = [(d, y) for d, y in zip(ds, ys) if d <= fd]
    fit = uber_fit([d for d, _ in sel], [y for _, y in sel])
    g4 = fit["R2"] >= GATES["G4_R2_min"]
    rep["gates"]["G4_uber"] = {"R2": fit["R2"], "RMSE_fit_J_m2": fit["RMSE_fit_J_m2"], "n_fit": fit["n_fit"],
                               "fit_dmax_A": fd, "pass": g4}
    ref = man.get("ref_wad_xie_J_m2")
    g5 = wr > 0 and (ref is None or wr >= ref - GATES["G5_tol_J_m2"])
    rep["gates"]["G5_sanity"] = {"W_sep_rigid_positive": wr > 0, "ref_wad_xie_J_m2": ref, "pass": g5}
    if kp and all(res[p["tag"]]["status"] == "끝" and "E_Ry" in res[p["tag"]] for p in kp):
        wk = (res[kp[-1]["tag"]]["E_Ry"] - res[kp[0]["tag"]]["E_Ry"]) * RY_EV / A * EV_A2_TO_J_M2
        rep["gates"]["kprobe"] = {"dW_J_m2": wk - wr, "pass": abs(wk - wr) <= GATES["kprobe_tol_J_m2"], "k": kp[0]["k"]}
    else:
        rep["gates"]["kprobe"] = {"pass": None, "note": "탐침 점 없음 또는 미완"}
    wf, lf = fit["W_J_m2"], fit["l_A"]
    for d, y, t in zip(ds, ys, tnum):  # G4 를 못 넘으면 UBER 칸은 비운다 (카드 G4 '원자료 표만')
        yu = uber_curve(d, wf, lf) if g4 else None
        rep["points"].append({"delta_A": d, "dE_per_A_J_m2": y, "dE_uber_J_m2": yu,
                              "resid_J_m2": None if yu is None else y - yu, "in_fit": d <= fd, "T_num_GPa": t,
                              "T_uber_GPa": wf / lf ** 2 * d * math.exp(-d / lf) * 10.0 if g4 else None})
    rep["W_sep_rigid_J_m2"] = wr if g2 else None
    rep["W_sep_rigid_lower_bound_J_m2"] = None if g2 else wr
    if g4:
        fit["RMSE_all_J_m2"] = rmse(ds, ys, wf, lf)
        rep["uber"] = fit
    else:
        rep["uber"] = {"state": "맞춤 실패 (G4) — 원자료 표만"}
    if want_d3:
        d3, note = d3_energies(dirpath, main)
        rep["d3_note"] = note
        if d3:
            y3 = [y + (d3[p["tag"]] - d3[main[0]["tag"]]) * RY_EV / A * EV_A2_TO_J_M2 for y, p in zip(ys, main)]
            rep["d3_curve_J_m2"] = y3
            sel3 = [(d, y) for d, y in zip(ds, y3) if d <= fd]
            f3 = uber_fit([d for d, _ in sel3], [y for _, y in sel3])
            if f3["R2"] >= GATES["G4_R2_min"]:
                f3["RMSE_all_J_m2"] = rmse(ds, y3, f3["W_J_m2"], f3["l_A"])
                rep["uber_d3"] = f3
            else:
                rep["uber_d3"] = {"state": "맞춤 실패 (G4 문턱 · D3 부 곡선) — D3 원자료 곡선만", "R2": f3["R2"],
                                  "RMSE_fit_J_m2": f3["RMSE_fit_J_m2"]}
    stops = [k for k, v in rep["gates"].items() if v.get("pass") is False or v.get("state") == "멈춤"]
    rep["verdict"] = "게이트 통과" if not stops else "게이트 걸림: " + " · ".join(stops)
    return rep


def _cell(x, f):
    return "" if x is None else f % x


def write_points_csv(rep, path):
    """점마다 CSV (POINT_CSV_COLS 순서 · ASCII) — 곡선이 없으면 (G3) 쓰지 않고 False."""
    if not rep.get("points"):
        return False
    with open(path, "w", encoding="ascii", newline="") as fh:
        fh.write(",".join(POINT_CSV_COLS) + "\n")
        for p in rep["points"]:
            fh.write(",".join(["%s" % p["delta_A"], "%.6f" % p["dE_per_A_J_m2"], _cell(p["dE_uber_J_m2"], "%.6f"),
                               _cell(p["resid_J_m2"], "%.6f"), "1" if p["in_fit"] else "0", _cell(p["T_num_GPa"], "%.5f"),
                               _cell(p["T_uber_GPa"], "%.5f")]) + "\n")
    return True


def summary_rows(rep):
    return [(q, get(rep), u, dfn, di) for q, u, dfn, di, get in SUMMARY_ROWS]


def write_summary_csv(rep, path):
    """한 줄 한 양 CSV (SUMMARY_COLS · ASCII) — dem_input 'yes' 는 W_sep_rigid 하나 · 곡선이 없으면 쓰지 않고 False."""
    if not rep.get("points"):
        return False
    with open(path, "w", encoding="ascii", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(SUMMARY_COLS)
        for q, v, u, dfn, di in summary_rows(rep):
            w.writerow([q, _cell(v, "%.6g"), u, dfn, di])
    return True


# ── 2 단계 이완 (결과 전 개정 3 · 개정 5 · θ 카드 개정 1 B 의 DFT 쪽 게이트 R0–R5 · 강체 경로는 위 그대로) ─────────────
RELAX_CARD_KEY = "⏩_개정_3_2026_12_08_결과_전 (2 단계 · 1저자 12-08 밤 결정)"
RELAX_DECISION = "D-2026-12-08-dem-req03-gb-sep-amend3-stage2"
AMEND5_KEY = "⏩_개정_5_2026_12_09_결과_전 (2 단계 이완 길 · 권고대로)"
AMEND5_DECISION = "D-2026-12-09-dem-req03-gb-sep-amend5-relax-path"
THETA_CARD = "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json"
THETA_AMEND1_KEY = "⏩_개정_1_2026_12_09_결과_전 (빈칸 8 · DFT 쪽 게이트 R0–R4 · 권고대로)"
THETA_AMEND1_DECISION = "D-2026-12-09-dem-req03-gb-theta-uma-amend1"
RELAX_READ_SCHEMA = "gb_rigid_separation.read_relax v2 (결과 전 개정 5 · θ 개정 1 B · 2026-12-09)"
OPEN_DELTA_A = 10.0
DIP_WIDTH_A, DIP_MIN_CLEAR_A = 1.0, 4.0
DIP_RULE = ("진공 [z_top, c + z_bot] 가운데 · 폭 1 Å · 양쪽 핵에서 ≥ 4 Å (선례 db/inputs/wad_aprime_s3v2_2026_09_26 · "
            "build_aprime_interfaces.dip_region) · emaxpos = lo / c · eopreg = 1 Å / c (분율 · 소수 5 자리 · QE 톱니가 내려가는 구간)")
RELAX_GATES = {"R0_mem_per_card_GB": 23.0, "R2_force_eVA": 0.026, "R3_tol_J_m2": 0.01, "R4_B_GPa": 21.7, "R4_tol_J_m2": 0.01,
               "R5_flag_J_m2": 0.005, "setting_tol_J_m2": 0.10, "control_tol_meV": 2.0,
               "G1_force_flag_eVA": GATES["G1_force_flag_eVA"], "G1_force_stop_eVA": GATES["G1_force_stop_eVA"],
               "G2_plateau_abs_J_m2": GATES["G2_plateau_abs_J_m2"], "G2_plateau_rel": GATES["G2_plateau_rel"],
               "R1_rerun_beta": 0.1, "R1_rerun_max": 1, "R4_dc_frac": 0.01, "R4_retry_ngpu": 4}
R2_RULE = ("QE 기준 — 마지막 힘 블록의 원자 힘 성분 최대 |F_i,α| ≤ 0.026 eV/Å (forc_conv_thr 1.0d-3 Ry/Bohr · θ 개정 1 B R2) · "
           "원자마다 벡터 크기 최대는 기록만")
RELAX_NSTEP = 200        # 개정 5 ⑦ — QE 기본 50 은 156–208 원자 입계에 짧다 · 닿으면 R1
R0_GATE_FILE = "r0_gate.txt"   # 실행기가 쓰는 R0 기록 (R0.txt 와 이름이 대소문자만 다르면 Windows 체크아웃에서 겹친다)
R0_RULE = ("θ 개정 1 B R0 식 — 장마다 max(E_pw + 1.7, 탐침 실측 최대 + 1.1) GB ≤ LIMIT_GB (E_pw = 그 입력 · 그 장 수의 "
           "'Estimated max dynamical RAM per process') · 넘으면 다음 장 수 · 4 장도 넘으면 멈추고 묻는다")
R0_TODO = ("R0 탐침이 채운다 (run_gb_relax_ibb.sbatch PROBE=1 → gb_rigid_separation.py r0-fill · 장마다 max(E_pw + 1.7, "
           "탐침 실측 최대 + 1.1) GB · θ 개정 1 B)")
R0_PEAK_DECISION = "D-2026-12-23-dem-req03-stage2-r0-measured-peak-record-only"   # 카드 개정 7 · 정상으로 끝난 잡의 실측 최대는 기록만
SECOND_R1_STOPS = {"runner_status", "R1_converged_open", "R2_force_open", "R5_dipole"}   # 010r1 이 열린 이완 SCF 미수렴으로 멈춰 걸리는 게이트 — 이 밖이 걸리면 두 번째 잇기를 받지 않는다
SECOND_R1_PASS = ("inputs_sha256", "carried_sha256", "R0_mem", "R1_converged_gb", "E_final_line_gb", "R2_force_gb", "output_geom_gb")
R0_FILL_MARK = "r0-fill:"   # r0-fill 이 BASIS 끝에 붙이는 표지 (봉인 재현 대조가 채운 줄을 가른다)
R0_PARENT_MARK = "parent_estimate"   # 파생 폴더 (rerun · stress · c-scan) 에 복사한 부모 R0 표지 (직접 탐침과 구별)
RERUN_LEDGER_FILE = "rerun_ledger.json"   # 부모 폴더에 원자적 (O_CREAT|O_EXCL) 으로 기록해 사슬당 다시 돌리기 1 회 집행
RUNTIME_LIB_SHA256 = "de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53"   # tools/lib/qe_gpu_runtime.sh 정본 sha256
RECEIPT_KEYS = ("STEP", "RC", "IN_SHA256", "PP_SHA256", "OUT_SHA256", "RUNTIME_SHA256")
CANONICAL_PSEUDO_SHA256 = hashlib.sha256("".join(f"{v}  {k}\n" for k, v in sorted(PSEUDO_SHA256.items())).encode("utf-8")).hexdigest()
APPROVED_STAGE2_010_SUMS_SHA256 = "efee2118a967ad469458b16ddb2471f75319c78e24861f177ad49c0f100afe8a"
LEGACY_010_JOB_ID = "402147"
LEGACY_010_JOB_NAME = "gbrlx010"
LEGACY_010_FACE_NAME = "010_0.25"
LEGACY_PROOF_FILE = "legacy_parent_proof.json"   # 구 러너 부모 증명 — gb_relax_parent_proofs.py legacy 가 402147 회수 폴더에서 낸다 (2026-12-15)
LEGACY_COLLECT_FILE = "collect_402147.txt"       # 402147 회수 블록 기록 — 이 파일이나 위 증명이 있으면 구 러너 회수 폴더 (.postcheck · .receipt 는 손으로 만든 것)
REDACTION_PROOF_FILE = "redaction_proof.txt"     # 가린 회수 증명 — 회수 블록 v2 가 가리기 전 원본과 대조해 적는다 (OUT_SHA256 만 · 2026-12-15)
RY_BOHR3_TO_KBAR = 147105.07848260711
STAGE2_LEDGER_FILE = ".gb_relax_ledger.json"   # 저장소 공용 부모 지문 장부 (부모 복사 우회 · stress 실패 이력 추적)
LEDGER_TEST_SWITCH = "GB_RELAX_LEDGER_TEST_ONLY"   # 시험 전용 — 이 값이 '1' 일 때만 GB_RELAX_LEDGER (다른 장부 경로) 를 받는다 (공식 블록 · 문서는 안 쓴다 · 12-17 리뷰 GM P2-g)
CSCAN_BRANCH_MAX_DISP_A = 0.8   # c-scan 끝점의 아핀 스케일 기준 구조 대비 최대 원자 변위 상한 (같은 구조 가지)
CSCAN_BRANCH_RMSD_A = 0.4       # c-scan 끝점의 아핀 스케일 기준 구조 대비 RMSD 상한 (같은 구조 가지)
REDUCE_T = {"a2": (0.5, 0.0, 0.0), "b2": (0.0, 0.5, 0.0), "ab2": (0.5, 0.5, 0.0)}
REDUCE_TOL_A = 0.05   # θ 카드 §4 ④ 같음 문턱과 같은 값 (구조 점검 최악 0.026 Å)
PS_BOND_A = 2.6
SYM_ACCEP = 1.0e-5       # QE symm_base accep (분율 · 성분마다) — 대칭 연산 판정
SYM_FRAC_N = (2, 3, 4, 6)   # QE 가 받는 분율 이동 성분 0 · ±1/n
RELAX_SETTINGS = dict(SETTINGS, relax=f"relax · BFGS · forc_conv_thr 1.0d-3 Ry/Bohr · etot_conv_thr 1.0d-5 Ry · nstep {RELAX_NSTEP} · "
                                      "셀 고정 (이온만) · tprnfor · tstress 없음 (개정 5 — R4 는 이완 뒤 stress SCF 한 번)",
                      dipfield="열린 상태만 · tefield · dipfield · edir 3 · eamp 0 · " + DIP_RULE,
                      rigid="강체 점 (δ 8 · δ 10 · scf) 은 dipfield 없이 (개정 5 ② · 1 단계 17 점과 같은 꼴)", nstep=RELAX_NSTEP)
_RELAX_ADDED = ("    tstress     = .true.", "    forc_conv_thr = 1.0d-3", "    etot_conv_thr = 1.0d-5", "    tefield     = .true.",
                "    dipfield    = .true.", "    edir        = 3", "    eamp        = 0.0d0", "&IONS", "    ion_dynamics = 'bfgs'")


def _frac_inplane(m):
    """데카르트 → 분율 (c ∥ z · a · b 면내) 함수."""
    a, b, c = m
    det = a[0] * b[1] - a[1] * b[0]
    if abs(det) < 1e-12:
        raise ValueError("면내 기저가 겹친다")

    def f(r):
        return [(r[0] * b[1] - r[1] * b[0]) / det, (a[0] * r[1] - a[1] * r[0]) / det, r[2] / c[2]]
    return f


def _min_image(df, m, ncs=(0,)):
    """분율 차 df 의 최소 영상 거리 — 면내는 반올림 ± 1 을 다 보고 (빗각 셀), c 방향은 ncs 의 정수만."""
    a, b, c = m
    best = None
    for nc in ncs:
        for na in (-1, 0, 1):
            for nb in (-1, 0, 1):
                fa = df[0] - round(df[0]) + na
                fb = df[1] - round(df[1]) + nb
                fc = df[2] + nc
                v = [fa * a[i] + fb * b[i] + fc * c[i] for i in range(3)]
                d = _norm(v)
                if best is None or d < best[0]:
                    best = (d, v)
    return best


def reduce_by_translation(m, sites, t=REDUCE_T["a2"], tol=REDUCE_TOL_A):
    """면내 반 이동 t (분율) 가 모든 원자를 같은 원소 원자로 보내면 셀을 반으로 줄인다 (111_0.45 312 → 156 원자).

    조건 (하나라도 어기면 ValueError · 최악 원자를 이름으로): 같은 원소 최근접 짝이 tol 안 · 짝이 1:1 (순열) · 두 번 옮기면 제자리
    (반 이동) · 고정점 없음 · 짝이 셀 경계 (여는 면) 양쪽에 갈리지 않음.
    새 기저: a2 → (a/2, b) · b2 → (a, b/2) · ab2 → ((a+b)/2, b) 다음 v₂ −= round(v₁·v₂/|v₁|²) v₁ (111: b − 2·(a/2) = b − a).
    짝은 평균 (짝 거리의 반만큼 움직인다 · 최소 제곱으로 가장 가까운 대칭 구조) · 순서 = 짝의 앞 원자 순서."""
    if abs(t[2]) > 0 or sorted(abs(x) for x in t[:2]) not in ([0.0, 0.5], [0.5, 0.5]):
        raise ValueError(f"반 이동만 (면내 a/2 · b/2 · (a+b)/2) — {t}")
    a, b, c = m
    n = len(sites)
    if n % 2:
        raise ValueError(f"원자 수 {n} 이 홀수 — 반 이동 대칭일 수 없다")
    cart = [[f[0] * a[i] + f[1] * b[i] + f[2] * c[i] for i in range(3)] for _, f in sites]
    tc = [t[0] * a[i] + t[1] * b[i] for i in range(3)]
    part, dist = [None] * n, [None] * n
    for i, (el, f) in enumerate(sites):
        g = [f[0] + t[0], f[1] + t[1], f[2]]
        best = None
        for j, (el2, f2) in enumerate(sites):
            if el2 != el:
                continue
            d, _ = _min_image([f2[0] - g[0], f2[1] - g[1], f2[2] - g[2] - round(f2[2] - g[2])], m)
            if best is None or d < best[0]:
                best = (d, j)
        if best is None:
            raise ValueError(f"원자 {i} ({el}) 의 짝이 없다")
        dist[i], part[i] = best
    worst = max(dist)
    wi = dist.index(worst)
    if worst > tol:
        raise ValueError(f"이동 {list(t)} 은 대칭이 아니다 — 최악 원자 {wi} ({sites[wi][0]}) {worst:.3f} Å > {tol} Å")
    if sorted(part) != list(range(n)):
        raise ValueError("짝이 1:1 이 아니다 (두 원자가 같은 짝)")
    if any(part[part[i]] != i for i in range(n)):
        raise ValueError("두 번 옮겨 제자리로 안 온다 (반 이동이 아니다)")
    if any(part[i] == i for i in range(n)):
        raise ValueError("자기 자신이 짝인 원자가 있다")
    for i in range(n):
        if abs(cart[part[i]][2] - cart[i][2]) > c[2] / 2:
            raise ValueError(f"원자 {i} 와 짝 {part[i]} 이 여는 면 (셀 경계) 양쪽에 갈렸다")
    if t[0] and t[1]:
        v1, v2 = [(a[i] + b[i]) / 2 for i in range(3)], list(b)
    elif t[0]:
        v1, v2 = [x / 2 for x in a], list(b)
    else:
        v1, v2 = list(a), [x / 2 for x in b]
    k = round(_dot(v1, v2) / _dot(v1, v1))
    v2 = [v2[i] - k * v1[i] for i in range(3)]
    m2 = [v1, v2, list(c)]
    to_f = _frac_inplane(m2)
    new, pairs, moves = [], [], []
    for i in range(n):
        j = part[i]
        if j < i:
            continue
        # 짝 j 를 −t 로 되돌린 영상 가운데 i 에 가장 가까운 것 (면내만 · z 는 그대로)
        rj = [cart[j][q] - tc[q] for q in range(3)]
        fi, fj = to_f(cart[i]), to_f(rj)
        _, dv = _min_image([fj[0] - fi[0], fj[1] - fi[1], fj[2] - fi[2]], m2)
        r = [cart[i][q] + dv[q] / 2 for q in range(3)]
        moves.append(_norm(dv) / 2)
        fr = to_f(r)
        new.append((sites[i][0], [fr[0] % 1.0, fr[1] % 1.0, fr[2]]))
        pairs.append([i, j])
    area0, area1 = _norm(_cross(a, b)), _norm(_cross(v1, v2))
    if abs(area1 - area0 / 2) > 1e-6 * area0:
        raise ValueError("새 넓이가 반이 아니다")
    info = {"translation_frac": list(t), "tol_A": tol, "worst_A": round(worst, 4),
            "worst_atom": {"index": wi, "element": sites[wi][0], "partner": part[wi]},
            "pairs_0based": pairs, "pick": "짝 평균 (최소 제곱으로 가장 가까운 대칭 구조 · 원자마다 짝 거리의 반만큼)",
            "max_move_A": round(max(moves), 4), "basis": f"v1 · v2 = {'(a+b)/2 · b' if t[0] and t[1] else ('a/2 · b' if t[0] else 'a · b/2')}"
                                                       f" 다음 v2 −= {k} v1",
            "basis_vectors_A": [[round(x, 6) for x in v1], [round(x, 6) for x in v2]], "nat_source": n,
            "area_source_A2": round(area0, 6)}
    return m2, new, info


def ps_bonds_check(m, cart, cutoff=PS_BOND_A):
    """P 마다 S 넷 (cutoff 안 · 주기) · 셀 경계 (여는 면 z = 0 ≡ c) 를 가로지르는 P–S 결합 0 — 어기면 ValueError."""
    to_f = _frac_inplane(m)
    fr = [(el, to_f(p)) for el, p in cart]
    s_list = [f for el, f in fr if el == "S"]
    counts, cross = [], []
    for ip, (el, fp) in enumerate(fr):
        if el != "P":
            continue
        n_in = 0
        for fs in s_list:
            df = [fs[q] - fp[q] for q in range(3)]
            d0, _ = _min_image(df, m, (0,))
            d1, _ = _min_image(df, m, (-1, 1))
            if d0 < cutoff or d1 < cutoff:
                n_in += 1
            if d1 < cutoff and d1 < d0:
                cross.append(ip)
        counts.append(n_in)
    if not counts:
        raise ValueError("P 가 없다")
    if cross:
        raise ValueError(f"여는 면 (셀 경계) 을 가로지르는 P–S 결합 {len(cross)} 개 (P 자리 {sorted(set(cross))[:5]}) — PS₄ 가 갈린다")
    if any(x != 4 for x in counts):
        raise ValueError(f"S 가 넷이 아닌 P 가 있다 ({sorted(set(counts))} · {cutoff} Å 안)")
    return {"P": len(counts), "S_per_P": 4, "cutoff_A": cutoff, "bonds_across_open_plane": 0}


def _ps_bond_graph(m, cart, cutoff=PS_BOND_A):
    """P 원자 인덱스 → 결합된 S 원자 인덱스 집합 (cutoff 안 · 주기 최소 영상) — c-scan 같은 구조 가지 토폴로지 대조용."""
    to_f = _frac_inplane(m)
    fr = [(el, to_f(p)) for el, p in cart]
    s_idx = [(j, f) for j, (el, f) in enumerate(fr) if el == "S"]
    graph = {}
    for ip, (el, fp) in enumerate(fr):
        if el != "P":
            continue
        bonded = set()
        for js, fs in s_idx:
            df = [fs[q] - fp[q] for q in range(3)]
            d0, _ = _min_image(df, m, (0,))
            d1, _ = _min_image(df, m, (-1, 1))
            if d0 < cutoff or d1 < cutoff:
                bonded.add(js)
        graph[ip] = frozenset(bonded)
    return graph


def dip_region(zs, c, width=DIP_WIDTH_A, min_clear=DIP_MIN_CLEAR_A):
    """열린 셀 (높이 c) 의 쌍극자 보정 구간 — QE 톱니가 내려가는 분율 구간 [emaxpos, emaxpos + eopreg] 를 진공 가운데에.

    진공 = [z_top, c + z_bot] (핵 z 는 [0, c) 안) · 가운데 ± 폭/2 · 소수 5 자리로 적은 뒤의 구간으로 다시 잰다 ·
    양쪽 핵까지 min_clear (반올림 여유 1e-3 Å) 미만이거나 구간 안에 핵이 있으면 ValueError."""
    z_top, z_bot = max(zs), min(zs)
    if z_bot < 0 or z_top >= c:
        raise ValueError(f"핵 z [{z_bot:.3f}, {z_top:.3f}] 가 셀 [0, {c:.3f}) 밖")
    lo_u = 0.5 * (z_top + c + z_bot) - width / 2            # 펼친 좌표 (진공 [z_top, c + z_bot] 안)
    emaxpos, eopreg = round((lo_u % c) / c, 5), round(width / c, 5)
    lo_r, w_r = lo_u - (lo_u % c) + emaxpos * c, eopreg * c   # 적은 값으로 다시 펼친 구간
    mid_r = lo_r + w_r / 2
    inside = [z for z in zs if min((z - mid_r) % c, (mid_r - z) % c) <= w_r / 2]
    clear = (lo_r - z_top, (c + z_bot) - (lo_r + w_r))
    if inside or min(clear) < min_clear - 1e-3:
        raise ValueError(f"쌍극자 구간 [{lo_r:.3f}, {lo_r + w_r:.3f}] Å 이 진공에 안 든다 — 핵까지 {min(clear):.2f} Å "
                         f"(규칙 ≥ {min_clear} Å) · 구간 안 핵 {len(inside)} 개")
    return {"tefield": True, "dipfield": True, "edir": 3, "eamp": 0.0, "emaxpos": emaxpos, "eopreg": eopreg,
            "region_A": [round(lo_r, 4), round(lo_r + w_r, 4)], "c_A": round(c, 6),
            "clearance_A": {"to_top_atom": round(clear[0], 3), "to_bottom_image": round(clear[1], 3)},
            "min_clear_rule_A": min_clear, "width_A": width, "rule": DIP_RULE}


def _dip_clearance_check(zs, c, emaxpos, eopreg, min_clear=DIP_MIN_CLEAR_A):
    """열린 상태 끝 구조에서 고정된 톱니 구간 [emaxpos, emaxpos + eopreg] (주기 c) 의 진공 여유를 확인한다 (Q2)."""
    lo, w = (emaxpos % 1.0) * c, eopreg * c
    hi = lo + w
    inside = [z for z in zs if ((z - lo) % c) <= w]
    to_top = min((lo - z) % c for z in zs)
    to_bot = min((z - hi) % c for z in zs)
    ok = (not inside) and min(to_top, to_bot) >= min_clear - 1e-3
    return {"pass": ok, "inside_atoms": len(inside), "c_A": round(c, 6),
            "region_A": [round(lo, 4), round(hi, 4)],
            "clearance_A": {"to_top_atom": round(to_top, 3), "to_bottom_image": round(to_bot, 3)},
            "min_clear_rule_A": min_clear}


def write_relax_input(tag, m, cart, delta, k, calc="relax", dip=None, nstep=RELAX_NSTEP, tstress=False):
    """write_input (1 단계와 같은 줄) 에 이완 · 쌍극자 · stress 줄만 끼운다 — 다른 줄은 바이트까지 같다 (대조 잡 · strip_to_rigid 로 확인).
    relax = calculation 'relax' · forc_conv_thr · etot_conv_thr · nstep · &IONS bfgs (tstress 없음 · 개정 5) · scf = 1 단계 줄 그대로
    (tstress=True 면 그 한 줄만 더 — R4 stress SCF)."""
    if calc not in ("relax", "scf"):
        raise ValueError(f"calc {calc} — relax · scf 만 (셀 고정)")
    if tstress and calc != "scf":
        raise ValueError("tstress 는 scf 에만 — 이완 중에는 stress 를 안 센다 (개정 5 · R4 는 이완 뒤 SCF 한 번)")
    if calc == "relax" and (isinstance(nstep, bool) or not isinstance(nstep, int) or nstep < 1):
        raise ValueError(f"nstep {nstep!r} — 이완은 정수 nstep 을 적는다 (개정 5 ⑦ {RELAX_NSTEP})")
    L = write_input(tag, m, cart, delta, k).split("\n")
    anchors = {"    calculation = 'scf'": 0, "    tprnfor     = .true.": 0, "    degauss     = 0.01": 0, "ATOMIC_SPECIES": 0}
    out = []
    for ln in L:
        if ln in anchors:
            anchors[ln] += 1
        if ln == "    calculation = 'scf'" and calc == "relax":
            out.append("    calculation = 'relax'")
            continue
        if ln == "ATOMIC_SPECIES" and calc == "relax":
            out += ["&IONS", "    ion_dynamics = 'bfgs'", "/"]
        out.append(ln)
        if ln == "    tprnfor     = .true.":
            if calc == "relax":
                out += ["    forc_conv_thr = 1.0d-3", "    etot_conv_thr = 1.0d-5", f"    nstep       = {nstep}"]
            if tstress:
                out.append("    tstress     = .true.")
            if dip:
                out += ["    tefield     = .true.", "    dipfield    = .true."]
        if ln == "    degauss     = 0.01" and dip:
            out += ["    edir        = 3", "    eamp        = 0.0d0", f"    emaxpos     = {dip['emaxpos']:.5f}",
                    f"    eopreg      = {dip['eopreg']:.5f}"]
    if any(v != 1 for v in anchors.values()):
        raise ValueError(f"write_input 꼴이 바뀌었다 — 끼울 자리 {anchors}")
    return "\n".join(out)


def strip_to_rigid(txt):
    """write_relax_input 이 끼운 줄을 빼고 calculation → 'scf' · prefix · outdir → 자리표 — 1 단계 입력과 바이트 대조용."""
    out, skip_slash = [], False
    for ln in txt.split("\n"):
        if skip_slash:
            skip_slash = False
            if ln == "/":
                continue
        if ln in _RELAX_ADDED or ln.startswith(("    emaxpos     = ", "    eopreg      = ", "    nstep       = ")):
            skip_slash = ln == "    ion_dynamics = 'bfgs'"
            continue
        if ln == "    calculation = 'relax'":
            ln = "    calculation = 'scf'"
        elif ln.startswith("    prefix      = "):
            ln = "    prefix      = '<tag>'"
        elif ln.startswith("    outdir      = "):
            ln = "    outdir      = './tmp_<tag>'"
        out.append(ln)
    return "\n".join(out)


def _repo_root():
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _rel(path, need=False):
    """저장소 안이면 저장소 상대 경로 (홈 · 기계 경로를 manifest 에 남기지 않는다) · 밖이면 이름만 —
    need = True (판독이 그 경로로 다시 찾는 파일: 대조 잡 기준 · 빌릴 G2) 면 저장소 밖을 거부한다."""
    p, r = os.path.abspath(path), _repo_root()
    if p.startswith(r + os.sep):
        return os.path.relpath(p, r)
    if need:
        raise ValueError(f"{os.path.basename(p)}: 저장소 밖 경로 — 판독이 저장소 상대 경로로 다시 찾는다 (db/raw · db/inputs 안에 두고 준다)")
    return os.path.basename(p)


def _sha_file(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def r0_lines(nat):
    """R0.txt 본문 — 장 수 1–4 마다 'NGPU=<N> PER_CARD_GB=none BASIS=R0 탐침이 채운다' (θ 개정 1 B · 탐침 끝 줄을 r0-fill 이 옮겨 적는다)."""
    L = [f"# R0 — θ 카드 개정 1 B ({THETA_AMEND1_DECISION}) · {R0_RULE}",
         "# run_gb_relax_ibb.sbatch 가 NGPU 줄을 읽는다 — none 이거나 LIMIT_GB 를 넘으면 시작하지 않는다 (SHA256SUMS 에 든다) · "
         "NGPU 줄은 R0 탐침 끝 줄을 r0-fill 이 옮겨 적고 봉인을 다시 한다 (탐침 입력 sha256 = 이 폴더 입력일 때만)",
         f"N={nat}", f"LIMIT_GB={RELAX_GATES['R0_mem_per_card_GB']:g}"]
    L += [f"NGPU={g} PER_CARD_GB=none BASIS={R0_TODO}" for g in (1, 2, 3, 4)]
    return "\n".join(L) + "\n"


def _parent_r0_text(r0_txt, mode, parent_dir, clear_ngpu=()):
    """파생 폴더 (rerun · stress · c-scan) 로 복사한 부모 R0.txt 에 parent_estimate 출처를 명시한다 (직접 탐침과 구별).
    clear_ngpu 에 지정된 장 수 (예: stress OOM 뒤 4 장) 는 PER_CARD_GB=none 으로 비워 직접 탐침 · r0-fill 을 강제한다."""
    hdr = f"# R0_SOURCE={R0_PARENT_MARK} (부모 {parent_dir} 에서 복사 · {mode} 입력 직접 탐침 아님)"
    out_lines = [hdr]
    for ln in r0_txt.rstrip("\n").split("\n"):
        if ln.startswith(f"# R0_SOURCE={R0_PARENT_MARK}"):
            continue
        mm = re.match(r"^NGPU=(\d+) PER_CARD_GB=(\S+)(.*)$", ln)
        if mm:
            ng, val = int(mm.group(1)), mm.group(2)
            if ng in clear_ngpu:
                out_lines.append(
                    f"NGPU={ng} PER_CARD_GB=none BASIS=stress OOM 뒤 {ng} 장 직접 탐침 필요 "
                    f"(run_gb_relax_ibb.sbatch PROBE=1 NGPU={ng} → gb_rigid_separation.py r0-fill --ngpu {ng})")
                continue
            if val != "none" and R0_PARENT_MARK not in ln:
                ln = f"{ln} · R0_SOURCE={R0_PARENT_MARK}"
        out_lines.append(ln)
    return "\n".join(out_lines) + "\n"


# ── QE 대칭 흉내 (개정 5 ⑧ · 짓기에서 QE 가 찾아야 할 대칭 연산 수) ─────────────────────────────────
_AXIS_OPS = {(1, 1, 1): "E", (-1, -1, 1): "C2z", (1, 1, -1): "σz", (-1, -1, -1): "I", (1, -1, -1): "C2x", (-1, 1, -1): "C2y",
             (-1, 1, 1): "σx", (1, -1, 1): "σy"}


def _rot48():
    """데카르트 축 순열 × 부호 = 회전 · 회전반전 48 개 (QE set_sym_bl 의 입방 군 — 육방 60° · 120° 회전은 없다) → [(이름, R)]."""
    out = []
    for perm in itertools.permutations(range(3)):
        for sg in itertools.product((1, -1), repeat=3):
            R = tuple(tuple(sg[i] if perm[i] == j else 0 for j in range(3)) for i in range(3))
            nm = _AXIS_OPS[sg] if perm == (0, 1, 2) else "R(" + ",".join(f"{'+' if s > 0 else '-'}{'xyz'[p]}" for s, p in zip(sg, perm)) + ")"
            out.append((nm, R))
    return out


def _inv3(a):
    """3×3 역행렬 (순환 여인수) — 행렬식이 0 이면 ValueError."""
    det = (a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1]) - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
           + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]))
    if abs(det) < 1e-12:
        raise ValueError("격자 행렬식 0")
    return [[(a[(j + 1) % 3][(i + 1) % 3] * a[(j + 2) % 3][(i + 2) % 3] - a[(j + 1) % 3][(i + 2) % 3] * a[(j + 2) % 3][(i + 1) % 3]) / det
             for j in range(3)] for i in range(3)]


def _qe_frac_ok(ft, eps=SYM_ACCEP):
    """QE sgam_at 의 분율 이동 규칙 — 성분마다 0 이거나 ±1/n (n = 2 · 3 · 4 · 6 · 1/n 의 차 < eps)."""
    for x in ft:
        if abs(x) <= eps:
            continue
        inv = 1.0 / abs(x)
        if abs(inv - round(inv)) >= eps or round(inv) not in SYM_FRAC_N:
            return False
    return True


def qe_symmetry(m, cart, accep=SYM_ACCEP):
    """QE (symm_base · sgam_at) 를 흉내낸 대칭 연산 — 격자를 지키는 데카르트 축 회전 R 마다 ft = 0 을 먼저 보고, 아니면 원자 0 을 같은 원소
    원자로 보내는 분율 이동 ft (QE 처럼 성분 0 · ±1/n 만) 로 모든 원자가 같은 원소 원자에 분율 성분마다 accep 안으로 가는지 본다 ·
    항등 + 0 아닌 ft 가 맞으면 초격자 → QE 는 분율 이동을 끈다 (ft = 0 연산만 센다).
    → {n_ops (QE 가 셀 수 · 항등 포함) · expected_line · ops · satisfied_any_ft (분율 규칙 · 초격자 전) · supercell ·
       near (항등 밖 연산마다 가장 가까운 ft 의 최악 원자 거리 Å · 기록) · accep_frac · rule}"""
    A = [[m[j][i] for j in range(3)] for i in range(3)]      # 열 = 격자 벡터
    Ai = _inv3(A)
    fr = [[sum(Ai[i][q] * p[q] for q in range(3)) for i in range(3)] for _, p in cart]
    els = [e for e, _ in cart]
    by = {}
    for j, e in enumerate(els):
        by.setdefault(e, []).append(j)

    def wrap(x):
        return x - round(x)

    def maps(rf, ft):   # 모든 원자 i: R f_i + ft 가 같은 원소 원자 j 의 f_j 와 분율 성분마다 accep 안
        return all(any(all(abs(wrap(fr[j][q] - rf[i][q] - ft[q])) < accep for q in range(3)) for j in by[e]) for i, e in enumerate(els))

    def cands(rf):
        return [[wrap(fr[na][q] - rf[0][q]) for q in range(3)] for na in by[els[0]]]

    def worst(rf, ft, cap):   # 가장 가까운 같은 원소 원자까지 거리 (Å) 의 최악 — cap 을 넘으면 멈춘다
        w = 0.0
        for i, e in enumerate(els):
            b = None
            for j in by[e]:
                d = [wrap(fr[j][q] - rf[i][q] - ft[q]) for q in range(3)]
                v = _norm([sum(A[p][q] * d[q] for q in range(3)) for p in range(3)])
                b = v if b is None or v < b else b
            w = max(w, b)
            if cap is not None and w > cap:
                break
        return w
    lat = []
    for nm, R in _rot48():
        RA = [[sum(R[p][q] * A[q][j] for q in range(3)) for j in range(3)] for p in range(3)]
        S = [[sum(Ai[i][p] * RA[p][j] for p in range(3)) for j in range(3)] for i in range(3)]
        if max(abs(S[i][j] - round(S[i][j])) for i in range(3) for j in range(3)) > 1e-6:
            continue
        S = [[round(x) for x in r] for r in S]
        lat.append((nm, [[sum(S[i][q] * f[q] for q in range(3)) for i in range(3)] for f in fr]))
    rf_e = [rf for nm, rf in lat if nm == "E"][0]
    supercell = any(max(abs(x) for x in ft) >= accep and maps(rf_e, ft) for ft in cands(rf_e))
    ops, any_ops, near = [], [], []
    for nm, rf in lat:
        if maps(rf, [0.0, 0.0, 0.0]):
            ops.append({"op": nm, "ft": [0.0, 0.0, 0.0]})
            any_ops.append(nm)
        else:
            good = [ft for ft in cands(rf) if maps(rf, ft)]
            if good:
                any_ops.append(nm)
                okq = [ft for ft in good if _qe_frac_ok(ft)]
                if okq and not supercell:
                    ops.append({"op": nm, "ft": [round(x, 6) for x in okq[0]]})
        if nm != "E":
            best = None
            for ft in cands(rf):
                w = worst(rf, ft, best)
                best = w if best is None or w < best else best
            near.append({"op": nm, "worst_A": round(best, 4)})
    n = len(ops)
    return {"n_ops": n, "expected_line": "No symmetry found" if n == 1 else f"{n} Sym. Ops.", "ops": ops,
            "lattice_ops": [nm for nm, _ in lat], "satisfied_any_ft": any_ops, "supercell": supercell, "near": near,
            "accep_frac": accep,
            "rule": "QE symm_base 흉내 — 격자를 지키는 데카르트 축 회전 × 분율 이동 (원자 0 짝 · 성분 0 · ±1/n) · 분율 성분마다 accep · "
                    "초격자면 분율 이동 끔 · 육방 60° · 120° 회전 · tefield 로 지우는 연산은 안 본다"}


# ── 끝난 잡 폴더에서 기하 넘기기 (verified-carry · CLAUDE.md 슬랩 규칙 · θ 개정 1 B R1 · R4) ─────────────────────
_NUMF = re.compile(r"-?\d+\.\d+")
_ALAT = re.compile(r"lattice parameter \(alat\)\s+=\s+([\d.]+)\s+a\.u\.")
_AXIS = re.compile(r"a\((\d)\) = \(\s*(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s*\)")
_NATL = re.compile(r"number of atoms/cell\s+=\s+(\d+)")
_NAT_LINE_ANY = re.compile(r"(?m)^\s*number of atoms/cell\s*=.*$")
_NAT_LINE_OK = re.compile(r"^\s*number of atoms/cell\s*=\s*(\d+)\s*$")
_INIT_SITE = re.compile(r"^\s*(\d+)\s+([A-Z][a-z]?)\s+tau\(\s*\d+\)\s*=\s*\(\s*(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s*\)\s*$")
_INPUT_FROM = re.compile(r"(?m)^\s*Reading input from\s+(.+?)\s*$")
_SCF_HDR = re.compile(r"(?m)^\s*Self-consistent Calculation\b")
_POS_HDR_ANY = re.compile(r"(?m)^\s*ATOMIC_POSITIONS\b")
_INIT_TBL_HDR = re.compile(r"(?m)^\s*site n\.\s+atom\s+positions \(alat units\)\s*$")
BOHR_A = 0.529177210903
CARRY_CELL_TOL_A = 2e-3   # 출력 머리 (alat 소수 4 자리 × crystal axes 6 자리) 로 다시 짠 셀의 반올림 여유
_OOM = re.compile(r"cannot allocate|out of memory|cudaErrorMemoryAllocation|CUDA error[^\n]*memory|insufficient memory|"
                  r"allocation fail", re.I)


def _pos_line(ln):
    """QE 좌표 줄 → (원소, [x, y, z]) · 아니면 None — 토큰 넷 (원소 + F 꼴 수 셋 · 토큰 통째로 · 유한) 만 (앞부분 읽기 · if_pos 꼬리 없음)."""
    t = ln.split()
    if len(t) != 4 or not re.fullmatch(r"[A-Z][a-z]?", t[0]) or not all(_NUMF.fullmatch(x) for x in t[1:]):
        return None
    v = [float(x) for x in t[1:]]
    return (t[0], v) if all(math.isfinite(x) for x in v) else None


def _pos_blocks(text):
    """출력의 'ATOMIC_POSITIONS (…)' 블록 전부 → [(단위, [(원소, 좌표)…], 끝남, 시작 글자 위치)] — 끝남 = 마지막 좌표 줄이 줄바꿈으로
    끝났다 (파일 끝에서 줄 가운데 잘린 블록은 거짓)."""
    out, pos = [], 0
    lines = text.split("\n")
    starts = []
    for ln in lines:
        starts.append(pos)
        pos += len(ln) + 1
    for i, ln in enumerate(lines):
        mm = re.fullmatch(r"\s*ATOMIC_POSITIONS\s*\(?\s*(\w+)\s*\)?\s*", ln)
        if not mm:
            continue
        rows, j = [], i + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        while j < len(lines):
            p = _pos_line(lines[j])
            if p is None:
                break
            rows.append(p)
            j += 1
        out.append((mm.group(1).lower(), rows, j < len(lines), starts[i]))
    return out


def _input_cell(txt):
    return [[float(x) for x in ln.split()] for ln in txt.split("CELL_PARAMETERS angstrom\n")[1].split("\n")[:3]]


def _input_rows(txt):
    if txt.count("ATOMIC_POSITIONS angstrom\n") != 1 or txt.count("K_POINTS") != 1:
        raise ValueError("입력 파일 ATOMIC_POSITIONS angstrom / K_POINTS 구간이 유일하지 않다")
    body = [ln for ln in txt.split("ATOMIC_POSITIONS angstrom\n")[1].split("K_POINTS")[0].split("\n") if ln.strip()]
    out = []
    for ln in body:
        row = _pos_line(ln)
        if row is None:
            raise ValueError(f"입력 ATOMIC_POSITIONS 좌표 줄 형식 오류 (허용 외 토큰/고정 플래그 금지: {ln.strip()[:60]})")
        out.append(row)
    return out


def _strip_qe_comment(ln):
    """QE 입력 한 줄에서 따옴표 바깥의 '!' 주석을 제거한 앞부분을 돌려준다."""
    q = ""
    for idx, ch in enumerate(ln):
        if q:
            if ch == q:
                q = ""
        elif ch in ("'", '"'):
            q = ch
        elif ch == "!":
            return ln[:idx]
    return ln


def _input_meta(txt):
    """QE 입력 파일의 namelist(&CONTROL · &SYSTEM) 메타데이터(nat · nstep · tprnfor · calculation)를 추출한다 (GG P1-1 · P2)."""
    cur_nl = None
    nat_vals, nstep_vals = [], []
    tprnfor_val, tprnfor_explicit = False, False
    calc_val = None
    for raw in txt.splitlines():
        code = _strip_qe_comment(raw).strip()
        if not code:
            continue
        m_nl = re.match(r"^&([A-Za-z_][A-Za-z0-9_]*)\b", code)
        if m_nl:
            cur_nl = m_nl.group(1).upper()
            continue
        if code == "/" or re.match(r"^/\s*$", code):
            cur_nl = None
            continue
        if re.match(r"^(?:ATOMIC_SPECIES|ATOMIC_POSITIONS|CELL_PARAMETERS|K_POINTS|CONSTRAINTS|OCCUPATIONS|ATOMIC_FORCES)\b", code, re.I):
            cur_nl = None
            continue
        if cur_nl == "SYSTEM":
            for m_n in re.finditer(r"(?:^|[\s,])nat\s*=\s*(\d+)(?=$|[\s,])", code, re.I):
                nat_vals.append(int(m_n.group(1)))
        elif cur_nl == "CONTROL":
            for m_ns in re.finditer(r"(?:^|[\s,])nstep\s*=\s*(\d+)(?=$|[\s,])", code, re.I):
                nstep_vals.append(int(m_ns.group(1)))
            for m_tp in re.finditer(r"(?:^|[\s,])tprnfor\s*=\s*\.(true|false|t|f)\.(?=$|[\s,])", code, re.I):
                tprnfor_explicit = True
                tprnfor_val = m_tp.group(1).lower() in ("true", "t")
            m_c = re.search(r"(?:^|[\s,])calculation\s*=\s*['\"]([^'\"]+)['\"]", code, re.I)
            if m_c:
                calc_val = m_c.group(1).strip().lower()
    nat_out = nat_vals[0] if (len(nat_vals) == 1 and nat_vals[0] >= 1) else None
    nstep_out = nstep_vals[0] if (len(nstep_vals) == 1 and nstep_vals[0] >= 1) else None
    return {"nat": nat_out, "nstep": nstep_out, "tprnfor": tprnfor_val, "tprnfor_explicit": tprnfor_explicit, "calculation": calc_val}


def _out_header(text):
    """출력 머리 → {n_runs ('Program PWSCF' 수) · nat · cell_A (alat × crystal axes) · init_sites (Cartesian axes · Å) · n_init_tables} — 못 읽은 칸은 None."""
    n_init_tables = max(text.count("positions (alat units)"), len(_INIT_TBL_HDR.findall(text)))
    h = {"n_runs": text.count("Program PWSCF"), "nat": None, "cell_A": None, "init_sites": None,
         "n_init_tables": n_init_tables,
         "input_files": [m.strip() for m in _INPUT_FROM.findall(text)]}
    nat_lines = _NAT_LINE_ANY.findall(text)
    if len(nat_lines) == 1:
        m_nat = _NAT_LINE_OK.match(nat_lines[0])
        nv = int(m_nat.group(1)) if m_nat else 0
        h["nat"] = nv if nv >= 1 else None
    else:
        h["nat"] = None
    alat_m = _ALAT.findall(text)
    i = text.find("crystal axes:")
    al = None
    if len(alat_m) == 1 and text.count("crystal axes:") == 1 and i >= 0:
        ax = _AXIS.findall(text[i:i + 800])[:3]
        if [a[0] for a in ax] == ["1", "2", "3"]:
            al = float(alat_m[0]) * BOHR_A
            h["cell_A"] = [[float(x) * al for x in a[1:]] for a in ax]
    ci = text.find("positions (alat units)")
    if al is not None and n_init_tables == 1 and ci >= 0:
        rows, ok_s = [], True
        for ln in text[ci:].split("\n")[1:]:
            if not ln.strip():
                if rows:
                    break
                continue
            ms = _INIT_SITE.match(ln)
            if not ms:
                break
            idx = int(ms.group(1))
            coords = [float(x) * al for x in ms.groups()[2:]]
            if idx != len(rows) + 1 or not all(math.isfinite(x) for x in coords):
                ok_s = False
                break
            rows.append((ms.group(2), coords))
        if ok_s and rows:
            h["init_sites"] = rows
    return h


def _has_later_ionic_trace(out_txt):
    """첫 SCF 이후 이온 이동 · BFGS 진행 흔적이 있으면 참 (손상된 좌표 이력을 '첫 SCF 멈춤' 으로 오분류하지 않는다)."""
    if len(_E.findall(out_txt)) > 1 or len(_E_RAW.findall(out_txt)) > 1:
        return True
    if _POS_HDR_ANY.search(out_txt) or len(_SCF_HDR.findall(out_txt)) > 1:
        return True
    if out_txt.count("convergence has been achieved") > 1:
        return True
    for marker in ("BFGS Geometry Optimization", "Begin final coordinates", "End final coordinates",
                   "bfgs converged", "bfgs failed", "maximum number of steps has been reached"):
        if marker in out_txt:
            return True
    if re.search(r"\bbfgs\s+(?:converged|failed)\b", out_txt, re.I):
        return True
    if re.search(r"number of bfgs steps\s*=", out_txt):
        return True
    if re.search(r"number of scf cycles\s*=\s*(?:[2-9]|\d{2,})", out_txt):
        return True
    return False


def _min_image_3d(cell, pa, pb):
    """임의 3x3 셀에서 두 데카르트 점의 주기 최소 영상 거리 (Å)."""
    a, b, c = cell
    vol = _dot(a, _cross(b, c))
    dx = [pa[k] - pb[k] for k in range(3)]
    if abs(vol) < 1e-12:
        return _norm(dx)
    ra, rb, rc = _cross(b, c), _cross(c, a), _cross(a, b)
    df = [_dot(dx, ra) / vol, _dot(dx, rb) / vol, _dot(dx, rc) / vol]
    best = _norm(dx)
    base = [df[k] - round(df[k]) for k in range(3)]
    for na in (-1, 0, 1):
        for nb in (-1, 0, 1):
            for nc in (-1, 0, 1):
                fa, fb, fc = base[0] + na, base[1] + nb, base[2] + nc
                d = _norm([fa * a[k] + fb * b[k] + fc * c[k] for k in range(3)])
                if d < best:
                    best = d
    return best


def _coords_equiv(cell, rows_a, rows_b, tol=CARRY_CELL_TOL_A):
    """두 원자 좌표 목록이 원소 차례 및 주기 최소 영상 거리 tol 안에서 동등한지 검사한다 (FR P1)."""
    if len(rows_a) != len(rows_b):
        return False
    for (ea, pa), (eb, pb) in zip(rows_a, rows_b):
        if ea != eb or _min_image_3d(cell, pa, pb) > tol:
            return False
    return True


def _validate_raw_step_io(in_txt, out_txt, expected_tag):
    """단계 원입력과 원출력의 신원(단일 실행 · 원자 수 · 고정 셀 · 초기 원자 좌표 · 표시 입력명)을 대조한다 (FR P1)."""
    exp_cell = _input_cell(in_txt)
    exp_rows = _input_rows(in_txt)
    hdr = _out_header(out_txt)
    if hdr["n_runs"] != 1:
        return False, f"출력에 'Program PWSCF' 가 {hdr['n_runs']} 번"
    if hdr["nat"] != len(exp_rows) or "CELL_PARAMETERS" in out_txt:
        return False, "출력 원자 수 불일치 또는 CELL_PARAMETERS 포함"
    if hdr["cell_A"] is None or max(abs(x - y) for u, v in zip(hdr["cell_A"], exp_cell) for x, y in zip(u, v)) > CARRY_CELL_TOL_A:
        return False, "출력 머리의 셀 ≠ 입력 CELL_PARAMETERS"
    init_s = hdr["init_sites"]
    if (hdr["n_init_tables"] != 1 or init_s is None or len(init_s) != len(exp_rows)
            or [e for e, _ in init_s] != [e for e, _ in exp_rows]
            or max(abs(a - b) for (_, p1), (_, p2) in zip(init_s, exp_rows) for a, b in zip(p1, p2)) > CARRY_CELL_TOL_A):
        return False, "출력 초기 원자 종/좌표(Cartesian axes)가 원 입력과 다르거나 누락·중복됐다"
    in_names = hdr["input_files"]
    exp_bn = f"{expected_tag}.in"
    if not (len(in_names) == 1 and in_names[0] in (exp_bn, f"./{exp_bn}")):
        return False, f"출력 표시 입력명 불일치/누락 ({in_names} ≠ {exp_bn})"
    return True, None


def verified_carry(out_txt, in_txt, final_only=False):
    """이완 출력 → 검증된 좌표 (verified-carry · θ 개정 1 B R1 · R4 · FR P1): Program PWSCF 하나 · 원자 수 · 원소 차례 · 셀 (출력 머리 alat × crystal axes ·
    CARRY_CELL_TOL_A · CELL_PARAMETERS 블록이 있으면 셀 고정이 아니다) · 단위 angstrom · 좌표 유한 · 블록이 끝까지 쓰였다.
    final_only=True 는 Begin..End final coordinates 전체 소비(빈 줄 뒤 여분 행 거부) 및 마지막 평가 SCF 구조와 일치/동등성도 검증한다.
    → (좌표 [(원소, [x, y, z])…] 또는 None (다 쓰인 블록이 없다 · final_only 가 아닐 때만), 기록). 어기면 ValueError."""
    els = [e for e, _ in _input_rows(in_txt)]
    cell = _input_cell(in_txt)
    h = _out_header(out_txt)
    if h["n_runs"] != 1:
        raise ValueError(f"출력에 'Program PWSCF' 가 {h['n_runs']} 번 — 이어 붙인 출력 (또는 머리 없음) · 넘기지 않는다")
    if h["nat"] != len(els):
        raise ValueError(f"출력 원자 수 {h['nat']} ≠ 입력 {len(els)}")
    if h["cell_A"] is None or max(abs(x - y) for u, v in zip(h["cell_A"], cell) for x, y in zip(u, v)) > CARRY_CELL_TOL_A:
        raise ValueError("출력 머리의 셀 (alat × crystal axes) ≠ 입력 CELL_PARAMETERS — 다른 셀의 출력이다")
    if "CELL_PARAMETERS" in out_txt:
        raise ValueError("출력에 CELL_PARAMETERS 블록 — 셀 고정 이완이 아니다 (넘기지 않는다)")
    blocks = _pos_blocks(out_txt)
    if final_only:
        b0, b1 = out_txt.find("Begin final coordinates"), out_txt.find("End final coordinates")
        if out_txt.count("Begin final coordinates") != 1 or out_txt.count("End final coordinates") != 1 or not 0 <= b0 < b1:
            raise ValueError("'Begin final coordinates … End final coordinates' 가 하나가 아니다 — 끝 구조 없음")
        cand = [b for b in blocks if b0 < b[3] < b1]
        if len(cand) != 1 or len(_POS_HDR_ANY.findall(out_txt[b0:b1])) != 1:
            raise ValueError(f"끝 좌표 구간의 ATOMIC_POSITIONS 블록 {len(cand)} 개")
        after_end = out_txt[b1 + len("End final coordinates"):]
        if (any(b[3] > b1 for b in blocks) or _POS_HDR_ANY.search(after_end)
                or any(_pos_line(ln) is not None for ln in after_end.splitlines())):
            raise ValueError("End final coordinates 뒤에 추가 ATOMIC_POSITIONS 또는 좌표 줄이 있다")
        fin_body = out_txt[b0 + len("Begin final coordinates"):b1]
        fin_lines = fin_body.split("\n")
        fin_hdr_i = [idx for idx, ln in enumerate(fin_lines) if re.fullmatch(r"\s*ATOMIC_POSITIONS\s*\(?\s*(\w+)\s*\)?\s*", ln)]
        if len(fin_hdr_i) != 1:
            raise ValueError(f"끝 좌표 구간의 ATOMIC_POSITIONS 블록 {len(fin_hdr_i)} 개")
        if any(ln.strip() for ln in fin_lines[:fin_hdr_i[0]]):
            raise ValueError("끝 좌표 구간(Begin..End) 머리 앞에 예상 밖의 줄이 있다")
        fin_rows_all, seen_blank_after = [], False
        for ln in fin_lines[fin_hdr_i[0] + 1:]:
            if not ln.strip():
                if fin_rows_all:
                    seen_blank_after = True
                continue
            if seen_blank_after:
                raise ValueError("끝 좌표 구간(Begin..End) 빈 줄 뒤에 여분의 행이 있다")
            pr_ln = _pos_line(ln)
            if pr_ln is None:
                raise ValueError(f"끝 좌표 구간(Begin..End) 안에 해석 불가한 행이 있다 ({ln.strip()[:60]})")
            fin_rows_all.append(pr_ln)
        pick, skipped = cand[0], 0
        if not pick[2] or len(pick[1]) != len(els) or len(fin_rows_all) != len(els):
            raise ValueError(f"끝 좌표 블록이 다 안 쓰였다 (원자 {len(fin_rows_all)} / {len(els)})")
    else:
        full = [k for k, b in enumerate(blocks) if b[2] and len(b[1]) == len(els)]
        if not full:
            if blocks or _has_later_ionic_trace(out_txt):
                raise ValueError(f"후기 이온 이동 흔적 또는 미완성 ATOMIC_POSITIONS 블록 ({len(blocks)} 개) 이 있으나 "
                                 "온전한 좌표 블록이 없다 — 첫 SCF 초기화로 대체하지 않고 보류")
            return None, {"carried_block": 0, "n_blocks": 0,
                          "note": "다 쓰인 ATOMIC_POSITIONS 블록이 없다 — 입력 좌표 그대로 (첫 SCF 에서 멈춘 이완)"}
        k = full[-1]
        pick, skipped = blocks[k], len(blocks) - 1 - k
    unit, rows = pick[0], pick[1]
    if unit != "angstrom":
        raise ValueError(f"좌표 단위 {unit} — angstrom 만 (입력과 같은 단위)")
    if [e for e, _ in rows] != els:
        raise ValueError("넘길 블록의 원소 차례 ≠ 입력")
    if final_only:
        pre_blocks = [b for b in blocks if b[3] < b0]
        if len(_POS_HDR_ANY.findall(out_txt[:b0])) != len(pre_blocks):
            raise ValueError("Begin final coordinates 이전의 ATOMIC_POSITIONS 블록을 모두 해석할 수 없다")
        pre_e = list(_E.finditer(out_txt[:b0]))
        if pre_blocks:
            last_eval = pre_blocks[-1]
            if not last_eval[2] or last_eval[0] != "angstrom" or len(last_eval[1]) != len(els) or [e for e, _ in last_eval[1]] != els:
                raise ValueError("마지막 평가 SCF 직전 ATOMIC_POSITIONS 블록이 불완전하거나 원소/단위가 불일치한다")
            if not pre_e or pre_e[-1].start() <= last_eval[3]:
                raise ValueError("마지막 ATOMIC_POSITIONS 블록 뒤에 평가된 SCF 총에너지가 없다")
            eval_rows = last_eval[1]
        else:
            if len(pre_e) > 1:
                raise ValueError("복수 SCF 이완 출력에 중간 ATOMIC_POSITIONS 블록이 없어 마지막 평가 구조를 대조할 수 없다")
            eval_rows = h["init_sites"] if (h["init_sites"] is not None and len(h["init_sites"]) == len(els)) else _input_rows(in_txt)
        if not _coords_equiv(cell, rows, eval_rows, CARRY_CELL_TOL_A):
            raise ValueError("끝 좌표(Begin final coordinates) 가 마지막 평가 SCF 구조와 일치/동등하지 않다")
    info = {"carried_block": (None if final_only else blocks.index(pick) + 1), "n_blocks": len(blocks), "skipped_incomplete_after": skipped,
            "source": "Begin final coordinates" if final_only else "마지막 다 쓰인 ATOMIC_POSITIONS",
            "checks": "Program PWSCF 하나 · 원자 수 · 원소 차례 · 셀 (출력 머리 · 2e-3 Å · CELL_PARAMETERS 없음) · 단위 angstrom · 좌표 유한 · 끝까지 쓰임 · 끝구간 전체 소비 및 마지막 평가 구조 동등성"}
    return rows, info


def _replace_positions(txt, rows):
    """입력 글의 ATOMIC_POSITIONS angstrom 본문을 rows 로 (write_input 과 같은 줄 꼴) — 원소 차례가 다르면 ValueError."""
    head, rest = txt.split("ATOMIC_POSITIONS angstrom\n")
    body, tail = rest.split("K_POINTS", 1)
    old = _input_rows(txt)
    if [e for e, _ in old] != [e for e, _ in rows]:
        raise ValueError("좌표를 바꿀 때 원소 차례가 다르다")
    return head + "ATOMIC_POSITIONS angstrom\n" + "".join(f"  {el}  {p[0]:.10f}  {p[1]:.10f}  {p[2]:.10f}\n" for el, p in rows) + "K_POINTS" + tail


def _set_line(txt, prefix, new):
    """prefix 로 시작하는 줄이 정확히 하나 — 그 줄을 new 로 (아니면 ValueError)."""
    L = txt.split("\n")
    idx = [i for i, ln in enumerate(L) if ln.startswith(prefix)]
    if len(idx) != 1:
        raise ValueError(f"'{prefix.strip()}' 줄이 {len(idx)} 개")
    L[idx[0]] = new
    return "\n".join(L)


def _retag(txt, tag):
    return _set_line(_set_line(txt, "    prefix      = ", f"    prefix      = '{tag}'"), "    outdir      = ", f"    outdir      = './tmp_{tag}'")


def _outside(txt, skip_prefixes=()):
    """좌표 본문을 빼고 skip_prefixes 로 시작하는 줄은 같은 자리에 표지(prefix)로 정규화한 줄 목록 (위치·순서 보존 대조용 · GG P1-2)."""
    head, rest = txt.split("ATOMIC_POSITIONS angstrom\n")
    tail = "K_POINTS" + rest.split("K_POINTS", 1)[1]
    sp = tuple(skip_prefixes)
    out = []
    for ln in (head + "ATOMIC_POSITIONS angstrom\n" + tail).split("\n"):
        hit = next((p for p in sp if ln.startswith(p)), None)
        out.append(hit if hit is not None else ln)
    return out


def _empty_out(out):
    if os.path.exists(out) and os.listdir(out):
        raise ValueError(f"{os.path.basename(os.path.normpath(out))}: 비어 있지 않은 폴더 — 새 폴더에만 쓴다 (덮지 않는다)")


def _sums(dirpath):
    """SHA256SUMS → {파일: sha256} (없으면 ValueError)."""
    p = os.path.join(dirpath, "SHA256SUMS")
    if not os.path.exists(p):
        raise ValueError(f"{os.path.basename(os.path.normpath(dirpath))}: SHA256SUMS 없음")
    out = {}
    for ln in open(p).read().strip().split("\n"):
        h, f = ln.split(None, 1)
        out[f.strip()] = h
    return out


def _write_sealed(out, texts, man, r0t, pseudo):
    """입력 · manifest · R0.txt · PSEUDO_SHA256 를 쓰고 SHA256SUMS 로 봉인 (입력 → manifest → R0.txt 차례)."""
    os.makedirs(out, exist_ok=True)
    sums = []
    for tag, txt in texts:
        open(os.path.join(out, tag + ".in"), "w").write(txt)
        sums.append(f"{sha256_text(txt)}  {tag}.in")
    mtxt = json.dumps(man, ensure_ascii=False, indent=1) + "\n"
    open(os.path.join(out, "manifest.json"), "w").write(mtxt)
    open(os.path.join(out, "R0.txt"), "w").write(r0t)
    sums += [f"{sha256_text(mtxt)}  manifest.json", f"{sha256_text(r0t)}  R0.txt"]
    open(os.path.join(out, "SHA256SUMS"), "w").write("\n".join(sums) + "\n")
    open(os.path.join(out, "PSEUDO_SHA256"), "w").write(pseudo)


def _pseudo_text():
    return "".join(f"{v}  {k}\n" for k, v in sorted(PSEUDO_SHA256.items()))


def prepare_relax(src, name, out, source_repo, boundary, ref_wad=None, reduce=None, control_ref=None, g2_borrow=None,
                  rigid_deltas=(), gb_type=None):
    """2 단계 이완 입력 (개정 3 · 개정 5) — [강체 점 scf (δ 8 · δ 10 · dipfield 없음) →] 입계 상태 relax (δ 0) → 열린 상태 relax (δ 10 · dipfield).
    실행기는 파일 이름 차례로 돈다 (강체 점이 이완보다 먼저). 확인을 못 넘으면 ValueError (파일 안 씀)."""
    if not source_repo or not boundary:
        raise ValueError("--source_repo · --boundary 를 적는다 (출처 · 입계 꼴을 이름으로 남긴다)")
    m, sites = load_structure(src)
    red = None
    if reduce:
        if reduce not in REDUCE_T:
            raise ValueError(f"--reduce {reduce} — {sorted(REDUCE_T)} 만")
        m, sites, red = reduce_by_translation(m, sites, REDUCE_T[reduce])
    area, c0, cart = geometry(m, sites)
    ps = ps_bonds_check(m, cart)
    k = kmesh(m, KXL_MAIN)
    zs = [p[2] for _, p in cart]
    dip_open = dip_region(zs, c0 + OPEN_DELTA_A)
    rd = sorted(float(d) for d in rigid_deltas)
    if len(set(rd)) != len(rd):
        raise ValueError(f"강체 점 δ {rd} 가 겹친다")
    if rd and (any(not 0.0 < d <= OPEN_DELTA_A for d in rd) or rd[-1] != OPEN_DELTA_A or len(rd) < 2):
        raise ValueError(f"강체 점 δ {rd} — 0 < δ ≤ {OPEN_DELTA_A:g} · δ {OPEN_DELTA_A:g} 와 그 아래 점을 같이 (개정 5 ②: "
                         "W^rigid = ΔE(10)/A · G2 = |ΔE(10) − ΔE(8)|/A · 둘 다 dipfield 없음)")
    states = [(f"{i:02d}_rigid_d{d:05.2f}".replace(".", "p"), "rigid", d, "scf", None) for i, d in enumerate(rd, start=1)]
    n0 = len(states)
    states += [(f"{n0 + 1:02d}_gb_relax", "gb", 0.0, "relax", None), (f"{n0 + 2:02d}_open_relax", "open", OPEN_DELTA_A, "relax", dip_open)]
    texts = {tag: write_relax_input(tag, m, cart, d, k, calc=calc, dip=dip) for tag, _, d, calc, dip in states}
    for tag, _, d, calc, dip in states:  # 끼운 줄을 빼면 1 단계 꼴 입력과 같다 (모든 상태 · 대조 기준이 없어도)
        if strip_to_rigid(texts[tag]) != strip_to_rigid(write_input(tag, m, cart, d, k)):
            raise ValueError(f"{tag}: 끼운 줄 밖에서 1 단계 꼴과 다르다")
    tg = {st: tag for tag, st, *_ in states if st != "rigid"}
    rig = {d: tag for tag, st, d, *_ in states if st == "rigid"}
    pairs, s1, ref_s1, ctl_dir = [], {}, None, None
    if control_ref:
        rman = json.load(open(os.path.join(control_ref, "manifest.json"), encoding="utf-8"))
        ctl_dir = _rel(control_ref, True)
        for tag, state, d, calc, dip in states:
            if state == "rigid":
                continue
            rp = [p for p in rman["points"] if p["kind"] == "main" and p["delta_A"] == d]
            if len(rp) != 1:
                raise ValueError(f"대조 기준에 δ {d} 주 점이 하나가 아니다")
            rin, rout = (os.path.join(control_ref, rp[0]["tag"] + x) for x in (".in", ".out"))
            if strip_to_rigid(open(rin).read()) != strip_to_rigid(texts[tag]):
                raise ValueError(f"대조 잡: {tag} 가 기준 {rp[0]['tag']}.in 과 (이완 · 쌍극자 · prefix · outdir 줄 밖에서) 다르다")
            s1[d] = {"ref_tag": rp[0]["tag"], "ref_in": _rel(rin, True), "ref_in_sha256": _sha_file(rin), "ref_out": _rel(rout, True),
                     "ref_out_sha256": _sha_file(rout)}
            pairs.append(dict({"tag": tag, "ref_kind": "stage1", "delta_A": d}, **s1[d], same_input_except=(
                "calculation · forc_conv_thr · etot_conv_thr · nstep · &IONS · prefix · outdir"
                + (" · tefield · dipfield · edir · eamp · emaxpos · eopreg" if dip else ""))))
        ref_s1 = rman.get("ref_wad_xie_J_m2")
    if OPEN_DELTA_A in rig:   # 개정 5 ⑨ — 111 · 110: 열린 이완 첫 SCF (dipfield) ↔ 같은 계의 δ 10 강체 (dipfield 없음)
        t10 = rig[OPEN_DELTA_A]
        if strip_to_rigid(texts[t10]) != strip_to_rigid(texts[tg["open"]]):
            raise ValueError(f"대조 잡: {tg['open']} 가 {t10} 과 (이완 · 쌍극자 · prefix · outdir 줄 밖에서) 다르다")
        pairs.append({"tag": tg["open"], "ref_kind": "state", "ref_tag": t10, "delta_A": OPEN_DELTA_A, "same_input_except":
                      "calculation · forc_conv_thr · etot_conv_thr · nstep · &IONS · prefix · outdir · tefield · dipfield · edir · eamp · emaxpos · eopreg"})
    control = ({"tol_meV_per_cell": RELAX_GATES["control_tol_meV"], "ref_dir": ctl_dir, "pairs": pairs,
                "rule": "개정 5 ⑨ — 총에너지끼리 (첫 SCF ↔ 기준) · |ΔE| ≤ 2 meV/셀 아니면 멈추고 설정 점검 · dipfield 보정 에너지는 R5 칸에 따로 "
                        "(빼지 않는다)"} if pairs else None)
    ref_note = None
    if ref_s1 is not None:
        if ref_wad is None or abs(ref_wad - ref_s1) > 0.005:
            raise ValueError(f"--ref_wad {ref_wad} 와 1 단계 manifest 의 Xie 값 {ref_s1} 이 반올림 차 (0.005) 밖 — 개정 5 ⑩ (카드 값을 주고 "
                             "1 단계 값은 원 소수로 기록)")
        ref_note = (f"개정 5 ⑩ — 카드 값 {ref_wad:g} J/m² 를 쓴다 (설정 점검 문턱 0.10 J/m² 에 소수 자리는 영향 없음) · 1 단계 manifest "
                    f"({ctl_dir}/manifest.json) 의 {ref_s1:g} 은 원 소수로 기록")
    if rd:
        g2 = {"source": "강체 점", "tags": [rig[d] for d in rd[-2:]], "deltas_A": rd[-2:], "dipfield": False,
              "rule": "|ΔE(10)/A − ΔE(8)/A| (둘 다 dipfield 없음 · 1 단계 G2 식 · 문턱 절대 0.005 · 상대 2 % |W^rigid|)"}
    elif g2_borrow:
        g2 = {"source": "1 단계 판독", "path": _rel(g2_borrow, True), "sha256": _sha_file(g2_borrow),
              "label": f"고원 = 1 단계 ({name} · 17 점 곡선) G2"}
    else:
        g2 = {"source": None, "note": "강체 점 없음 · 빌릴 1 단계 판독 없음 — 이 입계에서 G2 를 못 본다"}
    if OPEN_DELTA_A in rig:
        w_rigid = {"source": "강체 점", "delta10_tag": rig[OPEN_DELTA_A], "delta0_tag": tg["gb"], "dipfield": False,
                   "rule": "W^rigid = [E(δ 10 강체 · dipfield 없음) − E(입계 이완 첫 SCF)] / A (개정 5 ② · 1 단계와 같은 꼴)"}
    elif 0.0 in s1 and OPEN_DELTA_A in s1:
        w_rigid = {"source": "1 단계", "d10": s1[OPEN_DELTA_A], "d0": s1[0.0], "dipfield": False,
                   "rule": "W^rigid = [E(1 단계 δ 10) − E(1 단계 δ 0)] / A (1 단계 판독과 같은 두 출력 · dipfield 없음)"}
    else:
        w_rigid = {"source": None, "note": "δ 10 강체 점 · 1 단계 기준 없음 — W^rigid (R3 · G2) 를 못 낸다"}
    sym = None
    if red:   # 개정 5 ⑧ — 짝 평균 대칭을 건 셀: QE 가 찾아야 할 연산 수를 결과 전에 봉인 (r0-fill 이 탐침 SYM= 과 견준다)
        sym = {tag: qe_symmetry([list(m[0]), list(m[1]), [x * (c0 + d) / c0 for x in m[2]]], cart) for tag, _, d, *_ in states}
    order = [tag for tag, *_ in states]
    man = {"tool": "tools/wad/gb_rigid_separation.py", "mode": "relax", "card": "db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json",
           "card_key": RELAX_CARD_KEY, "theta_card": THETA_CARD, "decision": RELAX_DECISION,
           "amend_keys": {"card": [RELAX_CARD_KEY, AMEND5_KEY], "theta_card": [THETA_AMEND1_KEY]},
           "decisions": [RELAX_DECISION, AMEND5_DECISION, THETA_AMEND1_DECISION], "name": name,
           "source": os.path.basename(src), "source_path": _rel(src), "source_sha256": _sha_file(src), "source_repo": source_repo,
           "boundary": boundary, "gb_type": gb_type,
           "gb_type_check": "이 도구는 입계 꼴을 확인하지 않는다 — 받은 글을 옮겨 적는다 (점검 함수는 θ 도구 gb_csl_bicrystal.py 몫)",
           "nat": len(cart), "area_A2": round(area, 6), "c0_A": round(c0, 6),
           "composition": {el: sum(1 for e, _ in cart if e == el) for el in sorted({e for e, _ in cart})},
           "reduction": red, "ps4": ps,
           "open_interface": f"셀 경계 (z = 0 ≡ c) 입계 · 데카르트 좌표 그대로 · 열린 상태 c → c + {OPEN_DELTA_A:g} Å",
           "settings": dict(RELAX_SETTINGS), "gates": RELAX_GATES, "ref_wad_xie_J_m2": ref_wad}
    if ref_s1 is not None:
        man.update({"ref_wad_xie_stage1_J_m2": ref_s1, "ref_wad_note": ref_note})
    man.update({"k": k, "dipole_open": dip_open,
                "states": [dict({"tag": tag, "state": state, "delta_A": d, "calc": calc, "dipfield": bool(dip), "dipole": dip, "k": k, "run": "here"},
                                **({"qe_symmetry": sym[tag]} if sym else {})) for tag, state, d, calc, dip in states],
                "control": control, "g2": g2, "w_rigid": w_rigid,
                "symmetry_check": ({"rule": "개정 5 ⑧ — r0-fill 이 R0 탐침 SYM= 의 연산 수를 states[].qe_symmetry.n_ops 와 견준다 · 다르면 (짓기에 대칭이 "
                                            "있는데 QE 가 못 찾으면 포함) 채우지 않고 멈추고 묻는다",
                                    "intended": f"짝 평균으로 정확히 건 면내 반 이동 {red['translation_frac']} = 줄인 셀의 격자 벡터 v1 — QE 는 이것을 대칭 연산으로 "
                                                "세지 않는다 (격자 주기 · 이완이 깰 수 없다)",
                                    "expected": {t: sym[t]["expected_line"] for t in order}} if sym else None),
                "r0": {"file": "R0.txt", "limit_GB": RELAX_GATES["R0_mem_per_card_GB"], "rule": R0_RULE,
                       "fill": "gb_rigid_separation.py r0-fill — 탐침 끝 줄 · 탐침 .in sha256 = 이 폴더 · NGPU 같음 · 단계 다 · 문턱 같음 (· 대칭)"},
                "chain": (" → ".join(order) + " (파일 이름 차례 · run_gb_relax_ibb.sbatch) · 한 상태라도 R1 을 못 넘으면 멈춘다 · R4 stress SCF 는 입계 이완이 "
                          "끝난 뒤 새 폴더 (prepare --stress) — 개정 5 '잡_순서' 의 입계 이완 → stress SCF → 열린 이완은 실행기가 좌표를 못 이어 붙여 "
                          "이 차례 뒤 stress 폴더로 돈다"),
                "rerun": {"count": 0, "max": RELAX_GATES["R1_rerun_max"]},
                "input_contract": "load_structure 의 꼴 (relaxed_structures · lattice.matrix · sites[].species[0].element · abc)"})
    _empty_out(out)   # 개정 6 (B 결정 9) — 비어 있지 않은 폴더 (봉인 밖 옛 NN_*.in 포함) 거부
    _write_sealed(out, [(tag, texts[tag]) for tag in order], man, r0_lines(len(cart)), _pseudo_text())
    return man


def _state_files(dirpath, man):
    """tag → {in · out · run (here | carried) · in_sha256 · out_sha256} — 이 폴더에서 돈 상태는 dirpath · 옮겨 온 상태 (다시 돌리기 폴더) 는
    저장소 경로 (sha256 은 manifest 값 · 대조는 부르는 쪽)."""
    out = {}
    for s in man["states"]:
        if s.get("run", "here") == "here":
            out[s["tag"]] = {"in": os.path.join(dirpath, s["tag"] + ".in"), "out": os.path.join(dirpath, s["tag"] + ".out"), "run": "here"}
        else:
            c = s["carried"]
            out[s["tag"]] = {"in": os.path.join(_repo_root(), c["in"]), "out": os.path.join(_repo_root(), c["out"]), "run": "carried",
                             "in_sha256": c["in_sha256"], "out_sha256": c["out_sha256"]}
    return out


def _carried_ok(f):
    return all(os.path.exists(f[k]) and _sha_file(f[k]) == f[k + "_sha256"] for k in ("in", "out"))


def _stage2_ledger_path():
    """공용 장부 경로 = 저장소 뿌리 .gb_relax_ledger.json 하나 (공식 발급 · 기록). GB_RELAX_LEDGER (다른 경로) 는 시험 전용 스위치
    (GB_RELAX_LEDGER_TEST_ONLY=1) 가 같이 있을 때만 받고, 없으면 ValueError — 발급 · 기록 전에 멈춘다 (2026-12-17 리뷰 GM P2-g:
    부모 폴더 장부를 지우고 새 GB_RELAX_LEDGER 를 주면 공용 장부를 안 읽어 같은 부모에서 두 번째 다시 돌리기가 rc 0 으로 나왔다).
    ⛔ 못 하는 것: 두 장부 (부모 rerun_ledger.json · 공용 장부) 를 다 지우면 못 막는다 · 시험 스위치를 일부러 주는 사람은 못 막는다 (공식 블록은 안 준다)."""
    env_p = os.environ.get("GB_RELAX_LEDGER")
    if env_p:
        if os.environ.get(LEDGER_TEST_SWITCH) != "1":
            raise ValueError(f"GB_RELAX_LEDGER 가 있다 ({env_p}) — 공식 발급 · 기록은 공용 장부 (저장소 뿌리 {STAGE2_LEDGER_FILE}) 하나만 쓴다 "
                             f"(리뷰 GM P2-g · 다른 장부 경로는 시험 전용 {LEDGER_TEST_SWITCH}=1 과 같이만) — 발급 중단 (쓴 것 없음)")
        return env_p
    return os.path.join(_repo_root(), STAGE2_LEDGER_FILE)


def _no_dup_pairs(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError(f"JSON 중복 키: {k}")
        d[k] = v
    return d


def _check_pseudo_file(pp_path, exact_canonical=False):
    """PSEUDO_SHA256 존재 및 승인된 정본 PP 지문 일치 검증 (중복 · 누락 · 변조 · 추가 파일 차단)."""
    if not os.path.exists(pp_path):
        return False, "PSEUDO_SHA256 파일 없음"
    txt = open(pp_path, encoding="utf-8", errors="replace").read()
    if not txt.strip():
        return False, "PSEUDO_SHA256 파일이 비어 있다"
    if exact_canonical:
        if _sha_file(pp_path) != CANONICAL_PSEUDO_SHA256 or txt != _pseudo_text():
            return False, "PSEUDO_SHA256 이 승인된 정본 PP 지문과 바이트 불일치"
    seen = {}
    for raw in txt.splitlines():
        ln = raw.strip()
        if not ln or ln.startswith("#"):
            continue
        m = re.fullmatch(r"([0-9a-f]{64})  (\S+)", ln)
        if not m:
            return False, f"PSEUDO_SHA256 형식 오류 ({ln[:60]})"
        dig, fname = m.group(1), m.group(2)
        if fname in seen:
            return False, f"PSEUDO_SHA256 중복 항목 ({fname})"
        seen[fname] = dig
    if seen != PSEUDO_SHA256:
        return False, "PSEUDO_SHA256 내용이 승인된 정본 PP 지문과 다르다"
    return True, None


def _read_stage2_ledger():
    p = _stage2_ledger_path()
    if not os.path.exists(p):
        return {"reruns": {}, "stress": {}}
    try:
        with open(p, encoding="utf-8") as fh:
            d = json.loads(fh.read(), object_pairs_hook=_no_dup_pairs)
    except (OSError, ValueError) as e:
        raise ValueError(f"공용 재시도 장부 손상/읽기 실패 ({p}: {e}) — 빈 장부로 대체하지 않고 발급 중단") from e
    if (not isinstance(d, dict) or "reruns" not in d or "stress" not in d
            or not isinstance(d["reruns"], dict) or not isinstance(d["stress"], dict)):
        raise ValueError(f"공용 재시도 장부 형식 오류 ({p} — 필수 키 reruns · stress 누락 또는 비-객체) — 발급 중단")
    return d


def _write_stage2_ledger(data):
    p = _stage2_ledger_path()
    tmp = f"{p}.tmp.{os.getpid()}"
    try:
        os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
        os.replace(tmp, p)
    except OSError as e:
        if os.path.lexists(tmp):
            try:
                os.unlink(tmp)
            except OSError:
                pass
        raise ValueError(f"공용 재시도 장부 쓰기 실패 ({p}: {e}) — 발급 중단") from e


def _parent_fingerprint(dirpath):
    """부모 폴더 봉인 지문 (SHA256SUMS + manifest.json sha256) — 같은 부모를 다른 폴더로 복사해도 동일한 키를 낸다."""
    s_sha = _sha_file(os.path.join(dirpath, "SHA256SUMS"))
    m_sha = _sha_file(os.path.join(dirpath, "manifest.json"))
    return f"{s_sha}:{m_sha}", s_sha, m_sha


def _record_stress_failure(gb_out_sha, state_code, stress_dir, dm, ngpu=None):
    """실패한 stress SCF 이력 (oom · oom_n4 · non_oom) 을 공용 장부와 부모 폴더 장부에 기록한다 (P2-7)."""
    if not gb_out_sha:
        return
    shared = _read_stage2_ledger()
    prev = shared["stress"].get(gb_out_sha) or {}
    prio = {"oom": 1, "oom_retry_issued": 2, "oom_n4": 3, "non_oom": 3}
    if prio.get(prev.get("state"), 0) > prio.get(state_code, 0):
        return
    rec = {"state": state_code, "ngpu": ngpu, "stress_dir": _rel(stress_dir), "gb_out_sha256": gb_out_sha,
           "parent": (dm.get("source") or {}).get("dir")}
    shared["stress"][gb_out_sha] = rec
    _write_stage2_ledger(shared)
    pdir = (dm.get("source") or {}).get("dir")
    if pdir:
        ppath = os.path.join(_repo_root(), pdir)
        if os.path.isdir(ppath):
            try:
                tmp = os.path.join(ppath, f"stress_ledger.json.tmp.{os.getpid()}")
                with open(tmp, "w", encoding="utf-8") as fh:
                    fh.write(json.dumps(rec, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
                os.replace(tmp, os.path.join(ppath, "stress_ledger.json"))
            except OSError:
                pass


def _check_pseudo_local_dir(dirpath):
    """작업 폴더에 pseudo_local 이 남아 있으면 쓰기 금지 권한(POSIX) · 비심볼릭링크 · PSEUDO_SHA256 정본 일치 여부를 검증한다 (FU P1-2)."""
    pp_dir = os.path.join(dirpath, "pseudo_local")
    if not os.path.lexists(pp_dir):
        return True, None
    if os.path.islink(pp_dir) or not os.path.isdir(pp_dir):
        return False, "pseudo_local 이 일반 디렉터리가 아니다 (심볼릭링크/파일)"
    if os.name == "posix":
        try:
            if os.stat(pp_dir).st_mode & 0o222:
                return False, "pseudo_local 디렉터리에 쓰기 비트가 열려 있다"
        except OSError:
            return False, "pseudo_local 디렉터리 권한 조회 실패"
    pp_file = os.path.join(dirpath, "PSEUDO_SHA256")
    ok_pp, why_pp = _check_pseudo_file(pp_file)
    if not ok_pp:
        return False, f"pseudo_local 대조용 PSEUDO_SHA256 오류 ({why_pp})"
    try:
        lines = [ln.strip() for ln in open(pp_file, encoding="utf-8").read().splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    except (OSError, UnicodeDecodeError):
        return False, "PSEUDO_SHA256 읽기 실패"
    for ln in lines:
        m = re.fullmatch(r"([0-9a-f]{64})  ([^/\\\s]+)", ln)
        if not m:
            return False, f"PSEUDO_SHA256 줄 형식 오류 ({ln[:40]})"
        h, fname = m.group(1), m.group(2)
        pf = os.path.join(pp_dir, fname)
        if os.path.islink(pf) or not os.path.isfile(pf):
            return False, f"pseudo_local/{fname} 없음 또는 심볼릭링크"
        if os.name == "posix":
            try:
                if os.stat(pf).st_mode & 0o222:
                    return False, f"pseudo_local/{fname} 쓰기 비트가 열려 있다"
            except OSError:
                return False, f"pseudo_local/{fname} 권한 조회 실패"
        if _sha_file(pf) != h:
            return False, f"pseudo_local/{fname} sha256 불일치 (실행 중 PP 변조)"
    return True, None


def _parent_proof_call(fn, *args):
    """gb_relax_parent_proofs.<fn>(이 모듈, *args) — 구 러너 부모 · 가린 회수 길에서만 부른다 (그 파일이 있을 때) · 못 읽으면 (False, 까닭) (2026-12-15)."""
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    try:
        import gb_relax_parent_proofs as proofs
    except ImportError as e:
        return False, f"gb_relax_parent_proofs.py 를 못 읽는다 ({e})"
    return getattr(proofs, fn)(sys.modules[__name__], *args)


def _legacy_mode(d):
    """구 러너 회수 폴더 (402147 회수 블록 기록 또는 구 러너 부모 증명이 있다) — 옛 실행기는 .postcheck · .receipt 를 안 쓴다."""
    return os.path.lexists(os.path.join(d, LEGACY_COLLECT_FILE)) or os.path.lexists(os.path.join(d, LEGACY_PROOF_FILE))


def _redaction_ok(dirpath, rec, out_path, recorded):
    """<rec> 의 OUT_SHA256 ≠ 저장소 .out 일 때만 — (True, None) 가린 회수 증명이 받음 · (False, None) 증명 없음 (오늘과 같은 거부) · (False, 까닭) 증명이 거부."""
    if not os.path.lexists(os.path.join(dirpath, REDACTION_PROOF_FILE)):
        return False, None
    if os.path.dirname(os.path.realpath(out_path)) != os.path.realpath(dirpath):
        return False, "출력이 증명 폴더 밖"
    return _parent_proof_call("redaction_accepts", dirpath, rec, "OUT_SHA256", os.path.basename(out_path), recorded)


def _out_reasons(dirpath, rec, out_path, recorded):
    """영수증 OUT_SHA256 대조가 틀렸을 때의 까닭 — 가린 회수 증명이 받으면 [] · 증명이 없으면 오늘과 같은 ['OUT_SHA256불일치']."""
    ok_r, why_r = _redaction_ok(dirpath, rec, out_path, recorded)
    return [] if ok_r else ["OUT_SHA256불일치" + (f"(가린회수증명거부:{why_r})" if why_r else "")]


_PP_SRC_RE = re.compile(r"PseudoPot\.[ \t]*#[ \t]*\d+[ \t]+for[ \t]+(\S+)[ \t]+read from file:[ \t]*\r?\n[ \t]*(\S+)[ \t]*(?:\r?\n|$)")   # (원소, 경로)
_PP_HEAD_RE = re.compile(r"PseudoPot\.\s*#")                                       # PP 머리 (빈칸 너그럽게 · 위 블록으로 다 읽혀야 한다)
_NTYP_OUT_RE = re.compile(r"(?m)^[ \t]*number of atomic types[ \t]*=[ \t]*(\d+)[ \t]*\r?$")   # QE summary 의 원소 수
_NTYP_IN_RE = re.compile(r"(?im)^[^!\n]*?(?<![A-Za-z0-9_])ntyp[ \t]*=[ \t]*(\d+)")                # 입력 &SYSTEM 의 ntyp (주석 '!' 뒤는 안 본다)
_QE_SUMMARY_RE = re.compile(r"(?m)^[ \t]*(?:number of atomic types|number of electrons|number of Kohn-Sham states|kinetic-energy cutoff|"
                            r"charge density cutoff|Exchange-correlation)[ \t]*=")                 # QE summary.f90 머리 줄 (가짜 시험 출력에는 없다)


_SPECIES_LINE_RE = re.compile(r"[ \t]*([A-Za-z][A-Za-z0-9_]*)[ \t]+[0-9.eEdD+-]+[ \t]+(\S+)[ \t]*(?:!.*)?\r?")


def _input_species(txt):
    """입력 ATOMIC_SPECIES → {원소 이름: UPF 파일} (카드 줄 다음부터 꼴이 맞는 줄까지) · 카드가 정확히 하나가 아니거나 · 줄이 없거나 · 원소가 겹치면 None
    (2026-12-17 리뷰 GM P1-2 — 출력 PP 줄의 파일 이름을 원소마다 입력과 맞춘다 · gb_relax_parent_proofs.species_map 과 같은 꼴 · 원소 이름은 QE 라벨 (Li1 꼴) 까지)."""
    ls = txt.split("\n")
    idx = [i for i, x in enumerate(ls) if x.strip().upper() == "ATOMIC_SPECIES"]
    if len(idx) != 1:
        return None
    sp = {}
    for ln in ls[idx[0] + 1:]:
        m = _SPECIES_LINE_RE.fullmatch(ln)
        if not m:
            break
        if m.group(1) in sp:
            return None
        sp[m.group(1)] = m.group(2)
    return sp or None


def _pp_list_names(job_dir):
    """<잡 폴더>/PSEUDO_SHA256 의 파일 이름 집합 (주석 · 빈 줄 빼고 '<sha256>  <이름>' 꼴만) · 없거나 꼴이 깨졌으면 None (2026-12-17 리뷰 GM P1-2)."""
    try:
        txt = open(os.path.join(job_dir, "PSEUDO_SHA256"), encoding="utf-8").read()
    except (OSError, UnicodeDecodeError):
        return None
    names = set()
    for raw in txt.splitlines():
        ln = raw.strip()
        if not ln or ln.startswith("#"):
            continue
        m = re.fullmatch(r"[0-9a-f]{64}  ([^/\\\s]+)", ln)
        if not m:
            return None
        names.add(m.group(1))
    return names or None


def _pp_path_label(p, names):
    """PP 경로 하나 → None (절대 경로 또는 ~/… 의 …/<이 잡 폴더 이름>/pseudo_local/<파일>) 또는 거부 이름표 (2026-12-16 리뷰 GL R7)."""
    if not (p.startswith("/") or p.startswith("~/")):
        return "상대경로"
    parts = p.split("/")[1:]
    if any(x in ("", ".", "..") for x in parts):
        return "점·빈칸경로"
    if len(parts) < 2 or parts[-2] != "pseudo_local":
        return parts[-2] if len(parts) >= 2 else "?"
    if len(parts) < 3 or parts[-3] not in names:
        return "다른잡:" + (parts[-3] if len(parts) >= 3 else "?")
    return None


def _pp_source_reasons(out_path, job_dir, in_path=None):
    """영수증 · 사후 검사가 덮는 출력의 PP 줄 → 거부 까닭 목록 ([] = 받음) — 현행 실행기는 늘 <잡 폴더 실제 경로>/pseudo_local 로 돈다 (ESPRESSO_PSEUDO) ·
    옛 실행기 (~/work/pseudo) 출력에 손으로 만든 영수증 · 사후 검사를 막는다 (2026-12-15). 2026-12-16 리뷰 GL R7:
      · 'PseudoPot. #' 는 빈칸 너그럽게 읽는다 ('PseudoPot.  #' · 'PseudoPot.#') — 머리 수 ≠ 읽은 PP 블록 수면 거부 (한 줄 PP · 빈 줄 끼움 등)
      · QE 출력 (PP 머리나 summary 머리 줄 — 원소 수 · 전자 수 · KS 상태 수 · 컷오프 둘 · Exchange-correlation — 이 있다) 이면
        PP 블록 수 = 원소 수 (출력의 'number of atomic types' · 입력 ntyp · 값이 갈리면 거부 · 둘 다 없으면 PP 블록이 하나는 있어야) — PP 줄을 지운 출력 거부
      · 경로 = 절대 경로 또는 ~/… · '.' '..' 빈 칸 없음 · …/<이 잡 폴더 이름>/pseudo_local/<파일> 만 (이름 = job_dir 의 이름 또는 실제 경로 이름 ·
        회수본은 회수 블록이 ~/work/ibb_jobs/<이름>_<번호> 로 가린다) — 다른 잡의 pseudo_local · ~/work/pseudo_local · 상대 경로 거부
    2026-12-17 리뷰 GM P1-2: 파일 이름 = 그 단계 입력 (in_path) 의 ATOMIC_SPECIES 에서 그 원소의 UPF · 같은 원소 블록 둘 거부 ·
      PSEUDO_SHA256 (job_dir) 목록 안 — 가림은 파일 이름을 안 바꾸니 가린 회수본에서도 본다 (입력 · 목록을 못 읽으면 그것도 까닭).
    ⛔ 못 하는 것: PP 머리와 summary 머리 줄이 다 없는 출력 (가짜 시험 출력 · 잘린 출력 · 그 줄들까지 다 지운 출력) 은 가르지 못해 수를 안 본다 ·
      잡 폴더 이름만 보고 그 위 경로는 안 본다 (같은 이름의 다른 자리는 못 가른다 — 가린 회수본에서 원래 폴더가 그 잡의 pseudo_local 이었는지는
      회수 블록 v2 의 가리기 전 대조 (② ppid) 몫이다 · 이 함수는 가린 글만 본다) · 출력의 MD5 줄은 안 본다 · 서명이 아니다 (출력 · 영수증을 다 손으로 맞추면 못 막는다)."""
    try:
        txt = open(out_path, encoding="utf-8", errors="replace").read()
    except OSError:
        return []
    blocks = _PP_SRC_RE.findall(txt)   # [(원소, 경로)]
    paths = [p for _, p in blocks]
    n_head = len(_PP_HEAD_RE.findall(txt))
    why = []
    if n_head != len(paths):
        why.append(f"PP줄꼴깨짐(머리{n_head}·읽음{len(paths)})")
    if n_head or _QE_SUMMARY_RE.search(txt):
        want = {int(x) for x in _NTYP_OUT_RE.findall(txt)}
        if in_path is not None:
            try:
                want.update(int(x) for x in _NTYP_IN_RE.findall(open(in_path, encoding="utf-8", errors="replace").read()))
            except OSError:
                pass
        if len(want) > 1 or (want and len(paths) not in want) or not paths:
            why.append(f"PP줄수{len(paths)}≠원소수{'/'.join(str(x) for x in sorted(want)) or '?'}")
    names = {os.path.basename(os.path.normpath(os.path.abspath(job_dir))), os.path.basename(os.path.realpath(job_dir))}
    bad = sorted({lab for lab in (_pp_path_label(p, names) for p in paths) if lab is not None})
    if bad:
        why.append(f"PP출처≠pseudo_local({','.join(bad)})")
    if blocks:   # 2026-12-17 리뷰 GM P1-2 — 파일 이름 = 입력 원소별 UPF · PSEUDO_SHA256 목록 안
        sp = None
        if in_path is not None:
            try:
                sp = _input_species(open(in_path, encoding="utf-8", errors="replace").read())
            except OSError:
                sp = None
        if sp is None:
            why.append("PP원소대조불가(입력ATOMIC_SPECIES)")
        else:
            seen, odd = set(), set()
            for el, p in blocks:
                if el in seen or sp.get(el) != os.path.basename(p):
                    odd.add(el)
                seen.add(el)
            if odd:
                why.append(f"PP파일≠입력원소({','.join(sorted(odd))})")
        lst = _pp_list_names(job_dir)
        if lst is None:
            why.append("PP목록못읽음")
        elif any(os.path.basename(p) not in lst for p in paths):
            why.append("PP파일≠PSEUDO_SHA256")
    return why


def _runner_records(d):
    """폴더 맨 위의 실행기 기록 (.receipt · .postcheck · 링크 포함) 이름 목록 — 못 읽으면 ['?'] (있는 것으로 본다 · 손 증명 길을 열지 않는다 · 2026-12-17 리뷰 GM P2-e)."""
    try:
        return sorted(fn for fn in os.listdir(d) if fn.endswith((".receipt", ".postcheck")))
    except OSError:
        return ["?"]


def _legacy_parent_carried(ct, cdir, cin, cout, pp_sha, man, legacy_proof):
    """옮겨 온 상태의 부모가 구 러너 회수 폴더면 영수증 대신 구 러너 부모 증명 → (표지, bad 목록) · 아니면 None (오늘 길) —
    구 러너 회수 폴더가 아니면 None · 그 폴더의 영수증은 --legacy_proof 와 상관없이 거부 (2026-12-16 리뷰 GL R8 — 전 판은 --legacy_proof 를 주면 먼저 None) ·
    --legacy_proof (손 증명 · FO P0-2) 를 줬거나 증명 파일이 없으면 None (오늘과 같다).
    2026-12-17 리뷰 GM P2-e: 그 단계 영수증뿐 아니라 어느 단계든 .receipt · .postcheck 가 있으면 (402147 사본에 01_gb_relax.postcheck 를 더한 꼴) —
    --legacy_proof 를 줘도 손 증명 길 (None) 로 가기 전에 거부한다 (전 판은 자동 길만 막고 손 증명은 legacy_ok)."""
    if not _legacy_mode(cdir):
        return None
    # 그 단계 영수증 (GL R8) 검사는 아래 하나로 합쳤다 — 이 단계 · 다른 단계 · 사후 검사 다 같은 거부 (12-17 GM: 따로 두면 그 줄을 꺼도 아래가 잡아 변이가 초록)
    if _runner_records(cdir):   # 2026-12-17 리뷰 GM P2-e — 다른 단계의 영수증 · 사후 검사도
        return "legacy_hand_receipt", [f"carried:{ct}:구러너폴더영수증(손으로만든증명거부)"]
    if legacy_proof or not os.path.lexists(os.path.join(cdir, LEGACY_PROOF_FILE)):
        return None
    ok_c, why_c = _parent_proof_call("legacy_carried_step_ok", cdir, ct, cin, cout, pp_sha, man)
    return ("legacy_parent_proof", []) if ok_c else (f"legacy_parent_proof_failed({why_c})", [f"carried:{ct}:구러너부모증명실패"])


def _verify_step_postcheck(dirpath, tag, in_path, out_path, done_rc=None, expected_pp_sha=None):
    """실패 단계 사후 입력·PP 무결성 증명(<tag>.postcheck)과 잔존 pseudo_local 을 검증한다 (FU P1-2) ·
    2026-12-15: 구 러너 회수 폴더는 .postcheck 대신 구 러너 부모 증명 (legacy_parent_proof.json · 없으면 오늘과 같은 거부 · 그 폴더의 .postcheck 는 거부) ·
    OUT_SHA256 이 저장소 .out 과 다르면 가린 회수 증명 (redaction_proof.txt) 으로만 받는다 · PP 를 pseudo_local 밖에서 읽은 출력은 거부."""
    ok_pl, why_pl = _check_pseudo_local_dir(dirpath)
    if not ok_pl:
        return False, why_pl
    pc_path = os.path.join(dirpath, f"{tag}.postcheck")
    if not os.path.isfile(pc_path) or os.path.islink(pc_path):
        why0 = f"실패 단계 사후 입력/PP 검증 증명({tag}.postcheck) 없음"
        if not os.path.lexists(os.path.join(dirpath, LEGACY_PROOF_FILE)):
            return False, why0
        ok_l, why_l = _parent_proof_call("legacy_failed_step_ok", dirpath, tag, in_path, out_path, done_rc, expected_pp_sha)
        return (True, None) if ok_l else (False, f"{why0} · 구 러너 부모 증명 무효 ({why_l})")
    if _legacy_mode(dirpath):
        return False, f"구 러너 회수 폴더의 {tag}.postcheck — 옛 실행기는 사후 검사를 쓰지 않는다 (손으로 만든 증명 거부)"
    try:
        raw_lines = [ln.strip() for ln in open(pc_path, encoding="utf-8").read().splitlines() if ln.strip()]
    except (OSError, UnicodeDecodeError):
        return False, f"{tag}.postcheck 읽기 실패"
    req_keys = ("STEP", "RC", "POSTCHECK", "IN_SHA256", "PP_SHA256", "OUT_SHA256", "RUNTIME_SHA256")
    if len(raw_lines) != len(req_keys):
        return False, f"{tag}.postcheck 유효 줄 수 {len(raw_lines)} ≠ {len(req_keys)}"
    kv = {}
    for ln in raw_lines:
        if "=" not in ln:
            return False, f"{tag}.postcheck 형식 오류"
        k, v = ln.split("=", 1)
        if k in kv or not k:
            return False, f"{tag}.postcheck 중복/빈 키({k})"
        kv[k] = v
    if set(kv) != set(req_keys):
        return False, f"{tag}.postcheck 필수 키 누락/초과"
    if kv["STEP"] != tag:
        return False, f"{tag}.postcheck STEP 불일치({kv['STEP']})"
    if kv["POSTCHECK"] != "ok":
        return False, f"{tag}.postcheck POSTCHECK={kv['POSTCHECK']} ≠ ok"
    if not re.fullmatch(r"[1-9][0-9]*", kv["RC"]):
        return False, f"{tag}.postcheck RC 형식 오류({kv['RC']})"
    if done_rc is not None and int(kv["RC"]) != done_rc:
        return False, f"{tag}.postcheck RC={kv['RC']} ≠ done.txt RC={done_rc}"
    if not os.path.exists(in_path) or kv["IN_SHA256"] != _sha_file(in_path):
        return False, f"{tag}.postcheck IN_SHA256 불일치"
    if not os.path.exists(out_path) or kv["OUT_SHA256"] != _sha_file(out_path):
        ok_r, why_r = _redaction_ok(dirpath, f"{tag}.postcheck", out_path, kv["OUT_SHA256"])
        if not ok_r:
            return False, f"{tag}.postcheck OUT_SHA256 불일치" + (f" (가린 회수 증명 거부: {why_r})" if why_r else "")
    pp_path = os.path.join(dirpath, "PSEUDO_SHA256")
    ok_pp, why_pp = _check_pseudo_file(pp_path)
    if not ok_pp:
        return False, f"{tag}.postcheck 부모 PSEUDO_SHA256 오류({why_pp})"
    pp_sha = _sha_file(pp_path)
    if kv["PP_SHA256"] != pp_sha or (expected_pp_sha is not None and pp_sha != expected_pp_sha):
        return False, f"{tag}.postcheck PP_SHA256 불일치"
    if kv["RUNTIME_SHA256"] != RUNTIME_LIB_SHA256:
        return False, f"{tag}.postcheck RUNTIME_SHA256 불일치"
    why_ps = _pp_source_reasons(out_path, dirpath, in_path)
    if why_ps:
        head = "출력의 PP 를 pseudo_local 밖에서 읽었다" if all(w.startswith("PP출처") for w in why_ps) else "출력의 PP 줄이 이 잡 실행기 꼴이 아니다"
        return False, f"{tag}.postcheck — {head} (실행기 사후 검사가 아니다 · 손으로 만든 증명 거부) [{','.join(why_ps)}]"
    return True, None


def _load_finished(d):
    """끝난 잡 원자료 폴더 → (manifest · 저장소 상대 경로) — 저장소 안 · 이완 manifest · 봉인 맞음 · done.txt 있음 · 탐침 폴더 아님 (아니면 ValueError)."""
    rel = _rel(d, True)
    man = json.load(open(os.path.join(d, "manifest.json"), encoding="utf-8"))
    if man.get("mode") != "relax":
        raise ValueError(f"{rel}: 이완 폴더가 아니다 (prepare --relax · --rerun 이 만든 입력의 잡)")
    if os.path.exists(os.path.join(d, "r0_probe.txt")):
        raise ValueError(f"{rel}: R0 탐침 폴더 — 출력이 잘렸다 (본 런 폴더를 준다)")
    cs = _check_sums(d)
    if not cs["pass"]:
        raise ValueError(f"{rel}: 봉인 불일치 {cs.get('bad') or cs.get('note')} — 입력 · manifest · R0.txt 가 봉인과 다르다")
    tainted = sorted(fn for fn in (os.listdir(d) if os.path.isdir(d) else ()) if fn.endswith(".tainted"))
    if tainted:
        raise ValueError(f"{rel}: 오염 이력 표지 존재 ({', '.join(tainted)}) — 파생/재시도 발급 불가")
    ok_pl, why_pl = _check_pseudo_local_dir(d)
    if not ok_pl:
        raise ValueError(f"{rel}: pseudo_local 무결성/권한 위반 ({why_pl}) — 파생/재시도 발급 불가")
    done_p = os.path.join(d, "done.txt")
    if not os.path.exists(done_p):
        raise ValueError(f"{rel}: done.txt 없음 — 끝난 잡 폴더가 아니다")
    drc, why_d = _parse_done(open(done_p, encoding="utf-8", errors="replace").read())
    if drc is None:
        raise ValueError(f"{rel}: done.txt 형식 오류/충돌 ({why_d})")
    return man, rel


def prepare_rerun(finished, tag, out):
    """카드 R1 다시 돌리기 (θ 개정 1 B · 한 번만) — 끝난 잡 폴더 + 못 넘은 상태 → 새 봉인 폴더:
    그 상태 = <tag>_r1 (mixing_beta 0.1 · relax 는 마지막 다 쓰인 ATOMIC_POSITIONS 를 verified-carry 로 이어 붙임 · scf 는 좌표 그대로 처음부터 ·
    새 prefix · outdir = BFGS 이력 새로 · 나머지 줄 그대로) · 뒤 상태 = 입력 그대로 · 앞 상태 = 옮겨 옴 (저장소 경로 · sha256 · 판독이 대조).
    manifest rerun.count = 1 — 다시 돌리기 폴더를 다시 주면 거부 (두 번째)."""
    man, frel = _load_finished(finished)
    if (man.get("rerun") or {}).get("count", 0) >= RELAX_GATES["R1_rerun_max"]:
        raise ValueError("두 번째 다시 돌리기 — 카드 R1 (θ 개정 1 B): 한 번만 · 두 번째도 걸리면 그 입계 값 없음 (멈춘다)")
    ledger_path = os.path.join(finished, RERUN_LEDGER_FILE)
    if os.path.exists(ledger_path):
        raise ValueError("두 번째 다시 돌리기 — 이 부모 폴더에서 이미 다시 돌리기를 발급했다 "
                         f"({RERUN_LEDGER_FILE} · 카드 R1 사슬당 한 번만)")
    pfp, sums_sha, man_sha = _parent_fingerprint(finished)
    shared = _read_stage2_ledger()
    if pfp in shared["reruns"]:
        prev = shared["reruns"][pfp]
        raise ValueError("두 번째 다시 돌리기 — 동일 부모 봉인 지문에서 이미 다시 돌리기를 발급했다 "
                         f"({RERUN_LEDGER_FILE} / 공용 장부 · 이전 {prev.get('parent')} → {prev.get('out')})")
    order = [s["tag"] for s in man["states"]]
    if tag not in order:
        raise ValueError(f"--tag {tag} 가 manifest 상태 {order} 에 없다")
    i0 = order.index(tag)
    s0 = man["states"][i0]
    files = _state_files(finished, man)
    if files[tag]["run"] != "here":
        raise ValueError(f"{tag}: 옮겨 온 상태 — 그 상태가 돈 폴더에서 다시 돌린다")
    nat = man["nat"]
    for s in man["states"][:i0]:
        f = files[s["tag"]]
        if f["run"] == "carried" and not _carried_ok(f):
            raise ValueError(f"옮겨 온 상태 {s['tag']} 의 입력 · 출력 sha256 이 manifest 와 다르다")
        ok, why = r1_check(parse_relax_out(f["out"], nat, in_path=f["in"]), s["calc"])
        if not ok:
            raise ValueError(f"앞 상태 {s['tag']} 가 R1 을 못 넘었다 ({' · '.join(why)}) — 그 상태부터 다시 돌린다")
    r0_parent = _r0_state(finished, man)
    if r0_parent.get("pass") is not True:
        raise ValueError(f"{frel}: 부모 R0 메모리 게이트 미통과 ({r0_parent.get('note') or r0_parent.get('result')}) — 재시도 발급 거부")
    f0 = files[tag]
    r = parse_relax_out(f0["out"], nat, in_path=f0["in"])
    if r["status"] == "없음":
        raise ValueError(f"{tag}: 출력 없음 — 돌지 않은 상태 (실행기 이어 돌리기 · 다시 돌리기 아님)")
    ok, why = r1_check(r, s0["calc"])
    if ok:
        raise ValueError(f"{tag}: R1 을 넘었다 — 다시 돌릴 까닭이 없다")
    parent_drc, parent_dwhy = _parse_done(open(os.path.join(finished, "done.txt"), encoding="utf-8", errors="replace").read())
    if parent_drc is None or parent_drc == 0:
        raise ValueError(f"{tag}: 부모 done.txt RC={parent_drc} ({parent_dwhy or '성공 종료'}) — 실패 중단 부모가 아니다 (재시도 발급 거부)")
    ok_st_p, why_st_p = _verify_parent_stopped(
        os.path.join(finished, "STOPPED.txt"), None, finished, man, failed_tag=tag
    )
    if not ok_st_p:
        raise ValueError(f"{tag}: 부모 실패 중단 증명(STOPPED.txt/영수증 부재) 검증 실패 ({why_st_p}) — 재시도 발급 거부")
    in_txt, out_txt = open(f0["in"]).read(), open(f0["out"], errors="replace").read()
    ok_io, why_io = _validate_raw_step_io(in_txt, out_txt, tag)
    if not ok_io:
        raise ValueError(f"{tag}: 원 출력 신원/초기 좌표 검증 실패 ({why_io}) — 재시도 발급 거부")
    if s0["calc"] == "relax":
        if not r.get("scf_counter_seq_ok"):
            raise ValueError(f"{tag}: 실패 부모 SCF 주기 카운터 불연속/BFGS 요약 불일치/첫 주기 미식별 (cyc_nums={r.get('cyc_nums')}, bfgs={r.get('bfgs_scf_cycles')}, parsed={r.get('n_scf_cycles_parsed')}) — 승계 보류")
        if (r.get("bfgs_converged") or r.get("n_bfgs_summaries", 0) > 0) and not r.get("scf_cycles_ok"):
            raise ValueError(f"{tag}: 실패 부모 BFGS 요약 SCF 수({r.get('bfgs_scf_cycles')})와 파싱 SCF 주기({r.get('n_scf_cycles_parsed')}) 불일치 — 승계 보류")
        rows, info = verified_carry(out_txt, in_txt)
        if rows:
            ok_pc, why_pc = _verify_step_postcheck(finished, tag, f0["in"], f0["out"], done_rc=parent_drc)
            if not ok_pc:
                raise ValueError(f"{tag}: 실패 단계 사후 입력/PP 무결성 검증 미확보 ({why_pc}) — 실패 단계 좌표/첫 SCF 승계 보류")
            if not (r.get("first_scf_converged") and "E_first_Ry" in r and r.get("first_scf_force_ok")):
                raise ValueError(f"{tag}: 실패 부모 첫 SCF 기록 불완전/에너지·수렴·힘 손상 — 재시도 발급 거부")
    else:
        rows, info = None, {"carried_block": None, "note": "SCF 점 — 좌표 그대로 처음부터 (θ 개정 1 B R1)"}
    new_tag = f"{tag}_r1"
    txt = _retag(_set_line(_replace_positions(in_txt, rows) if rows else in_txt, "    mixing_beta  = ",
                           f"    mixing_beta  = {RELAX_GATES['R1_rerun_beta']:g}"), new_tag)
    skip = ("    prefix      = ", "    outdir      = ", "    mixing_beta  = ")
    if _outside(txt, skip) != _outside(in_txt, skip) or (not rows and _input_rows(txt) != _input_rows(in_txt)):
        raise ValueError("다시 돌리기 입력이 좌표 · mixing_beta · prefix · outdir 밖에서 원 입력과 다르다")
    nm = json.loads(json.dumps(man))
    remap = {tag: new_tag}
    for j, s in enumerate(nm["states"]):
        if j < i0 and s.get("run", "here") == "here":
            f = files[s["tag"]]
            s["run"] = "carried"
            s["carried"] = {"from": frel, "in": _rel(f["in"], True), "in_sha256": _sha_file(f["in"]), "out": _rel(f["out"], True),
                            "out_sha256": _sha_file(f["out"])}
        elif j == i0:
            s["tag"] = new_tag
            s["rerun_of"] = {"tag": tag, "from": frel, "in": _rel(f0["in"], True), "in_sha256": _sha_file(f0["in"]), "out": _rel(f0["out"], True),
                             "out_sha256": _sha_file(f0["out"]), "why": why, "carry": info, "mixing_beta": RELAX_GATES["R1_rerun_beta"]}
            if rows:   # 이어 붙인 이완의 첫 SCF 는 강체 끝점이 아니다 → 끝점 · G1 · 대조 잡 · 시작 기하는 원 출력 · 원 입력에서
                s["first_scf_from"] = {"tag": tag, "from": frel, "in": s["rerun_of"]["in"], "in_sha256": s["rerun_of"]["in_sha256"],
                                       "out": s["rerun_of"]["out"], "out_sha256": s["rerun_of"]["out_sha256"]}
                s["start_in"] = {"in": s["rerun_of"]["in"], "in_sha256": s["rerun_of"]["in_sha256"]}
                if s.get("qe_symmetry"):
                    s["qe_symmetry"] = qe_symmetry(_input_cell(txt), _input_rows(txt))
    for p in (nm.get("control") or {}).get("pairs", []):
        p["tag"] = remap.get(p["tag"], p["tag"])
        if p.get("ref_kind") == "state":
            p["ref_tag"] = remap.get(p["ref_tag"], p["ref_tag"])
    if (nm.get("g2") or {}).get("tags"):
        nm["g2"]["tags"] = [remap.get(t, t) for t in nm["g2"]["tags"]]
    wr = nm.get("w_rigid") or {}
    for key in ("delta10_tag", "delta0_tag"):
        if wr.get(key):
            wr[key] = remap.get(wr[key], wr[key])
    if nm.get("symmetry_check"):
        nm["symmetry_check"]["expected"] = {s["tag"]: s["qe_symmetry"]["expected_line"] for s in nm["states"]
                                            if s.get("run", "here") == "here" and s.get("qe_symmetry")}
    here = [s["tag"] for s in nm["states"] if s.get("run", "here") == "here"]
    nm["rerun"] = {"count": 1, "max": RELAX_GATES["R1_rerun_max"], "of": {"dir": frel, "manifest_sha256": _sha_file(os.path.join(finished, "manifest.json")),
                                                                       "tag": tag}, "new_tag": new_tag,
                   "rule": "θ 개정 1 B R1 — 한 번만 · 그 상태만 mixing_beta 0.1 (나머지 그대로) · relax = 마지막 다 쓰인 ATOMIC_POSITIONS (verified-carry) · "
                           "BFGS 이력 새로 (새 prefix · outdir) · SCF 점 = 처음부터 · 두 번째도 걸리면 그 입계 값 없음"}
    nm["settings"]["rerun"] = f"{new_tag}: mixing_beta {RELAX_GATES['R1_rerun_beta']:g} (다시 돌리기 · 나머지 줄 그대로)"
    nm["chain"] = (" → ".join(here) + f" (다시 돌리기 폴더 · 앞 상태 {order[:i0]} 는 {frel} 에서 옮겨 옴 · 판독이 sha256 대조) · " + nm.get("chain", ""))
    nm["r0"] = dict(nm.get("r0") or {}, provenance=R0_PARENT_MARK, parent=frel,
                    note="부모 폴더 R0.txt 복사 (parent_estimate — 직접 탐침 아님)")
    _empty_out(out)
    texts = []
    for t in here:
        texts.append((t, txt if t == new_tag else open(files[t]["in"]).read()))
    r0t = _parent_r0_text(open(os.path.join(finished, "R0.txt")).read(), "rerun", frel)
    pseudo = open(os.path.join(finished, "PSEUDO_SHA256")).read() if os.path.exists(os.path.join(finished, "PSEUDO_SHA256")) else _pseudo_text()
    ledger = {"count": 1, "max": RELAX_GATES["R1_rerun_max"], "parent": frel,
              "parent_manifest_sha256": nm["rerun"]["of"]["manifest_sha256"],
              "tag": tag, "new_tag": new_tag, "out": _rel(out),
              "rule": "θ 개정 1 B R1 — 부모 사슬당 다시 돌리기 1 회 원자적 예약"}
    try:
        fd = os.open(ledger_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    except FileExistsError:
        raise ValueError("두 번째 다시 돌리기 — 이 부모 폴더에서 이미 다시 돌리기를 발급했다 "
                         f"({RERUN_LEDGER_FILE} · 카드 R1 사슬당 한 번만)")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(ledger, ensure_ascii=False, indent=1) + "\n")
        shared = _read_stage2_ledger()
        shared["reruns"][pfp] = {"parent": frel, "sums_sha256": sums_sha, "manifest_sha256": man_sha,
                                 "tag": tag, "new_tag": new_tag, "out": _rel(out)}
        _write_stage2_ledger(shared)
        _write_sealed(out, texts, nm, r0t, pseudo)
    except Exception:
        if os.path.exists(ledger_path):
            os.unlink(ledger_path)
        raise
    return nm


def _scan_rerun_namelist(txt):
    """QE 입력 비좌표 줄을 namelist(&CONTROL · &ELECTRONS 등) 별로 추적하고 prefix/outdir/mixing_beta 를 제자리에서 정규화한다 (GG P1-2)."""
    if txt.count("ATOMIC_POSITIONS angstrom\n") != 1 or txt.count("K_POINTS") != 1:
        return None
    head, rest = txt.split("ATOMIC_POSITIONS angstrom\n", 1)
    tail = "K_POINTS" + rest.split("K_POINTS", 1)[1]
    noncoord = (head + "ATOMIC_POSITIONS angstrom\n" + tail).split("\n")
    cur_nl = None
    norm = []
    in_scope = {"prefix": [], "outdir": [], "mixing_beta": []}
    out_scope = []
    req_nl = {"prefix": "CONTROL", "outdir": "CONTROL", "mixing_beta": "ELECTRONS"}
    req_pfx = {"prefix": "    prefix      = ", "outdir": "    outdir      = ", "mixing_beta": "    mixing_beta  = "}
    for ln in noncoord:
        code = _strip_qe_comment(ln).strip()
        m_nl = re.match(r"^&([A-Za-z_][A-Za-z0-9_]*)\b", code) if code else None
        if m_nl:
            cur_nl = m_nl.group(1).upper()
            norm.append(ln)
            continue
        if code == "/" or (code and re.match(r"^/\s*$", code)) or (
            code and re.match(r"^(?:ATOMIC_SPECIES|ATOMIC_POSITIONS|CELL_PARAMETERS|K_POINTS|CONSTRAINTS|OCCUPATIONS|ATOMIC_FORCES)\b", code, re.I)
        ):
            cur_nl = None
            norm.append(ln)
            continue
        m_k = re.match(r"^(prefix|outdir|mixing_beta)\s*=", code, re.I) if code else None
        if m_k:
            k = m_k.group(1).lower()
            if cur_nl == req_nl[k] and ln.startswith(req_pfx[k]):
                in_scope[k].append(ln)
                norm.append(f"__RERUN_NORM_{k.upper()}__")
            else:
                out_scope.append((k, cur_nl, ln.strip()[:60]))
                norm.append(ln)
        else:
            norm.append(ln)
    return {"norm": norm, "in_scope": in_scope, "out_scope": out_scope}


def _check_rerun_child_input(child_in_txt, parent_in_txt, child_tag, rerun_of):
    """재시도 자식 입력의 선언된 재시도 설정(mixing_beta · prefix · outdir) namelist 소속·위치 및 비변경 영역 대조 (GA P2-2 · GD P1-3 · GG P1-2)."""
    c_scan = _scan_rerun_namelist(child_in_txt)
    p_scan = _scan_rerun_namelist(parent_in_txt)
    if c_scan is None or p_scan is None:
        return False, "재시도 자식/부모 입력 ATOMIC_POSITIONS/K_POINTS 구간 불일치"
    if c_scan["out_scope"] or p_scan["out_scope"]:
        bad_s = c_scan["out_scope"] or p_scan["out_scope"]
        return False, f"재시도 입력 설정이 허용 namelist(&CONTROL/&ELECTRONS) 밖에 위치함 ({bad_s[0][0]} in {bad_s[0][1]})"
    mb_lines = c_scan["in_scope"]["mixing_beta"]
    pref_lines = c_scan["in_scope"]["prefix"]
    outd_lines = c_scan["in_scope"]["outdir"]
    if len(mb_lines) != 1 or len(p_scan["in_scope"]["mixing_beta"]) != 1:
        return False, f"재시도 입력 &ELECTRONS 내 mixing_beta 줄 수 {len(mb_lines)} ≠ 1"
    if len(pref_lines) != 1 or len(p_scan["in_scope"]["prefix"]) != 1:
        return False, f"재시도 입력 &CONTROL 내 prefix 줄 수 {len(pref_lines)} ≠ 1"
    if len(outd_lines) != 1 or len(p_scan["in_scope"]["outdir"]) != 1:
        return False, f"재시도 입력 &CONTROL 내 outdir 줄 수 {len(outd_lines)} ≠ 1"
    if c_scan["norm"] != p_scan["norm"]:
        return False, "재시도 자식 입력이 제자리(같은 줄·namelist) 값 정규화 밖에서 부모 원 입력과 다르다"
    try:
        c_rows = _input_rows(child_in_txt)
        p_rows = _input_rows(parent_in_txt)
    except ValueError as e_ir:
        return False, f"재시도 자식 입력 좌표 줄 검증 실패 ({e_ir})"
    if [e for e, _ in c_rows] != [e for e, _ in p_rows]:
        return False, "재시도 자식 입력 원자 수 또는 원소 순서 ≠ 부모 원 입력"
    if not isinstance(rerun_of, dict):
        return False, "재시도 rerun_of 메타데이터 없음"
    mb_decl = rerun_of.get("mixing_beta")
    if isinstance(mb_decl, bool) or not isinstance(mb_decl, (int, float)) or not math.isfinite(float(mb_decl)):
        return False, f"재시도 rerun_of.mixing_beta 선언 누락/오류 ({mb_decl!r})"
    exp_beta = float(RELAX_GATES["R1_rerun_beta"])
    if abs(float(mb_decl) - exp_beta) > 1e-12:
        return False, f"재시도 rerun_of.mixing_beta={mb_decl} ≠ 카드 규정 {exp_beta:g}"
    m_mb = re.fullmatch(r"    mixing_beta  =\s*([+-]?\d+(?:\.\d+)?(?:[eEdD][+-]?\d+)?)\s*,?\s*(?:!.*)?", mb_lines[0], flags=re.I)
    if not m_mb:
        return False, f"재시도 자식 입력 mixing_beta 줄 허용 외 구문/추가 키 포함 ({mb_lines[0].strip()[:60]})"
    try:
        mb_in = float(m_mb.group(1).replace("d", "e").replace("D", "e"))
    except ValueError:
        return False, f"재시도 자식 입력 mixing_beta 파싱 실패 ({m_mb.group(1)})"
    if not math.isfinite(mb_in) or abs(mb_in - float(mb_decl)) > 1e-12:
        return False, f"재시도 자식 입력 mixing_beta={mb_in:g} ≠ 선언값 {float(mb_decl):g} (재봉인 설정 변조 차단)"
    m_pref = re.fullmatch(r"    prefix      =\s*'([^']*)'\s*,?\s*(?:!.*)?", pref_lines[0], flags=re.I)
    if not m_pref or m_pref.group(1) != child_tag:
        return False, f"재시도 자식 입력 prefix 줄 형식 오류/추가 키 포함 ({pref_lines[0].strip()[:60]})"
    m_outd = re.fullmatch(r"    outdir      =\s*'([^']*)'\s*,?\s*(?:!.*)?", outd_lines[0], flags=re.I)
    if not m_outd or m_outd.group(1) != f"./tmp_{child_tag}":
        return False, f"재시도 자식 입력 outdir 줄 형식 오류/추가 키 포함 ({outd_lines[0].strip()[:60]})"
    return True, None


def _gb_source(finished):
    """끝난 잡 폴더의 입계 이완 → (manifest · 상태 · 입력 글 · 끝 좌표 · 출처 기록) — R1 통과 · 끝 좌표 verified-carry (아니면 ValueError)."""
    man, frel = _load_finished(finished)
    files = _state_files(finished, man)
    s = [x for x in man["states"] if x["state"] == "gb"][0]
    f = files[s["tag"]]
    if f["run"] == "carried" and not _carried_ok(f):
        raise ValueError(f"옮겨 온 입계 이완 {s['tag']} 의 sha256 이 manifest 와 다르다")
    r = parse_relax_out(f["out"], man["nat"], in_path=f["in"])
    ok, why = r1_check(r, "relax")
    if not ok:
        raise ValueError(f"입계 이완 {s['tag']} 가 R1 을 못 넘었다 ({' · '.join(why)}) — 끝 구조가 없다")
    in_txt, out_txt = open(f["in"]).read(), open(f["out"], errors="replace").read()
    fs_gb = s.get("first_scf_from")
    if isinstance(fs_gb, dict) and f["run"] == "here":
        si_gb = s.get("start_in")
        p_in_rel = (si_gb.get("in") if isinstance(si_gb, dict) else None) or fs_gb.get("in")
        p_out_rel = fs_gb.get("out")
        if not isinstance(p_in_rel, str) or not isinstance(p_out_rel, str):
            raise ValueError(f"입계 이완 {s['tag']} 의 first_scf_from 부모 입출력 출처가 누락됐다")
        p_in_p = os.path.join(_repo_root(), p_in_rel)
        p_out_p = os.path.join(_repo_root(), p_out_rel)
        if not os.path.exists(p_in_p) or not os.path.exists(p_out_p):
            raise ValueError(f"입계 이완 {s['tag']} 의 first_scf_from 부모 입출력 파일이 없다")
        p_in_txt = open(p_in_p, encoding="utf-8").read()
        p_out_txt = open(p_out_p, encoding="utf-8", errors="replace").read()
        carry_gb, _ = verified_carry(p_out_txt, p_in_txt)
        if carry_gb is None:
            raise ValueError(f"입계 이완 {s['tag']} 의 부모 출력에 검증 가능한 승계 좌표가 없다")
        c_cell_gb = _input_cell(in_txt)
        p_cell_gb = _input_cell(p_in_txt)
        if max(abs(x - y) for u, v in zip(c_cell_gb, p_cell_gb) for x, y in zip(u, v)) > CARRY_CELL_TOL_A:
            raise ValueError(f"입계 이완 {s['tag']} 의 시작 셀이 부모 원 입력 셀과 다르다")
        if not _coords_equiv(c_cell_gb, _input_rows(in_txt), carry_gb, CARRY_CELL_TOL_A):
            raise ValueError(f"입계 이완 {s['tag']} 의 시작 좌표가 부모 verified_carry 승계 좌표와 다르다 (재봉인 변조 거부)")
        ok_rci_gb, why_rci_gb = _check_rerun_child_input(in_txt, p_in_txt, s["tag"], s.get("rerun_of"))
        if not ok_rci_gb:
            raise ValueError(f"입계 이완 {s['tag']} 재시도 입력 검증 실패: {why_rci_gb}")
    elif isinstance(s.get("rerun_of"), dict) and f["run"] == "here":
        ro_gb = s["rerun_of"]
        p_in_rel_gb = ro_gb.get("in")
        if not isinstance(p_in_rel_gb, str) or not os.path.exists(os.path.join(_repo_root(), p_in_rel_gb)):
            raise ValueError(f"입계 이완 {s['tag']} 의 rerun_of 부모 원 입력이 없다")
        p_in_txt_gb = open(os.path.join(_repo_root(), p_in_rel_gb), encoding="utf-8").read()
        ok_rci_gb, why_rci_gb = _check_rerun_child_input(in_txt, p_in_txt_gb, s["tag"], ro_gb)
        if not ok_rci_gb:
            raise ValueError(f"입계 이완 {s['tag']} 재시도 입력 검증 실패: {why_rci_gb}")
    rows, info = verified_carry(out_txt, in_txt, final_only=True)
    src = {"dir": frel, "manifest_sha256": _sha_file(os.path.join(finished, "manifest.json")), "gb_tag": s["tag"],
           "gb_in": _rel(f["in"], True), "gb_in_sha256": _sha_file(f["in"]), "gb_out": _rel(f["out"], True), "gb_out_sha256": _sha_file(f["out"]),
           "gb_E_final_Ry": r["E_last_Ry"], "carry": info}
    return man, s, in_txt, rows, src


def _derived_manifest(man, mode, src, states, extra):
    keep = ("name", "nat", "area_A2", "c0_A", "composition", "k", "source_path", "source_sha256", "boundary", "gb_type", "reduction")
    d = {"tool": "tools/wad/gb_rigid_separation.py", "mode": mode, "card": man.get("card"), "card_key": AMEND5_KEY, "theta_card": THETA_CARD,
         "theta_card_key": THETA_AMEND1_KEY, "decisions": [RELAX_DECISION, AMEND5_DECISION, THETA_AMEND1_DECISION]}
    d.update({k: man.get(k) for k in keep})
    d.update({"settings": dict(man.get("settings") or {}), "gates": man.get("gates"), "source": src, "states": states})
    d.update(extra)
    return d


def _make_stress_input(in_txt, rows, tag="01_stress_scf"):
    """부모 입계 이완 입력 + 검증 끝 구조 → stress SCF 입력 문자열 (prepare_stress · _read_stress 공유 · FR P1)."""
    txt = _replace_positions(in_txt, rows)
    txt = _set_line(txt, "    calculation = ", "    calculation = 'scf'")
    drop = {"    forc_conv_thr = 1.0d-3", "    etot_conv_thr = 1.0d-5", "&IONS", "    ion_dynamics = 'bfgs'"}
    L, out_l, skip_slash = txt.split("\n"), [], False
    for ln in L:
        if skip_slash:
            skip_slash = False
            if ln == "/":
                continue
        if ln in drop or ln.startswith("    nstep       = "):
            skip_slash = ln == "    ion_dynamics = 'bfgs'"
            continue
        out_l.append(ln)
        if ln == "    tprnfor     = .true.":
            out_l.append("    tstress     = .true.")
    txt = _retag("\n".join(out_l), tag)
    if (strip_to_rigid(txt) != strip_to_rigid(_replace_positions(in_txt, rows)) or "    tstress     = .true." not in txt
            or "&IONS" in txt or "dipfield" in txt or "    calculation = 'scf'" not in txt):
        raise ValueError("stress 입력이 입계 이완 입력과 (scf · tstress · 이완 줄 · 좌표 · prefix · outdir 밖에서) 다르다")
    return txt


def _make_cscan_input(in_txt, rows, f, tag):
    """부모 입계 이완 입력 + 검증 끝 구조 + c 배율 → c-scan 이완 입력 문자열 (prepare_cscan · _read_cscan 공유 · FR P1)."""
    cell = _input_cell(in_txt)
    if abs(cell[0][2]) > 1e-9 or abs(cell[1][2]) > 1e-9 or abs(cell[2][0]) > 1e-9 or abs(cell[2][1]) > 1e-9:
        raise ValueError("c ∥ z · a · b 면내 셀만 (z 로 균일하게 늘인다)")
    rows_f = [(e, [p[0], p[1], p[2] * f]) for e, p in rows]
    txt = _retag(_replace_positions(in_txt, rows_f), tag)
    Lc = txt.split("\n")
    ic = Lc.index("CELL_PARAMETERS angstrom") + 3
    Lc[ic] = "  " + "  ".join(f"{x:.10f}" for x in (cell[2][0], cell[2][1], cell[2][2] * f))
    txt = "\n".join(Lc)
    skip = ("    prefix      = ", "    outdir      = ")
    a0, a1 = _outside(in_txt, skip), _outside(txt, skip)
    if len(a0) != len(a1) or [x for x, y in zip(a0, a1) if x != y] != [in_txt.split("\n")[ic]]:
        raise ValueError("c 두 점 입력이 셀 c 줄 · 좌표 · prefix · outdir 밖에서 입계 이완 입력과 다르다")
    return txt


def prepare_stress(finished, out, after_oom=False):
    """R4 stress SCF (θ 개정 1 B · 개정 5) — 끝난 입계 이완의 끝 구조 (verified-carry) 에서 SCF 한 번 · tstress · 나머지 줄은 입계 이완 입력 그대로
    (calculation scf · 이완 줄 · &IONS 를 뺀다). R0.txt 는 부모 추정 (parent_estimate) 표시 · after_oom=True 이면 4장 직접 탐침 (r0-fill) 을 강제한다."""
    man, s, in_txt, rows, src = _gb_source(finished)
    gb_sha = src["gb_out_sha256"]
    shared = _read_stage2_ledger()
    s_rec = shared["stress"].get(gb_sha)
    if s_rec is None:
        local_sl = os.path.join(finished, "stress_ledger.json")
        if os.path.exists(local_sl):
            try:
                with open(local_sl, encoding="utf-8") as fh_sl:
                    cand = json.loads(fh_sl.read(), object_pairs_hook=_no_dup_pairs)
                if not isinstance(cand, dict):
                    raise ValueError("stress_ledger.json JSON 객체 아님")
                if cand.get("gb_out_sha256") == gb_sha:
                    s_rec = cand
            except (OSError, ValueError) as e:
                raise ValueError(f"부모 stress 장부 손상/읽기 실패 ({local_sl}: {e}) — 발급 중단") from e
    if s_rec:
        st_prev = s_rec.get("state")
        if st_prev == "non_oom":
            raise ValueError("이전 stress SCF 가 비-OOM (R1) 으로 실패했다 — 일반/소급 재발급 금지 · 보류하고 사용자에게 묻는다 "
                             f"(이전 stress: {s_rec.get('stress_dir')})")
        if st_prev == "oom_n4":
            raise ValueError(f"이전 stress SCF 가 N = {RELAX_GATES['R4_retry_ngpu']} 에서도 메모리로 죽었다(OOM) — "
                             f"재발급 금지 · 멈추고 묻는다 (이전 stress: {s_rec.get('stress_dir')})")
        if st_prev == "oom_retry_issued":
            raise ValueError(f"stress OOM 뒤 N = {RELAX_GATES['R4_retry_ngpu']} 재시도를 이미 1 회 발급했다 — 두 번째 재발급 금지 "
                             f"(이전 발급: {s_rec.get('retry_out')})")
        if st_prev == "oom" and not after_oom:
            raise ValueError(f"이전 stress SCF 가 메모리로 죽었다(OOM · {s_rec.get('stress_dir')}) — 일반 stress 재발급 금지 · "
                             f"--after_oom 으로 N = {RELAX_GATES['R4_retry_ngpu']} 장 직접 탐침 (r0-fill) 후 1 회만 허용")
    tag = "01_stress_scf"
    txt = _make_stress_input(in_txt, rows, tag)
    st = [{"tag": tag, "state": "stress", "delta_A": 0.0, "calc": "scf", "dipfield": False, "tstress": True, "run": "here"}]
    nm = _derived_manifest(man, "stress", src, st, {
        "r4": {"B_GPa": RELAX_GATES["R4_B_GPa"], "tol_J_m2": RELAX_GATES["R4_tol_J_m2"],
               "rule": "σ_zz² c / (2 B) ≤ 0.01 J/m² 면 그대로 · 넘으면 그 입계만 c × (1 ± 0.01) 두 점 (prepare --cscan · 2 차 맞춤) · "
                       "stress SCF 가 메모리로 죽으면 N = 4 로 한 번 (다시 내는 것은 사람이)"},
        "r0": {"file": "R0.txt", "provenance": R0_PARENT_MARK, "parent": src["dir"], "after_stress_oom": bool(after_oom),
               "require_direct_probe_ngpu": RELAX_GATES["R4_retry_ngpu"] if after_oom else None,
               "note": ("stress OOM 뒤 N = 4 직접 탐침 · 재봉인 (PROBE=1 NGPU=4 → r0-fill --ngpu 4) 필수 · 부모 R0 복사분은 parent_estimate"
                        if after_oom else
                        "부모 폴더 R0.txt 복사 (parent_estimate — 직접 탐침 아님 · stress OOM 뒤에는 N = 4 직접 탐침 후 재봉인 필수)")},
        "chain": f"{tag} 하나 (scf · tstress)"})
    nm["settings"]["stress"] = "SCF 한 번 · tstress · 입계 이완 끝 구조 (verified-carry) · 나머지 줄은 입계 이완 입력 그대로"
    _empty_out(out)
    pseudo = open(os.path.join(finished, "PSEUDO_SHA256")).read() if os.path.exists(os.path.join(finished, "PSEUDO_SHA256")) else _pseudo_text()
    clear_ngpu = (RELAX_GATES["R4_retry_ngpu"],) if after_oom else ()
    r0t = _parent_r0_text(open(os.path.join(finished, "R0.txt")).read(), "stress", src["dir"], clear_ngpu=clear_ngpu)
    if after_oom:
        rec = {"state": "oom_retry_issued", "retry_out": _rel(out), "parent": src["dir"], "gb_out_sha256": gb_sha}
        shared = _read_stage2_ledger()
        shared["stress"][gb_sha] = rec
        _write_stage2_ledger(shared)
    _write_sealed(out, [(tag, txt)], nm, r0t, pseudo)
    if after_oom:
        try:
            tmp = os.path.join(finished, f"stress_ledger.json.tmp.{os.getpid()}")
            with open(tmp, "w", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
            os.replace(tmp, os.path.join(finished, "stress_ledger.json"))
        except OSError:
            pass
    return nm


def prepare_cscan(finished, stress_dir, out):
    """R4 c 두 점 (θ 개정 1 B) — stress 판독이 보정 > 0.01 J/m² 일 때만: 입계 이완 끝 구조를 z 로 균일하게 늘이고 줄여 (분율 좌표 그대로 ·
    c × (1 ± 0.01)) 이온만 이완하는 입력 둘 · 나머지 줄은 입계 이완 입력 그대로."""
    man, s, in_txt, rows, src = _gb_source(finished)
    pp_main_p = os.path.join(finished, "PSEUDO_SHA256")
    st = _read_stress(stress_dir, src["gb_out_sha256"], man,
                      main_pp_sha=_sha_file(pp_main_p) if os.path.exists(pp_main_p) else None,
                      ref_gb=(_input_cell(in_txt), rows), gb_in_txt=in_txt)
    if st.get("state") != "표지":
        raise ValueError(f"R4 stress 판독 상태 '{st.get('state') or st.get('note')}' — c 두 점은 보정 > {RELAX_GATES['R4_tol_J_m2']:g} J/m² "
                         "(표지) 일 때만")
    cell = _input_cell(in_txt)
    if abs(cell[0][2]) > 1e-9 or abs(cell[1][2]) > 1e-9 or abs(cell[2][0]) > 1e-9 or abs(cell[2][1]) > 1e-9:
        raise ValueError("c ∥ z · a · b 면내 셀만 (z 로 균일하게 늘인다)")
    h = RELAX_GATES["R4_dc_frac"]
    texts, sts = [], []
    for i, f in enumerate((1.0 - h, 1.0 + h), start=1):
        tag = f"{i:02d}_cscan_c{f:.3f}".replace(".", "p")
        txt = _make_cscan_input(in_txt, rows, f, tag)
        cell_f = [list(cell[0]), list(cell[1]), [cell[2][0], cell[2][1], cell[2][2] * f]]
        vol_f = abs(_dot(cell_f[0], _cross(cell_f[1], cell_f[2])))
        texts.append((tag, txt))
        sts.append({"tag": tag, "state": "cscan", "delta_A": 0.0, "calc": "relax", "dipfield": False, "c_scale": f,
                    "c_A": round(cell[2][2] * f, 6), "volume_A3": round(vol_f, 6),
                    "cell_A": [[round(x, 10) for x in v] for v in cell_f], "in_sha256": sha256_text(txt), "run": "here"})
    sm = json.load(open(os.path.join(stress_dir, "manifest.json"), encoding="utf-8"))
    nm = _derived_manifest(man, "cscan", src, sts, {
        "stress": {"dir": _rel(stress_dir, True), "tag": sm["states"][0]["tag"],
                   "manifest_sha256": _sha_file(os.path.join(stress_dir, "manifest.json")),
                   "out_sha256": _sha_file(os.path.join(stress_dir, sm["states"][0]["tag"] + ".out")), "sigma_zz_GPa": st["sigma_zz_GPa"],
                   "correction_J_m2": st["correction_J_m2"]},
        "fit": "E(c) 2 차 (세 점: c × 0.99 · c (= 입계 이완 끝 에너지) · c × 1.01) 의 최저 → W = [E(열린 이완 끝) − E_min] / A · 보정 전 · 후",
        "r0": {"file": "R0.txt", "provenance": R0_PARENT_MARK, "parent": src["dir"],
               "note": "부모 폴더 R0.txt 복사 (parent_estimate — 직접 탐침 아님 · c ± 1 %)"},
        "chain": " → ".join(t for t, _ in texts)})
    nm["settings"]["cscan"] = "입계 이완 끝 구조를 z 로 균일하게 (분율 좌표 그대로) · c × (1 ± 0.01) · 이온만 이완 · 나머지 줄 그대로"
    _empty_out(out)
    pseudo = open(os.path.join(finished, "PSEUDO_SHA256")).read() if os.path.exists(os.path.join(finished, "PSEUDO_SHA256")) else _pseudo_text()
    r0t = _parent_r0_text(open(os.path.join(finished, "R0.txt")).read(), "cscan", src["dir"])
    _write_sealed(out, texts, nm, r0t, pseudo)
    return nm


# ── R0.txt 채우기 (R0 탐침 → 입력 폴더 · θ 개정 1 B · 개정 5 ⑧) ─────────────────────────────────────────
_KV = re.compile(r"(\w+)=(\S+)")
_IN_RE = re.compile(r"^[0-9][0-9]_.+\.in$")


def _parse_probe(text):
    """r0_probe.txt → (단계 [{STEP · NGPU · … · SYM}], 끝 줄 또는 None) — 단계 줄 중복 키 · 요약 줄(NGPU=) 2개 이상 · 위치 오류 · 알 수 없는 줄 거부 (FR P2)."""
    steps, lines = [], [ln for ln in text.split("\n") if ln.strip()]
    summaries = []
    for idx, ln in enumerate(lines):
        if ln.startswith("STEP="):
            head, sep, sym = ln.partition(" SYM=")
            if sep and " SYM=" in sym:
                raise ValueError(f"r0_probe.txt 단계 줄에 중복 SYM= 키가 있다 ({ln[:80]})")
            kv = {}
            for tok in head.split():
                mm = re.fullmatch(r"(\w+)=(\S+)", tok)
                if not mm:
                    raise ValueError(f"r0_probe.txt 단계 줄 토큰 형식 오류 ({tok!r})")
                k, v = mm.group(1), mm.group(2)
                if k in kv:
                    raise ValueError(f"r0_probe.txt 단계 줄에 중복 키 {k}= 가 있다 ({ln[:80]})")
                kv[k] = v
            kv["SYM"] = sym.strip() if sep else None
            steps.append(kv)
        elif ln.startswith("NGPU="):
            summaries.append((idx, ln))
        else:
            raise ValueError(f"r0_probe.txt 에 알 수 없는 줄이 있다 ({ln[:80]})")
    if len(summaries) > 1:
        raise ValueError(f"r0_probe.txt 에 요약 줄(NGPU=) 이 {len(summaries)} 개 — 정확히 1 개만 허용")
    if summaries:
        s_idx, s_ln = summaries[-1]
        if s_idx != len(lines) - 1:
            raise ValueError("r0_probe.txt 요약 줄(NGPU=) 이 마지막 줄이 아니다")
        final = s_ln if re.match(r"^NGPU=\d+ PER_CARD_GB=([0-9]+(\.[0-9]+)?|none) BASIS=\S", s_ln) else None
    else:
        final = None
    return steps, final


def _sym_count(s):
    """탐침 SYM= 칸 → QE 대칭 연산 수 ('No symmetry found' = 1 · 'N Sym. Ops. …' = N) · 못 읽으면 None."""
    if s is None:
        return None
    if s.strip() == "No symmetry found":
        return 1
    mm = re.match(r"^(\d+) Sym\. Ops\.", s.strip())
    return int(mm.group(1)) if mm else None


def r0_fill(probe_dir, in_dir, ngpu):
    """R0 탐침 잡 폴더 (SHA256SUMS = 입력 폴더 것 · r0_probe.txt) → 입력 폴더 R0.txt 의 'NGPU=<ngpu> …' 줄을 탐침 끝 줄로 바꾸고 SHA256SUMS 의
    R0.txt 줄을 다시 봉인한다. 거부 (ValueError · 아무것도 안 씀): 장 수 1–4 밖 · 입력 폴더 봉인 불일치 · 탐침 .in sha256 줄 ≠ 입력 폴더 ·
    탐침 폴더의 .in 이 그 봉인과 다름 · 끝 줄 없음 · NGPU 다름 (끝 줄 · 단계 줄 · --ngpu) · 단계 ≠ 봉인 입력 · 문턱 ≠ R0.txt ·
    짝 평균 대칭 폴더 (manifest symmetry_check) 에서 SYM 연산 수 ≠ 짓기 (QE 가 못 찾으면 포함 — 멈추고 묻는다) · R0.txt 에 그 장 수 줄이 하나가 아님."""
    if ngpu not in (1, 2, 3, 4):
        raise ValueError(f"--ngpu {ngpu} — 1–4 만 (한 노드 안)")
    cs = _check_sums(in_dir)
    if not cs["pass"]:
        raise ValueError(f"입력 폴더 봉인 불일치 {cs.get('bad') or cs.get('note')} — 채우지 않는다")
    s_in, s_pr = _sums(in_dir), _sums(probe_dir)
    ins_in = {f: h for f, h in s_in.items() if _IN_RE.match(f)}
    ins_pr = {f: h for f, h in s_pr.items() if _IN_RE.match(f)}
    if not ins_in or ins_in != ins_pr:
        diff = sorted(set(ins_in.items()) ^ set(ins_pr.items()))
        raise ValueError(f"탐침의 .in sha256 줄 ≠ 입력 폴더 ({[f for f, _ in diff][:4]}) — 다른 입력을 잰 탐침이다 · 채우지 않는다")
    bad = [f for f, h in ins_pr.items() if os.path.exists(os.path.join(probe_dir, f)) and _sha_file(os.path.join(probe_dir, f)) != h]
    if bad:
        raise ValueError(f"탐침 폴더의 입력 {bad} 이 그 봉인과 다르다 — 채우지 않는다")
    ptaints = sorted(fn for fn in (os.listdir(probe_dir) if os.path.isdir(probe_dir) else ()) if fn.endswith(".tainted"))
    if ptaints:
        raise ValueError(f"탐침 폴더에 오염 이력 표지 존재 ({', '.join(ptaints)}) — 채우지 않는다")
    ok_pl_p, why_pl_p = _check_pseudo_local_dir(probe_dir)
    if not ok_pl_p:
        raise ValueError(f"탐침 폴더 pseudo_local 무결성/권한 위반 ({why_pl_p}) — 채우지 않는다")
    if os.path.exists(os.path.join(probe_dir, "STOPPED.txt")):
        raise ValueError("탐침 폴더에 STOPPED.txt 존재 (비정상 중단) — 채우지 않는다")
    pdone_p = os.path.join(probe_dir, "done.txt")
    if os.path.exists(pdone_p):
        pdrc, pwhy_d = _parse_done(open(pdone_p, encoding="utf-8", errors="replace").read())
        if pdrc != 0:
            raise ValueError(f"탐침 폴더 비정상 종료 (done.txt RC={pdrc}{f' · {pwhy_d}' if pwhy_d else ''}) — 채우지 않는다")
    pp = os.path.join(probe_dir, "r0_probe.txt")
    if not os.path.exists(pp):
        raise ValueError("r0_probe.txt 없음 — R0 탐침 폴더가 아니다")
    pt = open(pp, encoding="utf-8", errors="replace").read()
    steps, final = _parse_probe(pt)
    if final is None:
        raise ValueError("r0_probe.txt 끝 줄 ('NGPU=<N> PER_CARD_GB=… BASIS=…') 이 없다 — 탐침이 끝까지 안 돌았다 · 채우지 않는다")
    fn = int(re.match(r"NGPU=(\d+)", final).group(1))
    if fn != ngpu:
        raise ValueError(f"탐침 끝 줄 NGPU={fn} ≠ --ngpu {ngpu}")
    badn = [s.get("STEP") for s in steps if s.get("NGPU") != str(ngpu)]
    if badn:
        raise ValueError(f"탐침 단계 {badn} 의 NGPU ≠ {ngpu}")
    names, want = sorted(s.get("STEP") or "" for s in steps), sorted(f[:-3] for f in ins_in)
    if names != want:
        raise ValueError(f"탐침 단계 {names} ≠ 봉인 입력 {want} — 단계가 빠졌거나 겹친다")
    r0p = os.path.join(in_dir, "R0.txt")
    r0t = open(r0p, encoding="utf-8").read()
    lim = re.search(r"^LIMIT_GB=([0-9]+(\.[0-9]+)?)$", r0t, re.M)
    if not lim:
        raise ValueError("R0.txt 에 LIMIT_GB 가 없다")
    try:
        badl = [s["STEP"] for s in steps if float(s.get("LIMIT_GB", "nan")) != float(lim.group(1))]
    except ValueError:
        badl = ["(못 읽음)"]
    if badl:
        raise ValueError(f"탐침 단계 {badl} 의 LIMIT_GB ≠ R0.txt {lim.group(1)} — 다른 문턱으로 잰 탐침")
    lim_f = float(lim.group(1))
    step_r0s, has_bad, has_over = [], False, False
    for s in steps:
        st_name = s["STEP"]
        res = s.get("RESULT")
        if res not in ("통과", "넘음", "멈춤", "못읽음"):
            raise ValueError(f"탐침 단계 {st_name} 의 RESULT={res!r} 를 못 읽는다 — 채우지 않는다")
        if res in ("멈춤", "못읽음"):
            has_bad = True
            continue
        if s.get("ERR"):
            raise ValueError(f"탐침 단계 {st_name} 에 ERR={s.get('ERR')} 인데 RESULT={res} — 기록 모순 · 채우지 않는다")
        if s.get("END") not in ("시간끝", "스스로끝"):
            raise ValueError(f"탐침 단계 {st_name} 의 END={s.get('END')} 인데 RESULT={res} — 기록 모순 · 채우지 않는다")
        if (not re.fullmatch(r"[0-9]+", str(s.get("ITER", "")))
                or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", str(s.get("SMI_MAX_MIB", "")))
                or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", str(s.get("EST_GB", "")))
                or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", str(s.get("R0_GB", "")))
                or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", str(s.get("LIMIT_GB", "")))):
            raise ValueError(f"탐침 단계 {st_name} 의 수치 형식 오류 (ITER · SMI_MAX_MIB · EST_GB · R0_GB · LIMIT_GB) — 채우지 않는다")
        try:
            it_v = int(s["ITER"])
            smi_v = float(s["SMI_MAX_MIB"])
            est_v = float(s["EST_GB"])
            r0_v = float(s["R0_GB"])
        except (KeyError, ValueError):
            raise ValueError(f"탐침 단계 {st_name} 의 수치 (ITER · SMI_MAX_MIB · EST_GB · R0_GB) 를 못 읽는다 — 채우지 않는다")
        if not (math.isfinite(smi_v) and math.isfinite(est_v) and math.isfinite(r0_v)):
            raise ValueError(f"탐침 단계 {st_name} 에 유한하지 않은 수치 — 채우지 않는다")
        if it_v < 1:
            raise ValueError(f"탐침 단계 {st_name} 의 SCF ITER={it_v} (< 1) — 진척 없는 탐침 · 채우지 않는다")
        if smi_v <= 0.0:
            raise ValueError(f"탐침 단계 {st_name} 의 SMI_MAX_MIB={smi_v} (≤ 0) — GPU 실측 표본 없음 · 채우지 않는다")
        if est_v <= 0.0 or r0_v <= 0.0:
            raise ValueError(f"탐침 단계 {st_name} 의 EST_GB/R0_GB ≤ 0 — 채우지 않는다")
        calc_r0 = max(est_v + 1.7, smi_v / 1024.0 + 1.1)
        if abs(r0_v - calc_r0) > 0.005001:
            raise ValueError(f"탐침 단계 {st_name} 의 R0_GB={r0_v:.2f} ≠ 계산값 {calc_r0:.2f} (max(E+1.7, 실측+1.1)) — 채우지 않는다")
        want_res = "통과" if r0_v <= lim_f + 1e-9 else "넘음"
        if res != want_res:
            raise ValueError(f"탐침 단계 {st_name} 의 RESULT={res} ≠ 문턱 판정 {want_res} (R0={r0_v:.2f} 대 {lim_f:g}) — 채우지 않는다")
        if res == "넘음":
            has_over = True
        step_r0s.append(r0_v)
    per_s = re.match(r"NGPU=\d+ PER_CARD_GB=(\S+)", final).group(1)
    if has_bad:
        if per_s != "none":
            raise ValueError(f"탐침에 못읽음/멈춤 단계가 있는데 끝 줄 PER_CARD_GB={per_s} (none 이어야) — 채우지 않는다")
    else:
        if per_s == "none":
            raise ValueError("모든 탐침 단계가 수치인데 끝 줄이 PER_CARD_GB=none — 단계 기록과 끝 줄 불일치 · 채우지 않는다")
        per_v = float(per_s)
        exp_max = max(step_r0s)
        if abs(per_v - exp_max) > 0.005001:
            raise ValueError(f"탐침 끝 줄 PER_CARD_GB={per_v:.2f} ≠ 단계 최댓값 {exp_max:.2f} — 채우지 않는다")
        if has_over and (per_v <= lim_f + 1e-9 or "다 통과" in final):
            raise ValueError(f"탐침에 RESULT=넘음 단계가 있는데 끝 줄이 통과 ({final}) — 채우지 않는다")
    man = json.load(open(os.path.join(in_dir, "manifest.json"), encoding="utf-8"))
    symrep = None
    if man.get("symmetry_check"):   # 개정 5 ⑧ — 짝 평균 대칭을 건 폴더 (111)
        by = {s["tag"]: s for s in man["states"]}
        symrep = []
        for s in sorted(steps, key=lambda x: x["STEP"]):
            exp = (by.get(s["STEP"], {}).get("qe_symmetry") or {}).get("n_ops")
            got = _sym_count(s.get("SYM"))
            symrep.append({"step": s["STEP"], "expected": exp, "found": got, "sym_line": s.get("SYM")})
            if exp is None:
                raise ValueError(f"{s['STEP']}: manifest 에 대칭 기대값 (qe_symmetry) 이 없다 — 멈추고 묻는다")
            if got is None:
                raise ValueError(f"{s['STEP']}: 탐침 SYM= '{s.get('SYM')}' 에서 대칭 연산 수를 못 읽는다 — 멈추고 묻는다")
            if exp >= 2 and got < 2:
                raise ValueError(f"{s['STEP']}: QE 가 대칭을 못 찾았다 ({s.get('SYM')} · 짓기 {exp} 개) — 멈추고 묻는다")
            if got != exp:
                raise ValueError(f"{s['STEP']}: QE 대칭 연산 {got} 개 ≠ 짓기 {exp} 개 ({s.get('SYM')}) — 멈추고 묻는다")
    lines = r0t.split("\n")
    idx = [i for i, ln in enumerate(lines) if ln.startswith(f"NGPU={ngpu} PER_CARD_GB=")]
    if len(idx) != 1:
        raise ValueError(f"R0.txt 에 'NGPU={ngpu} PER_CARD_GB=' 줄이 {len(idx)} 개")
    old, new = lines[idx[0]], f"{final} · {R0_FILL_MARK} r0_probe.txt sha256 {sha256_text(pt)[:12]}"
    lines[idx[0]] = new
    r0n = "\n".join(lines)
    sp = os.path.join(in_dir, "SHA256SUMS")
    sl = open(sp).read().split("\n")
    ir = [i for i, ln in enumerate(sl) if ln.split(None, 1)[1:] == ["R0.txt"]]
    if len(ir) != 1:
        raise ValueError("SHA256SUMS 에 R0.txt 줄이 하나가 아니다")
    sl[ir[0]] = f"{sha256_text(r0n)}  R0.txt"
    for path, txt in ((r0p, r0n), (sp, "\n".join(sl))):   # 검사 뒤 쓰기 · 파일마다 배타 임시파일로 바꿔 넣기
        _atomic_write_text(path, txt, encoding="utf-8")
    return {"ngpu": ngpu, "old": old, "new": new, "per_card_GB": re.match(r"NGPU=\d+ PER_CARD_GB=(\S+)", final).group(1),
            "limit_GB": float(lim.group(1)), "steps": len(steps), "symmetry": symrep, "probe_sha256": sha256_text(pt)}


# ── 이완 출력 판독 ──────────────────────────────────────────────────────────────
_FINAL_E = re.compile(r"^\s+Final energy\s+=\s+(-?\d+\.\d+)\s+Ry", re.M)
_BFGS_CONV_ANY = re.compile(r"\bbfgs\s+converged\b", re.I)
_BFGS_FAIL_ANY = re.compile(r"\bbfgs\s+failed\b", re.I)
_BFGS_DONE = re.compile(r"bfgs converged in\s+(\d+)\s+scf cycles and\s+(\d+)\s+bfgs steps")
_BFGS_FAIL = re.compile(r"bfgs failed after\s+(\d+)\s+scf cycles and\s+(\d+)\s+bfgs steps")
_CONV = re.compile(r"convergence (has been achieved|NOT achieved)")
_EFIELD = re.compile(r"^\s+electric field correction\s+=\s+(-?\d+\.\d+)\s+Ry", re.M)
_DIPOLE = re.compile(r"^\s+Dipole\s+(-?\d+\.\d+)\s+Ry au,\s+(-?\d+\.\d+)\s+Debye", re.M)
_STRESS = re.compile(r"total\s+stress\s+\(Ry/bohr\*\*3\)\s+\(kbar\)\s+P=\s*(\S+)")
_POS = re.compile(r"^\s*([A-Z][a-z]?)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)")


_F_ATOM_HDR = re.compile(r"^\s*atom\s+(\d+)\s+type\s+\d+\s+force\s*=\s*(.*)$")
_F_3VALS = re.compile(r"^\s*(-?\d+\.\d+)\s*(-?\d+\.\d+)\s*(-?\d+\.\d+)\s*$")
_F_CONTRIB_HDR = re.compile(r"^\s*The\s+\S.*\s+to\s+forces\s*$")
_F_TOTAL_VAL = re.compile(r"^\s*Total force\s*=\s*([+-]?\d+(?:\.\d+)?(?:[eEdD][+-]?\d+)?)(?:\s|$)")
_F_BLOCK_END = re.compile(
    r"^\s*(?:Self-consistent Calculation\b|!\s+total energy\b|Final energy\s*=|"
    r"End of BFGS Geometry Optimization\b|bfgs (?:converged|failed)\b|"
    r"The maximum number of steps has been reached|number of scf cycles\s*=|"
    r"number of bfgs steps\s*=|ATOMIC_POSITIONS\b|Begin final coordinates\b|"
    r"End final coordinates\b|JOB DONE|"
    r"Adding external electric field\b|Computed dipole\b|electric field correction\s*=)"
)


def _inspect_force_blocks(t, nat=None):
    """'Forces acting on atoms' 부터 다음 SCF/이온 경계까지 전수 검사 (GA P0-1 · GD P0-1/P1-1):
    총힘 원자번호 1..nat 정확히 1회 · 명명된 성분별 기여(The ... to forces)는 총힘 완료 뒤 별도 허용 ·
    Total force 유한값 및 1차 힘 벡터 유클리드 노름 일치 · Writing/BFGS 등 주기 내부 줄 뒤 여분 행·복수 합계 거부."""
    out = []
    any_anomalous = False
    parts = t.split("Forces acting on atoms")
    for ln in parts[0].split("\n"):
        if _F_ATOM_HDR.match(ln) or _CYC_TOTAL_FORCE.match(ln) or _F_CONTRIB_HDR.match(ln):
            any_anomalous = True
            break
    for chunk in parts[1:]:
        lines = chunk.split("\n")[1:]
        primary_rows = []
        primary_seen_blank = False
        in_contrib = False
        contrib_rows = []
        contrib_seen_blank = False
        seen_total = 0
        total_val = None
        closed = False
        corrupt = False
        anomalous = False
        for ln in lines:
            if closed:
                if _F_ATOM_HDR.match(ln) or _CYC_TOTAL_FORCE.match(ln) or _F_CONTRIB_HDR.match(ln):
                    anomalous = True
                    corrupt = True
                continue
            if _F_BLOCK_END.match(ln):
                if in_contrib and seen_total == 0:
                    c_ok = bool(contrib_rows) and len(contrib_rows) == len(primary_rows) and (nat is None or len(contrib_rows) == nat)
                    if not c_ok:
                        anomalous = True
                        corrupt = True
                closed = True
                continue
            if _CYC_TOTAL_FORCE.match(ln):
                if in_contrib:
                    c_ok = bool(contrib_rows) and len(contrib_rows) == len(primary_rows) and (nat is None or len(contrib_rows) == nat)
                    if not c_ok:
                        anomalous = True
                        corrupt = True
                seen_total += 1
                if seen_total > 1:
                    anomalous = True
                    corrupt = True
                else:
                    mt = _F_TOTAL_VAL.match(ln)
                    if not mt:
                        anomalous = True
                        corrupt = True
                    else:
                        try:
                            tv = float(mt.group(1).replace("d", "e").replace("D", "e"))
                        except ValueError:
                            tv = float("nan")
                        if not math.isfinite(tv) or tv < 0.0:
                            anomalous = True
                            corrupt = True
                        else:
                            total_val = tv
                    prim_done_ok = (
                        bool(primary_rows)
                        and [idx for idx, _ in primary_rows] == list(range(1, len(primary_rows) + 1))
                        and (nat is None or len(primary_rows) == nat)
                    )
                    if not prim_done_ok:
                        anomalous = True
                        corrupt = True
                    elif total_val is not None and not corrupt:
                        vecs = [c for _, v in primary_rows for c in v]
                        tol = 5e-7 + 5e-9 * math.sqrt(len(vecs)) + 1e-12
                        if abs(math.hypot(*vecs) - total_val) > tol:
                            anomalous = True
                            corrupt = True
                continue
            if _F_CONTRIB_HDR.match(ln):
                if in_contrib:
                    c_ok = bool(contrib_rows) and len(contrib_rows) == len(primary_rows) and (nat is None or len(contrib_rows) == nat)
                    if not c_ok:
                        anomalous = True
                        corrupt = True
                prim_ok = (
                    seen_total == 0
                    and bool(primary_rows)
                    and [idx for idx, _ in primary_rows] == list(range(1, len(primary_rows) + 1))
                    and (nat is None or len(primary_rows) == nat)
                )
                if not prim_ok:
                    anomalous = True
                    corrupt = True
                in_contrib = True
                contrib_rows = []
                contrib_seen_blank = False
                continue
            mh = _F_ATOM_HDR.match(ln)
            if mh:
                if seen_total > 0:
                    anomalous = True
                    corrupt = True
                    continue
                mv = _F_3VALS.match(mh.group(2))
                if not mv:
                    anomalous = True
                    corrupt = True
                    continue
                vals = tuple(float(x) for x in mv.groups())
                if not all(math.isfinite(x) for x in vals):
                    anomalous = True
                    corrupt = True
                    continue
                aidx = int(mh.group(1))
                if in_contrib:
                    if contrib_seen_blank:
                        anomalous = True
                        corrupt = True
                    contrib_rows.append(aidx)
                    if aidx != len(contrib_rows) or aidx > len(primary_rows) or (nat is not None and len(contrib_rows) > nat):
                        anomalous = True
                        corrupt = True
                else:
                    if primary_seen_blank:
                        anomalous = True
                        corrupt = True
                    primary_rows.append((aidx, vals))
                    if aidx != len(primary_rows) or (nat is not None and len(primary_rows) > nat):
                        anomalous = True
                        corrupt = True
                continue
            if seen_total == 0:
                if not ln.strip():
                    if in_contrib:
                        if contrib_rows:
                            contrib_seen_blank = True
                    else:
                        if primary_rows:
                            primary_seen_blank = True
                else:
                    if in_contrib and contrib_rows:
                        contrib_seen_blank = True
                    elif not in_contrib and primary_rows:
                        primary_seen_blank = True
        if anomalous:
            any_anomalous = True
        if corrupt or anomalous or not primary_rows or seen_total != 1:
            continue
        if nat is not None and len(primary_rows) != nat:
            continue
        if [idx for idx, _ in primary_rows] != list(range(1, len(primary_rows) + 1)):
            continue
        out.append([vals for _, vals in primary_rows])
    if nat is None and len(out) >= 2 and len({len(b) for b in out}) != 1:
        any_anomalous = True
    return out, any_anomalous


def _force_blocks(t, nat=None):
    """'Forces acting on atoms' 뒤 이어지는 원자 줄만 (성분 기여 줄 · 덜 쓴 블록 · 번호 어긋남 · 비유한 값은 뺀다) — [[(fx, fy, fz), …], …] (Ry/au)."""
    return _inspect_force_blocks(t, nat)[0]


def _positions_after(text, header="ATOMIC_POSITIONS (angstrom)"):
    if header not in text:
        return None
    rows = []
    for ln in text.split(header, 1)[1].split("\n")[1:]:
        mm = _POS.match(ln)
        if not mm:
            if not rows and not ln.strip():
                continue
            break
        rows.append((mm.group(1), [float(x) for x in mm.groups()[1:]]))
    return rows


_CYC_SCF_HDR = re.compile(r"^\s*Self-consistent Calculation\b")
_CYC_EFIELD_HDR = re.compile(r"^\s*(?:Adding external electric field\b|Computed dipole\b|Dipole\s+-?\d)")
_CYC_FORCE_HDR = re.compile(r"^\s*Forces acting on atoms\b", re.M)
_POST_FIN_FORCE_ROW = re.compile(r"^\s*(?:atom\s+\d+\s+type\s+\d+\s+force\s*=|Total force\s*=)", re.M)
_POST_FIN_SCF_HDR = re.compile(r"^\s*Self-consistent Calculation\b", re.M)
_CYC_TOTAL_FORCE = re.compile(r"^\s*Total force\s*=")
_CYC_STRESS_HDR = re.compile(r"^\s*Computing stress\b")
_CYC_BFGS_HDR = re.compile(r"^\s*BFGS Geometry Optimization\b")
_CYC_BFGS_END = re.compile(r"^\s*End of BFGS Geometry Optimization\b")
_CYC_N_SCF = re.compile(r"^\s*number of scf cycles\s*=\s*(\d+)")
_CYC_N_SCF_RAW = re.compile(r"^\s*number of scf cycles\s*=\s*(.*)$")
_CYC_N_BFGS = re.compile(r"^\s*number of bfgs steps\s*=\s*(\d+)")


def _cycle_complete(c):
    """단일 SCF 주기 안의 유한 총에너지 1건 · 수렴 문구 1건(미수렴 0건 · 힘 블록 이전) 완전성 (FU P0)."""
    return (
        not c["empty_gap"]
        and c["n_e_raw"] == 1
        and len(c["energies"]) == 1
        and c["conv_ok"] == 1
        and c["conv_not"] == 0
        and not c["conv_after_forces"]
    )


def _parse_scf_cycles(text):
    """Begin final coordinates 앞 구간을 이온 단계별 SCF 주기로 분할한다 (에너지 앞/뒤 수렴 양식 모두 지원 · FU P0)."""
    b_fin = text.find("Begin final coordinates")
    pre = text[:b_fin] if b_fin >= 0 else text
    cycles = []
    cur = None
    in_ionic_break = False
    break_has_pos = False
    break_counted = False
    seen_post_bfgs = False
    after_post_bfgs_scf = False
    ionic_breaks = 0
    pre_pos_count = 0
    cyc_nums = []
    cyc_nums_bad = False
    first_break_cycles = None

    def new_cyc(pos):
        return {
            "start": pos,
            "end": pos,
            "has_scf_hdr": False,
            "n_e_raw": 0,
            "energies": [],
            "conv_ok": 0,
            "conv_not": 0,
            "conv_after_forces": False,
            "has_force_hdr": False,
            "n_force_hdr": 0,
            "has_total_force": False,
            "empty_gap": False,
            "after_ionic_break": ionic_breaks > 0,
        }

    def close_cur(end_pos):
        nonlocal cur
        if cur is not None:
            cur["end"] = end_pos
            cycles.append(cur)
            cur = None

    pos = 0
    for ln in pre.split("\n"):
        ln_start = pos
        ln_end = pos + len(ln)
        pos = ln_end + 1

        is_bfgs_conv = ("bfgs converged" in ln)
        is_bfgs_end = bool(_CYC_BFGS_END.match(ln))
        is_max_steps = ("maximum number of steps has been reached" in ln)
        is_final_e = bool(_FINAL_E.match(ln))
        if is_bfgs_conv or is_bfgs_end or is_max_steps or is_final_e:
            close_cur(ln_start)
            if in_ionic_break and break_has_pos:
                gap = new_cyc(ln_start)
                gap["empty_gap"] = True
                cycles.append(gap)
                in_ionic_break = False
                break_has_pos = False
                break_counted = False
            elif in_ionic_break and not break_counted:
                # BFGS Geometry Optimization banner/preamble alone before immediate convergence (1 SCF, 0 moves · FX P2-4)
                in_ionic_break = False
            seen_post_bfgs = True
            continue

        is_bfgs_hdr = bool(_CYC_BFGS_HDR.match(ln))
        m_n_scf_raw = _CYC_N_SCF_RAW.match(ln)
        m_n_scf = _CYC_N_SCF.match(ln)
        is_n_bfgs = bool(_CYC_N_BFGS.match(ln))
        is_pos_hdr = bool(_POS_HDR_ANY.match(ln))
        is_ionic_move_marker = bool(m_n_scf_raw or is_n_bfgs or is_pos_hdr)
        if is_bfgs_hdr or is_ionic_move_marker:
            if is_pos_hdr:
                pre_pos_count += 1
            if m_n_scf_raw:
                tok_n = m_n_scf_raw.group(1).strip()
                if m_n_scf and re.fullmatch(r"\d+", tok_n):
                    cyc_nums.append(int(tok_n))
                else:
                    cyc_nums_bad = True
            if cur is not None:
                close_cur(ln_start)
                in_ionic_break = True
                break_has_pos = is_pos_hdr
                if is_ionic_move_marker:
                    if first_break_cycles is None:
                        first_break_cycles = len(cycles)
                    ionic_breaks += 1
                    break_counted = True
                else:
                    break_counted = False
            elif not in_ionic_break:
                gap = new_cyc(ln_start)
                gap["empty_gap"] = True
                gap["after_ionic_break"] = False
                cycles.append(gap)
                in_ionic_break = True
                break_has_pos = is_pos_hdr
                if is_ionic_move_marker:
                    if first_break_cycles is None:
                        first_break_cycles = len(cycles)
                    ionic_breaks += 1
                    break_counted = True
                else:
                    break_counted = False
            else:
                if break_has_pos:
                    gap = new_cyc(ln_start)
                    gap["empty_gap"] = True
                    cycles.append(gap)
                    break_has_pos = is_pos_hdr
                    if is_ionic_move_marker:
                        ionic_breaks += 1
                        break_counted = True
                    else:
                        break_counted = False
                else:
                    if is_ionic_move_marker and not break_counted:
                        if first_break_cycles is None:
                            first_break_cycles = len(cycles)
                        ionic_breaks += 1
                        break_counted = True
                    if is_pos_hdr:
                        break_has_pos = True
            continue

        is_scf_hdr = bool(_CYC_SCF_HDR.match(ln))
        is_ef_hdr = bool(_CYC_EFIELD_HDR.match(ln))
        m_e_raw = _E_RAW.match(ln)
        m_e_val = _E.match(ln)
        m_conv = _CONV.search(ln)
        is_force_hdr = bool(_CYC_FORCE_HDR.match(ln))
        is_total_force = bool(_CYC_TOTAL_FORCE.match(ln))
        is_stress_hdr = bool(_CYC_STRESS_HDR.match(ln))

        if is_scf_hdr or is_ef_hdr or m_e_raw or m_conv or is_force_hdr or is_total_force or is_stress_hdr:
            if seen_post_bfgs:
                after_post_bfgs_scf = True
            split = False
            if cur is not None:
                if is_scf_hdr and (cur["has_scf_hdr"] or cur["n_e_raw"] > 0 or cur["conv_ok"] > 0 or cur["conv_not"] > 0 or cur["has_force_hdr"]):
                    split = True
                elif is_ef_hdr and (cur["has_force_hdr"] or cur["has_total_force"]):
                    split = True
                elif m_e_raw and (cur["has_force_hdr"] or cur["has_total_force"]):
                    split = True
                elif m_conv and cur["has_total_force"]:
                    split = True
                elif is_force_hdr and cur["has_force_hdr"]:
                    split = True
            if cur is None or split:
                if cur is not None:
                    close_cur(ln_start)
                elif in_ionic_break and not break_counted:
                    if first_break_cycles is None:
                        first_break_cycles = len(cycles)
                    ionic_breaks += 1
                cur = new_cyc(ln_start)
                in_ionic_break = False
                break_has_pos = False
                break_counted = False
            cur["end"] = ln_end
            if is_scf_hdr:
                cur["has_scf_hdr"] = True
            if m_e_raw:
                cur["n_e_raw"] += 1
                if m_e_val:
                    ev = float(m_e_val.group(1))
                    if math.isfinite(ev):
                        cur["energies"].append(ev)
            if m_conv:
                if cur["has_force_hdr"] and not cur["has_total_force"]:
                    cur["conv_after_forces"] = True
                if m_conv.group(1) == "has been achieved":
                    cur["conv_ok"] += 1
                else:
                    cur["conv_not"] += 1
            if is_force_hdr:
                cur["has_force_hdr"] = True
                cur["n_force_hdr"] += 1
            if is_total_force:
                cur["has_total_force"] = True
            continue

        if cur is not None:
            cur["end"] = ln_end

    close_cur(len(pre))
    trailing_ionic_move = bool(in_ionic_break and break_has_pos and not seen_post_bfgs)
    return {
        "pre": pre,
        "cycles": cycles,
        "ionic_breaks": ionic_breaks,
        "pre_pos_count": pre_pos_count,
        "cyc_nums": cyc_nums,
        "cyc_nums_bad": cyc_nums_bad,
        "first_break_cycles": first_break_cycles,
        "trailing_ionic_move": trailing_ionic_move,
        "after_post_bfgs_scf": after_post_bfgs_scf,
    }


def parse_relax_out(path, nat=None, in_path=None):
    """이완 · scf 출력 하나 → 수렴 · 에너지 (처음 · 끝) · 힘 (처음 · 끝 블록 · 크기 / 성분) · σ_zz · 쌍극자 · 끝 좌표 · 견적."""
    if not os.path.exists(path):
        return {"status": "없음"}
    t = open(path, errors="replace").read()
    sib_in = in_path if (in_path and os.path.exists(in_path)) else (
        path[:-4] + ".in" if (isinstance(path, str) and path.endswith(".out") and os.path.exists(path[:-4] + ".in")) else None
    )
    in_meta = None
    if sib_in:
        try:
            in_meta = _input_meta(open(sib_in, encoding="utf-8", errors="replace").read())
        except OSError:
            in_meta = None
    r = {"status": "있음", "job_done": "JOB DONE" in t, "bfgs_converged": "bfgs converged" in t,
         "max_steps": "maximum number of steps has been reached" in t}
    e_matches = list(_E.finditer(t))
    es = [float(m.group(1)) for m in e_matches]
    e_raw = _E_RAW.findall(t)
    r["n_scf"] = len(es)
    r["n_energy_lines_raw"] = len(e_raw)
    r["energy_nonfinite"] = (len(e_raw) != len(es)) or any(not math.isfinite(x) for x in es)
    pos_blks = _pos_blocks(t)
    r["n_pos_blocks"] = len(pos_blks)
    r["n_pos_headers"] = len(_POS_HDR_ANY.findall(t))
    r["n_scf_headers"] = len(_SCF_HDR.findall(t))
    hdr_p = _out_header(t)
    r["n_init_tables"] = hdr_p["n_init_tables"]
    exp_nat = nat if nat is not None else (in_meta["nat"] if in_meta else None)
    r["nat_header"] = hdr_p["nat"]
    r["nat_expected"] = exp_nat
    r["nat_header_ok"] = bool(hdr_p["nat"] is not None and hdr_p["nat"] >= 1 and (exp_nat is None or hdr_p["nat"] == exp_nat))
    r["input_tprnfor"] = in_meta["tprnfor"] if in_meta is not None else None
    r["input_nstep"] = in_meta["nstep"] if in_meta is not None else None
    fe = _FINAL_E.findall(t)
    r["E_final_line_Ry"] = float(fe[-1]) if fe else None
    r["n_final_energy_lines"] = len(fe)   # relax 출력에 하나 — 둘 이상이면 이어 붙인 출력 (무결성 게이트가 본다)
    cv = _CONV.findall(t)
    cyc_info = _parse_scf_cycles(t)
    cycles = cyc_info["cycles"]
    pre_txt = cyc_info["pre"]
    step_convs = [_cycle_complete(c) for c in cycles]
    new_step_after_e = bool(cyc_info["trailing_ionic_move"] or cyc_info["after_post_bfgs_scf"])
    r["n_scf_cycles_parsed"] = len(cycles)
    r["n_scf_converged"] = cv.count("has been achieved")
    cnums = cyc_info["cyc_nums"]
    cnums_bad = cyc_info["cyc_nums_bad"]
    ib = cyc_info["ionic_breaks"]
    pp_cnt = cyc_info["pre_pos_count"]
    fb_cyc = cyc_info["first_break_cycles"]
    r["cyc_nums"] = list(cnums)
    bfgs_conv_lines = len(_BFGS_CONV_ANY.findall(t))
    bfgs_fail_lines = len(_BFGS_FAIL_ANY.findall(t))
    total_bfgs_summaries = bfgs_conv_lines + bfgs_fail_lines
    r["n_bfgs_summaries"] = total_bfgs_summaries
    bfgs_matches = _BFGS_DONE.findall(t)
    bfgs_fail_matches = _BFGS_FAIL.findall(t)
    nstep_lim = r["input_nstep"]
    if total_bfgs_summaries == 1 and bfgs_conv_lines == 1 and len(bfgs_matches) == 1:
        r["bfgs_scf_cycles"], r["bfgs_steps"] = int(bfgs_matches[0][0]), int(bfgs_matches[0][1])
        bfgs_steps_ok = (0 <= r["bfgs_steps"] <= r["bfgs_scf_cycles"]
                         and (nstep_lim is None or r["bfgs_steps"] <= nstep_lim))
        bfgs_summary_valid = (r["bfgs_scf_cycles"] >= 1 and bfgs_steps_ok)
    elif total_bfgs_summaries == 1 and bfgs_fail_lines == 1 and len(bfgs_fail_matches) == 1:
        bf_k_i, bf_s_i = int(bfgs_fail_matches[0][0]), int(bfgs_fail_matches[0][1])
        r["bfgs_scf_cycles"], r["bfgs_steps"] = (None, None)
        bfgs_steps_ok = (0 <= bf_s_i <= bf_k_i
                         and (nstep_lim is None or bf_s_i <= nstep_lim))
        bfgs_summary_valid = (bf_k_i >= 1 and bfgs_steps_ok)
    else:
        r["bfgs_scf_cycles"], r["bfgs_steps"] = (None, None)
        bfgs_summary_valid = (total_bfgs_summaries == 0)
    pre_e_valid = sum(len(c["energies"]) for c in cycles)
    pre_e_raw = sum(c["n_e_raw"] for c in cycles)
    if total_bfgs_summaries > 1:
        bfgs_seq_ok = False
    elif bfgs_conv_lines == 1:
        bc_s = r["bfgs_scf_cycles"]
        bfgs_seq_ok = bool(
            bfgs_summary_valid
            and bc_s is not None and bc_s >= 1
            and len(cycles) == bc_s
            and pre_e_valid == bc_s and pre_e_raw == bc_s
            and ib == bc_s - 1 and pp_cnt == bc_s - 1
            and ((bc_s == 1 and not cnums) or (bc_s >= 2 and cnums == list(range(1, bc_s)) and fb_cyc == 1))
        )
    elif bfgs_fail_lines == 1:
        bf_k = int(bfgs_fail_matches[0][0]) if len(bfgs_fail_matches) == 1 else 0
        bfgs_seq_ok = bool(
            bfgs_summary_valid
            and len(bfgs_fail_matches) == 1
            and bf_k >= 1
            and len(cycles) == bf_k
            and pre_e_valid == bf_k and pre_e_raw == bf_k
            and ib == bf_k - 1 and pp_cnt == bf_k - 1
            and ((bf_k == 1 and not cnums) or (bf_k >= 2 and cnums == list(range(1, bf_k)) and fb_cyc == 1))
        )
    else:
        bfgs_seq_ok = True
    cnums_seq_ok = (
        not cnums_bad
        and not any(c["empty_gap"] for c in cycles)
        and bfgs_seq_ok
        and (
            (not cnums and ib == 0 and pp_cnt == 0 and len(cycles) <= 1)
            or (
                bool(cnums)
                and cnums == list(range(1, len(cnums) + 1))
                and len(cnums) == ib
                and pp_cnt <= len(cnums) <= pp_cnt + 1
                and len(cnums) <= len(cycles) <= len(cnums) + 1
                and fb_cyc == 1
            )
        )
    )
    r["scf_counter_seq_ok"] = bool(cnums_seq_ok)
    first_c_valid_e = bool(cnums_seq_ok and cycles and not cycles[0]["after_ionic_break"] and not cycles[0]["empty_gap"]
                           and cycles[0]["n_e_raw"] == 1 and len(cycles[0]["energies"]) == 1)
    last_c_valid_e = bool(cycles and not new_step_after_e and not cycles[-1]["empty_gap"]
                          and cycles[-1]["n_e_raw"] == 1 and len(cycles[-1]["energies"]) == 1)
    if first_c_valid_e:
        r["E_first_Ry"] = cycles[0]["energies"][0]
    if last_c_valid_e and es:
        r["E_last_Ry"] = es[-1] if t.count("Begin final coordinates") > 1 else cycles[-1]["energies"][-1]
    r["first_scf_converged"] = bool(cnums_seq_ok and step_convs and step_convs[0] and not cycles[0]["after_ionic_break"])
    r["last_scf_converged"] = bool(step_convs and step_convs[-1] and not new_step_after_e)
    r["all_scf_converged"] = bool(step_convs and all(step_convs) and not new_step_after_e)
    r["n_scf_not_converged"] = cv.count("NOT achieved")
    if r["bfgs_converged"]:
        bc = r["bfgs_scf_cycles"]
        pre_conv_ok = sum(c["conv_ok"] for c in cycles)
        pre_scf_hdrs = sum(1 for c in cycles if c["has_scf_hdr"])
        force_hdr_ok = all(c["n_force_hdr"] == 1 for c in cycles)
        ionic_ok = (ib == bc - 1 and pp_cnt == bc - 1) if bc is not None else False
        cnums_ok = (
            not cnums_bad
            and bc is not None
            and (
                (bc == 1 and not cnums and ib == 0 and pp_cnt == 0)
                or (bc >= 2 and cnums == list(range(1, bc)) and len(cnums) == ib and fb_cyc == 1)
            )
        )
        r["scf_cycles_ok"] = bool(
            r["all_scf_converged"]
            and bfgs_summary_valid
            and bc is not None and bc >= 1
            and len(cycles) == bc
            and pre_e_valid == bc and pre_e_raw == bc and pre_conv_ok == bc
            and (pre_scf_hdrs == 0 or pre_scf_hdrs == bc)
            and ionic_ok and cnums_ok and force_hdr_ok
        )
    else:
        r["scf_cycles_ok"] = bool(r["all_scf_converged"] and cnums_seq_ok)
    eff_nat = exp_nat if exp_nat is not None else hdr_p["nat"]
    fb, fb_anomalous = _inspect_force_blocks(t, eff_nat)
    fb_pre, fb_pre_anomalous = _inspect_force_blocks(pre_txt, eff_nat)
    pre_force_hdrs = sum(c["n_force_hdr"] for c in cycles)
    r["n_force_blocks"] = len(fb)
    r["n_force_blocks_pre"] = len(fb_pre)
    r["pre_force_headers"] = pre_force_hdrs
    r["force_block_anomalous"] = bool(fb_anomalous or fb_pre_anomalous)
    seg0 = pre_txt[cycles[0]["start"]:cycles[0]["end"]] if first_c_valid_e else ""
    seg_last = pre_txt[cycles[-1]["start"]:cycles[-1]["end"]] if last_c_valid_e else ""
    fb0, fb0_anomalous = _inspect_force_blocks(seg0, eff_nat) if seg0 else ([], False)
    fb_last, fb_last_anomalous = _inspect_force_blocks(seg_last, eff_nat) if seg_last else ([], False)
    b_fin_pos = t.find("Begin final coordinates")
    single_fin = (b_fin_pos >= 0 and t.count("Begin final coordinates") == 1)
    post_fin_tail = t[b_fin_pos:] if single_fin else ""
    r["post_final_energy_lines"] = len(_E_RAW.findall(post_fin_tail)) if (single_fin and hdr_p["n_runs"] <= 1) else 0
    r["post_final_force_headers"] = len(_CYC_FORCE_HDR.findall(post_fin_tail)) if single_fin else 0
    r["post_final_force_rows"] = len(_POST_FIN_FORCE_ROW.findall(post_fin_tail)) if single_fin else 0
    r["post_final_conv_lines"] = len(_CONV.findall(post_fin_tail)) if single_fin else 0
    r["post_final_scf_headers"] = len(_POST_FIN_SCF_HDR.findall(post_fin_tail)) if single_fin else 0
    fb_after_fin = _force_blocks(post_fin_tail, eff_nat) if single_fin else []
    r["post_final_force_blocks"] = len(fb_after_fin)
    has_post_final_force = bool(
        r["post_final_force_headers"] > 0 or r["post_final_force_blocks"] > 0 or r["post_final_force_rows"] > 0
    )
    blk_first = fb0[0] if (len(fb0) == 1 and not fb0_anomalous) else None
    blk_last = fb_last[0] if (len(fb_last) == 1 and not fb_last_anomalous and not has_post_final_force) else None
    r["first_scf_force_ok"] = bool(r["first_scf_converged"] and blk_first is not None)
    r["final_force_block_ok"] = blk_last is not None
    for key, blk in (("first", blk_first), ("last", blk_last)):
        r[f"Fmax_norm_{key}_eVA"] = max(math.sqrt(sum(x * x for x in f)) for f in blk) * RYBOHR_TO_EVA if blk else None
        r[f"Fmax_comp_{key}_eVA"] = max(abs(x) for f in blk for x in f) * RYBOHR_TO_EVA if blk else None
    r["sigma_zz_kbar"] = r["P_kbar"] = None
    r["stress_nonfinite"] = False
    r["stress_inconsistent"] = False
    sm = list(_STRESS.finditer(t))
    r["n_stress_blocks"] = len(sm)
    if sm:
        rows = t[sm[-1].end():].split("\n")[1:4]
        vals = [ln.split() for ln in rows]
        if len(vals) == 3 and all(len(v) == 6 for v in vals):
            try:
                p_val = float(sm[-1].group(1))
                mat = [[float(x) for x in v] for v in vals]
            except ValueError:
                r["stress_nonfinite"] = True
            else:
                if math.isfinite(p_val) and all(math.isfinite(x) for row in mat for x in row):
                    unit_ok = all(
                        abs(mat[i][j] * RY_BOHR3_TO_KBAR - mat[i][j + 3]) <= max(0.05, 1e-3 * abs(mat[i][j + 3]))
                        for i in range(3) for j in range(3)
                    )
                    trace_p = (mat[0][3] + mat[1][4] + mat[2][5]) / 3.0
                    trace_ok = abs(p_val - trace_p) <= max(0.03, 1e-3 * abs(p_val))
                    if unit_ok and trace_ok:
                        r["sigma_zz_kbar"], r["P_kbar"] = mat[2][5], p_val
                    else:
                        r["stress_inconsistent"] = True
                else:
                    r["stress_nonfinite"] = True
        else:
            try:
                p_val = float(sm[-1].group(1))
                if not math.isfinite(p_val):
                    r["stress_nonfinite"] = True
            except ValueError:
                r["stress_nonfinite"] = True
    # P1-5 / FU P0: electric field correction / Dipole 을 각 SCF 주기에 엄격 결속 (첫/마지막 스텝 누락 시 인접 스텝 승계 금지)
    if seg0:
        ef0 = _EFIELD.findall(seg0)
        dp0 = _DIPOLE.findall(seg0)
        r["efield_first_Ry"] = float(ef0[0]) if ef0 and math.isfinite(float(ef0[0])) else None
        r["dipole_first"] = {"Ry_au": float(dp0[-1][0]), "Debye": float(dp0[-1][1])} if dp0 else None
    else:
        r["efield_first_Ry"] = None
        r["dipole_first"] = None
    if seg_last:
        ef_last = _EFIELD.findall(seg_last)
        dp_last = _DIPOLE.findall(seg_last)
        r["efield_last_Ry"] = float(ef_last[-1]) if ef_last and math.isfinite(float(ef_last[-1])) else None
        r["dipole_last"] = {"Ry_au": float(dp_last[-1][0]), "Debye": float(dp_last[-1][1])} if dp_last else None
    else:
        r["efield_last_Ry"] = None
        r["dipole_last"] = None
    fin = None
    if t.count("Begin final coordinates") == 1 and t.count("End final coordinates") == 1:
        b0, b1 = t.find("Begin final coordinates"), t.find("End final coordinates")
        if 0 <= b0 < b1:
            cands = [b for b in pos_blks if b0 < b[3] < b1]
            after_end = t[b1 + len("End final coordinates"):]
            no_after = (not any(b[3] > b1 for b in pos_blks) and not _POS_HDR_ANY.search(after_end)
                        and not any(_pos_line(ln) is not None for ln in after_end.splitlines()))
            if len(cands) == 1 and len(_POS_HDR_ANY.findall(t[b0:b1])) == 1 and cands[0][2] and no_after:
                fin = cands[0][1]
    r["final_positions"] = fin
    mm = _RAM.search(t)
    r["ram_GB"] = float(mm.group(1)) / (1024.0 if mm.group(2) == "MB" else 1.0) if mm else None
    return r


def _input_geom(path):
    """입력 (.in) 의 격자 · 원소 · 좌표 (Å) — d3_energies 와 같은 읽기."""
    txt = open(path).read()
    cell = [list(map(float, ln.split())) for ln in txt.split("CELL_PARAMETERS angstrom\n")[1].split("\n")[:3]]
    body = txt.split("ATOMIC_POSITIONS angstrom\n")[1].split("K_POINTS")[0].strip().split("\n")
    return [ln.split()[0] for ln in body], [[float(x) for x in ln.split()[1:4]] for ln in body], cell


def d3_geoms(geoms):
    """d3_energies 와 같은 길 (numpy 배열 · Å → Bohr · Ha × 2 = Ry · D3(BJ) PBE · method 이름 = 2 체) 을 기하 사전 {열쇠: (원소, Å, 격자 Å)} 에."""
    try:
        import numpy as np
        from dftd3.interface import DispersionModel, RationalDampingParam
    except Exception as e:  # noqa: BLE001
        return None, f"D3 없음 ({type(e).__name__})"
    num = {"Li": 3, "P": 15, "S": 16, "Cl": 17}
    out = {}
    for key, (els, pos, cell) in geoms.items():
        model = DispersionModel(np.asarray([num[e] for e in els], dtype=int),
                                np.asarray([[float(x) / 0.529177210903 for x in p] for p in pos], dtype=float),
                                np.asarray([[x / 0.529177210903 for x in v] for v in cell], dtype=float),
                                periodic=np.array([True, True, True]))
        out[key] = model.get_dispersion(RationalDampingParam(method="pbe"), grad=False)["energy"] * 2.0  # Ha → Ry
    return out, "D3(BJ) · simple-dftd3 · PBE 매개변수 · 2 체 · 사후 (이완 = PBE 이완 끝 기하 · 강체 끝점 = 첫 기하)"


def _rmsd(m, p0, p1):
    """같은 셀 · 같은 원자 순서의 이동 — 면내 최소 영상 · z 는 그대로 (셀 고정 · QE 는 좌표를 접지 않는다).
    제곱합은 math.fsum (2026-12-17 리뷰 GM P1-3 · M5 — 내장 sum 은 python 3.12 에서 합산 방식이 바뀌어 3.11 과 끝자리가 갈렸다 ·
    판독 JSON 의 rmsd_A 가 판마다 달랐다 · fsum 은 정확히 반올림한 합이라 판에 안 묶인다)."""
    to_f = _frac_inplane(m)
    ds = []
    for a, b in zip(p0, p1):
        fa, fb = to_f(a), to_f(b)
        d, _ = _min_image([fb[0] - fa[0], fb[1] - fa[1], fb[2] - fa[2]], m)
        ds.append(d)
    return math.sqrt(math.fsum(d * d for d in ds) / len(ds)), max(ds)


def _check_sums(dirpath, man=None):
    path = os.path.join(dirpath, "SHA256SUMS")
    if not os.path.exists(path):
        return {"pass": False, "bad": ["SHA256SUMS"], "note": "SHA256SUMS 없음"}
    try:
        raw_txt = open(path, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError):
        return {"pass": False, "bad": ["SHA256SUMS"], "note": "SHA256SUMS 읽기 실패"}
    lines = [ln for ln in raw_txt.splitlines() if ln.strip()]
    if not lines:
        return {"pass": False, "bad": ["SHA256SUMS"], "note": "SHA256SUMS 비어 있음"}
    seen, bad = {}, []
    for ln in lines:
        m = re.fullmatch(r"([0-9a-f]{64})  (\S+)", ln)
        if not m:
            bad.append(f"형식오류:{ln[:40]}")
            continue
        h, fname = m.group(1), m.group(2)
        if fname in seen or "/" in fname or "\\" in fname or fname in (".", ".."):
            bad.append(f"중복/경로오류:{fname}")
            continue
        seen[fname] = h
    if man is None:
        mp = os.path.join(dirpath, "manifest.json")
        if os.path.exists(mp):
            try:
                man = json.loads(open(mp, encoding="utf-8").read(), object_pairs_hook=_no_dup_pairs)
            except (OSError, ValueError):
                return {"pass": False, "bad": ["manifest.json"], "note": "manifest.json 손상/읽기 실패"}
            if not isinstance(man, dict):
                return {"pass": False, "bad": ["manifest.json"], "note": "manifest.json 형식 오류"}
    if isinstance(man, dict) and man.get("mode") in ("relax", "stress", "cscan"):
        states = man.get("states")
        if not isinstance(states, list) or not states or not all(isinstance(x, dict) and isinstance(x.get("tag"), str) for x in states):
            bad.append("manifest:states오류")
        else:
            req = {x["tag"] + ".in" for x in states if x.get("run", "here") == "here"} | {"manifest.json", "R0.txt"}
            for rf in sorted(req - set(seen)):
                bad.append(f"봉인누락:{rf}")
            for ef in sorted(set(seen) - (req | {"PSEUDO_SHA256"})):
                bad.append(f"봉인외항목:{ef}")
            try:
                disk_ins = {fn for fn in os.listdir(dirpath) if _IN_RE.match(fn)}
            except OSError:
                disk_ins = set()
            for ui in sorted(disk_ins - set(seen)):
                bad.append(f"봉인밖입력:{ui}")
    for fname, h in seen.items():
        p = os.path.join(dirpath, fname)
        if not os.path.exists(p) or _sha_file(p) != h:
            bad.append(fname)
    return {"pass": not bad, "bad": bad, "note": "입력 · manifest · R0.txt = 봉인 sha256 (도구 무결성 · 카드 게이트 아님)"}


def _gpumem_peaks(dirpath, tags):
    """gpumem.csv (장 번호, MiB · 5 s) 의 장마다 최대 · chain.log '시작 <tag> (gpumem 줄 N)' 표가 있으면 상태마다 최대 (GiB = MiB/1024).
    N = 실행기가 그 상태를 시작할 때 gpumem.csv 의 줄 수 (wc -l) — 못 읽는 줄도 센다 (원래 줄 번호로 가른다) ·
    같은 상태를 다시 시작했으면 (이어 돌리기) 구간들의 최대."""
    gp = os.path.join(dirpath, "gpumem.csv")
    if not os.path.exists(gp):
        return None
    rows = []
    for i, ln in enumerate(open(gp, errors="replace")):
        p = [x.strip() for x in ln.split(",")]
        if len(p) == 2 and p[0].isdigit() and p[1].replace(".", "", 1).isdigit():
            rows.append((i, float(p[1])))
    if not rows:
        return None
    out = {"max_per_card_GiB": max(v for _, v in rows) / 1024.0, "n_samples": len(rows), "per_state_GiB": {}}
    cl = os.path.join(dirpath, "chain.log")
    if os.path.exists(cl):
        marks = re.findall(r"시작 (\S+) \(gpumem 줄 (\d+)\)", open(cl, errors="replace").read())
        starts = [(t, int(n)) for t, n in marks if t in tags]
        for k, (t, n0) in enumerate(starts):
            n1 = starts[k + 1][1] if k + 1 < len(starts) else math.inf
            seg = [v for i, v in rows if n0 <= i < n1]
            new = max(seg) / 1024.0 if seg else None
            old = out["per_state_GiB"].get(t)
            out["per_state_GiB"][t] = new if old is None else (old if new is None else max(old, new))
    return out


def _ended_normally(dirpath, man):
    """정상으로 끝난 잡인가 (카드 개정 7 ②) — done.txt RC=0 · STOPPED.txt 없음 · 이 폴더에서 돈 단계마다 출력에 JOB DONE → (True, None) 또는 (False, 까닭)."""
    dp = os.path.join(dirpath, "done.txt")
    if not os.path.isfile(dp):
        return False, "done.txt 없음"
    rc, why = _parse_done(open(dp, encoding="utf-8", errors="replace").read())
    if rc != 0:
        return False, why or f"done.txt RC={rc}"
    if os.path.lexists(os.path.join(dirpath, "STOPPED.txt")):
        return False, "STOPPED.txt 있음"
    left = [t for t, f in _state_files(dirpath, man).items() if f["run"] == "here"
            and not (os.path.isfile(f["out"]) and "JOB DONE" in open(f["out"], encoding="utf-8", errors="replace").read())]
    return (False, f"JOB DONE 없는 단계 ({', '.join(left)})") if left else (True, None)


def _r0_state(dirpath, man):
    """R0 — 실행기 기록 r0_gate.txt (장 수 · 어림) + gpumem 실측. 어림 > 문턱이면 걸림 · 실행 기록 없으면 None ·
    실측 장마다 최대 > 문턱: 정상으로 끝난 잡이면 기록만 (note · 판정에 안 쓴다), 아니면 걸림 (카드 개정 7 · 2026-12-23)."""
    lim = RELAX_GATES["R0_mem_per_card_GB"]
    g = {"limit_GB": lim, "per_card_GB_by_ngpu": man.get("r0", {}).get("per_card_GB")}
    rp = os.path.join(dirpath, R0_GATE_FILE)
    peaks = _gpumem_peaks(dirpath, [s["tag"] for s in man["states"]])
    g["gpumem"] = peaks
    if not os.path.exists(rp):
        g.update({"pass": None, "note": f"실행 기록 ({R0_GATE_FILE}) 없음 — 실행기가 R0 를 본 기록이 없다"})
        return g
    txt = open(rp, errors="replace").read()
    glines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
    if len(glines) != 1:
        g.update({"pass": False, "note": f"{R0_GATE_FILE} 유효 줄 수 {len(glines)} ≠ 1 (중복/모순 기록)"})
        return g
    gline = glines[0]
    mm = re.match(r"^NGPU=(\d+) PER_CARD_GB=([0-9.]+|none)(?:\s|$)", gline)
    if not mm:
        g.update({"pass": False, "note": f"{R0_GATE_FILE} 를 못 읽는다"})
        return g
    ng = int(mm.group(1))
    est = None if mm.group(2) == "none" else float(mm.group(2))
    m_res = re.search(r"(?:^|\s)RESULT=(\S+)", gline)
    m_lim = re.search(r"(?:^|\s)LIMIT_GB=(\S+)", gline)
    res_tok = m_res.group(1) if m_res else None
    lim_tok = m_lim.group(1) if m_lim else None
    if R0_PARENT_MARK in gline:
        prov = R0_PARENT_MARK
    elif R0_FILL_MARK in gline:
        prov = "direct_probe"
    else:
        prov = (man.get("r0") or {}).get("provenance") or "unspecified"
    g.update({"ngpu": ng, "per_card_GB": est, "result": res_tok, "provenance": prov})
    over = peaks is not None and peaks["max_per_card_GiB"] > lim
    g["peak_over_limit"] = over
    ended, why_end = _ended_normally(dirpath, man) if over else (None, None)
    over_stops = over and not ended
    notes = []
    if over:
        notes.append(f"실측 장마다 최대 {peaks['max_per_card_GiB']:.2f} GiB > {lim:g} — " + (
            f"정상으로 끝나지 않은 잡이라 걸림 ({why_end})" if over_stops else f"정상으로 끝난 잡이라 기록만 (판정에 안 쓴다 · {R0_PEAK_DECISION})"))
    lim_ok = False
    if lim_tok is not None:
        try:
            lim_ok = math.isfinite(float(lim_tok)) and abs(float(lim_tok) - lim) <= 1e-6
        except ValueError:
            lim_ok = False
    res_ok = (res_tok == "통과")
    sealed_ok = False
    r0_txt_p = os.path.join(dirpath, "R0.txt")
    if os.path.exists(r0_txt_p) and est is not None:
        r0_txt = open(r0_txt_p, encoding="utf-8", errors="replace").read()
        r0_lims = re.findall(r"(?m)^LIMIT_GB=([0-9]+(?:\.[0-9]+)?)$", r0_txt)
        r0_rows = re.findall(rf"(?m)^NGPU={ng} PER_CARD_GB=([0-9]+(?:\.[0-9]+)?|none)(?:\s|$)", r0_txt)
        if (len(r0_lims) == 1 and abs(float(r0_lims[0]) - lim) <= 1e-6
                and len(r0_rows) == 1 and r0_rows[0] != "none"
                and abs(float(r0_rows[0]) - est) <= 1e-6):
            sealed_ok = True
    g["sealed_r0_match"] = sealed_ok
    g["pass"] = (est is not None and math.isfinite(est) and est <= lim and not over_stops
                 and res_ok and lim_ok and sealed_ok)
    if not res_ok:
        notes.append(f"RESULT={res_tok or '없음'} ≠ 통과")
    if not lim_ok:
        notes.append(f"LIMIT_GB={lim_tok or '없음'} ≠ {lim:g}")
    if not sealed_ok:
        notes.append(f"봉인 R0.txt NGPU={ng} 어림 불일치")
    if notes:
        g["note"] = " · ".join(notes)
    return g


def r1_check(r, calc="relax", strict_scf=True, expect_forces=None):
    """카드 R1 — 상태 하나의 수렴 (parse_relax_out 결과) → (통과, 못 넘은 까닭 목록). read --relax 가 쓰고,
    실행기 (run_gb_relax_ibb.sbatch 의 ok_out · grep -a) 와 같은 규칙인지는 test_run_gb_relax_ibb.sh 가 같은 가짜 출력으로 맞대 본다.
    relax: 'bfgs converged' · 최대 스텝 아님 · 'convergence NOT achieved' 없음 · 마지막 SCF 'convergence has been achieved' · 헤더 원자 수 · 전 주기 힘 블록 · JOB DONE.
    scf: 미수렴 없음 · 마지막 SCF 수렴 · 헤더 원자 수 · tprnfor=.true. 시 완전 힘 블록 · JOB DONE (+ strict_scf: 비유한 에너지 · 이온 좌표 블록 · 복수 SCF/초기표 거부)."""
    if r.get("status") == "없음":
        return False, ["출력 없음"]
    nbad = r["n_scf_not_converged"] > 0
    has_f_counts = ("n_force_blocks_pre" in r or "n_force_blocks" in r)
    if calc in ("relax", "vc-relax"):
        post_final_bad = (
            calc == "relax"
            and (
                r.get("post_final_energy_lines", 0) > 0
                or r.get("post_final_force_headers", 0) > 0
                or r.get("post_final_force_blocks", 0) > 0
                or r.get("post_final_force_rows", 0) > 0
                or r.get("post_final_conv_lines", 0) > 0
                or r.get("post_final_scf_headers", 0) > 0
            )
        )
        scf_cyc_bad = (
            r["bfgs_converged"]
            and not nbad
            and r["last_scf_converged"]
            and r.get("all_scf_converged") is not False
            and (r.get("scf_cycles_ok") is False or post_final_bad)
        )
        bad = (("bfgs converged 없음", not r["bfgs_converged"]), ("최대 스텝에 닿음", r["max_steps"]),
               ("중간 SCF 미수렴", nbad and r["last_scf_converged"]), ("마지막 SCF 미수렴", not r["last_scf_converged"]),
               ("중간 SCF 수렴 문구 누락", r.get("all_scf_converged") is False and not nbad and r["last_scf_converged"]),
               ("이온 단계/BFGS SCF cycle 수 불일치", scf_cyc_bad),
               ("출력 머리 원자 수(number of atoms/cell) 누락/불일치", r.get("nat_header_ok") is False),
               ("힘 블록 중복/비정상 구조", bool(r.get("force_block_anomalous"))),
               ("힘 블록 누락/불완전", bool(r.get("bfgs_scf_cycles") is not None and has_f_counts and r.get("n_force_blocks_pre", r.get("n_force_blocks", 0)) != r.get("bfgs_scf_cycles"))),
               ("JOB DONE 없음", not r["job_done"]), ("비유한 총에너지 줄", bool(r.get("energy_nonfinite"))))
    else:
        scf_unconv = nbad or not r["last_scf_converged"] or (strict_scf and r.get("all_scf_converged") is False)
        if expect_forces is not None:
            want_f = bool(expect_forces)
        elif r.get("input_tprnfor") is not None:
            want_f = bool(r.get("input_tprnfor"))
        else:
            want_f = True
        f_count_bad = bool(
            (want_f or r.get("pre_force_headers", 0) > 0)
            and "n_scf" in r and not scf_unconv and has_f_counts
            and r.get("n_force_blocks_pre", r.get("n_force_blocks", 0)) != r.get("n_scf")
        )
        bad = [
            ("SCF 미수렴", scf_unconv),
            ("출력 머리 원자 수(number of atoms/cell) 누락/불일치", r.get("nat_header_ok") is False),
            ("힘 블록 중복/비정상 구조", bool(r.get("force_block_anomalous"))),
            ("힘 블록 누락/불완전", f_count_bad),
            ("JOB DONE 없음", not r["job_done"]),
        ]
        if strict_scf:
            bad += [
                ("비유한 총에너지 줄", bool(r.get("energy_nonfinite"))),
                ("SCF 출력에 이온 좌표(ATOMIC_POSITIONS) 포함", bool(r.get("n_pos_blocks", 0) or r.get("n_pos_headers", 0))),
                ("SCF 출력에 복수 Self-consistent Calculation 구간", r.get("n_scf_headers", 0) > 1),
                ("SCF 출력에 복수 초기 좌표표", r.get("n_init_tables", 0) > 1),
                ("SCF 총에너지 줄 수 ≠ 1", "n_scf" in r and r["n_scf"] != 1 and not scf_unconv),
            ]
    why = [m for m, f in bad if f]
    return not why, why


def _jm2(e1, e0, A):
    """1 단계 판독과 같은 식 — (E1 − E0) [Ry] × Ry→eV / A × 16.0217663 = J/m²."""
    return (e1 - e0) * RY_EV / A * EV_A2_TO_J_M2


def _stage1_energy(ref):
    """1 단계 기준 출력 (저장소 경로 · sha256) → (E Ry 또는 None, 까닭) — 수렴 · JOB DONE 인 출력만."""
    p = os.path.join(_repo_root(), ref["ref_out"])
    if not os.path.exists(p) or _sha_file(p) != ref["ref_out_sha256"]:
        return None, "기준 출력 없음 또는 sha256 불일치"
    o = parse_out(p)
    if o.get("status") != "끝" or "E_Ry" not in o:
        return None, f"기준 출력 '{o.get('status')}' (수렴 · JOB DONE 아님)"
    return o["E_Ry"], None


def _ngpu_of(d):
    p = os.path.join(d, R0_GATE_FILE)
    mm = re.search(r"NGPU=(\d+)", open(p, errors="replace").read()) if os.path.exists(p) else None
    return int(mm.group(1)) if mm else None


def _derived_dir(d, mode, gb_out_sha):
    """stress · c 두 점 원자료 폴더 → (manifest 또는 None, 걸린 까닭) — 꼴 · 봉인 · 이 이완 폴더의 입계 이완 출력에서 나왔는지 (sha256)."""
    mp = os.path.join(d, "manifest.json")
    if not os.path.exists(mp):
        return None, "manifest 없음"
    dm = json.load(open(mp, encoding="utf-8"))
    if dm.get("mode") != mode:
        return None, f"{mode} 폴더가 아니다 ({dm.get('mode')})"
    cs = _check_sums(d, man=dm)
    if not cs["pass"]:
        return None, f"봉인 불일치 {cs.get('bad') or cs.get('note')}"
    if gb_out_sha is None or (dm.get("source") or {}).get("gb_out_sha256") != gb_out_sha:
        return None, "이 이완 폴더의 입계 이완 출력에서 만든 폴더가 아니다 (gb_out_sha256 다름)"
    return dm, None


def _parse_done(done_txt):
    """done.txt 파싱 → (rc_int, None) 또는 (None, reason) — 단일 줄 · 중복 키 · 비정상 토큰 금지 (FL P1-5)."""
    lines = [ln.strip() for ln in done_txt.splitlines() if ln.strip()]
    if len(lines) != 1:
        return None, f"done.txt 유효 줄 수 {len(lines)} ≠ 1 (중복/빈 기록)"
    kv = {}
    for tok in lines[0].split():
        if "=" not in tok:
            return None, f"done.txt 형식 오류 ({tok})"
        k, v = tok.split("=", 1)
        if not k or k in kv:
            return None, f"done.txt 중복/빈 키 ({k})"
        kv[k] = v
    rc_s = kv.get("RC")
    if rc_s is None or not re.fullmatch(r"\d+", rc_s):
        return None, "done.txt 에서 RC 값을 읽을 수 없다"
    return int(rc_s), None


def _parse_receipt(path):
    """<tag>.receipt 파싱 → {STEP, RC, IN_SHA256, PP_SHA256, OUT_SHA256, RUNTIME_SHA256} 또는 None / {'_error': ...} (FL P1-5)."""
    if not os.path.exists(path):
        return None
    d = {}
    for raw in open(path, encoding="utf-8", errors="replace").read().splitlines():
        ln = raw.strip()
        if not ln:
            continue
        if "=" not in ln:
            return {"_error": "영수증형식오류"}
        k, v = ln.split("=", 1)
        k, v = k.strip(), v.strip()
        if not k or not v or any(ch.isspace() for ch in v):
            return {"_error": f"영수증값형식오류({k})"}
        if k in d:
            return {"_error": f"영수증중복키({k})"}
        d[k] = v
    if set(d.keys()) != set(RECEIPT_KEYS):
        return {"_error": "영수증필수키불일치"}
    return d


_CHAIN_EV_RE = re.compile(r"^\[([^\]]+)\]\s+(시작|끝|멈춤)\s+(\S+)(?:\s|$)")
_ISO_TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")


def _verify_chain_log_steps(cl_lines, ordered_tags):
    """본 계산 chain.log 에서 선언된 단계 차례대로 비중첩 · 역순 없음 · 최종 시도 시작→끝 완주를 확인한다 (FO P2)."""
    prev_en = -1
    prev_ts = None
    for t in ordered_tags:
        st_pat = re.compile(rf"^\[([^\]]+)\]\s+시작\s+{re.escape(t)}(?:\s|$)")
        en_pat = re.compile(rf"^\[([^\]]+)\]\s+끝\s+{re.escape(t)}(?:\s|$)")
        sp_pat = re.compile(rf"^\[([^\]]+)\]\s+멈춤\s+{re.escape(t)}(?:\s|$)")
        st_idxs = [i for i, ln in enumerate(cl_lines) if st_pat.match(ln)]
        en_idxs = [i for i, ln in enumerate(cl_lines) if en_pat.match(ln)]
        if len(st_idxs) != 1 or len(en_idxs) != 1:
            return False, f"chain.log 의 {t} 본 계산 시작({len(st_idxs)})/끝({len(en_idxs)}) 기록이 정확히 1 회가 아님"
        st_idx, en_idx = st_idxs[0], en_idxs[0]
        if en_idx <= st_idx:
            return False, f"chain.log 에 {t} 본 계산 시작→끝 완주 기록 없음"
        if any(sp_pat.match(ln) for ln in cl_lines[st_idx:]):
            return False, f"chain.log 의 {t} 최종 시도에 멈춤 기록 있음"
        if sum(1 for ln in cl_lines[st_idx:] if en_pat.match(ln)) != 1:
            return False, f"chain.log 의 {t} 최종 시도에 끝 기록이 하나가 아님"
        if st_idx <= prev_en:
            return False, f"chain.log 단계 순서 역전 또는 중첩 ({t})"
        for mid_ln in cl_lines[st_idx + 1:en_idx]:
            me = _CHAIN_EV_RE.match(mid_ln)
            if me and me.group(3) != t:
                return False, f"chain.log 단계 중첩 ({t} 실행 구간 안 {me.group(2)} {me.group(3)})"
        ts_st = st_pat.match(cl_lines[st_idx]).group(1).strip()
        ts_en = en_pat.match(cl_lines[en_idx]).group(1).strip()
        if _ISO_TS_RE.match(ts_st) and _ISO_TS_RE.match(ts_en):
            if ts_en < ts_st:
                return False, f"chain.log 시각 역전 ({t}: {ts_st} > {ts_en})"
            if prev_ts is not None and ts_st < prev_ts:
                return False, f"chain.log 단계 간 시각 역전 ({t}: {ts_st} < {prev_ts})"
            prev_ts = ts_en
        prev_en = en_idx
    return True, None


def _verify_parent_stopped(stop_path, carried_tag, parent_dir, parent_man, child_man=None, failed_tag=None):
    """부모 STOPPED.txt 전수 검증 (FU P1-3 · FX P1-2): 단일 유효 STOP 줄 · 충돌/복수 줄 금지 · 알 수 없는 단계 금지 · 실패 단계 일치 및 성공 영수증 부재."""
    if not os.path.exists(stop_path):
        return False, f"부모 STOPPED.txt 없음 (실패 단계 {failed_tag or carried_tag or '?'} 중단 기록 필수)"
    try:
        raw = open(stop_path, encoding="utf-8", errors="replace").read()
    except OSError:
        return False, "부모 STOPPED.txt 읽기 실패"
    stop_lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    if len(stop_lines) != 1:
        return False, f"부모 STOPPED.txt 복수/빈 줄 충돌 ({len(stop_lines)}줄 ≠ 1)"
    ln = stop_lines[0]
    m = re.match(r"^STOP\s+([0-9]{2}_[A-Za-z0-9_.-]+)(?:\s|$)", ln)
    if not m or re.search(r"\bSTOP\b", ln[m.end():]):
        return False, f"부모 STOPPED.txt 형식 오류 또는 복수 STOP 충돌 ({ln[:60]})"
    st_tag = m.group(1)
    if not isinstance(parent_man, dict) or not isinstance(parent_man.get("states"), list):
        return False, "부모 STOPPED.txt 대조용 부모 manifest 없음"
    p_here = [s["tag"] for s in parent_man["states"]
              if isinstance(s, dict) and isinstance(s.get("tag"), str) and s.get("run", "here") == "here"]
    if failed_tag is not None:
        if failed_tag not in p_here:
            return False, f"부모 manifest 실행 단계에 실패 단계 {failed_tag} 없음"
        if st_tag != failed_tag:
            return False, f"부모 STOPPED.txt 단계 {st_tag} ≠ 실패 단계 {failed_tag}"
    if carried_tag is not None:
        if st_tag == carried_tag:
            return False, f"부모 STOPPED.txt 가 승계 단계 {carried_tag} 실패를 기록"
        if carried_tag not in p_here:
            return False, f"부모 manifest 실행 단계에 승계 단계 {carried_tag} 없음"
        later_tags = p_here[p_here.index(carried_tag) + 1:]
        if st_tag not in later_tags:
            return False, f"부모 STOPPED.txt 단계 {st_tag} 가 승계 단계 {carried_tag} 이후 알려진 후속 단계({later_tags})가 아니다"
    tail_st = ln[m.end():]
    rc_toks = list(re.finditer(r"(?<![A-Za-z0-9_])rc\s*=", tail_st, flags=re.I))
    if len(rc_toks) > 1:
        return False, f"부모 STOPPED.txt 복수 rc= 충돌 ({ln[:60]})"
    if len(rc_toks) == 1:
        rpos = rc_toks[0].start()
        m_rc = re.match(r"rc=(\d+)(?=$|[\s)])", tail_st[rpos:]) if (rpos == 0 or tail_st[rpos - 1].isspace()) else None
        if not m_rc:
            return False, f"부모 STOPPED.txt rc 형식 오류 ({tail_st[rpos:].strip()[:40]})"
        st_rc = int(m_rc.group(1))
        if st_rc <= 0:
            return False, f"부모 STOPPED.txt 명시 rc={st_rc} ≤ 0 (실패 중단 아님)"
        pdone_p = os.path.join(parent_dir, "done.txt")
        if os.path.exists(pdone_p):
            try:
                pdrc, pdwhy = _parse_done(open(pdone_p, encoding="utf-8", errors="replace").read())
            except OSError:
                pdrc, pdwhy = None, "읽기 실패"
            if pdrc is None or pdrc <= 0 or pdrc != st_rc:
                return False, f"부모 STOPPED.txt rc={st_rc} ≠ done.txt RC={pdrc} ({pdwhy or '불일치'})"
        pc_p = os.path.join(parent_dir, st_tag + ".postcheck")
        if os.path.exists(pc_p):
            try:
                pc_lines = [x.strip() for x in open(pc_p, encoding="utf-8", errors="replace").read().splitlines() if x.strip()]
                pc_rcs = [x.split("=", 1)[1].strip() for x in pc_lines if x.startswith("RC=")]
                if len(pc_rcs) != 1 or not re.fullmatch(r"\d+", pc_rcs[0]) or int(pc_rcs[0]) != st_rc:
                    return False, f"부모 STOPPED.txt rc={st_rc} ≠ {st_tag}.postcheck RC={pc_rcs}"
            except OSError:
                return False, f"부모 {st_tag}.postcheck 읽기 실패"
    if os.path.exists(os.path.join(parent_dir, st_tag + ".receipt")):
        return False, f"부모 STOPPED.txt 단계 {st_tag} 에 성공 영수증(.receipt)이 함께 존재 (모순)"
    if isinstance(child_man, dict) and isinstance(child_man.get("states"), list):
        rerun_tags = {s["rerun_of"]["tag"] for s in child_man["states"]
                      if isinstance(s, dict) and isinstance(s.get("rerun_of"), dict)
                      and isinstance(s["rerun_of"].get("tag"), str)}
        if rerun_tags and st_tag not in rerun_tags:
            return False, f"부모 STOPPED.txt 단계 {st_tag} ≠ 재시도 대상 실패 단계({sorted(rerun_tags)})"
    return True, None


def _verify_legacy_carried_step(ct, cdir, cin, cout, proof_path, pp_sha=None, man=None):
    """재시도 승계 단계의 구 러너 부모 독립 검증 (FO P0-2):
    부모 잡(402147 gbrlx010) · 원봉인(승인 010_0.25 SHA256SUMS + 정본 PSEUDO_SHA256) ·
    승계 단계의 chain.log 완주 및 별도 성공 증명(부모 전체 실패 시 carried_step_success[ct] 필수) + 출력 해시 동시 검증."""
    if not proof_path or not os.path.exists(proof_path):
        return False, "legacy_proof 파일 없음"
    if os.path.exists(os.path.join(cdir, "r0_probe.txt")):
        return False, "부모 탐침 폴더 거부"
    try:
        lpr = json.loads(open(proof_path, encoding="utf-8").read(), object_pairs_hook=_no_dup_pairs)
    except Exception as e:  # noqa: BLE001
        return False, f"legacy_proof JSON 파싱 실패 ({e})"
    if not isinstance(lpr, dict):
        return False, "legacy_proof 꼴 오류"
    co_map = lpr.get("carried_outputs_sha256")
    if not isinstance(co_map, dict):
        return False, "legacy_proof carried_outputs_sha256 형식 오류 (JSON 객체 아님)"
    cman_p = os.path.join(cdir, "manifest.json")
    csums_p = os.path.join(cdir, "SHA256SUMS")
    if not os.path.exists(cman_p) or not os.path.exists(csums_p):
        return False, "부모 manifest/SHA256SUMS 없음"
    try:
        cman = json.loads(open(cman_p, encoding="utf-8").read(), object_pairs_hook=_no_dup_pairs)
    except (OSError, ValueError):
        return False, "부모 manifest 손상"
    if not isinstance(cman, dict) or cman.get("mode") != "relax" or str(cman.get("name") or "") != LEGACY_010_FACE_NAME:
        return False, f"부모 폴더가 구 러너 승인 대상({LEGACY_010_FACE_NAME})이 아니다"
    if not _check_sums(cdir, man=cman)["pass"] or _sha_file(csums_p) != APPROVED_STAGE2_010_SUMS_SHA256:
        return False, "부모 SHA256SUMS 가 승인된 010_0.25 검수본 지문과 불일치"
    cpp = os.path.join(cdir, "PSEUDO_SHA256")
    ok_cpp, why_cpp = _check_pseudo_file(cpp, exact_canonical=True)
    if not ok_cpp:
        return False, f"부모 {why_cpp}"
    if pp_sha is not None and _sha_file(cpp) != pp_sha:
        return False, "부모 PSEUDO_SHA256 이 현재 폴더와 불일치"
    jid = str(lpr.get("job_id") or "").strip()
    jname = str(lpr.get("job_name") or "").strip()
    if jid != LEGACY_010_JOB_ID or jname != LEGACY_010_JOB_NAME:
        return False, f"부모 잡 신원 불일치 ({jid}|{jname} ≠ {LEGACY_010_JOB_ID}|{LEGACY_010_JOB_NAME})"
    srows = [ln.strip() for ln in str(lpr.get("sacct_line") or "").splitlines() if ln.strip()]
    parent_rows, sub_failed = [], False
    for row in srows:
        cols = [c.strip() for c in row.split("|")]
        if len(cols) < 4:
            return False, "부모 sacct_line 형식 오류"
        if cols[0].lower() == "jobid":
            continue
        r_id, r_name, r_state, r_exit = cols[0], cols[1], cols[2], cols[3]
        if r_id == jid:
            parent_rows.append((r_id, r_name, r_state, r_exit))
        elif r_id.startswith(jid + ".") and (r_state != "COMPLETED" or r_exit != "0:0"):
            sub_failed = True
    if len(parent_rows) != 1 or parent_rows[0][1] != LEGACY_010_JOB_NAME:
        return False, "부모 sacct_line 정확 부모 행 불일치"
    _, _, p_state, p_exit = parent_rows[0]
    exp_sums = lpr.get("parent_inputs_sha256_file_sha256") or lpr.get("inputs_sha256_file_sha256")
    exp_pp = lpr.get("parent_pseudo_sha256") or lpr.get("pseudo_sha256")
    exp_cl = lpr.get("parent_chain_log_sha256") or lpr.get("chain_log_sha256")
    exp_done = lpr.get("parent_done_sha256") or lpr.get("done_sha256")
    cl_p, done_p = os.path.join(cdir, "chain.log"), os.path.join(cdir, "done.txt")
    if (exp_sums != _sha_file(csums_p) or exp_pp != _sha_file(cpp)
            or not os.path.exists(cl_p) or exp_cl != _sha_file(cl_p)
            or not os.path.exists(done_p) or exp_done != _sha_file(done_p)):
        return False, "부모 원봉인/chain.log/done.txt/PP sha256 불일치"
    cl_lines = open(cl_p, encoding="utf-8", errors="replace").read().splitlines()
    if any("탐침" in ln for ln in cl_lines):
        return False, "부모 chain.log 에 탐침 기록 포함"
    ok_cl, why_cl = _verify_chain_log_steps(cl_lines, [ct])
    if not ok_cl:
        return False, f"부모 {why_cl}"
    if os.path.exists(os.path.join(cdir, ct + ".tainted")) or os.path.exists(os.path.join(cdir, "pseudo_local.tainted")):
        return False, f"부모 오염 이력 표지 존재 ({ct})"
    ok_cpl, why_cpl = _check_pseudo_local_dir(cdir)
    if not ok_cpl:
        return False, f"부모 pseudo_local 오염/권한 오류 ({why_cpl})"
    if man is not None:
        rof = (man.get("rerun") or {}).get("of") or {}
        if rof.get("manifest_sha256") and _sha_file(cman_p) != rof["manifest_sha256"]:
            return False, "부모 manifest.json 이 rerun.of.manifest_sha256 와 불일치"
    r0_p = _r0_state(cdir, cman)
    if r0_p.get("pass") is not True:
        return False, f"부모 R0 메모리 게이트 미통과 ({r0_p.get('note') or r0_p.get('result')})"
    if not os.path.exists(cin) or not os.path.exists(cout):
        return False, f"승계 {ct} 입출력 없음"
    cout_sha, cin_sha = _sha_file(cout), _sha_file(cin)
    co_map = lpr.get("carried_outputs_sha256")
    if not isinstance(co_map, dict) or co_map.get(ct) != cout_sha:
        return False, f"승계 {ct}.out sha256 불일치 또는 carried_outputs_sha256 형식 오류"
    stop_p = os.path.join(cdir, "STOPPED.txt")
    if os.path.exists(stop_p):
        ok_st, why_st = _verify_parent_stopped(stop_p, ct, cdir, cman, child_man=man)
        if not ok_st:
            return False, why_st
    drc, why_done = _parse_done(open(done_p, encoding="utf-8", errors="replace").read())
    if drc is None:
        return False, f"부모 done.txt 형식 오류/충돌 ({why_done})"
    parent_all_ok = (p_state == "COMPLETED" and p_exit == "0:0" and not sub_failed
                     and drc == 0 and not os.path.exists(stop_p))
    if not parent_all_ok:
        cs_map = lpr.get("carried_step_success")
        cs_rec = cs_map.get(ct) if isinstance(cs_map, dict) else None
        if not isinstance(cs_rec, dict):
            return False, f"부모 잡 미완/실패({p_state} {p_exit}) — 승계 단계 {ct} 별도 성공 증명(carried_step_success) 없음"
        step_rc = cs_rec.get("step_rc")
        if (isinstance(step_rc, bool) or step_rc != 0
                or str(cs_rec.get("job_id") or "").strip() != LEGACY_010_JOB_ID
                or str(cs_rec.get("job_name") or "").strip() != LEGACY_010_JOB_NAME
                or cs_rec.get("in_sha256") != cin_sha
                or cs_rec.get("out_sha256") != cout_sha
                or cs_rec.get("parent_inputs_sha256_file_sha256") != APPROVED_STAGE2_010_SUMS_SHA256
                or cs_rec.get("parent_chain_log_sha256") != _sha_file(cl_p)
                or cs_rec.get("parent_pseudo_sha256") != _sha_file(cpp)
                or cs_rec.get("parent_done_sha256") != _sha_file(done_p)):
            return False, f"승계 단계 {ct} 별도 성공 증명(carried_step_success) 항목 불일치"
    return True, None


def _verify_legacy_proof(dirpath, here_tags, proof_path, carried_checks=(), man=None):
    """구 러너(영수증 도입 전 · 402147 gbrlx010 전용) 용 명시적 독립 검증 (--legacy_proof JSON · FL P0-1 · FO P0-2):
    정확한 010_0.25 이름 + 승인된 SHA256SUMS 핀 + 단일 부모 sacct 행 정확 일치(JobID=402147 · JobName=gbrlx010 · State=COMPLETED · ExitCode=0:0) +
    본 계산 chain.log (탐침 로그 · 역순 · 중첩 거부) + done.txt RC=0 + STOPPED.txt 없음 +
    정본 PSEUDO_SHA256 및 모든 here 단계 .out 의 현재 디스크 SHA-256 일치 필수."""
    if not os.path.exists(proof_path):
        return False, "legacy_proof 파일 없음"
    if os.path.exists(os.path.join(dirpath, "r0_probe.txt")):
        return False, "legacy_proof 탐침 폴더(r0_probe.txt) 거부"
    try:
        pr = json.loads(open(proof_path, encoding="utf-8").read(), object_pairs_hook=_no_dup_pairs)
    except Exception as e:  # noqa: BLE001
        return False, f"legacy_proof JSON 파싱 실패 ({e})"
    if not isinstance(pr, dict):
        return False, "legacy_proof 꼴 오류 (JSON 객체 아님)"
    if man is None:
        return False, "legacy_proof 검증에는 manifest 가 필요하다"
    mname = str(man.get("name") or "")
    if mname != LEGACY_010_FACE_NAME:
        return False, f"legacy_proof 는 구 러너 {LEGACY_010_FACE_NAME} 전용 — {mname} 은 단계별 영수증 필수"
    sums_p = os.path.join(dirpath, "SHA256SUMS")
    if not os.path.exists(sums_p) or _sha_file(sums_p) != APPROVED_STAGE2_010_SUMS_SHA256:
        return False, "legacy_proof 010_0.25 SHA256SUMS 가 승인된 검수본 지문과 불일치"
    jid = str(pr.get("job_id") or "").strip()
    if not jid or not re.fullmatch(r"\d+", jid) or jid != LEGACY_010_JOB_ID:
        return False, f"legacy_proof job_id 오류/미승인 ({jid} ≠ {LEGACY_010_JOB_ID})"
    if "job_name" in pr and str(pr.get("job_name") or "").strip() != LEGACY_010_JOB_NAME:
        return False, f"legacy_proof job_name ≠ {LEGACY_010_JOB_NAME}"
    if str(pr.get("sacct_state") or "").strip() != "COMPLETED":
        return False, f"legacy_proof sacct_state ≠ COMPLETED ({pr.get('sacct_state')})"
    if str(pr.get("sacct_exit_code") or "").strip() != "0:0":
        return False, f"legacy_proof sacct_exit_code ≠ 0:0 ({pr.get('sacct_exit_code')})"
    sline = str(pr.get("sacct_line") or "")
    srows = [ln.strip() for ln in sline.splitlines() if ln.strip()]
    parent_rows = []
    for row in srows:
        cols = [c.strip() for c in row.split("|")]
        if len(cols) < 4:
            return False, f"legacy_proof sacct_line 열 형식 오류 ({row[:80]})"
        if cols[0].lower() == "jobid":
            continue
        r_id, r_name, r_state, r_exit = cols[0], cols[1], cols[2], cols[3]
        if r_id == jid:
            parent_rows.append((r_id, r_name, r_state, r_exit))
        elif r_id.startswith(jid + "."):
            if r_state != "COMPLETED" or r_exit != "0:0":
                return False, f"legacy_proof sacct 하위 단계 실패 ({r_id} {r_state} {r_exit})"
    if len(parent_rows) != 1:
        return False, f"legacy_proof sacct_line 정확 부모 행({jid}) 수 {len(parent_rows)} ≠ 1"
    _, r_name, r_state, r_exit = parent_rows[0]
    if r_name != LEGACY_010_JOB_NAME or r_state != "COMPLETED" or r_exit != "0:0":
        return False, f"legacy_proof sacct 부모 행 불일치 ({jid}|{r_name}|{r_state}|{r_exit})"
    for fname, key in (("SHA256SUMS", "inputs_sha256_file_sha256"),
                       ("done.txt", "done_sha256"),
                       ("chain.log", "chain_log_sha256")):
        fp = os.path.join(dirpath, fname)
        if not os.path.exists(fp):
            return False, f"legacy_proof 검증 대상 {fname} 없음"
        if _sha_file(fp) != pr.get(key):
            return False, f"legacy_proof {fname} sha256 불일치"
    cl_lines = open(os.path.join(dirpath, "chain.log"), encoding="utf-8", errors="replace").read().splitlines()
    if any("탐침" in ln for ln in cl_lines):
        return False, "legacy_proof chain.log 에 탐침 기록 포함 — 본 계산 완주 로그 아님"
    ok_cl, why_cl = _verify_chain_log_steps(cl_lines, here_tags)
    if not ok_cl:
        return False, why_cl
    outs = pr.get("outputs_sha256")
    if not isinstance(outs, dict) or set(outs.keys()) != set(here_tags):
        return False, "legacy_proof outputs_sha256 단계 집합 불일치"
    for t in here_tags:
        op = os.path.join(dirpath, t + ".out")
        if not os.path.exists(op) or _sha_file(op) != outs[t]:
            return False, f"legacy_proof {t}.out sha256 불일치"
    pp_path = os.path.join(dirpath, "PSEUDO_SHA256")
    ok_pp, why_pp = _check_pseudo_file(pp_path, exact_canonical=True)
    if not ok_pp:
        return False, f"legacy_proof {why_pp}"
    if not os.path.exists(pp_path) or _sha_file(pp_path) != pr.get("pseudo_sha256"):
        return False, "legacy_proof PSEUDO_SHA256 sha256 불일치/누락"
    if carried_checks:
        pp_cur = _sha_file(pp_path)
        for ct, cdir, cin, cout in carried_checks:
            ok_c, why_c = _verify_legacy_carried_step(ct, cdir, cin, cout, proof_path, pp_sha=pp_cur, man=man)
            if not ok_c:
                return False, f"legacy_proof carried {ct}: {why_c}"
    return True, f"구 러너 독립 검증 통과 (job {jid} · {r_name} · sacct COMPLETED 0:0 · 본 계산 chain.log · 출력/PP SHA 일치)"


def _check_runner_status(dirpath, here_tags, legacy_proof=None, carried_checks=(), man=None, expected_pp_sha=None):
    """실행기 완료 · 영수증 무결성 검증 (P0-1 · FL P1-5):
    - STOPPED.txt 존재 또는 done.txt 없음/중복키/RC≠0 → pass=False (공식 DEM 차단)
    - here 단계별 <tag>.receipt (중복키 금지 · 6키 필수 · RC=0 · IN/OUT/PP/RUNTIME SHA-256 · 정본 PP 지문) 대조
    - 모든 here 영수증이 전무한 구 러너 자료: --legacy_proof 미지정 시 pass=None (진단 전용 · DEM 차단),
      지정 시 _verify_legacy_proof 통과일 때만 pass=True."""
    out = {"pass": False, "mode": None, "done_rc": None, "stopped": False, "receipts": {}, "bad": []}
    tainted = sorted(fn for fn in (os.listdir(dirpath) if os.path.isdir(dirpath) else ()) if fn.endswith(".tainted"))
    if tainted:
        out["mode"] = "tainted"
        out["note"] = f"PP/입력 변조 이력 표지 존재 ({', '.join(tainted)}) — 재개/인계 불가"
        return out
    stop_p = os.path.join(dirpath, "STOPPED.txt")
    if os.path.exists(stop_p):
        out["stopped"] = True
        out["mode"] = "stopped"
        out["note"] = f"STOPPED.txt 존재 ({open(stop_p, encoding='utf-8', errors='replace').readline().strip()[:120]}) — 실행기 중단/실패"
        return out
    done_p = os.path.join(dirpath, "done.txt")
    if not os.path.exists(done_p):
        out["mode"] = "no_done"
        out["note"] = "done.txt 없음 — 실행기 완료 기록 없음"
        return out
    done_txt = open(done_p, encoding="utf-8", errors="replace").read()
    drc, why_done = _parse_done(done_txt)
    if drc is None:
        out["mode"] = "bad_done"
        out["note"] = why_done
        return out
    out["done_rc"] = drc
    if drc != 0:
        out["mode"] = "nonzero_rc"
        out["note"] = f"done.txt RC={drc} ≠ 0 — 실행기 비정상 종료 (DEM 입력 불가)"
        return out
    pp_path = os.path.join(dirpath, "PSEUDO_SHA256")
    pp_sha = _sha_file(pp_path) if os.path.exists(pp_path) else None
    present_rcp = [t for t in here_tags if os.path.exists(os.path.join(dirpath, t + ".receipt"))]
    hand = sorted(fn for fn in os.listdir(dirpath) if fn.endswith((".receipt", ".postcheck"))) if _legacy_mode(dirpath) else []
    if hand:   # 2026-12-16 리뷰 GL R8 — 구 러너 회수 폴더의 영수증 · 사후 검사는 손으로 만든 것 (옛 실행기는 안 쓴다 · --legacy_proof 와 상관없이)
        out["mode"] = "legacy_hand_receipt"
        out["receipts"] = {fn.rsplit(".", 1)[0]: "legacy_hand_receipt" for fn in hand}
        out["bad"] = [f"{fn}:구러너폴더영수증(손으로만든증명거부)" for fn in hand]
        out["note"] = (f"구 러너 회수 폴더 ({LEGACY_COLLECT_FILE} · {LEGACY_PROOF_FILE}) 의 {', '.join(hand)} — 옛 실행기는 영수증 · 사후 검사를 쓰지 않는다 "
                       "(손으로 만든 증명 거부 · --legacy_proof 와 상관없이)")
        return out
    if here_tags and not present_rcp:
        if legacy_proof and _runner_records(dirpath):   # 2026-12-17 리뷰 GM P2-e — 영수증 · 사후 검사가 하나라도 있는 폴더는 손 증명 (--legacy_proof) 길로 안 받는다
            rr = _runner_records(dirpath)
            out["mode"] = "legacy_hand_receipt"
            out["receipts"] = {fn.rsplit(".", 1)[0]: "legacy_hand_receipt" for fn in rr}
            out["bad"] = [f"{fn}:실행기기록있음(손증명거부)" for fn in rr]
            out["note"] = (f"{', '.join(rr)} 이 있는 폴더 — 손 증명 (--legacy_proof) 은 영수증 · 사후 검사가 하나도 없는 옛 실행기 폴더만 받는다 "
                           "(리뷰 GM P2-e)")
            return out
        if legacy_proof:
            ok_l, why_l = _verify_legacy_proof(dirpath, here_tags, legacy_proof, carried_checks=carried_checks, man=man)
            out["pass"] = ok_l
            out["mode"] = "legacy_proof" if ok_l else "legacy_proof_failed"
            out["legacy_proof"] = _rel(legacy_proof)
            out["note"] = why_l
            return out
        out["pass"] = None
        out["mode"] = "missing_receipt_legacy"
        out["missing"] = list(here_tags)
        out["note"] = "단계별 영수증(<tag>.receipt) 없음 — 진단 판독 전용 (DEM 입력 불가 · 구 러너 자료는 --legacy_proof 로 독립 검증)"
        return out
    ok_pp, why_pp = _check_pseudo_file(pp_path)
    if not ok_pp:
        out["mode"] = "bad_pseudo"
        out["note"] = why_pp
        return out
    if expected_pp_sha is not None and pp_sha != expected_pp_sha:
        out["mode"] = "pseudo_mismatch_main"
        out["note"] = "PSEUDO_SHA256 이 본 이완 폴더의 PSEUDO_SHA256 과 다르다"
        return out
    bad = []
    for t in here_tags:
        rp = os.path.join(dirpath, t + ".receipt")
        ip = os.path.join(dirpath, t + ".in")
        op = os.path.join(dirpath, t + ".out")
        rcp = _parse_receipt(rp)
        if rcp is None:
            out["receipts"][t] = "missing"
            bad.append(f"{t}:영수증없음")
            continue
        if "_error" in rcp:
            out["receipts"][t] = rcp["_error"]
            bad.append(f"{t}({rcp['_error']})")
            continue
        reasons = []
        if rcp.get("STEP") != t:
            reasons.append("STEP불일치")
        if rcp.get("RC") != "0":
            reasons.append(f"RC={rcp.get('RC')}")
        if not os.path.exists(ip) or rcp.get("IN_SHA256") != _sha_file(ip):
            reasons.append("IN_SHA256불일치")
        if not os.path.exists(op) or rcp.get("OUT_SHA256") != _sha_file(op):
            reasons.extend(_out_reasons(dirpath, t + ".receipt", op, rcp.get("OUT_SHA256")))
        reasons.extend(_pp_source_reasons(op, dirpath, ip))
        if pp_sha is None or rcp.get("PP_SHA256") != pp_sha:
            reasons.append("PP_SHA256불일치")
        if rcp.get("RUNTIME_SHA256") != RUNTIME_LIB_SHA256:
            reasons.append("RUNTIME_SHA256불일치")
        if reasons:
            out["receipts"][t] = ",".join(reasons)
            bad.append(f"{t}({','.join(reasons)})")
        else:
            out["receipts"][t] = "ok"
    for ct, cdir, cin, cout in carried_checks:
        if os.path.exists(os.path.join(cdir, ct + ".tainted")) or os.path.exists(os.path.join(cdir, "pseudo_local.tainted")):
            out["receipts"][f"carried:{ct}"] = "tainted"
            bad.append(f"carried:{ct}:오염이력")
            continue
        lg = _legacy_parent_carried(ct, cdir, cin, cout, pp_sha, man, legacy_proof)
        if lg is not None:
            out["receipts"][f"carried:{ct}"] = lg[0]
            bad.extend(lg[1])
            continue
        rp = os.path.join(cdir, ct + ".receipt")
        if not os.path.exists(rp):
            if legacy_proof and os.path.exists(legacy_proof) and _runner_records(cdir):   # 2026-12-17 리뷰 GM P2-e — 부모에 어느 단계든 영수증 · 사후 검사
                out["receipts"][f"carried:{ct}"] = "legacy_hand_receipt"
                bad.append(f"carried:{ct}:부모실행기기록있음(손증명거부)")
                continue
            if legacy_proof and os.path.exists(legacy_proof):
                ok_c, why_c = _verify_legacy_carried_step(ct, cdir, cin, cout, legacy_proof, pp_sha=pp_sha, man=man)
                if ok_c and man is not None:
                    rof_l = (man.get("rerun") or {}).get("of") or {}
                    cman_lp = os.path.join(cdir, "manifest.json")
                    if rof_l.get("manifest_sha256") and (not os.path.exists(cman_lp) or _sha_file(cman_lp) != rof_l["manifest_sha256"]):
                        ok_c, why_c = False, "부모 manifest.json 이 rerun.of.manifest_sha256 와 불일치"
                if ok_c:
                    out["receipts"][f"carried:{ct}"] = "legacy_ok"
                    continue
                out["receipts"][f"carried:{ct}"] = f"legacy_failed({why_c})"
                bad.append(f"carried:{ct}:구러너증명실패")
                continue
            out["receipts"][f"carried:{ct}"] = "missing"
            bad.append(f"carried:{ct}:영수증없음")
            continue
        rcp = _parse_receipt(rp)
        if "_error" in rcp:
            out["receipts"][f"carried:{ct}"] = rcp["_error"]
            bad.append(f"carried:{ct}({rcp['_error']})")
            continue
        cpp = os.path.join(cdir, "PSEUDO_SHA256")
        ok_cpp, why_cpp = _check_pseudo_file(cpp)
        cpp_sha = _sha_file(cpp) if os.path.exists(cpp) else None
        reasons = []
        if os.path.exists(os.path.join(cdir, "r0_probe.txt")):
            reasons.append("부모탐침폴더")
        c_done_p = os.path.join(cdir, "done.txt")
        if not os.path.exists(c_done_p):
            reasons.append("부모done없음")
        else:
            cdrc, _ = _parse_done(open(c_done_p, encoding="utf-8", errors="replace").read())
            if cdrc is None:
                reasons.append("부모done형식오류")
        ok_cpl_r, why_cpl_r = _check_pseudo_local_dir(cdir)
        if not ok_cpl_r:
            reasons.append(f"부모pseudo_local오염({why_cpl_r})")
        cman_p = os.path.join(cdir, "manifest.json")
        cman_r = None
        if not os.path.exists(cman_p):
            reasons.append("부모manifest없음")
        else:
            try:
                cman_r = json.loads(open(cman_p, encoding="utf-8").read(), object_pairs_hook=_no_dup_pairs)
            except (OSError, ValueError):
                cman_r = None
            if not isinstance(cman_r, dict) or cman_r.get("mode") != "relax":
                reasons.append("부모manifest손상")
                cman_r = None
            else:
                if not _check_sums(cdir, man=cman_r)["pass"]:
                    reasons.append("부모봉인불일치")
                if man is not None:
                    if cman_r.get("name") != man.get("name"):
                        reasons.append("부모이름불일치")
                    rof = (man.get("rerun") or {}).get("of") or {}
                    if rof.get("manifest_sha256"):
                        if not rof.get("dir") or os.path.normpath(_rel(cdir)) == os.path.normpath(rof["dir"]):
                            if _sha_file(cman_p) != rof["manifest_sha256"]:
                                reasons.append("부모manifest재봉인")
                r0_pr = _r0_state(cdir, cman_r)
                if r0_pr.get("pass") is not True:
                    reasons.append("부모R0미통과")
        c_stop_p = os.path.join(cdir, "STOPPED.txt")
        if os.path.exists(c_stop_p):
            ok_st_r, why_st_r = _verify_parent_stopped(c_stop_p, ct, cdir, cman_r, child_man=man)
            if not ok_st_r:
                reasons.append(f"부모STOP승계단계({why_st_r})")
        if not ok_cpp:
            reasons.append(f"PP정본불일치({why_cpp})")
        if rcp.get("STEP") != ct:
            reasons.append("STEP불일치")
        if rcp.get("RC") != "0":
            reasons.append(f"RC={rcp.get('RC')}")
        if not os.path.exists(cin) or rcp.get("IN_SHA256") != _sha_file(cin):
            reasons.append("IN_SHA256불일치")
        if not os.path.exists(cout) or rcp.get("OUT_SHA256") != _sha_file(cout):
            reasons.extend(_out_reasons(cdir, ct + ".receipt", cout, rcp.get("OUT_SHA256")))
        reasons.extend(_pp_source_reasons(cout, cdir, cin))
        if cpp_sha is None or rcp.get("PP_SHA256") != cpp_sha or (pp_sha is not None and cpp_sha != pp_sha):
            reasons.append("PP_SHA256불일치")
        if rcp.get("RUNTIME_SHA256") != RUNTIME_LIB_SHA256:
            reasons.append("RUNTIME_SHA256불일치")
        if reasons:
            out["receipts"][f"carried:{ct}"] = ",".join(reasons)
            bad.append(f"carried:{ct}({','.join(reasons)})")
        else:
            out["receipts"][f"carried:{ct}"] = "ok"
    out["bad"] = bad
    out["pass"] = not bad
    out["mode"] = "receipt" if not bad else "receipt_failed"
    if bad:
        out["note"] = f"단계 영수증 불일치/누락: {' · '.join(bad)}"
    else:
        out["note"] = "done.txt RC=0 · STOPPED.txt 없음 · 모든 단계 영수증(RC=0 · IN/OUT/PP/RUNTIME SHA-256) 일치"
    return out


def _second_rerun(dirpath, man):
    """두 번째 다시 돌리기 (010 열린 이완 하나 · 카드 개정 7) 폴더의 출처 — 저장소의 r1 회수본에서 gb_relax_rerun2.py 로 입력 · manifest · R0 · 봉인 · PP 목록 ·
    STATE.txt 를 다시 만들어 글자까지 같은지 · 결정이 active 인지 · r1 이 열린 이완 SCF 미수렴 하나로 멈췄는지 (게이트 · STOP · 사후 검사 · 원본 출력 지문) ·
    출력이 그 자리의 구조 · 전하밀도 · BFGS 이력을 이어받았는지. → {pass · note · man1 (r1 manifest) · first (r1 이 대조한 첫 SCF) · tag}
    ⛔ 못 하는 것: 대기하는 동안 이어받기 자리의 파일이 바뀌었는지 (STATE.txt 는 만들 때의 기록이고 돈 뒤에는 QE 가 덮어쓴다 — 시작 좌표는 입력과 따로 대조된다) ·
      .bfgs 의 숫자 (출력에 BFGS 머리가 없고 스텝 번호가 1 부터인 것으로만 안다) · 이어받은 전하밀도의 값."""
    out = {"pass": False, "note": None, "man1": None, "first": None, "tag": None}
    try:
        import gb_relax_rerun2 as r2
    except ImportError as e:
        return dict(out, note=f"gb_relax_rerun2.py 를 못 읽는다 ({e})")
    T, O, d1 = r2.TAG_NEW, r2.TAG_OLD, os.path.join(_repo_root(), r2.R1_REPO_DIR)
    rd = lambda *a: open(os.path.join(*a), encoding="utf-8", newline="").read()   # noqa: E731
    try:
        led = json.loads(rd(_repo_root(), "db", "governance", "decisions.json"))["decisions"]
        if [d.get("decision_state") for d in led if d.get("id") == r2.DECISION] != ["active"]:
            raise ValueError(f"결정 {r2.DECISION} 이 active 하나가 아니다")
        man1 = json.loads(rd(d1, "manifest.json"), object_pairs_hook=_no_dup_pairs)
        out.update(man1=man1, tag=T)
        rep1, first1 = read_relax(d1, with_first=True)
        g1 = rep1["gates"]
        stops = {k for k, v in g1.items() if v.get("pass") is False}
        need = [k for k in SECOND_R1_PASS + (f"first_scf_from_{O}",) if (g1.get(k) or {}).get("pass") is not True]
        if not stops <= SECOND_R1_STOPS or "R1_converged_open" not in stops or need:
            raise ValueError(f"r1 판독이 '열린 이완 SCF 미수렴' 하나로 걸린 꼴이 아니다 (걸림 {sorted(stops)} · 통과 못 한 전제 {need})")
        ok, why = _verify_parent_stopped(os.path.join(d1, "STOPPED.txt"), None, d1, man1, child_man=man, failed_tag=O)
        if ok:
            ok, why = _verify_step_postcheck(d1, O, os.path.join(d1, O + ".in"), os.path.join(d1, O + ".out"), done_rc=4,
                                             expected_pp_sha=_sha_file(os.path.join(dirpath, "PSEUDO_SHA256")))
        if not ok:
            raise ValueError(f"r1 실패 단계 기록 불일치 ({why})")
        src = r2.read_r1(d1)
        src["out_sha"] = re.search(r"(?m)^OUT_SHA256=([0-9a-f]{64})$", rd(d1, O + ".postcheck")).group(1)   # ibb 원본의 지문 (위에서 가린 회수본과 이었다)
        rs = [s for s in man["states"] if s["tag"] == T][0]["restart"]
        rho, sh = rs["files"][1]["name"].rsplit("/", 1)[-1], [f["sha256"] for f in rs["files"]] + [rs["files"][2]["from_sha256"]]
        if rho not in ("charge-density.dat", "charge-density.hdf5") or len(sh) != 4 or not all(re.fullmatch(r"[0-9a-f]{64}", h) for h in sh):
            raise ValueError("이어받은 파일 기록이 셋 (구조 · 전하밀도 · BFGS 이력) 의 꼴이 아니다")
        ci, cb = src["file_scf_iter"], src["file_bfgs_iter"]
        st = {"bfgs": {"ints": {"scf_iter": ci, "bfgs_iter": cb}}, "bfgs_structure": src["n_scf"] if src["accepted"] else rs["bfgs_previous_structure"]}
        files = [{"name": f"{T}.save/{n}", "sha256": h, "from": f"tmp_{O}/{O}.save/{n}", "changed": None} for n, h in (("data-file-schema.xml", sh[0]), (rho, sh[1]))]
        files.append({"name": f"{T}.bfgs", "sha256": sh[2], "from": f"tmp_{O}/{O}.bfgs", "from_sha256": sh[3], "changed": f"두 줄 — scf_iter {ci} → 0 · bfgs_iter {cb} → 1"})
        texts = r2.build_texts(d1, src, st, files)
        texts["STATE.txt"] = r2.state_txt({"st": st, "src": src, "texts": texts, "files": files})
        bad = [fn for fn, x in texts.items() if not os.path.isfile(os.path.join(dirpath, fn)) or rd(dirpath, fn) != x]
        if bad:
            raise ValueError(f"r1 회수본에서 다시 만든 것과 다르다 ({', '.join(bad)})")
        op = os.path.join(dirpath, T + ".out")
        if os.path.isfile(op):
            x, sv = open(op, encoding="utf-8", errors="replace").read(), f"../{r2.STATE_NAME}/{T}.save/"
            for head, path in (("Atomic positions and unit cell read from directory:", sv), ("The initial density is read from file :", sv + "charge-density")):
                if re.findall(re.escape(head) + r"[ \t]*\r?\n[ \t]*(\S+)", x) != [path]:
                    raise ValueError(f"출력에 '{head} {path}' 가 한 번 있지 않다 — 이어받은 계산이 아니다")
            if re.search(r"(?m)^[ \t]*BFGS Geometry Optimization", x) or re.findall(r"(?m)^ {5}number of bfgs steps +=[ \t]*(\d+)", x)[:1] not in ([], ["1"]):
                raise ValueError("출력이 BFGS 이력을 이어받은 꼴이 아니다 (BFGS 머리가 있거나 첫 스텝 번호 ≠ 1)")
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError, r2.Stop) as e:
        return dict(out, note=f"두 번째 다시 돌리기 출처 대조 실패 — {e}")
    return dict(out, **{"pass": True}, first=first1[O],
                note=f"{r2.R1_REPO_DIR} 회수본에서 다시 만든 입력 · manifest · 봉인 · STATE.txt 와 글자까지 같고, r1 이 멈춘 구조 · 전하밀도 · BFGS 이력에서 이어 돌았다 ({r2.DECISION})")


def _cscan_branch_check(out_txt, in_txt, exp_cell, c_scale, ref_gb=None, gb_in_txt=None, tag=None, exp_in_sha=None):
    """c-scan 끝점의 '같은 구조 가지' 검증 (P0-3 · Q5):
    ① Begin/End final coordinates 완전성 (verified_carry final_only=True · nat · 원소 일치 · 유한 좌표)
    ② 끝 구조 PS₄ 결합 보존 (ps_bonds_check · 여는 면 가로지름 0 · P당 S 4개)
    ③ 끝 구조 열린 셀(c + OPEN_DELTA_A) 쌍극자 톱니 여유 (dip_region)
    ④ 기준 이완 gb_relax 대비 같은 구조 가지 (P–S 결합 그래프 동일 + z 아핀 스케일 기준 강체 평행이동 제거 후
       최대 원자 변위 ≤ CSCAN_BRANCH_MAX_DISP_A · RMSD ≤ CSCAN_BRANCH_RMSD_A)."""
    info = {"pass": False, "init_sites_ok": False, "final_coords_ok": False, "ps4_ok": False, "dip_region_ok": False,
            "ps_graph_preserved": None, "max_disp_A": None, "rmsd_A": None, "why": []}
    try:
        fin_rows, _ = verified_carry(out_txt, in_txt, final_only=True)
    except ValueError as e:
        info["why"].append(f"끝 좌표 누락/불완전 ({e})")
        return info
    info["final_coords_ok"] = True
    exp_rows = _input_rows(in_txt)
    hdr_c = _out_header(out_txt)
    init_s = hdr_c["init_sites"]
    out_init_ok = (
        init_s is not None
        and hdr_c["n_init_tables"] == 1
        and len(init_s) == len(exp_rows)
        and [e for e, _ in init_s] == [e for e, _ in exp_rows]
        and max(abs(a - b) for (_, p1), (_, p2) in zip(init_s, exp_rows) for a, b in zip(p1, p2)) <= CARRY_CELL_TOL_A
    )
    parent_in_ok = False
    if ref_gb is not None:
        ref_cell_p, ref_rows_p = ref_gb
        if ref_cell_p is not None and ref_rows_p and len(ref_rows_p) == len(exp_rows):
            exp_ref_cell = [list(ref_cell_p[0]), list(ref_cell_p[1]),
                            [ref_cell_p[2][0], ref_cell_p[2][1], ref_cell_p[2][2] * c_scale]]
            exp_ref_rows = [(e, [p[0], p[1], p[2] * c_scale]) for e, p in ref_rows_p]
            cell_in_ok = max(abs(x - y) for u, v in zip(exp_cell, exp_ref_cell) for x, y in zip(u, v)) <= 1e-5
            pos_in_ok = (
                [e for e, _ in exp_rows] == [e for e, _ in exp_ref_rows]
                and max(abs(a - b) for (_, p1), (_, p2) in zip(exp_rows, exp_ref_rows) for a, b in zip(p1, p2)) <= 1e-5
            )
            full_in_ok = True
            if exp_in_sha is not None:
                full_in_ok = isinstance(exp_in_sha, str) and sha256_text(in_txt) == exp_in_sha
            if full_in_ok and gb_in_txt is not None and tag is not None:
                try:
                    full_in_ok = (in_txt == _make_cscan_input(gb_in_txt, ref_rows_p, c_scale, tag))
                except ValueError:
                    full_in_ok = False
            parent_in_ok = cell_in_ok and pos_in_ok and full_in_ok
    info["parent_input_ok"] = parent_in_ok
    info["init_sites_ok"] = bool(out_init_ok and parent_in_ok)
    if not out_init_ok:
        info["why"].append("c-scan 출력 초기 원자 종/좌표(Cartesian axes)가 입력과 다르거나 누락됐다")
    if not parent_in_ok:
        info["why"].append("c-scan 입력의 셀/원소/좌표가 검증된 부모 입계 이완 끝 구조의 c축 변형과 다르다")
    try:
        info["ps4"] = ps_bonds_check(exp_cell, fin_rows)
        info["ps4_ok"] = True
    except ValueError as e:
        info["why"].append(f"PS₄ 결합 훼손 ({e})")
    exp_c = _norm(exp_cell[2])
    zs = [p[2] for _, p in fin_rows]
    z_shift = min(0.0, min(zs))
    try:
        info["dip_region"] = dip_region([z - z_shift for z in zs], exp_c + OPEN_DELTA_A)
        info["dip_region_ok"] = True
    except ValueError as e:
        info["why"].append(f"쌍극자 톱니 여유 위반 ({e})")
    if ref_gb is None:
        info["why"].append("기준 이완 gb_relax 끝 구조 없음 — 같은 구조 가지 확인 불가")
        return info
    ref_cell, ref_rows = ref_gb
    if not ref_rows or [e for e, _ in ref_rows] != [e for e, _ in fin_rows]:
        info["why"].append("기준 이완 gb_relax 끝 구조와 원소/원자 수 불일치")
        return info
    try:
        ps_bonds_check(ref_cell, ref_rows)
        g_ref = _ps_bond_graph(ref_cell, ref_rows)
        g_fin = _ps_bond_graph(exp_cell, fin_rows)
        same_graph = g_ref == g_fin
    except ValueError as e:
        same_graph = False
        info["why"].append(f"기준 이완 PS₄ 검사 실패 ({e})")
    info["ps_graph_preserved"] = same_graph
    if not same_graph:
        info["why"].append("P–S 결합 그래프 토폴로지 변경 (다른 구조 가지)")
    to_f = _frac_inplane(exp_cell)
    dvs = []
    for (_, p_ref), (_, p_fin) in zip(ref_rows, fin_rows):
        p_aff = [p_ref[0], p_ref[1], p_ref[2] * c_scale]
        fa, fb = to_f(p_aff), to_f(p_fin)
        _, dv = _min_image([fb[0] - fa[0], fb[1] - fa[1], fb[2] - fa[2]], exp_cell)
        dvs.append(dv)
    n_at = len(dvs)
    # 평균 · 제곱합 = math.fsum (2026-12-17 리뷰 GM P1-3 — 내장 sum 이면 같은 입력이 python 3.11 탈락 · 3.12 통과로 갈렸다 · 문턱은 그대로)
    mean_dv = [math.fsum(v[q] for v in dvs) / n_at for q in range(3)]
    ds = [_norm([v[q] - mean_dv[q] for q in range(3)]) for v in dvs]
    max_d = max(ds)
    rmsd_d = math.sqrt(math.fsum(d * d for d in ds) / n_at)
    info["max_disp_A"] = round(max_d, 6)
    info["rmsd_A"] = round(rmsd_d, 6)
    if max_d > CSCAN_BRANCH_MAX_DISP_A:
        info["why"].append(f"아핀 스케일 대비 최대 원자 변위 {max_d:.3f} Å > {CSCAN_BRANCH_MAX_DISP_A} Å (가지 이탈)")
    if rmsd_d > CSCAN_BRANCH_RMSD_A:
        info["why"].append(f"아핀 스케일 대비 RMSD {rmsd_d:.3f} Å > {CSCAN_BRANCH_RMSD_A} Å (가지 이탈)")
    info["pass"] = (
        info["init_sites_ok"] and info["final_coords_ok"] and info["ps4_ok"] and info["dip_region_ok"]
        and same_graph and max_d <= CSCAN_BRANCH_MAX_DISP_A and rmsd_d <= CSCAN_BRANCH_RMSD_A
    )
    return info


def _read_stress(stress_dir, gb_out_sha, man, main_pp_sha=None, ref_gb=None, gb_in_txt=None):
    """R4 stress SCF 판독 (θ 개정 1 B R4) → state: 통과 · 표지 (보정 > 0.01 → c 두 점) · 메모리로 죽음 (next = 'N = 4 로 한 번') ·
    stress SCF 못 넘음 (R1) · 걸림 (폴더 꼴 · 봉인 · 다른 이완 · 부모 끝 구조 불일치 · 출력 신원/셀/좌표 불일치 · 비유한/불일치 응력 · 영수증 실패). 아무것도 다시 내지 않는다."""
    G = man["gates"]
    dm, why = _derived_dir(stress_dir, "stress", gb_out_sha)
    if dm is None:
        return {"pass": False, "state": "걸림", "note": f"stress 폴더 — {why}"}
    tag = dm["states"][0]["tag"]
    ip = os.path.join(stress_dir, tag + ".in")
    op = os.path.join(stress_dir, tag + ".out")
    in_txt = open(ip, encoding="utf-8").read() if os.path.exists(ip) else ""
    stress_expect_forces = bool(_input_meta(in_txt).get("tprnfor")) if in_txt else True
    r = parse_relax_out(op, man["nat"], in_path=ip)
    ok, w = r1_check(r, "scf", strict_scf=False, expect_forces=stress_expect_forces)
    base = {"tag": tag, "dir": _rel(stress_dir)}
    if not ok:
        txt = "".join(open(p, errors="replace").read() for p in (op, os.path.join(stress_dir, tag + ".err")) if os.path.exists(p))
        if _OOM.search(txt):
            ng = _ngpu_of(stress_dir)
            st_code = "oom_n4" if ng == G["R4_retry_ngpu"] else "oom"
            _record_stress_failure(gb_out_sha, st_code, stress_dir, dm, ngpu=ng)
            nxt = (f"N = {G['R4_retry_ngpu']} 에서도 메모리로 죽음 — 멈추고 묻는다" if ng == G["R4_retry_ngpu"] else
                   f"N = {G['R4_retry_ngpu']} 로 한 번 — 먼저 stress 폴더에 {G['R4_retry_ngpu']} 장 직접 탐침 · 재봉인 "
                   f"(PROBE=1 NGPU={G['R4_retry_ngpu']} → r0-fill --ngpu {G['R4_retry_ngpu']}) 필수 "
                   "(다시 내는 것은 사람이 · 이 도구는 아무것도 다시 내지 않는다)")
            return dict(base, **{"pass": None, "state": "메모리로 죽음", "ngpu": ng,
                                 "require_direct_probe_ngpu": None if ng == G["R4_retry_ngpu"] else G["R4_retry_ngpu"],
                                 "next": nxt, "why": w})
        _record_stress_failure(gb_out_sha, "non_oom", stress_dir, dm)
        return dict(base, **{"pass": None, "state": "stress SCF 못 넘음 (R1)", "why": w})
    if (dm.get("r0") or {}).get("after_stress_oom"):
        rg_p = os.path.join(stress_dir, R0_GATE_FILE)
        rg_txt = open(rg_p, errors="replace").read() if os.path.exists(rg_p) else ""
        ng_s = _ngpu_of(stress_dir)
        if ng_s != G["R4_retry_ngpu"] or R0_FILL_MARK not in rg_txt or R0_PARENT_MARK in rg_txt:
            return dict(base, **{"pass": False, "state": "걸림",
                                 "note": f"stress OOM 뒤 {G['R4_retry_ngpu']} 장 직접 탐침 (r0-fill) 없이 부모 추정 R0 로 실행됨"})
    out_txt = open(op, encoding="utf-8", errors="replace").read() if os.path.exists(op) else ""
    exp_cell = _input_cell(in_txt) if in_txt else None
    exp_rows = _input_rows(in_txt) if in_txt else None
    exp_c = _norm(exp_cell[2]) if exp_cell else None
    exp_vol = abs(_dot(exp_cell[0], _cross(exp_cell[1], exp_cell[2]))) if exp_cell else None
    hdr = _out_header(out_txt)
    out_cell = hdr["cell_A"]
    out_c = _norm(out_cell[2]) if out_cell else None
    out_vol = abs(_dot(out_cell[0], _cross(out_cell[1], out_cell[2]))) if out_cell else None
    cell_ok = (
        exp_cell is not None and out_cell is not None
        and hdr["n_runs"] == 1 and hdr["nat"] == man["nat"] and "CELL_PARAMETERS" not in out_txt
        and abs(exp_c - man["c0_A"]) <= 1e-3
        and max(abs(x - y) for u, v in zip(out_cell, exp_cell) for x, y in zip(u, v)) <= CARRY_CELL_TOL_A
        and abs(out_c - exp_c) <= CARRY_CELL_TOL_A
        and abs(out_vol - exp_vol) / exp_vol <= 1e-3
    )
    parent_geom_ok = False
    if ref_gb is not None and exp_cell is not None and exp_rows is not None:
        ref_cell_p, ref_rows_p = ref_gb
        if ref_cell_p is not None and ref_rows_p and len(ref_rows_p) == len(exp_rows):
            stress_full_in_ok = True
            if gb_in_txt is not None:
                src_in_sha = (dm.get("source") or {}).get("gb_in_sha256")
                if not isinstance(src_in_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", src_in_sha) or sha256_text(gb_in_txt) != src_in_sha:
                    stress_full_in_ok = False
                else:
                    try:
                        stress_full_in_ok = (in_txt == _make_stress_input(gb_in_txt, ref_rows_p, tag))
                    except ValueError:
                        stress_full_in_ok = False
            parent_geom_ok = (
                max(abs(x - y) for u, v in zip(exp_cell, ref_cell_p) for x, y in zip(u, v)) <= 1e-5
                and [e for e, _ in exp_rows] == [e for e, _ in ref_rows_p]
                and max(abs(a - b) for (_, p1), (_, p2) in zip(exp_rows, ref_rows_p) for a, b in zip(p1, p2)) <= 1e-5
                and "calculation = 'scf'" in in_txt and "tstress     = .true." in in_txt
                and "&IONS" not in in_txt and "dipfield" not in in_txt
                and stress_full_in_ok
            )
    sites_ok = False
    if (cell_ok and parent_geom_ok and exp_rows is not None
            and hdr["n_init_tables"] == 1 and hdr["init_sites"] is not None and len(hdr["init_sites"]) == len(exp_rows)):
        sites_ok = (
            [e for e, _ in hdr["init_sites"]] == [e for e, _ in exp_rows]
            and max(abs(a - b) for (_, p1), (_, p2) in zip(hdr["init_sites"], exp_rows) for a, b in zip(p1, p2)) <= CARRY_CELL_TOL_A
        )
    if not cell_ok:
        return dict(base, **{"pass": False, "state": "걸림", "cell_ok": False,
                             "note": "stress SCF 출력의 실행 신원(n_runs)/원자 수/셀/부피가 stress 입력과 다르다"})
    if not sites_ok:
        return dict(base, **{"pass": False, "state": "걸림", "cell_ok": True, "sites_ok": False,
                             "parent_geom_ok": parent_geom_ok,
                             "note": ("stress 입력의 셀/원소/좌표가 검증된 부모 입계 이완 끝 구조와 다르다" if not parent_geom_ok
                                      else "stress SCF 출력의 원자 종/좌표(Cartesian axes)가 stress 입력과 다르거나 누락·중복됐다")})
    inp_names = hdr["input_files"]
    input_tag_ok = len(inp_names) == 1 and inp_names[0] in (f"{tag}.in", f"./{tag}.in")
    if not input_tag_ok:
        return dict(base, **{"pass": False, "state": "걸림", "cell_ok": True, "sites_ok": True, "input_tag_ok": False,
                             "note": f"stress SCF 출력의 표시 입력명(Reading input from) 누락/불일치 ({inp_names} ≠ {tag}.in)"})
    single_scf_ok = (
        r1_check(r, "scf", strict_scf=True, expect_forces=stress_expect_forces)[0]
        and r.get("n_scf") == 1
        and r.get("all_scf_converged") is True
        and not r.get("energy_nonfinite")
        and r.get("nat_header_ok") is True
        and not r.get("force_block_anomalous")
        and (not stress_expect_forces or (
            r.get("n_force_blocks") == 1
            and r.get("n_force_blocks_pre") == 1
            and r.get("final_force_block_ok") is True
        ))
        and r.get("n_stress_blocks") == 1
        and r.get("n_scf_headers", 0) <= 1
        and hdr.get("n_init_tables") == 1
        and not r.get("bfgs_converged")
        and not r.get("max_steps")
        and r.get("n_final_energy_lines") == 0
        and not _has_later_ionic_trace(out_txt)
        and not _pos_blocks(out_txt)
        and not _POS_HDR_ANY.search(out_txt)
    )
    if not single_scf_ok:
        return dict(base, **{"pass": False, "state": "걸림", "cell_ok": True, "sites_ok": True,
                             "input_tag_ok": True, "single_scf_ok": False,
                             "note": "stress SCF 출력이 단일 고정 구조 SCF 가 아니다 (이온 이동 · BFGS · 복수 SCF/응력 블록 감지)"})
    if r.get("stress_nonfinite"):
        return dict(base, **{"pass": False, "state": "걸림", "stress_nonfinite": True,
                             "note": "stress SCF 출력에 비유한 응력/압력(NaN/Inf)이 있다"})
    if r.get("stress_inconsistent"):
        return dict(base, **{"pass": False, "state": "걸림", "stress_inconsistent": True,
                             "note": "stress SCF 출력의 응력 단위 열(Ry/bohr³↔kbar) 또는 대각합(P) 불일치"})
    sz, pk = r["sigma_zz_kbar"], r["P_kbar"]
    if sz is None or pk is None or not (math.isfinite(sz) and math.isfinite(pk)):
        return dict(base, **{"pass": False, "state": "걸림", "note": "stress SCF 출력에 유한한 σ_zz/P 가 없다 (tstress)"})
    rs_chk = _check_runner_status(stress_dir, [tag], expected_pp_sha=main_pp_sha)
    if rs_chk.get("pass") is not True:
        return dict(base, **{"pass": False, "state": "걸림", "runner_receipt": rs_chk,
                             "note": f"stress SCF 실행기 완료/영수증 미통과 ({rs_chk.get('note')})"})
    corr = (sz / 10.0) ** 2 * man["c0_A"] / (2.0 * G["R4_B_GPa"]) * 0.1   # GPa² · Å / GPa = GPa·Å = 0.1 J/m²
    if not math.isfinite(corr):
        return dict(base, **{"pass": False, "state": "걸림", "note": "stress 보정 값이 비유한하다"})
    flag = corr > G["R4_tol_J_m2"]
    return dict(base, **{"sigma_zz_GPa": sz / 10.0, "P_GPa": pk / 10.0, "c_A": man["c0_A"], "B_GPa": G["R4_B_GPa"],
                         "correction_J_m2": corr, "cell_ok": True, "sites_ok": True, "input_tag_ok": True, "single_scf_ok": True, "runner_receipt": rs_chk,
                         "pass": None if flag else True, "state": "표지" if flag else "통과",
                         "next": ("c × (1 ± 0.01) 두 점 — prepare --cscan --from <이완 원자료> --stress_dir <stress 원자료> → 돌린 뒤 "
                                  "read --relax --cscan_dir" if flag else None)})


def _read_cscan(cscan_dir, gb_out_sha, man, E0, E_open, A, stress_out_sha=None, ref_gb=None, main_pp_sha=None, gb_in_txt=None):
    """R4 c 두 점 판독 — 세 점 (c × 0.99 · c (= 입계 이완 끝 E) · c × 1.01) 의 E(c) 2 차 맞춤 (세 점이라 정확히 지난다) 최저 →
    W 보정 뒤 = [E(열린 이완 끝) − E_min] / A. 점마다 R1 · R2 (최종 스텝 성분) · Final energy · 출력 셀/부피 신원 ·
    같은 구조 가지 (끝 좌표 완전성 · PS₄ 결합/그래프 보존 · 쌍극자 톱니 여유 · 아핀 스케일 변위) · 원본 stress 해시 · 실행기 영수증을 본다.
    곡률 ≤ 0 = 걸림 · 최저가 ± 1 % 안이 아님 = 외삽 (pass None)."""
    G = man["gates"]
    dm, why = _derived_dir(cscan_dir, "cscan", gb_out_sha)
    if dm is None:
        return {"pass": False, "state": "걸림", "note": f"c 두 점 폴더 — {why}"}
    exp_s_sha = (dm.get("stress") or {}).get("out_sha256")
    if stress_out_sha is not None and (not exp_s_sha or exp_s_sha != stress_out_sha):
        return {"pass": False, "state": "걸림",
                "note": "c 두 점 폴더가 이 stress 출력에서 만든 폴더가 아니다 (stress out_sha256 불일치)"}
    h = G["R4_dc_frac"]
    E, rows = {}, []
    for s in dm["states"]:
        ip = os.path.join(cscan_dir, s["tag"] + ".in")
        op = os.path.join(cscan_dir, s["tag"] + ".out")
        in_txt = open(ip, encoding="utf-8").read() if os.path.exists(ip) else ""
        exp_cell = _input_cell(in_txt) if in_txt else None
        exp_c = _norm(exp_cell[2]) if exp_cell else None
        exp_vol = abs(_dot(exp_cell[0], _cross(exp_cell[1], exp_cell[2]))) if exp_cell else None
        out_txt = open(op, errors="replace").read() if os.path.exists(op) else ""
        hdr = _out_header(out_txt)
        out_cell = hdr["cell_A"]
        out_c = _norm(out_cell[2]) if out_cell else None
        out_vol = abs(_dot(out_cell[0], _cross(out_cell[1], out_cell[2]))) if out_cell else None
        cell_ok = (
            exp_cell is not None and out_cell is not None
            and hdr["n_runs"] == 1 and hdr["nat"] == man["nat"] and "CELL_PARAMETERS" not in out_txt
            and abs(exp_c - man["c0_A"] * s["c_scale"]) <= 1e-3
            and (s.get("volume_A3") is None or abs(exp_vol - s["volume_A3"]) / exp_vol <= 1e-4)
            and max(abs(x - y) for u, v in zip(out_cell, exp_cell) for x, y in zip(u, v)) <= CARRY_CELL_TOL_A
            and abs(out_c - exp_c) <= CARRY_CELL_TOL_A
            and abs(out_vol - exp_vol) / exp_vol <= 1e-3
        )
        r = parse_relax_out(op, man["nat"], in_path=ip)
        ok1, w = r1_check(r, "relax")
        c2 = r.get("Fmax_comp_last_eVA")
        ok2 = c2 is not None and c2 <= G["R2_force_eVA"]
        fe = r.get("E_final_line_Ry")
        okf = fe is not None and r.get("n_final_energy_lines") == 1 and "E_last_Ry" in r and abs(fe - r["E_last_Ry"]) <= 1e-6
        exp_in_sha = s.get("in_sha256")
        src_in_sha = (dm.get("source") or {}).get("gb_in_sha256")
        src_in_sha_ok = (
            gb_in_txt is not None
            and isinstance(src_in_sha, str)
            and bool(re.fullmatch(r"[0-9a-f]{64}", src_in_sha))
            and src_in_sha == sha256_text(gb_in_txt)
        )
        branch = (_cscan_branch_check(out_txt, in_txt, exp_cell, s["c_scale"], ref_gb=ref_gb,
                                      gb_in_txt=gb_in_txt, tag=s["tag"], exp_in_sha=exp_in_sha)
                  if exp_cell is not None and in_txt else {"pass": False, "why": ["입력 파일 없음"]})
        if not isinstance(exp_in_sha, str) or not src_in_sha_ok:
            branch = dict(branch, parent_input_ok=False, init_sites_ok=False, pass_orig=branch["pass"])
            branch["pass"] = False
            branch["why"] = list(branch.get("why") or []) + ["c-scan manifest in_sha256 누락 또는 부모 gb_in_sha256 누락/불일치"]
        c_inps = hdr["input_files"]
        if not (len(c_inps) == 1 and c_inps[0] in (f"{s['tag']}.in", f"./{s['tag']}.in")):
            branch = dict(branch, pass_input_tag=False, pass_orig=branch["pass"])
            branch["pass"] = False
            branch["why"] = list(branch.get("why") or []) + [f"표시 입력명 누락/불일치 ({c_inps} ≠ {s['tag']}.in)"]
        branch_ok = branch["pass"] is True
        rows.append({"tag": s["tag"], "c_scale": s["c_scale"], "R1": ok1, "why": w, "Fmax_comp_eVA": c2, "R2": ok2, "E_final_line": okf,
                     "cell_ok": cell_ok, "branch_ok": branch_ok, "branch": branch,
                     "exp_c_A": None if exp_c is None else round(exp_c, 6),
                     "out_c_A": None if out_c is None else round(out_c, 6),
                     "exp_volume_A3": None if exp_vol is None else round(exp_vol, 6),
                     "out_volume_A3": None if out_vol is None else round(out_vol, 6),
                     "E_Ry": r.get("E_last_Ry")})
        if ok1 and ok2 and okf and cell_ok and branch_ok:
            E[round(s["c_scale"], 6)] = r["E_last_Ry"]
    km, kp = round(1.0 - h, 6), round(1.0 + h, 6)
    if km not in E or kp not in E or E0 is None:
        return {"pass": False, "state": "걸림", "points": rows,
                "note": "c 두 점 (R1 · R2 · Final energy · 출력 셀/부피 신원 · 같은 구조 가지) 또는 가운데 (입계 이완 끝) 에너지가 없다"}
    rs_chk = _check_runner_status(cscan_dir, [s["tag"] for s in dm["states"]], expected_pp_sha=main_pp_sha)
    if rs_chk.get("pass") is not True:
        return {"pass": False, "state": "걸림", "points": rows, "runner_receipt": rs_chk,
                "note": f"c 두 점 실행기 완료/영수증 미통과 ({rs_chk.get('note')})"}
    a = (E[kp] + E[km] - 2.0 * E0) / (2.0 * h * h)
    b = (E[kp] - E[km]) / (2.0 * h)
    res = {"points": rows, "runner_receipt": rs_chk,
           "E_Ry": {f"{km:g}": E[km], "1": E0, f"{kp:g}": E[kp]}, "curvature_Ry": a, "slope_Ry": b,
           "fit": "E(x) = E0 + b x + a x² · x = c/c0 − 1 · 세 점을 정확히 지난다"}
    if not (math.isfinite(a) and math.isfinite(b)) or a <= 0:
        return dict(res, **{"pass": False, "state": "곡률 ≤ 0 — 최저 없음"})
    x = -b / (2.0 * a)
    emin = E0 - b * b / (4.0 * a)
    if not (math.isfinite(x) and math.isfinite(emin)):
        return dict(res, **{"pass": False, "state": "걸림", "note": "c 두 점 2 차 맞춤 값이 비유한하다"})
    inside = abs(x) < h - 1e-9
    res.update({"x_min": x, "c_min_A": man["c0_A"] * (1.0 + x), "E_min_Ry": emin, "dE_fit_J_m2": _jm2(E0, emin, A),
                "W_after_J_m2": None if E_open is None else _jm2(E_open, emin, A),
                "pass": True if inside else None, "state": "c 두 점 보정" if inside else "외삽 (최저가 c ± 1 % 밖 — 사람이 본다)"})
    return res


def read_relax(dirpath, want_d3=False, stress_dir=None, cscan_dir=None, legacy_proof=None, with_first=False):
    """이완 폴더 판독 → 보고 dict (with_first=True 면 (보고, 상태마다 첫 SCF) — 두 번째 다시 돌리기가 r1 의 것을 가져다 쓴다)."""
    mp = os.path.join(dirpath, "manifest.json")
    if not os.path.exists(mp):
        raise ValueError(f"manifest.json 없음 ({dirpath})")
    try:
        man = json.loads(open(mp, encoding="utf-8").read(), object_pairs_hook=_no_dup_pairs)
    except (OSError, ValueError) as e:
        raise ValueError(f"manifest.json 읽기/파싱 실패 ({e})") from e
    if not isinstance(man, dict) or man.get("mode") != "relax":
        raise ValueError("이완 manifest 가 아니다 (prepare --relax · --rerun 이 만든 폴더만)")
    for req_k in ("name", "area_A2", "c0_A", "nat", "gates", "states"):
        if req_k not in man:
            raise ValueError(f"이완 manifest 필수 키 누락 ({req_k})")
    A, c0, nat = man["area_A2"], man["c0_A"], man["nat"]
    G = man["gates"]
    if not isinstance(G, dict):
        raise ValueError("이완 manifest gates 가 JSON 객체가 아니다")
    if (isinstance(A, bool) or not isinstance(A, (int, float)) or not math.isfinite(A) or A <= 0
            or isinstance(c0, bool) or not isinstance(c0, (int, float)) or not math.isfinite(c0) or c0 <= 0
            or isinstance(nat, bool) or not isinstance(nat, int) or nat <= 0):
        raise ValueError("이완 manifest area_A2/c0_A/nat 값이 비정상이다")
    states_raw = man["states"]
    if not isinstance(states_raw, list) or not states_raw or not all(isinstance(s, dict) for s in states_raw):
        raise ValueError("이완 manifest states 가 비어 있거나 상태 객체 목록이 아니다")
    for s_ in states_raw:
        if not isinstance(s_.get("tag"), str) or not s_["tag"].strip() or not isinstance(s_.get("state"), str):
            raise ValueError("이완 manifest 상태 항목에 tag/state 가 없거나 형식이 잘못됐다")
    if len({s_["tag"] for s_ in states_raw}) != len(states_raw):
        raise ValueError("이완 manifest states 에 중복 tag 가 있다")
    gb_list = [s_ for s_ in states_raw if s_["state"] == "gb"]
    op_list = [s_ for s_ in states_raw if s_["state"] == "open"]
    if len(gb_list) != 1 or len(op_list) != 1:
        raise ValueError(f"이완 manifest 필수 상태 개수 오류 (gb={len(gb_list)}, open={len(op_list)} — 각 1 개 필수)")
    by = {s_["tag"]: s_ for s_ in states_raw}
    gb = gb_list[0]["tag"]
    op = op_list[0]["tag"]
    files = _state_files(dirpath, man)
    res = {t: parse_relax_out(files[t]["out"], nat, in_path=files[t]["in"]) for t in by}
    rep = {"report_schema": RELAX_READ_SCHEMA, "read_decision": RELAX_DECISION, "decisions": man.get("decisions"),
           "theta_card": man.get("theta_card"), "name": man["name"], "area_A2": A, "c0_A": c0, "card": man.get("card"),
           "card_key": man.get("card_key"), "amend_keys": man.get("amend_keys"),
           "structure": {k: man.get(k) for k in STRUCT_KEYS + ("source_path", "boundary", "gb_type", "gb_type_check", "reduction", "ps4")},
           "settings": man.get("settings"), "k": man.get("k"), "dipole_open": man.get("dipole_open"), "rerun": man.get("rerun"),
           "state_tags": {"gb": gb, "open": op},
           "dem_input": {"eligible": False, "quantities": [], "note": "필수 게이트 판정 전"},
           "definitions": {q: {"unit": u, "definition": dfn, "dipfield": dl, "dem_input": "no"} for q, u, dfn, dl, _, _ in RELAX_SUMMARY_ROWS},
           "states": {}, "gates": {}, "verdict": None}
    gates = rep["gates"]
    gates["inputs_sha256"] = _check_sums(dirpath, man=man)
    rr_meta = man.get("rerun")
    sec = _second_rerun(dirpath, man) if isinstance(rr_meta, dict) and rr_meta.get("count", 0) >= 2 else None   # 카드 개정 7 — 010 하나만 (그 밖의 count ≥ 2 는 다 거부)
    refs = []   # 옮겨 온 파일 (다시 돌리기 폴더) — 저장소 경로 · manifest sha256
    for t, s in by.items():
        if files[t]["run"] == "carried":
            refs += [(t, files[t]["in"], files[t]["in_sha256"]), (t, files[t]["out"], files[t]["out_sha256"])]
        for key, sub in (("first_scf_from", "out"), ("start_in", "in")):
            entry = s.get(key)
            if entry is not None:
                if not isinstance(entry, dict) or not isinstance(entry.get(sub), str) or not isinstance(entry.get(sub + "_sha256"), str):
                    raise ValueError(f"manifest 상태 {t} 의 {key} 형식이 잘못됐다")
                refs.append((t, os.path.join(_repo_root(), entry[sub]), entry[sub + "_sha256"]))
        ro_e = s.get("rerun_of")
        if ro_e is not None and sec is None:
            if not isinstance(ro_e, dict):
                raise ValueError(f"manifest 상태 {t} 의 rerun_of 형식이 잘못됐다")
            for sub in ("in", "out"):
                if not isinstance(ro_e.get(sub), str) or not isinstance(ro_e.get(sub + "_sha256"), str):
                    raise ValueError(f"manifest 상태 {t} 의 rerun_of.{sub} 형식이 잘못됐다")
                refs.append((t, os.path.join(_repo_root(), ro_e[sub]), ro_e[sub + "_sha256"]))
        fs_e = s.get("first_scf_from")
        if isinstance(fs_e, dict) and fs_e.get("in") is not None:
            if not isinstance(fs_e.get("in"), str) or not isinstance(fs_e.get("in_sha256"), str):
                raise ValueError(f"manifest 상태 {t} 의 first_scf_from.in 형식이 잘못됐다")
            refs.append((t, os.path.join(_repo_root(), fs_e["in"]), fs_e["in_sha256"]))
    bad_ref = sorted({t for t, p, h in refs if not os.path.exists(p) or _sha_file(p) != h})
    if refs:
        gates["carried_sha256"] = {"pass": not bad_ref, "bad": bad_ref,
                                   "note": "다시 돌리기 폴더가 옮겨 온 앞 상태 · 원 출력 · 원 입력 = manifest sha256 (도구 무결성)"}
    here_tags = [s["tag"] for s in man["states"] if files[s["tag"]]["run"] == "here"]
    carried_checks = [(t, os.path.dirname(files[t]["out"]), files[t]["in"], files[t]["out"])
                      for t in by if files[t]["run"] == "carried"]
    gates["runner_status"] = _check_runner_status(dirpath, here_tags, legacy_proof=legacy_proof, carried_checks=carried_checks,
                                                  man=(sec and sec["man1"]) or man)   # 옮겨 온 입계 이완의 부모 (402147) 는 r1 의 부모다
    gates["R0_mem"] = _r0_state(dirpath, man)
    if sec is not None:
        gates["rerun_provenance"] = {"pass": sec["pass"], "note": sec["note"]}
    elif isinstance(rr_meta, dict) and rr_meta.get("count", 0) >= 1:
        rr_new = rr_meta.get("new_tag")
        rr_of = rr_meta.get("of")
        if (not isinstance(rr_new, str) or rr_new not in by
                or not isinstance(by[rr_new].get("rerun_of"), dict)
                or not isinstance(rr_of, dict) or not isinstance(rr_of.get("dir"), str)
                or not isinstance(rr_of.get("manifest_sha256"), str)):
            gates["rerun_provenance"] = {
                "pass": False,
                "note": "재시도 폴더(rerun.count≥1)에 new_tag/rerun_of/rerun.of 출처 기록이 누락 또는 손상됐다 (FU P1-1)",
            }
        else:
            ro_p = by[rr_new]["rerun_of"]
            ro_tag_p = ro_p.get("tag")
            ro_out_rel = ro_p.get("out")
            ro_in_rel = ro_p.get("in")
            rr_why = None
            if not isinstance(ro_tag_p, str) or not isinstance(ro_out_rel, str) or not isinstance(ro_in_rel, str):
                rr_why = "rerun_of tag/in/out 출처 누락"
            else:
                ro_out_fp = os.path.join(_repo_root(), ro_out_rel)
                ro_in_fp = os.path.join(_repo_root(), ro_in_rel)
                ro_pdir = os.path.dirname(ro_out_fp)
                ro_pman_p = os.path.join(ro_pdir, "manifest.json")
                ro_pdone_p = os.path.join(ro_pdir, "done.txt")
                if not os.path.exists(ro_pman_p) or not os.path.exists(ro_pdone_p):
                    rr_why = "재시도 부모 manifest.json 또는 done.txt 없음"
                else:
                    try:
                        ro_pman = json.loads(open(ro_pman_p, encoding="utf-8").read(), object_pairs_hook=_no_dup_pairs)
                    except (OSError, ValueError):
                        ro_pman = None
                    ro_drc, ro_dwhy = _parse_done(open(ro_pdone_p, encoding="utf-8", errors="replace").read())
                    if ro_drc is None or ro_drc == 0:
                        rr_why = f"재시도 부모 done.txt RC={ro_drc} ({ro_dwhy or '실패 종료 아님'})"
                    else:
                        ok_st_ro, why_st_ro = _verify_parent_stopped(
                            os.path.join(ro_pdir, "STOPPED.txt"), None, ro_pdir, ro_pman, child_man=man, failed_tag=ro_tag_p
                        )
                        if not ok_st_ro:
                            rr_why = f"재시도 부모 실패 중단 증명 불일치 ({why_st_ro})"
                if rr_why is None and os.path.exists(ro_in_fp) and os.path.exists(files[rr_new]["in"]):
                    try:
                        p_in_ro = open(ro_in_fp, encoding="utf-8").read()
                        c_in_ro = open(files[rr_new]["in"], encoding="utf-8").read()
                        ok_rci_ro, why_rci_ro = _check_rerun_child_input(c_in_ro, p_in_ro, rr_new, ro_p)
                        if not ok_rci_ro:
                            rr_why = why_rci_ro
                        elif by[rr_new].get("first_scf_from") is None and _input_rows(c_in_ro) != _input_rows(p_in_ro):
                            rr_why = "재시도 자식 입력(비승계) 좌표가 부모 원 입력과 다르다"
                    except (OSError, ValueError) as e_ro:
                        rr_why = f"재시도 자식 입력 대조 실패 ({e_ro})"
            if rr_why is not None:
                gates["rerun_provenance"] = {"pass": False, "note": rr_why}
    E, first, verified_fin = {}, {}, {}
    for t, s in by.items():
        r = res[t]
        keep = {k: v for k, v in r.items() if k != "final_positions"}
        keep.update({"state": s["state"], "delta_A": s["delta_A"], "calc": s["calc"], "dipfield": s["dipfield"], "run": files[t]["run"]})
        rep["states"][t] = keep
        fs = s.get("first_scf_from")   # 이어 붙인 다시 돌리기: 첫 SCF (강체 끝점 · G1 · 대조 잡) 는 원 출력에서 (FR/FU P1 전체 신원·오염·사후검사·부모 대조)
        ro_s = s.get("rerun_of")
        two = sec is not None and isinstance(ro_s, dict)
        needs_fs = bool(fs)
        if not needs_fs and not two and s["calc"] == "relax" and isinstance(ro_s, dict):
            c_info = ro_s.get("carry")
            if s.get("start_in") is not None or not isinstance(c_info, dict) or c_info.get("carried_block") != 0:
                needs_fs = True
            else:
                # carried_block=0 으로 위조했더라도 자식 좌표 ≠ 부모 원입력 좌표이거나 부모 출력에 좌표 승계 블록이 있으면 first_scf_from 필수 (FU P1-1)
                ro_in_p = os.path.join(_repo_root(), ro_s["in"])
                ro_out_p = os.path.join(_repo_root(), ro_s["out"])
                if not os.path.exists(ro_in_p) or not os.path.exists(ro_out_p) or not os.path.exists(files[t]["in"]):
                    needs_fs = True
                else:
                    try:
                        p_in_txt = open(ro_in_p, encoding="utf-8").read()
                        c_in_txt = open(files[t]["in"], encoding="utf-8").read()
                        p_out_txt = open(ro_out_p, encoding="utf-8", errors="replace").read()
                        rp_ro = parse_relax_out(ro_out_p, nat, in_path=ro_in_p)
                        if _input_rows(c_in_txt) != _input_rows(p_in_txt):
                            needs_fs = True
                        elif not rp_ro.get("scf_counter_seq_ok") or ((rp_ro.get("bfgs_converged") or rp_ro.get("n_bfgs_summaries", 0) > 0) and not rp_ro.get("scf_cycles_ok")):
                            needs_fs = True
                        elif verified_carry(p_out_txt, p_in_txt)[0] is not None:
                            needs_fs = True
                    except (OSError, ValueError):
                        needs_fs = True
        if two:   # 두 번째 다시 돌리기 — 첫 SCF (강체 끝점 · 대조 잡 · R5 처음) 는 r1 판독이 대조한 원 출력의 것
            rf = {"status": "없음"}
            if sec["pass"]:
                first[t] = dict(sec["first"])
            gates[f"first_scf_from_{t}"] = {"pass": sec["pass"], "tag": sec["first"]["from"] if sec["pass"] else None,
                                            "note": "r1 폴더 판독의 first_scf_from 게이트를 그대로 쓴다 (두 번째 다시 돌리기)" if sec["pass"] else sec["note"]}
        elif needs_fs and not fs:
            rf = {"status": "없음"}
            gates[f"first_scf_from_{t}"] = {
                "pass": False, "tag": ro_s.get("tag") if isinstance(ro_s, dict) else None,
                "note": "좌표를 승계한 재시도 상태에 first_scf_from 출처가 누락됐다 — 자식 첫 SCF 로 대체 금지 (FU P1-1)",
            }
        elif fs:
            fp = os.path.join(_repo_root(), fs["out"])
            fs_tag = fs.get("tag")
            si_f = s.get("start_in")
            ip_rel = (si_f.get("in") if isinstance(si_f, dict) else None) or fs.get("in")
            ip_f = os.path.join(_repo_root(), ip_rel) if isinstance(ip_rel, str) else None
            fs_why = None
            pdrc = None
            if t in bad_ref or not os.path.exists(fp):
                fs_why = "first_scf_from 원 출력 없음 또는 sha256 불일치"
            elif not isinstance(fs_tag, str) or not fs_tag.strip():
                fs_why = "first_scf_from tag 누락"
            elif not isinstance(si_f, dict) or not isinstance(si_f.get("in"), str) or not isinstance(si_f.get("in_sha256"), str):
                fs_why = "first_scf_from 대응 start_in 원 입력 출처 누락"
            elif isinstance(ro_s, dict) and (
                fs_tag != ro_s.get("tag")
                or fs.get("out") != ro_s.get("out") or fs.get("out_sha256") != ro_s.get("out_sha256")
                or si_f.get("in") != ro_s.get("in") or si_f.get("in_sha256") != ro_s.get("in_sha256")
                or (fs.get("in") is not None and (fs.get("in") != ro_s.get("in") or fs.get("in_sha256") != ro_s.get("in_sha256")))
            ):
                fs_why = "first_scf_from/start_in 이 rerun_of 부모 입출력과 불일치"
            elif not ip_f or not os.path.exists(ip_f) or os.path.basename(ip_f) != f"{fs_tag}.in":
                fs_why = f"first_scf_from 원 입력 누락 또는 파일명 불일치 ({ip_rel} ≠ {fs_tag}.in)"
            elif os.path.dirname(os.path.abspath(ip_f)) != os.path.dirname(os.path.abspath(fp)):
                fs_why = "first_scf_from 원 입력과 원 출력의 부모 폴더 불일치"
            else:
                pdir = os.path.dirname(fp)
                ptaints = sorted(fn for fn in (os.listdir(pdir) if os.path.isdir(pdir) else ())
                                 if fn in (f"{fs_tag}.tainted", "pseudo_local.tainted") or fn.endswith(".tainted"))
                if ptaints:
                    fs_why = f"first_scf_from 부모 오염 표지 존재 ({', '.join(ptaints)})"
                elif os.path.exists(os.path.join(pdir, "r0_probe.txt")):
                    fs_why = "first_scf_from 부모 폴더가 탐침 폴더(r0_probe.txt)"
                else:
                    pdone_p = os.path.join(pdir, "done.txt")
                    pman_p = os.path.join(pdir, "manifest.json")
                    ppp_p = os.path.join(pdir, "PSEUDO_SHA256")
                    cur_pp_p = os.path.join(dirpath, "PSEUDO_SHA256")
                    if not os.path.exists(pdone_p):
                        fs_why = "first_scf_from 부모 done.txt 없음"
                    else:
                        pdrc, pwhy_d = _parse_done(open(pdone_p, encoding="utf-8", errors="replace").read())
                        if pdrc is None or pdrc == 0:
                            fs_why = f"first_scf_from 부모 done.txt 형식 오류 또는 RC=0 ({pwhy_d or '실패 중단 아님'})"
                    if fs_why is None:
                        if not os.path.exists(pman_p):
                            fs_why = "first_scf_from 부모 manifest.json 없음"
                        else:
                            try:
                                pman_f = json.loads(open(pman_p, encoding="utf-8").read(), object_pairs_hook=_no_dup_pairs)
                            except (OSError, ValueError):
                                pman_f = None
                            if not isinstance(pman_f, dict) or pman_f.get("mode") != "relax":
                                fs_why = "first_scf_from 부모 manifest 손상"
                            elif not _check_sums(pdir, man=pman_f)["pass"]:
                                fs_why = "first_scf_from 부모 봉인(SHA256SUMS) 불일치"
                            elif pman_f.get("name") != man.get("name"):
                                fs_why = "first_scf_from 부모 이름 불일치"
                            else:
                                rof_f = (man.get("rerun") or {}).get("of") or {}
                                if rof_f.get("manifest_sha256") and _sha_file(pman_p) != rof_f["manifest_sha256"]:
                                    fs_why = "first_scf_from 부모 manifest.json 재봉인 불일치"
                                elif _r0_state(pdir, pman_f).get("pass") is not True:
                                    fs_why = "first_scf_from 부모 R0 게이트 미통과"
                                else:
                                    ok_st_f, why_st_f = _verify_parent_stopped(
                                        os.path.join(pdir, "STOPPED.txt"), None, pdir, pman_f, child_man=man, failed_tag=fs_tag
                                    )
                                    if not ok_st_f:
                                        fs_why = f"first_scf_from 부모 실패 중단 증명 불일치 ({why_st_f})"
                    if fs_why is None:
                        ok_ppp, why_ppp = _check_pseudo_file(ppp_p)
                        cur_pp_sha = _sha_file(cur_pp_p) if os.path.exists(cur_pp_p) else None
                        if not ok_ppp or (cur_pp_sha is not None and _sha_file(ppp_p) != cur_pp_sha):
                            fs_why = f"first_scf_from 부모 PSEUDO_SHA256 불일치 ({why_ppp})"
                    if fs_why is None:
                        ok_pc_f, why_pc_f = _verify_step_postcheck(
                            pdir, fs_tag, ip_f, fp, done_rc=pdrc,
                            expected_pp_sha=(_sha_file(cur_pp_p) if os.path.exists(cur_pp_p) else None),
                        )
                        if not ok_pc_f:
                            fs_why = f"first_scf_from 실패 단계 사후 입력/PP 검증 미확보 ({why_pc_f})"
                    if fs_why is None:
                        in_txt_f = open(ip_f, encoding="utf-8").read()
                        out_txt_f = open(fp, encoding="utf-8", errors="replace").read()
                        ok_io_f, why_io_f = _validate_raw_step_io(in_txt_f, out_txt_f, fs_tag)
                        if not ok_io_f:
                            fs_why = f"first_scf_from 원 입출력 검증 실패 ({why_io_f})"
                    if fs_why is None:
                        if not os.path.exists(files[t]["in"]):
                            fs_why = "first_scf_from 대응 자식 입력 파일 없음"
                        else:
                            try:
                                c_in_txt_f = open(files[t]["in"], encoding="utf-8").read()
                                c_cell_f = _input_cell(c_in_txt_f)
                                p_cell_f = _input_cell(in_txt_f)
                                carry_rows_f, _ = verified_carry(out_txt_f, in_txt_f)
                                if carry_rows_f is None:
                                    fs_why = "first_scf_from 부모 출력에 검증 가능한 승계 좌표(verified_carry) 없음"
                                elif max(abs(x - y) for u, v in zip(c_cell_f, p_cell_f) for x, y in zip(u, v)) > CARRY_CELL_TOL_A:
                                    fs_why = "재시도 자식 입력 셀 ≠ 부모 원 입력 셀"
                                elif not _coords_equiv(c_cell_f, _input_rows(c_in_txt_f), carry_rows_f, CARRY_CELL_TOL_A):
                                    fs_why = "재시도 자식 시작 좌표 ≠ 부모 verified_carry 승계 좌표 (재봉인 변조 차단)"
                                else:
                                    ok_rci_f, why_rci_f = _check_rerun_child_input(c_in_txt_f, in_txt_f, t, ro_s)
                                    if not ok_rci_f:
                                        fs_why = why_rci_f
                            except (OSError, ValueError) as e_vc:
                                fs_why = f"재시도 자식 시작 좌표 대조 실패 ({e_vc})"
            if fs_why is None:
                rf_cand = parse_relax_out(fp, nat, in_path=ip_f)
                if not rf_cand.get("scf_counter_seq_ok"):
                    rf = {"status": "없음"}
                    gates[f"first_scf_from_{t}"] = {
                        "pass": False, "tag": fs_tag,
                        "note": f"first_scf_from 부모 SCF 주기 카운터 불연속/BFGS 요약 불일치/첫 주기 미식별 (cyc_nums={rf_cand.get('cyc_nums')}, bfgs={rf_cand.get('bfgs_scf_cycles')}, parsed={rf_cand.get('n_scf_cycles_parsed')}) (FX/GA P0-2)",
                    }
                elif (rf_cand.get("bfgs_converged") or rf_cand.get("n_bfgs_summaries", 0) > 0) and not rf_cand.get("scf_cycles_ok"):
                    rf = {"status": "없음"}
                    gates[f"first_scf_from_{t}"] = {
                        "pass": False, "tag": fs_tag,
                        "note": f"first_scf_from 부모 BFGS 요약 SCF 수({rf_cand.get('bfgs_scf_cycles')})와 파싱 SCF 주기({rf_cand.get('n_scf_cycles_parsed')}) 불일치 (GA P0-2 · GD P1-2)",
                    }
                elif not (rf_cand.get("first_scf_converged") and "E_first_Ry" in rf_cand and rf_cand.get("first_scf_force_ok")):
                    rf = {"status": "없음"}
                    gates[f"first_scf_from_{t}"] = {
                        "pass": False, "tag": fs_tag,
                        "note": "first_scf_from 부모 첫 SCF 기록 불완전/에너지·수렴·힘 손상 (FU P0/P1-1)",
                    }
                else:
                    rf = rf_cand
                    gates[f"first_scf_from_{t}"] = {"pass": True, "tag": fs_tag,
                                                    "note": "first_scf_from 원 입력·출력·표시 입력명·초기 좌표·오염 표지·사후검사·부모 STOP·자식 승계좌표·부모 첫 SCF 완전 일치 (FR/FU/FX)"}
            else:
                rf = {"status": "없음"}
                gates[f"first_scf_from_{t}"] = {"pass": False, "tag": fs_tag, "note": fs_why}
        else:
            rf = r
        if rf["status"] != "없음" and rf.get("first_scf_converged") and "E_first_Ry" in rf:
            first[t] = {"E": rf["E_first_Ry"], "F": rf.get("Fmax_norm_first_eVA"), "efield": rf.get("efield_first_Ry"),
                        "dipole": rf.get("dipole_first"), "from": fs["tag"] if fs else t}
        if r["status"] == "없음":
            continue
        if s["calc"] == "relax":
            ok1, why = r1_check(r, "relax")
            gates[f"R1_converged_{s['state']}"] = {"pass": ok1, "why": why,
                                                   "rule": "카드 R1 — 'bfgs converged' + 마지막 SCF 'convergence has been achieved' + JOB DONE "
                                                           "(최대 스텝 · 중간 미수렴도 실패 — 실행기 ok_out 과 같은 규칙)"}
            fe = r["E_final_line_Ry"]
            fe_ok = fe is not None and r["n_final_energy_lines"] == 1 and "E_last_Ry" in r and abs(fe - r["E_last_Ry"]) <= 1e-6
            gates[f"E_final_line_{s['state']}"] = {
                "pass": fe_ok if ok1 else None, "Final_minus_last_Ry": (fe - r["E_last_Ry"]) if fe is not None and "E_last_Ry" in r else None,
                "n_final_energy_lines": r["n_final_energy_lines"],
                "note": "도구 무결성 (카드 게이트 아님) — 'Final energy' 줄이 하나 · 그 값 = 마지막 '!' (1e-6 Ry) · 어기면 값을 내지 않는다 "
                        "(이어 붙이거나 잘린 출력)"}
            c2, f2 = r["Fmax_comp_last_eVA"], r["Fmax_norm_last_eVA"]
            ok2 = c2 is not None and c2 <= G["R2_force_eVA"]
            g2 = {"Fmax_comp_eVA": c2, "Fmax_norm_eVA": f2, "pass": ok2, "rule": R2_RULE}
            if ok2 and f2 is not None and f2 > G["R2_force_eVA"]:
                g2["note"] = "벡터 크기 최대는 문턱을 넘는다 — 기록만 (판정은 QE 성분 기준 · θ 개정 1 B R2)"
            gates[f"R2_force_{s['state']}"] = g2
            geom_ok, geom_why, fin_v = False, None, None
            if ok1:
                in_p, out_p = files[t]["in"], files[t]["out"]
                if not os.path.exists(in_p):
                    geom_why = "입력 파일 없음"
                else:
                    in_txt_s = open(in_p, encoding="utf-8").read()
                    out_txt_s = open(out_p, encoding="utf-8", errors="replace").read()
                    try:
                        fin_v, _ = verified_carry(out_txt_s, in_txt_s, final_only=True)
                        hdr_s = _out_header(out_txt_s)
                        exp_rows_s = _input_rows(in_txt_s)
                        init_s = hdr_s["init_sites"]
                        if (init_s is None or len(init_s) != len(exp_rows_s)
                                or [e for e, _ in init_s] != [e for e, _ in exp_rows_s]
                                or max(abs(a - b) for (_, p1), (_, p2) in zip(init_s, exp_rows_s)
                                       for a, b in zip(p1, p2)) > CARRY_CELL_TOL_A):
                            raise ValueError("출력 초기 원자 종/좌표(Cartesian axes)가 입력과 다르거나 누락됐다")
                        in_names_s = hdr_s["input_files"]
                        if in_names_s and not (len(in_names_s) == 1 and in_names_s[0] in (os.path.basename(in_p), f"./{os.path.basename(in_p)}")):
                            raise ValueError(f"출력 표시 입력명 불일치 ({in_names_s} ≠ {os.path.basename(in_p)})")
                        geom_ok = True
                        verified_fin[t] = fin_v
                    except ValueError as e_g:
                        fin_v = None
                        geom_why = str(e_g)
            gates[f"output_geom_{s['state']}"] = {
                "pass": geom_ok if ok1 else None,
                "note": geom_why or "verified_carry(final_only=True) + 초기 원자 종/좌표 일치 (단일 실행 · 셀 · 원소 · 유일 끝 좌표 블록)",
            }
            if ok1 and ok2 and fe_ok and geom_ok and t not in bad_ref:
                E[(t, "final")] = r["E_last_Ry"]
        else:   # 강체 scf 점 — 카드 R1 + 출력 신원(입력명 · 셀 · 초기 좌표 · 단일 SCF · FO P1-4)
            ok1, why = r1_check(r, "scf")
            gates[f"R1_converged_{t}"] = {"pass": ok1, "why": why, "rule": "카드 R1 (scf) — 미수렴 없음 · 마지막 SCF 수렴 · JOB DONE"}
            geom_ok, geom_why = False, None
            if ok1:
                in_p, out_p = files[t]["in"], files[t]["out"]
                if not os.path.exists(in_p):
                    geom_why = "입력 파일 없음"
                else:
                    in_txt_s = open(in_p, encoding="utf-8").read()
                    out_txt_s = open(out_p, encoding="utf-8", errors="replace").read()
                    exp_cell_s = _input_cell(in_txt_s)
                    exp_rows_s = _input_rows(in_txt_s)
                    hdr_s = _out_header(out_txt_s)
                    in_names_s = hdr_s["input_files"]
                    exp_bn = os.path.basename(in_p)
                    if hdr_s["n_runs"] != 1 or hdr_s["nat"] != len(exp_rows_s) or "CELL_PARAMETERS" in out_txt_s:
                        geom_why = "강체 SCF 출력의 실행 신원(n_runs)/원자 수/고정 셀 조건 위반"
                    elif (hdr_s["cell_A"] is None
                          or max(abs(x - y) for u, v in zip(hdr_s["cell_A"], exp_cell_s) for x, y in zip(u, v)) > CARRY_CELL_TOL_A):
                        geom_why = "강체 SCF 출력 머리의 셀 ≠ 입력 CELL_PARAMETERS"
                    elif (hdr_s["n_init_tables"] != 1 or hdr_s["init_sites"] is None
                          or len(hdr_s["init_sites"]) != len(exp_rows_s)
                          or [e for e, _ in hdr_s["init_sites"]] != [e for e, _ in exp_rows_s]
                          or max(abs(a - b) for (_, p1), (_, p2) in zip(hdr_s["init_sites"], exp_rows_s)
                                 for a, b in zip(p1, p2)) > CARRY_CELL_TOL_A):
                        geom_why = "강체 SCF 출력 초기 원자 종/좌표(Cartesian axes) ≠ 입력 또는 누락/중복"
                    elif not (len(in_names_s) == 1 and in_names_s[0] in (exp_bn, f"./{exp_bn}")):
                        geom_why = f"강체 SCF 출력 표시 입력명 불일치/누락 ({in_names_s} ≠ {exp_bn})"
                    elif (r.get("n_scf") != 1 or r.get("energy_nonfinite") or r.get("n_scf_headers", 0) > 1
                          or r.get("bfgs_converged") or r.get("max_steps") or r.get("n_final_energy_lines") != 0
                          or _has_later_ionic_trace(out_txt_s) or _pos_blocks(out_txt_s) or _POS_HDR_ANY.search(out_txt_s)):
                        geom_why = "강체 SCF 출력이 단일 고정 구조 SCF 가 아니다"
                    else:
                        geom_ok = True
            gates[f"output_geom_{t}"] = {
                "pass": geom_ok if ok1 else None,
                "note": geom_why or "강체 SCF 단일 실행 · 표시 입력명 · 셀 · 초기 원자 종/좌표 일치 (FO P1-4)",
            }
            if ok1 and geom_ok and "E_last_Ry" in r and t not in bad_ref:
                E[(t, "final")] = r["E_last_Ry"]
    for st in ("gb", "open"):
        if f"R1_converged_{st}" not in gates:
            gates[f"R1_converged_{st}"] = {"pass": False, "why": ["출력 없음"]}
    for t, s in by.items():
        if s["calc"] == "scf" and f"R1_converged_{t}" not in gates:
            gates[f"R1_converged_{t}"] = {"pass": False, "why": ["출력 없음"]}
    f0 = (first.get(gb) or {}).get("F")
    g1 = "통과" if f0 is not None and f0 <= G["G1_force_flag_eVA"] else (
        "표지" if f0 is not None and f0 <= G["G1_force_stop_eVA"] else "멈춤")
    gates["G1_force_first_scf"] = {"Fmax_eVA": f0, "state": g1, "rule": "입계 상태 첫 SCF 의 힘 (원자마다 벡터 크기 · 1 단계 G1 문턱 · 기준 그대로)"}
    # W^rigid — 개정 5 ②: ΔE(10, dipfield 없음)/A
    wrm = man.get("w_rigid") or {}
    wr, wr_why = None, None
    if wrm.get("source") == "강체 점":
        e10, e0_ = E.get((wrm["delta10_tag"], "final")), (first.get(wrm["delta0_tag"]) or {}).get("E")
        if e10 is not None and e0_ is not None:
            wr = _jm2(e10, e0_, A)
        else:
            wr_why = "δ 10 강체 점 (R1) 또는 입계 이완 첫 SCF 가 없다"
    elif wrm.get("source") == "1 단계":
        (e10, w1), (e0_, w0) = _stage1_energy(wrm["d10"]), _stage1_energy(wrm["d0"])
        if e10 is not None and e0_ is not None:
            wr = _jm2(e10, e0_, A)
        else:
            wr_why = w1 or w0
    else:
        wr_why = wrm.get("note", "W^rigid 정의 없음")
    wx = _jm2(E[(op, "final")], E[(gb, "final")], A) if (op, "final") in E and (gb, "final") in E else None
    rep["W_sep_rigid_J_m2"], rep["W_sep_relax_J_m2"] = wr, wx
    rep["W_sep_rigid_def"] = {"source": wrm.get("source"), "rule": wrm.get("rule"), "missing": wr_why}
    if wx is not None and wr is not None:
        gates["R3_sign"] = {"W_relax_minus_W_rigid_J_m2": wx - wr, "pass": wx > 0 and wx <= wr + G["R3_tol_J_m2"]}
    else:   # W^relax 가 없으면 R1 · R2 가 이미 걸렸다 (None) · W^relax 만 있고 W^rigid 가 없으면 부호를 못 본 채 값을 낼 수 없다 (걸림)
        gates["R3_sign"] = {"pass": None if wx is None else False, "note": "W^relax 또는 W^rigid 가 없다"}
    # R4 — 이완 뒤 stress SCF 한 번 (θ 개정 1 B · 개정 5) · 넘으면 c 두 점
    gb_out_sha = _sha_file(files[gb]["out"]) if os.path.exists(files[gb]["out"]) else None
    rep["R4_sigma_zz_GPa"] = rep["R4_correction_J_m2"] = rep["W_sep_relax_R4_after_J_m2"] = rep["W_sep_relax_cscan_J_m2"] = None
    r4rule = ("θ 개정 1 B R4 — 입계 이완 끝 구조에서 stress SCF 한 번 · σ_zz² c / (2 B) (B 21.7 GPa) ≤ 0.01 J/m² 면 그대로 · 넘으면 그 입계만 "
              "c × (1 ± 0.01) 두 점 (이온만 이완 · 2 차 맞춤) · 보정 전 · 후 같이 · stress SCF 가 메모리로 죽으면 N = 4 로 한 번")
    r4_flagged = False
    if stress_dir is None:
        gates["R4_pressure"] = {"pass": None, "state": "stress 없음", "rule": r4rule,
                                "note": "stress SCF 폴더를 안 줬다 — 입계 이완이 끝나면 prepare --stress → 돌린 뒤 read --relax --stress_dir"}
    else:
        main_pp_p = os.path.join(dirpath, "PSEUDO_SHA256")
        main_pp_sha = _sha_file(main_pp_p) if os.path.exists(main_pp_p) else None
        gb_in_p = files[gb]["in"]
        gb_in_txt = open(gb_in_p, encoding="utf-8").read() if os.path.exists(gb_in_p) else None
        gb_cell = _input_cell(gb_in_txt) if gb_in_txt is not None else None
        gb_fin = verified_fin.get(gb)
        ref_gb = (gb_cell, gb_fin) if (gb_cell is not None and gb_fin and len(gb_fin) == nat) else None
        st = _read_stress(stress_dir, gb_out_sha, man, main_pp_sha=main_pp_sha, ref_gb=ref_gb, gb_in_txt=gb_in_txt)
        r4_flagged = st.get("state") == "표지"
        g4 = dict(st, rule=r4rule)
        if "correction_J_m2" in st:
            rep["R4_sigma_zz_GPa"], rep["R4_correction_J_m2"] = st["sigma_zz_GPa"], st["correction_J_m2"]
            rep["W_sep_relax_R4_after_J_m2"] = None if wx is None else wx + st["correction_J_m2"]
        if cscan_dir is not None:
            stress_out_sha = ""
            s_tag = st.get("tag")
            if s_tag and os.path.exists(os.path.join(stress_dir, s_tag + ".out")):
                stress_out_sha = _sha_file(os.path.join(stress_dir, s_tag + ".out"))
            cs_ = _read_cscan(cscan_dir, gb_out_sha, man, E.get((gb, "final")), E.get((op, "final")), A, stress_out_sha,
                              ref_gb=ref_gb, main_pp_sha=main_pp_sha, gb_in_txt=gb_in_txt)
            g4["cscan"] = cs_
            rep["W_sep_relax_cscan_J_m2"] = cs_.get("W_after_J_m2") if cs_.get("pass") is not False else None
            if st.get("state") == "표지":
                g4["pass"], g4["state"] = cs_["pass"], cs_["state"]
        gates["R4_pressure"] = g4
    ro, f_op = res[op], first.get(op) or {}
    if by[op]["dipfield"] and ro["status"] == "없음":
        gates["R5_dipole"] = {"pass": None, "note": "열린 상태 출력 없음"}
    elif by[op]["dipfield"]:
        if ro.get("efield_last_Ry") is None:
            gates["R5_dipole"] = {"pass": False, "note": "열린 상태 입력은 dipfield 인데 출력에 'electric field correction' 줄이 없다"}
        else:
            e5 = abs(ro["efield_last_Ry"]) * RY_EV / A * EV_A2_TO_J_M2
            ef1 = f_op.get("efield")
            r5 = {"efield_corr_last_J_m2": e5,
                  "efield_corr_first_J_m2": None if ef1 is None else abs(ef1) * RY_EV / A * EV_A2_TO_J_M2,
                  "dipole_first": f_op.get("dipole"), "dipole_last": ro.get("dipole_last"),
                  "state": "표지" if e5 > G["R5_flag_J_m2"] else "기록"}
            dip_cfg = by[op].get("dipole") or man.get("dipole_open")
            fin_op = verified_fin.get(op)
            if dip_cfg and fin_op and len(fin_op) == nat:
                dc = _dip_clearance_check([p[2] for _, p in fin_op], dip_cfg["c_A"], dip_cfg["emaxpos"],
                                          dip_cfg["eopreg"], dip_cfg.get("min_clear_rule_A", DIP_MIN_CLEAR_A))
                r5["final_dip_region"] = dc
                r5["pass"] = dc["pass"]
                if not dc["pass"]:
                    r5["note"] = (f"열린 이완 끝 구조가 쌍극자 톱니 진공 여유를 어김 — 구간 안 핵 {dc['inside_atoms']} 개 · "
                                  f"최소 여유 {min(dc['clearance_A'].values()):.2f} Å < {dc['min_clear_rule_A']} Å (Q2)")
            elif dip_cfg and gates.get("R1_converged_open", {}).get("pass") is True:
                r5["pass"] = False
                r5["note"] = "열린 이완 끝 좌표가 없어 쌍극자 톱니 진공 여유를 확인할 수 없다 (Q2)"
            elif dip_cfg:
                r5["pass"] = None
            gates["R5_dipole"] = r5
    else:
        gates["R5_dipole"] = {"state": "해당 없음 (열린 상태 dipfield 아님)"}
    ref = man.get("ref_wad_xie_J_m2")
    gates["setting_check"] = {"ref_wad_xie_J_m2": ref, "ref_wad_xie_stage1_J_m2": man.get("ref_wad_xie_stage1_J_m2"),
                              "pass": None if (ref is None or wx is None) else abs(wx - ref) <= G["setting_tol_J_m2"],
                              "rule": "|W^relax − Xie W_ad| ≤ 0.10 J/m² · 넘으면 멈추고 설정을 본다 (판정 아님)"}
    ctl = man.get("control")
    if ctl:   # 개정 5 ⑨ — 총에너지끼리 · dipfield 보정 에너지는 R5 칸에 따로 (빼지 않는다)
        rows, okc = [], True
        for p in ctl["pairs"]:
            kind = p.get("ref_kind", "stage1")
            row = {"tag": p["tag"], "ref_tag": p["ref_tag"], "ref_kind": kind}
            if kind == "stage1":
                eref, why = _stage1_energy(p)
            else:
                eref = E.get((p["ref_tag"], "final"))
                why = None if eref is not None else "기준 상태 (같은 계 강체 δ 10) 가 R1 을 못 넘었거나 출력 없음"
            fi = first.get(p["tag"])
            if eref is None:
                row["note"], okc = why, False
            elif fi is None:
                row["note"], okc = "첫 SCF 없음", False
            else:
                row["dE_meV"] = (fi["E"] - eref) * RY_EV * 1000.0
                row["R5_efield_corr_first_meV"] = None if fi.get("efield") is None else fi["efield"] * RY_EV * 1000.0
                okc = okc and abs(row["dE_meV"]) <= ctl["tol_meV_per_cell"]
            rows.append(row)
        gates["control_job"] = {"pairs": rows, "tol_meV_per_cell": ctl["tol_meV_per_cell"], "pass": okc,
                                "rule": ctl.get("rule", "|ΔE| ≤ 2 meV/셀"), "on_fail": "멈추고 설정 점검"}
    g2m = man.get("g2") or {}
    if g2m.get("source") == "강체 점":
        t8, t10 = g2m["tags"]
        e8, e10 = E.get((t8, "final")), E.get((t10, "final"))
        if e8 is None or e10 is None or wr is None:
            gates["G2_plateau"] = {"pass": False, "note": f"{t8} · {t10} (R1) 또는 W^rigid 가 없다"}
        else:
            dpl = abs(_jm2(e10, e8, A))   # |ΔE(10)/A − ΔE(8)/A| — 같은 E(0) 이 빠진다
            gates["G2_plateau"] = {"diff_J_m2": dpl, "deltas_A": g2m.get("deltas_A"), "W_rigid_J_m2": wr, "rigid_dipfield": False,
                                   "pass": dpl <= G["G2_plateau_abs_J_m2"] and dpl <= G["G2_plateau_rel"] * abs(wr),
                                   "rule": g2m.get("rule")}
    elif g2m.get("source") == "1 단계 판독":
        gp = os.path.join(_repo_root(), g2m["path"])
        if not os.path.exists(gp) or _sha_file(gp) != g2m["sha256"]:
            gates["G2_plateau"] = {"pass": False, "note": "빌릴 판독 없음 또는 sha256 불일치"}
        else:
            gates["G2_plateau"] = {"pass": json.load(open(gp, encoding="utf-8"))["gates"]["G2_plateau"]["pass"], "label": g2m["label"]}
    else:
        gates["G2_plateau"] = {"pass": None, "note": g2m.get("note", "G2 정보 없음")}
    # 이완 전후 RMSD (시작 = 원 입력 · 이어 붙인 다시 돌리기면 그 원 입력) · 끝 구조 (load_structure 꼴) · D3 사후
    rep["rmsd"], rep["final_structures"], geoms = {}, {}, {}
    for t in (gb, op):
        si = by[t].get("start_in")
        ip = os.path.join(_repo_root(), si["in"]) if si else files[t]["in"]
        if not os.path.exists(ip) or (si and _sha_file(ip) != si["in_sha256"]):
            rep["rmsd"][t] = None   # 입력이 없으면 inputs_sha256 · carried_sha256 이 이미 걸렸다
            continue
        els, p0, cell = _input_geom(ip)
        geoms[(t, "start")] = (els, p0, cell)
        fin = verified_fin.get(t)
        if res[t]["status"] == "없음" or not fin or [e for e, _ in fin] != els:
            rep["rmsd"][t] = None
            continue
        p1 = [p for _, p in fin]
        mcell = [list(v) for v in cell]
        r_, mx = _rmsd(mcell, p0, p1)
        rep["rmsd"][t] = {"rmsd_A": r_, "max_A": mx}
        geoms[(t, "final")] = (els, p1, cell)
        to_f = _frac_inplane(mcell)
        rep["final_structures"][t] = {"lattice": {"matrix": cell},
                                      "sites": [{"species": [{"element": e, "occu": 1.0}], "abc": to_f(p)} for e, p in zip(els, p1)]}
    if want_d3:
        e3, note = d3_geoms(geoms)
        rep["d3_note"] = note
        if e3:
            have0 = (op, "start") in e3 and (gb, "start") in e3
            rep["W_sep_rigid_D3_J_m2"] = None if (wr is None or not have0) else wr + _jm2(e3[(op, "start")], e3[(gb, "start")], A)
            have = (op, "final") in e3 and (gb, "final") in e3
            rep["W_sep_relax_D3_J_m2"] = None if (wx is None or not have) else wx + _jm2(e3[(op, "final")], e3[(gb, "final")], A)
    stops = [k for k, v in gates.items() if v.get("pass") is False or v.get("state") == "멈춤"]
    unseen = [k for k, v in gates.items() if "pass" in v and v["pass"] is None]
    rep["unseen_gates"] = unseen   # 못 봄 (None) ≠ 통과 — 판정 줄에 이름으로 남긴다
    rep["verdict"] = ("게이트 통과" if not stops else "게이트 걸림: " + " · ".join(stops)) + (
        " (못 본 게이트: " + " · ".join(unseen) + ")" if unseen else "")
    target_val = rep.get("W_sep_relax_cscan_J_m2" if r4_flagged else "W_sep_relax_J_m2")
    r5_ok = gates["R5_dipole"].get("pass") is not False and gates["R5_dipole"].get("pass") is not None
    mandatory_ok = (
        not stops and not unseen
        and gates["inputs_sha256"].get("pass") is True
        and gates["runner_status"].get("pass") is True
        and gates["R0_mem"].get("pass") is True
        and gates["R1_converged_gb"].get("pass") is True
        and gates["R1_converged_open"].get("pass") is True
        and gates["R2_force_gb"].get("pass") is True
        and gates["R2_force_open"].get("pass") is True
        and (gates.get("output_geom_gb") or {}).get("pass") is True
        and (gates.get("output_geom_open") or {}).get("pass") is True
        and gates["R3_sign"].get("pass") is True
        and gates["R4_pressure"].get("pass") is True
        and r5_ok
        and target_val is not None and math.isfinite(target_val)
    )
    if mandatory_ok:
        if r4_flagged:   # 개정 6 (B 결정 4) — R4 표지 시 DEM 입력 칸을 c 두 점 보정값 (W_sep_relax_cscan) 으로 옮긴다
            rep["dem_input"] = {
                "eligible": True, "quantities": ["W_sep_relax_cscan"],
                "note": "개정 6 (B 결정 4) — 필수 게이트 전부 통과 + R4 표지 c 두 점 범위 내 최소 → 요약 CSV 의 dem_input 'yes' = W_sep_relax_cscan 하나",
            }
        else:
            rep["dem_input"] = {
                "eligible": True, "quantities": ["W_sep_relax"],
                "note": "카드 개정 3 보고_꼴 — 필수 게이트 전부 통과 → 요약 CSV 의 dem_input 'yes' = W_sep_relax 한 줄",
            }
    else:
        why_no = (stops + unseen) or ["target_value_missing"]
        rep["dem_input"] = {
            "eligible": False, "quantities": [], "blocked_by": why_no,
            "note": f"필수 게이트 미통과/미결 ({' · '.join(why_no)}) — DEM 기계 전달 불가 (모든 열 dem_input=no)",
        }
    dem_set = set(rep["dem_input"]["quantities"])
    rep["definitions"] = {
        q: {"unit": u, "definition": dfn, "dipfield": dl, "dem_input": "yes" if q in dem_set else "no"}
        for q, u, dfn, dl, _, _ in RELAX_SUMMARY_ROWS
    }
    return (rep, first) if with_first else rep


def _rmsd_of(r, st):
    return (r.get("rmsd", {}).get((r.get("state_tags") or {}).get(st)) or {}).get("rmsd_A")


RELAX_SUMMARY_COLS = ("quantity", "value", "unit", "definition", "dipfield", "dem_input")

RELAX_SUMMARY_ROWS = (  # (양 · 단위 · 정의 (ASCII) · dipfield 설정 · DEM 입력 · 값 꺼내기) — 카드 개정 3 보고_꼴 · 개정 5 · θ 개정 1 B · P1-5
    ("W_sep_relax", "J/m^2", "[E(open, relaxed, dipfield=on) - E(boundary, relaxed, dipfield=off)] / A, PBE (no vdW); a value only when "
     "R1 and R2 (QE force component) pass for both states", "open=on,gb=off", "yes", lambda r: r.get("W_sep_relax_J_m2")),
    ("W_sep_rigid", "J/m^2", "Delta E(10 A)/A without dipfield: rigid delta 10 point minus the boundary first SCF (111, 110) or the "
     "stage-1 delta 10 and delta 0 points (010)", "off", "no", lambda r: r.get("W_sep_rigid_J_m2")),
    ("G2_plateau_diff", "J/m^2", "|Delta E(10)/A - Delta E(8)/A| of the two rigid points (no dipfield); stage-1 G2 thresholds",
     "off", "no", lambda r: r.get("gates", {}).get("G2_plateau", {}).get("diff_J_m2")),
    ("R4_sigma_zz", "GPa", "sigma_zz of the stress SCF (tstress, one SCF, dipfield=off) on the relaxed boundary structure", "off", "no",
     lambda r: r.get("R4_sigma_zz_GPa")),
    ("R4_correction", "J/m^2", "sigma_zz^2 c / (2 B), B = 21.7 GPa (gate R4 passes if <= 0.01)", "off", "no",
     lambda r: r.get("R4_correction_J_m2")),
    ("W_sep_relax_R4_after", "J/m^2", "W_sep_relax (open dipfield=on, gb dipfield=off) + R4_correction (pressure estimate; gate R4 reports before and after)",
     "open=on,gb=off", "no", lambda r: r.get("W_sep_relax_R4_after_J_m2")),
    ("W_sep_relax_cscan", "J/m^2", "[E(open, relaxed, dipfield=on) - E_min] / A, E_min of a quadratic E(c) through c x 0.99, c, c x 1.01 "
     "(ions-only relax, dipfield=off); only when the R4 correction exceeds 0.01", "open=on,gb=off", "no", lambda r: r.get("W_sep_relax_cscan_J_m2")),
    ("W_sep_relax_D3", "J/m^2", "W_sep_relax (open dipfield=on, gb dipfield=off) + [E_D3(open) - E_D3(boundary)] / A on the relaxed PBE geometries; "
     "D3(BJ) PBE two-body, post hoc, outside every gate", "open=on,gb=off", "no", lambda r: r.get("W_sep_relax_D3_J_m2")),
    ("W_sep_rigid_D3", "J/m^2", "W_sep_rigid (without dipfield) + D3(BJ) two-body difference of the delta 10 and delta 0 start geometries; post hoc",
     "off", "no", lambda r: r.get("W_sep_rigid_D3_J_m2")),
    ("R5_efield_correction", "J/m^2", "|electric field correction| of the relaxed open state (dipfield=on) / A (flag if > 0.005); not subtracted",
     "on", "no", lambda r: r.get("gates", {}).get("R5_dipole", {}).get("efield_corr_last_J_m2")),
    ("RMSD_boundary", "A", "RMS displacement of the boundary state (dipfield=off), start to relaxed (in-plane minimum image)", "off", "no",
     lambda r: _rmsd_of(r, "gb")),
    ("RMSD_open", "A", "RMS displacement of the open state (dipfield=on), start to relaxed (in-plane minimum image)", "on", "no",
     lambda r: _rmsd_of(r, "open")),
)


def _atomic_write_text(path, content, encoding="utf-8", newline=None):
    """배타 생성 임시파일(tempfile.mkstemp · O_CREAT|O_EXCL)로 쓴 뒤 os.replace 로 원자적 교체 (GA P2-3)."""
    import tempfile
    parent = os.path.dirname(os.path.abspath(path)) or "."
    base = os.path.basename(path)
    fd, tmp = tempfile.mkstemp(prefix=f".{base}.", suffix=".tmp", dir=parent)
    try:
        with os.fdopen(fd, "w", encoding=encoding, newline=newline) as fh:
            fh.write(content)
        os.replace(tmp, path)
    except BaseException:
        try:
            if os.path.lexists(tmp):
                os.unlink(tmp)
        except OSError:
            pass
        raise


def write_relax_summary_csv(rep, path):
    """한 줄 한 양 CSV (RELAX_SUMMARY_COLS · ASCII · dipfield 열 포함) — 필수 게이트 전부 통과 시에만 dem_input 'yes' 한 줄 (미결 · 걸림이면 모든 열 'no') ·
    W 가 하나도 없거나 비유한 값이 있으면 기존 낡은 CSV 를 제거하고 발행하지 않는다."""
    if rep.get("W_sep_relax_J_m2") is None and rep.get("W_sep_rigid_J_m2") is None:
        if path and os.path.lexists(path):
            os.unlink(path)
        return False
    di = rep.get("dem_input") or {}
    dem_qs = set(di.get("quantities") or ()) if di.get("eligible") is True else set()
    if len(dem_qs) > 1:
        dem_qs = set()
    rows_out = []
    for q, u, dfn, dip_lbl, _, get in RELAX_SUMMARY_ROWS:
        val = get(rep)
        if isinstance(val, float) and not math.isfinite(val):
            if path and os.path.lexists(path):
                os.unlink(path)
            raise ValueError(f"요약 CSV 비유한 값 거부: {q}={val}")
        is_dem = (q in dem_qs) and (val is not None)
        rows_out.append([q, _cell(val, "%.6g"), u, dfn, dip_lbl, "yes" if is_dem else "no"])
    import io
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(RELAX_SUMMARY_COLS)
    for row in rows_out:
        w.writerow(row)
    _atomic_write_text(path, buf.getvalue(), encoding="ascii", newline="")
    return True


# ── selftest ─────────────────────────────────────────────────────────────────
def _fake_out(e_ry, conv=True, done=True, force=0.001, ram="9.50 GB"):
    s = f"     Estimated max dynamical RAM per process >       {ram}\n"
    s += "     convergence has been achieved in  18 iterations\n" if conv else "     convergence NOT achieved after 300 iterations: stopping\n"
    s += f"!    total energy              =   {e_ry:.8f} Ry\n"
    s += f"     atom    1 type  1   force =     {force:.8f}    0.00000000    0.00000000\n"
    s += "     JOB DONE.\n" if done else ""
    return s


def selftest():
    import tempfile
    ok = bad = 0

    def chk(name, cond):
        nonlocal ok, bad
        if cond:
            ok += 1
        else:
            bad += 1
            print("FAIL", name)

    T = tempfile.mkdtemp()
    st = {"lattice": {"matrix": [[10.0, 0, 0], [0, 8.0, 0], [0, 0, 20.0]]},
          "sites": [{"species": [{"element": "Li", "occu": 1}], "abc": [0.1, 0.1, 0.05]},
                    {"species": [{"element": "S", "occu": 1}], "abc": [0.5, 0.5, 0.95]},
                    {"species": [{"element": "P", "occu": 1}], "abc": [0.3, 0.3, 0.5]},
                    {"species": [{"element": "Cl", "occu": 1}], "abc": [0.7, 0.2, 1.02]}]}
    src = os.path.join(T, "x.json")
    json.dump({"relaxed_structures": st}, open(src, "w"))
    man = prepare(src, "x", os.path.join(T, "run"), ref_wad=0.28)
    chk("점 수 15 + 탐침 2", len(man["points"]) == 17)
    chk("넓이 80", abs(man["area_A2"] - 80.0) < 1e-9)
    chk("k 주 2 3 1 · 탐침 3 4 1", man["points"][0]["k"] == [2, 3, 1] and man["points"][-1]["k"] == [3, 4, 1])
    t10 = open(os.path.join(T, "run", man["points"][14]["tag"] + ".in")).read()
    chk("δ 10 → c 30", "0.0000000000  0.0000000000  30.0000000000" in t10)
    chk("좌표는 그대로 (abc 1.02 → 0.02 로 접힘)", "Cl  7.0000000000  1.6000000000  0.4000000000" in t10)
    chk("local-TF", "mixing_mode  = 'local-TF'" in t10)
    chk("SHA256SUMS 17 줄", len(open(os.path.join(T, "run", "SHA256SUMS")).read().strip().split("\n")) == 17)
    # 음성: 기울어진 c · 부분 점유 · 모르는 원소
    for nm, mod in (("기울어진 c", lambda s: s["lattice"].update(matrix=[[10, 0, 0], [0, 8, 0], [1.0, 0, 20]])),
                    ("부분 점유", lambda s: s["sites"][0]["species"][0].update(occu=0.5)),
                    ("모르는 원소", lambda s: s["sites"][0]["species"][0].update(element="Na"))):
        s2 = json.loads(json.dumps(st))
        mod(s2)
        p2 = os.path.join(T, "bad.json")
        json.dump({"relaxed_structures": s2}, open(p2, "w"))
        try:
            prepare(p2, "bad", os.path.join(T, "bad"))
            chk("음성 " + nm + " 거부", False)
        except ValueError:
            chk("음성 " + nm + " 거부", True)
    # 판독: 가짜 UBER 곡선 (W 0.5 J/m² · l 0.8 Å) → 되찾는가
    W, l, A = 0.5, 0.8, 80.0
    run = os.path.join(T, "run")
    e0 = -1000.0
    for p in man["points"]:
        d = p["delta_A"]
        y = W * (1 - (1 + d / l) * math.exp(-d / l))
        e = e0 + y / EV_A2_TO_J_M2 * A / RY_EV + (0.0002 / EV_A2_TO_J_M2 * A / RY_EV if p["kind"] == "kprobe" and d > 0 else 0.0)
        open(os.path.join(run, p["tag"] + ".out"), "w").write(_fake_out(e))
    rep = read(run)
    chk("양성 판정 통과", rep["verdict"] == "게이트 통과")
    chk("W 되찾음", abs(rep["uber"]["W_J_m2"] - W) < 2e-3)
    chk("l 되찾음", abs(rep["uber"]["l_A"] - l) < 2e-3)
    chk("T_max = W/(e l) × 10", abs(rep["uber"]["T_max_GPa"] - W / (math.e * l) * 10) < 0.01)
    chk("고원 W_sep 강체", rep["W_sep_rigid_J_m2"] is not None and abs(rep["W_sep_rigid_J_m2"] - W * (1 - (1 + 12.5) * math.exp(-12.5))) < 1e-6)
    chk("k 탐침 통과", rep["gates"]["kprobe"]["pass"] is True)
    # 개정 2 판독 출력 — 점마다 ΔE_UBER · 잔차 · in_fit · RMSE · 구조 메타 · δ_c 두 정의 · CSV 둘
    pt = rep["points"]
    fm = {p["delta_A"]: p["in_fit"] for p in pt}
    chk("in_fit = δ ≤ 6 (6.0 포함 · 8 · 10 제외 · 13 점)", fm[6.0] is True and fm[8.0] is False and fm[10.0] is False
        and sum(fm.values()) == 13)
    chk("ΔE_UBER 채움 · 잔차 ≈ 0 (가짜 곡선 = UBER)", all(p["dE_uber_J_m2"] is not None for p in pt)
        and max(abs(p["resid_J_m2"]) for p in pt) < 1e-6)
    u = rep["uber"]
    chk("RMSE 맞춤 · 전체 ≈ 0 · G4 기록에 RMSE · 점 수", u["RMSE_fit_J_m2"] < 1e-6 and u["RMSE_all_J_m2"] < 1e-6
        and rep["gates"]["G4_uber"]["n_fit"] == 13 and rep["gates"]["G4_uber"]["RMSE_fit_J_m2"] == u["RMSE_fit_J_m2"])
    chk("δ_c99 = 6.638 l", abs(u["delta_c99_A"] - UBER_C99 * u["l_A"]) < 1e-9)
    chk("δ_c 선형 = T_max / K_n = l/e (δ_c99 와 다름)", abs(u["delta_c_lin_A"] - u["T_max_GPa"] / u["K_n_GPa_per_A"]) < 1e-9
        and abs(u["delta_c_lin_A"] - u["l_A"] / math.e) < 1e-9 and u["delta_c_lin_A"] < u["delta_c99_A"] / 10)
    s = rep["structure"]
    chk("구조 메타 = manifest (sha256 · 저장소 · 원자 수 · 조성 · 넓이 · c)",
        all(s.get(k) == man[k] for k in ("name", "source", "source_sha256", "source_repo", "nat", "composition", "area_A2",
                                          "c0_A", "open_interface")) and "missing" not in s and s["boundary"] == BOUNDARY_KIND)
    chk("계산 조건 · k 주/탐침", rep["settings"] == SETTINGS and rep["k"] == {"main": [2, 3, 1], "probe": [3, 4, 1]})
    pc, sc = os.path.join(T, "pts.csv"), os.path.join(T, "sum.csv")
    chk("점 CSV 씀", write_points_csv(rep, pc))
    rows = list(csv.reader(open(pc)))
    chk("점 CSV 머리 = 개정 2 순서 · 15 줄", rows[0] == ["delta_A", "dE_per_A_J_m2", "dE_uber_J_m2", "resid_J_m2", "in_fit",
                                                   "T_num_GPa", "T_uber_GPa"] and len(rows) == 16)
    chk("점 CSV in_fit 1/0 · UBER 칸 채움 · 양 끝 T_num 비움", [r[4] for r in rows[1:]] == ["1"] * 13 + ["0"] * 2
        and all(r[2] and r[3] and r[6] for r in rows[1:]) and rows[1][5] == "" and rows[-1][5] == "")
    chk("요약 CSV 씀", write_summary_csv(rep, sc))
    srows = list(csv.DictReader(open(sc)))
    sm = {r["quantity"]: r for r in srows}
    chk("요약 CSV 열 · 줄 = 정의표", list(srows[0].keys()) == list(SUMMARY_COLS)
        and [r["quantity"] for r in srows] == [q[0] for q in SUMMARY_ROWS])
    chk("요약 CSV dem_input yes 는 W_sep_rigid 하나", [r["quantity"] for r in srows if r["dem_input"] == "yes"] == ["W_sep_rigid"]
        and all(r["dem_input"] in ("yes", "no") for r in srows))
    chk("요약 W_sep_rigid = 판독값 · 하한 칸 비움", abs(float(sm["W_sep_rigid"]["value"]) - rep["W_sep_rigid_J_m2"]) < 1e-6
        and sm["W_sep_rigid_lower_bound"]["value"] == "")
    chk("요약 δ_c 두 줄 따로 · T_n,max · K_n 은 값 있고 no",
        abs(float(sm["delta_c99"]["value"]) - u["delta_c99_A"]) < 1e-4
        and abs(float(sm["delta_c_lin"]["value"]) - u["delta_c_lin_A"]) < 1e-4
        and sm["T_n_max_int"]["value"] != "" and sm["T_n_max_int"]["dem_input"] == "no" and sm["K_n_int"]["dem_input"] == "no")
    chk("JSON 정의표 = 요약 CSV 줄 · DEM 입력 W 하나", set(rep["definitions"]) == set(sm)
        and rep["dem_input"]["quantities"] == ["W_sep_rigid"] and set(rep["definitions_points_csv"]) == set(POINT_CSV_COLS))
    chk("JSON 직렬화 (NaN 없음)", bool(json.dumps(rep, ensure_ascii=False, allow_nan=False)))
    # D3 부 곡선 — 가짜 D3 에너지로 경로만 본다 (simple-dftd3 없이)
    real_d3 = globals()["d3_energies"]
    try:
        globals()["d3_energies"] = lambda dp, ps: ({p["tag"]: 0.0 for p in ps}, "가짜 D3 (0)")
        r3 = read(run, want_d3=True)
        chk("D3 0 → D3 UBER = PBE UBER · RMSE 둘", "state" not in r3["uber_d3"] and abs(r3["uber_d3"]["W_J_m2"] - W) < 2e-3
            and r3["uber_d3"]["RMSE_all_J_m2"] < 1e-6)
        spike = 0.5 / EV_A2_TO_J_M2 * A / RY_EV
        globals()["d3_energies"] = lambda dp, ps: ({p["tag"]: spike if p["delta_A"] == 1.0 else 0.0 for p in ps},
                                                   "가짜 D3 (δ 1 에 +0.5)")
        r3 = read(run, want_d3=True)
        chk("음성 D3 맞춤 R² < 0.99 → D3 UBER 비움 · PBE 판정 그대로", r3["uber_d3"].get("state", "").startswith("맞춤 실패")
            and "W_J_m2" not in r3["uber_d3"] and r3["verdict"] == "게이트 통과")
    finally:
        globals()["d3_energies"] = real_d3
    # D3 실제 호출 — simple-dftd3 가 있을 때만 (없으면 건너뛰고 셈에 안 넣는다). 가짜 D3 로는 못 잡는 길이다:
    # 12-08 판독 전 시험에서 리스트를 넘겨 dftd3 1.6.0 이 죽었다. 기준 = 같은 기하 (selftest 구조 · δ 0) 를 직접 불러
    # Bohr · Ha 로 셈한 값의 2 배 (Ry) · 열면 (δ 10) 분산 인력이 준다.
    try:
        import numpy as np
        from dftd3.interface import DispersionModel, RationalDampingParam
        have_d3 = True
    except Exception:  # noqa: BLE001
        have_d3 = False
        print("  ℹ D3 실제 호출 — simple-dftd3 없음 · 건너뜀 (셈에 안 넣음)")
    if have_d3:
        p0, p10 = man["points"][0], man["points"][14]
        try:
            d3r, _ = d3_energies(run, [p0, p10])
            err = None
        except Exception as e:  # noqa: BLE001
            d3r, err = None, f"{type(e).__name__}: {e}"
        chk(f"D3 실제 호출 — 두 점 다 유한 실수 ({err or 'ok'})", d3r is not None
            and all(isinstance(d3r.get(q["tag"]), float) and math.isfinite(d3r[q["tag"]]) for q in (p0, p10)))
        bo = 0.529177210903
        ref = DispersionModel(np.array([3, 16, 15, 17]), np.array([[1.0, 0.8, 1.0], [5.0, 4.0, 19.0], [3.0, 2.4, 10.0],
                                                                  [7.0, 1.6, 0.4]]) / bo,
                              np.array([[10.0, 0, 0], [0, 8.0, 0], [0, 0, 20.0]]) / bo, periodic=np.array([True, True, True]))
        e_ref = ref.get_dispersion(RationalDampingParam(method="pbe"), grad=False)["energy"] * 2.0
        chk("D3 실제 호출 — δ 0 = 같은 기하 직접 호출 (Bohr · Ha × 2 = Ry · 2 체 · method 이름이면 ATM 끔)", d3r is not None and abs(d3r[p0["tag"]] - e_ref) < 1e-10)
        chk("D3 실제 호출 — 열면 분산 인력이 준다 (E_D3(δ 10) > E_D3(δ 0))", d3r is not None and d3r[p10["tag"]] > d3r[p0["tag"]])
        try:
            r3d = read(run, want_d3=True)
            dd = r3d["d3_curve_J_m2"][-1] - r3d["points"][-1]["dE_per_A_J_m2"]
            want = (d3r[p10["tag"]] - d3r[p0["tag"]]) * RY_EV / A * EV_A2_TO_J_M2
        except Exception:  # noqa: BLE001
            dd = want = None
        chk("D3 실제 호출 — 부 곡선 = PBE + (E_D3(δ) − E_D3(0))/A · 열면 W 가 는다", dd is not None and want is not None
            and dd > 0 and abs(dd - want) < 1e-9)
    # 음성 1: 한 점 미수렴 → 곡선 없음
    tg = man["points"][5]["tag"]
    good = open(os.path.join(run, tg + ".out")).read()
    open(os.path.join(run, tg + ".out"), "w").write(good.replace("convergence has been achieved", "convergence NOT achieved"))
    rep = read(run)
    chk("음성 미수렴 → G3 걸림 · 곡선 없음", rep["gates"]["G3_converged"]["pass"] is False and not rep["points"])
    pc2 = os.path.join(T, "none.csv")
    chk("음성 곡선 없음 → CSV 둘 다 안 씀 · 구조 메타는 남음", not write_points_csv(rep, pc2) and not write_summary_csv(rep, pc2)
        and not os.path.exists(pc2) and rep["structure"]["source_sha256"] == man["source_sha256"])
    open(os.path.join(run, tg + ".out"), "w").write(good)
    # 음성 2: JOB DONE 없음
    open(os.path.join(run, tg + ".out"), "w").write(good.replace("JOB DONE", "JOB"))
    chk("음성 미완 → G3 걸림", read(run)["gates"]["G3_converged"]["pass"] is False)
    open(os.path.join(run, tg + ".out"), "w").write(good)
    # 음성 3: 고원 실패 (마지막 점을 0.02 J/m² 더 올림) → 하한으로만
    last = man["points"][14]["tag"]
    lg = open(os.path.join(run, last + ".out")).read()
    e_last = float(_E.findall(lg)[-1]) + 0.02 / EV_A2_TO_J_M2 * A / RY_EV
    open(os.path.join(run, last + ".out"), "w").write(_fake_out(e_last))
    rep = read(run)
    chk("음성 고원 실패 → G2 걸림 · 하한", rep["gates"]["G2_plateau"]["pass"] is False and rep["W_sep_rigid_J_m2"] is None
        and rep["W_sep_rigid_lower_bound_J_m2"] is not None)
    write_summary_csv(rep, sc)
    sm = {r["quantity"]: r for r in csv.DictReader(open(sc))}
    chk("음성 고원 실패 → 요약 W_sep_rigid 비움 · 하한 줄에만 값 · yes 는 W_sep_rigid 그대로",
        sm["W_sep_rigid"]["value"] == "" and sm["W_sep_rigid_lower_bound"]["value"] != ""
        and sm["W_sep_rigid"]["dem_input"] == "yes" and sm["W_sep_rigid_lower_bound"]["dem_input"] == "no")
    open(os.path.join(run, last + ".out"), "w").write(lg)
    # 음성 4: δ=0 잔류 힘 0.5 eV/Å → 멈춤
    t0 = man["points"][0]["tag"]
    g0 = open(os.path.join(run, t0 + ".out")).read()
    open(os.path.join(run, t0 + ".out"), "w").write(_fake_out(float(_E.findall(g0)[-1]), force=0.5 / RYBOHR_TO_EVA))
    rep = read(run)
    chk("음성 힘 0.5 → G1 멈춤", rep["gates"]["G1_force_delta0"]["state"] == "멈춤" and rep["verdict"] != "게이트 통과")
    open(os.path.join(run, t0 + ".out"), "w").write(g0)
    # 음성 5: 메모리 견적 30 GB → G0 걸림
    open(os.path.join(run, t0 + ".out"), "w").write(g0.replace("9.50 GB", "30.00 GB"))
    chk("음성 메모리 30 GB → G0 걸림", read(run)["gates"]["G0_mem"]["pass"] is False)
    open(os.path.join(run, t0 + ".out"), "w").write(g0)
    # 음성 6: W_sep 이 Xie 기준보다 0.1 낮음 → G5 걸림
    man2 = json.load(open(os.path.join(run, "manifest.json")))
    man2["ref_wad_xie_J_m2"] = 0.62
    json.dump(man2, open(os.path.join(run, "manifest.json"), "w"), ensure_ascii=False)
    chk("음성 G5 (기준 0.62 > W 0.5 + 0.05)", read(run)["gates"]["G5_sanity"]["pass"] is False)
    man2["ref_wad_xie_J_m2"] = 0.28
    json.dump(man2, open(os.path.join(run, "manifest.json"), "w"), ensure_ascii=False)
    # 음성 7: k 탐침이 0.05 J/m² 어긋남 → 걸림
    kt = man["points"][-1]["tag"]
    kg = open(os.path.join(run, kt + ".out")).read()
    open(os.path.join(run, kt + ".out"), "w").write(_fake_out(float(_E.findall(kg)[-1]) + 0.05 / EV_A2_TO_J_M2 * A / RY_EV))
    chk("음성 k 탐침 0.05 → 걸림", read(run)["gates"]["kprobe"]["pass"] is False)
    open(os.path.join(run, kt + ".out"), "w").write(kg)
    # 음성 8: 맞춤 구간 안 점 (δ 1) +0.01 J/m² → RMSE 맞춤이 오르고 그 점 잔차가 가장 크고 양수 (원자료 − UBER)
    t4 = man["points"][4]["tag"]
    g4o = open(os.path.join(run, t4 + ".out")).read()
    open(os.path.join(run, t4 + ".out"), "w").write(_fake_out(float(_E.findall(g4o)[-1]) + 0.01 / EV_A2_TO_J_M2 * A / RY_EV))
    rep = read(run)
    g4p = rep["gates"]["G4_uber"]["pass"] is True
    pt = rep["points"]
    rr = [abs(p["resid_J_m2"]) for p in pt] if g4p else [0.0]
    chk("음성 δ 1 +0.01 → RMSE 맞춤 오름 · 그 점 잔차 최대 · 양수", g4p and rep["uber"]["RMSE_fit_J_m2"] > 1e-3
        and rr.index(max(rr)) == 4 and pt[4]["resid_J_m2"] > 0)
    fp = [(p["delta_A"], p["dE_per_A_J_m2"]) for p in pt if p["in_fit"]]
    chk("RMSE 맞춤 = 맞춤 점의 √(Σ잔차²/n)", g4p and abs(rep["uber"]["RMSE_fit_J_m2"] - rmse(
        [d for d, _ in fp], [y for _, y in fp], rep["uber"]["W_J_m2"], rep["uber"]["l_A"])) < 1e-12)
    open(os.path.join(run, t4 + ".out"), "w").write(g4o)
    # 음성 9: 맞춤 구간 밖 점 (δ 8) +0.003 J/m² → RMSE 맞춤은 그대로 · RMSE 전체만 오른다 (= 0.003/√15)
    t8 = man["points"][13]["tag"]
    g8o = open(os.path.join(run, t8 + ".out")).read()
    open(os.path.join(run, t8 + ".out"), "w").write(_fake_out(float(_E.findall(g8o)[-1]) + 0.003 / EV_A2_TO_J_M2 * A / RY_EV))
    rep = read(run)
    chk("음성 δ 8 +0.003 → RMSE 맞춤 그대로 · 전체 = 0.003/√15", rep["verdict"] == "게이트 통과"
        and rep["uber"]["RMSE_fit_J_m2"] < 1e-6 and abs(rep["uber"]["RMSE_all_J_m2"] - 0.003 / math.sqrt(15)) < 1e-6)
    open(os.path.join(run, t8 + ".out"), "w").write(g8o)
    # 음성 10: δ 1 에 +0.5 J/m² (맞춤 실패) → G4 걸림 · UBER 칸 · 요약 UBER 줄 비움 · 원자료 · in_fit · W_sep 은 남음
    open(os.path.join(run, t4 + ".out"), "w").write(_fake_out(float(_E.findall(g4o)[-1]) + 0.5 / EV_A2_TO_J_M2 * A / RY_EV))
    rep = read(run)
    pt = rep["points"]
    chk("음성 맞춤 실패 → G4 걸림 · UBER 칸 비움 (dE_uber · resid · T_uber)", rep["gates"]["G4_uber"]["pass"] is False
        and "G4_uber" in rep["verdict"] and "state" in rep["uber"] and len(pt) == 15
        and all(p["dE_uber_J_m2"] is None and p["resid_J_m2"] is None and p["T_uber_GPa"] is None for p in pt)
        and sum(p["in_fit"] for p in pt) == 13 and rep["W_sep_rigid_J_m2"] is not None)
    write_points_csv(rep, pc)
    rows = list(csv.reader(open(pc)))
    chk("음성 맞춤 실패 → 점 CSV UBER 열 비움 · 원자료 열 채움",
        len(rows) == 16 and all(r[2] == "" and r[3] == "" and r[6] == "" and r[1] != "" for r in rows[1:]))
    write_summary_csv(rep, sc)
    sm = {r["quantity"]: r for r in csv.DictReader(open(sc))}
    chk("음성 맞춤 실패 → 요약 UBER 줄 비움 · W_sep_rigid 는 남음",
        all(sm[q]["value"] == "" for q in ("UBER_W", "UBER_l", "UBER_R2", "UBER_RMSE_fit", "UBER_RMSE_all", "T_n_max_int",
                                           "K_n_int", "K_n_int_MPa_per_nm", "delta_c99", "delta_c_lin"))
        and sm["W_sep_rigid"]["value"] != "")
    open(os.path.join(run, t4 + ".out"), "w").write(g4o)
    # 음성 11: manifest 에 저장소 키 없음 → 구조 메타 'missing' 에 이름 (못 찾음 ≠ 없음)
    man2 = json.load(open(os.path.join(run, "manifest.json")))
    keep = man2.pop("source_repo")
    json.dump(man2, open(os.path.join(run, "manifest.json"), "w"), ensure_ascii=False)
    s = read(run)["structure"]
    chk("음성 manifest 저장소 키 없음 → missing 에 이름 · 값 None", s.get("missing") == ["source_repo"] and s["source_repo"] is None)
    man2["source_repo"] = keep
    json.dump(man2, open(os.path.join(run, "manifest.json"), "w"), ensure_ascii=False)
    chk("복원 뒤 다시 통과", read(run)["verdict"] == "게이트 통과")
    print(f"selftest {ok}/{ok + bad}")
    return bad == 0


# ── selftest (이완 길 · 개정 3) ──────────────────────────────────────────────────────
def _stamp_test_receipt(dirpath, tag, rc=0):
    """selftest 전용 — 실행기와 같은 꼴의 단계 영수증(<tag>.receipt) 을 현재 디스크 입력/출력/PP 해시로 기록한다."""
    ip = os.path.join(dirpath, tag + ".in")
    op = os.path.join(dirpath, tag + ".out")
    pp = os.path.join(dirpath, "PSEUDO_SHA256")
    if os.path.exists(ip) and os.path.exists(op) and os.path.exists(pp):
        open(os.path.join(dirpath, tag + ".receipt"), "w", encoding="utf-8").write(
            f"STEP={tag}\nRC={rc}\nIN_SHA256={_sha_file(ip)}\nPP_SHA256={_sha_file(pp)}\n"
            f"OUT_SHA256={_sha_file(op)}\nRUNTIME_SHA256={RUNTIME_LIB_SHA256}\n"
        )


def _stamp_test_postcheck(dirpath, tag, rc=4):
    """selftest 전용 — 실행기와 같은 꼴의 실패 단계 사후 무결성 증명(<tag>.postcheck) 을 기록한다 (FU P1-2)."""
    ip = os.path.join(dirpath, tag + ".in")
    op = os.path.join(dirpath, tag + ".out")
    pp = os.path.join(dirpath, "PSEUDO_SHA256")
    if os.path.exists(ip) and os.path.exists(op) and os.path.exists(pp):
        open(os.path.join(dirpath, tag + ".postcheck"), "w", encoding="utf-8").write(
            f"STEP={tag}\nRC={rc}\nPOSTCHECK=ok\nIN_SHA256={_sha_file(ip)}\nPP_SHA256={_sha_file(pp)}\n"
            f"OUT_SHA256={_sha_file(op)}\nRUNTIME_SHA256={RUNTIME_LIB_SHA256}\n"
        )


def _fake_relax_out(els, steps, final_pos=None, mid_pos=None, bfgs=True, maxstep=False, done=True, last_conv=True,
                    ram="18.66 GB", efield=None, dipole=None, final_e=None, stress=True, extra_tail="", cell=None, sym=None, init_pos=None, input_name=None):
    """가짜 QE 7.4 relax · scf 출력 — 줄 꼴은 QE 원천 그대로 (forces.f90 9035 · stress.f90 9000 · electrons.f90 9061 ·
    add_efield.f90 'Dipole' · bfgs_module 'bfgs converged' · 'Final energy' · output_tau (A3,3X,3F20.10) · summary.f90 머리
    (alat F12.4 · crystal axes 3F11.6 · number of atoms/cell)).
    steps = [(E_Ry, F, σ_zz kbar), …] — F = 원자 1 의 힘 (eV/Å): 수 하나면 x 성분 · 셋이면 벡터 (나머지 원자 0).
    cell = 격자 (Å) 를 주면 머리에 alat · 원자 수 · crystal axes 를 쓴다 (verified-carry 시험) · sym = 대칭 줄 (탐침 꼴)."""
    out = ["", "     Program PWSCF v.7.4.1 starts on  8Dec2026 at 10: 0: 0 ", ""]
    if input_name is not None:
        out += [f"     Reading input from {input_name}", ""]
    if cell is not None:
        al = _norm(cell[0]) / BOHR_A
        out += [f"     lattice parameter (alat)  = {al:12.4f}  a.u.", f"     number of atoms/cell      = {len(els):12d}", "",
                "     crystal axes: (cart. coord. in units of alat)"]
        out += [f"               a({i + 1}) = ( {v[0] / (al * BOHR_A):10.6f} {v[1] / (al * BOHR_A):10.6f} {v[2] / (al * BOHR_A):10.6f} )  "
                for i, v in enumerate(cell)]
        out.append("")
        if init_pos is not None:
            al_a = al * BOHR_A
            out += ["     Cartesian axes", "", "     site n.     atom                  positions (alat units)"]
            out += [f"      {idx + 1:4d}        {el:<4s}   tau({idx + 1:4d}) = ( {p[0] / al_a:11.7f} {p[1] / al_a:11.7f} {p[2] / al_a:11.7f}  )"
                    for idx, (el, p) in enumerate(zip(els, init_pos))]
            out.append("")
    else:
        out += [f"     number of atoms/cell      = {len(els):12d}", ""]
    if sym is not None:
        out += [f"     {sym}", ""]
    out += [f"     Estimated max dynamical RAM per process >      {ram}", ""]
    n = len(steps)
    for i, (e, f, szz) in enumerate(steps):
        if efield is not None:
            dp = dipole[i] if dipole else 0.0
            out += ["", "     Adding external electric field", "", "     Computed dipole along edir(3) : ",
                    f"        Dipole       {dp:15.4f} Ry au, {dp * 2.541746:15.4f} Debye",
                    f"        Dipole field {dp * 0.01:15.4f} Ry au, ", "", "        Potential amp.        0.0001 Ry",
                    "        Total length         75.0000 bohr", ""]
        conv = last_conv or i < n - 1
        out += ["     convergence has been achieved in  14 iterations" if conv else
                "     convergence NOT achieved after 300 iterations: stopping", "",
                f"!    total energy              = {e:17.8f} Ry", "     estimated scf accuracy    <       0.00000001 Ry", ""]
        if efield is not None:
            out.append(f"     electric field correction = {efield[i]:17.8f} Ry")
        fv = (float(f), 0.0, 0.0) if isinstance(f, (int, float)) else tuple(float(x) for x in f)
        out += ["", "     Forces acting on atoms (cartesian axes, Ry/au):", ""]
        for j in range(len(els)):
            v = [x / RYBOHR_TO_EVA for x in fv] if j == 0 else [0.0, 0.0, 0.0]
            out.append(f"     atom {j + 1:4d} type {1:2d}   force = {v[0]:14.8f}{v[1]:14.8f}{v[2]:14.8f}")
        out += ["", f"     Total force = {math.sqrt(sum(x * x for x in fv)) / RYBOHR_TO_EVA:12.6f}     Total SCF correction = "
                    f"{0.000001:12.6f}", ""]
        if stress:
            out += ["", "     Computing stress (Cartesian axis) and pressure", "",
                    f"          total   stress  (Ry/bohr**3)                   (kbar)     P={(szz - 2.0) / 3:12.2f}",
                    f"{-0.0000068:13.8f}{0.0:13.8f}{0.0:13.8f}    {-1.0:12.2f}{0.0:12.2f}{0.0:12.2f}",
                    f"{0.0:13.8f}{-0.0000068:13.8f}{0.0:13.8f}    {0.0:12.2f}{-1.0:12.2f}{0.0:12.2f}",
                    f"{0.0:13.8f}{0.0:13.8f}{szz / 147105.08:13.8f}    {0.0:12.2f}{0.0:12.2f}{szz:12.2f}", ""]
        if mid_pos is not None and i < n - 1:
            out += ["     BFGS Geometry Optimization", "", f"     number of scf cycles    = {i + 1:3d}",
                    f"     number of bfgs steps    = {i:3d}", "", "ATOMIC_POSITIONS (angstrom)"]
            out += [f"{el:3s}   {p[0]:20.10f}{p[1]:20.10f}{p[2]:20.10f}" for el, p in zip(els, mid_pos)]
            out.append("")
    if bfgs:
        fe = steps[-1][0] if final_e is None else final_e
        out += ["", f"     bfgs converged in {n:3d} scf cycles and {n - 1:3d} bfgs steps",
                "     (criteria: energy <  1.0E-05 Ry, force <  1.0E-03Ry/Bohr)", "", "     End of BFGS Geometry Optimization", "",
                f"     Final energy             = {fe:18.10f} Ry", "", "Begin final coordinates", "", "ATOMIC_POSITIONS (angstrom)"]
        out += [f"{el:3s}   {p[0]:20.10f}{p[1]:20.10f}{p[2]:20.10f}" for el, p in zip(els, final_pos)]
        out += ["End final coordinates", ""]
    if maxstep:
        out += ["", "     The maximum number of steps has been reached.", "", "     End of BFGS Geometry Optimization", ""]
    out += [extra_tail, "     Writing all to output data dir ./tmp/", ""]
    if done:
        out.append("     JOB DONE.")
    return "\n".join(out) + "\n"


def selftest_relax():
    """이완 길 (개정 3) — prepare --relax · read --relax 양성 + 음성. 시험 폴더를 '저장소' 로 놓는다 (_repo_root 를 바꿨다 되돌린다)."""
    import shutil
    import tempfile
    from collections import Counter
    ok = bad = 0

    def chk(name, cond):
        nonlocal ok, bad
        if cond:
            ok += 1
        else:
            bad += 1
            print("FAIL (이완)", name)

    def raises(fn):
        try:
            fn()
        except ValueError as e:
            return str(e)
        return None

    def jdump(path, obj):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, ensure_ascii=False)

    def struct(cart, lat):
        to_f = _frac_inplane(lat)
        return {"relaxed_structures": {"lattice": {"matrix": lat},
                                       "sites": [{"species": [{"element": el, "occu": 1}], "abc": to_f(r)} for el, r in cart]}}

    def put(d, tag, txt, receipt=True):
        open(os.path.join(d, tag + ".out"), "w").write(txt)
        if receipt:
            _stamp_test_receipt(d, tag)

    def rd(path):
        return open(path).read()

    T = tempfile.mkdtemp()
    T_out = tempfile.mkdtemp()   # '저장소' 밖
    real_root, real_wi, real_d3g = globals()["_repo_root"], globals()["write_input"], globals()["d3_geoms"]
    globals()["_repo_root"] = lambda: T
    try:
        # ── 시험 구조: 10 × 8 × 30 Å · PS₄ 하나 (P–S 2.05 Å) · Li 둘 (z 2 · 27) · Cl 하나 → 열린 셀 40 Å · 진공 [27, 42] ──
        lat = [[10.0, 0.0, 0.0], [0.0, 8.0, 0.0], [0.0, 0.0, 30.0]]
        tet = ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))

        def ps4(p):
            return [("P", list(p))] + [("S", [p[q] + 1.1836 * t[q] for q in range(3)]) for t in tet]
        cart0 = [("Li", [1.0, 1.0, 2.0]), ("Li", [6.0, 6.0, 27.0])] + ps4((5.0, 4.0, 15.0)) + [("Cl", [8.0, 6.0, 20.0])]
        src = os.path.join(T, "syn.json")
        jdump(src, struct(cart0, lat))
        # 1 단계 꼴 강체 폴더 (대조 잡 기준 · 같은 식 대조) — UBER W 0.40 · l 0.8 가짜 곡선
        rig = os.path.join(T, "rig")
        rman = prepare(src, "syn", rig)
        A, Wu, lu, e0 = 80.0, 0.40, 0.8, -1000.0
        KJ = A / (EV_A2_TO_J_M2 * RY_EV)   # Ry per (J/m²)
        for p in rman["points"]:
            open(os.path.join(rig, p["tag"] + ".out"), "w").write(_fake_out(e0 + uber_curve(p["delta_A"], Wu, lu) * KJ,
                                                                             force=0.08 / RYBOHR_TO_EVA))
        w10 = uber_curve(10.0, Wu, lu)
        rr = read(rig)
        bdir = os.path.join(T, "b")
        os.makedirs(bdir)
        g2ok, g2no = os.path.join(bdir, "read_ok.json"), os.path.join(bdir, "read_no.json")
        jdump(g2ok, {"gates": {"G2_plateau": {"pass": True}}})
        jdump(g2no, {"gates": {"G2_plateau": {"pass": False}}})
        rx = os.path.join(T, "rx")
        man = prepare_relax(src, "syn", rx, "시험 구조", "시험 입계", ref_wad=0.28, control_ref=rig, g2_borrow=g2ok, gb_type="시험")
        st_ = man["states"]
        chk("상태 둘 (입계 relax · 열린 relax) · dipfield 는 열린 상태만", [s["tag"] for s in st_] == ["01_gb_relax", "02_open_relax"]
            and [s["calc"] for s in st_] == ["relax", "relax"] and [s["dipfield"] for s in st_] == [False, True]
            and [s["delta_A"] for s in st_] == [0.0, 10.0])
        chk("넓이 · c0 · k = 1 단계 prepare 와 같다 (2 3 1)", man["area_A2"] == rman["area_A2"] and man["c0_A"] == rman["c0_A"]
            and man["k"] == rman["points"][0]["k"] == [2, 3, 1])
        tg, to = rd(os.path.join(rx, "01_gb_relax.in")), rd(os.path.join(rx, "02_open_relax.in"))

        def namelists(txt):
            cur, d = None, {}
            for ln in txt.split("\n"):
                if ln.startswith("&"):
                    cur = ln[1:]
                    d[cur] = []
                elif ln == "/":
                    cur = None
                elif cur:
                    d[cur].append(ln.split("=")[0].strip())
            return d
        ng, no = namelists(tg), namelists(to)
        chk("입계 입력 — relax · forc_conv_thr · etot_conv_thr · nstep 200 (&CONTROL) · &IONS bfgs · tstress 없음 (개정 5) · dipfield 없음",
            "    calculation = 'relax'" in tg and {"forc_conv_thr", "etot_conv_thr", "tprnfor", "nstep"} <= set(ng["CONTROL"])
            and ng.get("IONS") == ["ion_dynamics"] and "    ion_dynamics = 'bfgs'" in tg and "dipfield" not in tg
            and "tefield" not in tg and "tstress" not in tg and "    nstep       = 200" in tg and "    forc_conv_thr = 1.0d-3" in tg
            and "    etot_conv_thr = 1.0d-5" in tg and "    nstep       = 200" in to and "tstress" not in to)
        chk("열린 입력 — tefield · dipfield 는 &CONTROL · edir 3 · eamp 0 · emaxpos · eopreg 는 &SYSTEM",
            {"tefield", "dipfield"} <= set(no["CONTROL"]) and {"edir", "eamp", "emaxpos", "eopreg"} <= set(no["SYSTEM"])
            and "    edir        = 3" in to and "    eamp        = 0.0d0" in to and ng["SYSTEM"] == [x for x in no["SYSTEM"]
                                                                                           if x not in ("edir", "eamp", "emaxpos", "eopreg")])
        chk("forc_conv_thr 1.0d-3 Ry/Bohr = 0.0257 eV/Å ≤ R2 0.026 (카드 '(forc_conv_thr)')",
            1e-3 * RYBOHR_TO_EVA <= RELAX_GATES["R2_force_eVA"] < 1.02e-3 * RYBOHR_TO_EVA)

        def dip_gap(txt):   # 입력 파일에서 다시 잰다 (dip_region 을 안 쓴다)
            cell = [list(map(float, ln.split())) for ln in txt.split("CELL_PARAMETERS angstrom\n")[1].split("\n")[:3]]
            c = cell[2][2]
            body = txt.split("ATOMIC_POSITIONS angstrom\n")[1].split("K_POINTS")[0].strip().split("\n")
            zs = [float(ln.split()[3]) for ln in body]
            ep = float(re.search(r"emaxpos\s+=\s+([\d.]+)", txt).group(1))
            eo = float(re.search(r"eopreg\s+=\s+([\d.]+)", txt).group(1))
            lo, hi = ep * c, (ep + eo) * c

            def gap(z):
                return min(0.0 if lo <= x <= hi else min(abs(x - lo), abs(x - hi)) for x in (z - c, z, z + c))
            return min(gap(z) for z in zs), lo, hi, c
        gmin, lo, hi, c_open = dip_gap(to)
        chk("열린 입력 쌍극자 구간 [34, 35] Å = 진공 가운데 · 핵에서 ≥ 4 Å (입력에서 다시 잼) · c = c0 + 10",
            gmin >= 4.0 - 1e-3 and abs(c_open - 40.0) < 1e-9 and abs(lo - 34.0) < 1e-3 and abs(hi - 35.0) < 1e-3)

        def ldiff(txt, ref):
            a_, b_ = Counter(txt.split("\n")), Counter(ref.split("\n"))
            return a_ - b_, b_ - a_
        rg0, rg10 = rd(os.path.join(rig, "01_d00p00.in")), rd(os.path.join(rig, "15_d10p00.in"))
        relax_add = {"    calculation = 'relax'", "    nstep       = 200", "    forc_conv_thr = 1.0d-3", "    etot_conv_thr = 1.0d-5",
                     "&IONS", "    ion_dynamics = 'bfgs'", "/"}
        plus, minus = ldiff(tg, rg0)
        chk("입계 입력 = 1 단계 δ 0 입력 + 이완 줄만 (줄 집합 차 · strip_to_rigid 와 따로)",
            set(plus) == relax_add | {"    prefix      = '01_gb_relax'", "    outdir      = './tmp_01_gb_relax'"}
            and all(v == 1 for v in plus.values())
            and set(minus) == {"    calculation = 'scf'", "    prefix      = '01_d00p00'", "    outdir      = './tmp_01_d00p00'"})
        plus, minus = ldiff(to, rg10)
        chk("열린 입력 = 1 단계 δ 10 입력 + 이완 줄 + 쌍극자 줄만 (그 밖 바이트까지 같다)",
            set(plus) == relax_add | {"    prefix      = '02_open_relax'", "    outdir      = './tmp_02_open_relax'", "    tefield     = .true.",
                                      "    dipfield    = .true.", "    edir        = 3", "    eamp        = 0.0d0",
                                      "    emaxpos     = 0.85000", "    eopreg      = 0.02500"}
            and all(v == 1 for v in plus.values())
            and set(minus) == {"    calculation = 'scf'", "    prefix      = '15_d10p00'", "    outdir      = './tmp_15_d10p00'"})
        chk("strip_to_rigid (입계 · 열린) = 1 단계 입력 (순서까지)", strip_to_rigid(tg) == strip_to_rigid(rg0)
            and strip_to_rigid(to) == strip_to_rigid(rg10))
        sums = {f: h for h, f in (ln.split("  ", 1) for ln in rd(os.path.join(rx, "SHA256SUMS")).strip().split("\n"))}
        chk("SHA256SUMS = 입력 둘 · manifest · R0.txt (다 맞음)", set(sums) == {"01_gb_relax.in", "02_open_relax.in", "manifest.json", "R0.txt"}
            and all(_sha_file(os.path.join(rx, f)) == h for f, h in sums.items()))
        r0t = rd(os.path.join(rx, "R0.txt"))
        chk("R0.txt — 장 1–4 다 none · BASIS = R0 탐침이 채운다 (θ 개정 1 B) · N · 문턱 23 · 실행기 sed 꼴",
            dict(re.findall(r"^NGPU=(\d) PER_CARD_GB=(\S+)", r0t, re.M)) == {"1": "none", "2": "none", "3": "none", "4": "none"}
            and r0t.count(f" BASIS={R0_TODO}\n") == 4 and "R0 탐침이 채운다" in R0_TODO and "\nN=8\n" in r0t and "\nLIMIT_GB=23\n" in r0t
            and all(re.fullmatch(r"NGPU=[0-9]+ PER_CARD_GB=([0-9]+(\.[0-9]+)?|none)( .*)?", ln) for ln in r0t.split("\n") if ln.startswith("NGPU="))
            and man["r0"]["limit_GB"] == 23.0 and "r0-fill" in man["r0"]["fill"])
        ctl = man["control"]
        chk("대조 잡 기준 = 1 단계 δ 0 · δ 10 주 점 (저장소 상대 경로 · sha256)",
            [(p["tag"], p["ref_tag"]) for p in ctl["pairs"]] == [("01_gb_relax", "01_d00p00"), ("02_open_relax", "15_d10p00")]
            and ctl["pairs"][0]["ref_out"] == os.path.join("rig", "01_d00p00.out")
            and ctl["pairs"][1]["ref_out_sha256"] == _sha_file(os.path.join(rig, "15_d10p00.out")))
        chk("G2 = 빌린 1 단계 판독 (저장소 상대 경로 · sha256 · 표지)", man["g2"]["source"] == "1 단계 판독"
            and man["g2"]["path"] == os.path.join("b", "read_ok.json") and "고원" in man["g2"]["label"]
            and man["source_path"] == "syn.json" and man["gb_type"] == "시험")
        # 강체 δ 8 · δ 10 점 (개정 5 ② · dipfield 없음 · 이완보다 먼저) — 차례 · 꼴 · 대조 쌍 · G2 · W^rigid
        r8 = os.path.join(T, "r8")
        m8 = prepare_relax(src, "syn", r8, "시험", "시험", rigid_deltas=(10.0, 8.0))
        t8, t10, rg8 = rd(os.path.join(r8, "01_rigid_d08p00.in")), rd(os.path.join(r8, "02_rigid_d10p00.in")), rd(os.path.join(rig, "14_d08p00.in"))
        chk("강체 점 δ 8 · δ 10 → 01 · 02 (scf) · 03 입계 · 04 열림 (파일 이름 차례 = 실행 차례)",
            [s["tag"] for s in m8["states"]] == ["01_rigid_d08p00", "02_rigid_d10p00", "03_gb_relax", "04_open_relax"]
            and [s["calc"] for s in m8["states"]] == ["scf", "scf", "relax", "relax"] and [s["dipfield"] for s in m8["states"]] == [False, False, False, True])
        chk("강체 점 = 1 단계 같은 δ 입력과 prefix · outdir 밖 바이트 같음 · dipfield · tstress · nstep · &IONS 없음",
            strip_to_rigid(t8) == strip_to_rigid(rg8) and strip_to_rigid(t10) == strip_to_rigid(rg10)
            and all("    calculation = 'scf'" in x and not any(k in x for k in ("dipfield", "tefield", "tstress", "nstep", "&IONS")) for x in (t8, t10)))
        chk("G2 = 강체 점 (δ 8 · δ 10 · dipfield 없음) · W^rigid = δ 10 강체 − 입계 첫 SCF · 대조 쌍 = 열림 ↔ δ 10 강체 (같은 계)",
            m8["g2"]["source"] == "강체 점" and m8["g2"]["tags"] == ["01_rigid_d08p00", "02_rigid_d10p00"] and m8["g2"]["dipfield"] is False
            and m8["w_rigid"] == dict(m8["w_rigid"], source="강체 점", delta10_tag="02_rigid_d10p00", delta0_tag="03_gb_relax")
            and [(p["tag"], p["ref_kind"], p["ref_tag"]) for p in m8["control"]["pairs"]] == [("04_open_relax", "state", "02_rigid_d10p00")]
            and m8["settings"]["nstep"] == 200 and m8["rerun"] == {"count": 0, "max": 1})
        # 음성 prepare — 거부 · 폴더 안 씀
        shutil.copytree(rig, os.path.join(T_out, "rig"))

        def prep_neg(nm, **kw):
            out = os.path.join(T, "neg_" + nm)
            msg = raises(lambda: prepare_relax(kw.pop("src", src), "x", out, kw.pop("repo", "시험"), kw.pop("bnd", "시험"), **kw))
            return msg, os.path.exists(out)
        for nm, kw, want in (("출처 없음", {"repo": ""}, "--source_repo"),
                             ("강체 점 δ 8 만 (δ 10 없음 · W^rigid 를 못 낸다)", {"rigid_deltas": (8.0,)}, "δ 10 와 그 아래"),
                             ("강체 점 δ 10 만 (아래 점 없음 · G2 를 못 본다)", {"rigid_deltas": (10.0,)}, "δ 10 와 그 아래"),
                             ("강체 점 δ 6 · δ 8 (둘인데 δ 10 없음)", {"rigid_deltas": (6.0, 8.0)}, "δ 10 와 그 아래"),
                             ("강체 점 δ 12 (> 10)", {"rigid_deltas": (8.0, 10.0, 12.0)}, "0 < δ ≤ 10"),
                             ("강체 점 δ 0", {"rigid_deltas": (0.0, 10.0)}, "0 < δ ≤ 10"),
                             ("강체 점 δ 겹침", {"rigid_deltas": (8.0, 8.0, 10.0)}, "겹친다"),
                             ("모르는 --reduce", {"reduce": "c2"}, "--reduce"),
                             ("대조 기준이 저장소 밖", {"control_ref": os.path.join(T_out, "rig")}, "저장소 밖"),
                             ("빌릴 G2 가 저장소 밖", {"g2_borrow": os.path.join(T_out, "rig", "manifest.json")}, "저장소 밖")):
            msg, made = prep_neg(nm.replace(" ", "_"), **kw)
            chk(f"음성 prepare {nm} → 거부 · 폴더 안 씀", msg is not None and want in msg and not made)

        def prep_cart(nm, cart, lat_=lat, **kw):
            p = os.path.join(T, nm + ".json")
            jdump(p, struct(cart, lat_))
            return prep_neg(nm, src=p, **kw)
        msg, made = prep_cart("cross", [("Li", [1.0, 1.0, 5.0]), ("Li", [6.0, 6.0, 27.0])] + ps4((5.0, 4.0, 0.8))
                              + [("Cl", [8.0, 6.0, 20.0])])
        chk("음성 P–S 결합이 여는 면 (셀 경계) 을 가로지름 → 거부", msg is not None and "가로지르는" in msg and not made)
        msg, made = prep_cart("three", cart0[:6] + cart0[7:])
        chk("음성 S 셋인 P → 거부", msg is not None and "넷이 아닌" in msg and not made)
        thin = [("Li", [1.0, 1.0, 0.1]), ("Li", [6.0, 6.0, 29.8])] + ps4((5.0, 4.0, 15.0)) + [("Cl", [8.0, 6.0, 20.0])]
        msg, made = prep_cart("thin", thin, rigid_deltas=(8.0, 10.0))
        chk("δ 8 틈 3.65 Å (< 4 Å 규칙) 구조 — 강체 점에 dipfield 를 안 거니 (개정 5 ②) 통과 · 강체 점 입력에 dipfield 없음",
            msg is None and made and "dipfield" not in rd(os.path.join(T, "neg_thin", "01_rigid_d08p00.in"))
            and raises(lambda: dip_region([0.1, 29.8], 38.0)) is not None)
        chk("음성 dip_region — 진공 < 폭 (구간 안에 핵)", raises(lambda: dip_region([0.0, 9.6], 10.0)) is not None)
        chk("음성 dip_region — 핵이 셀 밖 (z ≥ c)", raises(lambda: dip_region([0.0, 10.0], 10.0)) is not None)
        dz = dip_region([2.0, 27.0], 40.0)
        chk("dip_region 양성 — 분율 0.85 · 0.025 · 양쪽 7 Å", dz["emaxpos"] == 0.85 and dz["eopreg"] == 0.025
            and dz["clearance_A"] == {"to_top_atom": 7.0, "to_bottom_image": 7.0} and dz["region_A"] == [34.0, 35.0])
        globals()["write_input"] = lambda *a_: real_wi(*a_).replace("    degauss     = 0.01", "    degauss     = 0.02")
        try:
            msg = raises(lambda: write_relax_input("x", lat, cart0, 0.0, [2, 3, 1]))
        finally:
            globals()["write_input"] = real_wi
        chk("음성 write_input 꼴이 바뀜 (끼울 자리 없음) → 거부", msg is not None and "끼울 자리" in msg)
        # ── 축소 (111 꼴): 기울어진 셀 a = (16, 0) · b = (14, 8) 에 a/2 이동 대칭 → (8, 0) · (−2, 8) = b − 2 a₁ ──
        mf = [[16.0, 0.0, 0.0], [14.0, 8.0, 0.0], [0.0, 0.0, 30.0]]
        motif = [("Li", [1.0, 2.0, 2.0]), ("Li", [5.0, 6.0, 27.0])] + ps4((3.0, 4.0, 15.0)) + [("Cl", [6.0, 2.0, 20.0])]
        full = motif + [(el, [r[0] + 8.0, r[1], r[2]]) for el, r in motif]
        to_full = _frac_inplane(mf)
        sites_full = [(el, [f % 1.0 for f in to_full(r)[:2]] + [r[2] / 30.0]) for el, r in full]
        m2, new, info = reduce_by_translation(mf, sites_full, REDUCE_T["a2"])
        chk("축소 a/2 — 16 → 8 원자 · 최악 0 · 기저 (8, 0) · (−2, 8) · 넓이 반", len(new) == 8 and info["worst_A"] < 1e-6
            and info["nat_source"] == 16 and len(info["pairs_0based"]) == 8
            and all(abs(x - y) < 1e-9 for u, v in zip(m2[:2], ([8.0, 0.0, 0.0], [-2.0, 8.0, 0.0])) for x, y in zip(u, v))
            and abs(_norm(_cross(m2[0], m2[1])) - 64.0) < 1e-9)

        def worst_match(s1, s2, m):
            to_f = _frac_inplane(m)
            w = 0.0
            for el, r in s1:
                fr = to_f(r)
                w = max(w, min(_min_image([to_f(r2)[q] - fr[q] for q in range(3)], m)[0] for el2, r2 in s2 if el2 == el))
            return w
        cn = [(el, [f[0] * m2[0][q] + f[1] * m2[1][q] + f[2] * m2[2][q] for q in range(3)]) for el, f in new]
        unf = cn + [(el, [r[0] + 8.0, r[1], r[2]]) for el, r in cn]
        chk("축소 → 되펼치면 (+ a₁ 영상) 원 구조 (양쪽 대응 1e-6 Å 안)", worst_match(unf, full, mf) < 1e-6 and worst_match(full, unf, mf) < 1e-6)
        s2 = [(el, list(f)) for el, f in sites_full]
        s2[0][1][0] += 0.02 / 16.0
        _, _, info2 = reduce_by_translation(mf, s2, REDUCE_T["a2"])
        chk("축소 — 원자 0 을 0.02 Å 밀면 통과 (최악 0.02 · 짝 평균으로 0.01 씩)", abs(info2["worst_A"] - 0.02) < 1e-4
            and abs(info2["max_move_A"] - 0.01) < 1e-4)
        s3 = [(el, list(f)) for el, f in sites_full]
        s3[0][1][0] += 0.1 / 16.0
        msg = raises(lambda: reduce_by_translation(mf, s3, REDUCE_T["a2"]))
        chk("음성 축소 — 원자 0 을 0.1 Å 밀면 거부 (최악 원자를 이름으로)", msg is not None and "최악 원자 0 (Li)" in msg)
        for nm, t_ in (("b/2 (대칭 아님)", REDUCE_T["b2"]), ("(a+b)/2", REDUCE_T["ab2"]), ("a/4 (반 이동 아님)", (0.25, 0.0, 0.0))):
            chk(f"음성 축소 — 이동 {nm} 거부", raises(lambda: reduce_by_translation(mf, sites_full, t_)) is not None)
        chk("음성 축소 — 원자 하나 뺌 (홀수) 거부 (짝 찾기 전에 · 홀수라고)", "홀수" in (raises(lambda: reduce_by_translation(mf, sites_full[1:], REDUCE_T["a2"])) or ""))
        for t_, nm in (((0.25, 0.0, 0.0), "a/4"), ((0.5, 0.0, 0.5), "c 성분 +½"), ((0.5, 0.0, -0.5), "c 성분 −½")):
            chk(f"음성 축소 — 이동 {nm} 은 반 이동이 아니다 (짝 찾기 전에 거부)", "반 이동만" in (raises(lambda: reduce_by_translation(mf, sites_full, t_)) or ""))
        _, new_m, _ = reduce_by_translation(mf, sites_full, (-0.5, 0.0, 0.0))
        chk("축소 — −a/2 이동 = a/2 이동 (같은 반 이동 · 같은 자리)", len(new_m) == len(new) and all(
            e1 == e2 and all(abs((x1 - x2 + 0.5) % 1.0 - 0.5) < 1e-9 for x1, x2 in zip(f1, f2)) for (e1, f1), (e2, f2) in zip(new_m, new)))
        mq = [[10.0, 0.0, 0.0], [0.0, 10.0, 0.0], [0.0, 0.0, 20.0]]
        q4 = [("Li", [x, 0.0, 0.5]) for x in (0.13, 0.85, 0.76, 0.26)]
        chk("음성 축소 — 두 원자가 같은 짝 (문턱을 10 Å 로 넓혀도) → 1:1 아님 거부", "1:1" in (raises(lambda: reduce_by_translation(mq, q4, REDUCE_T["a2"], 10.0)) or ""))
        qf = [("Li", [0.0, 0.0, 0.5]), ("Li", [0.5, 0.0, 0.5]), ("Cl", [0.25, 0.0, 0.5]), ("S", [0.75, 0.0, 0.5])]
        chk("음성 축소 — 짝이 자기 자신 (원소마다 하나 · 문턱을 넓혀도) → 거부", "자기 자신" in (raises(lambda: reduce_by_translation(mq, qf, REDUCE_T["a2"], 10.0)) or ""))
        sb = [("Li", [f % 1.0 for f in to_full([1.0, 2.0, 0.0])[:2]] + [0.01 / 30.0]),
              ("Li", [f % 1.0 for f in to_full([9.0, 2.0, 0.0])[:2]] + [29.99 / 30.0])]
        msg = raises(lambda: reduce_by_translation(mf, sb, REDUCE_T["a2"]))
        chk("음성 축소 — 짝이 셀 경계 양쪽 (z 0.01 · 29.99 Å) 거부", msg is not None and "갈렸다" in msg)
        srcf = os.path.join(T, "full.json")
        jdump(srcf, struct(full, mf))
        mr = prepare_relax(srcf, "full", os.path.join(T, "rred"), "시험", "시험", reduce="a2")
        chk("prepare --reduce a2 — 8 원자 · 넓이 64 · k 3 3 1 · 축소 기록 (짝 · 최악 · 기저)", mr["nat"] == 8
            and abs(mr["area_A2"] - 64.0) < 1e-6 and mr["k"] == [3, 3, 1] and len(mr["reduction"]["pairs_0based"]) == 8
            and mr["reduction"]["worst_A"] < 1e-6 and mr["reduction"]["basis_vectors_A"] == [[8.0, 0.0, 0.0], [-2.0, 8.0, 0.0]])
        # ── 판독: 가짜 relax 출력 ──
        els, p0g, _ = _input_geom(os.path.join(rx, "01_gb_relax.in"))
        _, p0o, _ = _input_geom(os.path.join(rx, "02_open_relax.in"))
        pfg = [list(p) for p in p0g]
        pfg[0][0] += 0.05
        pfo = [list(p) for p in p0o]
        pfo[1][2] += 0.10
        Eg0, Eo0 = e0, e0 + w10 * KJ          # 첫 SCF = 1 단계 δ 0 · δ 10 (대조 잡 0 meV)
        Egf = e0 - 0.002
        Eof = Egf + 0.35 * KJ                 # W^relax 0.35
        gb_steps = [(Eg0, 0.08, 5.0), (e0 - 0.0015, 0.03, 2.0), (Egf, 0.01, -1.0)]
        op_steps = [(Eo0, 0.05, 0.3), (Eo0 - 0.01, 0.02, 0.2), (Eof, 0.012, 0.1)]
        ef, dp = [-2.0e-5, -1.5e-5, -1.0e-5], [-0.0030, -0.0025, -0.0020]

        cell_g, cell_o = _input_cell(rd(os.path.join(rx, "01_gb_relax.in"))), _input_cell(rd(os.path.join(rx, "02_open_relax.in")))

        def good_gb(steps=None, **kw):   # 이완 출력 — tstress 없음 (개정 5) · QE 머리 (alat · crystal axes · 원자 수 · 초기 좌표)
            fp_ = kw.get("final_pos", pfg)
            a_ = dict(final_pos=fp_, mid_pos=fp_, stress=False, cell=cell_g, init_pos=p0g)
            a_.update(kw)
            return _fake_relax_out(els, steps or gb_steps, **a_)

        def good_op(steps=None, **kw):
            fp_ = kw.get("final_pos", pfo)
            a_ = dict(final_pos=fp_, mid_pos=fp_, efield=ef, dipole=dp, stress=False, cell=cell_o, init_pos=p0o)
            a_.update(kw)
            return _fake_relax_out(els, steps or op_steps, **a_)
        gb_good, op_good = good_gb(), good_op()
        def _seal_r0(d_, ng_, est_):
            rp_ = os.path.join(d_, "R0.txt")
            rt_ = rd(rp_).replace(f"NGPU={ng_} PER_CARD_GB=none ", f"NGPU={ng_} PER_CARD_GB={est_} ")
            open(rp_, "w", encoding="utf-8").write(rt_)
            sp_ = os.path.join(d_, "SHA256SUMS")
            sl_ = [f"{_sha_file(rp_)}  R0.txt" if ln.endswith("  R0.txt") else ln for ln in rd(sp_).splitlines()]
            open(sp_, "w", encoding="utf-8").write("\n".join(sl_) + "\n")
        _seal_r0(rx, 3, "0.06")
        put(rx, "01_gb_relax", gb_good)
        put(rx, "02_open_relax", op_good)
        open(os.path.join(rx, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=0.06 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
        open(os.path.join(rx, "gpumem.csv"), "w").write("0, 12000\n1, 12100\nNVIDIA-SMI 오류 줄\n0, 16000\n1, 15000\n")
        open(os.path.join(rx, "chain.log"), "w").write("[t] 시작 01_gb_relax (gpumem 줄 0)\n[t] 끝 01_gb_relax\n"
                                                       "[t] 시작 02_open_relax (gpumem 줄 3)\n[t] 끝 02_open_relax\n")
        open(os.path.join(rx, "done.txt"), "w").write("RC=0 WALL_S=100\n")
        sx = os.path.join(T, "sx")    # R4 stress SCF 폴더 (입계 이완 끝 구조 · σ_zz −1 kbar)
        prepare_stress(rx, sx)
        put(sx, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, -1.0)], bfgs=False, cell=cell_g, init_pos=pfg, input_name="01_stress_scf.in"))
        open(os.path.join(sx, "done.txt"), "w").write("RC=0 WALL_S=10\n")
        OKV = "게이트 통과 (못 본 게이트: R4_pressure)"   # stress 폴더 없이 읽은 판정 (R4 못 봄)
        rep = read_relax(rx, stress_dir=sx)
        G_ = rep["gates"]
        chk("양성 이완 판독 (stress 폴더 같이) — 게이트 통과 · 못 본 게이트 없음", rep["verdict"] == "게이트 통과" and rep["unseen_gates"] == [])
        chk("W_sep^relax = (E 열린 끝 − E 입계 끝)/A · W_sep^rigid = 1 단계 δ 10 − δ 0 (dipfield 없음 · 개정 5)",
            abs(rep["W_sep_relax_J_m2"] - 0.35) < 1e-6 and abs(rep["W_sep_rigid_J_m2"] - w10) < 1e-6 and rep["W_sep_rigid_def"]["source"] == "1 단계")
        chk("W_sep^rigid = 1 단계 read 의 W(δ 10) (같은 넓이 · 같은 식 · 1e-12)", rr["W_sep_rigid_J_m2"] is not None
            and abs(rep["W_sep_rigid_J_m2"] - rr["W_sep_rigid_J_m2"]) < 1e-12)
        corr = 0.1 ** 2 * 30.0 / (2 * 21.7) * 0.1
        chk("R4 — stress SCF 의 σ_zz (−1 kbar) · σ² c / (2 B) · 뒤 = W + 보정 · 통과", G_["R4_pressure"]["pass"] is True
            and G_["R4_pressure"]["state"] == "통과" and abs(G_["R4_pressure"]["sigma_zz_GPa"] + 0.1) < 1e-12
            and abs(rep["R4_correction_J_m2"] - corr) < 1e-12 and abs(rep["W_sep_relax_R4_after_J_m2"] - (rep["W_sep_relax_J_m2"] + corr)) < 1e-12
            and rep["R4_sigma_zz_GPa"] == G_["R4_pressure"]["sigma_zz_GPa"])
        r_ns = read_relax(rx)
        chk("stress 폴더 없이 읽으면 R4 못 봄 (pass None · 'stress 없음') · 값은 그대로", r_ns["verdict"] == OKV
            and r_ns["gates"]["R4_pressure"]["state"] == "stress 없음" and r_ns["W_sep_relax_J_m2"] == rep["W_sep_relax_J_m2"]
            and r_ns["R4_correction_J_m2"] is None)
        e5 = 1.0e-5 * RY_EV / A * EV_A2_TO_J_M2
        chk("R5 — 마지막 보정 에너지 / A · 쌍극자 처음 · 끝 · '기록' (표지 아님)", abs(G_["R5_dipole"]["efield_corr_last_J_m2"] - e5) < 1e-12
            and G_["R5_dipole"]["state"] == "기록" and G_["R5_dipole"]["dipole_last"]["Ry_au"] == -0.002
            and G_["R5_dipole"]["dipole_first"]["Ry_au"] == -0.003)
        chk("R5 — 쌍극자 Debye (처음 · 끝) · 첫 보정 에너지 / A (절대값)", abs(G_["R5_dipole"]["dipole_last"]["Debye"] + 0.0051) < 1e-12
            and abs(G_["R5_dipole"]["dipole_first"]["Debye"] + 0.0076) < 1e-12
            and abs(G_["R5_dipole"]["efield_corr_first_J_m2"] - 2.0e-5 * RY_EV / A * EV_A2_TO_J_M2) < 1e-12)
        chk("무결성 — Final energy − 마지막 ! 를 적는다 (양성 ≈ 0 · '!' 는 소수 8 자리 · Final 은 10 자리라 반올림 차만)",
            abs(G_["E_final_line_gb"]["Final_minus_last_Ry"]) < 1e-8 and abs(G_["E_final_line_open"]["Final_minus_last_Ry"]) < 1e-8)
        chk("R1 · R2 · 무결성 · R3 · 설정 점검 · 대조 잡 0 meV · G2 빌림 · 입력 sha · G1 통과 (0.08)",
            all(G_[k]["pass"] is True for k in ("R1_converged_gb", "R1_converged_open", "R2_force_gb", "R2_force_open", "E_final_line_gb",
                                                "E_final_line_open", "R3_sign", "setting_check", "control_job", "G2_plateau", "inputs_sha256"))
            and all(abs(p["dE_meV"]) < 1e-6 for p in G_["control_job"]["pairs"]) and G_["G1_force_first_scf"]["state"] == "통과"
            and abs(G_["G1_force_first_scf"]["Fmax_eVA"] - 0.08) < 1e-6)
        cp_rows = G_["control_job"]["pairs"]
        chk("대조 잡 R5 칸 — 열린 이완 첫 SCF 의 dipfield 보정 에너지 (meV · 따로 적고 빼지 않는다) · 입계 쌍은 없음 · 멈추면 '설정 점검'",
            cp_rows[0]["R5_efield_corr_first_meV"] is None and abs(cp_rows[1]["R5_efield_corr_first_meV"] - ef[0] * RY_EV * 1000.0) < 1e-9
            and G_["control_job"]["on_fail"] == "멈추고 설정 점검" and [r_["ref_kind"] for r_ in cp_rows] == ["stage1", "stage1"])
        chk("R2 — 마지막 힘 블록 (중간 0.03 · 끝 0.01)", abs(G_["R2_force_gb"]["Fmax_norm_eVA"] - 0.01) < 1e-6
            and abs(G_["R2_force_open"]["Fmax_norm_eVA"] - 0.012) < 1e-6)
        r0g = G_["R0_mem"]
        chk("R0 — 실행기 기록 (3 장 · 0.06) · gpumem 원래 줄 번호로 상태마다 최대 (못 읽는 줄 건너뜀)", r0g["pass"] is True
            and r0g["ngpu"] == 3 and abs(r0g["gpumem"]["per_state_GiB"]["01_gb_relax"] - 12100 / 1024) < 1e-9
            and abs(r0g["gpumem"]["per_state_GiB"]["02_open_relax"] - 16000 / 1024) < 1e-9 and r0g["gpumem"]["n_samples"] == 4)
        rm = rep["rmsd"]
        chk("RMSD — 끝 좌표 (중간 좌표 아님) · 입계 √(0.05²/8) · 열린 √(0.1²/8)",
            abs(rm["01_gb_relax"]["rmsd_A"] - math.sqrt(0.05 ** 2 / 8)) < 1e-6 and abs(rm["01_gb_relax"]["max_A"] - 0.05) < 1e-6
            and abs(rm["02_open_relax"]["rmsd_A"] - math.sqrt(0.1 ** 2 / 8)) < 1e-6)
        fs = os.path.join(T, "fin.json")
        jdump(fs, {"relaxed_structures": rep["final_structures"]["01_gb_relax"]})
        mfin, sfin = load_structure(fs)
        _, _, cfin = geometry(mfin, sfin)
        chk("끝 구조 = load_structure 꼴 (다시 읽으면 끝 좌표)", max(_norm([x - y for x, y in zip(r, p)]) for (_, r), p in zip(cfin, pfg)) < 1e-6)
        sc = os.path.join(T, "sum.csv")
        chk("요약 CSV 씀", write_relax_summary_csv(rep, sc))
        srows = list(csv.DictReader(open(sc)))
        smap = {r["quantity"]: r for r in srows}
        chk("요약 CSV 열 · 줄 = 정의표 · dipfield 병기 · dem_input yes 는 W_sep_relax 하나",
            list(srows[0].keys()) == list(RELAX_SUMMARY_COLS)
            and [r["quantity"] for r in srows] == [q[0] for q in RELAX_SUMMARY_ROWS]
            and [r["quantity"] for r in srows if r["dem_input"] == "yes"] == ["W_sep_relax"]
            and smap["W_sep_relax"]["dipfield"] == "open=on,gb=off" and smap["W_sep_rigid"]["dipfield"] == "off"
            and smap["W_sep_relax_cscan"]["dipfield"] == "open=on,gb=off" and smap["R5_efield_correction"]["dipfield"] == "on"
            and "dipfield" in rep["definitions"]["W_sep_relax"]["definition"].lower()
            and "dipfield" in rep["definitions"]["W_sep_relax_cscan"]["definition"].lower()
            and "without dipfield" in rep["definitions"]["W_sep_rigid"]["definition"].lower())
        chk("요약 값 — W_sep_relax · W_sep_rigid · R4 σ_zz · 보정 · 뒤 · RMSD 채움 · D3 · c 두 점 · G2 차 칸 비움 (--d3 · c 두 점 · 강체 점 없음)",
            abs(float(smap["W_sep_relax"]["value"]) - 0.35) < 1e-5 and abs(float(smap["W_sep_rigid"]["value"]) - w10) < 1e-5
            and abs(float(smap["R4_sigma_zz"]["value"]) + 0.1) < 1e-9 and abs(float(smap["R4_correction"]["value"]) - corr) < 1e-9
            and abs(float(smap["W_sep_relax_R4_after"]["value"]) - (0.35 + corr)) < 1e-5
            and smap["W_sep_relax_D3"]["value"] == "" and smap["W_sep_relax_cscan"]["value"] == "" and smap["G2_plateau_diff"]["value"] == ""
            and smap["RMSD_boundary"]["value"] != "" and smap["RMSD_open"]["value"] != "")
        chk("JSON 직렬화 (NaN 없음) · 정의표 = 요약 줄 · DEM 입력 W_sep_relax 하나", bool(json.dumps(rep, ensure_ascii=False, allow_nan=False))
            and set(rep["definitions"]) == set(smap) and rep["dem_input"]["quantities"] == ["W_sep_relax"])
        # CLI — read --relax 가 이완 판독을 부른다 (강체 read 로 새지 않는다) · JSON · 요약 CSV 를 쓴다 · --csv (점 CSV) 는 거부
        import contextlib
        import io
        jp, cp_ = os.path.join(T, "cli.json"), os.path.join(T, "cli.csv")
        argv0 = sys.argv
        try:
            sys.argv = ["gb_rigid_separation.py", "read", "--relax", "--dir", rx, "--json", jp, "--summary_csv", cp_, "--stress_dir", sx]
            with contextlib.redirect_stdout(io.StringIO()) as so:
                main()
            cj = json.load(open(jp, encoding="utf-8"))
            chk("CLI read --relax — 이완 판독 (schema · 판정 · W 같음) · JSON · 요약 CSV 를 쓴다", cj.get("report_schema") == RELAX_READ_SCHEMA
                and cj["verdict"] == rep["verdict"] and cj["W_sep_relax_J_m2"] == rep["W_sep_relax_J_m2"] and '"verdict"' in so.getvalue()
                and [r_["quantity"] for r_ in csv.DictReader(open(cp_))] == [r_["quantity"] for r_ in srows])
            sys.argv = ["gb_rigid_separation.py", "read", "--relax", "--dir", rx, "--csv", os.path.join(T, "cli_pts.csv")]
            code = 0
            with contextlib.redirect_stderr(io.StringIO()):
                try:
                    main()
                except SystemExit as e_:
                    code = e_.code
            chk("CLI read --relax --csv → 거부 (점 CSV 는 강체 곡선에만)", code == 2 and not os.path.exists(os.path.join(T, "cli_pts.csv")))
        finally:
            sys.argv = argv0
        # 강체 같은 가짜 (1 스텝 · 좌표 그대로) — 이완 판독 = 1 단계 판독
        rl = os.path.join(T, "rl")
        shutil.copytree(rx, rl)
        put(rl, "01_gb_relax", _fake_relax_out(els, [(Eg0, 0.001, -1.0)], final_pos=p0g, cell=cell_g, init_pos=p0g))
        put(rl, "02_open_relax", _fake_relax_out(els, [(Eo0, 0.001, 0.0)], final_pos=p0o, efield=[-1e-5], dipole=[-0.002], cell=cell_o, init_pos=p0o))
        rlr = read_relax(rl)
        chk("강체 같은 가짜 — W^relax = W^rigid = 1 단계 read W(δ 10) (1e-12) · RMSD 0 · 설정 점검만 걸림 (W 0.40 ↔ Xie 0.28)",
            abs(rlr["W_sep_relax_J_m2"] - rr["W_sep_rigid_J_m2"]) < 1e-12 and abs(rlr["W_sep_rigid_J_m2"] - rr["W_sep_rigid_J_m2"]) < 1e-12
            and rlr["rmsd"]["01_gb_relax"]["rmsd_A"] < 1e-9 and rlr["verdict"] == "게이트 걸림: setting_check (못 본 게이트: R4_pressure)")
        # D3 — 가짜 함수로 길만 (끝 기하 ↔ 첫 기하 · 부호)
        try:
            globals()["d3_geoms"] = lambda g: ({k: 0.0 for k in g}, "가짜 D3 (0)")
            r3 = read_relax(rx, want_d3=True, stress_dir=sx)
            chk("D3 0 → D3 칸 = PBE 칸 (이완 · 끝점) · 판정 그대로", abs(r3["W_sep_relax_D3_J_m2"] - r3["W_sep_relax_J_m2"]) < 1e-12
                and abs(r3["W_sep_rigid_D3_J_m2"] - r3["W_sep_rigid_J_m2"]) < 1e-12 and r3["verdict"] == rep["verdict"])
            x = 0.01 * KJ
            for key, d_rel, d_rig, nm in ((("02_open_relax", "final"), 0.01, 0.0, "열린 끝 → 이완 D3 만 +0.01"),
                                          (("02_open_relax", "start"), 0.0, 0.01, "열린 첫 → 끝점 D3 만 +0.01"),
                                          (("01_gb_relax", "final"), -0.01, 0.0, "입계 끝 → 이완 D3 −0.01 (부호)"),
                                          (("01_gb_relax", "start"), 0.0, -0.01, "입계 첫 → 끝점 D3 −0.01")):
                globals()["d3_geoms"] = lambda g, key=key: ({k: (x if k == key else 0.0) for k in g}, "가짜 D3")
                r3 = read_relax(rx, want_d3=True)
                chk(f"D3 기하 고르기 — {nm}", abs(r3["W_sep_relax_D3_J_m2"] - (r3["W_sep_relax_J_m2"] + d_rel)) < 1e-9
                    and abs(r3["W_sep_rigid_D3_J_m2"] - (r3["W_sep_rigid_J_m2"] + d_rig)) < 1e-9)
            for drop, nm in ((("02_open_relax", "final"), "열린 끝 기하 없음 → 이완 D3 비움 · 끝점 D3 는 남음"),
                             (("02_open_relax", "start"), "열린 첫 기하 없음 → 끝점 D3 비움 · 이완 D3 는 남음"),
                             (("01_gb_relax", "final"), "입계 끝 기하 없음 → 이완 D3 비움 · 끝점 D3 는 남음")):
                globals()["d3_geoms"] = lambda g, drop=drop: ({k: 0.0 for k in g if k != drop}, "가짜 D3 (기하 하나 빠짐)")
                r3 = read_relax(rx, want_d3=True)
                chk(f"D3 — {nm}", (r3["W_sep_relax_D3_J_m2"] is None) == (drop[1] == "final")
                    and (r3["W_sep_rigid_D3_J_m2"] is None) == (drop[1] == "start"))
        finally:
            globals()["d3_geoms"] = real_d3g
        try:
            import numpy  # noqa: F401
            from dftd3.interface import DispersionModel  # noqa: F401
            have_d3 = True
        except Exception:  # noqa: BLE001
            have_d3 = False
            print("  ℹ D3 실제 호출 (이완) — simple-dftd3 없음 · 건너뜀 (셈에 안 넣음)")
        if have_d3:
            e3g, _ = d3_geoms({("01_gb_relax", "start"): _input_geom(os.path.join(rx, "01_gb_relax.in")),
                               ("02_open_relax", "start"): _input_geom(os.path.join(rx, "02_open_relax.in"))})
            e3r, _ = d3_energies(rig, [rman["points"][0], rman["points"][14]])
            chk("D3 실제 — 이완 첫 기하 = 1 단계 δ 0 · δ 10 (d3_geoms = d3_energies · 1e-12)",
                abs(e3g[("01_gb_relax", "start")] - e3r["01_d00p00"]) < 1e-12 and abs(e3g[("02_open_relax", "start")] - e3r["15_d10p00"]) < 1e-12)
            r3, r3s = read_relax(rx, want_d3=True), read(rig, want_d3=True)
            chk("D3 실제 — 끝점 D3 = 1 단계 D3 부 곡선 δ 10 · 이완 D3 유한", abs(r3["W_sep_rigid_D3_J_m2"] - r3s["d3_curve_J_m2"][-1]) < 1e-9
                and math.isfinite(r3["W_sep_relax_D3_J_m2"]))

        # ── 음성 판독 (출력 하나를 바꿔 읽고 되돌린다) ──
        def with_out(tag, txt, d=rx):
            put(d, tag, txt)
            try:
                return read_relax(d)
            finally:
                put(d, tag, gb_good if tag == "01_gb_relax" else op_good)
        r = with_out("01_gb_relax", good_gb(bfgs=False))
        g = r["gates"]
        chk("음성 bfgs converged 없음 → R1 걸림 · W^relax 비움 · 끝점 W 남음 · R3 · 무결성 못 봄", g["R1_converged_gb"]["pass"] is False
            and g["R1_converged_gb"]["why"] == ["bfgs converged 없음"] and r["W_sep_relax_J_m2"] is None and r["W_sep_rigid_J_m2"] is not None
            and g["R3_sign"]["pass"] is None and g["E_final_line_gb"]["pass"] is None and "R1_converged_gb" in r["verdict"]
            and "R3_sign" in r["unseen_gates"])
        r = with_out("01_gb_relax", good_gb(bfgs=False, maxstep=True))
        chk("음성 최대 스텝 → R1 걸림 (이유 둘)", r["gates"]["R1_converged_gb"]["pass"] is False and r["W_sep_relax_J_m2"] is None
            and r["gates"]["R1_converged_gb"]["why"] == ["bfgs converged 없음", "최대 스텝에 닿음"])
        r = with_out("01_gb_relax", good_gb(maxstep=True))
        chk("음성 'bfgs converged' 와 최대 스텝이 같이 (이어 붙인 출력) → R1 걸림 (예전 식은 통과시켰다)",
            r["gates"]["R1_converged_gb"]["pass"] is False and r["gates"]["R1_converged_gb"]["why"] == ["최대 스텝에 닿음"]
            and r["W_sep_relax_J_m2"] is None)
        r = with_out("01_gb_relax", good_gb().replace("convergence has been achieved in  14 iterations",
                                                      "convergence NOT achieved after 300 iterations: stopping", 1))
        chk("음성 중간 SCF 미수렴 · 마지막은 수렴 (scf_must_converge 끈 꼴) → R1 걸림 · 실행기 ok_out 과 같다 · 첫 SCF 미수렴 → G1 멈춤 · 대조 쌍 '첫 SCF 없음' · W^rigid 는 1 단계 두 점이라 남는다",
            r["gates"]["R1_converged_gb"]["why"] == ["중간 SCF 미수렴"] and r["W_sep_relax_J_m2"] is None and r["W_sep_rigid_J_m2"] is not None
            and r["gates"]["G1_force_first_scf"]["state"] == "멈춤" and r["gates"]["control_job"]["pairs"][0].get("note") == "첫 SCF 없음")
        r_ok = read_relax(rx)
        head, tail = gb_good.rsplit("\n\n     Total force =", 1)
        contrib = "".join(f"\n     atom {j + 1:4d} type {1:2d}   force = {0.5:14.8f}{0.0:14.8f}{0.0:14.8f}" for j in range(len(els)))
        r = with_out("01_gb_relax", head + "\n\n     The non-local contrib.  to forces" + contrib + "\n\n     Total force =" + tail)
        chk("성분 기여 줄 (verbosity high) 은 힘 블록에 안 든다 — 마지막 블록 = 합힘 줄만",
            r["states"]["01_gb_relax"]["Fmax_norm_last_eVA"] == r_ok["states"]["01_gb_relax"]["Fmax_norm_last_eVA"]
            and r["states"]["01_gb_relax"]["n_force_blocks"] == r_ok["states"]["01_gb_relax"]["n_force_blocks"])
        lines = gb_good.split("\n")
        last_row = max(i for i, ln in enumerate(lines) if ln.startswith(f"     atom {len(els):4d} type"))
        r = with_out("01_gb_relax", "\n".join(lines[:last_row] + lines[last_row + 1:]))
        chk("음성 P0-2 마지막 이온 스텝 힘 블록 원자 1줄 누락 → 앞 스텝 폴백 금지 · R2 걸림 · W 없음 · dem_input 불가",
            r["states"]["01_gb_relax"]["n_force_blocks"] == r_ok["states"]["01_gb_relax"]["n_force_blocks"] - 1
            and r["states"]["01_gb_relax"]["final_force_block_ok"] is False
            and r["states"]["01_gb_relax"]["Fmax_norm_last_eVA"] is None
            and r["states"]["01_gb_relax"]["Fmax_comp_last_eVA"] is None
            and r["gates"]["R2_force_gb"]["pass"] is False and r["W_sep_relax_J_m2"] is None
            and r["dem_input"]["eligible"] is False and r["dem_input"]["quantities"] == [])
        # Codex P0-2 반례: 앞 스텝은 문턱 통과 (0.002), 마지막 스텝은 문턱 초과 (0.08) 에서 원자 1줄 누락 → 절대 R2 통과 금지
        s_c2 = _fake_relax_out(["Li", "S"], [(-100.0, 0.002, 0.0), (-101.0, 0.08, 0.0)], mid_pos=[[0.0, 0.0, 0.0], [1.0, 1.0, 1.0]], final_pos=[[0.0, 0.0, 0.0], [1.0, 1.0, 1.0]])
        a_c2, b_c2 = s_c2.rsplit("Forces acting on atoms", 1)
        t_c2 = re.sub(r"(?m)^\s*atom\s+2\s+type[^\n]*force =[^\n]*", "", b_c2, count=1)
        put(T_out, "p02_c2", a_c2 + "Forces acting on atoms" + t_c2)
        r_c2 = parse_relax_out(os.path.join(T_out, "p02_c2.out"), 2)
        chk("음성 P0-2/GD P1-1 Codex 2스텝 반례 — 앞 스텝 0.002 · 끝 스텝 0.08 원자 2 누락 → R1 탈락 · 끝 힘 None (폴백 금지)",
            not r1_check(r_c2)[0] and r_c2["n_force_blocks"] == 1 and r_c2["final_force_block_ok"] is False
            and r_c2["Fmax_comp_last_eVA"] is None and r_c2["Fmax_norm_last_eVA"] is None)
        # P0-2: 마지막 힘 블록 원자 번호 어긋남 (1..N 아님) 또는 비유한(NaN) → R2 걸림
        bad_idx_out = gb_good[:gb_good.rindex("     atom    2 type")] + "     atom    9 type" + gb_good[gb_good.rindex("     atom    2 type") + len("     atom    2 type"):]
        r_idx = with_out("01_gb_relax", bad_idx_out)
        chk("음성 P0-2 마지막 힘 블록 원자 번호 불연속 (1,9,3..) → 끝 힘 None · R2 걸림",
            r_idx["states"]["01_gb_relax"]["final_force_block_ok"] is False and r_idx["gates"]["R2_force_gb"]["pass"] is False)
        bad_nan_i = gb_good.rindex("     atom    1 type")
        bad_nan_nl = gb_good.index("\n", bad_nan_i)
        bad_nan_out = gb_good[:bad_nan_i] + "     atom    1 type  1   force =            NaN    0.00000000    0.00000000" + gb_good[bad_nan_nl:]
        r_nan = with_out("01_gb_relax", bad_nan_out)
        chk("음성 P0-2 마지막 힘 블록 비유한 값 (NaN) → 끝 힘 None · R2 걸림",
            r_nan["states"]["01_gb_relax"]["final_force_block_ok"] is False and r_nan["gates"]["R2_force_gb"]["pass"] is False)
        r = with_out("01_gb_relax", gb_good.replace("Begin final coordinates\n\nATOMIC_POSITIONS (angstrom)\n",
                                                    "Begin final coordinates\n\nATOMIC_POSITIONS (angstrom)\n\n", 1))
        chk("끝 좌표 머리 뒤 빈 줄 → 그대로 읽는다 (RMSD 같음)", r["rmsd"]["01_gb_relax"] == r_ok["rmsd"]["01_gb_relax"]
            and r["rmsd"]["01_gb_relax"] is not None)
        def pr_txt(txt):
            put(T_out, "r1", txt)
            return parse_relax_out(os.path.join(T_out, "r1.out"))
        chk("_rel — 이름이 저장소 경로로 시작하는 옆 폴더는 밖 (이름만 · need 면 거부)",
            _rel(T + "x" + os.sep + "y.json") == "y.json" and raises(lambda: _rel(T + "x" + os.sep + "y.json", True)) is not None)
        d_w = dip_region([12.0, 30.0], 40.0)
        chk("dip_region — 진공이 셀 경계 (z = c) 를 넘는 꼴: emaxpos 는 감아 적고 구간 · 거리는 펼친 좌표로",
            d_w["emaxpos"] == round(0.5 / 40.0, 5) and d_w["region_A"] == [40.5, 41.5]
            and d_w["clearance_A"] == {"to_top_atom": 10.5, "to_bottom_image": 10.5})
        chk("음성 dip_region — 핵 z < 0 (셀 밖 · 진공은 넉넉해도)", "밖" in (raises(lambda: dip_region([-1.0, 5.0], 40.0)) or ""))
        chk("음성 _frac_inplane — 면내 기저가 겹치면 (a ∥ b) 거부", raises(lambda: _frac_inplane([[1.0, 0.0, 0.0], [2.0, 0.0, 0.0], [0.0, 0.0, 10.0]])) is not None)
        chk("_frac_inplane — 왼손 면내 기저 (b_y < 0) 도 읽는다", [round(x, 12) for x in _frac_inplane([[10.0, 0.0, 0.0], [0.0, -10.0, 0.0], [0.0, 0.0, 20.0]])([5.0, -5.0, 10.0])] == [0.5, 0.5, 0.5])
        mq0 = [[10.0, 0.0, 0.0], [0.0, 10.0, 0.0], [0.0, 0.0, 20.0]]
        chk("음성 ps_bonds_check — P 가 없다", "P 가 없다" in (raises(lambda: ps_bonds_check(mq0, [("Li", [1.0, 1.0, 1.0]), ("S", [2.0, 2.0, 2.0])])) or ""))
        chk("r1_check scf — 수렴 줄이 없음 (미수렴 0 개 · 마지막 수렴 아님) → SCF 미수렴", r1_check(
            {"status": "있음", "n_scf_not_converged": 0, "last_scf_converged": False, "job_done": True}, "scf") == (False, ["SCF 미수렴"]))
        gb_str = good_gb(stress=True)   # stress 블록 판독 단위 시험 (stress SCF 출력 꼴)
        r_g = pr_txt(gb_str)
        chk("판독 — P · σ_zz 는 마지막 stress 블록 (P −1.00 · 첫 블록 +1.00 아님) · 견적 18.66 GB", r_g["P_kbar"] == -1.0 and r_g["sigma_zz_kbar"] == -1.0
            and r_g["ram_GB"] == 18.66)
        chk("판독 — 견적 MB → GB (÷ 1024)", pr_txt(_fake_relax_out(els, gb_steps, final_pos=pfg, ram="1234.00 MB"))["ram_GB"] == 1234.0 / 1024.0)
        hd_, tl_ = gb_str.rsplit("total   stress", 1)
        tl_l = tl_.split("\n")
        tl_l[2] = " ".join(tl_l[2].split()[:5])
        r_s = pr_txt(hd_ + "total   stress" + "\n".join(tl_l))
        chk("음성 판독 — 마지막 stress 둘째 줄이 5 칸 → σ_zz · P 없음 (셋째 줄이 멀쩡해도)", r_s["sigma_zz_kbar"] is None and r_s["P_kbar"] is None)
        r_t = pr_txt(gb_good[:gb_good.index("End final coordinates")])
        chk("음성 판독 — 끝 좌표 블록이 잘림 (Begin 만 · End 없음) → 끝 좌표 없음", r_t["final_positions"] is None)
        r_n = pr_txt(_fake_relax_out(els, [(Eg0, (-0.05, 0.0, 0.0), 1.0)], final_pos=pfg))
        chk("판독 — 힘 성분 최대는 절대값 (−0.05 → 0.05) · 크기도 0.05", abs(r_n["Fmax_comp_last_eVA"] - 0.05) < 1e-6
            and abs(r_n["Fmax_norm_last_eVA"] - 0.05) < 1e-6)
        gd_ = os.path.join(T, "gpm")
        os.makedirs(gd_)
        open(os.path.join(gd_, "gpumem.csv"), "w").write("0, 12000\n0, 11000\n0, 14000\n0, 13000\n0, 9000\n")
        open(os.path.join(gd_, "chain.log"), "w").write("[t] 시작 01_gb_relax (gpumem 줄 0)\n[t] 시작 01_gb_relax (gpumem 줄 2)\n"
                                                        "[t] 시작 02_open_relax (gpumem 줄 4)\n")
        gpk = _gpumem_peaks(gd_, ["01_gb_relax", "02_open_relax"])["per_state_GiB"]
        chk("gpumem — 같은 상태를 다시 시작 (이어 돌리기) → 두 구간의 최대 (뒤 구간이 더 커도)", abs(gpk["01_gb_relax"] - 14000 / 1024) < 1e-12
            and abs(gpk["02_open_relax"] - 9000 / 1024) < 1e-12)
        open(os.path.join(gd_, "chain.log"), "w").write("[t] 시작 01_gb_relax (gpumem 줄 0)\n[t] 시작 01_gb_relax (gpumem 줄 5)\n")
        gpk = _gpumem_peaks(gd_, ["01_gb_relax", "02_open_relax"])["per_state_GiB"]
        chk("gpumem — 다시 시작한 구간에 표본이 없으면 앞 구간 최대를 남긴다", abs(gpk["01_gb_relax"] - 14000 / 1024) < 1e-12)
        scf_1 = _fake_relax_out(els, gb_steps[:1], bfgs=False, stress=False, cell=cell_g, init_pos=p0g, input_name="01_gb_relax.in")
        scf_1_bad = _fake_relax_out(els, gb_steps[:1], bfgs=False, last_conv=False, done=False, stress=False, cell=cell_g, init_pos=p0g, input_name="01_gb_relax.in")
        chk("r1_check — 출력 없음 · scf 꼴 (미수렴 · JOB DONE 없음 · 양성 · 이온좌표/다중SCF 거부)",
            r1_check({"status": "없음"}) == (False, ["출력 없음"])
            and r1_check(pr_txt(scf_1_bad), "scf") == (False, ["SCF 미수렴", "JOB DONE 없음"])
            and r1_check(pr_txt(scf_1), "scf") == (True, [])
            and r1_check(pr_txt(good_gb(bfgs=False)), "scf")[0] is False
            and r1_check(pr_txt(good_gb()), "vc-relax") == (True, [])
            and r1_check(pr_txt(good_gb(bfgs=False)), "vc-relax") == (False, ["bfgs converged 없음"]))
        r = with_out("01_gb_relax", good_gb(done=False))
        chk("음성 JOB DONE 없음 → R1 걸림 · W^relax 비움", r["gates"]["R1_converged_gb"]["why"] == ["JOB DONE 없음"]
            and r["W_sep_relax_J_m2"] is None)
        r = with_out("01_gb_relax", good_gb(last_conv=False))
        chk("음성 마지막 SCF 미수렴 → R1 걸림 · 첫 SCF 는 수렴이라 끝점 W 남음", r["gates"]["R1_converged_gb"]["why"] == ["마지막 SCF 미수렴"]
            and r["W_sep_relax_J_m2"] is None and r["W_sep_rigid_J_m2"] is not None)
        r = with_out("01_gb_relax", good_gb(final_e=Egf + 1e-4))
        chk("음성 Final energy ≠ 마지막 ! (1e-4 Ry) → 무결성 걸림 · W^relax 비움 · R1 은 통과", r["gates"]["E_final_line_gb"]["pass"] is False
            and r["gates"]["R1_converged_gb"]["pass"] is True and r["W_sep_relax_J_m2"] is None and "E_final_line_gb" in r["verdict"])
        r = with_out("01_gb_relax", good_gb(steps=gb_steps[:-1] + [(Egf + 0.001, 0.01, -1.0)]) + gb_good)
        chk("음성 다 끝난 출력 둘을 이어 붙임 (복수 bfgs converged · 'Final energy' 줄 둘) → R1 걸림 · W^relax 비움",
            r["gates"]["R1_converged_gb"]["pass"] is False
            and r["gates"]["E_final_line_gb"]["n_final_energy_lines"] == 2
            and r["W_sep_relax_J_m2"] is None)
        fe_ln = next(ln for ln in gb_good.splitlines() if "Final energy" in ln)
        r = with_out("01_gb_relax", gb_good.replace(fe_ln, fe_ln + "\n" + fe_ln, 1))
        chk("음성 'Final energy' 줄 중복 (R1 은 통과 · 마지막 ! = 마지막 Final) → 무결성 걸림 · W^relax 비움",
            r["gates"]["R1_converged_gb"]["pass"] is True and r["gates"]["E_final_line_gb"]["pass"] is False
            and r["gates"]["E_final_line_gb"]["n_final_energy_lines"] == 2 and abs(r["gates"]["E_final_line_gb"]["Final_minus_last_Ry"]) < 1e-8
            and r["W_sep_relax_J_m2"] is None)
        r = with_out("01_gb_relax", good_gb(final_e=Egf - 5e-6))
        chk("음성 Final energy 가 마지막 ! 보다 5e-6 Ry 아래 → 무결성 걸림 (문턱 1e-6 · 차의 부호 무관)", r["gates"]["E_final_line_gb"]["pass"] is False
            and r["W_sep_relax_J_m2"] is None)
        r = with_out("01_gb_relax", good_gb(steps=gb_steps[:-1] + [(Egf, 0.03, -1.0)]))
        chk("음성 입계 끝 힘 0.03 eV/Å → R2 걸림 · W^relax 비움", r["gates"]["R2_force_gb"]["pass"] is False
            and "note" not in r["gates"]["R2_force_gb"] and r["W_sep_relax_J_m2"] is None and "R2_force_gb" in r["verdict"])
        r = with_out("01_gb_relax", good_gb(steps=gb_steps[:-1] + [(Egf, (0.02, 0.02, 0.0), -1.0)]))
        chk("힘 (0.02, 0.02, 0) — 크기 0.028 > 0.026 · 성분 0.02 ≤ 0.026 → R2 통과 (QE 성분 기준 · θ 개정 1 B) · 크기는 기록 · 주석",
            r["gates"]["R2_force_gb"]["pass"] is True and "기록만" in r["gates"]["R2_force_gb"].get("note", "")
            and abs(r["gates"]["R2_force_gb"]["Fmax_comp_eVA"] - 0.02) < 1e-6
            and abs(r["gates"]["R2_force_gb"]["Fmax_norm_eVA"] - 0.02 * math.sqrt(2)) < 1e-6 and r["W_sep_relax_J_m2"] is not None
            and r["verdict"] == OKV and "성분" in r["gates"]["R2_force_gb"]["rule"])
        r = with_out("01_gb_relax", good_gb(steps=gb_steps[:-1] + [(Egf, (0.0, 0.0, -0.027), -1.0)]))
        chk("음성 힘 (0, 0, −0.027) — 성분 |F_z| 0.027 > 0.026 → R2 걸림 (절대값 · z 성분) · W^relax 비움",
            r["gates"]["R2_force_gb"]["pass"] is False and abs(r["gates"]["R2_force_gb"]["Fmax_comp_eVA"] - 0.027) < 1e-6
            and r["W_sep_relax_J_m2"] is None)
        r = with_out("01_gb_relax", good_gb(steps=gb_steps[:-1] + [(Egf, 0.025, -1.0)]))
        chk("R2 경계 — 끝 힘 0.025 → 통과", r["gates"]["R2_force_gb"]["pass"] is True and r["verdict"] == OKV)
        r = with_out("02_open_relax", good_op(steps=op_steps[:-1] + [(Eof, 0.03, 0.1)]))
        chk("음성 열린 상태 끝 힘 0.03 → R2_force_open 걸림 · W^relax 비움", r["gates"]["R2_force_open"]["pass"] is False
            and r["W_sep_relax_J_m2"] is None)
        r = with_out("02_open_relax", good_op(steps=op_steps[:-1] + [(Egf - 0.01, 0.012, 0.1)]))
        chk("음성 W^relax ≤ 0 → R3 걸림 (값은 남고 판정 줄에)", r["gates"]["R3_sign"]["pass"] is False and r["W_sep_relax_J_m2"] < 0
            and "R3_sign" in r["verdict"])
        r = with_out("02_open_relax", good_op(steps=op_steps[:-1] + [(Egf + 0.42 * KJ, 0.012, 0.1)]))
        chk("음성 W^relax 0.42 > W^rigid + 0.01 → R3 걸림", r["gates"]["R3_sign"]["pass"] is False
            and abs(r["gates"]["R3_sign"]["W_relax_minus_W_rigid_J_m2"] - (0.42 - w10)) < 1e-6)
        r = with_out("02_open_relax", good_op(steps=op_steps[:-1] + [(Egf + (w10 + 0.009) * KJ, 0.012, 0.1)]))
        chk("R3 경계 — W^relax = W^rigid + 0.009 → 통과", r["gates"]["R3_sign"]["pass"] is True)
        r = with_out("01_gb_relax", good_gb(steps=gb_steps[:-1] + [(Egf, 0.01, 20.0)], stress=True))
        chk("이완 출력에 stress 블록이 있어도 R4 는 그것을 안 읽는다 (stress SCF 폴더만 · 개정 5)", r["R4_correction_J_m2"] is None
            and r["gates"]["R4_pressure"]["state"] == "stress 없음" and r["verdict"] == OKV)
        r = with_out("02_open_relax", good_op(efield=[-2e-5, -1.5e-5, -0.002]))
        chk("R5 보정 0.0054 > 0.005 J/m² → 표지 (멈춤 아님 · 판정 그대로)", r["gates"]["R5_dipole"]["state"] == "표지"
            and r["verdict"] == OKV)
        r = with_out("02_open_relax", good_op(efield=None))
        chk("음성 dipfield 입력인데 'electric field correction' 줄 없음 → R5 걸림", r["gates"]["R5_dipole"]["pass"] is False
            and "R5_dipole" in r["verdict"])
        r = with_out("01_gb_relax", good_gb(steps=[(Eg0, 0.5, 5.0)] + gb_steps[1:]))
        chk("음성 입계 첫 SCF 힘 0.5 → G1 멈춤 · 판정 걸림", r["gates"]["G1_force_first_scf"]["state"] == "멈춤"
            and "G1_force_first_scf" in r["verdict"])
        r = with_out("01_gb_relax", good_gb(steps=[(Eg0, 0.2, 5.0)] + gb_steps[1:]))
        chk("입계 첫 SCF 힘 0.2 → G1 표지 (멈춤 아님)", r["gates"]["G1_force_first_scf"]["state"] == "표지" and r["verdict"] == OKV)
        r = with_out("01_gb_relax", good_gb(steps=[(Eg0 + 0.003 / RY_EV, 0.08, 5.0)] + gb_steps[1:]))
        chk("음성 대조 잡 입계 첫 SCF +3 meV → 걸림 · W^rigid 는 1 단계 δ 10 − δ 0 그대로 (입계 첫 SCF 를 안 쓴다)", r["gates"]["control_job"]["pass"] is False
            and abs(r["gates"]["control_job"]["pairs"][0]["dE_meV"] - 3.0) < 1e-3 and abs(r["W_sep_rigid_J_m2"] - w10) < 1e-6)
        r = with_out("01_gb_relax", good_gb(steps=[(Eg0 + 0.0019 / RY_EV, 0.08, 5.0)] + gb_steps[1:]))
        chk("대조 잡 경계 +1.9 meV → 통과", r["gates"]["control_job"]["pass"] is True)
        r = with_out("01_gb_relax", good_gb(steps=[(Eg0 - 0.003 / RY_EV, 0.08, 5.0)] + gb_steps[1:]))
        chk("음성 대조 잡 입계 첫 SCF −3 meV → 걸림 (차의 부호 무관)", r["gates"]["control_job"]["pass"] is False
            and abs(r["gates"]["control_job"]["pairs"][0]["dE_meV"] + 3.0) < 1e-3)
        rp_ = os.path.join(rig, "15_d10p00.out")
        keep = rd(rp_)
        open(rp_, "w").write(keep + "\n")
        r = read_relax(rx)
        open(rp_, "w").write(keep)
        chk("음성 대조 기준 출력이 바뀜 (sha256) → 대조 잡 걸림", r["gates"]["control_job"]["pass"] is False
            and "sha256" in r["gates"]["control_job"]["pairs"][1]["note"])
        rin_ = os.path.join(rig, "01_d00p00.in")
        keep = rd(rin_)
        open(rin_, "w").write(keep.replace("ecutrho     = 520", "ecutrho     = 416"))
        msg = raises(lambda: prepare_relax(src, "syn", os.path.join(T, "n_ctl"), "시험", "시험", control_ref=rig))
        open(rin_, "w").write(keep)
        chk("음성 대조 기준 입력이 다름 (ecutrho) → prepare 거부 · 폴더 안 씀", msg is not None and "대조 잡" in msg
            and not os.path.exists(os.path.join(T, "n_ctl")))
        real_wri = globals()["write_relax_input"]
        globals()["write_relax_input"] = lambda *a_, **k_: real_wri(*a_, **k_).replace("ecutrho     = 520", "ecutrho     = 416")
        try:
            msg = raises(lambda: prepare_relax(src, "syn", os.path.join(T, "n_self"), "시험", "시험"))
        finally:
            globals()["write_relax_input"] = real_wri
        chk("음성 이완 입력이 끼운 줄 밖에서 1 단계 꼴과 다름 (대조 기준 없이도) → prepare 거부 · 폴더 안 씀", msg is not None
            and "1 단계 꼴과 다르다" in msg and not os.path.exists(os.path.join(T, "n_self")))
        rig2 = os.path.join(T, "rig2")
        shutil.copytree(rig, rig2)
        rm2 = json.load(open(os.path.join(rig2, "manifest.json"), encoding="utf-8"))
        rm2["points"] = [p for p in rm2["points"] if not (p["kind"] == "main" and p["delta_A"] == OPEN_DELTA_A)]
        jdump(os.path.join(rig2, "manifest.json"), rm2)
        msg = raises(lambda: prepare_relax(src, "syn", os.path.join(T, "n_ctl2"), "시험", "시험", control_ref=rig2))
        chk("음성 대조 기준에 δ 10 주 점이 없다 → prepare 거부 (하나가 아니다)", msg is not None and "하나가 아니다" in msg)
        for f_, old, newt in (("manifest.json", '"ref_wad_xie_J_m2": 0.28', '"ref_wad_xie_J_m2": 0.35'),
                              ("01_gb_relax.in", "ecutwfc     = 52", "ecutwfc     = 50"), ("R0.txt", "LIMIT_GB=23", "LIMIT_GB=30")):
            fp = os.path.join(rx, f_)
            keep = rd(fp)
            open(fp, "w").write(keep.replace(old, newt))
            r = read_relax(rx)
            open(fp, "w").write(keep)
            chk(f"음성 {f_} 고침 → inputs_sha256 걸림", keep.count(old) == 1 and r["gates"]["inputs_sha256"]["pass"] is False
                and f_ in r["gates"]["inputs_sha256"]["bad"] and "inputs_sha256" in r["verdict"])
        keep = rd(g2ok)
        open(g2ok, "a").write(" ")
        r = read_relax(rx)
        open(g2ok, "w").write(keep)
        chk("음성 빌린 1 단계 판독이 바뀜 (sha256) → G2 걸림", r["gates"]["G2_plateau"]["pass"] is False and "sha256" in r["gates"]["G2_plateau"]["note"])
        for nm, pre in (("rb", dict(g2_borrow=g2no)), ("rs", dict(ref_wad=0.20)), ("rs2", dict(ref_wad=0.50))):
            td_ = os.path.join(T, nm)
            prepare_relax(src, "syn", td_, "시험", "시험", **pre)
            for f_ in ("01_gb_relax", "02_open_relax"):
                shutil.copy(os.path.join(rx, f_ + ".out"), td_)
                _stamp_test_receipt(td_, f_)
            open(os.path.join(td_, "done.txt"), "w").write("RC=0 WALL_S=10\n")
        r = read_relax(os.path.join(T, "rb"))
        chk("음성 빌린 1 단계 G2 걸림 → G2 걸림", r["gates"]["G2_plateau"]["pass"] is False and "G2_plateau" in r["verdict"])
        r = read_relax(os.path.join(T, "rs"))
        chk("음성 설정 점검 |W^relax − Xie 0.20| = 0.15 > 0.10 → 걸림 · W^rigid 기준 없음 → R3 걸림 · G2 · R0 · R4 못 봄 · 대조 없음",
            r["gates"]["setting_check"]["pass"] is False and "setting_check" in r["verdict"] and r["gates"]["R3_sign"]["pass"] is False
            and r["W_sep_rigid_J_m2"] is None and r["W_sep_relax_J_m2"] is not None
            and r["unseen_gates"] == ["R0_mem", "R4_pressure", "G2_plateau"] and "control_job" not in r["gates"]
            and r["verdict"].endswith("(못 본 게이트: R0_mem · R4_pressure · G2_plateau)"))
        r = read_relax(os.path.join(T, "rs2"))
        chk("음성 설정 점검 W^relax 가 Xie 0.50 보다 0.15 아래 → 걸림 (차의 부호 무관)", r["gates"]["setting_check"]["pass"] is False)
        # 강체 δ 8 · δ 10 점 (r8 · 개정 5 ②⑨ · 111 · 110 꼴) — G2 · W^rigid · 같은 계 대조 쌍 · 강체 점 R1
        E8, E10 = e0 + uber_curve(8.0, Wu, lu) * KJ, Eo0
        g2a, g2r = RELAX_GATES["G2_plateau_abs_J_m2"], RELAX_GATES["G2_plateau_rel"] * abs(w10)
        chk("G2 시험 — 두 문턱 (절대 · 2 %) 이 시험 W 에서 갈린다 (사이 점이 뜻을 가진다)", abs(g2a - g2r) > 1e-3)
        put(r8, "03_gb_relax", gb_good)
        put(r8, "04_open_relax", op_good)
        open(os.path.join(r8, "done.txt"), "w").write("RC=0 WALL_S=10\n")

        def scf_out(tag, e, d=r8, **kw):
            el_s, pos_s, cell_s = _input_geom(os.path.join(d, tag + ".in"))
            a_ = dict(bfgs=False, stress=False, cell=cell_s, init_pos=pos_s, input_name=tag + ".in")
            a_.update(kw)
            return _fake_relax_out(el_s, [(e, 0.001, 0.0)], **a_)
        put(r8, "02_rigid_d10p00", scf_out("02_rigid_d10p00", E10))
        for e8, dn, want, nm in ((E8, True, True, "δ 8 · δ 10 강체 점 → G2 = |ΔE(10) − ΔE(8)|/A ≤ 0.005 · 2 % → 통과"),
                                 (E8 - 0.01 * KJ, True, False, "음성 δ 8 점 0.01 J/m² 아래 → G2 걸림"),
                                 (E8, False, False, "음성 δ 8 점 미완 (JOB DONE 없음) → G2 걸림 · 그 점 R1 걸림"),
                                 (E8 + 0.01 * KJ, True, False, "음성 δ 8 점 0.01 J/m² 위 → G2 걸림 (차의 부호 무관)"),
                                 (e0 + (w10 - 0.5 * (g2a + g2r)) * KJ, True, False, "음성 δ 8 점 — 두 문턱 사이 → G2 걸림 (둘 다 지켜야 통과)")):
            put(r8, "01_rigid_d08p00", scf_out("01_rigid_d08p00", e8, done=dn))
            r = read_relax(r8)
            chk(nm, r["gates"]["G2_plateau"]["pass"] is want and (not want or abs(r["gates"]["G2_plateau"]["diff_J_m2"]
                                                                                 - abs(w10 - uber_curve(8.0, Wu, lu))) < 1e-6)
                and r["gates"]["R1_converged_01_rigid_d08p00"]["pass"] is dn)
        put(r8, "01_rigid_d08p00", scf_out("01_rigid_d08p00", E8))
        r = read_relax(r8)
        cj = r["gates"]["control_job"]
        chk("r8 양성 — W^rigid = [E(δ 10 강체) − E(입계 첫 SCF)]/A = w10 · 대조 쌍 열림 ↔ δ 10 강체 0 meV · R5 칸 · 판정 (R4 만 못 봄)",
            abs(r["W_sep_rigid_J_m2"] - w10) < 1e-6 and r["W_sep_rigid_def"]["source"] == "강체 점"
            and [(p["tag"], p["ref_tag"], p["ref_kind"]) for p in cj["pairs"]] == [("04_open_relax", "02_rigid_d10p00", "state")]
            and abs(cj["pairs"][0]["dE_meV"]) < 1e-6 and abs(cj["pairs"][0]["R5_efield_corr_first_meV"] - ef[0] * RY_EV * 1000.0) < 1e-9
            and cj["pass"] is True and r["verdict"] == "게이트 통과 (못 본 게이트: R0_mem · R4_pressure · setting_check)")
        put(r8, "02_rigid_d10p00", scf_out("02_rigid_d10p00", E10 - 0.003 / RY_EV))
        r = read_relax(r8)
        chk("음성 대조 쌍 — 열린 첫 SCF 가 δ 10 강체보다 3 meV 위 → 걸림 (멈추고 설정 점검) · W^rigid 는 δ 10 강체로",
            r["gates"]["control_job"]["pass"] is False and abs(r["gates"]["control_job"]["pairs"][0]["dE_meV"] - 3.0) < 1e-3
            and abs(r["W_sep_rigid_J_m2"] - (w10 - 0.003 / RY_EV * RY_EV / A * EV_A2_TO_J_M2)) < 1e-6)
        put(r8, "02_rigid_d10p00", scf_out("02_rigid_d10p00", E10))
        put(r8, "04_open_relax", good_op(steps=[(Eo0 + 0.003 / RY_EV,) + tuple(op_steps[0][1:])] + op_steps[1:],
                                         efield=[0.003 / RY_EV] + ef[1:]))
        r = read_relax(r8)
        chk("음성 대조 쌍 — dipfield 보정을 빼지 않는다: 열린 첫 SCF = δ 10 강체 + 3 meV (그 3 meV 가 보정 에너지) → 걸림 · R5 칸 3 meV",
            r["gates"]["control_job"]["pass"] is False and abs(r["gates"]["control_job"]["pairs"][0]["dE_meV"] - 3.0) < 1e-3
            and abs(r["gates"]["control_job"]["pairs"][0]["R5_efield_corr_first_meV"] - 3.0) < 1e-3)
        put(r8, "04_open_relax", op_good)
        put(r8, "02_rigid_d10p00", scf_out("02_rigid_d10p00", E10, last_conv=False))
        r = read_relax(r8)
        chk("음성 δ 10 강체 점 미수렴 → 그 점 R1 걸림 · W^rigid 없음 → R3 걸림 · G2 걸림 · 대조 쌍 걸림 (기준 없음)",
            r["gates"]["R1_converged_02_rigid_d10p00"]["pass"] is False and r["W_sep_rigid_J_m2"] is None
            and r["gates"]["R3_sign"]["pass"] is False and r["gates"]["G2_plateau"]["pass"] is False
            and r["gates"]["control_job"]["pass"] is False and "기준 상태" in r["gates"]["control_job"]["pairs"][0]["note"])
        os.remove(os.path.join(r8, "02_rigid_d10p00.out"))
        r = read_relax(r8)
        chk("음성 δ 10 강체 출력 없음 → R1 '출력 없음' · W^rigid 없음", r["gates"]["R1_converged_02_rigid_d10p00"]["why"] == ["출력 없음"]
            and r["W_sep_rigid_J_m2"] is None)
        # G2 상대 문턱은 |W(10)| 의 2 % — W(10) 이 음수여도 문턱은 양수 (δ 8 점이 δ 10 과 같으면 통과)
        wneg = _jm2(Eg0 - 0.01, Eg0, A)
        put(r8, "02_rigid_d10p00", scf_out("02_rigid_d10p00", Eg0 - 0.01))
        put(r8, "01_rigid_d08p00", scf_out("01_rigid_d08p00", Eg0 - 0.01))
        r = read_relax(r8)
        chk("G2 — 강체 W(10) < 0 · δ 8 점 = δ 10 → 차 0 · 상대 문턱 2 % |W(10)| (양수) → 통과", wneg < 0
            and abs(r["W_sep_rigid_J_m2"] - wneg) < 1e-9 and r["gates"]["G2_plateau"]["pass"] is True and r["gates"]["G2_plateau"]["diff_J_m2"] < 1e-9)
        put(r8, "02_rigid_d10p00", scf_out("02_rigid_d10p00", E10))
        put(r8, "01_rigid_d08p00", scf_out("01_rigid_d08p00", E8))
        # R0
        r0p = os.path.join(rx, R0_GATE_FILE)
        keep = rd(r0p)
        for nm, txt in (("3 장 none", "NGPU=3 PER_CARD_GB=none BASIS=식 없음\n"), ("2 장 23.36 GB", "NGPU=2 PER_CARD_GB=23.36 BASIS=x\n"),
                        ("못 읽음", "엉뚱한 줄\n")):
            open(r0p, "w").write(txt)
            r = read_relax(rx)
            chk(f"음성 R0 기록 {nm} → R0 걸림", r["gates"]["R0_mem"]["pass"] is False and "R0_mem" in r["verdict"])
        os.remove(r0p)
        r = read_relax(rx, stress_dir=sx)
        chk("R0 기록 없음 → 못 봄 (None) · 판정 '게이트 통과 (못 본 게이트: R0_mem)'", r["gates"]["R0_mem"]["pass"] is None
            and r["verdict"] == "게이트 통과 (못 본 게이트: R0_mem)")
        open(r0p, "w").write(keep)
        gp = os.path.join(rx, "gpumem.csv")
        keep = rd(gp)
        # 개정 7 (12-23): 정상으로 끝난 잡의 실측 메모리는 기록만 — 아니면 (끝 기록 · STOP · JOB DONE 가운데 하나라도 어긋나면) 걸린다
        def wr(path, txt):
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(txt)
        rxm, dn, sp_, r0_ok = json.load(open(os.path.join(rx, "manifest.json"))), os.path.join(rx, "done.txt"), os.path.join(rx, "STOPPED.txt"), rd(r0p)
        dk = rd(dn)
        wr(gp, keep + "0, 24000\n")
        r = read_relax(rx, stress_dir=sx)
        m_ = r["gates"]["R0_mem"]
        chk("개정 7 실측 24,000 MiB (23.44 GiB) > 23 · 정상으로 끝난 잡 → R0 통과 · 넘은 사실과 결정 번호를 적음 · 판정 '게이트 통과'", m_["pass"] is True
            and m_["peak_over_limit"] is True and m_["note"] == f"실측 장마다 최대 23.44 GiB > 23 — 정상으로 끝난 잡이라 기록만 (판정에 안 쓴다 · {R0_PEAK_DECISION})"
            and r["verdict"] == "게이트 통과" and r["dem_input"]["eligible"] is True)
        for nm, do, undo, why in (
                ("done.txt RC=4", lambda: wr(dn, "RC=4 WALL_S=100\n"), lambda: wr(dn, dk), "done.txt RC=4"),
                ("done.txt 없음", lambda: os.remove(dn), lambda: wr(dn, dk), "done.txt 없음"),
                ("done.txt 를 못 읽음", lambda: wr(dn, "끝\n"), lambda: wr(dn, dk), "done.txt 형식 오류 (끝)"),
                ("STOPPED.txt 있음", lambda: wr(sp_, "STOP x\n"), lambda: os.remove(sp_), "STOPPED.txt 있음"),
                ("STOPPED.txt 가 끊긴 링크", lambda: os.symlink("없는 곳", sp_), lambda: os.remove(sp_), "STOPPED.txt 있음"),
                ("둘째 단계에 JOB DONE 없음", lambda: put(rx, "02_open_relax", good_op(done=False)), lambda: put(rx, "02_open_relax", op_good), "JOB DONE 없는 단계 (02_open_relax)"),
                ("첫 단계 출력 없음", lambda: os.remove(os.path.join(rx, "01_gb_relax.out")), lambda: put(rx, "01_gb_relax", gb_good), "JOB DONE 없는 단계 (01_gb_relax)")):
            do()
            m_ = _r0_state(rx, rxm)
            undo()
            chk(f"음성 개정 7 실측 > 23 · {nm} → R0 걸림 · 까닭", m_["pass"] is False and m_["peak_over_limit"] is True
                and m_["note"] == f"실측 장마다 최대 23.44 GiB > 23 — 정상으로 끝나지 않은 잡이라 걸림 ({why})")
        cman = json.loads(json.dumps(rxm))
        cman["states"][0].update(run="carried", carried={"in": "없음.in", "out": "없음.out", "in_sha256": "0", "out_sha256": "0", "from": "없음"})
        chk("개정 7 옮겨 온 앞 단계는 '이 폴더에서 돈 단계' 가 아니다 — 그 출력이 없어도 정상 종료로 본다", _ended_normally(rx, cman) == (True, None))
        for nm, gate, note in (("어림 23.36", "NGPU=3 PER_CARD_GB=23.36 LIMIT_GB=23 RESULT=넘음\n", "RESULT=넘음 ≠ 통과"), ("LIMIT_GB 24", r0_ok.replace("LIMIT_GB=23", "LIMIT_GB=24"), "LIMIT_GB=24 ≠ 23")):
            wr(r0p, gate)
            m_ = _r0_state(rx, rxm)
            chk(f"음성 개정 7 은 시작 전 어림 쪽 규칙을 안 푼다 — 정상 종료 · 실측 > 23 · {nm} → 걸림 · 까닭 둘 다", m_["pass"] is False and "기록만" in m_["note"] and note in m_["note"])
        wr(r0p, r0_ok)
        wr(dn, "RC=4 WALL_S=100\n")
        for mib, over in ((23552, False), (23553, True)):   # 23 GiB = 23,552 MiB
            wr(gp, keep + f"0, {mib}\n")
            m_ = _r0_state(rx, rxm)
            chk(f"개정 7 경계 — 비정상 종료 · 실측 {mib} MiB → {'걸림' if over else '통과 (문턱 그 자리는 안 넘은 것) · 비고 없음'}", m_["pass"] is (not over)
                and m_["peak_over_limit"] is over and ("note" in m_) is over)
        wr(dn, dk)
        wr(gp, keep)
        r = with_out("02_open_relax", good_op(bfgs=False))
        sc2 = os.path.join(T, "sum2.csv")
        wrote = write_relax_summary_csv(r, sc2)
        sm2 = {q["quantity"]: q for q in csv.DictReader(open(sc2))} if wrote else {}
        chk("음성 P0-1 열린 상태 R1 걸림 → 요약 W_sep_relax 칸 비움 · 끝점 칸 남음 · 모든 열 dem_input=no", wrote
            and sm2["W_sep_relax"]["value"] == "" and sm2["W_sep_rigid"]["value"] != ""
            and all(x["dem_input"] == "no" for x in sm2.values()) and r["dem_input"]["eligible"] is False
            and r["gates"]["R1_converged_open"]["pass"] is False)
        # Q2: 열린 이완 끝 구조에서 원자가 쌍극자 톱니 구간으로 침범하면 R5 걸림 · DEM 불가
        pfo_bad = [list(p) for p in pfo]
        dip_mid = sum(rep["dipole_open"]["region_A"]) / 2.0
        pfo_bad[0][2] = dip_mid
        r_dip = with_out("02_open_relax", good_op(final_pos=pfo_bad))
        chk("음성 P0-2 Q2 열린 이완 끝 구조가 쌍극자 톱니 진공 구간 침범 → R5_dipole 걸림 · dem_input=no",
            r_dip["gates"]["R5_dipole"]["pass"] is False and r_dip["gates"]["R5_dipole"]["final_dip_region"]["inside_atoms"] >= 1
            and "R5_dipole" in r_dip["verdict"] and r_dip["dem_input"]["eligible"] is False)
        pfo_near = [list(p) for p in pfo]
        pfo_near[0][2] = rep["dipole_open"]["region_A"][0] - 2.0
        r_dip2 = with_out("02_open_relax", good_op(final_pos=pfo_near))
        chk("음성 P0-2 Q2 열린 이완 끝 구조가 톱니 여유 2 Å (< 4 Å) → R5_dipole 걸림 · dem_input=no",
            r_dip2["gates"]["R5_dipole"]["pass"] is False and r_dip2["gates"]["R5_dipole"]["final_dip_region"]["pass"] is False
            and "R5_dipole" in r_dip2["verdict"] and r_dip2["dem_input"]["eligible"] is False)
        rz = os.path.join(T, "rz")
        prepare_relax(src, "syn", rz, "시험", "시험")
        r = read_relax(rz)
        sc3 = os.path.join(T, "sum3.csv")
        chk("음성 출력 없음 → R1 둘 다 '출력 없음' · W 없음 · 요약 CSV 안 씀", r["gates"]["R1_converged_gb"]["why"] == ["출력 없음"]
            and r["gates"]["R1_converged_open"]["pass"] is False and r["W_sep_relax_J_m2"] is None and r["W_sep_rigid_J_m2"] is None
            and not write_relax_summary_csv(r, sc3) and not os.path.exists(sc3))
        # P0-1: 실패한 내보내기는 기존 낡은 CSV 를 남기지 않는다 (제거)
        open(sc3, "w", encoding="ascii").write("stale prior eligible csv\n")
        chk("음성 P0-1 실패한 요약 CSV 내보내기 → 기존 낡은 CSV 제거 (잔존 금지)",
            not write_relax_summary_csv({}, sc3) and not os.path.exists(sc3))
        tail1 = ("\n     Forces acting on atoms (cartesian axes, Ry/au):\n\n     atom    1 type  1   force =     1.00000000"
                 "    0.00000000    0.00000000\n\n     Total force =     1.000000     Total SCF correction =     0.000001\n")
        tail2 = "\n     Forces acting on atoms (cartesian axes, Ry/au):\n\n" + "".join(
            f"     atom {j + 1:4d} type  1   force =     1.00000000    0.00000000    0.00000000\n" for j in range(8))
        tail3 = tail2 + "\n     Total force =     2.828427     Total SCF correction =     0.000001\n"
        chk("원자 수가 모자란 힘 블록 (1 / 8) 과 Total force 없는 힘 블록은 _force_blocks 가 안 센다",
            _force_blocks(tail1, 8) == [] and _force_blocks(tail2, 8) == [] and len(_force_blocks(tail3, 8)) == 1)
        r = with_out("01_gb_relax", good_gb(extra_tail=tail1))
        chk("GA P1-2 음성 최종좌표 뒤 불완전 힘 블록 (1 / 8) → R1·R2 모두 걸림",
            r["gates"]["R1_converged_gb"]["pass"] is False and r["gates"]["R2_force_gb"]["pass"] is False)
        r = with_out("01_gb_relax", good_gb(extra_tail=tail2))
        chk("GA P1-2 음성 최종좌표 뒤 Total force 없는 힘 블록 → R1·R2 모두 걸림",
            r["gates"]["R1_converged_gb"]["pass"] is False and r["gates"]["R2_force_gb"]["pass"] is False)
        r = with_out("01_gb_relax", good_gb(extra_tail=tail3))
        chk("음성 다 쓴 힘 블록 (8 / 8 · Total force) 은 센다 → R1·R2 걸림",
            r["gates"]["R1_converged_gb"]["pass"] is False and r["gates"]["R2_force_gb"]["pass"] is False)
        chk("음성 read_relax 에 1 단계 폴더 → 거부", raises(lambda: read_relax(rig)) is not None)
        # ── FI R2 음성/양성 점검 (P0-1 작업 실패/영수증/구 러너 · P0-2 NaN/격자·좌표/JSON-선-CSV · P1-5 마지막 open 전기장 누락) ──
        open(os.path.join(rx, "done.txt"), "w").write("RC=7 WALL_S=10\n")
        open(os.path.join(rx, "STOPPED.txt"), "w").write("STOP 02_open_relax rc=7\n")
        r_f7 = read_relax(rx, stress_dir=sx)
        sc_f7 = os.path.join(T, "sum_f7.csv")
        write_relax_summary_csv(r_f7, sc_f7)
        chk("음성 FI P0-1 done.txt RC=7 + STOPPED.txt → runner_status 걸림 · dem_input=no · CSV yes 0줄",
            r_f7["gates"]["runner_status"]["pass"] is False and r_f7["dem_input"]["eligible"] is False
            and [x["quantity"] for x in csv.DictReader(open(sc_f7)) if x["dem_input"] == "yes"] == [])
        open(os.path.join(rx, "done.txt"), "w").write("RC=0 WALL_S=100\n")
        r_stop_only = read_relax(rx, stress_dir=sx)
        chk("음성 FI P0-1 done.txt RC=0 이어도 STOPPED.txt 존재 → runner_status 걸림 · dem_input=no",
            r_stop_only["gates"]["runner_status"]["pass"] is False
            and r_stop_only["gates"]["runner_status"]["mode"] == "stopped"
            and r_stop_only["dem_input"]["eligible"] is False)
        open(os.path.join(rx, "done.txt"), "w").write("RC=7 WALL_S=10\n")
        os.remove(os.path.join(rx, "STOPPED.txt"))
        r_rc7 = read_relax(rx, stress_dir=sx)
        chk("음성 FI P0-1 STOPPED.txt 없어도 done.txt RC=7 → runner_status 걸림 · dem_input=no",
            r_rc7["gates"]["runner_status"]["pass"] is False and r_rc7["gates"]["runner_status"]["done_rc"] == 7
            and r_rc7["dem_input"]["eligible"] is False)
        os.remove(os.path.join(rx, "done.txt"))
        chk("음성 FI P0-1 done.txt 없음 → runner_status 걸림 · dem_input=no",
            read_relax(rx, stress_dir=sx)["gates"]["runner_status"]["pass"] is False)
        open(os.path.join(rx, "done.txt"), "w").write("RC=0 WALL_S=100\n")
        rcp2 = os.path.join(rx, "02_open_relax.receipt")
        rcp2_orig = rd(rcp2)
        for nm_r, bad_rcp in (("OUT_SHA256 불일치", rcp2_orig.replace("OUT_SHA256=", "OUT_SHA256=deadbeef")),
                              ("RC=7 영수증", rcp2_orig.replace("RC=0", "RC=7")),
                              ("RUNTIME_SHA256 불일치", rcp2_orig.replace("RUNTIME_SHA256=", "RUNTIME_SHA256=0000")),
                              ("PP_SHA256 불일치", rcp2_orig.replace("PP_SHA256=", "PP_SHA256=0000"))):
            open(rcp2, "w", encoding="utf-8").write(bad_rcp)
            r_rb = read_relax(rx, stress_dir=sx)
            chk(f"음성 FI P0-1 영수증 {nm_r} → runner_status 걸림 · dem_input=no",
                r_rb["gates"]["runner_status"]["pass"] is False and r_rb["dem_input"]["eligible"] is False)
        os.remove(rcp2)
        chk("음성 FI P0-1 영수증 부분 누락 (1/2) → runner_status 걸림 · dem_input=no",
            read_relax(rx, stress_dir=sx)["gates"]["runner_status"]["pass"] is False)
        rcp1 = os.path.join(rx, "01_gb_relax.receipt")
        rcp1_orig = rd(rcp1)
        os.remove(rcp1)
        r_leg_none = read_relax(rx, stress_dir=sx)
        chk("음성 FI P0-1 구 러너(영수증 전무 · --legacy_proof 없음) → 진단 전용 (runner_status None · dem_input=no)",
            r_leg_none["gates"]["runner_status"]["pass"] is None and r_leg_none["gates"]["runner_status"]["mode"] == "missing_receipt_legacy"
            and r_leg_none["dem_input"]["eligible"] is False and r_leg_none["W_sep_relax_J_m2"] is not None)
        rx_leg = os.path.join(T, "rx_leg")
        shutil.copytree(rx, rx_leg)
        m_leg = json.load(open(os.path.join(rx_leg, "manifest.json"), encoding="utf-8"))
        m_leg["name"] = LEGACY_010_FACE_NAME
        jdump(os.path.join(rx_leg, "manifest.json"), m_leg)
        sl_leg = [f"{_sha_file(os.path.join(rx_leg, f_))}  {f_}" for f_ in _sums(rx_leg)]
        open(os.path.join(rx_leg, "SHA256SUMS"), "w", encoding="utf-8").write("\n".join(sl_leg) + "\n")
        lp_path = os.path.join(T, "legacy_402147.json")
        lp_data = {
            "job_id": "402147", "job_name": "gbrlx010", "sacct_state": "COMPLETED", "sacct_exit_code": "0:0",
            "sacct_line": "402147|gbrlx010|COMPLETED|0:0",
            "inputs_sha256_file_sha256": _sha_file(os.path.join(rx_leg, "SHA256SUMS")),
            "done_sha256": _sha_file(os.path.join(rx_leg, "done.txt")),
            "chain_log_sha256": _sha_file(os.path.join(rx_leg, "chain.log")),
            "pseudo_sha256": _sha_file(os.path.join(rx_leg, "PSEUDO_SHA256")),
            "outputs_sha256": {"01_gb_relax": _sha_file(os.path.join(rx_leg, "01_gb_relax.out")),
                               "02_open_relax": _sha_file(os.path.join(rx_leg, "02_open_relax.out"))},
        }
        jdump(lp_path, lp_data)
        real_010_pin = APPROVED_STAGE2_010_SUMS_SHA256
        try:
            globals()["APPROVED_STAGE2_010_SUMS_SHA256"] = _sha_file(os.path.join(rx_leg, "SHA256SUMS"))
            r_leg_ok = read_relax(rx_leg, stress_dir=sx, legacy_proof=lp_path)
            chk("양성 FI P0-1 구 러너 + 유효 --legacy_proof (sacct COMPLETED 0:0 · chain.log · 출력 SHA 일치) → 공식 통과 · dem_input=yes",
                r_leg_ok["gates"]["runner_status"]["pass"] is True and r_leg_ok["dem_input"]["eligible"] is True)
            for nm_l, patch_l in (("sacct FAILED", {"sacct_state": "FAILED"}), ("exit_code 1:0", {"sacct_exit_code": "1:0"}),
                                  ("출력 SHA 불일치", {"outputs_sha256": {"01_gb_relax": "0" * 64, "02_open_relax": lp_data["outputs_sha256"]["02_open_relax"]}})):
                lp_bad = dict(lp_data, **patch_l)
                jdump(lp_path, lp_bad)
                r_lb = read_relax(rx_leg, stress_dir=sx, legacy_proof=lp_path)
                chk(f"음성 FI P0-1 위조 --legacy_proof ({nm_l}) → runner_status 걸림 · dem_input=no",
                    r_lb["gates"]["runner_status"]["pass"] is False and r_lb["dem_input"]["eligible"] is False)
        finally:
            globals()["APPROVED_STAGE2_010_SUMS_SHA256"] = real_010_pin
        open(rcp1, "w", encoding="utf-8").write(rcp1_orig)
        open(rcp2, "w", encoding="utf-8").write(rcp2_orig)
        # P1-5: 최종 open SCF 의 electric field correction 줄만 제거 (앞 스텝 기록은 유지) → 이전 스텝 승계 금지 · R5 걸림
        ef_matches = list(_EFIELD.finditer(op_good))
        ef_last = ef_matches[-1]
        ln0 = op_good.rfind("\n", 0, ef_last.start()) + 1
        ln1 = op_good.index("\n", ef_last.end())
        r_ef_miss = with_out("02_open_relax", op_good[:ln0] + op_good[ln1 + 1:])
        chk("음성 FI P1-5 최종 open SCF electric field correction 누락 (앞 스텝만 존재) → 승계 금지 · R5 걸림 · dem_input=no",
            r_ef_miss["states"]["02_open_relax"]["efield_last_Ry"] is None
            and r_ef_miss["states"]["02_open_relax"]["efield_first_Ry"] is not None
            and r_ef_miss["gates"]["R5_dipole"]["pass"] is False and r_ef_miss["dem_input"]["eligible"] is False)
        # P0-2: stress 출력 σzz=NaN · 격자 불일치(alat 91) · 원자 좌표 불일치 · JSON 직렬화 실패 시 기존 CSV 제거
        sx_orig_txt = rd(os.path.join(sx, "01_stress_scf.out"))
        si_m = _STRESS.search(sx_orig_txt)
        sb_lines = sx_orig_txt[si_m.end():].split("\n")
        sf = sb_lines[3].split(); sf[-1] = "NaN"; sb_lines[3] = "    " + "   ".join(sf)
        put(sx, "01_stress_scf", sx_orig_txt[:si_m.end()] + "\n".join(sb_lines))
        r_nan = read_relax(rx, stress_dir=sx)
        chk("음성 FI P0-2 stress σzz=NaN → R4 걸림 · stress_nonfinite · dem_input=no · JSON 직렬화 통과",
            r_nan["gates"]["R4_pressure"]["pass"] is False and r_nan["gates"]["R4_pressure"].get("stress_nonfinite") is True
            and r_nan["dem_input"]["eligible"] is False and bool(json.dumps(r_nan, allow_nan=False)))
        put(sx, "01_stress_scf", re.sub(r"(lattice parameter \(alat\)\s*=\s*)[.\d]+", r"\g<1>91.0000", sx_orig_txt, count=1))
        r_cell = read_relax(rx, stress_dir=sx)
        chk("음성 FI P0-2 다른 격자(alat=91) stress 출력 → cell_ok False · R4 걸림 · dem_input=no",
            r_cell["gates"]["R4_pressure"]["pass"] is False and r_cell["gates"]["R4_pressure"].get("cell_ok") is False
            and r_cell["dem_input"]["eligible"] is False)
        pfg_bad = [list(x) for x in pfg]; pfg_bad[0][2] += 0.5
        put(sx, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, -1.0)], bfgs=False, cell=cell_g, init_pos=pfg_bad, input_name="01_stress_scf.in"))
        r_site = read_relax(rx, stress_dir=sx)
        chk("음성 FI P0-2 다른 초기 원자 좌표 stress 출력 → sites_ok False · R4 걸림 · dem_input=no",
            r_site["gates"]["R4_pressure"]["pass"] is False and r_site["gates"]["R4_pressure"].get("sites_ok") is False
            and r_site["dem_input"]["eligible"] is False)
        put(sx, "01_stress_scf", sx_orig_txt)
        stale_j, stale_c = os.path.join(T, "stale_nan.json"), os.path.join(T, "stale_nan.csv")
        open(stale_j, "w", encoding="utf-8").write('{"old": true}\n')
        write_relax_summary_csv(rep, stale_c)
        real_rr_fn = read_relax
        argv0 = sys.argv
        try:
            globals()["read_relax"] = lambda *a_, **k_: dict(rep, W_sep_relax_J_m2=float("nan"))
            sys.argv = ["gb_rigid_separation.py", "read", "--relax", "--dir", rx, "--json", stale_j, "--summary_csv", stale_c]
            code_nan = 0
            with contextlib.redirect_stderr(io.StringIO()):
                try:
                    main()
                except SystemExit as e_:
                    code_nan = e_.code
            chk("음성 FI P0-2 CLI allow_nan=False 직렬화 실패 → rc=2 · 낡은 CSV 및 JSON 모두 제거",
                code_nan == 2 and not os.path.exists(stale_c) and not os.path.exists(stale_j))
        finally:
            globals()["read_relax"] = real_rr_fn
            sys.argv = argv0
        # ── FL R3 + FO R4 회귀 시험 (P0-1 · P0-2 · P1-1 · P1-2 · P2) ──
        # FL P0-1 + FO P0-2: --legacy_proof 단일 부모 행 정확 대조 · 탐침/역순/중첩 로그 거부 · PSEUDO_SHA256 정본 필수 · 정확한 010_0.25 이름 핀
        op_wrong_cell = re.sub(r"(?m)^ +a\(3\) = [^\n]+", "               a(3) = (0.000000 0.000000 5.000000)", op_good, count=1)
        try:
            globals()["APPROVED_STAGE2_010_SUMS_SHA256"] = _sha_file(os.path.join(rx_leg, "SHA256SUMS"))
            lp_multi = dict(lp_data, sacct_line="402147|gbrlx010|COMPLETED|0:0\n402147.extern|extern|COMPLETED|0:0")
            jdump(lp_path, lp_multi)
            r_leg_m = read_relax(rx_leg, stress_dir=sx, legacy_proof=lp_path)
            chk("양성 FL P0-1 --legacy_proof 부모+extern 모두 COMPLETED 0:0 → 공식 통과",
                r_leg_m["gates"]["runner_status"]["pass"] is True and r_leg_m["dem_input"]["eligible"] is True)
            for nm_fl, patch_fl in (
                ("부모 FAILED + extern COMPLETED", {"sacct_line": "402147|gbrlx010|FAILED|7:0\n402147.extern|extern|COMPLETED|0:0"}),
                ("batch 단계만 존재", {"sacct_line": "402147.batch|batch|COMPLETED|0:0"}),
                ("부모 ID 부분문자열 1402147", {"sacct_line": "1402147|gbrlx110|COMPLETED|0:0"}),
                ("종료코드 부분문자열 10:0", {"sacct_line": "402147|gbrlx010|COMPLETED|10:0"}),
                ("타 잡 ID/이름 일관 위조", {"job_id": "402148", "sacct_line": "402148|unrelated|COMPLETED|0:0"}),
                ("하위 단계 FAILED", {"sacct_line": "402147|gbrlx010|COMPLETED|0:0\n402147.batch|batch|FAILED|1:0"}),
            ):
                jdump(lp_path, dict(lp_data, **patch_fl))
                r_fl = read_relax(rx_leg, stress_dir=sx, legacy_proof=lp_path)
                chk(f"음성 FL P0-1 --legacy_proof {nm_fl} → 거부 · dem_input=no",
                    r_fl["gates"]["runner_status"]["pass"] is False and r_fl["dem_input"]["eligible"] is False)
            # 탐침 전용 / 혼재 / 역순 / 중첩 chain.log (FL P0-1 + FO P2)
            cl_p = os.path.join(rx_leg, "chain.log")
            cl_orig = rd(cl_p)
            for nm_cl, cl_txt in (
                ("탐침 전용", "[t] 탐침 시작 01_gb_relax (gpumem 줄 0)\n[t] 탐침 끝 01_gb_relax (gpumem 줄 1)\n"
                              "[t] 탐침 시작 02_open_relax (gpumem 줄 1)\n[t] 탐침 끝 02_open_relax (gpumem 줄 2)\n"),
                ("탐침+본계산 혼재", "[t] 탐침 시작 01_gb_relax (gpumem 줄 0)\n" + cl_orig),
                ("단계 역순(02→01)", "[t] 시작 02_open_relax (gpumem 줄 0)\n[t] 끝 02_open_relax\n[t] 시작 01_gb_relax (gpumem 줄 3)\n[t] 끝 01_gb_relax\n"),
                ("단계 중첩(01시작→02시작→01끝→02끝)", "[t] 시작 01_gb_relax (gpumem 줄 0)\n[t] 시작 02_open_relax (gpumem 줄 1)\n[t] 끝 01_gb_relax\n[t] 끝 02_open_relax\n"),
            ):
                open(cl_p, "w", encoding="utf-8").write(cl_txt)
                jdump(lp_path, dict(lp_data, chain_log_sha256=_sha_file(cl_p)))
                r_clb = read_relax(rx_leg, stress_dir=sx, legacy_proof=lp_path)
                open(cl_p, "w", encoding="utf-8").write(cl_orig)
                chk(f"음성 FL/FO --legacy_proof {nm_cl} chain.log → 거부 · dem_input=no",
                    r_clb["gates"]["runner_status"]["pass"] is False and r_clb["dem_input"]["eligible"] is False)
            # PSEUDO_SHA256 누락 + 비정본 교체 (FL P0-1 · fl25 무크래시 정상 실패 보장)
            pp_leg_p = os.path.join(rx_leg, "PSEUDO_SHA256")
            pp_leg_orig = rd(pp_leg_p)
            os.remove(pp_leg_p)
            jdump(lp_path, lp_data)
            r_nopp = read_relax(rx_leg, stress_dir=sx, legacy_proof=lp_path)
            open(pp_leg_p, "w", encoding="utf-8").write(pp_leg_orig)
            chk("음성 FL P0-1 --legacy_proof PSEUDO_SHA256 부재 → 거부 · dem_input=no",
                r_nopp["gates"]["runner_status"]["pass"] is False and r_nopp["dem_input"]["eligible"] is False)
            open(pp_leg_p, "w", encoding="utf-8").write(pp_leg_orig.replace("P.pbe", "P_alt.pbe"))
            jdump(lp_path, dict(lp_data, pseudo_sha256=_sha_file(pp_leg_p)))
            r_altpp = read_relax(rx_leg, stress_dir=sx, legacy_proof=lp_path)
            open(pp_leg_p, "w", encoding="utf-8").write(pp_leg_orig)
            chk("음성 FL P0-1 --legacy_proof 비정본 PSEUDO_SHA256 (해시 일치 위조) → 거부 · dem_input=no",
                r_altpp["gates"]["runner_status"]["pass"] is False and r_altpp["dem_input"]["eligible"] is False)
            # JSON 중복 키 거부
            open(lp_path, "w", encoding="utf-8").write(json.dumps(lp_data)[:-1] + ', "sacct_state": "FAILED"}')
            r_dupj = read_relax(rx_leg, stress_dir=sx, legacy_proof=lp_path)
            chk("음성 FL P1-5 --legacy_proof JSON 중복 키 → 거부 · dem_input=no",
                r_dupj["gates"]["runner_status"]["pass"] is False and r_dupj["dem_input"]["eligible"] is False)
            # FL P0-2 (legacy 경로에서 다른 셀 open)
            open(os.path.join(rx_leg, "02_open_relax.out"), "w", encoding="utf-8").write(op_wrong_cell)
            jdump(lp_path, dict(lp_data, outputs_sha256={**lp_data["outputs_sha256"], "02_open_relax": _sha_file(os.path.join(rx_leg, "02_open_relax.out"))}))
            r_leg_wc = read_relax(rx_leg, stress_dir=sx, legacy_proof=lp_path)
            open(os.path.join(rx_leg, "02_open_relax.out"), "w", encoding="utf-8").write(op_good)
            chk("음성 FL P0-2 구 경로(legacy) 다른 셀 a(3) open 출력 → output_geom_open 걸림 · dem_input=no",
                r_leg_wc["gates"]["output_geom_open"]["pass"] is False and r_leg_wc["dem_input"]["eligible"] is False)
            jdump(lp_path, lp_data)
            ok_alias_pin, _ = _verify_legacy_proof(rx_leg, ["01_gb_relax", "02_open_relax"], lp_path, man={"name": "010_0.25_copy"})
            chk("음성 FO P0-2 SHA256SUMS 일치해도 별칭 이름(010_0.25_copy) 은 legacy_proof 거부", ok_alias_pin is False)
        finally:
            globals()["APPROVED_STAGE2_010_SUMS_SHA256"] = real_010_pin
        # 승인 010 입력 핀 & 111/110/별칭(010_0.25_copy) legacy 금지 (FO P0-2)
        jdump(lp_path, lp_data)
        ok_010_pin, _ = _verify_legacy_proof(rx_leg, ["01_gb_relax", "02_open_relax"], lp_path, man={"name": "010_0.25"})
        ok_111_leg, _ = _verify_legacy_proof(rx_leg, ["01_gb_relax", "02_open_relax"], lp_path, man={"name": "111_0.45"})
        ok_alias_leg, _ = _verify_legacy_proof(rx_leg, ["01_gb_relax", "02_open_relax"], lp_path, man={"name": "010_0.25_copy"})
        chk("음성 FL/FO P0-2 010_0.25 비승인 SHA256SUMS · 111_0.45 · 별칭(010_0.25_copy) legacy_proof 전부 거부",
            ok_010_pin is False and ok_111_leg is False and ok_alias_leg is False)
        # FO P0-1 / P1-1 / P1-2 / P2 회귀 시험 (들여쓰기 ATOMIC_POSITIONS · 중복 초기표 · End 뒤 좌표 · 1줄 SHA256SUMS · 응력 단위열 · R0 모순 · 누락 manifest CLI 정리)
        # 1) stress 2칸 들여쓰기 ATOMIC_POSITIONS + 중복 초기표 + kbar zz 만 0 변조 + 입출력 동시 이동 재봉인
        sx_clean_out = rd(os.path.join(sx, "01_stress_scf.out"))
        sx_clean_in = rd(os.path.join(sx, "01_stress_scf.in"))
        sx_clean_sums = rd(os.path.join(sx, "SHA256SUMS"))
        sx_clean_rcp = rd(os.path.join(sx, "01_stress_scf.receipt"))
        moved_pfg = [list(x) for x in pfg]; moved_pfg[0][0] += 1.25
        indented_blk = "  ATOMIC_POSITIONS (angstrom)\n" + "".join(f"{e_} {x_:.10f} {y_:.10f} {z_:.10f}\n" for e_, (x_, y_, z_) in zip(els, moved_pfg))
        put(sx, "01_stress_scf", sx_clean_out.replace("     convergence has been achieved", indented_blk + "\n     convergence has been achieved", 1))
        r_s_ind = read_relax(rx, stress_dir=sx)
        chk("음성 FO P0-1 stress 2칸 들여쓰기 ATOMIC_POSITIONS 이동 좌표 → single_scf_ok False · R4 걸림 · dem_input=no",
            r_s_ind["gates"]["R4_pressure"]["pass"] is False and r_s_ind["gates"]["R4_pressure"].get("single_scf_ok") is False and r_s_ind["dem_input"]["eligible"] is False)
        extra_init_tbl = "     Cartesian axes" + sx_clean_out.split("     Cartesian axes", 1)[1].split("     Estimated max", 1)[0]
        put(sx, "01_stress_scf", sx_clean_out.replace("     convergence has been achieved", extra_init_tbl + "     convergence has been achieved", 1))
        r_s_dupinit = read_relax(rx, stress_dir=sx)
        chk("음성 FO P0-1 stress 중복 초기 좌표표(Cartesian axes) → sites_ok False · R4 걸림 · dem_input=no",
            r_s_dupinit["gates"]["R4_pressure"]["pass"] is False and r_s_dupinit["gates"]["R4_pressure"].get("sites_ok") is False and r_s_dupinit["dem_input"]["eligible"] is False)
        put(sx, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, 6.0)], bfgs=False, cell=cell_g, init_pos=pfg, input_name="01_stress_scf.in").replace("        6.00\n", "        0.00\n"))
        r_s_unit = read_relax(rx, stress_dir=sx)
        chk("음성 FO P2 stress kbar σ_zz 만 0 조작 (Ry/bohr³ · P 불일치) → stress_inconsistent · R4 걸림 · dem_input=no",
            r_s_unit["gates"]["R4_pressure"]["pass"] is False and r_s_unit["gates"]["R4_pressure"].get("stress_inconsistent") is True and r_s_unit["dem_input"]["eligible"] is False)
        # stress 입출력 동시 이동 재봉인 + 새 영수증 (FO P1-2)
        open(os.path.join(sx, "01_stress_scf.in"), "w", encoding="utf-8").write(_replace_positions(sx_clean_in, list(zip(els, moved_pfg))))
        open(os.path.join(sx, "SHA256SUMS"), "w", encoding="utf-8").write(sx_clean_sums.replace(sha256_text(sx_clean_in), _sha_file(os.path.join(sx, "01_stress_scf.in"))))
        put(sx, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, -1.0)], bfgs=False, cell=cell_g, init_pos=moved_pfg, input_name="01_stress_scf.in"))
        r_s_both = read_relax(rx, stress_dir=sx)
        open(os.path.join(sx, "01_stress_scf.in"), "w", encoding="utf-8").write(sx_clean_in)
        open(os.path.join(sx, "SHA256SUMS"), "w", encoding="utf-8").write(sx_clean_sums)
        open(os.path.join(sx, "01_stress_scf.out"), "w", encoding="utf-8").write(sx_clean_out)
        open(os.path.join(sx, "01_stress_scf.receipt"), "w", encoding="utf-8").write(sx_clean_rcp)
        chk("음성 FO P1-2 stress 입출력 동시 이동 재봉인 + 새 영수증 → 부모 끝 구조 불일치 · R4 걸림 · dem_input=no",
            r_s_both["gates"]["R4_pressure"]["pass"] is False and r_s_both["gates"]["R4_pressure"].get("parent_geom_ok") is False and r_s_both["dem_input"]["eligible"] is False)
        # 2) open End final coordinates 뒤 추가 좌표 + 내부 2칸 들여쓰기 중복 ATOMIC_POSITIONS (FO P0-1)
        op_fin_blk = op_good.split("Begin final coordinates", 1)[1].split("End final coordinates", 1)[0]
        r_op_after = with_out("02_open_relax", op_good.replace("End final coordinates", "End final coordinates" + op_fin_blk, 1))
        chk("음성 FO P0-1 open End final coordinates 뒤 추가 좌표 → output_geom_open 걸림 · dem_input=no",
            r_op_after["gates"]["output_geom_open"]["pass"] is False and r_op_after["dem_input"]["eligible"] is False)
        r_op_ind = with_out("02_open_relax", op_good.replace("End final coordinates", op_fin_blk.replace("ATOMIC_POSITIONS", "  ATOMIC_POSITIONS") + "End final coordinates", 1))
        chk("음성 FO P0-1 open 내부 2칸 들여쓰기 중복 ATOMIC_POSITIONS → output_geom_open 걸림 · dem_input=no",
            r_op_ind["gates"]["output_geom_open"]["pass"] is False and r_op_ind["dem_input"]["eligible"] is False)
        chk("음성 FL/FO P0-1 단위 대조 — _pos_blocks 앞 공백 · _out_header 중복 초기표 · parse_relax_out 중복 Begin final",
            len(_pos_blocks("  ATOMIC_POSITIONS (angstrom)\nLi 1.000000 2.000000 3.000000\n")) == 1
            and _out_header(sx_clean_out.replace("     convergence has been achieved", extra_init_tbl + "     convergence has been achieved", 1))["init_sites"] is None
            and pr_txt(op_good + "\nBegin final coordinates\nEnd final coordinates\n")["final_positions"] is None)
        # 3) 단일점 SCF 들여쓰기 ! total energy · NaN total energy · 복수 Self-consistent Calculation (FP P0-3)
        scf_v3 = _fake_relax_out(els, gb_steps[:1], bfgs=False, stress=False, cell=cell_g, init_pos=p0g, input_name="01_gb_relax.in")
        scf_v3_m = scf_v3.replace("     convergence has been achieved", "     Self-consistent Calculation\n     convergence has been achieved", 1)
        chk("음성 FP P0-3 단일점 SCF 들여쓰기 ! total energy → n_scf=2 · r1_check 거부",
            pr_txt(scf_v3_m.replace("     Self-consistent Calculation", "  !    total energy              = -12.3000 Ry\n     Self-consistent Calculation", 1))["n_scf"] == 2
            and r1_check(pr_txt(scf_v3_m.replace("     Self-consistent Calculation", "  !    total energy              = -12.3000 Ry\n     Self-consistent Calculation", 1)), "scf")[0] is False)
        chk("음성 FP P0-3 단일점 SCF 비유한(! total energy = NaN Ry) · 들여쓰기 ATOMIC_POSITIONS · 복수 Self-consistent Calculation → r1_check 거부",
            r1_check(pr_txt(scf_v3_m.replace("     Self-consistent Calculation", "!    total energy              = NaN Ry\n     Self-consistent Calculation", 1)), "scf")[0] is False
            and r1_check(pr_txt(scf_v3_m.replace("     Self-consistent Calculation", "  ATOMIC_POSITIONS (angstrom)\nLi 1.0 1.0 1.0\n     Self-consistent Calculation", 1)), "scf")[0] is False
            and r1_check(pr_txt(scf_v3_m.replace("     Self-consistent Calculation", "     Self-consistent Calculation\n     Self-consistent Calculation", 1)), "scf")[0] is False)
        # 4) SHA256SUMS 1줄 축소 (본체 & stress) + 누락 manifest CLI 기존 CSV/JSON 삭제 (FO P1-1)
        rx_sums_p = os.path.join(rx, "SHA256SUMS")
        rx_sums_orig = rd(rx_sums_p)
        open(rx_sums_p, "w", encoding="utf-8").write(rx_sums_orig.splitlines()[0] + "\n")
        r_trunc_main = read_relax(rx, stress_dir=sx)
        open(rx_sums_p, "w", encoding="utf-8").write(rx_sums_orig)
        chk("음성 FO P1-1 본체 SHA256SUMS 1줄 축소 → inputs_sha256 걸림 · dem_input=no",
            r_trunc_main["gates"]["inputs_sha256"]["pass"] is False and r_trunc_main["dem_input"]["eligible"] is False)
        open(os.path.join(sx, "SHA256SUMS"), "w", encoding="utf-8").write(sx_clean_sums.splitlines()[0] + "\n")
        r_trunc_sx = read_relax(rx, stress_dir=sx)
        open(os.path.join(sx, "SHA256SUMS"), "w", encoding="utf-8").write(sx_clean_sums)
        chk("음성 FO P1-1 stress SHA256SUMS 1줄 축소 → R4 걸림 · dem_input=no",
            r_trunc_sx["gates"]["R4_pressure"]["pass"] is False and r_trunc_sx["dem_input"]["eligible"] is False)
        miss_d = os.path.join(T, "miss_man_d")
        shutil.copytree(rx, miss_d)
        stale_jm, stale_cm = os.path.join(T, "stale_m.json"), os.path.join(T, "stale_m.csv")
        open(stale_jm, "w", encoding="utf-8").write('{"old": true}\n')
        write_relax_summary_csv(rep, stale_cm)
        os.remove(os.path.join(miss_d, "manifest.json"))
        argv_m = sys.argv
        try:
            sys.argv = ["gb_rigid_separation.py", "read", "--relax", "--dir", miss_d, "--json", stale_jm, "--summary_csv", stale_cm]
            code_mm = 0
            with contextlib.redirect_stderr(io.StringIO()):
                try:
                    main()
                except SystemExit as e_:
                    code_mm = e_.code
            chk("음성 FO P1-1 CLI manifest.json 누락 → rc=2 · 낡은 CSV 및 JSON 모두 제거",
                code_mm == 2 and not os.path.exists(stale_cm) and not os.path.exists(stale_jm))
        finally:
            sys.argv = argv_m
        # 5) R0 모순 2행 · 잘못된 NGPU · RESULT=넘음 · 오염 표지(.tainted) 거부 (FO P2 + P1-3)
        r0g_orig = rd(r0p)
        for nm_r0, r0_bad in (
            ("모순 2행", r0g_orig + r0g_orig.replace("0.06", "26.94").replace("RESULT=통과", "RESULT=넘음")),
            ("잘못된 NGPU=1", r0g_orig.replace("NGPU=3", "NGPU=1")),
            ("명시적 RESULT=넘음", r0g_orig.replace("RESULT=통과", "RESULT=넘음")),
        ):
            open(r0p, "w", encoding="utf-8").write(r0_bad)
            r_r0b = read_relax(rx, stress_dir=sx)
            chk(f"음성 FO P2 R0 {nm_r0} → R0_mem 걸림 · dem_input=no",
                r_r0b["gates"]["R0_mem"]["pass"] is False and r_r0b["dem_input"]["eligible"] is False)
        open(r0p, "w", encoding="utf-8").write(r0g_orig)
        taint_p = os.path.join(rx, "01_gb_relax.tainted")
        open(taint_p, "w", encoding="utf-8").write("TAINTED\n")
        r_taint = read_relax(rx, stress_dir=sx)
        os.remove(taint_p)
        chk("음성 FO P1-3 오염 표지(.tainted) 존재 → runner_status 걸림 · dem_input=no",
            r_taint["gates"]["runner_status"]["pass"] is False and r_taint["dem_input"]["eligible"] is False)
        # FL P0-2 (영수증 경로에서 다른 셀 · 원소 변경 · 중복 끝 좌표 · 초기 좌표 이동)
        for nm_g, bad_op in (
            ("다른 셀 a(3)", op_wrong_cell),
            ("끝 구조 원소 Li→Cl", op_good.split("Begin final coordinates")[0] + "Begin final coordinates"
             + re.sub(r"(?m)^Li\s+", "Cl    ", op_good.split("Begin final coordinates")[1], count=1)),
            ("모순된 끝 좌표 블록 2개", op_good.replace("End final coordinates", "End final coordinates\nBegin final coordinates\n"
                                                   + op_good.split("Begin final coordinates")[1].split("End final coordinates")[0] + "End final coordinates")),
            ("초기 원자 좌표 2 Å 이동", good_op(init_pos=[[p0o[0][0] + 2.0, p0o[0][1], p0o[0][2]]] + p0o[1:])),
        ):
            put(rx, "02_open_relax", bad_op)
            r_go = read_relax(rx, stress_dir=sx)
            chk(f"음성 FL P0-2 영수증 경로 open {nm_g} → output_geom_open 걸림 · R5 걸림 · W 비움 · dem_input=no",
                r_go["gates"]["output_geom_open"]["pass"] is False and r_go["gates"]["R5_dipole"]["pass"] is False
                and r_go["W_sep_relax_J_m2"] is None and r_go["dem_input"]["eligible"] is False)
        dup_op_txt = op_good.replace("End final coordinates", "End final coordinates\nBegin final coordinates\n"
                                     + op_good.split("Begin final coordinates")[1].split("End final coordinates")[0] + "End final coordinates")
        chk("음성 FL P0-2 parse_relax_out 중복 Begin final coordinates → final_positions None",
            pr_txt(dup_op_txt)["final_positions"] is None)
        put(rx, "02_open_relax", op_good)
        # FL P0-3: stress 에 BFGS 2스텝 이완 · 1스텝 BFGS · 입력명 불일치 · 입력명 누락 거부
        pfg_moved = [list(x) for x in pfg]; pfg_moved[0][0] += 1.25
        for nm_s, bad_sx, fld_s in (
            ("2스텝 BFGS 이완 위장", _fake_relax_out(els, [(Egf, 0.01, 6.0), (Egf - 0.002, 0.01, -1.0)], bfgs=True,
                                                      cell=cell_g, init_pos=pfg, mid_pos=pfg_moved, final_pos=pfg_moved, input_name="01_stress_scf.in"), "single_scf_ok"),
            ("1스텝 BFGS 이완 위장", _fake_relax_out(els, [(Egf, 0.01, -1.0)], bfgs=True, cell=cell_g, init_pos=pfg,
                                                      final_pos=pfg, input_name="01_stress_scf.in"), "single_scf_ok"),
            ("표시 입력명 불일치", sx_orig_txt.replace("Reading input from 01_stress_scf.in", "Reading input from wrong_tag.in"), "input_tag_ok"),
            ("표시 입력명 누락", sx_orig_txt.replace("     Reading input from 01_stress_scf.in\n", ""), "input_tag_ok"),
        ):
            put(sx, "01_stress_scf", bad_sx)
            r_bs = read_relax(rx, stress_dir=sx)
            chk(f"음성 FL P0-3 stress {nm_s} → {fld_s} False · R4 걸림 · dem_input=no",
                r_bs["gates"]["R4_pressure"]["pass"] is False and r_bs["gates"]["R4_pressure"].get(fld_s) is False
                and r_bs["dem_input"]["eligible"] is False)
        put(sx, "01_stress_scf", sx_orig_txt)
        # FL P1-5: done.txt 중복 RC · 영수증 중복 RC · stress/main PP 지문 불일치 거부
        for nm_d, bad_d in (("두 줄 RC=0 다음 RC=7", "RC=0 WALL_S=100\nRC=7 WALL_S=30\n"),
                            ("한 줄 RC=0 RC=7", "RC=0 WALL_S=100 RC=7\n")):
            open(os.path.join(rx, "done.txt"), "w", encoding="utf-8").write(bad_d)
            r_dd = read_relax(rx, stress_dir=sx)
            chk(f"음성 FL P1-5 done.txt {nm_d} → runner_status 걸림 · dem_input=no",
                r_dd["gates"]["runner_status"]["pass"] is False and r_dd["dem_input"]["eligible"] is False)
        open(os.path.join(rx, "done.txt"), "w", encoding="utf-8").write("RC=0 WALL_S=100\n")
        for nm_rc, bad_rc in (("RC=7 다음 RC=0", "RC=7\n" + rcp2_orig),
                              ("RC=0 다음 RC=7", rcp2_orig + "RC=7\n"),
                              ("한 줄 RC=0 RC=7", rcp2_orig.replace("RC=0", "RC=0 RC=7"))):
            open(rcp2, "w", encoding="utf-8").write(bad_rc)
            r_dr = read_relax(rx, stress_dir=sx)
            chk(f"음성 FL P1-5 영수증 {nm_rc} → runner_status 걸림 · dem_input=no",
                r_dr["gates"]["runner_status"]["pass"] is False and r_dr["dem_input"]["eligible"] is False)
        open(rcp2, "w", encoding="utf-8").write(rcp2_orig)
        pp_rx_p = os.path.join(rx, "PSEUDO_SHA256")
        pp_rx_orig = rd(pp_rx_p)
        pp_sx_p = os.path.join(sx, "PSEUDO_SHA256")
        pp_sx_orig = rd(pp_sx_p)
        open(pp_sx_p, "w", encoding="utf-8").write("b" * 64 + "  Li.UPF\n")
        _stamp_test_receipt(sx, "01_stress_scf")
        r_spp = read_relax(rx, stress_dir=sx)
        open(pp_sx_p, "w", encoding="utf-8").write(pp_sx_orig)
        _stamp_test_receipt(sx, "01_stress_scf")
        chk("음성 FL P1-5 stress 비정본 PSEUDO_SHA256 + 영수증 재발급 → R4 걸림 · dem_input=no",
            r_spp["gates"]["R4_pressure"]["pass"] is False and r_spp["dem_input"]["eligible"] is False)
        open(pp_rx_p, "w", encoding="utf-8").write("b" * 64 + "  Li.UPF\n")
        open(pp_sx_p, "w", encoding="utf-8").write("b" * 64 + "  Li.UPF\n")
        _stamp_test_receipt(rx, "01_gb_relax"); _stamp_test_receipt(rx, "02_open_relax"); _stamp_test_receipt(sx, "01_stress_scf")
        r_bpp = read_relax(rx, stress_dir=sx)
        open(pp_rx_p, "w", encoding="utf-8").write(pp_rx_orig); open(pp_sx_p, "w", encoding="utf-8").write(pp_sx_orig)
        _stamp_test_receipt(rx, "01_gb_relax"); _stamp_test_receipt(rx, "02_open_relax"); _stamp_test_receipt(sx, "01_stress_scf")
        chk("음성 FL P1-5 main+stress 모두 비정본 PSEUDO_SHA256 + 영수증 재발급 → runner_status · R4 모두 걸림 · dem_input=no",
            r_bpp["gates"]["runner_status"]["pass"] is False and r_bpp["gates"]["R4_pressure"]["pass"] is False
            and r_bpp["dem_input"]["eligible"] is False)
        # FL P1-7: JSON 쓰기 실패(없는 상위 폴더) 시 직전 허용 CSV 무효화 + rc=2
        stale_c2 = os.path.join(T, "stale_oserr.csv")
        write_relax_summary_csv(rep, stale_c2)
        argv0 = sys.argv
        try:
            sys.argv = ["gb_rigid_separation.py", "read", "--relax", "--dir", rx, "--stress_dir", sx,
                        "--json", os.path.join(T, "no_such_parent_dir", "report.json"), "--summary_csv", stale_c2]
            code_os = 0
            with contextlib.redirect_stderr(io.StringIO()):
                try:
                    main()
                except SystemExit as e_:
                    code_os = e_.code
            chk("음성 FL P1-7 CLI JSON 상위 폴더 없음 OSError → rc=2 · 직전 허용 CSV 제거",
                code_os == 2 and not os.path.exists(stale_c2))
        finally:
            sys.argv = argv0
        # ── FU R6 회귀 시험 (P0 첫 SCF 에너지 누락/이온 주기 대응/BFGS rejected-step · P2-2 stress 부모 SHA 누락 · P2-3 CLI 옵션 오류 시 낡은 CSV/JSON 정리) ──
        # 1) FU P0: 첫 힘이 G1 중단(>0.3 eV/Å), 둘째 힘이 낮음(0.05) — 첫 ! total energy 1줄만 삭제해도 둘째 힘으로 대체 금지 (R1 걸림 · G1 멈춤)
        gb_g1_hi = good_gb(steps=[(Eg0, 0.50, 5.0), (e0 - 0.0015, 0.05, 2.0), (Egf, 0.01, -1.0)])
        r_g1_ctl = with_out("01_gb_relax", gb_g1_hi)
        e1_ln = next(ln for ln in gb_g1_hi.splitlines() if ln.startswith("!"))
        gb_g1_drop1 = gb_g1_hi.replace(e1_ln + "\n", "", 1)
        r_g1_drop1 = with_out("01_gb_relax", gb_g1_drop1)
        chk("FU P0 음성 첫 ! total energy 1줄 삭제 → 둘째 힘(0.05) 대체 금지 · R1 걸림 · G1 멈춤 · Fmax_eVA None · dem_input=no",
            r_g1_ctl["gates"]["G1_force_first_scf"]["state"] == "멈춤"
            and r_g1_drop1["gates"]["R1_converged_gb"]["pass"] is False
            and r_g1_drop1["gates"]["G1_force_first_scf"]["state"] == "멈춤"
            and r_g1_drop1["gates"]["G1_force_first_scf"]["Fmax_eVA"] is None
            and r_g1_drop1["dem_input"]["eligible"] is False)
        # 2) FU P0: 에너지 앞/뒤 수렴 두 양식 + 중간/마지막 주기 통째 누락 + 에너지 0개 + BFGS rejected-step(4 scf cycles, 2 bfgs steps) 양성 대조
        conv_s = "     convergence has been achieved in  14 iterations"
        gb_after = gb_good.replace(conv_s + "\n", "").replace("     Forces acting on atoms", conv_s + "\n     Forces acting on atoms")
        r_fu_after = with_out("01_gb_relax", gb_after)
        chk("FU P0 양성 수렴 문구가 에너지 뒤(after) 양식 3주기 정상 통과",
            r_fu_after["gates"]["R1_converged_gb"]["pass"] is True and r_fu_after["verdict"] == OKV)
        # 중간 주기 통째 누락 (ATOMIC_POSITIONS 1 뒤 SCF 없이 바로 BFGS 2)
        b_mid1 = gb_after.index("     BFGS Geometry Optimization")
        b_mid2 = gb_after.index("     BFGS Geometry Optimization", b_mid1 + 1)
        p_after1 = gb_after.index("ATOMIC_POSITIONS (angstrom)", b_mid1)
        end_p1 = gb_after.index("\n\n", p_after1) + 2
        r_fu_midgap = with_out("01_gb_relax", gb_after[:end_p1] + gb_after[b_mid2:])
        chk("FU P0 음성 중간 이온 주기 통째 누락(after_middle_payload_lost) → R1 걸림 · dem_input=no",
            r_fu_midgap["gates"]["R1_converged_gb"]["pass"] is False and r_fu_midgap["dem_input"]["eligible"] is False)
        # 마지막 주기 통째 누락 (앞 에너지가 최종 에너지와 허용오차 안이어도 BFGS SCF cycles=3 ≠ 2 차단)
        gb_near = good_gb(steps=[(Eg0, 0.05, 5.0), (Egf + 4e-7, 0.015, 2.0), (Egf, 0.01, -1.0)])
        gb_near = gb_near.replace(conv_s + "\n", "").replace("     Forces acting on atoms", conv_s + "\n     Forces acting on atoms")
        r_fu_near_ok = with_out("01_gb_relax", gb_near)
        a_last = gb_near.rindex("     BFGS Geometry Optimization")
        b_last = gb_near.index("     bfgs converged in", a_last)
        r_fu_lastlost = with_out("01_gb_relax", gb_near[:a_last] + gb_near[b_last:])
        chk("FU P0 마지막 이온 주기 통째 누락(last_ionic_payload_lost) → 정상 대조 통과 · 누락본 R1 걸림 · dem_input=no",
            r_fu_near_ok["verdict"] == OKV
            and r_fu_lastlost["gates"]["R1_converged_gb"]["pass"] is False and r_fu_lastlost["dem_input"]["eligible"] is False)
        # BFGS rejected-step 양성 대조: 4 scf cycles and 2 bfgs steps (scf cycles=4 와 대조, bfgs steps=2 와 혼동 금지)
        gb_4c2b = good_gb(steps=[(Eg0, 0.08, 5.0), (Eg0 - 0.0005, 0.04, 3.0), (Eg0 - 0.0012, 0.02, 1.0), (Egf, 0.01, -1.0)])
        gb_4c2b = gb_4c2b.replace("bfgs converged in   4 scf cycles and   3 bfgs steps", "bfgs converged in   4 scf cycles and   2 bfgs steps", 1)
        gb_4c2b = gb_4c2b.replace("number of bfgs steps    =   2", "number of bfgs steps    =   1", 1)
        r_fu_4c2b = with_out("01_gb_relax", gb_4c2b)
        chk("FU P0 양성 BFGS step rejection (4 scf cycles, 2 bfgs steps) → SCF cycles=4 일치로 정상 통과",
            r_fu_4c2b["gates"]["R1_converged_gb"]["pass"] is True and r_fu_4c2b["verdict"] == OKV)
        # 단일 relax End final coordinates 뒤 여분 ! total energy → 차단
        r_fu_poste = with_out("01_gb_relax", gb_good.replace("     JOB DONE.", f"!    total energy              = {Egf:17.8f} Ry\n     JOB DONE.", 1))
        chk("FU P0 음성 단일 relax End final coordinates 뒤 여분 총에너지 줄 → R1 걸림 · dem_input=no",
            r_fu_poste["gates"]["R1_converged_gb"]["pass"] is False and r_fu_poste["dem_input"]["eligible"] is False)
        # FO P0-1 방어 심층: r1_check(scf) 독립 비유한 총에너지 플래그 거부
        chk("FO P0-1 r1_check scf 독립 energy_nonfinite 플래그 거부",
            r1_check({"status": "있음", "n_scf_not_converged": 0, "last_scf_converged": True, "all_scf_converged": True,
                      "job_done": True, "n_scf": 1, "energy_nonfinite": True}, "scf") == (False, ["비유한 총에너지 줄"]))
        # FU P0 첫 주기 힘 블록만 누락(에너지·수렴은 온전, 둘째 주기 힘 0.05 존재) → blk_first 가 둘째 주기 힘으로 폴백 금지
        f_hdr_i = gb_g1_hi.index("     Forces acting on atoms")
        f_end_i = gb_g1_hi.index("     BFGS Geometry Optimization", f_hdr_i)
        gb_no_f1 = gb_g1_hi[:f_hdr_i] + gb_g1_hi[f_end_i:]
        pr_nof1 = pr_txt(gb_no_f1)
        chk("FU P0 음성 첫 주기 힘 블록 누락 → 둘째 주기 힘(0.05) 폴백 금지 · Fmax_norm_first_eVA None · first_scf_force_ok False",
            pr_nof1["first_scf_converged"] is True and pr_nof1["Fmax_norm_first_eVA"] is None and pr_nof1["first_scf_force_ok"] is False)
        # 3) FU P2-2: stress manifest.json 에서 source.gb_in_sha256 삭제 + 재봉인 → R4 걸림 · dem_input=no
        sx_mp = os.path.join(sx, "manifest.json")
        sx_sp = os.path.join(sx, "SHA256SUMS")
        sx_mo, sx_so = rd(sx_mp), rd(sx_sp)
        dm_no_sha = json.loads(sx_mo)
        del dm_no_sha["source"]["gb_in_sha256"]
        jdump(sx_mp, dm_no_sha)
        open(sx_sp, "w", encoding="utf-8").write("\n".join(
            f"{_sha_file(sx_mp)}  manifest.json" if ln.endswith("  manifest.json") else ln for ln in sx_so.splitlines()) + "\n")
        r_sx_nosha = read_relax(rx, stress_dir=sx)
        open(sx_mp, "w", encoding="utf-8").write(sx_mo); open(sx_sp, "w", encoding="utf-8").write(sx_so)
        chk("FU P2-2 음성 stress manifest source.gb_in_sha256 누락 + 재봉인 → R4 걸림 · dem_input=no",
            r_sx_nosha["gates"]["R4_pressure"]["pass"] is False and r_sx_nosha["dem_input"]["eligible"] is False)
        # 4) FU P2-3: CLI read --relax 에 잘못된 --csv 추가(rc=2) 시 직전 성공 CSV·JSON 제거 (단 보호된 입력 파일은 미삭제)
        stale_c3, stale_j3 = os.path.join(T, "stale_p23.csv"), os.path.join(T, "stale_p23.json")
        write_relax_summary_csv(rep, stale_c3)
        jdump(stale_j3, rep)
        argv0 = sys.argv
        try:
            sys.argv = ["gb_rigid_separation.py", "read", "--relax", "--dir", rx, "--stress_dir", sx,
                        "--summary_csv", stale_c3, "--json", stale_j3, "--csv", os.path.join(T, "bad_pts.csv")]
            code_p23 = 0
            with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                try:
                    main()
                except SystemExit as e_:
                    code_p23 = e_.code
            chk("FU P2-3 음성 CLI read --relax --csv 잘못된 조합 → rc=2 · 직전 성공 CSV·JSON 모두 삭제",
                code_p23 == 2 and not os.path.exists(stale_c3) and not os.path.exists(stale_j3))
            # 보호 경로 가드: --json 에 manifest.json 지정 후 오류 발생 시 manifest.json 절대 미삭제
            sys.argv = ["gb_rigid_separation.py", "read", "--relax", "--dir", rx, "--json", os.path.join(rx, "manifest.json"), "--csv", os.path.join(T, "bad2.csv")]
            code_prot = 0
            with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                try:
                    main()
                except SystemExit as e_:
                    code_prot = e_.code
            chk("FU P2-3 보호 가드 --json 에 manifest.json 지정 뒤 rc=2 오류 → manifest.json 보존",
                code_prot == 2 and os.path.exists(os.path.join(rx, "manifest.json")))
            # ── FX R7 회귀 시험 (P0-1 최종좌표 뒤 힘 블록 거부 · P2-4 단일 SCF BFGS 배너 분리 · P2-1 CLI 출력/증명 충돌 및 미등록 옵션 정리) ──
            # FX P0-1: 마지막 힘이 문턱 초과(0.08)일 때 End final coordinates 뒤 낮은 힘(0.01) 복붙 및 마지막 힘 원자행 누락+후행 복붙 → 모두 R1/R2 탈락 · dem_input=no
            gb_hi_end = good_gb(steps=[(Eg0, 0.05, 5.0), (e0 - 0.0015, 0.01, 2.0), (Egf, 0.08, -1.0)])
            f_m1 = gb_hi_end.index("     Forces acting on atoms", gb_hi_end.index("     Forces acting on atoms") + 1)
            f_m2 = gb_hi_end.index("     BFGS Geometry Optimization", f_m1)
            mid_fblk = gb_hi_end[f_m1:f_m2]
            r_fx_pf1 = with_out("01_gb_relax", gb_hi_end.replace("End final coordinates", "End final coordinates\n" + mid_fblk, 1))
            f_l1 = gb_good.rindex("     Forces acting on atoms")
            f_l2 = gb_good.index("     Total force =", f_l1)
            gb_trim_l = gb_good[:gb_good.index("\n", f_l1) + 1] + gb_good[f_l2:]
            r_fx_pf2 = with_out("01_gb_relax", gb_trim_l.replace("End final coordinates", "End final coordinates\n" + mid_fblk, 1))
            r_fx_pf3 = with_out("01_gb_relax", gb_good.replace("End final coordinates", "End final coordinates\n" + mid_fblk, 1))
            chk("FX P0-1 음성 고정셀 relax End final coordinates 뒤 힘 블록 복붙(초과/누락/정상 모두) → R1·R2 모두 걸림 · final_force_block_ok False · dem_input=no",
                all(x["gates"]["R1_converged_gb"]["pass"] is False
                    and x["gates"]["R2_force_gb"]["pass"] is False
                    and x["states"]["01_gb_relax"]["final_force_block_ok"] is False
                    and x["dem_input"]["eligible"] is False
                    for x in (r_fx_pf1, r_fx_pf2, r_fx_pf3)))
            # FX P2-4: 단일 SCF(1 scf cycles, 0 bfgs steps) + BFGS Geometry Optimization 제목/프리앰블 단독 → R1 통과
            gb_1scf = _fake_relax_out(els, [(Egf, 0.005, -1.0)], final_pos=pfg, stress=False, cell=cell_g, init_pos=p0g, input_name="01_gb_relax.in")
            gb_1scf_ban = gb_1scf.replace("     bfgs converged in", "     BFGS Geometry Optimization\n     bfgs converged in", 1)
            gb_1scf_pre = gb_1scf.replace("     bfgs converged in",
                                          "     BFGS Geometry Optimization\n     Energy error            =      1.0E-08 Ry\n     Gradient error          =      1.0E-05 Ry/Bohr\n\n     bfgs converged in", 1)
            chk("FX P2-4 양성 단일 SCF + BFGS Geometry Optimization 배너/프리앰블 단독 → R1 통과 · scf_cycles_ok True",
                all(r1_check(pr_txt(x), "relax") == (True, []) and pr_txt(x)["scf_cycles_ok"] is True
                    for x in (gb_1scf, gb_1scf_ban, gb_1scf_pre)))
            # FX P2-1: CLI 출력↔증명 충돌 거부(--json==proof · --summary_csv==proof + JSON OSError) 및 미등록 옵션 시 낡은 CSV 제거
            fx_proof = os.path.join(T, "fx_proof.json")
            fx_proof_body = '{"job_id": "402147"}\n'
            open(fx_proof, "w", encoding="utf-8").write(fx_proof_body)
            fx_c = os.path.join(T, "fx_stale.csv")
            fx_j = os.path.join(T, "fx_stale.json")
            write_relax_summary_csv(rep, fx_c)
            jdump(fx_j, rep)
            sys.argv = ["gb_rigid_separation.py", "read", "--relax", "--dir", rx, "--stress_dir", sx,
                        "--legacy_proof", fx_proof, "--json", fx_proof, "--summary_csv", fx_c]
            c_col1 = 0
            with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                try:
                    main()
                except SystemExit as e_:
                    c_col1 = e_.code
            chk("FX P2-1 음성 CLI --json 이 --legacy_proof 와 동일 → rc=2 거부 · 증명 무변경 · 낡은 CSV 제거",
                c_col1 == 2 and rd(fx_proof) == fx_proof_body and not os.path.exists(fx_c))
            sys.argv = ["gb_rigid_separation.py", "read", "--relax", "--dir", rx, "--stress_dir", sx,
                        "--legacy_proof", fx_proof, "--json", os.path.join(T, "no_parent_fx", "x.json"), "--summary_csv", fx_proof]
            c_col2 = 0
            with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                try:
                    main()
                except SystemExit as e_:
                    c_col2 = e_.code
            chk("FX P2-1 음성 CLI --summary_csv 가 --legacy_proof 와 동일 + JSON OSError → rc=2 거부 · 증명 보존/무변경",
                c_col2 == 2 and os.path.exists(fx_proof) and rd(fx_proof) == fx_proof_body)
            write_relax_summary_csv(rep, fx_c)
            jdump(fx_j, rep)
            sys.argv = ["gb_rigid_separation.py", "read", "--relax", "--dir", rx, "--stress_dir", sx,
                        "--legacy_proof", fx_proof, "--json", fx_j, "--summary_csv", fx_c, "--invalid-argument"]
            c_unk = 0
            with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                try:
                    main()
                except SystemExit as e_:
                    c_unk = e_.code
            chk("FX P2-1 음성 CLI 미등록 옵션(--invalid-argument) → rc=2 · 낡은 CSV·JSON 제거 · 증명 무변경",
                c_unk == 2 and not os.path.exists(fx_c) and not os.path.exists(fx_j) and rd(fx_proof) == fx_proof_body)
            # ── GA R8 회귀 시험 (P0-1 중복 원자힘행 · P1-1 중간좌표 누락 · P1-2 최종좌표 뒤 헤더/합계누락/수렴문 · P2-3 CLI 축약/누락인수/하드링크 임시파일) ──
            ga_hi = good_gb(steps=[(Eg0, 0.05, 5.0), (e0 - 0.0015, 0.01, 2.0), (Egf, 0.08, -1.0)])
            ga_fhead = "     Forces acting on atoms (cartesian axes, Ry/au):\n\n"
            ga_ftot = "     Total force ="
            ga_mid = ga_hi.split(ga_fhead)[2].split("     BFGS Geometry Optimization")[0]
            ga_mrows = ga_mid.split(ga_ftot)[0]
            ga_off = ga_hi.rindex(ga_fhead) + len(ga_fhead)
            r_ga_hi_ctl = with_out("01_gb_relax", ga_hi)
            r_ga_mid_rows = with_out("01_gb_relax", ga_hi[:ga_off] + ga_mrows + ga_hi[ga_off:])
            r_ga_mid_tot = with_out("01_gb_relax", ga_hi[:ga_off] + ga_mid + ga_hi[ga_off:])
            r_ga_mid_nogap = with_out("01_gb_relax", ga_hi[:ga_off] + ga_mrows.rstrip() + "\n" + ga_hi[ga_off:])
            ga_tln = [ln for ln in gb_good.splitlines() if "Total force =" in ln][-1]
            r_ga_dup_tot_only = with_out("01_gb_relax", gb_good[:gb_good.rindex(ga_tln)] + ga_tln + "\n" + gb_good[gb_good.rindex(ga_tln):])
            ga_ti = gb_good.rindex(ga_ftot)
            ga_hi_rows = ga_hi[ga_off:ga_hi.rindex(ga_ftot)]
            r_ga_contrib = with_out("01_gb_relax", gb_good[:ga_ti] + "     The non-local contrib.  to forces\n" + ga_hi_rows + gb_good[ga_ti:])
            r_ga_pre_orphan = with_out("01_gb_relax", gb_good.replace(
                "     Forces acting on atoms",
                "     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     Forces acting on atoms", 1))
            r_gd_post_closed = with_out("01_gb_relax", gb_good.replace(
                "     End of BFGS Geometry Optimization\n",
                "     End of BFGS Geometry Optimization\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n", 1))
            chk("GA P0-1 음성 단일 헤더 아래 중복 원자힘행(빈줄/이중합계/무공백)·선행/종료후 고아 힘행 전부 R1·R2 걸림 · 명명된 성분별 기여 양성 통과",
                r_ga_hi_ctl["gates"]["R1_converged_gb"]["pass"] is True and r_ga_hi_ctl["gates"]["R2_force_gb"]["pass"] is False
                and r_ga_dup_tot_only["states"]["01_gb_relax"]["force_block_anomalous"] is True
                and r_ga_pre_orphan["gates"]["R1_converged_gb"]["pass"] is False and r_ga_pre_orphan["states"]["01_gb_relax"]["force_block_anomalous"] is True
                and r_gd_post_closed["gates"]["R1_converged_gb"]["pass"] is False and r_gd_post_closed["states"]["01_gb_relax"]["force_block_anomalous"] is True
                and all(x["gates"]["R1_converged_gb"]["pass"] is False and x["gates"]["R2_force_gb"]["pass"] is False
                        and x["dem_input"]["eligible"] is False for x in (r_ga_mid_rows, r_ga_mid_tot, r_ga_mid_nogap, r_ga_dup_tot_only))
                and r_ga_contrib["gates"]["R1_converged_gb"]["pass"] is True and r_ga_contrib["gates"]["R2_force_gb"]["pass"] is True)
            # ── GD R9 회귀 시험 (P0-1 Writing/BFGS 뒤 여분 힘행·노름 불일치 · P1-1 전 주기 힘 완결성·NaN·nat+1·기여도 전 누락 · P1-2 이중 BFGS) ──
            gd_wline = "     Writing all to output data dir ./tmp_01_gb_relax/01_gb_relax.save/\n"
            r_gd_dup_w = with_out("01_gb_relax", ga_hi[:ga_off] + ga_mid + gd_wline + ga_hi[ga_off:])
            r_gd_notot_w = with_out("01_gb_relax", ga_hi[:ga_off] + ga_mrows + gd_wline + ga_hi[ga_off:])
            r_gd_pref1 = with_out("01_gb_relax", ga_hi[:ga_off] + ga_mid + "     BFGS Geometry Optimization\n" + ga_hi[ga_off:])
            r_gd_rep_prim = with_out("01_gb_relax", ga_hi[:ga_off] + ga_mrows + ga_hi[ga_hi.rindex(ga_ftot):])
            gd_hival = ga_hi_rows.splitlines()[0].split("=")[1].strip().split()[0]
            gd_idx_nz = next(i for i, ch_ in enumerate(gd_hival) if ch_ not in "0.")
            gd_alt = gd_hival[:gd_idx_nz] + "0" + gd_hival[gd_idx_nz + 1:]
            r_gd_1dig = with_out("01_gb_relax", ga_hi[:ga_off] + ga_hi[ga_off:].replace(gd_hival, gd_alt, 1))
            gd_pbe6 = "".join("     The " + h_ + " to forces\n" + ga_hi_rows for h_ in (
                "non-local contrib. ", "ionic contribution ", "local contribution ",
                "core correction contribution", "Hubbard contrib.   ", "SCF correction term"))
            r_gd_pbe6 = with_out("01_gb_relax", gb_good[:ga_ti] + gd_pbe6 + gb_good[ga_ti:])
            chk("GD P0-1 음성 Writing/BFGS 뒤 여분 힘행·합계 및 1차 힘 노름 불일치(replace/single-digit) 전부 R1·R2 차단 · QE PBE 6종 기여도 양성 통과",
                all(x["gates"]["R1_converged_gb"]["pass"] is False and x["gates"]["R2_force_gb"]["pass"] is False
                    and x["states"]["01_gb_relax"]["final_force_block_ok"] is False and x["dem_input"]["eligible"] is False
                    for x in (r_gd_dup_w, r_gd_notot_w, r_gd_pref1, r_gd_rep_prim, r_gd_1dig))
                and r_gd_pbe6["gates"]["R1_converged_gb"]["pass"] is True and r_gd_pbe6["gates"]["R2_force_gb"]["pass"] is True)
            gd_chunks = gb_good.split(ga_fhead)
            def _gd_sub(k_idx, fn_ed):
                segs = list(gd_chunks)
                seq = segs[k_idx].splitlines(keepends=True)
                a_ix = [i for i, t_ in enumerate(seq) if t_.lstrip().startswith("atom ")]
                t_ix = next(i for i, t_ in enumerate(seq) if t_.startswith(ga_ftot))
                fn_ed(seq, a_ix, t_ix)
                segs[k_idx] = "".join(seq)
                return ga_fhead.join(segs)
            gd_p11_bad = []
            for k_i in (1, 2, 3):
                gd_p11_bad.append(with_out("01_gb_relax", _gd_sub(k_i, lambda s_, a_, t_: s_.pop(a_[-1]))))
                gd_p11_bad.append(with_out("01_gb_relax", _gd_sub(k_i, lambda s_, a_, t_: s_.pop(t_))))
                gd_p11_bad.append(with_out("01_gb_relax", _gd_sub(k_i, lambda s_, a_, t_: s_.__setitem__(t_, ga_ftot + " NaN\n"))))
            gd_p11_bad.append(with_out("01_gb_relax", _gd_sub(2, lambda s_, a_, t_: s_.insert(a_[-1] + 1, s_[a_[-1]].replace(f"atom {len(els):4d}", f"atom {len(els) + 1:4d}")))))
            gd_p11_bad.append(with_out("01_gb_relax", _gd_sub(2, lambda s_, a_, t_: (s_.__setitem__(a_[-1], "     The non-local contrib.  to forces\n" + "".join(s_[a_[0]:a_[-1] + 1]))))))
            r_gd_xbf = with_out("01_gb_relax", gb_good.replace("     End of BFGS Geometry Optimization",
                                                               "     bfgs failed after   3 scf cycles and   2 bfgs steps\n     End of BFGS Geometry Optimization"))
            chk("GD P1-1/P1-2 음성 전 주기 tail/total/NaN/nat+1/기여도 전 주힘 누락 및 이중 bfgs failed 전부 R1 차단 · dem_input=no",
                all(x["gates"]["R1_converged_gb"]["pass"] is False and x["dem_input"]["eligible"] is False for x in gd_p11_bad)
                and r_gd_xbf["gates"]["R1_converged_gb"]["pass"] is False and r_gd_xbf["states"]["01_gb_relax"]["scf_cycles_ok"] is False
                and r_gd_xbf["dem_input"]["eligible"] is False)
            # ── GG R10 회귀 시험 (P1-1 힘 블록 전체 누락·헤더 nat 누락/불일치 relax+stress SCF · P2 공백/대문자 BFGS failed · bfgs_steps>scf/nstep) ──
            _gg_drop_fb = lambda v_: re.sub(r"(?ms)^ +Forces acting on atoms.*?^ +Total force =[^\n]*\n", "", v_)
            _gg_drop_nat = lambda v_: re.sub(r"(?m)^ +number of atoms/cell.*\n", "", v_)
            _gg_bad_nat = lambda v_: re.sub(r"(?m)^( +number of atoms/cell += +)\d+", lambda m_: m_.group(1) + str(len(els) - 1), v_)
            _gg_drop_tot = lambda v_: re.sub(r"(?m)^ +Total force =.*\n", "", v_)
            gg_r_fab = with_out("01_gb_relax", _gg_drop_fb(gb_good))
            gg_r_no_nat = with_out("01_gb_relax", _gg_drop_nat(gb_good))
            gg_r_bad_nat = with_out("01_gb_relax", _gg_bad_nat(gb_good))
            gg_r_dspace = with_out("01_gb_relax", gb_good.replace("     bfgs converged in", "     bfgs  failed after   3 scf cycles and   2 bfgs steps\n     bfgs converged in", 1))
            gg_r_dcase = with_out("01_gb_relax", gb_good.replace("     bfgs converged in", "     BFGS failed after   3 scf cycles and   2 bfgs steps\n     bfgs converged in", 1))
            gg_r_s999 = with_out("01_gb_relax", re.sub(r"(bfgs converged in\s+\d+ scf cycles and\s+)\d+( bfgs steps)", r"\g<1>999\2", gb_good, count=1))
            _gg_r1_indep = r1_check(
                {"status": "있음", "bfgs_converged": True, "max_steps": False, "n_scf_not_converged": 0,
                 "last_scf_converged": True, "all_scf_converged": True, "scf_cycles_ok": True,
                 "nat_header_ok": True, "force_block_anomalous": False, "pre_force_headers": 0,
                 "bfgs_scf_cycles": 2, "n_force_blocks_pre": 0, "job_done": True}, "relax"
            )
            chk("GG P1-1 r1_check relax 독립 힘 블록 전무(pre_force_headers=0 · n_force_blocks_pre=0 ≠ bfgs_scf_cycles=2) 차단",
                _gg_r1_indep == (False, ["힘 블록 누락/불완전"]))
            chk("GG P1-1/P2 음성 relax 힘 블록 전무·헤더 nat 누락/불일치·이중공백/대문자 bfgs failed·bfgs_steps=999 전부 R1 차단 · dem_input=no",
                all(x["gates"]["R1_converged_gb"]["pass"] is False and x["dem_input"]["eligible"] is False
                    for x in (gg_r_fab, gg_r_no_nat, gg_r_bad_nat, gg_r_dspace, gg_r_dcase, gg_r_s999))
                and gg_r_fab["states"]["01_gb_relax"]["scf_cycles_ok"] is False
                and gg_r_no_nat["states"]["01_gb_relax"]["nat_header_ok"] is False
                and gg_r_bad_nat["states"]["01_gb_relax"]["nat_header_ok"] is False
                and gg_r_dspace["states"]["01_gb_relax"]["n_bfgs_summaries"] == 2
                and gg_r_dcase["states"]["01_gb_relax"]["n_bfgs_summaries"] == 2
                and gg_r_s999["states"]["01_gb_relax"]["scf_cycles_ok"] is False)
            # GG P1-1: stress SCF (tprnfor=.true.) 힘 블록 전무 · 합계 누락 · nat 누락/불일치 → r1_check(strict False/True) 및 _read_stress 모두 거부 + V3b(tprnfor 없음) 양성
            sx_o_gg = os.path.join(sx, "01_stress_scf.out")
            sx_orig_gg = rd(sx_o_gg)
            sx_rcp_gg = rd(os.path.join(sx, "01_stress_scf.receipt"))
            gg_sx_res = []
            for _xf in (_gg_drop_fb, _gg_drop_tot, _gg_drop_nat, _gg_bad_nat):
                open(sx_o_gg, "w", encoding="utf-8").write(_xf(sx_orig_gg))
                _stamp_test_receipt(sx, "01_stress_scf")
                _pr_sx = parse_relax_out(sx_o_gg, len(els))
                _rd_sx = read_relax(rx, stress_dir=sx)
                gg_sx_res.append((r1_check(_pr_sx, "scf", strict_scf=False)[0], r1_check(_pr_sx, "scf", strict_scf=True)[0],
                                  _rd_sx["gates"]["R4_pressure"]["pass"], _rd_sx["dem_input"]["eligible"]))
            open(sx_o_gg, "w", encoding="utf-8").write(sx_orig_gg)
            open(os.path.join(sx, "01_stress_scf.receipt"), "w", encoding="utf-8").write(sx_rcp_gg)
            # V3b 스타일(tprnfor 미선언) scf 양성 대조 + _read_stress single_scf_ok 방어심층 확인
            v3b_d = os.path.join(T, "gg_v3b_scf")
            os.makedirs(v3b_d, exist_ok=True)
            open(os.path.join(v3b_d, "01_v3b.in"), "w", encoding="utf-8").write("&CONTROL\n    calculation = 'scf'\n/\n&SYSTEM\n    nat = 2\n/\n")
            open(os.path.join(v3b_d, "01_v3b.out"), "w", encoding="utf-8").write(_gg_drop_fb(_fake_relax_out(["Li", "S"], [(-10.0, 0.01, 0.0)], bfgs=False, stress=False)))
            r_v3b_gg = parse_relax_out(os.path.join(v3b_d, "01_v3b.out"), 2)
            # nstep 상한 독립 확인 (bs <= bc 이지만 bs > nstep)
            ns_d = os.path.join(T, "gg_nstep_lim")
            os.makedirs(ns_d, exist_ok=True)
            open(os.path.join(ns_d, "01_ns.in"), "w", encoding="utf-8").write("&CONTROL\n    calculation = 'relax'\n    tprnfor = .true.\n    nstep = 1\n/\n&SYSTEM\n    nat = 2\n/\n")
            _ns_out = _fake_relax_out(["Li", "S"], [(-10.0, 0.05, 0.0), (-10.1, 0.01, 0.0)], mid_pos=[[0.0, 0.0, 1.0], [1.0, 1.0, 2.0]], final_pos=[[0.0, 0.0, 1.0], [1.0, 1.0, 2.0]], stress=False)
            _ns_out = _ns_out.replace("bfgs converged in   2 scf cycles and   1 bfgs steps", "bfgs converged in   2 scf cycles and   2 bfgs steps", 1)
            open(os.path.join(ns_d, "01_ns.out"), "w", encoding="utf-8").write(_ns_out)
            r_ns_gg = parse_relax_out(os.path.join(ns_d, "01_ns.out"), 2)
            chk("GG P1-1/P2 음성 stress SCF(힘전무·합계누락·nat누락/불일치) 전부 r1_check(strict F/T)·R4 차단 · V3b(tprnfor 없음) 양성 · nstep 상한 독립 차단",
                all(a is False and b is False and c is not True and d is False for a, b, c, d in gg_sx_res)
                and r_v3b_gg["input_tprnfor"] is False and r1_check(r_v3b_gg, "scf") == (True, [])
                and r_ns_gg["input_nstep"] == 1 and r_ns_gg["scf_cycles_ok"] is False and r1_check(r_ns_gg, "relax")[0] is False)
            ga_end = "End final coordinates\n"
            ga_conv_ln = "     convergence has been achieved in  14 iterations\n"
            r_ga_af_hdr = with_out("01_gb_relax", gb_good.replace(ga_end, ga_end + ga_fhead))
            r_ga_af_notot = with_out("01_gb_relax", gb_good.replace(ga_end, ga_end + ga_fhead + ga_hi_rows))
            r_ga_af_conv = with_out("01_gb_relax", gb_good.replace(ga_end, ga_end + ga_conv_ln))
            r_ga_af_both = with_out("01_gb_relax", gb_good.replace(ga_end, ga_end + ga_conv_ln + ga_fhead + ga_hi_rows))
            chk("GA P1-2 음성 최종좌표 뒤 힘 헤더 단독/합계 없는 힘/수렴문 단독/복합 전부 R1 걸림 · dem_input=no",
                r_ga_af_hdr["states"]["01_gb_relax"]["post_final_force_headers"] == 1
                and r_ga_af_conv["states"]["01_gb_relax"]["post_final_conv_lines"] == 1
                and all(x["gates"]["R1_converged_gb"]["pass"] is False and x["dem_input"]["eligible"] is False
                        for x in (r_ga_af_hdr, r_ga_af_notot, r_ga_af_conv, r_ga_af_both)))
            ga_2c = good_gb(steps=[(Eg0, 0.05, 5.0), (Egf, 0.01, -1.0)])
            ga_2c_nomid = re.sub(r"     BFGS Geometry Optimization.*?ATOMIC_POSITIONS \(angstrom\)\n(?:[^\n]+\n)+?\n", "", ga_2c, count=1, flags=re.S)
            ga_2c_nopos = re.sub(r"ATOMIC_POSITIONS \(angstrom\)\n(?:[^\n]+\n)+?\n", "", ga_2c, count=1)
            chk("GA P1-1 음성 2-SCF 이완 중간 경계/중간 좌표 단독 누락 → scf_cycles_ok False · R1 걸림",
                pr_txt(ga_2c)["scf_cycles_ok"] is True and pr_txt(ga_2c_nomid)["scf_cycles_ok"] is False
                and pr_txt(ga_2c_nopos)["scf_cycles_ok"] is False
                and r1_check(pr_txt(ga_2c_nomid), "relax")[0] is False and r1_check(pr_txt(ga_2c_nopos), "relax")[0] is False)
            ga_2c_nobfgs = _fake_relax_out(els, [(Eg0, 0.05, 5.0), (Egf, 0.01, -1.0)], bfgs=False, maxstep=True, stress=False, cell=cell_g, init_pos=p0g)
            chk("GA P0-2 음성 비-BFGS 2-SCF 중간 경계·카운터 전무(ib=0, cyc_nums=[]) → scf_counter_seq_ok False",
                pr_txt(ga_2c_nobfgs)["scf_counter_seq_ok"] is False)
            def _run_ga_cli(extra_args, tmp_link=None):
                open(fx_proof, "w", encoding="utf-8").write(fx_proof_body)
                write_relax_summary_csv(rep, fx_c)
                jdump(fx_j, rep)
                tmp_l = fx_j + ".tmp_json"
                if os.path.lexists(tmp_l):
                    os.unlink(tmp_l)
                if tmp_link == "soft":
                    os.symlink(fx_proof, tmp_l)
                elif tmp_link == "hard":
                    os.link(fx_proof, tmp_l)
                sys.argv = ["gb_rigid_separation.py", "read", "--relax", "--dir", rx, "--stress_dir", sx] + list(extra_args)
                rc_ = 0
                with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                    try:
                        main()
                    except SystemExit as e_:
                        rc_ = e_.code
                res_ = (rc_, os.path.exists(fx_proof) and rd(fx_proof) == fx_proof_body, os.path.exists(fx_c), os.path.exists(fx_j))
                if os.path.lexists(tmp_l):
                    os.unlink(tmp_l)
                return res_
            chk("GA P2-3 음성 CLI 누락 인수(--json --summary_csv c · --summary_csv --json j · --json --summary_csv=c) → rc=2 · 낡은 출력 제거 · 증명 보존",
                _run_ga_cli(["--legacy_proof", fx_proof, "--json", "--summary_csv", fx_c])[:3] == (2, True, False)
                and _run_ga_cli(["--legacy_proof", fx_proof, "--summary_csv", "--json", fx_j])[0:2] == (2, True)
                and _run_ga_cli(["--legacy_proof", fx_proof, "--summary_csv", "--json", fx_j])[3] is False
                and _run_ga_cli(["--legacy_proof", fx_proof, "--json", "--summary_csv=" + fx_c])[:3] == (2, True, False))
            chk("GA P2-3 음성 CLI 축약 옵션(--legacy_p) 거부 및 잘못된 argv 충돌 시 증명 파일 삭제 금지 · 낡은 CSV 제거",
                _run_ga_cli(["--legacy_p", fx_proof, "--json", fx_j, "--summary_csv", fx_c]) == (2, True, False, False)
                and _run_ga_cli(["--legacy_p", fx_proof, "--json", fx_proof, "--summary_csv", fx_c, "--unknown"])[:3] == (2, True, False))
            chk("GA P2-3 양성 기존 .tmp_json 심볼릭/하드링크 → 배타 임시파일(mkstemp)로 rc=0 정상 통과 · 증명 무변경",
                _run_ga_cli(["--json", fx_j, "--summary_csv", fx_c], tmp_link="soft") == (0, True, True, True)
                and _run_ga_cli(["--json", fx_j, "--summary_csv", fx_c], tmp_link="hard") == (0, True, True, True))
        finally:
            sys.argv = argv0
        chk("복원 뒤 다시 통과 (출력 · 입력 · 기록 그대로)", read_relax(rx, stress_dir=sx)["verdict"] == "게이트 통과")
    finally:
        globals()["_repo_root"], globals()["write_input"], globals()["d3_geoms"] = real_root, real_wi, real_d3g
    print(f"selftest_relax {ok}/{ok + bad}")
    return bad == 0


# ── selftest (개정 5 · θ 개정 1 B 새 길: QE 대칭 기대 · r0-fill · R1 다시 돌리기 · stress SCF · c 두 점 · Xie 소수) ─────────────
def selftest_relax5():
    """개정 5 새 길 — 양성 + 음성 (거부는 ValueError · 폴더 · 파일을 안 바꾼다). 시험 폴더를 '저장소' 로 놓는다 (_repo_root 를 바꿨다 되돌린다)."""
    import contextlib
    import io
    import shutil
    import tempfile
    ok = bad = 0

    def chk(name, cond):
        nonlocal ok, bad
        if cond:
            ok += 1
        else:
            bad += 1
            print("FAIL (개정 5)", name)

    def raises(fn):
        try:
            fn()
        except ValueError as e:
            return str(e)
        return None

    def jdump(path, obj):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, ensure_ascii=False)

    def struct(cart, lat):
        to_f = _frac_inplane(lat)
        return {"relaxed_structures": {"lattice": {"matrix": lat},
                                       "sites": [{"species": [{"element": el, "occu": 1}], "abc": to_f(r)} for el, r in cart]}}

    def rd(path):
        return open(path, encoding="utf-8").read()

    def put(d, tag, txt, ext=".out", receipt=True):
        open(os.path.join(d, tag + ext), "w").write(txt)
        if ext == ".out" and receipt:
            _stamp_test_receipt(d, tag)

    def snap(d):   # 폴더 파일 바이트 (거부가 아무것도 안 바꿨는지)
        return {f: open(os.path.join(d, f), "rb").read() for f in sorted(os.listdir(d)) if os.path.isfile(os.path.join(d, f))}

    def reseal(d, f):   # 시험용 — 파일 하나를 고친 뒤 SHA256SUMS 의 그 줄만 다시 (봉인은 맞고 내용만 다른 경우를 만든다)
        sl = rd(os.path.join(d, "SHA256SUMS")).split("\n")
        sl = [f"{_sha_file(os.path.join(d, f))}  {f}" if ln.split(None, 1)[1:] == [f] else ln for ln in sl]
        open(os.path.join(d, "SHA256SUMS"), "w").write("\n".join(sl))

    T = tempfile.mkdtemp()
    T_out = tempfile.mkdtemp()
    real_root = globals()["_repo_root"]
    globals()["_repo_root"] = lambda: T
    try:
        # ── 3×3 역행렬 · QE 대칭 흉내 ──
        Mx = [[7.1, 0.0, 0.0], [-0.15, 10.1, 0.0], [0.3, 0.2, 43.4]]
        Ix = _inv3(Mx)
        chk("_inv3 — A · A⁻¹ = I (빗각 · c 기울어짐)", max(abs(sum(Mx[i][k] * Ix[k][j] for k in range(3)) - (1.0 if i == j else 0.0))
                                                       for i in range(3) for j in range(3)) < 1e-12)
        chk("음성 _inv3 — 행렬식 0 거부", raises(lambda: _inv3([[1.0, 0, 0], [2.0, 0, 0], [0, 0, 1.0]])) is not None)
        Lh = [[7.1, 0.0, 0.0], [0.0, 10.1, 0.0], [0.3, 0.2, -43.4]]   # 왼손 기저 (행렬식 < 0)
        Il = None if raises(lambda: _inv3(Lh)) is not None else _inv3(Lh)
        chk("_inv3 — 왼손 기저 (행렬식 < 0) 도 뒤집는다 (0 판정은 |det|)", Il is not None and max(
            abs(sum(Lh[i][k] * Il[k][j] for k in range(3)) - (1.0 if i == j else 0.0)) for i in range(3) for j in range(3)) < 1e-12)
        chk("_rot48 — 48 개 · 겹치지 않음 · 항등 · 반전 있음", len(_rot48()) == 48 and len({R for _, R in _rot48()}) == 48
            and {"E", "I", "C2z", "σz"} <= {n for n, _ in _rot48()})
        lo = [[10.0, 0.0, 0.0], [0.0, 8.0, 0.0], [0.0, 0.0, 20.0]]
        inv_pairs = [("Li", [1.0, 1.0, 2.0]), ("Li", [9.0, 7.0, 18.0]), ("Cl", [3.0, 2.0, 5.0]), ("Cl", [7.0, 6.0, 15.0]),
                     ("S", [2.5, 3.3, 7.1]), ("S", [7.5, 4.7, 12.9])]
        q = qe_symmetry(lo, inv_pairs)
        chk("qe_symmetry — 직방 격자 연산 8 · 반전 쌍 구조 → E · I (ft 0) → 2 Sym. Ops.", sorted(q["lattice_ops"]) == sorted(
            ["E", "C2x", "C2y", "C2z", "I", "σx", "σy", "σz"]) and [o["op"] for o in q["ops"]] == ["E", "I"] and q["n_ops"] == 2
            and q["expected_line"] == "2 Sym. Ops." and q["supercell"] is False and q["accep_frac"] == SYM_ACCEP)
        pert = [(e, list(p)) for e, p in inv_pairs]
        pert[0][1][0] += 0.001
        q = qe_symmetry(lo, pert)
        nearI = [x["worst_A"] for x in q["near"] if x["op"] == "I"][0]
        chk("qe_symmetry — 원자 하나 0.001 Å 밀면 QE 문턱 (분율 1e-5) 밖 → No symmetry found · I 근사 ≈ 0.001 Å (기록)",
            q["n_ops"] == 1 and q["expected_line"] == "No symmetry found" and 0.0004 <= nearI <= 0.0011 and q["satisfied_any_ft"] == ["E"])
        mir = [("Li", [1.0, 1.0, 1.0]), ("Li", [1.0, 1.0, 5.0]), ("Cl", [4.0, 2.0, 2.0]), ("Cl", [4.0, 2.0, 4.0]),
               ("S", [6.0, 5.0, 0.5]), ("S", [6.0, 5.0, 5.5])]
        q = qe_symmetry(lo, mir)
        chk("qe_symmetry — 거울면 z = 3 (ft_z = 0.3 · 1/n 아님) → 맞는 연산이지만 QE 는 안 받는다 (n_ops 1 · satisfied_any_ft 에 σz)",
            q["n_ops"] == 1 and "σz" in q["satisfied_any_ft"])
        q = qe_symmetry(lo, [(e, [p[0], p[1], p[2] + 2.0]) for e, p in mir])
        chk("qe_symmetry — 거울면 z = 5 (ft_z = 1/2) → QE 가 받는다 (σz · 2 Sym. Ops.)", q["n_ops"] == 2 and [o["op"] for o in q["ops"]] == ["E", "σz"]
            and abs(abs(q["ops"][1]["ft"][2]) - 0.5) < 1e-9)
        sup = [("Li", [1.0, 1.0, 2.0]), ("Cl", [3.1, 2.2, 7.3]), ("S", [2.2, 5.1, 11.0])]
        sup = sup + [(e, [p[0] + 5.0, p[1], p[2]]) for e, p in sup]
        q = qe_symmetry(lo, sup)
        chk("qe_symmetry — 항등 + a/2 이동이 맞음 (초격자) → 분율 이동을 끈다 · n_ops 1", q["supercell"] is True and q["n_ops"] == 1)
        chk("_qe_frac_ok — 0 · ±1/2 · 1/3 · 1/4 · 1/6 받음 · 0.3 · 2/5 · 1/5 안 받음",
            all(_qe_frac_ok(f) for f in ([0, 0, 0], [0.5, -0.5, 0], [1 / 3, 0.25, -1 / 6])) and not any(
                _qe_frac_ok(f) for f in ([0.3, 0, 0], [0, 0.4, 0], [0, 0, 0.2])))
        chk("_qe_frac_ok — 음수 성분도 본다 (−0.3 안 받음) · 1/x 가 위로 반올림되는 수 (1/2.6 → 2.6 ≠ 3) 안 받음 · |x| ≤ 1e-5 는 0",
            not any(_qe_frac_ok(f) for f in ([-0.3, 0, 0], [0, 1 / 2.6, 0], [0, 0, -1 / 2.6])) and _qe_frac_ok([1e-6, 0, -0.25]))
        q8 = qe_symmetry([[10.0, 0.0, 0.0], [0.0, 10.00005, 0.0], [0.0, 0.0, 20.0]], [("Li", [0.0, 0.0, 0.0])])
        q16 = qe_symmetry([[10.0, 0.0, 0.0], [0.0, 10.000005, 0.0], [0.0, 0.0, 20.0]], [("Li", [0.0, 0.0, 0.0])])
        chk("qe_symmetry — 격자 연산 문턱 = QE set_sym_bl eps1 1e-6 (b/a − 1 = 5e-6 → x↔y 연산 빠짐 · 8 개 · 5e-7 → 16 개)",
            len(q8["lattice_ops"]) == 8 and len(q16["lattice_ops"]) == 16 and q8["n_ops"] == 8 and q16["n_ops"] == 16)
        # ── 시험 구조 · 1 단계 꼴 강체 폴더 (대조 기준 · Xie 원 소수 0.2817) ──
        lat = [[10.0, 0.0, 0.0], [0.0, 8.0, 0.0], [0.0, 0.0, 30.0]]
        tet = ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))

        def ps4(p):
            return [("P", list(p))] + [("S", [p[q_] + 1.1836 * t[q_] for q_ in range(3)]) for t in tet]
        cart0 = [("Li", [1.0, 1.0, 2.0]), ("Li", [6.0, 6.0, 27.0])] + ps4((5.0, 4.0, 15.0)) + [("Cl", [8.0, 6.0, 20.0])]
        src = os.path.join(T, "syn.json")
        jdump(src, struct(cart0, lat))
        rig = os.path.join(T, "rig")
        prepare(src, "syn", rig, ref_wad=0.2817)
        A, Wu, lu, e0 = 80.0, 0.40, 0.8, -1000.0
        KJ = A / (EV_A2_TO_J_M2 * RY_EV)
        for p in json.load(open(os.path.join(rig, "manifest.json")))["points"]:
            put(rig, p["tag"], _fake_out(e0 + uber_curve(p["delta_A"], Wu, lu) * KJ, force=0.08 / RYBOHR_TO_EVA))
        w10 = uber_curve(10.0, Wu, lu)
        # ── Xie 기준 소수 (개정 5 ⑩) ──
        x0 = os.path.join(T, "x0")
        mx = prepare_relax(src, "syn", x0, "시험", "시험", ref_wad=0.28, control_ref=rig)
        chk("Xie 기준 — 카드 값 0.28 을 쓰고 1 단계 manifest 의 0.2817 을 원 소수로 기록 (개정 5 ⑩)", mx["ref_wad_xie_J_m2"] == 0.28
            and mx["ref_wad_xie_stage1_J_m2"] == 0.2817 and "0.2817" in mx["ref_wad_note"] and "개정 5 ⑩" in mx["ref_wad_note"]
            and mx["w_rigid"]["source"] == "1 단계" and mx["w_rigid"]["d10"]["ref_tag"] == "15_d10p00")
        for nm, rw in (("0.35 (반올림 차 밖)", 0.35), ("0.29 (+0.008 · 0.005 밖)", 0.29), ("0.27 (−0.012 · 아래쪽)", 0.27), ("없음", None)):
            out = os.path.join(T, "x_" + str(rw))
            msg = raises(lambda: prepare_relax(src, "syn", out, "시험", "시험", ref_wad=rw, control_ref=rig))
            chk(f"음성 Xie 기준 --ref_wad {nm} 대 1 단계 0.2817 → 거부 · 폴더 안 씀", msg is not None and "반올림 차" in msg and not os.path.exists(out))
        rig_b = os.path.join(T, "rig_b")   # 1 단계 기준 δ 10 출력이 미완 (JOB DONE 없음) — sha256 은 prepare 때 그대로 적힌다
        shutil.copytree(rig, rig_b)
        put(rig_b, "15_d10p00", rd(os.path.join(rig, "15_d10p00.out")).replace("JOB DONE", "JOB"))
        xb = os.path.join(T, "xb")
        prepare_relax(src, "syn", xb, "시험", "시험", ref_wad=0.28, control_ref=rig_b)
        els_x, p0x, cell_x = _input_geom(os.path.join(xb, "01_gb_relax.in"))
        _, p0xo, cell_xo = _input_geom(os.path.join(xb, "02_open_relax.in"))
        put(xb, "01_gb_relax", _fake_relax_out(els_x, [(e0, 0.05, 0.0), (e0 - 0.002, 0.01, 0.0)], final_pos=p0x, mid_pos=p0x, stress=False, cell=cell_x, init_pos=p0x))
        put(xb, "02_open_relax", _fake_relax_out(els_x, [(e0 + w10 * KJ, 0.05, 0.0), (e0 + 0.3 * KJ, 0.01, 0.0)], final_pos=p0xo, mid_pos=p0xo,
                                                 efield=[-1e-5, -1e-5], dipole=[-0.002, -0.002], stress=False, cell=cell_xo, init_pos=p0xo))
        r = read_relax(xb)
        chk("음성 1 단계 기준 δ 10 출력이 미완 (sha256 은 맞음) → 그 대조 쌍 걸림 · W^rigid 없음 (미완 출력의 에너지를 안 쓴다) · δ 0 쌍은 통과",
            r["gates"]["control_job"]["pass"] is False and "JOB DONE 아님" in r["gates"]["control_job"]["pairs"][1]["note"]
            and "dE_meV" in r["gates"]["control_job"]["pairs"][0] and r["W_sep_rigid_J_m2"] is None and r["W_sep_relax_J_m2"] is not None
            and "미완" in (r["W_sep_rigid_def"]["missing"] or ""))
        chk("음성 write_relax_input — relax 에 tstress · nstep 정수 아님 · vc-relax 거부",
            all(raises(f) is not None for f in (lambda: write_relax_input("x", lat, cart0, 0.0, [2, 3, 1], tstress=True),
                                                 lambda: write_relax_input("x", lat, cart0, 0.0, [2, 3, 1], nstep=None),
                                                 lambda: write_relax_input("x", lat, cart0, 0.0, [2, 3, 1], nstep=True),
                                                 lambda: write_relax_input("x", lat, cart0, 0.0, [2, 3, 1], calc="vc-relax"))))
        ts = write_relax_input("x", lat, cart0, 0.0, [2, 3, 1], calc="scf", tstress=True)
        chk("write_relax_input scf + tstress — tstress 한 줄만 (strip_to_rigid = 1 단계 꼴)", ts.count("tstress") == 1
            and strip_to_rigid(ts) == strip_to_rigid(write_input("x", lat, cart0, 0.0, [2, 3, 1])) and "&IONS" not in ts and "nstep" not in ts)
        # 자기 대조 'δ 10 강체 ↔ 열린 이완' 이 실제로 막는지 — write_input 이 꼬리표마다 다른 줄을 쓰는 결함을 꾸민다 (상태마다 대조는 넘는다)
        real_wi = globals()["write_input"]
        globals()["write_input"] = lambda tag_, *a_, **k_: real_wi(tag_, *a_, **k_).replace("&SYSTEM", f"&SYSTEM\n! {tag_}", 1)
        try:
            msg = raises(lambda: prepare_relax(src, "syn", os.path.join(T, "neg_self_rel"), "시험", "시험", rigid_deltas=(8.0, 10.0)))
        finally:
            globals()["write_input"] = real_wi
        chk("음성 자기 대조 — 열린 이완 입력이 δ 10 강체 입력과 (끼운 줄 밖에서) 다르면 거부 · 폴더 안 씀",
            msg is not None and "대조 잡: 04_open_relax 가 02_rigid_d10p00 과" in msg and not os.path.exists(os.path.join(T, "neg_self_rel")))
        # ── 끝난 111 꼴 폴더 (강체 δ 8 · δ 10 → 입계 → 열림) — 출력 가짜 ──
        fin = os.path.join(T, "fin")
        mf_ = prepare_relax(src, "syn", fin, "시험", "시험", rigid_deltas=(8.0, 10.0), ref_wad=0.40)
        els, p0g, cg = _input_geom(os.path.join(fin, "03_gb_relax.in"))
        _, p0o, co = _input_geom(os.path.join(fin, "04_open_relax.in"))
        pA = [[p[0] + 0.01, p[1], p[2]] for p in p0g]
        pB = [[p[0] + 0.02, p[1] - 0.01, p[2] + 0.005] for p in p0g]
        pF = [[p[0] + 0.03, p[1] - 0.01, p[2] + 0.01] for p in p0g]
        pfo = [list(p) for p in p0o]
        pfo[1][2] += 0.10
        Eg0, Eo0, E8 = e0, e0 + w10 * KJ, e0 + uber_curve(8.0, Wu, lu) * KJ
        Egf = e0 - 0.002
        Eof = Egf + 0.35 * KJ
        ef = [-2.0e-5, -1.5e-5, -1.0e-5]

        def scf_out(d_, tag_, e, **kw):
            el_s, pos_s, cell_s = _input_geom(os.path.join(d_, tag_ + ".in"))
            a_ = dict(bfgs=False, stress=False, cell=cell_s, init_pos=pos_s, input_name=tag_ + ".in")
            a_.update(kw)
            return _fake_relax_out(el_s, [(e, 0.001, 0.0)], **a_)

        def _seal_r0_5(d_, ng_, est_):
            rp_ = os.path.join(d_, "R0.txt")
            rt_ = rd(rp_).replace(f"NGPU={ng_} PER_CARD_GB=none ", f"NGPU={ng_} PER_CARD_GB={est_} ")
            open(rp_, "w", encoding="utf-8").write(rt_)
            sp_ = os.path.join(d_, "SHA256SUMS")
            sl_ = [f"{_sha_file(rp_)}  R0.txt" if ln.endswith("  R0.txt") else ln for ln in rd(sp_).splitlines()]
            open(sp_, "w", encoding="utf-8").write("\n".join(sl_) + "\n")

        def gb_ok(**kw):
            fp_ = kw.get("final_pos", pF)
            a_ = dict(final_pos=fp_, mid_pos=fp_, stress=False, cell=cg, init_pos=p0g, input_name="03_gb_relax.in")
            a_.update(kw)
            return _fake_relax_out(els, [(Eg0, 0.08, 0.0), (e0 - 0.0015, 0.03, 0.0), (Egf, 0.01, 0.0)], **a_)

        def op_ok(**kw):
            fp_ = kw.get("final_pos", pfo)
            a_ = dict(final_pos=fp_, mid_pos=fp_, stress=False, cell=co, init_pos=p0o, input_name="04_open_relax.in", efield=ef, dipole=[-0.003, -0.0025, -0.002])
            a_.update(kw)
            return _fake_relax_out(els, [(Eo0, 0.05, 0.0), (Eo0 - 0.01, 0.02, 0.0), (Eof, 0.012, 0.0)], **a_)
        # 입계 이완이 최대 스텝에 닿음 (bfgs 없음) — 블록 둘: pA (스텝 1) · pB (스텝 2 · 마지막 다 쓰인 블록)
        gb_max = _fake_relax_out(els, [(Eg0, 0.08, 0.0), (e0 - 0.0015, 0.03, 0.0), (e0 - 0.0016, 0.03, 0.0)], mid_pos=pA, bfgs=False,
                                 maxstep=True, stress=False, cell=cg, init_pos=p0g, input_name="03_gb_relax.in")
        blk_a = "".join(f"{el:3s}   {p[0]:20.10f}{p[1]:20.10f}{p[2]:20.10f}\n" for el, p in zip(els, pA))
        blk_b = "".join(f"{el:3s}   {p[0]:20.10f}{p[1]:20.10f}{p[2]:20.10f}\n" for el, p in zip(els, pB))
        i2 = gb_max.rindex(blk_a)
        gb_max = gb_max[:i2] + blk_b + gb_max[i2 + len(blk_a):]
        put(fin, "01_rigid_d08p00", scf_out(fin, "01_rigid_d08p00", E8))
        put(fin, "02_rigid_d10p00", scf_out(fin, "02_rigid_d10p00", Eo0))
        _seal_r0_5(fin, 3, "16.94")
        put(fin, "03_gb_relax", gb_max, receipt=False)
        open(os.path.join(fin, "done.txt"), "w").write("RC=4 WALL_S=100\n")
        open(os.path.join(fin, "STOPPED.txt"), "w").write("STOP 03_gb_relax rc=4\n")
        open(os.path.join(fin, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
        _stamp_test_postcheck(fin, "03_gb_relax", rc=4)
        rows, info = verified_carry(gb_max, rd(os.path.join(fin, "03_gb_relax.in")))
        chk("verified_carry — 마지막 다 쓰인 ATOMIC_POSITIONS (pB · 블록 2/2) · 원소 차례 · 좌표 그대로",
            info["carried_block"] == 2 and info["n_blocks"] == 2 and info["skipped_incomplete_after"] == 0
            and [e for e, _ in rows] == els and max(abs(a_ - b_) for (_, p), q_ in zip(rows, pB) for a_, b_ in zip(p, q_)) < 1e-9)
        cut = gb_max[:gb_max.rindex(blk_b) + len(blk_b) // 2]
        rows2, info2 = verified_carry(cut, rd(os.path.join(fin, "03_gb_relax.in")))
        chk("verified_carry — 파일 끝에서 블록 가운데가 잘림 → 그 앞 다 쓰인 블록 (pA) · 건너뛴 블록 1 을 적는다",
            info2["carried_block"] == 1 and info2["skipped_incomplete_after"] == 1
            and max(abs(a_ - b_) for (_, p), q_ in zip(rows2, pA) for a_, b_ in zip(p, q_)) < 1e-9)
        chk("verified_carry — 마지막 좌표 줄이 줄 가운데 잘림 (원소 · 수 셋은 맞고 줄바꿈 없음) → 끝남 아님 → 앞 블록",
            verified_carry(gb_max[:gb_max.rindex(blk_b) + len(blk_b) - 6], rd(os.path.join(fin, "03_gb_relax.in")))[1]["carried_block"] == 1)
        bad_tok = gb_max.replace(blk_b, blk_b.replace(f"{pB[3][2]:20.10f}", "         nan".rjust(20), 1), 1)
        chk("verified_carry — 좌표 토큰 nan (유한 아님) 인 블록은 다 쓰인 블록이 아니다 → 앞 블록 (건너뜀 1 기록)",
            verified_carry(bad_tok, rd(os.path.join(fin, "03_gb_relax.in")))[1]["carried_block"] == 1)
        g_in = rd(os.path.join(fin, "03_gb_relax.in"))
        exp_tok = gb_max.replace(blk_b, blk_b.replace(f"{pB[3][2]:20.10f}", "1.5e3".rjust(20), 1), 1)
        chk("verified_carry — 좌표 토큰 1.5e3 (QE F 꼴 아님 · 앞부분만 읽으면 1.5) → 다 쓰인 블록이 아니다 → 앞 블록",
            verified_carry(exp_tok, g_in)[1]["carried_block"] == 1)
        for nm, txt, want in (("Program PWSCF 둘 (이어 붙인 출력)", gb_max + gb_max, "이어 붙인"),
                              ("머리 원자 수 ≠ 입력", gb_max.replace(f"number of atoms/cell      = {len(els):12d}",
                                                                   f"number of atoms/cell      = {len(els) + 1:12d}"), "원자 수"),
                              ("머리 셀 ≠ 입력 (c 0.1 % 다름)", gb_max.replace(f"{cg[2][2] / (_norm(cg[0]) / BOHR_A * BOHR_A):10.6f}",
                                                                           f"{cg[2][2] * 1.001 / (_norm(cg[0]) / BOHR_A * BOHR_A):10.6f}"), "셀"),
                              ("머리 셀 ≠ 입력 (c 0.1 % 작다 · 차의 부호 무관)", gb_max.replace(f"{cg[2][2] / (_norm(cg[0]) / BOHR_A * BOHR_A):10.6f}",
                                                                                     f"{cg[2][2] * 0.999 / (_norm(cg[0]) / BOHR_A * BOHR_A):10.6f}"), "셀"),
                              ("CELL_PARAMETERS 블록 (vc-relax)", gb_max.replace("End of BFGS", "CELL_PARAMETERS (angstrom)\nEnd of BFGS"), "셀 고정"),
                              ("원소 차례 다름 (마지막 다 쓰인 블록)", gb_max.replace(blk_b, blk_b.replace("Cl ", "Li ", 1), 1), "원소 차례"),
                              ("좌표 단위 bohr", gb_max.replace("ATOMIC_POSITIONS (angstrom)\n" + blk_b, "ATOMIC_POSITIONS (bohr)\n" + blk_b), "단위")):
            chk(f"음성 verified_carry — {nm} → 거부", want in (raises(lambda: verified_carry(txt, g_in)) or ""))
        chk("음성 verified_carry final_only — 'Begin final coordinates' 없음 (최대 스텝 출력) → 거부",
            "끝 구조 없음" in (raises(lambda: verified_carry(gb_max, g_in, final_only=True)) or ""))
        hdr = "ATOMIC_POSITIONS (angstrom)"
        cut_h = gb_max[:gb_max.rindex(hdr + "\n" + blk_b) + len(hdr)]
        r_h = verified_carry(cut_h, g_in)[1]
        chk("verified_carry — 파일 끝이 좌표 머리 줄에서 잘림 (줄바꿈 없음 · 원자 0) → 앞 다 쓰인 블록 (pA) · 건너뜀 1",
            r_h["carried_block"] == 1 and r_h["skipped_incomplete_after"] == 1 and r_h["n_blocks"] == 2)
        for nm, txt, want in (("머리에 alat 줄 없음", re.sub(r"     lattice parameter \(alat\)[^\n]*\n", "", gb_max), "출력 머리의 셀"),
                              ("머리에 crystal axes 없음", gb_max.replace("crystal axes:", "crystal axis"), "출력 머리의 셀")):
            chk(f"음성 verified_carry — {nm} → 셀을 못 짠다 → 거부", want in (raises(lambda: verified_carry(txt, g_in)) or ""))
        go = gb_ok()
        blk_f = "".join(f"{el:3s}   {p[0]:20.10f}{p[1]:20.10f}{p[2]:20.10f}\n" for el, p in zip(els, pF))
        rf_, if_ = verified_carry(go, g_in, final_only=True)
        chk("verified_carry final_only — 'Begin final coordinates' 블록 (pF) 을 넘긴다 · 블록 번호는 안 적는다",
            if_["carried_block"] is None and if_["source"] == "Begin final coordinates" and [e for e, _ in rf_] == els
            and max(abs(a_ - b_) for (_, p), q_ in zip(rf_, pF) for a_, b_ in zip(p, q_)) < 1e-9)
        for nm, txt, want in (("끝 좌표 구간에 블록 둘", go.replace("End final coordinates", hdr + "\n" + blk_f + "End final coordinates"), "블록 2 개"),
                              ("끝 좌표 구간에 블록 없음", go.replace(hdr + "\n" + blk_f + "End final coordinates", "End final coordinates"), "블록 0 개"),
                              ("끝 좌표 블록 원자 하나 빠짐", go.replace(blk_f + "End final coordinates",
                                                               blk_f[:blk_f.rstrip("\n").rindex("\n") + 1] + "End final coordinates"), "다 안 쓰였다"),
                              ("'End final coordinates' 없음 (끝 좌표를 쓰다 잘림)", go.replace("End final coordinates\n", ""), "하나가 아니다")):
            chk(f"음성 verified_carry final_only — {nm} → 거부", want in (raises(lambda: verified_carry(txt, g_in, final_only=True)) or ""))
        swapped = [(e, p) for e, p in zip(els, pB)]
        swapped[0], swapped[-1] = swapped[-1], swapped[0]
        chk("음성 _replace_positions — 원소 차례가 다른 좌표 → 거부 (입력 원소 차례를 지킨다)",
            "원소 차례" in (raises(lambda: _replace_positions(g_in, swapped)) or "") and els[0] != els[-1])
        chk("음성 _set_line — 그 머리 줄이 없거나 둘 → 거부 (한 줄만 바꾼다)",
            raises(lambda: _set_line(g_in, "    no_such_key = ", "x")) is not None
            and raises(lambda: _set_line("    a = 1\n    a = 2\n", "    a = ", "    a = 3")) is not None
            and _set_line("    a = 1\n    b = 2\n", "    a = ", "    a = 3") == "    a = 3\n    b = 2\n")
        chk("verified_carry — 다 쓰인 블록이 없다 (첫 SCF 에서 멈춤) → None · 블록 0 기록",
            verified_carry(_fake_relax_out(els, [(Eg0, 0.08, 0.0)], bfgs=False, done=False, stress=False, cell=cg), g_in)[0] is None)
        # P1: 후기 이온 스텝 흔적이 있는데 온전한 좌표 블록이 하나도 없으면 첫 SCF 초기화 폴백 금지 (보류/오류)
        corrupt_all = gb_max.replace(blk_a, blk_a.replace(f"{pA[0][0]:20.10f}", "         nan".rjust(20), 1), 1).replace(
            blk_b, blk_b.replace(f"{pB[0][0]:20.10f}", "         nan".rjust(20), 1), 1)
        no_blk_later = _fake_relax_out(els, [(Eg0, 0.08, 0.0), (e0 - 0.001, 0.04, 0.0)], bfgs=False, maxstep=True, stress=False, cell=cg)
        one_cut_blk = _fake_relax_out(els, [(Eg0, 0.08, 0.0)], bfgs=False, done=False, stress=False, cell=cg) + "ATOMIC_POSITIONS (angstrom)\nLi 0.0 0.0 0.0\n"
        for nm_p1, txt_p1 in (("모든 좌표 블록 손상 (2스텝)", corrupt_all), ("후기 스텝 흔적 + 좌표 블록 0개", no_blk_later),
                              ("1스텝 뒤 미완성 좌표 블록 1개", one_cut_blk)):
            chk(f"음성 P1 verified_carry — {nm_p1} → 첫 SCF 초기화 폴백 거부",
                "첫 SCF 초기화로 대체하지 않고 보류" in (raises(lambda: verified_carry(txt_p1, g_in)) or ""))
        # ── R1 다시 돌리기 (θ 개정 1 B · 한 번만 · 부모 사슬 원자적 장부 + 공용 지문 장부 P2-7) ──
        fin_copy = os.path.join(T, "fin_copy")
        shutil.copytree(fin, fin_copy)
        fin_neg = os.path.join(T, "fin_neg")
        prepare_relax(src, "syn_neg", fin_neg, "시험", "시험", rigid_deltas=(8.0, 10.0), ref_wad=0.40)
        put(fin_neg, "01_rigid_d08p00", scf_out(fin_neg, "01_rigid_d08p00", E8))
        put(fin_neg, "02_rigid_d10p00", scf_out(fin_neg, "02_rigid_d10p00", Eo0))
        _seal_r0_5(fin_neg, 3, "16.94")
        put(fin_neg, "03_gb_relax", gb_max, receipt=False)
        open(os.path.join(fin_neg, "done.txt"), "w").write("RC=4 WALL_S=100\n")
        open(os.path.join(fin_neg, "STOPPED.txt"), "w").write("STOP 03_gb_relax rc=4\n")
        open(os.path.join(fin_neg, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
        _stamp_test_postcheck(fin_neg, "03_gb_relax", rc=4)
        fin_cli = os.path.join(T, "fin_cli")
        prepare_relax(src, "syn_cli", fin_cli, "시험", "시험", rigid_deltas=(8.0, 10.0), ref_wad=0.40)
        _seal_r0_5(fin_cli, 3, "16.94")
        put(fin_cli, "01_rigid_d08p00", scf_out(fin_cli, "01_rigid_d08p00", E8))
        put(fin_cli, "02_rigid_d10p00", scf_out(fin_cli, "02_rigid_d10p00", Eo0))
        put(fin_cli, "03_gb_relax", gb_max, receipt=False)
        open(os.path.join(fin_cli, "done.txt"), "w").write("RC=4 WALL_S=100\n")
        open(os.path.join(fin_cli, "STOPPED.txt"), "w").write("STOP 03_gb_relax rc=4\n")
        open(os.path.join(fin_cli, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
        _stamp_test_postcheck(fin_cli, "03_gb_relax", rc=4)
        rr = os.path.join(T, "rr")
        snap_fin = snap(fin)
        mr = prepare_rerun(fin, "03_gb_relax", rr)
        t_r = rd(os.path.join(rr, "03_gb_relax_r1.in"))
        skip = ("    prefix      = ", "    outdir      = ", "    mixing_beta  = ")
        chk("다시 돌리기 폴더 — 03_gb_relax_r1 (relax) + 04_open_relax (그대로) · 앞 강체 점 둘은 옮겨 옴 · 원 파일 불변 + 부모 장부 기록",
            sorted(f for f in os.listdir(rr) if f.endswith(".in")) == ["03_gb_relax_r1.in", "04_open_relax.in"]
            and [(s["tag"], s.get("run")) for s in mr["states"]] == [("01_rigid_d08p00", "carried"), ("02_rigid_d10p00", "carried"),
                                                                       ("03_gb_relax_r1", "here"), ("04_open_relax", "here")]
            and rd(os.path.join(rr, "04_open_relax.in")) == rd(os.path.join(fin, "04_open_relax.in"))
            and all(snap(fin)[k_] == v_ for k_, v_ in snap_fin.items())
            and os.path.exists(os.path.join(fin, RERUN_LEDGER_FILE)))
        msg_sib = raises(lambda: prepare_rerun(fin, "03_gb_relax", os.path.join(T, "rr_sibling")))
        chk("음성 P1 같은 부모에서 다른 빈 폴더로 형제 재시도 발급 → 원자적 장부 거부 · 폴더 안 씀",
            msg_sib is not None and "두 번째" in msg_sib and RERUN_LEDGER_FILE in msg_sib
            and not os.path.exists(os.path.join(T, "rr_sibling")))
        msg_copy = raises(lambda: prepare_rerun(fin_copy, "03_gb_relax", os.path.join(T, "rr_copy")))
        chk("음성 FI P2-7 동일 부모를 다른 폴더로 복사해 두 번째 재시도 우회 → 공용 지문 장부 거부 · 폴더 안 씀",
            msg_copy is not None and "두 번째" in msg_copy and "봉인 지문" in msg_copy
            and not os.path.exists(os.path.join(T, "rr_copy")))
        chk("다시 돌리기 입력 — 마지막 다 쓰인 블록 (pB) 을 이어 붙임 · mixing_beta 0.1 · 새 prefix · outdir (BFGS 이력 새로) · 나머지 줄 그대로",
            [p for _, p in _input_rows(t_r)] == [[round(x, 10) for x in p] for p in pB] and "    mixing_beta  = 0.1" in t_r
            and "    prefix      = '03_gb_relax_r1'" in t_r and "    outdir      = './tmp_03_gb_relax_r1'" in t_r
            and _outside(t_r, skip) == _outside(g_in, skip) and "    mixing_beta  = 0.2" in g_in)
        ro = mr["states"][2]["rerun_of"]
        chk("다시 돌리기 manifest — 다시 1/1 · 원 상태 · 까닭 · 이어 붙인 블록 · 첫 SCF 는 원 출력에서 · 시작 기하 = 원 입력 · 옮긴 sha256",
            mr["rerun"]["count"] == 1 and mr["rerun"]["max"] == 1 and mr["rerun"]["new_tag"] == "03_gb_relax_r1" and ro["tag"] == "03_gb_relax"
            and "최대 스텝에 닿음" in ro["why"] and ro["carry"]["carried_block"] == 2 and ro["mixing_beta"] == 0.1
            and mr["states"][2]["first_scf_from"]["out"] == os.path.join("fin", "03_gb_relax.out")
            and mr["states"][2]["start_in"]["in_sha256"] == _sha_file(os.path.join(fin, "03_gb_relax.in"))
            and mr["states"][0]["carried"]["out_sha256"] == _sha_file(os.path.join(fin, "01_rigid_d08p00.out")))
        chk("다시 돌리기 manifest — 대조 쌍 · G2 · W^rigid 꼬리표가 새 상태를 가리킨다 · R0.txt parent_estimate 표시 · PSEUDO_SHA256 원 폴더 · 봉인 맞음",
            mr["control"]["pairs"][0]["tag"] == "04_open_relax" and mr["g2"]["tags"] == ["01_rigid_d08p00", "02_rigid_d10p00"]
            and mr["w_rigid"]["delta0_tag"] == "03_gb_relax_r1" and R0_PARENT_MARK in rd(os.path.join(rr, "R0.txt"))
            and mr["r0"]["provenance"] == R0_PARENT_MARK
            and rd(os.path.join(rr, "PSEUDO_SHA256")) == rd(os.path.join(fin, "PSEUDO_SHA256")) and _check_sums(rr)["pass"]
            and set(_sums(rr)) == {"03_gb_relax_r1.in", "04_open_relax.in", "manifest.json", "R0.txt"})
        # 다시 돌리기 폴더 판독 — 첫 SCF (W^rigid 의 E(0) · G1 · 대조) 는 원 출력 · 끝은 새 출력 · 옮겨 온 강체 점
        put(rr, "03_gb_relax_r1", _fake_relax_out(els, [(e0 - 0.0017, 0.02, 0.0), (Egf, 0.01, 0.0)], final_pos=pF, mid_pos=pF,
                                                   stress=False, cell=cg, init_pos=pB, input_name="03_gb_relax_r1.in"))
        put(rr, "04_open_relax", op_ok())
        open(os.path.join(rr, "done.txt"), "w").write("RC=0 WALL_S=10\n")
        r = read_relax(rr)
        chk("다시 돌리기 판독 — W^rigid E(0) = 원 출력 첫 SCF (다시 돌린 첫 SCF 아님) · W^relax = 새 끝 · 옮긴 sha 통과 · G2 · 대조 쌍 통과",
            abs(r["W_sep_rigid_J_m2"] - w10) < 1e-6 and abs(r["W_sep_relax_J_m2"] - 0.35) < 1e-6 and r["gates"]["carried_sha256"]["pass"] is True
            and r["gates"]["G2_plateau"]["pass"] is True and r["gates"]["control_job"]["pass"] is True
            and r["gates"]["G1_force_first_scf"]["state"] == "통과" and abs(r["gates"]["G1_force_first_scf"]["Fmax_eVA"] - 0.08) < 1e-6
            and r["states"]["01_rigid_d08p00"]["run"] == "carried" and r["gates"]["R1_converged_01_rigid_d08p00"]["pass"] is True)
        chk("다시 돌리기 판독 — RMSD 시작 = 원 입력 좌표 (이어 붙인 pB 아님)", abs(r["rmsd"]["03_gb_relax_r1"]["max_A"]
                                                                       - max(_norm([a_ - b_ for a_, b_ in zip(p, q_)]) for p, q_ in zip(pF, p0g))) < 1e-6)
        keep = rd(os.path.join(fin, "01_rigid_d08p00.out"))
        open(os.path.join(fin, "01_rigid_d08p00.out"), "a").write(" ")
        r = read_relax(rr)
        open(os.path.join(fin, "01_rigid_d08p00.out"), "w").write(keep)
        chk("음성 옮겨 온 강체 출력이 바뀜 (sha256) → carried_sha256 걸림 · 그 점 값 안 씀 (G2 · 판정 걸림)",
            r["gates"]["carried_sha256"]["pass"] is False and "01_rigid_d08p00" in r["gates"]["carried_sha256"]["bad"]
            and r["gates"]["G2_plateau"]["pass"] is False and "carried_sha256" in r["verdict"])
        keep = rd(os.path.join(fin, "03_gb_relax.out"))
        open(os.path.join(fin, "03_gb_relax.out"), "a").write(" ")
        r = read_relax(rr)
        open(os.path.join(fin, "03_gb_relax.out"), "w").write(keep)
        chk("음성 첫 SCF 를 빌릴 원 출력이 바뀜 → carried_sha256 걸림 · W^rigid 없음 (E(0) 안 씀)", r["gates"]["carried_sha256"]["pass"] is False
            and r["W_sep_rigid_J_m2"] is None)
        keep = rd(os.path.join(fin, "03_gb_relax.in"))
        open(os.path.join(fin, "03_gb_relax.in"), "a").write(" ")
        r = read_relax(rr)
        open(os.path.join(fin, "03_gb_relax.in"), "w").write(keep)
        chk("음성 RMSD 시작 기하 (원 입력 start_in) 가 바뀜 (sha256) → carried_sha256 걸림 · 그 상태 RMSD 없음 (바뀐 입력으로 안 잰다)",
            r["gates"]["carried_sha256"]["pass"] is False and "03_gb_relax_r1" in r["gates"]["carried_sha256"]["bad"]
            and r["rmsd"]["03_gb_relax_r1"] is None and r["rmsd"]["04_open_relax"] is not None)
        # 두 번째 다시 돌리기 거부 · 넘은 상태 · 출력 없음 · 폴더 꼴
        put(rr, "04_open_relax", op_ok(bfgs=False, maxstep=True))
        open(os.path.join(rr, "done.txt"), "w").write("RC=4 WALL_S=1\n")
        msg = raises(lambda: prepare_rerun(rr, "04_open_relax", os.path.join(T, "rr2")))
        chk("음성 다시 돌리기 폴더를 또 다시 돌림 (두 번째) → 거부 · 폴더 안 씀", msg is not None and "두 번째" in msg
            and not os.path.exists(os.path.join(T, "rr2")))
        # 지킴 줄 — manifest 를 손으로 count 0 으로 고치고 봉인을 다시 해도 옮겨 온 상태는 다시 돌리지 않고 · 바뀐 옮겨 온 출력을 쓰지 않는다
        rrc = os.path.join(T, "rr_c0")
        shutil.copytree(rr, rrc)
        mc0 = json.load(open(os.path.join(rrc, "manifest.json"), encoding="utf-8"))
        mc0["rerun"]["count"] = 0
        jdump(os.path.join(rrc, "manifest.json"), mc0)
        reseal(rrc, "manifest.json")
        msg_a = raises(lambda: prepare_rerun(rrc, "01_rigid_d08p00", os.path.join(T, "neg_c0a")))
        keep = rd(os.path.join(fin, "01_rigid_d08p00.out"))
        open(os.path.join(fin, "01_rigid_d08p00.out"), "a").write(" ")
        msg_b = raises(lambda: prepare_rerun(rrc, "04_open_relax", os.path.join(T, "neg_c0b")))
        open(os.path.join(fin, "01_rigid_d08p00.out"), "w").write(keep)
        chk("음성 지킴 줄 (count 를 손으로 0) — 옮겨 온 상태 꼬리표 → 거부 · 앞 옮겨 온 출력 sha256 다름 → 거부 · 폴더 안 씀",
            msg_a is not None and "옮겨 온 상태 —" in msg_a and msg_b is not None and "옮겨 온 상태 01_rigid_d08p00" in msg_b
            and not os.path.exists(os.path.join(T, "neg_c0a")) and not os.path.exists(os.path.join(T, "neg_c0b")))
        for nm, d_, tg, want in (("R1 을 넘은 상태 (강체 δ 8)", fin_neg, "01_rigid_d08p00", "넘었다"),
                                 ("열림 (앞 상태 입계가 R1 못 넘음)", fin_neg, "04_open_relax", "앞 상태 03_gb_relax"),
                                 ("모르는 꼬리표", fin_neg, "09_x", "없다")):
            out = os.path.join(T, "neg_rr")
            msg = raises(lambda: prepare_rerun(d_, tg, out))
            chk(f"음성 다시 돌리기 — {nm} → 거부 · 폴더 안 씀", msg is not None and want in msg and not os.path.exists(out))
        os.makedirs(os.path.join(T, "full_out"))
        open(os.path.join(T, "full_out", "x"), "w").write("x")
        chk("음성 다시 돌리기 — 비어 있지 않은 출력 폴더 → 거부 (덮지 않는다)",
            "비어 있지 않은" in (raises(lambda: prepare_rerun(fin_neg, "03_gb_relax", os.path.join(T, "full_out"))) or ""))
        os.remove(os.path.join(fin_neg, "done.txt"))
        chk("음성 다시 돌리기 — done.txt 없음 (끝난 잡 아님) → 거부", "done.txt" in (raises(lambda: prepare_rerun(fin_neg, "03_gb_relax", os.path.join(T, "n1"))) or ""))
        open(os.path.join(fin_neg, "done.txt"), "w").write("RC=4 WALL_S=100\n")
        keep = rd(os.path.join(fin_neg, "04_open_relax.in"))
        open(os.path.join(fin_neg, "04_open_relax.in"), "w").write(keep.replace("ecutwfc     = 52", "ecutwfc     = 50"))
        chk("음성 다시 돌리기 — 끝난 폴더 봉인 불일치 → 거부", "봉인" in (raises(lambda: prepare_rerun(fin_neg, "03_gb_relax", os.path.join(T, "n2"))) or ""))
        open(os.path.join(fin_neg, "04_open_relax.in"), "w").write(keep)
        shutil.copytree(fin_neg, os.path.join(T_out, "fin"))
        chk("음성 다시 돌리기 — 끝난 폴더가 저장소 밖 → 거부", "저장소 밖" in (raises(lambda: prepare_rerun(os.path.join(T_out, "fin"), "03_gb_relax",
                                                                                                os.path.join(T, "n3"))) or ""))
        open(os.path.join(fin_neg, "r0_probe.txt"), "w").write("x\n")
        chk("음성 다시 돌리기 — 탐침 폴더 (r0_probe.txt) → 거부", "탐침" in (raises(lambda: prepare_rerun(fin_neg, "03_gb_relax", os.path.join(T, "n4"))) or ""))
        os.remove(os.path.join(fin_neg, "r0_probe.txt"))
        # SCF 점 다시 돌리기 (처음부터 · 좌표 그대로) · 첫 SCF 에서 멈춘 이완 (이어 붙일 블록 없음)
        fin2 = os.path.join(T, "fin2")
        prepare_relax(src, "syn_scf", fin2, "시험", "시험", rigid_deltas=(8.0, 10.0), ref_wad=0.40)
        _seal_r0_5(fin2, 3, "16.94")
        put(fin2, "01_rigid_d08p00", scf_out(fin2, "01_rigid_d08p00", E8, last_conv=False), receipt=False)
        open(os.path.join(fin2, "done.txt"), "w").write("RC=4 WALL_S=1\n")
        open(os.path.join(fin2, "STOPPED.txt"), "w").write("STOP 01_rigid_d08p00 rc=4\n")
        open(os.path.join(fin2, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
        m2 = prepare_rerun(fin2, "01_rigid_d08p00", os.path.join(T, "rr_scf"))
        t2, o2 = rd(os.path.join(T, "rr_scf", "01_rigid_d08p00_r1.in")), rd(os.path.join(fin2, "01_rigid_d08p00.in"))
        chk("SCF 점 다시 돌리기 — 좌표 그대로 · β 0.1 · 새 prefix · 뒤 셋 그대로 · 옮겨 온 상태 없음 · first_scf_from 없음",
            _input_rows(t2) == _input_rows(o2) and "    mixing_beta  = 0.1" in t2 and _outside(t2, skip) == _outside(o2, skip)
            and [s["tag"] for s in m2["states"]] == ["01_rigid_d08p00_r1", "02_rigid_d10p00", "03_gb_relax", "04_open_relax"]
            and all(s.get("run") == "here" for s in m2["states"]) and "first_scf_from" not in m2["states"][0]
            and m2["g2"]["tags"] == ["01_rigid_d08p00_r1", "02_rigid_d10p00"])
        fin3 = os.path.join(T, "fin3")
        prepare_relax(src, "syn_fin3", fin3, "시험", "시험", rigid_deltas=(8.0, 10.0), ref_wad=0.40)
        _seal_r0_5(fin3, 3, "16.94")
        put(fin3, "01_rigid_d08p00", scf_out(fin3, "01_rigid_d08p00", E8))
        put(fin3, "02_rigid_d10p00", scf_out(fin3, "02_rigid_d10p00", Eo0))
        put(fin3, "03_gb_relax", _fake_relax_out(els, [(Eg0, 0.08, 0.0)], bfgs=False, last_conv=False, stress=False, cell=cg, init_pos=p0g, input_name="03_gb_relax.in"), receipt=False)
        open(os.path.join(fin3, "done.txt"), "w").write("RC=4 WALL_S=1\n")
        open(os.path.join(fin3, "STOPPED.txt"), "w").write("STOP 03_gb_relax rc=4\n")
        open(os.path.join(fin3, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
        fin3_first = os.path.join(T, "fin3_first")
        shutil.copytree(fin3, fin3_first)
        m3 = prepare_rerun(fin3_first, "03_gb_relax", os.path.join(T, "rr_first"))
        chk("첫 SCF 에서 멈춘 이완 → 이어 붙일 블록 없음 (블록 0) · 원 좌표 · first_scf_from 없음 (다시 돌린 첫 SCF 가 끝점)",
            m3["states"][2]["rerun_of"]["carry"]["carried_block"] == 0 and "first_scf_from" not in m3["states"][2]
            and _input_rows(rd(os.path.join(T, "rr_first", "03_gb_relax_r1.in"))) == _input_rows(rd(os.path.join(fin3_first, "03_gb_relax.in"))))
        # ── R4 stress SCF (입계 이완 끝 구조) ──
        fin3_noopen = os.path.join(T, "fin3_noopen")
        prepare_relax(src, "syn_noopen", fin3_noopen, "시험", "시험", rigid_deltas=(8.0, 10.0), ref_wad=0.40)
        _seal_r0_5(fin3_noopen, 3, "16.94")
        put(fin3_noopen, "01_rigid_d08p00", scf_out(fin3_noopen, "01_rigid_d08p00", E8))
        put(fin3_noopen, "02_rigid_d10p00", scf_out(fin3_noopen, "02_rigid_d10p00", Eo0))
        put(fin3_noopen, "03_gb_relax", gb_ok())
        open(os.path.join(fin3_noopen, "done.txt"), "w").write("RC=4 WALL_S=1\n")
        open(os.path.join(fin3_noopen, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
        msg = raises(lambda: prepare_rerun(fin3_noopen, "04_open_relax", os.path.join(T, "n5")))
        chk("음성 다시 돌리기 — 출력 없는 상태 (앞 셋은 다 넘음) → 거부 (돌지 않은 상태 · 실행기 이어 돌리기 몫)", msg is not None and "출력 없음" in msg
            and not os.path.exists(os.path.join(T, "n5")))
        if os.path.exists(os.path.join(fin3, "STOPPED.txt")):
            os.remove(os.path.join(fin3, "STOPPED.txt"))
        put(fin3, "03_gb_relax", gb_ok())
        put(fin3, "04_open_relax", op_ok())
        open(os.path.join(fin3, "done.txt"), "w").write("RC=0 WALL_S=1\n")
        sx = os.path.join(T, "sx")
        ms = prepare_stress(fin3, sx)
        ts_ = rd(os.path.join(sx, "01_stress_scf.in"))
        gin3 = rd(os.path.join(fin3, "03_gb_relax.in"))
        chk("stress 입력 — scf · tstress · 이완 줄 · &IONS · nstep · dipfield 없음 · 좌표 = 입계 이완 끝 (pF) · 나머지 = 입계 이완 입력",
            "    calculation = 'scf'" in ts_ and "    tstress     = .true." in ts_ and not any(k in ts_ for k in ("&IONS", "forc_conv_thr", "etot_conv_thr",
                                                                                                         "nstep", "dipfield", "tefield"))
            and [p for _, p in _input_rows(ts_)] == [[round(x, 10) for x in p] for p in pF]
            and strip_to_rigid(ts_) == strip_to_rigid(_replace_positions(gin3, [(e, p) for e, p in zip(els, pF)]))
            and "    prefix      = '01_stress_scf'" in ts_ and R0_PARENT_MARK in rd(os.path.join(sx, "R0.txt"))
            and ms["r0"]["provenance"] == R0_PARENT_MARK)
        chk("stress manifest — mode stress · 출처 (입계 이완 출력 sha256 · 끝 좌표 확인) · R4 규칙 (N = 4 로 한 번) · 봉인",
            ms["mode"] == "stress" and ms["source"]["gb_out_sha256"] == _sha_file(os.path.join(fin3, "03_gb_relax.out"))
            and ms["source"]["carry"]["source"] == "Begin final coordinates" and "N = 4 로 한 번" in ms["r4"]["rule"] and _check_sums(sx)["pass"])
        for nm, txt, want in (("입계 이완 R1 못 넘음", gb_ok(bfgs=False, maxstep=True), "R1"),
                              ("끝 좌표 블록 잘림 (End 없음)", gb_ok().split("End final coordinates")[0], "R1"),
                              ("끝 좌표 원소 차례 다름", gb_ok().replace("Begin final coordinates\n\nATOMIC_POSITIONS (angstrom)\nLi ",
                                                                         "Begin final coordinates\n\nATOMIC_POSITIONS (angstrom)\nCl ", 1), "원소 차례")):
            put(fin3, "03_gb_relax", txt)
            out = os.path.join(T, "neg_sx")
            msg = raises(lambda: prepare_stress(fin3, out))
            chk(f"음성 stress — {nm} → 거부 · 폴더 안 씀", msg is not None and want in msg and not os.path.exists(out))
        put(fin3, "03_gb_relax", gb_ok())
        put(sx, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, -1.0)], bfgs=False, cell=cg, init_pos=pF, input_name="01_stress_scf.in"))
        open(os.path.join(sx, "done.txt"), "w").write("RC=0 WALL_S=10\n")

        def r4(stress=sx, cscan=None):
            return read_relax(fin3, stress_dir=stress, cscan_dir=cscan)
        r = r4()
        c1 = 0.1 ** 2 * 30.0 / (2 * 21.7) * 0.1
        chk("R4 판독 — σ_zz −1 kbar → 보정 σ² c/(2B) · 통과 · 뒤 = W + 보정", r["gates"]["R4_pressure"]["pass"] is True
            and abs(r["R4_correction_J_m2"] - c1) < 1e-12 and abs(r["W_sep_relax_R4_after_J_m2"] - (r["W_sep_relax_J_m2"] + c1)) < 1e-12)
        for szz, want, nm in ((3.7, "통과", "σ_zz 3.7 kbar (보정 0.0095 ≤ 0.01) → 통과"), (3.9, "표지", "σ_zz 3.9 kbar (보정 0.0105) → 표지 · 못 본 게이트 (c 두 점 필요)"),
                              (-3.9, "표지", "σ_zz −3.9 kbar → 표지 (부호 무관 · 제곱)")):
            put(sx, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, szz)], bfgs=False, cell=cg, init_pos=pF, input_name="01_stress_scf.in"))
            r = r4()
            chk(f"R4 경계 — {nm}", r["gates"]["R4_pressure"]["state"] == want and (r["gates"]["R4_pressure"]["pass"] is True) == (want == "통과")
                and (want == "통과" or ("R4_pressure" in r["unseen_gates"] and "--cscan" in r["gates"]["R4_pressure"]["next"])))
        put(sx, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, -1.0)], bfgs=False, cell=cg, done=False,
                                                 extra_tail="     Error in routine cdiaghg (1):\n     cannot allocate\n"))
        r = r4()
        chk("음성 stress SCF 가 메모리로 죽음 → R4 못 봄 · 'N = 4 로 한 번' + 4장 직접 탐침 요구 (다시 내지 않는다)", r["gates"]["R4_pressure"]["pass"] is None
            and r["gates"]["R4_pressure"]["state"] == "메모리로 죽음" and r["gates"]["R4_pressure"]["next"].startswith("N = 4 로 한 번")
            and r["gates"]["R4_pressure"]["require_direct_probe_ngpu"] == 4 and "직접 탐침" in r["gates"]["R4_pressure"]["next"])
        # FI P2-7: stress OOM 직후 일반 prepare_stress (복사 부모 포함) 금지 · --after_oom 만 1회 허용
        fin3_copy = os.path.join(T, "fin3_copy_oom")
        shutil.copytree(fin3, fin3_copy)
        if os.path.exists(os.path.join(fin3_copy, "stress_ledger.json")):
            os.remove(os.path.join(fin3_copy, "stress_ledger.json"))
        chk("음성 FI P2-7 stress OOM 뒤 일반 prepare_stress 재발급 (복사 부모 포함) 거부",
            "메모리로 죽었다" in (raises(lambda: prepare_stress(fin3_copy, os.path.join(T, "sx_reissue_oom"))) or ""))
        # P0-4: stress OOM 뒤 prepare_stress(after_oom=True) 는 NGPU=4 를 none 으로 비우고 4장 직접 탐침 (r0-fill) 없이는 거부
        sx_oom = os.path.join(T, "sx_oom")
        ms_oom = prepare_stress(fin3, sx_oom, after_oom=True)
        chk("음성 FI P2-7 stress OOM --after_oom 두 번째 재발급 거부",
            "이미 1 회 발급" in (raises(lambda: prepare_stress(fin3_copy, os.path.join(T, "sx_oom_2nd"), after_oom=True)) or ""))
        put(sx_oom, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, -1.0)], bfgs=False, cell=cg, init_pos=pF, input_name="01_stress_scf.in"))
        open(os.path.join(sx_oom, "done.txt"), "w").write("RC=0 WALL_S=10\n")
        open(os.path.join(sx_oom, R0_GATE_FILE), "w").write(f"NGPU=4 PER_CARD_GB=19.00 LIMIT_GB=23 RESULT=통과 BASIS=부모 · R0_SOURCE={R0_PARENT_MARK}\n")
        r_oom_bad = r4(stress=sx_oom)
        chk("음성 P0-4 stress OOM 뒤 부모 추정 R0 로 4장 실행 → R4 걸림 (직접 탐침 필수)",
            ms_oom["r0"]["after_stress_oom"] is True and "NGPU=4 PER_CARD_GB=none " in rd(os.path.join(sx_oom, "R0.txt"))
            and r_oom_bad["gates"]["R4_pressure"]["pass"] is False and "직접 탐침" in r_oom_bad["gates"]["R4_pressure"]["note"])
        open(os.path.join(sx_oom, R0_GATE_FILE), "w").write(f"NGPU=4 PER_CARD_GB=19.00 LIMIT_GB=23 RESULT=통과 BASIS=탐침 · {R0_FILL_MARK} r0_probe.txt sha256 0123456789ab\n")
        r_oom_ok = r4(stress=sx_oom)
        chk("양성 P0-4 stress OOM 뒤 4장 직접 탐침 (r0-fill) 으로 실행 → R4 통과", r_oom_ok["gates"]["R4_pressure"]["pass"] is True)
        open(os.path.join(sx, R0_GATE_FILE), "w").write("NGPU=4 PER_CARD_GB=20.00 LIMIT_GB=23 RESULT=통과 BASIS=x\n")
        r = r4()
        chk("음성 stress SCF 가 N = 4 에서도 메모리로 죽음 → '멈추고 묻는다'", "멈추고 묻는다" in r["gates"]["R4_pressure"]["next"])
        os.remove(os.path.join(sx, R0_GATE_FILE))
        put(sx, "01_stress_scf", "", ext=".out")
        open(os.path.join(sx, "01_stress_scf.err"), "w").write("cudaErrorMemoryAllocation: out of memory\n")
        chk("음성 stress SCF 출력 비고 err 에 GPU 메모리 오류 → 메모리로 죽음", r4()["gates"]["R4_pressure"]["state"] == "메모리로 죽음")
        os.remove(os.path.join(sx, "01_stress_scf.err"))
        put(sx, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, -1.0)], bfgs=False, cell=cg, last_conv=False))
        r = r4()
        chk("음성 stress SCF 미수렴 (메모리 아님) → R4 못 봄 · 'stress SCF 못 넘음'", r["gates"]["R4_pressure"]["pass"] is None
            and r["gates"]["R4_pressure"]["state"] == "stress SCF 못 넘음 (R1)" and "next" not in r["gates"]["R4_pressure"])
        chk("음성 FI P2-7 stress 비-OOM 실패 뒤 일반/--after_oom 재발급 (복사 부모 포함) 거부",
            "비-OOM" in (raises(lambda: prepare_stress(fin3_copy, os.path.join(T, "sx_re_nonoom"))) or "")
            and "비-OOM" in (raises(lambda: prepare_stress(fin3_copy, os.path.join(T, "sx_re_nonoom2"), after_oom=True)) or ""))
        put(sx, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, -1.0)], bfgs=False, cell=cg, init_pos=pF, stress=False, input_name="01_stress_scf.in"))
        chk("음성 stress SCF 에 σ 블록 없음 → R4 걸림", r4()["gates"]["R4_pressure"]["pass"] is False)
        put(sx, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, -1.0)], bfgs=False, cell=cg, init_pos=pF, input_name="01_stress_scf.in"))
        keep = rd(os.path.join(sx, "01_stress_scf.in"))
        open(os.path.join(sx, "01_stress_scf.in"), "w").write(keep + " ")
        chk("음성 stress 폴더 봉인 불일치 → R4 걸림", "봉인" in r4()["gates"]["R4_pressure"]["note"])
        open(os.path.join(sx, "01_stress_scf.in"), "w").write(keep)
        put(fin3, "03_gb_relax", gb_ok() + "\n")
        r = r4()
        chk("음성 stress 폴더가 다른 입계 이완 출력에서 나옴 (sha256) → R4 걸림", r["gates"]["R4_pressure"]["pass"] is False
            and "gb_out_sha256" in r["gates"]["R4_pressure"]["note"])
        put(fin3, "03_gb_relax", gb_ok())
        chk("음성 stress 자리에 이완 폴더 (mode relax) → R4 걸림", "stress 폴더가 아니다" in r4(stress=fin3)["gates"]["R4_pressure"]["note"])
        # ── c 두 점 (보정 > 0.01 일 때만) ──
        msg = raises(lambda: prepare_cscan(fin3, sx, os.path.join(T, "cs_no")))
        chk("음성 c 두 점 — R4 보정 ≤ 0.01 (통과) → 거부 · 폴더 안 씀", msg is not None and "표지" in msg and not os.path.exists(os.path.join(T, "cs_no")))
        put(sx, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, 20.0)], bfgs=False, cell=cg, init_pos=pF, input_name="01_stress_scf.in"))
        cs = os.path.join(T, "cs")
        mc = prepare_cscan(fin3, sx, cs)
        open(os.path.join(cs, "done.txt"), "w").write("RC=0 WALL_S=10\n")
        tm, tp = rd(os.path.join(cs, "01_cscan_c0p990.in")), rd(os.path.join(cs, "02_cscan_c1p010.in"))
        cm_, cp2 = _input_cell(tm), _input_cell(tp)
        chk("c 두 점 입력 — c × 0.99 · × 1.01 · a · b 그대로 · 좌표 = 끝 구조의 z 만 같은 비 (분율 그대로) · 이완 줄 그대로 · 새 prefix",
            abs(cm_[2][2] - 0.99 * cg[2][2]) < 1e-9 and abs(cp2[2][2] - 1.01 * cg[2][2]) < 1e-9 and cm_[:2] == cg[:2]
            and all(abs(p[0] - q_[0]) < 1e-9 and abs(p[1] - q_[1]) < 1e-9 and abs(p[2] - 0.99 * q_[2]) < 1e-9
                    for (_, p), q_ in zip(_input_rows(tm), pF))
            and "    calculation = 'relax'" in tm and "    nstep       = 200" in tm and "tstress" not in tm
            and "    prefix      = '01_cscan_c0p990'" in tm and mc["stress"]["correction_J_m2"] > 0.01
            and [s["c_scale"] for s in mc["states"]] == [0.99, 1.01])
        # 판독 — E(x) = E0 + k [(x − x0)² − x0²] (E(0) = 입계 이완 끝 E 로 고정 — 입계 출력 · stress 고리를 안 바꾼다) · 세 점이라 정확히 지난다
        kq = 2.0

        def e_of(x, x0):
            return Egf + kq * ((x - x0) ** 2 - x0 ** 2)

        cs_cells = {"01_cscan_c0p990": cm_, "02_cscan_c1p010": cp2}
        cs_inits = {"01_cscan_c0p990": [p for _, p in _input_rows(tm)], "02_cscan_c1p010": [p for _, p in _input_rows(tp)]}
        def put_cs(x0, bad_r1=False, flat=None):
            for tg_, xx in (("01_cscan_c0p990", -0.01), ("02_cscan_c1p010", 0.01)):
                ex = e_of(xx, x0) if flat is None else flat
                put(cs, tg_, _fake_relax_out(els, [(ex + 0.001, 0.02, 0.0), (ex, 0.01, 0.0)], final_pos=pF, mid_pos=pF,
                                             stress=False, cell=cs_cells[tg_], init_pos=cs_inits[tg_], bfgs=not bad_r1, input_name=tg_ + ".in"))
        put_cs(0.004)
        r = r4(cscan=cs)
        g4 = r["gates"]["R4_pressure"]
        Em = e_of(0.004, 0.004)
        chk("c 두 점 판독 — 2 차 최저 x0 = 0.004 · E_min 되찾음 · 보정 뒤 W = [E(열림 끝) − E_min]/A · R4 통과 'c 두 점 보정' · 보정 전 W 도 남음",
            g4["pass"] is True and g4["state"] == "c 두 점 보정" and abs(g4["cscan"]["x_min"] - 0.004) < 1e-5
            and abs(g4["cscan"]["E_min_Ry"] - Em) < 1e-7 and abs(r["W_sep_relax_cscan_J_m2"] - _jm2(Eof, Em, A)) < 1e-5
            and abs(r["W_sep_relax_J_m2"] - 0.35) < 1e-6 and abs(g4["cscan"]["c_min_A"] - 30.0 * 1.004) < 1e-3
            and r["W_sep_relax_cscan_J_m2"] > r["W_sep_relax_J_m2"])
        put_cs(0.02)
        r = r4(cscan=cs)
        chk("c 두 점 — 최저가 c ± 1 % 밖 (x0 0.02) → 외삽 · 못 본 게이트 · 값은 적는다", r["gates"]["R4_pressure"]["pass"] is None
            and r["gates"]["R4_pressure"]["state"].startswith("외삽") and r["W_sep_relax_cscan_J_m2"] is not None
            and "R4_pressure" in r["unseen_gates"])
        put_cs(-0.02)
        r = r4(cscan=cs)
        chk("c 두 점 — 최저가 c × 0.99 아래 (x0 −0.02 · 음수 쪽) → 외삽 · 못 본 게이트", r["gates"]["R4_pressure"]["pass"] is None
            and r["gates"]["R4_pressure"]["state"].startswith("외삽") and abs(r["gates"]["R4_pressure"]["cscan"]["x_min"] + 0.02) < 1e-5)
        put_cs(0.0, flat=Egf - 1e-4)
        r = r4(cscan=cs)
        chk("음성 c 두 점 — 곡률 ≤ 0 (가운데가 높다) → R4 걸림 · 보정 W 없음", r["gates"]["R4_pressure"]["pass"] is False
            and r["gates"]["R4_pressure"]["state"].startswith("곡률") and r["W_sep_relax_cscan_J_m2"] is None)
        for tg_, xx in (("01_cscan_c0p990", -0.01), ("02_cscan_c1p010", 0.01)):
            put(cs, tg_, _fake_relax_out(els, [(e_of(xx, 0.004) + 0.001, 0.02, 0.0), (e_of(xx, 0.004), (0.02, 0.02, 0.0), 0.0)], final_pos=pF,
                                         mid_pos=pF, stress=False, cell=cs_cells[tg_], init_pos=cs_inits[tg_], input_name=tg_ + ".in"))
        r = r4(cscan=cs)
        chk("c 두 점 점의 끝 힘 (0.02, 0.02, 0) — 크기 0.028 · 성분 0.02 → R2 성분 기준 통과 · 보정 그대로", r["gates"]["R4_pressure"]["pass"] is True
            and all(p_["R2"] for p_ in r["gates"]["R4_pressure"]["cscan"]["points"]))
        for tg_, xx in (("01_cscan_c0p990", -0.01), ("02_cscan_c1p010", 0.01)):
            put(cs, tg_, _fake_relax_out(els, [(e_of(xx, 0.004) + 0.001, 0.02, 0.0), (e_of(xx, 0.004), (0.05, 0.0, 0.0), 0.0)], final_pos=pF,
                                         mid_pos=pF, stress=False, cell=cs_cells[tg_], init_pos=cs_inits[tg_], input_name=tg_ + ".in"))
        r = r4(cscan=cs)
        chk("음성 c 두 점 점의 끝 힘 성분 0.05 > 0.026 → R2 못 넘음 → 그 점 안 씀 → R4 걸림 · 보정 W 없음", r["gates"]["R4_pressure"]["pass"] is False
            and not any(p_["R2"] for p_ in r["gates"]["R4_pressure"]["cscan"]["points"]) and r["W_sep_relax_cscan_J_m2"] is None)
        # P0-2 c-scan: 마지막 스텝 힘 블록 원자 1줄 누락 → 앞 스텝 힘 폴백 금지 · R4 걸림
        put_cs(0.004)
        cs_o1 = rd(os.path.join(cs, "01_cscan_c0p990.out"))
        cs_a, cs_b = cs_o1.rsplit("Forces acting on atoms", 1)
        cs_b = re.sub(r"(?m)^\s*atom\s+2\s+type[^\n]*force =[^\n]*", "", cs_b, count=1)
        put(cs, "01_cscan_c0p990", cs_a + "Forces acting on atoms" + cs_b)
        r_csf = r4(cscan=cs)
        chk("음성 P0-2 c 두 점 마지막 스텝 힘 블록 원자 누락 → 앞 스텝 폴백 금지 · R2 False · R4 걸림",
            r_csf["gates"]["R4_pressure"]["pass"] is False and r_csf["gates"]["R4_pressure"]["cscan"]["points"][0]["R2"] is False
            and r_csf["W_sep_relax_cscan_J_m2"] is None)
        # P0-3 c-scan: c−/c+ 출력 파일 교환 → 셀 높이/부피 불일치로 R4 걸림
        put_cs(0.004)
        om_, op_ = rd(os.path.join(cs, "01_cscan_c0p990.out")), rd(os.path.join(cs, "02_cscan_c1p010.out"))
        put(cs, "01_cscan_c0p990", op_)
        put(cs, "02_cscan_c1p010", om_)
        r_sw = r4(cscan=cs)
        chk("음성 P0-3 c−/c+ 출력 교환 → cell_ok False · R4 걸림 · 보정 W 없음",
            r_sw["gates"]["R4_pressure"]["pass"] is False and r_sw["W_sep_relax_cscan_J_m2"] is None
            and not any(p_["cell_ok"] for p_ in r_sw["gates"]["R4_pressure"]["cscan"]["points"]))
        # P0-3 c-scan: stress 출력 sha 불일치 (c-scan 생성 원본 stress 출력과 다름) → R4 걸림
        put_cs(0.004)
        sx_orig = rd(os.path.join(sx, "01_stress_scf.out"))
        put(sx, "01_stress_scf", sx_orig + " ")
        r_ss = r4(cscan=cs)
        put(sx, "01_stress_scf", sx_orig)
        chk("음성 P0-3 c-scan 생성 원본 stress 출력 sha256 불일치 → R4 걸림 · 보정 W 없음",
            r_ss["gates"]["R4_pressure"]["pass"] is False and "stress out_sha256" in r_ss["gates"]["R4_pressure"]["cscan"]["note"]
            and r_ss["W_sep_relax_cscan_J_m2"] is None)
        # FI P0-3: c-scan 최종 좌표 누락 · PS₄ 결합 파손 · 같은 구조 가지 이탈(큰 변위) → 모두 R4 걸림 · 보정 W 없음
        put_cs(0.004)
        cs_m_orig = rd(os.path.join(cs, "01_cscan_c0p990.out"))
        cs_nofin = re.sub(r"Begin final coordinates.*?End final coordinates", "", cs_m_orig, count=1, flags=re.S)
        put(cs, "01_cscan_c0p990", cs_nofin)
        r_cs_nf = r4(cscan=cs)
        chk("음성 FI P0-3 c-scan 최종 좌표 블록 누락 → branch_ok False · R4 걸림 · 보정 W 없음",
            r_cs_nf["gates"]["R4_pressure"]["pass"] is False
            and r_cs_nf["gates"]["R4_pressure"]["cscan"]["points"][0]["branch_ok"] is False
            and r_cs_nf["W_sep_relax_cscan_J_m2"] is None)
        pF_bad_s = [list(x) for x in pF]
        si_idx = els.index("S")
        pF_bad_s[si_idx] = [0.1, 0.1, 0.1]
        put(cs, "01_cscan_c0p990", _fake_relax_out(els, [(e_of(-0.01, 0.004) + 0.001, 0.02, 0.0), (e_of(-0.01, 0.004), 0.01, 0.0)],
                                                   final_pos=pF_bad_s, mid_pos=pF_bad_s, stress=False, cell=cm_, init_pos=cs_inits["01_cscan_c0p990"], input_name="01_cscan_c0p990.in"))
        r_cs_ps4 = r4(cscan=cs)
        chk("음성 FI P0-3 c-scan S 원자 이동(PS₄ 파손) → ps4_ok False · branch_ok False · R4 걸림 · 보정 W 없음",
            r_cs_ps4["gates"]["R4_pressure"]["pass"] is False
            and r_cs_ps4["gates"]["R4_pressure"]["cscan"]["points"][0]["branch"]["ps4_ok"] is False
            and r_cs_ps4["W_sep_relax_cscan_J_m2"] is None)
        pF_shift_li = [list(x) for x in pF]
        li_idx = els.index("Li")
        pF_shift_li[li_idx][0] += 2.0
        put(cs, "01_cscan_c0p990", _fake_relax_out(els, [(e_of(-0.01, 0.004) + 0.001, 0.02, 0.0), (e_of(-0.01, 0.004), 0.01, 0.0)],
                                                   final_pos=pF_shift_li, mid_pos=pF_shift_li, stress=False, cell=cm_, init_pos=cs_inits["01_cscan_c0p990"], input_name="01_cscan_c0p990.in"))
        r_cs_br = r4(cscan=cs)
        chk("음성 FI P0-3 c-scan PS₄ 유지해도 Li 2.0 Å 이탈(다른 구조 가지) → branch_ok False · R4 걸림",
            r_cs_br["gates"]["R4_pressure"]["pass"] is False
            and r_cs_br["gates"]["R4_pressure"]["cscan"]["points"][0]["branch"]["ps4_ok"] is True
            and r_cs_br["gates"]["R4_pressure"]["cscan"]["points"][0]["branch_ok"] is False
            and r_cs_br["W_sep_relax_cscan_J_m2"] is None)
        # FL P1-6: c-scan 초기 Li 2 Å 이동(끝 구조 유지) · 초기 좌표 블록 누락 · c-scan 비정본 PP 거부
        cs_init_bad = [list(x) for x in cs_inits["01_cscan_c0p990"]]
        cs_init_bad[li_idx][0] += 2.0
        put(cs, "01_cscan_c0p990", _fake_relax_out(els, [(e_of(-0.01, 0.004) + 0.001, 0.02, 0.0), (e_of(-0.01, 0.004), 0.01, 0.0)],
                                                   final_pos=pF, mid_pos=pF, stress=False, cell=cm_, init_pos=cs_init_bad, input_name="01_cscan_c0p990.in"))
        r_cs_wi = r4(cscan=cs)
        chk("음성 FL P1-6 c-scan 초기 Li 2 Å 이동(끝 구조 유지) → init_sites_ok False · branch_ok False · R4 걸림",
            r_cs_wi["gates"]["R4_pressure"]["pass"] is False
            and r_cs_wi["gates"]["R4_pressure"]["cscan"]["points"][0]["branch"]["init_sites_ok"] is False
            and r_cs_wi["gates"]["R4_pressure"]["cscan"]["points"][0]["branch_ok"] is False
            and r_cs_wi["dem_input"]["eligible"] is False)
        put(cs, "01_cscan_c0p990", _fake_relax_out(els, [(e_of(-0.01, 0.004) + 0.001, 0.02, 0.0), (e_of(-0.01, 0.004), 0.01, 0.0)],
                                                   final_pos=pF, mid_pos=pF, stress=False, cell=cm_, init_pos=None, input_name="01_cscan_c0p990.in"))
        r_cs_ni = r4(cscan=cs)
        chk("음성 FL P1-6 c-scan 초기 좌표 블록 누락 → fail-closed · init_sites_ok False · R4 걸림",
            r_cs_ni["gates"]["R4_pressure"]["pass"] is False
            and r_cs_ni["gates"]["R4_pressure"]["cscan"]["points"][0]["branch"]["init_sites_ok"] is False)
        put(cs, "01_cscan_c0p990", cs_m_orig)
        pp_cs_p = os.path.join(cs, "PSEUDO_SHA256")
        pp_cs_orig = rd(pp_cs_p)
        open(pp_cs_p, "w", encoding="utf-8").write("b" * 64 + "  Li.UPF\n")
        _stamp_test_receipt(cs, "01_cscan_c0p990")
        _stamp_test_receipt(cs, "02_cscan_c1p010")
        r_cs_pp = r4(cscan=cs)
        open(pp_cs_p, "w", encoding="utf-8").write(pp_cs_orig)
        _stamp_test_receipt(cs, "01_cscan_c0p990")
        _stamp_test_receipt(cs, "02_cscan_c1p010")
        chk("음성 FL P1-5 c-scan 비정본 PSEUDO_SHA256 + 영수증 재발급 → R4 걸림 · dem_input=no",
            r_cs_pp["gates"]["R4_pressure"]["pass"] is False and r_cs_pp["dem_input"]["eligible"] is False)
        # FI P0-3 단위 대조: PS₄ 배위수(4)·변위(≤0.8 Å)·RMSD(≤0.4 Å)는 유지되나 결합 대상 S가 바뀐 경우 → P–S 그래프 토폴로지 불일치 거부
        gcell = [[12.0, 0.0, 0.0], [0.0, 12.0, 0.0], [0.0, 0.0, 24.0]]
        g_ref = [("P", [6.0, 6.0, 12.0]), ("S", [8.0, 6.0, 12.0]), ("S", [6.0, 8.0, 12.0]),
                 ("S", [6.0, 6.0, 14.0]), ("S", [4.0, 6.0, 12.0]), ("S", [6.0, 6.0, 9.15]),
                 ("Li", [1.0, 1.0, 4.0]), ("Li", [1.0, 1.0, 20.0]), ("Cl", [9.0, 9.0, 6.0]), ("Cl", [9.0, 9.0, 18.0])]
        g_swp = [("P", [6.0, 6.0, 12.0]), ("S", [8.0, 6.0, 12.0]), ("S", [6.0, 8.0, 12.0]),
                 ("S", [6.0, 6.0, 14.70]), ("S", [4.0, 6.0, 12.0]), ("S", [6.0, 6.0, 9.75]),
                 ("Li", [1.0, 1.0, 4.0]), ("Li", [1.0, 1.0, 20.0]), ("Cl", [9.0, 9.0, 6.0]), ("Cl", [9.0, 9.0, 18.0])]
        g_in = write_relax_input("01_g", gcell, g_ref, 0.0, [1, 1, 1])
        g_out = _fake_relax_out([e for e, _ in g_swp], [(-10.0, 0.05, 0.0), (-10.0, 0.01, 0.0)], final_pos=[p for _, p in g_swp], mid_pos=[p for _, p in g_swp], stress=False, cell=gcell, init_pos=[p for _, p in g_ref])
        b_swp = _cscan_branch_check(g_out, g_in, gcell, 1.0, ref_gb=(gcell, g_ref))
        chk("음성 FI P0-3 PS₄ 배위수(4)·변위(≤0.8 Å)·RMSD(≤0.4 Å) 유지해도 P–S 결합 그래프 변경 → branch_ok False 거부",
            b_swp["ps4_ok"] is True and b_swp["max_disp_A"] <= CSCAN_BRANCH_MAX_DISP_A and b_swp["rmsd_A"] <= CSCAN_BRANCH_RMSD_A
            and b_swp["ps_graph_preserved"] is False and b_swp["pass"] is False)
        for dfe in (-0.002, 5e-6):
            put_cs(0.004)
            put(cs, "02_cscan_c1p010", _fake_relax_out(els, [(e_of(0.01, 0.004) + 0.001, 0.02, 0.0), (e_of(0.01, 0.004), 0.01, 0.0)], final_pos=pF,
                                                       mid_pos=pF, stress=False, cell=cp2, init_pos=cs_inits["02_cscan_c1p010"], final_e=e_of(0.01, 0.004) + dfe, input_name="02_cscan_c1p010.in"))
            r = r4(cscan=cs)
            chk(f"음성 c 두 점 한 점의 'Final energy' − 마지막 SCF = {dfe:g} Ry (|차| > 1e-6) → 그 점 안 씀 → R4 걸림 · 보정 W 없음",
                r["gates"]["R4_pressure"]["pass"] is False and r["gates"]["R4_pressure"]["cscan"]["points"][1]["E_final_line"] is False
                and r["W_sep_relax_cscan_J_m2"] is None)
        put_cs(0.004, bad_r1=True)
        r = r4(cscan=cs)
        chk("음성 c 두 점 한 점이 R1 못 넘음 → R4 걸림 · 값 없음", r["gates"]["R4_pressure"]["pass"] is False and r["W_sep_relax_cscan_J_m2"] is None
            and "c 두 점" in r["gates"]["R4_pressure"]["cscan"]["note"])
        put_cs(0.004)
        chk("음성 c 두 점 자리에 stress 폴더 → R4 걸림", r4(cscan=sx)["gates"]["R4_pressure"]["pass"] is False)
        # ── 개정 6 (B 결정 4 · 9) + P0-1 통합 DEM 전달 판정 (필수 게이트 전부 통과 시에만 정확히 한 열 yes · 외삽/미결/걸림은 전부 no) ──
        open(os.path.join(fin3, R0_GATE_FILE), "w").write(f"NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험 · {R0_FILL_MARK} r0_probe.txt sha256 0123456789ab\n")
        def _sum_map(rp_):
            sp_ = os.path.join(T, "r4_sum.csv")
            ok_ = write_relax_summary_csv(rp_, sp_)
            return ok_, ({x["quantity"]: x for x in csv.DictReader(open(sp_, encoding="ascii"))} if ok_ else {})
        put_cs(0.004)
        rc_ok = r4(cscan=cs)
        ok_s, sm_c = _sum_map(rc_ok)
        chk("개정 6 B4 — R4 표지 + c 두 점 범위 내 통과 (필수 게이트 전부 통과) → dem_input yes = W_sep_relax_cscan 하나 · W_sep_relax 는 no",
            ok_s and rc_ok["dem_input"]["eligible"] is True and rc_ok["dem_input"]["quantities"] == ["W_sep_relax_cscan"]
            and rc_ok["definitions"]["W_sep_relax_cscan"]["dem_input"] == "yes"
            and rc_ok["definitions"]["W_sep_relax"]["dem_input"] == "no"
            and [q for q, x in sm_c.items() if x["dem_input"] == "yes"] == ["W_sep_relax_cscan"]
            and sm_c["W_sep_relax_cscan"]["value"] != "" and sm_c["W_sep_relax"]["value"] != "")
        rc_no = r4(cscan=None)
        ok_s2, sm_no = _sum_map(rc_no)
        chk("음성 P0-1 B4 — R4 표지 + c 두 점 없음 → 모든 열 dem_input=no · R4 못 본 게이트",
            ok_s2 and rc_no["dem_input"]["eligible"] is False and rc_no["dem_input"]["quantities"] == []
            and [q for q, x in sm_no.items() if x["dem_input"] == "yes"] == []
            and sm_no["W_sep_relax_cscan"]["value"] == "" and "R4_pressure" in rc_no["unseen_gates"])
        put_cs(0.02)
        rc_ex = r4(cscan=cs)
        ok_s3, sm_ex = _sum_map(rc_ex)
        chk("음성 P0-1 B4 — R4 표지 + c 두 점 외삽 (±1 % 밖) → 모든 열 dem_input=no · R4 못 본 게이트",
            ok_s3 and rc_ex["dem_input"]["eligible"] is False and rc_ex["dem_input"]["quantities"] == []
            and [q for q, x in sm_ex.items() if x["dem_input"] == "yes"] == []
            and "R4_pressure" in rc_ex["unseen_gates"])
        # 경계 x = +1% 정확히 (E0=Egf, E(+h)=Egf-0.0002, E(-h)=Egf+0.0006 → x_min = +0.01 ± 1e-13)
        eg8 = round(Egf, 8)
        put(cs, "01_cscan_c0p990", _fake_relax_out(els, [(eg8 + 0.007, 0.02, 0.0), (eg8 + 0.006, 0.01, 0.0)], final_pos=pF, mid_pos=pF, stress=False, cell=cm_, init_pos=cs_inits["01_cscan_c0p990"], input_name="01_cscan_c0p990.in"))
        put(cs, "02_cscan_c1p010", _fake_relax_out(els, [(eg8 - 0.001, 0.02, 0.0), (eg8 - 0.002, 0.01, 0.0)], final_pos=pF, mid_pos=pF, stress=False, cell=cp2, init_pos=cs_inits["02_cscan_c1p010"], input_name="02_cscan_c1p010.in"))
        rc_edge = r4(cscan=cs)
        ok_se, sm_ed = _sum_map(rc_edge)
        chk("음성 P0-1 B4 — c 두 점 최저가 경계 x=+1 % (strictly inside 아님) → 외삽 · 모든 열 dem_input=no",
            ok_se and abs(rc_edge["gates"]["R4_pressure"]["cscan"]["x_min"] - 0.01) < 1e-10
            and rc_edge["gates"]["R4_pressure"]["pass"] is None and rc_edge["dem_input"]["eligible"] is False
            and [q for q, x in sm_ed.items() if x["dem_input"] == "yes"] == [])
        put_cs(0.004, bad_r1=True)
        rc_bd = r4(cscan=cs)
        ok_s4, sm_bd = _sum_map(rc_bd)
        chk("음성 P0-1 B4 — R4 표지 + c 두 점 R1 실패 → 모든 열 dem_input=no · R4 걸림",
            ok_s4 and rc_bd["dem_input"]["eligible"] is False and rc_bd["dem_input"]["quantities"] == []
            and [q for q, x in sm_bd.items() if x["dem_input"] == "yes"] == []
            and sm_bd["W_sep_relax_cscan"]["value"] == "" and "R4_pressure" in rc_bd["verdict"])
        rc_ns = r4(stress=None, cscan=None)
        ok_ns, sm_ns = _sum_map(rc_ns)
        chk("음성 P0-1 stress_dir 생략 (R4 stress 없음) → 모든 열 dem_input=no",
            ok_ns and rc_ns["dem_input"]["eligible"] is False and rc_ns["dem_input"]["quantities"] == []
            and [q for q, x in sm_ns.items() if x["dem_input"] == "yes"] == [])
        put(sx, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, 2.0)], bfgs=False, cell=cg, init_pos=pF, input_name="01_stress_scf.in"))
        rc_pass = r4(cscan=None)
        ok_s5, sm_p = _sum_map(rc_pass)
        chk("개정 6 B4 대조 — R4 통과 (≤ 0.01 · 모든 게이트 통과) → dem_input yes = W_sep_relax 하나 · W_sep_relax_cscan 은 no",
            ok_s5 and rc_pass["gates"]["R4_pressure"]["state"] == "통과" and rc_pass["dem_input"]["eligible"] is True
            and rc_pass["dem_input"]["quantities"] == ["W_sep_relax"]
            and [q for q, x in sm_p.items() if x["dem_input"] == "yes"] == ["W_sep_relax"])
        os.remove(os.path.join(fin3, R0_GATE_FILE))
        rc_nor0 = r4(cscan=None)
        ok_nr0, sm_nr0 = _sum_map(rc_nor0)
        chk("음성 P0-1 R0 기록 없음 (미결) → 모든 열 dem_input=no",
            ok_nr0 and rc_nor0["dem_input"]["eligible"] is False and [q for q, x in sm_nr0.items() if x["dem_input"] == "yes"] == [])
        open(os.path.join(fin3, R0_GATE_FILE), "w").write(f"NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험 · {R0_FILL_MARK} r0_probe.txt sha256 0123456789ab\n")
        # P0-1: R0..R5 통과해도 미결 게이트(setting_check=None)가 있으면 DEM 전달 불가 (unseen 차단)
        mf_keep = rd(os.path.join(fin3, "manifest.json"))
        ms_u = json.loads(mf_keep); ms_u["ref_wad_xie_J_m2"] = None
        jdump(os.path.join(fin3, "manifest.json"), ms_u); reseal(fin3, "manifest.json")
        rc_uns = r4(cscan=None)
        ok_u, sm_u = _sum_map(rc_uns)
        open(os.path.join(fin3, "manifest.json"), "w").write(mf_keep); reseal(fin3, "manifest.json")
        chk("음성 P0-1 미결 게이트 (setting_check=None · R0..R5 통과) → 모든 열 dem_input=no",
            ok_u and "setting_check" in rc_uns["unseen_gates"] and rc_uns["dem_input"]["eligible"] is False
            and [q for q, x in sm_u.items() if x["dem_input"] == "yes"] == [])
        put(sx, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, 20.0)], bfgs=False, cell=cg, init_pos=pF, input_name="01_stress_scf.in"))
        put_cs(0.004)
        stale_d = os.path.join(T, "stale_relax_out")
        os.makedirs(stale_d, exist_ok=True)
        open(os.path.join(stale_d, "99_old.in"), "w").write("stale\n")
        msg_st = raises(lambda: prepare_relax(src, "syn", stale_d, "시험", "시험", rigid_deltas=(8.0, 10.0)))
        chk("음성 개정 6 B9 — prepare --relax 비어 있지 않은 폴더 (옛 99_old.in) → 거부 · 옛 파일 유지 · manifest 안 씀",
            msg_st is not None and "비어 있지 않은 폴더" in msg_st
            and rd(os.path.join(stale_d, "99_old.in")) == "stale\n"
            and not os.path.exists(os.path.join(stale_d, "manifest.json")))
        # ── FO R4 회귀 시험 (P1-2 c-scan 입출력 동시 이동 · P1-4 강체 d10→d08 복사 · P0-2 승계 부모 검증 · P2 공용 장부 빈 객체) ──
        # FO P1-2: c-scan 01_cscan_c0p990 입출력 동시 +1.25 Å 이동 재봉인 + 새 영수증 → 거부
        put_cs(0.004)
        c1_in_p, c1_out_p, c1_rcp_p = os.path.join(cs, "01_cscan_c0p990.in"), os.path.join(cs, "01_cscan_c0p990.out"), os.path.join(cs, "01_cscan_c0p990.receipt")
        c1_sums_p = os.path.join(cs, "SHA256SUMS")
        c1_in0, c1_out0, c1_rcp0, c1_sums0 = rd(c1_in_p), rd(c1_out_p), rd(c1_rcp_p), rd(c1_sums_p)
        c1_rows = [(e_, list(p_)) for e_, p_ in _input_rows(c1_in0)]
        c1_rows[0][1][0] += 1.25
        open(c1_in_p, "w", encoding="utf-8").write(_replace_positions(c1_in0, c1_rows))
        open(c1_sums_p, "w", encoding="utf-8").write(c1_sums0.replace(sha256_text(c1_in0), _sha_file(c1_in_p)))
        put(cs, "01_cscan_c0p990", _fake_relax_out(els, [(e_of(-0.01, 0.004) + 0.001, 0.02, 0.0), (e_of(-0.01, 0.004), 0.01, 0.0)],
                                                   final_pos=pF, mid_pos=pF, stress=False, cell=_input_cell(c1_in0),
                                                   init_pos=[p_ for _, p_ in c1_rows], input_name="01_cscan_c0p990.in"))
        r_cs_moved = r4(cscan=cs)
        open(c1_in_p, "w", encoding="utf-8").write(c1_in0)
        open(c1_sums_p, "w", encoding="utf-8").write(c1_sums0)
        open(c1_out_p, "w", encoding="utf-8").write(c1_out0)
        open(c1_rcp_p, "w", encoding="utf-8").write(c1_rcp0)
        chk("음성 FO P1-2 c-scan 입출력 동시 이동 재봉인 + 새 영수증 → 부모 c축 변형 불일치 · init_sites_ok False · R4 걸림 · dem_input=no",
            r_cs_moved["gates"]["R4_pressure"]["pass"] is False
            and r_cs_moved["gates"]["R4_pressure"]["cscan"]["points"][0]["branch"]["init_sites_ok"] is False
            and r_cs_moved["dem_input"]["eligible"] is False)
        # FO P1-4: 강체 d10 출력을 d08 에 복사(원본 / 이름만 변경) + 새 영수증 → G2 및 output_geom 걸림 · dem_input=no
        sx_20_keep = rd(os.path.join(sx, "01_stress_scf.out"))
        put(sx, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, -1.0)], bfgs=False, cell=cg, init_pos=pF, input_name="01_stress_scf.in"))
        d08_p, d10_p = os.path.join(fin3, "01_rigid_d08p00.out"), os.path.join(fin3, "02_rigid_d10p00.out")
        d08_orig, d10_txt = rd(d08_p), rd(d10_p)
        for nm_rg, fake_d08 in (("d10 그대로 복사", d10_txt), ("d10 이름만 d08 로 변경", d10_txt.replace("02_rigid_d10p00", "01_rigid_d08p00"))):
            put(fin3, "01_rigid_d08p00", fake_d08)
            r_rg_dup = r4(cscan=None)
            chk(f"음성 FO P1-4 강체 {nm_rg} + 새 영수증 → output_geom · G2 걸림 · dem_input=no",
                r_rg_dup["gates"]["output_geom_01_rigid_d08p00"]["pass"] is False
                and r_rg_dup["gates"]["G2_plateau"]["pass"] is False and r_rg_dup["dem_input"]["eligible"] is False)
        put(fin3, "01_rigid_d08p00", d08_orig)
        put(sx, "01_stress_scf", sx_20_keep)
        # FO P0-2: 재시도 승계 단계에 해시만 있는 legacy_proof 또는 타 잡 402148 FAILED 증명 → 거부
        rr_car = os.path.join(T, "rr_car_fo")
        fin_car = os.path.join(T, "fin_car_fo")
        prepare_relax(src, "010_0.25", fin_car, "시험", "시험", ref_wad=0.28)
        _seal_r0_5(fin_car, 3, "16.94")
        put(fin_car, "01_gb_relax", gb_ok(input_name="01_gb_relax.in"), receipt=False)
        put(fin_car, "02_open_relax", op_ok(bfgs=False, maxstep=True, input_name="02_open_relax.in"), receipt=False)
        open(os.path.join(fin_car, "done.txt"), "w").write("RC=4 WALL_S=10\n")
        open(os.path.join(fin_car, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
        open(os.path.join(fin_car, "STOPPED.txt"), "w").write("STOP 02_open_relax rc=4\n")
        open(os.path.join(fin_car, "chain.log"), "w").write("[2026-12-01 00:00:00] 시작 01_gb_relax (gpumem 줄 0)\n"
                                                            "[2026-12-01 00:00:01] 끝 01_gb_relax (relax)\n"
                                                            "[2026-12-01 00:00:02] 시작 02_open_relax (gpumem 줄 1)\n"
                                                            "[2026-12-01 00:00:03] 멈춤 02_open_relax rc=4\n")
        _stamp_test_postcheck(fin_car, "02_open_relax", rc=4)
        prepare_rerun(fin_car, "02_open_relax", rr_car)
        _seal_r0_5(rr_car, 3, "16.94")
        put(rr_car, "02_open_relax_r1", op_ok(input_name="02_open_relax_r1.in"))
        open(os.path.join(rr_car, "done.txt"), "w").write("RC=0 WALL_S=10\n")
        open(os.path.join(rr_car, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
        sx_car = os.path.join(T, "sx_car_fo")
        prepare_stress(rr_car, sx_car)
        put(sx_car, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, -1.0)], bfgs=False, cell=cg, init_pos=pF, input_name="01_stress_scf.in"))
        open(os.path.join(sx_car, "done.txt"), "w").write("RC=0 WALL_S=10\n")
        lp_car = os.path.join(T, "lp_car_fo.json")
        car_hashes = {"01_gb_relax": _sha_file(os.path.join(fin_car, "01_gb_relax.out"))}
        for nm_c, payload_c in (
            ("해시만 기재", {"carried_outputs_sha256": car_hashes}),
            ("타 잡 402148 FAILED", {"carried_outputs_sha256": car_hashes, "job_id": "402148", "sacct_state": "FAILED", "sacct_exit_code": "7:0"}),
        ):
            jdump(lp_car, payload_c)
            r_cb = read_relax(rr_car, stress_dir=sx_car, legacy_proof=lp_car)
            chk(f"음성 FO P0-2 재시도 승계 ({nm_c}) → runner_status 걸림 · dem_input=no",
                r_cb["gates"]["runner_status"]["pass"] is False and r_cb["dem_input"]["eligible"] is False)
        # FO P2: 공용 재시도 장부 JSON 이 '{}' 또는 '{"stress":{}}' 이면 필수 키 누락 거부
        ldg_p = _stage2_ledger_path()
        ldg_orig = rd(ldg_p) if os.path.exists(ldg_p) else None
        for nm_lg, body_lg in (("빈 객체 {}", "{}"), ("reruns 누락", '{"stress":{}}'), ("stress 누락", '{"reruns":{}}')):
            open(ldg_p, "w", encoding="utf-8").write(body_lg)
            msg_lg = raises(lambda: _read_stage2_ledger())
            chk(f"음성 FO P2 공용 장부 {nm_lg} → ValueError 거부 (빈 장부 승격 금지)", msg_lg is not None and "필수 키" in msg_lg)
        if ldg_orig is not None:
            open(ldg_p, "w", encoding="utf-8").write(ldg_orig)
        elif os.path.exists(ldg_p):
            os.remove(ldg_p)
        # ── 열린 이완만 다시 돌린 폴더 (입계 이완은 옮겨 옴) — 꼬리표 · 원 폴더 기록 (PSEUDO_SHA256 · settings) · 옮겨 온 입계 이완 sha256 ──
        put(fin3, "03_gb_relax", gb_ok())
        fin4 = os.path.join(T, "fin4")
        prepare_relax(src, "syn_fin4", fin4, "시험", "시험", rigid_deltas=(8.0, 10.0), ref_wad=0.40)
        _seal_r0_5(fin4, 3, "16.94")
        pz = rd(os.path.join(fin4, "PSEUDO_SHA256")) + "# 시험 — 원 폴더 기록 (도구 상수와 다름)\n"
        open(os.path.join(fin4, "PSEUDO_SHA256"), "w").write(pz)
        put(fin4, "01_rigid_d08p00", scf_out(fin4, "01_rigid_d08p00", E8))
        put(fin4, "02_rigid_d10p00", scf_out(fin4, "02_rigid_d10p00", Eo0))
        put(fin4, "03_gb_relax", gb_ok(ram="18.65 GB"))
        put(fin4, "04_open_relax", op_ok(bfgs=False, maxstep=True), receipt=False)
        open(os.path.join(fin4, "done.txt"), "w").write("RC=4 WALL_S=1\n")
        open(os.path.join(fin4, "STOPPED.txt"), "w").write("STOP 04_open_relax rc=4\n")
        open(os.path.join(fin4, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
        _stamp_test_postcheck(fin4, "04_open_relax", rc=4)
        rr4 = os.path.join(T, "rr4")
        m4 = prepare_rerun(fin4, "04_open_relax", rr4)
        chk("다시 돌리기 (열린 이완) — 대조 쌍 꼬리표 → 04_open_relax_r1 · 기준 δ 10 강체 그대로 · 앞 셋 옮겨 옴 · 대칭 점검 없는 폴더라 qe_symmetry 안 붙음 · "
            "PSEUDO_SHA256 = 원 폴더 것 (도구 상수 아님)",
            m4["control"]["pairs"][0]["tag"] == "04_open_relax_r1" and m4["control"]["pairs"][0]["ref_tag"] == "02_rigid_d10p00"
            and [(s["tag"], s.get("run")) for s in m4["states"]] == [("01_rigid_d08p00", "carried"), ("02_rigid_d10p00", "carried"),
                                                                       ("03_gb_relax", "carried"), ("04_open_relax_r1", "here")]
            and "qe_symmetry" not in m4["states"][3] and m4["symmetry_check"] is None
            and rd(os.path.join(rr4, "PSEUDO_SHA256")) == pz and pz != _pseudo_text())
        put(rr4, "04_open_relax_r1", op_ok(input_name="04_open_relax_r1.in"))
        open(os.path.join(rr4, "done.txt"), "w").write("RC=0 WALL_S=1\n")
        sx4 = os.path.join(T, "sx4")
        ms4 = prepare_stress(rr4, sx4)
        chk("stress — 다시 돌리기 폴더의 옮겨 온 입계 이완 (sha256 맞음) 에서 · 입력 = 원 폴더에서 낸 stress 입력 · PSEUDO_SHA256 · settings 는 원 폴더 것",
            rd(os.path.join(sx4, "01_stress_scf.in")) == rd(os.path.join(sx, "01_stress_scf.in"))
            and ms4["source"]["gb_in"] == os.path.join("fin4", "03_gb_relax.in") and rd(os.path.join(sx4, "PSEUDO_SHA256")) == pz
            and all(ms4["settings"].get(k_) == v_ for k_, v_ in m4["settings"].items()) and "rerun" in ms4["settings"] and "stress" in ms4["settings"])
        put(sx4, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, 20.0)], bfgs=False, cell=cg, init_pos=pF, input_name="01_stress_scf.in"))
        open(os.path.join(sx4, "done.txt"), "w").write("RC=0 WALL_S=1\n")
        cs4 = os.path.join(T, "cs4")
        prepare_cscan(rr4, sx4, cs4)
        chk("c 두 점 — 다시 돌리기 폴더에서 · PSEUDO_SHA256 = 원 폴더 것", rd(os.path.join(cs4, "PSEUDO_SHA256")) == pz)
        keep4 = rd(os.path.join(fin4, "03_gb_relax.out"))
        open(os.path.join(fin4, "03_gb_relax.out"), "a").write(" ")
        msg = raises(lambda: prepare_stress(rr4, os.path.join(T, "neg_sx4")))
        open(os.path.join(fin4, "03_gb_relax.out"), "w").write(keep4)
        chk("음성 stress — 옮겨 온 입계 이완 출력이 바뀜 (sha256) → 거부 · 폴더 안 씀", msg is not None and "옮겨 온 입계 이완" in msg
            and not os.path.exists(os.path.join(T, "neg_sx4")))
        for nm, fn, out in (("다시 돌리기에 stress 폴더", lambda o: prepare_rerun(sx4, "01_stress_scf", o), "neg_m1"),
                            ("stress 에 stress 폴더", lambda o: prepare_stress(sx4, o), "neg_m2")):
            msg = raises(lambda: fn(os.path.join(T, out)))
            chk(f"음성 {nm} (mode stress) → '이완 폴더가 아니다' · 폴더 안 씀", msg is not None and "이완 폴더가 아니다" in msg
                and not os.path.exists(os.path.join(T, out)))
        # δ 10 강체 (대조 기준 · W^rigid · G2 의 점) 를 다시 돌림 — 그 꼬리표를 가리키는 곳이 다 새 꼬리표로
        fin5 = os.path.join(T, "fin5")
        prepare_relax(src, "syn_fin5", fin5, "시험", "시험", rigid_deltas=(8.0, 10.0), ref_wad=0.40)
        _seal_r0_5(fin5, 3, "16.94")
        put(fin5, "01_rigid_d08p00", scf_out(fin5, "01_rigid_d08p00", E8))
        put(fin5, "02_rigid_d10p00", scf_out(fin5, "02_rigid_d10p00", Eo0, last_conv=False), receipt=False)
        open(os.path.join(fin5, "done.txt"), "w").write("RC=4 WALL_S=1\n")
        open(os.path.join(fin5, "STOPPED.txt"), "w").write("STOP 02_rigid_d10p00 rc=4\n")
        open(os.path.join(fin5, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
        m5 = prepare_rerun(fin5, "02_rigid_d10p00", os.path.join(T, "rr5"))
        chk("다시 돌리기 (δ 10 강체) — 대조 쌍 기준 · W^rigid δ 10 · G2 꼬리표 → 02_rigid_d10p00_r1 · 대조 쌍 상대 (열린 이완) 그대로 · δ 8 옮겨 옴",
            m5["control"]["pairs"][0]["ref_tag"] == "02_rigid_d10p00_r1" and m5["control"]["pairs"][0]["tag"] == "04_open_relax"
            and m5["w_rigid"]["delta10_tag"] == "02_rigid_d10p00_r1" and m5["w_rigid"]["delta0_tag"] == "03_gb_relax"
            and m5["g2"]["tags"] == ["01_rigid_d08p00", "02_rigid_d10p00_r1"] and m5["states"][0]["run"] == "carried")
        # 입계 이완 입력에 tprnfor 줄이 없다 (tstress 를 넣을 자리 없음) — stress 입력 자기 대조가 거부
        fin6 = os.path.join(T, "fin6")
        prepare_relax(src, "syn_fin6", fin6, "시험", "시험", rigid_deltas=(8.0, 10.0), ref_wad=0.40)
        put(fin6, "01_rigid_d08p00", scf_out(fin6, "01_rigid_d08p00", E8))
        put(fin6, "02_rigid_d10p00", scf_out(fin6, "02_rigid_d10p00", Eo0))
        put(fin6, "03_gb_relax", gb_ok(ram="18.64 GB"))
        put(fin6, "04_open_relax", op_ok())
        open(os.path.join(fin6, "done.txt"), "w").write("RC=0 WALL_S=1\n")
        gi6 = rd(os.path.join(fin6, "03_gb_relax.in"))
        open(os.path.join(fin6, "03_gb_relax.in"), "w").write(gi6.replace("    tprnfor     = .true.\n", ""))
        reseal(fin6, "03_gb_relax.in")
        msg = raises(lambda: prepare_stress(fin6, os.path.join(T, "neg_sx6")))
        chk("음성 stress — 입계 이완 입력에 tprnfor 줄 없음 → tstress 없는 stress 입력을 안 쓴다 (자기 대조 거부) · 폴더 안 씀",
            "tprnfor" in gi6 and msg is not None and "stress 입력이" in msg and not os.path.exists(os.path.join(T, "neg_sx6")))
        # 입계 이완 셀이 c ∥ z · a · b 면내가 아니다 (geometry 는 cos 1e-6 · a_z · b_z 1e-6 Å 까지 받는다) — c 두 점은 z 로만 늘이므로 거부 ·
        # 성분마다 따로 · 음수로 (|x| 를 본다)
        for k7, (i7, j7, v7) in enumerate(((2, 0, -0.01), (2, 1, -0.01), (0, 2, -5e-7), (1, 2, -5e-7))):
            fin7 = os.path.join(T, f"fin7_{k7}")
            shutil.copytree(fin3, fin7)
            ct = [list(v) for v in cg]
            ct[i7][j7] = v7
            gi7 = rd(os.path.join(fin7, "03_gb_relax.in"))
            c_old, c_new = ("  " + "  ".join(f"{x:.10f}" for x in v) for v in (cg[i7], ct[i7]))
            open(os.path.join(fin7, "03_gb_relax.in"), "w").write(gi7.replace(c_old, c_new))
            reseal(fin7, "03_gb_relax.in")
            put(fin7, "03_gb_relax", gb_ok(cell=ct))
            sx7 = os.path.join(T, f"sx7_{k7}")
            prepare_stress(fin7, sx7)
            put(sx7, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, 20.0)], bfgs=False, cell=ct, init_pos=pF, input_name="01_stress_scf.in"))
            open(os.path.join(sx7, "done.txt"), "w").write("RC=0 WALL_S=1\n")
            msg = raises(lambda: prepare_cscan(fin7, sx7, os.path.join(T, "neg_cs7")))
            chk(f"음성 c 두 점 — 입계 이완 셀 {'abc'[i7]}_{'xyz'[j7]} = {v7:g} Å (c ∥ z · a · b 면내 아님) → 거부 (z 로만 늘인다) · 폴더 안 씀",
                gi7.count(c_old) == 1 and msg is not None and "c ∥ z" in msg and not os.path.exists(os.path.join(T, "neg_cs7")))
        # 자기 대조가 실제로 막는지 — 꼬리표 붙이기 (_retag) 가 다른 줄까지 바꾸는 결함을 꾸민다 (시험 동안만 바꿔 끼우고 되돌린다)
        real_retag = globals()["_retag"]
        globals()["_retag"] = lambda t_, tag_: (real_retag(t_, tag_).replace("    ecutwfc     = ", "    ecutwfc      = ", 1) if tag_ != "01_stress_scf" else real_retag(t_, tag_))
        try:
            msg_r = raises(lambda: prepare_rerun(fin_neg, "03_gb_relax", os.path.join(T, "neg_self_rr")))
            msg_c = raises(lambda: prepare_cscan(fin3, sx, os.path.join(T, "neg_self_cs")))
        finally:
            globals()["_retag"] = real_retag
        chk("음성 자기 대조 — 다시 돌리기 · c 두 점 입력이 바꿀 줄 밖 (ecutwfc 줄) 에서 원 입력과 다르면 거부 · 폴더 안 씀",
            "    ecutwfc     = " in g_in and msg_r is not None and "다시 돌리기 입력이" in msg_r and msg_c is not None and "c 두 점 입력이" in msg_c
            and not os.path.exists(os.path.join(T, "neg_self_rr")) and not os.path.exists(os.path.join(T, "neg_self_cs")))
        # ── R0.txt 채우기 (r0-fill) — 짝 평균 대칭 폴더 (111 꼴 · 축소) · 탐침 폴더 가짜 ──
        mf = [[16.0, 0.0, 0.0], [14.0, 8.0, 0.0], [0.0, 0.0, 30.0]]
        motif = [("Li", [1.0, 2.0, 2.0]), ("Li", [5.0, 6.0, 27.0])] + ps4((3.0, 4.0, 15.0)) + [("Cl", [6.0, 2.0, 20.0])]
        srcf = os.path.join(T, "full.json")
        jdump(srcf, struct(motif + [(el, [r_[0] + 8.0, r_[1], r_[2]]) for el, r_ in motif], mf))
        ind = os.path.join(T, "r0in")
        mr0 = prepare_relax(srcf, "full", ind, "시험", "시험", reduce="a2", rigid_deltas=(8.0, 10.0))
        chk("짝 평균 대칭 폴더 manifest — 상태마다 QE 대칭 기대 (짓기 = 반 이동은 격자 → No symmetry found) · symmetry_check",
            mr0["symmetry_check"] is not None and all(s["qe_symmetry"]["n_ops"] == 1 for s in mr0["states"])
            and set(mr0["symmetry_check"]["expected"].values()) == {"No symmetry found"} and "격자" in mr0["symmetry_check"]["intended"]
            and "qe_symmetry" not in json.load(open(os.path.join(fin, "manifest.json")))["states"][0] and mf_["symmetry_check"] is None)
        tags0 = [s["tag"] for s in mr0["states"]]

        def mkprobe(d, ngpu=3, sym=None, lim="23", drop=None, dup=None, final=True, per="20.36", ngpu_step=None,
                    step_ov=None, basis_tail="다 통과"):
            if os.path.exists(d):
                shutil.rmtree(d)
            os.makedirs(d)
            for f in os.listdir(ind):
                if f.endswith(".in") or f in ("SHA256SUMS", "manifest.json", "R0.txt"):
                    shutil.copy(os.path.join(ind, f), d)
            L = []
            for t in tags0:
                if t == drop:
                    continue
                s_ = (sym or {}).get(t, "No symmetry found")
                ov = (step_ov or {}).get(t, {})
                est_ = ov.get("EST_GB", "18.66")
                smi_ = ov.get("SMI_MAX_MIB", "2000")
                it_ = ov.get("ITER", "2")
                r0_ = ov.get("R0_GB", "20.36")
                res_ = ov.get("RESULT", "통과")
                end_ = ov.get("END", "시간끝")
                err_ = f" ERR={ov['ERR']}" if ov.get("ERR") else ""
                ln = (f"STEP={t} NGPU={ngpu_step or ngpu} EST_GB={est_} TOTAL_GB=55.98 SMI_MAX_MIB={smi_} ITER={it_} R0_GB={r0_} LIMIT_GB={lim} "
                      f"RESULT={res_} END={end_} WALL_S=361{err_} SYM={s_}")
                L += [ln] * (2 if t == dup else 1)
            if final:
                L.append(f"NGPU={ngpu} PER_CARD_GB={per} BASIS=탐침 잡 42 — 장마다 max(E_pw + 1.7, 실측 최대 + 1.1) GB · {len(tags0)} 단계 중 최대 · "
                         f"{basis_tail} (θ 개정 1 B R0)")
            open(os.path.join(d, "r0_probe.txt"), "w").write("\n".join(L) + "\n")
            open(os.path.join(d, "done.txt"), "w").write("RC=0 WALL_S=1500\n")
        pb = os.path.join(T, "probe")
        mkprobe(pb)
        s0 = snap(ind)
        rep0 = r0_fill(pb, ind, 3)
        r0n = rd(os.path.join(ind, "R0.txt"))
        line3 = [ln for ln in r0n.split("\n") if ln.startswith("NGPU=3 ")][0]
        chk("r0-fill 양성 — NGPU=3 줄 = 탐침 끝 줄 + r0-fill 표지 (r0_probe sha256) · 다른 줄 그대로 · 입력 · manifest 그대로 · 봉인 다시 맞음",
            line3.startswith("NGPU=3 PER_CARD_GB=20.36 BASIS=탐침 잡 42") and " · r0-fill: r0_probe.txt sha256 " in line3   # 글자 그대로 — gb_relax_mutations.FILL_MARK 와 맞물린다
            and [ln for ln in r0n.split("\n") if not ln.startswith("NGPU=3 ")] == [ln for ln in s0["R0.txt"].decode().split("\n") if not ln.startswith("NGPU=3 ")]
            and all(snap(ind)[f] == s0[f] for f in s0 if f not in ("R0.txt", "SHA256SUMS")) and _check_sums(ind)["pass"]
            and rep0["per_card_GB"] == "20.36" and [x["found"] for x in rep0["symmetry"]] == [1] * 4)
        mm_ = re.fullmatch(r"NGPU=[0-9]+ PER_CARD_GB=([0-9]+(\.[0-9]+)?|none)( .*)?", line3)
        chk("r0-fill 줄을 실행기 sed 꼴이 읽는다 (PER_CARD_GB 20.36 · BASIS 뒤 글)", mm_ is not None and mm_.group(1) == "20.36")
        sums0 = _sums(ind)
        mkprobe(pb, ngpu=4, per="none", step_ov={tags0[0]: {"RESULT": "멈춤", "END": "rc=1", "ERR": "있음"}}, basis_tail="못읽음 · 멈춤")
        r0_fill(pb, ind, 4)
        r0n2 = rd(os.path.join(ind, "R0.txt"))
        chk("r0-fill — 다른 장 수 (4 · 끝 줄 none) 도 그 줄만 · 앞서 채운 3 줄 그대로 · none 도 옮긴다 (실행기가 거부)",
            line3 in r0n2 and re.search(r"^NGPU=4 PER_CARD_GB=none BASIS=탐침", r0n2, re.M) is not None and _check_sums(ind)["pass"]
            and {f: h for f, h in _sums(ind).items() if f != "R0.txt"} == {f: h for f, h in sums0.items() if f != "R0.txt"})
        mkprobe(pb)
        s1_ = snap(ind)
        def rewrite(path, fn):   # 읽은 뒤 쓴다 (open(…, "w") 가 먼저 비우지 않게)
            new = fn(rd(path))
            open(path, "w").write(new)
        psum = os.path.join(pb, "SHA256SUMS")
        negs = [("탐침 .in sha256 줄 다름", lambda: rewrite(psum, lambda t_: t_.replace(_sums(pb)[tags0[0] + ".in"], "0" * 64)), 3, "sha256"),
                ("탐침에 .in 하나 빠짐", lambda: rewrite(psum, lambda t_: "\n".join(ln for ln in t_.split("\n") if not ln.endswith(tags0[0] + ".in"))),
                 3, "sha256"),
                ("탐침 폴더 .in 이 그 봉인과 다름", lambda: open(os.path.join(pb, tags0[1] + ".in"), "a").write(" "), 3, "봉인과 다르다"),
                ("끝 줄 없음 (잘린 탐침)", lambda: mkprobe(pb, final=False), 3, "끝 줄"),
                ("끝 줄 NGPU 3 ≠ --ngpu 4", lambda: None, 4, "≠ --ngpu"),
                ("단계 줄 NGPU 2 ≠ 끝 줄 3", lambda: mkprobe(pb, ngpu_step=2), 3, "NGPU ≠"),
                ("단계 하나 빠짐", lambda: mkprobe(pb, drop=tags0[2]), 3, "빠졌거나"),
                ("단계 겹침", lambda: mkprobe(pb, dup=tags0[2]), 3, "빠졌거나"),
                ("단계 문턱 24 ≠ R0.txt 23", lambda: mkprobe(pb, lim="24"), 3, "LIMIT_GB"),
                ("SYM 못 읽음 (—)", lambda: mkprobe(pb, sym={tags0[3]: "—"}), 3, "대칭 연산 수를 못 읽는다 — 멈추고 묻는다"),
                ("SYM 2 Sym. Ops. (짓기 1)", lambda: mkprobe(pb, sym={tags0[2]: "2 Sym. Ops., with inversion, found"}), 3, "멈추고 묻는다"),
                ("장 수 5", lambda: None, 5, "1–4"),
                ("탐침 폴더에 SHA256SUMS 없음", lambda: os.remove(psum), 3, "SHA256SUMS 없음"),
                ("r0_probe.txt 없음", lambda: os.remove(os.path.join(pb, "r0_probe.txt")), 3, "r0_probe.txt 없음"),
                ("P0-4 STEP RESULT=넘음 (25.78) + footer 19.00 위조", lambda: mkprobe(pb, per="19.00", step_ov={tags0[0]: {"EST_GB": "24.08", "SMI_MAX_MIB": "22628", "R0_GB": "25.78", "RESULT": "넘음"}}), 3, "단계 최댓값"),
                ("P0-4 STEP R0_GB 계산식 불일치 (EST 24.08 인데 R0 19.00)", lambda: mkprobe(pb, per="20.36", step_ov={tags0[0]: {"EST_GB": "24.08", "SMI_MAX_MIB": "2000", "R0_GB": "19.00", "RESULT": "통과"}}), 3, "계산값"),
                ("P0-4 STEP R0_GB=25.78 > 23 인데 RESULT=통과", lambda: mkprobe(pb, per="25.78", step_ov={tags0[0]: {"EST_GB": "24.08", "SMI_MAX_MIB": "22628", "R0_GB": "25.78", "RESULT": "통과"}}), 3, "문턱 판정"),
                ("P0-4 STEP ITER=0 (SCF 진척 없음)", lambda: mkprobe(pb, step_ov={tags0[0]: {"ITER": "0"}}), 3, "SCF ITER=0"),
                ("P0-4 STEP SMI_MAX_MIB=0 (GPU 실측 표본 없음)", lambda: mkprobe(pb, step_ov={tags0[0]: {"SMI_MAX_MIB": "0"}}), 3, "SMI_MAX_MIB=0"),
                ("P0-4 STEP ERR=있음 인데 RESULT=통과", lambda: mkprobe(pb, step_ov={tags0[0]: {"ERR": "있음"}}), 3, "ERR=있음"),
                ("P0-4 STEP END=rc=1 인데 RESULT=통과", lambda: mkprobe(pb, step_ov={tags0[0]: {"END": "rc=1"}}), 3, "END=rc=1"),
                ("P0-4 STEP 멈춤 있는데 footer 숫자 20.36", lambda: mkprobe(pb, per="20.36", step_ov={tags0[0]: {"RESULT": "멈춤"}}), 3, "none 이어야"),
                ("P0-4 모든 STEP 수치인데 footer none", lambda: mkprobe(pb, per="none"), 3, "PER_CARD_GB=none"),
                ("P0-4 STEP 넘음 있는데 footer '다 통과'", lambda: mkprobe(pb, per="25.78", step_ov={tags0[0]: {"EST_GB": "24.08", "SMI_MAX_MIB": "22628", "R0_GB": "25.78", "RESULT": "넘음"}}, basis_tail="다 통과"), 3, "끝 줄이 통과")]
        for nm, mk, ng, want in negs:
            mkprobe(pb)
            mk()
            msg = raises(lambda: r0_fill(pb, ind, ng))
            chk(f"음성 r0-fill — {nm} → 거부 · 입력 폴더 그대로", msg is not None and want in msg and snap(ind) == s1_)
        man_s = json.load(open(os.path.join(ind, "manifest.json"), encoding="utf-8"))
        del man_s["states"][1]["qe_symmetry"]
        r0_s, sums_s = rd(os.path.join(ind, "R0.txt")), rd(os.path.join(ind, "SHA256SUMS"))
        r0_line = [ln for ln in sums_s.split("\n") if ln.endswith("  R0.txt")][0]
        for nm, f_, txt, refile, want in (
                ("R0.txt 에 LIMIT_GB 줄 없음 (봉인은 맞춤)", "R0.txt", r0_s.replace("LIMIT_GB=23\n", ""), "R0.txt", "LIMIT_GB 가 없다"),
                ("SHA256SUMS 에 R0.txt 줄 없음 (봉인 밖 R0)", "SHA256SUMS", sums_s.replace(r0_line + "\n", ""), None, "R0.txt"),
                ("SHA256SUMS 에 R0.txt 줄 둘", "SHA256SUMS", sums_s.rstrip("\n") + "\n" + r0_line + "\n", None, "R0.txt"),
                ("짝 평균 대칭 폴더 manifest 의 한 상태에 qe_symmetry 없음 (봉인은 맞춤)", "manifest.json",
                 json.dumps(man_s, ensure_ascii=False), "manifest.json", "대칭 기대값")):
            keep_f = rd(os.path.join(ind, f_))
            open(os.path.join(ind, f_), "w").write(txt)
            if refile:
                reseal(ind, refile)
            sn = snap(ind)
            mkprobe(pb)
            msg = raises(lambda: r0_fill(pb, ind, 3))
            chk(f"음성 r0-fill — {nm} → 거부 · 입력 폴더 그대로", msg is not None and want in msg and snap(ind) == sn)
            open(os.path.join(ind, f_), "w").write(keep_f)
            open(os.path.join(ind, "SHA256SUMS"), "w").write(sums_s)
        chk("r0-fill 음성 묶음 뒤 — 입력 폴더가 처음과 같다", snap(ind) == s1_)
        mkprobe(pb)
        open(os.path.join(ind, tags0[0] + ".in"), "a").write(" ")
        msg = raises(lambda: r0_fill(pb, ind, 3))
        chk("음성 r0-fill — 입력 폴더 봉인 불일치 → 거부", msg is not None and "봉인" in msg)
        open(os.path.join(ind, tags0[0] + ".in"), "w").write(s1_[tags0[0] + ".in"].decode())
        man0 = json.load(open(os.path.join(ind, "manifest.json"), encoding="utf-8"))
        man0["states"][2]["qe_symmetry"]["n_ops"] = 2   # 짓기에 대칭이 있다고 꾸미고 봉인을 다시 (시험용)
        jdump(os.path.join(ind, "manifest.json"), man0)
        reseal(ind, "manifest.json")
        s2_ = snap(ind)
        msg = raises(lambda: r0_fill(pb, ind, 3))
        chk("음성 r0-fill — 짓기 대칭 2 개인데 QE 'No symmetry found' → '멈추고 묻는다' · 그대로 (개정 5 ⑧)",
            msg is not None and "QE 가 대칭을 못 찾았다" in msg and "멈추고 묻는다" in msg and snap(ind) == s2_)
        mkprobe(pb, sym={tags0[2]: "2 Sym. Ops. (no inversion) found"})
        chk("r0-fill — 짓기 2 개 · QE 2 개 → 채운다", r0_fill(pb, ind, 3)["symmetry"][2]["found"] == 2)
        lines_dup = rd(os.path.join(ind, "R0.txt")) + "NGPU=1 PER_CARD_GB=none BASIS=겹침\n"
        open(os.path.join(ind, "R0.txt"), "w").write(lines_dup)
        reseal(ind, "R0.txt")
        mkprobe(pb, ngpu=1, sym={tags0[2]: "2 Sym. Ops. (no inversion) found"})
        chk("음성 r0-fill — R0.txt 에 NGPU=1 줄이 둘 → 거부", "2 개" in (raises(lambda: r0_fill(pb, ind, 1)) or ""))
        mkp2 = os.path.join(T, "probe_x")
        shutil.copytree(pb, mkp2)
        mkprobe(pb, sym={t: "—" for t in tags0})
        xin = os.path.join(T, "x0")   # 대칭 점검 없는 폴더 (축소 없음) — SYM 줄은 안 본다
        for f in os.listdir(pb):
            if f.endswith(".in") or f == "SHA256SUMS":
                os.remove(os.path.join(pb, f))
        for f in os.listdir(xin):
            if f.endswith(".in") or f == "SHA256SUMS":
                shutil.copy(os.path.join(xin, f), pb)
        open(os.path.join(pb, "r0_probe.txt"), "w").write("\n".join(
            f"STEP={s['tag']} NGPU=2 EST_GB=1.00 TOTAL_GB=2.00 SMI_MAX_MIB=900 ITER=2 R0_GB=2.70 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=5 SYM=—"
            for s in mx["states"]) + "\nNGPU=2 PER_CARD_GB=2.70 BASIS=탐침 잡 7 — 다 통과\n")
        chk("r0-fill — 대칭 점검 없는 폴더 (010 · 110 꼴) 는 SYM 줄을 안 본다 → 채운다", r0_fill(pb, xin, 2)["symmetry"] is None
            and "NGPU=2 PER_CARD_GB=2.70 BASIS=탐침 잡 7" in rd(os.path.join(xin, "R0.txt")))
        # ── 짝 평균 대칭 폴더의 다시 돌리기 — 다시 돌린 relax 의 대칭 기대는 이어 붙인 좌표로 다시 짓고 · expected 는 이 폴더에서 도는 상태만 ──
        fs = os.path.join(T, "fs")
        mfs = prepare_relax(srcf, "full", fs, "시험", "시험", reduce="a2", rigid_deltas=(8.0, 10.0))
        _seal_r0_5(fs, 3, "16.94")
        els_s, p_s, c_s = _input_geom(os.path.join(fs, "03_gb_relax.in"))
        pS = [[p[0] + 0.013, p[1] - 0.007, p[2] + 0.004 * (k_ % 3)] for k_, p in enumerate(p_s)]
        for t_, e_ in (("01_rigid_d08p00", -500.0), ("02_rigid_d10p00", -499.9)):
            put(fs, t_, _fake_relax_out(els_s, [(e_, 0.001, 0.0)], bfgs=False, stress=False, cell=_input_geom(os.path.join(fs, t_ + ".in"))[2]))
        put(fs, "03_gb_relax", _fake_relax_out(els_s, [(-500.1, 0.08, 0.0), (-500.11, 0.03, 0.0), (-500.12, 0.03, 0.0)], mid_pos=pS, bfgs=False,
                                               maxstep=True, stress=False, cell=c_s, init_pos=p_s, input_name="03_gb_relax.in"), receipt=False)
        open(os.path.join(fs, "done.txt"), "w").write("RC=4 WALL_S=1\n")
        open(os.path.join(fs, "STOPPED.txt"), "w").write("STOP 03_gb_relax rc=4\n")
        open(os.path.join(fs, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
        _stamp_test_postcheck(fs, "03_gb_relax", rc=4)
        mrs = prepare_rerun(fs, "03_gb_relax", os.path.join(T, "rrs"))
        trs = rd(os.path.join(T, "rrs", "03_gb_relax_r1.in"))
        chk("짝 평균 대칭 폴더 다시 돌리기 — 03_gb_relax_r1 의 qe_symmetry = 이어 붙인 좌표로 다시 지은 값 (원 값 아님) · "
            "symmetry_check.expected = 이 폴더에서 도는 상태만 (옮겨 온 강체 점 빠짐)",
            mrs["states"][2]["qe_symmetry"] == qe_symmetry(_input_cell(trs), _input_rows(trs))
            and mrs["states"][2]["qe_symmetry"] != mfs["states"][2]["qe_symmetry"]
            and sorted(mrs["symmetry_check"]["expected"]) == ["03_gb_relax_r1", "04_open_relax"]
            and mrs["states"][0]["run"] == "carried" and "qe_symmetry" in mrs["states"][0])
        # ── CLI — r0-fill · prepare --rerun · --stress · read --relax --stress_dir ──
        argv0 = sys.argv
        try:
            def cli(args):
                sys.argv = ["gb_rigid_separation.py"] + args
                code = 0
                with contextlib.redirect_stdout(io.StringIO()) as so, contextlib.redirect_stderr(io.StringIO()) as se:
                    try:
                        main()
                    except SystemExit as e_:
                        code = e_.code
                return code, so.getvalue(), se.getvalue()
            mkprobe(mkp2, ngpu=2)
            code, so, se = cli(["r0-fill", "--probe", mkp2, "--dir", ind, "--ngpu", "3"])
            chk("CLI r0-fill — 끝 줄 NGPU 2 대 --ngpu 3 → 끝 코드 2 · '멈춤'", code == 2 and "멈춤" in se and "≠ --ngpu" in se)
            mkprobe(mkp2, ngpu=2, sym={tags0[2]: "2 Sym. Ops. (no inversion) found"})
            code, so, se = cli(["r0-fill", "--probe", mkp2, "--dir", ind, "--ngpu", "2"])
            chk("CLI r0-fill --ngpu 2 — 탐침 NGPU=2 끝 줄을 그 장 수 줄에 (양성 · 끝 코드 0 · JSON)", code == 0 and json.loads(so)["ngpu"] == 2
                and re.search(r"^NGPU=2 PER_CARD_GB=20.36 BASIS=탐침 잡 42", rd(os.path.join(ind, "R0.txt")), re.M) is not None)
            code, so, se = cli(["r0-fill", "--probe", mkp2, "--dir", ind])
            chk("CLI r0-fill — --ngpu 없음 → 인자 오류 (2)", code == 2)
            code, so, se = cli(["prepare", "--rerun", "--from", fin_cli, "--tag", "03_gb_relax", "--out", os.path.join(T, "cli_rr")])
            chk("CLI prepare --rerun — 폴더 · 다시 1/1 줄", code == 0 and "다시 돌리기 1/1" in so and os.path.exists(os.path.join(T, "cli_rr", "03_gb_relax_r1.in")))
            code2, so2, se2 = cli(["prepare", "--rerun", "--from", fin_cli, "--tag", "03_gb_relax", "--out", os.path.join(T, "cli_rr_sib")])
            chk("음성 CLI P1 같은 부모 두 번째 prepare --rerun (다른 빈 폴더) → rc 2 거부 · 폴더 안 씀",
                code2 == 2 and "두 번째" in se2 and not os.path.exists(os.path.join(T, "cli_rr_sib")))
            # FL P2-9: 공용 재시도 장부 깨진 JSON / 쓰기 불가 → fail-closed 발급 중단 (빈 장부 대체 금지)
            fin_cor = os.path.join(T, "fin_cor_copy")
            shutil.copytree(fin_cli, fin_cor)
            if os.path.exists(os.path.join(fin_cor, RERUN_LEDGER_FILE)):
                os.remove(os.path.join(fin_cor, RERUN_LEDGER_FILE))
            lg_p = _stage2_ledger_path()
            lg_orig = rd(lg_p) if os.path.exists(lg_p) else None
            open(lg_p, "w", encoding="utf-8").write("{")
            msg_c1 = raises(lambda: prepare_rerun(fin_cor, "03_gb_relax", os.path.join(T, "rr_corrupt_out")))
            msg_c2 = raises(lambda: prepare_stress(fin3, os.path.join(T, "sx_corrupt_out")))
            if lg_orig is not None:
                open(lg_p, "w", encoding="utf-8").write(lg_orig)
            else:
                os.remove(lg_p)
            chk("음성 FL P2-9 공용 재시도 장부 깨진 JSON → prepare_rerun · prepare_stress 모두 fail-closed 거부 · 폴더 안 씀",
                msg_c1 is not None and "손상" in msg_c1 and not os.path.exists(os.path.join(T, "rr_corrupt_out"))
                and msg_c2 is not None and "손상" in msg_c2 and not os.path.exists(os.path.join(T, "sx_corrupt_out")))
            bad_lg_dir = os.path.join(T, "ledger_is_dir")
            os.makedirs(bad_lg_dir, exist_ok=True)
            old_env_lg, old_sw_lg = os.environ.get("GB_RELAX_LEDGER"), os.environ.get(LEDGER_TEST_SWITCH)
            os.environ["GB_RELAX_LEDGER"] = bad_lg_dir
            os.environ[LEDGER_TEST_SWITCH] = "1"   # 12-17 리뷰 GM P2-g — 다른 장부 경로는 시험 스위치와 같이만
            try:
                msg_w = raises(lambda: _write_stage2_ledger({"reruns": {}, "stress": {}}))
            finally:
                if old_env_lg is None:
                    os.environ.pop("GB_RELAX_LEDGER", None)
                else:
                    os.environ["GB_RELAX_LEDGER"] = old_env_lg
                if old_sw_lg is None:
                    os.environ.pop(LEDGER_TEST_SWITCH, None)
                else:
                    os.environ[LEDGER_TEST_SWITCH] = old_sw_lg
            chk("음성 FL P2-9 공용 장부 쓰기 실패(OSError) → ValueError 발급 중단", msg_w is not None and "쓰기 실패" in msg_w)
            code, so, se = cli(["prepare", "--rerun", "--stress", "--from", fin, "--tag", "x", "--out", os.path.join(T, "cli_x")])
            chk("CLI prepare --rerun --stress 같이 → 인자 오류", code == 2 and not os.path.exists(os.path.join(T, "cli_x")))
            fin3_cli = os.path.join(T, "fin3_cli")
            prepare_relax(src, "syn_fin3_cli", fin3_cli, "시험", "시험", rigid_deltas=(8.0, 10.0), ref_wad=0.40)
            _seal_r0_5(fin3_cli, 3, "16.94")
            put(fin3_cli, "01_rigid_d08p00", scf_out(fin3_cli, "01_rigid_d08p00", E8))
            put(fin3_cli, "02_rigid_d10p00", scf_out(fin3_cli, "02_rigid_d10p00", Eo0))
            put(fin3_cli, "03_gb_relax", gb_ok(ram="18.63 GB"))
            put(fin3_cli, "04_open_relax", op_ok())
            open(os.path.join(fin3_cli, "done.txt"), "w").write("RC=0 WALL_S=10\n")
            open(os.path.join(fin3_cli, R0_GATE_FILE), "w").write(f"NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험 · {R0_FILL_MARK} r0_probe.txt sha256 0123456789ab\n")
            code, so, se = cli(["prepare", "--stress", "--from", fin3_cli, "--out", os.path.join(T, "cli_sx")])
            chk("CLI prepare --stress — stress 폴더", code == 0 and os.path.exists(os.path.join(T, "cli_sx", "01_stress_scf.in")))
            put(os.path.join(T, "cli_sx"), "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, -1.0)], bfgs=False, cell=cg, init_pos=pF, input_name="01_stress_scf.in"))
            open(os.path.join(T, "cli_sx", "done.txt"), "w").write("RC=0 WALL_S=10\n")
            jp = os.path.join(T, "cli.json")
            code, so, se = cli(["read", "--relax", "--dir", fin3_cli, "--stress_dir", os.path.join(T, "cli_sx"), "--json", jp])
            cj = json.load(open(jp, encoding="utf-8"))
            chk("CLI read --relax --stress_dir — R4 를 stress 폴더에서 읽는다 · JSON", code == 0 and cj["gates"]["R4_pressure"]["pass"] is True
                and abs(cj["R4_correction_J_m2"] - c1) < 1e-12 and cj["report_schema"] == RELAX_READ_SCHEMA)
            code, so, se = cli(["prepare", "--cscan", "--from", fin3, "--out", os.path.join(T, "cli_cs")])
            chk("CLI prepare --cscan — --stress_dir 없음 → 인자 오류", code == 2 and not os.path.exists(os.path.join(T, "cli_cs")))
            stale_cli_csv = os.path.join(T, "cli_stale.csv")
            open(stale_cli_csv, "w", encoding="ascii").write("old eligible\n")
            code_st, _, _ = cli(["read", "--relax", "--dir", sx, "--summary_csv", stale_cli_csv])
            chk("음성 CLI P0-1 read --relax 실패(ValueError) 시 기존 --summary_csv 제거 (잔존 금지)",
                code_st == 2 and not os.path.exists(stale_cli_csv))
            # ── FR R5 회귀 시험 (P0 마지막 SCF 수렴 · P1 끝좌표 빈줄뒤/마지막평가구조 · P1 stress/c-scan 전체 입력 대조 · P1 malformed manifest/carry 낡은 CSV/JSON 제거 · P1 first_scf_from/승계 부모 · P2 r0_probe 중복키/이중요약) ──
            # FR P0: 마지막 이온 단계 SCF 수렴 문구 누락 (에너지 앞/뒤 형식 모두) 거부 + 에너지 뒤 대조군 통과
            op_p_fr = os.path.join(fin3_cli, "04_open_relax.out")
            op_orig_fr = rd(op_p_fr)
            conv_ln_fr = "     convergence has been achieved in  14 iterations"
            last_c_fr = op_orig_fr.rindex(conv_ln_fr)
            op_lost_fr = op_orig_fr[:last_c_fr] + op_orig_fr[last_c_fr:].replace(conv_ln_fr, "", 1)
            op_ae_fr = op_orig_fr.replace(conv_ln_fr + "\n", "").replace("     Forces acting on atoms", conv_ln_fr + "\n     Forces acting on atoms")
            last_ae_fr = op_ae_fr.rindex(conv_ln_fr)
            op_ae_lost_fr = op_ae_fr[:last_ae_fr] + op_ae_fr[last_ae_fr:].replace(conv_ln_fr, "", 1)
            put(fin3_cli, "04_open_relax", op_lost_fr)
            r_fr_p0a = read_relax(fin3_cli, stress_dir=os.path.join(T, "cli_sx"))
            put(fin3_cli, "04_open_relax", op_ae_fr)
            r_fr_p0b = read_relax(fin3_cli, stress_dir=os.path.join(T, "cli_sx"))
            put(fin3_cli, "04_open_relax", op_ae_lost_fr)
            r_fr_p0c = read_relax(fin3_cli, stress_dir=os.path.join(T, "cli_sx"))
            put(fin3_cli, "04_open_relax", op_orig_fr)
            chk("FR P0 마지막 SCF 수렴 문구 누락(앞/뒤) 차단 · 에너지 뒤 수렴 대조군 통과",
                r_fr_p0a["states"]["04_open_relax"]["last_scf_converged"] is False
                and r_fr_p0a["gates"]["R1_converged_open"]["pass"] is False and r_fr_p0a["dem_input"]["eligible"] is False
                and r_fr_p0b["states"]["04_open_relax"]["last_scf_converged"] is True
                and r_fr_p0b["gates"]["R1_converged_open"]["pass"] is True and r_fr_p0b["dem_input"]["eligible"] is True
                and r_fr_p0c["states"]["04_open_relax"]["last_scf_converged"] is False
                and r_fr_p0c["gates"]["R1_converged_open"]["pass"] is False and r_fr_p0c["dem_input"]["eligible"] is False)
            # FR P1 끝 좌표: 빈 줄 뒤 여분 원자 행 거부 + 마지막 평가 SCF 좌표와 불일치 거부
            hd_fr, tl_fr = op_orig_fr.split("Begin final coordinates")
            a_fr, b_fr = hd_fr.rsplit("ATOMIC_POSITIONS (angstrom)\n", 1)
            first_fr, rest_fr = b_fr.split("\n", 1)
            el_fr, x_fr, y_fr, z_fr = first_fr.split()
            shifted_fr = f"{el_fr} {float(x_fr) + 1.25:.10f} {y_fr} {z_fr}"
            op_exb_txt = op_orig_fr.replace("End final coordinates", "\n" + shifted_fr + "\nEnd final coordinates")
            msg_exb_fr = raises(lambda: verified_carry(op_exb_txt, rd(os.path.join(fin3_cli, "04_open_relax.in")), final_only=True))
            put(fin3_cli, "04_open_relax", op_exb_txt)
            r_fr_exb = read_relax(fin3_cli, stress_dir=os.path.join(T, "cli_sx"))
            put(fin3_cli, "04_open_relax", a_fr + "ATOMIC_POSITIONS (angstrom)\n" + shifted_fr + "\n" + rest_fr + "Begin final coordinates" + tl_fr)
            r_fr_dif = read_relax(fin3_cli, stress_dir=os.path.join(T, "cli_sx"))
            put(fin3_cli, "04_open_relax", op_orig_fr)
            chk("FR P1 끝 좌표 빈 줄 뒤 여분 행 및 마지막 평가 SCF 구조 불일치 → output_geom_open 걸림 · dem_input=no",
                msg_exb_fr is not None and "빈 줄 뒤" in msg_exb_fr
                and r_fr_exb["gates"]["output_geom_open"]["pass"] is False and r_fr_exb["dem_input"]["eligible"] is False
                and r_fr_dif["gates"]["output_geom_open"]["pass"] is False and r_fr_dif["dem_input"]["eligible"] is False)
            # FR P1 stress / c-scan: ecutwfc 또는 K_POINTS 변경 후 재봉인 + 새 영수증 → R4 차단
            sx_cli_d = os.path.join(T, "cli_sx")
            sxi_p = os.path.join(sx_cli_d, "01_stress_scf.in")
            sxi_orig = rd(sxi_p)
            sxs_orig = rd(os.path.join(sx_cli_d, "SHA256SUMS"))
            for nm_sx, pat_sx, rep_sx in (
                ("ecutwfc", r"(?m)^(\s*ecutwfc\s*=\s*)[0-9.]+", r"\g<1>30"),
                ("K_POINTS", r"(?m)(K_POINTS[^\n]*\n)[ \t]*\d+[ \t]+\d+[ \t]+\d+[ \t]+0[ \t]+0[ \t]+0", r"\g<1>6 6 1 0 0 0"),
            ):
                sxi_mod, n_sx = re.subn(pat_sx, rep_sx, sxi_orig)
                open(sxi_p, "w", encoding="utf-8").write(sxi_mod)
                reseal(sx_cli_d, "01_stress_scf.in")
                _stamp_test_receipt(sx_cli_d, "01_stress_scf")
                r_sx_fr = read_relax(fin3_cli, stress_dir=sx_cli_d)
                open(sxi_p, "w", encoding="utf-8").write(sxi_orig)
                open(os.path.join(sx_cli_d, "SHA256SUMS"), "w", encoding="utf-8").write(sxs_orig)
                _stamp_test_receipt(sx_cli_d, "01_stress_scf")
                chk(f"FR P1 stress {nm_sx} 변조 재봉인 + 새 영수증 → R4 걸림 · dem_input=no",
                    n_sx == 1 and r_sx_fr["gates"]["R4_pressure"]["pass"] is False and r_sx_fr["dem_input"]["eligible"] is False)
            # FR P1 c-scan: ecutwfc 변조 재봉인 (manifest in_sha256 구/신 모두) → R4 차단
            put(sx, "01_stress_scf", _fake_relax_out(els, [(Egf, 0.01, 20.0)], bfgs=False, cell=cg, init_pos=pF, input_name="01_stress_scf.in"))
            put_cs(0.004)
            cs_i1 = os.path.join(cs, "01_cscan_c0p990.in")
            cs_m_p = os.path.join(cs, "manifest.json")
            cs_i1_o, cs_m_o, cs_s_o = rd(cs_i1), rd(cs_m_p), rd(os.path.join(cs, "SHA256SUMS"))
            cs_i1_mod, n_cs = re.subn(r"(?m)^(\s*ecutwfc\s*=\s*)[0-9.]+", r"\g<1>30", cs_i1_o)
            open(cs_i1, "w", encoding="utf-8").write(cs_i1_mod)
            reseal(cs, "01_cscan_c0p990.in")
            _stamp_test_receipt(cs, "01_cscan_c0p990")
            r_cs_fr1 = r4(cscan=cs)
            cm_fr = json.loads(cs_m_o)
            cm_fr["states"][0]["in_sha256"] = _sha_file(cs_i1)
            jdump(cs_m_p, cm_fr)
            reseal(cs, "manifest.json")
            r_cs_fr2 = r4(cscan=cs)
            open(cs_i1, "w", encoding="utf-8").write(cs_i1_o)
            open(cs_m_p, "w", encoding="utf-8").write(cs_m_o)
            open(os.path.join(cs, "SHA256SUMS"), "w", encoding="utf-8").write(cs_s_o)
            _stamp_test_receipt(cs, "01_cscan_c0p990")
            chk("FR P1 c-scan ecutwfc 변조 재봉인 (manifest 구/신 해시 모두) → R4 걸림 · dem_input=no",
                n_cs == 1 and r_cs_fr1["gates"]["R4_pressure"]["pass"] is False and r_cs_fr1["dem_input"]["eligible"] is False
                and r_cs_fr2["gates"]["R4_pressure"]["pass"] is False and r_cs_fr2["dem_input"]["eligible"] is False)
            # FR P1 stale CSV/JSON cleanup on malformed manifest (states=[] / gb only) & malformed carried_outputs_sha256
            st_j, st_c = os.path.join(T, "fr_stale.json"), os.path.join(T, "fr_stale.csv")
            code_ok_fr, _, _ = cli(["read", "--relax", "--dir", fin3_cli, "--stress_dir", sx_cli_d, "--json", st_j, "--summary_csv", st_c])
            chk("FR P1 사전 승인 JSON/CSV 발행 대조군", code_ok_fr == 0 and os.path.exists(st_j) and os.path.exists(st_c))
            mf_cli_p = os.path.join(fin3_cli, "manifest.json")
            mf_cli_o = rd(mf_cli_p)
            for nm_mf, bad_sts in (("states=[]", []), ("gb만 잔존", [json.loads(mf_cli_o)["states"][2]])):
                open(st_j, "w").write('{"dem_input":{"eligible":true}}\n')
                open(st_c, "w").write("W_sep_relax,0.3,J/m^2,x,off,yes\n")
                jdump(mf_cli_p, dict(json.loads(mf_cli_o), states=bad_sts))
                try:
                    read_relax(fin3_cli, stress_dir=sx_cli_d)
                    ok_ve_mf = False
                except ValueError:
                    ok_ve_mf = True
                except Exception:
                    ok_ve_mf = False
                code_b, _, _ = cli(["read", "--relax", "--dir", fin3_cli, "--stress_dir", sx_cli_d, "--json", st_j, "--summary_csv", st_c])
                open(mf_cli_p, "w", encoding="utf-8").write(mf_cli_o)
                chk(f"FR P1 기형 manifest ({nm_mf}) → ValueError·rc=2 무크래시 · 기존 JSON/CSV 동시 제거",
                    ok_ve_mf and code_b == 2 and not os.path.exists(st_j) and not os.path.exists(st_c))
            # FR P1 carried_outputs_sha256 비객체(['bad']) → AttributeError 없이 정상 거부 + legacy_double_start 차단
            ok_ds, _ = _verify_chain_log_steps([
                "[2026-12-01 00:00:00] 시작 01_gb_relax (gpumem 줄 0)",
                "[2026-12-01 00:00:00] 시작 01_gb_relax (gpumem 줄 0)",
                "[2026-12-01 00:00:01] 끝 01_gb_relax (relax)",
            ], ["01_gb_relax"])
            chk("FR P1 legacy chain.log 동일 단계 중복 시작(double start) 거부", ok_ds is False)
            jdump(lp_car, {"carried_outputs_sha256": ["bad"], "job_id": LEGACY_010_JOB_ID, "job_name": LEGACY_010_JOB_NAME,
                           "sacct_state": "FAILED", "sacct_exit_code": "4:0", "sacct_line": f"{LEGACY_010_JOB_ID}|{LEGACY_010_JOB_NAME}|FAILED|4:0"})
            try:
                # 12-17 리뷰 GM P2-e 뒤: fin_car 는 02 .postcheck 가 있는 현행 실행기 꼴 부모라 read_relax 는 손 증명 검증 전에 거부한다 —
                # 손 증명 검증 (비객체 carried_outputs_sha256 를 AttributeError 없이 거부) 은 그 함수를 바로 불러 본다
                ok_v_mal, why_v_mal = _verify_legacy_carried_step("01_gb_relax", fin_car, os.path.join(fin_car, "01_gb_relax.in"),
                                                                 os.path.join(fin_car, "01_gb_relax.out"), lp_car)
                r_mal_map = read_relax(rr_car, stress_dir=sx_car, legacy_proof=lp_car)
                ok_mal_map = (ok_v_mal is False and "carried_outputs_sha256" in (why_v_mal or "")
                              and r_mal_map["gates"]["runner_status"]["pass"] is False and r_mal_map["dem_input"]["eligible"] is False
                              and r_mal_map["gates"]["runner_status"]["receipts"].get("carried:01_gb_relax") == "legacy_hand_receipt")
            except Exception:
                ok_mal_map = False
            chk("FR P1 carried_outputs_sha256 비객체 배열 → AttributeError 없이 runner_status 걸림 · dem_input=no", ok_mal_map)
            # FR P1 영수증 승계 부모 기록 검사 (STOP 승계단계 / done 누락 / manifest 재봉인 / r0_probe.txt / 정상 대조군)
            _stamp_test_receipt(fin_car, "01_gb_relax")
            r_rcp_ok = read_relax(rr_car, stress_dir=sx_car)
            chk("FR P1 승계 영수증 대조군 (부모가 다른 단계 02 에서 정상 중단) → runner_status 통과",
                r_rcp_ok["gates"]["runner_status"]["pass"] is True and r_rcp_ok["gates"]["runner_status"]["receipts"]["carried:01_gb_relax"] == "ok")
            st_fc_p = os.path.join(fin_car, "STOPPED.txt")
            st_fc_o = rd(st_fc_p)
            open(st_fc_p, "w").write("STOP 01_gb_relax rc=4\n")
            r_rcp_st = read_relax(rr_car, stress_dir=sx_car)
            open(st_fc_p, "w").write(st_fc_o)
            dn_fc_p = os.path.join(fin_car, "done.txt")
            dn_fc_o = rd(dn_fc_p)
            os.remove(dn_fc_p)
            r_rcp_dn = read_relax(rr_car, stress_dir=sx_car)
            open(dn_fc_p, "w").write(dn_fc_o)
            pr_fc_p = os.path.join(fin_car, "r0_probe.txt")
            open(pr_fc_p, "w").write("probe\n")
            r_rcp_pr = read_relax(rr_car, stress_dir=sx_car)
            os.remove(pr_fc_p)
            mf_fc_p, sm_fc_p = os.path.join(fin_car, "manifest.json"), os.path.join(fin_car, "SHA256SUMS")
            mf_fc_o, sm_fc_o = rd(mf_fc_p), rd(sm_fc_p)
            jdump(mf_fc_p, dict(json.loads(mf_fc_o), name="different_parent"))
            reseal(fin_car, "manifest.json")
            r_rcp_rs = read_relax(rr_car, stress_dir=sx_car)
            open(mf_fc_p, "w").write(mf_fc_o)
            open(sm_fc_p, "w").write(sm_fc_o)
            os.remove(os.path.join(fin_car, "01_gb_relax.receipt"))
            chk("FR P1 승계 영수증 부모 이상 (STOP 승계단계 · done 누락 · r0_probe · manifest 재봉인) 전부 차단",
                all(x["gates"]["runner_status"]["pass"] is False and x["dem_input"]["eligible"] is False
                    for x in (r_rcp_st, r_rcp_dn, r_rcp_pr, r_rcp_rs)))
            # FR P1 first_scf_from (prepare_rerun 거부 + 기존 재시도 폴더 read_relax 독립 거부: 오염표지 · 잘못된 입력명 · 초기좌표 불일치)
            for nm_fs, mut_fs in (
                ("오염표지", lambda d_: open(os.path.join(d_, "03_gb_relax.tainted"), "w").write("TAINTED\n")),
                ("잘못된 입력명", lambda d_: open(os.path.join(d_, "03_gb_relax.out"), "w").write(
                    rd(os.path.join(d_, "03_gb_relax.out")).replace("Reading input from 03_gb_relax.in", "Reading input from unrelated.in"))),
                ("초기좌표 불일치", lambda d_: open(os.path.join(d_, "03_gb_relax.out"), "w").write(
                    _fake_relax_out(els, [(Eg0, 0.08, 0.0), (e0 - 0.0015, 0.03, 0.0)], mid_pos=pB, bfgs=False, maxstep=True, stress=False, cell=cg,
                                    init_pos=[[p0g[0][0] + 1.25, p0g[0][1], p0g[0][2]]] + [list(q_) for q_ in p0g[1:]], input_name="03_gb_relax.in"))),
            ):
                d_fs = os.path.join(T, "fr_fs_" + str(abs(hash(nm_fs)) % 10000))
                shutil.copytree(fin, d_fs)
                if os.path.exists(os.path.join(d_fs, RERUN_LEDGER_FILE)):
                    os.remove(os.path.join(d_fs, RERUN_LEDGER_FILE))
                mut_fs(d_fs)
                msg_fs = raises(lambda: prepare_rerun(d_fs, "03_gb_relax", os.path.join(T, "fr_fs_out_" + str(abs(hash(nm_fs)) % 10000))))
                chk(f"FR P1 prepare_rerun 부모 원출력 {nm_fs} → 발급 거부", msg_fs is not None)
            # read_relax 독립 검증: 기존 재시도 폴더 rr 의 부모 fin 에 .tainted 추가 또는 first_scf_from 원출력 입력명/초기좌표 변조 + 재해시 → read_relax 차단
            t_fin_fr = os.path.join(fin, "03_gb_relax.tainted")
            open(t_fin_fr, "w").write("TAINTED\n")
            r_fs_taint = read_relax(rr)
            os.remove(t_fin_fr)
            chk("FR P1 read_relax first_scf_from 부모 .tainted → first_scf_from 걸림 · G1 멈춤 · dem_input=no",
                r_fs_taint["gates"]["first_scf_from_03_gb_relax_r1"]["pass"] is False
                and r_fs_taint["gates"]["G1_force_first_scf"]["state"] == "멈춤"
                and r_fs_taint["dem_input"]["eligible"] is False)
            # FR P2 r0_probe.txt: 정상 대조군 통과 + 중복 ITER · 중복 RESULT · 요약 줄 2개 → r0_fill ValueError 거부
            mkprobe(mkp2, ngpu=2, sym={tags0[2]: "2 Sym. Ops. (no inversion) found"})
            pr_p_fr = os.path.join(mkp2, "r0_probe.txt")
            pr_o_fr = rd(pr_p_fr)
            chk("FR P2 r0_fill 정상 대조군 통과", r0_fill(mkp2, ind, 2)["ngpu"] == 2)
            for nm_r0, txt_r0, want_r0 in (
                ("중복 ITER", pr_o_fr.replace("ITER=2", "ITER=0 ITER=2", 1), "중복 키"),
                ("중복 RESULT", pr_o_fr.replace("RESULT=통과", "RESULT=못읽음 RESULT=통과", 1), "중복 키"),
                ("요약 줄 2개", pr_o_fr.replace("\nNGPU=", "\nNGPU=2 PER_CARD_GB=none BASIS=mock\nNGPU=", 1), "요약 줄"),
            ):
                open(pr_p_fr, "w", encoding="utf-8").write(txt_r0)
                msg_r0_fr = raises(lambda: r0_fill(mkp2, ind, 2))
                chk(f"FR P2 r0_fill {nm_r0} → ValueError 거부", txt_r0 != pr_o_fr and msg_r0_fr is not None and want_r0 in msg_r0_fr)
            open(pr_p_fr, "w", encoding="utf-8").write(pr_o_fr)
            # ── FU R6 회귀 시험 (P1-1 재시도 첫 SCF/missing_source/rerun_provenance · P1-2 postcheck/pseudo_local · P1-3 부모 STOP 충돌/미지단계 · P2-2 c-scan · P2-4 r0_fill/사전 R0) ──
            # 1) FU P2-2 c-scan: 부모 gb_in_sha256 누락 + 표시 입력명 누락 각각 R4 걸림
            put_cs(0.004)
            cs_mp, cs_sp = os.path.join(cs, "manifest.json"), os.path.join(cs, "SHA256SUMS")
            cs_mo, cs_so = rd(cs_mp), rd(cs_sp)
            cm_nosha = json.loads(cs_mo)
            del cm_nosha["source"]["gb_in_sha256"]
            jdump(cs_mp, cm_nosha)
            open(cs_sp, "w", encoding="utf-8").write("\n".join(
                f"{_sha_file(cs_mp)}  manifest.json" if ln.endswith("  manifest.json") else ln for ln in cs_so.splitlines()) + "\n")
            r_cs_nosha = r4(cscan=cs)
            open(cs_mp, "w", encoding="utf-8").write(cs_mo); open(cs_sp, "w", encoding="utf-8").write(cs_so)
            cs_o1_p = os.path.join(cs, "01_cscan_c0p990.out")
            cs_o1_orig = rd(cs_o1_p)
            cs_o1_noname = re.sub(r"(?m)^.*Reading input from.*$\n?", "", cs_o1_orig)
            put(cs, "01_cscan_c0p990", cs_o1_noname)
            r_cs_noname = r4(cscan=cs)
            put(cs, "01_cscan_c0p990", cs_o1_orig)
            chk("FU P2-2 음성 c-scan 부모 gb_in_sha256 누락 · 표시 입력명 누락 각각 R4 걸림 · dem_input=no",
                r_cs_nosha["gates"]["R4_pressure"]["pass"] is False and r_cs_nosha["dem_input"]["eligible"] is False
                and r_cs_noname["gates"]["R4_pressure"]["pass"] is False and r_cs_noname["dem_input"]["eligible"] is False)
            # 2) FU P1-1 & P1-2 & P2-4: prepare_rerun 발급 전 거부 (부모 첫 에너지 깨짐/누락 · postcheck 없음 · drifted pseudo_local · 부모 R0 없음)
            def _mk_fu_parent(tag_dir):
                d_ = os.path.join(T, tag_dir)
                prepare_relax(src, "syn_" + tag_dir, d_, "시험", "시험", rigid_deltas=(8.0, 10.0), ref_wad=0.40)
                _seal_r0_5(d_, 3, "16.94")
                put(d_, "01_rigid_d08p00", scf_out(d_, "01_rigid_d08p00", E8))
                put(d_, "02_rigid_d10p00", scf_out(d_, "02_rigid_d10p00", Eo0))
                put(d_, "03_gb_relax", gb_max, receipt=False)
                open(os.path.join(d_, "done.txt"), "w").write("RC=4 WALL_S=100\n")
                open(os.path.join(d_, "STOPPED.txt"), "w").write("STOP 03_gb_relax rc=4\n")
                open(os.path.join(d_, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
                _stamp_test_postcheck(d_, "03_gb_relax", rc=4)
                return d_
            # 2a) postcheck 없음 → 거부
            d_nopc = _mk_fu_parent("fu_p12_nopc")
            os.remove(os.path.join(d_nopc, "03_gb_relax.postcheck"))
            msg_nopc = raises(lambda: prepare_rerun(d_nopc, "03_gb_relax", os.path.join(T, "out_nopc")))
            chk("FU P1-2 음성 prepare_rerun 실패 단계 .postcheck 없음 → 발급 거부",
                msg_nopc is not None and "postcheck" in msg_nopc and not os.path.exists(os.path.join(T, "out_nopc")))
            # 2b) pseudo_local 변조 (tainted 없음) → _load_finished 발급 거부
            d_drft = _mk_fu_parent("fu_p12_drift")
            pl_d = os.path.join(d_drft, "pseudo_local")
            os.makedirs(pl_d)
            for ln_pp in rd(os.path.join(d_drft, "PSEUDO_SHA256")).splitlines():
                if ln_pp.strip() and not ln_pp.lstrip().startswith("#"):
                    fn_pp = ln_pp.split("  ", 1)[1]
                    open(os.path.join(pl_d, fn_pp), "w").write("badPP\n")
            msg_lf_drft = raises(lambda: _load_finished(d_drft))
            msg_drft = raises(lambda: prepare_rerun(d_drft, "03_gb_relax", os.path.join(T, "out_drft")))
            chk("FU P1-2 음성 _load_finished/prepare_rerun 부모 pseudo_local 변조(오염 표지 없음) → 발급 거부",
                msg_lf_drft is not None and "pseudo_local" in msg_lf_drft
                and msg_drft is not None and "pseudo_local" in msg_drft and not os.path.exists(os.path.join(T, "out_drft")))
            # 2c) 부모 첫 에너지 **** / 누락 → 발급 거부
            for nm_e1, fn_e1 in (
                ("corrupt", lambda txt: re.sub(r"(?m)^!.*$", "!    total energy              = ******** Ry", txt, count=1)),
                ("missing", lambda txt: re.sub(r"(?m)^!.*\n", "", txt, count=1)),
            ):
                d_e1 = _mk_fu_parent("fu_p11_" + nm_e1)
                o_p1 = os.path.join(d_e1, "03_gb_relax.out")
                orig_o_p1 = rd(o_p1)
                open(o_p1, "w", encoding="utf-8").write(fn_e1(orig_o_p1))
                _stamp_test_postcheck(d_e1, "03_gb_relax", rc=4)
                msg_e1 = raises(lambda: prepare_rerun(d_e1, "03_gb_relax", os.path.join(T, "out_e1_" + nm_e1)))
                chk(f"FU P1-1 음성 prepare_rerun 실패 부모 첫 에너지 {nm_e1} → 발급 거부",
                    msg_e1 is not None and "첫 SCF" in msg_e1)
            # 2d) 부모 R0 없음 → 발급 전 거부 (FU P2-4)
            d_nor0 = _mk_fu_parent("fu_p24_nor0")
            os.remove(os.path.join(d_nor0, R0_GATE_FILE))
            msg_nor0 = raises(lambda: prepare_rerun(d_nor0, "03_gb_relax", os.path.join(T, "out_nor0")))
            chk("FU P2-4 음성 prepare_rerun 부모 r0_gate.txt 없음 → 발급 전 거부",
                msg_nor0 is not None and "부모 R0" in msg_nor0
                and not os.path.exists(os.path.join(T, "out_nor0")))
            # 3) FU P1-1 & P1-2 read_relax 독립 검증: 정상 발급된 rr 에서
            #    (a) first_scf_from 삭제 + 재봉인(missing_source) → first_scf_from 걸림 · G1 멈춤 · dem_input=no
            #    (b) first_scf_from + start_in + rerun_of 모두 삭제 + 재봉인 → rerun_provenance 걸림 · dem_input=no
            #    (c) 부모 .postcheck 삭제 → first_scf_from 걸림 · G1 멈춤 · dem_input=no
            #    (d) 부모 첫 에너지 누락 + postcheck/manifest 재해시 → first_scf_from 걸림 · G1 멈춤 · dem_input=no
            rr_fu = os.path.join(T, "rr_fu_indep")
            shutil.copytree(rr, rr_fu)
            _seal_r0_5(rr_fu, 3, "16.94")
            open(os.path.join(rr_fu, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
            open(os.path.join(rr_fu, "done.txt"), "w").write("RC=0 WALL_S=10\n")
            put(rr_fu, "04_open_relax", op_ok(input_name="04_open_relax.in"))
            _stamp_test_receipt(rr_fu, "03_gb_relax_r1")
            _stamp_test_receipt(rr_fu, "04_open_relax")
            rr_fu_mp = os.path.join(rr_fu, "manifest.json")
            rr_fu_sp = os.path.join(rr_fu, "SHA256SUMS")
            rr_fu_mo, rr_fu_so = rd(rr_fu_mp), rd(rr_fu_sp)
            # (a) missing_source
            m_ms = json.loads(rr_fu_mo)
            del m_ms["states"][2]["first_scf_from"]
            jdump(rr_fu_mp, m_ms); reseal(rr_fu, "manifest.json")
            r_ms = read_relax(rr_fu)
            chk("FU P1-1 음성 read_relax 좌표 승계 자식 first_scf_from 삭제 + 재봉인(missing_source) → first_scf_from 걸림 · G1 멈춤",
                r_ms["gates"].get("first_scf_from_03_gb_relax_r1", {}).get("pass") is False
                and r_ms["gates"]["G1_force_first_scf"]["state"] == "멈춤"
                and r_ms["dem_input"]["eligible"] is False)
            # (b) delete first_scf_from + start_in + rerun_of together
            m_nr = json.loads(rr_fu_mo)
            for k_del in ("first_scf_from", "start_in", "rerun_of"):
                m_nr["states"][2].pop(k_del, None)
            jdump(rr_fu_mp, m_nr); reseal(rr_fu, "manifest.json")
            r_nr = read_relax(rr_fu)
            chk("FU P1-1 음성 read_relax rerun 자식에서 rerun_of/first_scf_from 동시 삭제 → rerun_provenance 걸림 · dem_input=no",
                r_nr["gates"].get("rerun_provenance", {}).get("pass") is False and r_nr["dem_input"]["eligible"] is False)
            open(rr_fu_mp, "w", encoding="utf-8").write(rr_fu_mo); open(rr_fu_sp, "w", encoding="utf-8").write(rr_fu_so)
            # (c) 부모 .postcheck 삭제 → read_relax 독립 차단
            pc_fin_p = os.path.join(fin, "03_gb_relax.postcheck")
            pc_fin_o = rd(pc_fin_p)
            os.remove(pc_fin_p)
            r_nopc_rd = read_relax(rr_fu)
            open(pc_fin_p, "w", encoding="utf-8").write(pc_fin_o)
            chk("FU P1-2 음성 read_relax 부모 .postcheck 삭제 → first_scf_from 걸림 · G1 멈춤 · dem_input=no",
                r_nopc_rd["gates"]["first_scf_from_03_gb_relax_r1"]["pass"] is False
                and r_nopc_rd["gates"]["G1_force_first_scf"]["state"] == "멈춤"
                and r_nopc_rd["dem_input"]["eligible"] is False)
            # (d) 부모 첫 에너지 누락 + postcheck/manifest 재해시 → read_relax 독립 차단
            fin_o_p = os.path.join(fin, "03_gb_relax.out")
            fin_o_orig = rd(fin_o_p)
            open(fin_o_p, "w", encoding="utf-8").write(re.sub(r"(?m)^!.*\n", "", fin_o_orig, count=1))
            _stamp_test_postcheck(fin, "03_gb_relax", rc=4)
            m_e1r = json.loads(rr_fu_mo)
            new_h_e1 = _sha_file(fin_o_p)
            m_e1r["states"][2]["first_scf_from"]["out_sha256"] = new_h_e1
            m_e1r["states"][2]["rerun_of"]["out_sha256"] = new_h_e1
            jdump(rr_fu_mp, m_e1r); reseal(rr_fu, "manifest.json")
            r_e1_rd = read_relax(rr_fu)
            open(fin_o_p, "w", encoding="utf-8").write(fin_o_orig)
            open(pc_fin_p, "w", encoding="utf-8").write(pc_fin_o)
            open(rr_fu_mp, "w", encoding="utf-8").write(rr_fu_mo); open(rr_fu_sp, "w", encoding="utf-8").write(rr_fu_so)
            chk("FU P1-1 음성 read_relax 부모 첫 에너지 누락(재해시·postcheck 일치) → first_scf_from 걸림 · G1 멈춤 · dem_input=no",
                r_e1_rd["gates"]["first_scf_from_03_gb_relax_r1"]["pass"] is False
                and r_e1_rd["gates"]["G1_force_first_scf"]["state"] == "멈춤"
                and r_e1_rd["dem_input"]["eligible"] is False)
            # 4) FU P1-3: 부모 STOPPED.txt 충돌(2줄) · 알 수 없는 단계(09_unknown) · 한 줄 중복 STOP → 영수증 경로 차단 (단일 유효 후속 단계는 통과)
            _stamp_test_receipt(fin_car, "01_gb_relax")
            st_fc_p = os.path.join(fin_car, "STOPPED.txt")
            st_fc_o = rd(st_fc_p)
            open(st_fc_p, "w", encoding="utf-8").write("STOP 02_open_relax\n")
            r_st_ok = read_relax(rr_car, stress_dir=sx_car)
            open(st_fc_p, "w", encoding="utf-8").write("STOP 09_unknown\n")
            ok_st_unk_direct, _ = _verify_parent_stopped(st_fc_p, "01_gb_relax", fin_car, json.load(open(os.path.join(fin_car, "manifest.json"), encoding="utf-8")))
            r_st_unk = read_relax(rr_car, stress_dir=sx_car)
            open(st_fc_p, "w", encoding="utf-8").write("STOP 02_open_relax\nSTOP 01_gb_relax\n")
            r_st_con = read_relax(rr_car, stress_dir=sx_car)
            open(st_fc_p, "w", encoding="utf-8").write("STOP 02_open_relax STOP 01_gb_relax\n")
            r_st_1ln = read_relax(rr_car, stress_dir=sx_car)
            open(st_fc_p, "w", encoding="utf-8").write(st_fc_o)
            os.remove(os.path.join(fin_car, "01_gb_relax.receipt"))
            chk("FU P1-3 부모 STOPPED.txt 단일 후속 단계 통과 · 미지 단계(09_unknown)/다중 줄 충돌/동일 줄 중복 STOP 전부 차단",
                r_st_ok["gates"]["runner_status"]["pass"] is True and ok_st_unk_direct is False
                and all(x["gates"]["runner_status"]["pass"] is False and x["dem_input"]["eligible"] is False
                        for x in (r_st_unk, r_st_con, r_st_1ln)))
            # 5) FU P2-4 r0_fill: 실패 RC(7) · STOPPED.txt · *.tainted · ITER=2oops 모두 거부
            open(os.path.join(mkp2, "done.txt"), "w").write("RC=0 WALL_S=9\n")
            chk("FU P2-4 r0_fill 정상 done RC=0 통과", r0_fill(mkp2, ind, 2)["ngpu"] == 2)
            open(os.path.join(mkp2, "done.txt"), "w").write("RC=7 WALL_S=9\n")
            chk("FU P2-4 음성 r0_fill done RC=7 거부", raises(lambda: r0_fill(mkp2, ind, 2)) is not None)
            open(os.path.join(mkp2, "done.txt"), "w").write("RC=0 WALL_S=9\n")
            open(os.path.join(mkp2, "STOPPED.txt"), "w").write("STOP\n")
            chk("FU P2-4 음성 r0_fill STOPPED.txt 거부", raises(lambda: r0_fill(mkp2, ind, 2)) is not None)
            os.remove(os.path.join(mkp2, "STOPPED.txt"))
            open(os.path.join(mkp2, "pseudo_local.tainted"), "w").write("PP\n")
            chk("FU P2-4 음성 r0_fill pseudo_local.tainted 거부", raises(lambda: r0_fill(mkp2, ind, 2)) is not None)
            os.remove(os.path.join(mkp2, "pseudo_local.tainted"))
            open(pr_p_fr, "w", encoding="utf-8").write(pr_o_fr.replace("ITER=2", "ITER=2oops", 1))
            chk("FU P2-4 음성 r0_fill 비정수 ITER=2oops 거부", raises(lambda: r0_fill(mkp2, ind, 2)) is not None)
            open(pr_p_fr, "w", encoding="utf-8").write(pr_o_fr)
            os.remove(os.path.join(mkp2, "done.txt"))
            # ── FX R7 회귀 시험 (P0-2 실패 부모 SCF 카운터 1부터 연속 · P1-2 선행 성공 0건 STOP/영수증 모순 · P2-2 재봉인 자식 시작좌표 대조) ──
            # FX P0-2: 실패 부모 첫 주기+첫 이동 통째 삭제(cyc_nums=[2]) → prepare_rerun 발급 거부 + read_relax 독립 거부
            d_p02 = _mk_fu_parent("fx_p02_lost1")
            p02_out = os.path.join(d_p02, "03_gb_relax.out")
            p02_txt = gb_max.replace("     convergence has been achieved", "     Self-consistent Calculation\n     convergence has been achieved")
            h_idx1 = p02_txt.index("     Self-consistent Calculation")
            h_idx2 = p02_txt.index("     Self-consistent Calculation", h_idx1 + 1)
            p02_lost1 = p02_txt[:h_idx1] + p02_txt[h_idx2:]
            open(p02_out, "w", encoding="utf-8").write(p02_lost1)
            _stamp_test_postcheck(d_p02, "03_gb_relax", rc=4)
            msg_p02 = raises(lambda: prepare_rerun(d_p02, "03_gb_relax", os.path.join(T, "out_fx_p02")))
            # read_relax 독립 검증: 기존 rr_fu 의 부모 fin 출력을 lost_cycle_1 로 교체+재해시+postcheck 일치시켜도 차단
            open(fin_o_p, "w", encoding="utf-8").write(p02_lost1)
            _stamp_test_postcheck(fin, "03_gb_relax", rc=4)
            m_p02r = json.loads(rr_fu_mo)
            h_p02 = _sha_file(fin_o_p)
            m_p02r["states"][2]["first_scf_from"]["out_sha256"] = h_p02
            m_p02r["states"][2]["rerun_of"]["out_sha256"] = h_p02
            jdump(rr_fu_mp, m_p02r); reseal(rr_fu, "manifest.json")
            r_p02_rd = read_relax(rr_fu)
            open(fin_o_p, "w", encoding="utf-8").write(fin_o_orig)
            open(pc_fin_p, "w", encoding="utf-8").write(pc_fin_o)
            open(rr_fu_mp, "w", encoding="utf-8").write(rr_fu_mo); open(rr_fu_sp, "w", encoding="utf-8").write(rr_fu_so)
            chk("FX P0-2 음성 실패 부모 첫 주기+첫 이동 소실(cyc_nums=[2]) → prepare_rerun 거부 및 read_relax 독립 차단",
                msg_p02 is not None and "카운터" in msg_p02 and not os.path.exists(os.path.join(T, "out_fx_p02"))
                and r_p02_rd["gates"]["first_scf_from_03_gb_relax_r1"]["pass"] is False
                and "카운터" in r_p02_rd["gates"]["first_scf_from_03_gb_relax_r1"]["note"]
                and r_p02_rd["gates"]["G1_force_first_scf"]["state"] == "멈춤"
                and r_p02_rd["dem_input"]["eligible"] is False)
            # FX P1-2: 선행 성공 0건(01_gb_relax 첫 단계 실패) 부모의 STOPPED.txt 모순(미지/충돌/다른단계/동일단계 영수증/누락) → 발급 + 판독 모두 차단
            def _mk_fx_zero_prior(nm_z):
                dz = os.path.join(T, nm_z)
                prepare_relax(src, "syn_" + nm_z, dz, "시험", "시험", ref_wad=0.28)
                _seal_r0_5(dz, 3, "16.94")
                open(os.path.join(dz, "done.txt"), "w").write("RC=4 WALL_S=10\n")
                open(os.path.join(dz, "STOPPED.txt"), "w").write("STOP 01_gb_relax rc=4\n")
                open(os.path.join(dz, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
                put(dz, "01_gb_relax", gb_max.replace("03_gb_relax.in", "01_gb_relax.in"), receipt=False)
                _stamp_test_postcheck(dz, "01_gb_relax", rc=4)
                return dz
            for nm_st0, mut_st0 in (
                ("unknown", lambda d_: open(os.path.join(d_, "STOPPED.txt"), "w").write("STOP 09_unknown\n")),
                ("conflict", lambda d_: open(os.path.join(d_, "STOPPED.txt"), "w").write("STOP 01_gb_relax rc=4\nSTOP 09_unknown\n")),
                ("different_stage", lambda d_: open(os.path.join(d_, "STOPPED.txt"), "w").write("STOP 02_open_relax rc=4\n")),
                ("same_stage_receipt", lambda d_: _stamp_test_receipt(d_, "01_gb_relax")),
                ("missing_stop", lambda d_: os.remove(os.path.join(d_, "STOPPED.txt"))),
            ):
                dz_b = _mk_fx_zero_prior("fx_p12_" + nm_st0)
                mut_st0(dz_b)
                msg_z = raises(lambda: prepare_rerun(dz_b, "01_gb_relax", os.path.join(T, "out_fx_p12_" + nm_st0)))
                chk(f"FX P1-2 음성 선행성공 0건 01_gb_relax 실패 ({nm_st0}) → prepare_rerun 거부",
                    msg_z is not None and "STOPPED" in msg_z and not os.path.exists(os.path.join(T, "out_fx_p12_" + nm_st0)))
            dz_clean = _mk_fx_zero_prior("fx_p12_clean")
            rr_z = os.path.join(T, "rr_fx_p12_clean")
            prepare_rerun(dz_clean, "01_gb_relax", rr_z)
            _seal_r0_5(rr_z, 3, "16.94")
            open(os.path.join(rr_z, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
            open(os.path.join(rr_z, "done.txt"), "w").write("RC=0 WALL_S=10\n")
            put(rr_z, "01_gb_relax_r1", _fake_relax_out(els, [(e0 - 0.0017, 0.02, 0.0), (Egf, 0.01, 0.0)], final_pos=pF, mid_pos=pF,
                                                        stress=False, cell=cg, init_pos=pB, input_name="01_gb_relax_r1.in"))
            put(rr_z, "02_open_relax", op_ok(input_name="02_open_relax.in"))
            r_z_ok = read_relax(rr_z)
            open(os.path.join(dz_clean, "STOPPED.txt"), "w").write("STOP 01_gb_relax rc=4\nSTOP 09_unknown\n")
            r_z_post = read_relax(rr_z)
            open(os.path.join(dz_clean, "STOPPED.txt"), "w").write("STOP 01_gb_relax rc=4\n")
            chk("FX P1-2 선행성공 0건 01_gb_relax 정상 통과 · 발급 뒤 부모 STOP 충돌 시 read_relax 독립 차단",
                r_z_ok["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is True
                and r_z_post["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is False
                and r_z_post["gates"].get("rerun_provenance", {}).get("pass") is False
                and r_z_post["dem_input"]["eligible"] is False)
            # FX P2-2: 재봉인된 자식 시작 좌표 변조(+0.2 Å) → prepare_stress 및 read_relax 모두 차단
            rr_z_bad = os.path.join(T, "rr_fx_p22_bad")
            shutil.copytree(rr_z, rr_z_bad)
            z_in_p = os.path.join(rr_z_bad, "01_gb_relax_r1.in")
            z_in_t = rd(z_in_p)
            z_rows = _input_rows(z_in_t)
            z_rows[0] = (z_rows[0][0], [z_rows[0][1][0] + 0.2, z_rows[0][1][1], z_rows[0][1][2]])
            open(z_in_p, "w", encoding="utf-8").write(_replace_positions(z_in_t, z_rows))
            reseal(rr_z_bad, "01_gb_relax_r1.in")
            put(rr_z_bad, "01_gb_relax_r1", _fake_relax_out(els, [(e0 - 0.0017, 0.02, 0.0), (Egf, 0.01, 0.0)], final_pos=pF, mid_pos=pF,
                                                            stress=False, cell=cg, init_pos=[p_ for _, p_ in z_rows], input_name="01_gb_relax_r1.in"))
            msg_p22_st = raises(lambda: prepare_stress(rr_z_bad, os.path.join(T, "sx_fx_p22_bad")))
            r_p22_rd = read_relax(rr_z_bad)
            chk("FX P2-2 음성 재봉인 자식 시작 좌표 변조(+0.2 Å) → prepare_stress 거부 및 read_relax first_scf_from 차단",
                msg_p22_st is not None and "verified_carry" in msg_p22_st
                and r_p22_rd["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is False
                and r_p22_rd["dem_input"]["eligible"] is False)
            # ── GA R8 회귀 시험 (P0-2 실패 부모 2→1 SCF 누락/forcegap · 1-SCF 양성 · P2-2 STOP rc 불일치 · 자식 mixing_beta 변조) ──
            def _mk_ga_p02(nm_g, mode_g="normal", done_g=False):
                dg = os.path.join(T, "ga_" + nm_g)
                prepare_relax(src, "syn_ga_" + nm_g, dg, "시험", "시험", rigid_deltas=(), ref_wad=0.40)
                _seal_r0_5(dg, 3, "16.94")
                rc_g = 4 if done_g else 7
                open(os.path.join(dg, "done.txt"), "w").write(f"RC={rc_g} WALL_S=10\n")
                open(os.path.join(dg, "STOPPED.txt"), "w").write(f"STOP 01_gb_relax rc={rc_g}\n")
                open(os.path.join(dg, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
                st_g = [(Eg0, 0.05, 0.0)] if mode_g == "one_cycle" else [(Eg0, 0.31, 0.0), (Eg0 - 0.0005, 0.01, 0.0)]
                mp_g = p0g if mode_g == "one_cycle" else pB
                ot_g = _fake_relax_out(els, st_g, bfgs=True, maxstep=False, done=done_g, mid_pos=mp_g, final_pos=mp_g,
                                       stress=False, cell=cg, init_pos=p0g, input_name="01_gb_relax.in")
                ot_g = ot_g.replace("     convergence has been achieved", "     Self-consistent Calculation\n     convergence has been achieved")
                if mode_g in ("gap2", "forcegap"):
                    mk_g = "     Forces acting on atoms" if mode_g == "forcegap" else "     Self-consistent Calculation"
                    k_g = ot_g.index(mk_g)
                    ot_g = ot_g[:k_g] + ot_g[ot_g.index(mk_g, k_g + 1):]
                put(dg, "01_gb_relax", ot_g, receipt=False)
                _stamp_test_postcheck(dg, "01_gb_relax", rc=rc_g)
                return dg
            for nm_g0, md_g0, dn_g0 in (("gap2", "gap2", False), ("forcegap", "forcegap", False), ("gap2_done", "gap2", True), ("forcegap_done", "forcegap", True)):
                dg_b = _mk_ga_p02(nm_g0, md_g0, dn_g0)
                pr_g0 = parse_relax_out(os.path.join(dg_b, "01_gb_relax.out"), len(els))
                msg_g0 = raises(lambda: prepare_rerun(dg_b, "01_gb_relax", os.path.join(T, "rr_ga_" + nm_g0)))
                chk(f"GA P0-2 음성 실패 부모 {nm_g0} (bfgs=2 ≠ parsed=1, cyc_nums=[]) → prepare_rerun 거부 · counter/cycles/first_force False",
                    msg_g0 is not None and not os.path.exists(os.path.join(T, "rr_ga_" + nm_g0))
                    and pr_g0["scf_counter_seq_ok"] is False and pr_g0["scf_cycles_ok"] is False and pr_g0["first_scf_force_ok"] is False)
            dg_1c = _mk_ga_p02("one_cycle", "one_cycle", False)
            rr_1c = os.path.join(T, "rr_ga_one_cycle")
            prepare_rerun(dg_1c, "01_gb_relax", rr_1c)
            _seal_r0_5(rr_1c, 3, "16.94")
            open(os.path.join(rr_1c, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
            open(os.path.join(rr_1c, "done.txt"), "w").write("RC=0 WALL_S=10\n")
            put(rr_1c, "01_gb_relax_r1", _fake_relax_out(els, [(e0 - 0.0017, 0.02, 0.0), (Egf, 0.01, 0.0)], final_pos=pF, mid_pos=pF,
                                                         stress=False, cell=cg, init_pos=p0g, input_name="01_gb_relax_r1.in"))
            put(rr_1c, "02_open_relax", op_ok(input_name="02_open_relax.in"))
            r_1c_ok = read_relax(rr_1c)
            dg_gap_rd = _mk_ga_p02("gap2_rd_parent", "normal", False)
            rr_gap_rd = os.path.join(T, "rr_ga_gap2_rd")
            prepare_rerun(dg_gap_rd, "01_gb_relax", rr_gap_rd)
            _seal_r0_5(rr_gap_rd, 3, "16.94")
            open(os.path.join(rr_gap_rd, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
            open(os.path.join(rr_gap_rd, "done.txt"), "w").write("RC=0 WALL_S=10\n")
            put(rr_gap_rd, "01_gb_relax_r1", _fake_relax_out(els, [(e0 - 0.0017, 0.02, 0.0), (Egf, 0.01, 0.0)], final_pos=pF, mid_pos=pF,
                                                             stress=False, cell=cg, init_pos=pB, input_name="01_gb_relax_r1.in"))
            put(rr_gap_rd, "02_open_relax", op_ok(input_name="02_open_relax.in"))
            t_orig_g = rd(os.path.join(dg_gap_rd, "01_gb_relax.out"))
            k_g2 = t_orig_g.index("     Self-consistent Calculation")
            t_gap_g = t_orig_g[:k_g2] + t_orig_g[t_orig_g.index("     Self-consistent Calculation", k_g2 + 1):]
            put(dg_gap_rd, "01_gb_relax", t_gap_g, receipt=False)
            _stamp_test_postcheck(dg_gap_rd, "01_gb_relax", rc=7)
            m_g2 = json.load(open(os.path.join(rr_gap_rd, "manifest.json"), encoding="utf-8"))
            new_h_g2 = _sha_file(os.path.join(dg_gap_rd, "01_gb_relax.out"))
            m_g2["states"][0]["rerun_of"]["out_sha256"] = new_h_g2
            m_g2["states"][0]["first_scf_from"]["out_sha256"] = new_h_g2
            jdump(os.path.join(rr_gap_rd, "manifest.json"), m_g2)
            reseal(rr_gap_rd, "manifest.json")
            r_gap_rd = read_relax(rr_gap_rd)
            chk("GA P0-2 양성 1-SCF·0-move 실패 부모 정상 승계 통과 · 음성 gap2 부모 read_relax 독립 차단",
                r_1c_ok["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is True
                and r_1c_ok["gates"]["G1_force_first_scf"]["state"] == "통과"
                and r_gap_rd["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is False
                and r_gap_rd["gates"]["G1_force_first_scf"]["state"] == "멈춤"
                and r_gap_rd["dem_input"]["eligible"] is False)
            dg_rc0 = _mk_ga_p02("stop_rc0", "normal", False)
            open(os.path.join(dg_rc0, "STOPPED.txt"), "w").write("STOP 01_gb_relax rc=0\n")
            msg_rc0 = raises(lambda: prepare_rerun(dg_rc0, "01_gb_relax", os.path.join(T, "rr_ga_rc0")))
            open(os.path.join(dg_rc0, "STOPPED.txt"), "w").write("STOP 01_gb_relax rc=4\n")
            msg_rcm = raises(lambda: prepare_rerun(dg_rc0, "01_gb_relax", os.path.join(T, "rr_ga_rcm")))
            open(os.path.join(dz_clean, "STOPPED.txt"), "w").write("STOP 01_gb_relax rc=0\n")
            r_rc0_rd = read_relax(rr_z)
            open(os.path.join(dz_clean, "STOPPED.txt"), "w").write("STOP 01_gb_relax rc=7\n")
            r_rcm_rd = read_relax(rr_z)
            open(os.path.join(dz_clean, "STOPPED.txt"), "w").write("STOP 01_gb_relax rc=4\n")
            chk("GA P2-2 음성 STOPPED.txt 명시 rc=0 및 done/postcheck 와 rc 불일치 → prepare_rerun·read_relax 양쪽 차단",
                msg_rc0 is not None and msg_rcm is not None
                and r_rc0_rd["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is False
                and r_rc0_rd["gates"].get("rerun_provenance", {}).get("pass") is False
                and r_rcm_rd["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is False
                and r_rcm_rd["gates"].get("rerun_provenance", {}).get("pass") is False)
            rr_beta = os.path.join(T, "rr_ga_beta")
            shutil.copytree(rr_z, rr_beta)
            b_in_p = os.path.join(rr_beta, "01_gb_relax_r1.in")
            b_in_t = rd(b_in_p)
            open(b_in_p, "w", encoding="utf-8").write(b_in_t.replace("    mixing_beta  = 0.1\n", "    mixing_beta  = 0.2\n", 1))
            reseal(rr_beta, "01_gb_relax_r1.in")
            msg_beta_st = raises(lambda: prepare_stress(rr_beta, os.path.join(T, "sx_ga_beta")))
            r_beta_rd = read_relax(rr_beta)
            chk("GA P2-2 음성 재봉인 자식 mixing_beta 0.1→0.2 변조 → prepare_stress 거부 및 read_relax rerun_provenance·first_scf_from 차단",
                msg_beta_st is not None and "mixing_beta" in msg_beta_st
                and r_beta_rd["gates"].get("rerun_provenance", {}).get("pass") is False
                and r_beta_rd["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is False
                and r_beta_rd["dem_input"]["eligible"] is False)
            # ── GD R9 회귀 시험 (P1-2 실패 부모 BFGS 요약 일관성 · P1-3 자식 입력 허용 줄/좌표 엄격 대조 · P2 STOPPED rc= 빈값/공백 거부) ──
            def _mk_gd_parent(tag_nm, transform_fn):
                dp = _mk_ga_p02("gd_" + tag_nm, "normal", False)
                op_p = os.path.join(dp, "01_gb_relax.out")
                t_p = transform_fn(rd(op_p))
                open(op_p, "w", encoding="utf-8").write(t_p)
                _stamp_test_postcheck(dp, "01_gb_relax", rc=7)
                return dp
            _bf_m = "     bfgs converged in"
            _bf_ok_tail = "     bfgs failed after   2 scf cycles and   1 bfgs steps\n     End of BFGS Geometry Optimization\n"
            dp_gd_bfok = _mk_gd_parent("bfok", lambda s_: s_.split(_bf_m, 1)[0] + _bf_ok_tail)
            rr_gd_bfok = os.path.join(T, "rr_gd_bfok")
            prepare_rerun(dp_gd_bfok, "01_gb_relax", rr_gd_bfok)
            dp_gd_dual = _mk_gd_parent("dual", lambda s_: s_.replace(_bf_m, "     bfgs failed after   3 scf cycles and   2 bfgs steps\n" + _bf_m))
            dp_gd_dualn = _mk_gd_parent("dualn", lambda s_: s_.replace(_bf_m, "     bfgs failed after   2 scf cycles and   1 bfgs steps\n" + _bf_m))
            def _drop_last_e(s_):
                s_ = s_.split(_bf_m, 1)[0] + _bf_ok_tail
                ls = s_.splitlines(keepends=True)
                ei = [k_ for k_, l_ in enumerate(ls) if l_.startswith("!    total energy")]
                del ls[ei[-1]]
                return "".join(ls)
            def _bf_gap_fn(trunc=False, stopped=False):
                def _f(s_):
                    s_ = s_.split(_bf_m, 1)[0] + _bf_ok_tail
                    h_ = "     Self-consistent Calculation"
                    s_ = s_[:s_.index(h_)] + s_[s_.rindex(h_):]
                    if trunc:
                        s_ = s_.split(" and   1 bfgs steps")[0]
                    if stopped:
                        s_ = s_.split("     End of BFGS Geometry Optimization")[0]
                    return s_
                return _f
            dp_gd_bfloss = _mk_gd_parent("bfloss", _drop_last_e)
            dp_gd_bftrunc = _mk_gd_parent("bftrunc", _bf_gap_fn(trunc=True))
            dp_gd_bfstop = _mk_gd_parent("bfstop", _bf_gap_fn(stopped=True))
            chk("GD P1-2 양성 bfail_ok 재시도 발급 통과 · 음성 dual/dual_numeric/bfail_loss/bfail_truncated_gap/bfail_stopped_gap 전부 거부",
                os.path.exists(os.path.join(rr_gd_bfok, "manifest.json"))
                and all(raises(lambda dp_=dp_: prepare_rerun(dp_, "01_gb_relax", dp_ + "_rr")) is not None
                        for dp_ in (dp_gd_dual, dp_gd_dualn, dp_gd_bfloss, dp_gd_bftrunc, dp_gd_bfstop))
                and all(parse_relax_out(os.path.join(dp_, "01_gb_relax.out"), len(els))["scf_counter_seq_ok"] is False
                        for dp_ in (dp_gd_dual, dp_gd_dualn, dp_gd_bfloss, dp_gd_bftrunc, dp_gd_bfstop))
                and all(raises(lambda dp_=dp_: verified_carry(rd(os.path.join(dp_, "01_gb_relax.out")), rd(os.path.join(dp_, "01_gb_relax.in")))) is not None
                        for dp_ in (dp_gd_bftrunc, dp_gd_bfstop)))
            # GD P1-2 read_relax 독립 재검사: 기존 발급 자식의 부모 출력이 bfail_loss 로 변조돼도 차단
            rr_gd_bfl_rd = os.path.join(T, "rr_gd_bfl_rd")
            shutil.copytree(rr_gd_bfok, rr_gd_bfl_rd)
            _seal_r0_5(rr_gd_bfl_rd, 3, "16.94")
            open(os.path.join(rr_gd_bfl_rd, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=시험\n")
            open(os.path.join(rr_gd_bfl_rd, "done.txt"), "w").write("RC=0 WALL_S=10\n")
            put(rr_gd_bfl_rd, "01_gb_relax_r1", _fake_relax_out(els, [(e0 - 0.0017, 0.02, 0.0), (Egf, 0.01, 0.0)], final_pos=pF, mid_pos=pF,
                                                                stress=False, cell=cg, init_pos=pB, input_name="01_gb_relax_r1.in"))
            put(rr_gd_bfl_rd, "02_open_relax", op_ok(input_name="02_open_relax.in"))
            r_gd_bfok_rd = read_relax(rr_gd_bfl_rd)
            _bfok_raw = rd(os.path.join(dp_gd_bfok, "01_gb_relax.out"))
            _bfok_ls = _bfok_raw.splitlines(keepends=True)
            _bfok_ei = [k_ for k_, l_ in enumerate(_bfok_ls) if l_.startswith("!    total energy")]
            del _bfok_ls[_bfok_ei[-1]]
            open(os.path.join(dp_gd_bfok, "01_gb_relax.out"), "w", encoding="utf-8").write("".join(_bfok_ls))
            _stamp_test_postcheck(dp_gd_bfok, "01_gb_relax", rc=7)
            m_bfl = json.load(open(os.path.join(rr_gd_bfl_rd, "manifest.json"), encoding="utf-8"))
            h_bfl = _sha_file(os.path.join(dp_gd_bfok, "01_gb_relax.out"))
            m_bfl["states"][0]["rerun_of"]["out_sha256"] = h_bfl
            m_bfl["states"][0]["first_scf_from"]["out_sha256"] = h_bfl
            jdump(os.path.join(rr_gd_bfl_rd, "manifest.json"), m_bfl)
            reseal(rr_gd_bfl_rd, "manifest.json")
            r_gd_bfl_rd = read_relax(rr_gd_bfl_rd)
            chk("GD P1-2 양성 bfail_ok read_relax 통과 · 음성 bfail_loss 부모 read_relax 독립 차단",
                r_gd_bfok_rd["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is True
                and r_gd_bfl_rd["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is False
                and r_gd_bfl_rd["dem_input"]["eligible"] is False)
            # GD P1-3: 자식 입력 같은 줄 추가 키워드(beta/prefix/outdir) · 고정 원자(0 0 0) 차단 + 선택적 ! 주석 허용
            def _gd_child_case(nm, old_s, new_s):
                dr = os.path.join(T, "rr_gd_" + nm)
                shutil.copytree(rr_z, dr)
                ip_c = os.path.join(dr, "01_gb_relax_r1.in")
                tx_c = rd(ip_c)
                assert tx_c.count(old_s) == 1
                open(ip_c, "w", encoding="utf-8").write(tx_c.replace(old_s, new_s, 1))
                reseal(dr, "01_gb_relax_r1.in")
                st_err = raises(lambda: prepare_stress(dr, os.path.join(T, "sx_gd_" + nm)))
                rd_res = read_relax(dr)
                return st_err, rd_res
            _c0_ln = rd(os.path.join(rr_z, "01_gb_relax_r1.in")).split("ATOMIC_POSITIONS angstrom\n", 1)[1].splitlines()[0]
            gd_c_bad = [
                _gd_child_case("brep", "    mixing_beta  = 0.1\n", "    mixing_beta  = 0.1, mixing_beta = 0.2\n"),
                _gd_child_case("both", "    mixing_beta  = 0.1\n", "    mixing_beta  = 0.1, diagonalization = 'cg'\n"),
                _gd_child_case("pext", "    prefix      = '01_gb_relax_r1'\n", "    prefix      = '01_gb_relax_r1', restart_mode = 'restart'\n"),
                _gd_child_case("oext", "    outdir      = './tmp_01_gb_relax_r1'\n", "    outdir      = './tmp_01_gb_relax_r1', pseudo_dir = './x/'\n"),
                _gd_child_case("fixa", _c0_ln + "\n", _c0_ln + "  0 0 0\n"),
            ]
            st_cmt, rd_cmt = _gd_child_case("bcmt", "    mixing_beta  = 0.1\n", "    mixing_beta  = 0.1 ! harmless\n")
            chk("GD P1-3 음성 같은 줄 추가 키워드(beta/prefix/outdir)·고정원자(0 0 0) 전부 prepare_stress·read_relax 차단 · 선택적 ! 주석 양성 통과",
                all(se is not None and rr_["gates"].get("rerun_provenance", {}).get("pass") is False
                    and rr_["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is False and rr_["dem_input"]["eligible"] is False
                    for se, rr_ in gd_c_bad)
                and st_cmt is None and rd_cmt["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is True)
            # GD P2: STOPPED.txt 빈 rc= 및 공백 rc= 0 차단 · 구형 rc= 없음 양성 유지
            dg_st2_e = _mk_ga_p02("stop_gd_p2_e", "normal", False)
            open(os.path.join(dg_st2_e, "STOPPED.txt"), "w").write("STOP 01_gb_relax rc=\n")
            msg_st_emp = raises(lambda: prepare_rerun(dg_st2_e, "01_gb_relax", os.path.join(T, "rr_gd_stemp")))
            dg_st2_s = _mk_ga_p02("stop_gd_p2_s", "normal", False)
            open(os.path.join(dg_st2_s, "STOPPED.txt"), "w").write("STOP 01_gb_relax rc= 0\n")
            msg_st_spc = raises(lambda: prepare_rerun(dg_st2_s, "01_gb_relax", os.path.join(T, "rr_gd_stspc")))
            dg_st2_n = _mk_ga_p02("stop_gd_p2_n", "normal", False)
            open(os.path.join(dg_st2_n, "STOPPED.txt"), "w").write("STOP 01_gb_relax\n")
            rr_gd_stno = os.path.join(T, "rr_gd_stno")
            prepare_rerun(dg_st2_n, "01_gb_relax", rr_gd_stno)
            open(os.path.join(dz_clean, "STOPPED.txt"), "w").write("STOP 01_gb_relax rc=\n")
            r_st_emp_rd = read_relax(rr_z)
            open(os.path.join(dz_clean, "STOPPED.txt"), "w").write("STOP 01_gb_relax rc= 0\n")
            r_st_spc_rd = read_relax(rr_z)
            open(os.path.join(dz_clean, "STOPPED.txt"), "w").write("STOP 01_gb_relax rc=4\n")
            chk("GD P2 음성 STOPPED.txt 빈 rc=·공백 rc= 0 prepare_rerun·read_relax 양쪽 차단 · 구형 rc 없음 양성 통과",
                msg_st_emp is not None and msg_st_spc is not None and os.path.exists(os.path.join(rr_gd_stno, "manifest.json"))
                and r_st_emp_rd["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is False
                and r_st_emp_rd["gates"].get("rerun_provenance", {}).get("pass") is False
                and r_st_spc_rd["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is False
                and r_st_spc_rd["gates"].get("rerun_provenance", {}).get("pass") is False)
            # ── GG R10 회귀 시험 (P1-2 자식 설정 namelist 이탈·위치 이동 차단 · P2 실패 부모 steps/bfail_steps/dual_space/dual_case 차단) ──
            gg_mv_bad = []
            for mv_key in ("mixing_beta", "prefix", "outdir"):
                dr_mv = os.path.join(T, "rr_gg_mv_" + mv_key)
                shutil.copytree(rr_z, dr_mv)
                ip_mv = os.path.join(dr_mv, "01_gb_relax_r1.in")
                tx_mv = rd(ip_mv)
                mv_ln = next(x_ for x_ in tx_mv.splitlines(keepends=True) if x_.strip().startswith(mv_key + " "))
                open(ip_mv, "w", encoding="utf-8").write(tx_mv.replace(mv_ln, "", 1).rstrip("\n") + "\n" + mv_ln)
                reseal(dr_mv, "01_gb_relax_r1.in")
                st_mv_err = raises(lambda d_=dr_mv, k_=mv_key: prepare_stress(d_, os.path.join(T, "sx_gg_mv_" + k_)))
                rd_mv_res = read_relax(dr_mv)
                gg_mv_bad.append((st_mv_err, rd_mv_res))
            # 같은 namelist 안 순서 뒤바꿈(prefix ↔ outdir 교환)도 제자리 대조로 차단
            dr_swp = os.path.join(T, "rr_gg_swp")
            shutil.copytree(rr_z, dr_swp)
            ip_swp = os.path.join(dr_swp, "01_gb_relax_r1.in")
            tx_swp = rd(ip_swp)
            ln_p = next(x_ for x_ in tx_swp.splitlines(keepends=True) if x_.startswith("    prefix      = "))
            ln_o = next(x_ for x_ in tx_swp.splitlines(keepends=True) if x_.startswith("    outdir      = "))
            assert ln_p + ln_o in tx_swp
            open(ip_swp, "w", encoding="utf-8").write(tx_swp.replace(ln_p + ln_o, ln_o + ln_p, 1))
            reseal(dr_swp, "01_gb_relax_r1.in")
            rd_swp = read_relax(dr_swp)
            # 동일 위치이나 허용 namelist 밖(K_POINTS 뒤)에 부모·자식 모두 배치된 경우도 namelist 소속 검사로 독립 차단
            _p_ref_in = rd(os.path.join(dz_clean, "01_gb_relax.in"))
            _c_ref_in = rd(os.path.join(rr_z, "01_gb_relax_r1.in"))
            _p_mb_ln = next(x_ for x_ in _p_ref_in.splitlines(keepends=True) if x_.startswith("    mixing_beta  = "))
            _c_mb_ln = next(x_ for x_ in _c_ref_in.splitlines(keepends=True) if x_.startswith("    mixing_beta  = "))
            _p_out_nl = _p_ref_in.replace(_p_mb_ln, "", 1).rstrip("\n") + "\n" + _p_mb_ln
            _c_out_nl = _c_ref_in.replace(_c_mb_ln, "", 1).rstrip("\n") + "\n" + _c_mb_ln
            ok_nl_samepos, _ = _check_rerun_child_input(_c_out_nl, _p_out_nl, "01_gb_relax_r1", {"mixing_beta": 0.1})
            chk("GG P1-2 음성 자식 mixing_beta/prefix/outdir K_POINTS 뒤 이동 · &CONTROL 순서 교환 · 동일 위치 namelist 이탈 전부 차단",
                all(se is not None and rr_["gates"].get("rerun_provenance", {}).get("pass") is False
                    and rr_["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is False and rr_["dem_input"]["eligible"] is False
                    for se, rr_ in gg_mv_bad)
                and rd_swp["gates"]["first_scf_from_01_gb_relax_r1"]["pass"] is False and rd_swp["dem_input"]["eligible"] is False
                and ok_nl_samepos is False)
            # GG P2 실패 부모: steps=5/999 · bfail_steps=5/999 · dual_space · dual_case · bfail_nstep 초과 전부 prepare_rerun 거부
            gg_p2_msgs = []
            for p2_nm, p2_fn in (
                ("steps999", lambda s_: re.sub(r"(bfgs converged in\s+2 scf cycles and\s+)1 bfgs steps", r"\g<1>999 bfgs steps", s_, count=1)),
                ("bfail5", lambda s_: s_.split("     bfgs converged in", 1)[0] + "     bfgs failed after   2 scf cycles and   5 bfgs steps\n     End of BFGS Geometry Optimization\n"),
                ("bfail999", lambda s_: s_.split("     bfgs converged in", 1)[0] + "     bfgs failed after   2 scf cycles and 999 bfgs steps\n     End of BFGS Geometry Optimization\n"),
                ("dual_space", lambda s_: s_.replace("     bfgs converged in", "     bfgs  failed after   3 scf cycles and   2 bfgs steps\n     bfgs converged in", 1)),
                ("dual_case", lambda s_: s_.replace("     bfgs converged in", "     BFGS failed after   3 scf cycles and   2 bfgs steps\n     bfgs converged in", 1)),
            ):
                d_p2 = _mk_ga_p02("gg_p2_" + p2_nm, "normal", False)
                op_p2 = os.path.join(d_p2, "01_gb_relax.out")
                t_p2 = rd(op_p2)
                t_p2_new = p2_fn(t_p2)
                assert t_p2_new != t_p2
                open(op_p2, "w", encoding="utf-8").write(t_p2_new)
                _stamp_test_postcheck(d_p2, "01_gb_relax", rc=7)
                gg_p2_msgs.append(raises(lambda d_=d_p2, n_=p2_nm: prepare_rerun(d_, "01_gb_relax", os.path.join(T, "rr_gg_p2_" + n_))))
            # bfail nstep 상한 독립 확인 (nstep=1, 2 scf cycles and 2 bfgs steps · bs<=bc 이지만 bs>nstep)
            d_p2_ns = _mk_ga_p02("gg_p2_bfns", "normal", False)
            ip_p2_ns = os.path.join(d_p2_ns, "01_gb_relax.in")
            tx_p2_ns_in = rd(ip_p2_ns)
            assert "    nstep       = 200" in tx_p2_ns_in
            open(ip_p2_ns, "w", encoding="utf-8").write(tx_p2_ns_in.replace("    nstep       = 200", "    nstep       = 1", 1))
            reseal(d_p2_ns, "01_gb_relax.in")
            op_p2_ns = os.path.join(d_p2_ns, "01_gb_relax.out")
            tx_p2_ns_out = rd(op_p2_ns)
            open(op_p2_ns, "w", encoding="utf-8").write(tx_p2_ns_out.split("     bfgs converged in", 1)[0] + "     bfgs failed after   2 scf cycles and   2 bfgs steps\n     End of BFGS Geometry Optimization\n")
            _stamp_test_postcheck(d_p2_ns, "01_gb_relax", rc=7)
            msg_p2_bfns = raises(lambda: prepare_rerun(d_p2_ns, "01_gb_relax", os.path.join(T, "rr_gg_p2_bfns")))
            chk("GG P2 음성 실패 부모 steps=999·bfail_steps=5/999·dual_space·dual_case·bfail_nstep 초과 전부 prepare_rerun 거부",
                all(m is not None for m in gg_p2_msgs) and msg_p2_bfns is not None)
        finally:
            sys.argv = argv0

        # ── 2026-12-16 리뷰 GL R7 — PP 줄 꼴 · 출처 (_pp_source_reasons · _pp_path_label · 사후 검사 · 영수증) ──
        T7 = tempfile.mkdtemp(prefix="gl_r7_")
        try:
            jd7 = os.path.join(T7, "ibb_jobs", "gbrlx111_510111")
            os.makedirs(jd7)
            # 12-17 리뷰 GM P1-2 — PP 파일 이름 = 입력 원소별 UPF · PSEUDO_SHA256 목록 안 (정본 이름 넷 · 입력에 ATOMIC_SPECIES · 폴더에 정본 목록)
            ups7 = [("Cl", "cl_pbe_v1.4.uspp.F.UPF"), ("Li", "li_pbe_v1.4.uspp.F.UPF"), ("P", "P.pbe-n-rrkjus_psl.1.0.0.UPF"), ("S", "s_pbe_v1.4.uspp.F.UPF")]
            op7, ip7 = os.path.join(jd7, "03_gb_relax.out"), os.path.join(jd7, "03_gb_relax.in")
            sp_card7 = "ATOMIC_SPECIES\n" + "".join(f"  {e}  1.0000  {u}\n" for e, u in ups7)
            in7 = "&SYSTEM\n    ibrav       = 0\n    nat         = 4\n    ntyp        = 4\n/\n" + sp_card7
            open(os.path.join(jd7, "PSEUDO_SHA256"), "w", encoding="utf-8").write(_pseudo_text())

            def qe7(paths, heads=None, summ="full", nl="\n"):
                """진짜 QE 7.4 꼴 (summary.f90 머리 줄 · PP 블록) — summ: full · no_ntyp (원소 수 줄만 뺌) · none (머리 줄 없음 = 가짜 시험 출력 꼴)."""
                hs = heads if heads is not None else [f"     PseudoPot. # {i + 1} for {e:<2s} read from file:" for i, (e, _) in enumerate(ups7)]
                t = ["", "     Program PWSCF v.7.4.1 starts on 16Dec2026", "", "     number of atoms/cell      =            4"]
                if summ == "full":
                    t.append("     number of atomic types    =            4")
                if summ in ("full", "no_ntyp"):
                    t += ["     number of electrons       =        32.00", "     kinetic-energy cutoff     =      52.0000  Ry"]
                for h, pth in zip(hs, paths):
                    t += ["", h, f"     {pth}", "     MD5 check sum: 0123456789abcdef0123456789abcdef", "     Pseudo is Ultrasoft, Zval =  7.0"]
                return nl.join(t + ["", "   JOB DONE.", ""])

            def pp7(text, jdir=jd7, inp=in7):
                with open(op7, "w", encoding="utf-8", newline="") as fh:
                    fh.write(text)
                with open(ip7, "w", encoding="utf-8") as fh:
                    fh.write(inp)
                return _pp_source_reasons(op7, jdir, ip7)

            good7 = [f"~/work/ibb_jobs/gbrlx111_510111/pseudo_local/{u}" for _, u in ups7]
            phys7 = [f"{jd7}/pseudo_local/{u}" for _, u in ups7]
            chk("GL R7 양성 가린 꼴 (~/work/ibb_jobs/<이 잡>/pseudo_local) · 실제 경로 꼴 · CRLF · 경로 뒤 빈칸 — 까닭 없음",
                pp7(qe7(good7)) == [] and pp7(qe7(phys7)) == [] and pp7(qe7(good7, nl="\r\n")) == [] and pp7(qe7([x + "  " for x in good7])) == [])
            sp7 = [[f"     PseudoPot.  # {i + 1} for {e:<2s} read from file:" for i, (e, _) in enumerate(ups7)],
                   [f"     PseudoPot.#{i + 1} for {e:<2s} read from file:" for i, (e, _) in enumerate(ups7)],
                   [f"     PseudoPot. #{i + 10} for {e:<2s}  read from file:  " for i, (e, _) in enumerate(ups7)]]
            chk("GL R7 양성 'PseudoPot.  #' · 'PseudoPot.#1' · '#10' (nt ≥ 10 꼴) · 끝 빈칸 — 빈칸 너그럽게 읽고 까닭 없음",
                all(pp7(qe7(good7, heads=h)) == [] for h in sp7))
            old7 = [f"~/work/pseudo/{u}" for _, u in ups7]
            chk("GL R7 음성 빈칸 바뀐 머리 셋 + 옛 실행기 경로 (~/work/pseudo) — 셋 다 'PP출처≠pseudo_local(pseudo)' (전 판은 셋 다 통과)",
                all(pp7(qe7(old7, heads=h)) == ["PP출처≠pseudo_local(pseudo)"] for h in sp7))
            chk("GL R7 음성 한 줄 PP (경로를 머리 줄에 붙임) — 'PP줄꼴깨짐(머리4·읽음0)' · 'PP줄수0≠원소수4'",
                pp7(qe7(good7).replace(" read from file:\n     ~", " read from file: ~")) == ["PP줄꼴깨짐(머리4·읽음0)", "PP줄수0≠원소수4"])
            chk("GL R7 음성 PP 하나의 경로가 빈 줄 뒤 — 'PP줄꼴깨짐(머리4·읽음3)' · 'PP줄수3≠원소수4'",
                pp7(qe7(good7).replace(" read from file:\n", " read from file:\n\n", 1)) == ["PP줄꼴깨짐(머리4·읽음3)", "PP줄수3≠원소수4"])
            chk("GL R7 음성 경로 뒤에 다른 글 — 'PP줄꼴깨짐(머리4·읽음3)' · 'PP줄수3≠원소수4'",
                pp7(qe7(good7[:3] + [good7[3] + " x"])) == ["PP줄꼴깨짐(머리4·읽음3)", "PP줄수3≠원소수4"])
            chk("GL R7 음성 PP 블록을 다 지움 (머리 줄은 남음) — 'PP줄수0≠원소수4'", pp7(qe7([])) == ["PP줄수0≠원소수4"])
            chk("GL R7 음성 PP 블록 + 'number of atomic types' 줄을 지움 (다른 머리 줄은 남음) — 입력 ntyp 로 'PP줄수0≠원소수4'",
                pp7(qe7([], summ="no_ntyp")) == ["PP줄수0≠원소수4"])
            chk("GL R7 음성 그 위에 입력에도 ntyp 가 없으면 — 'PP줄수0≠원소수?' (PP 블록이 하나는 있어야)",
                pp7(qe7([], summ="no_ntyp"), inp="&SYSTEM\n    nat = 4\n/\n") == ["PP줄수0≠원소수?"])
            chk("GL R7 못 하는 것 (못박음) — PP 머리 · summary 머리 줄이 다 없는 출력 (가짜 시험 출력 꼴) 은 수를 안 본다 · 까닭 없음",
                pp7(qe7([], summ="none")) == [])
            chk("GL R7 음성 PP 블록 셋 (원소 넷) — 'PP줄수3≠원소수4'", pp7(qe7(good7[:3])) == ["PP줄수3≠원소수4"])
            chk("GL R7 음성 출력 원소 수 4 · 입력 ntyp 3 (갈림) — 'PP줄수4≠원소수3/4'",
                pp7(qe7(good7), inp=in7.replace("ntyp        = 4", "ntyp        = 3")) == ["PP줄수4≠원소수3/4"])
            chk("GL R7 양성 입력 주석 '! ntyp = 3' · 다른 이름 'xntyp = 3' 은 안 본다 · 'nat=4, ntyp=4,' 한 줄 꼴도 읽는다",
                pp7(qe7(good7), inp="&SYSTEM\n! ntyp = 3\n    xntyp = 3\n    nat=4, ntyp=4,\n/\n" + sp_card7) == []
                and pp7(qe7([], summ="no_ntyp"), inp="&SYSTEM\n! ntyp = 3\n    xntyp = 3\n    nat=4, ntyp=4,\n/\n" + sp_card7) == ["PP줄수0≠원소수4"])
            lab7 = [("~/work/pseudo_local/{u}", "다른잡:work"),
                    ("~/work/ibb_jobs/gbrlx111_510999/pseudo_local/{u}", "다른잡:gbrlx111_510999"),
                    ("~/work/ibb_jobs/x/../gbrlx111_510111/pseudo_local/{u}", "점·빈칸경로"),
                    ("~/work/ibb_jobs/gbrlx111_510111/./pseudo_local/{u}", "점·빈칸경로"),
                    ("~/work/ibb_jobs//gbrlx111_510111/pseudo_local/{u}", "점·빈칸경로"),
                    ("work/ibb_jobs/gbrlx111_510111/pseudo_local/{u}", "상대경로"),
                    ("~user/work/ibb_jobs/gbrlx111_510111/pseudo_local/{u}", "상대경로"),
                    ("~/work/ibb_jobs/gbrlx111_510111/pseudo/{u}", "pseudo"),
                    ("/pseudo_local/{u}", "다른잡:?"),
                    ("/{u}", "?")]
            res_lab7 = [(lab, pp7(qe7([f.format(u=u) for _, u in ups7]))) for f, lab in lab7]
            chk("GL R7 음성 경로 꼴 열 (~/work/pseudo_local · 다른 잡 · '..' · '.' · '//' · 상대 · ~user · pseudo · 너무 짧음 둘) — 꼴마다 이름표 하나 "
                + str([r for lab, r in res_lab7 if r != [f"PP출처≠pseudo_local({lab})"]]),
                all(r == [f"PP출처≠pseudo_local({lab})"] for lab, r in res_lab7))
            chk("GL R7 음성 넷 중 하나만 다른 잡 — 그 이름표 하나",
                pp7(qe7(good7[:3] + ["~/work/ibb_jobs/gbrlx111_510999/pseudo_local/s_pbe_v1.4.uspp.F.UPF"])) == ["PP출처≠pseudo_local(다른잡:gbrlx111_510999)"])
            jl7 = os.path.join(T7, "ibb_jobs", "gbrlx111_510222")
            os.symlink(jd7, jl7)   # 이어 돌리기 (RUN_DIR) — 새 잡 이름 → 옛 폴더
            new7 = [f"~/work/ibb_jobs/gbrlx111_510222/pseudo_local/{u}" for _, u in ups7]
            chk("GL R7 양성 이어 돌리기 (새 이름 → 옛 폴더 링크) — 실행기가 찍는 실제 이름 · 링크 이름 꼴 둘 다 링크 경로로 받음 · 끝 '/' 도",
                pp7(qe7(phys7), jdir=jl7) == [] and pp7(qe7(new7), jdir=jl7) == [] and pp7(qe7(new7), jdir=jl7 + "/") == [])
            chk("GL R7 음성 링크 아닌 폴더에 남의 이름 (gbrlx111_510222) PP 줄 — '다른잡:gbrlx111_510222'",
                pp7(qe7(new7)) == ["PP출처≠pseudo_local(다른잡:gbrlx111_510222)"])
            chk("GL R7 양성 출력 없음 — 까닭 없음 (영수증 OUT 대조가 따로 거른다)", _pp_source_reasons(os.path.join(jd7, "없음.out"), jd7, ip7) == [])
            # 사후 검사 · 영수증 — 거부 원문
            open(os.path.join(jd7, "PSEUDO_SHA256"), "w", encoding="utf-8").write(_pseudo_text())
            open(os.path.join(jd7, "done.txt"), "w", encoding="utf-8").write("RC=4 WALL_S=1\n")
            pc7 = {}
            for nm7, tx7 in (("good", qe7(good7)), ("old", qe7(old7)), ("cut", qe7([], summ="no_ntyp"))):   # cut = 원소 수 줄도 지움 → 입력 ntyp 로
                pp7(tx7)
                _stamp_test_postcheck(jd7, "03_gb_relax", rc=4)
                pc7[nm7] = _verify_step_postcheck(jd7, "03_gb_relax", ip7, op7, done_rc=4)
            pfx7 = "03_gb_relax.postcheck — "
            chk("GL R7 사후 검사 — 이 잡 꼴 PP 통과 · 옛 경로는 옛 머리말 + [PP출처≠pseudo_local(pseudo)] · PP 블록 + 원소 수 줄 지움은 '꼴이 아니다' + 입력 ntyp 로 [PP줄수0≠원소수4] "
                + str(pc7),
                pc7["good"] == (True, None)
                and pc7["old"] == (False, pfx7 + "출력의 PP 를 pseudo_local 밖에서 읽었다 (실행기 사후 검사가 아니다 · 손으로 만든 증명 거부) [PP출처≠pseudo_local(pseudo)]")
                and pc7["cut"] == (False, pfx7 + "출력의 PP 줄이 이 잡 실행기 꼴이 아니다 (실행기 사후 검사가 아니다 · 손으로 만든 증명 거부) [PP줄수0≠원소수4]"))
            os.remove(os.path.join(jd7, "03_gb_relax.postcheck"))
            open(os.path.join(jd7, "done.txt"), "w", encoding="utf-8").write("RC=0 WALL_S=1\n")
            rc7 = {}
            for nm7, tx7, inp7 in (("good", qe7(good7), in7), ("old", qe7(old7), in7), ("cut_noin", qe7([], summ="no_ntyp"), in7)):
                pp7(tx7, inp=inp7)
                _stamp_test_receipt(jd7, "03_gb_relax")
                r7 = _check_runner_status(jd7, ["03_gb_relax"])
                rc7[nm7] = (r7["pass"], r7["mode"], r7["receipts"].get("03_gb_relax"))
            chk("GL R7 영수증 (여기) — 이 잡 꼴 PP 통과 · 옛 경로 'PP출처≠pseudo_local(pseudo)' · PP 블록 + 원소 수 줄 지움은 입력 ntyp 로 'PP줄수0≠원소수4' " + str(rc7),
                rc7 == {"good": (True, "receipt", "ok"), "old": (False, "receipt_failed", "PP출처≠pseudo_local(pseudo)"),
                        "cut_noin": (False, "receipt_failed", "PP줄수0≠원소수4")})

            # ── 2026-12-16 리뷰 GL R8 — 구 러너 회수 폴더의 손 영수증 · 사후 검사 (--legacy_proof 와 상관없이) ──
            def leg8(nm, marker=LEGACY_COLLECT_FILE, files=("01_gb_relax.receipt",), stop=False):
                d8 = os.path.join(T7, "leg_" + nm)
                os.makedirs(d8)
                open(os.path.join(d8, "done.txt"), "w", encoding="utf-8").write("RC=0 WALL_S=1\n")
                open(os.path.join(d8, "PSEUDO_SHA256"), "w", encoding="utf-8").write(_pseudo_text())
                if marker:
                    open(os.path.join(d8, marker), "w", encoding="utf-8").write("x\n")
                for fn8 in files:
                    open(os.path.join(d8, fn8), "w", encoding="utf-8").write("STEP=01_gb_relax\nRC=0\n")
                if stop:
                    open(os.path.join(d8, "STOPPED.txt"), "w", encoding="utf-8").write("STOP 01_gb_relax rc=4\n")
                return d8

            r8 = {}
            for nm8, kw8, lp8 in (("collect", {}, None), ("collect_lp", {}, "/dev/null"), ("proof", {"marker": LEGACY_PROOF_FILE}, None),
                                  ("pc_only", {"files": ("02_open_relax.postcheck",)}, None), ("two", {"files": ("01_gb_relax.receipt", "02_open_relax.postcheck")}, "/dev/null")):
                rr8 = _check_runner_status(leg8(nm8, **kw8), ["01_gb_relax", "02_open_relax"], legacy_proof=lp8)
                r8[nm8] = (rr8["pass"], rr8["mode"], sorted(rr8["receipts"].items()), rr8["bad"])
            hb8 = "구러너폴더영수증(손으로만든증명거부)"
            chk("GL R8 음성 구 러너 회수 폴더 (collect · 증명 표지) 의 손 영수증 · 사후 검사 — legacy_hand_receipt · pass False (--legacy_proof /dev/null 을 줘도) " + str(r8),
                r8["collect"] == (False, "legacy_hand_receipt", [("01_gb_relax", "legacy_hand_receipt")], ["01_gb_relax.receipt:" + hb8])
                and r8["collect_lp"] == r8["collect"] and r8["proof"] == r8["collect"]
                and r8["pc_only"] == (False, "legacy_hand_receipt", [("02_open_relax", "legacy_hand_receipt")], ["02_open_relax.postcheck:" + hb8])
                and r8["two"] == (False, "legacy_hand_receipt", [("01_gb_relax", "legacy_hand_receipt"), ("02_open_relax", "legacy_hand_receipt")],
                                  ["01_gb_relax.receipt:" + hb8, "02_open_relax.postcheck:" + hb8]))
            n8 = {nm8: _check_runner_status(leg8(nm8, **kw8), ["01_gb_relax"])["mode"]
                  for nm8, kw8 in (("plain", {"marker": None}), ("empty", {"files": ()}), ("stop", {"stop": True}))}
            chk("GL R8 대조 — 표지 없는 폴더의 영수증은 영수증 길 · 구 러너 폴더에 영수증이 없으면 오늘과 같다 · STOPPED 가 먼저 " + str(n8),
                n8 == {"plain": "receipt_failed", "empty": "missing_receipt_legacy", "stop": "stopped"})
            c8 = os.path.join(T7, "leg_carry")
            os.makedirs(c8)
            open(os.path.join(c8, LEGACY_COLLECT_FILE), "w", encoding="utf-8").write("x\n")
            ci8, co8 = os.path.join(c8, "01_gb_relax.in"), os.path.join(c8, "01_gb_relax.out")
            lc8 = {}
            lc8["no_rcp"] = _legacy_parent_carried("01_gb_relax", c8, ci8, co8, None, None, None)
            lc8["no_rcp_lp"] = _legacy_parent_carried("01_gb_relax", c8, ci8, co8, None, None, "/dev/null")
            open(os.path.join(c8, "01_gb_relax.receipt"), "w", encoding="utf-8").write("STEP=01_gb_relax\nRC=0\n")
            lc8["rcp"] = _legacy_parent_carried("01_gb_relax", c8, ci8, co8, None, None, None)
            lc8["rcp_lp"] = _legacy_parent_carried("01_gb_relax", c8, ci8, co8, None, None, "/dev/null")
            os.remove(os.path.join(c8, "01_gb_relax.receipt"))
            open(os.path.join(c8, LEGACY_PROOF_FILE), "w", encoding="utf-8").write("{}\n")
            lc8["proof"] = _legacy_parent_carried("01_gb_relax", c8, ci8, co8, None, None, None)
            lc8["proof_lp"] = _legacy_parent_carried("01_gb_relax", c8, ci8, co8, None, None, "/dev/null")
            p8 = os.path.join(T7, "plain_carry")
            os.makedirs(p8)
            open(os.path.join(p8, "01_gb_relax.receipt"), "w", encoding="utf-8").write("STEP=01_gb_relax\nRC=0\n")
            lc8["plain"] = _legacy_parent_carried("01_gb_relax", p8, ci8, co8, None, None, None)
            lc8["plain_lp"] = _legacy_parent_carried("01_gb_relax", p8, ci8, co8, None, None, "/dev/null")
            hr8 = ("legacy_hand_receipt", ["carried:01_gb_relax:" + hb8])
            chk("GL R8 옮겨 온 부모 — 구 러너 폴더 손 영수증은 --legacy_proof 와 상관없이 거부 · 영수증 없으면 오늘과 같다 (증명 파일 있으면 증명 길 · --legacy_proof 면 None) "
                + str(lc8),
                lc8["rcp"] == hr8 and lc8["rcp_lp"] == hr8 and lc8["no_rcp"] is None and lc8["no_rcp_lp"] is None
                and isinstance(lc8["proof"], tuple) and lc8["proof"][0].startswith("legacy_parent_proof_failed(") and lc8["proof_lp"] is None
                and lc8["plain"] is None and lc8["plain_lp"] is None)

            # ── 2026-12-17 리뷰 GM P1-2 — 출력 PP 파일 이름 = 입력 원소별 UPF · PSEUDO_SHA256 목록 (가림은 파일 이름을 안 바꾼다 · 가린 회수본에서도 본다) ──
            pl9 = os.path.join(jd7, "PSEUDO_SHA256")
            dup9 = [f"     PseudoPot. # {i + 1} for {e:<2s} read from file:" for i, e in enumerate(("Cl", "Cl", "P", "S"))]
            gm9 = {"good": pp7(qe7(good7)),
                   "wrong_file": pp7(qe7(good7).replace("cl_pbe_v1.4.uspp.F.UPF", "OTHER.UPF")),   # Codex GM P/proof.py 'wrong_file' (출력만 · 전 판 통과)
                   "swap": pp7(qe7([good7[1], good7[0]] + good7[2:])),                              # Cl ↔ Li 파일 (경로 · 수는 맞음)
                   "dup": pp7(qe7([good7[0], good7[0]] + good7[2:], heads=dup9)),                   # 'for Cl' 블록 둘 · 둘 다 Cl 파일 (수 · 파일 이름은 맞음)
                   "dup_species": pp7(qe7(good7), inp=in7.replace("ATOMIC_SPECIES\n", "ATOMIC_SPECIES\n" + f"  Cl  1.0000  {ups7[0][1]}\n")),   # 입력 카드에 Cl 두 줄
                   "no_species": pp7(qe7(good7), inp="&SYSTEM\n    ntyp        = 4\n/\n"),
                   "two_cards": pp7(qe7(good7), inp=in7 + sp_card7),
                   "list_out": pp7(qe7([x.replace("cl_pbe_v1.4.uspp.F.UPF", "OTHER.UPF") for x in good7]),
                                   inp=in7.replace("cl_pbe_v1.4.uspp.F.UPF", "OTHER.UPF"))}               # 입력 · 출력은 맞고 목록 밖
            pp7(qe7(good7))
            gm9["no_in_arg"] = _pp_source_reasons(op7, jd7)
            pl_txt9 = open(pl9, encoding="utf-8").read()
            os.remove(pl9)
            gm9["no_list"] = pp7(qe7(good7))
            open(pl9, "w", encoding="utf-8").write(pl_txt9 + "garbage line\n")
            gm9["bad_list"] = pp7(qe7(good7))
            open(pl9, "w", encoding="utf-8").write("# 시험 주석\n\n" + pl_txt9)
            gm9["list_comment"] = pp7(qe7(good7))   # 주석 · 빈 줄은 건너뛴다 (_check_pseudo_file 과 같다)
            open(pl9, "w", encoding="utf-8").write(pl_txt9)
            want9 = {"good": [], "wrong_file": ["PP파일≠입력원소(Cl)", "PP파일≠PSEUDO_SHA256"], "swap": ["PP파일≠입력원소(Cl,Li)"],
                     "dup": ["PP파일≠입력원소(Cl)"], "dup_species": ["PP원소대조불가(입력ATOMIC_SPECIES)"], "no_species": ["PP원소대조불가(입력ATOMIC_SPECIES)"], "two_cards": ["PP원소대조불가(입력ATOMIC_SPECIES)"],
                     "list_out": ["PP파일≠PSEUDO_SHA256"], "no_in_arg": ["PP원소대조불가(입력ATOMIC_SPECIES)"], "no_list": ["PP목록못읽음"],
                     "bad_list": ["PP목록못읽음"], "list_comment": []}
            chk("GM P1-2 PP 파일 이름 — 맞는 꼴 통과 · 출력만 다른 파일 (Codex wrong_file) · 원소 바꿈 · 같은 원소 블록 둘 · 입력 카드 원소 겹침 · 카드 없음/둘 · 목록 밖 · 입력 안 줌 · 목록 없음/꼴 깨짐 → 까닭 "
                + str({k: v for k, v in gm9.items() if v != want9[k]}), gm9 == want9)
            open(os.path.join(jd7, "done.txt"), "w", encoding="utf-8").write("RC=0 WALL_S=1\n")
            pp7(qe7(good7).replace("cl_pbe_v1.4.uspp.F.UPF", "OTHER.UPF"))
            _stamp_test_receipt(jd7, "03_gb_relax")
            r9 = _check_runner_status(jd7, ["03_gb_relax"])
            chk("GM P1-2 영수증 (여기) — 출력만 다른 PP 파일 (값은 다 맞춤) → 'PP파일≠입력원소(Cl),PP파일≠PSEUDO_SHA256' · 실행기 불통 " + str(r9["receipts"]),
                r9["pass"] is False and r9["receipts"].get("03_gb_relax") == "PP파일≠입력원소(Cl),PP파일≠PSEUDO_SHA256")
            os.remove(os.path.join(jd7, "03_gb_relax.receipt"))

            # ── 2026-12-17 리뷰 GM P2-e — 손 증명 (--legacy_proof) 길 앞에서 부모 · 이 폴더의 영수증 · 사후 검사 (어느 단계든) 거부 ──
            c9 = os.path.join(T7, "gm_leg_pc")
            os.makedirs(c9)
            open(os.path.join(c9, LEGACY_COLLECT_FILE), "w", encoding="utf-8").write("x\n")
            open(os.path.join(c9, "01_gb_relax.postcheck"), "w", encoding="utf-8").write("STEP=01_gb_relax\nRC=4\n")   # Codex GM P/proof.py — 402147 사본 + 01 .postcheck
            ci9, co9 = os.path.join(c9, "01_gb_relax.in"), os.path.join(c9, "01_gb_relax.out")
            e9 = {"auto": _legacy_parent_carried("01_gb_relax", c9, ci9, co9, None, None, None),
                  "manual": _legacy_parent_carried("01_gb_relax", c9, ci9, co9, None, None, "/dev/null")}
            os.remove(os.path.join(c9, "01_gb_relax.postcheck"))
            open(os.path.join(c9, "02_open_relax.receipt"), "w", encoding="utf-8").write("STEP=02_open_relax\nRC=0\n")
            e9["other_rcp_manual"] = _legacy_parent_carried("01_gb_relax", c9, ci9, co9, None, None, "/dev/null")
            chk("GM P2-e 음성 구 러너 부모에 01 .postcheck · 다른 단계 영수증 — 자동 · --legacy_proof 둘 다 손 증명 길 (None) 전에 legacy_hand_receipt (전 판은 None) " + str(e9),
                all(v == hr8 for v in e9.values()))
            chk("GM P2-e _runner_records — 못 읽는 폴더는 ['?'] (있는 것으로 · 손 증명 길을 열지 않는다) · .receipt · .postcheck 둘 다 셈",
                _runner_records(os.path.join(T7, "없는폴더")) == ["?"] and _runner_records(c9) == ["02_open_relax.receipt"]
                and (open(os.path.join(c9, "01_gb_relax.postcheck"), "w").close() or _runner_records(c9) == ["01_gb_relax.postcheck", "02_open_relax.receipt"]))
            h9 = os.path.join(T7, "gm_here")
            n9 = os.path.join(T7, "gm_parent")
            os.makedirs(h9)
            os.makedirs(n9)
            for d9 in (h9, n9):
                open(os.path.join(d9, "done.txt"), "w", encoding="utf-8").write("RC=0 WALL_S=1\n")
                open(os.path.join(d9, "PSEUDO_SHA256"), "w", encoding="utf-8").write(_pseudo_text())
            cc9 = [("01_gb_relax", n9, os.path.join(n9, "01_gb_relax.in"), os.path.join(n9, "01_gb_relax.out"))]
            rn9 = _check_runner_status(h9, [], legacy_proof=None, carried_checks=cc9)            # 대조 — 손 증명 안 줌: 오늘과 같이 '영수증없음'
            rl9 = _check_runner_status(h9, [], legacy_proof="/dev/null", carried_checks=cc9)     # 대조 — 기록 없는 부모: 손 증명 검증으로 간다 (거기서 거부)
            open(os.path.join(n9, "02_open_relax.postcheck"), "w", encoding="utf-8").write("STEP=02_open_relax\nRC=4\n")   # 현행 실행기 꼴 부모 (표지 없음) 의 다른 단계 기록
            rc9 = _check_runner_status(h9, [], legacy_proof="/dev/null", carried_checks=cc9)
            open(os.path.join(h9, "02_open_relax.postcheck"), "w", encoding="utf-8").write("STEP=02_open_relax\nRC=4\n")
            rh9 = _check_runner_status(h9, ["01_gb_relax"], legacy_proof="/dev/null")
            chk("GM P2-e 음성 손 증명 길 — 옮겨 온 부모 (표지 없음) 에 다른 단계 .postcheck → 'legacy_hand_receipt' · 이 폴더에 .postcheck → mode legacy_hand_receipt (전 판은 손 증명 검증으로 넘어감) · "
                "대조: 손 증명 안 줌 = '영수증없음' · 기록 없는 부모 = 손 증명 검증 (legacy_failed) "
                + str((rn9["receipts"], rl9["receipts"], rc9["receipts"], rc9["bad"], rh9["mode"], rh9["bad"])),
                rn9["receipts"].get("carried:01_gb_relax") == "missing" and rn9["bad"] == ["carried:01_gb_relax:영수증없음"]
                and str(rl9["receipts"].get("carried:01_gb_relax")).startswith("legacy_failed(") and rl9["bad"] == ["carried:01_gb_relax:구러너증명실패"]
                and rc9["pass"] is False and rc9["receipts"].get("carried:01_gb_relax") == "legacy_hand_receipt"
                and rc9["bad"] == ["carried:01_gb_relax:부모실행기기록있음(손증명거부)"]
                and rh9["mode"] == "legacy_hand_receipt" and rh9["pass"] is not True and rh9["bad"] == ["02_open_relax.postcheck:실행기기록있음(손증명거부)"])

            # ── 2026-12-17 리뷰 GM P2-g — GB_RELAX_LEDGER 는 시험 스위치 (GB_RELAX_LEDGER_TEST_ONLY=1) 와 같이만 · 공식 발급 · 기록은 거부 ──
            o9 = os.path.join(T7, "other_ledger.json")
            env9 = (os.environ.get("GB_RELAX_LEDGER"), os.environ.get(LEDGER_TEST_SWITCH))
            try:
                os.environ["GB_RELAX_LEDGER"] = o9
                os.environ.pop(LEDGER_TEST_SWITCH, None)
                g9 = [raises(_stage2_ledger_path), raises(_read_stage2_ledger), raises(lambda: _write_stage2_ledger({"reruns": {}, "stress": {}}))]
                os.environ[LEDGER_TEST_SWITCH] = "0"
                g9.append(raises(_stage2_ledger_path))
                os.environ[LEDGER_TEST_SWITCH] = "1"
                p9 = _stage2_ledger_path()
            finally:
                for k9, v9 in zip(("GB_RELAX_LEDGER", LEDGER_TEST_SWITCH), env9):
                    if v9 is None:
                        os.environ.pop(k9, None)
                    else:
                        os.environ[k9] = v9
            chk("GM P2-g 음성 GB_RELAX_LEDGER (시험 스위치 없음 · '0') — 장부 경로 · 읽기 · 쓰기 다 'GB_RELAX_LEDGER 가 있다' 로 거부 · 쓴 것 없음 · 스위치 '1' 이면 그 경로 (시험 전용) "
                + str([m[:40] if m else m for m in g9]),
                all(m is not None and "GB_RELAX_LEDGER 가 있다" in m for m in g9) and not os.path.exists(o9) and p9 == o9)

            # ── 2026-12-17 리뷰 GM P1-3 — 합 = math.fsum (판 무관) · c-scan 가지 문턱 바로 아래 · 같음 · 위 (출력 좌표 10 자리 = 1e-10 Å) · 기록 정밀도 ──
            m9 = [[16.0, 0.0, 0.0], [0.0, 16.0, 0.0], [0.0, 0.0, 32.0]]
            q0 = [[0.0, 0.0, 4.0 + i] for i in range(11)]
            q1 = [[0.0, 0.0, 4.0 + i + (1.0 if i == 0 else 2.0 ** -27)] for i in range(11)]   # 제곱 1 · 2^-54 ×10 — 3.11 내장 sum 은 작은 항을 다 잃는다
            rm9 = _rmsd(m9, q0, q1)
            chk(f"GM P1-3 _rmsd 제곱합 = math.fsum (판 무관 · 3.11 내장 sum 이면 sqrt(1/11)) — {rm9[0]!r}",
                rm9[0] == math.sqrt(math.fsum([1.0] + [2.0 ** -54] * 10) / 11) and rm9[0] != math.sqrt(1.0 / 11) and rm9[1] == 1.0)
            r9c = []
            for z9 in (10.0, 22.0):
                for e9c, y9, d9c in (("P", 6, 0), ("S", 8, 0), ("S", 4, 0), ("S", 6, 2), ("S", 6, -2), ("S", 1, 0), ("Cl", 13, 0),
                                     ("Li", 2, 3), ("Li", 2, -3), ("Li", 9, 3), ("Li", 9, -3), ("Li", 12, 3), ("Li", 12, -3)):
                    r9c.append((e9c, [0.0, float(y9), z9 + d9c]))   # Codex GM P/m5.py 26 원자 (P–S 2 Å · 두 반쪽)
            in9 = write_relax_input("01_g", m9, r9c, 0.0, [1, 1, 1])

            def cs9(q):
                o = _fake_relax_out([e for e, _ in r9c], [(-10.0, 0.05, 0.0), (-10.0, 0.01, 0.0)], final_pos=q, mid_pos=q, stress=False, cell=m9,
                                    init_pos=[p for _, p in r9c])
                v = _cscan_branch_check(o, in9, m9, 1.0, ref_gb=(m9, r9c))
                return v["pass"], v["rmsd_A"], v["max_disp_A"], v["why"]
            half9 = lambda d: [[d if i < 13 else -d, p[1], p[2]] for i, (_, p) in enumerate(r9c)]                        # noqa: E731 — 반쪽마다 ±d (x)
            two9 = lambda d, t=0.0: [[t + (d if i == 7 else (-d if i == 20 else 0.0)), p[1], p[2]] for i, (_, p) in enumerate(r9c)]   # noqa: E731 — Li 둘 ±d · 모두 t
            why_r9 = ["아핀 스케일 대비 RMSD 0.400 Å > 0.4 Å (가지 이탈)"]
            why_m9 = ["아핀 스케일 대비 최대 원자 변위 0.800 Å > 0.8 Å (가지 이탈)"]
            b9 = {"rmsd_below": cs9(half9(0.4 - 1e-10)), "rmsd_equal": cs9(half9(0.4)), "rmsd_above": cs9(half9(0.4 + 1e-10)),
                  "max_below": cs9(two9(0.8 - 1e-10)), "max_equal": cs9(two9(0.8)), "max_above": cs9(two9(0.8 + 1e-10)),
                  "max_equal_t": cs9(two9(0.8, 0.24)), "max_above_t": cs9(two9(0.8 + 1e-10, 0.24))}
            wb9 = {"rmsd_below": (True, 0.4, 0.4, []), "rmsd_equal": (True, 0.4, 0.4, []), "rmsd_above": (False, 0.4, 0.4, why_r9),
                   "max_below": (True, 0.22188, 0.8, []), "max_equal": (True, 0.22188, 0.8, []), "max_above": (False, 0.22188, 0.8, why_m9),
                   "max_equal_t": (True, 0.22188, 0.8, []), "max_above_t": (False, 0.22188, 0.8, why_m9)}
            chk("GM P1-3 c-scan 가지 문턱 (RMSD 0.4 · 최대 0.8 그대로) — 바로 아래 · 같음 통과 · 바로 위 탈락 · 면내 강체 이동 0.24 Å 를 뺀 같음 통과 (변위 평균 fsum) · "
                "기록 rmsd_A · max_disp_A 는 6 자리라 경계 위도 0.4 · 0.8 로 적힌다 (판정은 반올림 전 값) " + str({k: v for k, v in b9.items() if v != wb9[k]}), b9 == wb9)
            # ── 2026-12-17 리뷰 GN P1-3 — 3 축 변위 경계 (Codex GN P/m5.py 입력 지문 b164107162e5… · 26 원자 · 반쪽마다 ±v) — 노름 안 _dot 의 3 성분 합도 fsum ──
            xyz9 = lambda v: [[t + w * (1.0 if i < 13 else -1.0) for t, w in zip(p, v)] for i, (_, p) in enumerate(r9c)]   # noqa: E731
            b9x = {"xyz_below": cs9(xyz9((0.0096, 0.38911999, 0.09216))), "xyz_equal": cs9(xyz9((0.0096, 0.38912, 0.09216))),
                   "xyz_above": cs9(xyz9((0.0096, 0.38912001, 0.09216)))}
            wb9x = {"xyz_below": (True, 0.4, 0.4, []), "xyz_equal": (True, 0.4, 0.4, []), "xyz_above": (False, 0.4, 0.4, why_r9)}
            d9x = (_dot([1e16, 1.0, -1e16], [1.0, 1.0, 1.0]), _norm([0.0096, 0.38912, 0.09216]).hex())
            chk("GN P1-3 c-scan 가지 문턱 3 축 (반쪽마다 ±(0.00960, 0.38912 ∓ 1e-8, 0.09216) Å · 문턱 그대로) — 바로 아래 · 같음 통과 · 바로 위 탈락 · "
                "_dot = math.fsum (판 무관 — 내장 sum 이면 3.11 에서 '같음' 이 탈락하고 [1e16, 1, -1e16] 합이 0) "
                + str(({k: v for k, v in b9x.items() if v != wb9x[k]}, d9x)),
                b9x == wb9x and d9x == (1.0, "0x1.999999999999ap-2"))
        finally:
            shutil.rmtree(T7, ignore_errors=True)
    finally:
        globals()["_repo_root"] = real_root
    print(f"selftest_relax5 {ok}/{ok + bad}")
    return bad == 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], allow_abbrev=False)
    ap.add_argument("cmd", nargs="?", choices=["prepare", "read", "r0-fill"])
    ap.add_argument("--src")
    ap.add_argument("--name")
    ap.add_argument("--out")
    ap.add_argument("--ref_wad", type=float)
    ap.add_argument("--dir")
    ap.add_argument("--json")
    ap.add_argument("--csv")
    ap.add_argument("--summary_csv")
    ap.add_argument("--d3", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--relax", action="store_true", help="2 단계 이완 길 (prepare · read)")
    ap.add_argument("--rerun", action="store_true", help="prepare: 카드 R1 다시 돌리기 (--from --tag --out · 한 번만)")
    ap.add_argument("--stress", action="store_true", help="prepare: R4 stress SCF (--from --out)")
    ap.add_argument("--after_oom", action="store_true", help="prepare --stress: stress OOM 뒤 4장 직접 탐침 (r0-fill) 강제")
    ap.add_argument("--cscan", action="store_true", help="prepare: R4 c × (1 ± 0.01) 두 점 (--from --stress_dir --out)")
    ap.add_argument("--from", dest="from_dir", help="prepare --rerun · --stress · --cscan: 끝난 잡 원자료 폴더 (저장소 안)")
    ap.add_argument("--tag", help="prepare --rerun: R1 을 못 넘은 상태")
    ap.add_argument("--stress_dir", help="read --relax · prepare --cscan: stress SCF 원자료 폴더")
    ap.add_argument("--cscan_dir", help="read --relax: c 두 점 원자료 폴더")
    ap.add_argument("--legacy_proof", help="read --relax: 구 러너(영수증 없음 · 예 402147) 독립 검증 JSON")
    ap.add_argument("--probe", help="r0-fill: R0 탐침 잡 폴더 (입력 폴더에서 옮긴 SHA256SUMS · r0_probe.txt)")
    ap.add_argument("--ngpu", type=int, help="r0-fill: 채울 장 수 (1–4 · 탐침 NGPU 와 같아야)")
    ap.add_argument("--source_repo", help="prepare --relax: 구조 출처 (저장소 @ 판 · 또는 만든 도구)")
    ap.add_argument("--boundary", help="prepare --relax: 입계 꼴 (글)")
    ap.add_argument("--gb_type", help="prepare --relax: 입계 메타 (받은 글 · 확인 안 함)")
    ap.add_argument("--reduce", choices=sorted(REDUCE_T), help="prepare --relax: 면내 반 이동 대칭으로 셀을 반으로")
    ap.add_argument("--control_ref", help="prepare --relax: 대조 잡 기준 (1 단계 원자료 폴더 · manifest + .in + .out)")
    ap.add_argument("--g2_borrow", help="prepare --relax: G2 를 빌릴 1 단계 봉인 판독 JSON")
    ap.add_argument("--rigid_deltas", type=float, nargs="*", default=[],
                    help="prepare --relax: 강체 점 δ (Å · scf · dipfield 없음 · δ 10 과 그 아래 점 · 개정 5 ②)")
    _PROTECTED_NAMES = frozenset({
        "manifest.json", "SHA256SUMS", "PSEUDO_SHA256", "R0.txt", "done.txt", "STOPPED.txt",
        "chain.log", "r0_gate.txt", "r0_probe.txt", "gpumem.csv", "node.txt", "running.txt",
        "rerun_ledger.json", "stress_ledger.json",
    })
    _PROTECTED_EXTS = (".in", ".out", ".err", ".receipt", ".postcheck", ".tainted", ".upf", ".cif", ".py", ".sh", ".sbatch")

    def _is_inside_dir(rp_path, dir_realpaths):
        for dr in dir_realpaths:
            try:
                if os.path.commonpath([rp_path, dr]) == dr:
                    return True
            except ValueError:
                continue
        return False

    def _inode_of(path):
        try:
            st = os.stat(path)
            return (st.st_dev, st.st_ino)
        except OSError:
            return None

    def _safe_unlink_outputs(paths, extra_protected=(), protected_dirs=()):
        prot = {os.path.realpath(x) for x in extra_protected if x}
        prot_inodes = {ino for x in extra_protected if x for ino in (_inode_of(x),) if ino is not None}
        pdirs = [os.path.realpath(x) for x in protected_dirs if x and os.path.isdir(x)]
        for p_ in paths:
            if not p_ or not os.path.lexists(p_):
                continue
            if os.path.isdir(p_) and not os.path.islink(p_):
                continue
            rp_ = os.path.realpath(p_)
            ino_ = _inode_of(p_)
            bn_ = os.path.basename(p_)
            rbn_ = os.path.basename(rp_)
            if (rp_ in prot or (ino_ is not None and ino_ in prot_inodes) or _is_inside_dir(rp_, pdirs)
                    or bn_ in _PROTECTED_NAMES or rbn_ in _PROTECTED_NAMES
                    or bn_.lower().endswith(_PROTECTED_EXTS) or rbn_.lower().endswith(_PROTECTED_EXTS)):
                continue
            try:
                os.unlink(p_)
            except OSError:
                pass

    _FLAG_ONLY_OPTS = frozenset(s for act in ap._actions if act.nargs == 0 for s in act.option_strings)
    _OUT_OPTS = frozenset({"--summary_csv", "--json"})
    _PROT_DIR_OPTS = frozenset({"--dir", "--stress_dir", "--cscan_dir"})
    _NEG_NUM_RE = re.compile(r"^-\d+(?:\.\d+)?(?:[eE][+-]?\d+)?$")

    def _looks_like_opt(tok):
        return tok == "--" or tok.startswith("--") or (tok.startswith("-") and len(tok) > 1 and not _NEG_NUM_RE.fullmatch(tok))

    def _parse_raw_argv_paths(argv):
        """파서 옵션 문법(allow_abbrev=False · 누락 인수 다음 옵션 오소비 금지)으로 출력·보호 경로를 분리 (GA P2-3)."""
        outs, prot, pdirs = [], [], []
        i, n = 0, len(argv)
        while i < n:
            tok = argv[i]
            if tok == "--":
                prot.extend(argv[i + 1:])
                break
            if tok.startswith("-") and "=" in tok:
                opt_name, _, opt_val = tok.partition("=")
                if opt_name in _OUT_OPTS:
                    outs.append(opt_val)
                else:
                    prot.append(opt_val)
                    if opt_name in _PROT_DIR_OPTS:
                        pdirs.append(opt_val)
                i += 1
                continue
            if tok.startswith("-") and tok != "-":
                if tok in _FLAG_ONLY_OPTS:
                    i += 1
                    continue
                if i + 1 < n and not _looks_like_opt(argv[i + 1]):
                    val = argv[i + 1]
                    if tok in _OUT_OPTS:
                        outs.append(val)
                    else:
                        prot.append(val)
                        if tok in _PROT_DIR_OPTS:
                            pdirs.append(val)
                    i += 2
                else:
                    i += 1
                continue
            if tok not in ("prepare", "read", "r0-fill"):
                prot.append(tok)
            i += 1
        return outs, prot, pdirs

    def _output_collision(out_pairs, extra_protected=(), protected_dirs=()):
        prot = {os.path.realpath(x) for x in extra_protected if x}
        prot_inodes = {ino for x in extra_protected if x for ino in (_inode_of(x),) if ino is not None}
        pdirs = [os.path.realpath(x) for x in protected_dirs if x and os.path.isdir(x)]
        seen_real = {}
        seen_inodes = {}
        for lbl, p_ in out_pairs:
            if not p_:
                continue
            if os.path.isdir(p_) and not os.path.islink(p_):
                return f"{lbl} 경로가 디렉터리다 ({p_})"
            rp_ = os.path.realpath(p_)
            ino_ = _inode_of(p_)
            bn_ = os.path.basename(p_)
            rbn_ = os.path.basename(rp_)
            if rp_ in prot or (ino_ is not None and ino_ in prot_inodes):
                return f"{lbl} 출력 경로가 보호된 입력/증명 파일과 충돌한다 ({p_})"
            if _is_inside_dir(rp_, pdirs):
                return f"{lbl} 출력 경로가 봉인/실행 입력 폴더 내부와 충돌한다 ({p_})"
            if (bn_ in _PROTECTED_NAMES or rbn_ in _PROTECTED_NAMES
                    or bn_.lower().endswith(_PROTECTED_EXTS) or rbn_.lower().endswith(_PROTECTED_EXTS)):
                return f"{lbl} 출력 경로가 보호된 파일명/확장자와 충돌한다 ({p_})"
            if rp_ in seen_real:
                return f"{lbl} 경로가 {seen_real[rp_]} 경로와 같다 ({p_})"
            if ino_ is not None and ino_ in seen_inodes:
                return f"{lbl} 경로가 {seen_inodes[ino_]} 와 같은 파일(하드링크)이다 ({p_})"
            seen_real[rp_] = lbl
            if ino_ is not None:
                seen_inodes[ino_] = lbl
        return None

    try:
        a = ap.parse_args()
    except SystemExit as se:
        if se.code not in (0, None):
            raw_av = sys.argv[1:]
            if "read" in raw_av and "--relax" in raw_av:
                raw_outs, raw_prot, raw_pdirs = _parse_raw_argv_paths(raw_av)
                _safe_unlink_outputs(raw_outs, extra_protected=raw_prot, protected_dirs=raw_pdirs)
        raise
    if a.selftest:
        r1 = selftest()
        r2 = selftest_relax()
        r3 = selftest_relax5()
        sys.exit(0 if (r1 and r2 and r3) else 1)
    modes = [k for k in ("relax", "rerun", "stress", "cscan") if getattr(a, k)]
    if len(modes) > 1:
        if a.cmd == "read" and a.relax:
            prot_m = (a.dir, a.stress_dir, a.cscan_dir, a.legacy_proof)
            pdirs_m = (a.dir, a.stress_dir, a.cscan_dir)
            _safe_unlink_outputs((a.summary_csv, a.json), extra_protected=prot_m, protected_dirs=pdirs_m)
        ap.error(f"--{' · --'.join(modes)} 는 같이 못 쓴다 (하나만)")

    def stop(e):
        print(f"멈춤 — {e} (파일 안 씀)", file=sys.stderr)
        sys.exit(2)
    if a.cmd == "r0-fill":
        if not (a.probe and a.dir and a.ngpu is not None):
            ap.error("r0-fill 은 --probe --dir --ngpu")
        try:
            rep = r0_fill(a.probe, a.dir, a.ngpu)
        except ValueError as e:
            stop(e)
        print(json.dumps(rep, ensure_ascii=False, indent=1))
        return
    if a.cmd == "prepare" and (a.rerun or a.stress or a.cscan):
        if not (a.from_dir and a.out) or (a.rerun and not a.tag) or (a.cscan and not a.stress_dir):
            ap.error("prepare --rerun 은 --from --tag --out · --stress 는 --from --out · --cscan 은 --from --stress_dir --out")
        try:
            if a.rerun:
                man = prepare_rerun(a.from_dir, a.tag, a.out)
            elif a.stress:
                man = prepare_stress(a.from_dir, a.out, after_oom=a.after_oom)
            else:
                man = prepare_cscan(a.from_dir, a.stress_dir, a.out)
        except ValueError as e:
            stop(e)
        here = [s["tag"] for s in man["states"] if s.get("run", "here") == "here"]
        frm = man['rerun']['of']['dir'] if a.rerun else man['source']['dir']
        carry = (man['states'][[s['tag'] for s in man['states']].index(man['rerun']['new_tag'])]['rerun_of']['carry'] if a.rerun
                 else man['source']['carry'])
        print(f"{man['name']}: {man['mode']} · 입력 {here} · 출처 {frm} · 넘긴 좌표 {carry.get('source') or carry.get('note')}"
              + (f" (블록 {carry.get('carried_block')} · 뒤에 안 쓴 블록 {carry.get('skipped_incomplete_after')})" if a.rerun and carry.get('carried_block') else "")
              + (f" · 다시 돌리기 {man['rerun']['count']}/{man['rerun']['max']}" if a.rerun else ""))
        return
    if a.cmd == "prepare" and a.relax:
        if not (a.src and a.name and a.out):
            ap.error("prepare --relax 는 --src --name --out --source_repo --boundary")
        try:
            man = prepare_relax(a.src, a.name, a.out, a.source_repo, a.boundary, ref_wad=a.ref_wad, reduce=a.reduce,
                                control_ref=a.control_ref, g2_borrow=a.g2_borrow, rigid_deltas=tuple(a.rigid_deltas), gb_type=a.gb_type)
        except ValueError as e:
            stop(e)
        red = man["reduction"]
        print(f"{a.name}: 원자 {man['nat']}{' (원 ' + str(red['nat_source']) + ' · 최악 ' + str(red['worst_A']) + ' Å)' if red else ''} · "
              f"넓이 {man['area_A2']:.3f} Å² · c0 {man['c0_A']:.3f} Å · k {man['k']} · 상태 {[s['tag'] for s in man['states']]} · "
              f"쌍극자 구간 {man['dipole_open']['region_A']} Å (핵까지 {min(man['dipole_open']['clearance_A'].values()):.2f} Å) · "
              f"대조 {len((man['control'] or {}).get('pairs', []))} 쌍 · G2 {man['g2']['source']} · W^rigid {man['w_rigid']['source']}"
              + (f" · QE 대칭 기대 {sorted(set(man['symmetry_check']['expected'].values()))}" if man.get("symmetry_check") else ""))
        return

    if a.cmd == "read" and a.relax:
        prot_args = (a.dir, a.stress_dir, a.cscan_dir, a.legacy_proof)
        prot_dirs = (a.dir, a.stress_dir, a.cscan_dir)
        if not a.dir or a.csv:
            _safe_unlink_outputs((a.summary_csv, a.json), extra_protected=prot_args, protected_dirs=prot_dirs)
            ap.error("read --relax 는 --dir (점 CSV --csv 는 강체 곡선에만)")
        out_check_pairs = [
            ("--json", a.json),
            ("--summary_csv", a.summary_csv),
        ]
        col_why = _output_collision(out_check_pairs, extra_protected=prot_args, protected_dirs=prot_dirs)
        if col_why:
            _safe_unlink_outputs((a.summary_csv, a.json), extra_protected=prot_args, protected_dirs=prot_dirs)
            ap.error(f"read --relax 출력 경로 충돌 거부: {col_why}")
        try:
            rep = read_relax(a.dir, a.d3, stress_dir=a.stress_dir, cscan_dir=a.cscan_dir, legacy_proof=a.legacy_proof)
            jtxt = json.dumps(rep, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
            vtxt = json.dumps({"verdict": rep["verdict"], "gates": rep["gates"]}, ensure_ascii=False, indent=1, allow_nan=False)
        except Exception as e:  # noqa: BLE001
            _safe_unlink_outputs((a.summary_csv, a.json), extra_protected=prot_args, protected_dirs=prot_dirs)
            print(f"멈춤 — {e}", file=sys.stderr)
            sys.exit(2)
        if a.json:
            try:
                _atomic_write_text(a.json, jtxt, encoding="utf-8")
            except OSError as e:
                _safe_unlink_outputs((a.summary_csv, a.json), extra_protected=prot_args, protected_dirs=prot_dirs)
                print(f"멈춤 — JSON 쓰기 실패 ({e})", file=sys.stderr)
                sys.exit(2)
        try:
            if a.summary_csv and not write_relax_summary_csv(rep, a.summary_csv):
                print(f"요약 CSV 안 씀 — W 가 없다 ({rep['verdict']})", file=sys.stderr)
        except Exception as e:  # noqa: BLE001
            _safe_unlink_outputs((a.summary_csv, a.json), extra_protected=prot_args, protected_dirs=prot_dirs)
            print(f"멈춤 — {e}", file=sys.stderr)
            sys.exit(2)
        print(vtxt)
        return
    if a.cmd == "prepare":
        if not (a.src and a.name and a.out):
            ap.error("prepare 는 --src --name --out")
        man = prepare(a.src, a.name, a.out, a.ref_wad)
        print(f"{a.name}: 원자 {man['nat']} · 넓이 {man['area_A2']:.3f} Å² · c0 {man['c0_A']:.3f} Å · 점 {len(man['points'])} · k 주 {man['points'][0]['k']} · 탐침 {man['points'][-1]['k']}")
    elif a.cmd == "read":
        if not a.dir:
            ap.error("read 는 --dir")
        rep = read(a.dir, a.d3)
        if a.json:
            open(a.json, "w").write(json.dumps(rep, ensure_ascii=False, indent=1, allow_nan=False) + "\n")
        for path, write, what in ((a.csv, write_points_csv, "점 CSV"), (a.summary_csv, write_summary_csv, "요약 CSV")):
            if path and not write(rep, path):
                print(f"{what} 안 씀 — 곡선이 없다 ({rep['verdict']})", file=sys.stderr)
        print(json.dumps({"verdict": rep["verdict"], "gates": rep["gates"]}, ensure_ascii=False, indent=1))
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
