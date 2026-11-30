<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `behjani2017_dem_seeded_granulation_continuous_drum_cohesion_number`
본 카드의 꼴 [E] = chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md. PDF p.1–9 ↔ 인쇄 2456–2464 (인쇄 쪽 = 2455 + PDF 쪽). 본문 9쪽, SI 없음.
[인쇄] = 본문·표·캡션·그림 글자에 적힌 값. [판독] = 첨부 크롭의 기호 중심·선·막대 끝을 축 눈금에 눈대중 보간한 근삿값(벡터 추출 아님; 그림별 눈금·판독 폭은 §3). [카드 산술] = 식과 입력을 밝힌 재계산. [카드 판정] = 관측에 대한 이 카드의 해석. [미확인] = 받은 원문 전체에 명시가 없음. 정본 카드 유무와는 별개.
첨부로 본 크롭 = fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png, fig_8.png, fig_9.png, fig_10.png, fig_11.png, fig_12.png, fig_13.png, fig_14.png, fig_15.png, fig_16.png, fig_17.png. f1·f12 추출 경고가 있으나 두 그림 모두 실제 첨부 및 원문 쪽에서 확인.
안 본 크롭 = tab_1.png, tab_2.png, tab_3.png. 표 값은 p.4 본문 표의 글과 쪽에 인쇄된 열 머리에서 읽음(표 크롭을 본 것이 아님). 손 크롭·다시 자른 것 없음(크롭은 실행기 몫). -->

# 연속형 드럼의 시드 과립화 DEM — JKR 접촉을 떼는 일과 중력 위치에너지의 비로 확대 입자의 표면에너지를 정하되, 스쿱 드럼에서는 접촉 수가 비슷해도 3 J/m²는 시드 피복, 5 J/m²는 덩어리화이며 단순 드럼의 높은 접촉 수는 입구 쌓임일 수 있다 — Behjani et al. (Advanced Powder Technology, 2017)

