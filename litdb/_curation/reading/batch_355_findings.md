# 배치 355 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-271)

카드 = `zhao2022_lgps_particle_size_chemomechanical_failure_lithiation_insitu_sem` (원문 = 본문 8 쪽 (인쇄 p.411–418) + SI 19 쪽 (Fig. S1–S15 · Table S1) + 영상 7 편 · 크롭 63 = 그림 19 + 표 1 + 식 16 + 근거 문단 20 + 영상 장면 7).
서지 (k · l 인용용) = Zhao J., Zhao C., Zhu J., Liu X., Yao J., Wang B., Dai Q., Wang Z., Chen J., Jia P., Li Y., Harris S. J., Yang Y., Tang Y., Zhang L., Ding F., Huang J., *Size-Dependent Chemomechanical Failure of Sulfide Solid Electrolyte Particles during Electrochemical Reaction with Lithium*, Nano Lett. 2022, 22, 411–418, DOI 10.1021/acs.nanolett.1c04076.
재료 = LGPS 입자 하나씩 · LPSCl 과 복합 양극은 없다.  쪽 = 인쇄 쪽 (SI 는 PDF 쪽).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (펠릿은 *"prepared under high pressure"* 라고만 적고 압력 · 기공 · 진밀도가 없다 · p.414).

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
- [c] zhao2022_lgps_particle_size_chemomechanical_failure_lithiation_insitu_sem | 항복 · 경도 · 크리프 값은 없다.  FEM 입력으로 LGPS E 37.19 · ν 0.3, Li₂S E 83.08 · ν 0.2 를 문헌에서 가져왔다 | Table S1 (SI p.15) · 카드 §3-6 | [본문] | 단위가 안 적혀 GPa 로 읽음 · 조밀 결정의 계산값

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
이 배치에 없음 (3D 입자를 2D 화면으로 보고 부피 변화를 적었지만 바꾼 방법은 없다 · Fig. S12).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] zhao2022_lgps_particle_size_chemomechanical_failure_lithiation_insitu_sem | 3 µm · 1 µm 문턱은 LGPS 가 Li 와 반응하는 동안 본 값이고 저자가 든 원인도 반응 팽창이라, 누를 때의 파쇄 문턱으로 쓸 수 없다.  근거: *"Large volume expansion occurs during the electrochemical reaction between lithium and LGPS, which induces large stress, causing fracture of the LGPS particles"* · *"compression did not fracture the LGPS particle"* (인듐을 씌운 탐침 · 30 µm 입자 하나) · 문턱 식에 압력 항이 없음 | p.412 · p.415–416 (카드 §0 · §4-3) | [본문] | 누른 힘과 펠릿 압력의 값이 없어 "눌러도 안 깨진다" 까지는 말하지 못한다 · 누름을 뺀 대조는 20 µm 하나뿐이라 문턱 (10 µm 이하) 에 탐침 힘의 몫이 섞였는지도 모른다
- [j] 같은 카드 | 압력을 재면서 Li 없이 크기별 입자를 누른 시험이 없다 | 카드 §4-3 | [카드 해석] | —

## k — DEM 의 한계 (서지: Zhao et al., Nano Lett. 2022, 22, 411)
- [k] zhao2022_lgps_particle_size_chemomechanical_failure_lithiation_insitu_sem | **말 없음** (DEM 을 쓰지도 언급하지도 않는다) | — | — | —

## l — 소성변형이 왜 어려운가
- [l] zhao2022_lgps_particle_size_chemomechanical_failure_lithiation_insitu_sem | **말 없음**.  E 와 ν 만 넣은 FEM 이 부피 50 % 팽창을 받아 4.3 ~ −5.3 GPa 의 응력을 내고, 남는 차이를 맞춤 계수 α = 15 하나가 떠안는다 (원문은 α 를 파동 · 열로 사라지는 몫이라고 적는다) | p.415–416 · Fig. S13b (카드 §4-1 · §4-4 · §11-3) | [본문 · 카드 해석] | α 는 부서진 조각 크기 9 점에 맞춤 · D 7 µm 위에서는 조각 크기의 평균이 두 배 어긋남

