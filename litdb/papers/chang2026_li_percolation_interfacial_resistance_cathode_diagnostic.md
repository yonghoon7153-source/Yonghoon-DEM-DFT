<!-- digest 2026-12-06 · Claude API (litdb-curator 절차) — API 한 번 호출로 만들었다. 파일 · 도구 · 인터넷은 쓰지 않았다. 공유 파일 (INDEX · comparison_vs_ours · properties · talks) 과 git 은 메인 세션이 맡는다.
     크롭 31 장 = 그림 21 장 (본문 Fig. 1–8 · SI Fig. S1–S13) + 표 10 장 (SI Table S1–S10). 전부 실행기 (tools/litdb/extract_figures.py) 가 잘랐고 손 크롭은 없다.
     첨부로 본 그림 6 장: fig_1 · fig_2 · fig_3 · fig_4 · fig_5 · fig_S2. 패널마다 판독해 §3 · §5 에 적었다.
     안 본 그림:
       · fig_6 · fig_7 · fig_8 — 크롭은 크기 상한에 걸려 첨부되지 않았다. 본문 PDF document 블록의 쪽 그림 (p.8 · p.10 · p.11) 으로 봤다.
         그 판독값에는 '쪽 그림으로 봄 (크롭 아님)' 을 붙였다. 그림 안에 인쇄된 숫자 (OCV 표지 · ICE · retention 막대 값) 는 [인쇄] 로 적었다.
       · fig_S1 · fig_S3–S13 (12 장) — 전혀 보지 못했다. SI 는 글 층만 받았고 쪽 그림이 없다. 캡션과 본문 서술로만 적었다.
       · tab_S1–S10 — 크롭은 보지 않았다. SI 글 층을 정본으로 삼아 값을 그대로 옮겼다.
     쪽 표기: 본문 PDF 쪽 = 인쇄 쪽이다 (p.1–12 · 논문 번호 180265 · p.1 에는 쪽 번호가 인쇄돼 있지 않다). SI PDF 쪽 = SI 인쇄 쪽이다 (SI p.1–26).
     본문 위치는 'p.N', SI 위치는 'SI p.N' 으로 적는다. -->

# Unraveling li-ion percolation and interfacial resistance in sulfide-based all-solid-state batteries: A quantitative diagnostic tool for cathode composite analysis — Chang et al. (*Chem. Eng. J.* **2026**, 547, 180265)

> slug `chang2026_li_percolation_interfacial_resistance_cathode_diagnostic` · DOI `10.1016/j.cej.2026.180265` (본문 p.1 인쇄) · type `exp` (전기화학 실험: pristine EIS + TLM 꼴 외삽 · 충전 중 전압 계단 EIS · DRT · 등가 회로 맞춤 · XPS · SEM/EDS · GITT · 정전류 사이클 · 저장 시험 — 원자 단위 계산 0 · 연속체 모형 0) · PDF `litdb/inbox/dem_api_20261206/6. Unraveling li-ion percolation and interfacial resistance in sulfide-based all-solid-state batteries A quantitative diagnostic tool for cathode composite analysis.pdf` (본문 12 pp) + `litdb/inbox/dem_api_20261206/6. Sup) Unraveling li-ion percolation and interfacial resistance in sulfide-based all-solid-state batteries A quantitative diagnostic tool for cathode composite analysis.pdf` (SI 26 pp · Fig. S1–S13 · Table S1–S10) · digested `2026-12-06` · status ✅ · 태그 **[외부]**
> elements: Li, P, S, Cl, Ni, Co, Mn, O, Zr
> methods: XPS  (목록 밖 = EIS · TLM 외삽 R_per · in situ 전압 계단 EIS (V–R plot) · DRT · 등가 회로 맞춤 · GITT · dQ/dV · SEM/EDS · 정전류 사이클 · 고온 저장 · 원자 단위 계산 0)
> 작성: Claude API (모델 [가림] · 추론 xhigh) · 2026-12-06 · 메인 세션 대조 2026-12-06 (반입 조수가 원문 PDF · SI 와 [인쇄] 값 약 65 개를 대조 · 다름 0 · 카드 산술 표본 다시 셈 = 같음 · 고친 곳 = 배치 README)

> **저자**: Chuljoo Chang (a) · Yoon Jae Kim (a) · Midam Lee (a) · Sion Kim (a) · Lak Young Choi (b) · Suenghoon Han (b) · Jihyun Jang\* (a, c)
> - a = Department of Chemistry, Sogang University
> - b = LG Energy Solution. Ltd., LG Science Park
> - c = Center for Nano Materials, Sogang University
> - 교신 = J. Jang (jihyunjang@sogang.ac.kr) (p.1)
> - CRediT (p.11): C. Chang = 집필 · 시각화 · 검증 · 조사 · 정식 분석 / Y. J. Kim = Software · 정식 분석 / M. Lee = 검증 / S. Kim = Software / L. Y. Choi · S. Han = 검증 · 조사 / J. Jang = 지도 · 자원 · 개념화 · 자금
> - 이해충돌 선언 = "no known competing financial interests" (p.11)
>
> 접수 2026-05-28 · 수정본 2026-07-15 · 수락 2026-08-01 · 온라인 2026-08-03 · *Chem. Eng. J.* 547 (2026) 180265.
> 저작권 = © 2026 Elsevier B.V. "All rights are reserved, including those for text and data mining, AI training, and similar technologies" (p.1). 자료는 "Data will be made available on request" (p.11).
> 자금 (p.11): LG Energy Solution · NRF (MSIT) RS-2024-00341629 · RS-2024-00422387 · LAMP (NRF/MOE) RS-2024-00441954.
>
> Jeff Sakamoto 는 저자가 아니고 참고문헌 39 편에도 없다.
>
> **계보 (원문이 밝힌 것만)**:
> - 방법 원전 = Ogihara 등의 다공 전극 대칭셀 EIS [34] *J. Phys. Chem. C* 119 (2015) 4612–4619 · [35] *J. Electrochem. Soc.* 159 (2012) A1034–A1039.
> - TLM 해 = Siroma 등 [36] *Electrochim. Acta* 160 (2015) 313–322 (SI 참고문헌 [1] 과 같은 편).
> - 고체전지 TLM 적용례 = [37] Qian 등 *Angew. Chem. Int. Ed.* 64 (2025) e202413591.
> - DRT 배정 근거 = [28] Zhou 등 *ACS Energy Lett.* 10 (2025) 966–974 · [39] Iurilli 등 *IEEE Trans. Ind. Appl.* 58 (2022) 1429–1439.
> - 위 권 · 쪽 · 번호는 참고문헌 쪽 그림 (p.12) 으로 한 번 더 대조했다.
>
> 이 편이 인용한 litdb 카드 · 이 편을 인용한 카드: **확인 못 함** (API 호출에서는 다른 digest 를 볼 수 없다 — 메인 세션이 대조한다).
> 🎤 관련 발표: **확인 못 함** (`litdb/talks/*` 인입 대기열 grep 은 메인 세션이 한다).

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

목적은 황화물 전고체 양극 복합체의 Li⁺ 퍼콜레이션과 계면 저항을 정량 진단하는 이 논문의 방법을, 우리 σ_ion 모델 (퍼콜레이션 문턱 · 배위수 · 접촉 협착 저항 · SE–AM 계면 저항) 과 대조하는 것이다.

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| ① 진단 방법 — 무엇을 재나 | pristine (충방전 전) 반쪽 셀 EIS 에서 TLM 꼴 외삽으로 **R_per** 를 뽑는다. 쓰는 값은 둘이다: 고주파 실축 절편 ('Bulk resistance') 과, 두 외삽선 ('Slope with 45°' 선 · 'Slope with 90°' 선) 이 만나는 점의 실축 값. 식은 R_per = 3 × (Re_교점 − R_bulk) 이고, 근거는 Eq. (2) Z′ω→0 = R_per/3 이다. 예 (85 wt% · 60 °C · Cell1): 교점 26.901 Ω · R_bulk 7.807 Ω · R_per/3 = 19.094 → **R_per 57.281 Ω** | [인쇄] p.3 Eq. (1)–(3) · Fig. S2 (SI p.4 · 첨부로 봄) |
| ① 진단 방법 — R_per 측정 조건 | Biologic SP-150e · AC 10 mV · 1 MHz–100 mHz. 조립 뒤 pristine 상태로 2 h 쉰 뒤 잰다 ("to control for temperature effects"). Table S2 는 조건마다 "five independently measured cells" 의 평균 ± SD 다 | [인쇄] p.3 §2.4 · Table S2 캡션 (SI p.17) |
| ① 진단 방법 — 계면 쪽 | ① 충전 중 0.02 V 계단마다 곧바로 EIS (0.1C · ≤ 4.5 V vs Li/Li⁺) → 'V–R plot' (R_interface vs V). ② DRT (τ1–τ6 배정). ③ 4.5 V 충전 뒤 등가 회로 맞춤 (R_SSE · R_CEI ∥ C_CEI · R_CT ∥ C_CT · χ²) | [인쇄] p.2 §2.3 · p.3 §2.4 · p.5 · p.8 · Table S6 (SI p.21) |
| ① 진단 방법 — 원문에 없는 것 | 등가 회로 도형 · CPE 여부 · 맞춤 프로그램 · R_interface 를 Nyquist 에서 뽑은 방법 · DRT 정규화 / 프로그램 | [미확인] |
| ① 셀 | 10 mm PEEK die · SUS 플런저. LPSCl 분리막을 120 MPa 로 누른 뒤, 양극 복합체를 한쪽에 얹어 370 MPa, LiIn 을 반대쪽에 얹어 120 MPa 로 누른다. 운전 압력 80 MPa · Ar 글러브박스 조립 · 면적 용량 2.5 mAh cm⁻² | [인쇄] p.2 §2.2 |
| ① 셀 — 환산 · 빈칸 | 면적 0.785 cm² · 셀 용량 1.96 mAh | [카드 산술] π(0.5 cm)² · 2.5 × 0.785. 양극 두께 · 질량 · 분리막 두께 · Li:In 비 = [미확인] |
| ② 조성 | NCM : LPSCl : VGCF = x : (97−x) : 3 (x = 60 · 70 · 80 · 85 · 90) → catholyte 37 · 27 · 17 · 12 · 7 wt% · VGCF 3 wt% 고정 | [인쇄] p.2 §2.1 · Table S1 (SI p.16) |
| ② 조성 — 혼합 · 다른 계 | 막자 사발 20 min 건식 혼합. 다른 계는 NCM/LZC 70:30 · LFP/LZC 40:60 · NCM/LPSCl '85:15' | [인쇄] p.2 · Table S5 (SI p.20) |
| ② 조성 — 부피 % | 원문에 없음 (밀도 값 없음) | [미확인] |
| ③ 압력 | 위의 세 단계 압착 + 80 MPa 운전으로 고정했다. 압력을 바꾼 실험은 없다 | [인쇄] p.2 · 압력 의존 = 원문에 없음 |
| ④ 입자 크기 | Catholyte A D50 5 µm · Catholyte B D50 ≤ 5 µm · coarse LPSCl 8.5 µm · 분리막 SE ≈ 5 µm. coarse 를 쓰면 R_per 가 커진다 (Fig. 2e) | [인쇄] Table S4 (SI p.19) · p.4 · Fig. 2e 값 [판독] |
| ④ 입자 크기 — 원문에 없는 것 | CAM 입경 · VGCF 치수 · LPSCl 입도 분포 | [미확인]. LFP 는 "fine primary particles spanning the nanoscale to submicron range, which form larger micron-scale agglomerates" (p.4 · 정성) |
| ⑤ 퍼콜레이션 문턱 값 | **수치 문턱은 원문에 없다.** "Rₚₑᵣ sharply increases beyond a critical CAM loading" (p.1) 라고만 쓴다. 90 wt% (catholyte 7 wt%) 에서도 R_per 는 유한하다 ("Rper remained extractable at 90 wt% CAM", p.4). 대신 5 조성 × 4 온도 = 20 점 표가 있다 → d ln R_per / d(wt%) 가 80–85 wt% 위에서 약 2 배로 가팔라진다 | [인쇄] p.1 · p.4 · Table S2 · [카드 산술] §3b |
| ⑥ 계면 저항 크기 · 단위 | 단위는 **Ω** 이고 면적 정규화가 없다. 45 °C · 4.5 V 충전 뒤 맞춤 (R_CEI / R_CT / R_SSE): CAM A + Catholyte B 69.1 / 75.3 / 13.2 Ω · CAM B + Catholyte A 1.0 / 11.7 / 9.9 Ω · CAM B + Catholyte B 1.0 / 14.7 / 13.1 Ω | [인쇄] Table S6 (SI p.21) · Ω·cm² 환산 [카드 산술 × 0.785] §3d |
| ⑥ 계면 저항 — 전압 의존 | 4.3 V 에서 CAM A > 50 Ω · CAM B < 5 Ω. CAM B + Catholyte B 는 4.3 V 위에서 급증한다. 80 °C 5 회 형성 뒤에는 ~4.15 V 위에서 급증한다 | [인쇄] p.9 결론 · p.7 · p.9 |
| ⑦ 실측 이온 전도도 | LPSCl 계 1.7–2.1 mS cm⁻¹ (A 2.0 · B 2.1 · coarse 1.7 · 분리막 1.9) · LZC ≈ 0.3 mS cm⁻¹ · σ = t/(R × A) · 냉간 압착 펠릿 | [인쇄] Table S4 · p.4 · p.3 §2.4 |
| ⑦ 이온 전도도 — 원문에 없는 것 | 측정 온도 · 펠릿 압착 압력 · 두께. 복합체의 유효 σ 도 없다 (양극 두께가 없어 R_per 를 σ_eff 로 바꿀 수 없다) | [미확인] |
| ⑧ 배위수 · 접촉 협착 저항 | **원문에 없음.** R_per 는 "catholyte connectivity, solid–solid contact, and percolation-related Li-ion transport pathways" 를 한 덩어리로 담는다 (p.3). SEM/EDS (Fig. S3–S5) 는 정성 서술 ("more spatially fragmented distribution of the catholyte phase", p.3) 뿐이고 수치화가 없다 | [인쇄] p.3 · Fig. S3–S5 는 안 봄 |
| ⑨ 온도 | 30 · 45 · 60 · 70 °C (Fig. 2a · Table S2) · 80 °C 는 Fig. 2e 에만 있다. 30→70 °C 에서 R_per 는 5.1–7.5 배 줄고, 1/R_per 의 겉보기 Ea 는 0.36–0.45 eV 다 | [인쇄] Table S2 · [카드 산술] §3b |
| ⑩ 한계 | "Rper is not intended to represent a purely isolated ionic resistance" (p.3) · "absolute Rper values should not be interpreted as a direct one-to-one comparison among different chemistries" (p.4) · XPS 는 "supporting chemical evidence" (p.6) · CAM 조성 · 표면 비공개 (p.2 · p.6) · 두께 · 부피 % 없음 · DRT τ6 영역이 측정 주파수 창 밖 (§10-8) | [인쇄] + [카드 산술] §10 · §14 |

---

## 1. 한 줄 요약

황화물 (Li6PS5Cl, LPSCl) 전고체 양극 복합체에서, pristine 반쪽 셀 EIS 를 TLM 꼴로 외삽해 '퍼콜레이션 저항' **R_per** 을 정의한다. 이 값이 CAM 60 → 90 wt% 에서 **10.5–14.8 배** 커지고 (30–70 °C · n = 5 셀 평균), 30 → 70 °C 에서 **5.1–7.5 배** 줄어드는 20 점 지도 (Table S2) 를 만들었다.

계면 쪽은 충전 중 전압 계단 EIS (V–R plot) · DRT · XPS 로 다뤘다. 계면 저항은 **CAM 종류** (A = LIB 용 NCM811 · B = LGES 비공개 NCM) 가 좌우하고 catholyte 교체 영향은 작다고 본다. 고온은 수송을 돕지만 충전 상태 저장 · 70–80 °C 운전은 계면 · 느린 수송 성분을 키운다. 결론은 **~85 wt% CAM · 미세 LPSCl · ~60 °C** 를 설계점으로 제시한다.

우리 σ_ion 모델에 쓸 수 있는 것은 **상대값 지도** 뿐이다. 양극 두께 · 부피 % · 실제 계면 면적이 없어 절대 유효 전도도나 면적 비저항으로 바꿀 수 없다.

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| Chang · Kim · Lee · Kim · Choi · Han · Jang (서강대 + LG에너지솔루션) | *Chem. Eng. J.* 547 (2026) 180265 | 10.1016/j.cej.2026.180265 | NCM811 (CAM A) · LiNixCoyMnzO2 (CAM B, x·y·z 비공개) · Li6PS5Cl (Catholyte A/B · coarse · 분리막) · VGCF · Li2ZrCl6 (LZC) · LFP · LiIn 상대극 | exp (전기화학 진단 · 계산 0) |

