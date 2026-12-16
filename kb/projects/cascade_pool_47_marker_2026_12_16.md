---
title: cascade 풀 '47 종' 표시 — 지금 풀은 계획 91 종 (2026-12-16)
date: 2026-12-16
updated: 2026-12-16
tags: [cascade, dopant-pool, stale, htcs]
status: 확정 — 표시 끝 (12-16) · 웹앱 기본 화면은 47 뺌 (12-16 둘째) · 문서 47 은 그대로 두고 lint 로 막음 (12-16 셋째) · 봉인 기록은 그대로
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
| **89** | 문턱표 (게이트 평가) · 전구체 상 축만 — As₂S₃ · AlI₃ 가 없다. ESW 는 10-14 에 As₂S₃ 를 더해 **91**, 계면 (양극 셋 · Li 금속 · 탄소) 도 **91** | `db/properties/seminar_2026_10_13_cascade/p07_stage1_coverage_by_ledger.csv` (10-13 원장) · 옛 08-14 감사 (ESW 90 → 89) 는 `db/properties/cascade_pool_audit_v2.json` |
| **47** | 옛 06-29 판 — 등록이 멈춘 O·F 부분집합 (O 37 + F 10 · ESW 까지 채운 것) | `db/properties/cascade_v23_all_20260629_47species.csv` · `kb/methodology/cascade_pipeline_anatomy_2026_08_13.md` |

⇒ 풀 크기를 말할 때는 91 이에요 (이완 · ESW · 계면 91 · 문턱표 · 전구체 상 축만 89). 47 을 쓸 때는 *'옛 06-29 O·F 판'* 을 같이 적어요.
⚠ 정정 (12-16 둘째) — 처음 표시에서 내가 '게이트 평가 89' 만 적어 ESW · 계면도 89–90 인 것처럼 읽혔어요. 10-13 원장은 ESW · 계면 다 91 이에요.
  '90' 은 08-14 회수분 숫자예요 (As₂S₃ 3 건은 08-25 재실행에서 이완 · ESW 는 10-14 에 더함).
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

## 12-16 둘째 — 웹앱 기본 화면에서 47 을 뺐어요

사용자 *"이런 잔재들이 있잖아 · 그냥 47은 빼버려"* (`/cascade` 머리의 '숫자 네 개' 상자 캡처). 표지를 다는 것으로는 모자랐어요 — 표지 달린 47 이 잔재였어요.

- **기본 화면 (대시보드 · `/cascade` · `/elements` · `/composition`) 에서 옛 06-29 판 (47) 을 뺐어요.** 지우지 않고 보관함 (`?archive=1`) 에만 둬요.
  - `/cascade` — 탭 여섯 (Champions · 테마 · 안정성 3축 · Co-doping · 47종 리더보드 · 47종 깔때기) · 감사 그림 셋 (47 풀 위에서 만든 패널 · `data.CASCADE_POOL47_PANELS`) · 머리 타일 하나 (06-29 판 47) · 08-14 회수분 탭의 '옛 47종판' 줄 · 테마 진단 행 (이제 `?archive=1&view=diagnostic`).
  - `/elements` — 주황 칸 · 범례 · 카드 (카드 코드도 기본 응답에 안 실어요). `/composition` — rank · score 줄. 라벨 잇기 경고 (*같은 조성의 검증이 아니다*) 는 47 판과 무관해서 남겼어요.
