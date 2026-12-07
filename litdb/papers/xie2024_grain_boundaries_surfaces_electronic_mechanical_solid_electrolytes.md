<!-- digest 표준 양식 (paper-level STANDALONE) — digest 2026-12-06 · Claude API (litdb-curator 절차) · 한 번 호출로 썼다. 공유 파일 (INDEX · comparison · properties · talk · git) 은 메인 세션이 맡는다.
     크롭 20 장 = 그림 16 장 (본문 Fig. 1–5 · SI Fig. S1–S11) + 표 4 장 (SI Table S1–S4). 모두 실행기 도구 (tools/litdb/extract_figures.py) 로 잘랐고 손 크롭은 없다. 번호 공백도 없다 (Fig. 1–5 · Fig. S1–S11 · Table S1–S4 가 모두 이어진다).
     첨부로 직접 본 그림 16 장: fig_1 · fig_2 · fig_3 · fig_4 · fig_5 · fig_S1 · fig_S2 · fig_S3 · fig_S4 · fig_S5 · fig_S6 · fig_S7 · fig_S8 · fig_S9 · fig_S10 · fig_S11.
     보지 않은 크롭 4 장: tab_S1 · tab_S2 · tab_S3 · tab_S4. 표라서 SI PDF 글 층 (SI PDF p.3 · p.9 · p.10–11 · p.17) 으로 읽었고, document 블록의 쪽 그림과 숫자를 대조했다 ('쪽 그림으로 봄 (크롭 아님)').
     Table S3 는 SI PDF p.10–11 두 쪽에 걸쳐 있다. 크롭 tab_S3 (p.10) 이 p.11 쪽 (β-Li₃PS₄ 이하) 까지 담았는지는 [미확인] 이다. 값은 글 층에서 읽었다.
       → ⚠ 메인 세션 12-06: 도구 크롭 tab_S3 은 SI PDF p.10 (LLZO · NZSP · γ-Li₃PO₄ · Li₂O · Li₂S) 만 담았다 — Li₆PS₅Cl 11 행이 있는 p.11 이 빠져 있었다 → 다음 쪽을 이어 붙여 다시 잘랐다 (회색 점선 = 쪽 이음 · 영역 = figures.json parts · 긴 변 3000 px 상한이라 179 dpi). 카드 값은 SI 글 층에서 가져와 영향 없음. 나머지 크롭 19 장은 도구 그대로 (메인 세션이 20 장을 다 열어 봄 · 잘림 · 이웃 섞임 없음).
     쪽 표기: 본문 PDF p.n = 인쇄 '2304230 (n of 12)' 로 번호가 같다. SI PDF p.1 은 Wiley 표지이고, SI PDF p.n = SI 인쇄 쪽 n−1 이다. 이 digest 에서 'SI p.' 는 인쇄 쪽 번호이고, 크롭 목록의 p 는 PDF 쪽 번호다.
     우리 값 ([D] 기준선) 은 계 사이 상대 비교에만 쓴다. [F] 요청문_03 트랙 B 입력 범위 (0.37–0.47 · 6.15 J m⁻²) 는 [F] 에 적힌 그대로만 옮긴다. -->

# Effects of Grain Boundaries and Surfaces on Electronic and Mechanical Properties of Solid Electrolytes — Xie et al. (*Adv. Energy Mater.* **2024**, 14, 2304230)

> slug `xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes` · DOI `10.1002/aenm.202304230` · type `DFT (VASP 6.3.0 · GGA-PBE · 표면 슬랩 + 쌍정 입계 '590 모형') + 문헌 탄성값을 넣은 K_Ic 산수 · 실험 0` · PDF `litdb/inbox/dem_api_20261206/10. Effects of Grain Boundaries and Surfaces on Electronic and Mechanical Properties of Solid Electrolytes.pdf` (본문 12 pp = 2304230 (1–12 of 12)) + `litdb/inbox/dem_api_20261206/10. Sup) Effects of Grain Boundaries and Surfaces on Electronic and Mechanical Properties of Solid Electrolytes.pdf` (SI PDF 19 pp = 표지 1 + 인쇄 18 · §S1–S11 · `Fig. S1`–`S11` · `Table S1`–`S4`) · digested `2026-12-06` · status ✅ · 태그 **[외부]**
> ⚠ 같은 논문 카드가 하나 더 있다 — `xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes` (12-07 · 공개 저장소 원자료 대조 · DEM 부류 표지 · comparison_vs_ours_DEM §I-38) = W_ad · DEM 쪽 정본 (사용자 12-07).
> elements: Li, Na, O, S, P, Cl, Y, La, Zr, Si
> methods: DFT, DOS, PDOS  (목록 밖: Ewald 에너지로 Σ-면 (병진) 사전 탐색 · Wulff 작도 · 진공 준위 띠 정렬 · IPR · HSE06 bulk 띠 간격 · 위상도 꼭짓점 화학 퍼텐셜 · 선형 탄성 파괴 K_Ic 산수 — elastic 계산은 하지 않았다 (E · ν 는 문헌값))
> 작성: Claude API (모델 [가림] · 추론 xhigh) · 2026-12-06 · 메인 세션 대조 2026-12-06 (반입 조수가 원문 PDF · SI 와 [인쇄] 값 약 400 개 (표 셀 약 270 · 그림 글자 40 · 본문 · SI 글 수치 약 100) + 인용문 42 개를 대조 · [인쇄] 값 다름 0 · 카드 산술 표본 다시 셈 = 같음 · 고친 곳 = 카드 산술 셈 1 (§10 ①) · 범위 문장 2 (§0 ①) · 쪽 그림으로 푼 [미확인] 3 (§4b · §4g · §5.2/§14 ②) · 해석 보탬 1 (§14 ⑤) · 상세 = 배치 README)

> **저자**: Weihang Xie (1) · Zeyu Deng (1) · Zhengyu Liu (1) · Theodosios Famprikis (2) · Keith T. Butler (3) · Pieremanuele Canepa\* (1, 4). 소속: 1 = Department of Materials Science and Engineering, National University of Singapore (9 Engineering Drive 1, Singapore 117575) · 2 = Faculty of Applied Sciences, Delft University of Technology · 3 = Department of Chemistry, University College London · 4 = Department of Electrical and Computer Engineering, University of Houston [인쇄 p.1]. 교신 저자 = P. Canepa. 본문 전자우편은 pcanepa@nus.edu.sg [인쇄 p.1], SI 는 pcanepa@uh.edu [인쇄 SI p.1] 로 서로 다르다. 이해충돌 없음 [인쇄 p.10].
> 접수 2023-12-08 · 수정 2024-01-01 · 온라인 2024-01-17 [인쇄 p.10] · 14 권 17 호 (쪽 옆 다운로드 줄 '16146840, 2024, 17') · OA CC BY-NC-ND [인쇄 p.1]. 자금: NRF Fellowship NRFF12-2020-0012 · Z.D. = Lee Kuan Yew Postdoctoral Fellowship 22-5930-A0001 · Fugaku (HPCI hp230188) · NSCC Singapore · NUS IT [인쇄 p.10].
> **자료**: "openly available in project_grainboundary at https://github.com/caneparesearch/project_grainboundary, reference number 1" [인쇄 p.10]. 저장소에 무엇이 들어 있는지 (구조 · 스크립트) 는 원문에 적혀 있지 않고, 이 실행은 저장소를 열 수 없다 → **[미확인]**.
> Jeff Sakamoto 는 저자가 아니다. 본문 참고문헌 [8] · [12] · [14] · [36] · [40] · [41] · [85] · [110] · [111] · [112] 와 SI 참고문헌 [22] · [23] · [24] 에만 나온다.
> 🎤 관련 발표: [미확인] — 이 실행은 `litdb/talks/*` 의 인입 대기열을 볼 수 없다 (메인 세션이 grep 한다).
>   → 메인 세션 12-06: 정본 `litdb/talks/` (발표 카드 7 편 + `_transcripts/`) 에 이 편 (Xie · Canepa · DOI) 언급 0 건 (입계 일반 언급 1 = `lee2026_skku_mlip_materials_design` · 이 편 아님).
> **이번 읽기의 계기** ([F]): 1 저자가 12-06 밤에 W_ad 요청문_03 을 썼고, 그 요청문이 원자 입계 비교 기준으로 이 편의 `Fig. 5` 를 지목했다. 그래서 §0 과 §16 이 그 요청문에 답한다.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| ① 다룬 조성 (Li₆PS₅Cl 인지) · 입계 종류 (Σ · 회전축 · 입계면) · 셀 · 범함수 (vdW 여부) | **Li₆PS₅Cl 이 포함된다.** ICSD 259200 · F-43m · "disordered" · Miller 지수 10 개 · 표면/입계 31 개. 전체 11 계 (Na₃PS₄ 는 β · α 두 상이라 표는 12 행).<br>**입계 종류**: 쌍정 (twinning) 하나뿐이다. 한 Miller 슬랩 (아래 결정) 에 그 거울상 (위 결정) 을 붙이고 위 결정을 180° 돌린다. 입계 법선은 회전축과 평행하다 ("pure *twist* GBs, or *twinnings*"). 회전축 [uvw] 는 Miller 지수 ≤3 까지 (LLZO · NaSICON · Li₃YCl₆ 은 ≤2). 강체 병진 (τx, τy) 은 40×40 격자에서 Ewald 에너지로 찾고, 그 최소 구조만 DFT 로 완화한다.<br>**이 논문이 만든 입계 모형의 CSL Σ 값은 원문 어디에도 없다.** 원문의 Σ 표기는 인용 문헌 예 (Σ3(111) Li₃ClO 0.34 · Σ2(110) Li₀.₁₆La₀.₆₂TiO₃ 0.30 J m⁻² [인쇄 p.3 · 74, 75] · LLZO Σ5 의 E −50 % [인쇄 p.8 · 109]) 와 'Σ-surface' 뿐이다. 'Σ-surface' 는 병진 에너지면 (γ-surface) 을 부르는 이름이지 CSL Σ 가 아니다. (메인 세션 12-06 고침: 옛 문장 'CSL Σ 값은 원문 어디에도 없다' 는 문헌 예까지 지워 너무 넓었다.)<br>Li₆PS₅Cl 표에 실린 입계 11 행 = (021̄) · (130) · (230) · (320) · (111̄) ×2 · (130) · (201̄) · (110) · (111) · (010).<br>**셀**: Table S3 조성으로 세면 아지로다이트 모형은 92–554 원자다. 슬랩 진공 ≥15 Å · 슬랩 격자는 bulk 값 고정 · 입계 모형은 z 만 완화.<br>**범함수**: GGA (참고 [131] = PBE) · VASP 6.3.0 · PAW · 520 eV. **vdW 보정은 언급이 없다** (SI `Table S4` 의 'vdW-DF' 는 Li₃YCl₆ 탄성 인용값 [26] 의 범함수 표기일 뿐). HSE06 은 bulk 띠 간격 (`Fig. 3` 아래 글자) 과 LLZO (001) Zr 끝 표면 1 개 (p.5) 에만 썼다 (메인 세션 12-06 고침: 옛 문장 'bulk 띠 간격만 HSE06' 은 §4e 와 어긋났다). | [인쇄] `Table S1` (SI p.2) · p.2–3 · SI §S2 (SI p.3) · SI §S3 (SI p.4) · p.10<br>원자 수 = [카드 산술] (Table S3 조성 합)<br>Σ 값 · vdW = [미확인] |
| ② 입계 · 표면의 기계 물성 (탄성 계수 · 분리 일 W_sep · 입계 에너지 γ_GB · 강도) — 요청문_03 트랙 B (화학량론 벽개 0.37–0.47 J/m² · kim2024 γ_GB 6 종 · song2025 펠릿 G_c 6.15 J/m²) 와 대조 | **Li₆PS₅Cl**:<br>· 벽개 에너지 W_f = 2γ_min (화학량론) = **0.43 J m⁻²** (γ(111) = 0.22 의 두 배)<br>· 입계 분리 일 W_ad (원문 이름 'work of adhesion' = 우리 W_sep 에 해당) = **0.11–1.02 J m⁻²** (11 행), 최소 **0.11** (화학량론 (111))<br>· 입계 과잉 에너지 σ (= γ_GB) = **0.09–0.54 J m⁻²** (화학량론만 0.18–0.40)<br>· 표면 γ = 0.22–0.66 J m⁻²<br>· K_Ic 추정 = 입계 **0.038** / bulk **0.105 MPa√m**<br>**탄성 계수는 계산하지 않았다.** E = 22.1 GPa · ν = 0.37 (PBEsol · SI 참고 [20] = Deng 2016) 를 가져다 썼고, 입계 E 는 '50 % 감소' 를 가정했다. 그 근거는 LLZO Σ5 한 편 (Yu & Siegel [109]) 뿐이다. **강도 (견인력 · 이상 강도) 는 계산하지 않았다.** 파괴 응력 식만 적고 결함 크기 a 를 주지 않았다.<br>**트랙 B 대조**:<br>· W_f 0.43 은 0.37–0.47 범위 안이다.<br>· 화학량론 다른 면의 2γ (0.68 · 0.74) 는 범위 위다.<br>· song2025 6.15 / 0.43 = **14.3 배**, / W_ad^min 0.11 = **56 배**.<br>· kim2024 γ_GB 6 종 값은 이 실행에 오지 않았다 → 메인 세션이 이 편 σ (0.09–0.54) 와 대조한다. | [인쇄] `Table S3` (SI p.9–10) · `Table S4` (SI p.16) · `Fig. 5` (p.8) · p.8 본문<br>배율 = [카드 산술] 6.15/0.43 · 6.15/0.11<br>입계 E = 원문 가정 [인쇄 p.8]<br>강도 = 원문에 없음 |
| ③ 입계 · 표면의 전자 물성 (띠 간격 · 결함 준위) | **Li₆PS₅Cl**:<br>· bulk HSE06 띠 간격 **3.3 eV**<br>· PBE 기준 띠 간격 변화: 표면 최대 ≈ −1.85 eV · 입계 최대 ≈ −0.85 eV<br>· "lie between LiCl and Li₃PS₄"<br>· 표면 6 개의 CBM (진공 기준) ≈ −2.75 … −3.7 eV → Li 페르미 띠 (−2.7 … −3.2 eV) 와 겹치거나 그 아래 → "likely to be reduced by metallic Li"<br>· **결함 준위 위치 · IPR · DOS 는 LLZO 만 실렸다** (`Fig. S8`–`S10`). 아지로다이트의 결함 준위는 원문에 없다.<br>· `Fig. S11` (띠 간격 변화 대 과잉 에너지) 에도 Li₆PS₅Cl · Li₃YCl₆ 은 없다.<br>· 아지로다이트의 PBE bulk 띠 간격 숫자는 원문에 없다. | [인쇄] `Fig. 3` 아래 글자 · p.5–6<br>[판독] `Fig. 3` · `Fig. 4`<br>PBE bulk 간격 = [미확인] |
| ④ `Fig. 5` 를 그대로 옮기고 단위 · 기준 면적을 밝힌다 | §3b 의 표에 11 계 × (입계 / bulk) 를 그대로 옮겼다. **단위 MPa·√m.**<br>K_Ic = √(E·G_c/(1−ν²)) (식 2).<br>· 입계 막대 (진한 색) = G_c ← W_ad^min, E ← E/2<br>· bulk 막대 (옅은 색) = G_c ← W_f, E ← E<br>**G_c 의 면적 기준 = 균열면 단위 면적** (W_ad 는 입계면 1 m² 를 두 표면으로 가르는 일, W_f 는 bulk 1 m² 를 두 표면으로 가르는 일 = 2γ).<br>**우리가 다시 계산해 보면 Li₂S · Na₂S 의 입계 값만 E 를 반으로 줄이지 않은 값과 맞는다** (§14 불일치 ①). | [인쇄] 그림 안 숫자 · `Table S4` · 식 2 (p.7) · 식 4 · 7 (p.9–10)<br>재계산 = [카드 산술] |
| ⑤ 공개 저장소에 무엇이 있다고 적었는지 | 적힌 것은 "data that support the findings ... openly available in project_grainboundary" 한 줄과, `Fig. 1` 자료가 SI §S6 (= `Table S3`) 에 표로 있다는 말뿐이다. 구조 파일 · 스크립트 · 입력 파일이 있다는 말은 **없다**. | [인쇄] p.10 · `Fig. 1` 캡션 (p.4)<br>저장소 내용 = [미확인] |
| ⑥ 우리 DEM 결합 법칙 (K_n · T_n,max · G_Ic) 으로 옮길 때의 한계 (원자 입계 → µm 입자 접촉) | 원문이 주는 것은 G_Ic 에 넣을 **가역 분리 일 (0 K · 완화된 두 표면)** 뿐이다.<br>· K_n 에 쓸 입계 강성은 없다 (문헌 E 와 '50 %' 가정만 있다).<br>· T_n,max 에 쓸 견인력-분리 곡선 · 이상 강도는 없다.<br>· 입계는 결맞는 쌍정 하나뿐이다. 압분체 접촉 (비정합 · 거칠기 · 비정질 목 · 기공) 과 구조가 다르다.<br>원문 자신도 "Although using the computed cleavage energy, W_f to approximate the G_c tends to underestimate measured values of the K_Ic" (p.8) 라고 적었다.<br>자세한 내용은 §7c · §12 · §14. | [인쇄] p.7–8 인용<br>한계 목록 = 카드 판단 |

