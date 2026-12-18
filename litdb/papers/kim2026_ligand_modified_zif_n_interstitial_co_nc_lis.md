<!-- digest 2026-12-18 · 듀엣 세션 (litdb-curator 절차 · 대피 가지 claude/evac-2026-12-16) · status N-168 · 정독 207
     업로드 파일 이름 = paper4_main.pdf / paper4_SI.pdf · 조정 세션이 붙인 원래 이름은 'Synergistic Dual-Phase Li-Ga/LiI…' (= 넷째가 아니라 셋째 논문 pang2026 의 이름) 이었다.
       PDF 내용은 **이 논문 (리간드 개질 ZIF · Co–N@NC · 액체 Li–S)** 이다 — 서지는 PDF 첫 쪽에서 직접 확인했다.
     ⚠ 이 논문은 **액체 전해질 Li–S 전지의 분리막 위 촉매 중간층 (Co 코어 · N 도핑 탄소 껍질)** 논문이다 — argyrodite SE 물성 4축 (A–D) 에 행을 만들지 않는다.
       쓰는 곳은 방법 · 보고 규약 (침입형 N 의 구조 판정 · 슬랩 DFT 의 PDOS · Bader · 일함수 · ΔG 사다리 · Li₂S 산화 NEB). DEM · MPM · 압력 내용은 **없다**.
     크롭 81 장 = 본문 그림 6 + SI 그림 56 + SI 표 5 (도구) · 그중 tab_S2 · tab_S3 다시 자름 (도구 크롭이 왼쪽 시료 이름 열과 오른쪽 'Total (%)' 를 잘랐다) + 식 크롭 8 (SI 식 1–11) + 근거 문단 크롭 6 (손).
     원해상도로 본 것: 본문 Fig. 1–6 (한 장씩) · tab_S1–S5 · 식 8 장 · 근거 문단 6 장. 6 장 모음 그림 크기로 본 것: SI Fig. S1–S56 — 이 그림들에서 읽은 값은 전부 **[판독]** (figure-read ≈) 이고, 눈금이 작은 것은 읽지 않았다.
     표지: [인쇄] = 원문에 적힌 값 · [판독] = 그림 눈금에서 읽은 값 · [카드 산술] = 식을 밝힌 환산 · [추정] = 원문이 말하지 않은 해석 · [미확인] = 원문 전수에 없음 또는 원문 밖 지식.
     원문 저작권 줄: "All rights reserved, including rights for text and data mining and training of AI" — 카드는 우리 말로 쓰고 원문 인용은 짧게만 했다.
     우리 W · ΔW · σ̄ 수치 (DEM 03) 와 Li₂S 도핑 장벽 · 에너지 값은 싣지 않는다 (위치만). -->

# Ligand-Modified ZIF Enables Interstitial Engineering for Core-to-Interface Electronic Modulation in Lithium–Sulfur Batteries — Kim, Chae, …, J.-W. Park, S. G. Lee, J. H. Lee (*Adv. Funct. Mater.* **2026**, 0, e80123)

> slug `kim2026_ligand_modified_zif_n_interstitial_co_nc_lis` · DOI `10.1002/adfm.80123` · type `mixed — exp 주 (ZIF-67 리간드 치환 → 열분해 Co@NC / Co–N@NC · XRD · HR-TEM · XPS · NMR · FT-IR · TGA · BET · CV · Tafel · EIS · GITT · Li₂S 정전위 석출 · 코인 · 파우치) + DFT 보조 (VASP PBE-D3 · 침입형 N 형성에너지 14 배열 · 모의 XRD · Co 4 층 + N 도핑 그래핀 1 층 슬랩 · PDOS · ELF · Bader · CDD · 일함수 · LiPS 흡착 · ΔG 사다리 · Li₂S 산화 CI-NEB — MD 0 · ML 0 · DEM 0)` · *Adv. Funct. Mater.* 2026, 0, e80123 (조기 공개 · 권 0) · PDF `litdb/inbox/4. Ligand-modified ZIF interstitial engineering Li-S.pdf` (본문 18 쪽) + SI `litdb/inbox/4. Sup Ligand-modified ZIF interstitial engineering Li-S.pdf` (77 쪽 · 그림 S1–S56 · 표 S1–S5 · 식 1–11) · digested `2026-12-18` · status ✅ · 태그 **[외부]**

> elements: Co, N, C, Zn, Li, S
> methods: DFT, NEB, Bader, DOS, ELF, XPS, XRD

> **저자**: **Byeong Jin Kim** · **Seongwook Chae** (공동 1저자 [인쇄 · 본문 p.1]) · Ji-Oh Kim · Se Yeong Jung · Jae Bin Park · Taekyun Kwon · Donghyeok Im · Shin Hwan Park · Junyoung Heo · **Jun-Woo Park\*** (한국전기연구원) · **Seung Geol Lee\*** (UNIST) · **Jin Hong Lee\*** (부산대) · DFT 는 S. Chae 가 했다 [인쇄 · 저자 기여 문단] · 접수 2026-09-07 · 수정 2026-11-18 · 승인 2026-11-30 · *Adv. Funct. Mater.* **2026**, 0, e80123 (조기 공개) · **본문에 Experimental Section 이 없다** — 합성 · 셀 · DFT 설정은 전부 SI 에 있다.
> **이웃 카드 (링크만)**: [`wei2026_data_driven_hea_mediator_lis`](wei2026_data_driven_hea_mediator_lis.md) (같은 장르 · 액체 Li–S 중간층 촉매 · ΔG 사다리 ↔ 흡착 모순 감사 · comparison §J-78) · [`guan2026_feco_vs_in2s3_li2s_electrocrystallization`](guan2026_feco_vs_in2s3_li2s_electrocrystallization.md) (Li₂S 전기결정화 · CHE 사다리 감사 · §J-66) · [`luo2026_lis_separator_crystal_engineering_review`](luo2026_lis_separator_crystal_engineering_review.md) (Li–S 분리막 리뷰 · 흡착 배위수 규율 반례 · §J-67).
> **이 카드에서 실제로 본 그림**: 위 머리 주석 그대로.

