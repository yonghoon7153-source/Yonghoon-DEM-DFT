<!-- digest 2026-12-21 · 듀엣 litdb-curator (Zn 트랙 1 순위 6 번 · status.tsv 열쇠 Zn-6 · 정독 272)
     원문 = 본문 8 쪽 (PDF p.1–8 = 인쇄 2500223 (1 of 8)–(8 of 8) · 쪽 번호가 같아 이하 'p.' 하나로 적는다) + SI 16 쪽 (이하 'SI p.' · SI 의 인쇄 쪽 번호 = PDF 쪽 번호).
     본 그림 (크롭 PNG 를 Read 로 직접 열어 봄): fig_1 – fig_5 · fig_S1 – fig_S22 · tab_S1 전부 + 판독용 고해상도 부분 렌더 (Fig. 2b · 3b–d · 4d–f · 5c–d · S9 250–300 dpi). 안 본 그림 = 없음.
     다시 자른 것 16 (전부 SI · 도구 크롭에 SI 쪽 머리 로고 'WILEY-VCH' 가 섞였거나 축 제목 · 캡션이 잘림): S3 · S4 · S5 · S6 · S8 · S9 · S10 · S12 · S14 · S15 · S16 · S17 · S18 · S20 · S21 · S22.
     손 크롭 17: 근거 문단 (txt_*) — 전부 열어 보고 위 · 아래 이웃 줄이 섞이거나 글자가 잘린 것을 세 번 고쳐 다시 자름. 번호 붙은 식은 원문에 없다 (Randles–Sevcik · Tafel 은 이름만).
     DFT 좌표 · 입력 파일은 SI 에 없다. 숫자 표지: [인쇄] 원문 글 · [판독] 그림에서 읽음 (= figure-read ≈) · [카드 산술] 식을 같이 적은 재계산 · [카드 해석] 원문이 말하지 않은 이 카드의 읽기 · [미확인] 받은 자료에 없음. -->

# Polar-Nonpolar Synergy Toward High-Performance Aqueous Zinc–Iodine Batteries — Zhu, Guan, Zhang, … Ma\*, Sun\* (*Small* 2025)

