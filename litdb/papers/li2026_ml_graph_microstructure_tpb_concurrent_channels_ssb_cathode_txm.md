<!-- digest 표준 양식 확장 (paper-level STANDALONE).  본 = choi2018_fibsem_3d_composite_cathode_microstructure_tpb_pore_decomposition.md (절 번호 체계 · 머리 요약 상자 · 메타 줄 · 의도 대조 · 그림 표 꼴).
     원문 = 출판본 (ACS Energy Lett. 2026, 11, 4334–4342 · Letter · 9 쪽 · CC-BY 4.0) + SI (16 쪽 · 그림 S1–S8 · 표 S1–S3).  본문이 부르는 SI 항목은 전부 SI 에 있다 (누락 없음).
     쪽 표기 = 본문은 인쇄 쪽 p.4334–p.4342 ↔ PDF 쪽 1–9 (PDF n = 인쇄 4333 + n) · SI 는 SI 쪽 (SI p.n = SI PDF n).  크롭 파일 이름의 pN · sN 과 figures.json 의 page 는 PDF 쪽이다.
     값 표지: [인쇄] = 본문 · SI · 그림 안 글자 · [판독] = 그림에서 읽은 값 (화소 위치로 축 보정 · 표 S1 신뢰구간 가운데와 교차 확인) ·
     [카드 산술] = 인쇄 · 판독 값으로 이 카드가 계산한 값 (식 병기) · [카드 해석] = 원문에 말이 없어 카드가 읽은 뜻 · [미확인] = 본문 9 쪽 + SI 16 쪽 전수에 없음.
     원문 25 쪽은 글자 층 추출 (줄 좌표 포함) + 그림 · 표 렌더로 전부 읽었다.  DEM · MPM · FEM · 원자 계산 없음 — 실험 영상 (싱크로트론 TXM) + ML 분할 + 그래프 분석 논문이다. -->
# Li · Deng · Liu · Hu (ACS Energy Lett. 2026) — 황화물 SSB 복합 양극 (LiNbO₃ 코팅 NMC811 : LPSCl : 흑연 = 6 : 4 : 2 질량) 의 TXM 2D 조각을 U-Net + watershed 로 나눠 입자 그래프 (노드 = 입자 · 간선 = 3 화소 팽창 겹침) 로 바꾸고, 삼상 경계 TPB (NMC–SSE–흑연 삼각형) · 동시 Li⁺/e⁻ 통로 · 그래프 중심성을 NMC 입자마다의 Ni K-edge 분포 (평균 · 표준편차 · 봉우리 거리) 와 묶은 microstructure graph 방법 논문 — NMC 350 개 중 TPB 48 · 동시 통로 136 · GNN 예측은 저자 말로 '제한적'

> slug `li2026_ml_graph_microstructure_tpb_concurrent_channels_ssb_cathode_txm` · DOI `10.1021/acsenergylett.5c04258` · type `experiment + ML image analysis (sync TXM Ni K-edge 2D slices · U-Net phase segmentation · watershed · microstructure graph · graph metrics · Welch t · two-way ANOVA · GNN) — TPB · percolation channel descriptor 정의 · DEM · MPM · 원자 계산 모델 없음` · PDF `S3. Machine Learning Enabled Graph Analysis of Particulate Composites.pdf` · SI `S3. Sup) Machine Learning Enabled Graph Analysis of Particulate Composites.pdf (16 쪽)` · digested `2026-12-18` · status ✅
>
> **저자**: Zebin Li ¹ · Shimao Deng ² · **Yijin Liu\*** ² · **Jia-Mian Hu\*** ¹ — ¹ Department of Materials Science and Engineering, University of Wisconsin–Madison · ² Walker Department of Mechanical Engineering, University of Texas at Austin — \* 교신 · *ACS Energy Lett.* **2026**, **11**, **4334–4342** (Letter · 호 6 [카드 해석 — 쪽 여백 내려받기 경로 '…/11/6/4334/…']) · 접수 2025-12-24 · 개정 2026-04-26 · 수락 2026-05-08 · 출판 2026-05-14 · © 2026 The Authors (CC-BY 4.0) · 연구비 = NSF CBET-2412157 / 2412156 · NSLS-II 18-ID (DE-SC0012704) · AFOSR FA9550-24-1-0159 · 원문 sha256 본문 `beb6a816…41214dc` · SI `040aa914…04d9e1c` (SDCP 판정 문서가 12-08 에 본 파일과 같다).
> **SDCP 원고와의 관계**: SDCP 원고 (Manuscript_Wiley v13) ¶63 의 참고문헌 **[43]** 이 이 논문이다 (12-08 교체 · 옛 [43] Zhang 2026 Nat. Energy 를 대신함) — 판정 정본 = `kb/papers/sdcp_v13_citation_check_dft_dem_2026_12_08.md` §7 · 이 카드 §0-2.
> **이웃 카드 (링크만)**: [`choi2018_fibsem_3d_composite_cathode_microstructure_tpb_pore_decomposition`](choi2018_fibsem_3d_composite_cathode_microstructure_tpb_pore_decomposition.md) (같은 'TPB' 낱말 · 그쪽은 **두 상** 경계 면적 · 3D FIB-SEM) · [`park2025_high_loading_cathode_cam_ratio_coordination_chemomechanics`](park2025_high_loading_cathode_cam_ratio_coordination_chemomechanics.md) (이 논문 ref 41 로 보임 · 배위수) · [`lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model`](lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model.md) (ref 44 · AM : SE 크기비 → TPB 밀도) · [`puls2024_interlab_benchmark_assb_cell_reproducibility_21_groups`](puls2024_interlab_benchmark_assb_cell_reproducibility_21_groups.md) (ref 40) · [`strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation`](strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation.md) · [`wang2025_miec_tis2_lps_three_phase_interface_lis_assb`](wang2025_miec_tis2_lps_three_phase_interface_lis_assb.md) (AM–SE–C 삼상 접점) · [`chang2026_li_percolation_interfacial_resistance_cathode_diagnostic`](chang2026_li_percolation_interfacial_resistance_cathode_diagnostic.md).
> **크롭**: 그림 · 표 **37 장** (도구 17 = 그림 1–6 · 그림 S1–S8 · 표 S1–S3 · 다시 자른 것 1 = 표 S1 (12-18 검수: 위 끝에 앞 문단 줄 조각이 비쳐 표 제목 바로 위에서 다시 자름) · 자동 캡션 10 개 정리 + 손 크롭 20 = 근거 문단 · 식 크롭 0 — 번호 붙은 식이 없다) — `figures.json` · 판독 값은 이 카드 §3 에 방법과 함께 적었다.

---

## 0. 결론 먼저 — 우리 질문에 대한 답

