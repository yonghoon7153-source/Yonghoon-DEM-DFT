# batch 183 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-120)

대상: `yoshida2003_toner_electrostatic_charge_distribution_metal_contact` · 3순위 DEM 카드 · digested 2026-11-29 · 정본 확인 못 함 (API) → 메인 세션: 중복 카드 없음 · 🔗 1 [메인 세션 대조 2026-11-30].  
서지: Mikio Yoshida, Atsuko Shimosaka, Yoshiyuki Shirakawa, Jusuke Hidaka, Tatsushi Matsuyama, Hideo Yamamoto. “Estimation of electrostatic charge distribution of flowing toner particles in contact with metals”, *Powder Technology* 135–136 (2003) 23–34. DOI `10.1016/S0032-5910(03)00155-4` [인쇄 p.1].

## a — 순수 SE의 압력별 기공·진밀도·측정 상태

이 배치에 없음.

## b — 탈압 되돌아옴과 측정법

이 배치에 없음.

## c — 항복·경도·크리프와 일축 항복 환산

이 배치에 없음.

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음.

## e — 큰 변형에서 점접촉 법칙의 파탄 범위와 대안

이 배치에 없음.

## f — MPM 접촉·다물체·강체 결합과 해상도

이 배치에 없음.

## g — 2D→3D 전이

이 배치에 없음.

## h — DEM에서 FE·MPM으로 상태를 넘긴 선례

이 배치에 없음. 단일 충돌 **FEM에서 얻은 역학 정보를 경험식으로 정리하여 PEM(DEM)에 적용**한 것이지, DEM 입자 배치를 FE·MPM으로 넘긴 것이 아니다(카드 §4; p.3–6, p.9–11).

## i — 복합 양극의 압력별 기공

이 배치에 없음.

## j — 가압·탈압 계산과 닿는 명시적 한계

이 배치에 없음. 압밀을 시도하다 한계에 부딪힌 연구가 아니라 작은 변형의 PP 충돌과 진동 대전을 택한 연구다.

## k — DEM의 한계를 직접 말했는가

- [k] `yoshida2003_toner_electrostatic_charge_distribution_metal_contact` · Yoshida et al., 2003, *Powder Technology* 135–136, 23–34 | **말 없음.** 가까운 문장은 “We have to take into account elastic deformation in order to understand the details of impact behavior.” | 카드 §4-2(i) · p.8 §3.2 | [인쇄] | 단일 충돌의 탄성변형 해석 필요성이다. 강체 구·점접촉 DEM의 겹침/밀도 상한이나 조밀 압밀에서의 파탄을 주장하지 않았다.

## l — 입자 소성변형의 어려움·우회·검증·비용

- [l] `yoshida2003_toner_electrostatic_charge_distribution_metal_contact` · Yoshida et al., 2003, *Powder Technology* 135–136, 23–34 | 소성 계산이 어려운 이유는 **말 없음**. “In this simulation, the particle and the plate were assumed as elastic materials, because the coefficient of restitution of PP is very large, and its deformation is small.” 단일 PP 구는 8절점 육면체 32,000요소·33,435절점으로 해석하고 접촉 지속시간을 영상과 대조했다. | 카드 §4 · p.3 §2.2, p.6 Fig. 9, p.8 §3.2 | [인쇄] | 탄성 근사의 시편 조건이지 소성 공극 채움의 수치적 대안이 아니다.
- [l] `yoshida2003_toner_electrostatic_charge_distribution_metal_contact` · Yoshida et al., 2003, *Powder Technology* 135–136, 23–34 | “The particle diameter in vibration was twice as large as that in the experiment of single particle because of simulation load reduction.” 단일 3.2 mm와 진동 PP 6.4 mm·700개, \(d^2\) 포화전하 가정. 대전식은 기본 여섯 계수, 공간전하 \(K_s\), 토너용 \(K_{tm},K_{tp}\)를 사용한다. | 카드 §3-1–2, §4 · p.2, p.4–6, p.10–11 식 (4)–(8) | [인쇄] | 줄인 것은 다입자 진동 계산 부담이다. 실행시간·메모리·속도 향상 수치 없음. 계수는 항복·소성 맞춤값이 아니다.

