---
title: "HTCS — 고처리량 계산 스크리닝: 정의와 우리 cascade 대조"
date: 2026-12-16
updated: 2026-12-23
tags: [htcs, high-throughput, screening, funnel, descriptor, cascade, li2s-cathode, concept]
status: 설명문 · 사용자 12-16 'Htcs 관련해서 웹서치하고 확실하게 정의하고 와봐' → 정의 정리 → '이어서 얘기해보자 ㅇㅇ' 로 카드화 · 우주배터리 하위 가지로 (12-16)
kind: concept
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: definition
evidenceScope: multi-source-mixed
---

# HTCS — 고처리량 계산 스크리닝

> 2026-12-16 사용자 질문 *"이거 우리 연구에 쓸 수 있나?"* (영상 한 장면) → *"Htcs 관련해서 웹서치하고 확실하게 정의하고 와봐"*.
> 결론: **모두가 쓰는 공식 정의 문장 하나는 없다.** 원조 논문들이 짚는 요소가 같아서, 그 요소의 묶음으로 정의한다.

## 1. 정의

HTCS (high-throughput computational screening) = 후보를 **규칙으로 많이 나열**하고, 모든 후보에 **같은 규약의 자동 계산**을 돌려
목표 성질을 대신하는 **지표 (descriptor)** 를 구한 뒤, **싼 계산부터 비싼 계산 순으로 단계적으로 걸러** 실험할 소수 후보
(또는 구조–물성 관계 · 성능 한계) 를 내는 방법이다.

### 다섯 요소 — 다 있어야 HTCS 라고 부른다

| # | 요소 | 뜻 | 빠지면 |
|---|---|---|---|
| 1 | 후보 라이브러리 | 어디서 · 어떤 규칙으로 뽑았는지 밝힌다 (데이터베이스 · 치환 규칙 · 생성 모델) | 골라 둔 목록의 일괄 계산 |
| 2 | 같은 규약의 자동 계산 | 후보마다 손으로 따로 맞추지 않는다 | 사례 연구 묶음 |
| 3 | descriptor | 계산할 수 있는 양이 목표 성질을 대신한다 (교과서 예: Greeley 2006 의 ΔG_H) | 목표 성질과 계산이 안 이어진다 |
| 4 | 단계적 거름 (funnel) | 싼 축을 먼저 건다 · 문턱이 곧 거르는 규칙이다 | 전수 계산 (스윕) |
| 5 | 산출물 | 순위 · 짧은 후보 목록 → 실험이나 더 정확한 계산으로 확인 · 데이터는 데이터베이스로 남긴다 | — |

- 목적은 후보 찾기만이 아니다 — Colón & Snurr 2014 초록이 후보 · 구조–물성 관계 · 성능 한계 셋을 같이 꼽는다.
- '몇 개부터 고처리량인가' 를 정한 숫자는 없다 — Pyzer-Knapp 2015 는 쓸 수 있는 계산 자원에 묶인 상대 개념으로 본다 (검색 발췌로만 확인).
- 약어 'HTCS' 는 MOF 같은 다공성 물질 쪽에서 많이 쓴다. 배터리 쪽은 대개 'high-throughput computational screening' 으로 풀어 쓴다.

## 2. 근거 — 원조 정의와 확인 수준

| 출처 | 무엇을 말하나 | 확인 수준 |
|---|---|---|
| Curtarolo et al., *Nat. Mater.*, 12, 191 (2013) · doi 10.1038/nmat3568 | HT computational materials design 을 세 단계로 — virtual materials growth (열역학 · 전자구조 계산) → rational materials storage (데이터베이스) → materials characterization and selection | 서지 = Crossref · 세 단계 이름 = 검색 발췌 (본문 못 염) |
| Pyzer-Knapp et al., *Annu. Rev. Mater. Res.*, 45, 195 (2015) · doi 10.1146/annurev-matsci-070214-020823 | 분자 쪽 이름 HTVS · "computational funnel" — 큰 라이브러리를 이론 계산으로 소수 후보로 줄인다 · '고처리량' 은 자원에 묶인 상대 개념 | funnel = Crossref 초록 원문 · 자원 상대 = 검색 발췌 |
| Afzal & Hachmann, arXiv 1902.03721v1 (2019) | *"A typical computational materials discovery effort includes four key stages (see Figure 1): (i) model development, (ii) candidate library generation, (iii) high-throughput screening, followed by (iv) data mining and informatics analyses."* | **원문 직접** (서론) |
| Colón & Snurr, *Chem. Soc. Rev.*, 43, 5735 (2014) · doi 10.1039/C4CS00070F | 목적 셋 — 후보 · 구조–물성 관계 · 성능 한계 | Crossref 초록 원문 |
| Greeley et al., *Nat. Mater.*, 5, 909 (2006) · doi 10.1038/nmat1752 | descriptor 교과서 예 — 이원 표면 합금 700 여 종을 수소 흡착 자유에너지 ΔG_H 로 걸러 BiPt | 서지 = Crossref · 내용 = 검색 초록 (본문 못 염) |

