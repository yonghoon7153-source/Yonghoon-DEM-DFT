<!-- digest 2026-12-07 · Claude API (litdb-curator 절차) — 단발 호출이라 파일 · 도구 · 인터넷을 쓰지 못했다. 공유 파일 (INDEX · comparison · properties · talk · git) 은 메인 세션이 맡는다.
     크롭 16 장 = 그림 10 (본문 Fig. 1–4 · SI Fig. S1–S6) + 표 6 (Table 1 · 2 · S1–S4). 전부 실행기 도구 (extract_figures.py) 로 잘랐고 손 크롭은 없다. 번호 공백도 없다 (본문 그림 1–4 · 표 1–2 · SI 그림 S1–S6 · 표 S1–S4 가 모두 크롭에 있다).
     첨부로 본 그림 (7 장): fig_1 · fig_2 · fig_3 · fig_4 · fig_S1 · fig_S2 · fig_S4. 정량 패널은 모두 [판독] 했다 (§5).
     안 본 크롭 (9 장):
       · fig_S3 · fig_S5 · fig_S6 — 크기 상한으로 첨부되지 않았다. SI document 블록의 쪽 그림 (SI p.9 · p.18) 으로만 봤고, 그 값에는 '쪽 그림으로 봄 (크롭 아님)' 을 붙였다.
       · tab_1 · tab_2 · tab_S1–S4 — PDF 글 층으로 읽었다. Table 1 전단 탄성률 칸의 위첨자 참고문헌 번호가 글 층에서 '3074 · 675 · 5676 · 5977' 처럼 붙어 나와, 쪽 그림 (p.7354) 으로 '30⁷⁴ · 6⁷⁵ · 56⁷⁶ · 59⁷⁷' 을 확인했다.
     쪽 표기: 본문 = 인쇄 쪽 p.7351–7359 (= PDF 1–9 쪽) · SI = 'SI p.n' (PDF 쪽 = 인쇄 쪽 1–20).
     우리 수치 (W · γ · 탄성 · 전도도 · 띠틈) 는 싣지 않는다. 파일 위치와 계 간 상대 비교만 적는다. -->

# Interfacial Electronic Properties Dictate Li Dendrite Growth in Solid Electrolytes — Tian et al. (*Chem. Mater.* **2019**, 31, 7351–7359)

> slug `tian2019_se_electronic_mechanical_descriptors_dendrite` · DOI `10.1021/acs.chemmater.9b01967` · type `DFT (VASP · PAW · PBE + HSE06 · 벌크 + 슬랩) + phase-field (COMSOL 2D · LLZO 만) · 실험 0 (실험 값은 모두 문헌 소환)` · PDF `litdb/inbox/batch_fracture/10. Interfacial electronic properties dictate Li dendrite growth in solid electrolytes.pdf` (본문 9 pp = 7351–7359) + `litdb/inbox/batch_fracture/10. Sup) Interfacial electronic properties dictate Li dendrite growth in solid electrolytes.pdf` (SI 20 pp · Fig. S1–S6 · Table S1–S4 · Eq. S1–S13) · digested `2026-12-07` · status ✅ (메인 대조 전) · 태그 **[외부]**
> elements: Li, La, Zr, O, P, S, Al, Ti, N
> methods: DFT, DOS, PDOS  (목록 밖 기법: 슬랩 표면 에너지 (Eq. S1) · 평면 평균 정전 퍼텐셜에 의한 일함수 · 진공 정렬 · 과잉 전자 전하밀도 차 · phase-field (Allen–Cahn + Butler–Volmer + Nernst–Planck + 고전 핵생성) · 탄성 · ESW 값은 계산하지 않고 문헌에서 가져왔다)
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-07 · 메인 세션 대조 2026-12-07 — 숫자 (인쇄 줄) 7/7 · 뜻 대조는 안 함

> **저자**: Hong-Kang Tian (†, §) · Zhe Liu (‡, §) · Yanzhou Ji (‡) · Long-Qing Chen\* (‡) · Yue Qi\* (†)
> - † = Department of Chemical Engineering and Materials Science, Michigan State University
> - ‡ = Department of Materials Science and Engineering and the Materials Research Institute, The Pennsylvania State University
> - § = 같은 기여 (H.-K.T. · Z.L.) · 교신 = Y. Qi · L.-Q. Chen
> - ORCID (원문 p.7358): Zhe Liu 0000-0001-8531-7311 · Yue Qi 0000-0001-5331-1193 · 이해충돌 없음 (p.7358)
>
> 접수 2019-05-19 · 수정 2019-08-21 · 출판 2019-08-22 (p.7351). 자금은 DOE EERE Office of Vehicle Technologies, Advanced Battery Materials Research (BMR), contract DE-EE0007803 (p.7358).
> 제목 확인: 실행 목록의 제목은 원문 p.7351 · SI p.1 의 표제와 글자 그대로 같다.
> Jeff Sakamoto 는 저자가 아니다. 본문 참고문헌 [11] · [13] · [52] 와 SI 참고문헌 1 에만 나온다.
>
> **계보**:
> - 같은 저자 쌍 (Tian · Qi) 의 선행 DFT 논문 [43] (= SI [5] · *J. Power Sources* 2018, 392, 79−86) 이 출발점이다. 그 논문이 이번 연구에 넘겨준 것은 셋이다: c-LLZO · t-LLZO 표면에서 띠틈이 줄어든다는 결과 · 표면이 전자를 포획한다는 가설 · 비화학량론 (Li 과잉) 표면이 금속성이라는 결과. 이번 phase-field 입력 c_e = 0.337 mol L⁻¹ 도 그 논문에서 왔다 (SI p.14).
> - phase-field 틀은 L.-Q. Chen 그룹의 비선형 전착 모형 [46] (= SI [26]) 에 명시 핵생성 [50] 을 더한 것이다.
>
> **litdb 연결**: [F] 에 따르면 `pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament` 가 이 편의 프로토콜을 이어받았다. 그 원문 · digest 는 이번 요청에 없어 아직 대조하지 못했다 (§0 Q2 · §17).
> 🎤 관련 발표: 확인하지 못했다. talk 인입 대기열 grep 은 메인 세션 몫이다.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

이 절은 [F] 의 읽는 목적 넷과 분류 규율에 답한다.

**부류 표지** (같은 줄에 섞지 않는다):

| 표지 | 뜻 |
|---|---|
| 〔DFT-γ〕 | 이완한 슬랩의 표면 에너지 · PBE · 0 K |
| 〔DFT-2γ 벽개〕 | 원문이 'fracture energy' 라 부른 2γ |
| 〔문헌 G · 실측〕 · 〔문헌 G · DFT〕 · 〔문헌 G · 실측 환산〕 | 원문 Table 1 의 전단 탄성률 소환값 |
| 〔모형 입력〕 | phase-field 매개변수 |
| 〔실측 G_c · K_IC〕 | **이 논문에 없다** |

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| **Q1-a 기계 기술자 — 탄성** | **전단 탄성률 G 만 있고, 직접 계산하지 않았다** ("The shear modulus was obtained from literature and can also be computed directly from DFT." p.7356).<br>· 값: Li₂PO₂N **30** [74] · β-Li₃PS₄ **6** [75] · LATP **56** [76] · c-LLZO **59** [77] GPa.<br>· 출처 부류 (참고문헌 제목으로 가름):<br>　[74] "Mechanical characterization of LiPON films using nanoindentation" = 〔문헌 G · 실측〕. 박막 LiPON 이라 결정 Li₂PO₂N 이 아니다.<br>　[75] "Multi-scale mechanical behavior of the Li3PS4 solid-phase electrolyte" = 〔문헌 G · 실측 환산〕. 원전에서 확인: 실측 (압입 · 초음파) 을 ν 0.29 로 바꾼 5–6 GPa 의 위 끝이다 (고쳐 셈하면 4.7–4.8 [카드 산술] · `baranowski2016_…`).<br>　[76] "Elastic properties of alkali superionic conductor electrolytes from first principles calculations" = 〔문헌 G · DFT〕.<br>　[77] "Room temperature elastic moduli and Vickers hardness of hot-pressed LLZO cubic garnet" = 〔문헌 G · 실측〕.<br>· 본문 서술: c-LLZO 의 "isotropic shear modulus within the range of 56−61 GPa" (p.7356).<br>· E · B · C_ij · ν 는 네 SE 모두 **원문에 없다**.<br>· 〔모형 입력〕 phase-field 에는 LLZO E = 1.5×10¹¹ J m⁻³ · ν 0.257, Li E = 4.9×10⁹ J m⁻³ · ν 0.362 가 들어간다. 이 값의 출처는 원문에 없다. | [인쇄] Table 1 p.7354 (위첨자는 쪽 그림으로 확인) · p.7356 · [인쇄] Table S4 SI p.16<br>[카드 산술] G = E/2(1+ν): LLZO = 150/(2×1.257) ≈ **59.7 GPa** (Table 1 의 59 와 맞음) · Li = 4.9/(2×1.362) ≈ **1.80 GPa** |
| **Q1-b 기계 기술자 — 표면 에너지 · 'fracture energy'** | 〔DFT-γ〕 PBE · 이완 · 최저 γ 의 화학량론 대칭 슬랩:<br>· c-LLZO (110) La–Li 끝 **0.85** (비화학량론 Li 과잉 표면 0.88)<br>· β-Li₃PS₄ (100) S 끝 **0.19**<br>· LATP (012) Li · Al 끝 **0.37** (Table S2 의 012-1-Li 는 0.3743)<br>· Li₂PO₂N (100) Li 끝 **0.46** J m⁻²<br>〔DFT-2γ 벽개〕 "The fracture energy is twice the DFT calculated surface energy" (p.7356): Li₂PO₂N **0.92** · β-Li₃PS₄ **0.38** · LATP **0.88** · c-LLZO **1.72** J m⁻².<br>⚠ LATP 의 2γ 는 2 × 0.37 = 0.74 라야 맞다 (§14 불일치 ②). | [인쇄] p.7352 · Table 1 · Table S2 (SI p.7)<br>[카드 산술] 2γ: 0.92 ✓ · 0.38 ✓ · **0.74 ≠ 0.88** · 1.70 ≈ 1.72 |
| **Q1-c 전자 기술자 — 띠틈 · 정렬** | Eg,bulk · Eg,surface · Tg (= 표면 CBM − Li E_F) 를 PBE 와 HSE06 둘 다 준다 (Table 1 전사는 §3a-3).<br>· c-LLZO 만 표면 띠틈이 크게 준다: 4.30 → **2.20** eV (PBE).<br>· β-Li₃PS₄ · LATP 는 약 0.2 eV 준다.<br>· Li₂PO₂N 은 5.98 → 4.35 eV 로 1.63 eV 준다. 그런데 초록은 "the other three systems do not exhibit significant differences" 라고 쓴다 (§14 ⑥). | [인쇄] Table 1 · p.7353 · [카드 산술] |
| **Q1-d 전자 기술자 — 과잉 전자** | · 주입량: 모든 슬랩에 **0.0046 e Å⁻²** (Table S3 · p.7354).<br>· 위치 칸: Li₂PO₂N "bulk-O" · β-Li₃PS₄ "bulk-S,P" · LATP "bulk-Ti" · c-LLZO "**surface-La**".<br>· phase-field 입력 c_e = **0.337 mol L⁻¹** (p.7355). 이 값은 *비화학량론* c-LLZO 표면 DOS 를 Eq. S7 (λ_T = 1) 에 넣어 얻었다 (SI p.14).<br>· 나머지 세 SE 의 c_e 는 원문에 없다. | [인쇄] Table 1 · Table S3 SI p.10 · SI p.13–14<br>[카드 산술] Table S3 네 줄 모두 과잉 전자 수 ÷ 단면적 = 0.004617–0.004618 ✓ |
| **Q1-e 화학 — 환원 전위** | "reduction potential vs Li (V)" 는 문헌 [38] (Zhu · He · Mo 2016 상평형 DFT) 에서 가져왔다: Li₂PO₂N 0.87 · β-Li₃PS₄ 1.71 · LATP 2.16 · c-LLZO 0.05 V. 이 논문이 계산한 값이 아니다. | [인쇄] Table 1 · p.7356 |
| **Q2 pustorino2025 가 이어받은 프로토콜** | 이 논문이 내놓는 재사용 절차는 일곱 단계다:<br>① 다면체 (PS₄ · PO₄ · PN₂O₂) 를 보존하는 **화학량론 · 대칭 끝** 슬랩 가운데 γ 가 가장 낮은 것을 고른다 (SI p.2–3).<br>② **Eq. S1**: γ = (E_slab − n_formula μ_bulk − Σ n_i μ_i)/2A. μ_i 는 Li 금속과 평형인 상에서 정한다 (LATP: Ti₃P · TiAl · Li₃P · Li₂O · Table S1).<br>③ 'fracture energy' = 2γ.<br>④ 평면 평균 정전 퍼텐셜로 진공을 정렬하고 일함수를 구한다 (Fig. S3). Li E_F = 진공 − 3 eV [65], Li⁺/Li⁰ 는 Trasatti 관계로 놓는다 (p.7353–7354).<br>⑤ Eg,bulk · Eg,surface · Tg 를 PBE 와 HSE06 으로 구한다.<br>⑥ 0.0046 e Å⁻² 를 넣고 전하밀도 차를 본다 (Fig. 2).<br>⑦ CBM 근처 LDOS 를 '전체 원자' 와 '표면 + 바로 아래 한 층 원자' 로 가른다 (Fig. 3).<br>**pustorino2025 의 원문 · digest 가 이번 요청에 없어 어느 단계를 이어받았는지는 대조하지 못했다.** | 절차 위치는 [인쇄] (각 쪽) · 이어받은 범위는 [미확인] (메인 세션이 pustorino digest 와 대조) |
| **Q3 덴드라이트 판단 기준** | **설계 기준 넷** (p.7357): "A large surface band gap, the surface CBM state above the Li plating potential, being able to localize the additional electrons underneath the surface, and having an electronically insulating SEI or no SEI."<br>· DFT 순위: **Li₂PO₂N > β-Li₃PS₄ ≈ LATP > c-LLZO**.<br>· 실험 순위 (Table 2 · CCD): **LiPON ≈ LATP > β-Li₃PS₄ > c-LLZO**. 어긋난 LATP 는 전자 절연성 SEI 로 해석했다.<br>· CCD 는 "the maximum current density without short-circuiting" 으로 정의한다 (p.7356).<br>· **정량 문턱은 원문에 없다** (몇 eV 이상이면 안전한지). 순위만 준다. '좁은 틈 < 2.2 eV' 라는 정의는 문헌 [66] 을 소환한 것이다 (p.7353). | [인쇄] p.7356–7357 · Table 2 |
| **Q4 부류 — 벽개 · 분리 vs 실측 G_c · K_IC** | 원문의 'fracture energy' 는 〔DFT-2γ 벽개〕 다 (PBE · 이완 표면 · 0 K · 최저 γ 면 하나).<br>· 실측 G_c · K_IC 는 **원문에 없다**. 두 부류는 같은 줄에 두지 않는다.<br>· W_sep · W_ad (서로 다른 상의 계면) 와 입계 분리 에너지도 **원문에 없다**. | [인쇄] p.7356 · 나머지는 '원문에 없음' |
| **Q4′ 입계 (GB) · 점착 모형 쪽** | · phase-field 의 기울기 에너지에 "solid electrolyte GB adhesion energy" 와 짝인 계수 κ_GB 가 있다 (SI p.11). **값은 Table S4 에 없다**.<br>· GB 의 기계 · 전기화학 성질은 phase-field 변수에 비례해 bulk 와 0 사이로 줄인다 (p.7352).<br>· GB 의 전자 성질은 표면과 같다고 *가정* 했다 (p.7352 · p.7354). | [인쇄] SI p.11 · p.7352 · κ_GB 값 [미확인] |

---

## 1. 한 줄 요약

**질문**: 단단한 고체전해질이 Li 덴드라이트를 기계적으로 막을 수 있는가 (p.7351).

**저자의 답**: 기계 물성보다 **내부 결함면 (기공 · 균열 · 입계) 의 전자 성질** 이 지배한다. 근거는 셋이다.
- DFT (PBE · HSE06): 네 SE 가운데 **c-LLZO 만** 표면 띠틈이 크게 줄고 (4.30 → 2.20 eV), 과잉 전자가 표면 La 에 몰린다.
- 이 표면 전자 (0.337 mol L⁻¹) 를 LLZO 다결정 phase-field 에 넣으면 **입계 안쪽에서 고립 Li 핵생성** 이 일어나 침투 깊이가 계단처럼 뛴다.
- 네 SE 의 '표면 전자 기반 순위' 가 문헌의 대칭셀 단락 경향과 맞는다.

**읽는 사람이 알아야 할 것**:
- 'fracture energy' 는 DFT 2γ 다.
- 탄성률은 문헌에서 가져온 값이다.
- phase-field 는 LLZO 한 물질의 '전자 있음 / 없음' 두 경우뿐이다.
- 순위는 4 물질의 정성 비교다. "Dictate" 라는 인과 주장에 비해 근거가 좁다 (§10).

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널 / 년 | DOI | 조성 | 연구 유형 |
|---|---|---|---|---|
| H.-K. Tian · Z. Liu · Y. Ji · L.-Q. Chen\* · Y. Qi\* | *Chem. Mater.* 31, 7351–7359 (2019) | 10.1021/acs.chemmater.9b01967 | c-Li₇La₃Zr₂O₁₂ (무도핑 입방 모형) · β-Li₃PS₄ · Li₁.₁₇Al₀.₁₇Ti₁.₈₃(PO₄)₃ · Li₂PO₂N | DFT (벌크 + 슬랩 · PBE / HSE06) + phase-field (2D · LLZO) · 실험 0 |

**동기** (p.7351):
- Han et al. [18] 이 30 °C 전자 전도도를 c-LLZO 5.5×10⁻⁸ S cm⁻¹, Li₃PS₄ 2.2×10⁻⁹ S cm⁻¹ 로 보고했다 [인쇄 · 문헌 소환]. 본문은 이 Li₃PS₄ 를 "amorphous Li3PS4" 라 적는다.
- 그런데 hybrid DFT 벌크 띠틈은 c-LLZO 5.79 [33] · β-Li₃PS₄ 3.7 eV [34] 이다 [인쇄 · 문헌 소환].
- 그래서 저자는 "neither should have electronic conductivity on the order of 10−8 S cm−1" 라고 쓰고, 이론상으로는 β-Li₃PS₄ 가 더 전도성이어야 한다는 *역설* 을 제기한다.
- 가설: 높은 전자 전도는 벌크가 아니라 내부 확장 결함면 (기공 · 균열 · 입계) 에서 온다. 선행 [43] 의 표면 상태 결과가 이를 받친다 (p.7351–7352).

**목표** (p.7352): "reveal the origin of Li dendrite growth inside SEs by developing a multiscale Li dendrite growth model in SEs with microstructure and internal extended defects".

