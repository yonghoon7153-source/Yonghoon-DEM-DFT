# Research Operations | 장기 프로젝트 운영 · 데이터 계약 · 재현성 규칙 (v3.1 FINAL)

**버전:** v3.1 FINAL · **기준일:** 2026-11-29 (KST)

## 1. 단계별 작업 계약 (Phase 0a → Phase 5)

| 단계 | 핵심 작업 | 산출물 | 종료 / 승인 게이트 |
|---|---|---|---|
| **P0a** | 인계 수신, 승인 D01–D10 확인, 잔여 `PARTIALLY VERIFIED` 5–7건 검증 계획 | `PHASE0_INTAKE_REVIEW.md` | 첫 세션 범위; L01–L05 입력 확인 |
| **P0b** | 유료 핵심 5–7편 원문 SI 정독, `MISSION_REQUIREMENTS.csv` 초기 확정 | `MISSION_REQUIREMENTS.csv`, `CLAIM_REGISTER.csv`, `RESEARCH_GAP.md` | 미확인 `NR` vs `VERIFIED` 완전 분리 |
| **P0c** | TC3-ME-065 매뉴얼·더미 지그 $P(T)$·열평형 $t_{\text{eq}}$·기준 셀 확정 | `EQUIPMENT_VALIDATION.md`, `REFERENCE_CELL.md`, 승인된 6–12셀 Pilot DOE | 시설 안전 승인 및 기준 셀 CV 확인 |
| **P1** | Tier 1 6–12셀 Pilot 실행 및 검출한계·통계 검정력 산출 | `DOE_MATRIX.csv`, raw data, `PILOT_REPORT.md` | 효과 크기 확인 후 Tier 2 확장 승인 |
| **P2** | Tier 2 메커니즘 분리(DOE B/C/D) + K0–K3 소규모 계산 벤치마크 | `MECHANISM_REPORT.md`, `COMPUTE_PLAN.md`, validation log | 독립 검증 통과 시 K4 진입 |
| **P3** | 소수 후보(2–5개) 소재/계면/저압 최적화 및 동일 DOE 재시험 | 후보 비교표, 1차 논문 원고 초안 | 반복성·배치 재현성 확인 |
| **P4** | LIB 및 경쟁 ESS 대비 동일 임무 조건 시스템 열·질량·에너지 비교 | `SYSTEM_TRADEOFF.md` | 파라메트릭 순이득·불확도 공개 |
| **P5** | (별도 승인 시) 외부 −80°C/TVAC·방사선 PKA(K5)·비행 적합성 협력 | 외부 협력 계획서 | 안전·법적·예산 별도 승인 |

## 2. 문헌 및 탐색적 코퍼스 관리 규칙
- v3.0의 `literature_matrix_v2.csv`(79행), `openalex_prisma_clean_v3.csv`(266행; Excel 필터 208행), `openalex_systematic_corpus_v3.csv`(770행)는 원본 읽기 전용 아카이브로 보존한다.
- 체계적 문헌 선정(PRISMA) 요건 충족 전까지 두 OpenAlex 파일은 **탐색적 문헌 코퍼스**로만 취급한다. 추후 체계적 문헌고찰이 필요할 때 포함/배제 기준, 동의어, 원시 검색 로그, 이중 스크리닝 결과를 신규 버전으로 작성한다.
- DOI·HTTP-200·API 일치는 `METADATA ONLY (E1)`로만 기록하고, 원문 표·그림·시험 조건을 직접 대조한 경우에만 `VERIFIED (E3–E4)`로 승격한다.

## 3. 표준 데이터 스키마
- **Claim Register:** `claim_id,topic,existing_claim,actual_source,doi_or_official_url,page_fig_table_section,actual_test_conditions,what_source_supports,validity_of_prior_interpretation,contradictory_evidence,revision_recommendation,verification_status`
- **Condition Record:** `condition_id,paper_id,cell_config,SE_composition,CAM,anode,CAM_loading_mg_cm2,SE_thickness_um,operating_mode,temp_actual_C,storage_h,SOC_pct,DoD_pct,C_rate,forming_pressure_MPa,stack_pressure_MPa,cycle_count,capacity_recovery_pct,capacity_retention_pct,Ea_eV,source_locator,limitations`
- **Experiment Log:** `cell_id,batch_id,group_id,material_lot,channel,pressure_boundary,initial_pressure_MPa,time_utc,cell_temp_C,chamber_temp_C,pressure_MPa,voltage_V,current_A,capacity_mAh,energy_Wh,event,raw_file,calibration_id`
- **Compute Log:** `run_id,model_family,model_version,structure_id,disorder_seed,DFT_code_functional,training_data_version,supercell,ensemble,T_K,P_MPa,timestep_fs,steps,validation_metric,compute_budget,limitations`
- **Decision Log:** `decision_id,date,phase,question,options,selected_option,status,reason,claim_ids,tradeoffs,approval,blocker,next_action`

## 4. 비용 · 승인 · 출력 통제
- 미확인 연구 사항은 `OPEN_QUESTIONS`로 관리하고 확정 사실로 승격하지 않는다.
- 대규모 계산, 외부 시험·예약, 구매, 대외 연락, 특허 출원은 계획·비용·중단 기준 제출 후 연구자 명시적 승인을 받아야 한다.
- 단계 종료 시 `DONE (근거 위치) / OPEN / BLOCKED / DECISION / NEXT` 5줄 요약을 제출한다.