## 3. 규모 — 고체전해질 쪽 예 (문헌 소환값)

| 논문 | 깔때기 | 어디서 확인 |
|---|---|---|
| Sendek et al., *Energy Environ. Sci.*, 10, 306 (2017) | 12,831 → 317 → 21 (AIMD 1 종) | 7 월 로드맵 §2b · litdb |
| Xiao et al., *Joule*, 3, 1252 (2019) | 104,082 → … → 184 → 3 (NEB 6 종) | litdb `xiao2019_cathode_coating_screening` · 로드맵 |
| Kahle et al., *Energy Environ. Sci.*, 13, 928 (2020) | 15,855 → 4,963 (중복 제거) → … → FPMD 132 → 이온전도체 45 | litdb `kahle2020_ht_aimd_screening` |
| Thakur et al., *Energy Environ. Sci.*, 19, 3214 (2026) · doi 10.1039/D5EE07336G | 30,229 (COD 8,007 + ICSD 8,917 + MPDS 13,305) → 정수 점유 12,198 → 중복 제거 5,239 → 1,499 → 띠틈 > 1 eV 982 → pinball MD 851 → σ(1000 K) 문턱 132 → 문헌 기지 77 빼고 FPMD 55 → 저온까지 확산 9 | litdb `thakur2026_ht_fast_li_conductors_first_principles` (원문 arXiv v1 · 출판본과 다를 수 있음 · 그림 3 · 본문과 대조 12-16) |
| Jain et al., *Mater. Horiz.*, 13, 15 (2026) · doi 10.1039/D5MH01525A | DFT 만으로 하는 스크리닝은 보통 수백 후보에서 막혀 MLIP 가 들어왔다 | 검색 요약 |

## 4. 헷갈리는 말

- **HTVS** (high-throughput virtual screening) — 분자 · 약물 쪽 이름 · 같은 개념이다.
- **HTE** (high-throughput experimentation) — 실험 쪽 짝 (조합 합성).
- **역설계 · 생성 모델** — 후보를 만들어 목표에 맞춘다. 주어진 목록을 거르는 HTCS 와 다르다.
- **closed-loop · 능동 학습** — 모델이 다음 계산이나 실험을 고른다 (Jain 2026 리뷰의 주제).
- ⚠ **느슨한 사용** — 거름 없이 조성 몇 개를 다 계산하고도 'high-throughput' 이라 부르는 논문이 있다.
  jiang2022 (LPSCl Se 도핑) 는 9 조성을 끝까지 돌렸고 걸러진 후보가 0 이다 (litdb `jiang2022_se_doped_lpscl_high_throughput_dft` §4.5).

## 5. 최근 문헌이 짚는 한계

- **합성 가능성** — Di Gianluca et al., arXiv 2611.09671 (2026): 데이터베이스가 안정하다고 예측한 삼원 화합물 34 종을 아크 용해로 만들어 봤더니
  대부분 예측 구조로 안 나왔다 (무질서 변형 · 다상) (초록 직접).
- **거르는 기준이 좁다** — Nwabara et al., *J. Mater. Chem. A*, 13, 26041 (2025) · doi 10.1039/D5TA00331H: 대부분의 스크리닝이 비용 · 원료 수급 · 안전성을
  기준에 넣지 않는다 (검색 요약 · 원문 못 염).

## 6. 우리 cascade 를 이 정의에 대 보면

- 요소 2–5 는 갖췄다 — 같은 규약의 UMA · DFT 자동 계산 · 축마다 지표 · 싼 축 먼저 · 데이터는 `db/properties/`.
- **요소 1 이 약하다** — 큐레이션 (계획 91 종 · 옛 47 = 06-29 O·F 판) 은 규칙으로 나열한 게 아니라 골라 둔 목록이다. 7 월 로드맵 (`kb/projects/screening_roadmap_2026_07.md` §2b) 이
  cascade 를 '같은 계열 안에서 조성을 훑는 스캔' (host 고정 격자 개질) 으로 부른 것이 정의로 봐도 맞다.
  로드맵은 10⁴ 풀을 '안 한 게 아니라 없다' 고 판정했고, 그 근거를 S6 감사로 남겨 두었다 (12-16 MP 이원 화합물 받기 끝 · `kb/projects/s6_dopant_pool_audit_blocks_2026_12_16.md`). ⏩ 12-22 판독 · 닫힘: MP 2026.09.28 규칙 목록 쌍 387 (화합물 731) → 10²–10³ 확인 · 91 명단과 겹침 82 · 자동에만 305 ('누락이 열 이상' 라벨).
