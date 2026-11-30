<!-- digest 2026-11-30 · OpenAI API (3 순위 DEM 카드 기준) · slug `capece2014_porosity_prediction_particle_interactions_dry_coating_cohesive_powders`
본 카드(꼴): [E] chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed. 대상: N-164, 후보 표 밖, p3_wishlist #73. PDF p.1–11 = 인쇄 pp.103–113 (인쇄 쪽 = PDF 쪽 + 102). 이하 p.는 PDF 쪽. SI 없음.
값 표지: [인쇄] 본문·표·캡션·그림 안 글자, [판독] 첨부 크롭에서 눈금 사이를 보간한 근삿값(오차는 읽기 오차), [카드 산술] 원문 값으로 계산한 값, [미확인] 받은 논문에 보고되지 않은 값. 우리 쪽 제안은 논문의 결과와 구분한다.
첨부로 본 크롭: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png, fig_8.png, fig_9.png, fig_10.png. 안 본 크롭: tab_1.png, tab_2.png, tab_3.png — 세 표의 수치는 PDF p.4 글 층과 그 쪽의 인쇄 표에서 읽었다. 식 (1)–(4)는 p.2 글 층, 참고문헌은 p.11 글 층 기준(이 두 쪽의 별도 쪽 그림 대조는 못 함). 손 크롭·다시 자른 것 없음. -->

# 건식 코팅으로 바뀐 쌍 점착을 입자 무게로 나누면 압밀 전 분말층의 기공률을 설명한다 — 세 돌기 접촉으로 계산한 Bond 수와 FT4 기공률의 경험식이며, 미코팅 표면의 거칠기나 가동 중 믹서의 점착을 기공률 하나로 정하는 법은 아니다 — Capece et al. · Powder Technology · 2014

> slug `capece2014_porosity_prediction_particle_interactions_dry_coating_cohesive_powders` · DOI `10.1016/j.powtec.2014.01.006` · type `실험 + 구형 입자쌍의 다중 돌기 vdW 모델 + 무압밀 기공률 경험식 (DEM 시뮬레이션 아님)` · PDF `0f356841-7._Prediction_of_porosity_from_particle_scale_interactions_surface_modification_of_fine_cohesive_powders.pdf` · digested `2026-11-30` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-30 · 메인 세션 대조 전
>
> **원제**: Prediction of porosity from particle scale interactions: Surface modification of fine cohesive powders  
> **저자 · 소속**: M. Capeceᵃ, Z. Huangᵃ, D. Toᵃ, Marie Aloiaᵃ, Charles Muchiraᵃ, R.N. Davéᵃ,⁎, A.B. Yuᵇ — ᵃ Otto H. York Department of Chemical, Biological, and Pharmaceutical Engineering, New Jersey Institute of Technology, Newark, NJ 07102, USA; ᵇ School of Materials Science and Engineering, University of New South Wales, Sydney, NSW 2052, Australia · *Powder Technology* **254** (2014) 103–113 · DOI `10.1016/j.powtec.2014.01.006` [인쇄 p.1]  
> **이웃 카드 (링크만)**: [[capece2015]]  
> **절대값 전이**: 안 된다 — 제약 분말·전분의 **컨디셔닝 뒤, 외부 압밀 전** 기공률에 맞춘 식이다. 가져올 것은 표면 상태 → 쌍 인력 → 무게 대비 인력 → 출발층 기공률을 대조하는 절차다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**압밀 전 DEM 충전에는 쓸 수 있다.** 같은 호스트라도 코팅으로 표면 돌기의 크기와 접촉 상대를 바꾸면, 계산한 쌍 인력 \(F_{\rm vdW}\)와 실제로 측정한 분말층 기공률 \(\varepsilon\)이 함께 달라진다. 따라서 출발층을 입도만으로 지정하지 말고, **어떤 표면의 두 입자가 어느 무게에 비해 얼마나 세게 붙는지**도 기록할 근거다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 쌍 점착이 커지면 출발층이 얼마나 성겨지는가? | \(Bo_g=F_{\rm vdW}/W_g\), \(\varepsilon=\varepsilon_0+(1-\varepsilon_0)\exp[-mBo_g^{-n}]\). \(\varepsilon_0=0.44\)는 고정, \(m=3.09,\ n=0.224\)는 코팅 분말 자료에 적합. \(Bo_g\ll1\)이면 무점착 기준층에 접근하고, \(Bo_g>1\)에서 기공 증가가 두드러진다. | [인쇄] p.3 식 (5b), p.7 식 (10), Fig. 5 |
| 코팅은 단순히 표면에너지를 낮추는가? | 아니다. 호스트끼리의 간격이 커져 첫 인력 항은 줄지만, 게스트가 커지면 게스트–호스트 접촉의 인력 항은 커질 수 있다. APAP 약 11 µm의 기공률은 미코팅 약 0.84, 7 nm 실리카 코팅 약 0.64, 40 nm 실리카 코팅 약 0.73. | 식 (1) [인쇄] p.2; [판독] Fig. 2·4, p.5–6, \(\varepsilon\) ±0.01 |
| 그 기공률은 어떤 상태의 값인가? | FT4 날로 이력을 정리한 뒤 정용적 분할 용기 안 질량으로 잰 \(\rho_b\); \(\varepsilon=1-\rho_b/\rho_p\), 분모는 **호스트 진밀도**. 누른 채도, 눌렀다 뺀 뒤도 아니다. | [인쇄] p.4 §3.2.3.2, 식 (7), Table 1 |
| 믹서 점착 입력으로 쓸 수 있는가? | 표면 조합·거칠기·덮임에서 **힘의 크기를 추정하는 출발점**은 준다. 그러나 LabRAM은 시료를 만드는 장치다. 가동 중 쌍별 점착, 혼합률, 진동에 의한 응집체 파괴를 측정하거나 계산하지 않았다. | [인쇄] p.2 식 (1)·(5a), p.3–4 §3.2.1; 적용 판단은 카드 해석 |

⛔ **한정어:** \(Bo_g\)의 분자는 직접 잰 인발력(pull-off force)이 아니라 **모델값**, 분모는 이 실험에서는 **호스트 한 알의 중력 무게**다. 코팅 실험의 SAC 100%는 **투입량의 기하학적 목표**다. 실측된 전면 피복, 압력–기공 곡선, DEM용 접촉 법칙의 검증이라는 세 주장은 모두 이 자료를 넘어선다.

## 0-1. ★ 고른 의도 대조

N-164는 후보 표에 행이 없고 [F]의 추가 필요 목록에서 왔다. 고른 의도: “같은 1저자의 Bo → 충전 기공률 (압밀 전 출발 침대의 기공을 쌍 점착으로) · 건식 코팅이 Bo 를 바꿔 기공률을 바꿈 (capece2015 가 인용)”.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| Bo → 충전 기공률 | **채움** | [인쇄] p.7 Fig. 5·식 (10). \(x\)축은 세 돌기 모델과 \(d_p=x_{50}\)로 계산, \(y\)축은 벌크 질량·체적으로 측정. 저자도 “only a fitting was accomplished in this study”라고 범위를 정한다. |
| 압밀 전 출발층의 기공을 쌍 점착으로 설명 | **채움 — 층 준비법 한정** | [인쇄] p.2–4 식 (1)·(5b)·(7). 무압밀 실물층, 날로 컨디셔닝, 25 ml, 호스트 진밀도 기준. 자유 낙하 그대로의 층이나 전극 프레스의 다이 충전층과 동일하다고 하지는 않았다. 기공 측정 온도는 [미확인]. |
| 건식 코팅이 Bo를 바꾸어 기공률을 바꿈 | **채움 — 관측과 해석 구분** | 코팅 전후 기공률 차이는 측정(Fig. 2); 게스트 부착은 SEM(Fig. 3); 그 차이를 \(F_{\rm vdW}\) 감소로 설명한 것은 모델(Fig. 1·5). 약 223 µm 아스코르브산에서는 코팅 전후 차이가 거의 없다 [인쇄 p.5–7]. |
| 믹서의 점착 설정에도 쓰나? | **일부** | 식 (5a)는 경쟁하는 체적력·표면력을 명시한다 [인쇄 p.2]. 식 (10)의 검증 대상은 식 (5b)의 **중력 충전**. 혼합 중 힘의 분모나 이종 호스트 쌍의 결합 규칙은 주지 않는다. |
| `capece2015`가 인용한 값과의 대조 | **대조 보류** | 같은 제1저자의 다른 논문이 인용한다는 것은 [F] 메모. 그 카드의 인용 문장·수치·전체 slug는 주어지지 않았다. 이 논문 기준 대조값은 식 (5b)·(10); 2차 인용의 일치·오류 어느 쪽도 단정하지 않는다. |

