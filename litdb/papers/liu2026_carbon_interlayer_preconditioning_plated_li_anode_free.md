<!-- digest 2026-11-30 · OpenAI API (litdb-curator 절차)
     실행기 크롭 20장 = 본문 그림 7 + 본문 표 3 + SI 그림 8 + SI 표 2. 첨부로 본 크롭 15장: Fig. 1–7, Fig. S1, Fig. S3–S9. 안 본 크롭 5장: Table 1–3, Table S2–S3 (수치는 PDF 글 층으로 읽음). 생성된 그림 크롭 중 미열람은 없음.
     크롭 누락과 원문 누락은 다름: Fig. S2는 SI p.1 쪽 그림으로 봄 (크롭 아님); Table S1은 SI p.4 글 층과 쪽 그림으로 대조; Fig. S10은 도판이 SI p.7 하단, 캡션이 p.8 상단에 걸쳐 있어 쪽 그림으로 봄 (크롭 아님). 손 크롭 없음.
     쪽 표기: 본문 PDF p.1–12 = 논문 내 p.1–12 (149375는 논문 번호). SI PDF p.1–8 = SI 인쇄 p.1–8. 문헌 실험값·그림 판독·카드 산술을 구분하며 우리 W_ad 수치는 싣지 않음. -->

# Effect of carbon interlayer preconditioning on in-situ plated lithium metal stability in anode-free solid-state batteries — Liu et al. (*Electrochimica Acta* **574**, 149375, 2026)

> slug `liu2026_carbon_interlayer_preconditioning_plated_li_anode_free` · DOI `10.1016/j.electacta.2026.149375` · type `exp` · PDF `litdb/inbox/c1. Effect_of_Carbon_Interlayer_Preconditioning_on_In-Situ_Plated_Lithium_Metal_Stability_in_Anode-Free_Solid-State_Batteries.pdf` + `litdb/inbox/c1. Sup) Effect_of_Carbon_Interlayer_Preconditioning_on_In-Situ_Plated_Lithium_Metal_Stability_in_Anode-Free_Solid-State_Batteries.pdf`
> elements: Li, C, P, S, Cl
> methods: Raman
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-30 · 메인 세션 대조 2026-11-30 (로컬 PDF 글 층 — 조성 9 : 1 · 습식 80 µm · 0.62 mg cm⁻² · 100 · 350 · 15 MPa · OCV 5 h · Table S1 평균 넷 (66.83 · 80.23 · 69.93 · 75.77) 재계산 일치 · 그림 판독은 대조 안 함)

## 0. 읽는 목적 — 이 논문에서 가져올 것

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| 공유 W_ad 보고서 §8-3의 Li \| 탄소 계면에 무엇을 인용할 수 있나? | **금속 Li가 집전체 쪽 탄소 표면에 실제로 석출될 수 있고, 그 Li의 회수율은 석출 전 탄소의 리튬화 이력에 의존한다.** 같은 전류로 같은 양의 Li를 석출해도 고전류 리튬화 조건에서 회수율이 약 67%에서 약 80%로 달라진다. 접착 일 \(W_{\rm ad}\), 계면 파괴에너지, 박리력, 접촉각은 **원문에 없음**. 탄소가 전해질에 붙은 전사 사진을 Li–탄소 점착 시험으로 쓰지 않는다. | [인쇄] 본문 p.2, 6, 11; Fig. 3e, Fig. S1, Fig. S4, Table S1. [미확인] Li \| C의 접착 물성, 본문·SI 전체 |
| 탄소층의 재료·조성·두께·기공은? | Super C45 carbon black(CB, Imerys)과 PVDF(Solef) 질량비 9:1. SUS 316 위에 습식 갭 80 µm로 도포, 건조층 약 7 µm, 면적당 약 0.62 mg cm⁻². 치밀한 Li₆PS₅Cl(LPSCl) 위에 연속된 다공성 탄소층. 0.01 V까지 리튬화하면 표면이 더 치밀해 보이고 저전류에서 그 경향이 조금 강하다는 정성 관찰. 공극률·기공경 분포·BET·입도·전처리 후 두께는 **원문에 없음**. | [인쇄] p.2 §2.1, p.6 §3.2; Fig. S1c,d, Fig. S3a–h (스케일바 1 µm / 200 nm). [카드 산술] 건조 배합 90/10 wt% = 9/(9+1), 1/(9+1) |
| 압력·온도·셀은? | 펠릿 성형 **100 MPa**, 탄소 전사 **350 MPa**, 시험 중 유지 **15 MPa**는 서로 다른 압력이다. **60 °C**, 시험 전 해당 온도 OCV 5 h. SUS/탄소/LPSCl/LiIn 또는 Li/SUS 모델 셀. LiIn은 stripping 평가의 상대·기준 전극, 금속 Li는 GITT/EIS 상대 전극. 작동극 쪽은 처음에 금속 Li가 없지만, 양극 활물질에서만 Li를 공급하는 완전전지 수명시험은 아니다. | [인쇄] p.2 §2.1–2.2, Fig. 1a. 압력·온도 의존성의 별도 스윕 [미확인] |
| ‘전처리 전후’의 어떤 전류를 비교했나? | 전처리 없는 군도 석출 직전 리튬화 **L**은 한다. 전처리군은 그보다 앞서 pL(0.01 V까지) → pD(2 V까지) → 1 h 휴지, 또는 pL → pD 없이 OCV 0.6 V까지 휴지. pL·pD·L의 시험 전류는 0.5/0.2/0.05 mA cm⁻², L 종지는 0 V. 그 뒤 **금속 석출 P는 0.2 mA cm⁻² 고정**. stripping용 1.0 mAh cm⁻², OCV용 0.15 mAh cm⁻². 정량 stripping 1.0 mA cm⁻², 0.05 mA cm⁻² stripping은 파형 대조만 한다. | [인쇄] p.2–5, Fig. 1–2, Table 1–3. 전위는 Li/Li⁺ 기준 |
| 전처리가 석출 Li를 얼마나 안정화했나? | L = 0.5에서 n1 → mp1(저전류 pL/pD 모두 0.05): \(CE_{\rm Li}\) **66.83 → 80.23%**, 차이 **+13.40%p**. L = 0.2에서 n2 → mp2는 **69.93 → 75.77%**. 반대로 pL만 0.5로 높인 pl1은 **65.07%**로 n2보다 높지 않다. 무전처리 L을 0.5 → 0.05로 낮추면 \(CE_{\rm Li}\)는 약 67 → 78%이나 \(CE_{\rm Total}\)은 약 64 → 55%. 저전류 전처리 자체의 효율도 약 20%. 얇게 석출한 별도 셀에서는 저전류 전처리 후 OCV 초기 상승이 늦다. | [카드 산술] Table S1 각 군 3셀 인쇄 효율의 산술평균·차; [인쇄] p.6, 9, 11, Fig. 3e,f, Fig. 5. 100 h 말단 전위는 §5 |
| Li \| 탄소의 박리·공극·저항·수명 **값**이 있는가? | *Stripping*은 전기화학적 Li 용출이다. 준안정 용출 종료를 \(dV/dQ>1\ {\rm V\,mAh^{-1}\,cm^2}\)로 잡았다. bare SUS에서 고갈 또는 void 형성에 부합하는 급상승, 탄소 위에서는 잔여 Li 용출·탄소 탈리튬화·분극이 겹친 완만한 전이. **기계적 박리량, 용출 후 계면 void 면적률/크기, 분리한 Li \| C 저항(Ω cm²), 반복 사이클 수명·유지율은 원문에 없음.** EIS는 주로 **석출 전 탄소 리튬화 중**의 셀 응답. 100 h는 무전류 관찰 시간이지 수명이 아니다. | [인쇄] p.4–6, 9–11, Fig. 2, Fig. 3f, Fig. 7, Fig. S9, Fig. S10. [미확인] 위 계면 고유값·수명 |
| 탄소층은 Li와 어떻게 닿으며 합금이 필요한가? | 이 층에는 Ag 등 합금형성 금속 첨가제가 없다. 먼저 무질서 CB에 Li가 저장되고, 이후 SUS 제거 시 **집전체를 향했던 탄소 표면**에 석출물이 보인다. 저자는 삽입·흡착·결함/기공 관련 저장과 탄소/LPSCl 부반응이 동시에 가능하다고 본다. 빠른 리튬화 후 불균일한 Li 분포 때문에 금속 Li가 덜 리튬화된 탄소로 재분배될 수 있다는 것은 선행연구와 정합적인 **해석**이다. \(x\)가 정해진 LiₓC 상, 금속–탄소 합금, 두께 방향 농도장, 모든 Li의 석출 위치를 직접 동정하지 않았다. LiIn 합금은 층 반대편에 있다. | [인쇄] p.2, 6, 9–11, Fig. 1a, Fig. S4, Fig. 6–7. [미확인] 깊이별 Li 농도·상분율·매몰 계면 생성물 |

## 1. 한 줄 요약

**Li를 석출하는 조건을 고정해도, 그 전에 탄소를 어떻게 리튬화했는지에 따라 다시 꺼낼 수 있는 금속 Li의 양이 달라진다.** 저전류 사전 리튬화·탈리튬화는 빠른 후속 리튬화의 불이익을 줄이지만, 전처리에서 이미 상당한 Li를 비가역적으로 쓴다. 따라서 석출 Li의 회수율 향상은 셀 전체 효율 향상도, Li–탄소 접착력 증가의 증거도 아니다 (p.5–6, 11; Fig. 3; Table S1).

## 2. 메타 / 동기 / 질문

