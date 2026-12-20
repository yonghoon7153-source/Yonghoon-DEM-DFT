# batch 206 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-167)

대상: `pang2026_gai3_liga_lii_dual_phase_sei_li_lpscl_anode` · N-167 (후보 표 밖 · 1저자 12-18 직접 업로드 · 요청 *"dft, dem 잘 분류해서"*) · 본문 10 쪽 + SI 19 쪽 (그림 S1–S13 · 표 0).
서지: Bo Pang, Menglu Lu (공동 1저자), Tianqi Yang, Zhan Wu, Haiyuan Zhang, Hongjie Wang, Qiang Sheng, Wenkui Zhang, Ruyi Fang, Yang Xia, Hui Huang, Xinhui Xia, Jun Zhang, *Synergistic Dual-Phase Li-Ga/LiI Interphase Decouples Ionic and Electronic Transport in Sulfide-Based All-Solid-State Lithium Batteries*, *Small* 0 (2026) e76829. DOI `10.1002/smll.76829`.

분류 한 줄: 실험 + DFT + AIMD (SE · DFT 축) · DEM · MPM · FEM 계산 없음 · DEM 과 닿는 실험 조건 셋 (100 MPa 30 s 압착 · AFM DMT · W_adh) 은 카드 §0-1 · §7-2 에서 '옮기지 않는다' 로 처리.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (SE 120 mg 을 100 MPa 30 s 로 한 번 눌렀다는 조건만 · 기공률 · 밀도 · 두께 측정 없음 · SI p.S3 §1.4)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

- [c] `pang2026_gai3_liga_lii_dual_phase_sei_li_lpscl_anode` | AFM PeakForce QNM DMT 탄성률 평균 맨 Li 3.23 GPa · GaI₃@Li 14.29 GPa — 항복 · 경도 · 크리프는 없음 | 카드 §3-2 · §7-2 / 본문 p.3 · Fig. 2 | [인쇄] | Li 금속 위 얇은 막을 기판째 잰 값 · 색 막대에 음의 탄성률 (−761.5 MPa · −2.2 GPa) = 맞춤 인공물 흔적 · 탐침 · 막 두께 [미확인] · SE 입자 값 아님 → DEM · MPM 입력 금지

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D→3D 전이

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음 (양극은 슬러리 코팅 · 80 °C 10 h 건조 · 압착 조건 · 기공 없음 · SI p.S3)

## j — 가압·탈압 계산과 닿는 저자 명시 한계

- [j] `pang2026_gai3_liga_lii_dual_phase_sei_li_lpscl_anode` | 운전 중 적층 압력 · 온도를 적지 않았다 — 저자가 한계로 말한 것은 아니고 원문 전수에 없다 | 카드 §3-1 · §12 / SI p.S3 | [미확인] | 대칭 셀 CCD · 수명을 다른 논문과 견줄 수 없다

## k — DEM의 한계를 직접 말했는가

말 없음 — Pang et al., *Small* 0 (2026) e76829 (DOI 10.1002/smll.76829) · 이 논문은 DEM 을 쓰지도 언급하지도 않는다.

## l — 입자 소성·큰 변형을 계산하기 어려운 이유와 우회

말 없음 — Pang et al., *Small* 0 (2026) e76829 (DOI 10.1002/smll.76829) · 입자 계산 없음.

## m — 받아들일 통찰

- [m] `pang2026_gai3_liga_lii_dual_phase_sei_li_lpscl_anode` | **흐름 밖: 우리 DFT 갈래의 '반응 안 함' 서술:** 짧은 AIMD 'intact' 대신 반응 에너지 혼합 곡선 (Fig. 4g · LiI 직선) 을 같이 낸다. 이 논문의 AIMD 대조는 그림에서 안 보였고 (Fig. 4i · 4k 같음) 관측창 298 K · 30 ps 는 기대 사건 1 ≈ 0.15 eV 까지다 [카드 산술]. 왜: CEI · SEI 서술이 AIMD 단독 '안정' 으로 무너지는 것을 막는다. | 카드 §3-5 · §7-1 · §9 ① / Fig. 4g–k | [판독 · 카드 산술] | 반응 에너지 계산법 [미확인]
- [m] `pang2026_gai3_liga_lii_dual_phase_sei_li_lpscl_anode` | **결과 전 대조 항목 (점착 일 인용):** W_adh 를 인용할 때 γ_A · γ_B 값과 σ 기준 (변형 벌크 · c 축만 이완) 이 실렸는지부터 본다. 이 논문은 SI 식 (1) · (2) 만 있고 γ 가 없다. 왜: 우리 W_ad 갈래 (W_sep 꼴 · 양극 쪽) 와 정의 · 계면이 다른 값이 '점착' 이름으로 섞이는 것을 막는다. | 카드 §4 · §7-1 · §9 ② / SI p.S5 식 (1)–(2) · Fig. 4d | [인쇄] | 우리 W 값은 싣지 않음 (위치만)
- [m] `pang2026_gai3_liga_lii_dual_phase_sei_li_lpscl_anode` | **흐름 밖: 대조군 값은 그림에서 다시 읽는다:** 본문 서술 (맨 Li CCD 0.6 · "premature short") 과 그림 (0.9 mA cm⁻² 에서 ≈ 1,340–1,400 h · CCD 흔적 ≈ 1.4 까지 단락 없음) 이 어긋난다. 왜: 우리 덱 · 원고에서 문헌 개선 폭을 옮길 때 과장을 그대로 싣지 않는다. | 카드 §10 1–3 / Fig. 3c–d · S5 · S7 | [판독] | 그림 판독 ± 수십 h