**한 문장**: UW–Madison (Hu) · UT Austin (Liu) 그룹이 황화물 전고체 양극 — **LiNbO₃ 코팅 NMC811 (NEI) : Li₆PS₅Cl (NEI) : 흑연 = 6 : 4 : 2 질량** · 40 mg 을 **867 MPa · 2 분** 으로 SE 층 (150 mg · 530 MPa · 1 분) 위에 굳힘 · 셀 조임 **9 MPa** · 0.1 C 2 회 후 0.33 C · 2.8–4.3 V — 을 방전 뒤 **1–2 일 지나 ex situ** 로 NSLS-II FXI (18-ID) TXM 에서 **화소 20 nm · Ni K-edge 8210–8700 eV 63 단계** 로 찍고, 그 **2D 가상 조각** 을 이중 주의 U-Net (3 단 · 100 장 70/15/15) 으로 NMC · SSE · 흑연 · 배경 상 분할 → 거리 지도 watershed (볼록도 0.95 반복) 로 입자 하나하나 나눔 → **입자 = 노드 (크기 = 마스크 화소 수) · 7×7 정사각 팽창 (최대 3 화소 = 60 nm [카드 산술] · 체비쇼프) 이 다른 마스크와 겹치면 간선 (가중치 = 겹친 화소 수의 '비례 축척판')** 인 그래프를 **73 장** 자동으로 만들었다.  그 위에서 ① **TPB = NMC–SSE–흑연 세 노드가 서로 이어진 삼각형** · ② **동시 Li⁺/e⁻ 통로 = 두 NMC 가 SSE 로도, 흑연 (또는 NMC 직접 접촉) 으로도 이어짐** · ③ 그래프 중심성 9 가지 (차수 · 가중 차수 · 군집 계수 · 매개 · 근접 · 고유벡터 · NMC/SSE/흑연 이웃 수) 를 세고, NMC 입자마다 Ni K-edge 에너지 분포의 **평균 (= 'SOC') · 표준편차 (= '불균일도 heterogeneity') · 봉우리 거리 (= '분극 polarization')** 와 견주었다.  **350 NMC 중 TPB 에 든 것 48 · 동시 통로에 든 것 136** — 두 경우 모두 'SOC' 평균은 차이 없고 (p 0.54 · 0.35) 불균일도 · 분극이 낮다 (TPB: 불균일도 p 0.0017 · 분극 p 0.028 · 동시 통로: p 2.3 × 10⁻⁸ · 1.2 × 10⁻⁷ · 표 S1) — **2 원 분산분석 (표 S2 · S3) 에서 분극의 TPB 효과는 동시 통로를 넣으면 사라진다 (p 0.17)**.  Pearson r 는 9 지표 모두 음수 · 가장 센 것 = **가중 차수 (불균일도 r ≈ −0.60 [판독])** · 근접 · 고유벡터 · SSE 이웃 수.  GNN (이종 그래프 · NNConv 2 층) 의 예측은 저자 말로 *'limited predictive capability'* (p.4339).

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| ① 복합 양극 조성 · 성형 · 운전 | NMC811 (LiNbO₃ 코팅) : LPSCl : 흑연 **6 : 4 : 2 질량** (= 50 : 33.3 : 16.7 wt%) · 부피비 ≈ **27.5 : 53.2 : 19.3 %** [카드 산술 — ρ 가정 NMC811 4.75 · LPSCl 1.64 · 흑연 2.26 g cm⁻³] · SE 층 150 mg 530 MPa 1 분 → 양극 40 mg **867 MPa 2 분** · Li 100 µm (더 누르지 않음) · 셀 **9 MPa** · 입경 · 기공 · 두께 [미확인] | [인쇄] SI p.1 · `txt_s1_materials_530_867MPa_9MPa.png` |
| ② 영상 조건 | TXM FXI 18-ID · **화소 20 nm** (본문 p.4340 은 *'spatial resolution of 20 nm'*) · 0–180° fly scan · Ni K-edge 8210–8700 eV 63 단계 · TXM-Wizard · 분석 = **2D 가상 조각** · **ex situ · 셀 준비 후 1–2 일** · 입자를 *'gently detached from the electrode surface'* 해 모세관에 봉함 · 찍기 전 사이클 수 [미확인] | [인쇄] SI p.1–3 · `txt_s1_s2_txm_ex_situ_20nm_detached.png` |
| ③ ★ '접촉' (이웃) 판정 규칙 | 상 분할 마스크는 서로 겹칠 수 없음 → **7×7 정사각 구조 요소로 팽창 (모든 방향 최대 3 화소 · 체비쇼프)** 한 마스크가 다른 마스크와 겹치면 이웃 · 겹친 화소 수 = *'extent of near-boundary contact rather than true geometric overlap'* · 간선 가중치 = 그 수의 *'scaled version'* (축척 [미확인]) · 본문은 *'edge thickness is proportional to the interface area'* (p.4336) · GNN 쪽은 *'edges denote physical contacts'* (SI p.4) | [인쇄] SI p.3–4 · `txt_s3_dilation_7x7_edge_weight.png` · `txt_s4_neighbors_each_type_physical_contacts.png` · `txt_p3_edge_thickness_node_size.png` |
| ④ ★ 입자마다 종류별 이웃 수 | *'we also count the number of neighbors of each type, i.e., the number of NMC, SSE, and graphite neighbors, around each NMC particle'* (SI p.4) — 그림 5a 의 세 지표 · 분포 숫자 (평균 이웃 수) 는 **인쇄 없음** [미확인] · 그림 S6 판독: SSE 이웃 0–4 개 · 대부분 1 개 [판독] | [인쇄] SI p.4 · [판독] 그림 S5–S7 |
| ⑤ ★ TPB · 동시 통로 수 | TPB 에 든 NMC **48 / 350** (13.7 % [카드 산술]) · TPB 1 개 · 2 개에 드는 NMC 가 대부분 (그림 3b: 1 개 ≈32 · 2 개 ≈13 · 3 개 1 · 4 개 2 [판독 · 1 개 = 48 − 16 카드 산술]) · 동시 통로 NMC **136 / 350** (38.9 % [카드 산술]) · 가장 가까운 NMC 로 가는 길 (그림 3c): NMC→SSE→NMC ≈71 · NMC→흑연→NMC ≈30 · NMC→흑연→SSE→NMC ≈18 · 직접 NMC↔NMC ≈6 [판독 · 합 ≈125 ≠ 350 — 무엇을 셌는지 [미확인]] | [인쇄] p.4337–4338 · [판독] 그림 3 · `txt_p4_48_of_350_tpb_effect.png` · `txt_p5_136_of_350_concurrent.png` |
| ⑥ 미세구조 ↔ 전기화학 효과 크기 | TPB 유무 차 (판독 평균): 'SOC' +0.03 eV · 불균일도 1.29 ↔ 1.42 · 분극 1.57 ↔ 1.77 eV / 동시 통로 유무: 1.30 ↔ 1.49 · 1.55 ↔ 1.91 eV [판독 · 표 S1 CI 가운데와 일치] · Cohen d −0.29 ~ −0.58 (작음–중간) | [판독] 그림 4e–g · 5c–e · [인쇄] 표 S1 |
| ⑦ 크기비 → TPB 밀도 (DEM 축 고리) | *'tuning the particle size ratio between the active material and the solid electrolyte can potentially regulate the TPB density and network connectivity'* — **ref 44 (Lee 2025 Joule) 의 결과를 옮긴 문장** · 이 논문 자신은 크기비를 바꾸지 않았다 · 같은 데이터에서 NMC 크기 ↔ 전기화학 상태 산점도 = *'no clear pattern'* (그림 S8) | [인쇄] p.4339 · SI p.15 · `txt_p6_size_ratio_tpb_ref44.png` |
| ⑧ 대표 부피 | 저자 스스로: 대표 부피는 입자 **100–1,000 개** (ref 45 · Shrivastava PNAS 2025) 인데 *'significantly larger than the number of NMC particles herein'* · 2D 조각에서 TPB 없어 보이는 NMC 가 3D 에선 TPB 를 가질 수 있음 | [인쇄] p.4339–4340 · `txt_p7_rve_100_1000_ref45.png` · `txt_p6_gnn_limited_2d_rve.png` |
| ⑨ 압력별 · 운전 중 · 3D | **없음** — 성형 한 조건 · 방전 후 이완된 한 상태 · 2D 조각 · 떼어 낸 입자 덩어리 | 원문 전수 |

⛔ **한정어 (떼지 말 것)**: ① 모든 지표는 **2D TXM 조각 위의 화소 그래프** — 3D 배위수 · 3D 접촉 수와 같은 양이 아니다 (2D 단면의 이웃 수는 3D 보다 작게 나온다 [카드 해석]) ② '이웃 · 접촉' = **팽창 3 화소 (≈60 nm) 안의 근접** 을 포함 — 진짜 맞닿음만 센 것이 아니다 (SI p.3 저자 문장) ③ 시료 = 전극 표면에서 **떼어 낸 입자 덩어리** · ex situ · 방전 후 1–2 일 이완 — 그림 2 · 4 · 5 의 한 장에 물체 ≈8–12 개 [판독] ④ 'SOC · heterogeneity · polarization' 은 **Ni K-edge 에너지 분포의 평균 · 표준편차 · 봉우리 거리 (eV)** 를 부른 이름 — 전기화학 측정량이 아니다 (저자도 Δx · ΔSOC 환산은 하지 않는다고 적음 · SI p.3–4) ⑤ 'TPB size' = NMC–SSE–흑연 삼각형의 '둘레' — 단위 · 계산법 [미확인] (간선 가중치 합으로 보임 [카드 해석]).
⇒ **절대값 전이: 0 건** (2D · 근접 포함 이웃 · 떼어 낸 덩어리 · 흑연 도전재 · 이완 상태).  전이되는 것은 **지표 정의 다섯** (종류별 이웃 수 · TPB 삼각형 · 동시 통로 · 가중 차수 = 계면 크기 가중 · 중심성) 과 **판정 규칙 하나** (팽창 폭으로 근접 이웃까지 셈 — 폭이 결과를 바꾼다) 이다.

---

## 0-1. ★ DFT / DEM 분류 (1저자 요청 '잘 분류해서')

| 축 | 판정 | 근거 |
|---|---|---|
| **DFT** | **0** — 원자 계산 · MLIP · AIMD · 에너지 장벽 없음 | 본문 · SI 전수 (Ni K-edge 는 실험 분광 · 원자가 계산 없음) |
| **DEM** | **들어감 — 단, 관측 지표 정의 축 (값 전이 없음)** | 우리 DEM 은 3D 입자 접촉망을 이미 가진다 → 이 논문의 **종류별 이웃 수 · TPB 삼각형 · 동시 Li⁺/e⁻ 통로 · 가중 차수 · 근접/고유벡터 중심성** 은 우리 접촉 그래프에서 그대로 셀 수 있는 지표다 (결과 전 대조 항목 · 단계 7 비교 대상).  이 논문 자신은 DEM · 모델 · 압밀 계산이 없다 |
| 비교표 | `comparison_vs_ours_DEM.md` §B-Rint ② 문헌 (탄소 접합 · 전하 채널 계면) 에 한 줄 · `comparison_vs_ours.md` (DFT J-블록) 에는 넣지 않음 · INDEX.md (SE 축) 넣지 않음 | §7 |
| INDEX_DEM 묶음 | '복합양극 미세구조 · percolation' (slug 의 microstructure) | build_index |