---

## 1. 한 줄 요약

Li₆PS₅Cl 을 포함한 고체전해질 11 계 (산화물 · 인산염 · 황화물 · 티오인산염 · 염화물 · 이원 분해 산물) 의 **표면 슬랩과 쌍정 (180° twist) 입계 모형 '590 개'** 를 PBE 로 계산했다. 저자들은 표면 에너지 γ · 입계 과잉 에너지 σ · 입계 분리 일 W_ad = 2γ − σ · 벽개 에너지 W_f = 2γ_min · 과잉 부피 Ω · 띠 간격 변화 ΔE 를 표로 만들었다. 그 표에서 **입계 W_ad 가 bulk W_f 보다 훨씬 작을 수 있으니 입계가 균열 시작점이 된다**고 주장하고, **표면 · 입계가 띠 간격 안에 국소 상태를 만든다**고 주장한다.

Li₆PS₅Cl 은 **입계 K_Ic 추정값이 11 계 중 가장 낮다 (0.038 MPa√m)**. W_f = 0.43 J m⁻² · W_ad^min = 0.11 J m⁻² [인쇄 `Table S4`].

우리 DEM 에는 이 값들을 **"원자 규모 · 0 K · 결맞는 쌍정 · 가역 분리 일" 의 하한 기준**으로만 쓸 수 있다. 원문 자체에 산수 불일치가 여러 군데 있다. 대표가 `Fig. 5` 의 Li₂S · Na₂S 입계 값과 LLZO 입계 지수 표기다 (§14).

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| W. Xie · Z. Deng · Z. Liu · T. Famprikis · K. T. Butler · P. Canepa\* | *Adv. Energy Mater.* 2024, 14, 2304230 | 10.1002/aenm.202304230 | Li₂O · LiCl · Li₂S · Na₂S · γ-Li₃PO₄ · β-Li₃PS₄ · β/α-Na₃PS₄ · Li₃YCl₆ · **Li₆PS₅Cl** · Li₇La₃Zr₂O₁₂ · Na₃Zr₂Si₂PO₁₂ | DFT (PBE) + 문헌 탄성값으로 K_Ic 산수 |

**동기** [인쇄 p.1–2]
- Li · Na 보다 2 배 이상 단단한 세라믹이면 금속 침투를 막는다는 기준 (Monroe–Newman [9]) 이 있다. 그런데 "this criterion is not strictly applicable to polycrystalline SEs, where Li filament propagation is still observed" (p.1).
- 입계 · 표면은 기계 약점 (낮은 파괴 인성 [29, 30] · 입계 근처 국소 변형 [31] · 위상장 [32] · 아지로다이트 균열 [33]) 이면서 전자 누설의 근원 후보다. 문헌 예:
  · LLZO 입계 Li 석출 [35, 40]
  · LLZO 입계 띠 간격 ≈1 eV, bulk 의 16 % [41]
  · LLZO 의 전자 전도가 필라멘트 원인이라는 주장 [11]
- 묻힌 계면이라 실험으로 들여다보기 어렵다 → 제일원리 모형이 필요하다.

**질문 세 가지** (p.2 원문): "i) address the mechanical stability of polycrystalline SEs; ii) understand the root cause of electronic conductivity in SE materials; and iii) explain how these extended defects impact the nucleation and growth of Li(Na) filaments."

**저자가 내세우는 답** (p.2)
1. 입계를 기계적으로 가르는 에너지가 bulk 보다 상당히 낮다 → 입계 우선 균열.
2. 입계 과잉 부피는 배위 환경 차이에서 온다.
3. 입계 · 표면이 띠 간격 안에 "interfacial" 상태를 만든다 → 국소 전자 · 정공 가용성이 늘어난다 → 금속 석출을 거들 수 있다.

---

## 3. 핵심 수치 총정리 ★

### 3a. Li₆PS₅Cl — 표면 · 입계 전 행 (`Table S3` · SI p.10 · 단위 J m⁻²)

| Miller | 라벨 (원문) | 조성 (원문 'Formula') | 원자 수 [카드 산술] | 조성 분해 [카드 산술] | σ [인쇄] | γ [인쇄] | W_ad [인쇄] | W_ad / W_f [카드 산술 · W_f = 0.43] |
|---|---|---|---|---|---|---|---|---|
| (021̄) | S poor | Li₅₂P₁₀S₄₆Cl₁₀ | 118 | 10 LPSC − 4 Li₂S | 0.09 | 0.29 | 0.48 | 1.12 |
| (130) | S poor | Li₁₇₆P₃₂S₁₅₂Cl₃₂ | 392 | 32 LPSC − 8 Li₂S | 0.37 | 0.34 | 0.31 | 0.72 |
| (230) | S poor | Li₂₅₆P₄₂S₂₁₀Cl₄₆ | 554 | 42 LPSC + 4 LiCl | 0.42 | 0.42 | 0.42 | 0.98 |
| (320) | S poor | Li₂₅₆P₄₂S₂₁₀Cl₄₆ | 554 | 42 LPSC + 4 LiCl | 0.54 | 0.36 | 0.19 | 0.44 |
| (111̄) | S poor | Li₄₄P₆S₃₂Cl₁₀ | 92 | 6 LPSC + 2 Li₂S + 4 LiCl | 0.21 | 0.44 | 0.67 | 1.56 |
| (111̄) | S rich | Li₅₂P₆S₃₆Cl₁₀ | 104 | 6 LPSC + 6 Li₂S + 4 LiCl | 0.33 | 0.52 | 0.71 | 1.65 |
| (130) | S rich | Li₁₇₆P₂₄S₁₃₂Cl₃₂ | 364 | 24 LPSC + 12 Li₂S + 8 LiCl | 0.23 | 0.36 | 0.50 | 1.16 |
| (201̄) | S rich | Li₅₆P₆S₃₈Cl₁₀ | 110 | 6 LPSC + 8 Li₂S + 4 LiCl | 0.30 | 0.66 | 1.02 | 2.37 |
| (110) | True (화학량론) | Li₉₆P₁₆S₈₀Cl₁₆ | 208 | 16 LPSC | 0.18 | 0.37 | 0.56 | 1.30 |
| (111) | True | Li₁₄₄P₂₄S₁₂₀Cl₂₄ | 312 | 24 LPSC | 0.32 | **0.22** | **0.11** | **0.26** |
| (010) | True | Li₇₂P₁₂S₆₀Cl₁₂ | 156 | 12 LPSC | 0.40 | 0.34 | 0.28 | 0.65 |

- LPSC = Li₆PS₅Cl. 조성 분해는 원자 수 수지가 정확히 맞는 꼴로 내가 풀었다 [카드 산술]. 결과: **비화학량론 모형은 모두 'Li₆PS₅Cl ± Li₂S ± LiCl'** 이다. 원소 S 가 남거나 모자라는 모형은 없다. 'S rich' 로 표시된 세 모형은 모두 Li₂S 가 남는다.
- 'Formula' 가 슬랩 조성인지 입계 모형 조성인지는 표에 적혀 있지 않다 [미확인]. 화학량론 행은 정수 화학식 단위 (16 · 24 · 12 f.u.) 다.
- 식 7 확인 [카드 산술]: 11 행 모두 W_ad = 2γ − σ 가 ±0.01 안에서 맞는다. 예: (111) 2×0.22 − 0.32 = 0.12 → 표 0.11 · (201̄) 2×0.66 − 0.30 = 1.02.
- **W_f = 0.43** [인쇄 `Table S4`]. 2 × γ(111) 0.22 = 0.44 로 반올림 범위 안이다 [카드 산술].
- **W_ad^min = 0.11** [인쇄 `Table S4`] = 화학량론 (111) 행이다.
- 원문 판별자 R_pp = W_ad/W_f < 0.5 (Al₂O₃ 모사 [100], p.7) 를 넘는 입계는 **11 행 중 2 행** ((111) 0.26 · (320) 0.44) 이다 [카드 산술]. 나머지 9 행은 R_pp ≥ 0.65 이고, 그중 6 행은 **W_ad > W_f** (입계가 결정 내부 벽개보다 질기다) 이다.
- 본문의 S 환경 비교 문장: "σ of a nonstochiometric {111̄} GB in an S-rich condition is ≈0.23 J m⁻² in an S-rich environment, and ≈0.57 J m⁻² in an S-poor environment" [인쇄 p.4]. **Table S3 의 (111̄) 두 행 (S poor 0.21 · S rich 0.33) 과 맞지 않는다** (§14 불일치 ⑤).
- 탄성 입력 [인쇄 `Table S4`]: E = 22.1 GPa (PBEsol · SI 참고 [20]) · ν = 0.37 (PBEsol · [20]).
- K_Ic [인쇄 `Table S4`]: 입계 0.038 / bulk 0.105 MPa√m · `Fig. 5` 의 그림 글자 0.04 / 0.10.
- 띠 간격 [인쇄 `Fig. 3`]: bulk HSE06 3.3 eV.
- Wulff (`Fig. S4`):
  · Sulfur rich = (010) · (110) · (111̄) · (130)
  · Cl rich = (111) · (021̄) · (130)
  [인쇄 그림 범례]

### 3b. 12 계 기계 요약 — `Table S4` (SI p.16) 와 `Fig. 5` (p.8) 를 그대로 옮김

K_Ic 단위 MPa·√m · W 단위 J m⁻² · E 단위 GPa.

| 계 (`Fig. 5` 순서) | `Fig. 5` 입계 (진한 막대) [인쇄 그림 글자] | `Fig. 5` bulk (옅은 막대) [인쇄 그림 글자] | `Table S4` K_Ic 입계 / bulk [인쇄] | W_ad^min / W_f [인쇄 `Table S4`] | E · ν (방법 · SI 참고) [인쇄] | 재계산 입계 (E/2) / bulk [카드 산술 · 식 2] |
|---|---|---|---|---|---|---|
| γ-Li₃PO₄ | 0.17 | 0.32 | 0.173 / 0.321 | 0.54 / 0.93 | 103.4 (PBEsol) · 0.26 (PBEsol) · [20] | 0.173 / 0.321 ✓ |
| NZSP (Na₃Zr₂Si₂PO₁₂) | 0.20 | 0.39 | 0.202 / 0.386 | 0.79 / 1.43 | 97 (Exp.) · 0.26 (Exp.) · [24, 25] | 0.203 / 0.386 ✓ |
| LLZO | 0.23 | 0.56 | 0.231 / 0.563 | 0.61 / 1.81 | 163 (PBE) [21] · 0.26 (Exp.) [22, 23] | 0.231 / 0.563 ✓ |
| Li₂O | 0.18 | 0.41 | 0.184 / 0.414 | 0.39 / 0.99 | 169.0 (PBEsol) · 0.16 (PBEsol) · [20] | 0.184 / 0.414 ✓ |
| Li₂S | 0.13 | 0.24 | 0.127 / 0.236 | 0.19 / 0.66 | 81.6 (PBEsol) · 0.19 (PBEsol) · [20] | **0.090** / 0.236 — 입계 ✗ (E 를 줄이지 않으면 0.127) |
| Na₂S | 0.09 | 0.15 | 0.090 / 0.155 | 0.17 / 0.49 | 46.2 (PBEsol) · 0.25 (PBEsol) · [20] | **0.065** / 0.155 — 입계 ✗ (E 를 줄이지 않으면 0.090–0.092) |
| Na₃PS₄ (그림은 β 값) | 0.06 | 0.11 | β 0.059 / 0.113 · α 0.057 / 0.121 | β 0.20 / 0.37 · α 0.18 / 0.40 | β 32.6 · 0.25 · α 33.6 · 0.28 (PBEsol · [20]) | β 0.059 / 0.113 ✓ · α 0.057 / 0.121 ✓ |
| β-Li₃PS₄ | 0.05 | 0.11 | 0.047 / 0.114 | 0.14 / 0.40 | 29.5 (PBEsol) · 0.29 (PBEsol) · [20] | 0.047 / 0.114 ✓ |
| **Li₆PS₅Cl** | **0.04** | **0.10** | **0.038 / 0.105** | **0.11 / 0.43** | **22.1 (PBEsol) · 0.37 (PBEsol) · [20]** | **0.038 / 0.105 ✓** |
| Li₃YCl₆ | 0.05 | 0.08 | 0.047 / 0.079 | 0.10 / 0.14 | 41.9 (vdW-DF) · 0.26 (vdW-DF) · [26] | 0.047 / 0.079 ✓ |
| LiCl | 0.08 | 0.10 | 0.080 / 0.095 | **0.24 / 0.17** (W_ad > W_f) | 49.9 (PBE) · 0.24 (PBE) · [27] | 0.080 / 0.095 ✓ |

- 기준 정의 [인쇄 p.8 · SI §S11]:
  · 진한 막대 = "estimated lower limit of fracture toughness using the weakest GB model ... G_c ... estimated by the minimum value of work of adhesion, W_ad while assuming a 50 % reduction of the SE Young's modulus"
  · 옅은 막대 = "estimated upper limits of the fracture toughness of the bulk SEs, where G_c is estimated by the cleavage energy, W_f"
- 재계산 식 [카드 산술]: K = √(E·G_c/(1−ν²)), 단위 Pa·√m → 10⁶ 으로 나눠 MPa·√m. 예 (Li₆PS₅Cl 입계): √(11.05×10⁹ × 0.11 / (1−0.37²)) = √(1.2155×10⁹/0.8631) = √(1.408×10⁹) = 3.75×10⁴ Pa√m = **0.0375**. (1−ν²) 인자를 넣어야 표값과 맞는다. 원문은 "In most derivations of Equation (2), √(1−ν²) is omitted" (p.7) 라고 했지만 실제 계산에는 넣었다.
- bulk / 입계 비 [카드 산술 · 표값]:
  · LLZO 2.44 · Li₆PS₅Cl 2.76 · β-Li₃PS₄ 2.43 · Li₂O 2.25 · α-Na₃PS₄ 2.12
  · β-Na₃PS₄ 1.92 · NZSP 1.91 · Li₃PO₄ 1.86 · Li₂S 1.86 · Na₂S 1.72 · Li₃YCl₆ 1.68 · LiCl 1.19
  · 본문 문장: "In general, the fracture toughness of bulks is approximately twice that of GBs" (p.8).
  · 이 비 = √(W_f/(0.5·W_ad^min)) 이므로 **√2 ≈ 1.41 배는 'E 50 % 감소' 가정에서 그대로 나온다** (§10).
- 원문 판별자 R_pp = W_ad^min/W_f [카드 산술 · 표값] — 원문은 이 비를 계마다 계산해 싣지 않았다:
  · Li₆PS₅Cl 0.26 · Li₂S 0.29 · LLZO 0.34 · Na₂S 0.35 · β-Li₃PS₄ 0.35 · Li₂O 0.39 · α-Na₃PS₄ 0.45
  · β-Na₃PS₄ 0.54 · NZSP 0.55 · γ-Li₃PO₄ 0.58 · Li₃YCl₆ 0.71 · LiCl 1.41

### 3c. 전자 구조 수치 (`Fig. 3` · `Fig. 4` · `Fig. S8`–`S11`)

**bulk HSE06 띠 간격** [인쇄 `Fig. 3` 아래 글자]: LLZO 5.8 · Li₃PO₄ 7.7 · Li₂O 6.6 · Li₂S 4.3 · Li₃PS₄ 4.0 · **Li₆PS₅Cl 3.3** · LiCl 7.2 · Li₃YCl₆ 6.4 · Na₂S 3.5 · Na₃PS₄ 3.4 · NZSP 6.4 eV. ΔE 는 이 값이 아니라 **PBE bulk 띠 간격 대비**로 계산했다 [인쇄 `Fig. 3` 캡션]. PBE bulk 값 자체는 원문에 없다 [미확인].

**띠 간격 변화 ΔE = E_gap(GB/surface) − E_gap(bulk) (PBE)** — 바이올린의 아래 끝을 읽었다 [판독 `Fig. 3` · y 축 눈금 0 · −2 · −4 사이 보간 · ±0.1 eV]:

