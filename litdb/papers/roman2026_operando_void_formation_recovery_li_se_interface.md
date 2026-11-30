<!-- digest 2026-11-30 · OpenAI API (litdb-curator 절차)
     크롭 11장 = 본문 그림 3장 + SI 그림 7장 + SI 표 1장. 첨부로 본 그림 10장: Fig. 1, Fig. 3, Fig. 6, Fig. S1, Fig. S2, Fig. S3, Fig. S4, Fig. S5, Fig. S6, Fig. S7.
     안 본 크롭 1장: tab_S1.png. Table S1 수치는 SI PDF p.6 글 층에서 읽었다. 번호 공백 Fig. 2, Fig. 4, Fig. 5는 실제 본문 그림이며 각각 PDF p.5, 7, 8의 쪽 그림으로 봄 (크롭 아님). 손 크롭 없음. Video S1–S3 자체는 미첨부.
     쪽 표기: 아래 p.는 본문 인쇄 쪽. 본문 PDF p.1은 그래픽 초록, PDF pp.2–12 = 인쇄 pp.1–11. SI p.는 SI PDF 쪽(표지 = p.1).
     값 표지: [인쇄] 저자가 글·표·그림 글자로 제시 / [판독] 눈금 보간 근삿값 / [카드 산술] 이 카드의 계산 / [미확인] 받은 본문·SI에서 확인되지 않음. -->

# Operando visualization of void formation and recovery at lithium-solid electrolyte interfaces — Roman et al. (*Matter* **2026**, 9, 102949)

> slug `roman2026_operando_void_formation_recovery_li_se_interface` · DOI `10.1016/j.matt.2026.102949` · type `exp` (operando 광학·전기화학 + 셀 기하의 COMSOL 유한요소 계산) · PDF `litdb/inbox/c2. Operando_visualization_of_void_formation_and_recovery_at_lithium-solid_electrolyte_interfaces.pdf` + `litdb/inbox/c2. Sup) Operando_visualization_of_void_formation_and_recovery_at_lithium-solid_electrolyte_interfaces.pdf` · digested `2026-11-30` · status ✅  
> elements: Li, Al, La, Zr, O  
> methods: — (표준 태그 목록 해당 없음. 실제 사용: UV-vis, operando optical microscopy, PEIS/GEIS, 위치 대응 PFIB-SEM, COMSOL, 영상 분할)  
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-30 · 메인 세션 대조 2026-11-30 (로컬 PDF 글 층 — 0.4 mA cm⁻² · 1 MPa · 130 °C 10 min (1 MPa 유지) · 공극 2–5 µm · 접촉 손실 ∼12 % · 투명도 > 60 % 일치 · 그림 판독은 대조 안 함)

> **저자**: Eric Roman, Magdalena Ravello, Benjamin Poole, Catherine Haslam, Kiwoong Lee, Manoj K. Jangid, **Jeff Sakamoto**, Neil P. Dasgupta. 교신: Jeff Sakamoto (`sakamoto@ucsb.edu`), Neil P. Dasgupta (`ndasgupt@umich.edu`, lead contact). [인쇄] p.1.

## 0. 읽는 목적 — 이 논문에서 가져올 것

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| 매몰 계면의 **어디를 어떻게** 보았나? | 같은 LLZO 면에 증착한 Li 작업·상대전극 사이에 전류를 흘리고, 반대편에서 사파이어 창과 투명 LLZO를 통해 작업전극의 **평면**을 보았다. 상대전극과 가까운 작업전극 모서리의 400× 영상과 전압·임피던스를 동기화했다. 분극만으로는 눈에 띄지 않는 초기에도 밝은 점이 생긴다. 같은 좌표를 박리 후 절단하여 밝아진 자리의 공극, 밝아지지 않은 자리의 연속 접촉을 구별했다. | [인쇄] pp.3–6, 9, Fig. 1–4, Fig. S6. Fig. 2, Fig. 4는 쪽 그림으로 봄 (크롭 아님). |
| **어떤 고체전해질·금속 계면**인가? | 가닛형 입방 Al-doped LLZO, 명목 조성 Li₆.₂₅Al₀.₂₅La₃Zr₂O₁₂. 상대밀도 ≥98%, 결정립 약 1 µm, 관찰 펠릿 지름 12.7 mm·두께 약 1 mm, 가시광 투과율 약 60%. 열증착 Li 전극은 1 × 1 mm², 두께 10 µm, 초기 면적용량 2 mAh cm⁻². 황화물·고분자·다른 산화물과의 비교는 원문에 없음. | [인쇄] pp.1, 3, 8, Fig. 1. |
| **압력·전류밀도·온도**를 어떻게 바꾸었나? | 적층압 **1 MPa 고정**. 박리 전류밀도 **0.4 mA cm⁻²**, 박리량 **약 1.2 mAh cm⁻²**. 저자는 이 전류를 박리측 공극 생성 CCD보다 높고 석출측 덴드라이트 CCD보다 낮게 골랐다. 이어 **실온 개회로 10 min → 130 °C 가열 10 min**, 압력 유지. 여러 압력·여러 박리 전류에서의 크기/분율 곡선, CCD 자체의 수치, 실온의 정확한 °C는 원문에 없음. | [인쇄] pp.4, 6–7, Fig. 3, Fig. 5, Fig. 6; Table S1. [미확인] 개별 임계값·조건별 스윕. |
| **공극의 크기·위치·시간 발달**은? | 약 **2 µm**가 LLZO 너머로 분해 가능한 길이 척도이고, 박리 뒤 위치를 맞춰 절단한 공극의 **직경은 2–5 µm**였다. 두 값은 각각 검출 한계와 절단 표본의 실측 범위다. 가장자리에서 먼저 나타나 안쪽으로 퍼지고, 내부의 떨어진 위치에서도 새로 나타난다. 기존 공극의 성장·합체와 신규 생성이 박리 끝까지 겹친다. 일부는 박리 도중에도 사라진다. 온도·압력별 직경 분포 또는 단일 공극의 반경 성장식은 원문에 없음. | [인쇄] pp.3–6, Fig. 1, Fig. 3, Fig. 4, Fig. S5, Fig. S6; 전류 집중 **면적 <1%**는 실측 공극률이 아니라 SI p.2 Note S1·Fig. S1의 계산. |
| **면적 분율**은 어느 면적의 몇 %인가? | 녹색 채널의 밝은 공극 픽셀 수/분석 픽셀 수. **기록 시야**에서 박리 말기 약 **12%** → 실온 휴지 중 거의 일정 → 가열 중 약 **0%**. 전극 전체의 공극 부피율이 아니다. 영상을 48개로 나누어 전극 내부 35개 영역을 추적하면 **90 × 90 µm²당 최대 접촉손실률은 약 0–35%**. 시작점과 가열 종점은 모두 광학 배경 수준에 가깝다. | [인쇄] p.7, Fig. 6, Fig. S7, SI p.2 Note S2. [판독] Fig. 6 종점 약 1 ± 0.4% (§5.4). |
| **시간 상수와 회복 조건**은? | 실온·1 MPa에서 **10 min 동안 광학적으로 거의 변화 없음**. 동일 압력에서 **130 °C·10 min** 동안 밝은 영역이 급감한다. 어두운 이차상이 생기지 않은 곳에서 대부분 수축·재젖음이 보인다. 가열이 길어지면 어두운 상도 빨리 자란다. **생성·성장·회복 시간 상수 τ는 원문에 없음.** 두 10 min은 관찰·처리 시간이지 적합한 τ가 아니다. | [인쇄] pp.6–8, Fig. 5, Fig. 6. [판독] Fig. 6 가열 구간 중간에서 이미 약 5% (§5.4). [미확인] 속도법칙·활성화에너지·영구 회복률. |
| **점착·계면 에너지**에 대해 저자는 어디까지 말하나? (공유 W_ad 보고서 8-1·8-4) | 접촉손실은 Li 제거와 금속으로부터의 보충 간 불균형, 국소 전류 집중, 화학·구조·기계 불균일성과 연결해 논한다. 벌크 Li 항복강도보다 높은 공칭 압력도 이 휴지 시간 안에 계면을 다시 적시기에는 불충분했고, 같은 압력에서 가열이 회복을 촉진했다. 이는 **동적 재접촉의 관찰**이다. **점착일 W_ad, Li/LLZO 계면 자유에너지, 표면에너지, 접촉각, 분리 하중·파괴에너지 및 이들로부터 산출한 핵생성 장벽은 원문에 없음.** 저자가 공극의 원인을 낮은 W_ad로 특정한 것도 아니다. | [인쇄] pp.2–3, 5–8, Fig. 3–6. [미확인] 에너지·점착 계수. 보고서에는 생성·잔류·회복의 실험 경계조건으로 사용하고 에너지 수치로 전환하지 않는다. |