| 항목 | 원문 확인 |
|---|---|
| 저자 | Yunting Liuᵃᵇ, Yushi Luᵃ, Oliver Clemensᵇ* (교신). ᵃ Mercedes-Benz AG, Stuttgart; ᵇ University of Stuttgart, Institute for Materials Science, Materials Synthesis Group (p.1) |
| 서지 | *Electrochimica Acta* **574** (2026) **149375** · `10.1016/j.electacta.2026.149375`. [인쇄] 접수 9 April 2026, 수정 6 June 2026, 수락 20 June 2026, 온라인 21 June 2026. CC BY (p.1) |
| 연구유형 | 탄소계 MIEC(mixed ionic–electronic conductor) 인터레이어의 초기 형성을 분리해 시험한 실험. 단방향 용출, 미분전압·미분용량, OCV, SEM, ex-situ Raman, GITT와 시간분해 EIS/DRT. 원자계산·연속체 모사는 하지 않음 |
| 기여·자료 | Liu: 구상·실험·방법·검증·시각화·초고/수정; Lu: 지도·수정; Clemens: 지도·수정. 이해충돌 없음 선언, 자료는 요청 시 제공 (p.12) |

출발점은 “탄소가 있는가?”와 “석출 직전에 탄소가 어떤 상태인가?”가 다른 질문이라는 점이다. 탄소는 전자 통로이면서 Li 저장체다. 똑같이 0 V에 도달해도 큰 전류에 따른 분극으로 일찍 도달한 층과, 작은 전류로 더 많은 전하를 받아들인 층은 같지 않을 수 있다. 저자는 전류 **이력**을 바꾸되 금속 석출 단계는 맞추고, (i) 금속으로 회수되는 용량, (ii) 전처리를 포함한 전체 전하수지, (iii) 무전류에서 전위가 0 V 부근을 떠나는 속도를 따로 비교했다.

**문헌의 소환값과 이 편의 결과:** [인쇄] p.2에서 인용한 Lee et al. [8]의 Ag–CB 파우치셀 **1000 cycles, 85% 유지율, 평균 CE 99.8%**는 이 편의 무금속첨가 CB층 실적이 아니다. Liao et al. [23]은 고전류에서 탄소의 완전 포화 전에 석출 및 뒤이은 고상 재분배가 가능하다는 해석의 출처다. Liao et al. [10]의 *Effects of interfacial adhesion on lithium plating location in solid-state batteries with carbon interlayers*는 **계면 점착**을 직접 묻는 별도 문헌이다 (본문 p.2, 참고문헌 p.12). Coble creep도 p.1–2에서 선행 기전으로 소개할 뿐 이 편에서 속도나 지배성을 측정하지 않았다.

## 3. 핵심 수치 총정리

### 3.1 무엇을 효율로 세는가

아래 식과 종지 조건은 [인쇄] p.4–6, Table 1, Fig. 2. \(Q\)는 모두 면적당 용량이다.

- \(Q_L\): 석출 전 **0 V까지** 흘린 전하. 탄소의 가역 저장만이 아니라 그때까지 일어난 비가역 반응도 포함한다. \(Q_P\): 그 뒤 P에 흘린 정해진 전하. 이 구분은 **전기화학적 조작 정의**이지 마지막 탄소 저장 자리까지 채워졌다는 상분석이 아니다.
- \(Q_{\rm Str,Li}\): 단방향 용출 중 \(dV/dQ\)가 임계값을 넘어 상승하기 전의 준안정 구간 용량. \(Q_{\rm Str}\): 이후 혼합 구간까지 포함하여 **2 V**까지 꺼낸 총용량.
- \(CE_{\rm Li}=100Q_{\rm Str,Li}/Q_P\). \(CE_{\rm Total}=100(Q_{\rm pD}+Q_{\rm Str})/(Q_{\rm pL}+Q_L+Q_P)\). \(CE_{\rm Precycle}=100Q_{\rm pD}/Q_{\rm pL}\)이며 pL과 pD가 모두 있어야 정의된다. 휴지만 한 군에서 precycle CE는 0이 아니라 **정의되지 않음**이다.
- [인쇄] 정량 시험의 \(Q_P=1.0\ {\rm mAh\,cm^{-2}}\), 각 군 독립 셀 3개. \(Q_{\rm Str}>Q_P\)인 행이 있어도 탄소 탈리튬화가 포함되므로 금속 Li가 투입량보다 더 생겼다는 뜻이 아니다. 임계값 **0.5–3 V mAh⁻¹ cm²** 재분석은 §5 및 §10 참조.

### 3.2 전류 이력별 회수율 — Table S1을 기준으로 한 비교

`pL/pD/L`은 전류밀도(mA cm⁻²), `—`는 그 단계가 없음이다. 조건 [인쇄] Table 2–3 (p.4–5). 개별 \(CE_{\rm Li}\)는 [인쇄] Table S1 (SI p.4) **효율 열 그대로**다. 마지막 세 열은 [카드 산술] 같은 표에서 **각 셀의 해당 효율을 더해 3으로 나눈 값**(%). 원표 안에서 용량과 효율이 맞지 않는 행은 §10에서 따로 검산했다.

| 군 | pL/pD/L | \(CE_{\rm Li}\) 개별 셀 (%) | 평균 \(CE_{\rm Li}\) | 평균 \(CE_{\rm Total}\) | 평균 \(CE_{\rm Precycle}\) |
|---|---|---|---:|---:|---:|
| n1 | —/—/0.5 | 67.7, 67.0, 65.8 | 66.83 | 63.93 | — |
| n2 | —/—/0.2 | 72.1, 70.1, 67.6 | 69.93 | 59.47 | — |
| n3 | —/—/0.05 | 78.0, 79.5, 77.3 | 78.27 | 55.17 | — |
| mp1 | 0.05/0.05/0.5 | 80.0, 80.6, 80.1 | 80.23 | 60.13 | 21.23 |
| mp2 | 0.05/0.05/0.2 | 78.2, 78.7, 70.4 | 75.77 | 54.37 | 19.87 |
| mp3 | 0.05/0.05/0.05 | 75.3, 87.4, 89.8 | 84.17 | 54.60 | 19.97 |
| pl1 | 0.5/0.05/0.2 | 65.8, 65.4, 64.0 | 65.07 | 61.10 | 26.63 |
| pl2 | 0.2/0.05/0.2 | 72.4, 68.5, 69.0 | 69.97 | 58.20 | 25.40 |
| pd1 | 0.05/0.5/0.2 | 70.5, 81.3, 76.0 | 75.93 | 57.97 | 22.67 |
| pd2 | 0.05/0.2/0.2 | 75.7, 82.1, 75.1 | 77.63 | 52.73 | 22.30 |
| r1 | 0.5/—/0.2 | 74.4, 69.4, 71.8 | 71.87 | 62.93 | — |
| r2 | 0.2/—/0.2 | 70.3, 73.0, 71.8 | 71.70 | 57.90 | — |
| r3 | 0.05/—/0.2 | 72.3, 79.2, 71.5 | 74.33 | 52.33 | — |

세 비교를 구분해야 한다.

1. **L만 바꿈:** n1–n3에서 천천히 리튬화할수록 금속 Li 회수율은 오르고 전체 효율은 내린다. mp1–mp3에서는 금속 회수율의 전류 의존성이 약해지고 단조롭지도 않다. 특히 mp3는 셀 간 산포가 크다.
2. **같은 L, P에서 pL 또는 pD만 바꿈:** pl1–pl2–mp2에서 낮은 pL이 유리하다. pd1–pd2–mp2에서는 pD를 바꿔도 평균 \(CE_{\rm Li}\)가 비슷하다. **pL 0.5**가 불리하다는 결과와, **L 0.5**에서 저전류 전처리의 이점이 크다는 결과를 바꾸어 인용하면 안 된다.
3. **pD 대신 휴지:** r1과 pl1은 같은 pL·L이지만 뒤의 탈리튬화/휴지 이력이 다르다. [카드 산술] \(71.87-65.07=6.80\)%p. r1과 r2는 거의 같고 r3가 조금 높다. 휴지가 언제나 저전류 pL/pD보다 낫다는 결과는 아니다.

### 3.3 전하수지 — 이득의 대가

모두 [카드 산술] Table S1의 해당 **용량 열**에 대해 \(\bar Q=(Q_1+Q_2+Q_3)/3\), 단위 mAh cm⁻². \(Q_P=1\) [인쇄]. 효율 열 평균과 용량 열 평균을 구별하기 위해 따로 싣는다.

| 군 | \(\bar Q_{\rm pL}\) | \(\bar Q_{\rm pD}\) | \(\bar Q_L\) | \(\bar Q_{\rm Str}\) | \(\bar Q_{\rm Str,Li}\) |
|---|---:|---:|---:|---:|---:|
| n1 | — | — | 0.376 | 0.880 | 0.668 |
| n2 | — | — | 0.487 | 0.884 | 0.699 |
| n3 | — | — | 0.826 | 1.007 | 0.782 |
| mp1 | 0.772 | 0.165 | 0.158 | 0.992 | 0.802 |
| mp2 | 0.928 | 0.185 | 0.171 | 0.956 | 0.758 |
| mp3 | 1.001 | 0.199 | 0.280 | 1.034 | 0.842 |
| pl1 | 0.308 | 0.082 | 0.276 | 0.886 | 0.651 |
| pl2 | 0.512 | 0.121 | 0.250 | 0.896 | 0.692 |
| pd1 | 0.763 | 0.170 | 0.176 | 0.946 | 0.759 |
| pd2 | 1.178 | 0.259 | 0.230 | 1.004 | 0.776 |
| r1 | 0.264 | — | 0.157 | 0.895 | 0.719 |
| r2 | 0.444 | — | 0.182 | 0.942 | 0.717 |
| r3 | 0.736 | — | 0.173 | 0.998 | 0.743 |

예를 들어 [카드 산술] mp1은 n1보다 준안정 용출로 **0.134 mAh cm⁻²** 더 회수한다(\(0.802-0.668\)). 한편 mp1의 **전처리에서 바로 돌아오지 않은 전하**는 \(\overline{Q_{\rm pL}-Q_{\rm pD}}=(0.680+0.951+0.686-0.131-0.210-0.153)/3=0.608\ {\rm mAh\,cm^{-2}}\)이다(Table S1). 이 양 전부를 SE 분해량이나 영구적으로 죽은 금속 Li로 세어서는 안 된다. 전처리 후에는 \(Q_L\) 자체도 줄기 때문에 전체 효율은 원문의 전체 전하수지로 비교해야 한다.

