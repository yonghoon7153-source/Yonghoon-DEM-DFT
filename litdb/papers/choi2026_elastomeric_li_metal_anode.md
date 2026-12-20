# Choi 2026 (Advanced Energy Materials, DOI 10.1002/aenm.71104) — 친리튬(lithiophilic) 단분자층 + 나노-크럼플/마이크로-오목 탄성 Li metal anode

> slug `choi2026_elastomeric_li_metal_anode` · DOI `10.1002/aenm.71104` · type `DEM` · digested `2026-07-28` · status ✅
>
> ⓘ **정본 승격 2026-07-28** — 원본 `claude/stoic-knuth-NObVQ:docs/lit_choi2026_elastomeric_li_metal_anode.md`.
> 단일-서랍 규칙(CLAUDE.md)에 따라 이관 — 그전까지 DFT webapp 목록에 안 떴다.




> elements: F H Li N Ni O P
> methods: dft, functional, kpoint, pseudo

**인용:** Sungha Choi§, Donghyeon Nam§, Geon Choi§, Seonho Lee, Seungeun Paik, Yongkwon Song,
Seungyeop Choi, Jaejin Lim, Woojae Chang, Jeong Gon Son, Daegun Kim, Giwon Lee, Sungjun Park,
**Yong Min Lee**, **Seoin Back\***, **Yongmin Ko\***, **Jinhan Cho\***, "High-Performance Elastomeric
Lithium Metal Anodes Enabled by a Lithiophilic Monolayer-Assembled Nano-Crumpled Micro-Concave
Architecture", *Advanced Energy Materials* (2026), DOI 10.1002/aenm.71104, **2026, 6, e71104 (1 of 17)**.
**Open Access (CC BY-NC-ND 4.0).** 접수 2026-02-25 / 수정 2026-04-30 / 게재확정 2026-05-13.
§Sungha Choi·Donghyeon Nam·Geon Choi 동등기여.

**소속:** (1) Dept. of Chemical & Biological Engineering, **고려대(Korea Univ)** — 제1저자 S. Choi / 교신
J. Cho(jinhan71@korea.ac.kr); (2) Woodruff School of Mechanical Eng., **Georgia Tech** — D. Nam;
(3) KU-KIST Graduate School of Converging Science & Technology, **고려대** — 교신 S. Back; (4) Dept. of
Mechanical Eng., **서울대(SNU)** — S. Paik; (5) Materials Science & Engineering, **Northwestern Univ** —
Y. Song; (6) Dept. of Chemical & Biomolecular Engineering, **연세대(Yonsei)** — S. Choi, J. Lim, **Y. M. Lee**;
(7) Soft Hybrid Materials Research Center, **KIST**; (8) Gachon Univ; (9) Kwangwoon Univ; (10/11) Ajou Univ;
(12) Institute for Multiscale Matter and Systems(IMMS), **이화여대(Ewha)** — S. Back; (13) Energy &
Environmental Tech., Materials Research Institute, **DGIST** — 교신 Y. Ko(yongmin.ko@dgist.ac.kr).

★★ **LEAD = Jinhan Cho(고려대) + Yongmin Ko(DGIST) + Seoin Back(고려대/이화여대 — DFT).** **Yong Min
Lee(연세대 DTBL)는 공저자**(주도 아님) — DTBL 핵심 #266/#285/#286과 달리 협업·주변부. 이 논문은
**Li metal anode 표면/집전체 공학**(탄성 PDMS 집전체 + 친리튬 단분자층)으로, **#280** 항목 →
**TIER-4(· 타 화학계)** 유지.

**소재계:** ★ **음극(anode)/집전체 = 탄성 PDMS(Sylgard 184) 기반 Li metal anode**. 구조 = (i) **나노-크럼플
(nano-crumpled, λ≈2.2 µm·진폭 0.9 µm)** + (ii) **마이크로-오목(micro-concave, 15 µm PS 콜로이드 주형)** 이중
계층, (iii) **Au NP/TREN LbL** 시드층 → **Ni 전기도금**, (iv) **친리튬 TREN(tris(2-aminoethyl)amine, M_w≈146,
~0.6 nm) 단분자층(SAM)**. 양극(상대) = **LiFePO₄(LFP)**. 전해질 = 대칭셀 1 M LiTFSI in DME/DOL(1:1)
+ 5 wt% LiNO₃; full-cell 1 M LiPF₆ in EC/DEC(1:1) + 10 wt% FEC.
★★ **우리 LPSCl sulfide ASSB가 아니다** — **Li metal 음극/집전체 계면공학(탄성역학·덴드라이트·친리튬 화학)**
+ 액체전해질 LFP full-cell. 우리 프로젝트(sulfide ASSB **양극** 압축 + 수송, DEM 접촉망 + MPM 소성)와
**전극·소재·물리가 전부 다르다.**

**한 줄 핵심 변수:** **집전체의 "기계적 컴플라이언스(낮은 탄성률) × 친리튬성"을 동시에 준다** — 부드러운
탄성 PDMS(E≈31.4 MPa)가 도금/탈리 중 계면응력을 완화(rigid Ni plate E≈2×10⁵ MPa와 대비)하고, TREN의
아민(−NH₂)이 Li 핵생성 장벽을 낮춰(Ni plate 124.5 mV → TREN/C-Ni-PDMS **11.0 mV**) 균일·무덴드라이트 도금.

---

## ★ 한 문장 결론 — 이게 무엇이고 우리에게 (매우 낮은) 관련성

**부드러운 탄성 PDMS 집전체에 나노-크럼플 + 마이크로-오목 이중구조를 형성하고(Au NP 자기조립 → Ni 전기도금),
친리튬 아민 단분자층(TREN)을 입히면, (i) 낮은 탄성률(31.4 MPa)이 Li 도금/탈리 중 계면응력을 완화하고
(ii) 아민의 친리튬성이 핵생성 과전위를 낮춰(11.0 mV) 덴드라이트를 억제해, 대칭셀 ~2,100 h @ 3 mA cm⁻²/
3 mAh cm⁻²·full-cell(Li‖LFP) 90.2% @ 1,000 cycles(1C)를 달성한다.**