## 1. 한 줄 요약

**박리 중 생긴 Li–LLZO 공극은 전류를 끊고 누른다고 바로 닫히지 않았다.** 기록 시야의 접촉손실이 약 12%에 이른 뒤 1 MPa·실온에서는 10 min간 거의 그대로였지만, 같은 압력에서 130 °C로 가열하자 10 min 안에 밝은 공극 신호가 배경 수준으로 줄었다. 가장 중요한 단서는 평균값 자체보다, 같은 전압 이력 아래 바로 이웃한 위치들의 손실률과 회복 경로가 달랐다는 점이다. [인쇄] pp.6–8, Fig. 5, Fig. 6, Fig. S7.

## 2. 메타 / 동기 / 질문

| 항목 | 내용 |
|---|---|
| 서지 | [인쇄] p.1, p.9, PDF 표지: *Matter* **9**, 102949; DOI `10.1016/j.matt.2026.102949`. 접수 2026-04-02, 수정 2026-06-02, 수락 2026-07-06, published 2026-07-31; 권호 표기일 2026-11-04. |
| 소속 | [인쇄] p.1. University of Michigan 기계공학·재료공학 및 MUSIC DOE Energy Frontier Research Center, University of California, Santa Barbara Materials Department. Kiwoong Lee의 present address는 Yonsei University Department of Battery Engineering. |
| 기여·공개 | [인쇄] p.9. E. Roman이 formal analysis, investigation, software, validation, visualization 담당. DOE MUSIC EFRC `DE-SC0023438`, NSF Graduate Research Fellowship `DGE-2241144`. J. Sakamoto는 Zakuro Inc. 창업자. 데이터·분석용 MATLAB 코드는 저자에게 합리적 요청으로 입수; 이 자료에 시계열 원본·코드가 들어 있다는 뜻은 아니다. |
| 문제 | 박리면의 접촉이 끊어지면 남은 접촉부를 통해 전류가 지나므로 분극과 임피던스가 커진다. 그러나 전압/EIS는 전극 쌍의 응답이고 사후 단면은 한 시점이다. **어느 자리가 먼저 벌어지며, 이미 생긴 공극이 정지·가열 중 같은 자리에서 닫히는가?** (pp.2–3) |
| 재료 선택 | Li와 비교적 안정하여 두꺼운 SEI의 기여가 클 것으로 예상하지 않은 LLZO를 택했다. 투명도만 높이면 되는 실험이 아니다. 오염·저밀도 때문에 처음부터 접촉이 나쁘면 관찰할 박리 과정 자체가 바뀌므로, 표면 처리와 저저항 계면 형성을 광학계 설계와 함께 했다. (pp.2–4) |

## 3. 핵심 수치 총정리 ★

### 3a. 무엇이 직접 측정량인가

| 물리량 | 값과 조건 | 표지·근거 / 해석 단위 |
|---|---|---|
| 광학 교정 | 가시광 투과율 약 60%, 패턴 분해 한계 약 2 µm | [인쇄] p.3, Fig. 1. LLZO 아래 Si 패턴으로 검사. 2 µm를 핵생성 반경으로 쓰지 않는다. |
| 공극 직경 | 박리 **후** PFIB-SEM 2–5 µm | [인쇄] p.6, Fig. 4, Fig. S6. 위치 선택 단면; 전극 전수의 최소·최대가 아니다. |
| 공칭 압력 / 전류 / 용량 | 1 MPa / 0.4 mA cm⁻² / 약 1.2 mAh cm⁻² 박리 | [인쇄] p.4, Fig. 3c, Table S1. [카드 산술] 초기 2 mAh cm⁻² 대비 약 \(1.2/2=60\%\) 제거(p.8); 모든 위치에 같은 두께가 남았다는 뜻이 아니다. |
| 박리 시 접촉손실 | 시야 약 12%; 내부 소영역별 피크 약 0–35% | [인쇄] p.7, Fig. 6, Fig. S7. 같은 전극 내 이질성이지 셀 간 오차막대가 아니다. |
| 휴지·회복 | 실온 OCV 10 min: 대체로 일정. 130 °C 10 min: 시야의 손실률 약 0%로 감소 | [인쇄] pp.6–7, Fig. 5, Fig. 6. **둘 다 1 MPa 유지**. 무가압 어닐 또는 냉각·제압 후의 결과가 아니다. |
| 셀 분극 | [판독] 약 41 → 69 mV, 후반 증가 가속 | Fig. 3c, p.5; 전압 눈금과 중간값은 §5.2. Li 대 Li 전극 쌍의 전압이지 LLZO 분해 개시전위가 아니다. |
| 초기 → 박리 말 계면 면적저항 | 18.48 → 48.74 Ω cm² | [인쇄] Table S1, SI p.6. [카드 산술] \(48.74/18.48=2.64\)배. 초기 PEIS와 박리 중 마지막 GEIS의 비교. |
| 벌크·총 면적저항 | 벌크 83.58 → 112.19, 총 102.06 → 160.93 Ω cm² | [인쇄] Table S1. 총저항 증가 전부를 계면 항으로 돌리면 안 된다. |
| 전류 집중 면적 | 전극 가장자리 피크 반치폭으로 추정한 면적 <1% | [인쇄] Note S1, SI p.2; 본문 p.3은 ∼1%. **전류장 계산**이지 공극 발생 확률 또는 공극 피복률이 아니다. |

**없는 물성:** [미확인] 이 셀의 독립적인 LLZO 이온전도도 σ·활성화에너지, Li 확산계수·크리프 계수, 이 시편에서 측정한 항복강도·탄성 텐서, ESW, 밴드갭, 박리/회복 τ, W_ad. 면내 형상의 면적저항에 펠릿 두께만 대입해 σ를 만드는 것은 원문 분석이 아니다.

### 3b. 전기화학 수치의 정본: Table S1

다음은 **전 항목 [인쇄]** SI p.6, Table S1(PDF 글 층). i는 초기 PEIS, ii–v는 박리 중 GEIS의 측정 번호로 Fig. 3b,c,e 및 Fig. S3에 대응한다. `cycle 73`은 73회의 완전 충·방전 수명시험을 뜻하지 않는다.

| 시점 | \(R_\mathrm{bulk}\) (Ω cm²) | \(Q_\mathrm{bulk}\) (F, 원표 표기) | \(R_\mathrm{int}\) (Ω cm²) | \(Q_\mathrm{int}\) (F, 원표 표기) | \(R_\mathrm{tot}\) (Ω cm²) |
|---|---:|---:|---:|---:|---:|
| i · PEIS cycle 1 | 83.58 | 1.21E−10 | 18.48 | 2.53E−05 | 102.06 |
| ii · GEIS cycle 19 | 85.18 | 1.22E−10 | 20.84 | 2.28E−05 | 106.02 |
| iii · GEIS cycle 37 | 89.2 | 1.25E−10 | 23.6 | 2.21E−06 | 112.8 |
| iv · GEIS cycle 55 | 95.3 | 1.36E−10 | 27.73 | 2.09E−05 | 123.03 |
| v · GEIS cycle 73 | 112.19 | 1.76E−10 | 48.74 | 1.05E−05 | 160.93 |