## 1. 한 줄 요약

**나노 게스트가 붙은 표면을 알면 무게 대비 접촉 인력으로 느슨한 충전을 설명할 수 있지만, 느슨한 충전을 안다고 해서 미지의 표면을 유일하게 복원할 수는 없다**(정방향: Fig. 5·6, 역추정의 한계: Fig. 9·10).

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| M. Capece, Z. Huang, D. To, Marie Aloia, Charles Muchira, R.N. Davé(교신), A.B. Yu | *Powder Technology* 254 (2014) 103–113 | `10.1016/j.powtec.2014.01.006` | 미세 건식 점착 분말; APAP, 이부프로펜, 아스코르브산, 유당, 감자전분 + 실리카·알루미나·티타니아 게스트 | 실물 분말층 측정 + 두 구 사이의 표면력 계산 + 벌크 경험식 적합 |

서지·연구 성격 [인쇄 p.1], 재료별 내역 [인쇄 p.3–4]. 접수 2013-06-25, 수정본 2013-11-11, 승인 2014-01-06, 온라인 2014-01-11 [인쇄 p.1]. DEM으로 분말층을 생성한 연구가 아니다.

## 3. 핵심 수치

### 3-1. 세 돌기가 지탱하는 두 호스트: 힘과 덮임

다음은 [인쇄 p.2 식 (1)–(4), p.3 식 (5b), p.5 식 (8)·(9)]. \(d_p,d_g\)는 각각 **지름**, \(F_{\rm vdW}\)는 인력의 **크기**다.

\[
 F_{\rm vdW}=\frac{A}{16\pi}
 \left(\underbrace{\frac{d_p}{2l_0^2}}_{\text{떨어져 있는 호스트–호스트}}
 +\underbrace{\frac{3}{z_0^2}\frac{d_pd_g}{d_p+d_g}}_{\text{세 게스트 돌기–맞은편 호스트}}\right). \tag{1}
\]
\[
 l_0=\sqrt{(d_p+d_g)^2-\frac{1.21}{SAC}d_g^2}-d_p . \tag{2}
\]

- \(l_0\): 두 호스트 표면 사이 간격. 단일 돌기 Rumpf 식처럼 무조건 \(d_g\)로 놓지 않는다. SAC가 작으면 게스트 사이가 벌어져 호스트가 직접 닿고, 충분하면 세 돌기가 호스트를 받친다. 식 (2)에서 SAC는 **분율**(전면 덮임 = 1), Fig. 8 가로축 표기는 **%**다. \(SAC=0\)을 식 (2)에 대입하거나 물리적으로 불가능한 음의 간격을 제곱해 직접 접촉의 힘으로 쓰지 않는다.
- 무코팅 **완전 평활** 표면은 별도 식 \(F_{\rm smooth}=[A/(16\pi z_0^2)]\,d_p/2\) (3). \(z_0=0.4\) nm는 최소 분리거리. 미코팅이 곧 평활을 뜻하지 않는다.
- 이 논문의 상수 규약은 \(\Delta\gamma=A/(16z_0^2)\) (4). 호스트–게스트 계면에서 \(\Delta\gamma=\gamma_p+\gamma_g-\gamma_{pg}\) (8), \(\gamma_{pg}=\gamma_p+\gamma_g-2\sqrt{\gamma_p\gamma_g}\) (9). 따라서 \(\Delta\gamma=2\sqrt{\gamma_p\gamma_g}\). 코팅층 계산은 호스트–게스트 주접촉에 해당하는 \(A\)를 식 (1)에 쓴다 [p.7]. 이 기하평균은 **표면에너지에서 부착일을 구하는 규칙**이지, 서로 다른 호스트쌍의 DEM 인력을 기하평균하라는 규칙이 아니다.
- 이 연구 조합에서 \(\Delta\gamma\) 약 75–125 mJ/m², \(A=1.92\)–\(3.25\times10^{-19}\) J [인쇄 p.6·8]. 게스트 크기와 표면에너지를 독립적으로 바꾼 실험은 아니다.
- 일반형 \(Bo_g=F_{\rm cohesion}/F_{\rm body/surface}\) (5a)와 여기서 쓴 \(Bo_g=F_{\rm vdW}/W_g\) (5b)를 가른다. **\(W_g\)는 게스트 무게가 아니다.** 구형 호스트라면 \(W_g=(\pi/6)\rho_p d_p^3g\) [카드 산술: 식 (5b)의 입자 무게].

**SAC 투입량** [인쇄 p.4 식 (6)]: 단분산 구의 기하로 \(N_g=4(d_p+d_g)^2/d_g^2\)라 놓으면 원문의 전면 덮임용 질량 백분율은
\[
 G_{\rm wt\%}=100\,\frac{N_g d_g^3\rho_g}{d_p^3\rho_p+N_g d_g^3\rho_g}.
\]
분모는 **호스트 + 게스트 총질량**이다. 측정된 덮임 면적률과 혼동하지 않는다. 분쇄와 동시에 코팅할 때는 **분쇄 후** 호스트 크기를 기준으로 계산했다 [인쇄 p.4]. 저강도 혼합은 같은 투입량으로도 목표 SAC에 못 미칠 수 있다는 것이 저자의 해석이다 [p.8].

### 3-2. 느슨한 층의 기공률과 미코팅 돌기 크기

\[
 \varepsilon=1-\frac{\rho_b}{\rho_p},\qquad
 \varepsilon=\varepsilon_0+(1-\varepsilon_0)\exp(-mBo_g^{-n}). \tag{7, 10}
\]

- \(\varepsilon_0=0.44\)는 저자가 비점착 구의 random loose packing 근거 [37]로 **지정**한 기공률이다. 적합한 것은 \(m=3.09,\ n=0.224\) **둘**이다 [인쇄 p.7 §4.2]. 느슨한 충전의 기준이지 가능한 모든 충전의 최소 기공률은 아니다. \(Bo_g=1\)에 불연속도 없다.
- 무코팅 표면에는 별도로 \(d_{\rm asp}=\alpha d_p^\beta\) (11), \(\alpha=4.0\times10^{-4}\ {\rm m}^{0.4},\ \beta=0.6\) **둘**을 썼다 [인쇄 p.10]. 이 계수로 쓸 때 양 지름의 단위는 m. 표면을 직접 잰 법칙이 아니라 **같은 기공률 자료를 더 잘 설명하는 크기 의존 가정**이다. 코팅 표면에서는 \(d_{\rm asp}=d_g\)로 입력한다.
- [카드 산술 · 재현 예] Table 1의 APAP \(d_p=11.1\) µm·\(\rho_p=1290\) kg/m³·\(\gamma_p=51.4\) mJ/m²와 Table 2의 TS530 \(d_g=7\) nm·\(\gamma_g=34.6\) mJ/m²로, SAC=1, \(g=9.81\) m/s²를 쓰면: \(\Delta\gamma=2\sqrt{51.4\cdot34.6}\simeq84.3\) mJ/m² → \(A\simeq2.16\times10^{-19}\) J → 식 (2)의 \(l_0\simeq7.00\) nm → 식 (1)의 두 항은 각각 약 0.49, 0.56 nN. \(W_g\simeq9.1\) pN, \(Bo_g\simeq116\), 식 (10)의 \(\varepsilon\simeq0.63\). 관측은 약 0.64 [판독 Fig. 2·4, ±0.01]. **두 항이 비슷한 경우라서** 호스트 간격 증가만 계산하면 코팅 효과를 과대평가한다.

