---
title: cascade 풀 '47 종' 표시 — 지금 풀은 계획 91 종 (2026-12-16)
date: 2026-12-16
updated: 2026-12-16
tags: [cascade, dopant-pool, stale, htcs]
status: 확정 — 표시 끝 (12-16) · 봉인 기록은 그대로
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: empirical
evidenceScope: single-source
---

# cascade 풀 '47 종' 표시 — 지금 풀은 계획 91 종 (2026-12-16)

사용자 12-16 *"47 이것도 옛날 정보들인데 아직도 남아있네 · 91이 맞는거일거야 · 그 정보 해당하는거는 좀 표시좀 해놔봐"*.
cascade 도펀트 풀을 '47 종' 이라고 쓴 곳에 표지를 달았어요. 원장 쪽 표지는 `db/properties/citation_hazards.json` 의
`HZ-cascade-pool-47-stale` (STALE · partial) 이에요.

## 정본 — 풀 크기는 이 셋

| 숫자 | 뜻 | 근거 |
|---|---|---|
| **91** | 큐레이션 계획 도펀트 — O 37 · Cl 19 · S 11 · F 10 · Br 5 · N 5 · I 4 · 08-20~25 재실행으로 91 종 다 이완 | `db/properties/cascade_pool_accounting.csv` (머리 줄 *91 planned -> 89 scored* · 10-12 메모 · `cascade_all_302_2026_08_25.csv`) · `tools/doping/master_batch_273.sh` (PHASE_1A 37 + PHASE_1B 54) |
| **89** | 게이트 평가 — ESW 90 종 회수 → 89 종 | `db/properties/cascade_pool_audit_v2.json` (`headline`) |
| **47** | 옛 06-29 판 — 등록이 멈춘 O·F 부분집합 (O 37 + F 10 · ESW 까지 채운 것) | `db/properties/cascade_v23_all_20260629_47species.csv` · `kb/methodology/cascade_pipeline_anatomy_2026_08_13.md` |

⇒ 풀 크기를 말할 때는 91 (게이트 평가는 89) 이에요. 47 을 쓸 때는 *'옛 06-29 O·F 판'* 을 같이 적어요.
11-04 축 카드들과 S6 감사 카드 (`db/properties/dopant_pool_audit_card_2026_12_16.json`) 는 이미 91 을 써요.

## 한 것

1. **인라인 표지 — 문서 31 편 · 102 줄.** 줄에서 처음 나오는 '47 종' 뒤에 `(옛 06-29 판 · 지금 풀 91)` 을 붙였어요.
   스크립트가 줄 번호가 아니라 줄 글자로 찾아서 붙였어요 (30 편 · 100 줄). 단위가 없는 두 줄 (로드맵 S6 제목 · aqib2026 699 줄) 은 손으로 붙였어요.

   | 묶음 | 파일 (줄 수) |
   |---|---|
   | litdb 비교 · 목록 | `litdb/comparison_vs_ours.md` (13) · `litdb/INDEX.md` (4) |
   | litdb digest | anderson2024 (11) · kim2025_csp (11) · jung2026 (6) · jun2022 (5) · kim2026_hts (3) · kang2026 (2) · miao2023 (2) · sendek2017 (2) · xiao2019 (2) · zhu2020 (2) · aqib2026 · banik2022 · jang2023 · kim2026_li_argyrodite · lee2024 · lee2026_eecfp · ma2025 · ong2013 · tu2026 · xu2026 (각 1) |
   | litdb 강연 | `litdb/talks/lee2026_skku_mlip_materials_design.md` (4) |
   | 안내서 | `docs/cascade_pipeline_guide.md` (5) · `docs/cascade_pipeline_guide_codex_2026_08_11.md` (3 · CRLF 유지) · `docs/cascade_ml_integration_guide.md` (2) |
   | kb | `kb/projects/symposium_2026_competitive_analysis.md` (6) · `kb/open_items.md` (4) · `kb/projects/screening_roadmap_2026_07.md` (3) · `kb/methodology/cascade_lessons_transfer_2026_09_08.md` (1) · `kb/methodology/cascade_composition_family_2026_08_16.md` (1) |

