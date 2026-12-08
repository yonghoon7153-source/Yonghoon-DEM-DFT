# W_ad 요청문_03 (트랙 B · 안 1) 현황 — 12-08 · 읽기 전용 확인

- 작성 = 이 세션의 읽기 전용 조수 (Codex 아님 · agy 아님) 보고를 메인 세션이 줄인 것.
- 표지 = **[관찰]** 은 코드 · 기록을 읽어서 본 것이고 시험으로 확인하지 않았다.
- 열지 않은 것 = 팔별 강도 결과 (트랙 B 결과 README 12–34 행 · CSV 의 σ_init · σ_peak · G 열 · summary JSON 의 `main_arm_medians` · `paired_sensitivity_ratios`). 이 문서에는 QC 와 한정 등급 수만 적는다.
- 근거 파일: 사전등록 초안 r2 `docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md` · agy 재확인 `docs/reviews/agy_review_req03_trackB_r2_recheck_20261207.md` · 두 입자 시험 `scripts/req03_trackb_twosphere.py` + `docs/data/req03_trackb_twosphere_20261207/` · 펠릿 러너 `scripts/req03_trackb_pellet_runner.py` · 결과 `docs/data/req03_trackb_pellet_20261207/` · §5 표 `docs/data/req03_sec5_fracture_properties_20261207/` · 안 1 `docs/data/req03_se1um_mpm_20261207/` · agy 인계 `docs/collab/agy_to_claude/20261208-0030_req03-trackb54-se3p-wave1d-dft-handoff.md`.

## 1. 실제로 돈 것

| 실행물 | 언제 · 어디 | 상태 |
|---|---|---|
| 두 입자 시험 | 12-07 · agy 실무 창 (잡 번호 없음 · 바이너리 = B3 WSL 빌드와 같음) | 18/18 PASS (선택 사례 T9 는 돌지 않음) |
| 펠릿 54 런 | 12-07 · 로컬 일꾼 8 (기계 기록 없음 · §5 표 문구로 hit2 추정) · 런당 376–3,662 s · 합 9.29 h | 54 행 기록 · 개별 로그 · 궤적은 리포에 없음 (agy 보관) |
| 안 1 SE 단독 3D MPM | ibb 398363 | 10 MPa PASS (가압 끝 힘 균형 오차 15.8 % [관찰]) · 100 MPa PASS · 400 MPa = 제하 발산 → 무효 |

- 리포 기록으로는 두 입자 시험 · 54 런 모두 **1저자 실행 GO 와 사전등록 봉인 없이** 돌았다 (r2 초안 = "초안 · 봉인 아님").

## 2. 새로 본 문제 [관찰]

1. **횡응력 QC 분모** — 횡/종 비의 분자 `c_pvir` 가 빈 z 여유 6 µm 를 포함한 상자 부피로 나뉜다 → 비가 약 Lz/(Lz+6) ≈ 0.63 배로 작게 나온다.
   - 침대 부피로 다시 보면 최대 ≈ 1.5 %, 1 % 를 넘는 런이 ≈ 35/54 다.
   - `[정정 12-08 · REQ03B-XCHK-P1-01]` 이 35/54 는 실행 창 (첫 파단 직전의 뒤쪽 창 · E_eff 맞춤 창 앞쪽을 버림) 의 직접 초과 수다. 파단 전 동역학이 같은 부류로 묶으면 확정 초과 48/54 · N/A 6/54 · 통과 확인 0/54 다 (agy REQ03B-XCHK-1208 · 원장 `RQ3BX-P101` · 덧붙임 §4-1 표지).
   - 이 수치는 Lz ≈ 상자 가로 길이를 가정한 산술이다. 원 trace 는 리포에 없다.
   - ⇒ 인계 문서의 "QC 54/54 · 최대 0.954 %" 는 과대일 수 있다.
2. **에너지 장부 잔차 0.0** — 러너가 G_out 을 나머지로 정의해, G_out ≥ 0 이면 잔차가 늘 0 이다. 항등식이라 아무것도 거르지 않는다 (등록 §3-4 도 같은 정의).
3. **실행 직전 바뀐 정의 (등록 개정 없음 · `d94c55861`)**:

   | 항목 | 등록 | 실행 |
   |---|---|---|
   | 압축 파단 기록 간격 | 100 걸음 | 400 걸음 |
   | G_GB | 파단 순간 engpot 합 | Σ W_sep·A_b = 입력 에너지 (보고된 0.11–0.79 J/m² 는 입력 범위의 메아리일 수 있음) |
   | E_eff 맞춤 창 | 0 → 첫 파단 | ε ≤ 3×10⁻⁴ |
   | 횡 점검 창 | 등록 창 | 다른 창 |
   | 판독 시점 | 넷 (σ_init · σ_peak · 완전 분리 · 끝) | 둘 (σ_peak · 끝) |