### 3-3. Table 1 — 호스트 물성 전수

모든 칸 [인쇄 p.4 Table 1]. \(x_{10},x_{50},x_{90}\)은 **질량 누적 통과** 입도(µm); 계산 대표값은 \(d_p=x_{50}\). \(\gamma_p\)는 분산 성분과 극성 성분의 합.

| 호스트 | \(\rho_p\) (kg/m³) | \(x_{10}\) | \(x_{50}\) | \(x_{90}\) | \(\gamma_p\) (mJ/m²) |
|---|---:|---:|---:|---:|---:|
| Acetaminophen (APAP) | 1290 | 2.3 | 11.1 | 40.8 | 51.4 |
| APAP | 1290 | 3.6 | 25.4 | 176.7 | 45.1 |
| Ibuprofen | 1120 | 22.4 | 72.2 | 174.7 | 43.2 |
| Ibuprofen | 1120 | 26.9 | 129.5 | 295.7 | 53.1 |
| Ascorbic acid | 1650 | 80.6 | 223.3 | 390.8 | 47.0 |
| Lactose monohydrate | 1540 | 4.3 | 15.1 | 41.5 | 48.8 |
| Lactose monohydrate | 1540 | 4.6 | 22.1 | 54.9 | 53.7 |
| Lactose monohydrate | 1540 | 5.6 | 53.1 | 180.9 | 50.0 |
| Potato starch | 1800 | 16.5 | 35.8 | 61.2 | 47.2 |

APAP 25.4 µm 등은 분포 폭이 상당하다. 식 (1)의 같은 지름 호스트 둘은 이 분포 전체를 표현하지 않는다.

### 3-4. Table 2 — 게스트 물성 전수

모든 칸 [인쇄 p.4 Table 2; 친수·소수 구분은 p.3 §3.1.2]. 크기와 비표면적은 제조사, 에너지는 IGC.

| 게스트 | \(\rho_g\) (kg/m³) | \(d_g\) (nm) | 비표면적 (m²/g) | \(\gamma_g\) (mJ/m²) |
|---|---:|---:|---:|---:|
| Silica TS530 (소수성) | 2200 | 7 | 225 | 34.6 |
| Alumina | 4270 | 13 | 85 | 74.9 |
| Silica R972P (소수성 실리카) | 2650 | 16 | 90 | 36.6 |
| Silica M5P (친수성) | 2200 | 20 | 200 | 48.0 |
| Titania | 3960 | 21 | 35 | 58.8 |
| Silica OX50 (친수성) | 2200 | 40 | 35 | 45.8 |

### 3-5. Table 3 — 이부프로펜 유체에너지 분쇄(FEM = **fluid energy mill**)

모든 칸 [인쇄 p.4 Table 3]. FEM은 유한요소 모델이 아니다. 출발 등급은 \(x_{50}\) 약 72 µm; 코팅 없음과 TS530·M5P 동시 코팅을 비교했다 [p.4 §3.2.2, p.7–8 Fig. 6].

| 공급 압력 (kPa) | 분쇄 압력 (kPa) | 공급률 (g/min) | \(x_{10}\) (µm) | \(x_{50}\) (µm) | \(x_{90}\) (µm) | \(\gamma_p\) (mJ/m²) |
|---:|---:|---:|---:|---:|---:|---:|
| 103 | 69 | 1.0 | 1.3 | 4.6 | 9.9 | 54.4 |
| 103 | 69 | 5.0 | 3.0 | 11.7 | 11.9 | 44.5 |
| 103 | 69 | 10.0 | 6.4 | 14.4 | 28.8 | 45.4 |
| 103 | 69 | 20.0 | 6.0 | 20.7 | 48.2 | 41.4 |
| 103 | 69 | 25.0 | 7.1 | 27.4 | 69.4 | 40.7 |

두 압력은 **밀 운전 압력**이지 분말층의 성형 압력이 아니다. 두 번째 행의 \(x_{90}=11.9\)는 Table 3 인쇄값 그대로다.

### 3-6. Fig. 1–4 — 표면력 계산과 코팅 전후의 실제 관측

**Fig. 1, p.3 — 계산선.** [인쇄] \(\rho_p=1000\) kg/m³, \(\Delta\gamma=100\) mJ/m², SAC=100%. [판독] 양축 대수, \(d_p=1,10,100\) µm 주눈금, \(Bo_g\)는 decade 사이 보간(±0.1 decade). 다음은 축 글자가 정상인 높은 \(Bo_g\) 쪽의 대표값이다.

| 표면 | \(d_p=1\) µm에서 \(Bo_g\) | \(d_p=10\) µm에서 \(Bo_g\) |
|---|---:|---:|
| 평활 | 약 \(3\times10^6\) | 약 \(3\times10^4\) |
| 200 nm 돌기 | 약 \(3\times10^6\) (평활선과 거의 만남) | 약 \(4\times10^3\) |
| 40 nm | 약 \(7\times10^5\) | 약 \(7\times10^2\) |
| 20 nm | 약 \(4\times10^5\) | 약 \(4\times10^2\) |
| 10 nm | 약 \(2\times10^5\) | 약 \(2\times10^2\) |

100 µm에서 평활선은 여전히 약 \(3\times10^2\); 10·20 nm 선은 오른쪽에서 서로 순서가 바뀐다 [판독, 같은 눈금]. 세로축 아래 두 지수의 인쇄 순서 문제(§11) 때문에 그 자리의 절대값은 판독 근거로 쓰지 않는다. **같은 \(d_p\)** 에서 선을 비교해야 무게가 고정된 표면력 변화다.

**Fig. 2, p.5 — FT4 측정.** 검은 사각형이 미코팅, 열린 기호가 코팅이다. 아래는 [판독], 가로축 로그의 재료 식별은 Table 1·그림 글자 [인쇄], 세로축 주눈금 0.1 사이 기호 중심, 약 ±0.005–0.01. 여러 기호가 겹친 열은 코팅 후의 폭만 읽었다.

| 호스트 (그림의 공칭 \(d_p\), µm) | 미코팅 \(\varepsilon\) | 게스트를 바꾼 뒤 \(\varepsilon\) 범위 |
|---|---:|---:|
| APAP 11 / 25 | 0.84 / 0.72 | 0.64–0.74 / 0.47–0.56 |
| 유당 15 / 22 / 53 | 0.80 / 0.75 / 0.62 | 0.64–0.71 / 0.56–0.64 / 0.46–0.53 |
| 감자전분 36 | 0.59 | 0.48–0.52 |
| 이부프로펜 72 / 약 130 | 0.59 / 0.55 | 0.47–0.55 / 0.46–0.50 |
| 아스코르브산 223 | 약 0.45 | 0.44–0.45 (거의 겹침) |

[관측] 미세 APAP에는 큰 차이, 굵은 아스코르브산에는 거의 차이가 없다. [저자 해석 p.5] 후자는 이미 무게로 인력을 이겨 무압밀 기준 기공률에 가깝다. “25 µm 이상이면 코팅 후 입도에 무관”은 모든 게스트에 성립하지 않는다. 저자가 든 예외가 OX50이다.

**Fig. 3, p.6 — 부착은 보이지만 SAC의 수치 측정은 아니다.** (a,b) APAP 11 µm/R972P 16 nm, (c,d) 유당 15 µm/티타니아 21 nm. 스케일 바 (a) 10 µm, (c) 20 µm, (b,d) 1 µm [인쇄]. 저배율에서 호스트의 비구형성이 보이고, 고배율에서 표면 위 미세 돌기·국소 군집이 보인다. 저자는 다른 조합도 대표한다고 했지만, 평균에 가까운 시야를 정량 선별한 기준은 [미확인].

**Fig. 4, p.6 — 게스트 크기의 효과.** 아래는 [판독], 가로축 주눈금 10 nm, 실제 기호의 \(d_g\)는 Table 2 [인쇄], 세로축 0.05 눈금 사이 ±0.005–0.01. 연결선은 서로 다른 물질의 점을 이은 것이지 같은 표면에너지로 크기만 바꾼 연속 실험이 아니다.