**논증 흐름** (네 단계):
1. 네 SE 의 표면 · 벌크 TDOS 를 진공 기준으로 정렬한다 (Fig. 1 · Fig. S4).
2. 과잉 전자의 자리를 전하밀도 차 (Fig. 2) 와 LDOS (Fig. 3) 로 본다.
3. 표면 전자 농도를 LLZO phase-field 에 넣고 '실제 (e@GB)' 와 '이상 (없음)' 을 결정 크기 75–500 μm 에서 비교한다 (Fig. 4).
4. 기계 · 열역학 · 전자 기술자 표 (Table 1) 를 문헌 대칭셀 표 (Table 2) 와 대조해 순위를 매기고 설계 기준을 낸다 (p.7356–7357).

---

## 3. 핵심 수치 총정리 ★

### 3a. 기술자 표 — Table 1 전사 (부류별로 나눔 · 원문 값 그대로)

**3a-1. 전단 탄성률 — 문헌 소환** (p.7354 Table 1 · 이 논문은 계산하지 않았다)

| SE | G (GPa) | 부류 | 출처 (원문 참고문헌) |
|---|---|---|---|
| Li₂PO₂N | 30 | 〔문헌 G · 실측〕 (LiPON 박막 나노압입 — 결정 Li₂PO₂N 아님) | [74] Herbert, E. G.; et al. *Thin Solid Films* 2011, 520, 413−418 |
| β-Li₃PS₄ | 6 | 〔문헌 G · 실측 환산〕 | [75] Baranowski, L. L.; et al. *ACS Appl. Mater. Interfaces* 2016, 8, 29573−29579 (원전은 5–6 — 냉간 펠릿 · 상대밀도 80 % 급 · 체적탄성률 10–12 에서 ν 0.29 로 바꾼 값 · 위 끝 12 는 영률이라 고쳐 셈하면 4.7–4.8 [카드 산술] · `baranowski2016_…`) |
| LATP | 56 | 〔문헌 G · DFT〕 | [76] Deng, Z.; et al. *J. Electrochem. Soc.* 2016, 163, A67−A74 |
| c-LLZO | 59 | 〔문헌 G · 실측〕 (열간가압 LLZO) | [77] Ni, J. E.; et al. *J. Mater. Sci.* 2012, 47, 7978−7985 |

**3a-2. 표면 에너지 · 2γ — 〔DFT-γ〕 · 〔DFT-2γ 벽개〕** (PBE · 이완 슬랩 · 0 K)

| SE | 면 · 끝 · 화학량론 (p.7352) | γ (J m⁻²) [인쇄] | 'fracture energy' (J m⁻²) [인쇄 Table 1] | 2γ 재산술 [카드 산술] |
|---|---|---|---|---|
| c-LLZO | (110) · La–Li 대칭 끝 · 화학량론 | 0.85 (비화학량론 Li 과잉 (110): 0.88) | 1.72 | 1.70 (+0.02 어긋남) |
| β-Li₃PS₄ | (100) · S 대칭 끝 · 화학량론 · PS₄ 보존 | 0.19 | 0.38 | 0.38 ✓ |
| LATP | (012) · Li 와 Al 대칭 끝 · 화학량론 | 0.37 (Table S2 012-1-Li: 0.3743) | 0.88 | **0.74 (0.14 어긋남)** |
| Li₂PO₂N | (100) · Li 대칭 끝 · 화학량론 · P(NO)₂ 다면체 보존 | 0.46 | 0.92 | 0.92 ✓ |

**3a-3. 전자 기술자** (Table 1 · 이 논문 계산 · [인쇄])

| SE | PBE Eg,bulk | PBE Eg,surface | PBE Tg | HSE06 Eg,bulk | HSE06 Eg,surface | HSE06 Tg | 과잉 전자 위치 |
|---|---|---|---|---|---|---|---|
| Li₂PO₂N | 5.98 | 4.35 | 2.69 | 6.92 | 5.61 | 2.88 | bulk-O |
| β-Li₃PS₄ | 2.82 | 2.67 | 0.13 | 3.49 | 3.38 | 0.25 | bulk-S,P |
| LATP | 2.42 | 2.24 | 0.47 | 3.31 | 3.05 | 0.07 | bulk-Ti |
| c-LLZO | 4.30 | 2.20 | 1.11 | 5.46 | 2.19 | 1.23 | surface-La |

(단위 eV. Tg = "the energy gap between the Li metal Fermi level to the CBM of the SE" (p.7353).)

**[카드 산술] 파생 수**

| SE | 벌크 − 표면 틈 PBE / HSE | HSE − PBE: Eg,bulk / Eg,surface / Tg | 표면 VBM 의 Li E_F 아래 깊이 (Eg,s − Tg) PBE / HSE |
|---|---|---|---|
| Li₂PO₂N | **1.63** / 1.31 | +0.94 / +1.26 / +0.19 | 1.66 / 2.73 |
| β-Li₃PS₄ | 0.15 / 0.11 | +0.67 / +0.71 / +0.12 | 2.54 / 3.13 |
| LATP | 0.18 / 0.26 | +0.89 / +0.81 / **−0.40** | 1.77 / 2.98 |
| c-LLZO | **2.10** / **3.27** | +1.16 / **−0.01** / +0.12 | 1.09 / 0.96 |

이 표에서 보이는 것:
- 순위가 범함수에 따라 바뀌는지:
  - Eg,surface: PBE 와 HSE 모두 Li₂PO₂N > β > LATP > c-LLZO 로 같다.
  - Eg,bulk: 둘 다 Li₂PO₂N > c-LLZO > β > LATP 로 같다.
  - **Tg 는 순위가 뒤집힌다.** PBE 는 Li₂PO₂N > c-LLZO > LATP > β 인데, HSE 는 Li₂PO₂N > c-LLZO > **β > LATP** 다. 저자의 "the trend between different SEs is the same" (p.7353) 는 띠틈에는 맞고 Tg 에는 맞지 않는다.
- c-LLZO 표면 띠틈만 HSE06 으로 열리지 않는다 (−0.01 eV). 원문은 이를 논의하지 않는다.

**3a-4. 환원 전위 vs Li (V)** — 문헌 [38] (Zhu · He · Mo, *J. Mater. Chem. A* 2016, 4, 3253−3266) 소환

| Li₂PO₂N | β-Li₃PS₄ | LATP | c-LLZO |
|---|---|---|---|
| 0.87 | 1.71 | 2.16 | 0.05 |

### 3b. 표면 구조 선택 — LATP 시험 슬랩 전부 (Table S2 · SI p.7 · [인쇄] · 0.37 고름)

| 이름 | 화학량론? | 원자 비 | Al 위치 | γ (J m⁻²) |
|---|---|---|---|---|
| 001-1-O | 비화학량론 | Li₁₂Al₂Ti₂₂P₃₆O₁₄₄ | top-bottom | 1.4394 |
| 001-2-O | 비화학량론 | Li₁₂Al₂Ti₂₂P₃₆O₁₄₄ | middle | 1.2068 |
| 001-3-Li | 비화학량론 | Li₁₆Al₂Ti₂₂P₃₆O₁₄₄ | top-bottom | 0.4282 |
| 001-4-Li | 비화학량론 | Li₁₆Al₂Ti₂₂P₃₆O₁₄₄ | middle | 0.4258 |
| **012-1-Li** (선택) | 화학량론 | Li₁₄Al₂Ti₂₂P₃₆O₁₄₄ | top-bottom-1 | **0.3743** |
| 012-2-Li | 화학량론 | 〃 | top-bottom-2 | 0.3741 |
| 012-3-Li | 화학량론 | 〃 | top-bottom-3 | 0.3736 |
| 012-4-Li | 화학량론 | 〃 | middle-1 | 0.4722 |
| 012-5-Li | 화학량론 | 〃 | middle-2 | 0.4732 |
| 012-6-Li | 화학량론 | 〃 | middle-3 | 0.4727 |
| 012-7-Li | 비화학량론 | Li₂₀Al₂Ti₂₂P₃₆O₁₅₆ | top-bottom | 2.6460 |
| 012-8-Li | 비화학량론 | Li₂₀Al₂Ti₂₂P₃₆O₁₅₆ | middle | 2.7123 |
| 012-9-O | 비화학량론 | Li₁₄Al₂Ti₂₂P₄₂O₁₈₀ | top-bottom | 2.3751 |
| 012-10-O | 비화학량론 | Li₁₄Al₂Ti₂₂P₄₂O₁₈₀ | middle | 2.1878 |

읽는 법:
- [카드 산술] Li₁₄Al₂Ti₂₂P₃₆O₁₄₄ 는 Li₁.₁₇Al₀.₁₇Ti₁.₈₃(PO₄)₃ 의 12 배다 (12 × 1.17 ≈ 14 · 12 × 0.17 ≈ 2 · 12 × 1.83 ≈ 22) → 화학량론 ✓.
- γ 폭은 0.3736–2.7123 J m⁻² 로 7 배가 넘는다 [카드 산술]. 끝과 화학량론을 어떻게 고르느냐가 2γ '파괴 에너지' 를 좌우한다는 뜻이다.
- 가장 낮은 것은 012-3-Li (0.3736) 인데 012-1-Li (0.3743) 를 골랐다. 차이는 0.0007 J m⁻² 로 무시할 수준이다 (SI p.7).
- Al 을 표면에 둔 경우 (top-bottom) 가 중앙에 둔 경우 (middle) 보다 약 0.1 J m⁻² 낮다 [카드 산술: 0.4722 − 0.3743 ≈ 0.098].

**화학 퍼텐셜** (Table S1 · SI p.7 · eV/atom · [인쇄]):
- c-LLZO [21]: Li −1.904 · La −5.165 · Zr −8.481 · O −10.542
- LATP: Li −1.904 · Al −2.537 · Ti −8.111 · P −7.931 · O −10.377
- LATP 의 Li 와 평형인 상은 Ti₃P · TiAl · Li₃P · Li₂O [11] 이다 (SI p.6).

### 3c. 에너지 정렬 — Li E_F · Li⁺/Li⁰ · 진공

| 양 | 본문 [인쇄] | Fig. 1 (PBE) [판독 ±0.05 eV] | Fig. S4 (HSE06) [판독 ±0.05 eV] |
|---|---|---|---|
| Li E_F 의 x 축 위치 | — | ≈ 1.12 | ≈ 1.04 |
| Li⁺/Li⁰ 의 x 축 위치 | — | ≈ 2.73 | ≈ 2.42 |
| 진공의 x 축 위치 | — | ≈ 4.12 | ≈ 4.04 |
| 진공 − Li E_F | **3 eV** (Li 일함수 [65] · p.7353) | ≈ 3.0 | ≈ 3.0 |
| Li⁺/Li⁰ − Li E_F | **1.77 eV** (p.7354) | ≈ 1.6 | ≈ 1.4 |
| 진공 − Li⁺/Li⁰ | **1.39 eV** (Trasatti · −3.04 V vs SHE · p.7354) | ≈ 1.4 | ≈ 1.6 |

⚠ 본문 두 수를 더하면 1.77 + 1.39 = **3.16 eV** [카드 산술] 로, 본문이 쓴 Li 일함수 3 eV 와 맞지 않는다. Fig. 1 은 '1.6 / 1.4' 로, Fig. S4 는 '1.4 / 1.6' 으로 그려져 있다 (§14 ①).

**슬랩 일함수 Φ** (Fig. S3 · SI p.9 · 그림 안 글자 [인쇄] · **쪽 그림으로 봄 (크롭 아님)** · 단위 eV)

| 슬랩 | PBE: V_vac · E_F · Φ · V_slab^interior | HSE06: V_vac · E_F · Φ · V_slab^interior |
|---|---|---|
| Li₂PO₂N | 3.98 · −0.65 · 4.63 · −14.64 | 3.88 · −1.78 · 5.66 · [미확인: 글자 겹침] |
| Li₃PS₄ | 4.97 · −0.50 · 5.47 · [미확인: 글자 겹침] | 5.06 · −0.91 · 5.97 · [미확인] |
| LATP | 3.97 · −1.00 · 4.97 · −14.06 | 3.95 · −1.89 · 5.84 · −12.50 |
| LLZO | 4.26 · 0.12 · 4.13 · −15.11 | 4.20 · 0.17 · 4.03 · −13.15 |

- [카드 산술] Φ = V_vac − E_F 를 여덟 칸 모두 검산했다: 4.63 · 5.47 · 4.97 · 4.14 (인쇄 4.13 · 반올림) · 5.66 · 5.97 · 5.84 · 4.03 → 맞다.
- 절연체 슬랩의 E_F 가 띠틈 어디에 놓였는지는 원문에 없다 [미확인]. 그래서 이 Φ 는 '정렬용 기준' 이지 물리적 일함수와 같다고 보장되지 않는다.

### 3d. 과잉 전자 · 표면 전자 농도

**Table S3** (SI p.10 · [인쇄])