---

## 0-2. ★ 고른 의도 대조 (1저자 12-18 *'sdcp 논문에 새롭게 들어간 reference 논문들'* · 큐 S3)

의도 원문: *"아 이건 sdcp 논문에 새롭게 들어간 reference 논문들인데 이것도 진행해줘"* + *"dft, dem 잘 분류해서 써줭"* + *"본문 읽고 sup 같은거 누락됐다 싶으면 얘기해줘"* — 큐 메모 = *"Microstructure/DEM-relevant"*.

| 의도의 문장 | 판정 | 원문 위치 · 값 |
|---|---|---|
| SDCP 원고의 새 참고문헌 — 원고 ¶63 [43] 문장 (*"counting the distinct conductive entities within a 0.15 µm shell surrounding each AM particle"*) 이 기대는 방법 | **채움 (방법 인용으로 맞음 — 12-08 정본 판정과 같음)** | 입자마다 · 경계에서 정한 폭 안 · 종류별 개체를 센다: SI p.3 팽창 규칙 + SI p.4 *'number of NMC, SSE, and graphite neighbors, around each NMC particle'* · 폭 = **최대 3 화소 = 60 nm** (2D · 체비쇼프) — **0.15 µm 는 이 논문 값이 아니다** (원고 쪽 폭) · 판정 정본 `kb/papers/sdcp_v13_citation_check_dft_dem_2026_12_08.md` §7 (12-08: 본문만 보고 '반만 맞음' → SI 를 보고 '맞음') |
| "dft, dem 잘 분류" | **채움** | §0-1 — DFT 0 · DEM = 지표 정의 축 |
| "sup 누락됐다 싶으면" | **채움 — 누락 없음** | 본문이 부르는 SI 항목 (그림 S1–S8 · 표 S1–S3 · 방법 절 · 교란 요인 분석) 이 SI 16 쪽에 전부 있다 |
| 큐 메모 "Microstructure/DEM-relevant" | **일부** | 미세구조 지표 = 맞다 · DEM 계산 · 입자 크기 분포 · 압력 계열은 없다 |

⇒ **의도 대조 결과: 채움** (SDCP [43] 인용 맥락 · 분류 · SI 확인) — DEM 쪽은 '지표 정의' 까지만 주고 값은 주지 않는다.

---

## 1. 한 줄 요약
싱크로트론 TXM 영상을 ML 로 자동 분할해 **입자 그래프** 로 바꾸면, 다상 입자 복합체 (여기서는 황화물 SSB 양극) 의 **삼상 경계와 동시 이온/전자 통로를 입자마다 셀 수 있고**, 그 수가 많은 NMC 입자일수록 Ni 산화 상태 분포가 덜 퍼지고 (불균일도 ↓) 두 봉우리가 덜 벌어진다 (분극 ↓) — 다만 2D · 작은 부피 · 떼어 낸 시료라 효과 크기는 작고 GNN 예측력은 제한적이라는 방법 시연 논문이다.

---

## 2. 메타

| 항목 | 값 |
|---|---|
| 종류 | Letter (실험 영상 + ML) · 본문 9 쪽 (그림 6) · SI 16 쪽 (그림 S1–S8 · 표 S1–S3 · 참고문헌 S1–S9 [카드 해석 — SI 꼬리 목록]) |
| 시료 | 황화물 ASSB 양극 복합체 1 종 (조성 하나 · 성형 하나 · 셀 하나 [카드 해석 — 셀 수 인쇄 없음]) |
| 영상 수 | U-Net 학습 **100 장** (사람 주석 · 70/15/15) · 그래프 **73 장** (*'73 new original X-ray microstructure images'*) · NMC **350 개** |
| 통계 | Welch t (표 S1 · p · Cohen d · 95 % CI) · 2 원 분산분석 (로그 변환 · 표 S2 · S3) · Pearson r (그림 5a) |
| 코드 · 데이터 | 공개 여부 [미확인 — 본문 · SI 에 저장소 · 데이터 문장 없음] |
| arXiv 판 | 2512.16085v1 (SDCP 판정 문서 12-08 기록 · 이 카드는 출판본만 봄) |

---

## 3. 핵심 수치 (★ 전부 쪽 · 표지 병기)

### 3-1. ★ 재료 · 셀 · 운전 (SI p.1 · `txt_s1_materials_530_867MPa_9MPa.png`)
- [인쇄] NMC811 = LiNi₀.₈Co₀.₁Mn₀.₁O₂ 분말 · **LiNbO₃ 코팅** (NEI) · SE = Li₆PS₅Cl (NEI) · 음극 = Li 금속 · 양극 = NMC811 : LPSCl : 흑연 **6 : 4 : 2 질량** (*'thoroughly mixing'* · 혼합 방법 · 시간 [미확인]).
- [인쇄] SE 층: **습식 볼밀 LPSCl 150 mg** (SI ref 1) · PEEK 몰드 **530 MPa · 1 분** → 양극 혼합물 **≈40 mg** · **867 MPa · 2 분** → Li 박 ≈100 µm (*'without additional compression'*) → 셀 케이스 **9 MPa** 로 조임.
- [인쇄] Land CT2001A · 0.1 C 2 회 (형성) → 0.33 C · **2.8–4.3 V vs Li/Li⁺**.
- [카드 산술] 질량비 → 부피비 (ρ 가정 NMC811 4.75 · LPSCl 1.64 · 흑연 2.26): 6/4.75 = 1.263 · 4/1.64 = 2.439 · 2/2.26 = 0.885 → **27.5 : 53.2 : 19.3 vol%** — SE 가 부피 절반 · 흑연이 부피 1/5 인 '탄소 많은' 양극이다 (흑연이 도전재 겸 그래프의 세 번째 상).
- [미확인] 입경 (NMC · LPSCl · 흑연) · 양극 두께 · 기공 · 면적 용량 · 영상 전 사이클 수 · 방전 끝 상태 (완전 방전인지).

### 3-2. ★ TXM 영상 (SI p.1–2 · 본문 p.4340 · `txt_s1_s2_txm_ex_situ_20nm_detached.png`)
- [인쇄] NSLS-II FXI 빔라인 (18-ID) · *'all Ni K-edge TXM measurements were performed ex situ'* · 셀 준비 → 측정 간격 *'typically on the order of 1–2 days'* (빔타임 일정) · *'spatial resolution corresponding to a pixel size of 20 nm'* · 아르곤 글러브박스 안에서 입자를 *'gently detached from the electrode surface'* → 모세관 · 에폭시 봉함 · 0–180° fly scan · 8210–8700 eV **63 단계** · TXM-Wizard.
- [인쇄] 분석 대상 = *'2D virtual slices'* (SI p.3 · *'same thereafter'*).
- [카드 해석] 본문 p.4340 *'ultrahigh spatial resolution of 20 nm'* ↔ SI *'pixel size of 20 nm'* — 화소 크기를 해상도라 부름 (실제 분해능은 화소보다 크다 · 원문 어긋남 §3-9).
- [카드 해석] 시료가 **떼어 낸 입자 덩어리** 라 그림 2 · 4 · 5 의 한 장에 NMC 4–8 개 · SSE 1–3 덩어리 · 흑연 0–2 개 [판독] — 덩어리 가장자리 = 시료 경계 (교란 요인 '경계 근접' 은 SI p.15–16 에서 *'do not systematically bias'* 로 논증만).