**물성표에 넣을 수 없는 것:** [미확인] 벌크 이온전도도 \(\sigma(T)\), \(E_a\), 절대 확산계수 \(D\), ESW onset, \(C_{ij}\)/탄성률, band gap, Li \| C \(W_{\rm ad}\). 논문은 대신 Li 회수율, 탄소 Raman 밴드 **면적비**, 전압 완화의 비교 지표, 임피던스 분포의 시간 변화를 제공한다.

## 4. 재료 & 방법 — 같은 시험을 비교할 때 필요한 조건

| 단계 | 재료·조작·조건 |
|---|---|
| 탄소 전극 | [인쇄] p.2 §2.1. Super C45와 PVDF를 9:1 질량비로 N-methyl-2-pyrrolidone(NMP, Thermo Scientific)에 분산, speed mixer로 슬러리 제조. SUS 316 foil에 doctor blade 습식 갭 80 µm. 공기 중 120 °C 1 h → 진공 80 °C 12 h. 건조 두께 약 7 µm, 층 면적 로딩 약 0.62 mg cm⁻². [미확인] CB 1차 입경·응집체 크기, PVDF 세부 등급, 슬러리 고형분/부피분율, SUS 두께·표면 거칠기 |
| 펠릿·층 전사 | [인쇄] p.2, Fig. S1. Li₆PS₅Cl 분말(Posco) 120 mg, 냉간 성형 100 MPa, 지름 10 mm, 두께 약 0.8 mm. 코팅면을 펠릿에 대고 350 MPa로 냉간 전사. SUS를 떼어도 탄소가 SE 위에 남는다. SEM 단면에서 연속층. [카드 산술] 공칭 원판 면적 \(A=\pi(1.0\,{\rm cm}/2)^2=0.785\ {\rm cm^2}\); **현미경적 실접촉 면적은 아님**. [미확인] 전사 후 실측 공극률·상대밀도·눌린 상태의 층 두께 |
| 상대/기준 전극 | [인쇄] p.2. 반대편에 In foil 100 µm(지름 10 mm) + Li foil 60 µm(지름 9 mm), 또는 Li foil 60 µm. LiIn 기준 전위 +0.62 V vs Li⁺/Li. GITT/EIS는 LiIn 합금화 임피던스를 피하려 Li 사용. 본문 전위는 별도 표기 없으면 이미 Li⁺/Li 기준 |
| 조립·구속 | [인쇄] p.2 §2.1–2.2. Ar glovebox(MBraun), O₂와 수분 각각 1 ppm 미만. 원형 개구 10 mm PEEK sleeve, SUS plunger, torque wrench로 일축 스택압 15 MPa 유지. 전기화학은 60 °C, 시작 전 OCV 5 h 평형. 이 압력 아래의 성능과 집전체를 제거한 뒤의 표면 사진은 같은 측정 상태가 아니다 |
| 정전류 시험 | [인쇄] p.2–5, Table 1. CTS-Lab(BaSyTec). 이 셀의 **방전 = 탄소 리튬화/Li 석출**, 충전 = 탈리튬화/Li 용출. pL은 의도하지 않은 금속 석출을 피하려 0.01 V에서 정지, pD는 2 V, 통상 R은 1 h. r군만 pD를 생략하고 0.6 V 도달까지 R. L은 0 V까지. P는 0.2 mA cm⁻² × 5 h(용출 시험) 또는 × 0.75 h(OCV 추적). [카드 산술] \(0.2\times5=1.0\), \(0.2\times0.75=0.15\ {\rm mAh\,cm^{-2}}\). 용출 상한 2 V |
| stripping 전류 선택 | [인쇄] p.4. 1 mA cm⁻²는 void 관련 불안정성에 민감하도록 택했다. 저자는 이를 양극 로딩 3–5 mAh cm⁻²를 **가정**하면 약 0.2–0.33 C라고 설명한다. 이 시험에 그 양극이 들어 있다는 뜻은 아니다 |
| GITT·EIS | [인쇄] p.2–3, 10, Fig. 7, Fig. S9–S10. VMP300(BioLogic), 0.5 mA cm⁻² × 36 s 펄스, 2 h 휴지. 7 MHz–0.1 Hz, AC 10 mV. 펄스 직후와 휴지 중 20/40/60/80/100 min 등의 스펙트럼. Fig. 7은 펄스 후와 2 h 완화 후 지도 비교. [카드 산술] 펄스당 \(0.5\times36/3600=0.005\ {\rm mAh\,cm^{-2}}\) |
| 현미경·분광 | [인쇄] p.3, 6, 9–10, SI p.2, 5–6. SEM JEOL JSM-7900. Confocal Raman PTT MRID, 532 nm. SUS를 제거해 노출된 **탄소 쪽**을 불활성 분위기로 이송, quartz window를 통해 측정(Fig. 6a). 1200–1700 cm⁻¹ 배경 보정 후 D1/D3/G를 pseudo-Voigt로 분해. [미확인] Raman 조사 파워·공간통계, 매몰 계면의 직접 분광 |
| DRT | [인쇄] p.2, SI p.8 Table S3. RelaxIS 3, Gaussian discretization, 2nd-order regularization derivative, \(\lambda=0.0001\), shape factor 0.5. DRT의 \(\gamma\) 축은 Ω. Li \| C 고유 면적저항 피팅이 아님 |

## 5. 결과 — 본문과 SI의 그림 실독

**판독 규약.** 이하 [판독]은 대표 곡선·축 눈금 사이의 육안 선형 보간이다(로그 \(\tau\)축은 인접 decade 사이에서 읽음). 각 항목의 오차는 선 두께·눈금·곡선 중첩에 따른 **읽기 오차**이지 셀 간 표준편차가 아니다. 그림 안 숫자, 캡션의 조건, 표 수치는 [인쇄]로 구분한다. 동일 계열의 정확한 CE 비교에는 Fig. 3/5의 픽셀보다 Table S1을 우선한다.

### 5.1 Fig. 1 — 어디까지가 전처리이고 어디부터가 석출인가 (p.3–4)

- Fig. 1a: SUS–탄소–LPSCl–Li 또는 LiIn–SUS의 층 순서와 Li⁺ 진행 방향. 비교 대상은 작업극 쪽 탄소로, LiIn은 탄소와 접하지 않는다.
- Fig. 1b: [판독] 시간축 0/2/4/6 h, 전압축 0.5 V 간격. 처음 가파르게 하강한 뒤 약 **1.7±0.1 h**에 0 V에 닿고, 표시된 약 2–6 h에는 거의 0 V 바로 아래에 머문다. 이 곡선의 기울어진 앞부분까지 \(Q_P\)로 적산하지 않는다.
- Fig. 1c: [판독] 같은 방식으로 예시의 pL 종료 약 **0.6±0.1 h**, pD 종료 약 **2.7±0.1 h**, R 종료 약 **3.7±0.1 h**, L/P 경계 약 **5.0±0.1 h**. pD 끝에서 [인쇄] 2 V, 휴지 말 [판독] 약 **1.2±0.1 V**, 이후 다시 0 V로 간다.
- Fig. 1d: [판독] pL 끝 약 **2.0±0.1 h**, 무전류 상승이 0.6 V에 닿는 시각 약 **9.8±0.2 h**, 재리튬화 후 P 시작 약 **10.7±0.2 h**(시간 눈금 2 h). [인쇄] 0.6 V는 초기 완화를 비교하려 정한 절단값이지 평형 전위나 수명 종료 전위가 아니다. 대표 파형의 표시 끝보다 Table 1의 정해진 P 용량을 기준으로 한다.

### 5.2 Fig. 2와 Fig. S2 — 금속의 용출과 탄소 탈리튬화 가르기 (p.4–5, SI p.1)

[인쇄] Fig. 2에서 녹색은 전압(왼쪽, 2 V까지), 주황은 \(dV/dQ\)(오른쪽, 30 V mAh⁻¹ cm²까지). a–c가 정량에 쓰는 1 mA cm⁻², d–f가 0.05 mA cm⁻². 고정 전압이 아니라 미분값을 쓰는 이유는 셀 저항에 따라 같은 용출 상태의 과전압이 달라지기 때문이다.

| 패널 | [판독] 대표 파형의 특징점. 용량 단위 mAh cm⁻². a,b,d,e는 0.2 눈금 보간(약 ±0.02), c,f는 표시 폭 0.2 보간(약 ±0.01); 전압 약 ±0.03 V, 미분값 약 ±2 V mAh⁻¹ cm² |
|---|---|
| Fig. 2a, bare SUS | 시작 전압 약 0.02 V, 약 0.7까지 평탄. 약 **0.77**에서 임계선 통과와 거의 수직인 전압 상승이 이웃한다. 약 0.78에서 이미 상한 부근 |
| Fig. 2b, 탄소 위 Li | 시작 약 0.03 V. 준안정 구간 끝 약 **0.57**. 그 뒤 곡선이 벌어지며 약 0.65–0.75에 걸쳐 양쪽 신호가 상승, 약 0.75에서 2 V. sharp cutoff가 아니라 혼합 구간 |
| Fig. 2c, 석출 없는 리튬화 탄소 | 금속의 긴 평탄부가 없다. 미분값은 초반부터 대략 4–6으로 임계선 위, 약 0.06에서 오른쪽 축 상단, 전압은 약 0.08에서 2 V |
| Fig. 2d, bare SUS 저전류 | 약 0.02 V에서 시작해 0.85 부근까지 낮다. 약 **0.90** 전후에 미분 신호가 먼저 솟고 약 0.93에서 전압 급상승 |
| Fig. 2e, 탄소 위 Li 저전류 | 약 **0.72**까지 준안정, 약 0.8–0.85에 미분 신호의 어깨/작은 극대·극소, 약 0.89에서 상한 도달. 늦은 구간이 곧 금속만의 용량은 아님 |
| Fig. 2f, 석출 없는 탄소 저전류 | 초기 미분값 약 5, 약 0.05에서 국소 극대 약 13–14, 약 0.09에서 다시 약 11–12, 전압은 약 0.13에서 2 V. b,e의 꼬리와 겹칠 수 있는 응답 |