- **S6 감사** (MP 에서 규칙으로 도펀트 후보를 자동 나열 → 91 명단과 겹침 · 누락) 로 규칙 라이브러리 (요소 1 의 재료) 는 생겼다 (12-22 · `db/properties/dopant_pool_audit.json`).
  ⚠ 12-22 정정: 종전 문장은 'S6 를 하면 요소 1 이 채워져 정의상 HTCS 가 된다' 였다 — S6 은 덮은 범위를 세는 감사라, 그 라이브러리에 요소 2–5 를 거는 계산은 아직 없다
  (지금 계산은 여전히 91 명단에만 걸려 있다) ⇒ 정의상 HTCS 는 우주 HTCS 카드가 이 목록을 입력으로 돌릴 때다.
  ⏩ 12-22 우주 HTCS 카드 초안 (proposed · `D-2026-12-22-space-htcs-solubility-map` · `db/properties/space_htcs_estimand_2026_12_22.json`) — 이 목록에 요소 2–5 를 처음 거는 설계다: 731 → 원소 · 산화수 76 → 셀 122 · 지표 = 녹는 에너지 · 알려진 도펀트로 자를 먼저 시험.
  ⏹ **12-23 닫힘** (`D-2026-12-23-space-htcs-closed-before-stage2` · 사용자 12-23 17:05 *'HTCS 1호 닫기'*): 공개 실험 라벨로는 '계산이 단순한 규칙보다 나은가' 를 가르는 시험을 못 만들어 계산 없이 닫았다 ⇒ **우리가 정의상 HTCS 를 한 것은 아직 없다** (규칙으로 뽑은 목록만 남았다 · 다시 여는 조건은 `db/properties/space_htcs_closed_2026_12_23.json`).
  ⛔ 로드맵 S6 금지 그대로 — N_auto 를 '우리가 스크리닝한 후보 수' 로 쓰지 않는다 (감사 결과이지 실행 결과가 아니다).
- **어디에 속하나** — S6 감사 → 우주 HTCS 카드는 **우주배터리 트랙의 하위 가지**다 (사용자 12-16 · 1저자 = 사용자) — 허브 `kb/projects/space_battery_track_2026_11_29.md` §4 · §6.
- **Li₂S 양극 도핑 0 단계** (12-16 kgy 진행 · `kb/projects/li2s_cathode_doping_track_2026_12_08.md`) 는 자리 · 배열 축의 작은 깔때기다
  (UMA 이완 2,201 배치 → C* · 둘째 → DFT scf 11). 후보 도펀트는 실험 쪽 표에서 왔으므로 요소 1 은 여기도 큐레이션이다.
- "우리 깔때기에서 N 개가 살아남았다" 를 새 물질 발견 성적처럼 쓰면 과장이다 — 문제 설정이 발견이 아니라 개질이다.

## 7. 쓸 때 지킬 것 (우리 원장 규율)

- 데이터베이스 값 (MP 띠틈 · E_hull) 은 거르는 데만 쓴다 — 계산 방법이 달라 인용하지 않는다 · 띠틈 인용은 fixed-occupations nscf 값만.
- UMA 값은 상대 순위로만 쓴다 · Li₃N 에는 UMA 를 쓰지 않는다.
- 거르는 문턱은 결과를 보기 전에 카드에 적는다 — cascade v6 는 파일럿에 판정 기준을 안 걸고 40 런 (242.10 GPU-h) 을 다 돌려 자격 0/40 이었다
  (`db/properties/cascade_d_rel_closed_2026_10_01.json`).
- 우리 기계는 단일 노드에 GPU 몇 장이다 — DFT 수천 개는 못 돌린다. UMA 로 수백 종을 거르고 DFT 는 몇 개만 돌리는 꼴이 현실적이다.

## 8. 한계 · 반대 해석

- 정의 문장 하나가 아니라 합의 요소의 묶음이다. 요소 1 (규칙 나열) 을 덜 엄격하게 보는 쪽도 있다 — jiang2022 처럼 스윕도 'high-throughput' 으로 부르는 관행.
- 원문을 직접 읽은 것은 Afzal & Hachmann 본문과 Di Gianluca 초록뿐이다. Curtarolo · Pyzer-Knapp 의 정의 문장은 검색 발췌로만 봤다
  (Nature · Annual Reviews · RSC · Harvard 저장소는 이 환경에서 못 열었다). 서지 10 편은 Crossref 로 대조했다.
- Thakur 2026 은 litdb digest 가 들어오면 3 절 숫자를 원문 값으로 바꾼다.