### 3-3. ★ 분할 · 그래프 구성 (SI p.2–4 · 본문 p.4335–4336 · `txt_s3_dilation_7x7_edge_weight.png` · `txt_p3_edge_thickness_node_size.png`)
- [인쇄] U-Net: 대칭 인코더–디코더 · **3 단** · 디코더 건너뛰기 연결에 **이중 주의 (클래스 · 인스턴스)** · 손실 = Dice + 윤곽 인지 BCE · AdamW lr 1 × 10⁻⁴ · wd 1 × 10⁻⁴ · 사람 주석 **100 장** (70/15/15) · 뒤집기 · 회전 · 색 흔들기 증강 · 평가 = mIoU · 클래스 IoU — **IoU 숫자는 어디에도 인쇄 없음** [미확인].
- [인쇄] 그림 S1b: SSE · 흑연 · 배경의 화소 세기 분포가 비슷 (*'reveal their similarity'*) — [판독] 봉우리 배경 ≈96 · 흑연 ≈97–98 · SSE ≈110 (회색 값 · 축 단위 그대로) → 흑연과 배경은 거의 겹친다 = 사람 주석 + ML 이 필요한 이유.
- [인쇄] watershed: 거리 지도 극대 = 표지 · **볼록도 < 0.95** 인 물체는 덜 나뉜 것으로 보고 다시 watershed (반복) · 복잡한 모양 · 심한 응집 입자에서 *'occasional over-segmentation or residual merging'* 은 남는다 (SI p.3).
- [인쇄] 노드 = 인스턴스 분할 물체 (NMC · SSE · 흑연) · 노드 크기 = 마스크 **화소 수** · 간선 = 이웃: **7×7 정사각 (모든 방향 최대 3 화소 · 체비쇼프) 팽창 마스크가 다른 물체 마스크와 겹침** · 겹친 화소 수 ≠ 0 이면 무방향 간선 · 가중치 = *'scaled version of this intersection value'*.
- [카드 산술] 3 화소 × 20 nm = **60 nm** (분석 영상이 원 화소 그대로일 때 — §3-9 의 축척 의문 참고).
- [인쇄] 상관용 정량 (SI p.3): NMC 화소마다 Ni K-edge 에너지 → 분포를 **8340–8348 eV 로 자름** → 평균 (SOC) · 표준편차 (heterogeneity) · 봉우리 거리 (polarization) · 봉우리 = 매끄럽게 한 히스토그램에서 SciPy find_peaks · **최대 높이의 40 % 이상** · 두 개면 그 간격 · 여럿이면 **8344 eV 양쪽 봉우리 평균 위치의 차** (`txt_s3_peak_40pct_8344.png`).
- [인쇄] 그래프 지표 (SI p.4): 차수 · 가중 차수 (간선 가중치 합) · 군집 계수 · 매개 중심성 · 근접 중심성 · 고유벡터 중심성 + NMC · SSE · 흑연 이웃 수 (`txt_s4_neighbors_each_type_physical_contacts.png`).

### 3-4. ★ 형태 통계 (그림 3 · 본문 p.4336–4337 · `fig_3.png` · `txt_p3_73_graphs_tpb_size_ratio.png` · `txt_p4_tpb_one_two_concurrent_sse_only.png`)
- [인쇄] 3a: TPB 크기 (= NMC–SSE–흑연 삼각형 둘레) ↔ NMC–SSE / NMC–흑연 계면적 비 · 이상적 = TPB 크고 비가 고르게 → 실제는 *'most of TPBs concentrate in the left part and have ratios that are significantly scattered'*.
- [판독] 3a: TPB 크기 축 ≈10–180 · 비 대부분 < 20 · 튐값 ≈80 · ≈66 · ≈40.
- [인쇄] 3b: *'most NMC particles are only involved in one or two TPBs, which is less than ideal'* · [판독] TPB 1 개 열 = 점 많음 (크기 ≤ ≈3.2 × 10³ 화소) · 2 개 ≈13 점 (최대 ≈4.6 × 10³ 화소) · 3 개 1 · 4 개 2.
- [카드 산술] 48 = (1 개) + 13 + 1 + 2 → 1 개 ≈32 · TPB 하나에 NMC 하나뿐이면 TPB 수 ≈ 32 + 26 + 3 + 8 = **≈69** (3a 점 수와 견줄 값 — 3a 점을 세지는 않았다).
- [인쇄] 3c: *'most of NMC particles are only connected to SSE, with limited direct contact with graphite (hence, the J^Li and J^e are imbalanced)'* · [판독] NMC→SSE→NMC ≈71 · NMC→흑연→NMC ≈30 · NMC→흑연→SSE→NMC ≈18 · 직접 NMC↔NMC ≈6 (합 ≈125 · 350 과 다름 — '가장 가까운 NMC 로 가는 길' 을 어떤 입자에 대해 셌는지 [미확인]).
- [카드 산술] 입자 크기 축척: 3b 최대 ≈4.6 × 10³ 화소 × (0.02 µm)² = **1.84 µm²** → 등가 지름 2√(A/π) ≈ **1.5 µm** ↔ 그림 4a 의 NMC #2 는 2 µm 눈금 막대로 지름 ≈3 µm [판독] → **분석 영상은 원 20 nm 화소가 아닐 수 있다** (2 배 축소면 40 nm 화소 → 4.6 × 10³ 화소 ≈ 7.4 µm² · d ≈3.1 µm 로 맞는다 [카드 해석]) — 분석 영상 화소 크기 [미확인].

### 3-5. ★ 노드 수준 — TPB 유무 (그림 4 · 본문 p.4337–4338 · 표 S1 · `fig_4.png` · `txt_p4_48_of_350_tpb_effect.png`)
- [인쇄] 예 (그림 4a–c): NMC 1 · SSE 10 · 흑연 11 이 TPB 삼각형 (주황 점선) · NMC 2 도 낮은 Ni 산화 상태 — *'due to its electronic connection with NMC particle #1, given that NMC is also an electron conductor'* (refs 39 · 40).
- [판독] 4d (NMC 1): 봉우리 (빨간 점) ≈8342.7 · 8343.2 · 8343.4 | 8344.2 · 8345.0 eV · 봉우리 거리 ≈ 8344.6 − 8343.1 = **≈1.5 eV** [카드 산술].
- [인쇄] **48 / 350** NMC 가 TPB 에 듦 · *'the averaged SOCs … remain largely independent of their involvement in a TPB'* · 불균일도 · 분극은 TPB 있는 쪽이 낮음 · *'significantly influences the spatial distribution of Ni oxidation states even after significant relaxation'*.
- [판독] 4e–g 평균 (작은 점): SOC ≈8344.13 ↔ ≈8344.10 · 불균일도 ≈1.29 ↔ ≈1.42 · 분극 ≈1.57 ↔ ≈1.77 eV (TPB 있음 ↔ 없음) — 차 +0.03 · −0.13 · −0.20 = 표 S1 CI 가운데 (+0.035 · −0.133 · −0.201 [카드 산술]) 와 일치.
- [인쇄] 표 S1 (Welch t): 4e p **0.542** · d 0.08 · CI [−0.075, 0.144] / 4f p **0.00165** · d −0.43 · [−0.212, −0.053] / 4g p **0.028** · d −0.29 · [−0.377, −0.025].
- [판독] 4e 수염 범위: 있음 ≈8343.5–8345.2 · 없음 ≈8342.7–8345.6 (튐값 ≈8342.2) · 4f 없음 쪽 위 수염 ≈2.6 · 4g 없음 쪽 튐값 ≈4.3 · ≈5.6 eV.

### 3-6. ★ 네트워크 수준 — 중심성 · 동시 통로 (그림 5 · 본문 p.4338 · 표 S1 · `fig_5.png` · `txt_p5_pearson_closeness_eigenvector.png` · `txt_p5_136_of_350_concurrent.png`)
- [판독] 5a Pearson r (막대 아래 끝 화소 · 0 선 y ≈84 · 0.3 당 ≈118.5 화소) — SOC / 불균일도 / 분극:

| 지표 | SOC | 불균일도 | 분극 |
|---|---|---|---|
| 차수 | −0.07 | −0.29 | −0.23 |
| 가중 차수 | −0.12 | **−0.60** | **−0.52** |
| 군집 계수 | −0.04 | −0.20 | −0.16 |
| 매개 | ≈−0.01 | −0.29 | −0.25 |
| 근접 | −0.12 | −0.57 | −0.51 |
| 고유벡터 | −0.11 | −0.55 | −0.45 |
| NMC 이웃 | −0.12 | −0.08 | −0.07 |
| SSE 이웃 | −0.04 | −0.45 | −0.42 |
| 흑연 이웃 | −0.03 | −0.11 | −0.06 |