bare SUS에서 저자가 제시하는 급상승 원인은 **고갈 또는 void 형성**이다. 탄소에서는 여기에 탈리튬화가 끼므로 \(Q_P-Q_{\rm Str,Li}\)를 전부 void나 dead Li로 돌릴 수 없다. Fig. 2의 개별 예시로 bare SUS가 모든 탄소 조건보다 좋다거나 나쁘다는 평균 순위도 정할 수 없다.

**Fig. S2 — 쪽 그림으로 봄 (크롭 아님).** [인쇄] 임계값 0.5, 1, 1.5, 2, 2.5, 3 V mAh⁻¹ cm². [판독] Fig. S2b에서 임계값을 양 끝으로 옮기면 n1 약 64→71%, n2 약 66→74%, n3 약 75→83%(CE축 20%p 눈금, 약 ±2%p). Fig. S2d에서도 pl1 약 63→70%, pl2 약 66→74%, mp2 약 71→81%. 임계를 늦추면 회수량은 커지지만 각 계열의 순서는 유지된다. **Fig. S2c의 가로축 그룹 배치와 Fig. S2d의 범례는 서로 맞지 않는다**(§10).

### 5.3 Fig. 3, Fig. S1, Fig. S3–S4 — L 전류, 금속 회수율, 노출면의 실제 모습 (p.6–7)

- **Fig. 3a,b, 무전처리.** [판독] a의 면적용량축 0.5 간격에서 n1/n2/n3의 0 V 도달은 대략 **0.3/0.5–0.6/0.8 mAh cm⁻²**(±0.05–0.08). 높은 L 전류일수록 0 V 위에서 보낸 용량이 작다. n1의 전류를 L 0.5에서 P 0.2로 내릴 때 작은 전압 반등이 있으며 저자는 \(iR\) 강하 감소로 설명한다. b에서 n3의 큰 음의 피크는 [인쇄] 본문 표현 약 0.8 V; [판독] 꼭짓점 약 **0.72±0.04 V**, \(dQ/dV\approx-2.5\pm0.1\ {\rm mAh\,cm^{-2}\,V^{-1}}\). n3에는 약 0.27 V, −1.8 부근의 특징도 있다. n2의 상부 특징은 약 0.5–0.6 V, n1의 어깨들은 약 0.25–0.4 V로 약해진다(전압 눈금 0.5 V, 약 ±0.05 V). 저자는 상부 신호에 전해질 관련 반응, 0.5 V 아래에 CB 삽입·흡착/비가역 저장 가능성을 두되 특정 반응식으로 배정하지 않는다.
- **Fig. 3c,d, 저전류 전처리 후.** [판독] c에서 mp1/mp2/mp3은 약 **0.2/0.2/0.4 mAh cm⁻²**에서 거의 0 V에 모이고(0.5 눈금, ±0.05), 그 뒤 약 1 mAh cm⁻²의 P 구간이 이어진다. d에서는 약 0.7–0.8 V의 큰 음의 피크가 셋 모두 사라진다. 약 0.5 V에서 세 곡선은 0 쪽에 모이고, 약 0.1 V에서는 mp3가 mp1·mp2보다 더 음의 쪽으로 벌어지며, 0 V 가까이에서만 큰 음의 꼬리가 남는다. 즉 사전 반응이 첫 리튬화의 특징을 상당 부분 소모·변경했다는 해석이지, 탄소가 반응하지 않게 됐다는 뜻은 아니다.
- **Fig. 3e.** 빨간 점선 n과 실선 mp는 금속 효율, 푸른 막대는 전체 효율, 보라 막대는 전처리 효율이다. 높은 L 전류의 비교에서 가장 선명한 분리가 난다(§3.2 개별 셀값). [판독] 20%p 세로 눈금에서 mp1·mp2·mp3의 전처리 막대는 모두 약 **20±2%**, mp3의 금속 효율 오차막대가 mp1보다 뚜렷이 크다. mp1의 전체 효율 막대와 Table S1 차이에 주의한다.
- **Fig. 3f, 석출 후 OCV.** [인쇄] 별도 \(Q_P=0.15\ {\rm mAh\,cm^{-2}}\), 100 h. [판독] 삽도에서 n1·n2는 약 **2.5±0.3 h**에 0 V 부근에서 벗어나는 기울기가 커져 약 **4.6±0.2 h**에 0.1 V를 지난다. 5 h에서 mp1은 약 **0.015±0.003 V**, n3·mp2·mp3은 대략 0.005–0.01 V. 큰 패널 100 h 말단(전압 눈금 0.5 V, 약 ±0.04 V)은 n1/n2/n3 약 **1.88/1.78/0.61 V**, mp1/mp2/mp3 약 **0.66/0.47/0.40 V**. 고전류 이력의 영향을 가장 잘 가르는 것은 처음 0 V를 떠나는 속도다. 100 h에 남은 금속 질량을 전압에서 역산하지 않았다.
- **Fig. S1, Fig. S3, Fig. S4는 서로 다른 시점이다.** Fig. S1은 전사 직후 SUS가 떨어지고 LPSCl에 남은 탄소층; 단면 스케일 [인쇄] 10 µm, 1 µm. Fig. S3은 아직 P 없이 0.01 V까지 리튬화한 뒤의 표면으로, 입자 사이 공간과 표면 질감의 차이를 보여준다. Fig. S4는 **0.15 mAh cm⁻² 석출 후** SUS를 제거한 탄소면이며, 저자가 `Li deposit`으로 표시한 패치가 탄소 입자 위에 보인다(두 표면 그림의 스케일바 [인쇄] 1 µm, 200 nm). 이로부터 **SE와 떨어진 쪽에도 석출될 수 있다**고는 말할 수 있지만, 전량이 그곳에 있었다거나 막이 연속적이었다고는 말할 수 없다.

### 5.4 Fig. 4, Fig. S5–S6 — 전처리의 어느 단계가 흔적을 남기는가 (p.8)

Fig. 4는 후속 L을 [인쇄] 0.2 mA cm⁻²로 맞춘 비교다. 아래 [판독] 용량은 가로축 0.5 mAh cm⁻² 눈금 보간(±0.04–0.06), \(dQ/dV\)는 확대창의 0.1 mAh cm⁻² V⁻¹ 눈금 보간(약 ±0.02–0.03). P 평탄부 길이보다 **0 V 도달 전**의 곡선에 주목한다.

| 패널 | 세 계열의 관측 |
|---|---|
| Fig. 4a,b — pl1/pl2/mp2 | a에서 0 V 부근 도달은 대략 pl1 **0.3–0.35**, pl2 **0.27–0.32**, mp2 **0.2–0.25 mAh cm⁻²**. b 확대창 약 0.4 V에서 \(dQ/dV\)는 pl1/pl2/mp2 약 **−0.26/−0.22/−0.16**. pl1·pl2에는 0.4–0.5 V 어깨가 남고, mp2에서는 매끄럽다. 약 0.6 V에서는 셋 모두 −0.2에서 −0.1 부근으로 좁혀진다 |
| Fig. 4c,d — pd1/pd2/mp2 | c의 0 V 부근 전환은 모두 약 **0.2–0.3 mAh cm⁻²**, 이후 파형이 거의 겹친다. d의 0.2 V에서 pd1/pd2/mp2 약 **−0.25/−0.32/−0.27**; 0.4 V에서는 대략 −0.2∼−0.15, 0.6 V에서는 −0.15∼−0.1 부근. 높은 pD만으로 b의 잔류 어깨가 재현되지 않는다 |
| Fig. 4e,f — r1/r2/r3 | e는 약 0.6 V에서 출발하여 약 **0.15–0.2 mAh cm⁻²** 안에 세 곡선 모두 0 V 부근. f에서 0.2 V의 \(dQ/dV\)는 약 **−0.38/−0.32/−0.27**; 약 0.4 V에서 간격이 줄고 약 0.55 V에서는 −0.15∼−0.1 부근으로 모인다. 높은 pL 뒤라도 휴지를 주면 어깨가 약해진다 |

**Fig. S5a–d, 탈리튬화 방향.** [판독] 용량축 0.1 간격(약 ±0.01 mAh cm⁻²), 미분용량축 0.2 간격(약 ±0.02 mAh cm⁻² V⁻¹), 전압 약 ±0.05 V. Fig. S5a에서 pl1/pl2/mp2가 2 V에 닿을 때의 예시 용량은 약 **0.09/0.13/0.22**. Fig. S5b의 약 1 V 넓은 봉우리는 mp2가 약 **0.18**, pl2 약 0.08, pl1 약 0.06; 0 V 가까운 봉우리도 약 **0.30/0.18/0.11**(mp2/pl2/pl1)로 세기가 갈린다. Fig. S5c에서는 2 V 용량이 pd1 약 **0.18**, pd2 약 **0.24**, mp2 약 **0.22**. Fig. S5d에서는 약 1 V 봉우리보다 저전압 봉우리의 세기 차가 크다(pd1/pd2/mp2 약 **0.4/0.56/0.30**). pD에서는 대체로 피크 위치보다 저장했다가 돌려주는 **용량·세기**가 달라진다는 것이 저자의 비교다.

