<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model`
본 카드 (꼴) = [E] chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed. 대상 = 후보 N-124 · batch 189.
쪽: 본문 PDF p.1은 소개 표지, p.2–7 = Mater. Horiz. 인쇄 6380–6385. 아래 p.는 PDF 쪽, SI p.는 별도 20쪽 SI의 쪽 번호. SI의 표제는 출판 논문 표제와 다르다.
[인쇄] = 본문·표·캡션·그림 안 글자, [판독] = 첨부 크롭에서 축 눈금 사이를 눈으로 보간한 근삿값(오차는 판독폭이지 실험 오차가 아님), [카드 산술] = 근거 값과 식으로 계산, [카드 판정] = 해석, [미확인] = 받은 본문+SI에 해당 정보 없음. 저장소 내용 미제공은 원문에 없는 것과 구별한다.
첨부로 본 크롭: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_S1.png, fig_S2.png, fig_S3.png, fig_S4.png, fig_S5.png, fig_S6.png, fig_S7.png, fig_S8.png, fig_S9.png, fig_S10.png. 미첨부 tab_S1.png, tab_S2.png, tab_S3.png의 값은 SI p.11 표 글 층에서 읽었다. Fig. 5는 본문 p.6 쪽 그림·첨부 크롭 모두에 있다(추출기 끝 번호 경고 해당 없음).
손 크롭·다시 자른 것 없음. 저장소 문서·소스·입력 파일은 첨부되지 않아 보지 않았고 repo 크롭도 없음. 정본 확인 못 함 (API). -->
# 두꺼운 NMC811 양극 중앙이 먼저 탈리튬화되는 이유 — TWIF-Li는 이온·전자 전도도를 맞춘 모델이 아니라 두 상의 굴곡도 가중 거리와 계면 Li 가용량으로 플럭스를 배분한 2D 모델이다. C/10·C/5의 중성자 깊이 분포를 재현하지만 방전 말기 Li 손실·전압·종료 시각은 예측하지 않으며 ‘parameter-free’에도 확산식 적합은 있다 — Adam et al. (Materials Horizons 2026)

> slug `adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model` · DOI `10.1039/D6MH00464D` · type `실험 (operando neutron radiography · GITT · FIB-SEM) + 이론/계산 (TWIF-Li · 고정 2D 단면 유한체적 질량수송 · DEM/MPM 아님)` · PDF `80366f77-124._Operando_neutron_radiography_validates_a_parameter-free_transport_kinetics_model_for_thick_solid-state_battery_cathodes.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Operando neutron radiography validates a parameter-free transport–kinetics model for thick solid-state battery cathodes
> **저자 · 소속**: Andre Adam‡ᵃᵇ, Chanho Kim‡ᵃ, Yuanshun Liᵃᶜ, Yuxuan Zhangᵈ, Jean-Christophe Bilheuxᵈ, Xianglin Liᵇᵉ, Lei Chengᵃ, Hassina Bilheuxᵈ, Guang Yang*ᵃᶠ. ᵃ Chemical Sciences Division, Oak Ridge National Laboratory, Oak Ridge, USA; ᵇ Department of Mechanical Engineering, The University of Kansas, Lawrence, USA; ᶜ Department of Chemical and Biomolecular Engineering, University of Tennessee Knoxville, Knoxville, USA; ᵈ Neutron Scattering Division, Oak Ridge National Laboratory, Oak Ridge, USA; ᵉ McKelvey School of Engineering, Washington University in St. Louis, St. Louis, USA; ᶠ Bredesen Center for Interdisciplinary Research and Education, University of Tennessee Knoxville, Knoxville, USA. ‡ 공동 제1저자, * 교신 yangg@ornl.gov. *Materials Horizons* **13** (2026) 6380–6385, DOI 10.1039/d6mh00464d [인쇄 p.2, 7].
> **이웃 카드 (링크만)**: [`kim2026_operando_neutron_thick_nmc811_interior_hotspot`](kim2026_operando_neutron_thick_nmc811_interior_hotspot.md)
> **절대값 전이**: 안 된다 — 정해진 조성·가압 상태의 투영 영상, 필터링한 단일 2D 단면, 실험 종료 시각을 쓴 결과다. 옮길 것은 굴곡도 정의·계면 분류·깊이별 대조법이지 전도도, 3D 경로 길이, 압밀 물성이 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**중앙 핫스폿에 대한 직접 관측은 충전 중 중앙의 Li 농도가 양 끝보다 더 떨어진다는 것이고, 그 분포를 설명하는 모델 근거는 중앙에서 이온·전자 *가중 거리의 차*가 작아지도록 만든 TWIF-Li 계면식이다.**

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| STEP4 반응분포: ‘중앙’은 무엇을 보고 안 것인가? | 약 140 µm 깊이 범위에서 면내 평균한 Li 변화량의 시간 지도. C/10 충전 말 중앙을 50% 고갈 등고선이, C/5에서는 35% 등고선이 둘러싼다. 개별 접점의 전류를 촬영한 것은 아니다. | [인쇄] p.4–5, Fig. 1, Fig. 3, Fig. 4 |
| 이온·전자 ‘저항 균형’의 실체는? | `τe dcc ≈ τion dSE`일 때 충전의 기하 가중치가 최대. 같은 RVE에서 구한 `τe,AM = 1.436`, `τion,SE = 1.380`. σion·σe의 절대값, 두 전위장, 국소 과전압을 푸는 식은 없다. | [인쇄] p.4 식 (2)–(4), SI p.9–12 식 (S13)–(S18), Fig. S4, Table S1 |
| 가중치가 필요한 증거는? | 계면 면적만 쓰면 평균 고갈은 비슷해도 중앙 무늬가 안 나온다. 거리 가중치를 넣으면 무늬가 나오고 **크기**를 과대예측한다. Li 가용량, 농도 의존 확산, 작은 단면 조각 제거까지 넣어야 관측에 가까워진다. | [인쇄] SI p.12–14, Fig. S5, Fig. S6 |
| ‘parameter-free’는 맞춘 수가 0개인가? | 저자의 좁은 주장 = 사이클 곡선에 맞춘 반응계수 없이 두 전류를 설명. 그러나 GITT–중성자 자료로 `Dtrace`, `cmax`를 적합하고, 충·방전 가중함수를 관측에 따라 다르게 선택하며, C/25 외삽에는 `cmax`도 변경한다. | [인쇄] p.2, 5–6; SI p.5–6, 11–14 |
| 어디까지 검증했나? | C/10 충전 끝 평균 고갈 **모델 51.2%, 실험 53.2%**(본문 수치). C/10 방전은 후반에 깊이 차가 작아지고 C/5 방전은 불균일이 남는다. C/25와 C/8.3은 중성자 검증 없음. | [인쇄] p.5–6, Fig. 3–5; SI의 오차 표기 충돌은 §11 |

⛔ **‘두 전도도를 측정해 저항이 같은 지점에서 반응한다는 것을 증명했다’고 인용하면 안 된다.** 농도 지도의 일치는 제안한 거리 가중식과 양립한다는 증거다. 특히 방전에는 같은 거리 가중식을 쓰지도 않는다. 후보 표의 **STEP4 반응분포**는 정독 지시서의 **단계 4(순수 SE 압밀)**와 다른 이름이다. 이 논문의 계획상 자리는 **단계 7 / 흐름 밖: 반응분포 검증**이다.

## 0-1. ★ 고른 의도 대조

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| “kim2026_operando의 기전 주장 (‘이온·전자 저항 균형’)의 실제 근거 TWIF-Li 모델” | **채움 — 단, ‘균형’의 정의를 좁혀야 함** | p.4 식 (3)의 차이는 `τe dcc − τion dSE`. [카드 산술] Table S1과 식 (3)으로 기하 가중치 꼭짓점은 집전체에서 `1.380/(1.436+1.380) = 0.490 H`. 독립적인 저항 측정이 아니라 중앙 우선 반응을 구현한 모형이다. [인쇄] LiNbO₃-coated NMC811/LPSCl, 30 mg AM cm⁻², 운전 중 30 MPa(SI p.2; p.3). |
| “그 논문 안에 모델 결과 없음” | **이 논문에 결과가 있는 것은 채움 / Kim 원문 안의 부재는 kim2026 카드 기록과 맞음** | 이 논문 Fig. 3b, Fig. 4b가 Fig. 3a, Fig. 4a 실측과 짝인 계산 결과다. p.7 ref. 18 (C. Kim et al., *Energy Storage Mater.*, 2026, 86, 105009) 은 같은 그룹의 다른 논문 (건식 단결정 NMC811 부동태화 · kim2026 카드의 참고 [9]) 이고, 이 논문은 그것을 SE 수송이 AM 보다 세 자릿수 이상 빠르다는 근거로만 인용한다 (refs 17, 18 · p.4). 후보 표의 Kim 관측 논문 (*Mater. Today* 99 (2026) 103484) 은 이 논문 참고문헌 목록에 없다. kim2026 카드 L27 · L163 은 그 논문 안에 모델 그림·수치가 없고 TWIF-Li 는 그 논문의 참고 [26] (= 이 논문, L281) 으로만 인용된다고 적는다 — Kim 원문을 다시 연 것은 아니다 [메인 세션 대조 2026-11-30]. |
| “모델 입력 확인 필요” | **채움 (출판 모델)** | FIB-SEM 270 nm/pixel, AM/SE/기공, 활성 AM–SE 면적, 상별 굴곡도, 초기 이동 Li 농도, GITT 적합 확산식, 인가 전류밀도와 충전·전체 시간. 실측은 누른 채 운전; 진밀도 기준의 기공률·운전 온도 [미확인]. [인쇄] Fig. 2; SI p.2, 4–12, Table S1–S3. |
| “σ 값 확인 필요” | **수치 없음** | 본문·SI에 수송 입력 `σion`, `σe` (S m⁻¹) 없음. SI 식 (S3)–(S5)의 `σ`는 **중성자 단면적**이다. `D`(m² s⁻¹), `τ`(무차원)와도 구별해야 한다. |
| 공개 코드와 출판 모델의 일치·기본값 | **일부** | p.7 및 SI p.7 각주 URL은 제공된 저장소 URL과 같다. 커밋의 소스·입력 본문은 미제공. 실험값을 코드 기본값으로 옮기지 않았다(아래 ‘저자 공개 코드 · 자료’). |