**우리 프로젝트 관련성(매우 낮음, TIER-4):** 이 논문은 **Li metal 음극/집전체 계면공학**(탄성역학 + 덴드라이트
+ 친리튬 분자화학) + **액체전해질 LFP full-cell**이다 — 우리 **LPSCl sulfide ASSB의 연속체/접촉망 DEM+MPM
양극 압축·수송**과 전극(음극 vs 양극)·소재(PDMS/Li metal/액체전해질 ≠ LPSCl SE/NMC811)·물리(도금 응력완화·
덴드라이트·분자 친리튬성 ≠ 고체입자 압축·접촉전도)가 전부 다르다. **Yong Min Lee는 공저자(주도 아님).**
유일한 (먼) 접점은 **한 줄**: "사이클 중 부드러운 계면에서의 응력완화(stress relaxation)"가 우리 **MPM 소성역학
/ #285 spring-back** 테마와 멀리서 인접하나 — 이는 **탄성 집전체 위 Li 도금 응력**이지 우리 **양극 압축**이 아니다.
**transport/압축/σ/porosity 앵커가 절대 아니다.** 관련성을 부풀리지 않는다.

---

## 1. 배경 / 동기 (Introduction, p.1–3)

- **Li metal 음극(LMA)의 약속과 문제.** Li metal = 이론용량 **3,861 mAh g⁻¹**, 산화환원전위 −3.04 V(vs SHE),
  밀도 0.534 g cm⁻³ → 차세대 고에너지밀도 후보. 그러나 **반복 사이클 중 Li 덴드라이트 성장 → SEI 파열·재형성
  → 쿨롱효율↓·용량열화·내부단락(안전)** → 실용화의 핵심 걸림돌.
- **기존 완화전략과 한계.** (i) 인공 SEI 강화, (ii) **친리튬 3D 전도 골격(host)** — 핵생성장벽↓·전류분포 균질화·
  전하수송↑로 균일 Li 도금 유도. 그러나 **친리튬성 + 견고한 전도 + 최적 다공도**를 동시에 만족하기 어렵고,
  금속 골격의 **본질적 강성(rigidity)** + 약한 계면 적합성 → 큰 부피변동을 못 버텨 구조열화·계면불안정.
- ★ **rigid 집전체의 응력 문제.** rigid Ni plate(E≈2×10⁵ MPa)에 Li가 도금되면 고체-고체 계면 곡률/형상에
  의존하는 **기계·전기화학 응력**이 발생 → 국소 전류증폭·돌출형 덴드라이트(Monroe-Newman[33], Wang Nat.
  Energy 2018[36]). **기계적 컴플라이언스 host**(부드러운 집전체)는 이 응력을 탄성변형/구조완화로 일부
  흡수 → Li flux를 저응력 영역으로 유도.
- **탄성체(elastomer) 집전체의 매력과 난제.** 낮은 유효탄성률 → 응력완화 효율↑. 그러나 **전기전도 + 친리튬성
  + 잘 정의된 구조**를 동시에 부여하기 어렵다 — 스퍼터/증착/수열 금속화는 변형 시 **취성막 균열·복잡표면
  부적합**, 전도성 필러 충전은 **고함량 필요 → 기계컴플라이언스 저하**.
- **본 연구(명시):** **이중 나노-크럼플 / 마이크로-오목 + 친리튬 SAM(Scheme 1)**. 비파괴·가역적 PDMS
  **swelling-deswelling**으로 (i) Au NP(toluene 비극성 swelling) 조립 → (ii) TREN(ethanol 극성 deswelling)
  단분자 가교 → **나노-크럼플** 자발 형성, **마이크로-오목**은 PS 콜로이드 주형. → Ni 전기도금으로 컴플라이언스
  유지한 연속 금속막. **탄성역학·표면구조·친리튬 분자화학의 시너지**가 Li 핵생성 과전위↓·기계/전기화학응력↓·
  덴드라이트 억제.

**약어:** LMA/LMB=lithium metal anode/battery; PDMS=poly(dimethyl siloxane); SAM=self-assembled monolayer;
TREN=tris(2-aminoethyl)amine; TOABr=tetraoctylammonium bromide; LbL=layer-by-layer; QCM=quartz crystal
microbalance; SEI=solid-electrolyte interphase; CEI=cathode-electrolyte interphase; ECSA=electrochemically
active surface area; C_dl=double-layer capacitance; CV=cyclic voltammetry; CDD=charge density difference;
DFT=density functional theory; F-Ni-PDMS=flat(나노-크럼플만) Ni-PDMS; C-Ni-PDMS=concave(오목)+크럼플
Ni-PDMS; TREN/C-Ni-PDMS=거기에 TREN SAM 추가(최종); N/P=음극/양극 용량비.

---

## 2. 소재 & 제작 (Experimental Section, SI)

### 2.1 Au NP 시드 + 나노-크럼플 (Fig 1, Scheme 1, Fig S1–S10)
- **TOABr-Au NP:** 변형 Brust-Schiffrin법 → toluene 분산 **직경 ~7–8 nm**(HR-TEM, Fig S1).
- **PDMS(200 µm 두께):** 전구체:경화제 10:1, spin-coat·100 °C 1 h 경화. 이후 **티올화(SH-PDMS)** — (3-mercapto-
  propyl)trimethoxysilane/KOH-MeOH, 50 °C(Brook법[S2]) → 금속친화 표면.