| 계 | 표면 (파랑) 범위 | 입계 (주황) 범위 | 본문 인쇄값 |
|---|---|---|---|
| LLZO | −1.0 … −3.65 | −0.1 … −1.3 | 입계 "as high as 1.3 eV" · (001) Zr 끝 표면 "≈3.7 eV" (p.5) |
| Li₃PO₄ | −0.9 … −2.95 | 0 … −1.15 | 표면 "≈3.0 eV" (p.5) |
| Li₂O | −1.5 … −3.0 | 0 … −2.1 | 표면 "≈3.0 eV" (p.5) |
| Li₂S | +0.05 … −0.9 | 0 … −0.15 | "≈1.0 eV" · (210) 표면 ≈0 (p.5) |
| Li₃PS₄ | −0.05 … −0.95 | +0.05 … −0.45 | "≈1.0 eV" · (001) 표면 ≈0 (p.5) |
| **Li₆PS₅Cl** | **0 … −1.85** | **+0.05 … −0.85** | "between LiCl and Li₃PS₄" (p.5) |
| LiCl | −0.3 … −2.55 | 0 … −1.2 | 염화물 "up to 2.5 eV" (p.5) |
| Li₃YCl₆ | 0 … −1.2 | 0 … −0.8 | — |
| Na₂S | −0.05 … −0.75 | −0.05 … −0.5 | "≈1.0 eV" (p.5) |
| Na₃PS₄ | +0.05 … −0.1 | +0.08 … 0 | "almost no bandgap change" (p.5) |
| NZSP | −0.35 … −2.1 | 0 … −1.35 | "up to 2.2 eV" (p.5) |

- LLZO (001) Zr 끝 표면을 HSE06 으로 다시 계산한 띠 간격 = **1.8 eV** [인쇄 p.5] → HSE 기준 ΔE = 1.8 − 5.8 = **−4.0 eV** [카드 산술].
- `Fig. S9` 의 점유 최상 준위 (0 eV) 와 첫 빈 준위 (≈1.83 eV) 사이 = 1.83 eV [판독] 로 HSE 1.8 과 맞는다. 다만 `Fig. S8`–`S10` 의 범함수는 적혀 있지 않다. 방법 절에 "Except for the calculations of the density of states, all ... DFT calculations were performed using ... GGA" (p.10) 라고만 했다 [미확인].

**띠 정렬 (진공 준위 = 0)** [판독 `Fig. 4` · 눈금 0 · −2 · −4 · −6 · −8 eV · ±0.1 eV · 막대 수 ±1]:
- Li 페르미 띠 = −2.7 … −3.2 eV [인쇄 p.6: "work function of Li ... range of 2.7 to 3.2 eV"]
- Na 페르미 띠 = −2.5 … −2.9 eV [인쇄 p.6]

| 계 (막대 수) | CBM (위 막대 아래 끝) | VBM (아래 막대 위 끝) | Li/Na 페르미 띠와의 관계 |
|---|---|---|---|
| LLZO (6) | −1.05 … −2.5 | −3.25 … −4.15 | 가장 깊은 CBM −2.5 도 Li 띠 위 — "still lies slightly above the Li metal Fermi energy" (p.7) |
| Li₃PO₄ (9) | −0.8 … −2.3 | −5.0 … −6.35 | 위 |
| Li₂O (5) | −0.9 … −1.4 | −2.95 … −4.85 | 위 |
| Li₂S (5) | −0.95 … −2.0 | −3.45 … −5.45 | 위 |
| Li₃PS₄ (13) | −2.1 … −3.45 | −4.8 … −5.7 | 겹치거나 아래. (112) 전자친화도 ≈3.4 · (011) ≈2.1 eV [인쇄 p.6] |
| **Li₆PS₅Cl (6)** | **−2.75 · −3.5 · −3.1 · −3.7 · −2.8 · −3.0** | **−5.4 · −5.05 · −4.9 · −4.05 · −5.25 · −4.85** | **6 개 모두 Li 띠 안이거나 아래** → 환원 가능 |
| LiCl (6) | −1.2 … −2.55 | −6.3 … −7.15 | 위 (가장 깊은 −2.55 는 Li 띠와 0.15 eV 차) |
| Li₃YCl₆ (3) | −2.65 · −2.75 · −3.1 | −6.7 … −7.7 | Li 띠 안 |
| Na₂S (5) | −1.3 … −2.35 | −3.0 … −4.6 | Na 띠 위 |
| Na₃PS₄ (12) | −2.0 … −3.35 | −4.35 … −5.7 | 일부 겹침 |
| NZSP (8) | −1.55 … −2.25 | −4.3 … −6.6 | Na 띠 위. 원문: 실험 불안정을 "Figure 4 does not correctly capture" (p.7) |

- Li₆PS₅Cl 표면 6 개의 막대 사이 간격 [카드 산술 · 판독값 차 · ±0.15 eV]: 2.65 · 1.55 · 1.8 · 0.35 · 2.45 · 1.85 eV. PBE bulk 값이 없어서 `Fig. 3` 와 맞춰 볼 수 없다 [미확인].

**LLZO DOS · IPR** (`Fig. S8`–`S10`) [판독 · x 축 −2 … 7 eV · IPR 축 로그 10⁻² … 10⁰]:
- bulk (`Fig. S8`): 원자가띠 위 끝 0 eV · 전도띠 시작 ≈5.85 eV (±0.05). IPR 은 원자가띠 ≈0.01–0.03 · 전도띠 ≈0.01–0.06. 띠 간격 안에 상태가 없다.
- (001) Zr 끝 표면 (`Fig. S9`):
  · 원자가띠 연속 부분은 ≈−1.45 eV 에서 끝난다.
  · 그 위로 고립된 날카로운 준위 6 개 (≈−1.15 · −0.95 · −0.65 · −0.38 · −0.18 · 0.0 eV · O 색) · IPR ≈0.2–0.6
  · 간격 한가운데 ≈1.83 eV 에 준위 1 개 · IPR ≈0.3
  · ≈2.9–3.05 · 3.3–3.6 · 3.75–3.8 eV 에 묶음 (IPR 최대 ≈0.4) · ≈4.2 eV 부터 연속
- {001} 입계 (`Fig. S10`):
  · 원자가띠가 ≈−0.4 eV 까지 이어지고, 위 끝으로 갈수록 IPR 이 ≈0.1–0.2 로 오른다.
  · ≈−0.07 · 0.0 eV 에 고립 준위 2 개 · IPR ≈0.4
  · 전도띠는 ≈4.55 eV 부터 시작 (IPR ≈0.03) · ≈4.85–5.05 eV 에 준위 · ≈5.05 eV 부터 연속
  · 간격 ≈4.55 eV → bulk 대비 ≈ −1.3 eV [카드 산술 4.55 − 5.85]. 본문의 "GB ... as high as 1.3 eV" (p.5) 와 같은 크기다.
- 세 그림 모두 IPR 패널 바닥에 빨간 가로선이 있다 (≈10⁻²·⁵ 근처 [판독]). 범례가 없다. 1/N 기준선으로 보이지만 [미확인].

### 3d. 과잉 부피 · 에너지 (`Fig. 2` · 식 1 · p.4–5)

- 식 1: Ω = (1/2S)·[V_GB − 2N_slab·V_bulk] → 길이 차원 (Å) [인쇄 p.4].
- 압력 산수 [인쇄 p.4]: "1.0 GPa × 1.0 Å = 0.1 J m⁻²". 확인 [카드 산술]: 10⁹ Pa × 10⁻¹⁰ m = 0.1 J m⁻² ✓.
- `Fig. 2` [판독 · x 축 0 … 4 Å · y 축 0 … 1.5 J m⁻² · ±0.03 Å / ±0.02 J m⁻²]:
  · **Li₆PS₅Cl (주황 사각)** 6 점 ≈ (0.73, 0.24) · (0.75, 0.26) · (0.81, 0.18) · (0.83, 0.25) · (1.13, 0.32) · (1.61, 0.40) → Ω 0.7–1.6 Å · σ 0.18–0.40 J m⁻².
  · Na₃PS₄ (파랑 원): Ω 0.15–4.0 Å · σ 0–0.50. 끝점 (4.0, 0.50) · (3.17, 0.40).
  · Li₃PS₄ (별): Ω 0.05–3.33 Å · σ ≈0.08–0.57. 최대 σ (1.67, 0.57) · 가장 큰 Ω (3.33, 0.47).
  · Li₃PO₄ (빨강 위 삼각): Ω 0–2.02 Å · σ 0.15–1.37. 최대 (1.04, 1.37).
  · NZSP · LLZO (빨강 아래 삼각 — **두 계가 같은 기호**): Ω 0.05–1.62 · σ 0.37–1.38.
  · Li₃YCl₆ (초록 오각) 2 점 (1.52, 0.17) · (2.02, 0.04).
  · 회색 세로선 r_Li ≈1.5 Å · r_Na ≈1.8 Å.
  · 칠한 영역: 분홍 (산화물) Ω 0–2.1 · σ 0.4–1.5 / 연보라 (티오인산염) Ω 0–4 · σ 0–0.6 / 연두 (염화물 · 아지로다이트) Ω 0.5–3.0 · σ 0–0.45.
  · `Fig. 2` 에는 이원계 (Li₂O · Li₂S · LiCl · Na₂S) 가 **없다** (범례 7 계).
- 탄성 에너지 식 [인쇄 p.9]: γ_s = (2/3)·Ω·G. 원문은 LiCl · Na₃PS₄ 에서 이 값이 σ 의 2–3 배라고 했으나 계마다 숫자는 없다 [미확인].

### 3e. 문헌에서 가져온 값 (소환값 — 이 논문이 계산한 것 아님)

| 값 | 내용 | 위치 · 참고 |
|---|---|---|
| 0.34 J m⁻² | Σ3(111) Li₃ClO 입계 에너지 | p.3 · [74] |
| 0.30 J m⁻² | Σ2(110) Li₀.₁₆La₀.₆₂TiO₃ 입계 에너지 | p.3 · [75] |
| ≈1 eV · bulk 의 16 % | LLZO 입계 띠 간격 (in situ EELS) | p.2 · [41] |
| 2.7–3.2 eV | Li 일함수 ("good agreement with previous experimental work") | p.6 · [89] |
| 0.60 MPa√m | LLZO 실험 K_Ic | p.7 · [111] |
| 0.44–1.63 MPa√m | LLZO 실험 K_Ic 분포 | p.7 · [8, 110–114] |
| 1.0 J m⁻² | Li₃P 벽개 에너지 | p.7 · [99] |
| −50 % | LLZO Σ5 입계에서 계수 (Young 포함) 감소 | p.8 · [109] |
| 244 MPa | 지름 76 nm 순수 Li 의 일축 압축 지지 | p.8 · [42, 125] |
| R_pp < 0.5 | Al₂O₃ 모사에서 입계 파괴 선호 조건 | p.7 · [100] |
| 0.6–1.4 J m⁻² | LLZO σ 범위 (본문 문장 뒤 [64] 표기 — 자기 값인지 [64] 값인지 문장만으로 [미확인]) | p.4 |
| E · ν 12 계 | `Table S4` (PBEsol [20] · PBE [21, 27] · vdW-DF [26] · Exp. [22–25]) | SI p.16 |

---

## 4. 계산 대상 · 모형 구성 — 같은 것을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 대상 bulk (`Table S1` · SI p.2 · 구조 출처 ICSD)

| 계 | ICSD | 공간군 | 무질서 | Miller 지수 수 | 표면/입계 수 |
|---|---|---|---|---|---|
| Li₂O | 54368 | Fm-3m | ordered | 5 | 5 |
| LiCl | 53818 | Fm-3m | ordered | 6 | 6 |
| Li₂S | 54396 | Fm-3m | ordered | 5 | 5 |
| Na₂S | 60436 | Fm-3m | ordered | 5 | 6 |
| γ-Li₃PO₄ | 79247 | Pnma | ordered | 10 | 54 |
| β-Li₃PS₄ | 180319 | Pnma | disordered | 13 | 59 |
| β-Na₃PS₄ | 230142 | I-43m | ordered | 5 | 5 |
| α-Na₃PS₄ | 113165 | P-42₁c | ordered | 7 | 19 |
| Li₃YCl₆ | 29962 | P-3m1 | disordered | 3 | 19 |
| **Li₆PS₅Cl** | **259200** | **F-43m** | **disordered** | **10** | **31** |
| Li₇La₃Zr₂O₁₂ | 246816 | I4₁/acd | ordered | 7 | 37 |
| Na₃Zr₂Si₂PO₁₂ | 15546 | R-3c | disordered | 11 | 46 |

- 마지막 열의 합 = **292** [카드 산술]. 캡션은 이 열을 "the total number of surfaces or grain boundaries simulated" 라고 한다. 표면과 입계를 같은 수로 치면 584 이고 초록의 **590 과 맞지 않는다** (§14 ⑧).
- **무질서 처리**:
  · Li₃YCl₆ 만 "several Li/Vacancy orderings to be metastable" 이라고 적었다 (SI p.12 · 배열 열거를 했다는 뜻으로 읽힘).
  · Li₆PS₅Cl · β-Li₃PS₄ · NZSP 를 어떤 배열 (S/Cl 자리 · Li 부분 점유) 로 계산했는지는 **원문에 없다** [미확인].

### 4b. 표면 슬랩 [인쇄 p.2–3]

- "electrostatically sound slab models", "All slab models are charge-neutral and symmetric and do not present intrinsic electrical dipole moments" (p.2).
- Miller 지수 ≤3 까지 탐색 (LLZO · NaSICON · Li₃YCl₆ 은 ≤2) (p.2–3).
- 다원자 음이온 (PS₄³⁻ · PO₄³⁻ · SiO₄⁴⁻) 은 절대 자르지 않는다. 전하를 맞추려고 표면의 Li · Na · O · S 를 뺀다 → 비화학량론이 생긴다 (p.3).
- 후보 표면 수 10⁵ ("still 10⁵ distinct surface models may still be found" · 글 층에는 '105' · 메인 세션 12-06 쪽 그림 확대로 위첨자 5 확인 [인쇄 p.3]) → 고전 Ewald 에너지가 가장 낮은 표면만 입계 재료로 고른다 (p.3 · [70, 71]).
- 예: γ-Li₃PO₄ (012) 에 평행한 슬랩 336 개 → 입계 336 개 (`Fig. S2` 캡션).
- 슬랩 격자는 bulk 값으로 고정 · 원자 위치는 완전 완화 · 진공 ≥15 Å (p.10).

### 4c. 입계 모형 — 쌍정 [인쇄 p.3 · SI §S2–S3]

- "Twinning-type GBs are formed by placing together one slab model of a selected Miller index (representing the bottom grain) and its mirror image along the cutting plane (as the top grain)" (p.3) — "Therefore, the top grain is rotated by an angle of 180 ° to the bottom grain" (p.3).
- 자유도 (SI p.3) — 9 개 = 거시 5 + 미시 4:
  · 회전축 [uvw] (2) = Miller 지수 ≤ 상한
  · 회전각 θ (1) = **180° 만** ("ensures that there is no area mismatch")
  · 입계면 법선 (2) = **회전축과 평행** ("pure *twist* GBs, or *twinnings*")
  · 강체 병진 τx, τy, τz (3)
  · 자르는 면 위치 d (1)
- 병진 탐색 (SI p.4): τz 를 고정하고 40×40 격자의 [τx, τy] 에서 Ewald 에너지로 Σ-면을 만든다 → 최소 구조를 DFT 로 완화한다. 원래 정의는 매 병진에서 τz 와 원자를 완화하는 것이고, 비용 때문에 근사했다.
- 검증은 γ-Li₃PO₄ {012} 하나뿐이다 (`Fig. S1`).
- 입계 모형 완화: "In GB models, the z (non-periodic) direction of the model was relaxed" (p.10). z 를 'non-periodic' 이라 부르는데 식 5 · 7 이 1/(2S) (입계 2 개) 를 쓴다. 입계 셀에 진공이 있는지, 주기 쌍결정인지는 [미확인].
- 입계 모형은 슬랩의 2 배 화학식 단위를 갖는다 (p.9).

### 4d. 에너지 정의 [인쇄 p.9–10]

| 식 | 정의 | 메모 |
|---|---|---|
| (3) | γ = (1/2S)·[E_slab − N_slab·E_bulk − Σ Δn_i μ_i] | 비화학량론이면 μ_i 는 위상도에서 |
| (4) | W_f = 2·γ_min | **화학량론** 표면 중 γ 최소 |
| (5) | σ = (1/2S)·[E_GB − N_GB·E_bulk − Σ Δn_i μ_i] | 입계 단위 면적당 과잉 에너지 (= γ_GB) |
| (6) | E_f = (1/N_atom)·[…] = σ·2S/N_atom | 원자당 · Boltzmann 가중에 씀 |
| (7) | W_ad = 2γ − σ = (1/2S)·[2E_slab − E_GB] | 입계를 무한히 떨어진 두 표면으로 가르는 일 |
| (1) | Ω = (1/2S)·[V_GB − 2N_slab·V_bulk] | 과잉 부피 / 면적 (Å) |
| (2) | K_Ic = √(E·G_c)/√(1−ν²) | 선형 탄성 · mode I |

- 식 7 의 등호는 N_GB = 2N_slab, Δn_GB = 2Δn_slab 일 때만 성립한다 [카드 산술 · 대입 확인]. 원문은 이 조건을 따로 적지 않았다.
- Boltzmann 가중: p(N, V, T) ∝ exp(−E_f/kT). T = 각 계의 합성 온도 (`Table S2`) · 이원계는 **T = 273 K** (p.3).