## m — 받아들일 통찰
- [m] zhao2022_lgps_particle_size_chemomechanical_failure_lithiation_insitu_sem | **문턱을 옮길 때 응력의 원인을 함께 적는다**: 같은 "3 µm 파쇄" 라도 반응 팽창과 누름은 다른 현상이다.  우리 쪽 = 비교 문서와 이웃 카드의 "LPSCl >3 µm 파쇄" 줄을 고치는 일 · 후보 D0 에 파쇄 규칙을 넣을지 정하는 근거 | p.412–416 (카드 §0 · §9-1 · §9-2) | [본문] | —
- [m] 같은 카드 | **한 원인을 빼는 대조**: 탐침을 옆에 대어 누름의 몫을 뺐다.  우리 쪽 = 거꾸로 Li 없이 LPSCl 가루를 여러 압력으로 누르고 앞뒤 입도를 같은 방법으로 재는 실험 (단계 4 의 입력 확인) | p.412–413 · Fig. S2 (카드 §4-3 · §9-3) | [본문 · 카드 해석] | —
- [m] 같은 카드 | **맞춘 자료로 검증하지 않는다**: α 를 조각 크기에 맞추고 같은 실험의 문턱 (≈1 µm) 과 견줘 "very close" 라고 적었다.  문턱은 α 에 정비례하고, 표면 에너지를 다른 문헌값으로 바꾸면 1.2–1.6 µm 로 움직인다.  우리 쪽 = R5 (맞추는 값은 하나) 와 결과 전 대조 항목을 나누는 일 | p.416 (카드 §11-3 · §9-4) | [본문 · 카드 산술] | —
- [m] 같은 카드 | **금은 길이와 시각으로 적는다**: 2.2 µm 입자의 금이 영상 시각 2.6 s 까지 늘고 벌어졌다가 6.4 s 까지 다시 좁아졌다 (영상 S6 · 실제 초로 바꾸지 않음).  "있다 · 없다" 판정은 본 때에 따라 바뀐다.  흐름 밖: 균열 관찰의 보고 방식 | Movie S6 (카드 §3-8 · §9-5) | [판독] | 까닭은 모름 · 그림에 인쇄된 초와 영상 시각 × SI 배속이 0.7–7 배로 어긋나 시각을 옮길 때 어느 시계인지 적는다 (카드 §11-13)

## n — 논문 에이전트 후보
- [n] Madsen, K. E.; Bassett, K. L.; Ta, K.; Sforzo, B. A.; Matusik, K. E.; Kastengren, A. L.; Gewirth, A. A. Direct Observation of Interfacial Mechanical Failure in Thiophosphate Solid Electrolytes with Operando X-Ray Tomography. Advanced Materials Interfaces 2020, 7, 2000751. (원문 참고 9 그대로) | j — 낱알이 아닌 조건에서 본 티오인산염 SE 의 계면 파괴 (제목 기준) · 카드 §13 | papers/ 파일 없음 · wishlist · 받을 목록에 없음
- [n] Glenn, L. A.; Gommerstadt, B. Y.; Chudnovsky, A. A fracture mechanics model of fragmentation. J. Appl. Phys. 1986, 60, 1224−1226. (원문 참고 34 그대로) | l — U_e = αE_s 의 원전 · α 의 뜻과 범위 · 카드 §13 | papers/ 파일 없음 · wishlist 에 없음
- [n] Wang, Z. Q.; Wu, M.; Liu, G.; Lei, X.; Xu, B.; Ouyang, C. Elastic Properties of New Solid State Electrolyte Material Li10GeP2S12: A Study from First-Principles Calculations. Int. J. Electrochem. Sci. 2014, 9, 562−568. (원문 참고 35 그대로) | c — LGPS 37.19 GPa 의 원전 (다른 카드의 21.7 GPa 와 갈림) · 카드 §13 | papers/ 파일 없음 · wishlist 에 없음
- [n] Liu, X. H.; Zhong, L.; Huang, S.; Mao, S. X.; Zhu, T.; Huang, J. Y. Size-Dependent Fracture of Silicon Nanoparticles During Lithiation. ACS Nano 2012, 6, 1522−1531. (원문 참고 28 그대로) | l · 흐름 밖 — 반응 팽창의 임계 크기를 낸 앞선 틀 · 카드 §13 | papers/ 파일 없음 · wishlist 에 없음
- [n] Tippens, J.; Miers, J. C.; Afshar, A.; Lewis, J. A.; Cortes, F. J. Q.; Qiao, H.; Marchese, T. S.; Di Leo, C. V.; Saldana, C.; McDowell, M. T. Visualizing Chemomechanical Degradation of a Solid-State Battery Electrolyte. ACS Energy Lett. 2019, 4, 1475−1483. (원문 참고 10 그대로) | j — 셀 안의 열화를 영상으로 본 연구 (제목 기준) · 카드 §13 | papers/ 파일 없음 · wishlist 에 없음
- (이미 받을 목록에 있음) Ning 2021, Nat. Mater. 20, 1121 — 원문 참고 19.

## 카드 문제
- 새 카드라 카드 문제는 없다.  원문 문제는 카드 §11 에 무게별로 적었다 (결론이 바뀜 3 · 값을 옮길 때 조심 10 · 오타 수준 6).
- 다른 카드와 비교 문서에서 고칠 곳: 이 문턱을 원인 없이, 또는 누를 때의 파쇄처럼 쓴 줄이 있다 — `comparison_vs_ours_DEM.md` 665 · 2925–2926 · 3705–3707 · 4761 줄 · `comparison_vs_ours.md` 428 · 1070 줄 · `INDEX.md` 24 줄 · `fan2026_…` 카드 218 · 308 줄 · `zunker2024_mdr_contact_model_partI` 321 줄 · `zunker2025_dem_large_deformation_compaction` 823 줄 등 (고치지 않았다).
