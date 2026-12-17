# 코팅 3B-0 r3 도구 v2 — 독립 사전 공격 리뷰 (Codex 아님)

- 대상: 작업 트리 `wt_coat_pa` (detached `f45918319`) · `scripts/coating_mpm_stage3b0_r3.py` · `scripts/make_coating_stage3b0_r3_block.py` · `scripts/test_coating_mpm_stage3b0_r3.py`
- 근거 문서: 비준 등록 v0.4 (`docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md`) · Codex / agy v1 판정문 · 대조표 `rebuttal_compare_coat3b0r3_tool_20261216.md`
- 읽지 않은 것 (독립): v2 계획서 · 실행 README §12 · `coating_stage3b0_r3_run_20261216/v2/` 전체 · 수정자의 변이 결과 jsonl
- 반례는 합성 영수증 (시험 도우미) · 대역 코어 · 시드 202/101 만. s404 를 실제 코어에 넣은 실행 없음. MPM 등록 런 0.

## 0. 요약

**P1 1 · P2 2 · P3 6.**

| ID | 등급 | 한 줄 |
|---|---|---|
| PA-P1-01 | P1 | 정제 전 비유한 기록의 **내용**이 단계표 · 영수증 값과 대조되지 않는다. 모순 기록이 TECH-팔 증거로 받아지고, 같은 모순이 두 번이면 결정론적 FAIL → `3B0_R3_HOLD` (등록: 기록 결함 = TECH-도구, FAIL 로 바꾸지 않음) |
| PA-P2-01 | P2 | 관측기 `on_step` 안의 `MemoryError` (양수 줄 쓰는 중) 가 줄 대조 어긋남을 남겨 TECH-도구 (다시 돌리기 거부 · 새 핀 요구). 등록: `MemoryError` = 어디서 났든 TECH-자원 |
| PA-P2-02 | P2 | 팔별 다시 돌리기의 환경이 첫 판과 같은지 아무 데서도 안 본다. 아홉 팔이 모두 TECH 뒤 각자 새 환경에서 다시 돌면 사유 · 승인 없이 `3B0_R3_PASS`. 소수 환경 FAIL 은 그대로 FAIL |
| PA-P3-01 | P3 | 정규식 `$` 가 끝 줄바꿈을 받는다 (`job_id "123\n"` 통과 · `site "core_return\n"` 기록 통과) |
| PA-P3-02 | P3 | 반복 동일성 = 첫 기록 하나만. 뒤 기록이 달라도 FAIL |
| PA-P3-03 | P3 | 양수 줄의 정수 칸에 bool · 정수 값 float 통과 (기록 전용 칸) |
| PA-P3-04 | P3 | `nonfinite_dropped` 가 관측기 · 정제 기록기의 버린 수를 안 더함 · 합친 목록 자르기에서 코어 기록이 먼저 밀려남 (코드 읽기) |
| PA-P3-05 | P3 | 시험 공백: 살아남은 변이 3 (X03 · X17 · X18 — 도구 동작은 맞음) |
| PA-P3-06 | P3 | `--arms` 같은 ID 중복을 일 전에 거부하지 않음 (코드 읽기 · 추론) |

가장 중요한 것 = **PA-P1-01** — 증거 `out/cx_records.txt` (C04a–e) · `out/cx_records2.txt` (C10) · 아홉 팔 판정 재현 `out/cx_records.txt` C04f (L 가짜 FAIL → HOLD · `--verify-out` 통과) · `out/cx_records3.txt` (R3 `P_bar_W` 기록 + 유한값 → C FAIL → HOLD · R8 `n_attached` → NEG FAIL → HOLD).

**본 것**: v1 두 창 프로브 재실행 (Codex 14 · agy 섹션 1–4 · 6) · 보장별 작은 반례 약 60 건 · 내 변이 20 + agy v1 변이 6 재실행 · 범위 diff · 동결 핀 · 감싸개 비트 같음 12c (test_38 · s202).
**못 본 것**: 무거운 시험 (test_39 18–48c · 무거운 격자 표지) · Codex `mutant.py` (길어서 내 변이로 대체) · 실제 SLURM · 실제 디스크 가득 · 신호 실험 (안 함) · 실제 서버 환경 바꿈 · 원고 · 판정 수치 (열람 안 함).

## 1. 보장 표