- **LbL 시드(Au NP/TREN)ₙ:** SH-PDMS를 TOABr-Au NP(5 mg/mL, toluene) 30 min → rinse → TREN(1 mg/mL, ethanol)
  15 min → rinse, **n회 반복**. 비극성 toluene에서 PDMS swelling → ethanol deswelling 시 **측면 압축응력 →
  buckling instability → 나노-크럼플 자발 형성**(Bowden[39]/Chung[40] 이론).
  - **QCM(Fig 1c):** bilayer당 질량증가 Δm ≈ **6.9 µg cm⁻²**(선형) → 균일 LbL 성장. TREN 입힐 때 bulky
    TOABr(M_w~547) → 작은 TREN(M_w~146) 리간드 교환으로 Δm 소폭 감소.
  - **FT-IR(Fig 1b):** TOABr C–H 신축(2850–2960 cm⁻¹) → TREN 침착 후 소멸 = 리간드 교환 확인.
  - **시트저항(Fig 1d):** bilayer 1→3에서 ~10⁵ → **~88 Ω sq⁻¹**(전기도금 가능 수준).
  - **크럼플 형상(AFM, Fig 1f):** **파장 λ ≈ 2.2 ± 0.5 µm, 진폭 A ≈ 0.9 ± 0.2 µm.**
  - **크럼플 식(eq.1):** λ = 2πT·(Ē_f/3E_s)^(1/3) = 2πT·(Ē_f/3E_s·(1−ν_s²))^(1/3). T=Au NP층 두께(~142 nm),
    E_s≈2.4 MPa(PDMS), ν_s≈0.5 → **유효 Au NP막 모듈러스 Ē_f ≈ 141.2 MPa**(bulk Au thin film 5.5×10⁴ MPa보다
    크게 낮음 — 입자조립막이라 연성).
  - 일반성: Ag·Cu NP도 같은 LbL로 크럼플 형성(Fig S4); 10×10 cm² 대면적 가능(Fig S5).

### 2.2 마이크로-오목 + Ni 전기도금 (Fig 2, Fig 3a, Fig S7–S18)
- **마이크로-오목(C-PDMS):** 15 µm **PS 콜로이드**를 PDMS 위에 기계적 rubbing → 육방최밀 단분자층 자기조립 →
  PDMS 몰딩·경화 → PS 제거 → **오목 마이크로캐비티**(Park[44]/Jang[45]). 그 위에 (Au NP/TREN)₃ LbL.
- **Ni 전기도금(Watts bath, 25 mA cm⁻², 2-전극):** Au NP/TREN 시드 위에 연속·등각 Ni막 → 나노-크럼플 형상
  **그대로 복제**(FE-SEM/EDS, Fig 2a, Fig S6). Ni막 두께 ∝ 도금시간:
  **30 s ~80 nm / 60 s ~150 nm / 120 s ~335 nm / 180 s ~490 nm**(거의 선형, Fig S8).
- ★ **유효 탄성률(나노압입, Oliver-Pharr, Fig 2c, Fig S12):** reduced modulus(22/24/39/42 MPa @30/60/120/180 s)
  → Es ≈ **29.3 / 31.4 / 52.5 / 55.7 MPa** @30/60/120/180 s(ν=0.50 가정). **60 s(Ni ~150 nm)** 가 컴플라이언스
  유지하며 충분한 전도 → **production 선택**. 120/180 s는 Ni 치밀화로 강성↑(rigid 쪽). (Es = Er/(1−ν_s²) 근사,
  diamond compliance 무시.)
- **시트저항/전도도(Fig 2b):** 도금 30 s에서 ~4.0 → **0.23 Ω sq⁻¹**(180 s) — 3자릿수 이상 감소(시드 대비).
  전도도 ~4.6×10⁴(60 s) → 6.7×10⁴ S cm⁻¹(180 s).
- **기계내구(Fig 2g, Fig S13–S14):** **굽힘반경 1.3 mm 20,000 cycles**에서 30 s·60 s 전극 저항 안정; 150%
  인장도 30 s·60 s 무결, 120/180 s는 저항급증·마이크로크랙. → **얇은 Ni(≤~155 nm)가 탄성체 컴플라이언스 보존.**
- **구조 안정성(Fig S11):** 1 M LiTFSI(DOL/DME)·1 M LiPF₆(EC/DMC) 150 h 침지 후 PDMS 치수변화 무시(나노-크럼플
  보존). toluene에선 ~1.3× 팽윤(고용해도).

### 2.3 친리튬 TREN 단분자층 (Fig 4, Fig S24–S27)
- **C-Ni-PDMS를 TREN(1 mg/mL) 15 min** 침지 → Ni 표면에 **−NH₂ 다점 결합 친리튬 단분자막**(공유결합, 시트저항
  불변 = 전도 보존, Fig S24b). EDS로 외부·오목 내부 모두 −NH₂ 등각분포(Fig S24c).
- **XPS(Fig S25):** Ni 2p₃/₂ 음의 시프트(852.0 Ni⁰/853.1 Ni(OH)₂/855.1 NiO) = 아민 전자공여 → Ni 강한 전자
  상호작용; N 1s(400.7 NH₂–Ni / 399.9 N–C₃ / 399.1 –NH₂) = TREN 그래프트 확인.
- **젖음성(Fig S26):** 전해질 접촉각 C-Ni-PDMS ~35° → **TREN/C-Ni-PDMS ~17°**(친리튬 −NH₂로 젖음↑).

### 2.4 셀 조립 (Experimental Section, SI)
- **대칭/half-cell:** CR2032, Li foil(35 µm) 상대/기준, glass-fiber separator(750 µm), 전해질 1 M LiTFSI
  DME/DOL(1:1) + 5 wt% LiNO₃.
- **Li‖LFP full-cell:** 전극에 Li 사전도금(0.5 mA cm⁻², 20 h = **10 mAh cm⁻²**) → LFP(7.8 mg cm⁻², ~83 µm,
  활물질:카본:바인더 8.8:0.4:0.8) 대향. 전해질 1 M LiPF₆ EC/DEC(1:1) + 10 wt% FEC, 2.5–3.9 V, 1C=170 mAh g⁻¹.
  추가: **N/P≈1.7 lean-Li**(LFP 7.83 mg cm⁻², Li 2 mAh cm⁻²) 가혹조건 검증.