**Fig. S5e와 Fig. S6, 금속 석출 *전* OCV.** [판독] Fig. S5e의 0.6 V 도달 시간은 r1/r2/r3 약 **2.4/3.4/8.8 h**(시간 눈금 2 h, ±0.2 h). 같은 종지전압이 곧 같은 휴지시간이라는 뜻이 아니다. Fig. S6의 장시간 추적에서 0.5 mA cm⁻²로 pL을 한 곡선은 약 **25–30 h**에 2.2 V 부근, 0.2 곡선은 약 **65–80 h**에 그 부근, 0.05 곡선은 20 h에 약 0.7 V, **100 h에도 약 0.9 V**다(20 h/0.5 V 눈금, ±4 h/0.05 V). 0.6 V는 빠른 초기 상승 구간을 잘라 비교하는 기준이다. 이 그림을 Fig. 3f의 **금속 석출 후** OCV와 합치지 않는다.

### 5.5 Fig. 5 — 석출 조건을 고정하고 pL·pD·휴지를 분해한 결과 (p.8–9)

- **Fig. 5a:** [카드 산술, Table S1] pl1 → pl2 → mp2의 Li 효율 **65.07 → 69.97 → 75.77%**, 전체 효율 **61.10 → 58.20 → 54.37%**, 전처리 효율 **26.63 → 25.40 → 19.87%**. 가로 점선은 n2의 Li/전체 기준이다. 전처리 유무보다 pL의 세기가 중요하다.
- **Fig. 5b:** [카드 산술, Table S1] pd1 → pd2 → mp2는 **75.93 → 77.63 → 75.77%**로 단조 경향이 없다. 전체 효율은 각각 **57.97/52.73/54.37%**, 전처리 효율 **22.67/22.30/19.87%**. pL을 낮게 유지하면 pD를 바꿔도 Li 효율은 대체로 n2 기준 위다.
- **Fig. 5c:** [카드 산술, Table S1] r1/r2/r3은 Li **71.87/71.70/74.33%**, 전체 **62.93/57.90/52.33%**. [판독] Fig. 5a–c의 CE축 20%p 눈금(±1–2%p)에서 pl1은 약 70% 기준선 아래, pl2는 기준선 위에 거의 겹치고, pd계열과 mp2는 약 76–78%, r계열은 약 72–74%에 모인다. 이 작은 차이를 개별 셀 산포보다 정밀한 순위로 쓰지 않는다.
- **Fig. 5d:** [판독] 처음 10 h 확대창에서 pl1·pl2는 약 **2.5–3 h**에 0.1 V에 닿지만, pd1은 10 h에 약 **0.07 V**, pd2는 약 **0.03 V**, mp2는 약 **0.01 V**(5 h/0.1 V 눈금, ±0.5 h/0.01 V). 큰 패널에서 pl1·pl2는 처음 급히 오른 뒤 완만해진다. 100 h에 n2 약 **1.8 V**, pl1/pl2 약 **0.96/1.01 V**, r1/r2 약 **0.78/0.85 V**, pd1 약 **0.60 V**, pd2/r3/mp2 약 **0.46–0.48 V**(0.5 V 눈금, ±0.04 V). 초반의 금속 Li 접근성 상실 신호와 말단 준평탄 전위를 별개의 특징으로 읽어야 한다.

### 5.6 Fig. 6, Fig. S7–S8, Table S2 — 바뀐 것은 탄소의 분광학적 상태인가? (p.9–10, SI p.5–6)

[인쇄] 아래는 무전처리 → 높은 pL의 `0.5–0.05` → 낮은 pL의 `0.05–0.05` 순서. Raman의 \(A\)는 **피크 높이가 아닌 적분 면적**이다.

| 상태 | D1 / D3 / G 중심 (cm⁻¹), Table S2 | D1 / D3 / G HWHM (cm⁻¹), Table S2 | \(A_{\rm D1}/A_{\rm G}\) · \(A_{\rm D3}/A_{\rm G}\), Fig. 6 | 2피크 → 3피크 \(R^2\), Fig. S8 |
|---|---|---|---|---|
| 무전처리 | 1346.57 / 1512.60 / 1586.60 | 49.61 / 81.40 / 40.20 | **1.12 · 0.67** | 0.969 → 0.997 |
| 0.5–0.05 | 1358.36 / 1520.88 / 1596.57 | 46.99 / 76.99 / 37.53 | **1.15 · 1.01** | 0.935 → 0.993 |
| 0.05–0.05 | 1362.64 / 1508.16 / 1600.00 | 60.00 / 69.78 / 43.55 | **1.72 · 1.27** | 0.832 → 0.990 |

Fig. 6b–d에서 D1과 G 사이의 골을 넓은 D3 성분이 메우며, 저전류 전처리에서 이 변화가 가장 분명하다. 예컨대 [카드 산술] Table S2 마지막 시료의 면적 \(2{,}946{,}183.60/1{,}716{,}760.85=1.716\), \(2{,}173{,}627.23/1{,}716{,}760.85=1.266\)은 Fig. 6d와 맞는다. Fig. S8a–c에서 2피크 잔차는 약 1500 cm⁻¹ 부근에 체계적으로 남고, 3피크 모델에서 작아진다. [판독] 파수 눈금 100 cm⁻¹ 사이(약 ±15–20 cm⁻¹)에서 세 상태 모두 약 **1350–1360**과 **1590–1600 cm⁻¹**에 봉우리, **1450–1530 cm⁻¹** 사이에서 모델 간 차이가 보인다. 세로축은 a.u.이며 그림에서 시료 사이 절대 산란량을 재지 않는다.

**대조 실험의 역할.** Fig. S7a에서 SUS 위 CB와 각 탄소층은 D/G 봉우리가 있지만, pristine LPSCl 및 reacted SUS+SE는 [인쇄] 1200–1700 cm⁻¹에서 경사진 배경 외에 분리되는 중첩 피크가 없다. Fig. S7b는 탄소 없는 SUS에 [인쇄] 0.015 mAh cm⁻²를 0.2 mA cm⁻²로 석출한 대조다. [카드 산술] 석출 시간 \(0.015/0.2=0.075\ {\rm h}=4.5\) min. [판독] 50 min/0.02 V 눈금에서 석출 중 약 **−0.015±0.005 V**, 휴지 40–100 min에 약 **0.007–0.009±0.002 V**, 약 **133±3 min**에 전위가 급상승한다. 저자는 Li/LPSCl 반응·계면층 형성에 부합한다고 본다. 이 대조는 탄소층의 **매몰된 carbon/LPSCl 접촉 기하나 전자 경로를 복제하지 않는다**. Raman 결과는 CB 무질서·비정질 성분 증가와 양립하지만 탄소의 절대 비정질 부피분율, 저장 Li의 화학량론, Li와의 결합에너지를 주지 않는다.

### 5.7 Fig. 7, Fig. S9–S10 — 같은 전류 펄스 뒤 응답이 얼마나 변하는가 (p.10–11, SI p.7–8)

**GITT의 비교량.** [인쇄] p.2–3의 단순식
\[
D=\frac{4}{\pi\tau}\left(\frac{m_B V_m}{M_B S}\right)^2
\left(\frac{\Delta E_s}{\Delta E_t}\right)^2.
\]
여기서 \(\tau\)는 펄스 시간, \(m_B,V_m,M_B,S\)는 전극 질량 로딩·몰부피·몰질량·면적, \(\Delta E_s,\Delta E_t\)는 정상상태 전압변화·정전류 펄스 중 전압변화다. 저자는 기하를 같게 두었지만 탄소 내 저장 자리와 계면 반응이 복수이므로 **절대 \(D\)를 보고하지 않고** \((\Delta E_s/\Delta E_t)^2\)만 비교했다. 이 식의 펄스 시간과 아래 DRT의 완화시간 \(\tau\)는 용도가 다르다.

| 패널 | 무엇이 달라졌는가 |
|---|---|
| Fig. 7a | 무전처리의 초기 펄스 분극이 가장 크다. [판독] 20 h/0.4 V 눈금에서 처음 완화 말단은 약 2.2 V인데 펄스 중 약 0.4–0.6 V까지 내려간다. 표시된 1/0.6/0.2 V 구간은 대략 **50–55/74–78/103–107 h**, 약 128 h에 0 V 부근(±3 h/0.06 V). [인쇄] 본문이 지목한 전압비 제곱 국소 극대 약 **1.0 V** |
| Fig. 7b | 높은 pL 전처리. [판독] 1/0.6/0.2 V 표시는 약 **15–18/42–46/143–148 h**(20 h 눈금, ±3 h). 중간에 약 0.4 V의 준평탄 구간이 길고 약 170 h에 0 V 부근. [인쇄] 본문의 비교 극대 약 **0.4 V** |
| Fig. 7c | 낮은 pL 전처리. [판독] 앞의 회색 전처리 구간 뒤 약 **26 h**부터 펄스, 약 **35/47/90 h**에 0.8/0.6/0.2 V 표시 부근(±3 h). b처럼 긴 0.4 V 준평탄 구간 없이 약 115 h까지 하강. [인쇄] 본문은 비교 극대를 약 **0.6 V**로 서술. 국소 극대 위치는 저자 서술값이지 \(D\)의 최대값이 아니다 |
| Fig. 7d,g | **무전처리**, d는 펄스 직후, g는 2 h 후. [판독] d의 약 \(10^{-3}\) s 띠는 **20–65 h**에서 강하고 약 **80–85 h**에 크게 약해진다. g는 같은 초기 구간에서 \(10^{-3}\)–\(10^{-2}\) s와 그보다 긴 쪽까지 크게 증폭되고 후반에 수렴한다. 별도로 약 \(10^{-1}\) s대 띠가 보인다 |
| Fig. 7e,h | **0.5–0.05**. [판독] 직후 지도 e에서 초반 \(10^{-4}\) s 부근에 약한 띠, 약 0.2–0.5 s에 긴 띠가 있다. h에서 초반 **약 5–30 h**의 \(10^{-3}\) s 부근 신호가 휴지 후 다시 커지지만 g보다 제한적이다. 긴 \(\tau\)의 띠는 대략 **120–150 h** 사이 약해진다 |
| Fig. 7f,i | **0.05–0.05**. [판독] 약 **25–30 h** 이전 공백은 같은 펄스 측정 구간이 아님. 이후 \(10^{-4}\)–\(10^{-3}\) s의 중간 신호는 f와 i 간 변화가 작고, \(10^{-6}\)–\(10^{-5}\) s 근방의 짧은 띠도 계속 보인다. 긴 \(\tau\)의 초기 약 0.3 s 신호는 후반으로 가며 약해진다. 무전처리 g처럼 휴지 뒤 중간 \(\tau\)가 크게 자라는 패턴이 없다 |