- **머리 숫자를 원장에서 읽어요.** '숫자 네 개 (3,615 · 681 · 90 · 47)' → '숫자 세 개' = `data.cascade_pool_counts()` 가 10-13 원장 (`p07_stage1_coverage_by_ledger.csv`) 에서 읽은 **3,675 · 693 · 91** (옛 숫자는 08-14 v23 판 · 템플릿에 박혀 넉 달 낡았어요).
- **설명이 틀렸던 두 곳을 고쳤어요.** ① *'상위 10 개만 내려보내는 설계'* → 실제는 자리 조합 (양이온 자리 × 음이온 자리) 마다 에너지가 가장 낮은 시드만 내려보내요 (5 시드 중 1 · 조합 수만큼 · 예외 MgO 10 조합 → 4). ② 08-13 하이라이트의 *x=0.05* — 09-19 금지 (라벨은 농도가 아니다 · 셋 다 x = 0.25) 를 어기고 있었어요.
- **'90' 에 날짜를 달았어요** — ESW 탭 배지 · 회수분 탭 · 인용 표 · 내려받기 줄 (*08-14 판*). 지금 원장은 91 이라고 같이 적어요.
- **시험.** `test_default_screens_carry_no_old_47_pool` (기본 화면 여섯 · ⛔음성) + `test_old_47_pool_still_lives_in_the_archive` (양성 짝 — 음성시험이 헛것을 안 재는지). 결속 검사에 쿼리 표면 넷을 더했어요 (`_QUERY_SURFACES`) — 안 넣으면 codoping 표의 부인 (0.199) 과 47 순위표가 결속 검사 밖으로 빠져요.
  부인 원장 (`_DISCLAIMED`) 이 검사 밖 표면을 가리키면 그 자리에서 빨간불이에요 (선언이 한 번도 대조되지 않는 길을 막음).
  일부러 깨 본 다섯 (보드 탭 문 열기 · 주기율표 주의문 문 열기 · 조성 rank 문 열기 · 보관함 표면을 검사에서 빼기 · 보관함 라벨 지우기) 이 전부 빨간불로 잡혔어요.
- **화면으로 봤어요** (옛 판 = 1fc60d690 worktree · 새 판 = 작업 트리 · 1440 / 390 px · 네 화면 `/cascade` · `/` · `/elements` · `/composition/b2o3`).
  `ai_tell_check` 걸림 수는 옛 판과 같고 (전부 원래 있던 것 — 대비 · 묻힌 버튼 · 작은 터치 · 막힌 CDN 콘솔 오류) 하나가 줄었어요 —
  `/cascade` 폰 폭 가로 넘침 (scrollWidth 494 → 390 · 긴 파일 경로 · 이 페이지에만 `overflow-wrap:anywhere`). 제가 새로 만든 걸림 하나 (날짜로 시작하는 제목이 '구역 번호' 로 잡힘) 는 날짜를 꼬리로 옮겨 없앴어요.
  못 본 것: plotly · 3Dmol 그림 (이 컨테이너에서 CDN 이 막혀 빈칸) · 보관함 화면의 눈 확인 (시험으로만 봤어요).
- **그대로 둔 화면** — `/benchmarks` 교훈 · `/ledger` · `/governance` 원장 글 · `/seminar` 옛 덱 · `/todo` (open_items) · `/files` 파일 이름 (날짜 박힌 기록) · `/cascade/rebuild` *selftest 47/47* (다른 47).
- **별견 (안 고침)** — 08-14 회수분 탭의 '내려받기' 표가 원래부터 비어 있어요. 템플릿은 `V.downloads` (3 칸) 를 읽는데 목록은 `CASCADE_V2_META["downloads"]` (2 칸) 에 있어요. `/api/file` 의 opt-in 규칙을 정해야 고칠 수 있어요.

## 그대로 둔 것과 이유

사용자 12-16 밤 *'권고대로'* (질문: *'kb · litdb 문서에 있는 옛 47 표시는 그대로 둘까요'*) — 문서 쪽 47 은 더 지우지 않아요. 47 은 웹앱 기본 화면에서만 뺐고, 문서에는 표지만 달아 둬요.

