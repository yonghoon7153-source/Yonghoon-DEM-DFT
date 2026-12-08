# DRAFT_NOTES — REIL C4-B 범위안 v1 초안의 근거 · 셈 · 가정 · 미정 · 어긋남 (2026-12-08)

> 대상: `SP/c4b_scope/REIL_C4B_SCOPE_v1_draft.md` (`SP` = 원장 §167 :4453 의 스크래치패드 문자열). 기준 HEAD `b6e5729` · 작업 트리 깨끗 (`git status --porcelain` 빈 출력).
> 이 노트는 초안의 사실 주장마다 근거를 적는다. 초안 · 이 노트 모두 저장소 밖 (SP) 에만 있다 — 커밋 0.

## 1. 제약 준수 (이 초안을 쓰는 동안)

| 항목 | 상태 |
|---|---|
| 저장소 코드 (`scripts/*.py` · `docs/*.py.txt` · `tests/`) import · 실행 | 0 — 정적 읽기 (Read · grep · sed) · sha256 계산만 |
| venv (`SP/reil_env18`) 사용 | 0 |
| `SP/c4e1/data/` 의 `LFP_Data.xlsx` · `util_LFP.py` 열기 | 0 — `ls -la` (이름 · 크기 · 시각) 만 봤다. 보존 util 사본 (`reviews/prereview_pybamm_reil_20261003/external/util_LFP.py.txt`) 도 열지 않았다 |
| 네트워크 · 설치 · git 쓰기 | 0 (git 은 log · status · rev-parse 읽기만) |
| 쓰기 | `SP/c4b_scope/` 아래 뿐 (초안 · 이 노트 · `tools/` 의 stdlib 스크립트 넷) |
| 모형 이름 · 1저자 이메일 | 파일에 쓰지 않음 (검토 창은 "두 반박 창 (규율 8)" 으로만 · 경로 안의 `agy` 는 기존 경로 그대로) |
| COMSOL | 계획 0 (보류 그대로) |

## 2. 실행한 것 — stdlib 스크립트 (모두 `/usr/bin/python3.11 -I` · 입력 = 커밋된 증거 / 봉인 파일)

