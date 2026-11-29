<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode`
본 카드 (꼴) = chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md [E]. 본문 PDF p.1–12 = 논문 안 쪽 1–12; 7667은 시작 쪽이 아니라 논문 번호. SI p.1–20은 별도 PDF의 순번.
[인쇄] = 본문·SI 글, 표, 캡션, 그림 안 글자. [판독] = 첨부 크롭의 눈금 사이를 눈으로 보간한 근삿값(정밀 디지타이즈 아님). [판독 · 쪽 그림 (크롭 아님)] = SI 쪽 그림에서만 읽음. [카드 산술] = 식을 보인 환산. [카드 판정/제안] = 관측과 구분한 해석/검증안. [미확인] = 받은 본문+SI에 명시되지 않음. 미전송 자료/정본은 별도로 'API 미대조'라 함. 표 안 값은 해당 행 또는 표 앞에 지정한 표지·위치·단위를 공유한다.
첨부로 직접 본 크롭(16): fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_S1.png, fig_S2.png, fig_S3.png, fig_S4.png, fig_S5.png, fig_S7.png, fig_S8.png, fig_S11.png, fig_S19.png, fig_S20.png, fig_S21.png.
미첨부 크롭(18): fig_S6.png, fig_S9.png, fig_S10.png, fig_S12.png, fig_S13.png, fig_S14.png, fig_S15.png, fig_S16.png, fig_S17.png, fig_S18.png, fig_S22.png, fig_S23.png, fig_S24.png, fig_S25.png은 SI 해당 쪽의 글·쪽 그림; tab_S1.png, tab_S2.png은 SI p.18–20 표 글 층. vid_S1_t16s.png, vid_S1_t35s.png은 영상도 정지 화면도 미전송: 본문 p.2–4의 Movie 1 설명과 [F] 실행기 기록만 구분해 사용.
손 크롭 = [F]에 영상 대표 프레임 두 장 기록, 이 호출에서 자른 것·다시 자른 것 없음. 작성 모델은 Source Data xlsx·README·mph를 읽지 않았다. [원자료 판독] = 메인 세션이 Source Data xlsx 25개·README를 `python3 -I`·openpyxl(read_only)로 읽은 셀 값; [카드 추론] = 원자료 값이 같다는 데서 끌어낸 추론(원문 진술 아님); COMSOL mph는 받지 않았다 [메인 세션 대조 2026-11-30]. -->
# 후막 NMC811은 충전 때 전해질막 쪽부터 탈리튬화된다 — 평균 CAM 함량이 같아도 큰 Li⁺ 플럭스가 지나는 막 쪽에 catholyte를 더 둔 정방향 3층은 균일층보다, 균일층은 역방향보다 고율 용량이 크다 · operando 전선은 실측, 경사층의 반응 균질화는 전기화학·P2D로 뒷받침한 해석 — Tongtai Ji et al. (Nature Communications, 2025)

> slug `ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode` · DOI `10.1038/s41467-025-62518-y` · type `실험 (operando 중성자 투과 영상·동위원소 대비·EIS·율속·dQ/dV) + Newman P2D 전극 수송 모델; 입자 압밀 계산 아님` · PDF `c52c2ff7-105._Operando_neutron_imaging-guided_gradient_design_of_Li-ion_solid_conductor_for_high-mass-loading_cathodes.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Operando neutron imaging-guided gradient design of Li-ion solid conductor for high-mass-loading cathodes
> **저자 · 소속**: Tongtai Ji¹, Yuxuan Zhang², James Torres², Aleksandar S. Mijailovic³, Ya Tang⁴˒⁵, Xianhui Zhao⁴, Jean-Christophe Bilheux², Jiwei Wang¹, Brian W. Sheldon³, Oluwafemi Oyedeji⁴ & Hongli Zhu¹ · ¹Department of Mechanical and Industrial Engineering, Northeastern University, Boston, MA, USA; ²Neutron Scattering Division, Oak Ridge National Laboratory, Oak Ridge, TN, USA; ³School of Engineering, Brown University, Providence, RI, USA; ⁴Oak Ridge National Laboratory, Oak Ridge, TN, USA; ⁵Thayer School of Engineering, Dartmouth College, Hanover, NH, USA · 교신 h.zhu@neu.edu · *Nature Communications* **16**, 7667 (2025), 논문 내 pp.1–12 · DOI 10.1038/s41467-025-62518-y [인쇄 p.1·머리글]
> **이웃 카드 (링크만)**: [`gandla2026_layered_cathode_degradation_diagnostics_review`](gandla2026_layered_cathode_degradation_diagnostics_review.md)
> **절대값 전이**: 안 된다 — 압분한 황화물 복합 양극의 **가압 운전 중** 반응 순서와 설계 간 순위는 견줄 수 있지만, 투과율은 기공률이 아니고, P2D의 기공률·굴곡도는 순수 SE의 잔류 기공률·접촉 물성이 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**한 문장:** 압밀 뒤 어떤 구조가 이온을 잘 보내는지 묻는다면, 평균 SE 함량만 비교하지 말고 **같은 층들을 뒤집은 전극**을 대조군으로 놓고, 막에서 집전체까지의 반응 순서와 동일 면전류에서의 이용률을 함께 보라는 실험 근거다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 후막에서 어디가 먼저 반응하나? | 균일 조성 NMC811 복합층 약 180 µm에서, 충전 약 3 h·약 0.4 mAh/cm²에 SE막 가까운 쪽의 투과 증가가 보이고 집전체 쪽은 뒤따른다. 약 16 h에 전층이 변한다. 방전 초기의 재리튬화도 막 쪽이 먼저다. | [인쇄] pp.4–5, Fig. 2d; Fig. S5, Fig. S7 |
| 왜 막 쪽에 SE가 더 필요한가? | 집전체는 이온을 받지 않는다. 막 쪽 단면은 그 뒤에 있는 CAM들의 Faradaic 반응에 필요한 이온 전류까지 운반한다. **플럭스의 깊이 분포**와 **SE 자체의 Li 염 농도 구배**는 다른 양이다. | [인쇄·저자 해석] pp.6–7, Fig. 3g,h, 식 (1) |
| 경사 방향만 바꿔도 다른가? | SE막→집전체 순 SE **33.0→23.5→14.0 wt%**; 전체 CAM **75.0 wt%**. 복합 로딩 30 mg/cm² NMC811의 2C에서 정방향은 균일층 용량의 **171%**(171% *증가*가 아님); 역방향은 거의 방전하지 못한다. | [인쇄] pp.7–8, Fig. 4; [판독] Fig. 4c |
| 고로딩에서도 작동하나? | 복합 로딩 100 mg/cm² 정방향: NMC811 **9.9 mAh/cm² @ 1.50 mA/cm²**, LCO **10.4 mAh/cm² @ 2.25 mA/cm²**. 더 올리면 수 사이클 안에 급락한다. | [인쇄] pp.8–9, Fig. 5, Fig. S20–S23 |

⛔ **직접 영상화한 것은 균일 조성 후막의 반응 우선순위**다. 정·역경사층의 3D 접촉망, 각 층의 Li⁺ 플럭스 절대값, 탈압 뒤 기공, 경사층에서의 전선 소멸을 직접 측정한 논문은 아니다. 영상 셀의 온도와 경사 성능 셀의 온도도 다르다.

## 0-1. ★ 고른 의도 대조

출처 꼬리 = 후보 N-105, `[b28 · gandla2026_layered_cathode_degradation_diagnostics_review · L420]`. 고른 문구: **“반응 분포 · 경사 설계 — ‘★★ 후막 탈리튬 전선 · SE 함량 경사 (STEP4 · graded-z · V3 확장)’ · kim2026_operando 도 ‘같은 방법’ 으로 인용”**.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| 후막 탈리튬 전선 | **채움** | [인쇄] Fig. 2a,d, pp.3–5, Fig. S2, S5: 약 33(보충 33.3) mg/cm² 복합, 75 wt% NMC811, 0.5 mA/cm², 명목 stack 50 MPa, 15–20 °C. `Tr_t/Tr_0` 증가 영역이 SE막→집전체 순으로 확장. 입자 하나의 날카로운 상경계가 아니라 투영·폭 평균한 반응대. |
| SE 함량 경사로 반응 분포를 바꿈 | **설계·성능 채움 / 공간 분포는 일부** | [인쇄] Fig. 4a–h, pp.7–8: A/B/C 조성, 균일층 및 C/B/A 역순 대조. In–Li, 60 °C, 50 MPa 운전. 용량·과전압·피크 보존은 측정, 정방향층의 국소 분포는 P2D(Fig. S17). CAM과 탄소 함량도 함께 변함. |
| STEP4 · graded-z · V3 확장 | **설계 대조로 채움** | [카드 판정] `graded-z`의 근거는 **총 CAM을 보존하고 SE막을 기준으로 층순을 바꾸는 시험**이다. 후보 표의 STEP4라는 계획 표지를 정독 지시서의 ‘단계 4 = 순수 SE 압밀 보정’ 근거로 바꾸면 **없음**. 직접 쓰일 자리는 단계 5의 출발 구조와 단계 7의 반응·수송. 진밀도 기준은 [미확인]. |
| 다른 카드의 “같은 방법” | **일부** | Ji 원문은 ORNL 중성자 투과 영상·초기 상태 나눗셈·In–⁶Li 대비임이 확인된다(pp.2–4, 9–10). 이 논문만으로 이웃 연구가 같은 동위원소·기하·조건 또는 같은 반응 위치를 얻었다고 확인할 수 없다. 정본 `gandla2026_layered_cathode_degradation_diagnostics_review` L420 = 참고문헌 50 줄(‘★★ 카드 없음 — 후막 탈리튬 전선 · SE 함량 경사 (STEP4 · graded-z · V3 확장)’)과 서지 요지 일치. 후속 카드 `kim2026_operando_neutron_thick_nmc811_interior_hotspot` L278이 Ji를 ref 20 ‘같은 방법 · 단조 기울기 + graded 촉매전해질 — 이 논문의 대립 선행’으로 인용; kim2026 원문의 방법은 이 대조에서 보지 않았다 [메인 세션 대조 2026-11-30] |

## 1. 한 줄 요약

