<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `danner2016_thick_electrode_3d_microstructure_resolved_simulation`
본 카드(형식·깊이) = chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md. 본문 PDF p.1–11 ↔ 인쇄 pp.191–201 (인쇄 쪽 = 190 + PDF 쪽). 아래 p.는 PDF 쪽. SI 없음.
[인쇄] = 본문·표·캡션·그림 안 글자, [판독] = 첨부 크롭에서 눈금 사이를 눈으로 보간한 근삿값(눈금·오차는 §3), [카드 산술] = 출처 값과 식으로 계산, [카드 판정/제안] = 논문 결과와 구분한 해석/사용법, [미확인] = 제공된 원문 전체에 해당 정보 없음. 정본 카드 유무는 별도 문제로 ‘정본 확인 못 함 (API)’.
첨부로 본 크롭 = fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png, fig_8.png. 안 본 크롭 = tab_1.png, tab_2.png, tab_3.png. 표 값·식은 각각 본문 PDF p.4 Table 1, p.5 Table 2, p.6 Table 3의 인쇄 내용에서 읽음(표 크롭 판독 아님). 글 층의 mm/µm 혼동은 첫 쪽·그림 축·표 머리의 µm와 대조. 손 크롭·다시 자른 것 없음(크롭은 실행기 몫). -->
# 후막 NMC/흑연 셀에서 이온 길과 전자 길의 병목은 다른 곳에 생긴다 — 방전 때 NMC 집전체 쪽 전해액이 고갈되고, 큰 도전층 결손은 집전체에 가까울수록 전압을 떨어뜨리며, 급속 충전 때 흑연의 석출 가능 영역은 음의 과전압만으로 정해지지 않는다 — Danner · Journal of Power Sources · 2016