| 슬랩 | 단위 셀 단면적 (Å²) | 넣은 과잉 전자 | 단위 면적당 (# Å⁻²) |
|---|---|---|---|
| c-LLZO | 118.23 | 0.5460 | 0.0046 (넷 공통) |
| LATP | 216.54 | 1 | 〃 |
| β-Li₃PS₄ | 50.31 | 0.2323 | 〃 |
| Li₂PO₂N | 25.30 | 0.1168 | 〃 |

[카드 산술]:
- 0.0046 e Å⁻² ≈ 7.4 μC cm⁻² 다 (1 e Å⁻² = 1602 μC cm⁻²).
- 슬랩에는 표면이 둘이다. 전자가 두 표면에 나뉜다면 표면 하나에 약 0.0023 e Å⁻² 다. 원문의 "per unit area at the surface" 가 둘 중 어느 쪽인지는 [미확인] 이다.

**phase-field 입력 c_e** (= c_surf)
- 값: **0.337 mol L⁻¹** [인쇄 p.7355 · SI p.14].
- 출처: *비화학량론* c-LLZO 표면 (Li 편석 · 금속성) 의 DOS 를 Eq. S7 에 넣었다. c_surf ≈ λ_T D(ε_F) k_B T, λ_T = 1.
- 저자는 이것을 "a “worst” scenario for Li-dendrite nucleation" 이라 부른다 (SI p.13).

[카드 산술] 역산한 D(ε_F) (T = 298 K · SI p.17):
- 0.337 mol L⁻¹ × 6.022×10²³ / 10²⁷ Å³ L⁻¹ = 2.03×10⁻⁴ e Å⁻³
- ÷ k_BT 0.02568 eV → D(ε_F) ≈ **7.9×10⁻³ states eV⁻¹ Å⁻³**. 원문에 이 값은 인쇄되어 있지 않다.

[카드 산술] 정규화한 c̃_e = c_e / c₀ = 0.337 / 42.2 ≈ **0.0080**. 단, c₀ 로 정규화한다는 것은 p.7353 의 "c̃i = ci/c0 … (i = Li+, e−)" 에서 가져온 가정이다. Eq. S8 이 c_surf 를 정규화했는지는 [미확인] 이다.

### 3e. phase-field 결과 수치 (Fig. 4 · p.7355)

조건: 500 × 500 μm · 2D · 800 s · 일정 과전압 −0.1 V.

| 결정 크기 (μm) | 경우 | 800 s 침투 깊이 (μm) [판독 Fig. 4i ±10] | 800 s 금속 Li 양 (μm³) [판독 Fig. 4j ±400] | 고립 핵생성 계단 [판독] |
|---|---|---|---|---|
| 500 | e@GB | ≈ 195 | ≈ 2400 | 표지 없음 |
| 300 | e@GB | ≈ 205 | ≈ 5000 | 표지 없음 |
| 150 | e@GB | ≈ 360 | ≈ 12400 | **있음** · ≈160→200 s 사이 ≈25 → ≈195 μm · j 의 화살표 ≈215 s |
| 75 | e@GB | ≈ 290 | ≈ 14700 | **있음** · ≈120→160 s 사이 ≈22 → ≈140 μm · j 의 화살표 ≈175 s |
| 500 · 300 · 150 · 75 | Ideal (전자 없음) | 넷 다 ≈ 90–110 (점선이 겹쳐 계열 구분 판독 불확실) | ≈1600 (500) · ≈3100 (300) · ≈4000 (150) · ≈6400 (75) | 없음 (연속 성장) |

[카드 산술 · 판독값으로] e@GB ÷ Ideal 비율 (800 s):

| 결정 크기 (μm) | 침투 깊이 | 금속 Li 양 |
|---|---|---|
| 500 | ≈ 1.9 | ≈ 1.5 |
| 300 | ≈ 1.9 | ≈ 1.6 |
| 150 | ≈ 3.6 | ≈ 3.1 |
| 75 | ≈ 2.7–3.2 | ≈ 2.3 |

관측 두 가지:
- **침투 깊이는 결정 크기에 단조롭지 않다.** 150 μm (≈360) 가 75 μm (≈290) 보다 깊다.
- **금속 Li 양은 단조롭다.** 75 > 150 > 300 > 500 순이다. 본문은 "an increasing trend in the total amount of metallic Li in SE (Figure 4j)" 라고만 쓴다 (p.7356). 깊이가 단조롭다고는 쓰지 않았다.

### 3f. 문헌 소환값 (이 논문이 잰 것 아님)

**Table 2 — 대칭셀 Li|SE|Li 문헌 표** (p.7356 · [인쇄 · 소환])

| SE | 전류 밀도 (mA cm⁻²) | 면적 용량 (mAh cm⁻²) | 단락? | 사이클 수 | 온도 (°C) | 참고 |
|---|---|---|---|---|---|---|
| c-LLZO (Al-substituted) | 0.046 | 0.092 | no | 20 | RT | 9 |
| c-LLZO (Al-substituted) | 0.049 | 0.098 | no | 5 | RT | 78 |
| c-LLZO (Ta-substituted) | 0.05 | — | yes | — | 25 | 18 |
| c-LLZO (Ta-substituted) | 0.1 | 0.41 | yes | 10 | 25 | 19 |
| c-LLZO (Ta-substituted) | 0.3 | 0.15 | yes | 5 | RT | 20 |
| β-Li₃PS₄ | 0.1 | 0.2 | no | 20 | 25 | 55 |
| β-Li₃PS₄ | 0.3 | — | no | 500 | RT | 79 |
| β-Li₃PS₄ | 0.38 | 1.5 | yes | 4 | RT | 24 |
| β-Li₃PS₄ | 0.75 | — | no | 24 | RT | 32 |
| LATP | 0.1 | 0.1 | no | 19 | RT | 80 |
| glass-LATP | 0.1 | 0.1 | no | 5 | RT | 81 |
| LATP | 0.01 | 0.01 | no | 300 | RT | 82 |
| LiPON | 0.3 | — | no | — | 25 | 18 |

**그 밖의 소환값** [인쇄 · 소환]
- 전자 전도도 (30 °C · [18]): c-LLZO 5.5×10⁻⁸ · Li₃PS₄ 2.2×10⁻⁹ S cm⁻¹ (p.7351 · p.7357)
- hybrid DFT 벌크 띠틈: c-LLZO 5.79 [33] · β-Li₃PS₄ 3.7 eV [34] (p.7351)
- 덴드라이트 · 단락이 여전히 보이는 전류: ">1 mA cm−2" [19, 32] (p.7351)
- LiPON · LATP 가 전류를 흘릴 때의 과전압 "around 4 V" [18, 80] (p.7357)
- 본문의 CCD 요약: "around 0.05−0.1 mA/cm2 for c-LLZO and 0.75 mA/cm2 for β-Li3PS4" (p.7357). §14 ⑩ 참고.
- SI p.13 의 LLZO 전도도: 전자 ~10⁻⁸ S cm⁻¹ [27] · Li 이온 ~10⁻⁴ S cm⁻¹ [28]
- SI p.1 의 Al 도핑 입방 조성 예: Li₆.₂₄Al₀.₂₄La₃Zr₂O₁₁.₉₈ [1]
- SI p.2 의 LATP: 이온 전도도 최대는 x = 0.3 [8]
- SI p.3 의 NaTi₂(PO₄)₃ HRTEM 면간 거리 6.1 Å [14] 와 LATP (012) 방향 Ti–Ti 6.0 Å 비교

---

## 4. 재료 & 방법 — 같은 축을 흉내 낼 때 필요한 조건 전부

### 4a. DFT 공통 (p.7352 · SI p.6 · SI p.8)

| 항목 | 값 | 표지 |
|---|---|---|
| 코드 | VASP ("Vienna Ab initio Simulation Package" [53]) · 판 번호 없음 | [인쇄] · 판 [미확인] |
| 핵–가전자 | PAW [54] · 어떤 PAW 퍼텐셜 (가전자 배치) 을 썼는지 없음 | [인쇄] · 종류 [미확인] |
| 범함수 | GGA-PBE (본문 결과 · 표면 에너지) + HSE06 (비교 · Table 1 · Fig. S4) | [인쇄] |
| HSE06 세부 | 혼합 비율 · 가림 매개변수 · 구조 재이완 여부 · HSE 용 k 격자 없음 | [미확인] |
| DFT+U | 쓰지 않음 — "Since the Zr in c-LLZO and the Ti in LATP are early-transition metals, it may not be necessary to apply Hubbard-type correction U" (SI p.6 · p.8) | [인쇄] |
| vdW | 언급 없음 | [미확인] |
| 스핀 분극 | 언급 없음 | [미확인] |
| 전자 수렴 | 에너지 차 10⁻⁵ eV | [인쇄] |
| 이온 이완 | 모든 힘 < 0.03 eV Å⁻¹ | [인쇄] |
| 이완 중 점유 | Gaussian smearing 0.1 eV | [인쇄] |
| ENCUT | 600 eV (c-LLZO · LATP · Li₂PO₂N · 1 meV/atom 수렴) · 500 eV (β-Li₃PS₄) | [인쇄] (본문 표기 'Li2PON2' 는 오타) |
| k 격자 — 벌크 | Monkhorst–Pack 3×3×3 (c-LLZO · Li₂PO₂N · β-Li₃PS₄) · 3×3×1 (LATP) | [인쇄] |
| k 격자 — 슬랩 이완 | 3×3×1 (넷 모두) | [인쇄] |
| DOS · 전하밀도 | tetrahedron + Blöchl 보정 · 11×11×1 | [인쇄] |
| 진공 두께 · 쌍극자 보정 | 없음. Fig. S1 판독상 c-LLZO · LATP · Li₂PO₂N 슬랩은 셀 높이의 ≈46–48 %, β-Li₃PS₄ 는 ≈65 % 를 차지한다 (축척 없음 · 비율만) | [미확인] · 비율 [판독] |
| 전하 띤 슬랩 (과잉 전자) 의 배경 전하 처리 | 없음 | [미확인] |

### 4b. 물질별 원자 모형 (SI p.1–3 · 본문 p.7352)

**c-LLZO**
- 무도핑 입방 Li₇La₃Zr₂O₁₂ · Ia3̄d · 8 화학식 · **192 원자** [인쇄 SI p.1].
- [카드 산술] Li₅₆La₂₄Zr₁₆O₉₆ = 192 ✓.
- Li 는 24d · 96h 부분 점유 자리에 Cussen · O'Callaghan · Xie 배치 원칙으로 놓았다. 정전기적으로 불리한 배치를 피하는 방식이다.
- 벌크는 선행 [5] 에서 가장 낮은 에너지의 Li 배열 하나를 가져왔다. 표면 (110) La–Li 끝 화학량론도 [5] 에서 가져왔다.
- **무질서 처리 = 단일 배열**. SQS 나 배열 평균은 하지 않았다.

**β-Li₃PS₄** (Pnma)
- 실험 (XRD [6]) 점유: 8d 가득 · 4b 70 % · 4c 30 %.
- SI 는 계산 연구 [7] 의 "8d and 4d fully occupied but 4c empty" 를 골랐다고 쓴다 (SI p.2). 본문 p.7352 는 "Li atoms were distributed 70% and 30% at 4b and 4c sites" 로 쓴다 (§14 ⑤).
- "A bulk β-Li3PS4 unit cell consists of 16 atoms" (SI p.2).
- (100) S 대칭 끝. 표면 에너지는 PS₄ 층 6 개 이상에서 수렴한다.
- **무질서 처리 = 단일 질서 배열**.

**LATP** (R3̄c)
- 단위 셀 6 화학식. Li₁.₁₇Al₀.₁₇Ti₁.₈₃(PO₄)₃ 이면 Li 7 개다 ([11] 과 같은 선택).
- Li(1) 는 6b 에 가득 찬다. Li(2) 는 6a [9] 와 36f [10, 13] 가운데 **36f** 를 골랐다.
- LiTi₂(PO₄)₃ 의 Ti 하나를 **무작위로** Al 로 바꾸고, 그 주변 36f 에 Li 를 두었다 [13].
- 표면은 PO₄ 를 보존하는 (001) · (012) 를 시험했다 (Fig. S2 · Table S2).
- (012) 만 Li 끝 화학량론 대칭이 가능했다. 표면 O (TiO₆ 에서 온 것) 와 Li 50 % 를 지우고 Al 을 표면층에 두었다 (SI p.3).

**LiPON → Li₂PO₂N** (Cmc2₁)
- ALD-LiPON 조성 Li₂PO₂N [15] ("SD-Li2PO2N") · 구조 [16] · 4 화학식/셀.
- 표면은 [5, 17] 에서 가져왔다. (100) · PN₂O₂ 보존 · 양끝 Li.
- Li₁₆P₈O₁₆N₈ 4 층 이상에서 수렴한다.

### 4c. 표면 에너지 (Eq. S1 · SI p.6)

γ = (1/2A)(E_slab − n_formula μ_bulk − Σ n_i μ_i)

- A = 단면적 · n_formula = 정수 화학식 수 · n_i = 화학량론을 넘는 원소 i 의 수 · μ_i = Li 금속과 평형인 상들의 총에너지로 정한 화학 퍼텐셜.
- LATP 의 경우 (SI p.6):
  - E(Ti₃P) = 3μ_Ti + μ_P
  - E(TiAl) = μ_Ti + μ_Al
  - E(Li₃P) = 3μ_Li + μ_P
  - E(Li₂O) = 2μ_Li + μ_O
  - E(Li_BCC metal) = μ_Li
- c-LLZO 의 μ 는 [21] (Thompson 2017) 에서 가져왔다.

### 4d. 전자 구조 분석 (p.7353–7354 · SI p.8–10)

1. 화학량론 슬랩의 TDOS 를 계산하고, 일함수 (Fig. S3) 로 진공 기준에 맞춘다. 벌크 CBM 은 하늘색 점선으로 함께 표시한다 (Fig. 1 · Fig. S4).
2. Li E_F 는 Li 일함수 3 eV [65] 로 놓는다. Li⁺/Li⁰ 는 "−3.04 eV with respect to the standard hydrogen potential" 과 Trasatti [67, 68] 로 놓는다.
3. 과잉 전자 0.0046 e Å⁻² 를 이완된 슬랩에 넣고 "slab with extra electrons minus neutral slab" 의 전하밀도 차를 그린다 (SI p.10). 등치면 값은 "the plotted charge density is the same across different materials" 가 되도록 골랐다고만 쓰고 값은 주지 않았다 [미확인].
4. LDOS 는 CBM 근처만 그린다. "the dashed lines stand for the contribution from only the atoms on the surface, or the first layer underneath the surface" (p.7354).

### 4e. phase-field 모형 (p.7352–7353 · SI p.11–17)

**변수**: N + 1 개의 비보존 변수 {ξ, ϕ₁ … ϕ_N}.
- Li 금속 = {1, (0 … 0)}
- i 번째 SE 결정 = {0, (0 … 1 … 0)}
- 미지정 내부 결함 = {0, (0 … 0)}

**총 에너지 (Eq. 1 · Eq. S2)**: F = ∫[f_local + f_grad + f_elec + f_mech] dV
- f₀ = Aξ²(1−ξ)² + Σ Bϕ_g²(1−ϕ_g)² + ΣΣ (C/2)ϕ_p²ϕ_q² + Σ (D/2)ξ²ϕ_g², 여기서 A = B = 1 · C = D = 3 (SI p.11).
- f_grad 의 계수 κ_ξ · κ_ϕ · κ_GB 는 각각 Li 표면 에너지 · SE 표면 에너지 · **SE 입계 점착 에너지** 와 짝이다.
- Li 표면 이방성: κ_ξ = κ₀[1 + δcos(ωθ)]², ω = 4 (bcc Li).
- f_mech = ½C_ijkl(ε − ε⁰)(ε − ε⁰). 보간 함수 h(ξ) = ξ³(10 − 15ξ + 6ξ²) (SI p.12).

**전개식**:
- Li 상 (Eq. 2): ∂ξ/∂t = −L_σ^ξ(∂f₀/∂ξ + ∂f_mech/∂ξ − κ_ξ∇²ξ) − L_η h′(ξ)[−c̃_Li⁺ c̃_e exp(−αFη/RT) + exp((1−α)Fη/RT)] + δ_N
- SE 결정 (Eq. 3): Allen–Cahn.
- 수송 (Eq. S4): Nernst–Planck. c_s = 7.64×10⁴ mol m⁻³ (Li 금속 자리 밀도).
- 전위 (Eq. S5): ∇·[σ∇φ] = I_R, I_R = nFc_s ∂ξ/∂t.

**핵생성 (Eq. 4 · Eq. S10–S13)**:
- δ_N = 1 일 조건: P_N = 1 − exp(−J*Δt) > random[0, 1].
- J* = J₀* exp(−σ_inhomo ΔG*/RT). SI 에서는 k_bT 로 쓴다 (§14 ⑦).
- ΔG* = 16πγ³V_m²/3Δμ², Δμ̄ = Fη.
- 가정 셋: 핵생성 시간 ≪ Δt · 가장 작은 격자 체적이 초기 핵 · Δt 안의 기대 핵 수 = J*Δt (p.7353).

**표면 전자 (Eq. S8–S9)**:
- c_e(x,t) = ξ + Σ c_surf(1−ξ)²(1−ϕ_i)χ_i
- χ_i = 1 (|ϕ_i − 0.5| < h), h = 0.05.
- 결과적으로 전자는 각 결정 가장자리의 얇은 띠에만 있다.

**수치 설정**:
- COMSOL Multiphysics 5.2 · FE · 암시적 시간 적분 · Δt = 0.2 s.
- 500 × 500 μm · 200 × 200 적응 격자 · 최소 격자 1 μm · 시뮬레이션 800 s.
- 양극 반대편에 Dirichlet 조건 c₀ ≈ 42.2 mol L⁻¹ ("calculated from an ideal LLZO supercell").
- 일정 과전압 −0.1 V ("to mimic the constant voltage plating condition").
- 초기 다결정은 grain growth 코드 [63, 64] 로 만들었다.
- **모든 SE 에 bulk c-LLZO 성질을 썼다** (p.7355).
- 결정 수 · 무작위 핵생성 실현 수 (seed) 는 [미확인] 이다.

**Table S4 전사** (SI p.16 · [인쇄])

| 양 | 기호 · 단위 | Li 실값 | LLZO 실값 | 정규화 식 (원문) | 정규화 Li | 정규화 LLZO |
|---|---|---|---|---|---|---|
| 계 크기 | l · m | 5.0×10⁻⁴ (공통) | | l̃ = l/l₀ | 5 | |
| 시간 단계 | Δt · s | 0.2 (공통) | | Δt̃ = Δt/t₀ | 5.0×10⁻⁵ | |
| 계면 이동도 | L_σ · m³ (J·s)⁻¹ | 2.5×10⁻⁶ | 1.5×10⁻⁸ | L̃_σ = L_σ·(E₀·t₀) | 1.5×10⁵ | 9.0×10² |
| 장벽 높이 | W · J m⁻³ | 1.18×10⁶ | 2.05×10⁶ | W̃ = W/E₀ | 0.08 | 0.14 |
| 기울기 계수 | κ₀ · J m⁻¹ | 3.68×10⁻⁶ | 6.38×10⁻⁶ | κ̃₀ = κ₀·(E₀/l₀²) | 2.45×10⁻⁵ | 4.25×10⁻⁵ |
| 이방성 | δ · — | 0.03 | 0 | — | 0.03 | 0 |
| Li⁺ 확산 계수 | D · m² s⁻¹ | 1.0×10⁻¹⁵ | 1.0×10⁻¹² | D̃ = D/(l₀²/Δt₀) | 4.0×10⁻⁴ | 0.4 |
| 전도도 | σ · S m⁻¹ | 1.0×10⁷ | 1.0×10⁻⁵ | σ̃ = σ·(Δt₀RT)/(c₀F²l₀²) | 2.51×10⁷ | 2.51×10⁻⁵ |
| Young 률 | E · J m⁻³ | 4.9×10⁹ | 1.5×10¹¹ | Ẽ = E/E₀ | 3.27×10² | 1.00×10⁴ |
| Poisson 비 | ν · — | 0.362 | 0.257 | — | 0.362 | 0.257 |
| 전기화학 전인자 | L_η · s⁻¹ | 0.005 | — | L̃_η = L_η·t₀ | 20 | — |
| 대칭 인자 | α · — | 0.5 | — | — | 0.5 | — |
| 핵생성 전인자 | J₀* · — | 200 | — | — | 200 | — |
| 비균질 보정 | σ_inhomo · — | 1 | — | — | 1 | — |

정규화 상수: l₀ = 1×10⁻⁴ m · E₀ = 1.5×10⁷ J m⁻³ · c₀ = 42.2×10³ mol m⁻³ · Δt₀ = 4×10³ s · T = 298 K (SI p.16–17).

**[카드 산술] 정규화 검산**
- 맞는 것: l̃ · Δt̃ · L̃_σ (2.5×10⁻⁶ × 6×10¹⁰ = 1.5×10⁵ ✓ · 1.5×10⁻⁸ × 6×10¹⁰ = 900 ✓) · W̃ (0.079 · 0.137) · D̃ (l₀²/Δt₀ = 2.5×10⁻¹² → 4.0×10⁻⁴ · 0.4 ✓) · σ̃ (Δt₀RT/(c₀F²l₀²) = 9.91×10⁶/3.93×10⁶ ≈ 2.52 → 2.52×10⁷ · 2.52×10⁻⁵ ≈ 인쇄 2.51 ✓) · Ẽ ✓ · L̃_η ✓.
- **κ̃₀ 만 식이 틀렸다.** 인쇄값은 κ₀/(E₀ l₀²) 와 맞는다 (3.68×10⁻⁶/0.15 = 2.45×10⁻⁵ ✓ · 6.38×10⁻⁶/0.15 = 4.25×10⁻⁵ ✓). 인쇄된 식 κ₀·(E₀/l₀²) 를 그대로 계산하면 5.5×10⁹ 가 나온다 (§14 ⑧).

**[카드 산술] phase-field 계면 에너지 ↔ DFT γ**
- 가정: f₀ 의 이중 우물 항에 W 를 곱하고, f_grad = ½κ(∇ξ)² 로 둔다 (원문은 W 의 자리를 명시하지 않는다).
- 1 차원 평형 계면 에너지는 γ_PF = √(2κ₀W)/6 이다.
  - LLZO: √(2 × 6.38×10⁻⁶ × 2.05×10⁶)/6 = √26.2/6 ≈ **0.85 J m⁻²** → DFT c-LLZO γ 0.85 (p.7352) 와 같다.
  - Li: √(2 × 3.68×10⁻⁶ × 1.18×10⁶)/6 ≈ **0.49 J m⁻²**.
- 길이 척도 √(κ₀/W) 는 LLZO ≈ 1.8 μm, Li ≈ 1.8 μm 다.
- 본문의 "The properties of bulk c-LLZO (i.e., elastic moduli, Li ion conductivity, surface energy, etc.) were used" (p.7355) 와 맞는다. DFT γ 가 연속체로 넘어간 경로다.

**[카드 산술] 전도도 σ_SE 의 정체**
- σ_SE = 1.0×10⁻⁵ S m⁻¹ = 1.0×10⁻⁷ S cm⁻¹.
- SI p.13 이 인용한 LLZO 전자 전도도 (~10⁻⁸ S cm⁻¹) 의 10 배이고, Li 이온 전도도 (~10⁻⁴ S cm⁻¹) 의 1/1000 이다.
- D_SE 와 c₀ 로 Nernst–Einstein 을 쓰면 σ = c₀F²D/(RT) = 4.22×10⁴ × 9.31×10⁹ × 10⁻¹² / 2478 ≈ **0.16 S m⁻¹ (≈ 1.6×10⁻³ S cm⁻¹)** 다.
- σ 가 이온 · 전자 · 총 전도도 가운데 무엇인지 원문은 밝히지 않는다 [미확인].

---

## 5. 결과 — 절별 상세 (그림 실독)

### 5.1 Fig. 1 — 네 표면 TDOS (PBE · 진공 정렬 · p.7353) · 첨부로 봄

**축**
- x = Energy (eV) −2 → 6, 눈금 0.5.
- y = TDOS (states/eV) 0 → 2000, 물질마다 500 씩 띄웠다 [판독]: c-LLZO 0–500 · LATP 500–1000 · β-Li₃PS₄ 1000–1500 · Li₂PO₂N 1500–2000. 각 칸 안에서 봉우리는 칸 위끝에서 잘린다.
- "The filled states stand for valence bands and the unfilled states are conduction bands" [인쇄 p.7353].

**위쪽 화살표** [판독 ±0.05 eV]: Li E_F ≈ 1.12 (검은 세로선) · Li⁺/Li⁰ potential ≈ 2.73 · Vacuum ≈ 4.12.

**물질별 특징점** (x 위치 · eV · ±0.05)

| 물질 | VB 위끝 [판독] | 표면 CB 시작 [판독] | CB 주요 특징 [판독] | 벌크 CBM 점선 [판독] | Table 1 PBE 로 예상한 VBM / CBM [카드 산술: Li E_F 1.12 기준 VBM = 1.12 − (Eg,s − Tg) · CBM = 1.12 + Tg] |
|---|---|---|---|---|---|
| c-LLZO | ≈ 0.0 (−0.2–0 사이 가시) | ≈ 2.25 | 외딴 봉우리 ≈2.30 (높이 ≈190) · 작은 구조 ≈2.9–3.3 (≤ ≈110) · 주 CB 는 ≈3.5 부터 올라 ≈3.7–4.8 에서 칸 위끝에 잘리고 ≈4.85 에서 0 | ≈ 4.32 (진공보다 ≈0.2 위) | +0.03 / 2.23 ✓ |
| LATP | ≈ −0.88 (마지막 가시) | ≈ 1.47 | ≈1.47–2.2 조밀 · 잘림 · 가시 ≈2.72 · 띠 ≈3.55–4.4 (기준선 위 ≈150) · 가시 ≈5.25 (기준선 위 ≈340) | ≈ 1.58 | −0.65 / 1.59 (판독과 0.1–0.2 차) |
| β-Li₃PS₄ | ≈ −1.35 | ≈ 1.15–1.2 | 최대 ≈2.75 · ≈3.3–3.4 (둘 다 잘림) · ≈4.55 에서 끝 | ≈ 1.45 | −1.42 / 1.25 ✓ |
| Li₂PO₂N | ≈ −0.52 · 골 ≈ −1.3 (기준선 위 ≈20) | ≈ 3.82 | 6 eV 까지 느리게 오름 | ≈ 5.25 (진공보다 ≈1.1 위) | −0.54 / 3.81 ✓ |

**아래 화살표** (c-LLZO 칸만): E_g,surface 는 ≈0 → ≈2.25, T_g 는 ≈1.12 → ≈2.25 [판독]. Table 1 의 2.20 · 1.11 과 맞는다.

**본문 주장과 대조**:
- "both the bulk and surface CBM are below the Li-plating voltage for β-Li3PS4 and LATP" — 그림이 맞다. 두 물질의 CBM (≈1.2 · ≈1.5) 이 도금선 (≈2.73) 아래다.
- "the CBM for bulk c-LLZO is above the Li+/Li0 potential, the surface state is not" — 그림이 맞다 (≈4.32 > 2.73 > ≈2.3).
- "for c-LLZO, the bulk CBM is higher than the vacuum level, indicating a negative electron affinity, whereas the surface state is below the vacuum level" — 그림이 맞다.
- ⚠ **Li₂PO₂N 도 같은 꼴이다** [판독]: 벌크 CBM 점선 ≈5.25 는 진공 ≈4.12 위에, 표면 CBM ≈3.82 는 진공 아래에 있다. 그런데 본문은 이 전자 친화도 논리를 c-LLZO 에만 적용한다 (§10 ④).

### 5.2 Fig. S4 — HSE06 TDOS (SI p.10) · 첨부로 봄

**축**
- x −3 → 6, 눈금 0.5.
- y 0 → 160, 20 씩 8 줄. 아래부터 c-LLZO-bulk · c-LLZO-surface · LATP-bulk · LATP-surface · β-Li₃PS₄-bulk · β-Li₃PS₄-surface · Li₂PO₂N-bulk · Li₂PO₂N-surface.
- 봉우리가 매끈한 Gaussian 모양으로 퍼져 있다.

**표지선** [판독 ±0.05]: Li E_F ≈ 1.04 (실선) · Li⁺/Li⁰ ≈ 2.42 (실선) · Vacuum ≈ 4.04 (점선).

**줄별 특징점** (eV · ±0.1)

| 줄 | VB 위끝 [판독] | CB 시작 / 첫 봉우리 [판독] | Table 1 HSE 로 예상한 표면 VBM / CBM [카드 산술: Li E_F 1.04 기준] |
|---|---|---|---|
| c-LLZO-bulk | ≈ −0.15 | ≈ 5.5 / 봉우리 ≈5.6 · ≈5.85 | — |
| c-LLZO-surface | ≈ −0.4 | ≈ 2.45 / ≈2.62 (높이 기준선 위 ≈11) · 다음 ≈3.7 (잘림) · ≈4.2 | +0.08 / 2.27 |
| LATP-bulk | ≈ −2.25 | ≈ 1.6 (≈1.8 부터 잘림) | — |
| LATP-surface | ≈ −2.1 (골 ≈ −2.55) | ≈ 1.3 | −1.94 / 1.11 |
| β-bulk | ≈ −2.25 | ≈ 1.65 / ≈1.85 · ≈2.15 · ≈2.5 (잘림) | — |
| β-surface | ≈ −2.3 | ≈ 1.5 (잘림) · 골 ≈2.15 | −2.09 / 1.29 |
| Li₂PO₂N-bulk | ≈ −1.95 | ≈ 5.45 / ≈5.6 | — |
| Li₂PO₂N-surface | ≈ −1.95 | ≈ 4.05 / ≈4.25 · ≈5.0 · ≈5.5 | −1.69 / 3.92 |

**관측**:
- 그림에서 읽은 표면 틈 (CB 시작 − VB 끝) 은 c-LLZO ≈2.8 · LATP ≈3.4 · β ≈3.8 · Li₂PO₂N ≈6.0 이다. Table 1 HSE 값 (2.19 · 3.05 · 3.38 · 5.61) 보다 0.35–0.6 eV 크다.
- Gaussian 퍼짐은 겉보기 틈을 *줄이는* 쪽으로 작용하므로 퍼짐으로는 설명되지 않는다. 원문 안에서 원인을 가를 수 없어 불일치로 단정하지 않는다. 수치 인용은 Table 1 [인쇄] 을 쓴다.
- **c-LLZO-surface 의 첫 CB 봉우리 (≈2.62) 는 Li⁺/Li⁰ 선 (≈2.42) 의 오른쪽 (위) 에 있다** [판독]. PBE 그림의 "표면 상태가 도금 전위 아래" 와 반대로 그려졌다.
  - 본문 정의 (진공 아래 1.39 eV) 로 다시 놓으면 Li⁺/Li⁰ ≈ 4.04 − 1.39 = 2.65 [카드 산술] 이 되어, 봉우리와 거의 겹친다.
  - 즉 HSE06 수준에서는 'c-LLZO 표면 상태가 도금 전위 아래' 라는 판정이 정렬 방식에 걸린다.

### 5.3 Fig. 2 — 과잉 전자 등치면 (p.7354) · 첨부로 봄 (축 없음 · 정성)

**패널 배치**: 왼쪽 위 Li₂PO₂N (셀 6 칸 반복) · 오른쪽 위 β-Li₃PS₄ (8 칸) · 왼쪽 아래 LATP · 오른쪽 아래 c-LLZO (3 칸).

**물질별 노란 등치면** [판독]
- **c-LLZO**: 슬랩 *위* 진공 쪽에 큰 덩어리 셋 (셀마다 하나) 이 떠 있다. 슬랩 위쪽 절반 안에도 노란 영역이 빽빽하다. 슬랩 *아래* 진공 쪽에는 작은 덩어리 둘이 있다. 슬랩은 대칭 끝인데도 **위 · 아래가 비대칭** 이다.
- **Li₂PO₂N**: 작은 엽이 슬랩 전체 원자 둘레에 고루 퍼져 있다. 바깥 줄에서 조금 크다.
- **β-Li₃PS₄**: 작은 점이 슬랩 바깥 두 줄 (위 · 아래) 에 많고 안쪽에는 드물다.
- **LATP**: 작은 엽이 슬랩 안팎 원자에 고루 있다.

**본문 대조**:
- "the additional electrons are localized mostly on the c-LLZO surface" — 그림이 맞다.
- "for Li2PO2N, β-Li3PS4, and LATP, those additional electrons seem to mainly stay underneath the surface" — Li₂PO₂N · LATP 는 그렇게 보인다. β-Li₃PS₄ 는 바깥 줄에 몰려 보여 '밑' 과 '위' 를 이 해상도로는 가를 수 없다. 등치면 값도 주지 않았다 [미확인].
- 저자는 c-LLZO 위의 큰 덩어리를 "trapped first by the La atoms above the surface" (p.7354) 로 읽는다. 덩어리가 원자층에서 떨어진 진공 쪽에 그려진 점은 §10 ⑤ 에서 다룬다.

### 5.4 Fig. 3 — CBM 근처 LDOS (p.7355 · x = VBM 기준 에너지) · 첨부로 봄

**Li₂PO₂N** (x 4.3–5.0 · 눈금 0.1 · y 0–0.15 states/eV)

| 곡선 | ≈4.48 eV 봉우리 [판독 ±0.003] | ≈4.58 골 | 5.0 끝 |
|---|---|---|---|
| (모든 곡선 시작점) | ≈ 4.35 에서 0 을 벗어남 (Table 1 Eg,s 4.35 ✓) | | |
| O | 0.123 | 0.088 | 0.100 (두 번째 극대 ≈0.109 @ ≈4.75) |
| Li | 0.050 | 0.038 | 0.055 |
| N | 0.034 | 0.024 | 0.024 |
| P | 0.021 | 0.017 | 0.026 (≈4.9 에서 N 과 교차) |
| surface-O | 0.025 | 0.018 | 0.021 |
| surface-Li | 0.012 | — | 0.013 |
| surface-N | 0.009 | — | 0.007 |
| surface-P | 0.005 | — | 0.007 |

→ CBM 은 O 가 주도한다. surface-O / O ≈ 0.20 [카드 산술 · 판독값].

**β-Li₃PS₄** (x 2.5–3.5 · y 0–10)
- 시작 ≈ 2.62 [판독 ±0.01] (Table 1 의 2.67 과 0.05 차).
- S [판독 ±0.2]: ≈1.7 @2.66 · ≈3.3 @2.72 · ≈4.5 @2.78 · ≈6.4 @2.86 · **≈7.7 @2.95** · ≈5.6 @3.09 · 3.12–3.18 에서 축을 넘음 (>10) · 최소 ≈5.1 @3.35 · ≈9.6 @3.44 · ≈7.7 @3.5.
- P: ≈2.2 @2.72 · ≈4.6 @2.95 · ≈6.9 @3.12 · 축을 넘는 가시 @≈3.16 · 3.18 · ≈2.9 @3.35 · ≈5.6 @3.44.
- Li: ≤ ≈0.5. 다만 가시 ≈1.7 @≈3.16.
- surface-P: 3.35 까지 ≈0.1, 봉우리 ≈1.2 @3.44.
- surface-S: 전 구간 ≈0.1–0.3. surface-Li ≈ 0.
- → CBM 은 S 와 P 이고, 표면 기여는 수 % 다 (surface-S / S ≈ 0.03 @2.95 [카드 산술 · 판독값]).

**LATP** (x 2.2–2.3 · 눈금 0.01 · y 0–300)
- 시작 ≈ 2.208 · 끝 ≈ 2.295 [판독 ±0.002]. 띠 폭은 ≈0.09 eV 로 좁다.
- Ti [판독 ±5]: ≈104 @2.211 · 골 ≈32 @2.219–2.223 · ≈95 @2.231 · ≈145 @2.239 · ≈89 @2.255 · ≈231 @2.259 · ≈139 @2.267 · **최대 ≈262 @2.271** · ≈70 @2.279–2.283 · ≈31 @2.289.
- O: ≈10–25 (최대 ≈25 @2.271).
- surface-Ti: ≈36 @2.259 · ≈22 @2.271 · ≈16 @2.29.
- P ≤ ≈8. Li · Al 과 표면 Li · Al · P · O 는 ≈0.
- → CBM 은 Ti 다. surface-Ti / Ti ≈ 0.16 @2.259 [카드 산술].
- 시작 ≈2.21 은 Table 1 의 2.24 와 0.03 차다.

**c-LLZO** (x 2.24–2.32 · 눈금 0.02 · y 0–4)
- 시작 ≈ 2.244 · 끝 ≈ 2.315 [판독 ±0.002]. 띠 폭 ≈0.07 eV.
- La [판독 ±0.05]: ≈1.06 @2.251 · ≈1.32 @2.255 · ≈1.20 @2.259 · ≈2.08 @2.279 · **≈3.16 @2.283** · ≈2.39 @2.291 · **최대 ≈3.27 @2.299** · ≈2.29 @2.307 · ≈2.79 @2.311.
- surface-La: ≈0.95 @2.251 · ≈2.88 @2.283 · ≈2.20 @2.291 · ≈3.03 @2.299 · ≈2.60 @2.311.
- O: ≈0.75 @2.251 · ≈2.10 @2.283 · ≈2.15 @2.299 · ≈1.80 @2.311.
- Li: ≈0.32 @2.251 · ≈1.10 @2.299. surface-Li: ≈0.61 @2.299.
- Zr ≤ ≈0.30. surface-Zr ≤ ≈0.13.
- **surface-O ≈ 0 (바닥에 붙음)**.
- → CBM 은 La 가 주도하고 그 La 는 거의 표면 원자다. surface-La / La ≈ 0.91 (@2.283) · ≈0.93 (@2.299) [카드 산술].
- O 기여 (≈2) 는 거의 전부 *표면 아닌* O 에서 온다. 본문은 "mainly composed of La atoms and followed by O atoms" 라고만 쓰고 O 가 표면 원자가 아니라는 점은 말하지 않는다.
- 시작 ≈2.244 는 Table 1 의 2.20, SI p.13 의 "2.3 eV" 와 비교된다 (§14 ⑨).

**패널 간 비교 주의**: y 축이 패널마다 크게 다르다 (Li₂PO₂N 최대 0.15 · c-LLZO 4 · β 10 · LATP 300). LDOS 정규화 (원자당 / 셀당) 는 원문에 없어서 물질 사이 절대 크기는 비교할 수 없다 [미확인]. '표면 원자' 가 전체 원자의 몇 % 인지도 주지 않아, '표면 기여' 비율을 원자 수 비율과 견줄 수 없다 [미확인].

### 5.5 Fig. 4 — LLZO 다결정 phase-field (p.7355) · 첨부로 봄

**배치**
- 열: 결정 크기 500 · 300 · 150 · 75 μm.
- 행 1 a1–d1 = "Ideal SE" 형태 · 행 2 e1–h1 = "Electrons @ GB" 형태 · 행 3 a2–d2 = Ideal 전위 · 행 4 e2–h2 = e@GB 전위.
- 형태 색: GB 남색 · SE 연두 · Li Metal 적갈색. 축척 막대 500 μm. 전위 색막대: −0.1 V (빨강 · 위) · −0.05 V · 0 (파랑 · 아래).

**형태** [판독 · 정성]
- a1 (Ideal 500): 입계 하나를 따라 Li 손가락 하나가 x ≈ 0.22 × 500 ≈ 110 μm 까지 들어갔다. i 의 Ideal ≈105 와 맞는다.
- e1 (e@GB 500): 같은 입계를 따라 ≈200 μm 까지 들어갔다. i 의 ≈195 와 맞는다.
- b1 → f1 (300): 손가락이 길어지고 둘로 늘었다.
- c1 → g1 (150): 짧은 손가락 다섯 개에서, 입계망 깊숙이 갈라진 적갈색 망으로 바뀌었다.
- d1 → h1 (75): 양극 가까운 2–3 결정 줄에서, 영역 왼쪽 절반의 입계를 따라 흩어진 Li 로 바뀌었다. h1 에는 점선 상자 (k1 확대) 가 있다.

**전위** [판독]
- a2–d2 (Ideal): 양극 쪽 ≈20–30 % 폭이 파랑 (≈0 V), 나머지가 빨강 (−0.1 V) 인 평면 전선이다. 손가락 끝마다 작은 파란 돌기가 있다.
- e2–h2 (e@GB): 전선이 불규칙하다. f2 · g2 는 파란 영역이 영역 폭의 ≈60–70 % 까지 들어갔다. 빨강 대신 주황 · 노랑 (≈ −0.06 ~ −0.08 V) 이 넓다. h2 는 왼쪽 절반이 파랗고 점선 상자 (k2) 가 있다.

**i — Li 침투 깊이 (μm) vs 시간 (s)**
- 축: x 0–800 (눈금 100) · y 0–400 (오른쪽 눈금 100).
- e@GB 실선 넷, Ideal 점선 넷. 수치는 §3e.
- 계단 둘은 빨간 화살표 "Isolated Nucleation" 으로 표시되어 있다: 75 μm 는 ≈120→160 s, 150 μm 는 ≈160→200 s.
- 계단 뒤 기울기 [카드 산술 · 판독값]:
  - 150 e@GB: (360 − 195)/(800 − 200) ≈ 0.28 μm s⁻¹
  - 75 e@GB: (290 − 140)/(800 − 160) ≈ 0.23 μm s⁻¹
  - Ideal: ≈100/800 ≈ 0.13 μm s⁻¹
- 300 · 500 e@GB 는 계단 없이 매끈하게 ≈200 까지 간다.

**j — SE 안 금속 Li 양 (μm³) vs 시간**
- 축: y 0–16000 (눈금 4000).
- 빨간 화살표 둘 (≈175 s · ≈215 s) 은 기울기가 갑자기 커지는 곳이다. 200 s 무렵 75 e@GB ≈1900 · 150 e@GB ≈1500 [판독 ±300].
- 800 s 값은 §3e.
- e@GB 75 · 150 은 ≈200 s 이후 거의 직선이다. 기울기 ≈ (14700 − 1900)/600 ≈ **21 μm³ s⁻¹** (75) [카드 산술 · 판독값].

**k1 · k2 (75 μm · 200 s · 캡션)**
- k1: 주 전선에서 떨어진 입계 교차점에 작은 Li 덩어리가 있다.
- k2: 그 자리에 전위 섬이 있다 (빨강 속 하늘 · 초록 섬). 본문의 "abrupt drop in the local electric potential" 이다.

**본문 대조 — 패널 표기가 어긋난 곳**
- p.7356 "real LLZO (Figure 4a1−d1) than the ideal LLZO (Figure 4e1−h1)" 는 캡션과 실제 그림의 행이 서로 바뀌어 있다 (a1–d1 = Ideal).
- "75 and 150 μm (Figure 4g1,h1, respectively.)" 도 순서가 반대다 (g1 = 150 · h1 = 75) (§14 ③).
- 2D 계산인데 양을 μm³ 로 적었고, 단위 두께 가정은 원문에 없다 [미확인].

### 5.6 Table 1 · Table 2 를 잇는 논리 (§3.3 · p.7356–7357)

**기계 · 전기화학 기술자만 보면 c-LLZO 가 가장 좋아 보인다** [인쇄]:
- G 최대 (59)
- 2γ 최대 (1.72)
- 환원 전위 최소 (0.05 V)

**실험 경향은 반대다**: "the experiments reported the opposite trend" (p.7357).
- CCD 는 c-LLZO 0.05–0.1, β-Li₃PS₄ 0.75 mA cm⁻².
- 전자 전도도 순서도 벌크 띠틈 (c-LLZO > β) 과 거꾸로다.

**저자의 해법**
- c-LLZO 의 표면 띠틈 (2.20) 이 β (2.67) 보다 작다.
- β 는 CBM 이 Li E_F 에 더 가까워 (Tg 0.13) 전자를 받기는 쉽다. 그러나 그 전자가 표면에 모이지 않아 고립 핵생성이 덜하다 (Fig. 4a1–d1 꼴).
- c-LLZO 내부 표면은 전자를 잡아 고립 핵생성으로 빠른 성장을 낸다 (Fig. 4e1–h1 꼴).
- 결론 순위: **Li₂PO₂N > β-Li₃PS₄ ≈ LATP > c-LLZO**.

**실험 순위와 대조**
- 실험 순위 **LiPON ≈ LATP > β > c-LLZO** 와 LATP 를 빼고는 맞는다.
- LATP 는 환원 전위가 가장 높아 (2.16 V) Li 와 맞닿으면 분해된다. 그 결과 생긴 전자 절연성 SEI 로 설명한다 ([80] 의 해석 인용).
- "Even though both β-Li3PS4 and LATP are not stable against Li metal and would form SEI … short-circuit only happens in β-Li3PS4 but not in LATP. Therefore, the SEI formation may not be the critical factor, but the electronic conductivity of the formed SEI might affect the resistance to Li dendrite." (p.7357)

### 5.7 SI 그림 — Fig. S1 · S2 (첨부로 봄) · Fig. S3 · S5 · S6 (쪽 그림으로 봄 · 크롭 아님)

- **Fig. S1** (SI p.4): 최종 슬랩 넷 (c-LLZO · LATP · Li₂PO₂N · β-Li₃PS₄) 과 원소 범례 (Li · La · S · N · P · Al · O · Ti · Zr).
  - LATP 슬랩에는 Al (회색) 이 위 · 아래에 하나씩 있고, 위끝 · 아래끝이 Li 다 [판독]. "top-bottom" 배치와 맞는다.
  - 진공 비율 판독은 §4a.
- **Fig. S2** (SI p.5): LATP 시험 슬랩 14 개. 이름 (001)-1-O … (012)-10-O 가 Table S2 와 일대일로 맞는다 [판독].
- **Fig. S3** (SI p.9 · 쪽 그림으로 봄): PBE (a) · HSE06 (b) 의 슬랩 평면 평균 전자 퍼텐셜 vs 분율 좌표 ĉ. 그림 안 숫자는 §3c 에 옮겼다.
  - 슬랩 안 퍼텐셜이 진동하고, 빨간 실선이 슬랩 내부 평균 계단이다. 진공 평탄부가 양쪽에서 보인다.
  - β-Li₃PS₄ 슬랩은 ĉ ≈0.15–0.85 를 차지해 진공이 다른 셋보다 좁아 보인다 (쪽 그림 판독).
- **Fig. S5 · S6** (SI p.18 · 쪽 그림으로 봄): 75 μm 의 Ideal (S5) · e@GB (S6). 20 · 200 · 400 · 600 · 800 s 다섯 장면에 대해 형태 (a–e) · Li⁺ 농도 (f–j · 색막대 0–42 M) · 전위 (k–o · 0 ~ −0.1 V) 를 보인다.
  - S6: 200 s 장면 (b · g · l) 에 고립 Li · Li⁺ 고갈 섬 · 전위 섬이 함께 보인다. 600–800 s (i · j) 에는 고갈 영역이 영역 절반 가까이 넓다.
  - S5: 평면 고갈 전선 그대로다.
  - 본문의 "comparing Figures S5g−j and S6g−j" (p.7356) 와 같은 내용이다. SI II.6 은 같은 그림을 'Figure S3 · S4' 로 잘못 부른다 (§14 ④).

---

## 6. 기전 종합 — 관측 · 저자 해석 · 인과 주장 가름

| 층 | 내용 | 근거 · 표지 |
|---|---|---|
| **관측 (DFT 계산값)** | c-LLZO 표면 띠틈이 크게 준다 (PBE 4.30 → 2.20 · HSE 5.46 → 2.19) | [인쇄] Table 1 |
| 관측 | β · LATP 는 0.15 · 0.18 eV 준다. Li₂PO₂N 은 1.63 eV 준다 (본문 · 초록이 강조하지 않음) | [카드 산술] |
| 관측 | 과잉 전자 등치면: c-LLZO 는 표면 · 진공 쪽, 나머지는 슬랩 전반 | Fig. 2 [판독 · 정성] |
| 관측 | CBM 구성: c-LLZO 는 표면 La 가 ≈90 %, β · LATP · Li₂PO₂N 은 표면 기여 ≲ 20 % | Fig. 3 [판독 · 카드 산술] |
| 관측 (모형 결과) | e@GB 가 Ideal 보다 깊고 많다. 75 · 150 μm 에서 고립 핵생성 계단이 생긴다 | Fig. 4 [판독] |
| **저자 해석 (모형 안 인과)** | "This difference is due to the additional electrochemical driving force from excess surface electrons in real LLZO." (p.7356) — 모형 구조상 **당연한 귀결** 이다. c̃_e 가 Butler–Volmer 환원 항에 곱해지니 (Eq. 2) 전자를 넣으면 환원이 늘어난다. 시험이 아니라 가정이 전파된 결과다 | [인쇄] |
| 저자 해석 | "This is because the SE of finer grain size or lower mass density contains higher volumetric percentages of internal extended defect surface" (p.7356) — 결함면 부피 비율 자체는 정량하지 않았다 | [인쇄] · 비율 [미확인] |
| 저자 해석 | β-Li₃PS₄ 의 뾰족한 Li 는 "may result from the continuous crack opening of β-Li3PS4" (p.7356) — 2γ 가 작다는 점에서 끌어낸 추정이다. 원문 계산이 보여 주지 않는다 | [인쇄] |
| **인과 주장 (가장 강함)** | 제목 "Interfacial Electronic Properties **Dictate** Li Dendrite Growth" · "the surface electronic properties … are the dominating factors for Li dendrite growth in SEs, instead of the shear modulus, fracture energy, the reduction potential, and the band gap in the bulk" (p.7357) — 4 물질의 정성 순위가 문헌 실험 순위와 상관한다는 것이 근거다 (§10 ①) | [인쇄] |
| 저자 해석 (예외 처리) | LATP 가 어긋나는 것은 "A possible reason is the formation of electronically insulating solid electrolyte interphase" (p.7357). 실험 [80] 의 해석을 빌렸다 ("was attributed to") | [인쇄] |
| 가정 (모형 입력) | GB 의 전자 성질 = 표면 (p.7352 · p.7354) · c_e = 비화학량론 표면에서 온 "worst" 경우 (SI p.13) · 페르미 준위가 전압에 따라 변하지 않음 (SI p.14) | [인쇄] |

---

## 7. 우리 DFT · 원장과의 대조 ★ (`litdb/our_dft_baseline.md`)

### 7a. 항목별 대조 (우리 값은 싣지 않는다 · 위치만)

| 항목 | 이 논문 | 우리 (위치) | 차이 / 이유 — 실제 차이인가 방법 인공물인가 |
|---|---|---|---|
| 범함수 · 코드 | VASP · PAW · PBE (+ HSE06 비교) · U 없음 · vdW 언급 없음 | `litdb/our_dft_baseline.md` (PBE · fixed-occ nscf 띠틈) | 둘 다 PBE 계열이라 PBE 의 띠틈 과소평가를 공유한다. HSE 쌍은 우리 쪽에 없다 |
| 물질 | 황화물은 β-Li₃PS₄ 하나 · 질서 배열 하나 (4c 비움) | comp1 Li₆PS₅Cl · modelc Li₅.₄PS₄.₄Cl₁.₆ (argyrodite · 무질서) | **다른 물질**. PS₄ 사면체 골격이 같다는 점 말고는 값을 겹쳐 쓰지 않는다 |
| 벌크 띠틈 | β-Li₃PS₄ PBE 2.82 · HSE 3.49 eV | `our_dft_baseline.md` (값 생략) — 상대적으로 이 논문의 β-Li₃PS₄ PBE 값보다 작은 쪽이다 | 물질 · k 격자 · 무질서 · 띠틈 정의 (이 논문은 DOS 그림 · 우리는 고유값) 가 다르다. '둘 다 wide-gap 황화물' 이상으로 쓰지 않는다 |
| 띠 끝 성격 | β-Li₃PS₄ **CBM** = S · P (표면 기여 수 %) (Fig. 3) | 우리 기준선은 **VBM** = S 3p 만 기록 · CBM 투영은 [D] 에 없음 | 띠 끝이 서로 달라 직접 비교할 수 없다 |
| 표면 에너지 γ | β-Li₃PS₄ (100) S 끝 0.19 J m⁻² 〔DFT-γ〕 | `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` 의 γ 대조 (값 생략) | 물질 · 면 · 끝 · μ 기준이 다르다. 같은 '황화물 저 γ' 범주로만 쓴다 |
| 'fracture energy' 2γ | 0.38 (β) · 1.72 (c-LLZO) · 0.88 (LATP · 재산술 0.74) · 0.92 (Li₂PO₂N) 〔DFT-2γ 벽개〕 | W_ad · W_sep: `db/properties/adhesion.json` · `kb/projects/wad_*` | **부류가 다르다** (같은 상의 벽개 vs 이종 계면 점착). 같은 줄 금지 |
| 탄성 | G 는 문헌 소환 (β 6 GPa [75] · 실측 환산) | `db/properties/elastic.json` · E_VRH · B₀ 는 `our_dft_baseline.md` | 이 논문은 탄성을 계산하지 않았다. 부류 (실측 · DFT) 가 섞여 있다 |
| 환원 전위 | β-Li₃PS₄ 1.71 V — [38] Zhu–Mo 상평형 소환 | `our_dft_baseline.md` 환원 한계 (Li₆PS₅Cl · 2026-09-22 라벨 정정) | 축은 같다 (상평형 grand-potential 계열). 물질이 달라 같은 줄에 두지 않는다. 이 논문 자체의 계산도 아니다 |
| 표면 띠틈 · Tg · 과잉 전자 위치 | 있다 (β: Eg,s 2.67 · Tg 0.13 · bulk-S,P) | **없음** — 우리 기준선에 슬랩 DOS · 일함수 · 과잉 전자 계산이 없다 | 우리 공백 → 7c |
| 무질서 처리 | 물질마다 배열 하나 (c-LLZO 최저 에너지 Li 배열 · β 질서 · LATP Al 무작위 한 자리) | modelc 무질서 · 3-seed (MLIP) | 이 논문 슬랩 값의 배열 민감도는 원문에 없다 |
| 이온 수송 | phase-field 입력 D_LLZO 1.0×10⁻¹² m² s⁻¹ 〔모형 입력〕 | 우리 D · Ea 는 MLIP-MD (`our_dft_baseline.md`) | 물질 · 방법이 다르다. 비교하지 않는다 |

### 7b. 🔑 층위를 갈라 쓴 결론 (보고서 · 원고용)

- **방법 층**: 이 논문은 '표면 띠틈 + 진공 정렬 + 과잉 전자 위치' 를 덴드라이트 기술자로 제안했다. 우리 축 D (전자) 에는 아직 이 층이 없다. 따라서 "우리 argyrodite 가 이 순위에서 어디인가" 는 현재 **말할 수 없다**.
- **값 층**: 이 논문의 황화물은 β-Li₃PS₄ 하나다. 그 값 (Eg,s · Tg · γ · 2γ) 을 Li₆PS₅Cl 대리값으로 쓰지 않는다.
- **부류 층**: 이 논문의 'fracture energy' 는 DFT 2γ 다. 실측 G_c · K_IC 나 우리 W_ad 와 같은 줄에 두지 않는다.

### 7c. 우리가 계산으로 답할 수 있는 이 논문의 '추정' (제안 · 계산 안 함)

1. **Li₆PS₅Cl 슬랩 전자 기술자**: pustorino2025 가 쓴 최저 γ 면 (그 digest 확인 필요) 을 PBE 로 계산한다. 진공 정렬 (Fig. S3 방식) → Eg,surface · Tg → 0.0046 e Å⁻² 과잉 전자의 위치 (Fig. 2 방식) → CBM LDOS 의 표면 · 비표면 가름 (Fig. 3 방식). HSE06 을 한 점이라도 돌려 Tg 순위가 범함수에 민감한지 본다 (이 논문에서 LATP · β 의 순위가 뒤집혔다).
2. **정렬 기준 고정**: Li⁺/Li⁰ 를 Li E_F 에서 몇 eV 위에 둘지 먼저 고정한다. 이 논문 안에서 1.77 · 1.6 · 1.4 eV 가 섞여 있다 (§14 ①).
3. **SEI 전자 기준 (p.7357)**: 우리 환원 산물 목록 (`our_dft_baseline.md` 의 환원 반응) 의 띠틈 · 전자 절연성을 같은 정렬로 본다. 이 논문의 "electronically insulating SEI" 기준을 argyrodite 에 적용해 보는 셈이다.
4. **전하 띤 슬랩 대조 시험**: 과잉 전자를 넣을 때 배경 전하 처리와 진공 두께를 바꿔, c-LLZO 형 '진공 쪽 덩어리' 가 정렬 인공물인지 가린다 (§10 ⑤).

---

## 8. DFT / 계산 방법 ★ ([B] 칸으로 요약)

- **code / version**: VASP (판 번호 [미확인]) · COMSOL Multiphysics 5.2 (phase-field)
- **functional + vdW**: PBE (본문 · 구조 · γ) + HSE06 (띠틈 · Tg 비교 · Fig. S4) · vdW [미확인]
- **pseudo / PAW**: PAW (가전자 배치 [미확인])
- **k-points / ecut / supercell / nat**:
  - ENCUT 600 eV (c-LLZO · LATP · Li₂PO₂N) · 500 eV (β)
  - 벌크 3×3×3 (LATP 3×3×1) · 슬랩 3×3×1 · DOS 11×11×1 (tetrahedron + Blöchl)
  - 원자 수: c-LLZO 벌크 192 · β 벌크 "16" (§14 ⑤) · LATP 슬랩 Li₁₄Al₂Ti₂₂P₃₆O₁₄₄ (= 218 원자 [카드 산술]) · Li₂PO₂N 슬랩 Li₁₆P₈O₁₆N₈ (4 층 = 48 원자 [카드 산술]) 이상
  - 진공 두께 [미확인]
- **DFT+U**: 없음 (Zr · Ti 는 "early-transition metals" 라는 이유)
- **AIMD · MLIP**: 없음
- **무질서 처리**: 물질마다 단일 배열 (c-LLZO 는 선행 [5] 의 최저 에너지 Li 배열 · β 는 4c 를 비운 질서 배열 · LATP 는 Al 하나를 무작위로 · Li₂PO₂N 은 결정)
- **특이사항**:
  - 과잉 전자 0.0046 e Å⁻² 를 전하 띤 슬랩으로 넣었다 (배경 처리 [미확인]).
  - Li E_F 는 실험 일함수 3 eV 를 썼다 (DFT 로 계산한 Li 일함수가 아니다).
  - Li⁺/Li⁰ 는 Trasatti 관계로 놓았다.
- **phase-field**: 2D · 500 × 500 μm · 최소 격자 1 μm · Δt 0.2 s · 800 s · −0.1 V 일정 · 298 K · LLZO 성질만 · c_e 0.337 mol L⁻¹ vs 0 · 결정 75 · 150 · 300 · 500 μm · 핵생성 J₀* = 200 · σ_inhomo = 1 (보정 근거 없음) · 무작위 실현 수 [미확인]

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리가 참고할 점 |
|---|---|---|
| 1 | 네 SE 표면 TDOS (PBE) 를 진공에 맞추고 Li E_F · Li⁺/Li⁰ · 진공 · 벌크 CBM 점선을 겹쳤다. c-LLZO 표면 상태가 ≈2.3 eV 에 외따로 있다 [판독] | 슬랩 정렬 그림의 표준 꼴이다. 다만 Li⁺/Li⁰ 위치가 본문 수와 다르다 (§14 ①). Li₂PO₂N 도 벌크 NEA · 표면 PEA 꼴이다 [판독] |
| 2 | 과잉 전자 0.0046 e Å⁻² 의 전하밀도 차 등치면. c-LLZO 만 표면 · 진공 쪽 큰 덩어리이고 위 · 아래가 비대칭이다 [판독] | 우리 Li₆PS₅Cl 슬랩에서 같은 시험을 할 수 있다. 배경 전하 · 등치면 값을 반드시 기록한다 |
| 3 | CBM 근처 LDOS (원소별 · 표면 원자별). c-LLZO 는 surface-La 가 ≈90 %, 나머지는 비표면 원자 주도 [판독 · 카드 산술] | 우리 CBM 투영 공백을 채우는 틀이다. y 축 정규화가 패널마다 달라 절대 비교는 하지 않는다 |
| 4a1–h1 | LLZO 다결정 형태 (Ideal vs e@GB · 결정 75–500 μm · 800 s) | 입계를 따라 침투하는 형태를 연속체로 재현한 예시다 (우리 DEM 균열망과 비교할 정성 참고) |
| 4a2–h2 | 같은 경우의 과전압 분포 (0 ~ −0.1 V) | 고립 Li 가 국소 전위를 떨어뜨리는 그림이다. 정량은 색막대 수준 |
| 4i | Li 침투 깊이 vs 시간. 75 · 150 μm e@GB 에 고립 핵생성 계단 (≈120–200 s) [판독] | 깊이가 결정 크기에 단조롭지 않다 (150 > 75). 무작위 실현 하나일 수 있다 |
| 4j | SE 안 금속 Li 양 vs 시간. 결정이 작을수록 많다 [판독] | 2D 인데 μm³ 단위다 (두께 가정 [미확인]) |
| 4k1,k2 | 75 μm · 200 s 의 고립 핵 형태 · 전위 섬 | 고립 핵생성의 정의 그림이다 |
| S1 | 최종 표면 슬랩 넷 (원소 범례) | 끝 원자 · 진공 비율 (≈46–65 % 판독) 확인용 |
| S2 | LATP 시험 슬랩 14 개 ((001) 4 · (012) 10) | Table S2 의 γ 0.37–2.71 과 대응한다. 끝 선택의 민감도를 보여 주는 예다 |
| S3 | 슬랩 평면 평균 퍼텐셜 · V_vac · E_F · Φ (PBE · HSE) — 쪽 그림으로 봄 (크롭 아님) | 일함수 정렬 절차의 원본 숫자 (§3c) |
| S4 | HSE06 TDOS (표면 · 벌크 8 줄). c-LLZO 표면 첫 CB 봉우리가 Li⁺/Li⁰ 선 위에 그려졌다 [판독] | Table 1 HSE 값과 0.35–0.6 eV 어긋나게 읽힌다. 수치는 Table 1 을 쓴다 |
| S5 | 75 μm Ideal: 형태 · Li⁺ 농도 · 전위 (20–800 s) — 쪽 그림으로 봄 | 평면 고갈 전선 |
| S6 | 75 μm e@GB: 같은 세 행. 200 s 에 고립 섬 — 쪽 그림으로 봄 | 고갈 · 전위 섬이 동시에 생긴다 |
| Table 1 | 4 SE 의 G (문헌) · 2γ · 환원 전위 (문헌) · PBE / HSE 띠틈 · Tg · 과잉 전자 위치 | 부류를 나눠 소환한다 (§3a). LATP 2γ 불일치에 주의 |
| Table 2 | 문헌 대칭셀 13 줄 (전류 · 용량 · 단락 · 사이클 · 온도) | 조건이 제각각이다. CCD 비교의 약점 (§10) |
| Table S1 | 화학 퍼텐셜 (c-LLZO [21] · LATP) | Eq. S1 의 μ 기준 (Li 금속 평형상) |
| Table S2 | LATP 14 슬랩의 γ | 끝 · 화학량론에 따라 γ 가 7 배 넘게 벌어진다 |
| Table S3 | 슬랩별 과잉 전자 수 · 단면적 → 0.0046 e Å⁻² | 같은 면밀도로 넣었다는 검산 ✓ |
| Table S4 | phase-field 매개변수 · 정규화 | κ₀ · W → γ 0.85 재현 [카드 산술] · κ̃₀ 식 오타 · σ_SE 정체 [미확인] |

---

## 10. 비판 — 이 논문의 약한 곳 ★

① **인과 주장 ("Dictate") 의 근거가 좁다.**
- 표본이 4 물질뿐이고 순위는 정성이다. 비교 대상인 실험은 문헌 13 줄이다.
- 표면 띠틈 크기만 보면 LATP (2.24) 는 c-LLZO (2.20) 와 0.04 eV 차이고 β (2.67) 와는 0.43 eV 차이다 [카드 산술]. 그런데도 'β ≈ LATP > c-LLZO' 로 묶은 것은 Fig. 2 등치면이라는 정성 판단 (전자 위치) 덕분이다.
- Tg 는 단조 기준으로 쓰이지 않았다. β 의 Tg (0.13) 가 가장 작아 전자 주입이 가장 쉬운데도 β 를 c-LLZO 위에 두었다.

② **phase-field 는 '전자가 있으면' 의 결과이지 '전자가 있다' 의 증명이 아니다.**
- c̃_e 가 Eq. 2 의 환원 항에 곱해지므로 e@GB 가 Ideal 보다 빠른 것은 구조상 정해져 있다.
- LLZO 한 물질의 0 vs 0.337 mol L⁻¹ 두 점만 비교했다. c_e 민감도 스윕이 없다.
- β · LATP · Li₂PO₂N 은 시뮬레이션하지 않았다. 본문이 "we calculated the static surface electron concentration in each material" (p.7354) 라고 쓰지만 SI 에는 LLZO 값 하나만 있다.
- c_e 는 비화학량론 (금속성) 표면에서 왔다. Fig. 1–3 은 화학량론 표면으로 그렸다. 두 계산 대상이 다르다.

③ **GB = 표면 가정.** "Thus, in the phase field model, the GBs adopt the electronic properties of the surfaces at the moment." (p.7352). 입계 전자 구조는 계산하지 않았다. 덴드라이트 경로 (입계) 의 핵심 입력이 가정으로 남아 있다.

④ **정렬 논리의 일관성.**
- Li⁺/Li⁰ 위치가 세 가지로 쓰였다 (본문 1.77 / 1.39 · Fig. 1 ≈1.6 / 1.4 · Fig. S4 ≈1.4 / 1.6 · §14 ①).
- '전자 친화도와 대체로 일치' 는 c-LLZO 한 예만 들었다. Fig. 1 판독상 Li₂PO₂N 도 같은 꼴 (벌크 CBM 이 진공 위 ≈1.1 eV · 표면 CBM 이 진공 아래) 인데 과잉 전자는 '밑' 으로 갔다. 전자 친화도로는 둘을 가르지 못한다.
- Li E_F 는 실험 일함수 3 eV 로 놓았다. DFT 의 Li 일함수가 아니라서 정렬에 계통 오차가 들어갈 수 있다. 원문은 이를 시험하지 않았다.

⑤ **전하 띤 슬랩 세부 미기술.** 과잉 전자를 넣은 슬랩의 배경 전하 처리 · 진공 두께 · 쌍극자 보정 · 등치면 값이 모두 없다. Fig. 2 c-LLZO 의 큰 덩어리는 슬랩 원자층에서 떨어진 진공 쪽에 그려져 있다. 저자는 "trapped first by the La atoms above the surface" 로 읽지만, 진공 상태로 새는 전자와 구별하는 시험은 원문에 없다. 대칭 슬랩인데 위 · 아래 덩어리 크기도 다르다 [판독].

⑥ **DFT+U 없이 Ti 의 과잉 전자 위치를 판정했다.** LATP CBM 은 Ti d 다 (Fig. 3). 과잉 전자가 Ti 에 국소화하는지는 +U 처리에 따라 달라질 수 있는데, 원문은 "may not be necessary" 로 넘겼다 (SI p.6).

⑦ **기계 기술자의 부류가 섞였다.** G 칸에 LiPON 박막 실측 [74] · DFT [76] · 열간가압 실측 [77] · 냉간 펠릿 실측 환산 [75] 이 한 칸에 있다. 2γ 는 가장 안정한 *표면* 하나에서 냈다. 입계를 따라 침투할 때 관련된 입계 분리 에너지는 계산하지 않았다.

⑧ **실험 대조군의 물질 · 조건 불일치.**
- 전자 전도도 비교 [18] 의 Li₃PS₄ 는 "amorphous" 인데 (p.7351) DFT 는 β 결정이다.
- c-LLZO 실험은 Al · Ta 도핑인데 DFT 는 무도핑 입방이다.
- Table 2 는 용량 0.01–1.5 mAh cm⁻² · 사이클 4–500 · RT 와 25 °C 가 섞여 있다.
- LATP 의 '단락 없음' 은 0.01–0.1 mA cm⁻² 라는 낮은 전류에서만의 결과다.
- 본문의 "CCD … 0.75 mA/cm2 for β-Li3PS4" 는 단락하지 *않은* 줄이다 (§14 ⑩).
- phase-field 는 정전압 (−0.1 V) 인데 CCD 는 정전류 실험값이다.

⑨ **phase-field 의 통계 · 차원.**
- 상자가 500 μm 인데 결정 크기도 500 μm 까지 잡았다. 그래서 상자 안 결정이 몇 개뿐이다 (Fig. 4a1 판독: 입계 선 ≈4 개). '결정 크기 효과' 가 결정 몇 개의 우연한 배치 효과와 섞인다.
- 핵생성은 난수로 정한다 (Eq. 4: P_N > random[0, 1]). 그런데 반복 실현 수 · 오차 막대가 원문에 없다 [미확인]. §3e 의 비단조 깊이 (150 μm ≈360 > 75 μm ≈290) 가 실현 한 번의 우연인지 가를 수 없다.
- 계산이 2D 다. 입계망의 3D 연결성과 침투 경로는 다르다. 그런데 Fig. 4j 는 μm³ 로 적었다 (§14 ⑬).

⑩ **매개변수 근거가 비어 있다.**
- J₀* = 200 은 "an empirical kinetic pre-factor" 이고 단위가 '−' 다 (SI p.15 · Table S4).
- SI 는 "we introduced a correction factor, σinhomo, … such that both homogeneous and heterogeneous scenarios were considered" 라고 쓴다 (SI p.15). 그런데 σ_inhomo 를 **1** 로 놓았다 (Table S4). [카드 산술] 인자 1 은 보정이 없다는 뜻이므로, 말한 비균질 보정은 실제 계산에서 작동하지 않는다.
- κ_GB (입계 점착과 짝인 기울기 계수) 의 값이 없다. σ_SE 의 정체도 [미확인] 이다 (§4e).
- 표면 두께 h = 0.05 (Eq. S9) 는 phase-field 변수의 폭에 대한 문턱이다. 실제 전자가 머무는 두께 (DFT 에서는 원자 몇 층) 와 이어 주는 식이 없다.

⑪ **HSE06 에서 c-LLZO 의 논리.**
- HSE06 은 c-LLZO 벌크 띠틈을 1.16 eV 열지만 표면 띠틈은 열지 않는다 (2.20 → 2.19 · [카드 산술] −0.01 eV). 원문은 이를 논의하지 않는다. HSE 계산에서 구조를 다시 이완했는지도 [미확인] 이다.
- Fig. S4 판독으로는 HSE 수준에서 c-LLZO 표면 첫 CB 봉우리 (≈2.62) 가 Li⁺/Li⁰ 선 (≈2.42) 보다 위에 있다 (§5.2).
- 그러면 '표면 상태가 도금 전위 아래에 있어 Li 에서 전자가 넘어온다' 는 핵심 논리 (p.7354) 가 HSE 에서는 서지 않을 수 있다. 본문은 이 논리를 PBE 그림 (Fig. 1) 으로만 세웠다.

⑫ **서로 다른 c-LLZO 표면 둘을 섞었다.**
- Fig. 1–3 과 Table 1 은 화학량론 표면 (γ 0.85) 으로 계산했다.
- phase-field 의 c_e 는 비화학량론 Li 과잉 표면 (γ 0.88 · "metal-like behavior") 에서 왔다 (SI p.13–14).
- 두 γ 의 차이가 0.03 J m⁻² 뿐이니 둘 다 있을 수 있다는 것이 저자의 논리다 (SI p.13). 결과적으로 순위 근거 (Table 1) 와 모형 입력 (Fig. 4) 이 서로 다른 표면을 쓴다.

⑬ **전하 보상은 가정이다.** SI p.13 은 "it is expected that the Li-ion could sufficiently compensate the charges of additional electrons on the LLZO surfaces" 라고 쓴다. 이 보상을 계산으로 보이지 않았다. DFT 과잉 전자 계산 (Fig. 2) 은 보상 이온 없이 전자만 넣은 슬랩이다.

⑭ **이 논문 자체의 실험은 없다.** 실험 쪽 근거 (전자 전도도 · CCD · 광학 현미경 형태) 는 모두 문헌을 소환한 것이다. 같은 시료로 표면 띠틈 · 덴드라이트를 함께 잰 대조는 없다.

---

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

**11a. 원문이 쓴 분석**

| 무엇 | 원문 방법 | 수치화 · 기록 | 도구 |
|---|---|---|---|
| 표면 에너지 | Eq. S1 · μ_i = Li 금속과 평형인 상의 총에너지 (Table S1) | Table S2 (소수 4 자리) · 본문 (소수 2 자리) · 2γ → Table 1 | VASP · 후처리 도구 [미확인] |
| 진공 정렬 · 일함수 | 슬랩 평면 평균 전자 퍼텐셜 (ĉ 방향) · V_vac · E_F · V_slab^interior · Φ = V_vac − E_F | Fig. S3 그림 안 글자 (§3c) | [미확인] |
| TDOS | tetrahedron + Blöchl · 11×11×1 · 진공 기준으로 이동 · 벌크 CBM 점선을 겹침 | Fig. 1 (PBE) · Fig. S4 (HSE06 · Gaussian 퍼짐 모양) · Eg · Tg 는 Table 1 | 띠틈을 DOS 문턱으로 정했는지 고유값으로 정했는지 [미확인] |
| LDOS | 원소별 (전체 원자) + '표면 또는 표면 바로 아래 첫 층' 원자별 | Fig. 3 (CBM 근처만 · x = VBM 기준) | [미확인] |
| 과잉 전자 | 0.0046 e Å⁻² 주입 · (전자 넣은 슬랩) − (중성 슬랩) 전하밀도 | Fig. 2 등치면 (값 미기재) · Table 1 '위치' 칸 (정성 4 낱말) | 3D 시각화 도구 [미확인] |
| 표면 전자 농도 | Eq. S6–S7 · λ_T = 1 · c_surf ≈ D(ε_F) k_BT | 0.337 mol L⁻¹ 한 값 (비화학량론 c-LLZO) | — |
| phase-field 출력 | 형태 (ξ · ϕ) · 과전압 · Li⁺ 농도 · 침투 깊이 ("the farmost position of the Li-metal phase") · SE 안 금속 Li 양 | Fig. 4 · Fig. S5 · S6 | COMSOL Multiphysics 5.2 |
| 순위 | 기술자 표 (Table 1) 와 문헌 대칭셀 표 (Table 2) 를 정성 대조 | 본문 문장 (p.7357) — 점수 · 가중치 없음 | — |

**11b. 우리가 한 판독 (이 digest)**
- 크롭 7 장 (fig_1 · 2 · 3 · 4 · S1 · S2 · S4) 은 첨부 이미지로 직접 봤다. 수치는 가장 가까운 두 눈금 사이를 선형 보간했고, 오차는 표마다 적었다 (대개 눈금 간격의 ≈10 %).
  - Fig. 1 · S4: 세로선 x 위치 · 띠 끝 · 봉우리
  - Fig. 3: 곡선 시작 · 최대 · 골 · 끝 · 표면 / 전체 비
  - Fig. 4i · j: 800 s 끝값 · 계단 시작 · 끝 · 화살표 위치
  - Fig. S1: 슬랩이 셀 높이에서 차지하는 비율
- Fig. S3 · S5 · S6 은 SI 쪽 그림 (크롭 아님) 에서 그림 안 글자 (Fig. S3) 와 정성 형태 (Fig. S5 · S6) 만 읽었다.
- 표 6 장은 PDF 글 층으로 읽었다. Table 1 전단 탄성률 칸의 위첨자만 쪽 그림 (p.7354) 으로 다시 확인했다.
- [카드 산술] 목록:
  - 2γ 재계산 · Φ = V_vac − E_F 검산 · Table S3 면밀도 검산
  - Table S4 정규화 검산 · γ_PF = √(2κ₀W)/6
  - Nernst–Einstein σ · G = E/2(1+ν) · D(ε_F) 역산
  - e@GB / Ideal 비율 · 범함수 간 차 · Wyckoff 다중도로 센 원자 수 · 차원 분석 (Eq. S10)

---

## 12. 적용 인사이트 ★

① **우리 축 D (전자) 에 '표면 층' 을 더할 근거가 생긴다.**
- 우리 기준선은 벌크 띠틈과 VBM 성격만 기록한다 (`litdb/our_dft_baseline.md`).
- 이 논문의 중심 주장은 "벌크 띠틈은 덴드라이트 저항을 가리지 못한다" 다.
- 그러니 argyrodite 의 덴드라이트 · 전자 누설을 논할 때 우리 벌크 띠틈만 들고 가면 이 논문의 논리로 반박당한다. → §7c ①.

② **황화물이 어디에 놓이는지 아직 모른다.**
- 이 논문에서 황화물 (β-Li₃PS₄ 하나) 은 'CBM 이 Li 도금 전위보다 아래라 전자가 들어가기 쉽지만, 들어간 전자가 표면에 모이지 않는다' 로 분류된다 (Table 1 · Fig. 1 · Fig. 2 · Fig. 3).
- Li₆PS₅Cl 이 같은 꼴인지는 계산하기 전에는 모른다. 우리 PDOS 에서 CBM 투영 (S · P · Cl 기여) 이 먼저 필요하다.

③ **2γ 는 부류를 달고 계 안에서만 비교한다.**
- 'fracture energy = 2γ' 는 같은 방법 · 같은 μ 기준 안에서만 비교한다.
- Table S2 처럼 끝 · 화학량론을 어떻게 고르느냐에 따라 γ 가 7 배 넘게 벌어진다.
- 그래서 다른 논문의 γ 와 비교할 때는 면 · 끝 · 화학량론 · μ 기준 (평형상) · 범함수를 같이 적는다.

④ **DFT γ 가 연속체로 넘어가는 꼴이 하나 보인다.**
- phase-field 의 κ₀ · W 가 DFT c-LLZO γ (0.85 J m⁻²) 를 γ_PF = √(2κ₀W)/6 로 재현한다 (§4e [카드 산술] · W 가 이중 우물에 곱해진다는 가정 위에서).
- DEM 결합 · 표면 에너지 입력에 DFT γ 를 넣을 때 참고할 수 있는 예시다. 다만 0 K · 이완 표면이라는 부류 표지를 단다.

⑤ **정렬 기술자는 범함수에 민감하다.**
- Tg 순위는 PBE 와 HSE 사이에서 뒤집혔다 (β ↔ LATP · §3a-3).
- 우리가 Tg 같은 정렬 기술자를 쓴다면 HSE 대조 한 점을 필수로 둔다.
- Li⁺/Li⁰ 기준선 위치도 미리 고정한다 (§14 ①).

⑥ **SEI 의 전자 절연은 정성 고리로만 쓴다.**
- 저자는 LATP 의 예외를 '분해 → 전자 절연 SEI' 로 처리한다 (p.7357).
- 우리 환원 한계 · 환원 산물 계산 (기준선 · 2026-09-22 라벨 정정) 과 이어지는 정성 고리다.
- 이 논문은 SEI 를 계산하지 않았으므로 '산물의 전자 절연성' 은 우리가 따로 계산해야 할 공백이다 (§7c ③).

---

## 13. 인용 가능 문장

### 13a. 원문 그대로 (쪽 · 성격 표지)

1. "can hard SEs mechanically stop Li-dendrite growth?" — p.7351 초록 · [질문]
2. "It is shown that LLZO surfaces have a much smaller band gap than the corresponding bulk and thus could trap significant excess electrons, whereas the other three systems do not exhibit significant differences in the surface and bulk band gaps." — p.7351 · [주장] (Li₂PO₂N 은 1.63 eV 줄었다 · §14 ⑥)
3. "This model successfully explained the experimentally observed dendrite intergranular growth and revealed that the trapped electrons may produce isolated Li-metal nucleation, leading to a sudden increase of Li-dendrite penetration depth." — p.7351 · [주장 · 모형]
4. "Finally, we compared the basic material properties and found that the ranked Li dendrite resistance in these SEs, based on the surface electronic properties instead of mechanical properties, is consistent with a broad range of experimental observations." — p.7351 · [주장]
5. "Therefore, surface band gap and its alignment with Li-metal, as well as the excess electron distribution, can be used as key material properties to determine Li dendrite resistance of SEs." — p.7351 · [결론]
6. "Thus, neither should have electronic conductivity on the order of 10−8 S cm−1." — p.7351 · [동기]
7. "This discrepancy suggests that the observed high electronic conductivity, which further causes Li dendrite growth in the SE, may not be solely determined by their bulk electronic properties." — p.7351 · [가설]
8. "Internal extended defects, such as pores, cracks, GBs, and triple junctions, are inevitable in ceramics-based SEs." — p.7351 · [전제]
9. "The DFT calculated concentration of excess electrons on one of the surfaces served as an input to the phase field simulations." — p.7352 · [방법] (입력이 '한 표면' 에서 왔다는 원문 고백)
10. "Although the force field-based simulations have predicted fracture and Li-ion diffusion at the GB in c-LLZO, the electronic structures of GB of c-LLZO are still beyond normal DFT calculations. Thus, in the phase field model, the GBs adopt the electronic properties of the surfaces at the moment." — p.7352 · [가정 · 한계]
11. "Considering that GGA calculation may not be accurate enough to capture the electronic properties and band structures, we also performed calculations with hybrid functional (HSE06) for comparison" — p.7353 · [방법]
12. "The calculated band gap of the bulk and the surface from GGA is generally lower than that of HSE06 calculation, but the trend between different SEs is the same." — p.7353 · [주장] (Tg 순위는 다르다 · §14 ⑮)
13. "A previous study66 stated that a material with a band gap smaller than 2.2 eV is considered as a narrow band gap semiconductor" — p.7353 · [기준 소환]
14. "The reduced surface band gap can also push the conduction bands below the Li plating potential, so electrons can transfer from Li-metal to the SE." — p.7354 · [해석]
15. "Assuming that the Li-plating (Li+/Li0) potential in the SE is still −3.04 eV with respect to the standard hydrogen potential, applying the Trasatti relation, the Li+/Li0 plating voltage is 1.77 eV above the Li Fermi level in vacuum or 1.39 eV below the vacuum level" — p.7354 · [방법 · 가정] (산술 어긋남 · §14 ①)
16. "Therefore, the surface state in c-LLZO is critical for the electron transfer from Li to c-LLZO." — p.7354 · [해석]
17. "It can be seen that the additional electrons are localized mostly on the c-LLZO surface. However, for Li2PO2N, β-Li3PS4, and LATP, those additional electrons seem to mainly stay underneath the surface." — p.7354 · [관측 · 정성]
18. "This observation generally agrees with the overall electron affinity indicated by the energy difference between CBM and the vacuum level." — p.7354 · [해석]
19. "The LDOS results in Figure 3 indicate that if there are excess electrons in the c-LLZO surface, they would be trapped first by the La atoms above the surface." — p.7354 · [해석]
20. "Here, we treated the internal pore surfaces and GBs with the same electronic properties. More detailed band structure calculations of GBs need to be performed in the future." — p.7354 · [가정 · 한계]
21. "As electrons respond almost instantly to the electrostatic potential compared with Li ion transport kinetics in SEs, we calculated the static surface electron concentration in each material based on the DFT DOS results" — p.7354 · [방법] (SI 에는 LLZO 값만 있다 · §14 ⑭)
22. "The properties of bulk c-LLZO (i.e., elastic moduli, Li ion conductivity, surface energy, etc.) were used for all SEs in this study" — p.7355 · [방법 · 한계]
23. "The location of dendrite penetration is governed by SE local mechanical strength, which is weaker at GBs and extended defects." — p.7356 · [모형 설정]
24. "This difference is due to the additional electrochemical driving force from excess surface electrons in real LLZO." — p.7356 · [인과 해석 (모형 안)]
25. "This is because the additional electrodeposition sites provided by the isolated nucleation inside SE significantly increase the intergranular dendrite penetration depth and growth rate." — p.7356 · [인과 해석 (모형 안)]
26. "Without the trapped electrons at the GBs, the Li growth is continuous (Figures 4a−4d). With the electrons on GB, the dendrite growth can be discontinuous." — p.7356 · [관측 (모형)]
27. "This is because the SE of finer grain size or lower mass density contains higher volumetric percentages of internal extended defect surface, for example from pores, cracks, and GBs." — p.7356 · [해석] (부피 비율은 정량하지 않았다)
28. "The fracture energy is twice the DFT calculated surface energy of the most stable surface structure (Figure S1), and it indicates how likely the Li dendrite will cleave the crystal structure and form new cracks." — p.7356 · [정의 · 부류 = DFT 2γ]
29. "One point to notice is the dramatic difference in fracture energy between c-LLZO (1.72 J/m2) and β-Li3PS4 (0.38 J/m2), which implies that β-Li3PS4 is more likely to have crack propagation and fractures than c-LLZO." — p.7356 · [해석]
30. "It was shown that the metallic Li grows and penetrates β-Li3PS4 with a very spiky morphology, which may result from the continuous crack opening of β-Li3PS4." — p.7356 · [해석 · 추정]
31. "Given the fact that short-circuiting is caused by the Li dendrites penetrating the solid electrolyte, the higher the CCD is, the more resistive to the Li dendrite growth the solid electrolyte is." — p.7356 · [판단 기준]
32. "If the mechanical and electrochemical stabilities are more important, c-LLZO would have been more resistant to Li dendrite growth than β-Li3PS4. However, the experiments reported the opposite trend." — p.7357 · [논증 핵심]
33. "the surface electronic properties in SEs, such as the surface band gap, the relative position with respect to the Li-metal Fermi level, and the distribution of excess electrons, are the dominating factors for Li dendrite growth in SEs, instead of the shear modulus, fracture energy, the reduction potential, and the band gap in the bulk of the SE." — p.7357 · [인과 주장 · 가장 강함]
34. "This order is generally consistent with our prediction, except for LATP, which seems to be very resistive to the Li dendrite growth." — p.7357 · [대조 결과]
35. "This could explain why there was no short-circuit happening to the LATP and why it did not follow our prediction as the SEI effect has not been included in this study yet." — p.7357 · [한계]
36. "Therefore, the SEI formation may not be the critical factor, but the electronic conductivity of the formed SEI might affect the resistance to Li dendrite." — p.7357 · [해석]
37. "A large surface band gap, the surface CBM state above the Li plating potential, being able to localize the additional electrons underneath the surface, and having an electronically insulating SEI or no SEI." — p.7357 · [설계 기준]
38. "In addition to discovering new materials, doping different elements to change the distribution of additional electrons or modifying the interface to alter the surface structure might be also beneficial to the prevention of Li dendrites." — p.7357 · [제안]
39. "It also suggested that the SEs with a finer grain size or higher volumetric percentage of internal defect surface had a higher probability of isolated Li nucleation." — p.7357 결론 · [주장 (모형)]
40. "Since the Zr in c-LLZO and the Ti in LATP are early-transition metals, it may not be necessary to apply Hubbard-type correction U" — SI p.6 · p.8 · [방법 · 한계]
41. "To the best of our knowledge, no computational or experimental study has revealed the most stable LATP surface structure." — SI p.3 · [한계]
42. "This amplifies the effect of trapped electrons on the extended internal defects, or a “worst” scenario for Li-dendrite nucleation." — SI p.13 · [가정 · 최악 경우]
43. "Since the focus is on the intrinsic and static material properties on the internal defects in SE, we did not consider how the Fermi level changes with the applied voltage." — SI p.14 · [한계]

### 13b. 영문 초안 (defensible · 랩 표기 · 부류를 붙임)

- "Tian et al. (Chem. Mater. 2019) proposed surface-level electronic descriptors — surface band gap, CBM alignment relative to Li metal, and the location of injected excess electrons — computed with PBE/HSE06 slabs, as a dendrite-resistance ranking for c-LLZO, β-Li3PS4, LATP and Li2PO2N."
- "In that work the 'fracture energy' is the DFT cleavage energy 2γ of the lowest-energy relaxed surface (e.g., 0.38 J m⁻² for β-Li3PS4 (100)), not a measured fracture toughness."
- "Their phase-field comparison is restricted to polycrystalline LLZO with versus without an assumed surface electron concentration (0.337 mol L⁻¹, derived from a non-stoichiometric Li-rich surface)."
- "The DFT-based ranking (Li2PO2N > β-Li3PS4 ≈ LATP > c-LLZO) agrees qualitatively with literature symmetric-cell trends except for LATP, which the authors attribute to an electronically insulating interphase."

---

## 14. 주의 / 한계 (인용 규율)

### 14a. 인용 규율

- **'fracture energy' 는 〔DFT-2γ 벽개〕 다.** 실측 G_c · K_IC, 그리고 우리 W_ad · W_sep 와 같은 줄에 두지 않는다. LATP 값 (0.88) 은 원문 안에서 γ 와 맞지 않으니 (② 아래) γ 0.37 과 함께 적는다.
- **전단 탄성률 G 는 이 논문 값이 아니다.** 원 논문 [74]–[77] 로 거슬러 인용하고, 부류 (실측 · DFT · 미상) 를 붙인다.
- **환원 전위는 [38] (Zhu · He · Mo 2016) 의 값이다.** 이 논문을 출처로 쓰지 않는다.
- **띠틈 · Tg 는 범함수를 붙여 인용한다** (PBE / HSE06). c-LLZO 표면 띠틈은 두 범함수에서 거의 같고 (2.20 / 2.19), 나머지는 HSE 에서 0.7–1.3 eV 커진다.
- **Tg 순위를 인용할 때는 범함수를 명시한다.** β 와 LATP 의 순서가 뒤집힌다.
- **phase-field 결과는 LLZO 한 물질 · '전자 있음 / 없음' 두 경우뿐이다.** "황화물에서도 고립 핵생성이 덜하다" 는 시뮬레이션 결과가 아니라 DFT 정성 판단에서 미룬 것이다.
- **Fig. 4 수치는 모두 판독값 (figure-read ≈) 이다.** 원문에 인쇄된 penetration depth · 금속 Li 양 수치는 없다.
- **'고립 핵생성 → 깊이 급증' 은 모형 안의 인과다.** 실험으로 보인 기전이 아니다.
- **실험 대조 값은 2 차 소환이다** (전자 전도도 [18] · CCD Table 2). 원 논문으로 거슬러 인용한다.
- **우리 값은 이 논문과 같은 줄에 두지 않는다.** β-Li₃PS₄ 값을 Li₆PS₅Cl 의 대리값으로 쓰지 않는다.

### 14b. 원문 내부 불일치 (확인한 산술과 함께)

① **Li⁺/Li⁰ 정렬 위치가 세 가지다.**
- 본문 (p.7353 · p.7354): Li 일함수 3 eV · Li⁺/Li⁰ 는 Li E_F 위 1.77 eV, 진공 아래 1.39 eV.
- [카드 산술] 1.77 + 1.39 = **3.16 eV ≠ 3 eV**. 진공 아래 1.39 를 믿으면 Li E_F 위는 3 − 1.39 = **1.61 eV** 다.
- Fig. 1 (PBE) [판독]: Li E_F ≈1.12 · Li⁺/Li⁰ ≈2.73 · 진공 ≈4.12 → 위 ≈1.6 / 아래 ≈1.4. 1.61 / 1.39 와 맞는다.
- Fig. S4 (HSE06) [판독]: Li E_F ≈1.04 · Li⁺/Li⁰ ≈2.42 · 진공 ≈4.04 → 위 ≈1.4 / 아래 ≈1.6. 본문과 거꾸로다.
- 따라서 본문의 '1.77' 이 나머지와 맞지 않는다. Fig. S4 는 위 · 아래가 바뀐 채 그려졌다.

② **LATP 의 2γ.**
- Table 1 의 'fracture energy' 0.88 J m⁻² 와 본문 · Table S2 의 γ 0.37 (0.3743) 이 맞지 않는다.
- [카드 산술] 2 × 0.37 = 0.74 (2 × 0.3743 = 0.749) → 0.14 어긋남.
- 나머지 셋: Li₂PO₂N 2 × 0.46 = 0.92 ✓ · β 2 × 0.19 = 0.38 ✓ · c-LLZO 2 × 0.85 = 1.70 vs 1.72 (+0.02 · 반올림 범위로 볼 수 있음).
- Table S2 의 어떤 LATP 슬랩도 γ = 0.44 가 아니다. 가장 가까운 것이 0.4258 (001-4-Li) · 0.4282 (001-3-Li) 이고 이 둘은 비화학량론이다. 그래서 0.88 이 어디서 왔는지 원문 안에서 찾을 수 없다.

③ **Fig. 4 패널 표기 (p.7356).**
- "a larger amount of metallic Li and deeper dendrite penetration depth in real LLZO (Figure 4a1−d1) than the ideal LLZO (Figure 4e1−h1)" — 캡션과 그림에서는 a1–d1 이 **Ideal**, e1–h1 이 **real (e@GB)** 이다. 서로 바뀌었다.
- "75 and 150 μm (Figure 4g1,h1, respectively.)" — 그림에서 g1 = 150 μm, h1 = 75 μm 다. 순서가 반대다.
- 같은 쪽의 "Without the trapped electrons at the GBs, the Li growth is continuous (Figures 4a−4d)" 와 p.7357 의 a1–d1 · e1–h1 언급은 캡션과 맞는다.

④ **SI II.6 의 그림 번호 (SI p.17).**
- "“ideal” LLZO (Figure S3) and real LLZO (Figure S4)" 라고 쓰지만, 실제 그림은 Figure S5 (ideal) · Figure S6 (real) 이다 (SI p.18 캡션). Figure S3 · S4 는 일함수 · HSE TDOS 그림이다.
- "Figure S4 j-g" 는 범위가 거꾸로 적혔다. 본문 p.7356 은 같은 비교를 "Figures S5g−j and S6g−j" 로 바르게 쓴다.

⑤ **β-Li₃PS₄ 의 Li 배치와 원자 수.**
- 본문 p.7352: "Li atoms were distributed 70% and 30% at 4b and 4c sites".
- SI p.2: 실험 [6] 의 70 % / 30 % 를 소개한 뒤, 계산 연구 [7] 의 "8d and 4d fully occupied but 4c empty" 구조를 "we chose" 했다고 쓴다. 본문과 SI 가 다른 배치를 말한다.
- Pnma 의 Wyckoff 자리 기호는 4a · 4b · 4c · 8d 이고 '4d' 는 없다. 4b 의 오기로 보이지만 원문 안에서는 확인할 수 없다 — 단정하지 않는다.
- [카드 산술] 원자 수: 8d 가득 (8) + 4b 가득 (4) = Li 12 = Z 4 × 3 → 단위 셀 = Li₁₂P₄S₁₆ = **32 원자**. 70/30 배치로 세어도 8 + 2.8 + 1.2 = 12 → 32 원자다. 그런데 SI p.2 는 "A bulk β-Li3PS4 unit cell consists of 16 atoms" 라고 쓴다. 16 원자는 2 화학식이라 8d 자리 다중도와 맞지 않는다.

⑥ **Li₂PO₂N 의 표면 띠틈 감소.**
- 초록 (p.7351): "the other three systems do not exhibit significant differences in the surface and bulk band gaps".
- Table 1 PBE 5.98 → 4.35 = **1.63 eV (27 %)** 감소, HSE 6.92 → 5.61 = 1.31 eV 감소 [카드 산술]. β (0.15) · LATP (0.18) 와 같은 '작은 변화' 로 묶이지 않는다.
- 본문 p.7354 의 "the surfaces of c-LLZO, LATP, and Li2PO2N are more conductive than their bulk" 는 LATP 를 넣고 β 를 뺐다. 그런데 β 와 LATP 의 감소 폭은 비슷하다 (0.15 vs 0.18).

⑦ **핵생성 속도의 지수 (본문 vs SI).**
- 본문 p.7353: J* = J₀* exp(−σ_inhomo ΔG*/**RT**).
- SI Eq. S10 · S13: exp(−σ_inhomo ΔG*/**k_bT**).
- [카드 산술 · 차원] Eq. S12 의 ΔG* = 16πγ³V_m²/3Δμ² 는 γ (J m⁻²) · V_m (m³ mol⁻¹) · Δμ (J mol⁻¹) 로 따지면 단위가 J (핵 하나당) 다. 그러니 k_bT 가 맞고, 본문의 RT 는 차원이 맞지 않는다.

⑧ **Table S4 κ̃₀ 정규화 식.**
- 인쇄된 식은 κ̃₀ = κ₀·(E₀/l₀²) 다. 이대로 계산하면 3.68×10⁻⁶ × 1.5×10⁷/10⁻⁸ ≈ **5.5×10⁹** 가 나온다.
- 인쇄된 값 2.45×10⁻⁵ · 4.25×10⁻⁵ 는 κ₀/(E₀ l₀²) (= κ₀/0.15) 와 맞는다 [카드 산술 ✓]. 식이 오기다.

⑨ **c-LLZO 표면 띠틈 값.**
- Table 1 · p.7353 은 PBE **2.20** eV 다.
- SI p.13 은 "the lower bandgap (2.3 eV) from the stoichiometric surface" 라고 쓴다.
- Fig. 3 의 c-LLZO CBM 시작은 [판독] ≈2.244 eV 다 (x 축 = VBM 기준).
- 0.04–0.1 eV 차는 DOS 문턱 정의나 선행 [5] 값을 옮긴 것으로 설명될 수 있어 오류로 단정하지 않는다. 다른 패널도 Fig. 3 시작점이 Table 1 과 0.03–0.05 eV 다르다 (β ≈2.62 vs 2.67 · LATP ≈2.21 vs 2.24 · Li₂PO₂N ≈4.35 ✓).

⑩ **CCD 비교의 비대칭 (p.7357 vs Table 2).**
- 본문: "The CCD is around 0.05−0.1 mA/cm2 for c-LLZO and 0.75 mA/cm2 for β-Li3PS4".
- c-LLZO 의 0.05 · 0.1 은 Table 2 에서 **단락한** 줄이다 ([18] · [19]). 단락하지 않은 줄은 0.046 · 0.049 다.
- β 의 0.75 는 **단락하지 않은** 줄이다 ([32] · CCD 의 하한일 뿐). 같은 β 에서 0.38 mA cm⁻² · 1.5 mAh cm⁻² 로 단락한 줄 ([24]) 도 있다.
- 정의 ("the maximum current density without short-circuiting" · p.7356) 대로 하면, 두 물질의 '단락 / 비단락' 기준이 서로 다르게 적용되었다.

⑪ **SI I.3 의 그림 번호.** SI p.8 은 "the TDOS is plotted in Figure S3" 라고 쓰지만, HSE06 TDOS 는 Figure S4 (SI p.10) 다. 본문 p.7353 은 "TDOS is plotted in Figure S4" 로 바르게 쓴다.

⑫ **참고문헌 중복 · 어긋남 · 오타** (참고문헌 쪽 p.7358–7359 쪽 그림으로 대조).
- 중복 넷:
  - [5] = [10] (Ren, Y.; et al. *Electrochem. Commun.* 2015, 57, 27−30)
  - [12] = [31] (Tsai, C.-L.; et al. *ACS Appl. Mater. Interfaces* 2016, 8, 10617−10626)
  - [13] = [52] (Cheng, E. J.; Sharafi, A.; Sakamoto, J. *Electrochim. Acta* 2017, 223, 85−91)
  - [45] = [71] (Song, Y.; et al. *Adv. Energy Mater.* 2019 · [45] 은 "9, 1900671" · [71] 은 "0, 1900671")
- 문장과 제목이 맞지 않아 보이는 인용 둘 (참고문헌 제목 기준):
  - p.7352 "force field-based simulations have predicted fracture and Li-ion diffusion at the GB in c-LLZO,51" — [51] 의 제목은 "Atomistic simulation derived insight on the irreversible structural changes of Si electrode during fast and slow delithiation" (*Nano Lett.* 2017).
  - p.7352 "LiPON as the atomic layer deposition.60" — [60] 의 제목은 "Lithium ion solvation and diffusion in bulk organic electrolytes …" (*J. Phys. Chem. B* 2015). ALD LiPON 은 바로 다음 [61] (Pearse 2017) 이다.
- 오타: p.7352 "Li2PON2" (= Li₂PO₂N) · [2] "Challenge0073 for Rechargeable Li Batteries" (p.7358 인쇄 그대로).

⑬ **2D 계산의 부피 단위 · 침투 깊이 정의.**
- Fig. 4j 의 y 축은 "Amount of Metallic Li in SE (μm³)" 인데 계산은 2D (500 × 500 μm) 다. 두께 가정은 원문에 없다 [미확인].
- 침투 깊이 정의 "the farmost position of the Li-metal phase toward the Li-anode surface" (p.7356) 는 방향 서술이 모호하다 ('음극에서 가장 먼 위치' 로 읽어야 Fig. 4i 와 맞다).

⑭ **"each material" 의 표면 전자 농도.**
- p.7354 는 "we calculated the static surface electron concentration in each material based on the DFT DOS results" 라고 쓴다.
- SI II.3 과 본문 p.7355 에는 c-LLZO (비화학량론) 값 0.337 mol L⁻¹ 하나만 있다. p.7352 도 "on one of the surfaces" 라고 쓴다.

⑮ **"the trend … is the same" vs Tg.**
- p.7353 은 GGA 와 HSE06 의 SE 간 경향이 같다고 쓴다.
- [카드 산술] Tg 순위: PBE Li₂PO₂N 2.69 > c-LLZO 1.11 > LATP 0.47 > β 0.13 · HSE Li₂PO₂N 2.88 > c-LLZO 1.23 > **β 0.25 > LATP 0.07**. β 와 LATP 가 뒤집힌다. 띠틈 순위만 같다.

⑯ **σ_SE 와 SI 가 인용한 전도도.**
- Table S4 의 LLZO σ = 1.0×10⁻⁵ S m⁻¹ (= 1.0×10⁻⁷ S cm⁻¹) 는 SI p.13 이 인용한 LLZO 전자 전도도 (~10⁻⁸ S cm⁻¹) 와도, Li 이온 전도도 (~10⁻⁴ S cm⁻¹) 와도 다르다.
- 무엇의 전도도인지 원문에 없다 [미확인]. 불일치로 단정하지 않고 '정체 미상' 으로 남긴다.

### 14c. 원문에 없는 것 (인용하려다 막히는 곳)

- 실측 G_c · K_IC · 입계 분리 에너지 · W_ad / W_sep
- E · B · C_ij · ν (DFT · 실측 모두 · 단 phase-field 입력용 LLZO · Li 의 E · ν 는 출처 없이 있음)
- 진공 두께 · 쌍극자 보정 · 전하 띤 슬랩의 배경 처리 · Fig. 2 등치면 값
- 슬랩 층수 (β 는 "six or more layers of PS4" · Li₂PO₂N 은 "Four … or more layers" 라고만 씀) · 최종 슬랩 원자 수 (LATP 제외)
- 무질서 배열 민감도 (단일 배열)
- β · LATP · Li₂PO₂N 의 c_e · phase-field 결과
- 온도 의존 (0 K DFT · 298 K phase-field 한 점)

---

## 15. 기법 용어 미니사전

| 용어 | 뜻 (이 논문에서) | 위치 |
|---|---|---|
| Eg,bulk · Eg,surface | 벌크 · 슬랩 (표면) 계산의 띠틈. 표면 상태가 있으면 Eg,surface 가 작아진다 | Table 1 · Fig. 1 |
| Tg | Li 금속 페르미 준위 (진공 아래 3 eV 로 놓음) 에서 SE 표면 CBM 까지의 에너지 차. 작을수록 Li 에서 SE 로 전자가 넘어가기 쉽다 | p.7353 · Table 1 |
| 진공 정렬 · 일함수 Φ | 슬랩 평면 평균 정전 퍼텐셜의 진공 평탄부 V_vac 를 기준점으로 삼고, Φ = V_vac − E_F 로 놓아 서로 다른 계의 띠를 같은 에너지 축에 올리는 절차 | Fig. S3 · p.7353 |
| Trasatti 관계 | 전극 전위 (vs SHE) 를 진공 기준 절대 에너지로 바꾸는 관계. 여기서는 Li⁺/Li⁰ (−3.04 V vs SHE) 를 '진공 아래 1.39 eV' 로 놓는 데 썼다 | p.7354 · [67, 68] |
| 전자 친화도 (EA) · NEA | 진공 준위와 CBM 의 차. CBM 이 진공보다 위면 음의 전자 친화도 (NEA) | p.7354 · [69, 70] |
| 과잉 전자 전하밀도 차 | (전자를 넣은 슬랩) − (중성 슬랩) 의 전하밀도. 넣은 전자가 어디에 앉는지 본다 | Fig. 2 · SI p.10 |
| LDOS · 표면 LDOS | 원소별 투영 DOS. '표면' 은 표면 원자 또는 표면 바로 아래 첫 층 원자만 더한 것 | Fig. 3 · p.7354 |
| tetrahedron + Blöchl | DOS · 전하밀도를 정밀하게 적분하는 점유 방식 (이완에는 Gaussian 0.1 eV) | p.7352 |
| 표면 에너지 γ (Eq. S1) | (E_slab − n μ_bulk − Σ n_i μ_i)/2A. 비화학량론 슬랩은 남는 원자를 Li 금속과 평형인 상의 화학 퍼텐셜로 보정한다 | SI p.6 |
| 'fracture energy' (= 2γ) | 가장 안정한 표면 γ 의 두 배. 벽개로 새 표면 두 개가 생기는 데 드는 DFT 에너지. 실측 파괴 인성이 아니다 | p.7356 |
| CCD (임계 전류 밀도) | "the maximum current density without short-circuiting" — 대칭셀에서 단락이 안 나는 최대 전류 | p.7356 |
| phase-field · Allen–Cahn | 상 경계를 0–1 사이 연속 변수로 다루는 방법. 비보존 변수의 이완 방정식이 Allen–Cahn 이다 | Eq. 2–3 |
| Butler–Volmer 결합 | Li 상 성장 속도에 c̃_Li⁺ · c̃_e 와 과전압 η 의 지수 항을 곱한 전기화학 구동항. 여기에 표면 전자 c̃_e 가 들어간다 | Eq. 2 |
| Nernst–Planck · Poisson 형 | Li⁺ 확산 + 전기 이동 (Eq. S4) · 전위 분포 (Eq. S5) | SI p.12 |
| 고전 핵생성 · 명시 핵생성 | ΔG* = 16πγ³V_m²/3Δμ² · J* = J₀* exp(−σ_inhomo ΔG*/k_bT) · Δt 마다 P_N = 1 − exp(−J*Δt) 를 난수와 비교해 격자 한 칸을 Li 핵으로 바꾼다 | Eq. 4 · Eq. S10–S13 |
| 고립 핵생성 (isolated nucleation) | 주 Li 전선과 떨어진 SE 내부 (입계 · 결함면) 에서 Li 금속이 새로 생기는 것. 침투 깊이가 계단처럼 뛴다 | Fig. 4i · k1 |
| intergranular growth | 결정 안이 아니라 입계를 따라 Li 가 침투하는 형태 | Fig. 4 · p.7356 |
| c_surf · λ_T | 0 K DFT 의 D(ε_F) 에 k_BT 를 곱해 얻은 표면 갇힌 전자 농도 (λ_T = 1 · 온도 보정 인자) | Eq. S7 |
| SEI (전자 절연성) | SE 가 Li 와 반응해 생긴 계면층. 전자를 막으면 덴드라이트가 멈출 수 있다는 것이 저자의 LATP 해석 | p.7357 |

---

## 16. 인용 카드에 돌려줄 답 (남의 카드는 고치지 않았다 · 메인이 반영)

- **이 편을 인용 · 계승한 litdb 카드**: 이번 요청에서 알 수 있는 것은 [F] 의 `pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament` 하나다. 그 카드의 원문 · digest 를 보지 못해 서로 대조하지 못했다 (§17).
- **어느 카드든 이 편을 '파괴 에너지 출처' 로 쓰고 있다면** 돌려줄 답:
  - 이 편의 'fracture energy' 는 실측이 아니라 DFT 2γ 다 (p.7356).
  - LATP 0.88 은 γ 0.37 과 맞지 않는다 (§14 ②).
- **이 편을 'β-Li₃PS₄ 전단 탄성률 6 GPa' 의 출처로 쓰고 있다면**: 이 편은 [75] (Baranowski 2016) 에서 가져왔다. 원 논문으로 고쳐 인용한다. 원전은 실측을 ν 0.29 로 바꾼 5–6 GPa (냉간 펠릿 · 상대밀도 80 % 급) 로 적고, 위 끝에 섞인 영률을 고쳐 셈하면 4.7–4.8 이다 [카드 산술 · `baranowski2016_…`].
- **이 편을 'Li₃PS₄ 전자 전도도 2.2×10⁻⁹ S cm⁻¹' 의 출처로 쓰고 있다면**: 원 출처는 [18] (Han et al. *Nat. Energy* 2019, 4, 187−196) 이고, 본문은 이를 "amorphous Li3PS4" 로 적는다 (p.7351).
- **'표면 띠틈이 줄어든다' 를 황화물 일반의 근거로 쓰고 있다면**: 이 편에서 β-Li₃PS₄ 의 감소는 0.15 eV (PBE) · 0.11 eV (HSE) 뿐이다. 크게 준 것은 c-LLZO 와 Li₂PO₂N 이다.

---

## 17. pustorino2025 대조 — 메인 세션 확인 목록

이 요청에 pustorino2025 원문 · digest 가 없어 아래는 **확인할 항목** 이고 판정이 아니다.

| 확인 항목 | 이 편의 기준 (위치) |
|---|---|
| 슬랩 선택 원칙 (다면체 보존 · 화학량론 · 대칭 끝 · 최저 γ) 을 따랐는가 | SI p.2–3 · p.7352 |
| 표면 에너지 식 · μ 기준 (Li 금속 평형상) 이 Eq. S1 과 같은가 | SI p.6 · Table S1 |
| 'fracture energy = 2γ' 정의를 그대로 썼는가 | p.7356 |
| Li E_F 를 진공 아래 3 eV 로 놓았는가, 아니면 DFT Li 일함수를 계산했는가 | p.7353 |
| Li⁺/Li⁰ 를 Li E_F 위 1.77 eV 로 놓았는가, 진공 아래 1.39 eV 로 놓았는가 (§14 ①) | p.7354 |
| 과잉 전자 면밀도 0.0046 e Å⁻² 를 썼는가 · 배경 전하 처리를 적었는가 | Table S3 · §10 ⑤ |
| PBE 와 HSE06 을 함께 냈는가 · Tg 순위가 범함수에 따라 바뀌었는가 | Table 1 · §14 ⑮ |
| 이 편의 β-Li₃PS₄ 값 (γ 0.19 · Eg,s 2.67 · Tg 0.13) 을 비교값으로 썼는가 — 썼다면 '다른 물질 · 같은 부류' 로 표기했는가 | Table 1 · p.7352 |

---

## 용훈 포메이션 — 트랙별로 이 논문이 닿는 곳

| 트랙 (1저자) | 이 논문이 주는 것 (쪽 · 그림 · 표 · 식 번호) | 우리 쪽 위치 (파일 경로만) | 다음 / 사용자 결정 (권고 한 줄) |
|---|---|---|---|
| ① W_ad (DEM-DFT · 점착 · 1저자 사용자) | 〔DFT-2γ 벽개〕 네 SE (Table 1 · p.7356) · Eq. S1 의 μ 보정 표면 에너지 (SI p.6) · Table S1 화학 퍼텐셜 · Table S2 끝 · 화학량론 민감도 (γ 0.3736–2.7123 J m⁻²) · **W_ad · W_sep 값은 없음** | kb/projects/wad_* · db/properties/adhesion.json | 2γ 는 '같은 상 벽개' 부류로만 각주에 소환하고 W_ad 줄과 섞지 않는다 · 우리 표면 에너지 μ 기준이 Eq. S1 (Li 금속 평형상) 과 같은지 확인할지 사용자 결정 |
| ② DEM (입자 파괴 · bonded-particle · 1저자 사용자) | Fig. 4 입계 침투 형태 (결정 75–500 μm · e@GB vs Ideal) · Table 1 G (문헌 · 부류 혼재) · 2γ (p.7356) · phase-field κ₀ · W 가 DFT γ 0.85 를 재현 (Table S4 · §4e 카드 산술) · κ_GB 값 없음 | litdb/INDEX_DEM.md · litdb/comparison_vs_ours_DEM.md | 입계 결합 매개변수 보정에 이 편 값은 쓰지 않는다 (입계 분리 에너지 없음) · §I 에 '부류: DFT 2γ · 형태는 정성 참고' 한 줄을 넣을지 사용자 결정 |
| ③ 우리 DFT 기준선 (탄성 · 표면 에너지 · 1저자 사용자) | β-Li₃PS₄ (100) S 끝 γ 0.19 · 2γ 0.38 · Eg PBE 2.82 / 2.67 · HSE 3.49 / 3.38 · Tg 0.13 / 0.25 · CBM = S · P (Table 1 · Fig. 3) · 슬랩 전자 기술자 절차 (§0 Q2) | db/properties/elastic.json · litdb/our_dft_baseline.md · litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md | pustorino 의 γ 대조표에 β-Li₃PS₄ 값을 '다른 물질 · 같은 부류' 한 줄로 둘지 · Li₆PS₅Cl 슬랩 Tg · 과잉 전자 계산 (§7c ①) 을 할지 사용자 결정 |
| ④ [혁주] LZO 코팅 NCA \| Li₆PS₅Cl 계면 (1저자 혁주 · 사용자 = 계산 담당) | — (이 편은 음극 쪽 Li 도금 · 석류석 c-LLZO 다. LZO 코팅 · 양극 계면 값은 없다. 진공 정렬 절차 (Fig. S3) 만 방법으로 간접 참고) | kb/projects/hyeokju_lzo_interface_2026_11_16.md | 인용하지 않는 것을 권고 (방법 참고만) |
| ⑤ 우주배터리 (극한 열환경 · 열 사이클 균열 · 1저자 사용자) | 간접: "imperfect interfacial contacts can lead to cracks during cycling because of the chemical strain induced by lithium concentration change" (p.7351) · 새 균열면이 전자 포획 자리가 될 수 있다는 가설 (p.7351–7352) · 모든 계산이 0 K DFT / 298 K phase-field 라 온도 의존은 0 | kb/projects/space_battery_track_2026_11_29.md | 열 사이클 균열 논의에 '균열면 전자 성질' 가설로만 인용할지 사용자 결정 (온도 · 열환경 근거로는 쓰지 않는다) |
| ⑥ CEI (Nd 계면 · 1저자 실험 쪽) | — | — ([F] 에 경로 없음) | — |
| ⑦ Ag–C 인터레이어 과제 (균열) | 간접: SE 의 입계 · 기공 · 균열면 전자 성질이 고립 Li 핵생성을 부른다는 모형 (Fig. 4 · p.7356) · 설계 기준 '전자 절연 SEI · 계면 개질' (p.7357) · Table 2 문헌 CCD (2 차 소환) · Au 완충층 언급 [31] (p.7351) | — ([F] 에 경로 없음) | 인터레이어 아래 SE 균열 속 Li 핵생성 논의의 배경 인용 후보 · CCD 값은 원 논문으로 거슬러 인용할 것 |

<!-- 끝 보고
slug: tian2019_se_electronic_mechanical_descriptors_dendrite
크롭 16 장 (본 것 7 / 안 본 것 9)
  · 본 것 = fig_1 · fig_2 · fig_3 · fig_4 · fig_S1 · fig_S2 · fig_S4
  · 안 본 것 = fig_S3 · fig_S5 · fig_S6 (크기 상한 · SI 쪽 그림으로만 봄, 크롭 아님) · tab_1 · tab_2 · tab_S1–S4 (PDF 글 층으로 읽음)
핵심 값:
  · c-LLZO 표면 띠틈 PBE 4.30 → 2.20 eV (HSE06 5.46 → 2.19) · 과잉 전자 위치 'surface-La' (주입 0.0046 e Å⁻²) — Table 1
  · 〔DFT-2γ 벽개〕 c-LLZO 1.72 · β-Li₃PS₄ 0.38 · Li₂PO₂N 0.92 · LATP 0.88 (γ 0.37 과 불일치) J m⁻² — Table 1 · p.7352
  · phase-field c_e 0.337 mol L⁻¹ (비화학량론 c-LLZO) → 75 · 150 μm 에서 고립 핵생성 계단 · 800 s 침투 깊이 e@GB ≈290 · ≈360 μm vs Ideal ≈90–110 μm (Fig. 4i figure-read ≈)
원문 내부 불일치:
  · ① Li⁺/Li⁰: 1.77 + 1.39 = 3.16 ≠ Li 일함수 3 eV · Fig. 1 ≈1.6/1.4 · Fig. S4 ≈1.4/1.6
  · ② LATP 2γ 인쇄 0.88 vs 2 × 0.37 = 0.74
  · ③ p.7356 Fig. 4 행 (real/ideal) · 열 (g1/h1) 표기가 뒤바뀜
  · ④ SI II.6 이 Fig. S5 · S6 을 'Figure S3 · S4' 로 부름
  · ⑤ β-Li₃PS₄ Li 배치 본문 (4b 70 % · 4c 30 %) vs SI (4c 비움) · "16 atoms" vs Wyckoff 다중도 산술 32 원자
  · ⑥ Li₂PO₂N 표면 띠틈 1.63 eV 감소 vs 초록 "no significant differences"
  · ⑦ J* 지수 RT (본문) vs k_bT (SI · 차원상 k_bT 가 맞음)
  · ⑧ Table S4 κ̃₀ 정규화 식 오기 (인쇄 값은 κ₀/(E₀ l₀²) 와 맞음)
  · ⑩ CCD: c-LLZO 는 단락 줄 · β 는 비단락 줄로 비교
  · ⑮ "trend … is the same" vs Tg 순위 β ↔ LATP 뒤집힘
  · 참고문헌 중복 넷 · 문장과 어긋나 보이는 인용 둘 ([51] · [60]) — 나머지는 §14b
남은 [미확인]:
  · 진공 두께 · 전하 띤 슬랩 배경 처리 · Fig. 2 등치면 값
  · Table S4 σ_SE 가 이온 · 전자 · 총 전도도 가운데 무엇인지 · κ_GB 값
  · phase-field 무작위 실현 수 · β · LATP · Li₂PO₂N 의 c_e
  · [75] G 값의 부류 (실측 / 계산) → 풀림: 실측 (압입 · 초음파) 을 ν 0.29 로 바꾼 값 (`baranowski2016_…`)
못 한 것:
  · pustorino2025 원문 · digest 와 프로토콜 대조 (§17)
  · 공유 파일 (INDEX · comparison · properties · talk 대기열 grep · git)
  · fig_S3 · S5 · S6 크롭 직접 판독 (쪽 그림으로만)
  · 참고문헌 원 논문 대조 (G 출처 부류)
INDEX 행 제안: tian2019_se_electronic_mechanical_descriptors_dendrite | Tian · Liu · Ji · L.-Q. Chen · Y. Qi — Chem. Mater. 31, 7351 (2019) | DFT (VASP PBE + HSE06 슬랩) + phase-field (LLZO 2D) | c-LLZO · β-Li₃PS₄ · LATP · Li₂PO₂N 의 표면 띠틈 · Tg · 과잉 전자 위치 · 2γ (DFT) → 덴드라이트 저항 순위 Li₂PO₂N > β ≈ LATP > c-LLZO · 'fracture energy' = DFT 2γ (실측 아님) | ✅
comparison_vs_ours 에 넣을 점:
  · 축 D (전자): '표면 띠틈 · Tg · 과잉 전자 국소화' 층이 우리 기준선에 없다 (공백 표기) · β-Li₃PS₄ 는 다른 물질이라 값을 나란히 두지 않는다
  · 축 C (기계): 'fracture energy = DFT 2γ' 부류 표지 규칙 — 실측 G_c · K_IC · W_ad 와 다른 줄
  · 슬랩 전자 기술자 절차 (Eq. S1 · 진공 정렬 · 과잉 전자 · 표면 LDOS) 는 물성 4 축 표가 아니라 '🔧 방법 원전' 블록으로
-->