> slug `zhu2025_polar_nonpolar_zno_coated_gf_separator_porous_carbon_iodine_host_zn_i2` · DOI `10.1002/smll.202500223` · type `mixed` (실험 주 · 주기 상자 DFT 한 그림) · PDF `litdb/inbox/zhu2025_polar_nonpolar_zno_coated_gf_separator_porous_carbon_iodine_host_zn_i2.pdf` (+ `…_SI.pdf`) · digested `2026-12-21` · status ✅
> 축: **Zn 배터리** (topics.json 태그 `Zn-battery` · `INDEX_ZN.md` · `comparison_vs_ours_Zn.md`) · 트랙 허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` (채정 원고 · 그 원고의 1저자 = 채정 — 이 논문 1저자는 Lingfeng Zhu)
> elements: Zn, O, C, N, I, (Co — SI 합성법에만) · methods: DFT (CP2K · PBE-D3(BJ) · GTH · 기판 = 탄소 토막 · ZnO 덩어리), UV–vis, XPS, XRD, SEM/TEM/EDS, BET, TGA, 접촉각, 전기화학 (율속 · 장기 · CV · Tafel · EIS · Randles–Sevcik), H 셀 투과
> 작성: 듀엣 세션 (Zn-6) 2026-12-21 · 원문 PDF 직접 대조 · 문헌 수치는 소환값 — 우리 값 (아직 없음) 과 섞지 않는다

## 0. 읽는 목적 — 이 논문에서 가져올 것 (채정 요청 PPT 6 번 · '다공 탄소 · ZnO 에 I₂ · I₃⁻ 흡착')

| 질문 (Zn 트랙 요청) | 원문이 주는 것 | 위치 · 표지 |
|---|---|---|
| 이 업로드가 요청의 6 번 (10.1002/smll.202500223 · Small · 다공 탄소 · ZnO 에 I₂ · I₃⁻ 흡착) 인가? | **맞다.** 첫 쪽 ORCID 줄의 DOI `10.1002/smll.202500223` · 꼬리 *Small* 2025, **21**, 2500223 (13 호 · Research Article · CC BY-NC-ND · 2025-01-06 접수 · 02-08 수정 · 02-21 온라인). SI 제목 · 저자 같음. | p.1 · p.7 |
| 흡착 에너지는 무엇을 계산한 값인가? | **정의식이 없다.** 글: "the adsorption energy (Ea) of I₂ on the polar ZnO and nonpolar PC were −0.63 and −0.61 eV … for the I₃⁻ species, ZnO still shows an adsorption energy (−1.09 eV), while the adsorption energy of PC is 2.50 eV". 부호는 음수 = 흡착 (관례 E_ads = E(복합) − E(기판) − E(흡착종) 로 읽힘 [카드 해석]). | p.3 (txt_p3_dft…) · SI p.9 Fig. S9 |
| 범함수 · 기저 · ECP · 분산 · 용매는? | **CP2K 2024.1 · PBE · DZVP-MOLOPT-SR-GTH (GTH 의사퍼텐셜 = 사실상 Zn · I 의 ECP 역할 [카드 해석]) · D3(BJ)** ("DFT3 and BJ-damping" — D3 의 오기로 읽음). **용매 모형 · 전하 처리 · 컷오프 · k 점 · 상자 크기 · 수렴 = 없음.** | SI p.4 (txt_SI_p4…) |
| 기판 모형은? | 글에 **없음**. Fig. S9 그림으로만: **PC = 탄소 고리 4–5 개짜리 평면 토막 (H 없음 · 끝 C 가 튀어나옴)** · **ZnO = Zn·O 몇 개의 작은 덩어리 (주름진 고리 꼴 · 끝 O 매달림)** — 둘 다 **주기 상자 (기울어진 셀) 안의 고립 조각**이지 슬랩이 아니다 [판독]. | Fig. S9 [판독] |
| 반응식 · 기준 상태 · 전하는? | **없음.** I₃⁻ 를 음이온 (−1) 으로 계산했는지 · 중성 I₃ 로 했는지 · 상자 전하 보정 · 기준 I₂ (기체 분자?) 모두 원문에 없다. PC 위 I₃⁻ **+2.50 eV** 는 이완된 흡착 구조에서는 나오기 어려운 크기다 (§3c). | p.3 · SI p.4 |
| ESP · NEB · MD · 분광 계산은? | **모두 없음.** 차단은 H 셀 실험 + UV–vis (Fig. 5) 와 '극성-극성 힘' 설명뿐. IR · Raman 측정도 **없음** (I₃⁻ 는 UV–vis ≈288 · ≈350 nm 로만 봄). | Fig. 2b · 5c–d |
| 실험 쪽 핵심 수치는? | PC SSA 1174.3 → PC/I₂ 109.7 m² g⁻¹ · I₂ 66 wt% · ZnO@GF 두께 128 µm (GF 82) · 율속 209.9 → 102.9 mAh g⁻¹ (0.1 → 5.0 A g⁻¹) · 0.5 A g⁻¹ 2600 회 97.5 mAh g⁻¹ · CV ΔE 0.06 ↔ 0.11 V · Rct 58.0 ↔ 90.0 Ω. | §4 |

**판정 (이 카드의 한 줄 결론)** — 이 논문의 DFT 는 **정의식 · 전하 · 용매 · 기판 크기가 없는 한 그림 (Fig. S9)** 이고, 핵심 대비 (I₃⁻: ZnO −1.09 ↔ PC +2.50 eV) 는 **중성 탄소 토막 위의 음이온** 과 **극성 산화물 덩어리 위의 음이온** 을 견준 것이라 '극성 ↔ 비극성' 보다 **전하 처리 · 기판 크기 · 이완 여부**가 값을 정했을 가능성이 크다. 중성 I₂ 는 ZnO −0.63 ↔ PC −0.61 eV 로 **사실상 같다** (차 0.02 eV · 원문도 '둘 다 강하다' 로 읽음). 가져올 것은 값이 아니라 **(i) CP2K · PBE-D3(BJ) · MOLOPT-GTH 라는 주기 상자 방법의 문헌 비교 점 (ii) 음이온 흡착을 중성 기판에서 계산할 때 기준 · 전하를 안 적으면 생기는 함정 (iii) 채정 실험과 같은 꼴 (H 셀 · UV–vis · 분리막 코팅 두께 · 접촉각 · 율속 · CV · EIS) 의 비교 숫자 (조건 같이)** 다.

## 1. 한 줄 요약

ZIF-8 을 공기 중 400 °C 에서 태워 얻은 ZnO 나노입자 (≈120 nm 입방 껍데기) 를 Super P · CMC 와 7 : 2 : 1 로 섞어 유리섬유 (GF) 분리막 한쪽에 담금 코팅하고 (ZnO@GF · 128 µm), 상용 다공 탄소 (PC · 1174 m² g⁻¹) 에 I₂ 를 66 wt% 녹여 넣은 양극과 짝지으면, 율속 (0.1 → 5.0 A g⁻¹ 에서 209.9 → 102.9 mAh g⁻¹ ↔ GF 178.1 → 58.3) 과 0.5 A g⁻¹ 2600 회 (97.5 mAh g⁻¹) 가 좋아진다. 저자들은 이를 '비극성 PC 는 I₂ 를, 극성 ZnO 는 I₃⁻ 를 잡는다 (흡착 + 촉매)' 는 극성-비극성 시너지로 설명하고 DFT (I₃⁻: ZnO −1.09 ↔ PC +2.50 eV) · UV–vis 흡착 · H 셀 투과 · CV/Tafel/EIS 로 받친다. 실험 대조는 같은 방향을 가리키나, DFT 는 정의가 없고 전기화학 그림 (Fig. 4) 은 단위 · 축 · 수치가 서로 맞지 않는다 (§8).

## 2. 메타 · 서지 확인

| 항목 | 내용 |
|---|---|
| 저자 · 소속 | Lingfeng Zhu (Beihang · RMIT · E2Crop · CSIRO), Xinwei Guan, Zhenfang Zhang, Zhilong Yuan, Congcong Zhang, Ye Wang, Ruichang Xue, Edwin L. H. Mayes, Zijun Yong, Haimei Xu, Xiaoning Li, Hui Li, Baohua Jia, Hai Yu, **Tianyi Ma*** (RMIT · 교신), **Yifei Sun*** (Beihang · 교신) |
| 학술지 | *Small* 2025, **21** (13), 2500223 (Wiley-VCH · Research Article · Open Access CC BY-NC-ND) |
| DOI | 10.1002/smll.202500223 (요청과 같음) |
| 날짜 | 접수 2025-01-06 · 수정 02-08 · 온라인 02-21 |
| SI | 16 쪽 (실험 방법 · 계산 방법 · 그림 S1–S22 · 표 S1 · 참고 3) — 업로드 받음 · **누락 쪽 없음** (본문이 부르는 S1–S22 · 표 S1 다 있음) · 단 DFT 좌표 · 입력 없음 · 그림 S14 캡션은 (a,b) · (c) 인데 패널은 a–d |
| 연구 유형 | 실험 중심 + DFT 한 그림 (Fig. S9 · 값 네 개) · 계산 비중 매우 작음 |
| 재료 | ZnO (ZIF-8 소성) · 상용 다공 탄소 (Porous Carbon Co Ltd.) · I₂ · 유리섬유 분리막 · Super P · CMC · Zn 박 · 2 M ZnSO₄ |
| 서지와 다른 점 | 없음. 요청의 주제 메모 '다공 탄소 · ZnO 에 I₂ · I₃⁻ 흡착' 은 원문 Fig. S9 와 정확히 같다 |

## 3. 계산 설계용 방법 ★ (Zn 축 필수 칸 · 원문에 없으면 '없음')

### 3a. 프로그램 · 수준

| 칸 | 원문 | 위치 |
|---|---|---|
| code · 판 | **CP2K 2024.1** (참고 [1] = VandeVondele 2005 Quickstep) | SI p.4 (txt_SI_p4_computational_details_cp2k) |
| 범함수 | **PBE** (원문 "The theoretical was PBE") | 같은 곳 |
| 기저 | **DZVP-MOLOPT-SR-GTH** (가우스 + 평면파 혼합 GPW 로 읽힘 [카드 해석]) — 원문 각주 [2] 는 PBE 논문을 달았다 (기저 인용 아님) | 같은 곳 |
| ECP (Zn · I) | **명시 없음** — 기저 이름의 GTH 는 Goedecker–Teter–Hutter 의사퍼텐셜과 짝이라 Zn · I 의 심부 전자는 GTH-PBE 의사퍼텐셜로 처리했을 것이다 [카드 해석] · 원자가 전자 수 (Zn q12 · I q7 등) · 판 **없음** | — |
| 분산 보정 | **D3(BJ)** (원문 "The DFT3 and BJ-damping" — 'DFT-D3' 의 오기로 읽음 · 참고 [3] = Grimme 2011 BJ) | SI p.4 |
| 용매 모형 | **없음** (implicit · explicit 언급 없음) → 진공 주기 상자로 읽힌다 [카드 해석] | — |
| 컷오프 · 상대 컷오프 · k 점 · SCF/힘 수렴 · 스핀 | **없음** | — |
| 상자 크기 · 진공 · 주기성 | **없음** — Fig. S9 의 셀은 기울어진 육면체 (단사 / 삼사로 보임) [판독] | Fig. S9 |
| 에너지 종류 | 'adsorption energies' 라고만 · E 인지 G 인지 · ZPE · 열 보정 **없음** (원문 흐름상 0 K 전자 에너지 [카드 해석]) | p.3 · SI p.4 |
| BSSE | **없음** (GTH 국소 기저라 BSSE 가 생길 수 있는데 counterpoise 언급 없음 [카드 해석]) | — |
| 이완 | "used for the optimization of the crystal structure and energy calculations" — 무엇을 고정 · 이완했는지 **없음** | SI p.4 |
| 좌표 | **없음** | — |
| 그림 | VESTA | SI p.4 |

### 3b. 기판 · 흡착종 모형

| 칸 | 원문 | 위치 · 표지 |
|---|---|---|
| PC 모형 | 글에 **없음**. Fig. S9a,c: 6 각 고리 4–5 개가 이어진 평면 탄소 토막 (C ≈18–22 개 · 끝 C 가 가지처럼 튀어나옴 · **H 마감이 안 보인다**) [판독]. 실제 PC 는 1174 m² g⁻¹ · 미세기공 비정질 탄소 · O 소량 (XPS) 인데 모형에는 O · 결함 · 기공 · 굽은 면이 없다 | Fig. S9a,c [판독] · Fig. S17 |
| ZnO 모형 | 글에 **없음**. Fig. S9b,d: Zn 6–8 개 · O 10–14 개 정도의 작은 덩어리 (Zn–O 고리가 주름진 꼴 · 끝 O 가 매달림) [판독]. 섬유아연석 결정의 면 (예: (002) · (100)) 을 자른 **슬랩이 아니다** — HRTEM 은 (002) 0.26 nm 를 보였는데 계산은 그 면을 쓰지 않았다 | Fig. S9b,d [판독] · Fig. 1f |
| 덩어리 전하 · 끝 마감 | **없음** — ZnO 덩어리의 화학량 (Zn:O) · 전하 · H/OH 마감 · 매달린 O 의 처리 모두 원문에 없다 (XPS 는 Zn–OH 를 보였는데 모형에는 OH 가 없다) | Fig. S6b · S9 |
| 흡착종 | I₂ (원자 둘) · I₃⁻ (원자 셋 · 일직선) — I₃⁻ 의 전하 (−1) 를 실제로 넣었는지 · 상자 배경 전하 **없음** | Fig. S9 |
| 흡착 자세 | PC 위: I₂ 는 기울어진 채 ≈3–4 Å 위 (그림 비례로 가늠) · **I₃⁻ 는 원자 셋이 평면에 나란히 떠 있고 I–I 간격이 결합 길이 (≈2.9 Å) 보다 훨씬 넓어 보인다** [판독 · 그림 비례 · 확실하지 않음]. ZnO 위: I₂ 의 I 하나 · I₃⁻ 의 끝 I 둘이 Zn 에 붙은 막대 (Zn–I) 로 그려짐 [판독] | Fig. S9 |
| 시작 구조 수 · 고르는 규칙 | **없음** (자세 하나씩) | — |
| Zn²⁺ · 물 · SO₄²⁻ | **계산 없음** (Zn²⁺ 용매화 · 탈용매화 · 교환 계산 0) | — |

### 3c. 반응식 · 기준 상태 — 무엇을 뺀 값인가 ★★

원문 정의: **없음**. 글은 "adsorption energy (Ea)" 와 값 네 개만 준다 (p.3 · Fig. S9).

| 계 | 보고값 | 표지 | 이 카드의 읽기 |
|---|---|---|---|
| I₂ / ZnO 덩어리 | −0.63 eV | [인쇄] p.3 · Fig. S9b | 음수 = 흡착 (E(복합) − E(기판) − E(I₂) 관례 [카드 해석]) |
| I₂ / PC 토막 | −0.61 eV | [인쇄] p.3 · Fig. S9a | ZnO 와 **0.02 eV 차** [카드 산술] — 방법 · 자세 오차 안 |
| I₃⁻ / ZnO 덩어리 | −1.09 eV | [인쇄] p.3 · Fig. S9d | 그림에서 끝 I 둘이 Zn 에 붙음 [판독] |
| I₃⁻ / PC 토막 | **+2.50 eV** | [인쇄] p.3 · Fig. S9c | 양수 · 큼 — 아래 1–3 |

읽을 때 걸리는 것:

1. **+2.50 eV 는 이완된 흡착 구조의 값으로 보기 어렵다** — 흡착종이 기판에서 멀어지기만 해도 E_ads → 0 이 되므로, 최적화가 제대로 끝났다면 +2.5 eV 로 '갇힌' 구조는 생기기 어렵다 [카드 해석]. 가능한 원인: (a) 고정 높이 · 한 점 계산 (b) 기준 I₃⁻ 와 흡착 계산의 전하 · 스핀이 다름 (예: 기준은 I₃⁻ (−1), 복합은 중성 · 또는 반대) (c) 주기 상자 음이온의 배경 전하 · 상자 크기 효과가 두 계산에서 다르게 들어감 (d) 그림에서 I–I 간격이 넓어 보이는 것 [판독] 처럼 I₃⁻ 가 일그러진 (또는 셋으로 흩어진) 구조. 원문은 이 값을 "PC has no adsorption for I₃⁻" 로만 읽는다.
2. **음이온 흡착을 기판 전하 · 크기가 다른 두 모형에서 견줬다** — ZnO 덩어리는 Zn 자리 (양전하 쪽) 가 드러난 작은 극성 덩어리, PC 는 H 없는 탄소 토막 (끝 C 의 홀전자 · 스핀 상태 [미확인]). I₃⁻ 같은 음이온은 기체 · 진공에서 기판의 국소 양전하에 강하게 끌린다 → '극성 ↔ 비극성' 의 차이에 **모형 크기 · 끝 상태 · 전하 처리** 가 섞여 있다 (Zn-5 wei2026 의 '덩어리 알짜 전하가 음이온 결합을 정한다' 와 같은 함정 · `comparison_vs_ours_Zn.md` §2).
3. **용매 없음** — 수용액 (2 M ZnSO₄) 에서 I₃⁻ 는 수화되어 있고 SO₄²⁻ · 물과 자리를 다툰다. 진공 음이온 흡착 −1.09 eV 를 수용액 흡착 세기로 읽으면 크게 부풀린다 [카드 해석].
4. **I₂ 결과는 오히려 '차이 없음' 을 보인다** — 저자 논리 (비극성 PC 는 비극성 I₂ 를, 극성 ZnO 는 모두를) 에서 I₂ 는 ZnO −0.63 ≈ PC −0.61 로 같다. 즉 계산만으로는 'PC 가 I₂ 에 특히 좋다' 는 말이 나오지 않는다.
5. **E 인지 G 인지 · BSSE · 기준 I₂ 상태 (기체 분자 · 고체)** 모두 없음 → 다른 논문 값과 같은 표에 놓을 수 없다.

→ 결론: **네 값 모두 '문헌 비교 곁값' 으로도 쓰기 어렵다** (재현에 필요한 상자 · 모형 · 전하가 없다). 쓸 수 있는 것은 수준 (CP2K · PBE-D3(BJ) · DZVP-MOLOPT-SR-GTH) 과 '중성 I₂ 는 기판 차가 작고, I₃⁻ 는 전하 처리가 값을 정한다' 는 경고다 (§9).

### 3d. ESP · NEB · 투과 · MD

| 칸 | 원문 |
|---|---|
| ESP 등치면 · 색 눈금 (단위) | **없음** (ESP 그림 없음 · '극성 · 비극성' 은 말로만 — 쌍극자 · 전하 분포 계산 없음) |
| NEB · 투과 모형 | **없음** (계산 없음). 투과 차단은 H 셀 실험 (Fig. 5a–d) — 왼쪽 I₃⁻ 용액 · 오른쪽 **증류수** · 120 min · 오른쪽 UV–vis. 막의 기공 크기 · 두께별 시험 · 투과 계수 **없음** |
| MD (역장 · 상자 · 농도 · 시간 · RDF · 배위수) | **없음** |

### 3e. IR · Raman 띠 배정 · 분광

| 종 · 상태 | 측정 / 계산 | 값 | 근거 |
|---|---|---|---|
| IR · Raman (I₃⁻ · I₅⁻ · ZnO · 고분자) | **없음** (측정도 계산도 없음) | — | — |
| I₃⁻ UV–vis (흡착 전) | 측정 | 봉우리 ≈288 nm (흡광도 ≈5.0) · ≈351 nm (≈3.15) — figure-read ≈ · 원문은 'characteristic absorption peak' 라고만 | Fig. 2b [판독] |
| I₃⁻ UV–vis (ZnO 5 mg 6 h 뒤) | 측정 | 250–500 nm 거의 평탄 ≈0.15 (figure-read ≈) | Fig. 2b [판독] |
| H 셀 오른쪽 (GF) | 측정 | ≈288 nm: 15 min ≈0.17 · 30 min ≈1.45 · 60 min ≈2.05 · 120 min ≈3.2 / ≈350 nm: 30 ≈0.94 · 60 ≈1.35 · 120 ≈2.10 (figure-read ≈) | Fig. 5d [판독] |
| H 셀 오른쪽 (ZnO@GF) | 측정 | 0–120 min 모두 ≈0 (y 눈금 −0.2–0.8 · GF 그림과 눈금이 다름) | Fig. 5c [판독] |
| XPS Zn 2p (ZnO) | 측정 | 1021.3 (2p₃/₂) · 1044.3 eV (2p₁/₂) [인쇄] — 그림 S6a 의 표지는 둘이 **뒤바뀌어** 붙어 있다 (§8) | p.3 · Fig. S6a |
| XPS Zn 2p (ZnO + I₃⁻) | 측정 | 1021.5 · 1044.6 eV [인쇄] → 이동 +0.2 · +0.3 eV [카드 산술] · 'slightly shifted' (원문) | p.3 · Fig. 2c |
| XPS O 1s (ZnO) | 측정 | 529.4 (Zn–O) · 530.8 eV (Zn–OH) [인쇄] | p.3 · Fig. S6b |
| XPS I 3d (ZnO + I₃⁻) | 측정 | 개관 스펙트럼에 'I3d' 표지 (≈620–630 eV 근처 작은 봉우리 · figure-read ≈) · 고분해 스펙트럼 · 결합 에너지 값 **없음** | Fig. S8 [판독] |

### 3f. 보고 값 (소환값 · 우리 값과 섞지 않는다)

| 양 | 값 | 표지 · 위치 |
|---|---|---|
| I₂ 흡착 — ZnO 덩어리 | −0.63 eV | [인쇄] p.3 · Fig. S9b |
| I₂ 흡착 — PC 토막 | −0.61 eV | [인쇄] p.3 · Fig. S9a |
| I₃⁻ 흡착 — ZnO 덩어리 | −1.09 eV | [인쇄] p.3 · Fig. S9d |
| I₃⁻ 흡착 — PC 토막 | +2.50 eV | [인쇄] p.3 · Fig. S9c (§3c 1) |
| 같은 기판 안 I₃⁻ − I₂ | ZnO −0.46 eV · PC +3.11 eV | [카드 산술] (−1.09 − (−0.63) · 2.50 − (−0.61)) — 전하 · 기준이 같다는 가정 아래만 |

## 4. 핵심 수치 총정리 (실험 · 소환값)

| 양 | 값 | 조건 | 위치 · 표지 |
|---|---|---|---|
| ZIF-8 · ZnO 크기 | ZIF-8 입방 ≈120 nm (매끈) → ZnO 같은 꼴 · 주름진 다공 면 | SEM | p.2–3 · Fig. 1b–c · S1–S2 [인쇄] |
| ZnO 격자 | d ≈0.26 nm = (002) | HRTEM | p.3 · Fig. 1f [인쇄] |
| ZnO XRD | 32.1 · 34.6 · 36.4 · 47.7 · 56.8° (글은 PDF#36-1415 · 그림은 'PDF:3-752') | — | p.3 · Fig. S4 [인쇄 · §8] |
| ZIF-8 XRD | 22.3 · 24.7 · 26.8 · 29.8 · 30.7 · 31.6 · 35.0 · 36.6° | — | p.3 · Fig. S3 [인쇄] |
| ZnO EDS | Zn · O · **N** 고르게 (N = 이미다졸 잔류 [카드 해석] · 원문 설명 없음) | — | p.3 · Fig. 1g [인쇄] |
| ZnO 흡착 시험 | Zn(I₃)₂ (ZnI₂ : I₂ = 1 : 2 몰) 용액에 ZnO 5 mg · 본문 6 h · SI '밤새' · 농도 · 부피 **없음** | 사진 · UV–vis · XPS | p.3 · Fig. 2a–c · SI p.3 [인쇄] |
| GF ↔ ZnO@GF 두께 | 82 ↔ 128 µm → 코팅층 ≈46 µm [카드 산술] · 지름 ≈19 mm | 마이크로미터 사진 | p.3 · Fig. S11 [인쇄] |
| 코팅 조성 | ZnO : Super P : CMC = 7 : 2 : 1 (물) · 담금 코팅 (한쪽) · 80 °C 12 h · 면 적재량 **없음** | — | SI p.2 [인쇄] |
| 접촉각 (물계 전해질) | ZnO@GF · GF 모두 2 s 뒤 0° | — | p.3 · Fig. 2h–i · S12 [인쇄] |
| PC BET | SSA 1174.3 m² g⁻¹ · 기공 부피 0.24 cm³ g⁻¹ ('type-IV' 라고 씀) | N₂ | p.3 · 표 S1 · Fig. S13 [인쇄] |
| PC/I₂ BET | 109.7 m² g⁻¹ · 0.07 cm³ g⁻¹ → SSA −90.7 % · 부피 −71 % [카드 산술] | N₂ | 표 S1 [인쇄] |
| PC 기공 분포 | 봉우리 ≈2 nm 아래 (≈0.092 cm³ g⁻¹ nm⁻¹) · ≈4 nm (≈0.080) (figure-read ≈) | BJH 로 보임 (방법 이름 없음) | Fig. S13b [판독] |
| PC XRD | 23.3 · 43.6° (002 · 100) | — | p.3–4 · Fig. S16 [인쇄] |
| I₂ 담지 | 66 wt% (TGA · N₂) · 명목 1 : 2 → 66.7 wt% [카드 산술] · TGA 바닥 선 ≈35 % · 평탄부 ≈38 % (figure-read ≈) | PC : I₂ = 1 : 2 · 밀폐 90 °C · SI 8 h ↔ 그림 S18 12 h | p.4 · Fig. S19 · SI p.2 [인쇄 · 판독] |
| 양극 | PC/I₂ : Super P : CMC = 70 : 20 : 10 · 흑연지 · 적재 1.0 mg cm⁻² (무엇의 질량인지 없음) | — | SI p.3 [인쇄] |
| 전지 | CR2032 · Zn 박 · 2 M ZnSO₄ (SI 원문 표기 'Zn (SO)₄') · 전해질 양 **없음** · 상온 | — | SI p.3 [인쇄] |
| 율속 (ZnO@GF) | 209.9 · 179.4 · 146.8 · 129.2 · 118.7 · 102.9 mAh g⁻¹ (0.1 · 0.2 · 0.5 · 1.0 · 2.0 · 5.0 A g⁻¹) → 0.1 복귀 181.4 | 질량 기준 없음 (I₂ 로 보임) | p.4 · Fig. 3b [인쇄] |
| 율속 (GF) | 178.1 · 117.7 · 99.5 · 88.7 · 79.1 · 58.3 → 복귀 111.8 | 같음 | p.4 · Fig. 3b [인쇄] |
| 5.0 / 0.1 유지 | ZnO@GF 49.0 % · GF 32.7 % [카드 산술] | 인쇄값으로 | — |
| 분극 ΔE (충방전 평탄부 차) | ZnO@GF ≈0.04 · 0.05 · 0.06 · 0.08 · 0.07 V / GF ≈0.09 · 0.10 · 0.14 · 0.15 · 0.29 V (0.1 → 2.0 A g⁻¹ · figure-read ≈ · 두 번 읽음) | 5.0 A g⁻¹ 막대 없음 | Fig. 3c [판독] |
| 장기 | 0.5 A g⁻¹ 2600 회 97.5 mAh g⁻¹ · CE ≈100 % · **ZnO@GF 만** (GF 대조 없음) · 첫 회 ≈170 · 수십 회 뒤 ≈140 → 2600 회 유지 ≈70 % (≈140 기준 · figure-read ≈ · 카드 산술) | — | p.5 · Fig. 3e [인쇄 · 판독] |
| CV 봉우리 | GF 산화 1.22 · 환원 1.11 V (ΔE 0.11) · ZnO@GF 1.20 · 1.14 V (ΔE 0.06) (그림 안 인쇄) | 글 0.5 mV s⁻¹ ↔ 캡션 5 mV s⁻¹ | p.5 · Fig. 4a–c [인쇄 · §8] |
| CV 봉우리 전류 (막대) | GF 2.31 / 4.45 · ZnO@GF 2.78 / 5.32 mA (산화 / 환원 · 그림 안 인쇄) ↔ Fig. 4a,b 축은 ≈2×10⁻⁴ mA 크기 | — | Fig. 4c · 4a–b [인쇄 · §8] |
| Tafel | ZnO@GF 279 (산화) · 386 (환원) · GF 284 · 421 mV dec⁻¹ (그림 안 인쇄 · GF 값은 글에 없음) | CV 에서 | p.6 · Fig. 4d–e [인쇄 · §8] |
| EIS Rct | ZnO@GF 58.0 ↔ GF 90.0 Ω · 등가회로 **없음** · 나이퀴스트 반원 끝 (최저점) ≈55 ↔ ≈84 Ω (figure-read ≈) | 100 kHz–0.01 Hz (SI 는 0.01–10⁶ Hz · 5 mV) | p.6 · Fig. 4f [인쇄 · 판독] |
| Randles–Sevcik 기울기 (I_p vs v^½) | ZnO@GF 14.5 (봉우리 A) · 11.2 (B) · GF 5.89 · 7.76 (그림 안) ↔ **SI 그림 S22 막대: GF 10.5 · 11.2 · ZnO@GF 5.8 · 7.7** (서로 안 맞음) | 0.2–1.0 mV s⁻¹ | Fig. 4i · S21 · S22 [인쇄 · §8] |
| 사이클 뒤 Zn 면 | GF: 수지상 · 불규칙 부식 / ZnO@GF: 비교적 매끈 (100 회 · 정량 없음) | SEM | p.7 · Fig. 5e–f [인쇄] |

## 5. 절별 결과 (원문 순서)

① **설계 근거 (p.1–2 · txt_p2_polar_nonpolar_rationale)** — I₂ 는 비극성이라 비극성 탄소에 잘 담기지만 극성 폴리요오드 (I₃⁻ · I₅⁻) 와는 약하게 상호작용해 오래 돌리면 빠져나간다 → Li–S 에서 금속 산화물 · 황화물 · 인화물이 폴리설파이드를 잡은 것처럼 극성 물질이 폴리요오드를 잡을 것이라는 유추 ([10–13]). 흡착 + 촉매 (adsorption-catalysis) 를 Zn–I₂ 에서 처음 '극성-비극성 전략' 으로 묶는다고 주장 ("for the first time").

② **ZnO 합성 · 특성 (p.2–3 · Fig. 1 · S1–S6)** — 본문: Zn 질산염 + 2-MIM 상온 8 h → ZIF-8 → 공기 400 °C 2 h. **SI 합성법은 Co(NO₃)₂ 1.0 mmol + Zn(NO₃)₂ 1.0 mmol + CTAB** (txt_SI_p2_zif8…) — 본문 · Fig. 1a 와 다르고 EDS 에 Co 가 없다 (§8). 입방 꼴 유지 · 면은 주름 · 다공 (ZIF 분해 기체). HRTEM 0.26 nm (002). XRD ZIF-8 → 섬유아연석 ZnO. XPS Zn 2p 1021.3/1044.3 · O 1s 529.4 (Zn–O) · 530.8 (Zn–OH).

③ **ZnO 의 I₃⁻ 흡착 실험 (p.3 · Fig. 2a–c · S7–S8)** — ZnO 5 mg 을 I₃⁻ 용액에 6 h → 윗물 '맑고 투명' (원문) · UV–vis 봉우리 사라짐 · XPS I 신호 · Zn 2p +0.2/+0.3 eV 이동 → '강한 극성 상호작용'. 그림 2a 의 오른쪽 병은 옅은 노랑으로 보이고 [판독], 흡착 용량 (mg g⁻¹) · 농도 · 대조 (PC 흡착) 는 없다. 흡광도 ≈5 는 분광기 선형 범위를 넘는다 [카드 해석].

④ **DFT (p.3 · Fig. S9 · SI p.4)** — §3 전부. 원문 결론: "non-polar PC only has a good adsorption capacity for non-polar iodine, and polar ZnO has adsorption for all iodine species". 계산상 I₂ 는 두 기판이 같고 (−0.61 · −0.63), I₃⁻ 차이는 정의 · 전하 처리 문제를 안는다 (§3c).

⑤ **분리막 (p.3 · Fig. 2d–i · S10–S12)** — GF 는 붕규산 섬유망 (Si · Al · O). ZnO 입자가 큰 빈틈을 채우고 면에 붙음 (Zn EDS). 검게 변함 · 지름 ≈19 mm · 두께 82 → 128 µm. 접촉각 2 s 뒤 0° (GF 와 같음) → 적심 변화 없음.

⑥ **PC 호스트 (p.3–4 · S13–S20 · 표 S1)** — SSA 1174.3 · 0.24 cm³ g⁻¹ · 미세 / 메조 기공 · XRD 흑연질 넓은 봉우리 · C · O 만. I₂ 용융 확산 → 66 wt% · SSA 109.7 · 부피 0.07 (기공에 들어갔다는 근거) · SEM/EDS I 고름.

⑦ **전지 성능 (p.4–5 · Fig. 3)** — 율속 · ΔE · 문헌 비교 (Fig. 3d · [38–42]) · 장기 2600 회. 문헌 비교 그림에서 Ref.41 은 낮은 전류에서 이 논문보다 높고 (≈220 mAh g⁻¹), Ref.39 는 10 A g⁻¹ 까지 시험했다 (이 논문은 5 A g⁻¹ 까지) [판독] — '최고 수준' 은 중간 전류 구간에서만 맞는다 [카드 해석].

⑧ **반응 속도 (p.5–6 · Fig. 4 · S21–S22)** — CV ΔE 0.11 → 0.06 V · 봉우리 전류 증가 · Tafel 낮아짐 (산화 284 → 279 · 환원 421 → 386 mV dec⁻¹ — 산화 쪽 차 5 mV dec⁻¹ 은 맞춤 오차 안 [카드 해석]) · Rct 90 → 58 Ω · 주사 속도별 등고선 · Randles–Sevcik. 원문은 이를 'ZnO 의 촉매 효과' 로 읽지만, 분리막 코팅이 양극에 닿아 Super P (20 %) 가 도전 · 표면적을 더하는 효과와 가르는 대조 (Super P · CMC 만 코팅한 GF) 가 **없다** [카드 해석]. Fig. 4 의 단위 · 축 문제는 §8.

⑨ **H 셀 · 사후 분석 · 기구 (p.6–7 · Fig. 5)** — 왼쪽 I₃⁻ 용액 · 오른쪽 증류수 · 120 min: GF 는 오른쪽이 곧 노래지고 UV–vis 가 계속 커짐, ZnO@GF 는 신호 없음. 100 회 뒤 Zn 면: GF 수지상 · 부식 ↔ ZnO@GF 매끈. 기구 그림 5g,h (표지는 'NC/I₂ cathode'). 차단 기구가 흡착 (용량 한계 · 포화) 인지 체거름인지 시험 (시간을 늘림 · ZnO 양을 바꿈 · 막 두께 대조) 은 없다.

## 6. Figure set ★ (본 그림 = 전부 · 안 본 그림 = 없음)

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | (a) ZIF-8 → ZnO 합성 도식 (Zn(NO₃)₂ + 2-MIM · 상온 8 h · 400 °C 2 h) (b) ZIF-8 SEM (c) ZnO SEM (d,e) TEM (f) HRTEM 0.26 nm (g) EDS Zn · O · N | MOF 유래 산화물 꼴 — 채정 MOF-808 (Zr) 과 다른 재료 |
| 2 | (a) I₃⁻ / I₃⁻+ZnO 병 사진 (b) UV–vis 전 · 후 (c) 흡착 뒤 Zn 2p (d,e) GF · ZnO@GF SEM (f) EDS Si · Zn · Al · O (g) 분리막 사진 19 mm (h,i) 접촉각 0 · 2 s | **2b = I₃⁻ UV–vis 띠 판독 근거** · (d–g) 분리막 코팅 사진 꼴 |
| 3 | (a) 전지 도식 (b) 율속 (c) ΔE 막대 (0.1–2.0 A g⁻¹) (d) 문헌 율속 비교 (e) 0.5 A g⁻¹ 2600 회 | 채정 전지 비교 표 꼴 (조건 같이) |
| 4 | (a,b) CV GF · ZnO@GF (1.22/1.11 · 1.20/1.14 V) (c) ΔE · 봉우리 전류 막대 (d,e) Tafel (축 표지 뒤바뀜 의심) (f) EIS (g,h) 주사 속도별 CV 등고선 (i) I_p – v^½ | §8 단위 · 축 문제의 원본 |
| 5 | (a,b) H 셀 사진 0 · 15 · 120 min (c,d) 오른쪽 방 UV–vis (e,f) 100 회 뒤 Zn SEM (g,h) 기구 도식 ('NC/I₂ cathode') | **채정 Fig 4 (H 셀) 와 같은 실험 꼴** — 오른쪽이 증류수인 점 주의 |
| S1 · S2 | ZIF-8 · ZnO SEM (2.5 µm) | — |
| S3 · S4 | ZIF-8 · ZnO XRD (S4 기준 카드 'PDF:3-752') | — |
| S5 | ZnO XPS 개관 (Zn 2p · O 1s) | — |
| S6 | ZnO 고분해 XPS (a) Zn 2p — **표지 2p₁/₂ · 2p₃/₂ 뒤바뀜** (b) O 1s Zn–O · Zn–OH | §8 |
| S7 | I₃⁻ 용액 · I₃⁻+ZnO (흡착 전) 사진 — 두 병 다 주황 | — |
| S8 | ZnO–I₃⁻ XPS 개관 (I 3d 작은 봉우리) | XPS 로 흡착을 보이는 꼴 (고분해 없음) |
| S9 | **DFT 흡착 자세 · Ea 네 개** (a PC–I₂ −0.61 · b ZnO–I₂ −0.63 · c PC–I₃⁻ +2.50 · d ZnO–I₃⁻ −1.09 eV) | **§3 의 유일한 계산 근거** |
| S10 | GF EDS (Si · O · Al) | — |
| S11 | 두께 0.082 · 0.128 mm (마이크로미터 사진) | 채정 분리막 두께 비교 꼴 |
| S12 | GF 접촉각 0 · 2 s | — |
| S13 | PC · PC/I₂ N₂ 등온선 (a) · 기공 분포 (b) | 등온선 꼴은 type-I 에 가깝게 보임 [판독 · §8] |
| S14 | PC SEM (a 5 µm · b 25 µm) · EDS (c C · d O) | 캡션 (a,b) · (c) ↔ 패널 a–d |
| S15 | PC TEM · HRTEM ('Rich porous structure') | — |
| S16 · S17 | PC XRD · XPS 개관 | — |
| S18 | PC/I₂ 만들기 도식 (90 °C / 12 h) | SI 글 8 h 와 다름 |
| S19 | PC/I₂ TGA (66 %) | — |
| S20 | PC/I₂ SEM · EDS (C · O · I) | — |
| S21 | GF I_p – v^½ (5.89 · 7.76) | §8 |
| S22 | 기울기 막대 (GF 10.5 · 11.2 · ZnO@GF 5.8 · 7.7) | §8 — Fig. 4i · S21 과 안 맞음 |
| 표 S1 | SSA · 기공 부피 (PC · PC/I₂) | — |
| 식 | 번호 붙은 식 없음 (Randles–Sevcik · Tafel 은 이름만 · 식 · 상수 · 넓이 없음) | — |

## 7. [판독] 원장 (그림에서만 읽은 값 · 두 번 읽음)

| 값 | 읽은 수 | 방법 |
|---|---|---|
| Fig. 2b UV–vis | 전: ≈288 nm 흡광도 ≈5.05 · ≈351 nm ≈3.15 · 골 ≈320 nm ≈1.7 / 후: ≈0.15 (평탄) | 300 dpi 부분 렌더 · 눈금 보간 두 번 |
| Fig. 3b 율속 | ZnO@GF 0.1 단계 첫 점 ≈205 · 둘째 ≈210 → 단계 끝 ≈190 / GF 첫 점 ≈203 → 둘째 ≈178 → 단계 끝 ≈130 · 5.0 단계 ZnO ≈101–103 · GF ≈58 | 250 dpi 렌더 두 번 — 인쇄값 209.9 · 178.1 은 **둘째 사이클** 값과 맞는다 (단계 평균 아님) |
| Fig. 3c ΔE | ZnO@GF 0.039 · 0.049 · 0.059 · 0.079 · 0.070 V / GF 0.089 · 0.099 · 0.140 · 0.148 · 0.289 V | y 0 → 0.3 V = 348 px · 막대 윗면 화소 · 두 번 (첫 읽기 ±0.005 안) |
| Fig. 3d 문헌 비교 | this work 0.1 → 5 A g⁻¹ ≈210 → ≈103 · Ref.41 0.1 A g⁻¹ ≈220 · Ref.39 10 A g⁻¹ ≈75 · Ref.42 8 A g⁻¹ ≈25 | 렌더 두 번 |
| Fig. 3e 장기 | 첫 회 ≈170 · 초기 수십 회 ≈138–140 · 2600 회 표지 97.5 · x 축 끝 ≈2650 회 | 크롭 두 번 |
| Fig. 4d Tafel 선 | ZnO@GF: x 1.100 → 1.120 에서 y −4.209 → −4.158 / GF: −4.323 → −4.273 · 4e: ZnO@GF x 1.26 → 1.30 에서 y −3.897 → −4.097 / GF −4.050 → −4.246 → **두 선의 기울기가 그림에서 같다** (Δy 0.051 · 0.050 · 0.200 · 0.196) · 표지대로 읽으면 ≈2.5 · ≈5 V dec⁻¹, 축을 뒤바꿔 읽으면 ≈390 · ≈200 mV dec⁻¹ — **인쇄값 279/284/386/421 어느 것도 재현 안 됨** | 300 dpi 렌더 화소 · 두 번 |
| Fig. 4f EIS | 반원 끝 (최저점) ZnO@GF ≈55 Ω · GF ≈84 Ω · 고주파 절편 ≈3–5 Ω | x 0 → 200 Ω = 521 px · 두 번 |
| Fig. 4i | ZnO@GF 봉우리 A 둘째 점이 직선에서 크게 벗어남 · y 축 제목 'Current (mA)' 두 줄 겹침 | 렌더 |
| Fig. 5c,d | §3e 표 · 봉우리 ≈288 · ≈350 nm | 300 dpi 렌더 · 두 번 |
| Fig. S9 모형 | §3b — PC C ≈18–22 · H 없음 · ZnO Zn 6–8 · O 10–14 · 기울어진 셀 · PC–I₃⁻ I–I 간격 넓어 보임 | 250 dpi 렌더 (원자 수는 겹침 때문에 범위로) |
| Fig. S13b | 기공 분포 봉우리 ≈2 nm 아래 · ≈4 nm | 크롭 |
| Fig. S19 TGA | 평탄부 ≈38 % · 바닥 점선 ≈35 % (66 % 화살표는 100 → 35 %) | 크롭 두 번 |
| Fig. 2a | 오른쪽 병 (I₃⁻+ZnO 6 h) 옅은 노랑 — '맑고 투명' 보다 진함 | 크롭 |

## 8. 원문 문제 · 내부 불일치 (고치지 않고 적음)

1. **DFT 정의 · 기준 · 전하 없음** (가장 큼) — 흡착 에너지 식 · I₃⁻ 전하 · 배경 전하 · 상자 · 이완 조건이 없다. PC 위 I₃⁻ **+2.50 eV** 는 이완된 흡착 구조의 값으로 보기 어렵다 (§3c 1).
2. **'극성 ↔ 비극성' 대비가 모형 차이와 섞임** — 작은 ZnO 덩어리 (Zn 자리 드러남) ↔ H 없는 탄소 토막. 음이온 흡착의 차이를 극성 하나로 돌릴 수 없다 (§3c 2). 중성 I₂ 는 0.02 eV 차로 같다 (§3c 4) — 본문 결론 'PC 는 I₂ 에 좋다' 를 계산이 따로 보여 주지 않는다.
3. **계산 방법 오기** — "The theoretical was PBE" · "DFT3 and BJ-damping" (D3 의 오기) · 기저 인용 자리에 PBE 논문 [2]. 컷오프 · k 점 · 상자 · ECP 판 없음.
4. **SI ZIF-8 합성법에 Co(NO₃)₂ 1.0 mmol** — 본문 · Fig. 1a 는 Zn 질산염만 · EDS (Fig. 1g) 는 Zn · O · N (Co 없음). 다른 논문 (Zn/Co ZIF) 의 합성법을 옮긴 흔적으로 보인다 [카드 해석]. 이대로면 '순수 ZnO' 가 아니다.
5. **본문 · 그림 · SI 의 숫자 차이** — ZnO 기준 카드 PDF#36-1415 (글) ↔ PDF:3-752 (Fig. S4) · 용융 확산 SI 8 h ↔ Fig. S18 12 h · 흡착 시험 본문 6 h ↔ SI '밤새' · EIS 100 kHz (글) ↔ 10⁶ Hz (SI).
6. **CV 봉우리 방향 뒤바뀜** — 글 "two main peaks at ≈1.1 and 1.2 V … corresponding to the oxidation process (I⁻ to I₂) and the reduction process (I₂ to I⁻), respectively" ↔ Fig. 4a,b 산화 1.22 / 1.20 V · 환원 1.11 / 1.14 V (글 순서와 반대).
7. **CV 주사 속도** — 글 0.5 mV s⁻¹ ↔ Fig. 4 캡션 "at 5 mV s⁻¹" (a,b 와 d,e 둘 다) ↔ SI 0.2–1.0 mV s⁻¹ (5 mV s⁻¹ 은 범위 밖).
8. **CV 전류 크기 10⁴ 배 불일치** — Fig. 4a,b 축 (mA) 봉우리 ≈2×10⁻⁴ / −5×10⁻⁴ ↔ Fig. 4c 막대 · 글 2.78 / −5.32 mA ↔ Fig. 4i · S21 의 −10–10 mA. 등고선 (Fig. 4g,h) 색 막대도 ×10⁻⁴ mA. 단위 (mA ↔ A · 또는 mA cm⁻²) 혼선 [카드 해석].
9. **Tafel 그림 축 표지 · 수치** — y 축 'Voltage (V vs Zn/Zn²⁺)' 값이 −4.1 – −4.4 V (Zn–I₂ 전지에 불가능) · x 축 'Log current density' 1.10–1.12 (= 12.6–13.2 mA cm⁻² · CV 전류와 안 맞음) → 축이 뒤바뀐 것으로 보인다. 그림의 두 선은 기울기가 같아 인쇄된 279 ↔ 284 · 386 ↔ 421 mV dec⁻¹ 를 재현하지 못한다 (§7). '산화 279 ↔ 284' 의 차는 맞춤 오차 안이다.
10. **Randles–Sevcik 해석이 앞뒤로 모순 · 값도 서로 다름** — 글 "a lower slope indicates a higher ion diffusion coefficient" 다음 문장 "ZnO@GF battery shows a steeper slope, reflecting its faster Zn²⁺ diffusion" (I_p ∝ D^½ 이므로 큰 기울기 = 큰 D 가 맞다). Fig. 4i ZnO@GF 14.5 · 11.2 ↔ Fig. S21 GF 5.89 · 7.76 ↔ **Fig. S22 막대 GF 10.5 · 11.2 · ZnO@GF 5.8 · 7.7** (GF 가 더 큼 · 4i 의 11.2 가 S22 에서는 GF 봉우리 B 값). 식 · n · 넓이 · 농도가 없어 D 값은 계산되지 않았다. 'Zn²⁺ 확산 계수' 라고 부르지만 봉우리는 I⁻/I₂ 반응이다.
11. **Fig. 4 캡션의 'f)' 두 번** — 마지막 패널 (i) 를 'f)' 로 적음.
12. **흡착 사진 · 말** — "the supernatant … becomes clear and transparent" ↔ Fig. 2a 오른쪽 병 옅은 노랑 [판독] · "iodine trioxide solution" (triiodide 의 오기).
13. **XPS 표지 뒤바뀜** — Fig. S6a: ≈1021 eV 봉우리에 'Zn 2p₁/₂ · 1044.3 eV', ≈1044 eV 봉우리에 'Zn 2p₃/₂ · 1021.3 eV' 가 붙어 있다 [판독] (글 p.3 은 맞게 씀). '살짝 이동' (+0.2 · +0.3 eV) 은 흔한 장비 분해능 · 대전 보정 오차 수준이라 '강한 상호작용' 근거로 약하다 [카드 해석]. I 3d 고분해 스펙트럼 · 결합 에너지 없음.
14. **BET 등온선 꼴** — 글 'classic type-IV isotherm' ↔ Fig. S13a 는 낮은 압력에서 급히 오르고 평탄한 type-I 꼴 (이력 고리 거의 없음) [판독]. 1174 m² g⁻¹ 에 0.24 cm³ g⁻¹ 이면 미세기공 주 [카드 해석].
15. **그림 번호 잘못 가리킴** — p.4 "significantly reduced SSA and pore volume (Figure S14a,b, and Table S1)" ↔ 실제는 그림 S13 (S14 는 SEM). 그림 S14 캡션 '(c) mapping' ↔ 패널 c (C) · d (O).
16. **본문 오기** — 머리말 끝 "the as-prepared PC-I₂//GF battery exhibits high-rate capacity" (ZnO@GF 의 오기) · "polarization (ΔE) between discharge and discharge plateaus" · Fig. 5g,h 표지 'NC/I₂ cathode' (PC/I₂ 의 오기) · SI 'Zn (SO)₄' · '0.1 mol 2-methyimidazole' (= 100 mmol · Zn 1 mmol 의 100 배 — ZIF 합성에 흔한 과량이긴 하다).
17. **장기 시험에 GF 대조가 없다** — Fig. 3e 는 ZnO@GF 만. '안정성 향상' 의 직접 대조 없음. 2600 회 유지율 (≈70 %, §7) 도 글에 없다.
18. **율속 값 고르기** — 인쇄된 0.1 A g⁻¹ 값 (209.9 · 178.1) 은 각 단계의 **둘째 사이클** (그림) — 단계 평균 · 마지막 값이 아니다. GF 는 0.1 단계 안에서만 ≈178 → ≈130 으로 떨어진다 [판독].
19. **질량 기준 · 적재 · 전해질 양 없음** — 'mA h g⁻¹' 이 I₂ 기준인지 · 1.0 mg cm⁻² 가 무엇의 질량인지 · 전해질 µL 없음. 209.9 mAh g⁻¹ 은 I₂ → I⁻ 이론 211 mAh g⁻¹ 의 99.5 % [카드 산술] 라 I₂ 기준이면 거의 이론 용량이다 (Super P · 흑연지 기여 미차감).
20. **분리막 대조의 공정성** — ZnO@GF 코팅에 Super P 20 % · CMC 10 % 가 들어 있다. 'ZnO 촉매' 와 'Super P 도전층 (양극 쪽 면에 닿으면 반응 면적 증가)' 을 가르는 대조 (Super P/CMC 만 코팅) 가 없다. 코팅이 어느 쪽 (양극 · 음극) 을 보는지도 안 적었다 (Fig. 3a 도식은 가운데).
21. **ZnO 의 화학 안정성 미검토** — 2 M ZnSO₄ (약산성) 에서 ZnO 의 용해 · 염기성 황산아연 생성 여부, 사이클 뒤 분리막 XRD · XPS 가 없다 [카드 해석].
22. **H 셀 조건** — 오른쪽이 증류수 (전해질 아님 · 이온 세기 · 삼투 차) · 왼쪽 I₃⁻ 농도 없음 · 왼쪽 방 감소 · 막 안 축적 (흡착 포화) 은 안 봄. Fig. 5c 는 y 눈금이 Fig. 5d 와 달라 (−0.2–0.8 ↔ 0–4) 작은 신호를 같은 눈으로 못 견준다.
23. **'처음' 주장** — "a 'polar-nonpolar strategy' is proposed for the first time" — 원문 스스로 참고 [9] 를 들어 '비극성 탄소 ↔ 극성 폴리요오드의 약한 상호작용' 을 이미 알려진 사실로 쓰고, Li–S 의 극성 호스트 [10–13] 를 근거로 든다 — '처음' 은 Zn–I₂ 에서 두 부품 (양극 호스트 · 분리막 코팅) 을 묶은 점에 한정해 읽는다 [카드 해석].

## 9. 우리 계획과 비교 (허브 §2 · `comparison_vs_ours_Zn.md` 에 같은 줄)

| 허브 §2 줄 | 이 논문 | 같은 점 / 다른 점 → 설계에 반영 |
|---|---|---|
| 공통 틀 (덩어리 + 연속 용매 · ORCA r2SCAN-3c) | 주기 상자 안 고립 조각 · **진공** · CP2K PBE-D3(BJ)/DZVP-MOLOPT-SR-GTH | 문헌 수준 대조가 필요하면 '같은 계 · 같은 정의' 를 우리가 다시 만들 수 없다 (좌표 · 상자 · 전하 없음) → 이 논문 값은 **비교 곁값 표에도 넣지 않고** 방법 · 경고만 인용 |
| ④ 요오드종 결합 (I₂ 중성 · I₃⁻ 음이온 · 연속 용매 · 흡착과 전하 배척을 갈라서) | I₂ · I₃⁻ 둘 다 계산 · 용매 없음 · 전하 처리 안 적음 · PC–I₃⁻ +2.50 eV 를 '흡착 없음' 으로 읽음 | **계획을 그대로 지지하는 반례** — ① I₃⁻ 계산은 전하 (−1) · 배경 전하 · 상자 (주기라면 Makov–Payne 류 보정 또는 덩어리 + 연속 용매) 를 표 머리에 적는다 ② 양수 결합값은 '밀어냄' 과 '계산 실패 (비이완 · 전하 어긋남)' 를 가른 뒤에 해석한다 ③ 중성 I₂ 는 기판 차가 작을 수 있다 (여기 0.02 eV · wei2026 −0.15 – −0.30 eV) → PAA ↔ PVDF ↔ 셀룰로스의 I₂ 차가 작게 나와도 이상한 게 아니다 |
| ④ 의 기판 모형 (MOF-808 Zr₆ 마디 덩어리 선택 · 고분자 토막 n) | 산화물 = 작은 ZnO 덩어리 (면 · 마감 · 전하 없음) · 탄소 = H 없는 토막 | MOF-808 Zr₆ 마디를 덩어리로 자를 때 **마감 (μ₃-O/OH · 포름산 · 물) · 알짜 전하 · 화학량** 을 결과 전에 적는다 — 이 논문은 이를 안 적어 값이 해석 불가가 됐다 · 탄소 · 고분자 토막의 끝은 H 마감 (홀전자 없음) |
| ③ ESP | 없음 ('극성' 을 말로만) | 우리 계획대로 V_s,min/max · 쌍극자를 숫자로 내면 '극성 ↔ 비극성' 주장을 정량으로 바꿀 수 있다 (이 논문이 빠뜨린 것) |
| ⑤ 투과 | 계산 없음 · H 셀 (오른쪽 증류수) + UV–vis | 채정 H 셀 (Fig 4) 과 같은 꼴 — 비교 때 **양쪽 용액 조성 (전해질 ↔ 물) · I₃⁻ 농도 · 시간 · 막 두께 · y 눈금** 을 맞춘다 · 흡착 차단이라면 포화 시간 · ZnO (MOF) 양을 바꾼 시험이 차단 기구를 가른다 |
| 분광 (IR · Raman) | 없음 · UV–vis ≈288 · ≈350 nm 만 | 채정 in-situ Raman (I₃⁻ ≈110 · I₅⁻ ≈160 cm⁻¹) 의 문헌 근거로는 못 씀 · UV–vis 띠 위치 비교에만 |
| ① 교환 · ② 탈용매화 | 계산 없음 | — |
| MD | 없음 | — |
| 실험 꼴 (채정 Fig 2–4) | 분리막 담금 코팅 (활물질 : Super P : CMC 7 : 2 : 1) · 두께 · 접촉각 · 율속 · ΔE · CV · Tafel · EIS · H 셀 · 사후 SEM | 채정 MOF-808 코팅 분리막과 **같은 구조의 선례** (기능성 입자 + 바인더 코팅 GF) — 다만 바인더가 CMC (채정은 PVDF → PAA) · 코팅에 도전재 20 % 가 들어 있어 '입자 효과' 와 '도전층 효과' 가 섞였다는 점을 채정 원고 대조 설계 (도전재 없는 코팅 · 바인더만 코팅) 에 전할 만하다 |

## 10. 적용 인사이트

- ① **음이온 흡착 표의 머리 칸** — 흡착종 전하 · 기판 알짜 전하 · 배경 전하 · 상자 · 용매 · 이완 여부 · 기준 상태 (I₃⁻ 고립 음이온 · I₂ 기체 분자) 를 결과보다 먼저 적는다. 이 논문의 +2.50 eV 는 이 칸이 비어 생긴 해석 불가 값의 실례다.
- ② **'극성' 은 숫자로** — 쌍극자 모멘트 · ESP V_s,min/max · 부분 전하로 '극성 ↔ 비극성' 을 정량화하면 바인더 (PAA ↔ PVDF) 비교가 이 논문처럼 말에 머물지 않는다.
- ③ **중성 I₂ 결합은 기판 차가 작다** — 이 논문 (0.02 eV) · wei2026 (−0.15 – −0.30 eV) 이 같은 방향 → 우리 ④ 에서 I₂ 차이가 작게 나와도 '방법 실패' 로 오해하지 말 것 · 차이는 I₃⁻ 쪽 (흡착 ↔ 전하 배척) 에서 나와야 한다.
- ④ **채정 실험 대조 설계** — 코팅 분리막 비교에 '바인더 · 도전재만 코팅한 GF' 대조를 넣으면 이 논문의 약점 (§8 20) 을 피한다 · 장기 시험은 대조 셀도 같은 그림에.

## 11. 인용 가능 문장 (원문 · 쪽)

- "the adsorption energy (Ea) of I₂ on the polar ZnO and nonpolar PC were −0.63 and −0.61 eV, respectively … for the I₃⁻ species, ZnO still shows an adsorption energy (−1.09 eV), while the adsorption energy of PC is 2.50 eV, indicating that PC has no adsorption for I₃⁻" — p.3 (txt_p3_dft_adsorption_energy_i2_i3) · ⚠ 인용할 때 §3c (정의 · 전하 없음) 를 같이
- "The adsorption energies were calculated using the CP2K2024.1 software. The theoretical was PBE, and the DZVP-MOLOPT-SR-GTH basis set was used … The DFT3 and BJ-damping were used to correct the weak interactions" — SI p.4 (txt_SI_p4_computational_details_cp2k)
- "the weak interaction between nonpolar carbon hosts and polar polyiodides limits their ability to inhibit the dissolution and diffusion of intermediate polyiodides" — p.2 (txt_p2_polar_nonpolar_rationale)
- "the right chamber separated by ZnO@GF always remains clear, whereas the solution in the right chamber with the pristine GF separator quickly turns yellow" — p.6 (txt_p6_hcell_uvvis)
- 우리 쪽 문장 (안): "Periodic-cell adsorption energies of I₃⁻ reported without the charge state, compensating background or solvent (e.g., +2.50 eV on a carbon fragment vs −1.09 eV on a ZnO cluster; Zhu et al., Small 2025) cannot be compared across substrates; we report I₃⁻ binding for charge-declared clusters in implicit water and separate electrostatic repulsion from adsorption."

## 12. 주의 · 한계 (과장 막기)

- 이 논문의 DFT 값 (−0.63 · −0.61 · −1.09 · +2.50 eV) 을 **ZnO · 탄소의 요오드종 흡착 세기**로 인용하지 않는다 (§3c · §8 1–3).
- 'ZnO 가 I₃⁻ 를 촉매한다' 는 전기화학 근거 (Fig. 4) 는 단위 · 축 · 수치 불일치 (§8 6–10) 와 도전재 섞임 (§8 20) 때문에 정성 수준이다.
- SI 합성법의 Co (§8 4) 가 풀리기 전에는 ZnO 의 조성 (Co 도핑 여부) 을 확정하지 않는다.
- 재료가 다르다 (ZnO · 다공 탄소 ↔ 우리 MOF-808 · PAA · PVDF · 셀룰로스) — 값 전이 0, 방법 · 함정 · 실험 꼴만 전이.
- 전해질 · 셀 조건 (2 M ZnSO₄ · CR2032 · 적재 1.0 mg cm⁻² · 전해질 양 미기재) 이 채정 조건과 같은지 확인한 뒤에만 숫자를 나란히 놓는다.

## 13. 고른 의도 대조 (요청 PPT 6 번 · '다공 탄소 · ZnO 에 I₂ · I₃⁻ 흡착')

| 의도 (요청 문장) | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| 다공 탄소 · ZnO 에 I₂ · I₃⁻ 흡착 (DFT) | **채움 (값은 있음 · 정의 없음)** | p.3 · Fig. S9 — I₂ ZnO −0.63 · PC −0.61 · I₃⁻ ZnO −1.09 · PC +2.50 eV · CP2K PBE-D3(BJ) · 진공 |
| code · 판 / 범함수 · 기저 · ECP · 분산 · 용매 | **일부** | CP2K 2024.1 · PBE · DZVP-MOLOPT-SR-GTH · D3(BJ) · ECP 는 GTH 로 읽힘 · 용매 없음 · 컷오프 · k 점 없음 |
| 덩어리 모형 (토막 길이 · 끝 마감 · 전하) | **없음 (그림 판독만)** | Fig. S9 — 탄소 토막 (H 없음) · ZnO 작은 덩어리 · 전하 · 마감 · 크기 글로 없음 |
| 반응식 · 기준 상태 (E 대 G · BSSE) | **없음** | — |
| ESP · NEB · MD | **없음** | — |
| IR · Raman 배정 | **없음** (UV–vis · XPS 만) | Fig. 2b · 5c–d · S6 · S8 |

의도 대조 한 줄: **채움 1 · 일부 1 · 없음 4** — 흡착 값 네 개는 있으나 정의 · 전하 · 모형이 없어 우리 ④ 와 같은 축에 못 놓는다.

## 🗨️ Q&A

**Q1. ZnO −1.09 ↔ PC +2.50 eV 는 '극성 기판만 I₃⁻ 를 잡는다' 의 증거인가?**
A. 아니다. 정의식 · I₃⁻ 전하 · 배경 전하 · 상자 · 이완 조건이 없고, 두 기판의 모형 (작은 ZnO 덩어리 ↔ H 없는 탄소 토막) 자체가 다르다. +2.50 eV 는 이완된 흡착 구조에서 나오기 어려운 크기라 계산 조건 (비이완 · 전하 어긋남) 부터 의심해야 한다 (§3c 1–2).

**Q2. 중성 I₂ 결과에서 읽을 것은?**
A. ZnO −0.63 ↔ PC −0.61 eV 로 0.02 eV 차 — 사실상 같다. 중성 I₂ 는 분산 · 할로겐 결합 수준이라 기판 극성 차가 작게 나오는 게 자연스럽다 (wei2026 도 세 바인더 −0.15 – −0.30 eV). 우리 ④ 에서 I₂ 차가 작아도 정상이고, 바인더를 가르는 양은 I₃⁻ 쪽이다.

**Q3. 이 논문 방법을 우리가 재현할 수 있나?**
A. 수준 (CP2K · PBE-D3(BJ) · DZVP-MOLOPT-SR-GTH) 은 따라 할 수 있지만, 모형 크기 · 상자 · 컷오프 · 전하 · 좌표가 없어 **같은 숫자를 다시 만들 방법이 없다**. 재현 대신 '음이온 흡착을 전하 선언 없이 주기 상자에서 하면 생기는 문제' 의 인용으로만 쓴다.

**Q4. 우리가 MOF-808 (Zr₆) 위 I₃⁻ 를 계산할 때 이 논문에서 배울 함정은?**
A. 세 가지. ① Zr₆ 마디 덩어리의 마감 (μ₃-O/OH · 포름산 · 물) · 알짜 전하 · 화학량을 결과 전에 적는다 ② I₃⁻ 는 전하 −1 을 선언하고 연속 용매 안에서 (주기 상자면 배경 전하 · 크기 보정) ③ 양수 결합은 '밀어냄' 과 '비이완' 을 가른 뒤에 해석한다.

**Q5. Fig. 4 의 Tafel · Randles–Sevcik 수치를 채정 비교에 써도 되나?**
A. 쓰지 않는 편이 낫다. Tafel 그림은 축 표지가 뒤바뀐 것으로 보이고 두 선 기울기가 같아 인쇄값을 재현하지 못한다. Randles–Sevcik 은 본문 · Fig. 4i · S21 · S22 의 기울기가 서로 다르고, 글 안에서도 해석이 앞뒤로 모순이다 (§8 9–10). 쓴다면 CV ΔE (0.11 → 0.06 V) · Rct (90 → 58 Ω) 정도만, 조건과 함께.

**Q6. 채정 H 셀 결과와 나란히 놓아도 되나?**
A. 실험 꼴은 같다 (Fig. 5). 다만 이 논문 오른쪽 방은 **증류수**, 왼쪽 I₃⁻ 농도는 없고, ZnO@GF 그림의 y 눈금 (−0.2–0.8) 이 GF 그림 (0–4) 과 다르다. 채정 값은 조성 · 농도 · 시간 · 막 두께를 적고, 이 논문은 '120 min 에 GF 는 288 nm 흡광도 ≈3.2 · ZnO@GF ≈0' (figure-read ≈) 정도의 정성 비교로만.

**Q7. 분리막 코팅 설계 (채정 MOF-808 + 바인더) 에 주는 교훈은?**
A. 이 논문 코팅은 ZnO : Super P : CMC = 7 : 2 : 1 로 도전재가 20 % 들어 있다. 그래서 성능 향상이 ZnO 의 흡착 · 촉매 때문인지 Super P 도전층 때문인지 가를 수 없다. 채정 원고는 '바인더만 (PVDF · PAA) 코팅한 GF' 와 'MOF + 바인더' 를 같은 두께로 대조하면 바인더 효과 (이 트랙의 주제) 를 분리할 수 있다.

**Q8. SI 의 Co(NO₃)₂ 는 무엇을 뜻하나?**
A. 본문 · Fig. 1a 는 Zn 질산염만, EDS 에 Co 가 없는데 SI 합성법에만 Co(NO₃)₂ 1.0 mmol 이 있다. 다른 (Zn/Co ZIF) 합성법을 옮긴 오기일 가능성이 크지만 [카드 해석], 확인 전에는 'ZnO = 순수 ZnO' 로 단정하지 않는다.

## 관련 카드

- `wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2` (Zn-5) — 이 논문을 참고 [7] 로 인용 · 바인더 덩어리 (CMC −1 · CTS 0 · HTCC +1) 의 I₂ · I₃⁻ 결합 (기체상 Gaussian) — **전하가 음이온 결합을 정한다**는 같은 교훈의 다른 사례.
- `meng2026_phase_inversion_binder_ultrathick_zn_iodine` — PVP 사슬 길이에 따른 I₂ · I₃⁻ 결합 (SMD 물 · ΔG) — 이 논문과 대조되는 '용매 · 정의 있는' 요오드종 결합 계산.
- `wei2022_sppb_sulfonated_polyphenylene_coated_zn_anode_desolvation_zn_i2` (Zn-3) — H 셀 + 이오노머 막 (Donnan 배척) · 같은 실험 꼴.
- `liu2025_tocn_apam_anionic_nanocellulose_separator_zn_i2` (Zn-1) — 음이온성 셀룰로스 분리막의 폴리요오드 차단 (전하 배척) — 이 논문의 '흡착' 차단과 견줄 기구.
