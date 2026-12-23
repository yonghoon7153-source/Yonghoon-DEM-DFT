---
title: 우주배터리 트랙 허브 — LEO 우주 데이터센터 · 극한 열환경 황화물 전고체전지 (1저자 = 사용자)
date: 2026-11-29
updated: 2026-12-23
tags: [우주배터리, space-battery, lpscl, thermal-cycling, mission-model, track-hub]
status: 개설 · R1 R2 R3 끝 · 사이트 첫 판 · R3b 대기 · HTCS 하위 가지 (12-16) · 우주 HTCS 카드 초안 개정 2 (12-22 · proposed · 재확인 GX 두 회신 대조 끝 12-22: Codex 조건부 GO · agy ⚑보조 NO-GO · 사용자 답 12-23 = 여섯 칸 다 권고대로 → 라벨 논문 다섯을 읽었고 여는 조건이 안 참 → 계산 없이 닫음 12-23 (사용자))
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: single-source
---

# 우주배터리 트랙 허브

> 개설 2026-11-29 — 사용자 *"난 우주배터리 박사가 될려고 해"* · *"용훈 포메이션에는 '우주배터리' 로 정의해서 일 진행해보자"*.
> 계획 R1–R6 은 사용자 *"R은 권고대로 해줘"* (2026-11-29).
> 이 문서는 **허브**다. 기획 원문은 `kb/projects/space_battery/v3_1_final/` 에 해시 그대로 있고, 여기에는 어디에 무엇이 있는지와 **우리 쪽 규칙**만 적는다.

## 1. 트랙

- **1저자 = 사용자** (ESW · cascade 와 같은 꼴 — 결정이 그 자리에서 나고 통지할 제3자가 없다). 용훈 포메이션 절 제목은 `우주배터리 (1저자 = 사용자)`.
- **무엇을 하나** — 기획 v3.1 FINAL 의 1차 대상은 LEO 우주 데이터센터 ESS 이고, 지상 실험실에서 LPSCl 기준 full cell 의
  저온 방치 후 회복 · 반복 열사이클 · 고온 구동을 열 · 화학 · 기계로 나눠 재는 것이다 (원문 `knowledge/00_RESEARCH_CHARTER.md` §1).
  극저온 직접 충방전 · 방사선 · TVAC · 비행 인증은 장기 확장으로 뺐다 (같은 곳 · 결정 D05 · D08).
- **우리 몫 (계산)** — 기획의 계산 게이트 K0–K5 (`knowledge/03_DOE_AND_COMPUTE_GATES.md` §3):
  K0 DFT 기준 · K1–K2 MLIP · K3 DEM/FEM · K4 소규모 최적화 · K5 PKA 방사선 (장기 · 일반 MLIP 금지).
  대규모 계산은 기획 안에서도 사전 승인 대상이고, 우리 쪽은 그대로 **보고량 카드 → 결정 원장** 순서를 밟는다 (CLAUDE.md §계산 규율).
- **실험 몫** (G0 · Tier 1–4) 은 랩 실물 정보 **L01–L05** (기준 셀 · 지그와 채널 · TC3-ME-065 매뉴얼 · 외부 −80 °C 설비 · 확보 가능 유료 PDF) 가 있어야 시작한다.
  원문 `knowledge/07_USER_APPROVAL.md` 에 빈칸으로 있다 — 채울 때 사용자에게 묻는다.

## 2. 기획 원문 — 외부 · 고치지 않는다

| 파일 (`kb/projects/space_battery/v3_1_final/`) | 무엇 |
|---|---|
| `00_FINAL_HANDOFF_GUIDE.md` | Claude Project 이식 인계 (zip 안) |
| `00_FINAL_INTEGRATED_HANDOFF_GUIDE.md` | 사용자가 따로 올린 통합 인계 가이드 — 두 zip 안내 · 8 대 릴리스 게이트 (zip 안 파일과 다르다) |
| `ORIGINAL_DATA_INDEX.md` | FULL ARCHIVE 원자료 색인 |
| `knowledge/00_RESEARCH_CHARTER.md` | 목적 · 9 원칙 · 가설 H1–H6 · 로드맵 |
| `knowledge/01_EVIDENCE_AUDIT.md` | 근거 감사 |
| `knowledge/02_MISSION_SYSTEM_MODEL.md` | 시나리오 A–E · 팩 질량 · 방열판 · 보온 대 동면 |
| `knowledge/03_DOE_AND_COMPUTE_GATES.md` | G0 · 실험 Tier 1–4 · 계산 K0–K5 |
| `knowledge/04_RESEARCH_OPERATIONS.md` | 연구 운영 |
| `knowledge/05_CLAIM_REGISTER.csv` | 주장 등록부 V01–V30 |
| `knowledge/06_DECISION_LOG.md` | 기획 결정 D01–D10 |
| `knowledge/07_USER_APPROVAL.md` | 승인 기록 · L01–L05 빈칸 |
| `PROVENANCE.json` · `MANIFEST.sha256` | zip sha256 · MANIFEST 대조 10/10 · 넣지 않은 것 |