**영상으로 병목의 방향을 찾고, 층 뒤집기로 설계의 방향을 시험했다.** 고율 성능을 설명하는 것은 최단 이온길 하나가 아니라, 반응이 있는 전극에서 **어느 깊이의 이온길이 얼마나 큰 전류를 감당하는가**이다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Tongtai Ji 외, 교신 Hongli Zhu (전원 머리 상자) | *Nature Communications* 16:7667, 2025 [인쇄 p.1] | `10.1038/s41467-025-62518-y` | Li₂SiOₓ 코팅 단결정 NMC811 또는 LiCoO₂ + Li₅.₄PS₄.₄Cl₁.₆ + graphitized carbon nanofibers; In–Li 음극(영상은 In–⁶Li) [인쇄 pp.3, 9–10] | 원통 셀 operando 방사선 투영, EIS, 전기화학 대조, Newman P2D; DEM·MPM 아님 |

[인쇄 p.1 쪽 그림] 접수 2024-05-31, 승인 2025-07-22, 온라인 2025-08-18. 첫 쪽은 권·논문 번호만 표기하며 후보 표의 `no. 1`은 첫 쪽에서 확인되지 않는다. 본문 p.10은 Source Data 제공을 명시한다. 이 카드의 그림 수치는 해당 xlsx 전사가 아니다.

## 3. 핵심 수치

### 3-1. 먼저 구분할 세 가지 분모

- **로딩**은 이 논문 그림의 **복합 양극 질량/면적**, 비용량은 **CAM 질량당**으로 읽어야 맞는다. [카드 산술, Fig. 2a·p.5] \(0.0333\ {\rm g/cm^2}\times0.75\times175\ {\rm mAh/g_{CAM}}=4.37\ {\rm mAh/cm^2}\), Fig. 2a 표기 **4.4**와 맞는다. 설계 면용량 **5.0** [인쇄 pp.1, 4]과 실측 충전량은 다르다.
- [인쇄 Fig. 3a–c] NMC811의 1C는 3/10/30 mg/cm²에서 **0.39/1.50/4.50 mA/cm²**. 가장 얇은 전극은 CAM/SE/탄소 **65/33/2 wt%**, 뒤 둘은 **75/23.5/1.5 wt%** [인쇄 pp.5, 7, 9]. 따라서 ‘같은 C-rate’는 같은 면전류도, 세 시편 모두 같은 조성도 아니다.
- [인쇄 p.8, Fig. S20, S21] 30 mg/cm² LCO의 1C는 **3.375 mA/cm²**, 100 mg/cm²의 NMC811/LCO는 **15/11.25 mA/cm²**. [카드 산술] 100 mg/cm²에서 CAM은 \(0.100\times0.75=0.075\ {\rm g/cm^2}\); LCO 10.4 mAh/cm²는 약 \(10.4/0.075=139\ {\rm mAh/g_{CAM}}\). 이 면용량을 그대로 셀 에너지밀도로 쓰지 않는다.

### 3-2. 영상의 두 전선: CAM의 반응대와 전해질막의 동위원소 전선

[인쇄 SI p.18, Table S1] 파장 **2.53 Å**의 선감쇠계수 Σ (cm⁻¹):

| 물질 | 천연 Li | ⁶Li | ⁷Li | In | 천연 Li계 SE | ⁶Li계 SE | Li₁NMC811 | Li₀.₅NMC811 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Σ | 4.6964 | 33.5047 | 0.0543 | 10.3944 | 2.4385 | 27.4019 | 2.8689 | 1.8688 |

따라서 **같은 색을 모든 층에서 같은 SOC로 읽을 수 없다.** CAM이 천연 Li를 잃으면 감쇠가 작아져 파래진다. 반면 SE 자리에 천연 Li 대신 ⁶Li가 들어가면 총 Li 농도가 늘지 않아도 감쇠가 커져 붉어진다. In–⁶Li 자체는 투과가 거의 0이라 그 층의 변화는 이 장치로 잘 보이지 않는다 [인쇄 pp.2–4]. 표의 단일 파장 Σ는 실제 다파장 빔의 화소별 농도 보정곡선이 아니다.

| 패널 · 위치 | 인쇄 조건과 관측 | 직접 읽은 변화 |
|---|---|---|
| Fig. 1a–f p.3 | [인쇄] 저로딩 도식 `<5 mg/cm², <1 mAh/cm², <20 µm`; 고로딩 `>30, >4, >100`; 초고로딩 `>100, >10, >400` (같은 단위). 실제 시편 두께표가 아님. 셀 층면에 평행하게 빔을 보내 pristine으로 나눔. | d 초기 대부분 녹색, e 만충 때 아래 양극에 어두운 파란 띠, f 방전 끝에는 위쪽 SE에 붉은 띠가 넓다. |
| Fig. 2a p.4 | [인쇄] 시간–위치 평균도 색척도 0.7–1.2, 충전/방전 전환 약 16 h, 0.5 mA/cm². 약 700 µm SE의 충전 중 벌크 신호는 거의 제자리 [p.3]. | [판독] 시간 큰눈금 4 h, 위치 200 µm, 전압 0.5 V; 오차 약 ±0.4 h/±20 µm/±0.06 V. 양극–SE 경계 약 170 µm, SE–음극 약 880 µm. 충전 중 SE 위쪽 얇은 변화대는 위치가 거의 일정, 방전 때 점선 가이드가 약 16 h·750 µm에서 26 h·370 µm 쪽으로 기운다. **점선 끝을 실제 도달거리로 정의한 것은 아니다.** 전압은 초기 약 3.0 V, 충전 말 약 3.8 V, 방전 CV 약 2.2 V, 휴지 뒤 약 2.9 V. |
| Fig. 2b,c p.4 | [인쇄] 각각 25/50/75/100% SOC·DoD에서 2D 화면. 이 색척도는 **0.61–1.28**. | [판독] b: 25%에서 약한 하부 청색→50%에서 연속 띠→75–100%에서 가장 짙음. c: 25% DoD에 하부 청색 잔류, 50%에 상당히 감소, 75–100%에 상부 적·자홍 영역 확대. 얼룩 한 점을 CAM 입자로 식별하지 못한다. |
| Fig. 2d p.4, Fig. S5 SI p.6 | [인쇄 pp.4–5] 충전만 확대한 색척도 1.00–1.20; 약 3 h, 약 0.4 mAh/cm²에서 막 쪽부터, 약 16 h·175 mAh/g에서 전층 청색. 1 h 충전 뒤 다음 약 1 h 휴지·EIS; 휴지 중 완화되나 평탄화 안 됨. | [판독] 시간 눈금 2 h, 깊이 50 µm, 약 ±0.5 h/±15 µm. Fig. S5 화살표가 가리키는 변화대가 대략 (3 h, 140 µm)→(7 h, 90 µm)→(12 h, 25 µm)로 이동. 0 µm가 집전체 쪽. 말기에 중앙이 더 짙고 경계는 연하다. 흰 선은 전압(우축), 전선이 아니다. |
| Fig. S7 SI p.7 | [인쇄] 방전 때 막 쪽부터 다시 녹색, **23 h 뒤 ⁶Li 효과**로 급히 녹색이 된다. | [판독] 2 h/50 µm 눈금, ±0.4 h/±10 µm: 흰 점선 약 (16 h, 175 µm), (20 h, 152 µm), (24 h 직전, 100 µm). 24–30 h 넓은 녹색대에서 자연 Li 재삽입량만 분리해 읽을 수 없다. |
| Fig. S8 SI p.8 (+ S9 같은 쪽) | [인쇄] 16.7 mg/cm², 75 wt% NMC811, **0.25 mA/cm²**. 같은 C-rate여도 과전압과 방전 시 SE 적색 대비가 약하다. | [판독] 시간 2 h/위치 200 µm/전압 0.5 V 눈금, ±0.4 h/±20 µm/±0.06 V. S8은 **위치 0이 위쪽**. 양극 경계 약 780 µm, 청색 최대 약 15–16 h, 23–24 h에 크게 약해짐. 충전 말 **3.80 V**(15.73–15.80 h 유지 · 최대 3.8013 V @ 15.77 h) [원자료 판독 Source Data Fig. S8] [메인 세션 대조 2026-11-30], 방전 말 약 2.2 V. [판독 · 쪽 그림 (크롭 아님)] S9는 양극 확대 때 축을 다시 뒤집으며 약 85 µm 두께(50 µm 눈금, ±10 µm); 뚜렷한 경사가 없다는 것이 해상도 이하 경사의 부재를 증명하진 않는다. |

**관측과 해석:** 영상이 직접 보여 주는 양은 시간·위치별 **투과 변화**다. 막 쪽부터 CAM이 반응하고 전자보다 이온 수송이 이 시편의 주병목이라는 것은 대비의 부호, 전자 도전재, 전기화학 대조를 합친 해석이다. 충전 시 막을 향해 나가는 **Li⁺의 진행 방향**과 막에서 집전체 쪽으로 넓어지는 **CAM 탈리튬 반응대의 진행 방향**은 반대다.

### 3-3. 장치 대조와 EIS — 충전 시간을 경과 시간으로 바꾸어 읽지 말 것