> slug `behjani2017_dem_seeded_granulation_continuous_drum_cohesion_number` · DOI `10.1016/j.apt.2017.02.011` · type `DEM (EDEM; Hertz–Mindlin with JKR; 습식 결합의 유효 표면에너지 + 낮은 반발계수; 3D 경사 회전 드럼; 시드–미분 직접 접촉 후처리)` · PDF `69373920-102._An_investigation_on_process_of_seeded_granulation_in_a_continuous_drum_granulator_using_DEM.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: An investigation on process of seeded granulation in a continuous drum granulator using DEM
> **저자 · 소속**: Mohammadreza Alizadeh Behjaniᵇ, Nejat Rahmanianᵃ,* (교신), Nur Fardina bt Abdul Ghaniᶜ, Ali Hassanpourᵇ. ᵃ Chemical Engineering Programme, School of Engineering, Faculty of Engineering and Informatics, University of Bradford, Bradford BD7 1DP, UK; ᵇ School of Chemical and Process Engineering, University of Leeds, Leeds LS2 9JT, UK; ᶜ Chemical Engineering Department, Universiti Teknologi PETRONAS, Tronoh 31750, Perak, Malaysia. *Advanced Powder Technology* **28** (2017) 2456–2464 · DOI `10.1016/j.apt.2017.02.011` [인쇄 p.1].
> **이웃 카드 (링크만)**: [`alizadeh2018_dem_adhesion_calibration_segregation_heap`](alizadeh2018_dem_adhesion_calibration_segregation_heap.md) · [`roessler2019_dem_cohesive_aor_cylinder_lift_calibration`](roessler2019_dem_cohesive_aor_cylinder_lift_calibration.md)
> **절대값 전이**: 안 된다 — PEG 수용액이 탄산칼슘 표면을 균일하게 적셨다고 놓은 중력 드럼의 유효 접촉값이다. 가져올 것은 에너지비의 정의와 피복 판정법이지, 건식 LPSCl–NCM의 표면에너지·항복·압밀값이 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

점착 믹싱에서 입자를 키우고 무르게 한 뒤 무엇을 보존했는지 설명할 **응집수 원전**이며, 동시에 그 수를 보존하는 것만으로는 원하는 **시드별 피복 구조**가 보장되지 않는다는 대조 사례다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 무엇을 중력과 견주는가? | 최대 인장력/무게가 아니라 JKR 접촉의 **분리에 필요한 일** \(W_c\)을 높이 \(R^*\)만큼의 위치에너지 \(mgR^*\)로 나눈다. 상수를 생략한 식에는 등가 탄성률까지 남는다. | [인쇄] p.3 식 (1)–(8), Fig. 3·4 |
| 젖은 입자를 어떻게 대신했나? | 표면장력 효과 → JKR 표면에너지 \(\Gamma\), 점성 소산 → 낮은 반발계수 \(e=0.2\). 실제 다리의 생성·신장·파단을 푼 것이 아니다. 원문 모델명은 **Hertz-Mindlin with the JKR model**이다. | [인쇄] p.2 §2.2, p.4 Table 2 |
| 무차원화로 무엇을 예측했나? | 실험 물성 기준 \(Coh=0.316\)에 대응하는 DEM 입력은 \(2.1\ \mathrm{J/m^2}\). 스쿱·50 rpm의 별도 네 수준 비교에서 저자가 고른 값은 \(3.0\ \mathrm{J/m^2}\). 전자는 환산, 후자는 형상과 접촉 수를 함께 본 선택이다. | [인쇄] p.3–4 §2.3·Table 1, p.7–8 §3.3·Fig. 14·15 |
| 접촉이 많으면 잘 섞였나? | 단순 드럼 10 rpm에서 접촉이 가장 많지만 입구에 쌓인다. 스쿱은 입자를 들어 올려 접촉을 바꾸며 일부 시드 둘레에 미분층을 만든다. **총수, 개별 시드 분포, 공간 배치**를 따로 봐야 한다. | [인쇄] p.5–7 §3.1–3.2; Fig. 7–10·12·13 |
| 크기비가 바뀌면 무엇으로 비교하나? | 최대 수용 접촉 수로 규격화한다. 4:1의 기하 추산 \(88\pm2\)와 별도 한 시드 DEM의 실용 피복 기준 65는 다르다. 8:1에서는 미분 부피를 유지하고 개수를 늘렸다. | [인쇄] p.6·8 §3.1·3.4, Fig. 11·16·17 |

⛔ **한정어**: 연속형 *장치*에서 투입은 처음 8 s뿐이고 총 관찰은 20 s다 [인쇄 p.4 §3]. 정상상태 생산수율, 피복층 강도, 투입물이 배출될 때의 피복, 고압 가압·탈압을 검증한 논문이 아니다. 큰 입자와 작은 입자는 강성이 다른 두 재료가 아니라 같은 DEM 물성의 두 크기다 [인쇄 p.4 Table 1].

## 0-1. ★ 고른 의도 대조

후보 표 N-102의 의도: 믹싱 (점착) — “응집수 원전” · “응집수 · SJKR + 낮은 반발 (액체 다리)”. 다음 대조는 제공된 출처 꼬리에 한한다.

| 의도의 문장 · 출처 | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| “응집수 원전” — b02 `alizadeh2018_dem_adhesion_calibration_segregation_heap` L266 | **채움** | 저자들이 \(Coh\)를 제안하고 식으로 유도한 뒤 사용한다. \(W_c/(mgR^*)\) → \((\Gamma^5/(E^{*2}R^{*8}))^{1/3}/(\rho g)\); 실험 물성 25 °C 열의 0.316, DEM 범위 0.029–1.351 [인쇄 p.3 식 (3)–(8), p.4 Table 1]. 모든 분야의 ‘응집수’ 최초 명명이라는 뜻은 아니다. |
| “응집수” — b07 `roessler2019_dem_cohesive_aor_cylinder_lift_calibration` L231 | **채움** | 조대화·연화 후 \(\Gamma\)의 규모를 고르는 에너지 상사. 안식각·원통 인발로 \(\Gamma\)를 역산한 시험은 아니다 [인쇄 p.3–4 §2.2.1–2.3]. |
| “SJKR + 낮은 반발 (액체 다리)” — 같은 b07 L231 | **일부** | 낮은 반발과 습식 결합의 대리 표현은 맞는다. 입자–입자/입자–기하 모두 \(e=0.2\) [인쇄 p.4 Table 2]. 그러나 원문은 **JKR**, SJKR라는 명칭·단순화 법칙은 **없음**. 명시적 액체 다리의 부피·점도·파단거리도 없음. *“The surface tension forces are considered by implementing the particles surface energy in the JKR model and to account for viscous dissipation, a low restitution coefficient is selected [14].”* [인쇄 p.2 §2.2] |
| “믹싱 (점착)”의 관측 대상 | **채움 (시드 과립화에 한정)** | CaCO₃ + aqueous PEG 4000, 기울어진 드럼의 중력·회전 중 접촉. 시드 둘레에 미분이 붙는가를 잰다. 조성 균질화 지수나 누른 채/뺀 뒤의 기공률이 아니다. 압력·진밀도 기준 없음; 25 °C는 실험 물성 표의 조건 [인쇄 p.3–5, Tables 1–3]. |

서지 대조: 후보 행의 세 저자 표기는 제3저자 **Nur Fardina bt Abdul Ghani**를 빠뜨렸다. b02 쪽의 네 저자 단서가 원문 저자 수와 맞는다. 후보 행의 호 `(10)`은 받은 첫 쪽·머리글에서 확인되지 않아 정본 서지에 덧붙이지 않았다. DOI와 쪽은 일치한다.

## 1. 한 줄 요약

경사 드럼에 시드와 미분을 공급한 DEM에서, 단순 드럼은 분리된 채 접촉을 유지했고 스쿱 드럼은 접촉을 바꾸며 일부 시드를 피복했다. 점착을 더 키우면 피복이 계속 좋아지는 것이 아니라 여러 시드를 한 덩어리에 가두므로, 저자들은 접촉 시계열을 시드별 직접 접촉 분포 및 형상과 함께 읽었다 [인쇄 p.4–9 §3–4, Fig. 6–17].

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Mohammadreza Alizadeh Behjani · Nejat Rahmanian · Nur Fardina bt Abdul Ghani · Ali Hassanpour | *Advanced Powder Technology* 28 (2017) 2456–2464, Original Research Paper | `10.1016/j.apt.2017.02.011` | 탄산칼슘 분말, aqueous Polyethylene Glycol (PEG) 4000 바인더; 계산은 시드·미분 구 | 3D 드럼 DEM, 접촉 에너지 상사, 기하 추산 + 한 시드 DEM + 개별 접촉 후처리. 신규 드럼 실험 대 계산의 검증 시험 아님 |

- [인쇄 p.1] 접수 2016-09-08, 수정본 2017-01-25, 승인 2017-02-09, 온라인 2017-02-22. 교신 `n.rahmanian@bradford.ac.uk`. 머리글은 `M.A. Behjani et al.` [인쇄 p.2 이후].
- [인쇄 p.2 §1.2, Fig. 1·2] SEM은 인용 [15]가 붙은 구조 예시, regime map은 [12]의 **배치 Cyclomix**다. 둘 다 이 논문의 연속 드럼 산출물이나 검증용 동시 실험이 아니다.
- 제공된 메인 세션 메모: DOI 검색 0건, 후보 확인란에 `behjani*` 및 쪽 번호 인용 검색 기록. 파일 목록·동년 저자·제목 검색은 이 호출에서 하지 못했다. **정본 확인 못 함 (API)**. 메인 세션 확인: 정본 papers/에 중복 카드 없음(파일 목록 · DOI · ‘Behjani’ — 인용 카드만) [메인 세션 대조 2026-11-30].

## 3. 핵심 수치

### 3-1. 힘이 아니라 일: 무엇이 조대화 식에 남는가

다음 식·기호는 [인쇄 p.3 식 (1)–(8), Fig. 3·4]. \(F_C\)는 인장력의 **크기**, \(R_i,E_i,\nu_i\)는 각 구의 반지름·영률·푸아송비, \(\Gamma\)는 이 논문 표기의 표면에너지다.

| 단계 | 원문 식 | 해석 |
|---|---|---|
| 최대 인장력 | \(F_C=\tfrac32\pi R^*\Gamma,\quad R^*=(1/R_1+1/R_2)^{-1}\), 식 (1)·(2) | Fig. 3에서 접촉 진입 시 인력 크기 \(8F_C/9\), 당겨 떼어질 때 \(5F_C/9\); 최대 인장력과 떨어지는 지점의 힘을 구별한다. |
| 접촉을 떼는 일 | \(W_c=7.09(\Gamma^5R^{*4}/E^{*2})^{1/3}\), 식 (3); \(1/E^*=(1-\nu_1^2)/E_1+(1-\nu_2^2)/E_2\), 식 (4) | Fig. 3의 음의 겹침 쪽 빗금 면적. 접촉이 탄성적으로 눌렸다 돌아와도 겹침이 0일 때 곧바로 떨어지지 않는다. |
| 중력 기준 | \(Coh=W_c/(mgR^*)\), 식 (5)·(6) | Fig. 4에는 위쪽 접착력과 아래쪽 무게가 그려져 있지만 **정의는 \(F_C/mg\)가 아니다**. 특성 높이가 등가 반지름이다. |
| 상수 제거 후 | 식 (7)에서 질량 스케일을 \(\rho R^{*3}\)로 놓고 상수 계수를 제거. 식 (8): \(Coh=(\rho g)^{-1}(\Gamma^5/(E^{*2}R^{*8}))^{1/3}\) | 식 (6)의 7.09를 보존한 절대 에너지비와 식 (8)의 상수 생략 지표를 같은 수치 관례라고 간주하지 않는다. |

- [카드 산술, 식 (8)] 동일한 정의·구 쌍에서 \(Coh\)를 고정하면 \(\Gamma\propto(\rho g)^{3/5} E^{*\,2/5}R^{*\,8/5}\). 같은 크기 변화에도 **어떤 접촉 쌍의 \(R^*\)**를 넣었는지가 필요하다. 단지 지름 배율만 곱하는 규칙이 아니다.
- [카드 산술, p.4 Table 1·식 (2)·(4)·(8)] 표의 DEM 기준을 재현해 보면, 지름 8 mm–2 mm 쌍에서 \(R^*=4\times1/(4+1)=0.8\) mm, \(E^*=0.24/[2(1-0.2^2)]=0.125\) GPa다. \(\rho=800\ \mathrm{kg/m^3}\), \(g=9.81\ \mathrm{m/s^2}\) 가정으로 \(\Gamma=0.5,\ 5.0\ \mathrm{J/m^2}\)를 식 (8)에 넣으면 약 0.029, 1.35로 표 범위가 재현된다. 역으로 \(0.5(0.316/0.029)^{3/5}\simeq2.1\ \mathrm{J/m^2}\)이며 **2.1 자체는 저자 인쇄값**이다. 실험 열도 지름 0.043 mm인 같은 구 둘, \(\nu=0.2\)를 택하면 \(R^*=0.01075\) mm로 약 0.316이다. 이는 표와 맞는 입력 조합의 확인이지 저자가 모든 쌍의 선정 절차를 명시했다는 뜻은 아니다.
- [카드 산술, 같은 식·Table 1·p.8 §3.4] 미분 지름을 2 → 1 mm로 줄이면 시드–미분 \(R^*=0.8\to4(0.5)/(4+0.5)=0.444\) mm. 다른 입력을 고정하면 식 (8)의 쌍 \(Coh\)는 \((0.8/0.444\ldots)^{8/3}\simeq4.8\)배가 된다. 따라서 **동일 미분 부피** 비교는 **동일 응집수** 비교와 다르다. 저자가 크기비 시험에서 쌍별 \(\Gamma\)를 다시 맞췄다는 기록은 없다.

### 3-2. 표에 실린 입자·벽·장치

각 열의 값은 [인쇄 p.4 Table 1], PEG의 역할은 [인쇄 p.3 §2.3]. ‘Geometry’는 장치 벽 물성 열이다.

| 물성 | Experiment @ 25 °C | DEM 입자 | Geometry |
|---|---:|---:|---:|
| 입자 지름 (mm) | 0.043 | 미분 1–2, 시드 8 | — |
| 밀도 (kg/m³) | 2750 | 800 | 7800 |
| 푸아송비 | 0.2–0.3 | 0.2 | 0.29 |
| Young’s modulus (GPa) | 69.9 | 0.24 | 200 |
| 표면에너지 (J/m²) | 0.043 | 0.50–5.00 | 0.50–5.00 |
| \(Coh\) | 0.316 | 0.029–1.351 | — |

실험 열의 \(\Gamma=0.043\ \mathrm{J/m^2}\)는 본문이 [27–29]로 뒷받침한 **PEG의 평균 표면에너지**다 [인쇄 p.3–4]. 새 드럼에서 측정한 젖은 시드–미분 쌍의 분리 일이 아니다. 원문은 크기와 *shear modulus*를 고른다고 서술하지만 Table 1의 인쇄 물성명은 *Young’s modulus*다.

| 상호작용 계수 | 입자–입자 | 입자–기하 | 위치 |
|---|---:|---:|---|
| 반발 \(e\) | 0.2 | 0.2 | [인쇄] p.4 Table 2 |
| 정지마찰 | 0.6 | 0.7 | [인쇄] p.4 Table 2 |
| 구름마찰 | 0.1 | 0.1 | [인쇄] p.4 Table 2 |

- [인쇄 p.4 Table 3·§2.4, Fig. 5] 두 장치의 명목 치수는 동일: 약 3.1 L, 길이 400 mm, 외경/내경 100/99 mm, 경사 0.05 rad. 차이는 내벽 스쿱의 유무. [카드 산술] 내경 원기둥으로 \(\pi(99/2)^2(400)\ \mathrm{mm^3}\simeq3.08\) L, 경사 \(0.05(180/\pi)\simeq2.86^\circ\). 벽 재료의 명칭과 스쿱 치수는 [미확인].
- [인쇄 p.4 §3, p.6 §3.2, p.7 Fig. 12, p.8 §3.4] 각 크기군 안에서는 단분산. 시드 40개. 단순 드럼 10·50·100 rpm, 스쿱 비교 범례 **30**·50·100 rpm. 좌측에서 중력하 공급, 오른쪽으로 기울여 회전. 0–8 s 공급 후 입자 수 고정, 총 20 s. 크기비 8:1에서는 미분 32,000개, 기준의 8배.
- [카드 산술, 위 조건] 4:1 미분은 \(32{,}000/8=4{,}000\)개. \(4{,}000(2\ \mathrm{mm})^3=32{,}000(1\ \mathrm{mm})^3\)이므로 같은 구 형상과 밀도에서 미분 부피·질량이 보존된다. 공급 완료 시 구의 총 고체부피는 \((\pi/6)[40(8)^3+4{,}000(2)^3]\simeq27.5\ \mathrm{cm^3}\). 명목 장치 부피로 나누면 약 0.89%다. 이는 **고체 자체 부피/드럼 부피**이지 공극을 포함한 입자층 충전율 측정값은 아니다.

### 3-3. 배치와 연속형 드럼을 분리해서 읽기

[인쇄 p.2 Fig. 1·2] Fig. 1의 SEM에는 중심부와 외곽층의 명암 차이가 보이고 스케일 바는 2 mm다. Fig. 2에서 세로축은 임펠러 팁 속도(m/s), 가로축은 \(D_s/D_f\); “Seeding (100%)”, “Intermediate seeding <50% seed”, “No seeding”은 **[12]의 배치 장치 영역명**이다. 이 %는 뒤의 **한 시드의 피복률**이 아니다.

[판독, Fig. 2] 세로 경계는 크기비 약 \(2.2\pm0.1\), 오른쪽 영역의 가로 경계는 약 \(3.6\pm0.1\ \mathrm{m/s}\) (축 큰눈금 2 및 1 m/s, 점선 위치 보간). 왼쪽은 미형성, 오른쪽 아래는 중간, 오른쪽 위는 완전 seeding 영역으로 표기된다. 이 선을 드럼 rpm의 경계로 환산할 근거는 없다.

### 3-4. 장치와 속도: 접촉 총수가 틀린 답을 주는 경우

아래 접촉 수는 충돌의 **누적 횟수**가 아니라 해당 시각 시드–미분 **직접 접촉 쌍의 총수**다 [인쇄 p.5 §3.1, Fig. 7]. Fig. 7·9·12의 [판독]은 가로 2 s, 왼쪽 세로 100접촉 큰눈금에서 선 또는 기호 중심을 읽었다(시간 약 ±0.2 s, 접촉 약 ±10–20개). Fig. 9의 오른쪽은 별도 에너지 축, 큰눈금 0.2 mJ, 판독 약 ±0.03–0.05 mJ다.

| 그림·계열 | 시작·전환·후반부 | 무엇과 함께 읽나 |
|---|---|---|
| Fig. 7 단순 10 rpm [판독 p.5] | 0에서 공급 끝 무렵 약 735–740, 약 9 s에 약 745, 이후 약 710까지 내렸다가 마지막 표시점(약 19 s) 약 730 | 입구 한곳에 갇히므로 접촉 수가 높다. [인쇄 p.5, Fig. 8] |
| Fig. 7 단순 50 rpm [판독 p.5] | 0 → 8 s 약 410 → 12 s 약 475 → 20 s 약 515. 공급 종료 뒤에도 완만히 증가 | 입구 쌓임이 풀리고 축 방향으로 퍼지지만 주로 바닥층이다. |
| Fig. 7 단순 100 rpm [판독 p.5] | 0 → 8 s 약 550–560 → 12 s 약 605 → 마지막 약 615. 순위는 10 > 100 > 50 rpm | 회전 속도에 대해 단조가 아니다. 본문은 세 경우를 약 750·600·500으로 요약한다 [인쇄 p.6 §3.2; 순서 10·100·50 rpm]. |
| Fig. 9 단순/스쿱 접촉 [판독 p.6] | 둘 다 0에서 시작. 8 s 약 410/390. 약 16 s 스쿱이 잠깐 약 540으로 단순(약 500)을 넘지만, 20 s는 약 515/400 | 단순 곡선은 매끈하고 스쿱 곡선은 크게 출렁인다. 스쿱이 내내 더 많은 접촉을 낸다는 그래프가 아니다. |
| Fig. 9 단순/스쿱 총 운동에너지 [판독 p.6] | 단순: 0 → 약 7 s의 0.12 mJ → 약 10 s 이후 거의 0. 스쿱: 0 → 약 8 s의 1.0 mJ → 11–13 s 약 1.4 mJ, 약 16 s 0.8 mJ로 내려갔다가 마지막 표시점 약 19 s에서 1.5 mJ | 에너지는 오른쪽 축에서만 읽는다. 단순 드럼은 운동이 멎어도 접촉은 남는다. |
| Fig. 12 단순 세 계열 [판독 p.7] | Fig. 7과 같은 순서. 8 s 약 740/410/550에서 후반 약 730/515/615 (10/50/100 rpm) | 캡션의 “potential number of seeded granules”와 달리 **세로축은 접촉 수**. 시드 수보다 훨씬 큰 값은 과립 개수가 아니다. |
| Fig. 12 스쿱 30 rpm [판독 p.7] | 0에서 증가, 약 9–11 s에 약 500–540, 약 14 s 이후 450–550 부근을 오가고 끝 약 465 | 스쿱의 낮은 속도 곡선은 10 rpm이 아니다. |
| Fig. 12 스쿱 50 rpm [판독 p.7] | 8 s 약 390–400, 11–12 s 약 370, 약 16 s 피크 약 540, 끝 약 400 | 변동이 커 단일 시각 순위는 불안정하다. |
| Fig. 12 스쿱 100 rpm [판독 p.7] | 8 s 약 490–500, 10–11 s 약 560–590, 14 s 무렵 다른 스쿱 곡선들과 만나며 끝 약 500 | 저자의 “rather the same”은 특히 14 s 이후 비슷한 범위라는 뜻이지 세 곡선의 값이 같다는 뜻은 아니다 [인쇄 p.6 §3.2]. |

**관측**: 단순 드럼 50 rpm, \(\Gamma=1.5\ \mathrm{J/m^2}\)의 8·20 s 장면에서 큰 빨강 시드가 작은 파랑 미분층에 노출돼 있다 [인쇄 조건 p.4–5, Fig. 6]. Fig. 8은 행 10·50·100 rpm, 열 2·4·8 s로서 저속의 입구 쌓임과 더 빠른 경우의 축방향 퍼짐을 보인다. Fig. 10은 50 rpm, 10 s의 장치 비교로, 스쿱에서 들어 올려진 미분 집합과 그 안의 일부 피복된 시드가 보인다 [인쇄 p.6–7 Fig. 8·10].

**저자 해석**: 단순 드럼의 층 분리는 Brazil nut effect 및 약한 상대운동, 저속의 높은 접촉 수는 갇힘에 돌린다. 스쿱에서의 변동은 성장·파괴의 반복에 돌린다 [인쇄 p.5 §3.1]. **카드 판정**: 시각별 접촉 수와 운동에너지는 그 설명에 부합하지만, 개별 과립의 파괴율·결합 수명이나 전단응력 자체를 잰 것은 아니다.

### 3-5. 피복 기준과 시드별 분포

- [인쇄 p.5–6 §3.1, Fig. 11] 시드 하나에 직접 닿는 미분의 최대 수를 여기서는 *coordination number*라 부른다. 보통의 입자층 **평균 접촉 이웃 수**와 다르다. 기하 추산은 반지름 \(R_s+R_f\)인 가상구 면적을 조밀 단층의 미분 하나 점유면적으로 나눈다. 4:1에서 저자 추산 \(88\pm2\), Deiters [34]의 추산 92. 별도로 강한 시드–미분 점착 조건에서 시드 하나를 굴려 **65개**를 실용적인 완전 피복 기준으로 채택했다.
- [판독 p.7 Fig. 11] 가로 0.5 s, 세로 10개 눈금, 점 중심 기준 ±0.07 s·±1–2개. 처음 거의 0, 약 0.8 s에 38, 약 1.05 s에 50, 약 1.5 s에 63. 약 1.9–4.4 s에 **인쇄 기준 65** 부근이 길게 유지되지만 약 4.6 s 67, 약 5.0–5.3 s **70**(관측 최대 · 그림 벡터 경로 추출), 마지막은 69 부근이다 [메인 세션 대조 2026-11-30]. **65는 관측 최대치가 아니다.**
- [인쇄 p.7 §3.2, Fig. 13] 10 s에서 피복률 구간별 **시드 개수 비율**을 비교한다. 아래는 큰눈금 10%p에서 막대 끝을 읽은 값 [판독, 오차 약 ±1–2%p]; 가로 구간은 [인쇄]. 오른쪽의 빈 구간은 막대 미표시다.

| Fig. 13 계열 | 0–10% 피복 | 10–20% | 20–30% | 30–40% | 40–50% |
|---|---:|---:|---:|---:|---:|
| 단순 100 rpm | 약 3% | 약 28% | 약 58% | 약 13% | — |
| 스쿱 50 rpm | 약 35% | 약 35% | 약 20% | 약 8% | 약 3% |
| 스쿱 100 rpm | 약 20% | 약 23% | 약 25% | 약 33% | — |

단순 100 rpm은 중간 한 구간에 몰린다(본문은 **56%**라 기재 [인쇄 p.7]). 스쿱 100 rpm은 30–40% 구간의 시드가 가장 많고, 40–50% 구간에 소수라도 나타나는 것은 스쿱 50 rpm뿐이다. 같은 50 rpm 조건에서 **대부분은 20% 미만**이다. 따라서 스쿱이 만든 일부 좋은 구조와 전체 시드의 균일성을 같은 주장으로 쓰지 않는다.

### 3-6. 표면에너지: 접촉 총수의 포화와 과립 구조의 붕괴

[인쇄 p.7–8 §3.3, Fig. 14·15] 스쿱·50 rpm 고정; \(\Gamma=0.5,1.5,3.0,5.0\ \mathrm{J/m^2}\). Fig. 14의 가로 2 s, 세로 100접촉 눈금에서 기호·선 중심을 읽음 [판독, 약 ±0.2 s·±10–20접촉]. Fig. 15는 같은 네 조건의 **정면 형상**이며 표의 마지막 열은 저자 분류다.

| \(\Gamma\) (J/m²) | Fig. 14 특징점 | Fig. 15에서 구분되는 상태 |
|---:|---|---|
| 0.5 | 0에서 8 s 약 180, 이후 약 200–300에서 변동. 본문은 20 s 약 300, 평균 200 [인쇄 p.8] | **Segregation**. 미분이 바깥, 시드가 상대적으로 안쪽에 있으며 독립 피복체가 잘 안 보임. |
| 1.5 | 8 s 약 385, 11 s 부근 약 370, 16 s 직전 약 545, 끝 약 400 | **Granulation**. 스쿱에 올라간 집합 중 일부 시드에 피복. |
| 3.0 | 8 s 약 600, 10–12 s 약 690–735부터 거의 포화, 끝 약 720 | **Granulation**. 개별 시드를 둘러싼 미분이 보임. 저자가 이 조건의 최적으로 선택. |
| 5.0 | 8 s 약 580–600, 10 s 부근 약 725; 3.0 곡선과 여러 번 겹치거나 순서가 바뀌며 끝 약 755 | **Coagulation**. 시드 여러 개와 미분이 한 덩어리가 됨. 접촉이 조금 더 많아도 원하는 구조는 아님. |

[인쇄 p.8] 저자는 0.5의 평균에 비해 1.5가 약 두 배, 3.0과 5.0이 약 3.5배라고 서술한다. **평균 창은 명시되지 않았다.** [카드 판정] 3.0은 접촉 수의 전역 최대가 아니라 *시험한 네 수준 중* 분리를 피하고 다중 시드 덩어리화도 피한 선택이다. 환산 예측값 2.1을 직접 돌린 곡선은 없다.

### 3-7. 크기비: 분모가 바뀌는 시험

[인쇄 p.8–9 §3.4, Fig. 16·17] 스쿱 30 rpm(Fig. 16 캡션). 시드 지름 8 mm 유지, 미분 지름 2 → 1 mm, 총 미분 부피 유지. 8:1 이론 배위수 \(291\pm2\), 4:1 이론값의 약 3.3배. Fig. 16의 *contact ratio*는 **전체 시드–미분 접촉 수/해당 크기비의 배위수**로, 한 시드의 백분율이 아니다.

- [판독 Fig. 16] 가로 2 s, 세로 1 눈금; ±0.2 s·±0.1–0.2. 두 곡선은 0에서 시작해 약 6 s, 비 약 3.5–4 부근까지 비슷하다. 4:1은 8 s 약 4.8, 10 s 약 6.0, 말기 약 5.2–5.3. 8:1은 8 s 약 5.4, 10 s 약 6.7로 공급 종료 뒤에도 오른다. **4:1 후반 5–6, 8:1 약 16 s부터 8.5 포화**는 본문에도 있다 [인쇄 p.8–9].
- [인쇄 p.1 초록] “60% increase in seeds surface coverage”. [카드 산술, Fig. 16 말단] \(8.5/5.3-1\simeq60\%\)와 규모가 맞는다. **60%p 면적 증가도, 시드마다 피복이 60%라는 뜻도 아니다.** 초록의 산출 시점·정확한 분모는 [미확인].
- Fig. 17은 가로 피복 구간, 세로 그 구간의 시드 비율이다. [판독 p.8 Fig. 17, 세로 큰눈금 10%p, 막대 끝 ±1–2%p]. 구간·시각은 [인쇄]. 50–100% 구간에는 표시된 막대가 없다.

| Fig. 17 계열 | 0–10% | 10–20% | 20–30% | 30–40% | 40–50% |
|---|---:|---:|---:|---:|---:|
| 4:1, 10 s | 약 17.5% | 약 32.5% | 약 32.5% | 약 15% | 약 2.5% |
| 8:1, 10 s | 약 2.5% | 약 37.5% | 약 42.5% | 약 17.5% | — |
| 8:1, 20 s | 약 5% | 약 17.5% | 약 22.5% | **50% [인쇄 p.9]** | 약 5% |

동일 10 s에서 8:1은 거의 못 덮인 시드의 비율이 낮다. 8:1의 시간을 더 늘리면 30–40% 구간이 최빈 구간이 된다. **4:1, 20 s 분포는 이 그림에 없다**. 마지막 두 행의 차이는 크기비 효과가 아니라 같은 크기비에서의 시간 효과다.

## 4. ★ 방법

**계산 사슬.** AutoCAD 2007로 동일 치수의 단순/스쿱 드럼을 만들어 EDEM 2.7.0으로 옮겼다 [인쇄 p.2 §2.2, p.4 §2.4]. 재료·치수·접촉계수는 §3-2의 Tables 1–3 전사와 같다. 원통 내부에서 두 크기의 구를 중력으로 공급하고 회전시킨다. Hertz 법선 탄성·Mindlin 접선 접촉에 JKR 접착을 쓰며 바인더는 따로 흐르지 않는다. *“In this study, it is assumed that the binder has uniformly covered the particles, thus the model is applied for all the particles equally.”* [인쇄 p.4 §2.3] 습윤 분포·농도에 따라 접촉마다 달라지는 모형이 아니다.

**무엇을 맞추고 무엇으로 확인했나.** (1) 계산을 줄이도록 입자 크기와 강성을 먼저 고른다. (2) 문헌 실험 물성의 \(Coh\)와 같은 규모를 내는 표면에너지 하나를 역산한다. 이 단계의 종속 입력은 \(\Gamma\) 하나지만, 모델의 자유 입력 전체가 하나라는 뜻은 아니다. 밀도도 실험 열과 다르고 낮은 \(e\)와 마찰계수도 지정한다. (3) 드럼에서 \(\Gamma\)·형상·속도·크기비를 바꿔 **시뮬레이션 내부의** 접촉 수와 형태를 대조한다. (4) MATLAB R2014a로 각 시드의 즉시 접촉을 세고 별도의 한 시드 시뮬레이션을 피복 기준으로 쓴다 [인쇄 p.3–6 §2.2.1–3.1]. 실험 피복률 분포와의 정량 오차 검증, 역추정의 신뢰구간은 없다.

| 이 묶음의 방법 질문 | 원문 문장 · 위치 | 이 논문에서 가능한 답 |
|---|---|---|
| (i) 구·점접촉 DEM의 한계를 직접 말했나? | *“In JKR model, the attractive forces between particles are limited just to the contact zone and are basically assumed to be short range.”* [인쇄 p.2 §2.2.1] | **접착의 범위**에 대한 말이다. Tabor [25]를 들어 크기·탄성률·표면에너지·거칠기에 따른 적용성도 논하나, 젖은 바인더가 요철을 덮는다고 가정한다. 조밀 압밀에서 독립 접촉이 깨지는 밀도, 허용 겹침률, 형상 변형의 상한에 대한 직접 진술은 **말 없음**. JKR는 접촉면을 전제로 하므로 기하학적 무면적 점에 상수 인력을 더한 모델로 바꾸어 쓰지 않는다. |
| (ii) 소성·큰 변형이 왜 어렵고 무엇으로 우회했나? | *“In DEM modelling due to high computation time, it is common to utilize larger particles with lower value of Young’s modulus; however, there should be a basis for this scale up so that the right value of surface energy is coordinated with the particles size and mechanical properties.”* [인쇄 p.3 §2.2.1] | **비용**을 이유로 큰 구·낮은 탄성률을 택했다. *“To do so, the particles size and shear modulus are selected with the aim of having less computation and avoiding large overlaps during the contacts and then the value of the surface energy is determined on this basis.”* [인쇄 p.3 §2.3] 이는 접착 문제의 조대화이지 소성을 대리하려는 연화가 아니다. 형상 소성·가공경화·부피보존 유동이 어려운 이유는 설명하지 않는다. 입자 수와 **물리시간**은 §3-2; 벽시계 시간·연산량·시간 간격 [미확인]. |
| (iii) 2D인가 3D인가? 전이 근거는? | *“Geometry of the drum granulator is designed using AutoCAD 2007 software and exported to the EDEM 2.7.0.”* [인쇄 p.4 §2.4] 구의 반지름 식 (2), 가상구 표면 및 단층 추산 [인쇄 p.3·6], Fig. 5·8·10·11 | 길이·지름·경사가 있는 원통에서 **3D 구**를 추적한다. 정면 스냅숏이 2D 계산인 것은 아니다. 2D 모사와의 대조, 2D → 3D 변환식은 없다. |
| (iv) 압력을 뺄 때를 다뤘나? | *“Therefore, the spheres velocities increase until their overlap becomes zero; however at this stage, the particles do not detach owing to the adhesive force.”* [인쇄 p.3 §2.2.1, Fig. 3] | 접촉 한 쌍의 탄성 회복·인장·분리만 다룬다. Fig. 3은 [26]을 인용한 힘–겹침 설명이다. 압밀체에 가한 하중의 제거, 잔류 압흔, 벌크 되돌아옴, 기공 변화는 없다. |

**장치·시편의 경계**: 금형·롤·펀치·충전 기둥·벽 마찰시험 시편은 쓰지 않았다. 실제 장치 입력은 §3-2의 드럼 치수와 벽 물성까지다. 입·출구의 상세 치수, 스쿱 높이·폭·간격, 공급 위치의 상세 분포, 바인더 농도와 점도, 시간적분기·격자/삼각면 수·병렬 비용이 없으므로 그대로의 재현을 주장하지 않는다.

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.2, 인용 [15]가 붙은 seeded granule SEM, 중심부와 외곽층 | 원하는 구조의 예; 이번 드럼 검증 사진에서 제외 |
| Fig. 2 · `fig_2.png` | p.2, [12]의 배치 Cyclomix 속도–입도비 영역도 | 시드 형성 확률과 개별 시드 피복률 구별 (§3-3) |
| Fig. 3 · `fig_3.png` | p.3, JKR 힘–겹침, 음의 겹침과 분리 일 [26] | 힘비가 아닌 에너지비의 분자 |
| Fig. 4 · `fig_4.png` | p.3, 매달린 구의 \(F_C,mg,R_1,R_2\) | 특성 높이 \(R^*\)를 쓰는 중력 기준 |
| Fig. 5 · `fig_5.png` | p.4, 단순 드럼과 스쿱 내벽의 형상 | 장치 형상을 비교 변수로 기록 |
| Fig. 6 · `fig_6.png` | p.5, 단순 드럼 8·20 s 및 바닥층 확대 | 접촉 중인 노출 시드와 피복 시드의 차이 |
| Fig. 7 · `fig_7.png` | p.5, 단순 드럼 세 속도의 직접 접촉 시계열 | 공급 중 증가와 공급 종료 후 정체 분리 |
| Fig. 8 · `fig_8.png` | p.6, 투입 중 세 속도·세 시각, 입구 쌓임과 축방향 퍼짐 | Fig. 7 순위의 이유; 캡션보다 패널 표지 우선 |
| Fig. 9 · `fig_9.png` | p.6, 장치별 접촉(왼쪽 축)과 운동에너지(오른쪽 축) | 총접촉이 유지돼도 운동이 멎은 상태 식별 |
| Fig. 10 · `fig_10.png` | p.7, 동일 50 rpm·10 s에서 단순/스쿱 및 확대 | 적층·피복의 공간 증거, 간접 층과 직접 층 구별 |
| Fig. 11 · `fig_11.png` | p.7, 단일 시드·4:1의 접촉 수와 피복 모습 | 실용 기준 65와 기하 한계·순간 최대 구별 |
| Fig. 12 · `fig_12.png` | p.7, 두 장치 각 세 속도, 세로축은 접촉 수 | 스쿱 저속은 30 rpm; 과립 수율로 읽지 않음 |
| Fig. 13 · `fig_13.png` | p.7, 장치·속도별 10 s 시드 피복 분포 | 최빈 구간·저피복 시드·고피복 꼬리 분리 |
| Fig. 14 · `fig_14.png` | p.8, 스쿱 50 rpm에서 표면에너지 네 수준 접촉 시계열 | 높은 두 수준의 접촉 수 포화 |
| Fig. 15 · `fig_15.png` | p.8, 분리 → 시드 과립 → 다중 시드 덩어리화의 정면도 | Fig. 14만으로 구분 못 하는 실패 판정 |
| Fig. 16 · `fig_16.png` | p.8, 스쿱 30 rpm에서 크기비별 전체 접촉/배위수 | 공급 종료 뒤 성장 여부, 분모 명시 |
| Fig. 17 · `fig_17.png` | p.8, 크기비와 시간별 개별 시드 피복 분포 | 같은 시각 비교와 같은 입도비 시간 비교 분리 |

## 6. Post-processing ★

1. **접촉 대상을 먼저 정한다.** 시각 \(t\)에 시드 \(i\)와 *직접* 접촉하는 미분 수를 \(n_i(t)\)라 하면 총수는 \(N_{sf}(t)=\sum_i n_i(t)\)다 [카드 표기; 근거 p.5 §3.1]. 둘째 층의 미분은 시각적으로 과립에 속하더라도 \(n_i\)에 넣지 않는다. 한 시드의 여러 접촉이 한 과립 하나와 등가가 아니다.
2. **시드별 분포와 벌크 합계를 구별한다.** 저자가 기술한 피복 대리량은 \(100\,n_i/Z_{\rm cover}\)이고 Fig. 13·17은 이를 구간화한 뒤 시드 수 비율로 그린다. 4:1의 실용 \(Z_{\rm cover}=65\) [인쇄 p.6]. 이는 실제 구면에 투영한 피복 면적을 적분하거나 접촉 패치 면적을 합한 값이 아니다.
3. **이론 분모와 실용 분모를 나눠 저장한다.** Fig. 16은 \(N_{sf}/Z\); §3.4는 이론 배위수 \(88\pm2,\ 291\pm2\)를 비교한다 [인쇄 p.6·8]. 이를 평균 백분율로 읽으려면 시드 수도 나누고 **같은 \(Z\)**를 써야 한다. 8:1의 Fig. 17에 쓴 실용 분모를 한 시드 시험으로 따로 정했는지는 [미확인]. Fig. 16에서 곧바로 Fig. 17의 평균을 복원하면 맞지 않는다(§11).
4. **공급·운동·구조의 시간 표지를 맞춘다.** 공급 구간에 \(N_{sf}\)가 느는 것은 시드와 미분의 수가 함께 늘어나는 효과도 포함한다 [인쇄 p.5]. 공급 종료 전후를 구분하고, 같은 시각의 운동에너지·접촉 변동·정면/확대 그림을 붙여야 입구에 쌓인 상태와 개별 과립을 가를 수 있다.
5. **결과의 지위를 남긴다.** MATLAB R2014a를 썼다는 설명 [인쇄 p.5]은 있으나 코드·접촉 목록·지속시간 필터·하나의 덩어리를 구획하는 알고리즘은 없다. Fig. 15의 구분은 형상 관찰이며, 정량화된 독립 과립 수율·수송계수가 아니다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 위치 · 조건 |
|---|---|
| 접착의 스케일 | [인쇄 p.3 식 (5)–(8), p.4 Table 1] \(W_c/(mgR^*)\); 상수 생략 식 기준 실험 0.316, DEM 0.029–1.351. \(\Gamma\) 등가값 2.1 J/m². |
| 탄성·점착 입력 | [인쇄 p.2–4 §2.2–2.3, Tables 1·2] DEM 입자 \(E=0.24\) GPa, \(\nu=0.2\), \(\rho=800\ \mathrm{kg/m^3}\); JKR와 낮은 \(e=0.2\). 젖은 CaCO₃의 조대화된 구. |
| 접촉망에서 보유한 정보 | [인쇄 p.5–8 Fig. 7·9–17] 시드–미분 즉시 접촉 합계와 시드별 직접 접촉 수 분포. 4:1 실용 피복 기준 65. 힘 사슬의 하중 몫·접촉 전도·입자 파괴는 계산하지 않음. |
| 변형·압밀·탈압 | [인쇄 p.3 Fig. 3, p.4 §3] 단일 JKR 접촉의 탄성 접근·인장 분리와 중력 드럼. 입자의 소성 형상장, 기공–압력 곡선, 벌크 하중 제거 없음. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**비교 기준은 바꾸지 않는다.** 제공된 랩 기준인 순수 SE 300 MPa 기공률 10–13%, LPSCl 진밀도 1.64 g/cm³는 고정이다. 우리 DEM의 18배 연화·\(E_{\rm eff}=1.35\) GPa는 빠진 재배열·입계 미끄럼·미세 파괴를 모은 유효값이며, Heckel \(P_y=138\) MPa와도 정의가 다르다. 우리 MPM 기준 \(E=1.53\) GPa, \(\sigma_y=0.30\) GPa, \(\nu=0.49\)는 소성 형상을 다루는 쪽의 값이다 [우리 값 출처: 제공 지시 B②·E; 논문 값 아님]. 이 논문의 실험 \(E=69.9\) GPa와 DEM \(E=0.24\) GPa [인쇄 p.4 Table 1]의 차이를 우리 연화와 같은 기전으로 읽거나 영률·항복을 서로 환산하지 않는다. **나란히 놓을 압밀 실험값이 없다.**

| 계획의 자리 | 가져올 수 있는 것 | 못 주는 것 · 사용 조건 |
|---|---|---|
| 단계 0 · 흐름 밖: 피복 연산자 | 결과 전에 ‘직접 접촉’, ‘시드별 분모’, ‘시드 수 기준 분포’, ‘여러 시드를 함께 가둔 덩어리’를 구별해 적는다. Fig. 14·15는 총수가 같은 범위여도 판정이 역전되는 실제 예다. | 기공 연산자를 제안한 논문은 아님. |
| 단계 5 (출발 배치만 간접) | Fig. 8·10·15의 바닥 쌓임/개별 피복/다중 시드 덩어리는 **압밀에 넣기 전** 구별할 초기 구조의 예다. | AM 하중 분담·재밍·압밀 후 변화는 추론하지 않는다. |
| 단계 7 · 흐름 밖: 코팅 입자 믹싱 | 직접 접촉 피복 분포와 간접층 영상 병기. 이후 수송 계산을 한다면 둘은 입력 후보이지 수송 결과가 아니다. | 눌린 뒤 접촉면적, 전자·이온 연결성·전도도 없음. |
| 후보 D0 | 구 DEM의 크기·강성을 바꾼 뒤 유효 접착값을 무엇에 대해 정했는지 기록하는 선례. 식 (8)의 \(R^*,E^*,\rho\)와 접촉 쌍까지 명시할 것. | 이 논문의 연화 목적은 계산시간·겹침 관리이지 압밀 실험의 대리 물성이 아님. JKR를 우리 이력 접촉과 동일시하지 않는다. |
| 조건 R2·R3 (접촉 수준만) | 반발·마찰·구름 계수를 벽/입자에 나누고 접촉 분리를 허용한다. 시드별 경계를 보존하므로 \(n_i\)를 셀 수 있다 [인쇄 p.2–5]. | MPM 미끄럼·분리 구현이나 변형하는 SE의 경계 기억을 검증한 것은 아님. |
| 조건 R5 (비교 관행만) | 여러 입력을 지정한 후 **상사로 정한 값** \(\Gamma\) 하나와 **결과에서 고른 수준**을 따로 보고한다. | 한 변수로 실험 기공에 맞춘 모델 검증 아님. |
| 결과 전 대조 항목 | 총접촉 포화, 저피복 시드의 비율, 독립 피복체/다중 시드 응괴의 구분을 미리 정하고 같은 시간·입도비에서 견준다. | 문헌의 특정 피복률·\(Coh\)·rpm에 모델을 맞추지 않는다. |
| **없음 (직접 근거를 주지 않는 자리)** | 단계 1·2·3·4·6; 후보 A′-0·A·A′·B·C·C′·M0; U0·U1·U2·U3·U4·U5·U6; 조건 R1·R4·R6·R7 | 장 수·해상도·MPM/FEM 결합·큰 변형 접촉·벌크 탈압·AM 파괴 없음. 단일 시드 피복 시험은 압축·충돌 단위 시험이 아니다. |

**분업 판정**: 이 논문은 DEM 쪽의 입자 이동·접촉망 **구조**까지 가진다. 접촉망 수송, 퍼콜레이션, Furnas dip, 힘 사슬, 고체 입자 파괴는 없다. 과립의 흩어짐은 고체 파괴가 아니다. MPM 쪽의 입자 소성 형상·부피보존 공극 채움·응력/변형률장, 공통 대조량인 기공·Heckel도 없다. 우리 DEM과 MPM은 각각 실험에만 맞춘다. 둘이 일치하면 교차검증, 어긋나면 모델 한계의 정량이지 한쪽을 다른 쪽에 맞출 이유가 아니다.

## 9. 적용 인사이트

1. **점착 상사의 기록 단위를 ‘재료’가 아니라 ‘접촉 쌍’으로 둔다.** 믹싱 조건표에 \(\Gamma,R^*,E^*,\rho\), 기준 일과 특성 높이를 적는다. 미분 부피만 같아도 미분 지름을 바꾸면 시드–미분 \(Coh\)가 바뀐다(§3-1). 조대화 민감도와 입도비 민감도를 분리할 수 있다.
2. **피복은 시드당, 덩어리화는 집합당 판정한다.** 같은 시간의 \(N_{sf}\), \(n_i/Z_{\rm cover}\) 분포 및 독립 시드/여러 시드가 든 집합의 영상을 함께 남긴다. Fig. 14의 높은 두 곡선 중 어느 것이 실패인지는 Fig. 15를 봐야 알 수 있다.
3. **공급 종료를 기준 사건으로 기록한다.** 시간에 따른 접촉 수뿐 아니라 당시 존재하는 시드 수와 공급 상태를 함께 기록한다. Fig. 7의 빠른 증가와 Fig. 16의 공급 종료 뒤 증가에는 서로 다른 해석이 필요하다.
4. **기하학적 최대와 실용 피복 기준을 분리 검증한다.** 크기비마다 한 시드 포화 시험을 하고, 포화 구간·순간 최대·채택한 \(Z_{\rm cover}\)를 각각 적는다. Fig. 11의 65를 다른 입도비의 실제 면적 피복 기준으로 이식하지 않는다.

## 10. 인용 가능 문장

아래는 원문 영어다(줄바꿈에 따른 낱말 분할만 이음). 주장·조건·해석의 경계를 함께 적었다.

| 용도 | 원문 · 위치 |
|---|---|
| 실험 비교의 계보 | “Since the aforementioned investigations are related to batch processes, it is thus highly desirable to further analyse the mechanisms of formation of seeded granules within the continuous granulators to discover product-process relationship.” [p.2 §1.2] |
| 접촉 법칙의 이름 | “The models used for particles contacts are Hertz-Mindlin [20–22] and JKR [20] by which both the effects of collisions and cohesion are taken into consideration.” [p.2 §2.2] |
| 젖은 결합의 두 성분 | “Bonding forces in wet granulation are due to the both surface tension and viscous forces.” [p.2 §2.2] |
| 대리 모델 | “The surface tension forces are considered by implementing the particles surface energy in the JKR model and to account for viscous dissipation, a low restitution coefficient is selected [14].” [p.2 §2.2] |
| 일의 뜻 | “The work needed to break the contact and detach the spheres is known as the work of cohesion and is shown by the shaded area in Fig. 3.” [p.3 §2.2.1] |
| 높이의 선택 | “To fulfil this, a dimensionless number is suggested which is based on the ratio of work of cohesion over the particles gravitational potential energy with regards to a characteristic height equal to the equivalent radius defined previously.” [p.3 §2.2.1] |
| 실험 대리 재료 | “Calcium Carbonate powder is utilized as the material to be granulated and aqueous Polyethylene Glycol (PEG) 4000 acts as the binder.” [p.3 §2.3] |
| 균일 습윤 가정 | “In this study, it is assumed that the binder has uniformly covered the particles, thus the model is applied for all the particles equally.” [p.4 §2.3] |
| 공급 조건 | “Particles are introduced into the system during the first 8 s and their number remains constant through the rest of the simulation to observe the effect of using a continuous granulation process as well as to see the effect of residence time on granulation quality.” [p.4 §3] |
| 저속의 반례 | “However, this case cannot be considered as granulation and does not show enough evidence of seeded granules.” [p.5 §3.1, 단순 10 rpm] |
| 원인의 지위: 저자 해석 | “This type of motion leads to rapid growth and breakage of the agglomerates which can be deducted from the fluctuations in number of contacts of the particles.” [p.5 §3.1] |
| 구조와 총수 | “At the end of the simulation, scooped granulator does not present a quantitative superiority over the simple granulator in terms of total seed-fine contact numbers; nevertheless, the seeded granules can be observed only in scooped granulators.” [p.5 §3.1] |
| 배위수의 특수 정의 | “Coordination number is the maximum number of fines can be accommodated around a single seed.” [p.5 §3.1] |
| 완전 피복 기준 선택 | “Since the simulation shows that full coverage for the seed is fulfilled by 65 fine particles and it is more realistic data compared to the mathematical one, the percentage of seed coverage will be calculated based on this number.” [p.6 §3.1] |
| 스쿱 속도 효과의 범위 | “On the other hand, scooped granulator gives rather the same number of contacts for all the rotational speeds, especially after the 14th second of granulation process.” [p.6 §3.2] |
| 배치로의 외삽 제한 | “The continuous process seems to have different behaviour from the batch operation since the geometry and speed range differs from those of the batch granulator.” [p.7 §3.2] |
| 높은 점착의 실패 | “Having said that, increasing the surface energy from 3 to 5 J/m², not only has insignificant effect on the number of contacts but also leads to coagulation of the particles and deteriorates the granulation.” [p.8 §3.3] |
| 크기비 대조의 통제량 | “To maintain the conditions of the simulation similar to the previous ones, the same volume of the fine particles is introduced into the granulator which means that the number of fines is increased 8 times equals to 32,000.” [p.8 §3.4] |
| 후반 시드 분포 | “To add to the benefit of using higher size ratios, continuing the granulation for more 10 s has led to achieving a state in which 50% of the seeds have the 30–40 percent coverage.” [p.9 §3.4] |
| 저자 결론의 적용 대상 | “In scooped granulator, particles surface energy and size ratio have high impact on contact number; however, granulator speed is not as influential.” [p.9 §4] |
| 남은 변수 | “The effects of new types of continuous granulators, seed to fine size ratio and feeding ratio, shape of the particles, residence time, particles size distribution, binder properties, and binder concentration are all important.” [p.9 §4] |

## 11. 주의/한계

**원문 내부 불일치 및 재현상 주의**

| 위치 | 대조 | 카드에서의 처리 |
|---|---|---|
| p.4 §3 ↔ p.7 Fig. 12, p.8 Fig. 16 | 방법의 세 회전 속도는 10·50·100 rpm [인쇄]이지만 Fig. 12의 스쿱은 **30**·50·100 rpm, Fig. 16 캡션도 30 rpm [인쇄]. | 전 장치 공통 속도표로 합치지 않는다. 단순–스쿱의 낮은 속도는 같은 속도의 짝이 아니다. |
| p.6 Fig. 8 | 캡션 끝 “(50 rpm)” ↔ 패널 행 **10·50·100 rpm**, 열 **2·4·8 s** [인쇄]. | 단일 50 rpm 시계열로 인용하지 않는다. |
| p.7 §3.2 ↔ Fig. 13 | 단순 100 rpm, 20–30% 구간 본문 **56%** [인쇄] ↔ 막대 약 **58±1–2%** [판독]. 시드 40개 [인쇄 p.6] 기준이면 [카드 산술] \(0.56\times40=22.4\)개, \(23/40=57.5\%\). | 반올림·그림/본문 차이로 병기. 원자료 없이 실제 개수를 정정하지 않는다. |
| p.6 §3.1 ↔ p.7 Fig. 11 | 본문의 완전 피복 65 [인쇄] ↔ 순간 최대 약 70 [판독 §3-5] [메인 세션 대조 2026-11-30]. | 65를 **최대 관측 접촉 수**라고 옮기면 내부 불일치. 실용 포화 기준으로 읽으면 설명된다. |
| p.8–9 Fig. 16 ↔ Fig. 17 | 8:1, 20 s에서 **동일 분모**를 가정하면 맞지 않는다. [카드 산술] Fig. 16의 8.5/40 = 평균 피복 21.25%. Fig. 17의 막대 비율로 각 구간 **하한만** 써도 \(0.05(0)+0.175(10)+0.225(20)+0.50(30)+0.05(40)\simeq23.25\%\) [판독 기반, §3-7]. | 총접촉용 이론 \(Z\)와 시드별 피복용 실용 \(Z\)를 섞지 않는다. 8:1에서 후자의 수치·분포 재구성 절차는 명시되지 않아 두 그림의 정확한 수치 연결은 보류. |
| p.9 §4 ↔ Fig. 13·17 | 결론은 직접 접촉이 시드 표면의 10–50%를 덮는다고 요약하지만 **0–10%** 구간에도 막대가 있다 [인쇄 축·판독 §3-5·3-7]. | 모든 시드의 엄밀한 최솟값이 10%라는 인용은 피한다. |

**한계와 비인과성.** Fig. 11의 별도 고점착 단일 시드 조건과 드럼 내 실제 충돌 조건은 다르다. 시드당 접촉 수는 미분의 각방향 분포를 보존하지 않아 한쪽에만 달라붙을 때도 올라간다. Fig. 9의 변동은 성장·파괴의 **간접** 증거이며, Fig. 10·15의 영상은 정성 대조다. “스쿱이 필요하다”는 시험한 두 형상 내 저자 결론이지 모든 연속 장치의 필요조건은 아니다. p.3 식 (6)에서 (7)로 갈 때 상수를 버리며, p.4의 실험값은 식 (7)을 지칭한다. 원식의 절대 에너지비와 표의 \(Coh\)에 곧바로 같은 임곗값을 붙이면 안 된다.

물성은 조대화·연화됐고 바인더 분포는 균일하게 가정했다. 20 s의 시뮬레이션 물리시간은 CPU 시간이 아니다 [인쇄 p.4]. 반복·오차막대·실험 대 드럼 피복률 오차, 정상 공급/배출의 체류시간 분포는 제시되지 않는다. DEM 결과를 직접 실험값으로, Fig. 1·2의 타 연구 결과를 이 드럼의 검증 결과로 부르지 않는다.

## 12. 참고문헌 — 우리가 더 볼 것

서지는 p.9 목록대로다. 아래 문헌의 결과를 이 논문의 측정 결과로 산입하지 않았다.

- [12] N. Rahmanian, M. Ghadiri, X. Jia, Seeded granulation, Powder Technol. 206 (2011) 53–62. — 배치 영역도 및 실험 기준의 출처.
- [13] N. Rahmanian, M. Ghadiri, Strength and structure of granules produced in continuous granulators, Powder Technol. 233 (2013) 227–233. — 접촉 수가 아닌 실제 과립 구조·강도를 대조할 후보.
- [14] A. Hassanpour, M. Pasha, L. Susana, N. Rahmanian, A.C. Santomaso, M. Ghadiri, Analysis of seeded granulation in high shear granulators by discrete element method, Powder Technol. 238 (2013) 50–55. — 선행 배치 DEM 및 낮은 반발로 점성 소산을 대신한다는 근거.
- [20] K.L. Johnson, K. Kendall, A.D. Roberts, Surface energy and the contact of elastic solids, Proc. Royal Soc. London A: Math. Phys. Eng. Sci. 324 (1971) 301–313. — 원문이 지정한 JKR 접촉.
- [25] D. Tabor, Surface forces and surface interactions, J. Colloid Interface Sci. 58 (1977) 2–13. — 접착 모델의 크기·탄성·거칠기 적용 조건.
- [26] C. Thornton, Z. Ning, A theoretical model for the stick/bounce behaviour of adhesive, elastic-plastic spheres, Powder Technol. 99 (1998) 154–162. — Fig. 3, 분리 일의 출처. **본 논문이 이 탄소성 모델 전체를 썼다는 뜻은 아니다.**
- [34] U.K. Deiters, ‘‘Coordination numbers for rigid spheres of different sizes—estimating the number of next-neighbour interactions in a mixture” by G.H. Eduljee, Fluid Phase Equilib. 12 (1983) 193–197. — 서로 다른 구 지름의 기하학적 배위수 대조.

## 13. [미확인] 목록

- 스쿱 높이·폭·간격·입출구 상세 치수, 벽 실제 재질명, 투입 속도 프로파일·난수 시드·공극 포함 층 충전율. 금형·롤·펀치 치수는 해당 장치를 쓰지 않아 적용 대상 아님.
- 바인더 농도·점도·액교 부피·파단거리·접촉각 입력, 입자별 습윤 분포, 드럼 계산 온도. Table 1의 실험 물성 조건과 구분.
- 8:1의 실용 \(Z_{\rm cover}\), 개별 접촉 검출·시간 필터·MATLAB 코드, 각 입도비·접촉 쌍마다 사용한 \(Coh\) 일람, 크기비 시험의 \(\Gamma\) 재조정 여부.
- 시간 간격, 허용 겹침 기준, 적분기 설정, 벽 요소 수, CPU·병렬·실행시간 및 조대화 전후 속도 향상.
- 평균 접촉 수의 시간 창, 반복·통계 오차, 초록 60%의 명시적 계산식, 드럼 피복률의 독립 실험 검증, 정상상태 배출수율.
- 압밀·탈압·소성·힘 사슬·수송·기공 데이터 및 2D→3D 전이 규칙. 첫 쪽의 호수도 [미확인].

## 🔗 관련 카드

- [`alizadeh2018_dem_adhesion_calibration_segregation_heap`](alizadeh2018_dem_adhesion_calibration_segregation_heap.md) — 후보 꼬리 b02 L266의 ‘응집수 원전’은 p.3 식 (5)–(8)로 확인.
- [`roessler2019_dem_cohesive_aor_cylinder_lift_calibration`](roessler2019_dem_cohesive_aor_cylinder_lift_calibration.md) — 후보 꼬리 b07 L231의 낮은 반발은 맞으나 **SJKR가 아닌 JKR**, 명시적 액체 다리가 아닌 대리 모델. 후보 서지의 제3저자 누락도 대조 필요. 이웃 카드는 수정하지 않음.
- 같은 저자·같은 해 별도 카드와 중복: 정본 papers/에 이 논문 중복 카드 없음(파일 목록 · DOI · ‘Behjani’ 검색 — alizadeh2018 · roessler2019 · lischka2025의 인용만) [메인 세션 대조 2026-11-30].
- [`johnson1971_jkr_surface_energy_contact_elastic_solids`](johnson1971_jkr_surface_energy_contact_elastic_solids.md) — 이 논문 ref [20]: Hertz–Mindlin with JKR의 JKR 원전(p.2) — 식 (5)–(8) 분리 일의 근거 [메인 세션 연결 2026-11-30]
- [`thorntonning1998_adhesive_elastoplastic_contact`](thorntonning1998_adhesive_elastoplastic_contact.md) — 이 논문 ref [26]: Fig. 3 JKR 힘–겹침 도식과 끌어당김(pull-off) 힘·ν 정의의 출처(pp.2–3) [메인 세션 연결 2026-11-30]
- [`lischka2025_dem_eirich_intensive_mixer_dry_mixing`](lischka2025_dem_eirich_intensive_mixer_dry_mixing.md) — 이 논문의 응집수 Coh를 일정하게 두고 조대화 때 JKR 표면에너지를 키운다(그 카드 L490 · γ ∝ R*^{8/5}) — 식 (8) 꼴을 건식 믹서에 쓴 후속 예 [메인 세션 연결 2026-11-30]
- [`haervig2017_jkr_adhesion_rolling_reduced_stiffness_dem`](haervig2017_jkr_adhesion_rolling_reduced_stiffness_dem.md) — 강성을 줄일 때 JKR 접착 보존 규칙 γ^{5/3}/E^{2/3} 불변 — 입경·밀도를 고정하면 식 (8)의 Coh 보존과 같은 꼴 [카드 산술] [메인 세션 연결 2026-11-30]
- [`chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed`](chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md) — 회전 용기 안 점착 입자 혼합의 다른 무차원수(힘의 비 Bond 수 · 회전 속도) — 이 논문의 일(에너지) 비 Coh와 구별할 짝 [메인 세션 연결 2026-11-30]

<!-- 끝 보고
slug behjani2017_dem_seeded_granulation_continuous_drum_cohesion_number · 카드 약 270줄 · 크롭 첨부로 본 17 / 안 본 3 (표는 p.4 본문), 손·재크롭 없음
INDEX_DEM 절 제안: 믹싱·점착 → 습식 시드 피복 / JKR 분리 일 기반 응집수
서지: 후보의 세 저자와 달리 원문 네 저자(Nur Fardina bt Abdul Ghani 포함); 권 28·쪽·DOI 확인, 호 10은 첫 쪽 미확인
핵심: Coh 0.316 → DEM Γ 2.1 J/m²; 스쿱 50 rpm 선호 3.0 J/m²; 4:1 실용 피복 기준 65
카드 문제: b07 L231 SJKR→원문 JKR; 원문 내부 속도·Fig. 8 캡션·Fig. 13 백분율·피복 분모 및 범위는 §11
남은 [미확인]: 8:1 실용 분모, 액교 상세 물성, Δt·계산 비용
못 한 것: 정본 목록·중복·동년 카드 대조, 파일·크롭·INDEX·비교 문서·git 작업 (API)
comparison_vs_ours_DEM: 접촉 일/중력 에너지 상사와 직접 피복 분모를 별도 칸에; 압밀 물성 비교 제외
남의 카드에 넣을 줄: [Behjani et al. 2017](behjani2017_dem_seeded_granulation_continuous_drum_cohesion_number.md) — JKR 분리 일 응집수 원전; 낮은 반발은 점성 소산의 대리
의도 대조: 일부 (응집수·낮은 반발은 채움, SJKR·명시적 액체 다리는 없음)
-->
