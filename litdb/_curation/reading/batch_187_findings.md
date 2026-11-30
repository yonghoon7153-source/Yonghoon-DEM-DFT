# batch 187 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-122)

대상: `inoue2017_porous_electrode_structure_effective_ionic_electronic_conductivity` · 후보 근거 b35 `otani2023_ionic_conductivity_path_resistance_separation_model` L262.  
서지: Gen Inoue, Motoaki Kawase, “Numerical and experimental evaluation of the relationship between porous electrode structure and effective conductivity of ions and electrons in lithium-ion batteries”, *Journal of Power Sources* **342** (2017) 476–488. DOI `10.1016/j.jpowsour.2016.12.098` [인쇄 PDF p.1].

## a — 순수 SE 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양·측정법

이 배치에 없음

## c — 항복·경도·크리프 및 환산

이 배치에 없음

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙의 한계·대안

이 배치에 없음

## f — MPM 접촉·다물체·강체 결합 및 해상도 규칙

이 배치에 없음

## g — 2D 결과의 3D 전이

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례와 시점

이 배치에 없음

## i — AM + 고체 SE 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산과 닿는 저자 명시 한계

- [j] `inoue2017_porous_electrode_structure_effective_ionic_electronic_conductivity` | “Though this structure did not show the effect of the actual fabrication process because the stress analysis was not carried out, Structure B obtained by this method showed anisotropy.” XY층 데이터를 덜어내 두께 축 160 → 80 µm인 기하를 만들었다. | 카드 §3-5·4-3 / p.10 §3.2, Fig. 6(b) | [인쇄] | 재현 대상은 방향별 수송이지 압력–변위·입자 소성·제하가 아니다.

## k — DEM 한계의 직접 인용

이 배치에 없음. Inoue · Kawase (2017, *Journal of Power Sources*)는 DEM을 사용하지 않았다. p.2의 *primary particle packing* 과대평가 문장은 균질화 수송에 관한 것으로, 독립 점접촉 법칙의 한계 근거가 아니다.

## l — 소성변형을 넣기 어려운 이유·실제 우회

- [l] `inoue2017_porous_electrode_structure_effective_ionic_electronic_conductivity` — Gen Inoue · Motoaki Kawase (2017, *Journal of Power Sources*) | 소성변형 계산의 난점 자체는 설명하지 않는다. 공정 전체를 풀지 않고 “After obtaining the porous structure, Structure B was compressed virtually by thinning out x-y layer data.” | 카드 §4-2·4-3 / p.10 §3.2, Fig. 6 | [인쇄] | 소성의 수치 해법·맞춘 소성값·계산 시간 없음. 양극의 \(n=3.8\)은 별개의 **수송** 피팅값.

## m — 바로 받아들일 방법·관측량·함정

