# 코팅 2D MPM Stage 3B-0 r3 — 도구 · 실행기 · 시험 (개발 자료 · 판정 아님 · 2026-12-16)

> **표지 (영수증 · 요약 출력에 그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · 개정 `G3B0-R3-LA-C2` (그 아래 `G3B0-R2-C1` · `GC-1`) · 노트 "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정" · "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)".
> **이름 (등록 Q12 · 도구에서 고정)**: 등록 `coating_stage3b0_r3_7disk_baseline_20261216_v1` · study scope `STAGE3B0_R3_7DISK_BASELINE_NU_FIXED_C2` · 판정 `3B0_R3_PASS` / `3B0_R3_HOLD` / `3B0_R3_TECH_HOLD` · 사유 `GATE_FAIL_L` · `GATE_FAIL_NEG` · `GATE_FAIL_C` · `TECH_ARM` · `TECH_TOOL` · `TECH_RESOURCE` · 우선순위 TECH > HOLD > PASS.
> **근거**: 등록 v0.4 `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` (1저자 12-16 비준 = §10 Q1–Q14 권고대로 · 그 파일 sha256 `e75a0ef7…` 를 시험이 지킨다) §4 · §6 · §11 · 두 창 대조표 `docs/reviews/rebuttal_compare_coat3b0r3_20261216.md` · `docs/reviews/rebuttal_compare_coat3b0r3_v03_20261216.md` · `docs/reviews/rebuttal_compare_coat3b0r3_v04_20261216.md` 의 도구 단계 항목.
> **지위**: 도구 · 시험만 (**개발 자료**).  등록 런 0 건 · 계산 서버 접속 0 · 잡 제출 0.  이 컨테이너에서 돈 MPM 은 연기 시험 (12c 짧은 단계 · 18 · 24 · 36 · 48c 각 200 걸음 · probe 2 걸음 · 시드 s202 · s101) 뿐이고 등록 칸 값이 아니다.  관문 시드 s404 는 기하 검사만 (MPM 걸음 0).  ⚠ 정정 12-16 (Codex T111 · 원문은 그대로 둠) — 등록 9 팔 본 런 0 건.  공식 시험 `test_51` 은 s404 7 팔에도 팔당 5 걸음 (PINCH 2 · DWELL 1 · RELEASE 1 · HOLD_FREE 1) 의 축소 단계를 등록 격자에서 실행했다 (시험 1 회당 합 35 걸음 · 위 연기 목록에서 빠졌던 것 · 로그에 관문 값 없음 · 축소 영수증은 `--verify-out` 이 등록 밖으로 거부 · 결과 판정에 쓰지 않음 · 실행 횟수는 기록 없음 [미확인]).  발사용 사전 측정 시드 = s202 (근거 = `docs/reviews/codex_review_coat3b0r3_tool_recheck_20261216.md` T111).  발사 순서 = 두 창 구현 재확인 GO → r2 HOLD 봉인 확인 (Q13) → 발사 전 점검 (s404 기하 서버 재현 · 사전 측정) → **1저자 발사 승인** (등록 §4-4).
> **동결 자산 0 바이트 무변경**: 잠긴 3A · 3B · pilot · r2 모듈 겸 평가기 · C-0 드라이버 · r2 · C-0 실행기와 블록 · 기하 기록 (s303 · s404) · r2 · C-0 회수 원자료 (시험 `test_50` 이 sha256 로 지킨다).  동결 함수는 읽기 전용으로 감싼다 — 모듈 속성을 그 호출 동안만 바꾸고 `finally` 로 되돌린다 (`test_29` 가 되돌림을 본다).

> **지금 (12-23 밤 21:12)**: 도구 v2.9.3 = `3b25d7164` (도구 sha256 `13ac6bc5…` · 실행기 md5 `1528fe94…` · 핀 20 · 시험 191) — 마지막 두 창의 `R3V9C-P101` · `P102` · `R3V9A-P201` 만 고침 (`v293/notes.md`).  본 세션 재확인 + 고치지 않은 조수의 공격 (`v293/attack/`) = **뚫리지 않음 · P1 0** · 새 한계 여섯 `CK293-01`–`06`.  바깥 회차는 더 없다 (1저자 12-23).  ✅ r2 HOLD 봉인 (1저자 12-23 21:16 *"r2 보류 봉인"* · `docs/data/coating_stage3b0_r2_20261214/SEAL.md`).  ✅ 서버 점검 통과 (12-23 21:20 · `CHECK_OK` · `v293/notes.md` §6 의 두 가지도 바란 대로 · 저장 장치 lustre).  ✅ 1저자 발사 승인 (12-23 21:22 *"코팅 r3 발사"* · probe 가 `LAUNCH_OK` 일 때).  ✅ probe `LAUNCH_OK` → 🚀 **발사 12-23 21:25 KST = 잡 436862** (아홉 팔 · 9 코어 · 최대 36 시간).  남은 것 = 끝남 → `bundle` → 평가.
> (12-22 밤 줄 그대로: 도구 v2.9.2 = 실행기 `56d93e07f` (파이썬 도구는 v2.9.1 `0e14e2afa` 그대로) — v2.9 (`0c1e11ec4` · 두 창 판정 COAT3B0R3-TOOL-V28-1222 의 새 지적 열둘) 위에, 내부 공격 검토의 여덟 (`CA29-01`–`08` · 틀린 판정 0 · v2.9.1) 과 짧은 확인의 둘 (`CK291-01` · `02` · 틀린 판정 0 · v2.9.2) 을 고침: **제출된 작업이 맨 먼저 자기 번호를 그 제출의 표지에 적고, 못 적으면 아무것도 계산하지 않는다** · 함께 시작하는 팔을 기다려 봄 · 빈 폴더가 남지 않음 · 시작한 작업의 번호를 다른 명령이 치우지 않음.  실행기 md5 `b71e7c36…` · 시험 180 (`v291/notes.md` · `v292/notes.md`).  다음 = 마지막 두 창 확인 (요청서 `docs/reviews/rebuttal_coat3b0r3_tool_v291_request_20261222.md`) → r2 HOLD 봉인 확인 → 서버 `--check` · 사전 측정 → 1저자 발사 승인.  발사 권한 아님.)
> **그 전 (12-22 저녁)**: 도구 v2.9 = `0c1e11ec4` — 두 창 판정 COAT3B0R3-TOOL-V28-1222 (둘 다 HOLD) 의 새 지적 열둘을 고침: 제출은 한 번에 하나 (답을 잃은 제출은 대기열에 잡 이름을 물음 · `release`) · 일꾼은 자기가 만든 것만 지움 · 첫 실행은 모든 기록이 온전할 때만 · 빈 시도도 묶음에 남음.  실행기 md5 `971266ba…` · 시험 164 · 기록 `v29/notes.md`.  마지막 두 창 좁은 재확인 전 · 발사 권한 아님.
> (12-22 낮 줄 그대로: 도구 v2.8 = `d7b1ee7fa` — v2.7 독립 공격 검토 (`v27/preattack_20261222/REPORT.md` · `CA27-01`–`13`) 의 고침.  재실행은 그 명령이 직접 받은 회계 답으로 판단하고 잡의 가드도 같은 사본을 읽는다 · 시작을 못 적은 팔은 흔적 없이 되돌리고 첫 실행을 다시 낸다 · `--no-requeue` · 요약을 다시 쓰는 `summary` · 연기 시험은 s404 를 거절.  시험 먼저 `8cfe1ae0b` · 적색 `cf4150182` · 기록 `ac09703fa` (조수 가지를 합침 커밋 `8674f970b` 로 · 커밋 번호 그대로) · 노트 `v28/notes.md` · 등록 보충 v27 을 제자리에서 고침 (§4 여덟 읽기 = ✅ 1저자 12-22 *"모두 권고대로"*) · 가벼운 시험 155 OK (건너뜀 1) · 변이 69/71 (생존 = 대조 둘) · 동결 17/17 · `--check` CHECK_OK pins=20 · 실행기 md5 `892a4088b845cba0…` (전체 = `v28/notes.md` §2).  다음 = Codex · agy 두 창 좁은 재확인 (`docs/reviews/rebuttal_coat3b0r3_tool_v28_request_20261222.md` · ⬜ 발송 = 1저자) · 개발 자료 · 등록 런 발사 없음.)
> (12-22 아침 줄 그대로: 도구 v2.7 = `44830ffc0` (도구 · 실행기 · 블록 · 등록 보충 v27) + `e1ffeba7a` (끝 기록 자리 256 KB · 재실행이 조회 답을 보여 줌) — 두 창 판정 COAT3B0R3-TOOL-V26-1221 (둘 다 HOLD · 새 P1 12) 처분 · 1저자 12-22 *"권고대로 진행"* (대조표 `docs/reviews/rebuttal_compare_coat3b0r3v26_20261222.md` §4 Q1 (가) · Q2).  정직한 실행에서 날 수 있는 셋 (핀 경계 · 회계 조회 · DWELL 표본) 은 하나씩 고치고, 기록을 쓴 뒤 고친 아홉은 **쓰는 순간의 sha256** (`<팔>/attempt_<n>.record_hashes.json`) 하나로 막는다.  시험 먼저 `84bb88fde` · 적색 기록 `6c18cc542` · 시험 입력 `9abec903d` · 기록 `f2e4df723` (조수 가지 `tmp/coat-r3-v27-1222` 를 합침 커밋으로 반입 = 커밋 번호 그대로) · 노트 `v27/notes.md` · 등록 보충 `docs/reviews/coating_stage3b0_r3_registration_addendum_v27_20261222.md` (§4 다섯 = ⬜ 1저자 확인 대기) · 가벼운 시험 144 OK (건너뜀 1) · 변이 86/88 (생존 = 대조 둘) · 동결 17/17 · `--check` CHECK_OK pins=20 · 실행기 md5 `6a7cfa2e2150ca93a6a2f4e1e20029d3`.  독립 공격 검토 12-22 (`v27/preattack_20261222/REPORT.md`) = **고친 뒤 보내기** (P1 4 · P2 6 · P3 3 · 원장 `CA27-01`–`13`) → v2.8 (시험 먼저) → Codex · agy 두 창 좁은 재확인 · 개발 자료 · 등록 런 발사 없음.)
> (12-21 밤 줄 그대로: 도구 v2.6 = `6f7d9692e` (기록 꼴 검사 하나 — 칸 → 규칙 표 (기록기 줄 인용) · IN_STEP 세는 칸 결속 · PRE_STEP 관측기 호출 막이 · 예외 자리 · 함수 · 잠긴 코어 · 원인 꼴 · 소프트웨어 열쇠 글자 · BLAS 이름 대소문자) · 시험 먼저 `ea9af8a7d` · 적색 기록 `ac233fb5b` · 시험 입력 `91e34a43f` · 기록 `1111c2ef1` (조수 가지 `tmp/coat-r3-v26-1221` 에서 반입 · 기록 안 커밋 번호 = 반입 번호로 바꿈 · 보관 경로 차이 = 이 README · `v25/notes.md` 두 줄뿐) · 노트 `v26/notes.md` · 가벼운 시험 127 OK (건너뜀 1) · `test_39` OK · r2 11 OK · 변이 58/59 (생존 = 대조 N00) · 동결 17/17 · `--check` CHECK_OK pins=20 · 원장 `R3RC5-P101` – `P103` · `R3RC4-P101` · 새 `R3RC5-P301` = claimed_fixed `6f7d9692e` · 세션 재현 = 증거 단계 다시 돌림 SAME 46 · DIFF 0 · rc 0 (변이 · `test_39` 는 조수 기록 그대로) → 두 창 요청서 `docs/reviews/rebuttal_coat3b0r3_tool_v26_request_20261221.md` (COAT3B0R3-TOOL-V26-1221 · Codex · agy 같은 요청서 · ⬜ 발송 = 1저자) · 개발 자료 · 등록 런 발사 없음.)
> (12-21 저녁 줄 그대로: 도구 v2.5 = `5da001b89` (RC4-01 · 잠긴 코어 IN_STEP 예외 자리를 단계 시간표와 대조) + `397e58124` (RC4-02 · 환경 교체 열쇠를 도구 자신의 열쇠 규칙으로) · 노트 `v25/notes.md` · 등록 보충 `docs/reviews/coating_stage3b0_r3_registration_addendum_v25_20261221.md` (✅ 1저자 12-21 Q5 · 두 문장 + 해석 3 = 한계) · 독립 짧은 재확인 12-21 (`v25/recheck_20261221/REPORT.md` · 반입 `6b0d4c414` · 판정 = 노트 읽기 전) = 새 P1 셋 (`R3RC5-P101` 관측 계수기의 범위 밖 값 · 목록 꼴이 TECH-도구가 아님 · `R3RC5-P102` 기록기가 쓸 수 없는 꼴 둘 · `R3RC5-P103` 환경 열쇠에서 기록기가 쓸 수 없는 글자가 새 환경으로 셈해짐 · 셋 다 v2.4 = v2.5 · 손으로 고친 기록에서만 판정이 바뀜 · 정직 경로 판정 바이트 같음) · 지난 네 항목 = 닫힘 3 · 부분 1 (`R3RC4-P101` → open) · 조수 = 변이 10/10 · 동결 17/17 · `--check` CHECK_OK pins=20 · 세션 재현 = 탐침 셋 (계수기 · 자리 · 열쇠) 출력 바이트 같음 → 처분 = ✅ 1저자 12-21 18:2x *"권고대로"* = v2.6 기록 꼴 검사 하나 (조수 가지 `tmp/coat-r3-v26-1221` · 시험 먼저 · 정직 경로 바이트 같음) → 내부 재확인 없이 Codex · agy 두 창 · 개발 자료 · 등록 런 발사 없음.)
> (12-21 낮 줄 그대로: 도구 v2.4 = 묶음 1 (12-20 반입 · `v24/b1_notes.md`) + 묶음 2 (12-21 반입 · `v24/b2_notes.md` · 가벼운 시험 116 OK · 동결 17 그대로 · 아래 옛 문장 14 곳에 '대체됨 12-21' 표지) · 계획 `docs/reviews/coating_stage3b0_r3_tool_v24_plan_20261218.md` (✅ 1저자 12-18 비준) · 독립 짧은 재확인 12-21 (`v24/recheck_20261221/REPORT.md` · 22 항목 = 닫힘 19 · 부분 3 · 새 P1 2 = `R3RC4-P101` 예외 기록 자리 ↔ 시간표 미대조 · `R3RC4-P102` 환경 교체 새 열쇠 검사 약함 · 변이 29/29 · 정직한 회귀 0 · 동결 17 같음) → 두 창 요청 보류 · 다음 = v2.5 (두 P1 · 시험 먼저 · ✅ 1저자 12-21 *"코팅 v2.5 진행"*) → 짧은 재확인 → Codex · agy 두 창 · 개발 자료 · 등록 런 발사 없음.)
> (12-18 줄 그대로: 도구 v2.3 = Codex 한 창 재확인 HOLD (§15 머리) → v2.4 계획 (✅ 1저자 12-18 비준 · 시험 먼저 진행 중) · 등록 런 발사 없음.)

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| r3 도구 `scripts/coating_mpm_stage3b0_r3.py` (팔 9 · 판정기 · 영수증 · 감싸개 · 사전 측정식 · 묶음) · 실행기 · 블록 · 생성기 · 시험 (시험 먼저) | 등록 런 자체 (1저자 발사 승인 뒤) · 관문 값 · 판정 |
| 등록 §11 의 시험 요구 (§8 대응표) + 대조표 도구 단계 여섯 (`R3VA-P201` · `R3VA-P301` · `R3VA-P302` · `R3WC-P201` · `R3WA-P301` · `R3WA-P302` · §9) | 원장 상태 바꾸기 · 진행 기록 · CLAUDE.md (본 세션 몫) |
| 실행기 결함 `SELF-241` 고침 (`squeue` 오류 ↔ 큐에서 빠짐) · `SELF-239` (gzip 머리 시각 고정) · `SELF-240` (TECH 출력에 비교 수치 없음) | r2 HOLD 봉인 · 서버 재현 (발사 전 점검 몫) |
| 등록 이름 · 팔 ID 문자열 고정 (Q12) | 등록 문턱 · 식 · 팔 · 시드 · dt · 걸음 (한 글자도 안 바꿈) |

## 1. 팔 9 (등록 §4-1 그대로 · `--plan` 으로 다시 찍힌다)

| # | 팔 ID | c (grid) | seed | ν | dt (`float.hex` · C-0 영수증과 같음) | 걸음 | 역할 |
|---|---|---|---:|---|---|---:|---|
| R1 | `S3B0R3_C18_MU50_DT36_S404` | 18 (300) | 404 | 1/2 | `0x1.3a109b750f4b7p-12` (= C-0 D0) | 52,660 | C · L · 비영 |
| R2 | `S3B0R3_C24_MU50_DT24H_S404` | 24 (400) | 404 | 1/2 | `0x1.d718e92f96f13p-13` (= D6) | 70,213 | C · L · 비영 |
| R3 | `S3B0R3_C36_MU50_DT36H_S404` | 36 (600) | 404 | 1/2 | `0x1.3a109b750f4b7p-13` (= D7) | 105,319 | C · L · 비영 |
| R4 | `S3B0R3_C18_MU50_DT36H_S404` | 18 (300) | 404 | 1/4 | `0x1.3a109b750f4b7p-13` (= D1) | 105,319 | C (18c 시간쌍 고운 쪽) · L · 비영 |
| R5 | `S3B0R3_C24_MU50_DT24Q_S404` | 24 (400) | 404 | 1/4 | `0x1.d718e92f96f13p-14` (= D2) | 140,425 | C · L · 비영 |
| R6 | `S3B0R3_C36_MU50_DT36Q_S404` | 36 (600) | 404 | 1/4 | `0x1.3a109b750f4b7p-14` (= D3) | 210,635 | C · L · 비영 |
| R7 | `S3B0R3_C36_MU50_DT36H_S202` | 36 (600) | 202 | 1/2 | `0x1.3a109b750f4b7p-13` (= D7) | 105,319 | NEG · L · 비영 · 재생 대조 (r2 `S3B0R2_C36_MU50_DT36H_S202`) |
| R8 | `S3B0R3_C36_MU50_DT36H_S101` | 36 (600) | 101 | 1/2 | `0x1.3a109b750f4b7p-13` (= D7) | 105,319 | NEG · L · 비영 · 재생 대조 (C-0 `C0D_D7_C36_DT36H_S101` 의 PINCH · DWELL) |
| R9 | `S3B0R3_C48_MU50_DT48H_S404` | 48 (800) | 404 | 1/2 | `0x1.d718e92f96f13p-14` (= D4) | 140,425 | C-2 (P_bar_W 사다리 3) · L · 비영 |

- dt = `dt_cfl(c) × ν` (잠긴 3A) · 단계표 = r2 `build_stage3b_r2_phases(dt)` 네 단계 (PINCH · DWELL · RELEASE · HOLD_FREE) 그대로 · 걸음 9/9 = 등록 표 (`test_01` · `test_02`).  R7 의 단계 경계 PINCH 1–54,962 · DWELL 54,963–61,640 · RELEASE 61,641–91,964 · HOLD_FREE 91,965–105,319 · `T_tot` 15.772039774.  48c ν 1/4 (280,848 걸음) 은 팔이 아니다.
- 팔당 한도 = 128,700 s (35.75 h) — 잡 36 h 안에서 팔이 스스로 멈추고 `TIME_LIMIT` 영수증을 남긴다.  워커 9 · 큰 팔부터 (R9 → R6 → …).

## 2. 판정기 (등록 §6 · 코드 자리)

| 관문 | 내용 (정본 = 등록 §6) | 코드 |
|---|---|---|
| `G3B0-R3-L` | 동결 r2 `_verify_finite_gl` 조건 (단 `sum_pos_subproj != 0` 하나만 L-A 로 바꿈) + r2 영수증 검증기 꼴 + r3 단계표 검증.  **L-A (a)** 네 부분 합 유한 · ≥ 0 · 저장된 합 = ((se_se + st1) + blade) + st2 비트 같음 · 합 ≤ 1e-12 · max(max_w_b, 7 · U_REF = 3.166725394818511e-05).  **L-A (b)** 같은 호출 안 직접 비교의 위반 수 `n_viol_b == 0` (w > 1e-12 · max(\|W_b\|, E_scale)) — 비 (`ratio_max_b`) 는 기록만 | `la_a_check` · `la_b_violation` · `judge_la` |
| `G3B0-R3-NEG` | R7 · R8 꼬리 창 0 / (분리 + 이탈 = 7) · `eps == 0.0` · `per_disk_tail_am_jn_max` 모두 0 · 전원 이탈은 정상 완주 (0 / 0 / 7) | `classify_attempt` 의 NEG 절 |
| `G3B0-R3-C` | 비영 압착 (9 팔) · 시간쌍 r2 `_rel_pair_strict` (P_bar_W 24c R2 ↔ R5 · 36c R3 ↔ R6 / P_dwell 18c R1 ↔ R4 · 24c · 36c) · GC-1 r2 `_eval_gc1_scale_invariant` + 덧씌움 `ga ∧ (sat ∨ (ord ∧ R ≥ R_min))` (P_bar_W R2 → R3 → R9 · R_min 1.677 / P_dwell R1 → R2 → R3 · 0.843) · `ord_ok` 참의 R `null` = ∞ · 비유한 입력은 동결 함수 전에 TECH-팔 | `eval_time_pair` · `eval_ladder` · `gc1_overlay` · `c_rules_eval` |

- **TECH ↔ FAIL (§6-4)**: 먼저 가르기 = 실행 기록 (팔마다 영수증과 따로 · `run_record.json`) → 예외 · 정제 전 비유한 기록 (재귀 깊이 0) → 파생 결측 (PINCH 하중 비유한 → `P_bar_W*` · `I_pinch` · 빠진 집계 / DWELL → `P_dwell` / 걸음 비유한 → 합 · 양수 건 합계) → 관문.  같은 칸 같은 종류 두 번 (같은 비트 · 같은 자리) = 결정론적 FAIL · 아니면 다시 돈 판으로 판정 · 그 판도 TECH = `3B0_R3_TECH_HOLD` · 핀마다 시도 2 회 (환경 교체 포함 · 세 번째 없음).  예외 귀속: `MemoryError` (관측용 추가 호출 포함) → TECH-자원 · 잠긴 엔진 (동결 런타임 모듈) 안 · 걸음 도중 → TECH-팔 · 걸음 루프 뒤 후처리는 입력이 비유한에서 파생됐으면 TECH-팔, 유한하면 TECH-도구 · r3 코드 · 관측기 내부 (`ArithmeticError` 포함) → TECH-도구.  코드 = `classify_attempt` · `resolve_arm` · `attribute_exception` · `classify_exception` · `rerun_allowed` · `plan_env_change_rerun`.
- **출력**: 요약 `r3_summary.json` 은 먼저 지우고 원자적으로 다시 쓴다 (실패 경로에 PASS 요약이 남지 않게) · TECH 요약에는 비교 수치 · 가상 판정표 · 보고 칸이 없다 (`SELF-240` 꼴) · 보고만 칸 (§6-6) 과 가상 판정표 (§6-7 · S1–S10 · L1–L3) 는 판정 함수의 입력이 아니다 (`test_34` 가 보고 칸을 바꿔도 판정이 같음을 본다).

## 3. 감싸개 (동결 함수 읽기만)

| 감싸개 | 무엇을 | 대조표 항목 |
|---|---|---|
| `R3Observer` (날 투영) | 실제 투영 호출과 관측용 추가 호출 (`cm.grid_ke` 두 번) 을 따로 셈 · 단계별 호출 수 · 날 법선 충격량 양수 횟수 · 최댓값 (NaN 은 셈하지 않음) · 걸음별 L-A (b) 직접 비교 · 양수 건 기록 (걸음 순) · 정제 전 비유한 기록 · `MemoryError` 먼저 (TECH-자원) · 그 밖 관측기 내부 오류 (TECH-도구) | `R3WC-P201` · R3VC-P202 |
| `SanitizeRecorder` | 동결 `_sanitize_json` 의 맨 위 호출 (재귀 깊이 0) 에서만 트리를 한 번 돌아 nan · +inf · −inf 를 자리와 함께 기록 (자기 재귀로 세 번 세지 않음) | `R3VA-P301` |
| `PostLoopRecorder` | 걸음 루프 뒤 r2 후처리 함수에 들어간 입력의 비유한 여부 · 예외를 낸 함수 | R3VA-P101 |
| `LockCheckRecorder` | r2 잠금 검사 `_verify_locked_upstream_hashes` 의 원 예외 종류 · 자리 (L403 의 `RuntimeError` 는 원인을 잃는다) | `R3WA-P301` |
| `CoreTracker` | 잠긴 코어가 돌아왔는지 (걸음 루프 뒤 예외의 시점 판정) | §6-4 예외 귀속 |

## 4. 발사 전 사전 측정 (등록 §4-3 · 결과 전 고정)

- probe = 36c · 48c 를 따로 한 프로세스씩 · 시드 **s202** (s404 는 발사 전 MPM 0) [⚠ 정정 12-16 (Codex T111 · 원문은 그대로 둠) — 등록 본 런 · probe 의 s404 걸음은 0 이지만 공식 시험 `test_51` 이 s404 7 팔을 팔당 5 걸음 축소 단계로 적분했다 (시험 1 회당 합 35 걸음 · 결과 판정에 쓰지 않음 · 머리 '지위' 줄의 정정과 같음) · 발사용 사전 측정 시드 = s202 그대로] · ν = 1/2 dt · 날을 클러스터 꼭대기에서 · 관측기 포함 · 200 걸음 · 기계 열쇠 (CPU 모델 · 코어 수) 기록 · 폴더마다 한 번만 (좋은 값이 나올 때까지 다시 돌리지 않는다).
- 예측 (팔마다) = C-0 실측 걸음당 (같은 격자 · 같은 ν · 둘이면 큰 쪽: R1 = max(D0, D5) · R2 = D6 · R3 · R7 · R8 = D7 · R4 = D1 · R5 = D2 · R6 = D3 · R9 = D4) × (새 probe 걸음당 큰 값 ÷ C-0 probe 걸음당 · R9 는 48c `453.89964228030294` ms · 나머지 36c `251.55828224960715` ms) × r3 걸음.
- **발사 ⇔** 아홉 팔 모두 예측 × 1.5 ≤ 35.75 h ∧ rss48 + (워커 − 1) × rss36 ≤ 0.8 × 잡 메모리 ∧ probe 정상 (C-0 꼴 + 관측기 교차 검사 참 + 기계 열쇠).  판정은 이 식 하나로만 한다 (경계 근처 ms 를 반올림해 쓰지 않는다) · C-0 의 '48c = 비 × r2 36c 실측 최대' 식은 쓰지 않는다 (도구 파일에 그 상수가 없음을 `test_40` 이 본다).  못 넘으면 발사하지 않고 1저자 (R9 를 저절로 빼지 않는다).
- 결정 줄 (`.s3r3_probe_status`) 은 결과 파일 (`r3_probe.json`) 에서 규칙을 다시 계산해 같을 때만 쓰이고, `start` 가 그 둘이 같은지 다시 본다.

## 5. 실행 순서 (서버 이름 · 주소 없이 · 붙여 넣을 줄)

1. (리포) 코드 묶음: `python3 scripts/make_coating_stage3b0_r3_block.py --make-code-tgz r3_code.tgz` → 18 파일 (r3 드라이버 + C-0 의 동결 런타임 15 + C-0 드라이버 + s404 기하 기록 · 시험 파일은 싣지 않음) [⚠ v2 (12-16): **20 파일** = + 재생 기준 둘 (R7 ↔ r2 · R8 ↔ C-0 영수증 · R3T-P201) · §12] · 중립 소유자 · gzip 머리 시각 고정 (같은 파일이면 같은 바이트 · `SELF-239`).  블록 = `docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt` (첫 줄 `set +H` · md5 확인 뒤에만 실행기 설치 · 본문 `!` 0 · 탭 0 · CR 0).
2. (계산 서버) 코드 풀기: `mkdir -p ~/coating_r3_20261216/code && tar -xzf ~/r3_code.tgz -C ~/coating_r3_20261216/code`
3. (한 번) 그 파이썬에 `threadpoolctl` 이 있어야 한다 — `<venv_python> -m pip install --no-deps threadpoolctl==3.8.0` (환경 기록에만 쓰임 · 없으면 `ENV_KEY_INCOMPLETE:blas_core` 로 멈춤 · 12-23 서버에서 겪음).  설치 + 점검 (발사 안 함): `S3R3_PY=<venv_python> bash ~/r3_block.txt` → `CHECK_OK` (코드 핀 18/18 [⚠ v2: 20/20] · 드라이버 `--check` = `CHECK_R3_OK` · s404 기하 4/4 + 기록과 칸마다 엄격 상대식 1e-12 · 0 은 정확 일치).  [⚠ v2.8: 팔이 도는 동안 `code/` 폴더를 바꾸거나 새 블록을 붙이지 않는다 — 끝난 팔이 새 핀으로 적혀 TECH-도구가 된다]
4. 사전 측정: `S3R3_PY=<venv_python> bash ~/coating_r3_20261216/r3_run.sh probe` → `PROBE_DONE decision=LAUNCH_OK` 또는 `LAUNCH_BLOCKED` (그때는 발사하지 않고 1저자).  [⚠ v2: 결정 줄은 기록의 워커 · 잡 메모리 · 걸음이 이 폴더 값과 같을 때만 (R3T-P108)]
5. **두 창 구현 재확인 GO · r2 HOLD 봉인 · 1저자 발사 승인 뒤**: `S3R3_PY=<venv_python> bash ~/coating_r3_20261216/r3_run.sh start --confirm-first-author-go --confirm-dft-notified --confirm-r2-hold-sealed` (세 인자가 다 있어야 · 같은 폴더 두 번째 제출 거부 · [⚠ v2: 기록이 이 등록 · s202 · 200 걸음 · 워커 9 일 때만 · 사전 측정식을 이 발사의 잡 메모리로 다시 셈 · 잡 번호 = `;` 앞 숫자만 (R3T-P108 · P302)] · `--cpus-per-task=9` · `--time=36:00:00` · 팔당 `--limit-s 128700`).  [⚠ v2.8: 낸 잡이 끝났다고 회계가 말하고 **어느 팔도 시작하지 않았으면** 같은 명령으로 다시 낼 수 있다 (세 인자 다시)]
6. 지켜보기: `watch -n 30 'squeue -u "$USER"; bash ~/coating_r3_20261216/r3_run.sh status'` — `status` 는 관문 값을 찍지 않는다 (`arms_done=n/9` · 상태 · probe 결정만).  [⚠ v2.7: `status` 한 번 = 적힌 잡을 모두 다시 묻고 `job_accounting.txt` 를 통째로 바꾼다 (답이 없거나 실패하면 그 잡의 줄이 없어진다) · 바뀐 옛 글 = `job_accounting_history.txt` (읽지 않음)]
7. TECH-자원 다시 돌리기 (그 팔만 · 평가기가 허락할 때만 · 팔마다 한 번 [⚠ v2: 평가기 규칙 그대로 — 핀마다 두 번까지 · 다음 시도 = 폴더 최댓값 + 1 · 제출 전 코드 핀 · 큐 검사 (1 코어) · 드라이버 `--check` · 아홉 팔 환경 교체 = `rerun-env` · §12]): `S3R3_PY=<venv_python> bash ~/coating_r3_20261216/r3_run.sh rerun --arm <팔 ID> --confirm-first-author-go --confirm-dft-notified`  [⚠ v2.7: `rerun` · `rerun-env` 는 제출 전에 스스로 회계를 다시 묻는다 — 답이 없으면 거부 → 잠시 뒤 다시.  새 핀의 실행은 그 팔이 앞 핀에서 돈 소프트웨어 환경에서만]  [⚠ v2.8: 같은 명령이 **시작을 못 적은 팔의 첫 실행**도 낸다 (처음 낸 잡이 끝난 뒤) · 낸 잡이 끝났고 시도 폴더가 없으면 같은 명령으로 다시 낸다 (옛 표지 = `….over_<잡 번호>`)]
   - **제출이 끊겼을 때 (v2.9.1)**: 작업은 시작할 때 스스로 번호를 적으므로, 끊긴 뒤에도 계산된 것은 늘 되찾을 수 있다.  실행기가 `… release` 를 하라고 하면 `bash ~/coating_r3_20261216/r3_run.sh release` 한 줄 — 대기열이나 표지에 번호가 있으면 그것으로 정리하고, 없으면 (아무것도 계산하지 않은 제출이다) 같은 명령을 다시 낼 수 있게 한다.
8. 회수: `S3R3_PY=<venv_python> bash ~/coating_r3_20261216/r3_run.sh bundle` (완전 검증 · 실패 시 `bundle-partial`) → 요약 · 팔 영수증 · 실행 기록 · probe 결과 · 회계 줄 · `env_host.json` · `SHA256SUMS.txt`.  묶기 전 위생 검사 (그 기계의 호스트 이름 · 계정 · 홈 · 실행 폴더 + 리포 밖 금지 목록 `S3R3_DENYLIST_FILE`) 에 걸리면 거부.  [⚠ v2.7: 묶음에 시도마다 해시 파일이 함께 간다 · 손으로 옮길 때는 팔 폴더째 옮기고 `attempt_<n>.record_hashes.json` 을 빠뜨리지 않는다]  [⚠ v2.8: 요약이 없거나 다른 도구 판이 쓴 것이면 묶음이 기록에서 다시 쓴다 · 손으로는 `r3_run.sh summary` (서버의 실행 폴더에서만 · 회수해 넣은 원자료 폴더에서는 쓰지 않는다)]
9. (리포) 1저자가 올린 묶음을 원자료 폴더에 풀고 `python3 scripts/coating_mpm_stage3b0_r3.py --verify-out --out <폴더>` → `--evaluate-only --out <폴더>`.  [⚠ v2.7: 기록 JSON 을 편집기로 열어 저장하지 않는다 — 한 바이트만 바뀌어도 기록 훼손 (TECH-도구) 으로 읽는다]

## 6. 실행기 (C-0 판 + `SELF-241`)

| 원장 | 바뀐 것 |
|---|---|
| `SELF-241` | `status` 가 `squeue -j` 종료 코드 ≠ 0 이면 오류 문구 (`error: ` 뒤를 글자만 남겨) 와 회계 (`sacct -P` State · 파싱용 출력이라 `OUT_OF_MEMORY` 처럼 긴 상태가 10 칸에서 잘리지 않는다) 로 가른다: 회계가 있으면 `state=LEFT_QUEUE_ACCOUNTING_<STATE>` + 출력 폴더의 `job_accounting.txt` (`<잡 번호> <STATE>`) · 없으면 `state=SQUEUE_ERROR_RC_<rc>` · 종료 코드 0 인데 빈 줄이면 `FINISHED_OR_LEFT_QUEUE_NO_ACCOUNTING` |
| C3R2A-P202 꼴 | `S3R3_*` 변수만 읽는다 · 범용 `RUN_DIR` · `OUT_DIR` · `CODE_ROOT` · `PY_VENV` 와 C-0 의 `C0D_*` 가 셸에 있으면 '무시' 한 줄 · 생성기 lint 가 그런 변수 읽기를 막는다 |
| C3R2C-P203 꼴 | `check` · `status` 첫 줄 = `ACTIVE run_dir=… code_dir=… out_dir=…` · 단계 표지 `.s3r3_stage_marker` (등록 이름 한 줄) 가 정확히 맞아야 `check` 밖의 명령이 움직인다 · 표지 없는 비어 있지 않은 폴더 = 거부 |
| 새로 | `start` 세 확인 인자 (1저자 GO · DFT 쪽 알림 · r2 HOLD 봉인) · probe 결정 재현 대조 · `rerun --arm` (평가기 `--rerun-check` 가 허락할 때만 · 팔마다 한 번 · `--attempt 2`) [⚠ v2: 시도 번호 = 평가기가 준 값 (2–9) · 시도마다 한 번 · `rerun-env` 새로 · 회계는 rc 0 + 알려진 상태 한 줄일 때만 기록 · §12] |
| `R3V6C-P107` (v2.7) | `status` 가 회계를 회차마다 통째로 바꾼다 (모르는 낱말 · 실패 · RUNNING = 그 잡의 줄 없음) · 회차 파일 이름에 프로세스 번호 (겹친 두 `status` 가 섞이지 않음) · `rerun` · `rerun-env` 가 먼저 조회 · 허가를 준 회계 상태는 그 시도의 실행 기록에 남는다 (`earlier_job_states`) |
| `CA27-01` · `02` · `03` (v2.8) | 제출마다 그 명령이 받은 회계 답의 사본 (`rerun_….accounting.txt` · `rerun_env.accounting.txt`) 을 잡의 가드가 읽는다 · 끝난 잡이고 시도가 없으면 다시 제출 · `#SBATCH --no-requeue` · `summary` 명령 |

- 제출 전 검사 (C-0 꼴): `sinfo` · 같은 이름 잡 없음 · qos 사용 코어 + 요청 ≤ 60 · 요청 + 다른 웨이브 몫 20 ≤ 60 · 코드 핀 · 드라이버 `--check`.

## 7. 시험 (`scripts/test_coating_mpm_stage3b0_r3.py` · unittest · 52 개) [⚠ v2: 71 개 · §12-5 · v2.1: 79 개 · §13-3 · v2.2: 89 개 · §14-3 · v2.3: 95 개 · §15-3 · v2.7: 144 개 · `v27/notes.md` §7 · v2.8: 155 개 · `v28/notes.md` · v2.9: 164 개 · `v29/notes.md` §6 · v2.9.1: 178 개 · `v291/notes.md` · v2.9.2: 180 개 · `v292/notes.md`]

- **고치기 전 (시험 먼저 커밋 `7f5d20522`)**: 52 개 모두 실패 — 오류 51 (도구 모듈 없음 48 · 생성기 모듈 없음 2 · README 없음 1) · 실패 1 (실행기 없음 · bash 종료 코드 127).  모두 '그 파일이 아직 없다' 는 옳은 이유.
- **도구 뒤 (이 컨테이너 · Python 3.11.18 · NumPy 2.4.6)**: **52 / 52 통과** — 가벼운 51 (`S3R3_SKIP_HEAVY=1` · 약 75–85 s) + 무거운 `test_39` (18 · 24 · 36 · 48c × 200 걸음 감싸개 비트 같음 · 594.8 s).  지금 시험 파일을 도구 파일 (드라이버 · 생성기 · 실행기 · README) 없는 사본에 다시 돌려도 52 / 52 가 같은 이유로 실패한다 (오류 51 · 실패 1).
- **도구 뒤에 고친 시험 7 곳** (도구가 맞고 시험의 기대 · 합성 입력이 틀린 경우 · 시험 커밋 뒤에 고침 · 도구를 시험에 맞춰 바꾸지 않음):
  1. `test_14` 마지막 줄 — 일관된 맞바꿈 뒤 `judge_la` 출력 전체를 비교했는데, 그 안의 `measured_rows` 는 걸음별 기록이라 맞바꾼 w 를 그대로 싣는다 → L-A 판정 부분 (a · b.pass · n_viol_b) 만 비교.
  2. `test_07` 결합 순서 예 — `1e-16 + (1e-32 + 1e-32)` 와 `(1e-16 + 1e-32) + 1e-32` 는 같은 비트였다 (둘 다 2 ULP 올림) → 각 항이 반 ULP 아래이고 둘의 합이 반 ULP 위인 `2⁻⁷⁰ · (1, 1e-16, 1e-16)` 로 바꿈 (`0x1.0000000000001p-70` ↔ `0x1.0000000000000p-70`).
  3. `test_11` 예외 종류 — 격자 속도 NaN 은 잠긴 코어의 x 검사 (3B L1400 `ArithmeticError`) 보다 먼저 동결 재료 갱신 (`plastic_project` 의 `ValueError`) 에서 멈춘다 → 종류 대신 '잠긴 엔진 · 걸음 도중 · TECH-팔 · 두 번 = 결정론적 FAIL' 을 본다.
  4. `test_23` — 두 번째 실행을 attempt 1 영수증 + attempt 2 실행 기록으로 만들어 도구가 `RUN_RECORD_RECEIPT_CONTRADICTION` (TECH-도구) 을 옳게 냈다 → 같은 시도 번호로 만듦.
  5. `test_29` — 잠금 검사 대역 함수가 시험 파일 (리포 파일) 안에서 예외를 내서 '처음 만나는 리포 모듈' 이 시험 파일로 옳게 찍혔다 → 실제 라이브러리처럼 리포 밖 (`unittest.mock` 의 `side_effect`) 에서 내게 함.
  6. `test_33` 분모 0 예 — `P_bar_W = 0` 인데 `I_pinch` 와 PINCH 날 충격량 집계가 양수로 남아 동결 r2 영수증 관계 (`I_pinch_exceeds_blade_impulse_upper_bound`) 가 옳게 TECH-도구를 냈다 → 압착 0 영수증을 자기 일관되게 (`I_pinch = 0` · PINCH 양수 횟수 0 · 최댓값 0).
  7. `test_38` — 감싸지 않은 호출은 명목 dt (`0.5 · dt_cfl(12)`) 를, 연기 실행은 첫 단계 dt 를 넘겨 메아리 칸 (`dt_nominal` · `dt_eff`) 만 달랐다 → `run_smoke` 에 `dt_nominal` 인자를 더하고 (기본 = 첫 단계 dt · 등록 팔 경로 무관) 두 쪽에 같은 입력을 줌.
- **변이 시험** (`mutation/run_mutations.py` · 필요한 파일만 담은 임시 사본에서 새 검사 하나씩을 빼거나 무르게 하고 그 검사를 맡은 시험만 돌림 · 리포 파일은 안 건드림 · 드라이버 · 실행기 변이 뒤에는 사본의 생성기를 다시 돌려 핀을 맞춘다 — 실행기 시험이 낡은 핀이 아니라 그 변이 때문에 실패하게):
  - 1 회차 = 48 개 중 **잡힘 42 · 살아남음 6** (`mutation/mutation_results_round1_20261216.jsonl`).  살아남은 여섯 = 시험 구멍 (도구 결함 아님): M03 7 · U_REF 하한 (리포 r2 칸의 max_w_b 가 7 · U_REF 보다 커서 하한이 드러나지 않음) · M04 음수 부분 합 (같은 입력을 비트 대조가 먼저 잡음) · M31 R1 의 C-0 두 팔 가운데 큰 쪽 (예측값을 보지 않았음) · M39 등록 이름 (다른 층이 같이 잡음) · M40 KE 짝 플래그 부류 (등록 꼴 영수증으로 분류하지 않았음) · R02 r2 봉인 인자 (다른 가드가 먼저 막음).
  - 시험 보강 5 곳 (도구는 그대로): `test_07` (부분 합을 맞춘 음수 · max_w_b = 0 에서 하한 0.5 · 2 배) · `test_40` (R1 = D5) · `test_36` (등록 이름만 다른 영수증) · `test_24` (`False` + 유한 피연산자 = TECH-도구 · 비유한 피연산자 = TECH-팔) · `test_43` (다른 조건이 다 갖춰진 상태에서 세 확인 인자 하나씩 빼기 = 거부 · 제출 0).
  - 2 회차 = **48 / 48 잡힘** (`mutation/mutation_results_round2_20261216.jsonl`).
  - 3 회차 (아래 실행기 고침 뒤 · 변이 R09 를 더함) = **49 / 49 잡힘** (`mutation/mutation_results_round3_20261216.jsonl` · 최종).  다시 돌리기: `python3 docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py --dest <리포 밖 빈 임시 폴더>` (약 2–3 분 · 복사 목록에 제한 자료 폴더는 없다).
- **도구 커밋 (`ce10d3286`) 뒤 실행기 고침 1** (요청서 커밋): `status` 의 회계 읽기를 `sacct -P` (파싱용 출력) 로 — 기본 출력은 State 칸을 10 글자에서 잘라 `OUT_OF_MEMORY` 가 `OUT_OF_ME+` 가 되고, 그러면 평가기의 TECH-자원 회계 목록에 걸리지 않는다 [추론 · sacct 기본 칸 넓이 · 서버에서 확인 안 함].  `test_44` 의 가짜 `sacct` 를 실제처럼 (`-P` 가 없으면 10 글자에서 자름) 바꾸고 긴 상태 시험을 더했다 · 변이 R09 가 이 고침을 지킨다.  도구 (`scripts/coating_mpm_stage3b0_r3.py`) 는 바뀌지 않았다 (sha256 같음).
- **기존 코팅 회귀**: 바뀐 기존 파일 0 (새 파일만).  C-0 · r2 시험 43 개 = 38 통과 + 5 실패 — 다섯은 동결 r2 실행기 (`set -u` 아래 `$USER`) 가 `USER` 없는 이 컨테이너 셸에서 멈춘 것이고 (`USER: unbound variable`), 같은 다섯을 `USER=root` 로 다시 돌리면 5 / 5 통과.  r3 실행기는 `USER` 가 없으면 `id -un` 으로 읽는다.  코팅 시험 전체 (3A · 3B · pilot 둘 · 2B · 2C · r2 · C-0 · 104 개) 를 `USER=root` 로 = **102 통과 · 2 실패** — 둘 다 동결 3B 시험 (`test_IM01_…` · `test_T_3B3_…`) 의 해석 각 오차 문턱 1e-9 ° 를 이 컨테이너 (NumPy 2.4.6) 의 8.54e-07 ° 가 넘은 것이다 · 도구 파일을 뺀 사본에서도 같은 둘이 실패한다 · 3B 모듈 · 시험은 0 바이트 무변경 → r3 와 무관 (환경 차 [추정] · 원래 판 NumPy 1.26.4 에서는 확인 안 함 [미확인]).

## 8. 등록 §11 요구 ↔ 시험

| §11 요구 | 시험 |
|---|---|
| 팔 이름 · 걸음 9/9 · dt 비트 · 단계 경계 · 표지 · 노트 | `test_01` · `test_02` · `test_03` |
| 기하 s404 재현 (엄격 상대식 · 0 정확 · s303 무변경) | `test_04` |
| L-A 변이 — 측정 순증분 기준 (K = 2⁻¹⁸ 두 주입 같은 측정 · K = 0 갈림) · 직접 비교 (1 ULP 비 가장자리) · (a) 부분 합 · 결합 순서 · 비유한 = TECH-팔 · 주입이 커널 합과 관측 기록에 같게 보임 · 닿는 걸음 소산 아래 주입 = PASS (§8-9 사각 문서화) · SE–SE 주입 = (a) 만 FAIL · 한 걸음 NaN = TECH-팔 · 두 번 = FAIL | `test_05` – `test_11` |
| 교차 검사 10 + 호출 수 · 맞바꿈 (합계로 못 봄 · 줄 대조로 봄 · 일관 맞바꿈은 못 봄 = 한계) | `test_12` – `test_14` |
| TECH ↔ FAIL 대응표 · 부울 거짓 ↔ 형 오류 · nan / +inf / −inf / 정상 null / 키 없음 · 출처 없는 null · 같은 비트 두 번 · 한 걸음 `w_blade` NaN | `test_15` – `test_18` |
| 전원 이탈 (105,318 · 105,319 · 91,964) · 호출 수 부풀림 · 조기 중단 (PINCH 이탈 두 경로 · `TIME_LIMIT` · 일곱 뒤 `TIME_LIMIT` · 영수증 없는 강제 종료 · 실행 기록도 없음 · `DOMAIN_EXIT_RELEASE` · 훼손 + 이탈) | `test_19` · `test_20` |
| 예외 귀속 표 · 시도 한도 · 환경 교체 (같은 핀 횟수) · 다른 환경 같은 꼴 두 번 = 그 밖의 TECH | `test_21` · `test_22` |
| (v0.4) 걸음 루프 뒤 예외 네 갈래 (L593 · L594 · L611 · L612 · L215 · L347) · 유한 입력 = TECH-도구 · KE 짝 플래그 피연산자 · `math.fsum` 넘침 · 유한 이탈 + 같은 걸음 NaN · 추가 호출 `MemoryError` ↔ `ArithmeticError` · 실제 투영 오류 · 잠금 검사 원 예외 | `test_23` – `test_29` |
| (v0.4) PINCH 중 NaN 의 `P_bar_W` (−1.0 · 0.10000000000000005) · 파생 결측 범위 · NaN 충격량 집계 | `test_30` |
| (v0.4) 정제 전 기록 재귀 깊이 0 | `test_31` |
| GC-1 · `ord_ok` 참 ∧ R `null` · (1.01, 1, 1) · (1.03, 1, 1) · 사유만 출력 · 비유한 먼저 · x = 0.50 · 0.49 · 0.48 · 요청서 식 · §8-5 반례 | `test_32` |
| §5-0 s202 칸 재현 · 가상 판정표 (국소 · 전체 · S9 넷 · 분모 0 = 계산 불능) | `test_33` |
| 우선순위 · TECH 출력에 수치 없음 · 보고 칸이 판정에 새지 않음 · 요약 원자적 덮어쓰기 · 입력 거부 | `test_34` – `test_36` |
| 재생 대조 꼴 · 열쇠 기록 (모자라면 기록만) | `test_37` |
| 감싸개 있음 ↔ 없음 비트 같음 (12c + 18 · 24 · 36 · 48c × 200 걸음 · 네 단계 × 50) | `test_38` · `test_39` (무거움) |
| 사전 측정식 (C-0 칸 · probe 비 · 35.75 h × 1.5 · 메모리 · s202 · '358' 식 안 씀 · 경계 ms 탈락 · 기계 열쇠) | `test_40` · `test_45` |
| 블록 · 핀 · 코드 묶음 재현 · 실행기 (표지 · 범용 변수 · 시작 가드 · `SELF-241` · probe 한 번 · 묶음 · 다시 돌리기) | `test_41` – `test_47` |
| 위생 · 자기검사 플래그 없음 · 런타임 신원 없음 · 동결 자산 · `--run` 경로 · README | `test_48` – `test_52` |
| 기존 코팅 회귀 비회귀 | 기존 코팅 시험 파일을 따로 돌림 (§7) |

## 9. 대조표 도구 단계 항목 ↔ 자리

| 원장 ID | 자리 (코드 · 시험) |
|---|---|
| `R3VA-P201` | PINCH 하중 비유한이면 `P_bar_W*` (−1.0 이든 유한 양수든) · `I_pinch` · 빠진 집계를 파생 결측으로 (`classify_attempt` 의 파생 결측 집합 → `crosscheck(…, derived)` 가 그 칸만 비교하지 않음) · `test_30` |
| `R3WC-P201` | 파생 결측은 하중 입력의 비유한에서 직접 파생된 칸만 · 걸음 수와 유한한 독립 칸은 계속 대조 (1 ULP 편집 = TECH-도구) · NaN 충격량은 양수 횟수 · 최댓값을 갱신하지 않음 (`R3Observer.on_step`) · `test_30` |
| `R3VA-P301` | `SanitizeRecorder` (깊이 0 에서만 기록) · `test_31` |
| `R3VA-P302` | `gc1_overlay` 단위 시험은 동결 함수 출력 사전을 합성해 넣음 · `test_32` |
| `R3WA-P301` | `LockCheckRecorder` (원 예외 종류 · 첫 리포 모듈 · 줄 보존 · 되돌림) · `test_29` |
| `R3WA-P302` | 동결 r2 L626 `math.fsum` 넘침 = 유한 입력 → TECH-도구 (`test_25`) · `ord_ok` 거짓 GC-1 (1.01, 1, 1) · (1.03, 1, 1) (`test_32`) |

## 10. 한계 · 남은 것

1. 일관된 (K_after, w) 묶음 맞바꿈 (걸음 번호 유지) 은 줄 대조로도 안 잡힌다 (`test_14` 가 한계로 보인다 · R3VC-P203).
2. 닿는 걸음에서 소산보다 작은 주입은 L-A 가 못 본다 (§8-9 사각 · `test_09`).
3. KE 짝 플래그는 부울 하나라 유한성을 보증하지 못한다 — 정제 전 기록으로 가른다 (R3WC-P301).
4. 재생 대조 (R7 ↔ r2 · R8 ↔ C-0) 는 기록만이고 판정 입력이 아니다.  열쇠 (Python · NumPy · BLAS · 코어 · CPU 모델) 가 모자라면 기록만.
5. 서버 쪽 s404 기하 재현 · 사전 측정은 발사 전 점검 몫이다 (이 컨테이너 값 = 연기 시험).
6. 감싸개 비트 같음은 한 기계 · 200 걸음까지다 (등록 걸음 전체는 아님).

## 11. 파일

- 지문 (이 판 = v1 · ⚠ v2 지문 = §12-9): 도구 sha256 `561f5b621bec01edde64e018dee9e8c403d175804fabc40bbb19ba889cf560ab` · 생성기 `298fa65ab30b25e0…` · 실행기 sha256 `7153523f35591fa3…` · md5 `512f04d59e1923e3da0bd9e083f71df2` (블록의 md5 게이트) · 블록 sha256 `e1194d917aacef60…` · 코드 핀 18 (`python3 scripts/make_coating_stage3b0_r3_block.py --check` = `CHECK_OK`).
- 도구 `scripts/coating_mpm_stage3b0_r3.py` (`--plan` · `--check` · `--geom-check` · `--dry-bench` · `--read-probe` · `--run` · `--evaluate-only` · `--verify-out` · `--rerun-check` · `--env-change-check` · `--make-bundle` · `--hygiene-scan` · 자기검사 플래그 없음)
- 생성기 `scripts/make_coating_stage3b0_r3_block.py` (`--check` · `--make-code-tgz`)
- 실행기 `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` · 블록 `docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt`
- 시험 `scripts/test_coating_mpm_stage3b0_r3.py` — `python3 -m unittest scripts.test_coating_mpm_stage3b0_r3` (무거운 `test_39` 를 빼려면 `S3R3_SKIP_HEAVY=1`)
- 변이 시험 `docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py` · 결과 `mutation/mutation_results_round1_20261216.jsonl` · `mutation/mutation_results_round2_20261216.jsonl` · `mutation/mutation_results_round3_20261216.jsonl` (§7 · 최종 = 3 회차)

## 12. 도구 v2 (12-16 · 두 창 재확인 `COAT3B0R3-TOOL-RECHECK-1216` 처분 · 개발 자료 · 판정 아님)

> **근거**: 두 창 대조표 `docs/reviews/rebuttal_compare_coat3b0r3_tool_20261216.md` (묶음 ID `R3T-…`) · 고침 계획 `docs/reviews/coating_stage3b0_r3_tool_v2_plan_20261216.md` (§8 Q1–Q6 = 1저자 12-16 *"권고대로"*) · 시험 먼저 기록 `docs/reviews/coating_stage3b0_r3_run_20261216/v2/tests_first_red_20261216.md` · 두 창 증거 다시 돌리기 `docs/reviews/coating_stage3b0_r3_run_20261216/v2/evidence_rerun_20261216/README.md`.
> **커밋**: 시험 먼저 1 `aff3ce08d` (test_53–68 · test_51 둘로 · s404 지킴 · 고친 옛 시험 넷) → 시험 먼저 2 `8c52c88a8` (test_69 · test_70 = v2 가 더하는 검사 표면) → 도구 v2 `5e49b91a4` (드라이버 · 실행기 · 생성기 · 블록) → 변이 4 · 5 회차 + 시험 보강 둘 `dc7c6889d` → 이 절.
> **지위**: 등록 런 0 · 서버 접속 0 · 실제 제출 0 (가짜 Slurm 만) · 이 컨테이너 MPM = 연기 시험 (s202 · s101) 만 · **s404 적분 0** (§12-4).  위 §0–§11 은 v1 기록 — v2 에서 바뀐 줄에는 '⚠ v2' 표지.
> **바뀌지 않은 것**: 등록 문면 (sha256 `e75a0ef7…` · `test_50`) · 문턱 · 정의 · 팔 9 · 시드 (관문 s404 · probe s202) · dt 비트 · 걸음 · 판정 우선순위 · 이름 — `--plan` 출력이 v1 출력 (Codex `plan.log`) 과 **바이트 같음** · 등록 쪽 상수 58 개 (문턱 · 팔 · 걸음 · 사전 측정 · 재생 기준 · 표지 · 사유 코드 …) 가 v1 과 같은 식 (AST 대조) · 동결 자산 (잠긴 3A · 3B · pilot · r2 · C-0 드라이버 · C-0 · r2 실행 묶음 폴더 · 기하 기록 둘 · r2 · C-0 회수 원자료 · 등록) 의 v1 대비 차이 0 줄.

### 12-1 고친 것 ↔ 자리 ↔ 닫은 시험 (원장 항목마다)

| 원장 | 고친 것 | 자리 | 닫은 시험 |
|---|---|---|---|
| `R3T-P101` (+ 재개방 `R3WC-P201` · `R3VA-P201`) | 파생 면제를 원인의 창 · 단계 · 하위 경로로 좁힘 — DWELL 충격량 비유한은 후반 평균 창 (단계 걸음 > n_DWELL // 2) 안일 때만 P_dwell 파생 · r2 검증 코드 ↔ **하위 경로** 표 (`adhesion.enabled` · `blade_projection_diag.<단계>` · 원판 번호 …) · 표 밖 코드는 면제 없음 · 걸음 비유한은 자기 줄 · ±inf 인 자기 단계 합계 · 전체 합만 면제 (NaN 은 양수 합에 못 들어감) · 파생 하중 칸은 '있고 수' 또는 '기록이 받치는 null' 일 때만 | `classify_attempt` · `dwell_window_first_step` · `R2_CODE_TABLE` · `_map_r2_code` · `step_record_scope` · `row_problems` · `_load_value_ok` | test_53 (+ test_30 대조 그대로) |
| `R3T-P102` | 카운터 범위 검사 (정수 · 부울 아님 · 0 ≤ 값 · `n_viol_b` ≤ 실제 투영 호출 · 오류 수 ≤ 보조 + 실제 호출 + 2) · L-A (b) 상태 함수 하나를 분류기와 `judge_la` 가 같이 씀 · 줄 잘림은 상한에서만 · 보존 + 잘림 = 단계 양수 횟수 · 양수 단계는 최대 위치 필수 | `la_b_status` · `_counter` · `row_problems` | test_54 · test_70 |
| `R3T-P103` · `R3T-P205` | KE 프레임 읽기 · 보조 KE 호출 실패를 계수 (MemoryError = TECH-자원 · 그 밖 = 관측 내부 오류 = TECH-도구) · 보조 호출 실패를 걸음 · 단계 · 앞뒤 · 종류로 기록 (`extra_call_failures`) → 그 경우 관측 전체 합만 파생 · 기록 꼴 · 수 대조 · 0 걸음 확인된 조기 중단의 읽지 못한 e_scale = 파생 | `R3Observer._extra` · `_read_ke_from_core_frame` · `extra_failures_check` | test_55 · test_70 |
| `R3T-P104` | 후처리 예외 = **실패한 자리**의 입력이 비유한일 때만 파생 (r2 L347 원판 d · L215 / L187 / L204 의 `xy` · `jn` · L593 · 594 · 611 · 612 기존 규칙 그대로 · 표 밖 = 파생 아님) · 영수증의 저장된 파생 표지는 영수증의 기록으로 다시 셈한 값과 같아야 함 | `postloop_derived` · `attribute_exception` · `classify_attempt` | test_56 · test_58 (+ test_23 · test_25 그대로) |
| `R3T-P105` | 실행 기록 검사 (영수증 유무 무관): 칸 집합 · 스키마 · 표지 · 팔 · 시도 = 폴더 · 64 자리 핀 · 원인 ↔ 예외 · 열쇠 꼴 · 잡 번호 · 사유 · 영수증 ↔ 실행 기록 (팔 · 시도 · 핀 · 열쇠 · 예외 · 원인) · 영수증 핀 = 자기 파일 지문의 핀 · 영수증 열쇠 = 자기 환경 기록의 열쇠 | `run_record_problems` · `run_record_receipt_problems` · `_check_identity` · `pin_of_files` | test_57 · test_70 |
| `R3T-P106` | 반복 FAIL = 식별 칸이 모두 있고 (기록: 사유 · 자리 · 경로 · 종류 · 단계 · 걸음 / 예외: 종류 · 모듈 · 줄 · 시점 · 걸음 안이면 단계 · 걸음) 두 시도 열쇠가 **완전하고 같을** 때만 · 아니면 TECH-도구 (`REPEAT_EVIDENCE_INCOMPLETE`) · 영수증 없는 시도 = 실행 기록 예외가 식별 · 비유한 기록 꼴 검사 | `identity_complete` · `run_record_identity` · `nonfinite_record_ok` · `_resolve_pin_block` | test_58 · test_70 |
| `R3T-P107` | 묶음 단위 시도 · 핀 · 환경: 시도 번호 1…N 빈틈 없음 · 핀 알려짐 · 핀 블록 연속 (되돌아가기 없음) · 새 핀 = 영수증이 증명하는 옛 핀 블록이 TECH-도구로 닫힌 뒤에만 · 옛 FAIL 은 서 있음 · 판정 시도들의 소프트웨어 열쇠 (Python · NumPy · BLAS 이름 · 판) 하나 (한 팔만 다르면 그 팔 TECH-도구 · 단 FAIL 은 서 있음) · **아홉 팔 환경 교체 (Q5 최소)** = 아홉 팔 모두 시도 1 · 2 · 한 핀 · 시도 2 마다 같은 사유 · 새 완전 소프트웨어 열쇠 → 시도 2 로 판정 (첫 판 sha256 보존 · 첫 판 FAIL 은 서 있음) · `rerun_allowed` · `--run` · 실행기가 같은 규칙 (다음 시도 = 폴더 최댓값 + 1) | `resolve_arm` · `resolve_suite` · `env_change_plan` · `rerun_allowed` · `env_change_allowed_now` · `run_attempt_problems` · 실행기 `rerun` · `rerun-env` | test_59 · test_69 · test_70 |
| `R3T-P108` | `read_probe` = 이 등록 · s202 · 호출 값 (워커 · 걸음 · 메모리) 결속 · `--for-launch` = 200 걸음 · 워커 9 · 이 발사의 잡 메모리로 식을 다시 셈 · `rerun` = 코드 핀 + 큐 검사 (1 코어) + 드라이버 `--check` + 평가기 | `read_probe` · 실행기 `do_start` · `do_probe` · `do_rerun` | test_60 · test_70 |
| `R3T-P109` | 회계 = `sacct` 종료 코드 0 ∧ 줄 정확히 하나 ∧ 알려진 상태일 때만 기록 (아니면 `ACCOUNTING_QUERY_FAILED_RC_<rc>` · `ACCOUNTING_AMBIGUOUS_LINES_<n>` · `ACCOUNTING_UNKNOWN_STATE`) · 같은 잡의 다른 상태 줄 = `CONFLICT` (자원 상태 아님) | 실행기 `job_state` · `load_accounting` | test_61 · test_70 |
| `R3T-P110` · `R3T-P204` | `verify_summary` = 다시 낸 칸과 같고 **다른 칸 없음** · 정식 묶음 = 마지막 시도 영수증 + 실행 기록 · 앞 시도 실행 기록 · 스테이징 사본을 다시 평가해 같을 때만 묶음 · `--verify-out` = 마지막 핀 블록의 시도 + 미등록 폴더 = 오류 | `verify_summary` · `make_bundle` · `main --verify-out` | test_62 · test_67 · test_70 |
| `R3T-P111` | 시험만 (§12-4) | 시험 모듈 | test_63 · test_51 · test_51b |
| `R3T-P112` | `_FAIL_L_IF_FINITE` = 모든 칸이 **있고** 유한일 때만 FAIL L · 키 없음 = TECH-도구 | `classify_attempt` | test_64 |
| `R3T-P113` | 확인된 원인 (조기 이탈 · 결정론적 FAIL) 으로 비운 팔의 칸 = `NOT_COMPUTABLE` + 원인 · 관문 = 참 / 거짓 / 계산 불능 (`None`) · 사유 = 거짓인 관문만 · `details.L.gate_L` 거짓 · S7 계산 불능 | `NotComputable` · `evaluate_r3` · `c_rules_eval` · `hypothetical_table` | test_65 |
| `R3T-P201` | 코드 묶음에 재생 기준 둘 (핀 18 → 20) — 배포본과 리포가 같은 재생 기록 | 생성기 `_code_pins` | test_67 |
| `R3T-P202` | 시험 · 변이 (§12-6) | — | test_68 · 변이 4 · 5 회차 |
| `R3T-P203` | '잠긴 코어' = 동결 런타임 15 (§12-3) · 도구에 목록을 글로 적고 `--check` 가 C-0 핀의 파이썬 파일과 대조 | `LOCKED_CORE_FILES` · `cmd_check` | test_66 · test_70 |
| `R3T-P301` | 시험의 `extractall(filter="data")` | 시험 | test_42 |
| `R3T-P302` | 실행기 → 드라이버 호출 모두 `-I` · `--parsable` 답의 `;` 앞 숫자만 잡 번호 (숫자 아니면 거부) · 생성기 lint 가 `-I` 없는 호출 거부 | 실행기 · 생성기 `lint` | test_60 · test_70 |

- 지난 항목: agy 닫힘 셋 (`R3VA-P301` 정제 기록 깊이 0 · `R3WA-P301` 잠금 검사 원인 보존 · `R3WA-P302` 동결 L626 `fsum` 넘침 = TECH-도구) 은 v2 에서 코드 자리가 바뀌지 않았고 그 시험 (test_31 · test_29 · test_25) 이 그대로 통과 — 닫기는 Codex 재확인 몫 (계획 §8 Q6).

### 12-2 판정 경로가 바뀌는 곳 (v1 → v2 · 계획 §6 표의 실현)

| 경우 | v1 | v2 |
|---|---|---|
| DWELL 평균 창 밖 NaN + P_dwell 편집 · 한 단계 NaN + 다른 단계 합 편집 · PINCH NaN + 하중 칸 없음 / 문자열 / 부울 · 다른 하위 경로 훼손 | TECH_ARM (반복 = FAIL) | TECH_TOOL |
| `n_viol_b` < 0 · > 호출 수 · 오류 계수 < 0 · 잘림 수 불가능 · 최대 위치 null | OK · FAIL · TECH_RESOURCE | TECH_TOOL |
| 필수 키 없음 (`min_j_bn` · `min_am_jn_node*`) | FAIL (HOLD) | TECH_TOOL |
| KE 프레임 읽기 MemoryError / 그 밖 | OK | TECH_RESOURCE / TECH_TOOL |
| 보조 KE MemoryError (양수 걸음) · 0 걸음 조기 중단 | TECH_TOOL | TECH_RESOURCE (한 번 다시) |
| 후처리 예외: 유한 원인 + 다른 원판 비유한 | TECH_ARM | TECH_TOOL |
| 실행 기록 신원 · 표지 · 열쇠 · 원인 · 핀 모순 | OK · TECH_RESOURCE | TECH_TOOL |
| 증거가 빠진 반복 | FAIL (HOLD) | TECH_TOOL |
| 영수증 없는 완전한 같은 코어 예외 두 번 | TECH_ARM (TECH_HOLD) | FAIL (HOLD) |
| 한 팔만 소프트웨어 환경 교체 · 시도 2 단독 · 시도 3 · 기록 없는 시도 1 + 시도 2 | PASS | TECH_TOOL |
| 옛 핀 FAIL 뒤 새 핀 OK | PASS | FAIL |
| 승인된 아홉 팔 환경 교체 | TECH (8 팔 `RERUN_WITHOUT_TECH`) | 시도 2 로 판정 (첫 판 sha256 보존) |
| 조기 이탈 · 결정론적 L FAIL 팔이 있는 묶음 | 사유에 `GATE_FAIL_NEG` · `GATE_FAIL_C` 추가 · C 칸 `MISSING` / `TECH_TOOL` | 사유 = `GATE_FAIL_L` 만 · NEG · C = 계산 불능 · 칸 = `NOT_COMPUTABLE` + 원인 |
| 시작 조건 ≠ probe 기록 (메모리 · 워커 · 걸음 · 시드 · 등록명) | 제출 | 거부 · 제출 0 |
| 회계 조회 실패 + 부분 출력 · 모호한 답 · 모순 줄 | TECH_RESOURCE · 재시도 제출 | 기록 안 함 · TECH_TOOL · 거부 |
| 미등록 폴더 · TECH 요약 + 비교 칸 | 묶음 verified · 복원 뒤 PASS · 칸 보존 | 묶음 거부 · 검증 거짓 |
| OOM 무영수증 시도 1 + 시도 2 OK 묶음 | 정식 묶음 거부 | 정식 묶음 (복원 뒤 PASS) |
| 배포본 ↔ 리포 재생 기록 | 리포 검증 rc 2 | 같은 답 |
| (v2 가 더한 것) 핀이 엇갈린 블록 · 영수증이 증명 못 하는 옛 핀 · OK 뒤 새 핀 · 다른 소프트웨어 환경의 단독 FAIL · 첫 판 FAIL 뒤 환경 교체 | (규칙 없음) | TECH_TOOL · TECH_TOOL · TECH_TOOL · FAIL 유지 · FAIL 유지 |

### 12-3 '잠긴 코어' = 동결 런타임 15 (1저자 Q4)

등록이 적은 넷 (`scripts/coating_mpm_stage3a.py` · `scripts/coating_mpm_stage3b.py` · `scripts/coating_mpm_impact_pilot.py` · `scripts/coating_mpm_stage3b_r2.py`) + 그 넷이 부르는 동결 모듈 열하나 (`scripts/coating_mpm_cluster_pilot.py` · `scripts/coating_mpm_cluster_stage2b.py` · `scripts/coating_mpm_cluster_stage2c.py` · `scripts/suyoung_u6_first_dev.py` · `scripts/dem_suyoung_sf2d_dev.py` · `scripts/suyoung_multicontact_dev.py` · `scripts/suyoung_u6b_dev.py` · `docs/reviews/suyoung_next_registrations_20261125/driver/driver.py` · `docs/reviews/suyoung_floor_contact_20261123/material_floor.py` · `docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py` · `docs/reviews/suyoung_u6b_setting2_20261123/setting2_u6b.py`).  걸음 도중 이 15 개 안에서 난 예외 = TECH-팔 (예: 동결 재료 갱신의 `ValueError` = `scripts/dem_suyoung_sf2d_dev.py` · test_11).  도구 상수 = 이 목록 (글로) · 시험 = 도구와 독립인 같은 목록 (test_66) · `--check` = C-0 핀의 파이썬 파일과 같음 (다르면 `locked_core_list`).

### 12-4 s404 적분 0 (1저자 Q1)

- ⛔ **12-22 어김 (`CA27-13`)**: v2.7 의 증거 스크립트 `v27/evidence/scripts/honest_sets.py` 가 s404 를 12c · 140 걸음 (등록 칸 아님) 으로 적어도 여덟 번 적분하고 하중 값 하나를 커밋했다 → 시드를 s101 로 바꿈 · 정정 = `v27/notes.md` §7 · 도구 쪽 막이 = ✅ v2.8 (`run_smoke` 가 s404 를 거절 · test_154) · 등록 본 런 · probe 의 s404 걸음은 그대로 0.  관문 시드 = **s404 그대로** (✅ 1저자 12-22 *"모두 권고대로"* · 미리 본 값 = 등록에 없는 12c 짧은 시험 하나).
- 등록 '발사 전 s404 MPM 0 걸음' = 등록 본 런 · probe 기준 (등록 문면은 안 고침).  **v2 부터 어떤 시험도 s404 를 적분하지 않는다**: test_51 = 아홉 등록 ID 의 `--run` 배선을 동결 코어 대역 (`_fake_core_factory`) · 워커 1 로 (MPM 0 걸음) · test_51b = 대조 시드 R7 (s202) · R8 (s101) 만 실제 짧은 적분 (5 걸음씩) · test_63 = 모듈 지킴 (`setUpModule` — `run_r3_arm` · `run_smoke` 앞에서 시드 404 ∧ 진짜 코어면 즉시 실패) + 정적 검사 (다른 시험에 `seed=404` 호출 없음).
- v2 작업의 모든 실행 (시험 먼저 적색 둘 · 가벼운 · 무거운 · 변이 4 · 5 회차 · 두 창 증거 다시 돌리기) 도 s404 적분 0 — 적색 실행에서 `--run` 을 부르는 하위 시험은 대역 코어 + 워커 1 · 고치기 전 test_51 은 돌리지 않았다.  지난 이력 (v1 test_51 회당 s404 7 팔 × 5 걸음 · 적어도 12 회) 은 대조표 §2-3 그대로 (0 으로 만들지 않음).

### 12-5 시험 · 회귀 (이 컨테이너 · Python 3.11.18 · NumPy 2.4.6 · 수치 스레드 1)

- 가벼운 **71 개 = 70 통과 + 무거운 test_39 건너뜀** (`S3R3_SKIP_HEAVY=1` · 약 76–105 s) · 무거운 test_39 (18 · 24 · 36 · 48c × 200 걸음 감싸개 비트 같음 · s202) **통과 312.8 s** · 동결 r2 회귀 `USER=root python3 -m unittest scripts.test_coating_mpm_stage3b_r2` **11 / 11 (210 s)**.
- 시험 먼저 적색 (v1 도구): 1 차 = 67 돌림 · 실패 함수 13 (하위 76) · 2 차 = 2 돌림 · 하위 27 (실패 26 + 오류 1) — 모두 옳은 이유 (기록 파일).
- 바꾼 옛 시험 (1 차 시험 먼저 커밋 · v1 에서도 통과): test_11 (측정된 예외 종류 · 첫 모듈 고정 + 독립 목록 대조) · test_22 (합성 시도에 완전한 식별 · 열쇠 — 반복 FAIL 증거 요건 · 기대값 그대로) · test_42 (`filter="data"`) · test_51 → test_51 + test_51b.  2 차 커밋 안: test_70 실행기 하위 둘을 하위마다 새 폴더로.  변이 4 회차 뒤 보강 (`dc7c6889d` · 도구 무변경): test_60 (실행기 핀만 보는 변조 = 실린 재생 기준) · test_70 (TECH-도구로 닫힌 핀으로 되돌아가기).
- 도구 `--plan` = v1 출력과 바이트 같음 · `--check` = `CHECK_R3_OK` (새 정보 칸 `env_key_complete` · `locked_core_files` 15) · 생성기 `--check` = `CHECK_OK` 핀 20.

### 12-6 변이 (`mutation/run_mutations.py` · 4 · 5 회차)

- 목록 128 = 옛 49 (v2 글로 옮긴 M09 · M19 · M21 · M23 · R01 · R04 · R09) + Codex S9 + agy N01–N07 (v2 글) + R3T 항목별 V01–V42 + v2 검사별 W01–W29.  한 변이 = 한 파일 안 여러 바꿈 가능 · 생성기도 변이 대상 · 나열한 시험은 s404 를 적분하지 않는다 (`--run` 지킴은 대역 코어 시험으로만 본다).
- 4 회차 (`mutation/mutation_results_round4_20261216.jsonl`) = **125 / 128** · 살아남음 N07 · V06 · W19 — 셋 다 두 번째 층이 같은 입력을 잡아 시험이 그 검사 하나를 가르지 못한 것 (도구 결함 아님) → 시험 보강 둘 + V06 = 두 층을 함께 끄는 변이.
- 5 회차 (`mutation/mutation_results_round5_20261216.jsonl` · 최종) = **128 / 128 잡힘** · 적용 안 됨 0 · 약 5 분.

### 12-7 두 창 증거 다시 돌리기 (요약 — 줄마다 표 = `v2/evidence_rerun_20261216/README.md`)

- Codex 프로브 13 + mutant: 결함을 보이던 줄은 모두 기대 부류 · 판정으로 바뀌었고 대조 · 정상 줄은 바이트 같음 (`restore` · `controls` · `smoke` 전부 같음 · `edges` 26/28 · `observer` 17/21 · `phase` 7/9 · `derive_probe` 3/6 · `resolve_probe` 6/21 · `gates` 12/21 · `q5_runner` 3/9 · `q5_bundle` 1/2 · `q5_relay` 3/7 같음).  rc 1 셋 = 고친 동작 때문 — `gates` (거부된 묶음의 없는 압축 파일을 엶) · `trace51` (v2 test_51 은 워커 풀을 안 거침 · 적분 0) · `mutant` (S9 변이가 이제 잡힘).
- agy 스크립트: 그대로면 P1-01 묶음이 기대대로 TECH_HOLD 라 관문 칸이 없어 `KeyError` → 리포 밖 사본에서 출력 안전만 고쳐 (입력 · 논리 0 줄) 끝까지: 61 줄 중 같은 32 · 바뀐 29 (지문 셋 · P1 열아홉 · P2 다섯 · v1 글 변이 둘 = 적용 안 됨).

### 12-8 남긴 것 · 한계 · [미확인]

1. **환경 열쇠 완전성은 시도마다 요구하지 않는다** (계획 §2 E 의 '열쇠 완전' 문장보다 좁게 구현) — 열쇠 꼴 (여섯 칸) 만 시도마다 보고, 완전성은 반복 FAIL · 환경 교체에서만 요구한다.  이유: 불완전한 열쇠는 등록이 이미 적은 기록 상태 (재생 = 기록만) 이고, 시도마다 요구하면 BLAS 코어를 못 읽는 서버에서 아홉 팔이 모두 TECH-도구가 된다.  C-0 서버 영수증의 환경 기록에는 BLAS 코어 · CPU 모델 칸 자체가 없다 (그 도구가 기록하지 않음 [원자료 대조]) → r3 서버에서 열쇠가 완전한지는 **[미확인]** · 발사 전 `--check` 의 `env_key_complete` 로 본다 · 불완전하면 같은 비트 두 번도 FAIL 이 아니라 TECH-도구 (`REPEAT_EVIDENCE_INCOMPLETE`).
2. 새 핀은 그 팔의 옛 핀 블록이 **영수증이 증명하는** TECH-도구로 닫힌 뒤에만 — 다른 팔의 같은 핀 재시도 (TECH-자원 · TECH-팔) 는 도구를 고쳐 새 핀을 배포하기 **전에** 마쳐야 한다 (아니면 그 팔 `NEW_PIN_WITHOUT_TECH_TOOL`).  영수증 없는 옛 핀 시도 (예: 회계로만 확인된 종료) 로는 새 핀을 열 수 없다 (`OLDER_PIN_NOT_VERIFIED` · 보수 쪽).
3. 환경 교체에서 첫 판 FAIL · 다른 소프트웨어 환경의 단독 FAIL 은 서 있다 — 등록 '결과를 덮지 않음' 의 보수 읽기 [추론] · Q5 문면 '새 판으로 판정' 보다 좁다 (판정을 PASS 쪽으로 옮기지 않는 방향만).  환경 교체 꼴은 아홉 팔 모두 시도 1 · 2 일 때만 (재시도 뒤 교체는 TECH-도구 · 보수).  승인 자체는 실행기 확인 인자 꼴 (`--confirm-env-change`) 이고 코드는 승인을 못 본다.
4. 한 팔 소프트웨어 열쇠 다름은 묶음 단위 규칙 (`resolve_suite`) — `resolve_arm` 혼자는 보지 않는다 (Codex `resolve_probe` 19 줄의 첫 칸 = OK · 판정 = TECH_HOLD).  같은 소프트웨어 + 다른 CPU (노드 차이) 는 허용.
5. 후처리 예외 귀속 표 = 동결 r2 의 고정 문장 꼴뿐 (표 밖 = TECH-도구) · `'invalid lc_theta_total or w_ad'` 는 두 칸 중 하나가 비유한이면 파생으로 읽는다 (짝 칸의 유한 무효는 못 가름 · 등록 w_ad = 0).
6. 두 층이 겹치는 곳 (변이 4 회차가 드러냄): 실행기 `rerun` 의 드라이버 `--check` 는 코드 핀 검사와 대부분 겹친다 (핀만 보는 변조 = 실린 재생 기준) · 조기 이탈 팔의 분류기 `gates.L` 거짓은 묶음 판정의 실패 사유와 겹친다 (그 줄만의 변이 없음) · 음수 오류 계수는 카운터 검사와 보조 호출 기록 검사가 둘 다 잡는다.
7. NaN 걸음이 자기 단계 합계를 면제하지 않는 것 (±inf 만 면제) 은 계획 문장 ('비유한 걸음이 난 단계') 보다 엄격하다 — NaN 은 `w > 0` 이 거짓이라 양수 합 · 횟수에 들어가지 않는다 (관측기 · 커널 같은 식).
8. v1 한계 (§10 1–6) 그대로 · 실행기 `rerun-env` 는 가짜 Slurm 으로만 시험.
9. **남은 것 (본 세션 몫)**: 내부 사전 공격 (독립 조수 · diff 만) → Codex 한 창 재확인 (계획 §7) → GO 뒤 r2 HOLD 봉인 확인 · 발사 전 점검 (서버 s404 기하 재현 · 사전 측정 · `env_key_complete`) → 1저자 발사 승인.

### 12-9 지문 (v2) [⚠ v2.1 = §13-8 · v2.2 = §14-7 · v2.3 = §15-7]

- 도구 `scripts/coating_mpm_stage3b0_r3.py` sha256 `839367a18b3ea136cb7c440ad3766c38511a29b0074d883672712b05546c8268` (영수증 스키마 `coating_stage3b0_r3_arm_receipt_v2` · 요약 `coating_stage3b0_r3_summary_v2` · 실행 기록 · probe 스키마 그대로) · 생성기 `0899f7bcb2d55c10ec965d4200e44d9a90f2998ba8950499bfc16031ebb955fe` · 실행기 sha256 `9839c217c96053a15ec2f3b2261b6d56c14afb3cf376c18fd99b666aca389b1f` · md5 `72a75c3baffb37a88a51cf2bb9ef7912` (블록의 md5 게이트) · 블록 sha256 `f0b7eb98d9ef37cbd12caee031f5e8266c5f945eb00e508ddff52b81c4bfdab4` · 코드 핀 20.
- 시험 `scripts/test_coating_mpm_stage3b0_r3.py` sha256 `963f10ff8890195aaa90f2671c14a42e83ef7c96e5659b63df0a40166b6b25e4` (71 개) · 변이 하네스 `ab94e8e7aab8b65f3cb21f6c18c3deb68e83a4cf8a44c3ea5a8d924850a3b821`.
- 실행기 명령: `check` · `probe` · `start` · `status` · `rerun` · **`rerun-env --reason <한 단어> --confirm-first-author-go --confirm-dft-notified --confirm-env-change`** (새로 · 폴더당 한 번 · 평가기 `--env-change-check` 가 허락할 때만) · `bundle` · `bundle-partial`.  도구 CLI 새 인자: `--read-probe … --workers --slurm-mem-gb --dry-bench-steps --for-launch`.

## 13. 도구 v2.1 (12-17 · 독립 사전 공격 `R3PA-…` 처분 · 개발 자료 · 판정 아님)

> **근거**: 독립 사전 공격 `docs/reviews/coating_stage3b0_r3_v2_preattack_20261217/REPORT.md` (Codex 아님 · P1 1 · P2 2 · P3 6 · 원장 `R3PA-P101` … `R3PA-P306`) · 1저자 12-17 처분 (권고대로) = v2.1 에서 `R3PA-P101` · `P201` · `P202` · `P301` · `P303` · `P306` 을 고치고 `P302` · `P304` · `P305` 는 고치지 않는다 (§13-6) · 시험 먼저 기록 `docs/reviews/coating_stage3b0_r3_run_20261216/v21/tests_first_red_20261217.md` · 사전 공격 반례 다시 돌리기 `docs/reviews/coating_stage3b0_r3_run_20261216/v21/preattack_rerun/` (출력 `out/`).
> **커밋 (제목 · 차례대로)**: ① "Coating r3 tool v2.1 tests first: pre-attack P101 / P201 / P202 / P301 / P303 / P306 (red on v2)" (test_71–78 + 옛 시험 세 곳) → ② "Coating r3 tool v2.1: record-receipt check, on_step MemoryError place, rerun environment, line ends, row ints, repeated --arms" (드라이버 · 실행기 핀 줄 · 블록) → ③ "Coating r3 tool v2.1 tests: on_step lost-row bounds and internal-error place (red on the implementation commit)" (test_74 하위 6) → ④ "Coating r3 tool v2.1: bound the on_step lost-row exemption (count and maximum position per phase)" (드라이버 · 실행기 핀 줄 · 블록) → ⑤ "Coating r3 tool v2.1 tests: two inputs only the older checks see (mutation round 6 survivors V04, V21) + round 6 results" (test_53 · test_59 하위 하나씩 + 변이 6 회차 결과 · 도구 무변경 · §13-5) → 이 절 (기록).  요청은 셋 (시험 먼저 → 구현 → 기록) 이었고 ③ · ④ · ⑤ 는 변이 확인이 드러낸 시험 공백 · 넓은 면제를 시험 먼저로 닫은 것 (v2 의 '변이 + 시험 보강' 커밋과 같은 꼴).
> **지위**: 등록 런 0 · 서버 접속 0 · 실제 제출 0 (가짜 Slurm 만) · 이 컨테이너 MPM = 기존 시험의 연기 (s202 · s101) 만 · **s404 적분 0** (새 시험 여덟도 적분 0 — `--run` 을 부르는 하위는 워커를 대역으로 바꿈).  §0–§12 본문은 v1 · v2 기록 그대로 (머리 두 곳 — §7 시험 수 · §12-9 지문 — 에 §13 가리킴만 더함).
> **바뀌지 않은 것**: 등록 문면 (sha256 `e75a0ef7…` · `test_50`) · 문턱 · 정의 · 팔 9 · 시드 (관문 s404 · probe s202) · dt 비트 · 걸음 · 판정 이름 · 우선순위 — `--plan` 출력이 v2 출력과 **바이트 같음** (3,067 B) · 도구의 모듈 상수 (AST 대조) v2 118 개 중 113 개가 같은 식이고 바뀐 다섯 = 끝 정규식 (`ATTEMPT_DIR_RE` · `_HEX64_RE` · `_JOB_ID_RE` · `_REASON_RE` · `_SITE_RE` · P301) · 더한 하나 = `STEP_RECORD_FIELDS` (P101) · 영수증 · 요약 · 실행 기록 · probe 스키마 이름 그대로 · 생성기 무변경 · 동결 자산 (잠긴 코어 15 · r2 · C-0 · 3A · 3B 드라이버 · r2 · C-0 실행기와 블록 · 기하 기록 · `docs/data/` · 등록) 의 v2 대비 차이 0 줄 · 실행기는 드라이버 핀 한 줄만 (생성기가 다시 씀).

### 13-1 고친 것 ↔ 등록 근거 ↔ 자리 ↔ 닫은 시험

등록 근거의 줄 번호 = 등록 v0.4 `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` §6-4 (L336 대응표 머리 · L341 TECH-팔 · L342 TECH-도구 · L343 TECH-자원 · L346–L350 먼저 가르기 1–5 · L351 예외 귀속 · L353 정제 전 기록 · L357 시도 한도 · L363 열람 경계).

| 원장 | 고친 것 | 등록 근거 | 자리 | 닫은 시험 |
|---|---|---|---|---|
| `R3PA-P101` (P1) | **정제 전 기록 ↔ 영수증 대조** — 걸음 기록: 칸 = 읽는 자리 여섯 (`K_before` · `K_after` · `j_bn` · `j_bt` · `W_b` · `w_blade`) · 단계 = 단계표 이름 · 단계 걸음 ∈ [1, 단계 길이] · 걸음 = 단계 시작 + 단계 걸음 − 1 · 걸음 ≤ 실제 투영 호출 · PINCH `j_bn` 기록이면 관측 `I_pinch` = null · DWELL 평균 창 안 `j_bn` 기록 (관측기 오류 0) 이면 관측 `P_dwell` = null / `core_return` · `r2_return` 기록 = 저장 팔 결과의 null 잎 / `observer` 기록 = 저장 관측 보고의 null 잎 / 그 밖 사이트 = 팔의 두 반환 자리 밖.  어긋나면 `NONFINITE_RECORD_CONTRADICTS_RECEIPT:<코드>` = TECH-도구 (TECH-팔 증거 아님 · 두 번이어도 FAIL 아님) | L336 "표에 없는 사유 = TECH-도구" · L342 "정제 전 기록이 없는 `null` 칸 (… 출처 불명)" · "FAIL 로 바꾸지 않는다" · L350 "독립 기록 훼손 (… 실행 기록과 영수증의 모순 · 원인으로 설명되지 않는 결측) … TECH-도구로 가장 앞선다" · L353 읽는 자리 여섯 · L341 "반환 영수증에서는 동결 정제기가 이미 `null` 로 바꿔 있다" | `STEP_RECORD_FIELDS` · `_null_leaves` · `record_receipt_problems` · `classify_attempt` | test_71 · test_72 · test_73 |
| `R3PA-P201` (P2) | **관측기 `on_step` 실패도 자리 기록** (`extra_call_failures` 에 `which = "on_step"` · 걸음 · 단계 · 단계 걸음 · 종류) — `MemoryError` = TECH-자원 (같은 핀 한 번 다시) · 그 밖 예외 = 관측 내부 오류 (TECH-도구).  그 걸음이 잃은 줄만 파생 (§13-4 경계): 단계마다 잃은 수만큼 줄 수 하한을 내리고 (단계 양수 횟수 − 잃은 수 ≤ 줄 ≤ 단계 양수 횟수 · 상한 도달 뒤 = 보존 + 버림 ∈ [전체 − 잃은 수, 전체]) · 그 단계 합 · 전체 합은 대조하지 않고 · 최대 위치는 그 단계 양수 걸음이 모두 잃은 줄일 때만 비어도 된다 | L343 "`MemoryError` 포함 — 어디서 났든" · L351 "`MemoryError` = 어디서 났든 TECH-자원" · L348 (먼저 가르기 3) 원인에서 생긴 결측엔 대조를 대지 않음 + "원인이 낸 기록이 아닌 대조 (관측 호출 수 == s_last · 단계별 호출 수 · 유한한 합의 비트) 는 그대로 댄다" · L342 "관측기 내부 오류 > 0" = TECH-도구 | `R3Observer.wrap` · `extra_failures_check` · `receipt_row_problems` · `row_problems(lost_by_phase=…)` | test_74 (하위 10) |
| `R3PA-P202` (P2) | **다시 돌린 판의 환경 = 첫 판 환경** — 같은 핀의 둘째 판 소프트웨어 열쇠 (Python · NumPy · BLAS 이름 · 판) ≠ 첫 판이고 유효한 아홉 팔 환경 교체 계획이 없으면 TECH-도구 (`RERUN_ENV_DIFFERS`) · 그 판이 FAIL 이면 FAIL 은 서 있고 팔 결과에 `rerun_env_note = RERUN_ENV_DIFFERS_FAIL_STANDS` · 다시 돌리기 허락 (`rerun_allowed` · `--rerun-check` · `--run` 의 `run_attempt_problems`) = 지금 환경 ≠ 첫 판 환경이면 일 전에 거부 (`RERUN_ENV_DIFFERS` · 한 줄 힌트 `--env-change-check` · 폴더 0 · 워커 0) | L341 "그 팔만 같은 입력 · 같은 환경으로 **한 번** 다시" · L363 "환경을 바꿔 아홉 팔을 다시 돌리는 것은 같은 환경으로 다시 돌릴 수 없을 때 … 만 · 값을 열기 전에 사유 · 1저자 승인 · r3 안에서 한 번 · 아홉 팔 모두" · "다른 환경의 오류끼리는 반복 FAIL 로 묶지 않는다".  FAIL 이 서 있는 것 = §12-8 3 과 같은 보수 읽기 [추론] | `_resolve_pin_block` · `rerun_allowed` · `main --rerun-check` | test_75 |
| `R3PA-P301` (P3) | 끝 정규식 다섯 `$` → `\Z` (끝 줄바꿈 값 = 꼴 어긋남 → TECH-도구 · 지킴 거부 · 그 이름의 시도 폴더는 시도로 읽지 않음) | L336 · L350 독립 기록 훼손 (해시 · 핀 · 표지 · 팔 ID …) · L346 실행 기록의 최소값 | `ATTEMPT_DIR_RE` · `_HEX64_RE` · `_JOB_ID_RE` · `_REASON_RE` · `_SITE_RE` | test_76 |
| `R3PA-P303` (P3) | 양수 줄의 정수 칸 (`step` · `phase_step` · `n_mass_nodes`) = 파이썬 정수 (bool · 정수 값 float 아님) · 아니면 `ROW_INT_TYPE` (TECH-도구) | L336 · L350 | `row_problems` | test_77 |
| `R3PA-P306` (P3) | `--run --arms` 에 같은 팔 ID 가 둘 이상이면 일 전에 거부 (rc 2 · "STOP --arms lists an arm id more than once" · 워커 0 · 폴더 0) | L357 시도 한도 "같은 도구 판 (같은 핀) 에서 팔마다 실행은 많아야 둘" — 한 번의 `--run` 안 같은 팔 두 작업 = 한 시도 폴더에 실행 둘 [추론] | `main --run` | test_78 |

### 13-2 판정 경로가 바뀌는 곳 (v2 → v2.1 · 사전 공격 반례 다시 돌리기)

사전 공격 스크립트 (`docs/reviews/coating_stage3b0_r3_v2_preattack_20261217/scripts/`) 를 이 작업 트리 (최종 도구) 에서 그대로 다시 돌린 출력 = `v21/preattack_rerun/out/` · v2 출력 = 사전 공격 `out/` · `v1_probe_rerun/`.

| 반례 (스크립트) | v2 | v2.1 |
|---|---|---|
| C04a–e 걸음 기록 꼴 (DWELL 단계 걸음을 PINCH 걸음에 · 없는 단계 · 없는 칸 · 계획 밖 걸음 · 단계 길이 + 1) (`cx_records`) | TECH_ARM · 같은 기록 두 판 = FAIL (L · 결정론) | TECH_TOOL (`STEP_PLACE` · `STEP_PHASE` · `STEP_FIELD`) · 두 판 = TECH_TOOL |
| C04f 아홉 팔 묶음 (R7 두 판에 모순 기록) | `3B0_R3_HOLD` (`GATE_FAIL_L`) | `3B0_R3_TECH_HOLD` (R7 TECH_TOOL) |
| C10 여섯 (코어에 없는 키 · 저장값 유한 `P_bar_W` · 저장값 0 `n_attached` · 관측에 없는 경로 · 창 안 `j_bn` + 관측 `P_dwell` 유한 · 사이트 `"core_return\n"`) (`cx_records2`) | TECH_ARM · 두 판 = FAIL (L · C · NEG · L · L · C) | TECH_TOOL (`CORE_RETURN_VALUE_NOT_NULL` ×3 · `OBSERVER_VALUE_NOT_NULL` · `DWELL_WINDOW_IMPULSE_BUT_P_DWELL_FINITE` · 기록 꼴 `NONFINITE_RECORD_INVALID`) · 두 판 = TECH_TOOL |
| C10s 묶음 R3 `P_bar_W` · R8 `n_attached` 기록 두 판 (`cx_records3`) | `3B0_R3_HOLD` (C · NEG) · `--verify-out` rc 0 | `3B0_R3_TECH_HOLD` · 팔 TECH_TOOL · `--verify-out` rc 2 |
| C05 창 안 기록 + 코어 `P_dwell` 2⁻⁴⁰ 편집 (`consistent_step` · 사전 공격 '참고') | TECH_ARM | TECH_TOOL (`DWELL_WINDOW_IMPULSE_BUT_P_DWELL_FINITE`) |
| C06 단계 `" PINCH"` | TECH_ARM | TECH_TOOL (`STEP_PHASE`) |
| C07 잡 번호 `"123\n"` | OK | TECH_TOOL (`RUN_RECORD_JOB_ID`) |
| C08 `n_mass_nodes` True · `step` 7.0 · `phase_step` 7.0 | OK | TECH_TOOL (`ROW_INT_TYPE`) |
| C08 `j_bn` −0.0 (대조) · 단계 소문자 | OK · TECH_TOOL | 같음 |
| C03 셋째 줄 · C05 `pinch_step` (`cx_records`) | TECH_TOOL | TECH_TOOL 같음 · 사유 목록 앞에 v2.1 모순 사유 하나 더 (`PINCH_IMPULSE_BUT_I_PINCH_FINITE` · `STEP_PLACE`) |
| C09 첫 기록 같고 뒤 기록 다름 (`R3PA-P302`) | FAIL (결정론) | 같음 (고치지 않음) |
| A1 관측기 `on_step` 의 `np.count_nonzero` MemoryError (`cx_observer`) | 카운터 +1 · 자리 기록 없음 | `extra_call_failures` = [{step 3 · PINCH · phase_step 3 · `on_step` · MemoryError}] |
| B1 · B2 (스크립트가 손으로 만든 v2 꼴 = 자리 기록 없는 영수증) | TECH_TOOL · 다시 거부 | 같음 (자리 기록 없는 꼴은 v2.1 에서도 TECH_TOOL · §13-6) |
| B1 · B2 의 v2.1 꼴 (`v21/preattack_rerun/cx_observer_b_v21form.py` = 같은 상태 + 자리 기록) | — | TECH_RESOURCE · 다시 허락 (시도 2) |
| E1 · E2 아홉 팔 TIME_LIMIT / TECH_ARM 뒤 팔마다 다른 환경에서 다시 (사유 없음) (`cx_env`) | `3B0_R3_PASS` | `3B0_R3_TECH_HOLD` · 팔 TECH_TOOL (팔마다 `RERUN_ENV_DIFFERS` — 같은 꼴을 test_75 E1 · E2 가 지킨다) |
| E3 등록된 아홉 팔 환경 교체 (대조) | PASS | 같음 |
| E4 `--run` 지킴: 다른 환경 컨테이너의 시도 2 | 허용 (`[]`) | `RERUN_NOT_ALLOWED` |
| E5 TECH-팔 다시 돌리기를 다른 환경에서 → L FAIL (`cx_env2`) | FAIL · `3B0_R3_HOLD` | 같음 (영수증 sha256 만 다름) · `resolve_suite` 팔 결과에 `RERUN_ENV_DIFFERS_FAIL_STANDS` (요약 표에는 없음 · test_75) |
| X03 관측 `P_bar_W` null · 기록 없음 · PINCH 비유한 — 실제 / 변이 (`cx_survivors`) | TECH_TOOL / TECH_ARM | TECH_TOOL / TECH_TOOL (v2.1 대조가 같은 입력을 잡음) |
| X04 · X17 · X18 (`cx_survivors`) · C11 14 줄 (`cx_types`) · S0–S6 8 줄 (`cx_scope`) | — | 같음 |
| v1 프로브 적응판 셋: `v1adapt_gates` · `v1adapt_observer_C` · `v1adapt_agy` (agy 는 `v21/preattack_rerun/run_v1adapt_agy_v21.py` = 굳은 REPO 한 줄만 이 트리로) | — | gates · observer C = 바이트 같음 · agy = 부류 · 판정 같음 (지문 셋 · OOM 묶음 sha256 다름 · P1-04b 세 줄 사유 목록 앞에 v2.1 모순 사유 하나 더) |

- 다시 돌리기 = 13 스크립트 · 모두 rc 0 · 오류 출력 0 바이트 · 한 번에 하나 · 각 2 s 이하.  구현 커밋 ② 의 도구로 먼저 돌린 출력과 비교하면 부류 같음 (다른 칸 = 도구 sha256 이 들어간 영수증 sha256 · 입력 핀 값뿐).

### 13-3 시험 전 → 뒤 (이 컨테이너 · Python 3.13.18 · NumPy 2.5.3 — §12-5 의 컨테이너와 다름)

- **시험 먼저 커밋 ① (v2 도구)**: 79 개 돌림 · 통과 70 · 건너뜀 1 (test_39) · **실패 8 = 새 시험 전부 (하위 38)** · 오류 0 (기록 파일 §1).
- **보강 커밋 ③ (구현 커밋 ② 의 도구)**: test_74 하위 6 추가 · **하위 실패 2** (줄 수 하한 · 최대 위치 — 면제가 넓었음) · 나머지 하위 통과 (기록 파일 §4).
- **보강 커밋 ⑤ (도구 무변경)**: test_53 하위 3 · test_59 하위 1 — 최종 도구 · v2 도구 모두 통과 (지키는 검사가 v2 것) · 변이 V04 · V21 에서만 실패 (§13-5 · 기록 파일 §5).
- **최종**: 시험 71 → **79** (새 test_71–78) · 가벼운 79 = **78 통과 + test_39 건너뜀** (`S3R3_SKIP_HEAVY=1` · 66 s · 실패 · 오류 0) · 무거운 test_39 (18 · 24 · 36 · 48c × 200 걸음 감싸개 비트 같음 · s202) = **통과 (239.2 s · 한 번)**.
- 바꾼 옛 시험 (커밋 ① · v2 에서도 통과 · 기대값 그대로): test_53 하위 하나 (창 안 DWELL 기록 옆 관측 `P_dwell` 을 관측기가 낼 수 있는 꼴 = NaN 으로 · 옛 꼴은 test_72 TOOL 사례로) · 도움 함수 `_v2_suite` (다시 돌리기 허락을 묶음 첫 판의 환경에서 물음) · test_59 하위 하나 (실행기 하위 프로세스가 이 인터프리터 환경에서 물으므로 디스크의 시도를 그 환경으로 적음).

### 13-4 잃은 줄 면제의 경계 (P201 · 커밋 ③ · ④)

관측기 `on_step` 의 차례 (코드 확인): 단계 찾기 → dt · 속도 검사 → 단계 호출 수 +1 → (PINCH · DWELL 계열) → `w_b` · `w` → 전체 양수 합 +w → `w > 0` 이면 단계 양수 횟수 +1 · 단계 합 +w → 질량 노드 수 셈 (격자 크기 할당 = 사전 공격의 `MemoryError` 자리) → 최대 갱신 → 줄 쓰기 (상한 10,000 아래) 또는 버림 수 +1.  그래서 `on_step` 실패 한 번이 잃는 것은 **많아야 그 걸음의 줄 하나** (그 걸음이 최대였다면 그 갱신도) 이고, 단계 호출 수 · 단계 양수 횟수는 이미 올라 있다.  등록 먼저 가르기 3 은 원인이 낸 결측만 빼고 "원인이 낸 기록이 아닌 대조는 그대로 댄다" — 그래서 구현 커밋 ② 의 '그 단계의 줄 수 · 최대 위치 대조를 통째로 뺌' 은 넓었고, 커밋 ④ 가 잃은 수만큼만 뺀다: 줄 수 하한만 그 단계 기록 수만큼 내림 (위 끝은 그대로) · 단계 합은 잃은 w 를 몰라 비교 안 함 · 전체 합도 같음 · 최대 위치는 그 단계 양수 걸음 수 ≤ 잃은 수일 때만 없어도 됨.  단계 호출 수 · 관측 호출 수 == s_last 는 그대로 댄다.

### 13-5 변이 6 회차 (`mutation/run_mutations.py`)

- 목록 165 = v2 의 128 (글 그대로 — V03 은 최종 v2.1 의 그 줄이 v2 와 같아 v2 글 그대로 맞음) + **Y01–Y37** (v2.1 가드마다 하나 이상).  나열한 시험은 s404 를 적분하지 않는다.
- 첫 부분 실행 (Y 34 개 · 구현 커밋 ② 의 도구 · 원자료는 임시 폴더 — 그 판의 Y18 · Y19 정의가 뒤에 바뀌어 리포에 넣지 않음): 32 잡힘 · 살아남음 **Y16** (`on_step` 내부 오류의 자리 기록) · **Y20** (상한 도달 뒤 잃은 줄 범위) = 시험 공백 → 커밋 ③ 하위 보강.  변이를 짜다가 면제가 넓은 것을 찾음 → 커밋 ③ (적색) · ④.
- 첫 전체 실행 (165 · 최종 도구 · 커밋 ⑤ 보강 전 시험 · `mutation/mutation_results_round6_first_20261217.jsonl`): **163 / 165** · 살아남음 **V04** · **V21** — 둘 다 시험의 합성 입력을 v2.1 대조가 먼저 잡아 변이가 끈 v2 검사 하나를 못 가름 (V04 = 관측 `I_pinch` 유한 + PINCH `j_bn` 기록 → `PINCH_IMPULSE_BUT_I_PINCH_FINITE` · V21 = 외톨이 환경 팔이 다른 환경의 다시 돌리기이기도 함 → `RERUN_ENV_DIFFERS`) → 커밋 ⑤ = 그 검사만 볼 수 있는 입력 하나씩 (test_53 · test_59 · 도구 무변경).
- **최종 (`mutation/mutation_results_round6_20261217.jsonl`) = 165 / 165 잡힘 · 적용 안 됨 0 · 310 s** (기준선 = 나열 시험 60 개 통과 · 59.7 s).

| 변이 | 끈 가드 (원장) | 잡은 시험 · 하위 (옳은 이유) |
|---|---|---|
| Y01 · Y02 · Y03 · Y04 · Y05 | 걸음 기록: 칸 · 단계 · 자리 식 · 단계 길이 범위 · 마지막 호출 뒤 (P101) | test_71: C04c · C04b + C06 · C04a + RELEASE 한 칸 넘침 · C04e · 모두 나간 뒤 HOLD_FREE 기록 |
| Y06 · Y07 · Y08 · Y09 | PINCH 모순 · DWELL 창 모순 · 창 첫 걸음 (`>=` → `>`) · 오류 센 관측기 제외 (`clean`) (P101) | test_72: PINCH `j_bn` + 관측 `I_pinch` 유한 · C10 창 안 기록 + 관측 `P_dwell` 유한 (Y07 · Y08) · 대조 "MemoryError 를 센 관측기" |
| Y10 · Y11 · Y12 · Y14 | 반환 기록 null 잎 · 관측 기록 null 잎 · 사이트 · `_null_leaves` 가 모든 잎 (P101) | test_72: C10 코어 키 없음 · `P_bar_W` 유한 · `n_attached` 0 (Y10 · Y14) · C10 관측 경로 없음 · 관측 `P_bar_W` 유한 · 두 반환 자리 밖 사이트 |
| Y13 | 분류기의 모순 사유 연결 (P101) | test_71 · test_72 · test_73 (C04a · C04b …) |
| Y15 · Y16 · Y17 | `on_step` MemoryError 자리 기록 · 내부 오류 자리 기록 · 기록 검사의 `on_step` 허용 (P201) | test_74: 자리 기록 · 내부 오류 자리 기록 · 그 영수증 = TECH-자원 |
| Y18 · Y19 · Y20 · Y21 · Y35 · Y36 · Y37 | 잃은 줄: 줄 수 면제 없음 · 최대 위치 `k > 0` · 상한 범위 · 전체 합 면제 · 줄 수 하한 · 최대 위치 면제 과다 · 단계 합 비교 (P201) | test_74: TECH-자원 하위 (Y18 · Y19 · Y21 · Y37) · 상한 kept + dropped = count − 1 (Y20) · 줄 둘 빠짐 = TECH-도구 (Y35) · 남은 줄이 있는데 최대 위치 없음 (Y36) |
| Y22 · Y23 · Y24 · Y25 · Y26 | 둘째 판 환경 대조 · FAIL 서 있음 · 표지 · 허락 대조 · 힌트 (P202) | test_75: E1 · E2 · E5 (Y23 · Y24) · `rerun_allowed` · `--run` 지킴 · `--rerun-check` 힌트 |
| Y27 · Y28 · Y29 · Y30 · Y31 | `\Z` → `$` (시도 폴더 · hex64 · 잡 번호 · 사유 · 사이트) (P301) | test_76: 폴더 `attempt_1\n` · hex64 · 잡 번호 `"123\n"` · 사유 + `--run` 사유 꼴 · 사이트 `"core_return\n"` |
| Y32 · Y33 | 줄 정수 칸 검사 끔 · `n_mass_nodes` 뺌 (P303) | test_77: 세 칸 · `n_mass_nodes` True |
| Y34 | `--arms` 중복 검사 끔 (P306) | test_78 |
| V04 · V21 (v2 목록 · 커밋 ⑤ 뒤) | 하중 칸 두 검사 · 묶음 단위 소프트웨어 열쇠 | test_53 하위 `pinch_load_field_pinch_nan_receipt` (`missing` · `string` · …) · test_59 "one arm whose only run is in a new software environment (no rerun)" |

### 13-6 알려진 한계 · 남은 것 · [미확인]

1. **`R3PA-P302` (고치지 않음)**: 반복 동일성 = 정제 전 기록의 **첫 줄** 하나 (`compute_identity`).  첫 기록이 같고 뒤 기록이 다르면 결정론적 FAIL (C09 그대로).  등록 문면 "같은 사유 코드 · 같은 칸 · 같은 단계 · 같은 걸음 · 같은 종류" 를 첫 비유한 기록에 대는 해석 — 첫 비유한 뒤의 값은 그 비유한에서 파생된다 [추론].
2. **`R3PA-P304` (고치지 않음)**: 영수증 `nonfinite_dropped` 에 관측기 걸음 기록 · 정제 기록기의 버린 수가 더해지지 않고, 합친 목록을 5,000 에서 자를 때 코어 반환 기록이 먼저 밀려난다 → 그 칸이 '기록 없는 null' → TECH-도구 (보수 쪽 · 걸음 비유한이 수천 번 이어지는 런에서만).  v2.1 의 기록 ↔ 영수증 대조는 남은 기록만 본다.
   - ⛔ **대체됨 12-21 (v2.4 묶음 2 · `v24/b2_notes.md` §7 · 위 문장은 그대로 둠)**: 원천별 버림 수와 첫 버림 자리를 영수증에 **기록**한다 (`nonfinite_dropped_by_source` · 판정 무변경 · `nonfinite_dropped` 와 5,000 자르기는 그대로) — 한계 자체 (코어 반환 기록이 먼저 밀려남) 는 남는다.
3. **`R3PA-P305` (고치지 않음)**: 시험 공백 X03 · X17 · X18 (도구 동작은 맞음).  X03 은 v2.1 대조가 같은 입력을 잡게 되어 그 변이도 이제 TECH_TOOL (§13-2) — 다만 `_load_value_ok` 의 '관측 null · 관측기 기록 없음' 가지만 가르는 시험은 여전히 없다.  X17 · X18 그대로.
4. P201 남은 것: 단계 호출 수를 올리기 **전** (단계 찾기 · dt · 속도 검사) 에 난 `on_step` 실패는 호출 수 대조가 그대로 남아 TECH-도구 · 자리 기록 목록이 상한 (`EXTRA_FAIL_CAP` 1,000) 에서 잘리면 잘린 실패의 단계를 몰라 TECH-도구 · 자리 기록 없는 꼴 (v2 영수증) = TECH-도구 · 잃은 줄이 있는 단계의 단계 합 · 전체 합은 비교하지 않음 (잃은 w 를 모름) · 내부 오류 자리 기록도 줄 대조를 덜어 주지만 부류는 어차피 TECH-도구 (관측 내부 오류 > 0).
5. P101 남은 것: 정상 null 목록에 든 잎을 가리키는 반환 기록은 받는다 (그 잎이 null 이므로) · 코어 `P_dwell` · `I_pinch` 가 유한한데 관측 값이 null 인 짝은 이 대조가 보지 않는다 (관측 쪽만 · 하중 비트 대조는 파생으로 빠짐 [추론]) · 사유 코드 ↔ 사이트 짝은 보지 않는다 · `other:` 사이트 = 두 반환 자리 밖 (TECH-도구) · `load_out` 은 꼴에 안 맞는 시도 폴더 이름 (`attempt_1\n` 등) 을 읽지 않고 조용히 넘긴다 (오류로 세지 않음) · 기록 결함 묶음의 `--verify-out` rc 2 는 v2 의 기록 결함 길과 같다 (`cx_types` C11d 도 v2 에서 rc 2).
6. P202 남은 것 · 해석: 대조하는 열쇠 = **소프트웨어 열쇠** (Python · NumPy · BLAS 이름 · 판) — CPU · 노드 차이는 허용 (§12-8 4 와 같음) · 같은 검사가 **TECH-자원** 다시 돌리기에도 걸린다 (등록 L343 은 "같은 입력" 만 적음 — L363 의 '환경을 바꿔 다시 = 아홉 팔' 에 기댄 더 엄격한 읽기 [추론]) · 도구를 고친 새 핀의 첫 판도 다시 돌리기 허락에서 첫 판 환경과 대조된다 → 환경이 바뀌었는데 도구도 고쳐야 하는 팔은 길이 없다 (아홉 팔 환경 교체는 한 핀 안 시도 1 · 2 꼴만 — v2 부터의 한계) · 다른 환경에서 난 FAIL 이 서 있다는 표지는 `resolve_suite` 팔 결과에만 있고 요약 팔 표 (칸 고정) 에는 없다.
7. v2 한계 (§12-8 1–8) 그대로 · 실행기 `rerun-env` · `--rerun-check` 는 가짜 Slurm 으로만 시험 · 동결 r2 회귀 시험 (`scripts.test_coating_mpm_stage3b_r2`) 은 r2 · 코어 파일이 0 바이트 무변경이라 이번에 돌리지 않음.
8. **남은 것 (본 세션 몫)**: Codex 한 창 재확인 (v2.1 · 원장 `R3PA-…` 처분) → GO 뒤 r2 HOLD 봉인 확인 · 발사 전 점검 (서버 s404 기하 재현 · 사전 측정 · `env_key_complete`) → 1저자 발사 승인.  원장 · 진행 기록 · CLAUDE.md 는 이 작업에서 손대지 않음.

### 13-7 확인 (이 컨테이너 · 한 번에 한 프로세스)

| 확인 | 결과 |
|---|---|
| 가벼운 시험 `S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3` | 79 돌림 · OK (건너뜀 1 = test_39) · 66 s · test_38 (12c 감싸개 비트 같음) 포함 |
| 무거운 test_39 한 번 (`TestR3WrapperBitEqual`) | 통과 · 1 개 · 239.2 s · 한 번 (rc 0) |
| `--plan` | rc 0 · 3,067 B · v2 출력과 바이트 같음 |
| 도구 `--check` | `CHECK_R3_OK` · `frozen_pins_ok` · `locked_3a_3b_ok` · `engine_sources_ok` · `env_key_complete` 참 · `locked_core_files` 15 · 오류 0 |
| 생성기 `--check` | `CHECK_OK` · 핀 20 · 실행기 md5 `7c729a58…` |
| 실행기 `PINNED_SHA256` 20 줄 ↔ 파일 | `sha256sum -c` 20 / 20 OK · v2 대비 바뀐 줄 = 드라이버 한 줄 |
| 동결 자산 | `git diff --name-only` (v2 기록 커밋 → 이 절) = 드라이버 · 시험 · 실행기 · 블록 · `v21/` · `mutation/` · 이 README 뿐 · `docs/data/` 차이 0 줄 |
| 사전 공격 스크립트 다시 돌리기 | 13 / 13 rc 0 (§13-2) |
| 변이 | 165 / 165 (§13-5) |
| 위생 | 새 · 바뀐 파일 · 커밋 글에 주소 · 계정 · 포트 · 집 절대 경로 · 모델 이름 없음 (grep) · 작업 트리 `__pycache__` 남김 0 (`git status --porcelain --ignored`) |

### 13-8 지문 (v2 → v2.1) [⚠ v2.2 = §14-7 · v2.3 = §15-7]

| 파일 | v2 | v2.1 |
|---|---|---|
| 도구 `scripts/coating_mpm_stage3b0_r3.py` sha256 | `839367a18b3ea136cb7c440ad3766c38511a29b0074d883672712b05546c8268` | `22ca8ce1aca4a4c32378cb1661ce2e50be6a50a2291c5a364a072e2c0fd7cd9f` |
| 실행기 `r3_run.sh` sha256 · md5 (블록의 md5 게이트) | `9839c217c96053a15ec2f3b2261b6d56c14afb3cf376c18fd99b666aca389b1f` · `72a75c3baffb37a88a51cf2bb9ef7912` | `8b2793d3b80d1b5a72818e61e6e7b7b919f057e3bc18aa95ecf2d266e7111754` · `7c729a586182b8b3ba383e26cb487c5d` |
| 블록 `r3_block.txt` sha256 | `f0b7eb98d9ef37cbd12caee031f5e8266c5f945eb00e508ddff52b81c4bfdab4` | `9e811b8aa4d78a3e116587c44293a4359355655c6b53a8c432961e04e7dad2da` |
| 생성기 `scripts/make_coating_stage3b0_r3_block.py` sha256 | `0899f7bcb2d55c10ec965d4200e44d9a90f2998ba8950499bfc16031ebb955fe` | 같음 |
| 시험 `scripts/test_coating_mpm_stage3b0_r3.py` sha256 (개수) | `963f10ff8890195aaa90f2671c14a42e83ef7c96e5659b63df0a40166b6b25e4` (71) | `14fad4a9291769926f6737e5f956dfc0271e579e5e09b8f902f07525ac0a1987` (79) |
| 변이 하네스 `mutation/run_mutations.py` sha256 | `ab94e8e7aab8b65f3cb21f6c18c3deb68e83a4cf8a44c3ea5a8d924850a3b821` | `03f486142b7aeb6807c86be448b9b37f1121b8df3f79662f8e41bfa6d51b7a25` |

- **도구 sha256 을 품은 산출물** = 실행기 `r3_run.sh` (`PINNED_SHA256` 의 드라이버 줄) · 블록 `r3_block.txt` (같은 줄 + 실행기 md5 게이트) — 둘 다 생성기 `--write` 로 다시 씀 (구현 커밋 ② · ④ 각각 · 손으로 고친 줄 0) · 생성기 `--check` 통과.  옛 (v2) 지문을 적은 기록은 역사로 그대로 둠: 이 README §12-9 · `v2/evidence_rerun_20261216/README.md` · `v2/evidence_rerun_20261216/agy/verify_output_v2_adapted.txt` · 사전 공격 `docs/reviews/coating_stage3b0_r3_v2_preattack_20261217/v1_probe_rerun/agy/agy_v2.txt` · 적색 기록 머리 (v2 지문 = 그 커밋의 도구).  사전 공격 다시 돌리기 출력 `v21/preattack_rerun/out/v1adapt_agy.txt` 는 v2.1 지문을 찍는다 (그 스크립트의 기대값은 v1 지문이라 `match_expected=False` — v2 출력과 같음).  원장 `docs/reviews/findings.json` 은 손대지 않음.
- 실행기 명령 · 도구 CLI 그대로 (새 인자 없음) — 바뀐 것은 `--run --arms` 중복 거부 · `--rerun-check` 의 환경 거부 한 줄 (`RERUN_ENV_DIFFERS` · `--env-change-check` 안내).

## 14. 도구 v2.2 (12-17 · v2.1 독립 재확인 `N1`–`N7` 처분 · 개발 자료 · 판정 아님)

> **근거**: v2.1 독립 재확인 (12-17 · 대상 = v2.1 도구 sha256 `22ca8ce1…` · 보고 = 리포 밖 `<scratch>/coat_v21_recheck_out/REPORT.md` · 이 절은 그 보고의 번호와 반례 스크립트 사본 `v22/recheck_rerun/` 만 가리킨다 (⛔ 12-17 본 가지 반입 뒤 덧붙임: 그 보고는 `95ad884b3` 에서 리포에 들어왔다 = `docs/reviews/coating_stage3b0_r3_run_20261216/v21/recheck_20261217/REPORT.md` · 이 v2.2 다섯 커밋은 그 반입 전 바탕 `55fb4ba53` 위에서 만들어 `d1e7727d8` – `aa6842c98` 로 옮김 · patch-id 5/5 같음)) — 새 지적 N1 (P1 · B1–B5) · N2 (P2) · N3–N7 (P3) · 등록 해석 (a)–(e).  범위 = 본 세션이 맡긴 지시: v2.2 에서 N1 (i)–(iv) · N2 (+ (e) 안내) · N4 · N5 · N6 을 고치고, N3 · N7 · B5 · B3 의 `adhesion.T_coh` · v2 · v2.1 한계 (§12-8 · §13-6) 는 고치지 않는다 (§14-5) · 해석 (a) · (c) 는 도구 읽기를 그대로 두고 질문으로 적는다 (§14-5).  시험 먼저 기록 `v22/tests_first_red_20261217.md` · 반례 다시 돌리기 `v22/recheck_rerun/` (`run_rerun.sh` · 출력 `out/` · 재확인의 v2.1 출력 사본 `out_v21/` · 줄 차이 `v22/recheck_rerun/out/diff_v21_v22.txt`) · 확인 기록 `v22/checks/`.
> **커밋 (제목 · 차례대로)**: ① "Coating r3 tool v2.2: tests first for the v2.1 recheck (N1 N2 N4 N5 N6)" (test_79–88 + 옛 시험 여섯 함수의 입력을 관측기가 낼 수 있는 꼴로 · 적색 기록) → ② "Coating r3 tool v2.2: N1 record chain, sums and leaves checked against the receipt" (드라이버 · 실행기 핀 줄 · 블록) → ③ "Coating r3 tool v2.2: N2 environment change refused when the first runs are in an older pin" (같음) → ④ "Coating r3 tool v2.2: P3 string-end anchors, observer int types, env notes in the summary" (같음 + test_86 하위 하나의 기대값 고침 · §14-3) → ⑤ 이 절 (README · 증거 · 지문 · 변이 7 회차 하네스와 결과 · 변이 목록을 쓰다 드러난 시험 공백 셋의 입력 — 도구 무변경).  실행기 `r3_run.sh` · 블록 `r3_block.txt` 를 ② · ③ · ④ 에서 바꾼 이유 = 실행기가 드라이버 sha256 을 핀으로 품는다 (`PINNED_SHA256`) — 생성기를 인자 없이 돌려 다시 씀 · 손으로 고친 줄 0.
> **지위**: 등록 런 0 · 서버 접속 0 · 실제 제출 0 (가짜 Slurm 만) · 이 컨테이너 MPM = 기존 시험의 연기 (s202 · s101) + 재확인 스크립트 `cx_observer` 의 12c 연기 (s202 · PINCH 6 걸음) 만 · **s404 적분 0** (모듈 지킴 = test_63 · 새 시험 열도 적분 0 · `--run` 을 부르는 하위는 워커를 대역으로 바꿈).  무거운 test_39 는 이번에 돌리지 않음 (§14-5 [미확인]).  §0–§13 본문은 그대로 (머리 세 곳 — §7 시험 수 · §12-9 · §13-8 지문 — 에 §14 가리킴만 더함).
> **바뀌지 않은 것**: 등록 문면 (sha256 `e75a0ef7…` · `test_50`) · 문턱 · 정의 · 팔 9 · 시드 (관문 s404 · probe s202) · dt 비트 · 걸음 · 판정 이름 · 우선순위 — `--plan` · `--check` 출력이 v2.1 출력과 **바이트 같음** (3,067 B `de21184e…` · 3,437 B `54ef8bb3…`) · 도구 모듈 상수 (최상위 이름 대입 · AST · `v22/checks/ast_compare_v21_v22.txt`) v2.1 123 개 중 120 개가 같은 식 · 바뀐 셋 = 끝 정규식 (`_NORMAL_NULL_RE` · `_PER_DISK_MSG` · `_LATTICE_MSG` · N4) · 더한 13 · 최상위 함수 · 클래스 157 개 중 150 개 같음 (바뀐 일곱 = `record_receipt_problems` · `classify_attempt` · `rerun_allowed` · `env_change_allowed_now` · `_tech_summary` · `evaluate_r3` · `main` · 더한 여섯 · 관측기 `R3Observer` · 감싸개 무변경) · 영수증 · 요약 · 실행 기록 · probe 스키마 이름 그대로 (요약 팔 항목의 `env_notes` 는 표지가 있을 때만 붙는 칸 · N6 · 등록 런 0 이라 옛 요약 없음) · 생성기 무변경 · 동결 · 의존 16 의 git blob 같음 (§14-6) · 원장 · 진행 기록 · CLAUDE.md · 등록 무변경.

### 14-1 고친 것 ↔ 등록 근거 ↔ 자리 ↔ 닫은 시험

등록 근거의 줄 번호 = 등록 v0.4 `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` §6-4 (L336 대응표 머리 · L341 TECH-팔 · L342 TECH-도구 · L343 TECH-자원 · L346–L350 먼저 가르기 1–5 · L351 예외 귀속 · L352–L355 정제 전 기록 · 읽는 자리 · 형 오류 · 정상 null 목록 · L357 시도 한도 · L358 FAIL ↔ TECH · L361 · L363 열람 경계 · 환경 교체 · L368 재생 대조의 열쇠).  모순 사유는 모두 `NONFINITE_RECORD_CONTRADICTS_RECEIPT:<코드>` = TECH-도구 (TECH-팔 증거 아님 · 두 번이어도 결정론 FAIL 아님 — v2.1 과 같은 길).

| 항목 (재확인) | 고친 것 | 등록 근거 | 자리 | 닫은 시험 |
|---|---|---|---|---|
| N1 (i) (P1 · B1a · B1b) | **`w_blade` 기록 ↔ 저장된 양수 합** — 걸음 기록 `w_blade` NaN / +inf 는 관측기 `sum_pos_blade += max(w, 0.0)` (max(nan, 0) = nan · max(inf, 0) = inf) 와 커널의 같은 식 · `cum_D_c += −w_proj` 를 비유한으로 만든다 → 관측 `sum_pos_blade_observed` = null (관측기 오류가 모두 자리를 아는 영수증일 때 · 자리 기록된 실패 걸음의 기록은 뺌) · 커널 `ledger_summary` 의 `sum_pos_blade` · `sum_pos_subproj` · `cum_D_c` 셋 모두 null (코어 결과가 있을 때 · 면제 없음).  유한하면 `W_BLADE_NONFINITE_BUT_OBSERVED_SUM_FINITE` / `W_BLADE_NONFINITE_BUT_KERNEL_SUM_FINITE`.  `w_blade` −inf 는 원인으로 치지 않음 (max(−inf, 0) = 0 · 유한 합이 정직 — 재확인 H7) | L353 읽는 자리 (`w_blade` = 관측기가 같은 호출에서 받는 값) · L341 "반환 영수증에서는 동결 정제기가 이미 `null` 로 바꿔 있다" · L348 비유한의 정제 `null` 과 그 파생 비교 (네 부분 합 · 관측 합 = 커널 합) = 원인의 파생 — 원인 기록이 있는데 파생 칸이 유한 = L350 "실행 기록과 영수증의 모순 … TECH-도구로 가장 앞선다" | `step_chain_problems` · `KERNEL_BLADE_SUMS` · 식: 커널 `scripts/coating_mpm_stage3b.py` L1460 · L1462 · L1493 · L1497 · L1808 · 관측기 `R3Observer.on_step` (같은 식 · 같은 차례) | test_79 · test_88 |
| N1 (ii) (B1c · B2a · B2b · 재확인 H5 글자 그대로) | **한 투영 호출의 기록 사슬** — 같은 걸음에 `j_bn` / `j_bt` 기록이면 `W_b` 기록 (`W_b = j_bt·vx − j_bn·vy` · 0 × inf = NaN 이라 늘 비유한) · `j_*` · `K_*` · `W_b` 기록이면 `w_blade` 기록 (`w = (K_after − K_before) − W_b`).  없으면 `STEP_CHAIN_NO_W_B` / `STEP_CHAIN_NO_W_BLADE`.  관측 쪽 (사슬 · 관측 합) 을 보지 않는 곳: 센 관측기 오류에 자리를 모르는 것이 있음 (자리 앎 = 센 수 = 자리 기록 수 + DWELL 끝 KE 틀 읽기 오류 · 버림 0) · 자리 기록된 실패 걸음 (K 읽기 실패 = `W_b` 전에 호출 끝 · `on_step` 실패 = 어디서든 멈춤) · 기록 목록이 상한 (`NONFINITE_CAP` 5,000) 이면 그 끝 걸음 | L353 "읽는 자리 = 관측기가 같은 호출에서 받는 값 (K_before · K_after · j_bn · j_bt · W_b · w_blade)" · L350 (모순 · 원인으로 설명되지 않는 결측) · L336 | `step_chain_problems` · `observer_steps_located` · `_STEP_J_FIELDS` · `_STEP_W_UPSTREAM` · `record_receipt_problems` (자리 맞는 걸음 기록 모음) · `W_b` 식 `scripts/coating_mpm_stage3a.py` L579–L581 | test_80 |
| N1 (iii) (B4) | **관측 기록이 가리키는 잎** — 사이트 `observer` 기록은 관측기 산술이 비유한을 낼 수 있는 잎에만: 합 · 비 · 양수 줄 값 = 늘 · 하중 · 창 · 시리즈 칸 = 그 단계가 먹인 뒤 (PINCH 호출 ≥ 1 · `P_dwell` = DWELL 호출 ≥ 창 첫 걸음 · 시리즈 = 그 bin 의 수 ≥ 1) · 단계 최대 칸 = 그 단계 최대가 있을 때 (`max_jbn` = 양수 `j_bn` ≥ 1 · 합 · 최대 = 양수 `w` ≥ 1 · 나머지 = 최대 위치 있음) · ULP 비 = 최대 위치의 `K_before` > 0 (센 관측기 오류가 있으면 풂) · KE 비 = 상태 `OK` 일 때만 · 정수 · 위치 · 상태 · 에너지 눈금 · 위반 줄 = 결코.  아니면 `OBSERVER_RECORD_AT_NON_VALUE_LEAF` | L355 정상 null 목록 (예: "양수 건이 0 인 단계의 최대 건 칸") = 비유한의 정제가 아닌 null — 거기 붙은 기록은 출처가 없음 (L342 출처 불명 · L350) | `observer_leaf_can_be_nonfinite` · `_OBS_ANY_LEAF_RE` · `_OBS_PINCH_LEAF_RE` · `_OBS_SERIES_LEAF_RE` · `_OBS_PHASE_LEAF_RE` | test_81 · test_88 |
| N1 (iv) (B3 `domain_exit_info`) | **반환 기록이 가리키는 잎** — `core_return` · `r2_return` 기록이 float 를 담지 않는 잎 (`domain_exit_info` 와 그 아래 · `per_disk_separation[i]` 의 `disk_id` · `outcome_category` · `separation_step` · `separation_phase` · `separation_com_v` 칸 자체 · `exit_step` · `exit_phase`) 이면 `RETURN_RECORD_AT_NON_FLOAT_LEAF` — 코어 결과 없는 예외 영수증에서도 (경로만으로).  float 정상 null 잎 (`adhesion.T_coh` 등) 은 그대로 (§14-5) | L352 동결 정제기 (`_sanitize_json` · 3B L142–L161) 는 비유한 float 만 `null` 로 바꾼다 — 커널의 `domain_exit_info` 는 단계 이름 · 정수 걸음 · 문자열 · 원판 번호 (3B L1259 · L1573) 라 정제 null 이 생기지 않음 [코드] · L355 "이탈이 없을 때 `domain_exit_info`" = 정상 null · L350 | `_NON_FLOAT_RETURN_LEAF_RE` · `record_receipt_problems` | test_82 · test_88 |
| N2 (P2 · 해석 (e)) | **옛 핀 첫 판 위의 아홉 팔 환경 교체 = 일 전에 거부** — `env_change_allowed_now` · `--env-change-check` · `--run --env-change-reason` (`run_attempt_problems`) = 디스크의 시도 중 지금 핀이 아닌 핀에서 돈 것이 있으면 `FIRST_RUN_PIN_NOT_CURRENT` (rc 2 · 워커 0 · 시도 폴더 0 · 요약 0) + 안내 `RERUN_ENV_GUIDE` (가) 마지막 소프트웨어 환경이 남아 있으면 그 환경에서 `--rerun-check` 가 허락한 팔만 (고친 핀이면 그 핀으로) · (나) 없으면 등록에 정한 길 없음 = 1저자 판단.  한 팔 다시 돌리기 거부 (`RERUN_ENV_DIFFERS`) 의 힌트 = 지금 환경 교체가 허락될 때만 `--env-change-check` · 아니면 `RERUN_IN_LAST_SOFTWARE_ENV` + 같은 안내 · 두 CLI 거부 줄 끝에 `guide=…` | L357 "TECH-도구로 도구를 고친 새 판 (새 핀 · …) 은 그 판에서 다시 센다 — 실행 수를 늘리는 길은 이 하나" · "환경 교체도 같은 핀의 횟수에 넣는다" · L363 "같은 환경으로 다시 돌릴 수 없을 때 (…) 만 · … r3 안에서 한 번 · 일부 팔이 아니라 아홉 팔 모두" — 옛 핀 첫 판 위에서 새 핀으로 아홉 팔을 바꿔 돌리면 아홉 모두 TECH-도구 (`ENV_CHANGE_INVALID` · `NEW_PIN_WITHOUT_TECH_TOOL` · 계획 `PINS_DIFFER` — 재확인 (e) 끝 줄 · v2.2 에서도 같음) 로 r3 의 한 번을 쓴다 · 둘을 잇는 등록 문장 없음 = (나) | `env_change_allowed_now` · `rerun_allowed` · `RERUN_ENV_GUIDE` · `main` (`--rerun-check` · `--env-change-check`) | test_83 (힌트 대조 = test_75) |
| N4 (P3) | 끝 정규식 남은 셋 `$` → `\Z` — 정상 null 경로 다섯 (`_NORMAL_NULL_RE`) · r2 메시지 `_PER_DISK_MSG` · `_LATTICE_MSG` 첫째.  끝 줄바꿈 키 = `NULL_SOURCE_UNKNOWN:<키>` · 끝 줄바꿈 메시지 = 파생 아님 (`EXCEPTION_DERIVED_FLAG_NOT_REPRODUCED`) = TECH-도구.  `_LATTICE_MSG` 둘째 (앞머리 일치) 는 그대로 | L355 정상 null 목록 = 칸마다 고정 · L351 예외 귀속 — 파생으로 받는 후처리 예외 = 적힌 꼴뿐 (`float(None)` 의 `TypeError` · `ValueError: non-finite …` · `invalid per-disk input …`) · 기록으로 가름 · 그 밖 = TECH-도구 · L350 | `_NORMAL_NULL_RE` · `_PER_DISK_MSG` · `_LATTICE_MSG` | test_84 |
| N5 (P3) | 관측 보고의 정수 칸 = 파이썬 정수 (bool · 정수 값 float 아님) — `real_projection_calls` · `extra_observation_calls` · `calls_by_phase.*` · `per_phase.*.calls` · `n_jbn_positive` · null 허용 `max_at_phase_step` · `max_at_step` · `n_mass_nodes_at_max` (있는 키만).  아니면 `OBSERVER_INT_TYPE:<자리>` | L354 형 오류 ("수 자리에 bool · 문자열") = TECH-도구 · L336 · L350 (v2.1 `R3PA-P303` 줄 칸과 같은 잣대) | `observer_int_problems` · `classify_attempt` (4 절) | test_85 |
| N6 (P3 · 해석 (c) 표지) | 팔 결과의 환경 표지 (`rerun_env_note` · `env_change_note` · `env_note` · 이 차례) 를 요약 JSON 팔 항목 `env_notes` 로 그대로 옮김 (판정 요약 · TECH 요약 둘 다 · 표지 없는 팔 = 키 없음) — 값이 아니라 코드.  판정 · 부류 무변경 | L363 "판정 뒤 두 판 모두 보고한다" · L358 (부류는 옮기지 않음 — 표지만) · L361 (TECH 출력 = 판정 · 부류 · 사유 코드 · 팔 ID · 영수증 sha256 — 표지는 코드) | `_ENV_NOTE_KEYS` · `_env_notes` · `_tech_summary` · `evaluate_r3` | test_86 |

**구현 결정 (선택 · 이유)**:
1. 재확인 H5 글자 그대로 (외톨이 DWELL 창 `j_bn` + `P_dwell` NaN · 합 유한) = **TECH-도구**.  재확인은 H5 를 정직 대조로 적었으나, 관측기는 `j_bn` 이 비유한이면 같은 호출에서 `W_b` · `w_blade` 기록을 쓰고 양수 합을 비유한으로 만든다 (`on_step` 코드) — 그 꼴은 관측기 출력이 아니다.  정직한 꼴 H5′ (사슬 + null 합 + `P_dwell` NaN) 은 v2.1 · v2.2 모두 TECH-팔 · 두 판 = 결정론 FAIL (test_87 이 v2.1 에서도 통과 · `cx_v22_added`).
2. 관측 쪽 규칙은 센 관측기 오류가 모두 자리를 알 때만 · 자리 기록된 실패 걸음과 상한 목록의 끝 걸음은 면제 · 커널 쪽 (커널 합) 은 면제 없음 (코어 결과가 있을 때) — 관측기 실패는 그 걸음의 기록을 중간에 멈출 수 있지만, 커널은 관측기와 무관하게 그 걸음의 같은 `w_blade` 를 합에 더한다 (r2 팔 함수 = 원장 켬 · 커널 L1460 → L1497 사이 분기 없음 [코드]).
3. 잎 규칙의 너그러운 쪽: 양수 줄의 `k_before` · `per_phase.*.k_before_at_max` 는 KE ≥ 0 을 가정하지 않고 받음 · ULP 비는 센 관측기 오류가 있으면 `K_before > 0` 조건을 풂 (최대 갱신이 중간에 멈췄을 수 있음) · KE 비는 엄격 (읽기가 상태와 값을 함께 씀).
4. 반환 비-float 잎은 코어 결과 없이도 경로만으로 거부 · float 정상 null 잎은 그대로 (정직한 NaN 과 겉이 같음 · B3 `adhesion.T_coh`).
5. N2 힌트는 지금 허락되는 교체만 가리킨다 (거부될 길로 보내지 않음) · 안내 (가) · (나) 는 `FIRST_RUN_PIN_NOT_CURRENT` 가 있을 때만 · (나) 의 예 "r3 를 `3B0_R3_TECH_HOLD` 로 닫고 r4 등록에서 다룸" 은 도구 문구의 예일 뿐 등록된 길이 아니다 (1저자 몫).
6. N5 는 `_int` 를 바꾸지 않고 형 검사를 따로 둠 (있는 키만) — `_int` 는 다른 자리 (단계표 · 실행 기록 등) 도 읽어 이번 범위를 넘는다.
7. N6 은 표지를 고르지 않고 팔 결과 그대로 옮김 (차례 = 그 팔의 해소 표지 → 묶음 열쇠 표지) · `pin_note` (`FAIL_STANDS_A_NEW_PIN_DOES_NOT_OVERWRITE_A_RESULT`) 는 환경 표지가 아니라 뺌.

### 14-2 판정 경로가 바뀌는 곳 (v2.1 → v2.2 · 재확인 반례 다시 돌리기)

재확인 스크립트 일곱의 사본 (바이트 같음 · 공용 `_common.py` 는 체크아웃 뿌리 한 줄 · 머리 설명만 이 리포로 바꿈) + `cx_v22_added.py` (H5′ · H5 글자 그대로 · (c) 요약 항목) 를 최종 도구에서 돌린 출력 = `v22/recheck_rerun/out/` · v2.1 출력 = 재확인의 것 (`v22/recheck_rerun/out_v21/`) · 줄 차이 = `v22/recheck_rerun/out/diff_v21_v22.txt`.

| 반례 (스크립트) | v2.1 | v2.2 |
|---|---|---|
| H1 · H2 · H3 · H6 · H7 정직 대조 (`cx_records`) | OK · TECH_ARM → 두 판 결정론 FAIL (C · L · L · L) | 줄 바이트 같음 |
| H5 글자 그대로 (외톨이 DWELL 창 `j_bn` + `P_dwell` NaN · 합 유한) | TECH_ARM → FAIL L | TECH_TOOL (`STEP_CHAIN_NO_W_B` · `STEP_CHAIN_NO_W_BLADE`) · 두 판 = TECH_TOOL (§14-1 결정 1) |
| H5′ 정직한 꼴 (같은 걸음 `j_bn` → `W_b` → `w_blade` + null 합 + `P_dwell` NaN · `cx_v22_added`) | (test_87 이 v2.1 에서 통과 = TECH_ARM → FAIL) | TECH_ARM → FAIL L (결정론) |
| B1a · B1b `w_blade` NaN / +inf 외톨이 + 합 유한 | TECH_ARM → FAIL L | TECH_TOOL (`W_BLADE_NONFINITE_BUT_OBSERVED_SUM_FINITE` · `…_KERNEL_SUM_FINITE`) · 두 판 = TECH_TOOL (`FIX_TOOL_NEW_PIN`) |
| B1c `K_before` 외톨이 | TECH_ARM → FAIL L | TECH_TOOL (`STEP_CHAIN_NO_W_BLADE`) |
| B2a RELEASE `j_bn` · B2b HOLD_FREE `j_bt` 외톨이 | TECH_ARM → FAIL L | TECH_TOOL (`STEP_CHAIN_NO_W_B` · `STEP_CHAIN_NO_W_BLADE`) |
| B3 core_return 기록 `domain_exit_info` | TECH_ARM → FAIL L | TECH_TOOL (`RETURN_RECORD_AT_NON_FLOAT_LEAF`) |
| B3 core_return 기록 `adhesion.T_coh` | TECH_ARM → FAIL L | 같음 (고치지 않음 · §14-5) |
| B4 observer 기록 `per_phase.HOLD_FREE.max_at_phase_step` · `per_phase.PINCH.ulp_ratio_at_max` | TECH_ARM → FAIL L | TECH_TOOL (`OBSERVER_RECORD_AT_NON_VALUE_LEAF`) |
| B5 코어 결과 없는 예외 영수증 + 덧붙인 `no_such_key` · 앞에 붙인 `I_pinch` | TECH_ARM (첫 기록 = `I_pinch` 로 바뀜) | 같음 (고치지 않음 · §14-5) |
| 묶음 (`cx_suite`): R7 B1a · R8 B3 · R3 B4 두 판 | `3B0_R3_HOLD` (`GATE_FAIL_L`) · `--verify-out` rc 0 | `3B0_R3_TECH_HOLD` · 팔 TECH_TOOL · 요약 검증 통과 · `--verify-out` rc 2 · 대조 셋 (깨끗한 아홉 PASS · 정직 반복 HOLD · C04f TECH_HOLD) 같음 |
| (e) 아홉 첫 판 = 옛 핀 (R1 TECH_TOOL `FIX_TOOL_NEW_PIN`) · 지금 = 고친 핀 + 새 소프트웨어 열쇠 (`cx_env`) | `rerun_allowed` 거부 + 힌트 `--env-change-check` · `env_change_allowed_now` 허락 · `run_attempt_problems` [] · CLI rc 0 `ENV_CHANGE_ALLOWED max_attempts_in_pin=0` | `rerun_allowed` 거부 + 힌트 `RERUN_IN_LAST_SOFTWARE_ENV` + 안내 · `env_change_allowed_now` 거부 [`FIRST_RUN_PIN_NOT_CURRENT`] + 안내 · `run_attempt_problems` [`FIRST_RUN_PIN_NOT_CURRENT`] · CLI rc 2 `ENV_CHANGE_REFUSED max_attempts_in_pin=0 reasons=FIRST_RUN_PIN_NOT_CURRENT guide=…` · 옛 환경에서 고친 핀 R1 다시 = 허락 (시도 2 · 같음) · 그래도 교체 판을 만들면 TECH_HOLD (같음) |
| (c) R7 TECH_ARM → 새 소프트웨어 열쇠에서 FAIL (`cx_env` · `cx_v22_added`) | `3B0_R3_HOLD` · 팔 결과에 표지 둘 · 요약 JSON 에 없음 | 같은 판정 · 요약 팔 항목 `env_notes` = [`RERUN_ENV_DIFFERS_FAIL_STANDS`, `SOFTWARE_KEY_DIFFERS_FROM_SUITE_FAIL_STANDS`] · `--verify-out` rc 0 |
| (a) · (b) · 같은 환경 다시 · CPU 만 다름 (`cx_env` 나머지 줄) | — | 줄 바이트 같음 |
| N4: `_NORMAL_NULL_RE` · `_PER_DISK_MSG` + 끝 줄바꿈 · 코어 null 키 `"domain_exit_info\n"` · `"Lambda_jn\n"` (`cx_misc` · `cx_extra`) | 맞음 · OK | 안 맞음 · TECH_TOOL (`NULL_SOURCE_UNKNOWN:<키>`) |
| float(None) TypeError 꼴 메시지 끝 줄바꿈 · 코어 유한 키 `"foo"` · `"domain_exit_info\n"` (`cx_misc` · `cx_extra`) | TECH_ARM · OK | 같음 (그 꼴은 메시지가 아니라 r2 줄 · 칸으로 가름 · 유한 값의 코어 키 집합은 보지 않음) |
| N5: `per_phase.PINCH.max_at_phase_step` = 7.0 · True (`cx_misc`) | OK · TECH_TOOL (`ROW_MAX_POSITION_RANGE`) | TECH_TOOL (`OBSERVER_INT_TYPE:per_phase.PINCH.max_at_phase_step`) · TECH_TOOL (그 사유 + 옛 사유) |
| `cx_observer` (12c 연기 · `on_step` 여러 자리 MemoryError) · `cx_observer_loops` (루프 전 · 뒤) · P301 다섯 · P303 줄 · P306 `--arms` | — | 출력 바이트 같음 (N3 `_stats` 자리 = TECH_TOOL 그대로) |

- 다시 돌리기 = 8 스크립트 · 모두 rc 0 · 오류 출력 0 바이트 · 한 번에 하나 · 합 5.6 s.

### 14-3 시험 전 → 뒤 (이 컨테이너 · Python 3.13.18 · NumPy 2.5.3 · §13-3 과 같은 판)

- **시험 먼저 커밋 ① (v2.1 도구)**: 89 개 돌림 · 통과 79 · 건너뜀 1 (test_39) · **실패 시험 함수 9 = 새 test_79–86 · test_88 (하위 55)** · 오류 0 · 73 s (기록 파일 §1 · 새 test_87 은 정직한 꼴 대조라 v2.1 에서도 통과).  바꾼 옛 시험 여섯 함수는 v2.1 에서 통과 (새 시험을 넣기 전 같은 명령 79 개 OK · 건너뜀 1 · 기록 파일 §3).
- **구현 커밋 ② · ③ · ④ (가벼운 묶음 · 커밋 전)**: ② 뒤 실패 = 아직 안 고친 항목의 test_83–86 (하위 26) 뿐 · ③ 뒤 test_84–86 (하위 20) · ④ 뒤 test_86 하위 1 → 기대값 고친 뒤 0.  실행기 핀 시험 (test_41 · 43–47 · 59 · 60 · 67 · 69) 은 도구를 바꾼 뒤 생성기로 실행기 · 블록을 다시 쓰기 전까지 실패 · 다시 쓴 뒤 같은 커밋에서 통과.  ④ 의 **새 시험 기대값 고침**: test_86 하위 3 (유효한 아홉 팔 환경 교체 아래 첫 판 FAIL) 의 처음 기대 [`FIRST_RUN_FAIL_STANDS`] → [`FIRST_RUN_FAIL_STANDS`, `SOFTWARE_KEY_DIFFERS_FROM_SUITE_FAIL_STANDS`] — 그 팔의 최종 판은 옛 열쇠의 첫 판이라 `resolve_suite` 가 그 팔 결과에 묶음 열쇠 표지도 이미 단다 (v2.1 부터) · 요약은 팔 결과 표지를 고르지 않고 옮김 (§14-1 결정 7).  적색 기록 표의 그 칸은 처음 기대 그대로 둠 (역사).
- **보강 (커밋 ⑤ · 도구 무변경)**: 변이 목록을 쓰다가 어느 시험 입력도 닿지 않는 가드 셋을 찾아 돌리기 전에 입력 하나씩 — test_80 하위 (DWELL 끝 KE 틀 읽기 MemoryError = 자리 없이 센 오류여도 '자리 앎' · 외톨이 RELEASE `j_bn` 은 결함 그대로 · Z12) · test_83 (`--rerun-check` 거부 줄에 안내 (가) · Z29) · test_85 하위 (최대 위치 bool `True` · Z39).  셋 다 최종 도구에서 통과 · 그 변이에서 실패 (§14-4).
- **최종**: 시험 79 → **89** (새 test_79–88) · 가벼운 89 = **88 통과 + test_39 건너뜀** (`S3R3_SKIP_HEAVY=1` · 69 s · 실패 · 오류 0 · `v22/checks/light_suite_v22.txt`) · 무거운 test_39 = 이번에 안 돌림 (§14-5).
- 바꾼 옛 시험 (커밋 ① · 여섯 함수 · **기대값 그대로**): test_26 · test_30 · test_53 · test_65 · test_71 · test_72 — 관측기가 낼 수 없는 외톨이 기록 (외톨이 `K_after` · `j_bn` · `w_blade` · 유한 합 옆의 `w_blade` 기록 등) 을 정직한 사슬 + null 합으로 (기록 파일 §3 · 새 도우미 `null_blade_sums` · `chain_step` · `_r7_dwell_chain`).

### 14-4 변이 7 회차 (`mutation/run_mutations.py`)

- 목록 211 = v2.1 의 165 (글 그대로 · 모두 적용됨) + **Z01–Z46** (v2.2 가드마다 하나 이상).  나열한 시험은 s404 를 적분하지 않는다.
- 목록을 쓰다 어느 시험 입력도 닿지 않는 가드 셋 (Z12 · Z29 · Z39) 을 찾음 → 돌리기 전에 시험 입력 하나씩 (§14-3 보강 · 도구 무변경).
- **결과 (`mutation/mutation_results_round7_20261217.jsonl`) = 210 / 211 잡힘 · 살아남음 Z13 · 적용 안 됨 0 · 변이 합 266 s** (기준선 = 나열 시험 70 개 통과 · 70.2 s).

| 변이 | 끈 가드 (항목) | 잡은 시험 (옳은 이유) |
|---|---|---|
| Z01 · Z02 · Z07 · Z08 · Z09 · Z12 | 사슬의 `W_b` · `w_blade` 요구 · 실패 걸음 면제 · 상한 목록 끝 걸음 면제 · 자리 모르는 센 오류 · KE 틀 읽기 오류의 자리 셈 (N1 ii) | test_80 (외톨이 `j` · `K` · `W_b` 기록 · 다른 걸음의 실패 · 상한 목록 · 자리 없이 센 오류 · KE 읽기 MemoryError 하위) |
| Z03 · Z04 · Z05 · Z06 · Z10 · Z11 · Z14 | 관측 · 커널 합 대조 · +inf 원인 · −inf 제외 · 실패 걸음의 관측 합 면제 · 커널 셋 중 하나만 유한 · 걸음 기록 모음 (N1 i) | test_79 (B1a · B1b · 커널 둘만 NaN · 자리 기록된 실패 걸음) · Z06 은 test_87 (H7) 도 |
| Z15 – Z20 | 관측 잎: 사유 · KE 비 · ULP 비 (센 오류 · `K_before` = 0) · 최대 위치 · 모든 잎 받음 (N1 iii) | test_81 |
| Z21 · Z22 · Z23 | 반환 비-float 잎: 사유 · `domain_exit_info` · per-disk `exit_step` · `exit_phase` (N1 iv) | test_82 |
| Z24 · Z25 · Z26 · Z27 · Z29 · Z30 | 옛 핀 첫 판 거부 · 핀 대조 · 안내 · 거부될 교체를 가리키는 힌트 · 두 CLI 줄의 안내 (N2) | test_83 |
| Z28 | 힌트가 허락되는 교체도 가리키지 않음 (N2) | test_75 |
| Z31 – Z37 | `\Z` → `$` (정상 null 다섯 · 메시지 둘) (N4) | test_84 |
| Z38 – Z42 | 정수 형 검사 끔 · bool 받음 · 최대 위치 · 실제 호출 수 · 단계 호출 수 (N5) | test_85 |
| Z43 – Z46 | 요약 표지 (TECH 요약 · 판정 요약) · 첫 판 FAIL 표지 · 표지 없는 팔의 빈 목록 (N6) | test_86 |
| **Z13 (살아남음)** | `observer_steps_located` 의 '버림 > 0 이면 자리 모름' 조건 끔 | — 같은 동작 (아래) |

- **Z13 = 관측기가 쓴 영수증에서는 겹치는 조건**: 관측기는 센 오류마다 자리 기록을 남기거나 버림 수를 올린다 (`_extra` · `wrap` 의 `on_step` 실패) — 자리 없이 세는 것은 DWELL 끝 KE 틀 읽기 하나 (그리고 기록 도우미 자체 실패).  그래서 버림 > 0 이면 '센 수 = 자리 기록 수 + KE 읽기 오류' 가 이미 깨져 '자리 앎' 이 거짓이다.  조건이 가르는 것은 손으로 만든 어긋난 셈 (자리 기록 1,000 + 버림 1 + KE 읽기 오류 + 센 수 1,001) 뿐이고, `extra_failures_check` 는 '자리 기록 수 + 버림 ≤ 센 수' · '버림 > 0 이면 자리 기록 = 상한 1,000' 만 보므로 그 어긋남 자체를 잡는 셈 대조는 없다 (v2.1 부터 · [추론 · 코드 읽기]).  그 입력에 기대값을 박는 시험은 어긋난 영수증의 부류를 못 박는 일이라 더하지 않았다 — 조건은 뜻 ('자리를 잃은 실패가 있으면 걸음 면제를 못 정함') 대로 남김.

### 14-5 알려진 한계 · 해석 질문 · [미확인]

1. **N3 (고치지 않음)**: `on_step` 첫머리 (`_stats` · 단계 호출 수 +1 전) 의 MemoryError = TECH-도구 (`CROSSCHECK:calls_by_phase…`) — 등록 L343 "`MemoryError` 포함 — 어디서 났든" 과 어긋남 · v2.1 §13-6 4 와 같음 · `cx_observer` S4 출력 그대로.
   - ⛔ **대체됨 12-21 (v2.4 묶음 2 · `v24/b2_notes.md` §7 · 위 문장은 그대로 둠)**: 고침 (`R3RC-P301` · `R3PA-P201`) — 자리 확인 on_step 실패는 자기 호출을 설명한다 → TECH-자원.
2. **N7 (고치지 않음)**: 다시 돌리기 허락 = 소프트웨어 열쇠 4 칸 · 결정론 FAIL 대조 = 환경 열쇠 6 칸 (BLAS 코어 · CPU 모델 포함) → CPU 만 다른 다시 돌리기의 같은 비트 TECH-팔 두 번 = `3B0_R3_TECH_HOLD` (FAIL 아님) · OS · 모듈은 열쇠에도 기록에도 없음 (`cx_env` a 줄 그대로).
3. **B5 (고치지 않음)**: 코어 결과 없는 예외 영수증은 core_return 기록 경로를 대조할 저장 결과가 없다 (덧붙인 `no_such_key` 받음 · 앞에 붙인 `I_pinch` 가 동일성 첫 기록을 바꿈) · v2.2 는 비-float 잎 (N1 iv) 만 결과 없이도 거부.
4. **B3 `adhesion.T_coh` (고치지 않음)**: float 정상 null 잎 (`adhesion.T_coh` · `T_coh_over_dt_eff` · 비율 칸) 을 가리키는 반환 기록은 정직한 NaN 과 겉이 같아 못 가름 → TECH-팔 그대로.
5. **v2 · v2.1 한계 (§12-8 · §13-6) 그대로** — `R3PA-P302` (첫 기록 동일성) · `P304` (`nonfinite_dropped` · 5,000 자름) · `P305` (시험 공백 X03 · X17 · X18) · P201 · P101 남은 것.  §13-6 6 가운데 두 문장은 v2.2 에서 바뀜: "환경이 바뀌었는데 도구도 고쳐야 하는 팔은 길이 없다" → 길이 없는 것은 그대로지만 (등록) 이제 일 전에 거부 + 안내 (N2) · "FAIL 이 서 있다는 표지는 … 요약 팔 표 (칸 고정) 에는 없다" → 요약 `env_notes` 에 있음 (N6).
6. **v2.2 규칙의 경계 (새)**: (가) 사슬은 걸음 안의 칸 집합만 본다 — 기록 종류 (`nan` · `+inf` · `−inf`) 의 맞물림은 보지 않음 · (나) `W_b` 기록 ⇒ `j` 기록은 요구하지 않음 (`W_b` 는 속도 쪽으로도 비유한) · `w_blade` 기록 ⇒ 위 기록도 요구하지 않음 (유한 피연산자의 넘침) · (다) `w_blade` −inf ⇒ 커널 `cum_D_c` null 은 대조하지 않음 · (라) 관측기 오류에 자리를 모르는 것이 있으면 (자리 기록이 상한 1,000 에서 잘림 · 기록 도우미 실패) 관측 쪽 사슬 · 합 대조를 하지 않음 — 그 영수증은 어차피 TECH-자원 / TECH-도구 · 커널 합 대조는 함 · (마) 자리 기록된 실패 걸음 · 상한 목록 끝 걸음 면제 · (바) 잎 규칙의 너그러운 쪽 (§14-1 결정 3) · 시리즈 bin 수 `n` 의 정수 형은 따로 보지 않음 · (사) N5 형 검사 = 관측 보고의 있는 키만 · 다른 자리의 `_int` (정수 값 float 받음) 그대로 · (아) `--env-change-check` 거부 줄의 사유 목록은 앞 넷만 (기존 꼴) · (자) `pin_note` 는 `env_notes` 밖.
   - ⛔ **대체됨 12-21 (v2.4 묶음 2 · `v24/b2_notes.md` §7 · 위 문장은 그대로 둠)**: (가) 기록 종류를 읽는다 (`step_kind_problems` · 면제 전에) · (다) `w_blade` −inf 옆 커널 `cum_D_c` 유한 = `W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE` · (나) 는 그대로.
7. **해석 질문 (도구 읽기 그대로 · 재확인 반박 요청에 넣을 것)**:
   - (a) 다시 돌리기의 '같은 환경' = 소프트웨어 열쇠 4 칸 (CPU · 노드 차이 허용).  지지 = L363 "(계산 서버의 OS · 모듈 · Python · NumPy · BLAS 판이 바뀌어 기록된 열쇠로 돌릴 수 없음)" — 환경 교체 사유에 CPU 없음.  반대 = 재생 대조 절의 L368 "열쇠 = Python · NumPy · BLAS 이름 · 판 · **BLAS 코어** … · **CPU 모델**" 을 L341 "같은 입력 · 같은 환경으로" 의 열쇠로 읽으면 CPU 도 같아야 함 (N7 과 같은 자리).
   - (c) 다른 소프트웨어 열쇠의 다시 돌리기에서 난 FAIL = FAIL 이 섬 (OK 는 TECH-도구 · 비대칭).  가까운 근거 = L358 "결과를 본 사람이 FAIL 을 TECH 로 (또는 거꾸로) 옮기지 않는다" · L357 "다른 환경에서 난 오류끼리는 같은 TECH-팔의 반복 (FAIL) 으로 묶지 않는다" (결정론 FAIL 만 막음).  반대 = L350 "실행 기록과 영수증의 모순 · 원인으로 설명되지 않는 결측 … TECH-도구로 가장 앞선다" — 등록 밖 한 팔 환경 교체를 그 부류로 보면 TECH-도구.  v2.2 는 부류를 두고 표지만 요약에 옮김 (N6).
   - (e) 환경 교체와 도구 수정이 둘 다 필요한 팔: L357 · L363 을 잇는 문장이 없다 → 등록에 길 없음 = 1저자 몫 (재확인과 같은 읽기) · v2.2 = 일 전 거부 + 안내 (N2).  (b) · (d) 는 재확인이 등록 근거로 지지 — 그대로.
8. **[미확인]**: 무거운 test_39 (18 · 24 · 36 · 48c × 200 걸음 감싸개 비트 같음) 를 이번에 돌리지 않음 — v2.2 는 관측기 · 감싸개 경로를 바꾸지 않았고 (AST: 바뀐 함수 일곱에 없음) 12c 감싸개 비트 같음 test_38 은 가벼운 묶음에서 통과 → 영향 없다고 봄 [추론] · 동결 r2 회귀 시험 (`scripts.test_coating_mpm_stage3b_r2`) 안 돌림 (r2 · 코어 blob 같음) · 정직한 관측기가 B1–B4 꼴을 낼 수 없다 = 코드 읽기 [추론] · 새 규칙과 실제 관측기 출력의 맞물림 증거 = test_80 의 실제 관측기 대조 (가짜 투영 10 호출 · NaN · ±inf · K 읽기 MemoryError → 자기 기록 12 줄 ↔ 자기 보고 모순 0) 와 `cx_observer` 12c 연기 뿐 — 큰 격자 · s404 에서 비유한이 나는 실제 런의 기록은 본 적 없음 · 서버 · Slurm · 등록 런 0.
   - ⛔ **정정 (v2.3 · 12-17 · 위 문장은 그대로 둠)**: 위의 "정직한 관측기가 B1–B4 꼴을 낼 수 없다 = 코드 읽기 [추론]" 은 신호 아래서 틀렸다 (v2.2 재확인 `v22/recheck_20261217/REPORT.md` §5 동의하지 않는 점 1 · RC2-01 = `R3R2-P201`).  신호 (`TerminationSignal` · `KeyboardInterrupt` = BaseException) 는 감싸개의 `except MemoryError` · `except Exception` (L1012–L1021 · v2.2 · v2.3 같은 줄) 을 지나므로, 마지막 투영 호출의 기록 도중에 끊긴 정직한 관측기는 외톨이 `j_bn` / `j_bt` (B2a · B2b 꼴) · 외톨이 `K_before` (B1c 꼴) · 유한 관측 합 옆의 비유한 `w_blade` (B1a · B1b 꼴의 관측 쪽 · 코어 결과 없음) · 앞 최대의 ULP 비 옆의 `K_before` 0 (B4 의 ULP 꼴 · 최대 갱신 도중 · test_90) 을 낸다.  B3 (`domain_exit_info` 반환 기록) · B4 의 정수 위치 (`max_at_phase_step`) 기록 꼴은 그래도 생기지 않는다 (test_89 '그대로').  → v2.3 = §15-1.  위 문장은 관측기 오류 (센 오류 · 자리 기록) 와 끝난 호출에는 맞다.
      - ⛔ **대체됨 12-21 (v2.4 묶음 2 · `v24/b2_notes.md` §7 · 위 문장은 그대로 둠)**: L484 의 문장과 이 정정의 끝 문장 ('위 문장은 관측기 오류 (센 오류 · 자리 기록) 와 끝난 호출에는 맞다') 도 v2.4 에서 바뀐다 — 자리 확인 on_step 실패는 자기 호출을 상 호출 수 · 양의 j 수 · 최대 j · PINCH / DWELL 표본 앞에서 멈출 수 있다 → v2.3 TECH-도구 (`CROSSCHECK`) → v2.4 TECH-자원.
9. **남은 것 (본 세션 몫)**: 원장 등재 (재확인 N1–N7 · 이 처분) · Codex 한 창 재확인 (v2.2 · 해석 질문 (a) · (c) · (e)) → GO 뒤 r2 HOLD 봉인 확인 · 발사 전 점검 → 1저자 발사 승인.  원장 · 진행 기록 · CLAUDE.md 는 이 작업에서 손대지 않음.

### 14-6 확인 (이 컨테이너 · 한 번에 한 프로세스 · 수치 스레드 1 · `python3 -B`)

| 확인 | 결과 |
|---|---|
| 가벼운 시험 `S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3` | 89 돌림 · OK (건너뜀 1 = test_39) · 69 s (README 마지막 손질 뒤 다시 돌림) · 실패 · 오류 0 · test_38 (12c 감싸개 비트 같음) 포함 (`v22/checks/light_suite_v22.txt`) |
| 무거운 test_39 | 돌리지 않음 (§14-5 8) |
| `--plan` · 도구 `--check` | rc 0 · 3,067 B · 3,437 B · 둘 다 v2.1 출력과 sha256 같음 · `CHECK_R3_OK` · `frozen_pins_ok` · `locked_3a_3b_ok` · `engine_sources_ok` · `env_key_complete` 참 · `locked_core_files` 15 · 오류 0 (`v22/checks/checks_v22.txt`) |
| 생성기 `--check` | `CHECK_OK` · 핀 20 · 실행기 md5 `66e0ba92…` |
| 실행기 `PINNED_SHA256` 20 줄 ↔ 파일 | `sha256sum -c` 20 / 20 OK · v2.1 대비 바뀐 줄 = 드라이버 한 줄 (블록 = 그 줄 + md5 게이트 줄) |
| 동결 · 의존 16 (잠긴 코어 15 + C-0 드라이버) | git blob 이 v2.1 기준 커밋 · v2.1 작업 커밋 · HEAD · 작업 파일에서 같음 · sha256 앞 16 자리가 재확인 기록과 같음 — 16 / 16 (`v22/checks/frozen_blob_compare_v22.txt`) · 등록 sha256 `e75a0ef7…` · `docs/data/` · 원장 · CLAUDE.md · 생성기 차이 0 |
| AST 대조 (v2.1 ↔ v2.2) | `v22/checks/ast_compare_v21_v22.txt` (`ast_compare.py`) — §14 머리 |
| 재확인 반례 다시 돌리기 | 8 / 8 rc 0 (§14-2) |
| 변이 | 210 / 211 · 살아남음 Z13 = 같은 동작 (§14-4) |
| 위생 | 새 · 바뀐 파일 · 커밋 글 본문 (끝 두 줄 = 지시받은 공동 저자 · 세션 꼬리 밖) 에 주소 · 계정 · 포트 · 사람 이름 · 집 절대 경로 · 모델 이름 없음 (grep · 리포 밖 보고 = `<scratch>` 표기) · 작업 트리 `__pycache__` 남김 0 (`git status --porcelain --ignored`) |

### 14-7 지문 (v2.1 → v2.2) [⚠ v2.3 = §15-7]

| 파일 | v2.1 | v2.2 |
|---|---|---|
| 도구 `scripts/coating_mpm_stage3b0_r3.py` sha256 | `22ca8ce1aca4a4c32378cb1661ce2e50be6a50a2291c5a364a072e2c0fd7cd9f` | `1ba3292b7f69c1f95c28e954d7b6e8ec735bf28c190010b282bd8da1d9e8ced1` |
| 실행기 `r3_run.sh` sha256 · md5 (블록의 md5 게이트) | `8b2793d3b80d1b5a72818e61e6e7b7b919f057e3bc18aa95ecf2d266e7111754` · `7c729a586182b8b3ba383e26cb487c5d` | `05cd57c57875040e010cb3ce888acb772d2466ef39cf145c1e6614ec6943670e` · `66e0ba92036679a126ebb1bd013a6930` |
| 블록 `r3_block.txt` sha256 | `9e811b8aa4d78a3e116587c44293a4359355655c6b53a8c432961e04e7dad2da` | `3f03ccc2cf5a44a5127cba9c69150eeea120a221f5efe488c7f4d2d0f13a30f0` |
| 생성기 `scripts/make_coating_stage3b0_r3_block.py` sha256 | `0899f7bcb2d55c10ec965d4200e44d9a90f2998ba8950499bfc16031ebb955fe` | 같음 |
| 시험 `scripts/test_coating_mpm_stage3b0_r3.py` sha256 (개수) | `14fad4a9291769926f6737e5f956dfc0271e579e5e09b8f902f07525ac0a1987` (79) | `b870aa59e7a8efcb4c4833c396e9cd50378b03f3333a05b02226fe31f2ca87cd` (89) |
| 변이 하네스 `mutation/run_mutations.py` sha256 | `03f486142b7aeb6807c86be448b9b37f1121b8df3f79662f8e41bfa6d51b7a25` | `bb70d9e8fa7c61c3770c3ed4cbd1230f87ff9ae8ebdd24788d39a227ef30a61c` |

- **도구 sha256 을 품은 산출물** = 실행기 (`PINNED_SHA256` 의 드라이버 줄) · 블록 (같은 줄 + 실행기 md5 게이트) — 생성기를 **인자 없이** 돌려 다시 씀 (구현 커밋 ② · ③ · ④ 각각 · 손으로 고친 줄 0) · 생성기 `--check` 통과.  ⚠ §13-8 의 "생성기 `--write` 로 다시 씀" 은 없는 인자 — 생성기는 인자 없이 돌리면 쓰고 `--check` 는 대조만 한다 (§13-8 본문은 역사로 그대로 둠).
- 옛 (v2.1) 지문을 적은 기록은 역사로 그대로 둠: 이 README §13-8 · `v21/` 아래 · `v22/tests_first_red_20261217.md` 머리 (그 커밋의 도구 = v2.1).  원장 `docs/reviews/findings.json` 은 손대지 않음.
- 실행기 명령 · 도구 CLI 그대로 (새 인자 없음) — 바뀐 것은 `--rerun-check` · `--env-change-check` 거부 줄 (힌트 · `guide=…`) 과 `--env-change-check` 의 옛 핀 거부 (N2).

## 15. 도구 v2.3 (12-17 · v2.2 독립 재확인 `RC2-01`–`RC2-04` 처분 · 개발 자료 · 판정 아님)

> **⛔ 12-18 Codex 한 창 재확인 COAT3B0R3-TOOL-V23-1217 (리뷰 핀 `edc1aa0b2` · 반입 `b916cbc18`) = HOLD** — 판정문 `docs/reviews/codex_review_coat3b0r3_tool_v23_20261217.md` · 새 P1 6 (`R3V23-P101`–`P106`) · P2 2 · P3 1 · 지난 R3T 20 중 닫힘 14 · 부분 6 · 공식 회귀 95/95 · 동결 r2 11/11 · **v2.3 은 동결 · 발사하지 않는다** · 고침 계획 = `docs/reviews/coating_stage3b0_r3_tool_v24_plan_20261218.md` (✅ 1저자 12-18 *"v2.4 권고대로"*).
> **근거**: v2.2 독립 재확인 (12-17 · 대상 = v2.2 도구 sha256 `1ba3292b…` · 보고 = `v22/recheck_20261217/REPORT.md` · 반입 기록 = 같은 폴더 `README.md`) — 새 지적 넷 = 원장 이름 `R3R2-P201` (RC2-01 · 원장 P2 · 보고 등급 P3 = N3 선례 · 보고 자신이 "부류 규약만 보면 P2" · 반입 기록: v2.2 가 만든 회귀이고 등록 L343 의 정직한 흐름 (신호 = TECH-자원 · 한 번 다시) 을 막는다) · `R3R2-P202` (RC2-02 · P2) · `R3R2-P203` (RC2-03 · P2) · `R3R2-P301` (RC2-04 · P3).  범위 = 본 세션이 맡긴 지시 (1저자 12-17 "ㄱㄱ" 는 본 세션이 전한 말 · 원문 [미확인]): v2.3 에서 P201 (신호로 끊긴 마지막 호출 · 최대 갱신 꼴 포함 · 좁게) · P202 (안전한 두 규칙만) · P301 (시험 공백 셋) 을 고치고, P203 · N3 · N7 · B5 · `adhesion.T_coh` 는 고치지 않는다 (§15-5).  시험 먼저 기록 `v23/tests_first_red_20261217.md` · 반례 다시 돌리기 `v23/recheck_rerun/` (`README.md` · 출력 `out/` · 줄 차이 `v23/recheck_rerun/out/diff_v22_v23.txt` · 바이트 대조 `v23/recheck_rerun/out/compare_v23.txt` · 탐침 `probe/`) · 확인 기록 `v23/checks/`.
> **커밋 (제목 · 차례대로)**: ① `b610834ef` "Coating r3 tool v2.3: tests first for the v2.2 recheck (RC2-01 RC2-02 RC2-04)" (test_89–94 · 적색 기록) → ② `c473c8820` "Coating r3 tool v2.3: signal-cut last call waived, per-disk return leaves checked" (드라이버 +66 −1 · 실행기 핀 줄 · 블록) → ③ `117be3532` "Coating r3 tool v2.3: README section 15, evidence, fingerprints, mutation round 8" (이 절 · 증거 · 지문 · 변이 8 회차 하네스와 결과 · 변이 목록을 쓰다 드러난 가드 둘의 시험 입력 · 시험 파일 머리 설명의 등급 — 도구 무변경).  실행기 `r3_run.sh` · 블록 `r3_block.txt` 를 ② 에서 바꾼 이유 = 실행기가 드라이버 sha256 을 핀으로 품는다 (`PINNED_SHA256`) — 생성기를 인자 없이 돌려 다시 씀 · 손으로 고친 줄 0.
> **커밋 표기 (본 세션 12-17)**: 위 sha 는 본 가지 (`claude/sdcp-dem-manuscript-si-pqwtv8`) 의 것이다 — 고친 조수의 임시 가지에서 `cherry-pick -x` 로 옮겼고 (patch-id 3/3 같음), 원래 sha 는 각 커밋 본문의 "cherry picked from commit" 줄에 있다.  세션 검증 = `v23/session_verify_20261217.md`.
> **지위**: 등록 런 0 · 서버 접속 0 · 실제 제출 0 (가짜 Slurm 만) · 이 컨테이너 MPM = 기존 시험의 연기 (s202 · s101) + 재확인 스크립트 `cx_observer` · `cx_v22_smoke` · `cx_v22_rc01_suite` (와 v2.2 고친 사람의 다시 돌리기 `cx_observer_v21`) 의 12c 연기 (s202 · PINCH 6 걸음) 만 · **s404 적분 0** (모듈 지킴 = test_63 · 새 시험 열은 실제 관측기를 가짜 투영 · 작은 단계표로 부름 = MPM 적분 0) · 신호는 모두 프로세스 안에서 raise (`drv.TerminationSignal` · `KeyboardInterrupt` · OS 신호 0).  무거운 test_39 · 동결 r2 회귀 시험은 이번에 돌리지 않음 (§15-5 [미확인]).  §0–§14 본문은 그대로 (머리 네 곳 — §7 시험 수 · §12-9 · §13-8 · §14-7 지문 — 에 §15 가리킴만 더함 · §14-5 8 아래에 ⛔ 정정 줄 하나 · 옛 문장 그대로).
> **바뀌지 않은 것**: 등록 문면 (sha256 `e75a0ef7…` · `test_50`) · 문턱 · 정의 · 팔 9 · 시드 (관문 s404 · probe s202) · dt 비트 · 걸음 · 판정 이름 · 우선순위 — `--plan` · `--check` 출력이 v2.2 출력과 **바이트 같음** (3,067 B `de21184e…` · 3,437 B `54ef8bb3…`) · 도구 모듈 상수 (최상위 이름 대입 · AST · `v23/checks/ast_compare_v22_v23.txt`) v2.2 136 개 모두 같은 식 · 더한 4 (`_FINITE_RETURN_LEAF_RE` · `_PER_DISK_SEP_LEAF_RE` · `UNSEPARATED_CATEGORIES` · `SIGNAL_EXCEPTION_TYPES`) · 최상위 함수 · 클래스 163 개 중 162 개 같음 (바뀐 하나 = `record_receipt_problems` · 더한 둘 = `signal_cut_step` · `unseparated_disk_leaf` · 관측기 `R3Observer` · 감싸개 · `run_r3_arm` · 워커 · `classify_attempt` 무변경) · 새 사유 코드 둘 (`RETURN_RECORD_AT_FINITE_ONLY_LEAF` · `RETURN_RECORD_AT_UNSEPARATED_DISK_LEAF` · 앞머리 `NONFINITE_RECORD_CONTRADICTS_RECEIPT:` = TECH-도구 · v2.1 · v2.2 와 같은 길) · 영수증 · 요약 · 실행 기록 · probe 스키마 · CLI 그대로 · 생성기 무변경 · 동결 · 의존 16 + 등록 초안 = 17 의 git blob 같음 (§15-6) · 원장 · 진행 기록 · CLAUDE.md 무변경.

### 15-1 고친 것 ↔ 등록 근거 ↔ 자리 ↔ 닫은 시험

등록 근거의 줄 번호 = 등록 v0.4 §6-4 (§14-1 과 같은 줄 · L342 TECH-도구 (출처 불명) · L343 TECH-자원 = "`TIME_LIMIT` · 메모리 부족 · 노드 중단 · 잡 취소" → 그 팔만 같은 입력으로 한 번 다시 · L346 먼저 가르기 1 의 종료 원인 (… 신호 …) · L347 자원 중단 → TECH-자원 · L348 그 원인에서 생긴 결측 · 파생 비교 (관측 합 = 커널 합 등) → TECH-도구로 올리지 않는다 · L350 모순 · 원인으로 설명되지 않는 결측 → TECH-도구 · L352 정제 전 기록 (정제기는 비유한 float 만 `null`) · L353 읽는 자리 · L355 정상 null 목록).  코드 줄 = v2.3 도구 `scripts/coating_mpm_stage3b0_r3.py` · 커널 `scripts/coating_mpm_stage3b.py` (무변경) [코드 읽기].

| 항목 (원장 · 재확인) | 고친 것 | 등록 근거 | 자리 | 닫은 시험 |
|---|---|---|---|---|
| `R3R2-P201` (RC2-01 · S3 · S4 · S5 · S8 · 보고의 '변형' = 최대 갱신 도중) | **신호로 끊긴 마지막 호출 = TECH-자원 (v2.1 판정으로 돌아옴)** — 영수증의 예외 형이 `TerminationSignal` (워커의 SIGTERM 처리기) 또는 `KeyboardInterrupt` 이고 코어 결과가 없을 때만 (`signal_cut_step`): 잘린 걸음 = 관측 보고의 `real_projection_calls` (없거나 형이 틀리면 걸음 기록의 가장 큰 걸음).  그 한 걸음의 걸음 기록을 사슬 · 관측 합 대조에서 뺀다 — 단 그 걸음의 기록이 한 호출 사슬의 앞부분이 될 수 없는 꼴 (`j_bn` / `j_bt` 기록 + `w_blade` 기록 + `W_b` 기록 없음) 이면 빼지 않음.  그 걸음이 쓰던 단계 최대 (`max_at_step` = 잘린 걸음) 의 `ulp_ratio_at_max` 기록은 '센 오류 있음' 의 잎 규칙 (`K_before > 0` 조건을 풂 · 최대 위치 `max_at_phase_step` 은 요구) 으로 읽음.  그 밖 규칙은 모두 그대로 | L343 TECH-자원 (`TIME_LIMIT` · 노드 중단 · 잡 취소 — 스케줄러의 SIGTERM 은 워커에서 `TerminationSignal` · 도구는 v1 부터 신호 예외를 TECH-자원으로 읽음 = `classify_exception` L1474 · 재확인 기대와 같음) · L346 (종료 원인 … 신호 …) · L347 (자원 중단 → TECH-자원) · L348 (그 원인에서 생긴 결측 · 관측 합 = 커널 합 같은 파생 비교 → TECH-도구로 올리지 않는다) · L353 읽는 자리 · L350 (TECH-도구 = 원인으로 설명되지 않는 것만) | `SIGNAL_EXCEPTION_TYPES` · `signal_cut_step` · `record_receipt_problems` (잘린 걸음 L2281 · 잘린 최대 L2282–L2284 · 관측 잎 L2323 · 사슬 면제 L2329–L2333) · 식: 감싸개 L1005 (투영) → L1006 (호출 수 +1) → L1013 (`on_step`) · 신호는 감싸개의 `except MemoryError` · `except Exception` (L1014–L1021) 을 지나 `run_r3_arm` 의 L1599 에서 잡힘 · `on_step` 기록 차례 L1071–L1082 · 최대 갱신 L1095–L1102 | test_89 · test_90 · test_91 ⛔ **대체됨 12-21 (v2.4 묶음 2)**: 대체 고르기 제거 · 면제는 IN_STEP · `steps_done` · 자리 · KE 2n · 상별 수에 묶임 (`v24/b2_notes.md` §2) |
| `R3R2-P202` (RC2-02 · `cx_v22_chain` C1 · C2) | **원판별 반환 잎 두 규칙 (안전한 둘만)** — (ii) 어느 원판이든 `per_disk_separation[i].separation_time` 을 가리키는 `core_return` · `r2_return` 기록 = `RETURN_RECORD_AT_FINITE_ONLY_LEAF` (경로만으로 · 코어 결과 없는 예외 영수증에서도) · (i) 저장된 팔 결과에서 그 원판의 범주가 ATTACHED · DOMAIN_EXIT · UNOBSERVED 인데 그 원판의 `separation_*` 잎 (또는 그 성분 `[k]`) 을 가리키는 기록 = `RETURN_RECORD_AT_UNSEPARATED_DISK_LEAF` (코어 결과가 있을 때).  대조: SEPARATED 원판의 `separation_com_v` 성분 NaN · `separation_ke` NaN 과 그 기록 = 받음 (TECH-팔 그대로 · 두 판 = 결정론 FAIL).  규칙 차례 = 비-float 잎 (v2.2) → 저장 값이 null 아님 (v2.1) → (ii) → (i) | L352 (정제기는 비유한 float 만 `null`) · L355 정상 null 목록 · L342 출처 불명 · L350.  커널: 분리 칸은 그 원판의 분리 사건에서만 채움 (L1607–L1616) · 다른 범주 = 모든 분리 칸 None (L1747–L1784) · `separation_time = float(sim_time)` · `sim_time` = 0.0 (L1005) 에 단계표의 고정 dt 만 더함 (L1236 · L1269) → 어느 원판이든 유한 | `_FINITE_RETURN_LEAF_RE` · `_PER_DISK_SEP_LEAF_RE` · `UNSEPARATED_CATEGORIES` · `unseparated_disk_leaf` · `record_receipt_problems` (L2316 · L2319) | test_92 · test_93 |
| `R3R2-P301` (RC2-04 · 재확인 변이 M14 · M15 · M17) | **시험만** — M14 (`ratio_max_b` 를 비유한이 될 수 있는 잎에서 뺌 = 정직 기록 거부) 의 정직 대조 (실제 관측기 · `w` 1e-15 · 에너지 눈금 5e-324 → `la_b_ratio` +inf) · M15 (양수 `j_bn` 0 인 단계의 `max_jbn` 기록) · M17 (DWELL 창 첫 걸음 3,340 전 호출 3,339 의 `P_dwell` 기록) 의 입력.  도구 동작은 v2.2 부터 맞음 (test_94 는 v2.2 에서도 통과 · 옳은 이유로 실패함 = 변이 U30–U32 · §15-4) | §14-1 N1 (iii) 과 같은 근거 (L355 · L342 · L350) | `observer_leaf_can_be_nonfinite` (무변경) | test_94 |

**구현 결정 (선택 · 이유)**:
1. 재확인의 고침 방향 [제안] "그 영수증의 관측기를 '깨끗' 으로 보지 않는다" 는 영수증 전체에 쓰지 않음 — '깨끗' (센 관측기 오류 0) 을 끄면 ULP 잎 규칙과 DWELL 창 대조 (`DWELL_WINDOW_IMPULSE_BUT_P_DWELL_FINITE`) 가 모든 걸음에서 풀린다.  DWELL 대조는 끊겨도 맞다: `on_step` 은 충격을 `dwell_ps` 에 넣고 (L1066) 나서 `j_bn` 기록을 쓴다 (L1073) — 창 안 `j_bn` 기록이 있으면 그 값은 이미 `P_dwell` 의 평균에 들어 있다.  그래서 풂은 잘린 걸음 하나와 그 걸음이 쓰던 최대에만.
2. 앞부분 규칙: 한 호출의 기록 차례 = `j_bn` · `j_bt` · `K_before` · `K_after` (L1071–L1073) → `W_b` (L1079) → `w_blade` (L1081) → 관측 합 (L1082).  `j` 가 비유한이면 `W_b` 도 늘 비유한 (§14-1 N1 ii) 이고 `w_blade` 보다 먼저 적히므로, `j` + `w_blade` 인데 `W_b` 없음은 어느 끊김에서도 생기지 않는다 → 면제 안 함 (U09).  다른 조합 (외톨이 `K_*` · `W_b` · `w_blade` · `j` + `K_*` 등) 은 끊긴 앞부분이거나 완결 호출의 정직한 꼴 (§14-5 6 (나)) 이라 막지 않음.  기록 종류 (`nan` · `±inf`) 는 보지 않음 (§14-5 6 (가) 와 같음).
   - ⛔ **대체됨 12-21 (v2.4 묶음 2 · `v24/b2_notes.md` §7 · 위 문장은 그대로 둠)**: 면제 전에 기록 종류를 읽는다 (`step_kind_problems`).
3. 잘린 걸음 = `real_projection_calls`: 감싸개는 투영이 돌아온 뒤 호출 수를 올리고 (L1006) 그다음 `on_step` 을 부른다 (L1013) → `on_step` 안에서 끊기면 그 호출의 걸음 = 호출 수.  수가 있으면 기록에서 고르지 않음 (U05) · 없을 때만 가장 큰 기록 걸음 (U06 · U07).
   - ⛔ **대체됨 12-21 (v2.4 묶음 2 · `v24/b2_notes.md` §7 · 위 문장은 그대로 둠)**: 대체 제거 — 호출 수가 없으면 면제 없음 (test_89 의 그 하위 = TECH-도구 기대 · `v24/b2_notes.md` §4-1).
4. 잘린 최대: 갱신 차례 = `max_w_blade_positive` (L1096) → `max_at_phase_step` (L1097) → `max_at_step` (L1098) → `k_before_at_max` (L1099) → `w_b_at_max` (L1100) → `n_mass_nodes_at_max` (L1101) → `ulp_ratio_at_max` (L1102).  `max_at_step` 이 잘린 걸음이면 그 호출이 그 단계 최대를 쓰던 중이다 → 그 호출의 `K_before` (0 일 수 있음) 옆에 앞 최대의 ULP 비 (+inf 일 수 있음) 가 남는다 (test_90 의 최대 갱신 꼴 = 재확인 '변형').  `max_at_phase_step` 은 `max_at_step` 보다 먼저 쓰이므로 최대 위치 요구는 그대로 (U16) · 앞 걸음의 최대 · 다른 단계의 최대는 v2.2 규칙 그대로 (U13) · 신호가 없으면 잘린 최대도 없음 (U14).  양수 수 칸의 끊김 (`n_jbn_positive` L1058 → `max_jbn` L1060 · `n_w_blade_positive` L1092 → 합 L1093) 은 비유한 잎을 만들지 않고 수만 하나 크게 남기며, 그 수를 대는 교차 검사 (양수 줄 · 단계 호출 수) 는 코어 결과가 있을 때만 돈다 (`classify_attempt` 의 코어 결과 없음 → 반환 L2770) → 신호 영수증에 닿지 않음 [코드 읽기].
   - ⛔ **대체됨 12-21 (v2.4 묶음 2 · `v24/b2_notes.md` §7 · 위 문장은 그대로 둠)**: + `max_at_phase_step` = 잘린 자리 · 자기 상 · `n_w_blade_positive` ≥ 2 일 때만 ULP 잎 하나를 면제한다.
5. 다른 예외 · 코어 결과가 있는 영수증에는 면제 없음: 커널 `ArithmeticError` (신호 아님) · 관측기 밖 `MemoryError` (마지막 `on_step` 은 끝남) · 코어 결과 옆의 신호 기록 (모든 걸음이 끝남) 은 v2.2 그대로 TECH-도구 (test_89 '그대로' · U03 · U04).  실행 기록의 원인 (`SIGNAL`) 은 조건에 넣지 않음 — 영수증의 예외 형만 봄 (실행 기록 ↔ 영수증 원인 대조는 v2.1 그대로).
   - ⛔ **대체됨 12-21 (v2.4 묶음 2 · `v24/b2_notes.md` §7 · 위 문장은 그대로 둠)**: + IN_STEP 자리 결속 (실행 기록의 원인 `SIGNAL` 은 여전히 조건 아님).
6. P202: (ii) 는 경로만으로 (원판의 범주와 무관하게 유한 · 코어 결과 없이도) · (i) 은 범주가 필요해 코어 결과가 있을 때만.  같은 기록이 둘 다에 걸리면 (ii) 의 코드 (U27) · 비-float · 값 null 아님 규칙이 먼저 (v2.2 · v2.1 사유 그대로).
7. 바뀐 함수는 `record_receipt_problems` 하나 — 관측기 · 감싸개 · 팔 실행기 · 워커 · 판정 · 요약은 그대로 (§15-5 2 의 핀치 목록 꼴은 그래서 고치지 않음).

### 15-2 판정 경로가 바뀌는 곳 (v2.2 → v2.3 · 재확인 반례 다시 돌리기)

재확인 하네스 13 개 (바이트 그대로 · 공용 `_common.py` 만 이 폴더의 것) 를 v2.2 · v2.3 두 판 사본에서 돌린 출력 = `v23/recheck_rerun/out/` · v2.2 출력 = 재확인의 것 · 줄 차이 = `v23/recheck_rerun/out/diff_v22_v23.txt` (자세한 다시 돌리기 = 그 폴더 `README.md`).

| 반례 (스크립트) | v2.2 | v2.3 |
|---|---|---|
| S3 (`j_bn` 기록 뒤) · S8 (`blade_work_step` 입구 · `j_bn` 기록 뒤) · 실제 12c 연기 (`cx_v22_smoke`) | TECH_TOOL (`STEP_CHAIN_NO_W_B` · `STEP_CHAIN_NO_W_BLADE`) | TECH_RESOURCE (도구 사유 0 · `EXCEPTION:TerminationSignal:IN_STEP`) |
| S4 (`W_b` 기록 뒤) | TECH_TOOL (`STEP_CHAIN_NO_W_BLADE`) | TECH_RESOURCE |
| S5 (`w_blade` 기록 뒤 · 관측 합 갱신 전) | TECH_TOOL (`W_BLADE_NONFINITE_BUT_OBSERVED_SUM_FINITE`) | TECH_RESOURCE |
| R7 신호 예외 영수증 + 외톨이 `j_bn` (최소 관측 · 연기 관측 보고 · `cx_v22_smoke`) | TECH_TOOL · `FIX_TOOL_NEW_PIN` | TECH_RESOURCE · `RERUN_ONCE` |
| 대조 S0 (비유한 없음 · 신호 없음) · S1 (정직한 `j_bn` NaN · 끝까지) · S2 (`j_bt` NaN) · S7 (같은 자리 신호 · 유한 j) | FAIL · TECH_TOOL (`LOAD_FIELD_INVALID` · 연기 길이 · v2.1 과 같음) · TECH_ARM · TECH_RESOURCE | 줄 바이트 같음 |
| 묶음 (`cx_v22_rc01_suite`): R7 시도 1 = 신호 영수증 (외톨이 `j_bn` · 온 사슬 + 관측 합 유한) | `3B0_R3_TECH_HOLD` · R7 TECH_TOOL · `FIX_TOOL_NEW_PIN` · `--verify-out` rc 2 · 다시 거부 `NEXT_ACTION_FIX_TOOL_NEW_PIN` | `3B0_R3_TECH_HOLD` · R7 TECH_RESOURCE · `RERUN_ONCE` · `--verify-out` rc 0 · 같은 환경 다시 허락 (시도 2) |
| `cx_v22_smoke` · `cx_v22_rc01_suite` 출력 전체 | — | v2.1 출력 (재확인의 것) 과 바이트 같음 (`# VER` 줄 빼고 · `compare_v23.txt` 4) |
| C1 ATTACHED 원판 0 의 core 기록 `separation_ke` (`cx_v22_chain`) | TECH_ARM → 두 판 결정론 FAIL L | TECH_TOOL (`RETURN_RECORD_AT_UNSEPARATED_DISK_LEAF`) · `FIX_TOOL_NEW_PIN` |
| C1 … `separation_time` | TECH_ARM → 두 판 결정론 FAIL L | TECH_TOOL (`RETURN_RECORD_AT_FINITE_ONLY_LEAF`) · `FIX_TOOL_NEW_PIN` |
| C1 … `separation_step` · `separation_com_v` | TECH_TOOL (`RETURN_RECORD_AT_NON_FLOAT_LEAF` · v2.2) | 같음 |
| C2 묶음 (R7 core `separation_ke` 두 판) | `3B0_R3_HOLD` · 팔 FAIL · `--verify-out` rc 0 | `3B0_R3_TECH_HOLD` · 팔 TECH_TOOL · 요약 검증 통과 · `--verify-out` rc 2 |
| RC2-03 (가) F3 · F3b · (나) F4 · F4s 묶음 · F5 · (다) B6 · 정직 가능 F6 (`cx_v22_chain`) | TECH_ARM → 두 판 FAIL · 묶음 `3B0_R3_HOLD` rc 0 | 같음 (고치지 않음 · §15-5 1) |
| A1 – A7 · B1a – B4b · H 묶음 · C0 대조 · D1 – D11 · E1 – E3 · F1 · F2 (`cx_v22_chain` 나머지) | — | 줄 바이트 같음 |
| `cx_records` · `cx_suite` · `cx_env` · `cx_misc` · `cx_extra` · `cx_observer` · `cx_observer_loops` · `cx_v22_comv` · `cx_v22_m20probe` · v2.2 고친 사람의 `cx_v22_added` | — | 출력 바이트 같음 · `cx_v22_env2` 는 `# VER` 줄만 |

- 다시 돌리기 = 두 판 × 13 · 모두 rc 0 · 오류 출력 0 바이트 · 한 번에 하나 (`v23/recheck_rerun/out/harness_run_log.txt` · 판마다 합 v2.2 ≈ 11.9 s · v2.3 ≈ 11.4 s).
- 바이트 대조 (`v23/recheck_rerun/out/compare_v23.txt`): v2.2 사본 출력 = 재확인 출력 13 / 13 · 최종 시험 파일 사본 출력 = `out/` 13 / 13 · v2.2 고친 사람의 `v22/recheck_rerun/run_rerun.sh` (무변경) 를 v2.3 사본 안에서 = 커밋된 v2.2 출력 17 / 17 (v2.2 반례 줄의 회귀 0) · v2.1 ↔ v2.3 (신호 꼴 둘) 같음 · 탐침 p5 · p6 v2.2 = v2.3.

### 15-3 시험 전 → 뒤 (이 컨테이너 · Python 3.13.18 · NumPy 2.5.3 · §14-3 과 같은 판)

- **시험 먼저 커밋 ① (v2.2 도구)**: 95 개 돌림 · 통과 89 (옛 가벼운 88 + 새 test_94) · 건너뜀 1 (test_39) · **실패 시험 함수 5 = 새 test_89–93 (하위 23 · test_93 은 하위 없는 함수 하나로 셈)** · 오류 0 · 67.5 s (벽시계 67.8 s) · 새 열만 6 돌림 · 0.6 s (`v23/tests_first_red_20261217.md` 머리의 결과 줄 · 실패 표 = 그 §1 · test_94 는 v2.2 에서 통과 = §15-1 P301).
- **구현 커밋 ②**: 실행기 · 블록은 생성기를 인자 없이 돌려 같은 커밋에서 다시 씀 · 커밋 직후 가벼운 묶음 95 돌림 · OK (건너뜀 1) · 68.9 s (리포 밖 기록).
- **보강 (커밋 ③ · 도구 무변경)**: 변이 목록을 쓰다가 어느 시험 입력도 닿지 않는 가드 둘을 찾음 — 첫 변이 실행 (U01–U32 만 · 커밋 ② 의 시험 파일) 에서 U14 · U28 살아남음 (§15-4) → 입력 하나씩: test_89 '그대로 TECH-도구' (신호 없음 · 커널 예외 · `max_at_phase_step` 은 있고 `max_at_step` 은 없는 최대의 ULP 비 = 잘린 걸음도 잘린 최대도 없음 · U14) · test_92 단위 (ATTACHED 원판의 `separation_com_v` 가 저장된 목록 `[0.0, nan]` 일 때 성분 `[1]` 의 기록 = 커널의 None 과 다른 꼴 · U28).  최종 시험 파일을 v2.2 도구에서 돌리면 하위 실패 24 (U28 입력이 v2.2 에서 실패 · U14 입력은 v2.2 에서도 통과 = '그대로' 대조).  같은 커밋에서 시험 파일 머리 설명 · test_89 설명의 등급 글 (보고 P3 · 원장 P2) 과 test_92 하위 이름 하나 (`separation_ke` / `separation_time` 기록 — 실제 입력과 맞춤) 를 고침 (기대값 무변경).
- 하위 수 (커밋 ① → 최종): test_89 20 → 21 (TECH-자원 8 + '그대로 TECH-도구' 12 → 13 · 코어 결과 옆 신호 기록 포함) · test_90 4 · test_91 2 · test_92 12 → 13 · test_93 하위 없음 · test_94 5.
- **최종**: 시험 89 → **95** (새 test_89–94) · 가벼운 95 = **94 통과 + test_39 건너뜀** (`S3R3_SKIP_HEAVY=1` · 실패 · 오류 0 · README 마지막 손질 뒤 다시 돌림 = `v23/checks/light_suite_v23.txt` · 시간은 그 파일) · 무거운 test_39 = 이번에 안 돌림 (§15-5).
- 바꾼 옛 시험 0 (v2.2 까지의 시험 · 기대값 · 입력 그대로 · 새 도우미만 더함 · 적색 기록 §3).

### 15-4 변이 8 회차 (`mutation/run_mutations.py`)

- 목록 243 = v2.2 의 211 (글 그대로 · 모두 적용됨) + **U01–U32** (v2.3 가드마다 하나 이상 · U30–U32 = 재확인 변이 M14 · M15 · M17 과 같은 가드를 끈 것).  나열한 시험은 s404 를 적분하지 않는다.
- 목록을 쓰다 어느 시험 입력도 닿지 않는 가드 둘을 찾음 — 첫 실행 (U01–U32 만 · 커밋 ② 의 시험 파일 · 기준선 나열 시험 6 개 0.9 s) = **30 / 32 · 살아남음 U14 · U28** (`mutation/mutation_results_round8_first_20261217.jsonl`) → 시험 입력 하나씩 (§15-3 보강 · 도구 무변경) 뒤 전체 실행.
- **결과 (`mutation/mutation_results_round8_20261217.jsonl`) = 242 / 243 잡힘 · 살아남음 Z13 (7 회차와 같은 변이 · 같은 동작 · §14-4) · 적용 안 됨 0 · 변이 합 240.6 s** (기준선 = 나열 시험 76 개 통과 · 54.5 s).
- 하네스의 꼬리 기록은 600 자에서 잘린다 → U01–U32 를 하나씩 다시 걸어 실패 하위 이름을 다 모음 (`v23/checks/round8_fail_labels.py` · 출력 `v23/checks/round8_fail_labels.txt` · 32 / 32 rc 1 · 같은 사본 · 복원 확인).  아래 '옳은 이유' 는 그 출력에서.

| 변이 | 끈 가드 (항목) | 잡은 시험 (옳은 이유) |
|---|---|---|
| U01 · U02 | 신호 형 (`KeyboardInterrupt` · `TerminationSignal`) 을 신호로 안 읽음 (P201) | test_89 (`KeyboardInterrupt` 하위 · S3 · S4 · S5 · 외톨이 `K_before` · 외톨이 `w_blade` +inf · 호출 수 없는 보고 · 잘린 최대) · U02 는 test_90 (네 꼴) · test_91 (두 꼴) 도 |
| U03 · U04 | 아무 예외 영수증 · 코어 결과 옆 신호 기록도 면제 (P201 경계) | test_89 '그대로' (커널 `ArithmeticError` · 관측기 밖 `MemoryError` · 코어 결과 옆 신호 기록) · U03 은 test_90 (같은 기록을 커널 예외로 준 대조) 도 |
| U05 · U06 · U07 | 잘린 걸음 고르기 (호출 수 우선 · 없을 때 가장 큰 기록 걸음) (P201) | test_89 (U05 = 잘린 최대 · 앞 걸음 외톨이 `j_bn` · 앞 걸음 `w_blade` NaN 사슬 '그대로' · U06 · U07 = 호출 수 없는 보고) ⛔ **대체됨 12-21 (v2.4 묶음 2)**: 이력 표지 — U06 · U07 의 대체는 없어짐 · test_89 의 그 하위는 TECH-도구 기대로 바뀜 (`v24/b2_notes.md` §4-1) |
| U08 – U12 | 잘린 걸음의 사슬 · 관측 합 면제 · 앞부분 규칙 (P201) | U08 (면제 끔) · U10 (온 사슬 안 면제) · U11 (외톨이 `j` 안 면제) = test_89 · test_90 · test_91 · U09 (앞부분 아닌 꼴 면제 → '그대로' 하위) · U12 (외톨이 `w_blade` +inf 안 면제) = test_89 |
| U13 – U17 | 잘린 최대의 ULP 비 (P201) | test_89 (U13 앞 걸음 최대 · U14 신호 없는 최대 (보강 입력) · U16 최대 위치 없음 = '그대로' 하위 · U15 · U17 잘린 최대) · U15 · U17 은 test_90 (실제 관측기 최대 갱신 꼴) 도 |
| U18 – U21 | (ii) `separation_time` (P202) | test_92 (ATTACHED · DOMAIN_EXIT · UNOBSERVED · SEPARATED 원판 · 코어 결과 없는 예외 영수증 · U20 은 SEPARATED 대조 · 경계 하위도) · U18 은 test_93 도 |
| U22 – U29 | (i) 범주로 가르는 잎 (P202) | test_92 (U22 규칙 끔 = ATTACHED core · r2 기록 · DOMAIN_EXIT · UNOBSERVED 단위 · 성분 · U23 ATTACHED · U24 DOMAIN_EXIT · U25 UNOBSERVED · U26 SEPARATED 를 안 떨어진 것으로 = 대조 셋 · U27 사유 차례 · U28 성분 (보강 입력) · U29 범주를 원판 0 에서 읽음 = DOMAIN_EXIT · UNOBSERVED 단위) · U22 · U23 은 test_93 도 |
| U30 · U31 · U32 | 재확인 M14 · M15 · M17 (P301) | test_94 (M14 대조 · M15 · M17 하위) |
| **Z13 (살아남음)** | 7 회차와 같은 변이 (`observer_steps_located` 의 '버림 > 0' 조건) | — 같은 동작 (§14-4) |

- **재확인의 변이 목록 34 개 (M01–M34 · 글 그대로) 도 v2.3 에서** (`v23/recheck_rerun/mut_run_v23.py` · 최종 시험 파일 사본 · 대조 통과): **33 / 34 잡힘 · 살아남음 M20** (재확인이 직접 탐침해 같은 동작으로 받아들인 것 · 보고 §4 · §5 끝 · 그 변이에서 시험 rc 0) · 75.7 s · M14 · M15 · M17 = test_94 가 잡음 (옳은 이유: M14 대조 하위 `False is not True` · M15 하위 `[] != ['OBSERVER_RECORD_AT_NON_VALUE_LEAF']` · M17 하위 `True is not False` · `v23/recheck_rerun/out/mutations_v23.json`).

### 15-5 알려진 한계 · 질문 · [미확인]

1. **`R3R2-P203` (RC2-03 · 고치지 않음 · Codex 재확인 질문)**: 원인 기록 없이 합만 비유한 — (가) 관측 `sum_pos_blade_observed` NaN · 커널 합 유한 · 걸음 기록 없음 (F3 · F3b) · (나) 커널 합 셋 NaN · 관측 합 유한 (F4 · 묶음 F4s) · 커널 `sum_pos_blade` 만 NaN (F5) · (다) 위쪽 기록 없는 외톨이 `w_blade` NaN + null 합 (B6 · §14-5 6 (가) · (나) 의 경계) = TECH-팔 그대로 (두 판 = 결정론 FAIL · 묶음 `3B0_R3_HOLD`).  F6 (커널 `cum_D_c` 만 NaN · 부분 투영 항의 −inf 로 정직 가능) 은 TECH-팔이 맞다 (재확인과 같은 읽기).  고치지 않은 이유 [추정]: 거꾸로 규칙 ('합이 비유한이면 어떤 걸음에 `w_blade` NaN · +inf 기록') 은 기록 상한 뒤에 정직한 팔을 거부할 수 있다 — 관측기 `_nf` 는 목록이 `NONFINITE_CAP` (5,000) 에 차면 기록을 쓰지 않고 자기 `nonfinite_dropped` 만 올리는데 (L1035–L1040) 그 수는 관측 보고 (`report()`) 에 없고, 영수증의 `nonfinite_dropped` 는 합친 목록 (관측기 기록 + 정제 기록 + 관측 보고 훑기) 이 5,000 을 넘은 몫만 센다 (L1530–L1531) → 상한 뒤 걸음의 정직한 `w_blade` NaN 은 원인 기록도 버린 수도 영수증에 남기지 않는다 (`R3PA-P304` 의 자리 · §13-6 2 · 고치지 않음).  또 자리 기록된 K 읽기 실패 걸음 (관측기는 그 걸음의 `w` 를 계산하지 않음 · L1074–L1075) 에서도 커널 합만 비유한일 수 있다 [추론 · 코드 읽기] — 거꾸로 규칙에는 v2.2 와 같은 면제가 필요하다.  **Codex 재확인 질문**: (1) 상한 뒤 · 실패 걸음처럼 원인 기록이 없을 수 있는 꼴을 등록 L348 (원인에서 생긴 결측 · 파생 비교 → TECH-도구로 올리지 않는다) 로 읽어 TECH-팔에 두는 지금 읽기가 맞나 · (2) 아니면 걸음 기록이 상한 아래 (`NONFINITE_CAP` 미만 = 관측기가 버린 기록 없음) 이고 자리 기록된 실패가 없을 때만 거꾸로 규칙을 거는 길 · 관측기의 버린 수를 보고에 넣는 길 (새 핀) 중 어느 것이 등록에 맞나 [제안 · 구현 안 함].
   - ⛔ **대체됨 12-21 (v2.4 묶음 2 · `v24/b2_notes.md` §7 · 위 문장은 그대로 둠)**: (가) · (나) = 관측기 오류 · 자리 확인 실패가 없으면 TECH-도구 (묶음 2 E · `STORED_VALUES_CONTRADICT:SUM_POS_BLADE_NULL_MISMATCH` · `…_KIND_MISMATCH`) · (다) 외톨이 `w_blade` NaN + null 합 (B6) 은 그대로 (`R3R2-P203` 나머지 · P2 한계) · 질문 (2) = 영수증에 원천별 버림 수를 기록만 한다.
2. **핀치 목록 끊김 (새 발견 · v1 부터 · 고치지 않음 · 범위 밖)**: `on_step` 의 PINCH 두 줄 `pinch_dts.append(dt_ph)` (L1063) → `pinch_ps.append(p_bn)` (L1064) 사이에 신호가 오면 두 목록 길이가 [n+1, n] 이 된다.  `report()` (L1173–L1177) 는 동결 `s2c._exact_pinch_window_stats` (`scripts/coating_mpm_cluster_stage2c.py` L301 `np.cumsum(ps * dts, …)`) 와 `np.sum(ps * dts)` 를 부른다 — 탐침 (`v23/recheck_rerun/probe/p5_pinch_lists_cut.py` · 실제 관측기 · 가짜 투영 · 작은 단계표 · PINCH 호출 k 에서 `pinch_dts.append` 뒤에 raise 해 두 줄 사이 끊김을 흉내) = 호출 1 (n = 0 · 길이 [1, 0]) → `pinch_ps` 가 비어 I_pinch 0.0 · 호출 2 (n = 1 · [2, 1]) → 조용히 퍼져 (broadcast) 틀린 I_pinch (138.888…) · 호출 3 (n = 2 · [3, 2]) → `ValueError` (operands could not be broadcast together with shapes (2,) (3,)).  그 `report()` 는 `run_r3_arm` 의 try 밖 (L1605) 이라 `ValueError` 가 워커의 `except Exception` (L4408) 으로 간다 → 관측기 없는 영수증 (`build_receipt(spec, None, None, …)`) · 원인 EXCEPTION → TECH_TOOL (`EXCEPTION:ValueError:PRE_STEP` · `OBSERVER_MISSING`) · `FIX_TOOL_NEW_PIN` — 탐침 p6 (`v23/recheck_rerun/probe/p6_worker_record_after_report_error.py`) 은 그 길을 도구 함수 (`attribute_exception` · `build_receipt` · `classify_attempt`) 로 다시 짠 것이고 워커를 돌리지는 않았다 (traceback 에 코어 틀이 없어 자리 = `PRE_STEP` · 잠긴 코어라도 `PRE_STEP` 은 TECH-도구 = `classify_exception` L1476–L1483 [코드 읽기]).  등록 L343 으로는 TECH-자원 (잡 취소 · 신호) 이어야 할 흐름이다.  v1 (`ce10d3286` L917–L918) 부터 v2.3 까지 같은 두 줄 (p5 · p6 출력 v2.2 = v2.3).  n = 1 의 틀린 I_pinch 는 신호 영수증 (코어 결과 없음) 이라 판정 칸에 닿지 않는다 (TECH-자원 · 다시 돌리기) [코드 읽기].  실제로 닿는지 = CPython 이 두 `append` 사이 (C 함수 호출 뒤 검사점) 에서 신호 처리기를 부르는지 [추정 · 미확인 — 실제 OS 신호로 재현하지 않음].  고침 후보 [제안 · 구현 안 함]: 두 값을 한 번에 넣기 (한 목록의 튜플) 또는 `report()` 를 try 안으로 — 관측기 · 팔 실행기 변경 (새 핀) 이라 이번 범위 (바뀐 함수 = `record_receipt_problems` 하나) 밖 · 재확인 · 1저자 판단.
   - ⛔ **대체됨 12-21 (v2.4 묶음 2 · `v24/b2_notes.md` §7 · 위 문장은 그대로 둠)**: 고침 (`R3FX-P301`) — `on_step` 이 `(dt, p)` 쌍을 한 번에 더하고 보고는 쌍만 읽는다 · `report()` 가 `try` 밖인 것은 그대로.
3. **P201 면제의 경계**: (가) 예외 형 둘 + 코어 결과 없음일 때만 — 다른 예외 · 코어 결과 옆 신호 기록은 면제 없음 (§15-1 결정 5).  (나) 면제 = 잘린 걸음 하나의 걸음 기록 (사슬 · 관측 합 읽기) + 그 걸음이 쓰던 단계 최대의 ULP 비 기록뿐 — 앞부분이 될 수 없는 꼴 (`j` + `w_blade` − `W_b`) 은 면제 안 함 · 기록 종류는 보지 않음 (그래서 잘린 걸음의 외톨이 `w_blade` NaN — 정직한 산술로는 위쪽 비유한 없이 생기지 않음 · 재확인 RC2-03 (다) — 도 면제된다 · §14-5 6 (가) 와 같은 경계 [코드 읽기]).  앞 걸음 · 다른 최대 · KE 비 · PINCH / DWELL 충격 대조 · 반환 잎 · `STEP_AFTER_LAST_CALL` · 관측기 셈 칸 · 정수 형은 그대로.  (다) **끊긴 때는 확인하지 않는다**: 신호가 다음 호출의 투영 (L1005) · `K_before` 읽기 (L1004) 안에서, 또는 걸음 루프가 끝난 뒤 코어가 돌아오기 전에 오면, 잘린 걸음 = 마지막으로 끝난 호출이다 (호출 수는 투영이 돌아온 뒤 오른다).  그때 면제는 끝난 호출의 결함 기록 (예: 도구 결함으로 생긴 외톨이 기록 · `K_before` 0 옆의 ULP 비) 을 한 걸음만큼 덮는다 — 그 팔은 TECH-자원 · 한 번 다시 (`RERUN_ONCE`) 로 가고, 결함이 결정론이면 다시 돌린 판 (끝까지 돌면 코어 결과가 있어 면제 없음) 에서 TECH-도구로 드러난다 [추론].  (라) 면제는 기록 대조만 푼다 — 부류는 예외 형 (`classify_exception` · 신호 = TECH-자원 · v1 부터) 이 정한다.
   - ⛔ **대체됨 12-21 (v2.4 묶음 2 · `v24/b2_notes.md` §7 · 위 문장은 그대로 둠)**: (가) + IN_STEP 결속 · (나) 종류는 면제 전에 읽음 — 단 잘린 걸음의 외톨이 `w_blade` NaN 은 여전히 면제 (`R3R2-P203` 나머지) · (다) `steps_done` = 호출 수 + KE 2n 을 읽으므로 다음 호출의 `K_before` 읽기 · 투영 · POST_LOOP 의 신호는 끝난 호출을 면제하지 않는다 (Codex 정직점 다섯은 기록이 없어 TECH-자원 그대로).
4. **KE 비 · 에너지 눈금은 신호로 갈라지지 않는다 [추론 · CPython 구현 읽기 · 미확인]**: `_read_ke_from_core_frame` 의 `ke_ratio` (L1153) · `ke_status = "OK"` (L1154) 와 `_read_e_scale` 의 `e_scale` (L1135) · `e_scale_status = "OK"` (L1136) 는 이어진 두 저장이고 그 사이에 함수 호출이 없다 (`R3Observer` 에 `__setattr__` 없음) — CPython 은 신호 처리기를 정해진 검사점 (함수 호출 · 뒤로 뛰기 등) 에서만 부르므로 둘 사이에서 끊기지 않는다고 봄 → KE 비 잎 규칙 (상태 `OK` 일 때만) 은 신호 아래서도 엄격하게 둠 (test_89 '그대로' · KE 비 기록 + 상태 `NOT_REACHED`).
5. **P202 의 남은 칸 (범위 밖)**: (가) 범주 SEPARATED 인데 분리 사건이 없는 원판 — 커널은 그 원판에도 모든 분리 칸 None 을 쓴다 (else 갈래 L1773–L1784) → (i) 이 범주로 가르지 못한다.  `separation_step` 이 None 인 것으로 가를 수는 있다 (사건이 있으면 늘 정수 · L1611) [코드 읽기] — '안전한 두 규칙' 밖이라 두고, 그 원판의 `separation_ke` 기록은 TECH-팔 그대로 (`separation_step` · `separation_phase` · `separation_com_v` 칸 자체의 기록 = v2.2 비-float 잎 규칙 · `separation_time` = (ii) · 둘 다 TECH-도구).  (나) 코어 결과 없는 예외 영수증의 `separation_ke` 기록 = 범주를 몰라 TECH-팔 그대로 (test_92 경계 하위 · 적색 기록 §2) · `separation_time` 은 경로만으로 (ii).
6. **§14-5 7 해석 질문 (a) · (c) · (e) 그대로 넘김** (도구 읽기 무변경 · Codex 재확인 질문에 그대로): (a) 다시 돌리기의 '같은 환경' = 소프트웨어 열쇠 4 칸 (CPU · 노드 차이 허용) · (c) 다른 소프트웨어 열쇠의 다시 돌리기에서 난 FAIL = FAIL 이 섬 (요약 `env_notes` 표지) · (e) 환경 교체와 도구 수정이 둘 다 필요한 팔 = 등록에 길 없음 → 일 전 거부 + 안내 (`FIRST_RUN_PIN_NOT_CURRENT`).  (b) · (d) 그대로.
7. **고치지 않은 것 그대로**: N3 (`on_step` 첫머리 MemoryError = TECH-도구 · §14-5 1) · N7 (CPU 만 다른 다시 돌리기 · §14-5 2) · B5 (§14-5 3) · `adhesion.T_coh` (§14-5 4) · v2 · v2.1 · v2.2 한계 (§12-8 · §13-6 · §14-5 5 · 6).  §14-5 8 의 "정직한 관측기가 B1–B4 꼴을 낼 수 없다" 는 신호 아래서 틀렸다 (그 줄 아래 ⛔ 정정 · 재확인 보고 §5 동의하지 않는 점 1).
   - ⛔ **대체됨 12-21 (v2.4 묶음 2 · `v24/b2_notes.md` §7 · 위 문장은 그대로 둠)**: N3 는 고침 (`R3RC-P301` · `R3PA-P201` · 위 §14-5 1 줄의 표지).
8. **[미확인]**: 무거운 test_39 (18 · 24 · 36 · 48c × 200 걸음 감싸개 비트 같음) 를 이번에 돌리지 않음 — v2.3 은 관측기 · 감싸개 · 워커를 바꾸지 않았고 (AST: 바뀐 함수 = `record_receipt_problems` 하나) 12c 감싸개 비트 같음 test_38 은 가벼운 묶음에서 통과 → 영향 없다고 봄 [추론] · 동결 r2 회귀 시험 (`scripts.test_coating_mpm_stage3b_r2`) 안 돌림 (r2 · 코어 blob 같음) · 1저자 12-17 "ㄱㄱ" (본 세션이 전한 말 · 원문 못 봄) · CPython 이 신호 처리기를 기록 사슬 사이 · 두 `append` 사이에서 부르는지 = 실제 OS 신호로 재현하지 않음 (모든 신호 = 프로세스 안 raise) · 큰 격자 · s404 에서 신호로 끊긴 실제 런의 영수증은 본 적 없음 · 서버 · Slurm · 등록 런 0.
9. **남은 것 (본 세션 몫)**: 원장 (`R3R2-P201` · `P202` · `P301` 처분 · `P203` 열림 · 핀치 목록 꼴 등재 여부) · Codex 한 창 재확인 (v2.3 · P203 질문 (1) · (2) · 핀치 목록 꼴 · P201 면제의 경계 · 해석 (a) · (c) · (e)) → GO 뒤 r2 HOLD 봉인 확인 · 발사 전 점검 → 1저자 발사 승인.  원장 · 진행 기록 · CLAUDE.md 는 이 작업에서 손대지 않음.

### 15-6 확인 (이 컨테이너 · 한 번에 한 프로세스 · 수치 스레드 1 · `python3 -B`)

| 확인 | 결과 |
|---|---|
| 가벼운 시험 `S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3` | 95 돌림 · OK (건너뜀 1 = test_39) · 실패 · 오류 0 · test_38 (12c 감싸개 비트 같음) 포함 · 커밋 ② 직후 68.9 s · README 마지막 손질 뒤 다시 돌림 (`v23/checks/light_suite_v23.txt`) |
| 무거운 test_39 · 동결 r2 회귀 시험 | 돌리지 않음 (§15-5 8) |
| `--plan` · 도구 `--check` | rc 0 · 3,067 B · 3,437 B · 둘 다 v2.2 출력과 sha256 같음 · `CHECK_R3_OK` · `frozen_pins_ok` · `locked_3a_3b_ok` · `engine_sources_ok` · `env_key_complete` 참 · `locked_core_files` 15 · 오류 0 · 오류 출력 0 B (`v23/checks/checks_v23.txt`) |
| 생성기 `--check` | `CHECK_OK` · 핀 20 · 실행기 md5 `e44ec1fe…` |
| 실행기 `PINNED_SHA256` 20 줄 ↔ 파일 | `sha256sum -c` 20 / 20 OK · v2.2 대비 바뀐 줄 = 드라이버 한 줄 (블록 = 그 줄 + md5 게이트 줄) |
| 동결 · 의존 16 (잠긴 코어 15 + C-0 드라이버) + 등록 초안 | git blob 이 v2.2 기준 `2c36dde3c` · HEAD · 작업 파일에서 같음 · sha256 앞 16 자리가 v2.2 기록 (`v22/checks/frozen_blob_compare_v22.txt`) 과 같음 — 17 / 17 (`v23/checks/frozen_blob_compare_v23.txt` · HEAD = 커밋 ② 에서 잼 · 커밋 ③ 은 이 17 을 건드리지 않음) · 등록 sha256 `e75a0ef7…` · `docs/data/` · 원장 · CLAUDE.md · 생성기 차이 0 |
| AST 대조 (v2.2 ↔ v2.3) | `v23/checks/ast_compare_v22_v23.txt` (`ast_compare.py`) — §15 머리 |
| 재확인 반례 다시 돌리기 | 두 판 × 13 rc 0 · 바이트 대조 다섯 묶음 (§15-2) |
| 변이 | 8 회차 242 / 243 · 살아남음 Z13 = 같은 동작 · 재확인 목록 33 / 34 · 살아남음 M20 = 같은 동작 (§15-4) |
| 위생 | 새 · 바뀐 파일 · 커밋 글 본문 (끝 두 줄 = 지시받은 공동 저자 · 세션 꼬리 밖) 에 주소 · 계정 · 포트 · 사람 이름 · 집 절대 경로 · 모델 이름 없음 (grep · 리포 밖 자리 = `<scratch>` 표기) · 작업 트리 `__pycache__` 남김 0 (`git status --porcelain --ignored`) |

### 15-7 지문 (v2.2 → v2.3)

| 파일 | v2.2 | v2.3 |
|---|---|---|
| 도구 `scripts/coating_mpm_stage3b0_r3.py` sha256 | `1ba3292b7f69c1f95c28e954d7b6e8ec735bf28c190010b282bd8da1d9e8ced1` | `376d6dc41c1770914a0709ea052033e43dd47ab347fd55fd91f0c019f3c726a3` |
| 실행기 `r3_run.sh` sha256 · md5 (블록의 md5 게이트) | `05cd57c57875040e010cb3ce888acb772d2466ef39cf145c1e6614ec6943670e` · `66e0ba92036679a126ebb1bd013a6930` | `aba6c31d573b1024ab0284649511c75b65154cf912edeca1233b30ae71c8f179` · `e44ec1fefeee7e0d5472b6cbc3f0733a` |
| 블록 `r3_block.txt` sha256 | `3f03ccc2cf5a44a5127cba9c69150eeea120a221f5efe488c7f4d2d0f13a30f0` | `cd3b9881d2ab7fb7095af750010ef7b8988c53b75cdeb5dad577fe5edec60f73` |
| 생성기 `scripts/make_coating_stage3b0_r3_block.py` sha256 | `0899f7bcb2d55c10ec965d4200e44d9a90f2998ba8950499bfc16031ebb955fe` | 같음 |
| 시험 `scripts/test_coating_mpm_stage3b0_r3.py` sha256 (개수) | `b870aa59e7a8efcb4c4833c396e9cd50378b03f3333a05b02226fe31f2ca87cd` (89) | `87742af0965843c3e5732260cc4de3abfd7164e27d6f46026b888942728e4423` (95) · 커밋 ① 판 `7ff38e574581c65ff27e20c958db74326f4a53e47558c60a34a0d64e13708860` (95) |
| 변이 하네스 `mutation/run_mutations.py` sha256 | `bb70d9e8fa7c61c3770c3ed4cbd1230f87ff9ae8ebdd24788d39a227ef30a61c` | `13ac23fcb688e4da2ea662f51848e4b1c026d3ee1a86ec09d4f1769a53931d3a` |
| 변이 결과 (8 회차 · 첫 실행) | — | `mutation_results_round8_20261217.jsonl` `15c61eb933e59858c18805de9b61b39776ab22ebe777dfd85f70e377a15a3047` · `mutation_results_round8_first_20261217.jsonl` `122ce61e6924888593f7fff01dd936693d1b686f021b33728480a23ecb68cf71` |

- **도구 sha256 을 품은 산출물** = 실행기 (`PINNED_SHA256` 의 드라이버 줄) · 블록 (같은 줄 + 실행기 md5 게이트) — 생성기를 **인자 없이** 돌려 다시 씀 (구현 커밋 ② · 손으로 고친 줄 0) · 생성기 `--check` 통과.
- 옛 (v2.2) 지문을 적은 기록은 역사로 그대로 둠: 이 README §14-7 · `v22/` 아래 · `v23/tests_first_red_20261217.md` 머리 (그 커밋의 도구 = v2.2).  원장 `docs/reviews/findings.json` 은 손대지 않음.
- 실행기 명령 · 도구 CLI 그대로 (새 인자 없음 · 새 거부 줄 없음).
