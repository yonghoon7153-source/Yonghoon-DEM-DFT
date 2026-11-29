# batch 189 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-124)

대상: `adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model` — STEP4 반응분포 / 계획상 단계 7.  
서지: Andre Adam, Chanho Kim, Yuanshun Li, Yuxuan Zhang, Jean-Christophe Bilheux, Xianglin Li, Lei Cheng, Hassina Bilheux and Guang Yang, “Operando neutron radiography validates a parameter-free transport–kinetics model for thick solid-state battery cathodes”, *Materials Horizons*, 2026, **13**, 6380–6385, DOI `10.1039/D6MH00464D`. 본문 PDF p.2–7이 인쇄 6380–6385에 해당.

## a — 순수 SE의 압력별 기공

이 배치에 없음.

## b — 탈압 뒤 되돌아옴과 측정법

이 배치에 없음.

## c — 항복·경도·크리프

이 배치에 없음.

## d — 복합 압밀 중 단단한 입자의 하중 몫·재밍

이 배치에 없음.

## e — 큰 변형에서 점접촉 법칙의 범위와 대안

이 배치에 없음.

## f — MPM 접촉·다물체·강체 결합과 해상도

이 배치에 없음.

## g — 2D를 3D로 옮길 때의 경고

- [g] `adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model` | 2D의 작은 AM 섬은 뒤쪽 큰 입자의 잘린 끝이거나 영상 잡음일 수 있다. `<20 voxels` 필터 후 연결영역 63→2. 이를 3D의 입자 수나 입자 간 연결성으로 해석하면 안 된다. | 카드 §3-4·§4-2·§4-3 / SI p.8–9 §4.3, Fig. S3; SI p.14 “This is an inherent limitation of the 2D approach.” | [인쇄]·[카드 판정] | 3D로의 변환식·단층 재구성 검증 없음.

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음.

## i — 복합 양극의 압력별 기공

이 배치에 없음.

## j — 가압·탈압 계산과 닿는 한계

- [j] `adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model` | 스택은 470 MPa 3 min 제조 후 30 MPa 유지 운전. 한 사이클 동안 큰 변형이 없다고 가정하고 τ를 상수로 둔다. 이미 형성된 접촉을 수송에 사용하지, 압력 변화로 접촉이 생기거나 사라지는 일을 예측하지 않는다. | 카드 §4-1·§4-3 / SI p.2 §1.3, p.10 §4.4 | [인쇄]·[카드 판정] | 제조압→운전압을 탈압 변위나 잔류 기공 데이터로 쓸 수 없음.

## k — DEM 한계의 직접 인용 근거

이 배치에 없음. Adam et al. (2026, *Materials Horizons*)은 DEM을 쓰지 않는다. p.3의 “non-ideal geometry rather than idealized spherical-particle packings”는 영상 기하의 선택 이유이며, 점접촉 DEM의 유효 변형률·밀도 범위에 대한 진술이 아니다.

## l — 입자 소성변형이 어려운 이유·우회·비용

이 배치에 없음. Adam et al. (2026, *Materials Horizons*)의 계산 절약은 빠른 SE 농도장의 생략과 CUDA 확산 풀이(SI p.8, 10)에서 온다. 소성 유동의 근사법이나 가압·탈압 계산 비용의 출처로 인용할 수 없다.

## m — 받아들일 통찰