---

## 0. 결론 먼저 — 이 논문을 어디에 쓰나

### 0-1. 판정 다섯

1. **분류**: 우리 **DFT 쪽 EXTERNAL · 방법만**. 액체 Li–S (1 M LiTFSI DOL/DME) 의 분리막 위 촉매층이라 argyrodite 물성 4축 · ESW · 우리 정본 값과 **같은 줄에 놓을 숫자가 없다**. **DEM · MPM 내용은 0** — 입자 · 압착 · 압력 · 기공 곡선 · 탄성률 측정이 전혀 없다 (§7-2).
2. **이 논문의 핵심 주장** = ZIF-67 의 2-메틸이미다졸 일부를 3-아미노-1,2,4-트리아졸 (Atz · 치환 34 % [인쇄 · Table S1]) 로 바꿔 열분해하면, N 이 FCC Co 의 **팔면체 침입 자리** 로 들어가 격자가 늘어나고 (면간 거리 0.205 → 0.217 nm [인쇄 · 본문 p.5 · Fig. 1d,e]), 이 '안에서 바뀐 코어' 가 바깥 N 도핑 탄소 (NC) 의 전하 분포를 바꿔 LiPS 전환을 돕는다는 것이다.
3. **구조 판정에 빈 곳이 하나 있다 — Co₄N** [카드 산술 + 미확인]: 논문이 고른 'N 하나 · 팔면체 자리' 모델 (Octa 1 · a = 3.718 Å [인쇄 · Table S4]) 은 FCC Co 관습 단위포 (Co 4 개) 에 N 하나다 = **Co₄N 조성** (역-페로브스카이트 꼴). 논문은 Co₂N (PDF#06-0647) 과 CoN 만 대조하고 Co₄N 은 이름을 대지 않았다 (본문 p.5 · `txt_p5_main_co2n_con_exclusion.png`). 새 봉우리 41.6° · 48.4° 에서 거꾸로 낸 격자 상수는 a ≈ 3.757–3.758 Å 이고, HR-TEM 0.217 nm 에서는 a ≈ 3.76 Å 다 [카드 산술 · §3-2]. 문헌 Co₄N 의 a ≈ 3.74 Å 정도로 기억하는데 이는 **원문 밖 지식이라 [미확인]** 이다. 논문 스스로도 배정을 'tentatively' 라고 적었다. ⇒ '침입형 N 이 든 팽창 FCC Co' 와 '독립 Co₄N 상' 은 XRD 위치만으로는 갈리지 않는다 — 이 논문 증거로는 둘을 가르지 못한다.
4. **DFT 는 상대 비교 그림이다**: d-band 중심 이동 0.05 eV · 일함수 +0.12 eV · Bader 코어→NC 1.95 → 1.31 |e| 는 원문 스스로 '흡착 세기의 직접 지표가 아니다' · '전하 이동이 줄어도 결합이 약해진 건 아니다' 라고 단서를 달았다 (본문 p.7–8). 설정의 절반 (스핀 · U · 슬랩 원자 수 · 셀 크기 · ZPE / 엔트로피 출처 · NEB 영상 수) 이 안 적혀 재현이 안 된다 (§4-3).
5. **NEB 장벽은 차수 검산에 걸린다** [카드 산술]: Li₂S 산화 장벽 1.61 → 1.24 eV 를 ν₀ = 10¹³ s⁻¹ (**가정**) · 298 K 로 바꾸면 평균 대기 ≈ 1.6 × 10¹⁴ s (≈ 5 백만 년) → ≈ 9 × 10⁷ s (≈ 3 년). 실제 셀은 수 시간 안에 Li₂S 를 산화하므로 **둘 다 '느리다 / 빠르다' 를 말할 수 있는 크기가 아니다** — 상대 차 (0.37 eV) 로만 읽는다 (§7-1).

### 0-2. ★ 고른 의도 대조

고른 의도 = 사용자 *"dft, dem 잘 분류해서 써줭"* (2026-12-18 · 후보 표 행 없음 · 사용자가 직접 올린 편 · 업로드 이름은 다른 논문 이름이었다).

| 의도의 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| DFT 내용을 가려 적는다 | **일부** | SI p.10–11 설정 · 본문 Fig. 2f · 3a–j · SI Fig. S18–S31 · Table S4 — §3-3 · §4 에 다 옮겼다. 단 설정의 절반이 원문에 없고 (§4-3), 계가 액체 Li–S 촉매라 우리 DFT 와는 **방법 대조만** 된다 |
| DEM 내용을 가려 적는다 | **없음** | DEM · MPM · 입자 · 압착 · 압력 내용 0. 중간층 두께 ≈ 6 µm · 슬러리 7:2:1 같은 제조 조건만 있다 (§7-2) |
| 둘을 섞지 않는다 | 채움 (카드 쪽 일) | DFT 쪽만 `comparison_vs_ours.md` 에 행 · `comparison_vs_ours_DEM.md` 에는 아무것도 넣지 않았다 |

---

## 1. 한 줄 요약

ZIF-67 리간드 일부를 아미노트리아졸로 바꿔 열분해하면 Co 나노입자 코어에 N 이 침입해 격자가 ≈ 6 % 늘어나고 (XRD 저각 봉우리 · HR-TEM 0.217 nm), 그 코어를 감싼 N 도핑 탄소 중간층이 Li–S 셀의 LiPS 전환을 빠르게 한다는 실험 + 슬랩 DFT 논문 — 구조 배정은 'tentatively' 이고 Co₄N 대조가 빠졌으며, DFT 는 상대 비교용이다.

---

## 2. 메타

- **질문**: 촉매의 *표면* 이 아니라 *코어 안* (침입형 원자) 을 바꿔서 바깥 탄소층의 전자 상태를 조절할 수 있나.
- **시료 셋**: PP (Celgard 2400 분리막만) · Co@NC (ZIF-67 → 열분해) · Co–N@NC (ZIF-67-A = Atz 34 % 치환 → 열분해).
- **열분해**: 600 °C · N₂ · 2 h · 승온 5 °C min⁻¹ [인쇄 · SI p.3 · `txt_p3_si_pyrolysis_interlayer.png`].
- **중간층**: Co–N@NC (또는 Co@NC) : Super P : PVDF = 7 : 2 : 1 슬러리를 Celgard 2400 위에 도포 · 두께 ≈ 6 µm [인쇄 · SI p.3–4 · 본문 Fig. S32] — 크롭 x3 은 SI p.3 끝에서 끊기고 문장이 p.4 로 이어진다.
- **셀**: S 양극 1.1 mg S cm⁻² · 1 M LiTFSI DOL/DME + LiNO₃ 2 wt% · 20 µL · 30 °C · 1.7–2.8 V [인쇄 · SI].
- **DFT**: VASP PBE-D3 (SI p.10–11) — §4.

---

## 3. 핵심 수치 (★ 전부 쪽 · 그림 표지 병기)

### 3-1. 전구체 · 열분해

| 양 | 값 | 위치 |
|---|---|---|
| Atz 치환 비율 (ZIF-A) | 34 % [인쇄] | Table S1 (`tab_S1.png`) |
| TGA | Atz 손실 300–400 °C · 골격 분해 ≈ 500 °C [인쇄] | 본문 p.6 · Fig. 2a |
| 비표면적 (BET) | Co@NC 413.4 · Co–N@NC 260.6 m² g⁻¹ [인쇄] | 본문 · Fig. S17 |
| 기공 크기 | 1.6 · 2.7 nm [인쇄] | Fig. S17 |
| 잔류 Zn | Co–N@NC 쪽 Zn 2p 가 더 세다 [판독] | Fig. S13 (모음 크기) |

### 3-2. 구조 — 침입형 N 판정의 근거와 우리 산수

| 양 | 값 | 위치 |
|---|---|---|
| 면간 거리 HR-TEM | Co@NC 0.205 → Co–N@NC 0.217 nm [인쇄] | 본문 p.5 · Fig. 1d,e |
| XRD FCC Co | 44.2° · 51.5° (PDF#15-0806) [인쇄] | 본문 p.5 · Fig. 1g |
| XRD 새 봉우리 (Co–N@NC 만) | 41.6° · 48.4° [인쇄] | 같음 · `txt_p5_main_co2n_con_exclusion.png` |
| Co₂N · CoN 배제 근거 | Co₂N 은 41.6° 근처에 봉우리가 있으나 최강선 42.66° 등이 안 맞음 · CoN 특성선 ≈ 36.2° · 42.2° · 61.3° 없음 [인쇄] | 같음 |
| Rietveld 2 상 | "Co with N 73 wt.% · Co 27 wt.%" [인쇄] | Fig. S21 · `txt_p7_main_rietveld.png` |
| XPS N 1s (Table S2) | Co@NC 피리딘형 69.2 · Co–N 17.7 · 피롤형 9.0 · 흑연형 4.1 % / Co–N@NC 65.5 · 24.5 · 5.7 · 4.3 % [인쇄] | `tab_S2.png` (다시 자름) |
| XPS C 1s (Table S3) | C–C/C=C 66.0 · C–N 17.3 · C=O 5.3 · O–C–OH 11.4 / 70.7 · 16.9 · 5.5 · 6.9 % [인쇄] | `tab_S3.png` (다시 자름) |

**우리 산수 (Cu Kα λ = 1.5406 Å · 입방 d_hkl = a/√(h²+k²+l²))** [카드 산술]:
- 44.2° → d = 2.047 Å → FCC Co a ≈ 3.546 Å · HR-TEM 0.205 nm 와 맞다 (d₁₁₁).
- 41.6° → d = 2.169 Å (d₁₁₁ 이면 a ≈ 3.757 Å) · 48.4° → d = 1.879 Å (d₂₀₀ 이면 a ≈ 3.758 Å) — **두 봉우리가 한 입방 격자 a ≈ 3.76 Å 로 함께 맞는다.** HR-TEM 0.217 nm 도 d₁₁₁ 로 a ≈ 3.76 Å.
- 논문 Octa 1 모델 a = 3.718 Å 로 계산하면 42.06° · 48.96° — 실측보다 ≈ 0.5° 높다 (PBE 격자 오차 크기와 맞먹음 · 판정 근거 아님).
- 순 Co 대비 격자 팽창 ≈ (3.758 − 3.546) / 3.546 ≈ **6.0 %**.
- a ≈ 3.74 Å (문헌 Co₄N 값으로 기억하는 것 · **[미확인]**) 로 넣으면 41.8° · 48.65°. ⇒ 새 봉우리는 Co₄N 꼴 격자로도 같은 정도로 설명된다.

### 3-3. DFT 수치

| 양 | Co@NC | Co–N@NC | 위치 |
|---|---|---|---|
| 형성에너지 E_f (침입 배열 14 개) | — | 최저 Octa 1 = 0.268 eV (a 3.718 Å) · 다음 Tetra 3(3) 0.278 (a 4.050) · Octa 2 0.375 · Tetra 2(2) 0.616 · Tetra 2(3) 0.658 · Octa 1 Tetra 1 0.829 · Octa 1 Tetra 2(2) 0.840 · Octa 1 Tetra 2(3) 0.996 · Tetra 3(2) 1.084 · Octa 1 Tetra 2(1) 1.185 · Tetra 2(4) 1.201 · Tetra 1 1.263 · Tetra 3(1) 1.497 · Tetra 2(1) 1.656 eV [인쇄] | Table S4 (`tab_S4.png` · 14 행 전부 보임) · Fig. S18–S20 |
| d-band 중심 | −1.22 eV | −1.27 eV [인쇄] | 본문 p.7 · Fig. 3a,b |
| Bader 코어 → NC | 1.95 \|e\| | 1.31 \|e\| [인쇄] | 본문 p.8–9 · Fig. S23 |
| Li₂S₄ 흡착 뒤 코어 → NC | 2.12 | 1.56 \|e\| [인쇄] | Fig. S26 |
| Li₂S₄ → NC | 0.0291 | 0.0376 \|e\| [인쇄] | 본문 p.9 · Fig. S26 |
| 일함수 | 5.03 eV | 5.15 eV [인쇄] | 본문 p.9 · Fig. S24 (진공 준위 6.29 / 6.58 · 페르미 준위 1.26 / 1.43 eV [판독]) |
| UPS 2 차 전자 끊김 | 16.89 eV | 16.61 eV [판독] | Fig. S25 |
| 결합에너지 E_b (S₈ · Li₂S₈ · Li₂S₆ · Li₂S₄ · Li₂S₂ · Li₂S) | ≈ −0.89 · −1.72 · −1.68 · −1.45 · −1.65 · −1.55 eV [판독] | ≈ −0.93 · −1.84 · −1.80 · −1.60 · −2.01 · −2.30 eV [판독] | Fig. 3h |
| ΔG 오르막 (Li₂S₆*→Li₂S₄* · Li₂S₄*→Li₂S₂* · Li₂S₂*→Li₂S*) | 0.51 · 0.69 · 0.90 eV | 0.36 · 0.51 · 0.59 eV [인쇄] | 본문 p.9 · Fig. 3i |
| ΔG 앞 두 단계 (S₈→Li₂S₈ · Li₂S₈→Li₂S₆) | −2.74 · −0.25 eV | −2.75 · −0.19 eV [판독] | Fig. 3i |
| Li₂S 산화 NEB 장벽 | 1.61 eV | 1.24 eV [인쇄] | 본문 p.9 · Fig. 3j · Fig. S31 |
| NEB 끝 상태 | ≈ 1.59 eV | ≈ 1.09 eV [판독] | Fig. 3j |

- E_f 는 **전부 양수** 다 — 기준 μ_N = ½E(N₂) 에 대해 어느 배열도 안정하지 않다. '가장 유리하다' 는 14 개 사이의 상대 순위다 [카드 산술 · 표 그대로 읽음].
- E_f 를 N 하나당으로 나눴는지 안 적혀 있다 (식 9 는 총량 꼴) — N 수가 다른 배열끼리 견줄 때 기준이 달라진다 [미확인].
- Octa 1 (0.268) 과 Tetra 3(3) (0.278) 은 10 meV 차이뿐이다. 논문은 Tetra 3(3) 를 모의 XRD 가 너무 저각으로 간다는 이유로 뺐다 (본문 p.5) — 이 판정은 에너지가 아니라 XRD 가 했다.

### 3-4. 전기화학 (액체 Li–S · 우리 축과 수치로 섞지 않는다)

| 양 | PP | Co@NC | Co–N@NC | 위치 |
|---|---|---|---|---|
| CV 봉우리 간격 | 303 | 289 | 264 mV [인쇄] | 본문 · Fig. 4a |
| Tafel C2 · A1 | 65 · 46 | 46 · 42 | 36 · 31 mV dec⁻¹ [인쇄] | Fig. 4b,c |
| Randles–Sevcik 기울기 C2 · A1 | −52.43 · 149.09 | −189.33 · 252.52 | −271.25 · 351.96 [인쇄] | Fig. 4f · S35 |
| Warburg 기울기 | 0.95 | 0.53 | 0.42 Ω s⁻¹ᐟ² [인쇄] | 본문 p.11 · Fig. S38 |
| 교환 전류 I₀ (대칭셀) | 1.81 | 4.68 | 6.50 × 10⁻² [인쇄 · 단위는 그림 축 log(i, mA)] | Fig. S43 |
| Li₂S 석출 (시간 · 최대 전류 · 용량) | 1813 s · 0.59 mA · 92.91 | 1210 s · 1.29 mA · 301.36 | 635 s · 2.22 mA · 412.12 mAh g⁻¹ [인쇄] | Fig. 4h,i · S40–S41 |
| 석출 모드 | 2DI | 3DP | 3DI [인쇄] | 같음 (식 5–8 · `eq_5_8_bft_sh_nucleation.png`) |
| Li₂S 산화 (시간 · 최대 전류) | 1123 s · 1.62 mA | 904 s · 2.48 mA | 820 s · 3.94 mA [인쇄] | Fig. S42 |
| 율속 0.2 C | 1114.8 | 1281.9 | 1469.0 mAh g⁻¹ [인쇄] | Fig. 5a |
| 1 C 장기 | 826.4 → 603.1 (98 회에 고장) | 972.4 → 630.2 (325 회) | 1104.8 → 619.5 (500 회 · CE 96.4 %) [인쇄] | Fig. 5e |
| 자가 방전 100 h 뒤 OCV | 2.233 | 2.338 | 2.351 V [인쇄] | Fig. 6d |

- 고부하: 3.3 · 4.7 mg cm⁻² → 3.7 · 5.3 mAh cm⁻² → 50 회 뒤 3.2 · 4.2 · 8.7 mg (E/S 4.4) 8.6 · 11.8 mg (E/S 3.9) 10.9 mAh cm⁻² [인쇄 · Fig. 5f · S50–S52] · Co@NC 4.3 mg 4.6 → 2.6 [인쇄 · S51].
- 다층 파우치: 양면 양극 6 장 3.0 × 5.4 cm² · 4.1 mg cm⁻² · N/P ≈ 1.5 · E/S 4.4 · 0.05 C · 중간층 60 cm · 1.04 Ah (1298.1 mAh g⁻¹) → 0.86 Ah (1067.5) [인쇄 · SI p.5 · `txt_p5_si_pouch.png` · Fig. S54].
- Table S5 (문헌 대조) 의 Co–N@NC 줄은 '1469.0 / 11.8 / 10.9' 로, **0.2 C 저부하 용량** 과 **11.8 mg 고부하 면적 용량** 을 한 줄에 붙였다 — 같은 셀 값이 아니다 [인쇄 · `tab_S5.png` · 카드 판정].

---

## 4. DFT / 계산 방법 ★ (SI p.10–11 · `txt_p10_si_dft_methods.png` · `txt_p11_si_steps_neb.png` · 식 9–11)

### 4-1. 적힌 것

- 코드 · 범함수: VASP · GGA-PBE · 평면파 500 eV (구조 이완) [인쇄].
- 수렴: 에너지 1 × 10⁻⁵ eV · 힘 0.02 eV Å⁻¹ [인쇄].
- 분산 보정: DFT-D3 [인쇄].
- k 점: 3 × 3 × 1 Monkhorst–Pack [인쇄] (슬랩 기준으로 읽힌다 · 벌크 E_f 계산의 k 점은 따로 안 적음).
- 진공: z 방향 15 Å [인쇄].
- 식 9 (`eq_9_formation_energy.png`): E_f = E(Co + nN) − E(Co) − n μ_N · μ_N = ½E(N₂) [인쇄].
- 식 10 (`eq_10_binding_energy.png`): E_b = E(surface + Li₂Sₓ) − E(surface) − E(Li₂Sₓ) [인쇄].
- 식 11 (`eq_11_gibbs.png`): ΔG = ΔE + ΔE_ZPE − TΔS · T = 298.15 K [인쇄].
- 반응 단계: S₈* + 2Li → Li₂S₈* · Li₂Sₓ* → ¼S₈ + Li₂Sₓ₋₂* (x = 8, 6, 4) · Li₂S₂* → ⅛S₈ + Li₂S* [인쇄 · SI p.11].
- Li₂S 산화: CI-NEB [인쇄].
- 슬랩: FCC Co 4 층 + NC (N 도핑 그래핀) 1 층 · Co–N@NC 는 Co 격자 팔면체 자리에 N 하나를 넣음 [인쇄 · 본문 p.7 · Fig. S22].
- ELF: NC 층 없이 코어만 (Co · Co–N) [인쇄 · 본문 p.7].

### 4-2. 그림에서만 드러나는 것

- PDOS (Fig. 3a,b) 가 위 · 아래 두 채널로 그려져 있다 → **스핀 분극 계산** 으로 읽힌다 [판독 · 설정 줄에는 없음].
- 슬랩 위 NC 층의 N 자리 · 개수는 그림 S22 에서만 보인다 (모음 크기로 봐서 세지 않았다).

### 4-3. ⛔ 안 적힌 것 (재현 불가 목록)

스핀 설정 · 자기 모멘트 · +U 유무 · PAW 판 · 슬랩 원자 수 · 면내 초격자 크기 · Co 슬랩 면 (111? 100?) · 고정 층 · 쌍극자 보정 · 벌크 E_f 의 k 점 · E_f 를 N 하나당으로 나눴는지 · ZPE 와 TΔS 를 어디서 얻었는지 (진동 계산 / 표값) · Li 화학퍼텐셜 기준 (식 11 단계에 2Li 가 들어가는데 기준 상태 안 적음) · NEB 영상 수 · Li₂S 산화가 어떤 경로 (Li 하나 떼기? S 이동?) 인지 · Bader 격자 [전부 미확인] · 데이터는 "교신 저자에게 요청" 뿐 [인쇄 · 본문 Data Availability] — 구조 파일 공개 없음.

### 4-4. ⚠ 사다리 단계의 성격 [추정]

SI p.11 의 단계 Li₂Sₓ* → ¼S₈ + Li₂Sₓ₋₂* 는 Li 를 더하지 않고 S 를 S₈ 로 빼낸다 — 전자 · Li 가 들어가는 **전기화학 환원 단계가 아니라** S 를 떼어 내는 화학 단계다. 전위 의존 (CHE) 이 없으므로 '방전 중 율속 단계' 와 바로 잇기 어렵다. 같은 장르의 Wei26HEA 카드 §5.8 에서도 사다리 정의 문제가 나왔다.

---

## 5. Figure set ★ (크롭 81 장 = `litdb/figures/kim2026_ligand_modified_zif_n_interstitial_co_nc_lis/`)

| 무엇 | 파일 | 본 방법 |
|---|---|---|
| 본문 Fig. 1 (합성 · SEM · HR-TEM · 격자 팽창 모식 · XRD · Raman · Co 2p) | `fig_1.png` | 원해상도 |
| 본문 Fig. 2 (TGA · NMR · ex situ XRD · FT-IR · 기전 모식 · 모의 XRD) | `fig_2.png` | 원해상도 |
| 본문 Fig. 3 (PDOS · ELF · CDD · 모식 · E_b · ΔG · NEB) ★ | `fig_3.png` | 원해상도 |
| 본문 Fig. 4 (CV · Tafel · 등고선 · Randles–Sevcik · ΔIR · Li₂S 석출) | `fig_4.png` | 원해상도 |
| 본문 Fig. 5 (율속 · 충방전 · 과전압 · 장기 · 고부하 · 파우치) | `fig_5.png` | 원해상도 |
| 본문 Fig. 6 (H 셀 투과 · UV-vis · 셔틀 전류 · 자가 방전 · in situ Raman · Li 음극 SEM) | `fig_6.png` | 원해상도 |
| SI Fig. S1–S56 | `fig_S1.png` … `fig_S56.png` | 6 장 모음 크기 |
| SI Table S1 (Atz 치환) · S2 (N 1s) · S3 (C 1s) · S4 (E_f 14 배열) · S5 (문헌 대조) | `tab_S1.png` … `tab_S5.png` (S2 · S3 다시 자름) | 원해상도 |
| SI 식 1 · 2 · 3 · 4 · 5–8 · 9 · 10 · 11 | `eq_1_randles_sevcik.png` · `eq_2_gitt_rinternal.png` · `eq_3_warburg_zre.png` · `eq_4_warburg_diffusion.png` · `eq_5_8_bft_sh_nucleation.png` · `eq_9_formation_energy.png` · `eq_10_binding_energy.png` · `eq_11_gibbs.png` | 원해상도 |
| 근거 문단 6 | `txt_p10_si_dft_methods.png` · `txt_p11_si_steps_neb.png` · `txt_p3_si_pyrolysis_interlayer.png` (p.4 로 이어짐) · `txt_p5_si_pouch.png` · `txt_p5_main_co2n_con_exclusion.png` · `txt_p7_main_rietveld.png` | 원해상도 |

모음 그림 (검토용): `kim2026_ligand_modified_zif_n_interstitial_co_nc_lis_sheet_1.png` · `_sheet_2.png` (81 장 · 저장소 밖 · `/mnt/project-files/litdb_sheets/`).

---

## 6. Post-processing ★

- 모의 XRD (Fig. 2f) — 어떤 코드 · 파장 · 봉우리 폭으로 냈는지 안 적힘 [미확인].
- Rietveld 2 상 (Fig. S21) — 잔차 · R 값 · 정련 변수 안 적힘 [미확인].
- 석출 모드 판정 — Bewick–Fleischmann–Thirsk · Scharifker–Hills 무차원 곡선 (식 5–8) 에 맞춰 봄.
- Li 확산 — Randles–Sevcik (식 1) · Warburg (식 3–4) 두 길 · GITT 내부 저항 (식 2).
- 일함수 — 슬랩 정전 퍼텐셜 평균 (Fig. S24) + UPS 2 차 전자 끊김 (Fig. S25). UPS 에서 일함수로 바꾼 계산 (광원 에너지 · 끊김 위치 판독법) 은 안 적혀 있어 맞는지 검산하지 않았다 [미확인].

---

## 7. 우리 대비

### 7-1. 우리 DFT 대비 → `our_dft_baseline.md` (방법 대조만 · 물성 4축 행 없음)

| 항목 | 이 논문 | 우리 | 차이 / 이유 |
|---|---|---|---|
| 계 | Co / Co–N 코어 + N 도핑 그래핀 · LiPS 흡착 (액체 Li–S) | 황화물 SE (comp1 · modelc · +B₂O₃ · LPSOCl) 벌크 · 계면 | 물질 · 전해질 · 질문이 다르다 — 값 대조 없음 |
| 코드 · 범함수 | VASP PBE-D3 · 500 eV | QE PBE (띠틈 = fixed-occ nscf 고유값) | 코드 · 기저 다름 |
| 셀 이완 | 형성에너지 배열마다 a · b · c · 각도까지 바뀜 (Table S4) → 셀을 이완했다 [판독 · 방식 안 적음] | argyrodite 는 고정셀 + EOS 가 기본 (vc-relax 금지 · 예외는 사용자 허락) | 비-argyrodite 금속 질화물이라 규칙이 걸리는 계는 아니지만, 이완 방식 미기재는 재현성 구멍 |
| 상태 선언 | 자성 Co 인데 스핀 · 자기 모멘트 미기재 | 보고량 카드: 자성 기판 · 열린 껍질은 상태를 선언해야 스칼라가 정의된다 | ⚠ 우리 규율로는 E_b · ΔG 가 '상태 미선언' 이다 → 차수 순서만 |
| 흡착 보고 | E_b 6 종 · 자리 배위수 · 자세 수 없음 | 흡착 규율 = 자리 배위수부터 (≳ 2 eV) · 구조 없으면 '배위 미확인' | E_b 최대 ≈ −2.30 eV [판독] 로 결합 규모 경계 — 배위 미확인 |
| 장벽 | Li₂S 산화 CI-NEB 1.61 → 1.24 eV | 장벽 인용 시 홉 수 검산 한 줄 · 우리 Li₂S 쪽 장벽은 **값 싣지 않음 (위치: Li₂S 양극 도핑 카드 · SEI NEB 원장)** | 아래 검산 |

**홉 수 검산 (장벽을 인용할 때 같이 싣는 줄 · 결정 `D-2026-09-27-barrier-hop-count`)**: ν₀ = 10¹³ s⁻¹ **가정** · T = 298 K · Γ = ν₀ exp(−Ea/kT) → 1.61 eV: Γ ≈ 6 × 10⁻¹⁵ s⁻¹ (대기 ≈ 1.6 × 10¹⁴ s) · 1.24 eV: Γ ≈ 1.1 × 10⁻⁸ s⁻¹ (대기 ≈ 9 × 10⁷ s ≈ 3 년) [카드 산술]. 30 °C 셀이 수 시간에 Li₂S 를 산화하는 것과 **차수에서 모순** 이다 → '산화가 쉬워졌다' 는 이 장벽으로 쓰지 않는다. 쓸 수 있는 건 같은 계산 안의 상대 차 0.37 eV 뿐이다 — 그것도 경로가 안 적혀 있어 무엇의 장벽인지 모른다.

**비교하면 안 되는 것**: 이 논문 E_b · ΔG · 일함수를 우리 SE 계면 · 흡착 값과 같은 표에 · Co–N@NC 의 '전자 조절' 을 우리 도핑 Li₂S 의 전자 구조 논리 근거로 · 액체 Li–S 용량 · Tafel 을 전고체 셀 지표로.

### 7-2. 우리 DEM · MPM 대비 → `our_dem_baseline.md` (분류 결과 = 해당 없음)

| 이 논문 | 우리 DEM / MPM 의 자리 | 판정 |
|---|---|---|
| 중간층 ≈ 6 µm · 슬러리 7:2:1 · Celgard 위 도포 | 우리 가압 · 기공 계획 | 압착 · 압력 · 기공률 · 밀도 측정 없음 → **넣을 것 없음** |
| 양극 1.1 mg S cm⁻² · 고부하 최대 11.8 mg cm⁻² | 양극 복합 압착 (단계 5–6) | 액체 전해질 슬러리 전극 · 압착 조건 없음 → 대조값 아님 |
| BET 413.4 / 260.6 m² g⁻¹ | — | 탄소 껍질의 기체 흡착 면적 · 입자 충전 기공과 다른 양 |

`comparison_vs_ours_DEM.md` · `INDEX_DEM.md` 에는 행을 만들지 않았다.

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 이 논문이 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0 (기공률 연산자 · 판정 기준) | — | 기공률을 안 쟀다 |
| 단계 1–3 (MPM 메모리 · 2D 코드 · 접촉 표현 시험) | — | 입자 계산 없음 |
| 단계 4 (순수 SE 를 눌러 항복 세기 맞춤) | — | SE 없음 · 압착 없음 |
| 단계 5–6 (복합 가압 · 탈압) | — | 액체 전해질 슬러리 전극 |
| 단계 7 (눌린 구조의 수송) | — | 수송 계산 없음 (전기화학 확산 계수는 액체 셀 겉보기 값) |
| 후보 D0 (지금의 DEM) | 말 없음 | DEM 안 씀 |
| 후보 A′-0 · A · A′ · B · C · C′ · M0 | 말 없음 | — |
| U0–U6 | — | — |
| R1–R7 | — | 계면 점착 · 미끄럼 · 분리 값 없음 |
| DEM 한계 (k) · 소성이 어려운 이유 (l) | **말 없음** | — |
| 우리 DFT 갈래 (흐름 밖) | ① 침입형 원자 배정을 '형성에너지 순위 + 모의 XRD + Rietveld' 세 겹으로 하는 꼴 — 우리 도핑 자리 판정 보고에도 쓸 꼴 ② 그 세 겹이 **경쟁 화합물 (여기선 Co₄N) 을 후보에 넣지 않으면** 빈다는 반례 ③ 슬랩 일함수를 '페르미 준위 이동 vs 진공 준위 이동' 으로 쪼개 말하는 습관 (본문 p.9) | 설정 절반이 빠져 값 재현 불가 · 자성 상태 미선언 |
| Li₂S 양극 도핑 트랙 (흐름 밖 · 이름만 닿음) | Li₂S 산화 NEB 를 촉매 비교에 쓰는 문헌 관행의 한 예 · 홉 수 검산이 걸리는 예 | 액체 · 촉매 표면 위 Li₂S 라 우리 벌크 도핑 Li₂S 질문과 다르다 — 값 · 경로 이식 금지 |

랩 기준 숫자 (순수 SE 기공률 10–13 % · 진밀도 1.64 g cm⁻³) 와 견줄 문헌 값은 이 논문에 **없다**.

---

## 9. 적용 인사이트 (행동)

1. 우리 도핑 · 침입 자리 판정을 쓸 때, 후보 목록에 **같은 조성의 독립 화합물** (여기선 Co₄N 같은 것) 을 넣었는지 한 줄로 적는다 — 이 논문은 그 한 줄이 없어서 판정이 열려 있다.
2. 형성에너지가 전부 양수일 때 '가장 유리' 를 '가장 덜 불리' 로 쓴다 (기준 상태와 함께).
3. 장벽을 촉매 비교에 쓸 때 홉 수 검산을 먼저 한다 — 이 논문 두 장벽은 둘 다 실온에서 안 일어나는 크기다.

---

## 10. 주의 / 한계 · 원문 비판 (over-claim 방지)

1. **Co₄N 미대조** (§0-1 판정 3 · §3-2) — 'N 침입 팽창 FCC Co' 와 '독립 Co₄N 상' 을 XRD 위치로 못 가른다. Octa 1 단위포 자체가 Co₄N 조성이다 [카드 산술]. 'interstitial engineering' 이라는 제목 말과 '새 질화물 상이 생겼다' 는 읽기가 같은 데이터에 둘 다 맞는다. 원문은 배정을 'tentatively' 라 적었다.
2. **Rietveld '73 wt.%'** — 정련 지표 (R_wp 등) · 잔차 · 상 모델 세부가 없다. 73 % 가 침입형 상이면 시료 대부분이 이미 새 상이다 — '코어에 N 이 조금 들어갔다' 는 그림과 결이 다르다 [추정].
3. **형성에너지 순위의 폭** — Octa 1 과 Tetra 3(3) 차가 10 meV · 모두 양수 · N 하나당 정규화 미기재 (§3-3).
4. **d-band 0.05 eV · 일함수 0.12 eV** — 원문 스스로 흡착 지표가 아니라고 단서를 달았다. 기전 그림 (Fig. 3g) 은 이 작은 차이를 큰 이야기로 묶는다.
5. **Bader 감소를 이득으로 읽기** — 코어→NC 전하가 1.95 → 1.31 |e| 로 줄었는데 '더 좋은 결합' 으로 해석한다. 원문은 '공간 분포가 달라졌다' 로 돌려 말한다 (p.9) — 숫자가 받치는 것은 '양이 줄었다' 뿐이다.
6. **ΔG 사다리 정의** (§4-4) — S 떼기 화학 단계라 방전 전위와 안 이어진다 [추정].
7. **NEB 차수** (§7-1) — 두 장벽 다 실온 수 년 이상 [카드 산술].
8. **잔류 Zn** — Zn 2p 가 Co–N@NC 쪽에서 더 세다 (Fig. S13 [판독]). Zn 이 촉매 효과에 끼는지 대조가 없다.
9. **표면적이 더 작은 쪽이 더 좋다** — BET 413.4 → 260.6 m² g⁻¹. 표면적 효과로는 설명이 안 된다는 뜻이기도 하지만, 기공 크기 (1.6 → 2.7 nm) 가 LiPS 접근을 바꿨을 가능성은 다루지 않았다 [추정].
10. **Table S5 줄 섞기** (§3-4) — 0.2 C 용량과 11.8 mg 면적 용량을 한 줄에.
11. **본문에 방법 절 없음** — 열분해 온도 · 셀 조건 · DFT 설정이 전부 SI 에만 있다.

---

## 11. 인용 가능 문장 (deck/paper 용 — 표지 그대로)

- *In Kim et al. (Adv. Funct. Mater., 0, e80123 (2026)), new XRD reflections at 41.6° and 48.4° were assigned, tentatively, to N-interstitial lattice-expanded FCC Co; both reflections index to a single cubic cell with a ≈ 3.76 Å.* — 앞 절 = [인쇄] · 뒤 절 = [카드 산술].
- *Formation energies of all 14 interstitial configurations were positive relative to ½N₂; the single octahedral N model was the least unfavourable.* — [인쇄 · Table S4 · 표현은 우리 것].
- ⛔ 쓰지 않을 문장: 'N 침입이 Li₂S 산화를 쉽게 만든다 (1.24 eV)' — 홉 수 검산과 모순 · 'Co₄N 이 아님이 확인됐다' — 원문이 대조하지 않았다.

---

## 12. [미확인] 목록 (본문 18 쪽 + SI 77 쪽 전수에 없음 · 또는 원문 밖)

- 문헌 Co₄N 격자 상수 (≈ 3.74 Å 로 기억 — 원문 밖 지식).
- §4-3 의 DFT 설정 전부 (스핀 · U · 슬랩 크기 · ZPE / 엔트로피 · NEB 영상 · 경로).
- E_f 의 N 하나당 정규화.
- 모의 XRD · Rietveld 의 코드 · 지표.
- UPS 에서 일함수로 바꾼 식 · 광원.
- 잔류 Zn 정량.
- 구조 파일 · 원자료 (Data Availability = 요청 시 제공 [인쇄] · 공개본 없음).

---

## 13. 참고문헌 — 우리가 더 볼 것

원문 참고문헌 목록에서 따라가 볼 만한 것은 **d-band · 일함수 해석에 댄 문헌 (본문 ref 13 · 15 · 37)** 정도다. 따라가 확인하지 않았다 — 필요해지면 서지를 원문 목록에서 그대로 옮긴다.

---

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-18)

- 서지: PDF 첫 쪽 (제목 · 학술지 · e80123 · DOI 10.1002/adfm.80123).
- 업로드 이름 불일치: 조정 세션이 전한 이름은 'Synergistic Dual-Phase Li-Ga/LiI…' (= `pang2026_gai3_liga_lii_dual_phase_sei_li_lpscl_anode` 의 논문) · 실제 내용은 이 논문.
- 중복: `litdb/papers/` 의 kim2026_* 11 편 · DOI · 제목 grep — 이 논문 카드 없음.
- 본문 p.5 Co₂N · CoN 배제 문단 · p.7 Rietveld 문단 · SI p.10–11 DFT 설정 · Table S4 14 행 — 크롭으로 원해상도 확인.
- §3-2 · §7-1 산수: Python 으로 다시 계산 (λ = 1.5406 Å · k_B = 8.617 × 10⁻⁵ eV K⁻¹).