> slug `danner2016_thick_electrode_3d_microstructure_resolved_simulation` · DOI `10.1016/j.jpowsour.2016.09.143` · type `실험 대조 + Newman 1+1D 체적평균 모델 + BEST 3D 미세구조 해상 등온 유한체적 전기화학 (액체전해질 Li-ion, DEM 아님)` · PDF `bf1783bc-104._Thick_electrodes_for_Li-ion_batteries_A_model_based_analysis.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Thick electrodes for Li-ion batteries: A model based analysis
> **저자 · 소속**: Timo Dannerᵃᵇ* · Madhav Singhᶜ · Simon Heinᵃᵇ · Jörg Kaiserᶜ · Horst Hahnᵇᶜ · Arnulf Latzᵃᵇᵈ. ᵃ Institute of Engineering Thermodynamics, German Aerospace Center (DLR), Pfaffenwaldring 38-40, 70569 Stuttgart, Germany; ᵇ Helmholtz Institute Ulm for Electrochemical Energy Storage (HIU), Helmholtzstraße 11, 89081 Ulm, Germany; ᶜ Karlsruhe Institute of Technology (KIT), Institute of Nanotechnology, Hermann-von-Helmholtz Platz 1, 76344 Eggenstein-Leopoldshafen, Germany; ᵈ Institute of Electrochemistry, University of Ulm, Albert-Einstein-Allee 47, 89081 Ulm, Germany. *교신 Timo Danner. *Journal of Power Sources* **334** (2016) 191–201 · DOI `10.1016/j.jpowsour.2016.09.143` [인쇄 p.1].
> **이웃 카드 (링크만)**: [`lee2026_li_underlayer_primer_free_dry_prelithiated_thick_anode`](lee2026_li_underlayer_primer_free_dry_prelithiated_thick_anode.md) · [`park2020_digitaltwin_assb_foundational`](park2020_digitaltwin_assb_foundational.md)
> **절대값 전이**: 안 된다 — 여기서 이온은 액체가 찬 기공을, 전자는 활물질·도전층을 지난다. 성형된 황화물 고체전해질의 접촉 저항·압력별 기공·항복값은 없고, 옮길 것은 **두 수송 경로를 따로 해석하고 같은 위치에서 비교하는 방법**이다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**후막의 용량이 왜 떨어지는지 알아보려면 셀 전압만 보지 말고, 전해질 농도가 바닥나는 위치와 전자 전류가 저전도 입자로 우회하는 위치를 구별해야 한다.** 이 논문은 전자를 막는 결함을 *크기와 위치를 따로 바꾸어* 넣고, 이온 수송은 실제 전압 곡선과 두께 방향 농도장으로 점검한 선례다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 후막 농도 기울기가 용량 손실로 이어지는가? | NMC 반쪽 셀의 C/2 리튬화에서 집전체 가까운 넓은 영역의 액상 Li⁺ 농도가 거의 사라진다는 **계산 결과**. 같은 속도에서 후막 완전 셀도 방전 용량이 크게 줄어든다는 **측정 결과**. | [인쇄] p.6 §§4.1–4.2; [판독] Fig. 4b, §3-5 |
| 불균일 전류의 직접 근거는? | 이상적 피복에서는 전자 전류가 거의 모두 고전도 표면층을 따라간다. 피복을 넓게 없애면 일부 전류가 저전도 NMC 내부로 들어간다. 이 결함이 집전체에 가까우면 전압 손실이 더 크다. | [인쇄] p.7–8 §4.3, Fig. 5; Fig. 6은 전류가 아니라 **SOC** |
| BEST 수송식의 근거로 쓸 수 있는가? | 같은 반응을 1+1D에서는 단위체적당 계면 면적을 곱한 생성항으로, 3D에서는 실제 상 경계에서의 유속으로 넣는다. 물질·전하 보존식을 나란히 제시한다. | [인쇄] p.3–5 식 (3)–(4), Table 2 식 (6)–(19) |
| 평균 음극 전위가 석출 위험의 충분한 지표인가? | 아니다. 국소 석출 과전압이 음수여야 하고, 그 자리에 액상 Li⁺도 공급되어야 한다. 급속 충전에서 두 조건의 교집합은 흑연/분리막 계면 가까이에 치우친다. | [인쇄] p.9 식 (5), Fig. 7; p.10 Fig. 8 |
| 기공 또는 접촉을 **어떻게 만들었는가**까지 설명하는가? | 기하를 영상에서 가져오거나 가상으로 만든 뒤 고정한다. 구조를 누르고 압력을 빼서 기공·접촉이 생기는 과정은 계산하지 않는다. | [인쇄] p.3 §3.1; [카드 판정] |

⛔ **전압은 측정과 비교했지만 국소 농도·전류·SOC는 계산장이다.** NMC 양극의 피복 결손을 건식 음극 언더레이어 실험으로, 액상 Li⁺ 농도 고갈을 고체전해질 접촉 단절로, 석출의 열역학적 필요조건을 석출량이나 급사의 증명으로 인용하면 안 된다.

## 0-1. ★ 고른 의도 대조

후보 표 N-104의 의도: **수송 (후막) — “후막 농도 기울기 · 불균일 전류” (lee2026_li) · park2020_digitaltwin 셀 모델 (BEST 계열) 수송식의 출처 [19]**.

| 의도의 문장 · 가리킨 곳 | 판정 | 원문 위치 · 값 · 조건 · 2차 인용 대조 |
|---|---|---|
| “후막 농도 기울기” — b24 · Lee L374 | **채움** | [인쇄] p.6 §4.1: 320 µm NMC, C/2 리튬화, 집전체 인접 기공의 Li⁺ 고갈. Fig. 3b는 **별개의 흑연/Li 반쪽 셀**, Fig. 8c는 **완전 셀 1C 충전·4.05 V**의 농도장이다. 제공된 Lee 서지의 저자·권·쪽이 p.1과 맞고, 제목은 누락일 뿐 다른 논문을 뜻하지 않는다. |
| “불균일 전류” — 같은 행 | **채움, 상과 방향을 명시해야 함** | [인쇄] Fig. 5 상단 p.8: 두꺼운 NMC 반쪽 셀, C/10, \(2\cdot10^4\) s, 균일 피복 ↔ L2 결손의 **고체 전류밀도**. Fig. 6에서는 SOC 전선이 집전체 쪽부터 진행한다. 실제 언더레이어·프리리치에이션·건식 공정의 전류 측정이 아니다. |
| “Park 셀 모델 (BEST 계열) 수송식의 출처 [19]” — b30 · Park L880 | **원식 채움 / 인용 대응 일부** | [인쇄] p.4–5 §3.3, Table 2 오른열은 명시적으로 **BEST (3D)**, 왼열은 **1+1D**. Danner가 인용한 상세 유도는 이 논문의 [8,10]; **Park 쪽 [19]**와 **Danner 자체의 [19]**(응력에 관한 다른 논문, p.11)는 구별한다. 제공된 후보 행 이상의 Park 식·기호·계수별 일치 여부는 대조할 수 없다. |
| 공통 측정 조건 | **가압 상태 비교 대상 아님** | [인쇄] p.2–3, p.5–6: NMC(111)/흑연·액체전해질, 등온 계산. 마른 NMC 전극의 전도도 실험만 Ni 사이에 물려 측정. 그 클램프 압력, 성형 압력, 탈압 전후, 수치 온도, 진밀도 기준은 [미확인]. |

## 1. 한 줄 요약

얇은 반쪽 셀로 반응 속도를 정하고 후막 반쪽·완전 셀로 시험한 결과, **평균 전압을 설명하는 데는 1+1D가 유용하지만, 어느 부분이 먼저 반응하고 어느 경로가 끊기는지는 같은 미세구조에서 농도·전위·SOC를 함께 풀어야 보였다** [인쇄 p.3–10; Fig. 2–8].

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Timo Danner, Madhav Singh, Simon Hein, Jörg Kaiser, Horst Hahn, Arnulf Latz | *Journal of Power Sources* 334 (2016) 191–201 | `10.1016/j.jpowsour.2016.09.143` | NMC(111) 양극, 인조 흑연 음극, 액체전해질, 바인더·도전재; 반쪽 셀의 상대극은 Li 금속 | 전기화학 실험·영상 기반/가상 전극·등온 연속체 전기화학 모델의 비교 [인쇄 p.1–5] |

- [인쇄 p.1] 접수 4 June 2016, 수정 30 August 2016, 승인 24 September 2016, 온라인 12 October 2016. 키워드: Li-ion batteries · Continuum modeling · Micro-structure resolved simulation · Thick electrodes.
- 후보 표·queue의 권·쪽·DOI·제목은 있는 범위에서 원문과 일치. queue의 `Author: Timo Danner`는 전체 저자열이 아니다. slug는 설명용 식별자이며 제목으로 바꾸어 인용하지 않는다.
- 정본 확인 못 함 (API). 제공된 메인 기록은 DOI 검색 0건, 후보 당시 `danner*` 파일 없음, “Danner”가 다른 논문 인용에도 등장한다는 것까지다. 메인 세션 확인: 정본 papers/에 중복 카드 없음(파일 목록 · DOI · 제목) [메인 세션 대조 2026-11-30].

## 3. 핵심 수치

### 3-1. 같은 이름의 ‘두께’라도 다른 시편이다

**아래 표 전체 [인쇄 p.4 Table 1]**. \(x\)가 두께 방향. \(a^v\)는 단위 전극 체적당 표면적, \(\beta\)는 Bruggeman 지수다. 전도도 열의 인쇄 기호는 \(\kappa_{\rm eff}\); 값의 물리적 대상은 p.5 §4.1의 **전극 전자 전도도**와 대조해 읽어야 한다.

| 재구성 | x/y/z (µm) | x/y/z (voxel) | \(a^v\) (m⁻¹) | 유효 전도도 (S m⁻¹) | \(\beta\) |
|---|---|---|---:|---:|---:|
| NMC 70 µm | 69.6/94.7/94.7 | 47/64/64 | 238065 | 1.07 | 2.26 |
| NMC 320 µm | 319.7/94.7/94.7 | 216/64/64 | 235370 | 0.99 | 2.23 |
| 흑연 70 µm | 69.6/94.7/94.7 | 47/64/64 | 116458 | 10.67 | 2.01 |
| 흑연 85 µm | 85.8/102.1/102.1 | 58/69/69 | 110660 | 9.49 | 1.86 |
| 흑연 320 µm | 319.7/94.7/94.7 | 216/64/64 | 105548 | 10.16 | 1.85 |
| 흑연 345 µm | 344.8/102.1/102.1 | 233/69/69 | 105548 | 10.00 | 1.87 |

- [인쇄 p.3–4 §3.1, Table 1] 최종 정육면체 voxel 한 변 **1.48 µm**. [카드 산술] 얇은 NMC 영역 \(47\times64^2=192\,512\), 두꺼운 NMC 영역 \(216\times64^2=884\,736\), 완전 셀용 두꺼운 흑연 영역 \(233\times69^2=1\,109\,313\) voxel. **입자 개수·전체 셀 자유도·입자별 속도장 수가 아니다.**
- [인쇄 p.6 Table 3] 실험/모델의 반쪽→완전 셀 기하: NMC 두께 70/320→70/320 µm, 흑연 70/320→85/345 µm, 분리막 200→30 µm. 면적 NMC 0.95→25 cm², 흑연 0.95→29.16 cm², 분리막 1.1→33.64 cm². 완전 셀에서 흑연을 크게 한 것은 전극 용량 균형과 가장자리 효과 때문이다(p.3). 이 cm² 면적과 위의 계산 단면을 혼동하지 않는다.

### 3-2. 무엇이 측정·계산·맞춤 값인가

| 대상 | 값 · 근거 |
|---|---|
| NMC OCV | [인쇄 p.2 식 (1), Fig. 1] 70 µm 전극 대 Li, 3회 충방전 뒤 SOC를 2.5%씩 변화시키고 30 min 휴지 후 기록, 역방향도 반복. \(s=\mathrm{SOC}\)일 때 \(U=7.9760-5.5419s+5.2824s^{1.0700}-1.0556\,10^{-4}\exp(124.7407s-114.2593)-4.0446s^{0.0766}\) V. 4.2 V 위는 외삽; 양 끝 급경사는 입자가 완전히 차거나 빌 때의 계산 안정화용. |
| 건조 NMC 전극 **측정** ↔ 모델 설정 | [인쇄 p.2–3 §2, p.5 §4.1] 지름 11 mm 디스크를 Ni 전극 두 개 사이에 물리고 Gamry potentiostat interface 1000으로 5 kHz AC 임피던스 측정. 70/320 µm에서 각각 **0.6/1.89 S m⁻¹**. 계산은 두 값 사이 **약 1 S m⁻¹**를 목표로 표면층을 **17.1 S m⁻¹**로 조정. NMC 자체 **0.023**, 탄소 및 흑연 **100 S m⁻¹**. 두 실험값 차이의 원인으로 접촉저항 또는 바인더·도전재 불균일을 제시했으나 분리 측정하지 않았다. |
| 전해질 | [인쇄 p.6 Table 3] \(c_e^0=1000\) mol m⁻³, \(\kappa=0.98\) S m⁻¹, \(t_+=0.4\), \(D_e=2.72\times10^{-10}\) m² s⁻¹, 열역학 인자 \(1+\partial\ln f_e/\partial\ln c_e=2.191\). 평균 모델의 대표 \(\beta\): NMC/분리막/흑연 **2.25/1.5/2.0**. Table 1의 개별 기하 값과 다르다. |
| 활물질 | [인쇄 p.5–6 §4.1, Table 3] NMC/흑연의 \(R_p=5.5/12\) µm, \(D_s=2.0\times10^{-15}/3.9\times10^{-14}\) m² s⁻¹, \(c_s^{\max}=36224/23204\) mol m⁻³, \(\alpha=0.5/0.5\), \(\sigma_{\rm eff}=1.0/10.6\) S m⁻¹. NMC \(c_s^{\max}\)는 **주어진 전위창 안**의 가역 저장량에서 얻음. 흑연 OCV는 Safari 등 [27]. |
| 속도 계수 | [인쇄 p.3 식 (3), p.5–6 Table 3, p.10 기호표] \(i_{00}=5.06\times10^{-6}/3.67\times10^{-6}\) m²·⁵ mol⁻⁰·⁵ s⁻¹ (NMC/흑연). 전자는 **얇은 NMC 반쪽 셀 곡선**에 1+1D로 맞췄다. \(D_s\)는 계단식 충전·완화 모사로 정한 값과 [35] 값이 맞는다. \(i_{00}\)는 표에서의 속도 계수이지 특정 SOC의 \(i_0\) (A m⁻²) 자체가 아니다(§11). |
| 체적 분율 | [인쇄 p.6 Table 3] NMC 전극: \(\varepsilon_e=0.383,\ \varepsilon_{\rm NMC}=0.4900,\ \varepsilon_{\rm Graph}=0.0435,\ \varepsilon_{\rm Filler}=0.0408,\ \varepsilon_{\rm PVDF}=0.0427\). 흑연 전극: \(0.4766\) (액상), \(0.4600\) (흑연), \(0.0309\) (Filler), \(0.0325\) (PVDF). 분리막 액상 0.8→0.5, Filler 0.2→0.5 (반쪽→완전 셀). [카드 산술] 각 전극 열의 합 = 1.0000. **전해액이 들어가는 기공**이며 고체전해질의 잔류 공극이 아니다. |
| 전기화학 대조 조건 | [인쇄 p.6 §4.1] 방전 방향 C/10, C/5, C/2 각 5사이클; 충전은 C/10 고정. 방전 방향은 NMC의 리튬화, 흑연의 탈리튬화. NMC 반쪽·완전 셀 3–4.2 V, 흑연 반쪽 셀 5 mV–2.0 V. Fig. 7의 충전율 변화는 **별도의 계산 실험**이다. |

### 3-3. Fig. 1–2 — 무엇에 맞췄고 어디서 빗나가는가

아래 **[판독]**은 첨부 그림의 기호 중심·곡선 무릎·표시창 경계를 가까운 눈금에 내린 눈대중 값이다. 오차는 보간의 어림 폭이지 시편 산포가 아니다. Fig. 2의 색 순서는 별도 표시가 없으면 **C/10(파랑), C/5(주황빨강), C/2(노랑)**. 원은 탈리튬화, 삼각은 리튬화, 색 실선은 범례의 “Sim. 1D”(본문의 1+1D), 색 점선은 3D, 별도의 검은 점선은 기준 OCV다 [인쇄 p.4 Fig. 2].

| 그림 · 눈금 / 판독 오차 | 그림을 읽은 결과 |
|---|---|
| Fig. 1 p.2 · SOC 0.2, 전압 0.2 V / 약 ±0.01 SOC, ±0.02 V | [판독] 회색 외삽점은 (SOC, V) ≈(0.03, 4.53)에서 측정 시작점 ≈(0.23, 4.18)으로 이어진다. 측정 두 방향은 ≈(0.40, 4.00), (0.60, 3.84), (0.80, 3.74), (0.98, 3.65) 부근에서 거의 겹친다. 오른쪽에서 파란 맞춤선만 급락한다. **양 끝 급경사를 측정된 상전이로 읽지 않는다.** |
| Fig. 2a p.4 · 70 µm NMC · 0.5 mAh, 0.2 V / ±0.05 mAh, ±0.03 V | [판독] 하강하는 삼각 계열의 저전압 끝은 ≈2.31/2.25/2.13 mAh, 상승하는 원 계열의 4.2 V 끝은 ≈2.4/2.3/2.2 mAh. 양 방향 곡선군은 약 0.9–1.2 mAh, 3.8–3.85 V 부근에서 교차. 얇은 전극에서는 속도를 바꿔도 끝점 이동이 작다. 이 패널은 NMC 속도 계수의 **맞춤 대상**이기도 하다. |
| Fig. 2b p.4 · 70 µm 흑연 · 0.5 mAh, 0.2 V / ±0.05 mAh, ±0.02–0.03 V | [판독] 약 0.5 mAh에서 두 방향 모두 0.1–0.2 V대, 약 1.0 mAh에서 탈리튬화 C/2가 ≈0.18–0.20 V로 저율의 ≈0.14–0.16 V보다 높다. 원/모델의 상승 무릎은 약 1.6–1.8 mAh에서 높은 속도부터 먼저 나타나고, 하강 삼각 계열 끝은 ≈1.7–1.8 mAh. 위쪽 축이 잘려 있어 이 패널의 상단을 2 V 종점으로 쓰지 않는다. |
| Fig. 2c p.4 · 320 µm NMC · 2 mAh, 0.2 V / ±0.15–0.25 mAh, ±0.03 V | [판독] 실험 리튬화 하단 ≈9.0/8.7/**5.6** mAh. C/2 계산은 실선 ≈7.2, 점선 ≈7.8 mAh까지 가며 **둘 다 과대예측**. 저율 계산은 대략 10–11 mAh. 상승 원 계열의 상단도 저율 ≈9에서 고율 ≈5.5 mAh로 이동한다. 속도에 따른 손실 방향이 맞는 것과 실제 사용 가능 용량이 맞는 것은 다르다. |
| Fig. 2d p.4 · 320 µm 흑연 · 2 mAh, 0.2 V / ±0.2–0.3 mAh, ±0.03–0.05 V | [판독] 탈리튬화 원이 약 1 V에 이르는 용량은 ≈8.6/8.1/5.5 mAh; 특히 C/2는 약 4 mAh에서 이미 0.5 V 안팎인데 계산은 아직 낮은 전압 가지에 있고, 계산의 급상승은 ≈7.5–8 mAh. 리튬화 하강 끝은 세 계열이 대략 6–9 mAh 범위. **빠른 탈리튬화 실험의 조기 분극**이 가상 흑연 구조에서 충분히 재현되지 않는다. |

**저자 해석과 근거의 강도.** [인쇄 p.6] 후막 NMC 계산에서 집전체 측 \(c_e\)가 거의 사라져 C/2 손실이 커진다. 실험과 계산 사이의 추가 손실에는 바인더의 표면·경로 차폐와 도전재의 불완전 연결을 제안한다. 로딩 편차는 실험 재현성을 이유로 가능성이 낮다고 판단한다. 이 셋을 실측해 손실률로 분해한 것은 아니다. 이론 최대 용량과 실용 최대 용량으로 각각 정규화하면 일치가 좋아진다는 원문 설명도 **절대 용량 검증을 대신하지 않는다**.

### 3-4. Fig. 3 — 흑연 반쪽 셀에서 수송 저항을 일부러 키운 시험

[인쇄 p.6–7 §4.1, Fig. 3] 320 µm 흑연, C/2 탈리튬화, **1+1D**. \(\beta=2.0,2.2,2.4,2.6,2.8,3.0\)을 바꾼다. \(\varepsilon_e<1\)이므로 \(\varepsilon_e^\beta\)가 줄어 유효 액상 수송이 나빠진다.

| 패널 | 직접 판독과 해석 |
|---|---|
| Fig. 3a · 눈금 2 mAh, 0.2 V; ±0.15 mAh, ±0.03 V | [판독] 초기에 약 0.33 V로 모이는 상승 가지가 갈라진다. \(\beta=2.0/2.2/2.4\)의 끝은 모두 ≈7.8–8.0 mAh인 반면 2.6/2.8/3.0에서는 ≈**6.7/5.3/4.4 mAh**에서 거의 수직 상승한다. 높은 세 지수에서 수직 구간 직전 전압은 ≈0.58–0.68 V. \(\beta\ge2.6\)에서 두드러진다는 것은 [인쇄 p.6], **실제 전극의 지수가 2.6이라는 측정은 아니다**. |
| Fig. 3b · 눈금 100 µm, 0.5 mol L⁻¹; ±10 µm, ±0.08 mol L⁻¹ | [판독] 흑연 집전체 측 \(x\approx0\)에서 여섯 곡선은 ≈2.1–2.7 mol L⁻¹(최고가 꼭 최대 \(\beta\)인 것은 아님). 흑연/분리막 경계 \(x\approx320\) µm에서 ≈0.45–0.70, Li 금속 앞 \(x\approx520\) µm에서 낮은 지수 계열은 ≈0.1–0.25, 높은 지수 계열은 거의 0. **고갈 위치는 Li 금속 앞**이다. Fig. 2c에서 설명한 NMC 집전체 쪽 고갈과 다르다. |

[인쇄 p.3 §3.2, p.6 §4.1] Li 박을 무한 저장소, \(i_0=10\) A m⁻² 상수로 둔 데서 전압 급상승의 모양이 나온다. \(i_0\)를 Li⁺ 농도에 비례시킨 시험은 상승이 더 매끈하지만 정성 방향은 같았다. 흑연 반쪽 셀에서는 작은 Li 박 반응 면적 때문에 그 계면의 전하전달 저항도 상당하다. NMC의 더 낮은 공극률·더 굴곡진 경로에서는 전극 내 수송 저항이 상대적으로 커 이 효과가 작다. **반쪽 셀 저항을 전부 시험 전극의 저항으로 귀속시키면 틀린다.**

### 3-5. Fig. 4 — 완전 셀로 넘겼을 때

[인쇄 p.6–7 §4.2, Fig. 4] NMC/흑연, 왼쪽 얇은 셀, 오른쪽 두꺼운 셀. 실험 원은 충전, 삼각은 방전이다. 색은 방전율 조건이므로 이 그림을 서로 다른 속도의 충전 시험으로 읽지 않는다.

- **Fig. 4a** [판독 p.7; x 눈금 20 mAh, y 0.2 V; ±1 mAh, ±0.03 V]: 3 V에 닿는 방전 삼각의 용량은 C/10·C/5·C/2에서 ≈**51/48/45 mAh**. 상단 충전 원은 ≈53/50/49 mAh 부근. 모델 하강 가지들은 ≈51–58 mAh까지 이어져 대체로 실험보다 오른쪽이다. 중간부 약 24–28 mAh, 3.75–3.82 V에서 양 방향 곡선이 만난다.
- **Fig. 4b** [판독 p.7; x 눈금 100 mAh, y 0.2 V; ±3–5 mAh, ±0.03 V]: 방전 삼각의 하단은 C/10·C/5·C/2에서 ≈**232/221/105 mAh**. 상단 충전 원은 각각 ≈240–245/225–232/105–111 mAh. C/2 방전 **실선**은 ≈133 mAh에서 3 V에 이른다. [카드 산술] 이 패널의 실험 C/2 대 C/10 방전 용량비 ≈\(105/232=0.45\); 얇은 셀에서는 ≈\(45/51=0.88\). 그림의 서로 다른 절대 용량 축을 그대로 겹치는 것보다 두께 효과가 명확하다.
- [인쇄 p.6–7] 저자는 완전 셀의 **정성적** 재현을 주장한다. 고율에서 액상 수송 한계로 허용 시간 간격이 매우 작아져 **계산을 방전 도중 중단**했다. 없는 3D 종점을 실선이나 측정 종점으로 채워 넣으면 안 된다. “C/5보다 훨씬 큰” 고출력에 부적합하다는 평은 **이 설계**에 대한 저자 판단(p.6)이지 모든 후막의 임계율은 아니다.

### 3-6. Fig. 5–6 — 도전재 결손: 크기, 집전체로부터의 거리, 반응 순서

[인쇄 p.7–9 §4.3, Fig. 5–6] 기준은 모든 NMC 입자가 전도성 표면층을 가진다는 가정이다. 결함 영역에서는 입자를 없애거나 기공을 막지 않고 **고전도 표면층만 없앤다**. 두께 방향 길이 76 voxel 고정, 단면 한 변 S/M/L/full = 40/50/60/64 voxel. 위치 1이 분리막 쪽, 4가 집전체 쪽. 위치 간 결함 영역은 일부 겹친다. Fig. 5 상단은 같은 C/10, \(2\cdot10^4\) s의 균일 ↔ L2 전류 분포로 색 막대는 **High/Low만** 있다. A m⁻² 수치 분포는 [미확인].

| 그림 | [판독] 특징점 (Fig. 5 x 눈금 2 mAh, y 0.2 V; 약 ±0.1–0.25 mAh, ±0.03–0.05 V) |
|---|---|
| Fig. 5a p.8 · 위치 4, C/10, 크기 변경 | optimal/S/M은 거의 겹친다. 약 6 mAh에서 이 셋은 3.7 V대, L은 약 3.45–3.5 V, full은 약 3.3–3.4 V. 약 10 mAh에서는 L ≈3.3 V, full ≈3.1 V까지 벌어지지만 3 V 종점은 모두 ≈10.5–10.6 mAh 부근이다. **저율에서는 용량보다 전압에 결함이 먼저 보인다.** |
| Fig. 5b p.8 · 위치 4, C/2 | optimal/S/M은 약 4 mAh에서 ≈3.65 V, 약 6 mAh에서 ≈3.56 V, 그림 하단 **3.4 V**에서 ≈7.5 mAh. L/full은 같은 하단에 약 0.2–0.4 mAh 만에 닿는다. 이 패널의 3.4 V 가시 범위를 시험 공통 하한 3 V로 바꾸어 종점 용량이라고 하면 안 된다. |
| Fig. 5c p.8 · L, C/10, 위치 변경 | 약 8 mAh에서 optimal 및 위치 1–3은 대략 3.6–3.7 V, 위치 4는 ≈3.4 V. 위치 2는 ≈8–9 mAh에서 무릎이 생기고 위치 3보다 아래로 내려간다. 종점은 모두 ≈10.6 mAh. 결함 **위치 4**가 가장 큰 지속적인 전압 손실을 보인다. |
| Fig. 5d p.8 · L, C/2 | optimal은 ≈7.5 mAh, 3.4 V까지 이어진다. 위치 1·2·3·4의 **보이는 선 끝**은 각각 대략 (2.2 mAh, 3.60 V), (0.9, 3.59), (0.7, 3.54), (0.35, 3.40). 일부 선은 표시창 안에서 끊긴다. 저자가 수치 불안정에 의한 조기 중단을 밝히므로 이 좌표가 모두 방전 완료점인 것은 아니다. |
| Fig. 6 p.9 · L2, C/10, SOC(a–d)와 시간 곡선 | [판독; 삽도 x 눈금 \(10^4\) s, y 0.2 V; ±\(0.1\times10^4\) s, ±0.04 V] a≈(2.0×10⁴ s, 3.69 V), b≈(2.8×10⁴, 3.63), c≈(3.3×10⁴, 3.39–3.43), d≈(3.65×10⁴, 3.15). [인쇄] SOC 색 눈금 0.2–1.0. a→b에서 먼저 붉어지는 쪽은 전기적으로 연결이 좋은 집전체 측, c에서 전압 단차와 함께 반대쪽이 따라가고 d에서는 거의 전부 리튬화된다. |

**관찰과 인과를 나누면:** 위치에 따른 SOC 순서와 전압 단차는 **계산에서 관찰**된다. 저자 설명은 균일 피복의 분리막→집전체 리튬화 전선과 달리 L2에서는 집전체 쪽이 먼저 차고, 이후 전류가 저전도 NMC를 통과해야 하므로 옴 손실이 증가한다는 것이다 [인쇄 p.8]. **활물질 상변태를 넣지 않고도 계단형 전압이 나왔다.** 작거나 중간인 결함에 강하다는 결론은 유한 단면·해당 피복 모델·시험 속도에 한정한다. 중간 결함의 물리 치수에는 원문 내부 불일치가 있다(§11).

### 3-7. Fig. 7–8 — 석출 과전압과 이온 공급의 교집합

[인쇄 p.9 식 (5)] \(\eta_{\rm pl}=\phi_{\rm Li}-\varphi_e-U_{\rm Li}^0=\Delta\phi<0\). \(U_{\rm Li}^0=0\) V, 금속 Li의 전도도가 높아 \(\phi_{\rm Li}=\phi_s\)로 놓는다. 이는 **석출 반응의 국소 열역학적 필요조건**이다. 저자는 여기에 **그곳 전해액에 Li⁺가 남아 있는지**를 겹쳐 본다. 음의 영역의 부피로 석출량을 계산한 것이 아니다.

- **Fig. 7** [인쇄 p.9]: 후막 완전 셀을 C/5로 방전한 뒤 충전율을 바꾼 계산. 가로축 인쇄 단위는 **mAh m⁻²**이며 §11의 단위 의문을 남긴다. 점선은 4.2 V 상한, 색 띠는 *그 색의 충전율에서* 국소 \(\eta_{\rm pl}<0\)가 가능한 구간이지 그 아래·위 모든 전압에서 석출한다는 면적도가 아니다.
- **Fig. 7 판독** [판독 p.9; x 눈금 20 축단위, y 0.2 V; ±1–2 축단위, ±0.03 V]: 4.2 V 점선과의 교점은 C/10≈80, C/5≈74, C/2≈59, 1C≈32, 2C≈18. C/2의 가느다란 띠는 x≈60–61, 즉 **자기 곡선의 상한 초과**에 있다. 1C 보라 띠는 대략 18–32, 2C 초록 띠는 약 6–18에서 보인다. C/10·C/5에는 해당 띠가 없고 5C는 범례는 있으나 독립된 곡선·띠의 끝점을 신뢰성 있게 나눠 읽기 어렵다. 고율일수록 컷오프 안에서도 조건을 만족하는 구간이 생긴다는 것이 확실한 결론이다.
- **Fig. 8** [인쇄 p.9–10; 1C 충전, 셀 전압 4.05 V]: (a) \(\Delta\phi\) 색 눈금 0에서 −0.0300 V, 간격 0.0075 V; (b) SOC 0–1, 간격 0.25; (c) \(c_e\) 0–3.00 mol L⁻¹, 간격 0.75. [판독: 색띠 대응, 약 한 눈금 오차] 흑연 집전체 쪽은 (a)의 0 쪽 색, 분리막 인접부는 대략 −0.015∼−0.030 V 색이 섞인다. (b)는 같은 두께를 따라 낮은 SOC 색(대략 0–0.25)에서 높은 색(대략 0.75–1)으로 간다. 밝은 빨강 실 모양은 바인더·비연결 입자이지 고SOC 활물질이 아니다. (c)는 흑연 내부의 하단 색에서 분리막·양극을 거쳐 NMC 집전체 쪽의 약 2.25–3 mol L⁻¹ 색으로 바뀐다. 색 범위 밖 값이나 각 색의 체적분율을 복원할 수는 없다.
- [인쇄 p.9] **충전 말기**에는 전극의 거의 절반이 음의 과전압 조건을 만족한다는 서술이 있다. 이는 **4.05 V 순간 그림을 적분한 비율이 아니다**. 분리막에서 음극 안쪽으로 불과 수 µm만 들어가도 \(c_e\)가 매우 낮아 실제 공급 가능 영역은 좁다. 실험 충전율은 전부 C/10이어서 모델은 그 실험의 Li 석출설을 지지하지 않는다. 몇 사이클 뒤 급격한 성능 상실의 원인은 미결이다.

## 4. ★ 방법

### 4-1. 구조·실험·계산의 순서

1. **NMC 구조 선택** [인쇄 p.3 §3.1]. 실험 시편 자체의 후막 단층촬영이 아니다. 조성·공극률·입도분포가 비슷한 Ebner 등 [22]의 공개 synchrotron X-ray tomography(원 영역 약 **700×700×70 µm**)를 GeoDict에 넣었다. 수송 성질이 대략 등방인 것을 확인하고 **90° 회전**해 긴 방향을 두께로 사용한 뒤 계산량을 줄이려 조대화했다. 따라서 실제 건조·캘린더링 후막의 두께 방향 이방성을 재현했다는 증거는 아니다.
2. **보이지 않는 상을 넣는 규칙** [인쇄 p.3, p.5]. 바인더는 영상에서 분해되지 않아 정해진 질량 비율만큼 **이웃 활물질 간격이 작은 곳**에 놓고 인접 상에 대해 no-flux. 활물질 \(d\approx11\) µm와 탄소입자 \(d\approx100\) nm를 같은 격자에서 개별 해상하지 않는다. 탄소 대신 **높은 전자 전도도의 연속 활물질 표면층**을 쓰며 그 층에서는 Li·전자 수송이 이어진다. 실제 탄소 나노입자의 독립적인 확산·접촉 네트워크를 푼 것이 아니다.
3. **흑연 구조** [인쇄 p.3]. tomography가 없어 공급자 자료·SEM [1]을 토대로 평균 지름 **24 µm**인 인조 흑연을 크기·형상 분포가 있는 **볼록 다면체**로 생성. 바인더 배치는 NMC와 같은 규칙. 완전 셀에서는 흑연 면적·두께를 늘리고 NMC 측면에 절연 하우징에 해당하는 영역을 둔다. 형상·격자·실제 셀 면적은 §3-1, 용량 균형 결과는 Table 3.
4. **실험 입력과 대조** [인쇄 p.2–3, p.5–6]. 70/320 µm 전극의 반쪽·완전 셀; OCV·5 kHz 건조 전도도·장치·시편 치수는 §3-2. 전극 제조와 사이클링 상세는 [1]로 넘긴다. 금형·충전 높이·롤 지름·압축 벽 재료를 제시한 압밀 실험은 없다. **Ni는 전도도 시험의 전극**이다.
5. **빠른 모델 → 상세 모델** [인쇄 p.3–5 §§3.2–3.3]. Matlab에 1+1D 방정식과 비선형 최소제곱을 구현, 얇은 반쪽 셀 자료로 NMC 속도 계수를 구한다. 실제 기하의 유효 수송 계수·비표면적은 GeoDict로 계산해 평균 모델에도 반영. 동일한 계면 반응을 BEST의 **등온 3D 유한체적법**으로 계산한다. BEST는 DLR/HIU·Fraunhofer ITWM 공동 개발, CoRheos 기반. 비용은 1+1D 완전 충방전이 데스크톱에서 **수 초–수 분**, 후막 완전 셀 3D가 Ulm Justus 클러스터 **4 processors에서 약 1일**. 기계 접촉 모델 비용이 아니다.
6. **검증과 가설 시험 분리** [인쇄 p.5–9]. Fig. 2 얇은 전극 적합/반쪽 셀 비교 → 후막·Fig. 4 완전 셀 비교 → Fig. 3의 수송 저항 민감도, Fig. 5–6 인위적인 표면층 결함, Fig. 7–8 고율 충전 위험 예측. 마지막 세 종류는 현장 측정값과 국소장을 일대일 검증한 시험이 아니다.

### 4-2. BEST/1+1D 수송식 — Park 카드에 연결할 핵심

아래는 [인쇄 p.3–5 식 (2)–(4), Table 2 식 (6)–(19)]의 물리량별 대응. \(c_e,c_s\)는 각각 전해질과 고체의 Li 농도, \(i_e,i_s\)는 상별 전류밀도, \(i_{se}\)는 계면 Faradaic 전류밀도, \(a^v\)는 반응 계면적/체적이다.

| 과정 | 1+1D: 두께 \(x\) + 대표 입자의 반지름 \(r\) | BEST: 상마다 공간이 따로 있는 3D |
|---|---|---|
| 액상 물질 보존 | 식 (6) \(\partial_t(\varepsilon_e c_e)=-\partial_x[-D_e\varepsilon_e^\beta\partial_xc_e+t_+i_e/F]+a^vi_{se}/F\) | 식 (7) \(\partial_t c_e=-\nabla\cdot[-D_e\nabla c_e+t_+\mathbf i_e/F]\). **벌크 체적 생성항 없음**. 계면에서 반응 유속을 부과한다. |
| 액상 전하·전류 | 식 (8) \(0=-\partial_x i_e+a^vi_{se}\); 식 (10) 전위·농도 기울기에 각각 \(\kappa\varepsilon_e^\beta,\ \kappa_D\varepsilon_e^\beta\)가 곱해진다. 식 (12) \(\kappa_D=2\kappa RT(t_+-1)(1+\partial\ln f_{\rm Li^+}/\partial\ln c_e)/(Fc_e)\). | 식 (9) \(0=-\nabla\cdot\mathbf i_e\); 식 (11) \(\mathbf i_e=-\kappa\nabla\phi_e-\kappa_D\nabla c_e\); 식 (13) \(\kappa_D=\kappa(t_+-1)(\partial\mu_e/\partial c_e)/F\). 전해액 내부는 벌크 물성, 미해상 분리막만 유효 물성을 쓴다. |
| 고체 Li 확산 | 식 (14) \(\partial_tc_s=r^{-2}\partial_r(r^2D_s\partial_rc_s)\). 중심 대칭 no-flux, 표면에서 \(i_{se}/F\). | 식 (15) \(\partial_tc_s=-\nabla\cdot(-D_s\nabla c_s)\), 분해된 활물질 형상 안에서 계산. |
| 전자 전하·전류 | 식 (16) \(0=-\partial_x i_s-a^vi_{se}\); 식 (18) \(i_s=-\sigma_{\rm eff}\partial_x\phi_s\). | 식 (17) \(0=-\nabla\cdot\mathbf i_s\); 식 (19) \(\mathbf i_s=-\sigma\nabla\phi_s\). 표면층과 NMC 벌크의 전도도 차이가 Fig. 5의 우회를 만든다. |

- [인쇄 p.3 식 (2)–(3)] \(\mathrm{Li^++e^-\rightleftharpoons Li}\). Butler–Volmer: \(i_{se}=i_0[\exp(\alpha F\eta/RT)-\exp(-(1-\alpha)F\eta/RT)]\). 식에 인쇄된 전인자는 \(i_0=i_{00}c_e^\alpha c_s^\alpha(c_s^{\max}-c_s)^{1-\alpha}\). **계수 차원은 §11 주의**.
- [인쇄 p.4 식 (4)] 고체→전해질 방향 법선 \(\mathbf n\)에 대해 \(\mathbf n\cdot\mathbf i_e/F=\mathbf n\cdot\mathbf i_s/F=i_{se}/F\). **평균모델의 \(a^v\)를 3D 계면 유속에 다시 곱하지 않는다.**
- [인쇄 p.3, p.5] 집전체에서 액상 Li⁺와 고체 Li에 no-flux, 집전체 자체는 고전자전도. 횡방향 \(y,z\)는 주기 재구성이 아니어서 no-flux로 닫았다. periodic 경계를 써 본 시험에서 영향이 작았다고 하나, 임의로 더 큰 실전극에서도 결함/정상부의 면적비가 같다는 뜻은 아니다.

### 4-3. 이 묶음의 네 질문 — 없는 기전을 다른 문장으로 대신하지 않는다

| 질문 | 원문 문장 · 위치 | 답 |
|---|---|---|
| (i) 단단한 구·점접촉 DEM의 한계를 직접 말했나? | “In the pseudo-2D (1+1D) approach the transport of lithium ions by diffusion and migration in the electrolyte is described by a volume-averaged material balance as given by Eq. (6).” [p.3 §3.2] | **그런 DEM 문장 없음.** 여기서 비교하는 것은 평균 수송 모델과 미세구조 해상 수송 모델이다. 구형 대표 입자의 방사 확산은 구형 기계 접촉 법칙이 아니다. |
| (ii) 소성 큰 변형의 어려움·우회·비용은? | “A resolution of the carbon black particles is not feasible due to the high computational load and a lack of reliable image data.” [p.3 §3.1] | **입자 소성에 대한 설명 없음.** 실제 우회는 *크기 차이·영상 부재* 때문에 탄소를 표면층으로 대체한 것. §4-1의 비용은 그 정지 구조의 전기화학 풀이 비용이다. |
| (iii) 2D인가 3D인가, 차원 전이는? | “Differences between 1+1D and 3D simulations are minor and become visible at high current densities only.” [p.6 §4.1] | **1+1D는 평면 단면 모사가 아니다.** 평균 모델로 속도 계수를 추정하고 3D로 국소 극값을 본다. 2D 압밀의 결과를 3D에 옮길 근거·계수는 없다. |
| (iv) 압력을 뺄 때를 다뤘나? | “The electrochemical characterization and all further details regarding the experimental setup and cycling protocols can be found in Ref. [1].” [p.2 §2] | **탈압·스프링백 없음.** OCV의 휴지와 충전 뒤 완화는 전기화학적 조작이고, 건조 전극을 물린 것은 전도도를 재기 위한 것이다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.2 · 리튬화·탈리튬화 OCV, 4.2 V 위 외삽과 식 (1) | 측정 구간과 수치 안정화 구간 구별 |
| Fig. 2 · `fig_2.png` | p.4 · NMC/흑연 상 배치, 얇은/두꺼운 반쪽 셀의 양 방향 전압–용량 | 맞춘 얇은 셀과 맞추지 않은 후막의 오차를 별도 보고 |
| Fig. 3 · `fig_3.png` | p.7 · 흑연 반쪽 셀 \(\beta\) 변화, 전압과 두께 방향 \(c_e\) | 조기 분극을 상대극 근처 고갈과 짝지어 해석 |
| Fig. 4 · `fig_4.png` | p.7 · 얇은/두꺼운 완전 셀, 실험·1+1D·3D | 고율 용량비와 수치 중단점 분리 |
| Fig. 5 · `fig_5.png` | p.8 · 국소 전자 전류 및 피복 결손 크기/위치별 전압 | 전자 길의 결함을 이온 길의 결함과 구별하는 대조군 |
| Fig. 6 · `fig_6.png` | p.9 · L2 결함의 SOC 전선과 전압 단차 | 전압 단차를 활물질 상변화 하나로 설명하지 않는 반례 |
| Fig. 7 · `fig_7.png` | p.9 · C/5 방전 뒤 충전율별 곡선과 음의 석출 과전압 구간 | 위험 구간이 운전 컷오프 안인지 먼저 판정 |
| Fig. 8 · `fig_8.png` | p.10 · 같은 시점의 \(\Delta\phi\), SOC, \(c_e\) | 열역학적 가능 영역과 이온 공급 영역의 교집합 |

## 6. Post-processing ★

- **기하 → 평균 모델 입력**: 상별 voxel을 구분한 뒤 같은 기하에서 GeoDict로 \(a^v\), 유효 전자 전도도, 액상 수송에 쓸 \(\beta\)를 얻는다 [인쇄 p.3–5, Table 1]. 주어진 벌크 계수와 횡방향 경계도 함께 기록해야 다른 전극과 비교할 수 있다. [카드 산술] 예컨대 Table 3의 NMC 대표값으로 \(\varepsilon_e^\beta=0.383^{2.25}\approx0.115\), 흑연은 \(0.4766^{2.0}\approx0.227\). **평균 모델 수송 계수의 감소 인자**이지 연결된 기공의 체적분율이 아니다.
- **절대 전압–용량 먼저, 정규화는 둘째**: Fig. 2–4의 가로축은 mAh, Fig. 7은 다른 인쇄 단위. 반응 방향·컷오프·어느 쪽 전극의 면적을 기준으로 했는지 구분한다. 최대 용량으로 각자 나누면 후막의 실용 활물질 손실이 감춰질 수 있다 [인쇄 p.6; 카드 판정].
- **전자·이온 경로를 나눠 읽기**: Fig. 5의 고체 전류와 Fig. 6의 SOC 전선을 함께 보면, 좋은 전기 접촉부가 먼저 채워진 뒤 저전도 입자를 통한 전류로 전환되는 시점을 전압 곡선에 대응시킬 수 있다 [인쇄 p.7–9]. Fig. 3의 \(c_e(x)\)는 반면에 **액상** 병목 진단이다.
- **위험 조건의 마스크**: 식 (5)로 음의 과전압 영역을 찾되, Fig. 8c의 이온 공급 부족과 함께 보고 Fig. 7의 상한 전압 *안*에서만 운전 위험을 논한다 [인쇄 p.9–10]. 저자는 수치적인 \(c_e\) 임계값·석출 속도·질량까지 정의하지 않았다.
- **끝점 분류**: 측정 컷오프 도달 / 그림 창 밖으로 나감 / 계산 중단을 따로 기록한다. 특히 Fig. 4b와 Fig. 5d는 “선이 끝남 = 전극 사용 가능 용량”이 아니다. 이 카드의 판독은 제공된 크롭 눈대중 판독이며 벡터 추출·새 판독 파일 생성 없음.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 조건 · 위치 |
|---|---|
| 동일 재료계의 평균 모델 ↔ 구조 해상 모델 | 얇은 NMC 반쪽 셀 70 µm로 속도 계수 결정, 320 µm 후막 반쪽 셀·완전 셀로 대조 [인쇄 p.5–7 Fig. 2–4]. |
| 고정 구조에서의 이온·전자 수송 | NMC 액상 분율 0.383, \(\beta=2.25\), 전자 \(\sigma_{\rm eff}=1.0\) S m⁻¹ [인쇄 p.6 Table 3]. 제조 압력 축 없는 상태값. |
| 결함 실험의 독립 변수 | NMC 표면층 결손의 축 길이 76 voxel, 단면 한 변 40/50/60/64 voxel 및 위치 1–4 [인쇄 p.7–8 Fig. 5]. 양극 재료 결손이 아니라 **도전층 결손**. |
| 국소 수송 관측량 | \(\Delta\phi\)·SOC·액상 \(c_e\) 동시 분포, 1C 충전·4.05 V [인쇄 p.9–10 식 (5), Fig. 8]. |
| 역학 비교에 필요한 값 | 압력–기공 곡선, 탄성/소성 물성, 하중 분담, 파괴, 탈압 전후 기하 모두 [미확인]. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**문헌 쪽은 ‘이미 만들어진 구조의 수송’만 가진다.** DEM의 접촉망 수송·퍼콜레이션과는 질문이 닿지만 입자 접촉망·퍼콜레이션 임계값을 계산한 논문은 아니다. DEM의 충전(Furnas dip)·힘 사슬·파괴, MPM의 소성 형상 변화·부피 보존 공극 채움·응력/변형률장, 양쪽의 압력별 기공·Heckel 모두 이 논문의 결과가 아니다.

| 계획의 이름 | 가져갈 것 | 가져가지 않을 것 |
|---|---|---|
| **단계 0** · 결과 전 대조 항목 | 구조 마스크(기공/전도상/차폐상), 전체 면적과 반응 가능한 면적, 고정 전류 때의 전압 강하, 국소 고갈 위치를 결과 전에 구분해 둔다 [카드 제안; p.4 식 (4), p.6 Table 3, Fig. 5–8]. | 액상이 찬 \(\varepsilon_e\)를 순수 SE의 압밀 뒤 기공 판정 기준으로 쓰지 않는다. |
| **단계 7** · 후보 D0의 **수송 후처리** · 흐름 밖: 후막 전극 | 같은 압밀 결과 구조를 놓고 정상 구조 ↔ 연결 결손 구조를 비교한다. 결함 크기 고정·위치 이동과 위치 고정·크기 변경을 분리하고, 벌크 전류와 활물질 이용률을 함께 낸다 [Fig. 5–6]. | BEST 연속상 유한체적법은 접촉점 전도 DEM이 아니다. NMC 피복층 전도도나 \(\beta\)를 SE 접촉 법칙에 대입하지 않는다. |
| **흐름 밖: 셀 모델의 대조 방법** | 빠른 평균 모델에서 정한 입력을 적시하고, 맞춤에 쓰지 않은 두께·율·완전 셀로 예측력이 어디서 무너지는지 보고한다 [Fig. 2–4]. | 1+1D↔3D 일치는 우리 DEM↔MPM 맞춤의 선례가 아니다. 기계모델의 **R5**를 충족했다는 근거도 아니다. |
| **그 밖: 단계 1–6; 후보 A′-0·A·A′·B·C·C′·M0; U0–U6; R1–R7; D0의 역학 부분** | **직접 근거 없음.** | 입자별 속도장 메모리·마찰/분리·강체 결합·소성 변형·AM 파괴·탈압·해상도 수렴을 시험하지 않았다. |

**랩 기준과 견줄 자리**(프로젝트 기준, 문헌 결과 아님): 순수 SE의 300 MPa 기공률 **10–13%**, LPSCl 진밀도 **1.64 g cm⁻³**는 고정 기준이다. Danner의 NMC/흑연 액상 분율과 나란히 기록할 수는 있어도 그 기준을 판정하지 못한다. 우리 DEM의 **18배 연화, \(E_{\rm eff}=1.35\) GPa, Heckel \(P_y=138\) MPa** 중 연화 영률은 재배열·입계 미끄럼·미세 파괴 등 빠진 입상 기전을 모은 유효값이지 물성이 아니다. MPM의 **\(E=1.53\) GPa, \(\sigma_y=0.30\) GPa, \(\nu=0.49\)**와도 문헌에서 직접 견줄 역학값이 없다. **두 모델은 각각 실험에만 맞춘다.** 결과가 맞으면 교차검증, 어긋나면 모델 한계의 크기이며 문헌 수송값이나 상대 모델에 맞춰 지울 차이가 아니다.

## 9. 적용 인사이트

1. **단계 7 결함 시험을 두 짝으로 만든다.** 같은 단면·같은 결함 크기를 분리막 쪽과 집전체 쪽에 놓은 짝, 같은 위치에서 결함 단면만 키운 짝을 둔다. 전체 도전재 함량 하나로는 어느 쪽 단절이 비용이 큰지 판별할 수 없다. 대조 출력은 전압뿐 아니라 전류 경로와 반응 순서다 [Fig. 5–6].
2. **분극 원인을 검사할 좌표를 미리 정한다.** 방전 중 양극 집전체, 반쪽 셀 상대극 앞, 충전 중 음극/분리막 계면을 구별한다. 세 경우 모두 ‘농도 기울기’이지만 고갈 위치와 시험 방향이 다르다 [p.6, Fig. 3b, Fig. 8c]. 고체전해질에서는 액상 농도를 그대로 쓰지 않고 해당 상의 이온 전위 구배·연결성으로 관측량을 다시 정의한다 [카드 제안].
3. **열화 위험을 단일 부호로 칠하지 않는다.** 국소 반응 구동력, 반응물 공급, 실제 전압 창을 겹치고, 이 중 하나만 만족한 영역은 따로 표시한다. 공급이나 반응 속도 자료가 없으면 ‘가능’까지만 적는다 [식 (5), Fig. 7–8].
4. **검증도의 선 끝에 이유를 붙인다.** 얇은 셀 맞춤과 후막 예측을 분리하고, 정규화하지 않은 실용 용량과 컷오프를 먼저 보인다. 도중 중단된 계산은 중단 표시를 남긴다 [p.5–7 Fig. 2–4, p.8 §4.3].

## 10. 인용 가능 문장

영문은 원문 문장이다(줄바꿈만 정리). **방법·계산 관찰·저자 해석·한계**를 구분해 인용한다.

| 용도 | 원문 · 위치 |
|---|---|
| 실험 범위 | “They were tested in both half cell and full cell configuration.” [p.2 §2] |
| 외삽 | “In order to extend the range of the correlation the data was extrapolated to voltages above the upper cut-off limit of 4.2 V of the half-cell measurements.” [p.2 §2] |
| 영상 한계 | “The binder phase is not resolved in the tomography images.” [p.3 §3.1] |
| 도전재 근사 | “In our model we assume a continuous surface layer with high electronic conductivity instead of resolving individual particles.” [p.3 §3.1] |
| 흑연 기하 | “The virtual model electrode consists of convex polyhedrons with a defined distribution of particle size and shape in order to get a realistic representation of the electrode geometry.” [p.3 §3.1] |
| 평균 모델 사용 목적 | “Therefore, we employ the 1+1D model in our work for the efficient estimation of model parameters by a fit to experimental data.” [p.3 §3.2] |
| 구현 | “The governing equations and a non-linear least squares algorithm for parameter estimation are implemented in Matlab.” [p.3 §3.2] |
| 3D 기하 | “In micro-structure resolved simulations each voxel can be clearly assigned to a certain phase or material with defined interfaces between neighboring voxels.” [p.4 §3.3] |
| 계면과 체적 | “The volume averaging transforms the interfacial flux into a volume source term weighted with a volume specific surface area aᵛ.” [p.4 §3.3; 기호 위첨자 표기] |
| 분리막 근사 | “The micro-structure of the separator is not resolved explicitly in this study and we use effective transport parameters for the electrolyte phase in this region.” [p.5 §3.3] |
| 경계 민감도 | “Test simulations using periodic boundary conditions showed a negligible influence on simulation results even for inhomogeneous carbon black distribution.” [p.5 §3.3] |
| 계산 비용 | “The computation time is in the order of 1 day for full-cell simulations of thick Li-ion batteries.” [p.5 §3.3] |
| 맞춤과 예측의 관계 | “This result shows that efficient 1+1D simulations can be used to obtain a first estimate of parameters for the detailed 3D model.” [p.6 §4.1] |
| NMC 3D 관찰 | “An analysis of the 3D concentration distribution of lithium ions in the electrolyte reveals a massive transport limitation leading to vanishing lithium ion concentration in large parts of the NMC electrode close to the current collector.” [p.6 §4.1] |
| 归속을 제한하는 문장 | “However, the capacity loss which is found in the experiments is more severe than predicted by our simulations.” [p.6 §4.1, 흑연] |
| 흑연 재구성의 한계 | “Local inhomogeneities and bottle-necks for lithium ion transport are not captured in this approach.” [p.6 §4.1] |
| 반쪽 셀 상대극 | “Although lithium deposition kinetics are generally several orders of magnitude faster than intercalation kinetics the small active surface area limits the deposition rate.” [p.6 §4.1] |
| 고율 수치 한계 | “This effect imposes the use of very small time steps in the simulation and the calculations had to be stopped half-way during discharge.” [p.6–7 §4.2] |
| 균일 피복의 전류 | “The current flows almost exclusively in the surface layer as indicated by the red color.” [p.7 §4.3] |
| 크기 시험 해석 | “Only for large defects or even whole layers without conductive additive the effect becomes visible.” [p.7 §4.3] |
| 결함이 바꾼 순서 | “The region close to the current collector is lithiated first due to its good electrical contact.” [p.8 §4.3] |
| 저자 인과 해석 | “The current is forced to flow through NMC particles with low conductivity which causes high ohmic losses.” [p.8 §4.3] |
| 위험 영역과 공급 | “However, a second requirement for lithium plating is the presence of lithium ions.” [p.9 §4.4] |
| 실험과 예측의 경계 | “In the experiments we apply a charging rate of C/10 in all cases.” [p.9 §4.4] |
| 급사 원인 미결 | “In order to find a definite answer to the sudden death of the cell after only a few cycles at high discharge rate further studies are needed.” [p.9 §4.4] |

**한국어 인용안:** “Danner 등은 액체전해질 후막 NMC/흑연 셀에서 고율 방전의 액상 Li⁺ 고갈과 양극 도전층 결손에 의한 전자 전류 우회를 구분해 보였다. 충전 중 음의 석출 과전압은 국소 위험의 필요조건이지만, 전해질 내 이온 공급까지 고려하면 가능한 위치는 음극/분리막 계면 가까이로 제한되었다.” [p.6–10, Fig. 5–8; **계산 결과**라는 한정어 유지]

## 11. 주의/한계

**원문 내부 불일치·기호 감사**

| 지점 | 양쪽 근거 · 산술 | 사용할 때의 처리 |
|---|---|---|
| 결함 물리 치수 | [인쇄 p.7] \(x=76\) voxel, M 단면 \(50\times50\), L \(60\times60\); p.4 Table 1 한 변 1.48 µm. [카드 산술] M은 \(76\times1.48\) by \(50\times1.48\) by \(50\times1.48\) = **112.48×74.0×74.0 µm**. L 단면은 **88.8×88.8 µm**. 그런데 [인쇄 p.8] ‘medium’을 **약 106×90×90 µm**로 서술한다. | 등급·voxel 정의와 본문 물리 치수를 둘 다 남긴다. 중간 결함의 절대 µm 크기를 공정 허용 기준으로 인용하지 않는다. |
| Fig. 7 면적 용량 단위 | [인쇄 p.9] 가로축 mAh m⁻². [판독] C/10 상한 ≈80 축단위. [카드 산술] Table 3의 NMC 완전 셀 면적 \(25\ {\rm cm^2}=0.0025\ {\rm m^2}\)로 곱하면 **0.20 mAh**. 반면 Fig. 4b의 후막 셀 저율 용량은 **수백 mAh**. 예컨대 \(232/0.0025\approx92\,800\) mAh m⁻². | 출발 상태·정규화 기준이 완전히 같다는 보장은 없지만 약 세 자릿수의 척도 차이. Fig. 7을 **Ah m⁻²로 임의 정정하지 않으며**, 위험 띠와 전압 상한 관계만 인용. |
| 전위 기호·단위 | [인쇄 p.10 기호표] \(\phi_s\)를 “Electrolyte potential”, \(\phi_e\)를 “Electrode potential”로 적었으나 Table 2 식 (10),(11)은 액상에 \(\phi_e\), (18),(19)는 고체에 \(\phi_s\)를 쓴다. p.9는 흑연 전위를 \(\phi_s\)로 명시. 기호표의 \(\varphi_e\) 단위 J mol⁻¹와 식 (5)의 V 단위 뺄셈 사이에도 환산 표기가 없다. | 식과 상을 함께 인용하고 기호표만 보고 상을 바꾸지 않는다. 구현 전 전기화학 퍼텐셜의 전하당 정규화 확인. |
| 반응 전인자 차원 | [인쇄 p.3 식 (3), p.6 Table 3, p.10 기호표] \(i_{00}\)는 m²·⁵ mol⁻⁰·⁵ s⁻¹, \(i_0\)는 A m⁻². [카드 산술] \(\alpha=0.5\)이면 농도 곱의 차원은 \(({\rm mol\,m^{-3}})^{1.5}\). 인쇄 \(i_{00}\)와 곱하면 **mol m⁻² s⁻¹**, A m⁻²가 아니다. | 유속↔전류의 \(F\) 또는 계수 단위 관례를 코드·원 유도에서 확인해야 한다. 표 숫자를 그대로 전류밀도로 쓰지 않는다. |
| Fig. 3 과정 명칭 | [인쇄 p.7 캡션] C/2 **delithiation**; p.6 Fig. 3b 설명 한 문장은 “at the end of the **lithiation** process”. 인접 설명은 Li 금속 앞 고갈·침착 저항을 논한다. | 시험 방향은 캡션과 §4.1의 탈리튬화 민감도 시험에 따라 쓰고 이 상충을 명시. |
| 입력값의 출처 | [인쇄 p.5] 흑연 교환전류와 확산계수는 Vazquez-Arenas 등 [34]에서 취했다고 서술; p.6 Table 3은 흑연 \(i_{00}\)에 [34], \(D_s\)에 **[27]**을 붙인다. “Except for one”은 NMC 속도 계수의 전압곡선 맞춤을 말하지만 표면층 전도도 조정·완화 모사로 확인한 \(D_s\)도 있다. | 반응 속도 맞춤, 전극 전도도에 대한 내부층 조정, 문헌값과 일치하는 확산 추정을 따로 기록. 모든 수치를 독립 측정값이라고 하지 않는다. |

**일반화 한계.** 전극의 두께 방향을 회전으로 만든 NMC, 단층영상 없는 흑연, 인위적인 바인더와 표면 탄소층, 분해하지 않은 분리막이 국소장의 불확실성을 정한다. 횡방향 no-flux와 작은 단면에서는 결함이 차지하는 비율이 실제 넓은 전극보다 클 수 있다 [인쇄 p.3–5, p.8]. \(\beta\)를 높여 실험 손실을 흉내 낸 것은 실제 흑연 경로를 식별한 결과가 아니다. 압밀·접촉력·SEI 성장·확정 석출량·사이클 수명 예측은 이 연구의 검증 범위 밖이다.

## 12. 참고문헌 — 우리가 더 볼 것

아래는 이 논문의 **자체 참고문헌 번호와 서지** [인쇄 p.10–11]. 후속 후보이지 각 논문의 결과를 직접 확인한 것은 아니다.

- [1] M. Singh, J. Kaiser, H. Hahn, Thick electrodes for high energy lithium ion batteries, J. Electrochem. Soc. 162 (7) (2015) A1196–A1201, http://dx.doi.org/10.1149/2.0401507jes. — 이 모델이 대조한 전극 제조·사이클링 실험.
- [8] A. Latz, J. Zausch, Thermodynamic consistent transport theory of Li-ion batteries, J. Power Sources 196 (6) (2011) 3296–3302, http://dx.doi.org/10.1016/j.jpowsour.2010.11.088. — 액상 전위·전기화학 퍼텐셜·계면 유속의 원 유도.
- [10] A. Latz, J. Zausch, Multiscale modeling of lithium ion batteries: thermal aspects, Beilstein J. Nanotechnol. 6 (2015) 987–1007, http://dx.doi.org/10.3762/bjnano.6.102. — Table 2 BEST 열의 근거, 평균과 국소 조건의 차이.
- [17] S. Hein, A. Latz, Influence of local lithium metal deposition in 3D micro-structures on local and global behavior of Lithium-ion batteries, Electrochim. Acta 201 (2016) 354–365, http://dx.doi.org/10.1016/j.electacta.2016.01.220. — 식 (5)의 원 출처, 가능 조건과 실제 석출 모형의 구분.
- [22] M. Ebner, F. Geldmacher, F. Marone, M. Stampanoni, V. Wood, X-Ray tomography of porous, transition metal oxide based lithium ion battery electrodes, Adv. Energy Mater. 3 (7) (2013) 845–850, http://dx.doi.org/10.1002/aenm.201200932. — NMC 기하 출처, 등방성·회전 사용 범위 확인.

## 13. [미확인] 목록

- 제조 가압·탈압 조건과 압력별 기공률, 진밀도, 스프링백; 금형 지름·초기 충전 높이·롤 지름·압축 벽 재료. Ni 디스크 시험의 클램프 압력·접촉저항 분리값 및 실험·계산의 수치 온도.
- 실제 후막 흑연 tomography와 국소 병목 분포, 탄소/바인더의 실제 3D 피복률, 개별 입자 수, 격자 조대화 수렴표, 고율 계산의 시간 간격 하한·정량 중단 기준.
- Fig. 5 ‘medium’ 치수 상충의 원인, Fig. 7 가로축의 확정 정규화, 식 (3)의 전류 환산 관례.
- 국소 전류밀도장의 절대 색 눈금, 이온 공급 가능성을 가르는 수치 \(c_e\) 임계값, 실험 석출량과 급사 원인. 원문이 [1]로 넘긴 실험 상세는 여기서 보충하지 않았다.

## 🔗 관련 카드

- [`lee2026_li_underlayer_primer_free_dry_prelithiated_thick_anode`](lee2026_li_underlayer_primer_free_dry_prelithiated_thick_anode.md) — b24 L374의 후막 수송 근거. Danner의 근거는 액상 농도장과 NMC **고체 전류**의 계산이며 건식 언더레이어의 직접 관찰은 아니다.
- [`park2020_digitaltwin_assb_foundational`](park2020_digitaltwin_assb_foundational.md) — b30 L880의 [19]에 대응하는 BEST 계열 수송식은 여기 Table 2. 모델 계열의 연결이지 액체전해질 물성을 전고체 셀에 넘긴다는 뜻은 아니다.
- 제공된 2차 인용에서 원문과 충돌하는 구체 수치는 발견되지 않았다. 정본 papers/에 이 논문 중복 카드 없음(파일 목록 · DOI · 제목 검색) [메인 세션 대조 2026-11-30]. 두 이웃 카드의 전문 대조는 하지 않았다.
- [`ebner2013_srxtm_nmc_cathode_microstructure_open_dataset_segmentation`](ebner2013_srxtm_nmc_cathode_microstructure_open_dataset_segmentation.md) — 이 논문 ref [22]: 3D 계산 NMC 기하의 출처(공개 단층영상 · p.3) — 후막으로 쓰려고 90° 회전한 원 데이터 [메인 세션 연결 2026-11-30]
- [`zhang2023_pfib_multiscale_imaging_4d_thick_cathode`](zhang2023_pfib_multiscale_imaging_4d_thick_cathode.md) — 이 논문을 [S7]로 인용(전해액 D_e 2.72 × 10⁻¹⁰ m²/s · 그 카드 L171) — 실측 후막 3D 복셀을 그대로 넣은 4D 모델 후속 [메인 세션 연결 2026-11-30]
- [`park2019_electrode_design_methodology_assb_3d`](park2019_electrode_design_methodology_assb_3d.md) — 같은 GeoDict 구조 생성 계열의 전고체 전극 설계(유효전도도 · MacMullin 수 → P2D) — 고체 쪽 대조(참고문헌 밖) [메인 세션 연결 2026-11-30]
- [`kato2018_thick_electrode_assb_cycle_tortuosity`](kato2018_thick_electrode_assb_cycle_tortuosity.md) — 600 µm 후막 전고체 율속에서 이온 수송 tortuosity factor — 액체 후막의 한계와 견줄 고체 쪽 짝(참고문헌 밖) [메인 세션 연결 2026-11-30]
- [`stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity`](stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity.md) — 후막 NMC111–Li₆PS₅Cl의 두께 방향 리튬화 기울기 실측 — 이 논문의 계산 SOC 전선과 견줄 고체 쪽 실측(참고문헌 밖) [메인 세션 연결 2026-11-30]

<!-- 끝 보고
slug danner2016_thick_electrode_3d_microstructure_resolved_simulation · 카드 약 260줄 · 첨부 크롭 봄 8 / 안 봄 3 · 손/재크롭 0
INDEX_DEM 절 제안: 흐름 밖 — 후막 전극 미세구조 수송·단계 7 (비 DEM)
서지: 후보 행 제목 누락, queue 저자 한 명만 수록; 첫 쪽에서 제목·6저자·권·쪽·DOI 확인, 상충 없음
핵심: 320 µm NMC C/2에서 집전체 측 액상 고갈 · Fig. 4b 실험 약 232→105 mAh (C/10→C/2) · 1C/4.05 V 국소 석출 필요조건과 공급 영역 구별
카드 문제: 원문 내 medium 치수·Fig. 7 단위·전위/속도계수 표기·Fig. 3 방향·흑연 Ds 출처; 이웃 카드 수치 오류 확인 없음
남은 [미확인]: 실제 흑연 병목·석출량/급사 원인·Fig. 7 정규화
못 한 것: 정본 확인 못 함 (API); 파일·도구·인덱스·비교 문서·git 작업 없음
comparison_vs_ours_DEM: 성형 물성이 아니라 고정 구조의 결함 크기/위치별 전자 경로·국소 이온 공급을 결과 전 비교 항목으로
이웃 카드에 넣을 줄: 🔗 Danner 2016 — Lee: 후막 농도장·도전층 결손 전류(Fig. 5–8); Park: BEST 계면 유속과 1+1D 체적항(Table 2)
의도 대조: 채움 (Park 쪽 식별 대응은 후보 행 범위)
-->
