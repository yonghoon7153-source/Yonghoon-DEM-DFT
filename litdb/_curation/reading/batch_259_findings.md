# batch 259 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · 후보 표 N-210)

대상: `hu2026_facto_acks2_charge_density_mlip_reactive_electrode_electrolyte_interface` · N-210 (1저자 12-21 업로드 K2 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청) · 본문 24 쪽 + SI 12 쪽 (같은 PDF)
서지: Taiping Hu, Runze Liu, Li Fu, Chang Han, Siyuan Liu, Tianze Zheng, Sheng Gong, Bin Jin, Xinyan Wang, Wen Yan, Kuang Yu, Shenzhen Xu, *FACTO-ACKS2: A charge-density-informed machine learning interatomic potential for reactive electrode-electrolyte interfaces*, arXiv:2612.23832v1 [cond-mat.mtrl-sci] (2026-12-15 · 프리프린트 · DOI 없음)

MLIP 방법 논문이다 — DEM · MPM · FEM · 실험 0. 압력 · 입자 · 기공 0. 쪽 = PDF 쪽.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 경고·증거

이 배치에 없음

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것

이 배치에 없음 (응력 학습 0 · NVT 만 · 카드 §10-⑲)

## k — DEM 의 한계

말 없음 (DEM 을 쓰지 않음)

## l — 소성변형이 왜 어려운가

말 없음

## m — 받아들일 통찰

- [m] hu2026 (Hu et al. 2026 arXiv:2612.23832) | 국소 MLIP 의 계면 결손 세 가지 (컷오프 5–6 Å 밖 정전 · 전하밀도/전하 이동 · 전자 수 변화) 를 적은 문장 — 우리 UMA (국소 6 Å · 전하 0 고정) 계면 계산의 한계 서술 근거 · 흐름 밖: MLIP 선택 · T3 (Li | LPSCl) 해석 범위 | 카드 §2 · §7a · 논문 p2 (`txt_p2_locality_cutoff_5_6A.png`) | 인쇄
- [m] hu2026 | 반응 MD 검증은 반응 구간에서 — 이 논문은 500 ps 의 마지막 100 ps (분해가 거의 끝난 뒤) 만 DFT 재표지해 힘 오차가 시험셋보다 낮게 나옴 (힘 범위 ±5 vs 학습 ±15 eV/Å) · 흐름 밖: T3 를 돌리면 궤적 시간 층화로 단일점 고르기 | 카드 §5.2 · §10-③ · `Fig. 3a,b` | [판독] · [카드 추론]
- [m] hu2026 | 크기 시험은 원자당 오차로 · 1/Ω 정규화 지표 (역공간 전하밀도 RMSE) 는 셀 크기끼리 비교 안 함 — 이 논문에서 원자당 E 오차 0.70 → 2.02 meV/atom (늘어남) · 전하 RMSE 1.84e-5 → 8.76e-6 (줄어듦 · 정규화 효과와 구분 불가) · 흐름 밖: MLIP-MD 크기 수렴 보고 | 카드 §5.3 · §10-⑤ | 인쇄 + [카드 산술]
- [m] hu2026 | 능동학습 편차는 원자 평균 (σ̄_F) 만 보지 않는다 — 1000 원자 넘는 계에서 국소 결합 끊김을 희석 · 흐름 밖: 우리 MLIP 능동학습을 만들 때 최댓값 · 분위 같이 | 카드 §10-⑬ · 식 (41) | [카드 추론]

## n — 논문 에이전트 후보

- [n] Tsz Wai Ko, Jonas A. Finkler, Stefan Goedecker, and Jörg Behler. A fourth-generation high-dimensional neural network potential with accurate electrostatics including non-local charge transfer. Nature Communications, 12(1):398, 2021 | 전역 전하 평형 MLIP 원전 (QEq 꼴) — m 의 '국소 결손' 을 고치는 첫 실례 · 카드 §2 · §18 ref 21 | litdb papers/ grep 'ko2021' · 'fourth-generation' · 'hdnnp' → 없음
- [n] Dongjin Kim, Xiaoyu Wang, Santiago Vargas, Peichen Zhong, Daniel S. King, Theo Jaffrelot Inizan, and Bingqing Cheng. A universal augmentation framework for long-range electrostatics in machine learning interatomic potentials. Journal of Chemical Theory and Computation, 21(24):12709–12724, 2025 | 범용 MLIP 위에 장거리 정전을 덧붙이는 틀 — UMA 에 얹는 길의 후보 · 카드 §18 ref 27 | litdb grep 'augmentation' · 'kim2025_' 장거리 → 없음
- [n] T. Verstraelen, P. W. Ayers, V. Van Speybroeck, and M. Waroquier. ACKS2: Atom-condensed Kohn–Sham DFT approximated to second order. The Journal of Chemical Physics, 138(7):074108, 2013 | ACKS2 원전 (연성 행렬 · 해리 극한) — 카드 §4b · §10-⑧ 의 'X_ij 컷오프가 중성 극한을 강제' 판단의 원문 확인 | litdb grep 'verstraelen' · 'acks2' → 없음
- [n] Taiping Hu, Haichao Huang, Guobing Zhou, Xinyan Wang, Jiaxin Zhu, Zheng Cheng, Fangjia Fu, Xiaoxu Wang, Fuzhi Dai, Kuang Yu, and Shenzhen Xu. Observation of dendrite formation at Li metal-electrolyte interface by a machine-learning enhanced constant potential framework. Nature Communications, 16(1):7379, 2025 | 같은 1저자 · Li 금속 계면 정전위 MLIP-MD — 카드 §10-⑫ (전위 제어 없음) 의 짝 · T3 전위 의존 해석 | litdb grep 'hu2025' · 'constant potential' → 없음

## 카드 문제

- 이 카드와 어긋나는 기존 카드 없음 (이 논문을 가리킨 카드 0 · `git grep` ACKS2 · FACTO- · 2612.23832).
- 원문 문제 (이 카드 §10 · 21 건): 대조 모델 0 · 컷오프 · 비용 · 자료 · 코드 공개 0 · 500 ps 검증이 마지막 100 ps 만 · 학습 셀 크기 미기재 · 큰 셀 = 면내 2 배 [판독] · 전하 RMSE 1/Ω 셀 크기 의존 · 안 본 분자 약어 풀이 없음 · 비중성은 전하밀도만 (E · F 0) · Li–F '정확 재현' ↔ `Fig. S3` 3.0 Å ≈ 0.39 vs ≈ 0.60 e · 비단조 [판독] · CASSCF 분할 미기재 · 절대 에너지 산점 · LiC₄ 조성 · 무반응 · 정전위 0 · σ̄_F 원자 평균 · 무작위 90/10 · Γ 단일 · 표 S1 'DME = 디메틸 에테르' · '120,000 넘는' ↔ 119,700 [카드 산술] · 'LiC' · 'LiSi' 라벨 · EFS head (응력 0) · 분산 꼬리 · 의사퍼텐셜 이름 없음.
