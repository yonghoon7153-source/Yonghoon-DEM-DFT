<!-- digest 2026-11-30 · OpenAI API (3 순위 DEM 카드 기준) · slug `ogihara2012_porous_electrode_eis_symmetric_cell_ionic_resistance_tortuosity`
본 카드 (꼴) = [E] chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md. 대상 = N-162 · p3_wishlist #6 · 새 카드 · SI 없음.
쪽 표기 = PDF p.1은 IOP 표지, 논문 첫 쪽은 p.2 = A1034. p.3–7 = A1035–A1039. 아래 p.는 표지를 포함한 PDF 쪽.
[인쇄] = 본문·식·표·캡션·그림에 적힌 값. [판독] = 첨부 크롭에서 인접 눈금 사이를 보간한 근삿값(로그 축은 로그 보간); 오차는 눈금 판독 폭이지 실험 불확도가 아니다. [카드 산술] = 식·가정을 밝힌 재계산 또는 환산. [카드 판정] = 원문과 구별한 적용 판단. [미확인] = 제공된 원문에서 확인할 수 없는 값.
첨부로 본 크롭 = fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png, fig_8.png. 안 본 크롭 = tab_1.png; Table I 수치는 p.6 표의 PDF 글에서 읽었고 같은 쪽 인쇄 표와 일치한다. 손 크롭·다시 자른 것 없음(크롭은 실행기 몫). 참고문헌은 p.7 제공 글 층 기준; 이 쪽의 별도 렌더와 대조하지 못했다. -->
# 같은 전위의 양극 두 장으로 기공 이온저항을 전하이동저항에서 분리한다 — 차단 스펙트럼의 실수축 폭은 \(R_{\rm ion}/3\)이고, 단전극 \(R_{\rm ion}\)은 수송 tortuosity의 입력이지 tortuosity 측정값 자체가 아니다 — Ogihara et al. (Journal of The Electrochemical Society, 2012)

> slug `ogihara2012_porous_electrode_eis_symmetric_cell_ionic_resistance_tortuosity` · DOI `10.1149/2.057207jes` · type `실험(EIS 대칭 셀·SEM·온도 의존성) + 이론(유한 길이 원통 기공 전송선 모형·스펙트럼 피팅)` · PDF `c3f321c2-5._Theoretical_and_experimental_analysis_of_porous_electrodes_for_lithium-ion_batteries_by_electrochemical_impedance_spectroscopy_using_a_symmetric_cell.pdf` · digested `2026-11-30` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-30 · 메인 세션 대조 전
>
> **원제**: Theoretical and Experimental Analysis of Porous Electrodes for Lithium-Ion Batteries by Electrochemical Impedance Spectroscopy Using a Symmetric Cell
> **저자 · 소속**: Nobuhiro Ogihara, Shigehiro Kawauchi, Chikaaki Okuda, Yuichi Itou, Yoji Takeuchi, and Yoshio Ukyo — Toyota Central R&D Labs., Inc., Nagakute, Aichi 480-1192, Japan · *Journal of The Electrochemical Society* **159** (7), A1034–A1039 (2012) · DOI `10.1149/2.057207jes` [인쇄 p.2]
> **이웃 카드 (링크만)**: `inoue2017` · `kang2026`
> **절대값 전이**: 안 된다 — 액체 전해액이 채운 양극 기공의 저항이다. 고체 LPSCl 접촉망의 저항·전도도·기공률 값으로 옮길 수 없으며, 가져올 것은 저항 분리법과 수송량의 정규화 규칙이다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**단전극 두께 방향의 \(R_{\rm ion}\)을 얻고 나서야 \(\sigma_{\rm eff}=h/(S R_{\rm ion})\), \(\tau_e=\phi\sigma_0/\sigma_{\rm eff}\)로 갈 수 있다. Ogihara 등이 실험으로 보인 것은 이 사슬의 첫 단계다.**

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 어떤 저항이 기공 수송인가? | \(R_e\)는 고체 전자 경로, \(R_{\rm sol}\)은 전극 기공 밖 전해액, \(R_{\rm ion}\)은 기공 내 전해액, \(R_{\rm ct}\)는 삽입 계면의 전하이동이다. 마지막 둘을 반원 하나의 저항으로 합치지 않는다. | [인쇄] p.2 Fig. 1, p.5 Fig. 5 |
| 스펙트럼에서 얼마를 읽나? | SOC 0% 차단 조건에서 고주파 절편을 뺀 뒤 저주파 수직 가지의 실수축 위치까지 잰 **가로 폭**이 \(R_{\rm ion}/3\). 사선 길이도, 원점에서 잰 절편 전체도 아니다. 대칭 셀 두 전극의 기여가 합쳐졌는지는 별도로 처리한다. | [인쇄] p.3 식 (2), Fig. 2; p.5 Fig. 5 · 정규화는 §6 [카드 산술] |
| 기공 저항과 반응 저항이 정말 구별되는가? | 같은 양극·전해액·20 °C에서 SOC 0%와 50%의 약 20 Hz 이상 응답은 겹치고, 저주파에서만 거의 수직인 가지와 반원으로 갈린다. \(E_{a,\rm ion}=16.3\), \(E_{a,\rm ct}=57.6\ \mathrm{kJ\,mol^{-1}}\). | [인쇄] p.4–5 Fig. 5; p.6 Table I |
| 비교 문서 J 절의 \(\tau_e\)에 무엇을 넣나? | 단전극 면적저항 \(ASR_{\rm ion}\)을 알면 \(ASR_{\rm ion}/h=1/\sigma_{\rm eff}\). 벌크와의 전도도비는 \(\sigma_0/\sigma_{\rm eff}\), 여기에 **전도상의 체적분율** \(\phi\)를 곱한 것이 J 절 \(\tau_e\) 행의 값 (\(R_{\rm ion}\cdot A\cdot\kappa_0\cdot\varepsilon/L\) · 차단 대칭셀 EIS-TLM 의 electrode tortuosity factor · 규약표 "우리에 없음") 이다. 식 꼴은 우리 **tau2** (수송 tortuosity = \(\phi\sigma_0/\sigma_{\rm eff}\) · √ 아님 = 문헌의 tortuosity factor) 와 같지만 규약표는 \(\tau_e\)를 tau2 와 다른 양으로 둔다 (균질 1D 일 때만 같은 값 — J 절 메모). 어느 단계에서도 제곱근을 취하지 않는다. | [카드 산술] p.6 식 (7), p.7 기호표에서 연결. \(\tau_e\) 자체는 [미확인] |

⛔ **이 논문은 tortuosity 수치, 전극 두께별 실측 계열, 고체전해질 압밀 결과를 보고하지 않는다.** 원문에는 \(\tau\) · \(N_M\) 기호도, "tortuosity" 낱말도 없다 (본문 · 기호표 0 회) — 우리 양과 짝지을 원문 \(\tau\)는 없고, 짝지을 수 있는 것은 \(R_{\rm ion}\) 하나다. 액체 셀에서 \(\phi\)는 전해액이 차지하는 기공 분율이다. 고체 복합체의 빈 기공 분율을 곧바로 같은 \(\phi\)로 넣으면 전도상을 바꾸는 오류다.

## 0-1. ★ 고른 의도 대조