## n — 참고문헌 중 원문 확인 후보

- [n] S. T. Luo, Z. Y. Wang, X. L. Li, et al., Growth Of Lithium-Indium Dendrites In All-Solid-State Lithium-Based Batteries With Sulfide Electrolytes, Nat. Commun. 12 (2021) 6968. | m: 카드 §13. 합금 음극도 황화물에서 덴드라이트를 낸다는 반례 — 이 논문의 '합금 = 균일 석출' 서술과 견줌. | litdb 카드 없음 (ls · grep 확인)
- [n] H. J. Choi, D. W. Kang, J. W. Park, et al., In Situ Formed Ag-Li Intermetallic Layer for Stable Cycling of All-Solid-State Lithium Batteries, Adv. Sci. 9 (2022) 2103826. DOI 10.1002/advs.202103826 | m: 카드 §13. in situ 합금 층 선례 · Li 금속 음극 절 Ag/C 갈래와 연결. | litdb 카드 없음
- [n] Z. X. Wang, Y. Jiang, J. Wu, et al., Doping Effects Of Metal Cation On Sulfide Solid Electrolyte/Lithium Metal Interface, Nano Energy 84 (2021) 105906. DOI 10.1016/j.nanoen.2021.105906 | m: 카드 §13. 황화물 | Li 계면 DFT 설정 비교용. | litdb 카드 없음
- [n] W. Jiang, L. J. Yan, X. M. Zeng, et al., Adhesive Sulfide Solid Electrolyte Interface for Lithium Metal Batteries, ACS Appl. Mater. Interfaces 12 (2020) 54876–54883. DOI 10.1021/acsami.0c17828 | m: 카드 §13. 황화물 | Li 점착 서술 선례. | litdb 카드 없음
- [n] C. S. Wu, B. Emley, L. H. Zhao, et al., Understanding the Chemo-mechanical Function of the Silver–Carbon Interlayer in Sheet-type All-Solid-State Lithium–Metal Batteries, Nano Lett. 23 (2023) 4415–4422. DOI 10.1021/acs.nanolett.3c00720 | m: 카드 §13. Ag–C 인터레이어 화학 · 역학. | litdb 카드 없음

## 카드 문제

- 원문 문제 (카드 §10 에 17 건): Fig. S11 LiI/LPSC 열지도 제목 "LPSC/LiGa" · Fig. 3b 범례 GaI₃@Cu · Fig. 4b 제목 (표면) ↔ 본문 (벌크) · Fig. 4g 가로축 뒤집힘 [추정] · XPS Ga–Li 18.5 대 ≈ 17 eV · Fig. 5g 비교 문헌 31–42 = Zn · 레이저 논문 · SI 참고문헌 [1]–[3] 방법 원전 오인용.
- 크롭: Fig. S9 도구 크롭이 위쪽 표지를 잘라 다시 잘랐다 (figures.json 에 기록). 시트 크기로만 본 그림 9 장 (Fig. 1 · S1 · S3 · S4 · S6 · S8 · S10 · S12 · S13) 에서는 값을 읽지 않았다.
- pdf_map: inbox 파일 이름 (`paper3_main.pdf` · `paper3_SI.pdf`) 이 slug 와 토큰이 안 겹쳐 한 줄 더했다.

## 2026-12-20 보강 (듀엣 · 전수조사 뒤 · 같은 카드)

- 카드에 §3-7 절별 결과 (원문 절 · 그림 하나씩) 와 🗨️ Q&A 9 쌍을 보탰다. 시트 크기로만 봤던 9 장을 포함해 크롭 25 장 전부를 원해상도로 다시 봤고, 본문 p.4 · 5 · 7 · SI p.18 은 600 dpi 로 다시 그려 확대 판독했다. 옛 [판독] 값은 그대로 맞았다.
- 새 원문 문제 9 건 (카드 §10 ⑱–㉖): 5 C · 10 C 100 회째 충전이 4.2 V 차단에 못 닿음 (CE ≤ ≈ 42 / 85 % · 원문 CE 미보고) · S13 '1 회째' ↔ Fig. 5d · 5e 1 회째 불일치 · 맨 Li 5 C '빠른 실패' 없음 · 같은 전류에서 GaI₃@Li 과전압이 더 큼 · CCD 단계 크기 0.5 ↔ 0.1 · LiI 직접 증거가 HRTEM 줄무늬 하나 (FFT 호 간격 불일치) · Ga 3d 배정 위치 · R0 셀 간 ≈ 3 배 · AFM 막대그림 잘림.
- 고친 것: 쪽 번호 셋 (SI p.S4 · 본문 p.6 · p.7) · Ga 0.0069 mg 표지 (인쇄값) · Fig. 3b · S4 '@Cu' 판정 (오기 단정 → 못 가림) · 참고문헌 42 (조직공학 지지체).
- [m] 결과 전 대조 항목 (전자 차단 서술): SEI 상의 '전자 절연' 은 벌크 띠틈이 아니라 Li E_F 대비 전도대 바닥으로 본다 — 이 논문 S10 판독으로 LiI ≈ +1.0 · Li₂S ≈ +0.6 · LiCl ≈ +1.8 eV [카드 산술 · 가정] (카드 Q&A ③).
- [m] 결과 전 대조 항목 (고율 수명 인용): 방전 용량 그림만 있는 수명 주장은 충방전 곡선 (차단 전압 도달 · CE) 을 같이 본다 (카드 Q&A ⑥).