- [m] `adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model` | **단계 7 · τ 규약을 식으로 먼저 기록:** 각 통로상의 `D_eff=εD/τ` (이 논문 τ = D·ε/D_eff · SI p.10 식 (S14) = 우리 tau2 자리 · 제곱근 아님). AM 전자 1.436, SE 이온 1.380은 수송 인자이지 σ 또는 직접 잰 경로 길이비가 아니다. | 카드 §3-1 / SI p.9–11 식 (S13), (S14), Fig. S4, Table S1 | [인쇄] | 임의 상수 D를 둔 2D 단면 정상 풀이. 3D·다른 조성 절대값으로 전이 금지.
- [m] `adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model` | **단계 7 · 활성면 수와 이용률을 분리:** 면적만/거리 가중/계면 Li 가용량 추가 순서로 깊이별 등고선을 비교한다. 평균 고갈이 비슷한 면적 기준선도 중앙 우선 분포를 놓친다. | 카드 §3-1·§3-4·§9 / SI p.12–14 Fig. S5, Fig. S6 | [인쇄]·[카드 판정] | 가중식은 기전 가설. 전위장이나 두 저항의 직접 측정 아님.
- [m] `adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model` | **결과 전 대조 항목 · 실험 연산자를 재현:** pristine 정합·원통 광로 보정·가로 평균 뒤 집전체 기준 깊이와 시간에서 비교. 충전과 방전을 나눠 등고선 폭·평균 고갈·말기 잔류를 보고한다. | 카드 §3-3·§6 / p.4–5 Fig. 1, Fig. 3, Fig. 4; SI p.3–4 식 (S1)–(S5), p.11 Table S1 | [인쇄] | 약 25 µm/302.5 s의 관측과 270 nm/pixel 계산을 같은 공간해상도로 보지 않는다.
- [m] `adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model` | **흐름 밖: 반응분포 검증 · 적합과 외삽을 분리:** `Dtrace`, `cmax`는 GITT와 중성자 평균 농도로 적합; 사이클 종료 시각은 외부 입력. C/25는 별도 `cmax` 조정. 실측/계산 짝과 계산 전용 그림을 구분해 표시한다. | 카드 §3-2·§9·§11 / p.5–6 식 (5), Fig. 3–5; SI p.5–6 Fig. S2, p.11 Table S2–S3, p.16 §5.4 | [인쇄] | ‘사이클 곡선에 맞춘 계수 없음’은 ‘맞춘 입력이 전혀 없음’이 아님.

## n — 추가로 원문을 볼 논문 후보