- [인쇄] *'The high absolute r values of closeness and eigenvector indicate that the NMC particles are more deeply embedded within the network, which is consistent with their large number of SSE neighbors'* · *'the high weighted degree compared to degree suggests the importance of taking the edge weight (i.e., interface area) into consideration'*.
- [교차 확인] 그림 S5–S7 = 각 상태량과 |r| 가 가장 큰 네 지표의 산점도 — S6 (불균일도) 네 칸 = 가중 차수 · 근접 · 고유벡터 · SSE 이웃 수 = 위 표의 큰 순서와 같다 [판독].  축 범위 [판독]: 가중 차수 0–≈205 · 근접 0–≈38 (정규화 근접 중심성 0–1 이 아니다 — 정의 [미확인]) · 고유벡터 0–≈0.67 · SSE 이웃 0–4.
- [인쇄] 5b: 동시 통로 두 꼴 — ⓐ NMC 2–SSE 6–NMC 4 (Li⁺) + NMC 2–NMC 4 직접 (e⁻) · ⓑ NMC 1–SSE 10–NMC 2 (Li⁺) + NMC 1–흑연 8–NMC 2 (e⁻) [판독 그림 안 번호].
- [인쇄] **136 / 350** NMC 가 동시 통로로 이어짐 · 나머지 214 보다 불균일도 · 분극 낮음 · SOC *'minor differences'*.
- [판독] 5c–e 평균: SOC ≈8344.10 ↔ ≈8344.13 · 불균일도 ≈1.30 ↔ ≈1.49 · 분극 ≈1.55 ↔ ≈1.91 eV (포함 ↔제외) — 차 −0.17 · −0.36 = 표 S1 CI 가운데 (−0.174 · −0.357 [카드 산술]) 와 일치.
- [인쇄] 표 S1: 5c p **0.346** · d −0.10 · [−0.125, 0.044] / 5d p **2.25 × 10⁻⁸** · d −0.58 · [−0.233, −0.114] / 5e p **1.17 × 10⁻⁷** · d −0.53 · [−0.486, −0.228].

### 3-7. ★ 교란 요인 분리 (SI p.12–16 · 표 S2 · S3 · 그림 S8 · `txt_s13_s14_anova_tpb_not_independent.png` · `txt_s15_s16_confounders_embedded.png` · `txt_p4_confounders_dominant.png`)
- [인쇄] 표 S2 (불균일도 · 로그 변환 2 원 분산분석): TPB SS 0.073097 · F **5.101** · p **0.0245** / 동시 통로 SS 0.347206 · F **24.23** · p **1 × 10⁻⁶** / 상호작용 SS 0.001998 · F 0.139 · p 0.709 / 잔차 SS 4.958020 · 자유도 346.
- [인쇄] 표 S3 (분극): TPB SS 0.096885 · F 1.923 · p **0.166** / 동시 통로 SS 0.979693 · F **19.45** · p **1.4 × 10⁻⁵** / 상호작용 SS 0.003176 · F 0.063 · p 0.802 / 잔차 SS 17.431979 · 자유도 346.
- [카드 산술] 자유도 346 = 350 − 4 (요인 둘 · 상호작용 · 절편) · F_TPB(불균일도) = 0.073097 / (4.958020/346) = 5.10 ✓.
- [인쇄] 결론: 불균일도엔 TPB 가 동시 통로를 보정해도 남음 · 분극엔 동시 통로만 남고 *'the marginal significance … for TPB involvement in the pairwise test (p = 0.028 in Fig. 4g) does not persist … indicating that this effect is not independent'* · 동시 통로 효과가 *'stronger and more consistent'* · 데이터는 *'noisy and 2D'* (SI p.13–14).
- [인쇄] 입자 크기 (그림 S8): TPB 1 개 · 2 개 NMC 의 크기 ↔ 상태량 산점도 *'no clear pattern'* → *'particle size alone does not have significant impact'* (SI p.15) · [판독] 첫 줄 (1 TPB) ≈30 점 · 둘째 줄 (2 TPB) ≈16 점 — 그림 3b 의 2 TPB ≈13 점과 다름 (겹친 점 [카드 해석]).
- [인쇄] 접촉 면적 · 국소 기공: *'not independent variables but are embedded within the TPB/channel descriptors'* — **따로 시험하지 않았다** · 경계 근접: 같은 전극 환경에서 입자 단위로 비교하니 *'do not systematically bias'* (논증뿐 · SI p.15–16).
- [인쇄] 본문 요약 (p.4337): *'the TPB abundance captures the dominant structural contribution among these correlated factors'*.

### 3-8. GNN (그림 6 · 본문 p.4339 · SI p.4 · `fig_6.png` · `txt_s4_gnn_split_60_20_20.png` · `txt_p6_gnn_limited_2d_rve.png`)
- [인쇄] 이종 그래프 (NMC · SSE · 흑연 노드 종류) · NNConv 2 층 (HeteroConv) · GELU · dropout · LayerNorm · 간선 속성 (*'physical contact strength'*) 은 작은 신경망으로 부호화 · 잔차 연결 · z-score · **73 장 60/20/20** · AdamW lr 1 × 10⁻³ · wd 1 × 10⁻² · 기울기 노름 ≤ 2 · 조기 종료 50 · MSE 손실 · 입력 = 노드 크기 · 간선 가중치.
- [인쇄 그림 안] 시험 세트: SOC MAE **0.285** · RMSE **0.358** / 불균일도 **0.200** · **0.260** / 분극 **0.448** · **0.564** eV.
- [인쇄] *'The overall prediction results of these three descriptors indicate a limited predictive capability'* — 이유: 작은 데이터 · 실험 잡음 · 2D 조각 · 작은 대표 부피 (p.4339).
- [카드 해석] 6b–d 예측값이 평균 쪽으로 몰림 (SOC 예측 ≈8343.9–8344.7 이 참값 ≈8343.15–8345.0 을 따라가지 못함 [판독]) — 대부분 평균 예측에 가깝다.

### 3-9. ★ 저자가 적은 한계 · 원문 안 어긋남
- **저자 한계** [인쇄]: 2D 조각 (3D 에선 TPB 가 있을 수 있음) · 작은 데이터 · 잡음 · 대표 부피 부족 (100–1,000 입자 · ref 45) · ex situ 이완 (*'residual heterogeneity after substantial relaxation, rather than … transient polarization'* · p.4338) · 분할의 과분할 · 미분할 · Δx/ΔSOC 환산은 보정 틀이 없어 안 함 (SI p.3–4) · 앞으로: 정밀 분할 · 3D · in situ.
- **원문 어긋남 · 오자** (본문 · 인쇄 쪽): *'contracts'* → contacts (p.4336) · *'donated'* → denoted (p.4335) · *'next session'* → section (p.4337) · *'exiting'* → existing (p.4336) · 그림 5 동시 통로 문장의 *'SOC, homogeneity, and polarization'* (p.4338 — 다른 곳은 heterogeneity) · *'suggest'* → suggests (p.4338) · SI p.4 *'weight decay of 1×10⁻²)'* 짝 없는 괄호.
- **정의 어긋남** [카드 해석]: ① 본문 *'edge thickness is proportional to the interface area'* (p.4336) ↔ SI *'near-boundary contact rather than true geometric overlap'* · 가중치 = '축척판' — 2D 겹친 화소 수는 면적이 아니라 경계 길이 × 팽창 폭에 가깝다 ② *'spatial resolution of 20 nm'* (p.4340) ↔ *'pixel size of 20 nm'* (SI p.1) ③ 입자 크기 축척 (§3-4 · 분석 영상 화소 [미확인]) ④ 그림 S5 의 SOC 범위 ≈8343.3–8345.0 [판독] 이 그림 4e (≈8342.2–8345.6) 보다 좁고 S6 불균일도 최대 ≈2.15 가 4f 위 수염 ≈2.6 보다 작다 — 같은 350 입자인지 [미확인] ⑤ 그림 3c 합 ≈125 ↔ 350.
- **인용 꼴** [카드 해석]: ref 40 (Puls 2024 Nat. Energy · 21 그룹 셀 재현성 비교) 이 *'NMC is also an electron conductor'* 의 근거로 달려 있다 (p.4337) — 그 문장의 직접 근거로 보기는 어렵다 (카드 `puls2024_…` 참고).

---

## 4. ★ 방법 — 측정 사슬 · 입자 처리

### 4-1. 측정 사슬
셀 성형 (530 → 867 MPa) → 순환 (형성 2 + 0.33 C · 사이클 수 [미확인]) → 방전 → 1–2 일 대기 → 글러브박스에서 표면 입자 떼기 → 모세관 봉함 → TXM 3D XANES (63 에너지 × 0–180°) → 재구성 → **2D 가상 조각** → U-Net 상 분할 → watershed 인스턴스 분할 → 그래프 (팽창 겹침) → 지표 · Ni K-edge 상태량 → 통계 · GNN.

### 4-2. 입자 처리 ★
- 입자 = 2D 단면 위 마스크 하나 (3D 입자의 한 단면) · 크기 = 화소 수 (면적).
- 이웃 = 팽창 3 화소 안 근접 (맞닿음 + 60 nm 이하 틈 [카드 산술 · 원 화소 기준]).
- SSE 는 연속상인데 인스턴스로 나뉜다 (그림 4b 의 SSE 9 · 10 은 이어져 보이는데 다른 노드 [판독]) — SSE 를 나누는 기준 [미확인] · SSE 를 몇 개로 나누느냐가 '이웃 수' · 'TPB 수' · 중심성 값을 바꾼다 [카드 해석].
- 흑연 = 입자 하나하나 노드 · 흑연–흑연 간선 = 전자 통로 연속성.

