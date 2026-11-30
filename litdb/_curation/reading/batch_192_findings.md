# batch 192 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-127)

대상: `hou2022_mechanofusion_coating_bulk_charging_pathways_ni_rich` — 동종 NMC 미분으로 자기코팅한 활물질과 미처리 활물질의 충전 경로 비교.  
서지: Dong Hou, Jiaxiu Han, Chenxi Geng, Zhengrui Xu, Modhi M. AlMarzooqi, Jin Zhang, Zhijie Yang, Jungki Min, Xianghui Xiao, Olaf Borkiewicz, Kamila Wiaderek, Yijin Liu, Kejie Zhao, Feng Lin, “Surface coating by mechanofusion modulates bulk charging pathways and battery performance of Ni-rich layered cathodes”, *PNAS* **119**(49), e2212802119 (2022), DOI `10.1073/pnas.2212802119` [인쇄 본문 p.1].

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 되돌아옴과 측정법

이 배치에 없음

## c — 항복·경도·크리프

이 배치에 없음

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉의 한계와 대안

이 배치에 없음

## f — MPM 접촉·다물체·해상도

이 배치에 없음

## g — 2D에서 3D로의 전이

- [g] `hou2022_mechanofusion_coating_bulk_charging_pathways_ni_rich` | 단면 투영과 재구성 볼륨의 **측정상** 차이: “2DTXM is a projection through the entire sample, the depth profile along the beam direction is not available.” FEA 전 원 그림 역시 1/4 원을 거울 반사한 것 | 카드 §4-2–4-4; SI Note S1 p.2, 본문 p.7 Fig. 5 | [인쇄] | 2D 손상값의 3D 전이식·수렴 검증은 없다.

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압과 닿는 관측 한계

- [j] `hou2022_mechanofusion_coating_bulk_charging_pathways_ni_rich` | “single grains or the grain boundaries cannot be resolved under the current TXM spatial resolution.” 입내 공극은 분해하지만 결정립별 접촉이나 입계 개구를 직접 추적할 수 없다. 초기 MF 외주 틈에는 코팅층과 내부 결정립 사이 간극도 들어간다. | 카드 §3-3·6·11; p.3–4 Fig. 2, Fig. S7 | [인쇄] | 충전 중 생긴 내부 균열에 관한 한계. 분말 압축 또는 탈압을 측정한 것은 아니다.

## k — DEM의 한계를 직접 인용할 수 있는가

이 배치에 없음

## l — 소성변형이 어려운 이유와 우회·비용

이 배치에 없음

## m — 받아들일 통찰