| 호스트 | 7 nm | 13 nm | 16 nm | 20 nm | 21 nm | 40 nm |
|---|---:|---:|---:|---:|---:|---:|
| APAP 11 µm | 0.645 | 0.670 | 0.690 | 0.713 | 0.679 | 0.735 |
| 유당 15 µm | 0.680 | 0.638 | 0.647 | 0.688 | 0.651 | 0.712 |
| 유당 22 µm | 0.559 | 0.572 | 0.580 | 0.590 | 0.580 | 0.640 |
| APAP 25 µm | 0.47 | 0.49 | 0.47 | 0.52 | 0.50 | 0.56 |
| 이부프로펜 129 µm | 0.477 | 0.494 | 0.465 | 0.483 | 0.465 | 0.474 |
| 아스코르브산 223 µm | 0.44 | 0.44 | 0.45 | 0.44 | 0.44 | 0.45 |

[인쇄 p.6] 식 (1), 예시 \(A=2.50\times10^{-19}\) J로 계산한 최소 인력 게스트 크기: APAP 11 µm에는 7 nm, 유당 15 µm에는 9 nm, 유당 22 µm·APAP 25 µm에는 약 10 nm. **계산 최소점**이다. 7 nm 미만 및 7–13 nm 사이의 게스트가 없어 실험 최소점으로 확정하지 못했다.

### 3-7. Fig. 5–6 — 무엇을 맞췄고 어디까지 비교했나

**Fig. 5, p.7.** 가로축 \(Bo_g\)는 로그(주눈금 1 decade), 세로축 \(\varepsilon\)는 선형(주눈금 0.2); 아래 [판독] 약 ±0.1 decade, ±0.01. 코팅 재료별 점과 공통 적합선을 구분한다.

- 실선은 \(Bo_g\approx1,10,10^2,10^3\)에서 각각 \(\varepsilon\approx0.47,0.53,0.63,0.73\); \(10^6\)에서 약 0.93. **마지막 값 부근에는 실험점이 없다.**
- 아스코르브산은 왼쪽 끝 \(Bo_g\sim0.03\)–0.09, \(\varepsilon\simeq0.45\). 큰 이부프로펜의 역삼각형들은 \(Bo_g\)가 대략 0.3–0.6인 낮은 기공률 구간에 모인다. 더 작은 이부프로펜과 유당 53 µm, 전분은 낮거나 중간인 구간에서 일부 겹친다.
- APAP 25 µm와 유당 22 µm는 굵은 입자군과 미세 입자군 사이를 잇는다. APAP 11 µm(빈 원)와 유당 15 µm(찬 사각형)는 주로 \(10^2\)–\(10^3\) 사이에 있으며 \(\varepsilon\)는 약 0.64–0.74. **같은 \(Bo_g\) 부근에도 수직 산포**가 남는다. 저자는 비구형성과 입도 분포를 이유로 들었다 [p.7].
- 가장 오른쪽 실험점은 분쇄 이부프로펜(마름모) \(Bo_g\sim2\times10^3,\ \varepsilon\sim0.79\). **Fig. 5 범례 자체에 분쇄 이부프로펜 5–28 µm가 들어 있다** [인쇄]. 다음 Fig. 6을 완전히 분리된 시험 세트에 의한 외부 검증으로 세지 않는다.

**Fig. 6, p.8.** 왼쪽은 \(d_p\)(µm), 오른쪽은 \(Bo_g\); 두 가로축 로그, 주눈금 1 decade. 세로축 0.2 눈금 사이 ±0.01, 가로 좌표 ±0.05–0.1 decade [판독].

| 패널·계열 | 특징점과 뜻 |
|---|---|
| 왼쪽, 미코팅 | 약 5–12 µm에서 \(\varepsilon\sim0.82\)–0.83; 약 21 µm에서 0.71로 내렸다가 약 27 µm에서 0.76; 72·130 µm 부근은 약 0.59·0.55. 개별 점이 단조인 것은 아니다. |
| 왼쪽, M5P 20 nm | 약 5–6 µm에서 0.79 → 약 11 µm에서 0.72 → 약 27 µm에서 0.55 → 큰 두 등급 약 0.50·0.48. |
| 왼쪽, TS530 7 nm | 약 7 µm에서 0.65 → 약 11 µm에서 0.62 → 약 28 µm에서 0.48. 약 72 µm에서 0.50으로 조금 오르고 약 130 µm에서 0.48. 두 코팅의 차이는 미세한 쪽에서 크다. |
| 오른쪽, M5P | \((Bo_g,\varepsilon)\sim(0.3,0.49),(20,0.55),(100,0.65),(2\times10^3,0.79)\). |
| 오른쪽, TS530 | 약 \((0.5,0.48),(11,0.48),(50,0.57),(4\times10^2,0.65)\). 중간·높은 구간 일부는 공통선보다 낮다. 오른쪽에는 미코팅 계열이 없다. |

서로 다른 코팅 장치로 만든 한 재료의 점들도 같은 분석으로 정리된다는 근거다. 저자의 표현은 이부프로펜의 \(Bo_g\)가 “about four orders of magnitude”를 걸친다는 것 [인쇄 p.7]; 네 자릿수 정밀도로 맞는다는 뜻이 아니다.

### 3-8. Fig. 7–8 — 표면 설계변수의 **계산** 민감도

**Fig. 7, p.8.** 두 패널 모두 \(\rho_p=1000\) kg/m³, SAC=100%, 식 (10)의 같은 계수 [인쇄]. 아래는 [판독], \(d_p\)의 10·100·1000 µm 로그 주눈금에서, 세로축 0.2 눈금 사이 보간(근접선 포함 약 ±0.01–0.02).

| 위 패널: \(\Delta\gamma=100\) mJ/m², 돌기 | \(\varepsilon\) @ 10 µm | @ 100 µm | @ 1000 µm |
|---|---:|---:|---:|
| 평활 | 0.88 | 0.68 | 0.47 |
| 200 nm | 0.80 | 0.47 | 약 0.44 |
| 40 nm | 0.72 | 0.45 | 약 0.44 |
| 20 nm | 0.69 | 0.45 | 약 0.44 |
| 10 nm | 0.66–0.67 | 0.45 | 약 0.44 |
| 5 nm | 0.67–0.68 | 0.46 | 약 0.44 |

평활과 거친 표면의 차이는 크지만 **더 작은 돌기가 항상 더 좋지는 않다.** 5 nm 선이 중간 호스트 크기에서 다른 나노 돌기 선들 위로 나온다. 굵은 호스트의 거친 표면 선들은 무점착 바닥으로 모인다. 아래 패널은 \(d_g=20\) nm 고정; [인쇄] \(\Delta\gamma=25,50,75,100,150,200\) mJ/m² 순으로 [판독] 10 µm에서 \(\varepsilon\approx0.62,0.66,0.68,0.69,0.71,0.72\). 1 µm에서 여섯 선의 폭은 약 0.90–0.95, 100 µm에서 약 0.44–0.45, 1000 µm에서는 거의 겹친다. **이 논문이 조사한 에너지 범위에서** 돌기 크기가 더 유효한 조절변수라는 해석이지, 표면에너지가 무관하다는 결과가 아니다.

**Fig. 8, p.9.** [인쇄, 그림 안] \(d_g=20\) nm, \(\Delta\gamma=100\) mJ/m², \(\rho=1000\) kg/m³. [판독] \(x\)축 SAC **%**의 로그 주눈금 0.01·0.1·1·10·100, \(y\)축 0.1 눈금; 꺾임 위치 ±0.05–0.1 decade, 기공률 ±0.01.

| \(d_p\) | 작은 SAC의 호스트 직접접촉 평탄부 | 급락 시작 SAC | 충분히 덮인 뒤 평탄부 |
|---|---:|---:|---:|
| 10 µm | \(\varepsilon\sim0.85\) | 약 0.12% | 약 0.69 |
| 25 µm | 약 0.79 | 약 0.05% | 약 0.57 |
| 50 µm | 약 0.74 | 약 0.025% | 약 0.49 |

