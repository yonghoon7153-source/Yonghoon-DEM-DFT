# batch 269 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · Zn 트랙 Zn-4)

대상: `cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2` · Zn-4 (Zn 배터리 축 1 순위 4 번 · 요청 PPT 3 장 '단계별 탈용매화') · 본문 12 쪽 + ESI 51 쪽 (SI 누락 없음)
서지: Shaochong Cao … Mingxin Ye, Jianfeng Shen, *Skin-like quasi-solid-state electrolytes for spontaneous zinc-ion dehydration toward ultra-stable zinc–iodine batteries*, *Energy Environ. Sci.* **18** (2025) 3395–3406 · DOI 10.1039/d4ee05527f

수계 Zn–I₂ 전지 — 실험 + 분자 덩어리 DFT + 고전 MD + COMSOL. 정독 질문 a–l 은 DEM · 가압 계획용이라 대부분 해당 없음. Zn 트랙의 계산 설계 내용은 카드 §3 · §4 · §10 과 `comparison_vs_ours_Zn.md` 에 있다.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (수계 하이드로겔 전해질 · 가압 없음).

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음.

## c — 항복·경도·크리프와 환산

- [c] `cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2` (Cao 2025 · EES) | TFB-TAPT@PPTA 인장 세기 5.5 MPa (GF 0.2 MPa) · 관통 힘 ≈7.8 N 대 ≈1.1 N | p.4 · 그림 1j · S8 · 카드 §5-4 | [인쇄] · 관통 [판독] | 하이드로겔 막 — SE · AM 과 무관 · 항복 정의 없음

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음.

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음.

## f — MPM 의 접촉 · 다물체 · 강체 결합 · 해상도

이 배치에 없음.

## g — 2D → 3D 전이

이 배치에 없음 (COMSOL 은 2D 단면 정성 그림 · 전이 논의 없음).

## h — DEM 에서 FE · MPM 으로 넘긴 선례

이 배치에 없음.

## i — 복합 양극의 압력별 기공

이 배치에 없음.

## j — 카드가 스스로 적은 한계 가운데 가압 · 탈압과 닿는 것

이 배치에 없음.

## k — DEM 의 한계

말 없음 (DEM 을 쓰지 않음).

## l — 소성변형이 왜 어려운가

말 없음.

## m — 받아들일 통찰

- [m] `cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2` (Cao 2025 · EES) | **탈용매화 비교의 끝점 규칙** — '−0.66 eV vs 7.09 eV' 는 끝점 (Zn(PPTA)₄²⁺ 대 맨 Zn²⁺) 이 달라 같은 반응이 아니다. 우리 Zn 트랙은 교환 (첫 물 → 리간드) 과 탈용매화 (같은 끝점의 첫 물 떼기) 를 표를 갈라 낸다 | 흐름 밖: Zn 트랙 허브 §2 ① · ② | 카드 §4 · §9 ① · 그림 3c [판독 §8]
- [m] 같은 카드 | **MD 결과 전 점검 셋** — 상자 전하 중성 (이 논문 −32 e) · D 를 bulk 문헌 값과 크기 대조 (이 논문 D(Zn²⁺) 1.19 Å²/ps = 물 자기확산의 ≈5 배) · MSD 가 상자보다 길면 unwrap · 표류 점검 | 흐름 밖: Zn 트랙 허브 §2 MD 길 · ⑤ 투과 | 카드 §9 ⑦ · ⑧ · ⑩ [카드 산술]
- [m] 같은 카드 | **ESP 보고 꼴** — 등치면 · 색 눈금 단위 · V_s 극값을 그림마다 · 비교 종은 한 눈금 (이 논문은 ±0.03 무단위 · ±50 · ±30 kcal/mol 셋 · 부호 누락) | 흐름 밖: Zn 트랙 허브 §2 ③ | 카드 §3-4 · §9 ⑤

## n — 논문 에이전트 후보

- [n] Y. Yang, H. Hua, Z. Lv, W. Meng, M. Zhang, H. Li, P. Lin, J. Yang, G. Chen, Y. Kang, Z. Wen, J. Zhao, C. C. Li, *ACS Energy Lett.*, 2023, **8**, 1959–1968 (서지 일부만 — 제목 원문 목록에 없음) | PPTA 하이드로겔 Zn 전해질 원 논문 — 아마이드–수화 Zn²⁺ 수소결합 · 음이온 고정 (카드 §6 ① · 원문 참고문헌 32) · Zn 트랙 ① · ② | litdb 확인 (2026-12-21): `papers/` 에 yang2023 없음 · 'PPTA' · 'aramid' grep 은 `luo2026_lis_separator_crystal_engineering_review` (Li–S 분리막 리뷰) 한 장뿐 — 이 논문 아님
- [n] T. Wei, L. e Mo, Y. Ren, H. Zhang, M. Wang, Y. He, P. Tan, Z. Li, W. Chen, L. Hu, *Energy Storage Mater.*, 2024, **70**, 103525 (서지 일부만) | 'HOMO 로 Zn²⁺ 강배위 · 안쪽 껍질 물 제거' 근거로 인용 (원문 참고문헌 37 · 카드 §9 ④) · Zn 트랙 ① | litdb 확인: `wei2024_…` 슬러그는 PTFE 건식 바인더 카드 (다른 논문) 뿐 · 이 논문 카드 없음
- [n] C. Kang, Z. Zhang, V. Wee, A. K. Usadi, D. C. Calabro, L. S. Baugh, S. Wang, Y. Wang, D. Zhao, *J. Am. Chem. Soc.*, 2020, **142**, 12995–13002 (서지 일부만) | TFB-TAPT 구멍 14 Å · 트리아진 COF 체거름 출처 (원문 참고문헌 35) · Zn 트랙 ⑤ 투과 모형 (COF 창) | litdb 확인: kang2020 없음 · 'TFB-TAPT' grep 0 (이 카드 빼고)

## 카드 문제

없음 (새 카드 · 다른 카드의 2 차 인용 없음). 원문 문제 18 건은 카드 §9.