**동기 (원문)**
- 고 CAM 양극은 이온 전도상의 부피 분율 · 연결성이 줄어 수송이 막힌다: "increasing the CAM fraction improves projected energy density but simultaneously reduces the volume fraction and connectivity of the ion-conducting phase" (p.2).
- 그런데 복합체 내부 수송 병목이 전하이동 · 계면 열화와 구분되지 않는다: "transport bottlenecks inside the cathode composite are often conflated with charge-transfer resistance or interfacial degradation, obscuring the true origin of performance decay" (p.2).
- 액체 LIB 다공 전극의 이온 저항 분석 (Ogihara [34,35] · TLM [36]) 을 유비로 가져온다: "The behavior of Li-ion percolation in the cathode composite resembles that in electrolyte-filled porous electrodes, making ionic resistance analysis a useful analogy" (p.2).

**질문**
1. pristine EIS 한 번으로 복합체 수송 한계를 셀마다 수치화할 수 있나?
2. CAM 비율 · catholyte 입자 크기 · 온도 · 저장이 그 값을 어떻게 바꾸나?
3. 충전 중 계면 저항 증가는 CAM 과 catholyte 중 어느 쪽이 좌우하나?
4. 고온의 수송 이득과 열 열화 사이의 실용 창은 어디인가?

**범위 단서 (원문)**: "while focusing on electrochemical response trends rather than proprietary compositional details" (p.2) — CAM B · Catholyte B · 분리막은 공저자 회사 (LGES) 제품이고 조성 · 표면 정보는 비공개다.

---

## 3. 핵심 수치 총정리 ★

### 3a. 재료 · 배합 · 셀 공정 (σ_ion 모델 입력 후보)

| 항목 | 값 | 표지 · 위치 |
|---|---|---|
| CAM A | LiNi0.8Co0.1Mn0.1O2 (NCM811) · polycrystalline · POSCO Future M | [인쇄] p.2 §2.1 |
| CAM B | LiNixCoyMnzO2 · polycrystalline · LG Energy Solution (x, y, z 비공개) | [인쇄] p.2 · 조성 [미확인] |
| CAM 코팅 여부 · 입경 · 비용량 | 원문에 없음. 표면 정보는 "restricted disclosure of proprietary CAM surface information" (p.6) | [미확인] |
| Catholyte A | LPSCl · POSCO JK Solid Solution · D50 5 µm · σ 2.0 mS cm⁻¹ | [인쇄] p.2 · Table S4 |
| Catholyte B | LPSCl · LGES · D50 ≤ 5 µm · σ 2.1 mS cm⁻¹ | [인쇄] p.2 · Table S4 |
| Coarse LPSCl ('Catholyte 8.5') | D50 8.5 µm · σ 1.7 mS cm⁻¹ · 입자 크기 비교 (Fig. 2e) 에만 쓰임 | [인쇄] p.4 · Table S4 · 제조사 [미확인] |
| 분리막 SE | LPSCl · LGES · D50 ≈ 5 µm · σ 1.9 mS cm⁻¹ · 모든 셀 공통 | [인쇄] p.2 §2.2 · Table S4 |
| LZC (Li2ZrCl6) | LiCl (99.99 %, Sigma Aldrich) + ZrCl4 (99.99 %, Sigma Aldrich) 화학량론 혼합 · 600 rpm · 10 h · 실온 · Pulverisette 7 premium line (Fritsch) · ZrO2 vial · 5 mm ZrO2 볼 · BPR 40:1 · σ ≈ 0.3 mS cm⁻¹ | [인쇄] p.3 §2.5 · p.4 |
| LFP | 공급처 · 조성식 없음 ("LFP" 로만 표기) · 1 차 입자 나노–서브마이크론 → 마이크론 응집 | [인쇄] p.4 · 나머지 [미확인] |
| 도전재 | VGCF (vapor-grown carbon fiber) 3 wt% · 제조사 · 치수 없음 | [인쇄] p.2 · [미확인] |
| 배합 (wt%) | CAM 60 / 70 / 80 / 85 / 90 · Catholyte 37 / 27 / 17 / 12 / 7 · VGCF 3 | [인쇄] Table S1 (SI p.16) |
| 부피 % | 원문에 없음 | [미확인] |
| 혼합 | "conventional mortar-and-pestle mixing method … ground for 20 min" (건식) | [인쇄] p.2 |
| 성형 | 10 mm PEEK die · SUS 플런저 2 개 · 분리막 120 MPa → 양극 370 MPa → LiIn 120 MPa | [인쇄] p.2 §2.2 |
| 운전 압력 | 80 MPa ("operated at 80 MPa") · 지그는 볼트 3 개 프레임 (Fig. 1 모식) · 압력 감시 방식 [미확인] | [인쇄] p.2 · Fig. 1 |
| 면적 · 면적 용량 | 0.785 cm² · 2.5 mAh cm⁻² → 셀 1.96 mAh | [카드 산술] π(0.5)² · 2.5 × 0.785 · 2.5 mAh cm⁻² 는 [인쇄] p.2 |
| 고정 면적 용량에서 양극 질량 | 복합체 질량 ∝ 1/x → 60 wt% 층은 85 wt% 층의 85/60 = 1.42 배, 90 wt% 층은 85/90 = 0.94 배. 두께 비는 밀도가 없어 [미확인] | [카드 산술] (CAM 면적 질량 고정 가정) |
| 양극 두께 · 질량 · 분리막 두께 · LiIn 조성 | 원문에 없음 | [미확인] |

### 3b. R_per 지도 — CAM 비율 × 온도 (★ 퍼콜레이션 축)

**Table S2 (SI p.17) — R_per 평균 ± SD (Ω) · 조건마다 셀 5 개 · [인쇄]**

| T (°C) \ CAM wt% | 60 | 70 | 80 | 85 | 90 |
|---|---|---|---|---|---|
| 30 | 28.2 ± 3.0 | 48.5 ± 3.3 | 111.0 ± 5.2 | 162.7 ± 14.5 | 418.4 ± 35.1 |
| 45 | 15.5 ± 2.5 | 23.3 ± 3.1 | 40.4 ± 12.0 | 90.0 ± 12.2 | 202.1 ± 24.3 |
| 60 | 7.4 ± 0.7 | 13.6 ± 3.5 | 26.3 ± 5.7 | 52.2 ± 3.7 | 91.6 ± 13.8 |
| 70 | 5.3 ± 1.2 | 6.9 ± 1.1 | 17.6 ± 2.5 | 31.8 ± 2.0 | 55.9 ± 3.1 |

- Table S3 (SI p.18) 는 위 30 · 45 °C 두 행을 그대로 다시 적은 것이다 (값 같음).
- 이 표가 어느 CAM / catholyte 조합인지는 원문에 없다 [미확인]. Fig. 2e 만 "CAM B 85 wt%" 라고 밝힌다.

**Fig. 2a (첨부로 봄) — 판독**
- 상자 그림이 Table S2 평균과 맞는다.
- 그림에만 있는 이상점 (마름모) [판독 · y 눈금 100 Ω 사이 보간 · ±10 Ω]:
  - 30 °C 90 wt% ≈ 470 · ≈ 360 (상자 ≈ 412–430)
  - 30 °C 85 wt% ≈ 136 (상자 ≈ 160–172)
  - 30 °C 70 wt% ≈ 55
  - 45 °C 85 wt% ≈ 67
- 확인 [카드 산술]: 30 °C 90 wt% 를 470 · 360 · 420 × 3 으로 놓으면 평균 418 · SD ≈ 39 → 인쇄값 418.4 ± 35.1 과 맞다.
- y 축이 −100 부터 시작하지만 음수 쪽 자료는 없다.

**파생값 [카드 산술 · Table S2 입력]**

| 양 | 60 | 70 | 80 | 85 | 90 wt% |
|---|---|---|---|---|---|
| R(30 °C)/R(70 °C) | 5.32 | 7.03 | 6.31 | 5.12 | 7.48 |
| 겉보기 Ea (1/R_per · 30–70 °C 4 점 최소제곱 · k_B = 8.617×10⁻⁵ eV/K) | 0.38 eV | 0.42 eV | 0.40 eV | 0.36 eV | 0.45 eV |
| R × A (Ω cm²) @30 °C | 22.1 | 38.1 | 87.2 | 127.8 | 328.6 |
| R × A (Ω cm²) @60 °C | 5.8 | 10.7 | 20.7 | 41.0 | 71.9 |

- 1/T 입력: 303.15 · 318.15 · 333.15 · 343.15 K.
- 85 wt% 의 기울기는 −4.16×10³ K 이다.
- 2 점 (30 · 70 °C) 으로만 계산하면 85 wt% 0.37 · 90 wt% 0.45 eV 다.
- 이 Ea 는 벌크 이동 + 접촉 · 미세구조 변화가 섞인 복합체 유효값이다 (원문은 Ea 를 계산하지 않았다).

**R(90 wt%)/R(60 wt%) [카드 산술]**: 30 °C 14.8 · 45 °C 13.0 · 60 °C 12.4 · 70 °C 10.5.

**조성 계단 민감도 d ln R / d w_cat (wt% 당) [카드 산술]**

| T | 60→70 | 70→80 | 80→85 | 85→90 |
|---|---|---|---|---|
| 30 °C | 0.054 | 0.083 | 0.077 | **0.189** |
| 45 °C | 0.041 | 0.055 | **0.160** | **0.162** |
| 60 °C | 0.061 | 0.066 | **0.137** | 0.113 |
| 70 °C | 0.026 | 0.094 | 0.118 | 0.113 |

- 원문의 'critical CAM loading' 에 가장 가까운 정량 신호는 이것이다: 민감도가 **80–85 wt% (catholyte 17 → 12 wt%) 위에서 약 2 배** 로 커진다.
- 발산은 없다 → 측정 범위 전체가 문턱 위 (연결 상태) 다.
- 두께 효과 (고정 면적 용량에서 고 CAM 층이 더 얇다) 를 빼면 실제 유효 σ 의 하락은 이보다 더 크다. 방향만 [카드 산술] 이고 크기는 밀도 · 두께가 없어 [미확인] 이다.

### 3c. catholyte 입자 크기 · 전도도 · 다른 계

**Table S4 (SI p.19) — [인쇄]**: Catholyte A 5 µm · 2.0 mS cm⁻¹ / Catholyte B ≤ 5 µm · 2.1 / Coarse 8.5 µm · 1.7 / 분리막 ≈ 5 µm · 1.9. 측정 온도 · 압력은 [미확인].

**Fig. 2e (첨부로 봄) — CAM B 85 wt%, coarse vs Catholyte B · 점 하나씩 (오차 막대 없음) · [판독 · y 눈금 50 Ω · ±5 Ω]**

| T (°C) | coarse | Catholyte B | 비 (coarse/B) | 비 ÷ (σ_B/σ_coarse = 2.1/1.7 = 1.24) |
|---|---|---|---|---|
| 30 | ≈ 242 | ≈ 151 | 1.60 | 1.30 |
| 45 | ≈ 166 | ≈ 109 | 1.52 | 1.23 |
| 60 | ≈ 122 | ≈ 48 | 2.54 | 2.06 |
| 70 | ≈ 48 | ≈ 28 | 1.71 | 1.39 |
| 80 | ≈ 30 | ≈ 18 | 1.67 | 1.35 (±0.4) |

- 비와 보정 비는 [카드 산술] 이다.
- 벌크 σ 차 (1.24 배) 를 빼고도 coarse 쪽이 1.2–2.1 배 높다. 이것이 입자 크기 → 망 연결성 효과의 상한 추정이다.
- 다만 σ 는 측정 온도가 [미확인] 인 실온 추정치이고, R_per 는 30–80 °C 값이다.

**Table S5 (SI p.20) — 60 °C R_per · [인쇄]**: NCM + LPSCl (CAM:SSE 85:15) 61.1 Ω · NCM + LZC (70:30) 65.2 Ω · LFP + LZC (40:60) 47.2 Ω. 원문 해석:
- LZC 의 낮은 σ (≈ 0.3 vs 1.7–2.1 mS cm⁻¹) 가 "at least in part" 원인이다.
- LFP 는 계면 면적이 커서 catholyte 가 더 필요하다.
- 절대값을 화학계 사이에 비교하지 말라고 못 박는다 (p.4).

### 3d. 계면 저항 (45 °C · 충전 중 · CAM × catholyte · CAM 비율)

**Fig. 3d (첨부로 봄) — R_interface vs V · [판독 · y 눈금 50 Ω · 50 Ω 아래 ±3 Ω · 위 ±5 Ω]**

| V (vs Li/Li⁺) | CAM A + Cat. B | CAM B + Cat. A | CAM B + Cat. B |
|---|---|---|---|
| 3.90 | ≈ 8 | ≈ 1.5 | ≈ 1 |
| 4.00 | ≈ 10 | ≈ 1.5 | ≈ 1 |
| 4.10 | ≈ 15 | ≈ 2 | ≈ 1.5 |
| 4.20 | ≈ 25 | ≈ 2 | ≈ 2 |
| 4.30 | ≈ 55 | ≈ 3 | ≈ 3 |
| 4.40 | ≈ 108 | ≈ 6 | ≈ 6 |
| 4.48 | ≈ 180 | ≈ 14 | ≈ 14 |
| 4.50 | ≈ 294 | ≈ 21 | ≈ 20 |

- CAM A 곡선은 4.48 → 4.50 V 의 한 계단에서 +≈114 Ω 뛴다.
- 4.50 V 비 A/B ≈ 14–15 [카드 산술 · 판독 입력]. 원문은 "approximately 12 times higher" (p.6).
- 결론 문장 "> 50 Ω … (< 5 Ω) at 4.3 V" (p.9) 는 판독과 맞다.

**Fig. 3e (첨부로 봄) — CAM B + Catholyte B, CAM 비율별 R_interface · [판독 · y 눈금 10 Ω · ±1 Ω]**

| V | 60 | 70 | 80 | 85 | 90 wt% |
|---|---|---|---|---|---|
| 3.90 | ≈ 1.3 | ≈ 0.9 | ≈ 1.6 | ≈ 2.5 | ≈ 5.0 |
| 4.30 | ≈ 3.5 | ≈ 3.3 | ≈ 5.5 | ≈ 7.8 | ≈ 14.7 |
| 4.40 | ≈ 7.5 | ≈ 7 | ≈ 11.5 | ≈ 14.2 | ≈ 28.8 |
| 마지막 점 ≈ 4.48 | ≈ 18.5 | ≈ 14.8 | ≈ 25.5 | ≈ 29.5 | ≈ 56 |

- 곡선은 4.50 V 눈금 바로 앞 (≈ 4.48 V) 에서 끝난다.
- 60 wt% 가 70 wt% 보다 내내 약간 높다 (CAM 비율에 단조가 아니다).

**Table S6 (SI p.21) — 4.5 V 충전 뒤 맞춤 · [인쇄]**

| 조합 (CAM + Cat.) | R_SSE (Ω) | R_CEI (Ω) | R_CT (Ω) | C_CEI (10⁻⁶ F) | C_CT (10⁻⁶ F) | χ² (10⁻⁵) |
|---|---|---|---|---|---|---|
| A + B | 13.2 | 69.1 | 75.3 | 292 | 129 | 0.4 |
| B + A | 9.9 | 1.0 | 11.7 | 59.8 | 220 | 27 |
| B + B | 13.1 | 1.0 | 14.7 | 47.2 | 226 | 35 |

**Table S6 파생 [카드 산술]**
- R_CEI 비 69.1/1.0 = 69 → 원문 "approximately 70 times" (p.6) 와 맞다.
- R_CEI + R_CT: A+B 144.4 · B+A 12.7 · B+B 15.7 Ω → A+B/B+B = 9.2 · A+B/B+A = 11.4.
- 기하 면적 정규화 (× 0.785 cm²):
  - A+B R_CEI 54.3 · R_CT 59.1 Ω cm²
  - B+B R_CT 11.5 Ω cm² · B+A R_CT 9.2 Ω cm²
  - R_CEI 1.0 Ω → 0.79 Ω cm²
  - 실제 AM–SE 접촉 면적 기준이 아니다.
- 시상수 τ = R·C 와 f = 1/(2πτ):

| 성분 | τ (s) | log τ | f |
|---|---|---|---|
| A+B CEI | 2.0×10⁻² | −1.70 | 7.9 Hz |
| A+B CT | 9.7×10⁻³ | −2.01 | 16.4 Hz |
| B+A CEI | 6.0×10⁻⁵ | −4.22 | 2.7 kHz |
| B+A CT | 2.6×10⁻³ | −2.59 | 62 Hz |
| B+B CEI | 4.7×10⁻⁵ | −4.33 | 3.4 kHz |
| B+B CT | 3.3×10⁻³ | −2.48 | 48 Hz |

  → A+B 에서는 'CEI' 성분이 'CT' 보다 느리다. B 셀들과 순서가 거꾸로다 (§10-9).

### 3e. 저장 (충전 상태 SOC100 · 60 / 70 °C · 1–4 주)

**OCV (V) — Table S7 (60 °C · SI p.22) · Table S10 (70 °C · SI p.25) · [인쇄]**
- SOC100 은 "Cut-off: 4.25 V / Equilibrium voltage" 로 정의되고, 평형 전압은 60 °C 4.21 V · 70 °C 4.15 V 다.
- 행 = 저장 기간이 다른 셀, 열 = 주차 관측값이다.

