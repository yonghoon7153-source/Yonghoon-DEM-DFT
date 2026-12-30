# 배치 449 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-30 · 듀엣3 · N-365)

카드 = `zhou2026_fmkd_foundation_model_knowledge_distillation_nep_md` (원문 = 본문 17 쪽 · SI 못 받음 · 크롭 30 = 그림 6 + 근거 문단 20 + 식 4).
서지 (k · l 인용용) = F. Zhou, W. Qiu, …, Z. Fan, Y. Liu, S. Yue, P. Ying, *Foundation-model knowledge distillation for high-throughput molecular dynamics across materials and interfaces*, arXiv:2612.44716v1 (2026 · 동료심사 전), DOI 10.48550/arXiv.2612.44716.
재료 = 금속 · 합금 · 고체 전해질 14 종 (이름은 α · β-Li₃PS₄ 만 본문에 있음 · Li₆PS₅Cl 이 들었는지 모름) · Na 금속과 t-Na₃SbS₄ 계면 · 물 · 산화물 밖에 여럿.  쪽 = PDF 쪽 p.N.

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
이 배치에 없음. (CuMoTaVW 합금의 원자 모사 압축 항복 10.14 ↔ 10.0 GPa 뿐 · Fig. 2f · 전해질과 활물질의 값 아님)

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
이 배치에 없음.

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
이 배치에 없음.

## k — DEM 의 한계 (서지: Zhou et al., arXiv:2612.44716v1, DOI 10.48550/arXiv.2612.44716)
- [k] zhou2026_fmkd_foundation_model_knowledge_distillation_nep_md | **말 없음** | — | — | —

## l — 소성변형이 왜 어려운가
- [l] zhou2026_fmkd_foundation_model_knowledge_distillation_nep_md | **말 없음** | — | — | —

## m — 받아들일 통찰
- [m] zhou2026_fmkd_foundation_model_knowledge_distillation_nep_md | **"DFT 와 가깝다" 의 상대를 셋으로 나눠 적는다**: 학생 ↔ 교사 (잘 베꼈나), 교사 라벨로 학습한 NEP ↔ 같은 구조에 DFT 라벨을 달아 학습한 NEP (라벨을 바꿔도 되나), 학생 ↔ 실험 (맞나).  전해질 14 종 · 56 조건의 Ea MAE 0.030 eV · log₁₀D MAE 0.061 dex 는 둘째다.  우리 쪽 = 흐름 밖: MLIP 결과를 적는 법 | p.2 · 5 · 13 · Fig. 4a · b (카드 §3-4 · 8) | [본문 + 카드 해석] | 물질 이름과 온도는 본문에 거의 없고 (SI 못 받음) 본문에 실린 전해질의 교사는 하나다.  실험 · DFT-MD 와의 대조는 본문에 없다
- [m] 같은 카드 | **MAE 와 R² 옆에 치우침과 범위를 함께 싣는다**: R² 0.968 은 Ea 0.15–0.83 eV 전체의 값이고 0.3 eV 아래 열 물질만 보면 0.52 다 (MAE 는 0.025 eV 로 나빠지지 않음).  D 는 56 점 가운데 46 점이 낮고, 산화물 (0.79 배) · 염화물 (0.84 배) 은 24 점 모두 낮다 | Fig. 4a · b (카드 §3-4) | [판독 + 카드 산술] | 점의 이름이 없어 어느 물질인지는 모른다.  점들은 물질마다 넷씩 묶여 서로 독립이 아니다.  크기는 전체 0.91 배로 작다
- [m] 같은 카드 | **기반 모형은 물성마다, 부분집합마다 따로 확인한다**: 물에서 분산 보정이 밀도를 1 % 안으로 맞춰도 EqV3-MPtrj 학생의 D 는 실험의 1.5 % 였고, Mg/물 자료에서 전체 힘 RMSE 가 0.038 ↔ 0.043 eV/Å [판독] 로 비슷한 두 교사가 수소만의 구조에서는 0.064 ↔ 0.279 로 갈렸다 | p.8 · Fig. 5a–c · i (카드 §3-6) | [본문 + 판독] | 이 확인에 쓴 잣대는 DFT 자료와 실험이다 (교사를 고르는 데에도 기준 자료가 든다).  전해질에서 교사를 바꾼 시험은 본문에 실리지 않았다 (SI 못 받음).  교사마다 범함수 · 유사퍼텐셜 · 학습 자료가 함께 달라 까닭은 이 자료로 갈라지지 않는다 [카드 해석] (저자는 셋이 *may all contribute* 라고 적음)
- [m] 같은 카드 | **계면 MD 의 완주와 맞음을 나눠 읽는다**: Na 금속과 t-Na₃SbS₄ 의 계면 (2,712 원자) 에서 40/40 완주는 저자의 말로 *numerical stability tests* 이고, 분해 (S ≥ 4 인 Sb 117 → 2 / 192) 는 따로 돌린 300 K · 1 ns 궤적 하나다 | p.5–6 · 13 · Fig. 4d (카드 §3-5) | [본문] | 처음부터 75 개가 S 넷 미만이다 [카드 산술].  견준 값은 본문에 없다.  FIRE+SR′ 30 개 중단과는 모형 · 반발 항 · 학습 구조가 함께 다르다

## n — 논문 에이전트 후보
- [n] Li, W. et al. LightPFP: A lightweight route to ab initio accuracy at scale. Preprint at arXiv 2510.23064v3 (2026). | 흐름 밖 — 교사의 치우침을 적은 DFT 로 고친 증류 · 카드 §14 | papers/ 파일 없음
- [n] Wang, R., Gao, Y., Wu, H. & Zhong, Z. Pre-training, fine-tuning, and distillation (PFD): Automatically generating machine learning force fields from universal models. Phys. Rev. Materials 9, 113802 (2025). | 흐름 밖 — 미세조정 뒤 증류 · 카드 §14 | papers/ 파일 없음
- [n] Liang, T. et al. NEP89: universal neuroevolution potential for inorganic and organic materials across 89 elements. Nat. Comput. Sci. 6, 789–801 (2026). | 흐름 밖 — 범용 NEP · 카드 §14 | papers/ 파일 없음
- [n] Wu, E. A. et al. New insights into the interphase between the Na metal anode and sulfide solid-state electrolytes: A joint experimental and computational study. ACS Appl. Mater. Interfaces 10, 10076–10086 (2018). | 흐름 밖 — Na 금속 계면 산물의 실험 · 카드 §14 | papers/ 파일 없음
- [n] Morrow, J. D., Gardner, J. L. A. & Deringer, V. L. How to validate machine-learned interatomic potentials. J. Chem. Phys. 158, 121501 (2023). | 흐름 밖 — 퍼텐셜 검증 지침 · 카드 §14 | papers/ 파일 없음

## 카드 문제
- 이 카드 안에서 찾은 문제 없음.  SI 를 못 받아 비어 있는 값은 카드 §12 에 모았다.
- 이웃 카드에서 틀린 줄은 찾지 못했다.
- 원문의 어긋남 (카드 §11): 큰 모순은 없음.  크기의 차가 글에 없는 자리 (W–H 압력은 그림에만 인쇄 · Mg/물의 5 ns 소모량 · 균열 앞면 · MoS₂ 마찰) 와, 결정 방향 [135] 가 참고 번호처럼 보이는 자리 (p.12) 뿐이다.