| 스크립트 | 입력 | 핵심 출력 |
|---|---|---|
| `SP/c4b_scope/tools/rows_stats.py` | `<E>/run/ROWS_A.json` | 7,040 행 · termination converged 5,141 / solver_error 1,899 · converged = status 0 · 메시지 "The lower bound for the trust-region radius has been reached" · witness valid 5,141 (exact_feasible 4,808 · numerically_accepted 333) · invalid:SOLVER_ERROR 1,899 · 오류 서명 둘 (util 184: 1,078 · util 185: 821 · 나머지 traceback 같음) · 오류 행 unit 22 (86–88) · n_eval 분포 1:352 · 4:352 · 5:264 · 6:418 · 7:308 · 8:132 · 9:66 · 11:4 · 12:1 · 15:2 · 목적 × 영역별 wall 합 · n_eval (J_D A0 948.8 s / 236,749 · J_V A0 1,370.2 / 347,031 · J_V A1 352.2 / 92,415 · J_V A2 294.0 / 98,024 · ρ A0 810.4 / 223,827) · run wall 합 3,775.638 s · n_eval 합 998,046 · 3.783 ms / 평가 · budget 0 · n_nonfinite 0 · 행 경고 합 15,968,736 · 유효 증인 최소 40 (J_V A1 / A2 셀 3) |
| `SP/c4b_scope/tools/err_pattern.py` | 같음 | 오류 run_id 공통 86 · 합집합 89 · 공통 86 의 util 행 · n_eval 22 unit 모두 같음 · 공통 86 의 n_eval = 1:16 · 4:16 · 5:12 · 6:19 · 7:14 · 8:6 · 9:3 (unit 당) · 셀마다 다른 7 행 = J_V A1/A2 셀 0 (117 · A1 만) · 셀 1 (117) · 셀 3 (79 · 120) · n_eval 11–15 · util 185 · 첫 평가 오류 x0 16 개 (run 5 · 11 · 15 · 28 · 36 · 51 · 53 · 63 · 76 · 82 · 88 · 91 · 98 · 99 · 104 · 116) 의 좌표 · 한 번도 오류가 없는 39 run 의 x0 범위 (m_P 0.601–1.482 · m_N 0.608–1.495 · d_P −0.484–0.991 · d_N −0.491–0.999) · J_V A0 오류 0 |
| `SP/c4b_scope/tools/sizes.py` | `<E>/run/` · `reil_c4_arrays_0b1_20261013/INDEX.json` | 행 JSON (compact) 평균 1,386 B · `ROWS_A.json` 1,791 B / 행 · STORE_A 키 · `phase_a` 10,591,842 B · INDEX 항목 10,466 · 55 unit 의 프로파일 격자점 7,380 (J_V A0 · J_D A0 · ρ A0 각 1,478 · J_V A1 1,474 · J_V A2 1,472) · 동시 96 (A0 18 × 3 · A1 20 · A2 22) · 동시 label 이 없는 unit = 셀 3 의 넷 |
| `SP/c4b_scope/tools/phase_b_time.py` | `<E>/run/ROWS_A.json` | (목적 · 영역) 별 run wall 에서 4 개를 뽑은 최대의 평균 (난수 seed 20261208 · 20,000 회): J_D A0 1.114 · J_V A0 1.736 · J_V A1 0.743 · J_V A2 0.625 · ρ A0 0.962 s · 16 task 4 작업자 makespan 평균 1.85–5.56 s · 프로파일 7,648 s + 동시 309 s + 명목 다듬기 15 s · 호출 7,542 · 고정분 0.1 / 0.3 / 0.5 / 1.0 s → 2.42 / 2.84 / 3.26 / 4.31 h · 이상적 (run wall 합 / 4) 1.16 h |
| 인라인 `-I -c` (좌표 확인) | `<E>/run/ROWS_A.json` (J_V\|A1\|0 · 그다음 J_V A1 · A2 22 unit 전체) | J_V\|A1\|0: 첫 평가 오류 16 모두 m_P < 0.6 또는 m_N < 0.6 (True) · m 하나라도 < 0.6 인 x0 56 → 오류 56 · 둘 다 ≥ 0.6 인 x0 72 → 오류 31. 22 unit 전체: (m < 0.6 · 오류 · n_eval ≤ 9) 1,232 · (m ≥ 0.6 · 오류 · n_eval ≤ 9) 660 · (m ≥ 0.6 · 오류 · n_eval > 9) 7 · (m ≥ 0.6 · 정상) 917 |
| 인라인 `-I -c` (JSON 읽기) | `COUNTS` · `END_RECORD` · `HEADER` · `RESOURCES` · `RULE_A` · `SUPERVISOR_A.jsonl` · `07_phase_a.judge.json` · `09_postrun.json` · `PLAN_B.json` · `SYNTHETIC_SAMPLE.json` | wave 12 의 t0 · 반환 · 길이 (wave 1 792.8 s · ρ wave 15.1–30.8 s · 호출 사이 0.009–0.311 s · 중지 → 반환 ≈ 0.10 s) · RSS 표본 (wave 1 첫 886 MB · 끝 265 MB · ρ 첫 1,215–1,224 · 끝 281–283 · 최대 1,268 MB) · 첫 RSS 표본 t_after 0.0566 s · 감시 표본 수 wave 1 15,017 · RULE_A tick 15,017 (rules · waves 두 벌 · 각 ≈ 1.4–1.8 MB) · END_RECORD `runner.calls` 12 · `handoff.units` 55 · 마감 기록 (t_run0 532.014 · t_rec0 1,556.972 → 측정 1,024.96 s) · HEADER ctx · 결속 inputs 13 · 합성 표본의 J_V A2 run 0 (n_eval 6 · util 184) · run 64 (n_eval 5 · util 185) |
| stderr 분류 (인라인) | `<E>/07_phase_a.stderr.log` | 72,128 줄 · 경고 일곱 × 5,152 · 코드 줄 (a · b · c 각 10,304 · out 5,152) · 9,526,048 / 5,152 = 1,849 B 정확 |
| sha256sum | 증거 · 스크립트 | END_RECORD `2e270f4b…` · STORE_A `9d05499e…` · ROWS_A `c84a6be7…` · judge `ee3a9fa9…` · 06_end `7193c1ac…` · 09_postrun `cc837f0b…` · stderr `fd4ae868…` · 배열 MANIFEST `861c33ac…` · `d122117f…` · C6 MANIFEST `44e7900e…` · 지금 scripts sha = HEADER.sources 의 값 (h · hb · monitor · run · c5 · p0 · e3a) · launcher `69f996ae…` · env_gate `ad0e38d5…` |