### 4-3. 이 논문이 쓰는 이름 → 정의 (용어집)
| 이름 | 정의 (원문) | 주의 |
|---|---|---|
| TPB (triple phase boundary) | NMC–SSE–흑연 세 노드가 서로 다 이어진 삼각형 | choi2018 의 'TPB' = **두** 상 경계 면적 · 이름만 같다 |
| TPB size | 삼각형 둘레 (*'precisely speaking, the perimeter of TPB'*) | 단위 · 계산 [미확인] — 간선 가중치 합으로 보임 |
| interface ratio | NMC–SSE 가중치 / NMC–흑연 가중치 | 2D · 근접 포함 |
| concurrent Li⁺/e⁻ channels | 두 NMC 가 SSE 로 (Li⁺) · 흑연 또는 직접 맞닿음으로 (e⁻) 함께 이어짐 | 길이 2 경로 (그림 5b) |
| SOC | NMC 화소 Ni K-edge 에너지 분포 평균 (eV) | 전기화학 SOC 아님 |
| heterogeneity | 같은 분포 표준편차 (eV) | 입자 안 불균일 |
| polarization | 8344 eV 양쪽 봉우리 평균 위치의 차 (eV) | 전압 분극 아님 |
| weighted degree | 노드에 붙은 간선 가중치 합 | 근접 경계 길이 합에 가깝다 [카드 해석] |
| closeness · eigenvector | 표준 그래프 중심성 (SI p.4 서술) | S5–S7 근접 값 0–38 = 비정규화 [미확인 정의] |

---

## 5. Figure set ★

| 그림 | 쪽 | 내용 (패널 · 축 — 다시 확인함 · 축 범위 숫자는 모두 [판독]) | 크롭 |
|---|---|---|---|
| 그림 1 | p.4335 | (a) SSB 모식 (b) 다중 모달 영상 (사람 주석 상 + Ni K-edge) · 확대: TPB · 동시 Li⁺/e⁻ 통로 (c) ML 작업 흐름 (원 영상 → 분할 → 그래프 → 아래 작업) | `fig_1.png` (캡션 정리) |
| 그림 2 | p.4336 | 시험 세트 예 한 장: 원 영상 · 사람 주석 (ground truth) · 상 분할 (번호 붙은 물체) · 그래프 구성 (노드 크기 = 물체 크기 · 간선 굵기 = 계면) — 범례 NMC · 흑연 · SSE · 배경 | `fig_2.png` (캡션 정리) |
| 그림 3 | p.4336 | (a) TPB 크기 (x 0–≈180) ↔ 계면적 비 (y 0–80) 산점 (b) TPB 수 (1–4) ↔ 입자 크기 (×10³ 화소) (c) 가장 가까운 NMC 로 가는 연결 종류 막대 (빈도 0–100) | `fig_3.png` |
| 그림 4 | p.4337 | (a) 원 영상 (2 µm 막대 · NMC 1–8) (b) 다중 모달 (SSE · 흑연 칠 · Ni K-edge 8340–8348 색) (c) 그래프 (NMC 1 · SSE 10 · 흑연 11 TPB 주황 점선) (d) NMC 1 에너지 분포 · 봉우리 · 봉우리 거리 (e–g) TPB 있음/없음 상자 그림 — SOC (8342–8346 eV) · 불균일도 (0.5–2.5+) · 분극 (≈0.5–5.5) | `fig_4.png` (캡션 이어 채움) |
| 그림 5 | p.4338 | (a) 9 지표 × 3 상태량 Pearson r 막대 (0 ~ −0.6) (b) 분할 영상 · 그래프 · 동시 통로 두 꼴 (Li⁺ 파랑 · e⁻ 빨강) (c–e) 포함/제외 상자 그림 | `fig_5.png` (캡션 정리) |
| 그림 6 | p.4339 | (a) GNN 구조 (노드 크기 · 간선 가중치 → 부호화 → 그래프 합성곱 2 → 완전 연결) (b–d) 시험 세트 예측 ↔ 참값 (MAE · RMSE 그림 안 인쇄) | `fig_6.png` (캡션 정리) |
| 그림 S1 | SI p.5 | (a) 사람 주석 원 영상 (b) SSE · 흑연 · 배경 화소 세기 분포 (c) Ni K-edge 상태 | `fig_S1.png` |
| 그림 S2 | SI p.6 | 다른 예 다섯 줄: 원 영상 · 사람 주석 · 상 분할 · 그래프 구성 · 인스턴스 분할 | `fig_S2.png` |
| 그림 S3 | SI p.7 | watershed 뒤 인스턴스 분할 (물체마다 색) | `fig_S3.png` (캡션 첫 글자 복원) |
| 그림 S4 | SI p.8 | 그림 4a NMC #2–#8 의 에너지 분포 | `fig_S4.png` |
| 그림 S5–S7 | SI p.9–11 | SOC · 불균일도 · 분극과 |r| 큰 네 지표 산점도 (S5 = NMC 이웃 · 가중 차수 · 근접 · 고유벡터 · S6 · S7 = 가중 차수 · 근접 · 고유벡터 · SSE 이웃) [판독] | `fig_S5.png` · `fig_S6.png` · `fig_S7.png` |
| 그림 S8 | SI p.15 | TPB 1 개 (첫 줄) · 2 개 (둘째 줄) NMC 의 크기 ↔ 상태량 | `fig_S8.png` (캡션 정리) |
| 표 S1 | SI p.12 | Welch t: p · Cohen d · 95 % CI (그림 4e–g · 5c–e) | `tab_S1.png` (캡션 정리 · 위 끝 다시 자름 12-18) |
| 표 S2 · S3 | SI p.13 | 2 원 분산분석 (불균일도 · 분극) | `tab_S2.png` · `tab_S3.png` (캡션 정리) |

글 크롭 20 장 (`txt_*`) — 위 각 절에 이름 · figures.json key x1a–xS15a.

---

## 6. Post-processing ★
- 크롭 37 장 전부 Read 로 원 해상도 열어 확인 (잘림 · 이웃 글 없음) · 글 크롭 둘 (`txt_p1_title_authors_cite.png` · `txt_p5_136_of_350_concurrent.png`) 은 아래 끝 다시 자름 (첫 판이 'Cite This' 줄 아래 반을 자름 · 둘째는 다음 줄 첨자 '38' 윗부분이 비침 → 화소 행으로 잘라 냄).
- [판독] 방법: 그림 4e–g · 5c–e 평균 점 · 5a 막대 끝 · 4d 봉우리 = 원 크롭을 확대 (scratch) 해 축 눈금 화소로 보정 · 표 S1 CI 가운데와 맞춰 봄 (4e · 4f · 4g · 5d · 5e 모두 ±0.01 eV 안 [카드 산술]).
- 그림 3 막대 · 점 수 = 눈으로 셈 (겹친 점은 못 셈).

---

## 7. 우리 DEM 대비 → `comparison_vs_ours_DEM.md` §B-Rint ② (값은 쓰지 않는다 — 정의 대조만)

### 7-1. 지표 대응표 (모든 행에서 **차원 · 판정 규칙 · 상태가 다르다**)
| 이 논문 지표 | 우리 DEM 에서 같은 꼴 | 다른 점 |
|---|---|---|
| NMC 마다 종류별 이웃 수 (NMC · SSE · 흑연) | AM 마다 부분 배위수 (AM–AM · AM–SE · AM–CA 접촉 수) | 2D 단면 ↔ 3D · 팽창 3 화소 근접 포함 ↔ 겹침 > 0 (또는 우리 간극 규칙) · SSE 연속상 인스턴스 분할 ↔ 개별 SE 입자 |
| TPB 삼각형 (NMC–SSE–흑연 서로 이웃) | 접촉 그래프의 AM–SE–CA 삼각형 수 (AM 마다) | 2D 에선 삼각형이 덜 보임 (저자도 3D 에선 있을 수 있다고 적음) |
| 동시 Li⁺/e⁻ 통로 (NMC–SSE–NMC + NMC–흑연/직접–NMC) | AM 쌍마다 길이 2 경로가 SE 로도 · CA (또는 AM 직접) 로도 있는지 | 우리 도전재가 섬유면 '흑연 입자' 노드와 꼴이 다르다 |
| 가중 차수 (가중치 = 근접 경계 화소) | AM 마다 접촉 면적 (또는 접촉 반지름) 합 | 2D 근접 화소 ≠ 3D 접촉 면적 (저자 본문은 'interface area' 라 부름) |
| 근접 · 고유벡터 · 매개 중심성 | 3D 접촉망에서 그대로 계산 가능 | 그래프 크기 (떼어 낸 덩어리 8–12 노드 [판독] ↔ 우리 수천 입자) 가 중심성 값의 척도를 바꾼다 |