표에 그려진 회로는 \(R_\mathrm{uncomp}\)와 벌크·계면 각각의 \(R\parallel Q\) 가지를 직렬로 놓는다(SI p.6 쪽 그림). 표의 총값은 두 저항의 합이다. [카드 산술] \(112.19+48.74=160.93\); 전체 증가 \(160.93-102.06=58.87\) Ω cm² 중 벌크 항 증가는 28.61, 계면 항 증가는 30.26 Ω cm²이다. **상대 증가율**은 계면에서 훨씬 크다. iii의 \(Q_\mathrm{int}\)는 앞뒤보다 한 자릿수 낮게 인쇄되어 있어 단조 추세로 요약하지 않는다. 이 회로의 전기적 이완과 영상의 공극 폐쇄 시간은 다른 관측량이다.

### 3c. 문헌에서 소환한 수치 — 이 시료의 측정값과 구별

- [인쇄] p.2: 약 **1.4 MPa를 넘는** 적층압은 전기차 제조에 부담이 될 수 있다는 선행 문헌의 논의(ref. 20). 이 연구가 정한 자동차 상한이나 실험 스윕 상한이 아니다.
- [인쇄] p.2: 광학현미경 일반의 시간 분해능 **<0.1 s**, 공간 분해능 **∼1 µm**, mm급 시야를 장점으로 든다. **이 셀에서 검증한 매몰 계면 분해 척도는 ∼2 µm**이며 실제 연속 촬영 간격은 [미확인].
- [인쇄] p.4: 비슷한 연마·가열 후에도 LLZO 표면에 탄산염·수산화물 종이 최대 **15%** 남을 수 있다는 **선행 XPS**(ref. 43)를 인용한다. 여기서 처음부터 보이는 검은 점의 조성·분율을 XPS로 직접 측정한 것이 아니다.
- [인쇄] pp.6–8: 휴지 중 안정한 임피던스는 Lee et al.(ref. 13)의 결과와 비교한 것. 이 논문의 강점은 그 시간대의 **형태**를 관찰한 데 있다. 벌크 Li 항복강도와의 비교는 ref. 55를 따른다.

## 4. 재료 & 방법 — 같은 실험을 해석하기 위한 조건 ★

### 4a. 투명 LLZO 제조와 계면 전처리

다음 제조 조건은 [인쇄] p.8 Methods, 완성 펠릿의 특성은 [인쇄] p.3이다.

| 단계 | 실제 조건 |
|---|---|
| 원료 | Li₂CO₃ (1 µm, Alfa Aesar, Ward Hill, MA), La(OH)₃ (1 µm, Alfa Aesar, Ward Hill, MA), Al₂O₃ (0.05 µm, Mager Scientific, Dexter, MI), ZrO₂ nanopowder (30–60 nm, Inframat Advanced Materials, Manchester, CT). 원료별 순도 등급은 [미확인]. |
| 배합 | 명목 Li₆.₂₅Al₀.₂₅La₃Zr₂O₁₂에 맞춰 칭량. 입방상 안정화를 위해 Al 0.25 mol, 하소 시 Li 휘발과 Li 부족 pyrochlore La₂Zr₂O₇ 형성을 피하려 **10 wt% excess Li**(원문 표현). 최종 펠릿이 Li 10 wt% 과잉이라는 분석값은 아니다. 별도 복합재 부피 배합비 [미확인]. |
| 혼합·하소 | PM 100 planetary mill (Retsch), 350 rpm, 8 h, 5 min 밀링/5 min 휴지 반복. 12.7 mm 스테인리스 금형(MTI)에서 8,000 N·2 min 냉간 성형. MgO 보트에서 건조 공기 2 L min⁻¹, 1,000 °C·4 h 관상로(Carbolite) 하소. 보트 선택은 의도하지 않은 Al 도핑 방지 목적. |
| 치밀화 | 마노 유발로 분쇄, 75 µm 체질. 흐르는 Ar에서 rapid induction hot pressing, 47 MPa·1,225 °C·40 min. 이 압력은 **세라믹 제조압**. 상대밀도 ≥98%, 결정립 ∼1 µm. 다이아몬드 톱 절단 시 ∼1.1 mm 두께; 광학 평가 시 지름 12.7 mm·두께 약 1 mm. |
| 표면 | AutoMet 250 Pro 습식 연마(15, 6, 1, 0.5 µm 순), 펠릿당 10 N, head/base 210/60 rpm. 아세톤·에탄올 세척, Ar 글러브박스 400 °C·3 h. 목적은 거칠기와 탄산리튬·수산화리튬 오염 감소. 잔류 오염이 없다는 증명은 아니다. |
| 광학 검사 | 연마 직후 UV-vis로 투과율 측정. 리소그래피 Si 웨이퍼의 패턴을 펠릿 뒤에 두고 LLZO 전체 두께를 통해 구분되는 최소 척도를 확인(Fig. 1). |

### 4b. Li 증착, 셀 배치와 하중·온도 제어

- [인쇄] pp.3–4, 8: LLZO 열처리 직후 글러브박스 일체형 열증착기(Ångstrom Engineering)로 옮김. 스테인리스 shadow mask, Mo 도가니, Li **99.9%**(Alfa Aesar), Li 소스 **550 °C**, quartz crystal microbalance로 증착 두께 감시. 전극당 1 × 1 mm²·두께 10 µm, 2 mAh cm⁻². 증착 후 **250 °C·5 min** 계면 전처리. **400 °C는 LLZO 세정, 550 °C는 증착 소스, 250 °C는 초기 계면 형성, 130 °C는 공극 회복** 온도다.
- Fig. 2a에는 펠릿 한 면에 정방형 Li 패드가 2열 × 3개 있고 1 mm 축척이 있다(쪽 그림으로 봄, p.4). Li 쪽을 아래로 둬서 위쪽 광로를 비운다. PCB로 각 전극을 개별 선택한다. Fig. 3a에서 아래쪽의 인접 두 전극이 WE와 CE이고, Li는 WE에서 제거되어 CE에 석출된다.
- [인쇄] pp.4, 9, Fig. 2b, Fig. S2: 25 µm polyimide PCB, 내부 Cu 배선, **11 µm 두께의 ENIG 코팅 전기접점**. Cu pour로 전자기 간섭 감소, 충분한 배선 단면으로 저항 감소. 얇은 PCB 밑 실리콘층이 압력 균일화에 기여한다. 투명하고 단단한 사파이어 창과 스테인리스 상판, 네 모서리 스프링, 실시간 기계식 load cell. 명목 압력의 분모는 패드–접점 면적의 **합 6 mm²**이다. [카드 산술] \(1\ {\rm MPa}\times6\ {\rm mm^2}=6\ {\rm N}\)의 공칭 힘. 각 공극 가장자리의 국소 응력이 1 MPa라는 측정은 아니다.
- [인쇄] p.4: 실리콘 아래 스테인리스 디스크 히터, 열전대·외부 PID 폐루프 제어. Garolite 유리섬유 복합재 지그와 몸체로 단열. 유리창 너머 관찰 중에도 하중을 풀지 않는다. [미확인] 온도 상승 속도, 계면 자체의 시간별 온도, 각 픽셀에서의 압력 분포 실측.

### 4c. 전기화학과 촬영

- [인쇄] pp.4, 9, Fig. 3, Fig. S3: Bio-Logic SP-200, 차폐 BNC 글러브박스 피드스루. 초기 PEIS: **5 mV AC, 5 MHz–1 Hz, 1 MPa**. 박리 중 GEIS: **2 µA** 교란 전류, 같은 주파수 범위와 압력. DC 박리 전류밀도는 결과·Fig. 3c·Table S1 기준 **0.4 mA cm⁻²**; Methods의 단위 문제는 §10. [카드 산술] 한 1 mm² 작업전극의 공칭 DC 전류는 \(0.4\ {\rm mA\,cm^{-2}}\times0.01\ {\rm cm^2}=4\ \mu{\rm A}\).
- [인쇄] pp.4, 6–7: 약 1.2 mAh cm⁻²까지 박리 → 실온·개회로 10 min → 130 °C·10 min 가열. 압력은 전 과정 동일. 가장자리 집중을 피하려 전극을 교체한 비교가 아니라 **같은 위치**를 계속 추적한다.
- [인쇄] p.9: Keyence VHX-7000 디지털 현미경. **200×**로 박리 전·후 및 회복 후 영상, **400×**로 CE에 가까운 WE 모서리를 실험 내내 촬영하여 비디오 구성. Video S1은 박리·전압, S2는 회복, S3는 분할 예시로 원문이 지시한다. 이 카드에서는 첨부된 정지화상·곡선만 판독했다.
- [인쇄] pp.6, 9: 광학 영상과 SEM 좌표를 정합하여 공극/비공극 위치를 선택, 공기 노출을 피하는 이송 후 TFS Helios Hydra PFIB-SEM. SEM **2–5 kV·200 pA**(대전·인공물 억제), 단면 가공 Xe⁺ **30 kV·15–60 nA**. 이것은 *operando* 단면 SEM이 아니라 **박리 뒤의 독립적 형태 확인**이다.

