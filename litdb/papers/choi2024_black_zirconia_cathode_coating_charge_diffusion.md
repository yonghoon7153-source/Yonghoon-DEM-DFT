<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `choi2024_black_zirconia_cathode_coating_charge_diffusion`
본 카드(꼴) = chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md [E]. 대상 = N-129. 본문 PDF p.1–9 = 인쇄 30667–30675 (인쇄 쪽 = 30666 + PDF 쪽). SI p.1–9는 별도 쪽수. 이하 p.는 본문 PDF 쪽, SI는 명시.
[인쇄] = 본문·SI의 글, 표, 캡션, 그림 안에 명시한 값. [판독] = 첨부 크롭의 가까운 눈금 사이를 눈으로 보간한 근삿값(오차는 판독 폭이지 실험 표준편차가 아님). [카드 산술] = 출처 값으로 계산한 값. [미확인] = 받은 본문+SI에서 해당 정보 확인 안 됨. 정본 카드 접근 여부는 별도로 표기한다.
첨부로 본 크롭 = fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_S1.png, fig_S2.png, fig_S3.png, fig_S4.png, fig_S5.png, fig_S6.png, fig_S7.png. f3 번호 공백 경고와 달리 Fig. 3g,h까지 보인다.
안 본 크롭 = tab_S1.png. Table S1 수치는 SI p.4 표의 PDF 글·쪽 표에서 읽었다(그래프 판독값 아님). 손 크롭·다시 자른 것 없음. 참고문헌 서지는 p.9 글 층 기준이며 그 쪽의 별도 렌더와 재대조하지 못했다. -->
# NMC811에 건식 전단 피복한 black ZrO₂−x — white ZrO₂도 가스와 균열을 줄이지만, 흑색층은 광학 갭이 작고 코팅 내부 Li 이동 장벽이 낮아 액계 Li 반쪽전지에서 분극과 용량 손실까지 줄인다; 황화물 복합양극 압밀의 근거는 아니다 — Yoo Jung Choi et al. (J. Mater. Chem. A, 2024)