## 1. 한 줄 요약

양극 깊이마다 **어느 접촉에서 얼마나 Li를 꺼내는지**를 기하와 국소 포화도로 정하고, **빠져나간 Li를 입자 내부에서 얼마나 빨리 보충하는지**를 농도 의존 확산으로 정하면, 평균 용량만으로는 안 보이는 충전 중앙 고갈과 전류에 따른 방전 분포 차를 상당 부분 설명할 수 있다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Andre Adam · Chanho Kim (공동 제1저자) 외, Guang Yang 교신 | *Materials Horizons* 13, 6380–6385 (2026), Communication | 10.1039/D6MH00464D | Si 음극 / LPSCl / LiNbO₃-coated NMC811 복합 양극, VGCF·PTFE 포함 | 실물 셀 투영 방사선 영상 + GITT + FIB-SEM 단면 기반 2D FVM |

[인쇄] p.1은 연구 소개 표지(Vol. 13, No. 13, 7 July 2026), 논문 첫 쪽은 p.2: 접수 11 March, 승인 6 May, 출판 14 May 2026. SI p.1 표제는 *Supplemental Information: A Non-Empirical Model for Lithium Transport in Composite ASSB Cathodes, Validated by Operando Neutron Radiography*. 앞선 동일 화학계의 성능 논문(p.3, ref. 16)과 목적을 구별한다. 여기서 목표량은 기록 용량이 아니라 **시간과 깊이에 따른 Li 농도 변화**다.

## 3. 핵심 수치

### 3-1. 어디에 어떤 플럭스를 주는가

- **공간과 상** [인쇄 p.4, Fig. 2; SI p.7–10]: `y=0` 집전체, `y=H` 양극–SE 분리층 경계, 횡방향 주기. AM–SE 접면만 Li 교환 활성, 비활성 접면은 질량 플럭스 0. 복합체 안 SE상의 농도는 일정하게 놓는다. SE가 **기하에서** 빠지는 것은 아니다. SE의 연결 경로는 굴곡도 계산에, SE와 AM의 접촉은 경계조건에 남는다.
- **기준 플럭스** [인쇄 p.4 식 (1)]: `J* = I₀/(zF Σsᵢⱼ)`. `I₀`는 인가 전류밀도, `sᵢⱼ`는 제어체적의 활성 면적, `z`는 전하수, `F`는 패러데이 상수. 식 (2) = SI 식 (S15)는 `J*(t) = Σᵢⱼ Wᵢⱼ I₀/(zF Σsᵢⱼ)`로 인쇄. SI 식 (S16)의 **국소** 식은 `J*ᵢⱼ = Wᵢⱼ I₀/(zF sᵢⱼ)`이다. 분모가 다르므로 원문 식을 그대로 한 줄의 보존형 코드라고 보면 안 된다(§11).
- **충전** [인쇄 p.4–5 식 (2)–(4); SI p.12 식 (S17), (S18)]:
  \[
  W_{ij}=w_1(y)w_2(x,y,t),\qquad
  w_1=2\!\left[1-\left(\frac{\tau_e d_{\rm cc}-\tau_{\rm ion}d_{\rm SE}}{\tau_{\max}H}\right)^2\right],\qquad
  w_2=\sqrt{c_{ij}(t)/c_{\rm sat}} .
  \]
  `dcc=y`, `dSE=H−y`, `τmax=max(τe,τion)`. `csat`은 식 (4)에서 pristine AM의 Li 농도라 설명한다. `w₁`은 시간 불변이고, `w₂`는 계면이 고갈될수록 작아진다. 식 (5)의 적합 상수 `cmax`와 초기값 `c₀`는 표에서 구분한다.
- **중앙이 나오는 이유** [카드 산술, 식 (3), Table S1, Fig. 3 깊이축]: 거리 차가 0일 때 `w₁=2`. `y*/H=0.490`, `H≈140 µm`이면 `y*≈68.6 µm`. `w₁(0)=2[1−(1.380/1.436)²]≈0.153`, `w₁(H)=0`. **상별 τ가 완전히 같아도** 중앙과 양 끝의 차는 남는다. 따라서 ‘τ 두 값의 차이가 크기 때문에 중앙 고갈이 생겼다’는 요약도 정확하지 않다. 이 꼭짓점은 `w₁`의 것; 실제 농도 최솟값은 계면 분포·`w₂`·입내 확산의 결과다.
- **방전** [인쇄 p.5; SI p.14–15 §5.2]: `w₁`을 빼고 “the complement of w2”만 쓴다. 빈자리가 많은 곳을 먼저 채우다가 저율에서는 두께 방향 보충량이 비슷해진다는 규칙이다. 방전 complement의 별도 명시식이 없어 `1−√(c/csat)`인지 `√(1−c/csat)`인지 구현을 이 자료만으로 확정하지 않는다.
- **굴곡도 규약** [인쇄 SI p.9 식 (S13) `D_eff,max = εD` · SI p.10 식 (S14) **`τ = D·ε/D_eff`** · Fig. S4]: 각 전도상만 열어 정상 Laplace 확산을 풀고, 직선 통로의 최대 `D_eff,max=εD`(S13)에 견준 비가 이 논문의 τ(S14)다 — 곧 `D_eff=εD/τ`, τ ≥ 1, 곧은 관 다발이면 τ = 1 [인쇄 SI p.10]. `ε`는 여기서는 대상 통로상의 분율로 읽어야 하며 전체 양극의 빈 기공률이 아니다. 시험용 `D`는 임의의 상수. **이 τ 는 우리 규약의 tau2 (수송 tortuosity = 문헌의 tortuosity factor · 제곱근 아님) 자리다** — `D_eff/D=ε/τ`. `ε/τ_len²` 표기를 쓰는 자료에서는 이 τ 에 대응하는 것이 `τ_len²` 이고, √τ 를 이 τ 와 비교하지 않는다. 저자는 τ 를 “geometric parameters” 라 부르지만 (SI p.10) 값은 확산 풀이에서 역산한 것이지 최단경로의 길이비를 잰 것이 아니다. 저자가 이 τ 를 다시 **거리 승수** (`τ·d`, SI p.12 식 (S17) 설명)로 쓴 지점이 TWIF-Li의 가정이다.

### 3-2. 입력의 출처 — 무엇을 쟀고 무엇을 정했나

| 양 | 값 · 출처 | 모델에서의 역할 |
|---|---|---|
| `τLi⁺\|SSE`, `τe⁻\|AM` (Table S1 표기 · 이 카드의 `τion` · `τe`) | **1.380, 1.436**, [인쇄] SI p.10–11 Fig. S4, Table S1 — 식 (S14) 의 τ (우리 tau2 자리 · 제곱근 아님) | 같은 단면에서 각각 계산한 고정 기하 입력. 전자 통로의 대리 상은 AM; VGCF 별도 전위장 없음 |
| 공간·시간 샘플링 | **270.0 nm/pixel**, **302.5 s/frame**, [인쇄] Table S1 | 앞은 계산 단면, 뒤는 영상 비교 간격. 중성자 공간분해능 **약 25 µm** [인쇄 SI p.2]와 구별 |
| `c₀` | **2.0572×10⁴ mol m⁻³**, [인쇄] SI p.4, Table S1 | 면적 로딩·양극 치수로 추정한 초기 **이동 가능 Li**. LPSCl 속 Li는 고갈되지 않는다고 둠 |
| `Dtrace`, `cmax` | **10⁻¹⁸ m² s⁻¹, 2.057225×10⁴ mol m⁻³**, [인쇄] SI p.5–6, 11, Fig. S2, Table S1 | GITT의 평균 `D(SOC)`와 중성자 영상의 평균 농도를 대응시켜 식 (5)/(S6) 적합 |
| `D′(c)` | `Dtrace (cmax+c)/(cmax−c)` [인쇄 p.5 식 (5)] | 모든 AM에 같은 SOC를 부여하지 않고 각 제어체적의 농도로 매 시각 갱신. 포화에 접근할 때 급상승 |
| 확산 시간척도 분리 | SE `D` ~10⁻¹¹ m² s⁻¹, AM 최대가 ~10⁻¹⁴ m² s⁻¹라는 저자 설명 [인쇄 SI p.8 §4.2] | SE 농도 구배를 생략한 근거. 전도도비가 아니다. 초기점에 표와 식을 함께 대입한 값과 차이 있음(§11) |
| GITT 조건 | **0.1 C 10 min** 충전 펄스, **4 h** 완화, 구 확산 해석의 길이 **0.5 µm**(다결정 NMC의 결정립 반지름) [인쇄 SI p.6] | 이 길이는 양극 두께도 FIB-SEM에서 분리한 AM 연결영역 반지름도 아니다 |