| 저장 기간 (주) | 60 °C: 1 · 2 · 3 · 4 주차 OCV | 70 °C: 1 · 2 · 3 · 4 주차 OCV |
|---|---|---|
| 1 | 4.16 | 4.06 |
| 2 | 4.13 · 4.08 | 4.09 · 4.04 |
| 3 | 4.12 · 4.09 · 4.07 | 4.09 · 4.05 · 4.02 |
| 4 | 4.11 · 4.09 · 4.07 · 4.05 | 4.10 · 4.06 · 4.04 · 4.02 |
| Ref | 4.16 · 4.18 · 4.18 · 4.18 (Table S7) / Fig. 5a 그림 글자 4.16 · **4.10** · 4.18 · 4.18 | 4.09 · 4.10 · 4.04 · 3.95 (Table S10 = Fig. 6a 그림 글자) |

- Fig. 5a 그림 글자는 [인쇄] 이고 첨부로 봤다. Fig. 6a 그림 글자는 [인쇄] 이고 쪽 그림으로 봤다 (크롭 아님).
- Fig. 5a 그림 글자는 Ref 행만 빼고 Table S7 과 같다 (§14 불일치 ①).

**Retention · CE · Recovery (%) — Table S8 (60 °C · SI p.23) · Table S9 (70 °C · SI p.24) · [인쇄]**

| 주 | 60 °C Ret / CE / Rec | 70 °C Ret / CE / Rec |
|---|---|---|
| 1 | 91.3 / 90.5 / 94.0 | 69.7 / 68.8 / 69.2 |
| 2 | 90.1 / 88.7 / 96.9 | 72.6 / 71.5 / 79.8 |
| 3 | 72.0 / 70.6 / 76.3 | 40.1 / 39.7 / 41.0 |
| 4 | 68.9 / 68.6 / 74.3 | 34.2 / 33.7 / 35.6 |

- 두 온도 모두 2 주가 1 주보다 낫다 (비단조).
- 'retention' · 'Coulombic efficiency' 열의 정확한 정의는 원문에 없다 [미확인]. 'recovery' 는 "comparing the discharge capacity obtained after each storage period with that after the formation cycle" (p.7).

**OCV 강하 [카드 산술 · 평형 전압 기준]**
- 60 °C: 1 주 셀 0.05 · 2 주 셀 0.13 · 3 주 셀 0.14 · 4 주 셀 0.16 V
- 70 °C: 0.09 · 0.11 · 0.13 · 0.13 V

**R_interface 저장 뒤 충전 중 (V–R)**

- Fig. 5b (60 °C · 첨부로 봄) · [판독 · y 눈금 8 Ω · ±0.5 Ω]:

| 저장 | 3.90 V | 4.10 V | 4.25 V |
|---|---|---|---|
| 1 주 | ≈ 1.1 | ≈ 1.3 | ≈ 1.8 |
| 2 주 | ≈ 2.6 | ≈ 2.9 | ≈ 3.8 |
| 3 주 | ≈ 6.6 | ≈ 6.9 | ≈ 11.5 |
| 4 주 | ≈ 6.0 | ≈ 6.0 | ≈ 7.8 |

  → **4 주가 3 주보다 낮다.**
- Fig. 6b (70 °C · 쪽 그림으로 봄 (크롭 아님)) · [판독 · ±1 Ω]: 1 주 ≈ 4.4 → 8.7 · 2 주 ≈ 6.3 → 10.3 · 3 주 ≈ 4.0 → 6.2 · 4 주 ≈ 13.8 → 23.5 Ω (3.90 → 4.25 V) → **3 주가 가장 낮다.**

**저장 중 R_per — Fig. 2f (85 wt% · 첨부로 봄) · [판독 · y 눈금 20 Ω · ±2 Ω · 상자 가운데 ■ = 평균으로 읽음]**

| | Pristine | 1 주 | 2 주 | 3 주 | 4 주 |
|---|---|---|---|---|---|
| 60 °C | ≈ 45 (상자 ≈ 37–52 · 수염 ≈ 36–56) | ≈ 22 | ≈ 23 | ≈ 37 (≈ 30–40) | ≈ 39 (≈ 36–42) |
| 70 °C | ≈ 18 (≈ 17–20) | ≈ 18 (≈ 16–20) | ≈ 42 (≈ 41–43) | ≈ 29 (≈ 25–36) | ≈ 24 (≈ 22–27) |

- 셀 수는 [미확인].
- 이 저장이 충전 상태였는지 pristine 상태였는지도 [미확인] (R_per 는 pristine EIS 로 정의된 양이다).

### 3f. 형성 · 사이클 (85 wt% 로 보이나 그림 · 본문에 비율 표기가 없다 [미확인])

**Fig. 7a 첫 형성 방전 용량 (0.1C) · [인쇄] p.9**: 60 °C 209.8 · 70 °C 217.3 · 80 °C 188.2 mAh g⁻¹.

**Fig. 7e (15 사이클 · 0.2C) · [인쇄] p.9 · 막대 글자**

| T | ICE | retention |
|---|---|---|
| 60 °C | 92.9 % | 96.3 % |
| 70 °C | 86.5 % | 85.6 % |
| 80 °C | 74.7 % | 59.0 % |

**첫 충전 용량 역산 [카드 산술 = 방전 / ICE]**: 60 °C 225.8 · 70 °C 251.2 · 80 °C 251.9 mAh g⁻¹. 쪽 그림 Fig. 7a 의 충전 끝 (≈ 226 · ≈ 250 · ≈ 250) 과 맞다 [판독 · 쪽 그림으로 봄 (크롭 아님) · ±10].

**Fig. 7f,g (1C · 60 °C) · [인쇄] p.9**
- 85 wt% 는 120 사이클 뒤 82.9 %, 90 wt% 는 55 사이클 뒤 82.3 %.
- [판독 · 쪽 그림으로 봄 (크롭 아님) · ±5]:
  - 85 wt% 첫 방전 ≈ 193 → 120 사이클 ≈ 160 mAh g⁻¹
  - 90 wt% 첫 방전 ≈ 160 → 80 사이클 ≈ 116 mAh g⁻¹ · retention ≈ 72 %
- 90 wt% 는 사이클 ≈ 18 · ≈ 34 에서 CE 가 떨어지고 용량이 계단처럼 내려간다.

**Fig. 7c (V–R · 쪽 그림으로 봄 (크롭 아님) · ±0.3 Ω)**
- 80 °C 5 회 형성: ≈ 4.4 Ω (3.90 V) → 4.14 V 까지 ≈ 4.6–4.8 → 4.18 V ≈ 6.5 → 4.20 V ≈ 7.4 → 4.25 V ≈ 10.
- 나머지 다섯 곡선 (1 회 형성 60 · 70 · 80 °C, 5 회 형성 60 · 70 °C) 은 모두 ≤ ≈ 2.3 Ω.
- 원문은 "steep rise in interfacial resistance above ~4.15 V" (p.9).

### 3g. XPS 피크 위치 (Fig. 4 · 첨부로 봄 · [판독 · x 눈금 2 eV · ±0.2 eV] · 세기는 봉우리 높이 판독 · 면적 아님 · ±30 %)

| 성분 | 결합 에너지 | 비고 |
|---|---|---|
| S 2p PS4³⁻ 이중선 | ≈ 161.6 (2p3/2) · ≈ 162.9 eV | 점선 표지 |
| S⁰ (4.5 V 충전 뒤) | ≈ 163.5 · ≈ 164.7 eV | |
| P 2p PS4³⁻ (A+B) | ≈ 130.8 · ≈ 131.7 eV | B+B 점선은 ≈ 131.0 · ≈ 131.9 |
| P2S5 (4.5 V 충전 뒤) | ≈ 132.0 · ≈ 133.3 eV | |

- S⁰ / PS4³⁻ 높이합 비: A+B ≈ 0.6 · B+B ≈ 0.15.
- P2S5 / PS4³⁻ 높이합 비: A+B ≈ 0.3 · B+B ≈ 0.07.
- 정량 표 (면적 %) 는 원문에 없다 [미확인].

### 3h. GITT (Fig. S10 · 안 봄 · 값은 본문 [인쇄] p.8)

- "NCM811 cells" 에서 방전 OCV 가 SOC 100 % ≈ 4.30 V → SOC 90 % 4.15 V (≈ 0.15 V / 10 %) 로 내려간다.
- SOC 90 → 80 % 구간은 ≈ 0.06 V 다.
- 조건: 20 mA g⁻¹ · 5 min 펄스 · 30 min 휴지 (p.2).

### 3i. 문헌에서 가져온 값 (소환값)

- 원문이 다른 논문의 수치를 인용한 곳은 사실상 없다.
- "H2–H3 phase transition (around 4.1–4.2 V vs. Li/Li⁺)" (p.7) 는 출처 표기 없는 일반 서술이다.

---

## 4. 재료 & 방법 — 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 전극 (p.2 §2.1)
- 구성: NCM (CAM) + LPSCl (catholyte) + VGCF. 질량비 x : (97−x) : 3 · x = 60 · 70 · 80 · 85 · 90 (Table S1).
- 정의: "Here, "catholyte" refers to the LPSCl powder incorporated into the cathode composite."
- 혼합: 건식 = 막자 사발에 셋을 넣고 20 min 간다. 분위기 · 양 · 반복 여부는 [미확인].
- CAM A = NCM811 (POSCO Future M) · CAM B = LiNixCoyMnzO2 (LGES). Catholyte A = POSCO JK Solid Solution · Catholyte B = LGES. 이 넷의 조합을 교차해 쓴다.

### 4b. 셀 (p.2 §2.2)
- 반쪽 셀 구성: 양극 복합체 | LPSCl 분리막 | LiIn (Fig. 1 모식: "Cathode composite / Electrolyte / Li-In · Half-cell Fabrication").
- 분리막 SE 는 모든 셀에서 같다: "was fixed as a separator and was not varied with Catholyte A or Catholyte B".
- 성형 순서:
  1. LPSCl 분말을 10 mm PEEK die 에서 120 MPa 로 누른다.
  2. 면적 용량 2.5 mAh cm⁻² 가 되게 "a specific amount" 의 복합체를 한쪽에 얹고 370 MPa 로 누른다.
  3. 반대쪽에 LiIn 을 얹고 120 MPa 로 누른다.
- 운전 압력 80 MPa · Ar 글러브박스 조립 · "All cells were fabricated using identical pelletizing and electrode-pressing conditions."
- 원문에 없는 것: 복합체 질량 (mg) · 두께 · 공극률 · 분리막 질량 · 두께 · LiIn 조성 · 두께 · 지그 종류 · 압력 유지 방식 · 전압 환산 (LiIn → Li/Li⁺ 오프셋) → [미확인]. 모든 전압은 "vs. Li/Li⁺" 로만 보고된다.

### 4c. 전기화학 (p.2 §2.3 · p.3 §2.4)
- 사이클러는 WonATech WBCS3000L32 다. 30–70 °C 는 온도 조절 오븐에서, 80 °C 시험은 챔버에서 했다.
- in situ EIS: 0.1C 로 충전하면서 4.5 V 까지 0.02 V 계단 (p.5). "Measurements were conducted immediately after charging the cell to each incremental voltage step" — 계단마다 쉬지 않고 바로 쟀다.
- 저장 · 회복 시험 (60 · 70 °C): 3.0–4.25 V.
  - 형성 1 회 뒤 60 °C 에서 SOC100 ("the charged state after reaching the upper cut-off voltage in the storage protocol") 까지 충전한다.
  - 60 또는 70 °C 에서 1 · 2 · 3 · 4 주 저장한다 (p.7).
- 형성: 3.0–4.25 V · 0.1C · 1 회 또는 5 회.
- 단기 사이클: 형성 1 회 (0.1C) 뒤 0.2C 로 15 사이클 · 3.0–4.25 V.
- 장기 사이클 (Fig. 7f,g): 그림 범례에만 "Cycle performance (1C, 60 ℃)" 로 나온다. Methods 에는 1C 장기 사이클 조건이 없다 [미확인].
- C-rate 기준 (mAh g⁻¹) [미확인].
- GITT: 20 mA g⁻¹ · 5 min · 30 min 휴지. 상한 전압 [미확인].
- Fig. 2b–d 의 전압 창은 Methods 에 없다. 그림으로는 충전 ≈ 4.3 V · 방전 ≈ 2.8 V 다 [판독] (§14 불일치 ⑧).
- EIS: Biologic SP-150e · AC 10 mV · 1 MHz–100 mHz. 조립 뒤 "rested for 2 h in pristine conditions (before cycling) to control for temperature effects".
- DRT 는 "to resolve and deconvolute the impedance spectra into discrete relaxation processes" 에 썼다. 프로그램 · 정규화 · 커널은 [미확인].
- 이온 전도도: 냉간 압착 펠릿 · σ = t/(R × A) (p.3). 압착 압력 · 측정 온도 · 펠릿 치수는 [미확인].

### 4d. 분석 (p.3 §2.6)
- FE-SEM JSM-IT800 (JEOL) · EDS Oxford Instruments Ultim Max (Ni · Co · Mn · S · P · Cl 맵).
- XPS: 단색 Al Kα (1486.6 eV) · "K-Alpha (Nexsa G2, Thermo Fisher Scientific)" · 글러브박스에서 장착 후 공기 노출 없이 이송.
- XPS 의 분해 셀 · 시료 채취 방법 · 에너지 보정 기준 · 맞춤 조건 (FWHM · 배경) 은 [미확인].

### 4e. R_per 추출 절차 (Fig. S2 · 첨부로 봄 · 아래는 그림 안 스프레드시트 수식을 읽은 것)

1. 열 구성: B = Re(Z) · C = −Im(Z) · D = Δy/Δx (인접 점 기울기) · E = Δ(Δy/Δx) (기울기 변화).
2. **'Slope with 45°' 시작점** (I5): `=INDEX(B6:B38, MATCH(TRUE, C6:C38>0, 0))` — −Im 이 처음 양수가 되는 점이다.
3. **45° 끝점** (I6): `=INDEX(B8:B37, MATCH(MAX(E8:E31), E8:E31,0)-1)` — 기울기 변화가 가장 큰 점 (꺾임) 의 바로 앞이다.
4. **'Slope with 90°' 시작점** (I7): `=INDEX(B9:B36, MATCH(MAX(E9:E36), E9:E36,0)+1)` — 꺾임 바로 뒤다.
5. **90° 끝점** (I8): `=LOOKUP(2,1/(B8:B38<>""),B8:B38)` — 마지막 (최저 주파수) 점이다.
6. **교점** (I9): `=((J7-(J8-J7)/(I8-I7)*I7)-(J5-(J6-J5)/(I6-I5)*I5))/(((J6-J5)/(I6-I5))-((J8-J7)/(I8-I7)))` — 두 점으로 정한 두 직선의 교점 x 좌표다.
7. **Bulk** (I10) `=B6` (첫 측정점 Re) · R_per/3 (I11) `=I9-I10` · R_per (I12) `=3*I11`.
- 각 선은 회귀가 아니라 **양끝 두 점** 으로만 정한다 (§10-3).
- 예시 셀 값 [인쇄 · 그림 안 표]:
  - 45° 시작 (7.807, 0.501) · 끝 (24.972, 21.494)
  - 90° 시작 (31.584, 36.355) · 끝 (122.581, 279.256)
  - 교점 26.901 · Bulk 7.807 · R_per/3 19.094 · **R_per 57.281 Ω**
- 검산 [카드 산술]:
  - 기울기 m₁ = 20.993/17.165 = 1.2230 (50.7°) · m₂ = 242.901/90.997 = 2.6693 (69.5°)
  - 교점 x = 26.900 Ω (인쇄 26.901 과 맞다) · 3 × 19.094 = 57.28 ✓

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 개념 그림 (Fig. 1 · p.3 · 첨부로 봄)
- 왼쪽 원 'Li-ion percolation':
  - 회색 큰 구 = CAM · 크림색 구 = catholyte · 작은 검은 구 = 도전재.
  - 빨간 화살표가 catholyte 를 따라 구불구불 지나간다.
  - 청록 점선 원은 'Porosity' 다.
- 가운데: 볼트 3 개 프레임 · PEEK · SUS 안에 양극 복합체 / Electrolyte / Li-In 반쪽 셀이 있다.
- 오른쪽 원 'Interfacial resistance': CAM 테두리를 파란 띠 ('CAM-catholyte Interface') 로 칠했다.
- 정량 정보는 없다. CAM 과 catholyte 를 같은 크기 구로 그렸는데 실제 입경비는 원문에 없다 (catholyte D50 ≤ 5 µm · CAM 입경 [미확인]).
- 공극률은 그림에만 나오고 본문에서 수치화되지 않는다.