규칙:
- **원문은 고치지 않는다.** 바뀐 판단은 이 허브에 `⏩ 날짜` 로 적는다.
- **주장 30 건의 상태는 기획이 매긴 것이다 — 우리 판정이 아니다.** 우리 확인은 원문 digest 의 '우주 임무 관점' 절에서만 나오고,
  `litdb/_curation/space_reading_list.json` 의 `our_check` 칸에 모인다.
- **기획의 수치는 기획의 1차 모델 계산이다** (방열판 면적 · 팩 질량 · 보온 교차점 등) — 우리 db 값과 섞지 않고, 인용할 때 기획 수치라고 밝힌다
  (문헌 소환값을 다루는 규칙과 같다).
- **기획의 결정 D01–D10 은 그 기획 안의 승인이다** — `db/governance/decisions.json` 항목이 아니다. 이 트랙에서 우리가 정하는 것은 원장에 따로 등록한다.
- 넣지 않은 것: prompts 둘 (다른 Claude Project 용 지시문 — 여기서는 자료일 뿐) · FULL ARCHIVE 의 PDF · Excel · 보고서 · 스크립트 · 중첩 zip
  (`PROVENANCE.json` `not_imported`). 재현 스크립트는 실행하지 않았다.

## 3. 지도 — 한 줄씩 (자세한 것은 원문)

- **시나리오 A–E** (`02` §1): A 지속 일조 LEO DC (dawn-dusk) · B 주기 일식 LEO DC · C 장기 정지 · safe mode · D 달 표면 · 14 일 월야 · E 심우주.
- **가설 H1–H6** (`00` §3): H1 저온 방치 후 회복 · H2 반복 열사이클 ≠ 같은 누적 체류 · H3 고온 수송 이득 대 계면 열화 · H4 적층압 경계 · CTE 불일치 ·
  H5 병목 맞춤 도핑 · 계면 공학 · H6 넓은 온도창의 시스템 순절감.
- **게이트**: G0 (장비 · 시설 · 더미 지그 P(T) · 기준 셀) → 실험 Tier 1 (6–12 셀) … Tier 4 · 계산 K0–K5 (`03`).
- **로드맵**: Phase 0 착수 검증 → 단기 0–6 개월 (H1 · H2 · H4 파일럿) → 중기 6–18 개월 (H3 · H5 · H6) → 장기 18 개월+ (`00` §4).

## 4. 가지와의 연결 — 합치지 않고 링크로만

| 가지 | 이 트랙에서 맡을 자리 (연결 계획) |
|---|---|
| dft (`claude/friendly-meitner-lldvar` · 이 repo 본 가지) | K0 — LPSCl 무질서 · E_hull · NEB · C_ij · 계면 반응 · 띠틈. 우리 규율 그대로 (고정셀 + EOS · fixed-occ 띠틈 · 수송값은 상대 차이만 · UMA 는 Li₃N 금지) |
| dem (`claude/stoic-knuth-NObVQ` · 복합전극 다짐 · 기공률 · ASR) | K3 — 비등온 DEM/FEM (기획은 DOE B 접촉 손실이 확인된 뒤 착수) · H4 적층압 · 접촉 |
| bms (`claude/14-gate-code-review-9qkx05` · MPM · 대시보드) | MPM 기계 거동과 팩 쪽 — H4 · H6 손익 계산의 입력 |
| 전기화학 (`claude/battery-charge-discharge-webapp-dq4ja3` · 앱 · 패키지) | 셀 시험 DOE 의 충방전 · EIS 해석 (그 가지는 자기 집 · main 에 안 합친다 — 그 가지 ADR 0009) |
| lit-reader | 우주 문헌 세 장 (space-mission · space-thermal · space-heritage). 표지는 litdb 쪽에서 단다 |
| main | 'Initial commit' 하나뿐 — 쓰지 않는다 |