- **파우치셀:** TREN/C-Ni-PDMS에 Li 사전도금 10 mAh cm⁻² → LFP(17.1 mg cm⁻², ~2.9 mAh cm⁻²) double-stack.
- **DFT(SI):** **VASP 5.4.4, PAW-PBE + DFT-D3, cutoff 400 eV, (2×2×1) k-mesh, EDIFF 1e−4 eV·force 0.05 eV/Å,
  GGA+U(Ni U=6.2 eV)**, Ni(OH)₂/TREN-Ni(OH)₂ 슬랩 위 흡착에너지·CDD; **VASPsol** 암시적 용매(DME/DOL ε=7.17). (Ni 6.2 = MP 기본값 · 인쇄된 출처 예: `moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo` Table I · II · 2026-12-21)
- **COMSOL Multiphysics 6.3:** Tertiary Current Distribution(electroneutrality) — 오목 캐비티 형상이 전해질
  전류밀도분포에 미치는 영향(Fig 3c).

---

## 3. 핵심 메커니즘 — 4가지 시너지 축

**(1) 기계적 컴플라이언스(낮은 탄성률) → 계면응력 완화.** rigid Ni plate(E≈2×10⁵ MPa)는 Li 도금 시 곡률/형상
의존 응력집중 → 돌출 덴드라이트. **탄성 PDMS host(E≈31.4 MPa, 60 s)** 는 탄성변형/구조완화로 국소응력을
저응력영역으로 분산. 단 **너무 두꺼운 Ni(120/180 s)** 는 강성↑ → 과전위↑(97.1/123.5 mV) → 컴플라이언스가
핵생성에 직접 영향. **60 s가 전도-컴플라이언스 최적**(과전위 58.0 mV, F-Ni-PDMS 기준).

**(2) 이중 계층구조(나노-크럼플 + 마이크로-오목) → 표면적↑ + 균일 Li flux.** 나노-크럼플 = 전기화학 활성면적
↑(ECSA C-Ni-PDMS **27 cm²** ≫ Au-스퍼터 평활오목 ≪); 마이크로-오목 = Li 수용 자유부피. **COMSOL(Fig 3c):**
평활오목(Au-스퍼터)은 전류선이 **rim(가장자리)에 집중**·내부 빈약(rim-focusing) → 불균일 도금; **나노-크럼플
오목(C-Ni-PDMS)** 은 전류선이 캐비티 **내부까지 침투·균질** → 등각 무덴드라이트 Li(Fig S23). 나노-크럼플 없는
평활오목은 과전위 83.2 mV로 오히려 나쁨 → **나노-크럼플이 결정적.**

**(3) 친리튬 TREN(−NH₂) → 핵생성 장벽↓ + 음이온선택 흡착.** 아민의 lone-pair가 Li⁺ 배위 → 핵생성 과전위
**C-Ni-PDMS 21.4 mV → TREN/C-Ni-PDMS 11.0 mV**(@0.5 mA cm⁻²). DFT(Fig 4b): TREN이 Ni(OH)₂ 위 **Li⁺ 흡착
소폭↑** + **음이온(NO₃⁻·TFSI⁻) 흡착 ~0.2–0.3 eV↑**(용매 DME/DOL은 ~0.1 eV 미미) → 음이온 우선흡착(CDD Fig
S28–S29) → **LiNO₃ 환원 촉진 → Li₃N·LiF-rich 무기질 SEI**. R_ct도 C-Ni-PDMS ~28.4 → **TREN/C-Ni-PDMS ~14.0
Ω cm²**(절반).

**(4) Ni native oxide(NiO/Ni(OH)₂) → LiNO₃ 4-전자환원 촉매.** Ni 표면 산화막이 nitrate 친화·저과전위 → LiNO₃
선택환원 촉진 → Li₃N·LiNₓOᵧ-rich 견고 SEI 형성([48] 인용). TREN가 이 위에 추가로 무기질 SEI 강화.

⇒ 우리 식으로: **집전체의 "역학(컴플라이언스) + 표면구조 + 분자 친리튬성"이 결합해 Li 도금 균일성을 달성** —
모두 **음극측 도금 동역학·SEI 화학·계면역학**이 주체. 우리 모델은 **양극측 입자압축·접촉전도**이며, 도금/덴드
라이트/SEI/분자친리튬성을 다루지 않는다. **개념(부드러운 계면의 응력완화)만 멀리서 인접**, 수치·메커니즘 차용 없음.

---

## 4. 섹션별 결과 — 모든 수치 (Results, p.4–15)

### 4.0 헤드라인 수치 (Abstract + Conclusion)
| 지표 | 값 | 비고 |
|---|---|---|
| **유효 탄성률(elastomer host)** | **31.4 MPa**(60 s) | rigid Ni plate ≈ 2×10⁵ MPa 대비 ~6,400× 낮음 |
| **나노-크럼플 λ / 진폭 A** | **λ ≈ 2.2 µm / A ≈ 0.9 µm** | AFM |
| **마이크로-오목 크기** | **15 µm**(PS 콜로이드 주형) | 육방최밀 |
| **TREN SAM 두께** | **~0.6 nm** | M_w≈146 |
| **Li 핵생성 과전위** | **124.5(Ni plate) → 21.4(C-Ni-PDMS) → 11.0 mV(TREN/C-Ni-PDMS)** | @0.5 mA cm⁻² |
| **대칭셀 수명** | **~2,600 h @ 1/1**, **~2,100 h @ 3/3** (mA cm⁻²/mAh cm⁻²) | abstract; ★아래 표기주의 |
| **Li‖LFP full-cell 유지율** | **90.2% @ 1,000 cycles(1C)** | LFP 2.64 mg cm⁻², 2.5–3.9 V |
| **R_ct(TREN 효과)** | **28.4 → 14.0 Ω cm²** | TREN로 절반 |
| **Li⁺ 확산계수 D** | **0.20 / 1.08 / 5.40 ×10⁻¹² cm² s⁻¹**(Ni plate / C-Ni-PDMS / TREN/C-Ni-PDMS) | Warburg(EIS) |
| **체적 에너지밀도(full-cell)** | **~4.3 mWh cm⁻²** @0.2C | 고로딩 LFP 7.83 mg cm⁻² |