## 5. 결과 — 절별 상세와 그림 실독

### 5.1 먼저 검증한 것: 투과도, 분해능, 면내 셀의 대표성

**Fig. 1a**(p.3): [판독] 가로 400–800 nm(100 nm 눈금), 세로 투과율 0–100%(50%p 눈금), 청색 곡선 하나. 약 **54%**(400 nm) → **61%**(500 nm) → **63%**(600 nm) → **64%**(700 nm) → **67%**(800 nm); 선 중심을 눈금 사이에서 보간한 오차 약 ±1–2%p. 중간 파장대에서 기울기가 작고 뚜렷한 피크나 급락이 없다. 투과율이 높다는 사실만으로 매몰 공극이 해상된다고 단정하지 않고, Fig. 1b,c에서 LLZO 뒤 Si 패턴을 직접 보았다([인쇄] 2 µm 축척·본문 분해 척도). Fig. 2의 가압 창은 이 광로를 막지 않는다.

**Fig. S1**(SI p.3): 면내 두 전극 아래 전류장을 그린 COMSOL **단면 계산**. [판독] x 눈금 0.2 mm, y 눈금 0.1 mm 기준 LLZO는 \(y\simeq0–1.0\) mm, 대향하는 전극 안쪽 끝은 \(x\simeq-0.25,+0.25\) mm, 바깥 끝은 약 −1.25,+1.25 mm(±0.02–0.04 mm); 간격 약 0.50 ± 0.04 mm. 색 막대 단위 mA cm⁻², 표시 눈금 0.5 간격. 깊은 내부는 주로 어두운 청색(대략 0–0.5), 안쪽 끝 바로 아래는 청록–황색(국소적으로 대략 1–3, 색 판독 오차 적어도 ±0.5), 양쪽 가장자리에서 유선이 휜다. 극소 면적의 **정확한 최대값은 색 막대 끝값으로 정할 수 없다**. 저자는 전극 중심을 지나는 선의 양 끝 피크 반치폭으로 집중 면적을 평가했다([인쇄] <1%, Note S1). 따라서 면내 기하의 대부분이 통상적 두께 방향 셀과 크게 다르지 않다는 것이 저자의 논거이지, 모든 위치의 전류가 같다는 뜻은 아니다.

### 5.2 박리: 같은 시간축에서 본 밝은 점, 분극, 임피던스

**Fig. 3c**(p.5): [판독] x축 면적용량(주 눈금 0.5 mAh cm⁻²), y축 셀 전압(0.02 V 눈금). 검은 마커 i–v를 선형 보간하면 다음과 같다. 끝 용량은 본문 인쇄값을 우선했다.

| Fig. 3c 시점 | 면적용량 (mAh cm⁻²) | 전압 (mV) | 해당 광학상 |
|---|---:|---:|---|
| i | 0 [인쇄] | ≈41 | 박리 전의 배경·기존 암점 |
| ii | ≈0.31 | ≈43 | 국소 밝은 점 등장 |
| iii | ≈0.62 | ≈47 | 새로운 점과 기존 점의 팽창; 모서리 쪽에는 암색도 관찰 |
| iv | ≈0.93 | ≈51 | 밝은 영역 확대·연결 |
| v | ∼1.2 [인쇄] | ≈69 | 후반 분극 증가가 가파름; 접촉손실과 국소 고갈이 공존 |

[판독] 오차 약 ±0.02 mAh cm⁻², ±1 mV. 초기에는 분극이 수 mV 변할 때도 광학 신호가 변한다. Fig. 3d의 넓은 시야 축척은 **50 µm**, Fig. 3e 확대도는 **10 µm** [인쇄]. Fig. 3e의 검은 윤곽은 **마지막 v 프레임**의 공극 외곽을 앞 프레임들 같은 위치에 겹친 것이다. i에서 이미 그 면적이 비어 있었다는 뜻이 아니다. 확대 시야에서 박리가 진행되며 프레임당 **1–5개** 밝은 점이 나타난다고 저자는 기술한다([인쇄] p.6). 시간 간격과 전극 전면의 개수 밀도가 없으므로 핵생성률로 환산할 수 없다.

**Fig. 3b / Fig. S3**(p.5 / SI p.5): 같은 다섯 스펙트럼을 각각 중첩·분리해 보여 준다. Fig. 3b 마커는 i 검은 원, ii 붉은 사각, iii 청색 삼각, iv 황색 마름모, v 녹색 원. Fig. S3에서는 색이 **주파수**이고, 별 **0.16 MHz**, 마름모 **22 Hz**, 색 막대 끝 **5 MHz/1 Hz** [인쇄]. 큰 고주파 호 오른쪽의 작은 저주파 호가 후반에 특히 커진다. 아래는 **점 좌표**의 판독으로, 절편 외삽 또는 Table S1의 회로 적합값이 아니다.

| 스펙트럼 | 큰 호의 꼭대기 부근 \((\mathrm{Re},-\mathrm{Im})\) | 두 호 사이 골의 Re | 22 Hz 점 \((\mathrm{Re},-\mathrm{Im})\) | 저주파 쪽 마지막 점 Re |
|---|---|---:|---|---:|
| i | ≈(57, 44) | ≈86 | ≈(94, 4) | ≈100 |
| ii | ≈(57, 44) | ≈89 | ≈(98, 5) | ≈105 |
| iii | ≈(57, 43) | ≈94 | ≈(103, 5) | ≈111 |
| iv | ≈(58, 50) | ≈100 | ≈(111, 6–7) | ≈121 |
| v | ≈(58, 50) | ≈126 | ≈(145, 11) | ≈164 |

[판독] Fig. S3의 각 행에서 Re와 −Im **25 Ω cm²** 간격을 보간(호 꼭대기는 이산점이므로 Re 약 ±3–5, 나머지 좌표 약 ±1–3 Ω cm²). 고주파 끝은 모두 Re ≈0–2 Ω cm²에 모인다. 0.16 MHz 별 표지는 i–v에서 Re 약 44, 43, 43, 43, 39 Ω cm²에 위치한다(같은 판독 오차). 큰 호의 높이가 계속 단조 증가한다기보다는 **저주파 쪽으로 뻗는 범위와 마지막 계면 호의 폭**이 뚜렷이 늘어난다. 저자는 접촉 면적이 좁아져 전류 통로가 수축하는 효과(constriction)를 후반 \(R_\mathrm{int}\) 증가와 연결한다. 국소 공극 지도를 단일 Nyquist 곡선에서 복원한 것은 아니다.

### 5.3 같은 시야의 밝은 부분과 어두운 부분은 다른 현상이다