## 3. 읽은 것 (경로 · 줄 범위)

| 파일 | 읽은 범위 |
|---|---|
| `bms-balancing/docs/REIL_PREREQUISITES_STATUS_20261004.md` | 1–55 (§1–§5) · 475–614 (§31–§36) · 914–983 (§46–§47) · 1004–1016 (§48 A1) · 1199–1422 (§55–§61) · 3429–3523 (§122–§127) · 4119–4140 · 4248–4292 (§150 · §157–§158) · 4351–4366 (§163) · 4441–4532 (§167–§170) · 머리줄 전체 (`grep '^## '`) · C4-B / Phase B 언급 전체 (`grep`) |
| `docs/REIL_C4A_SCOPE_20261105.md` · `_v2_20261106.md` | 전체 (66 · 89 줄) |
| `docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md` | 1–564 (전체) |
| `docs/REIL_C4A_IMPL_REQUEST_20261106.md` | 1–60 |
| `docs/REIL_C4_APPROVAL_REQUEST_20261007.md` | 17 · 30–31 · 38 · 54 · 79 (grep 결과 줄) |
| `docs/REIL_C4_APPROVAL_REQUEST_v2_20261013.md` | 1–231 (전체) |
| `docs/REIL_C4_0B2_CONFIRMATION_REQUEST_20261014.md` | 1–60 |
| `docs/REIL_C4E_APPROVAL_REQUEST_v3_20261014.md` | C4-B grep 줄 (48 · 90 · 239 · 365–369 · 388) |
| `docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md` | 머리 목록 · 251–268 · 421–436 · 525–601 · 602–620 · C4-B grep 줄 |
| `docs/REIL_C4A_IMPL_RESULT_20261208.md` | 머리 목록 · C4-B grep 줄 |
| `docs/REIL_C4A_RUN_RESULT_SEND_20261208.md` · `_CORRECTION_` | C4-B grep 줄 |
| `docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` | 24–67 |
| `docs/REIL_EXTERNAL_VALIDATION_PROTOCOL_v2_ANNEX_A.md` | 50–426 (§1–§8) |
| `docs/REIL_EXTERNAL_VALIDATION_PROTOCOL_v2_ANNEX_B.md` | 50–173 (§1-1 끝–§5) |
| `docs/REIL_EXTERNAL_VALIDATION_PROTOCOL_v2_ANNEX_C.md` · `_D.md` | U-a…U-e · H1 머리말 grep 줄 |
| `docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt` | 8–12 · 43–66 · grep 줄 |
| `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt` · `_END_WRITER_DRAFT_v3_` | STEPS · MAX_CALLS · handoff grep 줄 |
| `scripts/reil_c4_hb.py` | 1–1506 (전체 · 함수 목록 + 본문) |
| `scripts/reil_c4_h.py` | 1–32 · 151–232 · 423–479 · 598–1021 · 1086–1125 · 함수 목록 |
| `scripts/reil_c4a_run.py` | 1–40 · 함수 / 상수 목록 · 316–341 · 1327–1368 · 1548–1587 · 1794–1800 · 2007–2022 |
| `scripts/reil_c4a_launch.py` | 60–72 |
| `scripts/reil_c4a_env_gate.py` | 1–30 |
| `scripts/reil_c4_monitor.py` | 113–145 · 237–249 · 255–367 |
| `scripts/reil_c5_pilot.py` · `scripts/reil_p0.py` | grep 줄 (STRUCTURAL 73 · deepcopy 277 · UTIL_COPY 65–66 · NOMINAL 24–25 · BOX_M 44–45 · SHA_UTIL 49 · sigma_v 120 · 373–387) |
| `tests/test_reil_c4_0b2.py` | 함수 목록 · 256–286 · sigma_v / max_q grep (39 · 84) |
| `reviews/review_reil_c4a_run_result_20261208/agy/originals/REVIEW.md` | 19–31 · 48–84 · 91–107 |
| `<E>/run/*` · `<E>/07_phase_a.*` · `<E>/09_postrun.json` · `evidence/reil_c4_0b2_20261014/04_dryrun_b/PLAN_B.json` · `evidence/reil_c4_0b1_20261013/05_dryrun/SYNTHETIC_SAMPLE.json` · `reil_c4_arrays_0b1_20261013/INDEX.json` | §2 의 스크립트 · 인라인 읽기 (JSON · 로그) |