- [n] R. Bradbury, G. F. Dewald, M. A. Kraft, T. Arlt, N. Kardjilov, J. Janek, I. Manke, W. G. Zeier and S. Ohno, *Adv. Energy Mater.*, 2023, **13**(17), 2203426. | m · 느린 이온 수송과 반응 전선을 구별한 중성자 관측법(§12, ref. 6) | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] N. Sharma, L. S. De Vasconcelos, S. Hassan and K. Zhao, *Nano Lett.*, 2022, **22**, 5883–5890. | m · 비동기→동기 전이를 판별한 관측량과 적용 범위(§12, ref. 21) | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **가리킨 카드 해석:** 후보 표의 `kim2026_operando_neutron_thick_nmc811_interior_hotspot` L27·L163·L281에 연결할 때 ‘저항 균형’을 **τ로 가중한 두 거리의 균형**으로 한정할 것. Adam 본문·SI에는 σion·σe 측정값이나 두 전기저항의 동등성 검증이 없다. Kim 카드의 정확한 2차 인용 문장은 미제공이므로 어느 줄이 오인용인지 확정하지 않는다.
- **원문 내부 불일치 — 평균 고갈:** 본문 p.5는 모델 51.2%, 실험 53.2%로 모델이 `51.2−53.2=−2.0%p` 낮다. SI p.14는 모델이 “2% larger”라고 쓴다.
- **원문 내부 불일치 — rate·시각:** Fig. S7/S8 캡션은 C/5이나 축 약 13/22 h는 Table S2의 C/10 `46885/3600=13.02 h`, `78950/3600=21.93 h`와 맞는다. C/5는 약 3.53/5.97 h. Fig. 1e/f 전압 정점 약 9.2/2.8 h도 해당 지도 종료 시각과 다르다.
- **원문 내부 불일치 — 오차 부호·지표:** 식 (S19)는 고갈이 음수일 때 양의 RE = 모델의 고갈 과소/잔류 Li 과대이나 SI p.15의 잔류 Li 설명은 반대다. Fig. S8의 부호 있는 평균오차와 SI p.16의 방전 말 약 16% MAE는 다른 통계다.
- **원문 내부 불일치 — 입력·보존:** Table S1의 `c₀`, `cmax`로 식 (5)의 초기 `D′≈1.65×10⁻¹³ m² s⁻¹`이고 SI p.8은 최대 10⁻¹⁴ 차수라 설명한다. 식 (S15)와 (S16)의 면적 분모가 다르며 계수 2만으로 총량 보존이 따르지 않는다(동일 τ·균일 깊이의 예에서 `∫₀¹8u(1−u)du=4/3`). 코드에서 보정하는지는 미확인.
- **원문 내부 불일치 — 표지:** Fig. S5/S6 색 막대의 분율 눈금과 `%` 표기, p.5의 존재하지 않는 Fig. 3d, SI의 GITT·Sand 그림 번호 참조에 유의. Fig. 5 자체는 실제 본문 p.6에 있어 추출기 경고는 해소된다.
- **서지·미완 대조:** 후보 표의 권·쪽·DOI 공백을 *Mater. Horiz.* **13**, 6380–6385 (2026), `10.1039/D6MH00464D`로 채운다. 공개 코드 URL은 원문과 일치하나 `e9db599` 소스·입력 내용은 미제공이므로 구현 동등성·기본값은 확인하지 못했다.
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** Stavola 2023 = 정본에 카드 있음 (`stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity`) · Ji 2025 = 정본에 카드 있음 (`ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode`) · Cooper 2016 = 정본에 카드 있음 (`taufactor_tortuosity_factor_tomography_tool`) → 🔗 연결 · n 에서 뺌.
- **카드 판독 정정 [메인 세션 대조 2026-11-30]:** (1) §3 Fig. S2a 펄스 전압 ‘20 h 부근 약 3.7 V, 80 h 부근 약 3.9 V’ → ‘약 3.6 V · 약 3.85 V’ (500 dpi 렌더에서 4.0 / 3.5 V 눈금으로 보간 — 18–23 h 정점 ≈3.59 V · 78–82 h ≈3.81–3.85 V). (2) §6-2 광로: SI p.4 인쇄는 `x = 1/2πr` 이지 `πr/2` 가 아니다 — 인쇄 꼴을 옮기고 `(1/2)πr ≈ 3.14 mm` 를 길이 차원이 맞는 유일한 읽기 [카드 산술] 로 바꿈. (3) ref. 18 귀속: C. Kim et al. *Energy Storage Mater.* 2026, 86, 105009 = 같은 그룹 부동태화 논문 (kim2026 카드의 참고 [9]) — 후보 표의 Kim 관측 논문 (*Mater. Today* 99, 103484) 이 아니고 그 논문은 이 논문 목록에 없다 (p.4 의 refs 17, 18 = SE 수송 속도 근거). (4) 오기 ‘기공·力學’ → ‘기공·역학’.
- **τ 명명 [메인 세션 대조 2026-11-30]:** 카드의 자작 기호 `τ_transport` 를 원문 τ (SI p.10 식 (S14) `τ = D·ε/D_eff` · τ ≥ 1) 와 Table S1 기호 `τLi⁺|SSE` · `τe⁻|AM` 로 바꾸고 우리 tau2 (tortuosity factor · 제곱근 아님) 자리임을 적음. 저자가 이 τ 를 ‘geometric parameters’ 라 부르고 `τ·d` 거리 승수로 쓰는 점 (식 (S17)) 은 한정 그대로.
- **새 원문 내부 불일치 [메인 세션 대조 2026-11-30]:** Fig. S9 ‘Observed’ 의 5 · 10 A m⁻² 점 = Table S2 충전 시간 (46885 · 12705 s), 2 A m⁻² 점 ≈ Table S3 의 **외삽** C/25 충전 시간 117370 s, 6 A m⁻² 점 (≈1.4×10⁴ s) ≠ Table S3 C/8.3 22082.5 s — ‘experimentally observed’ 네 점이 모두 측정값인지 미확인. 카드 §11 새 행.
- **메인 세션 대조 [메인 세션 대조 2026-11-30]:** 본문 p.1–6 · SI p.1–17 렌더로 약 40 값 — Table S1–S3 · 식 (S13)–(S14) · (S17) · (S19) · Fig. 3a/b 판독 (10.4 · 14.5 h 고갈 등고선) · Fig. S2a · Fig. S9 · 51.2 / 53.2 % · 470 / 30 MPa · 참고문헌 5 · 6 · 13 · 14 · 16–18 · 21 — 틀린 값 4 (위). 공개 저장소는 읽지도 돌리지도 않음 (코드 대조 보류 그대로).
- **🔗 [메인 세션 연결 2026-11-30]:** `stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity` (ref. 5) · `ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode` (ref. 13) · `taufactor_tortuosity_factor_tomography_tool` (ref. 14) · `wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode` (다른 후보 기전) · 역링크 = `kim2026_operando_neutron_thick_nmc811_interior_hotspot` ([26] · [23] 한 줄).