- **밝은 점 — 공극.** 박리하면서 생기고 밝기·면적이 증가한다. 저자 해석은 접촉이 유지된 금속의 거울반사에 비해 공극 자리가 빛을 더 확산 반사한다는 것. 크기, 형상, 거칠기, 각 상의 굴절률도 명암에 영향을 준다(p.5). 박리 전부터 있는 밝은 **직선 연마흔**은 공극 발생 위치를 지배하는 것으로 보이지 않았다(p.6).
- **개수와 크기가 동시에 변한다.** 초기에는 가장자리 핵생성이 먼저, 이어 안쪽으로 진행하는 전선과 내부의 산발적 핵생성이 함께 보인다. 가까이 생긴 공극은 합쳐지고, 일부는 가압 중 사라진다. 액체 전해질 Li 표면의 pit처럼 핵생성이 일찍 끝나고 성장만 남는 순차 모형으로 설명하기 어렵다(pp.5–6, Fig. 3e, Fig. S5).
- **검은 영역 — 공극 마스크와 구별.** 이미 제작 직후 있던 암점은 불순물 가능성. 깊은 박리 중 가장자리에서 시작해 안쪽으로 번지는 암색은 **국소 Li 재고의 소진**과 연결한다. Fig. S4에서 void는 집전체 쪽에 금속 Li가 남되 LLZO와만 떨어진 자리이고, depletion은 해당 위치의 집전체–LLZO 사이 Li를 다 쓴 상태다. 가스에 새로 노출된 Li가 글러브박스 미량 N₂/O₂/H₂O/CO₂ 등과 반응해 solid–gas interphase(SGI)를 만들 가능성, 또는 박리 중 표면 형태 변화도 암색의 설명 후보이다. 영상만으로 상을 화학 동정하지 않았다(pp.4–5, 7–8).
- **단면 검증.** Fig. 4a,b(쪽 그림으로 봄, p.6)와 다른 위치의 Fig. S6a,b(SI p.9)는 각각 **연속 계면 대 어두운 빈 공간이 있는 계면**을 나란히 보여 준다([인쇄] 축척 각 1 µm). 저자가 보고한 직경 2–5 µm는 이 단면 근거다. 분할 마스크가 설명하는 것을 독립적으로 확인하지만, 광학 픽셀 하나마다 빈 공간의 높이·부피까지 교정하지는 않는다.

### 5.4 실온 휴지와 열회복 — Fig. 5, Fig. 6

Fig. 5a,b(p.7, **쪽 그림으로 봄, 크롭 아님**)는 각 구간의 첫 프레임 공극 외곽을 고정해 뒤 프레임과 비교한다([인쇄] 각 다섯 프레임, 10 µm 축척). 실온에서는 밝은 부분이 윤곽 내에 남고, 가열 초기에는 줄면서 금속성 명암이 되돌아온다. 장시간 가열 시 새 암색 영역도 확대된다. 따라서 저자의 표현은 **partial recovery**이며, 열처리로 원래의 화학적 계면까지 되돌렸다는 주장이 아니다.

**Fig. 6**(p.7): [판독] 단일 검은 곡선, x축 50 min 간격, y축 접촉손실 5%p 간격. 색 띠는 순서대로 박리·휴지·회복이다. 다음은 눈금 선형 보간(시간 약 ±2–3 min, 분율 약 ±0.3–0.5%p; 처리 시간은 본문 인쇄값 우선).

| 구간 | 곡선에서 읽히는 특징점 |
|---|---|
| 초기 바닥 | 시작 약 0.9%, 약 20 min에 약 0.6%, 100 min에 약 1.3%. 저자는 **박리 전 비영점**을 분할 알고리즘이 잡는 배경 잡음 때문이라고 설명한다. |
| 박리 후반 | 약 150 min에 3%, 180 min에 5.6%, 200 min에 7.5%, 210 min 부근 10%. 마지막으로 갈수록 기울기가 커진다. 보라색 구간은 그림 시간 약 226 min에서 끝난다. 박리 말기 약 **12%**는 [인쇄] p.7. |
| 휴지 | 실온·10 min [인쇄]. 손실은 약 12–13% 부근에 머문다. 작은 꼭대기 약 12.7%는 유의한 추가 성장이나 회복 시간 상수를 정할 근거가 아니다. |
| 회복 | 130 °C·10 min [인쇄]. 회복색 띠 시작 후 약 5 min에서 약 5%, 끝(전체 그림 시간 약 246 min)에서 약 1%. 저자의 서술은 **∼0%**. 초기 배경에 가깝다는 의미로 읽는다. |

**시간 판정:** 분 단위로 회복이 진행되는 것은 판독할 수 있으나, 단일지수 적합, 온도 이력 보정, 개별 공극별 수축률·잠복시간은 제시되지 않는다. 실온에서 변화가 분해되지 않았다는 사실로 무한 수명이나 엄밀한 \(\tau>10\) min을 산출할 수도 없다.

### 5.5 평균 12%가 숨기는 위치차 — Fig. S7

[인쇄] p.7, SI p.10: 시야를 48개로 나눈 뒤 **전극 내부 35개**를 분석했다. 본문이 보고한 **모든 소영역 피크 범위**는 ∼0–35%. Fig. S7a–d는 그중 네 곳의 예로, 왼쪽 정지화상 i–v는 **박리 중**, 오른쪽 곡선은 **박리·휴지·회복 전체**다.

| Fig. S7 위치 | 초반 | 중·후반 | 피크와 가열 뒤 |
|---|---|---|---|
| a | ∼100 min까지 거의 0% | 150 min ∼1–2%, 200 min ∼7% | 피크 ∼16%, 끝 ∼3% |
| b | 오래도록 0% 부근 | 150 min ≤1%, 200 min ∼3% | 피크 ∼8%, 끝 ∼3–4% |
| c | 초기 ∼1% | 150 min ∼3%, 200 min ∼18–20% | 피크 ∼31%, 끝 ∼0% |
| d | 초기 ∼1–2% | 150 min ∼8–10%, 200 min ∼20–22% | 피크 ∼35%, 끝 ∼0% |

[판독] SI p.10의 각 검은 곡선, x 50 min·y 10%p 눈금 간 보간. 시간 약 ±4 min, 분율 약 ±1–2%p. Fig. S7e의 평면 COMSOL 지도는 [인쇄] 0, 1, 2.1, 3.1, 4.2, 5.3, 6.4 mA cm⁻² 색 눈금. [판독] x축 1 mm, z축 0.2 mm 눈금에서 두 사각 중심은 \(x\approx-0.75,+0.75\) mm, 상하 가장자리는 \(z\approx\pm0.5\) mm(약 ±0.05 mm). 중심은 대체로 0–1 색대, 테두리는 더 밝고 서로 마주보는 모서리에 황–적색 극대가 국한된다. Fig. S7f는 같은 WE의 관찰 부분과 a–d 위치를 표시한다([인쇄] 50 µm 축척). **서로 붙은 c·d도 면적 증가 시점이 다르다.** 전극 윤곽에서의 전류 집중은 가장자리 발현 순서를 설명하는 데 유용하지만, 내부 모든 차이를 기하만으로 예측하지는 못한다.

## 6. 기전 종합 — 관측과 저자 해석을 분리해서 읽기

| 직접 본 것 | 저자의 설명 또는 제안 | 그 설명으로 확정되지 않는 것 |
|---|---|---|
| 낮은 초기 \(R_\mathrm{int}\)에서도 밝은 점이 불균일하게 생기고 전압 급상승보다 먼저 보임 | 금속에서 Li를 제거하는 속도가 확산·점소성 유동에 의한 보충을 국소적으로 앞설 수 있다. 구조·화학·기계 불균일성이 전류를 집중시킬 수 있다. (pp.2, 5–6) | 확산과 크리프의 분담, 실제 vacancy 축적량, 약한 점착 위치가 첫 핵이었다는 인과관계 |
| 전극 끝에서 조기 발생, 안쪽에서도 새 공극·합체 발생 | 계산된 전극 가장자리 집중과 일치. 이미 생긴 공극 **둘레**의 전류 집중도 성장에 기여할 수 있다. (pp.2–3, 5–6) | Fig. S1은 시시각각 변하는 개별 공극 가장자리 전류장의 실측이 아니다. |
| 기록 시야 손실률과 전압·계면 임피던스가 후반에 함께 가파르게 증가 | 접촉 통로의 수축이 저항 증가에 기여. 전기화학은 전역 평균 성격, 광학은 국소 기하를 제공한다. (pp.4–7) | \(R\propto1/A_\mathrm{contact}\)만으로 이 시야와 셀 전체를 일대일 대응시키는 법칙 |
| 1 MPa·실온 휴지 중 밝은 영역이 거의 수축하지 않음 | 이 조건에서는 압력만으로 빠른 재젖음이 일어나지 않음. 압력, 전극 두께, 온도, Li 순도, 휴지 시작 시 계면 상태가 관련될 수 있다. (pp.6–8) | 벌크 항복강도를 넘으면 반드시 모든 공극이 닫힌다는 기준, 혹은 어떤 압력에서도 닫히지 않는다는 결론 |
| 동일 압력에서 가열하면 밝은 영역이 줄고 일부 금속성 명암이 회복되나 암색 영역도 성장 | 열이 공극 붕괴·재젖음과 부반응 **양쪽**을 가속. (pp.7–8) | 가열이 평형 W_ad를 높였다는 증거, 전극 전체의 완전한 전기화학 성능 복원 |