### 5.2 R_per 정의와 추출 (p.3 · Eq. (1)–(3) · Fig. S1 · Fig. S2)
- Eq. (1) 은 원통형 기공 TLM 꼴이다: Z_w = √(R_per,L / (jωC_dl,A 2πr)) · coth √(R_per · jωC_dl 2πrL). 기호 R_per,L · C_dl,A · r · L 의 정의는 본문에 없다 [미확인].
- Eq. (2) Z′ω→0 = R_per/3 · Eq. (3) Z″ω→0 = 1/(ωC_dl).
- 저자 위치 짓기: "It should be noted that Rper is not intended to represent a purely isolated ionic resistance, but rather an impedance-derived descriptor reflecting the effective transport response of the cathode composite, including catholyte connectivity, solid–solid contact, and percolation-related Li-ion transport pathways." (p.3)
- 장점 주장: "percolation-related transport limitations can be quantitatively evaluated directly in each fabricated cell through a simple pristine-state EIS measurement, while preserving the intact cell configuration and without requiring additional destructive microstructural characterization." (p.3)
- Fig. S2 판독 (첨부로 봄):
  - 왼쪽 표: 30 점 (Re 7.807 → 122.581 Ω · −Im 0.0547 → 279.256 Ω).
  - 가운데 그림: 0–300 Ω 정사각 축. 데이터 점과 두 직선 — 가파른 청록 선 · 완만한 빨간 선.
  - 오른쪽 그림: 0–60 Ω 확대.
  - 노란 원 · 화살표는 Re ≈ 23–25 Ω, −Im ≈ 14 Ω 에 찍혀 있다 [판독 · ±1.5 Ω].
  - 그 아래 노란 상자 글자는 '26.901' [인쇄] 이다.
  - 그림 속 빨간 선 기울기는 ≈ 0.86 (≈ 41°) [판독 · 끝점 두 곳 보간] 이고, 표의 두 점으로 정한 기울기는 1.223 (50.7°) 이다.
  - 그림은 캡션대로 "Schematic illustration" 이므로 정본은 표 값이다.
- 같은 셀 · 같은 조건의 다른 값들: Cell1 57.281 Ω 은 Table S2 85 wt% · 60 °C 평균 52.2 ± 3.7 Ω 에서 +1.4 SD 다 [카드 산술].
- Fig. S1 (5 조성 × 4 온도 원시 Nyquist) 은 **안 봤다.**

### 5.3 CAM 비율 × 온도 (Fig. 2a–d · Table S2 · S3 · Fig. S3–S5 · p.3–4)

**R_per 관측** — "At 30 °C, Rper increased substantially with increasing CAM loading, rising from 48.5 Ω at 70 wt% CAM to 162.7 Ω at 85 wt% CAM and reaching 418.4 Ω at 90 wt% CAM loadings; notably, Rper remained extractable at 90 wt% CAM but reached a significantly larger value (Table S2)" (p.4). 수치 지도는 §3b.

**저자 해석**
- 원인 추정: "likely due to an insufficient catholyte fraction to maintain continuous Li-ion transport pathways and reduced continuity of the effective ion-conducting network at high CAM loading" (p.4).
- 45 °C 에 대해: "supporting the interpretation that a minimum catholyte fraction is required to preserve effective Li-ion percolation pathways" (p.4).
- 최소 분율 값은 주지 않는다.

**온도 관측 · 해석**
- 관측: 85 wt% 에서 30 · 45 · 60 · 70 °C 의 R_per = 162.7 · 90.0 · 52.2 · 31.8 Ω.
- 해석: "moderately elevated temperatures can substantially alleviate percolation-related transport limitations even in cathode composites with high CAM loading" (p.4) · "temperature-assisted transport" (p.4 · [38]).
- 우리 판단: 온도 비 R(30)/R(70) 이 조성마다 5.1–7.5 로 비슷하다 [카드 산술]. 따라서 '고 CAM 에서 특히 완화된다' 는 근거는 표에 없다 (§10-5).

**Fig. 2b (30 °C · 첨부로 봄) — 첫 충방전 · [판독 · x 눈금 40 mAh g⁻¹ · ±5 · V ±0.03]**
- 범례는 70 · 80 · 85 · 90 wt% 뿐이다 (60 wt% 곡선 없음).
- 충전은 ≈ 4.3 V 에서 끝난다: 70 wt% ≈ 250 · 80 ≈ 236 · 85 ≈ 220 · 90 ≈ 65 (4.3 V 도달 뒤 ≈ 78 까지 평탄) mAh g⁻¹.
- 방전은 ≈ 2.8 V 에서 끝난다: 70 ≈ 176 · 80 ≈ 167 · 85 ≈ 158 · 90 ≈ 26 mAh g⁻¹.
- 방전 시작 전압: 70 · 80 ≈ 4.22 · 85 ≈ 4.14 · 90 ≈ **3.93 V** → 90 wt% 는 방전 첫 순간부터 큰 전압 강하를 보인다.
- 첫 효율 [카드 산술 · 판독 입력]: 70 ≈ 70 % · 85 ≈ 72 % · 90 ≈ 37 %.

**Fig. 2c (45 °C · 첨부로 봄)**
- 충전 끝: 70 ≈ 260 · 80 ≈ 245 · 85 ≈ 228 · 90 ≈ 162 mAh g⁻¹.
- 방전 끝: 70 ≈ 196 · 80 ≈ 194 · 85 ≈ 190 · 90 ≈ 101 mAh g⁻¹.
- 방전 시작: ≈ 4.28 → 4.22 V.
- 첫 효율 [카드 산술]: 85 ≈ 83 % · 90 ≈ 62 %.
- 85 wt% 방전 용량이 30 → 45 °C 에서 ≈ 158 → ≈ 190 으로 오른다. 본문은 이 개선을 "(Table S3)" 로 가리키지만 Table S3 에는 R_per 만 있다 (§14 불일치 ⑤).

**Fig. 2d (45 °C dQ/dV · 첨부로 봄) · [판독 · y 눈금 250 · ±20 · V ±0.03]**
- 충전 봉우리 (70 · 80 · 85 wt%):
  - ≈ 3.58 V (≈ 440 · ≈ 400 · ≈ 395 mAh (gV)⁻¹)
  - ≈ 3.77 V (≈ 430 · ≈ 410 · ≈ 400)
  - ≈ 4.0 V (≈ 250)
  - ≈ 4.2 V (70 wt% ≈ 260 · 나머지 ≈ 215)
- 방전 봉우리: ≈ 3.53 V (≈ −280) · ≈ 3.72 V (70 wt% ≈ −380 · 80/85 ≈ −320) · ≈ 4.0 V (≈ −220) · ≈ 4.17 V (70 wt% ≈ −220).
- 90 wt%:
  - 충전 봉우리가 ≈ 3.62 V (≈ 215) · ≈ 3.78 V (≈ 300) 로 낮고 고전압 쪽으로 밀렸다.
  - 방전은 ≈ 3.72 V 에 ≈ −165 뿐이다.
  - 방전 쪽 기준선이 ≈ −40 으로 떠 있다.
- 본문은 dQ/dV 봉우리를 해석하지 않는다 ("consistent with the capacity behavior observed for 70–90 wt% CAM in Fig. 2b, c, and d", p.3).

**SEM/EDS (Fig. S3 분말 · S4 펠릿 윗면 · S5 단면 · 60 · 70 · 85 · 90 wt% — 안 봄)**
- 본문 서술: "increasing the CAM ratio reduced the relative fraction of catholyte-rich regions and led to a more spatially fragmented distribution of the catholyte phase" (p.3).
- 80 wt% 는 SEM 조성에 없다 (캡션).
- 수치화 (분율 · 연결성 · 배위수) 는 없다.

### 5.4 catholyte 입자 크기 · 다른 SE 계 (Fig. 2e · Table S4 · S5 · Fig. S6 · S7 · p.4)
- 관측 · 해석: "when using a coarser LPSCl catholyte with a larger particle size (8.5 μm) compared to Catholyte B, the Rper value increased, indicating that coarse catholyte particles are less effective in forming continuous Li-ion transport networks within the cathode composite." (p.4)
- Fig. 2e 판독 · 보정비는 §3c. 30 → 80 °C 내내 coarse 가 위에 있고, 두 곡선 모두 단조 감소한다.
- 60 °C 에서 비가 가장 크다 (≈ 2.5). 그 원인을 원문은 다루지 않는다.
- 다른 계 (Table S5 · Fig. S7 안 봄): NCM/LZC 70:30 은 catholyte 가 더 많은데도 R_per 65.2 Ω 이 NCM/LPSCl 61.1 Ω 보다 약간 높다.
  - 저자 해석: "likely related, at least in part, to the substantially lower ionic conductivity of LZC (≈ 0.3 mS cm⁻¹)" (p.4).
- 확장성 주장: "the Rper framework can be extended to different CAM/SSE systems when material-specific composition and transport properties are appropriately considered" (p.4–5).

### 5.5 저장 중 R_per (Fig. 2f · p.5)
- 관측: 60 °C 에서 1 주 뒤 R_per 가 줄었다 (≈ 45 → ≈ 22 [판독]).
- 해석: "moderate thermal storage can improve the effective transport and contact network within the cathode composite, possibly through enhanced interparticle contact or local structural relaxation within the sulfide SSE network" (p.5). 접촉 개선 · 구조 이완은 측정되지 않은 가설이다.
- 70 °C 서술: "Rper was initially lower than at 60 °C for short storage durations. However, after 1 week of storage, Rper increased and exceeded its value at 60 °C" (p.5).
- 판독 [첨부로 봄]:
  - 1 주에는 70 °C (≈ 18) < 60 °C (≈ 22) 다.
  - 70 °C 가 60 °C 를 넘는 것은 **2 주** (≈ 42 vs ≈ 23) 뿐이다.
  - 3 · 4 주에는 다시 70 °C 가 낮다 (≈ 29 · ≈ 24 vs ≈ 37 · ≈ 39) (§14 불일치 ④).
- 종합 주장: "a coupled design space involving CAM loading, catholyte particle size, temperature, and storage condition" (p.5) · "Rper provides an early electrochemical diagnostic descriptor for identifying the onset of cathode-composite transport limitation" (p.5).

### 5.6 CAM × catholyte 교차 · 계면 저항 (Fig. 3a–d, f · Table S6 · Fig. S8 · p.5–6 · 45 °C)

**Fig. 3a (CAM A + Catholyte B · 첨부로 봄)**
- 3.90–4.50 V 의 Nyquist 곡선 ≈ 31 개가 세로로 엇갈려 쌓여 있다. 출발 −Im 이 0 → ≈ 137 Ω 로 계단을 이룬다 [판독].
- 4.50 V 호: Re ≈ 10 → ≈ 303 Ω, 꼭대기 ≈ (172, 224) [판독 · 눈금 40 Ω · ±5].
- 그 아래 곡선들의 끝은 ≈ 195 · 172 · 152 · 137 Ω … 으로 줄어든다.

**Fig. 3b (CAM B + Catholyte A) · Fig. 3c (CAM B + Catholyte B) — 0–100 Ω 확대 삽입 · 첨부로 봄**
- 출발 Re 는 3b ≈ 10.5 · 3c ≈ 13.5 Ω 이다. Table S6 의 R_SSE 9.9 · 13.1 과 맞다.
- 4.50 V 곡선 끝은 3b ≈ 26 · 3c ≈ 33 Ω 이다 [판독 · 삽입 눈금 20 Ω · ±2].

**해석과 대조 실험**
- 관측 → 해석: "for CAM A-based cathode composites, the interfacial resistance showed no pronounced dependence on the choice of catholyte (Catholyte A vs. Catholyte B), with comparable impedance responses observed for both combinations (Figs. 3a and S8)" (p.5).
- 다만 CAM A + Catholyte A 의 V–R 는 Fig. S8 에만 있다 — **안 봤다.**
- CAM B 고정 대조: "switching the catholyte from B to A resulted in only a negligible change in the impedance response, indicating that catholyte selection has a limited influence on the measured interfacial impedance under this configuration" (p.5–6).
- 저자 일반화: "interfacial resistance evolution is more strongly affected by CAM-related properties than by catholyte exchange alone under the present conditions" (p.6) · "CAM A was originally optimized for a conventional LIB system … simply repurposing such LIB-designed materials may lead to substantial interfacial penalties" (p.6).

**Fig. 3d (V–R · 첨부로 봄)**: 판독은 §3d. CAM A 는 3.90 V 에서 이미 ≈ 8 Ω 으로 CAM B 의 ≈ 5–8 배이고, 4.2 V 부터 가팔라진다. CAM B 두 곡선은 4.40 V 까지 ≤ ≈ 6 Ω 으로 겹친다.

**Fig. 3f (4.5 V 충전 뒤 Nyquist + 맞춤 · 막대 · 첨부로 봄)**
- A+B 호: Re ≈ 13 → ≈ 190 Ω (최저점 −Im ≈ 24), 꼭대기 ≈ (107, 72) [판독 · 눈금 50 Ω · ±3]. 호 폭 ≈ 177 Ω.
- 막대 [판독 · 눈금 40 Ω · ±1]:

| 막대 라벨 | R_s 끝 | CEI 끝 | CT 끝 (합) |
|---|---|---|---|
| A+B | ≈ 13 | ≈ 82 | ≈ 157 |
| B+A | ≈ 12.9 | (얇음) | ≈ 28.5 |
| B+B | ≈ 10.1 | (얇음) | ≈ 22.3 |

  → A+B 는 Table S6 합 157.6 과 맞는다. B 두 막대는 Table S6 (B+A 9.9 / 합 22.6 · B+B 13.1 / 합 28.8) 과 **라벨이 바뀐 꼴** 이다 (§14 불일치 ⑥).
- 관측 → 해석: "the resistance component associated with the cathode electrolyte interphase (CEI) is approximately 70 times larger for the CAM A-based cell … suggesting that CEI-related processes account for a major portion of the interfacial penalty" (p.6).

### 5.7 XPS (Fig. 4 · p.6 · 첨부로 봄)
- pristine (a–d): 두 조합 모두 S 2p · P 2p 에 PS4³⁻ 이중선만 있다 (A+B · B+B). "no pronounced differences in their interfacial states in the pristine condition" (p.6).
- 4.5 V 충전 뒤 (e–h): S 2p 에 S⁰ 이중선 (≈ 163.5 · ≈ 164.7 eV), P 2p 에 P2S5 이중선 (≈ 132.0 · ≈ 133.3 eV) 이 생긴다. 둘 다 CAM A 쪽이 훨씬 크다 (높이비 §3g).
- 원문 서술: "the S 2p spectra reveal the formation of elemental sulfur, commonly associated with oxidative decomposition of sulfide-based electrolytes, in both cells, with a markedly higher accumulation observed in the cell employing CAM A" (p.6).
- 한계 (원문): "their quantitative deconvolution is limited by peak overlap and the restricted disclosure of proprietary CAM surface information. Therefore, the XPS results are used here as supporting chemical evidence rather than as a complete identification of all CEI components." (p.6)
- 인과 주장: "the pronounced increase in interfacial resistance in the CAM A-based cell is attributable to accelerated oxidative degradation at the cathode-electrolyte interface" (p.6). 근거는 S⁰ · P2S5 봉우리가 더 크다는 정성 관측과 Table S6 R_CEI 의 동반 증가다.
- 원문에 없는 것:
  - 피크 면적 % · O 1s · Ni 2p · Cl 2p 스펙트럼이 없다.
  - argyrodite 의 비가교 S²⁻ 성분을 따로 두지 않았다 (맞춤 성분 = PS4³⁻ · S⁰ · P2S5 뿐).
- Fig. S8 (CAM A + Catholyte A · 3.6 · 4.0 · 4.5 V 단계별 XPS · 3.9–4.5 V in situ EIS) 은 **안 봤다.** 본문은 "the voltage-dependent rise in interfacial resistance is closely coupled to oxidative interfacial decomposition" (p.6) 이라고 쓰지만, 어느 전압에서 S⁰ 가 처음 보이는지 본문 숫자는 없다 [미확인].

### 5.8 CAM 비율 × 전압 (Fig. 3e · Fig. S9 · p.7)
- 관측: "revealing a pronounced increase in interfacial resistance at voltages above 4.3 V (vs. Li/Li⁺). Notably, the interfacial resistance differences among cells with 60–85 wt% CAM were minimal" (p.7).
- 판독 (§3d): 4.48 V 에서 60–85 wt% 범위는 ≈ 14.8–29.5 Ω (약 2 배), 90 wt% 는 ≈ 56 Ω. 같은 45 °C 의 R_per 60→85 wt% 비 (90.0/15.5 = 5.8 [카드 산술]) 보다 작으니 '상대적으로' minimal 이다.
- 저자 결론: "within this composition window, the transport limitation represented by Rper is more sensitive to CAM loading than the voltage-dependent interfacial resistance response" (p.7).
- 설계점 선택: "85 wt% CAM was selected as a practically relevant cathode composite design point that maximizes CAM fraction while retaining manageable percolation resistance" (p.7). 'manageable' 의 정량 기준은 없다.

### 5.9 60 °C 충전 상태 저장 (Fig. 5 · Table S7 · S8 · Fig. S10 · p.7–8)

**Fig. 5a (첨부로 봄)**
- 시간 0–35 일 위에 Reference 와 7 · 14 · 21 · 28 일 저장 셀 다섯 줄이 그려져 있다.
- 각 줄 앞에 형성 (≈ 0–1.3 일) 이 있고, 저장 셀은 저장 끝에 방전 (진회색 하강) → 재충전 (분홍 상승) 을 한다.
- Reference 는 ≈ 8.5 · 16.5 · 24 · 32 일마다 방전 · 재충전을 한다.
- 빨간 점 = 주차 OCV 표지 [인쇄 · §3e].
- 'Reference' 셀의 정의는 본문에 없다 [미확인].