- **cascade 는 이 트랙으로 들어온다 (사용자 2026-11-30 *"cascade의 결과랑 흐름들은 우주배터리에 통합이 될거야 · 스토리도 그렇고"*)** —
  cascade 는 dft 가지 안의 캠페인이라 가지 머지가 아니라 **이야기 · 결과의 통합**이다. 들어오는 것: 묶음 2 마감
  (`db/properties/cascade_axes_bundle2_closed_2026_11_11.json` · 허용 · 금지 문장은 그 파일에서만) · 웹앱 `/cascade#bundle2` · 남은 결정
  'DFT 확인 후보 카드' (사용자 결정 대기 — 이제 이 허브의 §7 에서 다룬다). 아직 통합 문서 · 사이트 장면은 만들지 않았다 (어느 가설 · 시나리오에
  붙일지는 사용자와 정한다).
- **HTCS 는 이 트랙의 하위 가지다 (사용자 2026-12-16 *"htcs를 우주배터리 하위로 용훈 포메이션 조정해줘"*)** — 정의 `kb/concepts/htcs.md`.
  순서는 사용자 12-16 *"s6을 먼저해보고 … 이걸로 가볼까"* 그대로: ① **S6 도펀트 풀 감사** (로드맵 `kb/projects/screening_roadmap_2026_07.md` S6 —
  cascade 의 큐레이션이 'MP 규칙으로 뽑은 이원 화합물' 나열과 같은지 · 규칙 카드를 결과 전에 ·
  ⚠ 큐레이션은 47 이 아니라 **계획 91 종** (산화물 37 · 할로젠화물 38 · 황화물 11 · 질화물 5 — 47 은 06-29 에 끝난 O·F 부분집합) · 카드 §0) →
  ② **우주 HTCS 카드** — 초안 12-22 · 반박 GW 뒤 개정 1 · 라벨 논문 다섯 뒤 개정 2 (proposed · `D-2026-12-22-space-htcs-solubility-map` · `db/properties/space_htcs_estimand_2026_12_22.json`) · MP 규칙 목록 → UMA 도구 시험 → 등급 지도 → DFT 몇 개 (MP 계면 반응은 기록만) · 1저자 = 사용자 · 묶음 3C 마감 · K1 보류 마감의 금지 문장을 지킨다 · ⏹ **12-23 닫힘** (2 단 전 · 계산 0 · 사용자 12-23 17:05 *'HTCS 1호 닫기'* · §6 표)
  (⚠ 12-16 문구의 '후보 수천' 은 S6 실측으로 이원 화합물 731 → 규칙 뒤 원소 · 산화수 76 이다).
  용훈 포메이션에서는 따로 절을 만들지 않고 `우주배터리 (1저자 = 사용자)` 절 안의 행 (HTCS · S6 감사 / HTCS · 우주 카드) 으로 싣는다.
- 가지들은 서로 독립 프로젝트다 (bms 가지의 BRANCHES.md) — **머지하지 않는다**.
- 가지의 사실 (파일 · 커밋) 은 R5 도구 `tools/space/build_atlas.py` 가 `git show origin/<가지>:…` 로 **커밋 해시와 같이** 뽑는다. 이 문서에 손으로 옮겨 적지 않는다. 

## 5. 문헌

- **읽기 목록 원장 (한 곳)**: `litdb/_curation/space_reading_list.json` — 사용자가 먹일 논문 · 받을 문서 · 기획 ZIP 문헌 · 이미 있는 digest 를 한 줄씩.
  웹앱 `/literature` 의 🚀 우주 묶음과 주제 칩이 여기서 읽는다. **상태 (들어옴 · 먹일 것 · 기획 ZIP 정리 대기 · 문서) 는 손으로 적지 않는다** —
  slug 의 digest 파일이 있느냐로 화면이 계산한다.