### 7-2. ★ 결과 전 대조 항목 (단계 7)
- 우리 접촉망에서 **AM 마다 TPB 삼각형 수 분포 · 동시 통로를 가진 AM 비율 · 종류별 부분 배위수** 를 뽑아 두면, 이 논문의 '대부분 TPB 1–2 개 · 48/350 · 136/350 · NMC→SSE→NMC 이 가장 흔함' 이라는 **정성 꼴** 과 견줄 수 있다 (숫자 비교는 2D ↔ 3D 라 하지 않는다).
- 이웃 판정 폭: 이 논문은 60 nm 근접까지 센다 · SDCP 원고 ¶63 는 0.15 µm 껍질 (원고 쪽 값) — **폭이 결과를 바꾸므로 우리 쪽 폭은 우리 정의로 따로 적는다** (이 논문 값을 근거로 쓰지 않는다).
- 크기비 → TPB 밀도 (ref 44 문장) 는 우리 크기 효과 계산에서 볼 축이지만 이 논문의 결과가 아니다 (Lee 2025 Joule 카드에서 확인).

### 7-3. ⛔ 쓰지 말 것
- 48/350 · 136/350 · Pearson r · p 값을 우리 DEM 배위수 · 퍼콜레이션 값의 검증으로 쓰지 않는다 (2D · ex situ · 덩어리 · 흑연).
- '흑연 = 우리 CA' 로 놓지 않는다 (입자 흑연 ↔ 우리 도전재 꼴은 우리 설정 파일 기준).

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나
1. **지표 묶음이 우리 접촉망과 같은 언어다.** 우리 DEM 이 이미 가진 3D 입자 접촉 그래프에서 '종류별 이웃 수 · AM–SE–CA 삼각형 · 동시 통로 · 가중 차수' 를 바로 셀 수 있다 — 실험 쪽에서 이 지표들이 Ni 상태 불균일과 같은 방향으로 움직였다는 것 (r 음수 · d −0.3 ~ −0.6) 은 '이 지표를 뽑을 만하다' 는 근거까지만 준다.
2. **가중 차수 > 차수.** 간선 수보다 계면 크기를 가중한 쪽이 상관이 세다 (−0.60 ↔ −0.29 [판독]) — 우리도 접촉 '수' 만이 아니라 접촉 '면적' 가중 지표를 같이 뽑아야 한다는 정성 신호 [카드 해석].
3. **동시 통로가 TPB 보다 일관된다.** 분극에서 TPB 효과는 동시 통로를 넣으면 사라짐 (표 S3) — AM 하나의 삼상 접점보다 **AM 쌍 사이의 이온 · 전자 경로 쌍** 이 더 강한 설명 변수. 우리 퍼콜레이션 분석에서도 '이어진 무리' 지표와 함께 볼 축 [카드 해석].
4. **SSE 이웃 수가 흑연 이웃 수보다 셈.** (r −0.45 ↔ −0.11 [판독]) — 이 양극 (SE 부피 ≈53 % [카드 산술]) 에서 SE 쪽 연결이 더 드물게 끊기거나, 흑연 접촉이 이미 충분했을 수 있다 (저자는 그림 3c 로 *'J^Li and J^e are imbalanced'* 라 적음 — 흑연 쪽이 모자라다고 읽는다) — 둘은 서로 다른 해석이라 이 논문으로 정할 수 없다 [카드 해석].
5. **2D 함정의 크기.** 2D 단면의 이웃 수 · 삼각형 수는 3D 보다 작다 — 우리 3D 값과 숫자를 맞추려면 우리 쪽에서도 같은 2D 단면 · 같은 팽창 폭으로 '가짜 TXM 조각' 을 만들어 세야 한다 (비교를 하려면 이 길뿐 [카드 해석]).
6. **이완 상태 · 떼어 낸 덩어리.** 시료가 운전 중 전극이 아니므로 '경계 영향 없음' 은 논증뿐 — 덩어리 가장자리 입자는 중심성이 낮게 나온다 (그래프 경계 효과 [카드 해석]).

---

## 9. 적용 인사이트 (행동)
- [ ] 우리 DEM 접촉 그래프 후처리에 **AM 마다 (AM · SE · CA) 이웃 수 · TPB 삼각형 수 · 동시 통로 여부 · 가중 차수** 를 뽑는 항목을 '결과 전 대조' 목록에 올린다 (값 비교 아님 · 정의 맞춤).
- [ ] 이웃 판정 폭 (겹침 > 0 ↔ 간극 δ 안) 을 바꿔 가며 지표가 얼마나 흔들리는지 본다 — 이 논문 60 nm · SDCP 원고 0.15 µm 가 다른 이유를 우리 정의로 설명할 수 있게.
- [ ] 2D 비교가 필요하면 우리 3D 충전에서 단면을 떠 같은 팽창 규칙으로 센다.
- [ ] ref 44 (Lee 2025 Joule) 카드의 크기비 → TPB 밀도 결과를 이 카드와 묶어 읽는다.

---

## 10. 인용 가능 문장 (deck/paper용 — 표지 그대로)
- *"a binary mask is dilated with a 7×7 square structuring element (i.e., a flat kernel of ones), which expands the object by up to three pixels in all directions under the Chebyshev distance. Two objects are considered adjacent if the dilated mask of one object overlaps with the binary mask of the other."* [인쇄 SI p.3]
- *"we also count the number of neighbors of each type, i.e., the number of NMC, SSE, and graphite neighbors, around each NMC particle to quantify the local chemical environment."* [인쇄 SI p.4]
- *"48 out of 350 NMC particles are involved in TPBs"* [인쇄 p.4337] · *"among which 136 particles are connected through concurrent Li⁺/e⁻ channels"* [인쇄 p.4338]
- *"tuning the particle size ratio between the active material and the solid electrolyte can potentially regulate the TPB density and network connectivity.44"* [인쇄 p.4339 · ref 44 의 결과]
- *"a representative volume containing 100 to 1,000 particles … which is significantly larger than the number of NMC particles herein."* [인쇄 p.4340 · ref 45]

---

## 11. 주의/한계 (over-claim 방지)
- 이 논문을 "3D 배위수 · 접촉 수 측정" 으로 인용하지 않는다 — **2D 조각 · 근접 포함 이웃**.
- "TPB 가 전기화학을 좋게 한다" 로 인용하지 않는다 — 'SOC' 평균 차 없음 · 분극의 TPB 효과는 동시 통로를 보정하면 사라짐 · 효과 크기 작음–중간 · 이완된 ex situ 상태.
- "크기비로 TPB 밀도를 조절할 수 있다" 의 근거로 이 논문을 달지 않는다 — ref 44 를 단다.
- 'interface area' 는 2D 근접 화소 수의 축척판이다 (본문 이름 그대로 옮기지 않는다).
- GNN 은 예측 도구로 쓸 수준이 아니다 (저자 'limited').
- 흑연 = 도전재 겸 상 — 섬유 도전재 (VGCF 등) 양극으로 옮기지 않는다.

---

## 12. 참고문헌 — 우리가 더 볼 것 (원문 목록 서지 그대로 + 이유 한 줄)
- (38) Deng, S.; Wang, Y.; Sun, T.; Li, W.; Ge, M.; Wang, J.; Cloetens, P.; Pianetta, P.; Mitlin, D.; Liu, Y. *Impacts of the conductive networks on solid-state battery operation.* Angew. Chem. 2025, 137 (39), e202511534 — 같은 그룹 · 흑연/SSE 비를 바꾼 LCD · ECD · BLE 세 양극 (BLE = TPB 많음 → 용량 · 수명 좋음 · LCD 는 *'insufficient ionic percolation'* 으로 운전 실패 · p.4338–4339) — **이 논문 해석의 실험 짝 · 카드 없음**.
- (41) Park, S. H.; Naik, K. G.; … Hatzell, K. B. *Chemo-mechanical behavior and stability of high-loading cathodes in solid-state batteries.* ACS Nano 2025, 19 (24), 22262−22269 — TXM K-edge 상대 이동 방법 근거 · 카드 `park2025_high_loading_cathode_cam_ratio_coordination_chemomechanics` 와 같은 논문으로 보임 [카드 해석 — 저자 · 학술지 · 해 일치].
- (42) Jiang, Z.; … *Machine-learning-revealed statistics of the particle-carbon/binder detachment in lithium-ion battery cathodes.* Nat. Commun. 2020, 11 (1), 2310 — 입자–탄소 떨어짐 통계 · 카드 없음.
- (43) Li, J.; Sharma, N.; Jiang, Z.; … *Dynamics of particle network in composite battery cathodes.* Science 2022, 376 (6592), 517−521 — 입자망 동역학 · 카드 없음.
- (44) Lee, D.; Shim, Y.; Choi, E.; … Yoo, D.-J. *Alleviating kinetical delamination induced by localized cathode contact via electrochemo-mechanical modeling in all-solid-state batteries.* Joule 2025, 9 (8), 102046 — 카드 `lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model` · 크기비 → TPB 밀도.
- (45) Shrivastava, A.; Sharma, N.; He, X.; Liu, Y.; Zhao, K. *On the scale of heterogeneity in composite electrodes of batteries.* PNAS 2025, 122 (43), e2520136122 — 대표 부피 100–1,000 입자 · **우리 DEM 상자 크기 판단에 쓸 만함 · 카드 없음**.
- (26) Kodama, M.; … Hirai, S. *Three-dimensional structural measurement and material identification of an all-solid-state lithium-ion battery by X-Ray nanotomography and deep learning.* J. Power Sources Adv. 2021, 8, 100048 — 같은 저자의 다른 카드 `kodama2020_high_pressure_insitu_xct_sulfide_se_voxel_simulation` 과 **다른 논문** · 카드 없음.
- (28) Hwang, H.; … Hwang, J. H. *Machine learning-assisted microstructural quantification of multiphase cathode composites in all-solid-state batteries: Correlation with battery performance.* Small 2025, 21 (10), e2410016 — ASSB 양극 ML 정량 선례 · 카드 없음.
- (40) Puls, S.; … *Benchmarking the reproducibility of all-solid-state battery cell performance.* Nature Energy 2024, 9 (10), 1310−1320 — 카드 `puls2024_interlab_benchmark_assb_cell_reproducibility_21_groups` (§3-9 인용 꼴 참고).