## 7. 우리 DFT·W_ad 보고서와의 대조 ★★

| 비교 축 | 이 논문 | 우리 기준선 및 사용 판정 |
|---|---|---|
| 실제 계면 / 점착 | 산화물 Li–Al:LLZO, 열증착·전처리한 박막을 **가압한 채** 영상화. 점착·분리 실험 없음. | comp1·modelc는 황화물 argyrodite 계열이다. 계면 화학도 하중 경로도 달라 **W_ad 절대값이나 계 간 점착 순위의 검증점이 아니다.** |
| 기계 | 압력·온도를 정해 놓은 상태에서 **얼마나 접촉이 남고 얼마나 빨리 돌아오는지** 측정. 탄성계수는 안 잼. | [D]에서 comp1 → modelc는 \(E_\mathrm{VRH}\) 증가와 \(B_0\) 감소가 공존한다. 어느 하나의 벌크 강성 순위도 이 실험의 Li 유동·계면 폐쇄 순위를 주지 않는다. |
| 수송 | 전극 쌍 EIS·분극·전류 집중 FEM. 금속측 Li 보충과 SE측 이온 통로가 함께 관여한다. | [D]에서 modelc는 comp1보다 **MLIP-MD** 벌크 Li 확산이 빠르고 단일 궤적 기준 활성화에너지가 낮다. 이는 **SE 내 이동**의 비교로, Li 금속이 공극을 메우는 속도와 다르다. |
| 산화 / 전자구조 | ESW·전자 밴드·결합 분석 없음. 어두운 이차상 생성을 언급하나 산화 onset 측정이 아님. | [D] 두 기준 조성 사이 S 제한 분해 onset은 같고 전자구조는 유사하다. 이 실험으로 그 순위·절대값을 지지하거나 반박하지 않는다. |

**보고서 8-1(생성):** “작은 계면 면적저항에서 출발해도 박리 중 국소 공극이 생기며, 전역 분극보다 영상이 일찍 이를 포착한다”의 근거로 쓸 수 있다(Fig. 3, Fig. 4, Fig. S6, Table S1). **보고서 8-4(회복):** “동일 압력에서 실온 휴지와 열처리의 시간 응답은 다르다”의 근거로 쓴다(Fig. 5, Fig. 6, Fig. S7). 어느 쪽도 **정적 분리일 → 공극률**의 변환식을 제공하지 않는다.

## 8. DFT / 계산 방법 ★

- **원자 단위 계산 없음.** DFT code/version, functional·vdW, PAW/pseudopotential, k-mesh, cutoff, supercell/nat, DFT+U, 무질서 처리(SQS·열거 포함), AIMD ensemble·시간·thermostat, MLIP 학습·추론 모두 해당 없음. XPS도 이 연구의 수행 기법이 아니다.
- **실제 계산은 전류 분포 FEM.** [인쇄] pp.3, 8–9, SI p.2 Note S1, Fig. S1, Fig. S7e. Kazyak et al.의 면내 형상 모형을 변형해 전극 근방 SE의 전류밀도·전기장을 조사한다. 전극 간격/전해질 두께의 해당 비에서 면내·두께 방향 형상의 분포 차가 크지 않다는 선행 비교에 기반한다. 전극 중앙선을 따라 양 가장자리 피크의 full width at half maximum을 추출해 집중 면적이 작다는 것을 확인한다.
- **계산의 경계:** [미확인] COMSOL 버전, 메시 수렴성, 전도도 입력값·경계조건 일람, 공극마다 적용한 기계·확산 구성식. 이 논문의 그림은 **초기 셀 기하에 따른 전류 집중**을 설명하며, 공극의 성장·소멸을 적합한 시간 의존 접촉역학 계산이 아니다. SI p.11이 모형의 선행문헌으로 제시한 논문은 Kazyak et al., *Li Penetration in Ceramic Solid Electrolytes: Operando Microscopy Analysis of Morphology, Propagation, and Reversibility*, DOI `10.1016/j.matt.2020.02.008`.

## 9. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1a–c | UV-vis 한 곡선, 투명 LLZO를 통과해 본 Si 미세 패턴, 2 µm 축척 | 검출 가능 척도와 공극 실측 직경을 구분하는 교정. |
| 2a,b | 같은 면 Li 패드 배열과 창–LLZO–Li–PCB–실리콘–히터–하중계 단면. **쪽 그림으로 봄 (크롭 아님)**, p.4 | 이미지를 찍으려고 압력을 제거한 실험이 아님을 보여 준다. |
| 3a–e | WE/CE·관찰 모서리 위치, i–v EIS와 용량–전압 곡선, 넓은 시야와 같은 위치 확대 추적 | 전역 분극 급증 전의 국소 발생. v 프레임의 윤곽 중첩을 초기 공극으로 잘못 세지 말 것. |
| 4a,b | 위치 대응 단면, 연속 접촉 대 2–5 µm 공극. **쪽 그림으로 봄 (크롭 아님)**, p.6 | 광학 밝기 해석의 독립적 검증으로 가장 중요한 그림. |
| 5a,b | 실온 휴지와 130 °C 회복에서 최초 윤곽 내 밝기 변화 비교. **쪽 그림으로 봄 (크롭 아님)**, p.7 | 같은 압력에서 다른 회복 경로. 밝기 감소와 암색 이차상 출현을 함께 볼 것. |
| 6 | 시야의 이진 접촉손실률–시간; 박리 후반 상승, 휴지 고원, 가열 급락 | 회복 검증 곡선 후보. 시야·처리 시간·배경과 함께 인용. |
| S1 | 면내 두 Li 전극과 LLZO 내부 전류장 단면, 마주 보는 끝에서 집중 | 가장자리 우선 발생의 기하학적 설명. Note S1의 <1%는 집중 면적. |
| S2 | 왼쪽 도금 관통홀과 오른쪽 접촉 패드를 개별 Cu 배선으로 연결한 PCB, 1 mm 축척 | 전극 선택과 광로 확보를 동시에 달성한 전기 접촉 설계. |
| S3 | i–v Nyquist 스펙트럼을 분리, 주파수 색상과 두 기준 주파수 표시 | 고주파 벌크 호와 저주파 계면 호의 변화를 Table S1과 대응. |
| Table S1 | 다섯 시점의 벌크·계면 \(R,Q\), 총 \(R\). **수치는 SI p.6 글 층** | EIS 좌표 판독보다 표 적합값을 우선; 전후 계면저항과 총저항을 혼용하지 않는다. |
| S4a–c | 초기 접촉 → 잔류 Li 아래 계면 공극 → 깊은 박리에서 완전 고갈 위치와 공극 공존 | 금속 재고 소진과 점착 접촉 상실을 별도 상태로 모델링. |
| S5a,b | 다섯 박리 시점의 광학 원상과 이진 마스크, 10 µm 축척. 초반 산발적 흰 점이 후반 연결 영역으로 확대 | 마스크의 흰색은 밝은 공극 후보이며 검은 픽셀이 전부 건전 접촉이라는 뜻은 아니다. |
| S6a,b | 추가 위치의 PFIB-SEM 단면에서 밀착부와 공극부 대조, 1 µm 축척 | Fig. 4의 형태 판정을 다른 위치에서도 확인. |
| S7a–f | 네 소영역 영상·접촉손실률 곡선, 전류장 평면도와 실측 위치 지도 | 시야 평균에 더해 국소 피크와 발생 시점을 비교하는 검증 기준. |

## 10. 비판 — 원문 내부 불일치와 판독 경계 ★