지도 판독은 시간축 20 h 눈금에서 대략 ±4–6 h, \(\tau\)축은 인접 10배 눈금 사이 대략 반 decade 정도의 정밀도다. [인쇄] Fig. 7d–i의 주 색눈금은 무전처리 0–60 Ω, 전처리 0–25 Ω로 동일하지 않고, g에는 상단 확장 표시도 있다. **같은 색을 같은 저항으로 비교하지 않는다.**

**Fig. S9:** 무전처리 초기, 2 h 완화 시 2 V에 이르는 펄스의 Nyquist 그림. [판독] 확대창의 0.1 kΩ 눈금에서 직후 작은 호의 끝은 \(Z'\) 약 **0.09–0.10 kΩ**, 이어지는 꼬리 끝 약 **(0.16, 0.10) kΩ** \((Z',-Z'')\), 각 ±0.01–0.02 kΩ. 큰 패널에서는 중간 휴지에 \(-Z''\) 약 **5 kΩ**에 이르는 호가 보이고, 100 min 곡선 말단은 약 **(20, 22–23) kΩ**(5 kΩ 눈금, ±1 kΩ). 이는 **스펙트럼상의 좌표**다. 마지막 점의 실수부나 호 전체를 Li \| 탄소 접촉저항이라고 부를 수 없다. 저자는 펄스 직후 전하이동 호와 확산 꼬리가 있는 non-blocking 성격에서, 휴지 중 더 blocking인 응답으로 변한다고 서술한다.

**Fig. S10: 쪽 그림으로 봄 (크롭 아님).** [인쇄] a–e 무전처리, f–j 0.5–0.05, k–o 0.05–0.05; 각 열에서 완화 전위 **1/0.8/0.6/0.4/0.2 V**, 직후와 20–100 min 비교. [판독] 무전처리 1 V의 중간 \(\tau\) 분포 최대는 휴지 곡선에서 약 **120–130 Ω**(50 Ω 눈금, ±10 Ω), 0.8·0.6 V에서는 약 **45–50 Ω**(20 Ω 눈금, ±5 Ω). 0.4·0.2 V로 갈수록 같은 영역의 시간 변동이 줄어든다. 저전류 전처리의 k–o에서는 매우 짧은 \(\tau\)의 약 **30 Ω**급 봉우리가 계속 보이지만 중간 \(\tau\) 곡선들은 상대적으로 포개진다(10 Ω 눈금, ±4 Ω). 이는 Fig. 7의 “시간에 덜 의존한다”를 지지하지, 모든 주파수에서 절대 저항이 더 작다는 증거는 아니다.

## 6. 기전 종합 — 관측과 저자 해석을 가르는 선

| 관측 | 저자의 해석 | 이 자료만으로 확정할 수 없는 것 |
|---|---|---|
| L을 빠르게 하면 0 V에 빨리 닿고 \(Q_L\)이 작으며, 같은 P 후 \(CE_{\rm Li}\)가 낮고 OCV가 빨리 오른다(Fig. 3) | 분극이 크고 덜 리튬화된 영역이 남을 수 있다. 석출 후 농도 구배를 따라 Li가 탄소로 고상 재분배된다는 [23]의 경로와 정합 | 층 내부 구배의 크기·방향·시간 변화. OCV 상승분을 재분배·전해질 반응·전기적 고립의 양으로 분해하지 않음 |
| 느린 최초 리튬화는 0 V 위 용량을 늘리고 금속 회수율을 높이나 전체 효율은 낮춘다(Table S1) | 저전위 체류시간 증가로 전자가 닿는 carbon/LPSCl 부위의 반응이 더 진행될 수 있다. CB 자체에도 첫 사이클 비가역 저장이 있다 | 전하를 각각 LiₓC, SEI, 특정 황화물 분해상에 배정할 수 없음 |
| 낮은 pL 뒤에는 후속 L의 초기 피크와 분극이 줄고, 높은 pL 뒤에는 어깨가 남는다(Fig. 3–4) | 첫 리튬화에서 진행할 일부 과정이 이미 일어났거나 달라졌다. pD의 크기보다 pL 이력이 더 강하게 남는다 | 저전류 처리가 언제나 완전한 균질화·완전 포화를 보장하지 않음 |
| 낮은 pL 뒤 D1/G·D3/G 면적비가 증가하고, 중간 \(\tau\) 응답의 휴지 중 변화가 줄었다(Fig. 6–7) | 탄소 무질서·저장 자리와 carbon/LPSCl 계면의 동역학이 함께 변했다. 이것이 뒤의 금속 안정성 차이에 기여할 수 있다 | 특정 결함의 생성량, 하나의 확산계수나 \(R_{\rm ct}\), “무질서 증가 → 접착 증가”라는 인과관계 |
| SUS를 걷어낸 탄소면에 Li deposit이 보인다(Fig. S4) | 금속이 SE와 직접 맞닿지 않는 위치에도 자랄 수 있다 | 모든 석출 위치의 3D 지도, 양면별 면적분율, 접착 일의 대소, 용출 중 박리 경로 |
| bare SUS에서는 용출 끝 전압이 급상승하고 탄소에서는 비탈이 길다(Fig. 2) | 전자는 고갈/void 형성에 따른 접근성 상실과 양립. 후자는 불안정 금속 용출, 탈리튬화, 계면 분극의 중첩 | “비탈이 길다 = 계면 void가 적다/접착이 강하다”라는 등식 |

## 7. 우리 DFT 대비 — comp1 / modelc와 W_ad 보고서

우리 쪽은 제공 기준선의 **계 간 상대 비교만** 쓴다. 아래 우리 경향은 문헌에서 구한 값이 아니다.

| 축 | 이 논문 | 우리 기준선 | 대조 판정 |
|---|---|---|---|
| 조성·이온 이동 | 상용 Li₆PS₅Cl을 고정하고 **탄소 전처리**만 변경. 전압 완화 지표는 탄소 저장과 계면 반응을 함께 반영 | comp1과 Cl-rich modelc 사이에서 벌크 MLIP-MD의 \(D\)는 modelc가 크고 \(E_a\)는 낮은 방향 | 전해질 조성 스윕이 없다. GITT 비를 벌크 \(D\) 또는 MLIP-MD 검증값으로 넣지 않는다 |
| 산화/환원 | 낮은 전위의 carbon/LPSCl 접촉에서 부반응 가능성. \(\sim0.8\) V 미분용량 특징은 단일 반응에 배정하지 않음 | 두 기준 조성의 벌크 grand-potential 산화 onset은 같은 S-limited 축; 조성에 따라 분해량·산물이 달라질 수 있음 | Fig. 3b의 피크도, pD 종지 2 V도 열역학적 ESW 경계가 아니다. 산화 안정성 비교값 없음 |
| 기계·접착 | 고정 압력에서 전사·치밀화·석출 위치·전기화학적 용출을 본다. \(W_{\rm ad}\), \(G_c\), 탄성률은 안 잼 | comp1 → modelc에서 \(E_{\rm VRH}\)와 \(B_0\)는 반대 방향. 둘 다 벌크량 | 벌크 탄성률, 층 전사 성공, Li \| C 접착은 별도 물리량. 접촉 경계조건을 정하는 실험 근거로만 연결 |
| 전자구조 | Raman 탄소 밴드와 임피던스; LPSCl gap·밴드 가장자리 없음 | 두 기준계의 PBE gap·VBM 성격은 비슷한 방향 | 탄소 결함 Raman 세기로 LPSCl gap이나 Li–C 결합 세기를 검증할 수 없음 |

**§8-3에 남길 결론:** 탄소를 단일한 미리 정해진 표면으로 취급하면 놓치는 변수가 **금속과 닿기 전의 리튬화 상태**다. Fig. S4는 Li \| 탄소 접촉을 모델 계면 후보로 삼을 실험 근거이고, Fig. 3은 그 모델에서 무처리 C와 리튬화·결함 C를 구별할 근거다. 두 그림 모두 \(W_{\rm ad}\)의 값이나 순위를 주지는 않는다.

## 8. DFT / 계산 방법

원자단위 계산 없음. DFT code/functional/vdW/pseudo/PAW, \(k\)-mesh·ecut·supercell·원자수, DFT+U, AIMD/MLIP, SQS·배열 열거는 비해당이다. 기공 구조의 FE·DEM, Coble creep 속도 계산, 계면 분리 곡선 계산도 없다. 이 편의 수치 처리는 **실험 곡선의 미분·적산·분광 피팅·임피던스 역변환**이다.