**Fig. 5b (첨부로 봄)**: §3e — 1 · 2 주는 낮고 평탄하다, 3 주가 가장 높다 (≈ 6.6 → 11.5), 4 주는 ≈ 6.0 → 7.8.

**Fig. 5c (첨부로 봄)**
- 7 · 14 · 21 · 28 일 Nyquist. 3.90–4.25 V 곡선이 −Im ≈ 2 Ω 간격으로 쌓여 있다.
- Re 폭 [판독 · ±1]: 7 일 ≈ 7.5–11 · 14 일 ≈ 6.5–14 · 21 일 ≈ 8–29 (뚜렷한 반원) · 28 일 ≈ 6–20.5 Ω.
- **28 일 패널만 x 축이 0–50** (나머지 0–30) 이라 눈으로 비교하면 커 보인다.

**저자 해석 · 성능**
- "This delayed increase suggests that resistance growth becomes electrochemically apparent only after an incubation period under 60 °C charged-state storage, rather than indicating an abrupt degradation event at a single time point." (p.7)
- 성능: "capacity retention dropped from 91.3% (1 week) to 72.0% (3 weeks) … recovery decreased from 94.0% (1 week) to 76.3% (3 weeks)" (p.7).

**OCV 논증**
- OCV 강하가 회복 손실보다 훨씬 작은 이유를 H2–H3 영역의 "relatively shallow voltage–SOC slope" 로 설명한다 (p.7).
- 근거로 GITT 를 든다 (Fig. S10 안 봄): "the OCV decreases from around 4.30 V … at SOC 100% to 4.15 V … at SOC 90%, corresponding to a voltage change of only around 0.15 V for a 10% decrease in SOC. Moreover, as SOC decreases further, the incremental OCV drop per 10% SOC reduction progressively decreases (approximately 0.06 V from SOC 90 to 80)" (p.8).
- 이 GITT 숫자는 고 SOC 쪽 기울기가 **가장 가파르다** 는 뜻이다. '얕은 기울기' 논증과 맞지 않는다 (§14 불일치 ⑨ · 산술 포함).
- 결론: "OCV alone may not be sufficiently sensitive to detect lithium loss or interfacial degradation under the present storage conditions." (p.8)

### 5.10 70 °C 저장 (Fig. 6 · Table S9 · S10 · p.8 · 쪽 그림으로 봄 (크롭 아님))
- Fig. 6a 그림 글자 [인쇄] 는 Table S10 과 같다. Reference 마지막 OCV 가 3.95 V 로 떨어진다.
- Fig. 6b: §3e — 3 주가 가장 낮고 4 주가 가장 높다 (≈ 13.8 → 23.5 Ω).
- Fig. 6c: 28 일 패널은 x 0–50 · Re ≈ 7–45 Ω. 7–21 일 패널은 Re ≈ 7–23 Ω [판독 · 쪽 그림 · ±2].
- 원문: "After one week, OCV and discharge capacity declined markedly (69.7% of retention and 69.2% of recovery), suggesting rapid self-discharge and early onset of interfacial instability" (p.8) · "the 70 °C condition leads to much earlier and more severe interfacial resistance growth" (p.8).
- 판독과의 긴장:
  - 1 주 R_interface 는 60 °C 보다 크다 (≈ 4.4–8.7 vs ≈ 1.1–1.8). 서술과 맞는다.
  - 3 주는 70 °C (≈ 4.0–6.2) 가 60 °C (≈ 6.6–11.5) 보다 **낮다.**
  - 그런데도 70 °C 3 주 recovery 41.0 % 는 매우 낮다 → 이 셀의 용량 손실을 R_interface 로 설명할 수 없다 (§10-7).

### 5.11 저장 DRT (Fig. S11 · S12 · p.8 · 안 봄)
- 배정 (원문): "τ1 corresponds to electrical artifacts or instrumental noise; τ2 is attributed to interfacial resistance at the CEI; τ3 – τ5 are typically associated with charge-transfer processes; and τ6 reflects diffusion-limited processes within the CAM [28,39]" (p.8).
- 60 °C: "the relative contribution of τ3 – τ5/τ6 changes markedly from 1 week to 3 weeks" (p.8).
- 70 °C: "a more pronounced τ6 contribution with longer storage durations" (p.8).
- 그림을 보지 않았으므로 봉우리 위치 · 크기는 [미확인].

### 5.12 형성 온도 60 · 70 · 80 °C (Fig. 7a–e · p.9 · 쪽 그림으로 봄 (크롭 아님))
- Fig. 7a: 방전 용량 209.8 · 217.3 · 188.2 mAh g⁻¹ [인쇄]. 쪽 그림으로 보면 충전은 ≈ 4.25 V 까지, 방전은 ≈ 3.0 V 까지다.
- 해석: "the decrease at 80 °C suggests that degradation-related resistance growth may already become significant under more severe operating conditions" (p.9).
- Fig. 7b (1 회 형성 뒤) · 7d (5 회 형성 뒤) Nyquist [판독 · 쪽 그림 · ±2 Ω]:
  - 1 회 뒤 Re 폭: 60 °C ≈ 6–9 · 70 °C ≈ 5–8 · 80 °C ≈ 8–15.
  - 5 회 뒤: 60 °C ≈ 7–15 · 70 °C ≈ 7–11 · 80 °C ≈ 8–30 (뚜렷한 반원).
  - 80 °C 패널만 x 축 0–40 이다.
- Fig. 7c: §3f.
- Fig. 7e:
  - ICE 와 retention 은 §3f [인쇄].
  - 쪽 그림의 왼쪽 선 그림에서 80 °C 용량 유지 곡선 끝 (15 사이클) 은 ≈ 72 % 로 읽힌다 [판독 · 쪽 그림 · 신뢰 낮음 · ±5]. 막대의 59.0 % 와 어긋나 보인다.
  - 선 그림이 0.2C 1 번째 사이클 기준이고 막대가 형성 기준이라면 둘 다 맞을 수 있지만, 기준은 원문에 없다 [미확인].
- 결론 문장: "These short-term cycling results indicate that 60 °C provides the most balanced condition among the temperatures tested" (p.9).

### 5.13 85 vs 90 wt% 장기 사이클 (Fig. 7f,g · p.9 · 쪽 그림으로 봄 (크롭 아님))
- §3f. 85 wt% 는 120 사이클 82.9 %, 90 wt% 는 55 사이클 82.3 % [인쇄]. 90 wt% 곡선은 쪽 그림에서 80 사이클까지 그려져 있다.
- 저자 연결: "This trend is also reflected in the pristine-state Rper analysis, in which the 85 wt% CAM cathode composite exhibited a lower Rper than the 90 wt% CAM cathode composite" (p.9). 사이클 셀은 조성마다 하나씩 보인다 (n 표기 없음 [미확인]).

### 5.14 형성 DRT (Fig. 8 · p.9 · 쪽 그림으로 봄 (크롭 아님))
- 축: γ(τ)/Ω (0–40, 3.90–4.25 V 곡선을 세로로 쌓음) vs log₁₀(τ/s) (−8 → 4).
- 원문: "A dominant peak appeared in the τ2 region (log τ ~ − 1 to 0), with minor contributions in the τ6 region (log τ ~ 1–2)" (p.9).
- 쪽 그림 판독 [±0.3 decade · 신뢰 중간]:
  - 1 회 형성 뒤 (a): 가장 큰 봉우리가 log τ ≈ +0.5–1.0 에 있다. 작은 봉우리는 ≈ −4.2 와 ≈ −3.3 에 있다. 세 온도 모양이 비슷하다.
  - 5 회 형성 뒤 (b): 60 °C 는 (a) 와 비슷하다. 70 °C 는 ≈ −4.3 봉우리가 커진다. 80 °C 는 주 봉우리가 ≈ +1 근처에서 맨 위 곡선 기준 ≈ 38 까지 자라고, −4 ~ −1 사이에도 봉우리가 여럿 생긴다.
  - 주 봉우리 위치가 본문이 말한 'τ2 (−1 to 0)' 범위보다 오른쪽 (느린 쪽) 으로 읽힌다 — 크롭으로 다시 확인이 필요하다 (§10-8).
- 저자 해석: "the main distinction at 80 °C is not simply a larger interfacial penalty, but the emergence of a coupled interfacial-and-transport degradation mode during repeated formation cycling" (p.9).
- Fig. S13 (85 wt% · 45 · 60 · 70 °C V–R) 은 안 봤다.

### 5.15 결론 (p.9–11)
- 85 wt% R_per: "decreasing from >150 Ω at 30 °C to 52.2 Ω at 60 °C and 31.8 Ω at 70 °C" (p.9).
- CAM A > 50 Ω vs CAM B < 5 Ω (4.3 V).
- "Operating at 60–70 °C improves cathode composite transport and contact characteristics and reduces Rper. However, prolonged storage under charged conditions and cycling at temperatures above 70 °C accelerates interfacial degradation and slow transport-related processes, as reflected by the enhanced τ2 and τ6 contributions, respectively" (p.9).
- 설계 창 = "~85 wt% CAM, fine LPSCl, and moderate-temperature operation near 60 °C under the present conditions" (p.11).

---

## 6. 기전 종합 — 측정한 것 · 추론한 것

| 주장 | 측정 (관측) | 추론 (해석 · 인과어) | 판단 |
|---|---|---|---|
| CAM 비율 ↑ → 수송 한계 ↑ | R_per 20 점 · n = 5 (Table S2) · SEM/EDS 정성 | "insufficient catholyte fraction … reduced continuity" (p.4) | 관측은 견고하다. '퍼콜레이션' 이라는 이름은 문턱 · 지수 분석 없이 붙였고, 두께 · 기하가 섞여 있다 |
| 온도 ↑ → 퍼콜레이션 한계 완화 | R_per 30→70 °C 5.1–7.5 배 ↓ | "temperature-assisted transport" · "contact" (p.4–5) | 조성에 무관한 비슷한 배수 → 벌크 활성화로도 설명된다. 연결성 변화의 증거는 없다 |
| 굵은 catholyte → 망 연결 약화 | Fig. 2e 5 점 (n = 1) | "less effective in forming continuous Li-ion transport networks" (p.4) | σ 차 (1.24 배) 를 빼도 1.2–2.1 배 → 방향은 지지된다. 오차 막대가 없다 |
| 60 °C 저장 1 주 → R_per ↓ | Fig. 2f (≈ 45 → ≈ 22) | "enhanced interparticle contact or local structural relaxation" (p.5) | 가설이다 (측정 없음) |
| 계면 저항은 CAM 이 지배 | V–R · Table S6 (R_CEI 69.1 vs 1.0) · Catholyte A↔B 교체 무시 가능 | "CAM-related properties" · "LIB-designed materials" (p.6) | CAM A/B 차이 (조성 · 코팅 · 입경) 가 블랙박스라 원인은 특정되지 않았다 |
| CAM A 의 저항 = 산화 분해 | XPS S⁰ · P2S5 더 큼 · R_CEI 큼 | "is attributable to accelerated oxidative degradation" (p.6) | 정성 일치까지다. 정량 XPS · 단계별 전압은 S8 (안 봄) |
| 60 °C 저장: 지연 증가 (잠복기) | R_interface 3 주 급증 · 4 주는 감소 | "incubation period" (p.7) | 저장 기간마다 셀 1 개 · 비단조 → 셀 간 편차와 구분되지 않는다 |
| OCV 가 Li 손실에 둔감 | OCV 강하 0.14 V vs retention 손실 28 % | H2–H3 "shallow voltage–SOC slope" (p.7) | 같은 원문의 GITT 숫자 (고 SOC 가 가장 가파름) 와 어긋난다 |
| 80 °C = 계면 + 느린 수송 결합 열화 | V–R 4.15 V 위 급증 · DRT τ2 · τ6 증가 · ICE 74.7 % | "coupled interfacial-and-transport degradation mode" (p.9) | τ6 영역이 측정 주파수 창 밖이라 '수송' 배정이 약하다 |

---

## 7. 우리 DFT · σ_ion 모델 대비 ★ (`../our_dft_baseline.md`)

### 7a. 항목별 대조

| 항목 | 이 논문 | 우리 ([D]) | 차이 / 이유 |
|---|---|---|---|
| SE 조성 | 상용 LPSCl ("Li6PS5Cl", p.1) · 실제 화학량론은 [미확인] · Cl-rich 없음 | comp1 = Li6PS5Cl · modelc = Li5.4PS4.4Cl1.6 | comp1 축에만 걸린다. modelc (Cl-rich) 비교는 원문에 없음 |
| 벌크 이온 전도 | σ 1.7–2.1 mS cm⁻¹ (펠릿 · 측정 온도 [미확인]) | σ(RT) 는 기준선에 없다. D(600 K) · Ea 는 MLIP-MD (UMA-s-1p1) 단일 궤적 | 다른 양 (σ vs D) 이다. 값 비교를 하지 않는다 |
| 활성화 에너지 | 원문은 계산 안 함. 1/R_per 겉보기 Ea 0.36–0.45 eV [카드 산술 · §3b] | comp1 0.253 eV (MLIP-MD · 벌크 Li 확산) | **직접 비교 금지.** 이 논문 값은 복합체 유효 (접촉 · 기하 · LiIn · 측정 아티팩트 포함). 방법 축도 다르다 (실험 EIS vs MLIP) |
| 산화 (층① 분해 onset) | 4.5 V 충전 뒤 S⁰ · P2S5 (두 CAM 모두 · CAM A 쪽이 큼) · R_interface 급증 ~4.3 V (CAM B · 45 °C) · ~4.15 V (80 °C · 5 회 형성 뒤) · CAM A 는 ~4.0 V 부터 증가 | onset 2.256 V (grand-potential · S-limited) · 산물 Li3PS4 + LiCl + **S** (2 e⁻) · 다음 단계 2.385 V (P₂S₇ + S) | **축이 다르다.** 이 논문의 '전압 onset' 은 전극 수준 저항 증가 (동역학 · CAM 표면 · 코팅 의존) 이지 열역학 분해 창이 아니다. S⁰ 관측은 우리 onset 반응 산물 (원소 S) 과 방향이 같지만, 원문은 S⁰ 가 처음 나타나는 전압을 수치로 주지 않는다 (S8 안 봄). P2S5 는 XPS 결합 에너지 배정일 뿐이고 우리 2 단계 상 (P₂S₇) 과 다른 상 이름이다 → 일치로 쓰지 않는다 |
| 기계 | 압착 120 · 370 MPa · 운전 80 MPa · 탄성 값 없음 | E_VRH · B₀ (DFT) | n/a |
| 전자구조 | 없음 | gap 2.066 / 2.099 eV (PBE) | n/a |
| σ_ion 모델: 퍼콜레이션 문턱 | 수치 없음 · 60–90 wt% 전 범위 연결 (R_per 유한) · d ln R/dw 가 80–85 wt% 위에서 약 2 배 [카드 산술] | [D] 에 DEM σ_ion 값 없음 | 값 비교 안 함. 검증용 상대 지도로만 쓴다 (§7c) |
| σ_ion 모델: 배위수 · 접촉 협착 | 원문에 없음 (R_per 한 덩어리) | — | 이 논문으로는 분리하지 못한다 |
| σ_ion 모델: SE–AM 계면 저항 | Table S6 · Ω (기하 면적 0.785 cm² 기준 Ω·cm² 환산 가능 · 실제 접촉 면적 없음) | — | 면적 비저항 (Ω·cm² per 실제 접촉 면적) 으로 바꿀 수 없다. 우리 모델의 접촉 면적과 곱해야 비교된다 |

### 7b. 층위를 갈라 쓴 결론 (보고서 · 원고용)
- **층 1 (재료 벌크)**: 이 논문의 LPSCl 계 σ 1.7–2.1 mS cm⁻¹ 는 측정 온도 · 압력이 없는 펠릿 값이다. 우리 MLIP D · Ea 와 같은 표에 놓지 않는다.
- **층 2 (복합체 수송)**: R_per 는 '복합체 유효 수송 저항 (Ω · 기하 · 두께 미정)' 이다. 우리 σ_ion 모델 출력과는 **같은 조성 계열 안의 비율** (R(x)/R(85 wt%) · 온도비 · 입자 크기비) 로만 대조할 수 있다.
- **층 3 (계면 · 산화)**: 이 논문의 계면 저항 증가 onset (~4.15–4.3 V) 과 우리 층① onset 2.256 V 는 다른 양이다. 차이 (~2 V) 를 '불일치' 로도 '일치' 로도 쓰지 않는다. 축을 반드시 이름 붙인다 (전극 저항 증가 onset vs 열역학 분해 onset).

### 7c. 우리 계산 · 모델로 답할 수 있는 이 논문의 '추정' (제안 · 계산 안 함)
1. **부피 % 변환 + 퍼콜레이션 맞춤**: 우리 밀도 가정으로 Table S1 (wt%) 을 부피 % 로 바꾼다. 그다음 Table S2 의 20 점 (n = 5 · SD 있음) 을 퍼콜레이션 꼴 (R ∝ (φ − φc)^−t) 이나 우리 DEM σ_ion 출력에 맞춘다.
   - 이때 고정 면적 용량 (2.5 mAh cm⁻²) 에서 층 두께가 조성마다 달라지는 효과 (복합체 질량 ∝ 1/x) 를 모델 쪽에서 넣어야 한다.
   - 논문은 두께를 주지 않았으므로 상대값만 쓴다.