- **digest 표지 (lit-reader 가 읽는다)**: 새 digest 머리 태그 줄에 `[우주]` + 본문 한 줄 주석 `<!-- space: scenario=A,B · hyp=H1,H2 · claim=V02 -->`.
  값은 읽기 목록 항목과 같아야 한다 — 다르면 웹앱 시험이 빨간불을 낸다.
- **옛 digest 4 편** (lu2024 Li₂ZrO₃ 저온 계면 · damore2022 LPSCl CTE · Alabdali 2024 DEM 응력 · So 2022 DEM 압축) 은 대피 규칙상 이 세션에서 고치지 않는다 —
  읽기 목록에 slug 로 걸어 웹앱에는 보이게 했고, digest 머리 표지는 복귀 뒤 단다 (복귀 카드 ■6 에 적는다).
- **논문 에이전트**: `.claude/agents/litdb-curator.md` 의 '우주 임무 관점' 절 — 시나리오 · 가설 · 주장 번호에 대응시키고,
  주장 상태에 대한 우리 확인은 **원문을 대조했을 때만** 적는다.

## 6. 진행

| 단계 | 상태 |
|---|---|
| R1 트랙 등록 (CLAUDE.md 1저자 절 · open_items ⏭) | 끝 (11-29) |
| R2 기획 원문 반입 + 출처 해시 + 이 허브 | 끝 (11-29) |
| R3 문헌 표지 · 읽기 목록 · 에이전트 절 · 웹앱 우주 묶음 | 끝 (11-29) — 시험 `webapp/tests/test_space_literature.py` 11 |
| R3b 기획 ZIP 문헌 16 편 digest | 끝 15/16 (11-29 · Codex · OpenAI API) — 남은 하나 Starlink ABW 덱은 공개 확인 전 보류 (12-01 다시 봄: 웹 검색 · NTRS 결과에 SpaceX · Starlink 발표 없음 · nasa.gov 는 이 환경에서 못 엶 → 그대로 보류 · 공개 확인은 사용자) · 읽기 목록 전체 39 중 digest 37 (나머지 = ESA ECSS 문서) · 옛 digest 넷 (§5) 표지는 복귀 뒤 (복귀 카드 `kb/projects/handoff_2026_12_01_return_to_origin.md` §0 ■6) |
| HTCS · S6 도펀트 풀 감사 (하위 가지 · 12-16) | ✅ **12-22 판독 · 닫힘** (카드 §9) — 결정 `D-2026-12-16-s6-dopant-pool-audit` active (사용자 12-21 '다 권고대로') · MP 2026.09.28 · 쌍 N_auto 387 (10²–10³ 확인) · 91 명단과 겹침 82 · ③ 자동에만 **305** · ④ 명단에만 8 (Li 일곱 · As) → 라벨 '누락이 열 이상 — §2c(b) 1 순위 근거' (풀을 넓히는 계산은 사용자) · ③ 원소 23 · 민감도 96 변형 다 ③ ≥ 102 · citable false · `db/properties/dopant_pool_audit.json` · 도구 `tools/cascade/dopant_pool_audit.py` · 기록 `kb/projects/s6_dopant_pool_audit_blocks_2026_12_16.md` |
| HTCS · 우주 카드 (하위 가지 · 12-16) | ⏹ **12-23 닫힘 (사용자 12-23 17:05 *'HTCS 1호 닫기'* · 계산 0 건 · GPU 0 시간)** — 다시 여는 조건은 마감 기록에만 있다 — `db/properties/space_htcs_closed_2026_12_23.json` · `D-2026-12-23-space-htcs-closed-before-stage2` · 논문 다섯을 더해도 단순한 규칙 둘이 시험을 넘어서, 미리 정한 여는 조건이 안 찼다 (GX 대조표 8 절) · 아래는 카드 기록이다 — 🟡 **초안 개정 2 · 12-22 (proposed · 에너지 계산 0 건)** — `db/properties/space_htcs_estimand_2026_12_22.json` · `D-2026-12-22-space-htcs-solubility-map` · 묻는 것 = 도펀트가 '논문에서 단상으로 보고된 도펀트' 쪽인가 (개정 2 에서 좁힘 — 전에는 '격자에 들어가는가' · 새 축 ⑧ 녹는 에너지 · UMA · 등급만 · eV 비인용) · 차례: 0 단 규칙 목록 ✅ (731 → 원소 · 산화수 76 → 셀 122 · 후보 자격 39) → 1 단 MP 계면 반응 (기록만) → 2 단 알려진 도펀트 시험 (녹음 Ag · Mg · Si · Al · Ca 대 거의 안 녹음 Y · La · Nd · Sb · Ta · 뒤집힌 짝 ≤ 3/25 · 꼭 맞는 짝 넷 · 우연 0.020 · 단순한 규칙 둘도 넘어서 '떨어지면 멈추는 문' 으로만) → 3 단 지도 104 셀 (후보가 될 수 있는 27 줄 먼저) → 4 단 DFT (3 단 전에 개정 · 비준) · 반박 GW 두 곳 다 NO-GO → ✅ 사용자 답 12-22 *'모두 권고대로 진행'* → 개정 1 에 반영 (대조표 §7 `kb/reviews/claude_GW_reconcile_space_htcs_card_2026_12_22.md`) · 도구 `tools/space/htcs_designs.py` (판정 규칙 · 카드 대조까지 코드 · selftest 185) · ⚠ 상한 90 GPU-h 가 전체 어림 101 – 252 보다 작다 → 속도 시험 뒤 한 번 다시 정함 · ✅ 라벨 논문 다섯 읽음 (12-22 · Choi 2022 · Adeli 2021 · Shanbhag 2026 · Härtel 2024 · Zhang 2020) → 라벨 표 다시 (Ca 녹음 · Ga 미정) → 개정 2 (`3b889b39f`) · ⚠ '거의 안 녹음' 다섯이 다 같이 넣은 보고라 금속 탓인지 같이 넣은 것 탓인지 못 가른다 (Zn · Ga 는 두 보고가 반대) → 미리 정한 갈래대로 질문을 좁힘 · 재확인 GX (`kb/reviews/codex_GX_prompt_space_htcs_card_rev2_2026_12_22.md`): ✅ Codex 조건부 GO (12-22 · 우리 재현 끝 `kb/reviews/claude_GX_repro_2026_12_22/README.md` — Ca 미정 · Ga 거의 안 녹음 · 결측 규칙 고칠 것 · 2 단은 중단 시험으로 유지 권고) · ✅ agy (⚑보조) NO-GO · '지금 닫기' (12-22) → 대조표 `kb/reviews/claude_GX_reconcile_space_htcs_card_rev2_2026_12_22.md` · ✅ 사용자 답 12-23 = 다 권고대로 (논문부터 · '단순한 규칙 둘이 떨어지는 라벨 표' 가 여는 조건) → 논문 다섯 읽음 → 안 열림 → 닫음 (사용자 12-23) |
| R4–R6 우주 사이트 — **독립 웹앱 · 독립 호스트** (사용자 11-29) · 우주 느낌 + 기업 페이지 꼴 · `space/` + 데이터 `space/data/atlas.json` (도구 `tools/space/build_atlas.py`) · 기본 호스트 claude.ai 공유 페이지 · 연구실 PC 는 `space/serve.py` · DFT 웹앱에 끼우지 않는다 | 첫 판 (11-29) — 여섯 절 · 공유 페이지 https://claude.ai/artifact/Fw1PvpghUbKY19uhiJfmYR (비공개 시작 · 11-29 까지 13 판 · 'A 와 B' 는 `#ab`) · 실행법 `space/README.md` · 장면마다 다듬기 대기 (사용자 점수) |

