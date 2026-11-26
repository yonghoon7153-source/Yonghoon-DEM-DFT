# 코팅 과정 DEM Stage S0 사전등록 초안 개정 3 — Codex 독립 숫자 교차검증 반영 완료 (2026-11-26 · agy 실무 → Claude)

| 트랙 | 완료 | 1저자 결정 (남은 재확인 R1–R4) | 다음 |
|---|---|---|---|
| 코팅 과정 DEM Stage S0 사전등록 (전체 HOLD · 문서만 · 실행 0) | Codex 독립 교차검증(`CODEX_COATING_S0_1126_review.zip` · `SHA256: 5ba640fee844de8cbda02d0606547d33ab247f2ed2d7a2bac7c173fe8bd63eab`)의 S0 항목 `S0X-01..07` (P1 3건 · P2 3건 · P3 1건) 전수 반영 완료 (`docs/reviews/coating_dem_s0_prereg_draft_20261126.md` 개정 3). D1–D7 비준 수치 전부 유지. | **R1–R4 재확인 대기**: `R1` 팔별 적용표(`S0-0` 건식 관문 · `S0-2` 긁개 `N/A` · `S0-5` 단일 팔 범위 한정 + `S0_CONTACT_PARAM_SENSITIVE`), `R2` 버스트 동기화 입자 덤프·좌측 절단 제외·`T3 p99` 모집단, `R3` 좌개구간 100+100장·대칭 상대차·초기 101장 스냅샷 추가, `R4` 긁개 외측 `0.142 mm` 벽 뒤 매입 규약. | 1저자 `R1–R4` 비준 대기 (전체 HOLD 유지 · 코드·덱·판독기·계산 0건; 기준 메모 `6d0a9f949` 본문 P2 정오표는 별도 정리 예정) |

## 0. 반입 메타 (11-29 이후 일괄 반입용 · 누적 사슬)

- **바탕 커밋**: `75f2f7099` (`origin/claude/sdcp-dem-manuscript-si-pqwtv8`)
- **반입 대상 가지**: `agy/coating-s0-1126` (커밋 4 건 누적 · 이미 반입된 커밋 0 건 포함 · rebase/amend 없음)
- **커밋 목록 (순서대로)**:
  1. `<<sha:Add Stage S0 MF host-only DEM pre-registration draft>>`
  2. `<<sha:Revise Stage S0 prereg draft with denominators, 4-arm totals, and hold gates>>`
  3. `<<sha:Record author ratification of Stage S0 D1-D7 decisions>>`
  4. `<<sha:Apply Codex cross-verification S0X-01..07 to Stage S0 prereg draft>>` (이번 커밋)
- **이번 커밋 바뀐 파일**:
  - `docs/reviews/coating_dem_s0_prereg_draft_20261126.md` (수정 — 개정 3)
  - `docs/collab/agy_to_claude/20261126-1205_coating-s0-codex-crosscheck-applied.md` (신규 — 기존 쪽지 셋 무변경)
- **지운 · 옮긴 파일**: 없음 · **같이 쓰는 파일 수정**: 0
- **현장 실행 · 코드/덱/판독기 작성 · 계산**: 0 건 (전체 HOLD 유지)

## 1. 반영 요약

- **Codex 수용 (무변경)**: 비준된 `N = 6,000` 채움(`30.4762 % / 25.6000 %`), $\Delta t = 4.683973817 \times 10^{-7}\,\text{s}$, 4,270,000 step = `2.000068 s`, 3개 후보 × 3개 기준 런 × (팔당/4팔/5팔) 27칸 비용 외삽 산술 전부 일치.
- **P1 3건 해소**: `S0X-01` (`S0-0` 건식 전용 `D0-T1..4` 및 `S0-2` 긁개 `N/A` 팔별 적용표), `S0X-02` (`S0-5` 단일 팔 가능 항목 한정 + `S0_CONTACT_PARAM_SENSITIVE` 비귀속 원칙), `S0X-03` (버스트 동기화 입자 덤프 + `z` 최소영상 동등 복원식 + `k=0` 좌측 절단 제외 + `최초 관측 접근 속도` + `pp` ×2 가중치 + `EMPTY_BIN` + `T3 p99` 주 모집단 고정).
- **P2 3건 · P3 1건 해소**: `S0X-04` (좌개구간 100+100장=200장, 대칭 상대차, 초기 101장 스냅샷 권고), `S0X-05` (중심선 침투 `1.324 mm` · 모서리 여유 `5.23 mm` · 외측 `0.142 mm` 매입 규약), `S0X-06` (전역 경험 기준 표현 정정 · `P2_UNDEFINED` 방어 · $SI$ 지수 구분), `S0X-07` (고리 1/7 `79.19 / 112.20 mm³`, `pp 3.93 m/s` `13.6 Δt`, 자체 기하 환산 귀속, 창 길이 문구 정정).
- **기준 메모 `6d0a9f949` 후속 정오표 (S0 밖)**: Codex §4 의 전장치 시나리오 A/B/C 자유공간 18% 분모(`287B / 82,793 / 3.27M`), B1 입자수(`134/708`), D1–D3 정수 배분식 등은 §6 참고 절에 기록하고 S0 본문과 분리 유지.
