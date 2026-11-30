<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `shi2020_assb_cathode_contact_loss_fib_sem_tomography`
본 카드 (꼴) = [E] chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md. 대상 = N-101, 본문 Communication + Supporting Information(SI).
쪽 표기: p.1–6 = 본문 PDF 쪽 = 인쇄 17399–17404 (인쇄 쪽 = 17398 + PDF 쪽). SI p.1–7은 보충 PDF 자체 쪽. 그림의 µm·µm³, Ω, 근사 기호는 쪽 그림·첨부 그림을 기준으로 읽었다.
값 표지: [인쇄] = 본문·SI·캡션·그림 속 글자, [판독] = 첨부 래스터 크롭에서 축과 점·선 위치를 눈으로 보간한 근삿값(절별 눈금·오차 병기), [카드 산술] = 그 값으로 한 계산(식 병기), [미확인] = 받은 본문+SI에 명시 없음. [저자 해석]과 [카드 제안]은 측정값이 아니다.
첨부로 본 크롭: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_S1.png, fig_S2.png, fig_S3.png. 안 본 크롭 없음. 서지·실험조건·저항의 정확값·면적률은 쪽 본문/SI에서, 재구성 상자와 공극률의 정확값은 Fig. 3 인쇄 라벨에서 읽었다. 손 크롭·다시 자른 것 없음(크롭은 실행기 몫). -->

# 황화물 복합양극의 후기 용량 급락: 50회 후 공극은 복합체 부피의 9.50%, 공극에 면한 곳은 NMC 표면의 10.4%다 — 300 MPa 재가압으로 용량이 약 80 mAh g⁻¹까지 돌아오지만, 변형 문턱이나 탈압 복원량을 잰 실험은 아니다 — Shi et al. (Journal of Materials Chemistry A, 2020)