기하학적 설명을 확인할 수 있다. [카드 산술] 식 (2)에서 \(l_0=z_0\)가 되는 경계 \(S=1.21d_g^2/[(d_p+d_g)^2-(d_p+z_0)^2]\)에 위 조건을 넣어 \(100S\)로 나타내면 각각 약 0.123%, 0.049%, 0.025%. **이 수치는 실험 최소 투입량이 아니다.** 낮은 SAC를 따로 만든 시료는 없었고, 실제 게스트 응집·불균일 부착은 이 기하로 측정되지 않는다.

### 3-9. Fig. 9–10 — 미코팅 표면에서 생기는 역문제

**Fig. 9, p.9.** 가로축 실험, 세로축 예측. **빈 원이 미코팅**, 찬 원이 코팅이다(Fig. 2의 명암 관례와 반대). 세 패널에서 코팅점의 계산은 그대로 두고, **미코팅 표면 가정만** 바꿨다. \(r^2\)는 각 패널 안 인쇄값이며 미코팅만의 별도 적합도라고 표시되지 않았다.

| 미코팅 표면 가정 | \(r^2\) [인쇄] | 빈 원 특징점 [판독] \((\varepsilon_{\rm exp},\varepsilon_{\rm pred})\), 양축 0.2 눈금, ±0.01–0.02 |
|---|---:|---|
| 매끈한 두 구, 식 (3) | 0.884 | 약 (0.44, 0.58), (0.59, 0.74), (0.82, 0.89). 다수 점이 \(y=x\) 위. 직접 접촉 인력을 크게 잡는다. |
| 자연 돌기 전부 200 nm, 식 (1) | 0.896 | 약 (0.44, 0.45), (0.59, 0.52), (0.79, 0.73). 중간 구간 다수가 이번에는 아래. 모든 점이 아래인 것은 아니다. |
| \(d_{\rm asp}=\alpha d_p^\beta\), 식 (11) | 0.931 | 약 (0.44, 0.49), (0.79, 0.77), (0.82, 0.86). 편향은 작아지나 일치선에서 벗어난 점이 남는다. |

**Fig. 10, p.10.** 실선은 식 (11), 파선은 식 (10)의 \(\varepsilon\)를 **±0.02만큼 바꾸는 데 필요한** 돌기 크기 [인쇄]. 통계적 신뢰구간이나 AFM 측정 범위가 아니다. [판독] 양축 로그, 지름 1·10·100·1000 µm, 돌기 10·100·1000·10000 nm 눈금 사이 보간, 약 ±0.07–0.12 decade:

| \(d_p\) | 실선 \(d_{\rm asp}\) | 아래·위 파선 \(d_{\rm asp}\) |
|---|---:|---:|
| 1 µm | 약 100 nm | 약 25–650 nm |
| 10 µm | 약 400 nm | 약 200–730 nm |
| 100 µm | 약 1600 nm | 약 1000–2400 nm |
| 약 500 µm | 약 4200 nm | 아래 가지는 약 100 nm까지 꺾여 내려가고 위 가지는 \(10^4\) nm를 넘는다. |

[저자 해석 p.10] 아주 미세한 \(d_p<5\) µm 및 굵은 \(d_p>200\) µm에서 기공률은 거칠기에 둔감하다. 전자는 높은 \(Bo_g\) 쪽, 후자는 무점착 바닥 쪽이어서, 기공률을 정확히 맞혀도 넓은 범위의 거칠기가 허용된다. 중간 입도, 특히 약 10–100 µm가 이 비교에 더 유용하다.

## 4. ★ 방법

### 4-1. 시료와 장치 — 코팅, 분쇄, 층 만들기를 구분