| 경우 | 전류밀도 (mA cm⁻²) | 충전 종료 / 전체 시간 (s) | 출처 · 검증 수준 |
|---|---:|---:|---|
| C/10 | 0.5 | 46885.0 / 78950.0 | [인쇄] SI p.11 Table S2, Fig. 3 실측/계산 짝 |
| C/5 | 1.0 | 12705.0 / 21477.5 | [인쇄] Table S2, Fig. 4 실측/계산 짝 |
| C/25 | 0.2 | 117370.0 / 198440.0 | [인쇄] Table S3, Fig. 5a 계산만. **이 경우만 `cmax=2.05723×10⁴ mol m⁻³`**로 조정 |
| C/8.3 | 0.6 | 22082.5 / 37510.0 | [인쇄] Table S3, Fig. 5b 계산만. 시간은 실험 조건에서 외삽 |

**적합에 대한 판정.** 저자 표현 “without fitting to cycling data”는 같은 미세구조·반응 규칙으로 전류를 바꿀 때 **각 사이클의 전압 곡선에 별도 반응계수를 회귀시키지 않았다**는 뜻으로 쓸 수 있다. “어느 입력에도 실험 적합이 없다”, “중성자 데이터와 완전히 독립적인 맹검 예측이다”, “전류만 주면 종료 시각도 나온다”는 세 문장은 모두 성립하지 않는다. `Dtrace`, `cmax`의 적합 대상은 Fig. S2b의 `D(c)`이고, 중앙 우선·방전 가중치의 **함수 선택 자체**에도 영상 관측을 썼다 [인쇄 p.4–6; SI p.5–6, 11–12, 14, 16].

### 3-3. 정량 그림 읽기 I — 무엇을 재현했는가

아래 [판독]은 첨부 래스터의 **동일 깊이에서 등고선과 시간축의 교점** 또는 전압 곡선·점의 중심을 이웃 눈금으로 보간한 값이다. 고갈 등고선의 `20%` 등은 고갈의 양의 크기이고, 색 막대의 `ΔcLi`는 음수다. `100% SOC`는 그 충전 구간의 종점이지 모든 AM에서 Li가 완전히 빠졌다는 뜻이 아니다.

| 그림 · 눈금/판독폭 | 특징점 · 계열 간 차이 |
|---|---|
| Fig. 1b–d [인쇄/판독 p.4] | b 투과상은 0–1, 척도 1 mm. c 깊이 눈금 50 µm, 투과율 5%p: 집전체 쪽 그림 왼끝(약 225 µm)은 세 곡선 모두 약 49–50%, 300 µm 부근은 100% SOC/50% SOD/방전 말 약 32/31/30%, 370 µm 부근은 약 27/26/24%, 오른끝 450 µm에서 약 25%로 접근(±5 µm, ±1–2%p). 이는 **투과율**로, 고갈률을 직접 읽는 축이 아니다. d는 pristine 대비 감쇠비(인쇄 눈금 0.80–1.20): pristine은 1 부근, 충전 끝에는 Li-poor 띠와 Li-rich 띠가 갈리고 방전 뒤 대비가 약해진다. |
| Fig. 1e [판독 p.4] | C/10 전압–시간, 눈금 5 h/0.2 V, ±0.3 h/0.05 V. 약 2 h에서 3.7 V, 6 h에서 4.1 V, 약 9.2 h에 상한 4.3 V; 방전 중 약 13 h에서 3.3 V, 18.5 h에서 약 2.6 V. |
| Fig. 1f [판독 p.4] | C/5, 눈금 1 h/0.2 V, ±0.1–0.2 h/0.05 V. 약 0.4 h에서 3.8 V, 1.8 h에서 4.1 V, 2.8 h에서 4.3 V; 이후 약 3.5 h에서 3.3 V, 그려진 선 끝 약 4.9 h/2.85 V. e·f의 시간축은 농도 지도의 시간축과 다름(§11). |
| Fig. 3a ↔ 3b [판독 p.5] | C/10, `y≈70 µm`, 눈금 2 h/35 µm, ±0.4 h/6 µm. **실측** 20% 고갈선 진입 약 4.5 h, 50%선 진입 약 10.5 h, 이탈 약 15 h, 20%선 이탈 약 20.5 h. **모델** 같은 순서 약 3.5, 10.4, 14.5, 19 h. 충전 끝 세로선에서 50%선이 둘러싼 깊이는 실측 약 25–120 µm, 모델 약 25–115 µm. 중앙의 위치와 크기는 가깝지만 실측의 깊은 고갈이 방전 시 더 오래 남는다. [인쇄 p.5] 충전 끝 평균 고갈 53.2% 실측, 51.2% 모델. |
| Fig. 4a ↔ 4b [판독 p.5] | C/5, 눈금 1 h/35 µm, ±0.15 h/6 µm. 중앙의 **실측** 20%선 진입 약 1.6 h, 35%선 약 2.9–4.0 h, 20%선 이탈 약 5.3 h. **모델** 약 1.4 h, 2.7–4.1 h, 5.2 h. 최대 고갈 부근의 35% 영역은 실측 깊이 약 35–95 µm, 모델 약 30–110 µm. 양쪽 모두 방전 중 깊이별 차가 지속된다. |
| Fig. 5a [판독 p.6] | C/25, 눈금 7.5 h/35 µm, ±0.8 h/7 µm. 중앙에서 20%선 약 7 h, 50%선 약 20 h에 진입해 약 40 h에 이탈, 20%선 이탈 약 51 h. 충전 끝 부근 50% 영역이 깊이 약 10–130 µm까지 넓어진다. 저자의 ‘가장 동기적’은 다른 계산과 비교한 표현이지 완전 균일이라는 뜻이 아니다. |
| Fig. 5b [판독 p.6] | C/8.3, 눈금 2 h/35 µm, ±0.2 h/6 µm. 중앙에서 20%선 진입 약 2.6 h, 35% 구간 약 5.2–6.9 h, 20%선 이탈 약 8.7 h. 방전 시 비동기 분포가 남는 중간 전류 예시. **Fig. 5의 두 패널은 모두 계산**이다. |

### 3-4. 정량 그림 읽기 II — 보정·항 제거 시험·실패 구간

