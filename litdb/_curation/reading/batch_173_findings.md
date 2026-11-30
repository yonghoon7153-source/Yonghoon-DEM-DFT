# batch 173 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-104)

대상: `danner2016_thick_electrode_3d_microstructure_resolved_simulation` · 후막 수송 / BEST 계열 · SI 없음 · 정본 확인 못 함 (API) → 메인 세션: 중복 카드 없음 · 🔗 5 [메인 세션 대조 2026-11-30].  
서지: Timo Danner, Madhav Singh, Simon Hein, Jörg Kaiser, Horst Hahn, Arnulf Latz, **Thick electrodes for Li-ion batteries: A model based analysis**, *Journal of Power Sources* **334** (2016) 191–201. DOI `10.1016/j.jpowsour.2016.09.143` [인쇄 PDF p.1].

## a — 순수 SE의 압력별 기공·진밀도·측정 상태

이 배치에 없음

## b — 탈압 뒤 되돌아옴·측정법

이 배치에 없음

## c — 항복·경도·크리프·일축 환산

이 배치에 없음

## d — 단단한 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙의 한계와 대안

이 배치에 없음

## f — MPM 접촉·다물체·강체 결합과 해상도

이 배치에 없음

## g — 2D 결과의 3D 전이

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — AM+SE 복합 양극의 압력별 기공

이 배치에 없음

## j — 저자가 밝힌 한계 중 가압·탈압 계산과 닿는 것

- [j] `danner2016_thick_electrode_3d_microstructure_resolved_simulation` | **성형 후 구조를 수송 계산의 입력으로 대체할 때의 한계**: 흑연을 SEM·거시 물성·입도에 맞춰 가상 생성했으나 “Local inhomogeneities and bottle-necks for lithium ion transport are not captured in this approach.” 후막 320 µm, C/2 탈리튬화에서 실험 용량 손실을 과소예측했다. | 카드 §3-3–3-4, §4-1, §11 / p.3 §3.1, p.6 §4.1, Fig. 2d–3 | [인쇄] | 압밀 해법 자체의 한계가 아니라 **단계 7에 넘기는 기하의 대표성** 한계. 탈압 데이터 없음.

## k — DEM 한계에 대한 직접 진술

이 배치에 없음

## l — 입자 소성변형이 어려운 이유·우회·비용

이 배치에 없음

## m — 받아들일 통찰

- [m] `danner2016_thick_electrode_3d_microstructure_resolved_simulation` | **단계 7 / 흐름 밖: 후막 수송** — 결함 위치 고정·크기 변경과 크기 고정·위치 변경을 별도로 계산한다. 집전체 가까운 큰 피복 결손에서 고체 전류가 저전도 NMC를 통과하고 SOC 전선의 시작 위치도 달라졌다. | 카드 §3-6, §9 / p.7–9 §4.3, Fig. 5–6 | [인쇄] | 액상계 NMC의 전자 경로 사례. 황화물 접촉의 결함 임계 크기나 전도도 값은 옮기지 않는다.
- [m] `danner2016_thick_electrode_3d_microstructure_resolved_simulation` | **단계 0·7 / 결과 전 대조 항목** — 체적평균 모델에서는 계면 전류에 \(a^v\)를 곱해 체적항을 만들고, 상을 직접 푸는 모델에서는 법선 유속으로만 넣는다. 같은 구조를 두 방식으로 견줄 때 반응 면적을 두 번 곱하지 않는다. | 카드 §4-2, §6 / p.4 식 (4), p.5 Table 2 식 (6)–(19) | [인쇄]·[카드 제안] | 반응·수송의 보존식 대응이지 기계 접촉 면적 규칙은 아니다.
- [m] `danner2016_thick_electrode_3d_microstructure_resolved_simulation` | **흐름 밖: 열화 진단** — 국소 \(\eta_{\rm pl}<0\), 같은 위치의 이온 공급, 실제 전압 상한을 함께 보고한다. C/2의 가능 구간은 4.2 V 위이며, 1C·4.05 V 사례에서 흑연 내부의 음의 과전압 영역 전체가 공급 가능 영역은 아니다. | 카드 §3-7, §6 / p.9 식 (5), Fig. 7; p.10 Fig. 8 | [인쇄] | 필요조건 검사. 공급 임계 농도·석출 질량을 얻은 것은 아니다.
- [m] `danner2016_thick_electrode_3d_microstructure_resolved_simulation` | **흐름 밖: 모델 검증** — 맞춤에 쓴 얇은 반쪽 셀과 후막·완전 셀을 나누고, 미정규화 용량의 컷오프와 수치 중단을 따로 표시한다. 후막 완전 셀의 방전 실험은 C/10 약 232 mAh, C/2 약 105 mAh인데 고율 3D 선이 중간에 끝난다. | 카드 §3-3, §3-5, §6 / p.5–7 §§4.1–4.2, Fig. 4b | [인쇄]·[판독: x 눈금 100 mAh, 약 ±3–5 mAh] | 얇은 셀의 맞춤 일치가 후막 말단 용량의 검증은 아니다. 우리 두 기계 모델은 각각 실험에만 맞춘다.