- [인쇄 SI pp.2–6, Fig. S1–S4] S1은 MARS의 셀 고정구 정면·측면 사진, S4는 지름 **4 mm**, 분석 폭 **1.2 mm**의 중앙 띠. 원통 가장자리까지 평균하면 빔 통과 길이가 달라진다. [카드 산술] 중앙 띠 가장자리의 현 길이 \(2\sqrt{2^2-0.6^2}=3.82\) mm, 가운데 4 mm. 이것이 중앙을 택한 기하학적 이득이다.
- [인쇄 Fig. S2a, SI p.3] EIS 시점 1–16 표기. [판독] 2 h/0.5 V 눈금, 약 ±0.3 h/±0.05 V: 0–8 h 계단형 충전 약 3.0→3.2 V, 16 h 정점 약 3.8 V, 27–28 h 약 2.2 V 평탄부, 마지막 약 2.9 V. [인쇄 Fig. S2b,c] 충전 전→충전 EIS 표지 **2.97, 3.02, 3.08, 3.12, 3.18, 3.28, 3.39, 3.52, 3.60 V**, 방전 표지 **3.41, 3.27, 3.15, 3.07, 2.98, 2.92 V**. 이는 EIS 시점 전압이지 모두 부하 중 cutoff가 아니다.
- [판독 Fig. S2b] 충전 Nyquist 실수축 20 Ω cm² 눈금, 끝점 약 ±5 Ω cm². 여러 곡선 왼쪽은 약 20–27, 오른쪽은 #2 약 148, #3 약 122, #4–6 약 112–116, #7–9 약 120→130→155. #1과 #10 꼬리는 도면 위로 나간다. [판독 Fig. S2c] 방전 실수축은 **50 Ω** 눈금, 약 ±12 Ω. #11 약 340, #12–13 약 300, #14 약 335, #15 약 490까지, #16 약 600에서도 계속된다. 허수축은 계열을 위로 벌려 놓았고 두 패널의 인쇄 단위도 다르다. [원자료 판독 Source Data S2b·S2c] #10(3.60 V) 스펙트럼 54 점이 S2b(축 Ω cm²)와 S2c(축 Ω)에 같은 숫자로 들어 있고(Re 27.66 → 1053), S2c 방전 #11–#15의 첫 다섯 점도 #10과 같다 — 같은 스펙트럼을 두 단위 축에 그렸으므로 둘 중 하나는 단위 표기 오류이며, 어느 쪽인지는 원문으로 정할 수 없다 [메인 세션 대조 2026-11-30]. 이 끝점을 그대로 계면저항이나 층별 전도도로 대입하지 않는다.
- [인쇄 SI pp.4–5] 빔라인 약 20 °C 변동, EIS 7 MHz–10 mHz 약 30 min; 본실험실 25 °C 일정, 1 MHz–100 mHz 약 2 min. [판독 Fig. S3a,b] 4 h/0.5 V 눈금, ±0.4 h/±0.06 V. 빔라인: 충전 정점 약 16 h·3.8 V, 방전 말 약 27–28 h·2.2 V, 30 h 전후 약 2.9 V. 본실험실: 약 12.5 h·3.8 V, 약 23.5 h·2.4 V, 약 24 h 뒤 2.9 V. 저자는 온도 외에 운송·보관 중 밀봉과 체결 토크 손실도 **가능한 원인**으로 든다. 실측 압력 손실량은 없다.

### 3-4. 로딩 기준선 — Fig. 3의 비용량과 미분 피크

[인쇄 p.5, Fig. 3a–f p.6] 60 °C, 운전 50 MPa, In–Li. 단위 mAh/g_CAM. 아래 표는 **방전** 용량. 30 mg/cm² 행의 배율은 본문에 누락이 있어 곡선과 대조했다(§11).

| 복합 로딩 | C/20 | C/10 | C/5 | C/2 | 1C | 2C |
|---|---:|---:|---:|---:|---:|---:|
| 3 mg/cm² | — | 199 | — | 174 | 160 | 141 |
| 10 mg/cm² | — | 194 | — | 170 | 153 | 134 |
| 30 mg/cm² | ≈170 [판독 Fig. 3c] | 152 | 140 | 109 | 80 | 49 |

[판독 Fig. 3a–c] 가로 큰눈금 50 mAh/g, 세로 0.5 V, 끝점 오차 약 ±3–5 mAh/g, ±0.05 V. (a) 저율 충전 끝 약 218, 고율 방전 끝은 위 표처럼 왼쪽으로 이동하나 무릎이 남는다. (b) 저율 충전 끝 약 217, 1C와 2C도 3 mg/cm² 곡선과 비슷한 형태. (c) C/20 충전 끝 약 193, 방전 약 170; C/2·1C·2C는 상한 약 3.7 V에 일찍 닿아 CV 부분이 커지고, 방전의 높은 전압 평탄부가 사라진다. 아래는 **서로 다른 차원의 불균일**을 가르는 근거다.

| 곡선 | 특징점 [판독 Fig. 3d–f, p.6; 가로 0.5 V·세로 200 mAh g⁻¹ V⁻¹ 눈금, 약 ±0.03 V/±25–40 mAh g⁻¹ V⁻¹] |
|---|---|
| d, 3 mg/cm² | C/10 산화 약 3.0·3.15 V의 두 높은 피크(약 590·570), 중간 어깨, 약 3.6 V 피크(약 400); 환원 최저 3.10 V에서 **−535**(Source Data Fig. 3d −535.4 @ 3.102 V [원자료 판독] · 크롭 판독 약 −530, ±10). C/2, 1C로 가며 낮아지고 넓어짐. 2C 산화부는 약 3.3–3.7 V에서 **+219–267**의 둥근 사각형(최대 266.7 @ 3.35 V [원자료 판독]) [메인 세션 대조 2026-11-30]. 저자는 얇은 경우 입자 내부 표면–평균 삽입률 차이가 중요하다고 해석. |
| e, 10 mg/cm² | C/10 2.99·3.13 V에 **588·517**, 고전압 3.60 V에 **338**(Source Data Fig. 3e 587.5 @ 2.989 · 516.7 @ 3.131 · 337.5 @ 3.595 V [원자료 판독] · 크롭 판독 588·516·334) [메인 세션 대조 2026-11-30]; 환원 최저 약 −420. C/2→1C에서 높이 감소, 2C 산화부 약 +200으로 평평. d와 비슷한 변화. |
| f, 30 mg/cm² | C/20 산화 약 3.0·3.14 V(약 430·400), 고전압 약 3.6 V(약 250). C/10부터 피크 분해가 나쁨. [인쇄 p.5] C/5 약 **3.4 V**의 피크는 단순 IR 이동으로 보정되지 않으며, C/2 산화부는 직각삼각형에 가까움. [판독] 1C·2C는 폭넓게 거의 0선에 붙고 분리된 피크가 잘 안 보인다. |

[인쇄 pp.5–6; Fig. S13–S16, SI pp.11–12] P2D의 얇은 전극은 같은 입자의 표면과 평균이 다르지만 두께 방향 변화는 작다. 두꺼운 전극에서는 두께 방향 차이가 입자 내부 차이보다 커질 수 있다. [판독 · 쪽 그림 (크롭 아님), Fig. S13, S14] SOC 세로 0.2 눈금, ±0.02–0.03: 3 mg/cm² 평균 약 0.8, 표면은 C/2 약 0.69에서 2C 약 0.50으로 낮아진다. C/2·30 mg/cm²에서 CC→SE 쪽 평균 약 0.90→0.50, 표면 약 0.86→0.27. 논문이 `local SOC`로 그린 것은 **국소 삽입 상태**다. 충전 중 더 탈리튬화된 쪽의 삽입분율은 **낮다**. 이 값을 영상의 파랑 세기와 같은 부호의 SOC로 포개면 안 된다.

[인쇄 p.5, SI p.9 Fig. S10 캡션·패널 글자] 탄소나노섬유 복합 양극의 사이클: **10 mg/cm²**(CAM 75 wt% · 탄소나노섬유 1.5 wt%) NMC811(위)·LCO(아래), 첫 사이클 C/10 뒤 2C 100 사이클. 저자는 “Based on our cycling test result (Supplementary Fig. 10), there is almost no capacity decay.”(p.5)를 근거로 전자 도전재를 넣었다. [원자료 판독 Source Data S10] NMC811: 첫 C/10 방전 **194.5 mAh/g**(CE 90.81%) → 2C 둘째 158.7 · 셋째 161.4 → 100회 **154.0**(셋째 대비 95.4% [카드 산술]), CE 10–100회 평균 99.86%. Source Data의 ‘bottom’ 시트는 ‘Top’ 시트와 같은 숫자(NMC)라 LCO 원자료는 없다. [판독 Fig. S10 아래 패널 · 화소 중심 · 위 패널 원자료로 맞춘 오차 ±2 mAh/g] LCO 2C 셋째 약 137 → 99회 약 131 mAh/g. 캡션에 온도·압력 표기 없음(Methods 일반 셀 60 °C · 50 MPa) [메인 세션 대조 2026-11-30].

### 3-5. 가장 중요한 대조 — 평균 CAM 고정, 층순 정방향/역방향/균일

[인쇄 pp.7, 9; Fig. 4a,b] 층 조성은 **질량%**. A에는 SE뿐 아니라 탄소도 더 넣어 CAM 전자 고립을 피하려 했다.

| 위치(SE막→집전체) | CAM | Li₅.₄PS₄.₄Cl₁.₆ | 탄소 나노섬유 | 저자 설계 의도 |
|---|---:|---:|---:|---|
| A, 막 쪽 | 65 | 33 | 2 | 통과해야 할 이온 전류가 가장 큰 구간 |
| B, 가운데 | 75 | 23.5 | 1.5 | 이온 분배; 균일 대조 전극의 조성과 같음 |
| C, 집전체 쪽 | 85 | 14 | 1 | 활성물질 비율이 높은 구간 |
| 역순 / 균일 | C–B–A / B만 | — | — | 정·역순은 같은 조성 집합, 전체 CAM은 균일 대조와 같은 75 wt% |

**근거 사슬:** Fig. 3g의 비반응 전도 경로에서 기하학적 굴곡도는 \(\tau=\Delta l/\Delta x\) [인쇄 p.6]. Fig. 3h의 전극에서는 반응이 깊이마다 이온 전류를 만들거나 소모한다. [카드 설명] 집전체를 \(z=0\), 막을 \(z=L\)로 잡으면 한 방향으로 반응하는 동안 단면 이온 전류의 크기는 그 단면 안쪽 반응 전류의 누적량에 해당한다. **삼각형 도식은 균일 체적 반응이면 선형이라는 뜻이지, 실측 플럭스가 선형이었다는 뜻은 아니다.** [인쇄 p.7 식 (1)]
\[
i_l=-\kappa_{\rm eff}\nabla\phi_l+
\frac{2\kappa_{\rm eff}RT(1-t_+)}{F}
\left(1+\frac{d\ln f_\pm}{d\ln c}\right)\nabla\ln c .
\]
저자의 단일 이온 전도 근사 \(t_+=1\)에서는 둘째 항이 사라진다. 그래도 \(i_l\)과 \(\kappa_{\rm eff}\)의 공간 분포에 따라 필요한 전위 기울기는 다르다. 경사 설계는 이 차이를 겨냥한다.

| 율속 | C/20 | C/10 | C/5 | C/2 | 1C | 2C |
|---|---:|---:|---:|---:|---:|---:|
| 면전류 mA/cm² [인쇄 Fig. 4c] | 0.225 | 0.45 | 0.90 | 2.25 | 4.50 | 9.00 |
| 정방향/균일 방전용량, % [인쇄 p.8] | 112 | 119 | 120 | 135 | 155 | 171 |
| 정방향, mAh/g [판독 Fig. 4c] | ≈186–190 | ≈178 | ≈169 | ≈140–147 | ≈115–123 | ≈79–83 |
| 균일 [판독 동] | ≈163–170 | ≈151 | ≈140 | ≈99–110 | ≈64–85 | ≈34–53 |
| 역순 [판독 동] | 처음 균일에 근접→≈140 | ≈108→100 | ≈62 | ≈17–19 | ≈6 | ≈0–2 |