## m — 받아들일 통찰

- [m] `yoshida2003_toner_electrostatic_charge_distribution_metal_contact` | **흐름 밖: 믹서 대전 / 단계 0의 관측량 사전 정의.** 배치의 nC/g와 개별 입자 pC 빈도를 같이 기록한다. \(K_{tm}=0.625,\ K_s=27.5\)에서 \(K_{tp}\)를 바꾸면 총량은 거의 같아도 30 s 분포의 어깨가 달라진다. | 카드 §3-5·§6·§9 · p.9–11 Fig. 17–18, §3.5 | [인쇄] 조건·저자 결론, [판독] 분포 | 이 계에서 총량만으로 입자 간 전달을 식별하기 어렵다는 근거. 계수 절대값 전이 불가.
- [m] `yoshida2003_toner_electrostatic_charge_distribution_metal_contact` | **흐름 밖: 믹서 단일 충돌 시험 / U2·R2 간접.** \(v_0\cos\theta=8.84\) m/s 고정에서 0·45·60°를 비교하고 별도로 정면 속도만 바꾼다. PP–Al의 면적+미끄럼 효과와 PP–PP의 미끄럼 효과를 분리할 수 있다. | 카드 §3-2–3·§9 · p.2 Fig. 2, p.5 Fig. 7–8, p.7 Fig. 10 | [인쇄] 조건, [판독] 계열 차이 | MPM 마찰계수나 SE 물성값을 주지 않는다.
- [m] `yoshida2003_toner_electrostatic_charge_distribution_metal_contact` | **후보 D0 / 흐름 밖: 표면 전하 해상도.** 자리 수 32·200·392에서 바뀌지 않는다고 검사한 것은 PP의 총전하/질량이다. 입자 분포를 쓸 계산은 부호별 빈도·꼬리까지 따로 수렴 시험한다. | 카드 §3-4·§9 · p.5 Fig. 6, p.8 Fig. 15, p.11 §3.4 | [인쇄] 원 시험, [카드 판정] 추가 시험 | 표면 분할을 기계 격자나 입자 지름당 셀 수로 읽지 않는다.
- [m] `yoshida2003_toner_electrostatic_charge_distribution_metal_contact` | **흐름 밖: 믹서 DEM 구현 명세.** ‘충돌 위치에 저장’, ‘면적·미끄럼 및 \(Q_{\rm ini}+K_sQ_{\rm ave}\)로 전달량 계산’, ‘영상력·Coulomb 힘으로 운동에 반영’을 별개 항목으로 기록한다. | 카드 §0-1·§3-1·§9 · p.5–6 §2.3.2, p.9–10 식 (2)–(8) | [인쇄] | 평균전하 보정을 자리별 국소장·CPD 해석으로 바꾸어 인용하지 않는다.

## n — 더 볼 원 논문 후보