| 대상 | 이유 |
|---|---|
| 회신 · 리뷰 원문 (`kb/reviews` 7 · `docs/reviews` 8) | 봉인 이력이에요. 회신 원문은 고쳐 쓰지 않아요 |
| 8 월 세미나 자료 (`kb/seminars` 28) | 이미 낸 발표 자료 그대로예요 |
| `db/properties` 데이터 · 카드 (17) · `db/governance/decisions.json` | 그 시점 기록이거나 봉인이에요. 파일 이름 (`…_47species.csv`) 도 기계 경로라 안 바꿔요 |
| 코드 (`tools` 18) · 시험 (`webapp/tests` 2) | 옛 판을 그리는 도구 (`plot_cascade_seminar_47.py` 등) · 변수 · 주석이에요 |
| 웹앱에서 이미 표시된 곳 | 처음엔 그대로 뒀는데 **12-16 둘째에 기본 화면에서 뺐어요** (아래 절). `cascade_diagnostic.html` · `data.py` 풀 정의 줄 · lessons · `app.py` 주석은 기록이라 그대로예요 |
| 이미 설명이 붙은 줄 | `litdb/comparison_vs_ours.md` 872 · 873 · xiao2019 310 · sendek2017 343 · `kb/methodology/cascade_rerank_runbook_2026_08_25.md` (*풀의 실제 크기 — 47종이 아니다*) · `kb/results/interface_axes_90_2026_08_19.md` 115 (07-28 파일 이름) |
| 다른 47 | Zhu 2020 황화물 47 종 표 (`kb/open_items.md` 2831 · 2832 · `kb/methodology/microstructure_ml_transfer_to_cascade_2026_08_25.md` 127) · cummins2002 digest · figures.json · `litdb/_curation/reading/batch_80_findings.md` 24 |

## 한계

- 표지는 줄마다 처음 나오는 '47 종' 하나에만 달았어요. 같은 줄의 두 번째는 앞 표지가 덮는다고 봤어요.
- 단위 없이 쓴 '47' (예 *47/47*) 은 정규식이 못 잡아요. 손으로 본 곳만 고쳤어요.
- ~~막는 장치는 없어요~~ → 12-16 셋째에 lint 를 넣었어요 (아래 절). 원장 항목은 여전히 문구 결속이 아니에요 (partial).

## 12-16 셋째 — 문서 47 은 그대로 두고 lint 로 막아요

사용자 12-16 밤 *'권고대로'* (문서의 옛 47 은 그대로) → *'근데 햇깔리지 않게 알지?'*.

- **빠진 두 줄을 찾았어요.** 검사를 처음 돌리니 `kb/open_items.md` T10 (*47종이 애초에 안정한 흔한 이성분 화합물로 큐레이션*) · T14 (*47종 횡단 사용*) 두 줄이 표지 없이 남아 있었어요 — 같은 표의 T9 · T11 은 첫 표시 때 달렸는데 이 둘은 스크립트가 놓쳤어요. 두 줄에 `(옛 06-29 판 · 지금 풀 91)` 을 달았어요.
- **검사** — `tools/kb_wiki.py lint` 가 kb · litdb · docs 의 마크다운에서 '47 종 · 47종 · 47 species · 47-species · 47 도펀트 · 47 dopant(s)' 줄을 찾아, 표지 · 머리 배너 · 예외 어디에도 안 걸리면 **오류**를 내요 (마무리 조건이 0 오류라 그냥 못 지나가요).
  예외는 코드 안 표 셋에 까닭과 함께 있어요: 폴더 (봉인 · 낸 자료 — kb/reviews · docs/reviews · kb/seminars) · 파일 (생성 색인 · 이 메모 · 재순위 런북) · 줄 글자 11 (같은 줄이 이미 설명하는 줄 · Zhu 2020 같은 다른 47). 예외 글자가 문서에서 사라지면 '낡은 예외' 경고를 내요.
- **확인** — selftest 양성 · 음성 (`python3 tools/kb_wiki.py --selftest` · pool47 PASS) · 실제 저장소 0 오류 · 일부러 깨기 셋 다 잡힘 (T10 표지 빼기 → 오류 · 살아 있는 문서에 표지 없는 '47 species' 한 줄 → 오류 · 예외 글자 지우기 → 낡은 예외 경고 · 되돌린 뒤 바이트 같음) · 코드 변이 여덟 다 빨강 (정규식 species 빼기 · 표지 무시 · 배너 창 0 · 배너 창 무한 · 낡은 예외 안 냄 · 폴더 예외 무시 · 숫자 앞보기 빼기 · 줄 예외 무시).
- **못 하는 것** — 단위 없는 맨숫자 47 (*47/47*) · 배너가 있는 문서 넷에 새로 쓴 줄 · 봉인 폴더 · 웹앱 · 코드 · db (웹앱은 `webapp/tests` 가 봐요) · 문장이 47 을 지금 풀로 썼는지 옛 판으로 썼는지는 몰라요 (표지가 있느냐만 봐요).