## 7. 열린 것 · 사용자 결정

- **cascade 통합 (사용자 11-30)** — cascade 결과 · 흐름을 어느 가설 · 시나리오에 붙일지 · 넘어온 결정 'DFT 확인 후보 카드' (§4 마지막 묶음 위 줄).
  ⏩ **12-01 사용자** *'cascade에서 했던 이런 스킬들을 우주배터리에 적합한 특성의 스크리닝에 맞게 최적화하는거야 · 우리가 계속 병목이었던게 각 축마다 랭킹등이 다른데 이걸 한번에 보고 1등을 뽑으려고 했던거 같아서'* — 통합 = cascade 스크리닝 도구 · 축을 **우주 임무에 맞는 특성** 스크리닝으로 고치는 것. 고칠 점 = **축마다 다른 순위를 한꺼번에 보고 1등 하나를 뽑지 않는다** (묶음 1 V2O5 → 민감도 Sb2O5 · SiO2 → 묶음 2 As2S3 · BaO … 로 축 집합마다 '1등' 이 바뀌었다). ⚠ 묶음 2 마감 범위 (`cascade_axes_bundle2_closed_2026_11_11.json` '닫는_범위' — 다른 순위 규칙 판 없음) 때문에 **묶음 2 자료에 규칙만 바꿔 다시 뽑는 것은 안 된다** — 재개 조건 ① (새 축 묶음 3 · 묶음 2 순위표를 나란히) 로만 연다.
  ⏩ **12-01 사용자 결정 (AskUserQuestion)** — ① 선택 규칙 = **시나리오별 문 + 주축 하나** (다른 축은 '호스트 LPSCl 보다 동률 폭 넘게 나빠지지 않으면 통과' 문으로만 · 1등은 시나리오 안에서만 · 동률 폭 안이면 공동) ② 시나리오 = **A · B · C 셋 다** (A 고온 계면 화학 · B 열사이클 부피 변화 · C 저온 — C 는 새 축이 채운다) ③ 새 축 = **산물 Li 수송 (BVSE)** (C 의 주축 · MP 구조 + 우리 BVSE 도구 · CPU 파이썬). ⏭ 카드 초안 (묶음 3 · 우주 판 · proposed) → 비준 → 도구 결과 전 커밋.
  ⏩ **12-01 EV (agy · NO-GO · P0 넷)** → 사용자 *'C 하나로 다시 짜기'* → 새 카드 **묶음 3C** (시나리오 C 하나 · 주축 ⑦ f_cond,3D(τ) · 구현 후보 bvlain 0.25.1 (MIT · eV BVSE) · 묶음 2 축은 비퇴보 문만 · A 는 뺌 · B 는 α(T) 카드가 생길 때까지 판정 없음) — `db/properties/cascade_axes_bundle3c_space_estimand_2026_12_01.json` · `D-2026-12-01-cascade-bundle3c-space` (proposed) · 계산 0 건 (토이 구조 둘만). 2 차 반박 `kb/reviews/agy_EZ_prompt_cascade_bundle3c_space_card_2026_12_01.md` (agy 먼저 · 보낼지는 사용자). 사용자 결정 여덟 (카드 §10 — τ 규칙 · Li₃P 의 P³⁻ 변수 없음 · 기준 물질 · softBV 반경 · ④ 문 호스트 규약 · +w · τ± · 분자 산물) 은 EZ 회신 뒤 비준과 함께.
  ⏩ **12-01 EZ (agy · ⚑보조 · GO 조건부 · P1 둘)** → 카드 개정 1 (홉 수 줄 빼고 'τ 를 장벽으로 인용 금지' · bvlain 변수 파일 해시 · 할라이드 = hull · 암염 두 판 다에서 이겨야 · G3 간격 0.10 eV · 200 이웃 폴백 · 문 통과 목록 먼저 봉인) → **사용자 비준 (active)** · §10 권고대로. ⏭ ⑦ 도구 (구조 받기 · 기준 물질 bvlain · G3 · τ 기록 · 산물 · 판독) 를 결과 전에 커밋 → 실행. Codex 는 토큰이 열리면 같은 요청서.