의도 = 후보 표 밖 N-162, `p3_wishlist #6`: “대칭 셀 + TLM (전송선 모형) 으로 유효 이온 전도도 · tortuosity 를 내는 원 방법 (inoue2017 · kang2026 가 인용 · 비교 문서 J 절 τ_e 행)”.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| 대칭 셀 + TLM으로 실제 전극의 기공 이온저항을 분리 | **채움** | 같은 전위의 양극–양극, PP 분리막과 액체 전해액, 개회로 EIS. 차단은 식 (1), 반응이 있으면 식 (4). \(R_e\)는 분리막 없는 직접 접촉 셀에서 별도 측정. [인쇄 p.2–4, Fig. 2–3] |
| 이것이 “원 방법” | **채움: 결합·실증의 근거** | 저자의 새 접근은 원통 기공 TLM과 대칭 셀 EIS의 **결합**이다. TLM 자체와 대칭 셀 자체에는 선행문헌을 인용한다(p.2, refs. 5–13). tortuosity 정의의 최초 제안이라는 뜻은 아니다. |
| 유효 이온 전도도 · tortuosity를 낸다 | **일부: 환산 입력만** | 보고량은 \(R_{\rm ion}\); 식 (7)은 경로 길이와 단면적의 저항비다. 실제 코팅 두께 \(h\), 전해액 기공 분율 \(\phi\), 같은 온도의 벌크 전도도 절대값을 갖춘 \(\sigma_{\rm eff}\)·\(\tau_e\) 계산은 없다. [인쇄 p.6–7; 환산은 §6] |
| \(R_{\rm ion}/3\), SOC 0% 차단, 온도별 활성화 에너지 | **채움** | SOC 0%에서는 이중층 응답, 50%에서는 삽입 반응. \(E_{a,e},E_{a,\rm sol},E_{a,\rm ion},E_{a,\rm ct}=0.84,14.9,16.3,57.6\ \mathrm{kJ\,mol^{-1}}\). 가압·탈압 구분, 압력, 진밀도 기준 없음. [인쇄 p.3 식 (2), p.4–5 Fig. 5, p.6 Table I] |
| `inoue2017`·`kang2026`의 2차 인용과 같은가? | **대조 보류** | [F]에 인용 관계만 있고 두 카드의 원문 줄·값·전체 slug는 없다. 이 논문이 \(\tau_e\) 실측값까지 냈다는 2차 진술이 있는지는 확인하지 못했다. |

## 1. 한 줄 요약

동일 양극의 SOC를 바꾸어 기공 안 전해액과 이중층은 남기되 삽입 반응의 유무를 가르고, 두 스펙트럼의 공통 고주파 가지와 서로 다른 저주파 가지를 원통 기공 TLM으로 설명한 뒤, 온도 의존성으로 액상 수송과 계면 반응의 구별을 재검토했다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Nobuhiro Ogihara · Shigehiro Kawauchi · Chikaaki Okuda · Yuichi Itou · Yoji Takeuchi · Yoshio Ukyo | *Journal of The Electrochemical Society* **159** (7), A1034–A1039 (2012); 출판 July 17, 2012 [인쇄 p.2] | `10.1149/2.057207jes` | LiNiO₂계 복합 양극 / 탄산염계 LiPF₆ 전해액; 흑연 음극은 SOC 설정용 셀에 사용 [인쇄 p.4] | 해석 임피던스·모의 Nyquist 선도 + 파우치 대칭 셀 실험·피팅·Arrhenius 분석 |

p.1은 다운로드 표지다. 소속·권호·쪽·DOI는 논문 첫 쪽인 p.2 기준이다. 연구 질문은 전극의 전력 성능에 영향을 주는 내부저항의 **분리**이지 입자 역학이나 기공 경로의 영상 재구성이 아니다.

## 3. 핵심 수치

### 3-1. 원통 기공 TLM — 무엇이 분포하고 무엇이 직렬인가

[인쇄 p.2–3 식 (1)–(6), p.4 Fig. 3, p.7 기호표] 반지름 \(r\), 길이 \(L\)인 기공에서 축 방향 단위 길이당 이온저항은 \(q=R_{\rm ion,L}=\rho/(\pi r^2)\) [Ω cm⁻¹]이다. \(\rho\)는 액체 비저항 [Ω cm]. 기공 벽의 단위 면적당 이중층 용량은 \(C_{\rm dl,A}\) [F cm⁻²], 전하이동저항은 \(R_{\rm ct,A}\) [Ω cm²]다. \(P=2\pi r\)를 둘레로 쓰면 다음은 원문 두 식을 같은 표기로 쓴 것이다.

| 벽의 조건 | 기공 한 개의 임피던스 \(Z_p\) | 대응 회로 |
|---|---|---|
| 비패러데이·차단, 식 (1) | \(\displaystyle \sqrt{\frac{q}{j\omega C_{\rm dl,A}P}}\coth\!\left(L\sqrt{q\,j\omega C_{\rm dl,A}P}\right)\) | 축 방향 \(q\)에 벽의 이중층 용량이 길이 전체에 걸쳐 분포 |
| 패러데이, 식 (4) | \(\displaystyle \sqrt{\frac{qR_{\rm ct,A}}{(1+j\omega R_{\rm ct,A}C_{\rm dl,A})P}}\coth\!\left(L\sqrt{\frac{q(1+j\omega R_{\rm ct,A}C_{\rm dl,A})P}{R_{\rm ct,A}}}\right)\) | 같은 이온 경로, 각 벽 요소는 \(R_{\rm ct,A}\parallel C_{\rm dl,A}\) |