### 4e. DFT 설정 [인쇄 p.10]

- VASP 6.3.0 · GGA (참고 [131] = Perdew–Burke–Ernzerhof, *PRL* 1996, 77, 3865) · PAW (Blöchl [133] · Kresse–Joubert [134])
- 평면파 차단 520 eV
- k 점: "Dense Γ-centered, k-point grids ensured convergence of DFT calculations within 5 meV per atom". **격자 숫자는 없다** [미확인].
- 수렴: 에너지 10⁻⁵ eV · 힘 0.01 eV Å⁻¹
- bulk · 표면 · 입계 모두 원자 위치 완전 완화
- vdW 보정 · DFT+U · 스핀 편극: **언급 없음** [미확인]
- HSE06: bulk 띠 간격 (`Fig. 3` 아래 글자) 과 LLZO (001) Zr 끝 표면 1 개 (p.5)
- DOS: "Except for the calculations of the density of states" — DOS 에 쓴 범함수 이름은 없다 [미확인].

### 4f. 화학 퍼텐셜 · 합성 온도 (SI §S5 · §S8)

- Li₃YCl₆ (`Fig. S7`): 준안정분만큼 볼록 껍질 위에서 내려 안정상으로 취급한다. 평형상 = LiCl · YCl₃ · Cl₂ · Y. 기준 = LiCl · Y · Li₃YCl₆ ("mimic a reducing environment"). 연립식 E(Li₃YCl₆) = 3μ_Li + μ_Y + 6μ_Cl · E(LiCl) = μ_Li + μ_Cl · E(Y) = μ_Y (SI p.12).
- LLZO: Zr · La₂O₃ · Li₂O · LLZO 를 기준으로 한다 (SI 참고 [19] = Canepa 2018).
- **Li₆PS₅Cl**:
  · S 부족 = Li₄P₂S₆ · Li₂S · LiCl 과 평형인 꼭짓점 (SI 참고 [17] = Gorai 2021)
  · S 풍부 = Li₃PS₄ · S · LiCl 과 평형 (SI p.12)
- NZSP: ZrO₂ · Na₂ZrSi₂O₇ · ZrSiO₄ · O₂ · NZSP 와 평형인 5 차원 면 (SI p.12).
- 합성 온도 (`Table S2` · SI p.8 · K):
  · β-Li₃PS₄ 573 (유리 가열)
  · γ-Li₃PO₄ 650
  · β-Na₃PS₄ 543
  · α-Na₃PS₄ 300
  · LLZO 1503
  · NZSP 873–1173 (계산은 873)
  · **Li₆PS₅Cl 823 ("ball milling")**
  · Li₃YCl₆ 823
- "the relative distribution of GBs is insensitive to the synthesis temperature". 예: LLZO {001} 입계의 비중 = 1503 K 에서 14 %, 298 K 에서 18 % (SI p.8).

### 4g. 파괴 인성 산수 (p.7–8 · SI §S11)

- 식 2 에 G_c = W_f (bulk) 또는 W_ad^min (입계, E 를 50 % 로 줄임) 을 넣는다. E · ν 는 문헌값 (`Table S4`).
- LLZO 예 (p.7): G_c ≈1.8 J m⁻² · E 163 GPa · ν 0.26 → "≈0.56 MPa√m".
  · 재계산 [카드 산술]: √(163×10⁹ × 1.8 / 0.9324) = 5.61×10⁵ Pa√m = 0.561 ✓
  · 1−ν² 를 빼면 0.542
- 파괴 응력 (p.8): 글 층에는 'ζc = √ KIc Ya' 로 깨져 있다. 쪽 그림으로는 ζ_c = K_Ic/√(Y·a) — 근호가 Y 와 a 를 다 덮는다 (메인 세션 12-06 쪽 그림 확대로 확인 [인쇄 p.8 · 124]). Y = 모양 인자 · a = 결함 크기. 결함 크기 값은 주지 않았다.

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 §2.1 표면 · 입계 구성 (p.2–3 · `Fig. S1` · `Fig. S2` · `Fig. S3`–`S5`)

- **`Fig. S1`** (γ-Li₃PO₄ {012} 입계의 Σ-면 · SI p.4):
  · a = Ewald 근사 E_Ewald(τx, τy), b = DFT E_DFT(τx, τy).
  · 두 패널 모두 τx 방향 한 주기 안에 큰 봉우리 2 개 (빨강) 와 깊은 골 2 개 (파랑) 가 τy 를 따라 늘어선 같은 모양이다 [판독].
  · b 의 z 축 = "excessive energy (meV/atom)" · 눈금 2 · 4 · 6 [인쇄 그림 글자]. 봉우리 ≈6.5–7 meV/atom · 골 ≈0 [판독 ±0.5].
  · **a 에는 z 축 눈금이 없다.** 그래서 "nearly identical" 은 모양 (골 위치) 의 일치로만 확인된다. 에너지 크기는 비교할 수 없다.
  · 캡션: "The computed Σ hypersurfaces with the two methodologies are nearly identical, which motivates the use of the approximated Ewald energy" (SI p.4).
- **`Fig. S2`** (γ-Li₃PO₄ (012) 슬랩 Ewald 대 {012} 입계 Ewald · 둘 다 최저값 = 0 기준 · SI p.5):
  · x 0–0.3 · y 0–0.55 eV/atom.
  · 최저 (빨강) = (0, 0). 다음 점 (0.045, 0.092) 사이는 비어 있다. 최대 ≈(0.275, 0.535) [판독 ±0.005].
  · 점들이 거의 직선이고 기울기 ≈1.9–2.0 [판독 0.535/0.275 = 1.95].
  · 캡션은 336 개라는데 눈에 보이는 점은 ≈60 개다 [판독 · 겹침 여부 미확인].
  · 저자 결론: "The slab model providing the lowest classical Ewald energy ... tends to form the GB model with the lowest classical Ewald energy" (SI p.5).
  · SI p.5 의 같은 절: "most of GBs possess relatively low excess energy (< 50 meV/atom) compared to their respective bulk".
- **`Fig. S3`–`S5`** (Wulff · 축 없음 · 면 범례 [인쇄 그림 글자]):
  · LiCl (100) 정육면체
  · Li₂O · Li₂S · Na₂S (111) 팔면체
  · β-Na₃PS₄ (110) · (320)
  · α-Na₃PS₄ (101) · (201) · (001) · (102) · (100) · (110)
  · Li₃PS₄ (101) · (001) · (121) · (012) · (110) · (011)
  · Li₃PO₄ (012) · (110) · (101) · (001)
  · LLZO (011) · (001) · (110) · (010) · (112)
  · NZSP (101) · (110) · (100) · (112) · (001) · (101̄)
  · **Li₆PS₅Cl-Sulfur rich (010) · (110) · (111̄) · (130)** — 길쭉한 육각 기둥 꼴
  · **Li₆PS₅Cl-Cl rich (111) · (021̄) · (130)** — (111) 이 대부분인 다면체
  · Li₃YCl₆ (001) · (201) — 긴 각기둥
  · 이원계의 최다 면은 `Table S3` 의 γ 최소 면 ((100) 0.08 · (111) 0.50 · 0.33 · 0.25) 과 맞는다 [카드 대조].
  · **S-rich 모양에는 화학량론 (111) (γ 0.22 = 아지로다이트 최저) 이 없다.** Wulff 작도 원리상 최저 γ 면은 반드시 나와야 하므로 표와 어긋난다 (§14 ⑥).

### 5.2 §2.2 입계 기계 (p.3–4 · `Fig. 1` · `Table S3` · `Fig. S6` · `Fig. S7`)

**`Fig. 1`** (부채꼴 극좌표 · 반지름 = W_ad · 폭 ∝ 형성 에너지 Boltzmann 가중 · 초록 호 = W_f · 계마다 σ 최저 종단만 표시 · 눈금 최대 = 산화물 · 인산염 2.0, 황화물 · LiCl · 아지로다이트 1.0, Li₃YCl₆ 0.5 J m⁻² [인쇄 캡션]).
판독은 회색 호 (= 눈금 최대의 절반) 를 기준으로 했다. 오차 ±0.2 (a) · ±0.1 (b, c) J m⁻².
- **a** (산화물 · 인산염, 눈금 2.0 · 아래 글자 "J m²" — 음의 지수 부호는 그림에서 안 보인다):
  · LLZO 초록 호 ≈1.8 (바깥 가까이) · 가장 긴 막대 ≈1.3
  · NZSP 초록 ≈1.4 · 막대 최대 ≈1.6
  · Li₃PO₄ 초록 ≈0.9 (회색 호 바로 안) · 막대 최대 ≈1.6
  · Li₂O 초록 ≈1.0 (회색 호 위) · 가장 넓은 살구색 부채꼴이 바깥 가까이 ≈1.9
  · `Table S3` 의 Li₂O (100) W_ad 2.40 은 눈금 최대 2.0 을 넘는다 — 잘렸는지 [미확인]
- **b** (황화물 · 티오인산염, 눈금 1.0):
  · Li₂S 초록 ≈0.65 · 진보라 넓은 부채꼴이 바깥 원 (1.0) 에 닿는다 (`Table S3` 1.03 · 1.62 → 눈금 밖)
  · Li₃PS₄ 초록 ≈0.4 · 막대 최대 ≈0.6
  · Na₃PS₄ 초록 ≈0.4 · 막대 최대 ≈0.5
  · Na₂S 초록 ≈0.5 · 진보라 부채꼴이 ≈1.0 (표 1.15 → 눈금 밖)
- **c** (염화물 · 아지로다이트):
  · LiCl 초록 ≈0.17 (회색 호 훨씬 안) · 막대 최대 ≈0.55
  · **Li₆PS₅Cl 초록 ≈0.43 (회색 호 0.5 바로 안) · 살구색 막대 여러 개, 가장 긴 것 ≈0.7**
  · Li₃YCl₆ 사분면은 범례 도식 (Cleavage Energy · Probability · Work of adhesion) 과 겹쳐 있고 막대 최대 ≈0.28 (눈금 0.5)
- 폭: LLZO · NZSP · Li₃PO₄ · Li₆PS₅Cl 은 가는 부채꼴이 많다. Li₂O · Li₂S · Na₂S · LiCl 은 소수의 넓은 부채꼴이 차지한다. 이 넓은 부채꼴은 σ ≈ 0 (또는 음수) 인 모형이다 → §10.
- 초록 호 위치는 `Table S4` 의 W_f 와 판독 오차 안에서 맞는다.

**본문 수치** [인쇄 p.3–4]
- Li₂S: W_ad 가 W_f 의 28 % (≈0.2 / ≈0.7) 까지 낮다. 확인 [카드 산술]: 0.19/0.66 = 0.29.
- 산화물 γ 는 대개 >0.5, 황화물 · 염화물은 σ · γ 모두 대개 <0.5 J m⁻².
- 이원계 기계 안정 순서: Li₂O > Li₂S > LiCl (W_f 0.99 > 0.66 > 0.17 [인쇄 `Table S4`]).
- 삼원계 (Li₃PO₄ · Li₃PS₄ · Na₃PS₄) 가 이원계보다 약하다. 원문 설명은 "inductive effects of the polyanionic moieties that weaken the Li(Na)–O(S) bonds" (p.3). 다만 W_ad^min 만 보면 Li₃PO₄ 0.54 > Li₂O 0.39 로 반대다 [인쇄 `Table S4` · §10].
- W_f: Li₃PO₄ 0.9 ≈ Li₃PS₄ · Na₃PS₄ (≈0.4) 의 2 배. LLZO 1.8 이 최대 ("at least ≈0.9 J m⁻² for stochiometric cases" γ). Li₃PO₄ 최저 γ ≈0.5.
- LLZO:
  · σ 0.6–1.4 · 비화학량론 {111̄} 입계 (= 28 LLZO + 2 La₂O₃ + 14 Li₂O · O · La · Li 과잉) 가 σ 최저 0.6 (지수 막대 = 셋째 자리 · 메인 세션 12-06 쪽 그림 확대로 확인 [인쇄 p.4] · 글 층에서는 깨짐)
  · 화학량론 Zr 끝 {001} 이 σ 최대 1.4
  · W_ad 는 Li · La 끝 0.8–1.2 · Zr 끝 1.5–1.7
  · "Li-rich GBs and surfaces may be preferred and act as a natural Li-ion reservoir" (p.4)
  · `Table S3` 와의 지수 표기 충돌은 §14 ②.
- NZSP:
  · γ 0.9–1.5 · W_ad 0.9–1.8
  · 비화학량론 σ 0.9–1.5 > 화학량론 σ 0.1–0.5
  · `Table S3` 와 범위가 어긋난다 → §14 ③ · ④.
- Li₃YCl₆: W_ad · W_f ≈0.13 → "softer nature" · 적층 결함이 잘 생긴다 [61] · 가장 안정한 면은 YCl₆³⁻ 를 보존하고 Li–Cl 을 끊는다.
- **Li₆PS₅Cl** [인쇄 p.4]:
  · "can be expressed as a 1:1:1 mixture of Li₂S, LiCl, and Li₃PS₄"
  · 표면 · 입계는 PS₄³⁻ 단위를 드러내거나 Li–Cl · Li–S 결합이 매달린다
  · 표면 에너지는 Li₂S · LiCl · Li₃PS₄ 사이 (참고 [86] 과 일치)
  · S 환경: S 풍부 조건에서 S 풍부 입계의 σ 가 크게 낮다 ((111̄) 0.23 대 0.57) → S 풍부 합성이면 S 풍부 입계가 생긴다
  · "S-rich GBs have higher work of adhesion ... possibly due to segregated Li₂S being 'stronger' than LiCl in S–poor GBs"
  · → "the mechanical stability of GB can be achieved with excess sulfur in the synthesis environment" (p.4)
  · `Table S3` 확인 [카드 산술]: S rich W_ad 평균 (0.71 + 0.50 + 1.02)/3 = 0.74 > S poor 평균 (0.48 + 0.31 + 0.42 + 0.19 + 0.67)/5 = 0.41. 같은 지수끼리도 (111̄) 0.71 > 0.67 · (130) 0.50 > 0.31 로 W_ad 방향은 맞다. σ 문장은 표와 안 맞는다 (§14 ⑤).

**`Fig. S6`** (γ 대 σ · x, y 0–1.5 J m⁻² · 빨강 파선 W_ad = 0 (σ = 2γ) · 회색 파선 W_ad = γ (σ = γ) · SI p.11) [판독 ±0.02]:
- Li₆PS₅Cl 3 점 ≈ (0.22, 0.32) · (0.34, 0.40) · (0.37, 0.18) = `Table S3` 화학량론 (111) · (010) · (110) 과 일치 → 이 그림은 **화학량론 모형만** 그렸다 [카드 대조].
- Li₃PO₄ 10 점 ((0.49, 0.14) … (0.96, 1.10)) 이 표 10 행과 일대일로 맞는다.
- Li₃YCl₆ (0.07, 0.04).
- NZSP · LLZO 4 점 ((0.73, 0.22) · (0.99, 0.33) · (0.93, 0.91) · (0.96, 0.93)) 이 같은 기호다.
- 모든 점이 빨강 선 아래 → 모든 모형이 W_ad > 0.
- 회색 선 위 (σ > γ, 곧 W_ad < γ) 에 있는 점: Li₆PS₅Cl (111) · (010), Li₃PS₄ 다수, Li₃PO₄ (110) · (111) · (112) 등.
- 원문: "High-energy surfaces don't necessarily correspond to high-energy GBs" (SI p.11).

**`Fig. S7`** (Li₃YCl₆ 3 원 위상도 · 축 없음): 꼭짓점 Li · Y · Cl₂ / 선 위 LiCl · YCl₃ / 안쪽 Li₃YCl₆. 연결선 Y–LiCl · Y–Li₃YCl₆ · LiCl–Li₃YCl₆ · Li₃YCl₆–YCl₃ · Li₃YCl₆–Cl₂ → 본문의 평형상 4 개 (LiCl · YCl₃ · Cl₂ · Y) 와 맞는다 [판독].

### 5.3 §2.3 입계 과잉 부피 (p.4–5 · `Fig. 2`)

- 관측: "Overall, it appears that the GBs with large excess volumes tend to have high excess energy" (p.4). 그런데 결론은 "There is not a simple relationship between grain boundary energy and excess volume" (p.9) 이다. 그림에서도 산화물 (Ω 0–2 · σ 0.15–1.4) 과 티오인산염 (Ω 최대 4 · σ ≤0.6) 이 갈라질 뿐, 계 안의 단조 경향은 약하다 [판독].
- 압력 산수: 1 GPa × 1 Å = 0.1 J m⁻² → "GBs with high excess volume can be suppressed due to additional excess energy induced by pressure ... consistent with ... sintering" (p.4).
  · Li₃PS₄ · Na₃PS₄ 는 1 GPa 에서 σ 가 "nearly doubled" (p.4–5).
  · 확인 [카드 산술 · 판독점]: Na₃PS₄ (4.0 Å, 0.50) → +0.40 → 1.8 배 · Li₃PS₄ (3.33 Å, 0.47) → +0.33 → 1.7 배.
