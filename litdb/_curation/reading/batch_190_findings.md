# batch 190 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-125)

대상: `wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode` · 흐름 밖: STEP4 저전류 반응분포 해석 / 단계 7 수송 후처리.  
서지: Fan Wang and Ming Tang, *Thermodynamic Origin of Reaction Non-Uniformity in Battery Porous Electrodes and Its Mitigation*, *Journal of The Electrochemical Society* **167** (2020) 120543. DOI `10.1149/1945-7111/abb383` [인쇄 PDF p.1–2]. Li 금속 반쪽전지 P2D·두 구역 회로; 압밀 연구 아님.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 되돌아옴과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 일축 환산

이 배치에 없음

## d — 단단한 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형의 점접촉 한계·대안과 보정값 수

이 배치에 없음

## f — MPM 접촉·다물체·강체 결합·해상도

이 배치에 없음

## g — 2D 결과의 3D 전이

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘기는 시점과 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산에 닿는 저자 명시 한계

이 배치에 없음

## k — DEM의 한계를 직접 말한 근거

이 배치에 없음

## l — 입자 소성변형이 어려운 이유와 우회

이 배치에 없음

## m — 받아들일 통찰

- [m] `wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode` | **흐름 밖: STEP4.** 같은 전극·전류에서 OCV 기울기만 바꾼 대조를 둔다. \(\Delta U_{\rm eq}=0.001,0.01,1\) V에 좁은 전선·유한 폭·거의 균일한 분포가 각각 나온다. 균일 초기 SOC에서는 식 16으로 최초 우세면, 식 19로 폭을 따로 예상한다. | 카드 §0–4 · p.4–6 Fig. 2–3, 식 4·16·19 | [인쇄] | NMC811 저전류 집전체 시작을 OCV 단독으로 설명한 실험이 아니다.
- [m] `wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode` | **단계 7·결과 전 대조 항목.** 집전체를 \(\tilde X=0\)으로 정하고 순간 전류 피크 궤적과 누적 농도 단면을 별도로 기록한다. DoD = 0.5의 단일 최대 ≈0.52와 정합 후 두 최대 ≈0.16/0.74(각 ±0.02)는 같은 “중앙 핫스폿”이 아니다. | 카드 §3-2·6 · p.4 Fig. 1d,e, p.9 Fig. 5a,b,d | [인쇄: 조건·좌표] [판독: \(\tilde X\) 주눈금 0.2] | 평탄한 가상 재료·액체 전해질 방전. 한 시점의 농도 최대를 전류 최대라고 할 수 없다.
- [m] `wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode` | **흐름 밖: 깊이별 반응 폭의 정의.** SOC = 0.5, \(\tilde c_S=0.5\) 단일 전선에서 \(W_{\rm RZ}=d\tilde X/d\tilde c_S\)로 접선 폭을 정한다. 두 전선이면 통과점이 둘이므로 피크 수·위치도 보고한다. | 카드 §3-1·6 · p.4–5 Fig. 2c,e, p.8–9 Fig. 5a,b | [인쇄: 폭 정의] [카드 적용: 두 전선 처리] | 폭과 전극 내 피크 위치는 다른 지표. 평탄한 단면에서는 역기울기가 발산할 수 있다.
- [m] `wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode` | **흐름 밖: 균일화 설계의 검증.** 전도도 정합·구배와 느린 계면 반응을 비교할 때 공통 DoD의 면적당 에너지 손실도 함께 본다. 1 C 모델에서 전압 저하는 전도도 조절 약 0.02 V 대 \(k_0\) 저하 약 0.1 V. | 카드 §3-3·6·9 · p.9–10 Fig. 6–7 | [인쇄] | 손실 곡선 각각의 끝 DoD가 다르다. 전지를 더 오래 방전한 누적 손실과 같은 DoD에서의 손실을 섞지 않는다.

## n — 추가로 원문을 볼 후보