[판독 Fig. 4c, p.7] 사이클 3/용량 50 mAh/g 눈금, 점 중심 약 ±3–5 mAh/g. 저율 복귀 마지막 점은 정방향 약 175, 균일 약 156, 역순 약 90 mAh/g. **인쇄 비율은 저자가 보고한 값**이며 임의의 사이클 한 점을 골라 나눈 몫과 같다고 가정하지 않는다. [원자료 판독 Source Data Fig. 4c] 배율마다 3 사이클(C/20 1–3 … 2C 16–18, 저율 복귀 19–21)이고, 정방향/균일 비는 블록 평균 **114/117/121/137/156/176%**, 블록 둘째 사이클 **114/117/121/136/153/170%**, 첫 사이클 **112/118/120/142/174/222%**다 [카드 산술]. 인쇄 112/119/120/135/155/171%는 이 가운데 한 규칙으로 재현되지 않는다 [메인 세션 대조 2026-11-30].

**Fig. 3의 30 mg/cm² 기준 = Fig. 4의 균일 대조 셀** [카드 추론] [메인 세션 대조 2026-11-30]: Source Data Fig. 3c C/10 곡선과 Fig. 4e conventional이 1,934 점 모두 같고, Fig. 3c C/20 방전 가지와 Fig. 4d conventional이 2,089 점 모두 같다(충전 가지는 3c 앞쪽 306 점만 더 있음). Fig. 3f C/20 dQ/dV의 최대(440.9 @ 2.975 V)·최저(−372.1 @ 3.087 V)도 Fig. 4g conventional과 같다. p.5의 값 152/140/109/80/49는 Fig. 4c conventional의 5·8·11·14·17 사이클(152.1/139.6/108.5/80.4/49.1)이다 [원자료 판독]. 원문은 이 동일성을 적지 않는다. 따라서 p.5의 76/63/50/35%와 p.8의 112–171%는 같은 한 셀을 기준으로 한다.

| 패널 | 곡선의 비교 |
|---|---|
| Fig. 4d–f p.7 | [판독] 가로 50 mAh/g, 세로 0.5 V 눈금, ±4 mAh/g/±0.05 V. 방전 끝 (정방향/균일/역순): d C/20 약 **190/171/165**, e C/10 약 **179/152/103**, f 1C 약 **124/85/7**. C/20에도 정방향의 방전 전압이 높고, C/10 역순은 충전 초반부터 전압 상승, 1C에는 역순이 곧바로 cutoff 근처로 간다. |
| Fig. 4g,h p.7 | [판독] 0.4 V/200 mAh g⁻¹ V⁻¹ 눈금, ±0.03 V/±25–35. g C/20 정·균일 약 3.0·3.15 V에 +430–460 안팎, 약 3.6 V에 +200–300, 환원 최저 약 −400. [인쇄 p.8] 역순은 약 3.6 V vs In–Li(약 4.2 V vs Li/Li⁺) 피크쌍을 잃으며 저자는 H2→H3 전에 cutoff에 닿는 것으로 해석. h C/10 정방향은 약 3.1 V에서 +380, 3.55–3.6 V 어깨 약 +220, 환원 최저 약 −350; 균일은 피크가 합쳐지고 역순은 넓고 낮다. 피크 보존은 반응 순차성의 **간접** 근거다. |
| Fig. S17 SI p.13, S25 SI p.17 | [판독 · 쪽 그림 (크롭 아님)] S17 C/2의 SE 경계(오른쪽 약 130 µm) local SOC는 정/균일/역 약 **0.62/0.50/0.36**, CC 쪽은 셋 모두 약 **0.9**(세로 0.1, ±0.02). 즉 *경계에서 정방향이 균일층보다 높다*는 말이지 한 전극 안에서 경계 SOC가 최대라는 말이 아니다. S25는 C/10에 작은 충전량 차, C/2·1C에 더 큰 층순 차. 둘 다 **계산**이다. [원자료 판독 Source Data S25] 모사 충전 용량(정/균일/역, mAh/g) C/10 **197.9/194.6/183.9**, C/2 **140.3/117.3/46.6**, 1C **74.2/35.7/7.5**. 실측 충전(Source Data Fig. 4e·4f) C/10 179.4/152.9/103.7, 1C 123.7/82.4/8.8 → 층순의 순서는 같고, 크기는 C/10에서 모사가 10/27/77% 높고 1C에서 40/57/15% 낮다 [카드 산술] [메인 세션 대조 2026-11-30]. |

### 3-6. CAM을 바꾸고 더 두껍게 해도 성능 순서가 남는가?

- [인쇄 SI p.14, Fig. S18, S19] 3 mg/cm²·65 wt% LCO는 재료 수준 율속 대조. S18은 40C까지의 시험(40C = 11.6 mA/cm² 표기) 및 20C 장기 사이클이다. S19 **왼쪽 전체 축**에서는 C/10→2C 피크가 약 3.3 V 한 자리에 모인 듯 보인다. **오른쪽 확대**에서는 이동도 폭 증가도 있다. [판독 Fig. S19] 확대축 0.05 V/3000 mAh g⁻¹ V⁻¹, ±0.003 V/±250: C/10, C/2, 1C, 2C 순 산화 최대 약 **3.286/3.288/3.294/3.31 V**, 높이 약 **7400/3700/2200/1600**. 환원 최저는 약 **3.275/3.268/3.260/3.25 V**, 깊이 약 **−5700/−3100/−1800/−1000**. 저자의 “almost no shift”는 **전압 이동이 작다**는 뜻이지 피크 높이·폭이 불변이라는 뜻은 아니다.
- [인쇄 Fig. 5a–c, p.9] 30 mg/cm² LCO의 C/20·C/10·C/5·C/2·1C·1.5C·2C·2.5C 전류는 **0.17/0.34/0.68/1.69/3.38/5.06/6.75/8.44 mA/cm²**. [판독 Fig. 5a] 왼쪽 50 mAh/g 눈금, 약 ±3–4: 정방향 방전점은 순서대로 약 **152/150/148/145/143/141/138/133**, 역순은 약 **139/131/123/103/78/66/49/41**. [원자료 판독 Source Data Fig. 5a] 열 이름이 그림과 반대다 — ‘Reversed three layers’ 열(152.7 … 132.6)이 그림의 정방향 점, ‘Three-layer design’ 열(140.1 … 40.6)이 역순 점과 같다 [메인 세션 대조 2026-11-30]. b는 방전 끝이 저율 약 152→1C 약 143→2.5C 약 133에 모이지만, c는 약 140→78→41로 벌어지고 방전 평탄부도 사라진다[판독, b,c 가로 50 mAh/g·세로 0.5 V, ±4 mAh/g/±0.05 V]. [인쇄 p.8] 저자는 정방향 2.5C에서 **over 3.0 mAh/cm²**라고 기술한다.
- [인쇄 pp.8–9, Fig. 5d–f] 100 mg/cm² NMC811 정방향 첫 충·방전 약 **189/170 mAh/g**, 저자 환산 **14.25/12.75 mAh/cm² @ 0.38 mA/cm²**. 면전류 **1.5/3.0**에서 **9.9/7.9 mAh/cm²**, 균일 대비 약 **1.5/2.5배**. [판독 Fig. 5d] 3 mAh/cm² 눈금, ±0.2: 0.38→0.75→1.50→3.00 mA/cm² 블록에서 정방향은 약 12–13→11→10→7.5–8, 균일층은 약 12→10.6에서 8.2까지 하락→6–7→3–3.5. [판독 Fig. 5e,f] 각 방전 끝 mAh/g: e 약 **170/146/132/106**, f 약 **164/130/89/48**(가로 눈금 각각 50/60, ±4–5). 가장 높은 전류에서 정방향도 평탄부가 짧아진다.
- [인쇄 pp.8–9, Fig. 5g–i] 100 mg/cm² LCO의 **10.4 mAh/cm² @ 2.25 mA/cm²**가 초록 수치. [판독 Fig. 5g] 2 mAh/cm² 눈금, ±0.15: 0.28/0.56/1.13/2.25 mA/cm² 블록에서 정방향 약 **11.4/11.1/10.6–11/10.0–10.4**, 균일층 약 **10.7–11/10.2–10.5/8.8–9.3/5.8–6.3**. [판독 Fig. 5h,i] 방전 끝(mAh/g) h 약 **154/150/148/139**, i 약 **146/137/122/78**(50 mAh/g 눈금, ±4); i 고전류 곡선은 낮은 전압으로 기울고, h는 평탄부 상당 부분을 유지한다. 이 100 mg/cm² LCO 셀의 충전 상한은 **3.65 V**(Source Data Fig. 5h,i 최대 3.650 V [원자료 판독])로 Methods의 LCO 1.6–3.6 V(p.10)와 다르고, 30 mg/cm² LCO(Fig. 5b,c)는 3.60 V [원자료 판독] [메인 세션 대조 2026-11-30]. Fig. 4c와 Fig. 5에서 **같은 색이 같은 설계가 아니다**.

### 3-7. 급락점과 대안 설명 — ‘임계전류’를 어떻게 읽을까?