- Li₆PS₅Cl 은 Ω ≤1.6 Å [판독] → 1 GPa 에서 σ 증가 ≤0.16 J m⁻² [카드 산술].

### 5.4 §2.4 확장 결함의 전자 구조 (p.5 · `Fig. 3` · `Fig. S8`–`S11`)

- 관측: "compared to GB models, the surfaces of SEs show a greater decrease in bandgaps" (p.5). `Fig. 3` 의 모든 계에서 파랑 (표면) 바이올린이 주황 (입계) 보다 아래로 길다 [판독 §3c].
- 해석 (인과): 결합이 끊겨 배위수가 줄어드니 "explains the large extent of reduction of bandgap" (p.5).
- 산화물이 가장 예민하다: Li₃PO₄ · Li₂O 표면 ≈3.0 eV · LLZO 입계 1.3 · 표면 ≈3.7 (HSE06 재계산 1.8 eV) · NZSP 2.2 eV.
  · 원문 문장 "the breakage of Li–O bonds is similar to breaking the Li–PO₄ bonds" (p.5).
- 황화물 · 티오인산염은 덜 예민하다 (최대 ≈1.0 eV). 염화물은 2.5 eV 까지. 아지로다이트는 LiCl 과 Li₃PS₄ 사이.
- 해석: 결함이 "introduce additional states in the bulk bandgap region rather than merely moving closer valence and conduction bands". 띠 가장자리 가까운 준위만 전도에 기여하고 깊은 준위는 국소화돼 기여가 작다 (p.5).
- IPR 정의 (p.5 · SI p.13): "IPR = N·Σp_i²/(Σp_i)²", "For completely localized states IPR = 1.0, whereas for evenly unlocalized states IPR = 1/N" → **식과 극한이 서로 맞지 않는다** (§14 ⑨).
- `Fig. S8`–`S10` (LLZO): bulk 는 띠가 "dense and continuous" 이고, 표면 · 입계의 간격 내 상태는 "sharp and isolated" · IPR 이 높다 (§3c 판독). 표면이 입계보다 간격 내 상태가 많다 (`Fig. S9` 고립 준위 7 개 대 `Fig. S10` 2 개 [판독]).
  · 원문: "localized states may not contribute to electronic conductivity, but may promote local polarizations if localized states are near the surfaces of SEs" (p.5).
- **`Fig. S11`** (9 패널 · x = 과잉 에너지 γ 또는 σ 0–2 J m⁻² · y = 띠 간격 변화 0 … −4 eV (위가 −4) · 검정 ▼ 표면 · 빨강 ▲ 입계) [판독 ±0.03 J m⁻² / ±0.05 eV]:
  · Li₂S: 표면은 (0.81, −0.9) 하나만 보인다 (나머지는 0 에 겹침) · 입계 (0.31, −0.02) · (0.66, −0.08) · (0.75, −0.15)
  · Na₂S: 표면 (0.25, −0.05) … (0.57, −0.78) 로 오름 · 입계 (0.21, −0.12) · (0.47, −0.38) · (0.62, −0.52)
  · Na₃PS₄: 모든 점이 x ≤0.5 · y ≥ −0.15
  · Li₃PS₄: 표면 x 0.2–0.62 · 최대 (0.36, −1.6) · 입계 x 0.05–0.6 · 최대 ≈(0.57, −1.1)
  · Li₃PO₄: 표면 x 0.46–1.15 · y −0.85 … −3.15 · 입계 x 0.15–1.8 · y 0 … −1.55 (σ ≈1.2 에서 최대 뒤 감소)
  · NZSP: 표면 x 0.73–1.4 · 최대 (1.2, −3.2) · 입계 x 0.12–1.87 · 최대 (1.78, −2.4)
  · LLZO: 표면 x 0.7–1.25 · 최대 ≈(0.97, −2.25) · 입계 x 0.45–1.38 · y −0.1 … −1.65
  · Li₂O: 표면 (0.5, −2.0) · (0.69, −1.85) · (0.9, −1.53) · (1.1, −2.05) · (1.2, −3.0) · 입계 (0.0, 0) · (0.58, −0.05) · (0.98, −2.12) · (1.22, −1.08)
  · LiCl: 표면 (0.08, ≈−0.25) · (0.16, −0.5) · (0.26, −1.05) · (0.27, −0.9) · (0.34, −1.5) · (0.40, −2.55) · 입계 (0.04, −0.22) · (0.06, −0.35) · (0.10, −0.38) · (0.15, −0.65) · (0.44, −1.18)
  · x 좌표는 `Table S3` 의 γ · σ 와 맞는다 (예: Li₂O 표면 0.50 · 0.69 · 0.91 · 1.11 · 1.21) [카드 대조].
  · **Li₆PS₅Cl · Li₃YCl₆ 패널은 없다.**
  · LLZO 패널에는 본문의 −3.7 eV (001) Zr 끝 표면이 보이지 않는다. γ > 2 J m⁻² 라서 x 축 밖에 있을 수 있다 [미확인].
  · 결론 (SI p.15): "high-energy (least stable) GBs and surfaces tend to show larger bandgap changes". 이 경향은 LiCl · Na₂S · Li₃PS₄ 에서 뚜렷하고, Li₃PO₄ 입계 (σ >1.2 에서 다시 줄어듦) · Li₂O 에서는 단조롭지 않다 [판독].

### 5.5 §2.5 금속 음극에 대한 표면 안정성 (p.5–7 · `Fig. 4`)

- 방법: 진공 준위 띠 정렬. CBM = 전자친화도 · VBM = 이온화 에너지. "An overlap of the conduction band in SEs with the Fermi energies of metal electrodes is a signature of the chemical reactivity" (p.6).
- 결과 (§3c 판독표):
  · 이원계 (Li₂O · Li₂S · Na₂S · LiCl) 는 CBM 이 Li · Na 페르미 준위에서 멀다 → 본질적으로 안정.
  · 티오인산염 · 염화물 · 아지로다이트는 Li 에 환원되기 쉽다.
  · Li₃PS₄ 는 면마다 다르다 ((112) ≈3.4 eV 반응성 · (011) ≈2.1 eV 안정).
- 산화물: 띠 간격이 많이 줄어도 전자친화도가 금속 일함수보다 작다 (안정 쪽). LLZO (001) Zr 끝 표면도 CBM 이 Li 페르미 준위 "slightly above".
- 한계 자인: NaSICON 이 Na 에 열역학적으로 불안정 [97, 98] 하다는 실험을 "Figure 4 does not correctly capture" (p.6–7) · "the surface terminations appear to play an important role".

### 5.6 §3 토의 — 파괴 인성 (p.7–8 · `Fig. 5` · `Table S4`)

- W_ad 를 다결정 SE 기계 강도의 "major descriptor" 로 지목하고, 연속체 모형 매개변수로 쓰라고 제안한다 (p.7).
- 강체 골격 (LLZO · NZSP) 이 W_ad · W_f 가 가장 크다. LLZO 입계 W_ad 는 황화물 · 염화물보다 "systematically larger" 하지만 Li₂O · Li₃PO₄ · NZSP 보다는 작다. 원문 이유: "due to the high-grain boundary excess energy of LLZO" (p.7). W_ad^min 기준으로는 LLZO 0.61 > Li₃PO₄ 0.54 > Li₂O 0.39 라서 이 문장은 최대값 기준일 때만 맞는다 [카드 대조 · §10].
- 분해 산물 복합체: Li₂S (W_f ≈0.7) · Li₃P (1.0 [99]) > Li₃PS₄ (≈0.4). 그래도 "the fracture toughness of the composite will depend on the weakest link" 라서 질겨진다고 말하면 "probably incorrect" (p.7).
- 파괴 양상: R_pp = W_ad/W_f, Al₂O₃ 에서 <0.5 면 입계 파괴 [100]. 입계 분포 · 온도 · 변형률 속도 · 입경 · 금속 젖음에도 의존한다. 균열과 금속이 함께 나아가면 W_ad · W_f 대신 금속–SE 계면 형성 에너지 [99] 가 맞다 (p.7).
- LLZO 검증: W_f 1.8 → 0.56 MPa√m · 실험 0.60 [111] · 실험 분포 0.44–1.63 → "thermodynamically stable GB (twin-type) set a lower bound on the spread of expected fracture toughness" (p.7). 계산한 것은 bulk W_f 값인데 '입계가 하한을 정한다' 로 맺는다 → §10.
- 분포 원인 (p.7): 소성 영역 전위 · 다결정 이방성 · 측정법 (nano 대 micro indentation) · 입경 · 기공 · 불순물 · 균열 특이점.
- 강화 전략 (p.7–8):
  · 비정질화 (입계 밀도 감소 · 비정질 황화물의 성형성 [116, 117] · LLZO 비정질화 [118])
  · 다가 · 비산화환원 도펀트 (배위수 >4 · 결합 강함) 로 입계 결합 보강
- 보수성 (p.8): "linear-elastic measures of cleavage energy, W_f and work of adhesion, W_ad can be a conservative, but safe approximation to evaluate the strength of solid-state electrolytes instead of G_c". 근거 = Li 침투 LLZO 의 응력장이 선형 탄성 [120] · G_c 는 W_f 의 단조 함수 (Jokl [121]) · 입계 근처 E 감소 [65, 122, 123] · LLZO Σ5 에서 −50 % [109].
- 결과 (`Fig. 5`): "oxides ≫ sulfides > chlorides" · LLZO 가 입계 · bulk 모두 최고 · **"Argyrodite Li₆PS₅Cl possesses the smallest fracture toughness of GBs"** · Li₃YCl₆ 가 bulk 최저 · LiCl 은 W_ad^min > W_f 라서 예외 (p.8).
- 임계 전류: Ning et al. [30] 의 J-적분 모형 — 입계 파괴 인성이 클수록 Li 임계 전류 밀도가 높다는 가설 → "GB engineering" 이 중요하다 (p.8).
- 필라멘트: Li 76 nm · 244 MPa [42, 125] · Ning [33] 은 금속 필라멘트가 Li₆PS₅Cl 균열을 연다고 보고 → "SEs whose GBs are weaker than that of Li₆PS₅Cl will be less resistant", Li₃YCl₆ 은 "poor electromechanical resistance toward Li-metal ingress" 로 예상 (p.8).

### 5.7 §3 토의 — 나머지 (p.8–9)

- 과잉 부피가 큰 황화물 · 염화물 → 침입 원자 자리 많음 → 분리 (segregation) 에너지 낮음 [126, 127] → "Speculatively ... might be the reason that their GBs do not largely affect the ionic conductivity ... However, the large excess volume may also facilitate metal deposition" (p.9).
- 탄성 에너지 γ_s = (2/3)ΩG [128]: LiCl · Na₃PS₄ 외에는 σ–Ω 가 선형이 아니고, 그 둘도 γ_s 가 σ 의 2–3 배 → 과잉 부피는 σ 의 지표로 믿을 수 없다 ([129]) (p.9). `Fig. 2` 에 LiCl 이 없다 (§14 ⑦).
- 간격 내 상태가 과잉 전자를 가둘 수 있고 띠 간격을 갑자기 줄인다 → 전자 전도에 즉시 영향 · LLZO 입계 띠 간격 감소 실측 [41] 과 연결 (p.9).

### 5.8 §4 결론 (p.9)

- 쌍정 입계는 과잉 에너지가 낮아 다결정 입계의 대표로 본다.
- 입계 W_ad < bulk W_f → 입계 = 균열 시작점.
- 산화물 (LLZO · NZSP) 의 취성이 Li/Na 유입 국소 압력 아래 균열을 만든다 → 입계 공학 · 도핑 · 비정질화.
- 입계 에너지와 과잉 부피 사이에 단순한 관계는 없다 · 압력 최적화로 입계 분포를 조절.
- 황 함유 SE 의 전자 성질은 산소계보다 덜 예민하다 · 입계 · 표면이 "localized donor or acceptor states" 를 만든다.
- "bulk properties alone are not sufficient".

---

## 6. 기전 종합 — 계산한 것 · 추론한 것 (관측 ↔ 해석 분리)

| 층위 | 내용 | 근거 |
|---|---|---|
| **계산값 (DFT 직접)** | γ · σ · W_ad · W_f (`Table S3` · `Table S4` 의 W) · Ω (`Fig. 2`) · ΔE_gap PBE (`Fig. 3` · `Fig. S11`) · 진공 기준 CBM/VBM (`Fig. 4`) · LLZO DOS/IPR (`Fig. S8`–`S10`) · bulk HSE06 띠 간격 · Ewald Σ-면 (`Fig. S1` · `S2`) | p.3–6 · SI |
| **문헌 입력을 섞은 파생값** | K_Ic (`Fig. 5` · E · ν 는 문헌 · 입계 E −50 % 는 LLZO 한 편에서 가져온 가정) · Boltzmann 개체수 (합성 온도에서 열역학 평형 가정 · 이원계 273 K) | p.3 · p.8 · SI §S5 · §S11 |
| **저자 해석 · 인과 주장** | "This trend is explained by the inductive effects of the polyanionic moieties" (p.3) · "possibly due to segregated Li₂S being 'stronger' than LiCl" (p.4) · "which explains the large extent of reduction of bandgap" (p.5) · "This is due to the high-grain boundary excess energy of LLZO" (p.7) · 입계가 "an obvious source of crack initiation" (p.8) · 취성이 "contributes to their cracking under local pressure exerted by Li/Na ingress" (p.9 · 초록) · 간격 내 상태가 "alter and possibly increase locally the availability of free electrons and holes" (초록) | 계산으로 검증하지 않음 — 균열 · 침투 · 전도도 계산 0 |
| **추측으로 밝힌 것** | 큰 과잉 부피 → 이온전도에 입계 영향 작음 ("Speculatively", p.9) · Li-rich LLZO 입계 = "natural Li-ion reservoir" (p.4) | 문장 자체가 유보형 |
| **검증 · 계산이 없는 처방** | 비정질화 · 다가 도핑 · S 과잉 합성 · 압력 최적화 · 입계 공학 | p.4 · p.7–9 |

**정리**: 이 논문이 실제로 보인 것은 **'쌍정 입계 모형의 W_ad 표'** 와 **'표면/입계 모형의 PBE 띠 간격 감소 표'** 다. 입계 균열이나 Li 침투, 전자 전도도는 모의하지 않았다. 균열 · 필라멘트 · 전도도로 잇는 말은 모두 해석이다.

---

## 7. 우리 DFT · 원장과의 대조 ★★ (`../our_dft_baseline.md` · [F] 요청문_03)

### 7a. 항목별 대조