## n — 원문 참고문헌 중 후속 후보

- [n] M. Singh, J. Kaiser, H. Hahn, Thick electrodes for high energy lithium ion batteries, J. Electrochem. Soc. 162 (7) (2015) A1196–A1201, http://dx.doi.org/10.1149/2.0401507jes. | m: 반쪽/완전 셀의 제조·실험 프로토콜과 급격한 용량 저하의 원 관찰; 카드 §3-2·§4-1, 원문 p.2 [1] | 정본 카드 없음 (papers/ 목록 · DOI grep) [메인 세션 대조 2026-11-30]
- [n] A. Latz, J. Zausch, Thermodynamic consistent transport theory of Li-ion batteries, J. Power Sources 196 (6) (2011) 3296–3302, http://dx.doi.org/10.1016/j.jpowsour.2010.11.088. | m: 전기화학 퍼텐셜·계면 반응 유속의 정의를 원 유도에서 확인; 카드 §4-2·§11, 원문 p.4–5 [8] | 정본 카드 없음 (papers/ 목록 · DOI grep) [메인 세션 대조 2026-11-30]
- [n] A. Latz, J. Zausch, Multiscale modeling of lithium ion batteries: thermal aspects, Beilstein J. Nanotechnol. 6 (2015) 987–1007, http://dx.doi.org/10.3762/bjnano.6.102. | m: Table 2의 3D 열과 국소 극값 대 평균의 대응; 카드 §4-2·§12, 원문 p.4–5·9 [10] | 정본 카드 없음 (papers/ 목록 · DOI grep) [메인 세션 대조 2026-11-30]
- [n] S. Hein, A. Latz, Influence of local lithium metal deposition in 3D micro-structures on local and global behavior of Lithium-ion batteries, Electrochim. Acta 201 (2016) 354–365, http://dx.doi.org/10.1016/j.electacta.2016.01.220. | m: 석출 필요조건의 원 모델, 실제 침착과 국소 과전압 판정의 차이; 카드 §3-7, 원문 p.8–9 [17] | 정본 카드 없음 (papers/ 목록 · DOI grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **원문 내부 불일치 — 결함 기하:** p.7의 M = \(76\times50\times50\) voxel, Table 1의 1.48 µm/voxel → **112.48×74.0×74.0 µm** [카드 산술]. p.8의 ‘medium’은 **약 106×90×90 µm** [인쇄]. 허용 결함 치수로 확정할 수 없다.
- **원문 내부 불일치 — 면적 용량 척도:** Fig. 7의 인쇄 단위 mAh m⁻²대로면 \(80\times0.0025=0.20\) mAh [판독·카드 산술; Table 3의 25 cm² 기준]. Fig. 4b 후막 셀의 수백 mAh와 척도가 맞지 않는다. 단위 정정은 보류한다.
- **원문 내부 불일치 — 기호와 차원:** p.10의 \(\phi_s,\phi_e\) 상 설명이 Table 2와 반대이고, \(\varphi_e\)의 J mol⁻¹ 표기는 식 (5)의 V 단위와 직접 맞지 않는다. 식 (3)의 농도 곱과 Table 3의 \(i_{00}\) 단위를 곱한 값은 mol m⁻² s⁻¹이지 A m⁻²가 아니다(카드 §11 산술).
- **원문 내부 불일치 — 시험 방향·출처:** p.6 Fig. 3b 설명의 “lithiation” ↔ Fig. 3 캡션의 “delithiation”; 흑연 \(D_s\) 출처는 p.5 서술 [34] ↔ Table 3 [27].
- **이웃 카드·서지:** N-104 후보 행의 빠진 제목과 queue의 축약 저자열은 원문 첫 쪽으로 보완했다. 제공된 Lee L374·Park L880 인용에 확정할 수 있는 수치 오류는 없다. Park 쪽 [19]는 Danner 자체의 [19]가 아니다. 정본에 이 논문 중복 카드 없음(파일 목록 · DOI · 제목) [메인 세션 대조 2026-11-30]. 이웃 두 카드의 전문은 대조하지 않았다.
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** Ebner 2013 *Adv. Energy Mater.* 3, 845 (ref. [22]) = 정본에 카드 있음 (`ebner2013_srxtm_nmc_cathode_microstructure_open_dataset_segmentation`) → 🔗 연결 · n 에서 뺌.