| 그림 · 눈금/판독폭 | 특징점 · 해석 |
|---|---|
| Fig. S1 [판독 SI p.5] | 거리 눈금 0.5 mm, 투과 a.u. 눈금 0.05; 폭 ±0.1 mm/0.005 a.u. 약 0.1, 2.0, 3.6 mm에서 VENUS white는 약 0.025/0.025/0.025, VENUS monochromatic은 0.34/0.35/0.35, HFIR white는 0.18/0.185/0.185. 단색 곡선에서 잔물결이 더 크다. 저자가 빔 경화 영향이 작다고 본 근거는 **기하 보정 뒤 위치에 따른 형상**이다. 서로 다른 빔의 절대 투과율이 같지 않다. |
| Fig. S2a [판독 SI p.6] | 눈금 20 h/0.5 V, ±2 h/0.07 V. 초기 급상승 후 첫 펄스 약 3.6 V, 20 h 부근 펄스 약 3.6 V, 80 h 부근 약 3.85 V, 끝 약 135 h에서 4.3 V까지 올라간 뒤 약 4.0 V로 완화. 펄스와 휴지 전압을 같은 전압으로 읽지 않는다. |
| Fig. S2b [판독 SI p.6] | 가로 `0.2×10⁴ mol m⁻³`, 세로 `log₁₀ D` 한 자리 눈금, 판독폭 `±0.02×10⁴`, ±0.15 decade. 농도 `(1.2,1.5,1.6,1.9,2.05)×10⁴` 부근 **데이터**는 각각 약 `−17.5, −17.0, −17.2, −16.6, −13.2`. **적합선**은 저농도 약 −17.4, 중간 약 −17.1에서 완만하다가 고농도 끝 약 −14.4로 급상승. 중간 굴곡·맨 끝 점을 모두 통과하는 적합이 아니다. |
| Fig. S3, Fig. S4 [인쇄 SI p.9–10] | 연결영역 `<20 voxels` 제거 전 63개 → 후 2개. Fig. S4는 집전체–분리층 방향의 **무차원 시험 농도장**(색 막대 0–1)과 상별 `τe=1.436`, `τion=1.38`; 실제 SOC 지도나 전위 지도가 아니다. |
| Fig. S5a [판독 SI p.13] | 세 패널 모두 SOC 눈금 20%p, 깊이 눈금 약 20–25 µm, 판독폭 약 ±3%p SOC/±7 µm. 면적만: 중앙에서 20% 고갈선 약 40% SOC, 35%선 약 70% SOC. 50%선은 집전체 가까이에서 약 80% SOC부터 보이지만 중앙에는 충전 끝까지 뚜렷한 우선 고갈이 없다. |
| Fig. S5b [판독 SI p.13] | `w₁`만 넣으면 중앙(깊이 약 70–80 µm)에서 20/35/50/75% 고갈선이 대략 18/38/51/81% SOC에 나타난다. **분포의 중심은 맞지만 진폭이 과하다.** |
| Fig. S5c [판독 SI p.13] | `w₁w₂`, 일정 `D`, 필터 미적용: 중앙 20/35/50% 고갈 진입 약 19/40/62% SOC. 75%선은 사라지지만 [인쇄 SI p.13] 저자 평가로는 여전히 약 10% 과도한 탈리튬화. |
| Fig. S6a ↔ S6b [판독 SI p.14] | SOC 눈금 20%p, 깊이 35 µm, ±3%p SOC/6 µm. 중앙 실측의 20/35/50% 진입 약 35/53/80% SOC, 전체 모델 약 27/51/80% SOC. 깊은 고갈 등고선은 개선되나 얕은 고갈의 시작은 더 이르다. 필터와 `D(c)`를 **함께** 추가했으므로 각각의 개선량을 이 비교로 분리할 수 없다. |
| Fig. S7 [판독 SI p.15] | 깊이 35 µm, 시간 2 h, 색 눈금 3.4%p; ±6 µm/0.4 h/약 3%p. 충전 중 약 4 h·110–125 µm 영역은 약 +10~+14%, 약 13 h·70 µm는 0 부근, 방전 후반 약 20 h·100–120 µm는 약 −10~−14%. 공간 줄무늬는 저자가 영상 해상도에 귀속. rate 표기는 §11 참조. |
| Fig. S8 [판독 SI p.16] | 시간 2 h/오차 5%p, ±0.3 h/1%p. 약 4 h에 양의 최대 부근, 10–11 h에 0을 지나고 약 13 h 충전 끝 다시 0 근방, 15.5 h 약 −5%, 19–20 h 약 −14%. [인쇄 SI p.16] 충전 중 −2.6~+6.8%, 방전 끝 약 16% **MAE**라는 저자 보고. 빨간 점은 **부호 있는 평균 상대오차**이지 MAE 곡선이 아니다. |
| Fig. S9 [판독 SI p.17] | 가로 5 A m⁻², 세로 `5×10⁴ s` 눈금, ±0.2 A m⁻²/약 `0.3×10⁴ s`. `i≈2,5,6,10 A m⁻²` 순서로 **Sand 예측** 약 `(23,3.7,2.5,0.9)×10⁴ s`, **Observed Results** 약 `(11.7,4.7,1.4,1.2)×10⁴ s`. 높은 전류의 차이가 모두 같은 부호이지는 않다. Fig. S9는 TWIF-Li가 낸 종료 시간 그래프가 아니다. |
| Fig. S10a [판독 SI p.18] | 사이클 눈금 5, 비용량 50 mAh g⁻¹, ±1 cycle/약 3 mAh g⁻¹. **12 / 25 mg cm⁻²** 순서로 0.2 mA cm⁻² 시작 약 178/181, 0.4 구간 약 165/154, 0.6 구간 약 155/134, 0.8 구간 약 145/118, 1.0 구간 약 136/107 mAh g⁻¹; 0.2로 복귀하면 약 162/168. 얇은 쪽 이점은 주로 높은 전류에서 보이고, 전 구간의 일률적 순위가 아니다. |
| Fig. S10b,c [인쇄/판독 SI p.18] | b는 `H=70 µm`인 새 계산 단면. c는 이 낮은 로딩의 C/10 **계산**: 가로 2 h/세로 17.5 µm, ±0.2 h/3 µm. 중앙 약 35 µm에서 20/35/50%선 진입 약 0.5/1.2/2.1 h, 충전 끝 약 6.5 h, 50%선·20%선 이탈 약 8.9/10.1 h. a의 비용량 실험은 c의 깊이 분포를 직접 측정한 실험이 아니다. |

## 4. ★ 방법

### 4-1. 시편·장치·측정 상태

- **전해질 시트** [인쇄 SI p.1–2 §1.1]: poly(isobutylene)(평균 MW ≈1270 kg mol⁻¹):LPSCl(`d₅₀=5 µm`) = 5:95 질량비. 고형분 54 wt%, toluene 46 wt%. zirconia 매체로 저속 18 h 밀링, Ar 글러브박스, non-stick Mylar 위 doctor blade, 건조 후 Mylar 사이에 라미네이션. 밀봉 파우치 안 MTI MSK-HRP-MR100DC로 **25 °C**에서 여러 번 냉간 롤링, 다시 글러브박스에 넣고 밤새 진공 건조. 이는 **전해질 시트 공정 온도**다.
- **양극** [인쇄 p.3, SI p.2]: LiNbO₃-coated NMC811:LPSCl:VGCF:PTFE = **80:16:3:1 wt**, Ar에서 건식 혼합, 원통 롤러로 수동 제막, **지름 6 mm** 펀칭. 주 영상 실험의 AM 로딩 **30 mg cm⁻²**. 영상과 대조하는 계산의 깊이축 **0–140 µm**(Fig. 3, Fig. 4). SI §6의 **12/25 mg NMC cm⁻²** 시험과 분리해야 한다.
- **음극** [인쇄 SI p.2 §1.2]: µm-Si:PVDF = **99.9:0.1 wt**; NMP, 24 h 교반, 구리박에 doctor blade, 70 °C hotplate 후 80 °C 진공 2 h, 지름 6 mm 펀칭.
- **셀** [인쇄 SI p.2 §1.3, Fig. 1a]: 지름 **4 mm PTFE housing**, stainless steel plunger 두 개와 압력 프레임. 약 4 mm 전해질 원판 두 장을 **3 MPa**로 적층; N/P **1.1**. 양극 집전체 carbon-coated Al foil, 반대편에 Si 음극. 전체 스택 **470 MPa 3 min** 냉간 가압 후 **30 MPa 일정 압력에서 운전**. 6 mm 전극을 4 mm 몰드에 쓰는 최종 치수 처리, 롤 지름·롤 하중·초기 충전 높이는 주어지지 않는다. 470 MPa의 기공률도, 완전히 뺀 뒤의 기공률도 재지 않았다.
- **사이클과 중성자** [인쇄 SI p.2–5 §1.4, §2]: **2.6–4.3 V**, 0.5 및 1.0 mA cm⁻². ORNL HFIR CG-1D, 냉중성자 **0.8–6 Å**, 2.6 Å에서 피크 플럭스 **2.2×10⁶ n cm⁻² s⁻¹**, pinhole **11 mm**. SI가 “sample-to-detector distance”로 적은 거리 **6.59 m**, 공간분해능 약 **25 µm**. QHY600 sCMOS + **20 µm Gd₂O₂S:Tb** 섬광판, 약 **5 min**마다 2D 투영 영상. VENUS의 **0.85±0.05 Å** 단색 구간과 VENUS/MARS 백색 빔의 기하 보정 프로파일을 따로 대조(Fig. S1). 영상 셀들의 반복 수, 평균을 대표하는 셀을 고른 기준, 전기화학 운전 온도 [미확인].

### 4-2. 고정 기하에서의 질량수송 풀이

FIB-SEM 단면에서 **AM·SE·기공**을 분할한다. 각 픽셀은 한 상에만 속한다. flood-fill로 연결된 AM 조각을 라벨링하고 작은 영역을 제외한다(ED-cPSD, SI p.8–9, Fig. S3). 작은 섬은 실제 작은 입자일 수도 있지만 큰 입자 끝의 단면 또는 영상 잡음일 수도 있다. **63→2**는 입자 개수 측정이 아니라 필터 전후 **연결영역 수**다 [인쇄 Fig. S3].