- [m] `inoue2017_porous_electrode_structure_effective_ionic_electronic_conductivity` | **단계 0**: 영상 공극 복셀 분율과 독립 부피법을 따로 등록. 같은 양극/음극에서 영상 0.290/0.262, He 치환 0.349/0.337로 갈린다. | 카드 §3-1·6 / p.3 §2.1, Fig. 1 | [인쇄] | 500 nm 미만 공간이 수송을 지배하지 않는다는 것은 가정; 순수 SE 압밀 실험과 재료·분모가 다르다.
- [m] `inoue2017_porous_electrode_structure_effective_ionic_electronic_conductivity` | **단계 7**: 같은 3D 구조에 같은 상 마스크를 놓고 시작·끝 면만 바꿔 XY/Z를 따로 기록. 흑연 원재구성 약 0.048/0.019(로그 decade 사이, 약 ±10%). | 카드 §3-5·4-1 / p.4 §2.2, p.11 Fig. 8 | [인쇄: 방법]·[판독: 점] | 액상 기공의 방향차다. 고체 SE 접촉저항이나 자체 음극 EIS 값이 아니다.
- [m] `inoue2017_porous_electrode_structure_effective_ionic_electronic_conductivity` | **단계 7 · 흐름 밖: 피복과 수송**: 골격·상분율을 고정하고 피복 위치를 바꾸는 대조군을 둔다. 작은 목 우선 부착 C는 A/B/D보다 전도가 낮아, 큰 기공 피크만으로는 연결성을 판정하지 못한다. | 카드 §3-3·3-4 / p.7–10 Fig. 3–5, 식 (13) | [인쇄] | 이온을 막는 CB–PVdF와 이온을 전도하는 고체 SE의 역할을 바꾸어 정의해야 한다.
- [m] `inoue2017_porous_electrode_structure_effective_ionic_electronic_conductivity` | **흐름 밖: 저항 대조**: 이온은 대칭 셀의 직렬저항 제거와 45° 폭 정의를, 전자는 두께별 \(R=L/(S\sigma)+R_{\rm cont}\)의 영두께 절편 제거를 각각 보고한다. | 카드 §3-2·4-1·11 / p.5–6 식 (10)–(12), Fig. 2 | [인쇄] | 이 편의 \(R_{\rm ion}/3\) 그림과 본문 \(R_{\rm ion}\) 숫자가 충돌하므로 폭의 절대값을 그대로 전용하지 않는다.

## n — 원문 참고문헌 중 a–m에 직접 쓸 후보