| 조작 | 장치·조건·산출물 |
|---|---|
| 호스트·게스트 선택 | [인쇄 p.3 §3.1] APAP 두 등급(Mallinckrodt, AnMar), 이부프로펜 두 등급(BASF), 아스코르브산(Ruger), 유당(Sorbolac 400·Granulac 230 및 별도 53 µm 등급), 감자전분(Bob's Red Mill). Cabot TS530·M5P, Evonik 실리카·알루미나·티타니아. 물성은 §3의 표별 수치. |
| LabRAM 건식 코팅 | [인쇄 p.3–4 §3.2.1] Resodyn 진동 혼합기, **플라스틱 원통 지름 8.89 cm·높이 9.525 cm**, 총 분말 60 g, 75 \(g\) 가속도·60 Hz·5 min. 질량 60 g와 진동 가속도의 \(g\)를 구분한다. “all dry coating experiments were performed at 75 g and 60 Hz” [p.4, LabRAM 문단]. |
| 유체에너지 분쇄 + 동시 코팅 | [인쇄 p.4 §3.2.2] 6 quart V-blender에서 250회전, intensifier bar 36,000회전 예비혼합 후 밀에 공급(Table 3). 미코팅 대조군도 분쇄. TS530·M5P만 사용. |
| 일차 입도 | [인쇄 p.4 §3.2.3.1] Sympatec Helos 레이저 회절(Fraunhofer) + Rodos 건식 분산. 압력 0.1–1 bar로 적정, **0.2 bar**에서 분포가 더 변하지 않아 그 조건을 사용. 응집체의 겉보기 입도를 모델에 넣지 않으려는 측정이다. |
| 벌크 밀도 | [인쇄 p.4 §3.2.3.2] Freeman FT4, “25 mm x 25 ml splitting cylindrical vessel”. 꼬인 날 helix angle −5°, 지름 23.5 mm, 끝속도 100 mm/s. 날로 여분 공기와 이전 이력을 줄인 뒤 용기를 분할해 **25 ml**에 남은 질량을 잰다. 3회 반복, 대부분 상대 표준편차 <2%. 25 ml는 충전 높이가 아니다. |
| 표면에너지 | [인쇄 p.4–5 §3.2.3.3] IGC/SEA, 시료 약 350 mg, 사전 실란화 유리관 길이 300 mm·내경 4 mm, 유리솜 마개, 균열·채널이 안 보이게 준비. **32 °C·0% RH**에서 1 h 컨디셔닝. 메탄 기준, He 10 sccm 운반. 알케인(hexane–decane) 및 dichloromethane·ethyl acetate 탐침, 표면의 3%에 해당하는 농도. Schultz 분산 성분 + Good–van Oss 극성 성분. 호스트 면적은 구형 \(x_{50}\) 가정, 게스트 면적은 제조사. 이 온습도는 **IGC 조건**이다. |
| 표면 확인 | [인쇄 p.5 §3.2.3.4] LEO 1530 170 전계방출 SEM, 탄소 스퍼터 코팅. Fig. 3은 코팅 여부의 시각 확인이고, 게스트 간격 분포나 쌍 인발력을 측정한 시험은 아니다. |

### 4-2. 계산과 검증의 범위

표면에너지·입도·진밀도·가정한 SAC → 식 (1)–(5)의 **정적 대표 입자쌍** → 식 (10)의 기공률. 독립적으로 FT4 질량/체적에서 식 (7)의 기공률을 얻어 비교했다. Yu et al. [28]의 기존 식 (10)을 쓰되, 그 연구의 \(F_{\rm vdW}=AKd_p\)와 경험적 거칠기 계수 \(K\) 대신 **게스트 크기·세 접촉·표면 간격**을 명시한다 [인쇄 p.7]. 식 (10)의 \(m,n\) 적합과 미코팅 식 (11)의 \(\alpha,\beta\) 적합은 별개다. 입자 궤적, 접촉망 생성, 시간 적분, 격자, 수렴 해석은 없다.

### 4-3. 이 묶음의 네 질문

| 질문 | 원문 문장 · 위치 | 이 논문에서 말할 수 있는 범위 |
|---|---|---|
| (i) 단단한 구·점접촉 DEM의 한계? | “Rumpf's model only considers a single asperity and is likely to under-predict the cohesive force.” [p.7 §4.2] | **단일 돌기 인력**의 한계다. 한 호스트쌍 안의 세 돌기는 조밀층에서 여러 이웃 접촉이 서로 간섭하는 multi-contact DEM과 다르다. DEM의 허용 겹침·상대밀도 상한에 관한 문장은 없다. |
| (ii) 소성·큰 변형의 어려움, 우회·비용? | “Later developments of the multi-asperity model also incorporated the effect of particle deformation as well as the spatial and size distributions of asperities on the inter-particle force [16].” [p.2 §2] | 변형은 **다른 연구**를 가리킨다. 여기서는 구·지정 돌기의 기하를 쓴다. 소성유동이 어려운 이유, 대체 접촉 법칙, 계산 시간·입자 수는 보고하지 않았다. \(m,n\)은 소성 매개변수가 아니다. |
| (iii) 2D/3D, 차원 전이? | “where \(F_{\rm vdW}\) is the van der Waals force between two spherical coarse particles (hosts) of diameter \(d_p\) coated with guest particles of diameter \(d_g\).” [p.2 식 (1) 아래, 기호만 수식 표기] | 실험은 체적을 가진 **3D 실물층**, 이론은 두 구의 기하. 2D 층 시뮬레이션, 3D 계산층, 2D→3D 전이 시험 모두 없다. |
| (iv) 탈압·되돌아옴? | “In this particular study, the unconsolidated packing of fine dry powders is under investigation” [p.2–3 §2]. | 시험은 무압밀. FT4 용기를 분할하는 것은 하중을 제거하는 시험이 아니다. 탈압 후 잔류 기공·반발량은 없다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.3, 평활·돌기별 \(Bo_g(d_p)\) 계산 | 같은 무게에서도 표면 가정으로 인력이 자릿수만큼 달라진다. 아래쪽 지수 눈금 주의. |
| Fig. 2 · `fig_2.png` | p.5, 코팅 전후 FT4 기공률 | 미세 호스트의 효과와 굵은 호스트의 무효 사례를 함께 비교. |
| Fig. 3 · `fig_3.png` | p.6, APAP/실리카와 유당/티타니아 SEM | 실제 부착 확인과 SAC 정량을 구분. |
| Fig. 4 · `fig_4.png` | p.6, 게스트 크기별 여섯 호스트 등급의 기공률 | 호스트 크기에 따라 돌기 효과가 약해짐; 최소점은 제한된 시험 크기로만 판단. |
| Fig. 5 · `fig_5.png` | p.7, 코팅 분말 전체와 식 (10) | 중력 충전의 결과 전 대조 곡선; 실험점 없는 연장 구간 분리. |
| Fig. 6 · `fig_6.png` | p.8, 이부프로펜 입도별·Bond 수별 재표시 | 장치가 달라도 같은 분석이 가능한 사례; 독립 검증 여부 주의. |
| Fig. 7 · `fig_7.png` | p.8, 돌기 크기와 부착일을 각각 바꾼 계산 | 표면에너지 하나만 바꾸는 민감도 시험의 한계. |
| Fig. 8 · `fig_8.png` | p.9, SAC에 따른 직접접촉→돌기접촉 전환 계산 | 이론적 덮임과 실제 피복률 분리. |
| Fig. 9 · `fig_9.png` | p.9, 평활·고정 돌기·크기 의존 돌기 비교 | 미코팅에서 가정에 따라 과대·과소 예측의 부호가 뒤집힘. |
| Fig. 10 · `fig_10.png` | p.10, 같은 기공률 허용폭에 대응하는 돌기 크기 | 기공률만으로 거칠기를 역산할 때의 식별 한계. |

## 6. Post-processing ★

1. **층의 관측량:** 컨디셔닝·분할 후 \(\rho_b=M_{\rm split}/V_{\rm split}\), 식 (7)로 환산. “where \(\rho_b\) is the bulk density and \(\rho_p\) is the particle (true) density of the host material.” [p.4, 기호만 수식 표기]. 게스트를 포함한 시료를 달지만 식에 지정한 진밀도는 호스트 값이다. 여러 고체상의 혼합 진밀도를 구한 결과로 바꾸어 인용하지 않는다.
2. **쌍의 관측량과 계산값:** 실측 입력은 입도·IGC 에너지 등이다. \(A,l_0,F_{\rm vdW},Bo_g\)는 계산값이다. Fig. 5의 가로 좌표와 세로 좌표가 둘 다 직접 측정된 것은 아니다.
3. **맞춤과 잔차:** Fig. 5는 코팅 표면을 게스트로 정의한 정방향 적합. Fig. 9는 그 \(m,n,\varepsilon_0\)를 유지한 채 미코팅 표면 가정을 시험. Fig. 10은 \(\varepsilon\)의 허용 변화로 거칠기 민감도를 계산한 것이며, 잔차의 표준편차 도표가 아니다.
4. **역방향 사용의 조건:** [카드 산술] 식 (10)만 대수적으로 풀면 \(\varepsilon_0<\varepsilon<1\)일 때 \(Bo_g=\{m/[-\ln((\varepsilon-\varepsilon_0)/(1-\varepsilon_0))]\}^{1/n}\). 이것은 **이 경험식 안의 등가 \(Bo_g\)**다. 벌크값 하나로 여러 쌍의 인력, 표면에너지, 거칠기, SAC를 나누어 결정하지 못한다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 비교 항목 | 이 논문 쪽 값 · 조건 · 위치 |
|---|---|
| 출발 상태 | 건식, 외부 압밀 없음, FT4 날 컨디셔닝 뒤의 실물층; 25 ml, 3회 반복, 식 (7) [인쇄 p.4]. |
| 쌍력의 정의 | 대표 구형 호스트 두 알, 세 돌기, \(z_0=0.4\) nm, 호스트 무게로 정규화 [인쇄 p.2–3 식 (1)–(5b)]. |
| 벌크 비교선 | \(\varepsilon_0=0.44\) 고정, \(m=3.09,\ n=0.224\) 적합 [인쇄 p.7 식 (10)]. |
| 미코팅 불확실성 | 평활·200 nm·식 (11) 가정의 패널 \(r^2=0.884,\ 0.896,\ 0.931\) [인쇄 Fig. 9, p.9]. |
| 분업상 위치 | 충전·벌크 기공만. 접촉망 수송·퍼콜레이션·Furnas dip·힘 사슬·파괴, 입자 소성 형상·응력장, 압밀 기공·Heckel 자료는 없다. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 가져갈 것 | 한정어 |
|---|---|---|
| **단계 0** | 초기 기공의 연산자와 상태를 함께 기록한다: 층 준비법, 분할·측정 체적, 질량, 진밀도의 주체, 측정 시점(식 (7)). | 같은 “기공률”이라도 느슨한 층·가압층·탈압층은 다른 관측값이다. |
| **단계 4 — 붓기 부분만** | 순수 분말을 누르기 **전** 출발층의 입도와 점착을 함께 기록할 이유. Fig. 2의 같은 등급 전후 비교는 입도축만으로 부족함을 보인다. | 이후 가압이나 항복값 적합은 다루지 않았다. 컨디셔닝 층과 단순 투하층의 일치는 별도 실험 대상. |
| **단계 5 — 초기조건만** | 복합계 계산으로 넘길 때도 어느 입자쌍의 표면이 코팅되었고 어느 분모로 힘을 정규화했는지 남긴다. | 서로 다른 두 호스트 분말의 혼합·재밍·하중 분담은 이 논문의 실험이 아니다. |
| **후보 D0** | 동일 호스트의 중력 충전이라면 접촉 모델의 대표 인력과 무게를 별도로 출력하고, \(F/W\) 대 초기 기공의 방향을 견줄 수 있다. | 세 돌기 합력은 DEM 법선 스프링·접선 마찰·분리 일·작용거리의 한 세트를 주지 않는다. |
| **조건 R5** | \(\varepsilon_0\)는 지정, \(m,n\)은 벌크 자료에 적합, 미코팅이면 \(\alpha,\beta\)도 별도 적합이라는 장부를 본뜬다. | 이 논문 자체가 “한 모델 한 값 맞춤”을 실증한 것은 아니다. |
| **결과 전 대조 항목** | 같은 준비법에서 ① 코팅 전후 \(\Delta\varepsilon\), ② 무점착 기준층 접근 여부, ③ 중간 입도에서 거칠기 가정별 잔차의 **방향**을 먼저 정해 둔다. | 문헌 곡선은 외부 대조선이다. 우리 DEM·MPM을 이 곡선이나 서로의 결과에 맞추지 않는다. |
| **흐름 밖: 믹서 점착 설정** | 조건마다 \(d_p,\rho_p,\gamma_p,\gamma_g,d_{\rm asp},SAC\)의 출처와 \(F\)의 경쟁력을 적는다. 코팅 전·후 표면을 별개로 취급한다. | 진동기 운전 중의 관성·접촉 하중과 정지층의 중력은 다르다. 식 (5a)의 분모를 바꿔 놓고 식 (10)의 계수를 재사용할 근거는 없다. |
| **직접 근거 없음** | 단계 1·2·3·6·7; 후보 A′-0·A·A′·B·C·C′·M0; U0–U6; 조건 R1–R4·R6·R7 | 격자·다속도장·미끄럼 분리·응력·형상 변형·되돌아옴·파괴·압밀 후 피복/수송 시험이 없다. Fig. 3은 코팅 직후의 SEM이다. |

**랩 기준과의 경계:** 우리 순수 SE의 압밀 기공률 10–13%, LPSCl 진밀도 1.64 g/cm³는 고정된 랩 기준이다. 문헌 \(\varepsilon_0=0.44\)와는 **재료도 측정 상태도 달라** 수치 판정에 쓰지 않는다. 우리 DEM의 18배 연화 \(E_{\rm eff}=1.35\) GPa는 재배열·입계 미끄럼·미세 파괴 등 빠진 입상 기전을 모은 유효값이며 물성이 아니다. 이 논문에는 그 값이나 DEM Heckel \(P_y=138\) MPa, MPM \(E=1.53\) GPa·\(\sigma_y=0.30\) GPa·\(\nu=0.49\)와 직접 견줄 영률·항복·탈압 측정이 없다. 두 모델은 각각 우리 실험과 대조한다. 둘의 일치는 교차검증, 차이는 모델 한계의 정량이다.

## 9. 적용 인사이트

1. **출발층 비교를 압밀 비교보다 앞에 둔다.** 같은 입도·준비법의 코팅 전후를 짝지어 \(M,V,\rho_{\rm true},\varepsilon\)를 남긴다. Fig. 2에서 APAP 11 µm는 차이가 크고 아스코르브산은 거의 없다. 코팅에 민감한 시료와 둔감한 대조 시료를 함께 두는 근거다.
2. **\(Bo\) 숫자만 보고하지 않는다.** 접촉 상대, 힘의 단위값, 분모의 입자와 무게를 함께 적는다. 큰 호스트 위의 나노 게스트가 돌기인 경우와 독립된 이종 입자가 섞이는 경우는 다른 문제다. 중력 충전용 수와 가동 중 믹서용 힘의 비도 따로 둔다.
3. **미코팅 힘의 후보를 기공률 하나로 결정하지 않는다.** Fig. 9는 평활과 고정 돌기 가정이 반대 부호의 오차를 낼 수 있음을, Fig. 10은 같은 허용 기공 오차에 넓은 돌기 범위가 들어옴을 보인다. 표면 관찰·AFM 또는 독립 쌍 인발력과 함께 좁힐 항목이다.
4. **SAC 장부를 둘로 나눈다.** 식 (6)의 투입량 기반 SAC와 영상 등으로 확인한 실제 덮임을 별개 칸에 기록한다. Fig. 8의 계산 꺾임을 믹서의 실험 임계 투입률로 쓰지 않는다.

## 10. 인용 가능 문장

아래 따옴표는 원문의 영어 문장 또는 연속 구절이다. 앞의 한국어는 각 구절이 뒷받침하는 범위다.

| 용도 | 원문 | 위치 |
|---|---|---|
| 대상 | “This study investigates the effect of the van der Waals force on porosity of powder beds consisting of fine cohesive particles.” | p.1 초록 |
| 코팅의 의미 | “Dry coating is utilized to modify the surface roughness of particles in order to further elucidate this effect.” | p.1 초록 |
| 접촉 기하 | “three asperities in contact defining the separation distance” | p.2 §2 |
| SAC | “The surface area coverage (i.e. number of guests on the host's surface) dictates the spacing between guest particles thus influencing the host–host separation distance.” | p.2 식 (2) 아래 |
| 힘만으로는 부족 | “cohesive forces alone do not qualify powder cohesiveness.” | p.3 식 (5b) 아래 |
| Bond 수의 범위 | “Strictly speaking, the granular Bond number is a dimensionless parameter for inter-particle cohesion which in general cannot simply predict the complex behavior of particle ensembles.” | p.3 §2 |
| 대표 입도 | “Host particle size \(d_p\) is assumed to be equal to the median particle size \(x_{50}\) for all calculations.” | p.3 §3.1.1, 기호 수식 표기 |
| 투입량의 뜻 | “This weight of guest is otherwise known as 100% surface area coverage (SAC).” | p.4 식 (6) 아래 |
| 층 준비 목적 | “to remove excess air, remove any historic effect of the material, and to create a uniform powder bed.” | p.4 §3.2.3.2 |
| 질량 측정 | “The mass of the material in the vessel is recorded to obtain the bulk density (mass of powder/volume of vessel).” | p.4 §3.2.3.2 |
| 코팅 관측의 예외 | “dry coating nano-sized guests onto the host particles significantly decreases the porosity in all cases except for ascorbic acid.” | p.5 §4.1 |
| SEM 해석 | “Here, it can be easily visualized that nano particle coatings act as artificial asperities.” | p.5 §4.1 |
| 두 힘 항 | “Whereas overly large guests can increase the host–guest contribution to the van der Waals force (second term on the r.h.s of Eq. (1)), very fine guests can increase the host–host contribution (first term on the r.h.s of Eq. (1)).” | p.6 §4.1 |
| 최적 크기 검증 한계 | “Since intermediate guest sizes between 7 nm and 13 nm were not experimentally investigated, the existence of an optimum again cannot be verified.” | p.6 §4.1 |
| 에너지 효과 분리 한계 | “guests of the same size but different surface energy could not be obtained.” | p.6 §4.1 |
| 관측에 대한 인과 해석 | “improved bulk powder properties after dry coating can be attributed to the reduction in the van der Waals force between particles.” | p.7 §4.2 |
| 적합 방향 | “As granular Bond number increases, the porosity also increases.” | p.7 §4.2 |
| 방법의 지위 | “Though only a fitting was accomplished in this study” | p.7 §4.2 |
| 전환의 성격 | “The transition from host–host to host–guest contact and corresponding decrease in porosity is abrupt and occurs at very low SAC (<1%) and is dependent on host particle size.” | p.8 §4.3 |
| SAC 실험의 부재 | “SAC was not experimentally investigated in this study” | p.9 §4.3 |
| 평활 가정의 문제 | “assuming a smooth surface for non-dry-coated particles grossly overestimates the predicted porosity in most cases.” | p.9 §4.4 |
| 역추정 한계 | “even accurate prediction in the porosity may not allow precise determination of the surface roughness.” | p.10 §4.4 |
| 식 (11)의 외삽 | “Its utility outside of this study may be limited” | p.10 §4.4 |

## 11. 주의/한계

**원문 내부 불일치·표기 문제**

- p.2 §2 서두는 점착 미분말의 비이상적 성질에 “low porosity”를 포함한다. 초록·p.5 본문·Fig. 2의 관측과 식 (10)의 방향은 **강한 점착 → 높은 기공률**이다. 해당 한 구절을 결과로 인용하지 않는다.
- 같은 조건 (10 µm 평활 표면 · Δγ 100 mJ/m² · ρ 1000 kg/m³) 의 예측 기공률이 Fig. 8 의 호스트–호스트 평탄부에서는 0.853 [판독] 으로 원문 식 (1)–(5b)·(10) 을 다시 계산한 값과 같지만, Fig. 7 위 패널의 평활 선 10 µm 에서는 0.881 [판독] 이다. 원문은 이 차이를 설명하지 않는다 (11-30 독립 원문 대조 · §3 의 Fig. 7 칸은 인쇄된 그림을 따름).
- Fig. 1의 세로축은 아래쪽에서 위→아래 \(10^2,10^0,10^1,10^{-1}\)로 인쇄되어 지수 순서가 뒤집힌다. §3-6의 정량 판독은 정상 순서인 부분에 한정했다.
- p.3 §3.1.2 구매 설명은 16 nm 실리카를 **R972**, Table 2 및 Fig. 2·3은 **R972P**로 표기한다. 표 기록은 Table 2를 따랐다.
- Fig. 8 캡션 끝에는 “SAC = 100%”가 있지만 가로축·본문은 SAC를 바꾼 계산이다. 그림 안 고정 조건은 \(d_g,\Delta\gamma,\rho\). [카드 산술 §3-8] 식 (2)로 계산한 0.123·0.049·0.025% 꺾임도 가변 가로축과 맞는다.
- p.8은 매우 작은 5 nm 게스트에서 기공률이 다시 높아지는 이유를 “the contribution of guest–host attractive forces”라고 쓰지만, p.6의 항별 설명은 **작은 게스트에서 호스트–호스트 항 증가**다. [카드 산술 p.2 식 (1)·(2)] SAC=1, \(d_g\ll d_p\)면 \(l_0\simeq d_g\), 첫 항 \(\propto d_p/d_g^2\), 둘째 항 \(\propto d_g\). \(d_g\)를 절반으로 줄이면 대략 첫 항은 4배, 둘째 항은 1/2이다. 결과 방향과 원인 항의 이름을 구분한다.
- Fig. 9 하단 패널 제목은 \(d_{\rm asp}=\alpha d_p\)로 보이나, 같은 패널의 \(\beta\), 캡션, 식 (11), Fig. 10은 **\(d_p^\beta\)**다. 또 p.10 Notation에는 \(\alpha\) 단위가 \({\rm m}^{\beta}\)라고 되어 있다. [카드 산술] 식 (11)의 차원은 \([\alpha]={\rm m}^{1-\beta}={\rm m}^{0.4}\)로 본문·캡션의 수치 단위와 맞는다.
- p.10은 10 µm의 추정 돌기를 문헌 범위 **60–380 nm**와 합치한다고 설명한다. [카드 산술] 인쇄 계수로 \(4.0\times10^{-4}(10^{-5})^{0.6}\ {\rm m}=400\) nm. 범위 상단에 **가깝지만 엄밀히 안에 있지는 않다**. 문헌 범위도 이 시료의 직접 측정값이 아니다.

**실험·모델의 경계:** 건식·비압밀·vdW 우세를 가정했다. 모세관력·정전력·가동 중 관성·압력에 의한 변형을 포함하는 적합이 아니다. 표면에너지와 입도의 독립 효과, 실제 SAC의 분포, 시료별 직접 접촉력의 검증이 없다. Fig. 5의 산포에 형상·입도 분포의 영향이 남는다. Fig. 9의 \(r^2\) 상승은 계수를 추가한 같은 자료 안 비교다. 다른 물질에 대한 예측 성능의 보증이 아니다.

## 12. 참고문헌 — 우리가 더 볼 것

원문 p.11 목록 표기 기준. DOI는 해당 항목에 인쇄되지 않아 보충하지 않았다.

- [15] Y. Chen, J. Yang, R. Dave, R. Pfeffer, Fluidization of coated group C powders, AIChE J. 54 (2008) 104–121. — 세 돌기 접촉식과 SAC의 기원; 유동화에서는 경쟁력이 달라진다.
- [16] Y. Chen, L. Jallo, A. Quintanilla, R. Dave, Characterization of particle and bulk level cohesion reduction of surface modified fine aluminum powders, Colloids Surf., A 361 (2010) 66–80. — 변형·돌기 분포를 고려한 후속 모델이라는 p.2 언급의 원출처.
- [18] Y. Chen, M. Quintanilla, J. Yang, J. Valverde, R. Dave, Pull-off force of coated fine powders under small consolidation, Phys. Rev. E. 79 (2009) 041305. — 작은 압밀 뒤 인발력; 이 논문의 무압밀 벌크 적합과 분리해 볼 자료.
- [28] A. Yu, C. Feng, R. Zou, R. Yang, On the relationship between porosity and interparticle forces, Powder Technol. 130 (2003) 70–76. — 식 (10)의 선행 연구와 자연 거칠기 처리.
- [29] E. Beach, G. Tormoen, J. Drelich, R. Han, Pull-off force measurements between rough surfaces by atomic force microscopy, J. Colloid Interface Sci. 247 (2002) 84–99. — 자연 돌기·인발력을 벌크 기공과 독립적으로 확인할 근거.

## 13. [미확인] 목록

- 기공률 측정 및 LabRAM 코팅 중의 온도·습도; IGC의 32 °C·0% RH를 대신 쓸 수 없다.
- 실제 SAC 측정값·시야별 분포, 코팅 전 호스트의 직접 AFM 거칠기, 각 쌍의 직접 인발력.
- FT4 층의 실제 충전 높이·용기 벽 재질·조건별 개별 반복값. 금형·롤·성형 벽 시편과 가압·탈압 치수는 이 시험에 없다.
- 실험점 원표, \(m,n,\alpha,\beta\)의 불확실성·적합 가중치·독립 hold-out의 명시.
- 믹서 내 동적 점착·분리 거리·쌍별 혼합률, 압력별 충전 기공·탈압 회복·소성 물성. DEM 입자 수·격자·시간 비용은 해당 계산 자체가 없다.

## 🔗 관련 카드

- `capece2015` — [F]가 가리킨 같은 제1저자의 후속 인용. 이 카드의 연결점은 **대표 입자쌍 \(F_{\rm vdW}/W_g\) → 무압밀 FT4 기공률**이다. 후속 카드의 2차 인용 문장은 제공되지 않아 오류 판정은 보류한다. 정본 확인 못 함 (API).

<!-- 끝 보고
slug: capece2014_porosity_prediction_particle_interactions_dry_coating_cohesive_powders · 카드 약 370줄 · 크롭 첨부로 본 10 / 안 본 3(표는 PDF에서 확인)
INDEX_DEM 절 제안: 압밀 전 충전 — 표면 거칠기·건식 코팅·중력 Bond 수 (실험 + 쌍력 모델)
서지: queue의 M. Aloia·C. Muchira는 첫 쪽에서 Marie Aloia·Charles Muchira; 제목·권·쪽·연도·DOI 일치
핵심: Bo_g=F_vdW/W_g; ε₀=0.44 고정, m=3.09·n=0.224 적합; 실험 SAC는 이론 투입량 100%
카드 문제: 원문 내 Fig. 1 지수·Fig. 8 캡션·Fig. 9 지수/식 (11) 단위·R972/P·작은 돌기 힘 항 등 §11; capece2015 인용문 미제공
남은 [미확인]: 실제 SAC·미코팅 직접 거칠기/인발력·FT4 온습도
못 한 것: 정본 대조·참고문헌 쪽 그림 재대조·파일/크롭 쓰기·INDEX/비교 문서 수정·커밋·push
comparison_vs_ours_DEM: 컨디셔닝 후 압밀 전 ε와 대표 호스트 무게 기준 Bo를 별도 외부 대조 항목으로
남의 카드 관련 줄 제안: cape ce 후속 카드(capece2015) → 이 카드: 세 돌기 vdW/입자 무게로 무압밀 기공률을 비교한 선행 실험
의도 대조: 채움 (믹서 동적 점착으로의 전이는 일부)
-->
- 이 논문을 인용한 카드 [메인 세션 연결 2026-11-30]: [`capece2015_multicomponent_granular_bond_number_cohesive_blend_flow_function`](capece2015_multicomponent_granular_bond_number_cohesive_blend_flow_function.md)