| 풀이 단계 | 원문 사양 · 근거 |
|---|---|
| 보존식·공간 이산화 | `∂cLi/∂t = ∇·(D∇cLi)`를 제어체적마다 적분, Gauss 정리로 면 플럭스 합을 취한다. 중심차분 2D, `Ax=b`의 5대각 행렬. 우변에 이전 단계 값·경계조건 포함 [인쇄 SI p.7–8 식 (S7)–(S11)]. |
| 시간·상수 | Crank–Nicolson `θ=1/2`; 저자가 사용한 시간 간격 제약 `Δt≤Δx²/D` [인쇄 SI p.7–8 식 (S10), (S12)]. SE 농도장을 빼면 저자의 추산상 허용 시간 간격이 약 세 자릿수 커진다. 영상 프레임 간격과 내부 적분 간격은 별개. |
| 선형계 풀이 | C++/CUDA, weighted Jacobi `w=2/3`. 100회 전과 지금의 농도장 간 평균 percent change가 `10⁻⁴` 미만 또는 최대 `10⁶`회까지. 내부 시간해상도 1 s 미만, GPU가 시험에서 CPU보다 흔히 수백 배 빠르다는 설명 [인쇄 SI p.10 §4.5]. 실제 런별 벽시계 시간, 전체 `n×m`, GPU 메모리, 격자/시간 수렴 연구 [미확인]. |
| 다른 종류의 풀이 | `τ`는 **별도 정상 단상** Laplace 계산. 사이클은 **비정상 AM 확산 + 활성면 플럭스** 계산. Sand 식 (S20)은 또 별도의 전이시간 비교. 이 셋을 같은 시뮬레이션의 출력으로 섞지 않는다 [인쇄 SI p.9–10, 16–17]. |
| 검증 | 깊이별 가로 평균과 실험 시간 간격으로 모델을 표본화 → Fig. 3a/b, Fig. 4a/b. 무가중/기하 가중/기하×가용량/전체 모델 비교 → Fig. S5, Fig. S6. 공간·시간 오차 → Fig. S7, Fig. S8. 전압 곡선 적합이나 압밀 검증이 아니다. |

### 4-3. DEM 묶음에서 반드시 물을 네 가지

| 질문 | 원문이 실제로 말한 것 |
|---|---|
| (i) 단단한 구·점접촉 DEM의 한계를 직접 지적했는가? | **아니다.** p.3의 “transport and reaction emerge from non-ideal geometry rather than idealized spherical-particle packings”는 영상 형상을 쓴 이유다. p.2–3에서 비판하는 것은 주로 평균 유효물성과 단일 입도 등을 쓰는 macrohomogeneous 전극 모델이다. DEM 겹침 상한·다접촉 오차의 인용문으로 바꾸지 않는다. |
| (ii) 소성·큰 변형의 난점, 우회와 비용? | **입자 소성은 풀지 않는다.** “The tortuosities calculated are also assumed to be constant, since the cathode does not experience significant deformation in one cycle.”(SI p.10). 이미 만든 단면을 고정한 뒤 확산만 푼다. SI p.8, 10의 계산 절약은 **빠른 SE 확산 생략·GPU 반복해법**에 대한 것이지 소성 계산 비용이 아니다. |
| (iii) 차원과 전이? | **2D**. “The small AM particle sub-domains can be interpreted in two ways: either it is a larger particle that is in the background of the 2D slice, or it is noise from image processing.”(SI p.8). 필터는 이 모호성의 처리이지 3D 연결망 복원이 아니다. 2D→3D 변환 법칙이나 검증 없음. |
| (iv) 탈압? | “The complete stack was cold-pressed at 470 MPa for 3 min and then secured to maintain a constant stack pressure of 30 MPa during electrochemical operation.”(SI p.2). 제조압과 운전압은 알지만 두 상태 사이의 변위·접촉 면적 회복·잔류 변형은 재지 않았다. |

## 저자 공개 코드 · 자료

**주소 대조는 가능하고, 구현 동등성 판정은 불가능하다.** 본문 p.7 Data availability와 SI p.7 각주가 모두 <https://github.com/adama-wzr/EffectiveDiffusivityFVM>을 가리킨다. [F]의 보관 기록은 `/home/user/adama-wzr/effectivediffusivityfvm`, 커밋 `e9db599`(2026-08-19), 36파일·3.5 MB이다. 이는 **제공된 사본 표지**이며 출판 시 사용한 커밋을 논문이 명시한 것이 아니다. 아래 왼쪽은 [F]가 지목한 파일명, 오른쪽은 **논문에서** 확인한 대응 기준이다.

| 저장소 쪽 확인 대상 | 출판식 ↔ 대조해야 할 구현 | 이번에 확정할 수 있는 범위 |
|---|---|---|
| `README.md`, `Deff2DGPU/Effective Diffusivity Documentation.pdf` | 정상 유효 확산 계산, `D_eff,max=εD`, `τ=εD/D_eff` ↔ SI 식 (S13), (S14) | SI의 규약은 확인. 문서 그림·식·저장소에서 출력하는 τ 또는 τ²의 변수 정의는 미열람. |
| `src/SubModels/AllSolidCathode/ASSC.cu`, `ASSC.cuh` | AM 확산 ↔ (S6)–(S12); AM–SE 활성/비활성면과 좌우 주기 ↔ Fig. 2; 가중 플럭스 ↔ 본문 (1)–(4)/(S15)–(S18); `D(c)` ↔ 본문 (5) | 하위 모델의 이름만으로 이 커밋이 Fig. 3–5를 생성했다고 확정 못 함. 특히 방전 complement, 면적 정규화, 포화점 처리, τ 계산과 사이클 계산의 연결은 코드 대조 필요. |
| `inputASSC.txt`, `Example Inputs/` | 출판 입력: σion·σe **기재 없음**, 주 계산 `H≈140 µm`(Fig. 3 축), `I₀=0.5/1.0 mA cm⁻²`(Table S2), τ·농도·프레임 간격(Table S1) | **코드 기본값은 네 항목(σion, σe, 두께, 전류) 모두 미확인/API**. 하드코딩 상수와 예제 파일 값도 구별해야 한다. Table S1–S3는 실행 파일의 기본 설정표가 아니다. |
| `src/SubModels/Migration`, `TransientSweepSimulatedDiffusimetry` | 저장소 전체의 다른 기능과 ASSC의 실제 호출 경로 구별 | 이름은 [F]의 목록에서 확인. migration 기능이 있다는 이유로 TWIF-Li가 전위·전자 전도도까지 푼다고 볼 수 없다. |

**본문과 저장소의 차이:** 논문은 특정 단면과 사이클의 방법·조건을 기술하고, 제공된 파일 목록은 여러 하위 모델을 포함하는 저장소를 가리킨다. 그 이상의 **수식·단위·기본값 차이 또는 일치**는 소스 본문 미제공으로 판단 보류다. 문서 크롭 `repo_*.png`를 만들지 않았고, 컴파일·실행·인터프리터 호출·사본 변경을 하지 않았다.

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | 셀·투과·감쇠비·전압, p.4 | 관측 원량과 농도 지도를 구별; 전압 시간축 검산 |
| Fig. 2 · `fig_2.png` | FIB-SEM 절취 부위(50 µm 척도), 3상, 좌우 주기, 활성/비활성면, p.4 | 접촉 **종류**에 따라 반응 경계를 구별 |
| Fig. 3 · `fig_3.png` | C/10 실측 대 계산 깊이–시간 지도, p.5 | 중앙 고갈·방전 후반 동기화의 주 비교 |
| Fig. 4 · `fig_4.png` | C/5 실측 대 계산, p.5 | 고전류 방전의 잔류 불균일 |
| Fig. 5 · `fig_5.png` | C/25와 C/8.3 계산, p.6 | 미검증 외삽으로 표시 |
| Fig. S1 · `fig_S1.png` | 단색/백색 빔의 보정 후 횡단 프로파일, SI p.5 | 빔 경화 검사와 절대 투과율 일치를 구별 |
| Fig. S2 · `fig_S2.png` | GITT 전압과 `D(c)` 점/적합선, SI p.6 | ‘무적합’ 주장의 범위 확인 |
| Fig. S3 · `fig_S3.png` | 작은 AM 영역 제거 전후, SI p.9 | 2D 절단 인공물·필터 문턱 기록 |
| Fig. S4 · `fig_S4.png` | 상별 정상 시험장과 τ, SI p.10 | 전도도 대신 입력한 값의 원 출처 |
| Fig. S5 · `fig_S5.png` | 무가중/`w₁`/`w₁w₂` 단계 비교, SI p.13 | 평균과 공간 분포를 따로 검증 |
| Fig. S6 · `fig_S6.png` | C/10 충전 실측과 전체 모델, SI p.14 | 35%, 50%선과 초기 고갈 시작 시점 비교 |
| Fig. S7 · `fig_S7.png` | 깊이–시간 상대오차, SI p.15 | 방전 끝·가장자리 오차; 캡션 rate 충돌 |
| Fig. S8 · `fig_S8.png` | 시간별 평균 상대오차, SI p.16 | 충전 오차와 방전 드리프트 분리 |
| Fig. S9 · `fig_S9.png` | Sand식과 관측 전이시간, SI p.17 | 질량수송 모델이 예측하지 않는 종료 조건 |
| Fig. S10 · `fig_S10.png` | 두 로딩 비용량 실험, 얇은 단면과 그 계산 분포, SI p.18 | 두께 효과의 간접 근거; 깊이 실측과 구별 |