> slug `choi2024_black_zirconia_cathode_coating_charge_diffusion` · DOI `10.1039/D4TA05179C` · type `코팅 실험·액계 NMC811∥Li 금속 반쪽전지·ex situ 구조/가스 분석·DFT+U/CI-NEB (DEM 아님)` · PDF `68116c66-129._A_black_zirconia_cathode_coating_layer_enabling_facile_charge_diffusion_and_surface_lattice_stabilization_for_lithium-ion_batteries.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: A black zirconia cathode coating layer enabling facile charge diffusion and surface lattice stabilization for lithium-ion batteries
> **저자 · 소속**: Yoo Jung Choi‡ᵃ, Sungbin Jang‡ᵇ, Hongjun Chang‡ᶜ, Youjin Kimᵃ, Suji Kimᵃ, Ga Yoon Kimᵃ, Juho Leeᵇ, Janghyuk Moon*ᶜ, Jinsoo Kim*ᵇ, Won-Hee Ryu*ᵃ. ᵃ Department of Chemical and Biological Engineering, Sookmyung Women’s University, 100 Cheongpa-ro 47-gil, Yongsan-gu, Seoul 04310, Republic of Korea; ᵇ Ulsan Advanced Energy Technology R&D Center, Korea Institute of Energy Research, 25 Techno Saneop-ro 55 Beon-gil, Nam-gu, Ulsan 44776, Republic of Korea; ᶜ School of Energy Systems Engineering, Chung-Ang University, 84 Heukseok-ro, Dongjak-gu, Seoul, 06974, Republic of Korea. ‡앞 세 명 동등 기여, *교신. *Journal of Materials Chemistry A*, **12**, 30667–30675 (2024), DOI `10.1039/D4TA05179C` [인쇄 p.1].
> **이웃 카드 (링크만)**: [`choi2026_bzox_dry_zro2x_nmc_shell_coating`](choi2026_bzox_dry_zro2x_nmc_shell_coating.md)
> **절대값 전이**: 안 된다 — 전해질은 1 M LiPF₆/EC:DEC + FEC, 상대극은 Li 금속이다 [인쇄 p.3]. 광학 갭은 지르코니아 분말의 값이고, 이동 장벽은 특정 원자 모형의 한 경로 값이다. 어느 것도 눌린 NCM–LPSCl 접촉의 전도도·저항·역학 상수가 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

후속 카드에서 불러온 **BZOx 0.50/2.25 eV는 표면/벌크에 각각 배정한 Tauc 절편 두 개**이고, **BZOx 0.8 / WZO 1.4 eV는 같은 논문의 별도 CI-NEB 계산에서 나온 Li 이동 장벽**이다. 두 쌍의 출처와 물리량을 구분하는 것이 이 카드를 두는 이유다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 흑색층의 작은 갭은 어디서 왔나? | black ZrO₂−x(BZOx) 표면 0.50, 벌크 2.25 eV; white ZrO₂(WZO) 4.87 eV. 그림은 광학 외삽, 표면/벌크 배정은 본문. 그 문장에는 다시 ref. 15가 붙는다. | [인쇄] SI p.2 Fig. S1b; p.4 §3.1 |
| Li가 어디를 넘어가는 장벽인가? | 지르코니아 **코팅 재료 안**의 안정 자리 1 → 안장점 2 → 안정 자리 3. BZOx에서 안장점이 O 결함 자리에 놓인다. BZOx 0.8 / WZO 1.4 eV. NMC 벌크 확산이나 전해질에서 NMC로 건너가는 계면 장벽이 아니다. | [인쇄] p.3 §2.4, p.5 Fig. 3g,h, p.6 §3.3 |
| 피복 효과와 코팅 물성 효과를 어떻게 가르나? | 동일 장치·투입비로 bare/WZO/BZOx 비교. WZO와 BZOx 모두 가스가 크게 줄지만 방전 평균 IR drop은 WZO가 BZOx의 4.03배. 4.3 V, 100회 유지율은 각각 bare 65.6%, WZO 45.2%, BZOx 87.5%. | [인쇄] p.2 §2.1, pp.4–6 Fig. 2b·Fig. 3d–f, p.7 Fig. 5 |
| a–l의 가압·탈압 자료인가? | 아니다. 기계적 조작은 분말 표면을 피복하는 전단이다. 구조 단면은 **전기화학 사이클 전후**이고, DEMS는 방출 가스를 재는 질량분석이다. | [인쇄] pp.2–3 §§2.1–2.3, pp.6–7 §§3.4–3.5 |

⛔ **건식인 것은 NMC 입자를 코팅하는 공정이다.** 전극은 NMP 슬러리로 만들었고 전지는 액계다. 단면의 약 5 nm도 BZOx 코팅 두께가 아니라 사이클 뒤의 **rock-salt 변질층**이다 [인쇄 p.3 §2.3, p.6 Fig. 4f].

## 0-1. ★ 고른 의도 대조

후보 N-129의 ‘왜’ = “코팅 활물질 — 이 카드의 BZOx 밴드갭 0.5–2.25 eV 와 Li 이동장벽 BZOx 0.8 / WZO 1.4 eV 가 전부 이 선행논문의 소환값 (재계산 안 함) · a–l 에는 쓸 곳 없음 (근거 약함)”. 대조 대상은 [F]가 전한 후속 카드 L15·L37·L101·L171의 요지다. 줄 전문을 직접 읽은 것으로 간주하지 않는다. → 메인 세션: 네 줄 전문을 정본에서 읽었다 — L15 = 후속 본문 ref 23 (*JMCA* 2024, 12, 30667 · DOI `10.1039/D4TA05179C` · 같은 제1저자 · 후속 논문은 ‘그 ASSB 확장판’) · L37 = ‘BZOx 밴드갭 0.5–2.25 eV (선행논문 인용값)’ · L101 · L171 = ‘Li 이동장벽 BZOx 0.8 / WZO 1.4 eV 는 선행논문 (ref 23) 소환값 · 이 논문에서 계산한 게 아님’ [메인 세션 대조 2026-11-30].

| 의도의 문장 | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| “코팅 활물질” | **채움** | LiNi₀.₈Mn₀.₁Co₀.₁O₂ 이차입자에 코팅재:NMC = 1:99 질량비로 건식 전단. 양쪽 코팅군은 같은 공정. Zr 단면 신호는 입자 바깥쪽에 집중한다 [인쇄 pp.2–4, Fig. 1]. |
| “BZOx 밴드갭 0.5–2.25 eV” | **수치 채움 · 범위라는 읽기는 제한** | SI p.2 Fig. S1b의 BZOx 두 외삽선은 0.50 및 2.25 eV, WZO는 4.87 eV [인쇄]. p.4에 “0.5 eV at the surface and 2.25 eV in the bulk”라고 적었다. 시편 간 최소–최대도, DFT 밴드갭도 아니다. 측정 온도·압력 [미확인]. |
| “Li 이동장벽 BZOx 0.8 / WZO 1.4 eV” | **채움** | [인쇄 p.6; 곡선·경로 p.5 Fig. 3g,h]. VASP/PAW/PBE+U, 고정 셀·부피 CI-NEB. 결정 WZO(Zr₁₈O₃₆)와 비정질 산소 결핍 BZOx(Zr₁₈O₂₄)를 비교. 결함 부근 안장점 Li–O 1.89 Å, WZO 쪽 1.81 Å [인쇄 pp.3, 6]. 함수·셀·경로 상세는 §4. |
| “전부 이 선행논문의 소환값 (재계산 안 함)” | **2024년 출처 채움 · 후속 작업의 독립 확인은 일부** | [F]의 두 숫자쌍은 모두 2024년 본문·그림에 있다. 2024년 논문은 **장벽을 계산**했고, 광학값은 Fig. S1b를 싣고 ref. 15도 인용했다. ‘재계산 안 함’의 주어는 [F]의 **후속 논문**이다. 후속 카드가 같은 U/J·셀·경로까지 명시했는지, 광학 데이터를 2024년에 새로 얻었는지는 이 대조만으로 단정하지 않는다. → 메인 세션: 후속 카드 §4 = 같은 U/J (Ni 6.2/0 · Zr 5/1 eV) · 코팅 모형 WZO 36 Zr + 72 O (P4₂/nmc) · BZOx 36 Zr + 48 O = 이 논문 Zr₁₈O₃₆ · Zr₁₈O₂₄ 의 두 배 셀 · 같은 조성 [카드 산술] — 그 셀은 계면 pDOS · 결합 길이용이고 NEB 는 ‘n/a · 소환값’ (그 카드 L101) 이라 장벽 경로는 다시 계산되지 않았다; 광학값은 L37 ‘선행논문 인용값’ [메인 세션 대조 2026-11-30]. |
| “a–l 에는 쓸 곳 없음” | **채움 (a–l 직접 근거 없음)** | 가압·탈압 압력, 가압 중/후 밀도, 진밀도 기준, 소성·접촉 모델이 없다. 주는 것은 흐름 밖의 코팅 공정·코팅 수송 물성·액계 대조군뿐이다. |

## 1. 한 줄 요약

백색층도 NMC 표면을 보호한다. 그러나 같은 공정의 흑색층만이 **가스 감소와 작은 분극을 동시에** 보인다. 저자들은 이를 산소 결핍층의 전하 수송 및 계면 Zr–O 결합으로 설명한다. 실험은 전극 전체의 분극과 가스량을, 계산은 모형 코팅의 국소 경로와 전자 상태를 본 것이므로 둘은 서로 다른 증거다 [인쇄 pp.4–8, Fig. 2–5, Fig. S1·S5–S7].

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Yoo Jung Choi, Sungbin Jang, Hongjun Chang, Youjin Kim, Suji Kim, Ga Yoon Kim, **Juho Lee**, Janghyuk Moon, Jinsoo Kim, Won-Hee Ryu | *J. Mater. Chem. A*, 2024, **12**, 30667–30675. 접수 2024-07-25, 승인·출판 2024-10-10 [인쇄 p.1] | `10.1039/D4TA05179C` | 실험 = 다결정 NMC811 / WZO / BZOx; 계산 기판 = LiNiO₂(104) [인쇄 pp.1–3] | 소재 합성·기계화학 전단 피복·액계 반쪽전지 비교·DFT/CI-NEB. 압밀 계산 없음. |

- SI: `f41ce5ec-129._Sup_A_black_zirconia_cathode_coating_layer_enabling_facile_charge_diffusion_and_surface_lattice_stabilization_for_lithium-ion_batteries.pdf`. SI 표지에는 Juho Lee가 없으나 서지는 **본문 p.1 저자란**을 따른다.
- 아래 실험 수치의 세 시료 순서는 **bare / WZO 피복 / BZOx 피복**이다. Fig. S1은 예외로 **코팅재 분말 자체**, 원자 계산에서 LNO는 **LiNiO₂ 모형**이다.

## 3. 핵심 수치

### 3-1. 코팅이 어디에 있고 무엇이 다른가

| 관측 | 값과 위치 | 이 값으로 알 수 있는 범위 |
|---|---|---|
| 표면 SEM·EDS | bare에서는 일차 입자 윤곽이 선명하고 두 코팅군에서는 더 매끈하다. 두 표면 모두 O·Zr 맵이 나오며, BZOx 단면 선분석에서는 Zr가 가장자리에 집중 [인쇄 pp.3–4; p.2 Fig. 1b–f,i]. | 표면 피복을 지지한다. 피복 면적률, 연속막의 두께 분포, 접착력은 주지 않는다. |
| Zr 3d XPS | 두 코팅 모두 Zr⁴⁺ 3d₃/₂ 184.26, 3d₅/₂ 181.94 eV; BZOx에 저결합에너지 어깨 180.85 eV [인쇄 p.4, Fig. 1g,h]. | 저자는 어깨를 산소 결함과 관련된 환원 Zr 종으로 배정. 이 피크 위치로 실험 코팅의 조성 x를 정량하지 않았다. |
| 분말 ESR·Tauc | 흑색만 뚜렷한 ESR 신호. 흑색 갭 **0.50·2.25 eV**, 백색 **4.87 eV** [인쇄 SI p.2 Fig. S1, p.4]. | 결함과 광흡수 차이를 지지한다. 광학 절편에서 전자 전도도(S/cm)를 바로 얻지 못한다. |
| O 1s XPS | 코팅 후 Li₂CO₃ 성분 531.5 eV가 줄고 533.2 eV 어깨가 나타난다. 후자는 BZOx에서 더 크다 [인쇄 p.4, SI p.3 Fig. S2]. | 각각 공기 노출 억제 및 결함 자리에 흡착된 산소종으로 해석. 사이클 뒤 CEI 조성을 직접 측정한 결과와 구분한다. |

### 3-2. 액계 반쪽전지 성능 — 전압 창과 사이클 수를 고정한 비교

| 조건·관측량 | bare | WZO | BZOx | 출처 |
|---|---:|---:|---:|---|
| 3.0–4.3 V, 0.1C, 첫 방전 (mAh/g) | 198.37 | 201.74 | 195.54 | [인쇄 p.4 §3.2, Fig. 2a] |
| 같은 조건, 50회 유지율 | 86% | 73% | 92% | [인쇄 p.4; bare 50회 용량 170.84 mAh/g] |
| 같은 조건, 100회 유지율 | 65.6% | 45.2% | 87.5% | [인쇄 p.4, Fig. 2b] |
| 3.0–4.5 V, 0.1C, 50회 유지율 | 78.6% | 75.9% | 90.4% | [인쇄 p.4, Fig. 2c] |
| 같은 조건, 100회 유지율 | 57.9% | 약 58% | 71.3% | bare·BZOx [인쇄 pp.4–5]; WZO [카드 산술] Fig. 2d에서 약 128/222 × 100 ≈ 58%, 판독 폭 약 ±3%p. WZO의 정확한 % [미확인] |
| 3.0–4.5 V, 1C, 120회 방전 (mAh/g) | 50.49 | 62.84 | 120.49 | [인쇄 p.5, Fig. 2e]. 여러 C율을 차례로 올린 시험이 아니라 1C 반복 시험 |
| 새 전극 GITT 방전 용량 (mAh/g) | 181.86 | 174.67 | 199.76 | [인쇄 p.5, Fig. 3d]; 0.2C 10 min, 휴지 30 min [인쇄 p.3] |

흑색층의 이점은 처음부터 용량이 가장 크다는 것이 아니다. **4.3 V 첫 방전은 BZOx가 가장 작지만, 100회 유지율은 가장 높다.** 반대로 WZO는 균열과 가스를 줄이면서도 이 전압 창의 유지율은 bare보다 낮다. 물리적 차폐만으로 세 시료의 성능 순위를 설명할 수 없다 [인쇄 pp.4–7].

### 3-3. 수송 — 관측된 분극과 계산된 장벽

- Fig. 3a–c: dQ/dV의 H2↔H3 부근 피크는 bare·WZO에서 충전 시 높은 전압, 방전 시 낮은 전압 쪽으로 벌어진다. BZOx에서는 두 전압 창 모두 곡선 중첩이 더 잘 유지된다. 저자는 가역성 차이로 해석한다 [인쇄 p.5].
- Fig. 3d–f: **WZO/BZOx 방전 평균 IR drop = 4.03배**, 평균 과전압 = **2.9배** [인쇄 pp.5–6]. 저자 해석의 전제는 세 전극의 두께와 전해질 저항이 거의 같다는 것이다. 개별 코팅막의 면적비저항 또는 Li 확산계수 수치는 아니다.
- Fig. 3g,h: **WZO 1.4 eV → BZOx 0.8 eV** [인쇄 p.6]. 차 = 1.4 − 0.8 = **0.6 eV** [카드 산술]. 안장점 부근에 대해 저자가 비교한 Li–O 거리는 WZO 1.81 Å, BZOx 1.89 Å [인쇄 p.6]. 결정성·산소수·국소 배위가 동시에 다른 모형이므로 차이 전부를 ‘산소 빈자리 하나의 효과’로 분해할 수 없다.

### 3-4. 구조와 균열 — 회절, 점유율, 국소 단면은 서로 다른 관측량

| 관측량 | bare / WZO / BZOx | 해석의 한계 |
|---|---|---|
| 20회 뒤 I(003)/I(104) | **0.88 / 0.95 / 1.98** [인쇄 p.6, Fig. 4a–c]; 저자가 쓴 혼입 지표 경계 1.2 [인쇄 p.6] | 흑색층에서 층상 회절 특성이 더 잘 남는다. 피크비가 자리를 바꾼 Ni의 분율 자체는 아니다. |
| 4.5 V 상한, 20회 뒤 격자 | a = 2.86792 / 2.86066 / 2.86652 Å; c = 14.22399 / 14.17171 / 14.18529 Å; V = 101.31 / 100.43 / 100.94 Å³ [인쇄 SI p.4 Table S1] | 충방전 뒤 회수 전극. 가압 중 입자 부피·전극 기공률과 무관. |
| 같은 Rietveld 정련 | Rₚ = 14.3 / 9.04 / 8.96%, Rwp = 19.0 / 14.1 / 11.7%. Li층 위치의 Ni2 **Occ = 0.03125 / 0.11361 / 0.03075**, TM층 Li2 Occ = 0.01325 / 0.09561 / 0.01275 [인쇄 SI p.4 Table S1] | Ni2는 표의 **자리 이름**이다. 점유율 기준으로는 WZO가 가장 불리하고 bare와 BZOx는 가깝다. 피크비의 세 시료 순위와 동일시하지 않는다. |
| 표면 rock-salt층·입계 균열 | Fig. 4d,f의 국소 변질층 **bare 약 10.9 nm, BZOx 약 5 nm** [인쇄 그림 안 글자, p.6]. FFT: 바깥 Fm3̅m, 안쪽 R3̅m. bare 단면에는 갈라진 입계와 입자 분절, 양 코팅군에는 상대적으로 적은 큰 균열 [p.6 Fig. 4e,g–k; SI pp.5–6 Fig. S3·S4]. | BZOx에서도 변질층이 남는다. 제시 단면이 분포의 평균·극단 중 어디인지는 [미확인]. 압축 중 파괴나 파괴 강도의 측정이 아니다. |

### 3-5. 가스, OER, 계면 산소의 전하

| 관측·계산 | WZO / BZOx (별도 표기 없으면 이 순서) | 위치와 조건 |
|---|---|---|
| bare 대비 검출 가스량 감소 | O₂ **89.8 / 91.6%**, CO₂ **89.9 / 89.4%**, CO **92.6 / 92.8%** | [인쇄 p.7 §3.5, Fig. 5a,b; SI p.7 Fig. S5]. 본문 방법상 첫 4.5 V 충전–3.0 V 방전 뒤 모아 측정. 두 층 모두 감소; CO₂는 WZO 쪽 감소율이 약간 더 크다. |
| 알칼리 전해액 OER 과전압 | bare **514**, WZO **550**, BZOx **556 mV** at 4 mA (본문 표기) | [인쇄 p.7 §3.5, Fig. 5c; inset 표기 문제 §11]. 높은 과전압은 이 시험에서 낮은 OER 활성을 뜻한다. LIB 셀 안에서의 O₂ 발생 전압은 아니다. |
| 계면 O Bader 순전하 | 비교 기준 −1.05e, 피복 뒤 **−1.15 / −1.21e**; 기준 대비 변화 **−0.10 / −0.16e** | [인쇄 p.8, SI p.9 Fig. S7c–e]. LNO(104) 모형. 산화수의 정수 변화와 구별. |
| Zr Bader 순전하·국소 결합 | 피복 모형 Zr **+2.71 / +2.23e**. BZOx의 bulk 기준은 +1.95e. BZOx 계면의 평균 Zr–O 거리가 WZO보다 약 **0.7 Å** 짧다고 본문에 서술 | [인쇄 p.8, SI p.9 Fig. S7e]. 거리 차는 **본문 서술**이고 S7e 표의 열은 전하뿐이다. |

**관측과 인과:** 두 피복군의 가스 감소는 크고 서로 가깝다. BZOx에 특유한 설명은 LNO 모형에서 Zr의 페르미 준위 근처 상태, 더 낮은 에너지에 분포하는 계면 O 상태, 더 음의 계면 O 전하를 **함께** 보고 낸 해석이다 [인쇄 pp.7–8, Fig. 5d,e, Fig. S6·S7]. DEMS만으로 기체 산소의 기원별 분율이나 Zr–O 결합의 기여율을 정하지 않았다.

## 4. ★ 방법

### 4-1. 분말에서 전지까지

1. **코팅 분말 제조** [인쇄 p.2 §2.1]. PVP 0.6 g·ethanol 27 g 용액에 zirconium acetate solution 12 g·산(원문 “acetate acid”) 5 g, 350 rpm으로 overnight 교반. 공기 중 box furnace 350 °C 1 h 소성, 5% H₂/Ar 중 600 °C 4 h 열처리. WZO는 Sigma-Aldrich 99% 구매품. “Black ZrO₂−x was prepared by a previously reported method.”(p.2, ref. 15). 두 분말은 같은 출발 분말에서 산소량만 달리한 일변수 쌍이 아니다.
2. **NMC811 건식 피복** [인쇄 p.2 §2.1, Fig. 1a; p.3 §3.1]. Hosokawa Micron **Nob-Mini**, 원통 용기·로터, 용기벽–날 간극 **1 mm**, 코팅재:NMC **1:99**(질량), **2000 rpm 10 min → 4000 rpm 30 min**. 원심력으로 분말이 벽 쪽에 모이고 입자–입자·입자–벽 전단을 받는다. “Dry powders of bare NMC and black ZrO₂−x were poured into a chamber.” “During rotation, centrifugal force caused the particles to stick to the wall.”(p.3). [카드 산술] 명목 코팅재 투입분율 1/(1+99) = 1 wt%; 회수 입자별 코팅 질량이나 피복률은 아님.
3. **전극 제조** [인쇄 p.3 §2.3]. 활물질:Super-P:PVDF **85:8:7** 건조 고형분 질량비, 용매 NMP, THINKY AR-100 planetary centrifugal mixer. Al 집전체에 doctor blade 도포, 진공 **110 °C 12 h**, 지름 **14 mm** 펀칭. “The mixed slurries were laminated onto an Al current collector using a doctor blade.”(p.3). 전극을 건식 피복기의 출구에서 곧바로 압축한 것이 아니다.
4. **셀과 전류 조건** [인쇄 p.3 §2.3, p.4 Fig. 2 캡션]. Ar glove box 조립 coin cell, Li metal 상대극, Celgard 2500, **1 M LiPF₆ in EC/DEC (1:1 vol., 5 wt% FEC)**. WBCS3000, 0.1C, **3.0–4.3 / 3.0–4.5 V vs. Li/Li⁺**; Fig. 2e는 3.0–4.5 V, 1C. 저자 C율 기준 용량 250 mAh/g. 시험 온도·양극 로딩·면적용량 [미확인]. “Celgard 2500 sheets were used as the separator.”(p.3).
5. **전하 이동 측정** [인쇄 pp.3, 5–6]. Bio-Logic VSP로 GITT, 3.0–4.5 V, 0.2C 펄스 10 min + 휴지 30 min. 방전 펄스별 순간 전압 강하와 펄스 시 전압–완화 후 평형전압 차를 따로 집계. dQ/dV는 초기 50회 곡선을 전압 창별로 겹침. 독립적인 막의 전도도 실험은 아니다.
6. **기체·산소 활성** [인쇄 p.3 §2.3, p.7 §3.5]. DEMS는 CA-4-IWOS 시험 셀·glass fiber 분리막·HIDEN HPR-20 R&D. 충방전 때 밸브를 닫아 가스를 모으고, 라인 30 min 진공 후 Ar **10 cm³/min**로 운반. “During galvanostatic charge and discharge, the valve of the DEMS test cell was closed to collect the gas released during cycling.”(p.3). OER은 별도 3전극, 활물질을 얹은 glassy carbon 작업극, Pt coil 및 Hg/HgO(1 M NaOH), **0.1 M KOH**, **2000 rpm**, **10 mV/s** 선형 주사. 전극 역할의 원문 어순과 측정 시점 표기 차이는 §11.
7. **시편 구조 분석** [인쇄 pp.2–3 §2.2]. SEM JSM-7600F + EDS mapping/line; XPS K-Alpha; XRD D8 Advance(TRIO/TWIN), Cu Kα, λ = 1.54 Å. 전극 안 입자를 Helios NanoLab 450으로 Ga 이온 FIB 절삭(원문 initial 5 kV, last 2 kV), JEM-2100F TEM–EDS **200 kV**. 시편 단면의 FFT로 국소 층상/rock-salt 구조를 구분. 코팅기 용기 지름·벽 재질·충전 높이와 압밀 금형/롤 치수는 제시하지 않았다.

### 4-2. 계산 셀과 경로 — 후속 카드가 소환한 0.8/1.4 eV의 조건

| 항목 | 2024년 논문에서 확인되는 조건 |
|---|---|
| 전자 구조 | VASP, PAW, GGA-PBE, 평면파 cutoff **520 eV**, Monkhorst–Pack **3×3×3**. Ni U/J = **6.2/0 eV**, Zr U/J = **5/1 eV**; 힘 **0.001 eV/Å 미만**까지 원자 이완. spin-up/down pDOS는 **9×9×9** [인쇄 p.3 §2.4]. pDOS용 조밀망을 NEB 전용 망으로 인용하지 않는다. (Ni 6.2 = MP 기본값 · 인쇄된 출처 예: `moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo` Table I · II · 2026-12-21) |
| 계면 | 실험의 Mn·Co까지 넣은 NMC811이 아니라 LNO: Li **20**, Ni **20**, O **40**, 서로 마주보는 **(104)** 표면 사이 **10 Å** [인쇄 p.3; Fig. 5d,e, Fig. S6a]. “White ZrO₂ and black ZrO₂−x coating layers were formed on the truncated (104) surface of LiNiO₂ as a model system.”(p.7). 10 Å는 실측 막 두께가 아니다. |
| 코팅재 | WZO 결정 **P4₂/nmc**, Zr **18**·O **36**; BZOx 비정질, Zr **18**·O **24** [인쇄 p.3]. [카드 산술] BZOx 모형 O/Zr = 24/18 = 4/3, 명목 x = 2 − 4/3 = 2/3. 비교 셀 기준 산소수 차 (36−24)/36 = 1/3. 합성 분말의 결함 분율 측정값이 아니다. |
| Li 장벽 | climbing-image NEB, **셀 매개변수·부피 고정** [인쇄 p.3]. Fig. 3g의 side/top 도식에서 1·3은 Zr–O 배위 다면체 사이 안정 자리, 2는 안장점; BZOx에서는 O 결함 자리가 경로 중간에 위치 [인쇄 p.5 캡션, p.6 본문]. Fig. 3h의 가로축은 **정규화 반응좌표**, 세로축 eV. 실제 홉 길이·방향별 장벽 분포는 주지 않는다. |
| 산소 안정화 계산 | 격자 O(3 Li + 3 Ni), 피복 계면 O(2 Li + 2 Ni + 1 Zr)의 pDOS를 분리. Henkelman et al. 알고리즘의 Bader net charge로 전하 재분포 비교 [인쇄 pp.3, 7–8, Fig. 5d,e·S6·S7]. 기체 분자 생성 장벽을 직접 구한 계산은 아니다. |
| 맞춤·검증·비용 | 실험과 대조해 WZO 결정 구조를 선택했다고 적었다. 전극 성능에 장벽을 맞춘 절차는 없다. 계산 장벽의 **순서**가 GITT 분극의 순서와 부합한다는 비교다. NEB image 수·비정질 구조 샘플 수·계산 시간·병렬 자원 [미확인]. |

### 4-3. 이 묶음의 네 질문

| 질문 | 원문에 있는 방법·문장과 판정 |
|---|---|
| (i) 단단한 구·점접촉 DEM의 한계를 직접 말했나? | **없음.** “Coated material analysis of the Ni-rich cathode of the Li-ion battery was performed based on DFT using the Vienna Ab Initio Simulation Package (VASP).”(p.3 §2.4). 코팅 장치의 전단을 입자 접촉법으로 풀지 않았다. 인용할 DEM 한계 문장이 없다. |
| (ii) 큰 소성변형의 어려움·우회·비용은? | **없음.** “Full geometry optimization was performed by achieving atomic relaxation until the forces for every atom were below 0.001 eV Å⁻¹.”(p.3). 원자 이완은 분말 입자의 체적보존 소성 유동이 아니다. 접촉 법칙, 연화·항복 맞춤, 입상 계산 비용 모두 없다. |
| (iii) 2D/3D와 전이는? | 실제 입자의 **2D 절단면** 관찰과 **3차원 원자 셀** 계산을 별도로 했다. “The partial density of states (pDOS) of the coated Ni-rich cathode was calculated using a 9 × 9 × 9 k-point mesh that sampled the Brillouin zone, including spin-up and spin-down states.”(p.3). 2D 단면을 3D 입자 기공·균열 통계로 전환한 적도, 그 전이를 검증한 적도 없다. |
| (iv) 탈압을 다뤘나? | **없음.** “The XRD patterns of NMC, NMC@white ZrO₂, and NMC@black ZrO₂−x electrodes before and after 20 cycles are presented in Fig. 4a–c, which show structural degradation after cycling.”(p.6). 여기서 전후는 **충방전** 전후이고, GITT의 relaxation도 **전압 완화**다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.2. 전단 장치·피복 도식; bare/WZO/BZOx 표면 SEM; O/Zr 맵, Zr 3d, 단면 EDS | 입자 표면에 Zr가 있다는 관측과 균일 막 두께라는 추정을 분리 |
| Fig. 2 · `fig_2.png` | p.4. 두 전압 창의 0.1C 프로파일·100회 수명, 4.5 V의 1C 수명 | WZO 차폐의 이점과 분극 비용을 같은 코팅량에서 비교 |
| Fig. 3 · `fig_3.png` | p.5. dQ/dV, GITT, IR drop·과전압, Li 경로 side/top 및 NEB 곡선 | ★ 0.8/1.4 eV의 직접 그림과 전극 분극의 별도 실험 근거 |
| Fig. 4 · `fig_4.png` | p.6. 20회 전후 XRD, HR-TEM/FFT, FIB 단면 | 코팅 두께와 변질층 두께를 혼동하지 않는 근거 |
| Fig. 5 · `fig_5.png` | p.7. O₂·CO₂ DEMS, 알칼리 OER, 피복 LNO 계면 구조와 O pDOS | 가스 감소 관측·산소 결합 해석의 증거를 분리 |
| Fig. S1 · `fig_S1.png` | SI p.2. WZO/BZOx 분말 ESR·Tauc | ★ 두 BZOx 갭 절편 및 WZO 비교값의 직접 그림 |
| Fig. S2 · `fig_S2.png` | SI p.3. O 1s의 Li₂CO₃, TM–O 및 흡착 산소 성분 | 공기 노출 차폐와 결함 관련 신호 구분 |
| Fig. S3 · `fig_S3.png` | SI p.5. 세 시료 20회 전후 FIB–SEM 단면 | WZO도 큰 균열을 줄인다는 대조군 |
| Fig. S4 · `fig_S4.png` | SI p.6. 세 시료 20회 전후 FIB–TEM 단면 | 입계 분리 관찰, 균열 부피율 정량은 아님 |
| Fig. S5 · `fig_S5.png` | SI p.7. O₂·CO₂에 CO까지 포함한 시간–분압 곡선 | 피크 높이와 저자 보고 방출량 감소율 구별 |
| Fig. S6 · `fig_S6.png` | SI p.8. 무피복 LNO(104)의 격자/표면 O pDOS | 계면 해석의 무피복 기준 |
| Fig. S7 · `fig_S7.png` | SI p.9. Zr pDOS, 계면 원자 배위, Bader 표 | Zr와 O의 전하 및 기준 상태를 명시해 인용 |

## 6. Post-processing ★

**판독 원칙.** 아래 [판독]은 첨부 그림의 인접 눈금 사이를 보간했다. 겹친 곡선은 구간으로 쓰고, y축이 임의 단위이고 눈금 숫자가 없으면 높이를 정량화하지 않는다. §3의 인쇄 종점·배율이 있으면 그것을 우선한다. 그림에서 같은 피크 높이를 읽었다고 해서 별도 시편 반복 측정이 되지는 않는다.

### 6-1. 피복·결함: Fig. 1, Fig. S1, Fig. S2

- **Fig. 1b–f** [인쇄 p.2 그림]: 표면 SEM 주 패널 척도 1 µm, 맵 척도 2.5 µm. bare의 요철을 양 코팅군이 덮고 Zr가 입자 면에 분포한다. **Fig. 1g,h**의 가로축은 왼쪽이 높은 결합에너지(2 eV 눈금). 두 Zr⁴⁺ 피크와 BZOx의 저에너지 어깨는 §3-1의 인쇄 위치를 쓴다. 세로축 절대 세기가 없어 어깨 높이를 Zr 환원 분율로 쓰지 않는다.
- **Fig. 1i** [판독 p.2]: 0–0.4 µm 선분석(표시 0.0·0.2·0.4 µm, 20 at% 눈금). 가장자리 첫 약 0.05±0.02 µm에 Zr의 뾰족한 신호(높은 점 약 40–55 at%, 판독 폭 약 ±10 at%); 약 0.1 µm 안쪽부터 Zr는 바닥 근방. 0.2–0.4 µm 구간 O 약 70–75, Ni 약 20, Co·Mn 각 수 at%(±5 at%). 가장자리 신호 폭에는 측정의 공간분해능이 들어가므로 막 두께로 채택하지 않는다.
- **Fig. S1a** [판독 SI p.2]: 500 G 큰 눈금에서 BZOx의 양의 극값 약 3360 G, 음의 극값 약 3380 G(각 ±20 G); 저자장 2000–3000 G 및 3500–4500 G 쪽에서 공통 바닥선에 가깝다. WZO 곡선은 이 해상도에서 거의 평탄하다. 미분형 ESR 신호 높이에 숫자 눈금이 없어 스핀 밀도는 산출하지 않는다.
- **Fig. S1b** [인쇄 SI p.2]: 세로축 \((\alpha h\nu)^2\)에 해당하는 Tauc 표시, 직선의 x절편 BZOx **0.50·2.25**, WZO **4.87 eV**. [판독, 1 eV 눈금] 적색 실선 자체는 약 1.5±0.1 eV부터 보이며 4–5 eV에서 올라가고 약 5.4–5.6 eV 부근의 높은 신호 뒤 떨어진다(굴곡 위치 ±0.15 eV). WZO 실선은 약 4.8 eV까지 낮다가 5 eV 부근에서 올라가고 약 5.5±0.15 eV에서 국소 최대. **0.50 eV는 빨간 실선의 시작점이 아니라 외삽선의 절편**이다.
- **Fig. S2a–c** [인쇄 p.4; 판독 SI p.3, 가로 2 eV 눈금]: 세 시료 모두 Li₂CO₃ 중심은 531.5 eV [인쇄], TM–O 성분은 약 529.0±0.3 eV [판독]. bare는 탄산염 꼭짓점이 가장 높고 고에너지 녹색 성분은 분리 표시되지 않는다. WZO에는 533.2 eV 어깨, BZOx에는 같은 쪽 더 큰 어깨 [인쇄 p.4]. 세 패널의 면적을 정규화할 수 있는 숫자 눈금은 없다.

### 6-2. 전지 성능: Fig. 2a–e

아래 그림 판독의 용량 단위는 mAh/g. 삼각형은 쿨롱 효율(오른쪽 축), 원은 용량(왼쪽 축)이다.

| 패널 | 곡선별 특징과 판독 폭 |
|---|---|
| Fig. 2a, 4.3 V | [인쇄 p.4] 첫 방전 종점 세 값과 50회 유지율은 §3-2. [판독, 가로 30 mAh/g·세로 0.3 V 눈금] 첫 충전 상한 종점은 세 곡선 모두 약 220±6. 50회 충전 상한 종점은 bare 약 173, WZO 약 149, BZOx 약 181(각 ±5). 방전 말단은 3.0 V로 굽으며 50회 곡선의 좌측 이동이 WZO에서 가장 크다. |
| Fig. 2b, 4.3 V | [판독, 20회·50 mAh/g 눈금] 약 20회에는 세 용량 모두 180±6 부근. 약 30–45회부터 WZO가 먼저 가파르게 떨어진다. 100회 종점 bare 약 130, WZO 약 91, BZOx 약 171(각 ±4). 유지율은 판독비보다 §3-2 인쇄값을 사용한다. |
| Fig. 2c, 4.5 V | [판독, 30 mAh/g·0.3 V 눈금] 첫 방전 말단 세 군 약 220±6. 50회에 bare 약 176, WZO 약 165, BZOx 약 199(각 ±5). 충전 상한 종점도 50회 BZOx가 가장 오른쪽에 남는다. [인쇄 p.4] 같은 순서 유지율 78.6 / 75.9 / 90.4%. |
| Fig. 2d, 4.5 V | [판독, 20회·50 mAh/g 눈금] 시작 세 군 약 220–225, 약 50회에는 BZOx 약 200, bare 약 175–180, WZO 약 165–170, 100회에는 각각 BZOx 약 158, bare 약 130, WZO 약 128(각 ±5). 후반 WZO와 bare는 근접한다. 이는 4.3 V에서 WZO가 bare보다 크게 낮은 경우와 다르다. |
| Fig. 2e, 4.5 V·1C | [판독, 20회·50 mAh/g 눈금] 처음 높은 점 뒤 초기 수 회에 세 곡선 약 160–180; 약 60회 BZOx 약 160, bare·WZO 약 145–155(±5). 약 100±5회 부근부터 bare가 WZO 밑으로 내려간다. 120회 정확한 종점은 §3-2 [인쇄 p.5]. 효율 삼각형은 초기 낮은 점 뒤 대체로 오른쪽 100% 눈금 근방(20%p 눈금, 판독 폭 약 ±2%p); 본문 “overall … above 98.2%”를 모든 개별 사이클의 하한으로 쓰지 않는다. |

### 6-3. 전압 피크·펄스 분극·국소 홉: Fig. 3a–h

- **a·b·c** [인쇄 p.5 그림]: 위/아래는 각각 4.3/4.5 V 상한, 색띠는 **2–50회**. [판독, 가로 0.5 V 눈금, 겹침 포함 ±0.02–0.04 V] bare(a)는 충전 H1+M 약 3.65 V, M+H2의 넓은 어깨 약 4.0 V, H2+H3 약 4.18–4.22 V, 방전 고전압 피크 약 4.12–4.17 V. WZO(b)도 약 3.63–3.67 V 피크와 약 4.0 V 어깨, 약 4.17–4.23 V 고전압 피크가 있으나 사이클별 폭이 넓고 대응 방전 피크는 왼쪽으로 벌어진다. BZOx(c)는 약 3.62–3.65 V 및 약 4.18–4.20 V 충전 피크와 약 4.15–4.17 V 방전 피크가 양 전압 창에서 상대적으로 좁게 겹친다. 색이 겹친 개별 사이클의 정확한 피크 좌표나 상분율은 읽지 않는다.
- **d** [판독 p.5, 40 mAh/g·0.3 V 눈금]: 세 방전 곡선은 4.4–4.5 V 부근에서 시작하고, 80 mAh/g 부근에서 완화 전압이 대략 3.9±0.06 V, 160 mAh/g 부근에서는 대략 3.5–3.7 V. 노란 WZO의 펄스 낙폭이 크고 가장 먼저 하한에 닿는다. 이어 bare, 마지막 BZOx. 종점 용량은 §3-2의 [인쇄]값. inset은 **즉시 강하와 완화 차이**의 읽는 위치를 구분한다.
- **e, IR drop** [판독 p.5, 40 mAh/g·0.02 V 눈금, 전압 ±0.004 V]: 초기 WZO 약 0.09 V, bare 약 0.035 V, BZOx 약 0.02 V. 중간 약 60–100 mAh/g에서 WZO 약 0.05–0.06 V이나 bare·BZOx는 약 0.01–0.02 V. 각자 말단 막대는 WZO 약 0.087 V, bare 약 0.042 V, BZOx 약 0.037 V. **서로 다른 말단 용량**의 막대를 같은 SOC에서의 비로 쓰지 않는다.
- **f, 과전압** [판독 p.5, 0.05 V 눈금, ±0.006 V]: 초기 약 0.03 / 0.08 / 0.03 V(bare/WZO/BZOx). 중간에는 WZO 약 0.08–0.09 V, 다른 둘 약 0.025–0.04 V. 각 말단 약 0.14 / 0.16 / 0.11 V. 평균 배율은 저자 보고값을 쓴다 [인쇄 pp.5–6].
- **g,h**: [인쇄 p.5 Fig. 3g 캡션] 1·2·3 = 시작·안장점·끝. [판독 Fig. 3h, 가로 0.2·세로 0.2 eV 눈금] 두 곡선 모두 시작·끝 약 0±0.03 eV, 중앙 약 0.50±0.03에서 단일 봉우리. 올라가는 쪽 좌표 약 0.35에서 WZO 약 0.9±0.15 eV, BZOx 약 0.55±0.12 eV. 장벽의 인용값은 곡선에서 다시 눈대중으로 정하지 않고 본문 **1.4 / 0.8 eV**를 쓴다 [인쇄 p.6]. → 메인 세션 원 래스터 픽셀 판독 (p.5 내장 그림 · 0 · 1.6 eV 눈금선과 좌표 0 · 1.0 으로 환산): 봉우리 꼭대기 WZO ≈1.42 eV · BZOx ≈0.84 eV (둘 다 좌표 ≈0.50) · 좌표 0.35 에서 WZO ≈0.93 · BZOx ≈0.62 eV — 위 판독 폭 안이고 본문 1.4 / 0.8 eV 와 맞는다 [판독 · 메인 세션 대조 2026-11-30].

### 6-4. 층상 구조·단면: Fig. 4와 보충 정련

- **Fig. 4a–c** [판독 p.6, 2θ 큰 눈금 10°, ±0.6°]: 세 시료 모두 초기 (003) 약 18.7°, (104) 약 44.5°, 고각 약 64–65° 부근에 피크가 있다. 20회 뒤 a(bare)에서 (003)이 (104)보다 낮아지고, b(WZO)에서는 둘이 비슷하나 (003)이 조금 낮다. c(BZOx)에서는 (003)이 뚜렷이 높다. 비의 정량값은 §3-4 [인쇄 p.6]. 임의 세기 축의 높이를 패널 사이 절대 결정상 함량으로 나누지 않는다.
- **Fig. 4d–k**: FFT의 A와 B는 각각 표면 변질부와 안쪽 층상부. bare에는 입계에서 벌어진 틈이 보이고 BZOx는 같은 사이클 수의 큰 균열이 덜하다. [인쇄 그림 척도 p.6] 원자 격자 영상 5 nm, 절단 TEM 2 µm, SEM 3 µm. 길이 척도가 다른 세 관찰에 같은 ‘손상 분율’을 부여하지 않는다.
- **Fig. S3a–f·S4a–f** [인쇄 SI pp.5–6]: 열별로 bare/WZO/BZOx, 위는 전·아래는 20회 후. S3의 WZO 후 단면 척도는 **5 µm**로 다른 S3 패널의 **3 µm**와 다르고 S4는 **2 µm**다. bare의 관통성 큰 틈에 비해 WZO에서도 큰 분절이 억제된다. 흑색층만 균열을 억제한다는 판정은 지지하지 않는다. 사진별 입자 수 기반 통계는 없다.

### 6-5. DEMS·OER·전자 상태: Fig. 5, Fig. S5–S7

**Fig. 5a,b와 Fig. S5a–c** [판독 p.7 및 SI p.7]: 가로 1 min 눈금(시간 ±0.1 min), O₂ 세로 0.8×10⁻⁸, CO₂ 2×10⁻¹⁰, CO 4×10⁻⁸ mbar 눈금. 아래는 검출기 **분압 봉우리**다. 첫 충전 중 어느 전압에서 가스가 생겼는지 나타내는 가로축이 아니다.

| 기체 | 시작·최대·꼬리 판독 | 세 군의 차이 |
|---|---|---|
| O₂ | 약 1.4 min까지 바닥, 약 1.65–1.75 min에 최대; bare의 꼬리는 약 5–6 min까지 이어진다. | 최대 bare 약 2.45×10⁻⁸, WZO 약 0.55×10⁻⁸, BZOx 약 0.43×10⁻⁸ mbar(각 ±0.10×10⁻⁸). 피복군은 약 2.2 min 뒤 거의 바닥. |
| CO₂ | 피복군 약 1.6–1.8 min에 먼저 작게 솟고, bare는 약 2.0 min에 최대, 약 6 min에 바닥에 가까워진다. | 최대 bare 약 4.6×10⁻¹⁰, WZO 약 1.1×10⁻¹⁰, BZOx 약 1.4×10⁻¹⁰ mbar(각 ±0.2×10⁻¹⁰). O₂와 달리 흑색 최대가 백색보다 더 낮지 않다. |
| CO | 약 1.4 min까지 바닥, 약 1.7 min에 bare 최대, 약 4 min에는 거의 바닥. | 최대 bare 약 9.6×10⁻⁸, WZO 약 1.1×10⁻⁸, BZOx 약 0.9×10⁻⁸ mbar(각 ±0.4×10⁻⁸). Fig. S5c가 CO 직접 그림이다. |

- **Fig. 5c** [판독 p.7, 0.1 V·2 mA/cm² 눈금]: 세 곡선 모두 약 1.35–1.45 V vs. RHE에서 전류가 0 부근. 약 2 mA/cm²에 bare가 약 1.70 V, 두 피복군이 약 1.73 V 부근에서 도달하고, 약 4 mA/cm²에는 각각 약 1.75 V, 약 1.78–1.79 V에서 도달(±0.02 V). 두 피복군 차는 이 축에서 작다. 본문·inset의 비교 조건은 “at 4 mA”로 별도 보존한다.
- **Fig. 5d,e** [판독 p.7, 세로 \(E-E_F\) 1 eV 눈금·에너지 ±0.2 eV, 가로는 양/음 spin pDOS]: WZO 모형 격자 O에 약 +0.3 eV, −1~−2 eV, −3~−4 eV의 상태가 보이며 계면 O에도 0 eV 위 작은 봉우리와 −1~−2 eV 신호가 남는다. BZOx 모형의 격자 O 역시 약 +0.2 eV와 −1~−3 eV에 신호가 있으나, **계면 O**는 0 eV 근처에서 폭이 매우 작고 주된 폭이 약 −2~−4 eV에 있다. 준위 이동의 방향이 관측이며 결합 강화·산소 방출 억제는 저자 해석이다.
- **Fig. S6a,b** [판독 SI p.8, 세로 1 eV 눈금, ±0.2 eV]: 무피복 LNO 격자 O에는 0 eV 근처 및 −1.3, −3.8 eV 부근에 구조가 있다. 표면 O에는 약 +0.6 eV 어깨, −1.3 eV 부근의 큰 폭, −3 eV대의 점유 상태가 보인다. 무피복 표면 환경과 피복 후 Zr가 배위된 환경을 같은 ‘bulk O’로 묶지 않는다.
- **Fig. S7a,b** [판독 SI p.9, 세로 1 eV 눈금, ±0.2 eV]: WZO 쪽 Zr는 \(E_F\) 부근에서 가는 선에 가깝고, −2~−3 및 −4 eV대에 폭이 나타난다. BZOx 쪽은 −1~0 eV에도 폭이 있고 +0.3~+1.7 eV에 여러 봉우리가 보인다. **Fig. S7c–e**의 O·Zr 순전하는 §3-5의 [인쇄]값이며 pDOS 눈금에서 적분한 것이 아니다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 원문 위치 · 조건 |
|---|---|
| 전단 피복 입력 | 명목 코팅재:NMC 1:99, 1 mm 간극, 2000 rpm 10 min → 4000 rpm 30 min [인쇄 p.2]. 무용매 분말 코팅; 다이 압축 아님. |
| 코팅 수송의 외부 대조 | BZOx 광학 절편 0.50/2.25 eV [인쇄 p.4, Fig. S1b]; WZO/BZOx 국소 Li 장벽 1.4/0.8 eV [인쇄 pp.5–6, Fig. 3g,h]; 액계 전극 평균 IR drop WZO/BZOx 4.03 [인쇄 p.5]. |
| 기공·하중·언로딩 | 해당 비교값 없음. Fig. 4와 Table S1은 충방전 뒤 결정 구조다. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 이 논문이 주는 것 | 못 주는 것 · 이유 |
|---|---|---|
| **흐름 밖: 코팅 활물질 — 코팅 방법·코팅층 물성** | bare와 같은 공정의 WZO/BZOx를 함께 두고 피복 위치(EDS), 결함/광학 특성(XPS·ESR·Tauc), 전극 분극(GITT), 기체(DEMS)를 각각 확인하는 대조 설계. 코팅 내부 장벽은 그 경로와 함께 인용 가능. | 실제 막 두께·피복률·전자/이온 전도도와 압축 접촉저항은 정량하지 않았다. |
| **결과 전 대조 항목 — 흐름 밖의 코팅 실험에 한함** | 비교 시작 전에 ‘가스 감소’와 ‘전극 분극 감소’를 다른 결과로 지정할 근거. WZO는 전자를 달성해도 후자를 달성하지 못했다 [인쇄 pp.5–7, Fig. 3·5]. | 압밀 DEM·MPM 검증값은 없음. 코팅막 물성값을 모델 맞춤 대상으로 올리지 않는다. |
| **해당 없음: 단계 0·1·2·3·4·5·6·7; 후보 D0·A′-0·A·A′·B·C·C′·M0; 단위 시험 U0·U1·U2·U3·U4·U5·U6; 조건 R1·R2·R3·R4·R5·R6·R7** | **모두 없음.** 단계 7의 ‘눌린 구조의 피복·수송’과도 다르다. 여기서 피복은 누르기 전 활물질에 입힌 지르코니아이고 수송 경로는 원자 홉이다. | 압력별 기공, 입자별 하중, 접촉망 수송·퍼콜레이션, Furnas 충전, 힘 사슬, 압축 파괴, 소성 형상 변화, 부피보존 공극 채움, 변형률·응력장, 양 모델 공통의 Heckel과 탈압 결과가 없다. 충방전 입계 균열은 R7 기계적 가압 파괴 시험이 아니다. |

**랩 기준과의 거리:** [B]의 고정 기준인 순수 SE 기공률 10–13%, LPSCl 진밀도 1.64 g/cm³ 옆에 놓을 이 논문의 수치는 없다. 우리 DEM의 18배 연화 \(E_\mathrm{eff}=1.35\) GPa는 재배열·입계 미끄럼·미세 파괴 등 빠진 입상 기전을 묶은 유효값이다. 이 논문에는 그 값 또는 Heckel \(P_y=138\) MPa, 우리 MPM \(E=1.53\) GPa·\(\sigma_y=0.30\) GPa·\(\nu=0.49\)와 견줄 역학 실험이 없다. DEM과 MPM은 각각 실험에만 맞춘다. 일치는 교차검증, 차이는 모델 한계의 정량이며 이 논문의 전기화학 수치를 써서 두 모델을 서로 맞추지 않는다.

## 9. 적용 인사이트

1. **코팅 대조군을 bare 하나로 끝내지 않는다.** 같은 전단·투입비의 백색층을 두고 가스·균열과 분극을 따로 보고한다. 가스만 보면 WZO도 성공이지만 장기 사이클·분극까지 보면 BZOx와 구별된다 [인쇄 pp.4–7].
2. **수송값은 측정 대상까지 한 묶음으로 기록한다.** “0.50 eV(분말 Tauc·표면 배정)”, “0.8 eV(비정질 Zr₁₈O₂₄ 국소 Li 홉)”, “4.03배(액계 전극 방전 평균 IR drop비)”로 기록한다. 셋을 ‘코팅 전도도’ 한 열에 넣지 않는다 [인쇄 pp.3–6, Fig. S1b·Fig. 3].
3. **표면 두께에는 층의 이름과 시점을 붙인다.** Zr가 모인 초기 표면은 EDS로, 충방전 뒤 재구성된 NMC는 TEM/FFT로 식별한다. Fig. 4f의 약 5 nm를 초기 BZOx shell 두께로 입력하지 않는다 [인쇄 pp.2, 4, 6].
4. **후속 논문의 재인용은 출처별로 가른다.** 광학값에는 2024년 Fig. S1b와 그 문장이 가리키는 ref. 15를 남기고, 이동 장벽에는 2024년 Fig. 3g,h 및 §2.4를 붙인다. 후속 그림·계산에서 다시 얻은 값으로 집계하지 않는다([F]의 후속 카드 요지 기준).

## 10. 인용 가능 문장

아래 영어는 원문 문장이다. 수송·안정화의 인과 설명은 **저자의 해석**으로 인용한다.

| 용도 | 원문 · 위치 |
|---|---|
| 피복 대상 | “The black ZrO₂−x is uniformly coated onto the Ni-rich LiNi₀.₈Mn₀.₁Co₀.₁O₂ (NMC) surface via a solvent-free mechanochemical shearing process.” (p.1) |
| 전단 간극 | “This configuration subjected the sample powder to an intense shear force when passing through the 1 mm gap between the vessel wall and the rotor blade.” (p.2) |
| 부착 원리 해석 | “Particle–particle and particle–wall shear stress caused an adhesion force between NMC and black ZrO₂−x particles.” (p.3) |
| 동일 공정 대조군 | “NMC was also coated with conventional and stoichiometric ZrO₂ materials via the same process for comparison (NMC@white ZrO₂).” (p.3) |
| 셀 구성 | “Li metal was used as a counter electrode, and 1 M LiPF₆ in EC/DEC (1 : 1 volume ratio with 5 wt% FEC) was used as an electrolyte.” (p.3) |
| 계산 방법 | “The calculation used the generalized-gradient approximation (GGA) functional of Perdew–Burke–Ernzerhof (PBE) based on Projector-Augmented Wave (PAW) pseudopotentials.” (p.3) |
| **광학값 배정** | “Benefiting from the oxygen vacancies and the consequently reduced oxidation number of Zr, the black ZrO₂−x showed narrower band gaps (0.5 eV at the surface and 2.25 eV in the bulk) than that of white ZrO₂ (4.87 eV) (Fig. S1b†).” (p.4, ref. 15) |
| 수명 | “In contrast, NMC@black ZrO₂−x exhibited excellent cycling stability, achieving 87.5% retention after 100 cycles.” (p.4, 4.3 V) |
| IR drop의 구성 | “The IR drop is caused by ohmic resistance and charge-transfer resistance.” (p.5) |
| 과전압 정의 | “The overpotential, calculated as the difference between cell voltage at the titration step and equilibrium voltage after relaxation, indicates Li diffusion kinetics.” (p.5) |
| 평균 IR drop 비교 | “As a result, the average IR drop of NMC@white ZrO₂ during the discharge process was 4.03 times larger than that of NMC@black ZrO₂−x.” (p.5) |
| **Li 장벽과 저자 해석** | “Notably, we observed that the energy barrier for Li⁺ cation migration in black ZrO₂−x was significantly lower (0.8 eV) compared to white ZrO₂ (1.4 eV), signifying enhanced ion conductivity.” (p.6) |
| 변질층 | “After 20 cycles, the crystal structure near the 10 nm surface of NMC was degraded to the Fm3̅m rock-salt phase, as shown in the FFT pattern (Fig. 4d).” (p.6) |
| 가스 채집 조건 | “The DEMS cells were charged to 4.5 V, followed by discharge to 3.0 V at a current density of 0.1C.” (p.7) |
| 공통 차폐 효과 | “NMC@white ZrO₂ and NMC@black ZrO₂−x exhibited 89.8% and 91.6% reductions in the amount of detected O₂ compared to NMC, respectively.” (p.7) |
| 계면 결합 해석 | “The evaluation of the bond distance indicates that the average Zr–O bond distance in the interface in black ZrO₂−x coated LiNiO₂ was reduced by approximately 0.7 Å compared to white ZrO₂ coated LiNiO₂.” (p.8) |
| 성능 주장에 대한 저자 단서 | “Although the electrochemical performance was not relatively superior to that in recently published other research, the surface adoption of oxygen-deficient ZrO₂−x with a uniform coating on the Ni-rich NMC cathodes could be considered fundamentally effective in cycling behavior, which might be attributed to its off-stoichiometric local structure and the conformal morphologies at the surface.” (p.5) |
| 데이터 가용성 | “The data that support the findings of this study are available from the corresponding author upon reasonable request.” (p.8) |

## 11. 주의/한계

**원문 내부 불일치·표기 주의**

- **저자란:** 본문 p.1에 Juho Lee가 있으나 SI p.1과 본문 p.8 기여문에는 없다. 서지는 본문 첫 쪽 우선. [F]의 축약 서지와 DOI·제목·권·쪽은 일치한다.
- **장치 도식 ↔ 글 [메인 세션 대조 2026-11-30]:** Fig. 1a 도식 (그림 안 제목 ‘Mechanofusion system’) 은 바깥 두 화살표로 **도는 원통 용기** 안에 ‘Fixed scraper’ · ‘Fixed press-head’ 를 그린다 (회전 챔버 + 고정 안쪽 조각 꼴). p.2 §2.1 글은 Nob-Mini (Hosokawa Micron) 를 ‘a cylindrical vessel with a rotator’ · 수평 배치 · ‘the 1 mm gap between the vessel wall and the rotor blade’ 로 적고, p.3 §3.1 은 ‘During rotation’ 만 적는다 — 글은 어느 부분이 도는지 말하지 않지만, 글의 rotator · rotor blade 와 도식의 고정 내부 부품이 같은 장치 그림인지는 원문 안에서 맞춰지지 않는다 [인쇄 p.2 §2.1 · p.3 §3.1 · Fig. 1a 그림 안 글자]. 장치 DEM (§🔗 chen2004 · dave2003 = 회전 챔버형) 과 견줄 기하는 [미확인].
- **1C 성능 배수:** p.5의 “at least 2-fold higher than those of NMC … and NMC@white ZrO₂”는 두 대조군에 모두 성립하지 않는다. [카드 산술, 인쇄 p.5 Fig. 2e 관련 수치] 120.49/50.49 = **2.39배**, 120.49/62.84 = **1.92배**. 용량의 순위는 그대로다.
- **DEMS 시점:** Fig. 5 및 Fig. S5 캡션은 “after the first charge”, pp.3, 7의 방법·서술은 첫 **충전과 방전 동안** 모았다가 첫 cycle 뒤 측정. 이 카드의 가스 감소율에는 본문 프로토콜을 병기한다.
- **단위:** p.4 Fig. 2 캡션의 250 mAh/g은 C율을 정하는 **비용량 기준**이다. p.3 글 층에는 DEMS “current density of 25 mA h g⁻¹”라고 나온다. 이는 전류밀도 단위가 아니라서 그대로 전류 입력으로 옮기지 않는다. p.3의 해당 활자 별도 쪽 그림 대조 불가; 시험 조건은 p.7의 **0.1C**로 인용한다. → 메인 세션: p.3 쪽 렌더로 활자 ‘25 mA h g⁻¹’ 를 확인했다 (글 층과 같다). 1C = 250 mA h g⁻¹ 이면 0.1C = 25 mA g⁻¹ [카드 산술] — p.7 의 0.1C 와 수가 같아 ‘h’ 가 더 붙은 단위 표기로 보인다 (추정 · 원문은 고치지 않았다) [메인 세션 대조 2026-11-30].
- **OER:** p.3은 Pt coil과 Hg/HgO를 “the reference and counter electrodes, respectively” 순으로 적는다. 역할을 임의로 바꿔 재현조건으로 쓰지 않는다. Fig. 5c 주축은 **mA cm⁻²**, inset·p.7 본문은 **at 4 mA**. bare 과전압은 본문 **514 mV**이고 작은 inset 글자는 **515 mV로 보이나 끝자리 불명료**하다(피복군은 550·556 mV). 전극 유효 면적과 기준극 실제 연결을 확인하기 전에는 전류와 전류밀도를 등치하지 않는다. → 메인 세션: Fig. 5c inset 원 래스터 확대에서 막대 위 숫자는 **515 · 550 · 556** 으로 읽힌다 — 본문 514 와 1 mV 차이고 어느 쪽이 맞는지 원문은 말하지 않는다 · p.3 쪽 렌더로 ‘the reference and counter electrodes, respectively’ 순서도 그대로 [메인 세션 대조 2026-11-30].
- **XRD 순위:** 본문 피크비는 WZO가 bare보다 약간 좋으나 Table S1의 Ni2 점유율은 WZO가 더 높다. [카드 산술] WZO−bare = 0.11361−0.03125 = **+0.08236**, BZOx−bare = 0.03075−0.03125 = **−0.00050**. 이는 **서로 다른 지표 사이의 순위 불일치**이지, 동일 수치가 두 번 다르게 인쇄됐다는 뜻은 아니다.
- **원자 해석의 표기:** p.6은 “six Zr–O₈ octahedral structures”라고 표현한다. Fig. 3g로 확정 가능한 것은 자리 1·3과 중간 2의 경로이며, 그 어구에서 별도의 배위 다면체 수를 재구성하지 않는다. p.8의 “additional electron”이라는 표현은 Bader 차가 전자 한 개라는 뜻으로 성립하지 않는다. [카드 산술, Fig. S7e] BZOx−WZO 계면 O = −1.21−(−1.15) = **−0.06e**. bulk 기준 변화는 [인쇄 p.8] **−0.16e**. 같은 문단이 가리키는 S7e에는 결합 **거리** 열은 없다.

**증거의 경계:** (1) 갭·ESR·GITT·NEB가 같은 방향을 가리켜도 전도도 절대값이나 접촉망 저항을 주지는 않는다. (2) BZOx 모델은 산소 결핍과 비정질화를 함께 바꾸고 기판에는 Mn·Co가 없다. (3) 두 피복군의 가스 감소율 차이는 작고 유의성 검정이 없다. (4) Fig. 4·S3·S4는 선택한 단면이며, 무균열 입자의 비율은 모른다. (5) CEI 안정화는 pp.7의 문헌에 기댄 해석이고, 황화물–코팅 계면 반응을 관찰하지 않았다.

## 12. 참고문헌 — 우리가 더 볼 것

서지는 본문 p.9 목록 표기 기준이다. 아래 항목에는 원문 목록에 없는 제목·DOI를 보태지 않았다. → 메인 세션: p.9 쪽 렌더로 세 항목 (15 · 31 · 34) 의 저자 · 학술지 · 연도 · 권 · 쪽을 대조 — 아래 표기와 같다 · 셋 다 정본 카드 없음 (31 은 `kwon2024_low_resistance_dry_ptfe_lfp_thick_electrode` 가 ref 25 로 인용만) [메인 세션 대조 2026-11-30].

- **15.** Y. J. Kim, G.-Y. Kim, H.-S. Kim, S. Kim, B. Kim, Y. J. Choi, J. Kim, J. Kim and W.-H. Ryu, *Composites, Part B*, 2022, **238**, 109911. — p.2의 분말 제조·첨가재 선행 연구, p.4 광학 갭 문장 끝의 출처. 최초 측정의 계보를 확인할 첫 문헌.
- **31.** A. Nickol, T. Schied, C. Heubner, M. Schneider, A. Michaelis, M. Bobeth and G. Cuniberti, *J. Electrochem. Soc.*, 2020, **167**, 090546. — p.5의 GITT IR drop 해석 근거. 막 고유저항과 전극 전체의 전압 강하를 구분할 때 원문 확인 대상.
- **34.** X. Zhao, D. Ceresoli and D. Vanderbilt, *Phys. Rev. B: Condens. Matter Mater. Phys.*, 2005, **71**, 085107. — p.6에서 산소 결함이 없어도 비정질화에 따라 ZrO₂의 거리·부피가 달라질 수 있다는 근거. 결함과 비정질성을 분리하기 위한 비교 문헌.

## 13. [미확인] 목록

- **코팅:** 실험 BZOx의 정량 x·결함 깊이 분포, 초기 코팅 두께·입자별 피복률 분포, 분말 전자/이온 전도도, 코팅 접착력·마찰계수. 명목 투입량과 입자별 피복량은 별개다.
- **공정·시편:** 전단기 용기 지름·길이·벽 재질·분말 충전 높이·배치 질량·토크·온도, 전극 로딩·두께 수치·셀 시험 온도·스택 압력. 압밀 금형·롤·탈압 시편은 대상에 없다.
- **계산:** NEB image 수·홉의 실제 길이·여러 결함 배열/방향의 분산, 비정질 셀 생성 이력, 계산 비용, 코팅 유효 확산계수로 환산한 값.
- **판정:** 단면 선정 기준·반복 시편 수·오차막대, DEMS 절대 발생량의 몰수 환산·보정, OER의 실제 전극 연결·면적, 광학 곡선이 ref. 15와 같은 원자료인지 여부.

## 🔗 관련 카드

- [`choi2026_bzox_dry_zro2x_nmc_shell_coating`](choi2026_bzox_dry_zro2x_nmc_shell_coating.md) — 같은 제1저자의 후속 카드 (*Small* 2026 · LPSCl 황화물 ASSB · 단결정 NMC811 · 같은 Nob-Mini 건식 전단). 그 카드 L15 가 이 논문을 후속 본문 ref 23 으로 적고, L37 (밴드갭 0.5–2.25 eV · 선행논문 인용값) · L101 · L171 (Li 장벽 BZOx 0.8 / WZO 1.4 eV · ref 23 소환값 · 그 논문에서 NEB 없음) 의 숫자는 이 논문 SI Fig. S1b · p.4 · p.6 과 같다 [메인 세션 대조 2026-11-30]. 읽는 법: `0.5–2.25` 는 연속 범위 · 시편 산포가 아니라 **표면 · 벌크에 배정한 두 Tauc 절편**, `0.8/1.4` 는 **지르코니아 코팅 재료 안** 한 경로의 CI-NEB 장벽 (NMC 벌크 · 계면 장벽 아님). 그 카드 L37 · L162 가 0.5–2.25 를 설계 창 (0.5 < E_g < 2.25 eV) 으로 쓰는 것이 후속 논문 본문의 표현인지는 그 PDF 로 대조하지 않았다. 역링크 = 그 카드 끝에 한 줄 (그 카드의 줄 번호는 그대로) [메인 세션 연결 2026-11-30].
- [`heenan2020_nmc811_calendering_defects_cycling_cracking_multiscale_xct`](heenan2020_nmc811_calendering_defects_cycling_cracking_multiscale_xct.md) — 참고 6 원 논문 카드 (*Adv. Energy Mater.* 2020, 10, 2002655): p.1 ‘이방 부피 변화로 번지는 입계 균열’ (refs 5, 6) 의 출처 — 상용 NMC811 시트의 사이클 전 결함 · 사이클 균열 X선 CT [메인 세션 연결 2026-11-30].
- [`hou2022_mechanofusion_coating_bulk_charging_pathways_ni_rich`](hou2022_mechanofusion_coating_bulk_charging_pathways_ni_rich.md) — 같은 꼴 비교 (인용 관계 없음): Ni-rich NMC 이차입자의 메카노퓨전 건식 피복 — 그쪽은 같은 NMC 미분의 자기코팅 · 회전 챔버 + press head + scraper 의 맞춤 장치 3,600 rpm · 60 min · 액계 반쪽전지, 이 논문은 외래 ZrO₂ · ZrO₂₋ₓ 1:99 · Nob-Mini 2000 → 4000 rpm [메인 세션 연결 2026-11-30].
- [`chen2004_mechanofusion_dry_coating_dem_2d_host_scraper_inner_piece_collision_frequency`](chen2004_mechanofusion_dry_coating_dem_2d_host_scraper_inner_piece_collision_frequency.md) · [`dave2003_dry_coating_dem_mechanofusion_hybridizer_maic_three_devices`](dave2003_dry_coating_dem_mechanofusion_hybridizer_maic_three_devices.md) — 메카노퓨전 장치의 2D DEM (회전 챔버 + 고정 안쪽 조각 + 고정 긁개 · dave2003 은 Hybridizer · MAIC 도 함께): 이 논문 Fig. 1a 도식과 같은 꼴 (§11 장치 도식 ↔ 글). 이 논문은 장치 DEM 을 하지 않았다 [메인 세션 연결 2026-11-30].
- 정본 중복 확인 [메인 세션 대조 2026-11-30]: papers/ 파일 목록 · DOI `10.1039/D4TA05179C` · ‘black zirconia’ 검색 — 이 논문의 카드는 없었다 (DOI 를 적은 카드 = choi2026 하나 · 옛 SI 전용 스텁 `bzox_dry_zro2x_nmc_shell_coating_sulfide_assb` 는 choi2026 으로 대체된 후속 논문 쪽). API 가 단 `choi2024_digital_twin_review_echem` 은 같은 성 · 연도의 **별개 총설** (E.Chem 매거진 · 디지털 트윈 · DOI 없음) 이고 이 논문을 인용하지 않아 링크에서 뺐다.

<!-- 끝 보고
slug: choi2024_black_zirconia_cathode_coating_charge_diffusion · 카드 약 260줄 · 크롭 첨부로 본 12 / 안 본 1 · 다시/손 크롭 0
INDEX_DEM 절 제안: 흐름 밖 — 코팅 활물질 / 건식 전단 피복·코팅층 수송 (DEM 모델 아님)
서지: [F]와 제목·DOI·권·쪽 일치, 생략 저자는 본문 p.1로 완성. Juho Lee는 본문 저자이나 SI 표지·기여문에 없음.
핵심 값: BZOx 광학 갭 표면 0.50·벌크 2.25 eV; Li 장벽 BZOx/WZO 0.8/1.4 eV; 평균 IR drop WZO/BZOx 4.03배.
카드 문제: 후속 L15·L37·L101·L171의 전달 숫자는 일치, 문맥 미대조. 원문 안 저자·배수·DEMS 시점·OER 표기·지표 순위 등은 §11.
남은 [미확인]: 실측 막 두께·실험 x·NEB 경로 분산. 못 한 것: 정본 목록/grep·후속 전문 열람·파일/그림/INDEX 생성·커밋·push (API).
comparison_vs_ours_DEM에 넣을 점: 없음 (코팅재의 광학 갭·원자 장벽을 입상 압밀/접촉 계수로 쓰지 않음).
남의 카드에 넣을 줄: choi2026_bzox_dry_zro2x_nmc_shell_coating → [선행 광학값·Li 장벽 원문](choi2024_black_zirconia_cathode_coating_charge_diffusion.md); choi2024_digital_twin_review_echem → [같은 성·연도의 별개 코팅 논문](choi2024_black_zirconia_cathode_coating_charge_diffusion.md)
의도 대조: 일부 (원전 두 소환값은 채움 · 후속 정본의 줄별 계산 조건은 대조 전)
-->