| 항목 | 이 논문 | 우리 ([D] · [F]) | 차이 / 이유 |
|---|---|---|---|
| Li₆PS₅Cl 영률 E | 22.1 GPa · ν 0.37 — **이 논문이 계산한 값 아님**. PBEsol · Deng 2016 (SI [20]) 소환 [인쇄 `Table S4`] | comp1 E_VRH 22.06 GPa (relaxed-ion · [D]) | 숫자는 거의 같지만 **출처 · 범함수가 다르다**. '검증' 이나 '일치' 로 쓰지 않는다. 우리 ν 는 [D] 에 없다. |
| bulk 띠 간격 | HSE06 3.3 eV [인쇄 `Fig. 3`] · PBE bulk 값은 없음 | comp1 2.066 · modelc 2.099 eV (PBE fixed-occ nscf) | 범함수가 달라 비교할 수 없다 → 둘 다 'wide-gap' 수준으로만 쓴다. |
| 표면 · 입계의 띠 간격 감소 | 아지로다이트 표면 ≤ ≈1.85 eV · 입계 ≤ ≈0.85 eV (PBE ΔE) [판독 `Fig. 3`] | 표면 · 입계 전자 구조 계산 없음 ([D]) | 우리 PBE bulk 2.07 eV 에 이 ΔE 를 빼는 산수는 **하지 않는다**. 이 논문의 PBE bulk 값이 없고, 무질서 배열 · 셀이 다르다. 할 수 있는 말은 '우리 bulk 의 PBE 간격 (~2 eV) 이 표면 감소폭 (≈1.85 eV) 과 같은 크기라서 아지로다이트 표면이 PBE 에서 거의 닫힐 수 있다' 는 **가설** 까지다. |
| Li 에 대한 환원 | 아지로다이트 표면 CBM 6 개가 모두 Li 페르미 띠와 겹치거나 아래 → "likely to be reduced by metallic Li" [판독 `Fig. 4` · 인쇄 p.6] | 환원 한계 1.717 V (grand-potential · [D]) — 0 V (Li) 에서 불안정 | **방향이 같다** (둘 다 Li 에 불안정). 축이 다르다: 표면 띠 정렬 (반응 전자 준위) 대 bulk 분해 열역학. 수치로 비교하지 않는다. |
| Cl 풍부 · S 부족의 기계 영향 | S 부족 (Cl 풍부) 입계의 W_ad 가 S 풍부보다 낮다 (평균 0.41 대 0.74 [카드 산술 `Table S3`]) · 원문 해석 "Li₂S stronger than LiCl" | modelc (Cl 풍부): B₀ ↓ (26.23 → 21.71) · E_VRH ↑ (22.06 → 27.66) · ICOHP(Li–Cl) −1.86 → −2.10 ([D]) | **다른 양이다** (입계 분리 일 대 bulk 탄성 · 결합 적분). 우리 안에서도 B₀ 와 E_VRH 방향이 반대다 → 이 논문의 Cl-rich 입계 약화와 '같은 방향' 이라고 쓰지 않는다. |
| 벽개 에너지 (트랙 B) | Li₆PS₅Cl W_f = 0.43 J m⁻² (2γ(111) · 화학량론 최저) · 다른 화학량론 면 2γ = 0.68 (010) · 0.74 (110) [인쇄 / 카드 산술 `Table S3`] | 요청문_03 트랙 B '화학량론 벽개 0.37–0.47 J/m²' ([F]) | 0.43 은 **범위 안**이다. 범위는 최저 γ 면 한 개 수준이고, 다른 면은 1.6–1.7 배 높다. 범위 원 계산 (면 · 범함수 · 셀) 은 이 실행에서 못 봤다. |
| 입계 에너지 γ_GB | σ = 0.09–0.54 (11 행) · 화학량론 0.18–0.40 J m⁻² [인쇄 `Table S3`] | kim2024 γ_GB 6 종 ([F] · **값을 이 실행에서 받지 못함**) | 메인 세션이 6 개 값을 이 범위와 맞춘다. 이 논문 σ 는 쌍정 · PBE · 0 K · 아지로다이트 배열 [미확인] 이다. |
| 파괴 에너지 | W_ad 0.11–1.02 · W_f 0.43 J m⁻² (원자 · 가역) | song2025 펠릿 G_c 6.15 J m⁻² ([F]) | 6.15/0.43 = **14.3 배** · 6.15/0.11 = **56 배** · 6.15/1.02 = **6.0 배** [카드 산술]. 차이 = 소성 · 거칠기 · 미세균열 · 다결정 경로 · 측정법. 같은 양이 아니다. |
| 방법 (참고) | VASP 6.3.0 · PBE · PAW · 520 eV · k 격자 미기재 · vdW 없음 · 무질서 처리 미기재 | [D] 에 코드 · 차단 에너지 기재 없음 (Ea · D 는 MLIP-MD · 띠 간격 PBE) | 비교 불가 항목 — 메인 세션이 원장에서 맞춘다. |

### 7b. 🔑 층위를 갈라 쓴 결론 (보고서 · 원고용)

1. **같은 양으로 비교할 수 있는 것**: 화학량론 Li₆PS₅Cl 벽개 W_f (= 2γ_min) 0.43 J m⁻² 와 우리 트랙 B 0.37–0.47. 비교 조건: PBE · 0 K · 최저 γ 면 · 완화 표면. 범함수 · 무질서 배열 · 셀이 다르니 **'같은 크기 등급' 까지만** 쓴다.
2. **다른 양이라 비교하지 않는 것**: K_Ic (파생값 · 문헌 E) · 펠릿 G_c (거시) · 띠 간격 (범함수 다름).
3. **방향만 같은 것**: Li 에 대한 아지로다이트 불안정 (띠 정렬 대 grand-potential).
4. **입계 W_ad 는 모형 집합의 분포다.** 단일값이 아니다. Li₆PS₅Cl 0.11–1.02 이고, 11 개 중 6 개는 bulk W_f 보다 크다. 'Li₆PS₅Cl 입계 W_ad = 0.11' 처럼 최소값만 떼어 쓰면 원문의 하한 가정 (가장 약한 입계) 을 숨기게 된다.

### 7c. 우리가 계산으로 답할 수 있는 이 논문의 '추정' (제안 · 계산 안 함)

- **S/Cl 환경별 σ 의 방향 재현**:
  · 우리 grand-potential 상집합 (GG set) 으로 S 풍부 (Li₃PS₄ + S + LiCl) 와 S 부족 (Li₄P₂S₆ + Li₂S + LiCl) 꼭짓점의 μ(Li₂S) · μ(LiCl) 를 구한다.
  · 그 값으로 `Table S3` 의 Li₂S 과잉 모형 σ 순서를 재현할 수 있는지 본다 (§10 의 라벨 의문).
- **입계 W_ad 의 무질서 민감도**: 같은 (111) 쌍정을 S/Cl 배열 여러 개로 다시 계산한다 → W_ad 의 분포 폭을 구한다. 이 논문의 처리 방식은 [미확인] 이다.
- **견인력–분리 곡선**: 쌍정 (111) 을 단계적으로 벌려 (UBER 꼴) T_n,max · 특성 길이를 뽑는다 → DEM T_n,max · K_n 에 바로 쓰는 값이다. 이 논문에는 없다.
- **간격 내 준위**: 우리 표면/입계 모형의 PDOS 와 IPR 로 VBM · CBM 가까운 얕은 준위가 있는지 본다 → 원문은 LLZO 만 보였다.

---

## 8. DFT / 계산 방법 ★

- **code / version**: VASP 6.3.0 [인쇄 p.10]
- **functional + vdW**: GGA-PBE ([131]) · vdW 보정 언급 없음 [미확인] · bulk 띠 간격과 LLZO 표면 1 개는 HSE06 · DOS 범함수는 이름 없음 ("Except for the calculations of the density of states") [미확인]
- **pseudo / PAW**: PAW ([133, 134]) · 원자가 설정 [미확인]
- **k-points / ecut / supercell / nat**:
  · Γ 중심 "dense" 격자 (5 meV/atom 수렴) — 격자 숫자 [미확인]
  · 520 eV
  · 입계 모형 = 슬랩 2 배 화학식 단위 · 아지로다이트 92–554 원자 · 최대 LLZO (112) 924 원자 [카드 산술 `Table S3` 조성 합] · 조성이 슬랩인지 입계인지 [미확인]
  · 진공 ≥15 Å (슬랩)
- **수렴**: 에너지 10⁻⁵ eV · 힘 0.01 eV Å⁻¹ [인쇄 p.10]
- **DFT+U**: 언급 없음 [미확인]
- **AIMD / MLIP**: 없음 (0 K 정적)
- **무질서 처리**: Li₃YCl₆ 은 Li/공공 배열 몇 개를 비교했다 (SI p.12). **Li₆PS₅Cl · β-Li₃PS₄ · NZSP 는 기재 없음** [미확인]. 단일 배열로 읽히지만 확정할 수 없다.
- **특이사항**:
  · 표면 후보를 Ewald 에너지로 먼저 거른다 (최저만 DFT)
  · 입계 병진도 Ewald 40×40 격자로 찾는다 (τz 고정)
  · 슬랩 격자 bulk 고정 · 입계 모형은 z 만 완화
  · 비화학량론 μ 는 위상도 꼭짓점에서 (SI §S8)
  · 탄성 계수는 계산하지 않았다 (`Table S4` 문헌)

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리 활용 |
|---|---|---|
| 1a–c | 11 계 쌍정 입계의 W_ad (부채꼴 반지름) · Boltzmann 개체수 (폭) · W_f (초록 호). a 산화물 · 인산염 (눈금 2.0) · b 황화물 (1.0) · c 염화물 · 아지로다이트 (1.0 · Li₃YCl₆ 0.5 J m⁻²). Li₆PS₅Cl 은 초록 ≈0.43 · 막대 최대 ≈0.7 [판독] | 아지로다이트 W_ad 가 W_f 를 사이에 두고 퍼진 분포라는 그림 근거. 수치는 `Table S3` 로 쓴다 (극좌표 판독 오차 ±0.1). 눈금 넘는 값 (Li₂O 2.40 · Li₂S 1.62) 이 잘렸을 수 있다. |
| 2 | 입계 과잉 부피 Ω (0–4 Å) 대 σ (0–1.5 J m⁻²) · 7 계 · r_Li · r_Na 세로선. Li₆PS₅Cl Ω 0.7–1.6 Å · σ 0.18–0.40 [판독] | 압력 1 GPa × Ω 산수 (0.1 J m⁻²/Å) 로 열간 압축이 σ 를 얼마나 바꾸는지 가늠한다. NZSP · LLZO 기호가 같고 이원계는 빠졌다. |
| 3 | 표면 (파랑) · 입계 (주황) 의 PBE 띠 간격 변화 ΔE 바이올린 · 아래 글자 = bulk HSE06 간격. 아지로다이트 표면 ≤ ≈−1.85 · 입계 ≤ ≈−0.85 eV [판독] · bulk 3.3 eV [인쇄] | 아지로다이트가 산화물보다 덜 예민하다는 비교 근거. 우리 PBE 간격에 ΔE 를 더하는 산수는 하지 않는다 (PBE bulk 값 없음). |
| 4 | 표면 모형별 CBM/VBM (진공 = 0) 대 Li (−2.7 … −3.2) · Na (−2.5 … −2.9 eV) 페르미 띠. 아지로다이트 CBM −2.75 … −3.7 eV [판독] | 우리 환원 한계 (1.717 V) 와 **방향만** 같다 (Li 에 불안정). PBE 띠 정렬은 CBM 을 낮게 잡을 수 있다. |
| 5 | 추정 K_Ic (MPa√m) · 진한 = 가장 약한 입계 (W_ad^min · E/2) · 옅은 = bulk (W_f · E). Li₆PS₅Cl 0.04 / 0.10 [인쇄 그림 글자] | 요청문_03 이 지목한 그림. **비교 기준은 K 가 아니라 밑에 깔린 W (`Table S4`) 로 삼는다.** Li₂S · Na₂S 입계 막대는 E 반감 없이 계산돼 √2 배 높다 (§14 ①). |
| S1a,b | γ-Li₃PO₄ {012} 입계의 Σ-면 (τx, τy) — a Ewald · b DFT (z 0–≈7 meV/atom) · 골 위치가 같다 [판독] | 우리 W_ad 계산의 병진 탐색 근사 (Ewald 사전 탐색) 의 근거. 단 검증은 한 입계뿐이고, a 패널에 에너지 눈금이 없다. |
| S2 | γ-Li₃PO₄ (012) 슬랩 Ewald 대 {012} 입계 Ewald (상대값) · 거의 직선 · 기울기 ≈1.95 [판독] | 슬랩 최저 Ewald → 입계 최저 Ewald 선택 규칙의 근거 (다른 계는 확인 안 됨). |
| S3 | Wulff: LiCl · Li₂O · Li₂S · Na₂S · β/α-Na₃PS₄ | 이원 분해 산물의 주 면 (Li₂S (111) · LiCl (100)) — 우리 계면 모형의 면 선택 참고. |
| S4 | Wulff: Li₃PS₄ · Li₃PO₄ · LLZO · NZSP · **Li₆PS₅Cl S rich / Cl rich** | 아지로다이트 주 면 후보 ((111) · (021̄) · (130) · (010) · (110) · (111̄)). S-rich 모양에 화학량론 (111) 이 빠진 점은 확인해야 한다 (§14 ⑥). |
| S5 | Wulff: Li₃YCl₆ ((001) · (201) 긴 각기둥) | 참고만. |
| S6 | γ 대 σ (화학량론 모형) · W_ad = 0 · W_ad = γ 선 · 아지로다이트 3 점 (111) · (010) · (110) [판독 · 표와 일치] | 아지로다이트 (111) 은 σ > γ (W_ad < γ) 쪽에 있다 → 가장 약한 입계. |
| S7 | Li₃YCl₆–Li–Y–Cl₂ 위상도 (평형상 4) | μ 정하는 방식 예시 — 우리 GG 상집합과 같은 틀. |
| S8 | bulk LLZO DOS · IPR · 간격 ≈5.85 eV [판독] | IPR 플롯 양식 참고. |
| S9 | LLZO (001) Zr 끝 표면 DOS · IPR · 간격 내 고립 준위 7 개 (IPR 0.2–0.6) · 간격 ≈1.83 eV [판독] | 표면 국소 준위를 IPR 로 보이는 양식 — 우리 아지로다이트 표면에 적용할 후보. |
| S10 | LLZO {001} 입계 DOS · IPR · 간격 ≈4.55 eV · 위 끝 고립 준위 2 개 [판독] | 입계는 표면보다 간격 내 상태가 적다는 예. |
| S11 | 9 계 띠 간격 변화 대 과잉 에너지 (γ 또는 σ) · 고에너지 모형일수록 감소 큼 (LiCl · Na₂S 뚜렷) [판독] | 아지로다이트 · Li₃YCl₆ 패널이 없다 — 우리 계산으로 채울 빈칸. |
| Table S1 | 12 bulk 의 ICSD · 공간군 · 무질서 · Miller 수 · 표면/입계 수 (합 292) | 아지로다이트 ICSD 259200 · 31 모형. |
| Table S2 | 합성법 · 합성 온도 (Boltzmann T) | Li₆PS₅Cl T = 823 K. |
| Table S3 | 모든 대표 모형의 Miller · 조성 · σ · γ · W_ad · 화학량론/S 환경 | **이 편의 정본 숫자표.** 트랙 B · kim2024 대조는 이 표로 한다. |
| Table S4 | W_ad^min/W_f · E · ν (문헌 · 범함수) · K_Ic 입계/bulk | `Fig. 5` 의 원자료. E · ν 는 소환값이다. |

---

## 10. 비판 — 이 논문의 약한 곳 ★

1. **입계 = 180° twist 쌍정 하나.** 기울기 (tilt) · 비정합 · 일반 고각 입계가 없다. 고대칭 입방 구조 (rocksalt · antifluorite) 에서 저지수 축 둘레 180° 회전은 결정 대칭 조작과 같아질 수 있다. 그러면 '입계' 가 사실상 bulk 다. 실제로 σ ≈ 0 이거나 음수인 모형이 11 개다 [인쇄 `Table S3` · 개수 = 카드 산술 (메인 세션 12-06 고침: 옛 '8 개' 는 바로 뒤 목록 11 개와 어긋났다)]: Li₂O (110) −0.05 · (100) 0.01 · Li₂S (110) −0.01 · (100) 0.00 · β-Li₃PS₄ (001) −0.02 · β-Na₃PS₄ (110) −0.04 · (100) −0.00 · α-Na₃PS₄ (100) −0.00 · Na₂S (110) −0.01 · (100) −0.01 · LiCl (100) −0.07. 이 모형의 W_ad ≈ 2γ(그 면) 은 **bulk 벽개 값** 이다 (예: Li₂S (100) W_ad 1.62 = 2 × 0.81). `Fig. 1` 의 Boltzmann 폭은 바로 이 모형에 가장 큰 가중을 준다. **음의 σ (입계가 bulk 보다 안정)** 를 원문은 설명하지 않는다 (bulk 기준 에너지 · 재구성 · 수렴 문제 가능성 [카드 판단]).
2. **K_Ic 산수의 가정이 결과를 정한다.** 입계 E −50 % 는 LLZO Σ5 한 편 [109] 의 값인데 11 계 전부에 붙였다. 그래서 bulk/입계 비의 √2 가 자동으로 생긴다. 'bulk 가 입계의 약 2 배' (p.8) 는 계산 결과라기보다 가정의 산물에 가깝다. 게다가 Li₂S · Na₂S 는 그 가정조차 적용되지 않았다 (§14 ①).
3. **'상한/하한' 표지가 모순이다.** bulk 막대를 "estimated upper limits" 라 부르면서, 같은 쪽 (p.8) 에서 W_f 로 G_c 를 근사하면 측정 K_Ic 를 "underestimate" 한다고 인정한다. LLZO 0.56 과 실험 0.60 의 "excellent agreement" 도 다결정 실험값 분포 (0.44–1.63) 의 아래쪽과 맞은 것에 가깝다. 그 다음 문장 "thermodynamically stable GB (twin-type) set a lower bound" 는 bulk 값으로 입계를 말하는 비약이다.
4. **탄성 계수 · 강도는 계산하지 않았다.** E · ν 는 범함수가 서로 다른 문헌값의 혼합이다 (PBEsol · PBE · vdW-DF · Exp.). 입계 강성 · 견인력 · 이상 강도가 없어서 DEM 결합 법칙 세 매개변수 중 G_Ic 하나만 (그것도 가역 하한) 준다.
5. **Ewald 사전 거르기의 검증 범위가 좁다.** γ-Li₃PO₄ {012} 하나만 Σ-면을 DFT 와 비교했다 (`Fig. S1` 은 a 에 에너지 눈금이 없어 모양 비교만 된다). 슬랩 → 입계 선택 규칙 (`Fig. S2`) 도 같은 계 하나뿐이다. 공유 결합성이 강한 PS₄ 단위 · Li 무질서가 있는 아지로다이트에서 Ewald 최저 = DFT 최저인지는 확인되지 않았다.
6. **아지로다이트 무질서 처리가 없다.** `Table S1` 은 "disordered" 라고 적었지만 S/Cl 자리 배열 · Li 부분 점유를 어떻게 정했는지 없다. 입계 W_ad 는 배열에 민감할 수 있다 (우리 기준선: 무질서가 gap · 탄성을 흔든다, [D] 비교 시 주의).
7. **'S rich / S poor' 라벨의 열역학 방향이 불분명하다** [카드 추론 · 검증 필요]. S rich 모형은 모두 Li₂S 과잉이다 (§3a 분해). SI §S8 의 두 꼭짓점을 보면 μ(Li₂S) 는 Li₂S 와 평형인 S 부족 쪽에서 최대 (= E(Li₂S)) 다. 그러면 식 5 대로 Li₂S 과잉 입계의 σ 는 S 부족 환경에서 더 낮아야 한다. 본문 주장 (S 풍부 환경에서 S 풍부 입계 σ 가 낮음) 과 방향이 맞는지 원문만으로 확인할 수 없다. 원문이 μ_Li · μ_S · μ_Cl 를 원소별로 어떻게 넣었는지 적지 않았다.
8. **띠 정렬은 PBE 띠 가장자리로 했다.** PBE 는 띠 간격을 줄이면서 CBM 을 낮게 놓는 쪽으로 틀릴 수 있다 → Li 환원성을 과대평가할 수 있다. 실제로 NZSP 는 반대로 틀렸다 (원문 자인). `Fig. 3` 아래의 HSE06 숫자와 PBE 기준 ΔE 가 한 그림에 있어 독자가 더해 쓰기 쉽다.
9. **전자 구조 → 전도도 주장은 계산이 없다.** 아지로다이트 결함 준위 위치 · IPR 은 아예 없다 (LLZO 만). '간격 내 상태가 전자 · 정공 가용성을 늘린다' 는 결함 화학 (농도 · 페르미 준위) 계산 없이 한 말이다.
10. **Boltzmann 개체수의 전제.** 합성 온도에서 입계 분포가 열역학 평형이라는 전제다. 볼밀 · 냉간 압축 시료에는 맞지 않을 수 있다. 이원계 T = 273 K 는 근거가 없다. 원문 스스로 "insensitive to the synthesis temperature" (SI p.8) 라 했으니 T 선택의 영향은 작다는 뜻이기도 하다.
11. **그림 · 본문 정합성 문제.**
    · `Fig. 2` · `Fig. S6` 에서 NZSP 와 LLZO 가 같은 기호 (빨강 ▼) 라 구분이 안 된다.
    · LiCl 선형성을 `Fig. 2` 로 말하는데 LiCl 이 그림에 없다.
    · `Fig. S11` 에 아지로다이트가 없다.
    · `Fig. 1` 의 일부 값이 눈금을 넘는다.