## 6. Post-processing ★

1. **투과 → Li 변화.** Open beam으로 정규화한 `T=I/I₀=exp(−Σxᵢµᵢ)`, `µᵢ=σᵢρᵢN_A/M`. 모든 영상을 pristine에 공간 정합한다. 같은 광로의 초기/현재 투과비에서 `ΔcLi=−ln(Tt/T₀)/(xσN_A)` [인쇄 SI p.3–4 식 (S1)–(S5)]. Li의 열중성자 단면적 **71 barns**; 다른 원소의 감쇠 변화는 작고 기하가 유지된다는 가정. **Fig. 1d의 감쇠계수 비**와 **식 (S5)의 투과비 로그**는 서로 다른 처리량이다.
2. **깊이 프로파일.** 원통에서 픽셀마다 빔 통과 길이가 다르다. 반경 방향 평균 광로는 SI p.4 에 `x = 1/2πr`, `r = 2 mm` 로 인쇄되어 있다 [인쇄 SI p.4]. 길이 차원이 맞는 읽기는 `(1/2)πr = πr/2 ≈ 3.14 mm` 뿐이다 [카드 산술] (`1/(2πr)` 로 읽으면 길이의 역수). 이는 양극 두께 `H`가 아니다. 가로줄을 평균해 깊이 프로파일로 만들고, `ΔcLi/c₀`로 정규화, 주변 slice의 **5점 이동평균**으로 스파이크를 줄인다 [인쇄 Fig. 1c, SI p.4]. `140/25≈5.6` [카드 산술, Fig. 3 깊이축·SI p.2 분해능]이므로 단면의 수백 nm 형상을 중성자가 독립적으로 분해해 검증한 것이 아니다.
3. **계산과 같은 관측량 비교.** 시뮬레이션도 면내 평균하여 약 5분 간격의 깊이 지도에 놓는다. 비교량은 (a) 전 두께 평균 고갈, (b) 고갈 등고선의 깊이폭·진입/이탈 시각, (c) 방전 끝 잔류 구배다. `100% SOC`, `50% SOD` 표시는 전체 셀의 진행 표지이지 모든 깊이에서의 국소 농도가 아니다 [인쇄 p.4–5].
4. **오차 정의.** `RE=(Δc_exp−Δc_sim)/Δc_exp` [인쇄 SI p.15 식 (S19)]. 분모가 pristine 근처에서 작아질 수 있다. 공간 오차지도와 시간별 평균을 별개로 보고하고, 부호 해석은 §11의 검산을 따른다. **손실 귀속**: 저자가 보고한 첫 사이클 용량 손실 **28.4%**, Si 음극에서 기대한다는 손실 **15%**, 계면 부산물로 추정한 몫 **약 13%** [인쇄 SI p.16]. 이 분해는 직접 정량한 반응 생성물 지도가 아니다. 본문 p.5의 음극 plating 귀속도 저자 해석이다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 비교 항목 | 이 논문 쪽만 |
|---|---|
| 누른 상태 | 전체 스택 제조 470 MPa 3 min, 운전 30 MPa [인쇄 SI p.2]. 탈압 곡선 없음 |
| 미세구조·관측 차원 | 270 nm/pixel 2D 고정 단면 ↔ 약 25 µm 분해능의 실물 셀 투영 [인쇄 Fig. 2; SI p.2, Table S1] |
| 수송 인자 | `τe,AM=1.436`, `τion,SE=1.380`; `D_eff=εD/τ` [인쇄 SI 식 (S14), Table S1]. σ 값 없음 |
| 반응분포 | 30 mg AM cm⁻², C/10 충전 끝 평균 고갈 53.2%(관측)/51.2%(계산), 중앙 우선; C/5 방전에도 깊이 차 잔류 [인쇄 p.3–5, Fig. 3, Fig. 4] |
| 기공·역학 | 조성은 80:16:3:1 wt [인쇄 SI p.2]. 기공은 분할상의 하나일 뿐 압력별 기공·Heckel·접촉력·항복·회복량은 없음 |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**분업:** 이 논문에는 DEM의 힘 사슬·충전(Furnas dip)·파괴도, MPM의 소성 형상 변화·부피 보존 공극 채움·응력/변형률장도 없다. **접촉망 수송과 만나는 부분은 이미 형성된 구조의 경로·계면 후처리**다. 두 모델 공통인 압력별 기공·Heckel 비교에도 직접 수치를 주지 않는다.

| 이름 | 이 논문이 주는 것 | 못 주는 것 · 조건 차이 |
|---|---|---|
| 단계 0 | 반응분포 관측량을 결과 전에 정의하는 본: 집전체 원점, pristine 기준 `Δc/c₀`, 가로 평균, 실험 시간 간격, 고갈의 깊이폭. 기공을 포함하는 3상 마스크와 필터 전후를 보존 [Fig. 1–3, Fig. S3] | 순수 SE 기공 연산자나 임계값 검증은 아님 |
| 단계 5 → 단계 7 | 3D 복합 압밀 **결과**에서 AM–SE 활성면과 AM–기공 비활성면을 분리하고, 양 수송상의 연결성과 계면 분포를 구별해 기록할 이유 [Fig. 2, Fig. S4–S6] | 3D 압밀을 수행한 선례는 아님. 필터링한 2D의 τ를 3D의 값으로 넣지 않는다 |
| 단계 7 · 후보 D0 · 흐름 밖: STEP4 반응분포 | D0 접촉망에서 얻을 수 있는 상별 수송과 깊이별 반응분포를 다른 출력으로 둔다. 상대 비교: 면적만 / 거리 가중 추가 / 국소 가용량 추가. 평균이 맞아도 무늬가 틀릴 수 있음 [Fig. S5a] | 구 접촉의 실제 활성면 환산, σion·σe의 절대 보정, 접촉저항값은 제공하지 않음 |
| 결과 전 대조 항목 | 외부 실험과 **같은 조건·같은 평균**을 만든 뒤 중앙/양끝의 고갈 순서, C/10과 C/5의 방전 차이, 충전 끝과 방전 끝의 오차를 따로 견준다 [Fig. 3, Fig. 4, Fig. S7, Fig. S8] | 전압·용량 일치로 국소 반응의 일치를 대체하지 않는다. IF·전류·압력·재료가 다르면 정성 비교 |
| 단계 1·2·3·4·6; 후보 A′-0·A·A′·B·C·C′·M0; U0–U6; R1–R7 | **직접 근거 없음.** 속도장/접촉 단위 시험, 순수 SE 보정, 다물체 역학, 소성·탈압 조건을 시험하지 않음 | R5의 ‘모델마다 한 물성 맞춤’과 이 논문의 ‘사이클에 반응계수 무적합’은 다른 조건 |

**랩 기준과 견줄 자리:** 우리 순수 SE 기공률 **10–13%**, LPSCl 진밀도 **1.64 g cm⁻³**는 고정 기준([B]); 이 논문에는 같은 조건의 순수 SE 기공값·진밀도가 없다. 우리 DEM의 **18배 연화, `E_eff=1.35 GPa`, `P_y=138 MPa`**, MPM의 **`E=1.53 GPa`, `σ_y=0.30 GPa`, `ν=0.49`**([B])와 나란히 놓을 문헌 물성도 없다. DEM 연화는 재배열·입계 미끄럼·미세 파괴 등 빠진 입상 기전을 묶은 유효값이지 고유 영률이 아니다. **각 모델은 각각 실험에만 맞춘다.** 같은 실험으로 독립 보정한 뒤의 모델 간 일치는 교차검증, 차이는 모델 한계의 정량이다. 이 논문의 τ·농도·가중함수를 보정 목표로 쓰지 않는다.

## 9. 적용 인사이트

1. **계면의 수와 계면의 이용률을 다른 열로 저장한다.** 각 깊이에서 AM–SE 활성 면적, 상별 연결 여부, 실제 반응량을 따로 내면 ‘접촉이 많아서’와 ‘두 망에 동시에 접근하기 좋아서’를 가를 수 있다. Fig. S5a와 S5b가 필요한 대조쌍이다.
2. **두께 프로파일을 실험처럼 낮은 해상도로도 낸다.** 원해상도 결과와 투영·가로평균·프레임 샘플링 후 결과를 함께 보관한다. Fig. 3a에 없는 입자 규모 구조를 Fig. 3b가 재현했다고 주장하지 않는다.
3. **맞춘 데이터와 검증 데이터를 표에서 구분한다.** GITT와 중성자 평균 농도는 `D(c)` 구성에, 깊이별 등고선은 검증에, 실험 종료 시각은 경계 일정에 쓰였다. 새 조성에 옮길 때 이 세 자료의 유무와 독립성을 먼저 적는다.
4. **가중치 모형은 총량부터 검사한다.** 시간별 활성면 플럭스 적분을 인가 전류에 대응하는 Li 이동률과 대조한 뒤 분포를 비교한다. `w₁` 계수와 그림 모양의 일치만으로 전하·질량 보존을 인정하지 않는다.