| # | 보장 (출처) | 반례 | 결과 | 재현 |
|---|---|---|---|---|
| 1 | 정제 전 기록 = 반복 증거 자격 · 기록 결함은 TECH-도구 (§6-4 · R3T-P106) | 단계표에 없는 단계 이름 · 모르는 칸 · 걸음 ↔ (단계, 단계 걸음) 불일치 · 계획 밖 걸음 · 단계 길이 밖 단계 걸음 · 반환 자리 기록인데 그 값이 유한 · 없는 키 · 관측기 자리 모르는 칸 | **깨짐** (PA-P1-01) | `scripts/cx_records.py` · `cx_records2.py` · `cx_records3.py` |
| 2 | `MemoryError` = 어디서 났든 TECH-자원 (§6-4 예외 귀속 · R3VC-P202) | 관측기 추가 호출 · 프레임 읽기 → 버팀 / `on_step` 의 `np.count_nonzero` 할당 실패 → TECH-도구 | **깨짐** (PA-P2-01 · 앞 둘은 버팀) | `scripts/cx_observer.py` · Codex observer B · 내 적응 C |
| 3 | TECH-팔 다시 = 같은 입력 · 같은 환경 · 환경 바꿈 = 아홉 팔 · 값 열기 전 사유 · 1저자 · 한 번 (§6-4 · 열람 경계) | 아홉 팔 모두 TECH 뒤 팔별로 새 환경 다시 (사유 없음) · `--run` 가드가 현재 환경 대조 안 함 · 소수 환경 FAIL | **조건부 깨짐** (PA-P2-02) | `scripts/cx_env.py` · `cx_env2.py` |
| 4 | 파생 결측 면제 = 확인된 원인이 낸 칸만 (먼저 가르기 3 · R3T-P101) | DWELL 창 경계 (≥ w_start · n//2+1) · PINCH 비유한 + 하중 키 없음 / 문자열 / bool · TIME_LIMIT + 합 변조 · 멈춘 뒤 단계 호출 · 완주인데 e_scale 안 읽음 · 0 걸음인데 호출 5 | 버팀 | agy P1-04 · `scripts/cx_scope.py` · 변이 X02 · X19 · X20 |
| 5 | 형 오류 = TECH-도구 (§6-4 null 가르기) | 카운터 bool · float · 기록 칸 bool · float · 문자열 · `kind "NaN"` · 실행 기록 `attempt True / 1.0` · 유니코드 숫자 job id · NEG `eps` · 꼬리 · `n_pinched_dwell_end` · `L_c_jn_corrected_total` 에 문자열 · bool · inf | 버팀 (동결 r2 검사기가 받쳐 줌) / 끝 줄바꿈 · 줄 칸 형은 예외 | `scripts/cx_records.py` C06–C08 · `cx_types.py` |
| 6 | 엄격 JSON (중복 키 · NaN 토큰 거부) | 디스크의 `1e999` (엄격 파서 통과 → inf) | 버팀 (R2 검사 → TECH-도구 · verify rc 2) | `scripts/cx_types.py` C11d |
| 7 | 반복 FAIL = 완전 증거 + 같은 완전 환경 (R3T-P106 · v0.4) | kind 없음 · 열쇠 없음 · 다른 환경 같은 꼴 | 버팀 / 첫 기록만 비교 | Codex resolve_probe · `cx_records.py` C09 (PA-P3-02) |
| 8 | 시도 번호 · 핀 블록 · 옛 핀 검증 (R3T-P107) | Codex resolve_probe 21 경우 | 버팀 | `v1_probe_rerun/codex/resolve_probe.txt` |
| 9 | 실행 기록 ↔ 영수증 결속 (R3T-P105) | 표지 · 환경 열쇠 · 코드 해시 · 핀 · 예외 | 버팀 | Codex resolve_probe · 변이 X06 |
| 10 | 관측기 카운터 범위 (R3T-P102) | `n_viol_b -1 / True` · `memory_errors -1` · 버린 줄 위조 · 넘침 | 버팀 | agy P1-03 · Codex gates · 변이 X01 · X05 |
| 11 | TECH 동안 비교 수치 없음 · 요약 덧칸 거부 (R3T-P110) | TECH 요약에 옛 칸 · 비교값 추가 | 버팀 | Codex gates · agy P2-03 · 변이 X11 |
| 12 | 발사 탐침이 그 발사 값에 묶임 (R3T-P108) | 일꾼 · 메모리 · 걸음 · 시드 404 · 다른 등록 | 버팀 | Codex q5_runner · edges · agy P2-01 · 변이 X13 |
| 13 | 회계 조회 실패 · 상충 = 권한 없음 (R3T-P109) | sacct rc 1 · 부분 출력 · 두 상태 | 버팀 | Codex q5_runner · 변이 X14 |
| 14 | 묶음 왕복 · 검증 완료 / 부분 (R3T-P110 · P201 · P204) | 빈 폴더 하나 더 · OOM 뒤 회복 | 버팀 | Codex q5_bundle · q5_relay · agy P2-02 |
| 15 | 조기 이탈 = 그 팔 L 만 · 나머지 '계산 불능' (R3T-P113) | PINCH 이탈 R7 · R3 · 두 번 같은 걸음 예외 | 버팀 | agy P1-02 · 변이 X04 = 동등 변이 |
| 16 | 키 없음은 FAIL 아님 (R3T-P112) | `min_j_bn` · `min_am_jn_node*` 제거 | 버팀 | agy P1-01 · 변이 X15 |
| 17 | 0 걸음 중단의 e_scale (R3T-P205) | 실제 12c s202 0 걸음 `TIME_LIMIT` | 버팀 (TECH-자원) | agy P2-04 · 변이 X16 |
| 18 | 동결 자산 · 잠긴 코어 15 모듈 무변경 (Q5) | v1 핀 ↔ v2 ↔ 작업 트리 해시 · 범위 diff | 버팀 | `v1_probe_rerun/codex/pins_v2.txt` · §5 |
| 19 | 감싸개 비트 같음 | 12c s202 200 걸음 plain ↔ wrapped | 버팀 (18–48c 미실행) | test_38 7.6 s |
| 20 | 시험이 s404 를 실제 코어에 안 넣음 (Q1) | 실행 중 가드 · AST 검사 · test_51 대역 코어 | 버팀 (한정: r2 팔 함수를 spec 사전의 seed 404 로 직접 부르면 정적 검사를 피함 — 지금 시험엔 그런 호출 없음 · 직접 호출 1 곳은 seed 202) | Codex trace51 · 코드 읽기 |
| 21 | L-A 한계 · 시간쌍 · GC-1 · S10 문턱 | 경계 ±1 ULP · 0 분모 · 0.05/1.5 | 버팀 | Codex edges · agy 섹션 6 |

## 2. 발견

### PA-P1-01 (P1) — 비유한 기록 내용이 단계표 · 영수증과 대조되지 않음 → 모순 기록이 TECH-팔 증거 · 두 번이면 FAIL

- **보장**: §6-4 TECH↔FAIL 표 — "표에 없는 사유 = TECH-도구" · 먼저 가르기 5 "독립 기록 훼손 … 실행 기록과 영수증의 모순 … 출처 불명 → TECH-도구로 가장 앞선다" · TECH-도구 처리 "FAIL 로 바꾸지 않는다" · '정제 전 기록 · null 가르기' — 읽는 자리 = K_before · K_after · j_bn · j_bt · W_b · w_blade (걸음) / 반환값은 "동결 정제기가 이미 null 로 바꿔 있다".
- **코드 (코드 읽기)**: `nonfinite_record_ok` (L2010–2023) 는 키 일곱 · 형 · `site` 정규식만 본다. 걸음 기록의 `phase` 가 단계표에 있는지 · `phase_step` ≤ 그 단계 길이 · `step` = 단계 시작 + `phase_step` − 1 · `step` ≤ 실제 투영 호출 · `path` ∈ 위 여섯인지 안 본다. 반환 · 관측기 자리 기록은 그 자리의 저장값이 `null` 인지 안 본다 (반대 방향 '기록 없는 null' 만 `_null_scan` 이 본다). 반복 동일성 (`compute_identity`) 은 이 기록을 그대로 쓰고 `identity_gate` 가 걸음 기록 = L · 반환 `P_bar_W` = C · `n_attached` = NEG 로 보낸다.
- **반례 · 결과 (직접 재현)**:

| 경우 (R7 합성 영수증 · 그 밖 정상) | 첫 판 | 같은 기록 두 판 |
|---|---|---|
| C04a 걸음 기록 `j_bn` · `phase "DWELL"` · `phase_step 3340` (창 안) · `step 3` (PINCH 걸음) | TECH_ARM | **FAIL (L, 결정론)** |
| C04b `phase "NOT_A_PHASE"` | TECH_ARM | **FAIL (L)** |
| C04c `path "no_such_field"` | TECH_ARM | **FAIL (L)** |
| C04d `step` = 계획 걸음 + 5 · `phase_step 10⁶` | TECH_ARM | **FAIL (L)** |
| C04e `phase_step` = PINCH 길이 + 1 | TECH_ARM | **FAIL (L)** |
| C06 `phase " PINCH"` (앞 공백) | TECH_ARM | — |
| C10 반환 기록 `no_such_key` (코어에 없는 키) | TECH_ARM | **FAIL (L)** |
| C10 반환 기록 `P_bar_W` 인데 저장값 유한 (0.4900950242573405) | TECH_ARM | **FAIL (C)** |
| C10 반환 기록 `n_attached` 인데 저장값 0 | TECH_ARM | **FAIL (NEG)** |
| C10 관측기 기록 `no_such_obs` | TECH_ARM | **FAIL (L)** |
| C10 DWELL 창 안 `j_bn` 기록인데 관측 P_dwell 유한 (관측기 자신의 평균은 NaN 이어야) | TECH_ARM | **FAIL (L)** |

  아홉 팔 디스크 재현 (`make_summary` · `--verify-out`): C04f R7 두 판에 C04b+c+d 섞은 기록 → `3B0_R3_HOLD` (`GATE_FAIL_L`) · verify 통과 / `cx_records3.py` R3 `P_bar_W` 기록 두 판 → `3B0_R3_HOLD` (`GATE_FAIL_C`) · verify rc 0 / R8 `n_attached` → `3B0_R3_HOLD` (`GATE_FAIL_NEG`) · verify rc 0. 기대 = `3B0_R3_TECH_HOLD` (TECH-도구).
- **정직한 흐름에서 생기나 (추론)**: 정상 기록기 (`_nf` · SanitizeRecorder · 관측기 보고 훑기) 는 이런 꼴을 만들지 않는다. 생기는 길 = 기록기의 결정론적 결함 (같은 결함이면 두 판 모두 같은 기록 → FAIL) 이나 손 편집. 등록은 바로 그 경우를 TECH-도구로 두고 FAIL 로 바꾸지 말라고 한다. 첫 판만 봐도 TECH-팔로 분류돼 같은 핀 다시 돌리기가 허용된다 (TECH-도구면 거부).
- **확인한 반대 근거 (코드 읽기)**: r2 는 `res_out = dict(res)` 로 코어 반환 키를 그대로 옮기고 몇 키만 덮어쓴다 (`blade_projection_diag` · `dwell_second_half_diag` · `ke_release_start_sum_consistent` · `*_raw` 등, r2 L604–628). 그래서 `P_bar_W` · `n_attached` 같은 옮긴 키의 `core_return` 기록은 저장값이 반드시 `null` 이다. 덮어쓴 키는 코어 단계 기록과 유한한 r2 값이 정직하게 같이 있을 수 있으니 대조에서 빼야 한다.
- **최소 고침 제안**: 기록 꼴 검사 뒤 '기록 ↔ 영수증' 대조 하나 — 걸음 자리 = 단계표 결속 (이름 · 길이 · 시작 + 단계 걸음 − 1 · ≤ 호출 수 · 여섯 칸) / `r2_return` · `observer` 자리 = 그 경로가 저장 객체에 있고 값이 `null` / `core_return` = r2 가 옮긴 키만 같은 조건. 어긋나면 TECH-도구 (예 `NONFINITE_RECORD_CONTRADICTS_RECEIPT`). 시험 = 위 표 · C04f · C10s.

### PA-P2-01 (P2) — `on_step` 의 `MemoryError` 부분 상태 → TECH-도구

- **보장**: §6-4 예외 귀속 — "`MemoryError` = 어디서 났든 TECH-자원" · "관측 내부 오류로 세기 전에 `MemoryError` 를 먼저 가른다" · 먼저 가르기 3 (원인에서 생긴 결측은 대조하지 않음).
- **코드 (코드 읽기)**: `R3Observer.on_step` 는 w > 0 에서 단계별 `n_w_blade_positive` · `sum_w_blade_positive` 를 먼저 올리고 (L1086–1087) 그다음 `np.count_nonzero(np.asarray(mass) > 0.0)` (격자 크기 할당, L1088) 을 한다. 여기서 `MemoryError` 가 나면 `wrap` 이 `memory_errors += 1` 만 하고 (L1012–1013 · `extra_call_failures` 줄 없음) 줄 · 최대 위치는 비어 남는다.
- **반례 (직접 재현)**: 실제 `R3Observer.wrap` 에 대역 투영 + `np.count_nonzero` 한 번 `MemoryError` → 단계 양수 1 · 합 9.09e-13 · 줄 0 · 최대 위치 null · `memory_errors 1` (`out/cx_observer.txt` A1, 대조 A0 = 줄 1). 같은 상태의 R7 합성 영수증 분류 → **TECH_TOOL** (`ROW_COUNT · ROW_SUM · ROW_TOTAL · ROW_MAX_POSITION_MISSING` + 자원 사유) · `rerun_allowed` = 거부 `NEXT_ACTION_FIX_TOOL_NEW_PIN` (B1 · B2). 대조 B0 (추가 호출 `MemoryError`) = TECH_RESOURCE.
- **기대**: TECH_RESOURCE (같은 핀 한 번 다시). **판정 영향**: 그 판의 판정은 둘 다 `3B0_R3_TECH_HOLD` — 다음 행동만 다르다 (새 핀 · 두 창 재확인을 요구). Codex v1 은 같은 부류 (R3T-P103) 를 다시 돌리기 권한 때문에 P1 로 셌다. 이 리뷰의 등급 정의 (판정 불변) 로 P2.
- **최소 고침 제안**: `on_step` 의 할당 (`n_mass` 계산) 을 단계 카운터 올리기 앞으로 옮기거나, `wrap` 의 `MemoryError` 를 걸음 · 자리와 함께 `extra_call_failures` 꼴로 남겨 그 걸음의 줄 대조를 파생으로 뺀다.

### PA-P2-02 (P2 · 조건부) — 다시 돌리기 환경 = 첫 판 환경을 아무 데서도 안 봄

- **보장**: §6-4 TECH-팔 처리 "같은 입력 · 같은 환경으로 한 번 다시" · 열람 경계 "환경을 바꿔 아홉 팔을 다시 돌리는 것은 같은 환경으로 돌릴 수 없을 때만 · 값을 열기 전 사유 · 1저자 승인 · 한 번 · 아홉 팔 모두".
- **코드 (코드 읽기)**: `_resolve_pin_block` (L2671–2700) 은 첫 판 TECH 뒤 둘째가 OK/FAIL 이면 환경 열쇠를 안 보고 둘째를 쓴다. `env_change_plan` 은 사유가 하나라도 있어야 열린다. 스위트는 최종 판들의 소프트웨어 열쇠 다수결만 본다 (L2889–2899). `run_attempt_problems` · `rerun_allowed` (발사 가드 · 실행기 `--rerun-check`) 는 현재 환경을 첫 판과 대조하지 않는다.
- **반례 (직접 재현, `out/cx_env.txt`)**: E1 아홉 팔 모두 `TIME_LIMIT` (환경 A) → 팔별로 환경 B 에서 다시 (사유 없음) → **`3B0_R3_PASS`** · verify rc 0 · 환경 바꿈 계획 없음. E2 아홉 팔 모두 TECH-팔 (NaN) → 같은 꼴 → **PASS**. E4 `run_attempt_problems` 가 환경이 다른 컨테이너에서 R1 attempt 2 를 허용 (`[]`). E5 (`out/cx_env2.txt`) TECH-팔 다시를 다른 환경에서 했는데 그 판이 L FAIL → 소수 환경이어도 FAIL 유지 → `3B0_R3_HOLD`.
- **판정 영향 (추론)**: E1 · E2 의 PASS 는 등록 절차 (사유 기록 + 아홉 팔 환경 바꿈) 를 밟았어도 같은 판들로 나왔을 값이다 — 빠진 것은 절차 기록과 '값 열기 전 사유' 순서. 한 팔이라도 첫 환경에 남으면 소수 쪽이 TECH-도구 → `TECH_HOLD` 이고, 그때는 이미 2 회 돈 팔이 있어 환경 바꿈도 막힌다 (운영자가 경고 없이 막다른 길에 든다). E5 는 등록이 규정하지 않은 다른 환경 판의 FAIL 을 FAIL 로 둔다 (보수 쪽 · 결과 덮지 않음 원칙). 그래서 P2.
- **최소 고침 제안**: 같은 핀의 둘째 판 열쇠 ≠ 첫 판 열쇠이고 유효한 환경 바꿈 계획이 없으면 TECH-도구 (`RERUN_ENV_DIFFERS`), 발사 가드 · `--rerun-check` 가 현재 열쇠를 첫 판과 대조해 다르면 거부하고 `--env-change-check` 로 안내.

### PA-P3-01 — 정규식 `$` 끝 줄바꿈 (직접 재현)
`_JOB_ID_RE` · `_REASON_RE` · `_SITE_RE` · `_HEX64_RE` · `ATTEMPT_DIR_RE` 가 `$` 로 끝나 `"…\n"` 을 받는다. `job_id "123\n"` → 분류 OK (C07) · `site "core_return\n"` 기록 → 꼴 검사 통과 후 `site in ("core_return","r2_return")` 거르기에서 빠지고 FAIL (C) 까지 감 (C10 마지막 줄). 핀 · 회계는 문자열 같음 비교라 대개 TECH-도구로 닫힌다. `\Z` 또는 `fullmatch` 권고.

### PA-P3-02 — 반복 동일성 = 첫 기록만 (직접 재현)
C09: 두 판의 첫 기록이 같고 뒤 기록이 다르면 (판 1 = 걸음 9 `w_blade nan` · 판 2 = DWELL `K_after +inf`) 결정론적 FAIL. 등록 문면 "정제 전 기록이 같은 사유 코드 · 칸 · 단계 · 걸음 · 종류" 는 기록 하나인지 전체인지 열려 있다. 첫 비유한 뒤는 결정론이 약해 보통 같다 [추론] — 해석을 README 에 적거나 전체 대조로.

### PA-P3-03 — 양수 줄 정수 칸 형 (직접 재현)
C08: `n_mass_nodes True` · `step 7.0` · `phase_step 7.0` → 분류 OK. 관문은 호출 · 합으로 정하므로 판정 불변. 줄 칸에도 `type(v) is int` 권고.

### PA-P3-04 — 비유한 기록 버린 수 (코드 읽기)
`run_r3_arm` 이 관측기 걸음 기록 (상한 5000) + 정제 기록 + 관측기 보고 훑기를 합친 뒤 `build_receipt` 가 5000 으로 자른다 (L1523–1524). 관측기 `nonfinite_dropped` · `SanitizeRecorder.dropped` 는 영수증에 더해지지 않고, 걸음 기록이 많으면 코어 반환 기록이 먼저 밀려난다 → 그 칸이 '기록 없는 null' → TECH-도구 (보수 쪽). 걸음 비유한이 수천 번 이어지는 런에서만.

### PA-P3-05 — 시험 공백 (직접 재현, §4)
살아남은 변이: X03 (`_load_value_ok` 항상 참 → 'PINCH 비유한 + 관측 `P_bar_W` null · 관측기 기록 없음' 이 TECH-도구 → TECH-팔로 바뀌는데 v2 시험이 없다 · `out/cx_survivors.txt`) · X17 (기록 키 집합 정확 일치 제거 → 덧키 · 반환 자리 키 빠짐 허용) · X18 (환경 바꿈 사유가 팔마다 달라도 유효). 도구 동작은 셋 다 맞다. X04 (조기 이탈의 팔 `gates["L"]`) 는 스위트가 FAIL 사유로도 L 을 내려 보고가 같다 = 동등 변이.

### PA-P3-06 — `--arms` 중복 (코드 읽기 · 추론, 실행 안 함)
`--arms id,id` 가 그대로 작업 둘이 된다 (L4210–4215). 일꾼 1 이면 둘째가 `REFUSED_EXISTS`. 일꾼 > 1 이면 두 프로세스가 같은 `attempt_N` 을 만들려다 `FileExistsError` 가 `ex.map` 으로 올라와 요약이 안 써질 수 있다. 일 전 거부 권고.

### 참고 (등록 문면 한계 · 도구 결함 아님)
C05: DWELL 창 안 `j_bn` 기록 + 코어 P_dwell 을 1 ULP 바꾼 경우 → TECH-팔 (비교 면제). 먼저 가르기 3 이 "하중 다섯 비트" 를 파생 비교로 빼라고 적으니 도구는 문면대로다. 유한한 두 값의 어긋남은 비유한 원인이 낼 수 없는 꼴이라, 막으려면 PA-P1-01 의 대조 (관측 값 ↔ 자기 기록) 로 닫힌다.

## 3. v1 프로브 재실행 (v2 · 이 컨테이너 Python 3.13)

| 창 · 프로브 | v1 결과 | v2 결과 | 판단 |
|---|---|---|---|
| Codex edges | read_probe s404 · 다른 등록 = LAUNCH_OK | FAIL · 나머지 (L-A 9/9 · GC 594 · 시간쌍 · S10) 같음 | 고침 확인 |
| Codex phase | DWELL K_after NaN + PINCH 합/횟수 변조 = TECH_ARM | TECH_TOOL · 8/8 기대 일치 | 고침 확인 |
| Codex derive_probe | d0 · d6 / 기록 제거 / 예외 다름 = TECH_ARM · FAIL | TECH_TOOL · 기대 일치 | 고침 확인 |
| Codex observer A / B | A: 창 앞 DWELL NaN + P_dwell 1 ULP 변조 = TECH_ARM (반복이면 FAIL) · B: 프레임 읽기 MemoryError / ArithmeticError = OK | A: TECH_TOOL (`P_dwell_bit_equal`) · B: RESOURCE / TOOL | 고침 확인 |
| Codex observer C | MemoryError 추가 호출 = TOOL | 원 프로브 그대로면 TOOL (v2 새 칸을 안 옮김) · 새 칸 옮긴 적응판 = RESOURCE | 고침 확인 (프로브 한계) |
| Codex resolve_probe (21) | 10 불일치 | 21 모두 판정 일치 · `changed_env_one_arm_only` 는 팔 OK · 스위트 TECH_HOLD (프로브가 팔 결과를 잼) | 고침 확인 |
| Codex gates (적응: 묶음 안 써짐 처리) | 카운터 · 버린 줄 · TECH+옛 칸 통과 | TECH_TOOL · verify false · bundle rc 2 | 고침 확인 |
| Codex controls · restore | — | v1 과 같음 (슬롯 6/6 복원) | 버팀 |
| Codex q5_runner | 탐침 불일치 발사 · 회계 실패 권한 | rc 2 · 제출 0 · `ACCOUNTING_QUERY_FAILED` TECH_TOOL · 다시 거부 | 고침 확인 |
| Codex q5_bundle · q5_relay | 빈 폴더 하나 더 통과 · 반입 불일치 | bundle rc 2 · 파일 20 · repo verify 통과 | 고침 확인 |
| Codex smoke (test_11) | 예외 모듈 `dem_suyoung_sf2d_dev.py` 를 잠긴 코어로 셈 | 같음 — 1저자 Q5 (잠긴 코어 = 동결 런타임 15 모듈) 로 처리 | 결정으로 처리 |
| Codex trace51 | test_51 이 s404 실제 코어 통합 | 적용 안 됨 (v2 test_51 = 대역 코어 · 진짜 소형 통합은 51b R7/R8) | 고침 확인 |
| Codex pins | v1 핀 고정 | 적응: 잠긴 코어 15 + 등록 = v1 핀 · v2 · 작업 트리 같음 | 버팀 |
| Codex mutant | — | 안 돌림 (길다 · §4 로 대체) | 미확인 |
| agy 1 지문 | — | 동결 핀 · 잠금 · 표 28 일치 · 드라이버 · 실행기 해시 = v2 값 | 정상 |
| agy 2 다섯 항목 | — | v1 과 같음 | 버팀 |
| agy P1-01 | 키 없음 = FAIL → HOLD | TECH_TOOL → TECH_HOLD | 고침 확인 |
| agy P1-02 a/b/c | NEG · C 오염 | L 만 거짓 · NEG/C = 계산 불능 | 고침 확인 |
| agy P1-03 a/b/c | PASS · RESOURCE · OK | TECH_HOLD · TOOL · TOOL | 고침 확인 |
| agy P1-04 a–e | TECH_ARM · 반복 FAIL | TECH_TOOL · 반복 TECH_TOOL | 고침 확인 |
| agy P2-01 | 발사 rc 0 · 제출 1 | rc 2 · 제출 0 | 고침 확인 |
| agy P2-02 | OOM 회복 묶음 rc 2 | rc 0 verified_complete | 고침 확인 |
| agy P2-03 | 덧칸 요약 verify 통과 · 묶음 0 | false · 2 | 고침 확인 |
| agy P2-04 | 0 걸음 TIME_LIMIT = TOOL | RESOURCE | 고침 확인 |
| agy P2-05 | OK · OK · FAIL · 3 | TOOL · FAIL · TOOL · 거부 | 고침 확인 (보수 쪽) |
| agy 5 변이 N01–N05 · N07 | v1 모두 생존 | §4 — 모두 죽음 (test_68 · test_60) | 고침 확인 |
| agy 6 S10 · sacct -P | — | 같음 | 버팀 |

## 4. 변이 (모래상자 사본 · 18 v2 시험 53–70 한 프로세스 · 원본 바이트 복원)

| ID | 약하게 한 v2 가드 | 결과 | 잡은 시험 · 사유 | 옳은 이유? |
|---|---|---|---|---|
| X01 | `n_viol_b` ≤ 실제 호출 (R3T-P102) | 죽음 | test_54 `'FAIL' != 'TECH_TOOL'` | 예 |
| X02 | DWELL 창 범위 (R3T-P101) | 죽음 | test_53 `TECH_ARM != TECH_TOOL` | 예 |
| X03 | 하중 칸 '있고 수' (R3T-P101) | **생존** | — | 시험 공백 (PA-P3-05) |
| X04 | 조기 이탈 팔 L 거짓 (R3T-P113) | 생존 | — | 동등 변이 |
| X05 | 버린 줄 = 상한에서만 (R3T-P102) | 죽음 | test_54 `'OK' != 'TECH_TOOL'` | 예 |
| X06 | 실행 기록 환경 열쇠 = 영수증 (R3T-P105) | 죽음 | test_57 `PASS != TECH_HOLD` | 예 |
| X07 | 반복 FAIL 완전 증거 (R3T-P106) | 죽음 | test_58 | 예 |
| X08 | 옛 핀 검증 (R3T-P107) | 죽음 | test_70 `PASS != TECH_HOLD` | 예 |
| X09 | 최종 판 소프트웨어 열쇠 하나 (R3T-P107) | 죽음 | test_59 | 예 |
| X10 | 파생 표지 재유도 (R3T-P104) | 죽음 | test_58 `FAIL != TECH_TOOL` (test_56 은 함수 단위라 안 잡음) | 예 |
| X11 | 요약 덧칸 거부 (R3T-P110) | 죽음 | test_62 | 예 |
| X12 | 프레임 읽기 MemoryError = 자원 (R3T-P103) | 죽음 | test_55 `TECH_TOOL != TECH_RESOURCE` | 예 |
| X13 | 탐침 일꾼 결속 (R3T-P108) | 죽음 | test_70 `LAUNCH_OK != FAIL` | 예 |
| X14 | 회계 상충 (R3T-P109) | 죽음 | test_61 | 예 |
| X15 | 키 없음 ≠ FAIL (v1 꼴로 되돌림 · R3T-P112) | 죽음 | test_64 `FAIL != TECH_TOOL` | 예 |
| X16 | 0 걸음 e_scale 파생 (R3T-P205) | 죽음 | test_55 | 예 |
| X17 | 기록 키 집합 정확 일치 (R3T-P106) | **생존** | — | 시험 공백 |
| X18 | 환경 바꿈 사유 하나 (R3T-P107) | **생존** | — | 시험 공백 |
| X19 | 창 경계 `>=` → `>` | 죽음 | test_53 | 예 |
| X20 | 창 첫 걸음 n//2+1 → n//2 | 죽음 | test_53 | 예 |
| agy N01–N05 | S10 분수 · 재생 TECH · NEG · 비영 압착 둘 | 모두 죽음 | test_68 | 예 |
| agy N07v2 | 실행기 rerun 코드 핀 검사 | 죽음 | test_60 'pinned code file changed' | 예 |

기준선 (변이 없음) 18/18 통과 · 17 s. 변이마다 블록 생성기를 다시 돌리고 드라이버 · 실행기 · 블록을 바이트 복원했다.

## 5. 범위 · 핀

- `git diff --name-only aff3ce08d^ c778f7a5c`: r3 실행 README · mutation · r3_block · r3_run.sh · v2/ 증거 · findings.json · 진행 기록 · 도구 셋. 동결 목록 (3A · 3B · pilot · r2 · C-0 진단 · cluster pilot/2b/2c · suyoung 모듈 · C-0 리뷰 폴더 · `docs/data/` · 등록) 에 대한 `git diff --stat aff3ce08d^ f45918319` = 빈 출력. `c778f7a5c..f45918319` 에 도구 파일 변화 없음.
- 잠긴 코어 15 + 등록 sha256 = v1 핀 `ce67ef778` · v2 `f45918319` · 작업 트리 모두 같음 (`v1_probe_rerun/codex/pins_v2.txt`).

## 6. 돌린 명령 (모두 작업 트리 또는 출력 폴더 · 한 번에 한 프로세스 · 3 분 이하)

공통 환경: `PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1` · 작업 트리 git = `diff` · `show` 만.

```
cd wt_coat_pa
git diff --name-only aff3ce08d^ c778f7a5c ; git diff --stat aff3ce08d^ f45918319 -- <동결 목록>
git show ce67ef778:<file> | sha256sum ; git show f45918319:<file> | sha256sum      # pins_v2.txt
E=docs/reviews/codex_coat3b0r3_tool_recheck_evidence_20261216
timeout 170 python3 -B $E/{edges,phase,derive_probe,observer,resolve_probe,controls,restore,q5_runner,q5_bundle,q5_relay,trace51,smoke}.py
timeout 170 python3 -B <out>/scripts/v1adapt_gates.py ; ... v1adapt_observer_C.py
timeout 175 python3 -I -B <out>/scripts/v1adapt_agy.py          # agy 섹션 1–4 · 6 (5 = 변이로 대체)
timeout 170 python3 -B <out>/scripts/cx_records.py ; cx_records2.py ; cx_records3.py
timeout 170 python3 -B <out>/scripts/cx_observer.py ; cx_env.py ; cx_env2.py ; cx_types.py ; cx_scope.py ; cx_survivors.py
cd <out>/mut/tree && python3 -m unittest scripts.test_coating_mpm_stage3b0_r3.<v2 시험 각각> ; ...TestR3WrapperBitEqual.test_38_wrapper_bit_equal_12c
cd <out>/mut && python3 -B run_mut.py baseline ; run_mut.py X01,…,X20 (네 번에 나눔) ; run_mut_agy.py N01,N02,N03 ; N04,N05,N07v2
```

`<out>` = `/tmp/claude-0/s/185331330936/scratchpad/coat_r3_v2_preattack` · 결과 = `out/*.txt` · `v1_probe_rerun/{codex,agy}/` · `mut/*.jsonl`.

작업 트리 상태: 실행기 (`r3_run.sh`) 를 부르는 프로브 (Codex q5_runner · agy P2-01 · 섹션 6) 의 `python -I` 하위 프로세스가 환경 변수 `PYTHONDONTWRITEBYTECODE` 를 무시해 작업 트리에 `__pycache__` 둘 (`scripts/` · `suyoung_next_registrations_20261125/driver/`, 00:49:08 · git 무시 대상 · 추적 파일 변화 0) 을 남겼다 — 내 세션 시각 뒤 파일만 지웠고 끝에 `git status --porcelain --ignored` = 0 줄. 본 리포 (`/home/user/Yonghoon-DEM-DFT`) 에는 아무것도 쓰지 않았다.