## 4. 주장 ↔ 근거 (초안의 절 순서)

- **§0 / §1 정의:** C4 v1:17 · v2:46 · v2:67–76 · A:205–209 · A:60–72 · A:211–273 · B:93–133 · A:106–155 · B:54–91 · B:149–166 · 원장 1313–1323 · 1406–1414 · 0b2 확인 14–20 · 37–50 ·
  hb 11–14 · h 10–13 · C4-A 범위안 v2:62 · v4:320 · 345–350 · 원장 4507–4508 · 4529–4531.
- **§1-1 귀결:** COUNTS.json (not_run 22 · unfit_units 0) · hb 1208–1214 · 1228–1231 · 원장 1409–1410 · PLAN_B.json (`phase_b` 값) · 원장 1237–1240 · INDEX.json 셈 (sizes.py) ·
  명목 unit 영역 나눔 = 아래 §5 의 산술 · 유효 증인 ≥ 40 (rows_stats.py).
- **§2 입력:** sha256sum · END_RECORD `handoff` · judge `handoff` (list 55) · 09_postrun `store_a.handoff_units` · 원장 4496 (tree · 커밋) · run 113 · 1511 · 1785–1786 · 1798 ·
  hb 992–997 · 1040–1044 · 1432 · 299–301 · 314–329 · 501 · 559 · 594 · 946 · h 423–463 · 942 · 원장 963 · 4481 · HEADER `options.sealed_sha256` · `inputs_start` · 정정 기록 40 ·
  64–67 (언제 · 효력 = C4-A 의 b1 · b2 · c) · C4 v2:200 · exec v2:434–435 · 원장 §163 (고정 커밋) · `ls -la SP/c4e1/data`.
- **§3 인벤토리:** 함수 목록 (`grep '^def'`) · 각 줄 범위 직접 읽음 · tests 함수 수 (`grep -c '^def test_'` — 0b2 39 · 0b2_fix 5 · c4a 59 · callcount 44) · launcher 68 · 초안 STEPS /
  MAX_CALLS / FILE_MAX · B5 호출 수 = 7,380 + 96 + 2 × 33 · B6 = run 59 · v4:181 · run 57 · B7 = hb 1232 · 1309 · 1389–1394 · 1236–1238 · 원장 1285–1291 · B8 = run 120 ·
  v4:156–167.
- **§4-1:** rows_stats.py · err_pattern.py · 원장 965 · 1008–1016 · SYNTHETIC_SAMPLE.json (머리말 · 20 행) · h 72 · p0 44 · h 57 · C4-A 범위안 v1:39–40 · 원장 3457–3461.
- **§4-2:** h 467–471 · 712–723 · 807–878 (821 · 824–831 · 835–846 · 847–850 · 860–865 · 866–875 · 876–878) · 655–675 · 781 · c5 73 · 277 · h 1104–1105 · run 1337–1339 · 1548–1581 ·
  A:116–117 · 141–144 · C4 v2:198–199.
- **§4-3:** hb 1020–1045 · 1183–1193 · 1178–1180 · 426–432 · 411–417 · 506–510 · 378–390 · 580 · 606 · 623 · 1349 · h 903–917 · 980 · 170–185 · 188–207 · 0b2 확인 39–41 · A:152–155 ·
  148 · 228 · 250–251 · 221–222 · 234 · 240 · 62–66 · B:106–109 · 116 · 112 · C4 v2:222.