2. **온도비 검정**: 기하가 고정이고 벌크 σ(T) 만 변하면 R(30)/R(70) 은 조성에 무관해야 한다. 관측은 5.1–7.5 로 흩어진다. 우리 모델에서 접촉 협착의 온도 의존을 켜고 끄며 이 흩어짐이 설명되는지 본다.
3. **입자 크기 효과**: coarse (8.5 µm) vs ≤ 5 µm 의 R_per 비를 σ 차로 보정하면 1.2–2.1 이다 [카드 산술]. DEM 에서 catholyte 입경만 바꾼 배위수 · 경로 굴곡도 비와 대조한다.
4. **계면 면적 환산**: Table S6 의 R_CT (11.7–75.3 Ω) 에 우리 DEM 의 AM–SE 접촉 면적 (셀 면적 0.785 cm² 기준) 을 곱해, 접촉 면적당 비저항의 범위를 추정한다. CAM 입경이 [미확인] 이라 범위로만 낸다.

---

## 8. DFT / 계산 방법 ★

- **code / functional / pseudo / k-points / ecut / supercell / DFT+U**: 해당 없음 (원자 단위 계산 0).
- **AIMD / MLIP**: 해당 없음.
- **무질서 처리**: 해당 없음.
- **연속체 모형**: 없음. TLM 식 (Eq. (1)–(3)) 은 맞춤 모형이 아니라 외삽 해석의 근거로만 쓰였다. 기호 정의 [미확인].
- **자료 처리**:
  - 스프레드시트 수식 (INDEX · MATCH · LOOKUP) 으로 R_per 를 자동 추출했다 (Fig. S2). 프로그램 이름은 [미확인].
  - DRT 프로그램 · 정규화는 [미확인]. 등가 회로 맞춤 프로그램 · 회로 도형도 [미확인].
  - CRediT 의 'Software' 담당 = Yoon Jae Kim · Sion Kim (p.11).

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리 활용 |
|---|---|---|
| 1 | 개념 모식: 왼쪽 Li⁺ 퍼콜레이션 경로 (빨간 선) · 공극 (청록 점선), 가운데 PEEK/SUS 반쪽 셀 (양극 / 분리막 / Li-In) 과 볼트 프레임, 오른쪽 CAM–catholyte 계면 (파란 테두리) — 첨부로 봄 · 정량 없음 | 발표용 개념도 참고. 입경비는 실제와 무관 |
| 2a | R_per 상자 그림, CAM 60–90 wt% × 30 · 45 · 60 · 70 °C (n = 5) — 평균은 Table S2 [인쇄] · 이상점 판독 §3b — 첨부로 봄 | ★ σ_ion 모델 상대 검증용 20 점 지도 |
| 2b,c | 30 · 45 °C 첫 충방전 (70–90 wt% · 60 wt% 없음 · ≈ 2.8–4.3 V) — 90 wt% 방전 26 / 101 mAh g⁻¹ · 30 °C 90 wt% 방전 시작 3.93 V — 첨부로 봄 | 고 CAM 의 이용률 붕괴 · 저항 강하의 정성 자료 |
| 2d | 45 °C dQ/dV (70–90 wt%) — 봉우리 ≈ 3.58 · 3.77 · 4.0 · 4.2 V, 90 wt% 감쇠 · 이동 — 첨부로 봄 · 원문 해석 없음 | 분극 증가의 정성 지표 |
| 2e | CAM B 85 wt%, coarse (8.5 µm) vs Catholyte B 의 R_per (30–80 °C · 점 하나씩) — 첨부로 봄 · 판독 §3c | ★ 입경 효과 (σ 보정 뒤 1.2–2.1 배) 대조 |
| 2f | 85 wt% 저장 (60 · 70 °C · 0–4 주) R_per 상자 그림 — 60 °C 1 주에 ↓, 70 °C 는 2 주만 60 °C 를 넘는다 — 첨부로 봄 | 저장 중 접촉 · 망 변화 가설의 원자료 (셀 수 [미확인]) |
| 3a–c | 45 °C 충전 중 (3.90–4.50 V · 0.02 V 계단) Nyquist: A+B 는 호가 ≈ 290 Ω 까지 자람, B+A · B+B 는 ≤ ≈ 20 Ω — 첨부로 봄 | 전압 계단 EIS 의 원형 |
| 3d | V–R: CAM A ≫ CAM B (4.30 V ≈ 55 vs ≈ 3 Ω · 4.50 V ≈ 294 vs ≈ 20 Ω) — 첨부로 봄 · §3d | 계면 저항 크기 · 단위 (Ω) 기준 |
| 3e | CAM B + Catholyte B 의 CAM 비율별 V–R (≈ 4.3 V 위 급증 · 4.48 V 에서 14.8–56 Ω) — 첨부로 봄 | 조성 → 계면 저항 감도가 R_per 보다 작다는 근거 |
| 3f | 4.5 V 충전 뒤 Nyquist + 맞춤 + R_s / CEI / CT 막대 — A+B 157 Ω, B 막대 라벨이 Table S6 과 바뀐 꼴 — 첨부로 봄 | 맞춤 성분 크기 · Table S6 과 대조 |
| 4 | XPS S 2p · P 2p, pristine vs 4.5 V 충전 뒤 (A+B · B+B): S⁰ · P2S5 생성, CAM A 쪽이 큼 — 첨부로 봄 · 위치 판독 §3g | 우리 층① 산물 (원소 S) 과 방향 대조 (onset 전압 비교는 불가) |
| 5a | 60 °C 저장 전압 · OCV 추적 (0–35 일 · Reference + 7–28 일) · OCV 표지 [인쇄] — 첨부로 봄 | 저장 프로토콜 이해 |
| 5b | 60 °C 저장 뒤 충전 중 V–R (1–4 주 · 3 주 최대) — 첨부로 봄 | 비단조 → n = 1 경계 사례 |
| 5c | 60 °C 저장 뒤 Nyquist (7–28 일 · 28 일만 x 0–50) — 첨부로 봄 | 축 차이 주의 |
| 6 | 70 °C 저장: (a) OCV [인쇄 = Table S10] · (b) V–R (4 주 최대 · 3 주 최소) · (c) Nyquist — 쪽 그림으로 봄 (크롭 아님) | 70 °C 열화 (용량) 와 R_interface 가 어긋나는 사례 |
| 7a | 60 · 70 · 80 °C 첫 형성 (0.1C · 3.0–4.25 V) 방전 209.8 / 217.3 / 188.2 [인쇄] — 쪽 그림으로 봄 (크롭 아님) | 온도 창 |
| 7b–d | 1 · 5 회 형성 뒤 Nyquist · V–R (80 °C 5 회 뒤 ~4.15 V 위 급증 · ≈ 4.4 → ≈ 10 Ω) — 쪽 그림으로 봄 (크롭 아님) | 고온 형성의 계면 onset 사례 |
| 7e | 15 사이클 유지율 · CE 선 + ICE / retention 막대 (92.9 / 96.3 · 86.5 / 85.6 · 74.7 / 59.0 [인쇄]) — 쪽 그림으로 봄 (크롭 아님) | 80 °C 선 그림 끝 ≈ 72 % 판독과의 기준 차이 확인 필요 |
| 7f,g | 85 vs 90 wt% 1C · 60 °C 장기 사이클 (82.9 %/120 · 82.3 %/55 [인쇄]) — 쪽 그림으로 봄 (크롭 아님) | 고 CAM 설계점 근거 (n 미기재) |
| 8 | 1 · 5 회 형성 뒤 DRT (60 · 70 · 80 °C · 3.90–4.25 V 쌓음) — 주 봉우리 log τ ≈ +0.5–1 로 읽힘 · 80 °C 5 회 뒤 크게 증가 — 쪽 그림으로 봄 (크롭 아님) | τ 배정 검증 필요 (측정 창 밖) |
| S1 | pristine Nyquist 원자료, 5 조성 × 30–70 °C — **안 봄** | R_per 재추출에 필요 (메인 세션 확인 권장) |
| S2 | R_per 추출 스프레드시트 (85 % · 60 °C · Cell1 · 30 점 · 수식 · 교점 26.901 · R_per 57.281) — 첨부로 봄 | ★ 추출 알고리즘을 그대로 재현 가능 (§4e) |
| S3–S5 | SEM/EDS (분말 · 펠릿 윗면 · 단면, 60 · 70 · 85 · 90 wt%) — **안 봄** | 영상 분할로 catholyte 연결성을 정량하면 σ_ion 모델 입력 후보 |
| S6 | LPSCl 계 SE 의 AC 임피던스 — **안 봄** | Table S4 의 원자료 |
| S7 | NCM/LZC · LFP/LZC pristine EIS · R_per — **안 봄** | Table S5 의 원자료 |
| S8 | CAM A + Catholyte A: 3.6 · 4.0 · 4.5 V 단계별 XPS + in situ EIS — **안 봄** | S⁰ 출현 전압 (층① 대조) 의 유일한 단서 |
| S9 | CAM B + Catholyte B 비율별 in situ Nyquist — **안 봄** | Fig. 3e 원자료 |
| S10 | GITT (a) 전체 · (b) SOC 100→80 % 확대 — **안 봄** | OCV–SOC 논증 검산 |
| S11,S12 | 60 · 70 °C 저장 1–4 주 DRT — **안 봄** | τ 배정 확인 |
| S13 | 85 wt% 의 45 · 60 · 70 °C V–R — **안 봄** | 온도별 계면 onset |
| Table S1 | 배합 wt% (CAM 60–90 · catholyte 37–7 · VGCF 3) — SI 글 층 | ★ σ_ion 모델 조성 입력 (부피 % 변환 필요) |
| Table S2 | R_per 평균 ± SD (5 조성 × 4 온도 · n = 5) — SI 글 층 | ★ 검증 지도 |
| Table S3 | 30 · 45 °C R_per (Table S2 의 부분 반복) — SI 글 층 | 본문이 '전기화학 성능' 근거로 잘못 가리킴 |
| Table S4 | SE 입경 (D50) · σ — SI 글 층 | 입경 · σ 입력 |
| Table S5 | NCM/LPSCl 85:15 · NCM/LZC 70:30 · LFP/LZC 40:60 R_per (60 °C) — SI 글 층 | 계 사이 절대 비교 금지 (원문) |
| Table S6 | 4.5 V 충전 뒤 R_SSE · R_CEI · R_CT · C · χ² — SI 글 층 | ★ 계면 저항 크기 (Ω) · 시상수 |
| Table S7, Table S10 | 60 · 70 °C 저장 OCV — SI 글 층 | 저장 자가방전 |
| Table S8, Table S9 | 60 · 70 °C 저장 retention · CE · recovery — SI 글 층 | 비단조 → 셀 간 편차 |

---

## 10. 비판 — 이 논문의 약한 곳 ★

1. **R_per 는 물성이 아니라 셀 값 (Ω) 이다.**
   - 면적 정규화도 두께도 없다. 면적 용량 2.5 mAh cm⁻² 고정이라 CAM 비율마다 층 두께가 다르다 (복합체 질량 ∝ 1/x [카드 산술]).
   - 그래서 조성 간 R_per 비는 유효 σ 비와 같지 않다. 고 CAM 층이 더 얇으니 실제 σ_eff 하락은 R_per 증가보다 더 크다. 방향만 [카드 산술] 이고 크기는 [미확인] 이다.
2. **'퍼콜레이션' 이름에 비해 퍼콜레이션 분석이 없다.**
   - 문턱 값 · 지수 · 부피 % 가 없다. 전 범위 (catholyte 37→7 wt%) 에서 R_per 는 유한하고 매끈하게 늘어난다.
   - 원문 스스로 "Rper is not intended to represent a purely isolated ionic resistance" (p.3) 라고 물러선다.
3. **추출이 두 점 직선에 의존한다.**
   - Fig. S2 수식은 각 선을 양끝 두 점으로만 정한다 (회귀 아님). 한 점의 잡음이 교점에 그대로 들어간다.
   - '45°' 선의 실제 기울기는 1.223 (50.7°), '90°' 선은 2.669 (69.5°) [카드 산술]. 차단 TLM 의 이상적인 수직선에서 20° 벗어난다. 이 비이상성 (누설 · CPE) 을 논의하지 않는다.
   - 시작점 좌표의 짝 어긋남 (§14 ⑯) 은 결과에 0.08 Ω 영향뿐이다 [카드 산술].
4. **반쪽 셀 TLM 의 전제를 검증하지 않았다.**
   - LiIn 상대극 · 분리막 · 접촉 임피던스가 '45°' 영역에 섞일 수 있다.
   - 대칭 차단 셀 · 두께 변화 시험 · 독립 굴곡도 측정 (예: 원문 [25] 같은 접근) 과의 교차 검증이 없다.
5. **온도 효과를 '퍼콜레이션 완화' 로 읽기 어렵다.**
   - R(30)/R(70) 이 60–90 wt% 에서 5.1–7.5 로 조성과 무관하게 비슷하다 [카드 산술].
   - 같은 숫자를 LPSCl 벌크 전도의 열활성 (겉보기 Ea 0.36–0.45 eV) 만으로도 설명할 수 있다. 연결성 변화를 따로 보여주는 자료가 없다.
6. **CAM A vs B 비교의 교란 변수.**
   - CAM B 의 조성 (x · y · z) · 코팅 · 입경 · 표면 처리가 모두 비공개다. '계면 저항은 CAM 이 지배한다' 는 결론은 'CAM B 제품이 더 낫다' 이상으로 원인을 특정하지 않는다.
   - CAM B · Catholyte B · 분리막은 공저자 소속사 (LGES) 제품이고 연구비도 LGES 가 냈다 (p.11). 이해충돌 선언은 "no known competing financial interests" 다. 사실만 적는다.
7. **저장 · 사이클 시험의 표본 수.**
   - 저장 기간마다 셀 1 개로 보인다 (Fig. 5a · 6a). retention · recovery · R_interface 가 비단조다: 60 °C 4 주 R < 3 주, 70 °C 3 주 R 최소, 2 주 recovery > 1 주.
   - 70 °C 3 주 recovery 41.0 % 셀의 R_interface 가 가장 낮다 → 용량 손실을 계면 저항으로 설명하지 못하는 사례다. 원문은 이 점을 다루지 않는다.
8. **DRT 배정이 측정 창과 맞지 않는다.**
   - EIS 하한이 100 mHz 이므로 측정 τ 상한은 τ = 1/(2πf) 로 1.6 s (log τ 0.20), τ = 1/f 로 10 s (log τ 1.0) 다 [카드 산술].
   - 원문의 τ6 영역 "log τ ~ 1–2" (10–100 s) 는 측정 창 끝이거나 밖이다. 그 봉우리는 DRT 정규화의 외삽일 수 있다.
   - 쪽 그림 판독상 주 봉우리도 log τ ≈ +0.5–1 로 'τ2 (−1 to 0)' 서술과 어긋나 보인다 (크롭 재확인 필요).
   - τ 배정은 인용 [28,39] 에 기댄 것이다. 봉우리별 온도 의존 · 대칭셀 대조 같은 자체 검증이 없다.
9. **등가 회로와 DRT 배정이 서로 맞지 않는다.**
   - Table S6 의 R·C 시상수는 log τ = −1.70 (A+B CEI) · −2.01 (A+B CT) · −4.2 ~ −4.3 (B 셀 CEI) · −2.5 ~ −2.6 (B 셀 CT) 이다 [카드 산술]. 어느 것도 DRT 'τ2 (−1 to 0)' 범위에 없다.
   - A+B 에서는 CEI 가 CT 보다 느려 B 셀과 순서가 거꾸로다.
   - 두 측정의 온도 · 전압이 달라 엄밀한 모순은 아니지만, 두 분해법이 같은 물리량을 가리킨다는 점은 보여주지 못했다.
   - B 셀의 R_CEI 는 둘 다 정확히 1.0 Ω 이고, χ² 는 A+B (0.4) 보다 70–90 배 크다 (27 · 35 ×10⁻⁵). '70 배' 는 맞춤 분해능 수준의 값 (1.0 Ω) 을 분모로 둔 비다.
10. **R_interface 추출법이 쓰여 있지 않다.**
    - V–R plot 의 R_interface 를 Nyquist 에서 어떻게 뽑았는지 (반원 지름? 맞춤?) 없다.
    - 계단마다 쉬지 않고 쟀으므로 ("immediately after charging") 비평형 · 확산 성분이 섞였을 수 있다.
    - 고 CAM (90 wt%) 에서 3.90 V 값부터 높은 것이 R_per 성분의 혼입인지 판단할 수 없다.