## 10. 인용 가능 문장

다음은 원문의 짧은 영어 인용이다. 관측 문장과 가설·모델 선택 문장을 분리한다.

| 성격 | 원문 · 위치 |
|---|---|
| 모델의 주장 | “without fitting to cycling data” (p.2, New concepts) |
| 기하 | “The electrode architecture is taken directly from image-based reconstructions (FIB-SEM)” (p.3) |
| 실측의 역할 | “Holding the chemistry fixed enables the transport physics to be isolated” (p.3) |
| 활성면 | “The mass flux boundary condition is then applied at each AM-SE interface, which are referred to as active interfaces.” (p.4) |
| 비활성면 | “For the inactive interfaces, the mass flux is always zero.” (p.4) |
| 관측 | “most of the depletion taking place at the center of the cathode” (p.4) |
| 저자 가설 | “We theorize that the depletion profile is a competition between transport pathways” (p.4) |
| 가중치 갱신 | “only w₂ needs to be re-evaluated at each time-step” (p.5, 아래첨자 표기) |
| 국소 SOC | “ascribing the same ‘‘SOC’’ to the AM particles on a microstructural level has no physical meaning.” (p.5) |
| 방전 모델 선택 | “the tortuosity dependence does not appear to play a significant role in discharge.” (p.5) |
| C/10 결과 | “the model predicts an average depletion of 51.2%, while the data show an average of 53.2% depletion across the cathode.” (p.5) |
| C/5 결과 | “does not transition to a synchronous state of lithium concentration in the cathode.” (p.5) |
| 설계 해석 | “Reaction hot spots form where ionic and electronic percolation are both favorable” (p.6) |
| 외삽 한계 | “these simulations are not directly validated by neutron radiography” (p.6, Fig. 5에 관하여) |
| 운전 조건 | “a constant stack pressure of 30 MPa during electrochemical operation.” (SI p.2) |
| 영상 가정 | “We then assume the attenuation coefficient of all elements other than Lithium have minor changes.” (SI p.4) |
| 실제 적합 | “We convert SOC to Lithium concentration based on the neutron imaging data, and then fit Dtrace and cmax” (SI p.5, 변수 아래첨자 평문 표기) |
| 적합의 한계 | “the fit in Fig. S2b) is not a perfect fit to the data” (SI p.6) |
| 2D 필터 한계 | “This is an inherent limitation of the 2D approach.” (SI p.14) |
| τ 시험의 성격 | “Thus, D is a constant and arbitrary for tortuosity simulations.” (SI p.10) |
| 항 제거 시험 | “This benchmark yields no similarity to the charge profile in Fig. S6a), but it does yield a similar average lithium depletion.” (SI p.13) |
| 방전의 해석 | “Li will deposit in the locations with the largest vacancies first.” (SI p.14) |
| 예측하지 않는 양 | “it is not able to determine the transition time, relying on experimentation to determine cycle times.” (SI p.16) |

**논문용 한국어 문장:** “Adam 등은 일정 스택압의 후막 복합 양극에서 관측한 중앙 우선 탈리튬화를, 전자·이온 전도도의 직접 측정값이 아니라 AM 및 SE의 영상 기반 수송 굴곡도와 계면 Li 농도로 가중한 플럭스 모델로 재현하였다. 이는 경로 경쟁에 부합하는 증거이나 두 전기저항의 국소적 동등성을 측정한 결과는 아니다.”

## 11. 주의/한계

**원문 내부 불일치 및 재현 시 확인할 점**

| 항목 | 대조 결과 |
|---|---|
| 충전 끝 평균 고갈의 방향 | [인쇄 p.5] 모델 51.2%, 실험 53.2% → [카드 산술] 모델−실험 **−2.0%p**. SI p.14는 “the average depletion is only 2% larger for the model”이라 쓴다. 부호가 다르다. 부분적으로 집전체 쪽을 과대예측하는 것과 전체 평균은 별개다. |
| Fig. S7·S8의 rate | 캡션은 둘 다 **C/5** [인쇄 SI p.15–16]. 하지만 충전 끝/전체가 **약 13/22 h** [판독], SI §5.3은 Fig. 3a/b를 가리킨다. [카드 산술 Table S2] C/10 `46885/3600=13.02 h`, `78950/3600=21.93 h`; C/5 `12705/3600=3.53 h`, `21477.5/3600=5.97 h`. **시간축은 C/10과 일치**한다. 오차값을 C/5 검증 수치라고 단정하지 않는다. |
| 전압과 농도 지도의 시각 | SI p.3은 Fig. 1e/f가 계산의 기초가 된 사이클이라 쓰지만 [판독 Fig. 1e/f] 전압 정점은 약 **9.2/2.8 h**, [인쇄 Table S2·위 산술] 충전 종료는 **13.02/3.53 h**다. Fig. 3/4는 후자에 가깝다. 시간 기준을 맞추는 오프셋·스케일 설명 [미확인]. |
| 오차 부호와 지표 | [인쇄 식 (S19)] `RE=1−Δc_sim/Δc_exp`. [카드 산술] `Δc_exp<0`에서 `RE>0`이면 `|Δc_sim|<|Δc_exp|`, 즉 모델은 **고갈을 과소**, 남은 Li는 **과대** 예측한다(같은 초기값). SI p.15의 “underestimates the amount of lithium present”와 역방향이다. SI p.16은 방전 끝 일치를 쓰면서 같은 쪽에 방전 끝 약 16% MAE도 적는다. 부호 있는 평균, MAE, 고갈 분포의 모양을 분리할 것. |
| 전류와 종료 시각 | p.6의 “the only difference … is the applied current”는 공유하는 재료 입력에 관한 설명으로는 타당하지만, 실제 입력에는 **충전 전환 시각·전체 시간도 다르다**(Table S2). C/25에서는 `cmax`까지 바꾼다(Table S3 아래). |
| Fig. S9 의 ‘Observed’ 점 | [판독 Fig. S9 · 인쇄 Table S2 · S3 · [메인 세션 대조 2026-11-30]] 5 · 10 A m⁻² 점 (약 `4.7` · `1.2×10⁴ s`) 은 Table S2 의 C/10 · C/5 충전 시간 `46885` · `12705 s` 와 맞고, 2 A m⁻² 점 (약 `11.7×10⁴ s`) 은 Table S3 의 C/25 충전 시간 `117370 s` 와 맞는다. Table S3 은 두 계산 (C/25 · C/8.3) 의 시간을 실험값에서 **외삽한** 계산 입력이라 적는다 (SI p.11 · 검증 중성자 영상 없음). 6 A m⁻² 점 (약 `1.4×10⁴ s`) 은 Table S3 의 C/8.3 `22082.5 s` 와 다르다. 캡션의 ‘experimentally observed’ 네 점이 모두 측정값인지는 원문으로 확인되지 않는다. |
| 포화점의 수치 민감도 | [카드 산술, Table S1, 식 (5)] `cmax−c₀=20572.25−20572=0.25 mol m⁻³`, 식을 그대로 초기 농도에 대입하면 `D′≈10⁻¹⁸×41144.25/0.25=1.65×10⁻¹³ m² s⁻¹`. SI p.8의 최대 **10⁻¹⁴ 차수** 설명과 다르다. C/25의 변경량은 `0.05 mol m⁻³`에 불과하나 분모는 `0.25→0.30`, 초기 `D′`는 약 `1.37×10⁻¹³`으로 변한다. 실제 코드에 절단·다른 초기화가 있는지는 모른다. |
| 전류 보존과 식 표기 | (S15)는 분모 `Σs`, (S16)은 국소 `sᵢⱼ`. `I₀`가 기하 면적당 전류밀도일 때 활성 면적 기준으로 바꾸는 정규화도 구현 대조가 필요하다. SI p.12는 `w₁`의 계수 2를 총량 보존으로 설명하지만 이것만으로 임의의 활성면 분포에서 가중 평균 1이 되지 않는다. **검산 반례** [카드 산술, 식 (3)]: 두 τ가 같고 `u=y/H`가 균일하면 `w₁=8u(1−u)`, `∫₀¹w₁du=4/3`. 이는 실제 코드의 비보존을 입증한 것이 아니라 **인쇄식만으로는 보존을 입증할 수 없다**는 뜻이다. |
| 축·번호 | Fig. S5/S6 색 막대는 `[%]` 표기인데 `−0.50` 부근에 등고선 `50%`가 표시된다 [인쇄 SI p.13–14]: 분율/퍼센트 표기가 혼용되어 등고선 글자를 기준으로 판독했다. p.5에 나오는 “Fig. 3d”는 Fig. 3의 실제 a/b 구성과 맞지 않는다. SI p.6 GITT 문단의 Fig. 3a는 Fig. S2a 내용, SI p.17 전이시간 문장의 Fig. S8은 Fig. S9 내용이다. |
| 조립 치수·대표성 | SI p.2의 양·음극 펀치 6 mm와 housing/전해질 약 4 mm를 모두 기록하되 유효 전극 지름을 임의 선택하지 않는다. SI §6 로딩 비교와 본 실험은 별도 시편. 필터 후 단면이 시편군의 평균이나 극단인지 확인할 반복 단면 통계가 없다. |