---

## 13. [미확인] 목록 (본문 9 쪽 + SI 16 쪽 전수)
1. 영상 찍기 전 사이클 수 · 방전 끝 상태 (완전 방전인지)
2. 입경 (NMC811 · LPSCl · 흑연) · 양극 두께 · 기공 · 면적 용량 · 셀 수
3. U-Net mIoU · 클래스 IoU 값 (평가 지표만 이름)
4. 간선 가중치 '축척' 의 꼴 · TPB 크기 (둘레) 의 단위 · 계산
5. 분석 영상의 화소 크기 (입자 크기 축척이 20 nm 와 안 맞음 · §3-4)
6. 근접 중심성 · 고유벡터 정의 세부 (S5–S7 근접 0–38)
7. SSE 를 인스턴스로 나누는 기준
8. 그림 3c 를 센 대상 (합 ≈125)
9. 그림 S5–S7 이 350 입자 전부인지 (범위가 그림 4 · 5 보다 좁음)
10. 혼합 방법 · 시간
11. 코드 · 데이터 공개

---

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-18)
- 본문 9 쪽 · SI 16 쪽을 글자 층 추출 (줄 좌표 포함 · 본문 2 단 · SI 1 단) + 그림 · 표 렌더로 읽음.  서지 = 본문 첫 쪽 (제목 · 저자 4 명 · 'Cite This' 줄) · 접수/개정/수락/출판 · 연구비 · SI 첫 쪽 (소속 · 교신 메일).  원문 낱말 셈: DEM · discrete element · DFT · first-principles 0 · simulation 0.
- SI 가 본문이 부르는 항목을 다 가졌는지: 그림 S1 (p.4335 · 4336) · S2 · S3 (p.4336) · S4 (그림 4 캡션) · S5–S7 (p.4338) · S8 · 표 S1–S3 · 교란 요인 절 (p.4337 *'see Supporting Information'*) — 전부 있음 → **SI 누락 없음**.
- 크롭 37 장 = 도구 17 (`extract_figures.py --slug … --pdf <본문> <SI> --clean` · 다시 자른 것 0 · 자동 캡션 10 개가 본문 · 표 글자를 삼키거나 끊겨 `caption_fix`) + 손 크롭 20 (근거 문단 · 단 폭 · 글줄 사이 틈에서 자름 · 300 dpi).  37 장 전부 Read 로 열어 확인 · 둘 다시 자름 (§6).
- [판독] 다시 확인 (12-18 · 묶음 규칙): 그림 3 · 4 · 5 · 6 · S6 을 다시 열어 패널 내용 · 축 이름 · 범위를 §5 표와 맞춤 · 4e–g · 5c–e 평균을 표 S1 CI 가운데와 다시 견줌 (다 일치) · 쪽 번호 = PDF n ↔ 인쇄 4333 + n 으로 전부 다시 맞춤 (그림 1 p.4335 · 그림 2 · 3 p.4336 · 그림 4 p.4337 · 그림 5 p.4338 · 그림 6 p.4339 · 20 nm 문장 p.4340).
- 정본 litdb 중복 확인: papers/ 전체 grep (DOI 5c04258 · arXiv 2512.16085 · 제목 'Graph Analysis of Particulate' · 'Zebin Li') — 카드 없음 · 인용은 `kb/papers/sdcp_v13_citation_check_dft_dem_2026_12_08.md` 뿐 (그 문서는 고치지 않았다). (2026-12-21 전수조사: 옛 카드 `patra2026_imaging_segmentation_reconstruction_transport_review` L330 도 [110] 으로 인용 — 그 줄에 이 카드 링크를 달았다.)
- 2 차 인용 대조: SDCP 판정 문서 §7 의 인용 (SI p.1 · p.3 · p.4 문장 · 본문 p.4336 · 4338 · 4340 문장) 을 원문과 다시 맞춤 — 다 같다 (그 문서의 '본문 p.4336 edge thickness 문장' = PDF p.3 = 인쇄 4336 ✓).

## 🔗 관련 카드
- 이 논문을 인용한 문서: `kb/papers/sdcp_v13_citation_check_dft_dem_2026_12_08.md` (SDCP ¶63 [43] 판정).
- 이 논문이 인용한 카드: `puls2024_interlab_benchmark_assb_cell_reproducibility_21_groups` (ref 40) · `park2025_high_loading_cathode_cam_ratio_coordination_chemomechanics` (ref 41 로 보임) · `lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model` (ref 44).
- 같은 지표 이웃: `choi2018_fibsem_3d_composite_cathode_microstructure_tpb_pore_decomposition` (두 상 'TPB' · 3D) · `wang2025_miec_tis2_lps_three_phase_interface_lis_assb` (삼상 접점) · `strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation` (전자 퍼콜레이션) · `chang2026_li_percolation_interfacial_resistance_cathode_diagnostic` (Li 퍼콜레이션).

## 🗨️ Q&A 로그
<!-- "Q&A 작성해줘" 트리거 시 직전 질문/답 누적 -->
**Q1. 이 논문이 SDCP 원고 ¶63 의 [43] 자리에 맞나?**
A. 맞다 — 방법 인용으로 (12-08 판정 정본 그대로).  입자마다 경계에서 정한 폭 안의 종류별 이웃 개체를 센다 (SI p.3–4).  폭은 이 논문이 최대 3 화소 = 60 nm (2D) 이고 0.15 µm 는 이 논문 값이 아니다.

**Q2. DEM 축에 넣은 이유는? 이 논문에 DEM 이 없는데.**
A. 계산이 아니라 **지표 정의** 때문이다.  종류별 이웃 수 · AM–SE–CA 삼각형 · 동시 통로 · 가중 차수는 우리 3D 접촉 그래프에서 그대로 셀 수 있는 양이라 결과 전 대조 항목이 된다.  값은 2D · 근접 포함이라 옮기지 않는다.

**Q3. 48/350 · 136/350 을 우리 배위수와 비교해도 되나?**
A. 안 된다.  2D 단면 · 떼어 낸 덩어리 · 근접 이웃 포함이라 3D 배위수와 다른 양이다.  비교하려면 우리 3D 충전에서 단면을 떠 같은 팽창 규칙으로 세야 한다 (§8-5).

**Q4. 'SOC · heterogeneity · polarization' 은 전기화학 측정인가?**
A. 아니다.  NMC 입자 화소의 Ni K-edge 에너지 분포 (8340–8348 eV 로 자름) 의 평균 · 표준편차 · 8344 eV 양쪽 봉우리 거리다 (SI p.3).  저자도 Δx · ΔSOC 로 바꾸지 않았다.

**Q5. TPB 가 중요하다는 결론은 얼마나 센가?**
A. 불균일도에서는 동시 통로를 보정해도 남지만 (표 S2 p 0.025), 분극에서는 사라진다 (표 S3 p 0.17).  효과 크기 Cohen d −0.29 · −0.43 이고 'SOC' 평균은 차이가 없다.  저자 스스로 동시 통로 효과가 '더 세고 일관된다' 고 적었다.

**Q6. 입자 크기 · 크기비 효과는?**
A. 이 논문 데이터로는 NMC 크기 ↔ 상태량 *'no clear pattern'* (그림 S8).  크기비 → TPB 밀도는 ref 44 (Lee 2025 Joule) 의 결과를 옮긴 문장이다.

**Q7. SI 빠진 것 있나?**
A. 없다.  본문이 부르는 그림 S1–S8 · 표 S1–S3 · 방법 · 교란 요인 절이 SI 16 쪽에 다 있다.