12. **문장 수준 과장.**
    · "oxides ≫ sulfides > chlorides" (p.8) 는 입계 막대에서 LiCl 0.08 > Li₃PS₄ 0.05 · Li₆PS₅Cl 0.04 라 염화물 꼴찌가 아니다.
    · "ternary ... weaker than binary" (p.3) 는 W_ad^min 에서 Li₃PO₄ 0.54 > Li₂O 0.39 로 반례가 있다.
    · LLZO W_ad 가 Li₂O · Li₃PO₄ 보다 작다는 문장 (p.7) 은 최대값 기준일 때만 맞는다.

---

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

- **논문이 쓴 분석**:
  · Ewald 에너지 (pymatgen 계열로 보이는 [71] = Ong 2013 pymatgen 인용 · 도구 이름은 본문에 없음 [미확인])
  · Wulff 작도
  · 위상도 · 화학 퍼텐셜 (볼록 껍질 · 꼭짓점)
  · Boltzmann 가중 극좌표 그림
  · 진공 준위 띠 정렬 (계산 방식 · 정전 퍼텐셜 평균법 [미확인])
  · DOS · PDOS · IPR
  · 선형 탄성 파괴 K_Ic 산수
  · 그래프 도구 이름은 없다 [미확인].
- **수치화 · 기록**: 모든 대표 모형의 σ · γ · W_ad 를 `Table S3` 에, 계별 요약을 `Table S4` 에 표로 실었다. 자료는 GitHub 저장소 (내용 [미확인]).
- **이 digest 에서 우리가 한 일**:
  · 그림 16 장을 직접 봤다.
  · 판독: `Fig. 1` 부채꼴 · `Fig. 2` 점 · `Fig. 3` 바이올린 끝 · `Fig. 4` 막대 끝 · `Fig. S1`–`S2` · `Fig. S6` · `Fig. S8`–`S11` 의 특징점.
  · 카드 산술 4 가지:
    1. `Table S3` 전 행의 식 7 재검 (모두 ±0.01 안)
    2. `Table S4` 전 행의 식 2 재계산 (Li₂S · Na₂S 입계만 불일치)
    3. 아지로다이트 · LLZO · NZSP 조성 분해 (LLZO 본문 조성 = `Table S3` (001) 행 · NZSP (110) '비화학량론' 행 = 정확한 12 f.u.)
    4. R_pp · 트랙 B 배율
  · 표 4 장은 크롭으로 보지 않고 글 층으로 읽었다.

---

## 12. 적용 인사이트 ★

- ① **DEM G_Ic 하한 기준**:
  · Li₆PS₅Cl 결정 내부 (벽개) = **0.43 J m⁻²** · 입계 (쌍정 · 가역) = **0.11–1.02 J m⁻²** (중앙값 0.48 [카드 산술 · 11 행 정렬]).
  · 펠릿 G_c 6.15 J m⁻² (song2025 · [F]) 와의 **6–56 배 차이**는 원자 분리 일 밖의 소산 (소성 · 거칠기 · 미세균열 가지 · 측정 형상) 이다.
  · DEM 에 넣을 때 '원자값 × 보정 배율' 로 쓰려면 그 배율을 **보정 매개변수로 명시**해야 한다. 원자값을 바로 G_Ic 로 쓰면 결합이 1–2 자릿수 약해진다.
- ② **결합 법칙의 나머지 두 개 (K_n · T_n,max) 는 이 편에서 나오지 않는다.**
  · K_n: 문헌 E (22.1 GPa · 우리 E_VRH 22.06 GPa 와 같은 크기) 와 접촉 기하로 정한다. '입계 E 50 %' 는 아지로다이트 근거가 없다.
  · T_n,max: 견인력–분리 계산 (§7c) 을 따로 해야 한다.
- ③ **입계 · 입내 파괴 판별**:
  · R_pp < 0.5 를 넘는 아지로다이트 입계는 11 개 중 2 개뿐이다 ((111) · (320)).
  · '아지로다이트는 입계로 깨진다' 를 이 편으로 단정할 수 없다. 원문도 R_pp 를 아지로다이트에 적용하지 않았다.
  · 우리 DEM 에서 입계 결합 강도를 입내보다 낮게 둘지는 **이 분포 (W_ad/W_f 0.26–2.37)** 를 보고 정한다.
- ④ **면 선택**:
  · Wulff (`Fig. S4`) 는 아지로다이트 주 면으로 (111) (Cl 풍부) 과 (010) · (110) (S 풍부) 을 준다.
  · 화학량론 (111) 은 γ 최저 (0.22) 이면서 W_ad 최저 (0.11) 다 → 압분체에서 노출 · 접촉이 가장 흔할 면이 가장 약한 입계를 만든다는 **가설**. 우리 W_ad 계산 우선순위를 (111) 에 둘 근거가 된다.
- ⑤ **전자 축**: 아지로다이트 입계 ΔE (≈ −0.85 eV 이하) 는 산화물보다 작다. 그래도 PBE 기준 우리 bulk 간격 (~2 eV) 과 크기가 겹친다 → 표면/입계 PDOS · IPR 을 우리가 계산할 가치가 있다 (`Fig. S11` 의 빈칸).
- ⑥ **방법 차용**:
  · Ewald 로 병진 사전 탐색 (40×40) 후 DFT 완화 → 우리 W_ad 계산의 병진 자유도 처리에 쓸 수 있다.
  · 다만 아지로다이트에서 Ewald–DFT 일치를 한 번은 직접 검증해야 한다.

---

## 13. 인용 가능 문장 (영문 원문 · 쪽)

1. "by building a library of 590 surfaces and grain boundaries of 11 relevant solid electrolytes—including halides, oxides, and sulfides— their electronic, mechanical, and thermodynamic characteristics are linked to the functional properties of polycrystalline solid electrolytes." (p.1)
2. "It is found that the energy required to mechanically “separate” grain boundaries can be significantly lower than in the bulk region of materials, which can trigger preferential cracking of solid electrolyte particles in the grain boundary regions." (p.1)
3. "Extended defects of solid electrolytes introduce new electronic interfacial states within bandgaps of solid electrolytes." (p.1)
4. "this criterion is not strictly applicable to polycrystalline SEs, where Li filament propagation is still observed." (p.1)
5. "All slab models are charge-neutral and symmetric and do not present intrinsic electrical dipole moments." (p.2)
6. "In polyanion systems, such as Li3PS4 and NaSICON, all the PS4 3−, PO4 3−, and SiO4 4− moieties must be strictly preserved, which avoids alteration of the underlying chemistry of these SEs." (p.3)
7. "only representative surface models carrying the lowest classical Ewald energy were selected for subsequent GB construction." (p.3)
8. "Twinning-type GBs are formed by placing together one slab model of a selected Miller index (representing the bottom grain) and its mirror image along the cutting plane (as the top grain), with the exposed surfaces of the two grains in parallel." (p.3)
9. "Wf is twice the surface energy, γ of the stochiometric surface with the lowest γ (i.e., the most stable surface cut)." (p.3)
10. "For Li2S, LiCl, Li2O, and Na2S, we set T = 273 K." (p.3)
11. "in Li2S, the work of adhesion, Wad can be as low as 28% (≈0.2 J m−2) of its Wf (≈0.7 J m−2)." (p.3)
12. "This trend is explained by the inductive effects of the polyanionic moieties that weaken the Li(Na)–O(S) bonds." (p.3)
13. "The argyrodite Li6PS5Cl can be expressed as a 1:1:1 mixture of Li2S, LiCl, and Li3PS4." (p.4)
14. "We also found that the S-rich GBs have higher work of adhesion, Wad compared with S–poor grain boundaries, possibly due to segregated Li2S being “stronger” than LiCl in S–poor GBs." (p.4)
15. "Assuming 1 Gpa of applied pressure to a polycrystalline SE carrying an excess volume of ≈1.0 Å, an additional excess energy on the GB compared with the bulk can be estimated as 1.0 GPa × 1.0 Å = 0.1 J m−2." (p.4)
16. "In general, compared to GB models, the surfaces of SEs show a greater decrease in bandgaps from the respective bulk structures." (p.5)
17. "We recalculated the band structure of this surface model by HSE06 hybrid functional and the bandgap was only 1.8 eV." (p.5)
18. "The electronic structures of sulfides and thiophosphate materials appear less sensitive to the introduction of GB and surface defects compared to oxides and phosphates." (p.5)
19. "In contrast, deep defect levels that appear farther away from the band edges will form localized states that will negligibly affect the electronic conductivity of SEs." (p.5)
20. "Thiophosphates, chlorides, and as a mixture of chloride, thiophosphate, and sulfide, argyrodites are likely to be reduced by metallic Li." (p.6)
21. "NaSICON is thermodynamically unstable against Na metal, which Figure 4 does not correctly capture." (p.6–7)
22. "The work of adhesion, Wad, and other mechanical properties consolidated here provides an accurate set of parameters for the parametrization of continuum models to describe SEs." (p.7)
23. "this is probably incorrect as “the fracture toughness of the composite” will depend on the weakest link" (p.7)
24. "A simulation study on Al2O3 suggested that intergranular fracture is preferred when Rpp < 0.5." (p.7)
25. "In most derivations of Equation (2), √(1 − ν2) is omitted, as this value typically approaches unity." (p.7)
26. "Our computed value (≈ 0.56 MPa √m) appears to be in excellent agreement with previous experimental results of 0.60 MPa √m." (p.7)
27. "Therefore, thermodynamically stable GB (twin-type) set a lower bound on the spread of expected fracture toughness, KIc." (p.7)
28. "linear-elastic measures of cleavage energy, Wf and work of adhesion, Wad can be a conservative, but safe approximation to evaluate the strength of solid-state electrolytes instead of Gc." (p.8)
29. "Although using the computed cleavage energy, Wf to approximate the Gc tends to underestimate measured values of the KIc fracture toughness of SEs, it is still informative to extend the estimation of KIc to all the SE materials investigated in this work." (p.8)
30. "where the critical energy release rates, Gcs of Equation (2) are estimated by the minimum value of work of adhesion, Wad while assuming a 50% reduction of the SE Young’s modulus." (p.8)
31. "Argyrodite Li6PS5Cl possesses the smallest fracture toughness of GBs, while Li3YCl6 shows the smallest bulk fracture toughness among all SEs considered." (p.8)
32. "In general, the fracture toughness of bulks is approximately twice that of GBs." (p.8)
33. "Speculatively, the large excess volumes observed for halide and thiophosphate SEs might be the reason that their GBs do not largely affect the ionic conductivity of these SEs." (p.9)
34. "There is not a simple relationship between grain boundary energy and excess volume." (p.9)
35. "This analysis suggests that bulk properties alone are not sufficient for a complete assessment and engineering of solid electrolyte materials." (p.9)
36. "Except for the calculations of the density of states, all the density functional theory (DFT) calculations were performed using the generalized gradient approximation" (p.10)
37. "In GB models, the z (non-periodic) direction of the model was relaxed, while for slab models, all the lattice parameters were fixed to their respective bulk values. A vacuum of at least 15 Å was employed in the surface models." (p.10)
38. "Here, we only explore the case that θ = 180°, which ensures that there is no area mismatch between the grains." (SI p.3)
39. "Using a fixed τz we found the optimal in-plane translation by searching through a dense grid (40 × 40 mesh of [τx, τy]), and calculated Σ-surface using the electrostatic Ewald energy of each GB model." (SI p.4)
40. "From our calculation, most of GBs possess relatively low excess energy (< 50 meV/atom) compared to their respective bulk" (SI p.5)
41. "Note that the relative distribution of GBs is insensitive to the synthesis temperature." (SI p.8)
42. "High-energy surfaces don’t necessarily correspond to high-energy GBs." (SI p.11)

**랩 표기 초안 (우리 원고용 · 한국어)**:
- "PBE 쌍정 입계 모형에서 Li₆PS₅Cl 의 벽개 에너지는 0.43 J m⁻², 입계 분리 일은 0.11–1.02 J m⁻² 이다 (Xie 2024, Table S3–S4). 이는 0 K 가역 분리 일이며 거시 G_c 와 같은 양이 아니다."
- "Xie 2024 의 K_Ic (Li₆PS₅Cl 입계 0.038 MPa√m) 는 문헌 E 와 '입계 E 50 %' 가정을 넣은 파생값이다."

---

## 14. 주의 / 한계 (인용 규율 · 원문 내부 불일치)

**인용 규율**
- K_Ic 를 인용할 때는 반드시 '문헌 E · ν + 입계 E 50 % 가정 + G_c = 가역 분리 일' 을 함께 적는다. 'DFT 가 계산한 파괴 인성' 이라고 쓰지 않는다.
- '아지로다이트 입계 W_ad = 0.11' 만 떼어 쓰지 않는다 → '11 모형 중 최소 (화학량론 (111))' 를 붙인다.
- 띠 간격 변화는 PBE ΔE 이고, `Fig. 3` 아래 숫자 (HSE06) 와 더하지 않는다.
- E 22.1 GPa 는 이 논문의 계산이 아니다 (PBEsol · Deng 2016).

**원문 내부 불일치 (확인한 산술과 함께)**
1. **`Fig. 5` · `Table S4` 의 Li₂S · Na₂S 입계 K_Ic 는 'E 50 % 감소' 와 맞지 않는다.**
   · Li₂S: √(40.8×10⁹ × 0.19 / 0.9639) = 0.090 MPa√m 인데 표는 0.127. 0.127 은 √(81.6×10⁹ × 0.19 / 0.9639) = 0.127 (E 를 줄이지 않은 값).
   · Na₂S: √(23.1×10⁹ × 0.17 / 0.9375) = 0.065 인데 표는 0.090 (E 를 줄이지 않으면 0.090–0.092).
   · 다른 10 행 (LiCl 포함) 은 E/2 로 ±0.001 안에서 재현된다 [카드 산술].