- [n] H. Masui, Y. Murata, J. Electrostat. 32 (1994) 31. (서지 일부만) | m: 고분자–고분자 대전 순서가 접촉·마찰 조건에 따라 바뀐다는 주장의 원 실험 조건 확인. 카드 §12, p.2 및 p.11 ref [4]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] P.A. Cundall, O.D.L. Strack, Geotechnique 29 (1979) 49. (서지 일부만) | k·m: 이 논문이 PEM 방법의 출처로 둔 원전에서 기계 접촉 가정을 확인. Yoshida의 전하 전달식과 구별. 카드 §4·§12, p.4 및 p.11 ref [6]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] H. Masuda, T. Komatsu, K. Iinoya, AIChE J. 22 (1976) 558. (서지 일부만) | m: 평균전하에 의한 공간전하 보정의 선행 실험·모델 범위 확인. 카드 §3-1·§12, p.6 및 p.12 ref [11]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] N. Masui, Y. Murata, Jpn. J. Appl. Phys. 23 (1984) 550. (서지 일부만) | m: 다입자계 공간전하 효과의 두 번째 원 출처. 어떤 장 또는 평균량을 썼는지 확인할 대상. 카드 §3-1·§12, p.6 및 p.12 ref [12]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **2차 인용 귀속:** N-120의 “표면 대전 자리 32 · 200 · 392 개”는 원 Fig. 6과 일치한다. “충돌마다 CPD + 국소 전기장”은 평균전하 보정·면적·미끄럼을 쓰는 원 식 (2)–(8)과 다르다. Fig. 64–65도 원 논문 번호가 아니다. `matsusaka2010_triboelectric_charging_powders_review` L348·L162·L288 중 어느 문장이 리뷰 일반론이고 어느 문장이 Yoshida 귀속인지 정본 대조 필요. 카드 전문·동일 저자 같은 해 카드·독립 카드 유무는 정본 확인 못 함 (API). → 메인 세션: 그 카드 L162 · L288 = 리뷰 p.5802–5803 서술의 전재 (CPD · 국소 전기장 · Fig 64–65 는 리뷰 쪽 표현 · 리뷰 그림 번호), L348 = 참고문헌 표 (서지 일치). 자리 수와 '30 s 뒤 ≈ 5 µC/kg' (= 원문 Fig. 14–15 PP 30 s −4.7 ~ −5.1 nC/g) 는 원문과 맞는다 · 정본 papers/에 이 논문 중복 카드 없음 (paulick2015 · stallard2022 의 Yoshida 2005 는 다른 논문) [메인 세션 대조 2026-11-30].
- **원문 내부 불일치:** 초록 p.1은 입자 쪽 면적이 크다, 본문 p.8–9 §3.2는 판 쪽이 크다고 썼다. p.2 §2.1 속도 상한 16.07 m/s와 Fig. 2(c) 17.7 m/s도 다르다([카드 산술] \(8.84/\cos60^\circ=17.68\) m/s). 초기전하 하한 −400 pC [인쇄 p.2] 밖에 실제 기호가 있다(Fig. 8(a) 약 −575±15 pC [판독]).
- **물성·단위 주의:** p.3 Table 1 영률은 인쇄 열 순서로 Al \(1.39\times10^9\), PP \(7.06\times10^{10}\) Pa다. [카드 산술] PP/Al ≈ 50.8이지만 정정 근거가 없어 전치하지 않는다. Fig. 14–17의 *Total charge*는 nC/g라서 p.11의 “약 두 배”는 전체 nC가 아니다(카드 §3-5 질량 환산). Fig. 10의 영에 가까운 정면 미끄럼과 Fig. 12(b)의 작은 비영 계산 전하 간 상세 대응도 명시되지 않는다.
- **서지:** queue PDF 정보의 Title은 DOI 문자열, Author는 빈칸이다. 원문 p.1의 제목·여섯 저자·*Powder Technology* 135–136 (2003) 23–34·DOI로 확정했다. 후보 표와 실질 서지 차이 없음.
- **메인 세션 대조 [메인 세션 대조 2026-11-30]:** Fig. 14–17 은 PDF 벡터 표식 좌표 (틀 · 눈금 위치로 환산), Fig. 7–8 은 원 래스터 (1,700 px 폭) 에서 직선을 다시 맞춰, Fig. 5(b) · 10 · 12 · 13 · 18 · 19 는 쪽 그림으로 대조했다 — 예: Fig. 8(a) 0° · 45° · 60° 선 (−200 / 0 / +200 pC) = −10.6/−14.9/−19.1 · −16.4/−20.7/−25.1 · −20.5/−28.1/−35.7 pC · Fig. 14 K_s 0/3/4/5 의 30 s = −7.55/−5.64/−4.94/−4.30 nC/g · Fig. 17 실험/계산 5 s = −5.36/−4.39 nC/g. Table 1 · 본문 · 방법 수치 · 식 (2)–(8) · 참고문헌 [4] [6] [11] [12] 포함 약 150 값 — 틀린 값 0.
- **🔗 [메인 세션 연결 2026-11-30]:** 참고문헌 밖 = `oguchi1986_contact_electrification_inorganic_binary_compounds` (금속 기준재 blow-off 분리 전하 · 상대재에 따른 부호 반전). 참고문헌 12 편 중 정본 카드가 있는 것은 없다 (파일 목록 · 제1 저자 grep).