- 한정 등급 수 (PASS 에 안 들어 있음): σ_peak 판독 = none 18 · qualified 23 · pure_bond_network 13 / 끝 판독 = pure_bond_network 53 / 압축 파단이 있는 런 53 · 첫 파단이 압축인 런 17 / 완전 분리 32/54 (G_eff 보고 가능한 런) / dt = 등록대로 /100 실패 → /200.
- 비교 문장 주의: Ning 2023 국부 입계 강도 91.1 ± 14.5 MPa (미세 외팔보 굽힘 응력) ↔ 트랙 B 단일 입계 75–143 MPa (결합 최대 견인) 는 **다른 양**이다. "맞춤 없이 같은 자릿수" 는 이 한정어 없이 쓰지 않는다.

## 3. §5 파괴 물성 표 ↔ litdb 정본 카드

- 값은 대체로 카드와 같다 (Song 2025 · Xie 2024 Table S3 · Kim 2024 · Var 2026 · Deng 2016).
- 고칠 것:
  - Song 2025 시험법 = 원판 CT + 혼합모드 보정 (표는 "Mode I") · ν 0.37 을 FE 에 넣음 (표는 "미보고").
  - C3-01 피로 "문헌 미보고" = 틀림 — `perera2024_fracture_toughening_solid_electrolytes_thesis` 에 LPSCl 미세 외팔보 아임계 피로가 있다 (ΔK_th · da/dN 이 없다는 것만 맞음).
  - 낡은 문장: "54 런 hit2 실행 예정" · "MPM 후속 예정" · "근거 litdb 65 편".
  - Xie 정본 카드 = `xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes` (1저자 12-07) — 초안 · 표는 옛 카드를 가리킨다.
  - [미확인] 표지가 필요한 판독: 입방 {110} · θ_GB · Σ (agy 판독) · Σ1 극성 반전 · Yu & Siegel (카드 없음) · Var 밀도 = ~10 µm 분말 한정.
- 표가 안 쓴 정본 카드: `ning2023_dendrite_initiation_propagation_li_ssb` · `perera2024_fracture_toughening_solid_electrolytes_thesis` · `damore2022_lpscl_symmetry_breaking_surface_energy_wulff_pbe0` · `jung2026_sio2_cosubstitution_mechanical_argyrodite` · Papakyriakou 2021 · 압력 이력 · BPM 선례 카드들.

## 4. 안 1 — 400 MPa

- ~250 MPa 까지 매끄럽다 → 상대밀도 70.16 % 에서 3 개 이상 장이 겹친 노드 44.24 % → 판 고정 유지에서 압력이 400 → 486 MPa 로 스스로 오름 → 제하에서 282 GPa 까지 발산 · 비유한 값 2,975 개로 걸음 124,020 에서 중단.
- 등록된 다음 단계 없음 · 원장 미등재.
- [관찰] 100 MPa 제하 뒤 상대밀도 50.5 % ≪ 실험 펠릿 (Var · 0.775 @ 100 MPa · 분모 1.64).

## 5. 1저자 결정 (요청자 보고 전)

1. 두 입자 시험 · 54 런의 실행 GO · 봉인 기록 — 했으면 날짜와 말을 r2 초안 끝에 한 줄로, 아니면 결과에 "봉인 전 개발 자료" 표지.
2. 사후에 바뀐 정의 · 판독 시점 → "사후 규칙 바꿈 (결과 뒤)" 덧붙임 등록 + G_GB (engpot) · 압축 파단 (100 걸음) · 횡 비 (침대 부피) 를 원 trace 로 다시 셈 (trace = agy 에 요청).
3. 한정 등급별 요약표 (등급이 다른 팔끼리 비교 = N/A).
4. 숫자 교차검증 — relay 규칙상 agy 실무 결과는 Codex 반박 창이 교차검증 (아직 안 함).
5. 이미 보낸 것 (리포 밖 · Fig1 · ZIP · §5 MD/CSV · 회신 MD) 의 사본 · 날짜를 리포에 남기고, 고친 §5 표 v2 (값 그대로 · 표지 · 출처 보강) 를 다시 보낼지.
6. θ 의존은 트랙 B 로 낼 수 없다 (Xie 화학량론 입계 셋 = 모두 Σ1) → "트랙 B 예비 · θ 미산정" 으로 보고 · 단일 입계 CSV 에 회전축 열 추가.
7. 안 1 400 MPa → 원장 P2 등재 · 요청자에게는 10 · 100 MPa 만 · 고압은 ≤ 300 MPa 로 다시 등록한 뒤.
- 요청3 에는 등록된 판정 열람 관문이 없다. 원장의 "판정 열람 GO" (`W23D-01`) 는 요청문_01 계열 W_ad 23 런의 별건이다.