> slug `shi2020_assb_cathode_contact_loss_fib_sem_tomography` · DOI `10.1039/D0TA06985J` · type `실험 · 방전 상태별 ex situ 3D FIB-SEM tomography · 4상 영상 분할 · 전기화학/EIS · 재가압 개입` · PDF `b3ee46b6-101._Characterization_of_mechanical_degradation_in_an_all-solid-state_battery_cathode.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Characterization of mechanical degradation in an all-solid-state battery cathode
> **저자 · 소속**: Tan Shi‡ᵃᵇ, Ya-Qian Zhang‡ᵃᶜ, Qingsong Tuᵃ, Yuhao Wangᵃ, M. C. Scott*ᵃᶜ and Gerbrand Ceder*ᵃᵇ. ᵃ Department of Materials Science and Engineering, University of California, Berkeley, CA 94720, USA; ᵇ Materials Sciences Division, Lawrence Berkeley National Laboratory, Berkeley, CA 94720, USA; ᶜ The Molecular Foundry, Lawrence Berkeley National Laboratory, Berkeley, CA 94720, USA. ‡ Co-authorship. *교신. *Journal of Materials Chemistry A* **8** (2020) 17399–17404 · DOI `10.1039/d0ta06985j` [인쇄 p.1].
> **이웃 카드 (링크만)**: [`gandla2026_layered_cathode_degradation_diagnostics_review`](gandla2026_layered_cathode_degradation_diagnostics_review.md) · [`li2026_electrochemomechanical_coupling_asslmb_review`](li2026_electrochemomechanical_coupling_asslmb_review.md)
> **절대값 전이**: 안 된다 — LZO 피복 NMC/비정질 LPS/CNF 복합체를 순환시킨 뒤의 영상·셀 응답이다. LPSCl 순수 분말의 압밀값도, 가압·탈압 한 쌍의 측정값도 아니다. 옮길 것은 공극과 접촉 손실의 **별도 정의**, 분할 방법, 접촉 손실의 공간 분포를 검사하는 방법이다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**같은 시편에서도 “얼마나 비었나”는 부피로, “어느 입자 표면이 막혔나”는 면적으로 세어야 한다.** 이 논문은 두 값을 구별하고 후기 급락에 기계적 접촉 손실이 기여한다는 독립 근거로 재가압 시험을 붙였다. 어느 변형률에서 박리가 시작되는지는 재지 않았다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 열화 전후 공극이 얼마나 변하는가? | 순환 전 → 10회 → 50회: **2.87 → 3.23 → 9.50 vol%**. 분모는 각각의 **전체 복합양극 재구성 부피**다. 후기에는 고립 기공 대신 NMC 옆에 서로 이어진 약 10 µm 규모의 판상 균열이 보인다. | [인쇄] Fig. 3 p.4, 형태 설명 p.3, Fig. 4(a–c) p.5 |
| “접촉 손실”의 정확한 수치와 분모는? | **50회 후 10.4% = 공극과 맞닿은 NMC 면적 / 전체 NMC 표면적**. 나머지에는 LPS뿐 아니라 탄소·다른 NMC와의 접촉도 든다. 초기 NMC–LPS 접촉면적의 10.4%가 사라졌다는 전후 차분이 아니다. | [인쇄] 분류 p.3, 값 p.4, Fig. 4(d–f) p.5 |
| 기계적 성분을 어떻게 구분했나? | 50회 후 **300 MPa 재가압** → 다음 방전용량 **약 80 mAh g⁻¹**, 중주파 저항 **3283 → 2755 Ω**. 적어도 손실 일부는 압력으로 되돌릴 수 있다. 어느 계면이 얼마나 다시 붙었는지는 직접 촬영하지 않았다. | [인쇄] p.2, Fig. 1(a–d) |
| 문턱·단계 6 근거인가? | 관찰되는 것은 **사이클 수에 따른 가속**이다. 공통 층상 양극에서 “up to 8%”라는 값은 선행문헌의 **부피 변화 범위**다. 이 셀의 변형량·박리 임계변형률·탈압 복원률은 없다. | [인쇄] p.1 refs. 19, 20; p.5 논의 · 임계값 [미확인] |

⛔ **300 MPa에서 공극 9.50%**라고 짝짓지 않는다. 성형 압력, 운전 중 스프링 압력, 열화 후 재가압은 다른 사건이다. 단층영상은 서로 다른 셀을 꺼내 얻었고, 촬영 중 실제 하중은 명시하지 않았다 [인쇄 p.2–3, SI p.2; 하중 미확인].

## 0-1. ★ 고른 의도 대조

대상은 후보 표 N-101의 “열화 (단계 6 과 간접)”이다. 아래 대조는 **제공된 후보 표의 문구**와 원문 사이의 대조다. 가리킨 카드 줄의 전문·개별 숫자는 제공되지 않았으므로 두 리뷰 중 어느 쪽이 어떤 수치를 오기했는지까지 단정하지 않는다.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| gandla2026 L421·L447: “공극” | **채움** | Fig. 3 p.4 [인쇄] **2.87 / 3.23 / 9.50 vol%**. LZO-NMC:LPS:CNF = 60:35:5 질량비, 순환 전/방전 종료 10·50회 별도 셀. 영상 부피 기준이지 질량·진밀도 환산값이 아니다 [인쇄 p.2–3]. |
| 같은 출처: “접촉 손실” | **채움** | 50회 후 **10.4 면적%**. 분모는 NMC 총표면, 분자는 NMC–void 면. 한 입자 주위에서 손실이 한쪽에 몰린 예도 있다. 순환 전과 10회의 같은 면적률은 [미확인] [인쇄 p.3–4, Fig. 4]. |
| 같은 출처: “변형 문턱 (2차 인용 수치가 카드마다 다르다 — §12-1)” | **없음** | p.1 [인쇄]의 “Volume changes of up to 8% during cycling are possible for common layered cathode compounds.”는 refs. 19·20 인용. 이 시편의 strain sweep도, 손실 개시 변형률도 없다. 후기 급락이 가속하는 이유 자체를 미결로 둔다 [p.5]. |
| li2026 L155: “접촉 손실 vol %” | **일부 — 대상은 맞고 단위·분모는 다름** | **9.50 vol%는 void**, **10.4%는 NMC 면적** [인쇄 p.3–4, Fig. 3–4]. “접촉 손실 vol %”라는 후보 표 표현 그대로는 인용 불가. 리뷰 원줄은 메인 세션 재대조 대상. |
| 같은 출처: “300 MPa 재가압 회복” | **채움 — 부분 회복** | 50회 후 셀 전체에 300 MPa를 다시 가한 다음 약 80 mAh g⁻¹. 초회 129 mAh g⁻¹로의 완전 회복이 아니다 [인쇄 p.2, Fig. 1(a)]. 성형 때 양극 약 300 MPa, 순환 중 약 2 MPa [인쇄 SI p.2]. 시험 온도·촬영 잔압·재가압 직후 접촉면적 [미확인]. |
| “단계 6 과 간접” | **일부** | 분리된 계면이 외력에 반응한다는 근거는 있다. 그러나 **외력을 다시 가했을 때의 전기화학 회복**이지, **외력을 뺄 때의 변위·부피·기공률 회복**이 아니다. 진밀도 기준값도 사용하지 않는다. |

## 1. 한 줄 요약

방전 상태에서 따로 채취한 셀들의 3D 영상은 공극이 후기에는 NMC 부근의 연결된 균열로 바뀐다는 것을 보여주고, 재가압 뒤 용량과 저항의 부분 회복은 접촉 손실이 후기 급락의 주요 기여자라는 해석을 지지한다. 초기 완만한 열화까지 전부 기계적이라는 결론은 아니다 [p.2–5, Fig. 1, 3, 4].

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Tan Shi, Ya-Qian Zhang, Qingsong Tu, Yuhao Wang, M. C. Scott, Gerbrand Ceder | *Journal of Materials Chemistry A* **8** (2020) 17399–17404, Communication | `10.1039/D0TA06985J` | Li–Zr-oxide(LZO) 피복 LiNi₀.₅Mn₀.₃Co₀.₂O₂(NMC), 비정질 75Li₂S–25P₂S₅(LPS), carbon nanofiber(CNF), In 금속 음극 | 셀 순환·재가압·EIS + 파괴식 직렬 절삭 FIB-SEM·영상 기반 3D 정량. DEM/MPM 아님. |

서지 [인쇄 p.1], 재료·설계 [인쇄 p.2, SI p.2]. 접수 17 July 2020, 승인 11 August 2020, 출판 20 August 2020 [인쇄 p.1]. 후보 표의 no. 34는 첫 쪽 표기에서 독립 확인할 수 없지만 권·쪽·DOI는 일치한다. PDF 정보의 단일 `Author: Tan Shi`는 전체 저자열이 아니다. SI 표지는 원제를 축약하므로 본문 첫 쪽 제목을 썼다.

## 3. 핵심 수치

### 3-1. 3D 영상이 실제로 센 것

| 상태 [인쇄 Fig. 3 p.4] | 재구성 상자의 세 변 | 전체 부피 중 void [인쇄] | 관찰·해석 구분 |
|---|---|---|---|
| 순환 전 | 57 × 33 × 29 µm³ | **2.87 vol%** | 대부분 작고 고립. 냉간 성형 때 변형된 전해질 입자 경계에 남은 기공이라는 것은 저자 해석 [p.3]. |
| 10회 후 | 66 × 41 × 31 µm³ | **3.23 vol%** | 뚜렷한 형태 차이가 작다. 미검출 크기에서의 손상까지 없다는 뜻은 아니다 [p.3]. |
| 50회 후 | 64 × 38 × 36 µm³ | **9.50 vol%** | 공극이 더 연결되고 입자 옆에 약 10 µm 규모 판상 균열. 유의한 NMC 입내 파쇄가 주 관찰은 아니다 [p.3–4, Fig. 4(a–d)]. |

- [카드 산술, Fig. 3] 공극률의 **퍼센트포인트** 차: 초기 구간 `3.23 − 2.87 = 0.36 %p`, 이후 `9.50 − 3.23 = 6.27 %p`, 전체 `9.50 − 2.87 = 6.63 %p`. 마지막 값은 순환 전 값의 `9.50 / 2.87 ≈ 3.31배`. p.3의 초기 증가 “less than 0.5%”는 **0.36 %p**로 읽어야 한다. 상대 증가는 `0.36/2.87 ≈ 12.5%`다.
- [인쇄 p.3–4, Fig. 4(d–e) p.5] **10.4%**는 50회 영상에서 분류한 면적률이다. [카드 산술] 보수 `100 − 10.4 = 89.6%`는 **어떤 고체와든 접한 NMC 표면**이지 LPS 피복률이 아니다. 또한 “most of the cathode particle surfaces”에서 손실이 관찰됐다는 말은 **총면적의 과반을 잃었다**는 뜻이 아니다.
- [인쇄 Fig. 4 캡션] 단면 스케일바 **10 µm**. (e) 전체 상자 **64 × 38 × 36 µm³**, (f) 단일 입자 주변 **18 × 20 × 18 µm³**. (f)의 회색 NMC 오른쪽에 적색 공극이 몰린다. [저자 해석 p.4] 한쪽의 분리만으로도 변형을 완화할 수 있고, 손실이 한곳에 모이면 같은 면적이 고르게 흩어진 경우보다 Li가 남은 전해질 접점에 도달할 거리가 길어진다. **확산 거리·수송계수·전 입자의 편향 분포를 정량 측정한 것은 아니다.**

### 3-2. 전기화학 — 재가압 전후가 무엇을 분리해 주는가

| 관측량 | 정확값·조건 | 읽을 수 있는 범위 |
|---|---|---|
| 방전용량 | 초회 **129**, 다음 26회에 걸쳐 **102 mAh g⁻¹**로 감소. 초기 감소율 약 **1 mAh g⁻¹ cycle⁻¹**. 30–40회 사이 급락해 **20 mAh g⁻¹ 미만** [인쇄 p.2, Fig. 1(a)]. | 노란 띠는 초기 기울기의 연장선이지 오차 막대가 아니다. |
| 재가압 | **50회 후 300 MPa**, 이후 **약 80 mAh g⁻¹** [인쇄 p.2]. [카드 산술] 초회 대비 `80/129 ≈ 62%`. | **80은 회복 후 용량**이지 “80% 회복”이 아니다. 초기 완만 감소 추세 근처로 복귀한 뒤 다시 감소한다 [Fig. 1(a)]. |
| 중주파 저항 \(R_{\rm MF}\) | 초회 **954**, 초기 10회까지 **1241 Ω**(30% 증가), 50회 **3283 Ω**(초회 대비 244% 증가), 재가압 뒤 51회 **2755 Ω** [인쇄 p.2; Fig. 1(c)]. | [카드 산술] 재가압 전 대비 `(3283−2755)/3283 ≈ 16.1%` 감소, 초회 대비 `2755/954 ≈ 2.89배`가 남는다. 용량 회복률과 저항 감소율은 같은 지표가 아니다. |
| 주파수별 응답 | HF·MF·LF 세 영역의 저항 모두 50회까지 증가, 재가압 후 감소 [인쇄 p.2, Fig. 1(c)]. | [저자 해석] MF가 양극 계면에 민감하다는 선행 근거(ref. 7)는 있으나 계면 하나와 일대일 대응하지 않는다. 음극 계면·전해질 입계도 변할 수 있다. |

**인과의 강도.** 용량 급락과 계면 근처 균열의 동반은 상관 증거다. 재가압으로 용량 일부가 돌아온 것은 **압력에 반응하는 기계적 성분**에 대한 개입 증거다. 반면 완만한 감소를 화학 열화로, 후기 급락을 기계 열화로 나눈 것은 저자 해석이다. 코팅이 반응을 완전히 막지 못했고 셀 전체에 압력을 가했으므로 두 성분을 계면별·비율별로 분해하지는 못했다 [p.2–5].

### 3-3. Fig. 1 전 패널 판독 — 정확값은 위의 인쇄값 우선

아래는 모두 **[판독, Fig. 1 p.2, 첨부 크롭]**이다. 점 중심과 선의 꺾임을 인접 눈금에 선형 보간했다. Nyquist 좌표쌍은 그림에 표시된 `(Re(Z), Im(Z))`이며 두 축 모두 kΩ다. **세로 표시 위치를 등가회로 피팅 저항으로 쓰지 않는다.**

| 패널 | 축 눈금·대략 판독 오차 | 계열별 특징점 |
|---|---|---|
| (a) 방전용량 | 주눈금 10회·20 mAh g⁻¹, 약 ±1회·±2–3 mAh g⁻¹ | 초회 인쇄값 부근에서 2회에 약 131로 작게 높아진 뒤 감소. 약 30회 88, 35회 55, 40회 16, 50회에는 바닥 약 2–3. 재가압 후 값은 §3-2의 인쇄값, 표시된 마지막 약 55회에는 약 64. 초기 감소와 급락의 기울기가 다르다. |
| (b) 전체 스펙트럼 | 양 축 주눈금 5 kΩ, 좌표 약 ±0.3–0.5 kΩ | 1회(빨강)는 원점 부근의 가장 작은 궤적으로 약 (3.6, 0.8)에서 끝난다. 20회(파랑)는 약 (0.3, 2.4)에서 (6.5, 2.8)까지. 50회(주황)는 약 (0.3, 4.6)에서 완만하게 굽고 약 (8, 4.6) 이후 길게 올라 (27.5, 26.5) 부근까지 간다. 51회(검정)는 약 (0.3, 6.6), (5.5, 6.3)을 거쳐 (15, 16) 부근에서 끝난다. 주황·검정 꼬리의 **표시 끝점**은 DC 저항이 아니다. |
| (c) 피팅 저항 | 가로 10회. 세로 **끊긴 축**: 아래 2 kΩ 간격, 중간 38·40, 위 108·110 kΩ 표기. 아래쪽 약 ±0.2, 위 두 구간 약 ±0.5 kΩ | HF(×): 초반 약 1, 20회 약 2, 50회 약 4.5 → 51회 약 2.8 kΩ. MF(○): 20회 약 2 kΩ, 나머지 주요점은 §3-2 인쇄값. LF(△): 초반 약 0.7–1, 20회 약 1.8, 50회 약 108 → 51회 약 38.5 kΩ. **LF가 가장 크게 줄지만 초회로 돌아가지는 않는다.** |
| (d) 작은 Re 영역 확대 | 양 축 주눈금 2 kΩ, 좌표 약 ±0.15–0.25 kΩ. 경계 안내 **50 kHz·6 Hz**는 그림 안 [인쇄] | 1회: 약 (0.4, 0.3) → 골 (1.0, 0.1) → (3.6, 0.7). 20회: 봉우리 (1.3, 2.6) → 골 (2.1, 2.2) → 완만한 굴곡 뒤 (6.5, 2.8). 50회: 봉우리 (2.2, 5.5) → 골 (4.5, 4.4) → 봉우리 (6.6, 5.0) → 약 (7.9, 4.6). 51회: 봉우리 (1.5, 7.0) → 골 (2.8, 6.2) → 봉우리 (4.3, 6.8) → 골 (5.5, 6.3), 이후 상승. 재가압 전후의 호 폭 변화는 (c)의 피팅 결과와 함께 읽는다. |

### 3-4. 보충 그래프 — 두 번째 셀과 영상 분할의 근거

**Fig. S1 [인쇄 SI p.4]**은 추가 셀이다. 초기 약 30회 과전압이 천천히 늘고, 35–40회 사이 가속한다. 아래는 **[판독, 첨부 Fig. S1]**. (a)는 점 중심, (b,c)는 곡선 끝·같은 용량의 선 높이를 보간했다. (a)의 주눈금 10회·20 mAh g⁻¹, 오차 약 ±1회·±2–3 mAh g⁻¹; (b,c)의 주눈금 25 mAh g⁻¹·1 V, 오차 약 ±2–3 mAh g⁻¹·±0.05–0.1 V.

| 패널 | 판독 | 해석 한계 |
|---|---|---|
| (a) 독립 셀 용량 | 시작 약 130, 20회 약 114, 34–35회 약 100, 39회 약 83 → 40회 약 43, 마지막 약 53회 약 27 mAh g⁻¹. | 급락의 재현 예이지 Fig. 1의 같은 셀·같은 바닥값이 아니다. |
| (b) 급락 전 전압곡선 | 그림 라벨 5·25·34회 [인쇄]. 방전 시작은 약 3.6–3.7 V, 중간 용량 약 75 mAh g⁻¹에서 방전 가지가 약 3.1 / 3.0 / 2.8 V 순으로 낮아진다(34회 2.81 V · 곡선 화소 디지털화, 눈금 보간) [메인 세션 대조 2026-11-30]. 방전 끝은 약 120 / 112 / 103 mAh g⁻¹, 세 곡선 모두 약 1.4 V. 충전 가지는 반대로 같은 중간 용량에서 후기 곡선이 더 높고, 상단 약 3.7 V에서 수평 구간에 닿는다. | 측정 하한에 관한 본문·SI 차이는 §11. 방전 종료점을 충전 말단 용량으로 읽지 않는다. |
| (c) 급락 구간 | 그림 라벨 34·37·38·39·40회 [인쇄]. 약 1.4 V에서의 방전 끝이 각각 약 **103 / 98 / 89 / 83 / 43 mAh g⁻¹**(38회 89.0 — (a)의 38회 점 89.2와 같음 · 곡선 화소 디지털화) [메인 세션 대조 2026-11-30]. 같은 약 25 mAh g⁻¹에서 34회 방전은 약 3.2 V(3.18 V · 화소 디지털화) [메인 세션 대조 2026-11-30], 40회는 약 2.4–2.5 V. 상단 확대에서 초기 주황 곡선은 비교적 매끈하고 후기 파랑·회색·빨강에는 평탄부·국소 하강 뒤 상승이 보인다. | 확대 삽도에는 숫자 눈금이 없어 요동 진폭을 정량화할 수 없다. 저자는 간헐적인 Li 수송으로 설명하나 접촉의 열림·닫힘을 동시 촬영하지는 않았다. |

**Fig. S2 [판독, 첨부, SI p.5]**: 가로 회색도 **0–255** 양 끝만 [인쇄]. 두 끝 사이에서 막대 위치를 비례 판독했다(약 ±5–10 gray levels; 희박한 꼬리 범위는 더 불확실). 세로 빈도 눈금·정규화가 없어 높이로 상의 양을 계산하지 않았다.

| 패널 | 분포에서 읽히는 것 |
|---|---|
| (a) 전체 영상 | 어두운 void는 0 부근, CNF는 약 80–95의 낮고 넓은 봉우리, LPS는 약 145–155의 넓은 봉우리, NMC는 약 180–190의 높은 봉우리. 밝은 쪽 약 200을 지나면 막대가 거의 보이지 않는다. |
| (b) NMC | 주 분포가 약 175에서 올라 약 185–190에 정점, 약 200에서 낮아지는 좁은 밝은 띠. |
| (c) LPS | 약 125에서 꼬리가 보이고 약 155–165에서 높으며 약 195까지 낮아지는 비교적 넓은 분포. 밝은 꼬리가 NMC 쪽과 겹친다. |
| (d) CNF | 약 65 부근에서 올라 약 85에 뾰족한 정점, 약 100–105에서 낮아진다. |
| (e) void | 왼쪽 끝 부근에 몰리며 주봉 약 5–10, 약 15 이후 급히 작아지고 약 70 부근까지 희박한 꼬리가 보인다. **검출 임계값**을 제시한 패널이 아니다. |

S2가 중요한 이유는 “서로 다른 대표 밝기”와 “모든 경계 픽셀을 단일 문턱으로 정확히 분리할 수 있음”이 다른 주장이기 때문이다. 저자는 후자를 시험해 경계 오분류를 보았고 S3의 지도학습을 택했다 [인쇄 SI p.5–6].

## 4. ★ 방법

### 4-1. 셀·시편·압력 이력

| 공정 | 장치·물질·치수·조건 | 원문 위치 |
|---|---|---|
| 활물질 | MSE Supplies LLC의 NMC, \(D_{\rm CAM}\) 약 **12 µm**. Samsung Research Japan이 Ito et al. 방법으로 **6–8 nm Li₂O–ZrO₂** 코팅. LZO의 목적은 NMC와 황화물 간 반응 억제이지 완전 차단이 아니다. | [인쇄 SI p.2, p.2–3] |
| 전해질 | 비정질 **75Li₂S–25P₂S₅**. Li₂S(99.98%, Sigma-Aldrich)·P₂S₅(99%, Sigma-Aldrich)를 화학량론으로 **50 mL ZrO₂ jar**, SPEX 8000M에서 **200 min** 분쇄. 복합양극용 미세 LPS는 heptane·dibutyl ether와 Retsch PM200에서 **40 h** 습식 분쇄. LPS 합성은 Ar 중. | [인쇄 p.2, SI p.2] |
| 혼합 | Ar glovebox, H₂O·O₂ 각각 **<0.1 ppm**. LZO-NMC **60 mg** + 작은 LPS **35 mg** 손혼합 약 **10 min**, 이후 **5 wt% CNF** 추가 후 약 **10 min** 더 혼합. 최종 NMC:LPS:CNF **60:35:5 질량비**. | [인쇄 SI p.2, p.2] |
| 셀과 경계 | custom pressure cell, **PEEK 절연 원통 내경 8 mm**, 지름 **8 mm 스테인리스 봉 두 개**가 집전체. LPS **35 mg**를 약 **100 MPa**로 먼저 압착 → 그 위에 복합양극 약 **5 mg**를 고르게 펴 약 **300 MPa** 압착 → 지름 **8 mm In 금속** 음극 부착 후 다시 약 **100 MPa**. Ar 충전 용기에 밀봉. | [인쇄 SI p.2] |
| 운전 | 스프링이 유지하는 약 **2 MPa**. Bio-Logic VMP300, **0.05 mA cm⁻²**, CCCV 충전(상단 **5 h** 유지), CC 방전. 본문 **1.4–3.7 V vs. In = 2–4.3 V vs. Li/Li⁺**, SI **2–3.7 V vs. In**. | [인쇄 p.2, SI p.2–3], 불일치 §11 |
| 임피던스·재가압 | 방전 말 EIS, **7 MHz–10 mHz**, 진폭 **10 mV**. 50회 후 **300 MPa** 재가압; 51회가 재가압 뒤 측정. | [인쇄 SI p.3, p.2, Fig. 1] |

“**The cell was sealed in an Ar-filled jar and cycled under ~2-MPa pressure provided by a spring.**” [SI p.2] 따라서 300 MPa를 장기 운전 하중으로 놓고 Fig. 1을 해석하면 안 된다. 충전 높이·성형 뒤 두께·재가압 유지시간·온도는 [미확인]. 롤이나 별도 벽 마찰 시편은 쓰지 않는 원통 셀 실험이다.

### 4-2. 영상 획득에서 3D까지

1. **상태 선택.** “Three SSB cells (before cycling, after 10 cycles, and after 50 cycles) were extracted in the discharged state and evaluated using FIB-SEM tomography.” [p.3] 동일 입자의 시계열이 아니다.
2. **기하·절삭.** FEI Helios G4 dual-beam, Ga⁺ ion beam, FEI Slice and View [SI p.3]. 시편을 **52°** 기울이고 양극 복합체를 이온빔에 수직으로 놓는다. 관찰영역 주위 trench를 깎고 노출된 단면을 BSE로 촬영한다. Fig. 2(b)에는 Pt 보호층과 절삭 방향, **30 µm** 스케일바가 보인다 [인쇄 p.3, Fig. 2].
3. **직렬 단면.** “Then, a thin slice (50 nm) was milled away from the cross-section with the ion beam, and another BSE image was taken.” [p.3] 이를 수백 회 반복. 본문은 **sub-100 nm spatial resolution**이라 한다 [p.2]. **50 nm는 절삭 간격**이지 세 축의 픽셀 간격이 모두 50 nm라는 뜻은 아니다.
4. **좌표·상 분할.** 52° 투영을 보정하도록 rescale하고 단면 스택을 정렬·crop한다 [p.3, SI p.3]. 대표 슬라이스를 수동 라벨링하여 ImageJ의 **Trainable Weka Segmentation**으로 픽셀 분류기를 학습, 전체 스택에 적용한다. Fig. S3(a)의 특징은 edge detectors, texture filters, noise reduction filters, membrane detectors. 출력은 **NMC·LPS·carbon·void**이지 “고체·빈 곳” 둘뿐이 아니다 [SI p.3, 6].
5. **재구성·대조.** Dragonfly로 3D 재구성·시각화 [SI p.3]. 약 **60 × 40 × 30 µm³**는 Fig. 2 캡션의 개략 크기이고 실제 상자 세 개는 §3-1의 Fig. 3 라벨을 따른다. Fig. S3(b)는 상별 마스크를 원래 단면에 겹쳐 보이는 **정성 검사 예**다. 독립 시험셋 정확도·오분류행렬은 [미확인].

### 4-3. 모델·입자 계산에 관해 묻는 네 가지

| 질문 | 원문 문장·위치 | 판정 |
|---|---|---|
| (i) 단단한 구·독립 점접촉 DEM의 한계? | 연구 목적은 “to visualize and quantify the loss of mechanical contact in an SSB cathode composite after cycling” [p.2]. | **DEM을 쓰거나 그 한계를 논한 문장 없음.** 실제 상 경계를 영상으로 측정한다. 이를 DEM 겹침·상대밀도 사용 한계의 인용문으로 쓰면 안 된다. |
| (ii) 입자 소성·큰 변형의 계산 곤란, 우회와 비용? | “Because the elastic deformation of a solid electrolyte is extremely small, the only way that the solid electrolyte can accommodate the volume change of the cathode particles is through displacement or irreversible deformation (plastic deformation, cracking, etc.) of particles in the composite.” [p.1, 문헌 21 인용 문맥] | **물리적 수용 기전의 설명**이다. 입자 소성 계산법의 곤란·우회법은 다루지 않았다. 힘 법칙·구성식·기계 물성 피팅·계산 입자 수·격자·시간·비용 없음. Weka 학습은 픽셀 라벨에 대한 것이고 EIS 피팅은 스펙트럼에 대한 것이지 역학 보정이 아니다. |
| (iii) 2D인가 3D인가? 전이 주장은? | “The segmented image stacks were then reconstructed into a 3D volume.” [p.3] | 연속 2D 절삭면의 깊이 정보를 이용한 **실측 3D**. 단일 2D 단면 분율을 3D 값으로 전이하는 주장·검증 없음. |
| (iv) 압력을 뺄 때의 거동? | “To investigate the mechanical contribution to this rapid capacity degradation, 300 MPa pressure was reapplied to the cell after 50 cycles to restore the mechanical contact.” [p.2] | **재가압**은 있음. 탈압 곡선·두께 복원량·잔류 압흔·누른 채와 뺀 뒤의 공극 쌍은 없음. ex situ 채취를 정해진 무하중 상태로 간주하지 않는다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | (a) 용량 급락·재가압, (b,d) 전체·확대 EIS, (c) 등가회로와 HF/MF/LF 피팅 저항 [p.2] | 재가압 효과와 완전 복원을 구별. (c)의 끊긴 축, 본문 패널 참조 오류 주의. |
| Fig. 2 · `fig_2.png` | (a,b) 절삭·BSE 기하, (c) 스택, (d) 4상 분할, (e) 3D [p.3] | 단면 → 상 마스크 → 부피·면적 계산 사슬. |
| Fig. 3 · `fig_3.png` | 행 = 순환 전/10회/50회, 열 = 전 성분/NMC/void. 상자 크기·공극 vol% 직접 표기 [p.4] | 공극 부피분율의 정본. 표면 접촉 손실 숫자를 여기서 읽지 않는다. |
| Fig. 4 · `fig_4.png` | (a–c) 단면, (d) NMC 표면 분류, (e) 전체 면, (f) 단일 입자 주변 공극 [p.5] | 고립 공극과 계면 균열, 총량과 한쪽에 모인 손실의 차이. |
| Fig. S1 · `fig_S1.png` | 추가 셀의 용량·전압, 급락 구간 충전 전압 요동 확대 [SI p.4] | 급락 시점이 고정 문턱이 아님. 독립 셀의 보조 관찰. |
| Fig. S2 · `fig_S2.png` | 전체·상별 BSE 회색도 히스토그램 [SI p.5] | 경계에서 단일 회색도 문턱이 실패하는 이유. |
| Fig. S3 · `fig_S3.png` | 수동 라벨 → 특징 기반 학습 → 스택 분할, NMC/LPS/carbon/void 마스크 예 [SI p.6] | 공극·탄소 혼동을 검사할 중간 산출물. 정량 정확도 표는 아님. |

## 6. Post-processing ★

**연산자 두 개.** 아래 식은 [카드 표기]이며 원문에 번호가 붙은 식이 아니다. 원문 정의 [p.3–4, Fig. 3–4]를 비교 계산에 재사용할 수 있도록 쓴 것이다.

- \(\phi_{\rm void}=V_{\rm void}/V_{\rm ROI}\). ROI는 해당 상태에서 분할한 복합체 전체다. 각 상자 크기가 다르므로 빨간 픽셀의 **개수**나 그림에 보이는 빨간 **투영면적**이 아니라 **그 상자에서 차지하는 부피분율**을 비교한다.
- \(f_{\rm loss}=A_{\rm NMC|void}/A_{\rm NMC,total}\). p.3은 void와 맞닿으면 “contact loss”, 다른 NMC·LPS·carbon과 맞닿으면 “with contact”로 분류한다. 따라서 \(1-f_{\rm loss}\ne A_{\rm NMC|LPS}/A_{\rm NMC,total}\)가 일반적이다. **수송에 실제 쓰이는 NMC–LPS 면**을 원하면 별도로 세야 한다.
- **위치 정보는 별도 보존한다.** Fig. 3에서 void만 떼어 연결 형상을 보고, Fig. 4(d–e)에서 NMC의 void 인접면만 표시한 뒤, (f)에서 한 입자 주위 분포를 본다. 원문은 연결성·편향을 시각적으로 보였지 percolation 확률, 연결성 지수, 입자별 각도분포를 인쇄하지 않았다.
- **전기 신호는 독립 관측으로 둔다.** Fig. 1(c) 삽도: \(R_{\rm bulk}\), 이어지는 HF/MF/LF의 \(R\parallel Q\) 가지들, 끝단 \(Q_T\). 각 주파수대의 저항 추세를 분리한다. 면적률을 \(R_{\rm MF}\) 하나에서 역산하거나 전체 셀의 LF 감소를 양극 접촉면 회복량으로 치환하지 않는다 [p.2, 4].
- **재현 한계.** 표면적 계산의 voxel-face/mesh 방식, ROI 절단면 처리, smoothing, 최소 공극 크기, 연결 이웃 규칙, 학습 분할 반복에 따른 분산은 [미확인]. 따라서 수치의 소수 자릿수가 측정 오차를 뜻하지 않는다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 비교 항목 | 이 논문 쪽 값·조건·위치 |
|---|---|
| 시편·압력 이력 | NMC/LPS/CNF 60:35:5 wt.; 분리층 약 100 → 양극 약 300 → In 부착 약 100 MPa, 순환 약 2 MPa [인쇄 p.2, SI p.2]. |
| 영상 공극 | 2.87 / 3.23 / 9.50 vol%, 순환 전/10회/50회 별도 방전 상태 셀 [인쇄 Fig. 3 p.4, 채취 p.3]. |
| 영상 계면 | 50회 NMC–void 면 / NMC 전체 면 = 10.4%, 단일 입자에서는 한쪽 집중 예 [인쇄 p.3–4, Fig. 4 p.5]. |
| 압력에 반응하는 손실 | 50회 후 300 MPa 재가압, 다음 회 방전 약 80 mAh g⁻¹; \(R_{\rm MF}\) 3283 → 2755 Ω [인쇄 p.2, Fig. 1]. |
| 비교 불가 | 압력별 밀도·Heckel·탈압 복원량·입자 변형률·응력장·압력 전후 계면면적 [미확인]. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**기준을 나란히 놓되 섞지 않는다.** 우리 랩 기준은 순수 SE 기공률 **10–13%**, LPSCl 진밀도 **1.64 g/cm³**로 고정이다 [우리 기준 B·E]. 이 논문의 **2.87 / 3.23 / 9.50 vol%** [인쇄 Fig. 3]는 *순환 이력이 다른 LPS계 복합양극*의 영상값이다. 서로의 합격·불합격 기준이 아니다. 우리 DEM의 **18배 연화·\(E_{\rm eff}=1.35\) GPa**는 재배열·입계 미끄럼·미세 파괴 등 빠진 입상 기전을 모은 유효값이며, **Heckel \(P_y=138\) MPa**도 이 논문의 성형 압력과 같은 물성이 아니다. 우리 MPM **\(E=1.53\) GPa, \(\sigma_y=0.30\) GPa, \(\nu=0.49\)**에 대응하는 측정값은 이 논문에 없다 [우리 값 B·E].

| 계획의 자리 | 가져올 것 | 못 주는 것·조건 |
|---|---|---|
| **단계 0** | 결과 전에 \(\phi_{\rm void}\), \(f_{\rm loss}\), 필요하면 NMC–SE 면적률까지 서로 다른 열로 정의한다. 분모·ROI·하중 상태·충방전 상태를 각 열에 붙인다 [p.3–4]. | 원문이 안 준 표면 mesh·경계 처리까지 같다고 가정하지 않는다. |
| **단계 5** | 간접: 성형한 복합체의 초기 공극을 제시하며, 초기에도 고립 void가 남을 수 있다는 실물 형태를 준다 [SI p.2, Fig. 3 첫 행]. | 성형 중 압력–공극 곡선이나 AM의 하중 분담은 없다. 순환 전 영상 한 점도 누른 채 잰 값이라고 할 수 없다. |
| **단계 6 · 조건 R4** | 간접: 접촉이 일부 회복될 수 있는지 보는 **재가압 개입**을 탈압 복원 측정과 구분하는 실험 설계 [Fig. 1(a,c)]. | 감압 중 되돌아옴·무하중 잔류 기공의 검증점은 없음. |
| **단계 7 · 후보 D0** | 접촉망 수송을 해석할 때, 입자당 잃은 면적뿐 아니라 손실부가 한곳에 몰렸는지 확인한다. 영상상 “고체 접촉”을 모두 이온 수송 접점으로 세지 않는다 [Fig. 4(d–f)]. | 수송망 계산·퍼콜레이션·유효전도도·점접촉에서 면적으로 가는 법칙은 없다. |
| **후보 A′-0 · 조건 R2** | 간접: AM–SE 분리를 허용해야 표현할 수 있는 실물 형상 예. 분리 후 남은 접점과 한쪽에 열린 면을 구별한다 [Fig. 4]. | 미끄럼계수·접착강도·분리 에너지·재접촉 법칙을 주지 않는다. |
| **조건 R7** | 손상을 판독할 때 AM 내부 파괴와 AM 옆의 탈결합을 다른 사건으로 분류한다. 이 시료에서는 전자가 두드러지지 않았다 [p.4]. | AM 파괴를 일반적으로 무시할 근거나 파괴 문턱은 아니다. |
| **결과 전 대조 항목 · 흐름 밖: 순환 열화** | 전체 공극, NMC–void 면, 한 입자에서의 손실 위치, 재가압 뒤 전기화학 응답을 함께 보고하되 서로 대용하지 않는다. 이 논문은 두 모델 분업 중 **공통 관측량인 기공**과 **DEM 수송 해석에 쓸 계면 형상**을 실험으로 가졌다. | 힘 사슬·Furnas dip·파괴 계산도, MPM의 소성 형상 변화·부피 보존 유동·변형률·응력장도, Heckel 분석도 없다. |
| **직접 근거 없음** | 단계 1–4; 후보 A·A′·B·C·C′·M0; U0–U6; R1·R3·R5·R6 | 메모리·해상도·속도장·입자 접촉 계산·순수 SE 보정·단위 시험·AM 하중 몫·SE 입자 경계 추적·입자별 형상변화 이력을 제공하지 않는다. |

**모델 간 규율.** DEM과 MPM은 각각 해당 실험에만 맞춘다. 이 논문의 이종 재료·순환 후 숫자에 어느 모델도 맞추지 않는다. 동일 조건의 실험과 같은 연산자로 얻은 두 모델 결과가 맞으면 교차검증이고, 어긋나면 어떤 관측량에서 어느 정도 모델 한계가 있는지를 정량화한 것이다.

## 9. 적용 인사이트

1. **출력 파일에 면적의 분자를 남긴다.** `AM–void`, `AM–SE`, `AM–carbon`, `AM–AM`을 분리해 두면 공극 접면과 이온 접촉면을 나중에도 구별할 수 있다. 접촉 개수만 센 결과를 Fig. 4의 면적률과 견주지 않는다 [단계 0·7; p.3–4].
2. **같은 면적 손실이라도 배치를 바꾸어 수송을 견준다.** 한쪽에 모인 손실과 고르게 분산된 손실을 같은 총면적에서 비교하면 “Li가 접점까지 더 멀리 가야 한다”는 저자 해석을 독립 시험할 수 있다 [단계 7, 흐름 밖: 접촉망 수송; Fig. 4(f), p.4]. 이는 카드 제안이지 논문이 수행한 수송 계산이 아니다.
3. **분할 검증에는 경계 예를 넣는다.** 원영상·4상 마스크·AM–void 경계 오버레이를 같은 단면에서 보관하고, 탄소와 void의 오분류가 면적률을 얼마나 바꾸는지 별도로 확인한다 [단계 0; Fig. S2–S3, Fig. 4(d)]. 전체 픽셀 분류가 그럴듯한 것만으로 얇은 균열의 면적이 정확한 것은 아니다.
4. **압력 이력과 전기화학 이력에 서로 다른 열을 둔다.** 성형·운전·채취·재가압 상태마다 압력을 기록하고, 재가압 전후 용량과 EIS는 같은 방전 상태에서 비교한다. 형상 회복을 주장하려면 별도의 전후 영상이 필요하다 [단계 6 간접, 흐름 밖: 열화; SI p.2–3, Fig. 1].

## 10. 인용 가능 문장

아래 영어는 원문이며, 앞의 분류가 인용의 용도를 제한한다.

| 구분 | 원문 | 위치 |
|---|---|---|
| 연구 질문 | “In this work, we focus on the mechanical failure modes of an SSB composite cathode.” | p.1 |
| 배경·문턱 아님 | “Volume changes of up to 8% during cycling are possible for common layered cathode compounds.” | p.1, refs. 19–20 |
| 저자의 예측 | “Repeated expansion/contraction of the cathode particles as they charge and discharge is thus expected to lead to contact loss at the solid electrolyte/cathode interface and hinder Li-ion transport.” | p.1 |
| 용량 관측 | “The first cycle shows a discharge capacity of 129 mA h g⁻¹.” | p.2 |
| 셀 사이 차이 | “Similar cycling behavior was consistently observed in other cells, although the sudden drop in capacity could be found earlier or later.” | p.2 |
| 재가압 결과에 대한 저자 판단 | “This result unambiguously confirms that mechanical degradation significantly contributes to capacity loss during SSB cycling.” | p.2; *contributes*, 유일 원인이라는 말 아님 |
| EIS 관측 | “During the first 50 cycles, the resistance in all the frequency regions increased.” | p.2 |
| EIS 한계 | “it is not possible to precisely assign a single frequency region to the cathode/solid electrolyte interface because of the overlapping time constants of different transport processes” | p.2, 문장 중 |
| 영상 목적 | “To directly observe and verify the possible contact loss between the cathode and solid electrolyte, FIB-SEM tomography was used to characterize the microstructural evolution in the composite cathode during cycling.” | p.3 |
| 초기 형태 | “Although the voids can be observed throughout the solid-electrolyte volume, they are mostly small and isolated.” | p.3 |
| 후기 공극 | “The total void volume increased to 9.50% of the total volume, more than three times that in the pristine sample.” | p.3 |
| 균열 위치에서 원인으로의 추론 | “This location suggests that the repeated volume change of cathode particles during cycling is likely the main driving force for the void formation.” | p.3 |
| 면적 정의에 따른 결과 | “The estimated contact loss area is 10.4% of the total cathode surface area.” | p.4 |
| 국소 분리의 해석 | “This is expected because the presence of voids on one side of the particle is sufficient to release the strain caused by the particle volume change.” | p.4 |
| 셀 전체로의 한계 | “It should be noted that the observed cathode/solid electrolyte delamination is likely only part of the overall mechanical degradation during SSB operation.” | p.4 |
| 음극 쪽 미결 | “This suggests some anode delamination could also exist and requires further study of the anode morphology.” | p.4 |
| 후기 가속 원인 미결 | “It should be noted that the reason why the mechanical degradation and associated capacity fade accelerates in the later cycles remains unclear.” | p.5 |
| 화학–기계 결합 가설 | “The gradual growth of an interfacial layer composed of various reaction products can weaken the mechanical adhesion between the cathode and solid electrolyte, promoting crack development under stress.” | p.5 |
| 저자의 후기 급락 귀속 | “The observed rapid capacity drop in later cycles is attributed to this mechanical contact loss.” | p.5, Conclusions |
| 절삭 간격 | “The slice thickness was 50 nm.” | SI p.3 |
| 3D 후처리 | “All the 3D reconstruction and visualization were performed using the Dragonfly software.” | SI p.3 |
| 전압 요동의 해석 | “This unstable voltage behavior can be explained by the intermittent Li transport to and from the contracting/expanding cathode particles.” | SI p.4, Fig. S1 캡션 |

**보고서용 한국어 문장:** Shi 등은 LZO 피복 NMC/LPS/CNF 복합양극의 50회 순환 후 공극 부피분율을 9.50 vol%, 공극과 맞닿은 NMC 면을 전체 NMC 표면의 10.4%로 구별해 보고했다. 300 MPa 재가압 뒤의 부분적 용량 회복은 후기 급락에 기계적 접촉 손실이 기여한다는 해석을 지지하지만, 재가압에 의해 복원된 계면의 면적이나 임계변형률을 측정한 것은 아니다 [인쇄 p.2–4, Fig. 1, 3–4].

## 11. 주의/한계

- **원문 내부 불일치 — 전압 하한.** 본문 p.2 **1.4–3.7 V vs. In**(2–4.3 V vs. Li/Li⁺), SI p.3 **2–3.7 V vs. In** [인쇄]. [카드 산술] 동일한 In 기준에서 하한 차 `2.0−1.4=0.6 V`. Fig. S1(b,c)의 추가 셀 방전 끝은 **약 1.4 V** [판독 §3-4]로 본문 쪽과 가깝다. 이것만으로 모든 셀의 설정을 확정하지 않는다.
- **원문 내부 불일치 — Fig. 1 패널 참조.** p.2 서술은 스펙트럼 (b,c), 저항 요약 (d)라 하지만 그림·캡션은 **(b,d) 스펙트럼, (c) 저항 요약**이다. 스펙트럼 범례 시점은 **1·20·50·51회**, 반면 p.2의 **954 → 1241 Ω**는 초기 **10회**에 대한 설명이며 (c)에는 추가 초기점이 있다. 1241 Ω를 20회로 바꾸지 않는다.
- **퍼센트 기준 확인.** p.2의 244% 증가는 [카드 산술] `(3283−954)/954≈244%`로 **초회 기준**이며, 10회 기준이면 `(3283−1241)/1241≈165%`다. p.3의 공극 증가 “less than 0.5%”도 Fig. 3상 상대 증가율이 아닌 **분율의 차**여야 맞는다(§3-1). 두 경우 모두 원문 숫자를 다른 분모로 옮기지 않는다.
- **문구와 도량형.** SI p.2에는 “both NMC powders”라 적혀 있으나 여기서 식별되는 \(D_{\rm CAM}\)은 약 12 µm 하나다. 두 번째 입도군을 만들어내지 않는다. 본문 글 층의 `mm`처럼 보이는 단위는 그림의 **µm**와 캡션 렌더를 따른다. Fig. 2의 개략 ROI와 Fig. 3의 개별 ROI는 서로 다른 정확도를 가진 표기다.
- **이력·대표성.** 상태별로 다른 셀·다른 ROI다. 10회와 50회 사이 중간 영상이 없으므로 전기화학 급락 사이클에 균열이 처음 열렸다고 시간까지 맞출 수 없다. 재가압 후 영상, 접촉면의 실제 회복량, 상태별 표본 간 분산도 [미확인].
- **검출·인과의 한계.** 영상에 안 잡히던 미세균열이 뒤에 합쳐졌을 가능성, 반응층이 접착을 약화시키거나 잔류응력을 보탤 가능성이 모두 남는다 [저자 가설 p.5]. LZO 코팅의 불안정성도 배제되지 않는다 [p.2–3]. 약 10 µm는 후기 균열의 **규모**이지 임계 길이나 균열 폭이 아니다.
- **설계 제안과 검증은 별개다.** 저자는 입자를 작게 해 표면 변위를 줄이기, 저변형 양극, 더 탄성적인 전해질, 운전 중 큰 stack pressure를 논의한다. 작은 입자의 이용률·에너지밀도 불이익 및 대형 셀의 고압 유지 문제도 적는다 [p.4–5]. 이 셀에서 입도·전해질 종류·연속 stack pressure를 바꿔 검증한 결과는 아니다.

## 12. 참고문헌 — 우리가 더 볼 것

본문 p.6 목록의 서지를 따른다. 이 목록에는 아래 문헌의 제목·DOI가 없어 보충하지 않았다.

| ref. | 목록 서지 | 볼 이유 |
|---|---|---|
| 7 | W. Zhang, D. A. Weber, H. Weigand, T. Arlt, I. Manke, D. Schröder, R. Koerver, T. Leichtweiss, P. Hartmann, W. G. Zeier and J. Janek, ACS Appl. Mater. Interfaces, 2017, 9, 17835–17845. | p.2·4의 MF/LF 계면 귀속 근거. EIS만으로 접촉을 분리할 수 있는 범위 점검. |
| 19 | A. O. Kondrakov, A. Schmidt, J. Xu, H. Geßwein, R. Mönig, P. Hartmann, H. Sommer, T. Brezesinski and J. Janek, J. Phys. Chem. C, 2017, 121, 3286–3294. | p.1의 층상 양극 부피변화 배경값 출처. 박리 문턱과 구분. |
| 20 | R. Weber, C. R. Fell, J. R. Dahn and S. Hy, J. Electrochem. Soc., 2017, 164, A2992–A2999. | ref. 19와 함께 인용된 부피변화 근거. 재료·충전 범위 확인 필요. |
| 21 | F. P. McGrogan, T. Swamy, S. R. Bishop, E. Eggleton, L. Porz, X. Chen, Y. Chiang and K. J. Van Vliet, Adv. Energy Mater., 2017, 7, 1602011. | p.1의 전해질 탄성변형이 작다는 설명의 원 출처. 실제 측정량과 정의 확인. |
| 26 | T. Shi, Q. Tu, Y. Tian, Y. Xiao, L. J. Miara, O. Kononova and G. Ceder, Adv. Energy Mater., 2020, 10, 1902881. | p.2 셀 제작, p.5 입도와 이용률 논의의 선행 연구. **같은 제1저자·같은 해의 별개 논문**. |

### 12-1. 2차 인용에 돌려줄 정정 기준

**공극**은 Fig. 3의 `2.87 → 3.23 → 9.50 vol%`; **접촉 손실**은 p.4의 `10.4% of the total cathode surface area`; **재가압**은 p.2의 `300 MPa after 50 cycles → ~80 mAh g⁻¹`; **변형 문턱은 보고하지 않았다**. p.1의 `up to 8%`를 사용하려면 refs. 19·20에 대한 층상 양극 일반론으로만 인용한다. 이것이 N-101에서 서로 다른 카드의 숫자를 대조할 기준이다. 가리킨 카드별 정확한 오기 수치는 해당 줄을 직접 보기 전에는 배정할 수 없다.

## 13. [미확인] 목록

- 이 시편의 사이클별 체적변형률·박리 임계변형률·접착력·분리 에너지·SE 항복·경도·영률·크리프·진밀도.
- 충전 높이, 양극·분리층의 성형 뒤 두께, 세부 입도분포와 미세 LPS 지름, 시험 온도, 가압 속도·시간, 탈압 경로, 영상 채취·촬영 때 유지된 압력.
- 압력–기공 곡선, 누른 채/뺀 뒤 두께·부피 쌍, 재가압 뒤 3D 공극 및 접촉면적, 순환 전·10회 시편의 NMC–void 면적률.
- 가로·세로 픽셀 피치, 시편별 정확한 슬라이스 수, 3D 표면 추정법·잘린 입자 처리, 분할 민감도·독립 정확도, 상태별 ROI 간 오차.
- 후기 가속의 단일 원인, EIS 각 호의 유일 계면 귀속, 음극 쪽 박리의 직접 영상, 단일 입자에서 본 편향이 전체에서 얼마나 흔한지.
- 본문과 SI의 전압 하한 중 모든 셀에 적용된 실제 설정. DEM·MPM 계산 및 비용은 연구 대상이 아니다.

## 🔗 관련 카드

- [`gandla2026_layered_cathode_degradation_diagnostics_review`](gandla2026_layered_cathode_degradation_diagnostics_review.md) — N-101의 b28 L421·L447. §12-1의 공극·면적·변형 문턱 구분으로 원줄 대조 필요.
- [`li2026_electrochemomechanical_coupling_asslmb_review`](li2026_electrochemomechanical_coupling_asslmb_review.md) — N-101의 b29 L155. 후보 표의 “접촉 손실 vol %”는 원문의 면적 정의와 다르다. 300 MPa 재가압과 부분 회복은 원문에 있다.
- **중복·동년 논문:** 정본 papers/에 이 논문(DOI 10.1039/D0TA06985J) 중복 카드 없음 — 파일 목록 · DOI · 시작 쪽 17399 검색에서 gandla2026 · li2026 · hayakawa2023 · lee2025의 인용만 나온다. ref. 26(Shi 2020, Adv. Energy Mater. 10, 1902881)은 다른 논문이며 정본 `shi2019_high_am_loading_particle_size_assb`(슬러그 연도 = 온라인 해) [메인 세션 대조 2026-11-30].
- [`janek2016_solid_future_battery_development`](janek2016_solid_future_battery_development.md) — 이 논문 ref 1: 고체전해질이 Li 금속 음극을 가능하게 한다는 서론 근거(refs 1–2 · p.1) [메인 세션 연결 2026-11-30]
- [`kato2016_high_power_assb_lsipscl_superionic`](kato2016_high_power_assb_lsipscl_superionic.md) — 이 논문 ref 4: SSB가 액체 LIB보다 빨리 용량이 준다는 서론 인용 묶음(refs 3–8 · p.1) [메인 세션 연결 2026-11-30]
- [`richards2016_interface_stability_pseudobinary`](richards2016_interface_stability_pseudobinary.md) — 이 논문 ref 9: 황화물 SE–산화물 양극의 화학 반응성(refs 5, 9, 11–13 · p.1) — 이 논문이 따로 떼어 본 기계 몫의 맞은편 [메인 세션 연결 2026-11-30]
- [`xiao2019_cathode_coating_screening`](xiao2019_cathode_coating_screening.md) — 이 논문 ref 14: 양극 코팅이 반응을 완화한다(refs 14–18 · p.1) — 이 셀 LZO 코팅의 배경 [메인 세션 연결 2026-11-30]
- [`mcgrogan2017_compliant_brittle_li2s_p2s5_glass_nanoindentation`](mcgrogan2017_compliant_brittle_li2s_p2s5_glass_nanoindentation.md) — 이 논문 ref 21: “the elastic deformation of a solid electrolyte is extremely small”의 출처(p.1) — Li₂S–P₂S₅ 유리 압입 영률·경도·파괴인성 [메인 세션 연결 2026-11-30]
- [`tian2017_contact_area_loss_assb_simulation`](tian2017_contact_area_loss_assb_simulation.md) — 이 논문 ref 22: 계면 접촉 손실이 Li 수송을 막는다는 예측(refs 22–23 · p.1) — 접촉 인자 γ = A/A₀ 모델 [메인 세션 연결 2026-11-30]
- [`koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb`](koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb.md) — 이 논문 ref 24: SSB 복합 양극의 기계 열화 선행 보고(refs 8, 24–25 · p.1) — 층상 양극 부피 변화 모음 [메인 세션 연결 2026-11-30]
- [`shi2019_high_am_loading_particle_size_assb`](shi2019_high_am_loading_particle_size_assb.md) — 이 논문 ref 26(Adv. Energy Mater. 10, 1902881): 셀 제작 세부(p.2)와 입도가 이용률·에너지밀도를 바꾼다는 근거(p.5) — 같은 제1저자의 다른 논문 [메인 세션 연결 2026-11-30]
- [`lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model`](lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model.md) — 이 논문을 ref 21로 인용(refs 21–24 · 그 카드 p.3, 계면을 안정화해도 심한 기계적 열화) — 국소 접촉·급수축 박리 모델로 Fig. 4의 한쪽 쏠린 접촉 손실과 견줄 짝 [메인 세션 연결 2026-11-30]
- [`hayakawa2023_dry_coated_composite_particles_conductive_additives_ab_vgcf`](hayakawa2023_dry_coated_composite_particles_conductive_additives_ab_vgcf.md) — 이 논문을 [36]으로 인용: 사이클 급락의 “mechanical degradation” 근거 [메인 세션 연결 2026-11-30]
- [`choi2018_fibsem_3d_composite_cathode_microstructure_tpb_pore_decomposition`](choi2018_fibsem_3d_composite_cathode_microstructure_tpb_pore_decomposition.md) — 같은 FIB-SEM 3D 복합 양극 분할(습식 시트 · 기공·삼중점) — 분할 · ROI · 분모 대조(이 논문 참고문헌 밖) [메인 세션 연결 2026-11-30]
- [`minnmann2024_microstructure_porosity_visualization`](minnmann2024_microstructure_porosity_visualization.md) — FIB-SEM 토모그래피로 복합 양극 기공·미세구조를 시각화 — 공극 부피분율의 정의·ROI 대조(참고문헌 밖) [메인 세션 연결 2026-11-30]
- [`hlushkou2018_void_space_ion_transport_assb_cathode`](hlushkou2018_void_space_ion_transport_assb_cathode.md) — 복합 양극의 잔류 공극이 SE 이온 수송 굴곡도를 키운다(FIB-SEM 재구성) — 9.50 vol% 공극의 수송 의미를 따질 짝(참고문헌 밖) [메인 세션 연결 2026-11-30]

<!-- 끝 보고
slug shi2020_assb_cathode_contact_loss_fib_sem_tomography · 카드 약 250줄 · 첨부로 본 크롭 7 / 안 본 0 · 다시 자름·손 크롭 없음
INDEX_DEM 절 제안: 실험 대조 → 복합양극 순환 열화·계면 접촉 손실(FIB-SEM)
서지: DOI·권·쪽 일치; PDF 정보의 단일 저자 대신 첫 쪽 6인, 후보 표 호수는 첫 쪽 미표기
핵심: 50회 공극 9.50 vol% / NMC–void 면 10.4 면적% / 300 MPa 재가압 후 약 80 mAh g⁻¹
카드 문제: b28 변형 문턱 근거 없음·b29 후보 문구의 vol% 분모 혼동; 원문 전압 하한·Fig. 1 패널 참조 불일치
남은 [미확인]: 촬영 중 하중·재가압 후 계면면적·실측 임계변형률
못 한 것: 정본 파일·이웃 줄 대조, 파일 쓰기·INDEX·그림 처리·커밋·push (API)
comparison_vs_ours_DEM: 공극 부피율과 AM–void 면적률을 독립 출력; 재가압 응답을 탈압 복원량과 분리
남의 카드에 넣을 🔗 관련 카드: b28·b29 → [Shi 2020 원측정: 공극 vol%와 NMC–void 면적%](shi2020_assb_cathode_contact_loss_fib_sem_tomography.md)
의도 대조: 일부 (접촉 손실·재가압은 채움, 변형 문턱은 없음)
-->