1. **GEIS의 DC 단위.** [인쇄] p.9 Methods는 “at a fixed current of 0.4 mAh/cm²”에 해당하는 단위를 쓴다. mAh cm⁻²는 전류밀도가 아니라 **면적용량**이다. 결과 p.4, Fig. 3c 캡션, Table S1은 일관되게 박리 **0.4 mA cm⁻²**이고, 별도로 종점 **약 1.2 mAh cm⁻²**를 준다. 절차를 인용할 때 이 둘을 분리한다.
2. **용량–전류 환산 시간과 Fig. 6의 경과 시간.** [카드 산술] \(1.2/0.4=3.0\ {\rm h}=180\ {\rm min}\)의 등가 정전류 박리 시간(pp.4–5)인 데 비해, [판독] Fig. 6의 보라색 구간은 **약 226 ± 3 min**이다. 전 구간에 일정 DC가 빠짐없이 흘렀다고 가정하면 \(0.4\times226/60\simeq1.51\ {\rm mAh\,cm^{-2}}\)로 Fig. 3의 약 1.2와 맞지 않는다. GEIS 포함 실험 경과시간과 순 박리 시간의 대응표·원 로그는 [미확인]. **차이를 전부 EIS 소요시간으로 단정하지 않는다.**
3. **회복 종점과 ‘0’.** [인쇄] p.7은 “∼0%”; [판독] Fig. 6에서는 말점 약 **1%**, 시작 배경도 약 **1%**다. 반올림·배경 수준에서는 양립한다. 그러나 국소 곡선 중에는 끝에 수 %가 남고(Fig. S7a,b), 암색 이차상은 밝은 마스크에서 빠진다. 정확한 0.00%나 전면 완전 재젖음으로 인용하면 원문보다 강해진다.
4. **투과율 요약의 범위.** [인쇄] pp.1, 8은 “>60%”, p.3은 “approximately 60% across the visible spectrum”. [판독] Fig. 1a의 400 nm 끝은 약 54%, 장파장 쪽은 60%를 넘는다. 가시광 **대표값**으로는 정합하지만 전 파장 하한이 >60%인 것으로 쓰지 않는다.
5. **모형 기하와 실제 금속 두께.** [판독] Fig. S1의 회색 전극 블록은 y축에서 약 1.00–1.09 mm(높이 ∼0.09 ± 0.02 mm)로 그려져 있다. [인쇄] p.8의 증착 Li는 **10 µm**다. [카드 산술] 그려진 높이 \(0.09\ {\rm mm}\simeq90\ \mu{\rm m}\)는 명목 막의 약 9배. 블록이 가시성을 위한 그림인지 실제 FEM 고체 두께 입력인지는 [미확인]. 이 그림에서 Li 두께를 채택하지 않는다.
6. **표기의 혼선.** p.5 가스 접근 경로 설명에 “Li-SI interface”라는 표기가 보인다(쪽 그림). 연구 대상·단면·Fig. S4의 접합은 **Li–SE(LLZO)**이며, Si 웨이퍼는 Fig. 1의 **분해능 검사**에만 쓴다.
7. **범위의 한계.** 단일 SE, 단일 공칭 압력, 단일 박리 전류, 실온 뒤 단일 가열 조건의 연속 시험이다. 무압 가열, 더 높은 압력의 실온 휴지, 가열 후 냉각·제압·재박리 성능의 대조가 없다. “같은 압력에 열을 더하면 더 빨랐다”는 비교는 강하지만 “열이 어떤 압력 증대보다도 효과적”이라는 보편 순위는 시험하지 않았다. 35개 소영역을 35개 독립 셀로 셀 수도 없다.

## 11. Post-processing — 원문 분석과 카드 판독

**영상 처리 [인쇄] SI p.2 Note S2, Fig. S5, 본문 p.7.** 저자는 MATLAB에서 2-D Gaussian smoothing(표준편차 **5 pixels**, filter size **9 pixels**)으로 잡음을 낮추고 강도 구간 (0, 0.67)을 (0, 1)로 선형 매핑해 대비를 높였다. 면적 분석 절차로는 **raw image의 green channel 추출 → 강도 0.53 미만 배제 및 이진화 → 100 pixels 미만 객체 제거**를 명시한다. 보기에 좋은 대비 영상 그 자체를 면적 측정값으로 쓰는 것이 아니다.

\[
  \%\,\mathrm{contact\ loss}
   =100\frac{N_\mathrm{white}}{N_\mathrm{total}}
   \qquad\text{[인쇄, Note S2; Fig. 6, Fig. S7].}
\]

- 분자는 선정된 **밝은** 객체의 투영면적이다. 원래의 검은 불순물, 깊은 박리 뒤의 depletion·SGI, 해상도 미만 공극에는 같은 감도로 반응하지 않는다. [미확인] µm/pixel 교정값, 문턱값 변화에 대한 민감도·분할 오차막대·독립 검증 마스크. 따라서 100 pixels를 특정 공극 직경으로 변환하지 않았다.
- Fig. 3e와 Fig. 5의 수동 외곽선은 **같은 위치에서 변화가 있었는지 보기 위한 보조선**이다. 정량 분율은 이진화된 흰 픽셀 수로 구한다. Fig. S5의 예시 시야와 Fig. 6 전체 기록 시야의 말단 흰 면적이 달라 보이는 것은 당연하다.
- EIS는 Table S1의 등가회로 항을 사용하고, 전류 집중 면적은 Note S1의 반치폭 추정으로 얻었다. 카드 §5의 곡선 값은 첨부 그림의 눈금 보간이며 새 회로 적합·픽셀 재분할·지수함수 적합을 수행하지 않았다. NEB/Bader/COHP/DOS/ELF/grand-potential 후처리 없음.

## 12. 적용 인사이트 ★

1. **박리 모델의 첫 검증점은 최대 분극이 아니라 첫 공극의 장소와 시점이다.** 에지 전류 집중을 모형에 넣더라도 내부에서 계속 생기는 공극과 가까운 영역끼리의 큰 손실률 차이를 함께 재현하는지 본다. 시야 평균 곡선 하나에만 맞추면 성장과 새 핵생성의 기여를 뒤바꿔도 드러나지 않는다.
2. **점착일과 재접촉 동역학의 역할을 분리한다.** 정적 W_ad는 접촉·분리 상태의 에너지 비교에 쓸 수 있지만, 고정 압력 아래 금속이 빈 공간을 채우는 시간은 물질 이동·변형·온도·남은 Li 재고에도 의존한다. DEM/FEM에 연결할 때는 Fig. 6의 **휴지 고원과 열처리 급락을 모두** 독립 검증 대상으로 두는 편이 낫다. 이 논문으로 W_ad를 역적합했다고 하지 않는다.
3. **회복의 판정 기준을 둘로 둔다.** 광학 마스크가 배경 수준으로 돌아오는 것과, 화학적으로 깨끗한 전기적 접촉·반복 수명이 되돌아오는 것은 다르다. 후자를 주장하려면 같은 시야의 계면 화학, 냉각 후 EIS 및 후속 박리 성능을 별도로 확인해야 한다.

## 13. 인용 가능 문장 — 원문 영문과 위치

아래는 카드의 번역·재서술이 아니라 원문 문장이다. 면적·조건의 범위는 §0과 함께 인용한다.

**관찰 설계·조건**

1. “The relative stability of the Li/LLZO system is a primary motivation for choosing this SE, as significant SEI (solid electrolyte interphase) formation is not expected.” (p.3)
2. “Viewing through the SE, patterned features as small as 2 μm could be resolved (Figure 1C).” (p.3)
3. “The stack pressure is measured in real time, using an integrated mechanical load cell.” (p.4)
4. “To observe void formation, a current density of 0.4 mA/cm² was applied between the working and counter electrodes.” (p.4)
5. “A constant stack pressure of 1 MPa was maintained throughout the duration of the experiment.” (p.4)
6. “Based on this analysis, we calculate that current focusing occurs in less than 1% of the electrode area.” (SI p.2, Note S1)

**박리·공극 판정과 기전**

