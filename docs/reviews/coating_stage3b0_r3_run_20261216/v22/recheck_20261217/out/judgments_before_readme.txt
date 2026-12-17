# v2.2 재확인 판정 (실행 README §14 · v22/ 증거 · 커밋 본문을 읽기 전에 적음)
# 작성 시각 (UTC): 2026-12-17T10:58:57Z
# 근거 = 이 폴더 out/ 의 재현 출력 (v21 = 55fb4ba53 · v22 = 43b065b2f 사본에서 같은 구성 두 번)

N1 (R3RC-P101 · P1): 부분 닫힘
  - 이름 붙은 반례 B1a · B1b · B1c · B2a · B2b · B3 (domain_exit_info) · B4 (둘) = 모두 TECH_TOOL · 묶음 3B0_R3_TECH_HOLD · --verify-out rc 2
    (v21 = 3B0_R3_HOLD · rc 0) [직접 재현 · cx_v22_chain B 줄 · cx_suite]
  - 정직한 꼴 (사슬 + null 합) 은 v21 과 같은 부류 (A1-A7 · 실제 12칸 smoke S1 · S2) [직접 재현]
  - 남은 칸 (v21 에도 같은 결과 · 같은 부류 = 정직한 도구가 쓸 수 없는 기록이 TECH-arm -> 결정적 FAIL -> HOLD):
    (가) 분리되지 않은 원판의 per_disk_separation[i].separation_ke / separation_time (구성상 null) 에 core_return 기록 -> HOLD · rc 0 (C1 · C2)
    (나) 거꾸로 방향: 원인 기록 없이 합만 non-finite (관측 합 null + 커널 합 유한 F3 · 커널 sum_pos_blade null + 관측 유한 F4 · F5)
         · 위쪽 기록 없는 lone w_blade NaN (B6) -> HOLD
N2 (R3RC-P201 · P2): 닫힘 (FIRST_RUN_PIN_NOT_CURRENT + guide · rerun hint = RERUN_IN_LAST_SOFTWARE_ENV · CLI rc 2 한 줄 · 정직한 같은 핀 환경 교체는 그대로 허락 -> PASS)
N4 (R3RC-P302): 닫힘 (\Z 셋 · '\n' 꼴 거부 · 변이 M28-M30 · M34 잡힘)
N5 (R3RC-P303): 닫힘 (7.0 -> OBSERVER_INT_TYPE · 7 = 통과 · 정직한 smoke 영수증에 걸림 없음)
N6 (R3RC-P304): 닫힘 (요약 arms 에 env_notes · verify 통과 · 변이 M31-M33 잡힘)
(e) 1저자 결정: 닫힘 (일 전에 거부: run_attempt_problems · --env-change-check rc 2 + guide · 옛 환경 고친 핀 재실행은 허락)

정직한 기록 회귀: 없음 (판정 v21 과 같음 · --plan 3067 B · --check 3437 B sha256 v21 과 같음 · 동결 16 + 등록 초안 = 17/17 같음)
  (cx_records H5 의 바뀜 = 내 v2.1 하네스의 lone DWELL j_bn 이 정직한 꼴이 아니었음 · 정직한 꼴 A1 은 v21 과 같음)

새 결함 (v2.2 가 만든 것):
  RC2-01 (P3 · 드묾 · 부류 규약으로는 P2): 관측기 on_step 안에서 사슬 도중에 스케줄러 신호 (TerminationSignal) 가 오면
         (그 걸음에 non-finite 읽기가 있을 때) STEP_CHAIN_NO_W_B / NO_W_BLADE 또는 W_BLADE_NONFINITE_BUT_OBSERVED_SUM_FINITE
         -> TECH_TOOL · FIX_TOOL_NEW_PIN · 재실행 거부 · verify rc 2 (v21 = TECH_RESOURCE · RERUN_ONCE · 허락 · rc 0) · 묶음 판정은 둘 다 TECH_HOLD
         [직접 재현 · 실제 12칸 smoke S3 S4 S5 S8 · 묶음 cx_v22_rc01_suite]
  RC2-04 (P3 · 시험): 변이 34 중 4 생존 (M14 ratio_max_b · M15 max_jbn 문턱 · M17 P_dwell 창 · M20 domain_exit_info 아래 경로)
가벼운 시험 (v22 사본): 89 · OK · 건너뜀 1 · 67.8 s