11. **XPS 는 정성뿐이다.** 면적 % · O 1s · 금속 · Cl 스펙트럼이 없다. 분해 · 시료 채취 위치 · 에너지 보정도 없다. 원문도 '보조 증거' 로 한정한다.
12. **OCV 논증의 자기모순.** 고 SOC 의 '얕은 기울기' 를 주장하면서, 근거로 든 GITT (NCM811 · SOC100 OCV ≈ 4.30 V) 는 고 SOC 쪽이 가장 가파르다고 보여준다 (§14 ⑨). 게다가 GITT 셀 (NCM811 = CAM A) 과 저장 셀 (CAM B 로 보임 [미확인]) 의 CAM 이 다를 가능성이 크다.
13. **'85 wt% 설계점' 의 기준이 정성적이다.**
    - 80 wt% 는 R_per 와 첫 방전 용량 모두에서 85 wt% 보다 낫다 (Fig. 2b,c).
    - 85 wt% 선택은 "maximizes CAM fraction while retaining manageable percolation resistance" (p.7) 라는 정성 기준이다. 에너지 밀도 계산은 없다.
14. **방법 기술의 빈칸**: 1C 장기 사이클 조건, Fig. 2b–d 전압 창, C-rate 기준, LiIn 조성, 양극 두께, σ 측정 온도 · 압력, DRT · 맞춤 프로그램이 모두 없다.

---

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

- **논문이 쓴 것**:
  - TLM 꼴 외삽 R_per (스프레드시트 자동화 · Fig. S2) · 셀 5 개 평균 ± SD (Table S2) · 상자 그림 (Fig. 2a,f).
  - 전압 계단 EIS → V–R plot (Fig. 3d,e · 5b · 6b · 7c) · DRT (Fig. 8 · S11 · S12).
  - 등가 회로 맞춤 (Table S6 · χ²) · XPS 봉우리 분해 (Fig. 4) · GITT (Fig. S10) · dQ/dV (Fig. 2d).
- **이 digest 가 한 판독 · 산술**:
  - 첨부 크롭 6 장 (Fig. 1 · 2 · 3 · 4 · 5 · S2) 을 패널마다 가장 가까운 두 눈금으로 보간했다. 오차는 각 표에 적었다.
  - Fig. 6 · 7 · 8 은 본문 쪽 그림으로만 봤다 (해상도가 낮아 오차를 크게 잡고 '쪽 그림으로 봄 (크롭 아님)' 으로 표시).
  - [카드 산술] 목록:
    - R_per 비 · d ln R/dw · 4 점 Arrhenius 겉보기 Ea · Ω·cm² 환산
    - Table S6 시상수 · 주파수
    - Fig. S2 교점 · 각도 검산 · 시작점 짝 어긋남의 영향 (0.08 Ω)
    - Fig. 2e σ 보정비
    - Fig. 7 ICE 역산 충전 용량
    - OCV 강하 · GITT 논증 산술
- 그림 판독이 본문과 어긋난 곳은 §14 에 모았다.

---

## 12. 적용 인사이트 ★

- ① **σ_ion 모델의 상대 검증 세트로 Table S2 를 쓴다.** 5 조성 × 4 온도 · n = 5 · SD 가 있는 R_per 20 점이 있다. 절대값이 아니라 R(x)/R(85 wt%) 와 온도비로 맞추고, 고정 면적 용량에서 두께가 조성마다 다른 효과를 모델 쪽에서 넣는다.
- ② **'문턱' 을 찾으면 80–85 wt% (catholyte 17→12 wt%) 위의 민감도 2 배 증가를 본다** [카드 산술 §3b]. 원문은 수치 문턱이 없으므로 우리 모델이 부피 % 기준의 문턱을 내면, 이 꺾임과 대응시키는 것이 유일한 실험 비교점이다.
- ③ **입경 효과 정량**: catholyte 8.5 µm vs ≤ 5 µm 는 σ 보정 뒤 1.2–2.1 배다. DEM 에서 catholyte 입경만 바꾸는 시험의 목표 범위로 쓴다 (오차 막대 없음 · 점 하나).
- ④ **계면 저항 (SE–AM) 은 Ω 로만 있다.** R_CT 11.7–75.3 Ω (45 °C · 4.5 V 충전 뒤 · 0.785 cm² 셀) 은 접촉 면적 없이는 모델 입력이 되지 않는다. 우리 DEM 접촉 면적과 곱해 범위 검산용으로만 쓴다.
- ⑤ **산화 축 서술 규율**: 이 논문의 '계면 저항 onset ~4.15–4.3 V' 를 우리 층① onset (2.256 V) 과 같은 문장에 둘 때는 반드시 축 (전극 저항 증가 vs 열역학 분해) 을 붙인다. S⁰ 관측은 우리 onset 산물 (원소 S) 과 방향만 같다고 쓴다.

---

## 13. 인용 가능 문장 (원문 그대로 · 쪽 표기)

1. "Here, we establish an impedance-derived electrochemical descriptor, percolation resistance (Rper), to quantitatively evaluate percolation-related Li-ion transport limitations within complex cathode architectures." (p.1)
2. "A transport-limited cathode composite regime is identified, in which Rper sharply increases beyond a critical CAM loading, indicating reduced continuity of effective ionic pathways." (p.1)
3. "Notably, the cathode with 85 wt% CAM exhibits reduced Rper, reaching 52.2 Ω at 60 °C." (p.1)
4. "Elevated temperature alleviates transport limitations, whereas prolonged exposure accelerates interfacial degradation, revealing a fundamental competition between kinetic activation and interfacial instability." (p.1)
5. "because lithium ions in the cathode composite must migrate exclusively through interconnected SSE domains, Li-ion transport is highly sensitive to the continuity of the Li-ion-conducting catholyte network." (p.2)
6. "Consequently, transport bottlenecks inside the cathode composite are often conflated with charge-transfer resistance or interfacial degradation, obscuring the true origin of performance decay." (p.2)
7. "It should be noted that Rper is not intended to represent a purely isolated ionic resistance, but rather an impedance-derived descriptor reflecting the effective transport response of the cathode composite, including catholyte connectivity, solid–solid contact, and percolation-related Li-ion transport pathways." (p.3)
8. "A key advantage of this approach is that percolation-related transport limitations can be quantitatively evaluated directly in each fabricated cell through a simple pristine-state EIS measurement, while preserving the intact cell configuration and without requiring additional destructive microstructural characterization." (p.3)
9. "The high-frequency real-axis intercept and the real-axis value obtained from the intersection of the extrapolated lines were used for the Rper calculation." (p.3)
10. "Across these observations, increasing the CAM ratio reduced the relative fraction of catholyte-rich regions and led to a more spatially fragmented distribution of the catholyte phase, consistent with increasingly restricted Li-ion transport pathways at high CAM loading." (p.3)
11. "At 30 °C, Rper increased substantially with increasing CAM loading, rising from 48.5 Ω at 70 wt% CAM to 162.7 Ω at 85 wt% CAM and reaching 418.4 Ω at 90 wt% CAM loadings" (p.4)
12. "supporting the interpretation that a minimum catholyte fraction is required to preserve effective Li-ion percolation pathways." (p.4)
13. "when using a coarser LPSCl catholyte with a larger particle size (8.5 μm) compared to Catholyte B, the Rper value increased, indicating that coarse catholyte particles are less effective in forming continuous Li-ion transport networks within the cathode composite." (p.4)
14. "Therefore, the absolute Rper values should not be interpreted as a direct one-to-one comparison among different chemistries" (p.4)
15. "This suggests that moderate thermal storage can improve the effective transport and contact network within the cathode composite, possibly through enhanced interparticle contact or local structural relaxation within the sulfide SSE network." (p.5)
16. "The data further indicate that cathode composites with high CAM loading can maintain acceptable transport characteristics only within a limited transport window, beyond which the ionic pathway becomes increasingly fragile." (p.5)
17. "these results indicate that, for the tested material pairings, interfacial resistance evolution is more strongly affected by CAM-related properties than by catholyte exchange alone under the present conditions." (p.6)
18. "Notably, CAM A was originally optimized for a conventional LIB system, and our results suggest that simply repurposing such LIB-designed materials may lead to substantial interfacial penalties in sulfide-based ASSB cells." (p.6)
19. "revealing that the resistance component associated with the cathode electrolyte interphase (CEI) is approximately 70 times larger for the CAM A-based cell than for the CAM B-based counterpart (Fig. 3f and Table S6)" (p.6)
20. "Therefore, the XPS results are used here as supporting chemical evidence rather than as a complete identification of all CEI components." (p.6)
21. "supporting the interpretation that the pronounced increase in interfacial resistance in the CAM A-based cell is attributable to accelerated oxidative degradation at the cathode-electrolyte interface." (p.6)
22. "revealing a pronounced increase in interfacial resistance at voltages above 4.3 V (vs. Li/Li+). Notably, the interfacial resistance differences among cells with 60–85 wt% CAM were minimal" (p.7)
23. "within this composition window, the transport limitation represented by Rper is more sensitive to CAM loading than the voltage-dependent interfacial resistance response." (p.7)
24. "Accordingly, 85 wt% CAM was selected as a practically relevant cathode composite design point that maximizes CAM fraction while retaining manageable percolation resistance." (p.7)
25. "This delayed increase suggests that resistance growth becomes electrochemically apparent only after an incubation period under 60 °C charged-state storage, rather than indicating an abrupt degradation event at a single time point." (p.7)
26. "the OCV decreases from around 4.30 V (vs. Li/Li+) at SOC 100% to 4.15 V (vs. Li/Li+) at SOC 90%, corresponding to a voltage change of only around 0.15 V for a 10% decrease in SOC." (p.8)
27. "Specifically, τ1 corresponds to electrical artifacts or instrumental noise; τ2 is attributed to interfacial resistance at the CEI; τ3 – τ5 are typically associated with charge-transfer processes; and τ6 reflects diffusion-limited processes within the CAM [28,39]." (p.8)
28. "Accordingly, the transport benefit gained at higher temperature does not translate directly into storage stability, highlighting the narrow practical window between kinetic improvement and thermally accelerated degradation." (p.8)
29. "After five formation cycles, cells cycled at 80 °C exhibited a steep rise in interfacial resistance above ~4.15 V (vs. Li/Li+)" (p.9)
30. "This evolution indicates that the main distinction at 80 °C is not simply a larger interfacial penalty, but the emergence of a coupled interfacial-and-transport degradation mode during repeated formation cycling." (p.9)
31. "The CAM A-based cathode composite, originally designed for LIB applications, exhibits substantially higher resistance (> 50 Ω) than the CAM B-based cathode composites (< 5 Ω) at 4.3 V (vs. Li/Li+)" (p.9)
32. "these findings identify a cathode composite design window centered on ~85 wt% CAM, fine LPSCl, and moderate-temperature operation near 60 °C under the present conditions" (p.11)

**랩 표기 초안 (영문 · 우리 문장)**
- "In LPSCl/NCM composites (Chang et al., 2026), the impedance-derived transport descriptor R_per increased 10–15-fold from 60 to 90 wt% CAM at 30–70 °C (n = 5 cells per condition), without a resolved percolation threshold; R_per is a cell-level resistance (Ω, 0.785 cm², thickness not reported) and is used here only as a relative benchmark."

---

## 14. 주의 / 한계 (인용 규율)

- R_per · R_interface · R_CEI · R_CT 는 모두 **Ω (셀 값)** 이다. Ω·cm² 로 쓸 때는 "기하 면적 0.785 cm² 로 우리가 환산" 이라고 밝힌다.
- 겉보기 Ea 0.36–0.45 eV 는 **우리 산술** 이다 (원문에 없음). 인용하면 '복합체 유효 · Chang 2026 Table S2 로 우리가 계산' 이라고 적는다.
- CAM B 의 조성 · 표면, catholyte 의 정확한 화학량론은 비공개다. 'NCM' 일반으로 확장하지 않는다.

### 원문 내부 불일치 (확인한 산술과 함께)

**① Reference OCV**: Table S7 Ref 행 4.16 · **4.18** · 4.18 · 4.18 V (SI p.22) ↔ Fig. 5a 그림 글자 4.16 · **4.10** · 4.18 · 4.18 V (첨부로 봄). 둘째 값이 다르다. 70 °C (Table S10 ↔ Fig. 6a) 는 일치한다.

**② '85 wt% · 60 °C' R_per 가 넷이다.**

| 출처 | 값 | Table S2 평균 52.2 ± 3.7 Ω 기준 |
|---|---|---|
| Table S2 (n = 5) | 52.2 ± 3.7 Ω | — |
| Fig. S2 Cell1 | 57.281 Ω | +1.4 SD |
| Table S5 · p.4 (NCM/LPSCl 85:15) | 61.1 Ω | +2.4 SD |
| Fig. 2e Catholyte B | ≈ 48 Ω [판독 ±5] | −1.1 SD |

  - SD 배수는 [카드 산술] 이다.
  - Table S5 의 조성 표기 "85 : 15 (CAM:SSE)" 는 Table S1 의 85 : 12 : 3 (CAM : catholyte : VGCF) 과 다르다. 같은 배합인지 [미확인].

**③ Fig. 2f pristine ↔ Table S2**: Fig. 2f 85 wt% pristine 은 70 °C ≈ 18 Ω · 60 °C ≈ 45 Ω [판독 ±2] 이다. Table S2 85 wt% 는 70 °C 31.8 ± 2.0 · 60 °C 52.2 ± 3.7 Ω 이다. 70 °C 차이는 ≈ 14 Ω (≈ 7 SD [카드 산술]). 다른 셀 묶음 · 다른 CAM 일 수 있지만 원문에 설명이 없다.

**④ Fig. 2f 서술 ↔ 그림**:
- 본문은 70 °C 에서 "after 1 week of storage, Rper increased and exceeded its value at 60 °C" (p.5) 라고 쓴다.
- 그림에서는 1 주에 70 °C ≈ 18 < 60 °C ≈ 22 이고, 넘는 것은 2 주 (≈ 42 vs ≈ 23) 뿐이다. 3 · 4 주에는 다시 낮다 (≈ 29 · ≈ 24 vs ≈ 37 · ≈ 39) [판독 ±2].

**⑤ Table S3 인용**: "a notable improvement in electrochemical performance (Table S3)" (p.4) 라고 쓰지만, Table S3 (SI p.18) 에는 30 · 45 °C R_per 만 있다 (Table S2 의 반복). 전기화학 성능 값이 없다.

**⑥ Fig. 3f 막대 ↔ Table S6**:

| | Fig. 3f 막대 [판독 · 눈금 40 Ω · ±1] | Table S6 [인쇄] |
|---|---|---|
| B+A | R_s ≈ 12.9 · 합 ≈ 28.5 | R_SSE 9.9 · 합 22.6 |
| B+B | R_s ≈ 10.1 · 합 ≈ 22.3 | R_SSE 13.1 · 합 28.8 |

  - 두 B 막대의 라벨이 표와 서로 바뀐 꼴이다.
  - Nyquist 출발 Re (Fig. 3b ≈ 10.5 · 3c ≈ 13.5) 는 표 쪽과 맞는다.

**⑦ CAM A + Catholyte B 의 4.5 V 저항이 두 배 차이 난다.**
- Fig. 3d (≈ 294 Ω) · Fig. 3a (호 끝 ≈ 303 Ω) [판독].
- Table S6 R_CEI + R_CT = 69.1 + 75.3 = 144.4 Ω [카드 산술] · Fig. 3f 호 폭 ≈ 177 Ω [판독].
- 같은 "after charging to 4.5 V" 인데 약 2 배다. 측정 시점 (충전 중 vs 충전 뒤 휴지) 차이일 수 있으나 [미확인].

**⑧ 전압 창**: Fig. 2b,c 는 충전 ≈ 4.3 V · 방전 ≈ 2.8 V 에서 끝난다 [판독 ±0.03 V]. Methods 의 형성 창은 3.0–4.25 V (p.2) 다. Fig. 2b–d 의 프로토콜은 원문에 없다.

**⑨ OCV–SOC 논증**:
- 본문은 고 SOC 의 "relatively shallow voltage–SOC slope" (p.7) 를 말한다.
- 같은 원문의 GITT 는 SOC 100→90 % 에 0.15 V, 90→80 % 에 0.06 V 로, 고 SOC 쪽이 가장 가파르다 (p.8).
- 산술 [카드 산술]: 60 °C 3 주 셀 retention 72.0 % → 전하 손실 ≈ 28 %. GITT 로 기대되는 OCV 강하는 ≥ 0.15 + 0.06 = 0.21 V (나머지 8 % 까지 넣으면 ≈ 0.21–0.26 V). 관측은 평형 4.21 → 4.07 V = 0.14 V (컷오프 4.25 기준 0.18 V) 다.
- 관측 OCV 강하가 GITT 예측보다 작다는 결론 자체는 숫자로 성립한다. 그러나 그 이유를 '얕은 기울기' 로 든 설명은 원문 GITT 와 맞지 않는다.
- GITT 의 SOC100 OCV (≈ 4.30 V) 도 저장 프로토콜 상한 (4.25 V) · 평형 전압 (4.21 V) 보다 높아 SOC100 정의가 다르다. GITT 셀은 "NCM811 cells" (CAM A) 다.

**⑩ 비단조 저장 자료**:
- 60 °C R_interface: 4 주 (≈ 6.0 → 7.8 Ω) < 3 주 (≈ 6.6 → 11.5 Ω) [판독 · Fig. 5b].
- 70 °C: 3 주 (≈ 4.0 → 6.2) 가 가장 낮다 [판독 · 쪽 그림 Fig. 6b].
- recovery 2 주 > 1 주 (60 °C 96.9 > 94.0 · 70 °C 79.8 > 69.2 · Table S8 · S9).
- 본문은 단조 서술 ("much earlier and more severe" 등) 만 한다.

