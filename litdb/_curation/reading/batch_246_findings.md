# batch 246 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-207)

대상: `li2026_ml_graph_microstructure_tpb_concurrent_channels_ssb_cathode_txm` · N-207 (후보 표 밖 · 1저자 12-18 'SDCP 논문에 새롭게 들어간 reference' 묶음 S3 직접 업로드 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청) · 본문 9 쪽 + SI 16 쪽
서지: Zebin Li, Shimao Deng, Yijin Liu, Jia-Mian Hu, *Machine Learning Enabled Graph Analysis of Particulate Composites: Application to Solid-State Battery Cathodes*, *ACS Energy Lett.* 11, 4334–4342 (2026) · DOI 10.1021/acsenergylett.5c04258

실험 영상 + ML 논문이다 — DEM · MPM · FEM 역학 계산 0 · DFT 0.  쪽 = 인쇄 쪽 (PDF n = 인쇄 4333 + n) · SI 쪽 = SI PDF 쪽.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (SE 층 530 MPa 1 분 한 점 · 기공 측정 없음 — 카드 §3-1)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (867 MPa 성형 → 셀 9 MPa · 되돌아옴 측정 없음)

## c — 항복·경도·크리프와 환산

이 배치에 없음

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음 (역학 측정 0 · 이웃 수 · 중심성은 연결 지표일 뿐 힘 사슬이 아니다)

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 경고·증거

- [g] `li2026_ml_graph_microstructure_tpb_concurrent_channels_ssb_cathode_txm` | 저자 스스로: 2D 조각에서 TPB 없어 보이는 NMC 가 3D 에선 TPB 를 가질 수 있음 · 대표 부피는 입자 100–1,000 개 (ref 45) 인데 *"significantly larger than the number of NMC particles herein"* · GNN 예측 '제한적' 의 이유로 2D · 작은 부피를 든다 | p.4339–4340 · `txt_p6_gnn_limited_2d_rve.png` · `txt_p7_rve_100_1000_ref45.png` | [인쇄] | 2D ↔ 3D 정량 비교는 없다 — 경고만

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음 (867 MPa 한 조건 · 기공 0 · 접촉 면적 · 국소 기공은 *"embedded within the TPB/channel descriptors"* 로 따로 시험하지 않음 — SI p.15–16 · `txt_s15_s16_confounders_embedded.png`)

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] `li2026_ml_graph_microstructure_tpb_concurrent_channels_ssb_cathode_txm` | 성형압 (530 · 867 MPa) · 셀 9 MPa 를 바꾸지 않았다 · 찍기 전 사이클 수 · 방전 끝 상태 [미확인] · 시료는 방전 뒤 1–2 일 이완 · 표면에서 떼어 낸 덩어리 | SI p.1–2 · `txt_s1_materials_530_867MPa_9MPa.png` · `txt_s1_s2_txm_ex_situ_20nm_detached.png` | [인쇄] · [미확인] | 압력 축 없음 — 지표만 가져온다

## k — DEM의 한계

- [k] `li2026_ml_graph_microstructure_tpb_concurrent_channels_ssb_cathode_txm` (Li et al., 2026, *ACS Energy Lett.*) | **말 없음** (DEM 을 쓰지 않는다) | — | [인쇄] | —

## l — 소성변형이 왜 어려운가

- [l] `li2026_ml_graph_microstructure_tpb_concurrent_channels_ssb_cathode_txm` (Li et al., 2026, *ACS Energy Lett.*) | **말 없음** | — | [인쇄] | —

## m — 받아들일 통찰

- [m] `li2026_ml_graph_microstructure_tpb_concurrent_channels_ssb_cathode_txm` | 이웃 판정 = 7×7 팽창 (최대 3 화소 = 60 nm [카드 산술]) 겹침 — *"near-boundary contact rather than true geometric overlap"* · NMC 마다 종류별 이웃 수를 센다 → 우리 접촉 그래프의 부분 배위수 · 판정 폭 (겹침 > 0 ↔ 간극 δ) 을 우리 정의로 따로 적는다 | SI p.3–4 · `txt_s3_dilation_7x7_edge_weight.png` · `txt_s4_neighbors_each_type_physical_contacts.png` | [인쇄] | SDCP ¶63 [43] 의 방법 근거 (12-08 정본 '맞음') · 0.15 µm 는 이 논문 값 아님
- [m] `li2026_ml_graph_microstructure_tpb_concurrent_channels_ssb_cathode_txm` | TPB = AM–SE–CA 삼각형 · 동시 Li⁺/e⁻ 통로 = AM 쌍이 SE 로도 · CA (또는 직접) 로도 이어짐 — 분극에서는 TPB 효과가 동시 통로를 넣으면 사라짐 (표 S3 p 0.17) → 우리 결과 전 대조 항목에 'AM 마다 삼각형 수 · 동시 통로 여부' 를 둘 다 올린다 | p.4337–4338 · 표 S1–S3 · `txt_s13_s14_anova_tpb_not_independent.png` | [인쇄] | 2D · 이완 상태 값 — 숫자는 옮기지 않는다
- [m] `li2026_ml_graph_microstructure_tpb_concurrent_channels_ssb_cathode_txm` | 가중 차수 (r ≈−0.60) 가 차수 (≈−0.29) 보다 세다 → 접촉 수보다 접촉 면적 가중 지표를 함께 뽑는다 | 그림 5a · `txt_p5_pearson_closeness_eigenvector.png` | [판독] · [인쇄] | 가중치 = 근접 화소 수의 축척판 (축척 [미확인])

## n — 논문 에이전트 후보

- [n] A. Shrivastava, N. Sharma, X. He, Y. Liu, K. Zhao, "On the scale of heterogeneity in composite electrodes of batteries," Proc. Natl. Acad. Sci. U.S.A. 122, no. 43 (2025): e2520136122 | 대표 부피 100–1,000 입자 — 우리 DEM 상자 크기 판단 | 참고 45 | litdb 카드 없음
- [n] S. Deng, Y. Wang, T. Sun, et al., "Impacts of the conductive networks on solid-state battery operation," Angew. Chem. 137, no. 39 (2025): e202511534 | 흑연/SSE 비를 바꾼 LCD · ECD · BLE 양극 — 이 논문 해석의 실험 짝 | 참고 38 | 카드 없음
- [n] J. Li, N. Sharma, Z. Jiang, et al., "Dynamics of particle network in composite battery cathodes," Science 376, no. 6592 (2022): 517–521 | 입자망 동역학 | 참고 43 | 카드 없음
- [n] Z. Jiang, J. Li, Y. Yang, et al., "Machine-learning-revealed statistics of the particle-carbon/binder detachment in lithium-ion battery cathodes," Nat. Commun. 11 (2020): 2310 | 입자–탄소 떨어짐 통계 | 참고 42 | 카드 없음
- [n] H. Hwang, H. Jeong, J. W. Cho, et al., "Machine learning-assisted microstructural quantification of multiphase cathode composites in all-solid-state batteries: Correlation with battery performance," Small 21, no. 10 (2025): e2410016 | ASSB 양극 ML 정량 선례 | 참고 28 | 카드 없음

## 카드 문제

없음 — 원문 쪽 어긋남 (오자 여섯 · 'interface area' ↔ 근접 화소 · '해상도' ↔ 화소 · 입자 크기 축척 · 그림 3c 합 · S5–S7 범위 · ref 40 인용 꼴) 은 카드 §3-9 에 적었다. SI 누락 없음.