## 9. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1a–d | 셀 층 순서, pL/pD/R/L/P와 Li 이동 방향 | 금속 석출 전 탄소 상태와 석출 단계 정의 |
| 2a–f | SUS 위 Li / 탄소 위 Li / 탄소만의 용출을 두 전류에서 비교 | 기계적 박리와 전기화학적 stripping 구별; 임계 미분용량의 대조군 |
| 3a–f | L 전류 스윕, 무처리와 mild 전처리의 dQ/dV·CE·석출 후 OCV | 같은 P에서 이력 효과의 주 증거. 총효율은 Table S1 대조 |
| 4a–f | pL/pD/R 중 무엇을 바꿨을 때 후속 L에 피크가 남는가 | 초기 상태를 ‘전처리 유/무’ 이상으로 세분화 |
| 5a–d | pL·pD·휴지별 금속/전체/전처리 효율 및 OCV | pL 효과가 pD 효과보다 큰 비교; Li 회수율과 Li 예산 분리 |
| 6a–d | 노출면 Raman 기하, D1/D3/G 면적분해 | 리튬화 이력에 따른 탄소 구조의 실험 표지 |
| 7a–i | GITT 전압비와 펄스 직후/완화 후 DRT 지도 | 절대 \(D\)나 접촉저항으로 환산하지 않는 완화 지표 |
| Table 1 | 단계 정의, 구동·종지, 용량 기호 | P가 고정된 비교 재구성 |
| Table 2 | 군별 대조 목적 | 어떤 단계만 다른지 확인 |
| Table 3 | 각 군의 pL/pD/L 전류 조합 | `0`은 단계 생략; pD 없는 휴지군 구별 |
| S1 | SUS 제거 뒤 펠릿 사진·carbon/SE 단면 | 전사·연속성 근거; Li \| C 박리 시험 아님 |
| S2 | dV/dQ 임계값 감도; SI p.1 쪽 그림 | 절대 CE의 기준 의존성; c와 d의 그룹 표기 주의 |
| S3 | 0.01 V 리튬화 전후 노출 탄소의 SEM | 정성적 치밀화; 기공률 숫자 입력 불가 |
| S4 | 0.15 mAh cm⁻² 석출 후 노출 탄소의 Li 패치 | 금속첨가제 없는 탄소의 집전체 쪽 석출 증거 |
| S5 | pD 전압·미분용량과 r군의 0.6 V 도달시간 | 휴지 기준이 같아도 소요시간은 다름 |
| S6 | pL 뒤 100 h 전압 완화 | 금속 석출 *전*의 장시간 거동 |
| S7 | CB·pristine SE·reacted SUS+SE Raman 대조와 대조셀 OCV | 배경 중첩 점검; 매몰 계면 재현은 아님 |
| S8 | 기준선 제거, 2·3피크 적합과 잔차 | D3 면적을 포함한 근거와 모델 의존성 |
| S9 | 무처리 탄소 펄스 후 2 V 완화 예의 시간별 Nyquist | 셀 임피던스가 휴지 중 크게 변함 |
| S10 | 세 탄소 상태 × 다섯 완화 전위의 Nyquist/DRT; SI p.7 도판, p.8 캡션 | 휴지시간과 측정 전위를 맞춘 비교 |
| Table S1 | 13개 군 × 3셀의 단계별 용량과 효율 | 그림보다 우선하는 전하수지 원장; pl2 셀 3 주의 |
| Table S2 | pseudo-Voigt 진폭·중심·반폭·면적·Lorentz 비 | 피크 높이가 아닌 면적비 재산출 |
| Table S3 | RelaxIS3 DRT 매개변수 | 정규화 설정을 맞춰야 분포 비교 가능 |

## 10. 비판 — 원문 내부 불일치와 해석 한계

**원문 내부에서 대조가 필요한 곳**

1. **Table S1, pl2 셀 3의 용량 열과 효율 열.** [인쇄] \(Q_{\rm Str,Li}=0.669,\ Q_P=1,\ CE_{\rm Li}=69.0\%\). [카드 산술] p.5 식으로는 \(100(0.669/1)=66.9\%\)다. 같은 행의 [인쇄] \(Q_{\rm pD}=0.103,\ Q_{\rm Str}=0.876,\ Q_{\rm pL}=0.664,\ Q_L=0.214,\ CE_{\rm Total}=53.0\%\); [카드 산술] \(100(0.103+0.876)/(0.664+0.214+1)=52.13\%\). 인쇄 자릿수의 끝자리 차이보다 크다. 어느 열이 원자료와 맞는지는 미상이다. §3.2는 효율 열을 보존했다.
2. **Fig. 3e mp1 전체 효율 막대와 Table S1.** [판독] L = 0.5에서 전처리 전체 효율의 진한 파란 막대 상단은 약 **64–65%**(60/80% 눈금 보간, ±1%p), 무전처리 막대와 비슷하다. [인쇄] Table S1 mp1 전체 효율은 62.5, 56.8, 61.1%; [카드 산술] 평균 **60.13%**. 같은 세 셀 단순평균과 그림 막대가 맞지 않는다. 헤드라인인 금속 효율 **약 80%**는 두 자료가 맞는다.
3. **Fig. S2c와 Fig. S2d 그룹 순서.** SI p.1 쪽 그림에서 c의 가로축은 `pl1, pl2, mp2`인데 선은 왼쪽에서 오른쪽으로 내린다. d의 범례에서는 매 임계값마다 `mp2 > pl2 > pl1`이다. [카드 산술] 표준 임계에서 Table S1 효율 열은 \(75.77>69.97>65.07\%\), Fig. 5a도 이 순서다. 민감도 검증 자체와 **c에서 어느 그룹이 왼쪽인가**를 분리해 인용한다.
4. **캡션과 패널 범위.** Fig. S5 캡션은 pD 변화와 OCV를 각각 `(b)`, `(c)`로 가리키지만 도판은 **a,b = pL 변화 / c,d = pD 변화 / e = OCV**다. Fig. 4a,c,e 캡션은 “during stage L”이지만 그림 전압선은 0 V 이후의 긴 평탄부까지 표시한다. 예컨대 [판독] Fig. 4a의 전환 약 0.2–0.35와 끝 약 1.2–1.35 mAh cm⁻²의 차는 [카드 산술] 약 1 mAh cm⁻²로 [인쇄] \(Q_P\)와 맞는다. **가로축 끝을 \(Q_L\)로 옮기지 않는다.**

**한계.** 각 군 3셀은 이력 효과의 방향과 큰 차이를 보여주지만 작은 평균차의 일반성을 보장하지 않는다. [인쇄] Table S1에서 mp3의 \(CE_{\rm Li}\)만 해도 75.3–89.8% 범위다. Fig. 3/5의 OCV는 전위이지 잔류 금속량의 보정된 척도가 아니다. Fig. S3과 Fig. S4는 집전체 제거 후의 표면 영상이지, 구속된 채 용출하는 Li의 operando 단면이 아니다. Raman 대조는 피팅 구간의 스펙트럼 간섭을 다루며 분해 생성물의 부재를 입증하지 않는다. 압력·온도·로딩을 고정했으므로 다른 기공률, 상온, 저압, 반복 사이클로 수치를 이식할 근거도 없다.

## 11. Post-processing — 논문이 실제로 수치화한 것

| 입력 → 출력 | 수치화 절차 | 보존해야 할 구분 |
|---|---|---|
| 정전류 \(V(Q)\) → \(dQ/dV\) | 리튬화·탈리튬화의 특징 전위, 세기, 전처리 후 잔류 어깨 비교(Fig. 3–4, Fig. S5) | 산화·환원상 동정이나 반응별 용량 적분 아님 |
| 용출 \(V(Q)\) → \(dV/dQ\) → \(Q_{\rm Str,Li}\) | 고정 전압 대신 준안정 구간 종료를 공통 임계로 절단, Fig. S2에서 민감도 점검 | 임계 이후에도 잔류 금속 용출이 가능. ‘모든 금속 Li’의 화학 분석이 아님 |
| 단계별 적산 → 세 CE | pL/pD/L/P와 최종 용출의 분자·분모를 따로 둔다(§3.1) | \(CE_{\rm Li}\), \(CE_{\rm Total}\), \(CE_{\rm Precycle}\) 사이의 대체 금지 |
| Raman → D1/D3/G 면적비 | 배경 대조(Fig. S7), baseline 제거·잔차 확인(Fig. S8), 3성분 pseudo-Voigt(Table S2) | 구조 무질서의 상대 지표. D3/G를 비정질 wt%로 읽지 않음 |
| GITT 전압 → \((\Delta E_s/\Delta E_t)^2\) | 같은 기하에서 완화 신호의 전위 의존성 비교 | 탄소에 단일 확산 경로를 가정한 절대 \(D\)가 아님 |
| 시간별 EIS → DRT \(\gamma(\tau)\) | RelaxIS 3, Table S3 설정; 펄스와 완화 후 스펙트럼 재분포 비교 | 전하이동·탄소 내 재분배·계면 분극이 결합. 단일 \(R_{\rm Li\mid C}\) 분해 없음 |

[미확인] 전기화학 미분곡선의 평활화 창·미분 알고리즘 세부, 각 조건별 Raman 반복 통계, 개별 계면 등가회로에 의한 면적저항. NEB/Bader/COHP/DOS/ELF/grand-potential 후처리는 사용하지 않았다.

## 12. 적용 인사이트

1. **W_ad 계산의 표면 상태를 명시한다.** “Li \| carbon” 한 줄 대신 pristine CB의 모사면인지, 결함·흡착 Li·삽입 Li가 있는 탄소인지, 집전체 쪽 노출면인지 적는다. 이 논문은 그 구별이 성능 해석에 중요함을 보이지만 어느 모사면의 점착이 가장 강한지는 정하지 않는다.
2. **접착 검증과 전기화학 검증을 분리한다.** 후속 연구에서 같은 로딩·스택압·온도·P를 맞춘 뒤 \(Q_{\rm Str,Li}\)와 \(CE_{\rm Total}\)을 함께 재고, 별도로 Li \| C의 분리 일 또는 용출 중 실접촉 면적을 측정해야 “회수율 상승이 접착 증가 때문인가?”를 시험할 수 있다. 전사 사진이나 Nyquist 말단만으로는 이 연결을 닫을 수 없다.
3. **무음극 Li 예산에 형성 비용을 먼저 넣는다.** 이 논문의 가장 좋은 고전류 대조에서는 준안정 금속 회수가 늘지만 전처리 자체의 회수율이 낮다. 저자도 층 로딩/양극 로딩 조정, 탄소 표면화학, 제어된 prelithiation 또는 Li 보상원을 설계 과제로 든다(p.11). 단회 \(CE_{\rm Li}\) 최대화와 유한한 양극 Li로 얻는 완전전지 수명 최대화는 다른 목적함수다.