- 기공 하나의 총량: \(R_{\rm ion,p}=qL,\ R_{\rm ct,p}=R_{\rm ct,A}/(PL),\ C_{\rm dl,p}=C_{\rm dl,A}PL\). 병렬 기공이면 저항은 병렬 합성, 용량은 합산한다. \(R_{\rm sol}=\rho\ell/S\)는 기공 밖 직렬항으로, \(S\)는 전극 면적, \(\ell\)은 외부 전해액의 특성 이동 거리다. [인쇄 p.6 식 (7), p.7; \(n\)의 면적 기준 주의는 §11]
- 차단 저주파: \(\displaystyle Z_p\simeq 1/(j\omega C_{\rm dl,p})+R_{\rm ion,p}/3\). 따라서 \(Z'\to R_{\rm ion,p}/3\), 용량성 허수부의 **크기**는 \(1/(\omega C_{\rm dl,p})\). 고주파에는 실수부와 음의 허수부 크기가 비슷한 45° 가지가 나타난다. [인쇄 p.2–3 식 (1)–(3); 부호는 §11]
- 반응 저주파: 저자는 \(Z'\to R_{\rm ion}/3+R_{\rm ct},\ Z''\to0\)로 읽는다. [인쇄 p.3 식 (5)–(6)] Fig. 3, Fig. 5의 가로 화살표가 이 분해다. **식 (5)는 식 (4)의 임의 저항비에서의 정확한 항등식은 아니다**(§11). 큰 \(R_{\rm ct,A}\)에서는 관측 주파수 안의 응답이 차단형에 가까워진다.
- \(\displaystyle R_{\rm ion}/R_{\rm sol}=[S/(n\pi r^2)](L/\ell)\). [인쇄 p.6 식 (7)] 같은 전해액이어도 외부와 기공 안의 유효 단면·길이가 다르면 저항은 다르다. 국소 \(q,R_{\rm ct,A}\)와 기공 수·반지름을 고정하고 \(L\)을 늘리면 \(R_{\rm ion}\propto L,\ R_{\rm ct}\propto1/L\). [인쇄 p.6–7] **두꺼운 전극에서 기공 저항이 지배할 수 있다는 예측**이지 두께 시리즈의 측정 결과가 아니다.

### 3-2. 모의 스펙트럼과 실험 스펙트럼 — Fig. 3과 Fig. 5는 단위부터 다르다

**Fig. 3 [인쇄 p.4 캡션·그림].** 모의 기공 \(L=1\) cm, \(r=0.5\) cm, 면적당 용량 \(0.1\ \mathrm{mF\,cm^{-2}}\), \(q=100\ \Omega\,\mathrm{cm^{-1}}\); (a) 차단, (b) \(R_{\rm ct,A}=300\), (c) \(3000\ \Omega\,\mathrm{cm^2}\). 주파수 100 kHz–100 mHz. 이 길이와 반지름은 **그림 계산용**이지 전극 치수나 SEM 기공 크기가 아니다.

| Fig. 3 계열 | 특징점 [판독 p.4 Fig. 3, 가로·세로 주눈금 50 Ω 사이 선형 보간; 아래 좌표는 \((Z',Z'')\), Ω] |
|---|---|
| (a) 차단 | 원점 부근에서 공통 사선으로 출발, \(Z''\approx-50\)에서 \(Z'\approx32\pm3\), \(-150\)에서 \(33\pm2\)의 수직선. [카드 산술] \(qL/3=100/3=33.3\ \Omega\). |
| (b) 반응 | 사선 뒤 넓은 호, 꼭대기 \((80\pm4,-50\pm2)\), 저주파 실수축 끝 \((127\pm2,0\pm2)\). 반원 오른쪽 끝의 \(Z'\) 전체를 \(R_{\rm ct}\)로 읽지 않는다. |
| (c) 큰 반응저항 | 고주파에는 (a)와 겹치나 \(Z''\approx-100\)에서 \(Z'\approx44\pm3\), \(-190\)에서 \(73\pm4\)로 오른쪽에 벌어진다. 표시 창 안에 반원 끝이 없다. |

**Fig. 5 [인쇄 p.5].** 20 °C, 같은 전해액에서 □는 SOC 0%, ○는 SOC 50%; 실선은 각각 식 (1), (4)의 최적 피팅. 단위는 양축 모두 Ω cm²다.

| Fig. 5에서 읽는 자리 | 값과 뜻 |
|---|---|
| 공통 고주파 절편 → 차단 가지의 실수축 기준선 | [판독 p.5 Fig. 5] \(Z'_{\rm HF}\approx3.0\pm0.3\), 점선 기준 \(Z'\approx6.5\pm0.3\ \Omega\,\mathrm{cm^2}\) (주도 가로 눈금 0–10, 삽도 0–5–10). [카드 산술] 그림 좌표계의 \(R_{\rm ion}/3\approx6.5-3.0=3.5\pm0.6\), 따라서 \(R_{\rm ion}\approx10.5\pm1.8\ \Omega\,\mathrm{cm^2}\). 단전극으로 환산하기 전 그림상의 폭이다. |
| □ 차단 저주파 가지 | [판독 p.5 Fig. 5] \(Z''\approx-10,-30\)에서 \(Z'\approx6.7,8.0\ \Omega\,\mathrm{cm^2}\) (각 ±0.4; 세로 눈금 10). 가지가 조금 기운다. 마지막 점의 \(Z'\) 대신 저자의 기준선 또는 TLM 피팅을 쓰는 이유다. |
| ○ 반응 호 | [판독 p.5 Fig. 5] 꼭대기 \((19.5\pm0.8,-10.7\pm0.5)\); 실측 저주파 끝은 약 \((30\pm0.5,-5\pm1)\), 실선의 축 절편은 \(30.5\pm0.5\ \Omega\,\mathrm{cm^2}\) (주눈금 10). 끝점 주파수 **0.1 Hz** [인쇄 그림]. [카드 산술] 그림의 \(R_{\rm ct}\) 폭 \(\approx30.5-6.5=24\pm1\ \Omega\,\mathrm{cm^2}\). 측정이 닿은 점과 외삽 절편은 다르다. |
| 삽도 | [인쇄 p.5 본문·그림] 약 20 Hz보다 높은 영역이 거의 중첩. [판독 Fig. 5 삽도] 두 곡선은 \(Z'\approx3\)에서 시작, \(5\)–\(6\) 부근까지 가깝고, \(Z''\approx-10\)에서는 □의 \(Z'\approx7\), ○의 \(Z'\approx14\ \Omega\,\mathrm{cm^2}\) (±1; 눈금 5). |

### 3-3. 온도를 바꾼 차단·반응 대조 — Fig. 6–7

**Fig. 6, SOC 0%.** 낮은 온도일수록 고주파 절편이 오른쪽으로 가고 사선 구간의 가로 폭이 커진다. 저주파 가지는 계속 가파르다. 전이점에 저자가 붙인 주파수는 모두 약 **20 Hz** [인쇄 p.5]. 아래는 **온도별 저항 피팅표가 아니라 곡선 위치**다.

| 온도 [인쇄 p.5 Fig. 6 범례] | 고주파 시작 \(Z'\) | 20 Hz 화살표 부근 \(Z'\) | \(Z''=-15\) 부근의 \(Z'\) |
|---|---:|---:|---:|
| 10 °C | ≈3.9 | ≈7.0 | ≈8.7 |
| 20 °C | ≈3.1 | ≈5.9 | ≈7.2 |
| 30 °C | ≈2.7 | ≈5.0 | ≈6.2 |
| 40 °C | ≈2.4 | ≈4.3 | ≈5.6 |
| 60 °C | ≈2.1 | ≈3.7 | ≈4.7 |

[판독 p.5 Fig. 6] Ω cm². \(Z'\) 눈금 0·5·10, \(Z''\) 눈금 0·−5·−10·−15 사이 보간. 시작·윗변 ±0.3, 화살표는 선이 겹쳐 ±0.5. 맨 오른쪽 열은 고정 허수부에서의 단면이지 저주파 극한값이 아니다. 저자는 전이 주파수가 비슷한 것을 수송 특성시간의 온도 변화가 작다는 뜻으로 해석한다. **본문은 “between 20 and 60°C”, 범례에는 10 °C도 있다.**

**Fig. 7, SOC 50%.** 저온에서는 호가 커지고 실측 주파수 하한에서도 실수축에 닿지 않는다. 고온에서는 호가 작아져 저주파 꼬리가 보인다.

| 온도 [인쇄 p.5 Fig. 7] | 고주파 시작 \(Z'\); 호와 끝의 특징 [판독, Ω cm²] |
|---|---|
| 10 °C | \(Z'\approx4\); 꼭대기 \((35.5\pm1,-25.5\pm1)\), 측정 끝 \((60.5\pm1,-15\pm1)\). 꼭대기 부근에 **0.5 Hz**가 인쇄되어 있다. |
| 20 °C | \(Z'\approx3\); 꼭대기 \((19\pm1,-10.5\pm0.7)\), 끝 \((30.5\pm1,-4.5\pm0.8)\). Fig. 5의 반응 호와 같은 규모. |
| 30 °C | \(Z'\approx2.7\); 삽도 꼭대기 \((9.8\pm0.6,-4.7\pm0.4)\), 오른쪽 \(Z'\approx15.5\)에서 굽어 끝 \(Z'\approx16.2\pm0.5\). |
| 40 °C | \(Z'\approx2.4\); 삽도 호 꼭대기 약 \((6.5\pm0.8,-2.3\pm0.5)\), \(Z'\approx9\)에서 꺾인 뒤 끝 \(Z'\approx10\pm0.5\). |
| 60 °C | \(Z'\approx2\); 가장 작은 호와 되꺾이는 가지가 삽도 \(Z'\approx3\)–\(5.5,\ |Z''|\lesssim2\) 부근에 모인다(±0.7, 다른 기호와 중첩). 큰 호처럼 좌우 축 절편 두 개를 정밀하게 읽을 수 없다. |

[판독 p.5 Fig. 7] 주도 눈금 10, 삽도 5 사이 보간; 고주파 시작은 ±0.5. [인쇄] 주도 표기 1·0.5 Hz, 삽도 표기 38·7·2.6 Hz. 저자는 **30 °C 초과, 100 mHz–1 Hz**의 아주 낮은 주파수에서 나타나는 사선을 활물질 내부의 장거리 반무한 확산에 배정한다(p.5). **고주파 45°는 기공 전송선, 이 저주파 45°는 고체 내 확산이라는 해석**이다. 기울기만 보고 둘 다 \(R_{\rm ion}\)에 넣으면 안 된다.

### 3-4. 활성화 에너지 — 절대 저항이 달라도 기울기는 비슷할 수 있다

[인쇄 p.6 식 (8)] \(\displaystyle 1/R_x=A\exp[-E_a/(RT)]\). Fig. 8의 세로축은 저항이 아니라 **면적저항의 역수**(Ω⁻¹ cm⁻², 로그), 가로축은 \(1000/T\) (K⁻¹)다. 선의 기울기와 저항 크기의 순위를 구별한다.

| 성분 | \(E_a\) (kJ mol⁻¹) [인쇄 p.6 Table I] | Fig. 8의 \(1/R_x\), 따뜻한 쪽 → 중간 → 찬 쪽 [판독] |
|---|---:|---|
| \(R_e\) | **0.84** | ≈14 → 13 → 12; 거의 수평, 이 셀에서 전자 경로 저항이 작음 |
| \(R_{\rm sol}\) | **14.9** | ≈1.0 → 0.6 → 0.14 |
| \(R_{\rm ion}\) | **16.3** | ≈0.36 → 0.20 → 0.04; \(1/R_{\rm sol}\)보다 작으므로 **저항은 더 큼** |
| \(R_{\rm ct}\) | **57.6** | ≈1.9 → 0.08 → \(9\times10^{-4}\); 가장 가파르고 저온에서 저항 지배 |

[판독 p.6 Fig. 8] 각 열은 아래 축 \(1000/T\approx3.00,\ 3.41,\ 4.11\)에서 기호 중심을 읽은 값이다. 가로 눈금 0.5, 세로는 인접한 10배 눈금 사이 로그 보간, 약 ±0.08 decade(겹친 점 ±0.1 decade). 직선과 개별 점에는 차이가 있다. **교차 온도 34.8 °C**(\(R_{\rm ct}=R_{\rm ion}\)), **56.2 °C**(\(R_{\rm ct}=R_{\rm sol}\))는 [인쇄 Fig. 8] 피팅선의 표기다.

**관측:** \(R_{\rm ion}>R_{\rm sol}\)이지만 활성화 에너지는 비슷하고, 별도로 구한 벌크 전해액 전도도의 활성화 에너지도 **16 kJ mol⁻¹**이다 [인쇄 p.6]. **저자 해석:** 기공 안팎 모두 액상 전도이며, 두 활성화 에너지의 일치는 벌크 전해액과 기공 안 전해액 사이 경계의 운동학 장벽이 거의 없음을 뜻한다 (“nearly energy-free kinetic barrier”, p.6). 큰 \(E_{a,\rm ct}\)는 고체/액체 계면에서의 탈용매화 영향과 부합한다. **한계:** 비슷한 기울기가 같은 저항·같은 유효 단면·같은 tortuosity를 뜻하지 않는다. 탈용매화도 이 실험에서 직접 관측한 분자 사건은 아니다.

## 4. ★ 방법

### 4-1. 시편·장치·셀 조립

| 항목 | 원문 조건 |
|---|---|
| 양극 | [인쇄 p.4 Experimental Methods] 공침한 \(\mathrm{LiNi_{0.75}Co_{0.15}Al_{0.05}Mg_{0.05}O_2}\), 도전재 carbon black, 결착재 PVDF(Kureha Corp. Japan)를 **85:10:5 질량비**로 NMP에 분산, Al foil에 코팅. 양극 활물질 전형적 로딩 **7.0 mg cm⁻²**. |
| 음극·건조 | [인쇄 p.4] graphite:PVDF **90:10 질량비**, Cu foil, 음극 활물질 로딩 **5.0 mg cm⁻²**. 양·음극 모두 진공 **120 °C, 적어도 10 h** 건조. 흑연에서는 SEI가 계면 응답을 복잡하게 해 이 연구의 상세 EIS 대상은 양극으로 정했다. |
| 액상·분리막·셀 | [인쇄 p.4] **1.0 M LiPF₆**, EC/DMC/EMC **30/40/30 부피비**, 미세다공성 polypropylene film, Ar drybox에서 laminate-type pouch cell 조립. |
| 전극 표면 | [인쇄 p.4, Fig. 4] Hitachi S-4300 SEM. (a) 스케일 바 **10 µm**, (b) **200 nm**. 큰 활물질 입자 사이의 빈 곳과 미세 carbon black 입자가 만드는 구조가 함께 보인다. 스케일 바는 평균 입경이나 원통 기공 반지름이 아니다. |
| 임피던스 | [인쇄 p.4] **Solatron 1260/1286**(원문 철자), 개회로 전위, **100 kHz–100 mHz**, 섭동 **10 mV peak-to-peak**, 측정 범위 **−30~60 °C**. 온도별 Nyquist 선도의 표시 범위와 전체 Arrhenius 범위는 다르다. |
| 실측 치수·기계 경계 | 전극 면적·두께, 분리막 두께, foil 두께, 스택 압력·구속력 [미확인]. 금형·충전 높이·롤 지름·벽 마찰 시편은 이 실험의 장치가 아니다. |

### 4-2. 같은 양극으로 세 가지 기여를 가르는 순서

1. **상대전극 배제.** 양극–Li 셀에서는 \(Z_++Z_{\rm Li}\)라서 Li 금속 응답이 남는다. 같은 전위의 같은 전극 두 장을 쓰면 전극 부분이 \(2Z_+\)다. [인쇄 p.2–3 Fig. 2(a–c)] 전극 두 장 사이의 전해액 직렬항이 사라진다는 말은 아니다.
2. **전자저항 대조.** 동일 전극을 분리막 없이 직접 접촉시켜 전기적으로 비차단인 셀을 만든다(Fig. 2b). 여기서 \(R_e\)를 별도 측정한다. 나머지 세 저항과 함께 단일 스펙트럼에서 자유롭게 네 개를 맞춘 것이 아니다. [인쇄 p.4, p.6]
3. **차단 측정.** PP 분리막을 둔 동일 양극, SOC 0%. 이 조건에서 저주파 가지가 거의 수직이고 삽입 반응 호가 보이지 않아 비패러데이 TLM을 쓴다. 분리막은 양극끼리의 **전자 접촉**을 막고, SOC는 **계면의 패러데이 반응**을 가르는 조건이다. “차단”이 기공 속 이온이 움직이지 않는다는 뜻은 아니다. [인쇄 p.4–5 Fig. 5(a)]
4. **반응 측정.** 먼저 양극–음극 셀을 **4.1–3.0 V**, **0.05 mA cm⁻²**에서 적어도 한 번 사이클한 뒤 **3.685 V, 추가 2 h** 유지해 SOC 50%를 설정한다. 이 셀에서 취한 같은 상태의 양극으로 대칭 셀을 재조립한다. 이 전압은 **원래 양극–음극 셀 전압**이다. [인쇄 p.4; Fig. 2c, Fig. 5(b)]
5. **검증 범위.** 식 (1), (4) 실선과 측정점을 겹쳐 형상·주파수 영역을 비교하고 \(1/R_x\)의 온도 기울기를 벌크 전도와 대조했다. 반응 유무에 따른 공통 가지의 재현이 분리의 실험 근거다. 피팅 목적함수·가중치·신뢰구간, 반복 셀 수, 독립 tortuosity 측정과의 일치도는 [미확인].

### 4-3. 이 묶음의 네 질문 (i)–(iv)

| 질문 | 답 · 가장 가까운 원문 문장 |
|---|---|
| (i) DEM의 단단한 구·점접촉 한계를 직접 말했나? | **없음.** “TLM for cylindrical pores is applied either to estimate Nyquist plot profiles or to find individual internal resistances by experimental data fitting.” (p.2) 모델 객체는 입자가 아니라 기공의 분포 임피던스다. DEM 한계의 인용 근거로 쓰지 않는다. |
| (ii) 소성·큰 변형을 넣기 어려운 이유, 우회, 비용은? | **없음.** “The SEM images of the electrode indicate that heterogeneous porous structures are formed by mainly active material (Fig. 4a) or carbon black (Fig. 4b) particles.” (p.4) 이 불균질 구조의 **전기 응답**을 원통 TLM으로 나타낸 것이지 입자 변형을 계산한 것이 아니다. 접촉 법칙·입자 수·격자·시간적분·비용·역학 보정값 없음. |
| (iii) 2D인가 3D인가, 차원 전이의 근거는? | **실제 공간 전극 + 원통 축을 따라 분포시킨 1차원 전송선.** “In the case of a non-faradaic process, the overall impedance is expressed as Equation (1).” (p.2) 원통의 단면·둘레를 해석식에 넣는다. Fig. 4는 표면 SEM, Fig. 5–7은 임피던스 평면이다. 2D 입자 계산이나 3D 복원·차원 전이는 없다. |
| (iv) 탈압·되돌아옴을 다뤘나? | **없음.** “AC impedance measurements (Solatron 1260/1286) were performed at open circuit potential.” (p.4) 개회로는 전기적 경계 조건이다. 누른 채·뺀 뒤의 역학 상태를 특정하지 않는다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.2 집전체–복합 양극–전해액에서 \(R_e,R_{\rm ct},R_{\rm ion},R_{\rm sol}\)의 위치 | 전도상 내부 경로와 계면 반응을 별도 항으로 정의 |
| Fig. 2 · `fig_2.png` | p.3 (a) 비대칭, (b) 분리막 없는 동일 전극 직접 접촉, (c) 전위를 맞춘 분리형 대칭 셀 | 전자저항 대조와 두 전극 직렬 계수 |
| Fig. 3 · `fig_3.png` | p.4 모의 차단·반응 스펙트럼, 이중층과 병렬 전하이동 가지, \(R_{\rm ion}/3\) 도해 | 해석해의 단위 시험; 표시된 Fig. 3 기하를 실제 전극에 대입하지 않음 |
| Fig. 4 · `fig_4.png` | p.4 두 배율의 양극 표면 SEM | 균일 원통 근사의 구조적 한계; 사진에서 3D \(\tau_e\) 추출 불가 |
| Fig. 5 · `fig_5.png` | p.5 20 °C, SOC별 측정점과 피팅선, 고주파 중첩 삽도 | \(R_{\rm sol}\) 절편·\(R_{\rm ion}/3\) 폭·반응 호 구별 |
| Fig. 6 · `fig_6.png` | p.5 SOC 0%, 온도별 사선–수직선과 20 Hz 표기 | 차단성 확인과 외부 직렬항 분리 |
| Fig. 7 · `fig_7.png` | p.5 SOC 50%, 온도별 호·고온 저주파 꼬리 | 기공 사선과 고체 확산 사선을 주파수로 구별 |
| Fig. 8 · `fig_8.png` | p.6 네 저항 **역수**의 Arrhenius 선도, 교차 온도 | 값의 순위·활성화 에너지·단전극 정규화를 따로 확인 |

## 6. Post-processing ★

### 6-1. 실측 셀에서 단전극 기공저항으로

**먼저 축의 단위를 적는다.** \(Z\)[Ω]와 \(ZS\)[Ω cm²]를 구별하고, 피팅 대상이 셀 전체인지 한 전극 몫인지 기록한다. [카드 산술; 근거 p.3 Fig. 2·식 (2), p.5 Fig. 5] 이상적 차단 셀에서 두 전극이 동일하고 공통 직렬항이 \(R_s\)라면
\[
Z_{\rm cell}=R_s+2Z_{\rm el},\qquad
\Delta Z'_{\rm cell}=Z'_{\rm LF,extr}-Z'_{\rm HF}
=\frac{2R_{\rm ion,el}}{3}.
\]
따라서 **셀 전체 Ω 축**에서 읽은 폭이면 \(R_{\rm ion,el}=3\Delta Z'_{\rm cell}/2\) [Ω]. **셀 전체 면적저항 축**이면 \(ASR_{\rm ion,el}=3\Delta(Z'S)_{\rm cell}/2\) [Ω cm²]. 이미 단전극 몫이면 \(3\Delta\)만 취한다. 이미 \(R_{\rm ion}\)으로 피팅해 둔 값에는 3을 다시 곱하지 않는다.

[카드 산술] Fig. 5의 폭 \(3.5\pm0.6\ \Omega\,\mathrm{cm^2}\)가 셀 전체 기준이라는 **조건 아래에서만**, 한 전극은 \(3(3.5)/2\approx5.3\pm0.9\ \Omega\,\mathrm{cm^2}\)다. Fig. 8의 같은 온도 부근 역수로부터 얻는 규모 \(1/0.20\approx5\ \Omega\,\mathrm{cm^2}\)와 부합한다(§3-4). 이는 정규화를 검산하는 방법이지 저자가 모든 그림에 적용한 나눗셈 절차를 명시했다는 증거는 아니다.

### 6-2. 단전극 기공저항에서 J 절 \(\tau_e\)로 (꼴 = 우리 tau2)

[카드 산술; 원문 출발점 p.6 식 (7), p.7 기호표] 두께 방향의 **한 장** 전극 두께를 \(h\), 기하학적 단면적을 \(S\), 동일 온도·조성 벌크 전해액 전도도를 \(\sigma_0=1/\rho\), 전해액 체적분율을 \(\phi\)로 정의한다.
\[
ASR_{\rm ion,el}=S R_{\rm ion,el},\qquad
\sigma_{\rm eff}=\frac{h}{ASR_{\rm ion,el}},\qquad
\underbrace{\frac{\sigma_0}{\sigma_{\rm eff}}}_{\text{벌크 대비 저항 배율}}
=\frac{\sigma_0 ASR_{\rm ion,el}}{h},\qquad
\boxed{\tau_e=\phi\,\frac{\sigma_0 ASR_{\rm ion,el}}{h}} .
\]
\(h\)[cm], \(ASR\)[Ω cm²]이면 \(\sigma_{\rm eff}\)[S cm⁻¹], \(\tau_e\)는 무차원이다. \(R_{\rm ion}\)은 **저항**, \(ASR_{\rm ion}/h\)는 **유효 비저항**, \(\sigma_0/\sigma_{\rm eff}\)는 **분율 효과까지 포함한 비**, \(\tau_e\)는 그 비에서 분율 효과를 구별한 값으로 J 절 **\(\tau_e\)** 행 (차단 대칭셀 EIS-TLM 의 electrode tortuosity factor) 에 들어간다. 식 꼴은 우리 **tau2** (수송 tortuosity · \(\phi\sigma_0/\sigma_{\rm eff}\)) 와 같지만 규약표는 둘을 다른 양으로 둔다 — 차단 저주파 극한 \(R_{\rm ion}/3\)에서 온 값이라 균질 1D 일 때만 관통 수송값과 같다 (J 절 메모). 기하학적 경로 길이비를 따로 잰 것이 아니며, 어느 값의 제곱근도 이 카드의 \(\tau_e\)가 아니다.

**직선 관다발 검산.** [카드 산술] 총면적 \(S\)에 같은 직선 관 \(N\)개가 두께 전체를 관통한다고 놓으면 \(L=h,\ \phi=N\pi r^2/S\), \(R_{\rm ion}=\rho h/(N\pi r^2)\). 따라서 \(\sigma_{\rm eff}=\phi\sigma_0,\ \tau_e=1\). **이 1은 가정한 관다발의 결과이지 실험 양극의 값이 아니다.** 실제 전극에서 \(R_{\rm ion}\)은 경로 굴곡·협착·연결 단면 감소를 함께 반영할 수 있다.

**식 (7)을 곧바로 \(\tau_e\)라 부를 수 없는 이유.** 균일 액체층의 \(R_{\rm sol}=\rho\ell/S\)가 독립적으로 확보되고 면적과 단전극 기준이 같을 때에만 \(\tau_e=\phi(R_{\rm ion}/R_{\rm sol})(\ell/h)\)로 다시 쓸 수 있다 [카드 산술]. 분리막을 낀 셀의 고주파 절편 하나만으로 순수 액체의 \(\sigma_0\)와 \(\ell\)을 각각 알아낸 것은 아니다. 이 EIS는 전해액의 이온전도를 보는 것으로 Li⁺만의 이동도나 전달수를 따로 주지도 않는다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 논문 쪽 비교 항목 | 값 · 조건 · 위치 |
|---|---|
| 수송 관측량 | 동일 양극 대칭 셀, 기공 내 **액상** 이온저항. 차단 시 실수축 폭 \(R_{\rm ion}/3\), 반응 시 저주파에 \(R_{\rm ct}\) 기여 [인쇄 p.3 식 (2)·(5), p.5 Fig. 5]. |
| 수송/반응 분리 대조 | \(E_{a,\rm sol}=14.9,\ E_{a,\rm ion}=16.3,\ E_{a,\rm ct}=57.6\ \mathrm{kJ\,mol^{-1}}\), 1.0 M LiPF₆ 탄산염 액상·LiNiO₂계 양극 [인쇄 p.4, p.6 Table I]. |
| 거리와 단면 | 식 (7)과 기호표는 \(R_{\rm ion}/R_{\rm sol}\)을 길이비·단면비와 연결 [인쇄 p.6–7]. 실제 전극의 \(\phi,h,\tau_e\) 수치 [미확인]. |
| 기계·기공 조건 | 가압·탈압·체적 기공률·Heckel·입자 접촉망·소성 변형·응력장 측정 없음. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 가져갈 것 | 한계·비교의 자리 |
|---|---|---|
| **단계 0** | 결과 전에 수송 관측량의 분모를 고정한다. 전도상, 두께 방향, 한 전극 두께, 기하 면적, 벌크 기준 온도, 셀/단전극 계수를 기록한다(§6). | **기공률을 세는 연산자는 제공하지 않는다.** 액상 전극의 전해액 분율과 고체 복합체의 SE 분율·빈 기공률을 같은 열에 쓰지 않는다. |
| **단계 7** | 형상 계산 뒤 얻은 유효전도도를 실험과 견줄 때, 기공/전도상 내부 저항과 계면·셀 외부 직렬저항이 섞이지 않았는지 확인한다. Fig. 5는 차단–반응 짝을 쓴 사례다. | 형상·피복·방향별 수송장·퍼콜레이션이나 입자 접촉저항을 복원하지 않았다. |
| **후보 D0 · 결과 전 대조 항목** | DEM 접촉망에서 계산한 수송에도 **어느 상의 어느 방향 전도도인지**, 전극 전체 유효값인지 계면을 포함한 셀 값인지 표시한다. 실험에서 분리된 양과 대응시키는 절차만 가져온다. | 이 논문의 액상 \(R_{\rm ion}\)은 고체–고체 접촉망의 검증 숫자가 아니다. 적절한 동종 실험이 있을 때 각 모델을 실험과 독립 대조한다. |
| **흐름 밖: 다공 전극 EIS** | 동일 전위 대칭 셀·차단 조건·온도별 \(1/R\) 기울기를 조합한다. 하나의 반원 피팅만으로 “계면저항”을 배정하는 것보다 반응 유무를 구별할 수 있다. | 이 양극의 SOC 0%가 차단이었다는 사실을 다른 재료·SOC까지 일반화하지 않는다. |
| **단계 1·2·3·4·5·6; 후보 A′-0·A·A′·B·C·C′·M0; U0–U6; 조건 R1–R7** | **없음.** | 입자 해석·메모리·강체 결합·마찰·분리·재밍·항복 보정·소성 형상·탈압·파괴·해상도 시험의 근거가 없다. |

**랩 기준과 나란히 놓을 값:** 우리 순수 SE 기공률 **10–13%**, LPSCl 진밀도 **1.64 g/cm³**는 고정 기준([B])이다. 원문에는 같은 조건의 기공률·진밀도가 없다. 우리 DEM **18배 연화, \(E_{\rm eff}=1.35\) GPa, Heckel \(P_y=138\) MPa**와 MPM **\(E=1.53\) GPa, \(\sigma_y=0.30\) GPa, \(\nu=0.49\)**([B])에 대응하는 문헌 역학값도 없다. DEM 연화는 재배열·입계 미끄럼·미세 파괴 등 생략한 기전을 합친 유효값이지 물성 영률이 아니다.

**분업 판정:** 원문은 DEM의 접촉망·충전·힘 사슬·파괴도, MPM의 소성 형상·부피 보존 기공 채움·응력장도, 양쪽의 기공률–압력·Heckel 곡선도 갖지 않는다. 갖춘 것은 **구조의 수송 응답을 전기 실험에서 분리하는 쪽**이다. DEM과 MPM은 각각 실험에만 맞춘다. 그 뒤 두 모델 결과의 일치는 교차검증, 차이는 모델 한계의 정량이다.

## 9. 적용 인사이트

1. **J 절에는 값이 아니라 변환열을 넣는다.** `차단 가로 폭 → 셀/단전극 환산 → 단전극 ASR_ion → σ_eff → φσ₀/σ_eff`. 분리막·공통 직렬항과 \(R_{\rm ct}\)는 이 열에 넣지 않는다. 입력이 없으면 \(\tau_e\) 칸을 비워 둔다(§6).
2. **기공 TLM 구현은 직선 관으로 시험한다.** 먼저 Fig. 3(a)의 \(qL/3\)과 차단 수직선을 재현하고, 유한 \(R_{\rm ct,A}\)에서는 식 (4) 자체와 대조한다. 식 (5)를 모든 저항비의 정확한 해로 쓰지 않는다(§11).
3. **동일 재료에서 반응만 바꾼 짝을 둔다.** 공통 고주파 경로가 남는지, 저주파만 달라지는지 확인한다. 차단이 불완전하면 마지막 점으로 \(R_{\rm ion}\)을 정하지 말고 누설·확산이 보이는 주파수를 표시한다(Fig. 5–7).
4. **기울기와 배율을 따로 보고한다.** \(E_{a,\rm ion}\simeq E_{a,\rm sol}\)은 비슷한 수송 과정의 근거다. 저항비 자체에는 길이·단면 효과가 남는다(Fig. 8, 식 (7)). 온도 기울기만으로 굴곡도나 계면 장벽을 수치 확정하지 않는다.

## 10. 인용 가능 문장

아래 영어는 원문 문장 또는 그 연속 구절이다. 관측, 방법, 저자의 해석·전망을 구별해 인용한다.

| 용도 | 원문 · 위치 |
|---|---|
| 목적 | “The purpose of this study was to understand the electrochemical behavior of the interface between porous electrodes and electrolytes of lithium-ion batteries.” (p.2 초록) |
| 방법의 새로움 | “We propose a new analytical approach that is a combination of the transmission line model theory for cylindrical pores and electrochemical impedance spectroscopy using symmetric cells.” (p.2 초록) |
| 분리의 필요 | “When charge transfer reaction occurs, the charge-transfer resistance has been often interpreted to include the ionic resistance in pores.” (p.2) |
| 동일 전위 조건 | “In the EIS-SC technique, two identical electrodes are prepared at the same potential before measurement and used as both electrodes in the symmetric cell.” (p.2) |
| 모형의 범위 | “TLM for cylindrical pores is applied either to estimate Nyquist plot profiles or to find individual internal resistances by experimental data fitting.” (p.2) |
| 반응형 이론 선도 | “At high frequencies, the plots display linear behavior with a 45-degree slope, and show semi-circle behavior in the low frequency region.” (p.3) |
| 전자저항 셀 | “two identical electrodes were assembled in direct contact (e.g., positive-positive electrodes) without the separator (electrically non-blocking condition).” (p.4) |
| 기공저항 셀 | “identical electrodes were assembled with the polypropylene separator (electrically blocking condition).” (p.4) |
| SOC 준비 | “The symmetric cells were then prepared with electrodes taken from this cell.” (p.4, SOC 설정 후) |
| 섭동·온도 | “The frequency was varied from 100 kHz to 100 mHz with a perturbation amplitude of 10 mV (peak to peak), while the measurements were performed between −30 and 60°C.” (p.4) |
| 차단 관측 | “The imaginary part of the impedance increases at low frequencies and the plot approaches a vertical line, which indicates typical electrical blocking behavior.” (p.4) |
| 차단 해석 | “This behavior suggests that only the formation of an electrical double layer occurs.” (p.4) |
| 한계 | “At low frequencies, the Nyquist plot does not behave as a perfectly vertical line.” (p.4–5) |
| 가능한 원인 | “This may be due to a small leakage current.” (p.5) |
| SOC 비교 관측 | “The overlap of the Nyquist plots in the high frequency region for SOC = 0 and 50% is an interesting and important experimental result.” (p.5) |
| 온도별 관측 | “The semi-circle in the low frequency region, which corresponds to Rct, becomes larger with decreasing temperature.” (p.5; 기호는 평문 표기) |
| 저주파 꼬리 해석 | “This straight line at very low frequencies corresponds to typical semi-infinite diffusion for long-range ionic diffusion in the bulk of active-electrode materials.” (p.5) |
| 기하 해석 | “This relationship strongly depends on the ratio of the distance of lithium ion movement to the contact area.” (p.6 식 (7) 뒤) |
| 온도 기울기 해석 | “Although the individual resistances are different, the concordance of the activation energies for these resistances implies analogous kinetic processes.” (p.6) |
| 계면 해석 | “Thus, a higher kinetic barrier exists at the solid/liquid interface than exists for moving from the electrolyte bulk to electrolyte inside the pore.” (p.6) |
| 두꺼운 전극: 후속 과제 | “Such effects on the thick electrode will be discussed in detail in subsequent reports.” (p.6) |

## 11. 주의/한계

**원문 내부 불일치·근사의 범위**

- **식 (4)와 식 (5).** [카드 산술 p.3] 균일 단일 기공에서 식 (4)의 정확한 DC 극한은 \(Z'(0)=\sqrt{R_{\rm ion}R_{\rm ct}}\coth\sqrt{R_{\rm ion}/R_{\rm ct}}\)다. 이를 전개하면 \(R_{\rm ct}+R_{\rm ion}/3-R_{\rm ion}^2/(45R_{\rm ct})+\cdots\). 따라서 저자가 식 (5)에 등호로 쓴 앞 두 항은 \(R_{\rm ion}/R_{\rm ct}\)가 작을 때의 근사다. Fig. 3(b)의 인쇄 입력으로 \(R_{\rm ion}=100\ \Omega,\ R_{\rm ct}=300/(2\pi\times0.5\times1)=95.5\ \Omega\); 식 (4)는 **126.7 Ω**, 식 (5)는 **128.8 Ω**다. 차단 식 (2)의 \(1/3\) 극한은 이 문제와 별개다.
- **허수부 부호.** 식 (3)은 \(+1/(\omega C_{\rm dl})\)로 인쇄되어 있으나 식 (1)의 \(j\omega\) 관례에서 \(1/(j\omega C)=-j/(\omega C)\); Fig. 3, Fig. 5–7의 \(Z''\) 눈금도 위로 갈수록 음수다. 식 (3)의 양수는 용량성 허수부의 **크기**로 읽었다. [인쇄 p.2–5; 카드 산술]
- **면적 정규화와 기호.** p.7은 \(n\)을 “number of pores per unit electrode surface area”라 하고 \(R_{\rm ion}=qL/n\)을 Ω로 적는다. \(n\)[cm⁻²]이면 \(qL/n\)은 Ω cm²이고, 식 (7)의 \(S/(n\pi r^2)\)도 무차원이 되지 않는다. [카드 산술 p.6–7] 전체 기공 수 \(N=nS\)를 쓰거나 단위 면적 기준을 일관되게 쓰면 해소된다. 또 p.6은 \(R_{\rm ion,L},R_{\rm ct,A}\)를 함께 “resistance per unit area”라 부르지만 전자는 단위 **길이당** Ω cm⁻¹이다. Fig. 3 캡션의 \(C_{\rm dl}=0.1\ \mathrm{mF\,cm^{-2}}\)도 단위상 기호표의 \(C_{\rm dl,A}\)에 해당한다. 단, 기호표 자체는 \(C_{\rm dl,A}\) 단위를 “F cm²” 로 인쇄한다 (면적당 용량이면 F cm⁻² — §3-1 은 이 뜻으로 적었다) [인쇄 p.7].
- **그림 지칭·온도 범위.** p.5에서 이론 모형을 “Fig. 4”라 지칭하나 모의 스펙트럼은 Fig. 3, Fig. 4는 SEM이다. 같은 쪽 Fig. 6 설명은 **20–60 °C**, 범례는 **10·20·30·40·60 °C**다 [인쇄]. Fig. 8 윗축 **20 °C** 점선은 아래 축 약 \(3.47\pm0.02\)에 있다 [판독; 눈금 3.0–3.5]. 실제 \(1000/(273.15+20)=3.411\) [카드 산술]. 정온값 대조는 아래 절대온도 역수 축을 기준으로 한다.
- **\(R_e\)의 자릿수.** “Re is smaller by 2-4 orders of magnitude when compared with other internal resistances” (p.6)는 전 범위에서 모든 쌍에 성립하지 않는다. Fig. 8의 60 °C 부근은 \(R_{\rm ct}/R_e=(1/R_e)/(1/R_{\rm ct})\approx14/1.9\approx7\) [판독·카드 산술]; 전자저항이 더 작다는 방향과 일률적인 자릿수 주장을 구별한다.

**적용 한계.** 온도와 SOC에 따라 반응 호가 실수축에 이르지 않거나 확산 꼬리가 겹친다. 차단에 약간의 누설도 가능하다. \(R_{\rm ct}\) 전부를 직접 절편으로 쟀다고 쓰지 않는다. 두꺼운 전극 예측, 액체–기공 경계 장벽, 탈용매화는 **저자 해석**이다. 표면 SEM에는 관통성·기공률·경로 길이 분포가 없고, 같은 반경·길이의 관다발이 실제로 존재한다는 검증도 없다. 대표 사진이나 셀이 반복 측정 평균에 얼마나 가까운지 [미확인].

## 12. 참고문헌 — 우리가 더 볼 것

p.7 References 기재 서지 그대로(제목·DOI는 목록에 없음). 아래 “볼 점”은 이 논문에서 인용한 문맥이지 선행논문을 직접 읽었다는 뜻이 아니다.

| 원문 ref | 서지 | 볼 점 |
|---|---|---|
| 6 | J. H. Jang, S. Yoon, B. H. Ka, Y.-H. Jung, and S. M. Oh, *J. Electrochem. Soc.*, **152**, A1418 (2005). | p.2, p.5: 다공 전극 이중층·누설 응답, 차단 가지가 수직에서 벗어나는 조건 |
| 9 | R. D. Levie, *Electrochim. Acta*, **8**, 751 (1963). | p.2: 원통 기공 분포 전송선의 선행 이론 |
| 10 | R. D. Levie, *Electrochim. Acta*, **9**, 1231 (1964). | p.2: 기공 전송선 이론의 후속 근거 |
| 11 | M. Itagaki, S. Suzuki, I. Shitanda, and K. Watanabe, *Electrochemistry*, **75**, 649 (2007). | p.3: 식 (2)–(6) 저주파 극한과 반응항 근사의 적용 범위 |
| 12 | C. H. Chen, J. Liu, and K. Amin, *J. Power Sources*, **96**, 321 (2001). | p.2: 같은 전위 전극 두 장을 쓰는 대칭 셀의 선행 근거 |

## 13. [미확인] 목록

- 실제 양극 코팅 두께·면적·기공률(전체/접근 가능 분율), 진밀도, 기공 반경·길이 분포와 관통 기공 수. Fig. 3의 가상 관 치수와 Fig. 4의 스케일 바로 대신할 수 없다.
- 동일 온도에서 벌크 \(\sigma_0\) **절대값**, 실측 \(\sigma_{\rm eff}\), \(\tau_e\) (J 절 · 꼴 = 우리 tau2) 또는 기하 경로비. 벌크 활성화 에너지만 인쇄되어 있다.
- 셀 전체/단전극 환산을 그림마다 어떻게 적용했는지의 명시적 계산표, \(R_{\rm sol}\)에서 분리막과 기타 직렬항을 개별 제거한 값.
- 시편 반복 수·산포, 피팅 가중치·잔차·공분산, 주파수별 원자료, 실제 시편의 독립 \(C_{\rm dl,A}\)·기공 치수 검증.
- 압력·가압/탈압 상태, 압연 조건·치수, foil·분리막 두께, SOC 0% 전극의 상세 전압 이력. 두께를 바꾼 실험 시리즈 없음.

## 🔗 관련 카드

- `inoue2017` · `kang2026` — [F]가 지목한 후속 인용 식별자. 전체 slug와 인용 줄이 제공되지 않아 파일 링크를 추정하지 않았다. 연결점은 **대칭 셀 TLM → \(R_{\rm ion}\)** 이며, 후속 문헌의 \(\tau_e\) 산식을 이 원문의 보고값으로 소급하지 않는다.
- N-162 중복 메모는 [F]의 메인 세션 기록 기준. 다른 카드의 실제 문장·같은 저자 같은 해의 카드·정본 파일은 **정본 확인 못 함 (API)**. 확인된 타 카드 오류 없음.

<!-- 끝 보고
slug: ogihara2012_porous_electrode_eis_symmetric_cell_ionic_resistance_tortuosity · 카드 약 290줄
크롭: 첨부로 본 8 / 안 본 1(Table I는 PDF 표 글) · 손 크롭·재크롭·식 크롭 없음
INDEX_DEM 절 제안: 단계 7 / 수송 검증 — 대칭 셀 EIS·기공 TLM
서지: queue 메모와 일치 · p.1은 표지, 논문 첫 쪽은 p.2
핵심: 차단 폭 Rion/3 · Ea,ion 16.3 / Ea,ct 57.6 kJ mol⁻¹ (p.3 식 2, p.6 Table I)
카드 문제: 원문 내부 식 (4)/(5) 근사·허수부 부호·n 정규화·그림 온도/지칭·Re 자릿수 (§11); 타 카드 인용 줄 미제공
남은 [미확인]: 실측 h·φ, 벌크 σ₀ 절대값, 그림별 단전극 환산표
못 한 것: 정본·참고문헌 p.7 별도 렌더 대조, 파일·INDEX·git 작업
comparison_vs_ours_DEM: J 절에 단전극 ASRion → σeff → τe=φσ₀/σeff, 제곱근 없음; 원문 τe 숫자는 비움
남의 카드 관련 줄 제안: [Ogihara et al. 2012](ogihara2012_porous_electrode_eis_symmetric_cell_ionic_resistance_tortuosity.md) — 대칭 셀 TLM의 Rion 분리 근거
의도 대조: 일부 (기공저항 분리는 채움, 전도도·tortuosity 수치화는 없음)
-->
- 이 논문을 인용한 카드 [메인 세션 연결 2026-11-30]: [`inoue2017_porous_electrode_structure_effective_ionic_electronic_conductivity`](inoue2017_porous_electrode_structure_effective_ionic_electronic_conductivity.md)