7. “As stripping proceeds, the low-frequency semicircle grows, consistent with an increase in the interfacial resistance.” (p.4)
8. “As stripping proceeds, we observe the nucleation and growth of new features along the interface, which are characterized by bright contrast.” (p.4)
9. “We interpret the bright contrast in the locations of voids to be a consequence of locally diffuse reflectance, in contrast to the more specular reflection along the Li-LLZO interface in the adjacent regions where contact is maintained.” (p.5)
10. “Operando observation shows the earliest void formation near the edges, which is consistent with COMSOL simulations (Figure S1).” (p.5)
11. “As stripping proceeds, a front of void nucleation propagates inward from the edges, and new nucleation locations also appear in sparse regions within the interior of the Li-SE contact area (see ‘‘quantitative analysis’’ and Figure S7).” (p.5)
12. “However, these results show that an interface can be fabricated with relatively low charge-transfer resistance but may still have localized variations in the morphological evolution.” (p.6)
13. “Despite the current focusing that occurs at void edges, the transition from void nucleation to growth is not abrupt, and new nucleation events are observed to continue throughout stripping.” (p.6)
14. “Voids that nucleate close together are more likely to merge.” (p.6)
15. “Some voids even disappear after they are formed due to the applied stack pressure.” (p.6; 압력에 대한 귀속은 저자 해석)
16. “These voids are 2–5 μm in diameter, consistent with previous studies of voids using multiple methods.” (p.6)

**휴지·가열·정량화·한계**

17. “After stripping, a 10-min rest period under constant stack pressure of 1 MPa is maintained.” (p.6)
18. “This suggests that under the conditions used in this study, the stack pressure alone is insufficient to collapse the voids and rewet the interface during this open-circuit rest period.” (p.7)
19. “The fact that the voids do not fully collapse may be attributed to a variety of factors including stack pressure, electrode thickness, temperature, Li purity, and the state of the interface at the beginning of rest.” (p.7)
20. “The cell was heated to 130°C for 10 min, and constant stack pressure of 1 MPa was maintained.” (p.7)
21. “In the early stages of recovery, the contrast appears to return to the metallic color, indicating that re-wetting of the interface is possible.” (p.7)
22. “This illustrates that caution must be taken during thermal re-wetting of the surface, as higher temperatures can also accelerate secondary phase formation due to the faster kinetics of side reactions.” (p.7)
23. “In regions where this secondary phase does not appear, almost all voids appear to shrink or rewet (Figure 5B).” (p.7)
24. “We note that the calculated contact loss is not initially zero before stripping because the segmentation algorithm can detect background noise from the microscope images.” (p.7)
25. “For example, the peak % contact loss in these 90 × 90 μm² regions varies from ∼0% to ∼35%.” (p.7)
26. “For Figures 6 and S7, % contact loss was estimated by dividing the number of white pixels by the total number of pixels and multiplying by 100.” (SI p.2, Note S2)

## 14. 주의 / 한계 — 수치 인용 규율

- **2 µm = 광학 검출 척도**, **2–5 µm = 선택 단면 직경**, **12% = 기록 시야 손실**, **0–35% = 소영역별 피크 범위**. 검출 척도 아래의 공극, 단면 밖의 크기 분포, 3차원 공극률은 [미확인]. [인쇄] pp.3, 6–7.
- **압력을 유지한 상태**에서 읽은 값이다. 누른 뒤 압력을 빼고 남은 접촉, 냉각 후 잔류 응력, 인장 박리 일과 비교할 수 없다. [미확인] 제압 후 면적·힘–변위 데이터.
- **회복 10 min은 τ가 아니다.** 전압 및 Table S1은 주로 박리 구간에 대응한다. 가열 뒤 잃었던 저항이 같은 비율로 회복됐다는 수치, 가열 후 사이클 수명 이득도 [미확인].
- 전압·EIS와 같은 방향으로 움직여도 영상 한 장의 **국소 면적 분율은 전극 쌍 전체의 전기화학적 활성면적**과 같지 않다. 특히 가열로 밝은 점이 어두워졌다는 사실만으로 그 픽셀에 반응 가능한 금속 접촉이 돌아왔다고 정량할 수 없다.

## 15. 기법 용어 미니사전

| 용어 | 이 논문에서의 뜻 |
|---|---|
| Stripping / plating | WE의 금속 Li가 산화되어 빠져나가고 CE에서 다시 석출되는 과정. 관찰 대상은 **stripping 쪽**이다. |
| Void / depletion | 앞의 것은 금속 Li가 남아 있지만 SE에서 떨어진 자리, 뒤의 것은 그 위치의 금속 재고가 다 소진된 상태(Fig. S4). |
| Rewetting | Li가 이전의 공극 자리에 다시 접촉하는 현상. 여기서의 지표는 광학 명암과 면적 변화이며 평형 접촉각 측정이 아니다. |
| PEIS / GEIS | 전압 교란 / 전류 교란에 대한 임피던스 분광. 초기 계면과 박리 도중 계면 상태를 각각 추적한다. |
| Constriction | 접촉이 일부만 남아 이온 전류 통로가 좁아지는 효과. 단순 표면 반응속도 변화와 구별할 필요가 있다. |
| PFIB-SEM | 플라즈마 집속 이온빔으로 선택 위치를 절단하고 SEM으로 계면을 보는 방법. 이 연구에서는 영상 밝기의 공극 귀속을 검사했다. |
| SGI / SEI | SGI는 노출 금속과 기체의 반응층 후보. Li와 고체전해질 사이에서 형성되는 SEI와 같은 경로나 조성을 뜻하지 않는다. |

## 16. 공유 보고서에 돌려줄 답

**8-1에는** “Li–LLZO 박리면에서 국소 공극의 신규 생성과 기존 공극 성장이 동시 진행되며, 광학적으로 포착된 위치의 공극은 사후 단면으로 확인됐다”를 넣을 수 있다. **8-4에는** “1 MPa·실온에서 10 min간 남아 있던 공극 신호가 같은 압력의 130 °C·10 min 가열에서 크게 줄었다. 단, 어두운 이차상 성장도 촉진됐다”를 넣을 수 있다. **두 절 모두 점착일의 수치 근거로는 사용할 수 없다.**

<!-- 끝 보고
slug: roman2026_operando_void_formation_recovery_li_se_interface
크롭 11장 (본 것 10 / 안 본 것 1 = Table S1 크롭, 수치는 SI p.6 PDF 글). 번호 공백 Fig. 2·4·5는 본문 쪽 그림으로 확인.
핵심 값: 박리 0.4 mA cm⁻²·1 MPa에서 단면 공극 2–5 µm; 기록 시야 손실 약 12%(국소 피크 약 0–35%); 동일 압력에서 실온 휴지 10 min은 거의 변화 없고 130 °C·10 min은 광학 배경 수준으로 회복.
원문 내부 불일치: GEIS Methods의 0.4 mAh cm⁻² 대 결과의 0.4 mA cm⁻²; 용량/전류 등가 180 min 대 Fig. 6 박리색 구간 약 226 min(시계 대응 미제공); 투과율 >60% 요약 대 단파장 끝 약 54%, ∼0% 회복 종점 대 그림 약 1%; Fig. S1 표시 전극 높이와 실제 증착 두께 차이, Li-SI 표기. §10 참조.
남은 [미확인]: 성장·폐쇄 τ와 온도 의존 속도식; W_ad·계면에너지·분리력; 냉각/제압 뒤의 전기적 회복과 장기 유지.
못 한 것: 비디오·원 시계열·코드 대조, 손 크롭, 외부 서지·talk 대기열 확인, 공유 파일/INDEX/comparison/properties/git 갱신은 수행하지 않음.
INDEX 행 제안: | roman2026_operando_void_formation_recovery_li_se_interface | 🏷 **Jeff Sakamoto 공저** · 투명 Li–LLZO 박리 공극의 operando 관찰·실온 잔류·가압 열회복 | Matter 9, 102949 (2026) · 10.1016/j.matt.2026.102949 | exp + COMSOL | ✅ |
comparison_vs_ours 에 넣을 점: C 기계/계면의 정성 검증 사례 또는 방법 원전. 고정 압력에서의 접촉손실·재젖음 동역학과 정적 W_ad·벌크 탄성을 구분. LLZO 결과를 comp1/modelc 점착·수송의 수치 비교 행으로 넣지 않음.
-->