- [m] `hou2022_mechanofusion_coating_bulk_charging_pathways_ni_rich` | **흐름 밖: MF ↔ MIX 대조 설계.** 같은 AM만 MF한 뒤 동일한 방식으로 섞는 대조군을 둔다. 이종 guest 없이도 160 ± 20 nm 층과 벌크 SoC 변화가 생기므로, 최종 성능 차이를 전부 AM–SE 접촉 개선에 돌릴 수 없다. | 카드 §0-1·3-1·9; p.2 Fig. 1, p.4–5 Fig. 3, Fig. S1 | [인쇄] + [카드 판정] | 본 연구 자체에는 MIX·LPSCl 대조군이 없다.
- [m] `hou2022_mechanofusion_coating_bulk_charging_pathways_ni_rich` | **단계 0·R7.** 입자 내부 공극/입자 부피를 입자간 기공과 별도 집계하고, pristine 층하 간극과 탈리튬 후 표면 기점·방사형 균열을 나눈다. 명목 deep에서 내부 공극만 AC/MF ≈40/26%다. | 카드 §3-2–3-3·6; p.3–4 Fig. 2I, Fig. S7, Table S2 | [판독] 세로 10%p 눈금, ±2%p; 정의 [인쇄] | 배치 ICP 기준 실제 제거율도 62/66%로 다르며 압분체 기공률과 비교 불가.
- [m] `hou2022_mechanofusion_coating_bulk_charging_pathways_ni_rich` | **단계 7·흐름 밖: 열화 검증.** 표면층 두께와 분모를 고정하고 hotspot 분율을 기록하되, 군집 크기는 voxel 쌍거리로 따로 낸다. 0.16 µm 껍질의 high-SoC 몫은 27.9→13.8%인 한편 벌크 high-SoC 군집은 커졌다. | 카드 §3-3·6; p.4–5 Fig. 3G,H | [인쇄] | Ni white-line은 상대 SoC 지표; ±2σ 밖 실제 voxel 몫은 분포에 따라 달라진다.
- [m] `hou2022_mechanofusion_coating_bulk_charging_pathways_ni_rich` | **단계 7·결과 전 대조 항목.** 표면 접근의 위치별 차이와 AM 내부 수송을 따로 바꾸는 민감도 시험을 한다. 원 모형은 \(J,0.5J,0.1J\) 경계를 주고 등방 껍질과 재료별 실측 격자변형을 함께 넣었다. | 카드 §4-3·8–9; p.6–8 Fig. 5, Table S3 | [인쇄] + [카드 판정] | 둘레 플럭스·껍질 확산은 가정. 2D 손상을 3D 접촉망 전도·압축 파괴로 옮기지 않는다.

## n — 원문을 더 볼 후보

