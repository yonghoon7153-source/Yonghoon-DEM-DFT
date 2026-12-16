# 코팅 2D MPM Stage 3B-0 r3 도구 v2 고침 계획 (초안) — COAT3B0R3-TOOL-RECHECK-1216 두 창 HOLD 처분 (2026-12-16)

> **작성** = 조수 (본 세션 검토 전 · **1저자 비준 전**).  근거 = 두 창 판정문 (Codex `docs/reviews/codex_review_coat3b0r3_tool_recheck_20261216.md` · agy `docs/reviews/agy_review_coat3b0r3_tool_recheck_20261216.md` · Antigravity 표지) · 두 창 대조표 `docs/reviews/rebuttal_compare_coat3b0r3_tool_20261216.md` (묶음 ID `R3T-…` · 재현 · 처분).
> **계획만** — 도구 · 시험 · 등록 · 실행기 · 블록 · 생성기 0 줄.  1저자 비준 뒤 **시험 먼저** 구현한다.  등록 런 0 · 계산 서버 접속 0.
> **표지 (그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` · 등록 `coating_stage3b0_r3_7disk_baseline_20261216_v1` · study scope `STAGE3B0_R3_7DISK_BASELINE_NU_FIXED_C2` · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정" · "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)".
> **재확인 편성**: agy 는 토큰이 없다 (1저자 12-16) → v2 재확인 = **Codex 한 창** (§7).

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (v2 가 닫으려는 것) | 닫지 않는 것 |
|---|---|
| P1 13 묶음 `R3T-P101`–`P113` (Codex T101–T111 · agy P1-01–P1-04 · 그 둘과 묶인 agy P2 · P3) | 비준 등록 v0.4 문면 · 문턱 · 정의 · 팔 9 · 시드 (관문 s404 · probe s202) · dt 비트 · 걸음 · 판정 우선순위 · 이름 (한 글자도 안 바꿈 · 바꿔야 하는 곳이 보이면 그 사실을 Q 로) |
| P2 5 (`R3T-P201`–`P205`) · P3 2 (`R3T-P301` · `P302`) — 같이 고침 권고 (§4) | 동결 자산 (잠긴 3A · 3B · pilot · r2 · C-0 드라이버 · r2 · C-0 실행기와 블록 · 기하 기록 둘 · 회수 원자료) 0 바이트 |
| 재개방 둘 (`R3WC-P201` · `R3VA-P201` = `R3T-P101` 과 함께) · agy 닫힘 셋 (`R3VA-P301` · `R3WA-P301` · `R3WA-P302`) 을 Codex 가 닫게 하는 재확인 범위 | 등록 런 · 발사 · 서버 s404 기하 재현 · 사전 측정 값 (발사 전 점검 몫) · r2 다시 채점 (`3B0_R2_HOLD` 그대로) · C-0 (`verdict: null`) |
| s404 시험 적분 정리 (v2 부터 시험은 s404 를 적분하지 않음 · 지난 이력은 대조표 §2-3 그대로) | 알려진 한계 (일관 맞바꿈 · 닿는 걸음 소산 아래 주입 · KE 부울 · 재생 = 기록만 · 감싸개 비트 같음 = 한 기계 · 200 걸음) · 현장 승인 자체를 코드가 확인하는 것 |

## 1. 공통 — 바꾸면 안 되는 것 (모든 묶음)

- 등록 §4 (팔 · dt · 걸음 · 사전 측정식 · 35.75 h · × 1.5 · 메모리 0.8 · s202 probe · 200 걸음) · §6 (L-A (a) 네 부분 합 · 결합 순서 · 7 U_REF 바닥 · (b) = 같은 호출 안 직접 비교 `n_viol_b == 0` · NEG · C 비영 · 시간쌍 5 % + 1e-12 · GC-1 덧씌움 · R_min 1.677 / 0.843 · TECH ↔ FAIL 표 · 먼저 가르기 · 시도 한도 · 예외 귀속 · 우선순위 TECH > HOLD > PASS · TECH 동안 열람 경계 · 가상 판정표 = 판정 입력 아님) 의 **문면과 값**.
- 동결 함수는 읽기 전용으로 감싼다 (`finally` 되돌림 · test_29) · 감싸개 있음 ↔ 없음 비트 같음 (test_38 · test_39) 유지.
- 기존 52 시험의 기대값은 그대로가 원칙 — 바꿔야 하는 시험 (예: 시작 경로가 이제 200 걸음 probe 를 요구) 은 README §7 꼴로 하나씩 이유를 적는다 (도구를 시험에 맞춰 굽히지 않는다).
- 고침이 바꾸는 판정 경로 (§6 표) 는 모두 **등록 §4-3 · §6-4 문면의 구현**으로 본다 [추론] — 등록 개정 없이 가는지는 §8 Q3.

## 2. P1 묶음별 — 깨지는 보장 · 먼저 넣을 실패 시험 · 구현 방향 · 바꾸면 안 되는 것

시험 이름은 새 번호 (test_53 …) 로 더한다 (기존 번호 · 변이 표 이름 유지).  '입력' 의 출처 = 두 창 증거 (Codex `docs/reviews/codex_coat3b0r3_tool_recheck_evidence_20261216/` 의 프로브 · agy `docs/reviews/agy_coat3b0r3_tool_recheck_evidence_20261216/verify_coat3b0r3_tool_recheck.py` 의 절) · '기대' = 두 창이 등록에서 읽은 값.  모든 새 시험은 v1 도구에서 **옳은 이유로 실패**해야 한다 (고치기 전 실행 표를 시험 먼저 커밋에 남긴다).

### A. `R3T-P101` 파생 결측 면제 범위 (Codex T101 · agy P1-04 · `R3WC-P201` · `R3VA-P201`)

- **깨지는 보장**: "확인된 원인 (비유한) 에서 직접 파생된 칸만 비교에서 빼고, 원인이 낸 기록이 아닌 대조 (호출 수 · 유한한 합의 비트) 와 키 · 형 검사는 계속 댄다" (등록 §6-4 먼저 가르기 3 · 5 · `R3WC-P201` 문장).
- **먼저 넣을 실패 시험** `test_53_derived_exemption_scoped_to_window_phase_and_path`:
  - R7 DWELL j_bn NaN @ 단계 걸음 3,339 (평균 창 밖) + 관측 P_dwell +1 ULP → **TECH_TOOL** · @ 3,340 (창 안) + 같은 편집 → TECH_ARM · 편집 없이 @ 3,339 → TECH_ARM (Codex `observer.py` A).
  - DWELL 첫 K_after NaN + PINCH 단계 양수 합 +1 ULP · 횟수 +1 → **TECH_TOOL** · 호출 수 +1 → TECH_TOOL (Codex `phase.py`).
  - DWELL 1 걸음 j_bn NaN + core `P_dwell` = 999 → **TECH_TOOL** · 같은 사본 두 번이 FAIL 이 되지 않음 (agy P1-04a).
  - PINCH j_bn NaN + `P_bar_W` 키 없음 · `"CORRUPT"` · `True` → **TECH_TOOL** (agy P1-04b).
  - `blade_projection_diag.PINCH.max_jbn = +inf` + `dwell_second_half_diag = "CORRUPT"` → **TECH_TOOL** (agy P1-04c) · `adhesion.max_E_coh = NaN` + `adhesion.enabled = True` → **TECH_TOOL** (agy P1-04d).
  - PINCH K_after NaN + DWELL `per_phase` 합 · 횟수 999 → **TECH_TOOL** (agy P1-04e).
  - 대조 (지킬 것): test_30 의 기존 단언 — PINCH NaN 의 `P_bar_W` −1.0 · 0.10000000000000005 = TECH_ARM (FAIL · TECH_TOOL 아님) · NaN 충격량은 양수 횟수 · 최댓값을 갱신 안 함 · K_after NaN + 독립 P_bar_W 1 ULP = TECH_TOOL.
- **구현 방향** (`classify_attempt` · `row_problems` · `crosscheck`):
  1. `dwell_load_nf` = DWELL j_bn 비유한 가운데 단계 걸음 > n_DWELL // 2 인 것만 — 경계는 관측기 (`dwell_ps[n_dw // 2:]`) 와 같은 함수 하나로 (동결 r2 의 P_dwell 창과 같음을 시험이 대조).
  2. 하중 파생 면제는 그 칸 값이 비유한 (정제 null 이면 정제 전 기록이 받침) 일 때만 — 키 없음 · 문자열 · 부울은 면제 전에 TECH_TOOL (형 · 키 검사를 `_fin` 보다 먼저).
  3. `nf_top` 의 최상위 키 묶기를 정제 전 기록의 **하위 경로** 단위로 좁힘 — r2 오류 코드 ↔ 칸 표 (`R2_CODE_TABLE`) 를 하위 경로로 적어 `adhesion.enabled` · `dwell_second_half_diag` · `blade_projection_diag.<단계>` 를 가름.
  4. `row_problems(skip_totals=…)` → `skip_phases=` (비유한 걸음이 난 단계 집합) · 전체 합 (`sum_pos_blade_observed` ↔ 커널) 만 걸음 비유한이 있으면 파생 (NaN 전파) · 다른 단계의 줄 수 · 합 · 호출 수는 그대로 댄다.
- **바꾸면 안 되는 것**: 등록 §6-4 문면 · 정제 전 기록 꼴 · 동결 r2 영수증 검증기 (읽기만) · test_30 기대값.

### B. `R3T-P102` 관측 카운터 · 양수 줄 잘림 (Codex T102 · agy P1-03)

- **깨지는 보장**: L-A (b) = `n_viol_b == 0` 하나 · 불가능한 카운터 · 줄 수 = 기록 결함 (TECH-도구) · 같은 요약 안 `report_only` 의 (b) 와 판정이 늘 같음.
- **먼저 넣을 실패 시험** `test_54_counters_and_row_cap_range_checked`: `n_viol_b` = −1 · `True` · `10**310` · 실제 투영 호출 수 + 1 → **TECH_TOOL** (불가능한 계수 · §8 Q3) · 0 → OK · 1 → FAIL L · `memory_errors` · `internal_errors` · `unmapped_calls` = −1 → **TECH_TOOL** (agy P1-03b) · `positive_rows_dropped` = −1 · (1 ∧ 줄 수 < 상한 10,000) (+ 단계 합계 999) → **TECH_TOOL** (Codex `gates.py` · agy P1-03c) · (상한 도달 ∧ 보존 + 잘림 = 단계별 양수 횟수 합) → OK · k > 0 ∧ `max_at_phase_step = null` → **TECH_TOOL** · 9 팔 요약에서 `report_only.per_arm.<팔>.la.b.pass` 가 판정과 어긋나지 않음 (agy P1-03a 의 자기 모순).
- **구현 방향**: 카운터 검사 함수 하나 (정수 · 부울 아님 · 0 ≤ 값 ≤ 상한) 를 관측기 카운터 넷에 · (b) 판정 함수 하나를 `judge_la` 와 `classify_attempt` 가 같이 씀 · `row_problems` 의 잘림 규칙 (위) · 최대 위치 필수.
- **바꾸면 안 되는 것**: L-A 식 · 문턱 · `POS_ROW_CAP` 값 (10,000 · 코드 L148 — agy 판정문의 '500' 은 오기) · 'ratio = 기록만'.

### C. `R3T-P103` 관측기 보조 예외 귀속 (Codex T103) + `R3T-P205` 0 걸음 조기 중단 (agy P2-04)

- **깨지는 보장**: `MemoryError` = 어디서 났든 TECH-자원 · 관측 내부 오류 = TECH-도구 · 원인의 파생 칸만 면제 (등록 '예외 귀속').
- **먼저 넣을 실패 시험** `test_55_observer_frame_and_extra_call_errors`: 마지막 DWELL KE 프레임 읽기 `MemoryError` → `memory_errors` 1 · **TECH_RESOURCE** · `ArithmeticError` → `internal_errors` 1 · **TECH_TOOL** (Codex `observer.py` B) · 양수 PINCH 행의 보조 KE 앞 · 뒤 `MemoryError` → **TECH_RESOURCE · 한 번 재시도** (그 걸음의 합계 칸만 면제 · 다른 단계 편집은 TECH_TOOL) (Codex `observer.py` C) · 12c `run_smoke(limit_s = 0)` = 0 걸음 TIME_LIMIT → **TECH_RESOURCE** (agy P2-04) · 0 걸음 걸음 전 `DOMAIN_EXIT_PINCH` (합성) → FAIL L.
- **구현 방향**: `_read_ke_from_core_frame` 의 except → `MemoryError` 면 `memory_errors += 1` · 그 밖 `internal_errors += 1` (`ke_status` 기록은 유지) · 관측기가 보조 호출이 실패한 걸음을 `extra_call_failures` (걸음 · 단계 · 앞/뒤 · 종류) 로 남김 (영수증 스키마 판 올림) → 파생 집합에 그 단계의 양수 합계 · 전체 합 · 그 걸음의 (b) 만 · `e_scale_matches_ledger` 는 `steps_done == 0` 인 확인된 조기 중단 ∧ `e_scale_status == "NOT_READ"` 에서만 파생.
- **바꾸면 안 되는 것**: 실제 투영 예외는 그대로 전파 (test_28) · 감싸개 읽기 전용 · 관측 호출 수 셈.

### D. `R3T-P104` 후처리 예외의 원인 귀속 (Codex T104)

- **깨지는 보장**: 유한 입력의 걸음 루프 뒤 예외 = TECH-도구 · 걸음 도중 생긴 비유한의 파생만 TECH-팔 (공존 ≠ 원인).
- **먼저 넣을 실패 시험** `test_56_postloop_cause_matches_failing_disk`: r2 L347 — `u[0] = −0.01` + `ke[6] = NaN` → **TECH_TOOL** · `ke[0]` NaN 단독 · `ke[6]` NaN 단독 → TECH_ARM (Codex `derive_probe.py` 1–3) · r2 L215 (`compute_lc_jn_corrected_lattice`) 같은 꼴 (유한 무효 칸 + 다른 칸 비유한) → TECH_TOOL · 자리를 못 읽는 예외 → TECH_TOOL.
- **구현 방향**: `attribute_exception` 의 `derived` = '예외 자리 ↔ 비유한 입력 자리' 대조 — 알려진 raise 자리 표 (r2 L347 = 메시지의 원판 번호 d · 그 원판의 네 칸 · L215 = 칸 이름 · 메시지는 동결 코드의 고정 문자열) · 표 밖 자리 = 파생 아님 (닫힌 쪽) · 기존 L593 · 594 · 611 · 612 규칙 (`R2_POSTLOOP_FIELD_LINES`) 그대로.
- **바꾸면 안 되는 것**: test_23 · test_24 기대값 · 동결 r2 (읽기만).

### E. `R3T-P105` 실행 기록 ↔ 영수증 신원 (Codex T105 · agy P3-02 앞쪽)

- **깨지는 보장**: 영수증 유무와 무관하게 실행 기록의 최소값 (팔 ID · 시도 · 입력 핀 · 종료 원인) 이 확인되고, 독립 기록 훼손 = TECH-도구 (등록 먼저 가르기 1 · 5).
- **먼저 넣을 실패 시험** `test_57_run_record_checked_with_and_without_receipt`: Codex `resolve_probe.py` 4–10 · 13 행 (원인만 TIME_LIMIT · 다른 팔 기록 · 그 회복 · 실행 기록만 `physics_result = true` · 열쇠 불일치 · 영수증 도구 SHA 0 · 양쪽 입력 핀 0 · NORMAL + MemoryError) → **TECH_TOOL** · 정상 대조 1–3 행 (진짜 TIME_LIMIT = TECH_RESOURCE · 회복 = PASS) 그대로 · 영수증 열쇠 ≠ 실행 기록 열쇠 (agy P3-02) → TECH_TOOL.
- **구현 방향**: 실행 기록 검사 함수 하나 — 스키마 · 표지 · `arm_id` = 폴더 팔 · `attempt` = 폴더 시도 · `input_pin` = 64 자리 ∧ 영수증 `code_sha256.files` 에서 다시 셈한 값과 같음 ∧ 평가 도구 핀 또는 결과 전에 고정한 이전 핀 목록 안 · 열쇠 완전 (`_key_complete`) · 원인 표 안 · NORMAL ⇔ 예외 없음 · EXCEPTION ⇔ 예외 사전 · 영수증이 있으면 겹치는 칸 (팔 · 시도 · 핀 · 열쇠 · 예외 종류 · 표지) 같음 · 영수증의 도구 파일 지문 = 그 핀의 지문.
- **바꾸면 안 되는 것**: '먼저 가르기' 1 문면 · 실행 기록 꼴 (칸을 더하면 스키마 판 올림).

### F. `R3T-P106` 반복 FAIL 의 증거 완전성 (Codex T106 · agy P2-05 ③)

- **깨지는 보장**: '같은 비트 두 번 = 결정론적 FAIL' 은 증거가 완전할 때만 (정상 null · 키 누락 · 정제 전 기록 없음 = 반복 일치 아님) · 영수증 없으면 실행 기록 예외로 같은 기준.
- **먼저 넣을 실패 시험** `test_58_repeat_fail_needs_complete_evidence`: Codex `resolve_probe.py` 16–17 (`kind` 없음 · 열쇠 없음 → **TECH_TOOL**) · 18 (영수증 없는 완전한 같은 코어 예외 둘 → **FAIL**) · Codex `derive_probe.py` 5–6 (정제 전 기록 삭제 · 실행 기록 예외 종류만 다름 → **TECH_TOOL**) · agy `env_key = None` 두 번 → **TECH_TOOL** · 대조 = 같은 NaN 두 번 = FAIL · 둘째 Inf = TECH 유지 (14–15 행) 그대로.
- **구현 방향**: `resolve_arm` 의 `same` = 필수 칸 (비유한: 사유 · 자리 · 칸 · 단계 · 단계 걸음 · 걸음 · 종류 / 예외: 종류 · 모듈 · 줄 · 시점 · 단계 · 단계 걸음 · 걸음 · 사유) 이 모두 있고 None 아님 ∧ 두 시도 열쇠가 완전하고 같음 ∧ 실행 기록 ↔ 영수증 예외 같음 ∧ `derived_from_nonfinite` 참이면 받쳐 주는 정제 전 기록 있음 · 영수증이 없으면 같은 함수로 실행 기록에서 identity · 불완전 = TECH_TOOL (`REPEAT_EVIDENCE_INCOMPLETE`).
- **바꾸면 안 되는 것**: '같음' 의 칸 목록 (지금 identity 칸 그대로 · 등록 문면의 칸을 포함) · 반복 FAIL 의 관문 귀속 (`identity_gate`).

### G. `R3T-P107` 시도 · 핀 · 환경 열 (Codex T107 · agy P2-05 ① ② ④)

- **깨지는 보장**: 핀마다 팔당 실행 ≤ 2 · 환경 교체 = 아홉 팔 모두 · 1저자 승인 · 한 번 · 판정 = 새 판 (첫 판 sha256 보존) · 새 핀 = TECH-도구 고침 뒤에만 · 결과 (FAIL) 를 새 핀 판으로 덮지 않음.
- **먼저 넣을 실패 시험** `test_59_attempt_pin_env_sequence_suite_level`: Codex `resolve_probe.py` 11–12 (시도 2 단독 · 시도 3 → **TECH_TOOL**) · 19 (한 팔만 새 환경 → **TECH_TOOL**) · 21 (승인 아홉 팔 교체 → **새 판 판정** · 8 팔 `RERUN_WITHOUT_TECH` 없음 · §8 Q5) · agy ① 기록 없는 시도 1 + 시도 2 OK → **TECH_TOOL** · ② 옛 핀 FAIL + 새 핀 OK → **FAIL 유지** (새 핀 판은 판정에 안 씀 · 사유 기록 [추론 · 등록 '결과를 본 사람이 FAIL 을 TECH 로 옮기지 않는다']) · ④ 옛 핀 TECH_TOOL → 고친 핀 TIME_LIMIT → 다음 시도 번호를 평가기 · 실행기 `rerun` · `--run --attempt` 가 같게 (교착 없음).
- **구현 방향**: `evaluate_r3` 앞에 묶음 단계 계획 — 팔마다 핀 묶음 · 핀 순서 (옛 핀 마지막 부류 = TECH_TOOL 일 때만 새 핀) · 핀마다 시도 ≤ 2 · 시도 번호 1 부터 빈틈 없음 · 최종 시도들의 열쇠 하나 · 아니면 승인 아홉 팔 교체 꼴만 예외 · `resolve_arm` 은 그 계획을 받아 판정 · 시도 번호 규칙 (전체 폴더 번호 + 핀마다 셈) 을 `rerun_allowed` · 실행기 · `--run` 이 같은 함수 · 같은 상수로.
- **바꾸면 안 되는 것**: '시도 한도' · 환경 교체 조건 문면 · 실행기 세 확인 인자 꼴.

### H. `R3T-P108` 사전 측정 결속 · rerun 검사 (Codex T108 · agy P2-01)

- **깨지는 보장**: 발사 ⇔ 등록 §4-3 식 하나를 **지금 발사 조건** (워커 9 · 잡 메모리 · probe 200 걸음 · s202 · 등록명) 으로.
- **먼저 넣을 실패 시험** `test_60_start_binds_probe_to_current_launch`: Codex `q5_runner.py` 1–5 행 (32 GB 기록 → 1 GB 시작 · 1 워커 기록 · 2 걸음 기록 → **rc 2 · 제출 0** · 1 GB 측정 · 요청 대조 = rc 2 그대로) · Codex `edges.py` read_probe (시드 404 · 다른 등록명 → **FAIL**) · agy P2-01 (RSS 4 GB · 2 걸음 · 1 워커 기록으로 9 워커 32 GB 시작 → **거부 · 제출 0**) · `rerun` 이 `slurm_checks` · 드라이버 `--check` 를 지나야 함 (가짜 qos 초과 → 거부 · 제출 0) · `rerun` 핀 훼손 → 거부 (agy N07 이 잡혀야 함).
- **구현 방향**: `read_probe(path, *, workers, slurm_mem_gb)` — 저장 JSON 의 등록명 · `probe_seed` 202 · `steps` 200 · `workers` 9 일치 + 지금 값으로 `prelaunch_rule` 을 다시 적용한 결정 = 저장 결정 · CLI `--read-probe <파일> --workers N --slurm-mem-gb M` · 실행기 `start` 가 `$WORKERS` · `$SLURM_MEM_GB` 를 넘김 · `do_rerun` 에 1 코어 기준 `slurm_checks` + 드라이버 `--check`.
- **바꾸면 안 되는 것**: 사전 측정식 · C-0 칸 · probe 기준 ms · 경계 ms (532.0 · 356.6 탈락) · probe 한 번 규칙.  시험의 2 걸음 probe (test_45) 는 probe 경로만 보고 시작은 이제 거부 — 시작 경로 시험 (test_43 · test_47) 의 기대가 바뀌면 README §7 꼴로 이유를 적음.

### I. `R3T-P109` 회계 조회 실패 (Codex T109 · `SELF-241` 남은 반쪽)

- **깨지는 보장**: 회계 명령이 성공하고 그 잡의 상태가 하나로 확인될 때만 TECH-자원 · 재시도.
- **먼저 넣을 실패 시험** `test_61_accounting_failure_not_recorded`: Codex `q5_runner.py` 6–9 행 (rc 1 + 빈 출력 = TECH_TOOL · 거부 그대로 · rc 0 `OUT_OF_MEMORY` = TECH_RESOURCE 그대로 · **rc 1 + `TIMEOUT` 출력 → 기록 없음 · `state=ACCOUNTING_QUERY_FAILED_RC_1` · TECH_TOOL · `rerun` 거부 · 제출 0**) · 한 잡에 서로 다른 상태 줄 둘 → TECH_TOOL · `CANCELLED by 1001|` → CANCELLED (agy 확인 유지).
- **구현 방향**: 실행기 `job_state` — `sacct` 출력을 파일로 받아 종료 코드를 따로 봄 (관 없이 · 본문 `!` 없이) · rc 0 ∧ 그 잡 번호 줄 정확히 하나 ∧ 상태 ∈ 알려진 목록일 때만 `job_accounting.txt` 에 · 평가기 `load_accounting` = 같은 잡의 모순 줄 → TECH_TOOL 사유.
- **바꾸면 안 되는 것**: 회계 자원 상태 목록 (도구 L158) · `-P` 파싱 · `status` 가 관문 값을 안 찍음 · 실행기 위생 (`!` 0 · 탭 0 · CR 0).

### J. `R3T-P110` 묶음 · 요약 공개 범위 (Codex T110 · agy P2-03) + `R3T-P204` (agy P2-02) · `R3T-P201` (Codex T201)

- **깨지는 보장**: **"완료 묶음은 복원 뒤에도 부류와 값 공개 범위가 같다"** (TECH 면 비교 수치 없음 · 등록 'TECH 동안 열람 경계' · `SELF-240` 교훈) · 정상 복구 묶음은 받아들임 · 배포본과 리포의 검증이 같은 답.
- **먼저 넣을 실패 시험** `test_62_bundle_roundtrip_keeps_class_and_exposure` (+ §3 의 `test_67`): 미등록 빈 폴더 → 정식 묶음 **거부** 또는 복원 뒤 **같은 TECH** (Codex `q5_bundle.py`) · TECH 요약 + 옛 gates · 비교값 (Codex `gates.py` 끝) · + `details` · `hypothetical_table` (agy P2-03) → `verify_summary` 거짓 · `--verify-out` rc 2 · 정식 묶음 rc 2 · OOM 무영수증 시도 1 + 시도 2 OK (agy P2-02) → 정식 묶음 **rc 0** · 복원 뒤 PASS · 배포본 ↔ 리포 재생 (Codex `q5_relay.py`) → 두 쪽 `--verify-out` **같은 답**.
- **구현 방향**: `verify_summary` = 칸 집합 대조 (저장 칸 − {`wall_s`, `env`, `code_sha256`} = 다시 낸 칸) + 판정별 허용 칸 표 · `make_bundle` = 출력 폴더 전체 목록 (미등록 폴더 · 빈 폴더 포함 · 위생 검사 같음) 을 묶음에 · 스테이징 사본으로 `evaluate_r3` 를 다시 돌려 저장 요약과 같을 때만 `verified_complete` · 완전성 = 최종 시도에 영수증 + 실행 기록 · 앞 시도는 실행 기록 (+ 회계) 으로 확인된 TECH 종료 · 부분 묶음은 `--verify-out` 이 판정 입력으로 거부 · 재생 기준 두 파일 (R7 ↔ r2 · R8 ↔ C-0 영수증) 을 코드 묶음에 (핀 18 → 20 · `R3T-P201` 권고 — 대안 = 요약에서 '실행 때 재생' 과 '귀환 뒤 보충 대조' 를 가름).
- **바꾸면 안 되는 것**: 중립 소유자 · gzip 머리 시각 고정 (`SELF-239` 꼴) · 위생 검사 (리포 밖 금지 목록) · 원자적 요약 쓰기 · 재생 = 기록만 (열쇠가 모두 같을 때만 TECH).

### K. `R3T-P111` s404 시험 적분 (Codex T111 · 우리 기록 결함)

- **깨지는 보장** (기록): 발사 전 s404 의 등록 본 런 · probe = 0 · v2 부터 시험이 s404 를 적분하지 않음 (§8 Q1).
- **먼저 넣을 실패 시험**: `test_51` 을 둘로 — (a) 등록 팔 9 개 `--run` 배선 = **무적분 대역** (`_fake_core_factory` · s404 팔 포함 · 원본 코어가 불리면 실패) · (b) 실제 짧은 적분은 대조 시드 **R7 (s202) · R8 (s101) 만** (`--arms` 로 둘) · `test_63_no_test_integrates_s404` = 시험 모듈 가드 — `run_r3_arm` · `run_smoke` 앞에서 시드 404 ∧ 코어가 원본이면 실패 (워커는 fork 로 가드를 물려받음 · fork 가 아닌 시작 방식이면 그 시험은 워커 1).  v1 에서 가드는 지금 test_51 때문에 **실패해야** 한다 (옳은 이유).
- **구현 방향**: 시험 파일만 (도구 무변경) · 시험 머리 docstring L10–L11 에 같은 꼴 정정 표지 (원문 유지 · 커밋 `3373f44cb` 의 README · 요청서 표지와 같은 문장).
- **바꾸면 안 되는 것**: 등록 문면 · 자동 시드 교체 없음 · 문턱 · 지난 이력 (대조표 §2-3 그대로 · 0 으로 만들지 않음).

### L. `R3T-P112` 필수 키 누락의 공허한 참 (agy P1-01)

- **깨지는 보장**: 키 없음 = TECH-도구 (FAIL 아님 · 등록 §6-4).
- **먼저 넣을 실패 시험** `test_64_missing_required_keys_are_tech_tool`: 완주 R3 영수증에서 `min_j_bn` · `min_am_jn_node` · `min_am_jn_node_raw` · 둘 다 지우기 → **TECH_TOOL** · 9 팔 = `3B0_R3_TECH_HOLD` (agy P1-01) · 대조: 유한 음수 `min_j_bn` · `min_am_jn_node` 불일치 → FAIL L (agy N06 이 잡혀야 함).
- **구현 방향**: L2034 를 `all(f in core and _fin(core.get(f)) is not None for f in fields)` 로 · 같은 꼴 (`… for f in fields if f in core` 거르기) 을 다른 분기에서 전수로 찾아 같이 고침.
- **바꾸면 안 되는 것**: `_FAIL_L_IF_FINITE` 의 FAIL 조건 (유한일 때 FAIL).

### M. `R3T-P113` 확인된 조기 이탈 · 결정론적 L FAIL 뒤 관문 집계 (agy P1-02 · P3-02 뒤쪽)

- **깨지는 보장**: "그 원인으로 비거나 잘린 관문 칸 (예: PINCH 이탈 팔의 C · NEG 칸) 은 '계산 불능 · 원인' 으로 적는다" (등록 먼저 가르기 3) · 관문 사유 = 실제로 거짓인 관문만.
- **먼저 넣을 실패 시험** `test_65_early_exit_and_det_fail_gate_report`: agy P1-02a (R7 `DOMAIN_EXIT_PINCH` → 사유 `GATE_FAIL_L` **만** · `details.NEG.R7` = 계산 불능 · `gate_L` 거짓) · P1-02b (R3 `DOMAIN_EXIT_PINCH` → `GATE_FAIL_L` 만 · C 칸 계산 불능 · `tech_class: TECH_TOOL` 없음) · P1-02c (R3 걸음 도중 예외 두 번 = 결정론적 FAIL → 같음) · S7 칸 (core 없음) = 계산 불능 (agy P3-02) · 대조: 정상 9 팔 NEG 실패 셋 (n_attached > 0 · eps > 0 · 꼬리 > 0) → `GATE_FAIL_NEG` (agy N03 이 잡혀야 함).
- **구현 방향**: `classify_attempt` 의 확인된 조기 이탈에서 `l_ok = False` · `evaluate_r3` 가 팔마다 '계산 불능 원인' (조기 이탈 · 결정론적 FAIL) 을 들고 NEG · C · 가상 판정표 · 보고 칸에서 그 팔 값을 '계산 불능 · 원인' 으로 (거짓 · TECH_TOOL 표지로 바꾸지 않음) · 판정은 L 거짓으로 이미 `3B0_R3_HOLD`.
- **바꾸면 안 되는 것**: 판정 우선순위 · 관문 정의 · 가상 판정표 = 판정 입력 아님 (test_34).

## 3. 배포본 → 회수 → 고정 리포 재확인 (H · I · J 묶음 · Codex 의 권고 순서)

새 시험 `test_67_deploy_return_repo_roundtrip` 하나로 끝까지 (서버 없음 · 가짜 `sinfo` · `squeue` · `sacct` · `sbatch` · 적분 없음 · 틀 = Codex `q5_runner.py` · `q5_bundle.py` · `q5_relay.py` · `controls.py`):

1. 리포에서 생성기 `--make-code-tgz` → 코드 묶음 (v2 권고 = 20 파일 · 재생 기준 둘 추가 · `R3T-P201`).
2. 임시 '서버' 폴더에 풀기 (**배포본**) · 단계 표지 · 실행기 `check`.
3. 합성 probe JSON (200 걸음 · 9 워커 · 지금 잡 메모리 · s202) → 실행기 `start` (가짜 `sbatch` · 제출 1) · 불일치 probe 들 → 거부 · 제출 0 (H).
4. 배포본 드라이버로 합성 영수증 · 실행 기록 (대조 시드 값 · `s202_values` 꼴) 을 출력 폴더에 쓰고 배포본 `make_summary`.
5. `status` — 회계 성공 · 실패 · 부분 출력 · 모순 (I) · `bundle` (정식) / `bundle-partial`.
6. 새 임시 폴더에 **회수** 묶음 복원 → **고정 리포** 드라이버로 `--verify-out` → `--evaluate-only`.
7. 단언: 배포본 요약 = 리포 재평가 (판정 · 사유 · 팔 부류 · 칸 집합) · TECH 면 비교 수치 없음 · 미등록 폴더 · 옛 칸 혼입 = 거부 또는 같은 TECH · 부분 묶음 = 판정 입력 거부 · OOM 복구 = PASS 묶음 · 재생 참조가 같은 답 (J).

경우 표: 정상 PASS · 미등록 폴더 · TECH + 옛 칸 (두 창) · OOM 복구 · 회계 부분 출력 · 재생 참조 · probe 불일치 시작.  Codex 는 "이 단언을 실제로 할 때까지 동결 보류" 라고 적었다 → 이 시험이 v2 재확인의 1 차 근거.

## 4. P2 · P3 — 같이 고칠지 (11-16 규칙: 등록 · 봉인 직전 숫자의 HOLD = P1 만 · P2 · P3 = 알려진 한계로 적고 계속)

| ID | 권고 | 이유 |
|---|---|---|
| `R3T-P201` (재생 참조) | **같이** (J) | 판정은 같지만 실제 회수 9 단계의 리포 `--verify-out` 이 참조 차이만으로 늘 rc 2 로 멈추는 길 [추론 · Codex `q5_relay` 꼴] |
| `R3T-P202` (변이 생존 · S9 · N01–N07) | **같이 (시험 · 변이 표만)** | 시험 `test_68_gate_fail_paths_and_s9_pairs` — S9 네 쌍 각기 홀로 실패 (Codex) · N01 S10 경계 (1.10332, 1.03332, 1.0) 정확 0.05/1.5 = 통과 · 0.0333 = 실패 · N02 `evaluate_r3` 재생 TECH 승격 (열쇠 같고 불일치 → 그 팔 TECH_TOOL) · N04 `n_pinched_dwell_end = 0` → FAIL C · N05 `I_pinch < 0` → FAIL C (N03 = M · N06 = L · N07 = H 의 시험) · 변이 4 회차에 S9 넷 · N01–N07 · 새 검사마다 하나를 더해 **모두 잡힘** · 주판정 무관 |
| `R3T-P203` ('잠긴 코어' 열거) | **문서 + 독립 시험** · 해석 확정 = §8 Q4 | 두 창 모두 15 개 읽기를 반대하지 않음 (Codex '합리적' · agy '합당') · `test_66_locked_core_list_independent` — 기대 목록 (등록 열거 넷 + 그 넷이 부르는 동결 모듈) 을 시험 파일에 따로 적고 도구 상수와 대조 · test_11 의 기대 예외형 · 첫 모듈을 실측값으로 고정 · README 에 범위 문장 |
| `R3T-P204` (OOM 복구 묶음 거부) | **같이** (J) | 같은 함수 (`make_bundle`) · 정상 복구 길이 막힘 |
| `R3T-P205` (0 걸음 조기 중단) | **같이 · P1 로 올림 권고** (C) | 부류가 바뀐다 (TECH_RESOURCE → TECH_TOOL · 재시도 권한) — Codex T103 과 같은 기준 |
| `R3T-P301` (tar 필터) | **같이** | 시험 한 줄 (`filter="data"` 명시) · 3.12 경고 · 3.14 기본값 변화 대비 |
| `R3T-P302` (실행기 `-I` · 잡 번호) | **같이** | 실행기 한 줄씩 (`"$PY" -I "$DRIVER"` · `cut -d';' -f1` 뒤 숫자) · 블록 다시 생성 · 생성기 lint 에 `-I` 검사 |

단독으로 발사를 막는 P2 · P3 는 없다 (R3T-P205 를 P1 로 올리지 않는다면).

## 5. 순서

1. **1저자 비준** (§8 Q1–Q6).
2. **시험 먼저 커밋** — §2 · §3 · §4 의 새 시험 (test_53 – test_68) + test_51 둘로 + s404 가드 + 시험 머리 정정 표지 · v1 도구로 돌려 '새 시험이 옳은 이유로 실패' 표 (기대: 새 단언 실패 · 가드는 지금 test_51 때문에 실패 · 기존 시험 중 기대가 바뀌는 것은 이유 표).  이 커밋은 s404 를 적분하지 않는다 (가벼운 시험에서 test_51 의 옛 꼴을 돌리지 않도록 같은 커밋에서 바꿈).
3. **도구 v2 커밋** — 드라이버 · 실행기 · 생성기 (핀 20) · 블록 · README (§7 고침 이유 · §8 대응표 · §9 원장 ↔ 자리 · §10 한계 · s404 문장) · 등록 · 동결 자산 0 바이트 · 가벼운 시험 · 무거운 test_39 통과.
4. **변이 4 회차** — 기존 49 + S9 넷 + N01–N07 + 새 검사마다 하나 → 모두 잡힘 (살아남으면 시험 보강 · 도구 무변경 · 결과 jsonl 4 회차).
5. **두 창 증거 다시 돌리기** — Codex 프로브 13 + `mutant.py` + agy 스크립트를 v2 에서 돌려 '기대 = 실제' 표 (기대 칸이 이번에 바뀐 줄 = v2 가 고친 것 · 나머지 바이트 같음).
6. **내부 사전 공격** — 독립 조수 (diff 만 · 고친 사람 설명 없이) · 보장마다 작은 반례 (§2 의 '깨지는 보장' 단위) · 찾은 것은 고치거나 요청서에 한정으로.
7. **Codex 한 창 좁은 재확인** (§7).
8. Codex GO (새 P1 0) → r2 HOLD 봉인 확인 (등록 Q13) → 발사 전 점검 (서버 s404 기하 재현 · 사전 측정) → **1저자 발사 승인**.

## 6. 판정 경로가 바뀌는 곳 (v1 → v2 기대 · 1저자가 보이게)

| 경우 | v1 | v2 기대 | 근거 (등록 문면) |
|---|---|---|---|
| DWELL 평균 밖 NaN + P_dwell 편집 · 한 단계 NaN + 다른 단계 합 편집 · 하중 NaN + 하중 칸 형 오류 · 상위 키 묶기 | TECH_ARM (재시도 · 반복 = FAIL) | TECH_TOOL | §6-4 먼저 가르기 3 · 5 |
| `n_viol_b` < 0 · 관측 카운터 < 0 · 잘림 수 불가능 · 최대 위치 null | OK (PASS) · TECH_RESOURCE | TECH_TOOL | TECH-도구 (기록 결함) |
| `n_viol_b` > 실제 호출 수 (불가능한 계수) | FAIL (HOLD) | TECH_TOOL | 같음 (§8 Q3) |
| 필수 키 없음 (`min_j_bn` · `min_am_jn_node*`) | FAIL (HOLD) | TECH_TOOL | TECH-도구 ("키 없음") |
| KE 프레임 읽기 MemoryError / 그 밖 | OK | TECH_RESOURCE / TECH_TOOL | 예외 귀속 |
| 보조 KE 호출 MemoryError (양수 걸음) · 0 걸음 조기 중단 | TECH_TOOL (새 핀) | TECH_RESOURCE (한 번 재시도) | 예외 귀속 · 파생 칸 |
| 후처리 예외 · 유한 원인 + 다른 원판 비유한 | TECH_ARM | TECH_TOOL | 예외 귀속 |
| 실행 기록 신원 · 표지 · 열쇠 · 원인 · 핀 모순 | OK / TECH_RESOURCE | TECH_TOOL | 먼저 가르기 1 · 5 |
| 증거가 빠진 반복 | FAIL (HOLD) | TECH_TOOL | 반복 일치 아님 |
| 영수증 없는 완전한 같은 코어 예외 두 번 | TECH_ARM (TECH_HOLD) | FAIL (HOLD) | 예외 반복 = FAIL |
| 한 팔만 환경 교체 · 시도 2 단독 · 시도 3 · 기록 없는 시도 1 + 시도 2 | PASS | TECH_TOOL | 시도 한도 · 환경 교체 = 아홉 팔 |
| 옛 핀 FAIL 뒤 새 핀 OK | PASS | FAIL 유지 | 새 핀 = TECH-도구 고침 뒤 · 결과 뒤 덮지 않음 |
| 승인된 아홉 팔 환경 교체 | TECH | 새 판으로 판정 | 열람 경계 (§8 Q5) |
| 조기 이탈 · 결정론적 L FAIL 팔이 있는 묶음의 NEG · C | `GATE_FAIL_NEG` / `GATE_FAIL_C` 추가 | '계산 불능 · 원인' (사유 = L 만) | 먼저 가르기 3 |
| 시작 조건 ≠ probe 기록 (메모리 · 워커 · 걸음 · 시드 · 등록명) | 제출 | 거부 · 제출 0 | §4-3 |
| 회계 조회 실패 + 부분 출력 | TECH_RESOURCE · 재시도 제출 | 기록 안 함 · TECH_TOOL · 거부 | 먼저 가르기 1 (`SELF-241`) |
| 미등록 폴더 · TECH 요약 + 비교 칸 | 묶음 verified · 복원 뒤 PASS · 칸 보존 | 거부 또는 복원 뒤 같은 TECH · 칸 혼입 거부 | TECH 동안 열람 경계 |
| OOM 무영수증 시도 1 + 시도 2 OK 묶음 | 정식 묶음 거부 | 정식 묶음 (PASS) | 시도 한도 (TECH-자원 한 번 다시) |
| 배포본 ↔ 리포 재생 참조 | 리포 verify rc 2 | 같은 답 | 재생 = 기록만 |

문턱 · 정의 · 팔 · 시드 · dt · 걸음 · 우선순위는 어느 줄에서도 바뀌지 않는다.  더 엄격해지는 쪽 (PASS → TECH · FAIL → TECH_TOOL) 이 대부분이고, 느슨해지는 쪽은 등록이 이미 적은 둘 (완전한 예외 반복 = FAIL · 승인 아홉 팔 교체 = 새 판 판정) 과 정상 복구 묶음뿐이다.

## 7. 재확인 — Codex 한 창 (좁은 범위)

- 같은 요청서 꼴 (요청 ID 새로 · 리뷰 핀 = v2 요청서 커밋 · '이번에 닫는 것 / 닫지 않는 것' 맨 위).
- 범위 = `R3T-P101`–`P113` · `P201`–`P205` · `P301` · `P302` (두 창 번호 대응 = 대조표 §3) · 재개방 둘 (`R3WC-P201` · `R3VA-P201`) · agy 닫힘 셋 (`R3VA-P301` · `R3WA-P301` · `R3WA-P302`) — agy 가 없으므로 Codex 가 agy 지적 (P1-01 … P3-02) 과 agy 닫힘 셋도 판정.
- 1 차 기준 = 두 창 증거 (Codex 프로브 13 · `mutant.py` · agy 스크립트) 를 v2 에서 다시 돌린 '기대 = 실제' 표 + §3 의 배포본 → 회수 → 리포 시험 + 변이 4 회차.
- 질문 = 묶음마다 닫힘 · 부분 · 열림 · §6 의 판정 경로 변화가 등록 문면과 맞는가 · 시험 고침 (기대가 바뀐 기존 시험) 이 도구를 숨기려 굽힌 것이 아닌가 · 변이 목록 밖 새 변이.
- HOLD = 보고 숫자나 판정 · 부류가 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계).

## 8. 사용자가 정할 것 (같은 표 = 대조표 §5)

**[코팅 Stage 3B-0 r3 도구]**

| Q | 질문 | 권고 (한 줄) | 틀리면 무엇이 깨지나 (한 줄) |
|---|---|---|---|
| **Q1** | 등록 '발사 전 s404 MPM 0 걸음' 을 어디까지로 읽나 (R3T-P111) | s404 그대로 · '등록 본 런 · probe 기준 0 걸음' 으로 읽고, 시험의 축소 적분 이력 (회당 35 걸음 · 적어도 12 회 · 값 안 찍힘 · 축소 영수증 거부 · 등록 본 런 0) 은 대조표 · SELF 에 적는다 · v2 부터 시험은 s404 를 적분하지 않음 · 등록 문면은 안 고침 | 1저자가 이 적분이 '결과 전 시드' 라는 근거를 흔든다고 보면, 관문 시드를 바꾸는 새 사후 개정 (등록 v0.5 · 새 기하 검사 · 재확인) 없이 발사하면 결과 전 시험의 뜻을 잃는다 |
| **Q2** | v2 범위 | P1 13 + P2 5 + P3 2 를 한 판 (시험 먼저) 으로 · R3T-P203 = README + 독립 목록 시험 · R3T-P205 는 P1 로 올려 같이 (부류가 바뀌는 꼴) | P1 만 고치면 리포 `--verify-out` 이 회수 9 단계에서 늘 멈추는 길 (P201) · 정상 복구 묶음 거부 (P204) · 살아남는 변이 (P202) 가 발사 뒤에 드러나고, 나눠 고치면 재확인 회차가 는다 |
| **Q3** | 고침이 바꾸는 판정 경로 (§6 표) 를 등록 §4-3 · §6-4 문면의 구현으로 보고 등록 개정 (사후 개정 표지) 없이 가나 | 예 — 문턱 · 정의 · 팔 · 시드 · dt · 걸음 · 우선순위 무변경 · 바뀌는 것은 등록이 이미 적은 TECH ↔ FAIL 가르기 · '계산 불능' 표기 · 열람 경계의 구현 (불가능한 계수 = TECH_TOOL · 옛 핀 FAIL 은 새 핀 판으로 덮지 않음 포함) | 등록 개정이 필요했다고 나중에 보면 결과 뒤 '판정 규칙이 바뀌었다' 는 반론에 답이 없다 (지금은 결과 전이라 개정해도 값 무관) |
| **Q4** | '잠긴 코어' 를 동결 런타임 15 개 (등록 열거 넷 + 그 넷이 부르는 동결 모듈) 로 읽는 것을 결과 전에 확정하나 (R3T-P203) | 예 — Codex '합리적' · agy '합당' · 걸음 도중 동결 재료 갱신 ValueError = TECH_ARM · README 와 독립 목록 시험에 적음 | 넷만으로 읽어야 했다면 재료 모듈의 걸음 도중 예외는 TECH_TOOL (도구 고침 · FAIL 로 안 감) 이어야 하고, 결과 뒤 바꾸면 사후 개정이 된다 |
| **Q5** | 아홉 팔 환경 교체 판정 (R3T-P107) 을 v2 에서 구현하나 | 최소 구현 — 아홉 팔 모두 같은 새 완전 열쇠 · 같은 사유 · 같은 핀의 시도 2 일 때만 새 판으로 판정 (첫 판 sha256 보존) · 한 팔만 = TECH_TOOL · 승인은 실행기 확인 인자 꼴 (승인 자체는 코드가 못 봄) | 구현하면 표면이 늘어 재확인 반례가 더 나올 수 있고, 막아 두면 서버 판이 바뀐 때 r3 가 도구 고침 회차 (새 핀 · 재확인) 를 한 번 더 거친다 |
| **Q6** | 지난 항목 처리와 재확인 꼴 | `R3VA-P302` = verified (두 창 직접 재현) · `R3VA-P301` · `R3WA-P301` · `R3WA-P302` = `claimed_fixed` 유지 + agy 닫힘 표지 → v2 Codex 재확인에서 닫기 · `R3WC-P201` · `R3VA-P201` 재개방 · 재확인 = Codex 한 창 좁은 범위 (같은 요청서 꼴 · 두 창 증거 프로브의 '기대 = 실제' 가 1 차 기준) · 보내기 전 내부 사전 공격 한 번 (독립 조수 · diff 만) | agy 가 없는데 agy 닫힘 셋을 아무도 다시 안 보면 `claimed_fixed` 로 남은 채 발사하고, 재확인을 건너뛰면 이번 꼴 (판정 · 부류 · 재시도 권한 · 발사 · 열람 경계가 바뀜) 의 반례가 남은 채 등록 런 판정이 난다 |