- L01–L05 실물 정보 — 실험 계획을 세울 때 묻는다.
- ESA ECSS 는 기획에 표준 번호가 없다 (포털만) — 어느 표준을 볼지 정해야 한다.
- 읽기 목록의 시나리오 · 가설 표지는 Claude 가 원문 (`05` 등록부 · `02` 시나리오 표) 을 보고 단 1차 배정이다 — 사용자가 바꾸면 읽기 목록만 고친다.

## 8. 계산 게이트 K0–K5 ↔ 우리 원장 (2026-12-01 · 값은 싣지 않는다 — 위치 · status 만)

> 기획 `knowledge/03_DOE_AND_COMPUTE_GATES.md` §3 의 항목마다 우리 원장에 무엇이 있는지 대조했다. **값은 원장에서만 읽는다**
> (`db/properties/canonical_registry.json` → `citation_hazards.json` → 결정 원장). 빈칸이 이 트랙의 첫 계산 후보다.

| 기획 항목 | 우리에게 있는 것 (원장 위치 · status) | 쓸 때 조건 · 빈칸 |
|---|---|---|
| K0 LPSCl 4a/4c 무질서 구조 | comp1 · comp2 · modelc 구조 · comp2 무질서 MD (`md-ea-comp2-disorder-d050` · provisional) · Feng 2020 · Wang 2020 이 드러낸 기록 세 건의 정식 분석 (open_items 🔔 ③ · 사용자 11-30 보류) | 무질서 배치 앙상블의 에너지 분포는 없다 |
| K0 E_hull | cascade 묶음 2 (도펀트 설계 · `db/properties/cascade_axes_bundle2_closed_2026_11_11.json`) | 허용 · 금지 문장은 그 마감 파일에서만 · LPSCl 자체 hull 은 MP 기준 (우리 DFT 아님) |
| K0 NEB | 결정 계 NEB (Li₂S · Li₃N · Li₃Nd · argyrodite 케이지 `argyrodite_cage_neb.json`) | 장벽 인용 = 홉 수 검산 한 줄 (`D-2026-09-27-barrier-hop-count`) · 계 간 상대 차이만 |
| K0 C_ij | relaxed-ion C_ij canonical 넷 (comp1 · comp2 · modelc · lpsocl) · B₀ BM3 canonical 다섯 | 0 K 결정값 — 다공질 복합전극 유효 E 와 다르다 (기획 K0 주의와 같은 말) |
| K0 계면 반응 에너지 | ESW grand potential · CEI (Nd) · [혁주] Li₂ZrO₃ 사다리 · Ag–C Q1/Q2 (각 트랙 카드 · 결정) | 0 K 열역학 — 고온 반응 속도 · T_onset 이 아니다 · 양극 쪽은 작동창 2.5–4.25 V 에서 판단 |
| K0 띠틈 | fixed-occ nscf canonical 넷 (comp1 · modelc · +B₂O₃ · LPSOCl) | — |
| K1–K2 α(T) | **⏹ 보류 마감 (2026-12-13 · `withheld` · `citable: false` · 머리값 없음)** — `db/properties/space_k1_lpscl_alpha_T_closed_2026_12_13.json` (`D-2026-12-13-space-k1-lpscl-alpha-t-closed` · G6 4.49σ + 293 K 1차 정상성 Q8 보류 · G8 fail 비유의 · 원시 진단 `f_hop=0` 느린 50–100 ps 요동) · 문헌 소환값은 별도 (D'Amore 2022 PBE0 QHA · `kb/literature_db/damore_2022_lpscl_symmetry_breaking_qha.md`) | 확정 α̅_V 없음(K3 설계 입력 금지) · 재개 시 500–1,000 ps + 긴 블록 SE + G8 분산 저감 새 카드 · 문헌값과 미혼합 |
| K1–K2 C_ij(T) | **없음** | — |
| K1–K2 D_Li(T) | MLIP-MD Ea (600 / 800 / 1000 K · modelc · lpsocl box331 gen2 canonical · 나머지 provisional · B₂O₃ 하나 철회) | 절대값 비인용 · Ea 도 계 간 상대 차이만 · 기획 창 (−20 … 60 °C) 은 잰 온도 밖 외삽 (기획 통제 ① 저온 희소 호핑) |
| K3 DEM/FEM | dem 가지 (복합전극 다짐) · W_ad (점착) · bms 가지 MPM | 기획은 DOE B 접촉 손실 확인 뒤 착수 |
| K4 소규모 최적화 | 후보 풀 = cascade (도핑) · B₂O₃ · Nd · LZO 코팅 | 기획은 지배 기전 확정 뒤 · 우주 HTCS 카드 (12-22 · proposed) 는 0–3 단만 앞서 준비하자는 제안 (카드 §10 Q3) |
| K5 PKA 방사선 | 없음 | 장기 · 일반 MLIP 금지 · 가속기 협력 전 착수 금지 |

- ⏭ 차례 (사용자 결정 · 2026-12-01 제안): ① cascade 를 어느 가설 · 시나리오에 붙일지 (§7) ② 첫 새 계산 = K1 α(T) 보고량 카드 §1–3 (LPSCl · UMA NPT · 기획 창 −20 … 60 °C) ③ 추출기 결함 셋 (도구 · 결정 불필요) ④ 사이트 장면 점수 (사용자).