★ **대칭셀 수명 표기 주의(논문 내부 변동):** Abstract/Conclusion = **~2,100 h @ 3/3**; §2.4 본문 + Fig 4
caption = **2,170 h @ 3/3** 및 **2,600 h @ 1/1**; SI Table S1 = **~2,200 h @ 3/3** 및 **2,600 h @ 1/1**.
모두 동일 데이터의 반올림 차이 — 우리 노트는 Abstract 기준(~2,100/2,600 h)을 1차, 본문 2,170 h를 부기.
**(이 수치는 우리 모델과 무관, archive 기록용.)**

### 4.1 나노-크럼플 F-Ni-PDMS (Fig 1–2)
- **시드 LbL:** Δm 6.9 µg cm⁻²/bilayer(QCM), 시트저항 10⁵→88 Ω sq⁻¹, Ē_f 141.2 MPa.
- **Ni 도금 시간 최적화(Fig 2c–g):** Es 29.3/31.4/52.5/55.7 MPa·과전위 80.0/58.0/97.1/123.5 mV @30/60/120/180 s
  → **60 s 최적**(최저 과전위 + 안정 사이클 + 20,000회 굽힘 무결). 30 s는 Ni 너무 얇아(~80 nm) 불완전 피복·
  진행성 열화; 120/180 s는 과강성. CE(Fig 2f): 60 s만 장수명 안정, 30/120/180 s는 조기 열화.