- **§4-4:** A:146–147 · 379–382 · C4 v2:202 · 221 · v4 §5-1 · 원장 3457.
- **§5-1:** stderr 분류 · WARNINGS.json (`reeval_warnings` · `n_total_sum`) · h 835–846 · 875 · 849–865 · v4:152–153 · hb 265–291 · 외곽 초안 65 · exec v2:554–559.
- **§5-2:** ROWS_A / STORE_A 크기 · SUPERVISOR_A 4,269,435 B · RULE_A 5,938,531 B · 원장 4480 (c 커밋 45,726,537 B) · exec v2:559 · 아래 §5 의 크기 가정.
- **§5-3:** monitor 133–144 · 304 · run 71 · C4 v2:117 · SUPERVISOR_A samples (인라인).
- **§5-4:** C4 v1:54 · v2:125 · A:209 · hb 1298–1314 · 702–703 · 원장 §168 (T_a → S0 184 s · 단계 끝 S0 + 1,044 s · T_a → g3 1,454 s) · v4:156–167 · 563.
- **§6:** C4 v2:125 · PLAN_B · rows_stats.py · phase_b_time.py · SUPERVISOR_A (wave 길이 · 첫 표본 · 호출 사이) · monitor 360 · 113–126 · A:221 · hb 495–516 · 470–471 · 1221–1227 ·
  0b2 확인 46 · C4 v2:127–134 · C4-A 범위안 v2:71–77.
- **§7:** 원장 §123–§170 의 머리줄 · exec v2 §8 (561–601) · §7-3 (522–539) · v4 §6-2 · §7 · 정정 기록 덧붙임 · `evidence/reil_c4a_run_tools_20261208/` (원장 4503–4504).
- **§8 U4:** C4 v2:124 (C4-A 단계 8 h · 포화 ≈ 7.0 h) · 원장 4486 (측정 마감의 약 4 %).

## 5. 산술 · 가정 (초안의 [추정] 의 바탕)

- **명목 unit 의 영역 나눔 (§1-1):** P0 닫힌 식 — τ = 0 에서 m 은 명목 고정 · Δ* = max_q (m_P* − LII*) 가 D 구간 안이어야 양립 (A §2-5 · §3-5 · `reil_p0.py` D_INT 45: A0 [1e-4, 0.5] ·
  A1 [1e-4, 2] · A2 [−2, 2]). max_q = 3.149013767655145 (HEADER `p0_binding.PE.max_q`). 행별 m_P* − LII* (p0 24–25): #0 · #4 · #5 = 0 · #1 · #7 = 0.1 · #2 · #8 = 0.2 · #3 = −0.36 ·
  #6 · #9 = 0.06 · #10 = 0.13 → Δ* = 0 · 0.315 · 0.630 · −1.134 · 0.189 · 0.409. A0: #1 · #6 · #7 · #9 · #10 (5 × 목적 3 = 15) · A1: #0 · #3 · #4 · #5 제외 7 · A2: 11 → 33 = PLAN_B 의
  `nominal_units`. 저장소 코드를 돌린 값이 아니라 손 산술이다 (합이 PLAN_B 와 맞는 것만 확인).
- **영역별 지역 실행:** A0 4,434 × 4 + 54 × 16 + 15 = 18,615 · A1 1,474 × 4 + 20 × 16 + 7 = 6,223 · A2 1,472 × 4 + 22 × 16 + 11 = 6,251 · 합 31,089 = PLAN_B.
- **stderr:** 묶음당 1,849 B 를 상수로 둔다 (C4-A 에서 정확히 나누어떨어짐). 재평가 수 = 정상 반환 지역 실행 수 (h 849–875 의 정적 구조) + 명목 격자 (작업당 1 ~ 평가마다 1).
  "A1 · A2 의 재평가 32.6 %" = C4-A 의 (2,816 − 1,899) / 2,816. 셀 하나 = 전체 / 11.
- **기록 크기:** Phase B 행 ≈ Phase A 행 (1,791 B · pretty) + ≈ 400 B (단계 · 봉인 · 자유 좌표 필드) · task ≈ 600 B · 격자점 기록 ≈ 4 행 + 4 task + 봉인 정보 · 명목 격자점 ≈ 1.4 KB ·
  감시 표본 ≈ 150 B · 표본 · tick 의 빈도 = C4-A 의 ≈ 19 / s · C4-B 측정 9,000–12,000 s. 모두 C4-A 의 기록 꼴이 그대로 쓰인다는 가정이다.