- [n] J. S. Newman and C. W. Tobias, J. Electrochem. Soc., 109, 1183 (1962). | m · 상수 OCV·균일 염 농도에서 시작면과 전류 분포를 가르는 기존 기준. 카드 §4-3, 원문 p.3 식 2–3·p.12 ref. 6. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] F. Wang and M. Tang, Cell Reports Physical Science (2020). **서지 일부만** | m · UR/MZR의 염 침투 길이와 용량 양 극한의 원 유도. 카드 §6·12, 원문 p.7–8 Table I·p.12 ref. 7. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] J. W. Palko, A. Hemmatifar, and J. G. Santiago, J. Power Sources, 397, 252 (2018). | m · EDLC의 고갈 분포와 가변 전자저항 설계가 배터리의 식 24와 어느 조건에서 대응하는지 확인. 카드 §4-3·12, 원문 p.8·p.12 ref. 20. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] Y. Y. Zhang et al., Angew Chem Int Edit, 56, 14847 (2017). | m · TiO₂(B)/RGO 층별 전도도 설계의 실험 대조. 카드 §12, 원문 p.9·p.12 ref. 24. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **서지·가리킨 카드:** queue의 PDF Author에는 Fan Wang만 있으나 표지 인용 줄·논문 첫 쪽에는 Fan Wang **and Ming Tang**. 원문 DOI `10.1149/1945-7111/abb383`, 120543은 논문 번호다. Kim 카드 L224·L280의 전문이 없어 2차 인용의 일치 여부는 확정하지 않는다. 같은 저자·연도의 ref. 7은 이 JES 논문과 별개이며 완전 서지는 원문 목록에 없다. 정본 확인 못 함 (API). → 메인 세션: 중복 카드 없음 (papers/ 목록 · DOI · 제목 검색 — 인용 카드 kim2026 만 · 다른 `wang2020*` 둘은 다른 논문). kim2026 L280 = 참고 [23] 행 (‘저전류 반응 분포를 OCV 열역학으로 — §7-2 (iii) 후보 기전’) — 서지 일치 · 2차 수치 없음 [메인 세션 대조 2026-11-30].
- **원문 내부 불일치 — 정의·단위:** 식 4를 미분하면 \(f_{\rm Li}=0.5\)에서 \(dU_{\rm eq}/df_{\rm Li}=-\Delta U_{\rm eq}\)인데 바로 아래에는 양의 기울기처럼 정의 [카드 산술 p.4]. 식 1의 \(j_{\rm in}\)과 \(i_0\)는 p.2 기호표에서 각각 몰 플럭스와 전류밀도여서 \(F\) 환산 없이 단위가 맞지 않는다(p.12 식 A·7–8 대조). 저항도 \(L_R/\sigma_{\rm eff}\)의 단위는 Ω m²인데 기호표에는 Ω m⁻² [카드 산술 p.2, 5].
- **원문 내부 불일치 — 그림 참조·조건:** Fig. 1 캡션의 농도 패널은 축 기준 b,e, 모식도는 c,f다. Fig. 6 캡션 첫 문장 1 C와 a,b 설명 0.5 C가 충돌하고, 비교 대상으로 지목한 Fig. 3b는 전극 단면이 아닌 회로도 [인쇄 p.3–4, 6, 9–10].
- **원문 내부 불일치 — 요약값:** Fig. 7a의 기준/정합/구배 종점 DoD ≈0.75/0.99/0.87(±0.01). 기준 대비 각각 \(0.99/0.75-1\approx32\%\), \(0.87/0.75-1\approx16\%\)로, 본문 “30% more capacity”를 두 설계에 일괄 적용하면 안 된다 [판독·카드 산술 p.10]. p.8은 재척도 용량이 항상 0–1이라 쓰지만 Fig. 4c,d의 일부 점은 두 경계를 조금 벗어난다 [판독 p.7, 카드 §3-2·11].
- **새 원문 내부 불일치 [메인 세션 대조 2026-11-30]:** p.3 서론의 λ 는 길이를 \(L_{eq}\) 로 인쇄 (\(\lambda=2\Delta U_{eq}\lvert IL_{eq}(\kappa_{\rm eff}^{-1}-\sigma_{\rm eff}^{-1})\rvert^{-1}\)) 하나 식 19 (p.6) · 결론 (p.10) 은 \(L_{\rm cat}\). 카드 §11 새 행.
- **τ 명명 [메인 세션 대조 2026-11-30]:** Table A·I (p.11) 의 ‘Tortuosity τ = ε^−0.5’ 는 식 A·1–A·2 에 \(\epsilon_p/\tau_p\) 로 들어간다 (기본 \(\tau_{\rm cat}=2\) · p.7 Fig. 4 캡션) → 유효계수 \(\epsilon^{1.5}\) · 우리 tau2 (tortuosity factor) 자리 · 제곱근 아님. 카드 §3 · §7 에 적음.
- **메인 세션 대조 [메인 세션 대조 2026-11-30]:** p.1–12 쪽 렌더 (수식은 글 층이 깨져 렌더로 읽음) 로 약 45 값 — 식 4 · 16 · 19 · Table A·I · Fig. 1–7 판독 (Fig. 7a 종점 0.75 / 0.99 / 0.87 포함) · COMSOL 5.3a · 참고문헌 6 · 7 · 20 · 24 — 틀린 값 0. 오기 ‘工程 제안’ → ‘공정 제안’.
- **🔗 [메인 세션 연결 2026-11-30]:** `adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model` (같은 Kim 관측의 다른 후보 기전) · `ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode` · `stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity` · 역링크 = `kim2026_operando_neutron_thick_nmc811_interior_hotspot` ([23] · [26] 한 줄).