| 시험 | 관측 | 어디까지 말할 수 있나 |
|---|---|---|
| In–Li 대칭셀, Fig. S11, S12 SI p.10 | [인쇄] 1→15 mA/cm² 계단 시험. [판독 Fig. S11] 2 h/0.05 V 눈금, ±0.3 h/±0.008 V: 초반 약 ±0.01 V, 약 14 h ±0.04 V, 약 20 h ±0.08 V, 22–23 h 끝봉우리 약 +0.11/−0.12 V. S12 용량축 끝 1 mAh/cm² [인쇄]. | 이 조건에서 갑작스러운 음극 단락을 보이지 않음. 본문 p.5의 `<100 mV`는 극값 전체의 엄밀한 상한으로는 맞지 않는다. **15는 파괴를 관찰한 CCD가 아니라 시험 상단**이다. |
| 30 mg/cm² 정방향, Fig. S20 SI p.15 | [인쇄] NMC811 2C **9.0**→2.5C **11.25 mA/cm²**; LCO 2.5C **8.44**→3C **10.13 mA/cm²**. [판독] 5 cycle/50 mAh/g, ±1 cycle/±4 mAh/g: NMC 약 190→1C 약 130→2C 약 110 후 마지막 블록 약 100→70→40→25. LCO 약 152→2C 약 138→2.5C 약 133, 3C에서 약 90, 일시 약 114, 마지막 약 68. [원자료 판독 Source Data S20] LCO 1–38 사이클 값이 Fig. 5a 정방향 셀과 같고 39–43 사이클(91.3/114.6/105.3/72.7/67.0)이 이어진다 — 독립 셀이 아니라 Fig. 5a 셀의 연장 [카드 추론]. NMC 열은 C/20 3 사이클 뒤 5 사이클 블록(1.5C 포함)으로 Fig. 4c와 일정이 다르며, 같은 30 mg/cm² 정방향 설계인데 2C **110.5–112.1** ↔ Fig. 4c 셀 **80.0–83.6 mAh/g**(1.32–1.40배), 1C 132.0–134.9 ↔ 115.5–123.7 [카드 산술] [메인 세션 대조 2026-11-30]. | [인쇄 p.8; Fig. S22, S23 SI p.16] LCO 2C→2.5C 변화는 작으나 3C로 올리면 CC 충전 구간이 사라지고 사실상 CV로만 전하를 넣음. 전류에 선형인 ohmic drop만으로는 설명하기 어렵다는 저자 해석. |
| 100 mg/cm² 정방향, Fig. S21 SI p.15 | [인쇄] NMC C/40→C/20→C/10→C/5→C/2 = **0.375/0.75/1.5/3/7.5**, LCO = **0.281/0.563/1.125/2.25/5.625 mA/cm²**. [판독] 3 cycle/5 mAh/cm² 눈금, ±0.2–0.3 mAh/cm²: C/5 마지막 NMC/LCO 약 7.4/10, C/2 첫 점 약 4.2/4.8, 다음 약 3.2/2.8, 끝 약 2.5/1.7. [원자료 판독 Source Data S21] 1–12 사이클 값이 Fig. 5d·5g 정방향 셀과 같고 13–15 사이클(C/2)이 이어진다 — Fig. 5 셀의 연장 [카드 추론] [메인 세션 대조 2026-11-30]. | 급락은 **시험한 전류 단계 사이**에 제한된다. 저자는 매끄러운 플럭스에 비해 계단 조성이 거칠어서 작은 길이척도의 불일치가 남는다고 제안한다(pp.8–9). 더 많은 층에서 임계값이 올라간 실험 또는 국소 고장 관측은 없다. |

## 4. ★ 방법

### 4-1. 재료·가압·경계 조건

| 대상 | 방법 · 원문 위치 |
|---|---|
| 분말 | [인쇄 p.9] Li₂S(99.98%)·P₂S₅(99%)·LiCl(99%) 화학량론 혼합, 500 rpm에서 10 h 볼밀, 510 °C 2 h 열처리하여 Li₅.₄PS₄.₄Cl₁.₆ 제조. 단결정 NMC811(Nanoramic)과 LCO(99.8%)는 습식 Li₂SiOₓ 코팅; graphitized carbon nanofibers(99.9%); 각 조성 분말 가볍게 30 min 손 분쇄. “to stabilize their interface”는 코팅 목적이지 계면저항 실측값이 아님. |
| 영상 셀 | [인쇄 pp.9–10] Ar glovebox. 지름 4 mm quartz tube, SE 15 mg을 50 MPa로 먼저 누르고 양극을 한쪽에 300 MPa로 성형. 반대편에 In 15 mg, 95% ⁶Li 금속 0.2 mg. 양극 Al pillar, 음극 stainless-steel pillar; Al framework로 stack **50 MPa**, 그리스·hot melt glue 밀봉. 실제 양극 약 180 µm, SE 약 700 µm [pp.3–4]. “A stacking pressure of 50 MPa was applied to the cell by an aluminum framework.” (p.10) |
| 일반 전기화학 셀 | [인쇄 p.10] Ar에서 냉간 압분. PEEK 셀 지름 1/2 inch(12.7 mm), SE **100 mg/cm²**를 50 MPa로 예압. 각 층 **10 MPa 예압** 뒤, 두 steel pillar로 양극+SE를 **300 MPa**에서 치밀화. In foil·Li foil, 양극 Al foil·음극 Cu foil, stainless-steel framework로 사이클 중 **50 MPa**. “For the multi-layer cathode, the cathode materials were cast layer by layer with a pre-press pressure of 10 MPa.” (p.10) |
| 전기화학 시험 | [인쇄 p.10] 중력 대류 오븐 60 °C, LAND cycler, NMC 전압창 1.6–3.7 V, LCO 1.6–3.6 V(셀 전압, In–Li). CC–CV 충전 종료는 CC 전류의 1/10 또는 지정 율속의 최대 허용 시간(예: 1C에서 1 h). “All groups were tested at least twice with the same trend.” 원시 반복 분포/오차막대는 아님. Source Data도 조건마다 한 셀뿐이라 보인 대표 곡선이 반복 셀의 평균에 가까운지 극단인지 판정할 수 없다(같은 정방향 설계의 다른 셀 S20은 2C에서 1.32–1.40배 — §3-7) [원자료 판독] [메인 세션 대조 2026-11-30]. |
| 촬영·임피던스 | [인쇄 pp.9–10] ORNL HFIR CG-1D MARS; detector–pinhole 6.59 m, 구경 11 mm; Andor Zyla5.5 sCMOS, 20 µm Gd₂O₂S:Tb 화면, 노출 5 min/장, 7.5 × 7.5 µm 화소, 0.8–6 Å, 2.6 Å에서 peak flux 2.2×10⁶ n cm⁻² s⁻¹; 전후 open beam/dark field. VMP3 BioLogic, 10 mV AC, 7 MHz–10 mHz, decade당 10점, 휴지 `dV/dT <1 mV/min` 표기, OCV drift 보정. 온도 Methods 약 20 °C, Fig. 2 캡션 15–20 °C. ORNL neutron imaging Jupyter Notebook 및 Fiji 사용. |

충전 높이, 층별 실측 질량·두께, 펀치 변위와 성형 유지 시간은 명시하지 않는다. 롤 프레스 시험이 아니므로 롤 지름을 가정하지 않는다.

### 4-2. 계산은 반응·수송의 P2D이지 압밀의 2D 입자법이 아니다

[인쇄 p.10, SI pp.17, 19–20 Fig. S24, Table S2] COMSOL Multiphysics **6.3**, Newman pseudo-two-dimensional 전극 모델. 두께 방향 위치에서 CAM 입자 내부 확산을 함께 기술해 국소 평균 및 표면 **intercalation fraction**, 전압–용량을 얻는다. 평형전위는 Fig. S24, 지배식의 상세는 ref. 40에 위임한다. 기하 압밀망을 직접 풀거나 실험 영상으로 3D 입자를 복원하지 않는다.

| P2D 입력/결과 | 원문 |
|---|---|
| 치수·상분율 | [인쇄 Table S2] A/B/C porosity **0.25/0.25/0.25**, `Solid fraction` **0.26/0.35/0.44**, `Electrolyte fraction` **0.49/0.38/0.29**. 기준 단일층 두께 **12/40/130 µm**, trilayer **130 µm**, CAM 지름 **4 µm**, SE막 두께 **500 µm**. 이는 영상 셀의 180·700 µm 측정치와 별 조건. p.10은 로딩과 측정 두께에서 분율·약 25% 기공을 정했다고 한다. 표의 로딩 단위·분율은 §11 참조. |
| 물질·계면 | [인쇄 Table S2] CAM 고상 확산계수 **3×10⁻¹⁶ m²/s**, 최대 Li 농도 **40000 mol/m³**, 양극 anodic/cathodic 전달계수 **0.5/0.5**, 표면 반응계수 **1×10⁻¹¹ (mol m⁻² s⁻¹)(mol m⁻³)⁻¹·⁵** [인쇄 SI p.19 쪽 렌더] [메인 세션 대조 2026-11-30]. Catholyte 이온전도도 **0.1 S/m**, 막 **0.5 S/m**, \(t_+=1\); 전극 전자전도도 **0.1 S/m**(SI p.20), 상대전극 교환전류밀도 **8.5 A/m²**, 전달계수 **0.5/0.5**. |
| 굴곡도·맞춤 | [인쇄 p.10] 본문 \(\tau^2=\epsilon_e^{-2.8}\); A/B/C에 쓴다는 \(\epsilon_e\) **0.44/0.35/0.26**, \(\tau^2\) 상관식 값 **10/19/42**. A의 10은 관찰한 경사층 용량 개선을 충분히 만들지 못해 **5**로 낮춤. SI 표는 **5/19/42**를 `Tortuosity`라 표기. [카드 산술] \(0.44^{-2.8}=9.96\), \(0.35^{-2.8}=18.9\)는 인쇄 10·19와 맞고, \(0.26^{-2.8}=43.5\)(지수 −2.7이면 38.0)는 인쇄 42와 다르다 [메인 세션 대조 2026-11-30]. 0.1 S/m도 공정 후 catholyte 구조 변화를 이유로 SE 측정치보다 낮게 **가정**. “Several model parameters were chosen empirically to match trends in experimental data” (p.10). 단일 기계 물성 맞춤이 아니다. |
| 검증 범위 | [인쇄 pp.5, 8, 10] Fig. S6 휴지 중 국소 완화; S13–S16 입자·두께 구배와 로딩별 전압·dQ/dV; S17, S25 층순별 SOC·충전량. Fig. 3·4의 **경향**과 대조. “have not been calibrated for precise quantitative predictions” (p.5). 격자/요소 수, 시간스텝, 계산 입자 수, 수렴 및 벽시계 비용 [미확인]. mph는 이 호출에 없음. |

### 4-3. 이 묶음의 네 질문