- **RSS:** 합 / 부모 ≈ 4.6 (ρ wave 의 1,220 / 265) · 부모의 행당 증가 13–16 KB (wave 1: (265 − 886/5) / 5,632 ≈ 15.6 KB · ρ: (283 − 265) / 1,408 ≈ 12.8 KB) · task 당 ≈ 2 KB.
  fork 자식의 VmRSS 가 공유 페이지를 센다는 것은 리눅스의 일반 동작에 기댄 추론이다 (이 기계에서 따로 재지 않았다).
- **시간:** Phase B run wall 의 분포 = 같은 (목적 · 영역) 의 C4-A Phase A run wall (4 변수) · 격자점 = 4 실행의 최대 + 고정분 · 동시 = 16 task 의 작업자 4 makespan · 포화 = 실행마다
  2,000 평가 × 3.783 ms (C4-A) 또는 5.113 ms (C5) · 고정분 0.17 s 의 근거 = 첫 표본 0.056 + 중지 → 반환 0.10 + 호출 사이 ≈ 0.01 s.
- **셀 단계의 고정분:** C4-A 의 T_a → S0 184 s · 단계 안 비측정 ≈ 19 s (1,044 − 1,025) · 단계 뒤 → g3 ≈ 226 s 에서 단계당 3–7 분을 잡았다 (착수 a · r 은 처음 한 번).

## 6. 정하지 못한 것

1. **RUN-N1 의 원인** — util 184–185 행에서 빈 배열이 생기는 조건 (util 을 읽지 않았다 · 승인 없음). 우리 입력 구성의 결함 여부도 정하지 못했다 (n_eval 1 오류가 Model 상태
   이월로 설명되지 않는다는 것까지만).
2. COBYQA 의 기본 초기 보간점 수 (2n + 1 로 기억하지만 이 저장소에서 확인하지 않았다) — 초안은 [추론 · 미확인] 으로만 쓴다.
3. 명목 격자에서 경고가 작업당 한 번만 stderr 에 찍히는지 (Python 경고 필터의 '같은 위치 한 번' 동작에 기댄 추론) — 상한 · 하한을 둘 다 적었다.
4. stderr 묶음 5,152 와 재평가 행 5,141 의 차 11 의 출처 (셀 11 개와 같은 수 · 부모 쪽 준비로 보이지만 확인하지 않았다).
5. Phase B 의 오류 비율 · 평가 수 · run wall (3 변수 프로파일 · τ 상자 · 1 변수 다듬기) — 실행 전에는 모른다.
6. C4-B 의 호출당 고정분 (봉인 파일 · 기록이 늘 때의 디스크 표본 시간 포함).
7. 실제 Phase B 기록 꼴의 크기 (STORE · 판독 · 봉인) — 구현 요청에서 꼴이 정해진 뒤 다시 센다.
8. 보존 util 사본 (`bdf78273…` · `reil_c5_pilot.py:65–66`) 과 받은 util (`3c19e45e…` · `reil_p0.py:49`) 의 바이트 차이 — 둘 다 열지 않았다. 합성 표본의 traceback (`util_LFP.py.txt:184 · 185`)
   과 C4-A 의 traceback (`util_LFP.py:184 · 185`) 이 같은 행 번호를 가리킨다는 것만 안다.

## 7. 어긋남 · 주의 (문서 · 브리핑 · 코드 사이)

1. **브리핑의 traceback 은 util 184 행만 적었다** — 기록은 184 (1,078 행) 와 185 (821 행) 둘이다 (검토 회신도 "184–185"). 초안은 둘 다 적는다.
2. **브리핑의 "unit 당 ~87–88 행"** — 실제 86–88 (86 이 17 unit · 87 이 3 · 88 이 2). 검토 회신 REVIEW.md:53 은 "86–88" 로 맞다.
3. **브리핑의 "n_eval ≈ 6"** — 실제 1–15 · 최빈 6 · n_eval 1 이 352 행 (시작점 자체에서 오류).
4. **브리핑이 C4-B 배열로 `reil_c4_arrays_20261013` 을 들었다** — 그것은 Phase A 배열 (`861c33ac…`) 이다. Phase B 의 배열은 `reil_c4_arrays_0b1_20261013` (`d122117f…`) 이고,
   C4-B 는 둘 다 쓴다 (Phase A 배열 = `phase_a_complete` 의 x0 대조).