## 13. 인용 가능 문장 — 원문 영어와 위치

아래는 저자 문장이다. 특히 *operationally*, *may*, *does not separate*를 지우면 원문보다 강한 주장이 된다.

**재료·기하·시험 조건**

- “Carbon interlayers were prepared using commercial carbon black (Super C45, Imerys) mixed with poly(vinylidene fluoride) (PVDF, Solef) binder at a mass ratio of 9:1.” (p.2)
- “The resulting carbon interlayers had a thickness of approximately 7 μm and an areal mass loading of ~0.62 mg cm-2.” (p.2)
- “Carbon-coated SUS foils were placed onto LPSCl pellet surface and cold pressed at 350 MPa to transfer the carbon interlayer onto the electrolyte.” (p.2)
- “For GITT and EIS measurements, Li foil was used as counter electrode to avoid impedance contributions from LiIn alloying reactions.” (p.2)
- “Uniaxial compression was applied using SUS plungers, maintaining constant stack pressure of 15 MPa via torque wrench.” (p.2)
- “All electrochemical measurements were conducted at 60°C.” (p.2)
- “GITT employed 36 s current pulses at 0.5 mA cm-2 followed by 2 h rest periods.” (p.2)

**무엇을 분리한 시험인가**

- “To systematically investigate how carbon preconditioning history influences in situ plated Li reversibility, a decoupling strategy was adopted in which carbon lithiation and Li plating are distinguished operationally based on electrochemical responses.” (p.3)
- “In this work, discharge corresponds to carbon lithiation or Li plating, whereas charge corresponds to carbon delithiation or Li stripping.” (p.3)
- “The areal capacity QL passed during this stage is assigned to carbon lithiation and associated irreversible processes prior to the onset of Li plating.” (p.4)
- “These lower-current profiles are used only for visual comparison of the stripping regimes.” (p.4)
- “The onset of a pronounced increase in dV/dQ was used as an operational criterion to define the end of the quasi-stable Li metal stripping stage.” (p.4)
- “For each test group, stripping experiments were repeated three times.” (p.6)

**관측과 저자 해석**

- “After lithiation, the carbon layers become denser compared with the non-lithiated carbon layer.” (p.6)
- “This denser morphology appears slightly more pronounced after lower-current lithiation.” (p.6)
- “This opposite trend indicates that slower lithiation improves the reversibility of subsequently plated Li but also increases irreversible lithium consumption.” (p.6)
- “This irreversible contribution may include both carbon-related Li storage and carbon/LPSCl interfacial reactions.” (p.6)
- “After removing the SUS CC, the carbon surface was exposed, and Li deposits were observed on top of the carbon interlayer (Fig. S4), indicating that Li metal can form away from the SE surface, consistent with previous reports [6,9,19,20,23].” (p.6)
- “For non-preconditioned carbon, higher lithiation current densities result in a more rapid OCV rise, indicating a faster decrease in electrochemically accessible plated Li during rest.” (p.6)
- “In contrast, precycle lithiation at high current density can result in residual features during the following lithiation.” (p.8)
- “The increases in both AD1/AG and AD3/AG indicate that preconditioning induces additional structural disorder and enhances the amorphous carbon fraction.” (p.9)
- “The non-preconditioned carbon exhibits the largest polarization during the GITT pulses, while both preconditioned samples show reduced voltage hysteresis.” (p.10)

**한계·설계 결론**

- “The present DRT analysis does not separate these contributions quantitatively.” (p.10)
- “Therefore, the intermediate τ response is discussed as a coupled kinetic signature.” (p.10)
- “However, it should be noted that this control is not intended to reproduce the buried carbon/LPSCl interface in the carbon interlayer, as the electronic pathway and contact geometry are different.” (SI p.5)
- “Compared with the precycle lithiation current density, the precycle delithiation current density has a weaker influence within the investigated range.” (p.11)
- “Overall, the presented results show low-current preconditioning can improve plated-Li stability, but it is also accompanied by substantial irreversible Li consumption.” (p.11)
- “Direct spatial and chemical characterization of Li distribution and buried carbon/LPSCl interphase products will be needed in future work to further resolve the coupled contributions identified electrochemically here.” (p.11)

## 14. 주의 / 한계 — 보고서에 옮길 때의 표기

- **권장:** “Super C45/PVDF 층에서, 동일한 Li 석출에 앞선 저전류 전처리가 고전류 L 후의 준안정 Li 용출 효율을 약 67%에서 80%로 높였다.” 조건을 붙일 때에는 [인쇄] **60 °C, 15 MPa, L 0.5, P 0.2, stripping 1 mA cm⁻², \(Q_P=1.0\ {\rm mAh\,cm^{-2}}\)** (p.2, 4–6; Fig. 3e).
- **피할 표기:** “Li–C 접착력이 13% 증가했다”, “void가 13% 감소했다”, “Li가 100 h 유지됐다”, “Li–C 접촉저항이 수십 kΩ이다”, “무음극 완전전지 CE가 80%다”. 각각 효율 차이, void의 추론, OCV 관찰기간, 전체 셀 스펙트럼, 작업극 금속 회수율의 대상을 바꾼 문장이다.
- **미보고는 0이 아니다.** 공극률·박리력·상대 계면저항·장기 수명란에는 `원문에 없음`을 넣는다. 탄소가 전사됐다는 사실은 Li가 없는 상태의 carbon/LPSCl 및 carbon/SUS 접촉에 관한 관찰이다.

## 15. 기법 용어 미니사전

| 용어 | 이 논문에서의 뜻 |
|---|---|
| pL / pD / R / L / P | 사전 리튬화 / 사전 탈리튬화 / 개방회로 휴지 / 석출 직전 리튬화 / 금속 석출. pL과 L은 탄소에 Li를 넣는다는 점은 같지만 순서와 종지전압이 다름 |
| MIEC / LiₓC | 리튬화 뒤 이온·전자 이동에 함께 관여할 수 있는 탄소층 / 리튬화 탄소의 일반 표기. \(x\)를 이 논문이 결정한 것은 아님 |
| quasi-stable stripping | 금속 Li를 거의 일정한 전압에서 꺼낼 수 있는 초기 구간. 기계적 peel 시험이 아님 |
| \(dV/dQ\) / \(dQ/dV\) | 전자는 용출 구간 종료의 검출, 후자는 탄소 저장·계면반응 특징의 전후 비교에 사용 |
| OCV trace | 전류를 끊은 뒤의 전위 기록. P 후와 pL 후의 OCV는 출발하는 물질 상태가 다름 |
| D1 / D3 / G | 각각 결함·가장자리, 비정질/결함 탄소 기여, 흑연성 질서에 관련된 Raman 밴드. 면적비는 피팅 모델에 의존 |
| GITT / EIS / DRT | 전류 펄스–휴지에 따른 전압 응답 / 주파수별 복소 임피던스 / 그 스펙트럼을 완화시간별로 나타낸 분포. 분포의 봉우리 하나가 화학반응 하나를 보장하지 않음 |

## 16. 공유 W_ad 보고서 §8-3에 돌려줄 답

**분류: Li \| 리튬화 탄소 접촉의 실험적 존재 및 상태 의존성을 뒷받침하는 문헌. \(W_{\rm ad}\) 정량 문헌은 아님.** 석출 **위치**의 인용은 Fig. S4, 리튬화 **이력에 따른 회수율**은 Fig. 3e와 Table S1, 이력에 따른 **탄소 구조와 완화의 변화**는 Fig. 6–7을 각각 붙이는 것이 정확하다. 이 세 관찰을 잇는 다음 질문은 “서로 다른 리튬화 상태에서 Li \| C를 실제로 분리하는 데 드는 일이 달라지는가?”이며, 그 답은 이 논문 안에 없다.

<!-- 끝 보고
slug: liu2026_carbon_interlayer_preconditioning_plated_li_anode_free
크롭 20장 (본 것 15 / 안 본 것 5 = 표 크롭; 표는 PDF 글로 읽음). 누락 Fig. S2·Fig. S10은 쪽 그림으로 봄, Table S1은 SI p.4에서 확인. 손 크롭 없음.
핵심 값: CB:PVDF 9:1·약 7 µm; 60 °C·15 MPa; 같은 L 0.5/P 0.2 mA cm⁻²에서 n1→mp1 CE_Li 66.83→80.23% (Table S1 인쇄 효율 열의 3셀 평균).
원문 내부 불일치: Table S1 pl2 셀 3의 CE_Li·CE_Total과 용량식 불일치; Fig. 3e mp1 전체 효율 막대와 Table S1 평균 불일치; Fig. S2c 그룹순서와 S2d 범례 불합치; Fig. S5 캡션 패널 문자 및 Fig. 4 캡션 L과 실제 표시 범위 차이.
남은 [미확인]: Li | C W_ad·박리력; 전처리/용출 후 계면 공극률·분리한 면적저항; 장기 반복수명·유지율.
못 한 것: 파일·공유 원장·INDEX·comparison·properties·talk 대기열 접근/수정, 누락 도판 재크롭, git 및 외부 서지 조회. 참고문헌 p.12는 제공 글 층 기준이며 별도 쪽 이미지 재대조 불가.
INDEX 행 제안: | Liu et al., Electrochim. Acta 574, 149375 (2026) | Super C45 전처리와 무음극 석출 Li의 단방향 회수율·OCV; Li | C 접촉의 상태 의존성, W_ad 미측정 | exp · Raman/GITT-EIS | ✅ |
comparison_vs_ours 에 넣을 점: 벌크 물성 4축의 정량 비교 없음. W_ad §8-3에만 ‘집전체 쪽 탄소 위 Li 석출 관찰 + 석출 전 리튬화 이력 의존; 접착·void·계면저항 정량은 아님’으로 연결.
-->