| 질문 | 답 · 원문 근거 |
|---|---|
| (i) 단단한 구·점접촉 DEM의 한계를 직접 말했나? | **아니다.** “the Li⁺ ion transfer paths are formed solely by the solid–solid contact between the CAM and SE particles” (p.2)는 전극 수송에 관한 문장이다. 접촉 독립 가정, 겹침 한계, DEM 접촉력에 관한 문장으로 인용 불가. |
| (ii) 입자 소성·큰 변형이 어려운 이유, 우회와 비용? | **다루지 않음.** “Simulations of the NMC811 cathode were conducted using the Newman P2D model implemented in COMSOL Multiphysics 6.3.” (p.10) 측정 후 구조를 상분율·수송계수로 대표한 것이지 소성을 근사하는 접촉 법칙이 아니다. 소성 맞춤·비용 자료 없음. |
| (iii) 2D/3D와 전이? | 물리 시편은 원통, 측정량은 경로 적분된 2D 투영 → 폭 평균한 깊이–시간 지도. “The cylindrical shape of the operando cell results in different neutron beam transmission lengths over the cross-section” (pp.2–3). P2D의 두 좌표도 공간 단면의 2D 압밀과 다르다. 원문에 2D 역학값→3D 전이 검증 없음. |
| (iv) 압력을 뺀 뒤 거동? | **없음.** “A stacking pressure of 50 MPa was applied to the cell by a stainless-steel framework during cycling.” (p.10, 일반 셀) 성형압에서 운전압으로 바뀌지만 감압 곡선·잔류 기공·되돌아옴을 재지 않는다. EIS용 `rest`는 전기적 휴지이지 압력 해제가 아니다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | 로딩별 문제, 층에 평행한 빔, 초기 영상 나눗셈 | 투과 대비의 부호와 위치 기준 |
| Fig. 2 · `fig_2.png` | 전압·전셀 위치–시간, SOC/DoD 스냅숏, 양극 충전대 확대 | ★ SE막 쪽 우선 반응의 직접 근거 |
| Fig. 3 · `fig_3.png` | 로딩별 전압·dQ/dV, 비반응 굴곡도와 분포 반응 플럭스 | 두께 구배와 입자 내부 구배 구별 |
| Fig. 4 · `fig_4.png` | A/B/C 설계와 역순·균일 대조, 율속·전압·피크 | ★ 같은 총 CAM의 방향 반전 시험 |
| Fig. 5 · `fig_5.png` | 30 mg/cm² LCO, 100 mg/cm² NMC811·LCO | 면전류를 명시한 화학계 간 대조 |
| Fig. S1 · `fig_S1.png` | MARS 셀 지그와 촬영 장치 | 압력 유지 셀의 공간 배치 |
| Fig. S2 · `fig_S2.png` | EIS 시점과 충·방전 Nyquist | 휴지 전압/부하 전압, Ω/Ω cm² 분리 |
| Fig. S3 · `fig_S3.png` | 빔라인과 본실험실의 전압–시간 | 운송·온도·휴지 이력 교란 |
| Fig. S4 · `fig_S4.png` | 원통 중심의 분석 띠 | 경로 길이가 비슷한 ROI 선택 |
| Fig. S5 · `fig_S5.png` | 충전·휴지와 이동하는 변화대 | 휴지 뒤에도 남는 구배 |
| Fig. S7 · `fig_S7.png` | 방전 중 막 쪽에서 시작하는 색 복귀 | 후기 ⁶Li 대비 혼입 주의 |
| Fig. S8 · `fig_S8.png` | 절반 로딩·절반 면전류 영상 | 같은 C-rate 대조의 한계 |
| Fig. S11 · `fig_S11.png` | In–Li 대칭셀의 단계 전류와 전압 | 양극 병목 해석의 음극 대조 |
| Fig. S19 · `fig_S19.png` | 박막 LCO dQ/dV 전체·확대 | 피크 위치와 높이를 따로 판정 |
| Fig. S20 · `fig_S20.png` | 30 mg/cm² 정방향의 고율 급락 | 안정점/급락점으로 경계 묶기 |
| Fig. S21 · `fig_S21.png` | 100 mg/cm² 정방향의 더 낮은 급락 전류 | 로딩별 운전 범위; 보편 CCD 아님 |

## 6. Post-processing ★

1. **좌표·정규화.** 전후 open/dark 기준을 수집하고 시간별 투과 영상을 pristine 영상으로 나눈다[인쇄 pp.2, 10, Fig. 1c]. 약 1이면 변화 없음, \(>1\)이면 투과 증가, \(<1\)이면 감소. 색 키가 Fig. 2a/b/d마다 다르므로 같은 파랑을 같은 수치라고 읽지 않는다.
2. **2D에서 깊이–시간으로.** 중앙 띠에서 같은 깊이의 위치를 평균하고 전압과 시간축을 맞춘다[인쇄 pp.3–4, Fig. 2, S4]. [카드 산술] 양극 두께/화소 피치 \(180/7.5\approx24\) 화소. 독립 분해능이 24층이라는 뜻이 아니다. 전선의 속도를 구하려면 임계 투과비·지속 시간·경계 불확도를 먼저 정해야 한다. 논문에는 이 추출 규칙이나 속도표가 없다.
3. **전기화학과 겹치기.** 전압 곡선에서 CC, CV, rest/EIS를 나눈 뒤 \(dQ/dV\)의 피크쌍과 cutoff에 잘린 상전이를 비교한다. 공간 해상도 없는 \(dQ/dV\) 하나로 입자 내부/두께 구배를 분리하지 않는다. 저자도 얇은 기준 전극, 두께 계열과 P2D를 함께 쓴다[인쇄 pp.5–8]. 미분 평활화 창·오차 전파는 [미확인].
4. **Supplementary Movie 1 = 충·방전 중 전셀 `Tr_t/Tr_0`의 의사색 시계열**[인쇄 pp.2, 4]; 전선 속도 또는 기공 부피의 3D 동영상이 아니다. [F 실행기 기록, 직접 판독 아님] inbox `Sup2` AVI, H.264, 960×720, 10 fps, 360프레임, 36 s. 대표 16 s(프레임 160)는 하부 청색 띠, 35.9 s(359)는 상부→중앙 적·자홍색이라는 외부 기록. 후자는 Fig. 2c 후기 방전과 양립하나 영상 초를 셀 운전 시간으로 동일시하지 않았다.
5. **수치 출처.** 본문·표·그림 안 글자는 [인쇄], 그래프 점은 §3의 축 눈금·오차를 붙인 [판독], Source Data xlsx 셀 값은 [원자료 판독](메인 세션 · `python3 -I`·openpyxl read_only). 원자료와 대조한 자리: Fig. 2a·S8 충전 말 전압, S2b·c 스펙트럼, Fig. 3c 배율, Fig. 3d·e·f 피크, Fig. 4c 사이클별 비율·Fig. 4d–h, Fig. 5a·d·g·h·i, S10, S20, S21, S25. AVI와 대표 프레임의 서술은 [F] 기록 그대로다 [메인 세션 대조 2026-11-30].

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 원문 위치 · 조건 |
|---|---|
| 구조 형성–작동 상태 | [인쇄 p.10] 층별 10 MPa 예압(일반 다층 셀)→300 MPa 치밀화→50 MPa 운전. 0 MPa 잔류 상태 측정 아님. |
| 전극 수준 기공·두께 | [인쇄 p.10, Table S2] 모델 공극분율 0.25, 기준 두께 12/40/130 µm; 질량·측정 두께 기반 복합층 값. 진밀도별 압밀 곡선 없음. |
| 수송을 시험할 외부 구조 | [인쇄 pp.7–8, Fig. 4] A/B/C와 C/B/A, 균일 B. 전체 CAM 75 wt%, SE 33/23.5/14 wt% 순. 30 mg/cm² NMC811, 60 °C·50 MPa에서 2C 정/균일 용량비 1.71. |
| 공간 검증량 | [인쇄 pp.4–5, Fig. 2d, S5] 균일 조성 약 180 µm 복합층의 막 쪽 선행 탈리튬 및 1 h 휴지 뒤 잔류 구배. 기공·응력장이 아니라 부하 중 반응 관측. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 가져올 근거와 쓸 자리 | 못 주는 것 / 경계 |
|---|---|---|
| 단계 0 · 결과 전 대조 항목 | 좌표의 두 끝을 ‘SE막/집전체’로 먼저 고정한다. 전선 관측은 동일 초기 기준 영상·중앙 ROI에서 비교하고, **같은 C-rate**와 **같은 면전류**를 별개 비교로 미리 등록한다(Fig. 2, S4, S8). | 투과비 변화는 기공 판정 연산자가 아니다. 기공률 비교에는 가압 상태·진밀도·분모가 별도로 필요. |
| 단계 5 | 3D 복합 성형의 외부 설계 예: 같은 총 CAM에서 정방향·역방향·균일의 세 출발 배치, 층별 예압 후 공동 치밀화(Fig. 4; p.10). | 이 논문은 출발 분말을 눌러 **계산으로** 최종 구조를 얻지 않았다. 층별 질량이 같거나 최종 두께가 같다고 임의 고정하지 않는다. |
| 단계 7 · 후보 D0 · 흐름 밖: graded-z / V3 | DEM에 맡길 수 있는 접촉망 수송은 비반응 통전과 분포 반응 통전을 분리한다. 앞에서는 경로 연속성과 굴곡도, 뒤에서는 깊이별 이온 전류·CAM 이용률·층순 순위를 묻는다(Fig. 3g,h; Fig. 4c,h). | 저자의 계산은 균질화된 P2D; 실제 접촉수, percolation 임계점, 막–CAM 접촉면적은 측정하지 않았다. 층순이 다른 성능을 같은 전체 굴곡도 하나로 설명할 수 없다는 대조이지, DEM 보정 상수가 아니다. |
| 단계 4 · 단계 6 · 후보 M0와의 경계 | 문헌 [인쇄 p.10, Table S2] 복합층 기공 약 25%, 성형압 300 MPa, 운전압 50 MPa. **우리 랩 고정 기준** 순수 SE 300 MPa 기공률 10–13%, LPSCl 진밀도 1.64 g/cm³와 분리해 기록. | 순수 SE 기공곡선, Heckel 기울기, 무하중 기공률, springback 없음. 25%로 순수 SE 항복을 정하지 않는다. P2D는 후보 M0 압밀식도 아니다. |
| 모델 간 분업 · R5 | 우리 DEM의 18배 연화·\(E_{\rm eff}=1.35\) GPa·Heckel \(P_y=138\) MPa와 우리 MPM \(E=1.53\) GPa·\(\sigma_y=0.30\) GPa·\(\nu=0.49\)에 대응하는 **문헌 역학 측정값은 없다**. DEM은 접촉망 수송·퍼콜레이션·충전(Furnas dip)·힘 사슬·파괴, MPM은 입자 소성 형상·부피 보존 공극 채움·변형률·응력장, 둘 다 기공·Heckel을 맡는 구분을 유지. 이 논문이 제공하는 쪽은 **성형 후 수송의 실험 대조**다. | 연화 DEM은 재배열·입계 미끄럼·미세 파괴 등을 합친 유효값이지 재료 영률이 아니다. DEM과 MPM은 **각각 실험에만** 맞추고 서로에게 맞추지 않는다. 일치는 교차검증, 차이는 한계의 정량. 이 논문의 경험적 \(\tau^2\)까지 추가 맞춤으로 가져오지 않는다. |
| **직접 근거 없음(묶음)**: 단계 1–3; 후보 A′-0·A·A′·B·C·C′; U0–U6; R1–R4·R6–R7 | 없음 | 장 수·해상도, 접촉 회귀·분리, AM 하중 분담·파괴, SE 경계 기억·소성 형상, 탈압 시험 없음. |