5. 원장 §170 :4524 의 "오류 행은 모두 J_V 계열" 은 맞지만 정확히는 J_V **A1 · A2** 뿐이다 (J_V A0 0).
6. 원장 §47 :965 · §48 :1010 은 C4-0b1 합성 표본의 J_V A2 오류 둘을 적었으나 (같은 오류 서명), §170 의 RUN-N1 대조는 이 선례를 언급하지 않는다. 그 합성 표본은 승인 범위 밖
   실행으로 신고된 기록이다 (원장 :1008–1016) — 초안은 그 표시와 함께 인용한다.
7. C4-A 범위안 v1 :21 은 hb 를 "C4-B 용" 이라 했고 v2 :24 가 "C4-B 전용이 아니다" 로 고쳤다 (v2 가 유효).
8. 0b2 확인 요청 :46 은 (단위 · 좌표) 사이의 병렬을 허용했지만 hb 는 순차로 돈다 — 모순은 아니다 (허용 범위보다 좁게 구현).
9. **hb 와 C4-A ctx 의 어긋남 (코드):** hb 는 `ctx["max_q"]` · `ctx.get("sigma_v")` 를 쓰지만 C4-A 의 run-a ctx (run 1785–1786) 에는 둘이 없다. 시험 fixture 에는 있다
   (`tests/test_reil_c4_0b2.py:84`). `sigma_v` 가 빠지면 H2 가 예외 없이 UNFIT 이 된다 (hb 946 · h 942) — C4-B 진입점이 결속해야 한다 (초안 B3).
10. **hb 의 Phase B 집계 (코드):** `plan_counts` 의 phase_b 칸은 `registry` 가 생긴 (finalize 를 지난) (셀 · 영역) 만 보여 준다 (hb 1309 · 1389–1394) — 중간 중지의 집계가 없다
    (초안 B7 · §57 7-3 의 '중단 집계' 가 아직 열린 이유).
11. **StopRule_A 의 비용 규칙 (코드 · 문서):** v4 §3 I4 :181 의 "적격 8 (wave 안 누적)" 은 Phase A wave (5,632 · 128 task) 에 맞춘 것 — Phase B 의 4 task wave 에서는 닿지 않는다
    (초안 B6).
12. 정정 기록 (`REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md`) 의 RES-IF1 효력 조건이 "C4-A 의 b1 · b2 · c" 로 적혀 있어 C4-B 에 그대로 걸리지 않는다 (C4 v2 결정 5 는 C4-E / A / B
    모두에 identity 대조를 요구) — 한 줄 정정이 필요하다.
13. C4-A 의 기록 · 커밋 관문 (파일 50 MiB · 커밋 100 MiB · "나누거나 압축하지 않는다" exec v2 :559) 은 C4-A 규모에 맞았다 — C4-B 를 한 단계로 돌리면 걸린다는 것이 초안의
    추정이다 (§5). 검토 회신 RUN-N3 (REVIEW.md:80) 은 stderr 만 짚었다.
14. 감시 표본 · 규칙 tick 의 기록량은 실행 수가 아니라 측정 시간에 비례한다 (C4-A ≈ 19 / s) — C4-A 의 기록 설계를 그대로 쓰면 C4-B 의 긴 측정에서 감시 · 규칙 파일이 커진다.

## 8. 남은 일 (주 세션 · 1저자)

- 초안을 저장소에 둘지 (경로 · 이름 · 날짜) · 원장 § 덧붙임 · 발송문 (규율 8 · 요청 ID 제안 `REIL-C4B-SCOPE-v1`) 은 주 세션 몫이다. 이 초안은 그 어느 것도 하지 않았다.
- U1 의 (가) 를 1저자가 승인하면 util 정적 읽기는 별도 기록 (읽은 행 범위 · 바이트 sha · 실행 0) 으로 한다.
- 초안의 [추정] 값 (stderr · 기록 크기 · RSS · 시간) 은 구현 요청서에서 실제 기록 꼴 · 셀 단계 결정 뒤 다시 센다.