- [n] N. Ogihara, S. Kawauchi, C. Okuda, Y. Itou, Y. Takeuchi, Y. Ukyo, Theoretical and experimental analysis of porous electrodes for lithium-ion batteries by electrochemical impedance spectroscopy using a symmetric cell, J. Electrochem. Soc. 159 (7) (2012) A1034–A1039. | m: 대칭 셀의 45° 구간 폭·SOC·전극 한 장 기준을 원전에서 확인. 카드 §4-1·11, ref [31]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] G. Inoue, T. Yoshimoto, Y. Matsukuma, M. Minemoto, Development of simulated gas diffusion layer of polymer electrolyte fuel cells and evaluation of its structure, J. Power Sources 175 (1) (2008) 145–158. | m: 시작·끝 평면을 고정하는 방향별 RW의 세부 정의. 카드 §4-1, ref [29]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] G. Inoue, M. Kawase, Effect of porous structure of catalyst layer on effective oxygen diffusion coefficient in polymer electrolyte fuel cell, J. Power Sources 327 (2016) 1–10. | m: 곡률 부착 모형·미시 항 4승의 출발 근거. 카드 §3-4·4-2, ref [37]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] T. DuBeshter, P.K. Sinha, A. Sakars, G.W. Fly, J. Jorne, Measurement of tortuosity and porosity of porous battery electrodes, J. Electrochem. Soc. 161 (4) (2014) A599–A605. | m: 가스 확산점의 측정 방향·공극률과 굴곡도 환산 확인. 카드 §3-5, ref [38]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] D.W. Chung, M. Ebner, D.R. Ely, V. Wood, R.E. García, Validity of the Bruggeman relation for porous electrodes, Model. Simul. Mater. Sci. Eng. 21 (2013) 074009. | m: 구형 충전 기준식의 적용 범위와 구조 의존성. 카드 §3-1·12, ref [27]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **후보·이웃 서지:** 제공된 저자 성·권·쪽은 원문과 일치. 후보에 없던 제목·DOI를 첫 쪽에서 보완했고, queue의 단독 Author 필드와 달리 실제 저자는 Gen Inoue·Motoaki Kawase 두 명이다. 후속 카드의 수치 오인용은 제공된 행에서 확인되지 않는다. 후속 동일 교신·동저자 동년 카드·중복은 정본 확인 못 함 (API). → 메인 세션: 중복 카드 없음 (papers/ 목록 · DOI · ‘Kawase’ 검색) · 인용 카드 = otani2023 [14] (L262 = 참고문헌 행 · 수치 인용 없음) · kaiser2018 [11] · hlushkou2018 [18] [메인 세션 대조 2026-11-30].
- **원문 내부 불일치 — EIS:** p.5의 \(R_{\rm ion}\approx1.5\) Ω 대 Fig. 2(b)의 \(R_{\rm ion}/3\) 폭 약 \(1.4\pm0.1\) Ω. 그림 정의면 \(R_{\rm ion}\approx4.2\pm0.3\) Ω [카드 산술]. Fig. 2(d) 평탄점 약 2.2–2.5 S/cm [판독] 대 p.5 입력 3.23 S/cm [인쇄].
- **원문 내부 불일치 — 구조·식:** Fig. 3(b) 입도 피크 약 14±1 µm [판독] 대 p.8의 16 µm [인쇄]; B의 응집체 크기 분포 설명과 1 µm 단분산 입자 충전 사이의 대응 불명. p.9의 “Without the active material” 서술과 달리 식 (13)이 \(\varepsilon^{1.5}\)로 줄어드는 조건은 \(\phi^{sub}=0\)이다 [카드 산술].
- **원문 내부 불일치 — 음극:** Fig. 7 캡션과 달리 자체 음극 대칭 셀 측정 없음(p.10 §3.2, Fig. 8 범례). p.11의 Z 방향 \(\gamma=2.8\) 대 Fig. 8 최하선의 \((0.1,0.001)\) 부근 좌표는 \(\gamma\simeq3\)에 해당 [판독·카드 산술].
- **비교 기준 주의:** 자체 양극 실험점의 가로 좌표 약 0.29는 He 기공률 0.349와 다르다. p.6의 부상 굴곡도 “약 여덟 배”도 Fig. 2(e) 막대비 \(0.065/0.011\simeq5.9\)와 정밀 일치하지 않는다. 카드 §11에 관측·저자 요약을 따로 보존했다.
- **독립 대조 반영 [2026-11-29 · 메인 세션 확인 2026-11-30]:** 카드에 이미 들어간 정정 — 틀린 값 3 (§3-2 Fig. 2(a) 초록 끝 (25.3, −3.6) → (25.3, −3.1) Ω · §3-3 Fig. 4(b) B 계열 ‘3 µm 부근 거의 0’ → ‘2.0 µm·0.11 → 2.4 µm부터 거의 0’ · 끝 보고 줄 수) · 빠진 판독점 2 (Fig. 2(d) (0.25, 0.49) · Fig. 7 흑연 ε ≈0.59 의 Z 0.22) · 저자 뜻 1 (§3-5 [38] = 같은 판에 평행한 가스 채널 장치 → 면내 특성) · 두께 77 · 40 µm 확인 (낡은 [미확인] 해소 · §13 해소된 두 줄 지움) · 기호 \(R_{\rm e}\) · γ 글리프 · τ 규약 대조 (원문 τ = tortuosity factor = 우리 tau2 · σ^R = f) · Fig. 8 최하 파란선 = ε^3.0 · 원문 내부 불일치 보탬 2 (Kehrwald 점선이 식 (15) 범위 0.13–0.20 밖 ε 0.18–0.29 에 그려짐 · 참고 [39] 권 327 오식) — 근거 = 원 래스터 픽셀 · 쪽 렌더.
- **🔗 [메인 세션 연결 2026-11-30]:** `thorat2009_quantifying_tortuosity_porous_liion` (ref [39]) · `kaiser2018_ion_transport_limitations_assb_sulfide_electrodes` (이 논문을 [11] 로 인용 · 그 표의 Inoue 행 ε 0.28 · τ 3.1 · 4.7 = 원문 본문 글에 없는 Kaiser 쪽 값) · `hlushkou2018_void_space_ion_transport_assb_cathode` ([18] 로 인용) · otani2023 은 API 가 이미 연결 · 역링크 = otani2023 [14] · hlushkou2018 [18] · kaiser2018 [11] (각 한 줄).