- [n] L. Zheng, C. Wei, M. D. L. Garayt, J. MacInnis, M. N. Obrovac, Spherically smooth cathode particles by mechanofusion processing. J. Electrochem. Soc. 166, A2924–A2927 (2019). | m: 같은 분말의 미분으로 평활화하는 공정 대조, 카드 §4-1·12, 본문 p.2 ref. 15 | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] C. Geng et al., A low-cost instrument for dry particle fusion coating of advanced electrode material particles at the laboratory scale. J. Electrochem. Soc. 167, 110509 (2020). | m: 장치 기하·처리 불균일을 해석할 원 설계, 카드 §4-1·13, 본문 p.2·8 ref. 16 | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] L. Zheng, T. D. Hatchard, M. N. Obrovac, A high-quality mechanofusion coating for enhancing lithium-ion battery cathode material performance. MRS Commun. 9, 245–250 (2019). | m: 껍질 무질서·비정질성의 전자회절 원 근거, 카드 §3-1·12, 본문 p.3 ref. 21 | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] R. Xu, L. S. de Vasconcelos, J. Shi, J. Li, K. Zhao, Disintegration of meatball electrodes for LiNixMnyCozO2 cathode materials. Exp. Mech. 58, 549–559 (2018). | m: R7에 앞서 충전 유발 결정립 분리와 입계손상 정의 확인, 카드 §4-3·12, 본문 p.6·8 ref. 36 | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] S. Li et al., Mutual modulation between surface chemistry and bulk microstructure within secondary particles of nickel-rich layered oxides. Nat. Commun. 11, 4433 (2020). | m: 표면 처리와 입자 내부 미세구조를 잇는 관측·모형, 카드 §4-3·12, 본문 p.6·8 ref. 37 | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **원문 내부 불일치:** 본문 p.2의 Fig. 1D 단면 지시는 그림·캡션의 **E**와 다르다. Fig. 3의 본문·캡션상 AC/MF 순서는 실제 그림의 행 표지·색(E 청록 MF/F 주황 AC)과 반대다.
- **원문 내부 불일치:** 반복 시험 온도는 Fig. 4 캡션 **25°C**, Methods·Fig. S9–S10 **22°C** [인쇄], 차 **3°C** [카드 산술]. Fig. S10b 가로축은 다른 반복 패널과 달리 `A`로 인쇄됐다.
- **원문 내부 축 점검:** 104의 Fig. S2 \(Q≈3.08\) Å⁻¹와 Fig. S3 \(2\theta≈3.29^\circ\)는 Methods의 ex situ \(\lambda=0.1665\) Å로 직접 대응하지 않는다. \(2\arcsin(Q\lambda/4\pi)≈4.68^\circ\) [카드 산술; 판독 눈금·오차 §3-6]. 파장 재환산 여부 미기재.
- **조건·정의 주의:** 명목 deep ‘~65%’는 Table S2에서 \(1-0.38=0.62\), \(1-0.34=0.66\) [카드 산술]. Fig. 3의 ±2σ와 위/아래 각 2.2%도 비대칭 실측분포에서는 동일 정의가 아니다.
- **서지·연결:** 후보 표에 없던 DOI를 p.1에서 확인했다. 제공된 pan2026 출처 꼬리와 서지 외에 2차 인용 오류를 확정할 자료는 없다. 영상 S1/S2는 SI p.17의 설명만 확인해 프레임을 등록하지 않았다.
- **카드 판독 정정 [메인 세션 대조 2026-11-30]:** §3-5 Fig. 5E — ‘≈2,000 s 에 AC ≈0.35, MF ≈0.07; ≈3,000 s 에 ≈0.58 / 0.3’ → ‘AC ≈0.39, MF ≈0.08; ≈0.59 / 0.34’. Fig. 5 원 래스터 (2101×1570) 에서 곡선 색 화소로 잰 값: 2,000 s 0.394 / 0.083 · 3,000 s 0.593 / 0.339 (눈금 = 원 화소의 눈금 표시) — 끝점 3,326 s · 0.62 / 4,126 s · 0.46 은 카드와 같다.
- **영상 [메인 세션 대조 2026-11-30]:** inbox 의 MP4 두 편 = 각 1920×1080 · 30 fps · 597 프레임 · 약 19.9 s · h264 + AAC. 프레임 머리글: Sup2 = 16 s · 0.26 % → 3291 s · 53.9477 %, Sup3 = 20 s · 0.33 % → 4102 s · 67.3324 % → 끝 시각이 Fig. 5E 의 AC · MF 곡선 끝과 맞아 Sup2 = Movie S1 (AC) · Sup3 = Movie S2 (MF). 프레임에 재료 이름 없음. 카드 §5 에 반영.
- **메인 세션 대조 [메인 세션 대조 2026-11-30]:** 본문 p.1–9 · SI p.1–17 렌더 (Fig. 2I · 3 · 4 · 5 · S2 · S3 · S10 확대) 로 약 120 값 — 날짜 · MF 공정 (45 g · 3,600 rpm · 60 min) · 160 ± 20 nm · 미세변형률 · Table S1–S3 전부 · 27.9 / 13.8 % · 2.2 % · 85.9 / 93.0 % · 166.2 / 167.1 mAh g⁻¹ · c 수축 2.0 / 0.6 % · Methods 수치 (소성 · 탈리튬 · 전극 · 셀 · 빔라인 · 파장) · FEA 입력 · Fig. 2I · 3E–H · 4A–E · S3a · S10 판독 · 원문 내부 불일치 (Fig. 1D/E · Fig. 3 행 · 22/25 °C · S3 각도축 · S10b ‘A’) · 참고문헌 15 · 16 · 21 · 36 · 37 · 39 — 틀린 값 1 (위 Fig. 5E). τ 표기 없음.
- **🔗 [메인 세션 연결 2026-11-30]:** `pfeffer2001_dry_particle_coating_engineered_particulates` (ref. 18) · `chen2004_mechanofusion_dry_coating_dem_2d_host_scraper_inner_piece_collision_frequency` · `dave2003_dry_coating_dem_mechanofusion_hybridizer_maic_three_devices` (MF 장치 DEM) · kissel2026 · kim2023 · pan2026 은 API 가 이미 연결 · 역링크 = `pan2026_thesis_rate_capable_energy_dense_cathode_composites` ([102] 한 줄).