2. **머리 배너 — 넷.** 본문 대부분이 47 로 쓰인 문서에는 맨 위에 한 단락을 달았어요:
   `docs/cascade_pipeline_guide.md` · `docs/cascade_pipeline_guide_codex_2026_08_11.md` · `kb/projects/screening_roadmap_2026_07.md` · `kb/methodology/cascade_pipeline_anatomy_2026_08_13.md`.
3. **손으로 고친 줄.** 로드맵 S6 에 *'⏩ 12-16 실행 — 비교 기준을 91 로'* 한 줄 · `kb/concepts/htcs.md` 81 줄 (계획 91 종 · 옛 47) ·
   Thakur 2026 digest 331 · 347 줄 (우리 cascade = 큐레이션 91 종).
4. **웹앱 화면.** `webapp/nav.py` 부제 (*도핑 스크리닝 감사 (계획 91종)*) · `webapp/data.py` METHOD_LINEAGE 다섯 줄 (91 로 고치거나 *47종판 시절 문구* 표지) ·
   08-13 하이라이트 두 줄 (*옛 06-29 판 · 지금 풀 91*) · `webapp/templates/cascade.html` 네 곳 (*옛 정본 47종 (06-29 판)*).
5. **원장.** `HZ-cascade-pool-47-stale` — '47' 맨숫자를 금지 문구로 넣지 않았어요 (다른 47 까지 전 화면 오탐이라 `binding_scope: partial`).

## 그대로 둔 것과 이유

| 대상 | 이유 |
|---|---|
| 회신 · 리뷰 원문 (`kb/reviews` 7 · `docs/reviews` 8) | 봉인 이력이에요. 회신 원문은 고쳐 쓰지 않아요 |
| 8 월 세미나 자료 (`kb/seminars` 28) | 이미 낸 발표 자료 그대로예요 |
| `db/properties` 데이터 · 카드 (17) · `db/governance/decisions.json` | 그 시점 기록이거나 봉인이에요. 파일 이름 (`…_47species.csv`) 도 기계 경로라 안 바꿔요 |
| 코드 (`tools` 18) · 시험 (`webapp/tests` 2) | 옛 판을 그리는 도구 (`plot_cascade_seminar_47.py` 등) · 변수 · 주석이에요 |
| 웹앱에서 이미 표시된 곳 | `elements.html` · `composition.html` · `cascade_diagnostic.html` · `data.py` 풀 정의 줄 · lessons · `app.py` 주석 — 08-14 부터 *superseded / historical 47종 스냅샷* 으로 적혀 있어요 |
| 이미 설명이 붙은 줄 | `litdb/comparison_vs_ours.md` 872 · 873 · xiao2019 310 · sendek2017 343 · `kb/methodology/cascade_rerank_runbook_2026_08_25.md` (*풀의 실제 크기 — 47종이 아니다*) · `kb/results/interface_axes_90_2026_08_19.md` 115 (07-28 파일 이름) |
| 다른 47 | Zhu 2020 황화물 47 종 표 (`kb/open_items.md` 2831 · 2832 · `kb/methodology/microstructure_ml_transfer_to_cascade_2026_08_25.md` 127) · cummins2002 digest · figures.json · `litdb/_curation/reading/batch_80_findings.md` 24 |

## 한계

- 표지는 줄마다 처음 나오는 '47 종' 하나에만 달았어요. 같은 줄의 두 번째는 앞 표지가 덮는다고 봤어요.
- 단위 없이 쓴 '47' (예 *47/47*) 은 정규식이 못 잡아요. 손으로 본 곳만 고쳤어요.
- 막는 장치는 없어요. 새 문서에 '47 종' 을 풀 크기로 쓰면 잡는 lint 는 아직 없고, 원장 항목도 문구 결속이 아니에요 (partial).