2. **LLZO 입계 지수 표기.** 본문 p.4 는 σ 최저 (0.6) 입계를 "{111̄}" (막대 = 셋째 자리 · 메인 세션 12-06 쪽 그림 확인 · 글 층에서는 깨짐) 로 부르고 조성을 "28 Li₇La₃Zr₂O₁₂ + 2 La₂O₃ + 14 Li₂O" 로 적었다. 이 합 = Li₂₂₄La₈₈Zr₅₆O₃₅₆ [카드 산술] 으로 **`Table S3` 의 (001) 행 (σ 0.63 · False)** 과 원자 단위까지 같다. `Table S1` 의 LLZO Miller 지수 7 개 = `Table S3` 의 7 행 (001 · 100 · 101 · 110 · 201 · 112 · 301) 이고, {111} 계열은 없다. SI p.8 도 "most accessible {001}" 라고 쓴다.
3. **LLZO Miller 상한.** 본문 p.2–3 은 LLZO 를 Miller ≤2 로 했다고 하지만 `Table S3` 에 (301) 이 있다.
4. **NaSICON 범위.**
   · 본문 p.4: γ 0.9–1.5 · W_ad 0.9–1.8 · 화학량론 σ 0.1–0.5 · 비화학량론 σ 0.9–1.5.
   · `Table S3`: γ 0.73–1.29 (0.73 · 0.87 · 0.88 이 0.9 미만) · W_ad 0.79–1.66 (`Table S4` W_ad^min 0.79) · 화학량론 (100) σ 0.93 · 비화학량론 (110) σ 0.12.
   · 그런데 (110) 의 조성 Na₃₆Zr₂₄Si₂₄P₁₂O₁₄₄ = **정확히 12 Na₃Zr₂Si₂PO₁₂** [카드 산술] 인데 'False (비화학량론)' 로 표시돼 있다.
5. **아지로다이트 S 환경 σ.** 본문 p.4 는 "{111̄} ... ≈0.23 J m⁻² in an S-rich environment, and ≈0.57 J m⁻² in an S-poor environment" 라고 했다. `Table S3` 의 (111̄) 두 행은 S poor 0.21 · S rich 0.33 으로, 숫자도 순서도 다르다. 0.23 은 (130) S rich 행과 같다.
   · (메인 세션 12-06 보탬) 본문 두 숫자는 **같은 S-rich (111̄) 입계 하나**를 두 환경에서 잰 값이고, 표의 두 행은 **서로 다른 두 모형** (S poor Li₄₄P₆S₃₂Cl₁₀ · S rich Li₅₂P₆S₃₆Cl₁₀) 이다. SI §S8 (SI p.12) 은 S 부족 입계를 S 부족 꼭짓점, S-rich 입계를 S 풍부 꼭짓점의 μ 로 잡는다고 적었다 → 본문 0.23 (S-rich 입계 · S 풍부 환경) 이 표 S rich 0.33 과 대응해야 하므로 **불일치는 남는다**. 본문 0.57 (같은 S-rich 입계 · S 부족 환경) 은 표에 대응 행이 없고, 표 S poor 0.21 과 짝지으면 다른 모형끼리의 비교가 된다.
6. **Wulff 대 표 (아지로다이트 S rich).** `Fig. S4` 의 S-rich 모양에는 (010) (γ 0.34) · (110) (0.37) 이 있는데, 화학량론 (111) (γ 0.22 · 아지로다이트 최저 · μ 무관) 이 없다. Wulff 작도에서 최저 γ 면은 빠질 수 없다 [카드 판단]. Cl-rich 모양에는 (111) 이 있다.
7. **`Fig. 2` 대 본문.** p.9 는 "Except for the linear behavior of LiCl and Na₃PS₄ ... (Figure 2)" 라고 했는데 `Fig. 2` 범례에 LiCl 이 없다 (7 계 · 이원계 전무).
8. **모형 수.** `Table S1` 의 "GBs" 열 합 = 292 [카드 산술]. 표면 수를 같다고 치면 584 이고 초록 · 결론의 **590** 과 6 개가 어긋난다. 표면이 따로 몇 개인지 원문에 없다.
9. **IPR 식.** 본문 p.5 · SI p.13 의 식은 IPR = N·Σp_i²/(Σp_i)² 다. 이 식이면 완전 국소 상태 = N, 균일 상태 = 1 이다 [카드 산술]. 그런데 본문은 "localized ... = 1.0 ... unlocalized ... = 1/N" 라고 했고, `Fig. S8`–`S10` 의 IPR 축도 10⁻² … 10⁰ 이다. 그림 값은 N 이 없는 정의 (Σp²/(Σp)²) 로 읽힌다.
10. **α-Na₃PS₄ W_f.** `Table S4` 는 0.40 인데, `Table S3` 에 보이는 α 상 γ 최소는 0.23 ((101)) → 2γ = 0.46. `Table S3` 는 "representative" 이고 `Table S1` 의 α 상 모형은 19 개라서, 실리지 않은 면 (γ ≈0.20) 일 수도 있다 → **재현 불가로만** 적는다. LLZO (2 × 0.93 = 1.86 대 1.81) · NZSP (2 × 0.73 = 1.46 대 1.43) 도 같은 사정이다.
11. **문장 내 모순.** bulk K_Ic 를 "upper limits" (p.8) 라 부르면서 같은 쪽에서 측정값을 "underestimate" 한다고 인정한다. LiCl 은 `Fig. 5` 에서 bulk 0.10 > 입계 0.08 인데, W_ad^min 0.24 > W_f 0.17 이라 E 반감이 없으면 입계가 더 질기다 (E/2 효과만으로 역전).
12. **SI 자유도 문장.** "nine degrees of freedom: five macroscopic ... and four microscopic" 바로 다음에 "The nine macroscopic parameters are:" 라고 적었다 (SI p.3).
13. **기타.**
    · 교신 전자우편이 본문과 SI 에서 다르다.
    · 본문 참고문헌 [20] 과 [116] 이 같은 논문이다 (K. J. Kim … J. L. M. Rupp, *Adv. Energy Mater.* 2021, 11, 2002689).
    · SI 에서 '식 1' 이 두 번 다른 뜻으로 쓰였다 (화학 퍼텐셜 연립식 · IPR).
    · `Table S2` 의 Li₆PS₅Cl 합성법 "ball milling" 에 823 K 를 붙였다 (실제로는 열처리 온도로 보임 [카드 판단]).

**남은 [미확인]**
- k 점 격자
- vdW · DFT+U · 스핀
- 아지로다이트 무질서 배열
- PBE bulk 띠 간격 숫자
- DOS 범함수
- 입계 셀 진공 여부
- 'Formula' 가 슬랩인지 입계인지
- CSL Σ
- 저장소 내용
- `Fig. 1` 눈금 초과값 처리
- `Fig. S2` 의 보이는 점 수 (≈60) 와 336 의 관계

---

## 15. 기법 용어 미니사전

- **표면 에너지 γ** (식 3): 슬랩을 bulk 에서 잘라낼 때 표면 단위 면적당 드는 에너지. 비화학량론이면 Σ Δn_i μ_i 로 보정한다.
- **입계 과잉 에너지 σ** (식 5): 입계 단위 면적당 bulk 대비 남는 에너지 (= γ_GB). 음수면 '입계' 가 bulk 보다 안정 → 모형 · 기준 점검 대상.
- **입계 분리 일 W_ad** (식 7): 입계를 무한히 떨어진 두 표면으로 가르는 가역 일 = 2γ − σ. 원문 이름은 work of adhesion, 우리 용어로는 W_sep 에 해당한다.
- **벽개 에너지 W_f** (식 4): bulk 를 갈라 같은 표면 두 개를 만드는 일 = 2γ_min (화학량론). Griffith 의 G_c = 2γ_s 와 같은 양이다.
- **형성 에너지 E_f** (식 6): σ 를 원자당으로 바꾼 값. Boltzmann 가중 p ∝ exp(−E_f/kT) 에 쓴다.
- **과잉 부피 Ω** (식 1 · BFV): 입계에서 법선 방향 길이가 bulk 대비 늘어난 양 (부피/면적 → Å).
- **쌍정 · pure twist 입계**: 같은 면의 두 결정을 법선 축 둘레로 180° 돌려 붙인 입계. 면적 불일치가 없고 계산이 싸다. 고대칭 구조에서는 bulk 와 같아질 수 있다.
- **Σ-surface (이 논문의 용법)**: 두 결정의 면내 강체 병진 (τx, τy) 에 대한 에너지면 (= γ-surface). CSL 의 Σ 값과 다르다.
- **Ewald 에너지**: 점전하 정전 에너지. 이온 결정 슬랩 · 입계 후보를 빠르게 줄 세우는 데 쓴다.
- **Wulff 작도**: γ(면) 으로 평형 결정 모양을 그린다. 최저 γ 면이 가장 넓게 나온다.
- **화학 퍼텐셜 꼭짓점**: 위상도에서 목표상과 평형인 상 집합이 정하는 μ_i 조합 (S 풍부 · S 부족 환경).
- **IPR (역 참여비)**: 고유상태가 원자 몇 개에 몰려 있는지 나타내는 수. 정의에 따라 국소 1 · 균일 1/N (N 이 없는 정의).
- **진공 준위 띠 정렬**: 슬랩의 진공 정전 퍼텐셜을 0 으로 놓고 CBM (전자친화도) · VBM (이온화 에너지) 을 금속 페르미 준위 (−일함수) 와 견준다.
- **HSE06**: 혼성 범함수. PBE 보다 띠 간격이 현실에 가깝다.
- **K_Ic · G_c** (식 2): mode I 파괴 인성 = √(E·G_c/(1−ν²)) · 임계 에너지 해방률.
- **R_pp**: W_ad/W_f. 작을수록 입계 파괴 쪽 (Al₂O₃ 모사에서 <0.5).
- **입계 (intergranular) · 입내 (transgranular) 파괴**: 균열이 입계를 따라가는가, 결정을 가로지르는가.

---

## 16. 인용 카드 · 요청문에 돌려줄 답 (남의 카드는 고치지 않았다 · 메인 세션이 반영)

- **요청문_03 (W_ad · 트랙 B) 에 — "`Fig. 5` 를 원자 입계 비교 기준으로 쓸 수 있나"**:
  1. 비교 기준은 `Fig. 5` 의 K_Ic 가 아니라 **그 밑에 있는 에너지 (J m⁻²)** 여야 한다. Li₆PS₅Cl W_f 0.43 · W_ad^min 0.11 (`Table S4`) · 모형별 W_ad 0.11–1.02 · σ 0.09–0.54 (`Table S3`).
  2. K_Ic 에는 문헌 E (22.1 GPa PBEsol) 와 '입계 E 50 %' 가정이 들어 있다. Li₂S · Na₂S 막대는 그 가정과도 안 맞는다 (§14 ①).
  3. 트랙 B 화학량론 벽개 0.37–0.47 과 이 편 W_f 0.43 은 같은 양이고 범위 안이다. 다만 원 계산의 면 · 범함수 · 무질서 배열이 같은지는 메인 세션이 원장으로 확인한다.
  4. kim2024 γ_GB 6 종과의 대조는 이 편 σ 열 (`Table S3` 아지로다이트 11 행) 로 한다. 값이 이 실행에 오지 않았다.
  5. song2025 펠릿 G_c 6.15 J m⁻² 와는 다른 양이다 (배율 6–56).
- **이 편을 인용한 litdb 카드 · 이 편이 인용한 litdb 카드**: 이 실행은 다른 digest · INDEX 를 볼 수 없어 찾지 못했다 → 메인 세션이 DOI `10.1002/aenm.202304230` 와 참고문헌 [30] (Ning 2023 *Nature*) · [33] (Ning 2021 *Nat. Mater.*) · [41] (Liu 2021 *Nat. Mater.*) · [42] (Kalnaus 2023 *Science*) · [53] (Kraft 2017 *JACS*) · [86] (D'Amore 2022 *PCCP*) · [99] (Wang 2022 *JMCA*) · [109] (Yu & Siegel 2018 *ACS AMI*) 로 grep 한다.
  → 메인 세션 12-06 (반입 전 정본 `papers/` 774 장 · 글 파일 grep): **이 편을 인용한 카드 0** (DOI 는 `INDEX.md` '시트: DFT 관련' 11.0 행 · 12-06 목록에만). **이 편이 인용한 논문 중 같은 논문 카드가 있는 것 8 편** = [6] `famprikis2019_fundamentals_inorganic_sse` · [10] `kasemchainan2019_critical_stripping_current_dendrite_on_plating` · [20]=[116] `kim2021_review_oxide_sulfide_se_interfaces` · [42] `kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review` · [53] `kraft2017_lattice_polarizability_argyrodite_Li6PS5X` · [86] `damore2022_lpscl_symmetry_breaking_surface_energy_wulff_pbe0` · [99] `wang2022_resistive_decomposing_interfaces_se_alkali_metal` · SI [20] `deng2016_elastic_superionic_electrolytes_dft` (`Table S4` E · ν 의 출처 — 그 카드의 Li₆PS₅Cl E 22.1 · ν 0.37 과 같음). [30] · [33] · [41] · [109] · [111] 은 같은 논문 카드 없음 (`sharafi2017_…` 카드는 *Chem. Mater.* 젖음 논문 = [111] 아님). 남의 카드는 고치지 않았다 (12-01 선례).

<!-- 끝 보고
slug: xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes
크롭 20 장 (본 것 16 / 안 본 것 4) — 본 것 = 본문 Fig. 1–5 + SI Fig. S1–S11 전부 · 안 본 것 = Table S1–S4 크롭 (표라서 SI 글 층 + 쪽 그림으로 읽음)
핵심 값:
  · Li₆PS₅Cl W_f 0.43 J m⁻² · W_ad^min 0.11 (화학량론 (111)) · W_ad 0.11–1.02 · σ 0.09–0.54 (Table S3 · S4)
  · K_Ic 입계 0.038 / bulk 0.105 MPa√m (E 22.1 GPa PBEsol 소환 · 입계 E 50 % 가정)
  · bulk HSE06 띠 간격 3.3 eV · 표면 ΔE(PBE) ≈ −1.85 · 입계 ≈ −0.85 eV [판독]
원문 내부 불일치:
  ① Fig. 5/Table S4 Li₂S · Na₂S 입계 K_Ic 가 E 반감 없이 계산됨 (재계산 0.090 · 0.065 대 인쇄 0.127 · 0.090)
  ② LLZO σ 최저 입계를 본문은 {111̄} (메인 세션 12-06 쪽 그림 확인) 이라 하나 조성 (28 LLZO + 2 La₂O₃ + 14 Li₂O = Li₂₂₄La₈₈Zr₅₆O₃₅₆) 이 Table S3 (001) 행과 같음
  ③ LLZO Miller ≤2 라면서 (301) 존재
  ④ NZSP 본문 범위 ↔ Table S3 불일치 · (110) 조성이 정확한 12 f.u. 인데 'False'
  ⑤ 아지로다이트 (111̄) S 환경 σ (본문 0.23/0.57 ↔ 표 0.33/0.21)
  ⑥ S-rich Wulff 에 화학량론 (111) 누락
  ⑦ Fig. 2 에 없는 LiCl 을 본문이 Fig. 2 로 논함
  ⑧ 모형 수 292 (×2 = 584) ↔ 590
  ⑨ IPR 식 (N 곱함) ↔ 극한 · 그림 축
  ⑩ α-Na₃PS₄ · LLZO · NZSP W_f 가 Table S3 대표 행으로 재현 안 됨 (표 범위 문제일 수 있음)
남은 [미확인]: k 점 격자 · vdW/U/스핀 · 아지로다이트 무질서 배열 · PBE bulk 띠 간격 · DOS 범함수 · GitHub 저장소 내용
못 한 것:
  · GitHub 저장소 열람
  · talks 대기열 확인 · 다른 digest 와의 교차 인용 확인
  · kim2024 γ_GB 6 종 대조 (값 미수신) (→ 메인 세션 12-06: `comparison_vs_ours_DEM.md` §I-37 에 대조)
  · Table S3 크롭이 p.11 을 담았는지 확인 (→ 메인 세션 12-06: p.10 만 담았다 → 다음 쪽을 이어 붙여 다시 자름)
INDEX 행 제안: | xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes | [외부] Xie · Canepa AEM 2024 — 11 SE (Li₆PS₅Cl 포함) 표면 · 쌍정 입계 '590' PBE 모형: γ · σ · W_ad · W_f · Ω · ΔE_gap · 띠 정렬 · K_Ic (문헌 E) — LPSC W_f 0.43 · W_ad 0.11–1.02 J m⁻² · 입계 K_Ic 최저 0.038 MPa√m · Fig. 5 Li₂S/Na₂S 산수 불일치 | DFT | ✅ |
comparison_vs_ours 에 넣을 점:
  · C 기계: LPSC 화학량론 벽개 W_f 0.43 J m⁻² (PBE · 0 K) 가 트랙 B 0.37–0.47 범위 안 / 입계 W_ad 는 0.11–1.02 분포 (11 중 6 이 W_f 초과) / 펠릿 G_c 6.15 와 6–56 배 차 — 같은 양 아님 / 이 편 E 22.1 GPa 는 PBEsol 소환값이라 우리 E_VRH 22.06 과 '일치' 로 쓰지 않음
  · D 전자: 아지로다이트 표면 · 입계 PBE ΔE (≈ −1.85 / −0.85 eV) — 우리 bulk PBE 간격과 범함수 다르니 산수 금지 · 'wide-gap' 수준
  · B 환원: Fig. 4 띠 정렬로 아지로다이트가 Li 에 환원 가능 — 우리 환원 한계 1.717 V 와 방향만 같음 (축 다름)
-->