## 9. 적용 인사이트

1. **정순/역순을 반드시 짝지운다.** 균일층만 대조하면 SE 총량과 배치 효과를 혼동하기 쉽다. 층을 뒤집어 질량 재고를 보존하고, 추가로 탄소와 CAM도 함께 뒤집혔다는 점을 명시한다. 결과 전 예상은 ‘부하 중 정방향이 역순보다 유리’까지; 수송량이나 개선율은 미리 못 박지 않는다.
2. **비반응 전도 시험과 반응 전극 시험을 분리한다.** 같은 구조에서 첫 시험은 양 끝을 통한 전도, 둘째 시험은 CAM마다 반응 항을 둔다. 전극 적분 전류, 깊이별 \(i_l(z)\), 막/집전체 쪽 CAM 이용률을 함께 보고하면 단일 유효전도도가 놓치는 깊이 의존성을 검사할 수 있다(Fig. 3g,h).
3. **전선 검증을 두 단계로 한다.** 먼저 흡수 계수와 ROI, 좌표 부호가 알려진 충전 영상으로 반응 순서를 검사하고, 방전 후기에는 ⁶Li 치환을 분리하지 못한 점을 별도 표시한다(Fig. 2, S4, S7, Table S1). 연속 모델 SOC와 중성자 투과비의 수치 일치를 요구하지 않는다.
4. **고장 경계는 구간으로 보고한다.** 용량 급락, CC 구간 소실, 대칭셀 안정 여부를 같이 쓰고, 마지막 안정 전류와 첫 급락 전류를 짝지운다. 이 조합이라야 CAM 고유 율속, 음극 한계, 두꺼운 복합층 병목을 구별할 수 있다(Fig. S11, S19–S23).

## 10. 인용 가능 문장

아래는 원문 영어 발췌다. 특히 ‘원인’ 열의 인용은 저자의 해석이며 직접 측정한 양과 구분한다.

| 성격 | 원문 · 위치 |
|---|---|
| 관측량 | “dividing each image at a given time point by the image taken at the pristine state to obtain the transmission change ratio” (p.2) |
| 부호 | “For the area with limited transmission change (Trt/Tr0 ≈ 1), the color remains green.” (p.2) |
| 표본 위치 | “we narrowed the sampling region to the center area (1.2 mm) of the cell such that the transmission length was close to the cell diameter (4 mm).” (p.3) |
| 음극 검출 한계 | “the neutron transmission remained at almost zero throughout the process under the current setup” (p.3) |
| 동위원소 해석 | “Because ⁶Li⁺ replaced the natural Li⁺ in the SE, the SE’s neutron attenuation coefficient significantly increased” (p.4) |
| 초기 관측 | “After 3 h, with a capacity of around 0.4 mAh/cm², the region close to the SE side started to turn blue.” (p.5) |
| 공간 대조 | “The cathode close to the current collector remained unchanged.” (p.5) |
| 시간 순서 | “We observed that color change and gradient formation occurred mainly during the charging process.” (p.5) |
| 휴지 | “One hour of rest is not enough to let the SoC of the CAM become uniform in the whole cathode” (p.5) |
| 방전 | “The CAM close to the SE side first turned back to green, indicating that the lithiation process also started from the SE side.” (p.5) |
| 두께 대조 | “The reaction inhomogeneity is not obvious in the thin cathode” (p.5) |
| 병목 해석 | “primarily restricted by Li⁺ ion transport along the long pathway within the thick electrode, rather than by electron transfer” (p.5) |
| 두께와 플럭스 | “the accumulation of Li⁺ flux generated by the faradaic reaction of the CAM with increasing thickness” (p.6) |
| 설계 통제 | “The overall CAM content in the three-layer cathode was kept at 75.0 wt%, which is the same as the non-gradient thick cathode.” (p.7) |
| 전자 경로에 대한 의도 | “More carbon additives were also used to prevent electron isolation of the CAM due to the high SE content.” (p.7) |
| 역순 실험 | “There is almost no capacity obtained when the rate is higher than C/2.” (p.8, 역순 NMC811 문맥) |
| 굴곡도의 한계에 대한 저자 주장 | “Although the three-layer cathode and reversed groups have the same tortuosity, they show dramatically different performances.” (p.8) |
| 급락 관측 | “The constant current (CC) charge period disappeared, and the capacity was obtained by the constant voltage (CV) charge process.” (p.8) |
| 급락 원인 **가설** | “some mismatches of SE component and Li⁺ flux still occur on the smaller scale.” (p.8) |
| 모델 가정 | “The ionic conductivity in the catholyte was assumed to be 0.1 S/m” (p.10) |
| 모델 한계 | “these models are used to elucidate trends in the experimental data and do not necessarily represent detailed predictive models.” (p.10) |
| 영상 환경의 한계 | “the torque may be lower than what we fixed, which causes a loss of stacking pressure and further affects the performance.” (SI p.5; 가능성 진술) |

## 11. 주의/한계

**원문 내부 불일치·읽기 주의점**

- **충전/방전 말바꿈·전압:** p.4 끝에서 p.5로 이어지는 문장의 “At the start of the discharge” 뒤에 나오는 3 h의 파란 변화는 Fig. 2d, 다음 문장들의 delithiation 및 시간축 모두 **충전**이다. [인쇄 p.5] 약 16 h에서 **3.7 V (4.3 V vs Li/Li⁺)**라 기술하나 [판독 Fig. 2a, S3a] 충전 정점은 약 **3.8±0.06 V**(Source Data Fig. 2a 최대 3.8019 V @ 15.99 h [원자료 판독]) [메인 세션 대조 2026-11-30]. EIS 휴지 전압 3.60 V [인쇄 Fig. S2b]와도 구분한다.
- **배율 누락:** [인쇄 p.5] “152, 140, 109, 80, and 49 mAh/g at C/10, C/2, 1 C, and 2 C”로 값 다섯에 배율 넷. [인쇄 Fig. 3c 범례] 곡선은 `C/20, C/10, C/5, C/2, 1C, 2C`이고, 값은 `C/10, C/5, C/2, 1C, 2C` 순으로 놓으면 맞는다(Source Data Fig. 3c 방전 끝 152.1/139.6/108.5/80.4/49.1 [원자료 판독]) [메인 세션 대조 2026-11-30]. [카드 산술] \(152/199=76.4\%\), \(109/174=62.6\%\), \(80/160=50.0\%\), \(49/141=34.8\%\)가 바로 다음 문장의 **76/63/50/35%** [인쇄]와도 일치한다. 140을 C/2 값으로 쓰지 않는다.
- **P2D 입력 불일치:** [인쇄 p.10] A/B/C \(\epsilon_e=0.44/0.35/0.26\) ↔ [인쇄 Table S2] electrolyte fraction **0.49/0.38/0.29**, solid fraction **0.26/0.35/0.44**. [카드 산술] 표의 세 분율 합은 A \(0.25+0.26+0.49=1.00\), B \(0.25+0.35+0.38=0.98\), C \(0.25+0.44+0.29=0.98\)이고, 표의 `Solid fraction` A/B/C **0.26/0.35/0.44**는 본문 \(\epsilon_e\) A/B/C 0.44/0.35/0.26을 거꾸로(C/B/A) 늘어놓은 수열과 같다 [메인 세션 대조 2026-11-30]. A에서 \(0.44^{-2.8}\approx10.0\), \(0.49^{-2.8}\approx7.4\)로 같은 상관식 입력이 아니다. 본문은 \(\tau^2\)인데 표는 `Tortuosity`. 5/19/42를 **기하학적 경로 길이비 \(\tau\)**의 실측으로 입력하면 안 된다. 어느 분율이 실제 계산에 들어갔는지는 COMSOL mph를 받지 않아 [미확인].
- **두께와 조성 매핑:** [인쇄 Table S2] 12/40/130 µm 옆에 `For 3/10/30 mAh/g, Same properties as layer B`라 표기; [인쇄 Fig. 3, S13–S16] 비교 로딩은 **mg/cm²**다. 또 실험의 최박막은 65 wt% CAM이지 B(75 wt%)가 아니다. 계산과 실험을 모든 입력이 같은 재현으로 읽지 않는다.
- **음극 과전압·EIS 단위:** p.5의 “<100 mV” ↔ [판독 Fig. S11] 마지막 극값 약 ±0.11–0.12 V. [인쇄 Fig. S2b,c] 충전 축 Ω cm², 방전 축 Ω. [카드 산술] 지름 4 mm의 명목 면적은 \(\pi(0.2\ {\rm cm})^2=0.126\ {\rm cm^2}\); 양쪽 숫자를 그대로 나누어 저항 증가율로 보고할 수 없다. 임의로 단위를 고쳐 쓰지도 않는다.
- **사이클 표기와 비교 대상:** [인쇄 SI p.16] Fig. S23 캡션 “cycle 29 to 34”, 쪽 그림 안 표지는 **29–33 대 34–38**. Fig. 4c와 Fig. S20도 같은 로딩·정방향 NMC의 2C 값이 [판독] 각각 약 **80 대 110 mAh/g**이지만 배율 단계·사이클 수가 다르다. 두 곡선을 같은 런으로 이어 붙이지 않는다. 원자료로도 다른 셀(C/20 첫 사이클 190.1 ↔ 193.0 · 블록 3 ↔ 5 사이클)이며, 같은 설계 셀 사이의 이 차이(2C 1.32–1.40배)는 셀 간 산포의 증거이기도 하다 [원자료 판독] [메인 세션 대조 2026-11-30].
- **인과의 상한:** 정·역순이 같은 전체 tortuosity라는 것은 **저자의 주장**이다. 측정한 깊이별 굴곡도·접촉면적·층별 공극 분포는 없다. SE를 늘린 층에는 탄소도 늘고 CAM은 줄며, 층순에 따른 프레싱 이력도 바뀔 수 있다. 작동하는 설계와 유일한 미시 원인을 구분한다. P2D의 고-SE층 굴곡도는 경향을 재현하도록 낮췄으므로 그 일치가 별도의 독립 검증은 아니다.
- **일반화 범위:** [인쇄 pp.4, 6–10] 영상은 15–20 °C, 성능은 60 °C; 명목 운전 50 MPa, 성형 300 MPa. 중성자 투과·전기화학과 소성 압밀은 다른 관측이다. 임계전류도 해당 로딩·조성·온도·전압창·전류 단계에서의 용량 급락이지, 단락 전류나 보편 재료 상수가 아니다.