**인과의 한계:** 깊이 방향 농도는 전류밀도나 저항의 직접 관측이 아니며, 같은 모양을 만드는 다른 계면 분포나 다른 플럭스 법칙을 배제하지 않는다. 음극을 모델링하지 않아 Li 재고 손실의 위치·화학종도 판별하지 못한다. Fig. S9의 Sand식 `i√t_tr=(FnC*/2)√(πD_AM)` [인쇄 SI 식 (S20)]이 어긋나는 것이 TWIF-Li의 독립적인 전압·종료 시각 예측 성공을 뜻하지 않는다.

## 12. 참고문헌 — 우리가 더 볼 것

본문 p.7 참고문헌에 인쇄된 서지. 이 목록에 없는 제목·DOI는 보충하지 않았다.

- **[5]** A. M. Stavola, X. Sun, D. P. Guida, A. M. Bruck, D. Cao, J. S. Okasinski, A. C. Chuang, H. Zhu and J. W. Gallaway, *ACS Energy Lett.*, 2023, **8**, 1273–1280. — 두꺼운 황화물 복합 양극의 깊이 분포와 SE 통로 해석을 대조할 원전.
- **[6]** R. Bradbury, G. F. Dewald, M. A. Kraft, T. Arlt, N. Kardjilov, J. Janek, I. Manke, W. G. Zeier and S. Ohno, *Adv. Energy Mater.*, 2023, **13**(17), 2203426. — 중성자 기반 반응 전선의 관측량 비교.
- **[13]** T. Ji, Y. Zhang, J. Torres, A. S. Mijailovic, Y. Tang, X. Zhao, J.-C. Bilheux, J. Wang, B. W. Sheldon, O. Oyedeji and H. Zhu, *Nat. Commun.*, 2025, **16**, 7667. — catholyte 분포와 깊이별 Li 플럭스의 불일치.
- **[14]** S. J. Cooper, A. Bertei, P. R. Shearing, J. A. Kilner and N. P. Brandon, *SoftwareX*, 2016, **5**, 203–210. — 영상에서 구한 수송 tortuosity factor의 규약.
- **[18]** C. Kim, Y. Li, A. Adam, W. Wu, G. Parker, I. Jang, Y. Ahn, Y. F. Su, H. M. Meyer, X. Y. Yu, J. Nanda and G. Yang, *Energy Storage Mater.*, 2026, **86**, 105009. — 같은 그룹의 건식 단결정 NMC811 부동태화 논문 (kim2026 카드의 참고 [9]). 이 논문은 SE 수송이 AM 보다 세 자릿수 이상 빠르다는 근거로만 인용한다 (refs 17, 18 · p.4). 후보 표가 가리킨 Kim 관측 논문 (*Mater. Today* 99 (2026) 103484) 은 이 목록에 없다.
- **[21]** N. Sharma, L. S. De Vasconcelos, S. Hassan and K. Zhao, *Nano Lett.*, 2022, **22**, 5883–5890. — 비동기→동기 전이 해석의 비교 원전.

## 13. [미확인] 목록

- σion·σe 절대값과 접촉저항·전위장·과전압 파라미터, 방전 complement의 명시식, 활성면별 전류의 총합 정규화 절차.
- 압력별/탈압 뒤 기공률, 진밀도, 상별 소성·항복·하중분담, 3D 굴곡도·연결성과의 정량 변환.
- 롤 지름·롤 압력·충전 높이, 최종 유효 전극 지름, 집전체 박 두께, 전기화학 운전 온도, 시편 간 반복·대표성 통계.
- 총 제어체적 수, 실제 내부 `Δt`와 농도 특이점 처리, 런별 계산 비용, 열화·음극 손실을 포함한 독립 검증.
- **자료 미제공(API):** `e9db599`의 ASSC 소스·기본 입력·문서 식, 저자가 출판 계산에 쓴 정확한 버전, Kim 카드 해당 줄의 전문. 원문에 이 값들이 명시되지 않았다는 사실과 로컬 파일에 값이 없다는 주장은 다르다.

## 🔗 관련 카드

- [`kim2026_operando_neutron_thick_nmc811_interior_hotspot`](kim2026_operando_neutron_thick_nmc811_interior_hotspot.md) — 후보 표 출처 꼬리 **b33 · L27 · L163 · L281**. 중앙 우선 고갈의 **관측**과 이 카드의 **모델 해석**을 분리해 상호 참조할 것. ‘이온·전자 저항 균형’은 `τe dcc≈τion dSE`라는 대리량으로 한정해야 한다. Kim 카드가 실제 σ값이나 저항 측정을 단정했는지는 원줄 미제공으로 보류. → 메인 세션: kim2026 카드 L29 는 그 논문에 복합체 σ_ion · σ_e 측정·보고가 없다고 적고, L27 의 ‘저항 균형’ 은 저자 서술의 인용이다 — 위 ‘τ 로 가중한 두 거리’ 한정을 그대로 쓴다. 그 카드의 참고 [26] 행 (L281) 이 이 논문이다 (역링크 추가) [메인 세션 대조 2026-11-30].
- 중복 상태: 메인 세션 기록은 해당 DOI grep 0건, 후보 표에는 `adam*` 없음·TWIF 언급은 Kim 카드뿐. **정본 확인 못 함 (API)**. 같은 제1저자·같은 해 다른 카드 여부도 단정하지 않는다. → 메인 세션: 정본 papers/에 이 논문 중복 카드 없음 (파일 목록 · DOI 10.1039/D6MH00464D · ‘Adam’ · ‘neutron radiography’ 검색 — 인용 카드 kim2026 만) [메인 세션 대조 2026-11-30].
- [`stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity`](stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity.md) — ref. 5 원 논문: 두꺼운 NMC111–LPSCl 양극의 깊이별 리튬화 기울기 + EIS-TLM tortuosity factor — 이 논문의 영상 τ 와 같은 정의 (tau2) 로 견줄 실측 [메인 세션 연결 2026-11-30].
- [`ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode`](ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode.md) — ref. 13 원 논문: 같은 operando 중성자 방법 · 막 쪽부터 탈리튬화 + catholyte 경사 설계 — 이 논문의 중앙 우선 고갈과 대립하는 관측 [메인 세션 연결 2026-11-30].
- [`taufactor_tortuosity_factor_tomography_tool`](taufactor_tortuosity_factor_tomography_tool.md) — ref. 14 원 논문 (Cooper 2016 · TauFactor): 영상 Laplace 로 tortuosity factor (= 이 논문 식 (S14) 의 τ · 우리 tau2) 를 구하는 규약 [메인 세션 연결 2026-11-30].
- [`wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`](wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode.md) — 이 논문이 인용하지 않은 다른 후보 기전: OCV 기울기와 반응 균일도 수 λ 로 반응대 위치를 가름 — Kim 관측 카드가 이 논문 ([26]) 과 함께 후보 기전으로 든다 ([23]) [메인 세션 연결 2026-11-30].

<!-- 끝 보고
slug adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model · 카드 약 260줄 · 크롭 첨부로 본 15 / 안 본 3 · 손/재크롭 0
INDEX_DEM 제안: 단계 7 — 영상 기반 복합 양극 접촉망 수송·깊이별 반응분포 (압밀 DEM 아님)
서지: 후보의 권·쪽·DOI 공백과 Cathodes 대문자 보완 → Mater. Horiz. 13, 6380–6385 (2026), 10.1039/D6MH00464D · queue 서지와 실질 일치
핵심: τion 1.380 / τe 1.436 (Table S1) · C/10 충전 끝 고갈 51.2% 모델 / 53.2% 관측 (p.5) · σ 두 값 없음
카드 문제: Kim의 ‘저항 균형’은 경로 대리량으로 한정 · 원문 평균 고갈 오차 방향, S7/S8 rate·부호, 전압/영상 시간축 충돌
미확인: 방전 complement·면적 정규화 구현, 코드 기본 입력, 3D 전이
못 한 것: 저장소 정적 열람·repo 그림·정본 대조·파일/git 작업 (API); 소스 실행 없음
comparison_vs_ours_DEM: 누른 채의 2D 경로 인자·활성면 분포·실측 깊이 프로파일의 대조 방법만, 압밀 물성/σ 수치 전이 없음
남의 카드 관련 줄: [adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model](adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model.md) — 중앙 고갈의 TWIF-Li 근거; σ가 아닌 τ×거리 가중
의도 대조: 일부 (출판 모델·적합 범위 확인, σ 수치 없음·코드 대조 보류)
-->