**⑪ Fig. 7e 기준**: 80 °C retention 막대 59.0 % [인쇄] ↔ 같은 패널 선 그림의 15 사이클 끝 ≈ 72 % [판독 · 쪽 그림으로 봄 (크롭 아님) · 신뢰 낮음]. 기준 (형성 vs 0.2C 첫 사이클) 이 다르면 모순이 아니다. [미확인] · 크롭으로 재확인 필요.

**⑫ DRT 주 봉우리 위치**: 본문 "dominant peak … τ2 region (log τ ~ −1 to 0)" (p.9) ↔ 쪽 그림 Fig. 8 에서는 log τ ≈ +0.5–1.0 [판독 · 쪽 그림 · ±0.3 decade]. 측정 창 상한은 log τ 0.2 (τ = 1/2πf) 또는 1.0 (τ = 1/f) 이다 [카드 산술].

**⑬ Table S6 시상수 ↔ DRT 배정**: CEI 의 R·C 는 log τ = −1.70 (A+B) · −4.22 / −4.33 (B 셀) 이다 [카드 산술]. 어느 것도 DRT 'τ2' (−1 to 0) 에 없다 (조건 차이 있음 · §10-9).

**⑭ "approximately 12 times" (p.6)**: Fig. 3d 판독 비는 ≈ 14–15 (294 / 20–21) 다. Table S6 (CEI + CT) 비는 9.2 (vs B+B) · 11.4 (vs B+A) [카드 산술]. 어느 값을 썼는지에 따라 9–15 로 흔들린다.

**⑮ Fig. 3e 끝점**: 본문은 "up to 4.5 V" (p.5) 인데, Fig. 3e 곡선 마지막 점은 ≈ 4.48 V 다 [판독].

**⑯ Fig. S2 세부**:
- '45°' 시작점이 Re 7.807 (1 번째 행) 과 −Im 0.501 (3 번째 행 · Re 8.078) 을 짝지었다.
- 3 번째 행 좌표 (8.078, 0.501) 로 다시 계산하면 교점 26.927 Ω · R_per 57.36 Ω → 차이 +0.08 Ω (0.14 %) [카드 산술].
- 그림 속 교점 표지는 Re ≈ 23–25 Ω 이고, 표 값은 26.901 Ω 이다 [판독 ±1.5] (캡션 = 모식).

**⑰ 1C 장기 사이클**: Fig. 7f,g 범례에만 있고 Methods (p.2 §2.3) 에 조건이 없다.

### 남은 [미확인] (중요도 순)
1. 양극 두께 · 질량 · 공극률
2. 부피 % 와 밀도
3. Fig. 2a · Table S2 의 CAM / catholyte 조합
4. R_interface 추출법
5. 등가 회로 도형 · DRT 설정
6. CAM B 조성 · 코팅 · CAM 입경
7. σ 측정 온도 · 압력
8. LiIn 조성 · 전압 환산
9. 저장 · 사이클의 셀 수

---

## 15. 기법 용어 미니사전

- **R_per (percolation resistance)**: 이 논문이 정의한 지표. pristine EIS 에서 R_per = 3 × (두 외삽선 교점의 Re − 고주파 절편) 이다. 복합체 내 이온 경로 · 고체 접촉 · 연결성을 한 덩어리로 담는다 (p.3).
- **TLM (transmission line model)**: 다공 전극을 이온 저항 · 계면 용량이 분포된 전송선으로 본 모형. 차단 조건에서 저주파 극한의 실수부가 R_ion/3 이 된다 (Eq. (2)). 원전은 [34–36].
- **'Slope with 45° / 90°' 선**: TLM 의 중주파 45° 영역과 저주파 용량성 수직선을 흉내 낸 두 외삽선. 이 논문의 예시에서 실제 기울기는 50.7° · 69.5° 다 [카드 산술].
- **in situ EIS (전압 계단)**: 충전 중 0.02 V 마다 멈추지 않고 곧바로 잰 EIS.
- **V–R plot**: 계단마다의 R_interface 를 전압에 대해 그린 그림. R_interface 를 뽑는 방법은 원문에 없다.
- **DRT (distribution of relaxation times)**: 임피던스를 시상수 τ 분포 γ(τ) 로 바꾸는 역변환. 측정 주파수 창 밖의 τ 는 정규화 외삽에 의존한다.
- **R_interface**: 이 논문이 V–R plot 에서 쓰는 '계면 저항' (Ω). 단계별 Nyquist 에서 어떻게 뽑았는지는 원문에 없다. R_per 와 다른 양이다.
- **CEI (cathode electrolyte interphase)**: 양극 활물질과 고체전해질 사이에 생기는 분해 · 반응 생성층. Table S6 에서는 R_CEI ∥ C_CEI 한 쌍으로 맞췄다.
- **R_CT (charge-transfer resistance)**: 활물질–전해질 계면에서 Li⁺ 가 드나드는 전하이동 저항. Table S6 에서는 R_CT ∥ C_CT 쌍으로 맞췄다.
- **R_s / R_SSE**: 고주파 실축 절편이다. 분리막 · 복합체 SE 의 벌크 · 입계 저항과 배선이 섞인 값이다. Fig. 3f 막대에서는 'R_s', Table S6 에서는 'SSE' 로 적혔다.
- **χ² (맞춤 지표)**: 등가 회로 맞춤의 잔차 제곱합 계열 지표다. Table S6 은 ×10⁻⁵ 단위로 0.4 · 27 · 35 를 준다. 정의식 (가중 방식) 은 원문에 없다.
- **CPE (constant phase element)**: 비이상 용량을 나타내는 회로 소자. 이 논문이 CPE 를 썼는지는 원문에 없다 (Table S6 은 C 값만 준다).
- **catholyte**: 양극 복합체 안에 섞은 LPSCl 분말을 이 논문은 이렇게 부른다 ("refers to the LPSCl powder incorporated into the cathode composite", p.2). 분리막 SE 와 구분한다.
- **CAM (cathode active material)**: 양극 활물질. 이 논문의 CAM A = NCM811 (POSCO Future M), CAM B = LGES 비공개 NCM 이다.
- **wt% CAM**: 복합체 전체 질량 중 CAM 비율. VGCF 3 wt% 는 고정이므로 catholyte = 97 − x wt% 다 (Table S1). 부피 % 가 아니다.
- **D50**: 입도 분포의 중앙값 (누적 50 % 입경). Table S4 의 입자 크기는 이 값이다.
- **VGCF (vapor-grown carbon fiber)**: 기상 성장 탄소 섬유 도전재. 치수 · 제조사는 원문에 없다.
- **LZC (Li2ZrCl6)**: 할라이드 고체전해질. 이 논문에서는 볼밀로 합성했고 σ 는 ≈ 0.3 mS cm⁻¹ 이다 (p.3 · p.4).
- **LiIn 반쪽 셀**: 상대극을 Li–In 합금으로 둔 셀. 원문 전압은 모두 "vs. Li/Li⁺" 로 보고되며, LiIn 기준에서 어떻게 환산했는지는 원문에 없다.
- **GITT (galvanostatic intermittent titration technique)**: 짧은 정전류 펄스와 휴지를 번갈아 걸어 준평형 OCV–SOC 곡선을 얻는 방법. 이 논문 조건은 20 mA g⁻¹ · 5 min · 30 min 휴지다.
- **dQ/dV**: 용량을 전압으로 미분한 곡선. 봉우리가 상전이 · 반응 평탄 전압에 대응하고, 분극이 커지면 봉우리가 작아지고 밀린다.
- **ICE (initial coulombic efficiency)**: 첫 방전 용량 ÷ 첫 충전 용량.
- **SOC100 (이 논문의 정의)**: "the charged state after reaching the upper cut-off voltage in the storage protocol" (p.7). Table S7 · S10 은 이를 "Cut-off: 4.25 V / Equilibrium voltage" 로 적는다.
- **retention · recovery (저장 시험)**: recovery 는 저장 뒤 방전 용량을 형성 뒤 방전 용량과 비교한 값이다 (p.7). retention · Coulombic efficiency 열의 정확한 정의는 원문에 없다.
- **H2–H3 상전이**: 고 Ni 층상 산화물의 고 SOC 상전이. 원문은 "around 4.1–4.2 V vs. Li/Li⁺" 로만 적는다 (p.7).
- **XPS S 2p · P 2p 이중선**: 스핀–궤도 분리로 봉우리가 2p3/2 · 2p1/2 두 개로 나온다. 이 논문의 맞춤 성분은 PS4³⁻ (모체) · S⁰ (원소 황 · 산화 분해 산물) · P2S5 (산화 산물로 배정) 다.
- **겉보기 Ea (이 digest 의 산술)**: 1/R_per 를 1/T 에 대해 최소제곱으로 맞춘 기울기다. 벌크 이온 이동 · 접촉 · 기하 · 상대극 성분이 다 섞인 유효값이며, 원문이 계산한 값이 아니다.
- **상자 그림 (box plot)**: 상자 = 사분위 범위 · 가운데 선 = 중앙값 · ■ = 평균 · 수염 = 범위 · ◆ = 이상점. Fig. 2a 는 셀 5 개를 이렇게 그렸고, Fig. 2f 의 셀 수는 원문에 없다.

---

## 16. 인용 카드에 돌려줄 답 (남의 카드는 고치지 않았다 · 메인이 반영)

- **확인 못 함** — API 한 번 호출로는 litdb 의 다른 digest · INDEX 를 볼 수 없다. 이 편을 인용한 카드가 있는지, 이 편이 인용한 문헌의 카드가 litdb 에 있는지는 메인 세션이 대조한다.
- 메인 세션이 litdb 에 카드가 있는지 찾아볼 이 편의 참고문헌 (원문 표기 그대로 · p.12 쪽 그림으로 대조함):
  - [25] Minnmann et al., *J. Electrochem. Soc.* 168 (2021) 040537 — 복합 양극 수송 병목 정량 (이 편이 '정량 방법이 아직 없다' 는 근거로 인용)
  - [33] Shi et al., *Adv. Energy Mater.* 10 (2020) 1902881 — 입자 크기 최적화로 고 활물질 적재
  - [38] Kissel et al., *Adv. Energy Mater.* 15 (2025) 2405405 — 혼합 품질 → 활물질 이용률 (이 편이 'temperature-assisted transport' 근거로 인용)
  - [27] Strauss et al., *ACS Energy Lett.* 3 (2018) 992–996 — CAM 입자 크기와 용량
  - [23] Koerver et al., *Chem. Mater.* 29 (2017) 5574–5582 — NCM | 티오인산염 계면 상 형성 · 용량 감소
  - [28] Zhou et al., *ACS Energy Lett.* 10 (2025) 966–974 — DRT τ 배정 근거 중 하나
  - [34] · [35] Ogihara et al. · [36] Siroma et al. — R_per 의 TLM 원전 (방법 원전)
- 위 카드가 있으면 그쪽에 돌려줄 한 줄 (제안):
  - Minnmann 2021 · Shi 2020 카드 → "Chang 2026 (CEJ 547, 180265) 은 pristine 반쪽 셀 EIS 외삽 (R_per · Ω · 두께 미보고) 으로 LPSCl/NCM 60–90 wt% CAM 의 수송 저항 지도를 냈다 — 퍼콜레이션 문턱 수치는 없다."
  - Ogihara · Siroma 카드 → "TLM 저주파 극한 R_ion/3 을 고체 양극 복합체 반쪽 셀에 옮겨 쓴 사례: Chang 2026 (Eq. (2) · Fig. S2 스프레드시트 자동 추출 · 선을 양끝 두 점으로 정함)."

<!-- 끝 보고
slug: chang2026_li_percolation_interfacial_resistance_cathode_diagnostic
크롭 31 장 (그림 21 + 표 10)
  · 본 것 6 — 첨부: Fig. 1 · 2 · 3 · 4 · 5 · S2
  · 안 본 것 25
    - Fig. 6 · 7 · 8 은 본문 쪽 그림으로 봄 (크롭 아님)
    - Table S1–S10 은 SI 글 층으로 읽음
    - Fig. S1 · S3–S13 12 장은 전혀 못 봄 (SI 는 글 층만 받음)
핵심 값:
  ① R_per (Table S2 · n = 5 · Ω)
    - 30 °C: 60 wt% 28.2 → 85 wt% 162.7 → 90 wt% 418.4
    - 85 wt%: 162.7 / 90.0 / 52.2 / 31.8 (30 / 45 / 60 / 70 °C)
    - 60→90 wt% 증가 10.5–14.8 배 · 30→70 °C 감소 5.1–7.5 배 · 1/R_per 겉보기 Ea 0.36–0.45 eV [카드 산술]
  ② 4.5 V 충전 뒤 (45 °C · Table S6)
    - R_CEI: CAM A 69.1 Ω vs CAM B 1.0 Ω
    - R_CT: 75.3 vs 11.7–14.7 Ω
  ③ LPSCl 계 σ 1.7–2.1 mS cm⁻¹ (coarse 8.5 µm 1.7) · LZC ≈ 0.3
  ④ 퍼콜레이션 문턱 수치는 원문에 없음
    - d ln R_per/dw 가 80–85 wt% 위에서 약 2 배 [카드 산술]
원문 내부 불일치 (§14 에 산술과 함께 17 건). 굵은 것:
  · Table S7 Ref OCV 4.18 ↔ Fig. 5a 4.10 V
  · '85 wt% · 60 °C' R_per 가 52.2 / 57.281 / 61.1 / ≈ 48 Ω 넷
  · Fig. 2f pristine 70 °C ≈ 18 ↔ Table S2 31.8 ± 2.0 Ω
  · Fig. 2f 본문 서술 (70 °C 1 주에 60 °C 초과) ↔ 그림 (2 주에만 초과)
  · Fig. 3f B 막대 라벨이 Table S6 과 바뀐 꼴
  · CAM A 4.5 V 저장 저항: Fig. 3d ≈ 294 ↔ Table S6 CEI + CT 144.4 Ω
  · Table S3 를 '전기화학 성능' 근거로 인용 (실제는 R_per 만)
  · OCV '얕은 기울기' 논증 ↔ 원문 GITT (고 SOC 가 가장 가파름)
  · DRT 'τ2 (log τ −1 to 0)' ↔ 쪽 그림 주 봉우리 log τ ≈ +0.5–1 (측정 창 100 mHz 경계)
남은 [미확인]:
  ① 양극 두께 · 질량 · 부피 % (밀도) — R_per 를 σ_eff 로 못 바꿈
  ② Fig. 2a · Table S2 의 CAM / catholyte 조합
  ③ V–R plot 의 R_interface 추출법 · 등가 회로 도형 · DRT 설정
  (그 밖: CAM B 조성 · CAM 입경 · σ 측정 온도 · LiIn 조성 · 셀 수)
못 한 것:
  · SI 그림 12 장 (S1 · S3–S13) 을 보지 못함 → SEM/EDS 연결성 · S8 의 S⁰ 출현 전압 · S10 GITT 곡선 · S11–S13 DRT/V–R 판독 없음
  · Fig. 6 · 7 · 8 은 쪽 그림 해상도로만 판독 (특히 Fig. 7e 80 °C 선 그림 ≈ 72 % · Fig. 8 봉우리 위치 → 크롭 재확인 권장)
  · 다른 digest · INDEX · talks 대기열 대조 · DOI Crossref 조회 못 함
    (DOI 10.1016/j.cej.2026.180265 는 본문 p.1 인쇄로 확인 — [F] 의 'DOI [미확인]' 은 이 값으로 채움)
  · 공유 파일 · git 은 하지 않음
INDEX 행 제안:
  | chang2026_li_percolation_interfacial_resistance_cathode_diagnostic | Chang … Jang (서강대 + LGES) · *Chem. Eng. J.* 547 (2026) 180265 · exp · LPSCl/NCM 양극 복합체 퍼콜레이션 저항 R_per (pristine EIS TLM 외삽 · 60–90 wt% CAM × 30–70 °C · n = 5) + 충전 중 V–R · DRT · XPS (CAM A ≫ B) · 60/70 °C 충전 저장 · 설계점 ~85 wt% · 60 °C | ✅ |
comparison_vs_ours 에 넣을 점:
  · 물성 4축 표에는 넣지 않는다 — 값이 모두 셀 수준 Ω 이고 두께가 없다. 🔧 방법 원전 블록 권장:
    "R_per = 3 × (외삽 교점 Re − 고주파 절편) · Table S2 20 점 = σ_ion 모델 상대 검증 세트"
  · A (이온) 메모:
    - 1/R_per 겉보기 Ea 0.36–0.45 eV [카드 산술] 은 복합체 유효값이다
    - 우리 MLIP-MD Ea (comp1 0.253 eV) 와 직접 비교 금지
  · B① (산화) 메모:
    - 계면 저항 증가 onset ~4.15–4.3 V 는 전극 저항 축이다
    - 우리 층① 분해 onset 2.256 V 와 다른 양이다
    - XPS S⁰ 생성은 우리 onset 산물 (원소 S) 과 방향만 같다
    - P2S5 를 우리 2 단계 P₂S₇ 와 일치로 쓰지 않는다
-->