## 12. 참고문헌 — 우리가 더 볼 것

아래 서지는 Ji 논문의 참고문헌 목록 그대로(줄바꿈만 정리); DOI 보충 없음.

- **17.** Bielefeld, A., Weber, D. A., Rueß, R., Glavas, V. & Janek, J. Influence of lithium ion kinetics, particle morphology and voids on the electrochemical performance of composite cathodes for all-solid-state batteries. J. Electrochem. Soc. 169, 020539 (2022) [원문 p.11 렌더] [메인 세션 대조 2026-11-30]. — 공극·입자 형태와 복합층 수송을 연결하는 선례. 정본 카드 있음 → 🔗.
- **18.** Minnmann, P., Quillman, L., Burkhardt, S., Richter, F. H. & Janek, J. Editors’ choice—quantifying the impact of charge transport bottlenecks in composite cathodes of all-solid-state batteries. J. Electrochem. Soc. 168, 040537 (2021). — 반응이 없는 전도 경로 시험과 병목의 정량. 정본 카드 있음 → 🔗.
- **21.** Stavola, A. M. et al. Lithiation gradients and tortuosity factors in thick NMC111-argyrodite solid-state cathodes. ACS Energy Lett. 8, 1273–1280 (2023). — P2D 굴곡도 상관식의 비교 대상; NMC111과 NMC811 구별. 정본 카드 있음 → 🔗.
- **29.** Bradbury, R. et al. Visualizing lithium ion transport in solid-state Li–S batteries using ⁶Li contrast enhanced neutron imaging. Adv. Funct. Mater. 33, 2302619 (2023). — 총 Li 농도와 동위원소 이동이 다른 대비를 만드는 방법.
- **34.** Kim, J. et al. Electrochemical profiling method for diagnosis of inhomogeneous reactions in lithium-ion batteries. Cell Rep. Phys. Sci. 4, 101331 (2023). — 후막 dQ/dV의 비균일 반응·단순 IR 이동 구별. 후보 표가 언급한 2026년 후속 카드와 다른 문헌.

## 13. [미확인] 목록

- 순수 SE 및 복합층의 압력별 질량–부피/기공 곡선, 사용한 각 상의 진밀도, 25% 추산 때 가압 상태, 성형 후 무하중 두께·springback.
- 각 층 실제 투입 질량·충전 높이·성형 후 두께와 공극률, 펀치 속도·유지 시간·벽 마찰, 운송 뒤 실측 stack 압력. 실험 SE/CAM의 입도 분포, 코팅 두께와 층별 접촉면적.
- 층별 국소 이온 플럭스·전도도 실측 및 독립적인 총 tortuosity 비교, 경사·역경사 전극의 operando SOC 지도, 급락의 직접 구조 증거.
- 영상 점확산함수·농도 보정·전선 추출 임계값과 속도 오차, 반복별 원시 불확도. P2D 격자·시간/수렴·CPU 비용과 입력 분율 불일치의 해명.
- AVI와 대표 프레임(이 카드는 [F] 기록만), COMSOL mph(미수령). Source Data는 조건마다 한 셀이라 반복 셀 원자료가 없고, S10 LCO 패널의 원자료도 없다 [메인 세션 대조 2026-11-30].

## 🔗 관련 카드

- [`gandla2026_layered_cathode_degradation_diagnostics_review`](gandla2026_layered_cathode_degradation_diagnostics_review.md) — [F] b28 L420의 후막 진단 인용에서 이 원 연구로. 연결할 때 **전선 직접 영상=균일 후막**, **정·역경사 대조=전기화학+P2D**로 분리하는 것이 정확하다.
- [`kim2026_operando_neutron_thick_nmc811_interior_hotspot`](kim2026_operando_neutron_thick_nmc811_interior_hotspot.md) — 그 카드 L278이 Ji를 ref 20 ‘같은 방법 · 대립 선행’으로 인용(이 논문의 참고문헌은 아님). 그 카드 서술로는 0.5 mA/cm²에서 가장 큰 Li 변화가 LPSCl 계면에서 약 37.5–75 µm 안쪽 띠, 1.0 mA/cm²에서 계면 Li 고갈(전류 의존) — Ji의 ‘막 쪽 먼저’(0.5 mA/cm²)와 위치가 다르다. 같은 현상이라 판정하지 않음 · kim2026 원문은 이 대조에서 보지 않음 [메인 세션 연결 2026-11-30]
- 정본 papers/에 Ji 2025 중복 카드 없음(파일 목록 · DOI · ‘Tongtai’ 검색) [메인 세션 대조 2026-11-30]
- [`bielefeld2019_microstructural_modeling_composite_cathode`](bielefeld2019_microstructural_modeling_composite_cathode.md) — 이 논문 ref 3: 후막의 굴곡도·긴 확산 경로가 이온·전자 수송을 늦춘다는 서론 근거(refs 3–5 · p.1) — 3D 복합 양극 percolation 모델 [메인 세션 연결 2026-11-30]
- [`adeli2019_halide_substitution_boosting_argyrodite`](adeli2019_halide_substitution_boosting_argyrodite.md) — 이 논문 ref 10: 액체를 넘는 SE 이온전도도 예(refs 9–12 · p.2) — 쓴 Li₅.₄PS₄.₄Cl₁.₆와 같은 할라이드 과량 아지로다이트 계열 [메인 세션 연결 2026-11-30]
- [`bielefeld2022_li_kinetics_morphology_voids_fem_composite_cathode`](bielefeld2022_li_kinetics_morphology_voids_fem_composite_cathode.md) — 이 논문 ref 17: 후막 ASSB의 높은 굴곡도·낮은 유효 이온전도도(refs 16–17 · p.2)와 SE가 많을수록 CAM 사이 접촉 손실로 전자 수송이 제한된다는 근거(p.5) [메인 세션 연결 2026-11-30]
- [`minnmann2021_jes_charge_transport_bottlenecks`](minnmann2021_jes_charge_transport_bottlenecks.md) — 이 논문 ref 18: CAM·SE·도전재의 크기·비율·배치 최적화(p.2)와 굴곡도 정의 Δl/Δx(Fig. 3g · p.6) — 비반응 전도 병목 정량의 짝 [메인 세션 연결 2026-11-30]
- [`stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity`](stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity.md) — 이 논문 ref 21: ASSB CAM 비균일 반응(refs 20–21 · p.2)과 P2D의 \(	au^2=\epsilon^{-2.7}\) 비교 상관식(p.10) — 후막 리튬화 기울기 실측 [메인 세션 연결 2026-11-30]
- [`xiao2020_interface_stability_ssb_review`](xiao2020_interface_stability_ssb_review.md) — 이 논문 ref 31: 비표면이 큰 탄소와 닿은 SE 분해 우려(refs 31–32 · p.5) — 탄소나노섬유를 넣은 근거(S10)의 맞은편 [메인 세션 연결 2026-11-30]
- [`banerjee2020_interfaces_interphases_assb_review`](banerjee2020_interfaces_interphases_assb_review.md) — 이 논문 ref 32: 같은 탄소–SE 분해 우려(refs 31–32 · p.5) [메인 세션 연결 2026-11-30]
- [`kato2018_thick_electrode_assb_cycle_tortuosity`](kato2018_thick_electrode_assb_cycle_tortuosity.md) — 후막 전고체 전극의 율속 자료에서 이온 수송 tortuosity factor를 뽑은 대조(이 논문의 참고문헌 아님) — 층순 대조와 함께 볼 두께–율속 기준 [메인 세션 연결 2026-11-30]

<!-- 끝 보고
slug ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode · 카드 약 250줄 · 크롭 첨부로 본 16 / 미첨부 18 · 재크롭 0
INDEX_DEM 절 제안: 압밀 뒤 접촉망 수송·반응 분포 → 후막 graded-z 정/역순 대조(실험+P2D)
서지: 첫 쪽 Nature Communications 16:7667(2025), 후보 no. 1은 첫 쪽 미표기; 7667은 논문 번호, DOI·저자 선두 일치
핵심: 약 180 µm 균일층 막 쪽 선행(Fig. 2d); SE 33→23.5→14 wt%, 2C 용량 균일 대비 171%(Fig. 4); LCO 10.4 mAh/cm² @ 2.25 mA/cm²(Fig. 5)
카드 문제: 원문 p.5 충방전 말바꿈·C/5 누락, p.10 ↔ Table S2 분율·굴곡도·로딩 단위, S11 전압 끝값·S23 사이클 표기 등 §11; 타 카드 오류 미확정
남은 [미확인]: 층별 실측 공극/굴곡도, 탈압 뒤 두께, 급락의 국소 기전
못 한 것: 정본·Source Data·영상 대조, 파일 쓰기·크롭·INDEX·커밋·push 없음(API) — 정본·Source Data 대조는 메인 세션 [메인 세션 대조 2026-11-30]
comparison_vs_ours_DEM: 같은 조성 재고에서 층순을 뒤집고 비반응 전도와 분포 반응을 따로 시험; 무하중 기공 비교는 제외
남의 카드에 넣을 🔗 관련 카드: [Ji et al. 2025 — 균일 후막 전선 직접 영상과 경사층 방향 대조](ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode.md)
의도 대조: 채움 (후속 카드 kim2026 L278이 ‘같은 방법’으로 인용 · kim2026 원문 미대조 [메인 세션 대조 2026-11-30])
-->