### 4.2 마이크로-오목 C-Ni-PDMS (Fig 3)
- **ECSA(CV, 비-Faradaic 0.85–0.95 V, 1 M KOH):** C_dl = 0.62(F-Ni-PDMS)/0.68(Au-스퍼터 오목)/**1.08 mF**
  (C-Ni-PDMS) → ECSA = C_dl/C_s(C_s,Ni=0.04 mF cm⁻²) → C-Ni-PDMS **27 cm²** 최대(나노-크럼플 효과, Fig S17).
- **COMSOL 전류분포(Fig 3c):** Ni plate 균일낮음 / F-Ni-PDMS 측면 중간변형 / **C-Ni-PDMS 캐비티 내부까지 전류선
  침투**(평활오목 Au-스퍼터는 rim 집중, Fig S19). → 나노-크럼플 오목이 균질 Li flux.
- **과전위(Fig 3d):** C-Ni-PDMS **21.4 mV** < F-Ni-PDMS(나노-크럼플만, 평활 Ni plate보다 낮음) ≪ Au-스퍼터
  평활오목 **83.2 mV**(나노-크럼플 없으면 오목구조도 오히려 나쁨). → **나노-크럼플 + 오목 둘 다 필요.**
- **계면저항(Fig 3e, Fig S21):** C-Ni-PDMS 최소 R_int/R_ct. **CE ~100% over 250 cycles @1/1**(Fig 3f).
  도금형상(Fig S23): C-Ni-PDMS는 오목 내부까지 dense·무덴드라이트 등각 Li; 평활오목은 rim 다공·내부 빈약.

### 4.3 친리튬 TREN/C-Ni-PDMS (Fig 4)
- **과전위:** TREN로 21.4 → **11.0 mV**(@0.5 mA cm⁻²) — 추가 핵생성장벽↓.
- ★ **DFT 흡착에너지(Fig 4b, 더 음수 = 강한 결합):**
  | 흡착종 | C-Ni-PDMS(Ni(OH)₂) | TREN/C-Ni-PDMS | TREN 효과 |
  |---|---|---|---|
  | **Li⁺** | (기준) | 소폭 강화 | 친리튬성↑ → 핵생성장벽↓ |
  | **NO₃⁻** | | ~0.2–0.3 eV↑(더 음수) | 음이온 우선흡착 |
  | **TFSI⁻** | | ~0.2–0.3 eV↑(더 음수) | 음이온 우선흡착(CDD 가장 큼, Fig S28) |
  | **DME / DOL(용매)** | | ~0.1 eV(미미) | 용매보다 음이온 선택 |
  - **TREN 단일분자 Ni(OH)₂ 흡착에너지 −0.84 eV**(안정, Fig S27). → **음이온 우선흡착 → LiNO₃·TFSI 환원 →
    Li₃N·LiF-rich 무기질 SEI**(full-cell DFT Fig S42: PF₆⁻ 최강 음이온흡착·FEC LUMO −0.84 eV ≪ EC/DEC → FEC
    우선환원 = inorganic SEI former).
- **계면 동역학:** R_ct 28.4 → **14.0 Ω cm²**(절반); Li⁺ 확산계수 D **0.20 → 1.08 → 5.40 ×10⁻¹² cm² s⁻¹**
  (Ni plate → C-Ni-PDMS → TREN/C-Ni-PDMS, Warburg, Fig 4d).
- ★ **대칭셀 장수명(Fig 4h,i):** @1/1 — Ni plate 조기 전압요동·불안정, C-Ni-PDMS 안정 >1,400 h, **TREN/C-Ni-PDMS
  >2,600 h** 평활 저과전위. @3/3 — **TREN/C-Ni-PDMS ~2,100 h(abstract)/2,170 h(본문)** > C-Ni-PDMS ~1,000 h.
  추가 5 mA cm⁻²/1 mAh cm⁻² 500 h(Fig S34). SEI(Fig 4 XPS, S31): TREN가 무기질(LiF·Li₃N) 비율↑·유기탄산염↓.
- **사이클 형상(Fig 4g, S33):** 600 cycles 후 C-Ni-PDMS 심한 형상열화·불규칙 Li 응집 vs TREN/C-Ni-PDMS
  compact·무덴드라이트 보존.

### 4.4 Li‖LFP full-cell (Fig 5)
- **표준(LFP 2.64 mg cm⁻², 1C):** Li-TREN/C-Ni-PDMS‖LFP **~90.2% @ 1,000 cycles**, CE ~100%. Li-C-Ni-PDMS는
  ~500 cycles 후 급락·덴드라이트 내부단락(Fig S36). 5C 고율도 안정(Fig S37).
- **고로딩/lean-Li(LFP 7.83 mg cm⁻², N/P≈1.7, Fig 5d, S44):** Li-TREN/C-Ni-PDMS 3 pre-cycle 후 ~162.3 mAh g⁻¹
  → 0.5C에서 159.5 mAh g⁻¹·**150 cycles 후 94% 유지**·CE 높음; Li-C-Ni-PDMS ~120 cycle 파국. **N/P≈1.7
  가혹조건에서도 덴드라이트 억제 입증.**
- **율속(Fig 5e,f):** 0.2/0.5/1.0/2.0/5.0C에서 Li-TREN/C-Ni-PDMS 일관 우위(162/158/143/130/105 mAh g⁻¹),
  1.0C 복귀 시 ~97% 회복(C-Ni-PDMS ~94%). **체적용량 ~4.3 mWh cm⁻² @0.2C**, 2.7 mWh cm⁻² @5.0C(20.5 mW cm⁻²).
- **SEI 추적 XPS(Fig 5c, 10/100/500 cycles):** LiF(684.5)·Li₃N(398.5)-rich 무기질 SEI 유지·유기성분 적음 →
  견고·균질 계면(Fig S43 N 1s: Li₃N 우세 유지).
- **자기방전(Fig S39):** Li-TREN/C-Ni-PDMS‖LFP 120 h 휴지 후 OCV ~3.46 V 안정·후속 방전 99.6% 유지
  (C-Ni-PDMS는 3.40 V 급락·~96%).
- **고로딩 파우치(Fig S45):** LFP 17.1 mg cm⁻²(1.5×2 cm²) 방전용량 ~7.4 mAh·138 cycles 안정(평균 3.31 V →
  면적에너지 ~8.2 mWh cm⁻²).

### 4.5 안전·남용 시험 (Fig S40–S41)
- **과충전(anode-free, 8 V cutoff, Fig S40):** TREN/C-Ni-PDMS는 점진·안정 전압상승(급락·단락 없음) vs Cu plate
  조기 불안정·덴드라이트 단락.
- **못 관통(nail penetration, 100% SOC 파우치, Fig S41):** 표면온도 상승 Ni plate(최고) > C-Ni-PDMS(중간) >
  **TREN/C-Ni-PDMS(최소)** → 탄성·균질 도금이 열폭주 억제.

---

## 5. 그림 한 장씩 — 무엇을 보이고 (우리는 거의 안 씀)

### 본문 Figures
- **Scheme 1:** 전체 제작·작동원리 모식 — SH-PDMS → LbL(toluene swelling/ethanol deswelling) → 나노-크럼플,
  Ni 전기도금(전기장분포·균일 Li 성장), TREN SAM(Li₃N·LiF SEI) → 균일 도금.
- **Fig 1:** 크럼플 전도 PDMS 제작 — (a) 모식, (b) FT-IR C–H 소멸(리간드 교환), (c) QCM 6.9 µg cm⁻²/bilayer,
  (d) 시트저항 10⁵→88 Ω sq⁻¹, (e) (Au NP/TREN)₁₋₃ 크럼플 SEM, **(f) AFM λ=2.2 µm·A=0.9 µm.**
- **Fig 2:** F-Ni-PDMS 역학·전기화학 — (a) SEM+EDS(Au/Ni), (b) 시트저항/전도도 vs 도금시간(0.23 Ω sq⁻¹),
  **(c) 탄성률 29.3/31.4/52.5/55.7 MPa @30/60/120/180 s**, (d) 핵생성 V-Q곡선, (e) Nyquist, (f) CE(60 s 안정),
  (g) 60 cycle 후 SEM(30/60/180 s).
- **Fig 3:** C-Ni-PDMS — (a) 오목 PDMS 제작(PS 콜로이드 rubbing), (b) SEM+EDS, **(c) COMSOL 전류분포(Ni plate
  /F-Ni-PDMS/C-Ni-PDMS — 오목 내부 침투)**, (d) 핵생성 V-Q(21.4 mV), (e) Nyquist, (f) CE ~100% over 250 cyc.
- **Fig 4:** ★ TREN/C-Ni-PDMS — (a) 핵생성 V-Q(11.0 mV), **(b) DFT 흡착에너지(Li⁺/NO₃⁻/TFSI⁻/DME/DOL)**,
  (c) Nyquist(R_ct 14.0), **(d) D_Li⁺ 0.20/1.08/5.40×10⁻¹²**, (e) CE, (f) 대칭full Nyquist, (g) 100 cyc 후 SEM,
  **(h) 대칭 1/1 >2,600 h, (i) 대칭 3/3 ~2,170 h.**
- **Fig 5:** Li‖LFP full-cell — **(a) 1C 1,000 cyc 90.2%**, (b) Nyquist 진화, **(c) F 1s·Li 1s XPS(LiF·Li₃N
  SEI, 10/100/500 cyc)**, (d) 고로딩 N/P~1.7 0.5C, (e) 율속 0.2–5.0C, (f) 율속 V곡선+Ragone(~4.3 mWh cm⁻²).

### SI 주요(스킴): S1 Au NP HR-TEM(~7 nm)/TREN FT-IR, S2 UV-vis(plasmon red-shift), S3 Au 4f XPS·LbL 단면두께
142/151/160 nm, S4 Ag/Cu NP 크럼플, S5 10×10 cm² 대면적, S7 Ni 도금시간별 단면, **S8 Ni 두께 80/150/335/490 nm**,
S11 전해질 침지 안정성, **S12 도금시간별 load-displacement**, S13 굽힘/인장 저항, **S16 C-Ni-PDMS 단면(오목내부
Ni 등각, ~310 nm)**, **S17 ECSA(C_dl 0.62/0.68/1.08 mF, 27 cm²)**, S19 평활오목 COMSOL(rim 집중), **S20 핵생성
과전위(평활오목 83.2 mV)**, S23 도금형상(오목내부 dense vs rim), **S25 TREN XPS(Ni 2p·N 1s)**, **S26 접촉각
35→17°**, **S27 TREN 흡착 −0.84 eV**, S28–S29 음이온/용매 CDD, S30/S33 600 cyc 형상, S34 5 mA/1 mAh 500 h,
**S39 자기방전 OCV 3.46 V·99.6%**, S40 과충전 8 V, S41 못관통 온도, **S42 full-cell DFT(PF₆⁻·FEC LUMO −0.84 eV)**,
S43 N 1s(Li₃N), S44 N/P~1.7 사이클, S45 고로딩 파우치(17.1 mg cm⁻²·~7.4 mAh·138 cyc), **Table S1 타 3D 집전체
대비(2,600 h@1/1·2,200 h@3/3·LFP 90.1%@1,000 1C).**

---

## 6. 기술 미니용어집 (우리 맥락)

- **Li metal anode(LMA) / 친리튬 host:** Li 금속을 도금/탈리하는 음극. "host"=Li를 수용하는 3D 골격. 우리는
  **양극(NMC811+LPSCl)** 만 다루며 음극측 도금·host 없음 → 직접 대응 없음.
- **기계적 컴플라이언스 / 유효 탄성률(Es):** 부드러운 집전체가 응력을 탄성변형으로 흡수. PDMS host 31.4 MPa ≪
  Ni plate 2×10⁵ MPa. ★ "부드러운 계면에서 응력완화"가 우리 **MPM 소성역학**과 **테마만** 인접 — 단 이건
  **탄성(elastic) 집전체 위 Li 도금응력**, 우리는 **소성(plastic) SE 압축**(다른 재료·물리·전극).
- **나노-크럼플(buckling instability) / 마이크로-오목:** 박막-탄성기판 모듈러스 차이로 자발 주름(eq.1, λ∝T·(Ē_f
  /E_s)^⅓). 표면적·전류균질용. 우리 morphology엔 buckling/주름 축 없음(우리는 입자 패킹·접촉).
- **핵생성 과전위(nucleation overpotential):** Li 핵생성에 필요한 추가 전위(친리튬성·구조 지표). 124.5→11.0 mV.
  우리 ASSB transport엔 도금 핵생성 축 없음.
- **TREN(tris(2-aminoethyl)amine) / SAM:** 다점 −NH₂ 친리튬 분자 단분자막. Li⁺ 배위·음이온흡착·SEI 무기화.
  = 분자스케일 표면화학(우리가 안 하는 영역; 우리 `--coh`는 입자 SE 부착이지 분자 SAM 아님).
- **DFT 흡착에너지 / CDD:** Ni(OH)₂ 슬랩 위 Li⁺·음이온·용매 흡착세기·전하재분배(VASP-PBE+U). = 분자스케일 DFT
  (우리 DFT-DEM=입자접촉 σ_grain). 스케일 달라 상보 아님.
- **ECSA / C_dl:** 전기화학 활성면적/이중층 정전용량(CV 비-Faradaic). 나노-크럼플로 27 cm². 우리 coverage(Tabor)
  와 개념은 "유효접촉면적"이나 물리(전해질-젖은 표면 vs 고체접촉) 다름 → 차용 금지.
- **COMSOL Tertiary Current Distribution:** 액체전해질 이온 flux/전류밀도 PDE(전기중성). 오목 형상 영향 분석.
  우리 transport는 **고체 SE 접촉망 Kirchhoff/Holm**(전해질 없음) → 전이 없음.
- **Li₃N·LiF-rich 무기질 SEI / CEI:** 음이온(LiNO₃·TFSI·FEC) 환원 SEI(기계강건·Li⁺ 고전도). 우리 ASSB엔
  SEI/CEI 형성 축 없음(고체전해질 자체가 계면).

---

## ★ 7. 비교 vs 우리 DEM+MPM — 짧고 정직하게 (TIER-4 / 주변부, 모델 영향 0)

⚠ **대전제:** 이 논문은 **Li metal 음극/집전체 계면공학**(탄성 PDMS·나노-크럼플·친리튬 TREN SAM·덴드라이트·
무기질 SEI) + **액체전해질 LFP full-cell**이다. 우리 모델은 **LPSCl sulfide ASSB의 연속체/접촉망 DEM+MPM
양극 압축 + 수송(Kirchhoff/Holm σ triad)**다. **전극(음극 도금 ≠ 양극 압축), 소재(PDMS/Li metal/액체전해질 ≠
LPSCl SE/NMC811/무전해질), 스케일(분자 DFT·연속체 COMSOL ≠ 입자 DEM/연속체 MPM), 물리(도금 응력완화·덴드라이트·
분자 친리튬성 ≠ 고체입자 압축·접촉전도)** 가 전부 다르다. **Yong Min Lee는 공저자(주도 아님)** → DTBL 핵심
#266/#285/#286과 달리 협업·주변부. **수치 σ/porosity 앵커가 절대 아니다** — 그건 Bazzoun(LPSCl)·Varkey(halide)·
Minnmann(LPSCl cold-press)·#266이 담당한다. **관련성을 부풀리지 않는다.**

### 유일한 (먼) 접점 — 한 줄
- ★ **"사이클 중 부드러운 계면에서의 응력완화"가 우리 MPM 소성역학 / #285 spring-back 테마와 멀리서 인접.**
  그러나 그들의 응력은 **탄성(elastic) PDMS 집전체 위 Li 도금/탈리 응력**(E≈31.4 MPa, 부피변동 흡수)이고,
  우리는 **소성(plastic) LPSCl SE 입자의 압축 변형/void-fill**(E_eff 1.53 GPa·σ_y 0.15–0.30 GPa)이다 — 재료·
  스케일·변형모드(탄성막 vs 소성입자)·전극(음극 vs 양극) 모두 다르다. **개념적 인접일 뿐 수치·폼·메커니즘 전이
  없음.** transport/압축/porosity/σ 어느 앵커도 아니다.

### 우리 우위 / frame[5] (간단)
- 그들: **음극측 도금 동역학·덴드라이트 억제·친리튬 분자화학·무기질 SEI + 분자 DFT(VASP) + 액체전해질 COMSOL.**
  강력하지만 **양극 입자압축역학 없음·explicit 접촉 σ triad(ionic/e/thermal) 없음·소성 입자 morphology 없음·
  압력→미세구조→σ 예측 없음**(우리 DEM+MPM 영역).
- 우리: **압력→미세구조→σ(ionic/e/thermal) 예측 + MPM 소성 void-fill/morphology + voxel FV + fracture.**
  그들 분자 DFT는 우리 입자스케일 모델과 **스케일이 달라 상보조차 아님.**
- ⇒ **이 논문은 우리 파이프라인의 입력단도 출력단도 아니다.** 순수 문헌 맥락(Li metal anode 계면공학 + 부드러운
  계면 응력완화의 먼 테마 인접). **모델 하자/검증/앵커 어느 것도 아님 — TIER-4 유지.**

### 비교 요약표
| 축 | Choi 2026 (#280, 탄성 Li metal anode·액체) | 우리 (LPSCl ASSB, DEM+MPM) | 판정 |
|---|---|---|---|
| 전극·소재·스케일 | 음극/집전체(PDMS·Li metal·분자 DFT) + 액체 LFP | LPSCl SE+NMC811 양극 입자 접촉망 | ⚠ 전부 다름 — 전이불가 |
| 핵심 물리 | Li 도금 응력완화·덴드라이트·친리튬 SEI | 입자압축·접촉 σ·소성 void-fill | ✗ 대응 안 됨 |
| 응력완화 | 탄성 PDMS 집전체 위 도금응력(E 31.4 MPa) | 소성 SE 입자 압축(E_eff 1.53 GPa) | 테마만 인접·재료/모드 다름·전이 無 |
| 탄성률 수치 | 31.4 MPa(elastomer host) | E_SE bulk 24 / E_eff 1.35–1.53 GPa | 같은 "modulus"나 물리 무관 |
| DFT | 분자 흡착에너지(VASP+U, Ni(OH)₂) | 입자스케일 DFT-DEM(σ_grain) | 스케일 달라 상보 아님 |
| 수치 앵커 | ✗ (음극·액체·도금) | Bazzoun/Varkey/Minnmann/#266 | **앵커 아님** |

---

## ★ 8. 우리 작업에 넣을 인사이트 — 정직하게 없음

1) **모델 영향 0 — 순수 문헌 맥락(아카이브 완전성 항목).** 이 논문은 우리 DEM+MPM transport/압축 어디에도
   꽂히지 않는다(음극 Li 도금 계면공학 + 액체 LFP full-cell). 가치는 **"DTBL Yong Min Lee 공저 논문 카탈로그
   완전성"** + **"부드러운 계면 응력완화라는 테마가 우리 MPM/#285 spring-back에 멀리서 인접"** 이라는 배경
   인지뿐. **수치·폼·메커니즘 전이 없음.**

2) **응력완화 ≠ 우리 압축역학(혼동 금지).** 그들 "stress relaxation" = **탄성 집전체 위 Li 도금/탈리 부피변동
   흡수**; 우리 MPM = **소성 SE 입자의 압축 변형·void-fill**. 전극(음극 vs 양극)·재료(PDMS vs LPSCl)·변형모드
   (탄성막 vs 소성입자)·스케일 모두 다르다. #285(Hong, 점탄성 spring-back)와도 다른 물리.

3) **DFT 스케일 구분 명확화(상보 아님).** 그들 DFT = **분자 흡착에너지(VASP+U, 바인더/음이온-Ni(OH)₂ 슬랩)**;
   우리 DFT-DEM = **입자스케일 σ_grain 앵커**. 둘은 스케일이 달라 cross-validation도 division-of-labor도 아니다.

### 보너스 실행 항목
- **#280 인덱스 갱신**(완료): 1줄 카탈로그 행을 검증 수치로 보강(탄성 PDMS host E 31.4 MPa·나노-크럼플 λ2.2µm·
  마이크로-오목 15µm·TREN SAM 0.6nm; 과전위 124.5→11.0 mV; 대칭 ~2,600 h@1/1·~2,100 h@3/3; LFP 90.2%@1,000 1C;
  LEAD=Cho/Ko/Back, Y.M.Lee 공저). **TIER-4(· 타 화학계) 유지.**
- ⚠ **역할 구분(혼동 금지):**
  - **#280(이 논문, 탄성 Li metal anode·액체):** **음극 도금 계면공학 + 응력완화 테마 먼 인접.** 모델 영향 0, TIER-4.
  - **#282(Kim, c-CNF/NCM811·액체):** PFAS-free 바인더 맥락 + 전하→분산 개념 인접(TIER-3).
  - **#284(Oh, SiOx/흑연·액체):** CBD ion/electron trade-off 독립확증 + 분산정량(SSRM/W_adh).
  - **#285(Hong, 단결정 NCMA·액체):** rigid-AM 검증 + 점탄성 spring-back 미구현 한계.
  - **#286(Yoo, 흑연·액체):** Phase 5 z-구배 + 토모 정량(τ/PNM).
  - **σ/porosity 절대앵커는 Bazzoun(LPSCl)·Varkey(halide)·Minnmann이 담당.**
- DFT 보충데이터(분자 흡착·CDD, Gaussian-cube 류)는 우리 입자스케일과 무관 → 파싱·DB화 불필요(노트만 유지).
